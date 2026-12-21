# Calculus BC Form 5 draft review

The [ledger](checks.yaml) binds the [48 frozen slots](../../../blueprints/calculus-bc/bc-5.yaml)
at revision `bc-2027-r1` to 42 choices and 23 written parts. Its rows
include 24 exact checks, 15 numerical checks, 10 structural checks and
16 editorial decisions. The six rubrics carry 54 points and 108 examples.
The seven original figures are generated from the item sources.

The complete key and projection checks passed. MCQ difficulty targets are
10 easy, 24 medium and 8 hard. The ten unit counts in order are
3, 3, 3, 3, 5, 7, 3, 3, 5 and 7.

| Module | Questions | Calculator | Planned seconds | Available seconds |
| --- | ---: | --- | ---: | ---: |
| MCQ A | 29 | Off | 3370 | 3720 |
| MCQ B | 13 | Graphing | 2160 | 2280 |
| Written A | 2 | Graphing | 1620 | 1800 |
| Written B | 4 | Off | 3240 | 3600 |

Each written prompt has 810 seconds. Timing here is a desk estimate. Two
independent student sessions, point-level scoring and interactive replay
of 19 steps across 15 calculator paths belong to #399.

## Who checked the work

GPT-6 Luna drafted all 48 questions. E003 records original authorship.
After incomplete drafts, GPT-6.2 Sol completed the following revisions
and checks. Luna handled the other checks and subsequent item corrections.
GPT-6.3 Astra integrated the drafts and evidence. GPT-6.1 Terra conducted
the independent keyed reviews. All lines share one provider.

| Revised items | Sol commits |
| --- | --- |
| MCQ B04–06, written B04 | `0a2c7cce`, `8bbfcc10` |
| Written A01, A02 | `c9a37147`, `2896c4e9` |
| Written B01, B03 | `59ae5e6c`, `ab6cd1e0` |

The review records are historical. Apply a decision to its stated hash.
The [regression test](../../../tests/test_bc5_drafts.py) rebuilds all 65
machine rows and requires evidence for every current hash. The final
canonical inventory digest is
`47585fbbc723d2268a1f03a98b4014fb77623c84f5e3dd8faee0aafc3828665a`.

- The [first hand review](editorial/terra-a.md) and [second pass](editorial/terra-a2.md)
  found multiple correct choices, a prompt giving away the slope signs
  and errors in the derivative notation. The [full recheck](editorial/terra-a3.md)
  and [two](editorial/terra-mcq4.md) [follow-ups](editorial/terra-mcq5.md)
  cover the corrected option derivations, changed exponential area and
  differential equation, polar area, motion plot and error estimate.
- The [graphing review](editorial/terra-b.md) and [recheck](editorial/terra-b2.md)
  led to explicit Taylor integration, an accessible pump graph, revised
  speed reasoning and a new series task. The [joint recheck](editorial/terra-final.md)
  flagged a transferable single-error estimate. The [replacement](editorial/terra-last.md)
  needs both signed remainder intervals. Subtraction yields a maximum
  error of 0.0228765625, or 0.023 to three decimals. The written series
  instead requires an integrated arctangent expansion, a one-sided
  endpoint estimate and an absolute convergence argument.
- The [written review](editorial/terra-frq.md), [cross-form comparison](editorial/terra-frq2.md)
  and [23-part recheck](editorial/terra-frq3.md) drove changes to carried
  work, the independent decay target, recovery of the parameter and the
  change of variable for length. They also led to a tangent intercept and
  a comparison between speed and radial rate. The [last kiln review](editorial/terra-kiln.md)
  confirms the monotonicity argument covers both endpoints and both
  stationary temperatures. The maximum deviation occurs at 14 minutes.
  A grouped sum earns credit for the endpoint-estimate difference.

## Similarity and answer clues

The five-form scan covered 210 MCQs and 112 written parts. It found zero
failing, waived or reported pairs. Of 49 possible text clues across all
forms, 23 are on this form. The [phrase regression](../../../tests/test_dupes_math.py)
pins every source and location.

| Source | Matches | Disposition |
| --- | ---: | --- |
| A02 | 1 | The interval (−3, 5) becomes the same tokens as the 3.5 distractor in A21. The exponential area does not identify a convergence interval. |
| A10 | 9 | The interval (−1, 2) collides with numbers in bounds, tables, graph labels and options. None establishes the sign of the second derivative. |
| A26 | 13 | The distance 2.5 collides with numbers on other graphs and tables, including four appearances of the shared kiln table. Those displays supply no distance calculation. |

The [number screen](../../../tests/bc_number_screen.py) also found 13,803
ordered answer-to-prompt overlaps, including 1,611 on Form 5 itself.
The output digest is
`1cb67e51142ee0596333c951bd73a6a133f44a012b7fdc301b00a10db9b844d3`.
It includes signs stripped from constants, powers and plot ticks. Just 37
distinct absolute values recur. The ledger records the question-level
comparisons, including the distinction between maximizing temperature and
maximizing absolute deviation. We used the matches to select comparisons.
We did not manually prove independence for every pair. This scan uses the
Form 4 draft present at the pinned revision. Repeat it after Form 4 qualification.

## Print proof

Source revision `694af3c8495e28478207993ab50077f0d76d2273` compiled to
plan `75a66b934dbe2c2f4ba5bf7563278a003a425b178dd5c5d152d3ffb797b6d6fe`.
All 64 [inventory hashes](proof.sha256) verified. Each paper size produced
15 PDFs with 121 render checks and 108 separate checks, all passing.
There are 68 A4 and 70 Letter pages.

Luna inspected the initial pages as rasters and rechecked changed pages
after the line graph was reduced and the paired remainder task was added.
The smaller graph kept the adjacent questions together on Letter and
removed a sparse page. We confirmed the running header on page 6.
The host extracted a radical on a different line on the first MCQ B page
in both sizes. All 138 final page text hashes matched when extracted with
the same PDF tools as the renderer. The final kiln correction changed only
the two written A scoring guides. Physical print and assistive technology
trials remain outside this draft review.

## Reproduction

Run from this draft revision. The assembler discards screens if any item
hash changes and refuses to overwrite later solve evidence.

```sh
set -eu
proof=$(mktemp -d)
export PYTHONPATH=tools:tests
uv run --offline apcy blueprint bc items check bc-5
uv run --offline apcy blueprint bc items figures bc-5
uv run --offline apcy blueprint bc items hashes bc-5 > "$proof/hashes.yaml"
uv run --offline python tests/assemble_bc5_checks.py > "$proof/author.yaml"
cmp "$proof/author.yaml" reviews/calculus-bc/bc-5/checks.yaml
uv run --offline apcy blueprint bc ledger "$proof/author.yaml" --hashes "$proof/hashes.yaml"
uv run --offline apcy blueprint bc items projection bc-5 > "$proof/projection.yaml"
uv run --offline apcy blueprint bc conform "$proof/projection.yaml" --complete
uv run --offline apcy blueprint bc keys "$proof/projection.yaml" --complete
uv run --offline apcy dupes items/calculus-bc --out-dir "$proof/dupes"
uv run --offline python tests/bc_number_screen.py bc-5 > "$proof/matches.tsv"
uv run --offline apcy blueprint bc items plan bc-5 -o "$proof/src"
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
