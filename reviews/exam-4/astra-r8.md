# Practice Exam 4 · Astra round 8

## Header

| Field | Value |
|---|---|
| Exam · stage · round | exam-4 · astra · 8 |
| Reviewer · date | gpt-6.3-astra · 2026-12-20 (Asia/Seoul) |
| Source commit | `5c00b613e8b49466b376cab8c4d8065f86bc47c6` |
| exam_hash | `a01df296f0cf4f962b95e576d03f3e7476760a1b049b508723997bd2d4fd1d07` |
| Scope | Changed under R16. Full fresh solve of `frq`, whole exam for C5, C7 and C9. All nine criteria and Overall. |
| Changed pages | Section II pp. 5, 17–19 and scoring guidelines pp. 6–8, including new p. 8. None removed. |

## Solve table

I compiled and rendered the pinned commit, ran council status, next and bundle, and answered all 14 prompts from the Astra booklet. I saved the answers and provisional marks in `solve-table.yaml` before opening records, answers, reports or ledgers. The saved file's SHA-256 is `d01ea2bf2d5f93f2a4852f540f832594f3e060d736a613a517d435b729bd7e35`.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| II | frq | 3f130cee085c | 14/14 | 14/14 | yes | flawed | astra-r8-01, astra-r8-02 |

| Part | Before | After | My response and decisive evidence | Verdict |
|---|---:|---:|---|---|
| A(i) | 1/1 | 1/1 | Suspect an evil twin. In S1.4 the camp name appears on 02:b3:5e:72:1d:44. S2.1 authorizes only 02:54:c1:00:0a:01 for it. | agree |
| A(ii) | 1/1 | 1/1 | S1.3–4 and 6–7 each show two simultaneous IDs for that name. Channel changes preserve one ID. | agree |
| A(iii) | 1/1 | 1/1 | Compare observed name and ID pairs with the register at setup, hourly on site and before departure. Flag unlisted radios using the camp name. | agree |
| **A** | **3/3** | **3/3** | | agree |
| B(i) | 1/1 | 1/1 | Offline dictionary incident. S4.4 identifies the published list and S4.5 places computation during the event, excluding prior lookup. | agree |
| B(ii) | 1/1 | 1/1 | External comparisons involving the copy in S4.1 and 5 generated no laptop sign-in events to log or count. | agree |
| B(iii) | 1/1 | 1/1 | Proposals a and b. Individual random salts separate equal passwords across the unsalted records. The new minimum excludes the short matches in S4.6. | agree |
| B(iv) | 1/1 | 1/1 | Compare the submitted password's digest with the stored digest. No readable copy is stored. S4.6 reports three matches and three unresolved accounts. | agree |
| **B** | **4/4** | **4/4** | | agree |
| C(i) | 1/1 | 1/1 | Group read covers kfoss and ealto. Other read covers phan, lreed and camptech. All five exceed S3.11. | agree |
| C(ii) | 1/1 | 1/1 | `chmod 600 survey.key` gives the owner 4 + 2, group 0 and others 0 on that file alone. | agree |
| **C** | **2/2** | **2/2** | | agree |
| D(i) | 1/1 | 1/1 | S3.10 identifies the matching private key. Additional readers could decrypt the assignments and compromise route confidentiality. | agree |
| D(ii) | 1/1 | 1/1 | Record sarlen alone, survey.key, read and write, to open assignments and replace the key. Kenji checks bearings against sites and has no key duties. | agree |
| **D** | **2/2** | **2/2** | | agree |
| E(i) | 1/1 | 1/1 | S5.6 matches rule 130 in S6.3. The port is 4443 where S6.7 requires 443. | agree |
| E(ii) | 1/1 | 1/1 | Change only rule 130's port to 443 and retain every other field. Rules 110, 120 and 190 preserve the two UDP permissions and the final deny. | flawed · astra-r8-01 |
| E(iii) | 1/1 | 1/1 | Yes. Rule 120 permits the configured 10.54.0.1 path in S5.3 and 10. Keep 10.54.0.2 blocked because S6.6 authorizes only the first server. | flawed · astra-r8-02 |
| **E** | **3/3** | **3/3** | My answers meet both extra conditions. Other responses can satisfy the prompt and lose credit. | flawed · astra-r8-01, astra-r8-02 |

