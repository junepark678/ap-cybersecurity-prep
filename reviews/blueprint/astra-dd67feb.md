# Astra final freeze review for #24

**CHANGES** · Independent ROOM-CLEAN assessment · 17 December 2026

**Reviewed main commit** `dd67feb281d4eeab3077830ae82a9dd8dc2cf7f7`

All five forms pass the production checker. I found no LO that asks students to repeat one decision on all five forms. I did find **five pairs that reserve the same decision in both sections**, three of them within individual forms. Return those pairs to the blueprint author under #23 before freezing. The counts, cluster allocations, layouts and 50-minute section plans can stand.

I read **every one of the 79 learning objective (LO) rows across all five exams**, including empty cells and multiple uses in one cell. I checked all 300 MCQs and joined the 70 FRQ criteria to their LOs, including all 83 LO assignments. The row tables below show exactly which records I considered. I used a temporary `git archive` of the commit above, the instructions in #24, the clean framework and formats, the plans, drafting contracts, scenario registry and repository tooling. I did not consult other reports or external materials, inspect original references, draft questions or change repository files.

## Decisions to separate before freeze

I applied [content rules 1.3, 1.7 and 1.9–1.10](../../docs/drafting/content-rules.md) and [review brief P20–P21](../../docs/drafting/review-brief.md). I stripped away names, addresses, numeric particulars and option order, then compared what evidence changes the conclusion and what the student must do with it. A shared essential knowledge statement (EK) is acceptable when the tasks actually require different inferences. I flagged pairs where the same conclusion or the same evidence selection completes both tasks. Within a form that also creates a risk that Section I supplies a later response. These are findings about the reserved decisions. Actual text leakage cannot yet be measured.

The line numbers below refer to the fingerprint records in `blueprints/exam-N.yaml` and `blueprints/frq-matrix.yaml` at the reviewed commit. All five findings are open.

| ID | Records and evidence | Why the decision repeats | Minimum repair for #23 |
|---|---|---|---|
| F1 | 4.3.B · E1 Q54, line 818 and E1 part E(iv), matrix line 120, S6 | Both use 2.A and explain how quarantine achieves isolation. Replacing a scenario fact with a malware alert leaves the same explanation sufficient. | Reserve isolation for one record. Move the other to a distinct decision about removal versus containment under 4.3.B.1, with a separate consequence. Keep the signature recognition and combined-control tasks on E4 and E3 distinct. |
| F2 | 4.4.D · E2 Q25, line 380 and E2 C(ii), matrix line 180, S4 | Both work backward from a suspected compromise to a login record under 3.D. Selecting the successful session with an abnormal origin completes both. A sequence around that line adds no required comparison as specified. | Keep the origin anomaly in C(ii). Move Q25 to evidence of abnormal timing against a supplied normal window under 4.4.D.2. Keep it separate from the guessing pattern in Q23. |
| F3 | 4.4.D · E4 Q53, line 803 and E4 B(ii), matrix line 405, S4 | Both require explaining why offline guesses leave no service-side login attempts. The notice and the incident finding invoke exactly 4.4.D.5. The MCQ could give away the FRQ point. | Keep the absence explanation in B(ii). Use Q53 to distinguish evidence of later online misuse from the original exposure, with the appropriate 4.4.D EKs. Keep its conclusion separate from Q14 and E5 Q32. Preserve independent evidence for Q54–55. |
| F4 | 4.2.A · E4 Q54, line 818 and E5 B(iii), matrix line 535, S3 | Both require the same 2.A consequence of distinct salts for equal passwords. The policy clause and incident table lead to the identical causal explanation under 4.2.A.6. | Reserve that consequence for B(iii). Change Q54 to recognition of a different policy rationale, such as the reason a deprecated digest is unsuitable under 4.2.A.4. E2 Q21 must retain the separate action of selecting a replacement. |
| F5 | 3.5.E · E3 Q51, line 773 and E4 A(ii), matrix line 384, S1 | In both, the student locates the lookalike network name in a list. E4 A(i) already compares the authorized and observed networks. A(ii) references only S1 and again locates the lookalike. | Retain the name selection on one side. Reserve a different piece of evidence, such as persistence across observations in S1, for the other and update its fingerprint. Keep A(i) dependent on S1 and S2 and A(iii) on the monitoring choice. |

A changed concept label alone would leave these findings open. Record each distinct decision and its decisive evidence in the affected slot or matrix entry. Mirror any changed FRQ part in its exam file, refresh the derived tables, recheck the affected rows across both sections and run the production and batch checks again. No wholesale reallocation is needed.

## Counts and construction

I reconciled the [published tables](../../blueprints/README.md) with the plans and the [rules](../../docs/drafting/blueprint-rules.md). Section I is 60 four-option decisions in 80 minutes for 70% of the score. Section II is one device in 50 minutes for 30%. The distributions and timing estimates below are project assumptions under R6 and R3.

| Exam | Units 1–5 | Skills 1–3 | Distinct LOs / EKs | Log / table / document / output / figure / stem | Easy / medium / hard | Hard by quarter | Mean | Seconds |
|---|---|---|---|---|---|---|---|---|
| 1 | 6/10/14/14/16 | 18/24/18 | 59/80 | 13/10/8/5/4/20 | 16/29/15 | 3/3/5/4 | 1.983 | 4,255 |
| 2 | 6/10/14/14/16 | 20/23/17 | 60/76 | 14/8/10/4/4/20 | 14/32/14 | 3/3/4/4 | 2.000 | 4,270 |
| 3 | 6/10/14/14/16 | 18/23/19 | 59/78 | 13/10/8/5/4/20 | 16/29/15 | 3/3/5/4 | 1.983 | 4,255 |
| 4 | 7/10/13/14/16 | 19/23/18 | 59/73 | 12/10/9/5/4/20 | 14/31/15 | 4/4/4/3 | 2.017 | 4,295 |
| 5 | 6/10/14/14/16 | 20/22/18 | 60/83 | 14/9/8/5/4/20 | 15/29/16 | 4/4/3/5 | 2.017 | 4,300 |

