# Practice Exam 3 · Astra round 8

## Header

| Field | Value |
| --- | --- |
| Exam, stage, round | exam-3 · astra · 8 |
| Reviewer and date | gpt-6.3-astra · 2026-12-20 |
| Reviewed commit | `b37def28e84a02d857d69c8e8531aa6340fc3fe2` |
| exam_hash | `2ce681aba86bdfab164a1e7c9a59a7e3068afd85952c0c75efe3e40a7827b169` |
| Scope | changed · exam-3-q39 only · no changed or removed pages |
| Whole exam | C5, C7 and C9 |

## Solve table

I solved Q39 from Section I p. 14 of the new Astra bundle. I saved the answer and reasoning in `solve-table.yaml` before opening the key, records, verification output or previous reviews. The saved file has SHA-256 `f2aacb3efc489bbaba41e670b8684250fcf5d975b697aec2692aa8eb6efea4e4`.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 39 | exam-3-q39 | 260c1a90dab9 | D | D | yes | agree | — |

Both clients reach audio-nas on the same switch. The existing rules cover 443 and 23, leaving inbound TCP 445 allowed by default. A puts the deny on a boundary the traffic bypasses. B puts it on a different client. In both cases mix-02 still gets through. C stops both clients because ANY includes mix-desk. D filters at the receiving server, 10.53.40.20, and blocks only 10.53.40.13 on that service. The engineer at 10.53.40.12 retains access.

### FRQ carryover

Under P34 the [round 2 Astra response](astra-r2.md) retains its scores at unchanged hash `58e39514a8a6c7afedaaa1296134c577770ca3351fc06f8db7c5bf84b57d3f61`. These are the earlier full solve's points before and after consulting the guidelines.

| Part | Evidence or action | Before | After |
| --- | --- | --- | --- |
| A(i) | Match the listed name and build | 1/1 | 1/1 |
| A(ii) | Prevent replacement of the originals | 1/1 | 1/1 |
| **A** | | **2/2** | **2/2** |
| B(i) | Connect six rapid failures to the audit's common guess | 1/1 | 1/1 |
| B(ii) | Count distinct accounts by source within 15 seconds | 1/1 | 1/1 |
| **B** | | **2/2** | **2/2** |
| C(i) | Connect the apparent preview function to the damage | 1/1 | 1/1 |
| C(ii) | Identify the public copy by process 518 after exit | 1/1 | 1/1 |
| C(iii) | Combine approval and recurring scans | 1/1 | 1/1 |
| **C** | | **3/3** | **3/3** |
| D(i) | Check execute permission in all three classes | 1/1 | 1/1 |
| D(ii) | Add owner execute alone | 1/1 | 1/1 |
| D(iii) | Preserve group read without write | 1/1 | 1/1 |
| **D** | | **3/3** | **3/3** |
| E(i) | Trace the outbound request to rule 4 | 1/1 | 1/1 |
| E(ii) | Distinguish a permitted route from proven delivery | 1/1 | 1/1 |
| E(iii) | Retain UDP status by restricting TCP | 1/1 | 1/1 |
| E(iv) | Preserve the queue on port 4740 under rule 3 | 1/1 | 1/1 |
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

No new findings. Astra entered round 8 with no open or disputed findings. Earlier dispositions stand. `astra-r1-01` and `astra-r1-02` remain withdrawn. `astra-r1-03` through `astra-r1-17`, `astra-r4-01` through `astra-r4-04` and `astra-r5-01` remain fixed.

The Q39 record now satisfies rule 6.7. The label `whiteplume-audio-nas-local-acl` agrees with the organization, path heading, file server row, ACL caption, prompt, choices and explanation. Q46's `celgrove-project-access` and the Celgrove staff files in stimulus s01 use frame-nas. The two servers are distinct. Disposition of the earlier Fable finding remains with Fable.

## Coverage

### Q39 and the unchanged items

