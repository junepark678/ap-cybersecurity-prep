# Practice Exam 2 · Astra round 7

## Header

| Field | Value |
| --- | --- |
| Exam | exam-2 |
| Stage and round | astra · 7 |
| Reviewer | gpt-6.3-astra |
| Date | 2026-12-20 |
| Source commit | `9addbad1db2054041b686f907d07671673e6b12c` |
| Exam hash | `14efd829c8ab340603d44d198e555722e78e200bce51474915e997317bf12477` |
| Scope | Changed · exam-2-q54, Section I pp. 19–20 and explanations p. 14. No removed pages. C5, C7 and C9 cover the whole form. |

## Solve table

I saved my answer and reasoning from the Section I booklet before opening any key, record, explanation, verification result, ledger or prior review. SHA-256 of the saved solve table was `1188c46780a69bb54cff9670186ac94526bf5096c1d8f2891021f7232a9eb33a`.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 54 | exam-2-q54 | 712b4c53adaf | C | C | yes | agree | — |

All four packets travel outbound on port 53. I applied the numbered rules in order, stopping at the first match.

| Option | Source and protocol | First match and outcome |
| --- | --- | --- |
| A | .24 TCP | Rule 2 denies it before rule 4. |
| B | .20 UDP | Rule 1 includes its lower endpoint and denies it before rule 3. |
| C | .25 UDP | Above rule 1’s range and outside rule 2’s protocol, it reaches rule 3 and passes. |
| D | .30 UDP | Beyond rule 3’s upper limit of .27, it skips the TCP allowance in rule 4. Rule 5 denies it. |

### Carried written response

The [Astra round 4 solve](astra-r4.md) still matches FRQ hash `914727d928bb467b41002e6b2714d140756df405b2a7772c839f955da147e570`. Under P34 these are its original points before and after the guidelines.

| Part | Before | After |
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
| 3 · Distractors and answer spotting | 100 | — |
| 4 · Novelty and leakage | 100 | — |
| 5 · Whole-exam construction | 100 | — |
| 6 · FRQ and scoring guidelines | 100 | — |
| 7 · Diversity inside the exam | 100 | — |
| 8 · Presentation | 100 | — |
| 9 · Other findings | 100 | — |
| **Overall** | **100** | — |

## Findings

No new findings. No open or disputed Astra findings entered the round. The 17 earlier findings, astra-r1-01 through astra-r1-15 and astra-r2-01 through astra-r2-02, remain fixed.

**[batch-opus-r1-06](../batch/opus-r1.md) · Minor · previously −3 on batch diversity.** Fixed for the Exam 2 contribution. The batch reviewer owns formal closure. I compared the old and current Q54 stimulus, options, explanation and fingerprint with Exam 1 FRQ D and Exam 5 Q30. Previously .23 hit an allow before the inserted deny. Now the new deny comes before both allowances and successfully blocks TCP from .24. It never matches UDP. The only permitted choice reaches a later allowance, inside its range. Exam 1 still has a broad permit hiding a host denial. Exam 5 now asks which denial is redundant under a wider two-way denial. The original repeated decision is gone.

## Coverage

### Changed item and cross-exam comparisons

I followed ROOM-CLEAN and checked the wall log. The clean framework, scope, format and calibration files match certified commit `13f1685`. I used the calibration profile as an estimate. The current inventory has earlier Astra full solves at matching hashes for 59 MCQs and the FRQ. Q54 alone needed a new solve.

**C1–C3.** The booklet, answer key p. 2, CSV, record and blueprint slot agree. The independent trace above also matches `firewall.packet-allowed`. Taught EK 3.4.B.2 supplies first-match order, needed to dismiss A and B despite later permits. Skill 2.C asks what the protection changes. The student judges the actual effect of the new rule from the six standard network firewall columns. Five rows, intersecting ranges and different protocols on one port support hard application in 86 seconds. The stem and choices total 58 words. No AI output or outside protocol knowledge is needed.

The options are parallel packet descriptions, 36 characters apiece, grouped by protocol with the three UDP sources ascending. The planned C gets no unique wording cue. A follows a later TCP permit, B misses the inclusive earlier denial and D treats a TCP permit as applying to UDP. Each evidence line and misconception tag fits. This is a deterministic result, so `judgment: false` and no runner-up fit. Across all 60 items, only Q7, Q21, Q35, Q42, Q53 and Q57 key the uniquely longest option.

**C4.** I read the avoid list, both generated duplicate and leak reports, the [Opus batch findings](../batch/opus-r1.md) and the affected decision and FRQ comparisons. The avoid list’s Q04 asks for a rule swap that restores access. This original item predicts a packet outcome under a protocol mismatch. Its configuration, direction and scenario agree with the fingerprint. No new collision emerged after removing surface details.

