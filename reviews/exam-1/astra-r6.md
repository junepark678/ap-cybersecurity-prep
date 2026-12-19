# Header

**Exam 1 · Astra · Round 6 · 2026-12-19**
Reviewer model `gpt-6.3-astra` · ROOM-CLEAN · **Changed scope** under P29–P36

| Identity | Value |
|---|---|
| Commit | `8f33d1fd032034c6744bd91c2b3da184915d33fa` |
| `exam_hash` | `930963ce30dd143157b24cf3ba621ce50b25de7b04de207e02f2ec88ef916487` |
| `frq_hash` | `26c800dfb9b3488c2f935f19d65979b2c211872872ad38fdb5eb4e164d0efe85` |
| `manifest_hash` | `2ecb5061eed7458fdf9e58bece2204136028d5c2815ce51bac626ecf3a8449c7` |
| Changed item | `frq`, all parts A(i)–E(iv) |
| Changed pages | `section-ii.pdf` 6–7 and `scoring-guidelines.pdf` 1. No pages removed. |
| Carried forward | Astra's 60 full solves for `exam-1-q01` through `exam-1-q60` and 62 unchanged page inspections |
| Whole form | C5, C7 and C9 rescored. C1–C4 and C6 reviewed for the changed FRQ, C8 for the three changed pages. |

**Disposition.** Astra approves this exam hash and page inventory. The supplied round 5 status and verified scope identify no unresolved finding to revisit under P30. No other stage's solutions, reports or scores entered this judgment.

# Solve table

I worked from the Astra Section II booklet alone. I recorded my complete response and tentative binary scores before opening the sealed documents, records, blueprints or verification results. The supplied blank table listed the whole form. I retained just the scoped row in the saved table. There was no tie or missing evidence.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| II | frq | `26c800dfb9b3` | A–E, 14/14 | 14/14 under the guidelines | yes | agree | — |

The left score is the blind estimate. The right score applies the printed practice guidelines to that same text. Each subpart below has a full solve, an `agree` verdict and no finding.

| Part | Before | After | Decisive evidence or scoring test |
|---|---:|---:|---|
| A | 2/2 | 2/2 | Testing method and list attribution |
| A(i) | 1/1 | 1/1 | S1 6–10 and S2 2 connect repeated failures on one account to live submissions. |
| A(ii) | 1/1 | 1/1 | S1 6–10 and S2 1–2 tie the second list and personal details to ipike and 864. |
| B | 2/2 | 2/2 | Temporary restriction and complementary safeguards |
| B(i) | 1/1 | 1/1 | S2 4 forces a pause and reduces checks per unit time. |
| B(ii) | 1/1 | 1/1 | S1 6–10 and S2 3–4 support a third-failure lock before the fourth check, plus possession. |
| C | 3/3 | 3/3 | File access, impact and repair |
| C(i) | 1/1 | 1/1 | S5 1–3 leave one final-triplet write bit, on row 2. |
| C(ii) | 1/1 | 1/1 | S2 5 and S5 2 support preventing unauthorized reordering while keeping read access. |
| C(iii) | 1/1 | 1/1 | S2 5 and S5 2 require 664 on release.csv alone. |
| D | 3/3 | 3/3 | Original rule order, correction and independent test |
| D(i) | 1/1 | 1/1 | S3 1–4 and S4 4 give matches 20, 30 and 40. Rule 20 permits first. |
| D(ii) | 1/1 | 1/1 | S2 6 and S3 1–4 support narrowing Rule 20 to the desk while retaining 10 and both denials. |
| D(iii) | 1/1 | 1/1 | S2 6, S3 1–4 and S4 7–8 give a new deciding rule for UDP, unchanged TCP priority and unchanged outcomes. |
| E | 4/4 | 4/4 | Incident evidence, monitoring and containment |
| E(i) | 1/1 | 1/1 | S6 5, 7–8 establish unexpected encryption and a demand for payment for the key. |
| E(ii) | 1/1 | 1/1 | S6 3, 5, 7–8 give 24 then 36 new losses and a three-second delay. |
| E(iii) | 1/1 | 1/1 | S2 7–10 and S6 3–5, 7, 10 support an approved-copy check for restricted jobs at two hours out of three. |
| E(iv) | 1/1 | 1/1 | S6 9 identifies the pending isolation of the retained copy. |
| **Total** | **14/14** | **14/14** | **14 independent binary decisions** |

## Frozen response

| Artifact | SHA-256 at freeze |
|---|---|
| `blind-response.md` | `3290e37a5387ac918f1f944efef0ab4bd2ce6358e3f97c2cbd73cfb268ccecbd` |
| `solve-table.yaml` | `b78293fd328979b4419653383bc1daf13bacac7c49109f90ec86537b931dada0` |

