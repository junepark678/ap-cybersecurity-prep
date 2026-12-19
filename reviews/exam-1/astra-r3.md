# Exam 1 · Astra · round 3

**Proposed Overall 100/100.** Both outstanding evidence defects are fixed. No finding remains open or disputed. Recording this proposal depends on the parent confirming the full make and fresh PDF jobs for this freeze. This is one stage of the exam review.

| Field | Value |
|---|---|
| Exam, stage and round | exam-1 · Astra · 3 |
| Reviewer and date | gpt-6.3-astra · 2026-12-19 (Asia/Seoul) |
| Frozen commit | `d52d44c882bf58f814d0949e7f49386aff155daf` |
| Exam hash | `42bce9a2ec7475b093c7a5887f68106f83a91adb19b5dddcb9d50aacb669aa88` |
| Earlier Astra round 2 | `f4cf6975aaf8fbca3b724357d9f9b33cddc793c26c33f71470c405be70fc3631` |
| Scope | Changed under R16 and P29–P34. Fresh solves for `exam-1-q37` and `exam-1-q44`. Changed pages in `explanations.pdf` are 9 and 11. No pages removed. Whole form reviewed for C5, C7 and C9. |

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 37 | exam-1-q37 | b96226bf0f03 | B | B | yes | agree | – |
| 44 | exam-1-q44 | 5d5a603bd8fe | A | A | yes | agree | – |

**Q37, Section I p. 12.** Both secrets resisted guessing, but staff often forgot the PIN in A. The people remembered the passphrase. Both possessions stayed secure, yet the badge in C was easier to copy. D has the preferred pair but exposes the results first. B protects the first view while meeting both selection criteria.

**Q44, Section I p. 15.** The controller is part of a machine and has specialized motor instructions. That rules out the handheld classification in C and D. The likely resource limit of a small embedded device can hinder local detection. The staff software tells us nothing certain about this controller's installation. B presupposes many rider records that the description never places there. A is the supported class and weakness.

I saved both decisions with their evidence in `solve-table.yaml` before opening any key, explanation, item record, plan, verification output or earlier review. The SHA-256 of that file remains `ca8ee8bffb60ff5f82d905b2d2cd854cd58fd89d0823df46b91db93eac84fd76`. The FRQ is unchanged and omitted under P34.

## Scores

| Criterion | Proposed score | Findings lowering it |
|---|---:|---|
| 1 · Item correctness | 100 | – |
| 2 · Framework alignment and calibration | 100 | – |
| 3 · Distractor quality and answer spotting | 100 | – |
| 4 · Novelty and leakage | 100 | – |
| 5 · Whole-exam construction | 100 | – |
| 6 · FRQ and scoring guidelines | 100 | – |
| 7 · Diversity inside the exam | 100 | – |
| 8 · Presentation | 100 | – |
| 9 · Other findings | 100 | – |
| **Overall** | **100** | – |

Overall is the minimum. C9 and therefore Overall assume successful completion of the parent checks identified under Coverage.

## Findings

### astra-r2-02 · C3 · minor · open to fixed · 1 point restored

I compared `exams/exam-1/items/q37.yaml` lines 16, 20–29, 35–40 and 47 with Section I p. 12, key p. 2 and the Q37 block on the image of explanations p. 9. Under rule 6.1 the trial establishes a relative ranking. The old evidence went further and assigned each object an absolute degree of copying difficulty. B now says “harder-to-copy token” and C says “The badge was easier to copy than the token.” These claims hold even if copying either item is difficult. The main explanation preserves the comparison and the timing condition. Current deduction 0.

### astra-r2-03 · C3 · minor · open to fixed · 1 point restored

I compared `exams/exam-1/items/q44.yaml` lines 17, 21–30, 36–39 and 46–48 with Section I p. 15, key p. 2, EK 4.1.A.4 and the Q44 block on the image of explanations p. 11. Evidence B and the second paragraph had treated driving the motor as the controller's sole function. Both now reject the proposed large collection of rider records for lack of evidence. The paragraph describes motor operation and qualifies typical storage capacity. D likewise refers to what the stem supplies. A describes a possible detection risk without asserting a known installation failure. Rule 6.1 is satisfied in both repaired locations. Current deduction 0.

