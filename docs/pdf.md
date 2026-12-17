# Print booklets (`apcy render`)

Owned by A0.11. `apcy render` turns an exam's canonical records into seven print-ready PDFs and
fails loudly on any rendering defect. The page design is our own; no reference layout is imitated
(there is none for a digital exam).

## Commands

```sh
uv run apcy render exams/fixtures/fx-mini                 # -> build/fx-mini/pdf/
uv run apcy render exams/fixtures/fx-mini -o out/ --images  # page images too (150 dpi PNG)
uv run apcy render exams/fixtures/fx-mini --paper letter  # -> build/fx-mini/pdf-letter/
uv run apcy render --target fixtures|exam|study|all [--exam exam-1] [--images]
uv run apcy render-check exams/fixtures/fx-mini build/fx-mini/pdf   # checks only
```

`--paper` is `a4` (default) or `letter`; the text block is 160 mm wide on both, so line breaks
and wrapping are the same. `--target exam` looks for `exams/<id>` and then `exams/fixtures/<id>`;
`--target study` renders nothing yet (study PDFs arrive with A7.1) and says so; `all` is the
fixtures plus every `exams/*` directory with a `manifest.yaml`. `--jobs N` sets how many documents
compile at once (default: all seven, capped at the CPU count); `--keep-work` keeps the LaTeX work
directory for debugging.

Exit status: 0 when every check passes, 1 when any render check fails, 2 when the render cannot
start (a missing tool, records that do not validate, an invalid `layout.yaml`).

Requirements: pandoc, LuaLaTeX with fontspec, rsvg-convert and poppler (`pdftotext`, `pdfinfo`,
`pdffonts`, `pdftoppm`). The PDF workflow runs them in the pinned `pandoc/latex` container below.
Locally, a TeX Live without luaotfload cannot load the fonts. Run the workflow's steps inside the
same pinned image instead: install `poppler-utils` and uv, then `uv sync --locked` and
`uv run apcy render ...`.

The repository guard (`apcy guard`, part of `make check`) rejects PDF and PNG files anywhere in
the working tree, `build/` included, so render into a directory outside the checkout (or delete
`build/*/pdf*` first) before running `make check` locally.

## Outputs

Per exam, in the output directory:

| File | Contents |
|---|---|
| `section-i.pdf` | Cover with question count, time and directions; every question with its options A-D. |
| `section-ii.pdf` | Cover with parts, points, time and directions; the sources; each part on its own page with lined response space and one more lined page. |
| `answer-sheet.pdf` | Name and date fields and one row of four circles (A-D) per question, 20 rows per column. |
| `answer-key.pdf` | One row per question: number, key, unit, topic, LO, EK, skill, difficulty. |
| `explanations.pdf` | Per question: key and alignment tags, the explanation and the evidence for each option. |
| `scoring-guidelines.pdf` | Summary table of parts; per part the prompt, earning and non-earning rules, examples, model response and scorer notes. |
| `score-worksheet.pdf` | The composite formula, a fill-in table, three worked rows and the statement that no official cut scores exist. |
| `pages.json` | `{"pages": [{"document": "section-i.pdf", "page": 1, "sha256": "..."}, ...]}`: the SHA-256 (lowercase hex) of each page's extracted text (`pdftotext -layout`, UTF-8), documents in the order above, pages from 1. |
| `pages/<document>-<n>.png` | With `--images`: every page at 150 dpi (or `--dpi`). |
| `logs/<document>.log` | The LuaLaTeX log of each document. |
| `SHA256SUMS` | SHA-256 of every file above. |
| `render-check.log` | One `PASS` or `FAIL` line per check and document, then a verdict. |

The student documents (Section I, Section II, answer sheet) are built from the question part of
the package only. Keys, explanations, alignment, scoring material and notes appear only in the four
teacher documents. Nothing that depends on the whole exam (such as the exam hash) is printed, so a
change to one question changes only the pages that print it.

### Score worksheet

composite = MC correct × 70/N + FR points × 30/P, where N is the number of Section I questions
(60 on a full exam) and P the Section II points (14 on a full exam). The worksheet computes each
part and the total from exact fractions and rounds only the printed value (two decimals, halves
up). Its three worked rows are 0 of N with 0 of P, N of N with P of P, and a partial row (41 of 60
with 9 of 14 on a full exam: 47.83 + 19.29 = 67.12). It does not map the percentage to a 1-5 score
because no official cut scores exist.

## Pipeline

1. The records are loaded and validated (`apcy.assemble`), and the package is assembled from them.
2. `tools/apcy/render/documents.py` builds each document as a pandoc AST. Prose (paragraphs, lists,
   emphasis, inline code, captions, table cells) is AST text, so pandoc does all LaTeX escaping;
   layout structure is raw LaTeX that calls the template's macros.
