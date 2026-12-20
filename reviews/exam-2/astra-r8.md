# Practice Exam 2 · Astra round 8

## Header

| Field | Value |
| --- | --- |
| Exam, stage and round | exam-2 · astra · 8 |
| Reviewer and date | gpt-6.3-astra · 2026-12-20 |
| Source | `15fcb26cece1d8c35f75b4bd05b266567597b6cb` · #318 |
| Exam hash | `75e8f707b91ee42ce9ccb98213432d5acf1e4d52bb89a2bf8c13c4f42c02e327` |
| Changed items | exam-2-q02, exam-2-q11, exam-2-q34, exam-2-q59 |
| Changed pages | Section I pp. 1, 12, 20–21 and explanations pp. 1–7, 9, 15. No removals. |
| Whole form | C5, C7 and C9. No unresolved Astra findings entered the round. |

## Solve table

I saved the four answers and their reasoning from the unsealed Section I booklet before opening the records, key, explanations, results, drafter summary or prior reviews. The saved table has SHA-256 `41ac9ccf6fedb920d116e07bae9f183dae0dd4324c025d9aa0ce1dd90b9e1763`. All four choices are unique and match the printed key and CSV.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | exam-2-q02 | e4ff51280a17 | C | C | yes | flawed | astra-r8-01 |
| 11 | exam-2-q11 | 50a4b392447a | D | D | yes | agree | — |
| 34 | exam-2-q34 | 7cada8f9bab2 | C | C | yes | flawed | astra-r8-02, astra-r8-03 |
| 59 | exam-2-q59 | b90ffe851765 | B | B | yes | agree | — |

- **Q2.** The impostor changes the address from .100 to .105. The browser submits the sign-in form to .105. This establishes the counterfeit page as the exposure route. No entry records keystroke capture, copying in transit or password guesses.
- **Q11.** The inline NIPS can detect the attack and discard packets from its source. A outsources enforcement, B detection and C both. The new first sentence explains how the NIPS sees the packets.
- **Q34.** A guide accompanies the Friday tours. The two unstaffed days fall below four regardless of headcount. Replacing all 12 spares costs 12 × $6 = $72, below $100. A counts escorted visits, B prices a load and D uses both the visitor total and load value.
- **Q59.** The three classes start at 777. Removing group and other execute leaves 766. A repeats a completed step. B removes both remaining write permissions to give 744. C leaves 746 with others still able to write. D would restore a permission the owner retains, leaving 766.

### Written response carried under P34

