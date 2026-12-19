# Exam 1 — Fable round 2

## 1. Header

| Field | Value |
|---|---|
| Exam | `exam-1` (Practice Exam 1) |
| Stage and round | Fable, round 2 (changed-item re-review, P29–P34) |
| Reviewer model | `claude-fable-5-2` |
| Date | 2026-12-19 |
| Commit | `25e9c95d112bc289ce706cc4668f38e135cf1b46` |
| `exam_hash` | `a282153edfa8b46dd639c342fa850977d41bea3f59fb25bdd027e6a18dfc373d` |
| `frq_hash` | `c4cf7bdc6b882497a8674d372c35067aca6f9c85ebc343302b20ed7c88b2809c` |
| `hashes.json` sha256 | `ab8894a19ad74fa8e0bf897a15de944a8cac84007ca4f6459e821d02579ae1a6` |
| PDF inventory digest (sha256 of `SHA256SUMS`) | `cd65d923675d1a999963ed95ec301a1f5e0236390f6807551982afd0c0b69e2b` |
| Review brief sha256 | `ddc09a4708754c76dd16d561d0c0ddb4e84121534f96fc376837e4b983eddd27` |
| Scope | `changed`. Item: `frq`. Pages: `section-ii.pdf` 2, 6, 7 and `scoring-guidelines.pdf` 1. Removed pages: none. Criteria re-scored: 1 to 9 and Overall. Earlier findings rechecked: `fable-r1-01`, `fable-r1-02`. |

**Result.** Both round-1 findings are fixed. No new finding. My blind response earns 14 of 14 under the guidelines. All nine criteria and Overall are 100. Two coverage limits for criterion 9 are stated in section 5 and need the orchestrator's attention.

### Clean-room attestation

- I am a clean-room agent under ROOM-CLEAN. I worked only from files inside the frozen source tree at the commit above, the frozen PDF output beside it, and my own general knowledge.
- I did not open, search for or fetch the course and exam description or text extracted from it, any scratchpad discovery file, any folder of reference screenshots, any third-party exam-app clone or its code, the real exam app, its screenshots, help pages or published guides. I asked no other agent to summarize those. I followed no source locator in the specs.
- I did not open `audits/`, the live checkout, any file under `reviews/`, any earlier report, any outside source or GitHub, and I started no delegate. The only prior-round content I used is the two finding rows in `fable-after-freeze.json`, opened after the freeze.
- I wrote only under `src/build/fable-r2/`, with `TMPDIR` set there. After every command batch I checked that no file outside that folder was newer than the freeze marker; none was.
- I edited no ledger.
- The clean specs were sufficient. I report no gap that needed outside material.

### Solve-before-key attestation

- I wrote a response to all fourteen subparts from `section-ii.pdf` alone before opening any sealed file, item record, package, blueprint, verification output or prior finding.
- The response, fourteen tentative scores, the solve table and my pre-key objections were hashed and made read-only at 2026-12-19T10:25:25Z. The scoring guidelines and `fable-after-freeze.json` were first opened after that. I did not change any of the four files afterwards.

| Frozen file (under `build/fable-r2/blind/`) | sha256 |
|---|---|
| `frq-response.md` | `4fec24768f96f0c617261a01f67dcd9cf53fa736e67f715ba1e1586e296b13c2` |
| `tentative-scores.yaml` | `ea368205de1881c999ee32df7da75afd8e15e113ef0abe551acaabb0177119d4` |
| `solve-table.yaml` | `99910224390aeaeb1a3b86c7f7e531387a4302d8a6b8452103565e37e44821b1` |
| `prekey-objections.md` | `0484bd9009695a912b26ee14124d64622ac0b1c3732f8aa50da5960b222f6b04` |
| `FREEZE.sha256` (the four lines above) | `bb5ce003699ebce5249f84b957d89e57ebbf7f4a292b9b4b7956ff7e087dcb47` |

## 2. Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| FRQ | `frq` | `c4cf7bdc6b88` | Blind response, section 7 | Scoring guidelines, 14 points | yes | agree | - |

The 60 multiple-choice items are outside this round's scope. Their round-1 full solves carry over under P34 because `council next` scopes only `frq`. I re-read all 60 for criteria 5, 7 and 9 but did not re-solve them.

Points for my blind response, before and after reading the guidelines:

| Part | Verb | Skill | LO | My answer in brief | Tentative | After guidelines | Verdict |
|---|---|---|---|---|---|---|---|
| A(i) | Determine | 3.D | 4.4.D | Online. Five failures for `ipike` two seconds apart on one connection (S1 6–10); the program submitted list entries to the service (S2 2) | 1/1 | 1/1 | agree |
| A(ii) | Identify | 3.D | 1.2.B, 4.4.D | Second list; `ipike`; process 864; family names | 1/1 | 1/1 | agree |
| B(i) | Explain | 2.A | 4.2.D | Four tests, then a five-minute lock, repeated; count spans connections; rate falls from about 30 a minute to about 4 per cycle | 1/1 | 1/1 | agree |
| B(ii) | Describe | 2.B | 4.2.C, 4.2.D | Lock after the third failure: 06:40:05 triggers, 06:40:07 retry refused. Add a possession factor to the password | 1/1 | 1/1 | agree |
| C(i) | Identify | 2.C | 5.2.D | `release.csv`; the `w` in the others triplet of `-rw-rw-rw-` | 1/1 | 1/1 | agree |
| C(ii) | Explain | 2.C | 5.2.D | Removing others' write leaves only owner and group able to change the order; an outsider could now reorder or delete job numbers | 1/1 | 1/1 | agree |
| C(iii) | Write | 2.D | 5.2.D | `chmod 664 release.csv` | 1/1 | 1/1 | agree |
| D(i) | Determine | 2.C | 4.3.D | Agrees. Rules 20, 30 and 40 match; Rule 20 is first; Allow | 1/1 | 1/1 | agree |
| D(ii) | Describe | 2.D | 4.3.D | Rule 20 source ALL becomes 10.51.6.52; Rule 10 kept; Rule 40 last; printer and desk allowed, all else denied | 1/1 | 1/1 | agree |
| D(iii) | Explain | 2.C | 4.3.D | TCP 631: Rule 10, ALLOW unchanged. UDP 631: the inserted rule decides in place of Rule 40, BLOCK unchanged | 1/1 | 1/1 | agree |
| E(i) | Identify | 3.D | 4.1.B, 4.4.A | Ransomware; the notice demands payment for the key to unlock the files | 1/1 | 1/1 | agree |
| E(ii) | Describe | 3.D | 4.4.A | 06:43:10, 24 jobs; 06:43:18, 36 more; notice 3 seconds after the second report | 1/1 | 1/1 | agree |
| E(iii) | Determine | 3.B | 5.6.B | Ticket jobs; comparison with the protected approval copy; alert on any difference; 2 h fits 3 h, 4 h and 6 h do not | 1/1 | 1/1 | agree |
| E(iv) | Explain | 2.A | 4.3.B | Quarantine isolates `seal.bin` so it cannot run or be opened, and keeps it on the server | 1/1 | 1/1 | agree |
| Total | | | | | 14/14 | 14/14 | |

