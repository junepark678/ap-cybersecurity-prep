# Exam 4 · Astra round 2

## Header

**Hold at 99.** All ten round 1 findings are fixed. The twelve fresh choices match the key and the independent written response earns 14/14. One new minor issue in the explanation for Q54 lowers C3.

| Field | Value |
|---|---|
| Exam, stage and round | exam-4 · astra · 2 |
| Reviewer model and date | gpt-6.3-astra · 2026-12-19 |
| Frozen revision | `462dfd2cef432e9de49db84cbcdc2ce8ce757c1b` |
| Exam hash | `83dd1030cf70b68e860a65ffdb65709256dd0f339685c1de8d72ebc533d45c86` |
| FRQ hash | `7fc91b8c15c007df84e46e7274bd367ae2ac9f4bea0229145e1a740bb108be8a` |
| Scope | changed · exam-4-q14, exam-4-q16, exam-4-q17, exam-4-q22, exam-4-q29, exam-4-q32, exam-4-q37, exam-4-q42, exam-4-q54, exam-4-q55, exam-4-q57, exam-4-q58, frq |
| Changed images | Section I 5–7, 10–11, 13, 15, 20–21 · answer key 1–2 · explanations 4–6, 8, 11, 15–16 · scoring guidelines 6 |
| Removed pages | None |
| Verified scope SHA-256 | `538dbe7eb69462f234b37ceb6775a2bc1873bcb4ad69c89e35939563ed6761bc` |
| Hash report SHA-256 | `cf9623b0741b9cd1abf22491a8502e6b6c2416ef5175566832ff8bc0c620b46f` |
| Qualification manifest SHA-256 | `f674a4bd71dc8f66c290ac8cbfa0fba82619e8bf641fbc92d93fc2299d3907fb` |
| Current pages.json SHA-256 | `380be211a3047ef47d72728dc141cd101dc40f00caa6c3d50d192bc1133627f8` |
| Review brief SHA-256 | `ddc09a4708754c76dd16d561d0c0ddb4e84121534f96fc376837e4b983eddd27` |

**Independence and freeze.** I read the council brief first and worked only in the supplied frozen repository and evidence. Before comparison I used the verified scope for identities, the blank Astra table for hashes and the rendered public booklets for answers. I saved all choices, reasons, objections and all fourteen written answers with provisional points before opening the sealed material, source records, plans, verification output or any prior finding. The only file I read under reviews was the permitted Astra round 1 report, after the freeze. No outside sources, excluded material, other sessions, live checkout, audit results or delegated work informed these judgments. The clean certification log lists the framework, skills, scope, calibration and format as certified at `13f168582f370567c35e911fc40006091c6ee1d0` with no reopening listed. I used those clean specifications without following any source locator. This assessment makes no comparison to published questions.

The local freeze time was `2026-12-19T14:03:29.763339+00:00`. The time is a local clock reading without an external timestamp authority. These commitments cover the unchanged pre-comparison files in the staging directory.

| Blind evidence | SHA-256 |
|---|---|
| solve-table.yaml | `09f28dd9b3cba7978731f1df48a9679c585fd4e994e7a6a195374856b01da963` |
| written-response.yaml | `5fc947074501e1b14e2e961064678868cd472dd4050b6faec758397d40aed99d` |
| frozen.sha256 | `8eafd01498b5c42d664578225da22b928da2e18aba8c302ad780d7a146c5b10a` |

## Solve table

### Scoped items

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---:|---|---|:---:|:---:|:---:|---|---|
| 14 | exam-4-q14 | 3e28e37a41f1 | D | D | yes | agree | — |
| 16 | exam-4-q16 | 876ade5a1d37 | B | B | yes | agree | — |
| 17 | exam-4-q17 | c1599afda740 | B | B | yes | agree | — |
| 22 | exam-4-q22 | e8a598b5bd02 | A | A | yes | agree | — |
| 29 | exam-4-q29 | 32b5de1ece33 | B | B | yes | agree | — |
| 32 | exam-4-q32 | f98d54c74e9e | B | B | yes | agree | — |
| 37 | exam-4-q37 | 8fa25ac8ef4d | B | B | yes | agree | — |
| 42 | exam-4-q42 | 32731cc46cdb | D | D | yes | agree | — |
| 54 | exam-4-q54 | 5202b1c9e4c4 | B | B | yes | flawed | astra-r2-01 |
| 55 | exam-4-q55 | 396f6f51c0c0 | A | A | yes | agree | — |
| 57 | exam-4-q57 | f25b385f133b | B | B | yes | agree | — |
| 58 | exam-4-q58 | 2f2e1023f096 | A | A | yes | agree | — |
| II | frq | 7fc91b8c15c0 | 14/14 | 14/14 | yes | agree | — |

### Written response

The response column reproduces my frozen text. All parts share the FRQ hash above. The first score is provisional and the second applies the printed guidelines.

| Part | Before | After | Independent response |
|---|---:|---:|---|
| A(i) | 1/1 | 1/1 | Suspect an evil twin, a rogue access point impersonating Cairnpath-Field. S1 row 4 advertises that name from 02:b3:5e:72:1d:44 while S2 row 1 approves only 02:54:c1:00:0a:01 for it. The discrepancy does not prove a connection. |
| A(ii) | 1/1 | 1/1 | S1 rows 3 and 4 and again 6 and 7 show two distinct identifiers advertising Cairnpath-Field simultaneously in each snapshot. A channel change on one radio would retain its one identifier and would not explain those pairs. |
| A(iii) | 1/1 | 1/1 | At each site scan at setup, every hour during operations including midday and evening, and at pack-up. Each time compare every observed network name and radio identifier pair with the approved site register in S2 and prior scans. Investigate extra or unlisted radios using the camp name even if later absent. A single channel change by a listed radio is insufficient. |
| **A total** | 3/3 | 3/3 | |
| B(i) | 1/1 | 1/1 | An offline dictionary attack. S4 row 4 confines candidates to a published word list. Row 5 places their digest calculations during the session on external equipment with comparisons to copies, ruling out a precomputed lookup. |
| B(ii) | 1/1 | 1/1 | The comparisons ran against the stolen copy away from cairn-kit (S4 rows 1, 5). None of the guesses went through local authentication so neither failed-login logging nor the lockout counter could register them, including for the three matches. |
| B(iii) | 1/1 | 1/1 | Choose (a) and (b). Row 2 lacks salts. A fresh independent random salt per password makes a shared digest calculation across accounts ineffective. Rows 3 and 6 show that six characters sufficed and all matched words were six to eight letters. A 14-character floor disallows all those short choices. The other proposals do not change how the copied verifiers were checked. |
| B(iv) | 1/1 | 1/1 | The laptop hashes the submitted password using the same unsalted SHA-256 setting as in S4 row 2 and accepts on equality to the account digest. These one-way digests are not readable passwords. A matching candidate was found for only sarlen, kfoss and camptech, while the full list left ealto, phan and lreed unmatched (row 6). |
| **B total** | 4/4 | 4/4 | |
| C(i) | 1/1 | 1/1 | The group read bit in -rw-r--r-- grants kfoss and ealto read access through fieldops (S3 rows 5–6). The other read bit grants phan, lreed and camptech read access (rows 7–9). All five are outside the sole custodian sarlen, so all violate row 11. |
| C(ii) | 1/1 | 1/1 | `chmod 600 survey.key` |
| **C total** | 2/2 | 2/2 | |
| D(i) | 1/1 | 1/1 | HQ encrypts the assignments with the camp’s public key. Anyone else able to read survey.key can take the corresponding private key and decrypt accessible encrypted sheets, exposing routes reserved for the custodian (S3 rows 10–11). |
| D(ii) | 1/1 | 1/1 | Record sarlen (Sol Arlen) as the sole subject, survey.key as the object, and read and write only as operations. Under least privilege Sol needs read to open assignments and write to replace the key. Kenji’s checks of bearings against sites require no key operation, so physical handover gives kfoss no key permissions (S3 rows 11–13). |
| **D total** | 2/2 | 2/2 | |
| E(i) | 1/1 | 1/1 | S5 row 2 shows the block to 203.0.113.146 on TCP 443. S6 rule 2 has the wrong destination port, 4443 instead of 443, leaving the deny to match. |
| E(ii) | 1/1 | 1/1 | Replace S6 rule 2 in position 2 with Allow outbound TCP from 10.54.20.15 to 203.0.113.146 on destination port 443. Remove the old 4443 permit by this substitution. Keep rules 1 and 3 for DNS and time, then rule 4 to deny everything else. |
| E(iii) | 1/1 | 1/1 | S5 row 6 is outbound TCP to 203.0.113.150 port 21. Rules 1 and 3 allow UDP to 10.54.0.1 only and the corrected rule 2 permits TCP only to .146 port 443. No earlier rule matches, so the first match is rule 4 and it blocks the connection. |
| **E total** | 3/3 | 3/3 | |
| **Total** | **14/14** | **14/14** | |

