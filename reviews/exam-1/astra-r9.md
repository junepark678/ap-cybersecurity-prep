# Practice Exam 1 · Astra round 9

## Header

| Field | Value |
| --- | --- |
| Exam, stage, round | exam-1 · astra · 9 |
| Model and date | gpt-6.3-astra · 2026-12-20 |
| Reviewed commit | `1a89c02bc4f8d3eea4ada90c2cdae421ff36284d` |
| Exam hash | `75cbff9f99fc1f0e53c06440d33d49a4928993b1cfd959b22d9712c72dac4693` |
| Scope | Changed under R16. The sole item is `frq` in full. C5, C7 and C9 cover the whole exam. |
| C8 | No changed or removed pages. All 65 page rows match Astra round 8. |

## Solve table

I read the fresh Astra Section II booklet and saved my responses and preliminary marks in the bundle's `solve-table.yaml` before opening the guidelines, records, plans or reviews. The saved file's SHA-256 is `c3bfa34bb4a37dec2910bad03fc155db9d5f7ff0b77a5f2db53486bdf115cf7c`.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
| --- | --- | --- | --- | --- | --- | --- | --- |
| II | frq | 1eed74a47d20 | 14/14 | 14/14 | yes | agree | – |

| Part | My response and decisive evidence | Before | After | Verdict |
| --- | --- | ---: | ---: | --- |
| A | Method and list attribution | 2/2 | 2/2 | agree |
| A(i) | Online. The service rejected five guesses for ipike two seconds apart (S1 rows 6–10). S2 row 2 confirms the program sent list entries to that service at those times. | 1/1 | 1/1 | agree |
| A(ii) | The second list used Inez Pike's family names and anniversaries (S2 rows 1–2). The account was ipike and the process was release[864] (S1 rows 6–11). | 1/1 | 1/1 | agree |
| B | Changes to sign-in policy | 2/2 | 2/2 | agree |
| B(i) | Four failures on the account within 60 seconds would suspend checks for five minutes across connections. Forced waits reduce the number of guesses tested per hour (S2 rows 3–4). | 1/1 | 1/1 | agree |
| B(ii) | Trigger that lock on three failures. The misses at 06:40:01, :03 and :05 block the :07 retry. The proposal first blocks :09 (S1 rows 6–10). Require the password and possession of an assigned hardware token. | 1/1 | 1/1 | agree |
| C | Order file permissions | 3/3 | 3/3 | agree |
| C(i) | Only release.csv has w in the final rw- triplet for others (S5 row 2). | 1/1 | 1/1 | agree |
| C(ii) | Under S2 row 5, someone outside the owner and group keeps read access but loses the ability to swap two job numbers and change the collection order through that file. | 1/1 | 1/1 | agree |
| C(iii) | `chmod o-w release.csv` removes 002 from 666 to leave 664. Owner and group retain edits, everyone retains reads and nobody gains execute. | 1/1 | 1/1 | agree |
| D | Inbound traffic on press-elm | 3/3 | 3/3 | agree |
| D(i) | Yes. S4 row 4 shows TCP 631 from .49 to .10. It misses Rule 10. Rules 20, 30 and 40 match, and 20 allows it before either denial. | 1/1 | 1/1 | agree |
| D(ii) | Move Rule 30 immediately before 20, leaving fields intact. In order 10, 30, 20, 40 the printer .17 passes on TCP 631, .49 is refused there, and the desk .52 and all remaining sources pass on that service. Rule 40 denies every other port or protocol (S2 row 6, S3 rows 1–4). | 1/1 | 1/1 | agree |
| D(iii) | With the insertion after 10 in the original table, the printer's UDP request misses TCP Rule 10 and hits the new denial in place of 40. Its TCP request still passes at 10. Both verdicts stand (S4 rows 7–8). | 1/1 | 1/1 | agree |
| E | File incident and controls | 4/4 | 4/4 | agree |
| E(i) | Ransomware. The notice demands payment for the key to unlock the encrypted jobs (S6 rows 5, 7–8). | 1/1 | 1/1 | agree |
| E(ii) | Of 60 waiting jobs, 24 became unreadable at 06:43:10 and 36 more at 06:43:18. The notice arrived three seconds later at 06:43:21 (S6 rows 3, 5, 7–8). | 1/1 | 1/1 | agree |
| E(iii) | Compare waiting tickets locally against protected approval copies. Alert on any mismatch. Opens alone cannot show alterations. Encryption halted a run (S6 rows 5, 7, 10). Jobs contain restricted travel data and one damaged job forces reissue. Public fares are quickly replaced. One check uses two of three weekly hours, both use four and managed review takes six (S2 rows 7–10). | 1/1 | 1/1 | agree |
| E(iv) | Quarantine seal.bin locally to keep it for analysis while preventing ordinary access or execution that could damage more jobs (S6 row 9). | 1/1 | 1/1 | agree |

