# Exam 1 · Fable · Round 3

## 1. Header

| Field | Value |
|---|---|
| Exam | `exam-1` (Practice Exam 1) |
| Stage and round | Fable, round 3 (changed-item re-review, P29–P34, ruling R16) |
| Reviewer model | `claude-fable-5-2` |
| Date | 2026-12-20 |
| Commit | `33470802903d55067aa31e08a02930fad4f8bb36` (fetched from `integrate/53`) |
| `exam_hash` | `75cbff9f99fc1f0e53c06440d33d49a4928993b1cfd959b22d9712c72dac4693` |
| `frq_hash` | `1eed74a47d2015a66d2466a0a9a89bd3e66572365c7adc62aabe072c91da426d` |
| Manifest hash | `2ecb5061eed7458fdf9e58bece2204136028d5c2815ce51bac626ecf3a8449c7` |
| `hashes.json` sha256 | `8723eb1600769346da472c07d392728010a8cc48c4d8059c94c9663b03edce3c` |
| Review brief sha256 | `ddc09a4708754c76dd16d561d0c0ddb4e84121534f96fc376837e4b983eddd27` |
| Issue | #53 |
| Scope | `changed`. Items: `exam-1-q24`, `exam-1-q34`, `exam-1-q59`, `frq`. Pages: `section-i.pdf` 8, 12, 20; `section-ii.pdf` 2; `explanations.pdf` 6, 8–15; `scoring-guidelines.pdf` 5. Removed pages: none. Criteria scored: 1–9 and Overall. Unresolved earlier findings: none. |

**Result.** My three saved answers equal the key, and my blind FRQ response earns 14 of 14. I found no defect. All nine criteria and Overall are 100. The four repeated decisions that batch round 1 named are gone from this exam, and I found no new collision with the other four exams. Criterion 9 rests on the light verification in step 4a; section 5 says what that leaves to the orchestrator.

I compiled and rendered Exam 1 in the Debian TeX container (`render check: 0 failure(s)`). `uv run apcy council next exam-1` then named stage `fable`, the four items above, the fourteen pages above, no removed pages and no unresolved findings. That matches the task.

### Clean-room attestation

- I worked only from this repository at the commit above and from general knowledge. I did not open, search for or fetch the course and exam description or text from it, any scratchpad discovery file, `bluebook-refs/`, `clones/`, `audits/`, reference screenshots, or the real exam app or its guides. I asked no one for a summary and followed no source locator.
- The clean index files I used are at commit `13f1685`, which `docs/clean-room/wall-log.md` records as certified. None has changed since.
- I wrote only this report, `hashes-fable-r3.json` and one ledger round.

### Solve-before-key attestation

1. I read all 20 pages of the bundle's `section-i.pdf` and all 19 pages of `section-ii.pdf`, and viewed Section I pages 8, 12 and 20 and Section II pages 2 and 3 at 150 dpi.
2. I saved answers to Q24, Q34 and Q59 and a response to all fourteen FRQ subparts at **2026-12-20T05:03:44+09:00**, before opening `sealed/`, any item record, `frq.yaml`, a blueprint, a key, the ledger, any report or the batch findings.

| Saved file (under `build/review-bundle/exam-1/fable/`) | sha256 |
|---|---|
| `solve-table.yaml` | `add3e361b1b8f2eefe1bab6a99d5befec5dd78883435960424cd2fb3d3526162` |
| `solve-notes.md` (reasoning, FRQ response, two pre-key notes) | `867cc921e67dae49f3d5016194878dc2ba35a86ecfc22f51e895727ba1c46e96` |

3. I did not change either file afterwards. I read `astra-r8.md`, `astra-r9.md`, `opus-r5.md`, `opus-r6.md` and `reviews/batch/astra-r1.md` only after my own verdicts and collision checks were written down.

