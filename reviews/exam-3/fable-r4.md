# Practice Exam 3 · Fable review, round 4

## Header

| Field | Value |
|---|---|
| Exam | `exam-3` (issue #53) |
| Stage | `fable` |
| Round | 4 |
| Reviewer model | `claude-fable-5-2` |
| Date | 2026-12-20 |
| Commit reviewed | `af1447d8ffaef85eccbe95b99f15a2d285e04a64` (branch `review/fable-r4-3`, from `review/opus-r7-3`) |
| `exam_hash` | `2652418e05098a1ae0589e3b49bfdb02387a3fcca9cc84f33f91fa778980acff` |
| `frq_hash` | `58e39514a8a6c7afedaaa1296134c577770ca3351fc06f8db7c5bf84b57d3f61` (unchanged since round 1) |
| `manifest_hash` | `9e2d04a35fd4afef8c36a3ffcca1802d85c269ad5e508c995f4f812507b8e3ed` (unchanged since round 1) |
| Scope | `changed` (ruling R16): items `exam-3-q25`, `exam-3-q38`, `exam-3-q40` and `exam-3-q56`; criteria 1 to 9 and Overall, with 5, 7 and 9 rescored for the whole exam; criterion 8 on Section I pages 7, 13, 14 and 20 and explanations pages 6, 9, 10, 14 and 15; no removed page; no unresolved Fable finding |

`uv run apcy council next exam-3` reported stage `fable`, scope `changed`, the four items above, the nine criterion 8 pages above, `removed_pages: []` and `unresolved_findings: []`. This matches the scope the round brief expected.

Astra round 12 and Opus round 7 are the two ledger rounds before this one. Both are on this `exam_hash` with every score 100 and no open finding, so the stage order holds (P5).

### What changed since round 3

`reviews/exam-3/hashes-fable-r3.json` and the current `build/exam-3/hashes.json` differ in five values only: `exam_hash` and the hashes of Q25, Q38, Q40 and Q56. The other 56 item hashes, the FRQ hash and the manifest hash are equal.

- **Q25.** The log went from four failures in five seconds to three pairs of failures spaced just over five minutes apart. The stem now states a lockout rule (three failures within five minutes) and that no account was locked. The key adds "paced to avoid the lockout", and option B became "harmless, because they stayed below the lockout limit".
- **Q38.** The terminal shows one command, `shasum music.txt`, with a 40-character digest. The stem reports a mismatch against a SHA-256 baseline and asks what the terminal supports. The options are conclusions, not digests.
- **Q40.** The log shows one sensor. Failures continue after its alert, and the question asks which row shows why the sensor did not stop them. The key is the passive-mode status row.
- **Q56.** The budget and the requirement are gone. A manager claims that bid R is hybrid because its annual fee is the highest, and each option judges the claim and labels two bids with amounts.
- **Blueprint.** Only the fingerprint concepts of slots 25, 38, 40 and 56 changed.
- **README and page proof.** The reading load is now 6,218 words and the estimated time 4,007 seconds. `page-proof.md` gained a note on the batch round 2 render.

### Order of work

1. Fetched `review/opus-r7-3`, checked out the commit and read the two round briefs and `docs/drafting/review-brief.md`.
2. Ran `make setup`, rendered the exam in the container (`render check: 0 failure(s)`), ran `council next` and built the bundle.
3. Solved Q25, Q38, Q40 and Q56 from `section-i.pdf` pages 7, 13, 14 and 20 at 150 dpi. Saved `solve-table.yaml` with my reasoning at 2026-12-19T21:44:26Z, which is 2026-12-20 local time. Its SHA-256 is `f6fd197063ad9811da6815fb53491b7bb92c961bc9c02eae709c15161c4376de`.
4. Only then opened the four item records, the key, the explanations, the diff, the index entries, the ledger, my round 3 report, the Opus batch report, the Astra and Opus reports on this revision, and the other exams' items.
5. Read both booklets in full for criteria 5, 7 and 9, ran the gates and inspected the nine pages.

I took no score or verdict from another stage's report. I read their findings sections after my own comparison was complete, to learn why the options of Q38 and Q56 were rewritten twice.

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 25 | `exam-3-q25` | `f6e1c78c994e` | A | A | yes | agree | - |
| 38 | `exam-3-q38` | `9b1aacbb2a43` | A | A | yes | agree | - |
| 40 | `exam-3-q40` | `bea77a9b56f6` | D | D | yes | agree | - |
| 56 | `exam-3-q56` | `b3d1f5abb582` | D | D | yes | agree | - |

My reasoning, written before the key was open:

**Q25.** The six failures for rpal from 10.53.7.16 arrive as three pairs.

| Pair | Times | Gap from the earlier pair's second failure |
|---|---|---|
| 1 | 14:00:05, 14:00:08 | - |
| 2 | 14:05:11, 14:05:14 | 5 min 03 s |
| 3 | 14:10:17, 14:10:20 | 5 min 03 s |

A third failure always falls at least 5 min 03 s after the first failure it would be counted with, so no five-minute period holds three. That is true whether or not "within five minutes" includes the endpoint. Even pairs placed just past the lockout period, one source and no success point to online guessing paced under the lockout.

- **B** treats the absence of a lockout as proof of harmlessness. The spacing is what avoided the lockout.
- **C** needs the service to reject correct passwords. Row 5 shows it accepting one at 14:07:30, between the failures.
- **D** says the log shows the owner mistyped. The log cannot show who typed, and three even pairs with no success do not look like a typing slip.

A is the best supported option and the only one the log does not contradict or overreach.

**Q38.** The printed digest has 40 hexadecimal characters, so it is 160 bits long and is not SHA-256, which prints 64. `shasum` with no algorithm option does not give SHA-256. In Zsh that needs `shasum -a 256`. A digest from one algorithm cannot match a baseline from another, so the mismatch says nothing about the file.

- **B** reads the mismatch as a change. The comparison was never valid.
- **C** changes the shell. The command and its missing option stay the same.
- **D** names `md5sum`, which computes MD5.

A is the only option whose two sentences are both true.

**Q40.** Row 6 says the sensor runs in passive mode and receives a copy of the traffic. A sensor outside the traffic path can alert, as it did in row 2, but cannot block. Row 1 is a failure, row 2 is the alert and row 3 shows only that the sensor is running. D is the only row that explains the missing block.

**Q56.** Two-year totals, setup plus two annual fees:

| Bid | Setup | Annual fee | Two-year total | Method by the usual ranking |
|---|---|---|---|---|
| P | $7,000 | $500 | $8,000 | signature (cheapest) |
| R | $1,000 | $4,000 | $9,000 | anomaly |
| Q | $3,500 | $3,500 | $10,500 | hybrid (costliest) |

The manager ranked by annual fee alone, so the claim is wrong. R is the anomaly bid at $9,000 and Q is the hybrid bid at $10,500, which is D.

- **A** uses the annual fees alone over two years (R $8,000, Q $7,000).
- **B** uses the first-year cost (R $5,000, Q $7,000).
- **C** has the right totals and swaps the anomaly and hybrid labels.

The other 56 items and the FRQ keep their full solves from rounds 1 to 3 at unchanged hashes (P34). The FRQ was not in scope, so there are no free-response rows this round.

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
| 9 Other findings | 100 | - |
| Overall | 100 | - |

Overall is the lowest of the nine scores. No finding is open or disputed.

### Basis for each score

- **1.** All four solves equal the key, and each item has one defensible option. I checked every fact in the four stems, the three logs and terminal, the 16 option evidence lines and the four explanations against the printed text.
  - Q25: the timestamps run forward, the lockout arithmetic holds as tabled above, and the explanation's "just over five minutes apart" is exact.
  - Q38: the digest is 40 characters, and the index gives `shasum -a 256` as the Zsh command for SHA-256.
  - Q40: rows 4 and 5 are the failures the stem names, and they follow the alert in row 2.
  - Q56: I recomputed all nine figures in the options. Each distractor's pair of amounts follows from one stated miscount.
  - All four are `kind: none`. Q25 and Q40 need judgment. Q38 and Q56 can be decided from the printed text, but `docs/drafting/verify-hooks.md` has no recipe for a missing algorithm option or for labelling bids from setup and annual fees, so `none` is right under rule 6.2. I recomputed both by hand (P12).
- **2.** Each record equals its blueprint slot in LO, EK, skill, AI support, difficulty, stimulus type, planned key and fingerprint.
  - Q25, 4.4.D.1 and skill 3.D: the index says repeated failed sign-ins for one account can indicate online guessing. Reading sign-in records to name the attack is skill 3.D. `specs/scope-boundaries.md` ties account lockout to online attempts.
  - Q38, 5.6.D.2 and skill 3.A: the index gives `shasum` with `-a 256` for Zsh, `Get-FileHash` for PowerShell and `sha256sum` for Bash. MD5 and SHA-1 are indexed terms in Unit 4. The key needs nothing outside the index.
  - Q40, 3.5.A.2 and skill 3.A: the index says a NIDS raises an alert and takes no countermeasure. The stem calls the device a sensor, and row 6 states in plain words that it receives a copy of the traffic. `easy` is honest.
  - Q56, 3.5.D.2 and skill 3.C: the index classification is "signature-based cheapest, anomaly-based more, hybrid most". `hard` is honest: three totals, a ranking, and a claim to reject on two grounds.
- **3.**
  - Q25: each distractor fails on something the log or stem decides. `judgment: true` fits "best supported", and the runner-up D loses because the log cannot show who typed. The key is the longest option (87 characters against 71, 70 and 53), inside the lint limit. Across the form the key is the strictly longest option in 5 of 60 items.
  - Q38: three options open with "The check is not valid yet" and one with "The check is valid". The odd one is a distractor, and the three that share an opening differ in the rerun, which the EK decides. Lengths are 71 to 81 characters.
  - Q40: the options are rows 1, 2, 3 and 6 in ascending order with `option_order: fixed`. The stem names rows 4 and 5 as the continued failures, so the four options are every remaining row and the gap before row 6 is no cue.
  - Q56: every option names the same two bids with two amounts, two say "Correct" and two say "Wrong", and lengths are 74 to 76 characters. C carries the right totals with the wrong ranking, so the totals alone do not find the key.
  - The misconception tags match the distractors in all four items, and the keys sit at the planned letters.
- **4.** `apcy dupes` reports 385 items and 70 FRQ parts with 0 failing, 0 waived and 0 reported pairs and 0 leak candidates. I read `build/dupes.md` and `build/leaks.md`. None of the four fingerprints matches an `avoid.mcq` entry. The nearest are Q22 there (classify a NIDS from its capabilities; Q40 locates a log row and never asks for the class), Q13 (detector choice against missed alerts; Q56 is a cost claim) and Q12 (the use of login records; Q25 reads a timed sequence). All four fingerprints are true of the items as drafted. The checks inside Exam 3 and across exams are below.
- **5.** Rescored for the whole exam. `apcy validate`, `apcy blueprint check`, `apcy blueprint conform --complete` and `apcy keys check --complete` pass, the last two over all five exams. `tests/test_exam_readme.py exam-3` recounts every README figure and exits 0. My own recount from the 60 records: 15 keys on each letter, longest key run 3, 4,007 estimated seconds, 16 easy, 29 medium and 15 hard, units 6/10/14/14/16, skill categories 18/23/19, and five sets covering 16 items. The time estimate fell by 12 seconds from round 3 (Q25 +6, Q38 −10, Q40 −5, Q56 −3). The reading load of 6,218 words is inside the 5,500 to 7,000 range. The directions, the timings (80 and 50 minutes) and the FRQ's part and point layout in the booklets are as in round 1.
- **6.** The FRQ hash is unchanged and `apcy frq check` passes (5 script-verified, 9 judgment-only). My round 1 solve of all 14 parts stands. I read the whole Section II booklet again. The Section I changes do not touch it: FRQ part B is password spraying across many accounts from one address, and Q25 is one account paced under a lockout.
- **7.** Rescored for the whole exam. I regrouped the 60 records: 59 distinct LOs (4.4.C twice, as before), 13 task shapes, 12 evidence kinds, 4 directions, 60 distinct concepts, 179 misconception tags with none repeated, and 49 scenario labels where the only repeats are the five sets.
  - Q25 is the only 4.4.D item in Section I. Q40 also prints failed sign-ins, but its decision is about the sensor, not the failures.
  - Q38 is the only 5.6.D item. Q37 (5.6.A) sits beside it. See the first observation.
  - Q40 is the only 3.5.A item. Q7, Q12, Q47 and Q56 concern detection methods, not sensor types.
  - Q56 is the only 3.5.D item. Q7 (3.5.C) picks a method for speed and fresh signatures, Q12 (4.4.C) reads false-alarm rates, and Q47 (4.4.B) ranks endpoints for hybrid detection. None ranks cost.
- **8.** Exactly nine of the 66 page hashes in `build/exam-3/pdf/pages.json` differ from my round 3 rows, and they are the nine pages `council next` lists. No page was removed and all seven page counts are unchanged. My render equals the page rows of Opus round 7 on all 66 pages. I viewed the nine pages at 150 dpi.
  - Section I page 7: Q25's seven-row log, stem and options sit together below Q22 to Q24. Nothing is clipped.
  - Section I page 13: Q37, then Q38's two-line terminal, stem and options. The terminal block shows the full digest.
  - Section I page 14: Q39's two tables and Q40's six-row log with its two wrapped rows marked by arrows.
  - Section I page 20: Q55's figure, then Q56 with all four options on the page.
  - Explanations pages 6, 9, 10 and 14: the Q25, Q38, Q40 and Q56 entries show the right answer letter, one paragraph and four option lines. Each speaks to the student, holds no production note and agrees with its record.
  - Explanations page 15: Q58 now opens the page, followed by Q59 and Q60. It moved from page 14 when the Q56 entry grew. No entry is split.
- **9.** Rescored for the whole exam. Gate results are below. Identifiers in the four items are in the exam-3 namespace and `apcy registry check` passes. Internal addresses are private and the outside address in Q40 is in a documentation range. All four items are interpretation tasks with no attack detail. Q40's `review_note` now describes the current rows and key. I found no defect that another criterion does not hold.

### Checks the round brief asked for

**The old decisions are gone.**

| Item | Batch finding | Old shared decision | Now |
|---|---|---|---|
| Q25 | `batch-opus-r1-07`, with Exam 2 Q23 | A dense burst of failures on one account read as online guessing | Gone. No burst remains. The decision turns on spacing against a stated lockout rule, which Exam 2 Q23 lacks. Exam 2 Q23 still compares a failure rate with a stated normal. |
| Q38 | `batch-opus-r1-08`, with Exam 4 Q57 | Right hashing utility for the shell crossed with the right file | Gone. Q38 has one file throughout and asks whether a mismatch is evidence at all. Exam 4 Q57 still picks a utility and a file. |
| Q40 | `batch-opus-r1-11`, with Exam 5 Q46 | Paired alerts from a NIDS and a NIPS on one source, split by which one blocks | Gone. Q40 has one sensor and no block. Exam 5 Q46 still attributes a block to one of several alerts by time and sensor. |
| Q56 | `batch-opus-r1-02`, with Exam 4 Q10 | Choose anomaly detection because hybrid is over budget and signature cannot meet the need | Gone. Q56 has no budget, no requirement and no choice of method. It tests a claim about which bid is which. Exam 4 Q10 still justifies anomaly detection under a limit. |

**No new collision with the other four exams.**

- **Q25.** Lockout appears in Exam 1 Q8 (read a threshold from a table), Exam 1 Q28 (lockouts miss offline trials), Exam 2 Q42 (residual risk after controls), Exam 1 FRQ B (what a proposed lockout would limit) and Exam 4 FRQ B (no failures and no lockout, so the guessing was offline). None reads failures paced under a lockout. The other 4.4.D items ask about spray scope (Exam 1 Q59), a sign-in outside stated hours (Exam 2 Q25), default-credential bursts (Exam 4 Q14), a sign-in before a reported exposure (Exam 4 Q53) and use after a hash copy (Exam 5 Q32).
- **Q38.** No item in Exams 1, 2, 4 or 5 turns on a digest compared across two algorithms. Exam 2 Q21 and Exam 4 Q54 mention MD5 and SHA-1 as retired functions, which is a different decision. The other 5.6.D items are a rename (Exam 1 Q60), a required revision (Exam 2 Q46), a utility and file (Exam 4 Q57) and a change window (Exam 5 Q43).
- **Q40 against Exam 2 Q11**, the neighbour the drafter flagged. Exam 2 Q11 has no stimulus, names an inline NIPS and asks whether it needs other equipment to detect and block (EK 3.5.A.3). Q40 gives a log, names no device class and works back from continued attempts to the row that records passive mode (EK 3.5.A.2). The two differ in EK, task shape, evidence kind and direction. They are the two halves of one contrast, but neither decision can be answered from the other's reasoning alone: Q11 needs what a NIPS can do, and Q40 needs to find the row that says this sensor is not in the path. I see different decisions.
- **Q56.** The other 3.5.D items ask about alert fatigue (Exam 1 Q2), service loss after a false negative (Exam 2 Q36), detection lag under volume (Exam 4 Q6) and alert workload (Exam 5 Q14). Exam 4 Q10 (3.5.C) prints labelled prices in the same order, signature below anomaly below hybrid. Q56 asks the student to supply that order and uses it to label bids, so the shared fact is the EK itself and the decisions differ. Exam 5 Q33 adds annual costs for a risk record, which is a different LO and task.
- **Study drills.** `apcy dupes` compares the 85 drill units with the exams and reports no pair.

## Findings

No new finding this round. `fable-r1-01` was closed as `fixed` in round 2 and needs no restatement.

### Observations (no deduction)

1. **Q37 and Q38 are neighbours on Section I page 13, and both now concern a digest mismatch.** Q37 (5.6.A) asks which comparison is evidence of a change, and its distractor D is a mismatch against another file. Q38 (5.6.D) asks what a mismatch means when the algorithm differs. The LOs, the evidence and the deciding fact differ, and neither item states the other's answer, so I record no finding. The old Q38 was further from Q37. If the form is ever reordered, separating the two would cost nothing.
2. **Q25, a benign reading the options do not offer.** A device retrying a stale saved password on a five-minute timer would produce the same pairs. No option says this, D's "the owner mistyped" is a different claim, and the key only says the failures "suggest" guessing, so A stays the best supported choice.
3. **Q38's task shape.** The slot and record label the item `locate`. The student finds the fault in the command, but the options are conclusions, so `evaluate` or `infer` would describe it more closely. The label comes from the frozen slot, and no within-LO or cross-exam comparison under rule 1.4 depends on it: against Exam 4 Q57 the pair differs in shape and direction either way.
4. **Explanation wording.** The first sentence of the Q25 explanation equals the index paraphrase of 4.4.D.1, and the Q56 explanation follows 3.5.D.2 closely. The index is the project's own wording, so I see no breach of rule 5.7 from inside the clean room. This is the same note I made on Q53 in round 3, for the later comparison audit.
5. **Page proof.** The "Later change (batch round 2)" note in `page-proof.md` describes the render of `2b8432f` and lists explanations pages 6, 9, 10 and 14. Two later commits (`7e18309` and `1b974f1`) lengthened the Q56 explanation, and at this commit explanations page 15 also differs from the last Fable inventory, because Q58 moved onto it. The note names its commit, and the README sends readers to the council reports for later revisions, so it is not wrong. The orchestrator may want one more line for the later render.

## Gates and counts

| Command | Result |
|---|---|
| `make setup` | exit 0 |
| `sh render-container.sh <worktree> 3` | `render check: 0 failure(s)`; 7 documents, 66 pages |
| `uv run apcy council next exam-3` | stage `fable`, changed scope as in the header |
| `uv run apcy validate` on each of the five exams | ok |
| `uv run apcy verify` on each of the five exams | ok; script-verified and conceptual counts 21/39, 14/46, 15/45, 11/49 and 21/39; Q25, Q38, Q40 and Q56 conceptual |
| `uv run apcy dupes` | exit 0; 385 items and 70 FRQ parts, 0 failing, 0 waived, 0 reported, 0 leak candidates |
| `uv run apcy keys check --complete` over all five exams | ok (5 exams) |
| `uv run apcy blueprint conform --complete` over all five exams | ok (5 exams) |
| `uv run apcy blueprint check` | ok (5 blueprints) |
| `uv run apcy compile exams/exam-3` and `--check` | ok; `pages.json` from the container build untouched |
| `uv run python tests/test_exam_readme.py` for each of the five exams | exit 0 each |
| `uv run python -m pytest -q tests/test_exam_3_evidence.py tests/test_exam_3_access_and_integrity.py tests/test_exam_3_routes.py` | 59 passed |
| `uv run python -m pytest -q tests/test_exam_plans.py tests/test_blueprint_freeze.py` | 119 passed |
| `uv run apcy frq check exams/exam-3/frq.yaml` and `uv run apcy frq gate` | pass |
| `uv run apcy lint style`, `lint safety`, `registry check` | pass; no style warning for exam-3 |
| `uv run apcy council check`, `council status exam-3` | see Ledger entry |
| `make check` | not run, as the round brief directs |

This commit has no published `verified-content` or `verified-guard` status. The orchestrator runs the full local gate on the pull request before merging, and criterion 9 here rests on the commands above plus that gate.

Not run this round: `make check`, `apcy guard`, the ENV-PDF qualification script in the exam README, the rest of the test suite, and any mutation or permutation sweep.

## Coverage

| Document | Pages | What I did this round |
|---|---|---|
| `section-i.pdf` | 1 to 22 | Read every page as text. Inspected pages 7, 13, 14 and 20 at 150 dpi and solved Q25, Q38, Q40 and Q56 from them |
| `section-ii.pdf` | 1 to 18 | Read every page as text |
| `explanations.pdf` | 6, 9, 10, 14, 15 | Inspected at 150 dpi after the solves |
| `answer-key.pdf` | 1, 2 | Read the four rows as text after the solves. They print A, A, D and D |
| All seven documents | 1 to 66 | Compared every page hash with my round 3 rows; 57 are equal and the 9 that differ are the pages above |

Also read in full: the four item records and their diff from my round 3 commit, blueprint slots 25, 38, 40 and 56, index entries 3.5.A, 3.5.D, 4.4.D, 5.6.C and 5.6.D, the skills index, the numbered content rules, the recipe table in `verify-hooks.md`, all 20 `avoid.mcq` entries, `exams/exam-3/README.md` and `page-proof.md`, `build/dupes.md` and `build/leaks.md`, and batch findings 02, 07, 08 and 11 in `reviews/batch/opus-r1.md`. For the collision check I read the stem, options and fingerprint of every 3.5.A, 3.5.D, 4.4.D and 5.6.D item in all five exams, plus Exam 1 Q8, Q28 and Q30, Exam 2 Q21, Q23, Q42 and Q47, Exam 4 Q10 and Q54, Exam 5 Q33, the lockout passages of the Exam 1 and Exam 4 FRQs, and Exam 3 Q7, Q12, Q32, Q37, Q47 and Q54. I read the key, LO, difficulty, time, scenario, fingerprint and misconception fields of all 60 records by script for the recounts.

Not covered: a second line-by-line read of the 56 unchanged records and the FRQ scoring guidelines (unchanged hashes; the round 1 read carries over); a visual inspection of the 57 unchanged pages; the answer sheet, scoring guidelines and worksheet beyond their page hashes; `make check` and `apcy guard`; a render of `2b8432f` to confirm the page-proof note for that commit; the batch tables and batch score, which belong to the batch round. I opened no course description, discovery file, reference screenshot, clone or audit.

## Ledger entry

One round appended to `reviews/exam-3/ledger.yaml`:

```yaml
- stage: fable
  reviewer_model: claude-fable-5-2
  date: 2026-12-20
  exam_hash: 2652418e05098a1ae0589e3b49bfdb02387a3fcca9cc84f33f91fa778980acff
  scores: {'1': 100, '2': 100, '3': 100, '4': 100, '5': 100, '6': 100, '7': 100, '8': 100, '9': 100, overall: 100}
  covered_items:
  - {id: exam-3-q25, hash: f6e1c78c994e4912e73f176551b296173971551ea3081446915d0c2ea95f937e, full_solve: true}
  - {id: exam-3-q38, hash: 9b1aacbb2a43098f2c7829360de04177e389e117dd70757b8e37ead153bc7f7f, full_solve: true}
  - {id: exam-3-q40, hash: bea77a9b56f6ef089c83fbf32c6ccd8c1fc85c29e0c31aa60419892843bf23db, full_solve: true}
  - {id: exam-3-q56, hash: b3d1f5abb582f5420f04cafabdb11ee25560cac59845a07c93ac67b448714128, full_solve: true}
  findings: []
  report: reviews/exam-3/fable-r4.md
  pages: the 66 rows of build/exam-3/pdf/pages.json
```

Hashes for this round are in `reviews/exam-3/hashes-fable-r4.json`, a copy of `build/exam-3/hashes.json`. With this round in the ledger:

- `uv run apcy council check` prints `ok (6 ledgers)`.
- `uv run apcy council status exam-3` reports `cleared: true` at this `exam_hash`. Astra (12 rounds), Opus (7 rounds) and Fable (4 rounds) are each satisfied, with no missing item, no unresolved finding and no score unset or below 100.
- `uv run apcy council next exam-3` reports no stage left and `cleared: true`.
