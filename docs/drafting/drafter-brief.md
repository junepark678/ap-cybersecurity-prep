# Drafter brief template

**D1 · Assignment (C5, C9).** Fill every placeholder before handing off the
brief. Repeat the input rows for each exam in the assignment. Use “not
applicable” only for work outside the assigned scope. C1–C9 refer to the
[council criteria](review-brief.md#per-exam-rubric).

| Assignment | Value |
| --- | --- |
| Issue, cluster and revision | `<issue, cluster, base commit>` |
| Output boundary | `<exam IDs, slot numbers, set IDs or FRQ parts, owned paths>` |
| Constraints in force | `<constraint numbers from the issue>` |

## Constraints (verbatim)

```text
<Paste the complete Constraints block verbatim, including interpretations.>
```

**D2 · Room (C9, `apcy guard`).** Apply the [protocol](../clean-room/protocol.md)
and check the block against the [canonical constraints](../clean-room/constraints.txt).

**ROOM-CLEAN.** You are a clean-room agent. Work only from files inside this repository and from your own general knowledge. Do not open, search for, or fetch: the course and exam description PDF or any text extracted from it; any scratchpad discovery file; any folder of reference screenshots; any third-party exam-app clone repository or its code; the real exam app, its screenshots, its help pages or its published guides. Do not ask another agent to summarize those for you. If the repository's clean specs are not enough to do the work, stop and report the gap; do not fill it from outside sources. Use only artwork, icons and prose you create. Put no College Board, Bluebook or AP marks in app UI.

**D3 · Calibration and review (R1, R7 · C2, C4, C9).** Calibration rests
on a small published sample and no released forms. Treat profile statistics
as limited evidence. Use only [certified](../clean-room/wall-log.md) clean
specs, without following source locators. Council reviewers work in clean-room
sessions and judge alignment solely against the clean framework index. No
comparison with reference material occurs before the C0 audits. Only the
read-only dirty-room audit C0.4 compares the finished questions directly with
published samples. PR approval, council scoring and comparison audits are
separate decisions. Each requires its own evidence.

## Inputs to supply

| No. | Fill from the repository | Check |
| --- | --- | --- |
| D4 | **Frozen slot rows** from `blueprints/<exam>.yaml` at `<revision>` — `<paste complete slots, including planned_key, option_order, fingerprint, calibration_anchor and all set siblings>`. For Section II include `<device, sources, parts with source_refs, points_split>`. | `apcy blueprint check`, C5, C6 |
| D5 | **Registry entries** for scenario `<scenario ID>` — `<exam namespace and allocated entries by category including address blocks from registry/scenarios.yaml>`. | `apcy registry check`, `apcy lint safety`, C9 |
| D6 | **Index sections to read** — `<certified revision, unit files, topic, LO and EK IDs, skill letters and relevant boundary headings>`. Read the indicated [unit entries](../../specs/framework/), [skills](../../specs/framework/skills.yaml) and [scope limits](../../specs/scope-boundaries.md), including classifications and depth. | `apcy framework check`, C2 |
| D7 | **Calibration and novelty** — `<applicable formats and demand, relevant avoid.mcq entries or avoid.frq, same-LO decisions already planned across exams>`. Supply clean fields from the [profile](../../specs/calibration.yaml). Check the entire avoid list before delivery. | `apcy dupes` for bank pairs, C2, C4, C7, Batch |
| D8 | **Records** — `<item, stimulus, figure or FRQ paths and required verification hooks>`. Use the [contracts](../contracts.md) and schemas for [items](../../schemas/item.schema.json), [stimuli](../../schemas/stimulus.schema.json), [FRQs](../../schemas/frq.schema.json) and [blocks](../../schemas/blocks.schema.json). | `apcy validate`, `apcy verify`, `apcy frq check`, C1, C6 |

## Draft and hand off

**D9 · Draft (C1–C9, Batch).** Apply the [numbered content rules](content-rules.md)
and their checks to each assigned record. Solve from the printed facts before
writing the explanation. Read sets together and separately. Preserve the
[planned order and key](blueprint-rules.md) and keep production comments in
the handoff. Check the rendered pages when available.

**D10 · Stop and report (C2, C5, C9).** Stop the affected work if an input
is missing, uncertified or contradictory, the key cannot be unique at the
planned position, a task collides, or a required hook or check cannot run.
Report the exam and slot or part, violated rule, file and field, evidence
or command output, and the smallest decision or input needed. Leave the
blueprint, registry, gates and other assignments intact. Never fill a gap
from reference material or mark an unchecked record as passed.

## Check commands

**D11 · Scope (C9).** Run from the repository root after `make setup`.
Substitute the assigned exam and actual record paths below. The
[registered gates](../../registry/gates.txt) define what `make check` runs
in this checkout. The drafting commands for verification (A0.5), blueprint
and keys (A0.6), duplicates (A0.7), registry and lint (A0.8) and FRQs
(A0.10) apply when those tools land. Name any unavailable or deferred checks
in the handoff. A fixture pass gives no verdict on the draft.

**D12 · During drafting (C1–C5, C7, C9).** Validate each changed record by
path. Without a manifest, file validation checks schema only. Check partial
forms without `--complete` and account for all warnings, including open slots.
Inspect both duplicate and leak reports.

```sh
uv run apcy guard
uv run apcy framework check
uv run apcy blueprint check
uv run apcy validate exams/exam-1/items/q01.yaml
uv run apcy blueprint conform exams/exam-1
uv run apcy keys check exams/exam-1
uv run apcy registry check
uv run apcy lint safety
uv run apcy lint style
uv run apcy dupes
```

**D13 · Section II (C1, C6).** Check the record, then run the FRQ gate
across the repository. Check every evidence row and line grammar by hand,
including any cases a fixture-based checker cannot assess. Report conflicts
with the certified profile under D10. Preserve the profile's grammar.

```sh
uv run apcy validate exams/exam-1/frq.yaml
uv run apcy frq check exams/exam-1/frq.yaml
uv run apcy frq gate
```

**D14 · Complete form (C1, C5, C6, C9, Batch).** Run the verifier once the
manifest and all promised MCQs exist. Run full validation and compilation
on the assembled exam. For batch checks, pass all five complete directories
together (`exams/exam-[1-5]`) to both `--complete` commands.

```sh
uv run apcy verify exams/exam-1
uv run apcy blueprint conform exams/exam-1 --complete
uv run apcy keys check exams/exam-1 --complete
uv run apcy validate exams/exam-1
uv run apcy compile exams/exam-1
make check
```

**D15 · Handoff and revisions (R16 · C5, C7, C8, C9, Overall).** Return
the changed paths and IDs, decisions tested, check results, blockers and
any earlier finding IDs. Identify affected set members and pages. On
re-review the council checks earlier findings first, reviews changed items
in full, repeats C5, C7 and C9 for the exam and C8 for changed pages.
Unchanged work retains valid coverage without restarting the full council.
Every suggested replacement goes through the same rules.
