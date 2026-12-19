# Exam 1 · Fable · Round 5

## 1. Header

| Field | Value |
|---|---|
| Exam | `exam-1` (Practice Exam 1) |
| Stage and round | Fable, round 5 (changed-item re-review, P29–P34, ruling R16) |
| Reviewer model | `claude-fable-5-2` |
| Date | 2026-12-20 |
| Commit | `c96f1a7e60618d89082d01d1f70858e99dc25971` (fetched from `review/opus-r8-1`) |
| `exam_hash` | `7d3b6ad14cf35c499437f7ed257237d6853c5c71550a30a268ee2eddbe16194c` |
| `frq_hash` | `1eed74a47d2015a66d2466a0a9a89bd3e66572365c7adc62aabe072c91da426d` (unchanged since round 3) |
| Manifest hash | `2ecb5061eed7458fdf9e58bece2204136028d5c2815ce51bac626ecf3a8449c7` |
| `hashes.json` sha256 | `6de523059dabafa33c2710145eb6f30eaae8b63d85bf1af35cd0e8c5c5af190e` |
| Review brief sha256 | `ddc09a4708754c76dd16d561d0c0ddb4e84121534f96fc376837e4b983eddd27` |
| Issue | #53 |
| Scope | `changed`. Items: `exam-1-q24`, `exam-1-q25`, `exam-1-q26`. Pages: `section-i.pdf` 8, 9; `explanations.pdf` 6. Removed pages: none. Criteria scored: 1–9 and Overall. Unresolved earlier findings: none. |

**Result.** My three saved answers equal the key, and each question has one defensible answer. I recorded one Minor finding under criterion 9: the three access-point names the revision introduced are not in the Exam 1 registry namespace. Criteria 1–8 are 100, criterion 9 is 99 and Overall is 99. The repeated decision behind `batch-opus-r1-05` is gone, and the new Q24 collides with no 3.5.E cell in the other four exams.

I compiled and rendered Exam 1 in the Debian TeX container (`render check: 0 failure(s)`). `uv run apcy council next exam-1` then named stage `fable`, the three items above, the three pages above, no removed pages and no unresolved findings. That matches the task.

### Clean-room attestation

- I worked only from this repository at the commit above and from general knowledge. I did not open, search for or fetch the course and exam description or text from it, any scratchpad discovery file, `bluebook-refs/`, `clones/`, `audits/`, reference screenshots, or the real exam app or its guides. I asked no one for a summary and followed no source locator. My repository searches excluded the dirty-room folders.
- The clean index files I used are unchanged since `13f1685`, the commit `docs/clean-room/wall-log.md` records as certified.
- I wrote only this report, `hashes-fable-r5.json` and one ledger round.

### Solve-before-key attestation

1. I viewed Section I pages 8 and 9 of the bundle's `section-i.pdf` at 160 dpi. They hold the whole Q24–26 set.
2. I saved answers and reasoning for Q24, Q25 and Q26 in the bundle's `solve-table.yaml` at **2026-12-20T08:01:38+09:00**, with sha256 `7dfb7bb3b81ca6cce6d570178c5353c6b9175f0ce2ff70b1da1c332463873f81`. I have not changed the file since.
3. Only after that did I open `sealed/`, the item records, the stimulus record, the blueprint, the ledger, `astra-r11.md`, `astra-r12.md`, `opus-r8.md`, the batch reports and the diff of the change.

## 2. Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 24 | `exam-1-q24` | `302d1ff29d60` | D | D | yes | agree | - |
| 25 | `exam-1-q25` | `ded7a01a2b5d` | C | C | yes | agree | - |
| 26 | `exam-1-q26` | `0cf8449b243e` | D | D | yes | agree | - |

The other 57 questions and the FRQ keep their earlier Fable full solves under P34. Their hashes equal those in `hashes-fable-r4.json`; only these three item hashes and the `exam_hash` differ. `fable-r5-01` concerns the names in the shared source and is not a defect in any one item's key, so the verdicts stay `agree`.

### Reasoning, saved before the key was opened

