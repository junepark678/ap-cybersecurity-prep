# Practice Exam 1 · Astra round 8

## Header

| Field | Value |
| --- | --- |
| Exam, stage, round | exam-1 · astra · 8 |
| Model and date | gpt-6.3-astra · 2026-12-20 |
| Reviewed commit | `2357143eb7cf7e45aa1cd80bb810698ac540c8d5` |
| Exam hash | `9a66f0844447e48e18435561204cb2c0d1587cdad3209d68f9f382f8c9a7fec4` |
| Scope | Changed under R16 · exam-1-q24, exam-1-q34, exam-1-q59 and frq in full · C5, C7 and C9 across the form |
| C8 | Section I 8, 12, 20 · Section II 2 · explanations 6, 8–15 · scoring guidelines 5 · no removals |

## Solve table

I saved the booklet answers, evidence and 14 point estimates in the Astra bundle before opening the key, item records, guidelines, plans, verification results, other reports or engineering diff. The saved solve table has SHA-256 `ec8a393b592e1c837b9fdb1fa3684c400d067c28206437e33b860fb68ec73739`.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 24 | exam-1-q24 | 71536a6b5a4e | D | D | yes | agree | – |
| 34 | exam-1-q34 | 0774ef6619a0 | D | D | yes | agree | – |
| 59 | exam-1-q59 | 595f011922db | B | B | yes | agree | – |
| II | frq | 580af98a6913 | 14/14 | 14/14 | yes | agree | – |

**Q24.** In rows 3 and 5, 50/64 and 51/66 remained connected. The 14 and 15 failures are the largest counts, but the hall lacks the area-wide loss in 3.5.E.2. Repetition cannot supply that missing condition. Recovery cannot settle it either, since even the lounge's 9/9 and 8/8 losses cleared. The question asks about an indicator, leaving the physical cause open. This is a medium 3.D inference. The radio-evidence recipe requires locating a zone and assessing confirmation, so it cannot decide these reasons.

**Q34.** A delivery from .85 enters the archive on TCP destination 8444. Default denial covers it before the addition. A is the closest miss because 52012 belongs to the client, B repeats the preview permit on 8443 and C reverses direction. D admits the service and leaves UDP and the other services alone. The service-addition result agrees. This 2.D change requires translating a requirement and matching direction, service and endpoint across tables under 3.4.D.1–2. Those linked distinctions support the hard rating and the stated judgment constraint.

**Q59.** Rows 1/5, 2/6, 3/7 and 4/8 pair four outside addresses with two different accounts each. The first and last events span three seconds. Taking .81 because it appears first loses six accounts. No address repeats an account. A shared source is optional under 4.4.D.3. The evidence supports a distributed suspected spray without establishing password equality. Reviewing the AI's narrower interpretation requires recognizing the attack pattern in the log (3.D, medium, output-review). A top-source or top-account count cannot decide that interpretation.

The two evidence questions ask which inference the facts support. Neither ranks competing remedies. I checked all 12 choices, evidence lines, misconception tags, free ordering and planned letters. The paired yes/no and keep/narrow choices require the right reason. The four firewall changes have parallel syntax. No cue or alternative key survived.

### Free response

