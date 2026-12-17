# Issue #24 final blueprint freeze gate: commit 30eaa04

**Verdict: CHANGES.** One required change (F1). It touches one concept label on Exam 3 and one README reservation; no count, key, position, difficulty or skill total moves. Everything else in the gate passes.

| | |
|---|---|
| Commit reviewed | `30eaa04521eaa517f6514a2085b636a8e4dd12f4` ("Reserve distinct blueprint decisions within and across exams (#23) (#175)", 2026-12-17 16:20 +0900) |
| Reviewed from | `git archive` of that commit, extracted to a disposable directory. The checkout was not edited. |
| Reviewer | Claude (Fable 5.2), review sub-agent, working independently |
| Date | 2026-12-17 |
| Coverage | Every one of the 79 LO rows of the LO × exam table, all 300 Section I slots and all 70 Section II criteria were read. The disposition table in section 7 has one row per LO. |
| `apcy blueprint check` | Passes at this commit: `ok (5 blueprint(s))`, exit 0 |

## 1. What approval needs

Fix F1 and I approve. A re-review can be limited to the Exam 3 slot 15 line, the new README text, the refreshed derived tables and a rerun of `apcy blueprint check` and `tests/test_exam_plans.py`.

Sections 5 and 6 list advisories and observations. None of them blocks the freeze. Advisories A1 and A2 are README sentences that could ride in the same commit as F1; A3 is outside the blueprint files and matters before the first drafting issue starts.

## 2. Required change

### F1. Exam 3 Q15 decides on the facet that Exam 3 FRQ E(i) diagnoses

**What the plan says.**

- `blueprints/exam-3.yaml`, slot 15: LO 3.4.B, EK 3.4.B.3 only, skill 2.C, config-table, hard, key A, `infer / table-row / inverse`, concept `direction-and-service-match`.
- `blueprints/frq-matrix.yaml`, exam-3: `firewall_failure: reversed-filter-direction`. Part E(i) is a one-point Identify over S5 and S6 with concept `reversed-filter-direction`.
- EK 3.4.B.3 is the framework statement that a rule's verdict applies to traffic going in the rule's direction and matching its criterion. It is the only EK on Q15 and it is the fact E(i) turns on.

**What a student would meet.** In Section I, Q15 asks which traffic produced a verdict, and the trap is a candidate with the right service and the wrong direction. In Section II of the same form, E(i) asks what is wrong with a rule whose service is right and whose direction is wrong. Both are the same check, rule direction against traffic direction, and E(i) awards its point for naming it.

**Why this is a defect in the plan and not only a drafting risk.**

1. The plan already treats direction as reserved on this form. The README paragraph "Exam 3 Q39 and the calibration exclusion" tells the Q39 drafter to "Supply the direction" because "Section II E(i) diagnoses a reversed direction from transfer records". Q15 is not mentioned anywhere in the README prose, and its label makes direction a deciding facet.
2. The plan's own test `test_mcq_key_bases_leave_frq_decisions_open` keeps each form's Section I key bases away from its FRQ decisions, for the five password EKs and seven listed criteria. The Exam 3 firewall failure is not in that list, so the test passes while Q15's only EK is the basis of E(i).
3. Every other form keeps its FRQ firewall failure out of its own firewall slots:

| Form | FRQ firewall failure | Firewall slots on the same form | Same deciding facet? |
|---|---|---|---|
| 1 | Earlier allow shadows deny (order) | Q13 3.4.A connection state; Q33 3.4.B.1, .3 service decision; Q34 3.4.D.1, .2 inbound exception; Q50 4.3.D.3, .4 transfer filter | No. No slot carries a first-match EK (A2 asks for a written guard on Q50). |
| 2 | Source range too broad | Q01 3.4.D.3 final denial; Q54 3.4.B.2 shadowed deny; Q60 3.4.C boundaries | No |
| 3 | Filter direction reversed | **Q15 3.4.B.3 direction and service**; Q39 4.3.D.1, .2 ACL placement (README supplies the direction); Q58 3.4.C zone filters | **Yes, Q15** |
| 4 | Wrong service port | Q19 3.4.A return traffic; Q38 3.4.D.1, .2 source boundary (README fixes the service) | No |
| 5 | Required exception missing before default deny | Q12 3.4.C uncovered route; Q30 3.4.B.1, .2 first applicable rule; Q48 3.4.A application inspection; Q50 4.3.D.4 (README: narrows a rule, adds none) | No. C(i) is decided by the absence of a matching allow, which does not depend on order (A2). |

4. Nothing downstream is built to catch it. The fingerprint rule binds same-LO pairs, and Q15 and E(i) differ in all three fingerprint fields, so the duplicate gate passes. Content rule 1.3 and council criterion C7 are same-LO. Rule 1.7 and criterion C4 look for a stated or pointed-to answer, and Q15 would rehearse the check without stating E(i)'s answer. The Section I drafter receives slot rows only (A3), has no view of the FRQ matrix, and will draft to the label. `apcy blueprint conform` does not compare concept labels, so a drafter could depart from the label later without a failure, but nothing would prompt it, and the frozen plan and its derived LO × exam table would then disagree with the item.

**Why I rate it blocking.** It is the one place where the frozen plan would contradict its own rule that Section I key bases leave the FRQ decisions open, on a facet the README already reserves for the neighbouring slot. Fixing it now costs one label and one sentence. Fixing it after the pins are taken costs a change-process round.

**Fix.** Counts, position, key, difficulty, skill, EK, stimulus type and cluster all stay.

1. `blueprints/exam-3.yaml` slot 15: change `concept` to a label that names a criterion other than direction, for example `source-address-and-action-match`. The label has to stay unique among the 300. Address and action are both inside EK 3.4.B.3. On Exam 3 they are the free facets: direction belongs to E(i), protocol to E(iii) (`outbound-protocol-constraint`), and E(iv) (`unaffected-render-traffic`) by its label separates traffic by service.
2. `blueprints/README.md`: add one reservation, for example under "Distinct decisions across sections": "Exam 3 Q15 works back from a recorded verdict on a boundary table to the traffic that produced it. Give every row and every candidate the same stated direction. The source address block and the action decide. E(i) owns the reversed direction."
3. Refresh the derived tables with `uv run python tests/blueprint_tables.py`, then rerun `uv run apcy blueprint check` and `uv run pytest -q tests/test_exam_plans.py`. Optionally pin the new label in the reserved-decision tests so it cannot drift back.

Direction is not lost from Section I. Exam 1 Q33 (`outbound-service-decision`, EKs 3.4.B.1 and .3) still decides on direction with service, on a form whose FRQ failure is rule order. The fix also separates the only forward and inverse mirror in the 3.4.B row (E1 Q33 and E3 Q15).

Changing Exam 3's FRQ failure instead would also resolve it, but it touches four criteria and the matrix. I do not recommend it.

## 3. Scope items from issue #24

