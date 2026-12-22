# Calculus BC Form 5 review and assembly

The [ledger](checks.yaml) covers all 48 [frozen slots](../../../blueprints/calculus-bc/bc-5.yaml)
at revision `bc-2027-r1`. Each row binds the question or part to its slot,
response format, source hash, author, machine checks, solutions and scores.
The slots give the skill and strand. The 65 current item and part hashes
have a combined SHA-256 of
`65716e62032c15a2b0c9afaee1fe036c6b2d2fb51a58a9c10e55b10fe2a4cd11`.

## Independent solutions and scoring

Astra and Terra each answered a fresh student-only packet with the keys
withheld on each sitting. Both [final returns](seals.yaml) were sealed in
`eda8c6dc`. Separate sessions scored the other line's written work on all
54 criteria. The scores were committed in `2964db8b` before import in
`75fb9d9f`. Both submissions agree with all 42 keys and all 23 written
answers. The five deductions for incomplete or incorrect justifications
stand. Neither solver reported a wording or accessibility issue on the
last sitting.

| Final session | Choice | Written | Seconds | Scored by |
| --- | ---: | ---: | ---: | --- |
| [Astra](solves/gpt-astra.yaml) | 42/42 | 54/54 | 358 | [Terra](scores/gpt-terra.yaml) |
| [Terra](solves/gpt-terra.yaml) | 42/42 | 49/54 | 329 | [Astra](scores/gpt-astra.yaml) |

The [draft history](drafts.md) records Luna's authorship and earlier
contributions. For the current inventory, E003 covers Terra's keyed
reviews on 60 unchanged hashes. E004 covers Sol's rulings on the five
Luna replacements. Astra integrated the positive-end clarification in
B03, the calculator checks, and earlier decimal and derivative scoring
clarifications. Sol contributed to earlier B01 and B04 work. Sol's
independent item rulings concern the replacements. The [scoring review](editorial/sol-scoring.md)
checks the application of printed criteria. The model lines share a
provider. Git records the seal contents and commit order. Student-only
access and separation of sessions rest on the recorded attestations.

## Findings and retests

Prior responses and scores remain available in Git. The scores in the
last two columns are choices correct, written points earned and elapsed
seconds. A different short answer in the submitted field remains a
disagreement even if the written work earns full credit.

| Sitting | Both seals | Both scores | Import | Astra | Terra |
| --- | --- | --- | --- | --- | --- |
| Original | `415dd656` | `8dfd3e64` | `6c45f7fc` | 42, 54, 338 | 42, 52, 324 |
| First retest | `4d842553` | `c90ea65b` | `22f48ec0` | 42, 54, 677 | 42, 54, 305 |
| Second retest | `dd099fce` | `470d371e` | `0e30120d` | 42, 54, 329 | 41, 52, 335 |

**F001 and F002.** On A05 the word “once” suggested another use of
L’Hôpital’s Rule might be invalid. A001 now tests the denominator
derivative condition in a punctured neighborhood. On B03 the old table
exceeded the calculator's sine input range. The [first repair](editorial/sol-calculator.md)
put the inputs in range but still let students pick the only option
above one. A002 requires five table readings. Subtract the positive-end
asymptote 3/√7, take absolute values, then average. The [mean distance](editorial/sol-distances.md)
is about 0.060678752, giving D, 0.061. Neither change followed answer dissent.

**F003 and F004.** Terra selected B on A16 despite working that yielded C.
The revised problem separates the partial fraction coefficient from the
conversion of ln 16 to 4 ln 2, giving k = 12. On B01(c) Terra recorded 3
while evaluating the average as 2 on the first retest. On B01(d) Astra
recorded 19 while correctly evaluating the integral as 21 on the second.
The two written responses each earned both points. Luna replaced the
bounds and asked for explicit endpoint work. The new average is
(100 − 4)/3 = 32 and the new signed difference is 3 − 12 = −9.
[A003–A005](editorial/sol-endpoints.md) retain the individual dissenting
lines and prior hashes. Both final submissions agree on all replacements.

**F005, F007 and F008.** Terra's original and final A01(c) solutions
found the right maximum deviation but claimed that the rate derivative
changes sign once. It changes sign at about 4.165 and 13.289 minutes.
The incomplete argument for a global maximum costs c2 and c3. In B04(b)
on the second and final retests, Terra gave the correct sum 9/20 but
did not justify the endpoint identity by controlling the integrated
remainder. The missing b1 also costs the dependent b2. In the final
B01(a), matching the left limit to the function value earns a1. The
answer does not explain why the right limit agrees, as a2 requires.
The scoring review records earning methods for each. The printed
criteria resolve the differences without changes to the rubric.

## Timing and cross-form checks

| Module | Planned seconds | Window | Astra | Terra |
| --- | ---: | ---: | ---: | ---: |
| MCQ A | 3370 | 3720 | 127 | 120 |
| MCQ B | 2160 | 2280 | 65 | 61 |
| Written A | 1620 | 1800 | 72 | 74 |
| Written B | 3240 | 3600 | 94 | 74 |

All final responses fit their individual allowances. F006 and A006 retain
the A24 first-retest observation of 320 seconds against a 120-second
allocation and 180-second review threshold. The other seven returns on
this hash fit. The table supplies the integrand's value at 4 directly,
so the Fundamental Theorem resolves the question. The reason for the
outlier is unknown. Times measure model sessions from reveal to submission,
rounded up to whole seconds. Human pacing and difficulty remain unmeasured.
The frozen mix has 10 easy, 24 medium and 8 hard choices. Counts for
units 1–10 are 3, 3, 3, 3, 5, 7, 3, 3, 5 and 7.

The five-form scan covered 210 choices and 112 written parts. No pair
failed or needed a waiver. Of 49 possible phrase cues, 48 were unchanged
from the draft comparison. The new one joins A26's minimum distance of
2.5 to the endpoints [2,5] in B01(c). Those endpoints give no information
about the parabola. This replaces a match on 1 and 2 in B01(d).
The number scan found 13,597 matches with SHA-256
`aec60d241749ba2180bcd876c15da65b32a040a3c7948b14fab21fed5e071846`.
The 517 removed and 306 added matches involve revised material. Shared
powers, endpoint values and small integers supply no transferable answer.

## Calculator and print proof

The [offline calculator replay](../../../app/e2e/BC-PATHS.md) exercises
19 Form 5 steps on 15 paths, including both kiln rate zeros, the five
absolute deviations and both logarithmic error bounds. The engine and
inventory tests cover 82 cases. Four Chromium file runs cover 78 steps
across Forms 2–5.

The source at `3342dd628cb754e31641dc1083800fe57c57d349` compiled to plan
`34c12c7b78caa3fcf62a6a793ae94460d5c9a386c86bd075ea61ecba487dc1db`.
The [inventory](proof.sha256) lists 64 generated files. Each paper size
includes four question booklets, four sheets, two response booklets,
four reviews and a local tally. All 138 page text hashes matched across
68 A4 and 70 Letter pages. The render and separate checks passed on
both sizes. Luna inspected the changed A05 and B03 statements, table
and worked key, then the A16 and B01 student and scoring pages. The
new values, endpoint work and instructions fit in both formats.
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
