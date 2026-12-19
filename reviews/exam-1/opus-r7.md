# Exam 1 · Opus · Round 7

## 1. Header

| Field | Value |
|---|---|
| Exam | exam-1 |
| Stage | opus |
| Round | 7 |
| Reviewer model | claude-opus-5-5 |
| Date | 2026-12-20 |
| Commit | `a8937bab1e1ae73f65f3db2772775cc44381b265` (fetched from `review/astra-r10-1`). Its exam content equals `9addbad` on `fix/53-batch-r2`. |
| `exam_hash` | `0fff4b8743dbdc7143d7d2eb91105ed88090106ec9b3117ff35ae03ed196dfbd` |
| `frq_hash` | `1eed74a47d2015a66d2466a0a9a89bd3e66572365c7adc62aabe072c91da426d` (unchanged since round 6) |
| Manifest hash | `2ecb5061eed7458fdf9e58bece2204136028d5c2815ce51bac626ecf3a8449c7` |
| Issue | #53 (batch fix round 2) |
| Scope | `changed`: items `exam-1-q22`, `exam-1-q24`, `exam-1-q25`, `exam-1-q26`; criteria 1–9 and Overall; criterion 8 on Section I pp. 7–8 and explanations pp. 5–6, with no removed pages; no unresolved findings |

I compiled and rendered exam 1 in the Debian TeX container (`render check: 0 failure(s)`). Then I ran `uv run apcy council next exam-1` on the host. It named stage `opus`, the four items above, criteria 1–9 and Overall, the four changed pages, no removed pages and no unresolved findings. That matches the task.

Two content commits changed exam 1 since my round 6:
- `baa6ccc` rewrites Q22. The stem, options, evidence, explanation, fingerprint and `est_seconds` (55 → 60) all changed.
- `d0e3393` changes s02 rows 4 and 6 (the staff lounge goes from 0 of 9 and 0 of 8 connected to 9 of 9 and 8 of 8). It also changes Q24's explanation and its evidence for option C.

Because the shared stimulus changed, the whole set Q24–Q26 was in scope (P31). Under P32 I rescored criteria 5, 7 and 9 for the whole exam.

## Clean-room attestations

- I worked only from this repository at the commit above and from general knowledge. I did not open, search for or fetch the course and exam description PDF or text from it, scratchpad discovery files, `bluebook-refs/`, `clones/`, `audits/`, reference screenshots, or the real exam app or its guides. I asked no one for a summary.
- The clean index files (`specs/framework/*`, `specs/scope-boundaries.md`, `specs/calibration.yaml`, `specs/exam-format.md`) were last changed at `13f1685`, the commit `docs/clean-room/wall-log.md` records as certified. No certification is reopened.
- Until my solves were saved, I kept these closed: `sealed/`, item records, `package.json`, blueprints, verify output, ledgers, `reviews/batch/opus-r1.md` and every report, including `astra-r10.md`. Before the freeze I read only the bundle booklets and the clean index.
- I wrote only this report, `hashes-opus-r7.json` and one ledger round.

## Evidence: blind solve and freeze

1. I read Section I pp. 6–9 of the bundle's `section-i.pdf` (Q19–Q29, including the whole s02 set) and solved Q22 and Q24–Q26. For Q22 and Q24 I checked the decisive rule against the clean index (3.1.A.2 and the 3.5.E jamming indicator).
2. I saved the four answers in the bundle's `solve-table.yaml`, with `full_solve: true`, at **2026-12-20T06:14:30+09:00**. Its sha256 is `88f3575e537b5757d4bf7a497258ee876cb21d1008b075cf626b1b4be8e2c610`. A copy is at `build/review-bundle/exam-1/opus/solve-table-opus-r7.yaml`.
3. Only then did I open the explanations pages, `key.csv`, the item records, the diffs, the ledger, `reviews/batch/opus-r1.md` and `astra-r10.md`.

## 2. Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 22 | exam-1-q22 | `35bbda8187bd` | C | C | yes | agree | - |
| 24 | exam-1-q24 | `9254b88e4938` | D | D | yes | agree | - |
| 25 | exam-1-q25 | `ee4e8a8133db` | C | C | yes | agree | - |
| 26 | exam-1-q26 | `a9ec380f0183` | D | D | yes | agree | - |

The other 56 MCQs and the FRQ keep their earlier Opus full solves at unchanged hashes (P34). The FRQ was fully re-solved in round 6 at this `frq_hash`.

My reasoning, recorded before the freeze:

