# Practice Exam 5: Fable review, round 2

## Header

| Field | Value |
|---|---|
| Exam | `exam-5` |
| Stage | `fable` |
| Round | 2, changed-item re-review under ruling R16 |
| Reviewer model | `claude-fable-5-2` |
| Date | 2026-12-20 |
| Commit reviewed | `c329b924a6684ea00fd79c07ed4c794157375650` (from `integrate/r5`), checked out as `review/fable-r2-5` |
| `exam_hash` | `ee0139213da648f71f4d28f7dcb7c0840f4abbaf1de94d8070b4a8ca053cabbd` |
| `manifest_hash` | `0667c3880adde0db23bcdb06a3c0866b85389f8dcb0bbf28dae6f78da49e2893` (unchanged since round 1) |
| `frq_hash` | `73d6d47bc6edef66d63e0ae2e1e34a5ae034b5f4112a6fe2ace470e7b5bb94a1` (unchanged since round 1) |
| Scope | `changed`. Item: `exam-5-q60`. Criteria 1 to 9 and Overall. Criterion 8: all 68 pages of the seven documents, because my round 1 score for it was below 100. No pages removed |

I compiled and rendered the exam in the Debian TeX container. Every check passed and the run ended with `render check: 0 failure(s)`. `uv run apcy council next exam-5` then reported stage `fable`, scope `changed`, item `exam-5-q60`, all ten criteria, criterion 8 scope `all` with 68 pages, and this `exam_hash`. The bundle in `build/review-bundle/exam-5/fable/` carries the same hash.

### Order of work

1. Built the bundle with `council bundle exam-5 --stage fable`.
2. Solved Q60 from the bundle's `section-i.pdf` page 21 alone and saved the answer, reasoning and evidence in `solve-table.yaml`.
3. Only then opened `sealed/`, `items/q60.yaml`, the ledger, my round 1 report and the record diff since my round 1 commit (`a794e7d`).
4. Formed my own view of every page and criterion before I looked at how the Astra round 6 and Opus round 3 reports described the Q60 change. I take none of their solves or scores as mine.

### What changed since round 1

The diff of `exams/exam-5` from `a794e7d` to `c329b92` has four parts.

| File | Change |
|---|---|
| `items/q60.yaml` | `option_evidence.B` now reads "Benno Yu asked to edit, not read, and rule 2 covers students." It used to begin "The stem says byu asked to edit". Nothing else in the record changed |
| `layout.yaml` | `break_before: [37, 41]` became `break_before: [41]` |
| `page-proof.md` | A paragraph records the layout change and marks the three image hashes below it as belonging to the historical proof |
| `README.md` | The exam hash row |

Comparing `build/exam-5/hashes.json` with `hashes-fable-r1.json`, only `exam-5-q60` and the `exam_hash` differ. The other 59 item hashes, the FRQ hash and the manifest hash are the same. Comparing `build/exam-5/pdf/pages.json` with my round 1 ledger rows, three page hashes differ: `section-i.pdf` pages 13 and 14 and `explanations.pdf` page 16. My render reproduces all 68 page hashes that the Astra round 6 and Opus round 3 ledger rows record.

## Solve table

The row is a full solve from the booklet, saved before the key was opened.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 60 | `exam-5-q60` | `a850e4c9c4ac` | D | D | yes | agree | - |

**Q60 working.** Benno Yu (`byu`) is an instructor who asks to edit `steps.pdf` at 19:30 on a Tuesday. Rule 1 matches the subject and the operation, but 19:30 is outside its Monday to Friday, 08:00 to 18:00 condition, so rule 1 does not decide. Rule 2 is for students and for read, so it does not match. Rule 3 matches any subject and any operation "otherwise" and denies. The accurate record names `byu` as subject, `steps.pdf` as object, edit as operation, and rule 3 with the rule 1 hours as the reason. That is D.