- **Q24, D.** Rows 1–6 give ap-north −71 and −72 dBm, ap-south −44 and −45 dBm, and ap-lounge −66 and −62 dBm. Readings closer to zero are stronger, and the introduction says a closer access point reads stronger. The transmitter is therefore nearest ap-south, by the south platform stairs.
  - A: ap-north is logged first only because of scan order (:02 before :04 and :07), and it has the weakest reading.
  - B: the lounge reading did rise from −66 to −62, but it stays about 17 dB below ap-south.
  - C: it contradicts the stated assumption and three readings that agree across both scans.
- **Q25, C.** Row 7 says a test emitter floods the dispatch office's wireless frequencies from 09:00 to 09:05. The tablet's reports and schedules both cross the wireless link there, so both stop. The desktop's print jobs use a separate cable and get through. A and B treat interference as one-directional. D extends it to the cable.
- **Q26, D.** The staff review marks ev-41 (96%, alert), ev-43 (88%, no alert), ev-45 (91%, alert) and ev-46 (84%, no alert) as malicious. Two confirmed attacks scored below 90% and raised no alert. C misses ev-46. A reads only the alerts that fired. B argues the wrong direction, and the benign event at 52% raised no alert.

### Independent recomputation (P12)

- **Q25** (`logs.radio-test`) and **Q26** (`logs.reviewed-misses`) are `computed`. Both pass their hooks and my hand results agree. `apcy verify exams/exam-1` reports 21 script-verified and 39 conceptual items.
- **Q24** is `kind: none`. No recipe in `verify-hooks.md` places a transmitter from per-access-point readings, so rule 6.2 is met. The student still has to apply the stated assumption and reject the report-order and trend cues.
- **The log agrees with itself.** Rows 1–6 are two scans five minutes apart (08:25 and 08:30), each in the order north, south, lounge. The 08:40:12 notice comes before the 09:00–09:05 test and is row 7, the row Q25 names. All seven rows carry `hall-radio wlc[312]`.

## 3. Scores

| Criterion | Score | Findings that lowered it | Basis this round |
|---|---:|---|---|
| 1 Item correctness | 100 | - | Three questions solved in full; keys equal my answers; computable results recomputed |
| 2 Framework alignment and calibration | 100 | - | Each decision traced to its EK and skill action in the clean index |
| 3 Distractor quality and answer spotting | 100 | - | Every option tried in the stem; lengths, order and key positions checked |
| 4 Novelty and leakage | 100 | - | Set checked alone and against the exam and the other four exams; `dupes.md` and `leaks.md` read |
| 5 Whole-exam construction | 100 | - | Whole exam re-read; README counts recounted from the records |
| 6 FRQ and scoring guidelines | 100 | - | FRQ unchanged (`frq_hash` equal to round 3); the round 3 full solve carries under P34 |
| 7 Diversity inside the exam | 100 | - | Whole exam re-read and regrouped around the changed set |
| 8 Presentation | 100 | - | All 3 changed pages seen at 160 dpi; 62 unchanged pages carried by hash |
| 9 Other findings | **99** | `fable-r5-01` (−1) | Step 4a light verification; see sections 4 and 5 |
| Overall | **99** | `fable-r5-01` | Lowest of 1–9 |

### Per-criterion assessment

**C1 (100).**
- Each of the three questions has exactly one defensible option, and it is the key.
- With the sentence "Assume that the closer an access point is to a transmitter, the stronger its reading" printed, D is the only location the readings support, and C is decidably wrong.
- The facts in the Q24 explanation and option notes are true of the log: −44/−45 at rows 2 and 5, −66/−62 at rows 3 and 6, −71/−72 at rows 1 and 4. "Readings closer to zero are stronger" is right for dBm.
- The explanation calls the comparison triangulation. That is the index's own term in 3.5.E.1.
- The Q25 and Q26 explanations are unchanged and still true against the revised source.

**C2 (100).**
- **Q24** rests on 3.5.E.1: once a look-alike name turns up, triangulating its signal locates the rogue access point so it can be switched off. The stem supplies the look-alike name and the goal, and asks for the location. Nothing the key needs lies outside the index.
- **Skill 3.D** (examine digital evidence to find an attack) fits reading six controller rows to place the transmitter. The printed assumption turns the item into an application of the EK to evidence, not recall, which is what 3.D asks for.
- **Difficulty** `medium` at 65 seconds is honest for three paired comparisons and two true-but-irrelevant cues. `ai_support: none` is honest.
- **Q25** (1.3.B.2, 1.A) and **Q26** (3.5.B.3 and 3.5.B.4, 3.C, `output-review`) are aligned as in round 4.
- Blueprint slot 24 equals the record (`ek: [3.5.E.1]`, `look-alike-broadcast-triangulation`). `blueprint conform --complete` passes.

