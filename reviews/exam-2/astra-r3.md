# Practice Exam 2 · Astra R3

## Header

**Astra approves this build, 100/100.** The two previous Q31 findings are fixed. I found no new defect, open finding or dispute. This decision covers one stage of Exam 2.

| Field | Value |
| --- | --- |
| Exam | exam-2 |
| Stage and round | astra · 3 |
| Reviewer model | gpt-6.3-astra |
| Date | 2026-12-19 |
| Frozen commit | `14be178653408b681d7495333317dc271c243ee4` |
| exam_hash | `9640ff6f099d208641057a1de7735edebef41177d198074357a65179fe61c8ec` |
| Previous Astra exam_hash | `4473e5e9ac602642e6fa0620492a40ccf1168db6afe8876cb6b92bb1006e9858` |
| Scope | changed · exam-2-q31 · explanations.pdf p8 · no removals |
| Whole exam | C5, C7 and C9 read and scored again. P34 retains unchanged solves and P33 retains unchanged page reviews. |

## Solve table

I read the brief first. I used the item and page fields of the verified scope with the unresolved field excluded from the pre-solve display. The public Astra bundle had 61 blank rows. I copied the one in scope into a separate solve table and used Section I p12, the Alert trial and the four printed choices. **I froze my answer, evidence, objections and hashes at 2026-12-19T14:31:41Z.** Until then I kept the sealed folder, keys, authored items, package, plans, verification results, prior reports, ledgers and finding details closed. I kept the freeze unchanged and checked its manifest again after comparison.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 31 | exam-2-q31 | acca21643376 | C | C | yes | agree | — |

Full item hash `acca21643376a449604ff2d4933e48faf3ac070f77fb665bcdba9485943b5b84`. No tie or missing fact. No written part changed. The prior same-stage solve of all 14 subparts carries under P34. I claim no new written response or before-and-after score.

**Blind evidence.** The first requirement covers an equipment fault even between classes. The second covers an outage during class even when the equipment is fine. The proposal needs a fault while a class is in progress. Neither isolated test case activates it. The unreviewed proposal also needs an experienced detection engineer. C supplies both tests and this person.

**Objections saved before comparison.** B uses both appropriate tests. An instructor could observe the omissions. The question asks for the best predeployment review and the source calls out the missing specialist. B leaves that role unspecified. A has the specialist, but a fault causing an outage in that class already triggers the rule. D combines the two shortcomings. For the second test in C I considered a non-equipment outage alone. An unrelated concurrent fault would confound the test and is never asserted. These objections survived comparison as reasons for distinguishing the options. They leave one best choice.

| Frozen evidence | SHA-256 |
| --- | --- |
| Section I, public PDF | `31e272598d51efd9c54c0469218a7b4b7c3b899bef1921ad4a79cac4435239c7` |
| Blank bundle solve table | `5413034342011bf554309f09b36f50ebf057104487cf1e7b1fdace778bc93fe8` |
| Verified scope | `847abb8140692c8f3cdd7db9b8afe9edd8bd4d50d6beea99f93b3c01788324b6` |
| Review brief | `ddc09a4708754c76dd16d561d0c0ddb4e84121534f96fc376837e4b983eddd27` |
| public-section-i-12.txt | `31717f6f2ab93fcd168f217df7490bb8a262aed1c2e54e3a671a50bfe5789908` |
| solve-table.yaml | `bad12cdc099bfd5b423adf1c2fa1aed12db97f4f0a908359b8d935e7b195340c` |
| objections.md | `adb5c348c6bf3166810f235b71c59a7754f150e7983c70f689648d7864803c80` |
| frozen-at.txt | `38353d12b755aea2b7038e58db64180c4ceee820281077e7593e3ee8384bb0c5` |
| blind.sha256 | `a10af251e543ce71e753f6bc4d059b4684f895e5b03b0d59dcfc57aa8f56e3d8` |

## Scores