I tried to defend each other option. A swaps subject and object. B records read and cites rule 2 class times, and neither fits an instructor's edit request. C says the instructor role lacks the edit right, but rule 1 gives instructors that right inside its hours. None is defensible, there is no tie, and nothing needed is missing.

The other 59 items and the FRQ keep their round 1 full solves under P34, because their hashes are unchanged. Their round 1 results stand: 60 of 60 answers equal to the key, and 14 of 14 FRQ points before and after the guidelines. I checked again that the 60 answers in my round 1 table equal the `key` fields of the 60 item files and the two pages of `answer-key.pdf` at this build.

`apcy verify exams/exam-5` lists Q60 as conceptual (`kind: none`). That is right. The key turns on what the words subject, object and operation mean in an access record, which no hook computes. I traced the three rules by hand above.

## Scores

| Criterion | Score | Findings that lowered it |
|---|---|---|
| 1 Item correctness | 100 | - |
| 2 Framework alignment and calibration | 100 | - |
| 3 Distractor quality and answer spotting | 100 | - |
| 4 Novelty and leakage | 100 | - |
| 5 Whole-exam construction | 100 | - |
| 6 FRQ and scoring guidelines | 100 | - |
| 7 Diversity inside the exam | 100 | - |
| 8 Presentation | 100 | - (`fable-r1-01` is fixed) |
| 9 Other findings | 100 | - |
| Overall | 100 | lowest of 1 to 9 |

### What each score rests on

**1.** Q60 has one defensible answer, D, and it is the key. The stem, table, options and key are unchanged from round 1. The new `option_evidence.B` line is true: the request was to edit, and rule 2's subject is students. The printed explanation on `explanations.pdf` page 16 agrees with the record and with my working. The other 59 items and the FRQ are unchanged and keep their round 1 solves.

**2.** Q60 still maps to LO 5.2.C with EKs 5.2.C.1 and 5.2.C.3, skill 2.D, no AI support, medium difficulty and 71 estimated seconds. I checked those against `specs/framework/unit-5.yaml` and `skills.yaml` in round 1, and none of those fields changed. `blueprint conform --complete` passes for this exam alone and for all five exams.

**3.** The four Q60 options are unchanged. They are parallel log-style records of nearly equal length, and the key is not the longest. `runner_up` is null and `judgment` is false, which fits an item whose three distractors each fail on a different field. The three `misconception_tags` (subject and object swapped, operation misrecorded, condition failure blamed on the role) match options A, B and C. All four `option_evidence` lines are true and specific. `keys check --complete` passes, each letter is keyed 15 times, and the longest key run is 3.

**4.** `uv run apcy dupes` over 385 items and 70 FRQ parts reported 0 failing, 0 waived, 0 reported pairs and 0 leak candidates. I read `build/dupes.md` and `build/leaks.md`. The Q60 change touches no stem, stimulus or option, so no leakage pair changes. `steps.pdf` also names files in Q44 and Q59, as in round 1. Neither question gives away Q60's answer, and Q60 gives away neither of theirs. `fingerprint` and `novelty` are unchanged and still describe the item.

**5.** I recounted from the 60 item files: units 6 / 10 / 14 / 14 / 16, skill categories 20 / 22 / 18, the twelve skill counts and 24 topic counts in the README, 16 items in 5 sets, 15 easy / 29 medium / 16 hard with the hard items spread 4 / 4 / 3 / 5 across quarters, the first eight items easy or medium, four AI-supported items, and 4,065 estimated seconds. All match the README. Section I prints "60 questions / 80 minutes" and Section II prints "6 sources / 50 minutes", which agree with `specs/exam-format.md`. The README still states the R6 design assumptions and that timing is untested with students. The layout change adds no page: Section I still has 21.

**6.** The FRQ hash is unchanged, so my round 1 full solve stands at 14 of 14. `frq check` passes with 2 script-verified and 12 judgment-only parts, and `frq gate` passes. I read all 19 Section II pages and all 8 scoring-guideline pages again at this build and their content is as it was.

