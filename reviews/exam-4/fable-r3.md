# Practice Exam 4: Fable review, round 3

## Header

| Field | Value |
|---|---|
| Exam | `exam-4` |
| Stage | `fable` |
| Round | 3 |
| Reviewer model | `claude-fable-5-2` |
| Date | 2026-12-20 |
| Commit reviewed | `68108dba550ee07f442bb823b993943dc3a0f011` (`integrate/53`, issue #53) |
| `exam_hash` | `544ffa83d8a916f76ffaefc28374bff6c98dd377b2336ae4c3712e307d8641d0` |
| `frq_hash` | `7fc91b8c15c007df84e46e7274bd367ae2ac9f4bea0229145e1a740bb108be8a` (unchanged since round 1) |
| `manifest_hash` | `a06c82c3c39ca3f2e12aa79adbf77b68b3a4c57ce327db11c76c01c7779782b6` (unchanged since round 1) |
| Scope | `changed` (ruling R16): item `exam-4-q12`, criteria 1 to 9 and Overall, and criterion 8 on `section-i.pdf` page 4 and `explanations.pdf` page 3 |

`uv run apcy council next exam-4` named stage `fable`, scope `changed`, the single item `exam-4-q12`, all ten score keys, `criterion_8.scope: changed` with `section-i.pdf` page 4 and `explanations.pdf` page 3, no removed page and no unresolved finding. The `exam_hash` in `build/exam-4/hashes.json` equals the one above and the one in `exams/exam-4/README.md`.

**Result: cleared at this stage, with one condition on criterion 9.** Q12 holds, the old decision is gone, and every score is 100. I did not run `make check`, and this commit has no published status, so criterion 9 rests on the orchestrator's full gate before merge (see Coverage).

Order of work (P7 to P11):

1. Checked out `68108db` on `review/fable-r3-4`, compiled and rendered in the Debian TeX container (0 render failures), and built the bundle with `uv run apcy council bundle exam-4 --stage fable`.
2. Read all of Section I (pages 1 to 22) and Section II (pages 1 to 19) as text from the bundle booklets, and Q12 from `section-i.pdf` page 4 as a 160 dpi image.
3. Saved the Q12 answer with its reasoning in `build/review-bundle/exam-4/fable/solve-table.yaml` (sha256 `70f43a065ef123b7a0cba50f148d4c3a28af67663e2af755483f0c15af3362c1`). The file was not changed afterwards.
4. Only then opened the Q12 record and its diff in `f512bd7`, `sealed/`, the gate output, finding batch-astra-r1-08 in `reviews/batch/astra-r1.md`, the ledger, my round-2 report, and the Astra round-7 and Opus round-4 reports.

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 12 | `exam-4-q12` | `bc63e151572b` | A | A | yes | `agree` | - |

Reasoning recorded before the key:

- **Q12 (A).** The stem holds cost, accessibility, nightly backup and the effect of a one-day loss equal across the four files, so availability and exposure cannot separate them. The one remaining difference that bears on monitoring is what the contents would let a reader do. The deck codes file lists keypad codes for crew-only doors, so its disclosure or alteration is the harmful case. Size (B), the rate of routine edits (C) and age (D) are attributes the stem gives, but none raises the harm from unauthorized access. C is the nearest rival, because frequent change can look like a reason to watch a file. The edits are routine and a cafe menu is public. No tie and no missing information.

The other 59 items and the FRQ keep their earlier full solves (P34). Compared with `reviews/exam-4/hashes-fable-r2.json`, the only item hash that changed is `exam-4-q12`, and `frq_hash` and `manifest_hash` are the same. No FRQ part is in scope, so there is no FRQ row. Q12 is declared `verification.kind: none`. That is right: no hook can decide which file contents count as sensitive (P12).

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
| Overall | 100 | lowest of 1 to 9 |

What each score rests on:

- **C1.** My saved answer equals the key. A is the only defensible option. Each option binds a file to a reason, and "storage space", "rate of routine edits" and "oldest" are not reasons for closer monitoring under any reading the stem leaves open. Every sentence of the explanation is true of the printed text: the stem does say that losing any file for a day would not delay sailings, and it does give size, edit rate and age to the other three files. `apcy validate` and `apcy verify exams/exam-4` pass (11 script-verified, 49 conceptual, Q12 among the conceptual).
- **C2.** The key depends on EK 5.6.B.2 in `specs/framework/unit-5.yaml`: "Sensitive or critical applications and data attract more attacks and warrant closer monitoring" (`depth: taught`, terms `criticality` and `sensitivity`). The stem removes the criticality half, so the sensitivity half decides, and nothing outside the index is needed to reject a distractor. The task is skill 3.B, picking a detection approach that suits the situation. `ai_support: none` is true. The item equals blueprint slot 12 in every conformed field, and the blueprint's `concept` was updated to `closer-monitoring-for-sensitive-data` in the same change. `medium` is honest but sits at the easy end: one inference (door codes are sensitive) and one rejection of a plausible rival (C). The framework and calibration files are unchanged since the certified commit `13f1685`.
- **C3.** All four options have the form "The X because Y", run from 54 to 62 characters, and the key is the shortest. No absolute word, and no stem word is repeated only in the key: the stem never says "sensitive". `judgment: true` fits a "best reflects" stem, and the stem prints the constraints that decide. `runner_up` C is the closest wrong option and its reason is sound. The four `option_evidence` lines are true of the printed text. Across the form the key is the unique longest option in 5 of 60 items, and each letter is the key 15 times. Two notes are under Observations.
- **C4.** The fingerprint (compare, scenario-fact, forward) matches no `avoid.mcq` entry. `apcy dupes` reports 0 failing, 0 waived and 0 reported pairs and 0 leak candidates over 385 items and 70 FRQ parts. I searched both sections by hand for a line that gives Q12 away or that Q12 gives away. The nearest text is the notice in Questions 53 to 55 (dome passwords moved into logged, encrypted storage) and Q20 (a visitor register as personal information). Neither states that sensitive contents decide where monitoring goes, and Q12 states nothing those items ask for. The cross-exam comparison is in its own section below.
- **C5.** `tests/test_exam_readme.py exam-4` exits 0, and my own recount from the 60 records agrees: 60 questions, 16 in 5 sets, units 7/10/13/14/16, skill categories 19/23/18, difficulty 14/31/15, keys 15 each, 4,048 seconds. The reading load rose from 6,439 to 6,448 words and the README says so. `blueprint conform --complete` and `keys check --complete` pass for exam 4 alone and for the five exams together, which also checks the reading-load mean and the 40-place key-grid distance. Q12 keeps its number, key letter, difficulty and 72 seconds, so the progression and the key grid did not move.
- **C6.** `frq.yaml` and `frq_hash` are unchanged, so my round-1 full solve and 14 of 14 stand. `apcy frq gate` passes. I read the 19 Section II pages again as text and saw nothing that differs.
- **C7.** 59 distinct LOs across 60 items, as before. Q12 is the only 5.6.B item, and the five 5.6 items ask five different things (decoy alert timing, which file to watch, a script alert, an audit sequence, a digest utility). The revision improves the spread inside the exam. Old Q12 turned on halted departures, the same kind of consequence that decides Q9 (boarding delay) and Q30 (cancelled sailing), both also set at Lowbell Ferry. New Q12 rules service impact out and turns on what the file holds. Q11 and Q12 sit side by side and both concern monitoring at the ferry, but Q11 is a budget calculation and Q12 is not. The key letter did not move.
- **C8.** Both changed pages seen at 160 dpi. `section-i.pdf` page 4 holds Q11, Q12 and Q13 with Q12 complete between them: five stem lines, four options, no clipping, no orphaned option. `explanations.pdf` page 3 holds Questions 9 to 12, and the Q12 entry matches the record line for line, with "Answer A". The explanation speaks to the student and holds no production note. The other 66 page hashes equal my round-2 inventory, so nothing reflowed. The seven LaTeX logs hold no overfull or underfull box.
- **C9.** Gate results are under Coverage. `registry check`, `lint safety` and `lint style` pass, so the new labels (deck codes file, fare table, cafe menu, harbor photo archive) break no namespace or style rule. The options are fragments and carry no final period, which matches the 19 fragment-option items on the form. The score is conditional on the orchestrator's full gate, as stated above.

## Findings

No finding. I have no open or disputed finding on this exam from earlier rounds: fable-r1-01 and fable-r1-02 were closed as `fixed` in round 2. `reviews/exam-4/disputes.md` does not exist.

## Cross-exam check for batch-astra-r1-08

Read only after my solve was saved.

**The old decision is gone.** The finding was that old Q12 and Exam 1 FRQ E(iii) both put a file whose corruption can halt transport ahead of material that staff can rebuild quickly. Old Q12 said a wrong entry in the clearance list "could halt departures" and that the other three files could be rebuilt "without interrupting service", and its key read "because service depends on its accuracy". New Q12 states that every file is backed up nightly and that losing any one for a day would not delay sailings. Service impact is now held equal, and the key reads "because its contents are sensitive".

**No new collision in the 5.6.B row.** After masking names and numbers:

| Exam | Item | Decision |
|---|---|---|
| 1 | Q58 (5.6.B.3) | Find the two missing action-and-class monitors against regulatory duties |
| 1 | FRQ E(iii) (5.6.B) | Choose a file set, a method and an alert condition, justified by the incident, sensitivity, operational value and cost |
| 2 | Q50 (5.6.B.3) | Apply a health-record clause to a read and an outside transfer |
| 3 | Q21 (5.6.B.1) | Cover three files by owner with DLP inside a budget |
| 4 | Q12 (5.6.B.2) | Pick the one file whose contents are sensitive, with cost, access and service impact equal |
| 5 | Q55 (5.6.B.1, 5.6.B.2) | Price two plans that cover every production-critical file |

The MCQ pairs each differ in at least two of task shape, evidence kind and direction (rule 1.4).

One residue is worth stating plainly. Exam 1 E(iii) still scores "the sensitivity of passenger data" as one of four required justifications, so the two cells share the sensitivity half of EK 5.6.B.2. I do not count that as the same decision. In E(iii) the ticket jobs are at once the damaged files, the restricted files and the files that stop a run, so the choice of file set is over-determined, and the point is earned by fitting a method and an alert to a budget. In Q12 sensitivity is the only thing that differs, and the work is rejecting three attributes that do not bear on it. The move also separates Q12 from Exam 5 Q55, which keeps the criticality half. Exam 4's plan fixes slot 12 to EK 5.6.B.2, and E(iii) uses both halves of that EK, so no 5.6.B.2 item could share nothing with it.

**Exam 3 Q47 (4.4.B.3).** My view is that the pairing does not matter. The two EKs are parallel sentences in the index (sensitive or critical endpoints for hybrid detection, sensitive or critical data for closer monitoring), so some echo is built into the framework. The decisions differ:

- Q47 reads a four-row table and must combine two criteria to choose a pair. Its runner-up picks the sensitive device and misses the critical one, so criticality is what separates the top two options.
- Q12 has no table, rules criticality out, and asks for one file against three irrelevant attributes.
- Both hold cost and exposure equal. That is ordinary control of variables, not a reused stimulus trick.

The pairing is also not new. Old Q12 matched the criticality half of Q47 to the same degree that new Q12 matches the sensitivity half. A student who has read the Q47 explanation meets the same principle in Q12, which is true of any two items on parallel EKs. I would not deduct at the batch stage for it.

## Observations (no deduction)

1. **"Fare table" echoes Exam 1.** Exam 1 FRQ S2 makes "Fare notices" the public, replaceable file set that E(iii) passes over, and `fares.txt` is in the Exam 1 namespace. New Q12 introduces "the fare table" as distractor B; old Q12 had "the brochure index" there. Both are transport operators. This is a description, not a registered file name, `apcy registry check` passes, and names are masked for the P20 comparison, so it breaks no rule. It is a small surface echo with the very part this revision was meant to move away from. If Q12 is ever touched again, a label with no Exam 1 counterpart would be cleaner. It does not justify another round by itself.
2. **Tag name.** `edit-rate-as-impact` kept its old name while the other two tags became `-as-sensitivity`. It still names the error C invites, which is reading a busy file as one with more at stake.
3. **Odd one out.** The three distractor reasons each restate a superlative from the stem (largest, most often, oldest), and the key's reason names a category. The item is on the easy side of `medium` partly for that reason. Old Q12 had the same structure, and the stem gives each file exactly one attribute, so I treat it as inherent in the design and not as a cue.
4. **"Menu" recurs.** Exam 5 Q55 also uses menu files as the low-value material in a 5.6.B item. That was true of old Q12 as well.

## Coverage

| Material | Coverage |
|---|---|
| `section-i.pdf` | pages 1 to 22 read as text. Page 4 inspected at 160 dpi and Q12 solved from it |
| `section-ii.pdf` | pages 1 to 19 read as text: sources S1 to S6 and all 14 prompts |
| `explanations.pdf` | page 3 inspected at 160 dpi and compared line by line with the Q12 record |
| `answer-key.pdf` | page 1 read as text. Q12 is A, 3.B, 5.6.B, medium |
| Other pages | not inspected again. Their 66 hashes equal the inventory of my round 2, where I saw all 68 pages |
| Records | `items/q12.yaml` in full and its diff in `f512bd7`. The diff of `exams/exam-4`, `blueprints/` and `specs/` from `a5d6c5b` to `68108db`. Counts, keys, options and fingerprints of all 60 records by script. `README.md` and `page-proof.md` |
| Other exams | Exam 1 Q58 and FRQ S2, S6 and E(iii). Exam 2 Q48 and Q50. Exam 3 Q21 and Q47. Exam 5 Q17 and Q55. A search of all five exams for sensitivity wording |
| Clean references | `specs/framework/unit-5.yaml` (LO 5.6.B), `unit-4.yaml` (EK 4.4.B.3), `skills.yaml` (3.B), `specs/calibration.yaml` (`avoid.mcq`). All unchanged since `13f1685`, the commit the wall log certifies |

Criterion 8 covers 2 of 2 changed pages. The seven PDFs in the bundle are byte-identical to `build/exam-4/pdf/`. The 68 page hashes in the ledger round are the rows of `build/exam-4/pdf/pages.json` from this build.

Commands run at `68108db` and their results:

| Command | Result |
|---|---|
| Compile and render in the PDF container | 0 render failures |
| `uv run apcy council next exam-4` | stage `fable`, scope `changed`, 1 item, 2 pages, no unresolved finding |
| `uv run apcy validate` on exams 1 to 5 | ok, each |
| `uv run apcy verify` on exams 1 to 5 | ok: 21, 14, 15, 11 and 22 script-verified |
| `uv run apcy dupes` | 0 failing, 0 waived, 0 reported, 0 leak candidates |
| `uv run apcy blueprint conform --complete` on exams 1 to 5, singly and together | ok |
| `uv run apcy keys check --complete` on exams 1 to 5, singly and together | ok |
| `uv run apcy blueprint check` | ok, 5 blueprints |
| `uv run apcy compile exams/exam-4` and `--check` | ok. `hashes.json` identical to the container build |
| `uv run python tests/test_exam_readme.py exam-4` | exit 0, every README count and hash matches |
| `uv run pytest -q tests/test_exam_readme.py` | 7 passed |
| `uv run apcy frq gate` | every `frq.yaml` passes |
| `uv run apcy registry check`, `lint safety`, `lint style` | passed. 3 style warnings, all in fixtures |
| `uv run apcy framework check` | ok |
| `uv run apcy guard` | passes on the tracked tree (see below) |

Not run, and why:

- `make setup && make check`: not run, under step 4a and the task instructions. This commit has no published `verified-content` or `verified-guard` status. The orchestrator runs the full local gate on the PR before merge, and criterion 9 at 100 depends on that run passing.
- The exam README's ENV-PDF qualification script (`qualify-pdf.sh`): not run this round. The container compile and render stood in for it.
- No mutation or permutation sweeps, under step 4a.
- `uv run apcy guard` fails in place only on the rendered PDFs under my untracked, git-ignored `build/` directory. With `build/` moved aside it passes, and I then moved `build/` back unchanged.

Process disclosures:

- After my solve was saved and my own view of the cross-exam question was formed, I read the cross-exam passages of `reviews/exam-4/astra-r7.md` and `reviews/exam-4/opus-r4.md` and the header of the Opus report for format. Both reach the same answer to Q12 and the same view of Exam 1 E(iii) and Exam 3 Q47. Neither changed a solve or a score. Neither mentions observation 1.

Nothing in scope was left uncovered.

## Ledger entry

One round appended to `reviews/exam-4/ledger.yaml`:

```yaml
- stage: fable
  reviewer_model: claude-fable-5-2
  date: '2026-12-20'
  exam_hash: 544ffa83d8a916f76ffaefc28374bff6c98dd377b2336ae4c3712e307d8641d0
  scores: {'1': 100, '2': 100, '3': 100, '4': 100, '5': 100, '6': 100, '7': 100, '8': 100, '9': 100, overall: 100}
  covered_items:
  - {id: exam-4-q12, hash: bc63e151572bd404db30271b2125d6b6897fd8f8d2624542b56ff0d95692a4bf, full_solve: true}
  findings: []
  report: reviews/exam-4/fable-r3.md
  pages: the 68 rows of build/exam-4/pdf/pages.json
```