## 3. Scores

| Criterion | Score | Findings that lowered it | Basis this round |
|---|---|---|---|
| 1 Item correctness | 100 | - | FRQ re-solved in full and every computable result recomputed by hand; 60 MCQ solves carried |
| 2 Framework alignment and calibration | 100 | - (`fable-r1-01` fixed) | Each of the 14 parts traced to its LO and skill action in the clean index |
| 3 Distractor quality and answer spotting | 100 | - | No MCQ changed; carried. `keys check --complete` and `lint style` pass |
| 4 Novelty and leakage | 100 | - | FRQ parts compared with each other, with Section I and with `avoid.frq`; `dupes.md` and `leaks.md` regenerated and read |
| 5 Whole-exam construction | 100 | - | Whole exam re-read; counts, timings, weights and key grid recounted |
| 6 FRQ and scoring guidelines | 100 | - (`fable-r1-02` fixed) | Own response scored; all 14 criteria checked against the printed prompts |
| 7 Diversity inside the exam | 100 | - | Whole exam re-read and grouped |
| 8 Presentation | 100 | - | The four changed pages seen; 61 unchanged pages carried |
| 9 Other findings | 100 | - | README commands and gates; see the two limits in section 5 |
| Overall | 100 | - | Lowest of 1 to 9 |

## 4. Findings

### Earlier findings (P30)

**`fable-r1-01`** — criterion 2, FRQ E(i). Round-1 status: open. **New status: fixed.**

- Round-1 finding: E(i) scores a malware-category decision that rests on LO 4.1.B (EK 4.1.B.2), but the part listed only 4.4.A and `assessed_lo` omitted 4.1.B.
- Scope set from the id and location only. I solved E(i) blind first (ransomware; payment demanded for the key) and read no solution before the freeze.
- What I opened: `exams/exam-1/frq.yaml` part E(i) and `assessed_lo`; `blueprints/exam-1.yaml` and `blueprints/frq-matrix.yaml` part E(i); `specs/framework/unit-4.yaml` LOs 4.1.B and 4.4.A.
- What I found: part E(i) now has `lo: [4.1.B, 4.4.A]`. `assessed_lo` now lists 4.1.B and equals the union of the parts' LOs (ten LOs; recomputed). The blueprint and the FRQ matrix carry the same two LOs for E(i), and my field-by-field comparison of record and plan found no difference in part, verb, skill, LO or fingerprint.
- Why it holds (rules 2.4, 4.13): EK 4.1.B.2 states that ransomware encrypts files and usually offers a decryption key for payment, which is the fact the classification needs. LO 4.4.A holds its own assessed action, because the student must select the system-log entry (S6 row 8) that reveals the activity. Skill 3.D ("examine digital evidence to find an attack and say what kind it is") is the action asked.
- The printed prompt and guideline for E(i) did not change; scoring guidelines page 6 is not in the changed-page list.

**`fable-r1-02`** — criterion 6, FRQ A(i) and A(ii). Round-1 status: open. **New status: fixed.**

- Round-1 finding: A(i) and A(ii) both scored recognising the tailored second list, so one misreading of S2 rows 1–2 was charged twice (rule 4.10).
- Scope set from the id and location only. I solved A(i) and A(ii) blind first and read no solution before the freeze.
- What I opened: Section II pages 2, 6 and 7; scoring guidelines page 1; `exams/exam-1/frq.yaml` parts A(i) and A(ii) (prompt, earn rule, no-earn rule, four examples each, notes, evidence rows).
- What I found:
  - A(i) now asks whether the program tested guesses online or offline, supported by the S1 sign-in pattern and the S2 finding about what the program did with the entries. Its earn rule scores the method and those two pieces of support. Its note says to credit the method and evidence even if the response names the first list, to score the choice and contents of the list only in A(ii), and that a formal attack name, count, account and process number are optional.
  - A(ii) now asks which list was linked to the failures, the account and process number, and one kind of information tying the list to the account holder. Its note says to award the point even if A(i) calls the tests offline or omits the sign-in pattern.
  - Tested with two wrong readings. A response that names the first list loses A(ii) only. A response that calls the testing offline loses A(i) only. Neither error is charged twice.
  - Each scored behaviour is asked for in its own printed prompt (rule 4.7). The cited rows hold their evidence: S1 rows 6–10 are the five `ipike` failures on `release[864]`; S2 row 2 states the submission to the service and the second list; S2 row 1 gives family names and anniversaries.
  - Each no-earn example fails for the reason its rule gives. "It was online because the service logged five failures for one account" omits the program's action. "Process 864 checked guesses for ipike from the second list" omits a kind of personal information.

### New findings

None. Every verdict is `agree`.

### Observations with no deduction

These are not findings. I record them so a later reader can see they were considered.

1. **B(ii) earn-rule wording.** The +1 line says "a retry before the fourth failure". Read alone, that could seem to exclude a threshold of three, which stops the 06:40:07 attempt, the one that is the fourth failure in the log. The no-earn rule ("leaves all four early checks possible"), the second earn example (threshold of three) and the scorer note settle it: stopping the fourth check or an earlier one earns. I found no response the rule would mis-score.
2. **"Link" in S2.** The S2 caption says investigators established no link between the sign-in attempts, the 10.51.6.49 connections and the later damage. A(ii) asks which list investigators "linked to the repeated failures". The caption denies a link among three events; row 2 states the list-to-account match. No guideline relies on the caption, and the two sentences do not conflict.
3. **Shared file names inside the exam's namespace.** `seal.bin` appears in Q6 as an encrypted file and in S6 as the flagged file; `release.csv` appears in Q60; `fares.txt` and `shifts.log` appear in Q7. None states or points to an FRQ answer or the reverse (rule 1.7). These items and S5/S6 did not change this round.
4. **Batch cells the change touches (P31).** Not scored here; batch diversity belongs to the batch round.
   - Row 4.1.B now includes exam-1 E(i) (identify ransomware from the payment demand in a log). Exam-3 Q53 on the same LO compares two described programs, one of which is ransomware recognised by encryption and payment for the key. The ransomware recognition overlaps; the decisions differ (free-response classification from a log entry against a two-program comparison whose discriminating half is logic bomb against worm or spyware).
   - Row 4.4.D: exam-1 A(i) decides online against offline from a single-account failure burst plus a submissions finding. Exam-3 Q25 reads a single-account failure burst as online guessing against benign explanations. Exam-4 B(i–ii) is the offline mirror. I read these as different decisions, but they sit close and the batch reviewer should look at them with the changed A(i) in hand.
   - Row 1.2.B: exam-1 A(ii) against exam-4 Q8 (source of a tailored guess list). Different decisions.
   - FRQ matrix: device, password-attack variant, second attack, firewall failure and permission task still differ across all five exams.