- **Coverage.** Each form covers all 24 topics with one to five MCQs per topic. Across the batch 13, 22, 15, 26 and 3 LOs occur two, three, four, five and six times respectively. Only 4.4.A on E1, 4.4.C on E3 and 4.4.D on E4 appear twice within one form. The plans cite 298 of 335 EKs (89.0%, minimum 201). These are planned key bases. Rule 2.4 still requires a causal check after drafting.
- **Skill and demand.** The five category splits are unique, all within 15–24. The 15% letter floors hold within categories. The 3.B exception requires one use and receives three or four per form. Category 4 is absent. All five have 20 recognition, 20 application and 20 judgment tags. The four slots touching named-only EKs, E2 Q8, E3 Q2, E5 Q34 and E5 Q42, stay at recognition.
- **Distance.** Of 474 within-LO MCQ pairs, 274 differ in two of shape, evidence and direction and 200 in all three. Among them 104 pairs share at least one EK. Concept naming contributes nothing to this distance. All 300 MCQ labels are unique. The 370-record fingerprint test finds no same-LO pair with three equal fields out of four. It cannot establish different meanings.
- **Keys.** Every grid has 15 of each letter. Grid distances in pair order 12, 13, 14, 15, 23, 24, 25, 34, 35, 45 are 46, 44, 45, 49, 44, 46, 47, 47, 50, 50. The minimum exceeds 40. Runs of three number 0/2/1/2/1, with no longer runs, prohibited periodic windows or uniform sets. Six numeric and ten alphabetical slots leave 284 free. E3 Q40 and E5 Q5 can use ordered event numbers. Recheck plausible values at the planned positions before accepting fixed keys.
- **Pacing.** The batch mean is 2.000. The largest form deviation is 0.017 rounded. The 75 hard items comprise 29 applications and 46 judgments. All five forms put the first hard item at Q9. This predictable transition is a mild cost. E4 has the sharpest local jump at Q9–11 and Q17–19. E2 Q31–45 is the heaviest quarter at 1,130 seconds, still under an even 20 minutes. E5 concentrates five hard decisions in the final quarter but allows easy or medium work at Q58–60. These placements are plausible. Keep the opening exhibits in E4 short.
- **Load.** Sixty prompts with choices at 68 words, 24 individual exhibits at 55 and five shared exhibits at 120 total 6,000 words. This fits 5,500–7,000 and the 8% band, with prose sets below 150. Using 50/70/95 seconds leaves 100–145 seconds below the 4,400-second design ceiling and 500–545 seconds in the actual 4,800-second section. These are budgets. Measure the actual text once per shared exhibit and time complete forms.

## Topic demand

I counted the editorial demand beside each slot number, then checked whether at least one decision actually needs a case fact, a chain of consequences or a choice between constraints. Hardness and a skill letter alone do not establish this. Counts below are recognition / application / judgment across five forms. Each example is an existing reservation.

| Topic | R/A/J | Strongest evidence or limit |
|---|---|---|
| 1.1 | 5/1/0 | E5 Q35 traces the loss through a false sign-in. This is the weakest topic. |
| 1.2 | 3/2/2 | E3 Q28 evaluates remaining exposure when a code is shared. |
| 1.3 | 5/0/1 | E4 Q45 weighs network trust and data sensitivity. The sole judgment needs an explicit constraint. |
| 1.4 | 4/1/1 | E4 Q25 chooses independent checks against misinformation. |
| 1.5 | 2/0/4 | E1 Q39 evaluates a proposed restriction against the current configuration. |
| 2.1 | 9/6/4 | E4 Q60 weighs cost and loss of an activity. |
| 2.2 | 2/5/5 | E3 Q55 traces onward exposure from a low-value foothold. |
| 2.3 | 3/0/4 | E4 Q34 weighs scope and cost of power protection. |
| 2.4 | 3/6/3 | E1 Q23 balances coverage and interference with the camera. |
| 3.1 | 3/7/5 | E5 Q9 weighs exposure of another segment. |
| 3.2 | 4/1/2 | E2 Q27 reconciles useful wireless coverage and leakage. |
| 3.3 | 5/2/2 | E1 Q47 coordinates isolation and zone controls. |
| 3.4 | 2/6/5 | E4 Q19 compares the effect of state on returning traffic. |
| 3.5 | 8/8/9 | E4 Q10 reconciles novel attacks and resource limits. |
| 4.1 | 8/4/5 | E4 Q9 relates device evidence to operational severity. |
| 4.2 | 5/4/9 | E4 Q21 weighs the unintended consequences of expiry. |
| 4.3 | 4/3/5 | E5 Q13 judges residual exposure after partial updates. |
| 4.4 | 2/12/9 | E4 Q11 compares centralized coverage with its budget cost. |
| 5.1 | 2/6/7 | E4 Q17 assesses exposure across successive viewers. |
| 5.2 | 5/7/2 | E1 Q29 combines role and least privilege. E3 Q41 applies confidentiality constraints. |
| 5.3 | 7/1/1 | E4 Q28 and Q59 carry all the work beyond recognition. |
| 5.4 | 4/4/2 | E3 Q57 weighs strength and processing cost within one family. |
| 5.5 | 2/1/4 | E3 Q43 assesses a suggested input control. |
| 5.6 | 3/13/9 | E5 Q44 weighs what retrospective evidence can establish. |

**Higher-order work.** No topic is recognition-only. Topic 1.1 is starved of judgment and relies on a single application. In particular, E3 Q27 carries 1.C but is marked recognition. Naming the consequence of revealing a code alone would underuse that skill. Keep the actual probability and impact comparison visible there and the multi-step trace in E5 Q35. An optional improvement is to pair a genuine judgment at E3 Q27 with a compensating demand change elsewhere in E3, preserving the 20/20/20 split. There is no per-topic judgment quota. Topics 1.3 and 5.3 are thin, especially 5.3's dependence on E4. None of these observations requires changing the unit or skill totals. Inverse decisions vary substantially (4/3/14/18/16). All clear the planned minimum of three. Avoid formulaic evidence searches on E3–5.

## Shared sets and AI support

Positions are inclusive. Each form has four triples and one group of four, all within Q15–55. Each group crosses at least two skill categories and has one stimulus and owner. All five layouts differ. All include a log, a table and a document. The four-item block moves among the second, third and fourth positions.

| Exam | Sets in order | Feasibility and independence |
|---|---|---|
| 1 | 15–17 callback, 24–26 radio, 32–34 boundary, 40–43 facilities, 51–53 file audit | Well spaced. Separate fear from the authority cue. The radio consequence or AI alert must leave the diagnosis open. Distinguish outbound verdict from inbound exception and keep the facilities controls independent of the risk rating. File events need separate attribution and integrity evidence. |
| 2 | 17–19 media, 23–26 logins, 31–33 switch, 39–41 rollout, 48–50 storage | The login log must actually record history policy as well as sign-ins and privilege events. The switch review needs separate material for two AI judgments. Preserve distinct policy, rating and monitoring decisions in the late hard pair Q49–50. The media and rollout sets can separate conduct from consequences. |
| 3 | 19–21 listing, 27–29 approval, 34–36 door, 42–45 triage, 50–52 wireless | The listing can support rights, abuse and monitoring. Neither approval-code consequences nor door timing should name a neighboring diagnosis. The triage memo carries three AI reviews and a trust boundary. It is the tightest prose exhibit. Wireless inventory must contain the scanner facts for Q52 as well as names and settings. |
| 4 | 16–18 application, 25–27 advisory, 33–36 overnight, 44–46 travel, 53–55 incident | The application evidence leads into Q19's third consecutive hard decision. Keep event order readable. Separate motive from the misinformation cue, backup power from guard placement, and wireless reconnaissance from exposure. The final notice has two hard decisions and needs the F3–F4 repair. |
| 5 | 18–20 application, 26–28 switch, 35–38 sign-in, 43–45 files, 49–51 appliance | Keep code accountability separate from design. A scan alert must leave peer reach and baseline suitability open. The sign-in report needs independent cues for four decisions. File output must support both the time window and access classes. Appliance rows must carry service and resource data separately. |

