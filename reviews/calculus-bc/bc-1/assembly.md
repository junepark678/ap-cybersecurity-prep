# BC-1 assembly and print proof

Mechanical assembly of the frozen BC-1 source at `f7d6ae2846bdc5202392d09f915a8dc70637c6a0` (branch `bcd0-6-bc1-proof`). Authoring records and ledger states were not changed. Generated proof root: `/home/june/.cache/apcy-bc1-proof-f7d6ae28`.

## Reproduction

From the repository root, with the documented PDF image `apcy-pdf` built from `.github/pdf.Dockerfile`:

```sh
uv run apcy blueprint bc items check bc-1
uv run apcy blueprint bc items projection bc-1 > "$PROOF/projection.json"
uv run apcy blueprint bc conform "$PROOF/projection.json" --complete
uv run apcy blueprint bc keys "$PROOF/projection.json" --complete
uv run apcy blueprint bc items hashes bc-1 > "$PROOF/item-hashes.yaml"
uv run apcy blueprint bc ledger reviews/calculus-bc/bc-1/checks.yaml --hashes "$PROOF/item-hashes.yaml" --complete
uv run apcy dupes items/calculus-bc
uv run apcy blueprint bc items plan bc-1 -o "$PROOF"
uv run apcy compile-plan "$PROOF" -o "$PROOF/package"
podman run --rm -v "$PWD:/src:ro" -v "$PROOF:/proof:rw" -w /src \
  -e UV_PROJECT_ENVIRONMENT=/tmp/venv -e UV_PYTHON_DOWNLOADS=never apcy-pdf bash -lc \
  'uv run apcy render /proof -o /proof/pdf-a4 --paper a4 && \
   uv run apcy render /proof -o /proof/pdf-letter --paper letter'
podman run --rm -v "$PWD:/src:ro" -v "$PROOF:/proof:rw" -w /src \
  -e UV_PROJECT_ENVIRONMENT=/tmp/venv -e UV_PYTHON_DOWNLOADS=never apcy-pdf bash -lc \
  'uv run apcy render /proof -o /proof/pdf-a4 --paper a4 --check && \
   uv run apcy render /proof -o /proof/pdf-letter --paper letter --check'
```

All item, projection/conform, keys, ledger and duplicate checks passed: 48 items; 65 ledger rows; duplicate screen 42 MCQ items and 23 FRQ parts, 0 failing/waived/reported (18 leak candidates). Compile-plan reported digest `697cecfa7d63d6eca25d31cd5f5b4118fc5e1ccbce456bf9e5077a7730e90fb4`. The generated source plan is 49,032 bytes, SHA-256 `385bda59912408ec39755fb3594727caf3bbd5d81f1b07a0da5e245bbab8e791`. Compiled package has 17 files: 4 question modules, 4 answer modules, 8 figures and `plan.js` (6,386 bytes; SHA-256 `3d36dab2436d30e235a5b3c964e8de4a98718af5e9078eec0da55bc0330a7f9b`).

The container render and both explicit `--check` runs passed with 0 failures. Native host LuaLaTeX could not load Latin Modern font metrics; those failed native logs remain under `pdf-a4/failed/` as diagnostic evidence. The documented container toolchain produced the proofs successfully; successful rendering replaced the failed native scratch output.

## Inventory and parity

There are 42 MCQ questions and 6 FRQ questions (48 total): MCQ-A 29, MCQ-B 13, FRQ-A 2, FRQ-B 4. The answer-key JSON has matching IDs/counts in each module; the 42 MCQ keys are A 11, B 10, C 11, D 10. FRQ response booklets contain one response page per planned part, plus their contents page: 8 parts / 9 pages for FRQ-A, 15 parts / 16 pages for FRQ-B. Answer sheets cover their matching question ranges (1–29 and 30–42). The one-page local score tally matches plan point totals: MCQ-A 29, MCQ-B 13, FRQ-A 18 and FRQ-B 36. Print render checks passed the source leakage, canonical print-plan, LaTeX, metadata, fonts, text, references and leak checks for all 15 documents at both sizes.

| PDF | A4 pages / bytes | Letter pages / bytes |
|---|---:|---:|
| booklet-mcq-a | 9 / 100,614 | 11 / 102,447 |
| sheet-mcq-a | 3 / 18,610 | 3 / 18,643 |
| review-mcq-a | 5 / 56,083 | 5 / 56,167 |
| booklet-mcq-b | 5 / 62,656 | 6 / 63,454 |
| sheet-mcq-b | 2 / 15,739 | 2 / 15,757 |
| review-mcq-b | 3 / 41,799 | 3 / 41,713 |
| booklet-frq-a | 3 / 27,668 | 3 / 27,723 |
| sheet-frq-a | 1 / 13,593 | 1 / 13,586 |
| responses-frq-a | 9 / 23,278 | 9 / 23,298 |
| review-frq-a | 3 / 41,760 | 3 / 41,771 |
| booklet-frq-b | 5 / 40,899 | 5 / 40,876 |
| sheet-frq-b | 1 / 14,370 | 1 / 14,364 |
| responses-frq-b | 16 / 28,341 | 16 / 28,302 |
| review-frq-b | 7 / 71,508 | 7 / 71,773 |
| local-tally | 1 / 14,843 | 1 / 14,838 |
| **Total** | **73 / 571,761** | **76 / 574,712** |

Per-file SHA-256 digests for the 17 compiled files, all 30 PDFs, both page inventories and both render-check reports are in `/home/june/.cache/apcy-bc1-proof-f7d6ae28/proof-sha256.txt`; manifest SHA-256: `cbac1511f1f3b19be5b3fbc1a1d6ab40c93f97624a6a6af8d4b19ee075e5f99d`. No manual visual review has been performed; the PDFs and page inventories remain available in the proof root for that review. Page raster images were not generated.
