# Practice Exam 3 · Astra round 12

## Header

| Field | Value |
| --- | --- |
| Exam, stage and round | exam-3 · astra · 12 |
| Reviewer and date | gpt-6.3-astra · 2026-12-20 |
| Candidate for #53 | `1b974f15efd219f20f08d3ed7c18a02c391ec38c` |
| exam_hash | `2652418e05098a1ae0589e3b49bfdb02387a3fcca9cc84f33f91fa778980acff` |
| Scope from `council next` | changed · exam-3-q38 · Section I p. 13 · no removed pages |
| Whole exam | C5, C7 and C9 rescored under R16 |

## Solve table

I solved from the Astra booklet at 160 dpi and saved the answer and reasoning before opening the key, records, blueprint, ledger, reports or verification results. The saved solve table has SHA-256 `dfb09895f6eda0b513d5869d2ec9fe08bbf9f349e818694422ae2397a8fdf1de`.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 38 | exam-3-q38 | 9b1aacbb2a43 | A | A | yes | agree | — |

**Q38.** The monitor holds a SHA-256 baseline. The display shows plain `shasum music.txt`, with 40 hex digits consistent with its SHA-1 default. Even an unchanged file would give a mismatch across those algorithms. A supplies the missing `-a 256`. B treats the comparison as valid. C changes the shell alone. D specifies MD5. Only A produces a comparable digest.

### Section II carryover

