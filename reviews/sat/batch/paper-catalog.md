# Form 5 catalogue question and page check

The final print check passed for source revision `3f9e492a`. The initial host check below found a reproducible toolchain difference. The check used Pandoc 3.14 with document API 1.23.1.2. The pinned PDF container uses Pandoc 2.17.1.1 with API 1.22.2.1. Each document includes this version array before hashing.

GPT-6 compared the canonical plans produced from the same source by `apcy.pdf`. Only the 22 projections per size differed. Using the container API version as the sole change to the host projection inputs reproduced both stored plans byte for byte. The independent check in the pinned container then passed for each size, including canonical plan, inventory, page references and page checks. All 146 hashes still matched. No proof files changed.

To repeat from the checkout, set `PROOF` to the absolute path of the Form 5 proof directory. Use the PDF image identified in the [bank report](all-forms.md) and the locked Python environment.

```bash
podman run --rm --pull=never --network=none \
  -v "$PWD:/src:ro" -v "$PROOF:/out:ro" \
  -e PYTHONPATH=/src/tools:/src/.venv/lib/python3.12/site-packages \
  localhost/apcy-pdf bash -eu -c '
  for size in a4 letter; do
    python -m apcy.cli render /out/source -o "/out/pdf-$size" --paper "$size" --check
  done'
(cd "$PROOF" && sha256sum --quiet -c proof.sha256)
```

## Initial host check and visual inspection by GPT-6 Luna

The observation below predates the retest above.


## Verification record

- Proof integrity: all 146 entries in `proof.sha256` verified with `sha256sum -c` from the proof root.
- Render checks: `apcy render source -o pdf-a4 --paper a4 --check` and `apcy render source -o pdf-letter --paper letter --check` each reported one failure: the stored `print-plan.json` differs from the current canonical plan. All remaining recorded checks passed, including PDF metadata, fonts, text, references, leak checks, inventories, and page inventories.
- Targeted visual coverage: rendered at 300 dpi and inspected booklet pages 11–12 and review page 5 for both A4 and Letter. These contain `sat-5-r2-upper-q22` and adjacent continuation/content. The booklet question and answer choices remain together; review marks the item “Unscored practice item.” Type, punctuation, spacing, and page fit were legible, with no clipping or overprint observed. The costume catalog scenario wording is consistent across the booklet and source.

## Commands

Run from the proof root, with `TMPDIR` set to a writable check directory:

```sh
sha256sum -c proof.sha256
uv run apcy render source -o pdf-a4 --paper a4 --check
uv run apcy render source -o pdf-letter --paper letter --check
pdftoppm -f 11 -l 12 -r 300 -png pdf-a4/booklet-r2-upper.pdf $TMPDIR/a4-booklet
pdftoppm -f 11 -l 12 -r 300 -png pdf-letter/booklet-r2-upper.pdf $TMPDIR/letter-booklet
pdftoppm -f 5 -l 5 -r 300 -png pdf-a4/review-r2-upper.pdf $TMPDIR/a4-review
pdftoppm -f 5 -l 5 -r 300 -png pdf-letter/review-r2-upper.pdf $TMPDIR/letter-review
```

## Limits

The render checks are read only and do not regenerate outputs. This host run failed the canonical print-plan check in both paper sizes. The pinned-container retest above resolved that discrepancy. Visual inspection covered the target question pages and adjacent page content, not every page in the proof. Temporary page images were removed after inspection.
