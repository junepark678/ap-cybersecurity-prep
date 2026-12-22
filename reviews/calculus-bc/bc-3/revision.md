# Calculus BC Form 3 review and assembly

> This is the pre-comparison record available at `740f86ab`. See the
> [bank review](../batch/bank.md) for current hashes, decisions and print proofs.

All 48 [slots](../../../blueprints/calculus-bc/bc-3.yaml) are checked at
revision `bc-2027-r1`. The [ledger](checks.yaml) joins the slot, question
or part hash, response format, original author, two responses and machine
checks. The slot supplies the skill group and strand. The [draft review](drafts.md)
records editorial coverage of each solution, diagram, choice and rubric.
The inventory digest is
`3646b02a89b5981e8b61b6a0cecd77118c3bc7cc3b14246095e41da715b1c71f`.

## Independent responses

Astra and Terra completed student-only packets in new sessions with the
keys withheld. [Both submissions](seals.yaml) were sealed at `da067deb`
before scoring. Separate sessions scored the other line's work at
`73887ade`. The import at `794b0052` retains both raw returns. Each
score records a decision on all 54 points over 22 parts.

| Session | Multiple choice | Written | Scored by |
| --- | ---: | ---: | --- |
| [Astra](solves/gpt-astra.yaml) | 42/42 | 54/54 | [Terra](scores/gpt-terra.yaml) |
| [Terra](solves/gpt-terra.yaml) | 42/42 | 54/54 | [Astra](scores/gpt-astra.yaml) |

The lines differ from the item authors, Luna and Sol. A shared provider
and prior keyed reviews by other sessions of the same model lines limit
independence. Seals verify saved records and source bindings. Student-only
access is attested by the sessions. No participant was a human test taker.

## Two wording observations

**F001, multiple choice B06.** The accumulation function decreases between
the crossings. Its derivative changes from positive to negative at −1 and
from negative to positive at 1. The solution explicitly names the local
extrema. The plotted integrand is x² − 1. Its integral from zero to x is
x³/3 − x. The first maximum is 2/3, tied at the right endpoint. The second
extremum is a minimum of −2/3, tied at the left endpoint. Thus D holds
even under an absolute reading on the displayed interval. The signs rule
out all three alternatives, and both submissions selected D.

**F002, written B04(b,c).** The left endpoint test in (b) can also support
the justification in (c). The interval still requires the radius and the
other endpoint. The final part independently requires the substituted
terms and an exact sum with justification. The prompt leaves convergence
open. The logarithmic evaluation gives −ln 2. The rubric permits a correct
divergence argument for a carried series without awarding a sum that does
not exist. Both solutions earned all nine points.

Neither observation changed a key, prompt or scoring decision. We withdrew
both findings. There was no dissent or changed item requiring a fresh
sitting. Reimporting the sealed scores reproduced the completed ledger.

## Time and coverage

| Module | Planned seconds | Window | Astra | Terra |
| --- | ---: | ---: | ---: | ---: |
| MCQ A | 3375 | 3720 | 134 | 114 |
| MCQ B | 2160 | 2280 | 76 | 76 |
| Written A | 1620 | 1800 | 44 | 49 |
| Written B | 3240 | 3600 | 79 | 67 |

The recorded model totals were 333 and 306 seconds. Each item or part
fit its allowance. These measurements cannot estimate student pace or
validate difficulty empirically. The frozen difficulty counts are 11 easy,
22 medium and 9 hard. The counts for units 1 through 10 are 3, 3, 3, 3,
5, 7, 3, 3, 5 and 7. Complete blueprint and key checks passed.

The three-form duplicate scan found no failures. The 23 possible clues
match the reviewed set. The [cross-form review](drafts.md) explains the
contexts and outcomes, including updated Form 2 A19. The second numeric
scan reproduced 7,240 rows with SHA-256
`ae8093dd6e20421a5c0b505c7fdd8325f02c0c89e68a4a3ba05a6f53c4310137`.

## Calculator and print checks

The [calculator replay](../../../app/e2e/BC-PATHS.md) exercised all 19
steps across 16 active paths and reran all 17 Form 2 steps. Both Chromium
file runs and all 38 engine and inventory cases passed. The limit table
checks both sides of zero through the table controls. The optimization
check requires a maximum in the authored interval. The initial test used
an incorrect menu label. Correcting the selector and checking the point
type resolved the failure. Sol spotted that B10 used the default vertical
bounds. Both suites now read the stated vertical window on B09 and B10
and passed with those bounds. The numerical comparison uses the stated
tolerance directly. The review found no calculator erratum.

The package rebuilt from `794b005204a9827ac765e41cc3b5a2b684b3c89c`
has plan hash `c9cc2e3051aaef83746af698685be630f75d376d790467a7f0847afc2e2e1beb`.
All 66 [proof hashes](proof.sha256) matched the earlier visual review set,
including the source, compiled questions and answers and both print sets.
Luna checked the inventory, eight figure sources, IDs, scores and page counts.
Each size has four booklets, four sheets, two response booklets, four
reviews and a tally. Initial rendering passed 121 checks per size.
The separate `--check` run on the existing 68 A4 and 70 Letter pages
passed 108 checks per size. The written questions each contribute nine points to the 54-point
tally. The generated PDFs were unchanged, so the prior page inspection
applies. Physical printing and assistive technology trials remain untested.
Catalogue and release decisions are separate.
## Reproduction

Run from the checked checkout with the offline PDF environment described
in the [draft review](drafts.md). The item and renderer inputs match the
pinned proof. The completed ledger retains the post-scoring decisions.

```sh
set -eu
out=$(mktemp -d)
export PYTHONPATH=tools:tests
uv run --offline apcy blueprint bc items check bc-3
uv run --offline apcy blueprint bc items figures bc-3
uv run --offline apcy blueprint bc items hashes bc-3 > "$out/hashes.yaml"
uv run --offline apcy blueprint bc import-solves bc-3
uv run --offline apcy blueprint bc ledger reviews/calculus-bc/bc-3/checks.yaml --hashes "$out/hashes.yaml" --complete
uv run --offline apcy blueprint bc items projection bc-3 > "$out/projection.yaml"
uv run --offline apcy blueprint bc conform "$out/projection.yaml" --complete
uv run --offline apcy blueprint bc keys "$out/projection.yaml" --complete
uv run --offline apcy dupes items/calculus-bc --out-dir "$out/dupes"
uv run --offline python tests/bc_number_screen.py bc-3 > "$out/matches.tsv"
uv run --offline apcy blueprint bc items plan bc-3 -o "$out/src"
uv run --offline apcy compile-plan "$out/src" -o "$out/compiled"
for size in a4 letter; do
    uv run --offline apcy render "$out/src" -o "$out/pdf-$size" --paper "$size"
    uv run --offline apcy render "$out/src" -o "$out/pdf-$size" --paper "$size" --check
done
inventory="$PWD/reviews/calculus-bc/bc-3/proof.sha256"
(cd "$out" && sha256sum -c "$inventory")
```
