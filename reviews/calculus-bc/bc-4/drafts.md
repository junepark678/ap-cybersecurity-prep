# Calculus BC form 4 draft review

Historical draft at `d11a882a`. For the final questions, proof inventory and
replay instructions, see the [qualification report](revision.md).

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
  verified the alternative volume integral. The [rate recheck](editorial/terra-rates.md)
  confirmed that all three scoring points recognize cylindrical shells with
  vertical bounds 0 to 4 and washers with horizontal bounds 0 to 2. It also
  confirmed the printed gain and loss expressions in B09.
- After PR review, Astra aligned the example checks and exported guidance with
  the unrounded decimal prefix. The volume criterion accepts any equivalent
  correct integral and its evaluation. Washers and shells are examples.
  Terra's [export recheck](editorial/terra-export.md) covers the revised
  A01(b) hash, the two rounding cases and the prior screening decisions.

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

The initial 3,816 archived files matched commit `5aab5f5d6afedffda305ec989aa422eeb0352095`.
Each size passed 121 checks when rendered and 108 on the separate check
of the existing output. The 15 PDFs per size cover 68 pages on A4 and 73
on Letter. Luna inspected all 141 pages at `bc28aacb`, then the five changed
pages per size at `49b2ee40` and the B09 page in each final booklet.
Letter MCQ A page 7 has substantial writing space after A17. Page 8 keeps
the A18 table and all four graph choices together. No clipping or answer
exposure was found. Physical printing and assistive technology remain untested.

The original proof preceded the import of 155 screen entries. After PR review,
all 3,829 archived files in the revised proof matched
`d132afbe35792d418e814affb46a0dc159c11ac1`. Only A01(b) changed item hash.
The ledger and keyed recheck cover that revision. The 9,479 numeric matches
reproduced byte for byte.

Luna compared both sizes for all four forms against their prior proofs.
All 968 render checks passed. Of 120 PDFs, only the eight written A scoring
guides changed. The other 112 PDFs matched byte for byte. Raster comparison
at 110 dpi covered pages 1–2 for forms 1 and 2, page 2 for form 3 and pages
1–3 for form 4, with no clipping or collisions. Longer answers start with
the unrounded prefix even when a three-place rounded answer is also valid.
For example, 1.067 earns credit at three places while 1.0679 does not.

The rebuilt packages below update the exported scoring guidance. The original
qualification archives and blind scores for forms 1–3 remain intact. Their
student material, keys and source item hashes are unchanged. Reproduce each
inventory with the commands below using the corresponding form ID.

| Form | Compiled plan SHA-256 | Inventory SHA-256 |
| --- | --- | --- |
| 1 | `6cfa12166b5e9a974a2954d9d500d5788cdedebc6d8fc0012ea1a7591b088093` | `d49566df9ed6c2c746bba5867259d4bc07e3aff524bd29c1f18f9a6a61b3bac9` |
| 2 | `db91b2d2570dbce69425175d499c6c6062c87f99c3e8c0c5635c78f803deb800` | `28379b000c5ee195aab8df9dceae6fe45c43c52df90f336a75a41f88ec0f0010` |
| 3 | `94bc845dfe73cbfcdeae39b895598e026f890d781a7fc4e6b95ac119c3b1e75a` | `52863d2a6de3c9013512cc6f93ec5b34e49a396a291bef2996bfc11252e23dcb` |

The current Form 4 evidence follows.

| Evidence | SHA-256 |
| --- | --- |
| Item and part hash map | `833296d907c0b5ba1092ccbe423ae3a911d4c9da4e6d1c7820a4c7df03588a04` |
| Compiled plan | `a70080b7f1d2c1d21aaeb59b33c55df3dae86c3e7e77c66b1f17ddfc05f47168` |
| [Inventory of 72 files](proof.sha256) | `a4f2e0d92b94debadf19295a31bded5a18cc6b98faac68d871e1b001fd32f60b` |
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
