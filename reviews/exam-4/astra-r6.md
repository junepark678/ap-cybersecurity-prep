# Practice Exam 4 · Astra round 6

## Header

**Astra approves this build at 100/100.** Both fresh solves agree with the key. All eight revised choices now have sentence punctuation, and both B notes explain the choices in the scenario's own terms.

| Field | Value |
|---|---|
| Exam, stage, round | exam-4 · astra · 6 |
| Reviewer, date | gpt-6.3-astra · 2026-12-20 (Asia/Seoul) |
| Commit | `9c078cb5776eba20757470aa40d9241874ad969c` |
| exam_hash | `20175a72846eccaf9c03013ab8d4460a6a024bce6a0b270438a9faa6585893af` |
| Scope | changed · exam-4-q28 and exam-4-q43 · whole form for C5, C7 and C9 |
| Changed pages | section-i.pdf 9 and 15, explanations.pdf 7 and 11. No pages removed. |

## Solve table

I confirmed the hash and scope with `council next` after compiling and rendering. I solved both questions from Section I and saved my choices, reasons and full-solve flags in the bundle's `solve-table.yaml` before opening the key, explanations, records, ledger or prior reviews. The saved file's SHA-256 is `52d8aaeb5bc5577702c585f64d48c695d720228fd6821fc58ae98a3afcbca6d7`.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---:|---|---|:---:|:---:|:---:|---|---|
| 28 | exam-4-q28 | 9ecf51fc0eb7 | A | A | yes | agree | — |
| 43 | exam-4-q43 | 67e90b48dd0b | A | A | yes | agree | — |

**Q28.** The clinic has no copy of the shared key. A retains encryption and supplies the key over a separate channel, leaving a reader of the email with ciphertext alone. B is the closest alternative because it retains encryption and lets the clinic open the file. It still gives the email reader the key regardless of length. C assumes a different decryption key works with this symmetric tool. D exposes the records directly.

**Q43.** Luca owns the file under discretionary access control. He can grant read access immediately and an administrator can override it. B requires external level assignment, C substitutes an assigned role and D adds a time restriction. An installation could add a time rule, but nothing in the stated model imposes one.

### Carried FRQ

I compared Astra R2's full response at `7fc91b8c15c0` with the current prompts and guidelines. The scores below are the original provisional and marked scores carried under P34. No FRQ part changed.

| Part | Before | After | Evidence checked |
|---|---:|---:|---|
| A(i) | 1/1 | 1/1 | S1.4 and S2.1 show different identifiers for the camp name. |
| A(ii) | 1/1 | 1/1 | S1.3–4 and 6–7 show simultaneous identifiers twice. |
| A(iii) | 1/1 | 1/1 | Repeated checks during the stay compare observations with S2. |
| **A** | **3/3** | **3/3** | |
| B(i) | 1/1 | 1/1 | S4.4–5 give both the candidate source and calculation timing. |
| B(ii) | 1/1 | 1/1 | S4.5 and 7 account for the quiet local log. |
| B(iii) | 1/1 | 1/1 | The two proposals address the storage and length findings. |
| B(iv) | 1/1 | 1/1 | The sign-in comparison and three unmatched entries are explained. |
| **B** | **4/4** | **4/4** | |
| C(i) | 1/1 | 1/1 | Two group readers and three other readers exceed S3.11. |
| C(ii) | 1/1 | 1/1 | Mode 600 retains owner read and write alone on survey.key. |
| **C** | **2/2** | **2/2** | |
| D(i) | 1/1 | 1/1 | S3.10 connects key custody with route confidentiality. |
| D(ii) | 1/1 | 1/1 | S3.11–13 give the four required fields and distinguish both duties. |
| **D** | **2/2** | **2/2** | |
| E(i) | 1/1 | 1/1 | S5.2 misses S6 rule 2 on destination port. |
| E(ii) | 1/1 | 1/1 | Correcting the port in place preserves the two UDP permissions and final deny. |
| E(iii) | 1/1 | 1/1 | The unrelated connection in S5.6 still reaches rule 4 first. |
| **E** | **3/3** | **3/3** | |
| **Total** | **14/14** | **14/14** | agree |

## Scores

| Criterion | Score | Findings lowering score |
|---|---:|---|
| 1 · Correctness | 100 | — |
| 2 · Alignment and calibration | 100 | — |
| 3 · Distractors and answer spotting | 100 | — |
| 4 · Novelty and leakage | 100 | — |
| 5 · Whole-exam construction | 100 | — |
| 6 · FRQ and scoring guidelines | 100 | — |
| 7 · Diversity inside the exam | 100 | — |
| 8 · Presentation | 100 | — |
| 9 · Other findings | 100 | — |
| **Overall** | **100** | Minimum of the nine scores |

## Findings

No new findings. Astra had no open or disputed findings to reconsider. The ten findings astra-r1-01 through astra-r1-10 and astra-r2-01 remain fixed. This round makes no disposition for another stage.

## Coverage

### Scope and item checks

