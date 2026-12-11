# Repository Guidelines

## Project Structure & Module Organization

This repository contains an Indonesian probability and statistics report about gaming duration and independent study time.

- `main.tex` assembles the report; edit chapters and appendices in `isi.tex`.
- `identitas.tex`, `cover.tex`, and `kata_pengantar.tex` contain metadata and front matter.
- `config.sty` controls typography, spacing, captions, and APA citations; `referensi.bib` stores bibliography entries.
- `gambar/` holds images, including `logo/logo-itera.png`; use `gambar/figure/` for analysis plots.
- `docs/spek-tugas.pdf` defines assignment requirements. Local survey CSVs also reside in `docs/`.
- `main.pdf` is the tracked report output. `tmp/` holds ignored build and preview files.

## Build, Test, and Development Commands

Install MiKTeX or TeX Live with XeLaTeX and Biber, and ensure Times New Roman is available. The tested environment used Python 3.12.16 with the pinned packages in `analisis/2026-12-01/requirements.txt`, XeTeX/TeX Live 2025 (XeTeX 3.141592653-2.6-0.999997), Biber 2.21, and latexmk 4.87. Run from the repository root:

```sh
xelatex -interaction=nonstopmode -halt-on-error main.tex
biber main
xelatex -interaction=nonstopmode -halt-on-error main.tex
xelatex -interaction=nonstopmode -halt-on-error main.tex
```

The first pass prepares bibliography metadata, Biber resolves citations, and subsequent passes update references and contents. Open `main.pdf` to review the result.

## Coding Style & Naming Conventions

Follow existing LaTeX formatting: two-space indentation inside environments and command blocks, with blank lines between paragraphs. Keep report prose in Indonesian. Centralize formatting in `config.sty` and reusable identity values in `identitas.tex`.

Use descriptive lowercase filenames and labels such as `fig:histogram_x`, `tab:uji_f`, and `eq:slope`. Follow existing author-year-topic bibliography keys, for example `walpole2016probability`. No formatter or linter is configured.

## Testing Guidelines

There is no automated test framework or coverage target. Validate report changes with the full build sequence. Check logs for unresolved citations, references, missing assets, and layout warnings; inspect affected PDF pages, tables, equations, and contents.

Python analysis appears as an appendix example in `isi.tex`; no standalone analysis script or `data_tubes.csv` is provided. Verify calculations against actual survey data before replacing placeholders, and document units and cleaning decisions.

## Commit & Pull Request Guidelines

History contains an initial commit and `docs: add project overview and assignment workflow`. Use concise, imperative messages; use `docs:` for documentation changes.

Pull requests should describe affected sections, explain statistical or formatting changes, and report build validation. Link relevant issues when available; include PDF page screenshots for layout changes. Refresh `main.pdf` when report sources change, and exclude ignored build artifacts.