### Frozen reasons and objections

The following table preserves the initial qualifications separately from my subsequent decisions.

| Q | Decisive evidence | Objection or boundary at freeze |
|---|---|---|
| 14 | 6–8 alone are a tight three-event burst from .6 with factory credentials. 2–4 are personal retries, 5–7 mix .8 and .6. 1/5/9 on .8 take 240 seconds vs 2 seconds. | Possible objection to uniqueness. Rows 1, 5 and 9 use defaults from one source at precise 120-second intervals. A slower periodic attempt can also be suspicious. No threshold in the question. D is my intended best answer assuming the timing signal means rapid succession. |
| 16 | Row 14 reports unexpected script tags in plain text. Displaying executable input can affect a reader’s browser. No credential, query or role change indication. | Alert warrants investigation, does not prove execution. |
| 17 | Stored revision 8/2 reaches kfoss once in 6 and phan twice in 7/9. P(phan) = 1 − (3/4)^2 = 7/16 vs 1/4 for kfoss. Reflected visits 6/7 tie at 1/4 each. Only phan dispatches among those exposed. Row 8 is another notice, row 10 another revision. At least one overall is 37/64 stored vs 7/16 reflected. | Choices compare by viewer. I read the at-least-one clause per viewer. Check attribution and whether both answers starting with stored give a cue. |
| 22 | All files are legitimate so flags would be false positives. Specific known signatures usually have low false alarm rates. | Rarity is a qualitative expectation and cannot be measured from this sample description. Check against clean index. |
| 29 | A static signature can match a characteristic instruction pattern in an unopened file. Time of receipt, size alone and sender identity do not establish such a pattern. | Size can be a preliminary filter. Check that no definition makes it sufficient here. |
| 32 | 2 of 2 on port 4 means reject unfamiliar addresses, preserving both. Port 5 remains capped at 6 with four positions free. No borrowing, displacement or switch-wide block. | No tie. |
| 37 | Only phan, lreed, asorel and ldemir are untested. The same guess already failed on three unchanged accounts and the single accepted account got a replacement. Equal access means no compensating difference in harm. | Assumes replaced means a different password and the failed attempts tested the password. No positive finding of compromise on the four. |
| 42 | Physical control over recovery settings can weaken the normal local login barrier to stored files. No basis to recover plaintext, transfer firmware credentials or authorize a remote session. | Risk conditional on recovery features, appropriately qualified. |
| 54 | The distinguishing policy issue is practical collisions. Fixed-size output and theoretical collisions apply generally. Variable length and excessive storage are false. | Check that wording stays about generic secure use. This property alone does not imply recovery of anyone’s existing password. |
| 55 | Encrypted manager with four personal sign-ins and view logs plus destroying the card covers encryption, exclusive access and retrieval audit. B misses encryption, C retains paper, D logs changes only. | No tie. |
| 57 | The standard PowerShell file hash utility is Get-FileHash and the baseline names ridges.png. The recent CSV is a different file. Other choices use other tools. | Check command identification against clean index. No command execution requested. |
| 58 | The table associates the tablet IP .12 with N. The frame goes to the untrusted device at N while the IP remains .12. Neither an M mapping, an IP rewrite nor fan-out follows. | Delivery at the link layer is enough. No assumption of successful application receipt. |
| II | See the fourteen responses above. | Snapshots can miss very short broadcasts. The plan targets detection opportunities. No missing evidence or score withheld. |

**After comparison.** Q14's slower periodic defaults could justify separate investigation. The question asks for support from both timing and credential type. EK 4.4.D.4 and its open point describe a rapid burst within seconds without prescribing a cutoff. The 240-second sequence fails that timing test by a wide margin. Only D combines the two-second burst, one origin and the specified credential type. Q16 requests suspicion only. Q17's options make the comparison per viewer explicit and split each mechanism across two answers. The different aggregate probabilities do not change B. Q22 asks for the expected error profile of 4.4.C.3. No rate need be measured. Q29 requires the signature mechanism, for which size alone supplies no content match. I accept the ordinary meaning of replacement and the explicitly bounded campaign in Q37. Q42 states a possible local consequence. Q54 asks about secure use generally and does not establish disclosure of any particular password. The new finding concerns only the separate annotation. Q57 asks for the utility and file covered by 5.6.D.2, and Q58 needs only the local frame destination. Periodic scans in A(iii) offer repeated opportunities to detect a transient signal without guaranteeing detection.

## Scores

| Criterion | Score | Active deductions |
|---|---:|---|
| 1 · Item correctness | 100 | — |
| 2 · Framework alignment and calibration | 100 | — |
| 3 · Distractors and answer spotting | 99 | astra-r2-01 · −1 |
| 4 · Novelty and leakage | 100 | — |
| 5 · Whole-exam construction | 100 | — |
| 6 · Free response and scoring | 100 | — |
| 7 · Diversity within the form | 100 | — |
| 8 · Presentation | 100 | — |
| 9 · Other findings | 100 | — |
| **Overall** | **99** | Minimum of C1–C9 |

I rescored all nine criteria. Fixed findings contribute zero. The sole active deduction is recorded once under rule 6.1. This is an exam review. No batch score or approval of another form is implied.

## Findings

I checked the original defect at each location against the current print and record. The amounts in the first ten entries are the original deductions. Each is now zero.

### astra-r1-01 · C1 · major · 4 → 0 · fixed

**Q37, worker identity across SSH connections.** Rules 5.1–5.2. I compared Section I p. 13, `items/q37.yaml` log rows 1–6 and Explanations p. 10. Ports 50112, 50118, 50121 and 50127 now correspond to workers 3110, 3114, 3117 and 3123. The accepted connection is followed by a distinct failure, a source block and a later password change. Each connection now has its own plausible worker. The affected account set is unchanged.

### astra-r1-02 · C2 · major · 5 → 0 · fixed

**Q17, dependence on the stored-script mechanism.** Rule 2.4. I checked Section I p. 6, `stimuli/exam-4-s01.yaml` rows 6–10, `items/q17.yaml` stem, options and hook, slot 17, EK 5.1.B.6 and Explanations p. 5. A display no longer automatically counts as an exposure in both cases. The second visit by phan uses the menu. Its effect depends on whether the attack persists in the revision or travels in the link. Counting dispatchers alone leaves B and C. Applying the distinction gives B. The independent chances and the account's powers support 1.C.