The 19 AI reviews use **16 distinct exhibits**. Nine reviews occur in sets. All 19 are `output-review` with a concrete stimulus. A displayed model conclusion must be checked against observations or policy. A subject involving AI alone does not earn the tag.

| Exam | Tagged MCQs and review task | Distinct exhibits | Assessment |
|---|---|---|---|
| 1 | Q21 device rating, Q26 cutoff misses, Q39 restriction, Q59 rapid logins | 4 | Two tables and two logs give suitable evidence. Q59 needs adjudication of the model's claim to distinguish it from E3 B(i)'s diagnosis. |
| 2 | Q31 rule effect, Q33 switch risk, Q56 event sorting | 2 | At the three-slot floor. Q31 and Q33 must evaluate separate claims in the same review. Q56 needs an actual classification that can be checked. |
| 3 | Q23 probability, Q42 labeling, Q43 filtering, Q45 intervention time | 2 | Three of four share the memo. Distinct evidence for a label, a safeguard and response timing is feasible if concise. One endorsement repeated three times would fail. |
| 4 | Q1 delay, Q16 script alert, Q30 disruption rating, Q52 threshold | 4 | All logs, but different outputs and decisions. Preserve evidence of the underlying events and a stated tradeoff for the threshold. |
| 5 | Q18 code review, Q27 scan, Q32 exposure, Q58 score | 4 | The incident evidence in Q32 must establish exposure independently. A clean authentication log cannot establish offline work. Q58 needs a visible score and a claim to interpret. |

There are 11 log, six document and two table slots. Nine of the 19 reviews use 3.A or 3.C, while 1.A and 2.D receive none. That is a concentration to monitor. The written rule counts the student's review of displayed output, with no per-letter AI quota. The 3.A recognition slots (E2 Q56, E3 Q42 and E5 Q58) are particularly vulnerable to becoming definition recall.

## Work allocation and scenario registry

| Cluster | A3.1 | A3.2 | A3.3 | A3.4 | A3.5 | A3.6 | A3.7 | A3.8 | A3.9 | A3.10 | A3.11 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Slots | 16 | 12 | 21 | 24 | 31 | 29 | 27 | 29 | 31 | 39 | 41 |
| Hard | 1 | 2 | 4 | 5 | 14 | 5 | 9 | 5 | 5 | 11 | 14 |
| Exhibit-backed slots | 5 | 5 | 13 | 14 | 21 | 16 | 18 | 12 | 16 | 39 | 41 |

A3.1–9 own exactly 220 standalones by topic. A3.10 owns 12 documents and 39 members. A3.11 owns 13 technical exhibits and 41 members (19 log, 16 table, six output). The latter has four slots of headroom under 45. The load is workable because owners need 12 or 13 coherent shared exhibits, with independence checks for every member. A3.5 deserves comparable review time for 14 hard items and 21 distinct exhibits. No set is split.

**E4 format caution.** Q2 depends on the trailing plus in EK 5.2.D.4. The full permissions listing grammar in `specs/calibration.yaml` requires whitespace immediately after the nine mode bits. The permission helper accepts a plus but discards it when decoding mode bits. An explicitly identified mode-field excerpt in terminal output can display the marker without presenting a nonconforming full listing. Keep the decision tied to documenting a permissions check for 2.D. Do not require ACL evaluation beyond the marker. This is a drafting constraint, with no slot change needed if the excerpt suffices.

The [scenario registry](../../registry/scenarios.yaml) reserves distinct organizations, sectors, settings, people, accounts, hosts, domains, file names and address blocks. Each exam has six organizations, six sectors, eight settings, eight people, 12 users, 12 hosts, six domains, three address blocks and ten file names. All five FRQ hosts match their own first host. No cross-form or study-pool conflict surfaced. Real usage still needs checking in every drafted record.

## Section II feasibility

All five plans agree with the exam-file projections. Each uses one device, six numbered sources, 14 binary subparts across A–E, all five verbs, only categories 2 and 3, and one Write operation within the supported file-permission command family. Every source is used. Devices, password variants and their EKs, second attacks, firewall failures and permission changes each vary five ways. Reusing `chmod` is expected. The task it performs changes.

L means log, T table and M mixed. A plus joins source kinds used within a part. The last column counts subparts that use two or more sources.

| Exam and host | Sources S1–S6 | Points A–E | Kinds by part A / B / C / D / E | Joint |
|---|---|---|---|---|
| 1 · station print server · `press-elm` | L T T L T L | 2/2/3/3/4 | L+T / L+T / T / L+T / L+T | 9 |
| 2 · orchard gateway · `dew-hub` | M L T L T T | 2/2/3/3/4 | L+M / M+T / L+T / M / M+T | 8 |
| 3 · render workstation · `cel-forge` | T T L L T L | 2/2/3/3/4 | L+T / L / L+T / T / L+T | 9 |
| 4 · survey laptop · `cairn-kit` | L T T T L T | 3/4/2/2/3 | L+T / T / T / T / L+T | 4 |
| 5 · stockroom database host · `tally-bay` | T L T T T L | 4/3/2/3/2 | L+T / T / L+T / T / T | 8 |

I stress-tested the plan's eight minutes to read, 35 to respond and seven to review with a separate estimate. I allowed 1.25 minutes to Identify, 2 to Describe, 2.25 to Determine, 2.5 to Explain or Write, and 0.5 per source after the first in a criterion for lookup and citation. These are reviewer assumptions for short responses, with all initial reading and final checks outside the part estimates. I did not time actual solves.

| Exam | A | B | C | D | E | Response min | Total min | Verdict |
|---|---|---|---|---|---|---|---|---|
| 1 | 4.50 | 5.00 | 7.25 | 8.75 | 8.50 | 34.00 | 49.00 | Feasible, close |
| 2 | 3.75 | 5.75 | 7.00 | 5.75 | 9.50 | 31.75 | 46.75 | Feasible |
| 3 | 4.25 | 4.25 | 7.00 | 7.75 | 10.50 | 33.75 | 48.75 | Feasible, close |
| 4 | 6.50 | 9.25 | 4.75 | 4.50 | 6.75 | 31.75 | 46.75 | Feasible |
| 5 | 9.00 | 5.75 | 5.25 | 8.75 | 4.25 | 33.00 | 48.00 | Feasible |