**A(i)** The guesses were tested online. In S1 lines 6–10 the live release service records five consecutive failed checks for ipike from 10.51.6.52 in connection 864 at two-second intervals from 06:40:01 through 06:40:09. S2 row 2 matches the program's submissions to that account and those times and confirms it submitted entries to the service for checking. Line 11 closes the connection without a session.

**A(ii)** Investigators linked the second list to ipike (Inez Pike) on release[864], the failure sequence at S1 lines 6–10. It combined family names and anniversaries personal to Pike (S2 rows 1–2). Only the second list has confirmed use in those submissions.

**B(i)** With S2 rows 3–4 the current immediate retries would stop for five minutes as soon as the same account accumulated four failures within 60 seconds across its connections. In this burst that would happen at 06:40:07, so the 06:40:09 retry would get no check. Each such pause removes many opportunities to test guesses, lowering the number that could be checked in a fixed time during sustained rapid failures.

**B(ii)** Keep the proposed window, account-wide counting and five-minute lock, but trigger it on the third failure. The failures at 06:40:01, :03 and :05 are within four seconds. The lock would therefore prevent the fourth check (third retry, 06:40:07), which the proposal still permits. Also require proof of possession of a registered hardware security key in addition to a correct password before the service grants access.

**C(i)** In S5 row 2, release.csv has mode `-rw-rw-rw-`. The `w` in the last `rw-` triplet gives other users write access. Neither of the other files has that bit.

**C(ii)** Currently an ordinary local user outside spoolsrv and elmops could rewrite release.csv to move a later job number to the front. Since the printer follows the saved sequence when a run is released, this could change the printing order. Removing write access for others leaves them able to read the order while restricting edits to the owner and group. That preserves control of the queue order under S2 row 5 without changing the jobs.

**C(iii)** `chmod 664 release.csv`

**D(i)** Yes. S4 line 4 shows inbound TCP from 10.51.6.49 to 10.51.6.10 on destination port 631. S3 Rule 10 requires .17. Rules 20 (all sources, TCP 631), 30 (.49, TCP 631) and 40 (all inbound to the server) all match. Rule 20 comes first and allows it, exactly as logged, despite the later denials.

**D(ii)** Leave Rule 10 in place. In Rule 20 replace the source ALL with 10.51.6.52, keeping Allow, inbound, 10.51.6.10, TCP and port 631. Keep Rules 30 then 40 below it unchanged. The printer .17 and desk .52 get TCP 631 under 10 and 20 respectively. Rule 30 denies .49 on that service. Rule 40 denies every other unauthorized source there and all other inbound ports and protocols, including UDP 631 from the printer.

**D(iii)** Test the original rules plus the inserted deny. For .17 at 06:41:08 (S4 line 7), UDP 631 misses TCP-only Rule 10, so the inserted rule denies it before Rule 20. It remains blocked, previously by Rule 40. For .17 at 06:41:12 (line 8), TCP 631 matches Rule 10 first, so it still passes and never reaches the inserted rule.

**E(i)** Ransomware. After the unexpected encryption, the notice at S6 line 8 demands payment in exchange for the key to unlock the ticket files.

**E(ii)** All 60 waiting jobs were readable at 06:43:00. At 06:43:10, 24 were newly encrypted. At 06:43:18, 36 more were encrypted, leaving all 60 unreadable. The notice appeared at 06:43:21, three seconds after the second report (S6 lines 3, 5, 7–8).

**E(iii)** Monitor the ticket jobs first with the local comparison tool. Alert on any waiting job that differs from its protected approval copy or becomes unreadable before collection. Approved contents must stay fixed and corrections get new jobs. In S6 lines 5–10 the encryption made all 60 jobs unreadable and halted the run. An open record alone would miss the distinction between legitimate reading and damaging a job. These restricted jobs contain passenger identities and travel details. Even one damaged job requires checking and reissue, delaying distribution. The public fare notices change legitimately and can be restored in minutes without delaying a run. One comparison costs 2 of the 3 staff hours per week. Two local checks would cost 4 hours, and managed coverage would cost 6, both over budget (S2 rows 7–10).

**E(iv)** Quarantine seal.bin on press-elm (S6 line 9) by isolating it in restricted storage where ordinary processes cannot open or run it. This limits further damage from execution or spread while retaining the file for investigation. The signature alone does not establish which file caused the earlier damage.

# Scores

| Criterion | Score | Finding IDs |
|---|---:|---|
| 1 · Item correctness | 100 | — |
| 2 · Framework alignment and calibration | 100 | — |
| 3 · Distractor quality and answer spotting | 100 | — |
| 4 · Novelty and leakage | 100 | — |
| 5 · Whole-exam construction | 100 | — |
| 6 · FRQ and scoring guidelines | 100 | — |
| 7 · Diversity inside the exam | 100 | — |
| 8 · Presentation | 100 | — |
| 9 · Other findings | 100 | — |
| **Overall** | **100** | **Minimum of C1–C9** |

# Findings

