# Practice Exam 2 · Astra round 4

## Header

**Astra approves this revision at 100/100.** All eleven new choices match the key. The written response earned 14/14. No open or disputed finding remains.

| Field | Value |
| --- | --- |
| Exam, stage, round | exam-2 · astra · 4 |
| Reviewer model and date | gpt-6.3-astra · 2026-12-20 (Asia/Seoul) |
| Commit | `4504c4679794dceb442266110b2e9d248a206ad4` |
| exam_hash | `86ad41b0ab1d6c1bf617abc37acbb589aca2328978014392b2496a1638dda71e` |
| Prior Astra exam_hash | `9640ff6f099d208641057a1de7735edebef41177d198074357a65179fe61c8ec` |
| Scope | changed · exam-2-q04, exam-2-q07, exam-2-q22, exam-2-q26, exam-2-q27, exam-2-q29, exam-2-q34, exam-2-q42, exam-2-q53, exam-2-q59, exam-2-q60, frq |
| New visual review | section-i.pdf 2–20, section-ii.pdf 1, explanations.pdf 1–2 and 6–15 · 32 pages |
| Removed | section-i.pdf 21 |
| Whole form | C5, C7 and C9 reassessed in full |

## Solve table

I read the brief first. The verified scope listed no unresolved finding. I checked the blank 61-row public Astra table, copied the 12 in-scope rows into my own table and used the three public booklets, including the plotted coverage on Section I p9. I froze those answers, supporting evidence, the 14 written responses, tentative subpart and part scores, and objections at **2026-12-19T15:28:54Z**. I opened the sealed material, source records, clean index, plans, build results and earlier Astra reports only afterward. I kept the saved answers unchanged. There was no tie or missing fact that prevented a choice.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 4 | exam-2-q04 | 76914663e2e6 | A | A | yes | agree | — |
| 7 | exam-2-q07 | f79a42ae934d | B | B | yes | agree | — |
| 22 | exam-2-q22 | 7155416aae30 | C | C | yes | agree | — |
| 26 | exam-2-q26 | 53abdbd8b470 | B | B | yes | agree | — |
| 27 | exam-2-q27 | a0d0ca637658 | B | B | yes | agree | — |
| 29 | exam-2-q29 | 14ab8ec89c03 | A | A | yes | agree | — |
| 34 | exam-2-q34 | 36ba15d2bc96 | C | C | yes | agree | — |
| 42 | exam-2-q42 | bf96adac74d7 | A | A | yes | agree | — |
| 53 | exam-2-q53 | 64a7d67d99e1 | A | A | yes | agree | — |
| 59 | exam-2-q59 | 04ea17332c98 | B | B | yes | agree | — |
| 60 | exam-2-q60 | 999c02fe2eb2 | D | D | yes | agree | — |
| II | frq | 914727d928bb | A–E below | 14/14 | yes | agree | — |

### Written responses and scoring

Both columns are points earned out of points available. The first records my tentative score before reading the guidelines. The second applies the printed criteria. The five bold rows are subtotals.

| Part | Before | After | Full solve | Verdict | Frozen response |
| --- | --- | --- | --- | --- | --- |
| A(i) | 1/1 | 1/1 | yes | agree | The pattern suggests wireless jamming localized to zone 41. All 14 linked sensors disappear within three seconds (S2 rows 1, 3–6), 0 of 56 rejoin attempts succeed (9) and the other zone stays at 12 of 12 (7, 10). This supports a hypothesis, without proving intent. |
| A(ii) | 1/1 | 1/1 | yes | agree | In the north block (S1 row 1) during the outage, use a spectrum analyzer to measure radio energy on the sensor channel. A sustained high level of interference above the usual noise floor could mask sensor signals and prevent reception. |
| **A** | **2/2** | **2/2** | yes | agree | Part total |
| B(i) | 1/1 | 1/1 | yes | agree | Allow under S3 rule 3. TCP 8443 to 10.52.1.10 skips rows 1–2 and 10.52.60.25 is in 10.52.0.0/16. This violates S1 row 8 because the tablet is outside 10.52.8.0–10.52.8.15. |
| B(ii) | 1/1 | 1/1 | yes | agree | Replace just the source in S3 rule 3 with 10.52.8.0/28. All maintenance addresses still match that allow on console requests. All other console sources miss rules 1–3 and rule 4 denies them. |
| **B** | **2/2** | **2/2** | yes | agree | Part total |
| C(i) | 1/1 | 1/1 | yes | agree | Credential stuffing fits the five names tried from one address in 28 seconds. The accepted koren password in S4 row 9 and the correct icorso password in row 8 match their distinct exposed passwords under S5 rows 2 and 3, even though icorso failed the token check. The wrong password for nleto in S4 row 6 is consistent with S5 row 4, which reports a different password, but the failed attempt cannot identify the submitted value. |
| C(ii) | 1/1 | 1/1 | yes | agree | S4 row 9 accepts koren from 10.52.60.37, an address outside the historical three and the source of the preceding burst across accounts. That opens a session. |
| C(iii) | 1/1 | 1/1 | yes | agree | No. S5 row 3 gives the name and a still-valid password. S4 row 8 also requires a physical token absent from that disclosure. The correct password alone failed. |
| **C** | **3/3** | **3/3** | yes | agree | Part total |
| D(i) | 1/1 | 1/1 | yes | agree | Replace the original WPA in S1 row 10 with WPA3 encryption. Revoke the exposed passphrase, remove the public card and require individual credentials issued only to authorized staff so customers cannot join with a displayed shared secret. |
| D(ii) | 1/1 | 1/1 | yes | agree | S1 rows 1 and 11 imply 25 other sensors before the change, 11 other south and all 14 north on a shared network. After separation only the other 11 south sensors remain reachable from SB-07 because the gateway does not forward between blocks. |
| D(iii) | 1/1 | 1/1 | yes | agree | The ridge pump house uses 10.52.30.0/24 (10.52.30.0 through 10.52.30.255 inclusive). Subnetting divides the internal /16 into separate address ranges for the controls and sensors. |
| **D** | **3/3** | **3/3** | yes | agree | Part total |
| E(i) | 1/1 | 1/1 | yes | agree | S6 rows 3 and 7 put nleto in fieldcal and show group rw-. She can read and write under the group class. Reading is required but writing violates S1 row 13. |
| E(ii) | 1/1 | 1/1 | yes | agree | Least privilege. Grant only view delivery times for the check in S1 row 15. Withhold schedule changes and pump starts since the worker phones the scheduler. |
| E(iii) | 1/1 | 1/1 | yes | agree | `chmod 640 calibration.csv` |
| E(iv) | 1/1 | 1/1 | yes | agree | Owen Tern can read and write under the owner permissions required by S1 row 12. S6 rows 1 and 7 identify him as otern, the file owner, so that class applies even though he is also in fieldcal. |
| **E** | **4/4** | **4/4** | yes | agree | Part total |
| **FRQ** | **14/14** | **14/14** | yes | agree | All 14 criteria |