### astra-r1-03 · C2 · major · 4 → 0 · fixed

**Q54, stem formerly supplying the reason for retirement.** Rule 2.4. I checked Section I p. 20, `stimuli/exam-4-s05.yaml` policy 1, `items/q54.yaml` stem, EK and choices, slot 54, EKs 4.2.A.2–4 and Explanations p. 15. The notice and stem now give the retirement decision only. A describes the general fixed-size property. B supplies the distinguishing reason from 4.2.A.4. A definition alone no longer selects the key. The narrower wording problem in the option annotation is separate.

### astra-r1-04 · C2 · major · 4 → 0 · fixed

**Q55, policy matching and difficulty.** Rules 2.4 and 2.11. I checked Section I p. 20, `stimuli/exam-4-s05.yaml` policy 2, `items/q55.yaml` choices, runner-up, evidence, time and difficulty, slot 55, EK 4.3.A.2 and Explanations p. 15. I tested the old shortcut by ignoring product names. Every choice now limits normal access to the same four people. A and C both specify encryption and view tracking. To separate them the student must consider all copies, including what happens during the proposed outage exception. C keeps the written secret alongside the manager. Applying the replacement principle in 4.3.A.2 rules it out even though it preserves access during downtime. B confuses a restricted folder with encrypted storage. D audits edits alone. This is a credible hard policy decision under 2.D, with three similar implementations and several conditions to check. The 100 seconds are plausible. The added words alone would not justify the rating.

### astra-r1-05 · C2 · minor · 2 → 0 · fixed

**Q32 and Q58, missing expansion of MAC.** Rule 2.10. I inspected Section I pp. 11 and 21, the captions in `items/q32.yaml` and `items/q58.yaml`, Q58 alternative text and `figures/q58-gateway.svg` against the Unit 3 open point for 3.1.A.1 and 5.2.C.5. Both captions independently introduce media access control. The Q58 alternative text does too. Its IP, M and N assignments agree with the diagram. Neither item requires the access-control model.

### astra-r1-06 · C3 · major · 4 → 0 · fixed

**Q42, implausible publication distractor.** Rules 3.2 and 3.10. I compared Section I p. 15, `items/q42.yaml` choices, evidence and misconception tags with Explanations p. 11 and EK 4.1.C.3. C now confuses a firmware settings password with the local observer's sign-in. The stem gives the visitor the first capability. No account password is thereby changed. The other errors concern disclosure and remote access. All four answers now address the same local protection problem.

### astra-r1-07 · C3 · minor · 1 → 0 · fixed

**Q57, missing reason for rejecting the recent file.** Rule 6.1. I checked Section I p. 21, `items/q57.yaml` terminal, choices and `option_evidence.C`, and Explanations p. 16. The annotation concedes the utility is right and explicitly connects the wrong file to the baseline for ridges.png. Recency no longer serves as the reason for rejecting another check.

### astra-r1-08 · C4 · major · 5 → 0 · fixed

**Q22 pointing to Q29's trigger.** Rule 1.7. I read Section I pp. 7 and 10, both records' entire stems and option sets, Explanations pp. 6 and 8 and the new leak report. Q22 now varies positive versus negative and rare versus common. It states no file-content criterion. Q29 offers time, instruction pattern, size and origin. None gives the error frequency or classification in Q22. Both directions survive with the other question covered.

### astra-r1-09 · C6 · minor · 2 → 0 · fixed

**E(i), missing service evidence.** Rule 4.9. I compared Section II pp. 5 and 17, `frq.yaml` E(i) evidence, earn rule, notes and model with Scoring guidelines p. 6. Both record and print now cite S5 rows 2, 4, 5 and S6 rows 2, 4, 7. Row 7 names the upload service and required endpoint, TCP and port. The student still needs only one blocked S5 row, the intended rule and the mismatched field. The added evidence does not create a new scoring requirement.

### astra-r1-10 · C7 · minor · 3 → 0 · fixed

**Authentication and endpoint key concentration.** C7 and rules 1.3, 3.7. I joined the current alignment and key CSVs, read Answer key pp. 1–2, checked planned positions and grouped the whole form. In question order Q3, 11, 14, 21, 22, 37, 53, 54 now read B B D B A B D B. The count fell from seven to five Bs. Topic 4.2 still has three Bs, a small residual cluster. Topic 4.4 has B B D A D. Q11 through Q37's six Unit 4 keys are B D B A B B. The former six consecutive Bs and the broader signal are gone. I found no equally strong new pattern, including in the sets.

### astra-r2-01 · C3 · minor · −1 · open

**Q54, the explanation for A changes the scope of the claim.** Rule 6.1. I compared `exams/exam-4/items/q54.yaml` fields `options.A`, `option_evidence.A` and the second explanation paragraph with Section I p. 20, Explanations p. 15 and Unit 4 EKs 4.2.A.1–2. The printed annotation starts “Any digest of fixed length is shared by some different inputs”. The index uses *digest* for the output value. Fixed length establishes that **some** distinct inputs must share an output. It gives no such guarantee for **each** output value. The main explanation makes the narrower statement correctly. A learner reading the per-choice note gets a stronger claim than either the option or its justification supports. This affects one evidence line. B remains the sole answer and the issue is counted only here.

Candidate wording for the A annotation follows.

> With a fixed output length, some different inputs must share a digest. That is also true of suitable algorithms, so it cannot explain why these two were retired.

## Coverage

### Scope reconciliation and presentation

I compared the current compiled build, the supplied scope, status, next and reconciliation evidence, and the full round embedded in the permitted R1 report. The prior exam hash was `5e57fe22112940f21d81969d0a61ede205420ce5691de2ba7367840b1a214925`. The prior rows resolve exactly 48 current MCQs. The remaining 12 plus the complete FRQ are precisely this round's solves. The shared sources did not change, as confirmed by the unchanged hashes of Q18 and Q53, their respective sets' other members. I did not re-solve the 48 unchanged items for credit. All nine criteria were scored afresh under P29–P34 using that same-stage carry.

I read the entire current student form, answers and scoring material across all seven documents. I inspected the **19** changed images directly at the supplied A4 150 dpi resolution of 1241 × 1754 in `build/exam-4/pdf/images`. Current and previous page rows give the same 68 document/page identities, 19 changed hashes and no removals. The 49 other visual checks carry from the previous complete visual review. The current inventory in the proposed round includes all 68 pages.

| Document | Read | Fresh visual inspection | Result |
|---|---|---|---|
| Section I | 1–22 | 5–7, 10–11, 13, 15, 20–21 | The source/row numbers, continuation arrows, captions and options are distinct. Dense pp. 6, 10 and 20 clear the footer. The single item on p. 11 stays together before the next set. |
| Section II | 1–19 | Carried | Six numbered sources on pp. 1–5 and 14 labeled response pages on pp. 6–19. No change in response space. |
| Answer sheet | 1 | Carried | Three groups of 20 rows, A–D throughout. |
| Answer key | 1–2 | 1–2 | Both 30-row grids agree with the compiler and list skill, LO, topic and difficulty. |
| Explanations | 1–16 | 4–6, 8, 11, 15–16 | All answer labels agree. Longer blocks and indented reasons fit. The issue on p. 15 is the evidence wording above. |
| Scoring guidelines | 1–7 | 6 | D(ii) and E(i) remain distinct. The expanded evidence row and scorer note fit. |
| Score worksheet | 1 | Carried | Raw denominators, weights, formula and examples reconcile. |

