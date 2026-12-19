# Practice Exam 3 · Astra round 9

## Header

| Field | Value |
| --- | --- |
| Exam, stage and round | exam-3 · astra · 9 |
| Reviewer and date | gpt-6.3-astra · 2026-12-20 |
| Reviewed commit | `2357143eb7cf7e45aa1cd80bb810698ac540c8d5` |
| exam_hash | `ac8bf098d127fdd6af6d70f05de87d2b9997ffc842b14f8ded36fe840d88959e` |
| Scope | changed · exam-3-q15 and exam-3-q53 · Section I pp. 5 and 19 · explanations pp. 4 and 13 · no removed pages |
| Whole exam | C5, C7 and C9 under R16 |

## Solve table

I solved both items from the new Astra booklet and saved the answers and reasoning in `solve-table.yaml` before opening the key, item files, verification output, blueprints, ledgers or reports. The saved table has SHA-256 `088ca42448acee0d74878cf2713a1c4862c7ffca30c9ddc0ef5bd12197c7c0b0`.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 15 | exam-3-q15 | 8600d4b7b9a8 | A | A | yes | agree | — |
| 53 | exam-3-q53 | 4aaa82f6c8e6 | A | A | yes | agree | — |

**Q15.** All four candidates use inbound TCP 443 to the named library. Rule 2 permits 10.53.6.57 inside 50–69. The gap between 69 and 80 puts 10.53.6.74 under the default denial. Rule 1 explicitly denies 10.53.6.126. The last octet of 10.53.8.91 fits 80–99, but the third octet differs from every rule, so the default denial applies again.

**Q53.** The date controls when the deletion occurs, identifying a logic bomb. Control of the operating system while concealing files and processes identifies a rootkit. B swaps those behaviors. C would require evidence of propagation and D would require evidence of monitoring users.

### Unchanged FRQ

