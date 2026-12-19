# Practice Exam 3 · Astra round 7

## Header

| Field | Value |
| --- | --- |
| Exam, stage, round | exam-3 · astra · 7 |
| Reviewer, date | gpt-6.3-astra · 2026-12-20 |
| Reviewed commit | `0d4e2f3718e5af9950ef02d6be200677f84e18ae` |
| exam_hash | `1d729fa56885ff1d0ea1e166c1a1661c46796e51cca0071b95568f3fd1d6c8ed` |
| Scope | changed · exam-3-q40 · section-i.pdf p. 14 and explanations.pdf p. 10 · no removed pages |
| Whole exam | C5, C7 and C9 |

## Solve table

I solved Q40 from the rendered Astra booklet and saved the choice and evidence in `solve-table.yaml` before opening the key, records, verification output or reviews. The saved file's SHA-256 is `a1927b3d1dc5d0eaf871a352d8d896cd7d2990a49220809aa7056ac05a24e946`.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 40 | exam-3-q40 | 62439f154bb5 | D | D | yes | agree | — |

Row 2 puts serve-mon (118) on a passive traffic copy. Its heartbeat in row 6 establishes no alert. Its row 7 alert therefore gives D. Row 1 puts volley-mon (221) inline. A reports a block by that sensor and B records its packet drops. C has the same report-only response as D, but its sender has already intervened in rows 3–4. The deciding evidence is the sender's operating mode across entries.

### FRQ carryover under P34

The unchanged FRQ hash is `58e39514a8a6c7afedaaa1296134c577770ca3351fc06f8db7c5bf84b57d3f61`. The scores below carry Astra round 2's full response through this round.

| Part | Evidence or decision | Before guidelines | After guidelines |
| --- | --- | --- | --- |
| A(i) | Name and build together | 1/1 | 1/1 |
| A(ii) | Protect originals from replacement | 1/1 | 1/1 |
| **A** | **Subtotal** | **2/2** | **2/2** |
| B(i) | Rapid failures and separate audit | 1/1 | 1/1 |
| B(ii) | Distinct users per source in a short interval | 1/1 | 1/1 |
| **B** | **Subtotal** | **2/2** | **2/2** |
| C(i) | Preview behavior as cover for harm | 1/1 | 1/1 |
| C(ii) | Public copy by process 518 after preview exit | 1/1 | 1/1 |
| C(iii) | Installation approval and later scans | 1/1 | 1/1 |
| **C** | **Subtotal** | **3/3** | **3/3** |
| D(i) | All three execute bits absent | 1/1 | 1/1 |
| D(ii) | Add only owner execute | 1/1 | 1/1 |
| D(iii) | Group retains read alone | 1/1 | 1/1 |
| **D** | **Subtotal** | **3/3** | **3/3** |
| E(i) | Outbound request reaches rule 4 | 1/1 | 1/1 |
| E(ii) | Allowance leaves disclosure possible but unproven | 1/1 | 1/1 |
| E(iii) | TCP restriction preserves UDP status | 1/1 | 1/1 |
| E(iv) | Queue on 4740 still reaches rule 3 | 1/1 | 1/1 |
| **E** | **Subtotal** | **4/4** | **4/4** |
| **Total** | | **14/14** | **14/14** |

## Scores

| Criterion | Score | Deductions |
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

No new findings. Astra had no open or disputed finding entering this round. The earlier dispositions stand. `astra-r1-01` and `astra-r1-02` remain withdrawn. `astra-r1-03` through `astra-r1-17`, `astra-r4-01` through `astra-r4-04` and `astra-r5-01` remain fixed. The last of these still has the judgment flag and the runner-up explanation tied to the seven-second gap in Q49. Other stages retain ownership of their findings.

## Coverage

### Changed item

I verified that the clean framework, scope, calibration and format files match the certification at `13f1685`. I used the calibration profile only to assess fit. Comparison with Astra round 6's snapshot showed one changed item hash, with the manifest and FRQ unchanged. The record diff changes only the two sensor names in the seven log entries, option evidence and explanation.