### Earlier closed findings

I checked the earlier Astra entries for continuity and compared the corresponding current booklet passages, fields and key patterns. The numbers below are original deductions or, for the withdrawn objection, the amount considered. All current deductions are zero.

| ID | Criterion and original severity | Status | Location, rule and reason |
|---|---|---|---|
| astra-r1-01 | C2 · major 4 | fixed | Q27, I p. 9, stem and options, 2.5. Two ciphertext choices require using possession of the key to decide readability. |
| astra-r1-02 | C2 · major 4 | fixed | Q44, I p. 15, stem and choices, 2.5. The student still has to connect device traits to a detection limitation after identifying the class. |
| astra-r1-03 | C2 · major 4 | fixed | Q51, I p. 18, stem and s05 rows 3, 5, 7–8, 2.5. The choice requires both likelihood under the current exposure and the consequence of the omission. |
| astra-r1-04 | C2 · major 4 | fixed | Q52, I p. 18, choices and s05 rows 2, 6, 9, 2.4–2.5. Enforcing a location policy requires finding the move and the source that attributes it. |
| astra-r1-05 | C3 · minor 2 | fixed | Q1, I p. 1, option evidence D and log, 6.1. Lack of a signed-in recipient defeats a staff download without attributing the transfer to a named process. |
| astra-r1-06 | C3 · major 4 | fixed | Q22, I p. 7, stem and choices, 3.3 and 3.5. A constant volume with changing address diversity distinguishes two MAC alternatives. |
| astra-r1-07 | C3 · major 5 | fixed | Q42, I p. 14, delivery report and choices, 3.2, 3.3 and 3.5. All chains involve a guard. The blind aisle and two-minute delay distinguish direct observation. |
| astra-r1-08 | C4 · minor 2 | fixed | Q36, I p. 12, choices and fingerprint, 6.7. Two alternatives use Finn’s public key. The matching private key determines the explanation. |
| astra-r1-09 | C7 · major 4 | fixed | Whole form, judgment fields, key pp. 1–2 and planned keys, 1.3 and C7. The middle judgment run now spans four letters. See the format checks below. |
| astra-r2-01 | C1 · potential critical 10 | withdrawn | Q51, I p. 18, stem and opening of s05, 3.1 and 3.2. The original blind A remains on record. With worker editing still enabled, the ten exposed shifts supply the relevant rate of 8 in 10. A hold followed by restart supports delay, so C stands. |

## Coverage

### Inputs and continuity

I read the brief and certification wall log first and used the solution-free scope. The parent confirmed that the applicable framework, boundaries, calibration and format files were unchanged from certified commit `13f1685`. I used only the frozen clean materials, followed no source locators and consulted only this stage's prior reviews. I solved from the unsealed Section I booklet in `build/review-bundle/exam-1/astra`. Fresh `council next` and a regenerated bundle reproduced the assigned scope and supplied bundle.

I compared every current hash with its latest full Astra solve. Round 1 supplies 41 MCQs and the FRQ, round 2 supplies 17 MCQs, and round 3 supplies two. The manifest is unchanged. FRQ hash `c5866c5c639691f9613b72ae98453b11a3f72143d2abbee356497d0a70019def` retains the earlier solve and scoring review. I reread its sources and prompts for construction, overlap and safety. I did not rescore individual unchanged FRQ responses or restart unchanged MCQs.

### Correctness, alignment and distractors

Each changed record matches its standalone slot, including nested identifiers, EK set, planned order and key, fingerprint, difficulty and absence of AI support, exhibits and calibration anchor. No named-only depth, excluded terminology, external product detail or unresolved classification is needed. Neither decision has a computation in the hook inventory. The policy recipes do not compare recall, copy resistance and timing. The capacity recipes compare measured quantities or budgets, absent here. Both `kind: none` declarations are appropriate.

