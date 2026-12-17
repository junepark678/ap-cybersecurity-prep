# Council review brief

This brief sets the rubric for every council reviewer of the five practice exams and of the batch. It covers what a reviewer may read, how to solve, how to score nine criteria and Overall, how to score batch diversity, how to report, and when 100 is allowed.

Read with these documents:

- [`content-rules.md`](content-rules.md): the numbered rules the criteria score, and the gates that check them.
- [`blueprint-rules.md`](blueprint-rules.md): the rule values for blueprints and exams.
- [`drafter-brief.md`](drafter-brief.md#check-commands): the full check commands, with their arguments and scope.
- [`verify-hooks.md`](verify-hooks.md): what a passing hook does and does not show.
- [`../contracts.md`](../contracts.md#hashes): the record fields and the hashes that scope a review.
- [`../clean-room/protocol.md`](../clean-room/protocol.md): the room clauses.

## Room and inputs

**P1 · ROOM-CLEAN.** Every council reviewer is a clean-room agent.

**ROOM-CLEAN.** You are a clean-room agent. Work only from files inside this repository and from your own general knowledge. Do not open, search for, or fetch: the course and exam description PDF or any text extracted from it; any scratchpad discovery file; any folder of reference screenshots; any third-party exam-app clone repository or its code; the real exam app, its screenshots, its help pages or its published guides. Do not ask another agent to summarize those for you. If the repository's clean specs are not enough to do the work, stop and report the gap; do not fill it from outside sources. Use only artwork, icons and prose you create. Put no College Board, Bluebook or AP marks in app UI.

Do not open `audits/` either. A clean review that has seen comparison results is no longer clean. `apcy guard` checks repository files only. It does not show what a session opened.

**P2 · Alignment is judged against the clean index only (ruling R7).** Reviewers are clean-room sessions, so alignment is judged solely against these files:

- `specs/framework/unit-1.yaml` to `unit-5.yaml` and `skills.yaml`;
- `specs/scope-boundaries.md`;
- `specs/calibration.yaml`, for calibration only;
- `specs/exam-format.md`.

Use a file only at a commit that [`wall-log.md`](../clean-room/wall-log.md) records as certified, and follow no source locator. If a file's certification has been reopened, stop and report rather than read it.

**P3 · Calibration rests on a thin base (ruling R1).** Behind the calibration profile there is a small published sample and no released exam forms, so its figures are estimates. Score calibration as fit to the profile and to the blueprint rules, never as resemblance to a published question. Do not compare the exam with reference material before the C0 audits, do not look for the published samples, and do not ask anyone to compare. Only the later read-only dirty-room audit C0.4 compares finished questions with the published samples. Its findings come back as new issues.

**P4 · Three separate checks.** PR approval, council scoring and the comparison audits are three different things, and none stands in for another. PR approval is the review of a change before it merges. Council scoring is this rubric, recorded in the review ledger. The comparison audits (C0) are read-only dirty-room reports. A merged PR is not a council approval, a green `make check` is not a score, and a score of 100 says nothing about the audits.

## Stages and inputs

**P5 · Stage order.** Every exam, and then the batch, goes through three stages in this order: **Astra, Opus, Fable**. A stage reviews an exam only after the stage before it approved the same `exam_hash` in an earlier round: every score 100 and no open or disputed finding. A batch round follows the same rule over the same five exam and hash pairs, and is made after all five exams have cleared the same stage at those hashes.

**P6 · Each stage stands alone.** A stage solves and scores every criterion itself. It reads no later stage's report, and it takes no earlier stage's solves or scores as its own. Each stage's first review covers the whole scope.

**P7 · Build and inputs.** Compile the exam, then take the bundle for your stage from the repository root. `status` shows what is missing at current hashes, and `next` names the first stage not yet satisfied and its scope.

```sh
uv run apcy compile exams/<exam> -o build/<exam>
uv run apcy council status <exam>
uv run apcy council next <exam>
uv run apcy council bundle <exam> --stage <stage>
```

The bundle under `build/review-bundle/<exam>/<stage>/` holds the booklets (`section-i.pdf`, `section-ii.pdf`, `answer-sheet.pdf`), a `sealed/` folder (the answer key, explanations, scoring guidelines and score worksheet) and `solve-table.yaml`, with one blank row per item in scope at its current hash. The commands refuse a build whose hashes do not follow from its parts. Review the current build, never an earlier one. The `apcy council` commands come from A0.12 (#12). Until that issue merges, compile the exam, solve from the rendered booklets and keep the ledger entry ready to add.

## Solve before you read the key

**P8 · Keep the answers closed.** Until your solves are saved, leave closed: `sealed/`, item records, `package.json` answers, blueprints, verification output, review ledgers and every other reviewer's solves and reports.

**P9 · Solve every question.** From the booklet, answer every Section I question in scope and write the answer in `solve-table.yaml`. Record the reasoning and the decisive evidence as you go. Mark a tie or missing information explicitly. Set `full_solve: true` only when you worked the item through to one answer.

**P10 · Solve every FRQ part.** Write your own response to every part and subpart before you read the scoring guidelines.

**P11 · Save, then compare.** Save the answers before any comparison, and keep them even when they disagree with the key. Do not change a solve after you read the key. When you disagree with the key, record a finding.

**P12 · Recompute independently.** Recompute every computable item and FRQ result from the printed text yourself. A passing `apcy verify` shows only that the key matches the helper's reading, and it runs only items declared `computed`. Check that each item declared `kind: none` truly needs judgment. `make check` runs `apcy verify` only over the exams that `registry/gates.txt` names (the fixtures), so run `apcy verify exams/<exam>` yourself and read its output.

**P13 · Verdict for each item.** After the key is open, give each item one verdict:

| Verdict | Meaning |
|---|---|
| `agree` | One defensible answer, and it is the key. |
| `key-wrong` | One defensible answer, and it is not the key. |
| `multiple` | More than one option is defensible. |
| `none` | No option is defensible. |
| `flawed` | The key is right, but the item has a defect under another criterion. |
| `incomplete` | You did not work the item through to one answer. |

Every verdict other than `agree` cites a finding.

## The nine criteria

Each exam gets nine scores and Overall, each an integer from 0 to 100. The table says which content rules and gates each criterion rests on. The sections after it say what a score of 100 requires.

| No. | Criterion | Content rules | Gate commands | Coverage needed for 100 |
|---|---|---|---|---|
| C1 | Item correctness | 3.1, 4.9, 5.1, 5.2, 6.2 to 6.4 | `apcy validate`, `apcy verify`, `apcy frq check` | A full solve of every item and the FRQ at current hashes |
| C2 | Framework alignment and calibration | 2.1 to 2.12, 4.13, 5.3, 5.6 | `apcy blueprint conform`, `apcy validate` | Full solves |
| C3 | Distractor quality and answer spotting | 3.2 to 3.10, 6.1 | `apcy validate`, `apcy keys check`, `apcy lint style` | Full solves |
| C4 | Novelty and leakage | 1.1 to 1.11, 6.7 | `apcy dupes` | Full solves |
| C5 | Whole-exam construction | 2.1, 2.12, 3.7, 4.1, 4.4, 4.6, 6.7, 6.9 | `apcy blueprint check`, `apcy blueprint conform --complete`, `apcy keys check --complete`, `apcy validate` | The whole exam read |
| C6 | FRQ and scoring guidelines | 1.2, 4.1 to 4.13, 5.2, 6.4 | `apcy validate`, `apcy frq check`, `apcy frq gate` | Full solve of the FRQ |
| C7 | Diversity inside the exam | 1.3 | `apcy blueprint check`, `apcy dupes` | The whole exam read |
| C8 | Presentation | 6.5, 6.6, 6.8 | none; inspect every rendered page | Every page of every document seen |
| C9 | Other findings | 5.4 to 5.7, 6.7 to 6.9 | `make setup`, `make check`, `apcy guard`, `apcy registry check`, `apcy lint safety`, `apcy lint style`, `apcy validate`, `apcy compile` | The whole exam read, and the README commands run |
| Overall | Whole-build readiness | all | `apcy council check`, `apcy council status` | All nine scored at 100 |

### C1 Item correctness

Score 100 requires:

1. Your saved answer equals the key on every question, or each difference is a recorded finding.
2. Each multiple-choice question has exactly one defensible option. Credit any free response that satisfies the scoring criteria, including valid alternatives to the model response.
3. Every fact in a stem, stimulus, explanation and model response is true, and each result is recomputed from what the student sees.
4. Every computed item passes its hook and you recomputed it yourself. Every `kind: none` item truly needs judgment.
5. Every stimulus agrees with itself and with the other sources, and every cited FRQ row holds the evidence the claim needs.

### C2 Framework alignment and calibration

Score 100 requires, judged against the clean index and the calibration profile only:

1. Each decision traces to its LO, its stated EKs and the action in its skill letter.
2. Nothing the key needs lies outside the index. Depth, `named-only`, `not_taught`, classification and `open_points` rules hold.
3. The AI-support tag and the difficulty are honest, and slot fields and id nesting hold.
4. Demand, exhibit grammar, difficulty and reading burden fit the profile and the plan.

### C3 Distractor quality and answer spotting

Score 100 requires:

1. Each option tried in the stem: every distractor is plausible and decidably wrong.
2. Parallel grammar and length, with no absolute or cueing wording, and no stem-to-option grammar cue.
3. Natural order and the key at `planned_key`. Check across the form how often the longest option is the key.
4. `runner_up` and `judgment` are sound. `option_evidence` is true and specific, and `misconception_tags` match the errors.

### C4 Novelty and leakage

Score 100 requires:

1. The decisions compared with the avoid list and with each other. Both `build/dupes.md`, including waived pairs, and `build/leaks.md` read.
2. Every set checked in isolation and together, then both sections searched for a fact or label that gives away another answer.
3. Fingerprints and `novelty` true of the items.

### C5 Whole-exam construction

Score 100 requires:

1. Directions, counts, timings, weights and the key grid reconciled with [`exam-format`](../../specs/exam-format.md) and [`blueprint-rules.md`](blueprint-rules.md). The gate results are recorded.
2. Unit and skill coverage, sets, stimulus mix, difficulty progression, reading load and a realistic time to finish checked.
3. The FRQ matches its plan, and design assumptions (rulings R3 and R6) are written as assumptions.

### C6 FRQ and scoring guidelines

Score 100 requires:

1. Your own response scored under the guidelines. Every scored behaviour is asked for in the printed prompt.
2. Cited rows hold their evidence, the timeline across sources holds, and criteria are independent unless the notes say otherwise.
3. The model response earns every point, and each earn and no-earn example falls on the right side.
4. The Write command works and does what is asked. The split and totals match the plan.
5. Valid alternatives, near misses and independent points after an earlier error are scored as the rules say.

### C7 Diversity inside the exam

Score 100 requires the items grouped by LO, task shape, evidence kind, direction, scenario and misconception, and read for repeated decisions, formulaic stems, interchangeable sets or options, and runs of identical work, even when the counts pass. Key letters do not follow content patterns.

### C8 Presentation

Score 100 requires every rendered page of Section I, Section II, the answer sheet, the key, the explanations, the scoring guidelines and the worksheet seen, with document and page coverage logged. Check legibility, clipping, breaks, tables, logs, figures and alternative text, row labels, numbering, references and answer space. Explanations are student-facing, free of production notes, and agree with the records.

### C9 Other findings

Score 100 requires:

1. The commands in `README.md` and `exams/<exam>/README.md` run in their stated context, and every advertised count recounted from the files.
2. `make setup` and `make check` pass, and the results of `apcy guard`, `apcy registry check`, `apcy lint safety`, `apcy lint style`, `apcy validate` and `apcy compile` recorded.
3. Directions, safe fictional identifiers, original material, introductory defensive content, student-facing language and package separation checked.
4. Any other defect that no earlier criterion holds recorded here.

### Overall

Overall has no findings and no deductions of its own. Score it as the lowest of criteria 1 to 9 once all nine are scored, and leave it unset while any of them is unset. A whole-build problem that no criterion holds is a finding under criterion 9, which lowers 9 and with it Overall. Overall is never an average.

## Scoring and findings

**P14 · Deductions.** A score starts at 100. Each open or disputed finding under the criterion takes off the deduction recorded with it. A `fixed` or `withdrawn` finding takes off nothing. A score never goes below 0. Use these bands:

| Severity | Deduction | Typical finding |
|---|---|---|
| Critical | 10 to 25 | A wrong key. Two defensible answers, or none. A key that needs something outside the index. An answer given away inside the exam. An FRQ point the prompt never asks for. |
| Major | 4 to 9 | A weak or implausible distractor. A skill tag that misstates the task. A stem cue. A log that contradicts itself. A cited row that lacks its evidence. |
| Minor | 1 to 3 | Uneven option length or grammar. A loose explanation line. A layout blemish on one page. |

**P15 · One finding, one criterion.** Record each defect once, under the criterion in the Criterion column of the content rule it breaks. A defect no criterion holds goes under 9. A finding never carries the criterion `overall`, because the ledger accepts only the criteria 1 to 9.

**P16 · Verify before you deduct.** Before recording a deduction, open the actual artifact (the record file and field, the rendered page or the command output) at this build and confirm the defect is there. Cite what you observed, the rule it breaks and why the difference matters. A finding you cannot place is withdrawn, not recorded.

**P17 · Finding ids.** Use `<stage>-r<N>-<nn>`, for example `opus-r1-04`, and `batch-<stage>-r<N>-<nn>` for the batch. An id belongs to the stage that first recorded it and keeps its number in later rounds.

**P18 · Status and candidate fixes.** A finding is `open`, `fixed`, `disputed` or `withdrawn`. In a re-review, give the change of status and the reason. You may suggest wording, a value or a fix. A suggestion is a candidate. If the drafter adopts it, it is reviewed like any other change, and adopting it closes nothing by itself.

## Batch diversity

**P19 · One batch score per stage.** Once per stage, over the five exams at their current hashes, score **cross-exam diversity** out of 100, recorded as `diversity`. The batch `overall` equals `diversity`, and both stay unset until all five exams are covered. Batch findings carry no criterion. Build the two tables below from the actual exams and put them in the batch report.

**P20 · LO × exam table of decisions.** One row for each of the 79 LOs and one column for each exam. In each cell list every item and part id, the decision it asks the student to make, and the evidence the student must use. Mark an absence explicitly. Compare the repeated decisions after removing names, numbers, addresses and option order. Two cells in a row that hold the same decision are a finding. So is an LO tested the same way in every exam.

| LO | Exam 1 | Exam 2 | Exam 3 | Exam 4 | Exam 5 |
|---|---|---|---|---|---|
| `<one row per LO>` | `<ids: decision, evidence>` | ... | ... | ... | ... |

**P21 · FRQ matrix.** One row for each exam, with the columns below. Apply these collision rules:

- The device, the password-attack variant, the second attack, the firewall failure mode and the permission task may not repeat in any two exams. Each repeat is a finding.
- Exams 1 to 3 share the 2/2/3/3/4 split by ruling R3, so that is planned and is not a finding. A finding is an exam 4 or 5 using that split, exams 4 and 5 sharing a split, or an exam 4 or 5 repeating another exam's mapping of source kinds to parts.
- A repeated Write command is not a finding. The FRQ checker reads a `chmod` command in every Write part, so a repeated `chmod` is expected. What may not repeat is the permission task it carries.
- Also record repeated scenario settings, namespace overlaps, key grids closer than [`blueprint-rules.md`](blueprint-rules.md) allows, set layouts that match, and a stimulus trick reused across exams. Reading load or mean difficulty outside the batch limits in `blueprint-rules.md` is a finding too.

| Exam and hash | Device | Source kinds in order | Split | Source kinds to parts | Password-attack variant | Second attack | Firewall failure | Permission task | Write command |
|---|---|---|---|---|---|---|---|---|---|
| `<one row per exam>` | ... | ... | ... | ... | ... | ... | ... | ... | ... |

## Gate semantics

**P22 · 100 only after complete coverage.** Criteria 1, 2, 3, 4 and 6 reach 100 only when every current item and the FRQ have a full solve at their current hash. Criteria 5, 7 and 9 need the whole exam read. Criterion 8 needs every page seen. A criterion at 100 also has no open or disputed finding. Run `apcy council check` to validate ledger structure and `apcy council status <exam>` to check current item coverage against the compiled exam. Verify whole-exam and page coverage yourself against the review report and rendered pages.

**P23 · An incomplete review is never approval.** If you run out of time or context, record the findings you have and the scores you fully earned. Leave every other score unset, which is `null` or absent and is not 0. Say in the report what you did not cover. An unset score blocks clearance as a low score does.

**P24 · Nothing waives a criterion.** A high average, a green `make check`, passing hooks, a passing `apcy council check` and an approval elsewhere do not raise a criterion to 100. Each criterion stands on its own findings.

**P25 · Clearance.** A stage clears an exam when its latest round is on the current `exam_hash`, every score including Overall is 100, no item lacks a full solve and no finding is open or disputed. An exam is cleared when all three stages have done so on current content.

**P26 · A suggested replacement is a candidate.** It exempts nothing from the rules and is reviewed in full if adopted.

**P27 · Disputes.** A drafter who disagrees with a finding writes an entry in `reviews/<exam>/disputes.md`, or `reviews/batch/disputes.md` for a batch finding. Each entry gives:

- **Finding:** the id.
- **Deduction:** the criterion, the points and why they were taken.
- **Change:** what the drafter changed, or that nothing changed and why.
- **Evidence:** the file and field, the rendered page, the rule number or the index id.

**P28 · Resolving a dispute.** The reviewer reads the entry in the next round of the same stage and verifies it against the current build. The reviewer then withdraws the finding, closes it as `fixed`, or keeps it as `disputed` and adds a reason under the entry. A finding kept after a dispute goes to the orchestrator for a ruling, which is recorded under the entry. A disputed finding is unresolved until then.

## Re-review of changed items

**P29 · No full restart (ruling R16).** After the first full round, a change to an exam is not reviewed by restarting the whole council. A changed exam gets a changed-item re-review at each stage, in the stage order. `apcy council next <exam>` names the first stage not satisfied and its scope. The earlier approvals were for the old hash, so each stage must clear again on the new one, but only the scope below is re-reviewed.

**P30 · Earlier findings first.** Restate every open or disputed finding of the stage with its new status, after checking it against the current artifact. For an answer-bearing finding, use its id and location to set the scope and read no solution until P9 and P10 are done.

**P31 · Changed items in full.** Solve every changed, new or previously unsolved item again from the booklet before reading its key, and re-score criteria 1, 2, 3, 4 and 6 for them. A changed shared stimulus changes every item in its set. A changed FRQ means a full FRQ re-solve. Recheck the leakage pairs and batch cells that the change touches.

**P32 · Whole-exam criteria.** When the `exam_hash` changed, re-score criteria 5, 7 and 9 for the whole exam.

**P33 · Changed pages.** Re-score criterion 8 on the pages whose content changed, as `council next` lists them, and note removed pages. Include a layout change even if the text is unchanged. If either page inventory is missing, `council next` scopes all pages, and you inspect all of them.

**P34 · What carries over.** Unchanged items keep an earlier full solve while their hash is unchanged within the same stage. Any criterion that was not at 100 is scored again. For the batch, when any exam hash changed, redo the cells and FRQ rows the change touches and re-score `diversity`.

## Report format

**P35 · One report for each round.** Write it to `reviews/<exam>/<stage>-r<N>.md`, or `reviews/batch/<stage>-r<N>.md` for the batch. Use these sections in order:

1. **Header:** exam, stage, round, reviewer model, date, `exam_hash` (the five exam and hash pairs for the batch), and scope (`full`, or `changed` with the item ids and pages).
2. **Solve table,** one row for each item in scope. Add one row for each FRQ part and subpart with your points out of the part's points before and after reading the guidelines.
3. **Scores:** a row for each of 1 to 9 and Overall, with the finding ids that lowered it. Write `unset` where coverage did not allow a score.
4. **Findings:** one entry for each, with id, criterion (1 to 9), severity and deduction, location, rule, finding, what you opened to verify it, an optional candidate fix and status.
5. **Coverage:** what you read in full and what you did not, with document and page ranges.
6. **Ledger entry,** as below.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| `<n>` | `<exam>-q<NN>` | `<12 hex>` | `<A-D>` | `<A-D>` | `yes` or `no` | `agree` ... | `<ids or ->` |

**P36 · Ledger entry for an exam.** Add one round to `reviews/<exam>/ledger.yaml`. Dates never decrease down the file. Quote the digit keys of `scores`. A hash is 64 lowercase hex characters. The `frq` row is hashed by the build's `frq_hash`. The `criterion` of a finding is the quoted digit `"1"` to `"9"`. The report path must exist. Run `uv run apcy council check` until it passes.

```yaml
exam: exam-2
rounds:
  - stage: astra
    reviewer_model: <model id>
    date: 2026-12-17
    exam_hash: <64 hex>
    scores:   # an integer 0-100, or null when unset
      "1": <score>
      "2": <score>
      "3": <score>
      "4": <score>
      "5": <score>
      "6": <score>
      "7": <score>
      "8": <score>
      "9": <score>
      overall: <score>
    covered_items:
      - {id: exam-2-q01, hash: <64 hex>, full_solve: true}
      - {id: frq, hash: <frq_hash, 64 hex>, full_solve: true}
    findings:
      - {id: astra-r1-01, status: open, item: exam-2-q07, criterion: "3", summary: <one line>}
    report: reviews/exam-2/astra-r1.md
    pages:   # optional: the build's pages.json rows
      - {document: section-i.pdf, page: 1, sha256: <64 hex>}
```

**P37 · Report and ledger entry for the batch.** The batch report holds the header with five exam and hash pairs, the two tables of P20 and P21, the scores, the findings and the coverage. Its ledger entry goes in `reviews/batch/ledger.yaml` and has only these fields. It has no `exam_hash`, no `covered_items` and no per-finding criterion. Name the exam pair or the LO in `item`.

```yaml
rounds:
  - stage: astra
    reviewer_model: <model id>
    date: 2026-12-17
    exams:
      - {exam: exam-1, exam_hash: <64 hex>}
      - {exam: exam-2, exam_hash: <64 hex>}
      - {exam: exam-3, exam_hash: <64 hex>}
      - {exam: exam-4, exam_hash: <64 hex>}
      - {exam: exam-5, exam_hash: <64 hex>}
    scores: {diversity: <0-100 or null>, overall: <0-100 or null>}
    findings:
      - {id: batch-astra-r1-01, status: open, item: "exam-2 and exam-4", summary: <one line>}
    report: reviews/batch/astra-r1.md
```
