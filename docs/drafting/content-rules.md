# Exam content rules

These checks apply to each draft and every replacement. C1–C9 and Batch refer to
the [council rubric](review-brief.md#per-exam-rubric) and
[cross-exam review](review-brief.md#batch-diversity). The command column names
the mechanical check where one exists. The [drafter brief](drafter-brief.md#check-commands)
gives the arguments, prerequisites and scope of each check. A dash means the
reviewer performs the entire check.

## Alignment and calibration

| No. | Check | Command | Review |
| --- | --- | --- | --- |
| 1 | Match the frozen slot number, unit, topic, learning objective (LO), essential knowledge (EK) set, skill, AI support, stimulus type, set, difficulty and key. Check the index hierarchy and match the fingerprint and calibration anchor to the plan by hand. Use an ID or `none` for the anchor. | `apcy framework check`, `apcy blueprint check`, `apcy blueprint conform`, `apcy validate` | C2, C5 |
| 2 | State the decision the student must make. For each tagged EK, point to the fact it supplies and explain why the key depends on it. Remove that fact mentally. If the same reasoning still suffices, the tag fails. For each FRQ part, locate the assessed action under each listed LO. | — | C2, C6 |
| 3 | Match the student's actual reasoning to the specific [skill letter](../../specs/framework/skills.yaml). Require an assessed skill in categories 1–3 for Section I and 2–3 for Section II. If AI support is planned, show what the student must do with the output or prompt. | `apcy blueprint check`, `apcy blueprint conform`, `apcy frq check` | C2 |
| 4 | Require no knowledge outside the clean index, even to reject a distractor. Check the [index fields](../contracts.md#framework-index-fields-schemasframeworkschemajson) and [scope boundaries](../../specs/scope-boundaries.md). Limit `named-only` to recognition or classification. Follow the indexed classifications, command syntax and hands-on depth. Exclude `not_taught` content and flag any `open_points` that affect the answer. | — | C2 |
| 5 | Classify demand from the work required using the [calibration profile](../../specs/calibration.yaml). Check difficulty and estimated time separately by solving. Compare reading load, exhibit mix and pacing with the [exam format](../../specs/exam-format.md) and [blueprint rules](blueprint-rules.md). Identify R3 and R6 design assumptions as such. | `apcy blueprint check`, `apcy blueprint conform --complete` | C2, C5 |

## Novelty and leakage

| No. | Check | Command | Review |
| --- | --- | --- | --- |
| 6 | Compare every MCQ fingerprint by meaning with `avoid.mcq` in the profile. Match `task_shape`, `concept`, `evidence_kind`, `direction` to `shape`, `concept`, `evidence`, `direction`. Reject a matching tuple even under synonyms. Reject any FRQ that reproduces the device and attack combination in `avoid.frq`. | — | C4 |
| 7 | Compare each repeated LO within and across exams. Require a different decision after stripping names, numbers and option order. For MCQ slots, at least two of `task_shape`, `evidence_kind` and `direction` must differ. Check the actual tasks, including FRQ parts, for duplicate reasoning, option sets and fingerprints. | `apcy blueprint check`, `apcy dupes` | C4, C7, Batch |
| 8 | Read the student material in both directions across questions and sections. No stem, choice, exhibit, caption, alternative text or prompt may disclose another answer. Inspect the pairs in `build/dupes.md` and candidates in `build/leaks.md` against the actual text. The leak report is advisory and can miss paraphrases and numbers. | `apcy dupes` | C4 |
| 9 | Solve each set member with the other questions covered. Then uncover them and check every pair. Neither the shared stimulus nor any member's options may name what a neighbour asks the student to identify. Remove dependencies on another answer. | — | C4 |

## Multiple choice

| No. | Check | Command | Review |
| --- | --- | --- | --- |
| 10 | Make exactly one of A–D defensible from the printed facts and indexed knowledge. Give each distractor a plausible misconception and a specific reason it fails. Write one line of `option_evidence` for **each** letter identifying the supporting or defeating fact. Match `misconception_tags` to the actual errors. | `apcy validate`, `apcy verify` for computed keys | C1, C3 |
| 11 | Read each option after the stem. All four must fit the same grammar and have comparable length, detail and specificity. Remove clues from articles, agreement, repeated words, units and conspicuous qualifiers. Remove absolute words and catch-all choices. Inspect length warnings and check how often the longest choice is correct. | `apcy lint style` | C3 |
| 12 | Put the key at `planned_key`. Use ascending values for `natural-numeric` and alphabetical order for `alpha`. Record either as `option_order: fixed` in the item. Keep `free` for unordered options. Choose plausible distractor values that place the key naturally. If that fails, stop and report the conflict. Preserve the order and frozen slot. | `apcy blueprint conform`, `apcy keys check` | C3, C5 |
| 13 | For “best”, “most likely” and equivalent judgments, print the deciding constraint, set `judgment: true` and give the closest wrong letter in `runner_up.option`. In `runner_up.why`, show exactly where it loses under that constraint. Revise any tie. For nonjudgment items set `judgment: false` and omit `runner_up` or set it to `null`. | `apcy validate` | C1, C3 |

## Free response

| No. | Check | Command | Review |
| --- | --- | --- | --- |
| 14 | Follow the frozen device, source order, part and subpart map, verbs, skills and point split. Under R3 use A–E and 14 binary criteria worth one point each when earned. Include a Write task requiring a valid command and at least one inference that genuinely needs two sources. | `apcy blueprint check`, `apcy validate`, `apcy frq check`, `apcy frq gate` | C5, C6 |
| 15 | Map each earn-rule ID to the exact printed request for that behaviour and back. Remove hidden requirements, including unasked justifications and citations. Score the model response against every rule and reconcile part totals, `assessed_lo` and `assessed_skills`. | `apcy validate`, `apcy frq check` | C6 |
| 16 | For every citation in `evidence_rows`, responses, examples and notes, locate the source ID and numbered log or table row on the page. Identify the value in that row that supports the claim. Repair each unsupported citation even when the row exists. | `apcy validate`, `apcy frq check` | C1, C6 |
| 17 | Give earn and no-earn rules and examples that distinguish borderline responses and allow equivalent correct answers. Wherever the notes promise independent credit, score a response that misses the earlier point but earns the later one. Check that no earlier error is charged twice. | `apcy frq check` for counts | C6 |

## Evidence, safety and records

| No. | Check | Command | Review |
| --- | --- | --- | --- |
| 18 | Match each covered exhibit line to the profile's `formats` fields, separators, numbering and full-line grammar. Reconstruct the timeline across sources. Reconcile clocks, addresses, users, ports, process IDs, rule order, outcomes and permissions. Verify any intentional anomaly has a coherent cause. | `apcy validate` for structure, `apcy frq check` for supported source checks | C1, C2, C6 |
| 19 | Use only the assigned exam's fictional registry entries for organizations, sectors, settings, people, accounts, hosts, domains, files and address blocks. Check that literals are safe and owned by this namespace, including inside logs and explanations. | `apcy registry check`, `apcy lint safety` | C9, Batch |
| 20 | Keep security tasks introductory and defensive. Show inert evidence and ask for interpretation or safeguards. Exclude real targets, live credentials, working exploit details and instructions for reproducing an attack. | — | C2, C9 |
| 21 | For every computable item or part, set `verification.kind` to `computed` and name a working `verification.hook`. Recompute from printed inputs. For an MCQ, exactly the keyed option must satisfy the hook. Check each computed FRQ result independently. Reserve `{kind: none, hook: none}` for conceptual work. Report missing support. | `apcy validate`, `apcy verify` for MCQs, `apcy frq check` for supported FRQ checks | C1, C6 |
| 22 | Follow the [record contracts](../contracts.md). Resolve each set reference, list the actual `artifacts` and check original figures and alt text. Explain the result to the student in terms of the evidence. Keep production notes out of all student text and answers out of question material. Inspect the rendered result. | `apcy validate`, `apcy compile`, `apcy lint style`, `apcy guard` | C1, C4, C8, C9 |