3. Code and log lines are wrapped in Python (`mono.py`) at 73 and 70 characters, fitting the
   narrowest column a block can land in at 8.5 pt mono. A continuation line starts with `↪` in the
   gutter. Log rows print their record row number in the gutter; tables with `row_numbers` print a
   `Row` column starting at `first_row`. Tables are real LaTeX tables with a header row.
4. Figures are converted from their SVG sources with `rsvg-convert`, with fontconfig limited to the
   vendored fonts, so SVG text is set in IBM Plex Sans.
5. pandoc fills `tools/apcy/render/template.latex`; LuaLaTeX compiles each document once, the seven
   in parallel after a small warm-up document fills luaotfload's font cache.
6. `pages.json`, page images and `SHA256SUMS` are written, then the checks run.

### Fonts

Only the IBM Plex Serif, Sans and Mono files in `tools/apcy/render/fonts/` are used (SIL Open Font
License 1.1, `OFL.txt` beside them; the table in `fonts/README.md` lists names, versions and
hashes).

### Sets and page breaks

A question is kept on one page when it fits. A set (questions sharing a stimulus) opens with
"Questions 6–8 use the material below." and the stimulus title. It is kept on one page with all of
its questions when it fits; otherwise it starts on a page where the stimulus and its first question
fit. When a set crosses a page, the footer of that page says "Questions 6–8 continue on the next
page →" and the next page's header says "Questions 6–8, continued".

`exams/<exam>/layout.yaml` may add page-break hints (schema: `schemas/layout.schema.json`):

```yaml
schema_version: 1
exam: exam-1
section1:
  break_before: [21, 32]   # questions that start a new page (inside a set too)
section2:
  break_before: [S4]       # sources that start a new page
```

A hint that names a question or source the exam does not have is an error.

## Render checks

The checks only read the output directory, its LaTeX logs and the exam records. Each failure is a
`FAIL` line in `render-check.log` and makes the command exit 1.

| Check | Fails when |
|---|---|
| `latex` | LuaLaTeX reports an error or exits non-zero (it runs with `--halt-on-error`). |
| `glyphs` | The log has a `Missing character` line: a character the fonts do not have. |
| `overfull` | An overfull box is more than 2 pt too wide or too high. |
| `text` | The text layer holds U+FFFD, a private-use code point or a control character other than tab, line feed, form feed and carriage return. |
| `metadata` | `pdfinfo` shows a Creator or Producer other than the neutral string `apcy render`, any Author, Title, Subject, Keywords or date, or an XMP stream. LuaTeX's own producer, dates, trailer ID and `PTEX.*` keys are suppressed in the template. |
| `fonts` | A font in `pdffonts` is not embedded or is not one of the vendored, licensed fonts. |
| `key` | The key rows read back from the answer key's text layer differ from `key.csv` (`apcy compile`'s key table for the same records). |
| `leak` | The text layer of Section I, Section II or the answer sheet contains an LO, EK or skill code of the exam, a sentence from an explanation, option evidence, runner-up reason, review note or any scoring material, or three or more key-table rows that agree with the key. |
| `worksheet` | The formula or the three worked rows read back from the worksheet differ from the exact computation. |
| `pages` | `pages.json` is missing or does not match the PDFs' text layers. |

## Workflow

`.github/workflows/pdf.yml` runs the `render` job

- when the `qualify:pdf` label is added to a pull request,
- on every new commit (and on reopen) while the label is present,
- on `workflow_dispatch`, with a `target` input (`fixtures`, `exam`, `study`, `all`) and an `exam`
  input for the `exam` target.

Without the label the job is skipped; adding any other label does not start it. The job runs in
`docker.io/pandoc/latex:3.14.0-ubuntu` pinned by digest (pandoc 3.14, TeX Live 2026), installs
poppler, renders the target with page images, and for `fixtures` and `all` also builds `fx-mini`
on letter paper as a smoke test and runs `tests/test_render_pdf.py` (the end-to-end tests, enabled
by `APCY_PDF_TESTS=1`). It uploads `build/*/pdf/`, `build/*/pdf-letter/` and the console log
`render-check.txt` as the artifact `pdf-<head SHA>`, also when a check fails.

## Limits

- Wrapping assumes one column per character; wide (East Asian) characters and combining marks in
  code or logs are counted as one. An overflow still fails the `overfull` check.
- A single block taller than a page (a table, figure, message or excerpt) cannot break; it fails
  the `overfull` check. Logs and code break between lines.
- Figure alt text is not printed and the PDFs are not tagged.
- SVG text is drawn with IBM Plex Sans whatever font the SVG names; a character Plex Sans lacks in
  an SVG is not caught by the `glyphs` check.
