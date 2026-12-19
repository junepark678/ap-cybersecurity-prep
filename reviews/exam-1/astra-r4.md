# Exam 1 · Astra · round 4

**Proposed Overall 96/100. Hold for Q48.** Both blind answers match the key. Q48 assesses a configuration mismatch without requiring the assigned detection skill. Q51 now specifies the exposure on the next shift. No earlier finding remains unresolved.

| Field | Value |
|---|---|
| Exam, stage, round | exam-1 · astra · 4 |
| Reviewer and date | gpt-6.3-astra · 2026-12-19 (Asia/Seoul) |
| Frozen source commit | `dd3a29b8988ccfeec9ce12ae7092d1a927488af1` |
| Exam hash | `dcd27d6052bc05652479694eac2f8ba932cf46700111228bc5608f4afeaddb59` |
| Previous Astra exam hash | `42bce9a2ec7475b093c7a5887f68106f83a91adb19b5dddcb9d50aacb669aa88` |
| Scope | Changed under R16 and P29–34. Fresh solves for `exam-1-q48` and `exam-1-q51`. Section I pp. 16 and 18 changed. No removed pages. Whole form for C5, C7 and C9. |

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 48 | exam-1-q48 | d5befc7f7569 | D | D | yes | flawed | astra-r4-01 |
| 51 | exam-1-q51 | da05a3546cd5 | C | C | yes | agree | – |

**Q48, Section I p. 16.** Color matching should run and does. Label printing may be stopped. Remote support should be inactive and is stopped. The other service that should be inactive, file sharing, is running. D is the only conflict.

**Q51, Section I p. 18.** Next shift permits worker edits. Of the 10 shifts with that opportunity, 8 had omissions. The comparable rate is 80%. The 8% rate includes 90 shifts with no opportunity. In the shared log a worker edits revision 7 in row 3. Two starts are held at 08:04 for the missing quantity in row 5. The lead restores revision 6 at 08:07 and both held batches start at 08:08 in rows 7–8. Four minutes separate the hold and restart. The likely consequence under the same checks is delay. C combines the supported frequency and consequence.

**Blind attestation.** I read the brief and solved only from the Astra Section I booklet before opening any answer, sealed material, YAML input, source record, plan, verification result or earlier review. I saved the decisions and reasoning in `build/astra-r4/solve-table.yaml`, made it read-only and verified its SHA-256 before comparison and again afterwards. It remains `f268ed4187820c3d9210eccf5922d7d9abf451ace48f9110e5e62330eef70835`. Neither solve had a tie or missing fact. The hash prefixes, key and verdict columns above come from the later comparison. The unchanged FRQ carries under P34.

## Scores

| Criterion | Proposed score | Findings lowering it |
|---|---:|---|
| 1 · Item correctness | 100 | – |
| 2 · Framework alignment and calibration | 96 | astra-r4-01 |
| 3 · Distractor quality and answer spotting | 100 | – |
| 4 · Novelty and leakage | 100 | – |
| 5 · Whole-exam construction | 100 | – |
| 6 · FRQ and scoring guidelines | 100 | – |
| 7 · Diversity inside the exam | 100 | – |
| 8 · Presentation | 100 | – |
| 9 · Other findings | 100 | – |
| **Overall** | **96** | Minimum of C1–9, set by C2 |

C9 is proposed subject to confirmation of the parent-run build checks described below. No score or status has been entered in a ledger.

## Findings

### Earlier objections and resolutions

The supplied scope lists no open or disputed Astra findings. I rechecked the two historical objections touching Q51 against the current printed page, key p. 2, explanations p. 13, `exams/exam-1/items/q51.yaml` lines 8–55 and `stimuli/exam-1-s05.yaml` lines 8–31.

| ID | Criterion and original issue | Resolution at this hash |
|---|---|---|
| astra-r1-03 | C2 · major 4 · rule 2.5 · Q51 formerly asked for historical harm alone | Remains fixed. A and C agree on delay, B and C agree on likelihood. Skill 1.C requires the student to settle both dimensions. |
| astra-r2-01 | C1 · possible critical 10 · rules 3.1–3.2 · Q51 earlier blind A versus C | Remains withdrawn. The old solve is preserved. Line 19 now expressly grants next-shift edit access. A would describe a shift drawn from the historical mix without knowing whether workers could edit. It cannot displace C here. |

All other historical resolutions carry at zero deduction. The unaffected findings are astra-r1-01, 02 and 04 on Q27, Q44 and Q52, astra-r1-05 through 08 on Q1, Q22, Q42 and Q36, astra-r1-09 on key patterns, and astra-r2-02 and 03 on Q37 and Q44. I checked the corresponding current prompts, the answer grid, the option evidence for Q1, Q37 and Q44 and the earlier Astra dispositions. Their status and individual reasons appear in the proposed entry.