## Scores

| Criterion | Score | Findings lowering score |
|---|---:|---|
| 1 · Item correctness | 100 | — |
| 2 · Framework alignment and calibration | 100 | — |
| 3 · Distractor quality and answer spotting | 100 | — |
| 4 · Novelty and leakage | 100 | — |
| 5 · Whole-exam construction | 100 | — |
| 6 · FRQ and scoring guidelines | 89 | astra-r8-01, astra-r8-02 |
| 7 · Diversity inside the exam | 100 | — |
| 8 · Presentation | 100 | — |
| 9 · Other findings | 100 | — |
| **Overall** | **89** | Minimum of C1–C9 |

## Findings

No earlier Astra findings were open or disputed. The earlier evidence correction in astra-r1-09 remains fixed. E(i) includes S6 row 7.

### astra-r8-01 · C6 · major · −5 · open

**E(ii) denies credit for an equivalent table.** Rules 4.7 and 4.11. I checked Section II pp. 5 and 18, scoring guidelines p. 7 and `exams/exam-4/frq.yaml` lines 890 and 914–929, especially `e-ii-upload-rule` and `e-ii-order`.

The prompt requires exactly the three authorized services and details for each changed rule. The zero-credit rule rejects any removal or alteration of rule 110 or 120. A complete answer could say “Replace rule 110 with rule 105 keeping every other field of 110. Change only the port of rule 130 to 443. Leave 120 and 190 unchanged.” Rule 105 then permits exactly S6.5, 120 permits S6.6, 130 permits S6.7, and 190 denies everything else. The three allows are disjoint. This answer loses the point solely for replacing 110, a restriction absent from the prompt.

Either state which rules students must leave unchanged or score the resulting permissions and ordering, including equivalent renumberings. Keep the guidance in E(iii) consistent if allowing alternatives.

### astra-r8-02 · C6 · major · −6 · open

**E(iii) requires separate support for a prediction without asking for it.** Rule 4.7. I checked Section II pp. 1, 5 and 19, scoring guidelines p. 8 and `exams/exam-4/frq.yaml` lines 943 and 965–979, including `e-iii-unsupported`.

The directions say to use the evidence requested in each prompt. Under the Explain heading the first instruction asks for a prediction, then the second asks for an explanation of whether to change the rules. Consider “Yes, the clock can stay synchronized. Keep row 9 blocked because S6 row 6 authorizes only 10.54.0.1 for time and row 9 targets 10.54.0.2.” This predicts correctly and explains the policy decision with evidence. It still earns zero because it supplies neither an allowed request nor rule 120 to support the prediction. A policy row alone cannot establish that the firewall actually permits that service.

Ask for the prediction to be supported by an event in S5 or a rule in S6, then ask for the policy explanation. Both conclusions are already requested. The deduction concerns the additional required evidence.

## Coverage

### Solves, alignment and scoring

I used only the permitted clean material. The framework, skills, scope, format and calibration files match certified revision `13f1685`. All 60 item hashes match Astra round 7. Their existing full solves carry under P34. I read Section I pp. 1–22, Section II pp. 1–19, the 60 explanation records, all four figure descriptions, the FRQ record including every model, example, note and evidence reference, the manifest, plan, matrix and generated key and package. I checked the printed directions, sheet, key and worksheet against those records.

