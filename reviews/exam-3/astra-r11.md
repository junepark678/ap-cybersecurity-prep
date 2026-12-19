# Practice Exam 3 · Astra round 11

## Header

| Field | Value |
| --- | --- |
| Exam and stage | exam-3 · astra · round 11 |
| Reviewer and date | gpt-6.3-astra · 2026-12-20 |
| Candidate for #53 | `7e183098a07739584e37fae481d60731905a4b91` |
| exam_hash | `1d5016e23200190e52b52410bc0b141030a037de83682135715240b4bbb275cf` |
| Scope | changed · exam-3-q38 and exam-3-q56. Also checked Q40's private note under C9. |
| Pages | Section I p. 20 and explanations pp. 9, 14 and 15. No removals. |
| Whole exam | Reassessed C5, C7 and C9 under R16. |

## Solve table

I saved the answers and reasoning below from the Astra Section I booklet before opening the key, records, plan, earlier reports, ledger or verification output. The saved solve table has SHA-256 `2479f06089a59b6799deb1f37a58a401c090109d07d40522900c43f7ee569d12`.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 38 | exam-3-q38 | b2ecdcb3554b | A | A | yes | agree | — |
| 56 | exam-3-q56 | b3d1f5abb582 | D | D | yes | agree | — |

**Q38.** The command omits the algorithm selector. Its 40 hexadecimal characters are consistent with the default output. The monitor expects SHA-256. A mismatch between these results cannot establish a file change. A selects the algorithm the baseline needs. B assumes a valid comparison, C changes the shell alone and D computes a different digest.

**Q56.** Setup plus two fees gives P = $7,000 + $1,000 = $8,000, R = $1,000 + $8,000 = $9,000 and Q = $3,500 + $7,000 = $10,500. Signature, anomaly and hybrid rank in that ascending cost order. The highest annual fee belongs to R, but Q has the highest two-year cost. A drops setup. B stops after one year. C reverses the two upper methods despite getting the amounts right. D gets both steps right.

### Unchanged Section II