| Scope item | Result | Evidence |
|---|---|---|
| Count tables | Pass | I recounted from the YAML with my own script. Every figure matches the README's derived tables. Section 3.1. |
| LO × exam table, read in full for decisions a student could answer the same way | Pass | All 79 rows read against their EK text. No row has two slots, let alone five, that a student could answer the same way. 34 rows depend on a README reservation, each of which I checked names what decides the key. Section 7. |
| Any topic starved of higher-order skills | Pass, with observation O1 | Three topics are lean (1.1, 1.3, 5.3). None is starved. Section 3.2. |
| Set positions plausible | Pass | 25 sets, all inside positions 15–55, five different layouts. Section 3.3. |
| AI-support items plausible | Pass | 19 output-review slots, 4/3/4/4/4, all on an exhibit that can carry AI output. Section 3.4. |
| Difficulty quarters plausible | Pass | 3–5 hard slots in every quarter of every form. Section 3.1. |
| Each FRQ answerable in 50 minutes | Pass, with advisory A7 | My estimate is 45.5–48 minutes per form. Section 3.5. |
| Cluster sizes workable | Pass | 12–41 slots against a cap of 45. Section 3.6. |
| Section I timing | Pass | 4,255–4,300 estimated seconds per form against the 4,400 budget and an 80-minute section. |
| Mirrored and cross-section decisions, reserved facets included | **Changes: F1** | One same-form MCQ and FRQ pair shares its deciding facet. Other pairs are advisories A1 and A2. |
| `apcy blueprint check` passes at the commit | Pass | Section 4. |

### 3.1 Counts (independent recount)

| | Exam 1 | Exam 2 | Exam 3 | Exam 4 | Exam 5 |
|---|---|---|---|---|---|
| Units 1–5 | 6/10/14/14/16 | 6/10/14/14/16 | 6/10/14/14/16 | 7/10/13/14/16 | 6/10/14/14/16 |
| Skill categories 1/2/3 | 18/24/18 | 20/23/17 | 18/23/19 | 19/23/18 | 20/22/18 |
| Easy/medium/hard | 16/29/15 | 14/32/14 | 16/29/15 | 14/31/15 | 15/29/16 |
| Hard slots by quarter | 3/3/5/4 | 3/3/4/4 | 3/3/5/4 | 4/4/4/3 | 4/4/3/5 |
| Demand (recognition/application/judgment) | 20/20/20 | 20/20/20 | 20/20/20 | 20/20/20 | 20/20/20 |
| Keys A/B/C/D | 15 each | 15 each | 15 each | 15 each | 15 each |
| Longest key run; runs of three | 2; 0 | 3; 2 | 3; 1 | 3; 2 | 3; 1 |
| Log / config-table / message-document / command-output / figure / stem-only | 13/10/8/5/4/20 | 14/8/10/4/4/20 | 13/10/8/5/4/20 | 12/10/9/5/4/20 | 14/9/8/5/4/20 |
| Slots in sets (5 sets each) | 16 | 16 | 16 | 16 | 16 |
| AI output-review slots | 4 | 3 | 4 | 4 | 4 |
| Distinct LOs; LO used twice | 59; 4.4.A | 60; none | 59; 4.4.C | 59; 4.4.D | 60; none |
| Estimated seconds | 4,255 | 4,270 | 4,255 | 4,295 | 4,300 |

Across the batch: 24 topics with 1–5 slots on every form; every LO is used at least twice (2 to 6 slots); 298 of 335 EKs planned (89.0%, rule 60%); 300 different concept labels; the five skill splits all differ; no skill letter falls under 15% of its category; key grids differ pairwise in 44–50 positions (rule 40); the first eight slots of every form are easy or medium. No recognition slot is hard and no judgment slot is easy.

All 14 `alpha` and `natural-numeric` slots can reach their planned key in natural order. I checked each one against the options its concept implies.

The 37 unused EKs: 1.1.B.1, 1.1.C.1, 1.3.B.1, 1.4.A.3, 1.4.A.5, 1.4.A.6, 1.4.B.2, 2.1.A.1, 2.1.A.4, 2.1.A.5, 2.1.A.7, 2.1.B.1, 2.1.B.4, 2.1.C.1, 2.1.E.1, 2.1.E.3, 2.1.F.1, 2.1.G.4, 2.2.A.1, 2.2.B.2, 3.1.B.4, 3.1.B.5, 3.2.B.4, 3.4.A.1, 3.5.E.3, 3.5.E.6, 4.1.A.2, 4.1.C.2, 4.1.C.7, 4.2.B.6, 4.2.B.7, 5.1.B.3, 5.1.B.4, 5.1.B.9, 5.1.B.10, 5.2.A.1, 5.4.C.2. Two of them, 4.2.B.6 and 4.2.B.7, are the Exam 4 and Exam 5 FRQ password EKs and are kept out of Section I on purpose. 1.3.B.1 (evil twin) is carried by Exam 4 FRQ part A and Exam 3 Q51 under 3.5.E.

### 3.2 Higher-order skills by topic

Slots across the five forms. Demand is recognition/application/judgment.

| Topic | Slots | Demand | Easy/medium/hard | Skill categories 1/2/3 |
|---|---|---|---|---|
| 1.1 | 6 | 5/1/0 | 4/2/0 | 6/0/0 |
| 1.2 | 7 | 3/2/2 | 1/5/1 | 4/3/0 |
| 1.3 | 6 | 5/0/1 | 3/3/0 | 4/2/0 |
| 1.4 | 6 | 4/1/1 | 2/4/0 | 3/3/0 |
| 1.5 | 6 | 2/0/4 | 2/3/1 | 0/2/4 |
| 2.1 | 19 | 9/6/4 | 7/9/3 | 13/5/1 |
| 2.2 | 12 | 2/5/5 | 4/4/4 | 12/0/0 |
| 2.3 | 7 | 3/0/4 | 3/3/1 | 0/7/0 |
| 2.4 | 12 | 3/6/3 | 5/4/3 | 0/0/12 |
| 3.1 | 15 | 3/7/5 | 1/8/6 | 15/0/0 |
| 3.2 | 7 | 4/1/2 | 4/3/0 | 0/7/0 |
| 3.3 | 9 | 5/2/2 | 4/4/1 | 0/9/0 |
| 3.4 | 13 | 2/6/5 | 2/3/8 | 0/13/0 |
| 3.5 | 25 | 8/8/9 | 5/12/8 | 0/0/25 |
| 4.1 | 17 | 8/4/5 | 5/8/4 | 17/0/0 |
| 4.2 | 18 | 5/4/9 | 2/13/3 | 6/12/0 |
| 4.3 | 12 | 4/3/5 | 4/4/4 | 0/12/0 |
| 4.4 | 23 | 2/12/9 | 2/12/9 | 0/0/23 |
| 5.1 | 15 | 2/6/7 | 1/7/7 | 15/0/0 |
| 5.2 | 14 | 5/7/2 | 4/8/2 | 0/14/0 |
| 5.3 | 9 | 7/1/1 | 3/6/0 | 0/9/0 |
| 5.4 | 10 | 4/4/2 | 3/7/0 | 0/10/0 |
| 5.5 | 7 | 2/1/4 | 1/3/3 | 0/7/0 |
| 5.6 | 25 | 3/13/9 | 3/15/7 | 0/0/25 |