### Blind multiple-choice evidence

| Q | Evidence and exclusion of alternatives |
| --- | --- |
| 4 | p2. Same AES block size of 128 bits throughout. Under the stated equal conditions the key-length ordering is rainpost 256, repair-tab 192, pedal-04 128. B changes the block size, C equates the shorter keys and D reverses them. |
| 7 | p2. Comparable experience with complex flaws favors the smaller group given one chance each. The takeover restores orders in five minutes. A and D substitute repair duration, C relies on headcount. |
| 22 | p7. Drive removal bypasses the ordinary sign-in barrier for this unencrypted copy. The current offline duplicate remains usable by staff, independent of changes to the stolen disk. A assumes secrecy, B ignores the duplicate, D assumes propagation. |
| 26 | pp8–9. Rows 8, 11 and 13 all point to session 46 (icorso). Session 47 opened later and its public view follows the grant, but its own request failed. Two access rows each preclude choosing by count. |
| 27 | p9. P and Q are both inside the solid eastern footprint. It stays inside the wall. West misses P and Q, and the dashed eastern outline for full power would overshoot the wall needlessly on the second shift. |
| 29 | p10. K3 maps field 2 to part, so WHERE is in the submitted part. K2 submits WHEEL and GREEN. Template words come from a different source. This is an indicator only. |
| 34 | p12. The pennies and public content keep both harms low. Rare escorted visits limit opportunity. A entails daily access alone, B private information, D a large replacement cost. |
| 42 | p15. Additional sign-in barriers reduce the likelihood of entry. The same 40,000 files remain exposed after entry. Low is within tolerance and still carries risk. |
| 53 | p18. Clearing unattended printouts removes that opportunity directly. Mailing accuracy, locking a session and protecting a visible screen require other measures. |
| 59 | p20. Starting with 755, remove execute for group and others only to leave 744. A gives 644, C gives 700 and D gives 754. |
| 60 | p20. The radio and office line are the two independent internet boundaries. The private cable and shed switch are internal. Each other pair leaves one or both external connections uncovered. |

### Objections recorded before comparison
- No tie or missing fact prevents a choice. Verify whether Q26 cues its method in the session directions, whether Q34 supplies enough comparative risk information and how Q53 scopes clean desk versus locking a screen.
- A(i) evidence is compatible with incidental interference. C(i) failed checks alone cannot identify a submitted password. Verify that both prompts and criteria permit appropriately qualified conclusions.
- Check cross-section Q22 and S1 device reuse, Q42 and Q34 risk tasks, Q59 and E(iii) permissions for leakage.

The following SHA-256 digests identify the frozen evidence. The local clock crossed midnight in Seoul before the freeze. The UTC timestamp and the review date refer to the same sitting.

| Artifact | SHA-256 |
| --- | --- |
| `../verified-scope.json` | `295a03c65abbf6d29d1f5e69d3406b3e1dd83a3c2a6e1675131b7b9bfc12a16d` |
| `docs/drafting/review-brief.md` | `ddc09a4708754c76dd16d561d0c0ddb4e84121534f96fc376837e4b983eddd27` |
| `build/review-bundle/exam-2/astra/section-i.pdf` | `f2d1e470daf6be258b09bc5918614b615932e08f10a7e9453f875b84262b70a9` |
| `build/review-bundle/exam-2/astra/section-ii.pdf` | `03baa6b3bda3cfe3d3fbb87a41483643d6539cac32dfe0bba557540c1e2dd9c6` |
| `build/review-bundle/exam-2/astra/answer-sheet.pdf` | `f4084e185c94fb9424d562b3ab1b998bf53dd6ac8e77f79e810730fa8d8d573e` |
| `build/review-bundle/exam-2/astra/solve-table.yaml` | `2a218b5ab18e4ee01fe77f45bee7dd7f12672fd83caf34d1609f179507f0b1ff` |
| `build/astra-r4/solve-table.yaml` | `df9782190e1f4cbb852e065045c28a81f19fd32facf143386627517c7f25a68d` |
| `build/astra-r4/freeze.txt` | `548df5d3e9def00fb1aaa28dadad1595069861a6acdc1ccd52654b9ee7f16965` |

## Scores

| Criterion | Score / 100 | Findings lowering it |
| --- | ---: | --- |
| C1 · Item correctness | 100 | — |
| C2 · Framework alignment and calibration | 100 | — |
| C3 · Distractors and answer spotting | 100 | — |
| C4 · Novelty and leakage | 100 | — |
| C5 · Whole-exam construction | 100 | — |
| C6 · FRQ and scoring guidelines | 100 | — |
| C7 · Diversity inside the exam | 100 | — |
| C8 · Presentation | 100 | — |
| C9 · Other findings | 100 | — |
| **Overall** · minimum | **100** | — |

## Findings

**P30.** There were no open or disputed Astra findings entering round 4. The 15 first-round entries were closed in round 2. The two later Q31 entries, astra-r2-01 and astra-r2-02, were closed in round 3. Q31 retains that hash and its explanation still distinguishes missing reviewer qualifications from testing an alert that already fires. No deduction carries. I verified no new defect under P14–P18.

### Disposition of objections

- **Q26.** The last sentence above the log defines a session number. Both B and D use session information. The definition alone establishes neither what action used a grant nor whether the newest login performed it. Rows 8–13 distinguish the interleaved users and establish the restricted change. The public operation immediately after the grant is a useful counterexample. The legend permits the join without giving its result.
- **Q34 and Q53.** The low physical risk classification in 2.2.C.4 requires low value and unlikely exploitation. The facts give frequency, supervision, cost and sensitivity. Only the price cards meet both conditions. In 2.3.A.2 clearing papers, locking a device and shielding a screen are separate safeguards. A policy could include all three, but the question asks for the direct effect of the desk rule.
- **A(i) and C(i).** The guidelines allow a qualified diagnosis. Complete localized loss supports suspicion of jamming without proving intent. Two successful password checks correspond to different exposed passwords. A failed check on a changed account cannot establish the submitted value. The notes preserve both limits.
- **Reuse and leakage.** The orchard inventory supplies no answer about media theft, the two risk records depend on different inputs, and the symbolic command supplies no numeric permission policy. The comparison below details the remaining tests.

## Coverage

### Independence, scope and hash checks

ROOM-CLEAN. I worked within the assigned snapshot and the specifically supplied scope, evidence and run logs. All new files and temporary work stayed under `build/astra-r4/`. I used no external sources, source locators, reference materials, comparison audits, live checkout, remote or delegates. Under reviews I used only the three earlier Exam 2 Astra reports for P30 and P34. I read no repository ledger or other stage material. I did not run council status or next.

I checked the certification wall before using the clean framework and skills, boundaries, format and calibration. The wall records certification at `13f168582f370567c35e911fc40006091c6ee1d0` and no reopening. The supplied snapshot has no Git history for an independent diff to that revision. The calibration figures are estimates. I checked the drafting rules, blueprint limits, verification recipes and record contracts separately from alignment.

