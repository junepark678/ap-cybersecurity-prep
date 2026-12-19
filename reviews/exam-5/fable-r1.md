# Practice Exam 5: Fable review, round 1

## Header

| Field | Value |
|---|---|
| Exam | `exam-5` |
| Stage | `fable` |
| Round | 1 |
| Reviewer model | `claude-fable-5-2` |
| Date | 2026-12-20 |
| Commit reviewed | `a794e7d6b01e2c20678de4eee49198b777b6c8cf` |
| `exam_hash` | `535cc9133b3ff28a26646e3ff1caa1349c6ab244c3eac8244df186982e999332` |
| `manifest_hash` | `0667c3880adde0db23bcdb06a3c0866b85389f8dcb0bbf28dae6f78da49e2893` |
| `frq_hash` | `73d6d47bc6edef66d63e0ae2e1e34a5ae034b5f4112a6fe2ace470e7b5bb94a1` |
| Scope | `full`: all 60 Section I items, the FRQ with all 14 parts, criteria 1 to 9 and Overall, all 68 pages of the seven documents |

Before this round was appended, `uv run apcy council next exam-5` reported stage `fable`, scope `full`, 61 items, criterion 8 over all 68 pages, no unresolved findings and this `exam_hash`. The bundle in `build/review-bundle/exam-5/fable/` carries the same hash.

I solved every item and every FRQ part from `section-i.pdf` and `section-ii.pdf` and saved `solve-table.yaml` and my written FRQ responses before opening anything under `sealed/`. I did not read the Astra or Opus reports or solves before my scores were written down here.

## Solve table

