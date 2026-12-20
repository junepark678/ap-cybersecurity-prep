# Calculus BC blueprints

Planning records for the Calculus BC practice forms (program `calculus-bc`, edition `may-2027`, revision `bc-2027-r1`, forms `bc-1` to `bc-5`). A blueprint fixes, before any question is written, what each of the 42 multiple-choice slots and six free-response questions of a form must test. The rules are written in [`docs/drafting/calculus-bc-blueprint-rules.md`](../../docs/drafting/calculus-bc-blueprint-rules.md), the record formats in [`docs/contracts.md`](../../docs/contracts.md) (section "Calculus BC blueprints"), and the rule values with their provenance in [`tools/apcy/bc_blueprint_constants.py`](../../tools/apcy/bc_blueprint_constants.py).

This directory is separate from the Cybersecurity blueprints in the parent directory, whose files are pinned by hash and unchanged.

## Files

| File | What it is |
|---|---|
| `profile.yaml` | What the blueprints expect of the Calculus BC exam profile: four modules, counts, minutes, weights and calculator status. An authoring expectation; no code reads it at run time. |
| `strands.yaml` | The 74 planning strands (unit, AB or BC-only scope, label). A project-owned index, not a course framework index. |
| `bc-1.yaml` | The plan of form 1. |
| `fixtures/` | Mutation records that break `bc-1.yaml` in one named way (and synthetic projections and ledgers), used by the tests. |

Forms `bc-2` to `bc-5`, the generated `frq-matrix.yaml` and the check ledgers under `reviews/calculus-bc/` are added later, not here. Until all five forms exist the batch rules (strand and BC-only coverage across forms, mean difficulty, the question 2 rotation, the matrix) cannot be judged.

## Running the checks

```
uv run apcy blueprint bc check --forms bc-1
uv run apcy blueprint bc check              # all five forms; fails until they exist
uv run apcy blueprint bc keys               # planned keys only
```

`bc conform` and `bc keys PROJECTION` hold a synthetic projection of drafted items to the plan; `bc matrix` generates or verifies the free-response matrix; `bc ledger` checks a check ledger. Exit status is 0 when every rule holds, 1 for violations and 2 for bad usage.

## What is fact and what is practice

Only the structure of the exam (parts, counts, minutes, shares, calculator availability, unit weights, skill groups, practice ranges and BC-only topics) is taken from the project's spec notes. The per-unit counts, the strand index, difficulty and time plans, key balance, calculator operations and every diversity rule are practice assumptions, marked as such in the constants file and the rules page. Nothing here is an official score, scale or prediction.

## Who owns what next

- The runtime profile, flow, break and calculator availability: #358. This directory's `profile.yaml` is compared with it, not read by it.
- Scoring: #361. The rubric points here are planning records, not a scoring scheme.
- Binding items to compiled packages: #355 to #357.
- The calculator: ADR 0004 and #346, #349, #359; polar and parametric plotting stay outside the first pilot form (#363).
