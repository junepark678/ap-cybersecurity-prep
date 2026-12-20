# Practice Exam 4 · Astra round 9

## Header

| Field | Value |
|---|---|
| Exam · stage · round | exam-4 · astra · 9 |
| Reviewer · date | gpt-6.3-astra · 2026-12-20 |
| Source commit | `df8a33b519575d7166cfbbc6f0916c175b1a666b` |
| exam_hash | `e202cfedb185ae1a90be83d6092b34eb0087c0e4f82de4b2a49902baca559e28` |
| Scope | Changed under R16. Fresh solve of `frq` in full. All criteria, including whole-exam C5, C7 and C9. |
| Page changes | Section II p. 19 and scoring guidelines pp. 7–8. No pages removed. |

## Solve table

I compiled and rendered the pinned source and ran council status, next and bundle. I saved 14 responses and provisional marks from the Astra booklet before opening the sealed material, records, plans, reports or ledger. The saved `solve-table.yaml` has SHA-256 `f6e4316d4c42c3f401fb7d32e3a197ded5f3cbdd922bb2c4b3e02acec2e4b8bd`. The 60 unchanged Section I solves carry under P34.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| II | frq | e291c654043f | 14/14 | 14/14 | yes | agree | — |

| Part | Before | After | Response and evidence | Verdict |
|---|---:|---:|---|---|
| A(i) | 1/1 | 1/1 | Suspect an evil twin. S1 row 4 shows 02:b3:5e:72:1d:44 broadcasting Cairnpath-Field. S2 row 1 approves only 02:54:c1:00:0a:01 for that name. | agree |
| A(ii) | 1/1 | 1/1 | S1 rows 3–4 and 6–7 each show two distinct IDs together under that name. One radio keeps its ID through a channel change. | agree |
| A(iii) | 1/1 | 1/1 | Scan at setup, hourly during the stay and before departure. Each time compare names and IDs with S2 and flag any extra radio using the camp name. | agree |
| **A** | **3/3** | **3/3** | | agree |
| B(i) | 1/1 | 1/1 | Offline dictionary incident. S4 row 4 identifies a published word list. Row 5 places computation during the session and excludes a precomputed lookup. | agree |
| B(ii) | 1/1 | 1/1 | S4 rows 1 and 5 place the checks on a copy away from the laptop. Its sign-in service received no attempts to count or log. | agree |
| B(iii) | 1/1 | 1/1 | Choose a and b. Individual random salts address the unsalted records in S4 row 2 by separating equal passwords. Raising the minimum from 6 to 14 excludes all the short matches in row 6. | agree |
| B(iv) | 1/1 | 1/1 | Compare the submitted password's SHA-256 digest with the stored digest. The copy contained no readable passwords. S4 row 6 records three matches and three accounts with no match. | agree |
| **B** | **4/4** | **4/4** | | agree |
| C(i) | 1/1 | 1/1 | S3 rows 1 and 4–9 give group read to kfoss and ealto and other read to phan, lreed and camptech. All five exceed the sole-custodian limit in row 11. | agree |
| C(ii) | 1/1 | 1/1 | `chmod 600 survey.key` | agree |
| **C** | **2/2** | **2/2** | | agree |
| D(i) | 1/1 | 1/1 | S3 rows 10–11 identify the private key paired with the camp public key used by HQ. Another reader could decrypt the available route assignments, defeating confidentiality. | agree |
| D(ii) | 1/1 | 1/1 | Record Sol Arlen (sarlen) alone, survey.key, read and write only, to open assignments and replace the key. Kenji Foss checks bearings against sites and needs neither operation. | agree |
| **D** | **2/2** | **2/2** | | agree |
| E(i) | 1/1 | 1/1 | S5 row 6 passed under rule 130 in S6 row 3. Its destination port is 4443 where S6 row 7 requires 443. | agree |
| E(ii) | 1/1 | 1/1 | Keep 110 and 120. Renumber 190 to 290 retaining all other fields. Replace 130 with 230 retaining its other fields except for port 443. All three exact permissions precede the deny and 4443 closes. | agree |
| E(iii) | 1/1 | 1/1 | Yes. S5 row 10 shows UDP 123 allowed to 10.54.0.1 after the block. Keep row 9 blocked because S6 authorizes time only to that first address and excludes 10.54.0.2. | agree |
| **E** | **3/3** | **3/3** | | agree |

