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
| `module use` | The six modules are defined once, none is extra, the plan uses each once, and they are listed in the order `r1 r2-lower r2-upper m1 m2-lower m2-upper` |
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
| `path enumeration` | The listed paths and the plan's walk both equal the four written-out tuples, in order `ll lu ul uu` (see below) |
| `path coverage` | `r1` and `m1` are on four paths, each alternative on two; every item id is covered that often; 147 ids in the union and 392 visits |
| `routing mix`, `routing scored mix` | Stage-1 variety |
| `branch mix`, `branch gap` | Stage-2 lean and the 0.50 separation, lower below first below upper |
| `twin slot`, `twin difficulty` | Position-wise twins; upper never below lower |
| `order` | Group order and monotonic difficulty; no three consecutive Math slots of one domain |
| `module domain` | The domain counts of each module above |
| `path count` | Per path: 98 presented (54 + 44), 90 scored (50 + 40), 8 pretest, 134 minutes |
| `path domain` | Presented and scored domain counts above |
| `path skill` | All 30 skills, none more than 10 times |
| `path SPR` | 11 presented and 10 scored, and the per-module counts |
| `SPR pretest` | Exactly one SPR pretest slot in `m1` and none in either `m2` |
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

The path rules are the one place where generation, validation and evidence once shared a function
(`derive_paths`), so a wrong derivation agreed with itself. They are now compared to a table
written out in the constants (`PATH_TABLE`: `ll = r1 r2-lower m1 m2-lower`, `lu = r1 r2-lower m1
m2-upper`, `ul = r1 r2-upper m1 m2-lower`, `uu = r1 r2-upper m1 m2-upper`) and to the coverage
`MODULE_COVERAGE`, and `tests/test_sat_blueprint.py` holds the same tuples as literals. A module
whose declared section is not the one its id belongs to is a `module shape` violation; the checks
that read section-specific slot fields are skipped for it rather than crashing.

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
evidence files, the one SPR pretest, a repeated path tuple, a module id that disagrees with its
section, a swapped module list, an arbitrary or stale checks digest, an open finding that
disappears or a closed one that reopens, and the one-item, repeated-item and unrelated-predecessor
screening rows. A mutation that reaches a module of the second stage is on two paths, so a path
diagnostic is named at every path it reports (a test enforces it). A repeated YAML key, a missing
form file, an empty file and a form that does not match its file name need a file, and the batch
totals, parity and routing-coverage rules need several forms that each pass alone, so those are
tested in `tests/test_sat_cli.py` and `tests/test_sat_blueprint.py` instead.

## Freeze status

The five manifests are committed (`blueprints/sat/sat-1.yaml` to `sat-5.yaml`) at `blueprint_version`
1 and are frozen: they equal `apcy blueprint sat generate` byte for byte, and
`tests/test_sat_manifests.py` regenerates them in memory and compares. Their freeze evidence is
round 1 of `reviews/sat/sat-N/blueprint.yaml`, written by `apcy blueprint sat freeze`; no hash in it
is typed by hand. The generator run is recorded in `reviews/sat/blueprint-freeze-r1.md`. The round was
then reviewed independently, and it names that reviewer (`gpt-6.3-astra`), the review date and the
reviewer's own report (`reviews/sat/blueprint-freeze-r1-review.md`); it has no findings, because the
findings of that review concerned the freeze writer, not the plan. The review attests the plan only
and awards no content clearance: no authored item exists. A later revision gets a new round and
its own review.