- **E1.** A needs both S1 failures and S2 confirmation of tailoring. B uses the same policy, C narrows others' write access and D resolves an earlier allow shadowing a deny against an observed connection. E remains local to the ransomware incident except for the monitoring choice. S2 is used nine times. Keep policy and findings easy to distinguish, particularly for D(iii)'s three-source check. F1 affects novelty.
- **E2.** A separates local jamming symptoms from confirmation. B compares the maintenance range with a broad rule. C needs S4 and S5 together to establish use of exposed credentials. D returns to the map for wireless and segment controls. E uses duties and ownership to derive a numeric mode. S1 appears ten times. Its numbered requirements must sit close to the map and include the necessary ranges. Wireless protection cannot be credited as a remedy for radio interference. See F2.
- **E3.** A and C share the workflow and history. The Trojan inference needs affirmative evidence of disguised behavior beyond an unapproved install. B requires a credible spraying pattern without exposing secrets. D changes owner execution while preserving other rights. E alone takes about 10½ minutes to reconcile reversed direction with authorized traffic, including S1, S5 and S6 in E(iv). A compact workflow index matters because nine criteria return to S1.
- **E4.** A compares observed broadcasts with the authorized inventory. B can stay on one incident table if it confirms word-list use independently of sign-in records. C and D reuse a key-file listing and custody rules for owner-only access and the reason for protection. E uses required services and firewall events to diagnose the wrong port. Four joint criteria and two concentrated tables reduce lookup load. See F3–F5.
- **E5.** A needs validation evidence and policy to distinguish the query anomaly safely, with no live input. B requires a confirmed precomputed match, distinct from E4's word list. C needs an explicit default deny, a missing permitted exception and the matching denial. D adds group write without changing the other classes. E separates application roles from file authority. S1 appears eight times. Keep its obligations indexed so that E can be earned independently of D. See F4.

Adding only 15 seconds per extra source lookup would cost E1 and E3 another 2½ minutes each, consuming part of their review reserve. Timed checks after drafting should start with those two. Require genuine joins, independent scoring and clear references. One criterion should not depend on a prior answer being correct.

## Verification and remaining gate work

The production command ran offline from the unmodified archive with the locked environment, CPython 3.12.13, without a fixture index override.

```text
$ uv run --frozen apcy blueprint check
notice: index: specs/framework
apcy blueprint check: ok (5 blueprint(s))
```

`apcy framework check` and the separate two-form fixture blueprint check also passed. The following targeted test run passed **1,132 tests**. It covers the derived count and fingerprint tables, the plan-to-matrix projection, cluster ownership, scenario reservations and the comparison of planned fingerprints across sections.

```sh
uv run --frozen pytest -q tests/test_exam_plans.py tests/test_blueprint.py \
  tests/test_drafted.py tests/test_frq.py tests/test_verify_runner.py \
  tests/test_content_lint.py tests/test_dupes.py
```

| Drafting gate | Local evidence at this commit |
|---|---|
| `validate` | Fixtures and schema samples passed, four targets. |
| `verify` | Fixtures passed, 18 script-verified and 68 conceptual. |
| `blueprint conform` and `keys check` | CLI and positive and negative fixture tests in `test_drafted.py` passed, including complete-mode checks. Neither is a separate line in `registry/gates.txt`. |
| `dupes` | Comparison tests and the 370 planned fingerprints passed. The default CLI excludes fixtures, so its empty-bank result offers no wording evidence. |
| `registry check`, `lint safety`, `lint style` | All three passed in an isolated copy of the archived registry and tooling fixtures. Three nonblocking length warnings in `fx-verify` Q2, Q8 and Q9. |
| `frq check` | The full fixture passed with 14 judgment-only criteria. `frq gate` also passed for all three fixtures. |

All named implementations are present. These checks establish local tool readiness on the reviewed revision. They cannot certify hosted main CI or future exam records. The stale issue-branch annotations in the drafting material should not be used to omit working commands.

| #24 acceptance item | Status and next action |
|---|---|
| Independent commit-specific reports covering all 79 rows | This report supplies Astra's review. The orchestrator must confirm the other independent review at the same revision. |
| No open findings, disputes resolved | **Open F1–F5.** Return to #23, record any disposition and obtain independent rechecks on the resulting SHA. |
| Production check | Passed here. Repeat on the actual freeze revision. |
| Tracker SHA and SHA-256 pins | Pending approval. The table freshness test checks agreement with regenerated output, so a coherent change to both would pass it. Pin the approved files by hash and record the same manifest and commit on the tracker. |
| Post-freeze change procedure | The [drafter brief](../../docs/drafting/drafter-brief.md) requires a stop and a slot request. Add the missing sequence under `docs/drafting/` covering a change issue, recorded decision, approved edit, refreshed hashes and pin test, and a decision-log entry. |
| Drafting issue status | The archive cannot establish historical labels. The gate owner must confirm that none of the blocked drafting issues entered `status:in-progress` before closure. |
| All self-gates green on main or named as open | Local evidence above. Confirm hosted checks on the accepted main commit and identify any still-open gate in the gate comment. |

The procedural steps belong to #24. They are separate from the five decisions returned to the author. No tracker or repository updates were made in this review.

## Record of all 79 LO comparisons

Every row below is assessed across E1–E5. Each Q number belongs to the column's exam. The parenthesis gives the planned evidence. A part letter with a Roman numeral gives a Section II criterion and its actual source references. A dash means the LO is absent from both sections. A criterion with two LOs appears in both rows. Decision labels are shortened for navigation. The last column gives my comparison, including distinctions the drafter must preserve. F1–F5 are the open findings above.

### Unit 1 · Introduction to Security