None. No open or disputed finding came forward, no status changed and no deduction applies.

## Objections tested

- **Would A(i) charge the same mistake as A(ii)?** I tested the two directions separately against Section II pp. 6–7, guidelines p. 1 and both A records. A student who shows the account pattern and live list submissions but misidentifies the list earns 1/0. A student who calls the activity offline but identifies the linked list, account, process and personal detail earns 0/1. A correct label with only failure counts still misses the requested finding. The revised prompts and scorer notes support all three decisions under rules 4.7 and 4.10.
- **Does A(ii) give away A(i)?** The words about repeated failures point to the common incident. They do not identify where the program tested entries, establish the one-account pattern from S1 or supply the act confirmed in S2. In reverse, the method question leaves both lists, the account, the process and the personal detail open. A student can answer either prompt with the other covered. S2 confirms which entries were submitted. Finding a list at a desk would be insufficient on its own.
- **Does a four-failure limit contradict the fifth log entry?** S2 3–4 distinguish the active policy from the proposal. Four misses through 06:40:07 would block the fifth only under the proposal. Reducing the trigger to three interrupts the 06:40:07 check before it can become a fourth failure. Merely lengthening the lock starts too late.
- **Does D(iii)'s hook establish the whole answer?** It checks the original printer TCP verdict. The printed test adds a denial after Rule 10. I separately traced both protocols through that insertion. UDP keeps its outcome but changes its deciding rule. An answer citing Rule 40 for the test fails even with both outcomes correct.
- **Could recording opens suffice for E(iii)?** The follow-up targets the observed loss of approved contents. Ordinary reads are expected and an open alone cannot distinguish them from a damaging change. The local comparison can trigger directly on such a change. The second no-credit example omits sensitivity, which the prompt expressly requires. Quarantining a flagged file in E(iv) neither establishes the cause nor repairs earlier damage.

# Coverage

## C1 and C6 · Source reconciliation and scoring

I read all six sources, the 14 printed tasks, the full FRQ record and all seven scoring pages. S1–S6 have 13, 10, 4, 10, 3 and 10 numbered rows. The 62 evidence references support the decisions in the solve table. S5 explicitly pairs its numbered file rows with listing lines. S6 4 records the ordinary fare update and helps separate that change from damaged jobs.

S4 desk connections at 06:31:11, 06:36:16, 06:40:00 and 06:41:24 precede S1's first checks by 4, 4, 1 and 4 seconds. The earlier single retry succeeds. The five failures on 864 span eight seconds and end without a session. The desk, printer and .49 remain distinct. Network admission alone establishes no sign-in or causal link to the later damage. The order saved at 06:41:40 agrees with S5's 06:41 minute. The 06:42 listing predates the fare revision. Saving an order releases nothing. All 60 jobs were waiting at 06:43:00, and the hold at 06:43:32 precedes the earliest scheduled release.

I obtained original first matches of **20, 40, 20, 20, 40, 20, 40, 10, 20, 40** for S4 1–10. All ten verdicts agree. After the proposed repair, .49 on TCP 631 reaches 30 and every remaining unauthorized case falls to 40. I replayed the ten rows and checked 36 combinations of four source classes, three protocols and three ports. On disposable files with S5's initial modes, both my numeric command and the model's symbolic command changed only release.csv from 666 to 664. The other files stayed at 664 and 640. The no-credit 644 lost group editing.

The three computed claims are C(iii), D(i) and D(iii). The eleven others require classification, locating and interpreting evidence, explanation, a chosen policy or a timeline. Neither supported FRQ hook can grade those responses. I separately checked all intervals, counts, grants, ordered matches and costs even where no hook applies. Each model earns one point. Each row below covers both positive and both negative examples in the printed order, including acceptable alternatives and the reason each near miss fails.

| Task | Two credit examples | Two no-credit examples |
|---|---|---|
| A(i) | Direct live checks plus repeated failures, or explicit online submissions plus five rejections | Infers offline from the desk location, or omits the program's submission |
| A(ii) | Family names with the second list, or anniversaries uniquely identifying it, each with ipike and 864 | Omits the personal ingredient, or chooses the common list |
| B(i) | Fewer checks per hour, or a forced wait slowing trials | Gives parameters alone, or changes password length |
| B(ii) | Five-second wait and fingerprint, or third-failure trigger and token, each applied to time | Adds another knowledge factor, or leaves the first four checks intact |
| C(i) | Last triplet or penultimate character on row 2 | File alone, or the group bit on a different file |
| C(ii) | Prevents outsiders moving a job back or swapping two positions | Generic improvement, or removes required reading |
| C(iii) | 664 or o-w on the one file | Mode alone, or 644 |
| D(i) | Names all matches by rule or row and applies first match | Omits later matches, or prefers specificity |
| D(ii) | Narrow 20 with both denials retained, or keep 10 and insert a desk permit followed by blanket denial | Moves only 30, or drops the desk permit |
| D(iii) | Explains both paths by protocol or log row | Blocks both, or leaves the UDP decision at 40 |
| E(i) | Names ransomware or describes the ransom exchange | Cites changes alone, or gives a generic scanner result |
| E(ii) | Absolute start and offsets, or seconds within the stated minute | Counts 60 new in stage two, or uses the first report as time origin |
| E(iii) | Approved-content mismatch with private travel data, or local change check with restricted tickets and reissue impact, both affordable | Exceeds three hours, or omits sensitivity |
| E(iv) | Isolation prevents ordinary launch, or retained copy is taken out of use | Renaming alone, or claims recovery |