## 5. Coverage

### Read in full

| Material | Coverage |
|---|---|
| `section-ii.pdf` | All 19 pages as text for the blind solve. Pages 2, 6 and 7 inspected as rendered images; page 3 viewed for a layout comparison |
| `scoring-guidelines.pdf` | All 7 pages as text after the freeze. Page 1 inspected as a rendered image |
| `section-i.pdf` | All 20 pages as text, for criteria 5, 7 and 9 and for leakage against the changed parts |
| `answer-key.pdf`, `answer-sheet.pdf`, `score-worksheet.pdf` | All pages as text (2, 1 and 1), for criterion 5 |
| `exams/exam-1/frq.yaml` | Whole record: six sources, fourteen parts with every rule, example, note, evidence row and verification block |
| `exams/exam-1/README.md`, `manifest.yaml`; root `README.md` | Whole files |
| `blueprints/exam-1.yaml` (FRQ plan, skill split), `blueprints/frq-matrix.yaml` | FRQ plan and all five matrix rows |
| `specs/framework/unit-1.yaml`, `unit-4.yaml`, `unit-5.yaml` | The ten assessed LOs with all their EKs, plus neighbouring LOs 4.1.A, 4.2.A, 4.2.B, 4.3.A, 4.3.C, 4.4.B, 4.4.C, 5.6.A, 5.6.C, 5.6.D |
| `specs/framework/skills.yaml`, `specs/scope-boundaries.md`, `specs/exam-format.md` | Whole files |
| `specs/calibration.yaml` | `avoid` block and the firewall-log grammar only |
| `docs/drafting/review-brief.md`, `content-rules.md`, `blueprint-rules.md`, `review-inventory.md`; `docs/clean-room/wall-log.md` | Whole files |
| All 60 item records | Read by script for the recount (unit, topic, LO, skill, key, difficulty, time, set, fingerprint); Q7 read in full |
| Other exams | Five item records and three FRQ parts in the batch cells the change touches (exam-2 Q57; exam-3 Q25, Q53, B(i); exam-4 Q8, B(i), B(ii); exam-5 Q5) |

### Not read this round

- `explanations.pdf` (15 pages). Its pages are unchanged and carry from round 1.
- The 61 unchanged pages were not re-inspected as images. Criterion 8 this round covers the four changed pages only (P33).
- The 60 multiple-choice items were not re-solved (P34).
- `reviews/`, `audits/`, earlier reports and disputes: not opened, as instructed. I therefore could not compare item or page hashes with round 1 myself and took the changed scope from `verified-scope.json` and `apcy council next`.
- `guard.log` and `make.log`: not among my inputs. Only their digests appear in `build-evidence.json`.

### Criterion notes

**C1.** Recomputed by hand from the printed sources: all ten S4 lines against S3 (every recorded verdict follows; line 4 matches Rules 20, 30 and 40 and Rule 20 decides); the D(iii) test table (TCP 631 from 10.51.6.17 still Rule 10, allow; UDP 631 moves from Rule 40 to the inserted rule, still blocked); 666 less others' write is 664; 24 + 36 = 60; 06:43:21 − 06:43:18 = 3 s; five failures in eight seconds; fourth failure at 06:40:07 so the proposal first blocks 06:40:09; 2 h against 3 h, 4 h and 6 h. Cross-source timeline holds: each desk connection in S4 precedes its first S1 check by one to four seconds; the 10.51.6.49 connection has no password check; `release.csv` 06:41 in S5 against 06:41:40 in S6; `fares.txt` revised after the 06:42 listing. `apcy verify exams/exam-1`: 22 script-verified, 38 conceptual. `apcy frq check`: passes, 3 script-verified (C(iii), D(i), D(iii)), 11 judgment-only; the eleven do need judgment. One defensible answer for every part, with the valid alternatives credited (numeric and symbolic `chmod`, thresholds of two or three or a delay, any non-knowledge factor, keeping or deleting Rule 30).

**C2.** Skill and LO action for each part, against `skills.yaml` and the unit files:

| Part | Skill action | LO action and deciding EK |
|---|---|---|
| A(i) | 3.D examine evidence and say what kind of attack | 4.4.D; 4.4.D.1 (repeated failures for one account indicate online guessing) and 4.4.D.5 (logs cannot show offline guesses). Reachable inside 4.4.D without 4.2.B |
| A(ii) | 3.D | 1.2.B.2 (tailored dictionary from personal details) and 4.4.D (account and process in the sign-in record) |
| B(i) | 2.A explain why a safeguard lowers risk | 4.2.D.5 (lockout limits repeated guessing) |
| B(ii) | 2.B choose overlapping safeguards | 4.2.D.5 (threshold) and 4.2.C.1–4.2.C.6 (a different kind of factor) |
| C(i) | 2.C assess what a control actually permits | 5.2.D.2, 5.2.D.3 |
| C(ii) | 2.C | 5.2.D.2, 5.2.D.3 |
| C(iii) | 2.D put a mitigation in place | 5.2.D.5–5.2.D.7; `chmod` is a taught command |
| D(i) | 2.C | 4.3.D.2 (first match), 4.3.D.4 |
| D(ii) | 2.D | 4.3.D.2–4.3.D.4; a description, no vendor syntax |
| D(iii) | 2.C | 4.3.D.2, 4.3.D.4 |
| E(i) | 3.D | 4.1.B.2 and 4.4.A.1 |
| E(ii) | 3.D | 4.4.A.1 (logs reconstruct events during an incident) |
| E(iii) | 3.B pick a detection approach for the situation | 5.6.B.1, 5.6.B.2; S2 row 10 supplies what each tool does |
| E(iv) | 2.A | 4.3.B.1, 4.3.B.2 |

Nothing a point needs lies outside the index. No `not_taught` term or absent-depth item is required. Skills are in categories 2 and 3. `assessed_skills` equals the set of part skills. The S4 lines follow the firewall-log grammar in `calibration.yaml`. `apcy blueprint conform --complete exams/exam-1`, `apcy validate exams/exam-1` and `apcy framework check` pass.

