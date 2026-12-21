# SAT mixed sets and tool labs

Print the [timed mixed set](mixed.md) for a short pacing drill or open the
[regression lab](regression.md) alongside the offline app. Each worksheet
links to its own worked key. Use the [study plan](../plan.md) to choose a
guide after reviewing your work.

## Extend domain coverage

| Section | Skills in this set or lab | Domains to rotate into the next timed set |
| --- | --- | --- |
| Reading and Writing | [Information and Ideas](../guides/rw-i.md), [Craft and Structure](../guides/rw-c.md) | [Expression of Ideas](../guides/rw-e.md), [Standard English Conventions](../guides/rw-s.md) |
| Math | [Algebra](../guides/m-a.md), [Geometry and Trigonometry](../guides/m-gt.md), [Problem-Solving and Data Analysis](../guides/m-pda.md) (lab) | [Advanced Math](../guides/m-am.md), [Problem-Solving and Data Analysis](../guides/m-pda.md) (timed) |

Build successive mixed sets against the eight domains and 30 skill IDs in
the [SAT profile](../../profiles/sat/1.json). Use the local
[blueprint](../../specs/sat/blueprint.md) to set separate section clocks
and guide the balance in longer sets. Mix four-option questions and numeric
entry in Math. Use original prompts and keep each key separate with skill IDs,
worked reasoning, likely errors, and valid numeric spellings. Report raw
practice counts by section. Add a sets link to the study plan and link each
relevant guide to the corresponding worksheet or lab near its practice link.

## Extend tool practice

- **Graphing** · Add a lab that plots two equations, locates the crossing with the graph controls and verifies the coordinates by substitution.
- **Reference** · Add a lab that finds a formula in the reference sheet, maps its variables to an original diagram or description and checks units in the numeric response.
- **Scientific and numeric entry** · Add a lab that switches between Degrees and Radians, checks a right-triangle calculation and uses the entry preview to catch a sign or format error.
- **Regression** · Add a dataset with visible curvature so learners can compare linear and quadratic prediction errors at a held-out x-value.

## Verify before publishing

Register the two worksheets and keys in the SAT study renderer's inventory
as matching `practice-*` and `answers-*` pairs. The collection gate expects
an inventory entry for each Markdown page. Then run
`uv run apcy study-sat check --complete`, `make check` and `git diff --check`.
Check the new links and anchors, solve each new question independently, and
compare the prompts with the local study collection and item bank for overlap.
Rehearse tool steps in offline Math and check accepted numeric spellings
against the [response rules](../../specs/sat/responses-and-scoring.md).
Print-preview each sheet and key separately on A4 and Letter.