## Scores

| Criterion | Score | Findings lowering score |
|---|---:|---|
| 1 · Item correctness | 100 | — |
| 2 · Framework alignment and calibration | 100 | — |
| 3 · Distractor quality and answer spotting | 100 | — |
| 4 · Novelty and leakage | 100 | — |
| 5 · Whole-exam construction | 100 | — |
| 6 · FRQ and scoring guidelines | 100 | — |
| 7 · Diversity inside the exam | 100 | — |
| 8 · Presentation | 100 | — |
| 9 · Other findings | 100 | — |
| **Overall** | **100** | Minimum of C1–C9 |

## Findings

### astra-r8-01 · C6 · major · open → fixed · 0 deducted (previously 5)

Rules 4.7 and 4.11. I checked Section II pp. 5 and 18, scoring guidelines p. 7 and `exams/exam-4/frq.yaml` lines 890–931, including `e-ii-upload-rule`, `e-ii-order` and the scorer note. The previous exclusion of changes to 110 or 120 is gone. Replacing 110 with 105 on the same fields while correcting 130 now earns. Dropping 110 without replacement loses DNS and fails. The distinction follows S6 rows 5–7.

My saved response also moves the final deny. Its completed table has 110, 120, 230 and 290 in that order. The note directs the reader to score the resulting traffic and preserve unmentioned rules. Here the deny is explicitly renumbered, so 230 precedes it. In the printed no-credit example, 190 remains in place and prevents 200 from taking effect. Both outcomes follow the same first-match test. The revised replay in `tests/test_exam_4_evidence.py` includes the equivalent DNS replacement and checks the loss of service when it moves behind the deny.

### astra-r8-02 · C6 · major · open → fixed · 0 deducted (previously 6)

Rule 4.7. I checked Section II pp. 1, 5 and 19, scoring guidelines p. 8 and `exams/exam-4/frq.yaml` lines 945–981, especially `e-iii-intended-block` and `e-iii-unsupported`. The printed prompt now requests an event or a rule supporting the prediction, then a separate explanation of the policy decision. S5 row 3 or 10 or S6 rule 120 supplies the first support. S6 row 6 and the exclusive service list justify keeping the second destination blocked. The earlier example with only policy support now visibly omits a requested step. Either evidence route earns, even following an incorrect E(ii) answer.

No new findings. No Astra findings remain open or disputed.

## Coverage

### Changed item and interactions

I used only clean-room inputs. The index, skills, boundaries, format and calibration files match the certified Git revision `13f1685`. I read the full Section II booklet, its source record, evidence references, criteria, models, examples and notes. I checked all 14 decisions against both the exam plan and FRQ matrix, including the source mappings, prompts, verbs, LO and skill unions and fingerprints.