## Scores

| Criterion | Score | Findings |
| --- | ---: | --- |
| 1 · Item correctness | 100 | – |
| 2 · Alignment and calibration | 100 | – |
| 3 · Distractors and answer spotting | 100 | – |
| 4 · Novelty and leakage | 100 | – |
| 5 · Whole-exam construction | 100 | – |
| 6 · FRQ and scoring guidelines | 100 | – |
| 7 · Diversity inside the exam | 100 | – |
| 8 · Presentation | 100 | – |
| 9 · Other findings | 100 | – |
| Overall | 100 | – |

## Findings

No new Astra findings. Astra had no open or disputed finding to revisit.

For the issue raised in `opus-r5-01`, I checked rule 6.7 against Section II pages 2, 3 and 14, scoring guidelines page 5, the D(ii) record, the exam blueprint and the FRQ matrix. **`reorder-shadowed-host-denial` accurately describes the repair.** Rule 20 accepts every request that Rule 30 would deny. Giving 30 priority makes the single exception effective. Restricting 20 to the desk would also reject future devices, violating S2 row 6. The credit examples allow moving 30 to the top or replacing it ahead of 20. Both preserve the intended coverage. All three fingerprints agree. Opus owns the finding and its status.

## Coverage

### Changed item and carryover

The two hash inventories differ only in `frq_hash` and `exam_hash`. All 60 current MCQ id/hash pairs have earlier full Astra solves. I carried these under P34 and read both sections again for the whole-form criteria. The sole FRQ record change since Astra round 8 is D(ii)'s concept. The frozen blueprint and matrix make the same edit. I checked all 14 subparts against both plans for verbs, sources, skills, LOs and fingerprints.

**Correctness and scoring.** I checked every prompt, evidence row, model answer, rule, note and all 28 earn and 28 no-earn examples. The model earns 14/14. The four desk connections in S4 rows 1, 3, 6 and 9 precede the matching S1 sequences by 4, 4, 1 and 4 seconds. The proposed lockout was inactive. Saving the order at 06:41:40 fits the 06:42 listing, and approved ticket files remain distinct from the editable order and notices. Nothing requires linking the three incidents.

By hand, the first matching rules for S4 rows 1–10 were 20, 40, 20, 20, 40, 20, 40, 10, 20, 40. The D(ii) change flips only row 4. D(iii) resets the table. Its hook checks the original TCP verdict, so I separately traced both protocols through the insertion. The other hooks cover C(iii) and D(i). The other 11 points require interpreting evidence, selecting a policy or explaining a result. Neither FRQ hook judges a complete rule revision or reconstructs the file timeline.

Each point can stand after an earlier error. Misnaming the list need not cost A(i). A second memorized secret or an extended lock starting after the fourth miss fails B(ii). Numeric 664 also earns C(iii), while 644 loses group edit. A wrong D(i) leaves both later tasks available. E(ii) requires new counts at each stage. E(iii) calls for both sensitivity and cost even if the incident was misclassified. Quarantine retains a suspect copy and cannot undo prior damage.

**Alignment and novelty.** The clean framework, scope, format and calibration files match certified revision `13f1685`. A uses 4.4.D and 1.2.B to interpret sign-in evidence. B applies 4.2.C–D to complementary controls. C uses 5.2.D for permission effects and the written command. D applies 4.3.D.2 and .4 to precedence and field matching. D(ii) asks for an implementable written change (2.D), while D(i) and D(iii) assess effects (2.C). E uses 4.1.B, 4.4.A, 5.6.B and 4.3.B for diagnosis, sequence, monitoring choice and containment. The six skills and ten LOs match the assessed actions. The sources supply the operating constraints. No vendor syntax is needed.