Every row is a full solve from the booklet. All 60 of my answers equal the key.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 1 | `exam-5-q01` | `0253b98122bc` | D | D | yes | agree | - |
| 2 | `exam-5-q02` | `451b0415a3f9` | B | B | yes | agree | - |
| 3 | `exam-5-q03` | `1e33da8e0135` | C | C | yes | agree | - |
| 4 | `exam-5-q04` | `df25bdf10fad` | B | B | yes | agree | - |
| 5 | `exam-5-q05` | `4747c57f25c8` | B | B | yes | agree | - |
| 6 | `exam-5-q06` | `c633da5fa577` | C | C | yes | agree | - |
| 7 | `exam-5-q07` | `8636a042e22d` | D | D | yes | agree | - |
| 8 | `exam-5-q08` | `cb5c07c003a0` | B | B | yes | agree | - |
| 9 | `exam-5-q09` | `c7ba1f68e2fe` | B | B | yes | agree | - |
| 10 | `exam-5-q10` | `5718b905642c` | C | C | yes | agree | - |
| 11 | `exam-5-q11` | `952f5fde3f25` | A | A | yes | agree | - |
| 12 | `exam-5-q12` | `9db5e74f9a90` | A | A | yes | agree | - |
| 13 | `exam-5-q13` | `1492cecfe612` | D | D | yes | agree | - |
| 14 | `exam-5-q14` | `db4f7caf0319` | D | D | yes | agree | - |
| 15 | `exam-5-q15` | `2400f32b67d3` | C | C | yes | agree | - |
| 16 | `exam-5-q16` | `97248a6316a4` | A | A | yes | agree | - |
| 17 | `exam-5-q17` | `504186819d74` | D | D | yes | agree | - |
| 18 | `exam-5-q18` | `47c5f5972997` | B | B | yes | agree | - |
| 19 | `exam-5-q19` | `81ce98606364` | D | D | yes | agree | - |
| 20 | `exam-5-q20` | `3a9aa2d14d68` | C | C | yes | agree | - |
| 21 | `exam-5-q21` | `96e037e22cf2` | D | D | yes | agree | - |
| 22 | `exam-5-q22` | `bf3f1b0c6b26` | D | D | yes | agree | - |
| 23 | `exam-5-q23` | `206b2b536541` | A | A | yes | agree | - |
| 24 | `exam-5-q24` | `e7b8f491f75a` | B | B | yes | agree | - |
| 25 | `exam-5-q25` | `28a436744c41` | A | A | yes | agree | - |
| 26 | `exam-5-q26` | `bc087389a197` | C | C | yes | agree | - |
| 27 | `exam-5-q27` | `15ea0b813f80` | D | D | yes | agree | - |
| 28 | `exam-5-q28` | `924cda7a4152` | C | C | yes | agree | - |
| 29 | `exam-5-q29` | `e66d53140a3c` | A | A | yes | agree | - |
| 30 | `exam-5-q30` | `c3b41e3715f7` | A | A | yes | agree | - |
| 31 | `exam-5-q31` | `a138b54339f8` | A | A | yes | agree | - |
| 32 | `exam-5-q32` | `7b3486468ff3` | C | C | yes | agree | - |
| 33 | `exam-5-q33` | `a04956168f8a` | B | B | yes | agree | - |
| 34 | `exam-5-q34` | `5312677225d2` | D | D | yes | agree | - |
| 35 | `exam-5-q35` | `373dfe6f549f` | D | D | yes | agree | - |
| 36 | `exam-5-q36` | `6a7929b8f24a` | C | C | yes | agree | - |
| 37 | `exam-5-q37` | `ac038dabf12d` | A | A | yes | agree | fable-r1-01 |
| 38 | `exam-5-q38` | `08f579d2eb40` | A | A | yes | agree | fable-r1-01 |
| 39 | `exam-5-q39` | `fb0671fdb615` | D | D | yes | agree | - |
| 40 | `exam-5-q40` | `a7592d4b3e94` | A | A | yes | agree | - |
| 41 | `exam-5-q41` | `98e52ffd8812` | C | C | yes | agree | - |
| 42 | `exam-5-q42` | `17635fcb3095` | B | B | yes | agree | - |
| 43 | `exam-5-q43` | `d07f92677ff0` | C | C | yes | agree | - |
| 44 | `exam-5-q44` | `9f3e0be4342a` | C | C | yes | agree | - |
| 45 | `exam-5-q45` | `a969261769d9` | B | B | yes | agree | - |
| 46 | `exam-5-q46` | `c41f258b6237` | C | C | yes | agree | - |
| 47 | `exam-5-q47` | `64af270bcf23` | D | D | yes | agree | - |
| 48 | `exam-5-q48` | `332091d9a86d` | B | B | yes | agree | - |
| 49 | `exam-5-q49` | `ed88784811f4` | C | C | yes | agree | - |
| 50 | `exam-5-q50` | `7ec91eb08350` | A | A | yes | agree | - |
| 51 | `exam-5-q51` | `453025886388` | B | B | yes | agree | - |
| 52 | `exam-5-q52` | `33672d9f0b2a` | B | B | yes | agree | - |
| 53 | `exam-5-q53` | `6bc842859d04` | A | A | yes | agree | - |
| 54 | `exam-5-q54` | `242c3a44e66a` | A | A | yes | agree | - |
| 55 | `exam-5-q55` | `2b627d0670e3` | D | D | yes | agree | - |
| 56 | `exam-5-q56` | `1105746be418` | B | B | yes | agree | - |
| 57 | `exam-5-q57` | `bf1e029ca999` | C | C | yes | agree | - |
| 58 | `exam-5-q58` | `e5725287cf8a` | B | B | yes | agree | - |
| 59 | `exam-5-q59` | `f167dfb69f52` | A | A | yes | agree | - |
| 60 | `exam-5-q60` | `f5df6c8f89f8` | D | D | yes | agree | - |

### FRQ (`frq`, hash `73d6d47bc6ed`)

I wrote all 14 responses before opening the scoring guidelines. "Before" is the credit I expected from the prompt alone. "After" is my score against the published criteria.

