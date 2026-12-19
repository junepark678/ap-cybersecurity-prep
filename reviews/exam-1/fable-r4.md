# Exam 1 · Fable · Round 4

## 1. Header

| Field | Value |
|---|---|
| Exam | `exam-1` (Practice Exam 1) |
| Stage and round | Fable, round 4 (changed-item re-review, P29–P34, ruling R16) |
| Reviewer model | `claude-fable-5-2` |
| Date | 2026-12-20 |
| Commit | `6ac8ca10fdb00da4dbaca8d84fe1c60c6a6edbfb` (fetched from `review/opus-r7-1`; exam content equals `9addbad` on `fix/53-batch-r2`) |
| `exam_hash` | `0fff4b8743dbdc7143d7d2eb91105ed88090106ec9b3117ff35ae03ed196dfbd` |
| `frq_hash` | `1eed74a47d2015a66d2466a0a9a89bd3e66572365c7adc62aabe072c91da426d` |
| Manifest hash | `2ecb5061eed7458fdf9e58bece2204136028d5c2815ce51bac626ecf3a8449c7` |
| `hashes.json` sha256 | `dd69da91e9ecaf8b0bacf2dedaee2a1403292b6ec668e38bdb7372197705a341` |
| Review brief sha256 | `ddc09a4708754c76dd16d561d0c0ddb4e84121534f96fc376837e4b983eddd27` |
| Issue | #53 |
| Scope | `changed`. Items: `exam-1-q22`, `exam-1-q24`, `exam-1-q25`, `exam-1-q26`. Pages: `section-i.pdf` 7, 8; `explanations.pdf` 5, 6. Removed pages: none. Criteria scored: 1–9 and Overall. Unresolved earlier findings: none. |

**Result.** My four saved answers equal the key. I found no defect. All nine criteria and Overall are 100. The two repeated decisions that Opus's batch round 1 named in this exam are gone, and I found no new collision with the other four exams. Criterion 9 rests on the light verification in step 4a; section 5 says what that leaves to the orchestrator.

I compiled and rendered Exam 1 in the Debian TeX container (`render check: 0 failure(s)`). `uv run apcy council next exam-1` then named stage `fable`, the four items above, the four pages above, no removed pages and no unresolved findings. That matches the task.

### Clean-room attestation

- I worked only from this repository at the commit above and from general knowledge. I did not open, search for or fetch the course and exam description or text from it, any scratchpad discovery file, `bluebook-refs/`, `clones/`, `audits/`, reference screenshots, or the real exam app or its guides. I asked no one for a summary and followed no source locator.
- The clean index files I used are at commit `13f1685`, which `docs/clean-room/wall-log.md` records as certified. None has changed since.
- I wrote only this report, `hashes-fable-r4.json` and one ledger round.

### Solve-before-key attestation

1. I viewed Section I pages 7, 8 and 9 of the bundle's `section-i.pdf` at 150 dpi. Q25 and Q26 are printed on page 9, which is outside the listed changed pages.
2. I saved answers to Q22, Q24, Q25 and Q26 at **2026-12-20T06:22:10+09:00**, before opening `sealed/`, any item record, a blueprint, a key, the ledger, any report, the batch findings or the diff of the change.

| Saved file (under `build/review-bundle/exam-1/fable/`) | sha256 |
|---|---|
| `solve-table.yaml` | `0f07c94cbcd6cdbdbcf9df0ef376ed902c8833c3c25a58d64a9d1748b0457459` |
| `solve-notes-r4.md` (reasoning and one pre-key note) | `654f63c6bafe87d12f0b0229bac3a405156120a4979c4ffe828dfaaacc43bef4` |

3. I did not change either file afterwards. I read `reviews/batch/opus-r1.md`, the drafter's round 2 summary, `astra-r10.md` and `opus-r7.md` only after my verdicts were fixed.

## 2. Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 22 | `exam-1-q22` | `35bbda8187bd` | C | C | yes | agree | - |
| 24 | `exam-1-q24` | `9254b88e4938` | D | D | yes | agree | - |
| 25 | `exam-1-q25` | `ee4e8a8133db` | C | C | yes | agree | - |
| 26 | `exam-1-q26` | `a9ec380f0183` | D | D | yes | agree | - |