| Part | Independent response and deciding evidence | Before | After | Verdict |
| --- | --- | --- | --- | --- |
| A | Testing method and provenance | 2/2 | 2/2 | agree |
| A(i) | Online. S1 6–10 records five ipike failures at two-second intervals. S2 2 confirms list entries reached the live service. | 1/1 | 1/1 | agree |
| A(ii) | S1 6–10 links ipike and release[864] to S2 1–2's second list using Pike's family names and anniversaries. | 1/1 | 1/1 | agree |
| B | Sign-in controls | 2/2 | 2/2 | agree |
| B(i) | S2 3–4 replaces immediate unlimited retries with a five-minute pause after four failures in a minute across connections. This stops the fifth check and reduces guesses per hour. | 1/1 | 1/1 | agree |
| B(ii) | Lock after three misses. At 06:40:05 the lock would block 06:40:07. Also require the employee's physical token with the password before access. | 1/1 | 1/1 | agree |
| C | Queue rights | 3/3 | 3/3 | agree |
| C(i) | S5 2 gives release.csv a w in the last rw- triplet, so others can edit it. | 1/1 | 1/1 | agree |
| C(ii) | S2 5 removes that write right. A local user outside owner and group could still read the order but could no longer swap two job numbers. | 1/1 | 1/1 | agree |
| C(iii) | `chmod 664 release.csv` leaves owner and group read/write, others read, nobody execute. | 1/1 | 1/1 | agree |
| D | Inbound rules | 3/3 | 3/3 | agree |
| D(i) | S4 4 agrees. TCP 631 from .49 misses 10, matches 20, 30 and 40. Rule 20 permits it first. | 1/1 | 1/1 | agree |
| D(ii) | Move 30 just above 20, preserving fields. Use 10, 30, 20, 40. On TCP 631 the printer passes at 10, .49 stops at 30, the desk and all remaining sources pass at 20. Rule 40 closes other ports and protocols. | 1/1 | 1/1 | agree |
| D(iii) | On the original table with the insertion, S4 7 from printer .17 misses TCP rule 10 on UDP and is blocked by the insertion in place of 40. S4 8 TCP still passes at 10. Both verdicts hold. | 1/1 | 1/1 | agree |
| E | Damage, monitoring and containment | 4/4 | 4/4 | agree |
| E(i) | Ransomware. S6 8 demands payment for the key to unlock the jobs. | 1/1 | 1/1 | agree |
| E(ii) | S6 3, 5, 7, 8 show 60 readable, 24 newly encrypted at 06:43:10 and another 36 at 06:43:18. None remain readable. The notice follows three seconds later at 06:43:21. | 1/1 | 1/1 | agree |
| E(iii) | Compare waiting jobs with protected approved copies locally. Alert on any change. Restricted passenger details and the halted run in S6 make this urgent. One damaged job forces reissue. Public notices are replaceable. Opens alone miss the distinction. Two hours fits three, while both sets take four and managed review takes six. | 1/1 | 1/1 | agree |
| E(iv) | Quarantine seal.bin on the server so ordinary programs cannot open or run the retained copy. S6 9 alone cannot attribute the encryption to it. | 1/1 | 1/1 | agree |

I checked the 14 prompt, model, credit, example and note groups against their cited rows. The model earns 14/14. Method and list identity can earn independently. A PIN alongside a password fails the factor test, and a longer lock after four misses still permits all four. The model's `chmod o-w release.csv` gives 666 minus 002 = 664, while 644 loses group edit. For S4 rows 1–10 the first rules are 20, 40, 20, 20, 40, 20, 40, 10, 20, 40. Desk connections precede the four corresponding sign-in sequences by 1–4 seconds. Reordering changes only row 4. Putting 30 first also works. Restricting 20 to the desk fails for new devices. D(iii) starts afresh and requires explaining UDP even though its hook checks the original TCP verdict only. The order save precedes the file inventory, and damage concerns waiting jobs separately from the revised notice. Counts, classification, monitoring and containment each stand on their own evidence.

## Scores

| Criterion | Score | Findings |
| --- | ---: | --- |
| 1 · Correctness | 100 | – |
| 2 · Alignment and calibration | 100 | – |
| 3 · Distractors and cues | 100 | – |
| 4 · Novelty and leakage | 100 | – |
| 5 · Construction | 100 | – |
| 6 · FRQ and guidelines | 100 | – |
| 7 · Within-form diversity | 100 | – |
| 8 · Presentation | 100 | – |
| 9 · Other findings | 100 | – |
| Overall | 100 | – |

## Findings

No open or disputed Astra finding entered this exam round. No new findings.

### Batch comparisons under P31

These are rechecks of the Exam 1 side. The batch ledger and score remain separate.

| Earlier batch finding | Severity | Result and evidence |
| --- | --- | --- |
| batch-astra-r1-01 | Major | Fixed for Exam 1. S2 6 now protects access by future devices. D(ii) requires precedence for a single refusal. Exam 2 B(ii)'s /16 to /28 source restriction would fail here. |
| batch-astra-r1-02 | Major | Fixed for Exam 1. Q24 rejects high partial counts in a specified hall. Exam 2 A(i–ii) must diagnose complete link loss, locate zone 41 and propose a radio-noise check. The diagnostic concept remains shared. Q24 requires neither the location nor the test. |
| batch-astra-r1-04 | Minor | Fixed for Exam 1. The shared table still pairs delivery and status on 8444, but all four choices are TCP. Removing the status row leaves the decision unchanged. Exam 3 E(iii) hinges on choosing TCP over ALL to preserve UDP. |
| batch-astra-r1-05 | Minor | Fixed for Exam 1. Q59 keeps four sources together, with zero repeated usernames. Exam 3 B(ii) constructs a per-source distinct-user trigger excluding one-user retries. B(i) also needs separate confirmation of a common guess. |