## 2. Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 24 | `exam-1-q24` | `71536a6b5a4e` | D | D | yes | agree | - |
| 34 | `exam-1-q34` | `0774ef6619a0` | D | D | yes | agree | - |
| 59 | `exam-1-q59` | `595f011922db` | B | B | yes | agree | - |
| FRQ | `frq` | `1eed74a47d20` | Blind response, 14/14 | Scoring guidelines, 14 points | yes | agree | - |

The other 57 questions keep their round 1 full solves under P34. Their hashes equal those in `hashes-fable-r1.json` and `hashes-fable-r2.json`. I re-read all 60 for criteria 5, 7 and 9.

### Reasoning for the three questions

- **Q24, D.** The 08:10 and 08:15 hall reports show 50 of 64 and 51 of 66 devices still connected. Jamming floods a zone's frequencies, so it takes down every device in range, as the lounge rows show (0 of 9, then 0 of 8). A and B treat a large or repeated partial count as the pattern. C reaches "No" for a reason that cannot decide it, because the lounge failures also ended by 08:20.
- **Q34, D.** New image delivery is TCP on server port 8444 and ports are destination ports, so an accepted delivery from 203.0.113.85 is inbound TCP 8444. A uses the sender's client port. B repeats rule 2 for the page preview. C reverses the direction. Rules 1–4 match no inbound TCP 8444, so position does not matter, and UDP 8444 stays denied.
- **Q59, B.** Eight different accounts fail in four seconds from four addresses outside 10.51.6.0/24, two accounts each. A one-source alert would see two failures and miss the burst. C states the opposite of the log, A keeps a quarter of the burst, and D asserts a rule that 4.4.D.3 contradicts.

### Free response

| Part | Points | Before guidelines | After guidelines | My response in brief |
|---|---:|---:|---:|---|
| A(i) | 1 | 1 | 1 | Online. Five failed checks for ipike two seconds apart on the live service (S1 rows 6–10), and the program submitted its list entries to the service (S2 row 2). |
| A(ii) | 1 | 1 | 1 | The second list; ipike; process 864; family names or anniversaries. |
| B(i) | 1 | 1 | 1 | After the fourth failure in 60 s the account refuses checks for 5 min across connections, so a run gets about 4 guesses per lock cycle instead of one every 2 s. |
| B(ii) | 1 | 1 | 1 | Lock at the third failure: 06:40:05 triggers it and the 06:40:07 retry is refused; the proposal first stops 06:40:09. Also require a token, phone code or fingerprint with the password. |
| C(i) | 1 | 1 | 1 | `release.csv`; the `w` in the others triplet of `-rw-rw-rw-`. |
| C(ii) | 1 | 1 | 1 | Without others' write, a user outside the owner and group can read the order but can no longer reorder or delete job numbers. |
| C(iii) | 1 | 1 | 1 | `chmod o-w release.csv` (or `chmod 664 release.csv`). |
| D(i) | 1 | 1 | 1 | Agrees. Rules 20, 30 and 40 match; Rule 20 comes first and allows. |
| D(ii) | 1 | 1 | 1 | Move Rule 30 above Rule 20. The printer keeps Rule 10, the desk and later devices reach Rule 20, 10.51.6.49 meets the denial first, and Rule 40 closes everything else. |
| D(iii) | 1 | 1 | 1 | TCP 631 still passes at Rule 10. UDP 631 is now blocked by the inserted rule in place of Rule 40. Neither verdict changes. |
| E(i) | 1 | 1 | 1 | Ransomware; the notice demands payment for the key to unlock the files. |
| E(ii) | 1 | 1 | 1 | 24 jobs at 06:43:10, 36 more at 06:43:18, and the notice 3 s after the second report. |
| E(iii) | 1 | 1 | 1 | Ticket jobs, local comparison with the approved copy, alert on any difference. Restricted data, a damaged job voids a run, and 2 h fits the 3 h budget where 4 h and 6 h do not. |
| E(iv) | 1 | 1 | 1 | Quarantine isolates `seal.bin` so it cannot be run or opened, while keeping it on the server. |
| Total | 14 | 14 | 14 | |