**C4.** `apcy dupes` over the bank, written to my folder: 385 items, 70 FRQ parts, 0 failing, 0 waived, 0 reported, 0 leak candidates; both reports read. `avoid.frq` is a Linux web server with an online password attack and directory traversal; this FRQ is a print server with tailored online guessing and ransomware. Parts on one LO ask different decisions (A(i)/A(ii); B(i)/B(ii); C(i–iii); D(i–iii); E(i)/E(ii)). Section I items on the FRQ's LOs (Q1, Q3, Q7, Q8, Q37, Q48, Q50, Q54, Q58, Q59) and Q5, Q6, Q24–26, Q28, Q30, Q51–53, Q60 were read against the changed parts; none states or points to an FRQ answer, and no FRQ prompt gives away a Section I key.

**C5.** Recounted from the records: units 6/10/14/14/16; all 24 topics present, none above 5; no LO more than twice; skills 18/24/18 with every letter at or above 15% of its category; four `output-review` items; five sets (Q15–17, Q24–26, Q32–34, Q40–43, Q51–53), 16 set questions, no set on one letter; keys 15 each, longest run 2; difficulty 16/29/15, first eight medium, hard per quarter 3/3/5/4; 4,003 estimated seconds against 4,400; key unique-longest in 7 of 60. The printed key equals the records at all 60 positions. Directions give 80 minutes for 60 questions and 50 minutes for six sources and five parts; the worksheet weights 70% and 30% and its worked example is right (37/60 and 9/14 give 62.45%). The exam README labels its design values as R6 assumptions and says timing is unvalidated. The FRQ equals its plan in device, source kinds and order, parts, verbs, skills, LOs and the 2/2/3/3/4 split. `blueprint check`, `blueprint conform --complete`, `keys check --complete`, `validate` and `compile --check` pass. Stimulus mix and reading load (5,956 words) are taken from the passing conform gate and the README test, not recounted by hand.

**C6.** All 14 criteria: one earn rule worth one point each, one no-earn rule, two earn and two no-earn examples per part; part points sum to 2/2/3/3/4. Every scored behaviour is in its printed prompt. Every note states independence. The model response earns each point. Each no-earn example falls on the right side for the stated reason. C(iii) is the Write criterion and its model command equals the computed `verification.command`. Nine parts need two or more sources read together (A(i), A(ii), B(ii), C(ii), C(iii), D(i), D(ii), D(iii), E(iii)). My pre-key objections 2 to 8 were each answered by the guidelines (section 8).

**C7.** Read whole and grouped: 59 distinct LOs over 60 items; six organizations; firewall work in Q33, Q34, Q50 and D(i–iii) asks six different decisions; permission work in Q7 and C(i–iii) four; password work in Q5, Q8, Q28, Q30, Q59 and A–B different decisions; digest work in Q10, Q52, Q53, Q60 different. The risk-register stems (Q21, Q31, Q40, Q57) reach different ratings from different evidence. Key letters do not follow content.

**C8.** `section-ii.pdf` page 2: ten-row S2 table, row labels 1–10, no clipping, wrapped cells legible, page number and running head correct. Pages 6 and 7: part label, point value, verb, prompt and ruled response space. `scoring-guidelines.pdf` page 1: A(i) and A(ii) with +1 and 0 lines, model response, examples, evidence and scorer note; text equals the record; no production note. The double rule under each source table is the house style (same on page 3). My own 150 dpi render of page 2 is byte-identical to `images/section-ii-02.png`. `sha256sum -c SHA256SUMS` passes for all 74 files.

**C9.** Results recorded:

| Command | Run by | Result |
|---|---|---|
| `uv sync --locked && uv run --locked apcy guard` | Parent, clean source (`build-evidence.json`) | pass |
| `make setup && make check` | Parent, clean source | pass; 4,425 passed, 24 skipped; 22 gates listed |
| ENV-PDF `qualify-pdf.sh TARGET=exam EXAM=exam-1` | Parent; I read `offline.log` (digest matches the evidence file) | 42 render checks, 0 failures |
| `sha256sum -c SHA256SUMS` | Parent and me | pass |
| `apcy validate exams/exam-1` | Me | ok |
| `apcy verify exams/exam-1` | Me | ok, 22 + 38 |
| `apcy blueprint conform --complete exams/exam-1` | Me | ok |
| `apcy keys check --complete exams/exam-1` | Me | ok |
| `apcy compile exams/exam-1 -o <my folder>` and `--check` | Me | ok; `hashes.json`, `package.json`, `key.csv` byte-identical to the bundle build |
| `python tests/test_exam_readme.py` | Me | pass |
| `apcy registry check`, `lint safety`, `lint style` | Me | pass (style warnings only in exam-3 and fixtures) |
| `apcy frq gate`, `blueprint check`, `framework check`, `dupes`, `council check` | Me | pass |
| `tools/readme_counts.py --check`, `ruff check --no-cache` | Me | pass |
| `pytest` on `test_exam_1_evidence`, `test_exam_plans`, `test_frq`, `test_exam_readme`, `test_council` | Me | 379 passed |
| `pytest` on `test_project_readme`, `test_release_archive`, `test_release_final`, `test_release_workflow` | Me | 117 passed, 1 skipped |

I ran the `apcy` commands through `src/.venv/bin/apcy` (Python 3.12.13), not `uv run`, so nothing was synced or written outside my folder. README counts: 300 items and 5 FRQs agree with the `dupes` unit count (385 = 300 + 85 drill items; 70 FRQ parts). Identifiers are the exam's own (registry check); addresses are private or documentation ranges; the FRQ is defensive and holds no exploit detail; student-facing pages hold no key, hook name or production note.

**Two limits on criterion 9.**

1. I did not run `make setup`, `make check` or `apcy guard` myself. Guard must not run over this tree because it holds generated PDFs, and the full suite writes outside my folder. I rely on the parent's `build-evidence.json` for those three, as instructed. I could check `offline.log` against its recorded digest but not `guard.log` or `make.log`.
2. The root README has three command blocks. The third, the fixture release rehearsal (`apcy release build --proofs … ` and `apcy release check …`), was not run by me and is not in the parent's evidence. Its stated context needs the pinned Docker print environment, Node and a clean checkout, none of which this room allows. Following the content-rules provision for a gate that is unavailable, I checked it by hand: both subcommands accept the options the README uses, the README fences equal the registered command list (`test_project_readme`), and the release tests pass. The block renders the `fx-full` fixture and the study booklets and does not touch exam-1. I scored criterion 9 on that basis. If the orchestrator reads C9.1 as requiring a live run of that block for an exam round, criterion 9 and Overall should be treated as unset until one is supplied.

