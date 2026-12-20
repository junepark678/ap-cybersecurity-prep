# SAT blueprint rules

The rules every SAT practice-form blueprint (`blueprints/sat/`) must meet. This file is the written
source for the rule values. `apcy blueprint sat check` enforces them, `apcy blueprint sat conform`
holds authored items to the reservations, and `tools/apcy/sat_blueprint_constants.py` mirrors the
numbers, each marked FACT, PRACTICE or DERIVED. A correction to a value is a change to that one file
and to this one.

The decisions come from issue #367 and its reconciliation comment (rulings R1 to R10), under tracker
#336. Where a ruling is cited below, it is one of those.

## What is fact and what is practice

The certified spec under `specs/sat/` fixes the format of a practice form. A value tagged **FACT**
in the constants cites the file and lines that state it. The spec does not say how many questions
each skill gets in a module, in what order they come, how difficulty is split, or where the
unscored pretest questions sit. Those values are **PRACTICE** assumptions: local design decisions,
accepted by the reconciliation, with no calibration behind them. They must never be described as
the official layout, and nothing in this tooling reports an official score, a conversion, a routing
threshold or a measured difficulty. A **DERIVED** value is computed from others in the file.

| Format fact | Where it is certified |
|---|---|
| Reading and Writing has two modules of 27 questions in 32 minutes each; Math has two of 22 in 35 minutes each | `specs/sat/blueprint.md:8-12` |
| 98 questions are presented and 90 scored on a path; a path runs 134 minutes | `specs/sat/blueprint.md:12` |
| Each module has two unscored pretest items | `specs/sat/blueprint.md:14` |
| A 10-minute pause separates the sections; each module has its own timer | `specs/sat/blueprint.md:19-20` |
| The first module of a section has varied difficulty and decides whether the second is higher or lower | `specs/sat/blueprint.md:20-21` |
| Reading and Writing uses one short text or a related pair; tables, bar graphs and line graphs are the graphics; every question has four options | `specs/sat/blueprint.md:26-31` |
| Math items are discrete; multiple choice has four options and the rest are student-produced response (SPR); contexts may use data displays, figures and coordinate graphs | `specs/sat/blueprint.md:31-35` |
| Eight domains, 30 skills and their approximate shares | `specs/sat/blueprint.md:44-56` |
| About 75% of Math items are multiple choice | `specs/sat/responses-and-scoring.md:10-12` |
| Math allows a switchable calculator; none in Reading and Writing; no computer algebra; tool state belongs to the active module | `specs/sat/calculator.md:8-16`, `44` |
| Math has a reference sheet | `specs/sat/blueprint.md:63-70` |
| The spec files' object ids at certification | `docs/clean-room/wall-log.md:62-64` |

Each manifest pins the object ids of three spec files. If a spec file is revised, `check` fails
until the blueprint has been reviewed against the recertified text and the pins are updated.

## Structure of a form

- **Modules.** Six, in this order in the file: `r1`, `r2-lower`, `r2-upper`, `m1`, `m2-lower`,
  `m2-upper`. `r*` are Reading and Writing, `m*` are Math. Stage 1 is `r1` and `m1`; the others are
  the lower and upper alternatives of stage 2. Each module has 27 (Reading and Writing) or 22 (Math)
  slots, 32 or 35 minutes, `review: module` and no `includes`.
- **Plan.** Exactly five entries: module `r1`, a route from `r1`, a break, module `m1`, a route
  from `m1`. The break is 10 minutes and skippable. A route names its source and its `lower` and
  `upper` alternatives and records `rule: {kind: min-correct, v: 1}` and `scorable`, the number of
  non-pretest slots of the source (25 and 20). A threshold anywhere in a blueprint is a schema
  error: #371 supplies it through the profile when a package is compiled, and #370 binds the
  compiled package to the blueprint.
- **Paths.** Four: `ll`, `lu`, `ul`, `uu`, the branch taken in Reading and Writing and then in
  Math. A manifest lists them, and the check walks the plan itself to confirm the list.
- **Ids.** A slot's id is `<form>-<module>-qNN` and becomes the item id; its `number` restarts in
  each module and the id never does. A batch reserves 735 distinct ids.
- **Slots.** Every slot has `id`, `number`, `domain`, `skill`, `difficulty`, `pretest`, `format`
  (`choice-4` or `spr`), `stimulus` (`kind` and `graphic`) and planned `seconds`. A Reading and
  Writing slot adds `subject_area`; a Math slot adds `calculator_use`. No slot carries a key, a
  planned letter, a scored tag or a tool override.
