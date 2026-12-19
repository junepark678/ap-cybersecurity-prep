# Practice Exam 5 · Astra round 9

Reviewer `gpt-6.3-astra` · 2026-12-20 · issue #53 · ROOM-CLEAN

Reviewed commit `f259199ddf260a151776586df638e13e1717bb62`

Exam hash `9657ea8c30d561015d7cdad43add799d7e132e1f6ecd8506c19732aa82ef3309`

**Changed scope under R16.** After the container compile and render, `apcy council next exam-5` returned exam-5-q08, exam-5-q29, exam-5-q30 and exam-5-q32, Section I pages 3–6 and 11, and explanations pages 3 and 9. No pages were removed. I rescored C5, C7 and C9 on the whole form.

## Solve table

I saved my answers and evidence from the Astra booklet in `solve-table.yaml` before opening keys, explanations, records, blueprints, prior reports, the ledger or the engineering diff. Each answer agrees with the printed key and the compiled key.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 08 | exam-5-q08 | e897f4eebf08 | B | B | yes | agree | – |
| 29 | exam-5-q29 | adcc96aa7454 | A | A | yes | agree | – |
| 30 | exam-5-q30 | d561f0951691 | A | A | yes | agree | – |
| 32 | exam-5-q32 | c8ca32f2dc97 | C | C | yes | agree | – |

- **Q08.** The window extends from 19:07:04 through 19:07:16. All three clips qualify by time. The animal at the lamp can explain motion without a breach. The booth shows damage in the lot. The shed shows a person in the closed yard at +4 seconds. Switching breakers off interrupts power without evidence of physical damage.
- **Q29.** The cookie exceeds the limit by six bytes, supporting suspicion of an overflow attempt. Q8 reached the application. Q8 and Q9 share status 200 and a 5,120-byte response size. Those observations leave the effect unknown. No script content appears.
- **Q30.** Outbound TCP 443 from .20–.30 is entirely inside rule 3's .18–.37. Rule 1 is inbound UDP and rule 2 starts at .38. Rule 3 therefore wins for every packet described by rule 6. Rule 5 retains .58–.67, rule 7 uses port 8443, and rule 4 has the opposite direction from rule 2.
- **Q32.** A service login at 09:18 could reflect use of a password recovered after the 09:10 copy. Ordinary use would leave the same evidence. The sign-in is distinct from comparisons against the copy, which happen away from the service.

