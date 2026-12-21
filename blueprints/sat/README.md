# SAT practice-form blueprints

Planning records for the five SAT practice forms (`sat-1` to `sat-5`). A blueprint fixes, before any
question is drafted, which skills, formats, difficulty bands, pretest positions and tool settings
each slot of a form has. It holds no passage, question, option or key.

**Status: frozen at revision 1.** The five manifests (`sat-1.yaml` to `sat-5.yaml`) are committed
and are exactly the output of `apcy blueprint sat generate`; a test regenerates them in memory and
compares bytes, so they cannot drift. Their freeze evidence is in
[`reviews/sat/<form>/blueprint.yaml`](../../reviews/sat/) (round 1, with a hash for each of the 147
slots and the four path inventories). The freeze fixes the plan only: it holds no passage, question,
option or key, and the round records no independent review (see the rules document). A later change
to a slot is a new revision, not an edit in place; see "Revising a frozen form" below. The tables
below are computed from the generator and agree with the committed files.

Everything here is a practice design. The certified spec ([`specs/sat/`](../../specs/sat/)) fixes the
format: modules, question counts, minutes, the break, the skills and their approximate shares. It
leaves the exact allocation, slot order, difficulty bands and pretest positions open, and the
[rules document](../../docs/drafting/sat-blueprint-rules.md) says which values come from the spec
and which are local assumptions. Nothing here claims an official layout, score, conversion,
routing threshold or difficulty calibration.

## Files

