# Council review brief

## Review order

**P1 · ROOM-CLEAN (R7 · C2, C9).** Every council reviewer works in a
clean-room session under the [protocol](../clean-room/protocol.md). Use
repository files and general knowledge. Judge alignment solely against the
[certified](../clean-room/wall-log.md) clean [framework index](../../specs/framework/)
including [skills](../../specs/framework/skills.yaml) and its
[scope boundaries](../../specs/scope-boundaries.md). Leave source locators,
reference materials and audit files unopened. Stop and report missing
evidence. `apcy guard` checks repository restrictions only.

**P2 · Limits of calibration (R1 · C2, C4, C9).** A small published sample
and no released forms give a thin basis for calibration. Use the clean
[profile](../../specs/calibration.yaml) for demand, formats and exclusions.
Keep project assumptions distinct from [format facts](../../specs/exam-format.md).
No direct reference comparison takes place before the C0 audits. Only the
later read-only dirty-room audit C0.4 compares finished questions to published
samples. Record PR approval, council scoring and comparison audits separately.
None substitutes for either of the others.

**P3 · Stage order (Overall, Batch · `apcy council check`).** For each exam
and for the batch, proceed **Astra → Opus → Fable**. Advance only after the
preceding stage clears the same exam hash or the same five exam/hash pairs.
Each stage owns its solves, findings and scores. Each stage's first review
covers the entire scope.