**7.** No decision, stem or option set changed, so the round 1 grouping stands. I read the whole of Section I again page by page for this round and found no repeated decision or formulaic run that I missed before. All 60 LOs are distinct.

**8.** All 68 pages seen (see Coverage), with no defect.

- `section-i.pdf` page 13 now holds the four excerpts and Q35 to Q38 together, with no continuation footer. A student can answer Q37 from "Existing account review" and Q38 from "Two notices" without turning the leaf. This is the fix `fable-r1-01` asked for.
- Page 14 starts at Q39 with no "continued" header and holds Q39 and Q40.
- `explanations.pdf` page 16 prints the new Q60 option B line. It no longer uses the item-writing word "stem", so it speaks to the student in the item's own terms (rule 6.5). It agrees with the record.
- I searched the rendered explanations and scoring guidelines and the item files for the same class of wording. No explanation or option line in the exam uses "stem", and none uses a word from `registry/production-words.txt`.
- On the other 65 pages nothing is clipped, misnumbered, mislabelled or illegible. Log continuation arrows, row labels, the four figures, the three set headers, the "Questions 49–51 continue" footer and "continued" header on pages 18 and 19, the answer sheet's 60 rows, the 14 response pages and the worksheet arithmetic (37 / 60 and 9 / 14 give 62.45%) are right.

**9.** Commands run at this commit:

| Command | Result |
|---|---|
| `sh render-container.sh <worktree> 5` (compile and render in the TeX container) | every check PASS, `render check: 0 failure(s)` |
| `uv run apcy validate exams/exam-5` | ok, exit 0 |
| `uv run apcy verify exams/exam-5` | ok, 22 script-verified and 38 conceptual |
| `uv run apcy blueprint conform --complete exams/exam-5` | ok. Also ok for all five exams together |
| `uv run apcy keys check --complete exams/exam-5` | ok. Also ok for all five exams together |
| `uv run apcy compile exams/exam-5` and `compile exams/exam-5 --check` | ok. `hashes.json` and `pages.json` are byte-identical before and after |
| `uv run python tests/test_exam_readme.py exam-5` and `uv run pytest -q tests/test_exam_readme.py` | exit 0 and 7 passed, so the README's counts and hashes match the files |
| `uv run apcy dupes` | 0 failing, 0 waived, 0 reported, 0 leak candidates |
| `uv run apcy blueprint check` | ok, 5 blueprints |
| `uv run apcy frq check exams/exam-5/frq.yaml`, `uv run apcy frq gate` | pass |
| `uv run apcy registry check`, `lint safety`, `lint style` | pass. The style warnings concern test fixtures only |
| `uv run apcy guard` | exit 1 in my worktree, only for the PDFs my own render and bundle wrote under the ignored `build/` directory. No tracked file is flagged |
| `make setup && make check` | not run, as step 4a of the brief directs. verified-content/guard published on `c329b92` stand in for them |
| `TARGET=exam EXAM=exam-5 bash .github/qualify-pdf.sh` | not run: it needs ENV-PDF with an `/out` mount. The container render above built and checked the same seven documents |
| `uv run python tests/test_exam_readme.py --write exam-5` | not run: it rewrites the README and is for use after edits |

`page-proof.md` now says plainly that its three image hashes belong to the historical proof at `99ed1e2` and points to `build/exam-5/pdf/pages.json` for current hashes. The README points readers to the council reports for page checks on later revisions. So no document advertises a stale hash as current. Fictional identifiers, address ranges, defensive framing and the separation of student booklets from sealed documents are unchanged and in order.

## Findings

### `fable-r1-01` (restated from round 1)

| Field | Value |
|---|---|
| Criterion | 8 |
| Severity and deduction | Minor, 1 in round 1. Now 0 |
| Location | `section-i.pdf` pages 13 and 14 (Q37 and Q38 of the set Q35 to Q38); `exams/exam-5/layout.yaml` |
| Rule | Review brief C8 (check breaks) |
| Status | **fixed** (was open) |