### astra-r4-01 · C2 · major · 4 points · open

**Q48 asks for a mismatch but never tests what the service monitor reveals about a possible intrusion.** I inspected Section I p. 16 in the booklet and proof image, key p. 2, explanations p. 12, `exams/exam-1/items/q48.yaml` lines 8–12, 17–55 and 59–61, blueprint slot 48, `specs/framework/unit-4.yaml` lines 570–573 and 599–607, and `skills.yaml` under 3.A. The applicable content rules are 2.4 and 2.5.

The strongest case for alignment is that unexpected services are an example in 4.4.A.4 and the student has to compare actual and expected states. I tested the dependency by covering the terminal panel. Each choice still supplies the exact observed state. The stem says remote support and file sharing should be inactive. C says stopped, D says running. The remaining statements conform to the other two instructions. Even someone who sees no security significance in an unexpected service can choose D and give the entire printed explanation.

Repeating an observation in an option can be useful. The issue here is that the requested conclusion ends at a contradiction between two ordinary statements. The status list contributes no further fact and no choice requires interpreting the contradiction as a possible host indicator or judging what that monitoring method can reveal. This misses the assessed action in 3.A. The key is unique and the item is easy as planned. I charged only C2, at the low end of the major band for skill mismatch.

**Candidate revision.** Ask which observation warrants investigation and what the status display supports. Let two options identify the same unexpected running service. One could infer a possible unauthorized activation and the other a completed file transfer. The service list supports the first inference and contains no transfer record. Use parallel claims with similar certainty, and require reading the displayed states to identify the service. Any revision needs a fresh solve.

## Coverage

### Inputs, room and continuity

I worked only from the assigned frozen tree, its supplied scope and the permitted generated proof images. I relied on the parent's wall-log check and confirmation that the applicable certified specs were unchanged from `13f1685`. I used the clean framework, skill letters, boundaries, format and calibration profile for alignment. I followed no source locator and used no external reference, comparison material, audit, other reviewer's report, ledger, live checkout or network source. Only Astra rounds 1–3 for this exam were consulted after the freeze. All writes, including temporary files, stayed under `build/astra-r4`.

| Check | SHA-256 |
|---|---|
| Review brief | `ddc09a4708754c76dd16d561d0c0ddb4e84121534f96fc376837e4b983eddd27` |
| Compiled hashes file | `4915e6b9486c36a3ba39a3e1eaebbaeb8a4ac692ffecee477a1397248973fd2e` |
| Reconstructed 74-file proof inventory | `6ad312d0b60725bc87b535a111a7c56c2a32a136ac655a409dd4b3fc4a337075` |
| Section I booklet | `2c7d713a88352bbb68c1403914a6df9d4109b2bc2b607b23d8833f3eb1bbae19` |
| Manifest | `2ecb5061eed7458fdf9e58bece2204136028d5c2815ce51bac626ecf3a8449c7` |
| FRQ | `c5866c5c639691f9613b72ae98453b11a3f72143d2abbee356497d0a70019def` |

The first three digests agree with the supplied scope. I checked the aggregate exam hash from the ordered item, manifest and FRQ hashes, compared the 61 bundle rows to the build and compared each latest Astra solve hash to that list. Round 1 supplies 40 unchanged MCQs and the FRQ, round 2 supplies 16 MCQs and round 3 supplies two. The two fresh rows complete the 60 MCQs. Q52 and Q53 retain their hashes including the resolved shared stimulus. I did not re-solve the other 58 MCQs or rescore the unchanged written responses.

### Changed records, options and evidence

Both records match their slots in nested identifiers, EKs, skill, AI status, set, difficulty, exhibit, order, planned key, fingerprint and calibration anchor. Both have taught depth, no AI support, original scenarios and no calibration anchor. Neither requires a named-only mechanism, an unresolved classification, vendor detail or excluded prior knowledge. The semantic exception at Q48 is detailed above.

