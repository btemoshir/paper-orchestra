# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Calls Claude through the local `claude -p` CLI instead of an API.

The CLI uses whatever login Claude Code already has (e.g. a Claude
subscription), so no API key is needed. Any model name starting with
"claude" (e.g. "claude-opus-5-5") is routed here.
"""

import json
import mimetypes
import os
import subprocess
import tempfile
import time

from google.genai import types  # type: ignore

DEFAULT_SYSTEM_PROMPT = "You are a helpful assistant."


def is_claude_model(model_name: str) -> bool:
    return model_name.lower().startswith("claude")


def _contents_to_prompt(contents, tmp_dir: str) -> tuple[str, bool]:
    """Flattens Gemini-style contents into a single text prompt.

    Binary parts (images, PDFs) are written into tmp_dir and referenced by
    path, so Claude can open them with its Read tool. Returns the prompt and
    whether any file was written.
    """
    if not isinstance(contents, list):
        contents = [contents]

    chunks = []
    n_files = 0
    for part in contents:
        if isinstance(part, str):
            chunks.append(part)
        elif isinstance(part, types.Part) and part.text is not None:
            chunks.append(part.text)
        elif isinstance(part, types.Part) and part.inline_data is not None:
            n_files += 1
            ext = mimetypes.guess_extension(part.inline_data.mime_type) or ""
            path = os.path.join(tmp_dir, f"attachment_{n_files}{ext}")
            with open(path, "wb") as f:
                f.write(part.inline_data.data)
            chunks.append(f"[Attached file: {path} -- open it with the Read tool]")
        else:
            raise ValueError(f"Unsupported content part for claude CLI: {part!r}")

    return "\n\n".join(chunks), n_files > 0


def call_claude_cli_with_contents(
    contents,
    model_name: str,
    result_parsing_func: callable,
    generation_configs: dict = {},
    check_parsed_response_not_none: bool = True,
    max_retries: int = 5,
    base_interval_sec: int = 5,
):
    """
    Calls `claude -p` with retry logic and exponential backoff.
    Mirrors call_gemini_with_contents. Sampling params such as temperature are
    ignored because the CLI does not expose them. A Gemini google_search tool
    in generation_configs["tools"] is mapped to Claude's WebSearch/WebFetch.
    """
    system_prompt = generation_configs.get("system_instruction") or DEFAULT_SYSTEM_PROMPT
    use_web_search = any(
        getattr(t, "google_search", None) is not None
        for t in generation_configs.get("tools", [])
    )

    # Don't let the user's CLAUDE.md files leak into the prompt.
    env = {**os.environ, "CLAUDE_CODE_DISABLE_CLAUDE_MDS": "1"}

    raw_response = None
    parsed_response = None

    with tempfile.TemporaryDirectory() as tmp_dir:
        prompt, has_files = _contents_to_prompt(contents, tmp_dir)

        tools = []
        if has_files:
            tools.append("Read")
        if use_web_search:
            tools += ["WebSearch", "WebFetch"]

        cmd = [
            "claude",
            "-p",
            "--model", model_name,
            "--system-prompt", system_prompt,
            "--tools", ",".join(tools),
            "--output-format", "json",
            "--no-session-persistence",
        ]
        if tools:
            cmd += ["--allowedTools", ",".join(tools)]

        for attempt in range(max_retries):
            try:
                # The prompt goes through stdin to avoid argv length limits.
                proc = subprocess.run(
                    cmd,
                    input=prompt,
                    capture_output=True,
                    text=True,
                    cwd=tmp_dir,
                    env=env,
                )
                try:
                    out = json.loads(proc.stdout)
                except json.JSONDecodeError:
                    raise RuntimeError(
                        f"claude CLI failed (exit {proc.returncode}): {proc.stderr.strip()}"
                    )
                if out.get("is_error"):
                    raise RuntimeError(f"claude CLI returned an error: {out.get('result')}")

                raw_response = out["result"]
                parsed_response = result_parsing_func(raw_response)

                if check_parsed_response_not_none:
                    assert (
                        parsed_response is not None
                    ), f"Parsed response is None, Here is the raw response:\n{raw_response}"

                return {
                    "raw_response": raw_response,
                    "parsed_response": parsed_response,
                }

            except Exception as e:
                print(
                    f"Warning: claude CLI call (model={model_name}) failed on attempt {attempt + 1} of {max_retries}. Error: {e}",
                )

                if attempt + 1 == max_retries:
                    print(f"Error: All {max_retries} retry attempts failed.")
                    raise e

                delay = base_interval_sec * (2 ** (attempt - 1)) if attempt > 0 else 0
                print(f"Retrying in {delay} seconds...")
                if delay > 0:
                    time.sleep(delay)

    print("Error: Exited retry loop unexpectedly.")
    return {"raw_response": raw_response, "parsed_response": parsed_response}
