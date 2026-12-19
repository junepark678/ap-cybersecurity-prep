# Practice Exam 1 · Astra round 10

## Header

| Field | Value |
| --- | --- |
| Exam, stage and round | exam-1 · astra · 10 |
| Reviewer and date | gpt-6.3-astra · 2026-12-20 |
| Revision | `9addbad1db2054041b686f907d07671673e6b12c` · issue #53 |
| Exam hash | `0fff4b8743dbdc7143d7d2eb91105ed88090106ec9b3117ff35ae03ed196dfbd` |
| Scope | Changed under R16. Q22 and all of s02 (Q24–26). Whole form for C5, C7 and C9. |
| Changed pages | Section I 7–8 and explanations 5–6. No removals. |

## Solve table

I saved the four answers and reasons from the fresh Astra booklet, Section I pages 7–9, before opening answers, records, plans, verification output or prior reviews. The saved `solve-table.yaml` has SHA-256 `877a0dc2f1cacad660392e428125744a15c6d376eda17b3a4a6e468272193a93`.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 22 | exam-1-q22 | 35bbda8187bd | C | C | yes | agree | – |
| 24 | exam-1-q24 | 9254b88e4938 | D | D | yes | agree | – |
| 25 | exam-1-q25 | ee4e8a8133db | C | C | yes | agree | – |
| 26 | exam-1-q26 | a9ec380f0183 | D | D | yes | agree | – |

The 56 other MCQs and the whole FRQ retain full Astra solves at their current hashes. The FRQ hash is `1eed74a47d2015a66d2466a0a9a89bd3e66572365c7adc62aabe072c91da426d`. Its part scores and C6 carry from round 9 under P34.

## Scores

| Criterion | Score | Findings that lowered it |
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

No new finding. Astra had no open or disputed Exam 1 finding entering this round. The two minor batch findings below appear resolved on the Exam 1 side. Their formal disposition belongs to the batch reviewer.

## Coverage

### Changed questions

I checked the wall log and confirmed that the framework, scope, exam format and calibration files match certified commit `13f1685`. I applied the clean index and the estimates in the calibration profile. The diff from the batch review includes Q22's options, evidence, explanation, fingerprint and timing as well as its stem. Q24's explanation and evidence for C also changed. I checked those fields along with both revised log rows.

- **Q22 · 3.1.A.2, 1.A.** In the index's switch model, distinct sources consume table entries. Flooding then lets the laptop receive frames intended for other devices. A needs a changed gateway mapping, B assumes one copied address, and D predicts a complete interruption that the evidence does not imply. Only C connects the method to the exposure. This medium item asks for a causal sequence. The port-count calculation in `logs.switch-surge` cannot decide it.
- **Q24 · 3.5.E.2, 3.D.** Rows 3 and 5 leave 50/64 and 51/66 connected. The hall lacks the area-wide loss indicator. Ranking raw failures (A) and observing them twice (B) miss the extent of the loss. Row 7's recovery (C) cannot establish an earlier cause. D addresses both observations. The lounge stays at 9/9 and 8/8 in rows 4 and 6. All eight summaries balance, and the log advances in five-minute pairs before the notice. This medium interpretation of partial loss differs from the zero-link zone and scan decision in `logs.radio-evidence`. Both Q22 and Q24 correctly require conceptual review.
- **Q25 · 1.3.B.2, 1.A.** The office test in row 9 affects both directions on the same wireless link. A and B each spare one direction. D includes a separate cable. C alone covers the two affected transfers. The two directions and the independent wired path justify medium demand. My result agrees with `logs.radio-test`.
- **Q26 · 3.5.B.3–4, 3.C.** Of four confirmed attacks, ev-41 and ev-45 alert at 96% and 91%. The other two, ev-43 and ev-46, score 88% and 84% with no alert. All three benign events fall below 90%. A checks only alerts, B reverses the effect of raising the cutoff, and runner-up C misses ev-46. D agrees with `logs.reviewed-misses`. Reconciling scores, flags and actual classifications across seven events supports the hard rating, judgment flag and output-review tag.

All four have parallel free-order choices at the planned letters. Their evidence and misconception tags track the individual errors. Only Q26 asks for a best assessment. No scoped key is uniquely longest. Across the form, six of 60 keys are uniquely longest by the style check's character measure (Q31, 40, 43, 46, 54 and 56).

### Repeated decisions and leakage

I compared the current records with the affected rows of the Opus batch report and with the other four exams, including FRQ parts. I stripped away names, values and option order when comparing the work required.