- **Q48.** Slot 48 is an easy application of service monitoring, with 45 prompt-and-choice words and 42 seconds. All four sentences follow the display order. Their lengths are 26, 26, 26 and 24 characters. A treats required activity as a problem, B treats an optional function as mandatory and C can attract someone confusing a listed service with an active one. D alone pairs a prohibited service with active status. The four evidence lines, tags and explanation fit the observations. No best-choice judgment or runner-up is required.
- **Q51.** The broad folder grant creates an opportunity for an unauthorized edit that can interrupt production under 5.1.A.3. Conditioning the comparison and tracing two revisions and a restart support hard difficulty, 94 prompt-and-choice words and 91 seconds. The four parallel alternatives cross frequency and consequence, with lengths 76, 81, 73 and 84 characters. A is the closest alternative because its delay has direct support and its frequency is a real aggregate. B uses the exposed group but assumes production proceeded. D combines both errors. The three tags and the four evidence lines track these distinctions. The folder grant, worker edit and explicit next-shift access support the explanation's distinction between restoring file contents and correcting access. The inference is a forecast based on the supplied history.
- **Independent checks.** The four service states and the two frequencies and elapsed time were checked from print. The nine logical log rows match the system log grammar and advance in time. Reused process numbers retain their accounts. Neither `kind: none` conceals a covered recipe. The listener and baseline hooks check port coverage or numerical tolerances. The risk register hook maps supplied rating rules to fields. The move and copy hooks settle the two image questions. None decides the service-policy comparison or the forecast from exposure and operational evidence.
- **Across the form.** I checked the 20 judgment flags and their runner-up records. Nineteen stems use “best” and Q51 uses “most defensible.” The style gate's character measure puts the key uniquely longest on 7/60, Q24, 31, 40, 43, 46, 54 and 56. Ten more tie for longest. Each changed key is shortest, as are 11 other keys. Neither has a conspicuous length or a unique grammar or wording cue. The fixed alphabetical and numeric groups respect order.

### Originality, related decisions and leakage

I read the calibration avoid list and the ordinary and cross-bank duplicate and leakage reports including the waiver sections. Locating a prohibited live service differs from explaining a sign-in log or recognizing a monitor type. Forecasting delay from access-specific omissions differs from ranking disparate network findings or assigning a physical risk tier. No avoided tuple or device-and-incident combination recurs. The fingerprints describe the printed decisions. The comparison below uses the actual records for the two affected LOs across the five exams.

| LO | Decisions and evidence compared |
|---|---|
| 4.4.A | Exam 1 Q3 follows process ancestry through numbered launches. Q48 locates an unexpected running service. E(i) and E(ii) use a payment demand and timed file damage. Exam 2 Q26 links elevation and use in one session. Exam 3 Q32 compares a full reference digest. Its B(ii), C(i) and C(ii) concern a multi-account alert, disguised software and a task continuing after its parent closes. Exam 4 Q3 needs a successful weakening outside a maintenance window. Exam 5 Q40 separates unapproved attempts from actual deliveries. |
| 5.1.A | Exam 1 Q51 forecasts interruption from edits. Exam 2 Q22 considers readable data on a stolen drive. Exam 3 Q20 combines group permissions with sign-ins to explain an edit. Exam 4 Q13 identifies the extra reach of administrator rights. Exam 5 Q6 judges disclosure from a read by an account without relevant duties. No FRQ part carries this LO. |

The matching-LO MCQs differ from each changed item in at least two of task, evidence and direction. I checked the two sections for related facts in both directions. Q45's network capture at the dye loft gives no tablet configuration. Q47 concerns a required exchange between desks at another site. Q48's tablet and the file server in Q51–53 are different hosts. A server accepting shared edits says nothing about the tablet's permitted local services. Q28's lockout comparison, Q31's preview delay and Q60's file rename and digest comparison supply neither the exposed denominator nor the production result. Section II's print queue uses its own access policy, file modes and file damage. No scoped answer is supplied by those overlaps.

I read each set together and with neighboring prompts excluded. Q51 uses the edit, hold, restore and restart. Q52 needs the image move by zrist in row 6 and the activity log. Q53 uses the separate replay, an existing mismatch and the copy to a workstation in row 9. The copy does not clear the mismatch or meet the archive condition. The move and copy are distinct events and the destination of the move does not decide the copy result. Neither image task needs the shift history.

### Whole form and FRQ continuity

I reread the full question text of both sections, including all sources, prompts and directions, and checked the answer sheet, answer-key rows, scoring worksheet, plans and records. The 80-minute section has 60 four-choice questions. The manifest allows a 10-minute break before the 50-minute written question. The sheet has all 60 A–D rows. The worksheet combines 70/60 per correct choice with 30/14 per written point. The 37 and 9 example gives 62.45% after rounding. The endpoints give 0 and 100%. The form supplies no cut scores.