- **Records.** `mix` (easy, medium, hard counts of a module), `scorable` and `totals` are recorded
  values that must equal what the slots add up to.

## Counts

| | Per module | Per path | Per form | Batch of five |
|---|---|---|---|---|
| Reading and Writing | 27 (25 scored, 2 pretest) | 54 (50 scored) | 81 | 405 |
| Math | 22 (20 scored, 2 pretest) | 44 (40 scored) | 66 | 330 |
| Total | | 98 (90 scored, 8 pretest) | 147 | 735 (675 scored, 60 pretest) |

A form has 20 path inventories across the batch. The check counts them from the slots, not from the
recorded `totals`.

**Domains.** Every path has the same domain counts, because the alternatives of a route are twins.

| Domain (Reading and Writing) | I | C | E | S |
|---|---|---|---|---|
| `r1` | 7 | 8 | 5 | 7 |
| `r2-lower`, `r2-upper` | 7 | 7 | 6 | 7 |
| Path, presented | 14 | 15 | 11 | 14 |
| Path, scored | 13 | 14 | 10 | 13 |

| Domain (Math) | A | AM | PDA | GT |
|---|---|---|---|---|
| `m1` | 8 | 7 | 4 | 3 |
| `m2-lower`, `m2-upper` | 7 | 8 | 3 | 4 |
| Path, presented | 15 | 15 | 7 | 7 |
| Path, scored | 14 | 14 | 6 | 6 |

The scored counts equal the published shares of 50 and 40 questions exactly. The shares are
approximate in the spec and not quotas for one form; matching them exactly is a practice choice.

**Skills.** Every path presents all 30 skills at least once and none more than ten times. The skill
counts inside a domain differ between the forms: each Reading and Writing form moves one question
between two skills of a domain in two domains, and the Math forms rotate which PDA skills sit in
`m1` and which Geometry skill appears once. The generator holds the tables; the check does not
re-derive them, it only checks coverage and the totals above.

## Difficulty

Three editorial bands, `easy`, `medium` and `hard`, with index weights 1, 2 and 3. They are
targets for the author and are confirmed by blind rating at the draft stage; they are not official
difficulty and not calibrated.

| | `r1` | `r2-lower` | `r2-upper` | `m1` | `m2-lower` | `m2-upper` |
|---|---|---|---|---|---|---|
| Easy / medium / hard | 9/10/8 | 14/10/3 | 3/10/14 | 7/8/7 | 10/9/3 | 3/9/10 |
| Mean index | 1.963 | 1.593 | 2.407 | 2.000 | 1.682 | 2.318 |

The six mixes are the same on all five forms, so each path type has the same planned mean
difficulty on every form.

- **Stage 1 is varied.** Every band holds at least 25% of its slots, the mean index lies from 1.90
  to 2.10, and each band has at least five scored slots (rules `routing mix`, `routing scored
  mix`).
- **Stage 2 leans.** In the lower module easy holds at least 45% and hard from one slot to 15%; the
  upper module mirrors this (rule `branch mix`).
- **The gap.** For each section, the mean index of the lower module is below that of the first
  module, which is below that of the upper module, and upper minus lower is at least 0.50. This is
  checked on presented items and again on scored items (rule `branch gap`). The generated forms
  give 0.815 for Reading and Writing and 0.636 for Math.
- **Twins.** At every position the upper band is at least the lower band, and strictly higher at
  half the positions or more (rule `twin difficulty`).

## Allocation rules

These describe what the generator does. The check enforces the properties in the right column of
the rules table below, not the generator's procedure, so a hand edit that keeps every property is
accepted.

- **Order.** Reading and Writing skills form contiguous groups in the order C-01, C-02, C-03, I-01,
  I-03, I-02, S-01, S-02, E-02, E-01, and difficulty never falls inside a group. Math slots
  interleave the four domains by rank, difficulty never falls across the module, and no three
  consecutive slots share a domain.
- **Bands.** The `j`th of `n` slots in a group has the rank key `(2j - 1) / 2n`, where a group is a
  skill in Reading and Writing and a domain in Math. Sorted by rank key, the first `e` slots are
  easy, the next `m` medium and the rest hard, for a module mix of `e/m/h`. Because the lower and
  upper modules share their slot sequence, the upper band is never below the lower one.
- **Pretest.** Two per module, never first or last. The domain pair of a stage-1 module is
  rotated by form; the stage-2 modules take the other two domains, so a path has one pretest slot
  in each of the eight domains. Math has exactly one SPR pretest slot, in `m1`.
