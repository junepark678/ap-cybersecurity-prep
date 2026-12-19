# Practice Exam 1 · Astra round 12

## Header

| Field | Value |
| --- | --- |
| Exam, stage, round | exam-1 · astra · 12 |
| Reviewer and date | gpt-6.3-astra · 2026-12-20 |
| Revision | `3f62ede969b946882cdd27a643508608a2c6afb2` · issue #53 |
| Exam hash | `7d3b6ad14cf35c499437f7ed257237d6853c5c71550a30a268ee2eddbe16194c` |
| Scope | Changed under R16. The shared source s02 reopened exam-1-q24, exam-1-q25 and exam-1-q26. I rescored C5, C7 and C9 across the whole exam. |
| Page changes | Section I page 8 and explanations page 6. No removals. |

## Solve table

I saved these answers and reasons from Section I pages 8–9 before opening the key, records, plans, reports, ledger or verification results. The saved solve table has SHA-256 `0f3db7cde3b128ce0841c0fc013a4df80060de69ac80d4af57e8e4694cf3ee1f`.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 24 | exam-1-q24 | 302d1ff29d60 | D | D | yes | agree | – |
| 25 | exam-1-q25 | ded7a01a2b5d | C | C | yes | agree | – |
| 26 | exam-1-q26 | 0cf8449b243e | D | D | yes | agree | – |

Only these three item hashes changed from round 11. I matched 57 other questions and the FRQ to earlier full Astra solves at their current hashes. The FRQ hash is `1eed74a47d2015a66d2466a0a9a89bd3e66572365c7adc62aabe072c91da426d`. Its subpart scores and C6 review carry under P34.

## Scores

| Criterion | Score | Findings that lowered it |
| --- | ---: | --- |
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

### astra-r11-01 · Q24 distance inference

**Fixed · C1 · Minor · previous deduction 1, current deduction 0.** Rule 6.5 places factual accuracy in the explanation under C1. I checked `exams/exam-1/stimuli/exam-1-s02.yaml` lines 8–29 and `exams/exam-1/items/q24.yaml` lines 38–48 and 53–61 against Section I page 8 and explanations page 6.

Round 11 treated signal strength as proof of relative distance without stating when that inference applies. The introduction now explicitly asks students to assume that nearer receivers get stronger readings. The explanation applies that premise, and the A and D evidence explicitly limit the farthest and nearest claims to the assumption. The question asks for a site among three known locations. Both scans support the south stairs under that model. No exact distance or general claim about indoor propagation is needed.

No new or unresolved Astra finding remains.

## Coverage

### Changed items

I checked the wall log and verified that the clean index, skills, scope boundaries, calibration and exam format match certified revision `13f1685`. I read s02, all three records, their slots and the printed answers. I worked each question from its own evidence, then checked the set together.

- **Q24 · 3.5.E.1 · 3.D.** The stem identifies the suspect broadcast. Locating its source still requires comparing the digital readings at the three known sites. South, lounge and north read −44, −66 and −71 dBm at 08:25, then −45, −62 and −72 at 08:30. South leads by 22 and 17 dB. North reports first but ranks last. The lounge gains 4 dB and still trails. C denies the location evidence the exercise supplies. D alone fits. The scheduled scans and localization fit the objective without requiring a radio formula. No registered recipe converts these readings to a site, so conceptual verification is appropriate.
- **Q25 · 1.3.B.2 · 1.A.** Row 7 announces a 09:00–09:05 test in the dispatch office. Reports and schedules traverse the affected wireless frequencies in opposite directions. A and B each spare one direction. D includes the separate printer cable. The availability consequence gives C, consistent with `logs.radio-test`.
- **Q26 · 3.5.B.3–4 · 3.C.** At or above 90%, ev-41 and ev-45 alert. Staff also confirm ev-43 at 88% and ev-46 at 84%, both silent. All three benign rows are silent. A counts only the alerts, B mistakes 52% for a reason to raise the cutoff and runner-up C overlooks ev-46. D matches `logs.reviewed-misses`. Comparing scores, flags and later outcomes supports the hard rating and AI output-review tag.

The two medium questions ask for a site and an effect. Only Q26 asks for a best assessment under a stated standard. All three use parallel free-order choices at the planned letters. Their evidence and misconception tags track the actual errors. Q24 D is the sole longest choice at 95 characters versus 81–83. Only seven of 60 keys are uniquely longest. I found no reliable grammar or length cue.

### Decisions across forms and leakage

I read the Opus batch findings after saving the solves and checked the affected objectives against current records on all four other forms. **batch-opus-r1-05** was Minor and still open in the latest Opus batch report. The repeated decision is gone on this revision. Formal disposition belongs to the batch reviewer.

