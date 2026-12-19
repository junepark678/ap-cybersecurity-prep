# Practice Exam 3 · Astra round 6

## Header

**Astra approves this revision.** No open or disputed Astra finding remains.

| Field | Value |
| --- | --- |
| Exam, stage, round | exam-3 · astra · 6 |
| Reviewer and date | gpt-6.3-astra · 2026-12-20 (Asia/Seoul) |
| Reviewed commit | `b7d43c2ccb5e6c5ce23c3ab4122a187a140732e8` |
| exam_hash | `5079ebc6658e8f5f50746f51f790b1b2428db5e143d3552196f9e2cf5ee172e9` |
| Scope | changed · exam-3-q49 · no changed pages · no removals |
| Whole exam | C5, C7 and C9 under P32 |

## Solve table

I saved the Section I choice and reasoning in the Astra bundle before opening either key, records, explanations, verification output or prior reviews. The saved solve table has SHA-256 `bdb5cd1e741851200af9a0ccf8dacdde0f2e2ed892ec71ecb226bab21ba811bb`.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 49 | exam-3-q49 | b24b6156662c | D | D | yes | agree | — |

The same workstation records drive connection at 14:07:10, process 418 starting one second later and that process erasing part.txt at 14:07:13. Autorun supplies a mechanism for D. The folder opens at 14:07:20, seven seconds after deletion and nine seconds after process start. A reverses the order. B substitutes a replacement copy for deletion. C needs an earlier document opening absent from the log. The question asks which account best fits the evidence, so the log need not prove causation on its own.

### Written response carried under P34

The unchanged FRQ hash is `58e39514a8a6c7afedaaa1296134c577770ca3351fc06f8db7c5bf84b57d3f61`. These are Astra round 2 scores before and after consulting the guidelines. No FRQ part required a new solve.

| Part | Decision | Before | After |
| --- | --- | --- | --- |
| A(i) | Approved name and build | 1/1 | 1/1 |
| A(ii) | Prevent loss of original detail | 1/1 | 1/1 |
| **A** | **Subtotal** | **2/2** | **2/2** |
| B(i) | Source and account pattern | 1/1 | 1/1 |
| B(ii) | Distinct-user alert | 1/1 | 1/1 |
| **B** | **Subtotal** | **2/2** | **2/2** |
| C(i) | Disguised preview tool | 1/1 | 1/1 |
| C(ii) | Public copy after exit | 1/1 | 1/1 |
| C(iii) | Approval and recurring scans | 1/1 | 1/1 |
| **C** | **Subtotal** | **3/3** | **3/3** |
| D(i) | No execute bits | 1/1 | 1/1 |
| D(ii) | Owner execute only | 1/1 | 1/1 |
| D(iii) | Group remains read-only | 1/1 | 1/1 |
| **D** | **Subtotal** | **3/3** | **3/3** |
| E(i) | Inbound rule misses outgoing request | 1/1 | 1/1 |
| E(ii) | Risk and limits of an allow record | 1/1 | 1/1 |
| E(iii) | TCP denial preserves UDP | 1/1 | 1/1 |
| E(iv) | Queue port remains allowed | 1/1 | 1/1 |
| **E** | **Subtotal** | **4/4** | **4/4** |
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
| **Overall** | **100** | — |

## Findings

### astra-r5-01 · Fixed

**C3 · minor · rules 3.8 and 3.9 · originally 1 point, now 0.** In round 5 the best-explanation stem had `judgment: false` and no runner-up. I compared `exams/exam-3/items/q49.yaml` against that revision and checked Section I p. 17, the answer key p. 2 and explanations p. 12. The record now sets `judgment: true` and identifies A. That alternative preserves the observed program and deletion. Its trigger fails because row 4 follows row 3 by seven seconds. The reason agrees with evidence A and D and the printed explanation. B changes the observed operation and C introduces an unsupported file opening, so A is the closest wrong answer. No tie remains.

No new finding or dispute. This was the only unresolved Astra entry.

## Coverage

### Q49 and the two sections