The certified files for the framework, skills, boundaries, calibration and format match the wall log's revision `13f1685` byte for byte. I used only clean-room material and consulted no other stage's report. The 59 unchanged full solves match the current hashes, with 39 from Astra R1, ten including the FRQ from R2, five from R4 and five from R5. The two fresh solves complete 61/61.

Both items match their planned A, skill, EKs, free order and medium difficulty. Neither uses an exhibit or AI support. Q28 combines two safeguards under 5.3.A.2 and .4 and skill 2.B. It requires judgment about a disclosed key and usable delivery. Q43 asks for the effect of an owner's decision under 5.2.C.4 and skill 2.C. It requires recognizing both owner choice and administrative override. The competing models appear in .2, .3 and .5. There is no ranking to justify a runner-up for Q43. Both `kind: none` entries are appropriate. The key-selection recipe cannot compare delivery plans, and a file-mode calculation cannot determine grant authority.

The options are parallel actions or outcomes. Q28 spans 81–88 characters and Q43 spans 83–92. The eight evidence notes and six misconception tags track those alternatives. Across the form the key alone is longest on Q18, 20, 25, 29 and 54, and ties on Q30, 46, 47 and 48. No consistent length, wording or grammar cue emerged.

### Independence and affected decisions

I read both duplicate and leakage reports including waivers. Across 385 items and 70 FRQ subparts there were zero failures, waivers, reported pairs or leak candidates. Neither decision repeats the calibration avoid list. The nearby access-control exclusion starts from conditions and asks which model to use. Q43 supplies the model. Both fingerprints match the work and differ from every other same-LO MCQ in at least two of task shape, evidence kind and direction.

| LO | Other decisions checked |
|---|---|
| 5.3.A | E1 Q27 identifies stored form and readers, E2 Q20 compares search effort and E5 Q23 interprets a block-processing test. None asks how to deliver a secret. |
| 5.2.C | E1 Q29 allocates role rights, E3 Q41 compares levels and E5 Q60 documents a timed refusal. E2 E(ii), E4 D(ii) and E5 A(iv), E(i–ii) address staffing needs, custody, layered limits and role assignment or transfer. None asks when the owner's grant takes effect. |

I read both booklets in full, including all five shared exhibits, and checked the four figure descriptions. The sets work independently and together. Q16–18 separate an alert, exposures and revision history. Q25–27 distinguish independent evidence, training chronology and motive. Q33–36 separate outage risk, power coverage, monitoring and staffing. Q44–46 use different observations, policy constraints and radio traffic. Q53–55 distinguish dates, an integrity rationale and custody requirements. Q28 stands outside the advisory and gives no result for Q59's two labeled tests. Q7 and S3 use paired keys. Q43 supplies neither the access list nor the duties needed in S3. I found no disclosure in either direction.

### Construction and diversity

I reconciled the manifest, blueprint, answer sheet, key, scoring material and worksheet with both sections. The 60 A–D rows correspond to 60 questions in 80 minutes. A 10-minute break precedes one 50-minute question. The 70/30 worksheet gives 62.45% for 37/60 and 9/14. R6 targets and R3 point splits are design assumptions. Calibration and timings are estimates without a student trial.

| Whole-form check | Result |
|---|---|
| Units and skills | 7/10/13/14/16 across 24 topics. Categories 19/23/18, letters 7/5/3/4, 6/4/7/6 and 5/4/5/4. AI output on Q1, 16, 30 and 52. |
| Stimuli | 12 logs, 10 configurations or tables, nine messages or documents, five command outputs, four figures and 20 standalone prose questions. |
| Sets and keys | Q16–18 BBD, 25–27 ADB, 33–36 DAAD, 44–46 ACD and 53–55 DBA. Each letter occurs 15 times overall. Triples at 5–7 and 51–53 only. Q20 and 24 follow alphabetical order and Q47 increases numerically. |
| Difficulty and time | 14 easy, 31 medium, 15 hard, with 4/4/4/3 hard by quarter and none in the opening eight. The plan has 20 of each demand. The 4,415 prompt and option words average 73.58 per question. Including exhibits, 6,439 words take about 40 minutes at 160 words per minute. Estimates total 4,048 seconds with 752 seconds spare. |
| FRQ | The field survey laptop, six sources in log/table/table/table/log/table order, 14 verbs and skill assignments, and 3/4/2/2/3 split match the plan. A links S1 and S2, E links S5 and S6. Ten minutes to read, 35 to respond and five to check fit the window. |

I grouped the 60 items by LO, task shape, evidence kind, direction, scenario, misconception and key. There are 59 LOs, 14 shapes, 11 evidence kinds, four directions, 49 scenarios and 180 distinct error tags. Only the five sets repeat scenarios. The repeated LO 4.4.D asks for a short burst of failures in Q14 and a chronology judgment on a success in Q53. Q10–12 move from detector choice to cost to file priority. The three B answers in topic 4.2 and three A answers among four figures are isolated clusters. I found no reliable content cue or interchangeable run.

