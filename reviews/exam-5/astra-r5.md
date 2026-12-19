# Practice Exam 5 · Astra round 5

Reviewer `gpt-6.3-astra` · 2026-12-20 · issue #52

Commit `77497c8e52c80b8a7065626b8132086e930ee6fe`

Exam hash `535cc9133b3ff28a26646e3ff1caa1349c6ab244c3eac8244df186982e999332`

**Changed scope.** The build and council inventory identify exam-5-q43, exam-5-q44 and exam-5-q45, all members of exam-5-s04. Section I page 16 and Explanations page 12 changed. No pages were removed. C5, C7 and C9 cover the full form.

## Solve table

I solved the three questions on Section I page 16 and saved my answers and reasons in the bundle's `solve-table.yaml` before opening the key, records or prior reviews. The answer key on page 2 and the three computed hooks agree with the saved answers.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 43 | exam-5-q43 | d07f92677ff0 | C | C | yes | agree | - |
| 44 | exam-5-q44 | 9f3e0be4342a | C | C | yes | agree | - |
| 45 | exam-5-q45 | a969261769d9 | B | B | yes | agree | - |

- **Q43.** Both files match at 08:20, ruling out A. The 08:30 change to binmap.txt has the approved prefix, ruling out B. The first unapproved mismatch for orders.csv is at 08:45. The 09:00 reading repeats it, so D starts too late. The evidence supports possible tampering after 08:20 and by 08:45.
- **Q44.** The 09:00 measurement precedes the edit. The 09:05 edit triggers no check. The next scheduled report at 10:00 misses the 09:20 deadline by 40 minutes. D is the closest alternative because it measures the 55 minutes from the edit.
- **Q45.** Removing the file type leaves `r--`, `rw-`, `---`. Only the group triplet contains a write bit. A and D put it in the wrong position. C would give the owner a write bit that the first triplet lacks. The roster does not alter the class bits.

