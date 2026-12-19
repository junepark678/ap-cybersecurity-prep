# Practice Exam 3 · Astra round 4

## Header

**Changes requested. Overall 88.** All nine independent answers match the printed key. Q40, Q47 and Q49 give away the tested decision within the question. The evidence for Q37 D introduces a file description missing from the question.

| Field | Value |
| --- | --- |
| Exam, stage, round | exam-3 · astra · 4 |
| Model and date | gpt-6.3-astra · 2026-12-20, Asia/Seoul |
| Supplied revision | `c35cf4c495f16cadb4a9baa500e30e2a315989d5` |
| Exam hash | `4f8ec8670afb70d3ed3fb707d5777d44dc53d54788689d98ebb1adf645c9c02e` |
| Prior Astra exam hash | `42170842a1880b2d2b096c465348382265189e436f2b1547ca2ee1e82c6990bf` |
| Scope | changed · exam-3-q23, exam-3-q26, exam-3-q32, exam-3-q37, exam-3-q38, exam-3-q39, exam-3-q40, exam-3-q47, exam-3-q49 |
| Pages | Section I 7, 8, 10, 13, 14, 17 and explanations 5–15. Explanations 16 removed. |
| Whole form | C5, C7 and C9 reassessed. 9 fresh and 52 carried full solves. 17 pages inspected and 49 carried. |

## Solve table

| 23 | exam-3-q23 | 8554a566c710 | A | A | yes | agree | — |
| 26 | exam-3-q26 | 5bad2bd863b4 | D | D | yes | agree | — |
| 32 | exam-3-q32 | 05f861b7c263 | B | B | yes | agree | — |
| 37 | exam-3-q37 | 7c17b99b0a64 | C | C | yes | flawed | astra-r4-01 |
| 38 | exam-3-q38 | c7b908081f72 | A | A | yes | agree | — |
| 39 | exam-3-q39 | f97493bf9bc1 | D | D | yes | agree | — |
| 40 | exam-3-q40 | 99b45050ab3e | D | D | yes | flawed | astra-r4-02 |
| 47 | exam-3-q47 | 2269c6939987 | B | B | yes | flawed | astra-r4-03 |
| 49 | exam-3-q49 | c7f28471a733 | D | D | yes | flawed | astra-r4-04 |

### Blind record and objections

I worked from the three public PDFs in `build/review-bundle/exam-3/astra` and the scoped rows of its blank table. I froze answers, decisive evidence and objections at **2026-12-19T15:21:54Z** (00:21:54 on December 20 in Seoul), before opening answers, authored records, verification output or any previous Astra report. All nine had a single best answer. I retained the original table and objections verbatim. The following dispositions include the subsequent checks.

| Q | Reason for the choice and disposition of alternatives |
| --- | --- |
| 23 | Only row 2 combines event 7, rig-02, the malicious label and a 91% maliciousness probability. B reports utilization for that same event. C repeats the probability for another event. D repeats the percentage as CPU load. C and D reward checking the identity and quantity instead of scanning for a conspicuous number. A and B remain indistinguishable until the student interprets the field. |
| 26 | Row 1 names a sender that made no requests. For the specified diagnosis, it is the replies in row 3 that converge on that address. A and B reverse direction. C is incoming too, but it is a direct request burst. The log cannot apportion the total load between the bursts. The stem asks which explanation fits the diagnosis, so this uncertainty creates no tie. |
| 32 | I compared eight groups of eight characters per displayed value. Only cast.txt matches all 64 characters of the reference. A departs at character eight, C shares a suffix and D differs immediately. D is a weaker visual lure, but it offers a second text file to a reader sorting by filename or file type. A shared extension is immaterial. The question asks for a lead to investigate. |
| 37 | K9 checks mix.txt against its own approval digest and finds a mismatch. H2 records an earlier match. M6 checks beats.txt. B4 compares two different files. No attribution follows from the change. Q38 requires a separate command and output decision. The evidence wording for D is addressed below. |
| 38 | Reading the outputs in order gives 40, 64, 32 and 64 hexadecimal digits. Only the last invocation combines the taught SHA-256 switch with music.txt, placing 8a93474a first in its output. B uses tempo.txt. C uses the default and D a different utility. The inputs are absent, so the task is to identify an output, without recalculating file digests. |
| 39 | For sources .13 and .12 respectively, A and B leave both allowed, C denies both and D denies only .13. The boundary device and the other client are off the path. The destination is .20, existing ports are 443 and 23, and unmatched traffic passes. All proposals use the same inbound 445 service, so identifying its protocol from memory or calculating a subnet is unnecessary. |
| 40 | Rows 2 and 7 share kit-scan process 118. Its copied feed and explicit reporting response support D. A and B show active blocking. C logs a browser condition on the inline sensor. Repeated failures support suspicion without establishing an intruder’s identity. The unique answer survives the alignment objection below. |
| 47 | Only club-ws holds private reports and only loss of score-ws stops play. A misses the private workload, C misses live scoring and D prioritizes public services with substitutes. D can attract a reader who overweights visibility. C is a plausible near miss because it protects the private records while overlooking the difference in fallback options. A also meets just one goal. Neither rivals B. |
| 49 | The drive connects at :10, process 418 starts at :11 and erases part.txt at :13. The folder opens at :20. A reverses time, B implies a replacement and C requires an unrecorded opening. I inferred that the sole recorded deletion concerns the list in the question. The filename is never explicitly linked to the list, but the narrative has a single loss and no competing deletion. This merits clarification without a separate wrong-key deduction. |