I checked the [original Astra response and scores](astra-r2.md#section-ii-response-and-scores) against the current guidelines. P34 carries that full solve at `58e39514a8a6c7afedaaa1296134c577770ca3351fc06f8db7c5bf84b57d3f61`. The columns retain the scores before and after opening the guidelines in that round.

| Part | Evidence or decision | Before | After |
| --- | --- | --- | --- |
| A(i) | One list entry matches name and build | 1/1 | 1/1 |
| A(ii) | Blocking the install prevents loss of original detail | 1/1 | 1/1 |
| **A** | | **2/2** | **2/2** |
| B(i) | Six accounts in ten seconds plus the audit | 1/1 | 1/1 |
| B(ii) | Count distinct users per source over a short interval | 1/1 | 1/1 |
| **B** | | **2/2** | **2/2** |
| C(i) | Preview function disguises harmful behavior | 1/1 | 1/1 |
| C(ii) | S3 row 16 records disclosure after preview closes | 1/1 | 1/1 |
| C(iii) | The scheduled scan precedes installation | 1/1 | 1/1 |
| **C** | | **3/3** | **3/3** |
| D(i) | All three execute bits are clear | 1/1 | 1/1 |
| D(ii) | Add owner execute alone | 1/1 | 1/1 |
| D(iii) | Group retains read only | 1/1 | 1/1 |
| **D** | | **3/3** | **3/3** |
| E(i) | Rule 1 misses the outbound request and rule 4 allows it | 1/1 | 1/1 |
| E(ii) | The decision establishes exposure without proving delivery | 1/1 | 1/1 |
| E(iii) | Preserve UDP status under rule 2 | 1/1 | 1/1 |
| E(iv) | Queue port stays covered by rule 3 | 1/1 | 1/1 |
| **E** | | **4/4** | **4/4** |
| **Total** | | **14/14** | **14/14** |

## Scores

| Criterion | Score | Findings lowering the score |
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
| **Overall** | **100** | Minimum of C1–C9 |

## Findings

All three [round 10 findings](astra-r10.md#findings) move from open to fixed. No new findings. The two withdrawals and the fixes from rounds 1, 4 and 5 stand.

### astra-r10-01 · Q56 · C3 · Major · fixed · 4 points restored

I compared [the options, evidence and explanation](../../exams/exam-3/items/q56.yaml#L24) with Section I p. 20 and explanations p. 14 under rules 3.3–3.5. Each choice fits one line, contains 16 words and gives a verdict followed by R and Q, each with a method and an amount. Visible lengths are 75, 76, 76 and 74 characters. The old shortcut of looking for two assignments and dollar totals is gone.

| Feature | A | B | C | D |
| --- | --- | --- | --- | --- |
| Claim | Correct | Wrong | Correct | Wrong |
| R | Hybrid $8,000 | Signature $5,000 | Hybrid $9,000 | Anomaly $9,000 |
| Q | Anomaly $7,000 | Anomaly $7,000 | Anomaly $10,500 | Hybrid $10,500 |

There is no convergence on D. The verdict splits evenly. C and D repeat both correct figures. The most frequent R label is hybrid (A and C), and the most frequent Q label is anomaly (A, B and C). D alone calls Q hybrid, but B alone calls R signature. These differences are competing assignments in the same format. The figures alone leave C and D, and rejecting the manager alone leaves B and D. The cost ranking resolves the choice.

### astra-r10-02 · Q38 · C3 · Minor · fixed · 1 point restored

I checked [option C and its evidence](../../exams/exam-3/items/q38.yaml#L33), the explanation, Section I p. 13 and explanations p. 9 against rule 6.1 and EK 5.6.D.2. Both passages now address the result C promises. Rerunning the same command in PowerShell still omits `-a 256`. The indexed PowerShell example uses a different command. This directly explains why the proposed rerun fails.

### astra-r10-03 · Q40 · C9 · Minor · fixed · 1 point restored

I checked [the private note](../../exams/exam-3/items/q40.yaml#L80) against the record, Section I p. 14 and explanations p. 10 under P15 and the [hash contract](../../docs/contracts.md#hashes). The alert occurs in row 2, the failures continue in rows 4–5 and row 6 shows a passive sensor receiving a copy. The note gives the printed order 1, 2, 3, 6 and D for row 6. The nonexistent row 7 is gone. The note is excluded from the hash and the student package.

## Coverage

I followed ROOM-CLEAN. The relevant specs have no diff from the wall log's certified revision `13f1685`. I compared [round 10's hashes](hashes-astra-r10.json), the full-solve history and the current build. Exactly two standalone hashes changed. The other 58 MCQs and the FRQ have same-stage full solves at their current hashes. No shared stimulus or manifest changed. I read both student sections, the key, explanations and evidence, scoring material, directions and the changed records. I did not re-solve unchanged items or score the entire batch.

### Changed decisions · C1–C4

- Q38 uses EK 5.6.D.2 and skill 3.A to diagnose why the monitor cannot yet detect a content change. The terminal and missing option support medium difficulty and 60 seconds. The indexed command suffices without knowing the default algorithm's name. The choices span 67–81 characters.
- Q56 uses EK 3.5.D.2 and skill 3.C to evaluate the cost of detection. Combining three two-year totals with the method ranking supports hard difficulty and 92 seconds. The 145 words include four closely parallel choices. The student has time to compare the two recurring amounts and check the ranking.
- Both are original, free-order, non-AI items at their planned letters. Each asks for a determinate conclusion, so `judgment: false` and no runner-up fit. Misconception tags track the rejected readings above. The verification catalogue has no recipe for diagnostic validity of this command or ranking the three bids by method. The digest and console-budget hooks answer different questions. I worked through both decisions independently.
- I read both duplicate and leak reports, the calibration avoid list and the relevant [batch findings and decision rows](../batch/opus-r1.md#findings). Neither a collision inference nor the missed-alert tradeoff in the avoid list decides these items. No set, standalone or FRQ text supplies the missing selector or the three-way cost order.

| Prior batch decision | Current comparison across forms |
| --- | --- |
| Q38 · batch-opus-r1-08 | The utility-by-file grid is gone. Exam 4 Q57 still requires a utility and target file. Here one file is fixed and the issue is the validity of an observed mismatch. Exam 1 Q60 concerns a rename, Exam 2 Q46 a required revision and Exam 5 Q43 the time of a change. |
| Q56 · batch-opus-r1-02 | The budget cutoff and novel-threat requirement are gone. Exam 4 Q10 justifies affordable coverage. Q56 tests a claim about unlabeled prices. The other 3.5.D decisions concern fatigue, attributable loss, traffic volume and alert workload in Exams 1, 2, 4 and 5 respectively. Their 3.5.C items also require different evidence. |
| Q40 · batch-opus-r1-11 | The paired-alert decision remains absent. Exam 5 Q46 attributes a block using timing and source. Exam 2 Q11 gives an inline device and asks what it can do. Q40 works back from continued events to one sensor's mode. Exam 1 Q11 correlates events and Exam 4 Q15 selects a log source. |

I found no new collision in the affected cells. These checks leave batch finding ownership with the batch reviewers.

### Construction and scoring · C5 and C6

The manifest, directions, answer sheet, key and worksheet agree on 60 four-choice questions in 80 minutes, a 10-minute break, and one written question in 50 minutes. The worksheet weights 60 and 14 raw points at 70% and 30%. Its 37 and 9 example rounds to 62.45%. I treated the R6 allocations and R3 written split as practice assumptions.

| Check | Recount and assessment |
| --- | --- |
| Coverage | Units 6/10/14/14/16. All 24 topics have 1–5 questions. Skill categories 18/23/19 meet the letter minima. Four AI reviews appear at Q23, Q42, Q43 and Q45. |
| Sources | 13 logs, 10 tables or configurations, 8 messages or documents, 5 command outputs, 4 figures and 20 stem-only questions. Five sets cover 16 questions. |
| Demand | The plan labels 20 each for recognition, application and judgment. Difficulty totals are 16 easy, 29 medium and 15 hard. The first eight have no hard item. Hard counts by quarter are 3/3/5/4. |
| Load and pace | 6,217 words against a five-form mean of 6,208.2. Stems and choices average 71.7 words. Quarter estimates of 965, 970, 1,061 and 1,011 seconds total 4,007. The 793 seconds left for checking and transfer allow for the heavier Q55–56 pair. This is an estimate without student timing data. |
| Keys | 15 each. Only Q17–19 reach a run of three. No prohibited period or single-letter set. Distances from Exams 1, 2, 4 and 5 are 47, 44, 44 and 45. The key is uniquely longest in 5/60 items, Q20, Q25, Q39, Q42 and Q59. |

The workstation, six sources, prompts, verbs, skills and 14 one-point criteria match the FRQ plan. S1 and S3 jointly support A(ii). S2's owner-only execute change takes 640 to 740. Comparing S5 with S6 distinguishes direction, protocol and port in E. The guidelines preserve independent credit for the command and the later comparisons. The split remains 2/2/3/3/4.

### Within-form diversity · C7

I grouped the 60 records by objective, task, evidence, direction, scenario and misconception, then compared the actual decisions and letters. There are 59 objectives, 13 task shapes, 12 evidence kinds, four directions, 49 scenarios and 179 distinct misconception tags. Only 4.4.C repeats. Q1 explains playback delay and Q12 predicts a miss from comparative rates. I found no reliable content-to-letter pattern. Even the consecutive evaluations at Q55–57 switch from a diagram of access controls to bid arithmetic to a performance table.

The five sets use different evidence for each decision. Q19–21 use permission change, signed-in membership and owner coverage. Q27–29 use separate codes, an existing session and a fabricated request. Q34–36 separate movement, awareness and physical control. Q42–45 test triage, cleaning input, checking type and response time. Q50–52 use profile settings, a look-alike broadcast and a directory exposure. Each can be answered with its neighbors covered.

Q32 matches a known sample, Q37 identifies a valid comparison and Q38 diagnoses a failed comparison. Q54 supplies no command syntax. Q7 and Q47 use traffic demand and device priority, leaving Q56's ranking unstated. The written question uses separate evidence for control selection and timing. No new answer leak or interchangeable task emerged.

### Presentation · C8

I compared all 66 inventory rows with the previous round. I inspected every changed page as a full-page PNG at 150 dpi. Prior Astra inspection carries for the other 62.

| Document | Content reviewed | New visual inspection |
| --- | --- | --- |
| Section I | 1–22 | 20 |
| Section II | 1–18 | — |
| Answer sheet | 1 | — |
| Answer key | 1–2 | — |
| Explanations | 1–15 | 9, 14–15 |
| Scoring guidelines | 1–7 | — |
| Score worksheet | 1 | — |

On Section I p. 20 the Q55 paths and crossbars match the alternative text. The bid amounts align cleanly below the figure question. Explanation p. 9 fits all four Q38 evidence lines. Page 14 holds complete Q55–57 entries, and p. 15 begins at Q58 and finishes at Q60. All letters and references agree with the records. No clipping, split entries, missing symbols or production language appeared.

### Other findings and checks · C9

I checked the fictional names, addresses, files, private notes and the separation of the compiled package. All calibration anchors are `none`. The package puts keys, explanations, alignment and scoring under `answers` and omits private notes. I found introductory defensive interpretation and original scenarios within the permitted inputs.

| Check | Result |
| --- | --- |
| Build | Python 3.12 setup and offline Debian TeX compile and render passed. All seven bundle files matched the render. The second Exam 3 qualification reproduced the page inventory byte for byte. |
| Five exam READMEs | Individual validate, verify, complete blueprint and key checks, compile, compile recheck and statistics passed. The documented refreshes left the sources unchanged. All seven README tests passed. |
| Verification | Scripted/conceptual MCQ counts in form order were 21/39, 14/46, 15/45, 11/49 and 21/39. Both changed items appear on Exam 3's conceptual list. FRQ check and gate passed with five scripted and nine judgment-only criteria here. |
| Bank | Blueprint check and joint complete conformance and keys passed. Duplicate and leak reports covered 385 items and 70 FRQ parts, with zero failing, waived or reported pairs and zero leak candidates. |
| Guard and lint | Guard passed with generated files outside the tree. Registry, safety and style passed. Only fixture fx-verify Q02, Q08 and Q09 raised length warnings. |
| Tests | 59 passed across Exam 3 evidence, access and integrity, and routes. Plans and blueprint freeze passed 119 tests. The verification suites passed 2,118 tests. |
| Print | All five qualification scripts and checksum checks passed, with 74, 75, 75, 77 and 77 files in form order. |
| Root README | Inventory check confirmed 5 guides, 85 drills, 124 worksheets, 300 MCQs, 5 FRQs, 5 print manifests and 0 released forms. Pilot compile, render and rechecks passed. Fixture and study proofs passed render and recheck. The local rehearsal built and checked 173 ZIP members including 35 exam PDFs, 136 study PDFs and one combined key. |
| Limits | The light verification brief excludes `make check`. This candidate has no published statuses. The orchestrator runs the full local gate before merge. |

## Ledger entry

The [snapshot](hashes-astra-r11.json) accompanies one new [ledger round](ledger.yaml). All six ledgers validate. Astra has no outstanding solves, whole-exam coverage, findings or scores. Opus is next and Fable remains pending at this hash.

<details>
<summary>Round 11 ledger entry</summary>

```yaml
- stage: astra
  reviewer_model: gpt-6.3-astra
  date: 2026-12-20
  exam_hash: 1d5016e23200190e52b52410bc0b141030a037de83682135715240b4bbb275cf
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
  - id: exam-3-q38
    hash: b2ecdcb3554b3dd9ca3169bd39b1bcccec7fb6d9e5623be76236b007791383f3
    full_solve: true
  - id: exam-3-q56
    hash: b3d1f5abb582f5420f04cafabdb11ee25560cac59845a07c93ac67b448714128
    full_solve: true
  findings:
  - id: astra-r10-01
    status: fixed
    item: exam-3-q56
    criterion: '3'
    summary: All four choices have the same two bids and two amounts. C and D share the correct totals and require different method rankings.
  - id: astra-r10-02
    status: fixed
    item: exam-3-q38
    criterion: '3'
    summary: The evidence for C and the explanation now show why a shell change leaves the algorithm option missing.
  - id: astra-r10-03
    status: fixed
    item: exam-3-q40
    criterion: '9'
    summary: The private note now identifies the passive status in row 6 and matches the printed choices and key.
  report: reviews/exam-3/astra-r11.md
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
    sha256: f7cb132007dfa1492b11e6f4b73ac96ee5cbc6bad68181ef0227e754f8953fe4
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
    sha256: f91a9a3dc90eec1b045cddb1b952dc0588c2b1579b8f6a0b1c40a6d7acbf46d2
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
    sha256: 4179de6dc9c4f2b95aeb6405f3c13117e7bf8046190720dfe938c179d91e4428
  - document: explanations.pdf
    page: 15
    sha256: 649d9beed68f32b41e87aeb97ed09f9c0044bed9ef1036cb88ce75e06dee8ac7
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
