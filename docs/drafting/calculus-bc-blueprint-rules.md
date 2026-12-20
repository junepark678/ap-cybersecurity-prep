# Calculus BC blueprint rules

This is the written source for the rules that every Calculus BC form blueprint (`blueprints/calculus-bc/`) must meet, for the protocol `bc-checks/1` that governs how the answers to those forms are checked, and for the ledger that records the checks. `tools/apcy/bc_blueprint_constants.py` mirrors the numbers here and `apcy blueprint bc check` enforces them. A change to a rule value is a change to the constants file and to this page together.

The Cybersecurity blueprints, their rules (`blueprint-rules.md`) and their key checks are separate and unchanged. Nothing below borrows a Cybersecurity value by analogy, except that the key-pattern helpers of `keyrules.py` are called as they are.

Decisions come from tracker #336, issue #354 and its reconciliation comment (rulings R1 to R8). No part of this page claims an official score, a scale, an equivalence with a real exam form or a prediction.

## Format requirements and practice assumptions

The certified spec (`specs/calculus/bc-draft.md`, `bc-tech.md`) states a small set of facts. The blueprint uses exactly these as format requirements. Every other number is a practice assumption: the spec is silent, a value was chosen so the five forms are consistent and checkable, and the value is labelled that way here, in the constants file (marker `PRACTICE`) and in the README.

| Statement the blueprint relies on | Source |
|---|---|
| Section I Part A has 29 questions, 62 minutes, 35% of the score, no calculator | `bc-draft.md:15` |
| Section I Part B has 13 questions, 38 minutes, 15%, graphing calculator required | `bc-draft.md:16` |
| Section II Part A has 2 free-response questions, 30 minutes, 16.7%, graphing calculator required | `bc-draft.md:17` |
| Section II Part B has 4 free-response questions, 60 minutes, 33.3%, no calculator | `bc-draft.md:18` |
| 42 multiple-choice and 6 free-response questions in 190 minutes | `bc-draft.md:19` |
| Functions are algebraic, exponential, logarithmic, trigonometric or general; representations are analytical, graphical, tabular or verbal | `bc-draft.md:23-25` |
| Free response mixes procedural and conceptual work; at least two questions have a real-world setting | `bc-draft.md:25-27` |
| Three of the six free-response questions are common to AB and BC and assess AB scope | `bc-draft.md:27-29` |
| Weight range of each unit in the BC multiple-choice section; the ranges are planning constraints, not a per-form quota | `bc-draft.md:40-52` |
| Skill groups 1.C-1.D, 1.E-1.F, 2.A-2.B, 2.C-2.E, 3.B-3.D, 3.E-3.G, 4.A-4.E; 1.A-1.B and 3.A are not assessed | `bc-draft.md:70-80` |
| Practice ranges for multiple choice (50-70, 15-30, 10-20; Practice 4 not assessed) and for free response (35-60, 10-20, 35-60, 10-25) | `bc-draft.md:91-93` |
| Units 9 and 10, and topics 6.11 to 6.13, 7.5, 7.9 and 8.13, are BC-only | `bc-draft.md:87-88, 99-107` |
| The unit weights describe multiple-choice coverage | `bc-draft.md:108-109` |
| A calculator is available only in Section I Part B and Section II Part A | `bc-tech.md:10-14` |
| The calculator plots in a window, finds zeros, gives a derivative at a point and a definite integral; a table of values is a practice-design addition | `bc-tech.md:22-32` |
| A written answer that uses a calculator result shows the setup and the value | `bc-tech.md:34-37` |
| The practice calculator is offline, original and only in the two calculator parts; it implies no symbolic algebra | `bc-tech.md:41-46, 59-63` |

The spec also says that exact per-unit counts, item-level skills, rubrics and calculator behaviour are assumptions that must be labelled (`bc-draft.md:129-131`). The assumptions below are those, and the spec's open flow decisions (break length, navigation, revisiting, restoring the calculator, `bc-draft.md:119-127`) belong to #358, not to the blueprint. The one design rule that keeps any #358 outcome workable is that every question in `frq-b` stands alone: none relies on a number, figure or result from `frq-a`.

| Id | Practice assumption |
|---|---|
| BC-A1 | Four options A to D with one correct answer. |
| BC-A2 | Nine points per free-response question in three or four parts, one to four points per part, each point worth one. |
| BC-A3 | One raw point per multiple-choice question; no penalty. |
| BC-A4 | Numeric answers to calculator work are given to three decimal places, rounded half up in the key and accepted rounded or truncated in free response. |
| BC-A5 | Free-response answers need not be simplified; every equivalent form earns the point. |
| BC-A6 | Free-response questions 1, 3 and 4 are the AB-common ones; 2, 5 and 6 are BC. Questions 1 and 2 are in `frq-a`, 3 to 6 in `frq-b`. |
| BC-A7 | Display numbers run 1 to 42 and 1 to 6. |
| BC-A8 | The strand index, its labels and unit placements, and the coverage groups in the table below. |
| BC-A9 | The number of Part B questions per unit. |
| BC-A10 | The five forms use pairwise different practice splits. |
| BC-A11 | Practice 1 holds 19 to 29 free-response points (narrower than the certified 35-60%) to keep the section balanced. |
| BC-A12 | The rule for tagging a rubric point with a skill group (below). |
| BC-A13 | Part B has 8 to 10 calculator-active and 3 to 5 neutral questions, and minimum operation coverage. |
| BC-A14 | Representation, family and applied-context ranges, and the vocabulary of fingerprints. |
| BC-A15 | Difficulty split, seconds per question, 5% reserve, ordering rules and free-response timing. |
| BC-A16 | Key balance, run and period rules and the key-distance minimum. |
| BC-A17 | The calculator operations a plan may require beyond the spec's minimum (`table`, `evaluate`, `intersect`, `extremum`) and what is excluded. |
| BC-A18 | Fingerprint, concept, archetype and theme diversity rules. |
| BC-A19 | Question 2 is built on Unit 9 and question 6 on Unit 10 in every form. |
| BC-A20 | The adopted allocation: each form's practice split, each free-response question's part points and practice quota, and the theme of question 2 with the strands that carry it (below). |