### Independent recomputation (P12)

- **Q34** is `computed` (`firewall.service-addition`) and passes its hook. By hand: inbound TCP 8444 from 203.0.113.85 matches none of rules 1–4, and the new rule admits image delivery and no other listed service.
- **Q24** changed from `computed` to `kind: none`. The old recipe, `logs.radio-evidence`, decides which zone lost every connection and whether a scan is needed. No recipe in `verify-hooks.md` decides whether a stated reason settles the question, so `kind: none` satisfies rule 6.2. I recounted rows 3–8 myself.
- **Q59** is `kind: none`. I tabulated rows 1–8: eight accounts, four sources, two accounts per source, no repeated account, all within 02:14:01–02:14:04.
- **D(i) and D(iii)** (`frq.firewall-verdict`) and **C(iii)** (`frq.chmod-result`) agree with my hand traces. `apcy frq check` reports 3 script-verified and 11 judgment-only parts. D(ii) is `kind: none`, which is right for a design task.
- **FRQ sources.** The four S4 allows from 10.51.6.52 precede the four S1 connections by 1 to 4 seconds. Every S4 verdict follows from S3 under first match. The E(ii) counts sum to the 60 jobs in S6 rows 1 and 3.

## 3. Scores

| Criterion | Score | Findings that lowered it | Basis this round |
|---|---:|---|---|
| 1 Item correctness | 100 | - | Three questions and the FRQ solved in full; keys equal my answers; computable results recomputed |
| 2 Framework alignment and calibration | 100 | - | Each changed decision traced to its EK and skill action in the clean index |
| 3 Distractor quality and answer spotting | 100 | - | Every option tried in the stem; lengths, order and key positions checked |
| 4 Novelty and leakage | 100 | - | Changed items compared with each other, the rest of the exam and the other four exams; `dupes.md` and `leaks.md` read |
| 5 Whole-exam construction | 100 | - | Whole exam re-read; README counts recounted from the records |
| 6 FRQ and scoring guidelines | 100 | - | Own response scored; D(ii) rules and examples tested with alternatives |
| 7 Diversity inside the exam | 100 | - | Whole exam re-read and regrouped around the changed items |
| 8 Presentation | 100 | - | All 14 changed pages seen at 150 dpi; 51 unchanged pages carried by hash |
| 9 Other findings | 100 | - | Step 4a light verification; see section 5 |
| Overall | 100 | - | Lowest of 1–9 |

### Per-criterion assessment

**C1 (100).** Each changed question has one defensible option and it is the key. The explanations state true facts: the hall and lounge counts, the service ports and rule 2, and the eight accounts over four sources. S2 row 6 agrees with S3 and S4: the printer and desk addresses keep their roles, and 10.51.6.49 is the source in S3 rule 30 and S4 rows 4–5. See observation 1 for the "investigation continues" wording.

**C2 (100).**
- Q24 rests on 3.5.E.2 (jamming is indicated when every wireless device in one area fails to connect) and skill 3.D. The keyed reason is that clause applied to the hall.
- Q34 rests on 3.4.D.1 and 3.4.D.2 (turn a requirement into a rule; the port is the destination port) and skill 2.D.
- Q59 rests on 4.4.D.3 (many accounts within seconds, from a shared address or unusual addresses) and skill 3.D. `ai_support: output-review` is honest, since the student judges an AI recommendation against the log. The open point on 4.4.D.3 is respected: no numeric threshold is keyed.
- D(ii) rests on 4.3.D.2 (first match) and skill 2.D.
- Difficulty: Q34 stays `hard`. It needs the service row, the server and client port roles, and the direction for an outside source, across three tables. Q24 and Q59 are honest at `medium`. The blueprint slots equal the records, and `blueprint conform --complete` passes.