**C3 (100).**
- **Q24 distractors.** Each rests on a true observation read wrongly. A uses the order of the reports, which is real. B uses the 4 dB rise at the lounge, which is real. C denies that readings can locate at all. The tags `report-order-as-proximity`, `signal-change-as-location` and `readings-cannot-locate` match.
- **Length and grammar.** The options run 81, 83, 82 and 95 characters, so the key is the longest by 12. A–C join the reason with "because" and D with "where". I tried each as a test-wise cue and judged neither material: every option pairs a place with a reason, "stronger" appears in B as well as D, and `lint style` passes.
- **Across the form.** The key is uniquely longest in 7 of 60 questions (Q24, 31, 40, 43, 46, 54, 56). Keys are 15 each of A–D with no run longer than 2. `keys check --complete` passes.
- Q25 and Q26 options are unchanged and still work against the revised source.

**C4 (100).**
- `apcy dupes` reports 385 items and 70 FRQ parts with 0 failing, 0 waived and 0 reported pairs and 0 leak candidates. I read `build/dupes.md` and `build/leaks.md`.
- **Inside the set.** Q24 uses rows 1–6, Q25 uses row 7 and Q26 uses the table. With the other two covered, each still stands alone. No table row or option gives away another answer.
- **Across the exam.** Q24's stem states that the name imitates the staff network. No other Exam 1 question asks the student to spot an evil twin, and nothing else in either section says that signal strength places a transmitter. Section II has no wireless content.
- **Fingerprint.** `infer / log-line / forward`, `look-alike-broadcast-triangulation` describes the item as drafted.
- The cross-exam comparison is in section 4.

**C5 (100).** I re-read all 60 questions and Section II.
- Recounted from the 60 records: units 6/10/14/14/16, skill categories 18/24/18, difficulty 16/29/15, five sets holding 16 questions, 15 keys per letter.
- Estimated time is 3,996 seconds (66.6 of the 80 minutes), under the 4,400-second budget. Q24 stays at 65 seconds.
- The README's reading load is 6,029 words. That is inside 5,500–7,000 and 3.1% below the five-exam mean of 6,222, inside the ±8% band.
- `tests/test_exam_readme.py` reproduces the README table and the three hashes.
- Directions and timings on the booklets match `specs/exam-format.md`. The README still states the R6 assumptions as assumptions.
- `blueprint check`, `blueprint conform --complete` and `keys check --complete` pass, on each exam and on all five together.

**C6 (100).** The FRQ, its sources and its scoring guidelines are unchanged. `frq_hash` equals the value I solved and scored in round 3, and the Section II, scoring-guideline and worksheet page hashes equal my round 4 rows. `apcy frq check` reports 3 script-verified and 11 judgment-only parts.

**C7 (100).** I regrouped the 60 questions by LO, task shape, evidence kind, direction, scenario and misconception.
- Q24 is the only 3.5.E question. Only LO 4.4.A appears twice, and no fingerprint concept repeats.
- Q24 shares `infer / log-line / forward` and skill 3.D with Q59. Q59 judges whether a spray alert should be narrowed to one source address. Different LO and decision.
- The nearest in form is Q35, which compares each door's opening time with that door's normal range. Q24 compares one broadcast's strength across three places. Different LO (2.4.C), mechanism and conclusion.
- The set's three questions now ask three unlike things: place a transmitter, predict which transfers a test stops, and count a model's misses. Q24 and Q25 no longer both turn on jamming, which is an improvement on round 4.
- Q26 is now the only question that leads its options with Yes or No.
- Keys for Q20–Q29 run D B C A D C D A D A. Key letters follow no content pattern.

**C8 (100).** I viewed the three listed pages at 160 dpi.
- **Section I page 8.** The set header, the new seven-line introduction, seven log rows with arrow-marked continuation lines, the seven-row table, Q24 whole with its four options, and the "continue on the next page" footer. Nothing is clipped. The page is full but not crowded.
- **Section I page 9.** The "continued" header, Q25 with "row 7", Q26, then Q27–Q29.
- **Explanations page 6.** Q23, Q24 and Q25. The Q24 paragraph and four option notes are student-facing, carry no production note and agree with the record.

