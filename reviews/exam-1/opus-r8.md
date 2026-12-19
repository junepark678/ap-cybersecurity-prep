# Exam 1 · Opus · Round 8

## 1. Header

| Field | Value |
|---|---|
| Exam | exam-1 |
| Stage | opus |
| Round | 8 |
| Reviewer model | claude-opus-5-5 |
| Date | 2026-12-20 |
| Commit | `c27c07fb3460eed5b1541c5388f84b73855d232f` (fetched from `review/astra-r12-1`) |
| `exam_hash` | `7d3b6ad14cf35c499437f7ed257237d6853c5c71550a30a268ee2eddbe16194c` |
| `frq_hash` | `1eed74a47d2015a66d2466a0a9a89bd3e66572365c7adc62aabe072c91da426d` (unchanged since round 6) |
| Manifest hash | `2ecb5061eed7458fdf9e58bece2204136028d5c2815ce51bac626ecf3a8449c7` |
| Issue | #53 (Q24 moved to EK 3.5.E.1 after batch round 2) |
| Scope | `changed`: items `exam-1-q24`, `exam-1-q25`, `exam-1-q26`; criteria 1–9 and Overall; criterion 8 on Section I pp. 8–9 and explanations p. 6, with no removed pages; no unresolved findings |

I compiled and rendered exam 1 in the Debian TeX container (`render check: 0 failure(s)`). Then I ran `uv run apcy council next exam-1` on the host. It named stage `opus`, the three items above, criteria 1–9 and Overall, the three changed pages, no removed pages and no unresolved findings. That matches the task.

Since my round 7 (`a8937ba`), the exam 1 content changes are:
- **Q24** was rewritten. It moved from the jamming indicator (3.5.E.2) to locating a look-alike network's transmitter by triangulation (3.5.E.1).
- **s02** has a new introduction. It names the three access points and their places, defines the `signal` field, and states the assumption that closer means stronger. Its six zone-summary rows became six "unmanaged network heard" rows, so the test notice is now row 7.
- **Q25** now refers to row 7.
- The `logs.radio-test` hook was updated.
- The README reading load went from 5,980 to 6,029 words. Estimated time is unchanged at 3,996 s.

The shared stimulus changed, so the whole set Q24–Q26 is in scope (P31). Under P32 I rescored criteria 5, 7 and 9 for the whole exam.

## Clean-room attestations

- I worked only from this repository at the commit above and from general knowledge. I did not open, search for or fetch any of these:
  - the course and exam description PDF or any text from it;
  - scratchpad discovery files, `bluebook-refs/`, `clones/` or `audits/`;
  - reference screenshots, or the real exam app or its guides.

  I asked no one for a summary.
- No clean index file has changed since `13f1685`, the commit `docs/clean-room/wall-log.md` records as certified, and no certification is reopened.
- Until my solves were saved, I kept these closed: `sealed/`, item records, `package.json`, blueprints, verify output, ledgers, `reviews/batch/*` and every report, including `astra-r11.md` and `astra-r12.md`. Before the freeze I read only the bundle's Section I pp. 8–9.
- I wrote only this report, `hashes-opus-r8.json` and one ledger round.

## Evidence: blind solve and freeze

1. I read Section I pp. 8–9 of the bundle's `section-i.pdf`, which hold the whole s02 set, and solved Q24–Q26.
2. I saved the three answers, each with `full_solve: true` and its reasoning, in the bundle's `solve-table.yaml` at **2026-12-20T07:55:08+09:00**. A copy is at `build/review-bundle/exam-1/opus/solve-table-opus-r8.yaml`, with sha256 `85674a4f146f1ed5aeb2cba7c2236cb19cd0712392d94909e1177bd32106e0cf`.
3. Only then did I open the explanations page, `key.csv`, the item records, the diffs, the ledger and the Astra round 11–12 reports.

## 2. Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 24 | exam-1-q24 | `302d1ff29d60` | D | D | yes | agree | - |
| 25 | exam-1-q25 | `ded7a01a2b5d` | C | C | yes | agree | - |
| 26 | exam-1-q26 | `0cf8449b243e` | D | D | yes | agree | - |