Every topic has at least one slot above recognition. Topics 1.1, 1.3 and 5.3 have the least, and six topics have no hard slot (1.1, 1.3, 1.4, 3.2, 5.3, 5.4). See O1 for why I do not count this as starvation.

### 3.3 Sets

| Set | Positions | Exhibit | LOs | Skills | Keys | Difficulty | Cluster |
|---|---|---|---|---|---|---|---|
| E1 s01 | 15–17 | message-document | 1.1.B, 2.1.A, 1.4.B | 1.B/1.A/2.A | BAD | EEM | A3.10 |
| E1 s02 | 24–26 | log | 3.5.E, 1.3.B, 3.5.B | 3.D/1.A/3.C | DCD | MMH | A3.11 |
| E1 s03 | 32–34 | config-table | 3.1.B, 3.4.B, 3.4.D | 1.B/2.C/2.D | ABC | MMH | A3.11 |
| E1 s04 | 40–43 | message-document | 2.2.C, 2.3.B, 2.4.A, 2.1.G | 1.D/2.B/3.A/2.C | CAAD | HMEH | A3.10 |
| E1 s05 | 51–53 | log | 5.1.A, 5.6.A, 5.6.C | 1.C/3.A/3.C | CDB | HEM | A3.11 |
| E2 s01 | 17–19 | message-document | 2.1.B, 4.3.A, 2.2.B | 1.A/2.A/1.B | DDA | EEM | A3.10 |
| E2 s02 | 23–26 | log | 1.2.A, 4.2.D, 4.4.D, 4.4.A | 1.A/2.D/3.D/3.A | BBCB | MMEH | A3.11 |
| E2 s03 | 31–33 | message-document | 1.5.A, 3.2.A, 3.1.B | 3.C/2.D/1.C | CAD | MMH | A3.10 |
| E2 s04 | 39–41 | config-table | 4.1.C, 4.1.D, 4.3.C | 1.B/1.D/2.B | DCD | MHM | A3.11 |
| E2 s05 | 48–50 | message-document | 5.2.A, 5.1.C, 5.6.B | 2.A/1.D/3.B | ADD | MHH | A3.10 |
| E3 s01 | 19–21 | command-output | 5.2.D, 5.1.A, 5.6.B | 2.D/1.B/3.B | CBC | MHM | A3.11 |
| E3 s02 | 27–29 | message-document | 1.1.C, 1.2.C, 2.1.A | 1.C/2.C/1.A | CBA | MHE | A3.10 |
| E3 s03 | 34–36 | log | 2.4.C, 2.2.A, 2.3.B | 3.D/1.A/2.A | CBB | HEE | A3.11 |
| E3 s04 | 42–45 | message-document | 1.5.B, 5.5.B, 5.1.B, 5.6.C | 3.A/2.C/1.B/3.C | DCCA | EHMM | A3.10 |
| E3 s05 | 50–52 | config-table | 3.2.B, 3.5.E, 3.1.C | 2.D/3.D/1.D | BBD | MMH | A3.11 |
| E4 s01 | 16–18 | log | 5.6.E, 5.1.B, 5.6.A | 3.D/1.C/3.A | ABD | MHH | A3.11 |
| E4 s02 | 25–27 | message-document | 1.4.B, 1.4.A, 2.1.B | 2.B/1.A/1.A | ADB | MME | A3.10 |
| E4 s03 | 33–36 | config-table | 2.2.B, 2.3.B, 2.1.F, 2.4.B | 1.C/2.B/2.A/3.B | DAAD | HMMH | A3.11 |
| E4 s04 | 44–46 | message-document | 1.3.B, 1.3.C, 3.1.B | 1.A/2.B/1.B | ADD | EMM | A3.10 |
| E4 s05 | 53–55 | message-document | 4.4.D, 4.2.A, 4.3.A | 3.D/2.A/2.D | DBA | HMH | A3.10 |
| E5 s01 | 18–20 | message-document | 1.5.A, 5.1.B, 5.5.A | 2.C/1.B/2.B | BDC | MMH | A3.10 |
| E5 s02 | 26–28 | log | 3.1.B, 3.5.E, 3.5.C | 1.B/3.D/3.B | CDC | MMM | A3.11 |
| E5 s03 | 35–38 | message-document | 1.1.C, 1.2.C, 4.2.B, 2.1.A | 1.B/2.B/1.C/1.A | DCAA | MMHE | A3.10 |
| E5 s04 | 43–45 | command-output | 5.6.D, 5.6.C, 5.2.D | 3.D/3.C/2.C | DAB | HMM | A3.11 |
| E5 s05 | 49–51 | config-table | 4.1.A, 4.3.D, 4.4.B | 1.A/2.D/3.B | CAA | EHM | A3.11 |

Each set has three or four members from different LOs, spans at least two skill categories, sits in one cluster and has more than one key letter. The first set never starts before position 15 and the last never ends after 55. Each exhibit subject in the README's reservation table fits the LOs placed on it. Nine sets hold neighbours whose answers could cue each other if drafted loosely (A5).

### 3.4 AI-support slots

| Form | Output-review slots |
|---|---|
| 1 | Q21 (4.1.D, 1.D, config-table, medium); Q26 (3.5.B, 3.C, log, hard); Q39 (1.5.A, 2.C, config-table, hard); Q59 (4.4.D, 3.D, log, medium) |
| 2 | Q31 (1.5.A, 3.C, message-document, medium); Q33 (3.1.B, 1.C, message-document, hard); Q56 (3.5.B, 3.A, log, medium) |
| 3 | Q23 (3.5.B, 3.A, log, medium); Q42 (1.5.B, 3.A, message-document, easy); Q43 (5.5.B, 2.C, message-document, hard); Q45 (5.6.C, 3.C, message-document, medium) |
| 4 | Q01 (1.5.B, 3.C, log, medium); Q16 (5.6.E, 3.D, log, medium); Q30 (3.1.C, 1.D, log, hard); Q52 (3.5.B, 3.C, log, medium) |
| 5 | Q18 (1.5.A, 2.C, message-document, medium); Q27 (3.5.E, 3.D, log, medium); Q32 (4.4.D, 3.D, log, hard); Q58 (3.5.B, 3.A, log, easy) |

Nineteen slots, 3 or 4 per form (rule 3–6). Ten sit on the three AI learning objectives (1.5.A, 1.5.B, 3.5.B) and nine on other LOs where an AI tool's output is a natural exhibit. None is stem-only. All three skill categories and all three difficulty levels appear. The README reservations for 1.5.A and 3.5.B require a specific defect or a supplied rule in each, so none can be keyed by "a human should check it" alone.

### 3.5 Free-response feasibility

