# Council review brief

This brief sets the rubric for every council reviewer of the five practice exams and of the batch. It covers what to read, how to solve, how to score nine criteria and Overall, how to score batch diversity, how to write the report, and when a score of 100 is allowed.

The rules being scored are in [`content-rules.md`](content-rules.md) and [`blueprint-rules.md`](blueprint-rules.md). The record fields are in [`docs/contracts.md`](../contracts.md).

## Room and inputs

**ROOM-CLEAN.** You are a clean-room agent. Work only from files inside this repository and from your own general knowledge. Do not open, search for, or fetch: the course and exam description PDF or any text extracted from it; any scratchpad discovery file; any folder of reference screenshots; any third-party exam-app clone repository or its code; the real exam app, its screenshots, its help pages or its published guides. Do not ask another agent to summarize those for you. If the repository's clean specs are not enough to do the work, stop and report the gap; do not fill it from outside sources. Use only artwork, icons and prose you create. Put no College Board, Bluebook or AP marks in app UI.

Council reviewers are clean-room sessions (ruling R7). You judge alignment only against the clean framework index:

- `specs/framework/unit-1.yaml` to `unit-5.yaml` and `skills.yaml`;
- `specs/scope-boundaries.md`;
- `specs/calibration.yaml`;
- `specs/exam-format.md`.

Use each file only at a commit that [`docs/clean-room/wall-log.md`](../clean-room/wall-log.md) records as certified. If a file's certification has been reopened, stop and report rather than read it. Do not read `audits/`. A clean review that has seen comparison results is no longer clean.

**Calibration rests on a thin base** (ruling R1). Behind the calibration profile there is one small published sample, of 22 multiple-choice questions and one free-response question, and no released exam forms. Its figures are estimates. Score calibration as fit to the profile and the blueprint rules, not as resemblance to any published question. Do not compare the exam with the published samples or ask anyone to. Only the dirty-room audit C0.4 makes that comparison, after the exams are built. Its read-only findings come back as new issues.

**Three separate checks.** PR approval, council scoring and the comparison audits are three different things:

- PR approval is the review of a change before it merges.
- Council scoring is this rubric, recorded in the review ledger.
- The comparison audits (C0) are read-only dirty-room reports under `audits/`.

None of them stands in for another. A merged PR is not a council approval. A green `make check` is not a score. A council score of 100 says nothing about the audits.

## Stages

Every exam, and then the batch, goes through three stages in this order: **Astra, Opus, Fable**. A stage reviews an exam only after the stage before it has approved the same `exam_hash`, with every score at 100 and no open or disputed finding. Each stage scores every criterion independently. It does not read a later stage's report, and it does not take an earlier stage's scores as its own.

Inputs for one exam and stage:

```sh
uv run apcy compile exams/<exam> -o build/<exam>
uv run apcy council status <exam>
uv run apcy council next <exam>
uv run apcy council bundle <exam> --stage <stage>
```

The bundle in `build/review-bundle/<exam>/<stage>/` holds the booklets (`section-i.pdf`, `section-ii.pdf`, `answer-sheet.pdf`) and, in `sealed/`, the answer key, explanations, scoring guidelines and score worksheet. It also holds `solve-table.yaml`, which has one blank row per item in scope.

## Solve before you read the key

1. Before opening `sealed/`, any item record or `package.json` answers, solve every Section I question in scope from the booklet. Write your answer in `solve-table.yaml` for each row, with `full_solve: true` only when you worked the item through to one answer.
2. Write your own response to every Section II part before reading the scoring guidelines.
3. Only then open `sealed/` and the records. Compare your answers with the key and your responses with the guidelines.

Do not change a solve after you have read the key. When you disagree with the key, record a finding. Do not revise your answer to match it.

## The nine criteria

Each exam gets nine scores and Overall, each an integer from 0 to 100. A score starts at 100. Each finding under the criterion takes off the deduction recorded with it. Use these bands:

| Severity | Deduction | Typical finding |
|---|---|---|
| Critical | 10–25 | Wrong key; two defensible answers or none; key depends on something outside the index; an answer given away inside the exam; an FRQ point the prompt never asks for |
| Major | 4–9 | A weak or implausible distractor; a skill tag that misstates the task; a stem cue; a log that contradicts itself; a cited row that lacks its evidence |
| Minor | 1–3 | Uneven option length or grammar; a loose explanation line; a layout blemish on one page |

