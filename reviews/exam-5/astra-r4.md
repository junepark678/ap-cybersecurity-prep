# Practice Exam 5 · Astra round 4

Reviewer `gpt-6.3-astra` · 2026-12-20 · issue #52

Commit `925ca60bc10562cd0f406bfd32f0d5a0e9a53bf3`

Exam hash `dfdfb2ab818558dd83b5a9a959ec32e52726fe80022e10618865f91586a67d10`

**Changed scope.** Council named exam-5-q13, exam-5-q14, exam-5-q17, exam-5-q18, exam-5-q30, exam-5-q31, exam-5-q45, exam-5-q46 and exam-5-q58. The changed pages are Section I 6, 11, 16 and 17 and Explanations 4–6, 9, 12–13 and 16. No pages were removed. I reread the entire exam for C5, C7 and C9.

## Solve table

I saved the booklet answers and reasons before opening answer materials, records or the ledger. I also solved Q19–20 and Q43–44 to check both sets in full, and answered the unchanged FRQ for the cross-section comparison. The round 3 hash comparison confirms unchanged siblings in both sets, so neither resolved stimulus changed. The other 47 MCQs retain Astra's earlier full solves under P34.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 13 | exam-5-q13 | 1492cecfe612 | D | D | yes | agree | - |
| 14 | exam-5-q14 | db4f7caf0319 | D | D | yes | agree | - |
| 17 | exam-5-q17 | 504186819d74 | D | D | yes | agree | - |
| 18 | exam-5-q18 | 47c5f5972997 | B | B | yes | agree | - |
| 19 | exam-5-q19 | 81ce98606364 | D | D | yes | agree | - |
| 20 | exam-5-q20 | 3a9aa2d14d68 | C | C | yes | agree | - |
| 30 | exam-5-q30 | c3b41e3715f7 | A | A | yes | agree | - |
| 31 | exam-5-q31 | a138b54339f8 | A | A | yes | agree | - |
| 43 | exam-5-q43 | dce4754a4740 | C | C | yes | agree | - |
| 44 | exam-5-q44 | d9a60885702f | C | C | yes | agree | - |
| 45 | exam-5-q45 | f45e5e31a000 | B | B | yes | flawed | astra-r4-01 |
| 46 | exam-5-q46 | c41f258b6237 | C | C | yes | agree | - |
| 58 | exam-5-q58 | e5725287cf8a | B | B | yes | agree | - |

### Evidence for the choices

| Q | Evidence and elimination |
|---|---|
| 13 | Rows 2 and 3 installed UP-27. Row 4 failed for lack of disk space, so the prudent assessment keeps the kiosk exposed. Row 5 lacks the service entirely. Counts sum to four. |
| 14 | The 310 false alerts per day at the hub dominate workload. The known threats have published signatures, unlike the office pair. Dropping signatures from the hybrid segment or adding anomaly analysis to tablets fails the workload goal. |
| 17 | The unsupervised lobby still holds local records for copying. There are no saved records in the supervised office, but loss of a week of printing remains possible there. Delivery interruption is explicitly excluded. |
| 18 | A programmer can review the proposed code. The street went away, but the phone is still exposed. Town is permitted. The clerk lacks the programming qualification. |
| 19 | A remote calculation that uses the input directly is the evidence of missing independent server validation. |
| 20 | Both views need design, implementation and sample testing before release. |
| 30 | Every row 6 match is inbound TCP 443 from .38, inside row 4 at its lower endpoint. Row 1 is UDP, 2 outbound, 3 ends at .37. Row 5 still decides .58 to .67 and 7 uses 8443. |
| 31 | Distinct records must share a digest if they outnumber possible outputs. A digest has more possible outputs than bits. Repeating an input gives the same result without adding a distinct record. |
| 43 | The first unapproved mismatch for orders comes at 08:45 after matching at 08:20. The binmap change is approved. |
| 44 | The first scheduled check after 09:05 is at 10:00, forty minutes past the 09:20 deadline. |
| 45 | Split the nine bits into rw-, r--, ---. Only the owner triplet has w. Membership cannot move the write bit. |
| 46 | 13:50:06 minus three seconds is 13:50:03. Among the first three alerts only row 3 is both for P and from the prevention system capable of blocking. |
| 58 | 84% exceeds the 80% trigger. It is the model estimate for this event, neither confirmation nor a packet fraction, and warrants review. |

### FRQ · 73d6d47bc6ed

I scored my saved response at 14/14 under the guidelines. Each subpart is a separate point. Totals below group those same points.