The notes allow later points following earlier errors. In particular a bad file identification leaves the stated-policy effect and command independently scorable. D(ii) uses the policy even after a mistaken verdict, and D(iii) resets to the original table. An incorrect diagnosis need not cost timeline, monitoring or containment points. The rule and example counts are 14 earn rules, 14 no-earn rules, 28 positive examples and 28 negative examples.

## C2 · Alignment and calibration

I used the clean framework files certified in the wall log at `13f168582f370567c35e911fc40006091c6ee1d0`, the scope boundaries, format and calibration profile. No later reopening is recorded there. The ten LOs and six skills in the FRQ are the exact unions of the part tags. The matrix and Exam 1 plan agree with the record on device, source kinds and order, verbs, parts, skills, LOs, source references and fingerprints.

| Tasks | Skill and clean-index basis | Assessed action |
|---|---|---|
| A(i–ii) | 3.D · 1.2.B.1–2, 4.4.D.1 and .5 | Read the pattern and evidence of list use, then establish which personalized material was used. |
| B(i–ii) | 2.A and 2.B · 4.2.D.5, 4.2.C.1–4 and .6 | Explain the rate effect, then combine an effective earlier limit with a different factor. |
| C(i–iii) | 2.C, 2.C, 2.D · 5.2.D.2–7 | Evaluate effective rights and the impact of a change, then implement it. |
| D(i–iii) | 2.C, 2.D, 2.C · 4.3.D.1–4 | Determine the first match, document a repair and assess a separate change. |
| E(i–ii) | 3.D · 4.1.B.2 and 4.4.A.1–2, .4 | Interpret the demand and reconstruct the suspicious sequence from system events. |
| E(iii) | 3.B · 5.6.B.1–2 | Select monitoring under cost, classification and operational constraints. |
| E(iv) | 2.A · 4.3.B.1–2 | Explain the protective effect of quarantine. |

I checked the Unit 4 ambiguity about password-attack terminology. The medium is determined by actual service checks under 4.4.D. The program's use of successive list entries fits 1.2.B.2. A(i) does not require a taxonomy claim that every dictionary attempt is online, or a formal name. A(ii) separately assesses the link to personal information. S5 supplies directory reachability and the applicable permission model. The symbolic command uses the indexed ASCII syntax. No excluded directory semantics, vendor commands, investigation procedure or named-only mechanism is required. Authentication, host rules, firewall and system logs and the long listing use the planned fields and interpretable numbering. The profile is a limited calibration aid. I made no comparison to external samples.

## C3 and C4 · Answer cues and novelty

No MCQ, set or option changed. I carried the earlier Astra option judgments at matching hashes. The FRQ has no selectable distractors. I read the prompts for exposed answers, checked the grid against the plan and counted option lengths across the form. Seven keys are uniquely longest (24, 31, 40, 43, 46, 54, 56), or 11.7%. Ten more share maximum length. The key gate and ordering checks pass. No Exam 1 style warning appeared.

I read the freshly generated `dupes.md` and `leaks.md` in the isolated output directory. Across 385 items and 70 FRQ parts there were zero failing, waived or reported pairs and zero leak candidates. All 60 MCQs are marked original, and their fingerprints and calibration anchors match the slots. The clean avoid list's web server and traversal combination is absent. Here the device is a print server, the submissions use a personalized list, and a separate ticket encryption incident generates a payment demand. The permission task changes rights under a policy and the firewall task constrains an overbroad permit. Neither reduces to the avoid list's direct mode translation or rule swap.

I checked the five sets with neighboring questions covered and compared both sections including captions and figure alternatives. These were the closest in-form pairs.