The other 62 page hashes equal my round 4 ledger rows, so their inspection carries. No page was removed. `page-proof.md` records both changes with dated notes.

**C9 (99).** Light verification under step 4a; every command I ran passed (section 5). The changed text is original, introductory and defensive: finding and switching off a rogue transmitter is a defender's task, and no tool or procedure for an attack appears. One Minor finding, `fable-r5-01`, concerns rule 5.4.

## 4. Findings

### Earlier findings (P30)

None open or disputed. `fable-r1-01` and `fable-r1-02` were closed as fixed in round 2, and the FRQ parts they concern are unchanged.

### New finding

#### fable-r5-01 · The three new access-point names are not in the Exam 1 namespace

**Open · criterion 9 · Minor · −1.**

- **Location.** `exams/exam-1/stimuli/exam-1-s02.yaml`: the introduction and log rows 1–6 (`ap=ap-north`, `ap=ap-south`, `ap=ap-lounge`). `exams/exam-1/items/q24.yaml`: options A and D, all four option notes and the explanation. Rendered on Section I page 8 and explanations page 6.
- **Rule.** Content rule 5.4: every host comes from the exam's own namespace in `registry/scenarios.yaml`, inside logs and explanations too. The drafter brief adds: "If the cluster needs a name that is not there, add it to the registry first."
- **Finding.** `ap-north`, `ap-south` and `ap-lounge` name three network devices in host form. The `exam-1` namespace lists twelve hostnames and none of the three is among them.
- **Why I count an access point as a host.** The registry does. Each namespace registers its access point as a hostname: `tour-ap` (Exam 1, printed in Q38), `grove-ap`, `cutroom-ap`, `bench-ap` and `class-ap`. I also scanned the `key=value` log fields of all five exams for hyphenated device labels missing from the namespace. These three are the only ones.
- **Why the gate is green.** `apcy registry check` passes because the harvest reads `host=`, `hostname=`, `Host:` and syslog hosts, and the names sit in an `ap=` field and in prose. A passing gate does not waive the rule (P24).
- **Why it matters.** The cross-namespace search covers registered names only. Unregistered names as generic as `ap-north` and `ap-south` could be reused in another exam or in the study pool without any check noticing, which is the sharing rule 5.4 exists to prevent.
- **No collision today.** A search of the repository outside `reviews/` and the dirty-room folders finds the three names only under `exams/exam-1/`.
- **Verified by opening.** `registry/scenarios.yaml` lines 4–13, the two records above, `docs/contracts.md` (the Registry harvest table) and `docs/drafting/drafter-brief.md` line 23.
- **Candidate fix.** Add `ap-north`, `ap-south` and `ap-lounge` to `namespaces.exam-1.hostnames`. Exam 3 and Exam 5 already carry longer hostname lists, so the schema allows it. This changes no exam record, so `exam_hash` would stay the same.

No other verdict or score is affected.

### Check that the old decision is gone

| Item | Batch finding | Old decision in Exam 1 | Now |
|---|---|---|---|
| Q24 and source s02 | `batch-opus-r1-05` (with Exam 2 FRQ A(i)) | Judge from per-zone link counts whether every device in one area failed, the jamming indicator of 3.5.E.2 | Gone. The source prints no zone counts, and no Exam 1 question rests on 3.5.E.2. Q24 places a transmitter from three readings under 3.5.E.1. Exam 2 A(i) keeps the indicator alone. |
| Q25 | none (set reopened) | Not applicable; only "row 9" became "row 7" | It predicts which transfers a known, announced test stops (1.3.B.2). It does not diagnose jamming, so it does not repeat Exam 2 A(i). |
| Q26 | none (set reopened) | Not applicable; text unchanged | No change. |

The formal status of `batch-opus-r1-05` belongs to the batch stage.

### Q24 against every 3.5.E cell in the batch