| Measure | Result |
|---|---|
| Coverage | Units 6/10/14/14/16. All 24 topics occur 1–5 times. Skill categories 18/24/18 give 30/40/30%. A–D counts by category are 6/5/3/4, 7/6/6/5 and 5/4/4/5. No category 4. Q21, 26, 39 and 59 require evaluating displayed AI output. |
| Material | 13 logs, 10 configurations or tables, 8 documents or messages, 5 terminal outputs, 4 figures and 20 plain stems. The five sets contribute 16 questions. The two shared prose exhibits have 78 and 132 words. |
| Load | 3,951 words of prompts and options, mean 65.85, range 19–106. With exhibits counted once, 5,925 words against a five-form mean of 5,977.8. The small profile's 63.18-word mean and 16 exhibits in 22 questions are estimates. The plan reserves more recognition than that profile, with 20 each for recognition, application and judgment. |
| Progression | Easy/medium/hard counts 16/29/15, first eight medium, hard counts by quarter 3/3/5/4. Mean difficulty 1.983 against 2.000 across forms. Time estimates by quarter are 986, 957, 1,039 and 1,008 seconds. The total of 3,990 leaves 13 minutes 30 seconds for recording choices, returning to the two split sets and checking work. |
| Key grid | `CDBCDDABABDAACBCDBBDBCADCDADAACABDCBBACCAADABADDCBCDBBDCACBC`. Exactly 15 per letter. Longest run two. No prohibited period 2–6. Differences from forms 2–5 are 46, 47, 44 and 46. All printed keys, skills, LOs, topics and difficulties agree with the records. Both key CSVs, package keys and plan agree. |

The blueprint and pilot documentation distinguish R6 design assumptions from format requirements. R3 supplies the practice split of 2/2/3/3/4. Neither pace nor difficulty has been measured in a student trial.

The print server FRQ still matches both plans for device, six source types in order, 14 one-point prompts, verbs, skills, LOs, fingerprints and source references. There are 63 row citations. The log, two tables, log, table and final log support tasks in categories 2 and 3. A pairs sign-in evidence with incident findings. C(iii) applies the queue policy to the listing with a command. D compares rule order to connection records. E(iii) needs both file damage and operating constraints. The 1,287 source words and 509 prompt words leave about 2 minutes 43 seconds per response if 12 minutes go to reading. The short identification parts allow more time on the revision tasks. C6 retains the prior full solve, 14/14 scoring review, alternatives, command check and independent-credit analysis. Neither change affects that evidence.

### Within-form diversity

I grouped all MCQs by LO, task shape, evidence, direction, scenario and misconception. There are 59 LOs, 12 task shapes, 12 evidence kinds, 49 scenarios and 180 distinct misconception labels. Directions split 27 forward, 17 remedy, 12 consequence and four inverse. The only repeated LO, 4.4.A, uses different evidence and work in Q3 and Q48. The only repeated scenario identifiers are the five sets.

| Set and keys | Decisions tested independently |
|---|---|
| 15–17 · BCD | Threatened income, claimed rank and an independent callback check |
| 24–26 · DCD | Extent of a wireless outage, reach of a later test and missed alerts |
| 32–34 · ABD | Unprotected route, a currently allowed request and a new inbound allowance |
| 40–43 · CAAD | Open records, equipment restraint, observation at the time of intervention and session-specific access |
| 51–53 · CDB | Conditional forecast, image relocation and two alert outcomes |

The risk questions separate linkage, duration of exposure, equal likelihood, required expertise, physical access, frequency among comparable shifts and register completeness. Q47–51 alternate network design, host status, power dependency, firewall scope and file disruption. I found no interchangeable set or run of identical work. Judgment keys split 4/5/6/5. The six middle judgment keys are ACDBCC. Displayed figures give BADC, terminal items DABDC and table/configuration items BABABDCBBA. The narrower internal table-row group skews to A and B, but the displayed group spans all four letters. Comparing unit, skill, difficulty, order, task, scenario and evidence did not yield a reliable visible key pattern.

### Presentation

| Document | Page coverage |
|---|---|
| Section I | 1–20 read. I visually inspected both full 150 dpi proof images for pp. 16 and 18. Prior Astra visual coverage retained for 1–15, 17 and 19–20. |
| Section II | 1–19 read for construction and overlap. Prior visual coverage retained. |
| Answer sheet | 1 retained. Rechecked all response rows. |
| Answer key | 1–2 retained. Reconciled all rows. |
| Explanations | 1–15 retained. Rechecked the changed items' explanations and all option evidence on 12–13. |
| Scoring guidelines | 1–7 retained at the unchanged FRQ hash. |
| Score worksheet | 1 retained. Rechecked weights and examples. |

All 65 document/page pairs remain present. Only the two assigned page digests differ from Astra round 3. No other layout change was indicated. Page digests alone cannot establish visual identity. I did not repeat visual inspection of the 63 carried pages.

