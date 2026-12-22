# Calculus BC form 3 draft review

> This is the pre-comparison record available at `740f86ab`. See the
> [bank review](../batch/bank.md) for current hashes, decisions and print proofs.

The [ledger](checks.yaml) accounts for the 48 [frozen slots](../../../blueprints/calculus-bc/bc-3.yaml)
at revision `bc-2027-r1`. It binds 42 multiple-choice answers and 22 written parts
to their worked solutions, eight figures, 54 scoring decisions and 108 examples.
The keyed reviews cover all 64 current hashes. The [assembly review](revision.md) covers blind
solutions, measured times, replay of 19 steps across 16 active calculator paths
and final package and paper comparisons. This record describes the earlier draft.

## Planned time

| Module | Questions | Calculator | Planned seconds | Window in seconds |
| --- | ---: | --- | ---: | ---: |
| MCQ A | 29 | Off | 3,375 | 3,720 |
| MCQ B | 13 | Graphing | 2,160 | 2,280 |
| Written A | 2 | Graphing | 1,620 | 1,800 |
| Written B | 4 | Off | 3,240 | 3,600 |

The six written questions each allow 810 seconds of work, leaving three and
six minutes respectively in the two modules for checking work and changing pages.
The estimates come from the frozen tasks. The later model sittings do not establish human pace.

## Authorship and review

The ledger assigns original authorship. E003 covers 60 rows by GPT-6 Luna.
E004 covers the four questions A05–08 originally written by GPT-6.2 Sol.
The two events refer to the same full hash inventory. GPT-6.1 Terra conducted
the independent keyed reviews. These are separate model lines from one provider.

| Questions | Draft and subsequent work |
| --- | --- |
| A01–08 | Luna drafted the first four. Sol revised them and wrote the next four, including the midpoint graph, in `e9867fae`. |
| A09–20 | Luna drafted the items. Sol corrected the tangent graph, trigonometric and rate tasks in `5172ad6e`, then the sign graph and limit in `e0a69070`. |
| A21–29 | Sol completed Luna's graph choices, convergence, integration, and polar drafts in `723ee638` and `a1e998b1`. |
| B01–13 | Sol completed Luna's B01–04 and B08–10 in `4b10af0e` and `69f8902a`. Luna wrote and checked B05–07 and B11–13, with further corrections in `815ac206` and `6c3084d1`. |
| Written A01–02 | Sol revised Luna's motion questions, including the calculator values and parametric path, in `b68dddb2` and `34f183c2`. |
| Written B01–04 | Sol revised Luna's table, arc length and ladder drafts in `db9d780a` and `fc3f9ef7`. Luna completed the series problem and the final wording and scoring revisions. |

The following decisions apply to the hashes shown in each report. Later
decisions supersede only the affected items or parts.

- [Hand-solved items](editorial/terra-a.md) and [graphing items](editorial/terra-b.md)
  cover every key and alternative. The [table and derivative recheck](editorial/terra-recheck.md)
  covers A07, A20, B03 and B12. Numeric-first tables now announce the column
  labels. A point derivative is a numerical probe. B11's revised Euler estimate
  of 1.4592 rounds to 1.459 with room on both sides of the rounding boundary.
- The [written review](editorial/terra-frq.md), [scoring review](editorial/terra-scoring.md)
  and [Euler and scoring follow-up](editorial/terra-latest.md) led to explicit
  rounding, unit conversion, endpoint and follow-through rules. A01(c) accepts
  the rounded reversal time used in part (a).
- The [ladder and series review](editorial/terra-final.md) closed the ladder
  interpretation and interval findings. The [last recheck](editorial/terra-endpoint.md)
  confirmed B04(c). A student who correctly justifies divergence at a consistently
  carried endpoint can earn c2. Only an exact, justified sum of a convergent series
  earns c3. At the correct left endpoint that sum is −ln 2.

## Clues and duplicate decisions

The three-form comparison at `91d744c4` included 126 choices and 67 written
parts. No pair reached the reporting threshold or required a waiver. Of 23
potential answer leaks, 18 belong to the earlier form 1 inventory. All five
new matches come from the decimal answer 5.0 in A23. The digits match the
midpoint graph coordinate (5, 0) and part of (0.5, 0.25) on the shared
particle path. Neither graph indicates where to split the absolute value
integral. The [regression](../../../tests/test_dupes_math.py) pins all five.