| Frozen record under `build/astra-r4/` | SHA-256 |
| --- | --- |
| `solve-table.yaml` | `35eb74f4ffb3138f3f063c53f4d3b08e82ed6d91f51e6149be3596501236497c` |
| `objections.md` | `47ca741c6caf3d871709325111f674dca3f270377e994c1b94375b720582b518` |
| `freeze.txt` | `32329a054dccd80a69635c41218ede13b1b548dffb5183251d66adee5e252487` |

The freeze also binds the scope, review brief, blank table, public PDFs and extracted student text. I rechecked its hashes after comparison.

### Unchanged FRQ · P34 carry

The R2 response and before/after scores carry at `58e39514a8a6c7afedaaa1296134c577770ca3351fc06f8db7c5bf84b57d3f61`. The rows summarize that response. No new blind FRQ solve was in scope.

| Part | Before guidelines | After guidelines | Basis for credit |
| --- | ---: | ---: | --- |
| A(i) | 1/1 | 1/1 | S1 rows 1–2 require the listed name and build together, frame preview 6. |
| A(ii) | 1/1 | 1/1 | Blocking build 7 prevents the helper replacing 14 originals, preserving the intact drawings required by S1. |
| **A subtotal** | **2/2** | **2/2** | |
| B(i) | 1/1 | 1/1 | Six users in ten seconds from .42 and S4 row 14’s common guess support password spraying. |
| B(ii) | 1/1 | 1/1 | Five distinct failed users per source over 15 seconds catches the burst by :19 and excludes lone-user retries. |
| **B subtotal** | **2/2** | **2/2** | |
| C(i) | 1/1 | 1/1 | A working preview disguises a Trojan whose helper damages drawings. |
| C(ii) | 1/1 | 1/1 | S3 row 16 shows spool[518] disclosing private work after the preview closes. |
| C(iii) | 1/1 | 1/1 | Enforce approval before installation. The 09:00 scan predates the 09:12 installation, so later scans can catch known patterns. |
| **C subtotal** | **3/3** | **3/3** | |
| D(i) | 1/1 | 1/1 | None of the three permission classes has execute, precluding direct launch for ordinary users. |
| D(ii) | 1/1 | 1/1 | `chmod u+x render.sh` changes 640 to 740. |
| D(iii) | 1/1 | 1/1 | A nonowner in riglead retains read access without write access. |
| **D subtotal** | **3/3** | **3/3** | |
| E(i) | 1/1 | 1/1 | S6 row 2 is outbound, misses inbound rule 1 and is allowed by S5 rule 4. |
| E(ii) | 1/1 | 1/1 | Blocking legacy export removes a disclosure route. A permit alone establishes no delivery. |
| E(iii) | 1/1 | 1/1 | TCP preserves UDP status via rule 2. ALL would intercept status first. |
| E(iv) | 1/1 | 1/1 | S6 row 4 uses 4740, so rule 3 permits it before and after a 4700-only block. |
| **E subtotal** | **4/4** | **4/4** | |
| **Total** | **14/14** | **14/14** | |

## Scores

| Criterion | Score | Findings lowering the score |
| --- | ---: | --- |
| C1 · Item correctness | 100 | — |
| C2 · Framework alignment and calibration | 88 | astra-r4-02, astra-r4-03, astra-r4-04 |
| C3 · Distractor quality and answer spotting | 99 | astra-r4-01 |
| C4 · Novelty and leakage | 100 | — |
| C5 · Whole-exam construction | 100 | — |
| C6 · FRQ and scoring guidelines | 100 | — |
| C7 · Diversity inside the exam | 100 | — |
| C8 · Presentation | 100 | — |
| C9 · Other findings | 100 | — |
| **Overall** | **88** | Minimum of C1–C9, set by C2 |

## Findings

**P30.** No earlier Astra finding is open or disputed. The three prior reports account for 15 fixes and two withdrawals. The last outstanding issue, `astra-r1-13`, remains fixed. Q15’s source endpoints ascend 40, 58, 85, 100, with fixed order, the numeric slot and planned A. No prior item needs a status update.

### astra-r4-01 · Q37 D refers to an unidentified cue file

**C3 · minor · 1 point · open · rule 6.1.** I checked `exams/exam-3/items/q37.yaml` lines 16–31 and 49–53, Section I p. 13 and explanations p. 9. The printed D evidence says “the cue file.” Neither the exhibit nor the question assigns that role to mix.txt. B4 explicitly names mix.txt and takes.csv. The new description leaves a reader looking for an unstated file role in an exercise about choosing the right comparison. The main paragraph correctly names both files. This is a local evidence defect, scored only under C3.

**Candidate.** “B4 compares mix.txt with takes.csv. It never checks the approved digest of mix.txt.”

### astra-r4-02 · Q40 supplies the distinguishing behavior of a NIDS

**C2 · major · 4 points · open · rule 2.4.** I checked `exams/exam-3/items/q40.yaml` lines 8–11 and 17–60, slot 40, Section I p. 14, explanations p. 10 and `specs/framework/unit-3.yaml` at 3.5.A.2. The stem explicitly asks for a reported attack with no countermeasure. Even covering the tool name and both startup rows leaves just row 7. Rows 3–4 block or drop traffic, row 5 reports an outdated browser, and row 7 alone reports repeated failures with `response=report-only`. Thus a student can exclude C without using the sensor distinction on which the explanation relies. The exercise remains a valid reading task but does not require the tagged fact that a NIDS alerts without intervening.

