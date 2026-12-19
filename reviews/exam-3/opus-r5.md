# Exam 3 · Opus council review · round 5

## 1. Header

| Field | Value |
|---|---|
| Exam | exam-3 |
| Stage | opus |
| Round | 5 |
| Reviewer model | claude-opus-5-5 |
| Date | 2026-12-20 |
| Commit reviewed | `49a76b86d51a116bf66e1544adbe3e0fce4a4532` (branch `review/opus-r5-3`, from `integrate/53`) |
| exam_hash | `ac8bf098d127fdd6af6d70f05de87d2b9997ffc842b14f8ded36fe840d88959e`. Confirmed three ways: the bundle's `solve-table.yaml`, `build/exam-3/hashes.json` after the container render, and `python tests/test_exam_readme.py exam-3`. |
| frq_hash | `58e39514a8a6c7afedaaa1296134c577770ca3351fc06f8db7c5bf84b57d3f61` (unchanged since Opus round 1) |
| manifest_hash | `9e2d04a35fd4afef8c36a3ffcca1802d85c269ad5e508c995f4f812507b8e3ed` (unchanged) |
| Scope | `changed` (ruling R16): exam-3-q15 and exam-3-q53. Criteria 1–9 and Overall, with 5, 7 and 9 rescored over the whole exam. Criterion 8 covers the changed pages that `council next` lists: Section I pp. 5 and 19, explanations pp. 4 and 13. No pages were removed. `council next` lists no unresolved Opus finding. |

Astra approved this `exam_hash` at 100 in its round 9, the last ledger round before this one, so the stage order holds (P5).

Since my round 4 (`65cbac9`), `reviews/exam-3/hashes-opus-r4.json` and the current `build/exam-3/hashes.json` differ in three keys only: `exam_hash` and the item hashes of exam-3-q15 and exam-3-q53. Under `exams/exam-3`, the diff touches `items/q15.yaml`, `items/q53.yaml`, the README's reading load and hash lines, and `page-proof.md`. In `blueprints/exam-3.yaml`, only slot 53's fingerprint concept changed, to `conditional-trigger-versus-concealed-control`. The same batch also changed Exam 1 (Q24, Q34, Q59 and the FRQ), Exam 4 Q12 and Exam 5 Q32. I read those for collisions below.

Order of work:

1. Fetched `integrate/53`, checked out the commit and ran `make setup`.
2. Rendered exam 3 in the Debian TeX container. Render check: 0 failures.
3. Ran `council next exam-3` and `council bundle exam-3 --stage opus`.
4. Solved Q15 and Q53 from the bundle `section-i.pdf` (pp. 5 and 19, viewed at 150 dpi) and saved `solve-table.yaml`. The saved copy has SHA-256 `314adc42ff0d81f9d30e73ea93065e40ab398e3862aaf7d98763bf2de4189724`.
5. Only then opened `sealed/`, both item records, the diffs, the blueprint, `reviews/batch/astra-r1.md` findings 03 and 07, `astra-r9.md`, my `opus-r4.md` and the ledger.

## 2. Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 15 | `exam-3-q15` | `8600d4b7b9a8` | A | A | yes | agree | - |
| 53 | `exam-3-q53` | `4aaa82f6c8e6` | A | A | yes | agree | - |

I saved this reasoning before opening the key.

**Q15.** All four candidates are inbound TCP 443 to 10.53.7.5, so only the source decides. The four ranges do not overlap, so rule order cannot change any verdict.

- A: 10.53.6.57 lies inside rule 2 (50–69, Allow), away from both endpoints. Allowed.
- B: 10.53.6.74 lies in the gap between 69 and 80. No rule matches, so the stated default denies it.
- C: 10.53.6.126 lies inside rule 1 (110–139, Deny).
- D: 10.53.8.91 has a final number inside rule 4's 80–99, but its third number is 8 and every rule lists 10.53.6 addresses. No rule matches, so it is denied.

A is the only source that yields "allowed". The `firewall.packet-allowed` hook passes under `apcy verify`, and my trace agrees with it.

**Q53.** Deleting scenes when the calendar reaches a preset date is a condition-triggered payload, which is a logic bomb (4.1.B.2). Taking control of much of the operating system while hiding its own files and processes is a rootkit (4.1.B.2). B swaps the two labels. C needs self-propagation, and the stem gives none. D needs reporting of user activity, and the stem gives none. Control plus concealment is the rootkit's defining behaviour in the index. A is the only defensible option.

