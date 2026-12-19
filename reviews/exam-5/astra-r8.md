# Practice Exam 5 · Astra round 8

Reviewer `gpt-6.3-astra` · 2026-12-20 · issue #53 · ROOM-CLEAN

Reviewed commit `9addbad1db2054041b686f907d07671673e6b12c`

Exam hash `134a2a59e400d5e8f4273e57f27e21f02efe349910e18c803e3a01cc5a15269d`

**Changed scope under R16.** After the container compile and A4 render, `council next exam-5` identified exam-5-q08, exam-5-q29, exam-5-q30 and exam-5-q32. Section I pages 3, 11 and 12 and explanations pages 3 and 9 changed. No pages were removed. C5, C7 and C9 cover the whole exam.

## Solve table

I saved these answers and the decisive evidence from the Astra booklet in `solve-table.yaml` before reading the key, records, explanations, blueprints, reports, ledger or engineering diff. Each question has one defensible option. I checked the letters against both pages of the printed key.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 08 | exam-5-q08 | f6e8dcef7fb8 | B | B | yes | flawed | astra-r8-01 |
| 29 | exam-5-q29 | 78740c02df8d | A | A | yes | flawed | astra-r8-02 |
| 30 | exam-5-q30 | 7317aa94d335 | A | A | yes | flawed | astra-r8-03 |
| 32 | exam-5-q32 | 8d2ba46601fc | C | C | yes | flawed | astra-r8-04 |

- **Q08.** The inclusive window covers 19:07:04 through 19:07:16. At −6 seconds the lamp records an animal. The gate at −2 seconds shows someone watching a code in the lot. At +4 seconds the bins show a person in the closed yard. Searching discarded papers identifies dumpster diving.
- **Q29.** The cookie exceeds the 1,024-byte limit by six. That supports suspicion of an overflow attempt. Forwarding establishes delivery, and both logged responses have status 200 and length 5,120. Neither field settles the internal outcome. The exhibit supplies no script content.
- **Q30.** Every outbound TCP 443 source from .20 through .30 falls inside rule 3's .18–.37 range. Neither earlier rule reaches those packets. Rule 5 can decide .58–.67, rule 7 covers a separate port and rule 4 has the opposite direction to rule 2. Only rule 6 is wholly redundant.
- **Q32.** A comparison against a copy occurs away from the service. A later sign-in could use a recovered password. A legitimate sign-in could produce the same 09:18 acceptance and 09:24 session end. The origin remains unknown.