- **SPR.** Reading and Writing is all four-option choice. Math has 6 SPR slots in `m1` and 5 in
  each `m2`, which makes 11 of 44 presented and 10 of 40 scored (25%) on every path. M-A-05,
  M-PDA-04, M-PDA-06 and M-PDA-07 are never SPR.
- **Stimulus.** RW-C-03 is `paired-text`, RW-E-01 is `notes`, and everything else is `text`. Each
  Reading and Writing module has one or two table, bar-graph or line-graph slots, all on RW-I-03.
  Math graphics are `figure` on geometry slots, `coordinate-graph` on early linear and nonlinear
  function slots, and `data-display` on three PDA skills; each Math module has at least one of
  each. Math `context` marks seven of 22 slots in every module.
- **Subject areas.** Reading and Writing slots take one of `literature`, `science`,
  `history-social-studies` and `humanities`. Literature is on four slots per module (limit three to
  five), only on C-01, C-02, I-01 and I-02. A graphic slot is science or history-social-studies.
- **Calculator use.** An annotation of how a calculator helps, never a requirement: `fit` on the
  two-variable data skill (M-PDA-04) only, choice-4 only, and at least one slot per path; `graph`
  on every M-AM-03 slot and the last M-AM-02 slot, at least one per Math module; `arithmetic` on a
  few PDA and geometry skills; `none` otherwise. No slot needs a feature the practice calculator
  lacks: it has no regression, intersection or root command.
- **Planned seconds.** Reading and Writing: a base by skill (45 to 95 seconds), plus 10 for a
  graphic, minus 10 for easy and plus 10 for hard. Math: 55, 90 or 105 by band, plus 5 for SPR. Each
  slot is 30 to 150 seconds and each module's total is 75% to 100% of its
  minutes. These guide authors and create no per-item timer.

## Tools

Reading and Writing: calculator `off`, `onEnter: keep`, no reference sheet. Math: calculator
`switchable`, `onEnter: clear` (the tool state is scoped to the module), reference sheet available.
Every slot inherits its module's policy and no slot overrides it. Alternatives of a route match in
minutes, slot count and tools. The calculator is never embedded from a third party; the practice
tool is original, offline and has no symbolic algebra.

## What `check` enforces

Diagnostics print as `<where>: <rule>: measured <value>, limit <limit>`, grouped by the order of
this table and then by location. A record that fails the schema reports only its schema
violations, because the later rules cannot walk it. Locations are `sat-1`, `sat-1/r2-upper`,
`sat-1/r2-upper/q07`, `sat-1/plan[1]`, `sat-1/path ul`, or for a schema failure
`sat-1 plan[1].upper`.

| Rule | Limit |
|---|---|
| `load` | The file is strict YAML: no repeated key, only `true` and `false` as booleans |
| `schema` | The record matches `sat-blueprint.schema.json`, which is closed at every depth, has no `threshold`, no key, and no scored tag |
| `form id` | `sat-1` to `sat-5`, equal to the file name; edition `"1"` |
| `spec pin` | The recorded object ids are the certified ones and equal the files in the working tree |
| `plan shape` | module, route, break, module, route, with sources `r1` and `m1` |
| `route alternative` | Two different defined stage-2 modules of the source's section with branches lower and upper; the rule is `min-correct` v1 |
| `module use` | The six modules are defined once, none is extra, and the plan uses each once |
| `module shape` | Each module's section, stage and branch |
| `break` | One break of 10 minutes, skippable |
| `module size`, `module minutes` | 27 or 22 slots; 32 or 35 minutes |
| `module tools` | The tool policy above, `review: module`, no `includes` |
| `alternative match` | The alternatives of a route agree in minutes, slot count and tools |
| `slot ids` | `<form>-<module>-qNN`, numbers 1 to N in order, each id once |
| `taxonomy` | The skill is one of the 30, its prefix is the slot's domain, and both belong to the module's section |
| `format` | Reading and Writing is `choice-4`; Math is `choice-4` or `spr` |
| `stimulus` | Kinds and graphics by skill as above; seven Math contexts per module |
| `pretest count`, `pretest position` | Two per module, never first or last |
| `scorable record`, `totals record`, `mix record` | Recorded values equal the recount |
| `path enumeration` | The listed paths equal the walk of the plan, in order `ll lu ul uu` |
| `routing mix`, `routing scored mix` | Stage-1 variety |
| `branch mix`, `branch gap` | Stage-2 lean and the 0.50 separation, lower below first below upper |
| `twin slot`, `twin difficulty` | Position-wise twins; upper never below lower |
| `order` | Group order and monotonic difficulty; no three consecutive Math slots of one domain |
| `module domain` | The domain counts of each module above |
| `path count` | Per path: 98 presented (54 + 44), 90 scored (50 + 40), 8 pretest, 134 minutes |
| `path domain` | Presented and scored domain counts above |
| `path skill` | All 30 skills, none more than 10 times |
| `path SPR` | 11 presented and 10 scored, and the per-module counts |
| `path equality` | The four paths have identical domain, skill and format counts, presented and scored |
| `SPR eligibility` | No SPR on the four ineligible skills |
| `calculator use` | `fit` only on M-PDA-04 as choice-4; a `graph` slot in each Math module; a `fit` slot on each path |
| `graphic count` | One or two graphics in a Reading and Writing module; each Math graphic type present |
| `subject area` | Literature rules and area counts |
| `timing` | Slot and module seconds |