| LO | E1 | E2 | E3 | E4 | E5 | Decision comparison |
|---|---|---|---|---|---|---|
| 1.1.A | — | Q14 information elicitation (message) | Q11 deadline versus threat (case) | — | — | Elicited disclosure versus the pressure cue. Recognizing what is requested and separating two tactics need different facts. |
| 1.1.B | Q15 fear-driven compliance (message) | — | — | Q56 compressed deliberation (case) | — | Fear motivates compliance in E1. E4 turns on the effect of a deadline on deliberation. Neither needs a new tactic. |
| 1.1.C | — | — | Q27 exposed login code (message) | — | Q35 counterfeit sign-in loss (message) | E3 concerns a disclosed code. E5 must trace the link, false sign-in and loss. That chain carries the topic's only application. |
| 1.2.A | Q30 atypical login cluster (log) | Q23 guessing warning pattern (sequence) | — | — | — | Both work backward from suspicion. Keep E1 on a specific deviation from normal timing and E2 on comparing sequences. Two plain failure bursts would repeat the same decision. |
| 1.2.B | A(i) tailored dictionary guessing (S1+S2)<br>A(ii) target-specific list corroboration (S1+S2) | Q3 predictable date substitution (case) | — | Q8 dictionary guess source (case) | — | Predictable construction differs from inferring the source of a personal list. E1 A needs corroboration independent of the burst to identify tailoring. |
| 1.2.C | Q5 unique passphrase storage (case) | — | Q28 code sharing residual risk (policy) | — | Q36 hints and second factor (policy) | Storage and uniqueness, remaining exposure when a code is shared, and coordinating two safeguards lead to different choices. |
| 1.3.A | — | — | Q60 novel tool capability (case) | — | Q34 adversary motivation (case) | Capability and motive are independent dimensions. The named motive in E5 stays at recognition. |
| 1.3.B | Q25 jammed wireless availability (log) | — | — | Q44 beacon survey activity (message) | — | Service loss and reconnaissance differ. E1 Q25 must leave the diagnosis in Q24 open. |
| 1.3.C | — | Q51 VPN observer shift (figure) | — | Q45 name and sensitivity (policy) | — | Who can observe traffic differs from whether to trust a network for given data. E4 needs a supplied risk tolerance because the EK gives no universal choice. |
| 1.4.A | — | Q5 fluent message trust (case) | Q8 synthetic voice trust (case) | Q26 polluted training sources (message) | — | Removing a language cue, simulating identity and compromising a training source act at different stages. Keep E2 and E3 tied to the specific cue. |
| 1.4.B | Q17 shared secret check (policy) | — | — | Q25 independent checks (message) | Q53 chatbot disclosure restraint (case) | Identity confirmation, independent verification of a claim and restraint before disclosure cover different failure modes. |
| 1.5.A | Q39 proposed access restriction (setting) | Q31 unreviewed detection rule (message) | — | — | Q18 code review accountability (message) | All three involve human oversight. Distinguish the fit of a proposed restriction, the detection effect of a change and responsibility for a code decision. A generic call for review would answer all three. |
| 1.5.B | — | — | Q42 rapid event labeling (message) | Q1 automatic response delay (alert) | Q22 event volume bottleneck (case) | Rapid classification, delay after detection and the volume bottleneck distinguish recognition, automated action and the need for assistance. |

### Unit 2 · Securing Spaces

| LO | E1 | E2 | E3 | E4 | E5 | Decision comparison |
|---|---|---|---|---|---|---|
| 2.1.A | Q16 authority claim (message) | — | Q29 fabricated support role (message) | — | Q38 scarcity versus urgency effects (message) | An asserted power relationship differs from an invented reason for contact. E5 distinguishes scarce supply from a short deadline. |
| 2.1.B | — | Q17 authorized insider status (message) | — | Q27 cause-driven motive (message) | Q10 organized financial motive (case) | Prior authorization separates insiders. E4 and E5 distinguish cause and profit. Motive must be visible independently of the attack type. |
| 2.1.C | — | Q28 initial foothold sequence (log) | Q46 persistence versus movement (sequence) | — | Q56 missing activity records (log) | The records cover entry, continued access versus movement, then concealment. An unexplained gap alone would be weak proof of the last. |
| 2.1.D | Q57 risk register completeness (table) | Q7 adversary capability weight (case) | — | Q24 threatened intangible asset (case) | Q33 annual operational loss record (table) | Completeness, likelihood weighting, asset identity and the quantified consequence each test a different component of the risk record. |
| 2.1.E | — | Q42 retained exposure (case) | — | Q60 activity retirement cost (case) | — | Estimating what remains after controls and weighing the cost of ending an activity require different comparisons. |
| 2.1.F | — | — | Q18 corrective versus detective (case) | Q35 type and function (setting) | — | E3 needs the monitoring function. E4 needs both type and function. Preserve the framework's corrective classification for intervention. |
| 2.1.G | Q43 surviving access barrier (policy) | — | Q24 complementary controls (case) | — | — | Predicting the protection that survives a failure differs from designing complementary coverage before failure. |
| 2.2.A | Q18 discarded record recovery (case) | — | Q35 assisted entry awareness (log) | Q31 visual observation route (figure) | Q1 duplicated badge activity (sequence) | Discarded material, awareness during entry, visual access and a duplicated badge have separate cues. Door duration alone cannot distinguish awareness in E3. |
| 2.2.B | Q49 single power dependency (figure) | Q19 physical copy exposure (message) | — | Q33 outage severity (table) | — | Tracing the single power dependency differs from ranking outage severity. E2 follows physical access to a data loss. |
| 2.2.C | Q40 open records room rating (message) | Q34 unlikely low-value loss (case) | Q55 secondary access foothold (figure) | Q51 uncontrolled entry rating (case) | Q47 indirect physical risk (table) | Direct exposure, low value with low probability, an onward path, evidence supporting a rating and comparing indirect risks are viable. E5 needs a real comparison to avoid replaying E3. |
| 2.3.A | — | Q53 clean desk requirement (case) | Q30 badge training objective (case) | — | — | A desk policy governs materials. Badge training governs staff conduct. Both are limited to recognition. |
| 2.3.B | Q41 badge and cabinet layers (policy) | Q15 perimeter and entry barriers (figure) | Q36 single person passage (log) | Q34 standby power coverage (table) | Q25 removable device controls (case) | Room plus cabinet controls, perimeter priorities, single-person passage, power continuity and removable media require different interventions. E2 must retain the outer barrier decision. |
| 2.4.A | Q42 guard intervention cue (message) | — | Q10 motion sensor purpose (case) | Q50 recorded camera coverage (figure) | Q2 personnel reporting (case) | Guard action, sensor indication, recorded field of view and staff reports are different routes to observation. |
| 2.4.B | Q23 tamper resistant sightline (figure) | Q37 hallway nuisance alarms (figure) | — | Q36 guard coverage plan (table) | Q16 fixed vestibule guard (figure) | Sightline and tamper risk differ from motion false alarms. E4 needs a coverage allocation, E5 a fixed observation point. The vestibule itself is preventative. |
| 2.4.C | Q35 abnormal door dwell (log) | Q6 motion alert corroboration (alert) | Q34 camera route reconstruction (sequence) | — | Q8 confirmed motion event (log) | Door dwell and a camera route are distinct. Keep E2 on the meaning of corroboration and E5 on selecting the matching record from a known event. |

### Unit 3 · Securing Networks

