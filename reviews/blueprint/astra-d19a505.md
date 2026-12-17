# Astra independent blueprint freeze assessment · #24

**CHANGES** · Reviewed merged main `d19a50590ce9fd3ace1a107f3c5ab497f2c45374` · ROOM-CLEAN · 2026-12-17

I reviewed **all 79 LO rows**, including all five cells per row, all 300 MCQ slots, the 25 shared sets and all 70 Section II criteria. No row reduces all five forms to one decision. Two cross-form MCQ–FRQ pairs still reserve essentially the same diagnosis from the same kind of record. Resolve A1 and A2 through #23 and recheck the revised commit before pinning it. The counts, allocation, timing model, namespaces, cluster assignments and mechanical blueprint checks pass. No full-form reallocation is indicated.

## Required decisions before freeze

I applied content rules 1.3 and 2.5 and the batch comparison in the drafting rubric, P20. I removed names, values, addresses, option order and presentation differences and compared what evidence would change the student's conclusion. A different direction can require a different decision. A different label can still conceal a repeated inference. The two findings concern the **current reservations**, which are still changeable without writing any items.

**A1 · 3.5.E · Exam 1 Q24 and Exam 2 A(i)**

- Evidence at `blueprints/exam-1.yaml:352–395`, `blueprints/frq-matrix.yaml:131–152`, `specs/framework/unit-3.yaml:505–510`. Q24 is a forward 3.D inference from a wireless log, solely on 3.5.E.2. A(i) is a forward 3.D classification of wireless jamming from the gateway radio log S2 alone. Local interference and wireless jamming lead to the same diagnosis here. A sequence in place of a line adds no separate deciding condition. The map and a confirmation method belong to A(ii). They do not differentiate A(i). Q25 in the same MCQ set also takes the availability consequence of jamming, which creates a risk of giving Q24 away.
- **Fix and recheck.** Assign distinct evidentiary decisions in the contract. For example, reserve the extent and strength of a local interference indication for Q24, with a location contrast needed to assess what the records support. Reserve attack classification from an independently sufficient diagnostic sequence for A(i), and the means of corroboration for A(ii). Preserve the distinction between a connection failure pattern and a frequency observation. Ensure Q25 and the AI output at Q26 neither identify the diagnosis for Q24 nor require its answer. Verify with neighboring questions covered. If those distinctions cannot fit 3.D, change one slot. A change of label alone would leave the overlap.

**A2 · 4.4.D · Exam 1 Q59 and Exam 3 B(i)**

- Evidence at `blueprints/exam-1.yaml:881–895`, `blueprints/frq-matrix.yaml:237–275`, `blueprints/README.md:157–163`, `specs/framework/unit-4.yaml:298–303,709–716`. Both are 3.D, infer, forward. Q59's only EK is the sign of spraying across accounts. B(i) identifies spraying from S4 login results alone. Both reduce to inferring spraying from a rapid cross-account pattern. Reviewing an AI label does not by itself create a second decision. The common-password finding in the README is in the discussion of Exam 4's already confirmed campaign. There is no equivalent reservation separating Q59 from B(i). Attempt times and origins cannot establish which password was used.
- **Fix and recheck.** Reserve a materially constrained assessment of the AI claim for Q59, such as the scope or strength of the signal across account groups, and reserve variant identification for B(i). Make the latter depend on a separate confirmed, non-secret finding about common-password use alongside the login pattern, or reserve a different decision for one of the slots. Keep any additional evidence consistent with the source roles and references. Check that the same short diagnosis can no longer answer both. Retain the distinction from Exam 4 Q37's residual risk once spraying is confirmed.

These can be narrow author decisions in the blueprint notes if the existing slot fields still accurately express them. Reflect any changed fields in the corresponding form, matrix and derived tables. Carry the relevant reservations into cluster briefs. Recheck the touched LO rows, set independence and FRQ source roles, then repeat the mechanical checks. No disputes were adjudicated here.

## Review method and gate evidence

I read #24 without comments, then worked from a path-limited disposable `git archive` at the stated SHA. I checked the certification table's file and commit columns. The framework, exam format, calibration and scope files are unchanged from `13f168582f370567c35e911fc40006091c6ee1d0`. Inputs were the repository's clean specifications, plans, drafting contracts, registry, tooling and related tests. I used no reference materials, previous reviews or audit reports. I made no checkout or GitHub changes and drafted no exam content.

I used the existing Python environment with the archive's `tools` first on the import path and verified that the blueprint module resolved inside the archive. I recomputed the counts, distances, demand comments, source uses, timing and overlap candidates from the YAML separately from the generated tables. I checked the decisions against the assigned EKs, skill actions and plan notes. The timing assessments below are estimates pending timed solves.

| Local check at the reviewed SHA | Result and scope |
|---|---|
| `apcy framework check` and `apcy blueprint check` | Pass. Five complete production plans against `specs/framework`. |
| `apcy registry check` | Pass on the reserved namespaces in isolation. No drafted records were evaluated. |
| Two-form blueprint fixture check with fixture index and `--exams 2` | Pass. |
| `python -m pytest -p no:cacheprovider -q tests/test_exam_plans.py` | 29 passed, including derived tables, numbering, skill mix, calibration exclusions, matrix projections and the 370-record fingerprint comparison. |
| Supplemental `test_blueprint.py`, `test_drafted.py` and `test_exam_plans.py` together | 194 passed, one deselected on rerun. The first run had one failure, `test_conform_reads_the_a03_fixture_exam`, because the restricted archive omitted its `exams/fixtures/fx-full` input. I did not expand the review into exam content. This is a local coverage limitation. |

All nine requested command interfaces are present at this SHA. I checked CLI availability and the gate routing. `registry/gates.txt` includes `validate` and `verify` against the listed fixtures or drills, `dupes`, `registry check`, `lint safety`, `lint style`, and the repository sweep `frq gate`. The drafting brief additionally calls for `frq check` on the actual record, per-exam validation and verification, and explicit `blueprint conform` and `keys check`. Those last two have tests and partial and complete modes, but no direct entries in the gate list. Run both with `--complete` on whole forms and on the full batch. Check the fingerprint and decision notes by hand because conformance does not enforce them. The registry and lint rows in the content-rules command table still carry historical branch labels. The commands are present.

