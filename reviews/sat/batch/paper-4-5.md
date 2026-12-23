# SAT forms 4–5 proof and visual check

Date: 2026-12-24

## Integrity and render checks

SHA256 verification ran from each form directory with `sha256sum -c proof.sha256`. All 146 entries in each manifest verified successfully.

| Form | SHA256 of `proof.sha256` |
|---|---|
| sat-4 | `78c011c00b67d91235e2683bbe7605bb50eb2cbf0b390b8392924345154fcb2b` |
| sat-5 | `404b611be1865d70a4dc2505a0729dfe7ec08bc571b0f45aabfd8f0f30dd6def` |

For each form, both `pdf-a4/render-check.json` and `pdf-letter/render-check.json` contain 177 successful checks and 0 failures.

## Visual inspection coverage

Inspected the listed booklet (student) pages and corresponding review (explanation) pages for both A4 and Letter. When questions share a page, that page was rendered and inspected once and covers each listed question on it.

| Form / module | Questions | A4 student pages | A4 explanation pages | Letter student pages | Letter explanation pages |
|---|---|---:|---:|---:|---:|
| sat-4 r1 | q07, q13 | 3, 7 | 2, 3 | 3, 7 | 2, 3 |
| sat-4 r2-upper | q22–24 | 10–11 | 5 | 11–12 | 5–6 |
| sat-4 m2-upper | q03, q15 | 2, 6 | 1, 3 | 2, 6 | 1, 3 |
| sat-5 r2-lower | q15, q18 | 7–8 | 4 | 8–9 | 4 |
| sat-5 r2-upper | q16, q20 | 9–10 | 4–5 | 9–10 | 4–5 |
| sat-5 m2-upper | q03, q15 | 2, 6 | 1, 3 | 3, 7 | 1, 3 |

Each rendering used `pdftoppm` on the page number shown above, at 80 dpi, PNG output; the resulting images were viewed with `view_image`. The pages were legible and laid out cleanly: question text, choices, page furniture, and available diagrams/tables were visible without apparent clipping, overlap, or missing elements. No visible answer or figure defect was found in the requested samples. The punctuation-only answer choices in sat-5 r2-lower q15 and the punctuation choices in sat-5 r2-upper q15 were legible; the former is keyed to the question mark, and the latter explanation keys the colon.

## Commands and procedure

Commands were run locally. `ART` and `OUT` below denote the artifact and scratch directories used during this check.

```sh
mkdir -p "$OUT"
for d in sat-4 sat-5; do
  (cd "$ART/$d" && sha256sum -c proof.sha256)
  sha256sum "$ART/$d/proof.sha256"
done
```

Render-check inspection used Python `json.load` on each of these files and counted `checks`, `failures`, and whether every check had `ok: true`:

```text
sat-4/pdf-a4/render-check.json
sat-4/pdf-letter/render-check.json
sat-5/pdf-a4/render-check.json
sat-5/pdf-letter/render-check.json
```

Page mapping used `pdftotext -layout <booklet-or-review.pdf> -`, split at form feeds, and located each requested `sat-4-…` / `sat-5-…` question ID. Each unique resulting PDF page was rendered with this command shape:

```sh
pdftoppm -f PAGE -l PAGE -singlefile -png -r 80 PDF "$OUT/FORM-SIZE-TYPE-MODULE-pPAGE"
```

All PNGs were opened using `view_image`. They were then removed with:

```sh
rm -f "$OUT"/*.png
```

## Findings and limits

No checksum mismatch, render-check failure, or visible sampled-page layout, figure, or answer issue was found. This was a visual and manifest check of the specifically listed questions, not a complete content, answer-key, or print-device audit. The render-check status is reported from the supplied JSON files; its underlying checks were not independently reimplemented.

Signed: GPT-6 (test sub-agent)