I read the calibration avoid list and both duplicate and leak reports. The print server, tailored online list and ransomware differ from the excluded FRQ combination. The nearby ACL example restores access, whereas D(ii) closes a single prohibited path. In the 4.3.D batch cells, Exam 2 restricts a source range, 3 distinguishes outbound protocols, 4 corrects a service port and 5 adds a missing permission. The MCQs use selective FTP revocation (1 Q50), local placement (3 Q39) and service settings by source (5 Q50). None supplies the order of this denial. Q33–34 use separate network service decisions. Q7 tests group access, Q54 removal and Q59 a distributed alert. These leave the FRQ's other-write bit, quarantine mechanism and single-account evidence to the student. No leakage surfaced within or across sections.

### Whole form and pages

**Construction.** The directions, manifest, answer sheet, key and worksheet reconcile to 60 questions in 80 minutes, a 10-minute break and one 14-point response in 50 minutes. The 70/30 worksheet gives 62.45% for 37 and 9. All 60 sheet numbers and all key letters in the printed key, explanations and CSV agree. Each letter occurs 15 times, the longest run is two, and the grid differs from Exams 2–5 in 46, 47, 44 and 46 positions. The key is uniquely longest on 6/60 items (31, 40, 43, 46, 54, 56). No new options are in scope.

R6 and R3 describe design assumptions. Unit counts are 6/10/14/14/16 across 24 topics, skills 18/24/18, and difficulty 16/29/15 with 3/3/5/4 hard questions by quarter and none among the first eight. Twenty items require judgment. Q21, 26, 39 and 59 review AI output. The 40 exhibit items use 13 logs, 10 configurations or tables, 8 messages or documents, 5 command outputs and 4 figures. The 5,941 words fall within 8% of the five-form mean of 6,191.6. Estimated work takes 3,991 seconds, leaving 13 minutes 29 seconds. In Section II, ten minutes for six sources and an average of two and a half minutes per point leave five minutes to check the 2/2/3/3/4 response. These are pacing estimates.

**Diversity.** I grouped by LO, task shape, evidence, direction, scenario and misconception and checked letter patterns. There are 59 MCQ LOs. Q3 traces process ancestry and Q48 spots a service state inconsistent with policy, the two uses of 4.4.A. The 60 concepts span 12 task shapes, 12 evidence kinds, four directions and 49 scenarios. No shape repeats more than twice consecutively. The 180 misconception tags are distinct. The four consecutive forward decisions at Q54–57 require interpreting removal, counting values, explaining an input check and completing a register. The five shared sets (15–17, 24–26, 32–34, 40–43, 51–53) use callbacks, wireless events, network routes, physical security and file activity. Their 16 questions can be answered independently from their own exhibits. I found no consistent key cue or repeated decision.

**Presentation.** The current render and Astra round 8 ledger have identical ordered document, page and SHA-256 rows. The separate qualification render for Exam 1 also matches. P33 calls for zero new visual inspections. The earlier Astra visual coverage carries across all seven documents. I reread the booklets and scoring material as text this round.

| Document | Pages covered | Changed or removed |
| --- | --- | --- |
| section-i.pdf | 1–20 | none |
| section-ii.pdf | 1–19 | none |
| answer-sheet.pdf | 1 | none |
| answer-key.pdf | 1–2 | none |
| explanations.pdf | 1–15 | none |
| scoring-guidelines.pdf | 1–7 | none |
| score-worksheet.pdf | 1 | none |

### Verification and remaining scope

I used Python 3.12 through uv and the offline Debian TeX container. Under the light verification ruling I used **verified-content/guard published on 1a89c02bc4f8d3eea4ada90c2cdae421ff36284d** for the integration checks. I ran setup for the local environment and omitted `make check` as instructed.