**FRQ.** Not in scope. Its hash `58e39514a8a6…` is unchanged, so my round-1 score of 14/14 carries over. That score was the same before and after I read the guidelines.

## 3. Scores

| Criterion | Score | Findings that lowered it | Basis |
|---|---|---|---|
| 1 Correctness | 100 | – | Both re-solves agree with the key, and each item has one defensible option. Q15 is `kind: computed` and its hook passes. My hand trace above recomputes it from the printed table. Q53 is `kind: none` and needs judgment, because no recipe can classify malware from prose. Every fact in both stems, option evidence lines and explanations is true. `apcy verify exams/exam-3` gives 15 script-verified and 45 conceptual, with Q15 script-verified and Q53 conceptual. The other 58 items and the FRQ keep full Opus solves at unchanged hashes (P34). |
| 2 Alignment | 100 | – | Q15 traces to 3.4.B and EK 3.4.B.3: the action of a rule applies to inbound traffic that matches the source criterion. The default denial is printed in the stem, so nothing comes from outside the index. The slot is `hard` and the item is fair for it under rule 2.11. It takes four range lookups with no sorted order, an inverse reading from verdict to source, and two different no-match cases (a gap and a wrong third number). Skill 2.C is unchanged from the slot. Q53 traces to 4.1.B and EK 4.1.B.2, which names logic bombs, rootkits, worms and spyware with the behaviours the stem and options use. Skill 1.A (name threats) fits a classification task. `medium` at 60 s is honest for two paired recognitions. Both have `ai_support: none` to match the slot. `blueprint conform --complete` passes over all five exams. |
| 3 Distractors | 100 | – | Q15: each distractor carries one distinct error. B uses `unlisted-gap-between-permits`, C `ignores-action-column` and D `final-number-only`. Each is decidable from the printed table and default. The options are fixed in ascending address order (.6.57 < .6.74 < .6.126 < .8.91), the key sits at planned A, and the options are 49–50 characters long. Q53: the four pairs are parallel. A and D share the first label and A and C share the second, so each clue must be read. B is a pure swap. The options are 48–54 characters and the key is not the unique longest. In both items the misconception tags match the errors. `keys check --complete` passes over all five exams. |
| 4 Novelty | 100 | – | `apcy dupes`: 385 items and 70 FRQ parts, 0 failing, 0 waived, 0 reported and 0 leak candidates. I read `build/dupes.md` and `build/leaks.md`. Both fingerprints describe the items as printed. Cross-exam checks follow under section 4 below. |
| 5 Whole-exam construction | 100 | – | Over all five exams, validate, verify, `blueprint conform --complete`, `keys check --complete`, `blueprint check`, both compile forms and each README test pass. The key string is unchanged from round 4 (both items stay at A). Each letter appears 15 times, and keys check passes. The README's figures (60 questions, 16 in 5 shared sets, 6,132 words, 4,019 s) are reproduced by `test_exam_readme.py`, which leaves 781 s of the 80 minutes. The exam hash `ac8bf098…` in the README matches the build. Difficulty is 16 easy, 29 medium and 15 hard, and the timings, sets and FRQ plan are unchanged. |
| 6 FRQ | 100 | – | The FRQ is unchanged (same `frq_hash`). `apcy frq check exams/exam-3/frq.yaml` passes (5 script-verified, 9 judgment-only), and so does `apcy frq gate`. |
| 7 Diversity | 100 | – | I grouped all 60 records again. There are 59 LOs, with only 4.4.C used twice (Q1 and Q12, different decisions). There are 13 task shapes, 12 evidence kinds, 4 directions and 60 distinct concepts. The only repeated scenario labels are the five planned shared sets. Q15 is the only 3.4.B item. Q39 (local-ACL placement), Q58 (segment firewalls) and FRQ E (direction and service-port tracing) make different firewall decisions, and none of them reconstructs a source from a verdict. Q53 is the only 4.1.B MCQ. FRQ C(i) identifies a Trojan from a disguised preview tool, Q49 traces autorun from removable media, and Q3 (4.1.D) judges limited device damage. No exam-3 item asks for a logic-bomb or rootkit decision. Q53 and Q54 both key A but ask about malware labels and hash properties. I found no formulaic run or key pattern by task. |
| 8 Presentation | 100 | – | Exactly four of the 66 page hashes differ from my round-4 rows: Section I pp. 5 and 19 and explanations pp. 4 and 13. These are the four pages `council next` lists. None was removed. I viewed all four at 150 dpi. On p. 5, Q15's four-row table, its stem and all four options stay together above Q16, with no clipping. On p. 19, Q52 finishes under the "Questions 50–52 continued" heading and Q53 and Q54 stand clearly apart. Explanations p. 4 shows Q15 with answer A, a four-sentence explanation and four evidence lines that match the record. Explanations p. 13 shows Q53 with answer A and text that matches the record. Neither page has production notes. The bundle `section-i.pdf` and `sealed/explanations.pdf` are byte-identical to the build copies. |
| 9 Other | 100 | – | All 35 README commands for Exams 1–5 exit 0 (validate, verify, conform, keys, compile, compile `--check` and the README test). `registry check`, `lint safety` and `lint style` pass, with style warnings only on fixture fx-verify Q02, Q08 and Q09. `apcy guard` fails only on 14 git-ignored PDFs under `build/`, and it passes with `build/` moved aside. Highreed Conservatory, Celgrove Studio and the 10.53.0.0/16 block, which holds 10.53.6.x, 10.53.7.5 and 10.53.8.91, are all in the exam-3 namespace. Both items are introductory and defensive, with no operational detail. `make check` was not run (step 4a). This commit has no published statuses yet, and the orchestrator runs the full local gate before merge. |
| **Overall** | **100** | – | Lowest of criteria 1–9. |