## Identity

The catalogue tuple is `(calculus-bc, may-2027, bc-N)` for N from 1 to 5. A planning record also carries `revision: bc-2027-r1`; an approved allocation change bumps it. Modules are `mcq-a`, `mcq-b`, `frq-a` and `frq-b`. An item id is `<form>-<module>-qNN`, numbered from 01 within each module: question 30 is `bc-1-mcq-b-q01` and free-response question 3 is `bc-1-frq-b-q01`. Display numbers (1 to 42 and 1 to 6) are kept in the `number` field and never used to build an id by hand. In reports a free-response part is `<item>/a` and a point is `<item>/a1`. The planning records use `schema_version: 1`, which is a different number from the package version 2 that #338 compiles.

| Module | Kind | Questions | Minutes | Share (tenths of a percent) | Calculator |
|---|---|---:|---:|---:|---|
| `mcq-a` | choice | 29 | 62 | 350 | off |
| `mcq-b` | choice | 13 | 38 | 150 | graphing |
| `frq-a` | paper | 2 | 30 | 167 | graphing |
| `frq-b` | paper | 4 | 60 | 333 | off |

`profile.yaml` is an authoring expectation of exactly this table plus `scoring: weighted-rubric`, the four options and `break_after: mcq-b`. It is not a runtime registry entry and nothing reads it at run time. #358 compares its real profile to it when the two integrate. The break length, skipping, review, `includes` and reset policy are #358's and are not recorded. #361 owns scoring; the composite formula `35·a/29 + 15·b/13 + 16.7·c/18 + 33.3·d/36` (part sums of raw points, shown to a tenth) was only a recommendation and is not frozen here. #361 settled on 50% of the pooled keyed fraction plus 50% of the pooled rubric fraction instead (`docs/contracts.md`).

## The files

| File | Purpose |
|---|---|
| `blueprints/calculus-bc/bc-N.yaml` | One form: 42 multiple-choice slots and 6 free-response plans (schema `bc-blueprint`). |
| `blueprints/calculus-bc/strands.yaml` | The strand index (schema `bc-strands`). |
| `blueprints/calculus-bc/profile.yaml` | The profile expectation (schema `bc-profile-expectation`). |
| `blueprints/calculus-bc/frq-matrix.yaml` | The generated free-response matrix, produced once all five forms exist; never edited by hand. |
| `blueprints/calculus-bc/fixtures/` | Failing cases as mutation records (below). |
| `reviews/calculus-bc/<form>/checks.yaml` | The check ledger of a form (schema `bc-checks`). Two levels below `reviews/`, so the Cybersecurity scan of `reviews/*/ledger.yaml` does not see it. |

No new file is added at the top of `blueprints/`, whose files and `README.md` are pinned by hash.

## The strand index

The certified spec lists no topic, learning objective or essential-knowledge ids for calculus. The blueprint therefore plans on a project-owned index of 74 strands, each in one unit and marked `ab` or `bc-only`. A strand carries a topic number only where the spec states one: 6.11 (parts), 6.12 (partial fractions), 6.13 (improper integrals), 7.5 (Euler), 7.9 (logistic) and 8.13 (arc length). Unit 9 and 10 strands take their unit from `bc-draft.md:99-104`; the rest follow the unit titles. Five placements rest on general knowledge and are marked `basis: general-knowledge` so a certified topic index can confirm or move them: `u4-lhospital`, `u4-linearization`, `u3-higher-order`, `u1-ivt` and `u8-average-value`. No blueprint claims full objective coverage and none carries a learning-objective or essential-knowledge id.

`strand index` checks `strands.yaml` itself, independently of any form: the six certified BC-only strands are present with exactly their topic numbers (6.11 `u6-parts`, 6.12 `u6-partial-fractions`, 6.13 `u6-improper`, 7.5 `u7-euler`, 7.9 `u7-logistic`, 8.13 `u8-arc-length`), each in the unit and scope the spec gives (`bc-draft.md:87-88, 99-107`); no other strand carries a topic number; Units 9 and 10 are `bc-only`; and every strand of Units 1 to 8 other than those six is `ab`. An invented or reassigned topic id, or a strand moved between units or scopes, fails with the rule `strand index`.

Skills are planned on the seven skill groups, not on single letters, for the same reason.

## What a form records

A slot (Section I) has: `number`, `id`, `module`, `unit`, `strand`, `skill_group`, `representation`, `figure`, `family`, `context`, `calculator`, `response_format`, `answer_form`, `check`, `difficulty`, `seconds`, `option_order`, `planned_key` and a `fingerprint` of `task_shape`, `given` and `concept`. A free-response plan has `number`, `id`, `module`, `scope`, `theme`, `archetype`, `setting`, `representations`, `figure`, `practice_points` and `parts`; a part has its `strand`, `calculator`, `answer_form`, `check`, `method_named`, `seconds` and `points`, and a point has an `id` (`a1`, `a2`, …), a `skill_group` and a `kind`. The header carries `practice_split` and the `key_grid` of each multiple-choice module. Times are whole seconds because the repository's YAML loader has no decimals.