**C3 (100).**
- Q24: A, B and C each carry a distinct, real misreading (largest count, repetition, recovery). C is a "No" with an insufficient reason and is decidably weaker than D.
- Q34: the four options differ by one field each from the key: port role (A), neighbouring service port (B), direction (C). Lengths are 45–46 characters. See observation 3 on option B.
- Q59: lengths are 71–83 characters and the key is not the longest. The 2×2 of narrow or keep with a reason gives no cue.
- Across the form the key is uniquely longest in 6 of 60 questions. Keys are 15 each of A–D with no run longer than 2. `keys check --complete` passes.

**C4 (100).** `apcy dupes` reports 385 items and 70 FRQ parts with 0 failing, 0 waived and 0 reported pairs and 0 leak candidates. The fingerprints describe the items as drafted, in the records and in both frozen plans: `partial-zone-loss-short-of-jamming-pattern`, `server-port-inbound-exception`, `distributed-source-spray-scope` and `reorder-shadowed-host-denial`. Within the exam, Q25 does not answer Q24, Q33 does not answer Q34, and no Section I item states the D(ii) repair. The cross-exam comparison is in section 4.

**C5 (100).** Recounted from the 60 records: units 6/10/14/14/16, skill categories 18/24/18, difficulty 16/29/15, five sets holding 16 questions, 3,991 seconds (about 66.5 of the 80 minutes). `tests/test_exam_readme.py` reproduces the README table, including 5,941 words and the three hashes. The FRQ still follows its plan: device, six source kinds, 2/2/3/3/4 split, verbs and skills. `blueprint conform --complete` and `keys check --complete` pass on each exam and on all five together, which also checks the batch reading-load mean. The README still states the R6 assumptions as assumptions.

**C6 (100).** D(ii)'s prompt asks for everything its rule scores: an ordered change, the required traffic and the prohibited traffic under the full policy. I tested alternatives against the rule and note:
- Swap Rules 20 and 30, move the denial above Rule 10, or add a new denial above Rule 20 with or without deleting Rule 30: all earn, as the rule, the second example and the note say.
- Narrow Rule 20 to 10.51.6.52: no credit, correctly, because S2 row 6 keeps the service open to devices added without notice.
- Remove Rule 20: no credit, correctly, because the desk loses access.
- D(ii) is scored independently of D(i) and D(iii) starts again from the original table, so no error is charged twice.

The model response earns the point. The other thirteen parts and their guidelines are unchanged since round 2, and my fresh response earns each.