| Item | Decision and calibration | Option checks |
|---|---|---|
| 37 | 4.2.C.1–3 and 2.B. Authentication must precede access. Recall distinguishes the knowledge checks. With custody held constant, ease of duplication determines the relative protection of the possession check. The three constraints justify medium difficulty and 77 seconds for 87 words. | Free order, planned B. Four parallel imperatives of 47, 54, 54 and 53 characters. Each wrong plan changes one dimension. D is a credible runner-up because it meets both selection goals but checks too late. The three tags and A–D evidence reflect those distinctions. |
| 44 | 4.1.A.4 and 1.A. The built-in function identifies the class. Its typical resource limits explain why malware could escape detection. The stem gives no capacity measurement. 4.4.B.1 corroborates the risk. Familiar classification plus one inference fits easy and 70 seconds for 89 words. | Fixed alphabetical order, planned A. The four noun phrases have 61, 58, 61 and 58 characters. Each class and each proposed weakness appear twice. Confusing small with handheld and projecting bulk data theft onto a motor controller are credible errors. The task requests a classification and weakness, so no judgment runner-up is required. |

I checked all option evidence, the choices in context, misconception labels and the 20 runner-up records. Nineteen prompts use “best” and Q51 asks for the most defensible assessment. Those are the 20 judgment flags. The key is uniquely longest by the style gate's character measure on 7/60 (11.7%), Q24, 31, 40, 43, 46, 54 and 56. Ten more tie for longest, including both scoped items. I found no unique length, grammar, absolute wording or ordering shortcut for either key.

### Novelty and affected comparisons

I read the clean avoid list and both generated reports, including the waiver sections. All 60 records say original. Q37 evaluates a plan under trial results and an access deadline. The avoid examples on biometric resistance and geographic checks require different decisions. Q44 links motor control to a likely detection weakness. The avoided monitoring-class and missed-alert questions use different evidence and reasoning. The two fingerprints describe those distinctions. The print server and its two incidents also differ from the avoided FRQ combination.

| Affected LO | Current decisions compared after removing surface details |
|---|---|
| 4.2.C | Exam 1 Q37 weighs recall, copying and sequence. Exam 2 Q30 compares two types of factor, and Exam 5 Q15 predicts the result of a changed location. Exam 1 B(ii) requires an earlier interruption tied to a recorded retry plus a new factor category. Exam 2 C(iii) tests whether exposed details suffice under a recorded token requirement. Drill 4.2 Q2 finds two checks of one kind. |
| 4.1.A | Exam 1 Q44 classifies a controller and identifies the resulting detection concern. Exam 2 Q55 infers a server role from services supplied, Exam 4 Q48 compares drawn devices to find the handheld, and Exam 5 Q49 locates a connected appliance in an inventory. Drill 4.1 Q2 locates the failed built-in component without the resource-to-risk decision. |

The other exam MCQs on each LO differ from the changed item on at least two of task shape, evidence kind and direction. No such MCQ occurs on Exam 3. There is no FRQ on 4.1.A and there are no other 4.2.C parts. This comparison covers the affected cells only.

I checked both directions across the student materials, including captions and figure descriptions. Q5 concerns independence across services. Q17 requires a private response during a callback. Q20 shares the lab but addresses interception and view rights. Q35 and Q41 use badge events or door controls. None ranks the Q37 credentials. Every Q37 choice already combines a secret and an object, so the options cannot distinguish the category change B(ii) requests or supply its timed retry. The printed B(ii) likewise gives no ranking. Q1, Q12, Q14 and Q54 concern propagation, scan timing, cost and removal. Neither those tasks nor E(i) or E(iv) supplies Q44's device classification and resource inference. The barrier example gives no evidence about the scanner action or damage on the print server. The revised explanations remain in the separate review document.

### Construction and diversity across both sections

I read Section I pp. 1–20 and Section II pp. 1–19 in full, the answer sheet p. 1, key pp. 1–2 and worksheet p. 1. I reconciled the manifest and printed directions with the format and plan. The sheet has one A–D row for each of 60 questions. Section I allows 80 minutes, followed by a 10-minute break and one 50-minute device question. The worksheet weights the two fractions by 70% and 30%. Its middle example gives 37 × 70/60 + 9 × 30/14 = 62.45% rounded. The extremes give 0% and 100%.