`figure` and `check` and `option_order` are derived and the validator checks the derivation. `figure` is `none` unless the representation is graphical or the answer form is `graph-choice`; then it follows the `given` (a graph of `f` gives `function-graph`, a graph of `f′` `derivative-graph`, and so on) and otherwise `option-graphs`. `check` is `numeric` for `decimal-3`, `exact` for `exact-number` and `interval`, `structural` for `expression`, `equation` and `setup`, and `editorial` for `statement` and `graph-choice`; an active slot whose answer is an `exact-number` or a `statement` is `numeric`. `option_order` is `natural-numeric` for `exact-number` and `decimal-3` answers and `free` otherwise; key balance is reached by choosing the options, never by breaking natural order.

Calculator classes: `none` (not permitted; every `mcq-a` slot and every `frq-b` part), `neutral` (available, not needed; `mcq-b` and `frq-a`) and `active` (a listed operation is needed to finish in time; `mcq-b` and `frq-a`). The spec says what each part allows, not that every question there needs the tool, so neutral questions are legitimate.

## The rules

Every violation prints `<where>: <rule>: measured <value>, limit <limit>` with an optional note, as `apcy blueprint check` does. Output is sorted, so a run is reproducible. A file that breaks its schema fails with the rule `schema` and is not judged further.

Rules take a slot's part from its `number`, so a wrong `module` produces one diagnostic and not six.