The other 57 MCQs and the FRQ keep their earlier Opus full solves at unchanged hashes (P34). The FRQ was fully re-solved in round 6 at this `frq_hash`.

My reasoning, recorded before the freeze:

- **Q24 (D).** In both scans ap-south hears Elmloop-Staf at -44 and -45 dBm. ap-lounge hears it at -66 and -62, and ap-north at -71 and -72. Under the printed assumption that a closer access point reads stronger, the transmitter is nearest ap-south, by the south platform stairs. The distractors fail as follows:
  - A takes scan order (ap-north is always logged first, 2–3 s earlier) as proximity.
  - B takes a 4 dB rise at an access point that is still about 17–21 dB weaker than ap-south.
  - C contradicts the stated assumption.
- **Q25 (C).** Row 7 floods the dispatch office's wireless frequencies from 09:00 to 09:05. Jamming blocks both directions of the tablet's link: reports to the access point and schedules from it. The desktop's cable does not use those frequencies, so print jobs still get through.
- **Q26 (D).** An alert is raised when a score is at least 90%. The four events confirmed malicious are ev-41 (96%, alert), ev-43 (88%, no alert), ev-45 (91%, alert) and ev-46 (84%, no alert). Two attacks were missed, ev-43 and ev-46, so C undercounts. A looks only at the alerts that fired. B gets the direction of the cutoff wrong.

### Independent recomputation (P12)

- **Q25** (`logs.radio-test`) and **Q26** (`logs.reviewed-misses`) are `computed`. My hand results agree with both keys. `apcy verify exams/exam-1` passes with 21 script-verified and 39 conceptual items.
- I read the updated `radio_test` hook. It checks three things:
  - the notice in the last row, and that the stem names that row and the notice's site;
  - two wireless flows and one wired flow;
  - which option names exactly the two wireless flows as interrupted.

  It no longer depends on the zone-summary rows.
- **Q24** is `kind: none`. `verify-hooks.md` has no recipe that locates a transmitter from per-access-point readings. `policy.network-lookalike` picks a look-alike name, and `logs.radio-evidence` picks a zero-connection zone. `kind: none` therefore satisfies rule 6.2. Q24 still needs judgment: the student has to apply the stated assumption and reject the order and trend cues.
- **The s02 log is consistent.**
  - Rows 1–6 form two scans five minutes apart (08:25 and 08:30), each logging ap-north, then ap-south, then ap-lounge.
  - The notice at 08:40 precedes the 09:00–09:05 test, and the stem's "row 7" is the notice.
  - Every row uses the same host and process, `hall-radio wlc[312]`.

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