### Other limits

- The frozen tree has no Git metadata, so I could not confirm that the spec files match the commit the wall log certifies (`13f1685`). The wall log records no reopened certification, and `apcy framework check` passes.
- Before the freeze I opened `../commit`, `../next.json` and `../status.json`, which the task did not name. They hold the commit, the scope and stage status with prior score numbers, and no answer content. After the freeze I ran `apcy council status`, `next` and `check`, which read the ledger internally; I opened no file under `reviews/` and saw only its file names in one directory listing.
- A whole-build clearance still rests on the batch round and the C0 audits, which this report does not cover (P4).

## 6. Ledger entry

The same round is in `build/fable-r2/round.yaml` (sha256 `78dc53f6dbca4dc5789d86c6e5a7d3dfcca3bff88a637099123659f3cec102ac`), validated against `$defs/round` of `schemas/review-ledger.schema.json`. It is bare and starts with `stage`, for the parent to place under `rounds:` in `reviews/exam-1/ledger.yaml`. I edited no ledger.

```yaml
stage: fable
reviewer_model: claude-fable-5-2
date: 2026-12-19
exam_hash: a282153edfa8b46dd639c342fa850977d41bea3f59fb25bdd027e6a18dfc373d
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
  - {id: frq, hash: c4cf7bdc6b882497a8674d372c35067aca6f9c85ebc343302b20ed7c88b2809c, full_solve: true}
findings:
  - {id: fable-r1-01, status: fixed, item: frq, criterion: "2", summary: "FRQ E(i) now lists LO 4.1.B with 4.4.A and assessed_lo includes 4.1.B, so the malware-category decision is tagged to the LO it rests on"}
  - {id: fable-r1-02, status: fixed, item: frq, criterion: "6", summary: "FRQ A(i) now scores only the online testing method and A(ii) only the list, account and process link, with notes making each point independent of the other"}
report: reviews/exam-1/fable-r2.md
pages:
  - {document: section-i.pdf, page: 1, sha256: a9e262522d8bad577704d9c3788a1c56b2f18e5c49803508e34418645b450393}
  - {document: section-i.pdf, page: 2, sha256: 55fc2308241692c80c14a9728bb3f5652f6c0d7ff633d2eb8a5977b6ac7e5c20}
  - {document: section-i.pdf, page: 3, sha256: c6aed6b24a29b434fd921536f84fe3b723c7d33e9c94d8821cb89d35a09d7df3}
  - {document: section-i.pdf, page: 4, sha256: f7c157b1ea70eabfe18036d5569ffdbab3942e6597a34b452e00563918774052}
  - {document: section-i.pdf, page: 5, sha256: fc33178efeab7d75a24043ad47b74c862069f561e572846a61d4b270487a8b2c}
  - {document: section-i.pdf, page: 6, sha256: 7d6007aefc44b3068009d76475bfbe8b7e8e09718510aaea9c53cd9d41047c7d}
  - {document: section-i.pdf, page: 7, sha256: 7902069e8fe881557696f2174a772bdbd9bf0639fcd7e20637abf146a82675bc}
  - {document: section-i.pdf, page: 8, sha256: 029b08cc152dc5b33d8d9c289aa58ea985c7ca459d0cc64d3897f46b0a2c7e36}
  - {document: section-i.pdf, page: 9, sha256: edb7d98dd9189eec4b16bc2290ace6c0a675020e59608dfe2f8c3b70587c4d47}
  - {document: section-i.pdf, page: 10, sha256: f6f5a28418f001d04c28c617c26551351454e8371061f7c2facc2acd505df6d0}
  - {document: section-i.pdf, page: 11, sha256: a91c3721c8c2df815a21daecb942c5099bd580bf89c722fc43aaf47f98e42022}
  - {document: section-i.pdf, page: 12, sha256: 495db4d6685c32169ab7f257520d45072a9ac8edf9015eda0f088c0110603ff7}
  - {document: section-i.pdf, page: 13, sha256: 232b747ea01a4d2f4d429ae4bb9bda5dc01c3774225564d6125bc4a9c75b6db7}
  - {document: section-i.pdf, page: 14, sha256: b8e9bb1dd5bc8795b697217f7d7abd65b9e5ed3f5672bcd6d5860a13105c62cb}
  - {document: section-i.pdf, page: 15, sha256: 36993499536df02a5e1f47344d12034eedf590130889ebdf6f82608b49a9bb91}
  - {document: section-i.pdf, page: 16, sha256: ec84f559a350a216b90ae13ca5dfc11a7c4c89fd488b842c088e58d7d86bc4d6}
  - {document: section-i.pdf, page: 17, sha256: 022e2e686114d1a3e39fa99100c425f5ab4c1a1a61bba7b3b21acc23fad6d9a7}
  - {document: section-i.pdf, page: 18, sha256: c7c689ed8941456f053c1d95e0af8dd4a5d559ae9004466672746800bdc07893}
  - {document: section-i.pdf, page: 19, sha256: 59e580181a44bccfab535935bf91e6f6b6c1e3d83a80b1ede8e24e48c9ee01d7}
  - {document: section-i.pdf, page: 20, sha256: f525e375f996935c2937e0245ac9f8bacfd8053aa7b723e8936e68bc1ce9ba62}
  - {document: section-ii.pdf, page: 1, sha256: 15c22e444080852bff979aa4b83c94cb83fef1627b26b520a50b784b3212ab1b}
  - {document: section-ii.pdf, page: 2, sha256: 5a00c7a29a90c073087e6470c33902bfba9ec7fc20ee455e959b1c2c3970f26b}
  - {document: section-ii.pdf, page: 3, sha256: fb53d2aa673266319b7c2d249d3216de6094e9a0757e77dccf2a2ebe642de035}
  - {document: section-ii.pdf, page: 4, sha256: 45efba7ed433ad20fd4bbbf03ce26e36cd180d5d88a212c1dcf5a52ef14a1100}
  - {document: section-ii.pdf, page: 5, sha256: 1b6eab59717aa97ed9cc467a6d15ddc4f9b1008897cb4d926636bed6ff083907}
  - {document: section-ii.pdf, page: 6, sha256: 2f5b24935459468686c456e0cd424c82df2d29f1343cdcaf56e83475c510f283}
  - {document: section-ii.pdf, page: 7, sha256: 9aca2e09a9bc2d80636f8d2b32e14d6a4a91dff920313bb3a2f5fde22f5105c3}
  - {document: section-ii.pdf, page: 8, sha256: 0524339106cd3c3014b6a59c47cec68040a398439cfb6813ef853b49f0239eca}
  - {document: section-ii.pdf, page: 9, sha256: 0b9882faafa32440d809a649a28f531f81eb5f67081111b44a3aa162e9b5d435}
  - {document: section-ii.pdf, page: 10, sha256: c00de01fc1b72cf35253be62b21fdc622840e517ca44a4de0abdc6d8ddc45930}
  - {document: section-ii.pdf, page: 11, sha256: fcc9a82456b5e8c59b0e8c1e603c96c05b9c72d9a286a0b2c907df18fa54177e}
  - {document: section-ii.pdf, page: 12, sha256: e2c8288870187f37e22f86c009db8a260907e0429119ea358b8941f1b56d051e}
  - {document: section-ii.pdf, page: 13, sha256: 123ee047572348689c54cd8ce76d6f7ddc809ccacbe9aaf2b8050c9b72774b60}
  - {document: section-ii.pdf, page: 14, sha256: 7afd976354b1c83eb1ac39755dbe400acc858eee94bdf931e24158adc9adf2bb}
  - {document: section-ii.pdf, page: 15, sha256: 9bfa1ad8db23226e51fdfa4f3e3df1cb61df4f8ee270053e68e141c056f51263}
  - {document: section-ii.pdf, page: 16, sha256: 1b98efddde2066a80e679485a4f303ab0b1eddcb6e0c28caa158bee26dba80dd}
  - {document: section-ii.pdf, page: 17, sha256: 743d546b4f357dc7ca23e11d69fa3070b932c49f3f2eca740a9360595eff9c67}
  - {document: section-ii.pdf, page: 18, sha256: 6b7c2f062b7f7ac62dbb6cc73b846b746de1ccb785dd52fe59d188d4e8ceeea8}
  - {document: section-ii.pdf, page: 19, sha256: f7f1c46f04b1d232c9a845153956e39155d5109c0e56bf1e0b78569d81a2e044}
  - {document: answer-sheet.pdf, page: 1, sha256: 5747196d4eeeeb11f191e534b4e9d9a8728b7f706350bbef867e1f989e059fac}
  - {document: answer-key.pdf, page: 1, sha256: f1cfd0c716c96d05b8b1236bb6d93f7883511ba77906c9b311c8cfff2066e8f0}
  - {document: answer-key.pdf, page: 2, sha256: a22f4e163340aeb67df5a21f31273d01d2cf9580b0890cd23f3273aaf237c7be}
  - {document: explanations.pdf, page: 1, sha256: ff011bfc744f42ae914555738b2484b25a3a1f395eec383bdfd0139910e124a1}
  - {document: explanations.pdf, page: 2, sha256: 8ef9e26790da0c1339439c186fda2c1e3ef5d7ce28ae0fc838619fb4c417636b}
  - {document: explanations.pdf, page: 3, sha256: f0fd3f9355f18fc128572075ec53f23f116f581f291654deb850dfd433a70ae6}
  - {document: explanations.pdf, page: 4, sha256: 06f773a2aab3bc0ea9d22d19454a61878ce449fd4448e2d877f3b4dc3a059c12}
  - {document: explanations.pdf, page: 5, sha256: 5189282599a7a54b292d288906220be8753cc67396047316636cdec3f486d752}
  - {document: explanations.pdf, page: 6, sha256: bfc5ad7c91292c84f7a2a28c93dad09bf1977e454f65b5d5affb01c27f78c6d9}
  - {document: explanations.pdf, page: 7, sha256: ee4b807916da273032ee9505129d688b4748d9bab49f22f63862208fb075c972}
  - {document: explanations.pdf, page: 8, sha256: 419293f8de6fc883549691a2da565c941a1bc8c5ee2fc0c23e384fd922825cec}
  - {document: explanations.pdf, page: 9, sha256: 763f89cfabc95af88623672d3093d3083dfa67c5464a4c82031463ddc864db2c}
  - {document: explanations.pdf, page: 10, sha256: 68468e73d8f986a56463f4cb961bd4678ee99e44058848dd00cd8412d691aa79}
  - {document: explanations.pdf, page: 11, sha256: 266aeb0c047d2e4dae085ba0a7fd7fa799f4a1dd36aacaf82805573f320bcca4}
  - {document: explanations.pdf, page: 12, sha256: bfed7cbc8eb948e2659fe647df1eae1ff2aac6c0cc108db7029f3ed7e84d31ea}
  - {document: explanations.pdf, page: 13, sha256: 35e4574bd100520cdc99d30096d788a17c8a6526299a4353aafcd6acb09c2a00}
  - {document: explanations.pdf, page: 14, sha256: 1dc9ea0a1283b67b5fc36d181fa0e83d3103e05f3eccdfae3ad8f4e60c9c4676}
  - {document: explanations.pdf, page: 15, sha256: 0330c1bab2424d835ba2cf86d7390c4a3e7839af12d8dff9221d6d2ee5927d0e}
  - {document: scoring-guidelines.pdf, page: 1, sha256: b51b877965b03b9e2cc7b95c63c931f6278177be0874ef64e8e6a7305426c8f9}
  - {document: scoring-guidelines.pdf, page: 2, sha256: a01d0364178656b16ff8861188d89e0de251cdd5721a4b99d6a94a9a39af58d2}
  - {document: scoring-guidelines.pdf, page: 3, sha256: 2e91c3562994981da9142f636a1474dfc17ebdf4ed81b40494a27c8e72ef5b49}
  - {document: scoring-guidelines.pdf, page: 4, sha256: 0fe817111825396da3dd1b447711443724a5f5832fc4f683ab3d8924788f8707}
  - {document: scoring-guidelines.pdf, page: 5, sha256: 3c2dbe43ab3e0a7bcd6f15d6bfba0df6f801209d03cd770fde52b19d20d5dabe}
  - {document: scoring-guidelines.pdf, page: 6, sha256: ec5576b045991b09064e6e1b39fa08cd4c8bfa8710bddf7fa780a0b693c2ff28}
  - {document: scoring-guidelines.pdf, page: 7, sha256: f86faf27ffc7d425479f399822602321b9a41f21c3bd351a55048268706ea3c3}
  - {document: score-worksheet.pdf, page: 1, sha256: f45c62943a9e40830346f7cfa74416bdb038eb657fe191d079765b152ccc9650}
```