| Part | Before | After | Response or basis |
|---|---|---|---|
| **A** | **4/4** | **4/4** | Total |
| A(i) | 1/1 | 1/1 | Attempted SQL injection against the stock lookup. |
| A(ii) | 1/1 | 1/1 | S1.2 ends the number at TF-20418 after five digits. S2.3 adds a single quote and S2.6 adds WHERE beyond it. |
| A(iii) | 1/1 | 1/1 | Trigger a live warning on two format rejects for the same user in two minutes. S2.3–4 satisfy this at 10:42:31 after 10:41:07, before 10:45:54. |
| A(iv) | 1/1 | 1/1 | S2.3 fails the format check so its extra quote cannot reach the query. If validation fails the login still cannot access supplier records under S1.3. |
| **B** | **3/3** | **3/3** | Total |
| B(i) | 1/1 | 1/1 | Precomputed password hash lookup. The five copied digests matched the already completed Nov 21 table, which predates the Nov 30 theft (S3.1,4,5). |
| B(ii) | 1/1 | 1/1 | Reset all eight exposed passwords before restoring access. Five recovered and three still exposed, no later accounts affected (S3.1–2,5–6). Nov 15 to Dec 9 is only 24 days, so 90-day expiry is too late. |
| B(iii) | 1/1 | 1/1 | Expect different digests. S3 rows 7–8 show equal old results but the two distinct salts change the inputs even for equal passwords. |
| **C** | **2/2** | **2/2** | Total |
| C(i) | 1/1 | 1/1 | Rule 5 denies. In S6.1,2,4, .4.21 is outside the .13 subnet in rule 1, not management .1.5 or reporting .2.20 in 2 or 4 and TCP 8443 differs from ICMP in 3. |
| C(ii) | 1/1 | 1/1 | Immediately before 5 allow inbound TCP from 10.55.4.21 to 10.55.2.10 destination 8443 only. |
| **D** | **3/3** | **3/3** | Total |
| D(i) | 1/1 | 1/1 | No. S4.1 shows stock has read only, missing write under S1.7. |
| D(ii) | 1/1 | 1/1 | `chmod 660 orders.csv` |
| D(iii) | 1/1 | 1/1 | stockclerk is outside the owner and member list of floorlead, bayops and reames. Others have zero permissions as S1.7 requires. |
| **E** | **2/2** | **2/2** | Total |
| E(i) | 1/1 | 1/1 | Role-based access control. S1 rows 4–5 assign operation bundles by job profile. |
| E(ii) | 1/1 | 1/1 | Auditor bayops lacks quantity correction and gains that operation as a lead. S4.1 still places bayops in stock with read only on the current worksheet. The profile change gives no direct file editing. |

B(ii) uses the notice date for the 24-day age comparison. Reopening the following morning adds one day. Both are well below 90, and the response explicitly requires the reset before restored access. The notes allow a comparison without an exact reopening count.

## Scores

| Criterion | Score | Findings |
|---|---:|---|
| 1 · Item correctness | 100 | - |
| 2 · Framework alignment and calibration | 100 | - |
| 3 · Distractors and answer spotting | 100 | - |
| 4 · Novelty and leakage | 90 | astra-r4-01 |
| 5 · Whole-exam construction | 100 | - |
| 6 · FRQ and scoring guidelines | 100 | - |
| 7 · Diversity inside the exam | 100 | - |
| 8 · Presentation | 100 | - |
| 9 · Other findings | 100 | - |
| Overall | 90 | Minimum of C1–C9 |

## Findings

No prior Astra finding was open or disputed. Findings astra-r1-01 through astra-r1-11 and astra-r2-01 remain fixed. Prompts and choices average 73.28 words per question, within the reading target.

### astra-r4-01 · C4 · Critical · −10 · open

**Rule 1.7.** Section II supplies a labeled decoding of the exact permission string tested in Q45. I compared Section I p. 16 and Section II p. 4 at 150 dpi, then confirmed the source in `exams/exam-5/stimuli/exam-5-s04.yaml:29`, `items/q45.yaml:17–41` and `frq.yaml:162–170` under the same exam directory.

Q45 asks which classes can write given `-rw-r-----` on counts.csv. S4 prints the identical mode for orders.csv directly below a table that splits it into **Owner** `rw-`, **Group** `r--` and **Others** `---`. Matching the printed strings puts the only `w` under Owner and selects B without knowing the triplet order tested by 5.2.D.3. The filenames and accounts have no bearing on this class-only question.

The timed directions prevent a return to Section I. That limits the exposure during a correctly sequenced sitting. Rule 1.7 covers the entire exam, and the print bundle contains both sources. I deducted 10 points, the minimum critical deduction for an answer supplied elsewhere in the form. The two tasks make different decisions, so there is no second deduction under C7.