| Criterion | Score / 100 | Findings lowering score |
| --- | ---: | --- |
| 1 · Item correctness | 100 | — |
| 2 · Framework alignment and calibration | 100 | — |
| 3 · Distractor quality and answer spotting | 100 | — |
| 4 · Novelty and leakage | 100 | — |
| 5 · Whole-exam construction | 100 | — |
| 6 · FRQ and scoring guidelines | 100 | — |
| 7 · Diversity inside the exam | 100 | — |
| 8 · Presentation | 100 | — |
| 9 · Other findings | 100 | — |
| Overall · lowest criterion | **100** | — |

## Findings

### astra-r2-01 · C3 · minor · originally −1 · open → fixed · current deduction 0

**Rule 3.10.** I checked `exams/exam-2/items/q31.yaml` lines 21–55, `exams/exam-2/stimuli/exam-2-s03.yaml` under Alert trial, Section I p12 and Explanations p8. The former label implied a fault required an outage. All four choices already test a fault between classes, so that label did not identify the mistake in A and D.

The replacement `triggered-case-as-missed-alert` describes exactly what A and D do. Their outage includes the in-class fault that makes the rule fire. The other label, `subject-expert-as-engineer`, covers substituting classroom expertise for the specified review in B and D. Both errors are now identifiable from the choices.

### astra-r2-02 · C3 · minor · originally −1 · open → fixed · current deduction 0

**Rule 6.1.** I checked Q31 lines 26–36, 44–52 and 56–61, the same trial, the rendered question, the compiled explanation and the 150 dpi explanation page against EK 1.5.A.3. B and D describe a lack of training. The former evidence and explanation inferred a lack of practical experience.

The new B evidence credits both cases and observes that the plan fails to specify an experienced detection engineer. The explanation allows useful input from an instructor. D accurately mentions training. These statements hold even if the instructor has practical experience. The difference that matters is who has explicitly been assigned the required review. No residual error or second deduction applies.

## Coverage

### Independence and evidence

I worked in ROOM-CLEAN using the frozen source, supplied evidence and my own knowledge. I used no external material, prohibited sources, locators, comparison results, audits, live checkout, GitHub access, delegation or other stage's work. Under `reviews/` I opened only `reviews/exam-2/astra-r2.md`, after freezing. All writes, including temporary files, stayed in `build/astra-r3/`. I preserved the input bundle, proofs, records and ledgers. No repository ledger was opened or edited.

I checked the wall log before using the clean framework. The framework, skills, boundaries, format and calibration entries record certification at `13f168582f370567c35e911fc40006091c6ee1d0` with no reopening recorded. The snapshot has no history for an independent diff to that revision. I used the clean index for alignment, and the small calibration profile only as an estimate. I applied the review and content rules, blueprint limits, verification recipes and record contracts separately from the build results.

**P29–P34 reconciliation.** The supplied status, next scope, reconciled evidence and verified scope agree on one missing full solve and the two open IDs above. I recalculated all 60 resolved item hashes, the FRQ and manifest hashes, and the ordered exam hash from canonical records. All 61 identifiers and hashes match the blank bundle and compiled build. Of 16 full solves listed in R2, only Q31 changed, from `10cbe7808b8324e20b142ff496a14161a4d8e2444ab250a93471c6cf248f6696`. Q32 and Q33 retain their hashes including the shared source. The student Section I PDF also has the same digest as in R2.

I carried 45 earlier MCQs using the verified same-stage coverage and R2 attestation, plus 14 unchanged R2 MCQs and the R2 FRQ whose hashes I checked directly. The new Q31 brings coverage to 60 MCQs and one FRQ. Only Q31 belongs in this round's covered items. I rescored C1–C4 for it, including the previously reduced C3. I checked the unchanged written task for any impact on C6. I read the whole form again for C5, C7 and C9 and inspected the changed page for C8.

| Evidence | SHA-256 |
| --- | --- |
| hashes.json | `5dfffbbc8403ebd9523335ea94dfa2d0c81f80e0c3ee637901ee7272f1955724` |
| Ordered 60-item hash list | `68c31b851c7cbfc88c3a92c3375c4f3bd20b737227acf5edaef283fdb257114a` |
| FRQ | `7bfc383fabc7452660149efd5dfe2d2bcd53a9a480a5fc6210652947eb677453` |
| Manifest | `f998a6a08be1bdd947b86ee750ab2017bc3e35afe051744ee3df421f2b58703b` |
| Current qualification inventory | `d5e292e4e6145947b9635b90fe1c87b8896e5ffdd7f3f074685082f645bcc2b9` |
| Prior inventory recorded in scope and R2 | `52ea072d76f9440a08cba609b5f87b3677ab1fedd4d4f325c7281211404ec26f` |
| Current pages.json | `2084978a3fb5a6b9bda5d1f15a05cd6dbfa6d28430451f03c80bc521954ca816` |