I recomputed every resolved item digest, the FRQ and manifest digests, and their ordered exam digest. The fresh package, alignment, keys and hashes matched the supplied compilation byte for byte. The 61 public rows agree. Of 49 unchanged MCQs, 34 last received full solves in R1, 14 in R2 and Q31 in R3.

| P34 source | Unchanged question numbers |
| --- | --- |
| Astra R1 | 05, 06, 08, 09, 10, 11, 13, 14, 15, 17, 18, 20, 21, 23, 24, 25, 28, 30, 35, 36, 37, 38, 39, 40, 41, 43, 44, 45, 46, 47, 51, 55, 57, 58 |
| Astra R2 | 01, 02, 03, 12, 16, 19, 32, 33, 48, 49, 50, 52, 54, 56 |
| Astra R3 | 31 |

The other eleven MCQ hashes changed from R1. The FRQ hash changed from R2. The shared source for Q23–26 remains covered by matching Q23–25 hashes. Those three questions do not need new solve rows. The 12 full solves here bring cumulative coverage to 61/61. The latest page comparison yields exactly the supplied 32 changed pages and one removal.

| Evidence | SHA-256 |
| --- | --- |
| Compiled hashes.json | `38ac7012091d1fb0551ef7013d9d390584777b7965060dd47ddbe2c62545875b` |
| Ordered MCQ hash list | `4b09c3feee476cfb1e30d7e1973d31349fb830032707cb25ee66d82facb61d5f` |
| FRQ | `914727d928bb467b41002e6b2714d140756df405b2a7772c839f955da147e570` |
| Manifest | `f998a6a08be1bdd947b86ee750ab2017bc3e35afe051744ee3df421f2b58703b` |
| Previous qualification inventory | `d5e292e4e6145947b9635b90fe1c87b8896e5ffdd7f3f074685082f645bcc2b9` |
| Current qualification inventory | `579494903db0f0ffd28f7b76801beb7573da4236e36fec60c13089ca3051a5ab` |
| Current pages.json | `adb6d27d2d4cb643f4264e8eedb86d69149a912d91065333ad99a81bb1979c72` |

### C1–C3 · Keys, alignment and alternatives

I compared the blind table with the rendered key and explanations, authored choices, option evidence and misconception tags. I also matched the full 60-letter grid to the plan, source, alignment, CSV, package and both review PDFs. Each scoped item uses its declared skill, EK set and stimulus. None assigns AI support. I checked the operative knowledge and the closest alternative in each case.

| Q | EK and skill | Decision and option check |
| --- | --- | --- |
| 4 | 5.3.B.2 · 2.A | Relate the protection of one algorithm to its key setting. All three rows use AES. B transfers the factor of two from the keys to the blocks. The two identical closing clauses in A and D leave the direction of comparison decisive. |
| 7 | 2.1.D.4 · 1.C | Judge capability for this specific flaw and the consequence of success. C gets the downtime right. A larger team has no extra attempts or demonstrated experience at this complexity. The skill comparison survives equal motivation. |
| 22 | 5.1.A.1 · 1.C | Predict both likely disclosure and the extent of operational loss. A preserves the office copy but assumes the sign-in password covers detached media. B and D ignore the independence of the usable copy. No backup design is required. |
| 26 | 4.4.A.3, .6 · 3.A | Explain how a monitor reveals elevated use. Session 46 links sign-in, grant and restricted action. Session 47 has the later login and the first operation after the grant, but a denied request and a public view. Equal counts defeat A. |
| 27 | 3.2.B.2 · 2.D | Select and record two radio settings against the measured boundaries. C provides coverage on both shifts and adds avoidable spill. D mistakes P’s position relative to Q for its direction from the access point. |
| 29 | 5.6.E.1 · 3.D | Trace an indicator to the unexpected input using the request ID, service role and reversed field order. A template word alone establishes no input anomaly. A match in both places still appears in the submission. The result calls for review without asserting successful exploitation. |
| 34 | 2.2.C.4 · 1.D | Choose the entry for a specified register tier. Testing only cost admits A, while testing only supervision admits B and D. The register needs both dimensions. |
| 42 | 2.1.E.4, .5 · 2.C | Assess the effect of controls, continuing consequences and tolerance. B correctly identifies acceptance, but access after a successful intrusion still spans every file. C and D confuse mitigation with elimination. Each clause occurs in two options. |
| 53 | 2.3.A.2 · 2.A | Match a policy to the immediate exposure it prevents. Two alternatives involve paper. The envelope fails at delivery, separate from the unattended printout. The screen alternatives distinguish an unlocked session from a nearby observer. |
| 59 | 5.2.D.5, .7 · 2.D | Implement a symbolic permission change. Starting at 755, the A–D results are 644, 744, 700 and 754. Only B preserves owner execute and both read bits while removing both other execute bits. |
| 60 | 3.4.C.3 · 2.B | Choose complementary filters for independent public boundaries. A covers the primary link and misses backup. B has the converse defect. C filters two internal routes. Recognizing the private cable as internal is essential. |

The five judgment items are Q7, 22, 27, 42 and 60. I concur with runners-up C, A, C, B and A respectively. Q34 applies a defined category. Q26 asks for a supported explanation, and Q29 asks for the observed field. Neither asks for comparative preference. The six other items therefore fit their false judgment flags. Q53 keeps the planned fixed alphabetical order after the common subject. Q2 and Q24 also retain their natural orders. I found no grammar, clause frequency, absolute wording or unique stem echo that decides a choice. Q60 D omits the cable repeated elsewhere, but deciding why to exclude it requires the boundary concept. The short options all fit on one line. Q26 B fits on one line while the alternatives wrap. Their lengths are 102, 91, 99 and 111 visible characters, with no special formatting of the key.

Across the form, six keys are uniquely longest (7, 21, 35, 42, 53, 57), nine tie for longest and sixteen are uniquely shortest. Q30–33 form a local run of shortest keys. The nearest length in Q30 differs by a single character, Q31 wraps every option, and Q32–33 change the construction. The next question has a joint longest key. I found no reliable length shortcut.

I checked the verification recipes against the actual inputs. Q26 uses `logs.elevated-session` and Q59 uses `permissions.owner-execute`. I confirmed the joins and mode transitions by hand before comparison and ran the four commands on a disposable 755 file afterward. Among the other nine, keyword location by request and field in Q29 is outside the row-search and request-size recipes. Q27 asks for an antenna schedule, outside the detector and camera geometry recipes. Q60 has no routed failover drawing for the route helper. The remaining six compare a property, forecast harm, apply a qualitative tier or identify control effects. None has a matching arithmetic, valuation or policy recipe. The conceptual declarations are appropriate.

The 15 studio events, six lookup events, 14 sensor records and 13 console entries satisfy the indexed row and process grammar with the row number stored separately. I checked the four permission listings, host rule columns and sequential times. No excluded mechanism, unsupplied address calculation, offensive procedure or unresolved classification is needed. Wireless test selection follows the broad reading of 3.5.E. The exposure is explicitly cross-service, the host table includes a final deny and the device uses original WPA. These facts resolve the relevant open points.