| Form | Device | Sources | Verbs (Identify/Determine/Describe/Explain/Write) | Criteria reading two or more sources | Busiest source | My estimate |
|---|---|---|---|---|---|---|
| 1 | Station print server | 3 logs, 3 tables | 3/3/3/4/1 | 9 | S2 in 9 of 14 | 48 min |
| 2 | Orchard sensor gateway | 1 mixed, 2 logs, 3 tables | 4/3/3/3/1 | 8 | S1 in 10 of 14 | 45.5 min |
| 3 | Render workstation | 3 tables, 3 logs | 3/4/3/3/1 | 9 | S1 in 9 of 14 | 47.5 min |
| 4 | Field survey laptop | 4 tables, 2 logs | 2/3/4/4/1 | 4 | S3 and S4 in 4 each | 46.5 min |
| 5 | Stockroom database host | 4 tables, 2 logs | 3/3/3/4/1 | 8 | S1 in 8 of 14 | 47 min |

My estimate allows 8 minutes to read six sources, then 1.5 minutes per Identify, 2.5 per Determine, 3 per Describe or Explain, 2 per Write, and half a minute for each extra source a criterion reads. The plan's own allowance is 8 + 35 + 7 minutes. Both fit inside 50 minutes, with 2 to 4.5 minutes to spare on my figures. Every form has 14 criteria, all five verbs, exactly one Write (a `chmod` command), skills only in categories 2 and 3, and at least four criteria that need two sources. Devices, password attacks, second attacks, firewall failures and permission tasks all differ across the five forms. Splits are 2/2/3/3/4 on Exams 1–3, 3/4/2/2/3 on Exam 4 and 4/3/2/3/2 on Exam 5.

The margin is real but thin, and it depends on source length, which the plan cannot fix. See A7.

### 3.6 Clusters

| Cluster | Slots per form (E1–E5) | Total | Units |
|---|---|---|---|
| A3.1 | 3/4/3/3/3 | 16 | 1 |
| A3.2 | 1/3/3/2/3 | 12 | 2 |
| A3.3 | 4/5/3/3/6 | 21 | 2 |
| A3.4 | 5/4/5/5/5 | 24 | 3 |
| A3.5 | 4/8/6/7/6 | 31 | 3 |
| A3.6 | 7/5/6/5/6 | 29 | 4 |
| A3.7 | 7/2/8/6/4 | 27 | 4 |
| A3.8 | 7/6/4/7/5 | 29 | 5 |
| A3.9 | 6/7/6/6/6 | 31 | 5 |
| A3.10 | 7/9/7/9/7 | 39 | all (12 message-document sets) |
| A3.11 | 9/7/9/7/9 | 41 | all (13 log, table and terminal sets) |

Totals: 220 standalone and 80 set slots, 300 in all, largest 41 against the cap of 45. Each standalone cluster stays inside one unit. The two set clusters are the heaviest: each spans all five units and all five scenario pools, and each owns 12 or 13 shared exhibits. That is workable, and it is where review time should be budgeted.

## 4. Checks run at the commit

All commands ran in the disposable tree after `uv sync --locked`.

| Command | Result |
|---|---|
| `uv run apcy blueprint check` | `ok (5 blueprint(s))`, index `specs/framework`, exit 0 |
| `uv run apcy blueprint check blueprints/fixtures --index blueprints/fixtures/index.yaml --exams 2` | `ok (2 blueprint(s))`, exit 0 |
| `uv run apcy registry check` | content lint passed, exit 0 |
| `uv run apcy framework check` | ok, exit 0 |
| `make -k check` (ruff, full pytest, every gate in `registry/gates.txt`) | exit 0. Ruff clean. Pytest: 2,524 passed, 19 skipped. All gates ok, including both blueprint checks and `tests/test_exam_plans.py`. |
| My own recount script over the five YAML plans and the FRQ matrix | Matches the README's derived tables on every figure in section 3.1 |

The passing checks do not contradict F1. The automated cross-section comparison works on the three fingerprint fields, and Q15 and E(i) differ in all three.

## 5. Advisories (not blocking)

### A1. Same-EK slots on different forms with no README row

Each pair meets the two-field fingerprint rule and has different concept labels. They are the pairs where the labels leave the most room for two drafters to converge. One README sentence each would close them.

| EK | Slots | Suggested separation |
|---|---|---|
| 3.4.B.2 | E2 Q54, E5 Q30 | E2 predicts what an added deny fails to stop (README form 2 row). Keep E5 on naming the deciding rule when two listed rules match the given traffic: no added rule, no fall-through case. |
| 3.4.B.3 | E1 Q33, E3 Q15 | Closed by F1. |
| 3.1.A.2 | E1 Q22, E5 Q39 | E1 recognises the flooding technique from frames claiming many addresses. E5 takes the flooding as given and predicts what the adversary can now collect. Keep the consequence out of E1's key. |
| 4.3.B.1 | E1 Q54, E3 Q22 | E1 asks what removal does to a confirmed file. E3 asks which response fits a confirmed match. Keep the definition of removal out of E3's options. |
| 4.4.C.2 | E2 Q12, E5 Q54 | E2 explains why a late catch at the endpoint still has value. E5 weighs stated losses already incurred against what can still be saved. Give E2 no quantities. |
| 5.1.A.3 | E1 Q51, E3 Q20, E5 Q06 | One outcome each: disruption from edits (E1), which class's bits open the edit path (E3), reading and theft (E5). |
| 5.3.B.4 | E1 Q06, E4 Q59 | E1 picks the decryption operation. E4 traces whether one password serves both operations. Both sit on an EK with open points (A4). |

### A2. Same-form Section I and Section II pairs with no reservation

None shares a deciding facet the way F1 does. Each shares a base skill or a term, and the README is silent on it.

| Form | Pair | What they share | Suggested guard |
|---|---|---|---|
| 1 | Q50 and D(i)–(ii) | Same LO (4.3.D), same task shape and evidence kind. Q50's EKs exclude first match, but nothing written keeps rule order out of it. | Say for Q50 what the README says for E3 Q39 and E4 Q38: one rule or disjoint rules, order immaterial. |
| 1 | Q03 and E(ii) | Same LO (4.4.A); both trace an event sequence. | Q03 asks which earlier process event explains a later one. Keep file-change volume and ransom alerts for E(ii). |
| 1 | Q51 and C(ii) | Edits to shared files. | Q51 stays on disruption shown in the audit log; C(ii) on queue integrity after the mode change. |
| 1, 3, 5 | E1 Q07 and C(i); E3 Q19 and D(iii); E5 Q45 and D(i) | Reading the class triplets. | Key the slot on a class or right other than the one the FRQ part repairs: not others-write on Exam 1, not owner-execute on Exam 3, not group-write on Exam 5. |
| 3 | Q12 and C(iii) | "A signature detector misses a modified sample" is half of C(iii)'s reason for pairing approval with scanning. | Q12 predicts which logged sample is missed and says nothing about approval. C(iii) must cite entries in S1 and S3. |
| 4 | Q07 and C, D(i) | "The private key decrypts." | Q07 stays on which file from the tool output the decrypt command needs. No custody reasoning in its options. |
| 4 | Q08 and B(i) | The word "dictionary". | Draft Q08 around "a list of likely passwords built from research" and keep the attack's name out of stem and options. |
| 4 | Q45 and A(i) | Checking a network name, on the evil-twin form. | Q45 decides on data sensitivity and the trusted-name habit. No duplicate-name scenario. |
| 5 | Q30 and C(i) | Walking a rule list. | Q30 uses traffic that matches two listed rules, never traffic that matches none. |

