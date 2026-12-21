# Calculus AB versioned practice profile

`calculus-ab/1` is the runtime profile for original AB practice plans. It reuses the versioned plan, timed module sequence, calculator policy, paper response booklet, and weighted rubric contracts. Each item must name a strand in `blueprints/calculus-bc/strands.yaml` with `scope: ab`. The shared registry remains the source of strand identity and boundaries. The compiler and app authoring validator check every declared strand against it. The app generator derives the permitted strands and units from the same file. Written scoring feedback can span several units, all of which must be in AB scope. Both compilation and the answer loader reject a BC-only unit before it can appear in results.

## Tested scope

`exams/fixtures/fx-ab-score` is a synthetic compatibility and scoring fixture, not authored exam content. It has 29 and 13 multiple-choice items and 2 and 4 written items, split into the `mcq-a`, `mcq-b`, `frq-a`, and `frq-b` modules. It covers all AB registry units (1–8), a 10-minute skippable break, calculator-off and graphing-calculator modules, six written scoring rubrics, and separate response sheets for `frq-a` and `frq-b`. The written rubric total is 19 points and the two keyed choice modules total 42 points. The printed estimate gives each section half weight, sums each section's earned points, and rounds only the final percentage to the nearest tenth with ties rounded up. These are fixture assumptions, not an official AP scoring conversion.

## Validation and examples

The profile and semantic validator are `profiles/calculus-ab/1.json` and `tools/apcy/versioned.py`. Use the repository CLI against the source fixture:

```sh
uv run apcy validate exams/fixtures/fx-ab-score
uv run apcy compile-plan exams/fixtures/fx-ab-score -o build/fx-ab-score
```

An item tagged with an existing AB strand such as `u1-squeeze` is accepted. Missing strands, unknown IDs, and BC-only strands such as `u9-parametric-derivative` are rejected. The profile must be paired with `program: calculus-ab`; pairing it with `calculus-bc` or changing the profile to `calculus-bc/1` is rejected.

## Rule ownership

| Owner | Rule | Verification |
| --- | --- | --- |
| Shared strand registry and plan compiler | Only AB strands may enter this profile. An AB plan cannot substitute the generic paper profile to avoid this check. | Compile the fixture and change its first strand from `u1-squeeze` to `u9-parametric-derivative`. Expect `profile.strand`. |
| Plan engine and calculator session | The active module controls access. The fixture uses off, graphing, graphing, off. | Run both calculus fixtures through the calculator and scoring tests. |
| Attempt store | Program, edition, form and package hash must match. | An exported attempt fails import into the other program even if every other field matches. Import into its own program succeeds. |
| Results and print composers | Use actual rubric totals. Withhold the estimate until every criterion is judged. | Compare 42 keyed and 19 written points on the worksheet and in the scoring test. |

## Compatibility and release

The legacy `exam-1` package and its scoring/printing behavior are unchanged. AB strand enforcement applies only to versioned plans using the AB profile; BC and legacy plans keep their existing contracts.

For a release, author and review the plan and its keys, run `apcy validate`, compile it with `apcy compile-plan`, compare the complete output inventory and bytes with the intended compiled fixture, and run the focused Python checks and Ruff. Only after those checks pass should the reviewed compiled output be added to the released catalogue through its normal release process. Keep synthetic fixtures out of the catalogue, and update the shared certified strand registry through its established review process when strand definitions change.