### C1–C3 · Correctness, alignment and choices

I tested the rule directly against the printed conditions before considering the reviewer. Each case below is a separate trial.

| Trial | Alert required | Proposal alerts | Relevance |
| --- | --- | --- | --- |
| Fault between classes | Yes | No | All four plans check this omission. |
| Class outage unrelated to equipment, no concurrent fault | Yes | No | Only B and C check this omission. |
| Class outage from a fault during the class | Yes | Yes | A and D check an event the rule already detects. |
| In-class fault with service still running | Yes | Yes | The rule can fire without an outage. |

The two missed cases select B and C. The instruction to review before deployment, the unchecked specialist role and taught EK 1.5.A.3 select A and C. Dropping either test of the decision leaves a pair. The intersection is C, as in the answer key p2, CSV, package, record and Explanations p8. No available recipe can assess the qualification of the person reviewing this prose proposal. The conceptual `none` declaration is appropriate.

Slot 31 agrees on Unit 1, topic 1.5, LO 1.5.A, EK 1.5.A.3, category 3 and skill 3.C, output-review, message-document, set exam-2-s03, medium, free order and planned key C. The student evaluates what the proposed detection method would miss and chooses a competent review of that behavior. The excerpt supplies the conditions, and the EK supplies the human review requirement. No vendor procedure, unstated command, recognition-only mechanism or unresolved classification is needed. The 96 words across stem and options are above the form average. The repeated two-part choices, short trial and one logical comparison make medium and 79 seconds plausible.

The stem asks for a best review and the judgment flag is true. A makes sense as runner-up once the mandatory reviewer is selected. Its first test works and its second confuses a detected case with an omission. B is the serious alternative on test coverage alone. Its two valid tests do not establish specialist review. D invites both errors. The option evidence distinguishes all four. No absolute wording, unique stem echo, grammatical cue or meaningful ordering singles out C.

The visible character counts in A–D order are 123, 118, 110 and 131. I checked the local run of shortest keys at Q30–34. Q30 differs by one character from its nearest alternative. On Section I p12 all Q31 choices occupy two lines, with the same second line for B and C. At Q32 the fewest words occur in C while A is keyed. This local count pattern is real but offers no consistent line or phrasing cue. Across 60 items the key is uniquely shortest 18 times, uniquely longest four times (Q21, Q35, Q42, Q57) and tied for longest eight times. Q2 and Q53 keep alphabetical order and Q24 keeps numeric order.

### C4 · P31 leakage and novelty

I compared Q31 with the calibration avoid list by meaning. The nearest entry, Q13, compares signature detection tradeoffs. Q31 asks for two specific counterexamples to a supplied rule and someone qualified to vet it. Its original fingerprint fits the printed task of predicting consequences from a proposed rule in a message. The switch scenario, excerpt, absence of an anchor and original designation fit the record.

I read both newly produced duplicate and leak reports, including the waiver sections, in the ordinary and cross-bank runs. The ordinary scan covered 385 items and 70 FRQ parts. The cross-bank run included 85 drill items and 112 guide questions against 370 exam units. Each run returned zero failing pairs, waived pairs, reportable similarities and leak candidates. I separately tested whether material in either direction would let a student eliminate the alternatives.