I compared the current 3.4.D, 3.5.E, 4.3.D and 4.4.D items and FRQ earning rules across the other four forms. No new repeat surfaced. Exam 2 Q54 predicts a surviving packet on overlapping ranges. Exam 3 Q39 chooses the enforcing device for local traffic where rule order cannot matter. Exam 4 E(ii) replaces an erroneous existing port and Exam 5 C(ii) inserts an exception before a terminal denial. None decides between delivery's client and server ports or reorders an existing refusal while retaining a general permit. Exam 4 Q37 starts with a confirmed spray and ranks remaining accounts. Exam 5 Q32 tests what later success can establish after hash exposure. The other network diagnoses involve switch flooding, impersonation, redirection and scans. The print server, tailored guessing, ransomware, shadowed refusal and removal of others-write remain distinct in the FRQ matrix.

## Coverage

**Method.** I used the clean-room review brief and the certified framework, skills, scope boundaries, format and calibration. The relevant files match wall-log commit `13f1685`. Calibration is an estimate. I used no external comparison material and read no later-stage report. The container compiled and rendered the pinned commit. Council status, next and the Astra bundle established scope. I compared the round 7 and current inventories and confirmed 57 current, unchanged MCQ solves from Astra history. Only the three changed MCQs and the whole FRQ were solved anew.

**Whole exam.** I read Section I pp. 1–20 and Section II pp. 1–19, including the five exhibits, six FRQ sources, directions and all response prompts. I checked the figure descriptions, answer grid, worksheet, alignment, plans and current scoring records. I grouped the 60 items by LO, shape, evidence, direction, scenario and misconception, then read for runs and answer clues. The only repeated MCQ LO, 4.4.A, asks for parent-process reconstruction at Q3 and a service-state exception at Q48. In the FRQ it supports an incident timeline. Q7 reads group permissions while C changes others' access. Q50 revokes a particular outbound service while D repairs an inbound priority error. Q54 concerns deletion while E(iv) retains a file.

The sets at 15–17, 24–26, 32–34, 40–43 and 51–53 use calls, wireless records, route tables, a facilities brief and a file journal. I checked the members separately and together. The planned interference and score cutoff give no diagnosis for the hall. A route with no checkpoint and a permitted outbound request supply no delivery exception. The remaining sets separate caller cues from verification, vault risks from interventions, and operational effects from attribution and alert behavior. Neither section supplies the changed answers. The calibration avoid list has no matching decision or device/attack combination. The changed records have original scenarios and appropriate fingerprints. The two conceptual items need interpretation beyond the available recipes.

**Construction.** Directions, manifest, worksheet and form agree on 60 four-choice questions in 80 minutes, a ten-minute break and one 14-point response in 50 minutes. The worksheet uses 70% and 30%, with 37/60 and 9/14 giving 62.45%. The following allocations are R6 practice assumptions. The R3 split is also a design assumption.

| Measure | Recount |
| --- | --- |
| Units, topics, LOs | 6/10/14/14/16 · 24 topics with 1–5 each · 59 LOs |
| Skill categories and letters A–D | 18/24/18 · 6/5/3/4, 7/6/6/5, 5/4/4/5 · four AI output reviews |
| Stimuli | 13 log, 10 table/configuration, 8 message/document, 5 command/output, 4 figure, 20 stem-only · 16 set members |
| Difficulty and demand | 16 easy, 29 medium, 15 hard · no hard in first eight · 3/3/5/4 hard by quarter · 20/20/20 planned recognition/application/judgment |
| Load | 5,941 words against a five-form mean of 6,191.6 · 66.4 stem and choice words per item · difficulty index 1.983 against 2.000 |
| Key grid | 15 each · maximum run two · 46/47/44/46 differences from Exams 2–5 · six uniquely longest keys (31, 40, 43, 46, 54, 56) |
| FRQ | Log/table/table/log/table/log · 2/2/3/3/4 points · categories 2 and 3 · 1,314 source and 504 prompt words |