**C7 (100).** Grouped by LO, task shape, evidence and direction, the changed items repeat no decision in the exam. 59 LOs appear; only 4.4.A appears twice. No fingerprint concept repeats. Q24 and Q26 now both use a Yes/No lead in one set, but they ask different things (an attack pattern in counts, a cutoff's misses in a table) and are the only two such items in the form. Firewall work stays varied: Q33 reads a table, Q34 writes an exception, Q50 revokes one service on a host, D(i) traces, D(ii) reorders, D(iii) predicts.

**C8 (100).** I viewed all 14 listed pages at 150 dpi. No clipping, overflow, stranded heading or broken table. Section I page 8 opens the Q24–26 set with its log and table and carries the "continue on the next page" footer. Page 12 continues the Q32–34 set under its header. The S2 table on Section II page 2 fits with row 6 intact. The new Q24, Q34 and Q59 explanations on pages 6, 9 and 15 are student-facing and agree with the records. `page-proof.md` attributes the other changes on explanation pages 8–15 to reflow; I did not diff them against the old render, but each page I saw is complete and cleanly broken between questions. The other 51 page hashes equal my round 2 `pages` rows, and all 65 equal the Opus round 6 rows.

**C9 (100).** Light verification under step 4a; details in section 5. Every command I ran passed. The new account names in Q59 are in Exam 1's registry namespace, and its addresses are in documentation and private ranges.

## 4. Findings

### Earlier findings (P30)

None open or disputed. `fable-r1-01` and `fable-r1-02` were closed as fixed in round 2 and the parts they concern, E(i) and A(i–ii), are unchanged.

### New findings

None. Every verdict is `agree`.

### Check that each old decision is gone

| Batch finding | Old decision in Exam 1 | Now |
|---|---|---|
| `batch-astra-r1-01` | D(ii) narrowed an overbroad allow's source, as Exam 2 B(ii) does | Gone. S2 row 6 keeps TCP 631 open to devices added without notice, and D(ii) scores moving the shadowed denial above the allow. Narrowing is now a no-credit example. Exam 2's /16 to /28 repair would fail here. |
| `batch-astra-r1-02` | Q24 picked the zone with total loss and required a noise scan, as Exam 2 A(i–ii) does | Gone. Q24 rejects a high partial count in a named zone. It asks for no zone selection and no test. |
| `batch-astra-r1-04` | Q34 separated TCP delivery from UDP status on one port, as Exam 3 E(iii) does | Gone. All four options are TCP. The UDP status row remains in the table but no option turns on it. |
| `batch-astra-r1-05` | Q59 separated a multi-account source from a single-account retry source, as Exam 3 B(ii) does | Gone. No account repeats and the log has no retry source. The decision is whether a one-source scope fits a burst spread over four sources. |

### Check for new collisions with Exams 2–5

I read the current records for every 3.4.D, 3.5.E, 4.3.D and 4.4.D item and firewall or sign-in FRQ part in the other four exams, and searched them for reorder repairs, port-role wording, spraying and jamming.

- **D(ii) reorder repair.** No other exam repairs a rule table by moving an existing rule. Exam 2 Q54 predicts a surviving packet, Exam 5 Q30 finds an unreachable rule, Exam 2 Q01 adds a final denial, Exam 3 Q39 picks the enforcing device, Exam 4 E(ii) corrects a port in place and Exam 5 C(ii) inserts a new permit before the final denial.
- **Q34 server port.** "Client port" and "server port" appear in no other exam. Exam 4 E(i–ii) finds and corrects a mistyped port in an existing outbound rule, which is a different decision.
- **Q59 distributed spray.** Exam 3 B(ii) builds a per-source trigger, Exam 4 Q37 ranks account risk after a confirmed spray from one address, and Exam 4 Q14 picks a same-source default-credential burst. None asks whether a one-source scope misses a multi-source burst.
- **Q24 partial loss.** Exam 2 A(i) affirms jamming from total loss in one zone. Q24 uses the same clause of 3.5.E.2 in the negative. The EK is shared; the decision is not.

No new collision. Two points for the batch reviewer, neither a defect of this exam: Q24 and Exam 2 A(i) still share one clause of one EK, and Exam 3 B(ii)'s keyed per-source trigger would not catch the burst in Q59, which is consistent because that prompt fixes the grouping.

### Observations with no deduction

1. **S2 row 6, "while the investigation continues".** Opus noted that this sits oddly beside a denial already in place. I agree it is a wrinkle and not a contradiction. S3 says Rule 30 was in effect throughout the shift, and the S2 caption places the review after printing stopped, so the refusal predates the investigation that row 6 gives as its term. The row can be read as an instruction about how long to keep refusing, and the clause before it ("except one the operator refuses") already allows an earlier refusal. No prompt, rule, example or note depends on when the refusal began: D(i) is judged against S3 alone and D(ii) looks forward. Candidate wording, if the row is edited for another reason: "Keep refusing 10.51.6.49 on that service while the investigation continues." Editing it alone would change the FRQ hash for no scoring gain.
2. **Q24 stimulus, "No scan of the wireless frequencies was run on 10 March".** No keyed decision uses this sentence now. It is true, costs eleven words and keeps the stem's "indicates" honest. Removing it would change the hashes of Q25 and Q26. I leave it.
3. **Q34 option B.** It is identical to rule 2, so a student who checks the rule table can discard it without the service table. It still catches the adjacent-row misreading its tag names, and A and C remain strong. I judge it plausible and decidably wrong.

## 5. Coverage

### Read or solved in full

| Material | Coverage |
|---|---|
| `section-i.pdf` | All 20 pages as text. Pages 8, 12 and 20 at 150 dpi |
| `section-ii.pdf` | All 19 pages as text. Pages 2 and 3 at 150 dpi (page 3 is outside the listed scope) |
| `explanations.pdf` | Pages 6 and 8–15 at 150 dpi |
| `scoring-guidelines.pdf` | Page 5 at 150 dpi; all fourteen parts read in `frq.yaml` |
| Records | `items/q24.yaml`, `q34.yaml`, `q59.yaml`; `frq.yaml` parts A–E in full; the diff of `exams/exam-1` since round 2; `blueprints/exam-1.yaml` slots 24, 34, 59 and the FRQ plan; `blueprints/frq-matrix.yaml` row for Exam 1 |
| Other exams | Exam 2 Q01, Q54, FRQ A(i–ii), B(i–ii); Exam 3 Q39, FRQ B(i–ii), E(iii); Exam 4 Q14, Q37, Q44, Q51, FRQ E(i–ii); Exam 5 Q27, Q30, Q50, FRQ C(ii) |
| Reports, after my solves | `reviews/batch/astra-r1.md` FRQ matrix and findings 01–08; `opus-r5.md` (the S2 row 6 note), `opus-r6.md`, `astra-r8.md` (batch comparisons) |

Carried under P34: the round 1 full solves of the 57 unchanged questions, and the round 1 and 2 inspection of the 51 unchanged pages.

### Commands run (step 4a)

All on the host after `make setup`, except the container render. All exited 0.

- Container: `apcy compile` and `apcy render` for Exam 1, `render check: 0 failure(s)`.
- Each of Exams 1–5: `apcy validate`, `apcy verify` (21, 14, 15, 11 and 22 script-verified), `apcy blueprint conform --complete`, `apcy keys check --complete`.
- All five together: `apcy blueprint conform --complete`, `apcy keys check --complete`.
- `apcy dupes`, `apcy frq check exams/exam-1/frq.yaml`, `apcy frq gate`, `apcy blueprint check`, `apcy registry check`, `apcy lint safety`, `apcy lint style`.
- Exam 1 README commands: `apcy compile exams/exam-1`, `apcy compile exams/exam-1 --check`, `python tests/test_exam_readme.py`. The host compile left `build/exam-1/hashes.json` and the seven PDFs byte-identical to the container output.
- `uv run python -m pytest -q tests/test_exam_1_evidence.py tests/test_exam_plans.py`: 121 passed. `tests/test_blueprint_freeze.py`: 1 passed.
- `apcy council check` and `apcy council status exam-1` after adding the ledger round.

### Not covered

- **`make check`.** Not run, by the step 4a instruction. This commit has no published `verified-content` or `verified-guard` status. The orchestrator's full local gate on the PR stands in for it and must pass before merge. My criterion 9 score depends on that.
- **`apcy guard`.** In my working tree it lists only the PDFs I rendered under the ignored `build/` folder. I did not run it on a clean tree; that is part of the gate above.
- **README PDF qualification** (`qualify-pdf.sh` in ENV-PDF). Not run. I used the container render script from the common brief instead.
- **Exam README commands for Exams 2–5** beyond the four gates listed. Not run; those exams are outside this round.
- No mutation or permutation sweeps, per step 4a.

## 6. Ledger entry

One round is appended to `reviews/exam-1/ledger.yaml`: stage `fable`, the four covered items with full solves, every score 100, no findings, and all 65 `pages` rows from `build/exam-1/pdf/pages.json`. `reviews/exam-1/hashes-fable-r3.json` is a copy of `build/exam-1/hashes.json`.