I matched the other 56 MCQs and the FRQ against full Astra solves by item hash. The [round 4 FRQ table](astra-r4.md#frq--73d6d47bc6ed) retains each part and subpart, 14/14 both before and after scoring. Its unchanged hash is `73d6d47bc6edef66d63e0ae2e1e34a5ae034b5f4112a6fe2ace470e7b5bb94a1`.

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

All four open Astra findings are fixed. No new or disputed exam findings remain. The earlier deductions below now count zero.

| Finding | Criterion, severity and former deduction | Status and verification |
|---|---|---|
| astra-r8-01 | C4 · Minor · 2 | **Fixed.** Under rule 1.3 I checked [Q08](../../exams/exam-5/items/q08.yaml) rows 2–3, options and explanation against [Exam 3 Q34](../../exams/exam-3/items/q34.yaml) and its shared log. The discarded papers and watched secret have gone. The two camera classifications now concern different actions. See the full comparison below. |
| astra-r8-02 | C1 · Minor · 1 | **Fixed.** Under rule 6.5 I compared [Q29](../../exams/exam-5/items/q29.yaml) rows 2–3 with the explanation and evidence B on explanations page 9. Both now limit the comparison to logged status and reply size. Neither asserts identical bodies. |
| astra-r8-03 | C2 · Minor · 1 | **Fixed.** Under rule 5.3 I joined the six fields of each [Q30](../../exams/exam-5/items/q30.yaml) row in display order. All seven match the certified network grammar. Section I page 11 and explanations page 9 agree on the outbound direction of rule 3. |
| astra-r8-04 | C3 · Minor · 1 | **Fixed.** Under rule 6.1 I checked [Q32](../../exams/exam-5/items/q32.yaml) evidence A against the two service events and explanations page 9. It locates the recorded sign-in and the separate guesses without ruling out a legitimate login. Evidence D preserves uncertainty about origin. |

## Coverage

### C1–C4 · Reopened items

The framework, skills, scope boundaries, calibration and exam format match the certified files at `13f168582f370567c35e911fc40006091c6ee1d0`. I checked the four slots, full records, evidence for all 16 choices, explanations, error tags and verification assignments against those inputs. The three logs follow the applicable system or authentication grammar on reconstruction with their numbered prefixes.

**Q08 alignment.** Rule 2.4 requires a necessary tagged fact. Both A and B correctly name the attack shown by their respective cameras. Naming attacks alone cannot select B. The detector identifies the yard and time, and EK 2.4.C.2 supplies the corroboration step that rules out the nearby event in the lot and the animal in the yard. The resulting shed clip still leaves B and C. The visible distinction between switching off breakers and smashing a machine is taught in 2.2.B.3 and 2.2.B.5. It completes skill 3.D, which includes identifying the kind of attack. The student need not explain an electrical system, trace dependencies or estimate loss. The slot's 2.4.C.2 tag and medium difficulty are sound. The time window includes every row, so zone and action do the discrimination. I independently obtained the same pair as `logs.camera-clip`.

**Q30 difficulty.** The hard tier remains justified under rule 2.11. Even after simplifying the direction, the student must establish a universal claim over a range, check for any earlier winner and distinguish complete containment from a substantial partial overlap. A single example packet in the overlap would give the wrong impression about rule 5. Two additional pairs differ in just port or direction. This exceeds the work of matching an individual service request as in Exam 1 Q33. The task evaluates what a rule changes under first-match order (3.4.B.1–2, 2.C), using supplied ranges and no subnet arithmetic. The 94-second estimate is credible. The `firewall.overlapping-rules` result agrees.

**Q29 and Q32.** Both are hard 3.D applications. Q29 uses 5.6.E.3 to distinguish a signal from proof of either outcome. Q32 uses 4.4.D.5 to judge a recommendation in an AI assessment. The first part of that assessment is true, while its conclusion goes too far. The two `none` assignments fit because neither a size comparison nor a sign-in count can decide the claim the question asks about.

All four questions have parallel free-order options at the planned keys and one supportable conclusion, with no ranked runner-up. Option lengths in characters span 59–64, 87–97, 49–49 and 66–70 respectively. Q26, Q31 and Q49 alone have uniquely longest correct options across the exam. The changed fingerprints match their slots. I checked the calibration avoid list, especially the access-restoring rule swap and general sign-in log utility. I read both generated reports covering 385 items and 70 FRQ parts. They have no failing, waived or reported pairs and no leak candidates.

### Cross-exam decisions

I compared the current records and shared exhibits with the [batch findings](../batch/opus-r1.md) after the solves. No new collision emerged. Formal batch statuses stay in the batch review.

| Exam | LO 2.4.C | LO 2.2.B |
|---|---|---|
| 1 | Q35 compares badge-door dwell against door-specific ranges. | Q49 traces a disconnected strip to the two services that lose their sole feed. The outage is given. |
| 2 | Q06 orders staff departure and visitor arrival to decide whether an escort was present. | Q19 separates material exposed by unattended sheets and recorded keystrokes from pasted content. |
| 3 | Q34 follows one coat through the cameras and matches a password observation to a route. | Absent |
| 4 | Absent | Q33 weighs frequency, duration and impact across storm and human threats. A breaker trip is an alternative risk. |
| 5 | Q08 verifies an alert from the closed yard and recognizes the breaker action. | Absent as a primary LO |

- **Q08 · batch-opus-r1-04.** Gone. No scan counts, assisted entry or unnoticed follower from Exam 3 Q35 remains. The more recent Q34 overlap is also gone. Exam 1 Q18 classifies a trash search and Exam 4 Q31 locates a sight line.
- **Q29 · batch-opus-r1-01.** Gone. The request is supplied and A and B accept the same suspicion. Exam 1 Q04 joins URL lengths to select a request. Exam 2 Q29 checks submitted words, Exam 3 Q17 compares paths and Exam 4 Q16 interprets a script alert.
- **Q30 · batch-opus-r1-06.** Gone. Both matching actions deny, so removing the later rule would preserve the decision. Exam 1 D(i) has a permit defeating a denial. Exam 2 Q54 turns on protocol and Exam 3 Q15 on a missing source. The other FRQs concern source breadth, direction, a service port and a missing exception.
- **Q32 · batch-opus-r1-03.** Gone. All events follow the copy. Exam 4 Q53 excludes a later exposure by date. Its B(ii) explains absent attempts, a premise supplied in Q32. Exam 1 Q59 uses source spread, Exam 2 Q25 unusual hours, Exam 3 Q25 lockout timing and Exam 4 Q14 credential type. None asks what a later success proves.

I also checked Exam 1 Q22 against Q39 here, Exam 1 Q33 against Exam 2 Q54, and Exam 3 Q40 against Exam 2 Q11 and Q46 here. Mechanism and exposed content, service matching and a mismatched protocol, and passive observation, inline capability and timed event attribution remain separate decisions. No shared set changed in this round.

### C5–C7 · Whole form

I read Section I pages 1–21 and Section II pages 1–19, the answer sheet, both key pages, the 60 main explanations, all scoring guidelines on pages 1–8 and the worksheet. I checked the figure descriptions and the five shared exhibits with their questions separately and together. The unchanged solves carry under P34.

- The directions, manifest and answer sheet agree on 60 four-choice questions in 80 minutes, a 10-minute break and one 50-minute FRQ with no return to Section I. The worksheet uses 70% and 30%. Its example of 37/60 and 9/14 rounds to 62.45%. Each letter occurs 15 times. The key differs from Exams 1–4 in 46, 46, 45 and 51 positions.
- The R6 assumptions give 6/10/14/14/16 by unit across 24 topics, 20/22/18 by skill category and 20 per demand label. Q18, Q27, Q32 and Q58 review AI output. The mix is 14 logs, 9 configurations or tables, 8 documents, 5 command outputs, 4 figures and 20 stem-only questions.
- The 15 easy, 29 medium and 16 hard questions place 4/4/3/5 hard items by quarter, none among the first eight. The 6,199 words compare with a batch mean of 6,207.2. Stems and options average 73.0 words. Quarter estimates of 1,024, 1,023, 915 and 1,073 seconds leave 765 seconds for marking and review. A plausible FRQ budget is 10 minutes to read five source pages, 35 for 14 responses and five to check. Calibration is limited and pacing has no student trial.
- Q18–20 separate receipt privacy, input handling and release testing. Q26–28 use connection history, an AI assessment and clean samples. Q35–38 separate submitted information, enrollment, account authority and pressure. Q43–45 use distinct files for a change interval, a deadline and writer permissions. Q49–51 separate device function, service settings and resource capacity. All 16 set items can be answered independently.
- Grouping by LO, task shape, evidence, direction, scenario and misconception gives 60, 14, 11, 4, 49 and 180 distinct values. Only sets repeat scenarios. The A run at Q29–31 spans incident claims, rule coverage and digest counts. Q45–47 share a comparison label but require permissions, timed sensor evidence and downstream risk. I found no interchangeable sets, repeated decision or reliable answer-position cue.
- The stockroom host, six sources and 4/3/2/3/2 split fit the R3 plan. All 14 points use categories 2 and 3. A(ii) combines policy and lookup evidence, C(i) combines incoming rules with test results, and E(ii) separates profile authority from host membership. Q29 leaves the lookup markers open, Q30 supplies no missing exception, and Q32 supplies neither a recovery method nor a reset scope. No changed answer leaks across sections.

### C8 · Changed pages

I inspected the full 150 dpi qualification images below. All seven PDFs and the 68-row page inventory reproduced byte for byte. The other 61 pages match the prior Astra inventory and carry over.

| Document | Page | Inspection |
|---|---:|---|
| Section I | 3 | Q08 has three unbroken rows. The complete Q09 figure and choices clear the footer. The blocked and open paths agree with the alternative text. |
| Section I | 4 | Q10–11 stay intact. The terminal columns and default action align. |
| Section I | 5 | Q12's solid routes, dashed crossings and junction dots match its description. Q13's continuations are marked separately from numbered events. |
| Section I | 6 | Q14's wrapped headings and four rows remain distinct. All Q15 choices fit. |
| Section I | 11 | The reply sizes, outbound direction and both endpoints in each range are legible. Q31 fits below. |
| Explanations | 3 | Q08–10 have complete headings, answers and evidence labels. Both camera actions and the time window are clear. |
| Explanations | 9 | Q29–32 have complete evidence lines including the revised reply comparison, rule direction and login qualification. |

I found no clipping, broken references, missing labels or production wording. No answer-space page changed.

### C9 · Reproduction

Python 3.12.13 through uv and the offline Debian TeX container produced the review build. Setup, guard with generated files outside the checkout, registry, safety, style, blueprint check, FRQ gate and the direct FRQ check passed. The only style warnings concerned option lengths in fixture fx-verify Q02, Q08 and Q09. The FRQ checker verified two criteria and left twelve for judgment.

All five forms passed validate, verify, complete conformance and key checks, compile and compile check. Script-verified counts were 21, 14, 15, 11 and 21. Batch conformance checked the reading mean omitted by individual runs. The five READMEs reconciled with the source counts and hashes, refreshes left no diff and PDF qualification verified 74, 75, 75, 77 and 77 files respectively. The requested suites passed 369 tests, plans and freeze passed 119 and the exam README suite passed seven.

I checked the registered fictional names and addresses, defensive scope, student-facing language and separate answer object. All 60 records declare original content. Three use the system-log calibration anchor and 57 have none. The root inventory check reconciled five guides, 85 drills, 24 topic and 100 generated worksheets, 300 MCQs, five FRQs, five print manifests and an empty release catalogue.

The root pilot compile, render and both checks passed. The fixture release rehearsal ran locally with offline Podman proofs. Build and check each verified 173 ZIP members, 172 PDFs and five exam hashes. Nothing was published. Under issue #53's light verification instructions I omitted `make check` and extra mutation sweeps. This commit had no published gate statuses. The orchestrator retains the full pre-merge gate.

## Ledger entry

I appended one round to [the ledger](ledger.yaml) with the four current solves, four fixed dispositions and all 68 page hashes, and copied [the build hashes](hashes-astra-r9.json). The council check passed for all six ledgers. Astra is satisfied with no missing solves or unresolved findings. Opus is next, and both Opus and Fable still need this hash.

```yaml
- stage: astra
  reviewer_model: gpt-6.3-astra
  date: '2026-12-20'
  exam_hash: 9657ea8c30d561015d7cdad43add799d7e132e1f6ecd8506c19732aa82ef3309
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
  - id: exam-5-q08
    hash: e897f4eebf08c8f9404f3d37a78fcd033bdfbf4dd0749fdce42f4dce070bd003
    full_solve: true
  - id: exam-5-q29
    hash: adcc96aa74542e4780ff668fe47829f1518a24e73df3cbf3e90659a9b8f4bac0
    full_solve: true
  - id: exam-5-q30
    hash: d561f095169193a6d96f2b941654044e794fbe50b6dfa92db874d1a2ddde30ba
    full_solve: true
  - id: exam-5-q32
    hash: c8ca32f2dc971d2f597b246ed390267bd5488109ec24016dbdc09fc327780ce1
    full_solve: true
  findings:
  - id: astra-r8-01
    status: fixed
    item: exam-5-q08
    criterion: '4'
    summary: Q08 now pairs breaker switching with equipment damage and no longer repeats the two classifications in Exam 3 Q34.
  - id: astra-r8-02
    status: fixed
    item: exam-5-q29
    criterion: '1'
    summary: Q29 limits the comparison in both the explanation and evidence B to the logged status and response size.
  - id: astra-r8-03
    status: fixed
    item: exam-5-q30
    criterion: '2'
    summary: Q30 now uses Outbound in rule 3 and all seven rows match the network ACL grammar.
  - id: astra-r8-04
    status: fixed
    item: exam-5-q32
    criterion: '3'
    summary: Q32 evidence A separates the recorded login from comparisons against the copy without excluding ordinary login activity.
  report: reviews/exam-5/astra-r9.md
  pages:
  - document: section-i.pdf
    page: 1
    sha256: 7ed1230eb8264a303a3d567de902ba501d3152975198ba84e10c31b0804317be
  - document: section-i.pdf
    page: 2
    sha256: 1df6dcdff52499aced872866ec814699126845c085563bafa91a695011c73664
  - document: section-i.pdf
    page: 3
    sha256: 7df7df03b6ac1489a2e7d96b1726a5f8b411fb321e84b9bc672ef081d29fa593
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
    sha256: 32269775a3e80d7ea37f7b75772f18b52717beb9d6f14ff826046cfcbd00139d
  - document: explanations.pdf
    page: 2
    sha256: 7435cb046dd274f781d5f42acd895ea470cc427d60ed5eb2268b6e2e7ec19b5d
  - document: explanations.pdf
    page: 3
    sha256: 297c35c9a1fad2c929d42c91518f8dca1a0e6e88ff196f7ef1e3eb4f1bdc0b7a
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
