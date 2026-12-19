# Practice Exam 3 · Astra round 10

## Header

| Field | Value |
| --- | --- |
| Exam, stage, round | exam-3 · astra · 10 |
| Reviewer and date | gpt-6.3-astra · 2026-12-20 |
| Candidate for issue #53 | `9addbad1db2054041b686f907d07671673e6b12c` |
| exam_hash | `04dd93ecc5237dd3aa9c93332abe96137c866b7b59cf2effc987f2f02d411180` |
| Scope | changed · exam-3-q25, exam-3-q38, exam-3-q40, exam-3-q56 |
| Changed pages | Section I pp. 7, 13, 14, 20 and explanations pp. 6, 9, 10, 14. No removals. |
| Whole exam | C5, C7 and C9 under R16 |

## Solve table

I saved my answers and evidence from the Astra booklet before opening any keys, records, blueprints, verification results, ledgers or reports. The saved `solve-table.yaml` has SHA-256 `1fabdd22b457aa97fefa9c43e572e69f0bb9de3b8b954758a88ea8774cc07f16`.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 25 | exam-3-q25 | f6e1c78c994e | A | A | yes | agree | — |
| 38 | exam-3-q38 | 80c4f4f5a8a5 | A | A | yes | flawed | astra-r10-02 |
| 40 | exam-3-q40 | bea77a9b56f6 | D | D | yes | flawed | astra-r10-03 |
| 56 | exam-3-q56 | 3cefa59e3ab5 | D | D | yes | flawed | astra-r10-01 |

**Q25.** Every three consecutive failures for rpal span 306 seconds. Each pair has the same spacing, the source stays the same and there is no third failure within five minutes. This supports the suspicion in A. The absence of a lockout cannot establish harmlessness. The intervening success for bsung weighs against an outage. A typing error is possible, but the log cannot identify the person typing.

**Q38.** The terminal shows a plain `shasum` invocation and a 40-character result. The command lacks the algorithm selection required for the stated baseline. No conclusion about file modification follows. A supplies the missing option. Changing the shell leaves the invocation unchanged and `md5sum` selects a different algorithm.

**Q40.** Row 6 explicitly describes a sensor that gets a copy of the traffic. It can observe and alert while the original traffic continues. The first failure, alert and heartbeat establish events and liveness. The process label alone does not establish how the device is connected or configured.

**Q56.** Setup plus two annual charges gives P = $8,000, Q = $10,500 and R = $9,000. The stipulated cost order puts signature first, anomaly second and hybrid last in ascending order. R has the highest annual fee and lowest setup charge. The first-year totals are $7,500, $7,000 and $5,000 respectively. Only D assigns both bids correctly for the stated term.

### Unchanged FRQ