**Candidate fix.** Give counts.csv a permission pattern and set of writing classes absent from S4, keeping the correct choice at B. Check the writer-class hook and all three shared items again after changing the stimulus.

## Coverage

### C1–C3

The clean index, calibration profile, boundaries and format match the certification at `13f1685`. I checked each scoped choice, its evidence, misconception, explanation and planned position against the booklet. Four changed items ask for the best answer. Q13 C treats a missing service as an exposure. Q14 B sacrifices coverage at the office, whose 45 false alerts are a fraction of the hub's 310. Q17 C introduces an excluded delivery outage. Q18 D recognizes the output defect but lacks programming expertise. Q20 A tests only one view and Q44 D measures from the edit. No tie survived.

| Q | EK and skill | What the evidence tests |
|---|---|---|
| 13 | 4.3.C.1 · 2.C | Distinguish a distributed fix from installed coverage. The failed installation leaves the kiosk presumptively exposed. |
| 14 | 3.5.D.1, .3 · 3.C | Weigh delay and investigation workload against coverage. The other segments total 108 false alerts per day. |
| 17 | 4.1.D.2, .3 · 1.D | Rate exposure and harm after disconnection using supervision, retained data and operational limits. |
| 18 | 1.5.A.2 · 2.C | Evaluate the AI proposal against the privacy requirement and the programmer's review duty. |
| 19–20 | 5.1.B.1, .2 · 1.B and 5.5.A.1 · 2.B | Trace missing validation and select protections across the development process. |
| 30 | 3.4.B.1, .2 · 2.C | Distinguish full coverage of a later rule from partial overlap, with range endpoints supplied. |
| 31 | 4.2.A.2, .3 · 1.A | Recognize the condition for unavoidable duplicate outputs among different records. |
| 43–44 | 5.6.D.1, .3 · 3.D and 5.6.C.2 · 3.C | Contrast the first unapproved mismatch with the delay of a scheduled check on a separate file. |
| 45 | 5.2.D.1, .3 · 2.C | Read the authorization implied by the three permission classes. |
| 46 | 3.5.A.2, .3 · 3.A | Combine the event time and source with the prevention system's ability to act on its own alert. |
| 58 | 3.5.B.3 · 3.A | Interpret a model probability. The printed threshold alone cannot establish what the score means. |

Q30, Q45 and Q46 are the changed computed items. I independently checked their outcomes above and checked the two unchanged digest calculations. I checked the branch for “its own alert” in `tools/apcy/verify/hooks/network.py:238–283`. It requires the prevention system even when a detection alert has the same source and time. The other changed keys require judgments about coverage, risk, review responsibility or meaning beyond a count or comparison. The hard items require several constraints, while Q58 supplies its complete cutoff rule. The log, network rule and permission fields match the applicable exhibit formats. No outside technique or unprovided subnet calculation is required.

The keys at Q26, Q31 and Q49 are uniquely longest by visible characters, 3/60. Including ties gives 13/60. The six fixed orders at Q2, Q5, Q28, Q43, Q44 and Q55 are natural. Q46's choices follow row order. I found no grammatical cue or implausible alternative among the revised items.

### C4 and C7

I compared all 60 decisions grouped by LO, task shape, evidence, direction, scenario and misconception. Each Section I LO occurs once. The 12 comparison items use all four letters. The eight evaluation items use A, C and D. Even the adjacent Q45–47 comparisons move from permission bits to event attribution to indirect harm. Q17 and Q47 both use D, but the first turns on retained records and supervision while the second fixes direct harm and varies downstream access. I found no recurring content-to-letter rule.

I checked each set independently and then with its neighbors visible. Q18–20 use separate receipt, booking and release constraints. Q26–28 use join history, traffic spread and clean samples. Q35–38 separate submitted credentials, enrollment, a different account's authority and a deadline. Q43–45 use digest history, a separate schedule and a staff file. Q49–51 distinguish device exposure, service limits and available resources. No neighboring option supplies another set answer. The four figures and their alternative text also leave the revised decisions open.

Q30 requires proving a rule unreachable over its entire domain. In C(i) the student traces three actual packets against host rules and in C(ii) places one missing exception. Q50 narrows existing service permissions. None identifies Q30's unreachable rule. Q45 identifies current writer classes, while D(i) compares a group with policy, D(ii) changes the file and D(iii) classifies an outsider after repair. The S4 labels produce the separate leakage finding above. S1 explicitly retires the server configuration used in Q11. Q32's limits on login evidence leave B's specific recovery method open.

I compared the nine affected LO rows across forms, including the other 31 MCQs and relevant written parts. The closest comparisons follow. Every same-LO MCQ pair in these rows differs on at least two of shape, evidence and direction.