The other 56 questions and the FRQ keep their earlier full solves under P34. Their hashes equal those in `hashes-fable-r3.json`; only these four item hashes and the `exam_hash` differ. I re-read all 60 questions and Section II for criteria 5, 7 and 9.

### Reasoning for the four questions

- **Q22, C.** Frames that each claim a new source address each take an entry in the switch's address table. With the table full the switch sends frames out of every port, so the laptop receives traffic meant for other computers. A describes altering a gateway's mappings, which a stream of source addresses on a switch does not do. B needs one copied address, and the stem says each frame claims a different one. D says other computers cannot send; the flood exposes their frames and does not stop them.
- **Q24, D.** Rows 3 and 5 show 50 of 64 and then 51 of 66 hall devices still connected. Row 9 describes an emitter flooding a zone's frequencies, which would cut off the zone's devices broadly. A partial loss of about a fifth does not show that. A rests on a relative count (the lounge had none). B rests on repetition. C says "No" for a reason from outside the two reports, and a jammer that stops would also end with recovery.
- **Q25, C.** The tablet's reports and schedules both cross the wireless link in the zone the test floods. The print jobs use a cable. Both wireless transfers stop and the print jobs get through.
- **Q26, D.** The staff review marks ev-41, ev-43, ev-45 and ev-46 malicious. Alerts were raised only at 96% and 91%. ev-43 (88%) and ev-46 (84%) are confirmed attacks below the cutoff with no alert. C counts one of the two. A ignores them. B concerns false alerts, and no benign event reached 90%.

### Independent recomputation (P12)

- **Q25** is `computed` (`logs.radio-test`) and **Q26** is `computed` (`logs.reviewed-misses`). Both pass their hooks, and my hand results above agree.
- **Q24** is `kind: none`. I checked all eight summary rows: devices equals connected plus failed in each (61, 9, 64, 9, 66, 8, 63, 8). The hall's failures at 08:10 and 08:15 (14 and 15) exceed the lounge's (0 and 0), so the stem's premise holds for the zones shown. Deciding whether a stated reason settles the question needs judgment, so `kind: none` is right.
- **Q22** is `kind: none`. It is a stem-only mechanism item with nothing to compute.

## 3. Scores

| Criterion | Score | Findings that lowered it | Basis this round |
|---|---:|---|---|
| 1 Item correctness | 100 | - | Four questions solved in full; keys equal my answers; computable results recomputed |
| 2 Framework alignment and calibration | 100 | - | Each decision traced to its EK and skill action in the clean index |
| 3 Distractor quality and answer spotting | 100 | - | Every option tried in the stem; lengths, order and key positions checked |
| 4 Novelty and leakage | 100 | - | Changed items compared with each other, the rest of the exam and the other four exams; `dupes.md` and `leaks.md` read |
| 5 Whole-exam construction | 100 | - | Whole exam re-read; README counts recounted from the records |
| 6 FRQ and scoring guidelines | 100 | - | FRQ unchanged (`frq_hash` equal to round 3); round 3 full solve carries under P34 |
| 7 Diversity inside the exam | 100 | - | Whole exam re-read and regrouped around the changed items |
| 8 Presentation | 100 | - | All 4 changed pages seen at 150 dpi; 61 unchanged pages carried by hash |
| 9 Other findings | 100 | - | Step 4a light verification; see section 5 |
| Overall | 100 | - | Lowest of 1–9 |

### Per-criterion assessment

**C1 (100).** Each of the four questions has one defensible option and it is the key. The facts in the explanations are true: a switch learns ports from source addresses and broadcasts once its table is full; the hall counts are 50 of 64 and 51 of 66; row 7 is the hall's 08:20 recovery; the two missed events are at 88% and 84%. The source agrees with itself after the change. Rows 4 and 6 now read 9 of 9 and 8 of 8 connected, every row balances, and no item, option note or explanation still refers to a lounge outage. The Q24 explanation's reason for rejecting C (interference that stops also ends with devices reconnecting) is sound without the old lounge contrast.