- **A and B with Q3, Q5, Q8, Q10, Q24–26, Q28, Q30, Q37 and Q59.** Process notation, password choices, an operator threshold, a simulated sign-in, wireless alert scoring, copied-record exposure, unfamiliar devices, factor usability and alert scope all demand different evidence. Q30 shares the account but uses earlier dates and other devices. Q59 compares single-account and multi-account traffic on another host. It supplies neither the list link nor a judgment about the program's testing method. Q28's competing assertions do not resolve the live case. B's hypothetical protections reveal no confirmed list or process.
- **C with Q7, Q29 and Q51–53.** Effective group access, inherited grants and worker actions do not locate the final write bit in this listing. C(ii–iii) supply neither its location nor the numeric result. Reused filenames in Q6, Q7 and Q60 belong to different records, dates or systems and convey no access grant or scanner verdict for this incident.
- **D with Q13, Q32–34 and Q50.** Connection state, route filtering, a packet selection, a service addition and revoking a destination-specific outbound grant do not determine the competing matches on press-elm. D(iii)'s insertion is a separate maintenance test, and would itself block the required desk.
- **E with Q1, Q3, Q9, Q11–12, Q48, Q51–54, Q58 and Q60.** Propagation, process ancestry, linked records, event correlation, scan latency, service state, file movement, deletion, monitoring gaps and digest comparisons leave the notice, incremental losses, spending decision and retained-copy mechanism to the student. Q51–53 illustrate a content warning but provide no priority, cost or sensitivity rationale. The publication of scoring explanations after the sitting supplies no booklet cue.

### Affected comparisons across forms

I checked the actual prompts for the ten touched LO rows across the five forms, including absences, and compared the FRQ matrix with the records. These are changed-scope comparisons under P31. No batch score is claimed.

| LO | Closest other work and distinguishing evidence |
|---|---|
| 1.2.B | Exam 2 Q3 asks why a date substitution changes predictability. Exam 4 Q8 infers a likely research source from nicknames. Exam 1 links actual submissions, a specific failed connection and one of two recovered lists. |
| 4.4.D | Exam 3 Q25 infers a possibility from a single log without confirmation of a program. Exam 1 requires corroboration of live submission. Exam 2 C uses exposed credentials, Exam 3 B tests many accounts, Exam 4 B uses a separate copy and absence of live attempts, and Exam 5 B uses prior records and reset scope. |
| 4.2.C | Exam 2 Q30 chooses a factor pair and C(iii) evaluates the sufficiency of leaked information. Exam 5 Q15 applies a location condition. Here the second factor must accompany an earlier interruption shown by time. |
| 4.2.D | The other forms use history, composition, expiry, minimum length or reset policy. Here the account-wide trigger and retry timing control the result. |
| 5.2.D | The other changes set a calibration file to 640, add owner execution, restrict a key file to 600 or add group writing. This task preserves group editing and all reading while removing outsider writing. |
| 4.3.D | Exam 2 B(ii) also narrows a source, but must preserve a whole approved range through one rule. Exam 1 has two individually permitted clients, a shadowed denial and an independent two-protocol test. The other forms address direction, service port or a missing exception. |
| 4.1.B | Exam 3 Q53 compares two programs including a date trigger. Here the student has to supply the support for one classification from the new notice in the incident log. Other tasks use propagation, memory behavior or deceptive delivery. |
| 4.4.A | Exam 3 C(ii) traces a surviving process and Exam 5 Q40 distinguishes requests from transfers. Here the challenge is incremental damage and elapsed time amid routine activity. |
| 5.6.B | Exam 4 Q12 ranks equal-cost targets and Exam 5 Q55 compares plans for required coverage. Here evidence of actual damage, restricted data, a trigger and staff hours jointly determine the choice. |
| 4.3.B | Exam 3 Q22 pairs immediate containment with later removal and Exam 4 Q29 identifies a detection signal. Here the student must explain protection while keeping the flagged copy. |

The other device types are an orchard gateway, a render workstation, a field laptop and a stockroom host. Their second incidents involve jamming, a trojan, an imitation access point and query injection. The five device, password variant, second attack, firewall failure and permission tasks remain distinct. Exams 2 and 3 share the planned split. Exams 4 and 5 use 3/4/2/2/3 and 4/3/2/3/2 with distinct source mappings. The repeated command name is expected under P21.

## C5 and C7 · Construction and diversity

I read the whole form and reconciled the manifest, blueprint, compiled key, student directions, answer sheet, key, explanations and worksheet. Section I has 60 four-option questions in 80 minutes. The break is 10 minutes and Section II has one 50-minute task. The worksheet weights 60 and 14 raw points at 70% and 30%. The endpoints give 0% and 100%. Its middle example gives 2623/42 percent, or 62.45% rounded once. No official cut scores are claimed.