| Exam 5 | Other MCQs by exam and question | Distinction |
|---|---|---|
| 13 | 2 Q41, 4 Q40 | Observed patch coverage versus planning the next update. |
| 14 | 1 Q2, 2 Q36, 3 Q56, 4 Q6 | Prioritize a change across segments versus fatigue consequences, service loss, cost or delay diagnosis. |
| 17 | 1 Q21, 2 Q40, 3 Q3, 4 Q9 | Compare residual local risks after disconnection versus correcting a register, assessing outages or justifying a low impact. |
| 18 | 1 Q39, 2 Q31 | Qualified code review versus an access plan or a detection rule. |
| 30 | 1 Q33, 2 Q54, 3 Q15 | Prove complete shadowing versus selecting or reconstructing a packet. |
| 31 | 1 Q10, 2 Q21, 3 Q54, 4 Q54 | Count distinct records versus verification, replacement, repeatability or retirement. |
| 45 | 1 Q7, 2 Q59, 3 Q19, 4 Q2 | Read all writer classes versus an account's access, execution change, transition or ACL indicator. |
| 46 | 1 Q11, 2 Q11, 3 Q40, 4 Q15 | Attribute a timed block versus correlation, equipment selection, passive reporting or data origin. |
| 58 | 1 Q26, 2 Q56, 3 Q23, 4 Q52 | Interpret one alert versus missed attacks, volume, finding a row or setting a threshold. |

The nearest entries on the calibration avoid list ask for an access-restoring swap, an octal command, inference from digest groups, a missed-alert tradeoff or identification of a sensor from capabilities. The revised items make different decisions. All 60 items carry original labels and their fingerprints describe the decisions. The stockroom host and incident differ from the excluded FRQ combination.

I read both generated reports, including the waiver section. The duplicate scan covers 385 items including 85 drills and 70 additional FRQ parts. It found zero failing, waived or reported pairs. The leakage scan found zero candidates. The Q45 cue depends on a column alignment and a matching mode string. It does not require a repeated phrase from the key or explanation.

### C5 and C6

I reconciled the manifest, blueprint, printed directions, 60 answer rows, key, alignment, FRQ matrix and score worksheet. The plan allows 80 minutes for 60 four-choice items, ten minutes for the break and 50 minutes for the one written question. The two sections contribute 70% and 30%. The worksheet's 37/60 and 9/14 give 62.45% after rounding, and its endpoints are 0% and 100%. The booklets supply no calculator or reference sheet.

The R6 mix and pacing and the R3 written point distribution are practice assumptions.

| Check | Recount |
|---|---|
| Breadth | Units 6/10/14/14/16. All 24 topics occur one to five times. Skills 20/22/18, with A–D counts 7/5/4/4, 6/4/7/5 and 6/4/3/5. AI output at Q18, 27, 32 and 58. |
| Stimuli | Five sets totaling 16 questions. The 40 exhibit questions comprise 14 logs, nine configuration or table items, eight messages or documents, five terminal outputs and four figures. Twenty use stems alone. The two shared prose exhibits have 103 and 125 words. |
| Pacing | 4,397 stem and option words plus 1,841 exhibit words counting each shared source once. The 6,238 total is 0.84% above the five-form mean of 6,186.2. The quarter estimates are 1,034/1,037/921/1,073 seconds. Their total of 4,065 leaves 735 seconds for checks and slower reading. |
| Demand | Planned recognition/application/judgment counts 20/20/20. Difficulty 15 easy, 29 medium and 16 hard. The first eight avoid hard items. Hard counts by quarter are 4/4/3/5. Mean difficulty 2.017 against batch mean 2.000. |
| Keys | 15 per letter. One triple, Q29–31, spanning a request-size decision, a rule comparison and an abstract condition. Distances to forms 1–4 are 46/46/45/51. |

The current FRQ matches the matrix on device, six sources in order, every verb, skill, LO and source mapping, and the 4/3/2/3/2 split. The five source pages precede fourteen individually labeled response pages. The 8/35/7 minute planning split appears workable with short answers, numbered rows and grouped comparisons. I did not measure student timing.

I checked all 14 model answers, earn and no-earn examples, notes and citations. The model earns 14/14. For example, A(ii) distinguishes suffixes from a valid hyphen or prefix, and the two events in A(iii) are 84 seconds apart. A(iv) needs an actual rejection and a remaining database restriction. The November 21 index predates the November 30 theft. December 11 accounts are outside the copy. The test accounts in B(iii) use distinct salt inputs. C(i) has four explicit mismatches, and the permit in C(ii) leaves the printers and UDP outside it. Across S6 the only allows are rows 6, 9 and 10. The new permission would admit rows 1, 2 and 4. D(ii) changes 640 to 660. A symbolic group-write grant also works from the supplied state. Mode 620 would lose group read, and 664 would grant others read. E(ii) needs both the profile and host roster. A mistaken earlier classification, trace or command does not preclude later credit.