**C2 (100).**
- Q22 rests on 3.1.A.2 and skill 1.A. The index gives the whole chain: frames that each claim a different address force the switch into broadcast mode, every frame is broadcast, and the adversary collects the traffic. The key is that chain. The three distractors are ARP poisoning and MAC spoofing from 3.1.A.1 and a denial-of-service reading. Nothing the key needs lies outside the index.
- Q24 rests on 3.5.E.2 (jamming is indicated when every wireless device in one physical area fails to connect) and skill 3.D. The key applies that clause to a partial loss.
- Q25 rests on 1.3.B.2 (interference stops traffic between users and the access point) and skill 1.A. Q26 rests on 3.5.B.3 and 3.5.B.4 and skill 3.C; `ai_support: output-review` is honest.
- Difficulty is honest: Q22, Q24 and Q25 at `medium` and Q26 at `hard`. Q22's estimate rose from 55 to 60 seconds, which fits four two-clause options. The blueprint slots equal the records, and `blueprint conform --complete` passes.

**C3 (100).**
- Q22: the four options share one grammar ("The frames …, so …") and run 95 to 105 characters. The key is one character longer than B and D, which is not a cue. Each distractor is a real confusion and is decidably wrong: A names a different table on a different device, B contradicts "each claiming a different" address, and D gives the wrong outcome for a full table. B can be discarded from the stem alone by a careful reader, but that one-against-many distinction is exactly what separates spoofing from flooding, so I count it as fair.
- Q24: A, B and C carry three distinct misreadings (largest count, repetition, recovery). C is a "No" with a reason that cannot decide the question and is clearly weaker than D.
- Q25 and Q26 are unchanged in text. Their options still work against the revised source.
- Across the form the key is uniquely longest in 6 of 60 questions. Keys are 15 each of A–D with no run longer than 2. `keys check --complete` passes.

**C4 (100).** `apcy dupes` reports 385 items and 70 FRQ parts with 0 failing, 0 waived and 0 reported pairs and 0 leak candidates; I read both `build/dupes.md` and `build/leaks.md`. Within the exam, no other item or FRQ source mentions a switch's address table or says what a flood of source addresses does. ev-46 in the Q24–26 table ("copies the hardware address of a registered ticket scanner") is MAC spoofing and does not answer Q22. Inside the set, Q24 uses rows 3 and 5, Q25 uses row 9 and Q26 uses the table; none gives away another. The fingerprints describe the items as drafted (`trace / flooded-switch-broadcast-capture`, `partial-zone-loss-short-of-jamming-pattern`). The cross-exam comparison is in section 4.

**C5 (100).** Recounted from the 60 records: units 6/10/14/14/16, skill categories 18/24/18 (inside the 15–24 band of `blueprint-rules.md`), difficulty 16/29/15, five sets holding 16 questions, 3,996 seconds (about 66.6 of the 80 minutes). `tests/test_exam_readme.py` reproduces the README table, including 5,980 words and the three hashes. Directions and timings on the booklets match `specs/exam-format.md` (60 questions in 80 minutes, one question in 50 minutes). The FRQ is unchanged and still follows its plan. `blueprint check` passes, and `blueprint conform --complete` and `keys check --complete` pass on each exam and on all five together. The README still states the R6 assumptions as assumptions.

**C6 (100).** The FRQ, its sources and its scoring guidelines are unchanged: `frq_hash` equals the value I solved and scored in round 3, and the Section II and scoring-guideline page hashes equal that round's. `apcy frq check` reports 3 script-verified and 11 judgment-only parts. I re-read Section II for criteria 5, 7 and 9 and found nothing the Section I changes disturb.

**C7 (100).** Grouped by LO, task shape, evidence kind and direction, the changed items repeat no decision in the exam. Only LO 4.4.A appears twice, and no fingerprint concept repeats. Q22 is now one of six `trace` items; the nearest in form is Q46 (how a buffer overflow interrupts sales), which is a different LO, mechanism and outcome. Three stems begin "Which sequence" (Q22, Q42, Q46) out of 60, which is not a formula. Q24 and Q25 both concern jamming in one set but ask different things (whether counts show the pattern, and which transfers a test stops). Q24 and Q26 both lead with Yes/No and are the only two such items. Key letters do not follow content.