I checked the actual Q31 and Q58 diagrams against the alternative text, including the divider and line of sight, and the gateway's .12 → N entry. I also read the device and camera descriptions for Q48 and Q50. I saw no clipping, broken glyphs, inaccessible row labels, displaced options, leaked production instructions or wrong page references on the changed pages. The scoring and answer material is separated from the student documents.

### Item review and alignment

The following notes supplement the saved reasons and dispositions. I tested all four options in each changed item, their evidence and misconception labels, the student explanations, assigned knowledge and skills, option order and AI tags against the printed tasks. The item and plan fields, including the fingerprints, agreed.

| Q | Indexed basis and action | Check |
|---|---|---|
| 14 | 4.4.D.4 · 3.D | Find the rapid default attempts with a common origin. The explicit local definition resolves the classification caveat. The timing distinction does not require an invented threshold. |
| 16 | 5.6.E.2 · 3.D | Interpret the actual AI alert about unexpected script tags. The other hypotheses lack credential, query or account-change evidence. |
| 17 | 5.1.B.6 · 1.C | Separate link and persistent exposures, compare likelihood, then count the affected privileged accounts. A counts a repeat as another dispatcher. C gets the account count right but the link exposures tie. D misses both. |
| 22 | 4.4.C.3 · 3.C | Judge the effect of the detector on known legitimate files. C and D require missed threats. B reverses the expected frequency. |
| 29 | 4.3.B.2 · 2.A | Recognize an on-disk content match as the basis for quarantine. The other shared properties do not show a match to a stored signature. |
| 32 | 3.3.B.4 · 2.C | Apply the single-port scope of the control to reject sharing and switch-wide enforcement. Port 4 is full, port 5 has four spaces and the action does not evict old entries. |
| 37 | 4.2.B.4 · 1.C | The audit supplies the one-guess fact independently of the SSH log as the plan requires. Assess how the spray can extend to other accounts after one reset. Equal rights hold harm fixed. The failures exclude three unchanged accounts for this guess. D ignores those failures. |
| 42 | 4.1.C.3 · 1.B | Identify the risk from privileged startup recovery. Neither a readable password nor a new local or remote session is established by changing firmware settings. |
| 54 | 4.2.A.4 · 2.A | Explain the security rationale for retiring the named functions. Fixed length alone does not distinguish them. The evidence note for A needs the correction above. |
| 55 | 4.3.A.2 · 2.D | Choose a policy revision that replaces written storage, restricts access and accounts for each retrieval. C preserves availability at a custody cost. |
| 57 | 5.6.D.2 · 3.A | Identify the shell-specific file integrity utility and baseline target. A and D require utilities excluded by the scenario. C checks a different file. |
| 58 | 3.1.A.1 · 1.A | Trace how a false gateway association exposes traffic to the wrong device. It neither redirects the IP itself nor calls for delivery to both devices. |

The three changed judgment items are Q17, Q37 and Q55. Their runner-ups A, D and C respectively fail the distinct-account count, the same-guess failure evidence and custody of the backup. The other nine changed items ask for identifiable mechanisms, evidence or effects. Their alternatives are parallel and use free order without a forced numeric or alphabetical sequence. The whole-form visible-length count gives five uniquely longest keys (Q18, 20, 25, 29, 54) and five ties for longest (Q4, 30, 46, 47, 48). I found no useful length or grammar cue. The two paired dimensions in Q17 and Q22 are crossed, so either dimension alone leaves two choices.

I reran verification and read the conceptual list. Among changed items only Q17 is computed. I manually traced the cases before reading the hook, then checked the delivery branch of `logs.notice-exposure`. It counts visits to the specified revision for stored exposure, filters link rows for reflected exposure and counts distinct accounts with departure rights. Q14 uses credential provenance and grouping rather than a threshold window. Q37 asks for residual risk across a roster. Neither is the single-account burst, top-source or unusual-origin recipe. Q32 asks for an independent cap's effect, unlike the switch-surge count recipe. Q57 presents no digest outputs to compare. Q58 requires interpreting the false mapping. Q16, Q22, Q29, Q42, Q54 and Q55 require a threat, method, consequence or policy judgment. No existing recipe in the hook catalogue selects their keys. I checked the normalized row grammar for Q14, the Q16–18 journal and Q37, and the S05 message headers. The new material stays within the taught depth and command boundaries.

### Free response and scoring

The field survey laptop has six sources in order, log, table, table, table, log and table. S3 embeds the terminal listing with a corresponding numbered index. I compared all fourteen prompts, verbs, skills, objectives, points, cited rows, models, notes and all 57 earn and no-earn examples to the source pages. The sequence, source references, tasks and 3/4/2/2/3 split agree with the plan. The six skills are 2.A–D, 3.B and 3.D. The following checks cover the nine assessed objectives.

| Part and LO | Evidence and scoring boundaries |
|---|---|
| A · 3.5.E | S1 rows 4 or 7 and S2 row 1 identify the suspect and exclude the approved mast. S1 pairs 3–4 and 6–7 establish repetition. Rows 1 and 3 illustrate continuity of one identifier across a channel change. A single pair fails A(ii). Hourly, periodic and continuous comparisons during occupancy work for A(iii). Endpoint checks alone can miss the midday interval. |
| B · 4.2.B, 4.4.D, 4.2.A, 4.2.D | S4 rows 4–5 separate candidate source and calculation time. The copied records and off-device comparisons explain the quiet log independently. Rows 2, 3, 6 and 8 support the two controls. Naming both without connecting them to the findings fails. The original sign-in comparison explains limited disclosure, with three matches and three unknowns. B(i) can earn for selection and calculation even if location is wrong. Only B(ii) scores location. |
| C · 5.2.D | S3 listing and index 1, accounts 4–9 and duty 11 give one owner, two additional group readers and three other readers. The owner remains governed by the owner triplet. Naming only the group falls short. The owner needs 4 + 2 and everyone else zero. C(ii) stands even if the reader list was wrong. |
| D · 5.4.A, 5.2.C | S3 rows 10–13 establish recipient-side confidentiality and the handover. Merely identifying the custodian omits the decryption consequence. A bare least-privilege label omits the duty comparison. A person or account name is accepted. No rights transfer with physical possession. |
| E · 4.3.D | S5 rows 2, 4 or 5 and S6 rows 2, 4 and 7 support E(i). Credit the correct field even if values are reversed. E(ii) alone scores the bounded repair, including removal of the old permit, preservation of rows 1 and 3 and placement before the final deny. E(iii) specifies its own corrected starting state. A missed repair cannot cost the final point again. |

I reconstructed the timeline. The verified mast persisted while the extra ID appeared in two September 14 scans. The next morning, the client retried the upload one and three minutes after its first attempt on the approved radio. The September 9 account backup was copied on the 16th, external comparisons occurred on the 17th, investigators recorded findings on the 18th and the proposals and handover are dated the 19th. No successful unauthorized laptop session is needed to explain any of those events. I found no inconsistent addressing, role, source citation or dependency.

I tested the printed command and both accepted variants from an initial 0644 on disposable empty files. `chmod 600 survey.key`, `chmod go-r survey.key` and `chmod u=rw,go= survey.key` each yielded 0600, leaving the two other modes 0664 and 0640 intact. Modes 400 and 700 lose write or add execute. Removing other read alone gives 0640, and omitting the file failed. Only a taught numeric or plus/minus form is necessary to earn credit.

I traced every S5 row using the printed first-match order. The original deciding rules are 1, 4, 3, 4, 4, 4, 1, 4, 3. With rule 2 corrected in place they are 1, 2, 3, 2, 2, 4, 1, 4, 3. The old 4443 permission is gone. Keeping it, broadening the source or placing the correction after the deny all fail E(ii). The E(iii) packet goes to .150 on TCP 21, outside both UDP allowances and either version of the TCP rule. The two firewall hooks confirm original denials only. I checked the changed policy and the reasons separately. The third hook covers the mode change. No other supplied FRQ recipe grades the eleven remaining judgments. The printed models earn all 14 points, the alternative and near-miss examples fall on the stated sides, and every required behavior is asked for.