| Check | Recount and judgment |
|---|---|
| Coverage | Units 6/10/14/14/16. All 24 topics occur 1–5 times. Skills 18/24/18 give 30%/40%/30%, with letters A–D at 6/5/3/4, 7/6/6/5 and 5/4/4/5. The four AI-output reviews are Q21, Q26, Q39 and Q59. |
| Stimuli | 13 logs, 10 configurations or tables, 8 messages or documents, 5 command outputs, 4 figures and 20 stem-only items. Shared items account for 16 of 60. |
| Demand | 16 easy, 29 medium and 15 hard. First eight medium. Hard counts by quarter 3/3/5/4. Twenty items flag judgment. Application is frequent, consistent with the thin calibration profile. |
| Time and load | 5,956 words including shared exhibits once. Stems and choices total 3,982, averaging 66.37. Quarter estimates 986/957/1,039/1,021 seconds total 4,003, leaving 797 seconds for navigation and review. The 318-word wireless set includes a log and table with 100 words of prose. |
| Keys | Printed key, question records, plan, compiled answers, CSV and explanation headers agree. Each letter appears 15 times. Maximum run two. Distances from forms 2–5 are 46/47/44/46. No prohibited period or uniform set. |
| Batch context | Mean load 5,984 words, a difference of 28 for Exam 1. Difficulty index 1.983 against a mean of 2.000. Set placements differ across all five forms. |

The Section II source order is log, table, table, log, table, log. A uses S1/S2, B S2 then S1/S2, C S5 then S2/S5 twice, D S3/S4 then S2/S3 then S2/S3/S4, and E S6 except for S2/S6 in E(iii). Three Determine, three Identify, four Explain, three Describe and one Write prompt account for all 14 points. The source and prompt counts are about 1,287 and 504 words respectively. A plausible 50-minute allocation allows 12 minutes to read and mark sources, 6/5/6/8/10 minutes for A–E and 3 minutes to check. The brief credit examples demonstrate how to write less than my evidentiary response. These are estimates without student trials. The 2/2/3/3/4 split is the R3 assumption. Unit mix, skill split, sets, stimulus mix, difficulty, grid and pacing targets are R6 design assumptions.

I grouped the MCQs by LO, task shape, evidence kind, direction, scenario and misconception, then compared the decisions behind the labels. Across 59 LOs the only repeat is 4.4.A. Q3 traces a parent process backward from a log and Q48 locates a prohibited running service in status output. The 12 task shapes and 12 evidence kinds vary across all four directions. Of 49 scenario identifiers only the five sets recur. The 180 distinct misconception tags include related errors, such as relying on a raw count in Q24 and on an absolute duration in Q35. Their denominators and door-specific reference intervals require different judgments. No stable content-to-key shortcut appeared. Even the seven choices tagged `choose`, four of them D, mix equipment, credentials, network design and access constraints.

| Set | Keys | Work that remains independently answerable |
|---|---|---|
| 15–17 | BCD | Fear of loss, a separate authority claim and a callback check |
| 24–26 | DCD | Compare zone loss proportions, trace affected links and count missed alerts |
| 32–34 | ABD | Find an unfiltered route, test an outbound packet and add an inbound service |
| 40–43 | CAAD | Assess physical disclosure, select controls, reconstruct intervention and bound session access |
| 51–53 | CDB | Use the exposed-shift denominator, attribute a move and predict two monitors' outputs |

## C8 · Page inventory and visual inspection

All seven bundle PDFs matched the qualified files byte for byte. I read all the page text, including all 60 explanations and option rationales. I independently reproduced all 65 page digests from the layout text and checked the 65 separate PNG file digests against the qualified checksum list. Page hashes in the round are the renderer's text digests. I opened the three scoped 150 dpi images at their native size and carried the other visual inspections under P33–P34.

| Document | Read | Images newly inspected | Visual coverage carried |
|---|---|---|---|
| Section I | 1–20 | — | 1–20 |
| Section II | 1–19 | 6–7 | 1–5, 8–19 |
| Answer sheet | 1 | — | 1 |
| Answer key | 1–2 | — | 1–2 |
| Explanations | 1–15 | — | 1–15 |
| Scoring guidelines | 1–7 | 1 | 2–7 |
| Score worksheet | 1 | — | 1 |

Section II pp. 6–7 show the correct A(i) and A(ii) headings, one-point labels, verbs, complete three-line prompts, S1/S2 references and generous ruled space above the footer. Guidelines p. 1 fits both rubrics, models, examples, evidence and independence notes above the footer. The second point starts below a clear divider. I found no clipped lines, missing identifiers, collisions or displaced page breaks. The three pages introduce no new figures or alternate-text requirements. No pages were removed.

## C9 · Reproduction and boundaries

I used the frozen tree's Python 3.12.13 environment with temporary files and generated outputs under `build/astra-r6/`. I verified the brief, compiled inventory, build commit, offline log and output manifest against the supplied scope or evidence. I independently recomputed the canonical FRQ, manifest and exam hashes, checked all 61 item identities against the bundle and loaded the build through the council build reader. The new compilation matched the frozen package and hashes. The score data are confined to the answers branch. Removing it leaves a valid questions-only package. The introductory tasks use fictional registered settings, private or documentation addresses, inert records and authorized protective changes. I saw no production language in student explanations, exposed solutions in the sitting materials or indication of copied content within the permitted sources.

