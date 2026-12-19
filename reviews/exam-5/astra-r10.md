# Practice Exam 5 · Astra round 10

Reviewer `gpt-6.3-astra` · 2026-12-20 · #53 · ROOM-CLEAN

Reviewed commit `5f2056730ccfebf9eaddacb1af9fea9f436320bf`

Exam hash `381479eba573324f724ea1560853c2ebba14b08b50c6ab2d97d4e7593b1101a3`

**Changed scope under R16.** After container compilation and rendering, `council next exam-5` named Astra, items exam-5-q03 and exam-5-q08, Section I pages 1 and 3 and explanations pages 1–3. No pages were removed. C5, C7 and C9 cover the whole exam.

## Solve table

I solved from the Astra bundle's Section I booklet and saved the answers and reasoning in `solve-table.yaml` before opening sealed files, item records, blueprints, verification results, reports or the ledger. Both answers match the printed key and the compiled CSV.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 03 | exam-5-q03 | 5c887873db52 | C | C | yes | agree | – |
| 08 | exam-5-q08 | 20ff102091e6 | B | B | yes | agree | – |

- **Q03.** Blocking between subnets confines local reach to the starting group. Any device can be the starting point. Plan 1 exposes at most 8 − 1 = 7 peers. Plan 2 can expose 16 − 1 = 15. A focuses on the two small groups, B counts subnets and D overlooks a start inside the large group.
- **Q08.** The six seconds on either side of 19:07:10 include all three clips. The booth records damage in the lot (A). The lamp records an animal in the yard (D). Only the shed records a person in the closed yard. Switching off breakers cuts power (B). The clip shows no damage to equipment (C).