## 4. Findings

### Restated earlier findings (P30)

`council next` lists no open or disputed Opus finding. `opus-r1-01`, `opus-r1-02` and `opus-r2-01` stay fixed.

### The two batch findings behind this change

I read these after saving my solves. Their status in the batch ledger is for the batch review to set. My judgment on the exam-3 content follows.

- **batch-astra-r1-03 (Exam 2 Q54 and Exam 3 Q15): the repeated decision is gone.** Exam 2 Q54 still needs precedence across overlapping, nested ranges, and its key .23 sits at an inclusive endpoint. The new Q15 has disjoint ranges, so row order is irrelevant. Its key (.57) lies inside rule 2, 7 from one endpoint and 12 from the other, and no option sits on any range endpoint. The three rejections are a gap, an explicit deny and a wrong third number. Picking the endpoint of an allow range no longer solves either item the same way. Exam 1 Q33 (outbound service by port), Exam 4 Q38 (3.4.D, writing a contiguous source range) and Exam 5 Q30 (an unreachable rule) all make different decisions.
- **batch-astra-r1-07 (Exam 1 E(i) and Exam 3 Q53): the repeated decision is gone.** Q53 no longer mentions encryption, payment or a key. A repository-wide search of all five exams' items, FRQs and stimuli finds "rootkit" and "logic bomb" only in exam-3 Q53, so neither classification repeats anywhere. The nearest neighbour is Exam 5 Q05, where hidden remote control appears in a log. There the student locates the row that proves a Trojan's disguised arrival, which differs from Q53's behaviour-to-label pairing in task shape (locate, not compare), evidence (log line, not scenario fact) and direction (inverse, not forward).

The other items changed in this batch (Exam 1 Q24, Q34, Q59 and FRQ, Exam 4 Q12 and Exam 5 Q32) sit on 3.5.E, 3.4.D, 4.4.D and 5.6.B. None makes a 3.4.B or 4.1.B decision, so neither new item collides with them.

### New findings

None.

### Observations considered and not recorded

- Q53's second program, "takes control of much of a workstation's operating system while hiding its own files and processes", stays close to the indexed paraphrase of 4.1.B.2, and its explanation repeats that paraphrase. Rule 5.7 forbids close paraphrase of course-description prose. The certified index paraphrase is the project's own wording, and the item adds the scenario detail (files and processes, hidden from the administrators). I cannot place a 5.7 defect without the source, which a clean-room review may not open (P16). Echoing index phrasing in explanations is also bank-wide practice; for example, Exam 5 Q05 echoes the index wording for trojans. Not recorded.
- Q15's sentence "The ranges include both endpoints" no longer decides any option, because no candidate sits on an endpoint. It is still accurate and gives nothing away, so I did not record it.
- The Q53 stem asks "Which comparison identifies the threats", but each option names two labels rather than comparing them. This wording is unchanged from earlier approved rounds and does not affect the answer, so I did not record it.

## 5. Coverage

### Pages

| Document | Pages | How |
|---|---|---|
| section-i.pdf | 5, 19 | Rasterized with `pdftoppm -r 150` and viewed before the key was opened. Text read with `pdftotext -layout`. Q15 and Q53 were solved from these pages. |
| explanations.pdf (sealed) | 4, 13 | Rasterized at 150 dpi and viewed after the solves were saved. |
| All seven documents (66 pages) | other 62 | Not re-inspected. Each SHA-256 in `build/exam-3/pdf/pages.json` equals the matching row of my round-4 ledger entry. |