A criterion is at 100 only when it has no unresolved finding, under the coverage rules in [Gate semantics](#gate-semantics).

| No. | Criterion | What you check | Content rules |
|---|---|---|---|
| 1 | Item correctness | Your independent solve of every question. The key is the one defensible answer. Facts in stems, stimuli and explanations are true, and computed items pass their hooks. The stimulus agrees with itself. An item no hook decides really needs judgment. | 5.1, 6.2; 3.6 when a distractor is defensible |
| 2 | Framework alignment and calibration | Against the clean index and the calibration profile only. The LO, EK and skill tags are true of the item. The key rests on a stated EK. Named-only EKs stay at recognition, `not_taught` items and excluded depth stay out, and the classification rules hold. AI-support tags and difficulty are honest. Log and listing kinds follow their line grammars. | 2.1–2.9, 5.2 |
| 3 | Distractor quality and answer spotting | Each distractor is plausible and decidably wrong. Options are parallel, with no absolute or cueing wording and no stem-to-option grammar cue. Order is natural. `runner_up` and `option_evidence` are sound. | 3.1–3.7, 6.1 |
| 4 | Novelty and leakage | Inside the exam and against the avoid list. No avoid-list fingerprint. No two items ask the same decision. No answer leaks between items, inside sets or from the FRQ. Fingerprints are true. Every leak candidate in `build/leaks.md` is checked. | 1.1–1.6, 6.4 |
| 5 | Whole-exam construction | The exam as one form. Blueprint conformance and gate results. Unit, skill, set, stimulus-mix, key and difficulty distributions. Set placement and set independence. Order and difficulty progression. The timing budget and reading load. The FRQ against its plan. | 4.8, 6.4; [`blueprint-rules.md`](blueprint-rules.md) |
| 6 | FRQ and scoring guidelines | Your own response to each part, then the guidelines. Every scored behaviour is asked for. Cited rows hold their evidence. Criteria are independent unless the notes say otherwise. The model response earns every point. Earn and no-earn examples fall on the right side. The Write criterion's command works. | 4.1–4.7 |
| 7 | Diversity inside the exam | Spread of task shapes, evidence kinds, directions, stimulus formats, scenarios and settings. No cluster of near-identical stems. Concepts are spread within each topic. Key letters do not follow content patterns. | 1.2 within the exam |
| 8 | Presentation | Every rendered page in the bundle: booklets, answer sheet, key, explanations, scoring guidelines and worksheet. Look for layout, wrapping, tables, logs, figures and alt text, and numbering. Explanations are student-facing and free of production notes. | 6.3 |
| 9 | Other findings | Anything the other criteria do not cover. This includes safety and originality (5.5, 5.6), registry and lint results, and whether every command and count in `exams/<exam>/README.md` is true when run or counted. | 5.3–5.6 |

**Overall** is the lowest of the nine scores. You may set it lower for a cross-cutting finding that no single criterion holds, and you must record that finding with the criterion `overall`. Overall is never an average.

## Batch diversity

Once per batch, after all five exams have passed the stage, the same stage scores **cross-exam diversity** out of 100. The batch round names every exam and its `exam_hash`. The score rests on two tables, which you build and put in the report:

1. **LO × exam table of decisions.** One row per LO (79 rows) and one column per exam. Each cell holds, in one line per item, the decision the item asks the student to make, for example "choose the wireless security setting that removes a stated weakness". A row with two cells holding the same decision is a finding, even if the numbers, names or evidence differ.
2. **FRQ matrix.** One row per exam. The columns are device, source kinds in order, point split, the mapping of sources to parts, the password-attack variant, the second attack, the firewall failure mode, the permission task and the Write command. Any column with a repeated value, or two exams with the same split and source mapping, is a finding.

Also record repeated scenario settings, a stimulus trick reused across exams, and an LO that is tested the same way in every exam. Deduct with the same bands. The batch `overall` equals `diversity` unless a batch finding outside diversity lowers it. It is 100 only when diversity is 100 and no batch finding is unresolved.

## Gate semantics

1. **100 only after complete coverage.** Criteria 1, 2, 3, 4 and 6 can reach 100 only when every current item, and the FRQ, has a full solve at its current hash. Criteria 5, 7 and 9 need the whole exam read. Criterion 8 needs every page seen. A criterion at 100 also needs no unresolved finding.
2. **An incomplete review is never approval.** If you run out of time or context, record the findings you have and the scores you fully earned. Leave every other score unset (`null`), which is not 0. Say in the report what you did not cover. An unset score blocks clearance just as a low one does.
3. **Nothing waives a criterion.** A high average, a green `make check`, passing hooks or a passing `apcy council check` do not raise a criterion to 100. Each criterion stands on its own findings.
4. **Verify before you deduct.** Before recording a deduction, open the actual artifact (the record file and line, or the rendered page) and confirm the defect is there in the current build. Cite that location in the finding. A finding you cannot place is withdrawn, not recorded.
5. **A suggested replacement is a candidate.** You may suggest wording, a value or a fix. A suggestion is a candidate change. If the drafter adopts it, it is reviewed like any other change. Adopting it does not close the finding without review, and it exempts nothing from the rules.
6. **Disputes.** A drafter who disagrees with a finding writes an entry in `reviews/<exam>/disputes.md` and sets the finding's status to `disputed`. Each entry has three parts: **Deduction** (the finding id, criterion and points), **Change** (what the drafter changed, or that nothing changed and why), and **Evidence** (file and line, rendered page, rule number, index id). In the next round of the same stage, the reviewer either withdraws the finding or keeps it, with a reason added under the entry. A finding kept after a dispute goes to the orchestrator for a ruling, which is recorded under the entry. A disputed finding is unresolved until then.

## Re-review of changed items

After the first full round, a stage does not restart the whole review when the exam changes (ruling R16). `uv run apcy council next <exam>` names the first stage that is not satisfied and its scope. Usually that is the earliest stage, because its approval was for the old `exam_hash`. Each stage then re-reviews in this order:

1. **Earlier findings.** Restate every open or disputed finding of the stage with its new status, after checking it against the current artifact.
2. **Changed items in full.** Solve every changed or missing item again from the booklet before reading its key, and re-score criteria 1, 2, 3, 4 and 6 for those items. A changed shared stimulus changes every item in its set. A changed FRQ means a full FRQ re-solve.
3. **Whole-exam criteria.** Re-score criteria 5, 7 and 9 for the whole exam whenever the `exam_hash` changed.
4. **Changed pages.** Re-score criterion 8 on the pages whose content changed, as `council next` lists them. If it cannot list them, re-score all pages.

Unchanged items keep their earlier full solve while their hash is unchanged. Any criterion that was not at 100 is scored again.

## Report format

Write one report per round to `reviews/<exam>/<stage>-r<N>.md`, or to `reviews/batch/<stage>-r<N>.md` for the batch. It has these sections, in order.

**1. Header.** Exam, stage, round number, reviewer model, date, `exam_hash`, and scope (`full` or `changed`, with the item ids and pages in scope).

**2. Solve table.** One row per item in scope:

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 7 | exam-2-q07 | 3f9a0c21d4e8 | C | C | yes | agree | — |

The verdict is one of these:

- `agree`: one defensible answer, and it is the key.
- `key-wrong`: one defensible answer, and it is not the key.
- `multiple`: more than one option is defensible.
- `none`: no option is defensible.
- `flawed`: the key is right but the item has a defect under another criterion.

Every verdict other than `agree` cites a finding. Add an FRQ row per part, with your points out of the part's points before and after reading the guidelines.

**3. Scores.** Criteria 1 to 9 and Overall (for the batch: `diversity` and `overall`). Show each score with the finding ids that lowered it. Write `unset` where coverage did not allow a score.

**4. Findings.** One entry per finding:

- **Id:** `<stage>-r<N>-<nn>`, for example `opus-r1-04`, or `batch-<stage>-r<N>-<nn>`. An id belongs to the stage that first recorded it and keeps its number in later rounds.
- **Criterion:** 1 to 9 or `overall`.
- **Severity and deduction.**
- **Location:** item id, record file and line, or page.
- **Rule:** the content rule or blueprint rule broken.
- **Finding:** what is wrong, quoting our own text as needed.
- **Verified:** what you opened to confirm it.
- **Candidate fix** (optional): marked as a candidate.
- **Status:** `open`, `fixed`, `disputed` or `withdrawn`. In a re-review, give the status change and the reason.

**5. Coverage.** What you read in full and what you did not.

**6. Ledger entry.** The round in the review-ledger format: `stage`, `reviewer_model`, `date`, `exam_hash`, `scores`, `covered_items` (`id`, `hash`, `full_solve`, with `frq` for Section II), `findings` (`id`, `status`, `item`, `criterion`, `summary`), and `report`. Add it to `reviews/<exam>/ledger.yaml` and run `uv run apcy council check` (A0.12, #12) until it passes.
