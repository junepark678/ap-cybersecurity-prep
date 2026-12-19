# Exam 1 · Astra round 7

## Header

**Astra decision — 100 overall, no findings.** My blind response earns 14/14. This decision covers the changed Exam 1 build at the Astra stage only.

| Field | Value |
|---|---|
| Exam, stage, round | exam-1, astra, 7 |
| Reviewer model and date | gpt-6.3-astra · 2026-12-19 |
| Commit | `98bb6eaa71830a5a38755f625aadaa0e0100e628` |
| Exam hash | `a282153edfa8b46dd639c342fa850977d41bea3f59fb25bdd027e6a18dfc373d` |
| FRQ hash | `c4cf7bdc6b882497a8674d372c35067aca6f9c85ebc343302b20ed7c88b2809c` |
| Manifest hash | `2ecb5061eed7458fdf9e58bece2204136028d5c2815ce51bac626ecf3a8449c7` |
| Scope | changed · `frq` in full · `section-ii.pdf` p. 2 · no removed pages |
| Carried coverage | The supplied scope and same-stage handoff report 60 unchanged full solves, prior Astra scores of 100 and no unresolved findings. I checked all 60 current hashes against the frozen bundle. |

**ROOM-CLEAN.** I worked independently in the frozen archive and its permitted scope, rendering and build evidence. I used the review brief P1–36. I opened no live checkout, review ledger, previous report, audit, external source, scratchpad, reference capture, course description or extraction, exam application, clone or app guide. I used no delegates. I followed no source locator. No app or exam content was changed. For alignment I used only the clean index and boundaries, format and calibration certified in the wall log at `13f168582f370567c35e911fc40006091c6ee1d0`. No reopening was recorded. I treated the calibration as a small-sample estimate. This round makes no external comparison, publication or release determination.

## Solve table

I read the blind Astra Section II booklet in order, including S1–S6 and all 14 prompts. I saved the complete response, a binary estimate for every point and the single-row solve before opening the key, records, plans, verification or build logs. I made the original files read-only and checked them against the pre-key manifest. The solve table holds the complete saved answer.

| Frozen object | SHA-256 |
|---|---|
| Blind Section II PDF | `3626b74c2f086015820a38a6eaf56441150a319c4f26013cded9ddd3d34cd5c5` |
| blind-response.md | `42941f060d3a53ddb999e943d0e6031ab90f20cdf8b4ff44c0538cd073d0c560` |
| tentative.yaml | `50b1d831cd0a631edf02174ea6e8d90b7fc313a9f4eea96e9e027171169838c9` |
| solve-table.yaml | `ce59e501d3e3a3b3921e59e30e7a163db6076077c7b79c7cca8b7ece8d263fae` |
| blind.sha256 | `86bb23a43ca3224bf18a4ed6101f342a0f3f5624af83c5614bc3a96f8ab33fe6` |

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| II | frq | c4cf7bdc6b88 | Complete response below | All 14 criteria met | yes | agree | — |

| Part | Before | After | Criterion and basis for credit |
|---|---:|---:|---|
| A | 2/2 | 2/2 | Method and attribution |
| A(i) | 1/1 | 1/1 | online-dictionary-guessing · service failures plus confirmed submissions |
| A(ii) | 1/1 | 1/1 | linked-finding · second list, personal ingredients, ipike, 864 |
| B | 2/2 | 2/2 | Policy effect and stronger controls |
| B(i) | 1/1 | 1/1 | limited-trials · account-wide pause reduces trials per interval |
| B(ii) | 1/1 | 1/1 | paired-safeguards · third miss blocks the 06:40:07 retry, password plus possession |
| C | 3/3 | 3/3 | File access, consequence and edit |
| C(i) | 1/1 | 1/1 | edit-bit · final triplet write on release.csv |
| C(ii) | 1/1 | 1/1 | protect-order · outsiders lose the ability to swap jobs |
| C(iii) | 1/1 | 1/1 | restrict-queue · numeric 664 has the model command's effect |
| D | 3/3 | 3/3 | Original decision, repair and separate insertion |
| D(i) | 1/1 | 1/1 | first-match · 20, 30, 40 match in order, so ALLOW agrees |
| D(ii) | 1/1 | 1/1 | limit-source · restrict 20 to the desk with 10, 30 and 40 retained |
| D(iii) | 1/1 | 1/1 | printer-retained · TCP admitted by 10, UDP stopped by the insertion |
| E | 4/4 | 4/4 | Incident, chronology, monitoring and containment |
| E(i) | 1/1 | 1/1 | payment-demand · payment for the unlocking key identifies ransomware |
| E(ii) | 1/1 | 1/1 | change-sequence · 24 at :10, 36 more at :18, three seconds to notice |
| E(iii) | 1/1 | 1/1 | monitor-job-integrity · approved-copy mismatch, actual harm, sensitivity, run impact and 2 of 3 hours |
| E(iv) | 1/1 | 1/1 | isolate-copy · retained file unavailable for normal use |
| Total | 14/14 | 14/14 | Each model response also earns its point. |