| Evidence | Result |
|---|---|
| Direct checks in the frozen source | `validate` passed. `verify exams/exam-1` passed with 22 script-verified and 38 conceptual items. `frq check` returned 3 computed and 11 judgment-only. `frq gate` passed all five drafts and fixtures. |
| Plan and key checks | `blueprint check` passed all five. Complete conformance and keys passed for Exam 1 and for all five together, including the cross-form checks omitted in a one-form run. |
| Registry and lint | `registry check`, `lint safety`, `lint style` and `dupes` passed. Four length warnings concern Exam 3 Q48 and the verification fixture Q2, Q8 and Q9. |
| Compilation and counts | Fresh `compile` with an isolated output, its `--check` and the default build's `--check` passed. The exam README script and its exact statistics assertion passed, including all topic, skill and hash rows. The root inventory check matched 5 guides, 85 topic drills, 24 + 100 worksheets, 300 MCQs, 5 FRQs, 1 print manifest and 0 releases. |
| Same-commit clean-source evidence | The supplied `build-evidence.json` records the separate locked sync and guard, `make setup && make check`, 4,425 passes, 24 skips and registered gates including council check. I did not repeat guard on generated output. |
| Qualified ENV-PDF | `offline.log` records rendering and checking all seven A4 documents. The render report has 42 checks and zero failures. My read-only `render --check` passed 36 checks including the page inventory. I verified all 74 checksum entries. |

The scope file's SHA-256 is `bf5a99b85dbfdd68f9ae2039b70dd48c137540d1702d01b09d4d9a6b0aabbd8b`. The compiled `hashes.json` digest is `6d52eddffb4b7931bb3dc1db05ce4200ca82d62283ea399f32e8fd9e5a4326f2`. The qualified `SHA256SUMS` digest is `2c6cf6553033e0fef43b80b31fe9c67bc4280cda75b11c9dfa672b8fca8814c8`. The offline log digest is `c195aad8db954e4dedf9e38825f44749dee3f2316afdac58c58c0c48b25b19aa`.

I used the supplied clean-source test evidence and qualified render for their respective environments. The separate fixture release rehearsal and desktop installation guidance do not build or evaluate this pilot. I did not run those workflows, access external materials, inspect earlier reviews, re-solve unchanged MCQs, redo unchanged visual inspections or conduct a comparison audit. The verified scope supplies the carried coverage. This review does not certify any later stage or a release.

# Ledger entry

The following is the single round from `round.yaml`. I validated it in memory against the exam ledger schema and the frozen build, including the single new solve, all scores and the complete page inventory. The report target is the intended repository path. I left the ledger untouched. Live path, history, combined coverage and post-insertion council checks belong to integration and were outside this isolated review.

