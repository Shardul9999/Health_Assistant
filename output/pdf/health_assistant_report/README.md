# Health Assistant project report

LaTeX source for the final-year project report, following the department's sample
report format (A4, 12pt Times, 1.5 spacing, page border, Roman-numbered preliminary
pages, eight chapters, references, lists of tables and figures).

The compiled PDF is `health_assistant_report/Health_Assistant_Report.pdf`.

## Still to complete by hand

- Project start and end dates (certificate) and the submission date: set
  `\ProjectStart`, `\ProjectEnd` and `\SubmissionDate` in `metadata.tex`, or fill the
  printed blank lines by hand.
- Signatures on the certificate and declaration.
- Confirm that the Director and Project Coordinator names in `metadata.tex` are current.

## Screenshots (optional)

Place screenshots in `screenshots/` with exactly these names, then recompile:

1. `01-chat.png`: chat with a grounded, cited answer
2. `02-sources.png`: expanded source citations
3. `03-emergency.png`: emergency banner
4. `04-refusal.png`: no-context refusal
5. `05-educational.png`: educational question ("what are the warning signs of a stroke") with the safety notice

A figure is added to Chapter 5 only when its file exists; nothing is printed otherwise.

## Diagrams

The six system diagrams are drawn with TikZ and compiled as part of the report:

| File in `figures/tikz/` | Figure |
|---|---|
| `workflow.tex` | 3.1 Request processing workflow |
| `lifecycle.tex` | 3.2 Project development lifecycle |
| `architecture.tex` | 4.1 Layered architecture |
| `erdiagram.tex` | 4.2 Entity-relationship diagram |
| `dfd.tex` | 4.3 Level-1 data flow diagram |
| `usecase.tex` | 4.4 UML use case diagram |

Shared colours and shapes are in `figures/tikz/styles.tex`. Edit a diagram's text or
coordinates in its file and recompile. Each is included with `\tikzfigure{name}{caption}{label}`.

The older Graphviz/matplotlib diagrams (`figures/*.dot`, `make_figures.py`, `make_dfd.py`)
are no longer used by the report.

## Build

Overleaf: upload this folder, set `main.tex` as the main document and pdfLaTeX as the
compiler.

Locally with TeX Live (packages: titlesec, tocloft, enumitem, xurl, ragged2e, eso-pic,
booktabs, caption, float, listings, setspace, pgf, helvet):

```bash
pdflatex -interaction=nonstopmode -jobname=Health_Assistant_Report main.tex
pdflatex -interaction=nonstopmode -jobname=Health_Assistant_Report main.tex
```

The benchmark charts are generated from `benchmark_snapshot.json` by `make_charts.py`.