**C8 (100).** I viewed the four listed pages at 150 dpi, and Section I page 9 as well.
- Section I page 7: Q22 with its four options, three of them wrapping to a second line with correct hanging indent, then Q23 with its figure. No clipping.
- Section I page 8: the Q24–26 set header, the nine-row log with rows 4 and 6 in their new form, the wrapped row 9 with continuation arrows, the seven-row table, Q24 and the "continue on the next page" footer.
- Explanations pages 5 and 6: the Q22 and Q24 explanations and option notes are student-facing, carry no production notes and agree with the records. Q25's explanation on page 6 is unchanged.

The other 61 pages have the same hashes as in my round 3 ledger rows, so their inspection carries. `page-proof.md` records the change with a dated note.

**C9 (100).** Light verification under step 4a; details in section 5. Every command I ran passed. The revised Q22 uses the existing Cloudspur Bindery setting and no new names or addresses. Its content is introductory and defensive: it explains what the attack exposes and gives no procedure or tool.

## 4. Findings

### Earlier findings (P30)

None open or disputed. `fable-r1-01` and `fable-r1-02` were closed as fixed in round 2, and the FRQ parts they concern are unchanged.

### New findings

None. Every verdict is `agree`.

### Check that each old decision is gone

| Batch finding | Old decision in Exam 1 | Now |
|---|---|---|
| `batch-opus-r1-10` (Q22 and Exam 2 Q16) | Infer MAC flooding from a jump in distinct source addresses (1,987 of 2,000 frames) | Gone. The stem has no counts and names the adversary's action. The student traces what the frames do to the switch and what the adversary gains. Exam 2 Q16 keeps the count-based inference. |
| `batch-opus-r1-05` (Q24 set and Exam 2 A(i)) | The source showed one zone at zero links beside a zone that kept its links, and the Q24 explanation used that lounge outage as its contrast | Gone. No zone in the source loses every device; rows 4 and 6 read 9 of 9 and 8 of 8. The explanation and the note on option C no longer mention the lounge. Q24 judges a partial loss only. |

The formal disposition of both findings belongs to the batch stage.

### Check for new collisions with Exams 2–5

I searched the other four exams for flooding, address tables, broadcast and jamming, and read the items below in full.

- **Q22 and Exam 5 Q39 (both 3.1.A.2).** This is the nearest neighbour, and the revision moved Q22 closer to it. Exam 5 Q39 states that flooding fills the address table and asks two things: whether a listener's chance of capture changes, and whether a captured report holds data that never crossed the switch. Q22 asks which mechanism and gain follow from the adversary's frames, against two other attacks and a denial-of-service outcome. A student who has done Q22 would know that capture becomes more likely in Q39 but would still have to separate data in transit from data on disk to choose between its two "increases" options. A student who has done Q39 has been told the table fills but not what kind of frames cause it or how the other attacks differ. The two share one step of one narrow EK and differ in task shape and direction. I judge them different decisions, not a collision. The batch reviewer should look at the pair.
- **Q22 and Exam 2 Q16.** Different now: mechanism from a stated action against inference from counts with a subtraction.
- **Q22 and Exam 4 Q32 (3.3.B).** Exam 4 asks how a port's address limit contains a flood. That is the control, not the attack.
- **Q22 and Exam 2 Q02.** MAC flooding is only a distractor there.
- **Q24 and Exam 2 A(i).** Both still rest on the one clause of 3.5.E.2 and both read per-zone link counts. Exam 2 affirms jamming from a total loss; Q24 rejects it for a partial loss. The shared exemplar (a zone at zero) is no longer in Exam 1. The remaining overlap is the EK itself.
- **Q25 and Q26.** Unchanged in text. I found no item in the other exams that asks which of a device's transfers a jamming test stops, or that counts confirmed attacks under a cutoff in a reviewed table.

No new collision. I left Exam 5 Q08 out of any comparison with Q18, as instructed. I also read Exam 2 Q54 against Q33 because the drafter flagged the pair: both ask which packet passes, but Q33 is a direct lookup in four rules and Exam 2 Q54 turns on an inserted rule with the wrong protocol and overlapping source ranges. They are different decisions; that pair belongs to the Exam 2 review.

### Observations with no deduction