### Records and files read

- Before the solves: the bundle `section-i.pdf` pp. 5 and 19 only.
- After the solves: `exams/exam-3/items/q15.yaml` and `q53.yaml`; `git diff` from `65cbac9` of `exams/`, `blueprints/`, `tests/` and the README; slot 53 of `blueprints/exam-3.yaml`; 3.4.B and 4.1.B in `specs/framework/unit-3.yaml` and `unit-4.yaml`; skills 1.A and 2.C; content rules 1.x, 2.11, 3.x and 5.x; the exam-3 namespace in `registry/scenarios.yaml`; all 60 exam-3 records (fingerprint, LO, scenario, key and difficulty fields); Exam 1 Q24, Q33, Q34 and Q59; Exam 2 Q54; Exam 4 Q12 and Q38; Exam 5 Q05, Q30 and Q32; `reviews/batch/astra-r1.md` findings 03 and 07, plus its LO rows for 3.4.B and 4.1.B; `reviews/exam-3/astra-r9.md`, `opus-r4.md` and the ledger.
- I did not open the CED, scratchpad discovery files, `bluebook-refs/`, `clones/` or `audits/`. I read no Fable report.

### Commands run at this commit

| Command | Result |
|---|---|
| `make setup` | ok |
| `sh render-container.sh . 3` (compile and render in the container) | render check: 0 failures |
| `apcy council next exam-3` | stage opus; changed scope q15 and q53; criterion 8 pages section-i 5 and 19 and explanations 4 and 13, none removed; no unresolved findings |
| `apcy council bundle exam-3 --stage opus` | ok |
| README commands for each of exams 1–5: `validate`, `verify`, `blueprint conform --complete`, `keys check --complete`, `compile`, `compile --check`, `python tests/test_exam_readme.py exam-N` | all 35 exit 0. Host compile left `build/exam-3/hashes.json` and `pages.json` byte-identical to the container output. |
| `apcy validate` and `apcy verify` over all five exams | ok; 83 script-verified and 217 conceptual (exam 3: 15 and 45) |
| `apcy keys check --complete` and `apcy blueprint conform --complete` over all five exams | ok (5 exams) |
| `apcy dupes` | 385 items, 70 FRQ parts; 0 failing, 0 waived, 0 reported, 0 leak candidates |
| `apcy blueprint check` | ok (5 blueprints) |
| `apcy frq check exams/exam-3/frq.yaml`; `apcy frq gate` | pass |
| `apcy registry check`, `apcy lint safety`, `apcy lint style` | pass (style warnings only on fixtures) |
| `pytest -q tests/test_exam_readme.py` | 7 passed |
| `apcy guard` | Fails only on 14 git-ignored `build/` PDFs. With `build/` moved aside: passed. |
| `make check` | Not run (step 4a). No published statuses on `49a76b8` yet; the orchestrator runs the full local gate before merge. |

### Not covered

- I did not run `make check` myself (step 4a), and no verified status is published on `49a76b8` yet.
- I did not re-solve the 58 unchanged items or the FRQ. Their earlier full Opus solves carry over at unchanged hashes (P34).
- I did not re-view the 62 unchanged pages. Their hashes equal my round-4 rows.
- I did not set any batch finding's status. That belongs to the batch round.

## 6. Ledger entry

Appended to `reviews/exam-3/ledger.yaml`:

```yaml
- stage: opus
  reviewer_model: claude-opus-5-5
  date: '2026-12-20'
  exam_hash: ac8bf098d127fdd6af6d70f05de87d2b9997ffc842b14f8ded36fe840d88959e
  scores: {'1': 100, '2': 100, '3': 100, '4': 100, '5': 100, '6': 100, '7': 100, '8': 100, '9': 100, overall: 100}
  covered_items:
    - {id: exam-3-q15, hash: 8600d4b7b9a87c7b1fc40d056098147364a9b55d398f9307acf85d30504ed6b8, full_solve: true}
    - {id: exam-3-q53, hash: 4aaa82f6c8e6dbf8851cb46f9b71c763ca9515c3f5c33fa789c055264f07dc4b, full_solve: true}
  findings: []
  report: reviews/exam-3/opus-r5.md
  pages: [66 rows from build/exam-3/pdf/pages.json]
```

The hashes file is `reviews/exam-3/hashes-opus-r5.json`, copied from `build/exam-3/hashes.json`.
