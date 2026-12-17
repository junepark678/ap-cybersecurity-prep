# Drafter brief template

The orchestrator copies the template below into each drafting issue (clusters A3.1 to A3.11 and the FRQ drafting work) and fills every `{{...}}` placeholder. A brief with a placeholder left unfilled is not ready to hand out: `grep -c '{{' <brief file>` must print 0. Everything outside the fenced template explains how to fill it and is not copied.

Read with these documents:

- [`content-rules.md`](content-rules.md): the numbered rules the drafter follows and the gates that check them.
- [`review-brief.md`](review-brief.md): the rubric the council scores the work against.
- [`blueprint-rules.md`](blueprint-rules.md): the rule values the slots were planned against.
- [`verify-hooks.md`](verify-hooks.md): how a computable key is proved.
- [`../clean-room/protocol.md`](../clean-room/protocol.md) and [`../clean-room/constraints.txt`](../clean-room/constraints.txt): the room clauses and the canonical constraints.

## Filling the placeholders

| No. | Placeholder | Fill with |
|---|---|---|
| 1 | `{{CLUSTER}}` | The cluster id (`A3.1` to `A3.11`, or the FRQ drafting issue) and its issue number. |
| 2 | `{{BASE_REVISION}}` | The commit of `main` that holds the blueprint, the certified specs and the registry the brief names. The drafter works from it. |
| 3 | `{{OWNED_PATHS}}` | The exam ids, slot numbers, set ids or FRQ parts the drafter owns, and the paths they may write. Nothing outside this list may change. |
| 4 | `{{CONSTRAINTS_IN_FORCE}}` | The numbers of the user constraints that apply, as the issue lists them (for drafting: 3, 4, 6, 7). |
| 5 | `{{CONSTRAINTS_VERBATIM}}` | The whole of [`constraints.txt`](../clean-room/constraints.txt), byte for byte, inside a `text` fence. |
| 6 | `{{SLOT_ROWS}}` | One row per slot from `blueprints/exam-N.yaml` at the base revision, complete: exam, number, unit, topic, LO, EK ids, skill, `ai_support`, `stimulus_type`, `set_id`, difficulty, `option_order`, `planned_key`, the four fingerprint fields and `calibration_anchor`. For a set, also list the set's other slots and their owners. For Section II: device, sources in order with kinds, parts with `source_refs`, verbs, skills, `points_split` and the Write criterion. |
| 7 | `{{REGISTRY_ENTRIES}}` | The `registry/scenarios.yaml` entries the drafter may use for each exam, by category: organizations, sectors, settings, people, usernames, hostnames, domains, address blocks and file names. If the cluster needs a name that is not there, add it to the registry first, or tell the drafter to propose it in the hand-in. |
| 8 | `{{INDEX_SECTIONS}}` | For each slot LO: the unit file and the topic, LO and EK ids to read in `specs/framework/`, the skill letters, and the matching headings of `specs/scope-boundaries.md`. Name only files whose current commit is certified in [`wall-log.md`](../clean-room/wall-log.md). |
| 9 | `{{AVOID_ENTRIES}}` | The ids and fields of the `avoid.mcq` entries in `specs/calibration.yaml` that share an LO, a concept or a task shape with a slot, and the `avoid.frq` entry for FRQ work. Copy the fields and nothing else. |
| 10 | `{{CHECK_COMMANDS}}` | The sequences from [Check commands](#check-commands) that fit the work now, with `<exam>` filled in. Leave out a command whose issue has not reached main, and add the line "no gate yet: check content rule N by hand". |
| 11 | `{{BRANCH}}` | The branch to push: `cand/<issue number>-<letter>`. |

## Template

````markdown
# Drafting brief: {{CLUSTER}}

Base revision: `{{BASE_REVISION}}`. You own only: {{OWNED_PATHS}}

## Room

**ROOM-CLEAN.** You are a clean-room agent. Work only from files inside this repository and from your own general knowledge. Do not open, search for, or fetch: the course and exam description PDF or any text extracted from it; any scratchpad discovery file; any folder of reference screenshots; any third-party exam-app clone repository or its code; the real exam app, its screenshots, its help pages or its published guides. Do not ask another agent to summarize those for you. If the repository's clean specs are not enough to do the work, stop and report the gap; do not fill it from outside sources. Use only artwork, icons and prose you create. Put no College Board, Bluebook or AP marks in app UI.

1. Do not open `audits/`. Those files are audit and certification results, and you must not see them while you draft. Read `docs/clean-room/wall-log.md` only for its table of certified commits, and follow none of its links.
2. Read a spec file only at a commit that the wall log records as certified. If a file's certification has been reopened, stop and report; do not read it.

## Constraints

- **Constraints in force:** {{CONSTRAINTS_IN_FORCE}}

<details><summary>Constraints (verbatim)</summary>

{{CONSTRAINTS_VERBATIM}}

</details>

## What to draft

1. Draft one record for each slot or part below and no other.
2. Every field the slot fixes comes out equal in your record. The key sits at `planned_key`.
3. Change nothing else: not the blueprint, the registry, `registry/dupe-waivers.yaml`, the gates, the schemas or another cluster's records. If one of them needs a change, stop and report.

{{SLOT_ROWS}}

## Read first

1. `docs/drafting/content-rules.md`: every rule applies to every record you write.
2. `docs/contracts.md`: the item, stimulus and FRQ record fields.
3. `docs/drafting/blueprint-rules.md`: the values your slots were planned against.
4. `docs/drafting/verify-hooks.md`: how to name a hook for a computable key.
5. Read the evidence and decision reservations in `blueprints/README.md`
   and the same form's entry in `blueprints/frq-matrix.yaml`. Keep decisions
   reserved for other slots or criteria out of your answer basis and options.
   Check each set member with its neighbors covered. For risk judgments in
   2.2.C, 3.1.C, 4.1.D and 5.1.C, require supporting evidence or reasoning
   for the rating. A bare choice of tier is insufficient. Vary the task
   across slots by asking for a missing field, a justification or a ranking.
   Read the batch checks in `docs/drafting/README.md` for your form.
6. The framework index sections for your slots:

{{INDEX_SECTIONS}}

7. `specs/framework/skills.yaml`, for the action each skill letter names, and `specs/scope-boundaries.md`, for depth and classification.
8. `specs/calibration.yaml`, for the line grammars under `formats`, the stem frames and the vocabularies, and `specs/exam-format.md`. These are targets to hit, not material to copy.

## Avoid list

No record you write may match these fingerprints (content rules 1.1 and 1.2):

{{AVOID_ENTRIES}}

## Scenario names

Use only these registered names and address blocks (content rules 5.4 and 5.5):

{{REGISTRY_ENTRIES}}

## Records

Write records that validate against `schemas/item.schema.json`, `schemas/stimulus.schema.json` and, for FRQ work, `schemas/frq.schema.json`. Blocks follow `schemas/blocks.schema.json`. Put each item in `exams/<exam>/items/qNN.yaml`, each shared stimulus in `exams/<exam>/stimuli/<set_id>.yaml`, the FRQ in `exams/<exam>/frq.yaml` and each figure in `exams/<exam>/figures/`. Production comments go in `review_note` or the hand-in, never in student-facing text.

## Calibration, review and comparison

1. The calibration profile rests on a thin base: a small published sample and no released exam forms. Treat its counts, grammars and frames as estimates. Draft from the framework index and your own judgment, not toward any sample question.
2. Do not compare your work with reference material, look for the published samples, or ask anyone to compare for you (ruling R1). The only comparison is the dirty-room audit C0.4, which runs after the exams are built and is read-only. Its findings come back as new issues.
3. Council reviewers are clean-room sessions. They judge alignment only against the clean framework index (ruling R7).
4. When a record you wrote changes later, the council re-reviews the changed records and the whole-exam criteria. It does not restart from the beginning (ruling R16). Keep each change to the records it needs.
5. PR approval, council scoring and the comparison audits are three separate checks. A merged PR is not a council approval, a council score is not an audit result, and the reverse holds for each.

## Order of work

1. Run the first command sequence below. A failure there is outside your records: stop and report.
2. For each slot, write down first the decision the student must make, the EK fact it depends on and the action in the skill letter.
3. Write the shared stimulus (for a set) and the stem, with registered names only.
4. Write the options in natural order, choosing distractor values so that the key lands at `planned_key`. Give every distractor a misconception.
5. Solve the item from the printed facts alone. Then write `option_evidence`, `runner_up`, `verification` and the student explanation.
6. For a computable key, recompute it yourself from the printed text, then name the hook.
7. Read each set as a whole, then each question with its neighbours covered.
8. Run the check commands, fix your records, and run them again.
9. Inspect the rendered pages when the build produces them.

## Check commands

Run these from the repository root and fix every failure in your records before you hand in.

{{CHECK_COMMANDS}}

Then read `build/dupes.md` and `build/leaks.md`, written by `apcy dupes`. Clear or justify every leak candidate that involves your items (content rule 1.8). Account for every warning, including open slots.

## Stop and report

Stop work on the affected record and report it in the hand-in, without choosing a fix yourself, when any of these happens:

1. An input is missing, uncertified or contradictory.
2. A slot cannot be drafted inside the framework index: its key would need a `not_taught` item, excluded depth, or a named-only EK beyond recognition.
3. The key cannot be unique at the planned position, or a naturally ordered slot cannot reach `planned_key` with sound distractor values. Ask for a slot change. Do not reorder the options or change a slot field.
4. Your record collides with the avoid list, or `apcy dupes` fails against a record you do not own.
5. You need a name, host or address block that is not registered for the exam.
6. A required hook or check cannot run, or a gate fails for a reason outside your records, including a gate that rejects a line the calibration profile allows.
7. Any step needs a forbidden input from the Room section, or the certified specs cannot settle a question of fact.

For each, report: the exam and slot or part, the rule broken, the file and field, the command output or other evidence, and the smallest decision or input that would unblock it. Never fill a gap from outside sources or from memory of published exam material, and never mark a record you have not checked as passed.

## Hand-in

1. Commit with the issue number in the subject and push to `{{BRANCH}}`.
2. Report the commit SHA.
3. Give one row per record: id, LO, skill, key, `verification.kind` and hook, and `judgment` with the runner-up letter.
4. Give the output of each check command, and name every command that was unavailable or deferred. A fixture pass says nothing about your records.
5. List the leak candidates you cleared or justified, the warnings you accounted for, and the decisions you tested against the avoid list and against same-LO slots.
6. List every stop-and-report item with its slot and reason.
7. On a revision, add the finding ids you addressed, the set members and pages the change touches, and confirm that no record outside the findings changed.
````

## Check commands

Pick the sequences that fit the work. Run each from the repository root after `make setup`. [`registry/gates.txt`](../../registry/gates.txt) says what `make check` runs in your checkout. A command from an issue branch is not available until it merges; name it in the hand-in instead of skipping it silently.

**1. Start.** Confirms the checkout is clean and the plan holds.

```sh
make setup && make check && git status --porcelain
uv run apcy blueprint check
```

`git status --porcelain` prints nothing. `make check` includes `apcy framework check`, which reads the index files only and says nothing about a record. `apcy blueprint check` reads the plan, so a failure is a plan defect for the orchestrator.

**2. While drafting Section I.** Run these after each item or group of items. Pass the exam directory so validation and verification can resolve shared stimuli. Use `--partial` even before the manifest and FRQ exist. Leave off `--complete` for the blueprint and key checks while slots remain open.

```sh
uv run apcy validate --partial exams/<exam>
uv run apcy verify --partial exams/<exam>
uv run apcy blueprint conform exams/<exam>
uv run apcy keys check exams/<exam>
uv run apcy registry check
uv run apcy lint safety
uv run apcy lint style
uv run apcy dupes
```

Recompute each computable key by hand as well. Check the reported counts and the list of conceptual items. `uv run apcy draft gate` runs the first four checks across production drafts in `make check`. It reports directories with no records and runs hooks only for exams with items. Open slots give warnings until you use `--complete`.

**3. Section II.** Check each record, then every FRQ in the repository.

```sh
uv run apcy validate --partial exams/<exam>
uv run apcy frq check exams/<exam>/frq.yaml
uv run apcy frq gate
```

Check each citation by hand for the evidence it claims. The FRQ checker reads the authentication, system, firewall and web access grammars from `formats` in `specs/calibration.yaml`. Put the row number in `n` and the entry in `text`. Keep timestamps in order within each source. For a computed Write part, use `frq.chmod-result` and put the same `chmod` command in the model response and `verification.command`. Report any plan that asks for another command.

**4. Complete exam.** Run these once the manifest and every promised question exist.

```sh
uv run apcy validate exams/<exam>
uv run apcy verify exams/<exam>
uv run apcy blueprint conform exams/<exam> --complete
uv run apcy keys check exams/<exam> --complete
uv run apcy compile exams/<exam> -o build/<exam>
make check
```

**5. Batch.** Run these once, with all five exams complete, to check what only the batch can show.

```sh
uv run apcy blueprint conform exams/exam-[1-5] --complete
uv run apcy keys check exams/exam-[1-5] --complete
uv run apcy dupes
uv run apcy registry check
```