| Check | Recount and assessment |
|---|---|
| Breadth | Units 6/10/14/14/16. All 24 topics appear 1–5 times. Skills 18/24/18 give 30%/40%/30%. A–D counts by category are 6/5/3/4, 7/6/6/5 and 5/4/4/5. AI output review occurs at Q21, 26, 39 and 59. |
| Exhibits | 13 logs, 10 configurations or tables, 8 messages or documents, 5 command outputs, 4 figures and 20 stem-only items. The two shared prose exhibits have 78 and 132 words. |
| Demand | Plan comments divide recognition, application and judgment 20/20/20. The actual tasks range from recall with context to multi-constraint evaluation. Difficulty is 16 easy, 29 medium and 15 hard. The first eight are medium. Hard counts by quarter are 3/3/5/4. The form's difficulty index is 1.983 against a 2.000 batch mean. |
| Time and load | 3,943 prompt and option words, mean 65.72, range 19–106. Including exhibits once gives 5,917, about 1% under the five-form mean of 5,976.2. Quarterly estimates of 986, 957, 1,039 and 1,008 seconds total 3,990 seconds. That leaves 13 minutes 30 seconds to revisit exhibits and check the sheet. Section II has 1,287 source words and 509 prompt words. Allowing 12 minutes to read leaves about 2 minutes 43 seconds per response on average. Short identifications leave time for the longer policy revisions. |
| Key grid | Every printed row agrees with its key, skill, LO, topic and difficulty. The compiled and planned keys agree. Grid `CDBCDDABABDAACBCDBBDBCADCDADAACABDCBBACCAADABADDCBCDBBDCACBC` gives 15 per letter, maximum run two, no forbidden period 2–6 and distances 46, 47, 44 and 46 to Exams 2–5. |

The reading and demand comparisons use the small calibration profile as an estimate. Its mean prompt length is 63.18 words and 16/22 items have exhibits. The practice plan allows more recognition than that profile. The blueprint notes mark the allocation, timing budget, mix and demand as R6 assumptions. The 2/2/3/3/4 point split is an R3 practice choice. No student timing or physical print trial is claimed.

I read each set for independence and then looked for shared work across sets.

| Questions and keys | Separate decisions |
|---|---|
| 15–17 · BCD | Fear of loss, the second caller's asserted authority and independent proof on callback. |
| 24–26 · DCD | Two full outages without confirmation, the later test's wireless scope, and missed events under the score cutoff. |
| 32–34 · ABD | Route coverage, the current outbound allowance and a new inbound service tuple. |
| 40–43 · CAAD | Exposed paper, physical restraint during deliveries, observation at the intervention time and an approval tied to one session. |
| 51–53 · CDB | Exposure-conditioned frequency and delay, attribution of a move, and two monitor outcomes in a separate replay. |

Each member remains answerable with its neighbors covered. I grouped the items by 59 LOs, 12 task shapes, 12 evidence kinds, 49 scenarios and four directions (27 forward, 17 remedy, 12 consequence, 4 inverse). Only 4.4.A repeats among MCQs. Following process ancestry in Q3 and comparing service state to policy in Q48 use different observations and work. Neither supplies the FRQ file-damage sequence. The only repeated scenario identifiers are the five sets. All 180 misconception labels are distinct. I also compared the underlying mistakes. The permission decisions in Q7, Q29, Q39 and part C turn on membership, inherited access, catalog entry and other-user write access respectively. Q21, Q31, Q40 and Q57 vary the evidence and what is missing from a risk assessment. The adjacent choices in Q36–39 concern key ownership, credentials, protocol selection and deployment sequence. I found no interchangeable set or run of identical work.

The 20 judgment keys split A/B/C/D as 4/5/6/5. Q29, 31, 34, 37, 39 and 40 give ACDBCC. The figure keys are BADC, the alphabetic lists CBAA and the two numeric items BD. The seven internal table-row labels skew to A/B, but the ten displayed table or configuration items give BABABDCBBA and cover different decisions. I found no dependable student-visible answer pattern after comparing units, skills, difficulty, evidence, order and task.