| Path | What it is |
|---|---|
| `sat-N.yaml` | One form: six modules, five plan entries, four paths, 147 slots. Frozen at `blueprint_version` 1. |
| `fixtures/*.yaml` | Rejection fixtures: a mutation of a generated form and the rules it must break. |
| `../../schemas/sat-blueprint.schema.json` | The shape of a manifest, closed at every depth. |
| `../../tools/apcy/sat_blueprint_constants.py` | Every rule value, marked FACT, PRACTICE or DERIVED. |
| `../../tools/apcy/sat_blueprint.py` | The generator and the validator. |
| `../../docs/drafting/sat-blueprint-rules.md` | The written rules. |
| `../../reviews/sat/` | Freeze evidence (`sat-N/blueprint.yaml`), the cross-form screening ledger (`batch/screen.yaml`, no rounds yet) and the draft-stage checks (`sat-N/checks.yaml`, added by #368 to #370). |

## Commands

```
uv run apcy blueprint sat generate DIR          # write sat-1.yaml .. sat-5.yaml into DIR
uv run apcy blueprint sat check [--root DIR] [--reviews DIR]   # validate the manifests and the evidence found
uv run apcy blueprint sat freeze --reviews DIR --date D --reviewer-model M --report P
                                                # write or extend sat-N/blueprint.yaml for all five forms
uv run apcy blueprint sat conform ITEMS.yaml... [--root DIR] [--complete [--subject rw|math]]
uv run apcy blueprint sat conform --package DIR [--root DIR] [--reviews DIR] [--items-root DIR]
```

`check` never writes. It exits 0 when every rule holds, 1 on violations and 2 on bad usage, and it
prints `<where>: <rule>: measured <value>, limit <limit>` in a fixed order. `conform` joins authored
item records to the reservations. `conform --package` checks a complete compiled form against the
freeze, the original records and the `sat/1` profile. The drafting rules show the pilot commands.

The standard check is `uv run apcy blueprint sat check --root blueprints/sat --reviews reviews/sat`,
registered in `registry/gates.txt` (so `make check` runs it) and asserted by
`tests/test_sat_manifests.py`.

## Revising a frozen form

A frozen manifest is never edited in place. To change a slot, change the generator, raise
`blueprint_version` (set in `build_form`), regenerate the five manifests with `uv run apcy blueprint sat generate
blueprints/sat`, then run `uv run apcy blueprint sat freeze --reviews reviews/sat --date ... --reviewer-model ...
--report ...`. `freeze` appends a new round for the new revision and keeps every earlier round as
history; it refuses a revision that is already frozen. Each earlier round is the complete ordered
reservation of its time: one row for every reserved id and the four ordered path inventories, so
a historical path names the ids it reserved even after the allocation has moved on. Slot hashes
include the revision and are never recomputed for an earlier round. An independent reviewer's
real name, date and report replace the placeholders of the round they reviewed; a new revision gets
its own review.

## The shape of a form

A form has six authored modules: `r1`, `r2-lower` and `r2-upper` for Reading and Writing, and `m1`,
`m2-lower` and `m2-upper` for Math. The plan is five entries: the first module, its route, a
skippable ten-minute break, the Math first module and its route. A route chooses the lower or the
upper second module. It records the rule kind `min-correct` with version 1 and how many scored
slots the source module has; it never records a threshold. The threshold belongs to the routing
work (#371) and is added through the profile when a package is compiled.

A student visits four modules, so a form has four paths. Their ids are the two branches taken:
`ll`, `lu`, `ul`, `uu`. The twin modules of a route match slot by slot in skill, domain, format,
stimulus kind, graphic, tool aid and pretest flag. They differ in difficulty band and planned
seconds, and the upper band is never below the lower one.

Item ids are `<form>-<module>-qNN`; the number restarts in each module and the id never does, so a
batch reserves 735 distinct ids: 405 Reading and Writing, 330 Math, 60 pretest.

Practice tallies count only the scored slots. A pretest slot's answer and explanation are kept and
shown apart; they never enter a route or its denominator.

## Allocation in brief

The allocation is deterministic, with no seed and no randomness. Reading and Writing keeps each
skill in one contiguous group, in a fixed order, and difficulty never falls inside a group. Math
interleaves its four domains by rank and never falls in difficulty across the module. The band of a
slot comes from its rank among the module's slots and the module's easy/medium/hard mix. Pretest
slots come two to a module, and a stage-1 module and its stage-2 modules take complementary domain
pairs, so each path has exactly one pretest slot in every domain of each section. Math has one SPR
pretest slot, in `m1`. The rules document gives the details, and the generator in
`tools/apcy/sat_blueprint.py` is the reference.

<!-- tables:start -->

### Modules

| Module | Section | Slots | Pretest | Scored | Minutes | Easy/medium/hard | Mean index | Planned seconds, all forms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `r1` | rw | 27 | 2 | 25 | 32 | 9/10/8 | 1.963 | 1,680 to 1,715 of 1,920 |
| `r2-lower` | rw | 27 | 2 | 25 | 32 | 14/10/3 | 1.593 | 1,570 to 1,635 of 1,920 |
| `r2-upper` | rw | 27 | 2 | 25 | 32 | 3/10/14 | 2.407 | 1,790 to 1,855 of 1,920 |
| `m1` | math | 22 | 2 | 20 | 35 | 7/8/7 | 2.000 | 1,870 to 1,870 of 2,100 |
| `m2-lower` | math | 22 | 2 | 20 | 35 | 10/9/3 | 1.682 | 1,700 to 1,700 of 2,100 |
| `m2-upper` | math | 22 | 2 | 20 | 35 | 3/9/10 | 2.318 | 2,050 to 2,050 of 2,100 |

### The four paths (identical on all five forms)

| Path | Modules | Presented | Pretest | Scored | Minutes | Math SPR (presented/scored) |
| --- | --- | --- | --- | --- | --- | --- |
| ll | `r1` + `r2-lower` + `m1` + `m2-lower` | 98 | 8 | 90 | 134 | 11/10 |
| lu | `r1` + `r2-lower` + `m1` + `m2-upper` | 98 | 8 | 90 | 134 | 11/10 |
| ul | `r1` + `r2-upper` + `m1` + `m2-lower` | 98 | 8 | 90 | 134 | 11/10 |
| uu | `r1` + `r2-upper` + `m1` + `m2-upper` | 98 | 8 | 90 | 134 | 11/10 |

### Domains on every path

| Domain | Published share | Presented | Pretest | Scored |
| --- | --- | --- | --- | --- |
| RW-I | 26% | 14 | 1 | 13 |
| RW-C | 28% | 15 | 1 | 14 |
| RW-E | 20% | 11 | 1 | 10 |
| RW-S | 26% | 14 | 1 | 13 |
| M-A | 35% | 15 | 1 | 14 |
| M-AM | 35% | 15 | 1 | 14 |
| M-PDA | 15% | 7 | 1 | 6 |
| M-GT | 15% | 7 | 1 | 6 |

### Placement by form

| Form | Module | Pretest slots | SPR slots | Graphic slots |
| --- | --- | --- | --- | --- |
| sat-1 | `r1` | 04, 18 | none | 12 table, 13 bar-graph |
| sat-1 | `r2-*` | 10, 24 | none | 11 line-graph, 12 table |
| sat-1 | `m1` | 18, 20 | 05, 06, 09, 12, 17, 18 | 02 coordinate-graph, 04 figure, 05 coordinate-graph, 14 data-display, 19 figure, 20 data-display |
| sat-1 | `m2-*` | 13, 14 | 04, 06, 07, 11, 18 | 01 coordinate-graph, 03 figure, 04 data-display, 06 coordinate-graph, 14 figure |
| sat-2 | `r1` | 13, 23 | none | 11 bar-graph, 12 line-graph |
| sat-2 | `r2-*` | 06, 19 | none | 11 table, 12 bar-graph |
| sat-2 | `m1` | 04, 06 | 05, 06, 09, 12, 17, 18 | 01 coordinate-graph, 03 data-display, 04 figure, 09 data-display, 11 coordinate-graph, 19 figure |
| sat-2 | `m2-*` | 11, 21 | 06, 07, 14, 15, 18 | 02 coordinate-graph, 03 figure, 04 data-display, 10 coordinate-graph, 14 figure |
| sat-3 | `r1` | 08, 25 | none | 12 line-graph, 13 table |
| sat-3 | `r2-*` | 14, 21 | none | 11 bar-graph, 12 line-graph |
| sat-3 | `m1` | 04, 18 | 05, 06, 11, 14, 17, 18 | 03 data-display, 04 figure, 08 coordinate-graph, 13 coordinate-graph, 19 figure, 20 data-display |
| sat-3 | `m2-*` | 04, 13 | 06, 07, 17, 18, 19 | 03 figure, 07 coordinate-graph, 14 figure, 15 coordinate-graph, 19 data-display |
| sat-4 | `r1` | 10, 17 | none | 12 table, 13 bar-graph |
| sat-4 | `r2-*` | 04, 25 | none | 12 line-graph, 13 table |
| sat-4 | `m1` | 06, 20 | 06, 07, 09, 11, 16, 17 | 04 figure, 06 coordinate-graph, 09 data-display, 10 coordinate-graph, 14 data-display, 19 figure |
| sat-4 | `m2-*` | 17, 20 | 07, 08, 14, 15, 18 | 03 figure, 05 coordinate-graph, 11 coordinate-graph, 14 figure, 19 data-display |
| sat-5 | `r1` | 05, 12 | none | 13 bar-graph |
| sat-5 | `r2-*` | 18, 22 | none | 11 table, 12 bar-graph |
| sat-5 | `m1` | 02, 18 | 06, 07, 09, 12, 17, 18 | 02 coordinate-graph, 04 figure, 07 coordinate-graph, 14 data-display, 19 figure |
| sat-5 | `m2-*` | 04, 14 | 07, 08, 15, 18, 19 | 01 coordinate-graph, 03 figure, 04 data-display, 08 coordinate-graph, 14 figure, 19 data-display |

### Reference digests of the slots

| Form | SHA-256 of the slot lists |
| --- | --- |
| sat-1 | `a7bee92e62ef4440debf13dcaa5dc01699089274fba797e7bda3669557a0bd67` |
| sat-2 | `071e3238501af8c974b368a81930d783dbcdd439a6b96a5af9f82333e9a61291` |
| sat-3 | `7f70370463c62143ec9d70a768868f54593df8676e0d40cfdb1b64c93185ce9e` |
| sat-4 | `0a57ab9418f1d6065cc3bbd38b594a707a466a35fc4c4f0d3be47cc2fa8065fe` |
| sat-5 | `f6670c02093381fca89756121b80940efec579eed7118f51d92ec2352a7991fd` |

<!-- tables:end -->

## Changing a slot

Slot changes follow the process in [docs/drafting/README.md](../../docs/drafting/README.md), with
#367 in place of #24: stop drafting the affected slot, open an issue with the evidence, record the
decision in the tracker, change the generator or constants, regenerate, bump `blueprint_version`,
refreeze the evidence in `reviews/sat/<form>/blueprint.yaml`, and put the old and new hashes in the
pull request. Items already drafted against a changed slot lose their review.
