# Exam 5 · Opus council review, round 3

## Header

| Field | Value |
|---|---|
| Exam | `exam-5` |
| Stage | `opus` |
| Round | 3 (`opus-r3`), changed-item re-review under ruling R16 |
| Reviewer model | `claude-opus-5-5` |
| Date | 2026-12-20 |
| `exam_hash` | `ee0139213da648f71f4d28f7dcb7c0840f4abbaf1de94d8070b4a8ca053cabbd` |
| `frq_hash` | `73d6d47bc6edef66d63e0ae2e1e34a5ae034b5f4112a6fe2ace470e7b5bb94a1` (unchanged since `opus-r1`) |
| `manifest_hash` | `0667c3880adde0db23bcdb06a3c0866b85389f8dcb0bbf28dae6f78da49e2893` |
| Build commit | `d60609cd1e76d873d7e24621a2820d6c349c98d1` (from `integrate/r4`), checked out as `review/opus-r3-5` |
| Scope | `changed`. Item: `exam-5-q60`. Criteria 1–9 and Overall. Criterion 8: `section-i.pdf` pages 13–14 and `explanations.pdf` page 16. No pages removed |

I compiled and rendered the exam in the Debian TeX container. The render check reported `render check: 0 failure(s)`. I then ran `uv run apcy council next exam-5`. It returned stage `opus`, item `exam-5-q60`, every criterion, the three pages above and no unresolved findings. The build's `hashes.json` gives the same `exam_hash`.

### Order of work

1. Built the bundle with `council bundle exam-5 --stage opus`.
2. Solved Q60 from the bundle's `section-i.pdf` alone. I saved the answer and my reasoning in `solve-table.yaml`, with a copy in my session scratchpad.
3. Only after saving did I open `sealed/`, `items/q60.yaml`, the ledger, my round 2 report and the record diff since my round 2 build (`9aa193418832`). I did not open any later-stage report.

The FRQ hash is unchanged, so the FRQ keeps my round 1 full solve under P34. The other 59 items also keep their earlier full solves, because their hashes are unchanged.

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 60 | `exam-5-q60` | `a850e4c9c4ac` | D | D | yes | agree | - |

My reasoning before I opened the key:

- **Q60 (D).** The time is 19:30 on a Tuesday. That is outside rule 1's Mon–Fri 08:00–18:00 window, so rule 1 does not match. Rule 2 covers students and the read operation, so it does not match byu's edit either. Rule 3 matches and denies. The subject is byu, the object is steps.pdf and the operation is edit.
  - A swaps subject and object.
  - B records the wrong operation (read).
  - C blames the role, but rule 1 gives instructors the edit right. Only the time condition failed.
  - D is the only accurate record, and no other option ties with it.

`apcy verify exams/exam-5` lists Q60 as conceptual (`kind: none`). That fits: the item asks the student to judge which record is accurate, and there is nothing to compute.

## Scores

| Criterion | Score | Lowered by |
|---|---|---|
| 1 Item correctness | 100 | - |
| 2 Framework alignment and calibration | 100 | - |
| 3 Distractor quality and answer spotting | 100 | - |
| 4 Novelty and leakage | 100 | - |
| 5 Whole-exam construction | 100 | - |
| 6 FRQ and scoring guidelines | 100 | - |
| 7 Diversity inside the exam | 100 | - |
| 8 Presentation | 100 | - |
| 9 Other findings | 100 | - |
| **Overall** | **100** | Lowest of 1 to 9 |

Coverage behind each score:

- **C1, C2, C3, C4 and C6.** These rest on full solves of all 60 items and the FRQ at current hashes: Q60 solved here, plus 59 items and the FRQ whose hashes match my earlier full solves.
  - The only record change is Q60's `option_evidence.B`. It changed from "The stem says byu asked to edit, not read, and rule 2 covers students." to "Benno Yu asked to edit, not read, and rule 2 covers students."
  - The new line is true and specific. Benno Yu is the stem's instructor byu, the request was to edit, and rule 2's subject is students. The line also drops the item-writing word "stem" (rule 6.5).
  - Stem, stimulus, options, key, `runner_up`, `misconception_tags`, LO 5.2.C, EKs 5.2.C.1 and 5.2.C.3, skill 2.D and difficulty are unchanged from round 2. They still match my solve.
- **C4.** `apcy dupes` reported 385 items and 70 FRQ parts: 0 failing, 0 waived, 0 reported and 0 leak candidates. I read `build/leaks.md`. The new evidence line appears only in the explanations, so it cannot leak into any booklet item.
- **C5.** The record diff from `9aa193418832` to `d60609c` touches exam-5 only in `items/q60.yaml` (evidence line), `layout.yaml` (`break_before: [37, 41]` became `[41]`), `page-proof.md` (a dated note that the historical proof images predate the change) and the README `exam_hash` line.
  - The `registry/scenarios.yaml` change in that range adds two hostnames to another exam's namespace, not exam-5's.
  - No count, timing, weight, set or key letter changed. The README still matches the build: 60 questions, 16 in 5 sets, 6,238 words, 4,065 s, keys 15/15/15/15. `tests/test_exam_readme.py exam-5` and `pytest -q tests/test_exam_readme.py` pass (7 passed).
  - `blueprint check`, `blueprint conform --complete` and `keys check --complete` pass.