| Cell | EK | Decision and evidence | Against Exam 1 Q24 |
|---|---|---|---|
| Exam 1 Q24 | 3.5.E.1 | Place a look-alike network's transmitter by comparing one broadcast's strength at three access points in two scans | - |
| Exam 2 Q16 | 3.5.E.4 | Trace a surge in distinct source addresses at a switch, net of an approved test | Different EK, evidence and decision |
| Exam 2 FRQ A(i) | 3.5.E.2 | Name jamming from every sensor in one zone losing its link | Different EK. Q24 has no link counts and no outage. |
| Exam 2 FRQ A(ii) | 3.5.E.2 | Choose where to scan for radio noise, using a map of zones to blocks | Both end in a place, but A(ii) picks a test site from a map and Q24 infers a transmitter's place from readings. Different decision. |
| Exam 3 Q51 | 3.5.E.1 | Pick the survey row whose name is a near copy of the staff network's | Same EK, first half against second half. Q24 states the look-alike in its stem and asks only where it is. The fingerprints differ in two fields (`locate / table-row` against `infer / log-line`), so rule 1.4 holds. |
| Exam 4 Q39 | 3.5.E.5 | Justify a DNS record check from an unexplained drop in visits | Different EK and decision |
| Exam 4 FRQ A(i) | 3.5.E | Suspect an evil twin from a radio identifier missing from the register | Detection by register mismatch. No location is asked. |
| Exam 4 FRQ A(ii) | 3.5.E | Tell two simultaneous identifiers from one radio changing channel | Its no-earn rule rejects "a change in signal strength alone". Strength decides nothing there. |
| Exam 4 FRQ A(iii) | 3.5.E | Plan repeated scans compared with the register | Its notes say no location search is required, and "record the strongest signal" is a no-earn example. |
| Exam 5 Q27 | 3.5.E.7 | Judge an AI statement about an internal scan against a switch record | Different EK and decision |

No cell repeats Q24's decision. I also searched all five exams for `triangulat`, `dBm`, `strongest`, `look-alike`, `evil twin`, `unmanaged` and `ssid`. Outside the cells above, the only hits are Exam 1 Q38 (strongest encryption protocol) and Exam 4 Q45, where a stronger signal is a distractor for which network to trust under 1.3.C. Neither places a transmitter.

Two points for the batch reviewer, neither a finding here:

1. **Three exams now draw on EK 3.5.E.1.** Exam 1 locates, Exam 3 spots the name, and Exam 4 detects by identifier and plans the schedule. The decisions are distinct, and Exams 2 and 5 test the LO through other EKs, so the LO is not tested the same way in every exam.
2. **Exam 1's log rows and Exam 4's FRQ S1 share field names** (`ssid=…` and `signal=-NNdBm`). The fields are the natural ones for a wireless scan. Strength decides in Exam 1 and is a non-deciding field in Exam 4, so the shared grammar does not carry a shared trick.

### Other neighbours the brief names

- **Q22 against Exam 5 Q39, and Q33 against Exam 2 Q54.** None of the four records has changed since round 4, so my round 4 judgments stand: different decisions.
- **Exam 5 Q08 against Q18 and Q49.** Exam 5 Q08 changed after round 4, so I read it. It filters three camera clips by zone and a six-second window and says what the confirming clip shows (breakers switched off). Q18 names dumpster diving from a scenario. Q49 traces which two services share one power source in a diagram. Q49 and Exam 5 Q08 both involve cut power, but one is a dependency trace and the other a clip selection. No collision with Exam 1.

### Observations with no deduction

1. **"The wireless access point" in Q25.** The new introduction lists the controller's three access points, and none is in the dispatch office. Q25 then says a tablet in the dispatch office "sends reports to the wireless access point". Before the rewrite the introduction spoke of each zone's access points, so the reference resolved. Nothing printed is contradicted, and C holds on either reading: the tablet is in the flooded zone and its link is wireless in both directions. I can place no rule that it breaks, so I record it without a deduction (P16). If the source is touched again, "the office's wireless access point" would settle it.
2. **Minus signs.** The Q24 explanation and option notes print "-44 and -45 dBm" with a hyphen, as the log does. The Q23 explanation on the same page uses a true minus in "3.6 − 1.5". The values are quoted from the log and are legible.
3. **Round 4 observation closed.** I noted then that the introduction named three zones and the log showed two. The new introduction names only places the log uses.
4. **Batch EK coverage.** `blueprints/README.md` now gives 297 of 335 EKs for Section I, one fewer than before, because 3.5.E.2 is now tested only in Exam 2's FRQ. `blueprint-rules.md` sets no EK minimum.

