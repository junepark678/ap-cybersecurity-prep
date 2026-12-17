# Drafter brief template

The orchestrator copies the template below into each drafting issue (clusters A3.1 to A3.11, and the FRQ drafting work) and fills every `{{…}}` placeholder. A brief with a placeholder left unfilled is not ready to hand out. Everything outside the fenced template explains how to fill it and is not copied.

## Filling the placeholders

| Placeholder | Fill with |
|---|---|
| `{{CLUSTER}}` | The cluster id (`A3.1` to `A3.11`, or the FRQ drafting issue) and its issue number. |
| `{{CONSTRAINTS_IN_FORCE}}` | The numbers of the user constraints that apply, as the issue lists them (for drafting: 3, 4, 6, 7). |
| `{{CONSTRAINTS_VERBATIM}}` | The whole of [`docs/clean-room/constraints.txt`](../clean-room/constraints.txt), byte for byte, inside a `text` fence. |
| `{{SLOT_ROWS}}` | One row per slot the cluster owns, copied from `blueprints/exam-N.yaml`: exam, number, unit, topic, LO, EK ids, skill, `ai_support`, `stimulus_type`, `set_id`, difficulty, `option_order`, `planned_key`, the fingerprint fields and `calibration_anchor`. For a set, also list the set's other slots and their owners. |
| `{{REGISTRY_ENTRIES}}` | The `registry/scenarios.yaml` namespace entries the drafter may use for each exam: organizations, sectors, settings, people, usernames, hostnames, domains, address blocks and file names. If the cluster needs new names, either add them to the registry first or tell the drafter to propose them in the hand-in. |
| `{{INDEX_SECTIONS}}` | For each slot LO, the unit file and the LO id to read in `specs/framework/`, plus the matching lines of `specs/scope-boundaries.md`. Name only files whose current commit is certified in [`docs/clean-room/wall-log.md`](../clean-room/wall-log.md). |
| `{{AVOID_ENTRIES}}` | The ids and fingerprint fields of the `avoid.mcq` entries in `specs/calibration.yaml` that share an LO, concept or task shape with a slot, and `avoid.frq` for FRQ work. Copy the fields and nothing else. |
| `{{CHECK_COMMANDS}}` | The commands in "Check commands" below, with `<exam>` filled in. Leave out a gate that is not yet on main and add a note that the drafter checks its rules by hand. |
| `{{BRANCH}}` | The branch to push, `cand/<issue number>-<letter>`. |

## Template

````markdown
# Drafting brief: {{CLUSTER}}

## Room

**ROOM-CLEAN.** You are a clean-room agent. Work only from files inside this repository and from your own general knowledge. Do not open, search for, or fetch: the course and exam description PDF or any text extracted from it; any scratchpad discovery file; any folder of reference screenshots; any third-party exam-app clone repository or its code; the real exam app, its screenshots, its help pages or its published guides. Do not ask another agent to summarize those for you. If the repository's clean specs are not enough to do the work, stop and report the gap; do not fill it from outside sources. Use only artwork, icons and prose you create. Put no College Board, Bluebook or AP marks in app UI.

Also do not read `audits/`. Those files are comparison results, and you must not see them while you draft.

## Constraints

- **Constraints in force:** {{CONSTRAINTS_IN_FORCE}}

<details><summary>Constraints (verbatim)</summary>

{{CONSTRAINTS_VERBATIM}}

</details>

## What to draft

Draft one record for each slot below and no other. Every field the slot fixes must come out equal in your record. The key must sit at `planned_key`.

{{SLOT_ROWS}}

## Read first

1. `docs/drafting/content-rules.md`: every rule there applies to every record you write.
2. `docs/contracts.md`: the item, stimulus and FRQ record fields.
3. `docs/drafting/blueprint-rules.md`: the rule values your slots were planned against.
4. The framework index sections for your slots:

{{INDEX_SECTIONS}}

5. `specs/framework/skills.yaml`, for the meaning of each skill letter you use.
6. `specs/calibration.yaml`, for the line grammars under `formats`, the stem frames and the vocabularies. These are calibration targets, not material to copy.

## Avoid list

No record you write may match these fingerprints (content rule 1.1):

{{AVOID_ENTRIES}}

## Scenario names

Use only these registered names and address blocks (content rules 5.3 and 5.4):

{{REGISTRY_ENTRIES}}

## Schemas

Write records that validate against `schemas/item.schema.json`, `schemas/stimulus.schema.json` and, for FRQ work, `schemas/frq.schema.json`. Blocks follow `schemas/blocks.schema.json`. Put each item in `exams/<exam>/items/qNN.yaml` and each shared stimulus in `exams/<exam>/stimuli/<set_id>.yaml`.

## Calibration and comparison

The calibration profile rests on a thin base: one small published sample (22 multiple-choice questions and one free-response question) and no released exam forms. Treat its counts, grammars and frames as estimates. Draft from the framework index and our own judgment. Do not draft toward any sample question. Do not look for the published samples, and do not ask anyone to compare your work with them. That comparison happens only after the exams are built, in the dirty-room audit C0.4. Its read-only findings come back as new issues (ruling R1).

Your work goes to council reviewers in the clean room. They judge alignment only against the clean framework index (ruling R7). When a record you wrote is later changed, the council re-reviews the changed records and the whole-exam criteria. It does not restart the review from the beginning (ruling R16). Keep each change confined to the records it needs.

PR approval, council scoring and the comparison audits are three separate checks. A merged PR does not mean the council approved, a council score is not an audit result, and the reverse holds for each.

## Check commands

Run these from the repository root and fix every failure in your records before you hand in:

{{CHECK_COMMANDS}}

Then read `build/leaks.md` (written by `uv run apcy dupes`). Clear or justify every leak candidate that involves your items (content rule 1.4).

## Stop and report

Stop drafting the affected record and report it in the hand-in, without choosing a fix yourself, when any of these happens:

1. A slot cannot be drafted inside the framework index: its key would need a `not_taught` item, an excluded depth or a named-only EK beyond recognition.
2. A naturally ordered slot cannot reach `planned_key` with sound distractor values, or another slot field conflicts with the content rules. Ask for a slot change. Do not reorder the options or change slot fields.
3. You need a scenario name, host or address block that is not registered for the exam.
4. A gate fails for a reason outside the records you own, for example another cluster's record or a gate bug.
5. Any step would need a forbidden input from the Room section, or the certified specs are not enough to decide a question of fact.

Do not fill a gap from outside sources or from memory of published exam material.

## Hand-in

Commit with the issue number in the subject, push to `{{BRANCH}}`, and report:

- the commit SHA;
- one row per record: id, LO, skill, key, `verification.kind` and hook, and `judgment` with the runner-up letter;
- the output of each check command;
- the leak candidates you cleared or justified;
- every stop-and-report item, with the slot and the reason.
````

## Check commands

The full list for one exam directory. On a partial exam, `blueprint conform` and `keys check` run without `--complete`.

```sh
make setup && make check && git status --porcelain
uv run apcy validate exams/<exam>
uv run apcy verify exams/<exam>
uv run apcy blueprint conform exams/<exam>
uv run apcy keys check exams/<exam>
uv run apcy dupes
uv run apcy registry check
uv run apcy lint safety
uv run apcy lint style
uv run apcy frq check exams/<exam>/frq.yaml   # FRQ work only
```

`git status --porcelain` must print nothing. The gate table in [`content-rules.md`](content-rules.md#how-a-rule-is-checked) says which issue introduces each command.