### Frozen answer

~~~~markdown
# Independent Section II response

Exam 1, Astra round 7, 2026-12-19. I used the blind Section II booklet, pp. 1–19. Each part below is my response before consulting the key.

**A(i)** Online. In S1 lines 6–10 the live release service at press-elm rejects five password checks for ipike from the same desk at two-second intervals, then the connection closes without a session (11). S2 row 2 matches the program's submission record to the account and times and confirms it sent candidate entries to that service. The service is testing these guesses.

**A(ii)** The second list, customized for Inez Pike using family names and anniversaries (S2 rows 1–2). Investigators tied those submissions to ipike. The repeated failures are on release process 864 (S1 lines 6–10). Merely finding the common-word list would not establish its use.

**B(i)** Under S2 rows 3–4 the fourth failure on one account within 60 seconds would immediately lock that account for five minutes, counting across connections. An uninterrupted rapid string of wrong guesses would get four checks through before a pause. More rapid retries, even on a new connection, could not test further passwords during that pause. This reduces the total checked over time compared with immediate unlimited retries.

**B(ii)** Lower the trigger to three failures in 60 seconds, retaining the account-wide five-minute lock. The failures at 06:40:01, :03 and :05 would trigger it at :05, so the fourth check (third retry) at 06:40:07 would be blocked. The original proposal would allow that check before blocking the :09 attempt (S1 lines 6–10, S2 row 4). Also require proof of possession of an enrolled physical security key along with the correct password before granting a session.

**C(i)** release.csv, S5 row 2. The last triplet of `-rw-rw-rw-` is `rw-`. Its middle `w` gives write access to others.

**C(ii)** Currently a local user outside both owner and group could swap two job numbers in release.csv and change which ticket the printer would collect first after release. Removing write from others leaves that user able to read the order but unable to rewrite it. The owner and elmops retain edit rights, protecting the intended sequence from unauthorized changes (S1, S2 row 5, S5 row 2).

**C(iii)** `chmod 664 release.csv`

**D(i)** Yes. At 06:39:02 the inbound request is from 10.51.6.49 to 10.51.6.10 on TCP 631 (S4 line 4). Rule 10 requires .17, so it misses. Rules 20, 30 and 40 all match. Rule 20 allows any source for this service and wins before either the .49 denial or the general denial. Thus ALLOW matches S3 even though S2 row 6 would forbid that access.

**D(ii)** Keep Rule 10. Replace the ALL source in Rule 20 with 10.51.6.52, leaving its other fields intact. Keep Rules 30 and 40 in place. The effective order is allow .17 then allow .52, both inbound TCP to 10.51.6.10 port 631 only, deny .49 on that service, then deny all inbound to this server. The printer and desk get the service, .49 hits 30 there, all other unapproved sources hit 40 there, and 40 blocks any other port or protocol even from the two authorized hosts.

**D(iii)** Use the original table with the new denial immediately after 10. The printer .17 at 06:41:08 sends UDP to 631 (S4 line 7). Rule 10 requires TCP. The inserted denial now catches UDP before the original catchall Rule 40 would, so BLOCK is unchanged. At 06:41:12 the printer uses TCP 631 (line 8). Rule 10 permits it before the insertion, so ALLOW is unchanged as well.

**E(i)** Ransomware. The new notice demands payment for the key to unlock the encrypted ticket files (S6 line 8).

**E(ii)** All 60 jobs were readable at 06:43:00. At 06:43:10, 24 were reported unexpectedly encrypted. At 06:43:18 a further 36 were encrypted, so all 60 were unreadable. The notice at 06:43:21 came three seconds after the latter report (S6 lines 3, 5, 7–8).

**E(iii)** Monitor ticket jobs first with the local tool comparing each waiting job with its protected copy saved at approval. Alert on any difference in contents before collection. The incident encrypted all 60 waiting jobs and held up the run (S6 lines 3, 5, 7, 10). A content change would trip this check. A record of opens alone cannot distinguish damage from normal access. Jobs contain restricted passenger names and travel details, must stay fixed after approval and even one damaged job invalidates the run until checks and reissue. Public fare notices change legitimately and can be replaced in minutes without stopping a run. One local comparison check costs 2 staff hours weekly within 3 available. Two sets would take 4 and the managed alternative 6, both over budget (S2 rows 7–10).