**Candidate.** Retain the modes, ask which alert came from a NIDS and give both sensors a plausible attack alert with the same nonblocking response. Let the sensor role settle the choice. Keep the row order fixed.

### astra-r4-03 · Q47 states the two priorities students should infer

**C2 · major · 4 points · open · rule 2.4.** I checked `exams/exam-3/items/q47.yaml` lines 8–49, slot 47, Section I p. 17, explanations p. 12 and `specs/framework/unit-4.yaml` at 4.4.B.3. The question gives both selection criteria, protecting sensitive information and keeping games going. With the hybrid caption and the names of both detection methods covered, the same two table cells still decide B. Only one row has private records and only one says play stops. No student has to decide which endpoints warrant the added detection resources on the basis of the tagged principle. This is the knowledge dependency in 2.4, distinct from whether the budget and number of devices are explicit enough for judgment.

**Candidate.** Keep equal costs, exposure, capacity, workloads and the two-device limit. Ask where the extra hybrid detection resources are most justified. Leave students to apply the sensitive-or-critical priority and explain both reasons in review.

### astra-r4-04 · Q49 supplies the whole removable-media mechanism

**C2 · major · 4 points · open · rule 2.4.** I checked `exams/exam-3/items/q49.yaml` lines 8–49, slot 49, Section I p. 17, explanations p. 12 and `specs/framework/unit-4.yaml` at 4.1.C.4. Row 2 expressly attributes the automatic start of 418 to the drive, row 3 states that 418 erased the file, and the stem identifies the drive as malicious. D retells those observations. Time and process matching fully decide the answer even for someone unaware that automatic execution exposes the host to malware. The order of events does support D. The defect is that the question supplies the causal step the indexed knowledge should contribute.

**Candidate.** Identify part.txt as the cue list. Preserve the drive arrival, process link, deletion and later folder opening. Give the automatic-execution setting separately and ask students to infer which route could account for the loss before user interaction. Avoid stating that route as the cause in row 2.

## Coverage

### Inputs, scope and carries

I followed the clean review brief, using the supplied archive, the two designated evidence JSON files and the six supplied logs. The certification wall lists the framework, skills, format, boundaries and calibration files at `13f1685` with no reopening recorded. I used only those clean files for alignment. The archive has no Git metadata, so revision identity rests on the supplied matching attestations. No reference material, external comparison, other stage report, live ledger, status or next command was used. All working files are under `build/astra-r4/`.

I read both public sections in full, including all sources, sets, prompts and choices, plus the answer sheet. After freezing I checked all nine authored items, their actual options, explanations, evidence, tags and slots. I used the embedded Astra R1–R3 rounds for earlier findings and carry only. The prior rounds contain 61, 17 and 1 solves respectively. Choosing the latest Astra full solve per ID and comparing all 64 hash digits gives exactly the supplied change set.

| Source | Carried current full solves |
| --- | --- |
| Astra R1 · 35 | Q2–5, 7–11, 13–14, 16–22, 24–25, 28–29, 31, 33, 36, 41, 46, 48, 53–55, 57–60 |
| Astra R2 · 16 | Q1, 6, 12, 27, 30, 34–35, 42–45, 50–52, 56 and the FRQ |
| Astra R3 · 1 | Q15 |
| Astra R4 · 9 new | Q23, 26, 32, 37–40, 47, 49 |

### C1–C3 · Individual decisions

Both current computed items were independently solved before opening the key. Q32 uses `hashes.displayed-equal`, Q39 uses `firewall.local-acl`. The seven conceptual records have no matching recipe. Q23 and Q40 require interpreting alerts, Q26 relates a named diagnosis to traffic direction, Q37 interprets already summarized comparisons, Q38 identifies a command result, Q47 prioritizes workloads and Q49 traces process events. A literal row search, digest prefix check, cost computation or sign-in timing recipe would answer a different question. Fresh verification reports 15 computed and 45 conceptual for the full form.

| Q | EK and skill | Alignment test |
| --- | --- | --- |
| 23 | 3.5.B.2–3 · 3.A | The student must recognize which field is the model’s maliciousness probability alongside the classification. Matching host, event and percentage alone leaves two rows. Genuine output review. |
| 26 | 3.1.A.4 · 1.A | Distinguish the return traffic associated with the named threat from a simultaneous direct burst, and connect it to lost availability. |
| 32 | 4.4.A.5 · 3.A | Use a full known-malware digest as a file indicator despite differing filenames. |
| 37 | 5.6.A.3 · 3.A | Infer a change from an unequal digest against the right trusted comparison. The display gives outcomes, leaving their monitoring significance to the student. |
| 38 | 5.6.D.2 · 3.A | Select the output produced by the taught Zsh invocation for the monitored file. Knowing only the filename or the algorithm leaves multiple results. |
| 39 | 4.3.D.1–2 · 2.D | Record the enforcing host and the precise inbound source restriction. All proposals are disjoint from existing rules. |
| 40 | 3.5.A.2 · 3.A | The tool role can be bypassed as described in astra-r4-02. |
| 47 | 4.4.B.3 · 3.B | The supplied priorities replace the general allocation decision in astra-r4-03. |
| 49 | 4.1.C.4 · 1.B | The exercise traces an event chain but supplies its mechanism, as detailed in astra-r4-04. |

