# Practice Exam 2 · Astra round 9

## Header

| Field | Value |
| --- | --- |
| Exam, stage, round | exam-2 · astra · 9 |
| Reviewer and date | gpt-6.3-astra · 2026-12-20 |
| Source | `0755571ebb14f76dd42181465fb5381b3e39cf64` · #318 |
| Exam hash | `3dc0421245e584040d4ede5e0160665b8379728ef203419c98515f673804ebe7` |
| R16 scope | Changed · exam-2-q02 and exam-2-q34 · whole form for C5, C7 and C9 |
| Changed pages | Section I p. 12 and explanations pp. 1, 9–16. No removals. |

## Solve table

I saved both choices and reasons in the Astra bundle before opening the key, item files, explanations, verification results, drafter summary or prior reports. The saved table has SHA-256 `9e0e3f690822e808b76898db17d669e2af03813e7e095722a6cf9e8e1c5190fc`.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | exam-2-q02 | 80d91314d2a5 | C | C | yes | agree | — |
| 34 | exam-2-q34 | 72222ffc9cb2 | C | C | yes | agree | — |

**Q2.** The station's initial name record points to .100. An impostor substitutes .105 in row 2, and row 3 puts the form submission at that address. Those events support a counterfeit sign-in page. No record shows observation of keystrokes, network copying or guesses. Row 4 alone cannot identify the exposure route.

**Q34.** Only two days lack supervision, fewer than four. Replacing all twelve spares costs 12 × $6 = $72, below $100. The guided tours, headcount and value of a load are irrelevant to these tests. Low value and unlikely theft imply low risk. A has the right inputs and the wrong conclusion. B overstates harm and D overstates likelihood.

### Written work carried under P34