P34 preserves the [Astra round 2 response](astra-r2.md#section-ii-response-and-scores) at `58e39514a8a6c7afedaaa1296134c577770ca3351fc06f8db7c5bf84b57d3f61`. I checked that response against the current guidelines. The two columns retain that round's before and after scores.

| Part | Basis for credit | Before | After |
| --- | --- | --- | --- |
| A(i) | Match the name and build together | 1/1 | 1/1 |
| A(ii) | Preserve the originals by preventing the unlisted installation | 1/1 | 1/1 |
| **A** | | **2/2** | **2/2** |
| B(i) | Six distinct accounts in ten seconds and the independent audit | 1/1 | 1/1 |
| B(ii) | Count distinct accounts per source in a short window | 1/1 | 1/1 |
| **B** | | **2/2** | **2/2** |
| C(i) | The working preview conceals harm | 1/1 | 1/1 |
| C(ii) | S3 row 16 shows disclosure by the helper after preview exit | 1/1 | 1/1 |
| C(iii) | Combine approval with repeated scans given the installation time | 1/1 | 1/1 |
| **C** | | **3/3** | **3/3** |
| D(i) | No class has execute permission | 1/1 | 1/1 |
| D(ii) | Add owner execute to the script alone | 1/1 | 1/1 |
| D(iii) | The group keeps read access only | 1/1 | 1/1 |
| **D** | | **3/3** | **3/3** |
| E(i) | Direction excludes rule 1 and rule 4 allows the request | 1/1 | 1/1 |
| E(ii) | An allowed route leaves delivery unproven | 1/1 | 1/1 |
| E(iii) | A TCP restriction preserves UDP status | 1/1 | 1/1 |
| E(iv) | The queue uses a different port and retains rule 3 | 1/1 | 1/1 |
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

No new findings. Astra entered this round with no open or disputed findings. The three round 10 fixes stand, including the explanation for Q38 C.

### opus-r6-01 · C3 · Major · fixed in the candidate · no Astra deduction

The [original finding](opus-r6.md#L74) cost four points under rules 3.2 and 3.3. I compared the [current options and evidence](../../exams/exam-3/items/q38.yaml#L26) against Section I p. 13, explanations p. 9 and [EK 5.6.D.2](../../specs/framework/unit-5.yaml#L764).

C now names `shasum`. Substituting PowerShell's `Get-FileHash` would change the named program. Even if `shasum` is installed there, moving the displayed invocation to that shell supplies no algorithm selector. D now names the check and specifies `md5sum`, which computes MD5. Both choices correctly question the original comparison but fail on their proposed rerun. B's inference fails before any rerun. A alone satisfies both claims. The existing explanation now addresses exactly what each option says.

This resolves the ambiguity in my review. Opus owns its ledger disposition.

### batch-opus-r1-08 · Minor · repeated decision absent

I checked the [batch finding](../batch/opus-r1.md#L118) against all five current 5.6.D records. Exam 4 Q57 still selects a PowerShell utility and the correct file. Exam 3 Q38 fixes the file throughout and asks why the observed mismatch cannot establish a change. No choice swaps in another file. The old two-axis decision is gone. Exam 1 Q60 evaluates a rename, Exam 2 Q46 selects the file at the wrong revision and Exam 5 Q43 bounds the earliest change against an approval record. All four peers differ from Q38 on at least two fingerprint fields among shape, evidence and direction. I found no new collision. The batch ledger remains separate.

## Coverage

### Changed item and current solves · C1–C4 and C6

Only Q38 differs from [round 11's item hashes](hashes-astra-r11.json). The manifest and FRQ hashes match. I verified earlier full Astra solves at every other current hash, covering 59 MCQs and the FRQ. The digest hooks compare values, lengths, revisions or time windows. None determines whether a proposed rerun repairs a mismatch, so Q38 correctly uses `kind: none`.

The clean index and calibration files match the certified revision `13f1685`. The decisive fact in 5.6.D.2 is the Zsh selector. Naming the default algorithm or knowing its output length is unnecessary. The student recognizes when an integrity monitor can detect a change, as skill 3.A requires. A medium 60-second slot fits reading the two terminal lines and testing each proposed conclusion. The standalone terminal, lack of AI support, original scenario, inverse search for the missing selector and free option order agree with the plan. No avoid-list entry asks this decision.

All four choices have a verdict and a supporting claim. Their visible lengths are 71, 81, 73 and 74 characters. A shares the verdict with C and D and the program with C. Its letter matches the plan. The prompt asks what the display supports, so `judgment: false` and an empty runner-up are appropriate. Each error has a matching tag and evidence line. The key is uniquely longest on five items (20, 25, 39, 42 and 59).

I checked both sections for cues. Q32 compares entire displayed results, Q37 asks which file and reference were compared, and Q54 concerns fixed output length and repeatability. None supplies Q38's missing selector. Q38 gives no comparison ID, file match or password-storage answer. Neither the FRQ nor a shared exhibit supplies the command. I read both duplicate and leakage reports, including the empty waiver section.

### Whole-exam construction · C5

I reconciled the directions, manifest, answer sheet, key, worksheet and plan. The 60 four-choice questions take 80 minutes, followed by a 10-minute break and one 50-minute FRQ. The worksheet weights the sections 70% and 30%. The unit, skill, difficulty, set and reading targets are R6 assumptions. The written split is the R3 design for this form.

| Check | Result |
| --- | --- |
| Coverage | Units 6/10/14/14/16 across 24 topics. Skills 18/23/19. AI output in Q23, Q42, Q43 and Q45. |
| Exhibits | 13 logs, 10 configurations or tables, 8 messages or documents, 5 command outputs and 4 figures. The other 20 items are stem-only. |
| Difficulty | 16 easy, 29 medium and 15 hard. No hard item in the opening eight. Hard counts by quarter are 3/3/5/4. |
| Pace | 6,218 words counting shared material once, with 71.7 words per stem and choices on average. At 4,007 estimated seconds, 793 seconds remain for rereading and checking. The estimate has no student trial behind it. |
| Keys | Each letter occurs 15 times. The longest run is three. Distances to forms 1, 2, 4 and 5 are 47, 44, 44 and 45 positions. |
| Section II | The render workstation, six sources in table/table/log/log/table/log order, all 14 subparts, verbs, skills and LOs match the plan. A(ii) needs S1 and S3. E(iv) combines S1, S5 and S6. |

### Diversity · C7

I grouped all 60 items by LO, shape, evidence, direction, scenario, misconception and key. The 60 MCQs cover 59 LOs. Only 4.4.C appears twice. Q1 links resource contention to playback delay, while Q12 uses false-alarm rates to distinguish detectors and predict a missed sample. The four detection-method decisions in Q7, Q12, Q47 and Q56 turn on freshness and speed, rate interpretation, deployment priority and two-year cost respectively. Q37 asks students to select the comparison against the right baseline. Q38 asks them to reject a comparison across algorithms. The flagged Exam 2 Q11 asks about an inline device's capabilities. Exam 3 Q40 requires the passive status row to explain the continued events.

Only the five shared sets reuse scenario IDs. I read their 16 questions both individually against the exhibit and in sequence. Q19–21 use permissions, sign-ins and file ownership. Q27–29 separate exposure, session timing and pretext. Q34–36 use route, awareness and physical control. Q42–45 separate triage, cleaning, validation and response timing. Q50–52 distinguish discovery, radio identity and directory exposure. I found no interchangeable decisions, formulaic runs or reliable key cue by content.

### Page log · C8

I read the full booklets and checked the supporting documents. The page inventory differs from round 11 on one of 66 pages. All seven bundle PDFs match the render byte for byte.

| Document | Current pages | Visual inspection this round |
| --- | --- | --- |
| Section I | 1–22 | 13 at 160 dpi |
| Section II | 1–18 | Unchanged |
| Answer sheet | 1 | Unchanged |
| Answer key | 1–2 | Unchanged |
| Explanations | 1–15 | 9 at 150 dpi to check the unchanged explanation |
| Scoring guidelines | 1–7 | Unchanged |
| Score worksheet | 1 | Unchanged |

Section I p. 13 keeps Q37's numbered log and continuation marks above the divider. Both terminal lines in Q38 are clear. Each option fits on one line, including the two new referents. The algorithm selector, file and shell names are intact. No clipped text, missing label, page break or production note affects the page.

### Other findings and checks · C9

All 60 records carry `novelty: original` and `calibration_anchor: none`. I checked the registered names, hosts, files and addresses, including Highreed Conservatory, Ira Pell, ipell, reed-pc and music.txt. Both sections use fictional evidence for introductory defensive decisions. The compiled student sections exclude answers and private notes. Keys, alignment, explanations and scoring are under `answers`.

| Check | Result |
| --- | --- |
| Setup and render | Python 3.12 setup passed. The offline Debian TeX build passed all seven document checks. A second Exam 3 qualification reproduced the page inventory byte for byte. |
| Five exam READMEs | Each validate, verify, complete blueprint and key check, compile, compile recheck and statistics command passed. The refresh commands left the tracked sources unchanged. Joint validation, blueprint check, complete conformance and key checks passed. |
| Verification counts | Scripted/conceptual MCQs in form order were 21/39, 14/46, 15/45, 11/49 and 21/39. Exam 3 lists Q38 as conceptual. FRQ check and gate passed with five scripted and nine judgment-only criteria on Exam 3. |
| Duplicates and leaks | The reports cover 385 items and 70 FRQ parts, with zero failing, waived or reported pairs and zero leak candidates. |
| Guard and lint | Guard passed with generated outputs outside the tree. Registry, safety and style passed. The only length warnings were on fixture fx-verify Q02, Q08 and Q09. |
| Tests | All 59 Exam 3 evidence, access and integrity, and route tests passed. Plans and blueprint freeze passed 119 tests, the verifier suites passed 2,118, and the two README suites passed 16. |
| Print | All five exam qualification and checksum runs passed with 74, 75, 75, 77 and 77 files respectively. |
| Root inventory | The counts check confirmed five guides, 85 drill items, 124 worksheets, 300 MCQs, five FRQs, five print manifests and zero released forms. The pilot compile, render and rechecks passed. |
| Fixture rehearsal | The fixture and study proof checks passed. The local release build and recheck verified 173 archive members including 35 exam PDFs, 136 study PDFs and one combined key. |

The light verification brief excludes `make check`. This candidate has no published statuses. The orchestrator retains the full local gate before merge. Under R16 I did not repeat unchanged solves or visually inspect every unchanged page.

## Ledger entry

The [hash snapshot](hashes-astra-r12.json) matches the compiled exam. I appended one [Astra round](ledger.yaml) with Q38 and the full 66-page inventory. All six ledgers validate. Astra has no missing solves, outstanding criteria or unresolved findings. Opus is next with Q38, Section I p. 13 and opus-r6-01. Fable remains pending at this hash.

<details>
<summary>Round 12 ledger entry</summary>

```yaml
- stage: astra
  reviewer_model: gpt-6.3-astra
  date: 2026-12-20
  exam_hash: 2652418e05098a1ae0589e3b49bfdb02387a3fcca9cc84f33f91fa778980acff
  scores:
    "1": 100
    "2": 100
    "3": 100
    "4": 100
    "5": 100
    "6": 100
    "7": 100
    "8": 100
    "9": 100
    overall: 100
  covered_items:
  - id: exam-3-q38
    hash: 9b1aacbb2a43098f2c7829360de04177e389e117dd70757b8e37ead153bc7f7f
    full_solve: true
  findings: []
  report: reviews/exam-3/astra-r12.md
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
    sha256: 4360db70483e8f47e0ac88bc12d4f5d43bbeaf70ba7a7efdaef83058ca8ba756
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
