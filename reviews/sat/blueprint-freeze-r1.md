# SAT blueprint freeze, round 1 (revision 1)

This note backs `reviews/sat/sat-N/blueprint.yaml`, round 1, for `sat-1` to `sat-5`. It is a
record of what was run. **It is not an independent review and carries no sign-off.** The round's
`reviewer_model` says so on purpose, and no reviewer is named here.

## What happened

- Base: tooling and rules of `origin/main` at `af83daa3` (PR #429, part A of #367).
- `uv run apcy blueprint sat generate blueprints/sat` wrote `sat-1.yaml` to `sat-5.yaml`.
- `uv run apcy blueprint sat check --root blueprints/sat` passed: 5 forms.
- `uv run apcy blueprint sat freeze --root blueprints/sat --reviews reviews/sat --date 2026-12-21
  ...` computed every `slot_hash`, the four path inventories per form and each `blueprint_hash` from
  the manifests with `package.sha256_hex`. No hash was typed by hand.
- `uv run apcy blueprint sat check --root blueprints/sat --reviews reviews/sat` passed: every row
  recomputed and agreed.
- The head commit that holds this file is the commit these runs describe; the pull request names it.

## What this round attests

The plan only: 147 slots per form, 81 Reading and Writing and 66 Math, four paths of 98 presented
items each, with the designated unscored slots. No passage, question, option or key exists, so
`content_count` is 0, `solve_count` is 0 and `screen_status` is `no-content`. No content clearance
is awarded, and no finding was raised or closed.

## What is still needed from a person or an independent reviewer

An independent plan review has not happened. When it does, the same round is updated with the
reviewer's real `reviewer_model`, the review `date` and the path of that reviewer's own report in
`report`, plus any `findings`. The numbers and hashes stay as generated.

The independent review took place later, and its report is [`blueprint-freeze-r1-review.md`](blueprint-freeze-r1-review.md); the round records it as its `report`.