This report covers blueprint fitness. CI status, drafting issue labels, the other independent report, resolutions, tracker hashes, the hash test and the post-freeze issue/decision/hash procedure belong to the orchestrator's closure check. I make no claim that these have passed. There is no authorization to begin drafting in this assessment.

## Section I counts and plausibility

The format is 60 four-option single-best-answer MCQs in 80 minutes for 70%, then one device analysis in 50 minutes for 30%. R6 and R3 supply the planning allocations. Unpublished weights, raw-score conversions and calculator assistance are unnecessary.

| Form | Units 1–5 | Categories 1–3 | Skills A/B/C/D within 1 · 2 · 3 | Distinct LO/EK | Inverse | Exhibit counts L/T/P/C/F/S | Order free/numeric/alpha |
|---|---|---|---|---|---|---|---|
| 1 | 6/10/14/14/16 | 18/24/18 | 6/5/3/4 · 7/6/6/5 · 5/4/4/5 | 59/80 | 4 | 13/10/8/5/4/20 | 54/2/4 |
| 2 | 6/10/14/14/16 | 20/23/17 | 7/5/4/4 · 6/4/5/8 · 4/3/5/5 | 60/76 | 3 | 14/8/10/4/4/20 | 57/1/2 |
| 3 | 6/10/14/14/16 | 18/23/19 | 6/6/3/3 · 8/4/6/5 · 8/3/4/4 | 59/78 | 14 | 13/10/8/5/4/20 | 58/1/1 |
| 4 | 7/10/13/14/16 | 19/23/18 | 7/5/3/4 · 6/4/7/6 · 5/4/5/4 | 59/73 | 18 | 12/10/9/5/4/20 | 57/1/2 |
| 5 | 6/10/14/14/16 | 20/22/18 | 7/5/4/4 · 6/4/7/5 · 6/4/3/5 | 60/81 | 16 | 14/9/8/5/4/20 | 58/1/1 |

L/T/P/C/F/S mean log, configuration or table, message or document, command output, figure and stem only. Each form has 40 exhibit-backed questions. All 24 topics occur 1–5 times per form. All five category splits differ and stay within 15–24, every letter meets its floor, 3.B appears 3–4 times and category 4 is absent. The variation in inverse work is noticeable, especially 3 on F2 versus 18 on F4. All meet the three-item floor. F4 needs particular attention to reading time.

The 79 LOs have 2/3/4/5/6 occurrences in **13/22/15/26/3** rows respectively. The only within-form repeats are 4.4.A on F1, 4.4.C on F3 and 4.4.D on F4. None repeats an EK within that pair. Coverage is 298/335 distinct MCQ key bases (89.0%, minimum 201). Of 474 same-LO MCQ pairs, 275 differ on two of shape, evidence and direction and 199 on all three. All 300 concept labels differ. The mechanical duplicate test passes across both sections. The two findings above explain where formal variation is insufficient.

Every grid has 15 each of A through D. Counts of triples in form order are 0/2/1/2/1. No longer run, forbidden period from 2 through 6 or uniform set occurs. Pairwise distances in order 12, 13, 14, 15, 23, 24, 25, 34, 35, 45 are **46, 44, 45, 49, 44, 46, 47, 47, 50, 50**. The six ordered numeric slots allow thresholds, counts, row references or small keyspace quantities. The ten alphabetical slots are classification tasks. Actual distractor quality and natural key positions still require inspection.

### Difficulty and reading time

| Form | E/M/H | Mean | Hard in quarters 1–4 | Seconds in quarters 1–4 | Total seconds | Spare to 4,400 / to 4,800 |
|---|---|---|---|---|---|---|
| 1 | 16/29/15 | 1.983 | 3/3/5/4 | 1085/1025/1095/1050 | 4255 | 145 / 545 |
| 2 | 14/32/14 | 2.000 | 3/3/4/4 | 1025/1045/1130/1070 | 4270 | 130 / 530 |
| 3 | 16/29/15 | 1.983 | 3/3/5/4 | 1045/1025/1095/1090 | 4255 | 145 / 545 |
| 4 | 14/31/15 | 2.017 | 4/4/4/3 | 1070/1070/1110/1045 | 4295 | 105 / 505 |
| 5 | 15/29/16 | 2.017 | 4/4/3/5 | 1070/1090/1045/1095 | 4300 | 100 / 500 |

At 50/70/95 seconds including reading, no quarter exceeds 1,130 of a proportional 1,200 seconds. Batch mean difficulty is 2.000. The first eight are easy or medium throughout. F1 starts with eight mediums. F4 Q09–11 and Q17–19 are the only runs of three hard items, separated by a lighter stretch. The second run extends out of a log set. F2's third quarter costs the most. F5 has the least overall slack to the design cap. These are plausible placements for timed validation. Each form budgets 60 × 68 + 24 × 55 + 5 × 120 = **6,000 words**, counting each shared exhibit once. The 68-word prompt-plus-choices average and 120-word shared target fit the 45–75 and 150 limits. Check the actual 5,500–7,000 total and ±8% spread after drafting.

### Higher-order opportunity by topic

R/A/J are editorial recognition, application and judgment counts, independent of difficulty and skill category. All forms are 20/20/20. No topic is entirely recognition. **1.1 is thinnest**, with only F5 Q35 applied and no judgment. The direct recognition and explanation objectives justify the weighting if Q35 genuinely traces a compromise and F3 Q27 retains an impact decision. For 1.3, F4 Q45 is the only judgment. For 5.3 the two exceptions to recognition are both on F4, Q28 and Q59. Keep those genuinely constrained or evidence-dependent. The absence of hard items in 1.1, 1.3, 1.4, 3.2, 5.3 and 5.4 is compatible with applied work and the topic boundaries. At the other end 3.4, 4.4 and 5.6 sustain multi-step reasoning. No extra per-topic quota was assumed.

