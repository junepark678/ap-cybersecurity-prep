# Practice Exam 3 · Fable review, round 1

## Header

| Field | Value |
|---|---|
| Exam | `exam-3` (issue #48) |
| Stage | `fable` |
| Round | 1 |
| Reviewer model | `claude-fable-5-2` |
| Date | 2026-12-20 |
| Commit reviewed | `6d3e84a82a6d8275bde3f9e967e6cca63c69b5fa` |
| `exam_hash` | `1d729fa56885ff1d0ea1e166c1a1661c46796e51cca0071b95568f3fd1d6c8ed` |
| `frq_hash` | `58e39514a8a6c7afedaaa1296134c577770ca3351fc06f8db7c5bf84b57d3f61` |
| Scope | `full`: all 60 Section I items, the whole free-response question, criteria 1 to 9 and Overall, all 66 pages for criterion 8 |

`uv run apcy council next exam-3` reported stage `fable`, scope `full`, and every page in scope for criterion 8. The bundle from `uv run apcy council bundle exam-3 --stage fable` carries the same `exam_hash`. `build/exam-3/hashes.json` is byte-identical to `reviews/exam-3/hashes-opus-r3.json`, and all 66 page hashes in my `pages.json` equal the rows of the last ledger round.

### Order of work

1. I compiled and rendered the exam in the container (`render check: 0 failure(s)`), then built the review bundle.
2. I solved all 60 items and wrote all 14 free-response answers from the two booklets only. I saved `build/review-bundle/exam-3/fable/solve-table.yaml` at 2026-12-19T17:11:12Z (2026-12-20 local time; SHA-256 `6254a05436b7efdc856f71db5da79b347f67b5352a9e137c8176a7f06d2136cf`) before opening the key, the explanations, the scoring guidelines or any item record.
3. I then compared my answers with the key, scored my free-response answers against the guidelines, read every item record, shared stimulus, the FRQ record and the blueprint, ran the gates, and inspected every rendered page.
4. I did not read the Astra or Opus reports, solves, scores or findings. Two exceptions, both after my solves were saved, neither carrying a verdict: a repository-wide `grep` for the Q39 scenario label printed two lines of `reviews/exam-3/astra-r1.md` that list that label in a table, and I read the ledger's key names, stage names, dates and hash prefixes to match its layout.

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 1 | `exam-3-q01` | `e6fd3b67dd19` | D | D | yes | agree | - |
| 2 | `exam-3-q02` | `6ba809604dfe` | A | A | yes | agree | - |
| 3 | `exam-3-q03` | `ba700cd21396` | A | A | yes | agree | - |
| 4 | `exam-3-q04` | `fc49b6490b32` | C | C | yes | agree | - |
| 5 | `exam-3-q05` | `b5247edcc811` | B | B | yes | agree | - |
| 6 | `exam-3-q06` | `a2577af41e19` | D | D | yes | agree | - |
| 7 | `exam-3-q07` | `28447847c221` | D | D | yes | agree | - |
| 8 | `exam-3-q08` | `906e7838ab65` | C | C | yes | agree | - |
| 9 | `exam-3-q09` | `d34eab1eb964` | D | D | yes | agree | - |
| 10 | `exam-3-q10` | `6d0f369cb25b` | A | A | yes | agree | - |
| 11 | `exam-3-q11` | `9640f0d2c398` | D | D | yes | agree | - |
| 12 | `exam-3-q12` | `6efd687907d4` | D | D | yes | agree | - |
| 13 | `exam-3-q13` | `55c2f06bf046` | A | A | yes | agree | - |
| 14 | `exam-3-q14` | `20f075dbad45` | B | B | yes | agree | - |
| 15 | `exam-3-q15` | `15f731f60b53` | A | A | yes | agree | - |
| 16 | `exam-3-q16` | `988bf6d4ed59` | B | B | yes | agree | - |
| 17 | `exam-3-q17` | `9c01fef40dab` | C | C | yes | agree | - |
| 18 | `exam-3-q18` | `f1e04cd92667` | C | C | yes | agree | - |
| 19 | `exam-3-q19` | `3efbf1717c89` | C | C | yes | agree | - |
| 20 | `exam-3-q20` | `71b1702114bd` | B | B | yes | agree | - |
| 21 | `exam-3-q21` | `2cc8d320388e` | C | C | yes | agree | - |
| 22 | `exam-3-q22` | `17327de542e1` | A | A | yes | agree | - |
| 23 | `exam-3-q23` | `8554a566c710` | A | A | yes | agree | - |
| 24 | `exam-3-q24` | `64e505e3d693` | D | D | yes | agree | - |
| 25 | `exam-3-q25` | `bac680dbdc04` | A | A | yes | agree | - |
| 26 | `exam-3-q26` | `5bad2bd863b4` | D | D | yes | agree | - |
| 27 | `exam-3-q27` | `577ce408513c` | C | C | yes | agree | - |
| 28 | `exam-3-q28` | `0d756d8f5909` | B | B | yes | agree | - |
| 29 | `exam-3-q29` | `c3047a3bda67` | A | A | yes | agree | - |
| 30 | `exam-3-q30` | `32ecd21b1566` | C | C | yes | agree | - |
| 31 | `exam-3-q31` | `10fff4b01b37` | C | C | yes | agree | - |
| 32 | `exam-3-q32` | `05f861b7c263` | B | B | yes | agree | - |
| 33 | `exam-3-q33` | `1445b9e44394` | D | D | yes | agree | - |
| 34 | `exam-3-q34` | `4e03b49941cc` | C | C | yes | agree | - |
| 35 | `exam-3-q35` | `bf6802d30f33` | B | B | yes | agree | - |
| 36 | `exam-3-q36` | `685c0933eec9` | B | B | yes | agree | - |
| 37 | `exam-3-q37` | `7e3d55d3ab9e` | C | C | yes | agree | - |
| 38 | `exam-3-q38` | `c7b908081f72` | A | A | yes | agree | - |
| 39 | `exam-3-q39` | `f97493bf9bc1` | D | D | yes | agree | fable-r1-01 |
| 40 | `exam-3-q40` | `62439f154bb5` | D | D | yes | agree | - |
| 41 | `exam-3-q41` | `c39342ea1960` | B | B | yes | agree | - |
| 42 | `exam-3-q42` | `bc60ff4e8d72` | D | D | yes | agree | - |
| 43 | `exam-3-q43` | `393afd339647` | C | C | yes | agree | - |
| 44 | `exam-3-q44` | `aa3385f3fa3d` | C | C | yes | agree | - |
| 45 | `exam-3-q45` | `8ee39933a530` | A | A | yes | agree | - |
| 46 | `exam-3-q46` | `22982a4f3663` | C | C | yes | agree | - |
| 47 | `exam-3-q47` | `3ddcfd7145a8` | B | B | yes | agree | - |
| 48 | `exam-3-q48` | `bc2efcc99eb2` | C | C | yes | agree | - |
| 49 | `exam-3-q49` | `b24b6156662c` | D | D | yes | agree | - |
| 50 | `exam-3-q50` | `7710036f88ea` | B | B | yes | agree | - |
| 51 | `exam-3-q51` | `c2907fc3fec3` | B | B | yes | agree | - |
| 52 | `exam-3-q52` | `7c1e32784012` | D | D | yes | agree | - |
| 53 | `exam-3-q53` | `8242077513d1` | A | A | yes | agree | - |
| 54 | `exam-3-q54` | `53232dfa7b55` | A | A | yes | agree | - |
| 55 | `exam-3-q55` | `2003c2d6841a` | B | B | yes | agree | - |
| 56 | `exam-3-q56` | `8dbdd3b00fc6` | D | D | yes | agree | - |
| 57 | `exam-3-q57` | `8b46d90944f1` | B | B | yes | agree | - |
| 58 | `exam-3-q58` | `6831d98f161c` | A | A | yes | agree | - |
| 59 | `exam-3-q59` | `939d9aa60be5` | A | A | yes | agree | - |
| 60 | `exam-3-q60` | `698960082e95` | B | B | yes | agree | - |

My 60 answers equal the key in `build/exam-3/key.csv` with no difference. I found no item with a wrong key, two defensible options, no correct option, or missing information.

Recomputed from the printed text with my own arithmetic or script (P12): Q12 (false alarm rates 3% and 0.5%), Q13, Q14, Q15 (only the address ending .40 falls in an allowed range), Q19 (764 to 754; the group goes from `rw-` to `r-x`), Q20, Q21 (two $40 subscriptions cover three files), Q27, Q28, Q32 (only `cast.txt` equals the 64-character reference digest), Q33, Q34, Q38 (digest lengths 40, 64, 32 and 64; the `8a93474a` value follows `shasum -a 256 music.txt`), Q39, Q41 (only Cue goes from blocked to allowed), Q44, Q45, Q50, Q51, Q56 (two-year totals $8,000, $10,500 and $9,000). Every result selects the keyed option and no other.

### Free-response parts

| Part | Verb | My points before the guidelines | My points after the guidelines | Verdict | Findings |
|---|---|---|---|---|---|
| A(i) | Identify | 1 / 1 | 1 / 1 | agree | - |
| A(ii) | Explain | 1 / 1 | 1 / 1 | agree | - |
| B(i) | Identify | 1 / 1 | 1 / 1 | agree | - |
| B(ii) | Describe | 1 / 1 | 1 / 1 | agree | - |
| C(i) | Identify | 1 / 1 | 1 / 1 | agree | - |
| C(ii) | Identify | 1 / 1 | 1 / 1 | agree | - |
| C(iii) | Explain | 1 / 1 | 1 / 1 | agree | - |
| D(i) | Explain | 1 / 1 | 1 / 1 | agree | - |
| D(ii) | Write | 1 / 1 | 1 / 1 | agree | - |
| D(iii) | Describe | 1 / 1 | 1 / 1 | agree | - |
| E(i) | Identify | 1 / 1 | 1 / 1 | agree | - |
| E(ii) | Explain | 1 / 1 | 1 / 1 | agree | - |
| E(iii) | Describe | 1 / 1 | 1 / 1 | agree | - |
| E(iv) | Determine | 1 / 1 | 1 / 1 | agree | - |

Total: 14 of 14 before and after reading the guidelines. FRQ hash (first 12): `58e39514a8a6`. I traced the firewall decisions in E(i), E(iii) and E(iv) and the `chmod` result in D(ii) and D(iii) by hand; they match the model responses (`chmod u+x render.sh`, mode 640 to 740; rule 1 is inbound while S6 row 2 is outbound and rule 4 allows it; TCP rather than ALL keeps the UDP status traffic that rule 2 allows; rule 3 allows S6 row 4 on port 4740, apart from the export port 4700). Each earn rule is worth 1 point, and each part has at least two earning and two non-earning examples that the rule sorts the way the guidelines say.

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
| 8 Presentation | 100 | - |
| 9 Other findings | 99 | fable-r1-01 |
| Overall | 99 | fable-r1-01 |

Overall is the lowest of the nine scores.

## Findings

### fable-r1-01

- **Criterion:** 9
- **Severity and deduction:** Minor, 1 point
- **Location:** `exams/exam-3/items/q39.yaml`, line 123, field `scenario`
- **Rule:** content rule 6.7, "`fingerprint` and `scenario` describe the item as drafted."
- **Finding:** The field reads `whiteplume-frame-nas-local-acl`. The item no longer contains a host called `frame-nas`: commit `c35cf4c` renamed the Whiteplume file server to `audio-nas` throughout the stimulus, stem, options, option evidence and explanation, and left this label behind. In this exam `frame-nas` is now the Celgrove Studio server in Q46 and in shared stimulus `exam-3-s01`, so the label names another site's host. Nothing a student sees is affected, and the item's key, hash-covered text and fingerprint are sound. The label is copied into the package and read by the drill checks as an item marker, so it should describe this item.
- **Verified by:** reading the record at this commit (`grep -n -i 'frame-nas\|audio-nas' exams/exam-3/items/q39.yaml` gives `audio-nas` on every content line and `frame-nas` only on line 123), `git show c35cf4c -- exams/exam-3/items/q39.yaml`, and a scan of all 60 `scenario` labels for registry names that the item text lacks (Q39 is the only stale one; the Q55 label `court-pad-service-access` describes the court display and is fine).
- **Candidate fix:** set `scenario: whiteplume-audio-nas-local-acl`. No other file refers to the label except an earlier review report.
- **Status:** open

## Checked and not deducted

These are recorded so a later round need not repeat them. None breaks a rule I could place (P16).

- **Q26, row 2.** The direct requests to mix-desk have no stated cause. Option D is still the only one that fits the replies converging on the falsely named sender, and the explanation says why rows 2 and 3 differ.
- **Q41, explanation of option C.** "Track could do both at level 3 but loses the level 3 write at level 4" mixes user and file levels in one sentence. It is correct and the table resolves it.
- **Shared names across sites.** `riglead` is a group in set `exam-3-s01` and in the FRQ, and a user in Q46; `rpal` and `bsung` appear at two organizations. All are in the exam's own namespace and `apcy registry check` passes. No item depends on another.
- **Crossed two-by-two option sets.** About 15 items pair two claims across four options, with short runs at Q26 to Q28, Q33 to Q35 and Q54 to Q56. Keys vary across them and no position or wording pattern gives the answer away.
- **Q6.** The hairline between the To and Subject lines is how the message block is drawn (`tools/apcy/pdf/blocks.py`), not a break in the page.
- **Section I pages 8, 11 and 15** are mostly blank so that each set stays with its stimulus. Q52 continues on page 19 with a "continued" marker.
- **Response pages.** On Section II pages 13, 14 and 17 the last ruled line sits just above the footer rule. Every part has 27 or 28 ruled lines, which is ample for a 1-point answer.
- **Rule 6.2.** I compared the 45 items declared conceptual with the recipe table in `verify-hooks.md`. None fits a recipe as printed (Q23 and Q40 name rows but give no search text; Q38 has two 64-character digests; Q41, Q45 and Q56 have no recipe), so `kind: none` is right for them.
- **Rule 3.8.** Every stem that asks for the best or most likely answer has `judgment: true` with a runner-up that is not the key; Q12 and Q47 are judgment items by their "more likely" and "priority" wording.
- **Rule 6.5.** Neither the explanations nor the scoring guidelines contain "stem", "distractor" or any word from `registry/production-words.txt`. Sentence options end with a full stop and fragment options have none, consistently across the form.
- **Rule 1.1.** I compared every item with the avoid list in `specs/calibration.yaml` by hand. The closest pairs (Q9, Q12, Q17, Q29, Q43, Q55 and Q60 against their nearest entries) each differ in concept, evidence or direction, and the FRQ device and attacks differ from the listed ones.

## Gates and counts

| Command | Result |
|---|---|
| `uv sync --locked` | exit 0 |
| `sh render-container.sh <worktree> 3` | `render check: 0 failure(s)`; 7 documents, 66 pages |
| `uv run apcy validate exams/exam-3` | ok |
| `uv run apcy verify exams/exam-3` | ok; 15 script-verified, 45 conceptual |
| `uv run apcy blueprint check` | ok |
| `uv run apcy blueprint conform exams/exam-3 --complete` | ok |
| `uv run apcy keys check exams/exam-3 --complete` | ok |
| `uv run apcy compile exams/exam-3` and `--check` | ok |
| `uv run apcy frq check exams/exam-3/frq.yaml` | passes; 5 script-verified, 9 judgment-only |
| `uv run apcy frq gate` | passes |
| `uv run apcy lint style` | passes; no warning for exam-3 |
| `uv run apcy lint safety` | passes |
| `uv run apcy registry check` | passes |
| `uv run apcy dupes` | exit 0; 385 items and 70 FRQ parts, 0 failing, 0 waived, 0 reported, 0 leak candidates |
| `uv run apcy guard` | passes on the clean tree (see below) |
| `python tests/test_exam_readme.py exam-3` | exit 0 |
| `make setup && make check` | not run, as the round brief directs; verified-content/guard published on `6d3e84a` |

`apcy guard` exits 1 while my own rendered PDFs sit under the git-ignored `build/` directory, and lists only those 14 files. With `build/` moved aside it prints "Clean-room guard passed" and exits 0. No tracked file is involved.

Counts in `exams/exam-3/README.md` recounted from the records and found equal: 60 questions, 16 of them in 5 sets (Q19 to Q21, Q27 to Q29, Q34 to Q36, Q42 to Q45, Q50 to Q52); units 6, 10, 14, 14 and 16; skill categories 18, 23 and 19 and all twelve skill counts; stimulus types 13 log, 10 configuration table, 8 message or document, 5 command output, 4 figure and 20 with none; difficulty 16 easy, 29 medium and 15 hard; 15 keys on each letter; 4,016 estimated seconds; exam, manifest and FRQ hashes. Further counts of my own: 59 distinct learning objectives, with 4.4.C used twice (Q1 and Q12, different decisions); longest key run 3; the key is the single longest option in 4 of 60 items; hard items per quarter 3, 3, 5 and 4, with none among the first eight; 4 items with AI support (Q23, Q42, Q43, Q45). Each item equals its blueprint slot, and the FRQ equals its row in `blueprints/frq-matrix.yaml`.

## Coverage

Read or solved in full:

| Document | Pages | What I did |
|---|---|---|
| `section-i.pdf` | 1 to 22 | Solved all 60 items from the text; inspected every page image at 150 dpi |
| `section-ii.pdf` | 1 to 18 | Answered all 14 parts from sources S1 to S6; inspected every page image |
| `answer-sheet.pdf` | 1 | Inspected; 60 rows of four bubbles, numbered 1 to 60 |
| `answer-key.pdf` | 1 to 2 | Inspected; all 60 keys, skills, learning objectives, topics and difficulty labels equal the records |
| `explanations.pdf` | 1 to 15 | Read in full as text and inspected every page image; facts agree with my solves and the records |
| `scoring-guidelines.pdf` | 1 to 7 | Read in full as text and inspected every page image |
| `score-worksheet.pdf` | 1 | Inspected; weights 70 and 30, 60 and 14 raw points, and the worked example 37 and 9 gives 62.45% |

Also read in full: all 60 item records, the five shared stimuli, `frq.yaml`, `blueprints/exam-3.yaml`, the exam-3 row of `blueprints/frq-matrix.yaml`, the four figure sources' alternative text against the rendered figures, `exams/exam-3/README.md`, the framework text for every learning objective and essential-knowledge statement the items cite, the avoid list in `specs/calibration.yaml`, and `build/dupes.md` and `build/leaks.md`.

Not covered: `make setup` and `make check` (replaced by the published check, as the round brief directs); the root `README.md` commands beyond those listed above; the other four exams and the batch comparison, which belong to the batch stage. I opened no course description, discovery file, reference screenshot, clone or audit.

## Ledger entry

One round appended to `reviews/exam-3/ledger.yaml`:

```yaml
- stage: fable
  reviewer_model: claude-fable-5-2
  date: '2026-12-20'
  exam_hash: 1d729fa56885ff1d0ea1e166c1a1661c46796e51cca0071b95568f3fd1d6c8ed
  scores: {'1': 100, '2': 100, '3': 100, '4': 100, '5': 100, '6': 100, '7': 100, '8': 100, '9': 99, overall: 99}
  covered_items: exam-3-q01 to exam-3-q60 and frq, each at its current hash with full_solve true
  findings:
  - {id: fable-r1-01, status: open, item: exam-3-q39, criterion: '9', summary: The scenario label still names frame-nas, a host the item no longer contains (rule 6.7)}
  report: reviews/exam-3/fable-r1.md
  pages: the 66 rows of build/exam-3/pdf/pages.json
```

Hashes for this round are in `reviews/exam-3/hashes-fable-r1.json`.