### A3. The drafter brief does not carry the reservations

`docs/drafting/drafter-brief.md` fills `{{SLOT_ROWS}}` from the fields of `blueprints/exam-N.yaml`, and its "Read first" list names the content rules, contracts, blueprint rules, verify hooks and framework sections. It never names `blueprints/README.md` or `blueprints/frq-matrix.yaml`. A search of `docs/drafting/` for a pointer to either found none.

So the README's "evidence and decision" text reaches a drafter only through the concept label. Thirty-four of my 79 dispositions rely on that text. Before the first A3 issue starts, add the README's reservation sections and the same form's FRQ matrix entry to the brief, either in the "Read first" list or as a filled slot. This is a drafting-system document, so it does not affect the freeze.

### A4. Slots that sit on framework open points

Content rule 2.10 forbids a key that rests on an open point. These are the places to check it:

- **4.3.D.2, default action never stated.** Exam 5 FRQ part C is "missing allow before default deny". Print the deny as a numbered final rule in S5 so the outcome follows from a written rule.
- **3.4.D.2 and 3.4.D.3, loose rule notation.** E1 Q34, E2 Q01, E4 Q38 and every FRQ rule table: one notation per exhibit, and no key that depends on notation.
- **5.3.B.4, output file name and cipher suffix.** E1 Q06 and E4 Q59.
- **5.2.D.7, symbolic form as printed.** E2 Q59 and the Write criteria. Scoring notes should accept a numeric or a symbolic command that gives the required mode, unless the prompt fixes the form.
- **5.2.D.2 says execute lets a binary run.** Exam 3's permission task grants execute on a script. Describe the file so the framework's statement covers it.

### A5. Set neighbours to check under rules 1.9 and 1.10

E1 Q41 and Q43 (layered controls); E2 Q32–33 (port security); E2 Q39–41 (all three turn on patch status); E3 Q27–28 (the shared code); E3 Q35–36 (assisted entry); E3 Q50–51 (network names); E4 Q33–34 (power); E5 Q36–37 (password-only access); E5 Q49 and Q51 (appliance capability). The README already says to solve each member with its neighbours covered. These nine are where that check is most likely to fail.

### A6. Risk-rating slots

Four LOs ask for a rated and documented risk (2.2.C, 3.1.C, 4.1.D, 5.1.C), 20 slots in all, and 2.1.D adds four more on the method. The README bars "a bare choice of tier" for one 2.2.C pair only. Extend that sentence to all four LOs. Two forms lean on one shape: Exam 1 has four `document`, forward slots (Q21, Q31, Q40, Q57) and Exam 5 has three `compare` slots (Q09, Q17, Q47). They are on different LOs, so no rule binds them. Ask those drafters to vary what the student produces: a missing field, a justification, a ranked pair, a rating.

### A7. FRQ hub sources and the time margin

On four forms one source feeds most criteria: E1 S2 (9 of 14), E2 S1 (10 of 14, a map with numbered requirements), E3 S1 (9), E5 S1 (8). The 50-minute fit depends on those sources staying short enough to re-read quickly. On Exam 4, parts C and D (four criteria) all read S3 alone and all of part B reads S4 alone, so check there that each criterion can be scored without the one before it. The README already says timing needs timed solves. I agree, and suggest the first timed solve be Exam 1, the longest on my estimate.

## 6. Observations

- **O1. Lean topics.** Topic 1.1 has no judgment slot. Topic 1.3 has one slot above recognition, and topic 5.3 has two of nine, both on Exam 4. Six topics have no hard slot. I do not call this starvation: the plan's 20 recognition slots per form must sit somewhere, and these topics are the definitional ones. If any slot is replanned later, 5.3.B is the place to raise demand, since the LO is a hands-on use of a cipher and four of its five slots are recognition.
- **O2. Recognition share.** The plan holds one third of each form at recognition. The sanitized calibration profile shows 2 recognition items of 22. That allocation is an R6 assumption in the specs and is outside what this gate can change. I note it because it drives O1.
- **O3. AI slots.** All 19 are output-review, none prompt-design. They use skills 1.C, 1.D, 2.C, 3.A, 3.C and 3.D only.
- **O4. Echoes across forms and LOs.** Criticality leading to hybrid monitoring (E2 Q47, E3 Q47), subnet containment (E3 Q33, E5 Q03), the private key decrypting (E4 Q07, E5 Q07). Each FRQ firewall failure also has a Section I relative on another form (the Exam 1 failure and E2 Q54; the Exam 2 failure and E4 Q38). These sit on different forms, so nothing cues anything. They come from the framework repeating itself.
- **O5. Thin LO.** 4.3.B has two EKs and carries three slots and two FRQ criteria. The README separates each from its own form's FRQ part. It is the row with the least room.
- **O6. Tests as reservations.** `tests/test_exam_plans.py` already pins several reserved concept labels. The F1 label could be pinned the same way.

## 7. Disposition of every LO row

Codes: **PASS**, the slots ask for different decisions on the fingerprints and EK facets alone. **PASS-R**, they differ given a README reservation that I read and found sufficient. **PASS-A**, they differ, with an advisory. **CHANGE**, see F1.

Totals: 32 PASS, 34 PASS-R, 12 PASS-A, 1 CHANGE. The slot columns add to 300 slots and 70 criteria (a criterion with two LOs appears in both rows).