- **C1.** Both processes keep the same host and ID throughout. The block and 214 drops share a second and source. Later reports refer to a second source. All seven entries match the system-log grammar with their row numbers restored. Neither a delay nor a paired blocking alert is sought, so the alert-response hook cannot decide this conceptual item.
- **C2.** EK 3.5.A.2 supplies the reporting-only behavior of a NIDS. The student applies skill 3.A by matching that behavior to evidence of how the monitor detected suspicious activity. The startup lines explain the operating modes. The short lookup fits the easy, 55-second application slot, with a standalone log, no AI and no calibration anchor.
- **C3.** Both names use a court term and the same `-mon` ending. Neither term identifies a position in the traffic path or the ability to block. Both hosts use `ids` and both report the same sign-in signature without blocking. The three tagged errors fit A–C respectively, confusing a prevention alert with detection alone, treating a drop as a report and inferring device capability from one nonblocking event. The evidence lines resolve each error. Four equal-length row labels ascend to planned D. The answer follows directly from the records, so `judgment: false` and a null runner-up fit. Only Q20, Q39, Q42 and Q59 have a uniquely longest keyed option by character count.
- **C4.** Q40 asks for the specific log entry produced by a named class of monitor. The closest avoid entry, Q22, classifies a monitor from its capabilities. The other 3.5.A items ask how a SIEM joins events (Exam 1 Q11), what equipment can block traffic (Exam 2 Q11), where boundary refusals are recorded (Exam 4 Q15) and which earlier alert caused a timed block (Exam 5 Q46). Each differs in at least two fingerprint dimensions. The original inverse lookup here requires neither elapsed time nor cross-device correlation. Q18 distinguishes score alerts from restoration, Q23 reads an AI probability and FRQ B groups failed logins. None supplies the sensor attribution. I checked the five shared sets independently and together and found no dependency or disclosure across either section.

### Whole form

I read Section I pp. 1–22 and Section II pp. 1–18 in full, including every option, shared source and written prompt. I checked all four figure descriptions, the manifest, blueprint, FRQ matrix and compiled package. I read the answer sheet p. 1, key pp. 1–2, explanations pp. 1–15, scoring guidelines pp. 1–7 and worksheet p. 1 as text.

- **C5.** The directions, 60 answer rows and 60 four-option questions agree. All 24 topics appear, with 6/10/14/14/16 questions by unit and 18/23/19 by skill category. Q23, Q42, Q43 and Q45 review AI output. The 40 stimulus questions comprise 13 logs, 10 tables or configurations, eight messages or documents, five command outputs and four figures. Difficulty totals are 16 easy, 29 medium and 15 hard, with no hard item in the opening eight and 3/3/5/4 hard questions by quarter. The two sets in the third quarter share some of the reading. The estimate of 4,016 seconds for 6,119 words and 60 decisions leaves 13 minutes 4 seconds for marking and review. The printed and compiled grids agree, with 15 keys per letter. The only triple is C at Q17–19, across unrelated tasks.
- **C5 and C6.** After a 10-minute break, the 50-minute FRQ gives six sources for one render workstation and 14 short responses. Allowing ten minutes to read leaves nearly three minutes per response. The five verbs, categories 2 and 3, source mapping and 2/2/3/3/4 allocation fit the plan. D(ii) pairs S1's launch condition with S2's mode 640 to get 740. E(i) pairs S5's direction with S6 row 2. The worksheet applies 70% and 30% to the two fractions. The project documents identify the R3 and R6 allocations as assumptions. C6 retains full coverage at the unchanged hash.
- **C7.** I grouped all items by LO, task shape, evidence, direction, scenario and misconception. There are 59 LOs, 13 shapes, 12 evidence kinds, four directions and 49 scenarios. No misconception tag repeats. The two 4.4.C decisions both key D, but Q1 explains playback contention and Q12 compares false alarm rates to infer evasion risk. Q37 tests a baseline change, Q38 a digest command and Q40 a sensor's identity. The sets cover file ownership (19–21), approval codes (27–29), visitor records (34–36), editorial triage (42–45) and a wireless survey (50–52). They require different evidence and produce mixed keys. I found no sequence of interchangeable decisions or usable content-to-letter pattern.
- **C9.** I searched exam and study records, blueprints and the registry. Only Q40 and Exam 3's host list contain the two new names. Q09 retains leaf-edge for court times and kit-scan for equipment, consistent with Q47's equipment list. The new log stays within the reserved Exam 3 block `203.0.113.112/28`. I found no conflicting role, real target or live credential. The scenarios are fictional and the work remains introductory and defensive. All 60 anchors are `none`. The compiler keeps keys, alignment, explanations and scoring separate from the two question sections.