The [Astra round 2 solve](astra-r2.md#section-ii-response-and-scores) carries under P34 at `58e39514a8a6c7afedaaa1296134c577770ca3351fc06f8db7c5bf84b57d3f61`. The before and after columns refer to that solve's comparison with the guidelines.

| Part | Evidence or action | Before | After |
| --- | --- | --- | --- |
| A(i) | Match both fields on the approved list | 1/1 | 1/1 |
| A(ii) | Prevent the loss of detail in 14 originals | 1/1 | 1/1 |
| **A** | | **2/2** | **2/2** |
| B(i) | Identify spraying from six accounts and a common guess | 1/1 | 1/1 |
| B(ii) | Alert on distinct accounts per source in a short window | 1/1 | 1/1 |
| **B** | | **2/2** | **2/2** |
| C(i) | Link the apparent preview tool to a destructive helper | 1/1 | 1/1 |
| C(ii) | Trace the public copy after exit to spool[518] | 1/1 | 1/1 |
| C(iii) | Combine approval with a later scan | 1/1 | 1/1 |
| **C** | | **3/3** | **3/3** |
| D(i) | Check all three execute bits | 1/1 | 1/1 |
| D(ii) | Add execute for celops alone | 1/1 | 1/1 |
| D(iii) | Retain group read access without write | 1/1 | 1/1 |
| **D** | | **3/3** | **3/3** |
| E(i) | Find the direction mismatch and the permit in rule 4 | 1/1 | 1/1 |
| E(ii) | Explain exposure and the limits of an allow log | 1/1 | 1/1 |
| E(iii) | Protect UDP status with a TCP-specific denial | 1/1 | 1/1 |
| E(iv) | Trace TCP 4740 through rule 3 before and after the change | 1/1 | 1/1 |
| **E** | | **4/4** | **4/4** |
| **Total** | | **14/14** | **14/14** |

## Scores

| Criterion | Score | Finding ids |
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

No new findings. Astra had no open or disputed Exam 3 findings. `astra-r1-01` and `astra-r1-02` remain withdrawn. `astra-r1-03` through `astra-r1-17`, `astra-r4-01` through `astra-r4-04` and `astra-r5-01` remain fixed. In particular, Q15 preserves ascending source order under the fixed option setting.

Both earlier batch defects are fixed in the Exam 3 content. The batch ledger retains its own status until the batch review.

- **batch-astra-r1-03 · Minor · originally −2.** Exam 2 Q54 requires precedence at inclusive endpoints. Its .23 survives an overlapping denial. Exam 3 Q15 has disjoint ranges, no candidate on a boundary and no dependence on row order. Its three rejected sources test a gap, a matching deny and a different third octet. Both tables still permit the correct source under rule 2, but choosing the endpoint of that rule no longer works here.
- **batch-astra-r1-07 · Minor · originally −1.** Exam 1 E(i) uses S6 rows 5, 7 and 8 to link encryption and a demand for payment to ransomware. Q53 now tests the trigger and concealed control. Neither decision uses a demand, encryption or a decryption key.

## Coverage

### Changed items and cross-exam comparisons

I used the certified framework, skills, scope, calibration and exam format. Their contents match the wall log's `13f1685` certification. I checked `council next` against the prior Astra hashes. The other 58 MCQs and the FRQ all retain full Astra solves at current hashes. I did not solve them again.

**C1–C3.** I compared both independent results with the printed key, explanations, four evidence lines and misconception tags for each item.

- Q15 uses 3.4.B.3 and skill 2.C to assess what the rule set permits. The six columns follow the network firewall grammar. All ranges and the default are printed. The hard slot allows 95 seconds for the full address and action checks across four candidates, including two distinct default cases. The packet hook agrees with the hand trace. The fixed source addresses increase numerically. The option lengths are 49, 49, 50 and 49 visible characters.
- Q53 uses 4.1.B.2 and skill 1.A to name two threats from the risks they create for the studio. Both behaviors and the distinctions from worms and spyware are taught. This paired recognition task fits the medium slot at 60 seconds. No verification recipe decides a malware classification from prose. The parallel pairs in free order measure 54, 54, 48 and 52 characters. A and D share the first classification, and A and C share the second, so each clue matters.
- Both are standalone, with planned A, no AI assistance and no ranking or tie to justify a runner-up. Each wrong option corresponds to the stated error. I found no grammatical cue or unique length advantage. Only Q20, Q39, Q42 and Q59 have a uniquely longest key across the form.

**C4.** Both original fingerprints and scenarios match the printed decisions. The calibration avoid list's Q04 calls for an access-restoring rule swap. No swap or overlap occurs here, and the list contains no corresponding pair of malware behaviors. I checked both affected LO rows against current items and searched the other forms for related decisions outside those rows.

| LO | Exam 1 | Exam 2 | Exam 3 | Exam 4 | Exam 5 |
| --- | --- | --- | --- | --- | --- |
| 3.4.B | Q33 selects an outbound service by direction, protocol and port for a fixed client | Q54 predicts the effect of an inserted denial at overlapping endpoints | Q15 infers a missing source from disjoint ranges and actions | Absent | Q30 finds a rule completely covered by an earlier rule |
| 4.1.B | Q1 infers autonomous spread from successive devices. E(i) uses a payment notice | Q57 classifies execution in memory through a utility | Q53 pairs date-triggered deletion with concealed OS control. C(i) identifies a Trojan from an apparent preview function and a linked harmful task | Absent | Q5 locates the log row proving disguised installation |

Each changed MCQ differs from the other same-LO MCQs in at least two of task shape, evidence and direction. Among the other FRQs, the firewall decisions concern precedence, narrowing a range, correcting a service port or adding a missing permit. None reconstructs this missing source. No new collision surfaced. Within Exam 3, Q39 chooses an enforcement point and rule, Q58 places segment firewalls and E traces outbound services. Q49 traces deletion to autorun when a drive connects. None supplies either new answer. I checked the sets separately and together and searched both sections, including figure descriptions, for disclosures.

### Whole exam

**C5.** The directions, manifest and sheet give 60 four-choice questions in 80 minutes, a 10-minute break and one 50-minute FRQ. I matched all 60 printed keys with the records, CSV and compiled answers. Each letter appears 15 times, with one triple at Q17–19. The grid differs from Exams 1, 2, 4 and 5 in 47, 44, 44 and 45 positions respectively. The worksheet uses 70% and 30% with denominators 60 and 14.

The 24 topics cover all units in a 6/10/14/14/16 split. Skill categories count 18/23/19. Q23, Q42, Q43 and Q45 review AI output. The 40 stimulus-backed questions use 13 logs, ten tables or configurations, eight messages or documents, five command outputs and four figures. The plan assigns 20 slots to each demand level. Difficulty counts are 16 easy, 29 medium and 15 hard. The first eight have no hard items and the quarters have 3/3/5/4. The third quarter shares substantial reading across two sets. At 6,132 words and 4,019 estimated seconds, the form leaves 781 seconds for marking and review. This is a pacing estimate under R6, without student trial data.

**C5 and C6.** The render workstation, six sources in table/table/log/log/table/log order and all 14 subparts match the plan by verb, skill, LO, source and point. The R3 split of 2/2/3/3/4 is a project assumption. Ten minutes to read leaves about 2 minutes 51 seconds per point. S1 row 3 and S2 row 1 require only owner execute, changing 640 to 740 with `chmod u+x render.sh`. S6 row 2 and S5 rule 4 support the direction diagnosis. The scoring guidelines allow equivalent answers and preserve independent credit. C6 carries under P34.

**C7.** Grouping the records yielded 59 LOs, 13 task shapes, 12 evidence kinds, four directions, 49 scenarios and 179 distinct misconception tags. Q1 and Q12 share 4.4.C and D but ask about playback contention and competing detectors' miss rates respectively. The five shared scenarios cover 16 questions. Q19–21 distinguish permissions, attribution and transfer monitoring. Q27–29 use separate account, session and call facts. Q34–36 use route, awareness and entry control. Q42–45 move from triage to sanitization, type checking and response timing. Q50–52 use profiles, radio names and directory exposure. Each member works independently. The adjacent A keys at Q53–54 require different reasoning about malware and digest properties. I found no repeated decision, interchangeable set or predictable key by task.

**C9.** The registry assigns Highreed Conservatory, Celgrove Studio and the 10.53.0.0/16 block to Exam 3. The settings, logs, addresses, commands and figures support introductory defensive analysis. I found no live target, credential, operational attack instructions or evidence of borrowed material within the permitted inputs. All 60 anchors are `none`. The compiled package keeps keys, alignment, explanations and scoring in `answers`. Both question sections are free of those fields and production notes.

### C8 presentation

I read the text of all seven documents and checked the 66 page rows against the previous Astra inventory. I inspected all four changed pages at 150 dpi. Visual coverage of the remaining 62 pages carries under P33. There were no removals.

| Document | Text and hashes checked | New raster inspection |
| --- | --- | --- |
| section-i.pdf | 1–22 | 5, 19 |
| section-ii.pdf | 1–18 | — |
| answer-sheet.pdf | 1 | — |
| answer-key.pdf | 1–2 | — |
| explanations.pdf | 1–15 | 4, 13 |
| scoring-guidelines.pdf | 1–7 | — |
| score-worksheet.pdf | 1 | — |

The four rules, full addresses and options stay together on p. 5. The numbered log below remains legible. Page 19 finishes Q52 under the continuation heading and separates Q53 and Q54 clearly. Both explanation pages retain the question numbers, correct labels and all option evidence without clipping, broken lines or production notes.

### Verification

| Check | Result |
| --- | --- |
| Scope and environment | Python 3.12 setup passed. The offline Debian TeX container compiled and rendered Exam 3 with zero failures. Status, next and the Astra bundle agreed on the build. |
| Five exam READMEs | All five passed validation, verification, complete key and conformance checks, compilation and compile recheck. The statistics matched, refreshes left no edits and all seven README tests passed. |
| Scripted and conceptual MCQs | The respective counts for Exams 1 through 5 were 21/39, 14/46, 15/45, 11/49 and 22/38. Exam 3 ran Q15 and listed Q53 as conceptual. |
| Bank | Blueprint check, five-form complete conformance and five-form complete keys passed. I read both duplicate and leakage reports. Across 385 items and 70 FRQ parts there were zero failing, waived or reported pairs and zero leak candidates. |
| FRQ and content | FRQ check and gate passed, with five scripted and nine judgment-only points here. Guard passed with generated outputs outside the checkout. Registry, safety and style passed. Only fixture fx-verify Q02, Q08 and Q09 had length warnings. |
| Requested tests | `uv run python -m pytest -q tests/test_drafted.py tests/test_exam_plans.py` passed all 298 tests. |
| Print qualification | The five offline container runs passed rendering, recheck and SHA-256 verification of 74, 75, 75, 77 and 77 files respectively. Exam 3 reproduced the exact page inventory. All seven local PDFs matched their bundle copies. |
| Root README | The inventory check confirmed five guides, 85 drills, 124 worksheets (24 topic and 100 generated), 300 MCQs, five FRQs, five print manifests and zero released forms. Pilot compile, render and rechecks passed. Fresh fixture and study proofs passed render and recheck. The local rehearsal built and checked 173 ZIP members including 35 exam PDFs, 136 study PDFs and one combined key. Nothing was published. |
| Limits | Under the round's light verification instructions I did not run `make check`. No published statuses were supplied for this commit. The orchestrator owns the full local gate before merge. |
| Council | Ledger validation passed. Astra has full current coverage and no unresolved findings. Exam 3 awaits Opus and Fable at this hash. |

## Ledger entry

The [hash snapshot](hashes-astra-r9.json) covers the compiled exam. This round adds the two new full solves and the complete page inventory.

<details>
<summary>Astra round 9 ledger entry</summary>

```yaml
- stage: astra
  reviewer_model: gpt-6.3-astra
  date: '2026-12-20'
  exam_hash: ac8bf098d127fdd6af6d70f05de87d2b9997ffc842b14f8ded36fe840d88959e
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
  - id: exam-3-q15
    hash: 8600d4b7b9a87c7b1fc40d056098147364a9b55d398f9307acf85d30504ed6b8
    full_solve: true
  - id: exam-3-q53
    hash: 4aaa82f6c8e6dbf8851cb46f9b71c763ca9515c3f5c33fa789c055264f07dc4b
    full_solve: true
  findings: []
  report: reviews/exam-3/astra-r9.md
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
    sha256: 5f6f0c7052fc785adb6b914f1dfff462b3f9f75c5ce5018b8033cb7fb473b2ad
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
    sha256: 5b78ba110b52c4d4b55ec8f46f610bbbc5763db93872278be72f67111918c28c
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
    sha256: 2b18c7d3eef2e298a925313af725d53f38381b2bed50083de34d97badb0c80cf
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
