# Calculus BC form 4 draft review

The [ledger](checks.yaml) binds all 48 [frozen slots](../../../blueprints/calculus-bc/bc-4.yaml)
at revision `bc-2027-r1` to 42 multiple-choice answers and 22 written parts.
It records 26 exact checks, 16 numerical checks, seven structural checks and
15 editorial decisions. All 11 figures, 54 rubric points and 108 scoring
examples are included. Blind solving, measured time and replay of the 23
calculator steps across 16 active paths belong to #393.

## Planned time

| Module | Questions | Calculator | Planned seconds | Window in seconds |
| --- | ---: | --- | ---: | ---: |
| MCQ A | 29 | Off | 3,420 | 3,720 |
| MCQ B | 13 | Graphing | 2,160 | 2,280 |
| Written A | 2 | Graphing | 1,620 | 1,800 |
| Written B | 4 | Off | 3,240 | 3,600 |

Each written question allows 810 seconds. The two written modules leave three
and six minutes respectively to check work and change pages. These are estimates.

## Authorship and decisions

GPT-6 Luna drafted all 48 questions. E003 records original authorship across
the 64 rows. GPT-6.2 Sol revised the following drafts and completed their
checks. Luna completed the other checks and made further editorial corrections.
GPT-6.3 Astra integrated the batches, registry and ledger, adjusted the
region labels and clarified decimal credit. The independent keyed reviewer
was GPT-6.1 Terra. All four lines share a provider.

| Questions | Sol revisions |
| --- | --- |
| MCQ A07 and A18–24 | `62fa135f`, `92e7b6f8` |
| MCQ B01–06 and B10–13 | `39734f62`, `c0c3515f` |
| Written A02, B01–04 | `5fd4a229`, `0e565be1`, `89ddc82a` |

An author annotated the first hand-section review. We excluded that copy
and commissioned a fresh review of all 29 questions. Later decisions apply
only to the affected hashes.

- The [fresh review](editorial/terra-a2.md) and [eleven corrections](editorial/terra-a3.md)
  cover each hand question. A18 and A25 now show the actual values.
  The validator rejects unresolved placeholders, including those in written parts.
- The [graphing review](editorial/terra-b.md) and [graph and speed recheck](editorial/terra-delta.md)
  cover the remaining 13 choices. The [formula review](editorial/terra-formulas.md)
  confirmed A05's four mean-value points, the revised A16 derivative and exact-value credit.
  The [next review](editorial/terra-last.md) confirmed the conditional-series wording.
- The [written review](editorial/terra-frq.md) and [scoring recheck](editorial/terra-frq2.md)
  led to an expanded figure window and revised criteria for exact values,
  three decimals, additional digits and units. The [interval and volume review](editorial/terra-final.md)
  verified the alternative volume integral. The [last recheck](editorial/terra-rates.md)
  confirmed that all three scoring points recognize cylindrical shells with
  vertical bounds 0 to 4 and washers with horizontal bounds 0 to 2. It also
  confirmed the printed gain and loss expressions in B09.

## Comparison across four forms

The detector covered 168 multiple-choice questions and 89 written parts.
No duplicates needed a waiver. Of 26 potential leaks, 23 belonged to the
earlier forms. The [regression](../../../tests/test_dupes_math.py) preserves
the three new decisions. In A17 the two digits 4 match the coordinate
(4, 4) in a line diagram in B13. That point gives no endpoint test.
B11's explanation and two options in A16 use derivative notation at zero.
The options offer opposite concavity signs for a semicircle and give no
Taylor coefficient for cosine.

The keyed reviews found a similarity outside those text matches. A17 and
written B04(b) originally used the same convergence argument after reflecting
the variable. A17 now uses factorial coefficients. Its terms fail to approach
zero at both endpoints, while B04(b) requires an alternating-series argument
at one end. The [recheck](editorial/terra-final.md) closed the finding.

The [number comparison](../../../tests/bc_number_screen.py) looks in both
directions and ignores signs. Of 28,736 possible ordered comparisons involving
this form, 9,479 shared at least one value. There were 1,207 within this form
and 3,063, 2,607 and 2,602 with forms 1, 2 and 3 respectively. The ledger
records a contextual decision for every item or part. Reviewers grouped
candidates by task and looked at related methods and values. They did not
separately adjudicate every number match. Algebraically equivalent prompts
may evade the automated screen.

## Print evidence

All 3,816 archived files matched commit `5aab5f5d6afedffda305ec989aa422eeb0352095`.
Each size passed 121 checks when rendered and 108 on the separate check
of the existing output. The 15 PDFs per size cover 68 pages on A4 and 73
on Letter. Luna inspected all 141 pages at `bc28aacb`, then the five changed
pages per size at `49b2ee40` and the B09 page in each final booklet.
Letter MCQ A page 7 has substantial writing space after A17. Page 8 keeps
the A18 table and all four graph choices together. No clipping or answer
exposure was found. Physical printing and assistive technology remain untested.

The archive preceded the ledger import. Its 155 missing screen entries
are filled in the draft ledger. No question changed during that import.

| Evidence | SHA-256 |
| --- | --- |
| Item and part hash map | `44a7b25dcb2a549aec8a3a598af29cf18f2104a4f1cb1defe80959b14bd34bd3` |
| Compiled plan | `ebcab3b71addd8acf617c05fc7fd13142e9db9e5924d803484d68654edb68904` |
| [Inventory of 72 files](proof.sha256) | `fa9f62c52503238e3724e23fdae64751d9616f5b69cb95ee5d84059d7b58dd34` |
| Number matches | `dd6e83c9a90a4a1443d56de8b8a23252f23f41c547db5df4afd34c67f59febd7` |

## Reproduction

Run from this draft revision. The assembler discards screens if any item
hash changes and refuses to overwrite later solve evidence.

```sh
set -eu
proof=$(mktemp -d)
export PYTHONPATH=tools:tests
uv run --offline apcy blueprint bc items check bc-4
uv run --offline apcy blueprint bc items figures bc-4
uv run --offline apcy blueprint bc items hashes bc-4 > "$proof/hashes.yaml"
uv run --offline python tests/assemble_bc4_checks.py > "$proof/author.yaml"
cmp "$proof/author.yaml" reviews/calculus-bc/bc-4/checks.yaml
uv run --offline apcy blueprint bc ledger "$proof/author.yaml" --hashes "$proof/hashes.yaml"
uv run --offline apcy blueprint bc items projection bc-4 > "$proof/projection.yaml"
uv run --offline apcy blueprint bc conform "$proof/projection.yaml" --complete
uv run --offline apcy blueprint bc keys "$proof/projection.yaml" --complete
uv run --offline apcy dupes items/calculus-bc --out-dir "$proof/dupes"
uv run --offline python tests/bc_number_screen.py bc-4 > "$proof/matches.tsv"
uv run --offline apcy blueprint bc items plan bc-4 -o "$proof/src"
uv run --offline apcy compile-plan "$proof/src" -o "$proof/compiled"
```

For print, use the repository PDF image with the same offline environment and
run the following commands from the proof directory, with the source at `src`.

```sh
for size in a4 letter
do
    uv run --no-sync apcy render src -o "pdf-$size" --paper "$size"
    uv run --no-sync apcy render src -o "pdf-$size" --paper "$size" --check
done
find src compiled pdf-a4 pdf-letter -type f ! -name '*.log' -print0 |
    LC_ALL=C sort -z | xargs -0 sha256sum > inventory.sha256
sha256sum hashes.yaml inventory.sha256
```