**E(iv)** Complete the pending quarantine of seal.bin (S6 line 9) by moving it into a restricted area on press-elm and blocking ordinary access and execution there. This retains the file for examination while preventing users or programs from launching the flagged copy to cause more damage. The signature alone does not tie it to the earlier encryption.
~~~~

## Scores

| Criterion | Score | Deductions by finding |
|---|---:|---|
| 1 · Correctness | 100 | — |
| 2 · Alignment and calibration | 100 | — |
| 3 · Distractors and answer spotting | 100 | — |
| 4 · Novelty and leakage | 100 | — |
| 5 · Whole-exam construction | 100 | — |
| 6 · FRQ and scoring | 100 | — |
| 7 · Diversity within the exam | 100 | — |
| 8 · Presentation | 100 | — |
| 9 · Other findings | 100 | — |
| Overall · minimum of 1–9 | 100 | — |

## Findings

None. The verified scope lists no earlier open or disputed Astra finding. There are no status changes, answer disagreements, unplaced deductions or new findings. I tested the objections below against the current print and records.

## Coverage

### Documents and scope

| Document | Pages read in full | Presentation review this round |
|---|---|---|
| Section I | 1–20 | Unchanged |
| Section II | 1–19 | Page 2 inspected as a 150 dpi image |
| Answer sheet | 1 | Unchanged |
| Answer key | 1–2 | Unchanged |
| Explanations | 1–15 | Unchanged |
| Scoring guidelines | 1–7 | Additional image spot checks on 3 and 6 |
| Score worksheet | 1 | Unchanged |

I read the seven documents through their rendered text, including options, evidence and scoring notes, and checked the four figure descriptions. All seven PDFs are byte-identical across the bundle, compiled proof and external proof inventory. I reproduced all 65 page digests from the layout text. I used P33–34 for the unchanged visual coverage and MCQ solves. I did not perform 60 fresh blind solves or a new visual review of all unchanged pages. I reconsidered C1–4 and C6 for the full FRQ and its interactions and C5, C7 and C9 across the whole form.

### C1, C2 and C6 · Evidence, assessment and objections

I checked all 62 evidence references in the 14 subparts against the printed rows, then checked the examples, notes and models against those sources. Each prompt requests its scored behavior. Each subpart has one binary earn rule, a no-earn rule and two examples on each side. The earn rules are independent. A student can earn credit after any earlier miss by addressing the next prompt from the stated sources. The following rows record my checks of all 28 positive and 28 negative examples. Each row also identifies the action assessed for each LO under rule 4.13. Decimal suffixes on EKs refer to the indicated LO.