| Topic | Form counts 1–5 | R/A/J | E/M/H | Applied or judgment |
|---|---|---|---|---|
| 1.1 | 1/1/2/1/1 | 5/1/0 | 4/2/0 | 1 of 6 |
| 1.2 | 2/2/1/1/1 | 3/2/2 | 1/5/1 | 4 of 7 |
| 1.3 | 1/1/1/2/1 | 5/0/1 | 3/3/0 | 1 of 6 |
| 1.4 | 1/1/1/2/1 | 4/1/1 | 2/4/0 | 2 of 6 |
| 1.5 | 1/1/1/1/2 | 2/0/4 | 2/3/1 | 4 of 6 |
| 2.1 | 3/4/4/4/4 | 9/6/4 | 7/9/3 | 10 of 19 |
| 2.2 | 3/2/2/3/2 | 2/5/5 | 4/4/4 | 10 of 12 |
| 2.3 | 1/2/2/1/1 | 3/0/4 | 3/3/1 | 4 of 7 |
| 2.4 | 3/2/2/2/3 | 3/6/3 | 5/4/3 | 9 of 12 |
| 3.1 | 3/3/3/3/3 | 3/7/5 | 1/8/6 | 12 of 15 |
| 3.2 | 1/2/2/1/1 | 4/1/2 | 4/3/0 | 3 of 7 |
| 3.3 | 2/1/2/2/2 | 5/2/2 | 4/4/1 | 4 of 9 |
| 3.4 | 3/3/2/2/3 | 2/6/5 | 2/3/8 | 11 of 13 |
| 3.5 | 5/5/5/5/5 | 8/8/9 | 5/12/8 | 17 of 25 |
| 4.1 | 3/4/3/3/4 | 8/4/5 | 5/8/4 | 9 of 17 |
| 4.2 | 4/4/3/3/4 | 5/4/9 | 2/13/3 | 13 of 18 |
| 4.3 | 2/2/3/3/2 | 4/3/5 | 4/4/4 | 8 of 12 |
| 4.4 | 5/4/5/5/4 | 2/12/9 | 2/12/9 | 21 of 23 |
| 5.1 | 3/3/3/3/3 | 2/6/7 | 1/7/7 | 13 of 15 |
| 5.2 | 3/3/3/3/2 | 5/7/2 | 4/8/2 | 9 of 14 |
| 5.3 | 2/2/1/2/2 | 7/1/1 | 3/6/0 | 2 of 9 |
| 5.4 | 2/2/2/2/2 | 4/4/2 | 3/7/0 | 6 of 10 |
| 5.5 | 1/1/2/1/2 | 2/1/4 | 1/3/3 | 5 of 7 |
| 5.6 | 5/5/5/5/5 | 3/13/9 | 3/15/7 | 22 of 25 |

### Sets and AI-supported work

Every range is consecutive, starts at or after Q15 and ends by Q55. Each form has four triples and one quartet, 16 members and 44 standalones. Layouts differ and each set has at least two skill categories and one owner. Each form uses log, table and prose sets. The table records my checks on the shared cases and on every AI slot. Keep one independently interpretable evidence path per question.

| Form | Ranges in order | Shared evidence assessment | AI output reviews by question |
|---|---|---|---|
| 1 | 15–17, 24–26, 32–34, 40–43, 51–53 | The callback separates fear, authority and verification. The radio set needs A1. Outbound and inbound decisions can use separate flows. The facilities brief has enough distinct control layers. Audit attribution need not identify the monitoring blind spot. | 21 device risk, 26 missed alerts, 39 access advice, 59 sign-in inference (A2). |
| 2 | 17–19, 23–26, 31–33, 39–41, 48–50 | Insider status, policy and harm fit one bulletin. Separate failed attempts, policy history, the time exception and elevation in the login set. The switch review can distinguish control changes from impact. Rollout and storage each support three decisions if exposure and policy are explicit. | 31 rule review, 33 switch risk and 56 event sorting. The switch exhibit must supply independent grounds for both judgments. |
| 3 | 19–21, 27–29, 34–36, 42–45, 50–52 | Use the ownership information separately from mode outcomes. The approval-code set needs distinct incident and policy facts. Entry chronology and awareness can coexist. Keep the triage recommendation separable from the unvalidated input path. The wireless table needs configuration, names and scanner information. | 23 probability, 42 labeling, 43 filtering and 45 timely intervention. Three use one memo. Each must evaluate an identifiable output, and rejecting one recommendation must leave the others answerable. |
| 4 | 16–18, 25–27, 33–36, 44–46, 53–55 | Application evidence can separate signal, exposure and chronology. The advisory separates verification, corruption and motive. The overnight table is the most demanding set at 330 seconds. Travel and password notices work if unrelated facts stay separate, especially origin timing, digest retirement and the password clause. | 1 response delay, 16 client alert, 30 interruption rating and 52 alarm threshold. Keep the opener's comparison short. |
| 5 | 18–20, 26–28, 35–38, 43–45, 49–51 | Application review separates ownership, trust and design. The switch log needs routine context alongside the anomaly. Keep four independent facts in the account report. File chronology, detection delay and authorization can share a terminal session. The appliance table needs distinct role, service and capacity fields. | 18 patch accountability, 27 scan, 32 scope of an all-clear and 58 score interpretation. The last tests what the score signifies. |

All 19 tags are output reviews with exhibits, 9 in sets and 10 standalone. A discussion of AI alone would fail the intended action. Some are recognition-level checks of displayed output, especially F2 Q56, F3 Q42 and F5 Q58. Cover neighboring questions and check for disclosure in stems, options and exhibits before accepting drafts.

### Cluster and scenario feasibility

A3.1 through A3.9 own **16, 12, 21, 24, 31, 29, 27, 29, 31** standalones, totaling 220. A3.10 owns 39 questions in 12 document sets. A3.11 owns 41 in 13 technical sets. Total 300, maximum 41 of 45. Whole-set ownership removes an avoidable coordination burden. A3.11 has 14 hard slots and A3.5 has 14 among 31, so these merit an early technical review. A3.3 and A3.4 each have eight figures. Work is uneven but feasible by set or topic, with no need to split a shared exhibit across authors.

