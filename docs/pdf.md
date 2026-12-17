# Printable fixture exams

Run `make setup` for the Python build tools. Printing also needs Pandoc, LuaLaTeX
(including luaotfload, fontspec, the recommended LaTeX packages and TikZ),
Fontconfig, rsvg-convert and Poppler utilities. The PDFs stand alone.

```sh
uv run apcy render exams/fixtures/fx-mini -o build/fx-mini/pdf
uv run apcy render exams/fixtures/fx-mini -o build/fx-mini/pdf --check
uv run apcy render exams/fixtures/fx-mini --paper letter -o build/fx-mini/letter
```

The default output is `build/<exam>/pdf`. Keep paper sizes in separate
directories. The clean-room guard rejects PDFs and raster proofs even in ignored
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

Adding `qualify:pdf` to a pull request or pushing another commit to a labelled
pull request runs the fixture job. The manual targets are `fixtures`, `exam`
(set `EXAM` to a directory name such as `fx-full`), `study` and `all`. The latter
includes all exam directories with a manifest. The study stage reports a notice
until study rendering lands in A7.1. Real exam proofing belongs to A5.

Both fixtures use A4. The mini fixture also builds on Letter. The script keeps
available PDFs, 150 dpi page images, per-document TeX logs, checksums and the
render log even if a check fails. The fast tests run in core CI. The PDF job
sets `APCY_PDF_PROOFS` to the output root for the additional end-to-end tests.

## Print contract

The assembler validates the YAML and supplies fresh package and key data.
Student booklets use the question-only projection. Pandoc handles prose and
inline formatting. LuaLaTeX measures question sets and prints the question
range again on continuation pages. To force a page break before selected
Section I questions, create an optional `layout.yaml` alongside `manifest.yaml`.

```yaml
break_before: [3, 7]
```

A right arrow in the number gutter continues the preceding code or log line.
An SVG is converted to a vector figure with the vendored fonts. The original
OpenType files in `tools/apcy/pdf/fonts` come from the installed TeX Live
distribution. Source Serif 4 (4.005), Source Sans 3 (3.052) and Source Code Pro
(2.042) share the SIL Open Font License in `OFL.txt`.

Each output directory contains seven PDFs, the corresponding logs, a copy of
the compiler's `key.csv` and, on success, `pages.json`. Use `--check` to inspect
existing output without rebuilding or changing it. The checks compare the
printed answer column to the CSV and the CSV to canonical records. They reject
LaTeX errors, missing characters, overflows above 2 pt, unexpected or
unembedded fonts, invalid text and non-neutral metadata. The author, creator
and producer string is `Practice`.

For page comparisons, extract UTF-8 text with
`pdftotext -layout -eol unix file.pdf -`, split on form feeds and discard
the final empty segment. Hash each page including spaces and newlines, excluding
the form feed. Match rows in `pages` by PDF filename (`document`) and one-based
`page`, then compare `sha256`. This measures text changes. Inspect the images
for changes in drawings, type and spacing.