The other 57 MCQs and the FRQ retain full Astra solves at their current hashes under P34. The FRQ hash remains `73d6d47bc6ed…`. The part and subpart responses and before/after scores are in [Astra round 4](astra-r4.md#frq--73d6d47bc6ed). No FRQ part entered the new solve scope.

## Scores

| Criterion | Score | Findings lowering score |
|---|---:|---|
| 1 · Item correctness | 100 | - |
| 2 · Framework alignment and calibration | 100 | - |
| 3 · Distractors and answer spotting | 100 | - |
| 4 · Novelty and leakage | 100 | - |
| 5 · Whole-exam construction | 100 | - |
| 6 · FRQ and scoring guidelines | 100 | - |
| 7 · Diversity inside the exam | 100 | - |
| 8 · Presentation | 100 | - |
| 9 · Other findings | 100 | - |
| Overall | 100 | - |

## Findings

### astra-r4-01 · C4 · Critical · open → fixed · 10 points restored

**Rule 1.7.** In round 4, Section II S4 row 1 supplied a labeled breakdown of the exact mode in Q45. A student could match the strings and identify the owner as sole writer. I checked both printed sources at 150 dpi, the revised choices and explanation, and the records in `exams/exam-5/` at `stimuli/exam-5-s04.yaml:29`, `items/q45.yaml:17–54` and `frq.yaml:146–172`.

Section I page 16 now shows `-r--rw----` for counts.csv. On Section II page 4, the three S4 modes are `-rw-r-----`, `-rw-r--r--` and `-rwxr-x---`. All three put write only in the owner triplet. S4 illustrates the class order, but copying any of its writer sets now selects A, a distractor. Students must interpret the middle triplet of the new file to select B.

In the other direction, Q45 supplies no decision about the stock worksheet. D(i) needs the gap between S1.7 and S4.1. D(ii) must retain owner write while granting group write, so copying the Q45 mode would fail. D(iii) and E(ii) depend on the stock roster and the job assignment. The workshop roster answers neither. No remaining giveaway or new finding. The earlier fixed findings remain closed.

## Coverage

### C1–C4 · Shared set and leakage

The clean index, scope boundaries, calibration and format match certified commit `13f1685`. All three original items fit the planned keys, EKs, skills and terminal format. Q43 uses 5.6.D.1 and .3 with 3.D to trace two histories and distinguish an approved change from a possible attack. That additional comparison supports hard difficulty. Q44 uses 5.6.C.2 with 3.C to evaluate a delay in detection. Q45 uses 5.2.D.1 and .3 with 2.C to assess authorization under the displayed mode. Both are moderate applications. Neither requires an assumption about additional access rules. None uses AI.

I checked each choice, evidence line and misconception against the printed data. Q43 and Q44 order their intervals and reports by time. Q44 alone asks for a best assessment and correctly selects D as runner-up. Q45 uses parallel class descriptions. The only uniquely longest correct choices across the form are Q26, Q31 and Q49. Q43's key ties B in length. All three verification recipes agree with the independent results above.

I read both duplicate and leak reports in full. Across 385 items and 70 FRQ parts there were zero failing, waived or reported pairs and zero leak candidates. I also compared both booklets, including captions and figure descriptions. Each set works with sibling questions covered. In s04, a change window, a reporting deadline and a file mode use separate evidence. The repeated names orders.csv and steps.pdf supply no answer across contexts. S3 gives no workshop baselines or approvals. A(iii) requires an event trigger and a later rejection. Q44 supplies neither. Q42's software inventory gives no permission syntax.

The revised decisions differ from the avoid list's collision inference and octal translation. I checked the corresponding LO cells in the other four forms and their FRQs.

| LO | Exam 5 asks for | Other forms, in order from 1 to 4 |
|---|---|---|
| 5.6.D | Earliest unapproved change interval | Rename versus change, required revision, shell output, utility and file |
| 5.6.C | Lateness of a scheduled report | Copy blind spot, intervention opportunity, queued transfer timing, decoy alert pairing |
| 5.2.D | Classes with write permission | One account's access, symbolic execute removal, group change, extra access indicator |

The other forms' permission FRQs address public editing, technician access, script execution and private key exposure. None repeats the writer-class choice.

### C5–C7 · Construction, scoring and diversity

I reconciled the manifest, plan, records, booklets, answer sheet, key and worksheet. The 60 four-choice items take 80 minutes, followed by a 10-minute break and one 50-minute FRQ. The weights are 70% and 30%. The worksheet example gives 62.45% for 37 and 9. The R6 mix and pacing estimates and R3 split are design assumptions.

- Units have 6/10/14/14/16 items across 24 topics. Skill categories have 20/22/18. Four AI reviews occur at Q18, Q27, Q32 and Q58. The 40 exhibits counted by question comprise 14 logs, 9 configurations or tables, 8 texts, 5 command outputs and 4 figures.
- The five sets at Q18–20, 26–28, 35–38, 43–45 and 49–51 cover 16 items. They move from application review through switch events, sign-in decisions, file checks and equipment constraints. The 15/29/16 difficulty mix puts 4/4/3/5 hard items in successive quarters and none in the first eight.
- Reading totals 6,238 words against a five-form mean of 6,186.2. Prompts and options average 73.28 words. Estimated work takes 4,065 seconds, leaving 12 minutes 15 seconds for review and marking. The last quarter has the highest estimate at 1,073 seconds, still below 20 minutes. The six FRQ sources occupy five pages, leaving time for 14 short responses and a final check. These are estimates without a student trial.
- I grouped all 60 records by LO, task shape, evidence, direction, scenario and misconception. They span 60 LOs, 14 shapes, 11 evidence kinds, four directions, 49 scenarios and 180 distinct misconception tags. I checked recurring decisions in context. For example, Q14 weighs alert workload and threat coverage, while Q51 assesses memory and processor limits. Q29–31 share A but require filtering, rule precedence and counting respectively. No repeated group predicts a single key. The key has 15 of each letter and differs from forms 1–4 in 46, 46, 45 and 51 positions.
- The stockroom host, six sources, verbs, skill letters and evidence references match the plan. The unchanged FRQ retains 14/14 under the guidelines, split 4/3/2/3/2. I checked the scoring text against the prompts again. A(iii)'s first two relevant events are 84 seconds apart. B(ii)'s reopening is 25 days after the last change. C(i) reaches rule 5 and the narrow exception in C(ii) affects S6 rows 1, 2 and 4. D(ii) changes 640 to 660, with the symbolic group-write grant equivalent. E(ii) needs S1 and S4 even after an earlier error. The amended set changes no scoring or citation.

### C8 · Page inventory

I read all seven documents and inspected the following pages as 150 dpi PNGs. The remaining visual coverage carries by matching Astra page hashes. Both changed pages keep complete question blocks, legible digest and mode strings, aligned labels and clear footers. The Q45 explanation and all four option notes match the revised listing. No figure changed.

| Document | Pages read | Inspected at 150 dpi this round |
|---|---|---|
| section-i.pdf | 1–21 | 16 |
| section-ii.pdf | 1–19 | 4 for the S4 comparison |
| answer-sheet.pdf | 1 | unchanged |
| answer-key.pdf | 1–2 | unchanged |
| explanations.pdf | 1–16 | 12 |
| scoring-guidelines.pdf | 1–8 | unchanged |
| score-worksheet.pdf | 1 | unchanged |

Of 68 pages, 66 match round 4. The separate A4 qualification matched all seven PDFs, the page inventory and each inspected image byte for byte.

### C9 · Verification and packaging

I checked fictional identifiers against the Exam 5 registry, including the two group rosters, file names and private addresses. The material stays introductory and defensive. Three anchors reference the system log format and 57 are `none`. The compiled question sections contain no keys, scoring notes or explanations. Those reside under `answers` and the answer PDFs are separate from the booklets.

| Check | Result |
|---|---|
| Broad checks under step 4a | verified-content/guard published on 77497c8e52c80b8a7065626b8132086e930ee6fe. I ran setup with Python 3.12.13 and did not run `make check`. |
| Exam README | Validation with the required exam path, verification, complete conformity and keys, compilation and compile check passed. Verification listed 22 computed and 38 conceptual items. The statistics and refresh commands left the README unchanged. All seven README tests passed. |
| Other gates | Blueprint check and the complete five-form conformity and key checks passed. Registry, safety and style passed with three fixture-only length warnings. Direct FRQ check and FRQ gate reported 2 computed and 12 judgment criteria for Exam 5. Duplicate reports were clear. |
| PDF qualification | Offline TeX render and check passed. The fresh Exam 5 output passed all 77 checksum checks. |
| Root README | Inventory check passed. Recounted 5 guides, 85 drill items, 24 topic and 100 generated worksheets, 300 MCQs, 5 FRQs, 5 print manifests and no releases. Pilot compilation and rendering and their checks passed. Fixture release build and check verified 173 archive members, 172 PDFs and five exam hashes. |

## Ledger entry

One Astra round was appended to `reviews/exam-5/ledger.yaml`. It records three new full solves, the fixed finding and all 68 page rows. The compiler snapshot is [hashes-astra-r5.json](hashes-astra-r5.json). All current items and pages have Astra coverage. Clearance by later stages remains pending.

```yaml
- stage: astra
  reviewer_model: gpt-6.3-astra
  date: '2026-12-20'
  exam_hash: 535cc9133b3ff28a26646e3ff1caa1349c6ab244c3eac8244df186982e999332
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
  - id: exam-5-q43
    hash: d07f92677ff0dcd2ab1f11476d3c487cae419e87dcde5517e85030addec03c29
    full_solve: true
  - id: exam-5-q44
    hash: 9f3e0be4342acdfdee893a3e916fba5c341c609a7d8d05d015df6f72199ea2ad
    full_solve: true
  - id: exam-5-q45
    hash: a969261769d90113b6f6dd23c6b83b4750039ca656717b9fbc1d377c9803127e
    full_solve: true
  findings:
  - id: astra-r4-01
    status: fixed
    item: exam-5-q45
    criterion: '4'
    summary: Q45 now tests group-only writing. All three S4 examples have owner-only writing, and Q45 supplies no worksheet
      answer.
  report: reviews/exam-5/astra-r5.md
  pages:
  - document: section-i.pdf
    page: 1
    sha256: 7ed1230eb8264a303a3d567de902ba501d3152975198ba84e10c31b0804317be
  - document: section-i.pdf
    page: 2
    sha256: 1df6dcdff52499aced872866ec814699126845c085563bafa91a695011c73664
  - document: section-i.pdf
    page: 3
    sha256: 9f77bc08bad4c71cd242922cb2aff77f036ed50526de1bf0d1ab8f2c46399cb9
  - document: section-i.pdf
    page: 4
    sha256: 9ae2460a3a11c0e3584d59e4056d8c54ae97d2e03b28c2f6c5ad2887dc7acaf3
  - document: section-i.pdf
    page: 5
    sha256: 25f2d1b9899ed8d577e5000368e4fd92a7594cd0d8c02952bba4dd00a118e06f
  - document: section-i.pdf
    page: 6
    sha256: 0a7a2ccf469e93b3c2314b21fb8e2ff41efdfa63b4e8f95e735757215111a097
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
    sha256: c576780e17652784934648af5cc47e9a8b560b7002353e1d047fca4fc25b6bf4
  - document: section-i.pdf
    page: 12
    sha256: ae90b25a23e2053eb7f9e71226b6322ec9739d1caafa1a896c647f6c619cc92a
  - document: section-i.pdf
    page: 13
    sha256: d1ca31453b5a9e3705fc96f318419693623f2049f35a9ee578d46361ef380d71
  - document: section-i.pdf
    page: 14
    sha256: 34220b8e1b82a9516d97f7d085f265334de86625e2a6566d5a5a373f8b0eda49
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
    sha256: 32269775a3e80d7ea37f7b75772f18b52717beb9d6f14ff826046cfcbd00139d
  - document: explanations.pdf
    page: 2
    sha256: 7435cb046dd274f781d5f42acd895ea470cc427d60ed5eb2268b6e2e7ec19b5d
  - document: explanations.pdf
    page: 3
    sha256: f3b0ec4b9ff0a71bb36b585f0eaf0613dfee25c4996abbc25641a198628b34f1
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
    sha256: e80bc42de898dda1908f8db821e2a08677e76c0e5e0b31fa4b915c853c0c55c9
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
    sha256: 23b1db0d9332c3dd5115f4cf7bdc95cc6c5c7bafc1f61d755141b9c561745a79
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