**Round 1 finding.** A forced break before Q37 put Q37 and Q38 overleaf from their excerpts while about a third of page 13 stayed blank.

**Change.** `layout.yaml` now has `break_before: [41]`. This is the candidate fix I suggested, so I reviewed it like any other change (P18).

**Verified by.** I opened `layout.yaml` and pages 13 and 14 of this build at 150 dpi. Page 13 carries the four excerpts and Q35 to Q38 with no continuation footer. Page 14 starts at Q39 with no "continued" header. The booklet still has 21 pages, every render check passes, and no other Section I page hash changed. The false "continued" header that the break was first added to prevent does not appear.

### New findings

None.

### Observations with no deduction

- The remaining break before Q41 now leaves the lower part of page 14 blank after Q40, and page 15 holds Q41 and Q42 alone. No question is separated from a source it needs, so a student loses nothing. Dropping the break would probably save one sheet in print.
- Q4's option C evidence reads "The scenario says testing also speeds up for asymmetric keys." "Scenario" is an ordinary word a student understands, unlike "stem", so I do not class it with the wording fixed in Q60.
- The round 1 observations still hold and still carry no deduction: Q58 and Q60 print their options without closing periods, uniformly within each item, and the Q60 explanation refers to options by letter.

## Coverage

Read in full for this round: Q60 in the rendered booklet, `items/q60.yaml`, `layout.yaml`, `page-proof.md`, `README.md`, the record diff since `a794e7d`, `build/dupes.md`, `build/leaks.md`, and every page below.

| Document | Pages | How seen |
|---|---|---|
| `section-i.pdf` | 1–21 of 21 | each page singly at 150 dpi |
| `section-ii.pdf` | 1–19 of 19 | pages 1–5 singly at 150 dpi; response pages 6–19 on two-up sheets built from the 150 dpi images, with each page's text also read |
| `answer-sheet.pdf` | 1 of 1 | singly at 150 dpi |
| `answer-key.pdf` | 1–2 of 2 | each page singly at 150 dpi, and the 60 keys compared with the item files |
| `explanations.pdf` | 1–16 of 16 | each page singly at 150 dpi |
| `scoring-guidelines.pdf` | 1–8 of 8 | each page singly at 150 dpi |
| `score-worksheet.pdf` | 1 of 1 | singly at 150 dpi |

All 68 pages match the rows of `build/exam-5/pdf/pages.json` recorded in the ledger. The three pages whose content changed since round 1 are `section-i.pdf` pages 13 and 14 and `explanations.pdf` page 16. No page was removed.

Carried over from round 1 under P34, not re-solved: the 59 items other than Q60 and the FRQ, all at unchanged hashes.

Not covered: `make setup` and `make check` (step 4a), a physical print trial, and the batch criteria, which belong to the batch review.

## Ledger entry

Appended to `reviews/exam-5/ledger.yaml` as one round. The 68 `pages` rows are in the ledger, and the build's hashes are in `reviews/exam-5/hashes-fable-r2.json`.

```yaml
- stage: fable
  reviewer_model: claude-fable-5-2
  date: 2026-12-20
  exam_hash: ee0139213da648f71f4d28f7dcb7c0840f4abbaf1de94d8070b4a8ca053cabbd
  scores:
    "1": 100
    "2": 100
    "3": 100
    "4": 100
    "5": 100
    "6": 100
    "7": 100
    "8": 100
    "9": 100
    overall: 100
  covered_items:
    - {id: exam-5-q60, hash: a850e4c9c4ac2ad6b33abcca5618b19eeb1607fc5a099b401208bb5bb5695897, full_solve: true}
  findings:
    - {id: fable-r1-01, status: fixed, item: "exam-5-q37, exam-5-q38", criterion: "8", summary: "The forced break before Q37 is gone (break_before [41]); Q35 to Q38 now sit with their excerpts on Section I page 13 and page 14 starts at Q39 with no continued header."}
  report: reviews/exam-5/fable-r2.md
  pages: the 68 rows of build/exam-5/pdf/pages.json
```