The five forms and study pool reserve separate organizations, sectors, settings, people, usernames, hosts, domains, files and nonoverlapping address networks. Each FRQ uses its registered first host. The six organization and domain choices and ten filenames per form allow coherent reuse within a scenario. The registry pass covers reservation feasibility. Names in actual exhibits and explanations still need validation. The four named-only uses are F2 Q08, F3 Q02 and F5 Q34 and Q42, all recognition. Calibration avoidance checks pass. Supplied bounds and decision criteria are needed for ratings, address ranges and competing controls. Avoid requiring unspecified internals.

F4 Q02 has a representation constraint. Its terminal output can isolate the mode field showing the extended-permission indicator in 5.2.D.4. A full long listing with the trailing plus would conflict with the whitespace in the certified full-line grammar at `specs/calibration.yaml:117–122`. The slot has no listing anchor. Keep the evidence at the mode-field level. For the FRQ permission sources keep numbered table evidence available for citations and include a complete parseable listing when using the computed command hook. The checker obtains its starting mode from a code block. All five tasks are within its supported numeric or symbolic operations.

## Section II · five independent 50-minute assessments

Each form has one device, six row-numbered source reservations S1–S6, all six used, and 14 one-point subparts across A–E. Each includes Identify, Explain, Describe, Determine and Write and all six skills 2.A–D, 3.B and 3.D. One Write per form requires a permission command. The projections agree with the matrix. All five devices, password variants, second attacks, firewall defects and permission operations differ. In the table, L is a log, T a table and M a mixed source. The five source-kind mappings by part are distinct. Joint counts are criteria with at least two source references. They include one three-source criterion each on F1 and F3.

| Form and device | Source order | A/B/C/D/E kinds | Points | Joint | Attack variants | Firewall defect | Write task |
|---|---|---|---|---|---|---|---|
| 1 print server | LTTLTL | LT/LT/T/LT/LT | 2/2/3/3/4 | 9 | Tailored guessing and ransomware | Earlier allow shadows denial | C(iii) remove other write |
| 2 sensor gateway | MLTLTT | LM/MT/LT/M/MT | 2/2/3/3/4 | 8 | Reuse of stolen credentials and jamming | Source range too broad | E(iii) numeric mode from duties |
| 3 render workstation | TTLLTL | LT/L/LT/T/LT | 2/2/3/3/4 | 9 | Spraying and Trojan | Direction reversed | D(ii) add owner execute |
| 4 survey laptop | LTTTLT | LT/T/T/T/LT | 3/4/2/2/3 | 4 | Offline dictionary and evil twin | Wrong service port | C(ii) owner-only key file |
| 5 database host | TLTTTL | LT/T/LT/T/T | 4/3/2/3/2 | 8 | Precomputed rainbow table and SQL injection | Missing exception before default denial | D(ii) add group write |

For each form I allowed 8 minutes to survey the six sources and 7 to check citations and the command. The following allocations distribute the remaining 35 minutes by actual work. Timed solves remain a later check. The 50-minute window is credible with concise tables and log extracts, one bounded decision per criterion, and independent credit. Keep citations available even when an earlier classification is wrong.

| Form | Minutes A/B/C/D/E | Feasibility and decisive joins |
|---|---|---|
| 1 | 5/4/7/9/10 | Fits. A needs the S2 incident finding beyond the S1 burst. D combines policy, rule order and observed traffic in S2/S3/S4. E reuses S6 for chronology and response. S2 is referenced nine times, so visibly separate its policy and incident rows. |
| 2 | 5/5/8/6/11 | Fits if S1, used ten times, has an easily located numbered access table adjacent to the map. S4/S5 support credential reuse. E needs the duty and ownership evidence together. A1 leaves this time estimate intact. |
| 3 | 4/5/8/7/11 | Fits. The workflow and installation record in S1/S3 bear on both approval and diagnosis. E has nine references over four criteria and needs the most navigation. Keep B's evidence bounded when resolving A2. |
| 4 | 8/10/5/4/8 | Fits. A uses concurrent observations across times in S1 and authorization in S2. S4 must supply the offline finding. C and D reuse S3 for different purposes. E joins S5 and S6. The single-source middle eases navigation. |
| 5 | 10/7/6/7/5 | Fits. A combines policy and inert application evidence. The S3 incident finding distinguishes the password variant. C relates the actual denial to S5. Separate application authority in E from file access under S1/S4 in D. |

## Individual LO decisions

The following **79 rows** cover every planned slot and every FRQ criterion in its listed LO or LOs. Q numbers are local to each form and carry the planned evidence kind. A part such as B(i) denotes Section II with its source numbers in brackets. The same source number can have a different role on another form. A dash means absent from both sections. Δ is the minimum number of differing fields among task shape, evidence kind and direction for MCQ pairs on the row. The final column records my individual judgment. Only A1 and A2 are open findings. Other distinctions specify how I read the existing reservations and what to verify at drafting.

### Unit 1