### Construction and diversity

The manifest, directions, answer sheet, key, worksheet and clean format reconcile to 60 single-answer A–D items in 80 minutes, the project's 10-minute break and one written task in 50 minutes. The 70/30 weighting gives 0%, 62.45% and 100% for the three examples. I recomputed the middle as 37 × 70/60 + 9 × 30/14 = 62.45238… before rounding. There is no official cutoff. The raw conversion, allocations and workload targets are practice assumptions. The written split is an R3 assumption and the blueprint mix and pace are R6 assumptions.

- Units 1–5 have 7, 10, 13, 14 and 16 questions. All 24 topics appear one to five times. The 59 different MCQ objectives include only one repeat. The three skill categories have 19, 23 and 18 items. Their A–D counts are 7/5/3/4, 6/4/7/6 and 5/4/5/4. Q1, 16, 30 and 52 require reviewing actual AI output.
- Logs, configuration/tables, messages/documents, command output, figures and stem-only items count 12/10/9/5/4/20. Five sets contain 16 items. Easy/medium/hard counts are 14/31/15. The first eight have no hard item. The quarters have 4, 4, 4 and 3 hard items. The plan's editorial demand comments split 20/20/20. The 21 best-answer judgment flags serve a separate purpose.
- Reading load is 6,467 words with shared evidence counted once. Prompt and option text averages about 74 words. The three prose sources have about 140, 113 and 124 visible words. The more substantial overnight table is shared by four items. The 4,048 estimated seconds leave 752 seconds for checking and transfers within 4,800. At 180 words per minute the full text takes about 36 minutes, leaving about 44 minutes for decisions and marking. Section II allows, for example, 12 minutes for source orientation, 33 minutes for fourteen short answers and 5 for checks. The longer account and firewall answers can borrow time from the one-command task. These are feasibility estimates without a timed student trial.
- The key is `CABDCCCDCBBABDCBBDCCBAADADBABDCBDAADBDBCBDAACDCACADDDBACBACA`. Each letter occurs 15 times. Only Q5–7 and Q51–53 make triples. No prohibited cycle or uniform set occurs. The set sequences are BBD, ADB, DAAD, ACD and DBA.
- I grouped the 60 records by LO, task shape, evidence kind, direction, scenario, misconception and key. The repeated objective 4.4.D asks for a rapid same-source default pattern at Q14 and a chronology-based exclusion at Q53. Written B(ii) asks why a local log stays quiet. The 49 scenario labels include the five shared scenarios. All 180 error labels are distinct by text. I also checked their substance. Table reading covers costs, policies, source bounds, per-port limits and power, while log tasks alternate timing, attribution, exposure and interpretation. Reused ideas such as checking the wrong source, acting on the wrong file and confusing a permission with a guarantee require different evidence. The repeated comparison structures in Q17 and Q22 are separated and require different work. No sustained run of interchangeable decisions appeared.

### Leakage, novelty and touched batch cells

I read the complete regenerated duplicate and leak reports. They cover 385 items including 85 drills, plus 70 FRQ parts. There were zero failures, waivers, reported pairs or leak candidates. I then checked manually. All 60 records declare original work with anchor `none`. I compared the changed decisions to the clean avoidance tuples, including the closest retired-function, signature, ARP, web-input and login-record topics. These tasks ask why a retirement is warranted, what false alerts to expect, what would trigger a local scan, where an already identified false mapping sends traffic, what an AI alert suggests and which attempts or accounts matter. The evidence and directions differ from classifying a changed ARP log, inferring from digest groups, selecting a detector on missed alerts or classifying a rejected path. The laptop with an offline incident and wireless impersonation differs from the excluded server combination.

I checked each set with neighboring items covered, then with the whole source and both sections visible.

| Set | Evidence separation |
|---|---|
| 16–18 | The alert concerns submission 70. The separate replay uses visits to 8/2. Publication at 09:05 traces to 9/3 and submission 68. Q17 names two delivery forms but gives no interpretation of the alert, and Q16 gives no rule for which visits are exposed. |
| 25–27 | Planned and observed hours, the training snapshot and the protest motive require independent findings. |
| 33–36 | Threat ranking, backup capacity, the alert mechanism and guard placement each require their own rows. |
| 44–46 | Mapping coverage, travel decisions and loss of one protection layer use separate excerpts. The generic impersonation distractor supplies neither the camp suspect nor the register mismatch in A. |
| 53–55 | Sign-in chronology, retirement rationale and observer custody use separate facts. No choice supplies another answer. |

I also checked Q6/10/11/12/22/29/52 for pointers across detection questions, Q14/21/37/53–55 against B, Q2/7/28/43/57/59 against C and D, and Q15/19/32/38/58 against the firewall and radio evidence. Speed, novelty, cost, criticality, false alarms, file matching and replay thresholds remain separate. No section supplies the answer to the next. The shared file names do not decide the shell or key task. The network questions do not supply the corrected upload field. I checked Q42 against Q13 and B(iv) for disclosures about privilege and password visibility. The latter asks how verifiers work and does not name a firmware consequence.

For P31 I compared the **18** touched objectives across five actual forms, including unchanged same-objective neighbors and written subparts. The following table records the nearest decisions after ignoring names, addresses, numbers and option order. E1–E5 denote the five forms. I found no equal decision. Every affected MCQ pair on one objective differs on at least two of shape, evidence kind and direction.

| LO | E4 decision | Comparative check |
|---|---|---|
| 3.1.A | Q58 track a known false binding | E1 Q22 infers saturation, E2 Q2 identifies a name-record change, E3 Q26 explains a flood and E5 Q39 assesses broadcast exposure. |
| 3.3.B | Q32 apply a per-port cap | E1 Q47 and E5 Q21 choose zone protections. E2 D(ii) and E3 Q33 concern reach across zones. |
| 3.5.E | A(i–iii) compare IDs, find repeated simultaneity and plan checks | E3 Q51 spots transposed digits in one name. E1 Q24 and E2 A diagnose interference. E5 Q27 uses scan authorization. E4 Q39 concerns a traffic drop. |
| 4.1.C | Q42 recovery privilege | E2 Q39 uses a patch gap, E3 Q49 automatic launch and E5 Q11 an exposed service. |
| 4.2.A | Q54 retirement, B(iii–iv) safeguards and stored comparison | E1 Q10 tests one sign-in, E2 Q21 a replacement format, E3 Q54 output properties, E5 Q31 a count condition and B(iii) two salted results. |
| 4.2.B | Q37 untried accounts after reset, B(i) source and timing of guesses | E3 B(i) identifies the spray. E1 Q28 compares harm, E2 C(i) checks reuse, E5 B(i) uses precomputation evidence. |
| 4.2.D | B(iii) choose two incident-specific controls | E1 lockout, E2 history, E3 configuration and E5 compliance/reset tasks differ. Q21 concerns forced expiry. |
| 4.3.A | Q55 replace written custody | E2 Q18 concerns peripherals. E3 Q6 and A concern installation approval. |
| 4.3.B | Q29 infer the trigger | E1 Q54 and E(iv) distinguish removal and containment. E3 Q22 chooses successive actions and C(iii) pairs two controls. |
| 4.3.D | E(i–iii) identify wrong port, replace and retest unrelated traffic | E1 has precedence, E2 a source range, E3 direction and preserved queue access, E5 a missing permit. E5 C(ii) adds a rule while E4 must also revoke a permission. |
| 4.4.C | Q22 classify clean-file alerts and expect rarity | E3 Q12 infers method and missed-threat risk from observed rates. E1 Q12 uses delay, E2 Q12 and E5 Q54 remaining preventable loss. |
| 4.4.D | Q14 rapid factory pairs, B(ii) explain confirmed event visibility | E1 Q59 narrows a multi-account alert. E2 C(i) links stolen pairs. E3 Q25 assesses one account. E5 Q32 decides what remains unknown from a partial log. |
| 5.1.B | Q17 compare delivery modes and account impact | E2 Q9 reconstructs which saved comment ran. E1 Q46, E3 Q44 and E5 Q19 address other input failures. |
| 5.2.C | D(ii) record retained custody and duties | E2 E(ii) grants relief access, E1 Q29 bundles roles, E3 Q41 uses levels and E5 E separates application and file rights. Q43 concerns owner authority. |
| 5.2.D | C(i–ii) list both excess classes and restrict a private file | E1 removes outsider write, E2 preserves group read, E3 adds owner execute and E5 adds group write. Q2 inspects an extended-permission marker. |
| 5.4.A | D(i) explain exposure of incoming routes | E1 Q36 chooses an encryption key, E2 Q43 replaces a compromised pair and E5 Q7 chooses a reusable decryption key. |
| 5.6.D | Q57 select utility and baseline target | E3 Q38 selects an existing output by Zsh flag and path. E1 Q60, E2 Q46 and E5 Q43 interpret existing digest comparisons. |
| 5.6.E | Q16 infer a browser threat from an AI alert | Other forms use size, query syntax, path evidence or cookie limits. E5 A requires multiple rejected-query markers. |

