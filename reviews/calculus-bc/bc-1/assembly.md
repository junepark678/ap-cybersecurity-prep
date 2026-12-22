# BC-1 assembly and print proof

> This is the pre-comparison record available at `740f86ab`. See the
> [bank review](../batch/bank.md) for current hashes, decisions and print proofs.

The source for this proof is commit `97fa5b0988ef1ae4159462e643da26db9c774d36`.
The compiled plan digest is `d7a126a8f5443b392dcc744ca95e403ed24a8a75732711e09a31a640cf4c8d6f`.
The [review ledger](checks.yaml) identifies each independent solve and adjudication. The
[authoring guide](../../../docs/drafting/calculus-bc-authoring.md) and
[duplicate tests](../../../tests/test_dupes_math.py) record the clue-screen decisions.

Each multiple-choice solution stays with its question label and answer. Written solutions keep
their heading with the opening paragraph. A page break can separate criteria, but it cannot
separate a criterion from its earned and unearned examples. Review findings for the rendered
pages are tracked in [#357](https://github.com/junepark678/ap-cybersecurity-prep/issues/357).

## Reproduction

Run from the repository root with the documented `apcy-pdf` container built from
`.github/pdf.Dockerfile` at the source revision above.

```sh
set -eu
CACHE_ROOT="${XDG_CACHE_HOME:-$HOME/.cache}"
mkdir -p "$CACHE_ROOT"
PROOF="$(mktemp -d "$CACHE_ROOT/apcy-bc1-proof.XXXXXXXX")"
mkdir -p "$PROOF/tmp"
uv run apcy blueprint bc items check bc-1
uv run apcy blueprint bc items projection bc-1 > "$PROOF/projection.json"
uv run apcy blueprint bc conform "$PROOF/projection.json" --complete
uv run apcy blueprint bc keys "$PROOF/projection.json" --complete
uv run apcy blueprint bc items hashes bc-1 > "$PROOF/item-hashes.yaml"
uv run apcy blueprint bc ledger reviews/calculus-bc/bc-1/checks.yaml \
  --hashes "$PROOF/item-hashes.yaml" --complete
uv run apcy dupes items/calculus-bc
uv run apcy blueprint bc items plan bc-1 -o "$PROOF/source"
uv run apcy compile-plan "$PROOF/source" -o "$PROOF/package"
podman run --rm -v "$PWD:/src:ro" -v "$PROOF:/proof:rw" -w /src \
  -e TMPDIR=/proof/tmp -e UV_PROJECT_ENVIRONMENT=/proof/venv \
  -e UV_PYTHON_DOWNLOADS=never apcy-pdf bash -lc \
  'uv run apcy render /proof/source -o /proof/pdf-a4 --paper a4 && \
   uv run apcy render /proof/source -o /proof/pdf-a4 --paper a4 --check && \
   uv run apcy render /proof/source -o /proof/pdf-letter --paper letter && \
   uv run apcy render /proof/source -o /proof/pdf-letter --paper letter --check'
(cd "$PROOF" && find source package pdf-a4 pdf-letter -type f ! -name '*.log' -print0 | LC_ALL=C sort -z | \
  xargs -0 sha256sum > content-sha256.txt)
sha256sum "$PROOF/content-sha256.txt"
```

All item, complete conform, complete keys, complete ledger, and duplicate checks passed. The ledger
has 65 rows. Duplicate screening covered 42 MCQ items and 23 FRQ parts, with 0 failing, waived, or
reported and 18 leak candidates. Compile-plan reported the digest above. The source plan is 49,011
bytes (SHA-256 `75a12ec8358f66e307a94586e3fd5681cde5540cfad36d1188b1d9e3f0ad849f`). The compiled
package has 17 files. `package/plan.js` is 6,365 bytes (SHA-256
`2ffa7e4802fca610e41a623b840afeb40ae88ba514cc7c4333ca28945f2cab9d`).

Both render runs and both explicit `--check` runs passed with zero failures across all 15 documents
at each size. The A4 `review-mcq-a` is five pages and Letter is five pages. Extracted text starts
pages 2–5 with complete item/answer/solution groups (A4 questions 8, 15, 21, 27 and Letter questions
7, 13, 20, 25). No page begins partway through an MCQ solution. The local tally prints module totals 29,
13, 18 and 36, then choice total 42 and written total 54, with a blank for the estimate and the
formula `50 × (choice / 42) + 50 × (written / 54)`. Judge all written criteria before computing
the local estimate. Round only the final result to the nearest tenth, with ties rounded up.

| PDF | A4 pages / bytes | Letter pages / bytes |
|---|---:|---:|
| booklet-mcq-a | 9 / 99,716 | 11 / 101,483 |
| sheet-mcq-a | 3 / 17,786 | 3 / 17,816 |
| review-mcq-a | 5 / 55,235 | 5 / 55,318 |
| booklet-mcq-b | 5 / 61,926 | 6 / 62,690 |
| sheet-mcq-b | 2 / 14,981 | 2 / 15,001 |
| review-mcq-b | 3 / 41,019 | 3 / 40,935 |
| booklet-frq-a | 3 / 27,433 | 3 / 27,488 |
| sheet-frq-a | 1 / 12,888 | 1 / 12,879 |
| responses-frq-a | 9 / 22,814 | 9 / 22,828 |
| review-frq-a | 3 / 41,009 | 3 / 41,067 |
| booklet-frq-b | 5 / 40,603 | 5 / 40,580 |
| sheet-frq-b | 1 / 13,665 | 1 / 13,656 |
| responses-frq-b | 16 / 27,662 | 16 / 27,625 |
| review-frq-b | 7 / 70,576 | 7 / 70,574 |
| local-tally | 1 / 15,500 | 1 / 15,466 |
| **Total** | **73 / 562,813** | **76 / 565,406** |

`content-sha256.txt` covers the source, compiled package, PDFs and print inventories. It omits
run-specific TeX logs. Its SHA-256 is `0dd62d16613ec6dc12f8f65d3c70cc28f799a631ef7aab3b413edbeec16ee811`.