| Pair checked both ways | Evidence still needed with the other item visible |
| --- | --- |
| Q31 ↔ Q32 | The rule says nothing about which setting admits the assigned device or disables the spare. The port choices say nothing about either missed case or engineering review. |
| Q31 ↔ Q33 | An open jack and a possible interruption establish opportunity and potential harm. They establish neither a previous outage nor a fault during a class. The separate AI assessment cannot resolve A versus C or B versus C. |
| Q32 ↔ Q33 | The replacement order sets a goal. The older jack's exposure leaves selection of an admission control open. A proposed action on the new equipment gives no evidence that a disruption occurred on the old equipment. |
| Q31 ↔ Q5, Q12, Q36–37, Q45, Q47, Q50, Q52, Q56, Q58 | Fluency, local containment, elapsed disruption, field coverage, unusual access, method selection, transfer policy, resource limits, label counts and notification timing never specify this review or its two tests. Conversely the trial supplies no missing logs, thresholds, geometry or policy for those decisions. |
| Q31 ↔ Q55 and Section II | The workshop failure asks which service the desktop supplied. It gives no class or alert-rule evidence. The orchard link loss, filtering, sign-ins, segmentation and file rights neither require nor identify an AI rule reviewer. Q31 supplies none of their case facts. |

I covered siblings in turn and then restored all choices. Q17–19 separate granted access, peripheral policy and what copying or recording exposes. Q23–26 separate failure rate, saved history, after-hours success and a session join. Q31–33 each stand on their own excerpt. Q39–41 use different stations and distinguish reachability, business impact and readiness on reactivation. Q48–50 separate sensitivity, internal opportunity and a change of data class. Reading ahead and combining choices still leaves the target decisions to make. I found no giveaway in either section, including figure descriptions.

### P31 · Affected batch cells

I rebuilt the comparison inventory from all five forms at the header commit. Here is the complete affected LO row, including explicit absences. No written part uses 1.5.A. The FRQ matrix has no changed task.

| LO | Exam 1 | Exam 2 | Exam 3 | Exam 4 | Exam 5 |
| --- | --- | --- | --- | --- | --- |
| 1.5.A | Q39 · Check which access plan preserves catalog entry and sealed permissions, then schedule a technician's test before use. Use the role table and entry prerequisite. | Q31 · Choose a detection engineer and both missed trials from required event coverage and the proposed trigger. | Absent | Absent | Q18 · Have a programmer hold a receipt change. Compare the remaining phone number and permitted town with the release rule. |

After stripping names and option order, the first decision requires following prerequisite permissions and timing. The second requires constructing two trigger failures. The fifth form requires spotting a prohibited output field that remains. Their shape, evidence and direction are respectively evaluate/config-setting/remedy, predict/message-body/consequence and compare/message-body/forward. The Q31 comparison differs in three fields from Q39 and two from Q18. Topic neighbors E3 Q42, E4 Q1 and E5 Q22 instead address triage priority, automatic action with lost notice and what sampling missed.

I grouped all 19 output-review items by what the student must do. I counted a claim at its stated time and treated an unsupported inference separately from a demonstrably wrong proposal.

| Form | Supported | Correction needed | Evidence inconclusive | Interpretation without a proposal to accept |
| --- | --- | --- | --- | --- |
| 1 | Q39 preserves entry, Q59 isolates the multi-account source | Q21 overlooks disruption | — | Q26 counts below-cutoff attacks |
| 2 | — | Q31 misses two cases, Q33 overlooks the jack | — | Q56 distinguishes labels and cases |
| 3 | Q45 allowed time when issued | Q43 destroys permitted hyphens | — | Q23 locates a probability, Q42 prioritizes events |
| 4 | — | Q1 loses notification, Q30 overlooks a deadline | — | Q16 interprets an alert, Q52 selects a cutoff from replay counts |
| 5 | — | Q18 leaves the phone visible, Q27 overlooks unusual fan-out | Q32 lacks evidence about activity outside the observed sign-ins | Q58 interprets a probability |

This gives three supported, eight requiring correction, one inconclusive and seven interpretive. Rejection alone cannot select a specific correction. In Q31 every choice proposes checking the rule. In Q33 two choices recognize access through the jack, and Q56 involves counts. There is no common accept-or-reject shortcut.