Across the batch, when all five manifests are present: `form ids` (exactly `sat-1` to `sat-5`,
one file each, nothing else), `batch totals` (735, 405, 330, 60 and 20 paths), `form distinct` (no
two forms share the full slot signature or the pretest positions of their base modules),
`form parity` (the six mixes agree) and `routing coverage` (each skill is in a stage-1 module on at
least two forms). A missing form is a violation; there is no partial success.

The validator reads the record and recounts. It never imports the generator's tables, so a bug in
the generator cannot hide from it, and no rule is a hash comparison against the generator.

## Rejection fixtures

`blueprints/sat/fixtures/*.yaml` hold mutation records:

```yaml
base: sat-1                  # a generated form (evidence, checks and screen fixtures use it too)
target: blueprint            # blueprint (default), evidence, checks or screen
batch: [sat-1]               # optional: other forms checked together with the mutated base
edits:                       # JSON Pointer paths, zero-based list indexes
  - {op: replace, path: /plan/1/scorable, value: 24}
expect:                      # each rule at the exact location it must report
  - {rule: "scorable record", where: "sat-1/plan[1]"}
```

A fixture passes when the mutated record reports every named rule at every named location and no
rule that is not named. Each fixture breaks one property on purpose; where a mutation cannot avoid
tripping another rule, that rule is named too, and `tests/sat_fixture_gen.py` records it from the
validator once. A generic digest comparison never counts: the validator has none. The fixtures
cover missing alternatives and modules, scoring tags and twin pretest placement, unbalanced paths
by domain, skill, size and scored count, response mix, the SPR share and ineligible skills,
timing, tools and calculator mode, reversed and flat difficulty, stimulus and graphic types,
duplicate and misplaced ids, a threshold, the break, the taxonomy, a duplicate form, and the
evidence files. A repeated YAML key, a missing form file and a form that does not match its file
name need a file, so they are tested in `tests/test_sat_cli.py` instead.

## Evidence and screening (`reviews/sat/`)

These paths avoid the legacy `reviews/*/ledger.yaml` lookup of `apcy council`. Hashes are
`package.sha256_hex` over parsed records. Review evidence stays out of package hashes.

- `reviews/sat/<form>/blueprint.yaml` (schema `sat-review-blueprint`) is the freeze evidence: per
  round the revision, the hash of the blueprint, the reviewer's model and report, one row for each
  of 147 slots (`id`, `module`, `number`, `skill`, `kind`, `pretest`, `slot_hash`), the four path
  inventories (ordered item ids, counts and the pretest ids), findings, and counts of content and
  solves. `slot_hash` covers a slot and its module's policy but not its siblings. With no authored
  item, the content count is 0, the solve count is 0 and the screen status is `no-content`; a
  review of that kind attests the plan only and awards no content clearance.
- `reviews/sat/<form>/checks.yaml` (`sat-review-checks`) is the draft-stage record: for each authored
  item, pretests included, its hash, its slot hash, its author, provenance `original`, a task
  fingerprint, a sealed blind-solve reference, the elapsed seconds, the blind-rated band and five
  booleans for answer, rationale, independence, accessibility and clues.
- `reviews/sat/batch/screen.yaml` (`sat-review-screen`) holds the cross-form screening: per round
  the inventory of item hashes, the pair count and the adjudication rows. A row names a rule, the
  items and their hashes, a score in parts per million, a status (`open`, `disputed`, `fixed`,
  `withdrawn`), a decision (`pending`, `rewrite`, `rechecked`, `false-positive`) and the row it
  supersedes. Closing rows point at their predecessor. There is no blanket waiving, and nothing is
  mirrored into `registry/dupe-waivers.yaml`.