### C4 · Originality, independence and P31 comparisons

I read both duplicate and leak reports in the ordinary and cross-bank runs, including waiver sections. Each covered 385 items and 70 FRQ parts, with zero failing, waived or reportable pairs and zero leak candidates. The cross-bank run included 85 drills and 112 guide questions against 370 exam units. All 60 MCQ records say original and have no anchor. I matched each changed fingerprint to its slot and checked its meaning against the avoid list. The closest entries were the generic login-log choice versus the session trail, tier assignment versus selecting a low-risk asset, article-based identification or impact versus finding a field in a log, and symbolic-to-octal translation versus selective symbolic removal. The gateway and its paired incidents differ from the avoided web-server combination.

I read each set with the other questions covered and then with all choices available. Q17–19 separate the source of insider status, a peripheral rule and exposure by two media. Q23–26 use a rate, a history window, an atypical time and a session trail. Q31–33 concern missed triggers, a replacement port and the claim about the existing jack. Q39–41 use different stations for the route, business impact and readiness. Q48–50 address sensitivity, internal exposure and a data-specific alert. None needs another answer. Public log definitions do not settle which row or condition meets each test.

I also checked both directions across topics and sections. Q4 and Q20 share key length, but Q20 gives neither the block property nor the ordering of the three devices. Q7 and Q36 distinguish duration from cause using independent failover and stream facts. Q13, Q22 and Q46 respectively address custody, readable media and revision integrity. The name harvest-ws in S1 establishes a network role only. Q22 is undated and supplies neither the console rule nor an incident participant. Q27 and Q37 share a studio but require different geometries. The radio plots do not identify the cause of the orchard outage or resolve access policy. Q29 and Q9 distinguish input fields from browser execution. Q19 and Q53 share paper exposure but require separate decisions about recorded content and workstation policy. Q34, Q40, Q42 and Q49 use different evidence for classification, service loss, retained risk and permissions. Q59 never supplies the numeric rights in E(iii). Q60 explicitly uses a second orchard and never supplies the gateway rule. S3 explains first match but cannot determine the packets or rule placement in Q1 and Q54. Q25 uses an after-hours success, C(ii) an unfamiliar source during normal hours. Q30 and Q44 do not identify the exposed password checks, token outcome or accepted session in S4. A(ii) requests a measurement without naming an attack. B(ii) and E(iv) require their own evidence even after earlier errors.

#### Affected LO cells across the five current forms

I compared actual prompts and evidence with names, numbers and option positions set aside. Entries in parentheses denote written subparts. The table covers all 19 affected objectives, including unchanged items in those cells. A dash denotes absence. This is the P31 check for this exam, with no batch score.

| LO | Exam 1 | Exam 2 | Exam 3 | Exam 4 | Exam 5 | Distinguishing work in Exam 2 |
| --- | --- | --- | --- | --- | --- | --- |
| 2.1.D | 57 | 7 | — | 24 | 33 | Forecast capability and interruption from experience and failover. Other forms complete ratings, identify reputation harm or total annual loss. |
| 2.1.E | — | 42 | — | 60 | — | Evaluate retained exposure after controls. Form 4 prices retirement of a feature. |
| 2.2.C | 40 | 34 | 55 | 51 | 47 | Select a low-value, low-opportunity entry. The others rate direct exposure, edits, tampering or onward harm. |
| 2.3.A | — | 53 | 30 | — | — | Match an incident to clearing papers. Form 3 concerns badge training. |
| 3.2.B | 38 | 27, D(i) | 50 | — | — | Apply measured aim and power, then separately link two policy repairs to observed weaknesses. Form 1 selects one encryption setting and Form 3 compares beacon profiles. |
| 3.3.A | 19 | 8, D(iii) | 13 | 4 | 3 | Recognize logical switching and locate an IP range on a map. Other forms use screened zones or spread after compromise. |
| 3.3.B | 47 | D(ii) | 33 | 32 | 21 | Derive the peer population before and after isolation. Form 3 instead tests functions left available with a remote dependency. Other forms select policy or port limits. |
| 3.4.C | — | 60 | 58 | — | 12 | Cover both independent exits. Form 3 assigns filter strictness. Form 5 traces a bypass and chooses a position after a merge. |
| 3.5.E | 24 | 16, A(i–ii) | 51 | 39, A(i–iii) | 27 | Separate unexplained switch sources, infer an attack from simultaneous failure and specify a mapped on-site measurement. Form 1 supplies the suspected cause and asks which of two changing populations fits twice and how conclusive counts are. The rest use names, traffic loss, surveys or scan evidence. |
| 4.2.B | 28 | 44, C(i) | 9, B(i) | 37, B(i) | 37, B(i) | Map cross-service harm and match two password outcomes to an exposure. Other forms use lockout limits, defaults, spraying, offline evidence or account authority. |
| 4.2.C | 37, B(ii) | 30, C(iii) | — | — | 15 | Choose factors and explain why a valid exposed password failed. Other forms design checks or compare location decisions. |
| 4.3.D | 50, D(i–iii) | B(i–ii) | 39, E(i–iv) | E(i–iii) | 50, C(i–ii) | Test and narrow an overbroad source while retaining spares. Other forms resolve order, placement, direction, port or a missing exception. |
| 4.4.A | 3, 48, E(i–ii) | 26 | 32, B(ii), C(i–ii) | 3 | 40 | Join grants to actual use across interleaving. Other records concern a process, prohibited service, damage, digest, alert design, configuration or bid delivery. |
| 4.4.D | 59, A(i–ii) | 25, C(i–ii) | 25, B(i–ii) | 14, 53, B(ii) | 32, B(ii) | Separate unusual time from unusual origin and reused credentials. Other forms use guesses, defaults, alert scope, exposure chronology or offline recovery. |
| 5.1.A | 51 | 22 | 20 | 13 | 6 | Predict disclosure alongside the availability of a separate copy. Other forms concern omissions, edits, administrator reach or the extent of a read. |
| 5.2.C | 29 | E(ii) | 41 | 43, D(ii) | 60, A(iv), E(i–ii) | Infer the principle and minimum panel grant from one duty. Form 1 supplies the principle and allocates a multi-role bundle. Others use clearance, custody, rules or application authority. |
| 5.2.D | 7, C(i–iii) | 59, E(i), E(iii–iv) | 19, D(i–iii) | 2, C(i–ii) | 45, D(i–iii) | Remove execute selectively, diagnose excess group rights, set the required numeric mode and infer retained owner access. Form 5 Q45 supplies the priority rule and asks which of two current writers to approve. Other edits concern outsider write, missing launch, exclusive custody or added write. |
| 5.3.B | 6 | 4 | 59 | 59 | 42 | Compare parameters within AES. Other forms select a flag, explain stored protection, check consistency or find a tool. |
| 5.6.E | 4 | 29 | 17 | 16 | 29, A(i–ii) | Trace a possible indicator through reordered fields and separate it from a template. Form 5 locates the ends of valid part numbers in rejected entries. The other tasks use lengths, paths or browser evidence. |