| LO | Section I slots | Section II criteria | EKs used | Disposition | Basis |
|---|---|---|---|---|---|
| 1.1.A | E2 Q14; E3 Q11 | — | 2/2 | PASS | E2 infers an elicitation attempt from a message; E3 compares deadline pressure with an explicit threat. One EK each. |
| 1.1.B | E1 Q15; E4 Q56 | — | 2/3 | PASS | E1 explains fear-driven compliance from a memo; E4 predicts what compressed time does to deliberation. 1.1.B.1 unused. |
| 1.1.C | E3 Q27; E5 Q35 | — | 2/3 | PASS | E3 predicts the harm of an exposed login code; E5 traces a loss through a counterfeit sign-in page. E3 Q27 sits beside Q28 in one set (A5). |
| 1.2.A | E1 Q30; E2 Q23 | — | 2/2 | PASS-R | README row 1.2.A: unrecognised device at normal volume (E1) against failure bursts over an interval (E2). |
| 1.2.B | E2 Q03; E4 Q08 | E1 A(i), A(ii) | 2/2 | PASS-A | E2 explains a predictable date substitution; E4 works back from a tailored list to its source. E1 FRQ A uses 1.2.B.2 and no E1 slot does. E4 Q08 shares vocabulary with E4 B(i) (A2). |
| 1.2.C | E1 Q05; E3 Q28; E5 Q36 | — | 3/3 | PASS | Three EKs, three decisions: storing unique passphrases, residual risk after a code is shared, hints plus a second factor. |
| 1.3.A | E3 Q60; E5 Q34 | — | 2/2 | PASS-R | Skill level (E3) against motive (E5). README form 5 row keeps E5 Q34 on motive alone, apart from Q10. |
| 1.3.B | E1 Q25; E4 Q44 | — | 2/3 | PASS-R | Jamming consequence (E1, reserved with Q24 and Q26) against war-driving classification (E4). Evil twin (1.3.B.1) is carried by E4 FRQ A and E3 Q51 under 3.5.E. |
| 1.3.C | E2 Q51; E4 Q45 | — | 3/3 | PASS-A | VPN observer shift on a diagram (E2) against a choice by network name and data sensitivity (E4). E4 Q45 sits on the evil-twin form (A2). |
| 1.4.A | E2 Q05; E3 Q08; E4 Q26 | — | 3/6 | PASS | Fluent text, synthetic voice and polluted training sources: three EKs. Three of six EKs unused. |
| 1.4.B | E1 Q17; E4 Q25; E5 Q53 | — | 3/4 | PASS | Shared-secret check, independent verification and disclosure restraint: three EKs, three shapes. |
| 1.5.A | E1 Q39; E2 Q31; E5 Q18 | — | 3/3 | PASS-R | README row 1.5.A gives each AI proposal its own defect and bars a bare 'name a reviewer' key. |
| 1.5.B | E3 Q42; E4 Q01; E5 Q22 | — | 4/4 | PASS | E3 explains faster labelling, E4 evaluates an automatic response, E5 infers the volume bottleneck. E3 Q42 and E5 Q22 are neighbours in content but differ in EK, shape and direction. |
| 2.1.A | E1 Q16; E3 Q29; E5 Q38 | — | 4/8 | PASS | Authority, a fabricated support role, scarcity against urgency. Four of eight EKs unused. |
| 2.1.B | E2 Q17; E4 Q27; E5 Q10 | — | 3/5 | PASS-R | Insider, cause-driven and organised financial adversaries. README form 5 row separates E5 Q10 from Q34. |
| 2.1.C | E2 Q28; E3 Q46; E5 Q56 | — | 6/7 | PASS | Stage pairs 2–3, 4–5 and 6–7 on three forms. |
| 2.1.D | E1 Q57; E2 Q07; E4 Q24; E5 Q33 | — | 7/7 | PASS | Write-up completeness, adversary capability in likelihood, asset class, a quantitative loss record. E1 Q57 is one of four `document` risk slots on Exam 1 (A6). |
| 2.1.E | E2 Q42; E4 Q60 | — | 4/6 | PASS | Retained exposure (E2) against retiring the activity (E4). Both hard judgment. |
| 2.1.F | E3 Q18; E4 Q35 | — | 2/3 | PASS-R | README row 2.1.F: detective against corrective (E3); type settled by implementation detail with function held constant (E4). |
| 2.1.G | E1 Q43; E3 Q24 | — | 3/4 | PASS | E1 predicts which barrier still holds; E3 chooses complementary controls. |
| 2.2.A | E1 Q18; E3 Q35; E4 Q31; E5 Q01 | — | 5/6 | PASS | Four attacks on four evidence kinds. |
| 2.2.B | E1 Q49; E2 Q19; E4 Q33 | — | 4/5 | PASS | E1 Q49 and E4 Q33 share 2.2.B.3 (power): a traced dependency on a diagram against a severity ranking in a table. E4 Q33 sits beside Q34 (A5). |
| 2.2.C | E1 Q40; E2 Q34; E3 Q55; E4 Q51; E5 Q47 | — | 4/4 | PASS-R | Two README rows (E1 Q40 with E4 Q51; E3 Q55 with E5 Q47) and the low tier alone at E2 Q34. The README bars a bare tier choice here (A6 asks for the same on the other rating rows). |
| 2.3.A | E2 Q53; E3 Q30 | — | 2/2 | PASS | Clean-desk requirement (E2) against a training objective located from its effect (E3). |
| 2.3.B | E1 Q41; E2 Q15; E3 Q36; E4 Q34; E5 Q25 | — | 8/8 | PASS | Five control pairs. E2 Q15 and E3 Q36 share 2.3.B.5: barrier priority on a diagram against single-person passage explained from a log. |
| 2.4.A | E1 Q42; E3 Q10; E4 Q50; E5 Q02 | — | 4/4 | PASS | One detector per form: guard, motion sensor, camera, staff reporting. |
| 2.4.B | E1 Q23; E2 Q37; E4 Q36; E5 Q16 | — | 4/4 | PASS-R | README row 2.4.B separates the two guard slots (E4 patrol plan, E5 choke point). E1 and E2 use other EKs. |
| 2.4.C | E1 Q35; E2 Q06; E3 Q34; E5 Q08 | — | 3/3 | PASS-R | README row 2.4.C separates the two motion slots (E2 Q06, E5 Q08). E1 door dwell and E3 camera route stand apart. |
| 3.1.A | E1 Q22; E2 Q02; E3 Q26; E4 Q58; E5 Q39 | — | 4/4 | PASS-A | ARP, DNS and smurf once each; MAC flooding twice (E1 Q22 mechanism, E5 Q39 consequence) on 3.1.A.2 with no README row (A1). |
| 3.1.B | E1 Q32; E2 Q33; E3 Q31; E4 Q46; E5 Q26 | — | 5/7 | PASS | Five EKs once each. E2 Q33 sits beside Q32 (A5). |
| 3.1.C | E1 Q31; E2 Q10; E3 Q52; E4 Q30; E5 Q09 | — | 6/6 | PASS-A | Five ratings on scenario, table, table, log and diagram; E3 is inverse from a scanner record. No README row; apply the 2.2.C caution on bare tier choices (A6). |
| 3.2.A | E2 Q32; E3 Q48; E4 Q49; E5 Q24 | E2 D(i) | 4/4 | PASS | Four policies once each. E2 FRQ D(i) is wireless policy with encryption; the wireless-policy slot is on E4. |
| 3.2.B | E1 Q38; E2 Q27; E3 Q50 | E2 D(i) | 3/4 | PASS | Encryption upgrade, signal footprint, beacon and protection settings. E2 Q27 (footprint) does not decide E2 D(i) (policy and encryption). |
| 3.3.A | E1 Q19; E2 Q08; E3 Q13; E4 Q04; E5 Q03 | E2 D(iii) | 3/3 | PASS-R | README row 3.3.A separates the three screened-subnet slots; README form 3 row separates E3 Q13 from Q33. E2 is the VLAN, E5 containment. |
| 3.3.B | E1 Q47; E3 Q33; E4 Q32; E5 Q21 | E2 D(ii) | 4/4 | PASS | Four slots on four EK sets. E2 FRQ D(ii) uses this LO and no E2 slot does. |
| 3.4.A | E1 Q13; E4 Q19; E5 Q48 | — | 3/4 | PASS | Connection state explained (E1), return traffic compared across types (E4), application inspection located (E5). |
| 3.4.B | E1 Q33; E2 Q54; E3 Q15; E5 Q30 | — | 3/3 | CHANGE | **F1.** E3 Q15 names rule direction as a deciding facet on the form whose FRQ E(i) diagnoses a reversed direction. Also no README row for the two first-match slots E2 Q54 and E5 Q30 (A1). |
| 3.4.C | E2 Q60; E3 Q58; E5 Q12 | — | 3/3 | PASS-R | README row 3.4.C: covering every internet boundary (E2) against locating one uncovered outbound route (E5). E3 ranks zone filters. |
| 3.4.D | E1 Q34; E2 Q01; E4 Q38 | — | 3/3 | PASS-R | README row 3.4.D (E1 Q34, E4 Q38, order immaterial) and form 2 row (E2 Q01 against Q54). |
| 3.5.A | E1 Q11; E2 Q11; E3 Q40; E4 Q15; E5 Q46 | — | 4/4 | PASS-R | README row 3.5.A separates the three sensor/blocker slots. E1 correlation and E4 record origin use other EKs. |
| 3.5.B | E1 Q26; E2 Q56; E3 Q23; E4 Q52; E5 Q58 | — | 4/4 | PASS-R | Two README rows cover the four score and cutoff slots; E2 Q56 is event sorting. |
| 3.5.C | E1 Q45; E2 Q47; E3 Q07; E4 Q10; E5 Q28 | — | 4/4 | PASS-R | README row 3.5.C separates the two baseline slots; form rows 2, 3 and 4 cover Q47, Q07 and Q10. |
| 3.5.D | E1 Q02; E2 Q36; E3 Q56; E4 Q06; E5 Q14 | — | 4/4 | PASS-R | Five decisions. E1 Q02 and E5 Q14 share 3.5.D.3: a predicted consequence against a ranked remedy from a table. Form rows cover E2 Q36, E4 Q06 and E5 Q14. |
| 3.5.E | E1 Q24; E2 Q16; E3 Q51; E4 Q39; E5 Q27 | E2 A(i), A(ii); E4 A(i), A(ii), A(iii) | 5/7 | PASS-R | Five EKs once each. README separates E1 Q24 from E2 FRQ A, E3 Q51 from E4 A(ii), and E5 Q27 from Q28. |
| 4.1.A | E1 Q44; E2 Q55; E4 Q48; E5 Q49 | — | 4/5 | PASS | Four device classes on four forms. |
| 4.1.B | E1 Q01; E2 Q57; E3 Q53; E5 Q05 | — | 3/3 | PASS | Worm, fileless, logic bomb against ransomware, trojan indicator. No form repeats its FRQ's second attack in a 4.1.B slot. |
| 4.1.C | E2 Q39; E3 Q49; E4 Q42; E5 Q11 | — | 5/7 | PASS | Four weaknesses once each. E2 Q39 sits in a set whose three members all turn on patch status (A5). |
| 4.1.D | E1 Q21; E2 Q40; E3 Q03; E4 Q09; E5 Q17 | — | 4/4 | PASS-A | Five ratings; tiers and evidence differ, and E2 Q40, E4 Q09 and E5 Q17 share the high-tier EK with three different shapes. No README row (A6). |
| 4.2.A | E1 Q10; E2 Q21; E3 Q54; E4 Q54; E5 Q31 | E4 B(iii), B(iv); E5 B(iii) | 6/6 | PASS-R | Five facets. README reserves E1 Q10 and E4 Q54 against the FRQ salt criteria. E4 Q54 (why collisions matter) and E5 Q31 (when collisions arise) differ in all three fields. |
| 4.2.B | E1 Q28; E2 Q44; E3 Q09; E4 Q37; E5 Q37 | E2 C(i); E3 B(i); E4 B(i); E5 B(i) | 5/7 | PASS-R | Five weaknesses once each. README covers E1 Q28, E2 Q44, E3 Q09 and E4 Q37. No form's slots use its own FRQ password EK. |
| 4.2.C | E1 Q37; E2 Q30; E5 Q15 | E1 B(ii); E2 C(iii) | 6/6 | PASS-R | README covers E1 Q37 and E2 Q30 against FRQ B(ii) and C(iii). E5 is the location factor. |
| 4.2.D | E1 Q08; E2 Q24; E3 Q14; E4 Q21; E5 Q41 | E1 B(i), B(ii); E4 B(iii); E5 B(ii) | 5/5 | PASS-R | Lockout, history, length with complexity, expiry, minimum length. E3 Q14 and E5 Q41 share 4.2.D.2 at different demand and shape. README covers E1 Q08 and E4 Q21. |
| 4.3.A | E2 Q18; E3 Q06; E4 Q55 | E3 A(i), A(ii), C(iii) | 3/3 | PASS-R | README covers E3 Q06 against A(i)–(ii) and E4 Q55 against Q21 and B(iii). E2 is the peripheral policy. |
| 4.3.B | E1 Q54; E3 Q22; E4 Q29 | E1 E(iv); E3 C(iii) | 2/2 | PASS-R | A two-EK LO carrying three slots and two criteria. README separates E1 Q54 from E(iv) and E3 Q22 from C(iii); E1 Q54 and E3 Q22 have no row against each other (A1). |
| 4.3.C | E2 Q41; E4 Q40; E5 Q13 | — | 2/2 | PASS | A choice of update scope, a status record from terminal output, a coverage gap judged from a log. |
| 4.3.D | E1 Q50; E3 Q39; E5 Q50 | E1 D(i), D(ii), D(iii); E2 B(i), B(ii); E3 E(i), E(ii), E(iii), E(iv); E4 E(i), E(ii), E(iii); E5 C(i), C(ii) | 4/4 | PASS-A | README covers E3 Q39 and E5 Q50. E1 Q50 has no 'order immaterial' guard although E1 FRQ D turns on order (A2). Five different FRQ failures. E3 E(i) is the other half of F1. |
| 4.4.A | E1 Q03, Q48; E2 Q26; E3 Q32; E4 Q03; E5 Q40 | E1 E(i), E(ii); E3 B(ii), C(i), C(ii) | 6/6 | PASS-A | Six EKs once each; E1 carries two slots and two criteria. README form 3 row covers E3 Q32. E1 Q03 and E1 E(ii) are both timeline reconstructions (A2). |
| 4.4.B | E1 Q14; E2 Q52; E3 Q47; E4 Q11; E5 Q51 | — | 3/3 | PASS-R | Two resource slots (E2, E5) and two budget slots (E1, E4), each covered by its README form row; E3 ranks by criticality. |
| 4.4.C | E1 Q12; E2 Q12; E3 Q01, Q12; E4 Q22; E5 Q54 | — | 3/3 | PASS-A | Six slots, two on E3 on different EKs. E2 Q12 and E5 Q54 share 4.4.C.2 with no README row (A1). E3 Q12 touches E3 C(iii) (A2). |
| 4.4.D | E1 Q59; E2 Q25; E3 Q25; E4 Q14, Q53; E5 Q32 | E1 A(i), A(ii); E2 C(i), C(ii); E3 B(i); E4 B(i), B(ii); E5 B(i), B(ii) | 5/5 | PASS-R | Six slots on five EKs, two on E4. README covers E1 Q59, E2 Q25, E4 Q14, E4 Q53 and E5 Q32 against the FRQ password parts. |
| 5.1.A | E1 Q51; E2 Q22; E3 Q20; E4 Q13; E5 Q06 | — | 3/3 | PASS-A | E1 Q51, E3 Q20 and E5 Q06 share 5.1.A.3 with no README row: disruption judged from a log, an edit path traced through mode bits, read severity inferred (A1). |
| 5.1.B | E1 Q46; E2 Q09; E3 Q44; E4 Q17; E5 Q19 | — | 6/10 | PASS-R | README row 5.1.B and form rows 3 and 5. Five slots, six EKs. |
| 5.1.C | E1 Q09; E2 Q49; E3 Q05; E4 Q23; E5 Q52 | — | 4/4 | PASS-R | README row 5.1.C separates the two high-tier slots; the rest differ by tier and evidence (A6). |
| 5.2.A | E1 Q20; E2 Q48; E4 Q20 | — | 4/5 | PASS | Lifecycle protection pair, handling labels, record class. |
| 5.2.B | E2 Q13; E3 Q16 | — | 2/2 | PASS | Key-management policy (E2) against web-protection scope located from its effect (E3). |
| 5.2.C | E1 Q29; E3 Q41; E4 Q43; E5 Q60 | E2 E(ii); E4 D(ii); E5 A(iv), E(i), E(ii) | 7/7 | PASS | Role bundle, confidentiality levels, owner authority, rule condition: four models. E5 Q60 (rule-based) does not decide E5 E(i) (role assignment). |
| 5.2.D | E1 Q07; E2 Q59; E3 Q19; E4 Q02; E5 Q45 | E1 C(i), C(ii), C(iii); E2 E(i), E(iii), E(iv); E3 D(i), D(ii), D(iii); E4 C(i), C(ii); E5 D(i), D(ii), D(iii) | 7/7 | PASS-A | Five slots on different EK sets. Each form also has an FRQ permission part; E1 Q07, E3 Q19 and E5 Q45 share the base reading skill with it (A2). |
| 5.3.A | E1 Q27; E2 Q20; E4 Q28; E5 Q23 | — | 5/5 | PASS | Four slots on five EKs. Lean demand: one judgment slot, no hard slot (O1). |
| 5.3.B | E1 Q06; E2 Q04; E3 Q59; E4 Q59; E5 Q42 | — | 4/4 | PASS-A | Five slots. E1 Q06 and E4 Q59 share 5.3.B.4, which carries two open points (A1, A4). Four of five slots are recognition (O1). |
| 5.4.A | E1 Q36; E2 Q43; E5 Q07 | E4 D(i) | 4/4 | PASS-R | README row 5.4.A (E1 Q36, E5 Q07). E2 is custody. E4 D(i) uses this LO and no E4 slot does. |
| 5.4.B | E1 Q55; E3 Q57; E4 Q47; E5 Q04 | — | 5/5 | PASS | Keyspace count, same-algorithm strength, key length from average guesses, hardware speed. |
| 5.4.C | E2 Q35; E3 Q02; E4 Q07 | — | 2/3 | PASS-A | E2 locates the public export; E4 selects the key for decryption; E3 is the named-only family at recognition. E4 Q07 touches E4 D(i) (A2). |
| 5.5.A | E2 Q38; E3 Q04; E5 Q20 | — | 3/3 | PASS | Vendor accountability, protective initial settings, safeguards through development. |
| 5.5.B | E1 Q56; E3 Q43; E4 Q41; E5 Q57 | E5 A(iv) | 2/2 | PASS-R | README row 5.5.B gives each of the four slots its own decision; form rows 3 and 5 cover the neighbours. |
| 5.6.A | E1 Q52; E2 Q45; E3 Q37; E4 Q18; E5 Q59 | E5 A(iii) | 3/3 | PASS-R | README row 5.6.A separates the two decoy slots; form 3 row covers E3 Q37. E1 and E4 audit slots differ in shape and direction. |
| 5.6.B | E1 Q58; E2 Q50; E3 Q21; E4 Q12; E5 Q55 | E1 E(iii) | 3/3 | PASS-R | README covers E1 Q58 with E2 Q50, E3 Q21 and E4 Q12. E5 justifies an affordable integrity check in reverse. |
| 5.6.C | E1 Q53; E2 Q58; E3 Q45; E4 Q05; E5 Q44 | E5 A(iii) | 3/3 | PASS-R | Two README rows cover four slots; E1 Q53 is the unchanged-copy blind spot. |
| 5.6.D | E1 Q60; E2 Q46; E3 Q38; E4 Q57; E5 Q43 | — | 3/3 | PASS-R | README row 5.6.D and form 3 row. Two command-recognition slots use different shells. |
| 5.6.E | E1 Q04; E2 Q29; E3 Q17; E4 Q16; E5 Q29 | E5 A(i), A(ii) | 4/4 | PASS-R | README row 5.6.E separates the two size slots; E2, E3 and E4 use other EKs. E5 FRQ A keeps SQL injection, and no E5 slot uses 5.6.E.1. |