| Part | Points before | Points after | Verdict | My response in brief | Findings |
|---|---|---|---|---|---|
| A(i) | 1 / 1 | 1 / 1 | agree | SQL injection attempt, named from the suffix pattern in S2 rows 3–6 | - |
| A(ii) | 1 / 1 | 1 / 1 | agree | single quote (S2 row 3) and two hyphens (row 4), both after the complete five-digit number of S1 row 2 | - |
| A(iii) | 1 / 1 | 1 / 1 | agree | live alert on a second suffix rejection within five minutes; fires at 10:42:31, before 10:45:54 and 10:49:12 | - |
| A(iv) | 1 / 1 | 1 / 1 | agree | the S2 row 4 rejection kept the text out of the query; the S1 row 3 login still cannot delete rows or read prices | - |
| B(i) | 1 / 1 | 1 / 1 | agree | rainbow table; the November 21 digest file predates the November 30 copy and supplied the five matches | - |
| B(ii) | 1 / 1 | 1 / 1 | agree | all eight reset before access returns; three unmatched digests were copied too; November 15 plus 90 days is February 13 | - |
| B(iii) | 1 / 1 | 1 / 1 | agree | different digests, because each account salt changes the hashed input | - |
| C(i) | 1 / 1 | 1 / 1 | agree | rule 5 denies; rule 1 source, rules 2 and 4 ports, rule 3 protocol each fail for TCP 8443 from 10.55.4.21 | - |
| C(ii) | 1 / 1 | 1 / 1 | agree | Allow 10.55.4.21 to 10.55.2.10, TCP 8443, inbound, before rule 5 | - |
| D(i) | 1 / 1 | 1 / 1 | agree | no; the stock group has r-- and needs write (S1 row 7, S4 row 1) | - |
| D(ii) | 1 / 1 | 1 / 1 | agree | `chmod 660 orders.csv` | - |
| D(iii) | 1 / 1 | 1 / 1 | agree | stockclerk is neither owner nor in stock, so the others class applies and stays --- | - |
| E(i) | 1 / 1 | 1 / 1 | agree | role-based access control; operations follow the assigned job profile | - |
| E(ii) | 1 / 1 | 1 / 1 | agree | auditor to stock lead adds corrections; file rights unchanged because bayops stays on the stock roster | - |
| Total | 14 / 14 | 14 / 14 | | | |

### Recomputed items (P12)

I recomputed every computable item by hand or with a short script of my own, without the repository's verify hooks: Q1, Q7, Q8, Q11, Q12, Q16, Q26, Q28, Q29, Q30, Q33, Q40, Q41, Q43, Q44, Q45, Q46, Q50, Q51, Q54, Q55, Q59, and FRQ C(i) (first match is rule 5) and D(ii) (`rw-r-----` becomes `rw-rw----`, mode 660). Every result matched the key and the explanation. I also rechecked the arithmetic the explanations print (Q14: 310 against 45 + 60 + 3; Q29: 6 bytes over; Q32: six minutes; Q33: $2,400; Q44: 55 and 40 minutes; Q54: 55 against 50; Q55: $24 and $36; B(ii): 25 days, February).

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
| 8 Presentation | 99 | `fable-r1-01` (1) |
| 9 Other findings | 100 | - |
| Overall | 99 | lowest of 1 to 9 |

### What each score rests on

**1.** All 60 keys reproduced from the booklet alone. For each item I tried to defend every distractor and found none defensible. The closest call was Q16 option C (the lobby window), which fails because the guard there cannot see who passed once the opaque outer door shuts. All 16 explanation pages agree with the records and with my working.

**2.** I checked every item's LO, EK, skill, AI-support flag and difficulty against `specs/framework/unit-1..5.yaml`, `skills.yaml`, `scope-boundaries.md` and `calibration.yaml`. All 60 LOs are distinct and every key rests on indexed knowledge. The two EKs the index marks as named-only (Q34, Q42) are tested at recognition. Four items use AI support (Q18, Q27, Q32, Q58), inside the 3 to 6 band.

**3.** No option is given away by length, grammar or a stem cue. The key is the single longest option in 3 items and the single shortest in 9. The longest key run is 3 (Q29 to Q31), and each letter is keyed 15 times.