### C8

I read the full text of all seven documents and checked the changed pages visually using Poppler PNGs at 150 dpi. The remaining pages have identical Astra round 3 inventory hashes and carry under P33–34. I also inspected the unchanged S4 page to check the Q45 cue. The render report has 42 checks and zero failures.

| Document | Read | Visual inspection this round | Earlier visual coverage retained |
|---|---|---|---|
| section-i.pdf | 1–21 | 6, 11, 16–17 | 1–5, 7–10, 12–15, 18–21 |
| section-ii.pdf | 1–19 | 4 | 1–3, 5–19 |
| answer-sheet.pdf | 1 | — | 1 |
| answer-key.pdf | 1–2 | — | 1–2 |
| explanations.pdf | 1–16 | 4–6, 9, 12–13, 16 | 1–3, 7–8, 10–11, 14–15 |
| scoring-guidelines.pdf | 1–8 | — | 1–8 |
| score-worksheet.pdf | 1 | — | 1 |

The long service name and continuation arrows on p. 6 keep the numbered rows clear. The p. 11 range endpoints, p. 16 terminal and permission characters, and p. 17 simultaneous alerts remain legible. All changed explanation blocks retain the key, reasoning and four aligned option notes. Even the last Q45 line on explanation p. 12 clears the footer. No changed figure, broken glyph, clipped block, misplaced label or production note appeared. The four unchanged figure descriptions remain consistent with their questions. There are 68 pages, 11 changed and none removed.

### C9 and gates

I recounted five unit guides, 85 topic questions, 24 topic and 100 generated worksheets, 300 exam MCQs, five FRQs, five print manifests and an empty release catalogue. The exam README counts, including every topic and skill cell, and its exam, manifest and FRQ hashes reconcile. The scenario registry has no overlapping Exam 5 identifiers or address ranges with another namespace. The examples remain fictional, introductory and defensive. The three calibration anchors are system-log identifiers and 57 are `none`. I inspected the compiled question trees and the bundle separation. The private answers object stays outside the question sections. No later-stage report or external comparison material was used.

| Command group | Result |
|---|---|
| `make setup && make check` | Passed with Python 3.12.13, Ruff, 4,855 tests passed and 27 skipped. Guard, framework, draft, registry, safety, style, blueprint, FRQ, duplicate and council gates passed. The three length warnings were confined to fx-verify Q2, Q8 and Q9. |
| Exam 5 validation, verification and compilation | Validation, direct verification, compile and compile check passed. Verification listed 22 computed and 38 conceptual. The direct FRQ check and FRQ gate each reported two computed and 12 judgment criteria. |
| Complete blueprint and key checks | Passed for Exam 5 alone and for all five exams together, covering the reading mean and key distances. |
| README checks | The inventory check, Exam 5 statistics, refresh and all seven README tests passed. Refresh left the tracked README unchanged. |
| Exam 5 A4 qualification | Ran `TARGET=exam EXAM=exam-5 bash .github/qualify-pdf.sh` in the offline Debian TeX container with a fresh output mount. All 77 checksums passed. All seven PDFs, the page inventory and all 12 individually inspected raster images matched the independent build byte for byte. |
| Root pilot | The Exam 1 compile and render commands and their respective checks passed in a fresh temporary directory. |
| Fixture rehearsal | Qualified fx-full and study proofs in the offline container. Nine study PDF tests passed. Both release build and release check verified 173 archive members, 172 PDFs, five exam hashes and no desktop files. |

## Ledger entry

The appended Astra entry in `reviews/exam-5/ledger.yaml` records the 13 MCQ solves and the FRQ, one open finding and all 68 page hashes. The complete compiler snapshot is `reviews/exam-5/hashes-astra-r4.json`. Earlier same-stage solves cover the other 47 MCQs. The changed scope is complete. The C4 finding blocks clearance.