| Check | Result |
| --- | --- |
| All five exam READMEs | Validation, verification, complete key and blueprint checks, compile, compile check and statistics passed on each form. The statistics tests passed 7/7. I exercised the optional refresh commands for Exams 2–5 on temporary copies. The files stayed byte-identical. |
| Verification output in exam order | Script-verified / conceptual counts were 21/39, 14/46, 15/45, 11/49 and 22/38. For Exam 1 the FRQ check counted 3 verified and 11 judgment-only. The FRQ gate passed. |
| Batch | Blueprint check and both five-form complete checks passed. The duplicate and leak reports cover 385 items and 70 FRQ parts with zero failures, waivers, reports or leak candidates. |
| Targeted tests | 122 passed across `test_exam_1_evidence.py`, `test_exam_plans.py` and `test_blueprint_freeze.py`. |
| Print and inventory | Root counts and pilot compile/render with both checks passed. Each exam qualified on a fresh output mount with zero render failures. All 74, 75, 75, 77 and 77 checksum entries passed respectively. |
| Repository | Registry and safety passed. Style passed with three length warnings confined to the fx-verify fixture. Guard initially flagged the 14 generated render and bundle PDFs. It passed with those outputs outside the checkout. I then restored the build outputs. |

The student sections contain questions and source data. The separate answers object holds keys, alignment, explanations and scoring. I checked the directions, fictional namespaces, reserved addressing, defensive scope, calibration identifiers, figure descriptions and student-facing prose. No production label gives away D(ii). The root fixture-release rehearsal is outside this exam review. No assigned item or page remains uncovered.

## Ledger entry

One Astra round adds the new FRQ solve and the complete page inventory. The corresponding build inventory is `reviews/exam-1/hashes-astra-r9.json`. Astra clearance is stage-specific. Opus and Fable still require review at this hash.