At blueprint stage `reviews/sat/batch/screen.yaml` holds `rounds: []`, the valid empty state: no item
exists, so there is no inventory, no pair and no adjudication yet. The first round arrives with the
first drafted items (#368 onward). `reviews/sat/<form>/checks.yaml` does not exist yet; it is created
by the drafting issues. For that reason the registered gate runs `check` with `--reviews` but without
`--require-freeze` (which demands `checks.yaml`), and the test above asserts that the five freeze
files and the batch screen are present.

**Revising a frozen form.** A frozen form is never edited in place. A change to any slot raises
`blueprint_version` (set in `build_form`), regenerates the manifests and adds a new freeze round with `apcy blueprint sat
freeze`, which appends and never rewrites. Under the history rule below (R17), each earlier round is
the complete ordered reservation as it was: every reserved id once and the four paths in the order
`ll`, `lu`, `ul`, `uu`, each a distinct ordered list of ids. Those rounds are checked for shape and
never recomputed; only the newest round is held to the current manifest. `freeze` refuses to add a
round for a revision that is already frozen.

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

`apcy blueprint sat freeze --reviews DIR --date YYYY-MM-DD --reviewer-model TEXT --report PATH`
writes `DIR/sat-N/blueprint.yaml` for all five forms from the manifests: a new file with one round, or
one more round on an existing file. The date is an argument (no clock is read), the output is
deterministic and byte-stable, and nothing is written unless all five records pass the evidence
check. A batch is all five or none: every destination is checked first, each record is serialized,
reloaded and compared with the validated one, and the files are staged and then moved into place,
with a restore if a move fails. An existing file is validated before it is read, so an empty, null or
foreign one is an error and is never overwritten, and a finding that is still `open` or `disputed`
is carried unchanged into the new round (a closed one is not). Dates must be real days
(`2028-02-29` is accepted, `2026-02-29` is not), and the reviewer and report strings are checked in
full, not only by the schema pattern (no control or format character, and no U+2028 or U+2029, in a
one-line field).

The writer (`tools/apcy/sat_freeze.py`) opens the review directory once (a symbolic link in its
place is refused) and does every later step relative to that handle. Each form directory is opened
the same way, a link or non-directory is refused, and the review directory, the five form
directories and any existing destination files must have distinct `(st_dev, st_ino)` identities,
so aliased directories or hard-linked files cannot publish fewer distinct files than they report.
It takes one exclusive, non-blocking lock on `reviews/sat/.freeze.lock` for the whole operation. A second freeze does not wait: it fails at once
and writes nothing, so two runs can never interleave their replacements and leave four of five
files. Under the lock each destination is read once; that snapshot is both the basis of the plan and
the rollback copy. The files are staged beside their destination with exclusive creation and a random name, so a stale file
or symbolic link is never followed, and only files this run created are ever moved or deleted. A
failed replacement restores from the snapshots, and a cleanup failure is reported, not raised. The
lock file is never deleted and is ignored by git.

If a restrictive `umask` such as `0777` left `.freeze.lock` without owner read or write access,
restore your normal umask first. If the existing lock is a regular file you own, run
`chmod u+rw reviews/sat/.freeze.lock` (using the actual `--reviews` directory), then retry the
freeze. Keep the original file in place. An active freeze holds the lock on its inode, so deleting
or replacing the file could let another freeze lock a different inode and start alongside it.

`apcy blueprint sat check --reviews DIR` checks whichever of these files exist under `DIR` against
the manifests, recomputing every row; it reports a stale slot hash, a missing or extra row, a wrong
path inventory, a stale blueprint hash, a status that does not fit its decision and so on. An empty
`DIR` is not evidence, so the freeze gate adds `--require-freeze`: it needs `--reviews` and demands
`sat-1` to `sat-5` each with `blueprint.yaml` and `checks.yaml` (`checks.yaml` may hold no round
before drafting starts) and the batch `screen.yaml`, eleven files in all (rule `evidence files`).

**Rounds and revisions.** The newest round of `blueprint.yaml` or `checks.yaml` is bound to the
blueprint as it is now: its `revision` is the manifest's `blueprint_version` and its
`blueprint_hash` is the digest of the manifest; in `checks.yaml` every covered row carries the
current `slot_hash`. Earlier rounds are history. A slot hash includes the revision, so a later
revision changes every hash, and an earlier round is never recomputed against the new blueprint; it
is held to its own order (strictly ascending revisions, dates that never decrease), to real item
ids, and to the finding rules. An earlier round of either file cannot name the digest of the
current blueprint, which includes the revision (a genuinely historical digest is accepted, whatever
slot hashes it carries). An earlier freeze round keeps a valid inventory of this form's ids: one
row for each reserved slot, with the module and number of its id and no id of another form; and
the four path inventories `ll`, `lu`, `ul`, `uu` in that order, each a nonempty list of distinct
reserved ids of the modules of that path, with `presented`, `scored` and the pretests (those that
the round's own slot rows mark, in order) agreeing. The newest round compares its path ids with the
written path table before it recomputes anything, so a path that is missing or renamed is reported
whatever the derivation says.

**Findings.** A finding names an item id the blueprint reserves, a path id (`ll`, `lu`, `ul`, `uu`)
or the form id. A finding that is `open` or `disputed` in one round appears in the next, with any
status, until a round lists it as `fixed` or `withdrawn`; it cannot just disappear, and a closed id
is never opened again (a new problem takes a new id). The rules are `finding carry` and `finding
reference`. A finding's item and criterion are fixed from the round that first lists it until it
is closed, so a carried or closing entry about another item or criterion is reported under
`finding carry` too: it would otherwise close an id while the original concern disappears.

**Screening contract.** The extractor and detector belong to the draft stage (#368 onward); PR A
holds the contract they must meet, the thresholds and the ledger rules.

- *Scope.* Screen every unordered pair of authored ids: within a form and across forms, both
  alternatives of a route (they are mutually exclusive on any one path, but the same learner meets
  both on different paths and a bank reader meets them side by side), pretests and every subject.
  A study comparison runs separately as study content arrives. For 147 items that is 10,731 pairs
  and for 735 it is 269,745.
- *Streams.* Flatten the resolved visible prompt (stimuli, math, captions, units, graphic data) and
  the accessible text, normalise (NFKC, case-fold, whitespace, one minus sign, keeping operators,
  decimal points, relations and exponent structure), and compare a literal and a masked stream. The
  masked stream hides registered names, numeric literals and math variable names. Punctuation
  stays significant for conventions items. Choice text is sorted for the full view.
- *Similarity.* Take the largest exact 5-token shingle Jaccard over the stimulus, the stimulus plus
  stem, and the full view, on each stream. Report at 0.50 or above and block at 0.70 or above.
  Also flag equal option multisets, identical normalised math templates, three or four equal
  fingerprint fields on the same skill, and identical stem-only text.
- *Views.* A view is compared only where it corresponds and is nonempty: the same view of both
  items, for instance a stimulus against a stimulus, and never an empty one (an item without a
  stimulus has no stimulus view and is compared on the other two).
- *Short texts.* A text shorter than five tokens still yields one shingle (the whole text), so a
  short stem is compared rather than dropped.
- *Collapsed options.* Masking can collapse the four options of an item to one string. The full
  view then uses the raw normalised options, so the comparison of that view is literal and the
  collapse cannot hide or fake a match.
- *Study threshold.* The separate study comparison, run as study content arrives, has its own
  threshold: a study item (a drill or a guide question) fails against an SAT exam item at 0.50,
  whatever reporting or blocking level the exam-to-exam screen uses and with no waiver, as in the
  existing study guardrails (docs/dupes.md).
- *Directional answer leakage.* In both directions, compare the keyed option text and the rationale
  against the other visible items (captions, labels, options, alternatives): a sequence of six
  tokens with at least four content words, a distinctive shorter answer phrase of two or more
  content words repeated verbatim, and matching worked equations or value-with-unit results. A
  shared bare number is not evidence. These rows are directional: `key-leak` and `answer-phrase`
  list the source of the clue first and are not sorted.
- *Rationale sequence.* A rationale that repeats a six-token sequence of another item's stem,
  options or rationale is reviewed with the same rules, in both directions.
- *Accessible text.* Alternative text, table text and any text equivalent of a graphic are part of
  every comparison above and are read for clues of their own: a description that states the
  answer, a caption that names the key, a data label that gives the result.
- *Internal clues.* Each item is read once without its key and once with the key and all
  distractors, for length, grammar, punctuation, units, font, option overlap, a misleading scale
  and rounding. A finding of this kind names one item (`internal-clue`).
- *Independence.* An item is answerable from its own stimulus and stem. No item reveals, narrows or
  contradicts the key of any other item it can meet in a sitting, and the two alternatives of a
  route are screened against each other and against the stage-1 module on every path through them,
  not only against the items visited together. Same-skill task lists are read side by side for
  paraphrase and reasoning clues.
- *Review.* Independently screen every item, including those below the similarity threshold.
  A human reviewer or a separate non-author model editor may perform the screen. Record who did
  each pass and which item hashes they saw. Read the student version first, then the key,
  rationale and distractors. Keep this review separate from the blind solves. See the
  [screening amendment](../decisions/0009-sat-screening.md) for the evidence requirements.
- *Ledger rows.* One row for each detector hit or manual concern. Each rule fixes the ids it names:
  `prompt-similarity`, `stimulus-similarity`, `option-multiset`, `math-template`,
  `fingerprint-match` and `stem-identical` name exactly two distinct ids in sorted order (their
  hashes aligned); `key-leak` and `answer-phrase` name two distinct ids, the source first;
  `internal-clue` names one; `manual` names one or two distinct ids (two in sorted order, like the
  symmetric rules). `score_ppm` is `floor(1,000,000 x score)` from the exact ratio, null for a
  finding with no score.
- *Adjudication.* A documented false positive (a generic stem, a masked table skeleton) needs an
  independent adjudication and fresh evidence; there is no blanket waiver. A closing row
  (`fixed` with `rechecked`, `withdrawn` with `false-positive`) is about the same rule and the same
  items as the row it supersedes, supersedes an open or disputed row, and is the only successor of
  it; it cites the new hashes and the recheck evidence or independent reasoning. A changed source
  voids its solve and every decision about its pairs: rescan, rerun the affected routes and
  proofs, and review blind at the new digest.

## Conformance

`apcy blueprint sat conform ITEMS.yaml... [--root DIR] [--complete [--subject rw|math]]` joins
authored item records (schema `sat-authored`: id, module, number, domain, skill, difficulty, kind,
pretest, optional scored tag, stimulus, planned seconds, and the subject area or calculator use) to
the slot with the same id. It rejects an unknown, duplicate or misplaced id and any difference in
annotation, kind (`choice` against `choice-4`, `numeric` against `spr`), scoring (the pretest flag,
and a scored tag that contradicts it), timing (`est_seconds` must equal the slot's seconds) and
policy (an item may not carry tools that differ from its module's). Missing items are a notice,
or an error with `--complete`, which wants all 147, or 81 or 66 with `--subject`. It refuses to
run against a blueprint that fails `check`, and an empty or null authored file is a schema error,
not a record with no items. An id is authored once per invocation: giving the same complete record
twice, or two files that overlap, is a `conform id` violation. `--complete` is judged for each
file, so one form drafted in two files is checked with the subject of each.

`apcy blueprint sat conform --package DIR` checks one complete compiled v2 form. It loads the
manifest and separate question, route-key and answer assets, validates their registrations and
hashes, and compares them with the current freeze, the `sat/1` profile and all 147 authored
`sat-item` records. Plan entries, item identities and order, domain, skill, response format, module
minutes and tools, question content, keys and rationales must agree. The router reads only the scored
keys for its source module and uses that source's `min-correct` rule and threshold from the profile.
Pretest questions can appear on a path. Their keys and rationales stay in the authored records,
outside the compiled scoring and route assets. Scaffolds fail the check.

Each of `ll`, `lu`, `ul` and `uu` must contain exactly its own ordered 98 questions, of which 90
are scored and 8 are pretests, and take 134 timed minutes. The check uses the answers for the four
modules on that path and reports the two unused modules separately. For the pilot, once all its
authored records are ready under #369, run from the repository root:

```sh
work=$(mktemp -d)
uv run apcy blueprint sat items plan sat-1 --complete -o "$work/source"
uv run apcy compile-plan "$work/source" -o "$work/package"
uv run apcy blueprint sat conform --package "$work/package"
```

The package conformance tests use a synthetic complete form. The command reports technical
conformance. Independent solves, review and pilot acceptance have their own evidence.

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
- `--require-freeze` needs `--reviews`; without `--reviews` it is a usage error (exit 2), because a
  gate on files that are never looked for would pass by default.
- An earlier evidence round is not recomputed against a later blueprint: its slot hashes cannot be
  reproduced once the revision (part of the hash) has moved, and a changed slot is exactly what a
  new round exists to re-review.
- `conform` takes the ids of all files of one invocation together, but `--complete` still asks of
  each file that it holds every item (of its subject). One form drafted in separate Reading and
  Writing and Math files is therefore checked with `--subject` for each, in separate runs.
- The key-balance bounds above are carried over from the base design as the draft-stage target; the
  rulings did not set numbers for them.