| Item | Result |
| --- | --- |
| Q22 · batch-opus-r1-10, minor | The repeated surge diagnosis is gone. Exam 2 Q16 needs the unexplained port and net increase. Exam 1 asks how the switch exposes traffic. Exam 5 Q39 supplies the filled table and missing entry, then asks about capture likelihood and which data crossed the switch. The shared EK alone cannot decide between its two increased-likelihood options. Exam 4 Q32 applies a port limit. Other 3.1.A items concern name resolution, capacity loss and an altered address binding. |
| Q24 · batch-opus-r1-05, minor | The complete outage opposite a healthy zone is gone from the exhibit and rationale. The rule about full loss remains relevant. Exam 1 rejects the indicator from partial loss despite a high count. Exam 2 A(i) requires a positive diagnosis from all 14 links dropping and A(ii) asks for a confirmation method. The other forms use network impersonation, redirection or scan evidence. |
| Q25 · same set | The shared outage example is gone. The independent row 9 decision remains about which transfers fail during a known test. Exam 2 requires diagnosis and confirmation. Exam 4 Q44 classifies a wireless survey. |
| Q26 · same set | No earlier duplicate decision was attributed to this item. The unchanged table still requires finding every missed attack. Exam 2 Q56 explains classification at scale, Exam 3 Q23 locates probability evidence, Exam 4 Q52 selects a cutoff under two constraints, and Exam 5 Q58 interprets an alert. |

I found no new repeat involving these four items. Of the flagged neighbours, Exam 5 Q8 shares the discarded-paper classification with Exam 1 Q18, but also requires matching a person, time and zone to confirm the breach. Exam 2 Q6 turns on an escort leaving. Exam 1 Q33 matches one outbound permit while Exam 2 Q54 needs a protocol mismatch and overlapping ranges. Exam 3 Q40 locates passive operation in a status record while Exam 2 Q11 asks what equipment can both detect and block.

The four original fingerprints avoid the calibration exclusions. Each set member works with its neighbours covered. The hall reports, later office test and separate model reviews supply distinct evidence. The test notice gives no result for the hall, and the triage table's single copied address gives no switch outcome for Q22. I found no answer disclosed across either section. I read both duplicate and leak reports, including the empty waiver section.

### Whole exam

I read the Section I and II booklets in full, the explanations and model responses, and checked the directions, answer sheet, printed key and worksheet. The schedule is 80 minutes, a 10-minute break and 50 minutes. The worksheet gives 70% to 60 MCQs and 30% to one 14-point FRQ. Its 37 and 9 example yields 62.45%. The 60 printed letters match the compiled grid and planned keys, with 15 per letter and a maximum run of two. Exam 1 differs from forms 2–5 in 46, 47, 44 and 46 positions.

The R6 design assumptions hold. Units contribute 6/10/14/14/16 across all 24 topics. Skill categories contribute 18/24/18. There are four AI reviews, 20 stem-only items and 13 log, 10 configuration/table, eight document, five command-output and four figure items. Easy/medium/hard counts are 16/29/15. Hard counts by quarter are 3/3/5/4 with none in the opening eight. The 5,980 words sit 3.66% below the five-form mean. Stems and choices average about 67 words. Q22 is longer at 110 words but has four closely parallel choices. The estimated 3,996 seconds leave 804 seconds for checking and slower reading. These are estimates without a student trial.

The station print server has the six planned sources in order. All 14 subparts match the verbs, skills, objectives and source assignments. R3 supplies the 2/2/3/3/4 split. A(i) needs both sign-in records and the investigation. C(iii) requires a permission command and D(i) reconciles rule order with a recorded verdict. The design leaves room for written reasoning in 50 minutes.

I grouped all MCQs by objective, shape, evidence, direction, scenario and misconception and compared key letters within the groups. The only repeated MCQ LO, 4.4.A, asks for process ancestry in Q3 and a prohibited running service in Q48. The form has 60 concepts, 12 task shapes, 12 evidence kinds, four directions and 180 distinct misconception tags. No shape runs longer than two. The 16 shared questions use a callback memo (15–17), controller events (24–26), routes and rules (32–34), a facilities brief (40–43) and file activity (51–53). Their decisions and key sequences vary. I found no content-based letter cue.

### Presentation

I inspected the four changed pages as 150 dpi images. Section I page 7 keeps Q22 together and all four camera views match the Q23 alternative text. Page 8 keeps the numbered log, row 9 continuation, triage columns and Q24 legible. The continuation directs readers to page 9. Explanations page 5 holds Q19–22 and page 6 holds Q23–25 with all choices explained, including the corrected row 7 reference. I found no clipping, misplaced labels, broken characters or production notes.

| Document | Pages inspected this round | Unchanged visual coverage carried under P33 |
| --- | --- | --- |
| Section I | 7–8 | 1–6, 9–20 |
| Section II | – | 1–19 |
| Answer sheet | – | 1 |
| Answer key | – | 1–2 |
| Explanations | 5–6 | 1–4, 7–15 |
| Scoring guidelines | – | 1–7 |
| Score worksheet | – | 1 |