```yaml
stage: astra
reviewer_model: gpt-6.3-astra
date: "2026-12-19"
exam_hash: 930963ce30dd143157b24cf3ba621ce50b25de7b04de207e02f2ec88ef916487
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
  - {id: frq, hash: 26c800dfb9b3488c2f935f19d65979b2c211872872ad38fdb5eb4e164d0efe85, full_solve: true}
findings: []
report: reviews/exam-1/astra-r6.md
pages:
  - {document: section-i.pdf, page: 1, sha256: a9e262522d8bad577704d9c3788a1c56b2f18e5c49803508e34418645b450393}
  - {document: section-i.pdf, page: 2, sha256: 55fc2308241692c80c14a9728bb3f5652f6c0d7ff633d2eb8a5977b6ac7e5c20}
  - {document: section-i.pdf, page: 3, sha256: c6aed6b24a29b434fd921536f84fe3b723c7d33e9c94d8821cb89d35a09d7df3}
  - {document: section-i.pdf, page: 4, sha256: f7c157b1ea70eabfe18036d5569ffdbab3942e6597a34b452e00563918774052}
  - {document: section-i.pdf, page: 5, sha256: fc33178efeab7d75a24043ad47b74c862069f561e572846a61d4b270487a8b2c}
  - {document: section-i.pdf, page: 6, sha256: 7d6007aefc44b3068009d76475bfbe8b7e8e09718510aaea9c53cd9d41047c7d}
  - {document: section-i.pdf, page: 7, sha256: 7902069e8fe881557696f2174a772bdbd9bf0639fcd7e20637abf146a82675bc}
  - {document: section-i.pdf, page: 8, sha256: 029b08cc152dc5b33d8d9c289aa58ea985c7ca459d0cc64d3897f46b0a2c7e36}
  - {document: section-i.pdf, page: 9, sha256: edb7d98dd9189eec4b16bc2290ace6c0a675020e59608dfe2f8c3b70587c4d47}
  - {document: section-i.pdf, page: 10, sha256: f6f5a28418f001d04c28c617c26551351454e8371061f7c2facc2acd505df6d0}
  - {document: section-i.pdf, page: 11, sha256: a91c3721c8c2df815a21daecb942c5099bd580bf89c722fc43aaf47f98e42022}
  - {document: section-i.pdf, page: 12, sha256: 495db4d6685c32169ab7f257520d45072a9ac8edf9015eda0f088c0110603ff7}
  - {document: section-i.pdf, page: 13, sha256: 232b747ea01a4d2f4d429ae4bb9bda5dc01c3774225564d6125bc4a9c75b6db7}
  - {document: section-i.pdf, page: 14, sha256: b8e9bb1dd5bc8795b697217f7d7abd65b9e5ed3f5672bcd6d5860a13105c62cb}
  - {document: section-i.pdf, page: 15, sha256: 36993499536df02a5e1f47344d12034eedf590130889ebdf6f82608b49a9bb91}
  - {document: section-i.pdf, page: 16, sha256: ec84f559a350a216b90ae13ca5dfc11a7c4c89fd488b842c088e58d7d86bc4d6}
  - {document: section-i.pdf, page: 17, sha256: 022e2e686114d1a3e39fa99100c425f5ab4c1a1a61bba7b3b21acc23fad6d9a7}
  - {document: section-i.pdf, page: 18, sha256: c7c689ed8941456f053c1d95e0af8dd4a5d559ae9004466672746800bdc07893}
  - {document: section-i.pdf, page: 19, sha256: 59e580181a44bccfab535935bf91e6f6b6c1e3d83a80b1ede8e24e48c9ee01d7}
  - {document: section-i.pdf, page: 20, sha256: f525e375f996935c2937e0245ac9f8bacfd8053aa7b723e8936e68bc1ce9ba62}
  - {document: section-ii.pdf, page: 1, sha256: 15c22e444080852bff979aa4b83c94cb83fef1627b26b520a50b784b3212ab1b}
  - {document: section-ii.pdf, page: 2, sha256: cfd06800365e14c12244c1c415b8fa33a466f2ac269f5162f024895a8ca327ff}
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
  - {document: explanations.pdf, page: 6, sha256: bfc5ad7c91292c84f7a2a28c93dad09bf1977e454f65b5d5affb01c27f78c6d9}
  - {document: explanations.pdf, page: 7, sha256: ee4b807916da273032ee9505129d688b4748d9bab49f22f63862208fb075c972}
  - {document: explanations.pdf, page: 8, sha256: 419293f8de6fc883549691a2da565c941a1bc8c5ee2fc0c23e384fd922825cec}
  - {document: explanations.pdf, page: 9, sha256: 763f89cfabc95af88623672d3093d3083dfa67c5464a4c82031463ddc864db2c}
  - {document: explanations.pdf, page: 10, sha256: 68468e73d8f986a56463f4cb961bd4678ee99e44058848dd00cd8412d691aa79}
  - {document: explanations.pdf, page: 11, sha256: 266aeb0c047d2e4dae085ba0a7fd7fa799f4a1dd36aacaf82805573f320bcca4}
  - {document: explanations.pdf, page: 12, sha256: bfed7cbc8eb948e2659fe647df1eae1ff2aac6c0cc108db7029f3ed7e84d31ea}
  - {document: explanations.pdf, page: 13, sha256: 35e4574bd100520cdc99d30096d788a17c8a6526299a4353aafcd6acb09c2a00}
  - {document: explanations.pdf, page: 14, sha256: 1dc9ea0a1283b67b5fc36d181fa0e83d3103e05f3eccdfae3ad8f4e60c9c4676}
  - {document: explanations.pdf, page: 15, sha256: 0330c1bab2424d835ba2cf86d7390c4a3e7839af12d8dff9221d6d2ee5927d0e}
  - {document: scoring-guidelines.pdf, page: 1, sha256: b51b877965b03b9e2cc7b95c63c931f6278177be0874ef64e8e6a7305426c8f9}
  - {document: scoring-guidelines.pdf, page: 2, sha256: a01d0364178656b16ff8861188d89e0de251cdd5721a4b99d6a94a9a39af58d2}
  - {document: scoring-guidelines.pdf, page: 3, sha256: 2e91c3562994981da9142f636a1474dfc17ebdf4ed81b40494a27c8e72ef5b49}
  - {document: scoring-guidelines.pdf, page: 4, sha256: 0fe817111825396da3dd1b447711443724a5f5832fc4f683ab3d8924788f8707}
  - {document: scoring-guidelines.pdf, page: 5, sha256: 3c2dbe43ab3e0a7bcd6f15d6bfba0df6f801209d03cd770fde52b19d20d5dabe}
  - {document: scoring-guidelines.pdf, page: 6, sha256: ec5576b045991b09064e6e1b39fa08cd4c8bfa8710bddf7fa780a0b693c2ff28}
  - {document: scoring-guidelines.pdf, page: 7, sha256: f86faf27ffc7d425479f399822602321b9a41f21c3bd351a55048268706ea3c3}
  - {document: score-worksheet.pdf, page: 1, sha256: f45c62943a9e40830346f7cfa74416bdb038eb657fe191d079765b152ccc9650}
```