- **Q22 (C).** Frames that each claim a new source MAC take up switch-table entries. Once the table is full, the switch broadcasts frames, so the laptop's port receives other computers' traffic (3.1.A.2: "force it into broadcast mode"). A is ARP poisoning (a gateway's address mappings). B is MAC spoofing (one copied address), which the stem's "each claiming a different source" address rules out. D treats the flood as a denial of service, but the switch keeps forwarding, now to every port.
- **Q24 (D).** The index's indicator for jamming is that every wireless device in one area fails to connect. In rows 3 and 5, 50 of 64 and then 51 of 66 hall devices stayed connected, so the pattern is absent. A (highest count) and B (two reports in a row) do not address extent. C points to row 7, which the question excludes, and a recovery cannot show what caused the earlier failures. No scan was run, so nothing confirms the cause either way.
- **Q25 (C).** The row 9 emitter floods the dispatch office's wireless frequencies. Both directions of the tablet's link to the access point fail, so neither reports nor schedules get through. The desktop's cable does not use those frequencies, so print jobs get through.
- **Q26 (D).** Two events confirmed malicious scored under 90% and raised no alert: ev-43 at 88% and ev-46 at 84%. Both alerts (ev-41 at 96% and ev-45 at 91%) were malicious, but that says nothing about the misses. All three benign events fall below the cutoff.

### Independent recomputation (P12)

- Q25 (`logs.radio-test`) and Q26 (`logs.reviewed-misses`) are `computed`. My hand results agree with the keys, `apcy verify exams/exam-1` passes (21 script-verified, 39 conceptual), and `tests/test_verify_radio.py` and `tests/test_verify_set1.py` pass.
- Q22 and Q24 are `kind: none`, and both need judgment. Q22 asks for a causal chain with no count to compute. Q24 compares the extent of a partial loss with a qualitative indicator.
- The s02 log is consistent in every row: devices = connected + failed. It runs in five-minute pairs from 08:05 to 08:20, then the notice. At 08:10 and 08:15 the hall (14 and 15 failed) has more failures than the lounge (0 and 0), as Q24's stem states.

## 3. Scores

| Criterion | Score | Findings |
|---|---:|---|
| 1 Item correctness | 100 | - |
| 2 Framework alignment and calibration | 100 | - |
| 3 Distractor quality and answer spotting | 100 | - |
| 4 Novelty and leakage | 100 | - |
| 5 Whole-exam construction | 100 | - |
| 6 FRQ and scoring guidelines | 100 | - |
| 7 Diversity inside the exam | 100 | - |
| 8 Presentation | 100 | - |
| 9 Other findings | 100 | - |
| Overall | 100 | Lowest of 1–9 |

### Per-criterion assessment

**C1 (100).** All four saved answers equal the key. Each item has exactly one defensible option:
- Q22's B contradicts the stem's "each claiming a different" address.
- In Q22's D, the switch keeps forwarding.
- Q24's C cites a report the question excludes and does not decide the cause.
- Q26's C undercounts the misses.

Every stimulus fact and explanation line I checked is true against the printed log and table. Q24's revised C evidence now cites row 7, the hall's own recovery, and the explanation's reason holds: "interference that stops would also end with devices reconnecting." Neither refers to the lounge any more. The unchanged items carry their full solves.

**C2 (100).** The four items stay within the clean index:
- Q22 traces to 3.1.A / 3.1.A.2 with skill 1.A (name an attack technique and how it adds to risk). The key uses only the index's switch model: table entries, broadcast mode and capture.
- Q24 traces to 3.5.E with skill 3.D and the jamming indicator in the 3.5.E knowledge.
- Q25 traces to 1.3.B.2 with skill 1.A.
- Q26 traces to 3.5.B with skill 3.C. It counts false negatives and needs no numeric threshold beyond the printed cutoff.

Q22's `medium` rating with 60 s fits a 110-word, four-option causal item. `blueprint conform --complete` passes on each exam.

**C3 (100).** Every distractor names a real, distinct error. For Q22, A is ARP poisoning, B is MAC spoofing and D is flooding mistaken for denial of service. Its `misconception_tags` (`arp-table-confusion`, `single-identity-spoofing`, `flooding-as-denial-of-service`) match these errors.
- Option lengths in Q22 are 95, 104, 103 and 104 characters, so the key is not the longest. The four options share one grammar ("The frames …, so …"), and none uses absolute wording that cues the key.
- B's "alone" correctly describes spoofing, where traffic moves to the laptop's port instead of the victim's.
- Q24–Q26 options are unchanged, and their evidence lines are accurate at this build.
- Keys sit at the planned letters, and `keys check --complete` passes.

**C4 (100).** No finding. I checked the decisions named by the two batch findings behind this change, then looked for new collisions:

- *batch-opus-r1-10 (e1 q22 against e2 q16).* The old decision, inferring MAC flooding from a jump in distinct-source counts (1,987 of 2,000 frames), is gone. Q22 now states the behaviour and asks how the attack works and what it gains. Exam 2 Q16 still reads per-port counts and subtracts approved test addresses to find the net gain. The two items share the EK but no longer share the work.
- *e1 q22 against e5 q39 (the drafter's flag, EK 3.1.A.2).* Exam 5 Q39 gives the flooding and the displaced entry. It asks whether capture becomes more likely and which data (in transit or on disk) a capture reveals. Exam 1 Q22 asks the student to tell the flooding mechanism from ARP poisoning, spoofing and denial of service. Three of its four options already end with traffic reaching the laptop, so the "capture" outcome alone does not decide it. The decisions differ. Under rule 1.4 the fingerprints differ in two fields: task shape (trace against predict) and direction (forward against consequence). Exam 1 Q22 also differs in at least two fields from the other 3.1.A items: e2 q02, e3 q26 and e4 q58.
- *batch-opus-r1-05 (e1 s02 / Q24 against e2 FRQ A(i)).* The repeated element was the exhibit: periodic per-zone link counts with one zone at zero beside an intact zone. That is gone. Every lounge row is now fully connected, so no zone in the set shows the complete-loss pattern. Q24 still applies the index's jamming rule, but as a rejection of a partial loss. Exam 2 A(i) is a positive diagnosis from a zone at zero. Q25's decision (which transfers fail during a known test) and Q26's are untouched by the change.
- *Within-set and cross-section leakage.* The s02 set still answers each question with its neighbours covered. Row 9's notice gives no result for the hall. The triage table's ev-46 (a copied hardware address) states no switch outcome and does not give away Q22. Q22 shares nothing with Section II.
- `apcy dupes`: 385 items and 70 FRQ parts; 0 failing, 0 waived, 0 reported pairs and 0 leak candidates. I read `build/dupes.md` and `build/leaks.md`.

Exam 1's other flagged neighbours (none of them changed here):
- Exam 1 Q33 matches one packet to a single allow rule. Exam 2 Q54 needs first-match order over overlapping ranges and a protocol mismatch, so the decisions differ.
- Exam 5 Q08 still names dumpster diving, as Exam 1 Q18 classifies it, but it is a different LO (2.4.C against 2.2.A) and adds the confirmation decision. That pair is for the batch stage to weigh. I did not deduct it here because Exam 1 Q18 is unchanged and outside this scope.

**C5 (100).** I re-read the whole of Section I (all 60 questions, pp. 1–20) and the Section II text (pp. 1–19).
- Directions, the schedule (80 + 10 + 50 minutes) and the counts are unchanged.
- Recounted from the records: 3,996 estimated seconds (Q22's +5 s), units 6/10/14/14/16, difficulty 16/29/15 and keys 15 per letter.
- The README states the same figures and a reading load of 5,980 words, and `tests/test_exam_readme.py exam-1` passes.
- 3,996 s leaves 804 s of the 80 minutes. Sets, stimulus mix and difficulty progression are unchanged.
- `blueprint conform --complete` and `keys check --complete` pass on every exam, and `blueprint check` passes for 5 blueprints. The "reading-load mean not checked" notice concerns the five-form mean and is not a failure.
- The FRQ is unchanged and matches its plan.

**C6 (100).** The FRQ, scoring guidelines and worksheet are unchanged: `frq_hash` and every scoring-guidelines and worksheet page hash are the same as in round 6. My round 6 full solve (14/14) carries. `apcy frq check` (3 script-verified, 11 judgment-only) and `apcy frq gate` pass.

**C7 (100).** I regrouped all 60 MCQs by LO, task shape, evidence kind, direction and concept.
- Q22 is now `trace / scenario-fact / forward`. The form's other `trace` items (Q1, Q3, Q32, Q46, Q49) differ in LO and in evidence or direction.
- Q46 also asks for a mechanism-and-consequence sequence, for a buffer overflow (5.1.B). Two such stems in 60 questions, on different units, is not a formulaic run.
- The s02 set still asks three different decisions: reject a partial-loss diagnosis, predict a known test's effect, and count model misses.
- Keys Q20–Q26 run D B C A D C D, with no run longer than two, and the key letters follow no content pattern.

**C8 (100).** I rasterised Section I pp. 7–8 and explanations pp. 5–6 at 150 dpi and inspected each.
- **Section I p. 7:** Q22's stem and options wrap cleanly. Q23's four camera panels and caption are intact.
- **Section I p. 8:** the set header, the stimulus paragraph and all nine log rows are legible, with row 9's two continuation lines marked by arrows. The seven-row triage table keeps its columns. Q24 is complete, and the footer points to the next page.
- **Explanations p. 5:** Q19–Q22, with Q22's new explanation and four option lines.
- **Explanations p. 6:** Q23–Q25. Q24's C line cites row 7, and the page has no lounge reference.

The explanations are student-facing and agree with the records. I found no clipping, overflow, broken glyphs or production notes. All other 61 page hashes equal my round 6 rows, so their coverage carries (P33). No page was removed.

**C9 (100).** This is light verification under step 4a. I did not run `make check`. This commit has no published statuses, and the orchestrator runs the full gate before merging. After `make setup` I ran these on the host:
- Over each of exams 1–5: `apcy validate`, `apcy verify`, `apcy blueprint conform --complete`, `apcy keys check --complete`, `apcy compile` and `apcy compile --check`. All exited 0. `verify` reports 21, 14, 15, 11 and 21 script-verified items.
- `uv run python tests/test_exam_readme.py exam-N` for each exam: passed.
- `apcy dupes`, `apcy frq check`, `apcy frq gate`, `apcy blueprint check`, `apcy registry check`, `apcy lint safety` and `apcy lint style`: passed. The only style warnings are two in `exams/fixtures/fx-verify`.
- `apcy guard`: it lists only the untracked PDFs under `build/` that my container render and the bundle produced. It flags no tracked file.
- `uv run python -m pytest -q tests/test_exam_plans.py tests/test_blueprint_freeze.py tests/test_exam_1_evidence.py tests/test_exam_readme.py`: 129 passed.
- `tests/test_verify_radio.py`, `tests/test_verify_set1.py`, `tests/test_verify_hooks.py` and `tests/test_verify_runner.py`: 168 passed.
- `git status` was clean after every command.

The changed text uses fictional names (Cloudspur Bindery, Elmloop Transit) and stays student-facing, introductory and defensive.

## 4. Findings

### Earlier findings

Opus has no open or disputed exam 1 finding (`council next` lists none). opus-r5-01 was closed as fixed in round 6.

### New findings

None.

### Changed items: the old decision

| Item | Batch finding | Old decision gone? | New collision? |
|---|---|---|---|
| Q22 | batch-opus-r1-10 | Yes. There is no count-based diagnosis of a jump in distinct sources. | None. The overlap with exam 5 Q39 is on the EK, and the decisions differ (see C4). |
| Q24 (s02 rows 4, 6) | batch-opus-r1-05 | Yes. No zone at zero beside an intact zone, and no lounge recovery used as the contrast. | None. |
| Q25, Q26 | (set reopened by s02) | Not applicable | None. |

The formal disposition of the two batch findings belongs to the batch stage.

## 5. Coverage

- **Solved in full this round:** Q22, Q24, Q25 and Q26 at the hashes above. The 56 other MCQs and the FRQ carry earlier Opus full solves at unchanged hashes.
- **Read in full this round:** Section I pp. 1–20 (text, with pp. 7–8 also as 150 dpi images), Section II pp. 1–19 (text), and explanations pp. 5–7 (pp. 5–6 also as 150 dpi images).
- **Records read after the freeze:**
  - Exam 1: `q22.yaml`, `q24.yaml`, `q25.yaml`, `q26.yaml`, `exam-1-s02.yaml` and the diffs `baa6ccc` and `d0e3393`.
  - For comparison: exam 2 `q06`, `q16` and `q54`; exam 5 `q08` and `q39`; exam 1 `q18` and `q33`, with s03.
  - Reviews: the exam 1 entries in `reviews/batch/opus-r1.md` and `reviews/exam-1/astra-r10.md`.
- **Criterion 8:** Section I pp. 7–8 and explanations pp. 5–6 were inspected at 150 dpi. The other 61 pages are unchanged by hash since round 6, so that coverage carries. No page was removed.
- **Not done:** `make check` (step 4a), mutation or permutation sweeps, and the PDF qualification container in the README.

## 6. Ledger entry

The round is appended to `reviews/exam-1/ledger.yaml`. It covers Q22 and Q24–Q26 with full solves, has no findings, sets every score to 100, and includes all 65 `pages` rows from `build/exam-1/pdf/pages.json`. The hashes file is `reviews/exam-1/hashes-opus-r7.json`, a copy of `build/exam-1/hashes.json`, which is identical to `hashes-astra-r10.json`.