| Item | What remains after names and numbers are removed |
| --- | --- |
| Q24 | No per-zone link counts or total-loss test remain. Exam 2 A(i) diagnoses a disruption from complete loss in one zone and A(ii) plans a noise check. Exam 3 Q51 identifies a near-copy name. Exam 4 A(i–iii) compares radio IDs with a register, distinguishes simultaneous radios from a channel change and plans repeat scans. Its signal values never decide the answers. The other 3.5.E questions cover a switch surge, possible redirection and a suspected internal scan. Only this question ranks reception across sites. |
| Q25 | The earlier transfer question remains. It predicts which traffic a known test interrupts. It supplies no counts or diagnostic rule for Exam 2 A(i). Exam 4 Q44 classifies a mobile survey. |
| Q26 | The missed-event count remains. Exam 2 Q56 addresses classification at scale, Exam 3 Q23 traces a probability to a row, Exam 4 Q52 selects a threshold under two constraints and Exam 5 Q58 interprets one alert. |

The flagged neighbours also differ. E1 Q22 traces a switch mechanism while E5 Q39 assesses capture likelihood and exposed information. E5 Q08 checks a timed yard breach and loss of power, E2 Q06 checks an escort's departure and E1 Q18 classifies discarded-paper exposure. E1 Q33 matches a permit while E2 Q54 finds traffic still allowed after a protocol mismatch. E3 Q40 locates evidence of a passive sensor while E2 Q11 asks which equipment can block packets.

The two scans, later test notice and table of other events are independent. The new premise supplies no transfer or alert answer. Neither section discloses another answer. The three original fingerprints fit their decisions and avoid the calibration exclusions. I read the duplicate and leakage reports, including the empty waiver list.

### Whole exam

I read Section I pages 1–20 and Section II pages 1–19, the 60 explanation texts and the 14 model responses. I checked the manifest, key, answer sheet, worksheet, FRQ plan, alternative text, registry and compiled package.

**C5.** Directions and answer spaces fit 60 four-choice questions in 80 minutes, a ten-minute break and one 50-minute FRQ. The worksheet uses 70% and 30%. The 37/60 and 9/14 example gives 62.45% after rounding. Every printed key matches the compiled grid. Each letter occurs 15 times, the longest run is two and distances to forms 2–5 are 46, 47, 44 and 46.

Unit counts are 6/10/14/14/16 across 24 topics. Skill categories split 18/24/18 with four AI reviews. The plan distributes recognition, application and judgment evenly. I counted 20 stem-only, 13 log, ten configuration or table, eight message or document, five command-output and four figure items. Easy, medium and hard counts are 16/29/15, with 3/3/5/4 hard questions by quarter and none in the first eight.

The added premise takes the reading load to 6,029 words, 3.1% below the five-form mean of 6,222.4. The two s02 prose blocks total 142 words. Stems and choices average 67.3 words. The estimate of 3,996 seconds leaves 804 seconds for review and slower work. The set allows 230 seconds for three questions drawing on separate parts of the exhibit. This is plausible under R6 and remains untested with students.

The station print server has six sources in planned order and 14 binary criteria under the R3 split of 2/2/3/3/4. The verbs, skills, objectives and source references match the plan. A(i) combines the sign-in pattern with the investigation, C(iii) requests the permission command and D(i) reconciles the rules with the recorded decision. Both R3 and R6 are documented as design assumptions.

**C7.** Grouping the records yielded 59 MCQ objectives, 60 concepts, 12 task shapes, 12 evidence kinds, four directions, 49 scenarios and 180 distinct misconception tags. Only 4.4.A repeats. Q3 follows process ancestry while Q48 checks a running service against policy. The FRQ uses that objective for the damage timeline and malware evidence. No task shape runs longer than two questions. The 16 set questions vary the evidence and work across calls (15–17), controller events (24–26), routes and rules (32–34), facilities (40–43) and file activity (51–53). I found no interchangeable sets or recurring content pattern that predicts a key letter.

**C9.** The fictional sites, accounts and hosts fit the Exam 1 namespace. The controller uses local access-point labels in its event data. Addresses fall within private or documentation blocks. The directions and evidence keep the work introductory and defensive. I checked original scenarios, student wording and calibration identifiers. The compiled question sections contain no keys, explanations, scoring or alignment fields. Those are separate under `answers`.

### Presentation and verification

I inspected both changed pages at 160 dpi. Section I page 8 keeps the premise, six readings, test notice, seven table rows and Q24 together. Row numbers, continuation marks, columns and the footer directing readers to page 9 are clear. Explanations page 6 keeps Q23–25 and their option labels intact. The revised A and D lines fit with no clipping, broken characters or production notes.