**4.** `uv run apcy dupes` over 385 items and 70 FRQ parts reported 0 failing, 0 waived, 0 reported pairs and 0 leak candidates. I read `build/dupes.md` and `build/leaks.md`. I compared every item and the FRQ with the avoid lists in `calibration.yaml`. The nearest pair (Q47 and the physical risk tier entry) differs in task shape and evidence.

**5.** Recounted from the item files: units 6 / 10 / 14 / 14 / 16, skill categories 20 / 22 / 18, 16 items in 5 sets, difficulty 15 easy / 29 medium / 16 hard with the hard items spread 4 / 4 / 3 / 5 across quarters and the first eight items easy or medium, estimated time 4,065 seconds. `blueprint conform --complete` and `keys check --complete` pass for this exam alone and with all five exams.

**6.** The 4 / 3 / 2 / 3 / 2 split matches the blueprint plan. Every part asks for what its criterion credits, each part can be scored without an earlier answer, and each criterion's sample responses and cited rows match sources S1 to S6. `frq check` passes with 2 script-verified and 12 judgment-only parts.

**7.** Settings, organizations, artifact types and task shapes vary across the form. The README stimulus mix (5 command output, 9 configuration tables, 4 figures, 14 logs, 8 messages or documents, 20 stem-only) matches the files.

**8.** All 68 pages seen (see Coverage). One layout blemish, `fable-r1-01`. Nothing else is clipped, misnumbered, mislabelled or illegible. Log continuation arrows, row labels, figure labels, the answer sheet's 60 rows, the response pages and the worksheet arithmetic (37 / 60 and 9 / 14 give 62.45%) are right.

**9.** Commands run at this commit, each exit 0 unless noted:

| Command | Result |
|---|---|
| `sh render-container.sh <worktree> 5` (compile and render in the TeX container) | every check PASS, `render check: 0 failure(s)` |
| `uv run apcy compile exams/exam-5` and `compile --check` | ok, `hashes.json` unchanged |
| `uv run apcy validate exams/exam-5` | ok |
| `uv run apcy verify exams/exam-5` | ok, 22 script-verified and 38 conceptual |
| `uv run apcy blueprint conform --complete` | ok for exam-5 and for all five exams |
| `uv run apcy blueprint check` | ok, 5 blueprints |
| `uv run apcy keys check --complete` | ok for exam-5 and for all five exams |
| `uv run apcy frq check exams/exam-5/frq.yaml`, `uv run apcy frq gate` | pass |
| `uv run apcy dupes` | 0 failing, 0 leak candidates |
| `uv run apcy registry check`, `lint safety`, `lint style` | pass (style warnings concern test fixtures only) |
| `uv run python tests/test_exam_readme.py exam-5`, `uv run pytest -q tests/test_exam_readme.py` | exit 0 and 7 passed, so the README's counts and hashes match the files |
| `TARGET=exam EXAM=exam-5 bash .github/qualify-pdf.sh` | not run: it needs ENV-PDF with an `/out` mount. The container render above built and checked the same seven documents. |
| `uv run python tests/test_exam_readme.py --write exam-5` | not run: it rewrites the README and is for use after edits |
| `uv run apcy guard` | exit 1 in my worktree, only for the PDFs my own render wrote under the ignored `build/` directory. No tracked file is flagged. |
| `make setup && make check` | not run, as step 4a of the brief directs. verified-content/guard published on a794e7d stand in for them. |

Directions, fictional identifiers, address ranges, defensive framing and the separation of student booklets from sealed documents are in order.

## Findings

### `fable-r1-01`

| Field | Value |
|---|---|
| Criterion | 8 |
| Severity and deduction | Minor, 1 |
| Location | `section-i.pdf` pages 13 and 14 (Q37 and Q38 of the set Q35 to Q38); `exams/exam-5/layout.yaml` |
| Rule | Review brief C8 (check breaks); P14 Minor band, "a layout blemish on one page" |
| Status | open |