| LO | Δ | Exam 1 | Exam 2 | Exam 3 | Exam 4 | Exam 5 | Assessment |
|---|---|---|---|---|---|---|---|
| 1.1.A | 2 | — | Q14 message body | Q11 scenario fact | — | — | The requested disclosure identifies elicitation in F2. F3 separates time pressure from consequences for refusing. |
| 1.1.B | 3 | Q15 message body | — | — | Q56 scenario fact | — | Fear of harm and shortened deliberation are different mechanisms. Keep the authority cue in F1 Q16 separate from the response to fear. |
| 1.1.C | 2 | — | — | Q27 message body | — | Q35 message body | The exposed code permits immediate account use. The counterfeit page captures a reusable secret. F5 Q35 supplies the topic's one applied trace. |
| 1.2.A | 2 | Q30 log line | Q23 event sequence | — | — | — | The single atypical cluster and a sequence characteristic of online guessing are separable. Preserve a time or device deviation in F1 and a comparative sequence in F2. Reserve successful off-hours access for F2 Q25. |
| 1.2.B | 2 | A(i) [S1+S2]<br>A(ii) [S1+S2] | Q03 scenario fact | — | Q08 scenario fact | — | F2 explains a predictable date pattern. F4 infers the source of a targeted list. F1 A requires incident corroboration and a recorded sequence, beyond either habit alone. |
| 1.2.C | 2 | Q05 scenario fact | — | Q28 policy clause | — | Q36 policy clause | Safe storage, residual exposure after code sharing and a combined response to personal hints and weak authentication constrain three different decisions. |
| 1.3.A | 2 | — | — | Q60 scenario fact | — | Q34 scenario fact | Tool-building capability and motive are independent axes. The motive is recognition only. |
| 1.3.B | 3 | Q25 log line | — | — | Q44 message body | — | An availability effect and observation of network discovery differ. F1 must keep the name of the attack out of cues to Q24. See A1. |
| 1.3.C | 3 | — | Q51 diagram element | — | Q45 policy clause | — | The diagram moves the observer's vantage point. The travel decision weighs trust and data sensitivity together. |
| 1.4.A | 2 | — | Q05 scenario fact | Q08 scenario fact | Q26 message body | — | Fluency, voice imitation and manipulated training inputs affect different trust decisions. The first two use different cues to credibility. |
| 1.4.B | 2 | Q17 policy clause | — | — | Q25 message body | Q53 scenario fact | A prearranged check, verification against independent information and withholding data limit three different exposures. |
| 1.5.A | 2 | Q39 config setting | Q31 message body | — | — | Q18 message body | Configuration impact, consequences of an unreviewed detection rule and responsibility for reviewing code have distinct objects and outcomes. A generic human-approval answer across all three would lose this distinction. |
| 1.5.B | 3 | — | — | Q42 message body | Q01 alert detail | Q22 scenario fact | Fast labeling, response latency and the source of an overload separate classification, intervention and scale. |

### Unit 2

| LO | Δ | Exam 1 | Exam 2 | Exam 3 | Exam 4 | Exam 5 | Assessment |
|---|---|---|---|---|---|---|---|
| 2.1.A | 2 | Q16 message body | — | Q29 message body | — | Q38 message body | Claimed authority, invented justification and limited supply versus a deadline turn on different primary cues. |
| 2.1.B | 2 | — | Q17 message body | — | Q27 message body | Q10 scenario fact | Existing authorized access, a cause and organized profit each support a different classification. Keep the access evidence independent of motive. |
| 2.1.C | 2 | — | Q28 log line | Q46 event sequence | — | Q56 log line | Initial entry, persistence versus onward movement and missing records place the inference at different stages. |
| 2.1.D | 2 | Q57 table row | Q07 scenario fact | — | Q24 scenario fact | Q33 table row | Completeness, capability, asset type and documenting annual loss change the rating task. The loss record needs supplied cost assumptions. |
| 2.1.E | 2 | — | Q42 scenario fact | — | Q60 scenario fact | — | Retained exposure after mitigation differs from whether the activity can be stopped at acceptable cost. |
| 2.1.F | 2 | — | — | Q18 scenario fact | Q35 config setting | — | F3 isolates how a monitor detects activity. F4 combines type with function. The 3.A exception is justified if the monitoring mechanism is necessary. |
| 2.1.G | 3 | Q43 policy clause | — | Q24 scenario fact | — | — | Predicting the remaining barrier after a failure differs from choosing a complementary package in advance. |
| 2.2.A | 2 | Q18 scenario fact | — | Q35 log line | Q31 diagram element | Q01 event sequence | Discarded records, consent at entry, line of sight and badge duplication require different cues. The awareness distinction matters in F3. |
| 2.2.B | 2 | Q49 diagram element | Q19 message body | — | Q33 table row | — | A dependency path, a physical copy and the severity of downtime test different mechanisms or consequences. F4 needs comparative impact facts. |
| 2.2.C | 2 | Q40 message body | Q34 scenario fact | Q55 diagram element | Q51 scenario fact | Q47 table row | High exposure, low-value unlikely loss, secondary access, evidence justifying a high rating and a comparison of indirect exposures are viable. F3 must trace the onward path and F5 must discriminate among risks. |
| 2.3.A | 2 | — | Q53 scenario fact | Q30 scenario fact | — | — | One organizational rule concerns desk contents, the other the purpose of badge training. |
| 2.3.B | 2 | Q41 policy clause | Q15 diagram element | Q36 log line | Q34 table row | Q25 scenario fact | Layered room security, perimeter coverage, single-person passage, continuity of power and removable-device controls do different work. |
| 2.4.A | 2 | Q42 message body | — | Q10 scenario fact | Q50 diagram element | Q02 scenario fact | A guard's observation, motion sensing, a camera's actual coverage and staff reports distinguish four ways to notice an event. |
| 2.4.B | 2 | Q23 diagram element | Q37 diagram element | — | Q36 table row | Q16 diagram element | Tampering, nuisance alarms, allocation of guards and finding a fixed choke point demand different placement rationales. |
| 2.4.C | 2 | Q35 log line | Q06 alert detail | Q34 event sequence | — | Q08 log line | Dwell time and route reconstruction are clear. F2 interprets corroboration supplied with an alert. F5 works backward to the record required for confirmation. Keep those directions visible. |

### Unit 3