```yaml
- stage: astra
  reviewer_model: gpt-6.3-astra
  date: '2026-12-20'
  exam_hash: dfdfb2ab818558dd83b5a9a959ec32e52726fe80022e10618865f91586a67d10
  scores:
    '1': 100
    '2': 100
    '3': 100
    '4': 90
    '5': 100
    '6': 100
    '7': 100
    '8': 100
    '9': 100
    overall: 90
  covered_items:
  - id: exam-5-q13
    hash: 1492cecfe61235b85b7887e40222510fc6844f061c265c62fd1f9335fa549b0d
    full_solve: true
  - id: exam-5-q14
    hash: db4f7caf03198fbea8dbeaf27db02511fb32d41276b77ffec2d0940288071d11
    full_solve: true
  - id: exam-5-q17
    hash: 504186819d74c4b8543220cb14d16c8876114de37c69e35e044b8dd3f927659f
    full_solve: true
  - id: exam-5-q18
    hash: 47c5f597299776006c2fe42514267978b94f6de17c671d35c5ef0af7ada07bfb
    full_solve: true
  - id: exam-5-q19
    hash: 81ce98606364e23e2683c90ed3664adf807882e2f74ee6956b530c073f934552
    full_solve: true
  - id: exam-5-q20
    hash: 3a9aa2d14d68a07055927b3af7250cb13a53005445b6685219c31cefde375d79
    full_solve: true
  - id: exam-5-q30
    hash: c3b41e3715f7f8a0225c3378caac0011e902ffeee8bff572fb27374f97ef485d
    full_solve: true
  - id: exam-5-q31
    hash: a138b54339f89be77fd959b6b1a02c6a067d90b621c6ee467a9d392ff1433ca9
    full_solve: true
  - id: exam-5-q43
    hash: dce4754a47408f863edaf63a05aefe1af72f9ea25c1e48f6e978406f6ec9ea6b
    full_solve: true
  - id: exam-5-q44
    hash: d9a60885702fa5de0624e9ecbbf8a2c2957016f8d807074c211ce87a36bb984d
    full_solve: true
  - id: exam-5-q45
    hash: f45e5e31a000059a29a5e184e074f3f5e10411ca594c6033303377e7b3e7bbc1
    full_solve: true
  - id: exam-5-q46
    hash: c41f258b62373636f065dd6e3e83afefd609128de0e1c147edf26e0bb0c97522
    full_solve: true
  - id: exam-5-q58
    hash: e5725287cf8a2eb8ea3a0201af47fa3bd7eaf8633bb286c4ac35441361ac7366
    full_solve: true
  - id: frq
    hash: 73d6d47bc6edef66d63e0ae2e1e34a5ae034b5f4112a6fe2ace470e7b5bb94a1
    full_solve: true
  findings:
  - id: astra-r4-01
    status: open
    item: exam-5-q45
    criterion: '4'
    summary: S4 row 1 pairs the exact Q45 mode with labeled rights for all three classes, revealing the owner as the sole
      writer.
  report: reviews/exam-5/astra-r4.md
  pages:
  - document: section-i.pdf
    page: 1
    sha256: 7ed1230eb8264a303a3d567de902ba501d3152975198ba84e10c31b0804317be
  - document: section-i.pdf
    page: 2
    sha256: 1df6dcdff52499aced872866ec814699126845c085563bafa91a695011c73664
  - document: section-i.pdf
    page: 3
    sha256: 9f77bc08bad4c71cd242922cb2aff77f036ed50526de1bf0d1ab8f2c46399cb9
  - document: section-i.pdf
    page: 4
    sha256: 9ae2460a3a11c0e3584d59e4056d8c54ae97d2e03b28c2f6c5ad2887dc7acaf3
  - document: section-i.pdf
    page: 5
    sha256: 25f2d1b9899ed8d577e5000368e4fd92a7594cd0d8c02952bba4dd00a118e06f
  - document: section-i.pdf
    page: 6
    sha256: 0a7a2ccf469e93b3c2314b21fb8e2ff41efdfa63b4e8f95e735757215111a097
  - document: section-i.pdf
    page: 7
    sha256: f6e942d57ef5b69882baec68e7cb873cf4ad67c4a58682e4ae13456071fa0837
  - document: section-i.pdf
    page: 8
    sha256: ec0ef6c93eb7181828b6d21864ff3f3e8c4a04a296c0474f8eb1ddcfbc2d6564
  - document: section-i.pdf
    page: 9
    sha256: 49418f99e9d1e97c4efa05ba3deb1271d2679497b5d8eb6d19dedcb09b473d46
  - document: section-i.pdf
    page: 10
    sha256: 04209378fba5da61c2c0e6523a735170036d6895a0cfb596fce710da6e9d2339
  - document: section-i.pdf
    page: 11
    sha256: c576780e17652784934648af5cc47e9a8b560b7002353e1d047fca4fc25b6bf4
  - document: section-i.pdf
    page: 12
    sha256: ae90b25a23e2053eb7f9e71226b6322ec9739d1caafa1a896c647f6c619cc92a
  - document: section-i.pdf
    page: 13
    sha256: d1ca31453b5a9e3705fc96f318419693623f2049f35a9ee578d46361ef380d71
  - document: section-i.pdf
    page: 14
    sha256: 34220b8e1b82a9516d97f7d085f265334de86625e2a6566d5a5a373f8b0eda49
  - document: section-i.pdf
    page: 15
    sha256: f828c68ae79fd4e3dccdcd44b99cc283a52d7d7e958d8de1f39f7a95f03bd1c1
  - document: section-i.pdf
    page: 16
    sha256: ef5c45a0ec3a645c5b21aa4e1ff8ac24151cae277220e3f67f5f26a08fffc9bc
  - document: section-i.pdf
    page: 17
    sha256: 10d3a5447ec6a3e4c384eccf98f02efec94fa38b2ffdb1d1ec4f315ca541da7e
  - document: section-i.pdf
    page: 18
    sha256: ad0cfc764a4fd611e5659837b7fef8ec314a35cf425391f8dcc951ebb9d7550d
  - document: section-i.pdf
    page: 19
    sha256: 0a6a7ffcbb52e8aa22f2b526411892cb489934664fa7d6c72986a8d15950c9dc
  - document: section-i.pdf
    page: 20
    sha256: 0a107e7f8e8602103be4d5f55cbc06163900d110c510e746cb35eff5a257a802
  - document: section-i.pdf
    page: 21
    sha256: f3b390f7d1f212dcecaf14c6f28f40fda8a33feccb99dbff7b7a8fe849154c23
  - document: section-ii.pdf
    page: 1
    sha256: 0b89628abeb34c30a711f8fbafbf3d0b778624cec64d3400a60544b7070ec2a6
  - document: section-ii.pdf
    page: 2
    sha256: 73f3b5847b4fdc6baee4a051c06dab3bc8aaf37ebae3c0906718850ee8ab580e
  - document: section-ii.pdf
    page: 3
    sha256: de1433d6f66a512661015c4a09f6e67d3adc3a5fcb84f66f2c821d1acd438fbd
  - document: section-ii.pdf
    page: 4
    sha256: 778db60197a2499a8219b7e94135735ea754e24d256bbd678c7003758b9aef60
  - document: section-ii.pdf
    page: 5
    sha256: 9abb993b3dacc1aaa43bbec49ef9a9f2959a201d04509a9bbfcd2b09c853bba0
  - document: section-ii.pdf
    page: 6
    sha256: d34f6d95731fa4b2973a544e63222bf0dafaaba8d3ebda6fefb2ef9a200abe50
  - document: section-ii.pdf
    page: 7
    sha256: 78f7d77d1f4a4bce27b49239896c257e134ff3a223b5454d791a9bc148ca5633
  - document: section-ii.pdf
    page: 8
    sha256: 4f43b9af451c914469877b5bc7fba36d7039dfa9506ffc2830052f52a58547e7
  - document: section-ii.pdf
    page: 9
    sha256: fc96a04e17ac4d731d7d8e80c40fe4b65cf8410adb3fe634eaa3fd82c63eec05
  - document: section-ii.pdf
    page: 10
    sha256: 79a8d0d0d4af6a97a47672387a44980b454fdd1f39522cc2cc51d05e467c986c
  - document: section-ii.pdf
    page: 11
    sha256: 53393f98930f27ef9399ec3a613050de1fbc7a5e1aa8d3ede6e3f10f372cdb13
  - document: section-ii.pdf
    page: 12
    sha256: ee7722d30cfa2ce20483a4e2a6bd364c72e31dbef34f9c6eda1e69823f4ab776
  - document: section-ii.pdf
    page: 13
    sha256: 139dd91f85ab7188e9cf5f5232590f4b04286f39d72035f27a1379cfd1c8bd12
  - document: section-ii.pdf
    page: 14
    sha256: dae77c29975ce67334440ef83fcbcfe067979e6eafc5e30d528501db4dd8f5ad
  - document: section-ii.pdf
    page: 15
    sha256: 2f489f8854a1d17b05252fc574de51f5f9a0d1b9c1c9aad844387e08cf7f9af7
  - document: section-ii.pdf
    page: 16
    sha256: 53c7a85e1efbc176deac9739b94320cd46d7fa5e03d9ab535a77ced9c1c99f0c
  - document: section-ii.pdf
    page: 17
    sha256: e5e2294312d16f3abeeba299b47accbbcd19947e5771532563999390317f68b1
  - document: section-ii.pdf
    page: 18
    sha256: bf0f5e33940454cc975beea38a61308d1d2a761c9ccb9c05e74ad897d1bfac06
  - document: section-ii.pdf
    page: 19
    sha256: 0a1c30355fdf4270d8f4bcf9d1635e1c68f511aa876ef7fe450f9d622e9f7ac4
  - document: answer-sheet.pdf
    page: 1
    sha256: 8bc925905be966d20d5039c0fd903eb8a54534a04afc1d16b94e523cdff2721b
  - document: answer-key.pdf
    page: 1
    sha256: 95233182660cd7a82fe81115da18a31192f45ee42c7202ab4fc3fa668c629720
  - document: answer-key.pdf
    page: 2
    sha256: d2a6c957f14ffc277a1373e2e97e284de483cc8b5521f41b69866b278cc2d383
  - document: explanations.pdf
    page: 1
    sha256: 32269775a3e80d7ea37f7b75772f18b52717beb9d6f14ff826046cfcbd00139d
  - document: explanations.pdf
    page: 2
    sha256: 7435cb046dd274f781d5f42acd895ea470cc427d60ed5eb2268b6e2e7ec19b5d
  - document: explanations.pdf
    page: 3
    sha256: f3b0ec4b9ff0a71bb36b585f0eaf0613dfee25c4996abbc25641a198628b34f1
  - document: explanations.pdf
    page: 4
    sha256: 18ba8f9e976b589dc141d01d21524a3be6ff37d4523f279cff1b651fe8664c26
  - document: explanations.pdf
    page: 5
    sha256: b0adad48453fa7f8a99d1f0748c822c0b6ca114d89511feaff76b4e99581d6ae
  - document: explanations.pdf
    page: 6
    sha256: 7f6ebbadab0139e451f5e8f37b065f1bfdc66862e1174f72d5aeef9a5f78b46f
  - document: explanations.pdf
    page: 7
    sha256: 47e97685ecdb85f74dd2b08aaf992b83cff09a177d0b05569f842f41db976486
  - document: explanations.pdf
    page: 8
    sha256: af4d13c2f5297d2b197a51a8096e56897e69dd3c42dfdb98294db15fbcac577a
  - document: explanations.pdf
    page: 9
    sha256: e80bc42de898dda1908f8db821e2a08677e76c0e5e0b31fa4b915c853c0c55c9
  - document: explanations.pdf
    page: 10
    sha256: 05858aca5a3e20939db7093e4ccc3021073c2e4f96696a9e7ad52ebeb3a42a87
  - document: explanations.pdf
    page: 11
    sha256: 4a00673576de0c4bae0e71a7c7de0c3beeca23f2a6e8daa8c364c4c1b7039c1c
  - document: explanations.pdf
    page: 12
    sha256: cfe7bfbed87a62ff6ca45e795e91089758584090c29e8e54e0ad5ebf44190230
  - document: explanations.pdf
    page: 13
    sha256: 6fd2e05c1d0510e06962e543ff56192ff70f2efa4947cb2e28ff6a9463dac6d0
  - document: explanations.pdf
    page: 14
    sha256: 8a31518caed138007b96e8ea7cd3bf0df33fd2c2011e51ad9f59ee7665e4b08c
  - document: explanations.pdf
    page: 15
    sha256: c26034c8ca5500a1c018789070b469b2d59efa13471f1bff87e4e373a7fb95bd
  - document: explanations.pdf
    page: 16
    sha256: 23b1db0d9332c3dd5115f4cf7bdc95cc6c5c7bafc1f61d755141b9c561745a79
  - document: scoring-guidelines.pdf
    page: 1
    sha256: 1fc6a5bc2569b3f7fa910b458572005c0c5254d522713cc7524313dbd62a8dbd
  - document: scoring-guidelines.pdf
    page: 2
    sha256: a03eef047565658e40d6c19abc2bcf213a5e23885ea9bc550f4775d69551e89c
  - document: scoring-guidelines.pdf
    page: 3
    sha256: 230d25e17e49368eacd5030e32fd6245d8a91e284b1a6980dc732d62ba19a8a6
  - document: scoring-guidelines.pdf
    page: 4
    sha256: e533ebe4f28d2d4a2996e289d7daa5d4fd71ff6c9c0815fbbdde09f7d7cc2e9f
  - document: scoring-guidelines.pdf
    page: 5
    sha256: f3a689d5b1790fb236caa75d3839d155873f580478e23f1d8f4326875efdf2c2
  - document: scoring-guidelines.pdf
    page: 6
    sha256: 7c680ed84fe293b0ab17757b5dda88f5cda2c30c5ebcd78612d68ab6263ec13b
  - document: scoring-guidelines.pdf
    page: 7
    sha256: 3669061f9966c315b88d30c94a093c2674160eeb751e2cae002d47ade6e4df21
  - document: scoring-guidelines.pdf
    page: 8
    sha256: 3d2010873f632782baf66b39dcb6b8671f52d79c91df77b774903218a945a72d
  - document: score-worksheet.pdf
    page: 1
    sha256: 0a14ed7ef58cb87efd538b36da4955c63ab0d39c0236bd699cd287da7c162de8
```