- **C1 and C6.** The mast ID persists across the channel change. Only the two middle snapshots contain the second camp ID. The Sep 14 survey precedes the Sep 15 upload. The Sep 16–19 findings distinguish the account backup from the survey files. All six accounts reconcile with S3. The S3 mode is 644, so either removing group and other read or explicitly setting 600 reaches the required state. A 640 result still leaves group read. All model responses earn their points, and the printed examples fall on the indicated sides. The two findings concern other possible responses. Each criterion can be scored after an earlier error.
- **S5 replay.** In row order the first matches are 110, 190, 120, 190, 190, 130, 190, 110, 190, 120. Authorization and actual permission diverge in both directions. The three attempts on 443 fail and only the fallback passes without authorization. Passing the firewall does not establish delivery. The in-place fix or replacement 140 reverses just rows 2, 4, 5 and 6. Keeping 130 alongside the new permission leaves excess access, ALL ports broadens it, and 200 follows the deny. Row 10 is 48 seconds after row 9. The approved path remains available, with no guarantee of a server response. The three hooks check C(ii), E(i) and E(iii). E(ii) asks for a table edit, beyond a single packet verdict. The other ten judgment criteria require evidence, interpretation or policy reasoning.
- **C2.** A uses 3.5.E.1 for interpreting broadcasts and choosing a monitoring schedule. B uses 4.2.B.6, 4.4.D.5, 4.2.A.5–6 and 4.2.D.2 for incident interpretation and complementary controls. C applies 5.2.D.2–7. D uses 5.4.A.4 and 5.2.C.1 and 7 for confidentiality and documenting least privilege. E uses 4.3.D.1–4. Assessing the actual and required effects fits 2.C, and recording the change fits 2.D. Both plans match all 14 verbs, skills, LOs, fingerprints and source mappings. The explicit final deny avoids any unspecified default. No outside port knowledge or protocol internals are needed.
- **C3 and C4.** No options changed. The key is uniquely longest in Q18, 20, 25, 29 and 54. I checked the clean avoid list, both generated reports and possible clues in both directions. All 60 records are original. The field laptop and its two incidents differ from the excluded combination. Q15 asks which record holds boundary decisions, Q19 compares state tracking and Q38 changes a source range. None supplies the S5 row, the upload correction or the clock judgment. Q7 needs a particular folder and file, and Q44–46 give no ID or scan pattern. E(i) identifies an excess permission, E(ii) needs the whole permitted set and E(iii) uses the original table. No prompt supplies another answer.
- **Changed batch cells.** I checked 4.3.D against Exam 1 Q50 and D, Exam 2 B, Exam 3 Q39 and E, and Exam 5 Q50 and C. Removing a service, resolving precedence, narrowing a source, choosing a host, correcting direction, separating legacy traffic and adding a missing permission involve different decisions. The current E(iii) fingerprint `unlisted-time-server-rejection` captures continued service through one approved destination despite a second blocked request. The device, incidents, incorrect service port, permission task and source mapping remain distinct in the matrix. No batch score is assigned here.

### Whole exam and presentation