| LO | Δ | Exam 1 | Exam 2 | Exam 3 | Exam 4 | Exam 5 | Assessment |
|---|---|---|---|---|---|---|---|
| 3.1.A | 2 | Q22 scenario fact | Q02 log line | Q26 log line | Q58 diagram element | Q39 scenario fact | Switch saturation is the mechanism and broadcast exposure its confidentiality consequence. The other decisions involve a name record, a flood of replies and a false address association. |
| 3.1.B | 2 | Q32 table row | Q33 message body | Q31 diagram element | Q46 message body | Q26 event sequence | A missing filter, an exposed switch port, an unauthorized radio, readable traffic and lateral reach provide separate paths. |
| 3.1.C | 2 | Q31 scenario fact | Q10 table row | Q52 table row | Q30 log line | Q09 diagram element | Exploitation difficulty, alteration, scanner disclosure, interruption and spillover to a critical segment distinguish the ratings. Require both likelihood and impact. |
| 3.2.A | 2 | — | Q32 policy clause<br>D(i) [S1] | Q48 scenario fact | Q49 scenario fact | Q24 policy clause | Recording a switch control, classifying tunnel policy, finding wireless scope and explaining router account rules are distinct. F2 D(i) combines a wireless policy with protection. |
| 3.2.B | 2 | Q38 scenario fact | Q27 diagram element<br>D(i) [S1] | Q50 config setting | — | — | Upgrade choice, signal footprint and joint beacon and encryption settings differ. The F2 free response additionally requires the governing policy. |
| 3.3.A | 2 | Q19 diagram element | Q08 scenario fact<br>D(iii) [S1] | Q13 diagram element | Q04 scenario fact | Q03 diagram element | Role, logical separation, a zone inferred from paths, comparing public and internal zones and containment have separate bases. F2 D(iii) identifies an actual control segment. |
| 3.3.B | 2 | Q47 diagram element | D(ii) [S1] | Q33 scenario fact | Q32 config setting | Q21 scenario fact | Zone policy design, generic containment, a switch-port limit and differentiated safeguards are distinct. F2 D(ii) must use the mapped sensor boundaries to explain the affected reach, beyond F3's recognition of isolation. |
| 3.4.A | 3 | Q13 message body | — | — | Q19 table row | Q48 scenario fact | State awareness, its effect on return flow and application inspection test capability, application and a different capability. |
| 3.4.B | 2 | Q33 table row | Q54 config setting | Q15 table row | — | Q30 config setting | Service verdict, outcome of shadowing, reverse matching and finding the deciding rule differ. An earlier match's effect on a later denial must remain essential in F2. |
| 3.4.C | 2 | — | Q60 scenario fact | Q58 diagram element | — | Q12 diagram element | Coverage of all external boundaries, independent filters for unequal zones and tracing a particular unfiltered exit are distinguishable. |
| 3.4.D | 2 | Q34 config setting | Q01 table row | — | Q38 config setting | — | A positive exception, placement of final denial and reconstructing a necessary source boundary differ. No dependence on reordering to restore access is required. |
| 3.5.A | 2 | Q11 log line | Q11 scenario fact | Q40 log line | Q15 scenario fact | Q46 log line | Correlation, automatic intervention, a passive alert, origin of telemetry and comparing sensor and blocker events have distinct evidence. |
| 3.5.B | 2 | Q26 alert detail | Q56 alert detail | Q23 alert detail | Q52 alert detail | Q58 log line | Misses from a cutoff, sorting at scale, reconstructing a score from a claim, alarm burden at a lower threshold and reading a score forward are workable. Keep F3 inverse and F5 literal. |
| 3.5.C | 2 | Q45 table row | Q47 scenario fact | Q07 scenario fact | Q10 scenario fact | Q28 log line | Clean baseline collection, critical-service coverage, peak load with fresh signatures, novelty under constraints and stability for baseline use differ. F1 tests contamination and F5 tests suitability. |
| 3.5.D | 2 | Q02 scenario fact | Q36 log line | Q56 scenario fact | Q06 scenario fact | Q14 table row | Fatigue, attribution of loss to a miss, cost, volume as the explanation for delay and a workload remedy are different consequences or decisions. |
| 3.5.E | 2 | Q24 log line | Q16 event sequence<br>A(i) [S2]<br>A(ii) [S1+S2] | Q51 table row | Q39 log line<br>A(i) [S1+S2]<br>A(ii) [S1]<br>A(iii) [S1+S2] | Q27 alert detail | A1. The five MCQs separate radio interference, a switch surge, misleading spelling, redirection and a scan. F1 Q24 and F2 A(i) converge on the radio diagnosis. F4's repeated identifiers and authorization comparison distinguish it from F3 Q51. |

### Unit 4