Terra examined each form 3 item or part against related tasks and recorded
the reasoning in the ledger screens. The initial compact views omitted some
displays and parts. The additional numeric pass used the actual prompts,
including display math, shared text, parts, figure descriptions and SVG labels.
It compared answers with prompts in both directions. Among 20,544 directed
comparisons involving form 3, 7,234 shared a number. Of these, 1,312 were
within form 3, 3,282 involved form 1 and 2,640 involved form 2. The detector
compares absolute values, so signs can differ. Small indices, coefficients
and axis labels account for many matches. The contextual review grouped
matches by task, with particular attention to the following cases.

- The 50 gram result for A04 matches an implicit equation's constant in form 1.
  The vector path's ordinate 2.25 recurs as a fraction in two earlier solutions.
  Neither supplies the required geometric sum or a vector operation.
- B13 asks for an area integral using the smaller of two positive radii expressed
  with an absolute value. Form 2 B12 requires evaluating
  a split numerical area for a circle and a cardioid. The polar skill is shared,
  but the formulas, crossings and required answers differ.
- Written B02(d) now asks about the length along both floor and wall. The top's
  signed rate in (a) is only one component of the answer. Written B04(c) now
  asks for a convergence decision before any summation. No result of either
  endpoint test in (b) appears in the prompt.
- A separate comparison using form 2's revised A19 from `1a4081e4` returned
  7,240 overlaps. The 35 removed and 41 added rows all involve A19. Its changed
  coefficients and powers cannot identify an answer in form 3 or supply the
  second parametric differentiation step in form 2.

The numeric screen cannot recognize every algebraic equivalent. The keyed
reading was selective across forms. No material clue or duplicate remains
among the reviewed candidates.

## Paper evidence

All 3,571 files in the archived source matched `91d744c4`. Each paper size
passed 121 render checks over 15 PDFs, with 68 pages on A4 and 70 on Letter.
Luna examined contact sheets of all pages at `453bd986`, enlarged selected
dense pages and inspected each of the five changed pages per size at
`6f430f3a`. The only further page change was page 5 of the written B scoring
guide in each size. Its revised c2 and c3 text was legible. No physical printer
or assistive technology trial was part of this review.

The source export predates the ledger decisions. Its 154 missing-screen
diagnostics are resolved by the entries in this draft ledger. No authored item
changed after the export.

| Evidence | SHA-256 |
| --- | --- |
| Item and part hash map | `3646b02a89b5981e8b61b6a0cecd77118c3bc7cc3b14246095e41da715b1c71f` |
| Compiled plan | `c9cc2e3051aaef83746af698685be630f75d376d790467a7f0847afc2e2e1beb` |
| [Inventory of 66 files](proof.sha256) | `254e44981225f21878eae05797092b2ba5abd70dbd2d8ca53e9a0d6447948968` |
| Number matches at `91d744c4` | `3f998bcdca2d0fcd29a335a0d80777fa07f67935f0ceede82a5e60bf76432ad9` |
| Number matches with revised A19 | `ae8093dd6e20421a5c0b505c7fdd8325f02c0c89e68a4a3ba05a6f53c4310137` |

## Reproduction

Use the draft checkout for the ledger comparison. The assembler discards
screens on any changed item hash and refuses to overwrite solve evidence.
The 64 records include 27 exact checks, seven structural checks, 16 numerical
checks and 14 editorial decisions.

```sh
set -eu
proof=$(mktemp -d)
export PYTHONPATH=tools:tests
uv run --offline apcy blueprint bc items check bc-3
uv run --offline apcy blueprint bc items figures bc-3
uv run --offline apcy blueprint bc items hashes bc-3 > "$proof/hashes.yaml"
uv run --offline python tests/assemble_bc3_checks.py > "$proof/author.yaml"
cmp "$proof/author.yaml" reviews/calculus-bc/bc-3/checks.yaml
uv run --offline apcy blueprint bc ledger "$proof/author.yaml" --hashes "$proof/hashes.yaml"
uv run --offline apcy blueprint bc items projection bc-3 > "$proof/projection.yaml"
uv run --offline apcy blueprint bc conform "$proof/projection.yaml" --complete
uv run --offline apcy blueprint bc keys "$proof/projection.yaml" --complete
uv run --offline apcy dupes items/calculus-bc --out-dir "$proof/dupes"
uv run --offline python tests/bc_number_screen.py bc-3 > "$proof/matches.tsv"
uv run --offline apcy blueprint bc items plan bc-3 -o "$proof/src"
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