- **C1 and C6.** The authorized mast persists through a channel change. The second ID appears only in scans 2 and 3. The measurements predate the Sep 15 upload. The later incident concerns an account backup, consistent with the six local accounts, three matches and the authentication history. S3 shows 644. Owner read plus write gives 6 and both other classes must be zero. Either symbolic example produces 600 from the listing. Mode 640 retains group access. Possession of the laptop changes no custody duty.
- **Firewall check.** By hand the ten S5 rows first match 110, 190, 120, 190, 190, 130, 190, 110, 190, 120. Correcting 130 changes only rows 2, 4, 5 and 6. The fallback passing the firewall establishes no delivery. My alternative gives 110, 230, 120, 230, 230, 290, 290, 110, 290, 120. Keeping the old upload permission or allowing all ports would both admit excess traffic. Row 10 comes 48 seconds after row 9 and establishes an available route for time requests. It cannot guarantee an answer from the server.
- **Scoring.** The three computed results are C(ii), E(i) and E(iii). The packet checks establish the two printed verdicts. E(ii) requires evaluating a complete proposed table, beyond a single packet check. The other ten judgment tasks require evidence selection, interpretation or a justified action. I scored every example against its rule, including one scan versus two in A, independent classification and log reasoning in B, and duty-based justification in D. All models earn, all examples fall on their stated side and later criteria remain available after earlier errors.
- **C2.** A uses 3.5.E.1 for evidence interpretation and scheduled detection (3.D, 3.B). B uses 4.2.B.6, 4.4.D.5, 4.2.A.5–6 and 4.2.D.2 for interpretation, complementary safeguards and their effects (3.D, 2.B, 2.A). C uses 5.2.D.2–7 for evaluating access and applying a change (2.C, 2.D). D uses 5.4.A.4 and 5.2.C.1 and 7 for explaining confidentiality and documenting least privilege (2.A, 2.D). E uses 4.3.D.1–4 for assessing effects and describing a rule change (2.C, 2.D). S6 supplies the service values and the final deny. The logs, host table and file listing fit the clean formats. No unsupported default, vendor syntax or protocol detail is required.
- **C3 and C4.** No options changed. All 60 item hashes match the round 8 snapshot and each has an Astra full solve at that hash. The unique longest option is keyed on Q18, 20, 25, 29 and 54. I read the avoid list and both duplicate and leakage reports. The device and incident combination is distinct. All MCQs are marked original. Q15 asks for a source of decisions, Q19 compares state tracking and Q38 changes a source range. None supplies an S5 event, the permitted service set or the time policy. The revised E(iii) names no supporting row or deciding rule. Q7 still requires tracing an export, and Q44–46 give no camp ID or observation times. I found no answer disclosed across sections or between prompts.
- **Affected batch cell.** For 4.3.D I compared Exam 1 Q50 and D, Exam 2 B, Exam 3 Q39 and E and Exam 5 Q50 and C. Those decisions involve revocation, precedence, source limits, host selection, direction, legacy traffic or adding a missing permission. Here the student identifies and corrects a service port and evaluates continuity despite a separate intended block. The matrix still separates all five device, incident, firewall and permission tasks.

### Whole exam and pages

I read Section I pp. 1–22, Section II pp. 1–19, all 60 explanation texts, the four figure descriptions, directions, answer sheet, key, worksheet, manifest and both READMEs. I checked the package, key CSV, plans and current hashes.

- **C5.** The directions and worksheet give 60 questions in 80 minutes, a 10-minute break and one 14-point FRQ in 50 minutes at 70/30 weights. The middle example gives 62.45%. The planned, record, printed and compiled keys match, with 15 of each letter. The two triples occur at 5–7 and 51–53. Distances to Exam 1, 2, 3 and 5 are 44, 44, 44 and 51.
- Unit counts are 7/10/13/14/16 over 24 topics, skills 19/23/18 and difficulty 14/31/15 easy to hard. The first eight have no hard questions. Quarter hard counts are 4/4/4/3 and times 997/999/1,042/1,010 seconds. That leaves 752 seconds for review. The 6,448 words count each shared stimulus once. The mix is 12 logs, 10 configurations or tables, 9 messages or documents, 5 command displays, 4 figures and 20 stem-only items, with four AI reviews. Section II totals 1,295 source and 555 prompt words. At 150 words per minute a first read takes about 12 minutes, leaving about 2.7 minutes per short answer including lookups. The 3/4/2/2/3 split and construction targets are R3 and R6 assumptions. Pacing is an estimate without a student trial.
- **C7.** Grouping by LO, task shape, evidence, direction, setting and misconception gave 59 MCQ LOs, 14 shapes, 11 evidence kinds, 49 scenarios and 180 distinct misconception tags. Directions total 20 forward, 18 inverse, 11 consequence and 11 remedy. The repeated LO 4.4.D separates a timed cluster in Q14 from chronology in Q53 and log visibility in B(ii). Q10–12 move from detector choice to budget allocation to data sensitivity. I read the sets at 16–18, 25–27, 33–36, 44–46 and 53–55 separately and together. The revision history, advisory, overnight controls, travel brief and incident notice each support independent decisions. I found no recurring answer position tied to a decision or interchangeable sequence of tasks.
- **C8.** I inspected all three changed A4 pages as 150 dpi PNGs. Section II p. 19 keeps the evidence request and policy question together above the ruled response space. Guidelines p. 7 fits the extra paired examples, evidence and scorer note. Page 8 keeps both support options and the independence note with E(iii). Labels, point values, line wraps, rules and footers are clear with no clipping or overlap.
- I compared all 69 page rows with round 8. Unchanged visual coverage carries for Section I pp. 1–22, Section II pp. 1–18, answer sheet p. 1, answer key pp. 1–2, explanations pp. 1–16, guidelines pp. 1–6 and score worksheet p. 1. That accounts for 66 unchanged pages and the three inspected pages across all seven documents.