## 7. Evidence: blind response

Verbatim copy of `build/fable-r2/blind/frq-response.md`, frozen before the key was opened.

### Fable round 2 — blind FRQ response, exam-1

Written from `section-ii.pdf` (sha256 3626b74c…d5c5) only. No sealed file, item
record, package, blueprint, ledger, earlier report or prior finding text was open
when this was written.

#### A(i)

Online. S1 lines 6–10 show five failed password checks for `ipike` at 06:40:01,
:03, :05, :07 and :09, two seconds apart, all handled by the release service on
press-elm in one connection (`release[864]`) from 10.51.6.52, ending in line 11
"Connection closed without a session". Each guess was checked by the live service
and logged by it. S2 row 2 says the desk program *submitted* entries from the
second list to the service for `ipike`, and investigators matched its record of
submissions to the account and times in the sign-in log. Guesses sent to the
running service one at a time are online testing. Offline testing would compare
guesses against captured password data away from the service and would leave no
password checks in the service log.

#### A(ii)

The second list: combinations drawn from family names and anniversaries specific
to Inez Pike. It matches account `ipike`, handled by process number 864
(S1 lines 6–10). One kind of information tying the list to the account holder:
her family names (anniversaries would serve equally). S2 row 2 names `ipike` as
the account held by Inez Pike.