| Comparison | What separates the decisions |
| --- | --- |
| Exam 1 Q33 and S03 | The same outbound question format is close. A single fixed host has one direct service allowance. The student distinguishes direction, port and transport. In Q54 all choices have the same direction and port. Three UDP choices remain after recognizing the mismatch, and two of them are denied at different points. |
| Exam 3 Q15 and FRQ E | Q15 recovers a missing source from disjoint ranges and a default denial. E(i) identifies a reversed direction. E(iii) selects a TCP-only restriction to preserve a required UDP service and explains the effect of ALL. That design decision shares the protocol distinction but cannot identify the surviving source in Q54. |
| Exam 4 Q19, Q38 and FRQ E | There is no 3.4.B item. Connection state, narrowing a source range and repairing the wrong service port each require different evidence. |
| Exam 5 Q30, Q50 and FRQ C | These identify a wholly redundant rule, assign per-source service permissions and reconstruct a missing allowance before default deny. Q54’s new deny actually decides A. |

I also checked the flagged neighbours. Exam 5 Q08 needs the right zone, time and activity. Exam 2 Q06 follows the escort sequence, and Exam 1 Q18 labels one discarded-paper incident. Exam 3 Q40 locates evidence of passive operation, while Exam 2 Q11 asks which equipment can detect and block inline. Exam 1 Q22 and Exam 5 Q39 share a switch mechanism. Q22 asks how it works and Q39 gives the displaced entry and requires deciding what information crosses the network. None gives away an Exam 2 answer.

### Whole exam

I read Section I pp. 1–20 and Section II pp. 1–19 in full, including the shared exhibits, choices, six sources and all prompts. I checked the four figure descriptions, manifest, blueprint, FRQ plan, package, answer sheet p. 1, answer key pp. 1–2 and score worksheet p. 1.

**C5.** The printed and compiled grids match all 60 planned keys and the sheet has 60 rows. There are 15 keys per letter. Units total 6/10/14/14/16 across 24 topics. The skill split is 20/23/17, with AI output at Q31, Q33 and Q56. There are 14 logs, 8 tables or configurations, 10 messages or documents, 4 command outputs, 4 figures and 20 stem-only items. The blueprint labels 20 each for recognition, application and judgment. Difficulty is 14 easy, 32 medium and 14 hard. The first eight have no hard item and the quarters have 3/3/4/4. The 6,196 words include shared evidence once. Estimated work of 3,976 seconds leaves 13 minutes 44 seconds for marking and review within 80 minutes. That margin looks plausible given the shorter recognition items. The estimates have no student trial behind them.

**C5 and C6.** The break is 10 minutes. The 50-minute gateway analysis matches the plan for device, ordered sources, verbs, objectives, skills and 14 points split 2/2/3/3/4. Ten minutes for evidence leaves about 2 minutes 51 seconds per short response. B uses S1’s requirements with S3’s rules and E(iii) combines S1 and S6 for the numeric command. The worksheet gives 70% and 30% to the two sections. R3 and R6 allocations are project assumptions. The unchanged FRQ and its guidelines retain the earlier full solve.

**C7.** I grouped the questions by 60 LOs, 12 task shapes, 12 evidence kinds, 4 directions, 49 scenarios and 177 distinct misconception tags. Only the five sets reuse scenario IDs. I checked their 16 questions independently and together. Q17–19 separate misuse, policy and exposure. Q23–26 separate rate, history, sign-in time and session correlation. Q31–33 use alert gaps, installation settings and physical access. Q39–41 switch stations for exposure, risk and rollout. Q48–50 use labels, read rights and alert policy. Neither the question order nor the responses require a neighbour’s answer. Q1 concerns adding a final denial, Q60 covers boundary placement and Section II B concerns an overbroad source range. S3 states its local evaluation order without providing Q54’s packet verdict. No interchangeable decisions or reliable content-to-letter cues surfaced. The D triple at Q49–51 and B triple at Q57–59 span different tasks.

**C9.** The directions agree with the schedule and section boundary. Reedmarsh Storage, the cold storage annex and the private address block belong to this exam’s registry. The scenarios use fictional identifiers, reserved addresses or domains and introductory defensive evidence. I found no live secrets or outside material. All 60 anchors are `none`. I checked the package recursively. Keys, alignment, explanations and scoring sit under answers, outside the two student sections.

### Presentation

I inspected the three changed pages as full 150 dpi rasters. On Section I p. 19 the five-row table, inclusive ranges, stem and choices stay together above Q55–56. On p. 20 Q57–60 fit above the footer, including the Q58 log continuation and Q59 commands. Explanations p. 14 keeps Q53–56 intact. Q54’s C and all four option notes agree with the record. The headings, labels and numbers read clearly. I saw no clipping, broken characters or production language.

All 63 other page digests match the previous Astra inventory. Visual coverage carries for Section I pp. 1–18, Section II pp. 1–19, answer sheet p. 1, key pp. 1–2, explanations pp. 1–13 and 15, scoring guidelines pp. 1–8 and worksheet p. 1. I did not repeat those visual checks or the unchanged solves.

### Verification

I used the issue #53 light verification scope. There were no published statuses for the candidate. The orchestrator owns the full pre-merge gate. I did not run `make check` or the root fixture release rehearsal.

