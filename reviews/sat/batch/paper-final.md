# Print 7 recheck

## Scope and commands

Checked the `sat-2` and `sat-4` artifact bundles prepared for revision `707fb06a8aede9ab745e3f0e8780c32157f16e2c`. Verified each `proof.sha256` from its bundle directory with `sha256sum --quiet -c proof.sha256`; both passed.

Read the A4 and Letter `render-check.json` manifests and booklet/review build logs. Each manifest has 177 checks and 0 failures. For each paper and size, all six booklet PDFs and six review PDFs were present. Page totals (booklet/review) were: sat-2 A4 61/30; sat-2 Letter 66/33; sat-4 A4 60/32; sat-4 Letter 61/33. Across the 12 booklet/review logs per paper and size, there were 0 TeX errors and 0 LaTeX warnings.

Located target pages with `pdftotext -layout`; rasterized each full page with `pdftoppm -r 300 -png -singlefile` and inspected all 12 images (booklet and review, A4 and Letter, including any continuation page if present). Page locations:

| Item | A4 booklet | A4 review | Letter booklet | Letter review |
|---|---:|---:|---:|---:|
| sat-2-r1-q22 | 11 | 5 | 11 | 5 |
| sat-4-r2-upper-q03 | 2 | 1 | 2 | 1 |
| sat-4-r2-upper-q19 | 10 | 5 | 10 | 5 |

## Findings

- **sat-2-r1-q22:** Rendered passage and all four answer choices match the revised item. Key is **A** in source and review. The subject-auxiliary inversion wording is intact. Booklet and review item/explanation fit within the inspected pages in both sizes; labels A–D appear in order and are readable.
- **sat-4-r2-upper-q03:** Rendered passage and all four revised evidence-assessment choices match the item. Key is **A** in source and review. The distinction between design attribution, unknown painter, and undetermined execution year is preserved. Item and review rationale fit on the inspected pages in both sizes; labels A–D are ordered and readable.
- **sat-4-r2-upper-q19:** Rendered passage and choices match the revised item. Key is **A** in source and review (`for whom`). Item and review rationale fit on the inspected pages in both sizes; labels A–D are ordered and readable.

No clipping, overlap, missing text, or layout defect was visible on the inspected pages. Text extraction agreed with the source wording and keys.

## Limits

This was an offline artifact, hash, log, extracted-text, and rendered-page check for the three named items and their booklet/review contexts. It does not establish correctness of unrelated items or content, or physical printer output.