The other 58 MCQs and the FRQ each have a full Astra solve at their current hash. P34 retains the [round 4 part and subpart scores](astra-r4.md#frq--73d6d47bc6ed) for the unchanged FRQ, 14/14 before and after scoring. Its hash is `73d6d47bc6edef66d63e0ae2e1e34a5ae034b5f4112a6fe2ace470e7b5bb94a1`.

## Scores

| Criterion | Score | Findings lowering score |
|---|---:|---|
| 1 · Item correctness | 100 | – |
| 2 · Framework alignment and calibration | 100 | – |
| 3 · Distractor quality and answer spotting | 100 | – |
| 4 · Novelty and leakage | 100 | – |
| 5 · Whole-exam construction | 100 | – |
| 6 · FRQ and scoring guidelines | 100 | – |
| 7 · Diversity inside the exam | 100 | – |
| 8 · Presentation | 100 | – |
| 9 · Other findings | 100 | – |
| Overall | 100 | – |

## Findings

No open or disputed Astra exam findings carried into round 10. I found no new defect. The following checks do not change another stage's or the batch ledger's dispositions.

- **[batch-astra-r3-01](../batch/astra-r3.md#batch-astra-r3-01--exam-2-dii-and-exam-5-q03) · minor, 2 points · appears fixed.** [Exam 2 D(ii)](../../exams/exam-2/frq.yaml#L747) fixes the sender in the south block. S1 rows 1 and 11 and the `dii-confined` rule require both blocks before the split and just southern peers afterward. Counts are optional. That answer cannot distinguish the two [Q03](../../exams/exam-5/items/q03.yaml) plans. Both already have identical boundary rules, device totals and subnet counts. Only comparing the largest groups resolves the new question. The old same-group immunity distractor is gone. Formal disposition stays open for the next Astra batch round.
- **[fable-r4-01](fable-r4.md#fable-r4-01--q08-presents-a-working-label-as-the-name-of-an-attack) · C2, minor, 1 point · appears fixed.** [Q08](../../exams/exam-5/items/q08.yaml) asks what the clip shows. Its options, evidence and explanation describe the effects in ordinary language. Neither working label appears as a category name. This addresses rule 2.10 and the Unit 2 terminology note. Fable owns formal closure.
- **astra-r8-01 · C4, minor, 2 points · remains fixed.** The former discarded-paper and watched-code decision remains absent, as does the older assisted versus unnoticed entry decision from batch-opus-r1-04. The test fixture is separate from the student form.

## Coverage

### Changed items and cross-exam comparisons

I checked both complete records, the two slots, all eight options and evidence lines, explanations, misconception tags and verification assignments. The framework, skills, scope boundaries, calibration and format match the certified commit `13f168582f370567c35e911fc40006091c6ee1d0`.

**Q03.** EK 3.3.A.2 and skill 2.A support explaining why the layout limits exposure. The diagram supplies actual device counts, so students need no address or mask arithmetic. One maximum per plan suffices for the easy, 48-second slot. Selecting the plan and its reason requires interpreting containment. No figure or outage recipe in the hook catalogue decides that comparison, so `kind: none` fits rule 6.2.

I checked all 3.3.A and 3.3.B decisions in the five forms, including the FRQ prompts and scoring conditions. With names and values stripped away, no other question asks which existing partition minimizes worst-case reach.

| Form | 3.3.A | 3.3.B |
|---|---|---|
| 1 | Q19 identifies a public zone by its services | Q47 groups devices by traffic and login requirements |
| 2 | Q08 recognizes a VLAN on shared switches. D(iii) identifies a controller's range and the addressing method | D(ii) explains how a new boundary changes reach from a fixed sender |
| 3 | Q13 identifies a screened zone by initiation rights | Q33 separates local and remote service availability during a flood |
| 4 | Q04 explains the protection difference between public and internal zones | Q32 applies independent address limits at two ports |
| 5 | Q03 compares the largest group in each layout | Q21 assigns login and device checks to two populations |

**Q08.** EK 2.4.C.2 supplies camera corroboration of the detector alert. The yard closure, person and recorded action distinguish the breach and its kind under skill 3.D. EKs 2.2.B.3 and 2.2.B.5 cover the physical effects. Each numbered row matches the system-log grammar when reconstructed with its prefix. Time, location and interpretation fit the medium, 65-second slot. The only matching camera and finding pair is shed and power being cut.

Exam 2 Q06 also corroborates motion but decides whether an escort was still present using exit and entry order. Exam 1 Q35 tests door duration. Exam 3 Q34 traces a coat across rooms and matches a timed action, while Q35 uses badge-holder awareness. Exam 1 Q18 classifies a trash search and Exam 4 Q31 checks sight lines. Exam 1 Q49 traces lost services from a disconnected strip, Exam 2 Q19 assesses what physical access could reveal and Exam 4 Q33 ranks outage risks. None repeats the closed-yard decision.

**Choices and leakage.** Both slots are original, standalone, free-order and have no AI support. Neither asks for a discretionary preference. Both have `judgment: false` and no runner-up. The plan-and-reason and clip-and-observation choices are parallel. Visible lengths in A–D order are 55/67/66/79 and 69/58/68/58. Only Q26, Q31 and Q49 have uniquely longest keys across the form. I found no grammar cue, copied option set or avoid-list match. Both fingerprints describe the evidence and direction, and each differs from its same-LO MCQ peers in at least two of the three required fields. I read both duplicate and leakage reports, including the empty waiver table. Across 385 items and 70 FRQ parts there were zero failing, waived or reported pairs and zero leak candidates.

### Whole form and FRQ

I read Section I pages 1–21 and Section II pages 1–19 in full, including directions, exhibits, sources and prompts. I checked the two key pages, score worksheet, manifest, blueprint, FRQ plan and item metadata. I compared set members separately against their source and together, then checked both sections for answers supplied elsewhere.

**C5.** Section I has 60 four-choice items in 80 minutes. A 10-minute break precedes one 50-minute device analysis. The worksheet weights the sections 70% and 30% and uses denominators 60 and 14. Each key letter occurs 15 times. The only triple is A at Q29–31. The grid differs from forms 1–4 in 46, 46, 45 and 51 positions.

- All 24 topics occur. Unit counts are 6/10/14/14/16, skill categories 20/22/18 and letters A–D within each category 7/5/4/4, 6/4/7/5 and 6/4/3/5. Q18, Q27, Q32 and Q58 assess AI output.
- The 40 stimulus-backed questions include 14 logs, 9 tables, 8 documents, 5 command outputs and 4 figures. The other 20 are stem-only. Difficulty counts are 15 easy, 29 medium and 16 hard. No hard question occurs in the first eight. The quarters have 4/4/3/5 hard questions.
- At 6,221 words, the form lies within 1% of the five-form mean of 6,212.6. The estimated 4,041 seconds leaves 12 minutes 39 seconds for review. The heavier shared exhibits support several questions each. The Section II plan allows 8 minutes for reading, 35 for responses and 7 for checking. These remain planning estimates under R3/R6. This round included no timed student trial.

**C6.** The stockroom database host, ordered table/log/table/table/table/log sources, verbs, skills, LO assignments and source references match the plan across all 14 subparts. The 4/3/2/3/2 split follows R3. For example, C(i) needs the packet fields in S6 and the ordering in S5, while D(ii) needs S1 requirements and S4 rights. The FRQ checker verified two criteria and classified 12 as judgment-only. The retained full solve covers scoring and alternatives. No FRQ part reopened.

**C7.** I grouped the MCQs by LO, task shape, evidence, direction, scenario and misconception and compared each group with the key sequence and overlapping FRQ work. The form has 60 distinct MCQ LOs, 14 task shapes, 11 evidence kinds, four directions, 49 scenarios and 180 distinct error tags. The repeated scenarios are the five sets. The consecutive comparisons at Q9–11 concern impact, motive and service exposure. The three consecutive A keys span a reporting limit, rule coverage and a counting condition. I found no reliable answer pattern or interchangeable task.

| Set | Decisions checked independently |
|---|---|
| Q18–20 | Qualified review of a receipt change, evidence of browser reliance, release testing |
| Q26–28 | Peer present at isolation, interpretation of an alert, stability of a clean sample |
| Q35–38 | Submitted details, enrollment controls, account privileges, time pressure |
| Q43–45 | Change interval, reporting delay, authorized writer class |
| Q49–51 | Device type and access risk, service restrictions, detector capacity |

Q03 gives no starting device or path to a critical asset. Q09 concerns the consequences of opening a path and Q26 requires reconstructing membership at a particular instant. Neither supplies the worst-case comparison. Q01, Q02 and Q16 use badge travel, direct observation and guard visibility respectively. None supplies Q08's camera finding. The FRQ introduces a replacement configuration for the earlier parts counter host. Its stockroom sources disclose neither changed answer.

### C8 · Rendered pages

The container render passed with zero failures. I inspected these five complete pages as 150 dpi Poppler images. The independent qualification build reproduced the 68-row page inventory byte for byte.

| Document | Pages inspected | Result |
|---|---|---|
| Section I | 1 | Two rows of three labeled boxes each show 24 devices. The labels read 8/8/8 and 4/4/16. Two dashed dividers per row match the blocked-traffic legend. The [SVG](../../exams/exam-5/figures/q03-subnets.svg), item alt text and printed diagram convey the same limits. All choices fit below the figure. |
| Section I | 3 | The three numbered log rows, clock values, zones, actions and all choices fit. The adjacent key-pair question and risk figure remain distinct and legible. |
| Explanations | 1–3 | Q01–03, Q04–06 and Q07–10 respectively. Numbers, keys, explanations and option evidence stay together and clear of the footers. Q03 gives 7 and 15 peers. Q08 explains the zone, person and effect. No clipping or production text. |

The unchanged 63 pages retain earlier inspection under P33. These are Section I page 2 and pages 4–21, Section II 1–19, answer sheet 1, key 1–2, explanations 4–16, scoring guidelines 1–8 and worksheet 1.

### C9 · Engineering and reproduction

I checked the student-facing package fields, directions, registry and safety results, figure and log content and calibration anchors. Keys, explanations, scoring rules and alignment are separate from the student sections. The scenarios use fictional organizations and inert evidence. The review found no unsafe detail or unregistered identifier.

I reviewed the `tools`, `tests` and `docs` diff from `629203c9afbd86b71c25b00826afc79d84260fbb` to the reviewed commit. The closed-zone stem parser and action mapping in [the hook](../../tools/apcy/verify/hooks/access.py) match the printed question and guide. It still checks the zone, inclusive time window, person, distinct cameras and option pairs. The discarded-papers fixture keeps the two established names under the revised stem. The access tests cover time boundaries, conflicting clips, swapped actions, missing matches and rejection of the old wording. The plan test and freeze hashes track Q03. I found no regression.

- Ran `make setup`, blueprint check, guard, registry check, safety and style lint, FRQ check and FRQ gate. All passed. The initial guard run flagged my generated PDFs and PNGs. It passed after moving those outputs outside the checkout. The three style warnings were confined to fx-verify fixtures.
- All five forms passed validation, verification, complete key and blueprint checks, compilation and compile checks. Verified/conceptual counts were 21/39, 14/46, 15/45, 11/49 and 21/39. Both five-form checks passed together, including reading-load and grid comparisons. The README statistics matched the sources and refreshing the documented tables left no diff. The five PDF qualification runs verified 74, 75, 75, 77 and 77 checksums respectively.
- The five requested access, distinctness, evidence and verifier suites passed 268 tests. Plans and freeze passed 120 and exam READMEs passed seven.
- Root inventory, pilot compile and render and both pilot checks passed. I used the offline Debian TeX container for proofs. Local fixture release build and check each verified 173 ZIP members, 172 PDFs and five exam hashes. Nothing was published.
- Under the issue #53 light verification instructions I omitted `make check` and extra mutation sweeps. There were no published statuses supplied for this commit. The orchestrator runs the full pre-merge gate.

## Ledger entry

One Astra round records the two new full solves and all 68 current page hashes in [the ledger](ledger.yaml). The [hashes file](hashes-astra-r10.json) is an exact copy of the build output. All six ledgers passed `council check`. Astra is satisfied with no missing items or unresolved findings. Exam 5 still awaits Opus and Fable at this hash. Opus is next.

```yaml
- stage: astra
  reviewer_model: gpt-6.3-astra
  date: '2026-12-20'
  exam_hash: 381479eba573324f724ea1560853c2ebba14b08b50c6ab2d97d4e7593b1101a3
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
  - id: exam-5-q03
    hash: 5c887873db5268b7fe9fef2b3cd1f7e926d92554ec3560b67e13b065f942a2cc
    full_solve: true
  - id: exam-5-q08
    hash: 20ff102091e69d494e95d2f44afb2d859383de15dd5a0d593f33f8fbd01e3df3
    full_solve: true
  findings: []
  report: reviews/exam-5/astra-r10.md
  pages:
  - document: section-i.pdf
    page: 1
    sha256: d6a55bc137e573ec89126a8913e3ab764f8ab825ac05611d1c1525d12f4f79c5
  - document: section-i.pdf
    page: 2
    sha256: 1df6dcdff52499aced872866ec814699126845c085563bafa91a695011c73664
  - document: section-i.pdf
    page: 3
    sha256: 6b5a8b590c04311cf5187933b01b0e1d1d04de99d674c8a1283b3fa9bfb8de8c
  - document: section-i.pdf
    page: 4
    sha256: 933c566fe553ee50a50631223549dc5a4239e0c27968f042be7d92cb86dbe56f
  - document: section-i.pdf
    page: 5
    sha256: ebe3b6581686a47972087b3b6fe06ce46de780578b54298b5c10eb7763605d6d
  - document: section-i.pdf
    page: 6
    sha256: 5df0153328f2f34565d0b86ef37e211bebf7d3cce209660ab476e0cfef8ded39
  - document: section-i.pdf
    page: 7
    sha256: f6e942d57ef5b69882baec68e7cb873cf4ad67c4a58682e4ae13456071fa0837
  - document: section-i.pdf
    page: 8
    sha256: ec0ef6c93eb7181828b6d21864ff3f3e8c4a04a296c0474f8eb1ddcfbc2d6564
  - document: section-i.pdf
    page: 9
    sha256: 49418f99e9d1e97c4efa05ba3deb1271d2679497b5d8eb6d19dedcb09b473d46
  - document: section-i.pdf
    page: 10
    sha256: 04209378fba5da61c2c0e6523a735170036d6895a0cfb596fce710da6e9d2339
  - document: section-i.pdf
    page: 11
    sha256: aa783b266e33ac979a13576e4986133d82c49ad5d261fc02e618c34121151045
  - document: section-i.pdf
    page: 12
    sha256: ccdc3e5021893f5555cee9f4eb066b002d329085d464c62ad9f2dfeea627fff2
  - document: section-i.pdf
    page: 13
    sha256: 8d4f4c30fa53497e3e13e0586022141afbb2e653634c9900a7863566949a85e7
  - document: section-i.pdf
    page: 14
    sha256: 76bd044062e8e381b6b54c91d79fd76c91aca07f3a38a2479d318e794a27b69e
  - document: section-i.pdf
    page: 15
    sha256: f828c68ae79fd4e3dccdcd44b99cc283a52d7d7e958d8de1f39f7a95f03bd1c1
  - document: section-i.pdf
    page: 16
    sha256: c5679533a30592901b50133dcdf56104c0ddbfb73ec54e952237bd8a58d8f33d
  - document: section-i.pdf
    page: 17
    sha256: 10d3a5447ec6a3e4c384eccf98f02efec94fa38b2ffdb1d1ec4f315ca541da7e
  - document: section-i.pdf
    page: 18
    sha256: ad0cfc764a4fd611e5659837b7fef8ec314a35cf425391f8dcc951ebb9d7550d
  - document: section-i.pdf
    page: 19
    sha256: 0a6a7ffcbb52e8aa22f2b526411892cb489934664fa7d6c72986a8d15950c9dc
  - document: section-i.pdf
    page: 20
    sha256: 0a107e7f8e8602103be4d5f55cbc06163900d110c510e746cb35eff5a257a802
  - document: section-i.pdf
    page: 21
    sha256: f3b390f7d1f212dcecaf14c6f28f40fda8a33feccb99dbff7b7a8fe849154c23
  - document: section-ii.pdf
    page: 1
    sha256: 0b89628abeb34c30a711f8fbafbf3d0b778624cec64d3400a60544b7070ec2a6
  - document: section-ii.pdf
    page: 2
    sha256: 73f3b5847b4fdc6baee4a051c06dab3bc8aaf37ebae3c0906718850ee8ab580e
  - document: section-ii.pdf
    page: 3
    sha256: de1433d6f66a512661015c4a09f6e67d3adc3a5fcb84f66f2c821d1acd438fbd
  - document: section-ii.pdf
    page: 4
    sha256: 778db60197a2499a8219b7e94135735ea754e24d256bbd678c7003758b9aef60
  - document: section-ii.pdf
    page: 5
    sha256: 9abb993b3dacc1aaa43bbec49ef9a9f2959a201d04509a9bbfcd2b09c853bba0
  - document: section-ii.pdf
    page: 6
    sha256: d34f6d95731fa4b2973a544e63222bf0dafaaba8d3ebda6fefb2ef9a200abe50
  - document: section-ii.pdf
    page: 7
    sha256: 78f7d77d1f4a4bce27b49239896c257e134ff3a223b5454d791a9bc148ca5633
  - document: section-ii.pdf
    page: 8
    sha256: 4f43b9af451c914469877b5bc7fba36d7039dfa9506ffc2830052f52a58547e7
  - document: section-ii.pdf
    page: 9
    sha256: fc96a04e17ac4d731d7d8e80c40fe4b65cf8410adb3fe634eaa3fd82c63eec05
  - document: section-ii.pdf
    page: 10
    sha256: 79a8d0d0d4af6a97a47672387a44980b454fdd1f39522cc2cc51d05e467c986c
  - document: section-ii.pdf
    page: 11
    sha256: 53393f98930f27ef9399ec3a613050de1fbc7a5e1aa8d3ede6e3f10f372cdb13
  - document: section-ii.pdf
    page: 12
    sha256: ee7722d30cfa2ce20483a4e2a6bd364c72e31dbef34f9c6eda1e69823f4ab776
  - document: section-ii.pdf
    page: 13
    sha256: 139dd91f85ab7188e9cf5f5232590f4b04286f39d72035f27a1379cfd1c8bd12
  - document: section-ii.pdf
    page: 14
    sha256: dae77c29975ce67334440ef83fcbcfe067979e6eafc5e30d528501db4dd8f5ad
  - document: section-ii.pdf
    page: 15
    sha256: 2f489f8854a1d17b05252fc574de51f5f9a0d1b9c1c9aad844387e08cf7f9af7
  - document: section-ii.pdf
    page: 16
    sha256: 53c7a85e1efbc176deac9739b94320cd46d7fa5e03d9ab535a77ced9c1c99f0c
  - document: section-ii.pdf
    page: 17
    sha256: e5e2294312d16f3abeeba299b47accbbcd19947e5771532563999390317f68b1
  - document: section-ii.pdf
    page: 18
    sha256: bf0f5e33940454cc975beea38a61308d1d2a761c9ccb9c05e74ad897d1bfac06
  - document: section-ii.pdf
    page: 19
    sha256: 0a1c30355fdf4270d8f4bcf9d1635e1c68f511aa876ef7fe450f9d622e9f7ac4
  - document: answer-sheet.pdf
    page: 1
    sha256: 8bc925905be966d20d5039c0fd903eb8a54534a04afc1d16b94e523cdff2721b
  - document: answer-key.pdf
    page: 1
    sha256: 95233182660cd7a82fe81115da18a31192f45ee42c7202ab4fc3fa668c629720
  - document: answer-key.pdf
    page: 2
    sha256: d2a6c957f14ffc277a1373e2e97e284de483cc8b5521f41b69866b278cc2d383
  - document: explanations.pdf
    page: 1
    sha256: 3a7b8f29f931b0e30067a8098866dd30a4974cc8eed2609426053144fbd6a470
  - document: explanations.pdf
    page: 2
    sha256: 68aa4519e77470f051d42b953cf7fcccfa71930d18cd70a27fa0feb5c07d4479
  - document: explanations.pdf
    page: 3
    sha256: 31ce5d905a6d1cc4863869eef52f6c4a07effaba859f31d73bfb36fa85b688bf
  - document: explanations.pdf
    page: 4
    sha256: 18ba8f9e976b589dc141d01d21524a3be6ff37d4523f279cff1b651fe8664c26
  - document: explanations.pdf
    page: 5
    sha256: b0adad48453fa7f8a99d1f0748c822c0b6ca114d89511feaff76b4e99581d6ae
  - document: explanations.pdf
    page: 6
    sha256: 7f6ebbadab0139e451f5e8f37b065f1bfdc66862e1174f72d5aeef9a5f78b46f
  - document: explanations.pdf
    page: 7
    sha256: 47e97685ecdb85f74dd2b08aaf992b83cff09a177d0b05569f842f41db976486
  - document: explanations.pdf
    page: 8
    sha256: af4d13c2f5297d2b197a51a8096e56897e69dd3c42dfdb98294db15fbcac577a
  - document: explanations.pdf
    page: 9
    sha256: 91e77c1c55ca436c0762ee6c41426288173adf4013a802336d74d3aa5210b267
  - document: explanations.pdf
    page: 10
    sha256: 05858aca5a3e20939db7093e4ccc3021073c2e4f96696a9e7ad52ebeb3a42a87
  - document: explanations.pdf
    page: 11
    sha256: 4a00673576de0c4bae0e71a7c7de0c3beeca23f2a6e8daa8c364c4c1b7039c1c
  - document: explanations.pdf
    page: 12
    sha256: 76ecfd818d4274bce7d288385d3fe9a6eace81c39ad7ef4c5f11668e5b45ec78
  - document: explanations.pdf
    page: 13
    sha256: 6fd2e05c1d0510e06962e543ff56192ff70f2efa4947cb2e28ff6a9463dac6d0
  - document: explanations.pdf
    page: 14
    sha256: 8a31518caed138007b96e8ea7cd3bf0df33fd2c2011e51ad9f59ee7665e4b08c
  - document: explanations.pdf
    page: 15
    sha256: c26034c8ca5500a1c018789070b469b2d59efa13471f1bff87e4e373a7fb95bd
  - document: explanations.pdf
    page: 16
    sha256: 2fe840b27ad9d49ca4a5df2ee1c24c276621b03cfc8df31bb70ba52e2bf03122
  - document: scoring-guidelines.pdf
    page: 1
    sha256: 1fc6a5bc2569b3f7fa910b458572005c0c5254d522713cc7524313dbd62a8dbd
  - document: scoring-guidelines.pdf
    page: 2
    sha256: a03eef047565658e40d6c19abc2bcf213a5e23885ea9bc550f4775d69551e89c
  - document: scoring-guidelines.pdf
    page: 3
    sha256: 230d25e17e49368eacd5030e32fd6245d8a91e284b1a6980dc732d62ba19a8a6
  - document: scoring-guidelines.pdf
    page: 4
    sha256: e533ebe4f28d2d4a2996e289d7daa5d4fd71ff6c9c0815fbbdde09f7d7cc2e9f
  - document: scoring-guidelines.pdf
    page: 5
    sha256: f3a689d5b1790fb236caa75d3839d155873f580478e23f1d8f4326875efdf2c2
  - document: scoring-guidelines.pdf
    page: 6
    sha256: 7c680ed84fe293b0ab17757b5dda88f5cda2c30c5ebcd78612d68ab6263ec13b
  - document: scoring-guidelines.pdf
    page: 7
    sha256: 3669061f9966c315b88d30c94a093c2674160eeb751e2cae002d47ade6e4df21
  - document: scoring-guidelines.pdf
    page: 8
    sha256: 3d2010873f632782baf66b39dcb6b8671f52d79c91df77b774903218a945a72d
  - document: score-worksheet.pdf
    page: 1
    sha256: 0a14ed7ef58cb87efd538b36da4955c63ab0d39c0236bd699cd287da7c162de8
```