- **C5.** The manifest and booklets give 60 questions in 80 minutes, a 10-minute break and one FRQ in 50 minutes. The worksheet weights are 70/30 and its middle example gives 62.45%. The plan, CSV, package and printed grid match for all 60 positions. Each letter occurs 15 times. Triples occur at Q5–7 and 51–53. Distances to forms 1, 2, 3 and 5 are 44, 44, 44 and 51.
- Units total 7/10/13/14/16 over 24 topics, skills 19/23/18 and easy/medium/hard 14/31/15. No hard item occurs in the first eight. The quarters have 4/4/4/3 hard items and take an estimated 997/999/1,042/1,010 seconds, leaving 752 seconds. The 6,448 words include each shared source once. There are 12 log, 10 configuration or table, 9 message or document, 5 command and 4 figure items, with 20 stem-only and four AI reviews. The FRQ has six sources totaling 1,295 words and 541 prompt words. About 10–13 minutes of initial reading leaves over two minutes per short response including evidence lookups. The 3/4/2/2/3 split and construction targets are R3 and R6 assumptions. These are estimates without a timed student trial.
- **C7.** I grouped the items by LO, shape, evidence, direction, scenario and misconception. There are 59 MCQ LOs, 14 shapes, 11 evidence kinds and 49 scenarios. Directions divide into 20 forward, 18 inverse, 11 consequence and 11 remedy. Q14 uses common origin, timing and credential type while Q53 separates an unfamiliar sign-in from a later event on the same LO. Q10–12 move from detector fit to coverage under a budget to file sensitivity. The five sets at 16–18, 25–27, 33–36, 44–46 and 53–55 support separate decisions from the notice history, advisory, overnight controls, travel brief and incident notice. Reading the sets individually and together showed no dependence on a neighboring answer or systematic key by task.
- **C8.** I opened the seven changed A4 pages at 150 dpi. Section II p. 5 keeps all ten wrapped events, both S6 tables, row and rule numbers and the policy together. Pages 17–19 each show the right subpart, verb, point and full response area. Guidelines p. 6 holds D(ii) and E(i), p. 7 holds E(ii), and new p. 8 holds E(iii). Labels, evidence, notes and examples stay with their criteria, clear of the footers. No clipping or overlap.
- The other 62 pages match Astra round 7 by image hash. Carried coverage comprises Section I 1–22, Section II 1–4 and 6–16, answer sheet 1, answer key 1–2, explanations 1–16, guidelines 1–5 and worksheet 1. Total coverage is 69 pages across seven documents. The seven-page entry in `exams/exam-4/page-proof.md` documents the original assembly reproduced at `99ed1e2`. The exam README explicitly directs later page checks to council reports. The original count remains accurate for that build. This report records the increase from seven to eight.

### C9 and verification

I checked the fictional identifiers, defensive scope, clean-room originality, directions, student language and package separation. Keys, scoring, explanations and alignment are in the separate answers object. No answer fields or production notes appear in the question sections.

| Check | Result |
|---|---|
| Setup and README | `make setup`, root inventory check, pilot compile and render with both read-only checks passed. Exam 4 compile, compile check, README recount and all seven README tests passed. Counts and three hashes match. No source refresh needed. |
| Content | Validation passed for Exam 4 and jointly for all five. Exam 4 verification reported 11 script-verified and 49 conceptual. Blueprint check and complete conformance and keys passed individually and across five forms, including the mean load check. |
| FRQ and duplication | FRQ check and gate passed, with 3 script-verified and 11 judgment-only on Exam 4. Dupes covered 385 items and 70 parts. I read both reports. Zero failing, waived or reported pairs and zero leak candidates. |
| PDF | All 42 render checks passed. A separate exam qualification in the offline TeX container passed generation and read-only checks. All 78 checksums verified and the page inventory matched byte for byte. |
| Guard and lints | Guard passed with generated PDFs and rasters moved outside the tree. Registry, safety and style passed. The only warnings were length ratios in fixture fx-verify Q2, Q8 and Q9. |

Under the light-verification instruction I left the full suite to the orchestrator. Publication of verified-content/guard on `5c00b613e8b49466b376cab8c4d8065f86bc47c6` was pending confirmation at review time. I did not query the GitHub API. The issue 319 hand-in reports a clean pre-render `make -k check`, then 5,005 passed and 29 skipped with only the generated-PDF guard failure, followed by a successful full gate rerun with the PDFs removed. I did not run mutation sweeps, the separate fixture release rehearsal or any comparison audit. All scoped items and pages are covered.

## Ledger entry

Astra remains blocked on the two open C6 findings. The snapshot is `hashes-astra-r8.json`. This round records the FRQ solve and all 69 current page rows.