### C9 and verification

The fictional identifiers, defensive tasks, student language, directions and separation of questions from answers passed review. Scoring, alignment, explanations and keys are confined to the answers object. I checked the changed README hashes and read the test changes.

| Check | Result |
|---|---|
| Setup and inventory | `make setup` passed. Root recount matched 5 guides, 85 topic items, 24 + 100 worksheets, 300 MCQs, 5 FRQs, 5 manifests and 5 catalogue entries. Pilot compile and render plus both read-only checks passed. |
| Exam README | Exam 4 validate, verify, complete blueprint and key checks, compile, compile check and README recount passed. All seven README tests passed. The three hashes matched, so the conditional source refresh was unnecessary. |
| Content | Exam 4 verification counted 11 script-verified and 49 conceptual. Validation, blueprint check, complete conformance including mean load and complete keys passed across all five forms. FRQ check and gate passed, including 3 computed and 11 judgment-only on Exam 4. |
| Guard and lint | Guard passed with generated PDFs outside the checkout. Registry, safety and style passed. Only fixture fx-verify Q2, Q8 and Q9 warned on option length. |
| Duplication | `apcy dupes` covered 385 items and 70 parts. Both reports showed zero failing, waived or reported pairs and zero leak candidates. |
| PDF | All 42 render checks passed. The separate offline Exam 4 qualification and read-only check passed. All 78 checksums verified and the page inventories matched byte for byte. |

Under the light-verification instruction, confirmation of verified-content/guard publication on `df8a33b519575d7166cfbbc6f0916c175b1a666b` was pending. I used the issue 319 drafter's post-round-8 result for the full suite. It reports `make -k check` exit 0, 5,006 tests passed and 29 skipped, with guard, study, content lint and council checks passing. I did not query the GitHub API, repeat the full suite, run mutation sweeps, run the separate optional fixture release rehearsal or perform an external comparison. All R16 items and pages are covered.

## Ledger entry

The snapshot is `hashes-astra-r9.json`. This round records the new FRQ solve, both closures and the full current page inventory. With the complete render restored after the guard check, `apcy council check` passed all six ledgers. `apcy council status exam-4` showed Astra satisfied with no missing items or unresolved findings. The exam remains uncleared. `apcy council next exam-4` selected Opus, with Fable still to follow.