| Subpart and sources | Assessed action and skill | Model and scoring boundary |
|---|---|---|
| A(i) · S1 6–10, S2 2 | 4.4.D.1 and .5, 3.D. Classify service-side testing by connecting repeated rejections of one account with confirmed submissions. | Five in eight seconds fits. Direct live testing or the explicit online label with both facts earns. List location cannot establish offline use. The log by itself misses the program evidence. |
| A(ii) · S1 6–10, S2 1–2 | 1.2.B.2 requires the personal basis for the candidates actually tried. 4.4.D.1 requires tying that use to the failed account and process in the sign-in record. Together these are a 3.D attribution. | Either family names or anniversaries connects the used list to Pike. A unique description works. Naming list 2 and the identifiers alone omits that connection. The common-word list has no confirmed use. |
| B(i) · S2 4 | 4.2.D.5, 2.A. Explain how the configured failure threshold and temporary account lock restrict rapid checking. | A wait that lowers hourly checks and a pause between bursts express the same mechanism. Reciting the settings or changing password length misses it. |
| B(ii) · S1 6–10, S2 3–4 | 4.2.D.5 sets an earlier effective limit. 4.2.C.1–.4 and .6 require an independent kind of proof before access. Choosing both layers is 2.B. | A ten-second pause delays :03. Five seconds plus a fingerprint and three misses plus a token also work. A PIN duplicates knowledge. Extending the original lock keeps the same first four checks. |
| C(i) · S5 1–3 | 5.2.D.2–.4, 2.C. Evaluate actual write access for the others class in a long listing. | Row 2 and the final triplet's w, or file and penultimate character, locate the exposure. A filename alone and the group bit of fares.txt both fail. |
| C(ii) · S2 5, S5 2 | 5.2.D.1–.3, 2.C. Explain what a change to that class's rights prevents. | Moving a job ahead, moving it back or swapping two jobs each illustrates an unauthorized reorder. General reassurance and loss of visibility miss the mechanism. |
| C(iii) · S2 5, S5 2 | 5.2.D.5–.7, 2.D. Implement the exact authorized mode on a single file. | Symbolic removal and numeric 664 both work. A bare mode does nothing and 644 removes a required group right. |
| D(i) · S3 1–4, S4 4 | 4.3.D.1, .2 and .4, 2.C. Apply all fields and first-match order to the observed host verdict. | Rule numbers or rows 2–4 work with the first allow and logged agreement. Giving 20 alone omits matches. Specificity gives 30 no priority. |
| D(ii) · S2 6, S3 1–4 | 4.3.D.1–.4, 2.D. Document an ordered host policy preserving exactly the two required clients and service. | The narrowed source works with both lower denials or a final catchall after the two allows. Moving 30 leaves other unauthorized sources. Removing 20 loses the desk. |
| D(iii) · S2 6, S3 1–4, S4 7–8 | 4.3.D.2 and .4, 2.C. Re-evaluate both protocols after the stated insertion and distinguish outcome from deciding rule. | Either request order works. Denying both overlooks 10. Still assigning UDP to 40 overlooks the insertion. |
| E(i) · S6 5, 7–8 | 4.1.B.2 classifies the malware by behavior. 4.4.A.1–.2 connects the offer of a key in return for payment to the recorded file damage. This is 3.D diagnosis. | Naming or clearly describing ransom for decryption works. File changes alone and the separate scanner match lack the distinguishing demand. |
| E(ii) · S6 3, 5, 7–8 | 4.4.A.1 and .4, 3.D. Reconstruct the two waves of suspicious changes from endpoint events amid legitimate activity. | Absolute or anchored relative times work. Sixty is cumulative. Eleven seconds starts at the first report, while the prompt counts from the second. |
| E(iii) · S2 7–10, S6 3–5, 7, 10 | 5.6.B.1–.2, 3.B. Prioritize an integrity check and trigger using classification, operational value, observed damage and cost. | The short examples both include a change trigger, sensitivity, impact, incident and affordable local check. Six hours exceeds capacity. The other negative example leaves out sensitivity. |
| E(iv) · S6 9 | 4.3.B.1–.2, 2.A. Explain how isolation after a signature match reduces risk while retaining the file. | Preventing ordinary launch or removing the copy from normal use works. A warning alone cannot contain it. Quarantine cannot undo encryption. |

The 17 LO occurrences give exactly the ten declared objectives. The six distinct skills are 2.A–D, 3.B and 3.D. I checked them against the clean Unit 1, 4 and 5 objectives, skill descriptions, depth and scope boundaries. No named-only mechanism, unstated protocol detail, vendor syntax or forensic procedure is needed. The listing and command use taught Linux permissions. S1, S4 and S6 store numbered log entries with valid logical lines. S3 uses the host rule field order, S5 maps the numbered file rows to listing lines and S2 is an operating-policy table. No part needs a student to supply an actual password.

### Checks that could have changed the score

**A and B.** S4's desk admissions at 06:31:11, 06:36:16, 06:40:00 and 06:41:24 precede the first checks on processes 821, 839, 864 and 872 by 4, 4, 1 and 4 seconds respectively. Multiple checks per connection are explicit. The isolated error followed by success on 839 differs from the unsuccessful burst on 864. The fourth failure at :07 would trigger the proposed lock and :09 would be the first barred check. Its presence is consistent with S2 rows 3–4 because the proposal was pending.

I considered whether A(ii) awards 1.2.B for copying identifiers. It requires the specific input to candidate selection tied to the actual submissions, even for a response giving the correct account, process and list. A response citing Pike's anniversaries as the basis of the submitted entries shows how the guesses were tailored. The point tests that concrete link in 1.2.B.2. It does not require a broader theory of password habits. S1 alone cannot establish the selection method and S2 alone lacks the process. A wrong list can still earn A(i), and a wrong online/offline verdict can still earn A(ii). B(ii) remains scorable after a bad B(i). A change delaying the fourth attempt prevents the fourth failure at its recorded time, as the three-miss earn example confirms.

**C and D.** The other-write bit occurs only in the middle of the last triplet on S5 row 2. Each initial digit is 4 + 2. Removing that final 2 yields 664. I also ran the model and my numeric command independently on temporary files initialized to 664, 666 and 640. Both yielded 664, 664 and 640. The 644 near miss removed the group write. C(ii) can earn for the policy effect after a wrong filename in C(i), and C(iii) can earn independently of both.

From S3 the deciding rules in S4 order are 20, 40, 20, 20, 40, 20, 40, 10, 20, 40. All ten decisions hold. The .49 ALLOW agrees with the deployed table while violating S2. Passing the firewall proves neither a login nor causation. My repair passed 36 combinations of four source classes, three protocols and three ports, including representative other values. The distinct maintenance test starts from the original table. The D(iii) hook checks TCP on the original S3 only. I separately applied the insertion. TCP hits 10 before the inserted rule. UDP now hits that rule before 40. Both outcomes stand, even if D(i) or D(ii) earned zero.