I checked the matrix against each device, source sequence, part records and Write response. L, T and M mean log, table and mixed. Each slash-separated group names the source numbers used for one part in A–E order.

| Exam | Device | Sources and mapping | Split | Password incident and second attack | Firewall fault | Permission task and model |
|---|---|---|---|---|---|---|
| 1 | Station print server | LTT LTL · 12/12/25/234/26 | 22334 | Tailored list online, ransomware | Shadowed deny | Remove other write · `chmod o-w release.csv` |
| 2 | Sensor gateway | MLT LTT · 12/13/45/1/16 | 22334 | Credential stuffing, jamming | Source range too broad | Retain group read · `chmod 640 calibration.csv` |
| 3 | Render workstation | TTL LTL · 13/4/13/12/156 | 22334 | Password spraying, Trojan | Direction reversed | Grant owner execute · `chmod u+x render.sh` |
| 4 | Field survey laptop | LTT TLT · 12/4/3/3/56 | 34223 | Offline dictionary, evil twin | Wrong service port | Owner-only key · `chmod 600 survey.key` |
| 5 | Stockroom database host | TLT TTL · 12/3/156/14/14 | 43232 | Precomputed table, query injection | Missing allow | Add group write · `chmod 660 orders.csv` |

The shared initial splits are planned. The fourth and fifth differ in split and mapping. With E4 in the fourth position, word totals were 5,956 / 6,064 / 6,123 / 6,467 / 6,637, averaging 6,249.4. E4 is about 3.48% above that mean. Difficulty means were 1.9833 / 2 / 1.9833 / 2.0167 / 2.0167 against 2.0. E4's key grid differs from E1, E2, E3 and E5 in 44, 44, 44 and 51 places. Shared-set positions differ on every form. Across 300 MCQs all 79 objectives occur at least twice and 298 distinct EKs are tagged. I found no cross-form reuse of the distinctive device, source trick, setting or permission task. These are affected-cell checks, without a full 79-row batch adjudication.

### Other findings, evidence and limitations

The prior C9 evidence gap is closed. I used the supplied clean-run records for the root commands and offline print environment, then independently ran the read-only checks and rebuilt into the permitted staging directory. I verified the hashes in `build-evidence.json` for the make, guard and offline logs. The separate exam, pilot and fixture transcripts are supplied evidence. My checks did not rerun setup, the entire test suite, the release rehearsal or the typesetter.

| Evidence | What it establishes |
|---|---|
| `guard.log`, `make.log`, `build-evidence.json` | Locked setup and guard passed. Ruff passed. Tests reported 4,745 passed and 27 skipped. The registered checks include registry, safety, style, duplicates, framework, blueprint, FRQ and the preexisting council check, which passed for five ledgers. A repository guard cannot certify a session's reading history. |
| `pilot.log` | The root pilot compiler and check for exam-1 both succeeded. The fresh A4 render and the separate check, including the page inventory, each report zero failures. This is the specific evidence previously missing. |
| `fixture.log` | The fixture release build and check both report 173 archive members, 172 manifest entries, 35 exam PDFs, 136 study PDFs, a combined key and no desktop files. This is a rehearsal. |
| `exam.log` | Exam 4 validation, verification, complete conformance, complete keys, compilation and check, and README statistics succeeded. The supplied refresh and seven README tests passed with no diff. The separate single-form run omits the reading mean. I covered it with all five forms. |
| `offline.log`, qualification and render records | The exam-4 A4 render and check passed. All 42 recorded checks passed. I verified the qualification manifest hash, exact 77-file set of seven PDFs, 68 images and two JSON records, and every file's digest against the supplied output and the frozen build. All seven bundle PDFs match. I compared the separate renderer and compiler key CSVs directly. |
| Local `gates.log`, `check.log`, `recheck.log` | Validation, explicit exam verification (11 computed, 49 conceptual), FRQ check (3 computed, 11 judgment), all-form FRQ gate, framework, blueprint, all-five complete conformance and key checks, registry, safety, style, README recount, fresh compile and compile check passed. The only three option-length warnings belong to the fx-verify fixture. Package, hashes, alignment and key are byte-identical to the supplied build. The new duplicate and leak reports were read in full. |
| Supplied status, next and reconciled scope | The current Astra deficit before R2 is 13 items and ten findings. Prior C9 and Overall were unset. The supplied next scope and my independent comparison agree on 19 images and zero removals. No later-stage review material was used. |

I checked the complete generated statistics block, including every topic and skill count and all three hashes, against the exam README. The root recount gives five guides, 85 topic items, 24 topic plus 100 generated worksheets, 300 MCQs, five FRQs, five manifests and zero catalogue releases. The authoritative assembly is the frozen revision. No source refresh was performed in it.

The six fictional organizations, roles, host, account and file names fit the exam-4 registry. Addresses stay within 10.54.0.0/16, 172.23.0.0/16 and 203.0.113.128/27. I found no live credentials or targets, working attack payloads or inappropriate depth. The questions use inert defensive evidence. The examples, diagrams and wording appear original within the permitted comparison set. I recursively inspected the keys of both student section objects. The separate answers object contains alignment, explanations, keys and scoring. The student sections contain none of those fields or the production annotations. I found no additional C9 defect.

## Ledger entry

The bare P36 round below is also supplied in `round.yaml`. Its report path is the requested repository destination for later integration. I validated it together with the round embedded in the allowed Astra R1 report in memory against the ledger schema. The current-build evaluator finds 61 covered items, no missing hashes or whole-exam criteria, no unset scores and only astra-r2-01 unresolved. I checked the report reference using the actual staged file in an in-memory copy. The supplied council check predates this proposal. I did not read or change a ledger, place a report in the destination tree or run a repository-wide council check against an uninstalled round.