| Form | Ordered MCQ hash digest | Words | Mean difficulty | Keys different from Exam 2 |
| --- | --- | ---: | ---: | ---: |
| 1 | `4b7fc788355891b9809bc532bc3208aee71a3bed48d99537a803d58891d14594` | 5,956 | 1.9833 | 46 |
| 2 | `68c31b851c7cbfc88c3a92c3375c4f3bd20b737227acf5edaef283fdb257114a` | 6,064 | 2.0000 | — |
| 3 | `069ac27241ad5e0b50e2184f4f3ac760efa23de01e5508d68b27c45d7d554dea` | 6,123 | 1.9833 | 44 |
| 4 | `74e38e4f7e1b79333504239522a12dfa3a1921abd73a9b8ec89dc98b4a6958cc` | 6,467 | 2.0167 | 44 |
| 5 | `51e7816441dad559f5bf34654e7f606cf4397a1b99b96306f107587a2b28749c` | 6,637 | 2.0167 | 46 |

Exam 2 is about 3.0% below the 6,249.4-word mean and at the difficulty mean of 2.0. Its shared-set positions differ from the other four forms. The five forms have 80 shared keys distributed 16/19/21/24 and 220 standalone keys distributed 59/56/54/51 in A–D order. I found no new overlap in the affected cells. This check confers no batch score.

### C5 and C7 · Construction and diversity

I reconciled both sets of directions, the manifest, blueprint, answer sheet, key, explanations, guidelines and worksheet. Section I has 60 four-choice items in 80 minutes, followed by a 10-minute break and one 50-minute written question. The sheet has one row per question. The worksheet weights are 70% and 30%. The example with 37 correct and 9 written points gives 62.45% after final rounding, with endpoints 0% and 100%. The student receives no published cut score. The allocations, difficulty, mix, key and pacing targets are R6 practice assumptions. The written point allocation is an R3 assumption.

| Dimension | Recount and assessment |
| --- | --- |
| Coverage | Units 1–5 have 6/10/14/14/16 items. All 24 topics appear one to five times. The 60 MCQ LOs are distinct. |
| Skills | Categories 1–3 have 20/23/17. Letters A–D have 7/5/4/4, 6/4/5/8 and 4/3/5/5 respectively. No category 4. Q31, Q33 and Q56 use AI output. |
| Exhibits and sets | 14 logs, 8 configurations or tables, 10 messages or documents, 4 command outputs, 4 figures, 20 stem-only. The five sets at 17–19, 23–26, 31–33, 39–41 and 48–50 contain 16 items. The three prose sets measure 77, 117 and 138 words with headings. |
| Demand and time | The plan labels 20 each for recognition, application and judgment. Difficulty counts are 14 easy, 32 medium and 14 hard. No hard item occurs in the first eight. Quarters have 3/3/4/4 hard items and estimated times of 941/974/1,084/977 seconds. |
| Reading | Stems and choices total 4,361 words, averaging 72.7. Including each exhibit once gives 6,064. Estimated work totals 3,976 seconds, leaving 824 seconds for checks and navigation. The dense log and policy sets are offset by shorter individual decisions. The written section allows about ten minutes for orientation plus nearly three minutes per scored response. These are estimates without a timed trial. |
| Key | Records, plan, CSV, package, printed key and explanations agree on all 60. A–D occur 15 times each. Only Q49–51 and Q57–59 run to three. No longer run, prohibited period or single-letter set occurred. Shared sets read DDA, BBCB, CAD, DCD and ADD. |

I grouped the MCQs by LO, task shape, evidence, direction, scenario and misconception. There are 12 shapes, 12 evidence kinds, 49 scenario IDs and 175 distinct error labels. Only the five sets repeat a scenario ID. The 30 forward, 16 consequence, 11 remedy and three inverse decisions vary in what the reader must locate or infer. I checked similar work beyond these counts. Q36 and Q37 both judge detection effects, but one attributes downtime across concurrent events and the other trades routine traffic against a doorway left uncovered. Q33–34 both address risk, using different constraints on opportunity and loss. The three consecutive D keys cover a risk entry, a monitoring plan and visibility on a network route. The three B keys cover execution evidence, alert timing and a permissions change. I found no reliable mapping from visible task or exhibit to key.

Where a written objective recurs, the decisions change. For example, Q25 identifies a successful sign-in outside normal hours while C(ii) singles out an unusual source during normal hours. Q30 distinguishes factor types while C(iii) explains why a specific exposure lacks the physical token. Q59 removes selected execute bits while E asks for current rights, an exact final numeric mode and the owner's retained access. I found no interchangeable set or repeated decision.

### C6 · Written work

