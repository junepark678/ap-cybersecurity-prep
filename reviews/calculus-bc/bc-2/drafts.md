# Calculus BC form 2 draft review

> Historical draft at `d8dd6c9f`. Use that revision for the draft reproduction below. The [checked form and retest](revision.md) supersede this snapshot.

The [ledger](checks.yaml) maps 48 questions to the [frozen slots](../../../blueprints/calculus-bc/bc-2.yaml)
at revision `bc-2027-r1`. It records 42 choices and 22 written parts, with 54 independent
point decisions and 108 scoring examples. All 48 questions are **drafted**. The keyed
editorial review covers all 64 current hashes. Blind solutions, pacing measurements,
calculator interface checks for the 13 recorded paths and final assembly remain for #381.

## Time budget

| Module | Questions | Calculator | Planned seconds | Window in seconds |
| --- | ---: | --- | ---: | ---: |
| MCQ A | 29 | Off | 3,375 | 3,720 |
| MCQ B | 13 | Graphing | 2,110 | 2,280 |
| Written A | 2 | Graphing | 1,620 | 1,800 |
| Written B | 4 | Off | 3,240 | 3,600 |

Each written question budgets 810 seconds across its parts. The remaining three
and six minutes in the two written modules allow for checking and page turns.
These figures are estimates. The ten-minute break follows MCQ B.

## Authorship and independent evidence

The ledger credits the original author of each question. Event E003 covers GPT-6 Luna's
51 rows and E004 covers GPT-6.2 Sol's 13 rows. Both refer to the same inventory digest,
the SHA-256 of the complete YAML output from `items hashes` below. The reports record
the keyed assessments by GPT-6.1 Terra and the findings at the revisions reviewed.
Read the latest assessment for each changed hash. A passing recheck supersedes an
earlier objection only for the revision it covers. All contributors are model lines
from one provider. This review supplies no independent student returns.

| Items | Original author | Implementation and subsequent edits |
| --- | --- | --- |
| MCQ A01–07 | Sol | `9c70213c`, Luna revised A01, A02 and the A06 squeeze |
| MCQ A08–15 | Luna | Sol completed the initial drafts in `958bfecd`, Luna revised A10 and A14 |
| MCQ A16–19 | Luna | `13f4c8a7`, Sol repaired the model, tasks and bindings in `438fd3e2` |
| MCQ A20–24 | Luna | `5e2c1572`, corrected error models and separated the square cross sections from written B01 |
| MCQ A25 | Luna | `136afb3b`, completed by Sol in `40805299` |
| MCQ A26–29 | Sol | `40805299`, Luna removed traversal answers from the polar description |
| MCQ B01–09 | Luna | Sol repaired the first four in `aebfeb2e` and B05–09 in `3f6a5665` |
| MCQ B10, B13 | Sol | `13946880`, Luna made the perpendiculars explicit in `e167ac0e` |
| MCQ B11–12 | Luna | `ae4a7e72`, revised common region and union alternative through `d4abbc05` |
| Written A01–02 | Luna | Sol corrected the rate and polar models in `08cfa70b` and `1f4b6053` |
| Written B01–02 | Luna | `41efade6` and `4197c357`, Sol revised method credit in `852cf6b4`, Luna revised follow-through and cumulative cooling |
| Written B03–04 | Luna | `839d5b83` and `1e3feaa0`, Sol finished B04 in `76a45887` |

GPT-6.3 Astra integrated these drafts, checked the polar readout, clarified independent
grading of the limit and bound the stated geometry to the diagram. The extra binding
at `80cca70c` leaves all 64 reviewed hashes unchanged.

- [MCQ A](editorial/terra-a.md) and [seven corrections](editorial/terra-a2.md)
  cover the domain, table, calculations, plausible errors and diagram descriptions.
- [MCQ B](editorial/terra-b.md) and [written questions](editorial/terra-frq.md)
  led to the [first joint recheck](editorial/terra-recheck.md). The revisions
  distinguish valid methods from incorrect work and score the evidence requested.
- [Method review](editorial/terra-methods.md) and [follow-through review](editorial/terra-final.md)
  cover verbal bracketing for the IVT, the cooling family, A14 and the two area tasks.
- [Changed questions](editorial/terra-delta.md) resolve the remaining cross-form
  and polar concerns. The [last recheck](editorial/terra-limit.md) confirms that
  the drop tends to 60 degrees Celsius and explicitly scores the correct model.
  A consistent limit from an incorrect model cannot earn d1. This honors the
  stand-alone part rule in [F3](../../../docs/drafting/calculus-bc-authoring.md).

