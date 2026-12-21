# Calculus BC Form 4 review and assembly

The [ledger](checks.yaml) checks all 48 [frozen slots](../../../blueprints/calculus-bc/bc-4.yaml)
at revision `bc-2027-r1`. Each row binds the question or part hash to the
slot, response format, author, two solutions, scoring decisions and checks.
The slots supply the skill and strand. The current hash map has SHA-256
`18566e94fad4b55bd17da9211b5027a23a6a5b19b2c7f9f25dff8235128fd23d`.

## Independent solutions and scoring

Astra and Terra each completed a new student-only packet with the keys
withheld on each sitting. Separate scoring sessions marked the other
line's submitted work against all 54 points across 22 written parts.
Both [final returns were sealed](seals.yaml) at `950baf3f`, before scoring
at `40b27be4` and import at `7f57e275`. Reimport reproduced the ledger.

| Final session | Multiple choice | Written | Scored by |
| --- | ---: | ---: | --- |
| [Astra](solves/gpt-astra.yaml) | 42/42 | 54/54 | [Terra](scores/gpt-terra.yaml) |
| [Terra](solves/gpt-terra.yaml) | 42/42 | 54/54 | [Astra](scores/gpt-astra.yaml) |

The [draft history](drafts.md) records Luna's authorship and Sol's
revisions. Event E003 covers Terra's keyed decisions on the 59 unchanged
hashes. E004 covers Sol's review of the five replacements authored by
Luna. Sol worked on earlier versions of A21 and B04(a), so the independent
rulings apply only to the replacement work. Astra integrated a scoring
clarification on the retired A01. The current decisions rely on fresh
sessions on the replacement. These model lines share a provider. The seals
bind the recorded answers to the source. Student-only access and session
isolation are attested. Neither final session reported wording concerns.

## Findings and retests

The original and intermediate results remain available at these commits.
Each pair of responses was sealed before either score was recorded.

| Sitting | Both seals | Both scores | Import | Astra MCQ, written, seconds | Terra MCQ, written, seconds |
| --- | --- | --- | --- | --- | --- |
| Original | `106647d1` | `8490e653` | `bca6ce7b` | 42, 54, 329 | 42, 53, 346 |
| First retest | `cf5b30c3` | `67221cf9` | `14452da9` | 42, 53, 331 | 41, 54, 335 |

**F001, written A01.** Terra's original washer integral was correct but
its reported value was twice the volume, 26.808 instead of 64π/15 or
about 13.404. The response lost b2. Only one blind return agreed with
the key, so the whole question was replaced. The [first proposal](editorial/sol-region.md)
reused a Form 2 method too closely. The [next proposal](editorial/sol-quintic.md)
could be solved without the intended calculator work.

The new region runs from zero to the positive crossing of x + 1.5 and
x⁵ + 0.35 sin(x), near 1.187665821981. The three checks give area
1.799862283, washer volume 13.874207410 and triangular section volume
0.731288375. The vertical gap is the hypotenuse, so each triangle has
area one fourth of the squared gap. The [numerical review](editorial/sol-numerical.md)
and [final ruling](editorial/sol-final.md) verify the calculator evidence
for the crossing and explain the premature rounding result 13.873.
A001–A003 retain the prior hashes. Only part (b) carries Terra's dissent.

**F002, multiple choice A21.** On the first retest Terra dropped the
lower endpoint's sine contribution, choosing 8.25 instead of 10.5.
With only one agreeing blind return, Luna replaced the symmetric region
with the sector of r = 12 cos θ from zero to π/3. Its area is
12π + 9√3, giving the unique coefficient sum 21, choice C. A004 retains
Terra's original dissent.

**F003, written B04(a).** Both solutions agreed on the polynomial.
Terra withheld a2 from Astra's evaluation of the general derivative at
the center while computing coefficients. The revised rubric explicitly
accepts that route and corrects the a3 example to 2/3! = 1/3.
A005 records no answer dissent. The [joint ruling](editorial/sol-sector.md)
checks both replacements. Both final returns earned every affected point.

## Timing and cross-form checks

| Module | Planned seconds | Window | Astra | Terra |
| --- | ---: | ---: | ---: | ---: |
| MCQ A | 3420 | 3720 | 114 | 106 |
| MCQ B | 2160 | 2280 | 85 | 85 |
| Written A | 1620 | 1800 | 60 | 54 |
| Written B | 3240 | 3600 | 84 | 74 |

All items and parts fit their planned allowances. The totals of 343 and
319 seconds measure model sessions only. Human pacing and difficulty
remain unmeasured. The frozen mix has 10 easy, 23 medium and 9 hard
choices. Counts for units 1–10 are 3, 3, 3, 3, 5, 7, 3, 3, 5 and 7.
Complete blueprint and key checks passed.

The four-form scan covered 168 choices and 89 written parts with no
failing pairs. All 26 phrase candidates are covered by the reviewed set.
The number scan found 9,460 matches with SHA-256
`81007a1edefb5cbfee358af5a398fdc3397ade71979bd5b612afc250be06f95f`.
All 88 removed and 69 added matches involve the changed region or polar
question. Shared small numbers, powers and ticks gave no transferable
solution or answer. See the draft screen and the replacement rulings.

## Calculator and print proof

The [offline calculator replay](../../../app/e2e/BC-PATHS.md) passed
all 23 steps across 16 active paths and repeated 17 Form 2 and 19 Form 3
steps. The 62 engine and inventory cases and three Chromium file runs
include the numerical crossing and all three integrals. The replay
distinguishes the trough locations from the height of an extremum.

The package at `a3b93c236e16b0d650faa97c8d14385bcfd8e080` has plan hash
`d03064e30bc69e01cdfcd895573c50ea35a6b812bd933c8acc138998649268f0`.
All 72 [source, compilation and print digests](proof.sha256) and all
141 page text hashes matched. Each size has four question booklets,
four sheets, two response booklets, four reviews and a local tally.
The initial render passed 121 checks per size and the separate check
passed 108 per size on 68 A4 and 73 Letter pages.

Luna compared the changed pages with the preceding proofs. Reducing the
region diagram kept the response instruction with its question on Letter.
A reported split in the A4 worked key did not reproduce on inspection.
Page 3 of the MCQ A review contains the complete A21 calculation and
conclusion followed by A22 and A23. Page 4 begins with A24. Physical
printing and assistive technology testing remain outside this evidence.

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
uv run --offline apcy blueprint bc items check bc-4
uv run --offline apcy blueprint bc items figures bc-4
uv run --offline apcy blueprint bc items hashes bc-4 > "$out/hashes.yaml"
uv run --offline apcy blueprint bc import-solves bc-4
uv run --offline apcy blueprint bc ledger reviews/calculus-bc/bc-4/checks.yaml --hashes "$out/hashes.yaml" --complete
uv run --offline apcy blueprint bc items projection bc-4 > "$out/projection.yaml"
uv run --offline apcy blueprint bc conform "$out/projection.yaml" --complete
uv run --offline apcy blueprint bc keys "$out/projection.yaml" --complete
uv run --offline apcy dupes items/calculus-bc --out-dir "$out/dupes"
uv run --offline python tests/bc_number_screen.py bc-4 > "$out/matches.tsv"
uv run --offline apcy blueprint bc items plan bc-4 -o "$out/src"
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
(cd "$out" && sha256sum -c reviews/calculus-bc/bc-4/proof.sha256)
```
