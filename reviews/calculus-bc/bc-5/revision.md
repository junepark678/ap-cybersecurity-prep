# Calculus BC Form 5 review and assembly

> This is the pre-comparison record available at `740f86ab`. See the
> [bank review](../batch/bank.md) for current hashes, decisions and print proofs.

The [ledger](checks.yaml) covers all 48 [frozen slots](../../../blueprints/calculus-bc/bc-5.yaml)
at revision `bc-2027-r1`. Each row binds a question or part to its slot,
response format, source hash, author, machine checks, solutions and scores.
The slots give the skill and strand. The 65 current item and part hashes
have a combined SHA-256 of
`ef636b425f5a83fd39de986ea66081019fa2236a9c596e7e9ab6977b6ce3d9dc`.

## Qualifying sitting

Two new sessions each answered the entire form using only student material.
Both [returns](seals.yaml) were sealed in `dde3e1d9` before separate scoring
sessions applied all 54 criteria to the other line's work. The scores were
committed in `558997f2` and imported in `50418f39`. Both solvers agreed with
all 42 keys and all 23 written answers. Neither reported wording or
accessibility concerns. Reimport reproduced the checked ledger byte for byte.

| Fifth retest | Choice | Written | Seconds | Scored by |
| --- | ---: | ---: | ---: | --- |
| [Astra](solves/gpt-astra.yaml) | 42/42 | 54/54 | 389 | [Terra](scores/gpt-terra.yaml) |
| [Terra](solves/gpt-terra.yaml) | 42/42 | 54/54 | 330 | [Astra](scores/gpt-astra.yaml) |

In written A02(c), subtracting Terra's displayed six-place intermediate
values gives 0.474398. Subtracting before rounding gives 0.474397137…
meters per second. Both round to the required 0.474 and the setup and
units earn full credit.

## Authorship and independence

The [draft history](drafts.md) records Luna's authorship and contributions
from Sol and Astra. Astra had edited the earlier MCQ B03 wording and
worked answer in `58c3b571`, the earlier A01(c) decimal rule in `fe107550`
and the earlier B02(b) scoring instructions in `879502d0`. The original
ledger tracked the primary author alone. Those edits made Astra ineligible
to supply qualifying solves on those versions or to score the two written
parts. The original and first three retests below are historical evidence
only. The fourth used new questions whose directions were subsequently
clarified. Only the fifth retest contributes solves and scores here.

Luna authored a new table function and five inputs, a global-extrema task
in place of maximum deviation, and an instantaneous pigment-rate task
in place of the earlier question. Each written replacement has its own
solution and scoring criteria. The three replacements originated in
`8355df19`, `3418f654` and `71800567`. Luna corrected the coefficient
in `b7fdc248` and completed the directions and rubric changes below.
Astra integrated the records and calculator tests. E003 covers Terra's
keyed reviews of 58 unchanged hashes. E004 covers Sol's reviews of
four replacements, A05, A16, B03 and written B02(b), plus the two
unchanged timing exceptions. The remaining three parts retain scoring
text written by Sol. The ledger names Luna as the original author.
For these parts, both Luna and Sol are excluded from adjudication.

| Part | Retained work by Sol | Earlier dissent | Independent review |
| --- | --- | --- | --- |
| B01(c) | c1 exclusion and c2 follow-through in `59ae5e6c` | Terra | [E005 · Astra · A004](editorial/astra-adjudication24.md) |
| B01(d) | d1 criterion and examples in `59ae5e6c` | Astra | [E006 · Terra · A005](editorial/terra-adjudication24.md) |
| A01(c) | c1 rate setup and examples in `c9a37147` | None | [E006 · Terra · A007](editorial/terra-adjudication24.md) |

The new reviewers checked the full rubrics after the signed returns and
scores were sealed. Both had solved and scored earlier. Neither wrote
nor dissented on the parts assigned to them. Their rulings replace Sol's
approval of these three parts without changing any student material,
scores or timings. The [score review](editorial/sol-scoring.md)
covers historical deductions only. All lines share a provider. The seals
and commit order establish the recorded bytes and sequence. Student-only
access and session separation rely on the attestations.

## Historical findings and retests

Each row points to the preserved submissions and scores in Git. The last
two columns give choices correct, written points and seconds. A different
short answer in the submitted field remains a disagreement even when
the written work earns full credit.