Both inventories have 65 pages. The independent qualification render matched the build inventory. No layout change outside the listed pages surfaced.

### Verification

I used Python 3.12 with uv and the offline Debian TeX container. The question sections keep keys, alignment, explanations and scoring in the separate answers object. I checked the fictional names and address ranges, student wording, figure descriptions, calibration identifiers, original scenarios and introductory defensive scope.

| Check | Result |
| --- | --- |
| Setup, guard, registry, safety and style | Passed. I moved generated PDFs and rasters outside the checkout during guard and restored them afterward. Three length warnings came from the fx-verify fixture. |
| Five exam READMEs | Validation, verification, complete blueprint and key checks, compilation, compile checks and statistics passed individually. Statistics matched all five files. Optional refreshes on copies of forms 2–5 left them identical. |
| Verification output, forms 1–5 | Script-verified/conceptual MCQs were 21/39, 14/46, 15/45, 11/49 and 21/39. Exam 1 FRQ check counted three verified and eleven judgment-only criteria. FRQ gate passed. |
| Bank | Blueprint check and joint complete key and conformance checks passed. Duplicate review covered 385 items and 70 FRQ parts. No failing, waived or reported pairs and no leak candidates. |
| Tests | 119 plan and blueprint-freeze tests, three Exam 1 evidence tests and 2,125 verifier and exam README tests passed. |
| Print | Root inventory and pilot compile, render and both checks passed. Each exam qualified on a fresh output mount. Zero render failures. All 74/75/75/77/77 checksum entries passed in form order. |

Under the issue #53 light verification instruction I omitted `make check`. This commit had no published verification statuses to rely on. The orchestrator runs the full gate before merge. The unrelated fixture-release rehearsal is outside this exam review. No assigned item or page remains uncovered.

## Ledger entry

The entry adds four solves and the full page inventory. The build hashes are in `reviews/exam-1/hashes-astra-r10.json`.

~~~yaml
- stage: astra
  reviewer_model: gpt-6.3-astra
  date: "2026-12-20"
  exam_hash: 0fff4b8743dbdc7143d7d2eb91105ed88090106ec9b3117ff35ae03ed196dfbd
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
    - {id: exam-1-q22, hash: 35bbda8187bd986ed32bc05664fe0ca3a493d0298f37cc93472acfdb39258743, full_solve: true}
    - {id: exam-1-q24, hash: 9254b88e49384498f471427816f5552ad2b483f4ed5d921c4a02fc958bf5d963, full_solve: true}
    - {id: exam-1-q25, hash: ee4e8a8133db3e9528f4f3719ca781401a48fb4a1ba19453c3e451775ebcbc79, full_solve: true}
    - {id: exam-1-q26, hash: a9ec380f018330e25fc0e994b4ed2c7b824ab2e9d8c197ace3e65068449f852b, full_solve: true}
  findings: []
  report: reviews/exam-1/astra-r10.md
  pages:
    - {document: section-i.pdf, page: 1, sha256: a9e262522d8bad577704d9c3788a1c56b2f18e5c49803508e34418645b450393}
    - {document: section-i.pdf, page: 2, sha256: 55fc2308241692c80c14a9728bb3f5652f6c0d7ff633d2eb8a5977b6ac7e5c20}
    - {document: section-i.pdf, page: 3, sha256: c6aed6b24a29b434fd921536f84fe3b723c7d33e9c94d8821cb89d35a09d7df3}
    - {document: section-i.pdf, page: 4, sha256: f7c157b1ea70eabfe18036d5569ffdbab3942e6597a34b452e00563918774052}
    - {document: section-i.pdf, page: 5, sha256: fc33178efeab7d75a24043ad47b74c862069f561e572846a61d4b270487a8b2c}
    - {document: section-i.pdf, page: 6, sha256: 7d6007aefc44b3068009d76475bfbe8b7e8e09718510aaea9c53cd9d41047c7d}
    - {document: section-i.pdf, page: 7, sha256: 669480b2b9634a99cfb35436378a28b90df7491edfa5cbdedb926e3ccbf024be}
    - {document: section-i.pdf, page: 8, sha256: eaff99a3f45263c7dc0c1139f0d5745dccd214b27c821bd8f424ebf865f207b2}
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
    - {document: explanations.pdf, page: 5, sha256: 13ad9d8d21f1dc85cc10f4acbd357cf411c85801669eb0912c1a29cf11c1ce7e}
    - {document: explanations.pdf, page: 6, sha256: 706b68906a8f048c1696b012d5487984cce32145ccc71f0c71f20b288a8b8b1e}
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