```yaml
stage: astra
reviewer_model: gpt-6.3-astra
date: '2026-12-20'
exam_hash: a01df296f0cf4f962b95e576d03f3e7476760a1b049b508723997bd2d4fd1d07
scores:
  "1": 100
  "2": 100
  "3": 100
  "4": 100
  "5": 100
  "6": 89
  "7": 100
  "8": 100
  "9": 100
  overall: 89
covered_items:
- id: frq
  hash: 3f130cee085c3ae54b5d8668e1bf266fb467d894682efd808315dee99fa2793b
  full_solve: true
findings:
- id: astra-r8-01
  status: open
  item: frq
  criterion: "6"
  summary: E(ii) rejects equivalent rule changes that preserve exactly the authorized services.
- id: astra-r8-02
  status: open
  item: frq
  criterion: "6"
  summary: E(iii) requires separate evidence for the prediction without requesting it.
report: reviews/exam-4/astra-r8.md
pages:
- document: section-i.pdf
  page: 1
  sha256: cd3345a394f2188c9bec28dba4e5e530365b609b01681c9dddf034cb3255ded6
- document: section-i.pdf
  page: 2
  sha256: 74c2606399f62af7001436519fa163b2b9b89a697436a82ca2d91f05a7190cd4
- document: section-i.pdf
  page: 3
  sha256: 1296a73f6e00fb6c530d55a592b1d89931794302e5cb0c732fd091da472494c2
- document: section-i.pdf
  page: 4
  sha256: 515d8713ca380ff2621f7247f8ed2185ec76d2bf60191aa5ef75d619b4aa3979
- document: section-i.pdf
  page: 5
  sha256: a75dabc20e62692ed699bdeab1b6703d80ef8121500226e8f85d344fbcc04a41
- document: section-i.pdf
  page: 6
  sha256: ea1f768709f80dbc9bbae62556cfd6c3b198c5b0213625b1e01a795d60d96640
- document: section-i.pdf
  page: 7
  sha256: 392d6da841c58c81c57d62c0bbeafc1d0503d9355ffca9e18be44b15b41597b3
- document: section-i.pdf
  page: 8
  sha256: f3c8e5ca9a9962a5aa83725f03e7d7027b792545c8dd6b348590ab8977727d50
- document: section-i.pdf
  page: 9
  sha256: c6cb9cc3b59bee3c1ef126b37d9c9d6dd1b25df5f9b3a32e368b81a7cbb5105b
- document: section-i.pdf
  page: 10
  sha256: d736233614b426471f02636263190e20d34d35a4b13b40f736d6f198d40627f9
- document: section-i.pdf
  page: 11
  sha256: 0196f59bd679ff979befdbc17b14948c017800d4cd149e21c567ee96358ab5ee
- document: section-i.pdf
  page: 12
  sha256: 2960c0de70b2e0db729f1805f29e118b01f148dc89ff690022272f942f9e174e
- document: section-i.pdf
  page: 13
  sha256: 77a64860c68e4afb9f55db6dd9f0b0e6819a02ed54886b072392a18f920ad5d0
- document: section-i.pdf
  page: 14
  sha256: 816a31a33c5e73f165005a3e59552f748c8cc0e7da070a7c21008955aa304beb
- document: section-i.pdf
  page: 15
  sha256: 48def4217ed0cd9aae19467268edaff798520b0b658670d319e2c59d1adb22f7
- document: section-i.pdf
  page: 16
  sha256: 98cf5263a62bf1eae88ed6902f1747b5802b83656a8be9f73a3673737da414a3
- document: section-i.pdf
  page: 17
  sha256: 9316a2bf0453f97ffe7dceed050d685d0d93766ad7b770681e743b3518900c3c
- document: section-i.pdf
  page: 18
  sha256: 78594b165a819faad9cfb37fecac89ba7ffb00116384d52c9fdfc4603aa17f4a
- document: section-i.pdf
  page: 19
  sha256: bd8b2d6cdc058e8e780210d15f1cfeb3155ac5ada815998870725ce56b399ded
- document: section-i.pdf
  page: 20
  sha256: e968df827c6e098d7c92b549babc05bcbf70970011aed94d8337a3ab0246f1e9
- document: section-i.pdf
  page: 21
  sha256: e56c85a58e563c88ab4c01fc1e33f0e90a1b02f0b1c9f91178ddd9c7d8d0952f
- document: section-i.pdf
  page: 22
  sha256: d564851b186850d71a1d824bf6adaf1ad33b6373ec1946209aeea1b956429fdb
- document: section-ii.pdf
  page: 1
  sha256: 45f771af7a79ff46636b14c726533ae20e36b4eac83083097373ec84b5747cd3
- document: section-ii.pdf
  page: 2
  sha256: 1b6cc3decaea88553921b969b39998a02f9063b761d970625c45440102eae9da
- document: section-ii.pdf
  page: 3
  sha256: 4ccce7f43e6777478ea2889be4f127b20a65444a4044885702b9c547648c800c
- document: section-ii.pdf
  page: 4
  sha256: ec7fd472a412ad9e7c2460f2290071012d3f4cf1e2fc6bb539ffc1e34217c7f3
- document: section-ii.pdf
  page: 5
  sha256: d58a608e7313062f93a38514a61c1e937dcaca0de70d0204bf30e4456696f264
- document: section-ii.pdf
  page: 6
  sha256: 7cdf9d75f67e1d6799bda57d082d7f622557c8ada53122abb71fdc8ccca9d893
- document: section-ii.pdf
  page: 7
  sha256: 746725078669caebb29773bf7a103e870c18f83da5efd90c7f7d8458369dd581
- document: section-ii.pdf
  page: 8
  sha256: 2b01b352588d5a6c8dd03538ea1f848849739c0f415db3e5074bd2fc810b0d98
- document: section-ii.pdf
  page: 9
  sha256: 0fcf579077ed45aadc0c7a591da5dfd370d713fb0611d2facfce995077ad422c
- document: section-ii.pdf
  page: 10
  sha256: e740e2d64f7a15da3d39ae8bd2209dc7d378168fed595bf9ba873f688f995b20
- document: section-ii.pdf
  page: 11
  sha256: c6592ba6d3dfd015bdac4720816bc292d9f6c40044b998495b91badff5e274fc
- document: section-ii.pdf
  page: 12
  sha256: c0a2965825361af28598e984c6b95dcb20f86c4f0a90d60ae1555c94d70a1651
- document: section-ii.pdf
  page: 13
  sha256: 3db937fec458ce3e4977915659612e437cc1a40ebf39d7ca874089cd07751294
- document: section-ii.pdf
  page: 14
  sha256: 43bf10dea92753bda3771df00c12d7869bb83b17ca139c92f30a3908b33e4b87
- document: section-ii.pdf
  page: 15
  sha256: 69cb7d541af91e2190e5a4e8b55fcc639cd02ada957b1c19ace11b915d63e55c
- document: section-ii.pdf
  page: 16
  sha256: bd4b919b151f9199d19cb5834c8fdae69024dd8297265ffc6c53310f4a5853fe
- document: section-ii.pdf
  page: 17
  sha256: 4e6b3b1ea9895c0944caf692925efbcd56343f2eb61c00b94cdec92c533d1b9b
- document: section-ii.pdf
  page: 18
  sha256: 198e860e4a1174f4dfcf520383d17deaa1a36e22874ab3f8abde71bad81d8d6f
- document: section-ii.pdf
  page: 19
  sha256: 7a03a5ff071a244d2468fc7b60722805ba466a4429e0b0412b386e30b1a302e9
- document: answer-sheet.pdf
  page: 1
  sha256: 833a29b24490402228898fe736074e07088a18207ba4db8eb2c90090ce697477
- document: answer-key.pdf
  page: 1
  sha256: ec3e1128f7f97fdeccb39c6b1096d449b429fb760b606582153290ede012656a
- document: answer-key.pdf
  page: 2
  sha256: 9f45e80adc45c4d39626fb495f3fe21d74073a2d99a06564f275db10c46ffb05
- document: explanations.pdf
  page: 1
  sha256: d00e6450394eac4eaa29f6c825e53e8a6a4e07191c9c78590066fe999f30fc2c
- document: explanations.pdf
  page: 2
  sha256: 4e95a21b8e8418a314a79f467e00a34343ca12fdaa90151946a8671478b9bf26
- document: explanations.pdf
  page: 3
  sha256: af3f659304f0d3e0e9bb3907d85416f7325afdea145808952f624801a9beb907
- document: explanations.pdf
  page: 4
  sha256: fdb2ce741d16162f0dbb3bdf64aca43f54f1627c7cad6b1e2f98e63ea816a8d2
- document: explanations.pdf
  page: 5
  sha256: eac4ca54f7a97c97ed200a3699169503b0ddaa2b4bdb3c6a6f3a4d911afb2142
- document: explanations.pdf
  page: 6
  sha256: 976fb1e0853f961f67b8bd9f3fe24a376b78e259324d327ba2cc826bfa4a04da
- document: explanations.pdf
  page: 7
  sha256: 3ae708f293f2dea169f216386cde3cfff535b58ac153f7e3c5f7c3a3f363d775
- document: explanations.pdf
  page: 8
  sha256: fd047836ec90fa5912b8f6188a382d15d44fa717e9bbb7dc71691b86bbe625e6
- document: explanations.pdf
  page: 9
  sha256: 1aeb0c1af487ecac71ccc7e3a5dad90e3a03c47ab30aaa52fc85d1c5f585b667
- document: explanations.pdf
  page: 10
  sha256: 3d7cef391170f2a7c499989d018a63e649a4fa808e00b4e64b8737a530b9bf1a
- document: explanations.pdf
  page: 11
  sha256: f8111722efce468d306cab9cf8c4abba0f83e726bf7f86b88e36a484618b4b7e
- document: explanations.pdf
  page: 12
  sha256: cb1cce52ed03dee63d72b87fda1509e351972c50697b3d9f5a29757341683d17
- document: explanations.pdf
  page: 13
  sha256: 3648efa8fd7394dc79dbc6c760dc353131423176fdd746763a1a53bfdd81f696
- document: explanations.pdf
  page: 14
  sha256: 56c7e32ac67de17621d20ce00046c5ba8ccf4eb764b7dd395b3b23045e9136fc
- document: explanations.pdf
  page: 15
  sha256: 9c3cdf6a56f5fcf4d7747ea2470cc90bc0faa9912c9192f84dcac3d23f2bc71a
- document: explanations.pdf
  page: 16
  sha256: 395a92594c003997c3fc9074f238c842fbade1821319c7e6c7aae5f8b7a2b6c1
- document: scoring-guidelines.pdf
  page: 1
  sha256: 6849f80612be441e730e75edd806d9b0dca31d6597d21832567d4b1ae4f67ecd
- document: scoring-guidelines.pdf
  page: 2
  sha256: 51af39b52e7077c5e8ee48bb2ea209d0bd2b46044599b7e20a4f049d49be99f0
- document: scoring-guidelines.pdf
  page: 3
  sha256: a197603d7def9463d77652415922a2c5bb46ae1268699e4e900c2c2963d2d8c3
- document: scoring-guidelines.pdf
  page: 4
  sha256: 6c83597deb151a4da5ddf875b4d96032a2f2f9c5a76b474ff93aff346e7d740f
- document: scoring-guidelines.pdf
  page: 5
  sha256: 32530deca359e32ad08bb621960fc72683ef93bdd77eab927177ae5a25164a1e
- document: scoring-guidelines.pdf
  page: 6
  sha256: 5fbeff4ea880221283671c61adb0a11f72c08b3bf0fe6f212d7f93a256495e97
- document: scoring-guidelines.pdf
  page: 7
  sha256: da7fedb020b7d1c6396c355739cc93d368dd520b36028a7a1bff83c9743376b0
- document: scoring-guidelines.pdf
  page: 8
  sha256: c8086d4edd7e37c1f4a43925d6f788cc0966fbe8b2aa696b02198cf8b0c606b1
- document: score-worksheet.pdf
  page: 1
  sha256: fd5be93e100aec7afd8a8c4408f5c0db3057b66a8ade03d9ea419e4ae32e50d5
```