The [Astra round 4 response and scoring](astra-r4.md#written-responses-and-scoring) carry at FRQ hash `914727d928bb467b41002e6b2714d140756df405b2a7772c839f955da147e570`. These are the original before and after scores. No written part changed.

| Part | Before guidelines | After guidelines |
| --- | --- | --- |
| A(i) | 1/1 | 1/1 |
| A(ii) | 1/1 | 1/1 |
| **A** | **2/2** | **2/2** |
| B(i) | 1/1 | 1/1 |
| B(ii) | 1/1 | 1/1 |
| **B** | **2/2** | **2/2** |
| C(i) | 1/1 | 1/1 |
| C(ii) | 1/1 | 1/1 |
| C(iii) | 1/1 | 1/1 |
| **C** | **3/3** | **3/3** |
| D(i) | 1/1 | 1/1 |
| D(ii) | 1/1 | 1/1 |
| D(iii) | 1/1 | 1/1 |
| **D** | **3/3** | **3/3** |
| E(i) | 1/1 | 1/1 |
| E(ii) | 1/1 | 1/1 |
| E(iii) | 1/1 | 1/1 |
| E(iv) | 1/1 | 1/1 |
| **E** | **4/4** | **4/4** |
| **Total** | **14/14** | **14/14** |

## Scores

| Criterion | Score | Findings lowering score |
| --- | ---: | --- |
| 1 · Item correctness | 100 | — |
| 2 · Framework alignment and calibration | 100 | — |
| 3 · Distractor quality and answer spotting | 100 | — |
| 4 · Novelty and leakage | 100 | — |
| 5 · Whole-exam construction | 100 | — |
| 6 · FRQ and scoring guidelines | 100 | — |
| 7 · Diversity inside the exam | 100 | — |
| 8 · Presentation | 100 | — |
| 9 · Other findings | 100 | — |
| **Overall** | **100** | — |

## Findings

All three [round 8 findings](astra-r8.md#findings) are fixed. No new finding or dispute remains.

### astra-r8-01 · C1 · minor · open → fixed · 3 points restored

I checked [Q2 evidence B and D, explanation and review note](../../exams/exam-2/items/q02.yaml#L56) against Section I p. 1 and explanations p. 1 under rules 6.5 and 6.1. The earlier explanation required a real-site destination for copied traffic and treated first-attempt success as proof of prior knowledge. B now describes the absence of evidence for observation in transit. D treats the success as consistent with reuse. The positive evidence for C remains in rows 2–3. Neither inference depends on excluding a successful guess.

### astra-r8-02 · C2 · major · open → fixed · 5 points restored

I checked [Q34](../../exams/exam-2/items/q34.yaml#L14), [slot 34](../../blueprints/exam-2.yaml#L504), Section I p. 12 and explanations p. 9 against rule 2.4 and [EK 2.2.C.4](../../specs/framework/unit-2.yaml#L397). Previously both local cutoffs selected C by themselves. Now applying the cutoffs leaves A and C. Both record low likelihood and low harm. The student must supply the connection between unlikely loss of a low-value asset and low overall physical risk. Nothing in the scenario suggests that taking a stilt gives access to other resources.

### astra-r8-03 · C5 · minor · open → fixed · 1 point restored

I recounted the [stem and choices](../../exams/exam-2/items/q34.yaml#L14), checked the 74-second estimate against Section I p. 12 and compared all 60 prompts under rules 2.12 and 6.7. Q34 fell from 212 to 139 words. At the same illustrative 150 words per minute, reading takes 55.6 seconds, leaving 18.4 for the checks and classification. The four parallel entries take seven words apiece. Q7 has 141 words in 80 seconds and Q22 has 128 in 75. Q34 now fits that range.

The prompt-and-choice mean fell from 77.18 to 4,558 / 60 = 75.97 words. This remains 0.97 word above the [R6 planning aim](../../blueprints/README.md#L73). I treated the aim as guidance. Q34 now has a credible allowance, and the form has room for both reading and review within the specified budgets. The estimates lack student-trial data.

## Coverage

I followed ROOM-CLEAN. The index, scope boundaries, calibration and format files matched certified revision `13f1685`. I used the profile as an estimate and made no outside comparison. I checked earlier Astra full solves by id and hash. The 58 unchanged MCQs and the FRQ retain coverage. I did not solve those again or repeat the unchanged guidelines review.

### Decisions, alignment and alternatives

I read both changed records in full and matched them to their slots, printed pages, key, alignment and explanations. Both are standalone applications with taught EKs, no AI support and no judgment tie. Neither needs a runner-up. No hook selects the exposure route or infers a qualitative physical risk from this prose. The register-completion recipe starts with an overall rating already supplied. I recomputed the cost and the two comparisons independently.

- Q2 matches 3.1.A.3 and skill 1.A. The four chronological system-log rows supply a direct link from false address to submission. No protocol detail beyond the taught context is needed. Device capture, observation in transit and guessing are distinct competing explanations. The easy item has four alphabetical noun phrases of 19, 22, 24 and 17 characters.
- Q34 matches 2.2.C.4 and skill 1.D. The medium item requires separating visits from days, pricing the exposed stock and recording the combined assessment. Its four entries use the same fields in the same order, with lengths of 47, 48, 42 and 43 characters. The tags cover a raised overall rating, valuing the load and either way of miscounting exposure.
- Both keys are planned C. Neither stem gives a grammatical cue. Seven keys are uniquely longest across the form, at Q2, 7, 21, 35, 42, 53 and 57.

### Novelty and leakage

I read the avoid list, `build/dupes.md` and `build/leaks.md`. The scan covered 385 items and 70 FRQ parts with zero failures, waivers, reported pairs or leakage candidates. Both original fingerprints describe the decision. Q2 asks how a form exposed data, distinct from naming an address-binding attack. Q34 combines two case-specific measures and a risk inference. The avoid case hinges on a foothold. I checked the affected LO cells in the five forms. Neither LO occurs in the written parts.

| LO | Exam 1 | Exam 2 | Exam 3 | Exam 4 | Exam 5 |
| --- | --- | --- | --- | --- | --- |
| 3.1.A | Q22 switch sequence | Q2 form destination | Q26 source of timeouts | Q58 recipient of a frame | Q39 contents exposed in transit |
| 2.2.C | Q40 access to open deeds | Q34 theft of low-value spares | Q55 consequences of score edits | Q51 evidence for high tampering risk | Q47 indirect effects of two devices |

I checked both sections for disclosures. Q19's keyboard recorder, Q23's failures, Q25's timing and part C's separate exposure report cannot identify where Q2's form went. Q10 concerns control of a firing order. Q33, Q40 and Q49 give different network, software and data-access conditions. None supplies the low physical risk rule for Q34.

### Whole form and written plan

I read both student sections in full, including the 60 sets of choices, shared exhibits, six written sources and fourteen prompts. I checked the figure descriptions, manifest, blueprint, answer sheet, key, worksheet and compiled package. All 60 key positions match across the records, plan, CSV, printed key and package. Each letter occurs 15 times. Section I allows 80 minutes, the break 10 and Section II 50. The worksheet weights the sections 70% and 30%. Its 37/60 and 9/14 example gives 62.45%.

The R6 unit counts are 6/10/14/14/16 across 24 topics. Skill categories split 20/23/17. AI review occurs at Q31, 33 and 56. I counted 14 logs, 8 configurations or tables, 10 messages or documents, 4 terminal outputs, 4 figures and 20 stem-only items. Each planned demand level has 20 slots. Difficulty counts are 14 easy, 32 medium and 14 hard. The first eight contain no hard item, with 3/3/4/4 hard per quarter. The 6,305 words including exhibits are 0.97% above the five-form mean of 6,244.2. The estimate of 3,993 seconds leaves 807 seconds for marking and review.

I grouped the form by 60 LOs, 12 task shapes, 12 evidence kinds, four directions, 49 scenarios and 178 distinct misconception tags. Only sets share scenario IDs. I checked each of the 16 set questions with its own stimulus and then with its neighbors. Q17–19 distinguish misuse, policy and exposure. Q23–26 separate failure frequency, password history, timing and session evidence. Q31–33 move from alert testing to configuration and access. Q39–41 change station and decision. Q48–50 distinguish handling, access risk and monitoring. Each stands alone. The key triples at Q49–51 and Q57–59 span different tasks. I found no repeated decision or dependable key pattern.

The orchard gateway, source order, verbs, skills, LOs, source references and 2/2/3/3/4 split match the written plan. The split is an R3 assumption. B joins S1 with S3, C uses S4 and S5 and E uses S1 and S6. The two computed checks still agree with rule 3 allowing the tablet and owner/group/other rights 6/4/0. At 1,372 source words and 451 prompt words, allowing 13 minutes for an initial read leaves about 2.6 minutes per response including lookbacks.

### Presentation

I inspected all ten changed pages as 150 dpi images rasterized from the bundle. The other 58 page digests match round 8. The independent qualification produced an identical page inventory.

| Document | Inspected this round | Carried under P33 |
| --- | --- | --- |
| Section I | 12 | 1–11, 13–21 |
| Section II | — | 1–19 |
| Answer sheet | — | 1 |
| Answer key | — | 1–2 |
| Explanations | 1, 9–16 | 2–8 |
| Scoring guidelines | — | 1–8 |
| Score worksheet | — | 1 |

Section I p. 12 keeps Q34 and all choices together, with the Q35 terminal and Q36 timeline legible below. Explanations p. 1 keeps Q2's addresses and row references clear. Pages 9–16 run continuously from Q33 through Q60. The cost calculation, times, digest strings and permission text remain legible. Q59 finishes on p. 15 and the new p. 16 holds all of Q60. No clipped text, broken numbering, production language or split evidence blocks appeared.

### Reproduction and safety

The names, host, account, domain, documentation addresses and settings match the Exam 2 registry. The cases use fictional evidence and introductory defensive reasoning. All anchors are `none`. I inspected the package fields recursively. Keys, explanations, alignment and scoring remain in the answers section.

| Check | Result |
| --- | --- |
| Setup and inventories | Python 3.12 setup and root inventory check passed. The guard initially flagged my ten raster proofs. It passed after I moved the generated PDFs and images outside the checkout. |
| Exam README | Validation, verification, complete conformance and keys, compile and recheck passed. Recount and refresh matched all counts and hashes with no tracked change. All seven README tests passed. |
| Verification | 14 script-verified and 46 conceptual MCQs. FRQ check and gate passed with two computed and 12 judgment-only criteria here. |
| Planning and lint | Five blueprints and complete five-form conformance and keys passed. Registry and safety passed. Style passed with three length warnings confined to fixture fx-verify Q2, 8 and 9. |
| Print | All 42 render checks passed. The offline qualification and recheck passed, as did all 77 checksums. The root pilot compile, render and both rechecks passed in the TeX container. |

Under the 2026-12-20 light-verification ruling, confirmation of verified-content/guard was pending for this review. I used no GitHub API. The #318 drafter's “Fix round after Astra r8” summary records `make -k check` exit 0 on `0755571ebb14f76dd42181465fb5381b3e39cf64`, with 5,039 passed, 29 skipped and the guard, council and duplicate checks passing. I did not repeat the full suite, optional fixture release rehearsal or mutation sweeps.

## Ledger entry

The [hash snapshot](hashes-astra-r9.json) accompanies one [ledger round](ledger.yaml) with two fresh full solves, three fixed findings and the complete 68-page inventory. All six ledgers passed `council check`. The status for this hash shows Astra satisfied with no missing solves or unresolved findings. Opus and Fable remain pending, so the exam has yet to clear the council.

<details>
<summary>Astra round 9</summary>

```yaml
- stage: astra
  reviewer_model: gpt-6.3-astra
  date: '2026-12-20'
  exam_hash: 3dc0421245e584040d4ede5e0160665b8379728ef203419c98515f673804ebe7
  scores:
    '1': 100
    '2': 100
    '3': 100
    '4': 100
    '5': 100
    '6': 100
    '7': 100
    '8': 100
    '9': 100
    overall: 100
  covered_items:
  - id: exam-2-q02
    hash: 80d91314d2a5229abcfdea26100a2e45034a2fbf30c1ce2b418a3aea4a8f6605
    full_solve: true
  - id: exam-2-q34
    hash: 72222ffc9cb2f780d0cb7012f921145d462eef00855eaefb350c89be9fedf10a
    full_solve: true
  findings:
  - id: astra-r8-01
    status: fixed
    item: exam-2-q02
    criterion: '1'
    summary: Q2 now distinguishes what the browser log shows from possible explanations of the later sign-in.
  - id: astra-r8-02
    status: fixed
    item: exam-2-q34
    criterion: '2'
    summary: Q34 requires the overall rating in EK 2.2.C.4 to distinguish A from C after both local tests.
  - id: astra-r8-03
    status: fixed
    item: exam-2-q34
    criterion: '5'
    summary: Q34 now fits the 74-second estimate at 139 words and leaves time to apply the ratings.
  report: reviews/exam-2/astra-r9.md
  pages:
  - document: section-i.pdf
    page: 1
    sha256: b92eb42fd7a8261edc5d0f832f7f86951358eeb938ae17a1f7407016e4c777e8
  - document: section-i.pdf
    page: 2
    sha256: 9eb8a41737710de4b91b2008ca25abd837876bdbc7071fa80f0b263f7b2233ce
  - document: section-i.pdf
    page: 3
    sha256: 0bd29475d837ae30118abc1c2b37590b7600c06415f3ea2539524c2eeb76b4a4
  - document: section-i.pdf
    page: 4
    sha256: 344a5ed8fa9f730bc5d35c9d16f2ba74038ad305375291529c1e84d2e9e28da9
  - document: section-i.pdf
    page: 5
    sha256: e7c27ce14c9abdebf7ad582c98db3e34cdbcb53f6f75a1903975e65c3de879cd
  - document: section-i.pdf
    page: 6
    sha256: e3081a8ea5d46ebbc6f3df630e4d6cbbb7f34feb4f948fbc4398e482fe8b9535
  - document: section-i.pdf
    page: 7
    sha256: 835b8ba744552e44505e398c04c6e520554d4cead3b1ffb95b4c5010ffafacc7
  - document: section-i.pdf
    page: 8
    sha256: 59fcb0d45678017764e7ffd86e68e260b113ce6f6c5a5ba1b0994e4a47402efd
  - document: section-i.pdf
    page: 9
    sha256: 6bfc1039dbba353ecc6575ba6da1104fe43d35117184cad9d51f55a9eeaa9c84
  - document: section-i.pdf
    page: 10
    sha256: 69d082c3966863f68191f0496ba7ac9a1a2c9f497af65a439d94fe2bf66d64d9
  - document: section-i.pdf
    page: 11
    sha256: b341ef49ef75cb727518f516aaa63b34dcdc85a27b512cb096329360cc636827
  - document: section-i.pdf
    page: 12
    sha256: da5f17a5325bc3f9d72787187005536136c967010e77ddde917c425ec9706a21
  - document: section-i.pdf
    page: 13
    sha256: 6be846cfe1f91d8ecc261152fa8559a71f57e455405e124c6da23f6bf9593fb8
  - document: section-i.pdf
    page: 14
    sha256: debd1e35de8ba18f53724a48c2973e9780ac5a6bf464b3a755a81fb45c15a98e
  - document: section-i.pdf
    page: 15
    sha256: f1ca7c00a90c785a2822edf7bc49aebb7a388bce8f555a2ef875ad903764370c
  - document: section-i.pdf
    page: 16
    sha256: 5488f22ae2de4e6a6ca23394f88331837399ff6fd8c8bb392f918bc141f791ac
  - document: section-i.pdf
    page: 17
    sha256: 815cf6282addd3bd7dbcdadd9ef4e0a6f8be1bcf002dac59ce5e29ba2f1f1a0b
  - document: section-i.pdf
    page: 18
    sha256: 5ae61cd13ff04f1501aa5a892778ee5f5b2fc75d8c14c60dfca838dc278d747e
  - document: section-i.pdf
    page: 19
    sha256: 836365b90b4cdfda7820902943d55baca52481d8f2b68cb1f977d3aa2169e731
  - document: section-i.pdf
    page: 20
    sha256: 6d16e37f030de2864ef527952846b03ccc15f3d82f942d96d3cec113fe6b040b
  - document: section-i.pdf
    page: 21
    sha256: d135fc5ac4d6965cee985e1808480ce968aa42ea54f162b00ff6e1048137fd12
  - document: section-ii.pdf
    page: 1
    sha256: a79fa16a52925f9040200f5952d0023869b4a9abd90d85276716f8978bda9b3b
  - document: section-ii.pdf
    page: 2
    sha256: 9d2ece903b3a4138ecef807b86e59592e66ace67add1d3350a0063ce6e4002d0
  - document: section-ii.pdf
    page: 3
    sha256: e9117994b1452dba263e19a56f2b2ed93cebb913ec730338b4a1dc969ed06ceb
  - document: section-ii.pdf
    page: 4
    sha256: 1bda1f3b91b781b2357b690606b46fb10c809fdd2ac3a3c84361371b3325fa35
  - document: section-ii.pdf
    page: 5
    sha256: bfba433be862f83ee72b1c91af0c31dd76c62418ca8696e581ab970ab1a220ee
  - document: section-ii.pdf
    page: 6
    sha256: deba94059bafe07c4c75ac7eda093272277c7bb9259e77a2ab61190daffa187d
  - document: section-ii.pdf
    page: 7
    sha256: 8635d2301a0667cf3983d8e6c3b3307511eb59337436ee61f6ef3493bf7cb7f9
  - document: section-ii.pdf
    page: 8
    sha256: bf63faddd1423cc9488176ff154e461c05bc8417b69625d7f8e23e00f556a1ac
  - document: section-ii.pdf
    page: 9
    sha256: b8d77137313baae4a41a83fc9c76ce33185ae086890dec340cdd9cd02773df6c
  - document: section-ii.pdf
    page: 10
    sha256: 11a472f85d4f0a753adee159f77fecc1c2f808f99c7684ec6a8955982768b13d
  - document: section-ii.pdf
    page: 11
    sha256: 432592ebbc856abc5482759e4901bac0682208116acb4db864d3853f905df084
  - document: section-ii.pdf
    page: 12
    sha256: 0c104d73eb53eb8a7b306116fc67f8ca87dfeef32387a8921d140b10cec81373
  - document: section-ii.pdf
    page: 13
    sha256: 35e26cf419f94b8e2d53c2dcd76e3ed3cb63d80238aa830e3b2d5fca14d9245b
  - document: section-ii.pdf
    page: 14
    sha256: 0e9217b284cbe82365a87e09d6f0eead96d333e6b94bf9f9e8adda751cb21149
  - document: section-ii.pdf
    page: 15
    sha256: 7094cba0c90be9e5eca7aaeb0bfc1feb78b3fe73a4b432aa15f2d5e871d4a1fa
  - document: section-ii.pdf
    page: 16
    sha256: 618758096206db9ab90c23c0c095d6aa2797a408625634676658a38783ae520e
  - document: section-ii.pdf
    page: 17
    sha256: 518a28583ecaa9f2a2e3ad5fe9f533fb612c6e42bef1ffdd01400baa0b697ef7
  - document: section-ii.pdf
    page: 18
    sha256: 32de26b63748ab7cd0de2d6f62b26767b3acd19846c16b2f9b1f438a26f66c33
  - document: section-ii.pdf
    page: 19
    sha256: c4bba143ae835255bb7175b30df55117e58294a8ddedd38a7d6d0bc76b030840
  - document: answer-sheet.pdf
    page: 1
    sha256: 6e0bec6669870a2eeb24f8d90cc77cc3d467fee2ca551ac8175f75c19c6e7f99
  - document: answer-key.pdf
    page: 1
    sha256: ed9cbf8a2e0511c0b595f1467ca208c454ac689ebf93823055f049147015eaed
  - document: answer-key.pdf
    page: 2
    sha256: b0f414f034162dafbae3be856a9473330e32d32e52793c1452e139df6bc7a9de
  - document: explanations.pdf
    page: 1
    sha256: 1c075b60c05bf43bfed8bce769d7778f6d9a35f43380afba6539a16e4fe8e310
  - document: explanations.pdf
    page: 2
    sha256: 86b9447c4a6b65e7152c74d647cb2fc0a322644e3b5db9f19636af121eceee85
  - document: explanations.pdf
    page: 3
    sha256: c9f6fe73d97c2423addcb88a597d65318e509a616767a98c6d62b25199760026
  - document: explanations.pdf
    page: 4
    sha256: 3a190d7780ea5412079000a6574698d9fd64d7bc63d90f2803e966ccfc7dd044
  - document: explanations.pdf
    page: 5
    sha256: d84fc34304de3c74d73b00d872bf8ac916e6e53ac9a793bbcd366096c6833313
  - document: explanations.pdf
    page: 6
    sha256: 73fcc96cafcd789416eaa61782e3fe1af8e5b097056553f9d54614831f4f0547
  - document: explanations.pdf
    page: 7
    sha256: 55529933269954752253b3a41c9e20f1dd8274194651c24d8b6decae237d0b6b
  - document: explanations.pdf
    page: 8
    sha256: 9616d198efe1bfe0e1aee810f85c9d1a265007216803e2e7ec0937a9d09f38d9
  - document: explanations.pdf
    page: 9
    sha256: 56f2aa33b48647df902d1a9be7ebb4e9455cd85653b78cdc4bc68758bd133432
  - document: explanations.pdf
    page: 10
    sha256: c335dd4afa351e00cf3b6fc8f701d460db412549164da31b83789cebdd7f7602
  - document: explanations.pdf
    page: 11
    sha256: 5cbd4153986dbfc28b319f7b96701f472f3c86e6da2d05831fcc757863cfbb87
  - document: explanations.pdf
    page: 12
    sha256: bdf48f7afa17f059897ef0462428849ec891ca90fcf3cf14084bd989d35ddcfc
  - document: explanations.pdf
    page: 13
    sha256: 3b2478713b7d03871b4d000446db6aa5b1e2a6c3af86bb02278020ac37050ed3
  - document: explanations.pdf
    page: 14
    sha256: 29b9ac229e0ec4d965db1b6cf24e05846807e989470ce9dc4405d6a83412b052
  - document: explanations.pdf
    page: 15
    sha256: ffa94116dc117260ecf52014dcf710e2c87f5b796812ab681451848c2705b09a
  - document: explanations.pdf
    page: 16
    sha256: e7c4d0278e456339cc4f685e6b09fb73215e1103821db225a053fb14855ff983
  - document: scoring-guidelines.pdf
    page: 1
    sha256: 7e0eb6209e71b65af769dcd3199f999f7ffe897232bfb699853d486d112dd47f
  - document: scoring-guidelines.pdf
    page: 2
    sha256: 1cc064e83f6074ad18c5cb4f39d6284f7be9e52bf223092e52d9a155acf9e3f3
  - document: scoring-guidelines.pdf
    page: 3
    sha256: e013628b0d41e6b31f84d592d2e0c6f15ba311a241dac98b9b4159771f676f38
  - document: scoring-guidelines.pdf
    page: 4
    sha256: d1549e9f413c493cdf6bc255fdd025d85cdbe9ee809d0f4815b2287047d68905
  - document: scoring-guidelines.pdf
    page: 5
    sha256: cfa2761691e80083363f440e57e4c4a112a82028a57d1ff9893947e523cc78f4
  - document: scoring-guidelines.pdf
    page: 6
    sha256: 8eca641839e167c83b328a3623bcad6bd7326ed7ed430e41d0442ae2992a0c5a
  - document: scoring-guidelines.pdf
    page: 7
    sha256: 35e81e3a0c4c2b84536a3724a871514fd3eb2029fdb0a64eda1de7251a2709de
  - document: scoring-guidelines.pdf
    page: 8
    sha256: e315261279ea06c60bc13064f63a060f8bf480e22156961ce3feca7e685d7949
  - document: score-worksheet.pdf
    page: 1
    sha256: 4fd14d23c4e00c1df63fbee47b9c5333b084577b94f837003d4d0e17f9723b38
```

</details>
