# Practice Exam 1 · Astra round 11

## Header

| Field | Value |
| --- | --- |
| Exam, stage, round | exam-1 · astra · 11 |
| Reviewer, date | gpt-6.3-astra · 2026-12-20 |
| Revision | `4394550c5e7601f4f64ba586577472cb5fdc84ef` · issue #53 |
| Exam hash | `522cde488615cb6e7acc19694dcf1cabc4e936a70495159fa3605e010792675e` |
| Scope | Changed under R16. The new s02 reopens exam-1-q24, exam-1-q25 and exam-1-q26. Whole exam for C5, C7 and C9. |
| Changed pages | Section I 8–9 and explanations 6. No pages removed. |

## Solve table

I saved answers and reasons from the new Astra booklet before opening the key, records, plans, verification results or reports. The saved solve table has SHA-256 `5a27627b15142bf16be8028d9ece01609dd929e014d0d5612681b9c31941fd33`.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 24 | exam-1-q24 | dcfdfab70b3a | D | D | yes | flawed | astra-r11-01 |
| 25 | exam-1-q25 | 8c9e8082a8e5 | C | C | yes | agree | – |
| 26 | exam-1-q26 | 1a66ec708b6e | D | D | yes | agree | – |

The 57 remaining MCQ hashes and FRQ hash `1eed74a47d2015a66d2466a0a9a89bd3e66572365c7adc62aabe072c91da426d` match round 10. Their prior full Astra solves and the FRQ subpart scores carry under P34.

## Scores

| Criterion | Score | Findings that lowered it |
| --- | ---: | --- |
| 1 · Item correctness | 99 | astra-r11-01 |
| 2 · Framework alignment and calibration | 100 | – |
| 3 · Distractors and answer spotting | 100 | – |
| 4 · Novelty and leakage | 100 | – |
| 5 · Whole-exam construction | 100 | – |
| 6 · FRQ and scoring guidelines | 100 | – |
| 7 · Diversity inside the exam | 100 | – |
| 8 · Presentation | 100 | – |
| 9 · Other findings | 100 | – |
| Overall | 99 | astra-r11-01 |

## Findings

Astra entered this round with no unresolved Exam 1 findings. The decision behind **batch-opus-r1-05** (Minor, open in the Opus batch ledger) is gone on this build. I recommend marking it fixed in the batch review. Its formal status belongs to that review.

### astra-r11-01 · Q24 infers definite distances from received strength

**Open · C1 · Minor · −1.** Content rule 6.5 assigns factual accuracy in explanations to C1. I checked `exams/exam-1/items/q24.yaml` lines 38–47 and 54–60 against `exams/exam-1/stimuli/exam-1-s02.yaml` lines 8–28, Section I page 8 and explanations page 6.

The explanation says the device is by the stairs. The printed reasons for A and D also say it is farthest from ap-north and nearest ap-south. The introduction explains how to rank received strength. It supplies no condition under which that ranking also orders distances. A wall can weaken the signal at a closer receiver in both scans. Even the smaller difference between north and the lounge (5 dB in the first scan) is treated as proof of distance. Students could come away thinking the weakest reception proves the greatest distance.

D is still the unique best lead. Both scans strongly favor the stairs and C denies that signals can help locate a transmitter at all. The deduction covers the certainty of the explanation once, with no second deduction for the same wording in the option evidence.

**Candidate fix.** State the simplifying assumption in the stimulus. “For this exercise, assume that the closer an access point is to this transmitter, the stronger its reading.” Keep the comparison across the three sites and the two scans.

## Coverage

### Changed items and answer checks

I checked the clean-room wall log and the certified framework, skills, scope boundaries, exam format and calibration profile at `13f1685`. I read the three item records, all of s02 and the corresponding slots. The log has ordered timestamps, one controller, two scans five minutes apart and a later notice for a different site. The model table explicitly concerns other events.

- **Q24 · 3.5.E.1 · 3.D.** The student uses detection logs to locate a suspected impersonating transmitter. The stem supplies the suspect name. At 08:25, south reads −44 dBm, lounge −66 and north −71. At 08:30 the readings are −45, −62 and −72 respectively. South leads the next strongest receiver by 22 and 17 dB. North reports first twice but hears the weakest signal. The lounge improves by 4 dB and remains well behind. The order and trend distractors lose on the actual values. C overlooks the use of several receivers at known sites. The index teaches signal triangulation at this level. No formula or exact coordinates are needed. No registered recipe infers a search area from signal readings, so conceptual verification fits.
- **Q25 · 1.3.B.2 · 1.A.** The 08:40 notice in row 7 names the office, frequencies and 09:00–09:05 window. Reports go up and schedules come down over the affected link. A and B spare one direction each. D includes the independent printer cable. C agrees with my recomputation and `logs.radio-test`.
- **Q26 · 3.5.B.3–4 · 3.C.** Staff confirm four attacks. At the inclusive 90% cutoff ev-41 and ev-45 alert at 96% and 91%. The two misses are ev-43 at 88% and ev-46 at 84%. No benign row alerts. A considers alerts alone, B reverses the cutoff effect and runner-up C misses ev-46. D agrees with `logs.reviewed-misses`. The separate score, flag and outcome checks support hard demand and the AI output-review tag.

