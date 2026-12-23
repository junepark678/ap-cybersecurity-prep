# Offline SAT proof check

Date: 2026-12-24

## Result

All SHA-256 entries in both proof manifests verified successfully. Both A4 and Letter render-check reports for both forms report 0 failures; each contains 177 passing checks and 0 checks marked false. Visual inspection found no visible layout, figure, or answer problems on the requested sample pages.

## Manifest digests

- `sat-2/proof.sha256`: `dcdd0e62f3bf700fe580dcda19ce68486a51ea4f21985ab6d24baebf1d10e49b`
- `sat-3/proof.sha256`: `e7d459ee34855ef057fbdd4b67600355ec5fccf597fae50c13c0327f93e181d1`

## Checks performed

Commands run (paths shown relative to the two artifact directories):

```sh
cd sat-2 && sha256sum -c proof.sha256
cd sat-3 && sha256sum -c proof.sha256
jq '[.failures, (.checks|length), ([.checks[]|select(.ok==false)]|length)]' sat-{2,3}/pdf-{a4,letter}/render-check.json
pdftotext -layout <PDF> -
pdftoppm -f <page> -l <page> -singlefile -png -r 80 <PDF> <scratch-prefix>
```

The manifest verification printed `OK` for every listed file. Render-check JSON results, in order `failures / checks / false checks`:

- `sat-2/pdf-a4/render-check.json`: `0 / 177 / 0`
- `sat-2/pdf-letter/render-check.json`: `0 / 177 / 0`
- `sat-3/pdf-a4/render-check.json`: `0 / 177 / 0`
- `sat-3/pdf-letter/render-check.json`: `0 / 177 / 0`

Question IDs were located in extracted PDF text before rendering. `booklet-<route>.pdf` was treated as the student version; corresponding `review-<route>.pdf` as the explanation version.

## Exact visual coverage

Each listed question was visually inspected on its student page and matching explanation page for both A4 and Letter.

| Form | Route and questions | Student pages (A4 / Letter) | Explanation pages (A4 / Letter) |
|---|---|---|---|
| 2 | r1 q07, q19 | q07: 3 / 3; q19: 10 / 10 | q07: 2 / 2; q19: 4 / 4 |
| 2 | r2-lower q10 | 5 / 5 | 2 / 3 |
| 2 | r2-upper q16 | 8 / 9 | 4 / 4 |
| 3 | r1 q06 | 3 / 3 | 2 / 2 |
| 3 | r2-lower q11, q15 | q11: 5 / 5; q15: 7 / 7 | q11: 3 / 3; q15: 3 / 3 |
| 3 | r2-upper q08 | 4 / 4 | 2 / 2 |

## Findings and limitations

No visible clipping, collisions, unreadable text, missing figures, or answer/explanation inconsistencies were observed in the sampled pages. Sampled chart and table content appeared present and legible. This is a visual sample, not an exhaustive page-by-page human review; the render-check reports and hashes were checked across their full manifests. The visual judgment is limited to the provided rendered pages and display scale.

Signed: GPT-6