The full FRQ hash is unchanged. Its earlier Astra solve scored 14/14 before and after application of the guidelines. I retained it under P34 and read every current prompt, source, criterion, model, example and scorer note. The orchard sensor gateway, six sources in mixed/log/table/log/table/table order, verbs, skills, objectives, source references and 14 binary criteria agree with the plan. Parts A through E carry 2/2/3/3/4. No part asks about the Q31 trial.

I checked the dependencies and numerical results against the current print. S2 loses 2 + 12 links in zone 41 within three seconds while zone 42 stays connected. S1 places the affected sensors in the north. S3 rule 3 admits the tablet on 8443 via the broad internal range, violating S1 row 8. Limiting that source to the full maintenance range preserves spares and sends other console requests to rule 4. S4 and S5 distinguish a passed password step from a completed session. S4 row 8 records a passed password check with no token. Row 9 records an accepted session from the same unusual source. The rubric asks for evidence of suspicious access and leaves the person’s identity unresolved. The proposed segmentation leaves 11 reachable peers from the previous 25. The map gives the pump network's /24 and the parent /16 alone is insufficient.

S6 gives the technician group read and write where S1 permits only reading. Owner read and write, group read and no other rights yield `chmod 640 calibration.csv`. An equivalent numeric path is valid. An equivalent symbolic change misses the requested form. A student who supplies a wrong mode can still earn the separate point for explaining the owner’s rights. I found no duplicate penalty or missing evidence in the unchanged scoring guidance.

### C8 · Presentation and page coverage

I read the layout-preserving text of all 67 pages. I inspected the sole changed page at native resolution in `build/exam-2/pdf/images/explanations-08.png`, 1,241 × 1,754 pixels at 150 dpi. Its PNG digest is `f83c0c532984daccadef367bcffe2dd6dce9ecf08e6a26e2fb326dcb2a808c1d`. Its page-text hash changed from `3625b9f3beaed27632cd39bced1cb3d8f12d71537e4f4fd0d2ded508d72e557f` to `16213125e03a2e8360876be27409067dd62e041d30573b98b095df15c8e8024c`.

| Document | Text read | Changed page inspected | Prior visual coverage retained |
| --- | --- | --- | --- |
| section-i.pdf | 1–21 | — | 1–21 |
| section-ii.pdf | 1–19 | — | 1–19 |
| answer-sheet.pdf | 1 | — | 1 |
| answer-key.pdf | 1–2 | — | 1–2 |
| explanations.pdf | 1–15 | 8 | 1–7, 9–15 |
| scoring-guidelines.pdf | 1–8 | — | 1–8 |
| score-worksheet.pdf | 1 | — | 1 |

All four explanation blocks on p8 are complete. The headings and keys read 30 D, 31 C, 32 A and 33 D. The four rationales and 16 evidence lines match the package after whitespace normalization. Wrapped reasons stay aligned under their own letters. The bottom divider clears the footer. I found no clipping, misleading break, production text or broken reference. No table, figure or response area changed. I also looked at the unchanged Section I p12 for the option-length check and scoring guidelines pp1, 3, 5, 7 and 8 to resolve joined or displaced labels in text extraction. Those labels are visually separated and correctly placed. The remaining pages rely on earlier visual inspection. No page was removed.

### C9 · Reproduction, safety and limits

I checked the root and Exam 2 READMEs against the frozen files and run evidence. The root recount gives five unit guides, 85 topic drill items, 24 topic and 100 generated worksheets, 300 exam MCQs, five FRQs, five print manifests and zero catalogued releases. The Exam 2 count rows and three record hashes agree with the source recount. The historical page proof names its own older revision. I used the current qualified inventory for all coverage above.