#### B(i)

Under the current policy (S2 row 3) attempts are unlimited, so at the S1 pace of
one guess every 2 seconds about 30 passwords a minute can be tested without end.
Under the proposal the account locks for 5 minutes immediately after its fourth
failed check within 60 seconds. A sustained rapid series therefore gets four
tests, then nothing for 5 minutes, then four more: about 4 passwords per
5-minute cycle (roughly 48 an hour) instead of about 1,800 an hour. Because
failures are counted on the account across all connections, opening a new
connection does not reset the count. The lockout does not make guessing
impossible; it caps the rate, so a long list takes far longer to work through.

#### B(ii)

Change 1 (earlier interruption): lock the account after the third failed check
within 60 seconds instead of the fourth. In S1 the failures are at 06:40:01,
06:40:03, 06:40:05, 06:40:07 and 06:40:09. The proposal as written locks after
the fourth failure at 06:40:07, so it stops only the retry at 06:40:09. With a
threshold of three the lock starts after the failure at 06:40:05, so the retry
at 06:40:07 (line 9) is refused, and so is the one at 06:40:09.

Change 2 (second factor): keep the password and also require a possession
factor before access is granted, such as a one-time code from a hardware token
or authenticator app issued to the employee (a fingerprint, an inherence factor,
would also do). A password is a knowledge factor, so a second password, PIN or
security question would not be a different kind. A correct guess alone would
then no longer grant access.

#### C(i)

`release.csv`. Its mode is `-rw-rw-rw-`. The last three characters are the
permissions for others, `rw-`, and the `w` there (second-to-last character of
the mode string) lets a user who is neither the owner `spoolsrv` nor a member of
group `elmops` edit the file. `fares.txt` gives others `r--` and `shifts.log`
gives others `---`.

#### C(ii)

The policy (S2 row 5) lets every local user read the order file, lets only its
owner and group edit it, and lets no one execute it: `rw-rw-r--`. The current
mode also gives write to others. Removing that write keeps the order readable by
everyone but means only `spoolsrv` and members of `elmops` can change it, which
protects the integrity of the order in which the printer collects jobs. Example
of a change possible now and prevented by the policy: a local user outside
`elmops` could reorder the job numbers, delete a job number or add one in
`release.csv`, so the printer would collect the jobs in the wrong order or skip
one. With the policy applied that write is denied.

#### C(iii)

```
chmod 664 release.csv
```

(Equivalent: `chmod o-w release.csv`.) It names only `release.csv`, keeps read
and write for owner and group and read for others, and gives no execute.

#### D(i)

Yes, the recorded decision agrees with S3. The 06:39:02 request (S4 line 4) is
from 10.51.6.49 to 10.51.6.10, inbound, TCP port 631, and was ALLOWed. Rule 10
does not match (source 10.51.6.17 only). Rules 20, 30 and 40 all match: Rule 20
allows ALL sources to TCP 631, Rule 30 denies 10.51.6.49 to TCP 631, Rule 40
denies everything. The first matching rule decides, and Rule 20 comes before
Rules 30 and 40, so the firewall should Allow. The ALLOW in S4 is what S3 as
written produces, even though Rule 30 was meant to stop this source and never
gets a chance to.

#### D(ii)

Revised table, in this order:

1. Rule 10: Allow, source 10.51.6.17, destination 10.51.6.10, inbound, port 631,
   TCP (unchanged).
2. Rule 20: change the source from ALL to 10.51.6.52, so it reads Allow,
   10.51.6.52 to 10.51.6.10, inbound, port 631, TCP.
3. Rule 30: Deny 10.51.6.49 to TCP 631 may stay or be removed; it is now
   redundant.
4. Rule 40: Deny ALL to 10.51.6.10, inbound, ALL ports, ALL protocols, kept last.

Required traffic: the printer on TCP 631 matches Rule 10 and is allowed; the
dispatch desk on TCP 631 matches the new Rule 20 and is allowed. Prohibited
traffic: 10.51.6.49 on TCP 631 no longer matches Rule 20 and is denied by Rule
30 (or by Rule 40 if Rule 30 is removed); any other source on TCP 631, such as
10.51.6.63, falls to Rule 40 and is denied; every other port or protocol,
including UDP 631 from the printer and TCP 443, is denied by Rule 40.

#### D(iii)

The printer is 10.51.6.17 (S2 row 6). It made two requests in S4: UDP port 631
at 06:41:08 (line 7, BLOCK) and TCP port 631 at 06:41:12 (line 8, ALLOW). The
test table is Rule 10, then the new rule (Deny, ALL sources, inbound, port 631,
ALL protocols), then Rules 20, 30 and 40.

- TCP 631 request: Rule 10 still matches first, so Rule 10 decides and it is
  allowed. The recorded ALLOW does not change. The new rule sits after Rule 10
  and is never reached for this request.
- UDP 631 request: Rule 10 does not match because it is TCP only. The new rule
  matches (port 631, any source, any protocol) and denies it. In the original
  table Rule 40 decided it, since Rules 10, 20 and 30 are TCP only. The deciding
  rule changes from Rule 40 to the new rule, but the recorded BLOCK does not
  change.

Neither recorded verdict changes.

#### E(i)

Ransomware. The new notice (S6 line 8, 06:43:21) demands payment for the key to
unlock the ticket files. A demand for payment in exchange for the key to files
that have just been encrypted (lines 5 and 7) is what marks ransomware.

#### E(ii)

At 06:43:00 all 60 approved ticket jobs were readable and waiting. At 06:43:10
the watch process reported 24 waiting ticket files unexpectedly encrypted (24
newly affected, 36 still readable). At 06:43:18 it reported another 36 encrypted
(36 newly affected, 60 of 60 in total, no waiting job readable). The new notice
appeared at 06:43:21, 3 seconds after the last of those reports.

