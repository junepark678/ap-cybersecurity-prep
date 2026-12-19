# Practice Exam 2 · Astra round 6

## Header

| Field | Value |
| --- | --- |
| Exam and stage | exam-2 · astra · round 6 |
| Reviewer | gpt-6.3-astra |
| Date | 2026-12-20 |
| Reviewed commit | `488b6d57f7c4b73af83aa2b164b65a885759e3cc` |
| exam_hash | `2b7f15794d9012e05d16890c027bb057a6ae11fe26d55c263e34dcdeff50e8c4` |
| Scope | Changed item exam-2-q60 and explanations.pdf p. 15. No pages removed. C5, C7 and C9 cover the whole exam. |

## Solve table

I saved my choice and reasoning from Section I p. 20 before opening the key, explanations, records, verification output or prior reviews. The saved bundle solve table has SHA-256 `aa022375d427b182ac89f0933f4cf509c65d824e4548f71ac88975b40ff069bb`.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 60 | exam-2-q60 | d445526bfe80 | D | D | yes | agree | — |

D covers both independent internet entrances. A covers the wired line, but incoming radio traffic reaches the well house before it can cross the private cable. B leaves the barn exposed during wired service. C puts both firewalls on internal links. The switch to backup makes the second entrance decisive.

### Unchanged written response

The [round 4 solve](astra-r4.md) carries under P34 at FRQ hash `914727d928bb467b41002e6b2714d140756df405b2a7772c839f955da147e570`. These are that solve's points before and after applying the guidelines.

| Part | Evidence or task | Before | After |
| --- | --- | --- | --- |
| A(i) | Extent of zone 41 loss | 1/1 | 1/1 |
| A(ii) | Radio test in the north block | 1/1 | 1/1 |
| **A** | | **2/2** | **2/2** |
| B(i) | Tablet verdict under rule 3 | 1/1 | 1/1 |
| B(ii) | Maintenance range for the console | 1/1 | 1/1 |
| **B** | | **2/2** | **2/2** |
| C(i) | Compare exposed credentials and sign-ins | 1/1 | 1/1 |
| C(ii) | Accepted session from an unusual address | 1/1 | 1/1 |
| C(iii) | Additional token check | 1/1 | 1/1 |
| **C** | | **3/3** | **3/3** |
| D(i) | Encryption and wireless admission | 1/1 | 1/1 |
| D(ii) | Reach after separating blocks | 1/1 | 1/1 |
| D(iii) | Pump control network | 1/1 | 1/1 |
| **D** | | **3/3** | **3/3** |
| E(i) | Technician's group access | 1/1 | 1/1 |
| E(ii) | Relief worker's view rights | 1/1 | 1/1 |
| E(iii) | Set numeric file mode | 1/1 | 1/1 |
| E(iv) | Owner access after the change | 1/1 | 1/1 |
| **E** | | **4/4** | **4/4** |
| **Total** | | **14/14** | **14/14** |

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

No new findings. Astra entered the round with no open or disputed findings. All 17 previous Astra findings retain fixed status.

The change addresses the concern in `opus-r3-01` under C3, rule 6.1. I compared Q60 in the booklet, `items/q60.yaml` field `option_evidence.A` and explanations p. 15. Under A, a filter on the private cable could still inspect traffic continuing toward the barn. The revised sentence limits the claim to the exposed well house during backup. That is sufficient to reject A. Opus owns the formal status of its finding.

## Coverage

### Changed item and carried solves

I checked the clean-room wall log and verified that the framework, scope, calibration and exam format files match certified commit `13f1685`. The calibration profile supplies estimates only. I compared the 61 item and FRQ hashes with the earlier Astra solves. Only Q60 needed a fresh solve. The 59 other MCQs and the FRQ carry at matching hashes.

- **C1 and C2.** The printed key on p. 2, compiled key, explanation and slot 60 all agree. Taught EK 3.4.C.3 supplies the test for public ingress and egress. Skill 2.B requires choosing safeguards that jointly cover both paths. The prose gives the two entrances and two internal links. A medium, 62-second judgment with no AI or exhibit is credible. No hook decides placement from this prose. The route hook requires a diagram with specified merge points and existing firewalls.
- **C3.** All four freely ordered noun pairs fit the stem. The three distractors respectively substitute a cable for the backup filter, omit the ordinary line or protect only internal paths. The tags and all four evidence lines match. A is a plausible runner-up because it covers normal service and interbuilding traffic. The key appears in its planned position without a grammatical cue. Q7, Q21, Q35, Q42, Q53 and Q57 are the six uniquely longest keys across 60 items.
- **C4.** I read both generated reports, checked the avoid list and compared the three 3.4.C decisions. Q60 selects both public boundaries from prose. Exam 3 Q58 assigns independent segment controls and the strictest policy from a diagram. Exam 5 Q12 traces a bypass at a route merge. The avoid list's firewall task concerns rule precedence. The choice of a remedy from scenario facts matches Q60’s recorded fingerprint. The other two firewall MCQs here concern rule placement and a packet verdict. Q22 concerns a stolen laptop. Section II uses a different orchard with a sensor radio and local gateway rules. Neither section gives away the placement answer.

### Whole exam

I read Section I pp. 1–20 and Section II pp. 1–19 in full, including choices, shared sources, the six gateway sources and all prompts. I also checked the four figure descriptions, manifest, blueprint, answer sheet p. 1, key pp. 1–2, worksheet p. 1 and package fields.