| Group | Rules and what they require |
|---|---|
| Shape | `schema`; `file name` (the `form` field equals the file stem); `form id`; `profile` (program, edition and revision equal the profile expectation); `vocabulary` (a controlled value outside its list, with the list printed) |
| Part | `slot numbers` (1 to 42, each once, in order); `module range` (the module matches the number); `item id`; `part item count` (29, 13, 2 and 4); `part calculator` (class `none` in `mcq-a` and `frq-b`; `neutral` or `active` in `mcq-b` and `frq-a`); `frq module` (questions 1 and 2 in `frq-a`, 3 to 6 in `frq-b`); `frq scope` (questions 1, 3 and 4 are `ab-common` and use `ab` strands only; 2, 5 and 6 are `bc`) |
| Topic | `strand index` (the strand exists and is in the slot's unit); `unit band` (see below); `strand cap` (one Section I slot per strand per form); `required strand group`; `part B unit range` |
| Skills | `skill group` (Section I uses the first six; Practice 4 only on free-response points); `practice share` (21-29, 7-12 and 5-8 slots in Practices 1 to 3, derived from the certified percentages); `practice split record`; `frq practice share` (19-29, 6-10, 19-32 and 6-13 points; and each question's `practice_points` equals its points) |
| Representation | `representation mix` (analytic 22-28, graphical 6-10, tabular 4-6, verbal 4-8); `part representation` (each module has all four); `figure`; `family mix` (at least 3 of each family); `applied count` (4 to 10) |
| Calculator | `calculator support`; `calculator active count` (8-10 active and 3-5 neutral in `mcq-b`); `calculator op coverage`; `calculator answer form` (a `decimal-3` answer needs class `active`); `frq calculator setup`; `frq calculator load` |
| Key | `key grid` (the header strings equal the slots' `planned_key`); `key count`; `run length`, `run count`, `periodic pattern` (from `keyrules`); `option order`; `answer check` |
| Difficulty and time | `difficulty split` (easy 12 ± 2, medium 20 ± 4, hard 10 ± 2); `early difficulty` (the first four of each module are not hard); `hard run` (no three hard slots in a row); `adjacent unit` (neighbours differ in unit); `seconds range`; `timing budget` |
| Section II | `frq count`; `frq points`; `frq point ids`; `frq timing`; `frq setting`; `frq theme distinct`; `frq bc points`; `frq series`; `frq unit`; `frq representations` |
| Across forms | `form ids`; `practice split distinct`; `cross-form key distance`; `fingerprint distance`; `concept unique`; `frq archetype unique`; and, with all five forms, `mean difficulty`, `strand batch coverage`, `bc-only batch coverage`, `frq q2 rotation`, `frq tabular forms`, `frq matrix` |

**Unit bands.** The certified percentages (`bc-draft.md:40-49`) on 42 questions allow 3 or 4 questions in each 5-10% unit, 5 or 6 in each 10-15% unit and 7 or 8 in each 15-20% unit. The smallest allowed counts already add up to 42, so the only whole-number allocation inside every band is 3, 3, 3, 3, 5, 7, 3, 3, 5, 7 for Units 1 to 10, and every form uses it. A test proves the uniqueness by enumeration. The validator checks the bands; the vector is derived. Part B (`mcq-b`) questions per unit are limited to 0-1, 0-1, 0-1, 1-2, 1-2, 2-3, 0-1, 1-2, 1-3 and 1-2 (BC-A9).

**Coverage groups (BC-A8).** In Section I of each form: at least one parametric slot, one vector slot and one polar slot; at least three distinct series-convergence strands; at least two power-series or Taylor strands. Across Sections I and II of each form: integration by parts, partial fractions and improper integrals each at least once; Euler's method or the logistic model at least once; the alternating-series or Lagrange error bound at least once. With all five forms: every strand has 2 to 5 Section I slots, and `u7-euler`, `u7-logistic` and `u8-arc-length` are used at least three times counting free-response parts.

**Practice split and the adopted allocation (`adopted allocation`).** The five forms' Section I practice splits (slots in Practices 1, 2 and 3) are 27/8/7, 27/7/8, 25/9/8, 23/11/8 and 26/8/8 (BC-A10). The rule `adopted allocation` pins them one form at a time, so a form cannot move to another form's split without failing (`<form> practice split`). It pins in the same way the part points of each free-response question (`<form> frq N part points`), the practice quota of each question (`<form> frq N practice quota`) and the theme of question 2 (`<form> frq 2 theme`: parametric, polar, vector, parametric, polar across the five forms). The constants hold the adopted values (`ADOPTED_PRACTICE_SPLIT`, `ADOPTED_FRQ_PLAN`, `ADOPTED_Q2_THEME`); a change to any of them is an approved allocation change and bumps `revision`.

**Question 2 strands (`frq q2 strands`).** The theme label of question 2 must be carried by its strands: a `parametric` question has a Unit 9 parametric strand, a `polar` question a polar strand and a `vector` question a vector-valued strand, and its parts use no strand of another theme's family (`Q2_THEME_STRANDS`). A label over the wrong strands fails, so the rotation across the five forms (`frq q2 rotation`) rests on content and not on the label.

**Rubric-point tagging (BC-A12).** A point is tagged `1.C-1.D` when it chooses the procedure (the integral, equation or derivative to compute); `1.E-1.F` when it carries out a procedure or states a value that follows; `2.A-2.B` when it reads a value from a graph, table or model; `2.C-2.E` when it restates information in another form or ties a property of a derivative to one of the function; `3.B-3.D` when it selects or applies a named definition, theorem or test whose hypotheses matter; `3.E-3.G` for a reason, an interpretation in context or a conclusion drawn from work shown; and `4.A-4.E` when the point depends on units, required accuracy, notation or a correctly presented final form.

**Time.** Each slot has `seconds` inside the range for its module and difficulty: `mcq-a` easy 60-90, medium 100-140, hard 150-200; `mcq-b` easy 90-130, medium 140-180, hard 190-240. The planned seconds of a module add up to 85-95% of its minutes (3,162-3,534 in `mcq-a`, 1,938-2,166 in `mcq-b`), which reserves at least 5% for review. A free-response part is planned at 60 to 120 seconds per point (the plans use 90) and a question at 720 to 840 seconds, inside its 15-minute allowance.

**Keys.** Each letter is the planned key 10 or 11 times on a form, 7 or 8 times in `mcq-a` and 3 or 4 times in `mcq-b`. The run, run-count and periodic-pattern rules of `keyrules.grid_violations` are called on the header grid of each module with the gap-aware mode (`complete=False`), so the Cybersecurity values apply and positions in a diagnostic are positions inside the module. Any two forms' 42-position grids differ in at least 28 positions, measured with `keyrules.grid_distance`. Keys are planned per form; unlike the SAT forms there is no pooled key.

## The calculator

Every calculator-active slot or part names the operations it needs, from the eight of ADR 0004 and `bc-tech.md`: `evaluate`, `plot`, `table`, `root`, `intersect`, `extremum`, `derivative` and `integral`. Two sources are kept apart. The certified spec (`bc-tech.md:22-29`) requires four capabilities: plotting in a window, finding zeros, a derivative at a point and a definite integral (`CALCULATOR_SPEC_MINIMUM`). A table of values is a practice-design addition (`bc-tech.md:26, 28-32`, `CALCULATOR_SPEC_PRACTICE_DESIGN`). `evaluate`, `intersect` and `extremum` are this project's own (ADR 0004; `CALCULATOR_PRACTICE_OPS`) and BC-A17 and the coverage counts below are practice policy (BC-A13), not certified requirements. Each operates on one expression in `x`, in radians. A plan may add the feature `user-function` and nothing else. These values always fail the rule `calculator support`, with the reason printed:

- no symbolic algebra: `symbolic`, `cas-derivative`, `cas-solve`, `symbolic-antiderivative` (tracker #336);
- an operation taking another operation's result: `nested-operator` (ADR 0004 section 2);
- integrands the integrator rejects: `improper-integral`, `singular-integrand`, `discontinuous-integrand` (ADR 0004 section 3);
- a derivative at a cusp: `cusp-derivative`; a root without a sign change: `tangent-root`;
- a calculator-active accumulation function: the `u6-accumulation-function` strand with class `active` must reduce to one `root` and one `integral` and nothing else (`ACCUMULATION_OPS`), because the tool has no function-valued integral; the rule is `calculator support`;
- facilities the tool does not have: `parametric-plot`, `polar-plot`, `piecewise-definition`, `finite-sum`, `sequence`, `slope-field`, `implicit-plot`, `ode-solver`, `matrix`, `complex`, `multi-variable`, `regression`, `degree-mode-required`.

An unknown value fails with the list of supported ones. Operations or features listed under class `none` or `neutral`, and class `active` without an operation, fail the same rule, as does any class other than `none` on a `u6-improper` strand. A polar or parametric task that uses the calculator is one the student reduces to a single-variable expression (speed as the square root of `x′(t)² + y′(t)²`, polar area as `½r²`), because plotting those curves natively belongs to #363 and the first pilot form is built without it. Changing that needs a tracker decision after #363 is qualified.

ADR 0004 section 2 limits a calculator job to 100,000 evaluation steps (`ADR_STEP_BUDGET`); a job that would exceed it fails with `budgetExceeded` (or `limitExceeded` for a size limit) and returns no value, and an item whose intended path gives either is rejected like the other error codes. The extremum coordinate tolerance of the ADR corpus is 1e-6 (`ADR_TOLERANCES`, with root 1e-8, derivative 1e-8 relative and integral 1e-9); these are fixture acceptance tolerances, not claims about every input.

The limits of ADR 0004 bind every active plan: variable `x` only, the names of ADR 0004 section 2, at most 512 characters, 256 nodes and depth 32 per row and 32 rows; roots are simple with a sign change; derivatives are of smooth local rates; integrands are finite, bounded and continuous on the closed interval. The blueprint holds no expressions, so it enforces these through the feature list above. The expressions themselves are judged when an item exists: each active item carries the ordered operations and exact expression strings of its reference solution, a replay through the calculator must match within the ADR 0004 corpus tolerances (elementary values 1e-12 relative, simple root coordinate 1e-8, extremum coordinate 1e-6, derivative 1e-8 relative, integral 1e-9) on selected regular cases, and the ledger records `calc_path: pending` until the calculator exists (#346, #349, #359) and `verified` after.

Counts in `mcq-b`: among the active questions at least three use `integral`, at least one `derivative` and at least two `root` or `intersect`. In `frq-a` each question has at least two active parts worth at least four points, and the two questions together use `integral` and at least two of {`derivative`}, {`root` or `intersect`}, {`extremum`}. A part that uses `integral`, `root` or `intersect` has a `setup` point (`bc-tech.md:34-37`).

## Diversity across forms (BC-A18)

Two Section I slots on the same strand anywhere in the batch differ in at least two of `task_shape`, `given`, `family`, `representation` and `answer_form`. Every `concept` label is unique in the batch (210 labels) and every free-response `archetype` is unique (30 labels). Inside a form the six `theme` values differ, and question 2 rotates through parametric, polar and vector across the forms. Applied settings are original and registered per form in `registry/scenarios.yaml` under the namespaces `bc-1` to `bc-5` when drafted; no setting, object or named person is shared between forms. A free-response part and a Section I slot on the same strand in one form must not ask for the same decision; the validator cannot see this, so the cross-item screen of the protocol checks it.

## Projections: `conform` and `keys`

There are no drafted Calculus BC items and the compiled package format has not landed, so `apcy blueprint bc conform` and `apcy blueprint bc keys PROJECTION` read a synthetic projection. It is a YAML file with `schema_version: 1`, `revision`, `program`, `edition`, `form` and `items`. A multiple-choice item has `id`, `number`, `module`, `unit`, `strand`, `skill_group`, `representation`, `figure`, `family`, `context`, `calculator` (`class` and `ops`), `answer_form`, `check`, `difficulty`, `option_order`, `key` and four `options` (`id` A to D and `text`). A free-response item has `id`, `number`, `module`, `scope`, `theme`, `setting` and `parts` (`part`, `strand`, `calculator`, `answer_form`, `check` and `points` of `id` and `skill_group`). The file is validated against the closed schema `bc-projection` before anything is compared: unknown or missing fields, a boolean or string `schema_version`, a list for `form`, `null` option text or `calculators`, malformed points, features on a no-calculator item, and an id of the other response kind (a free-response id on a choice item) fail the rule `projection` and the command goes on to print them; it never raises. An item id repeated within a file, or across the files of one command, fails `projection` (`repeated in <first> and <second>`) and the repeat is dropped before the comparison, so the same projection given twice cannot be counted twice or overwrite the first grid of a form. When #355 to #357 integrate, an adapter derives the same projection from the compiled package and the comparison does not change.

`conform` joins items to slots by id in both directions: an item with no slot fails `conform id`, a slot with no item is a warning and, with `--complete`, `conform complete`. Each difference prints `slot match (<field>)` with the item's value, the slot's value and the slot number. `conform` requires exactly four non-blank options on every projected choice item (rule `options`, also under `--complete`); `keys` checks four distinct non-blank options A to D, a key among them, the key against `planned_key` (`slot match (key)`), ascending numbers for a `natural-numeric` slot (`option order`), and, on the keys present, the gap-aware run and period rules of `keyrules`; with `--complete` it also requires every key, the per-module counts, the whole-form count of each letter (`key count`: 10 or 11 of A, B, C and D over the 42 keys together) and, across projections, the key distance. The calculator comparison includes `features`. A `keys` run over the planned keys of the blueprints also requires slot coverage (`slot numbers`), so an empty `slots: []` is a violation and never a division by zero. A projection that matches its plan does not show that the plan's key is mathematically right: the sealed solves of the protocol do.

## The protocol `bc-checks/1`

The protocol applies to every form. #355 to #357 and the later form issues execute it. A change needs a tracker decision and a new protocol id.

**Independent solving.** An author writes the item, key, worked solution and distractor notes. A solver works the item without them. A machine check recomputes the key when the slot's `check` is `exact`, `numeric` or `structural`. A solver sees the student view only: the stem, the figure and the options, or the free-response prompt, plus the part's calculator status. It never sees the key, the worked solution, the rubric, the distractor notes or the slot's `planned_key`, `check` and `concept`. The solver's table of answers is committed and its SHA-256 recorded before any key is opened to that solver (the *seal*). A solver never solves an item it wrote or edited, and all sessions of one model family count as one solver.

**How many solves.** One blind solve from a family other than the author's for every item. Two, from two different families other than the author's, for every hard slot, every `editorial` check, every free-response part, and every item where a first solve disagreed with the key. For free response the solvers write full solutions; a scorer who is not the author applies the rubric to each, and a point that the reference earns and a correct solver does not, or the reverse, is a finding against the rubric. Each solve records its seconds; a solve over 1.5 times the slot's `seconds` is a `time` finding.

**Precision.**

- A numeric reference is computed to at least 10 significant digits by two different methods (for example adaptive Gauss-Kronrod and Richardson-extrapolated Simpson for an integral, bisection and Newton for a root), agreeing to 1e-9 relative (absolute below 1). Routines are test-local and use the Python standard library; no symbolic package.
- The key is the reference rounded to 0.001, ties away from zero. Free-response scoring accepts the rounded value, the truncated value and any longer decimal that agrees with the reference in its first three places.
- Stability margin: with `t = 1000 × value`, the item is acceptable only if `t` is at least 0.05 from the nearest multiple of 0.5. Otherwise the fourth decimal decides and the numbers change.
- Premature rounding: recompute with each intermediate rounded to three places. For multiple choice the result must still be nearer the key than any distractor by at least half the gap; for free response the scoring note records that value as not earning the answer point.
- `decimal-3` options differ pairwise by at least 0.01 and by at least 0.5% of the key. A `none`-class answer is exact; multiple-choice options show one form of each value, never two equivalent expressions.
- The ledger enforces the numbers it can see (`ledger reference`, `ledger rounding`, `ledger exact key`; same rules for multiple-choice and free-response rows): the reference parses as a finite decimal and, for a `decimal-3` answer only, has at least ten significant digits; the two methods are distinct (a blank method name is no method, and names are compared after trimming and lowercasing) and each agrees with the reference to 1e-9 relative (absolute below 1) and the recorded `agreement` is that number or smaller, never the string `1.0`; the recorded `rounded` value equals the reference rounded half away from zero and `truncated` equals the reference truncated, both to 0.001; the key of a multiple-choice row equals the rounded value; and a `decimal-3` row has `margin_ok` true, recomputed from the reference (`t` at least 0.05 from a multiple of 0.5, computed at high precision so that a reference such as `2.61804999999999999999999999999` is not rounded up to the margin), with `rounded` present. A free-response decimal row with `margin_ok` false or `rounded` null fails. An `exact-number` multiple-choice row with a numeric machine check (an active slot) is not rounded: its keyed option (`key_value`, a plain decimal or fraction) must equal the reference within the same agreement limit, or the row fails `ledger exact key`. An exact reference is written as itself, so exact zero is `0` (any spelling of zero, such as `0.0000000000`, is the same value and has no significant digits to count); an exact integer needs no padding to ten digits.
- Each active item is checked against the calculator limits above; an item that would give `undefinedInInterval`, `notConverged`, `noRoot`, `limitExceeded` or `budgetExceeded` on its intended path is rejected. A plot-dependent item states its domain as a closed interval.

**Equivalent methods.** The worked solution lists every in-scope method that reaches the answer in the time budget, and the solver records its method. Two valid in-scope methods that give different answers make the item ambiguous, which is a finding. A rubric point is earned by any valid method unless the part names one (`method_named: true`, for example Euler's method). A valid method outside the course is accepted in free-response notes and may not be required by a multiple-choice item. In an `ab-common` question a solver flags any part whose fastest in-scope route uses a `bc-only` strand (a `scope` finding). A point that may be earned from an earlier wrong value says which point it follows; no part depends on a part that itself depends on another, and a part never needs a correct earlier answer unless the prompt restates it. Each rubric lists its accepted equivalent forms (antiderivatives up to a constant, equivalent interval notation, either named test where both apply).

**Duplicates.** At plan time the fingerprint, concept, archetype and theme rules above. At text level `apcy dupes` over BC items, parts, drills and guide questions at its 0.50 failure threshold, after normalising mathematics (numbers to a placeholder, single-letter names to a placeholder, `\frac`, `/` and `÷` to one token, `ln` and `log_e` to one token, formula whitespace removed); the first pull request that adds BC items implements that normaliser. At skeleton level each verified item records the solution template with its constants removed, and no skeleton repeats in the batch or between forms and drills. Solvers list pairs that felt like the same question and each pair is adjudicated. Authors write from their own knowledge of calculus and never reproduce, adapt or renumber a published question.

**Misleading clues.** Each item is checked for, and the ledger records that it was checked for: a key that is the only option of a different length or form; units, sign, parity or size settling the answer without calculus; dependent options; a figure that gives the answer away or is not drawn to its function; another item, option, figure or prompt on the form that gives the key or method (each item is solved with its neighbours covered, then against the whole form); in Part B, testing the four options in the calculator replacing the intended reasoning in under half the budget, and in Part A an arithmetic load no hand solution can meet; wording such as "all of the above" or more than two Roman-numeral items on a form; and distractors that are not each a named error or that are correct under a reasonable reading (at most one degree-mode distractor per form).

**Original diagrams.** Every figure is drawn for this project from the item's own definition. The item carries a figure spec (function or data, domain, window, grid step, marked points) and the figure is generated from it, or hand-written and then machine-checked against it so that every plotted key point lies within half a minor grid unit of the function value. Nothing is traced, scanned or redrawn from a published graph, and no third-party artwork, icons or marks are used. Values a solver must read lie on grid intersections or are labelled; graphs name their function; endpoints are hollow or filled dots; slope fields use an integer lattice with equal-length segments; polar figures show the axis and radial labels; parametric paths show direction and labelled parameter values; figures are legible in grayscale at booklet scale. Alt text describes structure without stating the answer, and a piecewise graph has a long description listing its vertices. Figures are never shared between items, and a figure's bytes are part of its item hash.

**Adjudication.** If all solves and the machine check agree with the key the outcome is `agree`. If the machine check and a solver disagree with the key the outcome is `key-corrected` or `item-revised`. If the machine check agrees and one solver disagrees, a second blind solve decides: agreement with the key is `solver-error` (with the error named, and two agreeing solves from other families), otherwise the item is ambiguous and `item-revised`. An `editorial` check that its two solvers do not both confirm is `item-revised`. A slot that no sound item can meet is `slot-change`, which is a tracker decision, a blueprint edit and a new pin. A dropped item is `withdrawn-replaced` and the slot stands. A key disagreement is never waived. A revised item has a new hash and every check is repeated on it by a solver who did not see the old key. The adjudicator is neither the author nor the dissenting solver.

The validator applies this table to the recorded outcome and solves (`ledger outcome`):

| Outcome | What the row must show |
|---|---|
| `agree` | no dissenting solve; `supersedes_hash` null |
| `solver-error` | one dissenting family, a machine check that passed (not `none`), and two agreeing solves from two other families; a family with any dissenting session is one solver that dissents and never counts as agreeing, even for its agreeing sessions; `supersedes_hash` null |
| `key-corrected`, `item-revised`, `slot-change`, `withdrawn-replaced` | `supersedes_hash` is the hash of the replaced item and differs from the current `item_hash`; the solves on the row are of the current item (each solve's `item_hash` equals the row's) and all agree, from two families other than the author's |

So both solvers dissenting with outcome `agree`, a revised item with the old hash and a solve still carrying the old key's disagreement are all rejected. A row's `status` must also say what happened: `agree` with a dissenting solve or with an adjudication record, or `adjudicated` without one, fails `ledger solve`.

## The check ledger

`reviews/calculus-bc/<form>/checks.yaml` has `schema_version`, `protocol` (`bc-checks/1`), `revision`, `form`, `blueprint_sha256` (the SHA-256 of the form file's bytes), and four lists.

- `inventory`: one entry per slot (48 per form) with its `id`, a `slot_sha256` and a `state` of `planned`, `drafted`, `checked` or `accepted`. The slot hash is the SHA-256 of the canonical JSON (sorted keys, `package.canonical_json`) of `{module, plan, strands}`: the module record, the slot or free-response plan as written, and the index records of the strands it names. A change to any of them makes the entry stale.
- `events`: plan-stage reviews of the blueprint itself, each with an `id`, a `phase` (`plan`, `draft`, `gate` or `recheck`), a `kind` (`structural` or `editorial`), a `date`, an `author` and a `reviewer` (each a model and a family), the `source_sha256` reviewed, a `verdict` (`pass`, `revise` or `blocked`), an optional `report` path and the `findings` it raised. An independent editorial plan check is what "log an independent solve or editorial check" means for a plan that has no answers yet.
- `rows`: one per checked multiple-choice item or free-response part. A row has the `item` id (and `part` for free response), the `response_format`, the `item_hash`, the `author`, then `key` and `key_value` (multiple choice) or `reference_answer` and `points` (free response, each point's id, whether the reference earns it and whether each solver did); the `solves`; the `machine` record (`kind`, the `reference`, the `methods`, their `agreement`, the `rounded` and `truncated` values, `margin_ok`, `calc_path` and `result`); the five `screens` (`duplicate`, `clues`, `figure`, `scope`, `time`, each `clear`, `flagged`, `adjudicated` or `n/a`); a `status` (`agree`, `disputed` or `adjudicated`); and an `adjudication` or null. A solve records its `solver` (model and family), `blind`, the `sealed_sha256`, the `item_hash` it solved (the row's current hash), the `answer`, the `value`, the `method`, the `seconds` and whether it `agrees`. Each point of a free-response row has one `solvers` result per solve, in order.
- `findings`: `id`, `item`, `kind` (`key`, `ambiguity`, `duplicate`, `clue`, `figure`, `scope`, `time`, `rubric` or `blueprint`), `status` (`open`, `fixed`, `disputed` or `withdrawn`) and a `summary`.

A ledger never holds an answer key, a solution or a rubric text. The Cybersecurity council ledger (`reviews/<exam>/ledger.yaml`) is a different record and is not read here. Council acceptance rounds for BC forms use that format later.

A file that is not valid YAML, or whose tagged scalar cannot be constructed (`a: !!int abc`), is a diagnostic (`YAML error`) and exit status 1 for a projection or ledger file and 2 for a `--hashes` file, never a traceback. A hash is exactly 64 lowercase hex digits with nothing after them, not even a newline (a YAML literal block ends with one).

`apcy blueprint bc ledger` fails (rule names in `code`) when: the form, revision or `blueprint_sha256` is not the current one (`ledger form`, `ledger blueprint hash`); the inventory misses, repeats or invents a slot, or a `slot_sha256` is stale (`ledger inventory`, `ledger slot hash`); a checked or accepted item has no row, a free-response part has no row, a row has no inventory entry or its item is only planned (`ledger row coverage`); an `item_hash` differs from the current content, when the hashes are supplied (`ledger item hash`); a `key` differs from `planned_key` or a free-response row's points differ from the plan's (`ledger key`); a solve is not blind (`ledger blind`); a solver's family equals the author's, in a row or an event (`ledger family`); a solve disagrees with the key and the row has no adjudication, or `agrees` contradicts the answer and the key, or the status is `disputed` (`ledger solve`); a hard, `editorial` or free-response row, or one with a disagreement, has fewer than two solves from two other families, or any row has none (`ledger solve count`); a `solver-error` outcome lacks two agreeing solves from other families (`ledger outcome`); `machine.kind` is not the one the plan's `check` needs, `machine.result` is not `pass`, or `calc_path` does not fit the calculator class (`ledger machine`); a numeric reference or its methods fail the precision rules above (`ledger reference`, `ledger rounding`); a free-response point has no result for a solve, the reference does not earn it, or a correct solve and the reference differ, with no `rubric` finding on the question (`ledger point`); a screen is neither clear, adjudicated nor `n/a`, a mandatory screen is `n/a` (`duplicate` and `clues` always, `figure` when the plan has a figure, `scope` in an `ab-common` question), or a solve is adjudicated without a record (`ledger screen`); a solve over 1.5 times the planned seconds has no `time` finding and an adjudicated time screen (`ledger time`); a finding is open or disputed (`ledger finding`); and the latest `editorial` plan event, or the latest `structural` one if there is any, reviewed another blueprint hash or did not pass, or there is no editorial plan event (`ledger event`). Each kind is judged on its own latest event by date, so an old passing editorial review cannot stand in for a later failed one. A `solver-error` or any adjudication names an adjudicator who is neither the author nor the dissenting solver; the validator checks the recorded outcome and solves, and the reviewers check the adjudicator.

Item hashes are the SHA-256 of an item's content (stem, figure bytes, options, key and solution for multiple choice; prompt, rubric and figures for free response). No content exists yet, so a ledger cannot recompute them: `--hashes FILE`, a map of item id (or `<item>/<part>`) to the current hash, turns the comparison on, and without it the command prints a notice that it was skipped. A file that is missing, is not valid UTF-8 YAML, is not a map, or holds a value that is not a 64-character SHA-256 string (an integer, a short string) is bad usage: the command prints `--hashes: ...` and exits 2 before judging any ledger.

## Fixtures

`blueprints/calculus-bc/fixtures/*.yaml` are mutation records: `base` (`bc-1`), `edits` (a list of `{op, path, value}`, where `op` is `set` or `delete` and a path is dotted keys with list elements chosen by index or by a field, as in `slots[number=3].calculator`), and `expect`, the diagnostics the changed form must produce as `{rule, where}` pairs. A case passes only if the set of rule names equals the expected set (unless it says `exact: false`) and every expected rule is reported at the stated location. The tests apply each record to the real `bc-1.yaml`, so there is no second copy of the form. The cases cover each required failure:

- wrong part: a calculator-active slot in Part A, a module that does not match the question number, an active part in a no-calculator free-response part, a BC-only strand in an AB-common question, and a coherent renumbering of the boundary slots;
- missing topic: polar replaced by another Unit 9 strand, a Unit 10 slot moved to Unit 6, an unknown strand, a missing improper-integral strand, a deleted strand field and a strand outside the slot's unit;
- inconsistent key: swapped planned keys, a letter used one time too many, a free option order on a numeric slot, and a check that does not match the answer form;
- unsupported calculator: polar plotting, symbolic differentiation, a symbolic antiderivative, a nested operation, an improper integral, a three-decimal answer without a calculator, and an operation under class `none`.

`fixtures/projection/` holds the same kinds of mutation for `conform` and `keys`, starting from `fixtures/base/projection.yaml`, and `fixtures/ledger/` holds mutations of a valid ledger that the tests build from the blueprint (its hashes follow the blueprint, so a static file would go stale). Each case is a regression test, and the ledger cases include the ledger-level forms of the inconsistent-key failure: a solve that disagrees with the key, a key that differs from the blueprint, and a stale item hash.

## Commands

All commands accept `--root DIR` (default `blueprints/calculus-bc`). Exit status is 0 when every rule holds, 1 for violations and 2 for bad usage.

- `uv run apcy blueprint bc check [--forms bc-1,...]` checks the forms. Without `--forms` it requires all five and never passes on a partial or empty batch. With a list, the per-form rules and the pairwise and uniqueness rules run on those forms, and a notice says that coverage, mean difficulty and the matrix were skipped.
- `uv run apcy blueprint bc conform PROJECTION... [--complete]` and `uv run apcy blueprint bc keys [PROJECTION...] [--forms ...] [--complete]` as described above; `keys` with no projection checks the planned keys of the blueprints.
- `uv run apcy blueprint bc matrix [--write | --check]` generates `frq-matrix.yaml` from the five forms, or fails if the committed file drifts from them. It refuses to run on a partial batch and checks that every form is complete first (the `frq matrix` rule, with the slot or question counts of each form), so neither `--write` nor `--check` can accept a matrix built from a form missing questions; an unreadable or non-UTF-8 committed matrix is a `frq matrix` diagnostic, and a matrix that cannot be written exits 2.
- `uv run apcy blueprint bc ledger LEDGER... [--hashes FILE]` checks ledgers against their blueprints.

`apcy blueprint check`, `apcy blueprint conform` and `apcy keys check` keep their Cybersecurity behaviour and defaults.