#### E(iii)

Monitor the ticket jobs first, with the local check that compares each file with
the protected copy saved at approval. Alert condition: alert when any waiting
ticket job differs from its protected approval copy before collection.

Incident: S6 shows the ticket jobs were the files hit — 24 and then 36 were
encrypted, all 60 — while the fare notice was revised, saved and previewed
normally. Sensitivity: ticket jobs are Restricted and hold passenger names and
travel details; fare notices are Public. Operational value: a damaged job
invalidates the whole run and delays distribution until staff check and reissue
the tickets, whereas a damaged notice is replaced in minutes from a published
copy without interrupting a run. Because an approved job must stay fixed until
collection, any difference from the approval copy is a real problem, so the
condition is clear; notices are legitimately revised during the shift. The tool
that reports only who opens a file would not show that a file's contents were
changed or encrypted. Cost: one local check on one file set costs 2 hours a
week, within the 3 hours available. Two local checks would cost 4 hours and the
managed service 6 hours, both more than 3.

#### E(iv)

The pending action is quarantine of `seal.bin`, which matched a malware
signature (S6 line 9). Quarantine moves the file into an isolated, restricted
holding area on press-elm where it cannot be run or opened by users or other
programs. That stops it from executing again, encrypting more files or
spreading, while the file is not deleted: it stays on the server so staff can
examine it later or restore it if the match proves mistaken.

## 8. Evidence: pre-key objections and their disposition

Verbatim copy of `build/fable-r2/blind/prekey-objections.md`, frozen before the key was opened, followed by what the guidelines showed.

### Fable round 2 — pre-key recomputation and objections, exam-1 FRQ

Written from the Section II booklet only, before any sealed file was opened.

#### Recomputed from the printed sources

- S3 against S4, all ten lines, first match wins:
  1 (.52 TCP 631) Rule 20 ALLOW; 2 (.63 TCP 443) Rule 40 BLOCK; 3 (.52 TCP 631)
  Rule 20 ALLOW; 4 (.49 TCP 631) Rule 20 ALLOW, with Rules 30 and 40 also
  matching; 5 (.49 TCP 443) Rule 40 BLOCK; 6 (.52 TCP 631) Rule 20 ALLOW;
  7 (.17 UDP 631) Rule 40 BLOCK; 8 (.17 TCP 631) Rule 10 ALLOW; 9 (.52 TCP 631)
  Rule 20 ALLOW; 10 (.63 UDP 631) Rule 40 BLOCK. Every recorded verdict follows
  from S3.
- S1 against S4: each desk connection is allowed a few seconds before its first
  password check (06:31:11/06:31:15 [821], 06:36:16/06:36:20 [839],
  06:40:00/06:40:01 [864], 06:41:24/06:41:28 [872]). The 06:39:02 connection
  from 10.51.6.49 has no password check, which is consistent with the S1 caption
  that the extract holds every check between 06:31 and 06:42.
- S1 burst: failures at 06:40:01, :03, :05, :07, :09, one process number 864,
  no session. Under the S2 row 4 proposal the fourth failure within 60 seconds
  is 06:40:07, so only the 06:40:09 retry would be refused. "Earlier" in B(ii)
  therefore has real room: a threshold of two or three, or a forced delay.
- S5 against S6: release.csv modified 06:41 in the 06:42 listing, saved
  06:41:40 in S6 line 1. fares.txt 06:20 in the listing, revised 06:43:06, after
  the listing. Policy mode for the order file is rw-rw-r-- (664); the listing
  shows rw-rw-rw- (666).
- S6: 24 + 36 = 60, equal to the 60 jobs of lines 1 and 3. 06:43:21 − 06:43:18
  = 3 seconds.
- S2 row 9: 2 h for one local check, 4 h for both, 6 h managed, against 3 h.

#### Blind objections and things to test against the guidelines

1. A(ii) asks which list investigators "linked to the repeated failures", while
   the S2 caption says investigators "have established no link between the
   sign-in attempts, the connections from 10.51.6.49 and the later damage to
   files". I read the caption as denying a link among the three events, not
   between the list and the failures, and row 2 states the list-to-account
   match outright. Check that the guidelines do not rely on, or contradict,
   either sentence.
2. A(i) and A(ii) both draw on S2 row 2. Check that the two points are scored
   on different behaviours and that the row cited in each holds its evidence.
3. B(i) asks for "the number of passwords someone could test". The honest
   answer is a cap on the rate (four per lock cycle), not a single number.
   Check that the guideline credits a rate statement and does not demand one
   figure the prompt does not ask for.
4. B(ii) has several valid first changes. Check that thresholds of two and
   three and a delay-based change are all credited when the affected retry is
   named from the recorded times, and that the second factor must be a
   different kind from the password.
5. D(ii): Rule 30 is redundant after the fix. Check that both keeping and
   deleting it earn the point, and that reordering alone (moving Rule 30 above
   Rule 20) is correctly a no-earn, since it still admits every other source.
6. D(iii): the inserted rule has no number and no stated destination. Harmless
   here; check the guideline names it without inventing a number the student
   must match.
7. E(iii): check that the monitoring-cost arithmetic and the tool choice are
   asked for in the prompt and scored as one point with a stated minimum.
8. E(iv): "retaining it on press-elm" — check that deletion is a no-earn.

### Disposition after the guidelines were open

| No. | Objection | Disposition |
|---|---|---|
| 1 | "Linked" in A(ii) against "no link" in the S2 caption | No conflict; no guideline relies on the caption. Observation 2, no deduction |
| 2 | A(i) and A(ii) both draw on S2 row 2 | Scored on different behaviours, with notes making each independent. This is the fix for `fable-r1-02` |
| 3 | B(i) rate against a single number | The guideline credits a reduced rate and says the causal link earns without repeating the numbers |
| 4 | Several valid first changes in B(ii) | A lower threshold or another effective limit is accepted, including a delay after the second miss; a second knowledge check is a no-earn |
| 5 | Rule 30 in D(ii) | The model keeps it and an earn example replaces Rule 20 with a desk allow followed by a general deny; moving Rule 30 above Rule 20 is a no-earn |
| 6 | Unnumbered inserted rule in D(iii) | The guideline calls it the inserted denial and accepts any description that identifies each deciding rule |
| 7 | E(iii) elements | All four justification elements are in the printed prompt and scored as one point with a stated minimum |
| 8 | Deletion in E(iv) | "Saying it is deleted" is a no-earn |