All nine have matching planned fields, nested IDs, original status and no calibration anchor. The hard local ACL item requires tracking both clients, path and source scope. The easy NIDS log uses a short row choice. The other seven carry medium estimates, including several multi-field comparisons. The scoped stem and choice loads are 73, 70, 48, 51, 44, 84, 37, 52 and 56 words in order. Calibration is an estimate from a small base. The checks use the clean profile alone. Q26, Q37, Q40 and Q49 follow the system log grammar with the logical row prefix. The Q32 listing and Q39 host table match the digest and host firewall formats. Q23 is a model telemetry display and Q38 a shell transcript. Neither is a generic system log or a bare digest listing. Nothing requires excluded depth.

Q40’s fixed references ascend 3, 4, 5, 7. Q23 has multi-field descriptions, shown in row order. Q26 varies direction as well as row. Check IDs, digest prefixes, file pairs and whole recommendations are nominal or compound choices. The remaining free orders give no numeric cue. Q47 alone asks for the best priority and has an explicit runner-up. The distractors track the recorded misconceptions, with the exception in the evidence line already scored. Across the form, the unique longest answer by characters is correct on Q20, Q39, Q42 and Q59 (4/60), and a further 19 keys tie for longest. By words the unique longest wins on Q3, Q5 and Q42. Q39 D exceeds the next option by one character. No consistent selection advantage emerged.

### C4 · Originality, leakage and changed cross-form decisions

I regenerated and read both the ordinary and cross-bank `dupes.md` and `leaks.md` under the working directory. The reports cover 385 MCQs, 70 FRQ parts, 85 × 370 drill comparisons and, in the cross-bank run, 112 × 370 guide comparisons. Both runs show zero failures, waivers, reported pairs or leak candidates. I separately compared the decisions to the clean avoid list. The closest cases are a different ACL precedence task, a digest-group inference and a capability-to-tool classification. This form asks for a placement and rule, a known file match and an alert record respectively.

I compared the affected cells after removing names, numbers, addresses and option position. The same-LO MCQ pairs touching these changes differ on at least two of shape, evidence and direction. The supporting rows in `cells.txt` include relevant FRQ subparts. These checks do not assign a batch score.

| LO and changed task | Other tasks checked |
| --- | --- |
| 3.5.B · Q23 probability field | E1 Q26 missed events, E2 Q56 bulk labeling, E4 Q52 threshold choice, E5 Q58 interpretation of a supplied alert rule |
| 3.1.A · Q26 reply traffic | E1 Q22 address count, E2 Q2 redirection, E4 Q58 address mapping, E5 Q39 visibility of network traffic |
| 4.4.A · Q32 malware digest | E1 Q3 and Q48 process ancestry and active service, E1 E damage chronology, E2 Q26 privileges, E3 B(ii) and C(i–ii) alerts and helper behavior, E4 Q3 maintenance timing, E5 Q40 unauthorized access |
| 5.6.A · Q37 approval comparison | E1 Q52 actor, E2 Q45 and E5 Q59 decoy evidence, E4 Q18 publication chain, E5 A(iii) timely warning |
| 5.6.D · Q38 existing Zsh output | E1 Q60 renamed file, E2 Q46 required revision, E4 Q57 choosing a utility and missing input in a different shell, E5 Q43 time interval |
| 4.3.D · Q39 enforcement point and targeted deny | E1 Q50 revocation and D rule precedence, E2 B console access, E3 E export direction and service distinctions, E4 E upload repair, E5 Q50 protocol settings and C source exception |
| 3.5.A · Q40 reporting sensor | E1 Q11 correlation, E2 Q11 active intervention, E4 Q15 log source, E5 Q46 linking separate sensor actions |
| 4.4.B · Q47 critical endpoints | E1 Q14 license count, E2 Q52 reserves, E4 Q11 console reach, E5 Q51 resource shortfall |
| 4.1.C · Q49 removable drive | No E1 occurrence. E2 Q39 vulnerable software, E4 Q42 startup controls, E5 Q11 reachable service |

I checked each shared source with neighboring questions covered, then read both sections together. Q19–21 separate group mode, active account and subscription coverage. Q27–29 separate disclosure impact, session timing and the invented reason for a call. Q34–36 use route, holder awareness and prevention. Q42–45 use triage, byline handling, input type and timing. Q50–52 use profile, radio and exposure evidence. No neighboring answer is necessary. Q23 and Q42 use different AI decisions. Q32, Q37, Q38 and Q54 require a known copy, a changed version, a shell output and fixed/repeatable properties respectively. Q39 does not resolve the FRQ export rule. Q49’s launch and the FRQ preview both use process IDs but neither supplies the other’s event history. No cross-item answer disclosure found.

### C5 and C6 · Construction and written work

The manifest, instructions and answer sheet agree on 60 four-choice questions in 80 minutes, a 10-minute break and one 50-minute written question. The worksheet weights are 70% and 30%. Applying the formula to 37 and 9 gives 62.45% rounded, with endpoints 0% and 100%. The key CSV, printed key, explanation headings and planned keys agree for all 60. Each letter occurs 15 times. Only Q17–19 forms a run of three. No prohibited period or uniform set occurs. Distances to forms 1, 2, 4 and 5 are 47, 44, 44 and 45.

