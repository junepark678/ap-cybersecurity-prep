# Printable exams and study materials

Run `make setup` for the Python build tools. Printing also needs Pandoc, LuaLaTeX
(including luaotfload, fontspec, the recommended LaTeX packages and TikZ),
Fontconfig, rsvg-convert and Poppler utilities. Study checks also use the PDF
reader in TeX Live's `texlua`.

```sh
uv run apcy render exams/fixtures/fx-mini -o build/fx-mini/pdf
uv run apcy render exams/fixtures/fx-mini -o build/fx-mini/pdf --check
uv run apcy render exams/fixtures/fx-mini --paper letter
uv run apcy render exams/fixtures/fx-mini --paper letter --check
uv run apcy render study -o /tmp/study/pdf
uv run apcy render study -o /tmp/study/pdf --check
```

The default outputs are `build/<exam>/pdf` for A4 and `build/<exam>/pdf-letter`
for Letter. If you pass `-o`, use a separate directory for each size.
The clean-room guard rejects PDFs and raster proofs even in ignored
directories, so use an external output directory when running core checks.

## Reproduce qualification

The workflow builds a container with a digest-pinned Python base and fixed
Pandoc and TeX Live versions. From the repository root, run the same build
with Docker or Podman. The first run downloads the toolchain and locked
dependencies.

```bash
set -o pipefail
proofs=$(mktemp -d)
echo "$proofs"
docker build -t apcy-pdf -f .github/pdf.Dockerfile .github
docker run --rm -v "$PWD:/src:ro" -v "$proofs:/out" -e TARGET=fixtures \
  apcy-pdf bash .github/qualify-pdf.sh 2>&1 | tee "$proofs/render-check.log"
(cd "$proofs" && sha256sum -c SHA256SUMS)
```

Use `-e TARGET=study` with a fresh output mount to reproduce the study job.
Adding `qualify:pdf` to a pull request or pushing another commit to a labelled
pull request runs separate fixture and study jobs. Manual dispatch accepts
`fixtures`, `exam` (set `EXAM` to a directory name such as `fx-full`), `study`
and `all`. The last option includes the study collection, fixtures and all
exam directories with a manifest.

Every fixture with a manifest or versioned plan builds on A4, including
`fx-mini`, `fx-full`, `fx-verify` and the BC and SAT fixtures. The mini fixture also builds on Letter. The script keeps
available PDFs, 150 dpi page images, per-document TeX logs, checksums and the
render log even if a check fails. The fast tests run in core CI. The PDF job
sets `APCY_PDF_PROOFS` to the output root for the additional end-to-end tests.

## Study collection

The study target writes to `build/study/pdf` by default. An exam named
`study` has its own manifest and renders under `build/exam_study/`.
The renderer refuses to overwrite proofs from the other kind of target
even with an explicit output directory.

The collection's 136 booklets
cover the five unit guides, four references, eight-week plan, checklist,
glossary, 24 topic drills and 100 procedural sets. Every student Markdown
page is used once. Directory READMEs and authoring records stay in the
repository. The renderer uses the generator's inventory to pair the committed
worksheets and answers. Run the study gates to check their source records.

Each drill has a fresh page for its answers. The PDF stem identifies the
topic or the generator kind, seed and problem count. Seed numbers can skip.
For example, `topic-4.2.pdf` and `numeric-to-string-seed-158-12.pdf` each
contain a complete set.

Keep the PDFs together in one directory. The teal links use named destinations
within a booklet or in a neighboring PDF. A reader that blocks opening other
local files may require permission to follow links between booklets.

The build records Markdown and figure hashes in `sources.json`. Both build
and read-only check validate those hashes, worksheet and answer starts,
the four-page reference limit and the PDF links against the source headings.
Each page must have body text and fit the horizontal text margins. Each
fenced line must survive extraction in order, ignoring whitespace and
continuation arrows. The qualification job also checks every 150 dpi PNG
against the page inventory. For a visual spot check, open `log-indicators-1.png`,
`crypto-and-hashing-2.png` and `login-window-seed-01-12-1.png` under
`study/pdf/images/` in the qualification artifact.

## Exam print contract

The assembler validates the YAML and supplies fresh package and key data.
Student booklets use the question-only projection. Pandoc handles prose and
inline formatting. LuaLaTeX measures question sets. When a set crosses a page,
the footer announces the split and the next page repeats the question range.
To force a page break before selected Section I questions, create an optional
`layout.yaml` alongside `manifest.yaml`.

```yaml
break_before: [3, 7]
```

A right arrow in the number gutter continues the preceding code or log line.
Tokens of 32 characters or more in prose and inline code have optional breaks
every eight characters.
The arrow at a break is a continuation mark and is separate from the literal.
An SVG is converted to a vector figure with the vendored fonts. The original
OpenType files in `tools/apcy/pdf/fonts` come from the installed TeX Live
distribution. Source Serif 4 (4.005), Source Sans 3 (3.052) and Source Code Pro
(2.042) share the SIL Open Font License in `OFL.txt`.

## Publishing and checking proofs

Each build invalidates the previous manifest and clears only the renderer's
named outputs before loading the records. The new PDFs, logs and source
evidence stay under `failed/` until the checks pass. A successful build promotes
them into the output directory and writes `pages.json` last. Failed builds keep
the available proofs for diagnosis. Both outcomes produce `render-check.json`
with per-check results, subjects and failure details.

Use `--check` to inspect existing output without rebuilding or changing it.
Both modes print a pass or failure per check. The checks compare the
printed answer column to the CSV and the CSV to canonical records. They reject
LaTeX errors, missing characters, overflows above 2 pt, unexpected or
unembedded fonts, invalid text and non-neutral metadata. The author, creator
and producer string is `Practice`.

The three student PDFs are checked against the records for alignment codes,
review and scoring notes, explanations, option evidence, runner-up rationales,
rubrics, model responses and key tables. The text comparison looks for whole
snippets of at least 16 characters, with no minimum for notes. It also checks
for three matching key entries together and ignores complete A–D bubble rows.
The answer sheet must contain rows 1 through 60. The worksheet must show the
full-exam formula, all three worked examples and a statement that no official
cut scores exist, even for short fixtures.

For page comparisons, extract UTF-8 text with
`pdftotext -layout -eol unix file.pdf -`, split on form feeds and discard
the final empty segment. Hash each page including spaces and newlines, excluding
the form feed. Match rows in `pages` by PDF filename (`document`) and one-based
`page`, then compare `sha256`. This measures text changes. Inspect the images
for changes in drawings, type and spacing.

## Versioned plans and mathematical study material

Pass a directory containing `plan.json` and module keys to `apcy render`.
The [versioned print contract](contracts.md#versioned-print-materials) describes
the module booklets, answer sheets, response booklets, routing pages and local tally. LuaLaTeX
uses `amsmath`, `unicode-math` and Latin Modern Math for these PDFs. To put
a formula in study Markdown, write `\(…\)` for inline math or `\[…\]` for a
display, using the subset in ADR 0005. Keep each math span on one line inside
a blockquote or list item. Elsewhere, math spans can cross blank lines. Escapes
outside formulas follow Markdown rules, and code spans and fences remain literal.