## 8. Room statement and limits

**Sources used.** Issue #24 (read with `gh issue view 24`, no write), and files inside the archived commit: `blueprints/README.md`, the five exam plans, `blueprints/frq-matrix.yaml`, `blueprints/vocab.yaml`, `specs/exam-format.md`, `specs/scope-boundaries.md`, `specs/calibration.yaml`, `specs/framework/` (skills and all five unit files, every LO and EK paraphrase), `docs/drafting/` (blueprint rules, content rules, drafter brief, review brief, README), `docs/contracts.md` (blueprint section), `docs/ci.md`, `registry/scenarios.yaml`, `registry/gates.txt`, `Makefile`, the CI workflow, and `tests/test_exam_plans.py`. Plus my own general knowledge.

**Not opened.** The course and exam description or any text taken from it, discovery files, reference screenshots, any exam-app clone, the real exam app or its guides, `audits/`, `reviews/`, and any other reviewer's report. I asked no other agent for anything.

**One disclosure.** A search of the tree for the strings `blueprints/README`, `frq-matrix` and `reservation` printed ten truncated match lines from files under `reviews/`, because my exclusion pattern did not match the path format. Seven were about merging earlier blueprint candidates and three about study content. I did not open those files. None of the lines concerns the plan at this commit, and nothing in this report draws on them.

**No writes.** No checkout edits, no GitHub writes, no drafting, no agents.

**Not evaluated.** Hash pins, the post-freeze change process and the CI wiring for partial drafts, which the parent stages separately. Item wording, independent solvability and real reading time, which need drafted items. Whether the clean framework index matches its source, which the room rules put out of reach.

**To reproduce.**

```
git archive 30eaa04521eaa517f6514a2085b636a8e4dd12f4 | tar -x -C <empty dir>
cd <empty dir> && uv sync --locked
uv run apcy blueprint check
uv run apcy blueprint check blueprints/fixtures --index blueprints/fixtures/index.yaml --exams 2
uv run pytest -q tests/test_exam_plans.py
make -k check
```