1. **Zones in the Q24–26 source.** The introduction says the controller writes a summary for each zone every five minutes and names three zones. The log shows summaries for two of them, from 08:05 to 08:20, and then a notice at 08:40:12. I noted this before opening the key. The gap from 08:20 to 08:40 shows the log is an extract, the stem of Q24 states the comparison with other zones as a premise, and no answer depends on the dispatch office's counts. It is unchanged by this revision. I record it and do not deduct.
2. **Q22 option C, "broadcasts frames".** The option does not say whose frames. The stem asks what the attack gains, and the clause "which reach the laptop's port too" makes the meaning clear. The explanation says "traffic meant for other computers".

## 5. Coverage

### Read or solved in full

| Material | Coverage |
|---|---|
| `section-i.pdf` | All 20 pages as text. Pages 7, 8 and 9 at 150 dpi |
| `section-ii.pdf` | All 19 pages as text |
| `explanations.pdf` | Pages 5 and 6 at 150 dpi |
| Records | `items/q22.yaml`, `q24.yaml`, `q25.yaml`, `q26.yaml`, `stimuli/exam-1-s02.yaml` in full; the diffs of commits `baa6ccc` and `d0e3393`; fingerprints, keys, difficulty and timing of all 60 records; `blueprints/exam-1.yaml` slot 22; the `page-proof.md` note |
| Clean index | 3.1.A.1, 3.1.A.2, 3.5.E.2, 1.3.B.2, 3.5.B.3, 3.5.B.4; skills 1.A, 3.C, 3.D; `specs/exam-format.md` figures |
| Other exams | Exam 2 Q02, Q16, Q54, FRQ S2 and A(i); Exam 4 Q32; Exam 5 Q39 |
| Reports, after my solves | `reviews/batch/opus-r1.md` findings 05 and 10 and the 3.1.A and 3.5.E table rows; the drafter's round 2 summary; the findings sections of `astra-r10.md` and `opus-r7.md` |

Carried under P34: the earlier full solves of the 56 unchanged questions and the FRQ, and the earlier inspection of the 61 unchanged pages.

### Commands run (step 4a)

All on the host after `uv sync --locked`, except the container render. All exited 0.

- Container: `apcy compile` and `apcy render` for Exam 1, `render check: 0 failure(s)`.
- Each of Exams 1–5: `apcy validate`, `apcy verify` (21, 14, 15, 11 and 21 script-verified), `apcy blueprint conform --complete`, `apcy keys check --complete`, `apcy compile`, `apcy compile --check`, and `python tests/test_exam_readme.py` for that exam.
- All five together: `apcy blueprint conform --complete`, `apcy keys check --complete`.
- `apcy dupes`, `apcy frq check exams/exam-1/frq.yaml`, `apcy blueprint check`, `apcy registry check`, `apcy lint safety`, `apcy lint style` (one length warning, in a fixture).
- The host compile left `build/exam-1/hashes.json` and `build/exam-1/pdf/pages.json` byte-identical to the container output. My 65 page hashes equal the rows Opus recorded for round 7.
- `uv run python -m pytest -q tests/test_exam_1_evidence.py`: 3 passed.
- `uv run python -m pytest -q tests/test_exam_plans.py tests/test_blueprint_freeze.py`: 119 passed.
- `uv run python -m pytest -q tests/test_verify_*.py tests/test_exam_readme.py`: 2,125 passed.
- `apcy council check` and `apcy council status exam-1` after adding the ledger round.

### Not covered

- **`make check`.** Not run, by the step 4a instruction. This commit has no published `verified-content` or `verified-guard` status. The orchestrator's full local gate on the PR stands in for it and must pass before merge. My criterion 9 score depends on that.
- **`apcy guard` and `apcy frq gate`.** Not run. They are part of the gate above; the FRQ is unchanged.
- **README PDF qualification** (`qualify-pdf.sh` in ENV-PDF). Not run. I used the container render script from the common brief instead.
- **The `--write` and `pytest tests/test_exam_readme.py` lines in the Exam 2–5 READMEs.** I ran the pytest file once for all exams and did not run `--write`, which rewrites the READMEs.
- No mutation or permutation sweeps, per step 4a.

## 6. Ledger entry

One round is appended to `reviews/exam-1/ledger.yaml`: stage `fable`, the four covered items with full solves, every score 100, no findings, and all 65 `pages` rows from `build/exam-1/pdf/pages.json`. `reviews/exam-1/hashes-fable-r4.json` is a copy of `build/exam-1/hashes.json`.