**E.** S6's 06:41:40 order save fits the 06:42 listing. It releases nothing. The 06:43:06 fare revision and :14 preview concern a separate file. The 60 waiting files at :00 become unreadable in two groups eight seconds apart and before the earliest scheduled release. The payment notice at :21 precedes the separate scan at :26 and hold at :32. Neither .49 nor the pending quarantine proves cause. A wrong diagnosis leaves the timeline, monitoring and containment points available. E(ii) requires reconstructing the damage amid mixed activity, with no second charge for the attack name.

I tested an access-only alert, monitoring notices and relying on the trial. An opener identity cannot directly establish an altered job. Legitimate fare revisions replace the approved reference, and fare damage has a quick recovery path. Even a single damaged ticket invalidates a run. The trial ends before restart. One local check takes two hours, two take four and managed review takes six against three available. These facts support an immediate mismatch alert on waiting tickets without an unstated algorithm or a claim that all changes to notices are suspicious.

The three computed hooks cover C(iii), D(i) and the limited D(iii) result above. The other eleven involve evidence attribution, policy, explanation, reconstruction or selection. Neither supported FRQ recipe decides those responses. I recomputed the timing, counts and cost even for judgment-scored parts.

### C3, C4 and C7 · Distinct decisions and leakage

I read the fresh duplicate and leak reports in full. Across 385 items and 70 FRQ subparts there were zero failed, waived or reported pairs and zero leak candidates. I checked the clean avoid list separately. A station print server with personalized online guessing and ransomware differs from the excluded web-server combination. C requires a policy-preserving edit and D tests competing matches, a complete service policy and an insertion. Neither reproduces the avoided MCQ decision about translating a listing or swapping rules.

**Section I.** I grouped the 60 records by LO, task shape, evidence, direction, scenario, misconception and key. The records have 59 distinct LOs, 60 concepts, 12 task shapes, 12 evidence kinds and 49 scenarios. Only the five shared scenarios recur. Directions divide into 27 forward, 12 consequence, 4 inverse and 17 remedy. The repeated LO 4.4.A covers tracing a parent process through intervening launches in Q3 and recognizing a prohibited service state without inferring a transfer in Q48. They differ in both action and evidence. All 60 fingerprints match their plans and all 60 novelty declarations are original. The calibration anchors are 58 instances of none and two log grammar IDs.

I also compared errors behind the 180 distinct misconception tags. A raw maximum misleads in Q4, Q24 and Q35 for different reasons — fragmented lengths, the fraction of devices affected and a door-specific normal range. Q11, Q48 and Q52 respectively distinguish a request from completion, an active service from past use, and an open from a move. Q21, Q31, Q40 and Q57 vary public-edit disruption, rare expertise, exposed paper and incomplete ratings. Q54–56 are a short easy run but switch from file removal to counting to the purpose of field validation. No repeated stem sequence supplies a common answer strategy.

| Shared material | Independent decisions with neighboring items covered | Keys |
|---|---|---|
| Q15–17 callback memo | Fear of lost shifts, claimed rank, independent production of a secret | BCD |
| Q24–26 controller | Complete zone failure and uncertainty, a separate later wireless test versus cable, missed alerts under the cutoff | DCD |
| Q32–34 routes | Missing firewalls on both ends, an existing outbound permit, a new inbound service port | ABD |
| Q40–43 vault | Paper disclosure, restraints during deliveries, timing and sight line, scope of a session approval | CAAD |
| Q51–53 dye loft | Conditional frequency and batch hold, attribution of a move, repeated mismatch versus destination of a copy | CDB |

Reading the members together left each choice dependent on its own evidence. For instance, the announced test has a different place and time from the unexplained losses, and an existing mismatch cannot settle the destination check. Q21, Q26, Q39 and Q59 require reviewing specific AI outputs. A review can require correcting a rating, detecting misses, confirming a plan with testing or narrowing an alert. No single stance works across them.

The changed FRQ has no options. I rechecked its effect on answer spotting in both directions. Across the unchanged four-option items, the key is uniquely longest on 7/60 and joint or unique longest on 17/60. Fixed order appears at Q8, 16, 18, 27, 44 and 55. Easy keys have A/B/C/D counts of 6/5/2/3, medium 5/7/9/8 and hard 4/3/4/4. Four of the five topic 3.5 items have key D. Q45 has key B, and the other tasks range from fatigue to SIEM correlation, zone failure and missed alerts. I found no reliable key rule from the content.