## 5. Coverage

### Read or solved in full

| Material | Coverage |
|---|---|
| `section-i.pdf` | All 20 pages as text. Pages 8 and 9 at 160 dpi |
| `section-ii.pdf` | All 19 pages as text |
| `explanations.pdf` | Page 6 at 160 dpi |
| Records | `items/q24.yaml`, `q25.yaml`, `q26.yaml` and `stimuli/exam-1-s02.yaml` in full; the diff from `6ac8ca1` (my round 4 commit) to this commit for Exam 1, `blueprints/` and `tools/apcy/verify/hooks/radio.py`; fingerprints, keys, difficulty, timing and option lengths of all 60 records; blueprint slot 24; both new `page-proof.md` notes |
| Clean index | 3.5.E.1 to 3.5.E.7 and the 3.5.E open point, 1.3.B.2, 3.5.B.3, 3.5.B.4; skill 3.D; `specs/exam-format.md` figures |
| Registry | `registry/scenarios.yaml` (all namespaces' hostnames), `schemas/registry.schema.json`, the Registry section of `docs/contracts.md` |
| Other exams | Exam 2 Q16, Q27 and FRQ A(i)–(ii); Exam 3 Q51; Exam 4 Q39, Q44, Q45, FRQ S1, S2 and A(i)–(iii); Exam 5 Q08 and Q27 |
| Reports, after my solves | `opus-r8.md` in full; the finding and score sections of `astra-r11.md` and `astra-r12.md`; the `batch-opus-r1-05` entries in `reviews/batch/opus-r2.md`; the drafter's Q24 fix summary |

Carried under P34: the earlier full solves of the 57 unchanged questions and the FRQ, and the earlier inspection of the 62 unchanged pages.

### Commands run (step 4a)

All on the host after `make setup`, except the container render. All exited 0.

- Container: `apcy compile` and `apcy render` for Exam 1, `render check: 0 failure(s)`.
- Each of Exams 1–5: `apcy validate`, `apcy verify` (21, 14, 15, 11 and 21 script-verified), `apcy blueprint conform --complete` and `apcy keys check --complete`.
- All five together: `apcy blueprint conform --complete` and `apcy keys check --complete`.
- Exam 1 README: `apcy compile exams/exam-1`, `apcy compile exams/exam-1 --check` and `python tests/test_exam_readme.py`. The host compile left `build/exam-1/hashes.json` and `build/exam-1/pdf/pages.json` byte-identical to the container output.
- `apcy dupes`, `apcy frq check exams/exam-1/frq.yaml`, `apcy blueprint check`, `apcy registry check`, `apcy lint safety` and `apcy lint style` (two length warnings, both in a fixture).
- `uv run python -m pytest -q tests/test_exam_1_evidence.py tests/test_verify_radio.py tests/test_verify_set1.py`: 63 passed.
- `uv run python -m pytest -q tests/test_exam_plans.py tests/test_blueprint_freeze.py tests/test_exam_readme.py`: 127 passed.
- `apcy council check` and `apcy council status exam-1` after adding the ledger round.

My 65 page hashes equal the rows Opus recorded for round 8.

### Not covered

- **`make check`.** Not run, by the step 4a instruction. This commit has no published `verified-content` or `verified-guard` status. The orchestrator's full local gate on the PR stands in for it and must pass before merge.
- **`apcy guard` and `apcy frq gate`.** Not run. They are part of the gate above, and the FRQ is unchanged.
- **README PDF qualification** (`qualify-pdf.sh` in ENV-PDF). Not run. I used the container render script from the common brief.
- **Exam 2–5 README commands beyond those listed.** I ran `compile`, `compile --check` and the README script for Exam 1 only. The pytest README file covers all five.
- No mutation or permutation sweeps, per step 4a.

## 6. Ledger entry

One round is appended to `reviews/exam-1/ledger.yaml`: stage `fable`, the three covered items with full solves, scores of 100 for criteria 1–8 and 99 for criterion 9 and Overall, the finding `fable-r5-01` as `open`, and all 65 `pages` rows from `build/exam-1/pdf/pages.json`. `reviews/exam-1/hashes-fable-r5.json` is a copy of `build/exam-1/hashes.json`.