| LO | Δ | Exam 1 | Exam 2 | Exam 3 | Exam 4 | Exam 5 | Assessment |
|---|---|---|---|---|---|---|---|
| 4.1.A | 2 | Q44 scenario fact | Q55 scenario fact | — | Q48 diagram element | Q49 table row | Embedded function, serving other devices, handheld form and appliance connectivity offer different classification cues. |
| 4.1.B | 2 | Q01 log line | Q57 command output | Q53 scenario fact | — | Q05 log line | Autonomous spread, in-memory operation, conditional activation versus encryption and evidence of disguise differ. F3 C(i) needs the approval and installation comparison. |
| 4.1.C | 2 | — | Q39 table row | Q49 log line | Q42 scenario fact | Q11 command output | Missing patches, automatic execution, startup configuration and a reachable unfiltered service are distinct entry paths. |
| 4.1.D | 2 | Q21 table row | Q40 config setting | Q03 scenario fact | Q09 log line | Q17 scenario fact | Remote exposure, likelihood at an essential node, limited consequences, loss of storage and comparing sensitive endpoints are separable. Preserve the comparative rating in F5. |
| 4.2.A | 2 | Q10 crypto parameter | Q21 crypto parameter | Q54 scenario fact | Q54 policy clause<br>B(iii) [S4]<br>B(iv) [S4] | Q31 scenario fact<br>B(iii) [S3] | One-account verification, replacement, fixed length, practical collision weakness and conditions for collisions are distinct. F4 B covers protection and storage purpose. F5 B(iii) alone compares salts across accounts. |
| 4.2.B | 2 | Q28 scenario fact | Q44 log line<br>C(i) [S4+S5] | Q09 log line<br>B(i) [S4] | Q37 event sequence<br>B(i) [S4] | Q37 message body<br>B(i) [S3] | Lockout scope, spread of reuse, ranking factory access, residual exposure after a known spray and inherited rights differ. The free responses diagnose variants. A2 concerns the evidence crossing into 4.4.D. |
| 4.2.C | 2 | Q37 scenario fact<br>B(ii) [S1+S2] | Q30 scenario fact<br>C(iii) [S4+S5] | — | — | Q15 scenario fact | F1 requires independent knowledge and possession, F2 compares possession with a biometric and F5 predicts a location decision. The free responses add throttling or explain why theft leaves a proof missing. |
| 4.2.D | 2 | Q08 table row<br>B(i) [S2]<br>B(ii) [S1+S2] | Q24 log line | Q14 config setting | Q21 config setting<br>B(iii) [S4] | Q41 scenario fact<br>B(ii) [S3] | Threshold, history, joint length and complexity, expiry side effects and recording length compliance differ. The FRQs concern purpose, combinations or a response to confirmed exposure. |
| 4.3.A | 2 | — | Q18 policy clause | Q06 message body<br>A(i) [S1]<br>A(ii) [S1+S3]<br>C(iii) [S1+S3] | Q55 policy clause | — | Peripheral rules, installation procedure and a password-policy revision are distinct. In F3 separate the request route from identifying the approval boundary and reasoning about an unauthorized installation. |
| 4.3.B | 2 | Q54 scenario fact<br>E(iv) [S6] | — | Q22 scenario fact<br>C(iii) [S1+S3] | Q29 scenario fact | — | Removal, choice of containment and evidence for a signature match differ. F1 E(iv) explains isolation while the file persists. F3 C(iii) combines scanning with approval. |
| 4.3.C | 2 | — | Q41 config setting | — | Q40 command output | Q13 log line | Joint update coverage, recording observed status and assessing remaining exposure vary the decision. |
| 4.3.D | 2 | Q50 config setting<br>D(i) [S3+S4]<br>D(ii) [S2+S3]<br>D(iii) [S2+S3+S4] | B(i) [S1+S3]<br>B(ii) [S1+S3] | Q39 table row<br>E(i) [S5+S6]<br>E(ii) [S1+S6]<br>E(iii) [S1+S5]<br>E(iv) [S1+S5+S6] | E(i) [S5+S6]<br>E(ii) [S6]<br>E(iii) [S5+S6] | Q50 table row<br>C(i) [S5+S6]<br>C(ii) [S1+S5] | Outbound restriction, local placement and narrowing a service differ. The FRQs vary by order, source, direction, port and a missing exception. F3 Q39 has disjoint rules and F5 Q50 keeps its source fixed. |
| 4.4.A | 2 | Q03 event sequence<br>Q48 command output<br>E(i) [S6]<br>E(ii) [S6] | Q26 event sequence | Q32 crypto parameter<br>B(ii) [S4]<br>C(i) [S1+S3]<br>C(ii) [S3] | Q03 log line | Q40 log line | Reconstructing earlier events and locating an unexpected service separate the F1 pair. Elevation, a known malicious digest, an event indicator and evidence for expected behavior complete the row. FRQ evidence supports chronology, monitoring or a diagnosis. |
| 4.4.B | 2 | Q14 scenario fact | Q52 scenario fact | Q47 table row | Q11 table row | Q51 table row | Licence count, capacity with headroom, asset sensitivity, centralized alerting cost and inability to run a local detector each decide a different selection. |
| 4.4.C | 2 | Q12 table row | Q12 scenario fact | Q01 scenario fact<br>Q12 log line | Q22 scenario fact | Q54 scenario fact | Scan deadline, value of late interception, host slowdown, evasion, low false alarms and remaining preventable loss are distinct. F3's two slots concern resource cost and a miss respectively. |
| 4.4.D | 2 | Q59 log line<br>A(i) [S1+S2]<br>A(ii) [S1+S2] | Q25 log line<br>C(i) [S4+S5]<br>C(ii) [S4] | Q25 event sequence<br>B(i) [S4] | Q14 event sequence<br>Q53 message body<br>B(i) [S4]<br>B(ii) [S4] | Q32 alert detail<br>B(i) [S3]<br>B(ii) [S3] | A2. The MCQs distinguish a multi-account signal, a time exception, a single-account burst, default attempts, causation excluded by timing and limits of an AI clearance. The F4 pair is sound. F1 Q59 overlaps F3 B(i). |

### Unit 5