**Cross-section objections.** I compared all 14 parts with the rest of the form, including captions and figure descriptions. These are the closest paths by which a decision might have carried across.

| FRQ | Checks on Exam 1 |
|---|---|
| A | Q30 concerns unfamiliar devices at ordinary times. Q59 evaluates a multi-account alert across two origins. Neither establishes the desk program's testing method or the personal source of its guesses. Q3's process linkage cannot supply the release process number. |
| B | Q8 selects a threshold by account class and duration. Q28 ranks harms after offline exposure. Q37 weighs recall, copying and timing among already paired checks. No item gives both an effective earlier interruption at a particular time and the additional independent factor. S2 cannot choose the scanner profile or the least copyable token. |
| C | Q7 uses group rights on other files. Q29 allocates roles. Q51 concerns a worker edit and the resulting hold. Q60 reuses a filename for a different organization's rename. None gives the queue's other-write bit or its required final mode. The later C prompts specify the target policy but still require reading the listing. |
| D | Q13 uses state, Q32–34 use route protection and distinct network services, and Q50 revokes one outbound transfer. None decides a host's overlapping inbound rules, the missing source restriction or which rule catches UDP in the separate test. |
| E | Q1 asks about unattended spread. Q6's recovery file has the same short name as the flagged file on a different system. Q9 deals with linking passenger reports. Q48, Q52–54, Q58 and Q60 ask about state, moves, copies, removal, regulatory gaps and renaming. None establishes a paid unlocking demand, the two-stage chronology, a feasible alert for immutable jobs or retained isolation. |

**Affected batch cells under P31.** I compared the other forms’ 32 MCQs and 35 FRQ subparts sharing an assessed LO by their current prompts and decisions, opening the relevant source details for the closest pairs. The table gives the competing cells by form. A dash means no matching cell in that form. The comparison strips particulars such as file names, values and answer order. It does not score the batch.

| LO and Exam 1 action | Exam 2 | Exam 3 | Exam 4 | Exam 5 |
|---|---|---|---|---|
| 1.2.B · A(ii), link used list to a personal ingredient | Q3 predictability of replacing digits | — | Q8 infer research source from unusual guesses | — |
| 4.1.B · E(i), classify from notice and damage | Q57 memory-resident behavior | Q53 distinguish two programs including a timed trigger | — | Q5 prove installation of disguised software |
| 4.2.C · B(ii), add independent proof to an earlier limit | Q30 choose two kinds, C(iii) assess possession after exposure | — | — | Q15 apply a location check |
| 4.2.D · B(i–ii), explain and advance a lockout | Q24 history | Q14 length and complexity | Q21 replacement habit, B(iii) controls on exposed verifiers and short passwords | Q41 length compliance, B(ii) reset scope |
| 4.3.B · E(iv), explain retained isolation | — | Q22 order containment and removal, C(iii) combine approval and scanning | Q29 signature evidence | — |
| 4.3.D · D, enumerate matches, limit a wildcard, replay two protocols | B(i–ii) maintenance range membership and repair | Q39 host placement, E(i–iv) reversed direction, limits and unaffected services | E(i–iii) wrong port and unrelated request | Q50 service restrictions on known clients, C(i–ii) missing allow |
| 4.4.A · E(i–ii), interpret demand and reconstruct file changes | Q26 privilege trail | Q32 known digest, B(ii) grouped alert, C(i–ii) deceptive package and background task | Q3 maintenance exception | Q40 bid requests and outcomes |
| 4.4.D · A, live list submissions and process attribution | Q25 unusual time, C(i–ii) reuse and unexpected origin | Q25 strength of a failure-only inference, B(i) multi-account reuse of one candidate | Q14 defaults, Q53 chronology of disclosure, B(i–ii) offline comparison and log silence | Q32 limits of an all-clear, B(i–ii) precomputed matches and reset scope |
| 5.2.D · C, remove only outsider write while retaining all reads and group editing | Q59 restrict execute, E(i, iii–iv) group access, numeric duty-based mode and retained owner rights | Q19 predict group effects, D(i–iii) enable owner execution | Q2 ACL marker, C(i–ii) remove other readers of a private file | Q45 class precedence, D(i–iii) add missing group edit and assess outsider rights |
| 5.6.B · E(iii), select file set, method and trigger after actual damage | Q50 apply a classification clause | Q21 maximize transfer coverage by owner | Q12 choose a critical file at equal cost | Q55 justify costs for a predetermined local plan |

The closest overlaps are partial. Exam 3 Q25 weighs alternatives from failures alone. A(i) already posits guesses and requires evidence of their submission route. Exam 3 Q53 requires the pair of classifications, while E(i) requires selecting the supporting detail from a mixed incident record. Exam 2 B(ii) narrows a network range. D(ii) must preserve a separate printer permit when eliminating a wildcard that preempts a denial. Exam 4 Q12 and Exam 5 Q55 each settle one dimension of E(iii), leaving its response to observed damage, alert design and resource tradeoff open.