The [round 2 Astra response](astra-r2.md#section-ii-response-and-scores) carries under P34 at FRQ hash `58e39514a8a6c7afedaaa1296134c577770ca3351fc06f8db7c5bf84b57d3f61`. These are the original before and after scores.

| Part | Evidence or action | Before | After |
| --- | --- | --- | --- |
| A(i) | Approved name and build together | 1/1 | 1/1 |
| A(ii) | Preserve the 14 originals | 1/1 | 1/1 |
| **A** | | **2/2** | **2/2** |
| B(i) | Six accounts and the independent audit finding | 1/1 | 1/1 |
| B(ii) | Alert on distinct accounts by source and time | 1/1 | 1/1 |
| **B** | | **2/2** | **2/2** |
| C(i) | Apparent preview function and harmful helper | 1/1 | 1/1 |
| C(ii) | Disclosure by spool after preview exited | 1/1 | 1/1 |
| C(iii) | Approval check and recurring scan | 1/1 | 1/1 |
| **C** | | **3/3** | **3/3** |
| D(i) | All three classes lack execute | 1/1 | 1/1 |
| D(ii) | Grant owner execute alone | 1/1 | 1/1 |
| D(iii) | Retain group read only | 1/1 | 1/1 |
| **D** | | **3/3** | **3/3** |
| E(i) | Direction error and rule 4 | 1/1 | 1/1 |
| E(ii) | Export risk and limits of the log | 1/1 | 1/1 |
| E(iii) | Retain UDP status | 1/1 | 1/1 |
| E(iv) | Rule 3 still permits queue submissions | 1/1 | 1/1 |
| **E** | | **4/4** | **4/4** |
| **Total** | | **14/14** | **14/14** |

## Scores

| Criterion | Score | Findings |
| --- | ---: | --- |
| 1 · Item correctness | 100 | — |
| 2 · Framework alignment and calibration | 100 | — |
| 3 · Distractor quality and answer spotting | 95 | astra-r10-01, astra-r10-02 |
| 4 · Novelty and leakage | 100 | — |
| 5 · Whole-exam construction | 100 | — |
| 6 · FRQ and scoring guidelines | 100 | — |
| 7 · Diversity inside the exam | 100 | — |
| 8 · Presentation | 100 | — |
| 9 · Other findings | 99 | astra-r10-03 |
| **Overall** | **95** | Minimum of C1–C9 |

## Findings

Astra had no open or disputed Exam 3 findings entering this round. `astra-r1-01` and `astra-r1-02` remain withdrawn. `astra-r1-03` through `astra-r1-17`, `astra-r4-01` through `astra-r4-04` and `astra-r5-01` remain fixed.

### astra-r10-01 · Q56 · C3 · Major · −4 · Open

**The answer format singles out D.** I compared [Q56 lines 17–36](../../exams/exam-3/items/q56.yaml#L17) with Section I p. 20 and explanations p. 14. Rule 3.3 requires parallel choices with similar detail. The stem explicitly tells the reader to use the two-year totals. A and B discuss the first year and C discusses setup alone. D is the only option with dollar figures and the only one assigning two methods to two bids. A reader can spot the intended answer by looking for the sole option that presents totals, without calculating the costs or knowing the method ranking. This is a substantive cue on a hard item despite similar character counts.

**Candidate fix.** Give every choice the same two bid labels and two amounts. Vary the assigned methods and the treatment of setup and annual fees. Include a distractor with correct totals and the wrong method ranking.

### astra-r10-02 · Q38 · C3 · Minor · −1 · Open

**The explanation for C answers a different claim.** I checked [Q38 lines 33–57](../../exams/exam-3/items/q38.yaml#L33), Section I p. 13, explanations p. 9 and EK 5.6.D.2. C claims that rerunning the displayed command in PowerShell gives SHA-256. The evidence line says a switch is unnecessary. An unnecessary step could still work. The explanation repeats the point about necessity and leaves the reader to infer why the unchanged command would fail. Rule 6.1 requires the evidence line to address the printed choice. The key remains unique.

**Candidate fix.** Explain that changing shells alone leaves the algorithm option missing from the command. The PowerShell example in the index uses a different command, `Get-FileHash`.

### astra-r10-03 · Q40 · C9 · Minor · −1 · Open

**The private review note still describes the old question.** I checked [Q40 lines 80–82](../../exams/exam-3/items/q40.yaml#L80) against its six log rows, option D, Section I p. 14 and explanations p. 10. The note places sensor modes in rows 1–2 and the keyed alert in row 7. Row 1 is a failed sign-in, row 2 is the alert and D points to the passive status in row 6. There is no row 7. The note would send a reviewer to nonexistent evidence and misstate what this revision tests. This is a record defect under P15 and C9. The [record contract](../../docs/contracts.md#hashes) excludes the private note from the hash, and it never appears in the student package.

**Candidate fix.** Delete the optional note or describe how row 6 accounts for the continued attempts after the alert.

## Coverage

I used ROOM-CLEAN and the certified index. The framework, skills, scope, calibration and exam-format files match the wall log's certified revision `13f1685`. I checked the current inventory against [Astra round 9](hashes-astra-r9.json) and the ledger. The other 56 MCQs and the FRQ have full same-stage solves at their current hashes. No shared stimulus changed. I read the whole student form, all explanations and option evidence, the scoring material, the manifest, the changed records and the plan. I did not re-solve unchanged items or conduct a separate batch round.

### Changed items · C1–C4

All four keys agree with the printed evidence. The slots, planned letters, EK nesting and lack of AI assistance match the items. All four have original fingerprints describing their current tasks. The verification catalogue has no recipe for any of the four complete decisions. The lockout table and burst hooks, digest comparisons, timed alert attribution and console-budget recipes all ask for different inputs or results.

| Q | Alignment and demand | Choices and evidence |
| --- | --- | --- |
| 25 | 4.4.D.1 · 3.D · medium, 72 s. Read the authentication sequence in light of the printed policy. | A–D lengths 87/71/70/53. Free order. D is the closest alternative under the best-supported wording. The regular spacing and uncertain identity decide it. |
| 38 | 5.6.D.2 · 3.A · medium, 60 s. Spot the missing selection and assess whether the check could reveal a change. | 71/81/69/67. Free order. The alternative interpretations concern changed content, shell choice and a different digest utility. See astra-r10-02. |
| 40 | 3.5.A.2 · 3.A · easy, 50 s. Locate the status that explains reporting without intervention. | 5/5/5/5. Rows 1, 2, 3 and 6 ascend. The failure, alert and heartbeat are distinct from the observation mode. The private note is covered under C9. |
| 56 | 3.5.D.2 · 3.C · hard, 92 s. Combine upfront and running costs and apply the cost ranking. | 76/72/70/74. Free order. All three partial-cost errors are represented. See astra-r10-01 for the shortcut. |

Only Q25 asks for a best judgment. Q56 has a determinate answer under the specified ranking. The two logs use numbered, chronological entries with the expected host, service or process and message fields. The tags account for the errors each choice invites. Across the form the key is uniquely longest on Q20, Q25, Q39, Q42 and Q59, or 5/60. The calibration avoid list covers digest collisions, login-record utility, missed alerts and naming a NIDS from capabilities. These differ from the four tasks here.

### Cross-exam checks

I read the [Opus batch findings](../batch/opus-r1.md) after saving the solves. **All four cited repeats are gone in Exam 3.** These are local reassessments of the changes. The batch reviewer owns the formal statuses.

| Item and prior finding | What changed | Other checks |
| --- | --- | --- |
| Q25 · batch-opus-r1-07 · Minor | Exam 2 Q23 distinguishes an excessive burst from the normal rate. Q25 asks why a regular sequence remains suspicious below a lockout threshold. | Exam 1 Q59 concerns multiple sources. Exam 2 Q25 tests the hour, Exam 4 Q14 and Q53 use credential type or chronology, and Exam 5 Q32 evaluates an uncertain attribution. No other FRQ asks for this timing inference. |
| Q38 · batch-opus-r1-08 · Minor | Exam 4 Q57 crosses available utility with target file. Q38 holds the file fixed and asks whether the displayed result is comparable at all. | Exam 1 Q60 tests a rename, Exam 2 Q46 a required revision and Exam 5 Q43 a change window. |
| Q40 · batch-opus-r1-11 · Minor | A single sensor's mode explains a missing intervention. Exam 5 Q46 must still match a block to one of several alerts by time, source and sensor. | Exam 2 Q11 names an inline NIPS and asks whether it needs other equipment. It supplies the device and asks for capabilities. Q40 works back from continued events to a status row. Exam 1 Q11 correlates logs and Exam 4 Q15 identifies a log source. |
| Q56 · batch-opus-r1-02 · Minor | Exam 4 Q10 justifies anomaly detection within a budget. Q56 has no spending limit or threat coverage requirement. The task is to check a proposed labeling of bids. | Exam 1 Q2, Exam 2 Q36, Exam 4 Q6 and Exam 5 Q14 address fatigue, lost service, delay and workload. Exam 5 Q55 compares two ways to pay for file checks. |

No new collision surfaced in the current same-LO records, the four other forms' concepts, related scenarios or FRQ decisions. Each affected MCQ differs from every other same-LO MCQ on at least two of task shape, evidence kind and direction. The other flagged pairs involve identifying a mechanism versus assessing exposed data (1 Q22 and 5 Q39), checking camera zone, time and activity versus escort history or a standalone attack label (5 Q8, 2 Q6 and 1 Q18), and a fixed client's service versus the effect of a protocol mismatch across ranges (1 Q33 and 2 Q54). The unchanged set layout mentioned in batch-opus-r1-09 lies outside these four edits.

### Whole form · C5, C6, C7 and C9

The section directions, sheet and manifest agree on 60 four-choice items in 80 minutes, a 10-minute break and one 50-minute FRQ. The worksheet uses 70/60 and 30/14, with 37 correct and 9 points giving 62.45%. All 60 letters match the booklet key, compiled answers, plan and CSV. Each letter occurs 15 times. Q17–19 form the only triple. Exam 3 differs from Exams 1, 2, 4 and 5 in 47, 44, 44 and 45 positions.

The R6 assumptions yield 6/10/14/14/16 questions by unit across 24 topics. Skill categories count 18/23/19. Q23, Q42, Q43 and Q45 review AI output. The 40 exhibit questions use 13 logs, 10 configurations or tables, 8 messages or documents, 5 command outputs and 4 figures. The plan labels 20 each for recognition, application and judgment. The 16/29/15 difficulty split has no hard item before Q9 and 3/3/5/4 hard items by quarter. At 6,213 words and 4,007 estimated seconds, the student has 793 seconds left for marking and review. These timings have no student trial behind them.

The workstation and table/table/log/log/table/log sequence match the FRQ plan. I compared all 14 subparts by verb, skill, LO and source references. S1 and S3 jointly establish the effect on the originals. The S2 mode changes from 640 to 740 with `chmod u+x render.sh`. The export restriction preserves UDP status and queue traffic on the other TCP port. The scoring examples preserve independent credit. R3's 2/2/3/3/4 split is a design assumption. Ten minutes of initial reading would leave roughly 171 seconds per point. C6 carries at the unchanged FRQ hash.

I grouped items by 59 LOs, 13 task shapes, 12 evidence kinds, four directions, 49 scenarios and 179 distinct misconception tags. Q1 and Q12 share 4.4.C and key D. The first explains playback contention and the second compares false-alarm rates to infer a missed detection. Q37 and Q38 require a file-specific baseline and a compatible algorithm respectively. The five sets cover permissions and transfers (19–21), accounts and a call (27–29), entry records (34–36), triage and input controls (42–45), and wireless inventory (50–52). I checked each question against its exhibit alone and then with its neighbors. Their evidence and keys vary. Neither section nor the figure descriptions supply another answer. I found no repeated decision or reliable content-to-letter pattern.

The registry covers the names, hosts, files and addresses, including Firline Sports and Whiteplume Acoustics. I found only fictional evidence, introductory defensive tasks and no sign of borrowed material within the permitted inputs. All calibration anchors are `none`. The package confines keys, explanations, alignment and scoring to `answers`. The stale Q40 note is private.

### Presentation · C8

I inspected all eight changed pages as 150 dpi PNGs from the bundle. The 58 unchanged pages retain earlier Astra visual coverage. The inventory contains 66 pages and no removals.

| Document | Content and inventory reviewed | New visual inspection |
| --- | --- | --- |
| section-i.pdf | 1–22 | 7, 13, 14, 20 |
| section-ii.pdf | 1–18 | — |
| answer-sheet.pdf | 1 | — |
| answer-key.pdf | 1–2 | — |
| explanations.pdf | 1–15 | 6, 9, 10, 14 |
| scoring-guidelines.pdf | 1–7 | — |
| score-worksheet.pdf | 1 | — |

The sign-in rows fit on p. 7, the command and digest stay together on p. 13 and continuation arrows on p. 14 distinguish wrapped text from new rows. The tables remain aligned. The p. 20 figure agrees with its alternative text and the bid amounts are legible. The four explanation pages preserve labels, evidence and correct lettering with no clipping or production text. The issue with C on p. 9 is charged once under rule 6.1.

### Verification

| Check | Result |
| --- | --- |
| Setup and scope | Python 3.12 setup, offline Debian TeX compilation and rendering, council status, next and Astra bundle passed. All seven bundle PDFs matched the local render. |
| Five exam READMEs | Validation, verification, complete conformance, complete keys, compilation and compile rechecks passed individually. Statistics matched, refreshes left the sources unchanged and all seven README tests passed. |
| Verification output | Scripted/conceptual counts in exam order were 21/39, 14/46, 15/45, 11/49 and 21/39. Exam 3 listed all four scoped questions as conceptual. FRQ check and gate passed with five scripted and nine judgment-only criteria here. |
| Bank | Blueprint check, joint complete conformance and joint complete key checks passed. I read both duplicate and leakage reports. Across 385 items and 70 FRQ parts there were zero failing, waived or reported pairs and zero leak candidates. |
| Content | Guard passed with generated files outside the worktree. Registry, safety and style passed. Only fx-verify Q02, Q08 and Q09 had option length warnings. |
| Requested tests | The Exam 3 evidence, access and integrity, and routes suites passed 59 tests. The exam plans and blueprint freeze suites passed 119 tests. |
| Print qualification | All five offline container runs passed render, recheck and checksum verification, with 74, 75, 75, 77 and 77 files. The second Exam 3 inventory matched byte for byte. |
| Root README | The inventory check confirmed 5 guides, 85 drills, 124 worksheets, 300 exam MCQs, 5 FRQs, 5 print manifests and 0 released forms. Pilot compile, render and rechecks passed. Fresh fixture and study proofs passed render and recheck. The local rehearsal built and verified 173 ZIP members, including 35 exam PDFs, 136 study PDFs and one combined key. |
| Council | All six ledgers passed validation. Astra round 10 has no missing solves, outstanding coverage or unset scores. Its three open findings block clearance. |
| Limits | Under the light verification brief I skipped `make check`. The candidate has no published statuses. The orchestrator owns the full local gate before merge. |

## Ledger entry

The [hash snapshot](hashes-astra-r10.json) accompanies one new Astra round in [the ledger](ledger.yaml). It records all four solves, three open findings and the full page inventory. Astra remains blocked on C3 and C9.

<details>
<summary>Round 10 ledger entry</summary>

```yaml
- stage: astra
  reviewer_model: gpt-6.3-astra
  date: 2026-12-20
  exam_hash: 04dd93ecc5237dd3aa9c93332abe96137c866b7b59cf2effc987f2f02d411180
  scores:
    '1': 100
    '2': 100
    '3': 95
    '4': 100
    '5': 100
    '6': 100
    '7': 100
    '8': 100
    '9': 99
    overall: 95
  covered_items:
  - id: exam-3-q25
    hash: f6e1c78c994e4912e73f176551b296173971551ea3081446915d0c2ea95f937e
    full_solve: true
  - id: exam-3-q38
    hash: 80c4f4f5a8a599394b9189a3e9a0fd81742e0730b2925a83d45b0262bee1ec95
    full_solve: true
  - id: exam-3-q40
    hash: bea77a9b56f6ef089c83fbf32c6ccd8c1fc85c29e0c31aa60419892843bf23db
    full_solve: true
  - id: exam-3-q56
    hash: 3cefa59e3ab555e355e91809ff365babb65c73637a547852ca7f8e2879a4b93c
    full_solve: true
  findings:
  - id: astra-r10-01
    status: open
    item: exam-3-q56
    criterion: '3'
    summary: Only D gives dollar totals and assigns two methods to bids, signaling the key without the required ranking.
  - id: astra-r10-02
    status: open
    item: exam-3-q38
    criterion: '3'
    summary: The evidence for C explains why changing shells is unnecessary but leaves out why rerunning the same command still fails.
  - id: astra-r10-03
    status: open
    item: exam-3-q40
    criterion: '9'
    summary: The private review note refers to modes in rows 1 and 2 and a keyed row 7, although row 6 is the only mode entry and the log ends there.
  report: reviews/exam-3/astra-r10.md
  pages:
  - document: section-i.pdf
    page: 1
    sha256: ce2a3044837d3d73b98b9f59b6fecc776f96b4c6f563c4e934bbdaa8eb465d09
  - document: section-i.pdf
    page: 2
    sha256: bdff9831086527d9254fdce7c99a31f9e326dc3711ed1d40bd914dca2c846e11
  - document: section-i.pdf
    page: 3
    sha256: df7bcbe166b77d81eb20ca0ea416b3b25fc34c9b56937985b7b25f6f29eb3260
  - document: section-i.pdf
    page: 4
    sha256: fcd6f231dc91783b8e54e47487d8fa22d7e15466635633b400bb34dfd0bdb7bf
  - document: section-i.pdf
    page: 5
    sha256: 64697061da954d92057fd2071b4b6eee52c9796c2003a42c13b0bc69d9005f3b
  - document: section-i.pdf
    page: 6
    sha256: 717d2908478f7b65ca994de4eca5c55a04afa6fdf07f30cb245214dac6046302
  - document: section-i.pdf
    page: 7
    sha256: 4f1069503ab23ec6163f4b2240148a862253467dc307afca33f04f77c09dc6c1
  - document: section-i.pdf
    page: 8
    sha256: 762a3dab40347aed45a1c92997984d4e258386b482fb3e6d7baaf5184525bf11
  - document: section-i.pdf
    page: 9
    sha256: a2e75c399a6bea46a49265130f990d1e2989578872182f3d677aefbe23b31321
  - document: section-i.pdf
    page: 10
    sha256: 5f27a3a1564956c279a06a7d7986773f9a8fbd8b3403bc48ffabb29e08f56ef3
  - document: section-i.pdf
    page: 11
    sha256: 04a87f259e2c8c67c1fe200a177be414615af59024151e024ffc2b1d7304020e
  - document: section-i.pdf
    page: 12
    sha256: 0fdf2a424110a3b07dfb06b61912869312d71a85da2bd7b9feb16cd389e15675
  - document: section-i.pdf
    page: 13
    sha256: c7a4605b9182c2770995371565d4eded6d0653d67083db377f4dd2ce4b8b2a3f
  - document: section-i.pdf
    page: 14
    sha256: 228ec8917dc40f5a8de2b43cfeef04043d591ffca52f03e110c6bfa875d76d90
  - document: section-i.pdf
    page: 15
    sha256: 654716bc1f3d7adc15507ad1e22e1f5caf1827e0d50861da0dcdd7d88327dd31
  - document: section-i.pdf
    page: 16
    sha256: 392d2cc7e0fc6e3b0f22ecb98d419edaf0ce3a6bd0726ceafe85f23a8caa1d85
  - document: section-i.pdf
    page: 17
    sha256: 938804d55d552890444e2c2ee003233dfb4a505c2d88c3d3f9fe50cfa64984bf
  - document: section-i.pdf
    page: 18
    sha256: cd30cf992d9a0575a4e2862d709155b89ba794d0f75d51ed009aae86bb228266
  - document: section-i.pdf
    page: 19
    sha256: b94df021c8179fe08d56b3babeb1586e04f068709ef9a3ceab173733782b3534
  - document: section-i.pdf
    page: 20
    sha256: 1af6904be5987b69e2c0e7018fc93fa706e8288eabbd9dc2b00f565a877f8f54
  - document: section-i.pdf
    page: 21
    sha256: 7ded4603d9006004ff7e0f43dc0c6be8347ab64f28f6bd6ff097e46e75981a16
  - document: section-i.pdf
    page: 22
    sha256: 61e974ae00977eecc96fe4a692b0264593370c815c747607997349e7d3d749a9
  - document: section-ii.pdf
    page: 1
    sha256: d3043f30f92a94f10916079323147cd8705531022e06693767757ff55f8abd00
  - document: section-ii.pdf
    page: 2
    sha256: 14e16b021520fd391506f31eaee7eecbd854929ac19af852e1446b430b425f26
  - document: section-ii.pdf
    page: 3
    sha256: ec39bd12b0a04120589754695080f2d7561da80521773b4246d8070cf2cc09e4
  - document: section-ii.pdf
    page: 4
    sha256: 2d487a88ea7a67520d6d4ac7966cf6a85e9e54070e6b47fb873d5b344cbc9940
  - document: section-ii.pdf
    page: 5
    sha256: da0141096aedf308a17c41272e65d9878d10e989debd923b9982c9a7eb9428f2
  - document: section-ii.pdf
    page: 6
    sha256: 951ffd005a2401a805e2fbbfed0e3a0afad1d298c5df3c267ed333f12f242e6f
  - document: section-ii.pdf
    page: 7
    sha256: 23d9b751b7b109b12f932f2ca16836d1534d31f417c3dce42cb64c150911e6da
  - document: section-ii.pdf
    page: 8
    sha256: 8450e05235c0b49f17df1ee06d36bccadab40e1a5b8619ae5dc19e5e56ddf2e4
  - document: section-ii.pdf
    page: 9
    sha256: 93e7ec9ad9d9b459a8e19c85a9ad367d3f6a3b9e676103d0bfb994fe0b2bf918
  - document: section-ii.pdf
    page: 10
    sha256: fc04093acc1c9b26176a1fb27b41465cc0bd1a86025dff0de28750a0753ab84c
  - document: section-ii.pdf
    page: 11
    sha256: 2f41ef37a263cc0d580bfe5cd7103519e9779218ae5c8d540e37a80bc9086f20
  - document: section-ii.pdf
    page: 12
    sha256: b700f336a4d32ce52117cbf12d462746d591246b2698b56adea4a38d7eb33f8a
  - document: section-ii.pdf
    page: 13
    sha256: 8ed85cfdc02affaa78cec1ae9860979dd499388ec2be63a92a7df220b10511be
  - document: section-ii.pdf
    page: 14
    sha256: 3b2f9c55c3f2ef1f65df24f992cf62160f5d93da8a8bb3f7d2592a6616d4121b
  - document: section-ii.pdf
    page: 15
    sha256: 9fde9e580f3e66c239e381e8dcedaa0b416e94b1a43a8db3f99df057d1bf49b6
  - document: section-ii.pdf
    page: 16
    sha256: 72ec0775e76dbf0dedfc44f83c967bd31a5116d4e06b62beda6fe7faee216403
  - document: section-ii.pdf
    page: 17
    sha256: b9c79a272199933bf2f6b835c505b57c785b30bc2b2551d2ba668c692efd1ea0
  - document: section-ii.pdf
    page: 18
    sha256: 2fcf9141d262907432ced993fec28e7cea10bef8c6c5e1a91730a1a19c22e9be
  - document: answer-sheet.pdf
    page: 1
    sha256: 066c7524e1bf0f21cc8f8da3a0f057422a64d06bd7b2590fede445153d9d5335
  - document: answer-key.pdf
    page: 1
    sha256: a6014d21073ce9c09e6884998b8fd7f632bcfa7e5e58f3d548dda5f035c97398
  - document: answer-key.pdf
    page: 2
    sha256: b817330089cfac263761346002dec10b76eee4a9c6a498702c52d676f8cd559c
  - document: explanations.pdf
    page: 1
    sha256: 0f92fcb554dc1839b2a095607fe069c655d1d83888df821bfe49084a6a7f0313
  - document: explanations.pdf
    page: 2
    sha256: f3bfb8708b91d445c3de0c66b191d5e497765073160fcecac8afeefdeb751950
  - document: explanations.pdf
    page: 3
    sha256: 6c144e6c1ccca0119e450a2eff1226f621b2d81369e5a7fea66ed31bf0791edb
  - document: explanations.pdf
    page: 4
    sha256: 5b78ba110b52c4d4b55ec8f46f610bbbc5763db93872278be72f67111918c28c
  - document: explanations.pdf
    page: 5
    sha256: d7b1beb3fa132c6ff7af37e9efd319b82193e464e0eaaa45b6836d3585675083
  - document: explanations.pdf
    page: 6
    sha256: 80465089f5a193ed955fb49682b0f0f3d6778b119b4d51a611cd5f978afdc311
  - document: explanations.pdf
    page: 7
    sha256: 24966f8c378d52b729d787233749465340484e0ef0ad0e4be5d9e4053de97699
  - document: explanations.pdf
    page: 8
    sha256: 3f8f1f0f1cded16d60334be32fda0c6ebcd126aa427f79b6ce54adab88200357
  - document: explanations.pdf
    page: 9
    sha256: f721b7e32421c64d1b5b3764b4bfc5f1d30fca0e36c0759f571a4fec428a0551
  - document: explanations.pdf
    page: 10
    sha256: 53ed6aaf4e8d170e00ad035755ed13145c80e5dc0fbbb8ff6f5a2a8384e2c497
  - document: explanations.pdf
    page: 11
    sha256: c3d6ffe70736b324e62f93cca91429e20aa361ee24851d9d4b97ebb949a8ef22
  - document: explanations.pdf
    page: 12
    sha256: 816d8b22dad959e53de7680a771b21889407039ced55f66a645da57903f51a60
  - document: explanations.pdf
    page: 13
    sha256: 7d0b2f3ec93ab056370cb208d422501724d2b33463f150180d5ebe926a399467
  - document: explanations.pdf
    page: 14
    sha256: 2e101d26700ab87c298a95a3b04c6acecabff8d543bd751e1ebcd53a3df5cf7a
  - document: explanations.pdf
    page: 15
    sha256: a7fc15da74162c2d2720cc9f0dcb5a8ef7aed2c9d395cfa2f59c3083098c9846
  - document: scoring-guidelines.pdf
    page: 1
    sha256: 0bb572cdcabcc998d5a85993f01c99ed1f2e74b0c63f5b1523702535ef2dd2c5
  - document: scoring-guidelines.pdf
    page: 2
    sha256: ea43d4a903f1cbf01f86d981757720137814bb589bfdbca4dca52bf6eb36ffa3
  - document: scoring-guidelines.pdf
    page: 3
    sha256: ae8ba4fe3e3dd057bf6aee79ee63c158c463c4dad490712dd30a7893fedb8087
  - document: scoring-guidelines.pdf
    page: 4
    sha256: c666e59c6909fbf346501b1f7a11bbbdd4630ee07dd9f32d3613e26106c4675d
  - document: scoring-guidelines.pdf
    page: 5
    sha256: a36933653021cd2dcfa69dbbc7286125e1811f64bfc9713d4ad160d251f473b1
  - document: scoring-guidelines.pdf
    page: 6
    sha256: 6b60b9c08cf8f6466b725529c969fc77ea5248f1e60c0cb454a2716c3cb1bc96
  - document: scoring-guidelines.pdf
    page: 7
    sha256: 4e65d012e1b2f673e97fa30337c556c2f0a5c85147f87b2d86cd356d7a7c2d2f
  - document: score-worksheet.pdf
    page: 1
    sha256: 36e431f874707593a5d4d0eda431e8c36789479d77f4d6fcf9243dc734fe6b1b
```

</details>