I matched full Astra solves by hash for the remaining 56 questions and the FRQ. The [round 4 table](astra-r4.md#frq--73d6d47bc6ed) retains all subpart responses and scores, 14/14 before and after reading the guidelines. The unchanged FRQ hash is `73d6d47bc6edef66d63e0ae2e1e34a5ae034b5f4112a6fe2ace470e7b5bb94a1`.

## Scores

| Criterion | Score | Findings lowering score |
|---|---:|---|
| 1 · Item correctness | 99 | astra-r8-02 |
| 2 · Framework alignment and calibration | 99 | astra-r8-03 |
| 3 · Distractor quality and answer spotting | 99 | astra-r8-04 |
| 4 · Novelty and leakage | 98 | astra-r8-01 |
| 5 · Whole-exam construction | 100 | – |
| 6 · FRQ and scoring guidelines | 100 | – |
| 7 · Diversity inside the exam | 100 | – |
| 8 · Presentation | 100 | – |
| 9 · Other findings | 100 | – |
| Overall | 98 | Lowest criterion is C4 |

## Findings

The prior Astra round had no open or disputed exam findings. The ledger retains fixed status for `astra-r1-01` through `astra-r1-11`, `astra-r2-01` and `astra-r4-01`.

### astra-r8-01 · C4 · Minor · −2 · open

**Q08 repeats the camera classification from Exam 3 Q34.** I compared [Q08](../../exams/exam-5/items/q08.yaml) rows 2–3 and options A–C on page 3 with [Exam 3 Q34](../../exams/exam-3/items/q34.yaml), its [shared log](../../exams/exam-3/stimuli/exam-3-s03.yaml) rows 6 and 8, and both explanations. Under rule 1.3 and P31 the underlying decisions on LO 2.4.C matter even when the fingerprints differ.

Both show two camera observations, a search through discarded material and a person watching someone enter a secret. The student must associate the relevant sighting with dumpster diving or shoulder surfing. In Exam 3 the correct route still leaves B and C. In Exam 5 the correct camera still leaves B and C. Exactly the same classification settles those pairs, with the target observation reversed. Route reconstruction and closed-zone corroboration give each form some independent work, hence the minor deduction. A candidate revision would keep the zone and time check and replace the two-action contrast with different physical evidence. Check the resulting classification against the other forms and update its hook.

### astra-r8-02 · C1 · Minor · −1 · open

**Q29 overstates the reply evidence.** I checked [Q29](../../exams/exam-5/items/q29.yaml) rows 2–3, `explanation` lines 61–62 and `option_evidence.B` against Section I page 11 and explanations page 9. Under rule 6.5 and C1 the facts in the explanation must follow from the exhibit. “The same normal reply” asserts more than the matching status and byte count establish. Different bodies can share both values. This matters in a question specifically about the limits of an incident report. Refer to “the same logged status and reply size” in both places. The outcome remains unknown, so A stands.

### astra-r8-03 · C2 · Minor · −1 · open

**Q30 uses an unsupported direction in its deciding row.** [Q30](../../exams/exam-5/items/q30.yaml) line 21 and Section I page 11 give rule 3 the direction `Both`. Rule 5.3 requires the applicable exhibit grammar. I joined each six-column row in display order with spaces and tested it against [the certified network grammar](../../specs/calibration.yaml#L69). Only rule 3 fails. The direction alternatives are `Inbound` and `Outbound`. The helper accepts a wider vocabulary, and the printed meaning is clear, so this is a calibration defect only. Using `Outbound` in rule 3 preserves A and the full containment of rule 6. Update the corresponding evidence, explanation, fingerprint, blueprint notes and tests together.

### astra-r8-04 · C3 · Minor · −1 · open

**Q32's evidence for A rules out an ordinary login.** I checked [Q32](../../exams/exam-5/items/q32.yaml) line 51, the two log entries on Section I page 12, and the evidence for A and D on explanations page 9. Rule 6.1 requires each line to be true of the printed evidence. “A sign-in can only be a later use of a recovered password” omits the condition that the sign-in is connected to the copy. The legitimate account holder could also have signed in. The main explanation correctly leaves the connection open. A precise replacement would be “The service records a sign-in. Any guesses against the copy would happen elsewhere.”

## Coverage

### C1–C4 · Changed questions and comparisons

I checked the wall log and confirmed the alignment files match certified commit `13f168582f370567c35e911fc40006091c6ee1d0`. I used the clean index, scope boundaries, calibration and exam format. Calibration rests on a limited sample. I checked all four slots, stems, resolved exhibits, options, evidence lines, misconception tags, explanations and hook assignments.

| Item | Framework and demand | Verification and alternatives |
|---|---|---|
| Q08 | 2.4.C.2, 3.D, medium. Corroborate an alert and identify the recorded activity. The terms also appear in 2.2.A.4–5. | `logs.camera-clip` selects B. Each distractor changes the zone, action or significance of motion. |
| Q29 | 5.6.E.3, 3.D, hard. Separate the indicator, delivery and limits of the response evidence. | `none` fits. The size hooks identify an outlier, while this question names the request and asks what can be reported. A and B share the same suspicion. |
| Q30 | 3.4.B.1–2, 2.C, hard. Evaluate complete coverage across directions, ports and inclusive ranges. | `firewall.overlapping-rules` selects A. Partial overlap and changes of port or direction leave the other rules usable. |
| Q32 | 4.4.D.5, 3.D, hard, AI output review. Evaluate the recommendation to stop reviewing a log. | `none` fits. Event counters cannot establish the origin of a password. A and C share the hedge, while C and D differ in certainty. |

The three logs match the applicable system or authentication grammar when the stored row number is included. All four items use free order and planned keys, with no best-choice tie or need for a runner-up. Option lengths span 58–59, 87–97, 49–49 and 66–70 characters respectively. Only Q26, Q31 and Q49 have a uniquely longest key on the form. I checked the avoid list, including the access-restoring swap and general log-utility tasks. Both generated comparison reports were empty across 385 items and 70 FRQ parts, including zero waivers and zero leakage candidates.

I read the [Opus batch findings](../batch/opus-r1.md) after saving the solves. The following are the results for this form. Formal dispositions belong to the batch review.

| Question | Earlier decision | Comparison with the other forms |
|---|---|---|
| Q08 · batch-opus-r1-04 | Gone. No badge count, deception or unnoticed follower remains. | Exam 1 Q35 uses door duration and Q18 names a single trash search. Exam 2 Q06 checks escort presence. Exam 4 Q31 checks a sight line. The new paired overlap is with Exam 3 Q34, recorded above. |
| Q29 · batch-opus-r1-01 | Gone. Q8 is supplied. Recognizing an oversized field alone leaves competing claims about the outcome. | Exam 1 Q04 joins split URL lengths to pick a request. Exam 2 Q29 identifies a submitted query marker, Exam 3 Q17 compares paths for one session and Exam 4 Q16 interprets a script alert. |
| Q30 · batch-opus-r1-06 | Gone. The earlier and later actions agree. Removing rule 6 changes no outcome. | Exam 1 D deals with an earlier permit defeating a denial. Exam 1 Q33 selects a permitted service, Exam 2 Q54 uses a protocol mismatch and Exam 3 Q15 infers a lost source. Exam 4 E addresses a service port. |
| Q32 · batch-opus-r1-03 | Gone. Both events follow the exposure. No option falls on a pre-copy timestamp. | Exam 4 Q53 eliminates a later exposure by date, and B(ii) explains absent guesses. Exam 1 Q59 uses source spread, Exam 2 Q25 abnormal hours, Exam 3 Q25 timing relative to lockout and Exam 4 Q14 credential type. |

I also compared Exam 1 Q22's switch mechanism with Exam 5 Q39's exposure of transmitted versus stored data, Exam 1 Q33's service match with Exam 2 Q54's added rule, and Exam 3 Q40's single passive sensor with Exam 2 Q11's inline intervention and Exam 5 Q46's timed attribution. Their decisive work differs. The dispute over unchanged set architecture in batch-opus-r1-09 stays with the batch reviewer.

### C5–C7 · Whole form

I read Section I pages 1–21, Section II pages 1–19, the answer sheet, the two key pages, all 60 main explanations, scoring guidelines pages 1–8 and the worksheet. I checked figure descriptions and compared the five shared exhibits with each member independently and then in context. I reread the four changed items' option evidence in full. Unchanged item solves and earlier page inspections carry by hash under P34.

- Section I has 60 four-option questions in 80 minutes for 70%. A 10-minute break precedes one 50-minute FRQ for 30%. Directions, the no-return rule, the 60-row sheet and worksheet agree. The 37/60 and 9/14 example rounds to 62.45%. Each key letter occurs 15 times. The grids differ from Exams 1–4 in 46, 46, 45 and 51 places.
- The R6 design assumptions give this form 6/10/14/14/16 questions across the units, all 24 topics, 20/22/18 across skill categories and 20 each for the three demand labels. Q18, Q27, Q32 and Q58 ask for AI output review. The mix is 14 logs, 9 configurations or tables, 8 documents, 5 command outputs, 4 figures and 20 stem-only items.
- The 15 easy, 29 medium and 16 hard questions place 4, 4, 3 and 5 hard items in successive quarters, none in the first eight. I counted 6,200 words against a batch mean of 6,207.4 and 73.0 prompt-and-option words per item. Quarter estimates of 1,024, 1,023, 915 and 1,073 seconds leave 765 seconds for marking and review. Ten minutes for the five written source pages and 35 minutes for 14 short responses leave five minutes to check. These are pacing estimates without a student trial.
- Q18–20 use separate application requirements. Q26–28 distinguish reachability, a model assessment and baseline stability. Q35–38 separate exposure, enrollment, account authority and pressure. Q43–45 use distinct files for change timing, a report deadline and writer classes. Q49–51 separate equipment role, service access and available resources. Each of these 16 items is answerable with its neighbours covered.
- I grouped the form by LO, task, evidence, direction, scenario and error tag. The totals are 60 LOs, 14 task shapes, 11 evidence kinds, four directions, 49 scenarios and 180 distinct misconception tags. Only sets repeat a scenario. The run of A at Q29–31 moves from limits of incident evidence to ACL containment and then digest counts. The three adjacent comparisons at Q45–47 use different evidence and keys. I found no interchangeable sets, repeated within-form decision or content cue to answer position.
- The stockroom database host, six sources in order and 4/3/2/3/2 split match the R3 plan. The 14 points use categories 2 and 3. A(ii) combines the format policy with the lookup log, C(i) joins rules to connection outcomes and E(ii) distinguishes job profiles from host access. Q29 leaves the lookup markers open, Q30 supplies no missing host exception and Q32 supplies neither the recovery method nor the reset population or salt comparison. Neither section gives away a changed answer.

### C8 · Page inspection

I inspected the following complete pages as 150 dpi images. The other 63 page hashes match the previous Astra inventory. A separate qualification run reproduced the seven PDFs and page inventory byte for byte.

| Document | Pages inspected | Observations |
|---|---|---|
| Section I | 3 | The gate row has a clear continuation marker. All times, zone names and four complete choices fit together. |
| Section I | 11 | The three reply records and seven ACL rows are legible. Rule 3's direction is fully visible. Q31 clears the footer. |
| Section I | 12 | Both numbered lines, the AI assessment and all choices stay together. Q33 and Q34 fit below. |
| Explanations | 3 | Q08–10 have intact answer headings and evidence labels. The interval and observations are readable. |
| Explanations | 9 | Q29–32 fit with all four evidence lines each. The wording findings above appear in the record and the rendered text. |

No clipping, broken reference, production wording, missing row number or layout defect appeared. The answer sheet, key, Section II, guidelines and worksheet had no changed pages.

### C9 · Checks and limits

I used Python 3.12.13 through uv, ran `make setup` and compiled and rendered the review build in the offline Debian TeX container. Guard passed with generated material outside the checkout. Registry and safety passed. Style passed with only three option-length warnings in fixture `fx-verify` (Q02, Q08 and Q09). I checked the fictional namespaces, introductory defensive scope and student-facing language. All 60 items declare original material, three use the system-log anchor and the other 57 have none. Inspection of the compiled sections confirmed that keys, alignment, explanations and scoring are in the separate answers object.

- All five forms passed validate, verify, compile and compile check. Verified MCQ counts were 21, 14, 15, 11 and 21. The remaining 39 on this form include Q29 and Q32. Blueprint check and per-form and batch complete conformance and key checks passed. The batch check covers the reading mean omitted in the individual runs. The FRQ gate and direct check passed with two computed and twelve judgment criteria on Exam 5.
- The requested plan and freeze tests passed (119), as did all five assigned access, distinctness, evidence, monitoring and verifier suites (271) and the README and network decision tests (51). All exam README statistics reconciled. Refresh commands left no diff. The five container qualifications and checksum checks verified 74, 75, 75, 77 and 77 files.
- The root inventory check confirmed 5 guides, 85 drill items, 24 topic and 100 generated worksheets, 300 exam MCQs, 5 FRQs, 5 print manifests and zero released forms. Pilot compile, render and both checks passed. The local fixture release build and check verified 173 ZIP members, 172 PDFs and five exam hashes.
- Issue #53 calls for light verification on this commit. I omitted `make check` and extra mutation sweeps. No published statuses were available. The orchestrator owns the full pre-merge gate. I made no changes to exam content, tools, tests or blueprints.

## Ledger entry

I appended one Astra round to [the ledger](ledger.yaml) and copied the [compiler hashes](hashes-astra-r8.json). The entry records all 68 page rows. Astra has complete solve coverage but remains open on four findings. The later stages still need this hash.

```yaml
- stage: astra
  reviewer_model: gpt-6.3-astra
  date: '2026-12-20'
  exam_hash: 134a2a59e400d5e8f4273e57f27e21f02efe349910e18c803e3a01cc5a15269d
  scores:
    '1': 99
    '2': 99
    '3': 99
    '4': 98
    '5': 100
    '6': 100
    '7': 100
    '8': 100
    '9': 100
    overall: 98
  covered_items:
  - id: exam-5-q08
    hash: f6e8dcef7fb86379c3e27d2a7eeba1f9bc6aef90477c38eb301d323f16d78006
    full_solve: true
  - id: exam-5-q29
    hash: 78740c02df8d0e52eecb89d7c8e30ede68490b1366cac2206b26ff3905d04850
    full_solve: true
  - id: exam-5-q30
    hash: 7317aa94d33544b46134acb0a3dccc4c37875d663ce7d4889820bdc692c3bdd1
    full_solve: true
  - id: exam-5-q32
    hash: 8d2ba46601fc87eaf28b91b60a3bb5dde20cbeec8a14ad6d1b3eebda82bf71f0
    full_solve: true
  findings:
  - id: astra-r8-01
    status: open
    item: exam-5-q08
    criterion: '4'
    summary: Q08 pairs the same two camera observations and attack labels as Exam 3 Q34, with the target observation reversed.
  - id: astra-r8-02
    status: open
    item: exam-5-q29
    criterion: '1'
    summary: The explanation calls two replies identical on the strength of equal status and byte count alone.
  - id: astra-r8-03
    status: open
    item: exam-5-q30
    criterion: '2'
    summary: Rule 3 prints Both where the certified network ACL grammar allows only Inbound or Outbound.
  - id: astra-r8-04
    status: open
    item: exam-5-q32
    criterion: '3'
    summary: Option A evidence says a sign-in can only be a later use of a recovered password, ruling out ordinary use.
  report: reviews/exam-5/astra-r8.md
  pages:
  - document: section-i.pdf
    page: 1
    sha256: 7ed1230eb8264a303a3d567de902ba501d3152975198ba84e10c31b0804317be
  - document: section-i.pdf
    page: 2
    sha256: 1df6dcdff52499aced872866ec814699126845c085563bafa91a695011c73664
  - document: section-i.pdf
    page: 3
    sha256: 1923a7ed82c5eb6b310aac871c94d7219e123557bbd14d76ab8d8080b92008ec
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
    sha256: 380c0486c778c9077586d0d72888c43b8c9c335c366428961fe9e0393bae9e2a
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
    sha256: 32269775a3e80d7ea37f7b75772f18b52717beb9d6f14ff826046cfcbd00139d
  - document: explanations.pdf
    page: 2
    sha256: 7435cb046dd274f781d5f42acd895ea470cc427d60ed5eb2268b6e2e7ec19b5d
  - document: explanations.pdf
    page: 3
    sha256: 227d2122d9b6f7b39906c65fe1d9d016a77f0505bffec6bba615eab0ca9670d1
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
    sha256: 473643cd08e0b3ab44ea0b9cc4c9a516bee6fde53d957bef47e1cbb59a069f02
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