| Document | Visually inspected this round | Unchanged pages carried under P33 |
| --- | --- | --- |
| Section I | 8 | 1–7, 9–20 |
| Section II | – | 1–19 |
| Answer sheet | – | 1 |
| Answer key | – | 1–2 |
| Explanations | 6 | 1–5, 7–15 |
| Scoring guidelines | – | 1–7 |
| Score worksheet | – | 1 |

| Check | Result |
| --- | --- |
| Setup and content | Python 3.12 setup, root inventory check, guard with generated media outside the checkout, registry, safety and style passed. The three length warnings concern fx-verify fixtures. |
| Five exam READMEs | Each form passed validation, verification, complete blueprint conformance and key checks, compilation and compile check. Counts and hashes matched. Optional refreshes of copies of forms 2–5 left their READMEs identical. |
| Verification | Script-verified and conceptual counts were 21/39, 14/46, 15/45, 11/49 and 21/39 in form order. The Exam 1 FRQ passed with three script-verified and eleven judgment-only criteria. The FRQ gate passed. |
| Bank | Blueprint check and joint complete conformance and key checks passed. The duplicate scan covered 385 items and 70 FRQ parts with no failing, waived or reported pair and no leak candidate. |
| Tests | All 63 Exam 1 evidence, radio and set tests, 120 plan and freeze tests and seven exam README tests passed. |
| Print | The root pilot compile and render examples and their checks passed. Each exam passed offline PDF qualification and checksum verification on a fresh output mount, with 74/75/75/77/77 entries. All 65 Exam 1 page hashes matched the independent render. |

All assigned items and pages were covered. Under the issue #53 light verification instructions, the orchestrator retains the full `make check` gate. I assumed no published statuses. The separate synthetic fixture release rehearsal was outside this exam review.

## Ledger entry

The round records the three independent solves, the fixed finding and all 65 page hashes. The hash snapshot is `reviews/exam-1/hashes-astra-r12.json`.

~~~yaml
- stage: astra
  reviewer_model: gpt-6.3-astra
  date: "2026-12-20"
  exam_hash: 7d3b6ad14cf35c499437f7ed257237d6853c5c71550a30a268ee2eddbe16194c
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
    - {id: exam-1-q24, hash: 302d1ff29d602b1b9badd04679b17041515262ef76975ba689535329378b679c, full_solve: true}
    - {id: exam-1-q25, hash: ded7a01a2b5d682ca3a5e26f42720bcb9e5c780a6bfc4ccc06a0b86cc08958a6, full_solve: true}
    - {id: exam-1-q26, hash: 0cf8449b243ee841687c32443742a77d495ebf07c37bfc7e6023d3ec016ef6d3, full_solve: true}
  findings:
    - {id: astra-r11-01, status: fixed, item: exam-1-q24, criterion: "1", summary: "The shared introduction states the distance assumption and the Q24 explanation and option evidence apply it to both scans."}
  report: reviews/exam-1/astra-r12.md
  pages:
    - {document: section-i.pdf, page: 1, sha256: a9e262522d8bad577704d9c3788a1c56b2f18e5c49803508e34418645b450393}
    - {document: section-i.pdf, page: 2, sha256: 55fc2308241692c80c14a9728bb3f5652f6c0d7ff633d2eb8a5977b6ac7e5c20}
    - {document: section-i.pdf, page: 3, sha256: c6aed6b24a29b434fd921536f84fe3b723c7d33e9c94d8821cb89d35a09d7df3}
    - {document: section-i.pdf, page: 4, sha256: f7c157b1ea70eabfe18036d5569ffdbab3942e6597a34b452e00563918774052}
    - {document: section-i.pdf, page: 5, sha256: fc33178efeab7d75a24043ad47b74c862069f561e572846a61d4b270487a8b2c}
    - {document: section-i.pdf, page: 6, sha256: 7d6007aefc44b3068009d76475bfbe8b7e8e09718510aaea9c53cd9d41047c7d}
    - {document: section-i.pdf, page: 7, sha256: 669480b2b9634a99cfb35436378a28b90df7491edfa5cbdedb926e3ccbf024be}
    - {document: section-i.pdf, page: 8, sha256: c1e9630b6c2b544c63362476b4401d185b01bb7a55460293f468a1cb4188a9e9}
    - {document: section-i.pdf, page: 9, sha256: 618fc0507f107393828f8608fb14bd8fb4c6e8050e783909c2c4ed2b674021a9}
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
    - {document: explanations.pdf, page: 6, sha256: 86d5798f74910538c8b1e99a3cd1a923f8abbc1140ef3da6ca6dfef25a47112b}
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