## Duplicate and clue decisions

The two-form comparison covers 84 choices and 45 written parts. No pair reached
the reporting threshold. All 18 leak candidates were already pinned by
[the duplicate tests](../../../tests/test_dupes_math.py) within form 1. Six
are common series notation. Five combine adjacent 2 and 1 tokens, and seven
combine 2 and 2 tokens that do not denote the decimal 2.2.

The number screen compares each answer to the other prompts, shared text, figure
descriptions and plotted labels in both directions. The 64 new answers against
128 other prompts and 65 earlier answers against 64 new prompts give 12,352
directed comparisons. Exactly 4,522 pairs share at least one numerical token
after normalizing signs and simple fractions. The TSV digest is
`e1c301eee92d8824287978261af2771bfb5dcc6319a619da264c896ceb139fa5`.
Review grouped these by value and mathematical role. The ledger gives the individual
form 2 decisions. This lexical search cannot recognize every equivalent formula.

- In the reverse direction the fraction 9/4 matches an unrelated B10 ordinate
  of 2.25. Halves, small indices, axis ticks, coefficients and interval endpoints
  recur in unrelated tasks. The earlier crossing count 9, limit 10 and logistic
  numerator 12 coincide with diagram data or labels. The earlier 18 also occurs
  as a glaze target and a field row. None identifies the required operation.
- The open interval (3,8) in A01 comes from adjacent positive derivative intervals.
  The unrelated closed minimization domain [3,8] in form 1 supplies no derivative
  evidence. The matching endpoints are incidental.
- A06 now requires recovering the limit of a function after squeezing a linear
  transform. A14 uses both one-sided limits. Both preserve the plotted data for
  readers using a text description.
- A23 uses square slices over a different region from written B01. B12 switches
  the smaller radius at π/3 and uses symmetry. Written A02(a) subtracts squared
  radii on a single interval. Neither calculation supplies the other answer.
- Written B02(a) requires the equation outside the local field and reasoning
  about stability near equilibrium. Part (d) asks for cumulative cooling, so
  reading the flat field row alone earns no credit.

## Reproduction

Run from the repository root in the prepared offline environment. The dry run of
the assembler preserves manual screens only for an unchanged inventory. It cannot
overwrite independent solutions. The 64 records include 26 exact checks, 13
structural checks, 12 numerical checks and 13 editorial decisions.

```sh
set -eu
proof=$(mktemp -d)
export PYTHONPATH=tools:tests
uv run --offline apcy blueprint bc items check bc-2
uv run --offline apcy blueprint bc items figures bc-2
uv run --offline apcy blueprint bc items hashes bc-2 > "$proof/hashes.yaml"
uv run --offline python tests/assemble_bc2_checks.py > "$proof/author.yaml"
cmp "$proof/author.yaml" reviews/calculus-bc/bc-2/checks.yaml
uv run --offline apcy blueprint bc ledger "$proof/author.yaml" --hashes "$proof/hashes.yaml"
uv run --offline apcy blueprint bc items projection bc-2 > "$proof/projection.yaml"
uv run --offline apcy blueprint bc conform "$proof/projection.yaml" --complete
uv run --offline apcy blueprint bc keys "$proof/projection.yaml" --complete
uv run --offline apcy dupes items/calculus-bc --out-dir "$proof/dupes"
uv run --offline python tests/bc_number_screen.py bc-2 > "$proof/matches.tsv"
uv run --offline apcy blueprint bc items plan bc-2 -o "$proof/src"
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

The print build at `17585d9f` produced 15 PDFs and 72 pages per size. Both render
checks passed. Luna inspected the written booklets, response and review pages,
the choice booklets and scoring pages, and the revised cooling task. Only the
two written B review PDFs changed in the last revision. Terra inspected the
revised rubric in both sizes. Full package parity remains part of #381.

| Evidence | SHA-256 |
| --- | --- |
| Item and part hash map | `b1775b267adf1dacf3ae3163e54dc64f239f48f64e539317fbf1535c275af5f0` |
| Compiled plan | `d02e7014bbadddbd2b921202f3851cd6edc5862ec87c65b806a3f6eb86055632` |
| Inventory of 72 source, compiled and print files | `62adab34320f0b30803ab396958eee2c17c7040bf13996cd98b0e1fbba9fe580` |