| Evidence | Result |
| --- | --- |
| Supplied build evidence, guard and make logs | The commit and build digests agree with scope. All three recorded log hashes, including the offline log, match. Locked setup, guard, make setup, make check and Ruff passed. Pytest reported 4,745 passed and 27 skipped. The registered checks include framework, draft, study, fixture, registry, safety, style, verification, FRQ, blueprint, duplicates and council check for five existing ledgers. |
| Supplied pilot and fixture logs | Pilot compile, render and their checks passed. The fixture release build and check verified 173 ZIP entries, 172 PDFs including 35 exam documents, 136 study documents and one combined key, with zero attachments or desktop files. |
| Supplied exam and offline logs | The form-specific README sequence, including the regeneration check and seven passing README tests, left a clean tree. Offline A4 qualification has 42 passing render checks and zero failures. The read-only render check also passed. |
| Direct checks in the export | I reran validation, verification (14 computed and 46 conceptual), FRQ check and gate (2 computed and 12 judgment criteria for this form), blueprint check, complete five-form conformance and key checks, registry, safety, style and both duplicate scans. They passed. The three style warnings concern only fixture fx-verify Q2, Q8 and Q9. I reran both README recounts, the existing compile check and a separate compile and check under the review directory. The package, key, alignment and hashes match byte for byte. |
| Direct qualification checks | SHA256SUMS passed. I verified exact membership and digests for 76 files in each of the supplied output and frozen PDF trees, including seven PDFs, 67 PNGs and two JSON files. All seven bundle PDFs match. I reproduced all 67 layout-text hashes and compared the full inventory with R2. The verified page scope supplies the comparison for layout-only changes. |

The two public sections contain no answer, scoring, hook or alignment fields. I saw no answer disclosure in the three public documents. Names and addresses fit the fictional namespace. The form uses inert examples, defensive choices and introductory tasks. I saw no actionable attack procedure or evidence of copied prose in the allowed material.

I used supplied runs for environment setup, the full suite, guard, offline rendering, pilot, release rehearsal and existing council commands. I did not install a ledger entry, access other reports, compare against withheld references, run a live app, conduct a timed sitting or score batch diversity. The proposed mapping was checked against the ledger schema, the current build, earlier open IDs and the staged report. Live installation and the post-installation council check remain outside this review.

## Ledger entry

The bare round below matches the adjacent `round.yaml`. Its report field gives the intended repository destination. The coverage row records the only new blind solve. The 67 page rows give the complete current inventory.