I compared the certified index, format, calibration and scope files with the wall log's commit `13f1685`. They match. Against Astra round 7, the only Exam 3 source differences are the scenario field and the README's updated exam hash. Only Q39's item hash changed. I checked the prior Astra solves against the current hashes and carried 59 MCQs and the FRQ under P34. I did not solve those items again.

- **C1.** The two source addresses, destination, service and path give the four outcomes above. Rule order cannot change them because the new port differs from both existing ports. The independent result agrees with the key, all four evidence lines, the printed explanation and the `firewall.local-acl` check.
- **C2.** The student must place a host control and record its rule. This uses 4.3.D.1 and 4.3.D.2 with skill 2.D. The question supplies the path, direction, service port and default action, resolving the index's open point about unmatched traffic. Both ACL rows match the host grammar. No subnet calculation or service-name recall is needed. The hard application slot allows 100 seconds to combine two tables and check both clients. The standalone configuration, no AI support and anchor `none` match the plan.
- **C3.** The three tagged errors correspond to trusting the perimeter, selecting the wrong host and blocking too many sources. The four change entries use parallel syntax and free order with planned D. The visible lengths are 63, 64, 57 and 65 characters. The extra character over B comes from the hostname. Only Q20, Q39, Q42 and Q59 have a uniquely longest key. Both constraints are mandatory and give a unique result, so the false judgment flag and absent runner-up fit.
- **C4.** The original fingerprint describes a forward decision documented from table rows. The calibration avoid entry Q04 asks for a swap of overlapping rules. Here the proposed rules are disjoint from the existing ones. On 4.3.D, Exam 1 Q50 revokes outbound FTP to one destination and Exam 5 Q50 assigns allowed protocols and ports to two sources. They differ from Q39 in three and two fingerprint dimensions respectively. The five forms' related FRQ tasks cover precedence, range narrowing, export direction, a service port and a missing allowance. None asks where to enforce an inbound denial on a shared switch. Within Exam 3, Q15 reconstructs an allowed packet, Q58 places segment controls and E compares outbound services. None supplies the source and enforcement point for Q39. I checked the five shared sets individually and together for dependencies and searched both sections for disclosures. I found none.

### Whole exam

I read both booklets in full, along with the answer sheet, printed key, explanations, scoring guidelines and worksheet. I checked the four figures' alternative text, the manifest, blueprint, compiled question and answer fields, and the FRQ plan against its sources and prompts.

- **C5.** Section I gives 80 minutes for 60 four-choice items. Sheet rows, printed keys and compiled keys agree, with 15 of each letter and one triple at Q17–19. All 24 topics appear. Unit counts are 6/10/14/14/16 and skill categories 18/23/19. The 40 exhibits counted by question comprise 13 logs, 10 configurations or tables, eight documents or messages, five command outputs and four figures. Q23, Q42, Q43 and Q45 use AI output. The plan assigns 20 questions to each demand level. There are 16 easy, 29 medium and 15 hard questions, with none hard in the first eight and 3/3/5/4 hard by quarter. Shared reading in Q34–36 and Q42–45 helps the busiest quarter. At 6,119 words and 4,016 estimated seconds, the form leaves 784 seconds to mark and review. Pacing is an estimate.
- **C5 and C6.** After a 10-minute break, Section II gives 50 minutes for one render workstation, six sources and 14 binary points. Ten minutes of source reading leaves about 2 minutes 51 seconds per response. The table/table/log/log/table/log sequence, all 14 subpart verbs, skills, LO and source assignments match the plan. D(ii) combines S1 row 3 and S2 row 1 to change 640 to 740 with `chmod u+x render.sh`. E(i) combines S6 row 2 with S5 rule 4. The worksheet weights 60 questions at 70% and 14 points at 30%. The R3 split of 2/2/3/3/4 and R6 planning targets are identified as project assumptions.
- **C7.** Grouping by LO, task, evidence, direction, scenario and misconception yielded 59 LOs, 13 task shapes, 12 evidence kinds, four directions, 49 scenarios and 179 distinct misconception tags. Q1 and Q12 both key D under 4.4.C. One explains a playback delay during scanning and the other uses false alarm rates to predict a missed sample. Q37–40 move from baseline comparison to command output, rule placement and sensor attribution. The only shared scenarios are staff files (19–21), sign-in codes (27–29), visitor movements (34–36), editorial triage (42–45) and wireless inventory (50–52). Each set uses multiple keys and requires distinct decisions. I found no interchangeable set, repeated decision or reliable link between content and key position.
- **C9.** The registry lists both servers and all three Whiteplume clients in Exam 3. The segment lies inside the assigned 10.53.0.0/16 range. I found neither hostname in the other forms or study material. The fictional settings and evidence support introductory defensive tasks. All 60 anchors are `none`. The package separates scoring, explanations, alignment and keys under `answers`. Neither question section exposes those fields or production notes.