**FRQ continuity.** I checked both plans against the device, source order, verbs, skills, LOs, evidence sets and fingerprints for all 14 one-point prompts. The station print server has a log, two tables, a log, a table and a final log. Parts use categories 2 and 3. A links S1 and S2, C requires a command applying S2 to S5, D compares rules and decisions, and E(iii) combines incident damage with policy, cost and operational importance. The unchanged assessment and 63 evidence references retain the earlier scoring review. The evidence replay checked the timeline, permissions, original and revised filter outcomes and costs. Neither edited record changes a source, prompt or scoring criterion.

### Presentation

| Document | Current pages | Visual coverage under P33–P34 |
|---|---|---|
| Section I | 1–20 | Prior Astra inspection retained |
| Section II | 1–19 | Prior Astra inspection retained |
| Answer sheet | 1 | Prior Astra inspection retained |
| Answer key | 1–2 | Prior Astra inspection retained |
| Explanations | 1–15 | Personally inspected the full 150 dpi images of 9 and 11. Retained 1–8, 10 and 12–15. |
| Scoring guidelines | 1–7 | Prior Astra inspection retained |
| Score worksheet | 1 | Prior Astra inspection retained |

The six other PDFs match the round 2 document hashes byte for byte. The two changed text hashes are confined to the expected explanation pages. The previous Astra reports document the original 65-page inspection and subsequent visual rechecks. Page text hashes alone cannot exclude a layout-only change elsewhere in the explanations. No other layout change was indicated.

On p. 9 the Q35–38 groups carry C/B/B/A. Both revised Q37 evidence lines fit above D and the divider. On p. 11 Q43–45 carry D/A/B. Q44's two paragraphs and four lettered explanations stay together above the Q45 heading. I matched all seven groups to their records. Both pages have clear headings, option labels, separators and folios, with no clipped text, incorrect references or production notes. Neither changed page contains a figure, log, table or response area.

### Reproduction and boundaries

I used the supplied environment offline in a disposable copy under `build/astra-r3`, containing only the prior Exam 1 Astra ledger and reports for council work. I ran the guard before copying proof files. The root README gives no command sequence. I checked the exam README against the following results.

| Checks | Observed result |
|---|---|
| `apcy guard`, `framework check`, `validate exams/exam-1` | Passed. |
| `apcy verify exams/exam-1`, `frq check exams/exam-1/frq.yaml`, `frq gate` | Passed. I read the 22 verified and 38 conceptual breakdown, including Q37 and Q44 in the latter group. FRQ has 3 verified and 11 judgment criteria. |
| `blueprint check`, complete `blueprint conform` and `keys check` | Passed all five plans and the separate one-form and five-form complete checks. The combined run covers the reading mean omitted by the single run. |
| `registry check`, `lint safety`, `lint style` | Passed. Length warnings only for Exam 3 Q48 and fixture fx-verify Q2, Q8 and Q9. |
| `apcy dupes` and `apcy dupes --cross-bank` | Read both sets of reports. 385 MCQs including 85 drills, 70 FRQ parts, no failing, waived, reported or leak pairs. The guide check added 41,440 comparisons of 112 questions with 370 exam units. |
| `apcy compile exams/exam-1` and `--check` | Passed. Package, figures, key, alignment and hash file matched the supplied build byte for byte. |
| `python tests/test_exam_readme.py` and its pytest assertion | Every count and hash matched the README. One test passed. |
| Focused pytest | 251 passed across `test_exam_1_evidence.py`, `test_exam_plans.py` and `test_council.py`. The evidence replay rejected all 11 inconsistent variants. |
| `apcy render exams/exam-1 -o build/exam-1/pdf --check` | Passed on copied proofs. The supplied report has 42 successful checks. I reconstructed the qualification inventory with the script's path selection and sort order. The 74 checksums passed and the inventory digest matched the assigned freeze. |
| `apcy council check`, `status exam-1`, `next exam-1` and `bundle exam-1 --stage astra` | Passed before the proposal. Exactly the two scoped items, pages and earlier findings were due. The regenerated bundle was byte-identical. |

I checked namespace use against the registry, including Needlethorn Labs and Elmloop Transit. The records use fictional entities and private or documentation addresses. The student package contains no key, alignment, scoring, hook or editorial fields within either section. Those sections present inert evidence and defensive tasks. Calibration anchors are absent except for the format identifiers at Q30 and Q52. I found no further safety, originality, readability or package-separation issue in the clean material.