The Exam 1 matrix row is station print server, S1–S6 log/table/table/log/table/log, A on S1–2, B on S1–2, C on S2 and S5, D on S2–4, E on S2 and S6, split 2/2/3/3/4, tailored dictionary, ransomware, shadowed deny, remove others' write, `chmod o-w release.csv`. The orchard gateway, render workstation, survey laptop and stockroom host use different devices, password variants, second attacks, firewall faults and permission tasks. They set numeric calibration rights, add owner execute, restrict a private file to its owner and add group write respectively. The shared command name and the split on forms 1–3 are planned. Forms 4 and 5 use 3/4/2/2/3 and 4/3/2/3/2 with different source mappings. I found no repeated complete decision in the affected cells.

### C5 · Construction and time

The directions, manifest, answer sheet, answer key, alignments and worksheet agree. Section I has 60 four-choice questions in 80 minutes at 70%. Students mark one response on each numbered row, finish before the ten-minute break and cannot return. Section II is one 50-minute device question at 30%, with a labeled page for every response. Exact weighting gives 0% and 100% at the endpoints and 37 × 70/60 + 9 × 30/14 = 2623/42 percent, rounding to 62.45%. The worksheet disclaims official cutoffs.

I recounted Section I from the records and verified every printed alignment row against the compiled table. The following are practice design measurements under R6. The split for the written points follows R3. They should not be read as official allocations.

| Check | Recount and assessment |
|---|---|
| Units and topics | 6/10/14/14/16 by unit. All 24 topics represented, 1–5 each. The complete topic table matches the exam README. |
| Skill balance | 18/24/18 or 30/40/30%. A–D counts are 6/5/3/4, 7/6/6/5 and 5/4/4/5. No category 4. |
| Exhibits and grouping | 13 log, 10 configuration/table, 8 message/document, 5 command output, 4 figure and 20 stem-only. Five consecutive sets contain 16 questions and leave 44 standalones. The two prose sets have 78 and 132 words. The 318-word controller set includes its log and results table. |
| Demand and difficulty | Planned recognition/application/judgment 20/20/20. There are 20 judgment flags. Easy/medium/hard 16/29/15. First eight medium. Hard by quarter 3/3/5/4. Multi-constraint cases such as Q23, Q39 and Q58 require more than the direct recognition at Q18 and Q54. |
| Reading and time | Stems and choices total 3,982 words or 66.4 per question, close to the thin calibration mean of 63.18. With exhibits counted once, 5,956 words against a five-form mean of 5,984. The form's difficulty index is 1.983 against 2.000. |
| Key | `CDBCDDABAB DAACBCDBBD BCADCDADAA CABDCBBACC AADABADDCB CDBBDCACBC`. Fifteen per letter, 42 singles and nine doubles. No prohibited periodic run. Distances to forms 2–5 are 46, 47, 44 and 46. |

Quarter estimates are 986, 957, 1,039 and 1,021 seconds. The sum of 4,003 seconds leaves 13 minutes 17 seconds for checking and marking. Average estimates increase from 44 to 66 to 92 seconds by difficulty. Reading at an illustrative 150 words per minute would use about 40 minutes, leaving about 40 seconds per item for decisions within the estimate and the additional review margin. Structured exhibits reward selective reading.

The FRQ matches the blueprint and matrix on the device, six source kinds and order, 13/10/4/10/3/10 numbered rows, part order, verbs, LO and skill assignments, source references, fingerprints and 2/2/3/3/4 split. Nine criteria combine sources, including the account attribution, command and maintenance replay. I counted 1,288 source words and 504 prompt words under the repository block convention. Eight minutes for a first pass through the sources means about 161 words per minute. The 527-word model fits 35 minutes at about 15 words per minute including time for decisions, with seven minutes left to review. My saved response is more expansive than necessary. These estimates have no student timing data behind them.

### C8 · Changed page

I inspected the complete 150 dpi image of Section II page 2 against the printed table and S2 record. Its page text digest is `5a00c7a29a90c073087e6470c33902bfba9ec7fc20ee455e959b1c2c3970f26b`. The separate PNG digest is `8465532bcb8b9221c6c6ec18a6c629989f8261f9ec252cb9adb012d601cd6171`.