### C8 presentation

All 66 page rows match Astra round 7. The renderer and exam layout are unchanged. Under P33 the earlier visual coverage carries forward. As a spot check I inspected Section I p. 14 and explanations p. 10 at 150 dpi. Both tables, the full rule strings and all four evidence lines are legible, with no clipping or internal scenario label. I did not repeat raster inspection of the other 64 pages.

| Document | Full text read and page hashes checked | New or removed pages |
| --- | --- | --- |
| section-i.pdf | 1–22 | None |
| section-ii.pdf | 1–18 | None |
| answer-sheet.pdf | 1 | None |
| answer-key.pdf | 1–2 | None |
| explanations.pdf | 1–15 | None |
| scoring-guidelines.pdf | 1–7 | None |
| score-worksheet.pdf | 1 | None |

### Verification

| Check | Result |
| --- | --- |
| Repository | verified-content/guard published on b37def28e84a02d857d69c8e8531aa6340fc3fe2. I ran setup for the tools and used the published results for the suite and guard under the light verification ruling. I did not run `make check`. |
| Exam README | Validation, compilation and recheck passed. Verification passed for 15 computed items including Q39 and listed 45 conceptual items. The count and hash refresh left the README unchanged. All seven README tests passed. |
| Plan and FRQ | Blueprint check passed. Complete conformance and key checks passed for this form and all five together. FRQ check and gate passed, with five scripted and nine judgment points on Exam 3. |
| Duplicate and leak reports | I read both reports covering 385 items and 70 FRQ parts. No failing, waived or reported pairs and no leak candidates. |
| Registry, safety and style | Passed. The only length warnings concerned fixture fx-verify Q02, Q08 and Q09. |
| PDF | All 42 render checks passed. Separate qualification and recheck in the offline TeX container reproduced the inventory and verified all 75 checksums. |
| Root README | Inventory check confirmed five guides, 85 drills, 24 topic and 100 generated worksheets, 300 MCQs, five FRQs, five print manifests and zero released forms. Pilot compile, render and both rechecks passed. Fixture and study renders and rechecks passed. The local rehearsal built and checked 173 ZIP members including 35 exam PDFs, 136 study PDFs and one combined key. Nothing was released. |
| Council | All five ledgers passed. Astra is satisfied with no missing items or unresolved findings. Opus is next. Exam 3 awaits Opus and Fable at this hash. |

## Ledger entry

The [hash snapshot](hashes-astra-r8.json) records the full build. The added round holds the new Q39 solve and all 66 current page rows.

<details>
<summary>Astra round 8 ledger entry</summary>

```yaml
- stage: astra
  reviewer_model: gpt-6.3-astra
  date: '2026-12-20'
  exam_hash: 2ce681aba86bdfab164a1e7c9a59a7e3068afd85952c0c75efe3e40a7827b169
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
  - id: exam-3-q39
    hash: 260c1a90dab9bcf3287cc3cef631323e6b8a850f0ed38d56b9fb5e35064ec073
    full_solve: true
  findings: []
  report: reviews/exam-3/astra-r8.md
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