```yaml
stage: astra
reviewer_model: gpt-6.3-astra
date: '2026-12-19'
exam_hash: 83dd1030cf70b68e860a65ffdb65709256dd0f339685c1de8d72ebc533d45c86
scores:
  "1": 100
  "2": 100
  "3": 99
  "4": 100
  "5": 100
  "6": 100
  "7": 100
  "8": 100
  "9": 100
  overall: 99
covered_items:
- id: exam-4-q14
  hash: 3e28e37a41f17919f1146ae0d21885ed3f14c9ca6b5aa3a2491c4f27c9f7e97b
  full_solve: true
- id: exam-4-q16
  hash: 876ade5a1d370dbe07f3385b8f9edbb176e1bd540837a0d106ae156f7928d07f
  full_solve: true
- id: exam-4-q17
  hash: c1599afda7401410ef25c0f5302482ce2954bc82360a1811565a037e832b28a3
  full_solve: true
- id: exam-4-q22
  hash: e8a598b5bd02a783394f4e2e516a1420a91f2af256a6e2b5c1c4c6c2c20a9e89
  full_solve: true
- id: exam-4-q29
  hash: 32b5de1ece33aea85e2dbe85bd3fa3f14775b930f377410c66ed7cff1451a049
  full_solve: true
- id: exam-4-q32
  hash: f98d54c74e9eafc93594dad08952633734f0f635992adf6ec3d332241b300476
  full_solve: true
- id: exam-4-q37
  hash: 8fa25ac8ef4d6640b32f3e78364e5a23dbeb19812c5c372d5a13f2a240af3cb3
  full_solve: true
- id: exam-4-q42
  hash: 32731cc46cdb794f7ddf44c4c30ffa001582d1cce57596d08d42c67d76961c3e
  full_solve: true
- id: exam-4-q54
  hash: 5202b1c9e4c49e5bd29a8e6ac57197d7ed31e576f32deb6f981939b3e86c29fa
  full_solve: true
- id: exam-4-q55
  hash: 396f6f51c0c02d38cea1d2f6f5d65c158db8cb9be508bdd8808e1bc3421fee94
  full_solve: true
- id: exam-4-q57
  hash: f25b385f133b9aa69eda365b95da7737cf57a807ed9667a1e8a17191636f1002
  full_solve: true
- id: exam-4-q58
  hash: 2f2e1023f0961072f3dbdca6399d481de610e6d5ab616c79c67c7c3550f2e9b1
  full_solve: true
- id: frq
  hash: 7fc91b8c15c007df84e46e7274bd367ae2ac9f4bea0229145e1a740bb108be8a
  full_solve: true
findings:
- id: astra-r1-01
  status: fixed
  item: exam-4-q37
  criterion: "1"
  summary: Four different SSH worker IDs now correspond to the four peer ports.
- id: astra-r1-02
  status: fixed
  item: exam-4-q17
  criterion: "2"
  summary: Both delivery modes must now be distinguished to count exposures.
- id: astra-r1-03
  status: fixed
  item: exam-4-q54
  criterion: "2"
  summary: The question requires the distinguishing reason for retirement.
- id: astra-r1-04
  status: fixed
  item: exam-4-q55
  criterion: "2"
  summary: The student must distinguish a retained paper copy and edit logs from full retrieval tracking.
- id: astra-r1-05
  status: fixed
  item: exam-4-q32
  criterion: "2"
  summary: Both independent captions spell out media access control.
- id: astra-r1-06
  status: fixed
  item: exam-4-q42
  criterion: "3"
  summary: The new option tests confusion between firmware and local account passwords.
- id: astra-r1-07
  status: fixed
  item: exam-4-q57
  criterion: "3"
  summary: The option C annotation now explains the baseline file mismatch.
- id: astra-r1-08
  status: fixed
  item: exam-4-q22
  criterion: "4"
  summary: Q22 no longer discloses the file pattern tested in Q29.
- id: astra-r1-09
  status: fixed
  item: frq
  criterion: "6"
  summary: The E(i) evidence list now includes S6 row 7.
- id: astra-r1-10
  status: fixed
  item: exam-4
  criterion: "7"
  summary: The two topics now use five Bs in eight positions and the former six-item run is gone.
- id: astra-r2-01
  status: open
  item: exam-4-q54
  criterion: "3"
  summary: Option A evidence generalizes from some inputs sharing a digest to every digest being shared.
report: reviews/exam-4/astra-r2.md
pages:
- document: section-i.pdf
  page: 1
  sha256: cd3345a394f2188c9bec28dba4e5e530365b609b01681c9dddf034cb3255ded6
- document: section-i.pdf
  page: 2
  sha256: 6cf97ddcdd43411365e8aae8b1d40164cf5047af0f67da088421da68cea6098e
- document: section-i.pdf
  page: 3
  sha256: 1296a73f6e00fb6c530d55a592b1d89931794302e5cb0c732fd091da472494c2
- document: section-i.pdf
  page: 4
  sha256: 64d28b5cebca8050bc6471fc0d8f34a6fab0eccb9675cf14ac88103503647aac
- document: section-i.pdf
  page: 5
  sha256: a75dabc20e62692ed699bdeab1b6703d80ef8121500226e8f85d344fbcc04a41
- document: section-i.pdf
  page: 6
  sha256: ea1f768709f80dbc9bbae62556cfd6c3b198c5b0213625b1e01a795d60d96640
- document: section-i.pdf
  page: 7
  sha256: 392d6da841c58c81c57d62c0bbeafc1d0503d9355ffca9e18be44b15b41597b3
- document: section-i.pdf
  page: 8
  sha256: f3c8e5ca9a9962a5aa83725f03e7d7027b792545c8dd6b348590ab8977727d50
- document: section-i.pdf
  page: 9
  sha256: d8519695a49b372602ae1986ee3a72c0f4db06966f897ac215b6af2d82a39918
- document: section-i.pdf
  page: 10
  sha256: d736233614b426471f02636263190e20d34d35a4b13b40f736d6f198d40627f9
- document: section-i.pdf
  page: 11
  sha256: 0196f59bd679ff979befdbc17b14948c017800d4cd149e21c567ee96358ab5ee
- document: section-i.pdf
  page: 12
  sha256: 4862e28f2cc17f079339653308953720777d89d8847c6c8eb71fe66a9d4c5f21
- document: section-i.pdf
  page: 13
  sha256: 77a64860c68e4afb9f55db6dd9f0b0e6819a02ed54886b072392a18f920ad5d0
- document: section-i.pdf
  page: 14
  sha256: 816a31a33c5e73f165005a3e59552f748c8cc0e7da070a7c21008955aa304beb
- document: section-i.pdf
  page: 15
  sha256: 093c84598d61e1200e398fa50d750170112e14e65a50e4595f453a975aa8d84f
- document: section-i.pdf
  page: 16
  sha256: 98cf5263a62bf1eae88ed6902f1747b5802b83656a8be9f73a3673737da414a3
- document: section-i.pdf
  page: 17
  sha256: 84fd04e9f8291d5edbb0233221ad2c6e8b0f7694d35026b2ad47baf1914e19f9
- document: section-i.pdf
  page: 18
  sha256: 48646b2fa1b50a2a60b9689c49239ab5c34ec89f7caca2c9c0d5774ec0670f91
- document: section-i.pdf
  page: 19
  sha256: bd8b2d6cdc058e8e780210d15f1cfeb3155ac5ada815998870725ce56b399ded
- document: section-i.pdf
  page: 20
  sha256: 86d2809a6146ef5a6d75a8081224755d78b97a116670cd9e2281c610be33c35b
- document: section-i.pdf
  page: 21
  sha256: e56c85a58e563c88ab4c01fc1e33f0e90a1b02f0b1c9f91178ddd9c7d8d0952f
- document: section-i.pdf
  page: 22
  sha256: d564851b186850d71a1d824bf6adaf1ad33b6373ec1946209aeea1b956429fdb
- document: section-ii.pdf
  page: 1
  sha256: 45f771af7a79ff46636b14c726533ae20e36b4eac83083097373ec84b5747cd3
- document: section-ii.pdf
  page: 2
  sha256: 1b6cc3decaea88553921b969b39998a02f9063b761d970625c45440102eae9da
- document: section-ii.pdf
  page: 3
  sha256: 4ccce7f43e6777478ea2889be4f127b20a65444a4044885702b9c547648c800c
- document: section-ii.pdf
  page: 4
  sha256: ec7fd472a412ad9e7c2460f2290071012d3f4cf1e2fc6bb539ffc1e34217c7f3
- document: section-ii.pdf
  page: 5
  sha256: 4c7f71a02e731753f1c9cb49b20fa5acfc6c523ca36fe4600ce3851e5f956cf6
- document: section-ii.pdf
  page: 6
  sha256: 7cdf9d75f67e1d6799bda57d082d7f622557c8ada53122abb71fdc8ccca9d893
- document: section-ii.pdf
  page: 7
  sha256: 746725078669caebb29773bf7a103e870c18f83da5efd90c7f7d8458369dd581
- document: section-ii.pdf
  page: 8
  sha256: 2b01b352588d5a6c8dd03538ea1f848849739c0f415db3e5074bd2fc810b0d98
- document: section-ii.pdf
  page: 9
  sha256: 0fcf579077ed45aadc0c7a591da5dfd370d713fb0611d2facfce995077ad422c
- document: section-ii.pdf
  page: 10
  sha256: e740e2d64f7a15da3d39ae8bd2209dc7d378168fed595bf9ba873f688f995b20
- document: section-ii.pdf
  page: 11
  sha256: c6592ba6d3dfd015bdac4720816bc292d9f6c40044b998495b91badff5e274fc
- document: section-ii.pdf
  page: 12
  sha256: c0a2965825361af28598e984c6b95dcb20f86c4f0a90d60ae1555c94d70a1651
- document: section-ii.pdf
  page: 13
  sha256: 3db937fec458ce3e4977915659612e437cc1a40ebf39d7ca874089cd07751294
- document: section-ii.pdf
  page: 14
  sha256: 43bf10dea92753bda3771df00c12d7869bb83b17ca139c92f30a3908b33e4b87
- document: section-ii.pdf
  page: 15
  sha256: 69cb7d541af91e2190e5a4e8b55fcc639cd02ada957b1c19ace11b915d63e55c
- document: section-ii.pdf
  page: 16
  sha256: bd4b919b151f9199d19cb5834c8fdae69024dd8297265ffc6c53310f4a5853fe
- document: section-ii.pdf
  page: 17
  sha256: 58c214ae6cd3c70c74442b79da477842ed6c3079e945d9f245993bad595e1a9d
- document: section-ii.pdf
  page: 18
  sha256: 49421242e149ca5e0e5200762ad499359d052ea609c22314ba32dc9d18298f9e
- document: section-ii.pdf
  page: 19
  sha256: 4ad5ec24bc749345227f6cbb4f03cb5dfde100d43b99c79881b3930c3012c312
- document: answer-sheet.pdf
  page: 1
  sha256: 833a29b24490402228898fe736074e07088a18207ba4db8eb2c90090ce697477
- document: answer-key.pdf
  page: 1
  sha256: ec3e1128f7f97fdeccb39c6b1096d449b429fb760b606582153290ede012656a
- document: answer-key.pdf
  page: 2
  sha256: 9f45e80adc45c4d39626fb495f3fe21d74073a2d99a06564f275db10c46ffb05
- document: explanations.pdf
  page: 1
  sha256: 45494d6b1f68e4b228100438e4d7ea90ce07ebf9846ec7a9a1f94bbc7b901ff2
- document: explanations.pdf
  page: 2
  sha256: 4e95a21b8e8418a314a79f467e00a34343ca12fdaa90151946a8671478b9bf26
- document: explanations.pdf
  page: 3
  sha256: 4ed1e2b31b175b141ea9bf48578d925211f544def25724a5d37b1abefc3062db
- document: explanations.pdf
  page: 4
  sha256: 66b96879d9e33b48541590c5edad5022965c70c40afb795d251d6fa9cec35586
- document: explanations.pdf
  page: 5
  sha256: eac4ca54f7a97c97ed200a3699169503b0ddaa2b4bdb3c6a6f3a4d911afb2142
- document: explanations.pdf
  page: 6
  sha256: 976fb1e0853f961f67b8bd9f3fe24a376b78e259324d327ba2cc826bfa4a04da
- document: explanations.pdf
  page: 7
  sha256: 22b718baa9b702ee2a4a369c1967c4de47d75a840ff80ab7ab7b70d89e3885bd
- document: explanations.pdf
  page: 8
  sha256: 4a09e5bc58fff199e2b1c4efa1e6efd351c853fa70efcd937b20c3e1f53b9d5a
- document: explanations.pdf
  page: 9
  sha256: cfb3c311a2ac13d2937056a4069a5306dd013f6a74dcb42c494cfe9675c6bfa2
- document: explanations.pdf
  page: 10
  sha256: 2b6c3abc675c80671945dc1762d617ac2eb659459a12639ebd3c954b074bcd20
- document: explanations.pdf
  page: 11
  sha256: 45a58e506a9ec16d0c869c5027ea3e7735604fd77c0c9ba374088a2ad8406507
- document: explanations.pdf
  page: 12
  sha256: a3f20b32b467c6ed4f839e395cea0701a836bd72d46d217632c7cff90f8ba9c5
- document: explanations.pdf
  page: 13
  sha256: 6fa174041bdce6ce25ee9e75e1e776a64eaff05237774a89bccd0a0988d38b77
- document: explanations.pdf
  page: 14
  sha256: 96d57859f5fd08f4ee6640a4d5aa33f31b69d0e37f052045518711e447575eeb
- document: explanations.pdf
  page: 15
  sha256: 4fdcfc556411735dd6651de66f99617a07b742040b0a053dc93e351b7d918129
- document: explanations.pdf
  page: 16
  sha256: ad322397fbef72d5985d7bd23718baee19e43e9efd15f6db16c73b1eaa7a10ea
- document: scoring-guidelines.pdf
  page: 1
  sha256: 6849f80612be441e730e75edd806d9b0dca31d6597d21832567d4b1ae4f67ecd
- document: scoring-guidelines.pdf
  page: 2
  sha256: 51af39b52e7077c5e8ee48bb2ea209d0bd2b46044599b7e20a4f049d49be99f0
- document: scoring-guidelines.pdf
  page: 3
  sha256: a197603d7def9463d77652415922a2c5bb46ae1268699e4e900c2c2963d2d8c3
- document: scoring-guidelines.pdf
  page: 4
  sha256: 6c83597deb151a4da5ddf875b4d96032a2f2f9c5a76b474ff93aff346e7d740f
- document: scoring-guidelines.pdf
  page: 5
  sha256: 32530deca359e32ad08bb621960fc72683ef93bdd77eab927177ae5a25164a1e
- document: scoring-guidelines.pdf
  page: 6
  sha256: fe91bf0c23e389a031d2cffed22a04ace15e8e6576b8f142e2bb36d4a8dffe30
- document: scoring-guidelines.pdf
  page: 7
  sha256: aef318743bcff785210626866b549c9d0e3d111524da655dcb28564325e1b0a3
- document: score-worksheet.pdf
  page: 1
  sha256: fd5be93e100aec7afd8a8c4408f5c0db3057b66a8ade03d9ea419e4ae32e50d5
```