| Recount | Result |
| --- | --- |
| Units and topics | 6 / 10 / 14 / 14 / 16. All 24 topics present, one to five items each. |
| Skills | Categories 18 / 23 / 19. A–D respectively 6/6/3/3, 8/4/6/5 and 8/3/4/4. No category 4. |
| AI and stimuli | Output review Q23, 42, 43, 45. Logs 13, tables 10, documents 8, outputs 5, figures 4, stem-only 20. |
| Sets | 19–21, 27–29, 34–36, 42–45, 50–52. Sixteen questions. The two shared prose exhibits contain 142 and 134 words. |
| Difficulty | 16 easy, 29 medium, 15 hard. First hard at Q9. Hard counts by quarter 3/3/5/4. Difficulty index 1.983 against mean 2.000. |
| Demand | Blueprint comments designate 20 recognition, 20 application and 20 judgment tasks. These planning labels differ from the best-answer flag. The three knowledge issues are deducted under C2. |
| Reading and time | 6,123 words with each shared source counted once. The five loads are 5,956 / 6,064 / 6,123 / 6,467 / 6,291, mean 6,180.2. Stems and choices average 69.83 words. Estimated time 4,016 seconds leaves 784 seconds for checking and marking. |

A pace of 150 words per minute would use about 41 minutes for a first read, leaving about 39 minutes for decisions, marking and revisits. The heavier third quarter has five hard items but the final two questions are brief. For the FRQ, ten minutes to read and map sources leaves roughly 2 minutes 51 seconds per response. Short identifications and the one command allow longer explanations in E. These are feasibility estimates without a student trial. Allocations, demand, difficulty, key balance, reading targets and timing estimates are R6 design assumptions. The written point split is an R3 assumption.

I compared the FRQ device, six ordered sources (table, table, log, log, table, log), verbs, skills, LOs, source references and all 14 binary parts with the plan. The written responses and scoring judgment carry from R2. The model, examples and notes preserve credit for alternate thresholds, numeric mode 740 and equivalent owner-specific changes. Group execute in 750 or losing group read in 700 fails the minimum-change requirement. The approved installation, later process evidence, six distinct failures, separate audit and first-match decisions remain consistent. E uses the requirement, rule table and observed packets together. An incorrect earlier decision need not cost a later point. The FRQ check reports five script-verified criteria and nine judgment-only.

### C7 · Whole-form diversity

I grouped all items by LO, task shape, evidence, direction, scenario and misconception in `groups.tsv`. There are 59 LOs, 13 shapes, 12 evidence kinds, four directions, 49 scenario IDs and 179 distinct misconception tags. The only repeated MCQ LO, 4.4.C, contrasts Q1 resource contention with Q12 rate normalization and missed detections. The only repeated scenario IDs belong to the five planned sets. Reused organizations keep distinct problems. The two adjacent integrity items change from an approval-history comparison to locating an output. The sequence then changes to ACL documentation and alert selection. The two log-based inverse questions Q26 and Q37 do different work, with different keys. Similar stems asking for a row do not create an interchangeable decision or a stable answer letter. The individual alignment findings remain local to those items.

### C8 · Visual coverage

I opened all 17 changed PNGs directly in `build/exam-3/pdf/images` at the supplied 150 dpi, 1,241 × 1,754 pixels. I matched all document text hashes against the current PDFs and compared the old and new inventories. Page hashes are hashes of layout text. They do not independently prove unchanged pixels. I used the supplied change scope for visual carry and did not reinspect the 49 unchanged pages as images.

| Document | Fresh visual coverage | Matching coverage carried | Inspection notes |
| --- | --- | --- | --- |
| Section I · 22 | 7, 8, 10, 13, 14, 17 | 1–6, 9, 11–12, 15–16, 18–22 | P7 distinguishes the model fields. P8 keeps all bursts and choices together. P10 preserves the radio link, inner path and five complete digests. P13 shows the continuation arrows and all four commands. P14 separates both tables and the sensor log. P17 fits the four questions and final choice above the footer. |
| Section II · 18 | — | 1–18 | S1–S6 and response pages 5–18 retained. |
| Answer sheet · 1 | — | 1 | Three columns of 20 rows. |
| Answer key · 2 | — | 1–2 | Full key compared. |
| Explanations · 15 | 5–15 | 1–4 | P5–8 contain Q19–23, 24–27, 28–30 and 31–34. P9–12 contain Q35–38, 39–42, 43–46 and 47–50. P13–15 contain Q51–54, 55–58 and 59–60. Old p16 removed without a lost question. |
| Scoring guidelines · 7 | — | 1–7 | Unchanged written scoring. |
| Score worksheet · 1 | — | 1 | Weights and examples checked. |

The p10 schematic agrees with Q31’s alternative text. No clipping, unexplained continuation, orphaned answer, production note or broken numbering was visible. The Q37 evidence issue is charged once under rule 6.1. No separate layout defect.

### C9 · Reproduction, safety and limits

I read both READMEs. The root inventory check confirms five guides, 85 topic items, 24 topic plus 100 generated worksheets, 300 exam MCQs, five FRQs, five manifests and zero catalogue releases. I repeated the exam README statistics and reconciled the group counts and three published hashes with the records. The student package sections contain public question and source fields. Keys, rationale and scoring data stay in the separate answer object and review documents. The examples use fictional entities and reserved or private addresses. The commands appear as evidence or permitted defensive administration. I found no operational intrusion instructions, live credentials, real targets or out-of-scope depth.