- **C1 and C2.** The four numbered system events use one host and date, a consistent process ID and increasing timestamps. Row 2 leaves the launch mechanism for the student to infer. Taught EK 4.1.C.4 explains why automatic execution on connection could lead to file loss. Tracing that route fits 1.B. There is no recipe for choosing the most plausible trigger from these observations. A medium, 61-second log question with no AI or shared stimulus fits slot 49.
- **C3.** All four options are parallel causal sequences, with two starting from connection and two from opening something. Free order preserves planned D. The misconception tags distinguish reversed chronology, replacement and an assumed document opening. The option evidence and student-facing discussion reject each for the reasons in the solve. Four of 60 keys are uniquely longest, excluding Q49.
- **C4.** I checked both sections, the avoid list and the other 4.1.C decisions. Exam 2 Q39 uses an inventory to infer an unpatched route, Exam 4 Q42 asks about unprotected firmware settings and Exam 5 Q11 compares listening services to filters. Each differs from Q49's original log-based trace in both task and evidence. Q6 uses tone-desk for an installation request. Q53 classifies programs by behavior. The FRQ attributes changes to a plug-in's helper on cel-forge. None gives away the drive trigger or depends on Q49.

### Whole form

I read Section I pp. 1–22 and Section II pp. 1–18, including all choices, shared exhibits, figure descriptions, six sources and fourteen prompts. I checked directions, manifest, plan, key grid, worksheet and compiled fields.

- **C5.** The 60 four-option items span 24 topics with 6/10/14/14/16 by unit and 18/23/19 by skill category. Q23, Q42, Q43 and Q45 assess AI output. The 40 stimulus questions use 13 logs, 10 configurations or tables, 8 messages or documents, 5 command outputs and 4 figures. Difficulty is 16 easy, 29 medium and 15 hard. The first eight avoid hard items. The quarters have 3/3/5/4 hard questions, with two shared sets helping in the third. The 6,119 words and 4,016 estimated seconds leave 13 minutes 4 seconds of the 80 minutes for marking and review. The printed grid agrees with all 60 compiled letters, 15 each. The only triple, C at 17–19, spans a web log, control functions and permission bits.
- **C5 and C6.** The ten-minute break leads to one 50-minute render workstation analysis. Its six sources in order, verbs, skills and 2/2/3/3/4 points match the plan. D(ii) combines the launch requirement in S1 with S2's mode. E(i) requires S5 rule direction and the S6 outbound record. After a ten-minute source read the student has about 2.9 minutes per point, plausible given the short responses and one command. The worksheet uses 70% and 30%. R3 and R6 allocations are documented practice assumptions. The unchanged FRQ and guidelines retain C6.
- **C7.** Grouping by LO, task shape, evidence, direction, scenario and misconception gives 59 LOs, 13 shapes, 12 evidence kinds, four directions and 49 scenarios. The only repeated LO, 4.4.C, has D twice but tests playback contention at Q1 and false alarm rates and missed threats at Q12. Q32, Q37 and Q38 distinguish a known sample match, a change against the correct baseline and selection of a command result. The 16 set items use file ownership (19–21), approval codes (27–29), visitor records (34–36), a triage memo (42–45) and wireless inventory (50–52). Each decision stands on its own. The rehearsal setting at Q49 supplies no wireless facts for the next set. I found no repeated decision, interchangeable set or reliable key cue.
- **C9.** The registered fictional entities and addresses, inert logs and defensive questions stay within scope. The question sections contain no answer, explanation, assessment tag or scoring rule. All calibration anchors are `none`. Verification reported 15 computed and 45 conceptual items including Q49. The FRQ check reported five computed and nine judgment-only points.

### Presentation

For C8, `council next` returned `pages: []` and `removed_pages: []`. I independently compared all 66 document, page and digest rows with Astra round 5. Every row matches. The only Q49 edits are the judgment field and runner-up block, both outside the printed text.

The carried coverage is Section I 1–22, Section II 1–18, answer sheet 1, answer key 1–2, explanations 1–15, scoring guidelines 1–7 and score worksheet 1. I did not repeat the raster review or re-solve unchanged items.

### Gate evidence

I used the clean index certified at `13f1685` after checking the wall log and confirming the relevant files were unchanged. I used the calibration profile only for fit. No external comparison was part of this round.

| Check | Result |
| --- | --- |
| Revision gates | verified-content/guard published on b7d43c2ccb5e6c5ce23c3ab4122a187a140732e8. Under the light verification instruction these stand for the full suite and guard. I ran setup for tooling and did not run `make check`. |
| Form and bank | Validation, verification, blueprint check, complete conformance and complete key checks passed. I ran the five-form checks as well to cover the reading mean and grid distances. FRQ check and gate passed. |
| Duplication and leakage | I read both generated reports. Across 385 items and 70 FRQ parts there were zero failing, waived or reported pairs and zero leak candidates. |
| Records and print | Compile and compile check passed. The exam README recount and refresh left the counts and hashes unchanged. Seven README tests passed. The container render passed 42 checks. Separate PDF qualification, recheck and all 75 checksums passed with the same page inventory. |
| Safety and style | Registry, safety and style passed. The three length warnings concern only fx-verify Q02, Q08 and Q09. |
| Root README | The inventory check confirmed 5 guides, 85 topic items, 24 topic and 100 generated worksheets, 300 exam items, 5 FRQs, 5 print manifests and no released forms. Pilot compilation, rendering and both rechecks passed. |
| Fixture rehearsal | Offline Podman qualification passed for fx-full and study. The 12 scanner tests and nine study PDF tests passed. Release build and check verified 173 ZIP members including 35 exam PDFs, 136 study PDFs and one combined key. Nothing was released. |
| Council | `council check` passed. `council status` shows Astra satisfied, no missing items or unresolved Astra findings, and the form awaiting later stages. |