| Check | Observed result |
| --- | --- |
| Setup, inventory and guard | Python 3.12 setup and root README inventory check passed. The guard first flagged the generated PDFs and page images in the ignored build tree. I moved those files outside the checkout and reran the guard successfully. |
| Five exam READMEs | Validation, verification, complete conformance, complete keys, compile, compile recheck and README recount passed for each exam. Refresh for Exams 2–5 left all files unchanged. All 7 README tests passed. |
| Verification coverage | Exams 1–5 respectively reported 21/39, 14/46, 15/45, 11/49 and 21/39 script-verified/conceptual items. Q54 is among the 14. FRQ check and gate passed, with 2 computed and 12 judgment-only points here. |
| Batch | Blueprint check and five-form complete conformance and keys passed, including the reading-load comparison omitted by single-form runs. Duplicate scan covered 385 items and 70 FRQ parts with zero failing, waived or reported pairs and zero leak candidates. |
| Registry and lint | Registry, safety and style passed. The three option-length warnings belong to fixture fx-verify Q02, Q08 and Q09. |
| Tests | 119 exam-plan and blueprint-freeze tests passed. All 79 Exam 2 evidence and network-decision tests passed. |
| Print | Container render passed all 42 checks. Separate offline qualification and recheck passed on all five forms. SHA-256 checks passed for 74/75/75/77/77 files respectively. The Exam 2 qualified page inventory matched the review build byte for byte. |

## Ledger entry

All six ledgers passed `council check`. The current status shows Astra satisfied with complete coverage and no unresolved findings. Exam 2 awaits Opus and Fable at this hash.

The [hash snapshot](hashes-astra-r7.json) records this build. The round adds Q54 and all 66 page digests to the [Exam 2 ledger](ledger.yaml).

<details>
<summary>Astra round 7</summary>

```yaml
- stage: astra
  reviewer_model: gpt-6.3-astra
  date: '2026-12-20'
  exam_hash: 14efd829c8ab340603d44d198e555722e78e200bce51474915e997317bf12477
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
  - id: exam-2-q54
    hash: 712b4c53adaf179fd360b042e424fed9c0f338ea1ac3aca7639f47abe932edc0
    full_solve: true
  findings: []
  report: reviews/exam-2/astra-r7.md
  pages:
  - document: section-i.pdf
    page: 1
    sha256: da0901f1bc16a019805503129712aaeb6935e94a6b4f33615128534bd69b2a91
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
    sha256: 0560fa213bb2d20e848bb1cef00c9b230eaa28cf4e584800cb24427e28ecfb68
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
    sha256: 0b04b62684e560536041c7603445e36ab9ea07dce5859fe9ee13012fbad7c35a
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
    sha256: f77ca8517113a2c5e0443b40fea865cdd4b34753106c4542048d690425f8554a
  - document: explanations.pdf
    page: 2
    sha256: cda4c310c40e2ea75909923f6aabf41692e919761ace87bb249ff311a761b860
  - document: explanations.pdf
    page: 3
    sha256: 3fe073a004bc1b45410d3e2043711cb955117d80d38f285f7d883630871f0681
  - document: explanations.pdf
    page: 4
    sha256: d6c203a89173722427752af8e115d6c6f489370efa43fed1175ee7be4fd7efb2
  - document: explanations.pdf
    page: 5
    sha256: e580839eb659f31d0258b713bdbff4647d0733733b60232b7e2f78358061f4c8
  - document: explanations.pdf
    page: 6
    sha256: 98ac632a731a6e83660237d509267e3277607999e974ea69c151daf1caa184a7
  - document: explanations.pdf
    page: 7
    sha256: 01281f95e9196735c0be92d41a956f3119b862bede42cf1b2bb17662bbf95706
  - document: explanations.pdf
    page: 8
    sha256: 9616d198efe1bfe0e1aee810f85c9d1a265007216803e2e7ec0937a9d09f38d9
  - document: explanations.pdf
    page: 9
    sha256: b69a67d81566d2facc3425dcb3ffd063ef8d65f538137e16c20e77bc57bc3fce
  - document: explanations.pdf
    page: 10
    sha256: cd1da9d3d52b4214b4e0c616dbb7a7a15e018184e2d1b874d6e6d3350a7fc18c
  - document: explanations.pdf
    page: 11
    sha256: 2ac015409b41567955413dc40cca1294c57bcb0ed4c42700f0e571fea3eb26f5
  - document: explanations.pdf
    page: 12
    sha256: 9e1a3473a42719fa604a97cc5bec3a67080f88489dd5e5626ea36539be6f806a
  - document: explanations.pdf
    page: 13
    sha256: 00ac1c5e03699232a4bcbfd6f4f107eb066cf9ecc501c18ad1b28782f92f1e5b
  - document: explanations.pdf
    page: 14
    sha256: af5cfd3cb774effcc835a5b0005885c25d59322954fac1e7bbd1142910d394af
  - document: explanations.pdf
    page: 15
    sha256: ee3d0dce66ea8d21121d652aeb28877d52ec20379588a8fc70bd975946506608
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