Q24 and Q25 require medium-demand comparisons. Only Q26 asks for a best assessment and carries a runner-up. The planned free-order letters, parallel choices and misconception tags fit the decisions. Q24 D is longest at 95 visible characters against 81–83. Seven keys in 60 are uniquely longest by the style measure, with no reliable length cue.

### Novelty and independence

I read the affected entries in both Opus batch reports after saving my solves. I compared the other four forms by decision and evidence, including every 3.5.E cell and the shared-source neighbours.

| Item | Result after removing names and values |
| --- | --- |
| Q24 | The per-zone link counts and the test for total loss have disappeared. Exam 2 A(i) diagnoses jamming from complete loss in one zone and A(ii) locates a noise check. Exam 3 Q51 selects a deceptive spelling among broadcasts. Exam 4 A(i) checks a radio against the register, A(ii) distinguishes simultaneous IDs from channel changes, and A(iii) schedules repeated ID checks. Its signal values play no deciding role. Only Exam 1 compares reception at three known places. The remaining 3.5.E items concern a switch surge (E2 Q16), redirection (E4 Q39) and an internal scan (E5 Q27). |
| Q25 | The test notice moved from row 9 to 7. The transfer decision remains. It asks about the effect of known interference. Exam 2 asks for diagnosis and confirmation, and Exam 4 Q44 classifies a mobile survey. |
| Q26 | The original missed-event decision remains. E2 Q56 considers classification at scale, E3 Q23 finds a supporting probability, E4 Q52 chooses a cutoff subject to two limits and E5 Q58 interprets one alert. |

I also checked the flagged neighbours. E1 Q22 traces how the switch exposes traffic while E5 Q39 asks about capture likelihood and data scope. E5 Q08 now tests a timed yard breach and power loss. E2 Q06 tests an escort leaving and E1 Q18 classifies discarded-paper exposure. E1 Q33 matches a permit while E2 Q54 tests a remaining path through overlapping rules. E3 Q40 locates evidence of passive operation while E2 Q11 asks which equipment can block traffic.

All three changed items work with their neighbours covered. The scans, future test and independent model results answer separate questions. I found no disclosure elsewhere in either section and no match in the calibration avoid list. The original fingerprints describe the actual tasks. I read both duplicate and leakage reports, including the empty waiver section.

### Whole exam

I read both booklets in full, all 60 explanation texts and the 14 model responses. I checked the manifest, answer sheet, key, worksheet, package fields and FRQ plan. Section I allows 80 minutes for 60 questions, followed by a 10-minute break and 50 minutes for one FRQ. The worksheet weights are 70% and 30%. The 37/60 and 9/14 example rounds to 62.45%. All printed letters match the compiled grid, with 15 per letter, longest run two and distances of 46, 47, 44 and 46 from forms 2–5.

The R6 assumptions fit the records. Unit counts are 6/10/14/14/16 across 24 topics and skill counts are 18/24/18 with four AI reviews. There are 20 stem-only items, 13 log, ten configuration/table, eight document, five command-output and four figure items. Difficulty counts are 16/29/15 for easy/medium/hard, with 3/3/5/4 hard items by quarter and none in the first eight. The 6,014 words are 3.3% below the five-form mean of 6,219.4. Stems and options average 67.3 words. The estimate of 3,996 seconds leaves 804 seconds for slower work and review. Timing remains an estimate without a student trial.

The station print server has the six planned sources and the R3 split of 2/2/3/3/4 across 14 binary criteria. A(i) combines S1 and S2, C(iii) requires a permission command and D(i) reconciles the firewall table with a recorded decision. The planned verbs, skill categories, source order and response space fit the 50-minute section. The unchanged FRQ retains its C6 review.

Grouping by objective, task, evidence, direction, scenario, misconception and key yielded 59 MCQ objectives, 60 concepts, 12 task shapes, 12 evidence kinds, four directions, 49 scenarios and 180 distinct misconception tags. Only 4.4.A repeats, covering process ancestry in Q3 and prohibited service state in Q48. No task shape runs beyond two questions. The 16 set questions use calls (15–17), controller events (24–26), routes and rules (32–34), facilities (40–43) and file activity (51–53). Their evidence, decisions and key sequences vary. I found no recurring content cue for the right letter.

### Presentation

I examined 150 dpi images of every changed page. Section I page 8 keeps the six readings, row 7 notice, model table and Q24 together. Continuation arrows and column headings are clear. Page 9 resumes the set with the correct row reference and separates Q27–29 cleanly. Explanations page 6 holds Q23–25 with their labels and reasons intact. No clipping, broken characters or production text appeared. The accuracy concern on page 6 is recorded under C1.

| Document | Inspected visually this round | Carried under P33 |
| --- | --- | --- |
| Section I | 8–9 | 1–7, 10–20 |
| Section II | – | 1–19 |
| Answer sheet | – | 1 |
| Answer key | – | 1–2 |
| Explanations | 6 | 1–5, 7–15 |
| Scoring guidelines | – | 1–7 |
| Score worksheet | – | 1 |