| LO | E1 | E2 | E3 | E4 | E5 | Decision comparison |
|---|---|---|---|---|---|---|
| 3.1.A | Q22 switch table saturation (case) | Q2 misdirected name record (log) | Q26 broadcast denial signal (log) | Q58 false address binding (figure) | Q39 broadcast exposure (case) | E1 infers a switch condition and E5 predicts exposure after it. The intervening cases require a misleading name record, a reply flood and a false address association. |
| 3.1.B | Q32 unfiltered disruption route (table) | Q33 exposed switch risk (message) | Q31 unauthorized access point path (figure) | Q46 exposed wireless payload (message) | Q26 peer device reach (sequence) | An unfiltered route, a reachable switch port, an unauthorized radio bridge, readable traffic and peer reach expose different paths. E2 must evaluate the impact as well as the port condition. |
| 3.1.C | Q31 low yield network exposure (case) | Q10 traffic integrity rating (table) | Q52 scanner disclosure record (table) | Q30 service interruption risk (log) | Q9 critical segment spillover (figure) | Effort versus yield, alteration, reconnaissance, interruption and onward reach supply distinct rating grounds. Mere repetition of a severity label would lose these distinctions. |
| 3.2.A | — | Q32 port security record (policy)<br>D(i) wireless policy and encryption (S1) | Q48 remote tunnel policy (case) | Q49 wireless policy scope (case) | Q24 router account policy (policy) | The administrative scope changes among switch, tunnel, wireless and router. E2 D combines the wireless policy with an actual control. |
| 3.2.B | Q38 wireless encryption upgrade (case) | Q27 signal footprint adjustment (figure)<br>D(i) wireless policy and encryption (S1) | Q50 beacon and protection settings (setting) | — | — | Strength of protection, physical coverage and the joint discovery and protection settings differ. E2 D must separate confidentiality from interference. |
| 3.3.A | Q19 screened subnet role (figure) | Q8 virtual LAN recognition (case)<br>D(iii) separated control segment (S1) | Q13 subnet boundary (figure) | Q4 public vs internal zone (case) | Q3 subnet breach containment (figure) | Public hosting, logical separation, locating a boundary, comparing zone roles and predicting containment require different uses of segmentation. Keep E2 Q8 at recognition and D(iii) tied to its map. |
| 3.3.B | Q47 isolation and zone policy (figure) | D(ii) sensor zone isolation (S1) | Q33 restricted cross-zone impact (case) | Q32 switch port limit (setting) | Q21 distinct zone safeguards (case) | Layer choice, isolation effects, a port limit and distinct policies are separable. E2 D(ii) must require the actual map path to distinguish it from E3 Q33. |
| 3.4.A | Q13 connection state awareness (message) | — | — | Q19 return traffic treatment (table) | Q48 application inspection capability (case) | E1 identifies what connection state adds. E4 compares outcomes on return traffic. E5 recognizes application inspection. |
| 3.4.B | Q33 outbound service decision (table) | Q54 shadowed outbound deny (setting) | Q15 direction and service match (table) | — | Q30 first applicable rule (setting) | Service verdict, effect of an obscured deny, reverse match and priority are viable. E2 needs a change in outcome under an altered order to stay distinct from E5's current winning rule. |
| 3.4.C | — | Q60 all internet boundaries (case) | Q58 independent zone filters (figure) | — | Q12 uncovered egress path (figure) | Complete perimeter coverage, priority among internal zones and locating one uncovered egress are different scales of placement. |
| 3.4.D | Q34 scoped inbound exception (setting) | Q1 explicit final denial (table) | — | Q38 required source boundary (setting) | — | A narrow inbound exception, final denial and evidence for a required source range separate configuration from reverse justification. Supply the ranges. |
| 3.5.A | Q11 multi-device correlation (log) | Q11 inline automatic blocking (case) | Q40 passive sensor alert (log) | Q15 network record origin (case) | Q46 sensor and blocker events (log) | Correlation, intervention, a passive alert, record origin and comparing two actions are different. E5 needs evidence of both devices' effects. |
| 3.5.B | Q26 model cutoff misses (alert) | Q56 high-volume event sorting (alert) | Q23 maliciousness probability (alert) | Q52 lowered alarm threshold (alert) | Q58 model score interpretation (log) | Missed detections, volume reduction, evidence for a probability estimate, a threshold tradeoff and interpreting a score fit. E3 needs the evidence behind a label, E5 the meaning of its value. |
| 3.5.C | Q45 clean traffic baseline (table) | Q47 fast known pattern monitor (case) | Q7 critical traffic hybrid (case) | Q10 novel threat resource fit (case) | Q28 baseline suitability (log) | E1 needs an uncompromised reference interval, E5 evidence of steady traffic. Speed, criticality and novelty under cost constraints drive the other selections. |
| 3.5.D | Q2 investigation fatigue (case) | Q36 peak load detection lag (log) | Q56 detector budget tradeoff (case) | Q6 silent detector warning (case) | Q14 alert workload reduction (table) | Operational fatigue, latency, acquisition and running costs, undetected activity and workload relief differ. E5 must weigh both speed and accuracy. |
| 3.5.E | Q24 local radio interference (log) | Q16 switch address surge (sequence)<br>A(i) wireless jamming (S2)<br>A(ii) interference confirmation (S1+S2) | Q51 deceptive network name (table) | Q39 redirection record check (log)<br>A(i) evil twin (S1+S2)<br>A(ii) lookalike broadcast (S1)<br>A(iii) repeated radio surveys (S1+S2) | Q27 unusual internal scan (alert) | The five MCQ signals differ. Keep E1 Q24 on tentative interference and E2 A(i) on confirmed jamming, with A(ii) independently assessing the confirmation method. Resolve the repeated lookalike selection under F5. |

### Unit 4 · Securing Devices