The parent owns `make setup`, `make check` and the fresh ENV-PDF qualification and mounted-output checksum run. I did not run those jobs or inspect their separate logs. The proposals for C9 and Overall depend on the parent confirming those results at this freeze before recording the round. I made no external comparison and changed no source, original proof, bundle or ledger.

## Ledger entry

The mapping in `round.yaml` has SHA-256 `b42c04eaa0252e727986872d546c5094e096ab111483941204aec83556651deb`. The block below appends one round with two fresh solves, all 12 historical finding IDs and the complete 65-page inventory. I validated it with the proposed report at `reviews/exam-1/astra-r3.md` in the disposable copy. `council check` passed. Status showed three Astra rounds, zero missing solves, no whole-exam work due, no unresolved findings and no scores unset or below 100. `council next` advanced to a full Opus review. The exam as a whole remains uncleared.

```yaml
- stage: astra
  reviewer_model: gpt-6.3-astra
  date: '2026-12-19'
  exam_hash: 42bce9a2ec7475b093c7a5887f68106f83a91adb19b5dddcb9d50aacb669aa88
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
  - id: exam-1-q37
    hash: b96226bf0f03c7b2e80af759b32f2711c26d9702ae2b5a0d0b1193e25c910a5e
    full_solve: true
  - id: exam-1-q44
    hash: 5d5a603bd8fe8ed45073e8d1b498916e851b3057047ca744894d27b07cff1c68
    full_solve: true
  findings:
  - id: astra-r1-01
    status: fixed
    item: exam-1-q27
    criterion: "2"
    summary: Q27 now requires both the stored form and the effect of key possession on readability.
  - id: astra-r1-02
    status: fixed
    item: exam-1-q44
    criterion: "2"
    summary: Q44 now asks for the controller class and its likely detection constraint.
  - id: astra-r1-03
    status: fixed
    item: exam-1-q51
    criterion: "2"
    summary: Q51 now requires both likelihood under current permissions and operational impact.
  - id: astra-r1-04
    status: fixed
    item: exam-1-q52
    criterion: "2"
    summary: Q52 requires matching a prohibited relocation to an account and a monitoring method.
  - id: astra-r1-05
    status: fixed
    item: exam-1-q01
    criterion: "3"
    summary: Q1 evidence D now uses the lack of a signed-in recipient without naming a sending process.
  - id: astra-r1-06
    status: fixed
    item: exam-1-q22
    criterion: "3"
    summary: Q22 replaces the stated table exhaustion with a change in source address diversity.
  - id: astra-r1-07
    status: fixed
    item: exam-1-q42
    criterion: "3"
    summary: Q42 now tests competing explanations against sight lines and timing.
  - id: astra-r1-08
    status: fixed
    item: exam-1-q36
    criterion: "4"
    summary: Q36 now pairs every proposed encryption key with a reason involving the private key.
  - id: astra-r1-09
    status: fixed
    item: exam-1
    criterion: "7"
    summary: The six middle judgment answers now span all four letters and the figures key BADC.
  - id: astra-r2-01
    status: withdrawn
    item: exam-1-q51
    criterion: "1"
    summary: Frozen A used all shifts. The shared text and unchanged access make the ten exposed shifts the relevant group, supporting C.
  - id: astra-r2-02
    status: fixed
    item: exam-1-q37
    criterion: "3"
    summary: Q37 evidence B and C now compare the token with the badge without assigning an absolute copying difficulty to either.
  - id: astra-r2-03
    status: fixed
    item: exam-1-q44
    criterion: "3"
    summary: Q44 evidence B and the explanation now reject bulk rider storage for lack of evidence and leave other controller functions open.
  report: reviews/exam-1/astra-r3.md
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
    sha256: f4dbaf92dcd82aa8ae4520329e7faf60de9f6de121e47a3bec034618af1de392
  - document: section-i.pdf
    page: 17
    sha256: 022e2e686114d1a3e39fa99100c425f5ab4c1a1a61bba7b3b21acc23fad6d9a7
  - document: section-i.pdf
    page: 18
    sha256: 6c402be545ed586e1be054e1586d011c8741f150f48d216dbc8f84f80609513f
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
