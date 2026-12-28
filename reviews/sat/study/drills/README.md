# SAT mixed practice and calculator lab review

The [study plan](../../../../study-sat/plan.md) links all five worksheets.
The two mixed sets cover the eight domains. Each gives 150 seconds for
Reading and Writing and 195 seconds for Math. Students keep lab answers
on paper while using an untimed Math module. The [domain review](../README.md)
records the 30 worked examples and practice links from #406. Its print
and source inventories describe that earlier collection at `f9cd6be7`.
Use the [new sources](sources.sha256) for the combined collection after review.

## Selection and authorship

[The decision for #407](https://github.com/junepark678/ap-cybersecurity-prep/issues/407#issuecomment-7926261989)
compared independent proposals from `25051fee`. Two fresh readers used
anonymous copies with equal weights for transfer, accuracy, paper use
and extension to the rest of the collection.

| Proposal | Astra | Luna | Mean out of 10 |
| --- | ---: | ---: | ---: |
| A, Sol, birch, `7667b7bc` | 8.75 | 8.00 | 8.375 |
| B, Terra, maple, `183bcfc8` | 8.00 | 8.25 | 8.125 |

A supplied the first mixed set and the regression lab. Luna extended
the exercises, added one mixed set and two labs, registered the ten new
pages and implemented the app replay. Astra integrated the pages,
removed answer cues and live answer entry, corrected control directions
and tightened the worksheet link checks.

## Independent checks

Terra recorded [solutions from student sheets](first.md) before opening
the keys at `657b05c1`. The [key and overlap review](independent.md)
matched the answers and found no disclosure in its targeted comparison
with SAT-1 and the domain drills. Terra also proposed the unused prototype B.
All readers are models from the same provider. The search covers the bank
then present. Later forms need their own comparisons.

The graphing lab initially pointed to the Functions legend. The
[recheck](recheck.md) covers the correction in `00c982f1` to Expression 1,
Add expression and Expression 2. The [offline replay](controls.log.txt)
passed in local-file Chromium, HTTP Chromium and WebKit with networking
disabled outside the container. The qualification build came from
`a6e8f488`. The only subsequent change under the app directory was
the opt-in study test. The SAT-1 source plan digest was
`7c67d7d0d17bb3b2d99a1c4f9c2ca78c50e065c84133cac32be1fff35b9900e6`.
Review tightened the formula checks to include exponents and fractional
factors. The worksheet validator counts links even in Markdown headings
and requires content beyond navigation on student and answer pages.

The test checks the reference formulas, intersection (6, 42), regression
coefficients 0.75 and 1.5, and predictions 4.125 and 4.5. The usual
SAT pilot still lists 15 cases with the study flag unset.

From the app directory with the locked offline dependencies installed,
build a nonrelease pilot and use its printed distribution path.

```sh
node scripts/gen.mjs
node scripts/build-qualification.mjs --sat-pilot
APCY_E2E_DIST="$dist" APCY_STUDY_SAT=1 node_modules/.bin/playwright test \
  -c playwright.sat-pilot.config.ts sat-pilot-study.pw.ts
```

## Print and separation

[Paper review](paper.md) covers 35 PDFs per size, 45 pages on A4 and
46 on Letter. The mixed set 1 key takes a second Letter page. Both runs
passed rendering and reinspection. The five new student sheets and
their keys were visually inspected separately at both sizes. The
[archive inventory](print.sha256) includes all 146 files. On a fresh
build compare the 76 PDFs and JSON files because TeX logs vary with the
font cache. The subsequent validation and replay changes leave the
print sources unchanged. No physical print or assistive technology trial
was performed.

Run from the repository root in the locked offline PDF environment.

```sh
sha256sum -c reviews/sat/study/drills/sources.sha256
uv run --offline apcy study-sat check --complete
uv run --offline pytest tests/test_sat_study.py tests/test_bc_study.py
out=$(mktemp -d)
for paper in a4 letter; do
  uv run --offline apcy study-sat render --paper "$paper" -o "$out/proof-$paper"
  uv run --offline apcy study-sat render --paper "$paper" -o "$out/proof-$paper" --check
done
inventory="$PWD/reviews/sat/study/drills/print.sha256"
(cd "$out" && grep -E '\.(pdf|json)$' "$inventory" | sha256sum -c -)
```

## Calculator worksheet print proof renewed (2026-12-28)

Commit `ee94c7dab` changed calculator use in the graphing and regression labs. Their A4 and Letter proofs and source digests were renewed, with the unchanged print entries retained; no question or key changed. Both refreshed render checks pass with zero failures.