`apcy blueprint sat check --reviews DIR` checks whichever of these files exist under `DIR` against
the manifests, recomputing every row; it reports a stale slot hash, a missing or extra row, a wrong
path inventory, a stale blueprint hash, a status that does not fit its decision and so on.

**Screening values.** The two token streams, literal and masked (names, numbers and variable names
masked), are compared as sets of five-token shingles by Jaccard score. A pair at 0.50 or above is
reported and one at 0.70 or above blocks. Equal option multisets, identical math templates, matching
fingerprints and the clue checks below are flagged too. The detector itself belongs to the draft
stage; PR A holds the thresholds as constants and the ledger and its integrity rules.

## Conformance

`apcy blueprint sat conform ITEMS.yaml... [--root DIR] [--complete [--subject rw|math]]` joins
authored item records (schema `sat-authored`: id, module, number, domain, skill, difficulty, kind,
pretest, optional scored tag, stimulus, planned seconds, and the subject area or calculator use) to
the slot with the same id. It rejects an unknown, duplicate or misplaced id and any difference in
annotation, kind (`choice` against `choice-4`, `numeric` against `spr`), scoring (the pretest flag,
and a scored tag that contradicts it), timing (`est_seconds` must equal the slot's seconds) and
policy (an item may not carry tools that differ from its module's). Missing items are a notice,
or an error with `--complete`, which wants all 147, or 81 or 66 with `--subject`. It refuses to
run against a blueprint that fails `check`. The tests use only synthetic records; real binding of
compiled v2 packages, the `sat/1` profile and the thresholds to the blueprint is #370's.

## Rules for later stages

These are for #368 to #370 and the work that follows; the tooling above does not yet enforce them,
and they are recorded so the blueprint does not contradict them.

- **Originality (practice and spec).** Every passage, paired text, note set, table, graph, figure,
  data set, context, prompt, option and explanation is original, written for this project. No
  quotation or close paraphrase of any other text, no invented finding attributed to a real person
  or organization, and no remote assets. Invented names come from the form's namespace in
  `registry/scenarios.yaml`.
- **Stimulus length (R8).** 150 to 900 NFC code points after trimming and collapsing whitespace,
  excluding markup, labels the renderer adds, graphic data, alternative text, stem and options. The
  two texts of a pair are joined with one space, and so are the lines of a notes stimulus. It applies
  to RW-E-01. The paired modules' totals stay within 10% of the smaller. This is a practice
  assumption, tested at the draft stage, because the spec's 25 to 150 standardized words is a
  general range and says nothing about notes.
- **Answer independence.** An item is answerable from its own stimulus and stem; no item reveals,
  narrows or contradicts the key of another item it can meet in the same sitting. Keys are not
  planned in the blueprint. After drafting, key position must carry no information: in a Reading and
  Writing module each letter is the key 4 to 10 times in 27; in a Math module each letter 2 to 7
  times among its choice items; the longest run is three, with at most two runs of three, and no
  period of 2 to 4 repeats over eight or more consecutive choice items.
- **Pretests (R9).** Practice tallies count only scored slots. A pretest answer and its explanation
  are recorded and shown apart, never in a router or its denominator. The display is #373's.
- **Timing evidence.** Observed seconds, a 150% flag against the plan and the module sum within its
  minutes are draft-stage evidence, not blueprint rules.

## Choices left open by the rulings

The reconciliation settled the allocation, the tooling shape and the evidence layout. Where a
detail was still open, the smallest reasonable choice was made:

- A fixture's `expect` entries carry a location as well as a rule name (`{rule, where}`), because
  the ruling asks each fixture to fail on its rule and location.
- The manifest lists the four `paths` as a recorded value, like `totals`, so that a wrong path list
  is an error the validator finds by walking the plan. The check does not use the list to decide
  what a path is.
- Exact counts are enforced where the allocation fixes them (domain counts per module and per path,
  SPR counts, context counts); only coverage and the 10-use cap are enforced for skills, which vary
  by form.
- The 0.50 gap is a floor only. No upper limit on the gap is enforced.
- The Reading and Writing calculator is `off` with `onEnter: keep`, since the ruling gives no
  reset rule for a tool that is off.
- Evidence rows hash with `package.sha256_hex`; the date, reviewer model and report fields of a
  freeze round are required to be present and well formed, but the check does not open the report.
- The screening ledger carries thresholds and integrity rules in this change; running the detector
  is left to the draft stage.
- The key-balance bounds above are carried over from the base design as the draft-stage target; the
  rulings did not set numbers for them.