| Evidence | Result and scope |
| --- | --- |
| Supplied build evidence, guard and make logs | Locked setup, guard, Ruff and make checks passed with 4,812 tests passed and 27 skipped. Registry, safety, style, framework, draft, blueprint and FRQ gates passed. The three option-length warnings concern a fixture. The supplied structural council gate predates this round. |
| Supplied pilot and fixture logs | Pilot compile, check and both PDF passes succeeded. Fixture rehearsal reports 12 passing tests and 173 archive members including 172 PDFs, with release build and check successful. |
| Exam and offline logs | Validate, verify, complete conformance and key checks, compile/check, README refresh and seven README tests passed. Offline Exam 3 ran both render passes with zero failures, including student separation. The render report contains 42 passing checks. |
| Fresh local checks under the allowed output directory | Repeated root inventory, exam statistics, validate, verify, FRQ check, five-form complete conformance and keys, ordinary and cross-bank duplicates, scratch assembly and read-only comparison. All eight assembly files matched. The 75-file qualification inventory matched the supplied digest. |

I used the supplied clean runs for setup, make, guard, PDF production, pilot, fixture release and README write-mode checks. I did not repeat writes into the input tree, perform a physical print trial, run an external similarity audit or publish files. The supplied guard, make and offline log digests matched. The pilot, fixture and exam logs were read as supplied without separately attested digests.

| Provenance | SHA-256 |
| --- | --- |
| Review brief | `ddc09a4708754c76dd16d561d0c0ddb4e84121534f96fc376837e4b983eddd27` |
| Compiled hashes | `57aaec8f0c48696b8d764712980fc4d5555b258483ff3503f16f40e2462ae1be` |
| Manifest record | `9e2d04a35fd4afef8c36a3ffcca1802d85c269ad5e508c995f4f812507b8e3ed` |
| PDF inventory | `f8db1c735e9f4f975ce9ab389e203d10a21f066353b083631e3af1674b84560a` |
| Current pages file | `340cab6e4de42c7bdce948146086dfb6e97564babd43e1c8da391c29ab75acd3` |

## Ledger entry

The bare round in `round.yaml` below contains only the nine new solves and all 66 current page rows. I validated it with the three embedded prior Astra rounds against the repository schema and checked dates, full hashes, cumulative solve coverage, page differences and the embedded round against the staged file. The report field names the requested eventual destination. The actual report is staged at `build/astra-r4/astra-r4.md`. The live destination and ledger integration remain outside this review. No clearance is claimed.