| LO | E1 | E2 | E3 | E4 | E5 | Decision comparison |
|---|---|---|---|---|---|---|
| 4.1.A | Q44 embedded controller exposure (case) | Q55 shared service role (case) | — | Q48 handheld computing role (figure) | Q49 connected appliance role (table) | Embedded control and connected appliances can overlap. E1 needs dedicated function, E5 networked everyday equipment. Server and handheld roles are distinct. |
| 4.1.B | Q1 self-propagating malware (log) | Q57 memory-resident threat (output) | Q53 conditional trigger versus encryption (case) | — | Q5 disguised software indicator (log) | Spread, memory residence, a trigger versus encryption and disguise differ. E5 can use a numbered event for the numeric key. Behavior has to establish disguise. |
| 4.1.C | — | Q39 unpatched system route (table) | Q49 removable media autorun (log) | Q42 firmware configuration risk (case) | Q11 unfiltered service access (output) | Absent fixes, automatic media execution, startup protections and reachable services create different paths to harm. |
| 4.1.D | Q21 remote device risk (table) | Q40 essential node likelihood (setting) | Q3 limited device damage (case) | Q9 storage extortion severity (log) | Q17 sensitive endpoint rating (case) | Remote exposure, likelihood for an essential node, limited harm, storage disruption and comparing endpoints can separate the five records. Each 1.D decision must include likelihood and impact. |
| 4.2.A | Q10 salted verification outcomes (parameter) | Q21 retired hash replacement (parameter) | Q54 repeatable digest length (case) | Q54 cross-account hash separation (policy)<br>B(iii) salt and length controls (S4)<br>B(iv) stored verifier purpose (S4) | Q31 collision risk conditions (case)<br>B(iii) salt effect on equal passwords (S3) | Verification against a stored value, retiring an algorithm, fixed length and collision conditions are separable. E4 Q54 and E5 B(iii) duplicate the salt consequence under F4. |
| 4.2.B | Q28 service lockout limits (case) | Q44 reuse across accounts (log)<br>C(i) credential stuffing (S4+S5) | Q9 broad guess exposure (log)<br>B(i) password spraying (S4) | Q37 default account exposure (sequence)<br>B(i) offline dictionary attack (S4) | Q37 password-only rights (message)<br>B(i) rainbow table attack (S3) | Rate limits, reuse, broad guesses, defaults and permissions imply different risks. Section II classifies evidence of particular attacks. A rating alone must not identify the later diagnosis. |
| 4.2.C | Q37 independent factor pair (case)<br>B(ii) second factor and throttling (S1+S2) | Q30 possession plus biometrics (case)<br>C(iii) independent proof of possession (S4+S5) | — | — | Q15 changed location acceptance (case) | E1 pairs knowledge with possession. E2 needs a genuine comparison of possession and biometrics, E5 a location change. The FRQ safeguards must address their incidents. |
| 4.2.D | Q8 lockout threshold (table)<br>B(i) temporary lockout purpose (S2)<br>B(ii) second factor and throttling (S1+S2) | Q24 history window setting (log) | Q14 length and complexity policy (setting) | Q21 expiry predictability (setting)<br>B(iii) salt and length controls (S4) | Q41 minimum length compliance (case)<br>B(ii) exposed account reset policy (S3) | Lockout, history, length plus complexity, expiry and compliance use different policy levers. Separate applying a threshold from explaining its purpose and resetting exposed accounts. |
| 4.3.A | — | Q18 peripheral use policy (policy) | Q6 managed installation request (message)<br>A(i) installation approval boundary (S1)<br>A(ii) unapproved plugin impact (S1+S3)<br>C(iii) approval plus scanning (S1+S3) | Q55 password policy revision (policy) | — | Peripheral restrictions, the request process and policy revision are distinct. E3 A and C must use actual approval limits and consequences beyond the MCQ request path. |
| 4.3.B | Q54 quarantine isolation (case)<br>E(iv) containment by quarantine (S6) | — | Q22 known malware containment (case)<br>C(iii) approval plus scanning (S1+S3) | Q29 matching signature evidence (case) | — | Matching evidence and choosing combined controls differ. E1 tests the isolation effect twice under F1. |
| 4.3.C | — | Q41 OS and application updates (setting) | — | Q40 security update status (output) | Q13 update coverage gap (log) | Selecting coverage, recording update status and judging remaining exposure require different artifacts and conclusions. |
| 4.3.D | Q50 unauthorized transfer filter (setting)<br>D(i) shadowed deny (S3+S4)<br>D(ii) bound the general allow (S2+S3)<br>D(iii) retained printer access (S2+S3+S4) | B(i) overbroad source range (S1+S3)<br>B(ii) restrict to maintenance range (S1+S3) | Q39 host priority outcome (table)<br>E(i) reversed filter direction (S5+S6)<br>E(ii) export limiting effect (S1+S6)<br>E(iii) outbound protocol constraint (S1+S5)<br>E(iv) unaffected render traffic (S1+S5+S6) | E(i) incorrect service port (S5+S6)<br>E(ii) approved destination service (S6)<br>E(iii) unrelated service rejection (S5+S6) | Q50 service-specific source filter (table)<br>C(i) missing allow before default deny (S5+S6)<br>C(ii) limited stockroom exception (S1+S5) | The MCQs separate limiting outbound transfer, current rule priority and service-specific sources. The five FRQs diagnose different faults. E5 Q50 must address source choice independently of inserting the missing exception in C. |
| 4.4.A | Q3 prior process events (sequence)<br>Q48 unexpected service entry (output)<br>E(i) ransomware (S6)<br>E(ii) mass file change timeline (S6) | Q26 elevated access trail (sequence) | Q32 known malware digest (parameter)<br>B(ii) multi-account activity monitor (S4)<br>C(i) Trojan (S1+S3)<br>C(ii) unexpected background process (S3) | Q3 system event indicator (log) | Q40 expected behavior indicator (log) | E1's two inverse tasks require process history and a service entry respectively. Privilege, digest, event and expected behavior are distinct from each other and the FRQ attack timelines. |
| 4.4.B | Q14 low-memory monitor (case) | Q52 fleet monitoring cost (case) | Q47 sensitive endpoint pair (table) | Q11 central alerting budget (table) | Q51 limited local capacity (table) | Distinguish thin resources from inability to run a local monitor, and fleet licence arithmetic from the value of centralized alerting. E3 uses criticality. |
| 4.4.C | Q12 scanning delay (table) | Q12 late interception value (case) | Q1 resource contention (case)<br>Q12 signature evasion gap (log) | Q22 low false alarm profile (case) | Q54 low-overhead scan tradeoff (case) | E3's resource contention and missed signature are distinct. Across forms separate scanner latency from host slowdown, late intervention, false alarms and a combined tradeoff. |
| 4.4.D | Q59 rapid multi-account attempts (log)<br>A(i) tailored dictionary guessing (S1+S2)<br>A(ii) target-specific list corroboration (S1+S2) | Q25 unusual origin success (log)<br>C(i) credential stuffing (S4+S5)<br>C(ii) anomalous session origin (S4) | Q25 single-account failure burst (sequence)<br>B(i) password spraying (S4) | Q14 default login burst (sequence)<br>Q53 offline evidence limit (message)<br>B(i) offline dictionary attack (S4)<br>B(ii) absence of login attempts (S4) | Q32 offline risk after hash exposure (alert)<br>B(i) rainbow table attack (S3)<br>B(ii) exposed account reset policy (S3) | Spray, origin, single-account failures, default credentials, missing evidence and exposure risk differ within the MCQ table. E4's two slots are separate. Section II repeats decisions under F2 and F3. |

### Unit 5 · Securing Applications and Data