### Verification

I reviewed the diff from `c1f2d28` through `4394550` under tools, tests, docs and blueprints. The radio helper now gets the date and controller from the caption and checks named zones in the introduction. It still ties the question to the last notice by site and row, checks the upcoming interval and distinguishes both wireless transfers from the cable. The older evidence recipe retains its three-zone, paired-summary and no-scan conditions. The added test exercises unrelated preceding events, a missing zone mapping and a missing scan statement. The hook does not validate Q24's location inference. I recounted 297 distinct Section I EKs after the approved slot move, consistent with the new floor and the blueprint documentation.

| Check | Result |
| --- | --- |
| Environment and content | Python 3.12, uv setup, registry, safety, style and root README inventory passed. Guard initially detected the review PDFs and rasters. It passed with the generated media moved outside the checkout. The three style warnings concern fx-verify fixture lengths. |
| All five exam READMEs | Each form passed validation, verification, complete conformance and key checks, compile and compile check. The statistics and hashes matched. Optional README refreshes on copies of forms 2–5 left them identical. |
| Verification counts | Script-verified/conceptual MCQs in form order were 21/39, 14/46, 15/45, 11/49 and 21/39. The Exam 1 FRQ passed with three script-verified and eleven judgment-only criteria. The FRQ gate passed. |
| Bank | Blueprint check and joint complete key and conformance checks passed. The duplicate report covered 385 items and 70 FRQ parts, with zero failing, waived or reported pairs and zero leak candidates. |
| Tests | 120 plan and freeze tests, 63 Exam 1 evidence, radio and set tests, and seven exam README tests passed. |
| PDF | The offline Debian TeX render and independent qualification agreed on all 65 Exam 1 page hashes. Each exam passed both render checks and checksum verification on a fresh output mount, with 74/75/75/77/77 entries. The root pilot compile and render examples and their checks also passed. |

The two question sections contain no answer fields. The answers object holds the key, alignment, explanations and scoring. I checked the fictional identifiers, address ranges, calibration anchors, original scenarios, directions and introductory defensive scope. Under the issue #53 light verification instruction, I left `make check` to the orchestrator. No published status was assumed. The separate fixture-release rehearsal is outside this review. Every assigned item and page was covered.

## Ledger entry

The ledger records the three new solves, one open finding and the complete page inventory. The hash snapshot is `reviews/exam-1/hashes-astra-r11.json`.

~~~yaml
- stage: astra
  reviewer_model: gpt-6.3-astra
  date: "2026-12-20"
  exam_hash: 522cde488615cb6e7acc19694dcf1cabc4e936a70495159fa3605e010792675e
  scores:
    "1": 99
    "2": 100
    "3": 100
    "4": 100
    "5": 100
    "6": 100
    "7": 100
    "8": 100
    "9": 100
    overall: 99
  covered_items:
    - {id: exam-1-q24, hash: dcfdfab70b3a23217f8456d04dfdd2f2f836329925074a9bf9c113f647744663, full_solve: true}
    - {id: exam-1-q25, hash: 8c9e8082a8e5a3f550634988da0aae6f4b7c9c2c41fde6c4dffd64f6a34cb043, full_solve: true}
    - {id: exam-1-q26, hash: 1a66ec708b6e5673fe0a7c97cf9d5db5966fa6e98544aa70314db400da876038, full_solve: true}
  findings:
    - {id: astra-r11-01, status: open, item: exam-1-q24, criterion: "1", summary: "Q24 treats received strength as proof of nearest and farthest distances without stating that assumption."}
  report: reviews/exam-1/astra-r11.md
  pages:
    - {document: section-i.pdf, page: 1, sha256: a9e262522d8bad577704d9c3788a1c56b2f18e5c49803508e34418645b450393}
    - {document: section-i.pdf, page: 2, sha256: 55fc2308241692c80c14a9728bb3f5652f6c0d7ff633d2eb8a5977b6ac7e5c20}
    - {document: section-i.pdf, page: 3, sha256: c6aed6b24a29b434fd921536f84fe3b723c7d33e9c94d8821cb89d35a09d7df3}
    - {document: section-i.pdf, page: 4, sha256: f7c157b1ea70eabfe18036d5569ffdbab3942e6597a34b452e00563918774052}
    - {document: section-i.pdf, page: 5, sha256: fc33178efeab7d75a24043ad47b74c862069f561e572846a61d4b270487a8b2c}
    - {document: section-i.pdf, page: 6, sha256: 7d6007aefc44b3068009d76475bfbe8b7e8e09718510aaea9c53cd9d41047c7d}
    - {document: section-i.pdf, page: 7, sha256: 669480b2b9634a99cfb35436378a28b90df7491edfa5cbdedb926e3ccbf024be}
    - {document: section-i.pdf, page: 8, sha256: 42b9d2a0d65c37119d4399c216d1fbaf718a4c0f2005ae4b0e82bc385a8e98a0}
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
    - {document: explanations.pdf, page: 6, sha256: e34728b6e21b018e476e4cfde6f4eec53e907906141b30996142af9beb24cb33}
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