The closest cross-form overlaps are 3.5.E and 5.2.D. In the former, a correct answer about the reliability of repeated counts still leaves the diagnosis, physical block and proposed observation to specify in Exam 2. In the latter, applying existing bits to two applicants differs from using a target policy to establish the named owner's retained access. These are shared facts with different decisions.

#### P31 written comparison

Source numbers below refer to the ordered kinds in each row. The last column identifies the model command and the access change, which I compared independently of filenames.

| Exam and device | Sources in order | A / B / C / D / E sources | Split | Password and other incident | Firewall fault | Permission task |
| --- | --- | --- | --- | --- | --- | --- |
| 1 · station print server | log, table, table, log, table, log | 12 / 12 / 25 / 234 / 26 | 2/2/3/3/4 | tailored online guesses, ransomware | earlier permit hides denial | remove outsider write, `chmod o-w release.csv` |
| 2 · orchard sensor gateway | mixed, log, table, log, table, table | 12 / 13 / 45 / 1 / 16 | 2/2/3/3/4 | stolen pairs, jamming | source prefix too broad | restrict editors and readers, `chmod 640 calibration.csv` |
| 3 · animation workstation | table, table, log, log, table, log | 13 / 4 / 13 / 12 / 156 | 2/2/3/3/4 | spraying, trojan | wrong direction | restore owner execution, `chmod u+x render.sh` |
| 4 · survey laptop | log, table, table, table, log, table | 12 / 4 / 3 / 3 / 56 | 3/4/2/2/3 | offline dictionary, evil twin | wrong service port | owner-only key, `chmod 600 survey.key` |
| 5 · database host | table, log, table, table, table, log | 12 / 13 / 156 / 14 / 14 | 4/3/2/3/2 | precomputed table, SQL injection | missing allow | add group write, `chmod 660 orders.csv` |

### C5 and C7 · Whole form

I read Section I pp1–20, Section II pp1–19 and the answer sheet, plus the complete answer, explanation, guideline and worksheet text. I rechecked all 60 records as a form. The directions, response labels, 60 sheet rows and 60 four-choice questions agree. The manifest allows 80 minutes, a 10-minute break and 50 minutes for the single device question. Section I ends before Section II starts. The worksheet uses 70 times correct divided by 60 plus 30 times points divided by 14. Zero and full credit give 0 and 100. The example with 37 and 9 gives 62.45238…%, rounded to 62.45%.

| Recount | Result |
| --- | --- |
| Units 1–5 | 6 / 10 / 14 / 14 / 16 |
| Topics in framework order by unit | 1,2,1,1,1 · 4,2,2,2 · 3,2,1,3,5 · 4,4,2,4 · 3,3,2,2,1,5 |
| Skill categories | 20 / 23 / 17, or 33.3%, 38.3%, 28.3%. Letter counts A–D are 7/5/4/4, 6/4/5/8, 4/3/5/5. |
| AI output | Q31 tests a proposed rule, Q33 checks an exposure claim and Q56 interprets labels and cases. Q5 concerns AI use without displaying output. |
| Stimuli | 14 log, 8 configuration/table, 10 message/document, 4 command, 4 figure, 20 stem-only |
| Sets | 17–19 DDA, 23–26 BBCB, 31–33 CAD, 39–41 DCD, 48–50 ADD. Five sets, 16 members. |
| Difficulty | 14 easy, 32 medium, 14 hard. First hard at 9. Hard counts by quarter 3/3/4/4. |
| Demand | Plan comments divide recognition, application and judgment 20/20/20. Twenty items have the judgment flag. The evaluations of consequences in Q7, Q22 and Q42 differ from property recognition in Q4 and Q53 and application in Q26, Q29 and Q59. |
| Keys | 15 each. The only triples start at 49 (D) and 57 (B). Complete checks found no prohibited periodic stretch. Distances to forms 1, 3, 4 and 5 are 46, 44, 44 and 46. |

The full grid is `ACAACCBCDADABACBDDADCCBBCBBAADCADCBCABDCDABDBBDADDDCACCABBBD`. I grouped records by 60 different LOs, 60 concepts, 12 task shapes, 12 evidence kinds, four directions, 49 scenarios and 177 different misconception tags. Forward, consequence, remedy and inverse counts are 30/16/11/3. Only sets reuse a scenario ID. I compared the work behind the tags as well. Q36–38 move from cause and elapsed interruption to detector geometry to disclosure responsibility. Q42–44 ask what changed after controls, how to replace exposed material and what reused access puts at risk. Q49–51 share D but move from a risk scale through a transfer clause to a tunnel endpoint. Q57–59 share B but move from a memory observation through a notice deadline to symbolic permissions. Seven of 16 set keys are D, yet the four-item access set uses only B and C and no set is uniform. Neither the AI keys C/D/A nor the distribution by topic, shape and exhibit gives a dependable content rule.

R6 allocations, mix, difficulty, reading and pacing are design assumptions. The 4,476 words of stems and choices average 74.6, near the upper end of the 45–75 target. Q7 reaches 141 words, above the small calibration sample's 135 maximum. Its one-attempt constraint and fixed recovery time make 80 seconds credible. Shared blocks run 77, 177, 117, 140 and 138 words. The 177-word block includes 15 structured events. The prose exhibits stay within 150. There are 6,179 total words counted once per shared source, 0.39% below the five-form mean of 6,203.2 from 5,956 / 6,179 / 6,123 / 6,467 / 6,291. Difficulty averages 2.00 both here and across forms. The 3,976 seconds estimated leave 824 seconds of the section and 424 under the design ceiling. At 150 words per minute a single read takes about 41 minutes, leaving about 39 for decisions and review. Section II has about 1,372 source words and 451 prompt words. A 13-minute first pass would leave about 2.6 minutes per response including lookbacks. This is a pacing judgment without a student timing trial.

### C6 · Written scoring checks

I compared the full record and printed guidelines pp1–8 with the printed prompts and sources. All 14 part identifiers, verbs, skills, objectives, source sets and fingerprints match the plan. The ten LO and six skill unions agree. The six sources, one device and A–E split of 2/2/3/3/4 follow R3, a practice assumption. Each earn rule is worth one point. I tested all 14 model responses, 32 earn examples and 31 no-credit examples. The model earns 14. Every example falls on its stated side of the boundary.