**C1 (100).** All three saved answers equal the key, and each item has exactly one defensible option.
- Before this revision, Q24 had no stated relation between strength and distance (Astra's astra-r11-01). That gap is closed: the introduction now says "Assume that the closer an access point is to a transmitter, the stronger its reading." With that assumption, D is the only defensible location.
- C ("signal readings cannot show where a transmitter is") contradicts the printed assumption, so it is decidably wrong and not a second defensible answer.
- The facts in Q24's explanation and option evidence are true against the log: -44/-45, -66/-62 and -71/-72 dBm, at rows 2/5, 3/6 and 1/4.
- "Readings closer to zero are stronger" is correct for dBm.
- Q25's explanation is unchanged and still true.
- Q26's table and evidence are unchanged.

**C2 (100).**
- **Q24** traces to 3.5.E / 3.5.E.1, whose knowledge says that once a look-alike name turns up, triangulating its signal locates the rogue access point so it can be switched off. The stem gives the look-alike name and asks for the location, so the decision is exactly the second half of that EK, and the key needs nothing outside the index.
- **Skill 3.D** ("examine digital evidence … to find an attack") fits reading controller log lines to find the transmitter.
- **Difficulty and timing.** `medium` at 65 s suits six log rows with three numeric comparisons and two plausible traps. `ai_support: none` is honest.
- **Q25** (1.3.B.2, 1.A) and **Q26** (3.5.B.3/3.5.B.4, 3.C, `output-review`) have the same alignment as in round 7.
- `blueprint conform --complete` passes on every exam.

**C3 (100).** Each Q24 distractor names a distinct, plausible error, and its `misconception_tags` match it:
- A, scan order taken as proximity: `report-order-as-proximity`;
- B, a trend at a weaker access point: `signal-change-as-location`;
- C, denying that readings can locate a transmitter: `readings-cannot-locate`.

Option lengths and grammar:
- The lengths are 81, 83, 82 and 95 characters. The key D is the longest, by 12 characters.
- A–C give a place and then "because …", while D gives a place and then "where …". I judged this immaterial:
  - every option attaches a reason to its place, and none uses absolute or hedging wording;
  - "strong-" appears in both B and D, so the word does not single out the key;
  - `apcy lint style` passes, with the 1.8× length ratio not approached;
  - across the form the key is the uniquely longest option on 7 of 60 items (Q24, 31, 40, 43, 46, 54, 56), well under the one-in-four rate, so length is no cue.
- Q25 and Q26 options are unchanged. Keys sit at the planned letters, and `keys check --complete` passes.

**C4 (100).** No finding. I re-checked the batch finding behind this change and looked for new collisions on 3.5.E across all five exams.

- **batch-opus-r1-05 (e1 s02 / Q24 against e2 FRQ A(i)).**
  - Exam 2 A(i) still asks the student to name jamming from area-wide link loss: every sensor in zone 41 drops (3.5.E.2, classify, event sequence).
  - Exam 1 no longer has any 3.5.E.2 item, and s02 no longer has zone link counts or a zone at zero.
  - Q25 uses an *announced* interference test and asks which transfers it blocks. That is availability under 1.3.B.2, with no diagnosis of jamming, so it does not repeat A(i).
  - Exam 2 A(ii) (scan the sensors' frequencies for noise in the north block) is a confirmation test chosen by place on a map, not a transmitter located from readings.
  - **The repeated decision is gone.**
- **Q24 against Exam 3 Q51 (3.5.E.1).**
  - Q51 asks which surveyed broadcast is a possible evil twin, judged by a near-copy name (`locate / table-row / forward`).
  - Exam 1 Q24 gives the look-alike name in its stem and asks where the transmitter is, from readings at three access points (`infer / log-line / forward`).
  - The decisions differ (spot the name, then locate it), and the fingerprints differ in two fields (rule 1.4).
- **Q24 against Exam 4 FRQ A(i)–(iii) (3.5.E).**
  - The three parts ask the student to: suspect an evil twin from a radio ID missing from the register; tell two simultaneous IDs apart from one radio changing channel; and plan repeated scans that compare IDs with the register.
  - Exam 4 has one scanning kit and no readings from several known places.
  - A(iii)'s notes say "No particular interval, location search or shutdown is required". Its no-earn rule adds that "locating a known transmitter alone cannot detect a new one", and its no-earn example "record the strongest signal" fails.
  - No Exam 4 part asks for triangulation, so there is no repeat.
- **Other 3.5.E items.**
  - Exam 5 Q27 is 3.5.E.7 (an unusual internal scan), a different decision.
  - Exam 2 Q27 (`signal-footprint-adjustment`) is a different LO: it sets power for coverage and does not locate a transmitter.
  - A search for `rogue`, `unmanaged`, `ssid`, `signal`, `dBm` and `triangulat` across `exams/` (fixtures excluded) finds no other triangulation or locate-by-strength decision.
- **Within the set and across sections.**
  - Q24's stem gives away that the name imitates the staff network, but no other exam 1 item asks the student to spot an evil twin.
  - The rows 1–6 readings bear on neither Q25 nor Q26.
  - Row 7 gives no hint of Q24's location.
  - Nothing in Section II concerns wireless.
- **`apcy dupes`.** 385 items and 70 FRQ parts: 0 failing, 0 waived, 0 reported and 0 leak candidates. I read `build/dupes.md` and `build/leaks.md`.

**C5 (100).** I re-read the whole of Section I, all 60 questions on pp. 1–20, as text, with pp. 8–9 also as 150 dpi images.
- Directions, the schedule (80 + 10 + 50 minutes) and the counts are unchanged.
- Recounted from the records:
  - 60 items and 3,996 estimated seconds (Q24 is still 65 s), which leaves 804 s of the 80 minutes;
  - units 6/10/14/14/16;
  - difficulty 16 easy, 29 medium and 15 hard;
  - 15 keys per letter.
- The README gives the same counts, and the new reading load of 6,029 words. `tests/test_exam_readme.py` passes for every exam.
- Sets, stimulus mix and difficulty progression are unchanged. s02 is still a mixed log-and-table set of three items.
- Gate results:
  - `blueprint conform --complete` and `keys check --complete` pass on every exam.
  - `blueprint check` passes for 5 blueprints.
  - The notice "reading-load mean not checked" concerns the five-form mean and is not a failure.
- The FRQ is unchanged and matches its plan.

**C6 (100).** The FRQ, scoring guidelines and worksheet are unchanged: `frq_hash` and every scoring-guidelines and worksheet page hash equal round 7's. My round 6 full solve (14/14) carries over. `apcy frq check exams/exam-1/frq.yaml` reports 3 script-verified and 11 judgment-only parts, and `apcy frq gate` passes.

**C7 (100).** I regrouped all 60 MCQs by LO, skill, task shape, evidence kind, direction, concept and scenario.
- **Q24** is the only 3.5.E item in exam 1, so rule 1.3 does not apply inside the exam.
- **Q24 and Q59** share `infer / log-line / forward` and skill 3.D. They are on different LOs (3.5.E against 4.4.D) and ask different decisions: locate a transmitter by its strongest reading, against judging whether a spray alert should be narrowed to one source.
- **Q24 and Q4** (`locate / log-line / forward`, 3.D) also differ. Q4 adds URL parts per request ID and compares the total with a limit. Q24 compares strengths across access points under a distance assumption.
- **Q25 and Q49** are both availability consequences in the commuter dispatch office, but they test different mechanisms. Q25 is wireless jamming against a wired link (1.3.B.2). Q49 traces a power-source dependency in a diagram (2.2.B.3). Both are unchanged from round 7.
- **The s02 set** now asks three distinct decisions: locate by triangulation, predict which flows a known test blocks, and count model misses.
- **Key letters.** Q20–Q26 run D B C A D C D, with no run longer than two. The key letters follow no content pattern.

**C8 (100).** I rasterised Section I pp. 8–9 and explanations p. 6 at 150 dpi and inspected each page.
- **Section I p. 8:**
  - The set header and title, the new introduction paragraph, and all seven log rows are legible. Each row's continuation line is marked with an arrow, and nothing is clipped at the right margin.
  - The seven-row triage table keeps its five columns.
  - Q24's stem and four options are complete, and the footer points to the next page.
- **Section I p. 9:** the "continued" header, Q25 (now "row 7"), Q26 and Q27–Q29 all set cleanly.
- **Explanations p. 6:** Q23 and Q24–Q25 appear. Q24's paragraph and its four option lines match the record text, and Q25's lines match their record.

The explanations are student-facing, free of production notes, and agree with the records. I found no overflow, broken glyphs or stray breaks.

The other 62 page hashes equal my round 7 rows, so their coverage carries over (P33), and no page was removed. `pages.json` equals the Astra round 12 rows.

**C9 (100).** This is light verification under step 4a. I did not run `make check`: this commit has no published statuses, and the orchestrator runs the full gate before merging. After `make setup` I ran these on the host:
- Over each of exams 1–5: `apcy validate`, `apcy verify`, `apcy keys check --complete`, `apcy blueprint conform --complete` and `apcy compile --check`. All passed. `verify` reports 21, 14, 15, 11 and 21 script-verified items.
- `uv run python tests/test_exam_readme.py`, plus `exam-2` to `exam-5`: all exited 0.
- `apcy dupes`, `apcy frq check`, `apcy frq gate`, `apcy blueprint check`, `apcy registry check`, `apcy lint safety` and `apcy lint style`: all passed. The only style warnings are two in `exams/fixtures/fx-verify`.
- `apcy guard` exits non-zero. Its output lists only 14 untracked PDFs under `build/` that my container render and the bundle produced, and it flags no tracked file. This matches round 7.
- `uv run python -m pytest -q tests/test_exam_1_evidence.py tests/test_verify_radio.py tests/test_verify_set1.py tests/test_exam_plans.py tests/test_blueprint_freeze.py`: 183 passed.
- `git status` was clean apart from my three review files.

The changed text uses fictional names (Elmloop Transit, Elmloop-Staf, hall-radio, railtech). It stays student-facing, introductory and defensive. Locating and switching off a rogue transmitter is a defensive task.

One thing not counted as a defect: the `logs.radio-evidence` recipe and its tests remain in `tools/` and `docs/drafting/verify-hooks.md`, though no exam item now uses it. It is tooling, outside the exam package, and its tests pass.

## 4. Findings

### Earlier findings

Opus has no open or disputed exam 1 finding, and `council next` lists none.

### New findings

None.

### Changed items: the old decision

| Item | Batch finding | Old decision gone? | New collision? |
|---|---|---|---|
| Q24 (s02 rewritten) | batch-opus-r1-05 | Yes. There is no jamming-indicator decision and no zone link counts. Exam 1 has no 3.5.E.2 item. | None. Exam 3 Q51 (spot the look-alike name), Exam 4 FRQ A (register mismatch, simultaneous IDs, repeated scans) and Exam 2 FRQ A(ii) (noise scan by place) all differ from locating by triangulation. |
| Q25 | (set reopened by s02) | Not applicable. Only the row reference changed. | None. It shares no decision with Exam 2 FRQ A(i). |
| Q26 | (set reopened by s02) | Not applicable | None |

The batch stage formally owns batch-opus-r1-05. On this build its repeated decision is gone, and I will record it as `fixed` in the next Opus batch round.

## 5. Coverage

- **Solved in full this round:** Q24, Q25 and Q26 at the hashes above. The 57 other MCQs and the FRQ carry earlier Opus full solves at unchanged hashes.
- **Read in full this round:**
  - Section I pp. 1–20 as text, with pp. 8–9 also as 150 dpi images;
  - explanations p. 6 as a 150 dpi image.
- **Records read after the freeze:**
  - Exam 1: `q24.yaml`, `q25.yaml`, `q26.yaml`, `exam-1-s02.yaml`, the README diff since `a8937ba`, and the fingerprints of all 60 items.
  - Tooling: `tools/apcy/verify/hooks/radio.py`, and the radio and look-alike entries in `docs/drafting/verify-hooks.md`.
  - For comparison: exam 2 `frq.yaml` parts A(i) and A(ii) and the `q27` match; exam 3 `q51.yaml`; exam 4 `frq.yaml` S1 and parts A(i)–(iii); exam 5 `q27.yaml`.
  - Reviews: `reviews/exam-1/opus-r7.md`, plus the finding sections and ledger rounds of `astra-r11.md` and `astra-r12.md`.
- **Criterion 8:** Section I pp. 8–9 and explanations p. 6 were inspected at 150 dpi. The other 62 pages are unchanged by hash since round 7, so that coverage carries. No page was removed.
- **Not done:**
  - `make check` (step 4a);
  - mutation or permutation sweeps;
  - the PDF qualification container in the README;
  - a fresh text read of Section II, which is unchanged (`frq_hash` and its page hashes are equal to round 7, when I read it in full).

## 6. Ledger entry

The round is appended to `reviews/exam-1/ledger.yaml`. It records:
- Q24–Q26 as covered items with full solves;
- no findings;
- every score at 100;
- all 65 `pages` rows from `build/exam-1/pdf/pages.json`.

The hashes file is `reviews/exam-1/hashes-opus-r8.json`, a copy of `build/exam-1/hashes.json`, identical to `hashes-astra-r12.json`.