```yaml
stage: astra
reviewer_model: gpt-6.3-astra
date: '2026-12-20'
exam_hash: 4f8ec8670afb70d3ed3fb707d5777d44dc53d54788689d98ebb1adf645c9c02e
scores:
  "1": 100
  "2": 88
  "3": 99
  "4": 100
  "5": 100
  "6": 100
  "7": 100
  "8": 100
  "9": 100
  overall: 88
covered_items:
- id: exam-3-q23
  hash: 8554a566c71079989f69d117ef163ff19d10ddf166d8a0ec07f0727d4d266dfc
  full_solve: true
- id: exam-3-q26
  hash: 5bad2bd863b44bca9f2f7b773d045fce12cad7a090f81d916c26d3eeeb768869
  full_solve: true
- id: exam-3-q32
  hash: 05f861b7c2637b625fdbc4392f9613129a1a9945595ac9a9a734b63686de3599
  full_solve: true
- id: exam-3-q37
  hash: 7c17b99b0a64399c6be2febd781547c14a1e2f342c3459da505847cc84629695
  full_solve: true
- id: exam-3-q38
  hash: c7b908081f72176e5f07d4c4b38278ac088ec0790430c0fb9d3acbd1caf958b9
  full_solve: true
- id: exam-3-q39
  hash: f97493bf9bc1b042f70957abd3700700185a1f464d8b447022c555deeb111a74
  full_solve: true
- id: exam-3-q40
  hash: 99b45050ab3e838fa94b2a91f411effb68a1803a2e019cd4ab85a3231b212cde
  full_solve: true
- id: exam-3-q47
  hash: 2269c6939987f06801a36ab4fb4236ffa0462d49c125a750d4726098d9bb5860
  full_solve: true
- id: exam-3-q49
  hash: c7f28471a7333d38bceae002c95e1d667d79fb3f3f516baa3c0c9b6283e5a343
  full_solve: true
findings:
- id: astra-r4-01
  status: open
  item: exam-3-q37
  criterion: "3"
  summary: Option D evidence calls mix.txt a cue file without support in the exhibit.
- id: astra-r4-02
  status: open
  item: exam-3-q40
  criterion: "2"
  summary: The only attack alert marked report-only answers the stated test even without the NIDS distinction.
- id: astra-r4-03
  status: open
  item: exam-3-q47
  criterion: "2"
  summary: The stem supplies both endpoint priorities, so the hybrid detection allocation principle is unnecessary.
- id: astra-r4-04
  status: open
  item: exam-3-q49
  criterion: "2"
  summary: The log explicitly states the automatic launch and its harmful result, leaving only a process and time match.
report: reviews/exam-3/astra-r4.md
pages:
- document: section-i.pdf
  page: 1
  sha256: ce2a3044837d3d73b98b9f59b6fecc776f96b4c6f563c4e934bbdaa8eb465d09
- document: section-i.pdf
  page: 2
  sha256: bdff9831086527d9254fdce7c99a31f9e326dc3711ed1d40bd914dca2c846e11
- document: section-i.pdf
  page: 3
  sha256: df7bcbe166b77d81eb20ca0ea416b3b25fc34c9b56937985b7b25f6f29eb3260
- document: section-i.pdf
  page: 4
  sha256: fcd6f231dc91783b8e54e47487d8fa22d7e15466635633b400bb34dfd0bdb7bf
- document: section-i.pdf
  page: 5
  sha256: 61bc54f21c83a5def8eeb83a0c5644747cccb0272965845116f96c0a74616e6e
- document: section-i.pdf
  page: 6
  sha256: 717d2908478f7b65ca994de4eca5c55a04afa6fdf07f30cb245214dac6046302
- document: section-i.pdf
  page: 7
  sha256: 1d703dea7c9cc53a4a1a0cab7151e6f67bdbaefc37675e911868acccc5620007
- document: section-i.pdf
  page: 8
  sha256: 762a3dab40347aed45a1c92997984d4e258386b482fb3e6d7baaf5184525bf11
- document: section-i.pdf
  page: 9
  sha256: a2e75c399a6bea46a49265130f990d1e2989578872182f3d677aefbe23b31321
- document: section-i.pdf
  page: 10
  sha256: 5f27a3a1564956c279a06a7d7986773f9a8fbd8b3403bc48ffabb29e08f56ef3
- document: section-i.pdf
  page: 11
  sha256: 04a87f259e2c8c67c1fe200a177be414615af59024151e024ffc2b1d7304020e
- document: section-i.pdf
  page: 12
  sha256: 0fdf2a424110a3b07dfb06b61912869312d71a85da2bd7b9feb16cd389e15675
- document: section-i.pdf
  page: 13
  sha256: 2ade86c9d463020683b66f7e53b4d73b60cece68c86ad57f65ce445f4e99ba98
- document: section-i.pdf
  page: 14
  sha256: 4c6b7c46a3049ccdd076d592065a547d2dc7c4d7d88accfaa4fcf775f6afa741
- document: section-i.pdf
  page: 15
  sha256: 654716bc1f3d7adc15507ad1e22e1f5caf1827e0d50861da0dcdd7d88327dd31
- document: section-i.pdf
  page: 16
  sha256: 392d2cc7e0fc6e3b0f22ecb98d419edaf0ce3a6bd0726ceafe85f23a8caa1d85
- document: section-i.pdf
  page: 17
  sha256: 659c43cdf6f03e5deb852c0cf31ff81bc5638194b7b9a662ebd7388fd211bcfa
- document: section-i.pdf
  page: 18
  sha256: cd30cf992d9a0575a4e2862d709155b89ba794d0f75d51ed009aae86bb228266
- document: section-i.pdf
  page: 19
  sha256: d8a3cc48b0f3221b7be8179646d24718821ea6afff86d224d4a1455deb62ce42
- document: section-i.pdf
  page: 20
  sha256: a7e8631ffa93efa18664a6111ee4a6ee380805ff748ad2a345bf4b513a8fb2ef
- document: section-i.pdf
  page: 21
  sha256: 7ded4603d9006004ff7e0f43dc0c6be8347ab64f28f6bd6ff097e46e75981a16
- document: section-i.pdf
  page: 22
  sha256: 61e974ae00977eecc96fe4a692b0264593370c815c747607997349e7d3d749a9
- document: section-ii.pdf
  page: 1
  sha256: d3043f30f92a94f10916079323147cd8705531022e06693767757ff55f8abd00
- document: section-ii.pdf
  page: 2
  sha256: 14e16b021520fd391506f31eaee7eecbd854929ac19af852e1446b430b425f26
- document: section-ii.pdf
  page: 3
  sha256: ec39bd12b0a04120589754695080f2d7561da80521773b4246d8070cf2cc09e4
- document: section-ii.pdf
  page: 4
  sha256: 2d487a88ea7a67520d6d4ac7966cf6a85e9e54070e6b47fb873d5b344cbc9940
- document: section-ii.pdf
  page: 5
  sha256: da0141096aedf308a17c41272e65d9878d10e989debd923b9982c9a7eb9428f2
- document: section-ii.pdf
  page: 6
  sha256: 951ffd005a2401a805e2fbbfed0e3a0afad1d298c5df3c267ed333f12f242e6f
- document: section-ii.pdf
  page: 7
  sha256: 23d9b751b7b109b12f932f2ca16836d1534d31f417c3dce42cb64c150911e6da
- document: section-ii.pdf
  page: 8
  sha256: 8450e05235c0b49f17df1ee06d36bccadab40e1a5b8619ae5dc19e5e56ddf2e4
- document: section-ii.pdf
  page: 9
  sha256: 93e7ec9ad9d9b459a8e19c85a9ad367d3f6a3b9e676103d0bfb994fe0b2bf918
- document: section-ii.pdf
  page: 10
  sha256: fc04093acc1c9b26176a1fb27b41465cc0bd1a86025dff0de28750a0753ab84c
- document: section-ii.pdf
  page: 11
  sha256: 2f41ef37a263cc0d580bfe5cd7103519e9779218ae5c8d540e37a80bc9086f20
- document: section-ii.pdf
  page: 12
  sha256: b700f336a4d32ce52117cbf12d462746d591246b2698b56adea4a38d7eb33f8a
- document: section-ii.pdf
  page: 13
  sha256: 8ed85cfdc02affaa78cec1ae9860979dd499388ec2be63a92a7df220b10511be
- document: section-ii.pdf
  page: 14
  sha256: 3b2f9c55c3f2ef1f65df24f992cf62160f5d93da8a8bb3f7d2592a6616d4121b
- document: section-ii.pdf
  page: 15
  sha256: 9fde9e580f3e66c239e381e8dcedaa0b416e94b1a43a8db3f99df057d1bf49b6
- document: section-ii.pdf
  page: 16
  sha256: 72ec0775e76dbf0dedfc44f83c967bd31a5116d4e06b62beda6fe7faee216403
- document: section-ii.pdf
  page: 17
  sha256: b9c79a272199933bf2f6b835c505b57c785b30bc2b2551d2ba668c692efd1ea0
- document: section-ii.pdf
  page: 18
  sha256: 2fcf9141d262907432ced993fec28e7cea10bef8c6c5e1a91730a1a19c22e9be
- document: answer-sheet.pdf
  page: 1
  sha256: 066c7524e1bf0f21cc8f8da3a0f057422a64d06bd7b2590fede445153d9d5335
- document: answer-key.pdf
  page: 1
  sha256: a6014d21073ce9c09e6884998b8fd7f632bcfa7e5e58f3d548dda5f035c97398
- document: answer-key.pdf
  page: 2
  sha256: b817330089cfac263761346002dec10b76eee4a9c6a498702c52d676f8cd559c
- document: explanations.pdf
  page: 1
  sha256: 0f92fcb554dc1839b2a095607fe069c655d1d83888df821bfe49084a6a7f0313
- document: explanations.pdf
  page: 2
  sha256: f3bfb8708b91d445c3de0c66b191d5e497765073160fcecac8afeefdeb751950
- document: explanations.pdf
  page: 3
  sha256: 6c144e6c1ccca0119e450a2eff1226f621b2d81369e5a7fea66ed31bf0791edb
- document: explanations.pdf
  page: 4
  sha256: 8078229bea4c15cda6c6e20d1f528492c0056e7beab49f68b6ea4ff4260b1dd3
- document: explanations.pdf
  page: 5
  sha256: d7b1beb3fa132c6ff7af37e9efd319b82193e464e0eaaa45b6836d3585675083
- document: explanations.pdf
  page: 6
  sha256: f73aa2b7ac1116599589a081380c8c767e6c7d5296cbc46fb926d841630416c6
- document: explanations.pdf
  page: 7
  sha256: 24966f8c378d52b729d787233749465340484e0ef0ad0e4be5d9e4053de97699
- document: explanations.pdf
  page: 8
  sha256: 3f8f1f0f1cded16d60334be32fda0c6ebcd126aa427f79b6ce54adab88200357
- document: explanations.pdf
  page: 9
  sha256: bb7caa920b65195c9be7daee8b3a71c8ad57271fb7c331161f98a0e76fdc3a3e
- document: explanations.pdf
  page: 10
  sha256: f999407a94dab2bdd857f84b9a954267d2da7f913a777b4db525b70006535bd2
- document: explanations.pdf
  page: 11
  sha256: c3d6ffe70736b324e62f93cca91429e20aa361ee24851d9d4b97ebb949a8ef22
- document: explanations.pdf
  page: 12
  sha256: a7344bf9cd995637e1b833c93d5382a0b2c65ab12e914b1186b0243fde0cc43c
- document: explanations.pdf
  page: 13
  sha256: b5a6c5f96ce162a990c725e6ea1837d87837d4ba9e2da648688d67a33d247994
- document: explanations.pdf
  page: 14
  sha256: d29febcf0306414dd2eb7013c1e9c779bdb52c50eec8719c0a1cc377b1a7789f
- document: explanations.pdf
  page: 15
  sha256: a7fc15da74162c2d2720cc9f0dcb5a8ef7aed2c9d395cfa2f59c3083098c9846
- document: scoring-guidelines.pdf
  page: 1
  sha256: 0bb572cdcabcc998d5a85993f01c99ed1f2e74b0c63f5b1523702535ef2dd2c5
- document: scoring-guidelines.pdf
  page: 2
  sha256: ea43d4a903f1cbf01f86d981757720137814bb589bfdbca4dca52bf6eb36ffa3
- document: scoring-guidelines.pdf
  page: 3
  sha256: ae8ba4fe3e3dd057bf6aee79ee63c158c463c4dad490712dd30a7893fedb8087
- document: scoring-guidelines.pdf
  page: 4
  sha256: c666e59c6909fbf346501b1f7a11bbbdd4630ee07dd9f32d3613e26106c4675d
- document: scoring-guidelines.pdf
  page: 5
  sha256: a36933653021cd2dcfa69dbbc7286125e1811f64bfc9713d4ad160d251f473b1
- document: scoring-guidelines.pdf
  page: 6
  sha256: 6b60b9c08cf8f6466b725529c969fc77ea5248f1e60c0cb454a2716c3cb1bc96
- document: scoring-guidelines.pdf
  page: 7
  sha256: 4e65d012e1b2f673e97fa30337c556c2f0a5c85147f87b2d86cd356d7a7c2d2f
- document: score-worksheet.pdf
  page: 1
  sha256: 36e431f874707593a5d4d0eda431e8c36789479d77f4d6fcf9243dc734fe6b1b
```