| Part | LO and skill | Evidence, alternatives and independence |
| --- | --- | --- |
| A(i) | 3.5.E · 3.D | S2 1–10. Losses at 09:02:11–14 total 1+1+12. All 14 offline suffice without a tool or location. One loss fails. Row 12 gives recovery at 09:18:45, consistent with 13. |
| A(ii) | 3.5.E · 3.B | S1 1 maps zone 41 in S2 3–6 and 9 to north. A comparative scan there and in south works. A power check, a name scan or a shed-only test misses the requested conditions. Score even after wrong A(i). |
| B(i) | 4.3.D · 2.C | S1 2–4, 8, 16 and S3 1–4. The port rules out the first two. Rule 3 admits the tablet outside maintenance. Name the rule and compare with policy. No inferred default is needed. |
| B(ii) | 4.3.D · 2.D | S1 3, 8, 16 and S3 1–4. Both a complete interval and the printed /28 work. The three active laptops alone lose spare addresses. An edit alone omits both effects. Grade against the original table. |
| C(i) | 4.4.D, 4.2.B · 3.D | S4 5–9 and S5 1–5. From 09:11:02 to 09:11:30 the matching pair of password successes and the different stolen passwords distinguish reuse from one common guess. A group comparison works. A missing account supplies no password result. |
| C(ii) | 4.4.D · 3.D | S4 1–13 and baseline. Row 9 alone opens a session from the unusual source. Row 8 does not. The ordinary retry in 11–12 uses an established address. Credit an unambiguous contrast without demanding attribution. |
| C(iii) | 4.2.C · 2.A | S4 3, 8, 13 and S5 3. The physical factor is absent from the exposure. General statements about stronger authentication omit the missing object. |
| D(i) | 3.2.B · 2.B | S1 10. Replacing weak encryption and changing admission are separate. A new private staff secret, individual accounts or approved devices can address admission. Reposting a new secret fails. |
| D(ii) | 3.3.B · 2.C | S1 1, 11 and map. 14+12−1 becomes 12−1. Block names and the forwarding reason suffice. Avoid assuming indirect effects or immunity within the south. |
| D(iii) | 3.3.A · 2.A | S1 map, 1, 5, 6 and parent range in 16. Row 5 sends the reader to the map. Either the displayed prefix or equivalent endpoints work with the IP division. A larger allocation alone, the public subnet, a cable or a switch alone fails. No endpoint calculation is required. |
| E(i) | 5.2.D · 2.C | S6 3, 7 and S1 13. Current group write exceeds the duty. Applying the future read-only group prematurely loses this point alone. |
| E(ii) | 5.2.C · 2.A | S1 15. Accept a description of minimum necessary access with the view alone. Merely listing the view omits the requested principle. |
| E(iii) | 5.2.D · 2.D | S1 12–14 and S6 1–4, 7. Owner 4+2, group 4, others 0. I ran the model command on a disposable 664 file. It became 640 while the neighboring files stayed 640 and 600. An equivalent path and leading zero work. Symbolic mode misses the explicit numeric requirement. |
| E(iv) | 5.2.D · 2.C | S1 12–13 and S6 1, 7. Grade owner read and edit from the required state even after a bad command. The job title alone does not establish the controlling class. |

The supplier event predates the shift. The later private checks refer to that morning. The broad source rule allows the anomalous console source throughout the shift, including during the radio outage on a different network. The 10:00 file snapshot follows recovery. The two computed hooks cover the original verdict and command effect. I checked the remaining judgments, evidence citations and policy consequences separately. No later point requires an earlier answer to have earned credit.

### C8 · Page review

I opened each of the following 32 original 150 dpi page images under `build/exam-2/pdf/images` at 1241 × 1754 pixels. I checked continuity at the changed boundaries, numbering, label alignment, legibility, margins, line breaks, choice grouping, diagrams against their descriptions and explanatory text against the records.

| Document | Visually inspected this round | What I checked | P33 carry |
| --- | --- | --- | --- |
| section-i.pdf | 2–20 (19) | p2 parameter columns and Q7 ending, pp3–5 wrapped log, message, fence routes and switch counts, pp6–7 bulletin and terminal, pp8–9 all 15 rows and two-way continuation cue, both radio outlines and P/Q, pp10–13 lookup fields, reviewer choices, report alignment and detector shading, pp14–17 version and digest columns, permission and monitoring evidence, pp18–20 tunnel endpoint, ranges, terminal hyphens, complete Q60 and footer | 1 |
| section-ii.pdf | 1 (1) | Map borders, sensor zones, pump prefix, table headings, all six inventory rows and the transition to row 7 remain legible. | 2–19 |
| explanations.pdf | 1–2, 6–15 (12) | Q1–8 and Q21–60. Four complete entries per inspected page, including the grant references on p7, indicator on p8, risk entries on pp9 and 11, separate counter incidents on p14 and symbolic selectors and final mode on p15. Letters, prose and evidence agree. | 3–5 |
| answer-sheet.pdf | — | Single sheet still has rows 1–60. | 1 |
| answer-key.pdf | — | All 60 keys and alignments checked in text. | 1–2 |
| scoring-guidelines.pdf | — | Full text compared with all 14 criteria. | 1–8 |
| score-worksheet.pdf | — | Weights and examples recomputed. | 1 |

Section I p21 disappeared. Q58–60 now finish on p20. All response pages remain assigned individually on Section II pp6–19. I saw no clipping, broken character, incorrect visual reference, leaked answer or production note. I checked all four SVG descriptions against the figures. The 34 unchanged pages retain same-stage visual coverage. I did not claim a fresh visual inspection of them. The seven PDFs match the bundle byte for byte, and I reproduced all 66 layout-text hashes separately from the image checks.

### C9 · Build, separation and limitations

I used the supplied clean-run logs for commands that require a clean source tree, write to the checkout or rely on the qualified print environment. I matched the commit, exam, brief, hashes and inventory bindings in the two supplied evidence files and verified the three log digests in the build evidence. I reconstructed the qualification inventory from the seven PDFs, 66 PNGs and two JSON files. All 75 entries give the expected digest. The separate local run used the snapshot's locked environment with outputs under the review directory.

| Run | Evidence and result |
| --- | --- |
| Setup and gates | guard.log and make.log record locked sync, guard, setup and check. Ruff passed. 4,820 tests passed and 27 skipped. Framework, blueprint, draft, FRQ, registry, safety, style, duplicates, study and fixture checks passed. The existing council check passed before this proposed entry. The option length warnings concern fixtures. |
| Exam README | exam.log covers validate, verify, complete blueprint and keys, compile and compile check, README generation and refresh, seven README tests and a clean post-run tree. Counts and hashes above agree with the Exam 2 README. |
| Print qualification | offline.log and the render report cover A4 production and recheck. All 42 checks passed, including student leak tests, key, sheet, worksheet and page inventory. |
| Root README | pilot.log covers pilot compilation, recheck, rendering and recheck with no render failures. fixture.log covers 12 release tests and fixture release build and check, including 173 archive members, 172 PDFs, 35 exam PDFs, 136 study PDFs and one combined key. |
| Local replay | I ran exam verification (14 script-verified, 46 conceptual), FRQ check (2 script-verified, 12 judgment-only), complete five-form conformity and key checks, ordinary and cross-bank duplicate scans, the root count check and isolated compilation. All passed. |