| LO | Δ | Exam 1 | Exam 2 | Exam 3 | Exam 4 | Exam 5 | Assessment |
|---|---|---|---|---|---|---|---|
| 5.1.A | 2 | Q51 log line | Q22 scenario fact | Q20 permission bits | Q13 scenario fact | Q06 log line | Disruption, loss of unencrypted media, the path to an edit, administrator reach and severity of an unauthorized read differ. |
| 5.1.B | 2 | Q46 scenario fact | Q09 log line | Q44 policy clause | Q17 event sequence | Q19 message body | Excess input, persistence, locating a missing check, repeated viewer exposure and inferring a trust assumption are distinct. F4 needs scope of harm and F2 needs the mechanism. |
| 5.1.C | 2 | Q09 scenario fact | Q49 message body | Q05 scenario fact | Q23 table row | Q52 scenario fact | Sensitive loss, restricted access, low sensitivity, an integrity entry and justification from regulated loss are distinguishable. Keep F1 concerned with likelihood and harm and F5 with documenting the rating. |
| 5.2.A | 2 | Q20 scenario fact | Q48 policy clause | — | Q20 scenario fact | — | Choosing protection by state, explaining a handling label and classifying records are different actions. |
| 5.2.B | 2 | — | Q13 scenario fact | Q16 scenario fact | — | — | Key-management scope and the boundaries of a web protection policy are distinct and appropriately introductory. |
| 5.2.C | 2 | Q29 scenario fact | E(ii) [S1] | Q41 table row | Q43 scenario fact<br>D(ii) [S3] | Q60 config setting<br>A(iv) [S1+S2]<br>E(i) [S1]<br>E(ii) [S1+S4] | Role bundles, confidentiality levels, owner discretion and conditional rules use distinct authority models. The FRQs add least privilege, custody records, joint safeguards or comparison of application and file authority. |
| 5.2.D | 2 | Q07 permission bits<br>C(i) [S5]<br>C(ii) [S2+S5]<br>C(iii) [S2+S5] | Q59 permission bits<br>E(i) [S1+S6]<br>E(iii) [S1+S6]<br>E(iv) [S1+S6] | Q19 permission bits<br>D(i) [S1+S2]<br>D(ii) [S1+S2]<br>D(iii) [S2] | Q02 permission bits<br>C(i) [S3]<br>C(ii) [S3] | Q45 command output<br>D(i) [S1+S4]<br>D(ii) [S1+S4]<br>D(iii) [S1+S4] | Effective group rights, removal, predicting a mode, an ACL marker and inverse writer attribution differ. The five command targets also differ. Preserve the distinction between a mode field and a full listing in F4 Q02. |
| 5.3.A | 2 | Q27 scenario fact | Q20 scenario fact | — | Q28 scenario fact | Q23 scenario fact | Data state, effect of search space, shared-secret handling and block versus stream behavior do separate work. |
| 5.3.B | 2 | Q06 command output | Q04 crypto parameter | Q59 scenario fact | Q59 command output | Q42 command output | Selecting an operation, block size, stored-file use, tracking the password across operations and recognizing a tool differ. F4 supplies the one applied trace. |
| 5.4.A | 2 | Q36 scenario fact | Q43 scenario fact | — | D(i) [S3] | Q07 scenario fact | Sender use, private-key custody and inferring the recipient's prerequisite for recovery are separable. F4 D(i) concerns consequences of protecting the secret. |
| 5.4.B | 2 | Q55 scenario fact | — | Q57 crypto parameter | Q47 scenario fact | Q04 scenario fact | Direct count, within-algorithm tradeoff, inverse average effort and change in hardware speed require different reasoning. Keep arithmetic manageable without tools. |
| 5.4.C | 2 | — | Q35 command output | Q02 scenario fact | Q07 command output | — | Finding the exported artifact, naming the family and choosing the recovery key differ. Named-only material stays at recognition. |
| 5.5.A | 2 | — | Q38 scenario fact | Q04 config setting | — | Q20 policy clause | Vendor responsibility, initial settings and development safeguards distinguish governance, first use and process. |
| 5.5.B | 2 | Q56 scenario fact | — | Q43 message body | Q41 scenario fact | Q57 config setting<br>A(iv) [S1+S2] | Purpose, review of filtering advice, effect of rejection and a specific rule change differ. F5 A(iv) combines input checks with restricted authority. |
| 5.6.A | 2 | Q52 log line | Q45 scenario fact | Q37 log line | Q18 event sequence | Q59 scenario fact<br>A(iii) [S2] | Attribution, why a decoy is unusual, evidence of change, event reconstruction and the triggering action differ. F5 A(iii) selects live review. |
| 5.6.B | 2 | Q58 scenario fact<br>E(iii) [S2+S6] | Q50 policy clause | Q21 command output | Q12 scenario fact | Q55 scenario fact | Two obligations under limited capacity, one classification clause, transfer coverage, criticality at equal cost and an affordable integrity check distinguish the five. F1 E(iii) is driven by the alert and queue impact. |
| 5.6.C | 2 | Q53 alert detail | Q58 log line | Q45 message body | Q05 log line | Q44 command output<br>A(iii) [S2] | An unchanged copy, comparing alert times, value of intervention, evidence for prompt decoy notice and limits of hindsight separate timing from coverage. F5 A(iii) selects a method during activity. |
| 5.6.D | 2 | Q60 command output | Q46 table row | Q38 command output | Q57 command output | Q43 crypto parameter | F1 must respect same-algorithm comparability. F2 locates the changed release file. F3 identifies a shell option, F4 selects a utility for another shell and F5 bounds a time interval. Neither F1 nor F2 should reduce to the other's comparison. |
| 5.6.E | 2 | Q04 log line | Q29 event sequence | Q17 log line | Q16 alert detail | Q29 alert detail<br>A(i) [S2]<br>A(ii) [S1+S2] | Direct request length, the sequence involving a query field, path evidence, a client-script alert and inverse evaluation of size outliers differ. Keep F5's alternative explanations material and reserve its FRQ for validation records and policy correspondence. |

## Provenance

These SHA-256 values identify the production files I reviewed. Any author change requires a new review baseline before the orchestrator records the frozen hashes.

| File | SHA-256 |
|---|---|
| `blueprints/exam-1.yaml` | `7d74ae641f76df85ab2a39da332f04bdcfa428a69487ccdf6898b53492e79d94` |
| `blueprints/exam-2.yaml` | `8ac6ed838dbf31cd12b5bddfa69f2083d6b67bf05eb243db8491abd212443e0c` |
| `blueprints/exam-3.yaml` | `d554ab330eeb615345d0baec0a76110c3397117a6c4c7cf524aaef71f10a73e7` |
| `blueprints/exam-4.yaml` | `928038275ff83dc8c7b3cfeb88fe721dcf93d13def567222f5ffa9d8bddd9172` |
| `blueprints/exam-5.yaml` | `ff1fbfbd9a8b42b816fb08c0c69606114ec35d193af843e3f4d21d151bdb52c5` |
| `blueprints/frq-matrix.yaml` | `2e63a5ffe983720b7223c0c36d8fc250e7ef20b5c5d3a2a4c83a9a07236f2f5d` |
| `blueprints/vocab.yaml` | `63246d4fea6e1a88837a3826a8b6917e428e5660bf495146b820f85c0a713257` |
| `blueprints/README.md` | `2bb0e19fec825c6a81251e1d6b63d49ee4b55e7d4e5d5ab9a75ad5efbb4b3ed9` |
| `registry/scenarios.yaml` | `7f0f4eb3efcfee7530f7a0fafc443242e9982dd741b42965efec00dadf78b5f6` |