| Sitting | Both seals | Both scores | Import | Astra | Terra |
| --- | --- | --- | --- | --- | --- |
| Original | `415dd656` | `8dfd3e64` | `6c45f7fc` | 42, 54, 338 | 42, 52, 324 |
| First retest | `4d842553` | `c90ea65b` | `22f48ec0` | 42, 54, 677 | 42, 54, 305 |
| Second retest | `dd099fce` | `470d371e` | `0e30120d` | 42, 54, 329 | 41, 52, 335 |
| Third retest | `eda8c6dc` | `2964db8b` | `75fb9d9f` | 42, 54, 358 | 42, 49, 329 |
| Fourth retest | `166d9c84` | `6ea9c30e` | `9ad07cc9` | 42, 54, 795 | 42, 53, 385 |

**F001, F002 and F012.** A05 now tests the condition on the denominator
derivative in a punctured neighborhood. In B03 the [first repair](editorial/sol-calculator.md)
brought the sine inputs into calculator range but left a shortcut.
The [next table](editorial/sol-distances.md) yielded 0.061. Luna's
[independent replacement](editorial/sol-independent.md) uses cosine
in radians. Astra's fourth retest identified the intended operation
but flagged “mean distances.” The [final wording](editorial/sol-final.md)
separates the positive-infinity limit from the five finite inputs.
The horizontal asymptote is 2. The absolute vertical deviations average
1.012917488565360 at full precision and 1.0129166 using six significant
digits on the table. Both give D, 1.013.

**F003 and F004.** Terra selected B on A16 despite working that yielded C.
The revised problem separates the partial fraction coefficient from the
conversion of ln 16 to 4 ln 2, giving k = 12. On B01(c) Terra recorded 3
while evaluating the average as 2 on the first retest. On B01(d) Astra
recorded 19 while correctly evaluating the integral as 21 on the second.
The two written responses each earned both points. Luna replaced the
bounds and asked for explicit endpoint work. The new average is
(100 − 4)/3 = 32 and the new signed difference is 3 − 12 = −9.
The [endpoint memo](editorial/sol-endpoints.md) records A003 and the
earlier findings on B01(c) and (d). See E005 and E006 for A004 and A005. Both qualifying submissions agree on all three replacements.

**F005, F007 and F008.** Terra's original and third-retest kiln solutions
claimed one change in the sign of the rate derivative. There were two,
at about 4.165 and 13.289 minutes, costing c2 and c3. In B04(b) on the
second and third retests, the exact sum 9/20 earned b3 but Terra did not
establish that the integrated remainder vanished. The missing b1 also
cost the dependent b2. In the third B01(a) retest the right-hand limit
was unjustified, costing a2.

**F010 and F011.** The fourth A01(c) retest earned Terra c1 and c3 but
omitted a proof that the two reported rate zeros were the only ones.
The [directions review](editorial/sol-directions.md) upheld the deduction
and verified the B02(b) request for a derivative setup at twice the later
observation time. The pigment rate is −128 ln(5/4)/5 milligrams per hour.
The [kiln notes](editorial/sol-precision.md) document the precision changes.
Terra verified the proof, example, monotonicity credit and digit-prefix
rule in E006. The maximum is
738.466 °C at 7.435 minutes and the minimum is 690.348 °C at 14 minutes.

## Timing and cross-form checks

| Module | Planned seconds | Window | Astra | Terra |
| --- | ---: | ---: | ---: | ---: |
| MCQ A | 3370 | 3720 | 135 | 115 |
| MCQ B | 2160 | 2280 | 88 | 56 |
| Written A | 1620 | 1800 | 77 | 77 |
| Written B | 3240 | 3600 | 89 | 82 |

All qualifying responses fit their individual allowances. F006 preserves
Astra's first-retest A24 time of 320 seconds against a 120-second plan
and a 180-second review threshold. F009 preserves Astra's fourth-retest
A20 time of 335 seconds against 75 seconds planned and a 112.5-second
threshold. For each question the other eleven responses on the same
hash fit. Sol reviewed the [A24 calculation](editorial/sol-distances.md)
and the [A20 timing](editorial/sol-directions.md). The isolated delays
remain unexplained. Times include model and tool latency from reveal to
submission, rounded up to whole seconds. Human pacing remains unmeasured.
The frozen mix has 10 easy, 24 medium and 8 hard choices. Counts for
units 1–10 are 3, 3, 3, 3, 5, 7, 3, 3, 5 and 7.