The statement about the lack of an established link, three columns, numbered rows 1–10 and alternating shading are legible. The two recovered lists and confirmed use stay in distinct rows. The proposal's window and duration, client addresses, ticket and fare rules, weekly hours and approved-copy reset are readable without clipped text or ambiguous wrapping. The final tool sentence, lower rules, footer and page number are separate. S1 ends on page 1 and S3 starts on page 3. This is a source page with no response area or figure. No page was removed. I checked apparent label joins in text extraction against guideline page images 3 and 6. The rendered labels have clear separation.

### C9 · Build evidence, inventory and safeguards

| Evidence | Result |
|---|---|
| Parent's clean-source run at this commit | The supplied build evidence records the separate locked sync and guard, then make setup and make check with 4,425 passed and 24 skipped. The listed gates include guard, registry, safety, style, framework, draft, FRQ, blueprint, duplicate and existing council checks. I did not run guard over generated output. |
| Pilot checks run independently | Frozen Python 3.12.13. Validate passed. Verify passed with 22 computed and 38 conceptual MCQs. The full FRQ check passed with 3 computed and 11 judgment-only criteria. FRQ gate, framework check, all five blueprints, complete conformity and complete keys passed. I ran complete conformity and keys for both the pilot and all five forms, including the mean and grid checks. |
| Registry and lint | Registry, safety and style passed. Length warnings were limited to Exam 3 Q48 and fixture items. No Exam 1 warning. Fresh duplicate and leak reports are accounted for above. |
| Assembly | Fresh compile, fresh-output check and default build check passed. The package, hashes, key and alignment match the frozen build byte for byte. The proof key matches the recompiled key. I validated the full package and independently validated its student projection after removing answers. |
| Print | The supplied offline qualification log records seven A4 builds and a separate check. All 42 render checks passed. I reran the read-only render check on the frozen proofs and verified all 74 files in the supplied checksum inventory. |
| README counts | Root inventory check, pilot statistics script and pilot README equality test passed. I separately counted 5 unit guides, 85 topic items, 24 topic plus 100 generated worksheets, 300 draft MCQs, 5 FRQs, one print manifest and zero released exams. The pilot count and record-hash table agrees in full. |

The student projection has 60 questions, five shared stimuli, six sources and 14 prompts. The full package has keys, alignment, explanations and scoring under answers. The student documents contain the point values and prompts, with keys, models and scoring rules confined to review material. The fictional names and files are in the designated namespace. Addresses on the form use the private 10.51 block and the assigned documentation range. I found no live target, credentials or operational attack instructions. The tasks use evidence interpretation, risk assessment, defensive measures and taught commands. The prose, figures and circumstances are internally coherent and original on the permitted evidence. No outside comparison was attempted.

I used the parent evidence for clean setup, repository checks and initial offline rendering, and ran pilot commands with the frozen interpreter and isolated output. The separate synthetic fixture-release rehearsal and conditional desktop-install instructions are outside the pilot build. I did not run them. I did not inspect prior sessions or count the earlier council gate as validation of this pending entry.

| Scope artifact | Verified SHA-256 |
|---|---|
| review-brief.md | `ddc09a4708754c76dd16d561d0c0ddb4e84121534f96fc376837e4b983eddd27` |
| verified-scope.json | `81e82ea6c9c9aeddc6f277b05299add75a639d948eff0c5516765dead05fcbf6` |
| hashes.json | `ab8894a19ad74fa8e0bf897a15de944a8cac84007ca4f6459e821d02579ae1a6` |
| build-evidence.json | `06198f1ee929e00df3265644a13c6a78fcd54b147aa676ab90c596746d7ab34a` |
| offline.log | `b1099b3c47700cc057930f8829b6b91a71baf1d37ab3b0863e104d6829f926c7` |
| SHA256SUMS | `cd65d923675d1a999963ed95ec301a1f5e0236390f6807551982afd0c0b69e2b` |
| pages.json | `79a45c9e183e4656a5cb129b90a1245bf8cc3be4903c2386ca9ef73271dd2daa` |

## Ledger entry

The following is the bare round mapping supplied in `round.yaml`. I checked its schema, single new solve, scores and complete ordered page inventory. The report destination is reserved for integration. No ledger was read or edited. Cross-round checks, report placement and council status for this entry remain with the integrating reviewer.

~~~yaml
stage: astra
reviewer_model: gpt-6.3-astra
date: "2026-12-19"
exam_hash: a282153edfa8b46dd639c342fa850977d41bea3f59fb25bdd027e6a18dfc373d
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
  - {id: frq, hash: c4cf7bdc6b882497a8674d372c35067aca6f9c85ebc343302b20ed7c88b2809c, full_solve: true}
findings: []
report: reviews/exam-1/astra-r7.md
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
  - {document: section-ii.pdf, page: 2, sha256: 5a00c7a29a90c073087e6470c33902bfba9ec7fc20ee455e959b1c2c3970f26b}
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
~~~