The root count check confirms five unit guides, 85 drill items, 124 worksheets (24 topic and 100 generated), 300 MCQs, five FRQs, five print manifests and zero released forms. I checked the six fictional organizations and associated identifiers against the exam namespace, including the private 10.52 allocation, documentation addresses and reserved .test domain. No other form supplies an identifier or answer needed here. The task presents inert observations, risk assessment and protective settings. The non-answer sections contain only the expected public fields. The separate answers object holds keys, explanations, alignment and scoring. I compared public and sealed outputs separately.

This is an Astra review of one exam at the given hash. It does not certify external resemblance, student timing, the release process or another stage. P36 integration and checks against the actual repository ledger remain outside this isolated review.

## Ledger entry

This is the bare P36 round proposed for the named report path. I validated the round and its cumulative Astra coverage in isolation using the prior reports and this staged file. The final path is reserved for integration. No live ledger was read or changed.

```yaml
stage: astra
reviewer_model: gpt-6.3-astra
date: '2026-12-20'
exam_hash: 86ad41b0ab1d6c1bf617abc37acbb589aca2328978014392b2496a1638dda71e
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
- id: exam-2-q04
  hash: 76914663e2e6dbe357559a75c0fae8d1e11defa1858777f3450b61aad9d7d5ff
  full_solve: true
- id: exam-2-q07
  hash: f79a42ae934d098c92fd2fbc98b71740272e6a5ef06f5c6b29a1c80ac75c19a4
  full_solve: true
- id: exam-2-q22
  hash: 7155416aae3046d3cd8b5156decfd6455012c2ce88e6ae581735567f22f4c042
  full_solve: true
- id: exam-2-q26
  hash: 53abdbd8b4702c02988a4aaa9a624ea66b3b5b5f1a85b0a1d7bf4ed4d18bb98a
  full_solve: true
- id: exam-2-q27
  hash: a0d0ca63765842667a277ffbb4ceeb176272745723914c75f4d65f79daf46909
  full_solve: true
- id: exam-2-q29
  hash: 14ab8ec89c039828c6cdd4625c53659e7baec6befe86179c60fb3c147fb84d6b
  full_solve: true
- id: exam-2-q34
  hash: 36ba15d2bc96e8df5e79327273986a4cde651097eb1963b08ccf1c70702fc7d2
  full_solve: true
- id: exam-2-q42
  hash: bf96adac74d7e2ca6ea38e7c42c68073c93bcefb546d6c431772d8319e738ce4
  full_solve: true
- id: exam-2-q53
  hash: 64a7d67d99e155b83290b92bb6c7745042d7715b522ae3cf9babcf232cf4817c
  full_solve: true
- id: exam-2-q59
  hash: 04ea17332c9854df176ec87d0e4758c6c3c0a07f2fa89d439045c1ad18952bb2
  full_solve: true
- id: exam-2-q60
  hash: 999c02fe2eb266d4b464219ce6561e877b58ba483c6b8d063706db0b60bd2be4
  full_solve: true
- id: frq
  hash: 914727d928bb467b41002e6b2714d140756df405b2a7772c839f955da147e570
  full_solve: true
findings: []
report: reviews/exam-2/astra-r4.md
pages:
- document: section-i.pdf
  page: 1
  sha256: da0901f1bc16a019805503129712aaeb6935e94a6b4f33615128534bd69b2a91
- document: section-i.pdf
  page: 2
  sha256: 9eb8a41737710de4b91b2008ca25abd837876bdbc7071fa80f0b263f7b2233ce
- document: section-i.pdf
  page: 3
  sha256: 0bd29475d837ae30118abc1c2b37590b7600c06415f3ea2539524c2eeb76b4a4
- document: section-i.pdf
  page: 4
  sha256: 344a5ed8fa9f730bc5d35c9d16f2ba74038ad305375291529c1e84d2e9e28da9
- document: section-i.pdf
  page: 5
  sha256: e7c27ce14c9abdebf7ad582c98db3e34cdbcb53f6f75a1903975e65c3de879cd
- document: section-i.pdf
  page: 6
  sha256: e3081a8ea5d46ebbc6f3df630e4d6cbbb7f34feb4f948fbc4398e482fe8b9535
- document: section-i.pdf
  page: 7
  sha256: 835b8ba744552e44505e398c04c6e520554d4cead3b1ffb95b4c5010ffafacc7
- document: section-i.pdf
  page: 8
  sha256: 59fcb0d45678017764e7ffd86e68e260b113ce6f6c5a5ba1b0994e4a47402efd
- document: section-i.pdf
  page: 9
  sha256: 6bfc1039dbba353ecc6575ba6da1104fe43d35117184cad9d51f55a9eeaa9c84
- document: section-i.pdf
  page: 10
  sha256: 69d082c3966863f68191f0496ba7ac9a1a2c9f497af65a439d94fe2bf66d64d9
- document: section-i.pdf
  page: 11
  sha256: b341ef49ef75cb727518f516aaa63b34dcdc85a27b512cb096329360cc636827
- document: section-i.pdf
  page: 12
  sha256: 0560fa213bb2d20e848bb1cef00c9b230eaa28cf4e584800cb24427e28ecfb68
- document: section-i.pdf
  page: 13
  sha256: 6be846cfe1f91d8ecc261152fa8559a71f57e455405e124c6da23f6bf9593fb8
- document: section-i.pdf
  page: 14
  sha256: debd1e35de8ba18f53724a48c2973e9780ac5a6bf464b3a755a81fb45c15a98e
- document: section-i.pdf
  page: 15
  sha256: f1ca7c00a90c785a2822edf7bc49aebb7a388bce8f555a2ef875ad903764370c
- document: section-i.pdf
  page: 16
  sha256: 5488f22ae2de4e6a6ca23394f88331837399ff6fd8c8bb392f918bc141f791ac
- document: section-i.pdf
  page: 17
  sha256: 815cf6282addd3bd7dbcdadd9ef4e0a6f8be1bcf002dac59ce5e29ba2f1f1a0b
- document: section-i.pdf
  page: 18
  sha256: 5ae61cd13ff04f1501aa5a892778ee5f5b2fc75d8c14c60dfca838dc278d747e
- document: section-i.pdf
  page: 19
  sha256: e7627a89361e1cd87562ea393d020e319445400c7860a20fc5e7ff0a3912eb49
- document: section-i.pdf
  page: 20
  sha256: ee26d8b029ec12ce623fc0eca86410947e8f2f54f248a44351b938283c591439
- document: section-ii.pdf
  page: 1
  sha256: a79fa16a52925f9040200f5952d0023869b4a9abd90d85276716f8978bda9b3b
- document: section-ii.pdf
  page: 2
  sha256: 9d2ece903b3a4138ecef807b86e59592e66ace67add1d3350a0063ce6e4002d0
- document: section-ii.pdf
  page: 3
  sha256: e9117994b1452dba263e19a56f2b2ed93cebb913ec730338b4a1dc969ed06ceb
- document: section-ii.pdf
  page: 4
  sha256: 1bda1f3b91b781b2357b690606b46fb10c809fdd2ac3a3c84361371b3325fa35
- document: section-ii.pdf
  page: 5
  sha256: bfba433be862f83ee72b1c91af0c31dd76c62418ca8696e581ab970ab1a220ee
- document: section-ii.pdf
  page: 6
  sha256: deba94059bafe07c4c75ac7eda093272277c7bb9259e77a2ab61190daffa187d
- document: section-ii.pdf
  page: 7
  sha256: 8635d2301a0667cf3983d8e6c3b3307511eb59337436ee61f6ef3493bf7cb7f9
- document: section-ii.pdf
  page: 8
  sha256: bf63faddd1423cc9488176ff154e461c05bc8417b69625d7f8e23e00f556a1ac
- document: section-ii.pdf
  page: 9
  sha256: b8d77137313baae4a41a83fc9c76ce33185ae086890dec340cdd9cd02773df6c
- document: section-ii.pdf
  page: 10
  sha256: 11a472f85d4f0a753adee159f77fecc1c2f808f99c7684ec6a8955982768b13d
- document: section-ii.pdf
  page: 11
  sha256: 432592ebbc856abc5482759e4901bac0682208116acb4db864d3853f905df084
- document: section-ii.pdf
  page: 12
  sha256: 0c104d73eb53eb8a7b306116fc67f8ca87dfeef32387a8921d140b10cec81373
- document: section-ii.pdf
  page: 13
  sha256: 35e26cf419f94b8e2d53c2dcd76e3ed3cb63d80238aa830e3b2d5fca14d9245b
- document: section-ii.pdf
  page: 14
  sha256: 0e9217b284cbe82365a87e09d6f0eead96d333e6b94bf9f9e8adda751cb21149
- document: section-ii.pdf
  page: 15
  sha256: 7094cba0c90be9e5eca7aaeb0bfc1feb78b3fe73a4b432aa15f2d5e871d4a1fa
- document: section-ii.pdf
  page: 16
  sha256: 618758096206db9ab90c23c0c095d6aa2797a408625634676658a38783ae520e
- document: section-ii.pdf
  page: 17
  sha256: 518a28583ecaa9f2a2e3ad5fe9f533fb612c6e42bef1ffdd01400baa0b697ef7
- document: section-ii.pdf
  page: 18
  sha256: 32de26b63748ab7cd0de2d6f62b26767b3acd19846c16b2f9b1f438a26f66c33
- document: section-ii.pdf
  page: 19
  sha256: c4bba143ae835255bb7175b30df55117e58294a8ddedd38a7d6d0bc76b030840
- document: answer-sheet.pdf
  page: 1
  sha256: 6e0bec6669870a2eeb24f8d90cc77cc3d467fee2ca551ac8175f75c19c6e7f99
- document: answer-key.pdf
  page: 1
  sha256: ed9cbf8a2e0511c0b595f1467ca208c454ac689ebf93823055f049147015eaed
- document: answer-key.pdf
  page: 2
  sha256: b0f414f034162dafbae3be856a9473330e32d32e52793c1452e139df6bc7a9de
- document: explanations.pdf
  page: 1
  sha256: f77ca8517113a2c5e0443b40fea865cdd4b34753106c4542048d690425f8554a
- document: explanations.pdf
  page: 2
  sha256: cda4c310c40e2ea75909923f6aabf41692e919761ace87bb249ff311a761b860
- document: explanations.pdf
  page: 3
  sha256: 3fe073a004bc1b45410d3e2043711cb955117d80d38f285f7d883630871f0681
- document: explanations.pdf
  page: 4
  sha256: d6c203a89173722427752af8e115d6c6f489370efa43fed1175ee7be4fd7efb2
- document: explanations.pdf
  page: 5
  sha256: e580839eb659f31d0258b713bdbff4647d0733733b60232b7e2f78358061f4c8
- document: explanations.pdf
  page: 6
  sha256: 98ac632a731a6e83660237d509267e3277607999e974ea69c151daf1caa184a7
- document: explanations.pdf
  page: 7
  sha256: 01281f95e9196735c0be92d41a956f3119b862bede42cf1b2bb17662bbf95706
- document: explanations.pdf
  page: 8
  sha256: 9616d198efe1bfe0e1aee810f85c9d1a265007216803e2e7ec0937a9d09f38d9
- document: explanations.pdf
  page: 9
  sha256: b69a67d81566d2facc3425dcb3ffd063ef8d65f538137e16c20e77bc57bc3fce
- document: explanations.pdf
  page: 10
  sha256: cd1da9d3d52b4214b4e0c616dbb7a7a15e018184e2d1b874d6e6d3350a7fc18c
- document: explanations.pdf
  page: 11
  sha256: 2ac015409b41567955413dc40cca1294c57bcb0ed4c42700f0e571fea3eb26f5
- document: explanations.pdf
  page: 12
  sha256: 9e1a3473a42719fa604a97cc5bec3a67080f88489dd5e5626ea36539be6f806a
- document: explanations.pdf
  page: 13
  sha256: 00ac1c5e03699232a4bcbfd6f4f107eb066cf9ecc501c18ad1b28782f92f1e5b
- document: explanations.pdf
  page: 14
  sha256: 94f9615c17cd7369dbcbcc925e77422e4011344ba0857737b7d95172195bc797
- document: explanations.pdf
  page: 15
  sha256: d5d6d9b191c189af93b7ad87141f493ccba7c19661e8aceda9f4a4e52e86f4c8
- document: scoring-guidelines.pdf
  page: 1
  sha256: 7e0eb6209e71b65af769dcd3199f999f7ffe897232bfb699853d486d112dd47f
- document: scoring-guidelines.pdf
  page: 2
  sha256: 1cc064e83f6074ad18c5cb4f39d6284f7be9e52bf223092e52d9a155acf9e3f3
- document: scoring-guidelines.pdf
  page: 3
  sha256: e013628b0d41e6b31f84d592d2e0c6f15ba311a241dac98b9b4159771f676f38
- document: scoring-guidelines.pdf
  page: 4
  sha256: d1549e9f413c493cdf6bc255fdd025d85cdbe9ee809d0f4815b2287047d68905
- document: scoring-guidelines.pdf
  page: 5
  sha256: cfa2761691e80083363f440e57e4c4a112a82028a57d1ff9893947e523cc78f4
- document: scoring-guidelines.pdf
  page: 6
  sha256: 8eca641839e167c83b328a3623bcad6bd7326ed7ed430e41d0442ae2992a0c5a
- document: scoring-guidelines.pdf
  page: 7
  sha256: 35e81e3a0c4c2b84536a3724a871514fd3eb2029fdb0a64eda1de7251a2709de
- document: scoring-guidelines.pdf
  page: 8
  sha256: e315261279ea06c60bc13064f63a060f8bf480e22156961ce3feca7e685d7949
- document: score-worksheet.pdf
  page: 1
  sha256: 4fd14d23c4e00c1df63fbee47b9c5333b084577b94f837003d4d0e17f9723b38
```