**P4 · Identify the build (C1, C8, C9).** Confirm from build metadata that
the booklets and sealed answers belong to the same revision and
[hashes](../contracts.md#hashes). Use the current compiled build and
rendered documents. With the A0.12 ledger tools available, run these
commands from the repository root, substituting the exam ID and the
stage returned by `next`.

```sh
uv run apcy council check
uv run apcy council status exam-1
uv run apcy council next exam-1
uv run apcy council bundle exam-1 --stage astra
```

**P5 · Independent solve (C1, C6).** Work from the question booklets and
blank solve table. Keep `sealed/`, keyed records, blueprints, verification
output and other reviewers' solutions closed. Answer **every** MCQ and
write a response to **every** FRQ part and subpart before opening any key
or scoring guide. Record reasoning and decisive evidence as you go. Mark
ties or insufficient information explicitly. Save the independent answers
before comparison and preserve them even when they disagree with the key.
On re-review this sequence applies to all solves due under P12–P14.

## Per-exam rubric

Each numbered criterion and Overall has its own score out of 100. C1–C9
denote the rows below. The [content rules](content-rules.md) give the
item-level tests. [Check commands](drafter-brief.md#check-commands) give
their full invocations.

| Criterion | Evidence required for 100 | Mechanical checks |
| --- | --- | --- |
| **1. Item correctness** | Solve every question independently before reading the key (P5). Compare the saved answers with every key, explanation, model response and cited fact. Recompute results from what students see. Resolve every discrepancy and test whether a second answer could earn credit. | `apcy validate`, `apcy verify`, `apcy frq check` |
| **2. Framework alignment and calibration** | Trace each decision to its LO, essential EKs and the action in the skill letter. Check depth, classifications, AI use and exclusions. Compare actual demand, exhibit grammar, difficulty and reading burden with the clean profile and plan. | `apcy framework check`, `apcy blueprint check`, `apcy blueprint conform`, `apcy validate` |
| **3. Distractors and answer spotting** | Try each option in the stem. Check parallel grammar and length, plausible misconceptions, evidence for A–D, natural order, planned key and the runner-up's decisive weakness. Look for wording, position or length cues across the form. | `apcy validate`, `apcy keys check`, `apcy lint style` |
| **4. Novelty and leakage** | Compare actual decisions with the clean avoid list and with one another. Inspect both duplicate and leak reports, including waived pairs. Check every set in isolation and together, then search both sections for facts or labels that give away another answer. | `apcy dupes` for bank comparisons |
| **5. Whole-exam construction** | Reconcile the assembled form, directions, counts, timings, weights and key grid with the format and [blueprint rules](blueprint-rules.md). Check unit and skill coverage, sets, stimuli, difficulty progression, reading load and realistic time to finish. | `apcy validate`, `apcy blueprint check`, `apcy blueprint conform --complete`, `apcy keys check --complete` |
| **6. FRQ and scoring guidelines** | Map every point to the printed request, verb, evidence rows and model response. Check the device timeline, cross-source reasoning, command result, split and totals. Score valid alternatives, near misses and independent points after an earlier error. | `apcy validate`, `apcy frq check`, `apcy frq gate` |
| **7. Diversity within the exam** | Group by LO, task, evidence, direction, scenario and misconception. Read the groups for repeated decisions, formulaic stems, interchangeable sets or options, and stretches of identical work even when counts pass. | `apcy blueprint check`, `apcy dupes` |
| **8. Presentation** | Inspect every rendered page of both sections, answer sheet, key, explanations, scoring guidelines and worksheet where supplied. Log document and page coverage. Check legibility, clipping, breaks, figures, row labels, references, answer space and agreement with the records. | Manual visual inspection |
| **9. Other findings** | Run README commands in their stated context, recount the advertised material from actual files and reconcile outputs. Check directions, safe fictional identifiers, original material, student-facing language, package separation and any remaining defect. Record actual command results. | `make setup`, `make check`, `apcy guard`, `apcy registry check`, `apcy lint safety`, `apcy lint style`, `apcy validate`, `apcy compile` |
| **10. Overall** | Judge whether this exact build is ready as a whole. Require full coverage, all nine scores of 100 and no open or disputed finding for 100. | `apcy council check`, `apcy council status` |

## Batch diversity

**11. Cross-exam diversity (Batch, /100).** Assess once for the five-exam
batch at each stage. Build both tables from the actual exams. Give one
`diversity` score for the batch, with a separate batch `overall` verdict
out of 100. Check `apcy blueprint check`, `apcy dupes`, `apcy registry check`,
`apcy blueprint conform --complete` and `apcy keys check --complete` using
the [batch scope](drafter-brief.md#check-commands).

| LO × exam | Exam 1 | Exam 2 | Exam 3 | Exam 4 | Exam 5 |
| --- | --- | --- | --- | --- | --- |
| `<one row per indexed LO>` | `<IDs and decisions>` | … | … | … | … |

| Exam and hash | Device | Password-attack variant | Second attack | Firewall failure | Permission task | Source types by part | A–E split |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `<one row per exam>` | … | … | … | … | … | … | … |

**P6 · Compare the tables (Batch).** In each LO cell list **all** item and
part IDs, the decision each requires and the evidence the student must use.
Mark absences explicitly. Compare repeated decisions after removing cosmetic
differences. In the FRQ matrix check each column for reuse, the distinct
device and task requirements, and the planned R3 changes in splits and
source mapping. Check namespace separation, key grids, set positions and
comparable pace and difficulty. Cite conflicting pairs. Any unresolved
collision or incomplete table blocks batch approval.

## Report format

**P7 · Identify coverage (C1, C6, C8, C9 · `apcy council check`).** Write
the report under `reviews/<exam>/` or `reviews/batch/`. Include stage,
reviewer model, date, revision, exam hash or five exam/hash pairs, scope,
covered and missing IDs, document/page ranges and check outcomes. For an
exam give one solve row per MCQ and show every FRQ subpart under the single
`frq` coverage entry. Use `frq_hash` for that entry. Set `full_solve` only
for a complete independent solve. The last two columns are filled after
unsealing.

| ID and hash | Independent answer | Reasoning and evidence | Full solve | Key or scoring comparison | Verdict and finding IDs |
| --- | --- | --- | --- | --- | --- |
| `<item or frq / part>` | … | … | `true` or `false` | … | `agree`, `defect` or `incomplete` |

**P8 · Record scores (Overall, Batch · `apcy council check`).** Include a
row for each of 1–9 and Overall, even when unset. For the batch include
the two tables, diversity and Overall. Use score keys `1` through `9` and
`overall` for exams, `diversity` and `overall` for the batch. State the round
verdict and remaining work. Link the report from the corresponding round
using its repository-relative path.

| Criterion | Score /100 or unset | Coverage and evidence | Deductions and finding IDs |
| --- | --- | --- | --- |
| `<criterion>` | … | … | … |

**P9 · Verify findings (C9, Overall, Batch · `apcy council check`).**
Reproduce each deduction against the actual file, printed page or command
output at this revision before recording it. Cite what was observed, what
the rule requires and why the difference matters. Give each finding a stable
ID owned by its stage. Carry every open or disputed ID into the stage's next
round with its updated status and supporting evidence.

| ID | Criterion and deduction | Item, path and row or page | Observed evidence and required change | Status |
| --- | --- | --- | --- | --- |
| `<stage-ID>` | … | … | … | `open`, `disputed`, `fixed` or `withdrawn` |

**P10 · Disputes (C9, Overall).** In `reviews/<exam>/disputes.md` record
the finding ID, **deduction**, **change** requested or made, and **evidence**
for the challenge and resolution. Keep it disputed until verified. A
suggested replacement is a candidate subject to all checks. The reviewer
verifies the actual revision before closing the finding.

## Clearance and re-review

**P11 · Score only earned coverage (Overall, Batch · `apcy council check`,
`apcy council status`).** Award 100 only after complete coverage with no
unresolved finding in scope. Record integer scores from 0 to 100. Leave
unearned scores unset (absent or `null`, distinct from a failing zero).
An incomplete review never approves. C1–C4 and C6 require full solves
at current hashes for all items including the FRQ to earn 100. A stage
clears only with every required score including Overall at 100 and no
open or disputed finding. No average, passing script or approval elsewhere
waives a criterion. Require all three stages on current content for clearance.

**P12 · Earlier findings first (R16 · C9, Overall).** On re-review, check
the earlier finding list first and verify each disposition against the
current artifacts. For answer-bearing findings, use IDs and locations to
set scope and defer reading solutions until P5 is complete. Include any
unfinished criterion. Use `apcy council next` and `apcy council status` to
identify missing coverage at each stage.

**P13 · Changed items (R16 · C1–C4, C6, Batch · `apcy council status`).**
Review every changed, new or previously unsolved item in full, including
a fresh independent solve. Recheck all members affected by a shared stimulus
and the entire FRQ when its hash changes. Revisit affected leakage pairs
and batch cells.
Retain valid full solves at unchanged hashes within the same stage. Keep
the stage order without restarting the full council.

**P14 · Whole form and pages (R16 · C5, C7, C8, C9, Overall).** Repeat
C5, C7 and C9 across the whole exam. Repeat C8 for all changed and added
pages, check removals and include layout changes even if text is unchanged.
Use the page comparison in `apcy council next`. Inspect all pages if either
page inventory is missing. Reassess Overall and verify the resulting
coverage with `apcy council check` and `apcy council status`.