No letter pattern tracked a topic or task. The 3,991-second estimate leaves 809 seconds for review and slower exhibits. The FRQ fits the planned eight minutes for sources, 35 for the short responses and seven for review. Multiple points join sources, including A(ii), D(ii) and E(iii). I checked verb, skill and objective assignments against the plan and clean index, including 1.2.B and 4.4.D for the linked guessing evidence, 4.2.C/D for authentication changes, 5.2.D for modes, 4.3.D for first match, 4.1.B and 4.4.A for damage, 5.6.B for monitoring and 4.3.B for quarantine. The only required written command is taught. Fictional identifiers and inert evidence stay within the introductory defensive scope. Timing and physical print performance were not tested with students.

**Presentation.** I inspected these 14 pages as 150 dpi A4 rasters. Qualification and the reviewed build have identical page inventories. The other 51 pages carry forward under P33.

| Document | Inspected this round | Check |
| --- | --- | --- |
| section-i.pdf | 8, 12, 20 | Zone counts, triage columns, Q34 continuation, eight paired sign-in lines, options and digest widths |
| section-ii.pdf | 2 | All ten S2 rows, including the full exception in row 6 and bottom margin |
| explanations.pdf | 6, 8–15 | Q23–25 and Q30–60, answer headings, evidence, option text, page endings and agreement with records |
| scoring-guidelines.pdf | 5 | Both D(ii) and D(iii), examples, rule and source references and scorer notes |
| answer-sheet.pdf, answer-key.pdf, score-worksheet.pdf | Unchanged · 1, 1–2, 1 respectively | No fresh raster inspection due |

No clipped or misleading break, answer leak, production note or reference error appeared. There were no removed pages.

**Checks.** I ran the authorized light verification. No published statuses were available at this SHA. The orchestrator retains the full `make check` before merge. This round makes no claim that it ran or that the PR has cleared integration.

- Python 3.12 setup passed. All five forms passed validate, verify, complete blueprint conformity and complete key checks. Script-verified/conceptual MCQ counts were 21/39, 14/46, 15/45, 11/49 and 22/38. The combined runs cover the mean and grid checks omitted by single-form runs.
- Blueprint check, FRQ check and FRQ gate passed. Exam 1 has three script-checked and eleven judgment criteria. I recomputed modes, first matches, the changed and maintenance cases, burst timing, counts and costs from the booklets.
- I read both duplicate and leak reports. For 385 items and 70 FRQ parts there were zero failed, waived or reported pairs and zero leak candidates.
- The five README reproduction sequences passed, including compile and check, count and hash comparison, container PDF qualification and SHA-256 verification. Exam 1's separate root README compile/render and check sequence passed. Its seven documents passed both render checks and all 74 checksums matched. I did not run post-edit README writers, release or app workflows. The four requested pytest files passed 302 tests. The README tests passed seven.
- Registry, safety and style passed. Three length warnings concerned only the fx-verify fixture. The first guard run detected generated build and bundle PDFs. I moved the generated media outside the checkout and reran the guard successfully. The package keeps keys, explanations, alignment and scoring in answers. The student sections omit answer and review fields.

## Ledger entry

The appended Astra round covers four fresh solves. The page inventory in the ledger contains all 65 rows from the build. The build hashes are in `reviews/exam-1/hashes-astra-r8.json`.

~~~yaml
- stage: astra
  reviewer_model: gpt-6.3-astra
  date: "2026-12-20"
  exam_hash: 9a66f0844447e48e18435561204cb2c0d1587cdad3209d68f9f382f8c9a7fec4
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
    - {id: exam-1-q24, hash: 71536a6b5a4e58d395a1f3f1551cd7a7cb955164d680cd564f18f49bcb285cf0, full_solve: true}
    - {id: exam-1-q34, hash: 0774ef6619a0526f717b2337886721eaaf368e88900db23707645dbb8bd3bb01, full_solve: true}
    - {id: exam-1-q59, hash: 595f011922db7aabf6a510d2e4a919d78ec964a9199265e7bc6a96e0c9b3ed65, full_solve: true}
    - {id: frq, hash: 580af98a691357eae74379b9b1b2b7b2fe4fbc043522143be9a6b4d170306456, full_solve: true}
  findings: []
  report: reviews/exam-1/astra-r8.md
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