### Presentation and punctuation

I inspected the full pages below at 150 dpi. The 68-row inventory differs from Astra R5 only on these four pages. The other 64 carry under P33.

| Document and page | SHA-256 prefix | Visual check |
|---|---|---|
| section-i.pdf 9 | c6cb9cc3b59b | The advisory ends at Q27. Q28 and all four one-line options fit above the footer with periods visible. |
| section-i.pdf 15 | 48def4217ed0 | Q41–43 remain separate. The four sentence endings are clear, including the possessive at the end of B. |
| explanations.pdf 7 | 3ae708f293f2 | Q25–28 have distinct headings. Q28 B explains the delivery problem in one line. The last note clears the rule. |
| explanations.pdf 11 | f8111722efce | Q41–44 fit. Q43 B wraps cleanly and refers directly to Marblebrook Maps. |

I matched all 240 printed choices to the compiled options, allowing whitespace and typographic quotes. All 41 questions with sentence options use periods on all four choices (164). The other 19 use fragments, commands or values without final periods (76). No question mixes styles. All 60 answer headings, explanation bodies and 240 option notes match the records. The word “stem” and the listed production terms are absent from the printed explanations.

Carried pages are Section I 1–8, 10–14 and 16–22, Section II 1–19, answer sheet 1, answer key 1–2, explanations 1–6, 8–10 and 12–16, scoring guidelines 1–7 and score worksheet 1. I did not repeat visual inspection of the carried pages.

### Reproduction and limits

I checked the fictional identifiers, private and documentation addresses, introductory defensive tasks and package separation. The student sections exclude the keys, scoring and reviewer fields. All 60 records declare original work and no calibration anchor. This clean-room judgment covers the permitted material only.

| Check | Outcome |
|---|---|
| Integration evidence under step 4a | verified-content/guard published on 9c078cb5776eba20757470aa40d9241874ad969c. I ran locked setup and used the integration evidence for the full suite and guard. I did not run `make check`. |
| README checks | Exam 4 validation, verification, complete conformity and keys, compile and check, recount and refresh passed. Refresh left the source unchanged. All seven README tests passed. The root inventory reproduced five guides, 85 drill items, 24 topic and 100 generated worksheets, 300 MCQs, five FRQs, five manifests and zero releases. Under light verification I used R5's pilot and fixture evidence for those unchanged root examples. |
| Independent gates | Validation, blueprint check, complete conformity and keys passed across five forms. Exam 4 verification returned 11 computed and 49 conceptual. FRQ check and gate passed with three computed and 11 judgment-only here. Registry, safety and style passed. The three length warnings concern fx-verify only. |
| PDF checks | Container render and fresh Exam 4 qualification passed. The two qualification passes reported zero failures. All 77 checksum entries verified and both page inventories matched. |

## Ledger entry

The appended P36 round records only the two fresh solves and includes the complete current page inventory. The matching build snapshot is `hashes-astra-r6.json`. Approval applies to Astra at this hash. Opus and Fable still need to review the changed build.

```yaml
stage: astra
reviewer_model: gpt-6.3-astra
date: '2026-12-20'
exam_hash: 20175a72846eccaf9c03013ab8d4460a6a024bce6a0b270438a9faa6585893af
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
- id: exam-4-q28
  hash: 9ecf51fc0eb756996f73fa8b4fe930a6d64b5c5d00a2310e980bf5e9605548bd
  full_solve: true
- id: exam-4-q43
  hash: 67e90b48dd0bc05b8d6dcf1031fd0707f7778a7a21927eab5704871dd38bb99a
  full_solve: true
findings: []
report: reviews/exam-4/astra-r6.md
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
  sha256: 35a228750b306e3c397130218ae33143d981df3b5f6d43e40f9c8ca7cc732394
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
  sha256: 4c7f71a02e731753f1c9cb49b20fa5acfc6c523ca36fe4600ce3851e5f956cf6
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
  sha256: 58c214ae6cd3c70c74442b79da477842ed6c3079e945d9f245993bad595e1a9d
- document: section-ii.pdf
  page: 18
  sha256: 49421242e149ca5e0e5200762ad499359d052ea609c22314ba32dc9d18298f9e
- document: section-ii.pdf
  page: 19
  sha256: 4ad5ec24bc749345227f6cbb4f03cb5dfde100d43b99c79881b3930c3012c312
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
  sha256: 4ed1e2b31b175b141ea9bf48578d925211f544def25724a5d37b1abefc3062db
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
  sha256: fe91bf0c23e389a031d2cffed22a04ace15e8e6576b8f142e2bb36d4a8dffe30
- document: scoring-guidelines.pdf
  page: 7
  sha256: aef318743bcff785210626866b549c9d0e3d111524da655dcb28564325e1b0a3
- document: score-worksheet.pdf
  page: 1
  sha256: fd5be93e100aec7afd8a8c4408f5c0db3057b66a8ade03d9ea419e4ae32e50d5
```