### Presentation

I inspected the complete raster of each changed page at 150 dpi. All 64 other page hashes match Astra round 6. Their prior visual coverage carries forward. I did not re-solve the unchanged items or repeat their full raster inspection.

| Document | Page | Observation |
| --- | ---: | --- |
| section-i.pdf | 14 | The Q39 tables and options end above a clear divider. Q40's seven numbered rows keep the names and process IDs together. Continuation arrows distinguish wrapped text from new rows. The stem and all choices fit above the footer. |
| explanations.pdf | 10 | Q39–42 fit in order. Q40's answer D, references to rows 2, 5 and 7, and all four option explanations match the record. Both hostnames are intact and legible. No clipping, broken text or production notes appear. |

### Gate evidence

| Check | Result |
| --- | --- |
| Repository | verified-content/guard published on 0d4e2f3718e5af9950ef02d6be200677f84e18ae. Under the light verification ruling these cover the suite and guard. I ran setup for tooling and omitted `make check`. |
| Exam | Validation and verification passed for Exam 3. Verification checked 15 items by script and listed 45 conceptual items including Q40. The FRQ check and gate passed with five scripted and nine judgment points on this form. |
| Plan | Blueprint check passed. Complete conformance and key checks passed both for Exam 3 and for all five forms, including the batch reading-load check. |
| Similarity | I read both generated reports. Across 385 items and 70 FRQ parts there were no failing, waived or reported pairs and no leak candidates. |
| Registry and lint | Registry, safety and style passed. The only length warnings were for fx-verify Q02, Q08 and Q09. |
| Exam README | Compile and recheck passed. Recounting and refreshing reproduced the README without a diff. All seven README tests passed. All 42 render checks passed. The separate PDF qualification and recheck reproduced the page inventory and all 75 checksums passed. |
| Root README | Inventory check confirmed five guides, 85 drill items, 24 topic plus 100 generated worksheets, 300 exam items, five FRQs, five print manifests and no released forms. Pilot compile, render and both rechecks passed. The offline fixture and study renders and rechecks passed. Rehearsal build and check verified 173 ZIP members including 35 exam PDFs, 136 study PDFs and a combined key. Nothing was released. |
| Council | Ledger check passed. Astra is satisfied with no missing items or unresolved findings. Opus is next and the exam is pending later stages. |

## Ledger entry

This round adds only the new Q40 solve. The other 59 MCQ solves and the FRQ match earlier Astra hashes. The [hash snapshot](hashes-astra-r7.json) and the 66 page rows below identify the reviewed build.

<details>
<summary>Astra round 7 with the full page inventory</summary>

```yaml
- stage: astra
  reviewer_model: gpt-6.3-astra
  date: '2026-12-20'
  exam_hash: 1d729fa56885ff1d0ea1e166c1a1661c46796e51cca0071b95568f3fd1d6c8ed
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
  - id: exam-3-q40
    hash: 62439f154bb569a052b5bdc095c18a083b740e707d931afccc2c42c928a77a89
    full_solve: true
  findings: []
  report: reviews/exam-3/astra-r7.md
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
    sha256: 2b18c7d3eef2e298a925313af725d53f38381b2bed50083de34d97badb0c80cf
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