The [round 4 solve](astra-r4.md#written-responses-and-scoring) matches FRQ hash `914727d928bb467b41002e6b2714d140756df405b2a7772c839f955da147e570`. These are the original scores for that response. The FRQ was outside the new solve scope.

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
| 1 · Item correctness | 97 | astra-r8-01 |
| 2 · Framework alignment and calibration | 95 | astra-r8-02 |
| 3 · Distractor quality and answer spotting | 100 | — |
| 4 · Novelty and leakage | 100 | — |
| 5 · Whole-exam construction | 99 | astra-r8-03 |
| 6 · FRQ and scoring guidelines | 100 | — |
| 7 · Diversity inside the exam | 100 | — |
| 8 · Presentation | 100 | — |
| 9 · Other findings | 100 | — |
| **Overall** | **95** | Minimum at C2 |

## Findings

The 17 prior Astra findings remain fixed (astra-r1-01 through astra-r1-15 and astra-r2-01 through astra-r2-02). In particular, Q2 no longer uses the ambiguous abbreviation from astra-r1-01.

### astra-r8-01 · C1 · minor · −3 · open

**Q2 treats missing evidence as proof that two alternatives are impossible.** I checked [q02.yaml](../../exams/exam-2/items/q02.yaml#L56), especially evidence B and D, the explanation and review note, against Section I p. 1 and explanations p. 1. Rule 6.5 assigns factual errors in the explanation to C1. The same claims in the option notes are counted here once under P15.

“Guessing would show repeated attempts” and D’s claim of prior knowledge overstate row 4. An initial guess can succeed. EK 4.4.D.1 treats repeated failures as a possible indicator. Also, B and the final sentence require copied traffic to be on its way to the real site. EK 3.1.A.2 concerns copying data in transit regardless of its destination. Neither error changes the positive evidence for C in rows 2–3.

A candidate replacement for both explanations is “The records show where the browser submitted the form. They show no observation of traffic in transit and no series of failed sign-ins. The later success is consistent with reuse of a captured password.” Align the two option notes and review note with that distinction.

### astra-r8-02 · C2 · major · −5 · open

**Q34 never requires the fact in its sole EK.** I checked [q34.yaml](../../exams/exam-2/items/q34.yaml#L14), Section I p. 12, explanations p. 9, slot 34 and [EK 2.2.C.4](../../specs/framework/unit-2.yaml#L397) against rule 2.4.

The EK combines unlikely exploitation and low asset value into **low physical risk**. The stem supplies that combination outright. More importantly, covering the entire sentence “An entry is low risk when both ratings are low” still leaves C as the only choice. The two local cutoffs decide the two component labels, and none of the four entries asks for an overall risk classification. A student who assigned the wrong overall risk to the correct two ratings would receive full credit.

Keep the exposure and cost facts. Leave the overall classification to the student and include competing entries with the same correct observations but different overall ratings. That would retain the 1.D documentation decision and make the indexed inference necessary.

### astra-r8-03 · C5 · minor · −1 · open

**The length of Q34 puts pressure on its time allowance and the form’s reading target.** I counted the [stem and choices](../../exams/exam-2/items/q34.yaml#L14) on Section I p. 12 using the repository’s whitespace convention and checked `est_seconds`, the other 59 items, the [R6 target](../../blueprints/README.md#L73) and the calibration profile. This concerns reading and pacing under rules 2.12 and 6.7, independently of the missing risk decision.

Q34 doubled from 106 to 212 words. The next longest item has 141. The form now averages 4,631 / 60 = 77.18 words for prompts and choices, above the 45–75 aim. At an illustrative 150 words per minute, reading Q34 once takes about 85 seconds against 78 estimated, before checking the two conditions. The repeated option clauses help scanning, and the full form still fits the total budget. This is a small calibration issue. Condense the repeated reasons and background, then recount and retime the revised item.

## Coverage

I followed ROOM-CLEAN. The framework, skills, scope, format and calibration files match the wall log’s certified revision `13f1685`. The profile is an estimate. I used no outside comparison material. I checked the earlier Astra coverage by item hash. The other 56 questions and the FRQ retain full solves. I did not repeat those solves.

### Item evidence and verification

I checked all four records against the booklets, explanations, printed key, alignment and blueprint. Their EK sets, skill letters, stimulus forms, planned keys, fingerprints and identifiers agree with their slots. None involves AI, a judgment tie or a runner-up. The tags describe the actual alternatives.

| Item | Alignment, demand and alternatives |
| --- | --- |
| Q2 | 3.1.A.3 and 1.A link the false name record and submission to the exposure method. Four chronological system log rows and short alphabetic choices support easy application. The later success alone cannot decide the route. |
| Q11 | 3.5.A.3 and 3.A support easy recognition of the inline monitor’s capabilities. The four statements cross independent detection and blocking. No classification of IPS as a control type is required. |
| Q34 | 1.D fits selecting an entry. The medium task requires distinguishing days from people and spares from a load. All four rating pairs are present. See the alignment and pacing findings. |
| Q59 | 5.2.D.5 and .7 with 2.D require applying the symbolic change and recording a remedy. The long listing matches the permissions grammar. The two operations and incomplete group-only remedy suit medium difficulty. |

Q2 and Q11 require interpreting evidence or equipment capabilities. No existing recipe decides Q34’s prose about supervision and replacement value. In particular, `risk.register-completion` expects a register table and interruption findings. I recomputed the cost and both tests independently. The `kind: none` declarations on Q2, Q11 and Q34 fit the available recipes. The seven uniquely longest keys across the form are Q2, 7, 21, 35, 42, 53 and 57. Q2’s C is 24 characters versus 22 for B. The choices are parallel and I found no grammatical cue.

**Q59 hook.** I traced [remaining_change](../../tools/apcy/verify/hooks/permissions.py#L288), the permission helper, printed item parser, runner, [tests](../../tests/test_verify_remaining_change.py) and recipe. The fixed wording identifies the requested policy. The hook takes the starting mode and actual symbolic operation from the terminal. It parses each entry’s classes, assertion, action and permission, checks the assertion on the intermediate mode, applies the proposed edit and checks the resulting owner and reader rights. C’s observation is true but its edit is insufficient. The hook returned `[False, True, False, False]` on this item. Only the runner compares the unique result with the stored key. The tests include a different starting mode where the group-only answer works. I ran no mutation or permutation sweep.

### Novelty, leakage and affected batch cells

I read the avoid list and both generated reports. The duplicate scan covered 385 items and 70 FRQ parts with zero failing, waived or reported pairs and zero leakage candidates. The four original items differ from the avoid cases on address binding, passive detection, foothold risk and conversion to octal. I compared the following actual decisions across the five forms.

| LO | Exam 1 | Exam 2 | Exam 3 | Exam 4 | Exam 5 |
| --- | --- | --- | --- | --- | --- |
| 3.1.A | Q22 switch broadcast sequence | Q2 redirected form submission | Q26 timeout cause | Q58 frame recipient | Q39 report contents exposed |
| 3.5.A | Q11 event correlation | Q11 equipment needed inline | Q40 evidence of passive operation | Q15 source of refusal records | Q46 which alert triggered a block |
| 2.2.C | Q40 open records room | Q34 unstaffed days and spare cost | Q55 display edits and resulting harm | Q51 evidence for high tampering risk | Q47 compare two indirect risks |
| 5.2.D | Q7 two files and group rights | Q59 remaining write rights | Q19 group mode transition | Q2 extended access indicator | Q45 classes allowed to write |

I also checked 5.2.D in the written tasks. Exam 1 C protects queue order, Exam 3 D restores direct launch, Exam 4 C restricts key custody and Exam 5 D addresses missing file access. Exam 2 E uses membership and a numeric 640 requirement for calibration data. Q59 asks about outstanding write access for two classes on a script after execute removal. It gives away no E answer. Q19’s separate keyboard device, Q23’s failure burst, Q25’s timing and Section II C’s exposure report do not supply Q2’s route. Neither Q10’s firing order nor Q33’s live jack decides Q34.

### Whole form and written work

I read Section I pp. 1–21 and Section II pp. 1–19, including all choices, sets, sources and prompts. I checked the figure descriptions, manifest, answer sheet, key, worksheet, compiled package and written plan. The 60 sheet rows, CSV, package, printed key and planned grid agree. Each letter occurs 15 times. The 80-minute section, ten-minute break and 50-minute written section agree with the directions. The worksheet applies 70% and 30% to scores out of 60 and 14. Its 37 and 9 example gives 62.45%.

The R6 design assumptions yield units 6/10/14/14/16 across 24 topics, skills 20/23/17 and AI output at Q31, Q33 and Q56. I counted 14 logs, 8 configurations or tables, 10 messages or documents, 4 terminal outputs, 4 figures and 20 stem-only items. There are 20 planned items per demand level. Easy/medium/hard counts are 14/32/14, with no hard opening item in Q1–8 and 3/3/4/4 hard per quarter. At 6,378 words the form is about 1.9% above the five-form mean of 6,258.8. The 3,997 estimated seconds leave 803 seconds for marking and review. This is a planning judgment without a student trial.

I grouped the items by 60 LOs, 12 task shapes, 12 evidence kinds, four directions, 49 scenarios and 177 distinct misconception tags. Only the five sets share scenario IDs. I checked all 16 set questions alone with their source and together. Q17–19 separate misuse, device policy and exposure. Q23–26 use failure rates, history, timing and session linkage. Q31–33 separate alert testing, switch configuration and physical access. Q39–41 change stations and decisions. Q48–50 distinguish handling, access risk and monitoring. No set relies on an adjacent answer. The triples at Q49–51 and Q57–59 span different work. I found no reliable letter cue by content.

The orchard gateway, six source kinds in order, 14 prompts, verbs, skills and LOs match the plan. The 2/2/3/3/4 allocation is an R3 assumption. B compares S1 with S3, C combines S4 and S5 and E joins S1 and S6. I confirmed the two computed outcomes, rule 3 allowing the tablet and owner/group/other rights of 6/4/0. The written section has about 1,372 source and 451 prompt words. A 13-minute first pass leaves about 2.6 minutes per response including lookbacks. The earlier C6 scoring review carries at the unchanged hash.

### Presentation

I inspected all 13 changed pages as 150 dpi images from the independent PDF qualification. Its page inventory matched the council build byte for byte. The other 54 page digests match Astra round 7. No page was removed.

| Document | Inspected this round | Carried under P33 |
| --- | --- | --- |
| Section I | 1, 12, 20–21 | 2–11, 13–19 |
| Section II | — | 1–19 |
| Answer sheet | — | 1 |
| Answer key | — | 1–2 |
| Explanations | 1–7, 9, 15 | 8, 10–14 |
| Scoring guidelines | — | 1–8 |
| Score worksheet | — | 1 |

Q2’s four wrapped log entries retain their row labels. Q34 fits with all four options on p. 12. Q57–58 end p. 20 cleanly and p. 21 keeps Q59’s listing, command and choices together above Q60. The explanations on pp. 1–7 cover Q1–28 continuously, including the revised Q11 paragraph. Pages 9 and 15 retain the dollar amounts and mode strings. I saw no clipping, broken references, production notes or damaged characters. The factual issue on p. 1 is charged under C1.

### Reproduction and safety

I checked the Exam 2 namespace, including the two documentation addresses in 203.0.113.96/28, the staff subdomain, user and host names and pump.sh. The scenarios are fictional, introductory and defensive. All anchors are `none`. A recursive field check found the key, scoring, explanations and alignment confined to the answers section.

| Check | Result |
| --- | --- |
| Setup and inventory | Python 3.12 setup, root inventory check and clean-room guard passed. I moved generated PDFs outside the checkout for the guard. |
| Exam README | Validation, verification, complete conformance and keys, compile and recheck passed. The recount matched all tables and hashes. Refresh left the README unchanged. All seven README tests passed. |
| Verification | 14 script-verified and 46 conceptual items. FRQ check and gate passed with two computed and 12 judgment-only criteria here. |
| Planning and lint | All five blueprints, complete five-form conformance and keys, registry, safety and style passed. The three length warnings were confined to fx-verify Q2, Q8 and Q9. |
| Print | All 42 render checks passed. Offline qualification and checksum verification passed for 76 files. The root README pilot compile, render and both rechecks passed in the TeX container. |

I followed the 2026-12-20 light verification ruling. Confirmation of verified-content/guard on `15fcb26cece1d8c35f75b4bd05b266567597b6cb` was pending for this review. I used no GitHub API. The #318 drafter summary reports `make -k check` exit 0 at that commit, with 5,039 passed, 29 skipped and guard and council checks passing after moving generated PDFs out of the way. I did not rerun the full suite or the separate fixture release rehearsal.

## Ledger entry

The [hash snapshot](hashes-astra-r8.json) accompanies one new [ledger round](ledger.yaml) with four full solves and all 67 page digests. All six ledgers passed `council check`. The status shows no missing Astra solves or outstanding whole-form checks. Astra remains open with three findings and Overall 95. Opus and Fable have yet to clear the current hash.

<details>
<summary>Astra round 8</summary>

```yaml
- stage: astra
  reviewer_model: gpt-6.3-astra
  date: '2026-12-20'
  exam_hash: 75e8f707b91ee42ce9ccb98213432d5acf1e4d52bb89a2bf8c13c4f42c02e327
  scores:
    '1': 97
    '2': 95
    '3': 100
    '4': 100
    '5': 99
    '6': 100
    '7': 100
    '8': 100
    '9': 100
    overall: 95
  covered_items:
  - id: exam-2-q02
    hash: e4ff51280a170a65744120b557ab4dc0a911eba4ec6fd2f64e8b601f6fb07e63
    full_solve: true
  - id: exam-2-q11
    hash: 50a4b392447a730fc73abae969e802426243f93b625c6dce2ea2b45a5bc447cc
    full_solve: true
  - id: exam-2-q34
    hash: 7cada8f9bab290fe56365745df6e7cf7829dce13c9950705f95dbde189fae7b0
    full_solve: true
  - id: exam-2-q59
    hash: b90ffe851765530ff6f8ba78b980eed3ca3682a35e6cb6cf244fae7e9fd3fd61
    full_solve: true
  findings:
  - id: astra-r8-01
    status: open
    item: exam-2-q02
    criterion: '1'
    summary: Q2 treats a first-attempt success as proof of prior knowledge and limits traffic copying to real-site traffic.
  - id: astra-r8-02
    status: open
    item: exam-2-q34
    criterion: '2'
    summary: Q34 gives both rating rules and never requires the low-risk inference in EK 2.2.C.4.
  - id: astra-r8-03
    status: open
    item: exam-2-q34
    criterion: '5'
    summary: At 212 words Q34 strains its 78-second estimate and contributes to a form average above the reading target.
  report: reviews/exam-2/astra-r8.md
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
    sha256: 0dc33801867ada0eec20ebf997e431620c6e68c95302fec42d0aaec29a932046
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
    sha256: 0f185734be2881423d51c81c6c28790e8f477f72faf487de6d9eb3771358d53a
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
    sha256: 2a61bd10c9bf869d4dfb335f800176824ff29de652aab75538ca8383de5588bd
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
    sha256: 5c6b571d0842a3a5f837544902806092d3a06944e240de8f0126177f1ab3d283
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