On p. 16 the Q47 diagram has a clear two-way arrow, four group labels, login and locality conditions matching the SVG and alternative text. Q48's header, four aligned rows, prompt and choices fit together with distinct service and state columns. On p. 18 the shared heading and nine log rows precede Q51–53. Arrows clearly continue rows 3, 7 and 9 without adding events. The role, revision and destination remain readable. All four rates and outcomes fit on separate lines. Q54 finishes above the footer. Neither page has clipped content, missing labels, a broken reference, a misplaced folio or editorial text. Both use the separate answer sheet.

| Proof | Page text SHA-256 | PNG SHA-256 |
|---|---|---|
| Section I p. 16 | `725207484322c25967b486a6d22060751ea0e6fcc2b297122824c73a872f820d` | `f489869f0d2d03fdedf1673e95aae9afaacbe6127b2c3b1b9b0dc536ba0837cf` |
| Section I p. 18 | `c7c689ed8941456f053c1d95e0af8dd4a5d559ae9004466672746800bdc07893` | `d62578f94e9cde6e97798ca24e62ba6d030b0585f5483a527eaac8d894fd3980` |

### Reproduction, safety and limits

I used the supplied Python 3.12.13 environment with a disposable copy of the required clean inputs. The guard ran before adding any generated proofs to that copy. It covered the copied content and app. No reviews were copied. I used the installed commands directly with the frozen dependencies.

| Checks | Results observed |
|---|---|
| `apcy guard`, `framework check`, `validate exams/exam-1` | Passed. |
| `apcy verify exams/exam-1`, `frq check exams/exam-1/frq.yaml`, `frq gate` | Passed. The output lists 22 script-verified MCQs and 38 conceptual, including Q48 and Q51. FRQ split 3 verified and 11 judgment-only. |
| `blueprint check`, complete `blueprint conform` and `keys check` | Passed for the plans and both the pilot and five-form runs. The combined run covers the reading mean omitted by the single-form check. |
| `registry check`, `lint safety`, `lint style` | Passed. Only length warnings for Exam 3 Q48 and fixture fx-verify Q2, Q8 and Q9. |
| `dupes` and `dupes --cross-bank` | Both reports cover 385 items including 85 drills and 70 FRQ parts. Zero failures, waivers, reported pairs or leakage candidates. Cross-bank work also compared 112 guide questions with 370 exam units, 41,440 comparisons. |
| `compile exams/exam-1` and `--check` | Passed at default and fresh explicit destinations. Hashes, package, key, alignment and figures matched the frozen build byte for byte. |
| `render exams/exam-1 -o build/exam-1/pdf --check`, `council bundle exam-1 --stage astra` | Passed on copied proofs. The supplied render report has 42 successes. All seven PDFs match the bundle. The regenerated bundle matched byte for byte. I reproduced the qualification inventory from the frozen build and verified the two inspected images against its copies. |
| README counts and tests | Both README inventories matched. I ran the pilot statistics script, root inventory check, 121 tests for pilot counts, plans and evidence, and eight root README checks including the command examples. All passed. The separate project notices test was excluded from my run. |

The root counts are five guides, 85 topic drill items, 24 topic plus 100 generated worksheets, 300 exam MCQs, five FRQs, one print manifest and zero released forms. The exam README reproduces the item, set, word, seconds, topic, skill, stimulus, difficulty and key counts and all three hashes. I checked both READMEs in their contexts. The root fixture release rehearsal requires separate fixture and study proofs and is outside the pilot build. I checked its documented commands against the repository test and did not run a release rehearsal.

The registry includes the dye loft, both hostnames, Brightquay Textiles, the staff accounts and both files. I checked the user-facing sections for safe fictional identifiers, private or documentation addresses, defensive use of inert evidence, consistent directions and original language within the clean material. The package keeps keys, explanations, alignment and scoring in the separate answers object. Neither student section contains those fields, hooks or editorial notes.

The parent owns full `make setup`, `make check`, fresh rendering and the mounted-output qualification checks. I did not inspect their separate logs. The parent should confirm successful results for this freeze before recording C9. The no-ledger assignment reserves actual `council check`, `status` and `next` for the parent. The verified scope, hash comparisons and schema check here cover the proposal. This is an Astra exam review only. It grants no other approval.

## Ledger entry

The companion `round.yaml` is a bare P36 mapping with SHA-256 `b5163a25ddaa42991829c2cac2f438f4640d9e0f6c7e8399d648f47346e1fb0f`. It contains the two fresh solves, historical dispositions, one open finding and all 65 page records. I validated the mapping against the repository schema in memory. Its report field gives the intended destination after handoff. The block below is the same mapping.