- **C7.** No decision, stem or option set changed, so the round 2 grouping of the whole exam stands. The Q60 edit changes only an explanation line.
- **C8.** I inspected the three changed pages, and their neighbours section-i.pdf pages 12 and 15, at 150 dpi.
  - **section-i.pdf page 13.** The full Q35–38 set fits here: the set header "Questions 35–38 · Rivermint Dispatch sign-in report", the four excerpts, then Q35, Q36, Q37 and Q38 with all options. There is no "continued" header anywhere on the page, and nothing is clipped. The longest option (Q37 C) fits within the right margin. The footer and page number 13 are intact.
  - **section-i.pdf page 14.** Q39, a divider, then Q40 with its four-row log and options. There is no set header or "continued" label. The empty space below Q40 is expected, because `layout.yaml` breaks before Q41 to keep Q41–42 together on page 15. Page 15's hash is unchanged since round 2.
  - **explanations.pdf page 16.** Q58, Q59 and Q60 are all complete. The Q60 option B line prints "Benno Yu asked to edit, not read, and rule 2 covers students." It agrees with the record and contains no production note.
  - The other 65 page hashes in `build/exam-5/pdf/pages.json` equal those I inspected in round 2.
- **C9.** I ran and read the README commands, plus `validate`, `verify`, `dupes`, `frq check`, `registry check`, `lint safety`, `lint style`, `compile --check` and `guard`.
  - I did not run `make setup && make check`, per ruling 4a. Instead I cite verified-content/guard published on `d60609cd1e76`.
  - `registry check` passes. The names Benno Yu, byu, lace-kiosk and steps.pdf are unchanged.

## Findings

No new findings. I had no open or disputed findings on this exam before this round: `opus-r1-01` to `opus-r1-06` were all closed as `fixed` in round 2, and none reopens here.

### Observations without deduction

- The Q60 option D evidence line, unchanged since round 1, says "rule 2 does not cover him". The pronoun is not wrong, but "does not cover byu" would match the neutral wording used elsewhere in the explanations. No content rule covers this, so I made no deduction.

## Coverage

**Read in full at this build:**

| Document | Pages | How |
|---|---|---|
| `section-i.pdf` | 12–15, plus the full text of Q59–60 on page 21 | 150 dpi PNG, one page per image. Q60 was solved from the booklet before any key |
| `explanations.pdf` | 16 | 150 dpi PNG |
| `answer-key.pdf` | the Q60 row | text extraction: 60, D, 2.D, 5.2.C, 5.2, medium |

All 68 rows of `build/exam-5/pdf/pages.json` were compared with my round 2 page inventory. Only `section-i.pdf` pages 13 and 14 and `explanations.pdf` page 16 changed. No page was added or removed. Every page seen in full at round 2 is byte-identical now.

**Records and specs read:** `exams/exam-5/items/q60.yaml`, `layout.yaml`, `page-proof.md` and `README.md`. I also read the full exam-5 record diff from `9aa193418832` to `d60609c`, the `registry/scenarios.yaml` diff in that range, `build/dupes.md`, `build/leaks.md`, my round 2 report and the ledger.

**Gates run on the host at this commit:**

| Command | Result |
|---|---|
| `apcy validate exams/exam-5` | ok |
| `apcy validate exams` | ok |
| `apcy verify exams/exam-5` | ok: 22 script-verified, 38 conceptual (Q60 conceptual) |
| `apcy blueprint conform --complete exams/exam-5` | ok (notice: reading-load mean not checked, 1 of 5 exams) |
| `apcy keys check --complete exams/exam-5` | ok |
| `apcy compile exams/exam-5` and `--check` | ok |
| `apcy blueprint check` | ok (5 blueprints) |
| `apcy frq check exams/exam-5/frq.yaml` | passes: 2 script-verified, 12 judgment-only |
| `apcy dupes` | 0 failing, 0 waived, 0 reported, 0 leak candidates |
| `apcy registry check` | content lint passed |
| `apcy lint safety` | content lint passed |
| `apcy lint style` | passed. Warnings only on `fx-verify` fixtures, none on exam-5 |
| `apcy guard` | passed on a clean `git archive` export of `d60609c` |
| `tests/test_exam_readme.py exam-5` | exit 0. `pytest -q tests/test_exam_readme.py`: 7 passed |
| `make setup && make check` | not run (ruling 4a). verified-content/guard published on `d60609cd1e76` |

**Not read:** the course PDF, scratchpad discovery files, `bluebook-refs/`, `clones/` and `audits/`. I also did not read `fable-r1.md` or any other later-stage report, or the Astra reports for this exam.

**Limitations:**

- I did not re-solve the FRQ or the 59 unchanged items. Their hashes match my earlier full solves (P34).
- I did not view unchanged pages again. Their hashes are identical to the pages I inspected in round 2.

## Ledger entry

This round is appended to `reviews/exam-5/ledger.yaml` with these fields:

- Stage `opus`, reviewer `claude-opus-5-5`, date 2026-12-20, `exam_hash` `ee0139213da6…`.
- Every score is 100, including Overall.
- `covered_items` lists `exam-5-q60` at `a850e4c9c4ac…` with `full_solve: true`.
- There are no findings.
- The report is `reviews/exam-5/opus-r3.md`.
- The 68 `pages` rows come from `build/exam-5/pdf/pages.json`.

The hashes file is `reviews/exam-5/hashes-opus-r3.json`, a copy of `build/exam-5/hashes.json`.