~~~yaml
- stage: astra
  reviewer_model: gpt-6.3-astra
  date: "2026-12-20"
  exam_hash: 75cbff9f99fc1f0e53c06440d33d49a4928993b1cfd959b22d9712c72dac4693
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
    - {id: frq, hash: 1eed74a47d2015a66d2466a0a9a89bd3e66572365c7adc62aabe072c91da426d, full_solve: true}
  findings: []
  report: reviews/exam-1/astra-r9.md
  pages:
    - {document: section-i.pdf, page: 1, sha256: a9e262522d8bad577704d9c3788a1c56b2f18e5c49803508e34418645b450393}
    - {document: section-i.pdf, page: 2, sha256: 55fc2308241692c80c14a9728bb3f5652f6c0d7ff633d2eb8a5977b6ac7e5c20}
    - {document: section-i.pdf, page: 3, sha256: c6aed6b24a29b434fd921536f84fe3b723c7d33e9c94d8821cb89d35a09d7df3}
    - {document: section-i.pdf, page: 4, sha256: f7c157b1ea70eabfe18036d5569ffdbab3942e6597a34b452e00563918774052}
    - {document: section-i.pdf, page: 5, sha256: fc33178efeab7d75a24043ad47b74c862069f561e572846a61d4b270487a8b2c}
    - {document: section-i.pdf, page: 6, sha256: 7d6007aefc44b3068009d76475bfbe8b7e8e09718510aaea9c53cd9d41047c7d}
    - {document: section-i.pdf, page: 7, sha256: 7902069e8fe881557696f2174a772bdbd9bf0639fcd7e20637abf146a82675bc}
    - {document: section-i.pdf, page: 8, sha256: 8cb176ff83df23c24d1531bb00159f1f5ea941f5a4be40be933832ff123d9bc5}
    - {document: section-i.pdf, page: 9, sha256: edb7d98dd9189eec4b16bc2290ace6c0a675020e59608dfe2f8c3b70587c4d47}
    - {document: section-i.pdf, page: 10, sha256: f6f5a28418f001d04c28c617c26551351454e8371061f7c2facc2acd505df6d0}
    - {document: section-i.pdf, page: 11, sha256: a91c3721c8c2df815a21daecb942c5099bd580bf89c722fc43aaf47f98e42022}
    - {document: section-i.pdf, page: 12, sha256: 0eb0a0b506f44fe704164ffc02e304046f92512bf023df57bac5ce7c897ef7b4}
    - {document: section-i.pdf, page: 13, sha256: 232b747ea01a4d2f4d429ae4bb9bda5dc01c3774225564d6125bc4a9c75b6db7}
    - {document: section-i.pdf, page: 14, sha256: b8e9bb1dd5bc8795b697217f7d7abd65b9e5ed3f5672bcd6d5860a13105c62cb}
    - {document: section-i.pdf, page: 15, sha256: 36993499536df02a5e1f47344d12034eedf590130889ebdf6f82608b49a9bb91}
    - {document: section-i.pdf, page: 16, sha256: ec84f559a350a216b90ae13ca5dfc11a7c4c89fd488b842c088e58d7d86bc4d6}
    - {document: section-i.pdf, page: 17, sha256: 022e2e686114d1a3e39fa99100c425f5ab4c1a1a61bba7b3b21acc23fad6d9a7}
    - {document: section-i.pdf, page: 18, sha256: c7c689ed8941456f053c1d95e0af8dd4a5d559ae9004466672746800bdc07893}
    - {document: section-i.pdf, page: 19, sha256: 59e580181a44bccfab535935bf91e6f6b6c1e3d83a80b1ede8e24e48c9ee01d7}
    - {document: section-i.pdf, page: 20, sha256: 10cc3e2ab97c9b070b7be3c6f2cb06dc942f925e20b5f098622b8d9fdf7787b2}
    - {document: section-ii.pdf, page: 1, sha256: 15c22e444080852bff979aa4b83c94cb83fef1627b26b520a50b784b3212ab1b}
    - {document: section-ii.pdf, page: 2, sha256: e3107fb3bac49efd6a35352b2f3f9927953822a5a64eee9f7147366142213375}
    - {document: section-ii.pdf, page: 3, sha256: fb53d2aa673266319b7c2d249d3216de6094e9a0757e77dccf2a2ebe642de035}
    - {document: section-ii.pdf, page: 4, sha256: 45efba7ed433ad20fd4bbbf03ce26e36cd180d5d88a212c1dcf5a52ef14a1100}
    - {document: section-ii.pdf, page: 5, sha256: 1b6eab59717aa97ed9cc467a6d15ddc4f9b1008897cb4d926636bed6ff083907}
    - {document: section-ii.pdf, page: 6, sha256: 2f5b24935459468686c456e0cd424c82df2d29f1343cdcaf56e83475c510f283}
    - {document: section-ii.pdf, page: 7, sha256: 9aca2e09a9bc2d80636f8d2b32e14d6a4a91dff920313bb3a2f5fde22f5105c3}
    - {document: section-ii.pdf, page: 8, sha256: 0524339106cd3c3014b6a59c47cec68040a398439cfb6813ef853b49f0239eca}
    - {document: section-ii.pdf, page: 9, sha256: 0b9882faafa32440d809a649a28f531f81eb5f67081111b44a3aa162e9b5d435}
    - {document: section-ii.pdf, page: 10, sha256: c00de01fc1b72cf35253be62b21fdc622840e517ca44a4de0abdc6d8ddc45930}
    - {document: section-ii.pdf, page: 11, sha256: fcc9a82456b5e8c59b0e8c1e603c96c05b9c72d9a286a0b2c907df18fa54177e}
    - {document: section-ii.pdf, page: 12, sha256: e2c8288870187f37e22f86c009db8a260907e0429119ea358b8941f1b56d051e}
    - {document: section-ii.pdf, page: 13, sha256: 123ee047572348689c54cd8ce76d6f7ddc809ccacbe9aaf2b8050c9b72774b60}
    - {document: section-ii.pdf, page: 14, sha256: 7afd976354b1c83eb1ac39755dbe400acc858eee94bdf931e24158adc9adf2bb}
    - {document: section-ii.pdf, page: 15, sha256: 9bfa1ad8db23226e51fdfa4f3e3df1cb61df4f8ee270053e68e141c056f51263}
    - {document: section-ii.pdf, page: 16, sha256: 1b98efddde2066a80e679485a4f303ab0b1eddcb6e0c28caa158bee26dba80dd}
    - {document: section-ii.pdf, page: 17, sha256: 743d546b4f357dc7ca23e11d69fa3070b932c49f3f2eca740a9360595eff9c67}
    - {document: section-ii.pdf, page: 18, sha256: 6b7c2f062b7f7ac62dbb6cc73b846b746de1ccb785dd52fe59d188d4e8ceeea8}
    - {document: section-ii.pdf, page: 19, sha256: f7f1c46f04b1d232c9a845153956e39155d5109c0e56bf1e0b78569d81a2e044}
    - {document: answer-sheet.pdf, page: 1, sha256: 5747196d4eeeeb11f191e534b4e9d9a8728b7f706350bbef867e1f989e059fac}
    - {document: answer-key.pdf, page: 1, sha256: f1cfd0c716c96d05b8b1236bb6d93f7883511ba77906c9b311c8cfff2066e8f0}
    - {document: answer-key.pdf, page: 2, sha256: a22f4e163340aeb67df5a21f31273d01d2cf9580b0890cd23f3273aaf237c7be}
    - {document: explanations.pdf, page: 1, sha256: ff011bfc744f42ae914555738b2484b25a3a1f395eec383bdfd0139910e124a1}
    - {document: explanations.pdf, page: 2, sha256: 8ef9e26790da0c1339439c186fda2c1e3ef5d7ce28ae0fc838619fb4c417636b}
    - {document: explanations.pdf, page: 3, sha256: f0fd3f9355f18fc128572075ec53f23f116f581f291654deb850dfd433a70ae6}
    - {document: explanations.pdf, page: 4, sha256: 06f773a2aab3bc0ea9d22d19454a61878ce449fd4448e2d877f3b4dc3a059c12}
    - {document: explanations.pdf, page: 5, sha256: 5189282599a7a54b292d288906220be8753cc67396047316636cdec3f486d752}
    - {document: explanations.pdf, page: 6, sha256: b820f3d271dc5f565acc913104c65debe9f561e93c6aeb72a2d7d76bc49e5267}
    - {document: explanations.pdf, page: 7, sha256: ee4b807916da273032ee9505129d688b4748d9bab49f22f63862208fb075c972}
    - {document: explanations.pdf, page: 8, sha256: 565ecfb41dc1ae949ade5057222e7c4ec7841e6cd96c4221980a80d739924916}
    - {document: explanations.pdf, page: 9, sha256: 2e5b9be672cad2da54efbad36168bf9314d7edd04bd7d03c0f6435b4fd4c6468}
    - {document: explanations.pdf, page: 10, sha256: ccddaa5caa9c3991cbfc2d996d02381a69b9a2cc5fc9afcdd6e445cc23784cd7}
    - {document: explanations.pdf, page: 11, sha256: 116010ef49a3ea9677aa9caea20de593a47aa01ebc2114ec417977284f2b8f5e}
    - {document: explanations.pdf, page: 12, sha256: 4d4d8ff2e10f079c8afe9a0ec239c8d2de105d84d44da1943df3a132e0356b77}
    - {document: explanations.pdf, page: 13, sha256: bb48c8a52342a1427640fde4749c2e26527ec39d15a74dcfb1316b4200742a0b}
    - {document: explanations.pdf, page: 14, sha256: eee3a36f97f09b75080958ab87d301002f339f3560524cc4576024dff50ddfa2}
    - {document: explanations.pdf, page: 15, sha256: 468bf1d8080851df5fc0f4b94179701d70b4e8f286ca8c56f3f77704b4f5ee71}
    - {document: scoring-guidelines.pdf, page: 1, sha256: b51b877965b03b9e2cc7b95c63c931f6278177be0874ef64e8e6a7305426c8f9}
    - {document: scoring-guidelines.pdf, page: 2, sha256: a01d0364178656b16ff8861188d89e0de251cdd5721a4b99d6a94a9a39af58d2}
    - {document: scoring-guidelines.pdf, page: 3, sha256: 2e91c3562994981da9142f636a1474dfc17ebdf4ed81b40494a27c8e72ef5b49}
    - {document: scoring-guidelines.pdf, page: 4, sha256: 0fe817111825396da3dd1b447711443724a5f5832fc4f683ab3d8924788f8707}
    - {document: scoring-guidelines.pdf, page: 5, sha256: ed172804be628b38d03df49c1d791d5ddecb146a0898a1058f6478cde0d360a1}
    - {document: scoring-guidelines.pdf, page: 6, sha256: ec5576b045991b09064e6e1b39fa08cd4c8bfa8710bddf7fa780a0b693c2ff28}
    - {document: scoring-guidelines.pdf, page: 7, sha256: f86faf27ffc7d425479f399822602321b9a41f21c3bd351a55048268706ea3c3}
    - {document: score-worksheet.pdf, page: 1, sha256: f45c62943a9e40830346f7cfa74416bdb038eb657fe191d079765b152ccc9650}
~~~