```yaml
stage: astra
reviewer_model: gpt-6.3-astra
date: '2026-12-19'
exam_hash: dcd27d6052bc05652479694eac2f8ba932cf46700111228bc5608f4afeaddb59
scores:
  "1": 100
  "2": 96
  "3": 100
  "4": 100
  "5": 100
  "6": 100
  "7": 100
  "8": 100
  "9": 100
  overall: 96
covered_items:
- id: exam-1-q48
  hash: d5befc7f75693a383499d0f5257e5f20f28cd2ead1853fbd92d72aa4c79c56c8
  full_solve: true
- id: exam-1-q51
  hash: da05a3546cd539aaa54dd04eb07578ff4d1059a06b25b1742021677d1ebee5c5
  full_solve: true
findings:
- id: astra-r1-01
  status: fixed
  item: exam-1-q27
  criterion: "2"
  summary: The stored form and access to the decryption key both affect the answer.
- id: astra-r1-02
  status: fixed
  item: exam-1-q44
  criterion: "2"
  summary: The controller question pairs the device classification with a plausible detection limit.
- id: astra-r1-03
  status: fixed
  item: exam-1-q51
  criterion: "2"
  summary: Both the frequency among exposed shifts and the effect of a failed check determine the forecast.
- id: astra-r1-04
  status: fixed
  item: exam-1-q52
  criterion: "2"
  summary: The image question requires attribution and selection of the evidence source.
- id: astra-r1-05
  status: fixed
  item: exam-1-q01
  criterion: "3"
  summary: The evidence for D relies on the absence of a signed-in recipient.
- id: astra-r1-06
  status: fixed
  item: exam-1-q22
  criterion: "3"
  summary: The change in the number of distinct addresses at the same frame rate separates the attacks.
- id: astra-r1-07
  status: fixed
  item: exam-1-q42
  criterion: "3"
  summary: Timing and visibility distinguish the four possible explanations of the intervention.
- id: astra-r1-08
  status: fixed
  item: exam-1-q36
  criterion: "4"
  summary: Two options name the recipient’s public key and the decryption reason distinguishes them.
- id: astra-r1-09
  status: fixed
  item: exam-1
  criterion: "7"
  summary: The middle judgment sequence and the four figure keys each cover every letter.
- id: astra-r2-01
  status: withdrawn
  item: exam-1-q51
  criterion: "1"
  summary: The earlier blind A remains on record. Explicit next-shift access selects the ten exposed shifts and supports C.
- id: astra-r2-02
  status: fixed
  item: exam-1-q37
  criterion: "3"
  summary: The evidence compares the relative difficulty of copying the two objects.
- id: astra-r2-03
  status: fixed
  item: exam-1-q44
  criterion: "3"
  summary: The explanation rejects bulk rider data for lack of support and makes no sole-function claim.
- id: astra-r4-01
  status: open
  item: exam-1-q48
  criterion: "2"
  summary: The choices repeat the service states. A reader can find the policy mismatch without interpreting an unexpected service as a possible host indicator under 4.4.A.4 and 3.A.
report: reviews/exam-1/astra-r4.md
pages:
- document: section-i.pdf
  page: 1
  sha256: a9e262522d8bad577704d9c3788a1c56b2f18e5c49803508e34418645b450393
- document: section-i.pdf
  page: 2
  sha256: 55fc2308241692c80c14a9728bb3f5652f6c0d7ff633d2eb8a5977b6ac7e5c20
- document: section-i.pdf
  page: 3
  sha256: c6aed6b24a29b434fd921536f84fe3b723c7d33e9c94d8821cb89d35a09d7df3
- document: section-i.pdf
  page: 4
  sha256: f7c157b1ea70eabfe18036d5569ffdbab3942e6597a34b452e00563918774052
- document: section-i.pdf
  page: 5
  sha256: fc33178efeab7d75a24043ad47b74c862069f561e572846a61d4b270487a8b2c
- document: section-i.pdf
  page: 6
  sha256: 7d6007aefc44b3068009d76475bfbe8b7e8e09718510aaea9c53cd9d41047c7d
- document: section-i.pdf
  page: 7
  sha256: 7902069e8fe881557696f2174a772bdbd9bf0639fcd7e20637abf146a82675bc
- document: section-i.pdf
  page: 8
  sha256: 029b08cc152dc5b33d8d9c289aa58ea985c7ca459d0cc64d3897f46b0a2c7e36
- document: section-i.pdf
  page: 9
  sha256: edb7d98dd9189eec4b16bc2290ace6c0a675020e59608dfe2f8c3b70587c4d47
- document: section-i.pdf
  page: 10
  sha256: f6f5a28418f001d04c28c617c26551351454e8371061f7c2facc2acd505df6d0
- document: section-i.pdf
  page: 11
  sha256: a91c3721c8c2df815a21daecb942c5099bd580bf89c722fc43aaf47f98e42022
- document: section-i.pdf
  page: 12
  sha256: 495db4d6685c32169ab7f257520d45072a9ac8edf9015eda0f088c0110603ff7
- document: section-i.pdf
  page: 13
  sha256: 232b747ea01a4d2f4d429ae4bb9bda5dc01c3774225564d6125bc4a9c75b6db7
- document: section-i.pdf
  page: 14
  sha256: b8e9bb1dd5bc8795b697217f7d7abd65b9e5ed3f5672bcd6d5860a13105c62cb
- document: section-i.pdf
  page: 15
  sha256: 36993499536df02a5e1f47344d12034eedf590130889ebdf6f82608b49a9bb91
- document: section-i.pdf
  page: 16
  sha256: 725207484322c25967b486a6d22060751ea0e6fcc2b297122824c73a872f820d
- document: section-i.pdf
  page: 17
  sha256: 022e2e686114d1a3e39fa99100c425f5ab4c1a1a61bba7b3b21acc23fad6d9a7
- document: section-i.pdf
  page: 18
  sha256: c7c689ed8941456f053c1d95e0af8dd4a5d559ae9004466672746800bdc07893
- document: section-i.pdf
  page: 19
  sha256: 59e580181a44bccfab535935bf91e6f6b6c1e3d83a80b1ede8e24e48c9ee01d7
- document: section-i.pdf
  page: 20
  sha256: f525e375f996935c2937e0245ac9f8bacfd8053aa7b723e8936e68bc1ce9ba62
- document: section-ii.pdf
  page: 1
  sha256: 15c22e444080852bff979aa4b83c94cb83fef1627b26b520a50b784b3212ab1b
- document: section-ii.pdf
  page: 2
  sha256: cfd06800365e14c12244c1c415b8fa33a466f2ac269f5162f024895a8ca327ff
- document: section-ii.pdf
  page: 3
  sha256: fb53d2aa673266319b7c2d249d3216de6094e9a0757e77dccf2a2ebe642de035
- document: section-ii.pdf
  page: 4
  sha256: 45efba7ed433ad20fd4bbbf03ce26e36cd180d5d88a212c1dcf5a52ef14a1100
- document: section-ii.pdf
  page: 5
  sha256: 1b6eab59717aa97ed9cc467a6d15ddc4f9b1008897cb4d926636bed6ff083907
- document: section-ii.pdf
  page: 6
  sha256: 1f38d53c54ab06378aa88ad1c772d19fcec8466b50af9411b8923e81b402bd50
- document: section-ii.pdf
  page: 7
  sha256: cf8bddf8437e766fa72edccac7cd47ac5b6288632ae056e81b0a20a434ee2c77
- document: section-ii.pdf
  page: 8
  sha256: 0524339106cd3c3014b6a59c47cec68040a398439cfb6813ef853b49f0239eca
- document: section-ii.pdf
  page: 9
  sha256: 0b9882faafa32440d809a649a28f531f81eb5f67081111b44a3aa162e9b5d435
- document: section-ii.pdf
  page: 10
  sha256: c00de01fc1b72cf35253be62b21fdc622840e517ca44a4de0abdc6d8ddc45930
- document: section-ii.pdf
  page: 11
  sha256: fcc9a82456b5e8c59b0e8c1e603c96c05b9c72d9a286a0b2c907df18fa54177e
- document: section-ii.pdf
  page: 12
  sha256: e2c8288870187f37e22f86c009db8a260907e0429119ea358b8941f1b56d051e
- document: section-ii.pdf
  page: 13
  sha256: 123ee047572348689c54cd8ce76d6f7ddc809ccacbe9aaf2b8050c9b72774b60
- document: section-ii.pdf
  page: 14
  sha256: 7afd976354b1c83eb1ac39755dbe400acc858eee94bdf931e24158adc9adf2bb
- document: section-ii.pdf
  page: 15
  sha256: 9bfa1ad8db23226e51fdfa4f3e3df1cb61df4f8ee270053e68e141c056f51263
- document: section-ii.pdf
  page: 16
  sha256: 1b98efddde2066a80e679485a4f303ab0b1eddcb6e0c28caa158bee26dba80dd
- document: section-ii.pdf
  page: 17
  sha256: 743d546b4f357dc7ca23e11d69fa3070b932c49f3f2eca740a9360595eff9c67
- document: section-ii.pdf
  page: 18
  sha256: 6b7c2f062b7f7ac62dbb6cc73b846b746de1ccb785dd52fe59d188d4e8ceeea8
- document: section-ii.pdf
  page: 19
  sha256: f7f1c46f04b1d232c9a845153956e39155d5109c0e56bf1e0b78569d81a2e044
- document: answer-sheet.pdf
  page: 1
  sha256: 5747196d4eeeeb11f191e534b4e9d9a8728b7f706350bbef867e1f989e059fac
- document: answer-key.pdf
  page: 1
  sha256: f1cfd0c716c96d05b8b1236bb6d93f7883511ba77906c9b311c8cfff2066e8f0
- document: answer-key.pdf
  page: 2
  sha256: a22f4e163340aeb67df5a21f31273d01d2cf9580b0890cd23f3273aaf237c7be
- document: explanations.pdf
  page: 1
  sha256: ff011bfc744f42ae914555738b2484b25a3a1f395eec383bdfd0139910e124a1
- document: explanations.pdf
  page: 2
  sha256: 8ef9e26790da0c1339439c186fda2c1e3ef5d7ce28ae0fc838619fb4c417636b
- document: explanations.pdf
  page: 3
  sha256: f0fd3f9355f18fc128572075ec53f23f116f581f291654deb850dfd433a70ae6
- document: explanations.pdf
  page: 4
  sha256: 06f773a2aab3bc0ea9d22d19454a61878ce449fd4448e2d877f3b4dc3a059c12
- document: explanations.pdf
  page: 5
  sha256: 5189282599a7a54b292d288906220be8753cc67396047316636cdec3f486d752
- document: explanations.pdf
  page: 6
  sha256: bfc5ad7c91292c84f7a2a28c93dad09bf1977e454f65b5d5affb01c27f78c6d9
- document: explanations.pdf
  page: 7
  sha256: ee4b807916da273032ee9505129d688b4748d9bab49f22f63862208fb075c972
- document: explanations.pdf
  page: 8
  sha256: 419293f8de6fc883549691a2da565c941a1bc8c5ee2fc0c23e384fd922825cec
- document: explanations.pdf
  page: 9
  sha256: 763f89cfabc95af88623672d3093d3083dfa67c5464a4c82031463ddc864db2c
- document: explanations.pdf
  page: 10
  sha256: 68468e73d8f986a56463f4cb961bd4678ee99e44058848dd00cd8412d691aa79
- document: explanations.pdf
  page: 11
  sha256: 266aeb0c047d2e4dae085ba0a7fd7fa799f4a1dd36aacaf82805573f320bcca4
- document: explanations.pdf
  page: 12
  sha256: d95759a80a5c621d11cfbe1aff2983c8d6a797847f622d76a7aeb9346487e93e
- document: explanations.pdf
  page: 13
  sha256: 35e4574bd100520cdc99d30096d788a17c8a6526299a4353aafcd6acb09c2a00
- document: explanations.pdf
  page: 14
  sha256: 1dc9ea0a1283b67b5fc36d181fa0e83d3103e05f3eccdfae3ad8f4e60c9c4676
- document: explanations.pdf
  page: 15
  sha256: 0330c1bab2424d835ba2cf86d7390c4a3e7839af12d8dff9221d6d2ee5927d0e
- document: scoring-guidelines.pdf
  page: 1
  sha256: 70c337c4528d325288b3c9d1979e928d4ade1b0b1b73cfc10893a2afef2b3b3d
- document: scoring-guidelines.pdf
  page: 2
  sha256: a01d0364178656b16ff8861188d89e0de251cdd5721a4b99d6a94a9a39af58d2
- document: scoring-guidelines.pdf
  page: 3
  sha256: 2e91c3562994981da9142f636a1474dfc17ebdf4ed81b40494a27c8e72ef5b49
- document: scoring-guidelines.pdf
  page: 4
  sha256: 0fe817111825396da3dd1b447711443724a5f5832fc4f683ab3d8924788f8707
- document: scoring-guidelines.pdf
  page: 5
  sha256: 3c2dbe43ab3e0a7bcd6f15d6bfba0df6f801209d03cd770fde52b19d20d5dabe
- document: scoring-guidelines.pdf
  page: 6
  sha256: ec5576b045991b09064e6e1b39fa08cd4c8bfa8710bddf7fa780a0b693c2ff28
- document: scoring-guidelines.pdf
  page: 7
  sha256: f86faf27ffc7d425479f399822602321b9a41f21c3bd351a55048268706ea3c3
- document: score-worksheet.pdf
  page: 1
  sha256: f45c62943a9e40830346f7cfa74416bdb038eb657fe191d079765b152ccc9650
```