The five-form scan covered 210 choices and 112 written parts with zero
failures and zero waivers. Of 51 phrase matches, 48 carried over from
the draft. Tokenization links A26's distance 2.5 to the bounds [2,5]
in B01(c) and to the exponent and constant in B03's denominator.
A10's interval also matches consecutive table inputs 1 and 2 in B03.
These repetitions supply no step in the keyed computations. An earlier
match on 1 and 2 in B01(d) disappeared. The number scan found 13,543
matches with SHA-256
`4ee73fdd6d6ac09fd1ab0444e95ca9655789d956e5f16fe78da2b645318acca7`.
All 761 removed and 496 added matches involve revised material.
Shared powers, endpoint values and small integers supply no transferable answer.

## Calculator and print proof

The [offline calculator replay](../../../app/e2e/BC-PATHS.md) exercises
19 Form 5 steps on 15 paths, including both kiln rate zeros, the five
absolute deviations and both logarithmic error bounds. The engine and
inventory tests cover 82 cases. Four Chromium file runs cover 78 steps
across Forms 2–5.

The source at `c21d2411e6d9e383ff99847cd3679eab43db32d3` compiled to plan
`ef366b57075564c9c76afb352ba0e1ccfd5a1e6ac1e26f83522a076cdec49718`.
The [inventory](proof.sha256) lists 64 generated files. Each paper size
includes four question booklets, four sheets, two response booklets,
four reviews and a local tally. All 139 page text hashes matched across
69 A4 and 70 Letter pages. Render and separate checks passed for both
sizes. Direct PDF and page-record counts give nine A4 and ten Letter
pages for the MCQ A booklet, correcting the equal counts in the visual
review notes. Luna inspected both sizes for the changed prompts, table,
endpoint calculations, pigment setup and kiln scoring example. Only
the two written A review PDFs changed after the final rubric correction.
Physical printing and assistive technology testing remain outside this
evidence.

## Reproduction

Run from this revision with the repository PDF image built from
[the locked recipe](../../../.github/pdf.Dockerfile) and the locked
Python packages cached for Linux and Python 3.12. The print step mounts
a project snapshot alongside the generated source and installs the
project into its own offline environment.

```sh
set -eu
out=$(mktemp -d)
export PYTHONPATH=tools:tests
uv run --offline apcy blueprint bc items check bc-5
uv run --offline apcy blueprint bc items figures bc-5
uv run --offline apcy blueprint bc items hashes bc-5 > "$out/hashes.yaml"
uv run --offline apcy blueprint bc import-solves bc-5
uv run --offline apcy blueprint bc ledger reviews/calculus-bc/bc-5/checks.yaml --hashes "$out/hashes.yaml" --complete
uv run --offline apcy blueprint bc items projection bc-5 > "$out/projection.yaml"
uv run --offline apcy blueprint bc conform "$out/projection.yaml" --complete
uv run --offline apcy blueprint bc keys "$out/projection.yaml" --complete
uv run --offline apcy dupes items/calculus-bc --out-dir "$out/dupes"
uv run --offline python tests/bc_number_screen.py bc-5 > "$out/matches.tsv"
uv run --offline apcy blueprint bc items plan bc-5 -o "$out/src"
uv run --offline apcy compile-plan "$out/src" -o "$out/compiled"
git archive HEAD | tar -x -C "$out"
mkdir -p "$out/tmp"
podman run --rm --network=none -v "$out:/proof:rw" -w /proof \
    -v "$(uv cache dir):/cache:rw" -e UV_CACHE_DIR=/cache \
    -e UV_PROJECT_ENVIRONMENT=/proof/venv -e UV_OFFLINE=1 \
    -e TMPDIR=/proof/tmp localhost/apcy-pdf:latest bash -ec '
    uv sync --offline --frozen
    for size in a4 letter; do
        uv run --no-sync apcy render src -o "pdf-$size" --paper "$size"
        uv run --no-sync apcy render src -o "pdf-$size" --paper "$size" --check
    done'
(cd "$out" && sha256sum -c reviews/calculus-bc/bc-5/proof.sha256)
```