```yaml
stage: astra
reviewer_model: gpt-6.3-astra
date: '2026-12-20'
exam_hash: e202cfedb185ae1a90be83d6092b34eb0087c0e4f82de4b2a49902baca559e28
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
- id: frq
  hash: e291c654043f578ad28cae33e1e8f30ed6518f0e692d532f143e985e55e57fba
  full_solve: true
findings:
- id: astra-r8-01
  status: fixed
  item: frq
  criterion: "6"
  summary: E(ii) now credits equivalent rule changes that preserve all three authorized services before the final deny.
- id: astra-r8-02
  status: fixed
  item: frq
  criterion: "6"
  summary: E(iii) now asks for an S5 event or S6 rule supporting the prediction.
report: reviews/exam-4/astra-r9.md
pages:
- {document: section-i.pdf, page: 1, sha256: cd3345a394f2188c9bec28dba4e5e530365b609b01681c9dddf034cb3255ded6}
- {document: section-i.pdf, page: 2, sha256: 74c2606399f62af7001436519fa163b2b9b89a697436a82ca2d91f05a7190cd4}
- {document: section-i.pdf, page: 3, sha256: 1296a73f6e00fb6c530d55a592b1d89931794302e5cb0c732fd091da472494c2}
- {document: section-i.pdf, page: 4, sha256: 515d8713ca380ff2621f7247f8ed2185ec76d2bf60191aa5ef75d619b4aa3979}
- {document: section-i.pdf, page: 5, sha256: a75dabc20e62692ed699bdeab1b6703d80ef8121500226e8f85d344fbcc04a41}
- {document: section-i.pdf, page: 6, sha256: ea1f768709f80dbc9bbae62556cfd6c3b198c5b0213625b1e01a795d60d96640}
- {document: section-i.pdf, page: 7, sha256: 392d6da841c58c81c57d62c0bbeafc1d0503d9355ffca9e18be44b15b41597b3}
- {document: section-i.pdf, page: 8, sha256: f3c8e5ca9a9962a5aa83725f03e7d7027b792545c8dd6b348590ab8977727d50}
- {document: section-i.pdf, page: 9, sha256: c6cb9cc3b59bee3c1ef126b37d9c9d6dd1b25df5f9b3a32e368b81a7cbb5105b}
- {document: section-i.pdf, page: 10, sha256: d736233614b426471f02636263190e20d34d35a4b13b40f736d6f198d40627f9}
- {document: section-i.pdf, page: 11, sha256: 0196f59bd679ff979befdbc17b14948c017800d4cd149e21c567ee96358ab5ee}
- {document: section-i.pdf, page: 12, sha256: 2960c0de70b2e0db729f1805f29e118b01f148dc89ff690022272f942f9e174e}
- {document: section-i.pdf, page: 13, sha256: 77a64860c68e4afb9f55db6dd9f0b0e6819a02ed54886b072392a18f920ad5d0}
- {document: section-i.pdf, page: 14, sha256: 816a31a33c5e73f165005a3e59552f748c8cc0e7da070a7c21008955aa304beb}
- {document: section-i.pdf, page: 15, sha256: 48def4217ed0cd9aae19467268edaff798520b0b658670d319e2c59d1adb22f7}
- {document: section-i.pdf, page: 16, sha256: 98cf5263a62bf1eae88ed6902f1747b5802b83656a8be9f73a3673737da414a3}
- {document: section-i.pdf, page: 17, sha256: 9316a2bf0453f97ffe7dceed050d685d0d93766ad7b770681e743b3518900c3c}
- {document: section-i.pdf, page: 18, sha256: 78594b165a819faad9cfb37fecac89ba7ffb00116384d52c9fdfc4603aa17f4a}
- {document: section-i.pdf, page: 19, sha256: bd8b2d6cdc058e8e780210d15f1cfeb3155ac5ada815998870725ce56b399ded}
- {document: section-i.pdf, page: 20, sha256: e968df827c6e098d7c92b549babc05bcbf70970011aed94d8337a3ab0246f1e9}
- {document: section-i.pdf, page: 21, sha256: e56c85a58e563c88ab4c01fc1e33f0e90a1b02f0b1c9f91178ddd9c7d8d0952f}
- {document: section-i.pdf, page: 22, sha256: d564851b186850d71a1d824bf6adaf1ad33b6373ec1946209aeea1b956429fdb}
- {document: section-ii.pdf, page: 1, sha256: 45f771af7a79ff46636b14c726533ae20e36b4eac83083097373ec84b5747cd3}
- {document: section-ii.pdf, page: 2, sha256: 1b6cc3decaea88553921b969b39998a02f9063b761d970625c45440102eae9da}
- {document: section-ii.pdf, page: 3, sha256: 4ccce7f43e6777478ea2889be4f127b20a65444a4044885702b9c547648c800c}
- {document: section-ii.pdf, page: 4, sha256: ec7fd472a412ad9e7c2460f2290071012d3f4cf1e2fc6bb539ffc1e34217c7f3}
- {document: section-ii.pdf, page: 5, sha256: d58a608e7313062f93a38514a61c1e937dcaca0de70d0204bf30e4456696f264}
- {document: section-ii.pdf, page: 6, sha256: 7cdf9d75f67e1d6799bda57d082d7f622557c8ada53122abb71fdc8ccca9d893}
- {document: section-ii.pdf, page: 7, sha256: 746725078669caebb29773bf7a103e870c18f83da5efd90c7f7d8458369dd581}
- {document: section-ii.pdf, page: 8, sha256: 2b01b352588d5a6c8dd03538ea1f848849739c0f415db3e5074bd2fc810b0d98}
- {document: section-ii.pdf, page: 9, sha256: 0fcf579077ed45aadc0c7a591da5dfd370d713fb0611d2facfce995077ad422c}
- {document: section-ii.pdf, page: 10, sha256: e740e2d64f7a15da3d39ae8bd2209dc7d378168fed595bf9ba873f688f995b20}
- {document: section-ii.pdf, page: 11, sha256: c6592ba6d3dfd015bdac4720816bc292d9f6c40044b998495b91badff5e274fc}
- {document: section-ii.pdf, page: 12, sha256: c0a2965825361af28598e984c6b95dcb20f86c4f0a90d60ae1555c94d70a1651}
- {document: section-ii.pdf, page: 13, sha256: 3db937fec458ce3e4977915659612e437cc1a40ebf39d7ca874089cd07751294}
- {document: section-ii.pdf, page: 14, sha256: 43bf10dea92753bda3771df00c12d7869bb83b17ca139c92f30a3908b33e4b87}
- {document: section-ii.pdf, page: 15, sha256: 69cb7d541af91e2190e5a4e8b55fcc639cd02ada957b1c19ace11b915d63e55c}
- {document: section-ii.pdf, page: 16, sha256: bd4b919b151f9199d19cb5834c8fdae69024dd8297265ffc6c53310f4a5853fe}
- {document: section-ii.pdf, page: 17, sha256: 4e6b3b1ea9895c0944caf692925efbcd56343f2eb61c00b94cdec92c533d1b9b}
- {document: section-ii.pdf, page: 18, sha256: 198e860e4a1174f4dfcf520383d17deaa1a36e22874ab3f8abde71bad81d8d6f}
- {document: section-ii.pdf, page: 19, sha256: f2dc99a739d90a6b63d7a1f7290c7433afcb2eb831235ccd191162d70e23acb0}
- {document: answer-sheet.pdf, page: 1, sha256: 833a29b24490402228898fe736074e07088a18207ba4db8eb2c90090ce697477}
- {document: answer-key.pdf, page: 1, sha256: ec3e1128f7f97fdeccb39c6b1096d449b429fb760b606582153290ede012656a}
- {document: answer-key.pdf, page: 2, sha256: 9f45e80adc45c4d39626fb495f3fe21d74073a2d99a06564f275db10c46ffb05}
- {document: explanations.pdf, page: 1, sha256: d00e6450394eac4eaa29f6c825e53e8a6a4e07191c9c78590066fe999f30fc2c}
- {document: explanations.pdf, page: 2, sha256: 4e95a21b8e8418a314a79f467e00a34343ca12fdaa90151946a8671478b9bf26}
- {document: explanations.pdf, page: 3, sha256: af3f659304f0d3e0e9bb3907d85416f7325afdea145808952f624801a9beb907}
- {document: explanations.pdf, page: 4, sha256: fdb2ce741d16162f0dbb3bdf64aca43f54f1627c7cad6b1e2f98e63ea816a8d2}
- {document: explanations.pdf, page: 5, sha256: eac4ca54f7a97c97ed200a3699169503b0ddaa2b4bdb3c6a6f3a4d911afb2142}
- {document: explanations.pdf, page: 6, sha256: 976fb1e0853f961f67b8bd9f3fe24a376b78e259324d327ba2cc826bfa4a04da}
- {document: explanations.pdf, page: 7, sha256: 3ae708f293f2dea169f216386cde3cfff535b58ac153f7e3c5f7c3a3f363d775}
- {document: explanations.pdf, page: 8, sha256: fd047836ec90fa5912b8f6188a382d15d44fa717e9bbb7dc71691b86bbe625e6}
- {document: explanations.pdf, page: 9, sha256: 1aeb0c1af487ecac71ccc7e3a5dad90e3a03c47ab30aaa52fc85d1c5f585b667}
- {document: explanations.pdf, page: 10, sha256: 3d7cef391170f2a7c499989d018a63e649a4fa808e00b4e64b8737a530b9bf1a}
- {document: explanations.pdf, page: 11, sha256: f8111722efce468d306cab9cf8c4abba0f83e726bf7f86b88e36a484618b4b7e}
- {document: explanations.pdf, page: 12, sha256: cb1cce52ed03dee63d72b87fda1509e351972c50697b3d9f5a29757341683d17}
- {document: explanations.pdf, page: 13, sha256: 3648efa8fd7394dc79dbc6c760dc353131423176fdd746763a1a53bfdd81f696}
- {document: explanations.pdf, page: 14, sha256: 56c7e32ac67de17621d20ce00046c5ba8ccf4eb764b7dd395b3b23045e9136fc}
- {document: explanations.pdf, page: 15, sha256: 9c3cdf6a56f5fcf4d7747ea2470cc90bc0faa9912c9192f84dcac3d23f2bc71a}
- {document: explanations.pdf, page: 16, sha256: 395a92594c003997c3fc9074f238c842fbade1821319c7e6c7aae5f8b7a2b6c1}
- {document: scoring-guidelines.pdf, page: 1, sha256: 6849f80612be441e730e75edd806d9b0dca31d6597d21832567d4b1ae4f67ecd}
- {document: scoring-guidelines.pdf, page: 2, sha256: 51af39b52e7077c5e8ee48bb2ea209d0bd2b46044599b7e20a4f049d49be99f0}
- {document: scoring-guidelines.pdf, page: 3, sha256: a197603d7def9463d77652415922a2c5bb46ae1268699e4e900c2c2963d2d8c3}
- {document: scoring-guidelines.pdf, page: 4, sha256: 6c83597deb151a4da5ddf875b4d96032a2f2f9c5a76b474ff93aff346e7d740f}
- {document: scoring-guidelines.pdf, page: 5, sha256: 32530deca359e32ad08bb621960fc72683ef93bdd77eab927177ae5a25164a1e}
- {document: scoring-guidelines.pdf, page: 6, sha256: 5fbeff4ea880221283671c61adb0a11f72c08b3bf0fe6f212d7f93a256495e97}
- {document: scoring-guidelines.pdf, page: 7, sha256: 99a0dbecc4b9def16551214ad270890ab0fb2f43a4d7a74ccc3583ae92d57f6c}
- {document: scoring-guidelines.pdf, page: 8, sha256: d7e86698364ff4ab77e54ffaf514fc583dea71569cc2001f2e3d9a38296fbe17}
- {document: score-worksheet.pdf, page: 1, sha256: fd5be93e100aec7afd8a8c4408f5c0db3057b66a8ade03d9ea419e4ae32e50d5}
```