- **C5.** The sheet has 60 rows and all printed keys match the records. Each letter occurs 15 times. Unit totals are 6/10/14/14/16 over 24 topics. Skill categories total 20/23/17. Q31, Q33 and Q56 use AI output. There are 14 logs, 8 tables or configurations, 10 messages or documents, 4 command outputs, 4 figures and 20 stem-only questions. Difficulty totals 14 easy, 32 medium and 14 hard. No hard item appears in the first eight. The four quarters contain 3, 3, 4 and 4 hard items respectively. The 6,186 words and 3,976 estimated seconds leave 13 minutes 44 seconds of the 80 minutes for marking and review.
- **C5 and C6.** A ten-minute break leads to one 50-minute analysis. The gateway, six source types in order, verbs, skills, objectives and 2/2/3/3/4 allocation match the plan. B combines S1 policy with S3 rules. E(iii) asks for a numeric command using S1 and S6. Ten minutes to read leaves just under three minutes per point, plausible for these short responses. The worksheet weights are 70% and 30%. The project identifies R3 and R6 allocations as assumptions. C6 retains full coverage from the unchanged solve.
- **C7.** Grouping by LO, task shape, evidence kind, direction, scenario and misconception yielded 60 objectives, 12 shapes, 12 evidence kinds, 4 directions, 49 scenarios and 177 distinct tags. I checked the five sets independently and together. Q17–19 separate access misuse, policy and physical exposure. Q23–26 use different log facts for rate, history, time and session linkage. Q31–33 distinguish alert coverage, port settings and risk. Q39–41 change station and task. Q48–50 use classification, permissions and monitoring. No shared answer is required. The two triples of identical keys span distinct work at Q49–51 and Q57–59. I found no reliable content cue or interchangeable decision.
- **C9.** The registered orchard buildings belong to this exam alone. Private and documentation addresses, reserved domains and inert records keep the tasks fictional and defensive. The 60 calibration anchors are `none`. The compiled questions and prompts contain no answer, scoring or alignment fields. The student directions and worksheet separate sitting from scoring.

### Presentation

I inspected the full 150 dpi raster of explanations.pdf p. 15. The Q57–60 blocks, answer letters and option labels remain aligned. The new A sentence wraps onto a second line within Q60, with room for B–D and the footer. It agrees with the record. I found no clipping, production notes or broken characters.

The 65 other pages match round 5 by document, page and digest. Visual coverage carries for Section I 1–20, Section II 1–19, answer sheet 1, answer key 1–2, explanations 1–14, scoring guidelines 1–8 and worksheet 1. No page was removed. I did not repeat those visual inspections or the unchanged solves.

### Checks

| Check | Result |
| --- | --- |
| Light verification | verified-content/guard published on 488b6d57f7c4b73af83aa2b164b65a885759e3cc. I used these statuses for the suite and guard under step 4a. I ran setup for Python 3.12 and did not run `make check`. |
| Exam and bank | Validation passed with the required exam path. Verification reported 14 script-verified and 46 conceptual MCQs, including Q60 among the latter. Blueprint check, complete conformance and keys passed for this form and across all five. FRQ check and gate passed with two computed and twelve judgment-only points here. |
| Duplicate and leak checks | I read both reports from the scan of 385 items and 70 FRQ parts. Zero failing, waived or reported pairs and zero leak candidates. |
| Records | Compile and recheck passed. The exam README recount and refresh left the file unchanged. All seven README tests passed. Registry, safety and style passed. The three length warnings belong to fx-verify Q02, Q08 and Q09. |
| Exam print | All 42 render checks passed. Independent container qualification and recheck passed with 75 matching checksums and the same page inventory. |
| Root README | Inventory matched 5 guides, 85 topic items, 24 topic and 100 generated worksheets, 300 exam MCQs, 5 FRQs, 5 print manifests and an empty catalogue. Pilot compile, render and both rechecks passed. |
| Fixture rehearsal | The offline Podman runs for fx-full and study passed, as did 12 scanner and 9 study PDF tests. Release build and check verified 173 ZIP members with 35 exam PDFs, 136 study PDFs and one combined key. Nothing was published. |
| Council | All five ledgers passed. Astra is satisfied with full coverage and no open findings. Exam 2 still awaits Opus and Fable. |

## Ledger entry

The [hash snapshot](hashes-astra-r6.json) covers the current build. The new round adds one solve and records all 66 page hashes.

<details>
<summary>Astra round 6</summary>

```yaml
- stage: astra
  reviewer_model: gpt-6.3-astra
  date: '2026-12-20'
  exam_hash: 2b7f15794d9012e05d16890c027bb057a6ae11fe26d55c263e34dcdeff50e8c4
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
  - id: exam-2-q60
    hash: d445526bfe80094a734b18e3d3807794d54ea7f5617bafbb86e0eb94c4a00f91
    full_solve: true
  findings: []
  report: reviews/exam-2/astra-r6.md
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
    sha256: e7627a89361e1cd87562ea393d020e319445400c7860a20fc5e7ff0a3912eb49
  - document: section-i.pdf
    page: 20
    sha256: fc40fb2dbef384f852792798e00de29ed2e9104524625fbf5508e4ad221314b9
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
    sha256: 94f9615c17cd7369dbcbcc925e77422e4011344ba0857737b7d95172195bc797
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