**Finding.** `layout.yaml` forces a page break before Q37. Page 13 holds the four excerpts with Q35 and Q36 and then leaves about the lower third of the page blank. Q37 and Q38 sit overleaf on page 14 under "Questions 35–38 continued". Q37 needs the "Existing account review" excerpt and Q38 needs "Two notices", so a student turns the leaf back and forth for both questions. In a two-sided print, pages 13 and 14 are the two faces of one sheet, so the excerpts and these questions can never be seen together. The split is not needed: both questions fit in the blank space on page 13.

`page-proof.md` says the break was added because an earlier build printed a false "continued" header above Q39. That fault does not occur at this build.

**Verified by.** I opened pages 13 and 14 at 150 dpi. I then rendered a scratch copy of this commit outside the worktree with `break_before: [41]` in place of `[37, 41]`. In that render page 13 carries the excerpts and Q35 to Q38 with no continuation footer, page 14 starts at Q39 with no "continued" header, the booklet still has 21 pages, every render check passes, only `section-i.pdf` pages 13 and 14 change, and `exam_hash` is unchanged.

**Candidate fix.** Set `break_before: [41]` in `exams/exam-5/layout.yaml`, re-render, and update the layout paragraph and the two page hashes in `page-proof.md`.

### Observations with no deduction

- Q58 and Q60 print their options without closing periods. The options in each item are uniform and Q60's are log-style records, so no option stands out.
- The Q60 explanation refers to options by letter and calls Benno Yu "him". Both are clear to a student.
- In Section II the scoring guidelines put B(i) and B(ii) on separate pages with space left over. The two blocks together are taller than one page, so this is the best fit.

## Coverage

Read in full: every Section I item and the whole of Section II in the rendered booklets, all 60 item records and the five stimulus records, `frq.yaml`, the blueprint, `README.md`, `layout.yaml`, `page-proof.md`, and the full text of all seven PDFs.

| Document | Pages | How seen |
|---|---|---|
| `section-i.pdf` | 1–21 of 21 | each page singly at 150 dpi; one area of page 6 (Q13 log) again at 220 dpi |
| `section-ii.pdf` | 1–19 of 19 | pages 1–5 singly at 150 dpi; response pages 6–19 on four-up sheets |
| `answer-sheet.pdf` | 1 of 1 | singly at 150 dpi |
| `answer-key.pdf` | 1–2 of 2 | two-up at 150 dpi, each row compared with `key.csv` |
| `explanations.pdf` | 1–16 of 16 | two-up sheets at close to full size, and the full text read |
| `scoring-guidelines.pdf` | 1–8 of 8 | each page singly at 150 dpi |
| `score-worksheet.pdf` | 1 of 1 | singly at 150 dpi |

All 68 pages match the rows of `build/exam-5/pdf/pages.json` recorded in the ledger.

Not covered: `make setup` and `make check` (step 4a), a physical print trial, and the batch criteria, which belong to the batch review.

## Ledger entry

Appended to `reviews/exam-5/ledger.yaml` as one round. The 61 `covered_items` rows and 68 `pages` rows are in the ledger and in `reviews/exam-5/hashes-fable-r1.json`.

```yaml
- stage: fable
  reviewer_model: claude-fable-5-2
  date: 2026-12-20
  exam_hash: 535cc9133b3ff28a26646e3ff1caa1349c6ab244c3eac8244df186982e999332
  scores:
    "1": 100
    "2": 100
    "3": 100
    "4": 100
    "5": 100
    "6": 100
    "7": 100
    "8": 99
    "9": 100
    overall: 99
  covered_items: 60 items and frq, each at its current hash with full_solve true
  findings:
    - {id: fable-r1-01, status: open, item: exam-5-q37, criterion: "8", summary: "Forced break before Q37 puts Q37 and Q38 overleaf from their excerpts while a third of page 13 is blank"}
  report: reviews/exam-5/fable-r1.md
  pages: the 68 rows of build/exam-5/pdf/pages.json
```
