# Exam 4 · Astra round 10

| Header | Value |
| --- | --- |
| Reviewer | gpt-6.3-astra, ROOM-CLEAN |
| Date | 2026-12-20 |
| Source | `9666f27708abadbf81ec8f7ffab4599a36c4d143` (#319) |
| Exam hash | `1f57bd8fce6127d9e5de47a42ba27c1c85c1068b5984568c308a523efcbcec80` |
| Scope | Changed under R16. Solve `frq` in full, inspect `scoring-guidelines.pdf` p. 7, reassess C5, C7 and C9 across the form. No pages removed. |

## Solve table

I saved all 14 answers and expected points from the Section II booklet before opening the scoring material or source records. The assignment disclosed the E(ii) short answer and the ruling in advance. That case was therefore known going in. I wrote an explicit retention clause in my own response and checked the shorter wording separately. The saved solve table has SHA-256 `687e18ba1bc702f769894ab225e7f231b788684d9c9dd8c07fcf09cea7704427`.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
| --- | --- | --- | --- | --- | --- | --- | --- |
| II | frq | c857d3425464 | 14/14 expected | 14/14 earned | yes | agree | – |

| Part | Before | After | Response and decisive evidence | Verdict |
| --- | --- | --- | --- | --- |
| A(i) | 1/1 | 1/1 | Suspect an evil twin. S1 row 4 shows 02:b3:5e:72:1d:44 on Cairnpath-Field. S2 row 1 approves only 02:54:c1:00:0a:01 for it. | agree |
| A(ii) | 1/1 | 1/1 | S1 rows 3–4 and 6–7 each show two simultaneous IDs under the camp name. One radio keeps its ID when it changes channels. | agree |
| A(iii) | 1/1 | 1/1 | Scan at setup, hourly during work and before departure at each site. Compare name and ID pairs with S2 each time and flag unfamiliar IDs using the camp name. | agree |
| B(i) | 1/1 | 1/1 | The incident fits offline dictionary guessing. S4 row 4 identifies the list, and row 5 places calculation during the session, excluding a precomputed lookup. | agree |
| B(ii) | 1/1 | 1/1 | S4 rows 1 and 5 place the comparisons on outside equipment against a copy. No sign-in request reached the laptop for logging or lockout. | agree |
| B(iii) | 1/1 | 1/1 | Choose (a) for separate random salts where row 2 shows none, and (b) because a minimum of 14 excludes the short choices in row 6 that row 3 permitted. | agree |
| B(iv) | 1/1 | 1/1 | Compare the hash of the submitted password to the saved digest. The one-way check contains no readable password. Row 6 has three matches and three entries without a match. | agree |
| C(i) | 1/1 | 1/1 | S3 mode 644 gives group read to kfoss and ealto, and other read to phan, lreed and camptech. All five exceed row 11. | agree |
| C(ii) | 1/1 | 1/1 | `chmod 600 survey.key` | agree |
| D(i) | 1/1 | 1/1 | S3 row 10 identifies the camp public key used for the sheets. Another reader of the corresponding private key could read confidential assignments. | agree |
| D(ii) | 1/1 | 1/1 | Only sarlen may read and write survey.key. Sol opens assignments and replaces the key. Kenji checks bearings against the site list and has no key duty at handover. | agree |
| E(i) | 1/1 | 1/1 | S5 row 6 matched rule 130. Its TCP destination port is 4443 where S6 row 7 requires 443. | agree |
| E(ii) | 1/1 | 1/1 | In rule 130 change only the port to 443, keeping all other fields as printed. Keep 110, 120 and 190 intact. | agree |
| E(iii) | 1/1 | 1/1 | Synchronization remains possible. S5 row 10 shows UDP 123 passing to 10.54.0.1 under 120. Keep row 9 blocked because S6 row 6 excludes 10.54.0.2. | agree |

The subtotals before and after scoring were A 3/3, B 4/4, C 2/2, D 2/2 and E 3/3.

## Scores

| Criterion | Score | Deductions |
| --- | ---: | --- |
| 1 · Correctness | 100 | – |
| 2 · Alignment and calibration | 100 | – |
| 3 · Distractors and answer spotting | 100 | – |
| 4 · Novelty and leakage | 100 | – |
| 5 · Construction | 100 | – |
| 6 · FRQ and scoring | 100 | – |
| 7 · Diversity | 100 | – |
| 8 · Presentation | 100 | – |
| 9 · Other findings | 100 | – |
| Overall | 100 | – |

## Findings

No new Astra findings. No open or disputed Astra findings entered this round. `astra-r8-01` and `astra-r8-02` remain fixed. The equivalent DNS replacement still earns, and E(iii) still explicitly requests an event or rule supporting the prediction.

**Follow-up on fable-r4-01 (C6, rules 4.7, 4.10–4.12).** The conflict is resolved in the current artifacts. Fable owns its ledger status. I checked the printed prompt on Section II p. 18, S6 on p. 5, the E(ii) record, the replay change and the rendered guidelines on p. 7. The instruction “Change the port in rule 130 from 4443 to 443” uniquely identifies the existing row and gives the only new value. Its action, source, destination, direction, protocol and position survive. The revised `e-ii-order` excludes missing new values, and the scorer note and fourth credit example explicitly accept this answer. An added rule must supply all fields. Nothing in E(i) is required to earn E(ii).

The four successful examples yield identical permissions through a full edit, replacement 140, moving DNS to 105 plus correcting 130, or the short edit. The four unsuccessful ones leave 4443 permitted, allow every port, put the replacement behind the deny, or lose DNS. The test checks the old port before changing the port column alone. The new assertions also cover the note and the distinction between additions and edits.

## Coverage

### Solves, evidence and scoring

I checked the full FRQ record against all six sources, 14 prompts, evidence citations, models, binary criteria, notes and 30 credit and 30 no-credit examples. The models earn 14. Each subpart stands on its own. A(i) requires the register alongside the scan, while A(ii) asks for two snapshots. The radio appears only at midday and in the evening. A channel change by the mast preserves its ID. The Sep 15 upload follows the Sep 14 survey. S4 separates the Sep 9 account backup, Sep 16 discovery, Sep 17 incident and subsequent review from the Sep 19 file check. Its six accounts reconcile with S3.

S3 starts at 644. Owner read and write sum to 6, and the two nonowner triplets become zero. Both symbolic examples reach 600. Mode 640 leaves group read. The custody decision survives any mistaken mode in C. S5 rows 1–10 match S6 rules **110, 190, 120, 190, 190, 130, 190, 110, 190, 120** respectively. Row 6 alone passes outside the service list. The 48-second interval between rows 9 and 10 supports the clock prediction without assuming successful delivery. The two packet checks and one mode check agree. The eleven remaining points require interpretation, selection, explanation or a complete policy description beyond a single packet or mode.

The certified framework, boundaries, format and calibration inputs match `13f1685`. Both plans match the verbs, source references, LO sets, skills and fingerprints. The scan log, host rules, outbound events and permission listing supply the needed fields. The service list supplies the network values. The decisions require no vendor syntax or extra protocol assumptions.

| Part | Basis in the clean index | Skill application |
| --- | --- | --- |
| A | 3.5.E.1 | 3.D reads the mismatch and recurrence, 3.B selects recurring checks. |
| B | 4.2.B.6, 4.4.D.5, 4.2.A.5–6, 4.2.D.2 | 3.D interprets incident evidence, 2.B pairs protections, 2.A explains verification. |
| C | 5.2.D.2–7 | 2.C assesses effective access, 2.D sets the mode. |
| D | 5.4.A.4, 5.2.C.1 and 5.2.C.7 | 2.A explains confidentiality, 2.D records least privilege. |
| E | 4.3.D.1–4 | 2.C judges the two decisions, 2.D specifies the corrected policy. |

### Whole form and carryover

I read both booklets, all 60 explanation texts, the four figure descriptions, all five shared stimuli with their items, the sheet, key, scoring material and worksheet. I checked the manifest, package, README counts, plans and hashes. The manifest and all 60 item hashes match Astra round 9, with a prior Astra full solve at each hash. Only the FRQ needed a new solve. Q18, Q20, Q25, Q29 and Q54 have the key as unique longest option. The grid matches the plan with 15 of each letter.

- **C4.** I read the avoid list and both generated reports. No duplicate, waiver or leak candidate appeared. The field laptop and incident pair differ from the excluded combination. Q15 identifies a log, Q19 compares state handling and Q38 sets a source range. None gives the upload edit, radio IDs or clock evidence. The other four FRQ plans address shadowing, source limits, reversed direction and a missing allow. The revised scoring changes no student text or batch decision.
- **C5.** The manifest and directions give 60 questions in 80 minutes, a 10-minute break and one 50-minute FRQ. The worksheet weights 60 and 14 raw points at 70% and 30%. The worked 37 and 9 case rounds to 62.45%. Units total 7/10/13/14/16 across 24 topics, skills 19/23/18 and difficulty 14/31/15. The first eight have no hard items. Quarter hard counts are 4/4/4/3. The 40 stimulus items use 12 logs, 10 configurations or tables, 9 messages or documents, 5 command displays and 4 figures. Four items review AI output. The 6,448 words and quarter estimates of 997/999/1,042/1,010 seconds leave 752 seconds for review. Six exhibits and 14 short responses look feasible in 50 minutes with time for cross-checking. Timing is an estimate. The split and design targets are R3 and R6 assumptions.
- **C7.** I grouped the MCQs by 59 LOs, 14 task shapes, 11 evidence kinds, 49 scenarios and 180 distinct misconception tags. Directions count 20 forward, 18 inverse, 11 consequence and 11 remedy. The repeated 4.4.D separates Q14's event cluster from Q53's chronology and B(ii)'s log coverage. Sets 16–18, 25–27, 33–36, 44–46 and 53–55 use revision history, source evaluation, overnight operations, wireless travel and an incident notice. Reading them separately and together showed independent decisions, with no repeated sequence of work or predictable keys by topic.
- **C8.** I inspected scoring guidelines p. 7 rasterized at 150 dpi. The full E(ii) block fits with all eight examples, evidence line, scorer note, lower rule and footer clearly separated. No clipping or broken text. The changed page hash begins `6a704eb359ef`. I verified that the other 68 page hashes match Astra round 9 and retained that visual coverage under P33. Those pages are Section I 1–22, Section II 1–19, answer sheet 1, key 1–2, explanations 1–16, scoring guidelines 1–6 and 8, and worksheet 1. No removals. The page-proof note describes the earlier expansion to eight guidelines pages.
- **C9.** The package separates keys, explanations, alignment and scoring under `answers`. Fictional identifiers, defensive scope, directions and language passed review. All MCQs carry original status and no calibration anchor.

### Verification

| Check | Result |
| --- | --- |
| Setup and README | `make setup`, root inventory check, pilot compile and render with both checks passed. Root counts match 5 guides, 85 drill items, 24 + 100 worksheets, 300 MCQs, 5 FRQs, 5 manifests and 5 catalogue entries. |
| Exam README | Validation, verification (11 computed, 49 conceptual), compile, compile check, recount, idempotent refresh and seven README tests passed. All three reported hashes match. |
| Plans and scoring | Blueprint check, complete conformity and key checks for this exam and the five forms passed. FRQ check and gate passed with 3 computed and 11 judgment points here. |
| Content | Registry, safety, style and guard passed with generated PDFs moved out for guard. Only fx-verify Q2, Q8 and Q9 produced length warnings. Duplicate check covered 385 items and 70 FRQ parts. |
| PDF | Offline container render, independent Exam 4 qualification and read-only check passed. All 78 checksums passed and page inventories matched byte for byte. |

Under the light-verification instruction I used the #319 drafter's “Fix round after Fable r4” result for `9666f27708abadbf81ec8f7ffab4599a36c4d143`. Publication confirmation for verified-content/guard was pending in this review because the GitHub API was off limits. The drafter reports `make -k check` exit 0, 5,009 tests passed, 29 skipped, with guard, study, content lint and council checks passing. I did not repeat the full suite, run additional sweeps, rehearse the optional fixture release or compare with outside material. All R16 items and pages were covered.

## Ledger entry

Astra round 10 records the new FRQ solve, no findings, all nine scores and Overall at 100, and all 69 page rows. The matching snapshot is `hashes-astra-r10.json`.

`apcy council check` passed all six ledgers. `apcy council status exam-4` showed Astra satisfied with no missing items or unresolved findings. Exam 4 remains uncleared. `apcy council next exam-4` selected Opus for the FRQ and scoring guidelines p. 7. Fable still has to review this hash and close its finding.
