# BC-1 assembly and print proof

Assembly and print proof from source commit `175955a93a664afef5084a6db33dc1fc9813e41a`, based on
`f7d6ae2846bdc5202392d09f915a8dc70637c6a0`. This commit changes review-key pagination, the local
practice tally, and this proof record. It does not change authored items, answer keys, the ledger,
item hashes, or history. The compiled plan digest is
`d7a126a8f5443b392dcc744ca95e403ed24a8a75732711e09a31a640cf4c8d6f`.

## Reproduction

Run from the repository root with the `apcy-pdf` image built from `.github/pdf.Dockerfile`. `PROOF`
is created before any command redirects output. `TMPDIR` and the container's Python environment
both live under the proof directory, so rendering does not use `/tmp` for its working files.

```sh
CACHE_ROOT="${XDG_CACHE_HOME:-$HOME/.cache}"
mkdir -p "$CACHE_ROOT"
PROOF="$(mktemp -d "$CACHE_ROOT/apcy-bc1-proof.XXXXXX")"
mkdir -p "$PROOF/tmp"

TMPDIR="$PROOF/tmp" uv run apcy blueprint bc items plan bc-1 -o "$PROOF/source"
TMPDIR="$PROOF/tmp" uv run apcy compile-plan "$PROOF/source" -o "$PROOF/package"

podman run --rm -v "$PWD:/src:ro" -v "$PROOF:/proof:rw" -w /src \
  -e TMPDIR=/proof/tmp -e UV_PROJECT_ENVIRONMENT=/proof/venv \
  -e UV_PYTHON_DOWNLOADS=never apcy-pdf bash -lc \
  'uv run apcy render /proof/source -o /proof/pdf-a4 --paper a4 && \
   uv run apcy render /proof/source -o /proof/pdf-a4 --paper a4 --check && \
   uv run apcy render /proof/source -o /proof/pdf-letter --paper letter && \
   uv run apcy render /proof/source -o /proof/pdf-letter --paper letter --check'

(cd "$PROOF" && find source package pdf-a4 pdf-letter -type f -print0 | sort -z | \
  xargs -0 sha256sum > proof-sha256.txt)
sha256sum "$PROOF/proof-sha256.txt"
```

The source plan is 49,011 bytes (SHA-256
`75a12ec8358f66e307a94586e3fd5681cde5540cfad36d1188b1d9e3f0ad849f`). The compiled package has
17 files; `package/plan.js` is 6,365 bytes (SHA-256
`2ffa7e4802fca610e41a623b840afeb40ae88ba514cc7c4333ca28945f2cab9d`). `proof-sha256.txt` records
every file under `source/`, `package/`, `pdf-a4/` and `pdf-letter/`; its digest for this proof is
`27ee9514492f366015244651f3c14aee0be6ceacefebc555aa96a33ad431d387`.

## Inventory and checks

The source has 42 keyed multiple-choice items and 6 free-response questions (48 total). The
multiple-choice denominator is 42 keyed items; the rubric denominator is 54 points. The tally
prints those totals separately and gives the local estimate formula, judged only after every
criterion is marked. It retains each module's raw tally. No official score scale is printed.

| PDF | A4 pages / bytes | Letter pages / bytes |
|---|---:|---:|
| booklet-mcq-a | 9 / 99,716 | 11 / 101,483 |
| sheet-mcq-a | 3 / 17,786 | 3 / 17,816 |
| review-mcq-a | 5 / 55,445 | 5 / 55,417 |
| booklet-mcq-b | 5 / 61,926 | 6 / 62,690 |
| sheet-mcq-b | 2 / 14,981 | 2 / 15,001 |
| review-mcq-b | 3 / 40,966 | 3 / 41,048 |
| booklet-frq-a | 3 / 27,433 | 3 / 27,488 |
| sheet-frq-a | 1 / 12,888 | 1 / 12,879 |
| responses-frq-a | 9 / 22,814 | 9 / 22,828 |
| review-frq-a | 3 / 41,095 | 3 / 41,121 |
| booklet-frq-b | 5 / 40,603 | 5 / 40,580 |
| sheet-frq-b | 1 / 13,665 | 1 / 13,656 |
| responses-frq-b | 16 / 27,662 | 16 / 27,625 |
| review-frq-b | 7 / 70,523 | 7 / 70,642 |
| local-tally | 1 / 15,290 | 1 / 15,272 |
| **Total** | **73 / 562,793** | **76 / 565,546** |

Both render and explicit `--check` runs passed with zero failures. The checks cover source leakage,
typesetting, canonical print plans, PDF metadata, fonts, extracted text, references and page
inventories. The per-file SHA-256 list and both `pages.json` inventories are kept in the proof
directory. Visual re-review of the updated Letter and A4 review pages is pending.
