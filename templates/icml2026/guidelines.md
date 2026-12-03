# ICML 2026 Paper Writing Guidelines

Below are the instructions to help you with the LaTeX paper writing process for ICML 2026.

## General Setup
* **Document Class:** `\documentclass{article}`
* **Required Packages:**
    ```latex
    \usepackage{microtype}
    \usepackage{graphicx}
    \usepackage{subcaption}
    \usepackage{booktabs}
    \usepackage{hyperref}
    \newcommand{\theHalgorithm}{\arabic{algorithm}}
    \usepackage{icml2026}
    \usepackage{amsmath, amssymb, mathtools, amsthm}
    ```
* **Style Files:** You must use `icml2026.sty` and `icml2026.bst`. The style file already loads `times`, `natbib`, `algorithm`, `algorithmic`, `xcolor`, `url` and `caption`; do not load them again with conflicting options.
* **Submission mode:** `\usepackage{icml2026}` (no option) produces the anonymized submission version. Do not add `[accepted]` or `[preprint]`.

## Anonymity (Crucial)
* ICML is double-blind. The style file hides the author list in submission mode, but the source must still use the placeholder author information (see Important Rules).
* Use the third person when citing your own prior work (e.g., "Smith et al. (2024) showed..." rather than "In our earlier work...").
* Do not include acknowledgments or funding information in the submission.

## Paper Length
* **Main Text:** Strict upper limit of **8 pages**, including figures and tables.
* **Not counted:** references, the Impact Statement, and the appendix.
* Papers that exceed the page limit are rejected without review. Do not shrink fonts, margins or spacing to fit.

## Title and Front Matter
* Set the title with `\icmltitle{...}` inside the `\twocolumn[...]` block, and a shortened running title with `\icmltitlerunning{...}`. Update both.
* Keep `\printAffiliationsAndNotice{}` immediately after the `\twocolumn[...]` block.

## Abstract
* The abstract must be a **single paragraph**, ideally 4-6 sentences.

## Layout
* The paper is **two-column**, 10-point Times. Do not change the column width, margins or font sizes.
* Section headings use the standard `\section`, `\subsection` and `\paragraph` commands.

## Citations and References
Use the `natbib` package (loaded automatically by the style file).
* **Narrative citation:** `\citet{Gomu2024}` $\rightarrow$ "Gomu et al. (2024)".
* **Parenthetical citation:** `\citep{Gomu2024}` $\rightarrow$ "(Gomu et al., 2024)".
* **Bibliography:**
    ```latex
    \bibliography{references}
    \bibliographystyle{icml2026}
    ```

## Figures and Tables
* All artwork must be neat, clean and legible when printed, with fonts no smaller than the caption text.
* **Width:** in the two-column layout use `\columnwidth` for single-column floats (`figure`, `table`), and `figure*` / `table*` with `\textwidth` for floats spanning both columns. Wide or multi-panel figures (e.g., method overviews) should use `figure*`.
* **Placement:** prefer `[t]` placement.
* **Captions:** Figure captions appear **below** the figure; table captions appear **above** the table.
* **Tables:** use `booktabs` rules (`\toprule`, `\midrule`, `\bottomrule`); no vertical rules.

### Example Code for Figures
```latex
\begin{figure}[t]
  \centering
  \includegraphics[width=\columnwidth]{figures/figure_1.png}
  \caption{Sample figure caption.}
  \label{fig:sample}
\end{figure}

\begin{figure*}[t]
  \centering
  \includegraphics[width=\textwidth]{figures/overview.png}
  \caption{A figure spanning both columns.}
  \label{fig:overview}
\end{figure*}
```

### Example Code for Tables
```latex
\begin{table}[t]
  \caption{Sample table title.}
  \label{tab:sample}
  \centering
  \begin{tabular}{lr}
    \toprule
    Method & Accuracy (\%) \\
    \midrule
    Baseline & 16.6 \\
    Ours & \textbf{18.6} \\
    \bottomrule
  \end{tabular}
\end{table}
```

## Algorithms
* Use the `algorithm` and `algorithmic` environments provided by the style file (`\begin{algorithm}[t] ... \begin{algorithmic} ... \STATE ... \end{algorithmic} \end{algorithm}`).

## Impact Statement (Required)
* Every ICML submission must include a section titled **"Impact Statement"** (`\section*{Impact Statement}`) after the conclusion and before the references. It discusses the potential broader impact and societal consequences of the work. It does not count toward the page limit. One short paragraph is acceptable when there is nothing exceptional to flag.

## Important Rules
* **Formatting:** Do not modify the width or length of the text area, the margins, or the font sizes, and do not use negative `\vspace` to save space.
* **Appendix:** You may include an appendix after the references in the same PDF. Start it with `\newpage`, `\appendix` and optionally `\onecolumn`.
* **Figures Directory:** For consistent compilation, all figures will reside in the `figures` directory. Always include the `figures/` prefix in your `\includegraphics` command (e.g., `figures/figure_1.png`). Failing to include this prefix will result in figure loading errors during the build process.
* **Packages:** Keep the existing packages in the template unchanged.
* **Author Information:** Always use the following author information placeholder in your writeup:
    * Ambitious AI Researcher, AI Research Institute, 123 AI Avenue, ML City, researcher@institute.ai