## Ledger entry

The new row covers only exam-3-q49. The other 59 MCQs and the FRQ retain full Astra solves at their current hashes. The snapshot is [hashes-astra-r6.json](hashes-astra-r6.json).

<details>
<summary>Round 6 with the full 66-page inventory</summary>

```yaml
- stage: astra
  reviewer_model: gpt-6.3-astra
  date: '2026-12-20'
  exam_hash: 5079ebc6658e8f5f50746f51f790b1b2428db5e143d3552196f9e2cf5ee172e9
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
  - id: exam-3-q49
    hash: b24b6156662c90eaaf4787a335e12ed3fd00ecf83f1264e0de8533fb7d92e724
    full_solve: true
  findings:
  - id: astra-r5-01
    status: fixed
    item: exam-3-q49
    criterion: '3'
    summary: Q49 now records a best-explanation judgment and rules out A because the folder opened seven seconds after deletion.
  report: reviews/exam-3/astra-r6.md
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
    sha256: 61bc54f21c83a5def8eeb83a0c5644747cccb0272965845116f96c0a74616e6e
  - document: section-i.pdf
    page: 6
    sha256: 717d2908478f7b65ca994de4eca5c55a04afa6fdf07f30cb245214dac6046302
  - document: section-i.pdf
    page: 7
    sha256: 1d703dea7c9cc53a4a1a0cab7151e6f67bdbaefc37675e911868acccc5620007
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
    sha256: 2ade86c9d463020683b66f7e53b4d73b60cece68c86ad57f65ce445f4e99ba98
  - document: section-i.pdf
    page: 14
    sha256: 4728d1e29fde4f06b2e6c083f95626eca1bed619846badbbf0574d57a1f38bf4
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
    sha256: d8a3cc48b0f3221b7be8179646d24718821ea6afff86d224d4a1455deb62ce42
  - document: section-i.pdf
    page: 20
    sha256: a7e8631ffa93efa18664a6111ee4a6ee380805ff748ad2a345bf4b513a8fb2ef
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
    sha256: 8078229bea4c15cda6c6e20d1f528492c0056e7beab49f68b6ea4ff4260b1dd3
  - document: explanations.pdf
    page: 5
    sha256: d7b1beb3fa132c6ff7af37e9efd319b82193e464e0eaaa45b6836d3585675083
  - document: explanations.pdf
    page: 6
    sha256: f73aa2b7ac1116599589a081380c8c767e6c7d5296cbc46fb926d841630416c6
  - document: explanations.pdf
    page: 7
    sha256: 24966f8c378d52b729d787233749465340484e0ef0ad0e4be5d9e4053de97699
  - document: explanations.pdf
    page: 8
    sha256: 3f8f1f0f1cded16d60334be32fda0c6ebcd126aa427f79b6ce54adab88200357
  - document: explanations.pdf
    page: 9
    sha256: 37e9699f33d30f2f22e42d0bc35687bdfcd4188c3c61ba16d6473cf6f29f9069
  - document: explanations.pdf
    page: 10
    sha256: 637c7576b11a04eeefc30530344f60ac7bb86e1f7774577335c579aaaa86f288
  - document: explanations.pdf
    page: 11
    sha256: c3d6ffe70736b324e62f93cca91429e20aa361ee24851d9d4b97ebb949a8ef22
  - document: explanations.pdf
    page: 12
    sha256: 816d8b22dad959e53de7680a771b21889407039ced55f66a645da57903f51a60
  - document: explanations.pdf
    page: 13
    sha256: b5a6c5f96ce162a990c725e6ea1837d87837d4ba9e2da648688d67a33d247994
  - document: explanations.pdf
    page: 14
    sha256: d29febcf0306414dd2eb7013c1e9c779bdb52c50eec8719c0a1cc377b1a7789f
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