| LO | E1 | E2 | E3 | E4 | E5 | Decision comparison |
|---|---|---|---|---|---|---|
| 5.1.A | Q51 shared edit disruption (log) | Q22 unencrypted media theft (case) | Q20 unauthorized edit path (mode) | Q13 excessive administrator reach (case) | Q6 illicit read severity (log) | Operational interruption, theft of readable media, obtaining edit rights, administrator reach and the severity of a read differ. E3 must trace permissions, E1 the resulting impact. |
| 5.1.B | Q46 excess input damage (case) | Q9 persistent script effect (log) | Q44 unchecked input boundary (policy) | Q17 repeated viewer exposure (sequence) | Q19 input trust assumption (message) | Excess length, persistent execution, missing checks, breadth of exposure and the assumed input type are viable. E4 must quantify affected viewers or scope beyond E2's mechanism. |
| 5.1.C | Q9 sensitive record loss (case) | Q49 restricted data risk (message) | Q5 low-sensitivity file rating (case) | Q23 data integrity risk record (table) | Q52 regulated file loss (case) | E1 weighs breach likelihood and harm. E2 and E3 distinguish sensitivity tiers, E4 records integrity risk, E5 justifies consequences for regulated material. Do not infer a rating solely from regulation. |
| 5.2.A | Q20 lifecycle protection pair (case) | Q48 handling label purpose (policy) | — | Q20 sensitive record class (case) | — | Protection by data state, the use of labels and identifying a record class demand different knowledge. |
| 5.2.B | — | Q13 key management policy (case) | Q16 web protection scope (case) | — | — | Key handling and the assessment and repair of web applications belong to separate policies. Both slots are recognition. |
| 5.2.C | Q29 restricted role bundle (case) | E(ii) least privilege bound (S1) | Q41 confidentiality level decision (table) | Q43 discretionary owner authority (case)<br>D(ii) custody review record (S3) | Q60 rule-based operation condition (setting)<br>A(iv) input check plus role (S1+S2)<br>E(i) inventory role assignment (S1)<br>E(ii) application vs file rights (S1+S4) | Roles, confidentiality levels, owner discretion and operation conditions differ. Section II adds least privilege, custody and a distinction between application and file authority. |
| 5.2.D | Q7 effective group access (mode)<br>C(i) others’ write access (S5)<br>C(ii) queue integrity after restriction (S2+S5)<br>C(iii) remove other write (S2+S5) | Q59 symbolic execute removal (mode)<br>E(i) technician group membership (S1+S6)<br>E(iii) numeric calibration mode (S1+S6)<br>E(iv) retained owner editing (S1+S6) | Q19 proposed mode outcome (mode)<br>D(i) missing script right (S1+S2)<br>D(ii) grant owner execute (S1+S2)<br>D(iii) unchanged group rights (S2) | Q2 extended permission indicator (mode)<br>C(i) excess private-key readers (S3)<br>C(ii) owner-only key file (S3) | Q45 authorized writer class (output)<br>D(i) stock edit access gap (S1+S4)<br>D(ii) add group write (S1+S4)<br>D(iii) unchanged outsider access (S1+S4) | Effective access, symbolic removal, numeric effect, the extended-permission marker and inferring writers differ. The five Write operations also differ. See the E4 format caution. |
| 5.3.A | Q27 ciphertext state (case) | Q20 shared key search effort (case) | — | Q28 shared secret handling (case) | Q23 chunk processing characteristic (case) | Ciphertext, search effort, protecting a shared secret and processing units cover different properties. E4 needs complementary safeguards to earn 2.B. |
| 5.3.B | Q6 select file decryption operation (output) | Q4 invariant block size (parameter) | Q59 stored file AES (case) | Q59 round-trip password (output) | Q42 symmetric tool recognition (output) | Operation selection and reuse of the same secret in a round trip are separable. Block size, purpose and tool recognition differ. Keep the last at named depth. |
| 5.4.A | Q36 public encryption role (case) | Q43 private key custody (case) | — | D(i) protected recipient secret (S3) | Q7 recipient key requirement (case) | E1 explains the sender's operation, E2 custody and E5 the need for the paired recovery key without prior sharing. E5 must avoid simply naming the sender's encryption key again. E4 D concerns exposure. |
| 5.4.B | Q55 binary keyspace (case) | — | Q57 same algorithm strength (parameter) | Q47 length from mean guesses (case) | Q4 hardware speed and key choice (case) | Total space and recovering a length from average effort use different quantities. E3 compares within an algorithm, E5 judges the effect of faster hardware. |
| 5.4.C | — | Q35 public export artifact (output) | Q2 asymmetric family recognition (case) | Q7 decryption key selection (output) | — | Locating an export and selecting the recovery key use opposite ends of the tool workflow. E3 recognizes the algorithm family only. |
| 5.5.A | — | Q38 vendor accountability (case) | Q4 protective initial settings (setting) | — | Q20 development-stage safeguards (policy) | Accountability, initial settings and development choices act at different points. The last needs a choice among complementary safeguards. |
| 5.5.B | Q56 data entry checks (case) | — | Q43 unsafe character filtering (message) | Q41 rejected untrusted data (case) | Q57 boundary validation change (setting)<br>A(iv) input check plus role (S1+S2) | Purpose, evaluating filtering, the effect of rejection and applying a boundary change are separable. E5 A adds role restrictions and must preserve independence from Q57. |
| 5.6.A | Q52 audit attribution (log) | Q45 why decoy access is unusual (case) | Q37 digest inventory signal (log) | Q18 audit sequence for submission (sequence) | Q59 decoy alert trigger (case)<br>A(iii) live query event review (S2) | Attribution, why a decoy is suspicious, a digest signal, event order and the event that fires an alert differ. E5 must distinguish the trigger from the rationale in E2. |
| 5.6.B | Q58 high-value data monitoring (case)<br>E(iii) queue integrity monitor (S2+S6) | Q50 classification-led monitoring (policy) | Q21 critical file review (output) | Q12 organization-wide transfer monitor (case) | Q55 affordable integrity monitoring (case) | E1 prioritizes among assets, E2 applies classification rules, E3 chooses a method for a given file, E4 weighs transfer visibility and E5 justifies a cost limit. E1 E(iii) needs queue-specific evidence. |
| 5.6.C | Q53 unchanged copy blind spot (alert) | Q58 live and late alerts (log) | Q45 immediate review benefit (message) | Q5 decoy notification timing (log) | Q44 retrospective review limit (output)<br>A(iii) live query event review (S2) | Unchanged copying, comparing response times, intervening during an incident, finding the decoy timestamp and limits of retrospective evidence are distinct if E5 uses what the history can establish. |
| 5.6.D | Q60 baseline digest mismatch (output) | Q46 modified release file (table) | Q38 unchanged file expectation (output) | Q57 matching digest utility (output) | Q43 digest change window (parameter) | The closest MCQ pair is E1 and E2. Require comparability of baseline and current output in E1, file identity in E2. E3 predicts equality, E4 selects a utility and E5 brackets the change. |
| 5.6.E | Q4 excessive request length (log) | Q29 suspicious query field (sequence) | Q17 abnormal path evidence (log) | Q16 client script alert (alert) | Q29 request size outliers (alert)<br>A(i) SQL injection (S2)<br>A(ii) non-data query markers (S1+S2) | Request length, query evidence, a path anomaly and a script alert differ. E5 Q29 needs support for a flagged outlier beyond picking the longest line in E1. E5 A must compare event and policy evidence. |

**Coverage check.** 79 LO rows, 395 exam cells, 300 MCQ references and 83 FRQ references covering all 70 distinct criteria. The current revision remains **CHANGES** pending F1–F5.