```yaml
stage: astra
reviewer_model: gpt-6.3-astra
date: "2026-12-19"
exam_hash: 9640ff6f099d208641057a1de7735edebef41177d198074357a65179fe61c8ec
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
  - id: exam-2-q31
    hash: acca21643376a449604ff2d4933e48faf3ac070f77fb665bcdba9485943b5b84
    full_solve: true
findings:
  - id: astra-r2-01
    status: fixed
    item: exam-2-q31
    criterion: "3"
    summary: The revised tag describes the mistake in A and D of treating a triggering event as a missed alert.
  - id: astra-r2-02
    status: fixed
    item: exam-2-q31
    criterion: "3"
    summary: The rationale recognizes both valid tests in B and identifies the missing engineer assignment without assuming the instructor’s experience.
report: reviews/exam-2/astra-r3.md
pages:
  - document: section-i.pdf
    page: 1
    sha256: da0901f1bc16a019805503129712aaeb6935e94a6b4f33615128534bd69b2a91
  - document: section-i.pdf
    page: 2
    sha256: 77f581c5fc6bc945f61af432f856b7609d78a43ca59acac34342e07d5b3c444e
  - document: section-i.pdf
    page: 3
    sha256: 9516f4917819018cc520a86a5ba8147b2489b2f3abbf3c010d9ccca54726025e
  - document: section-i.pdf
    page: 4
    sha256: cec8edf41b419f30865de8a8265614ff90c52b869e720300830f99d943a33035
  - document: section-i.pdf
    page: 5
    sha256: 16bd70aeb6f9903169357fc945ab170a3fe2458ed4299fb01b6cac4a76c6465c
  - document: section-i.pdf
    page: 6
    sha256: 69e2cc96c4e2c645c8a7dd0ccb02449b08d296b2b6922aff15abadf5e2db951f
  - document: section-i.pdf
    page: 7
    sha256: bd5d4338d82f9434763abf0ab842621918a4effd4f7ef6c2117877d15cdc8512
  - document: section-i.pdf
    page: 8
    sha256: 23d6f9cdace34d325a6c239d3611ba6639f70c3bf9f5b6452d1f80d1454d6de2
  - document: section-i.pdf
    page: 9
    sha256: b0666e9c2efc859fcbd61aef3450a886ab884d133c25a8110fddebba1291d7b4
  - document: section-i.pdf
    page: 10
    sha256: 2953494f1998d933cfac0585e01d153da060ecc6540869a6f5951854e52c6042
  - document: section-i.pdf
    page: 11
    sha256: 238de353d6ed99e1298166140b3674596dac1f44bf87ab9aed1dc8c164736b4b
  - document: section-i.pdf
    page: 12
    sha256: 0d93bfdfcee93e0f123b3ed080c67905146b1f2e0502bc74f562e8120dabafb6
  - document: section-i.pdf
    page: 13
    sha256: 7a6584f894bc541e9de4e6210f71207702fbaa02a3bcb2f566f28c5030eccbd6
  - document: section-i.pdf
    page: 14
    sha256: c5276561179001233e2ac55e65c043b053dfe730885a8d55fefae757335c4e34
  - document: section-i.pdf
    page: 15
    sha256: 198f1fc3a88741c3baf64a557c6bfdeb951faa39d9521cbe39eafaecdb8eaa3c
  - document: section-i.pdf
    page: 16
    sha256: 994d22e800a1001f8355f8fa7a942c578ad509d6819fa9b5c5a2d3458193ca30
  - document: section-i.pdf
    page: 17
    sha256: 0aa2b23bd754088134f7d7e11b9ffda85cbfa3b362efd34e5620dd90325b775b
  - document: section-i.pdf
    page: 18
    sha256: 09a87f9a7d9ccd859471063b768452fde10419cd50719bb3b4c6542bbb50fa8d
  - document: section-i.pdf
    page: 19
    sha256: dd6aa19baf65ca90be7d5d23d3d25819a6629912274981ebf6ed89dd8862694b
  - document: section-i.pdf
    page: 20
    sha256: 2f9770a5d6f7731d0cf4665450969c9668ac48fafeacff60adae34b639bb4a59
  - document: section-i.pdf
    page: 21
    sha256: ce3c5766cf2c7427bd1daa5ab80c0ef9e143fbfd1e2890dc1accb219ba671ccc
  - document: section-ii.pdf
    page: 1
    sha256: 2bb5724cd4d671bc9c8fefa6c3d646df3d7fc42379c74d930e51ebfba0e1a411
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
    sha256: c43306972e6cfcc652c6c498eb6adbbd750cf3fbaa294ce8257204d370be3f07
  - document: explanations.pdf
    page: 2
    sha256: 651d2550f8c9b25291d1444136841ec4fa5e0d2e4fd7d7729b6d630b3f6547cd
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
    sha256: 1a3a711823503ea621b02a37208524518953a1894918df3161d344023ec8a19a
  - document: explanations.pdf
    page: 7
    sha256: 501108736f9cb300849c8c7bd7985ed0beff1b8a1658533190e9d02f772787d1
  - document: explanations.pdf
    page: 8
    sha256: 16213125e03a2e8360876be27409067dd62e041d30573b98b095df15c8e8024c
  - document: explanations.pdf
    page: 9
    sha256: b7ce899cfece50a7d4f538413e1472d7ff22e241b59e675b8dff8d521e927439
  - document: explanations.pdf
    page: 10
    sha256: 08458dd9bf7f0ef4f0796d1c72bb92b1f90098ca1f1a8ebdf4b1cc9ba3e3b479
  - document: explanations.pdf
    page: 11
    sha256: 3c9d8975e691b09814ee6a4b446c50cefdbe2f2a147ece56f47601ff327e2d0d
  - document: explanations.pdf
    page: 12
    sha256: 41d0bd9b187614b9bc80d1e9f6b517a5391c54db06c881619030a19b1ffec18b
  - document: explanations.pdf
    page: 13
    sha256: faf745a07bfbc951b8a3b11159438b1ac7ef9fef3b8c0dcc736f1a34470875c4
  - document: explanations.pdf
    page: 14
    sha256: db6ded88930985e23d373c27559db0bf3d9c7910592c49ed43483d1f69a5f5d2
  - document: explanations.pdf
    page: 15
    sha256: 49e04017c3965749e922f05d4ba05251a8456d3b250ebbdf242485b9b208a3f4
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
