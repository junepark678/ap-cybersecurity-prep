# Blueprint freeze gate (#24): independent review of `c84e2d937d4873a8c7c33f5d3cfaf556aba4a372`

**Verdict: APPROVE**

- Commit reviewed: `c84e2d937d4873a8c7c33f5d3cfaf556aba4a372` (`main`; the local `origin/main` ref pointed at it when read).
- Reviewer: Fable, read-only, ROOM-CLEAN.
- Blocking findings: none. Eight non-blocking advisories are listed in section 2. None asks for a blueprint change.
- The prior objection (Exam 3 Q15 sharing filter direction with Section II E(i)) is resolved at this commit. See section 4.
- This report covers every one of the 79 LO rows of the LO × exam table (section 7), all 300 Section I slots (appendix A) and all 70 Section II criteria (section 12).

## 1. Scope, room and method

I worked from a `git archive` of the commit, extracted outside the checkout, and from the text of issue #24. The archive held `blueprints/`, `specs/framework/`, `specs/exam-format.md`, `specs/calibration*.yaml`, `specs/scope-boundaries.md`, `docs/drafting/`, `docs/contracts.md`, `registry/`, `schemas/`, `tools/`, `tests/`, `exams/` (five READMEs and the fixtures) and the build files.

I did not open `reviews/`, `audits/`, any earlier report, the course description, reference screenshots or any outside source, and I ran no searches over them. I used no other agent. I changed nothing in the checkout and wrote nothing to GitHub. Outside my scratch directory, the only file written is this report.

Method:

1. Ran the repository's blueprint checks at the commit (section 3).
2. Recomputed every count rule with my own script, which shares no code with `tools/apcy` (section 6).
3. Used `git diff 30eaa04..c84e2d9` to establish which blueprint material is byte-identical to the previously reviewed commit, without reading that review (section 5).
4. Read all 300 slots twice: grouped by LO against the framework statements, then form by form in question order against the same form's Section II plan.
5. Read all 70 criteria against the sources they cite and against the Section I slots on the same form.
6. Gave closer scrutiny to the changed slot, the twelve added reservation rows and every slot or criterion they name.

Blocking threshold I applied. A finding blocks when (a) a written rule is broken, (b) two cells of one LO row, or a slot and a criterion on one form, can be drafted in full compliance with their frozen fields and the README reservations and still rest on the same deciding evidence, or (c) a slot or criterion cannot be drafted as planned. Related decisions whose frozen statements, skill and fingerprint differ, and which the general set rule already binds, are advisories.

Not assessed here, by instruction: the hash pins and the post-freeze change procedure. Not assessable before drafting: wording, independent solvability of each item, actual reading load and timed solves.

## 2. Findings

### Blocking

None.

### Advisories (non-blocking, no change requested)

| ID | Where | Observation | Why it does not block |
|---|---|---|---|
| A1 | Exam 3 Q27 and Q28 (set s02) | Both rest partly on one fact: a login code given to a caller lets the caller in. Q27 predicts that outcome. Q28 evaluates the risk a code requirement leaves. No README row separates them. | Different LO, statement (1.1.C.2 against 1.2.C.3), skill (1.C against 2.C) and fingerprint. A compliant Q28 is keyed on what the second factor adds and still stops. Content rule 1.10 and drafter step 7 require each set member to be read with its neighbours covered. |
| A2 | Exam 5 Q03, Q26 and Q09 | All three turn on which devices share a segment with a compromised one: containment by a subnet (Q03), the adversary's next reach (Q26), spillover risk to a critical segment (Q09). No README row separates them. | Three LOs, three statements, three skills (2.A, 1.B, 1.C) and three exhibits. The mirrored pair 3.3.A.2 and 3.3.B.2 is already limited to one slot per form by test. |
| A3 | Exam 3 Q15 | The fix narrows the decision to source address and action with explicit, disjoint blocks. The slot stays hard, and it is one of only three hard slots in questions 1 to 15. A range lookup can drift toward medium. | The plan is draftable as hard: several rows, four candidates near block edges, and an inverse question. The rule counts the planned level and `blueprint conform` holds the item to it. Difficulty is for the council to confirm on the drafted item. |
| A4 | Exam 3 set s04 (Q42 to Q45) | One prose exhibit must carry four unrelated decisions (labeling speed, sanitization, a skipped type check, completed and pending actions) against a 150-word aim. Three of the form's four AI slots sit here. | The 150 words are an aim, not a gate. The reading-load rule applies to the whole form. The exhibit may use more than one message block. |
| A5 | Section II, all forms | The 8 + 35 + 7 minute plan has no slack. Exams 1 and 3 have nine multi-source criteria each and one three-source criterion each. One source carries 8 to 10 criteria on Exams 1, 2, 3 and 5. | Feasible on my estimate (section 12). The README already marks the plan as an assumption to test with timed solves. |
| A6 | README, new Form 1 row | "Leave file-change volume and ransom alerts to E(ii)." In the matrix E(i) classifies from alert detail and E(ii) traces the file-change timeline. E(i) to E(ii) would be exact. | The instruction to Q03's drafter is unaffected: both kinds of evidence stay out of Q03, and both criteria read S6. |
| A7 | Exam 2 AI slots | Exam 2 has the minimum of three AI output reviews, and two share set s03. | Within the 3 to 6 rule. Every AI slot has an exhibit. |
| A8 | Exam 1 Q15 and Q16 (set s01) | Q15 needs a fear cue in the memo. Q16 classifies the authority claim from an alphabetical term list. If "intimidation" is offered in Q16, two options could be defended. | A drafting choice: point Q16 at the authority claim itself or leave intimidation out of its options. Scope rule 2.1.A already says to test the main persuasive cue. |

A1, A2 and A6 could each be closed with a README line. Any such line changes the README hash, so it belongs before the hashes are recorded, if the orchestrator wants it at all. Approval does not depend on it.

## 3. Checks run at the commit

All commands ran in the extracted archive with the locked environment.

| Command | Result |
|---|---|
| `uv run apcy blueprint check` | `ok (5 blueprint(s))`, index `specs/framework`, no waivers |
| `uv run apcy blueprint check blueprints/fixtures --index blueprints/fixtures/index.yaml --exams 2` | `ok (2 blueprint(s))` |
| `uv run apcy framework check` | `ok` |
| `uv run apcy registry check` | passed |
| `uv run apcy draft gate` | exit 0; `no draft records yet` for all five exams |
| `uv run pytest -q tests/test_blueprint.py tests/test_exam_plans.py tests/test_draft_gate.py` | 227 passed |
| Independent recomputation (my script) | every rule in `docs/drafting/blueprint-rules.md` that a plan can meet holds; figures in section 6 |

`test_count_and_fingerprint_tables_are_current` passed, so the generated tables at the end of `blueprints/README.md` match the plans. My own figures agree with them: 474 same-LO pairs, 300 distinct concept labels, 298 of 335 statements used, key distances 44 to 50.

SHA-256 of the blueprint files as reviewed, for identification only:

```
b8751e8615af4d622c4a09a7342754dee44daf746043dbdf9babfb1665bd03b6  blueprints/README.md
c8fbdbd566999d33ad255c91d1078f4f4a712c88722a7bbf04dad26267f04d9f  blueprints/exam-1.yaml
8ac6ed838dbf31cd12b5bddfa69f2083d6b67bf05eb243db8491abd212443e0c  blueprints/exam-2.yaml
04a2f8eb8abc9b8f595edde887cc9dfb9280e331e54a5e8ca2626239f675ad3b  blueprints/exam-3.yaml
928038275ff83dc8c7b3cfeb88fe721dcf93d13def567222f5ffa9d8bddd9172  blueprints/exam-4.yaml
ff1fbfbd9a8b42b816fb08c0c69606114ec35d193af843e3f4d21d151bdb52c5  blueprints/exam-5.yaml
2e63a5ffe983720b7223c0c36d8fc250e7ef20b5c5d3a2a4c83a9a07236f2f5d  blueprints/frq-matrix.yaml
63246d4fea6e1a88837a3826a8b6917e428e5660bf495146b820f85c0a713257  blueprints/vocab.yaml
```

## 4. The changed slot: Exam 3 Q15

The only change to a plan file since `30eaa04` is one line in `blueprints/exam-3.yaml`: Q15's concept moved from `direction-and-service-match` to `source-address-and-action-match`. Position, LO (3.4.B), statement (3.4.B.3), skill (2.C), difficulty (hard), demand (application), exhibit (config-table), key (A), option order, task shape, evidence kind, direction and cluster (A3.5) are unchanged. No count changes.

What the slot now asks: given a recorded verdict, infer which candidate traffic could have produced it. The README fixes the design: disjoint source address blocks, with direction, service, protocol and destination held constant in every row and candidate, so only source address and action decide.

| Check | Result |
|---|---|
| Against E(i), reversed filter direction | Clear. Direction is constant in Q15, so it cannot decide the key. |
| Against E(ii), export-limiting effect | Clear. Q15 has no export decision. |
| Against E(iii), outbound protocol constraint | Clear. Protocol is constant in Q15. |
| Against E(iv), unaffected render traffic | Clear. Service and destination are constant in Q15. The Section II device is one host with its own traffic controls, so source address is not a deciding factor there. |
| Against Q39 (4.3.D, local ACL placement) | Clear. Q39 decides which host receives a restriction, with direction supplied and disjoint rules. |
| Statement fit | 3.4.B.3 names an IP address as a rule criterion and permit or deny as the action. The new decision sits inside the statement. |
| First-match statements | Disjoint blocks keep rule order out of the key. First match stays with E2 Q54 and E5 Q30 (3.4.B.2). |
| Scope boundaries | Ranges must be printed, since subnet arithmetic is excluded prior knowledge. The reservation already calls for address blocks. |
| Same LO across forms | E1 Q33 applies service and direction forward. E2 Q54 predicts the effect of an added deny. E5 Q30 chooses between two existing matches. Q15 is the only inverse cell and the only one decided by source address. Minimum distance stays 2. |
| Other source-range decisions | E4 Q38 (3.4.D) justifies a source limit, and Exam 2 Section II B diagnoses an over-broad source range. Different forms, different LOs, different tasks. |
| Enforcement | `test_exam_three_reserves_reversed_direction_for_section_two` pins Q15's statement and concept and E(i)'s concept. Drafter step 5 now sends the drafter to the README reservations and the form's matrix entry. |
| Calibration avoid list | `test_avoid_list_has_no_mcq_collisions` passes with the new label. |

The objection is resolved. Residual point: advisory A3 on the hard rating.

## 5. What changed and what did not

`git diff 30eaa04 c84e2d9` over the blueprint contract:

| Path | State |
|---|---|
| `blueprints/exam-1.yaml`, `exam-2.yaml`, `exam-4.yaml`, `exam-5.yaml` | identical |
| `blueprints/exam-3.yaml` | 1 line: Q15 concept label |
| `blueprints/frq-matrix.yaml`, `blueprints/vocab.yaml`, `blueprints/fixtures/` | identical |
| `blueprints/README.md` | +18, -1: six within-form rows, six cross-form rows with a heading, one regenerated table cell for Q15 |
| `specs/framework/`, `specs/calibration.yaml`, `specs/exam-format.md`, `specs/scope-boundaries.md`, `schemas/` | identical |
| `docs/drafting/blueprint-rules.md`, `docs/drafting/review-brief.md` | identical |
| `tools/apcy/blueprint.py`, `blueprint_cli.py`, `blueprint_constants.py`, `drafted.py` | identical |
| `tests/test_blueprint.py`, `tests/blueprint_tables.py` | identical |
| `tests/test_exam_plans.py` | +12: the Q15 test and three pinned Write criteria |
| `docs/drafting/drafter-brief.md` | new step 5 (read the reservations and the form's matrix entry; evidence for risk ratings); partial-draft commands |
| `docs/drafting/content-rules.md`, `verify-hooks.md`, `docs/contracts.md`, `registry/gates.txt`, `tools/apcy/draft_gate.py`, `tests/test_draft_gate.py` | partial validation and the `draft gate` command; no rule value changed |

So 299 slots, all 70 criteria, every source list, the vocabulary, the framework index and the checker are byte-identical to the commit reviewed before. I still read all of them for this report, and the tables below are computed from the files at `c84e2d9`.

### Added reservations and their references

Each row was checked against the slot and criterion it names: number, concept, statements, exhibit kind and cited sources.

| Added row | Resolves to | Result |
|---|---|---|
| Form 1: Q03; E(ii) | Q03 trace / event-sequence / inverse, 4.4.A.1. E(i) classify ransomware from alert detail (S6); E(ii) trace mass file-change timeline (S6). | Consistent. Wording note A6. |
| Form 1: Q50; D(i), D(ii) | Q50 apply-rule, 4.3.D.3 and .4. D(i) shadowed deny (S3, S4); D(ii) bound the general allow (S2, S3). | Consistent. No Exam 1 slot cites a first-match statement. |
| Form 1: Q07; C(iii) | Q07 infer effective group access, 5.2.D.2 and .3. C(iii) Write, remove other write, S2 and S5. | Consistent. Concept and sources pinned by test. |
| Form 1: Q51; C(ii) | Q51 evaluate shared-edit disruption in the file audit log, 5.1.A.3. C(ii) predict queue integrity after restriction (S2, S5). | Consistent. |
| Form 3: Q15; E(i), E(iii), E(iv) | See section 4. | Consistent. Pinned by test. |
| Form 3: Q12; C(iii) | Q12 predict signature evasion from a log, 4.4.C.3. C(iii) approval plus scanning, S1 and S3. | Consistent. Sources pinned by test. |
| Form 3: Q19; D(ii) | Q19 predict a proposed mode outcome, 5.2.D.2, .3 and .6. D(ii) Write, grant owner execute, S1 and S2. | Consistent. Concept and sources pinned by test. |
| Form 4: Q07; C, D(i) | Q07 select the decryption file, 5.4.C.3. C(i) excess key readers, C(ii) owner-only Write, D(i) protected recipient secret, all S3. | Consistent. Q07's fact (the private key decrypts) is a premise of D(i), not its answer. |
| Form 4: Q08; B(i) | Q08 infer the research source of guesses, 1.2.B.2. B(i) offline dictionary attack from S4. | Consistent. The matrix statement 4.2.B.6 is not an Exam 4 key basis. |
| Form 4: Q45; A(i) | Q45 choose from name check and data sensitivity, 1.3.C.1 and .2. A(i) evil twin from S1 with S2. | Consistent. |
| Form 5: Q30; C(i) | Q30 evaluate the first of two matching rules, 3.4.B.1 and .2. C(i) missing allow before default deny, S5 and S6. | Consistent. |
| Form 5: Q45; D(ii) | Q45 compare authorized writer class, 5.2.D.1 and .3. D(ii) Write, add group write, S1 and S4. | Consistent. Concept and sources pinned by test. |
| Cross-form 3.1.A | E1 Q22, E5 Q39, both 3.1.A.2 | Consistent. |
| Cross-form 3.4.B | E1 Q33, E2 Q54, E3 Q15, E5 Q30 | Consistent with all four slots. |
| Cross-form 4.3.B | E1 Q54 (.1), E3 Q22 (.1, .2) | Consistent. |
| Cross-form 4.4.C | E2 Q12, E5 Q54, both 4.4.C.2 | Consistent. |
| Cross-form 5.1.A | E1 Q51, E3 Q20, E5 Q06, all 5.1.A.3 | Consistent. |
| Cross-form 5.3.B | E1 Q06, E4 Q59, both 5.3.B.4 | Consistent. |

Permission repairs. Each form's Write criterion now has a stated boundary with the same form's 5.2.D slot:

| Form | Section I slot on 5.2.D | Write criterion | Boundary |
|---|---|---|---|
| 1 | Q07 effective group access | C(iii) remove write for others (S2, S5) | New row. Q07 reads group access only. |
| 2 | Q59 symbolic execute removal | E(iii) numeric calibration mode (S1, S6) | No row. The concept labels fix symbolic against numeric form and a different change. |
| 3 | Q19 proposed mode outcome | D(ii) grant owner execute (S1, S2) | New row. Owner execute held constant in Q19. |
| 4 | Q02 extended-permission indicator | C(ii) owner-only key file (S3) | No row needed. Q02 concerns the ACL plus sign. |
| 5 | Q45 authorized writer class | D(ii) add group write (S1, S4) | New row. Group write held constant in Q45. |

The five permission tasks differ across the batch, every Write criterion is tagged 2.D on 5.2.D, and each cites sources that exist in its form. The `frq.chmod-result` hook named in the content rules supports all five commands.

## 6. Counts (independent recomputation)

Framework index: 24 topics, 79 LOs, 335 statements. Batch: 300 slots, 70 criteria.

| Per form | E1 | E2 | E3 | E4 | E5 | Rule | Result |
|---|---|---|---|---|---|---|---|
| Unit 1 | 6 | 6 | 6 | 7 | 6 | 5–8 | pass |
| Unit 2 | 10 | 10 | 10 | 10 | 10 | 9–12 | pass |
| Unit 3 | 14 | 14 | 14 | 13 | 14 | 12–15 | pass |
| Unit 4 | 14 | 14 | 14 | 14 | 14 | 12–15 | pass |
| Unit 5 | 16 | 16 | 16 | 16 | 16 | 14–17 | pass |
| Topics covered (of 24) | 24 | 24 | 24 | 24 | 24 | 24 | pass |
| Largest topic | 5 | 5 | 5 | 5 | 5 | ≤ 5 | pass |
| Most uses of one LO | 2 | 1 | 2 | 2 | 1 | ≤ 2 | pass |
| Skill categories 1 / 2 / 3 | 18 / 24 / 18 | 20 / 23 / 17 | 18 / 23 / 19 | 19 / 23 / 18 | 20 / 22 / 18 | 15–24 each, five different splits | pass |
| Smallest letter share in a category | 1.C 3/18 (16.7%) | 2.B 4/23 (17.4%) | 1.C 3/18 (16.7%) | 1.C 3/19 (15.8%) | 3.C 3/18 (16.7%) | ≥ 15% (3.B ≥ 1) | pass |
| 3.B slots | 4 | 3 | 3 | 4 | 4 | ≥ 1 | pass |
| Category 4 slots | 0 | 0 | 0 | 0 | 0 | 0 | pass |
| AI output reviews | 4 | 3 | 4 | 4 | 4 | 3–6, none stem-only | pass |
| Sets | 5 | 5 | 5 | 5 | 5 | 5 | pass |
| Slots in sets | 16 | 16 | 16 | 16 | 16 | 15–18 | pass |
| Exhibit: log | 13 | 14 | 13 | 12 | 14 | 13 ± 2 | pass |
| Exhibit: config-table | 10 | 8 | 10 | 10 | 9 | 10 ± 2 | pass |
| Exhibit: message-document | 8 | 10 | 8 | 9 | 8 | 8 ± 2 | pass |
| Exhibit: command-output | 5 | 4 | 5 | 5 | 5 | 5 ± 2 | pass |
| Exhibit: figure | 4 | 4 | 4 | 4 | 4 | 4 ± 2 | pass |
| Exhibit: stem-only | 20 | 20 | 20 | 20 | 20 | 20 ± 2 | pass |
| Keys A / B / C / D | 15 / 15 / 15 / 15 | 15 / 15 / 15 / 15 | 15 / 15 / 15 / 15 | 15 / 15 / 15 / 15 | 15 / 15 / 15 / 15 | 15 each | pass |
| Key runs | max 2, 0 of 3 | max 3, 2 of 3 | max 3, 1 of 3 | max 3, 2 of 3 | max 3, 1 of 3 | max 3, at most two runs of 3 | pass |
| Easy / medium / hard | 16 / 29 / 15 | 14 / 32 / 14 | 16 / 29 / 15 | 14 / 31 / 15 | 15 / 29 / 16 | 15 / 30 / 15, each ± 2 | pass |
| Hard in questions 1–8 | 0 | 0 | 0 | 0 | 0 | 0 | pass |
| Hard by quarter | 3 / 3 / 5 / 4 | 3 / 3 / 4 / 4 | 3 / 3 / 5 / 4 | 4 / 4 / 4 / 3 | 4 / 4 / 3 / 5 | 3–5 each | pass |
| Planned seconds | 4255 | 4270 | 4255 | 4295 | 4300 | ≤ 4,400 | pass |
| Mean difficulty | 1.983 | 2.000 | 1.983 | 2.017 | 2.017 | within 0.1 of 2.000 | pass |
| Recognition / application / judgment | 20 / 20 / 20 | 20 / 20 / 20 | 20 / 20 / 20 | 20 / 20 / 20 | 20 / 20 / 20 | 20 / 20 / 20 (README target) | pass |
| Inverse decisions | 4 | 3 | 14 | 18 | 16 | ≥ 3 (README target) | pass |
| Distinct LOs | 59 | 60 | 59 | 59 | 60 | informational | — |
| Distinct statements | 80 | 76 | 78 | 73 | 81 | informational | — |

No repeating key pattern of period 2 to 6 reaches the banned span on any form, no set uses one letter throughout, and the five set layouts differ.

Inverse decisions range from 3 to 18 per form. The target is a floor and nothing caps it, so no rule is affected, but Exams 1 and 2 lean on forward reasoning far more than Exams 3 to 5.

Exam 1 places 24 slots (40.0%) in category 2 and Exam 2 places 17 (28.3%) in category 3. Both sit inside the published 25 to 40% band, Exam 1 at its upper edge.

Key positions differing between forms (rule: at least 40 of 60):

| | E1 | E2 | E3 | E4 | E5 |
|---|---|---|---|---|---|
| E1 | — | 46 | 44 | 45 | 49 |
| E2 | 46 | — | 44 | 46 | 47 |
| E3 | 44 | 44 | — | 47 | 50 |
| E4 | 45 | 46 | 47 | — | 50 |
| E5 | 49 | 47 | 50 | 50 | — |

Across the batch:

| Rule | Value | Result |
|---|---|---|
| Every LO at least twice | 79 of 79 LOs used; fewest uses 2, most 6 | pass |
| At least 60% of statements are a key basis | 298 of 335 (89.0%) | pass |
| Same-LO pairs differ in at least two of task shape, evidence kind, direction | 474 pairs: 275 differ in two, 199 in three, 0 in fewer | pass |
| Distinct concept labels | 300 of 300 slots; 70 of 70 criteria; no label shared between sections | pass |
| No fingerprint equal on one LO across both sections (370 units) | `test_planned_fingerprints_clear_the_duplicate_gate_across_both_sections` | pass |
| Scenario namespaces | `apcy registry check` | pass |

## 7. LO × exam table: all 79 rows

Each row lists every cell with its task shape, evidence kind, direction, concept and the statements it cites, then the statements two or more cells share, then my reading. Δ is the smallest number of differing fingerprint fields over all pairs in the row. "Distinct" means that with names, numbers and option order removed, no two cells ask for the same decision from the same deciding evidence.

I read every one of the 79 rows. No row holds two cells with the same decision, and no LO is tested the same way on every form.

**1.1.A** · 2 cells · Δ 2 · shared statements: none

- E1: absent
- E2: **Q14** infer / message-body / forward; information-elicitation (.1)
- E3: **Q11** compare / scenario-fact / forward; deadline-versus-threat (.2)
- E4: absent
- E5: absent
- Reading: E2 Q14 reads a message for an elicitation aim. E3 Q11 separates a deadline cue from a threat cue in a stem. **Distinct.**

**1.1.B** · 2 cells · Δ 3 · shared statements: none

- E1: **Q15** explain / message-body / forward; fear-driven-compliance (.2)
- E2: absent
- E3: absent
- E4: **Q56** predict / scenario-fact / consequence; compressed-deliberation (.3)
- E5: absent
- Reading: E1 Q15 explains fear behind intimidation. E4 Q56 predicts lost deliberation under urgency. **Distinct.**

**1.1.C** · 2 cells · Δ 2 · shared statements: none

- E1: absent
- E2: absent
- E3: **Q27** predict / message-body / consequence; exposed-login-code (.2)
- E4: absent
- E5: **Q35** trace / message-body / forward; counterfeit-sign-in-loss (.3)
- Reading: E3 Q27 predicts access gained from a disclosed login code. E5 Q35 traces a loss through a counterfeit sign-in page. **Distinct.**

**1.2.A** · 2 cells · Δ 2 · shared statements: .2: E1 Q30, E2 Q23

- E1: **Q30** locate / log-line / inverse; atypical-login-cluster (.2)
- E2: **Q23** compare / event-sequence / inverse; guessing-warning-pattern (.1,.2)
- E3: absent
- E4: absent
- E5: absent
- Reading: Reserved row. E1 Q30 locates attempts from an unrecognized device at normal volume. E2 Q23 compares failure bursts over an interval. They share .2 but use different warning signs. **Distinct.**

**1.2.B** · 2 cells · Δ 2 · shared statements: none

- E1: absent
- E2: **Q03** explain / scenario-fact / forward; predictable-date-substitution (.1)
- E3: absent
- E4: **Q08** infer / scenario-fact / inverse; dictionary-guess-source (.2)
- E5: absent
- Reading: E2 Q03 explains a predictable construction habit. E4 Q08 infers that the guesses came from research on the person. **Distinct.**

**1.2.C** · 3 cells · Δ 2 · shared statements: .3: E3 Q28, E5 Q36

- E1: **Q05** choose / scenario-fact / remedy; unique-passphrase-storage (.1)
- E2: absent
- E3: **Q28** evaluate / policy-clause / consequence; code-sharing-residual-risk (.3)
- E4: absent
- E5: **Q36** compare / policy-clause / remedy; personal-hints-and-second-factor (.2,.3)
- Reading: E1 Q05 chooses a unique passphrase and storage. E3 Q28 evaluates what a second factor still leaves. E5 Q36 compares fixes for personal-meaning material. E3 and E5 share .3: one evaluates a consequence, the other compares remedies. **Distinct.**

**1.3.A** · 2 cells · Δ 2 · shared statements: none

- E1: absent
- E2: absent
- E3: **Q60** classify / scenario-fact / forward; novel-tool-capability (.1)
- E4: absent
- E5: **Q34** locate / scenario-fact / inverse; adversary-motivation (.2)
- Reading: E3 Q60 classifies skill tier from tool authorship. E5 Q34 locates motive evidence (named-only statement, kept at recognition). **Distinct.**

**1.3.B** · 2 cells · Δ 3 · shared statements: none

- E1: **Q25** predict / log-line / consequence; jammed-wireless-availability (.2)
- E2: absent
- E3: absent
- E4: **Q44** classify / message-body / forward; beacon-survey-activity (.3)
- E5: absent
- Reading: E1 Q25 predicts the effect of jamming. E4 Q44 recognizes war driving. The evil twin statement (.1) is left to Exam 4 Section II. **Distinct.**

**1.3.C** · 2 cells · Δ 3 · shared statements: none

- E1: absent
- E2: **Q51** trace / diagram-element / consequence; vpn-observer-shift (.3)
- E3: absent
- E4: **Q45** choose / policy-clause / remedy; trusted-name-and-data-sensitivity (.1,.2)
- E5: absent
- Reading: E2 Q51 traces who can observe traffic under a VPN. E4 Q45 chooses a practice from the network name check and data sensitivity. **Distinct.**

**1.4.A** · 3 cells · Δ 2 · shared statements: none

- E1: absent
- E2: **Q05** predict / scenario-fact / consequence; fluent-message-trust (.2)
- E3: **Q08** explain / scenario-fact / forward; synthetic-voice-trust (.1)
- E4: **Q26** infer / message-body / forward; polluted-training-sources (.4)
- E5: absent
- Reading: Three different AI-enabled attacks: fluent phishing text, synthetic voice, poisoned training sources. **Distinct.**

**1.4.B** · 3 cells · Δ 2 · shared statements: none

- E1: **Q17** apply-rule / policy-clause / remedy; shared-secret-check (.1)
- E2: absent
- E3: absent
- E4: **Q25** choose / message-body / remedy; independent-checks (.4)
- E5: **Q53** explain / scenario-fact / remedy; chatbot-disclosure-restraint (.3)
- Reading: Three different defenses: a prearranged secret, independent verification of AI output, withholding sensitive input. **Distinct.**

**1.5.A** · 3 cells · Δ 2 · shared statements: none

- E1: **Q39** evaluate / config-setting / remedy; proposed-access-restriction (.1)
- E2: **Q31** predict / message-body / consequence; unreviewed-detection-rule (.3)
- E3: absent
- E4: absent
- E5: **Q18** compare / message-body / forward; code-review-accountability (.2)
- Reading: Reserved row. A settings proposal, a detection rule and a code suggestion. Each needs a specific defect; naming a reviewer never settles the key. **Distinct.**

**1.5.B** · 3 cells · Δ 3 · shared statements: none

- E1: absent
- E2: absent
- E3: **Q42** explain / message-body / forward; rapid-event-labeling (.2,.4)
- E4: **Q01** evaluate / alert-detail / consequence; automatic-response-delay (.3)
- E5: **Q22** infer / scenario-fact / inverse; event-volume-bottleneck (.1)
- Reading: E3 Q42 explains fast labeling. E4 Q01 evaluates an alert-or-act response. E5 Q22 infers the event-volume bottleneck. **Distinct.**

**2.1.A** · 3 cells · Δ 2 · shared statements: none

- E1: **Q16** classify / message-body / forward; authority-claim (.3)
- E2: absent
- E3: **Q29** infer / message-body / inverse; fabricated-support-role (.2)
- E4: absent
- E5: **Q38** compare / message-body / consequence; scarcity-versus-urgency-effects (.6,.8)
- Reading: Three different tactics: authority, pretexting, scarcity against urgency. **Distinct.**

**2.1.B** · 3 cells · Δ 2 · shared statements: none

- E1: absent
- E2: **Q17** infer / message-body / forward; authorized-insider-status (.3)
- E3: absent
- E4: **Q27** locate / message-body / inverse; cause-driven-motive (.2)
- E5: **Q10** compare / scenario-fact / forward; organized-financial-motive (.5)
- Reading: Three different adversary categories: insider, hacktivist, transnational criminal organization. **Distinct.**

**2.1.C** · 3 cells · Δ 2 · shared statements: none

- E1: absent
- E2: **Q28** trace / log-line / forward; initial-foothold-sequence (.2,.3)
- E3: **Q46** compare / event-sequence / forward; persistence-versus-movement (.4,.5)
- E4: absent
- E5: **Q56** infer / log-line / consequence; missing-activity-records (.6,.7)
- Reading: Three different phase pairs: reconnaissance and initial access, persistence and lateral movement, taking action and evading detection. **Distinct.**

**2.1.D** · 4 cells · Δ 2 · shared statements: none

- E1: **Q57** document / table-row / forward; risk-register-completeness (.3,.7)
- E2: **Q07** compare / scenario-fact / forward; adversary-capability-weight (.4)
- E3: absent
- E4: **Q24** classify / scenario-fact / inverse; threatened-intangible-asset (.1,.2)
- E5: **Q33** translate / table-row / consequence; annual-operational-loss-record (.5,.6)
- Reading: Register completeness, likelihood drivers, asset identification, a quantitative loss record. No statement is shared. **Distinct.**

**2.1.E** · 2 cells · Δ 2 · shared statements: none

- E1: absent
- E2: **Q42** evaluate / scenario-fact / consequence; retained-exposure (.4,.5)
- E3: absent
- E4: **Q60** compare / scenario-fact / remedy; activity-retirement-cost (.2,.6)
- E5: absent
- Reading: E2 Q42 evaluates mitigation and residual risk. E4 Q60 compares avoidance with a cost-effective control. **Distinct.**

**2.1.F** · 2 cells · Δ 2 · shared statements: .3: E3 Q18, E4 Q35

- E1: absent
- E2: absent
- E3: **Q18** explain / scenario-fact / forward; corrective-versus-detective (.3)
- E4: **Q35** classify / config-setting / forward; control-type-and-function (.2,.3)
- E5: absent
- Reading: Reserved row. E3 Q18 contrasts detective and corrective function. E4 Q35 holds function constant and settles control type from a table. They share .3 by design. **Distinct.**

**2.1.G** · 2 cells · Δ 3 · shared statements: none

- E1: **Q43** predict / policy-clause / consequence; surviving-access-barrier (.1,.3)
- E2: absent
- E3: **Q24** choose / scenario-fact / remedy; complementary-controls (.2)
- E4: absent
- E5: absent
- Reading: E1 Q43 predicts which barrier survives a bypass. E3 Q24 pairs controls with different threats. **Distinct.**

**2.2.A** · 4 cells · Δ 2 · shared statements: none

- E1: **Q18** classify / scenario-fact / forward; discarded-record-recovery (.5)
- E2: absent
- E3: **Q35** compare / log-line / forward; assisted-entry-awareness (.2,.3)
- E4: **Q31** locate / diagram-element / inverse; visual-observation-route (.4)
- E5: **Q01** infer / event-sequence / forward; duplicated-badge-activity (.6)
- Reading: Four different attacks: dumpster diving, piggybacking against tailgating, shoulder surfing, card cloning. **Distinct.**

**2.2.B** · 3 cells · Δ 2 · shared statements: .3: E1 Q49, E4 Q33

- E1: **Q49** trace / diagram-element / consequence; single-power-dependency (.3)
- E2: **Q19** explain / message-body / consequence; physical-copy-exposure (.4,.5)
- E3: absent
- E4: **Q33** prioritize / table-row / forward; outage-severity (.1,.3)
- E5: absent
- Reading: E1 Q49 traces one power dependency on a diagram. E2 Q19 explains copy and device exposure. E4 Q33 ranks outage causes in a table. E1 and E4 share .3: one traces a dependency, the other ranks severities. **Distinct.**

**2.2.C** · 5 cells · Δ 2 · shared statements: .1: E1 Q40, E3 Q55; .2: E1 Q40, E4 Q51; .3: E3 Q55, E5 Q47

- E1: **Q40** document / message-body / forward; open-records-room-rating (.1,.2)
- E2: **Q34** apply-rule / scenario-fact / forward; unlikely-low-value-loss (.4)
- E3: **Q55** evaluate / diagram-element / consequence; secondary-access-foothold (.1,.3)
- E4: **Q51** justify / scenario-fact / inverse; uncontrolled-entry-rating (.2)
- E5: **Q47** compare / table-row / forward; indirect-physical-risk (.3)
- Reading: Two reserved rows. E1 Q40 and E4 Q51 share .2: a forward rating against inverse evidence for a given rating. E3 Q55 and E5 Q47 share .3: an onward path on a diagram against two register rows. E2 Q34 is the only low-tier case. The tiers span low, moderate and high. **Distinct.**

**2.3.A** · 2 cells · Δ 2 · shared statements: none

- E1: absent
- E2: **Q53** classify / scenario-fact / forward; clean-desk-requirement (.2)
- E3: **Q30** locate / scenario-fact / inverse; badge-training-objective (.1)
- E4: absent
- E5: absent
- Reading: E2 Q53 recognizes a workstation policy rule. E3 Q30 locates an awareness-training objective. **Distinct.**

**2.3.B** · 5 cells · Δ 2 · shared statements: .5: E2 Q15, E3 Q36

- E1: **Q41** choose / policy-clause / remedy; badge-and-cabinet-layers (.3,.4)
- E2: **Q15** prioritize / diagram-element / remedy; perimeter-and-entry-barriers (.2,.5)
- E3: **Q36** explain / log-line / remedy; single-person-passage (.5)
- E4: **Q34** compare / table-row / remedy; standby-power-coverage (.7,.8)
- E5: **Q25** evaluate / scenario-fact / remedy; removable-device-controls (.1,.6)
- Reading: Locks and card reader, perimeter and vestibule, vestibule passage, backup power with cost ranking, USB ports. E2 Q15 and E3 Q36 share .5: one prioritizes barriers on a plan, the other explains single-person passage from a door log. **Distinct.**

**2.4.A** · 4 cells · Δ 2 · shared statements: none

- E1: **Q42** explain / message-body / inverse; guard-intervention-cue (.2)
- E2: absent
- E3: **Q10** infer / scenario-fact / inverse; motion-sensor-purpose (.3)
- E4: **Q50** locate / diagram-element / forward; recorded-camera-coverage (.1)
- E5: **Q02** classify / scenario-fact / forward; personnel-reporting (.4)
- Reading: Four different detectors: guards, a motion sensor, a recorded camera, staff. **Distinct.**

**2.4.B** · 4 cells · Δ 2 · shared statements: .4: E4 Q36, E5 Q16

- E1: **Q23** choose / diagram-element / remedy; tamper-resistant-sightline (.1)
- E2: **Q37** evaluate / diagram-element / consequence; hallway-nuisance-alarms (.2)
- E3: absent
- E4: **Q36** apply-rule / table-row / remedy; guard-coverage-plan (.4)
- E5: **Q16** locate / diagram-element / forward; stationary-guard-at-vestibule-chokepoint (.3,.4)
- Reading: Reserved row for E4 Q36 and E5 Q16, which share .4: a patrol plan from a table against a choke point on a diagram. E1 Q23 sites a camera. E2 Q37 evaluates motion-sensor false alarms. **Distinct.**

**2.4.C** · 4 cells · Δ 2 · shared statements: .2: E2 Q06, E5 Q08

- E1: **Q35** compare / log-line / forward; abnormal-door-dwell (.3)
- E2: **Q06** infer / alert-detail / forward; motion-alert-corroboration (.2)
- E3: **Q34** trace / event-sequence / forward; camera-route-reconstruction (.1)
- E4: absent
- E5: **Q08** apply-rule / log-line / inverse; confirmed-motion-event (.2)
- Reading: Reserved row for E2 Q06 and E5 Q08, which share .2: judging a breach from what the camera shows against selecting the record that corroborates a confirmed event. E1 Q35 uses door-open duration. E3 Q34 reconstructs a route. **Distinct.**

**3.1.A** · 5 cells · Δ 2 · shared statements: .2: E1 Q22, E5 Q39

- E1: **Q22** infer / scenario-fact / forward; switch-table-saturation (.2)
- E2: **Q02** classify / log-line / forward; misdirected-name-record (.3)
- E3: **Q26** infer / log-line / inverse; broadcast-denial-signal (.4)
- E4: **Q58** explain / diagram-element / forward; false-address-binding (.1)
- E5: **Q39** predict / scenario-fact / consequence; broadcast-exposure (.2)
- Reading: Added row for E1 Q22 and E5 Q39, which share .2: recognizing flooding against predicting what becomes observable. DNS poisoning, smurf and ARP poisoning fill the other cells. **Distinct.**

**3.1.B** · 5 cells · Δ 2 · shared statements: none

- E1: **Q32** trace / table-row / consequence; unfiltered-disruption-route (.1)
- E2: **Q33** evaluate / message-body / consequence; exposed-switch-risk (.3)
- E3: **Q31** explain / diagram-element / forward; unauthorized-access-point-path (.6)
- E4: **Q46** trace / message-body / forward; exposed-wireless-payload (.7)
- E5: **Q26** predict / event-sequence / consequence; peer-device-reach (.2)
- Reading: Five different weaknesses: a missing or poor firewall, an open switch port, a rogue access point, broken wireless encryption, a stepping-stone device. **Distinct.**

**3.1.C** · 5 cells · Δ 2 · shared statements: .1: E2 Q10, E5 Q09; .3: E1 Q31, E5 Q09; .4: E2 Q10, E4 Q30

- E1: **Q31** document / scenario-fact / forward; low-yield-network-exposure (.3,.6)
- E2: **Q10** evaluate / table-row / forward; traffic-integrity-rating (.1,.4)
- E3: **Q52** justify / table-row / inverse; scanner-disclosure-record (.2,.5)
- E4: **Q30** document / log-line / consequence; service-interruption-risk (.4)
- E5: **Q09** compare / diagram-element / consequence; critical-segment-spillover (.1,.3)
- Reading: Low, high (integrity), scanner report and moderate, high (availability, AI output), lateral-movement comparison. E2 Q10 and E4 Q30 share .4: an integrity rating from a table against a service-interruption record from a log. No dedicated row; the drafter brief's evidence-for-rating rule applies to all five. **Distinct.**

**3.2.A** · 4 cells · Δ 2 · shared statements: none

- E1: absent
- E2: **Q32** apply-rule / policy-clause / remedy; port-security-record (.2)
- E3: **Q48** classify / scenario-fact / forward; remote-tunnel-policy (.3)
- E4: **Q49** locate / scenario-fact / inverse; wireless-policy-scope (.4)
- E5: **Q24** explain / policy-clause / forward; router-account-policy (.1)
- Reading: Four different policies: switch, VPN, wireless, router. **Distinct.**

**3.2.B** · 3 cells · Δ 2 · shared statements: .3: E1 Q38, E3 Q50

- E1: **Q38** apply-rule / scenario-fact / remedy; wireless-encryption-upgrade (.3)
- E2: **Q27** choose / diagram-element / remedy; signal-footprint-adjustment (.2)
- E3: **Q50** compare / config-setting / forward; beacon-and-protection-settings (.1,.3)
- E4: absent
- E5: absent
- Reading: E1 Q38 applies an encryption upgrade. E2 Q27 adjusts the signal footprint. E3 Q50 compares beacon and protection settings in a table. E1 and E3 share .3: an easy single choice against a two-setting comparison. **Distinct.**

**3.3.A** · 5 cells · Δ 2 · shared statements: .1: E1 Q19, E3 Q13, E4 Q04; .2: E4 Q04, E5 Q03

- E1: **Q19** classify / diagram-element / forward; screened-subnet-role (.1)
- E2: **Q08** choose / scenario-fact / forward; virtual-lan-recognition (.3)
- E3: **Q13** locate / diagram-element / inverse; screened-zone-between-public-and-private-networks (.1)
- E4: **Q04** compare / scenario-fact / inverse; public-zone-versus-internal-segment (.1,.2)
- E5: **Q03** explain / diagram-element / consequence; subnet-breach-containment (.2)
- Reading: Reserved row for E1 Q19, E3 Q13 and E4 Q04, which share .1. E2 Q08 recognizes a VLAN (named-only, recognition). E5 Q03 explains subnet containment; E4 Q04 also cites .2 but decides on the relative protection of the public zone. **Distinct.**

**3.3.B** · 4 cells · Δ 2 · shared statements: .2: E1 Q47, E3 Q33; .3: E1 Q47, E5 Q21

- E1: **Q47** choose / diagram-element / remedy; isolation-and-zone-policy (.2,.3)
- E2: absent
- E3: **Q33** predict / scenario-fact / consequence; restricted-cross-zone-impact (.1,.2)
- E4: **Q32** explain / config-setting / consequence; switch-port-limit (.4)
- E5: **Q21** compare / scenario-fact / forward; distinct-zone-safeguards (.3)
- Reading: E1 Q47 chooses a segmentation design. E3 Q33 predicts contained impact. E4 Q32 explains a port-security limit. E5 Q21 compares controls per zone. **Distinct.**

**3.4.A** · 3 cells · Δ 3 · shared statements: .3: E1 Q13, E4 Q19

- E1: **Q13** explain / message-body / forward; connection-state-awareness (.3)
- E2: absent
- E3: absent
- E4: **Q19** compare / table-row / consequence; return-traffic-treatment (.2,.3)
- E5: **Q48** locate / scenario-fact / inverse; application-inspection-capability (.4)
- Reading: E1 Q13 explains stateful awareness. E4 Q19 compares stateless and stateful treatment of return traffic in a table. E5 Q48 locates an NGFW capability. **Distinct.**

**3.4.B** · 4 cells · Δ 2 · shared statements: .1: E1 Q33, E5 Q30; .2: E2 Q54, E5 Q30; .3: E1 Q33, E3 Q15

- E1: **Q33** apply-rule / table-row / forward; outbound-service-decision (.1,.3)
- E2: **Q54** predict / config-setting / consequence; shadowed-outbound-deny (.2)
- E3: **Q15** infer / table-row / inverse; source-address-and-action-match (.3)
- E4: absent
- E5: **Q30** evaluate / config-setting / forward; first-applicable-rule (.1,.2)
- Reading: Added row covers all four cells. E3 Q15 is the changed slot: only source address and action decide. E2 Q54 and E5 Q30 share .2: the effect of an added deny against a choice between two existing matches. E1 Q33 applies service and direction forward. **Distinct.**

**3.4.C** · 3 cells · Δ 2 · shared statements: .3: E2 Q60, E5 Q12

- E1: absent
- E2: **Q60** choose / scenario-fact / remedy; all-internet-boundaries (.3)
- E3: **Q58** prioritize / diagram-element / remedy; independent-zone-filters (.1,.2)
- E4: absent
- E5: **Q12** locate / diagram-element / forward; uncovered-egress-path (.3)
- Reading: Reserved row for E2 Q60 and E5 Q12, which share .3: choosing filters for all boundaries against locating one uncovered route. E3 Q58 prioritizes per-segment firewalls. **Distinct.**

**3.4.D** · 3 cells · Δ 2 · shared statements: .1: E1 Q34, E4 Q38; .2: E1 Q34, E4 Q38

- E1: **Q34** choose / config-setting / remedy; scoped-inbound-exception (.1,.2)
- E2: **Q01** apply-rule / table-row / remedy; explicit-final-denial (.3)
- E3: absent
- E4: **Q38** justify / config-setting / inverse; required-source-boundary (.1,.2)
- E5: absent
- Reading: Reserved row for E1 Q34 and E4 Q38, which share .1 and .2: writing an exception against justifying a source limit. E2 Q01 places a final deny. **Distinct.**

**3.5.A** · 5 cells · Δ 2 · shared statements: .2: E3 Q40, E5 Q46; .3: E2 Q11, E5 Q46

- E1: **Q11** explain / log-line / forward; multi-device-correlation (.4)
- E2: **Q11** explain / scenario-fact / consequence; inline-automatic-blocking (.3)
- E3: **Q40** locate / log-line / inverse; passive-sensor-alert (.2)
- E4: **Q15** infer / scenario-fact / forward; network-record-origin (.1)
- E5: **Q46** compare / log-line / consequence; sensor-and-blocker-events (.2,.3)
- Reading: Reserved row for E2 Q11, E3 Q40 and E5 Q46. E1 Q11 explains SIEM correlation. E4 Q15 infers where analyzed records originate. **Distinct.**

**3.5.B** · 5 cells · Δ 2 · shared statements: .2: E2 Q56, E3 Q23; .3: E1 Q26, E3 Q23, E5 Q58; .4: E1 Q26, E4 Q52

- E1: **Q26** evaluate / alert-detail / consequence; model-cutoff-misses (.3,.4)
- E2: **Q56** explain / alert-detail / forward; high-volume-event-sorting (.1,.2)
- E3: **Q23** infer / alert-detail / inverse; maliciousness-probability (.2,.3)
- E4: **Q52** choose / alert-detail / remedy; lowered-alarm-threshold (.4)
- E5: **Q58** apply-rule / log-line / forward; model-score-interpretation (.3)
- Reading: Two reserved rows: E1 Q26 with E4 Q52 (misses at a cutoff against choosing a lower cutoff) and E3 Q23 with E5 Q58 (the alert detail behind a label against applying a supplied rule to one score). E2 Q56 explains volume and labeling. **Distinct.**

**3.5.C** · 5 cells · Δ 2 · shared statements: .2: E1 Q45, E5 Q28

- E1: **Q45** evaluate / table-row / remedy; clean-traffic-baseline (.2)
- E2: **Q47** choose / scenario-fact / forward; hybrid-monitoring-for-critical-service (.3)
- E3: **Q07** prioritize / scenario-fact / remedy; peak-traffic-monitor-with-current-signatures (.1)
- E4: **Q10** justify / scenario-fact / inverse; novel-threat-resource-fit (.4)
- E5: **Q28** apply-rule / log-line / inverse; baseline-suitability (.2)
- Reading: Reserved row for E1 Q45 and E5 Q28, which share .2. Hybrid for a critical service, signature detection at peak volume and anomaly detection for novel threats fill the other cells. **Distinct.**

**3.5.D** · 5 cells · Δ 2 · shared statements: .1: E4 Q06, E5 Q14; .3: E1 Q02, E5 Q14

- E1: **Q02** predict / scenario-fact / consequence; investigation-fatigue (.3)
- E2: **Q36** evaluate / log-line / consequence; service-loss-after-a-missed-attack (.4)
- E3: **Q56** evaluate / scenario-fact / forward; detector-budget-tradeoff (.2)
- E4: **Q06** infer / scenario-fact / inverse; traffic-volume-behind-network-detection-lag (.1)
- E5: **Q14** prioritize / table-row / remedy; alert-workload-reduction (.1,.3)
- Reading: False-alarm fatigue, loss after a miss, cost, speed against volume, workload reduction. E1 Q02 and E5 Q14 share .3: predicting fatigue against prioritizing changes from a table. E4 Q06 and E5 Q14 share .1: an inverse inference against a remedy. **Distinct.**

**3.5.E** · 5 cells · Δ 2 · shared statements: none

- E1: **Q24** infer / log-line / forward; geographic-limits-of-radio-interference-evidence (.2)
- E2: **Q16** trace / event-sequence / forward; switch-address-surge (.4)
- E3: **Q51** locate / table-row / forward; deceptive-network-name (.1)
- E4: **Q39** justify / log-line / inverse; redirection-record-check (.5)
- E5: **Q27** evaluate / alert-detail / forward; unusual-internal-scan (.7)
- Reading: Five different attacks or indicators: jamming, MAC flooding, an evil twin name, DNS redirection, traffic indicators in an AI alert. **Distinct.**

**4.1.A** · 4 cells · Δ 2 · shared statements: none

- E1: **Q44** classify / scenario-fact / forward; embedded-controller-exposure (.4)
- E2: **Q55** infer / scenario-fact / inverse; shared-service-role (.1)
- E3: absent
- E4: **Q48** compare / diagram-element / forward; handheld-computing-role (.3)
- E5: **Q49** locate / table-row / forward; connected-appliance-role (.5)
- Reading: Four device classes: embedded, server, mobile, connected appliance. **Distinct.**

**4.1.B** · 4 cells · Δ 2 · shared statements: .2: E1 Q01, E3 Q53, E5 Q05

- E1: **Q01** trace / log-line / forward; self-propagating-malware (.2)
- E2: **Q57** classify / command-output / forward; memory-resident-threat (.3)
- E3: **Q53** compare / scenario-fact / forward; conditional-trigger-versus-encryption (.2)
- E4: absent
- E5: **Q05** locate / log-line / inverse; disguised-software-indicator (.1,.2)
- Reading: Worm, fileless malware, a conditional trigger against encryption, a disguised-software indicator. Three cells cite .2 but name different malware types. **Distinct.**

**4.1.C** · 4 cells · Δ 2 · shared statements: none

- E1: absent
- E2: **Q39** infer / table-row / consequence; unpatched-system-route (.1)
- E3: **Q49** trace / log-line / consequence; removable-media-autorun (.4)
- E4: **Q42** infer / scenario-fact / forward; firmware-configuration-risk (.3)
- E5: **Q11** compare / command-output / forward; unfiltered-service-access (.5,.6)
- Reading: Unpatched software, removable-media autorun, firmware settings, a reachable service with a missing rule. No statement is shared. **Distinct.**

**4.1.D** · 5 cells · Δ 2 · shared statements: .1: E1 Q21, E4 Q09; .2: E2 Q40, E4 Q09, E5 Q17; .3: E1 Q21, E5 Q17

- E1: **Q21** document / table-row / forward; remote-device-risk (.1,.3)
- E2: **Q40** evaluate / config-setting / forward; essential-node-likelihood (.2)
- E3: **Q03** apply-rule / scenario-fact / forward; limited-device-damage (.4)
- E4: **Q09** infer / log-line / consequence; storage-extortion-severity (.1,.2)
- E5: **Q17** compare / scenario-fact / consequence; sensitive-endpoint-rating (.2,.3)
- Reading: Moderate with AI output, high for an essential node, low, severity from ransom evidence, a high against moderate comparison. The tiers span all three. **Distinct.**

**4.2.A** · 5 cells · Δ 2 · shared statements: .3: E3 Q54, E5 Q31; .4: E2 Q21, E4 Q54

- E1: **Q10** compare / crypto-parameter / consequence; salted-verification-outcomes (.5,.6)
- E2: **Q21** choose / crypto-parameter / remedy; retired-hash-replacement (.1,.4)
- E3: **Q54** explain / scenario-fact / forward; repeatable-digest-length (.3)
- E4: **Q54** explain / policy-clause / consequence; deprecated-digest-collision-weakness (.4)
- E5: **Q31** compare / scenario-fact / inverse; collision-risk-conditions (.2,.3)
- Reading: Salted verification, replacing a retired hash, fixed repeatable digests, why collisions retire a digest, collision conditions. E2 Q21 and E4 Q54 share .4: choosing a replacement against explaining the weakness. **Distinct.**

**4.2.B** · 5 cells · Δ 2 · shared statements: none

- E1: **Q28** compare / scenario-fact / consequence; service-lockout-limits (.2)
- E2: **Q44** predict / log-line / consequence; reuse-across-accounts (.3)
- E3: **Q09** compare / log-line / forward; relative-risk-of-unchanged-factory-logins (.5)
- E4: **Q37** evaluate / event-sequence / forward; account-risk-across-a-confirmed-password-spray (.4)
- E5: **Q37** evaluate / message-body / consequence; password-only-rights (.1)
- Reading: Five different weaknesses: offline bypass of lockout, reuse, factory credentials, spraying, password-only access. Statements .6 and .7 are held for Section II on Exams 4 and 5. **Distinct.**

**4.2.C** · 3 cells · Δ 2 · shared statements: .1: E1 Q37, E5 Q15; .3: E1 Q37, E2 Q30

- E1: **Q37** evaluate / scenario-fact / remedy; pre-access-identity-checks-under-recall-and-copying-constraints (.1,.2,.3)
- E2: **Q30** compare / scenario-fact / forward; possession-and-biometric-pair (.3,.4,.6)
- E3: absent
- E4: absent
- E5: **Q15** predict / scenario-fact / consequence; changed-location-acceptance (.1,.5)
- Reading: Reserved in the cross-section list. E1 Q37 weighs order, recall and copying. E2 Q30 owns the two-kinds rule. E5 Q15 predicts a location-factor outcome. **Distinct.**

**4.2.D** · 5 cells · Δ 2 · shared statements: .2: E3 Q14, E5 Q41

- E1: **Q08** apply-rule / table-row / remedy; lockout-threshold (.5)
- E2: **Q24** choose / log-line / remedy; history-window-setting (.4)
- E3: **Q14** evaluate / config-setting / remedy; length-and-complexity-policy (.1,.2)
- E4: **Q21** predict / config-setting / consequence; predictable-replacements-under-mandatory-expiry (.3)
- E5: **Q41** document / scenario-fact / forward; minimum-length-compliance (.2)
- Reading: Lockout, history, length and complexity, expiry, minimum length. E3 Q14 and E5 Q41 share .2: evaluating a policy against recording compliance. **Distinct.**

**4.3.A** · 3 cells · Δ 2 · shared statements: none

- E1: absent
- E2: **Q18** classify / policy-clause / forward; peripheral-use-policy (.1)
- E3: **Q06** apply-rule / message-body / remedy; managed-installation-request (.3)
- E4: **Q55** document / policy-clause / remedy; password-policy-revision (.2)
- E5: absent
- Reading: Acceptable use, an installation request, a password policy revision. No statement is shared. **Distinct.**

**4.3.B** · 3 cells · Δ 2 · shared statements: .1: E1 Q54, E3 Q22; .2: E3 Q22, E4 Q29

- E1: **Q54** explain / scenario-fact / forward; removal-deletes-confirmed-malicious-file (.1)
- E2: absent
- E3: **Q22** choose / scenario-fact / remedy; known-malware-containment (.1,.2)
- E4: **Q29** infer / scenario-fact / inverse; matching-signature-evidence (.2)
- E5: absent
- Reading: Added row for E1 Q54 and E3 Q22, which share .1. E4 Q29 infers a signature match from evidence (inverse). **Distinct.**

**4.3.C** · 3 cells · Δ 2 · shared statements: .1: E4 Q40, E5 Q13; .2: E2 Q41, E4 Q40

- E1: absent
- E2: **Q41** choose / config-setting / remedy; os-and-application-updates (.2)
- E3: absent
- E4: **Q40** document / command-output / remedy; security-update-status (.1,.2)
- E5: **Q13** evaluate / log-line / consequence; update-coverage-gap (.1)
- Reading: E2 Q41 chooses updates from a rollout table. E4 Q40 records update status from output. E5 Q13 evaluates a coverage gap in a log. **Distinct.**

**4.3.D** · 3 cells · Δ 2 · shared statements: .4: E1 Q50, E5 Q50

- E1: **Q50** apply-rule / config-setting / remedy; unauthorized-transfer-filter (.3,.4)
- E2: absent
- E3: **Q39** document / table-row / forward; local-acl-placement-for-internal-traffic (.1,.2)
- E4: absent
- E5: **Q50** choose / table-row / remedy; service-specific-source-filter (.4)
- Reading: E1 Q50 filters an outbound transfer. E3 Q39 places a local ACL. E5 Q50 narrows a rule by port and protocol. Each is reserved against its form's Section II firewall part. **Distinct.**

**4.4.A** · 6 cells · Δ 2 · shared statements: .1: E1 Q03, E4 Q03; .6: E2 Q26, E5 Q40

- E1: **Q03** trace / event-sequence / inverse; prior-process-events (.1) · **Q48** locate / command-output / inverse; unexpected-service-entry (.4)
- E2: **Q26** infer / event-sequence / forward; elevated-access-trail (.3,.6)
- E3: **Q32** compare / crypto-parameter / forward; known-malware-digest (.5)
- E4: **Q03** apply-rule / log-line / forward; system-event-indicator (.1,.2)
- E5: **Q40** infer / log-line / inverse; expected-behavior-indicator (.6)
- Reading: E1 Q03 (earlier process event) and E1 Q48 (unexpected service) sit on one form and differ in two fields. E2 Q26 follows a privilege trail. E3 Q32 compares a known digest. E4 Q03 applies a system-log indicator. E5 Q40 separates expected behavior from an anomaly. **Distinct.**

**4.4.B** · 5 cells · Δ 2 · shared statements: .1: E2 Q52, E5 Q51; .2: E1 Q14, E4 Q11

- E1: **Q14** choose / scenario-fact / remedy; per-device-licence-coverage (.2)
- E2: **Q52** evaluate / scenario-fact / forward; detector-fit-under-cpu-and-memory-limits (.1)
- E3: **Q47** prioritize / table-row / remedy; sensitive-endpoint-pair (.3)
- E4: **Q11** compare / table-row / forward; central-alerting-budget (.2)
- E5: **Q51** justify / table-row / inverse; limited-local-capacity (.1)
- Reading: Per-device licence cost, CPU and memory fit, hybrid for a sensitive pair, central alerting cost, no local detector possible. Each shared statement is split by sentence, and form rows reserve the split. **Distinct.**

**4.4.C** · 6 cells · Δ 2 · shared statements: .1: E1 Q12, E3 Q01; .2: E2 Q12, E5 Q54; .3: E3 Q12, E4 Q22

- E1: **Q12** apply-rule / table-row / consequence; endpoint-scan-latency-against-alert-deadline (.1)
- E2: **Q12** explain / scenario-fact / consequence; late-interception-value (.2)
- E3: **Q01** evaluate / scenario-fact / forward; resource-contention (.1) · **Q12** predict / log-line / consequence; signature-evasion-gap (.3)
- E4: **Q22** infer / scenario-fact / inverse; low-false-alarm-profile (.3)
- E5: **Q54** prioritize / scenario-fact / remedy; preventable-loss-after-perimeter-bypass (.2)
- Reading: Added row for E2 Q12 and E5 Q54, which share .2. E1 Q12 (scan speed against a deadline) and E3 Q01 (host slowdown) share .1. E3 Q12 (evasion) and E4 Q22 (false alarms) share .3. Each pair takes one half of its statement, and a test pins the split. **Distinct.**

**4.4.D** · 6 cells · Δ 2 · shared statements: .2: E2 Q25, E4 Q53

- E1: **Q59** infer / log-line / forward; account-group-scope-of-rapid-attempt-alert (.3)
- E2: **Q25** locate / log-line / inverse; successful-login-outside-stated-hours (.2)
- E3: **Q25** evaluate / event-sequence / forward; single-account-failure-burst (.1)
- E4: **Q14** compare / event-sequence / inverse; default-login-burst (.4) · **Q53** explain / message-body / consequence; suspicious-origin-predating-reported-exposure (.2)
- E5: **Q32** justify / alert-detail / forward; limits-of-ai-all-clear-after-hash-exposure (.5)
- Reading: A spraying pattern in an AI alert, an off-hours success, a single-account burst, a default-credential burst, an origin that predates an exposure, the limit of logs for offline guessing. E2 Q25 and E4 Q53 share .2: time alone against place with sequence. **Distinct.**

**5.1.A** · 5 cells · Δ 2 · shared statements: .3: E1 Q51, E3 Q20, E5 Q06

- E1: **Q51** evaluate / log-line / consequence; shared-edit-disruption (.3)
- E2: **Q22** predict / scenario-fact / consequence; unencrypted-media-theft (.1)
- E3: **Q20** trace / permission-bits / consequence; unauthorized-edit-path (.3)
- E4: **Q13** explain / scenario-fact / forward; excessive-administrator-reach (.2)
- E5: **Q06** infer / log-line / forward; illicit-read-severity (.3)
- Reading: Added row for E1 Q51, E3 Q20 and E5 Q06, which share .3: disruption, the edit path, read exposure. E2 Q22 covers unencrypted media. E4 Q13 covers administrator rights. **Distinct.**

**5.1.B** · 5 cells · Δ 2 · shared statements: .2: E3 Q44, E5 Q19; .6: E2 Q09, E4 Q17

- E1: **Q46** trace / scenario-fact / consequence; excess-input-damage (.7,.8)
- E2: **Q09** infer / log-line / forward; persistent-script-effect (.5,.6)
- E3: **Q44** trace / policy-clause / forward; unchecked-input-boundary (.2)
- E4: **Q17** evaluate / event-sequence / consequence; repeated-viewer-exposure (.6)
- E5: **Q19** infer / message-body / inverse; input-trust-assumption (.1,.2)
- Reading: Reserved row for E2 Q09 and E4 Q17, which share .6. E3 Q44 and E5 Q19 share .2: a skipped type check on a path against evidence of client-side trust, each reserved in a form row. E1 Q46 covers buffer overflow. **Distinct.**

**5.1.C** · 5 cells · Δ 2 · shared statements: .1: E1 Q09, E4 Q23; .2: E1 Q09, E5 Q52

- E1: **Q09** evaluate / scenario-fact / forward; sensitive-record-loss (.1,.2)
- E2: **Q49** document / message-body / forward; restricted-data-risk (.3)
- E3: **Q05** apply-rule / scenario-fact / inverse; low-sensitivity-file-rating (.4)
- E4: **Q23** translate / table-row / forward; data-integrity-risk-record (.1)
- E5: **Q52** justify / scenario-fact / consequence; regulated-file-loss (.2)
- Reading: Reserved row for E1 Q09 and E5 Q52, which share .2: impact with likelihood fixed against likelihood with impact fixed. Moderate, low and an integrity record fill the other cells. **Distinct.**

**5.2.A** · 3 cells · Δ 2 · shared statements: none

- E1: **Q20** choose / scenario-fact / remedy; lifecycle-protection-pair (.2)
- E2: **Q48** explain / policy-clause / forward; handling-label-purpose (.3,.5)
- E3: absent
- E4: **Q20** classify / scenario-fact / forward; sensitive-record-class (.4)
- E5: absent
- Reading: Data states, tiers with labels, the PII class. No statement is shared. **Distinct.**

**5.2.B** · 2 cells · Δ 2 · shared statements: none

- E1: absent
- E2: **Q13** explain / scenario-fact / forward; key-management-policy (.1)
- E3: **Q16** classify / scenario-fact / inverse; web-protection-scope (.2)
- E4: absent
- E5: absent
- Reading: A cryptography policy against a web application security policy. **Distinct.**

**5.2.C** · 4 cells · Δ 2 · shared statements: none

- E1: **Q29** evaluate / scenario-fact / remedy; restricted-role-bundle (.2,.7)
- E2: absent
- E3: **Q41** apply-rule / table-row / forward; confidentiality-level-decision (.5,.6)
- E4: **Q43** infer / scenario-fact / forward; discretionary-owner-authority (.4)
- E5: **Q60** document / config-setting / forward; rule-based-operation-condition (.1,.3)
- Reading: Four different models or principles: role-based with least privilege, mandatory with Bell-LaPadula, discretionary, rule-based. **Distinct.**

**5.2.D** · 5 cells · Δ 2 · shared statements: .2: E1 Q07, E3 Q19; .3: E1 Q07, E3 Q19, E5 Q45

- E1: **Q07** infer / permission-bits / forward; effective-group-access (.2,.3)
- E2: **Q59** apply-rule / permission-bits / remedy; symbolic-execute-removal (.5,.7)
- E3: **Q19** predict / permission-bits / consequence; proposed-mode-outcome (.2,.3,.6)
- E4: **Q02** locate / permission-bits / inverse; extended-permission-indicator (.4)
- E5: **Q45** compare / command-output / inverse; authorized-writer-class (.1,.3)
- Reading: Reading group access, symbolic removal, a numeric outcome, the ACL plus sign, the authorized writer class. Each form's Write repair stays in Section II. **Distinct.**

**5.3.A** · 4 cells · Δ 2 · shared statements: none

- E1: **Q27** classify / scenario-fact / forward; ciphertext-state (.1)
- E2: **Q20** compare / scenario-fact / consequence; shared-key-search-effort (.3)
- E3: absent
- E4: **Q28** choose / scenario-fact / remedy; shared-secret-handling (.2,.4)
- E5: **Q23** explain / scenario-fact / inverse; chunk-processing-characteristic (.5)
- Reading: The ciphertext term, keyspace effort, shared-key handling, block against stream processing. No statement is shared. **Distinct.**

**5.3.B** · 5 cells · Δ 2 · shared statements: .4: E1 Q06, E4 Q59

- E1: **Q06** apply-rule / command-output / remedy; select-file-decryption-operation (.4)
- E2: **Q04** compare / crypto-parameter / forward; invariant-block-size (.2)
- E3: **Q59** explain / scenario-fact / forward; stored-file-aes (.1)
- E4: **Q59** trace / command-output / forward; password-consistency-across-file-operations (.4)
- E5: **Q42** locate / command-output / inverse; symmetric-tool-recognition (.3)
- Reading: Added row for E1 Q06 and E4 Q59, which share .4. Block size, AES uses and tool recognition (named-only, recognition) fill the other cells. **Distinct.**

**5.4.A** · 3 cells · Δ 2 · shared statements: .2: E1 Q36, E5 Q07

- E1: **Q36** explain / scenario-fact / forward; public-encryption-role (.2,.4)
- E2: **Q43** choose / scenario-fact / remedy; private-key-custody (.3)
- E3: absent
- E4: absent
- E5: **Q07** infer / scenario-fact / inverse; recipient-key-requirement (.1,.2)
- Reading: Reserved row for E1 Q36 and E5 Q07, which share .2. E2 Q43 covers private key custody. **Distinct.**

**5.4.B** · 4 cells · Δ 2 · shared statements: none

- E1: **Q55** calculate / scenario-fact / forward; binary-keyspace (.1)
- E2: absent
- E3: **Q57** evaluate / crypto-parameter / consequence; same-algorithm-strength (.3,.5)
- E4: **Q47** infer / scenario-fact / inverse; key-length-from-average-guesses (.2)
- E5: **Q04** predict / scenario-fact / consequence; hardware-speed-and-key-choice (.4)
- Reading: 2^n candidates, a same-algorithm comparison, the 2^(n-1) average inverted, hardware speed. No statement is shared. **Distinct.**

**5.4.C** · 3 cells · Δ 2 · shared statements: .3: E2 Q35, E4 Q07

- E1: absent
- E2: **Q35** locate / command-output / forward; public-export-artifact (.3)
- E3: **Q02** classify / scenario-fact / forward; asymmetric-family-recognition (.1)
- E4: **Q07** apply-rule / command-output / remedy; decryption-key-selection (.3)
- E5: absent
- Reading: E3 Q02 recognizes RSA and ECC (named-only). E2 Q35 and E4 Q07 share .3: locating the public export file against selecting the file that decrypts. **Distinct.**

**5.5.A** · 3 cells · Δ 2 · shared statements: .1: E2 Q38, E3 Q04, E5 Q20

- E1: absent
- E2: **Q38** evaluate / scenario-fact / consequence; vendor-accountability (.1,.2)
- E3: **Q04** choose / config-setting / remedy; protective-initial-settings (.1,.3)
- E4: absent
- E5: **Q20** evaluate / policy-clause / remedy; development-stage-safeguards (.1)
- Reading: Vendor accountability, secure defaults, safeguards during development. All cite .1; the deciding facet differs through the second statement or the stage. **Distinct.**

**5.5.B** · 4 cells · Δ 2 · shared statements: .2: E1 Q56, E3 Q43, E4 Q41, E5 Q57

- E1: **Q56** explain / scenario-fact / forward; data-entry-checks (.2)
- E2: absent
- E3: **Q43** evaluate / message-body / remedy; unsafe-character-filtering (.1,.2)
- E4: **Q41** predict / scenario-fact / consequence; rejected-untrusted-data (.2)
- E5: **Q57** apply-rule / config-setting / remedy; boundary-validation-change (.2)
- Reading: Reserved row for all four cells, which share .2: purpose, sanitizing, the consequence of rejection, placing the check. **Distinct.**

**5.6.A** · 5 cells · Δ 2 · shared statements: .1: E1 Q52, E4 Q18; .2: E2 Q45, E5 Q59

- E1: **Q52** locate / log-line / forward; audit-attribution (.1)
- E2: **Q45** explain / scenario-fact / forward; why-decoy-access-is-unusual (.2)
- E3: **Q37** infer / log-line / inverse; digest-inventory-signal (.3)
- E4: **Q18** trace / event-sequence / inverse; audit-sequence-for-submission (.1)
- E5: **Q59** predict / scenario-fact / consequence; which-file-event-triggers-decoy-alert (.2)
- Reading: Reserved row for E2 Q45 and E5 Q59, which share .2. E1 Q52 and E4 Q18 share .1: locating one attribution against tracing a sequence backwards. E3 Q37 uses a baseline digest. **Distinct.**

**5.6.B** · 5 cells · Δ 2 · shared statements: .1: E3 Q21, E5 Q55; .2: E4 Q12, E5 Q55; .3: E1 Q58, E2 Q50

- E1: **Q58** apply-rule / scenario-fact / remedy; monitoring-gaps-across-regulated-data-classes (.3)
- E2: **Q50** choose / policy-clause / remedy; classification-led-monitoring (.3)
- E3: **Q21** evaluate / command-output / remedy; transfer-monitoring-across-staff-file-owners (.1)
- E4: **Q12** compare / scenario-fact / forward; closer-monitoring-for-critical-data (.2)
- E5: **Q55** justify / scenario-fact / inverse; affordable-integrity-monitoring (.1,.2)
- Reading: E1 Q58 and E2 Q50 share .3 and are reserved in the cross-section list. E3 Q21 and E5 Q55 share .1: coverage under a cost cap against justifying a cheap check. E4 Q12 uses criticality with costs equal. **Distinct.**

**5.6.C** · 5 cells · Δ 2 · shared statements: .1: E2 Q58, E4 Q05; .2: E2 Q58, E3 Q45, E5 Q44

- E1: **Q53** predict / alert-detail / consequence; unchanged-copy-blind-spot (.3)
- E2: **Q58** compare / log-line / forward; live-and-late-alerts (.1,.2)
- E3: **Q45** explain / message-body / consequence; immediate-review-benefit (.2)
- E4: **Q05** infer / log-line / inverse; decoy-notification-timing (.1)
- E5: **Q44** evaluate / command-output / forward; retrospective-review-limit (.2)
- Reading: Two reserved rows: E2 Q58 with E4 Q05 (share .1) and E3 Q45 with E5 Q44 (share .2). E1 Q53 alone tests the unchanged-copy blind spot. **Distinct.**

**5.6.D** · 5 cells · Δ 2 · shared statements: .1: E1 Q60, E5 Q43; .2: E3 Q38, E4 Q57; .3: E1 Q60, E2 Q46, E5 Q43

- E1: **Q60** compare / command-output / forward; baseline-digest-mismatch (.1,.3)
- E2: **Q46** locate / table-row / forward; modified-release-file (.3)
- E3: **Q38** locate / command-output / inverse; zsh-sha256-option (.2)
- E4: **Q57** choose / command-output / remedy; matching-digest-utility (.2)
- E5: **Q43** trace / crypto-parameter / forward; change-window-between-last-match-and-first-mismatch (.1,.3)
- Reading: Reserved row for E1 Q60, E2 Q46 and E3 Q37. E3 Q38 and E4 Q57 share .2: the Zsh option against a utility for another shell. E5 Q43 traces a change window. **Distinct.**

**5.6.E** · 5 cells · Δ 2 · shared statements: .3: E1 Q04, E5 Q29

- E1: **Q04** locate / log-line / forward; excessive-request-length (.3)
- E2: **Q29** trace / event-sequence / forward; suspicious-query-field (.1)
- E3: **Q17** compare / log-line / inverse; abnormal-path-evidence (.4)
- E4: **Q16** infer / alert-detail / forward; client-script-alert (.2)
- E5: **Q29** evaluate / alert-detail / inverse; request-size-outliers (.3)
- Reading: Reserved row for E1 Q04 and E5 Q29, which share .3. SQL markers, script tags behind an AI alert and a traversal path fill the other cells. **Distinct.**

## 8. Interchangeable decisions within a form and across sections

For each form I listed every Section I slot whose LO also appears in that form's Section II plan and compared the deciding evidence.

| Form | Section II LOs | Section I slots on those LOs | Result |
|---|---|---|---|
| 1 | 1.2.B, 4.2.C, 4.2.D, 4.3.B, 4.3.D, 4.4.A, 4.4.D, 5.2.D, 5.6.B | Q03 (4.4.A), Q07 (5.2.D), Q08 (4.2.D), Q37 (4.2.C), Q48 (4.4.A), Q50 (4.3.D), Q54 (4.3.B), Q58 (5.6.B), Q59 (4.4.D) | each separated; see the notes in section 12 |
| 2 | 3.2.A, 3.2.B, 3.3.A, 3.3.B, 3.5.E, 4.2.B, 4.2.C, 4.3.D, 4.4.D, 5.2.C, 5.2.D | Q08 (3.3.A), Q16 (3.5.E), Q25 (4.4.D), Q27 (3.2.B), Q30 (4.2.C), Q32 (3.2.A), Q44 (4.2.B), Q59 (5.2.D) | each separated; see the notes in section 12 |
| 3 | 4.2.B, 4.3.A, 4.3.B, 4.3.D, 4.4.A, 4.4.D, 5.2.D | Q06 (4.3.A), Q09 (4.2.B), Q19 (5.2.D), Q22 (4.3.B), Q25 (4.4.D), Q32 (4.4.A), Q39 (4.3.D) | each separated; see the notes in section 12 |
| 4 | 3.5.E, 4.2.A, 4.2.B, 4.2.D, 4.3.D, 4.4.D, 5.2.C, 5.2.D, 5.4.A | Q02 (5.2.D), Q14 (4.4.D), Q21 (4.2.D), Q37 (4.2.B), Q39 (3.5.E), Q43 (5.2.C), Q53 (4.4.D), Q54 (4.2.A) | each separated; see the notes in section 12 |
| 5 | 4.2.A, 4.2.B, 4.2.D, 4.3.D, 4.4.D, 5.2.C, 5.2.D, 5.5.B, 5.6.A, 5.6.C, 5.6.E | Q29 (5.6.E), Q31 (4.2.A), Q32 (4.4.D), Q37 (4.2.B), Q41 (4.2.D), Q44 (5.6.C), Q45 (5.2.D), Q50 (4.3.D), Q57 (5.5.B), Q59 (5.6.A), Q60 (5.2.C) | each separated; see the notes in section 12 |

Statement-level protection, confirmed from the plans and pinned by `test_mcq_key_bases_leave_frq_decisions_open`: no form cites its own Section II password statement as a Section I key basis (1.2.B.2, 4.2.B.5, 4.2.B.4, 4.2.B.6, 4.2.B.7 for Exams 1 to 5), and the seven further statement and criterion pairs listed in that test stay apart.

Related slots on one form that I examined and accept:

| Form | Slots | Why they differ |
|---|---|---|
| 1 | Q08, Q28 | Reserved. Threshold from a table row against residual risk when offline trials bypass lockout. |
| 1 | Q24, Q25, Q26 | Reserved in detail. Zone and limit of inference, loss of access in a separate event, model cutoff against verified outcomes. |
| 1 | Q32, Q33, Q34 | One boundary table. An unfiltered route, a verdict for one outbound service, an inbound exception to add. Rule order is immaterial. |
| 1 | Q40, Q41, Q43 | One brief. A rating, a choice of two controls, the barrier that survives a bypass. |
| 1 | Q53, Q60 | Blind spot of a digest check against a digest comparison across a rename. |
| 2 | Q01, Q54 | Reserved and pinned. Placing a final deny against the effect of an added deny behind an earlier permit. |
| 2 | Q16, Q32, Q33 | Flooding detected in traffic, a port-security record under policy, the risk of an exposed switch port. Three statements. |
| 2 | Q36, Q47, Q52 and Q12, Q58 | Reserved row. Q12 (value of a late stop at the device) and Q58 (live against retrospective alerts) use different statements. |
| 2 | Q39, Q41 | One rollout table. An exploitation route against the update to choose. |
| 3 | Q01, Q07, Q21, Q47, Q56 | Reserved row for the first four. Q56 decides on cost alone. |
| 3 | Q15, Q39 | Section 4. |
| 3 | Q19, Q20, Q21 | One listing. A proposed mode outcome, the class that allowed an edit, monitoring coverage under a cost limit. |
| 3 | Q27, Q28, Q29 | Advisory A1 for Q27 and Q28. Q29 infers the pretext. |
| 3 | Q32, Q37, Q38, Q54 | Reserved row. |
| 3 | Q43, Q44 | Reserved row and pinned. |
| 4 | Q06, Q10, Q11, Q12, Q22 and Q52 | Reserved row. Q52 chooses a cutoff from alert counts; Q22 infers a detection type from its false-alarm profile. |
| 4 | Q16, Q17, Q18 | Reserved. Attack markers, consequences for repeat viewers, an audit sequence traced backwards. |
| 4 | Q21, Q54, Q55 | Reserved. Expiry, why collisions retire a digest, a custody revision without length, expiry or salting. |
| 4 | Q13, Q43 | Administrator reach as a weakness against discretionary owner authority as a model. |
| 5 | Q03, Q09, Q26 | Advisory A2. |
| 5 | Q10, Q34 | Reserved and pinned. |
| 5 | Q14, Q51, Q54, Q55 | Reserved row for the first three. Q55 justifies a cheap integrity check. |
| 5 | Q18, Q19, Q20, Q57 | Reserved. A code suggestion against an unmet requirement, evidence of client-side trust, development-stage safeguards, placing a check. |
| 5 | Q35, Q36, Q37 | One report. Credentials lost at a counterfeit page, a remedy pairing, what a stolen password alone allows. |
| 5 | Q06, Q52 | Severity of an illicit read from a log against likelihood with impact held high. |

## 9. Higher-order coverage by topic

Demand is the editorial tag beside each slot number. Higher-order means application or judgment.

| Topic | Slots | Rec / app / jud | Easy / med / hard | Skill categories | Higher-order slots on E1–E5 |
|---|---|---|---|---|---|
| 1.1 Understanding Social Engineering | 6 | 5 / 1 / 0 | 4 / 2 / 0 | 1: 6 | 0 / 0 / 0 / 0 / 1 |
| 1.2 Suspicious Website Logins | 7 | 3 / 2 / 2 | 1 / 5 / 1 | 1: 4, 2: 3 | 1 / 1 / 1 / 0 / 1 |
| 1.3 Best Practices for Public Networks | 6 | 5 / 0 / 1 | 3 / 3 / 0 | 1: 4, 2: 2 | 0 / 0 / 0 / 1 / 0 |
| 1.4 AI-Based Cybersecurity Attacks | 6 | 4 / 1 / 1 | 2 / 4 / 0 | 1: 3, 2: 3 | 1 / 0 / 0 / 1 / 0 |
| 1.5 Leveraging AI in Cyber Defense | 6 | 2 / 0 / 4 | 2 / 3 / 1 | 2: 2, 3: 4 | 1 / 1 / 0 / 1 / 1 |
| 2.1 Cyber Foundations | 19 | 9 / 6 / 4 | 7 / 9 / 3 | 1: 13, 2: 5, 3: 1 | 2 / 3 / 2 / 1 / 2 |
| 2.2 Physical Vulnerabilities and Attacks | 12 | 2 / 5 / 5 | 4 / 4 / 4 | 1: 12 | 2 / 2 / 1 / 3 / 2 |
| 2.3 Protecting Physical Spaces | 7 | 3 / 0 / 4 | 3 / 3 / 1 | 2: 7 | 1 / 1 / 0 / 1 / 1 |
| 2.4 Detecting Physical Attacks | 12 | 3 / 6 / 3 | 5 / 4 / 3 | 3: 12 | 2 / 2 / 1 / 2 / 2 |
| 3.1 Network Vulnerabilities and Attacks | 15 | 3 / 7 / 5 | 1 / 8 / 6 | 1: 15 | 2 / 3 / 3 / 2 / 2 |
| 3.2 Protecting Networks: Managerial Controls and Wireless Security | 7 | 4 / 1 / 2 | 4 / 3 / 0 | 2: 7 | 0 / 2 / 1 / 0 / 0 |
| 3.3 Protecting Networks: Segmentation | 9 | 5 / 2 / 2 | 4 / 4 / 1 | 2: 9 | 1 / 0 / 1 / 1 / 1 |
| 3.4 Protecting Networks: Firewalls | 13 | 2 / 6 / 5 | 2 / 3 / 8 | 2: 13 | 2 / 3 / 2 / 2 / 2 |
| 3.5 Detecting Network Attacks | 25 | 8 / 8 / 9 | 5 / 12 / 8 | 3: 25 | 3 / 2 / 5 / 4 / 3 |
| 4.1 Device Vulnerabilities and Attacks | 17 | 8 / 4 / 5 | 5 / 8 / 4 | 1: 17 | 1 / 2 / 2 / 1 / 3 |
| 4.2 Authentication | 18 | 5 / 4 / 9 | 2 / 13 / 3 | 1: 6, 2: 12 | 4 / 4 / 2 / 2 / 1 |
| 4.3 Protecting Devices | 12 | 4 / 3 / 5 | 4 / 4 / 4 | 2: 12 | 1 / 1 / 2 / 2 / 2 |
| 4.4 Detecting Attacks on Devices | 23 | 2 / 12 / 9 | 2 / 12 / 9 | 3: 23 | 5 / 3 / 5 / 4 / 4 |
| 5.1 Application and Data Vulnerabilities and Attacks | 15 | 2 / 6 / 7 | 1 / 7 / 7 | 1: 15 | 2 / 3 / 3 / 2 / 3 |
| 5.2 Protecting Applications and Data: Managerial Controls and Access Controls | 14 | 5 / 7 / 2 | 4 / 8 / 2 | 2: 14 | 3 / 1 / 2 / 1 / 2 |
| 5.3 Protecting Stored Data with Cryptography | 9 | 7 / 1 / 1 | 3 / 6 / 0 | 2: 9 | 0 / 0 / 0 / 2 / 0 |
| 5.4 Asymmetric Cryptography | 10 | 4 / 4 / 2 | 3 / 7 / 0 | 2: 10 | 1 / 1 / 1 / 2 / 1 |
| 5.5 Protecting Applications | 7 | 2 / 1 / 4 | 1 / 3 / 3 | 2: 7 | 0 / 1 / 2 / 0 / 2 |
| 5.6 Detecting Attacks on Data and Applications | 25 | 3 / 13 / 9 | 3 / 15 / 7 | 3: 25 | 5 / 4 / 4 / 5 / 4 |

By unit and form (recognition / application / judgment, then hard count):

| Unit | E1 | E2 | E3 | E4 | E5 |
|---|---|---|---|---|---|
| 1 | 3 / 2 / 1, hard 1 | 4 / 1 / 1, hard 0 | 5 / 0 / 1, hard 1 | 4 / 0 / 3, hard 0 | 3 / 1 / 2, hard 0 |
| 2 | 3 / 4 / 3, hard 3 | 2 / 4 / 4, hard 2 | 6 / 2 / 2, hard 2 | 3 / 2 / 5, hard 3 | 3 / 5 / 2, hard 1 |
| 3 | 6 / 3 / 5, hard 4 | 4 / 4 / 6, hard 5 | 2 / 8 / 4, hard 5 | 4 / 5 / 4, hard 5 | 6 / 4 / 4, hard 4 |
| 4 | 3 / 6 / 5, hard 3 | 4 / 5 / 5, hard 3 | 3 / 4 / 7, hard 3 | 5 / 4 / 5, hard 5 | 4 / 4 / 6, hard 6 |
| 5 | 5 / 5 / 6, hard 4 | 6 / 6 / 4, hard 4 | 4 / 6 / 6, hard 4 | 4 / 9 / 3, hard 2 | 4 / 6 / 6, hard 5 |

Reading:

- No topic is recognition-only across the batch. Every unit has application and judgment work on every form, except that Unit 1 has no application slot on Exams 3 and 4 (it has judgment there).
- The thinnest topics are 1.1 (5 / 1 / 0, no judgment, no hard), 1.3 (5 / 0 / 1) and 5.3 (7 / 1 / 1, higher-order work on Exam 4 only). Their LOs ask students to recognize, explain or describe, and several of their statements are named-only, which the scope boundaries hold at recognition. I do not read this as starvation.
- 14 LOs are recognition-only in Section I: 1.1.A, 1.1.B, 1.2.B, 1.3.A, 1.3.B, 1.4.A, 2.1.A, 2.1.B, 2.1.F, 2.3.A, 4.1.A, 4.3.B, 5.2.B, 5.4.A. Each has a recognize, identify, classify or explain verb. Section II adds higher-order work on 4.3.B (Exams 1 and 3) and 5.4.A (Exam 4).
- The judgment-heavy rows are where the framework asks for ratings and choices: 2.2.C, 3.1.C, 4.1.D, 5.1.C (risk ratings), 3.5.C, 4.4.B, 5.6.B (choosing detection), 4.2.B and 1.5.A.
- Hard slots concentrate in 3.4 (8 of 13), 3.1, 3.5, 4.4, 5.1 and 5.6. Topics 1.1, 1.3, 1.4, 3.2, 5.3 and 5.4 have none. Unit 1 has no hard slot on Exams 2, 4 and 5. That fits an introductory unit and breaks no rule.

## 10. AI support

| Form | Slot | LO | Skill | Demand | Difficulty | Exhibit | Set | Concept |
|---|---|---|---|---|---|---|---|---|
| 1 | Q21 | 4.1.D | 1.D | judgment | medium | config-table | — | remote-device-risk |
| 1 | Q26 | 3.5.B | 3.C | judgment | hard | log | s02 | model-cutoff-misses |
| 1 | Q39 | 1.5.A | 2.C | judgment | hard | config-table | — | proposed-access-restriction |
| 1 | Q59 | 4.4.D | 3.D | application | medium | log | — | account-group-scope-of-rapid-attempt-alert |
| 2 | Q31 | 1.5.A | 3.C | judgment | medium | message-document | s03 | unreviewed-detection-rule |
| 2 | Q33 | 3.1.B | 1.C | judgment | hard | message-document | s03 | exposed-switch-risk |
| 2 | Q56 | 3.5.B | 3.A | recognition | medium | log | — | high-volume-event-sorting |
| 3 | Q23 | 3.5.B | 3.A | application | medium | log | — | maliciousness-probability |
| 3 | Q42 | 1.5.B | 3.A | recognition | easy | message-document | s04 | rapid-event-labeling |
| 3 | Q43 | 5.5.B | 2.C | judgment | hard | message-document | s04 | unsafe-character-filtering |
| 3 | Q45 | 5.6.C | 3.C | judgment | medium | message-document | s04 | immediate-review-benefit |
| 4 | Q01 | 1.5.B | 3.C | judgment | medium | log | — | automatic-response-delay |
| 4 | Q16 | 5.6.E | 3.D | application | medium | log | s01 | client-script-alert |
| 4 | Q30 | 3.1.C | 1.D | judgment | hard | log | — | service-interruption-risk |
| 4 | Q52 | 3.5.B | 3.C | judgment | medium | log | — | lowered-alarm-threshold |
| 5 | Q18 | 1.5.A | 2.C | judgment | medium | message-document | s01 | code-review-accountability |
| 5 | Q27 | 3.5.E | 3.D | application | medium | log | s02 | unusual-internal-scan |
| 5 | Q32 | 4.4.D | 3.D | application | hard | log | — | limits-of-ai-all-clear-after-hash-exposure |
| 5 | Q58 | 3.5.B | 3.A | recognition | easy | log | — | model-score-interpretation |

- 19 AI output reviews: 4 / 3 / 4 / 4 / 4. All carry an exhibit, so each counts under the rule.
- All three 1.5.A slots are AI reviews, and 3.5.B carries one on every form. Topic 1.4 slots are not tagged, which matches the rule that an AI topic alone earns no tag.
- By skill: 1.C × 1, 1.D × 2, 2.C × 3, 3.A × 4, 3.C × 5, 3.D × 4. Skills 1.C, 1.D, 2.C and 3.D, whose wording includes AI support, are all represented. 1.A and 2.D are not; no rule asks for that.
- Positions vary by form (first AI slot at Q21, Q31, Q23, Q01, Q18).
- Concentration: Exam 2 has two of three in set s03, and Exam 3 has three of four in set s04 (advisories A7 and A4). Plausible, and inside the rule.

## 11. Item sets

| Form | Set | Positions | Exhibit | Cluster | Units | Members (skill, difficulty, key, demand) |
|---|---|---|---|---|---|---|
| 1 | s01 | 15–17 | message-document | A3.10 | 1, 2 | Q15 1.B E B rec; Q16 1.A E A rec; Q17 2.A M D app |
| 1 | s02 | 24–26 | log | A3.11 | 1, 3 | Q24 3.D M D app; Q25 1.A M C rec; Q26 3.C H D jud |
| 1 | s03 | 32–34 | config-table | A3.11 | 3 | Q32 1.B M A app; Q33 2.C M B app; Q34 2.D H C jud |
| 1 | s04 | 40–43 | message-document | A3.10 | 2 | Q40 1.D H C jud; Q41 2.B M A jud; Q42 3.A E A rec; Q43 2.C H D app |
| 1 | s05 | 51–53 | log | A3.11 | 5 | Q51 1.C H C jud; Q52 3.A E D app; Q53 3.C M B jud |
| 2 | s01 | 17–19 | message-document | A3.10 | 2, 4 | Q17 1.A E D rec; Q18 2.A E D rec; Q19 1.B M A app |
| 2 | s02 | 23–26 | log | A3.11 | 1, 4 | Q23 1.A M B app; Q24 2.D M B app; Q25 3.D E C app; Q26 3.A H B app |
| 2 | s03 | 31–33 | message-document | A3.10 | 1, 3 | Q31 3.C M C jud; Q32 2.D M A app; Q33 1.C H D jud |
| 2 | s04 | 39–41 | config-table | A3.11 | 4 | Q39 1.B M D app; Q40 1.D H C jud; Q41 2.B M D jud |
| 2 | s05 | 48–50 | message-document | A3.10 | 5 | Q48 2.A M A rec; Q49 1.D H D app; Q50 3.B H D jud |
| 3 | s01 | 19–21 | command-output | A3.11 | 5 | Q19 2.D M C app; Q20 1.B H B app; Q21 3.B M C jud |
| 3 | s02 | 27–29 | message-document | A3.10 | 1, 2 | Q27 1.C M C rec; Q28 2.C H B jud; Q29 1.A E A rec |
| 3 | s03 | 34–36 | log | A3.11 | 2 | Q34 3.D H C app; Q35 1.A E B rec; Q36 2.A E B rec |
| 3 | s04 | 42–45 | message-document | A3.10 | 1, 5 | Q42 3.A E D rec; Q43 2.C H C jud; Q44 1.B M C app; Q45 3.C M A jud |
| 3 | s05 | 50–52 | config-table | A3.11 | 3 | Q50 2.D M B jud; Q51 3.D M B app; Q52 1.D H D app |
| 4 | s01 | 16–18 | log | A3.11 | 5 | Q16 3.D M A app; Q17 1.C H B jud; Q18 3.A H D app |
| 4 | s02 | 25–27 | message-document | A3.10 | 1, 2 | Q25 2.B M A jud; Q26 1.A M D rec; Q27 1.A E B rec |
| 4 | s03 | 33–36 | config-table | A3.11 | 2 | Q33 1.C H D jud; Q34 2.B M A jud; Q35 2.A M A rec; Q36 3.B H D jud |
| 4 | s04 | 44–46 | message-document | A3.10 | 1, 3 | Q44 1.A E A rec; Q45 2.B M D jud; Q46 1.B M D app |
| 4 | s05 | 53–55 | message-document | A3.10 | 4 | Q53 3.D H D app; Q54 2.A M B rec; Q55 2.D H A jud |
| 5 | s01 | 18–20 | message-document | A3.10 | 1, 5 | Q18 2.C M B jud; Q19 1.B M D app; Q20 2.B H C jud |
| 5 | s02 | 26–28 | log | A3.11 | 3 | Q26 1.B M C app; Q27 3.D M D app; Q28 3.B M C jud |
| 5 | s03 | 35–38 | message-document | A3.10 | 1, 2, 4 | Q35 1.B M D app; Q36 2.B M C jud; Q37 1.C H A jud; Q38 1.A E A rec |
| 5 | s04 | 43–45 | command-output | A3.11 | 5 | Q43 3.D H D app; Q44 3.C M A jud; Q45 2.C M B app |
| 5 | s05 | 49–51 | config-table | A3.11 | 4 | Q49 1.A E C rec; Q50 2.D H A jud; Q51 3.B M A jud |

- Five sets per form, 16 slots in sets on each form, members consecutive, all between questions 15 and 55, no two forms with the same layout.
- Every form has a log set, a configuration or table set and a prose set. Exam 3 and Exam 5 each add a command-output set.
- Every set spans at least two skill categories, has one exhibit kind and one owning cluster, and mixes key letters.
- The positions in the README's shared-evidence table match the plan files for all 25 sets, and each subject label fits its exhibit kind.
- Four-member sets: E1 s04, E2 s02, E3 s04, E4 s03, E5 s03. The heaviest exhibit is E3 s04 (advisory A4).
- Set independence is a drafting duty under content rule 1.10 and drafter step 7. The README adds specific rows for the closest neighbours (E1 s02, E3 s04, E4 s01, E5 s01, E5 s04). Advisory A1 names the one close pair without a row.

## 11a. Difficulty by quarter

| Form | Hard positions | Hard by quarter | Easy by quarter | Rec / app / jud by quarter | Questions 1–8 |
|---|---|---|---|---|---|
| 1 | 9, 10, 12, 23, 26, 29, 34, 39, 40, 43, 45, 47, 50, 51, 58 | 3 / 3 / 5 / 4 | 2 / 5 / 4 / 5 | 7/6/2; 6/3/6; 4/4/7; 3/7/5 | MMMMMMMM |
| 2 | 9, 10, 15, 16, 26, 29, 33, 36, 40, 42, 49, 50, 52, 54 | 3 / 3 / 4 / 4 | 5 / 4 / 1 / 4 | 8/3/4; 3/9/3; 2/4/9; 7/4/4 | MEMMMMME |
| 3 | 9, 12, 15, 17, 20, 28, 31, 34, 39, 41, 43, 52, 55, 56, 58 | 3 / 3 / 5 / 4 | 4 / 5 / 4 / 3 | 4/3/8; 6/5/4; 5/8/2; 5/4/6 | MEMMMMME |
| 4 | 9, 10, 11, 14, 17, 18, 19, 30, 33, 36, 38, 39, 53, 55, 60 | 4 / 4 / 4 / 3 | 4 / 4 / 2 / 4 | 4/6/5; 6/3/6; 5/5/5; 5/6/4 | MEMEMMMM |
| 5 | 9, 11, 12, 14, 17, 20, 29, 30, 32, 37, 43, 47, 50, 52, 54, 57 | 4 / 4 / 3 / 5 | 4 / 3 / 4 / 4 | 5/5/5; 3/6/6; 6/6/3; 6/3/6 | EEEMEMMM |

- Every quarter on every form has 3 to 5 hard slots, and no hard slot falls in questions 1 to 8.
- The first hard slot is Q09 on all five forms. Exam 1 opens with eight medium slots and no easy one; allowed, and the planned time still fits.
- Exam 2's third quarter is the densest stretch in the batch (one easy slot, nine judgment slots). Its planned time is about 1,130 of 4,270 seconds, which is workable.
- Planned time is 4,255 to 4,300 seconds per form against 4,800 available, leaving about eight minutes.

## 12. Section II: all 70 criteria and the 50-minute window

### Exam 1: station-print-server (`press-elm`), split 2 / 2 / 3 / 3 / 4

Sources: S1 log (authentication-events); S2 table (release-policy-and-confirmed-incident-findings); S3 table (inbound-rule-order); S4 log (connection-decisions); S5 table (spool-file-modes); S6 log (file-activity-and-ransom-alerts).

Password evidence `tailored-dictionary-guessing` (1.2.B.2); second attack `ransomware`; firewall failure `shadowed-deny`; permission task `remove-other-write`.

| Criterion | Verb | Skill | LO | Sources | Task / evidence / direction | Concept | Reading |
|---|---|---|---|---|---|---|---|
| A(i) | Determine | 3.D | 1.2.B, 4.4.D | S1, S2 | classify / event-sequence / forward | tailored-dictionary-guessing | Names the variant from the S1 burst with the S2 finding. Exam 1 has no 1.2.B slot in Section I. |
| A(ii) | Identify | 3.D | 1.2.B, 4.4.D | S1, S2 | justify / incident-finding / inverse | target-specific-list-corroboration | Cites the S2 finding that the list was specific to the account holder. Scored apart from A(i): one names, one corroborates. |
| B(i) | Explain | 2.A | 4.2.D | S2 | explain / policy-clause / forward | temporary-lockout-purpose | Reserved against Q08 and Q28, which keep the effect of lockout on online guesses out of their keys. |
| B(ii) | Describe | 2.B | 4.2.C, 4.2.D | S1, S2 | choose / policy-clause / remedy | second-factor-and-throttling | Reserved against Q37, which omits factor independence and adding a factor. |
| C(i) | Identify | 2.C | 5.2.D | S5 | locate / permission-bits / forward | public-edit-exposure | Locates the others-write exposure in S5. Q07 reads group access only. |
| C(ii) | Explain | 2.C | 5.2.D | S2, S5 | predict / policy-clause / consequence | queue-integrity-after-restriction | Reserved (new row) against Q51, which assesses disruption in an edit log. |
| C(iii) | Write | 2.D | 5.2.D | S2, S5 | construct / permission-bits / remedy | remove-other-write | Write. Reserved (new row) against Q07. Sources S2 and S5 pinned by test. |
| D(i) | Determine | 2.C | 4.3.D | S3, S4 | apply-rule / config-setting / forward | shadowed-deny | First applicable rule against an observed connection. No Exam 1 slot cites a first-match statement. |
| D(ii) | Describe | 2.D | 4.3.D | S2, S3 | document / table-row / remedy | bound-the-general-allow | Reserved (new row) against Q50, which uses one rule or disjoint rules. |
| D(iii) | Explain | 2.C | 4.3.D | S2, S3, S4 | predict / log-line / consequence | retained-printer-access | Needs S2, S3 and S4 together. One of two three-source criteria in the batch. |
| E(i) | Identify | 3.D | 4.4.A | S6 | classify / alert-detail / forward | ransomware | Names the attack from S6 alerts. Q01 concerns a worm and Q03 a process trace. |
| E(ii) | Describe | 3.D | 4.4.A | S6 | trace / event-sequence / forward | mass-file-change-timeline | Reserved (new row) against Q03, which omits file-change volume and ransom alerts. |
| E(iii) | Determine | 3.B | 5.6.B | S2, S6 | prioritize / policy-clause / remedy | queue-integrity-monitor | Reserved against Q58. Statement 5.6.B.2 is not an Exam 1 key basis (test). |
| E(iv) | Explain | 2.A | 4.3.B | S6 | explain / alert-detail / remedy | containment-by-quarantine | Reserved against Q54: quarantine isolates a file that stays on the device. |

### Exam 2: orchard-sensor-gateway (`dew-hub`), split 2 / 2 / 3 / 3 / 4

Sources: S1 mixed (sensor-zone-map-with-numbered-access-requirements); S2 log (gateway-radio-diagnostics); S3 table (local-service-rules); S4 log (gateway-sign-ins); S5 table (confirmed-credential-exposure-report); S6 table (calibration-file-ownership).

Password evidence `credential-stuffing` (4.2.B.5); second attack `wireless-jamming`; firewall failure `overbroad-source-range`; permission task `numeric-calibration-mode`.

| Criterion | Verb | Skill | LO | Sources | Task / evidence / direction | Concept | Reading |
|---|---|---|---|---|---|---|---|
| A(i) | Identify | 3.D | 3.5.E | S2 | classify / event-sequence / forward | wireless-jamming | From S2 alone. The Exam 2 slot on 3.5.E (Q16) concerns MAC flooding. |
| A(ii) | Describe | 3.B | 3.5.E | S1, S2 | choose / diagram-element / inverse | interference-confirmation | Where and how to check for electromagnetic noise, from S1 with S2. |
| B(i) | Determine | 2.C | 4.3.D | S1, S3 | compare / table-row / forward | overbroad-source-range | Compares S1 requirements with S3 rules. Q01 and Q54 concern rule order, not source range. |
| B(ii) | Explain | 2.D | 4.3.D | S1, S3 | justify / config-setting / remedy | restrict-to-maintenance-range | Justifies the narrower range. No 4.3.D slot on Exam 2. |
| C(i) | Determine | 3.D | 4.4.D, 4.2.B | S4, S5 | compare / cross-source-match / forward | credential-stuffing | Reserved against Q44 and Q23: needs the S4 and S5 match. |
| C(ii) | Identify | 3.D | 4.4.D | S4 | locate / event-sequence / inverse | anomalous-session-origin | Reserved against Q25: unfamiliar origin in normal hours here, off-hours success there. |
| C(iii) | Explain | 2.A | 4.2.C | S4, S5 | explain / cross-source-match / remedy | independent-proof-of-possession | Reserved against Q30, which owns the two-kinds rule without passwords. |
| D(i) | Describe | 2.B | 3.2.B, 3.2.A | S1 | choose / policy-clause / remedy | wireless-policy-and-encryption | Wireless policy and encryption. Q27 (signal footprint) and Q32 (switch policy) use other statements. |
| D(ii) | Explain | 2.C | 3.3.B | S1 | predict / diagram-element / consequence | sensor-zone-isolation | No 3.3.B slot on Exam 2. |
| D(iii) | Identify | 2.A | 3.3.A | S1 | locate / diagram-element / forward | separated-control-segment | The answer is a location on the map. Q08 names the VLAN technique. |
| E(i) | Determine | 2.C | 5.2.D | S1, S6 | apply-rule / access-matrix / forward | technician-group-membership | Group membership from S1 duties and S6 ownership. |
| E(ii) | Identify | 2.A | 5.2.C | S1 | locate / policy-clause / forward | least-privilege-bound | No 5.2.C slot on Exam 2. |
| E(iii) | Write | 2.D | 5.2.D | S1, S6 | construct / policy-clause / remedy | numeric-calibration-mode | Write, numeric. Q59 removes execute in symbolic form; notation and change differ, fixed by the concept labels. |
| E(iv) | Describe | 2.C | 5.2.D | S1, S6 | infer / table-row / consequence | retained-owner-editing | What the owner keeps after the command. |

### Exam 3: animation-render-workstation (`cel-forge`), split 2 / 2 / 3 / 3 / 4

Sources: S1 table (approved-render-workflow); S2 table (script-listing); S3 log (installation-and-process-history); S4 log (login-results); S5 table (host-traffic-controls); S6 log (transfer-decisions).

Password evidence `password-spraying` (4.2.B.4); second attack `trojan`; firewall failure `reversed-filter-direction`; permission task `grant-owner-execute`.

| Criterion | Verb | Skill | LO | Sources | Task / evidence / direction | Concept | Reading |
|---|---|---|---|---|---|---|---|
| A(i) | Identify | 2.A | 4.3.A | S1 | locate / policy-clause / inverse | installation-approval-boundary | Reserved against Q06, which uses a message's request route. |
| A(ii) | Explain | 2.C | 4.3.A | S1, S3 | compare / event-sequence / consequence | unapproved-plugin-impact | Reserved against Q06. Needs S1 with S3. |
| B(i) | Determine | 3.D | 4.4.D, 4.2.B | S4 | infer / event-sequence / forward | password-spraying | Reserved against Q09 and E1 Q59. Q25 is a single-account burst. |
| B(ii) | Describe | 3.B | 4.4.A | S4 | choose / log-line / remedy | multi-account-activity-monitor | Monitoring across accounts (3.B). No Section I slot chooses this monitor. |
| C(i) | Determine | 3.D | 4.4.A | S1, S3 | classify / cross-source-match / forward | trojan | Needs S1 with S3. Q53 contrasts other malware types and Q32 uses a known digest. |
| C(ii) | Identify | 3.D | 4.4.A | S3 | locate / log-line / inverse | unexpected-background-process | Locates the unexpected process in S3. |
| C(iii) | Explain | 2.B | 4.3.A, 4.3.B | S1, S3 | explain / policy-clause / remedy | approval-plus-scanning | Reserved against Q22 and, in the new row, Q12 (approval controls omitted there). |
| D(i) | Determine | 2.C | 5.2.D | S1, S2 | justify / permission-bits / inverse | missing-script-right | The missing right is execute for the owner. Q20 concerns a class with excess write. |
| D(ii) | Write | 2.D | 5.2.D | S1, S2 | construct / cross-source-match / remedy | grant-owner-execute | Write. Reserved (new row) against Q19. Sources S1 and S2 pinned by test. |
| D(iii) | Describe | 2.C | 5.2.D | S2 | compare / permission-bits / consequence | unchanged-group-rights | What stays the same for the group. |
| E(i) | Identify | 2.C | 4.3.D | S5, S6 | trace / log-line / forward | reversed-filter-direction | Reserved (new row) against Q15, which now holds direction constant, and against Q39. |
| E(ii) | Explain | 2.A | 4.3.D | S1, S6 | explain / event-sequence / consequence | export-limiting-effect | Effect of the outbound limit on export. Not touched by Q15. |
| E(iii) | Describe | 2.D | 4.3.D | S1, S5 | document / config-setting / remedy | outbound-protocol-constraint | Q15 holds protocol constant (new row). |
| E(iv) | Determine | 2.C | 4.3.D | S1, S5, S6 | apply-rule / table-row / consequence | unaffected-render-traffic | Needs S1, S5 and S6. Q15 holds service and destination constant (new row). |

### Exam 4: field-survey-laptop (`cairn-kit`), split 3 / 4 / 2 / 2 / 3

Sources: S1 log (nearby-radio-scan); S2 table (approved-access-points); S3 table (key-file-listing-and-custody); S4 table (password-incident-findings); S5 log (client-firewall-events); S6 table (outbound-rules-and-required-services).

Password evidence `offline-dictionary-attack` (4.2.B.6); second attack `evil-twin`; firewall failure `incorrect-service-port`; permission task `owner-only-key-file`.

| Criterion | Verb | Skill | LO | Sources | Task / evidence / direction | Concept | Reading |
|---|---|---|---|---|---|---|---|
| A(i) | Determine | 3.D | 3.5.E | S1, S2 | compare / cross-source-match / forward | evil-twin | Reserved (new row) against Q45, which avoids duplicate names. |
| A(ii) | Identify | 3.D | 3.5.E | S1 | locate / event-sequence / inverse | persistent-impersonation-signal-across-scans | Two scan times, one name, different radio identifiers. Reserved against E3 Q51; pinned by test. |
| A(iii) | Describe | 3.B | 3.5.E | S1, S2 | choose / table-row / remedy | repeated-radio-surveys | Scheduled radio surveys (3.B). |
| B(i) | Determine | 3.D | 4.4.D, 4.2.B | S4 | infer / incident-finding / forward | offline-dictionary-attack | Reserved (new row) against Q08, which does not name the attack. Statement 4.2.B.6 is not an Exam 4 key basis. |
| B(ii) | Explain | 3.D | 4.4.D | S4 | justify / incident-finding / consequence | absence-of-login-attempts | Reserved against Q53. Statement 4.4.D.5 is not an Exam 4 key basis (test). |
| B(iii) | Describe | 2.B | 4.2.A, 4.2.D | S4 | prioritize / crypto-parameter / remedy | salt-and-length-controls | Reserved against Q54, Q55 and Q21. Statements 4.2.A.6 and 4.2.D.2 are not Exam 4 key bases (test). |
| B(iv) | Explain | 2.A | 4.2.A | S4 | explain / crypto-parameter / forward | stored-verifier-purpose | Why the verifier is stored. Statement 4.2.A.5 is not an Exam 4 key basis. |
| C(i) | Determine | 2.C | 5.2.D | S3 | compare / access-matrix / forward | excess-private-key-readers | Excess readers of the private key file. Q02 concerns the ACL plus sign. |
| C(ii) | Write | 2.D | 5.2.D | S3 | construct / access-matrix / remedy | owner-only-key-file | Write. Owner-only mode on the key file. |
| D(i) | Explain | 2.A | 5.4.A | S3 | explain / policy-clause / consequence | protected-recipient-secret | Reserved (new row) against Q07, which only selects the file that decrypts. |
| D(ii) | Describe | 2.D | 5.2.C | S3 | document / access-matrix / remedy | custody-review-record | Records a custody review. Q43 concerns discretionary owner authority. |
| E(i) | Identify | 2.C | 4.3.D | S5, S6 | locate / cross-source-match / forward | incorrect-service-port | Needs S5 with S6. Q38 fixes the service; no 4.3.D slot on Exam 4. |
| E(ii) | Describe | 2.D | 4.3.D | S6 | construct / table-row / remedy | approved-destination-service | States the corrected rule from S6. |
| E(iii) | Explain | 2.C | 4.3.D | S5, S6 | predict / table-row / consequence | unrelated-service-rejection | What the corrected rule still rejects. |

### Exam 5: stockroom-database-host (`tally-bay`), split 4 / 3 / 2 / 3 / 2

Sources: S1 table (local-inventory-application-policy); S2 log (application-validation-events); S3 table (verifier-incident-and-salt-comparison); S4 table (inventory-file-access-classes); S5 table (incoming-service-allow-list); S6 log (blocked-connections).

Password evidence `rainbow-table-attack` (4.2.B.7); second attack `sql-injection`; firewall failure `missing-allow-before-default-deny`; permission task `add-group-write`.

| Criterion | Verb | Skill | LO | Sources | Task / evidence / direction | Concept | Reading |
|---|---|---|---|---|---|---|---|
| A(i) | Determine | 3.D | 5.6.E | S2 | infer / log-line / forward | sql-injection | From S2. Statements 5.6.E.1 and 5.1.B.3 to .4 are not Exam 5 key bases. |
| A(ii) | Identify | 3.D | 5.6.E | S1, S2 | locate / cross-source-match / forward | non-data-query-markers | Markers in S2 against permitted operations in S1. |
| A(iii) | Describe | 3.B | 5.6.A, 5.6.C | S2 | choose / event-sequence / remedy | live-query-event-review | Reserved against Q44, which tests a scheduled digest review. |
| A(iv) | Explain | 2.B | 5.5.B, 5.2.C | S1, S2 | explain / policy-clause / remedy | input-check-and-restricted-role | Reserved against Q57 and Q19, which omit role permissions. |
| B(i) | Identify | 3.D | 4.4.D, 4.2.B | S3 | classify / crypto-parameter / forward | rainbow-table-attack | Reserved against Q32. Statement 4.2.B.7 is not an Exam 5 key basis. |
| B(ii) | Describe | 2.D | 4.2.D, 4.4.D | S3 | document / incident-finding / remedy | exposed-account-reset-policy | Statement 4.4.D.1 is not an Exam 5 key basis (test). |
| B(iii) | Explain | 2.A | 4.2.A | S3 | predict / incident-finding / consequence | distinct-salts-equal-passwords-different-digests | Reserved against E1 Q10. Q31 concerns collisions. |
| C(i) | Determine | 2.C | 4.3.D | S5, S6 | trace / cross-source-match / forward | missing-allow-before-default-deny | Reserved (new row) against Q30, which chooses between two matching rules. |
| C(ii) | Describe | 2.D | 4.3.D | S1, S5 | choose / cross-source-match / remedy | limited-stockroom-exception | Reserved against Q50, which narrows an existing rule. |
| D(i) | Determine | 2.C | 5.2.D | S1, S4 | evaluate / permission-bits / forward | stock-edit-access-gap | The group lacks write. Q45 holds group write constant. |
| D(ii) | Write | 2.D | 5.2.D | S1, S4 | apply-rule / access-matrix / remedy | add-group-write | Write. Reserved (new row) against Q45. Sources S1 and S4 pinned by test. |
| D(iii) | Explain | 2.C | 5.2.D | S1, S4 | justify / policy-clause / consequence | unchanged-outsider-access | What stays the same for others. |
| E(i) | Identify | 2.A | 5.2.C | S1 | classify / policy-clause / forward | inventory-role-assignment | Role assignment from S1. Q60 concerns rule-based control. |
| E(ii) | Explain | 2.C | 5.2.C | S1, S4 | compare / table-row / consequence | application-versus-file-authority | Application authority against file authority, S1 with S4. |

### Rules

| Rule | E1 | E2 | E3 | E4 | E5 | Result |
|---|---|---|---|---|---|---|
| Criteria | 14 | 14 | 14 | 14 | 14 | pass (14 each, 70) |
| Split A–E | 2/2/3/3/4 | 2/2/3/3/4 | 2/2/3/3/4 | 3/4/2/2/3 | 4/3/2/3/2 | pass (2/2/3/3/4 on 1–3, two other splits on 4–5, parts 2–4) |
| Sources | 6 | 6 | 6 | 6 | 6 | pass (5–6, every source cited) |
| All five verbs | yes | yes | yes | yes | yes | pass |
| Write criteria (command) | 1 | 1 | 1 | 1 | 1 | pass (one each, all `chmod`) |
| Criteria needing two or more sources | 9 | 8 | 9 | 4 | 8 | pass (at least one) |
| Skills | 2.A, 2.B, 2.C, 2.D, 3.B, 3.D | 2.A, 2.B, 2.C, 2.D, 3.B, 3.D | 2.A, 2.B, 2.C, 2.D, 3.B, 3.D | 2.A, 2.B, 2.C, 2.D, 3.B, 3.D | 2.A, 2.B, 2.C, 2.D, 3.B, 3.D | pass (categories 2 and 3 only) |

Device, password attack, password statement, second attack, firewall failure, permission task and host each take five different values across the batch. The mapping of source kinds to parts differs on every form and matches the README table. One subpart is one binary criterion on every form.

### Can each be answered in 50 minutes?

The README plans 8 minutes to read and mark sources, 35 minutes for 14 criteria and 7 minutes to review. I estimated writing time with my own weights (Identify 1.5, Determine 2.5, Explain 3, Describe 3, Write 2 minutes), which are an assumption, not a measurement.

| Form | Verb mix (I / Dt / E / Ds / W) | Multi-source criteria | Busiest source | Estimated writing | With 8 + 7 minutes |
|---|---|---|---|---|---|
| 1 | 3 / 3 / 4 / 3 / 1 | 9 | S2 (9 of 14) | 35.0 min | 50.0 min |
| 2 | 4 / 3 / 3 / 3 / 1 | 8 | S1 (10 of 14) | 33.5 min | 48.5 min |
| 3 | 3 / 4 / 3 / 3 / 1 | 9 | S1 (9 of 14) | 34.5 min | 49.5 min |
| 4 | 2 / 3 / 4 / 4 / 1 | 4 | S4 (4 of 14) | 36.5 min | 51.5 min |
| 5 | 3 / 3 / 4 / 3 / 1 | 8 | S1 (8 of 14) | 35.0 min | 50.0 min |

- All five land within about a minute and a half of the 50-minute window. I judge each answerable in the time, provided the sources stay short.
- Exams 1 and 3 are the tightest in practice: nine multi-source criteria each, one three-source criterion each (E1 D(iii), E3 E(iv)), and a hub source cited by nine criteria. A hub source lowers total reading but must be compact and well numbered.
- Exam 2's S1 is a mixed source (zone map with numbered requirements) cited by ten criteria across parts A, B, D and E. It is the single densest source in the batch.
- Exam 4 has the highest verb-weighted estimate and the lowest cross-source load (four multi-source criteria, parts B to D on one source each). The two effects offset.
- Exam 5's S6 serves one criterion, C(i). That is fine for a short log.
- The plan has no slack (advisory A5). The blueprint does not cap source rows; that is for drafting and timed solves, as the README says.

## 13. Cluster sizes

| Cluster | Topics or content | E1 | E2 | E3 | E4 | E5 | Total | Easy / med / hard |
|---|---|---|---|---|---|---|---|---|
| A3.1 | 1.1–1.5 | 3 | 4 | 3 | 3 | 3 | 16 | 9 / 6 / 1 |
| A3.2 | 2.1–2.1 | 1 | 3 | 3 | 2 | 3 | 12 | 2 / 8 / 2 |
| A3.3 | 2.2–2.4 | 4 | 5 | 3 | 3 | 6 | 21 | 9 / 8 / 4 |
| A3.4 | 3.1–3.3 | 5 | 4 | 5 | 5 | 5 | 24 | 9 / 10 / 5 |
| A3.5 | 3.4–3.5 | 4 | 8 | 6 | 7 | 6 | 31 | 7 / 10 / 14 |
| A3.6 | 4.1–4.2 | 7 | 5 | 6 | 5 | 6 | 29 | 6 / 18 / 5 |
| A3.7 | 4.3–4.4 | 7 | 2 | 8 | 6 | 4 | 27 | 4 / 14 / 9 |
| A3.8 | 5.1–5.3 | 7 | 6 | 4 | 7 | 5 | 29 | 8 / 16 / 5 |
| A3.9 | 5.4–5.6 | 6 | 7 | 6 | 6 | 6 | 31 | 6 / 20 / 5 |
| A3.10 | prose sets | 7 | 9 | 7 | 9 | 7 | 39 | 10 / 18 / 11 |
| A3.11 | technical sets | 9 | 7 | 9 | 7 | 9 | 41 | 5 / 22 / 14 |

- Eleven clusters own exactly 300 slots: 220 standalone slots in A3.1 to A3.9 and 80 set slots in A3.10 (12 sets) and A3.11 (13 sets). The largest is 41, under the cap of 45.
- Standalone clusters own contiguous topic ranges with no overlap. Every set belongs to one cluster, and no standalone slot sits in a set cluster.
- Workable. The two set clusters are the largest and need framework sections from all five units, since sets cross units. A3.5 carries the highest share of hard slots (14 of 31), mostly rule tables and detection trade-offs. A3.2 is the smallest (12) and has one slot on Exam 1.

## 14. Gate criteria this report can speak to

| Issue #24 criterion | Status from this review |
|---|---|
| Report names the commit reviewed | `c84e2d937d4873a8c7c33f5d3cfaf556aba4a372` |
| Report covers every LO row and says so | Yes: all 79 rows, section 7 |
| No open finding remains | No blocking finding from this review. The earlier Q15 objection is resolved. Eight advisories recorded, none requiring a change. |
| `apcy blueprint check` passes at the commit | Yes: `ok (5 blueprint(s))` |
| No drafting started | `apcy draft gate` reports no draft records in any of `exams/exam-1` to `exam-5`. Issue labels were not inspected. |
| Hash pins, tracker record, change procedure | Not assessed here; handled separately by the orchestrator. |

## Appendix A. All 300 slots

Columns: demand (rec, app, jud), difficulty (E, M, H), exhibit, set, AI, key, option order, statements cited, then task shape / evidence kind / direction and concept. An empty note means I read the slot against its LO row, its form and its form's Section II plan and have nothing to add.

### Exam 1

| Q | Dem | LO | Skill | Diff | Exhibit | Set | AI | Key | Order | Statements | Fingerprint | Concept | Cluster | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 | rec | 4.1.B | 1.B | M | log | — | — | C | free | .2 | trace / log-line / forward | self-propagating-malware | A3.6 |  |
| 02 | rec | 3.5.D | 3.C | M | stem-only | — | — | D | free | .3 | predict / scenario-fact / consequence | investigation-fatigue | A3.5 |  |
| 03 | app | 4.4.A | 3.A | M | log | — | — | B | free | .1 | trace / event-sequence / inverse | prior-process-events | A3.7 | Reserved (new row): earlier process event only. |
| 04 | app | 5.6.E | 3.D | M | log | — | — | C | free | .3 | locate / log-line / forward | excessive-request-length | A3.9 |  |
| 05 | rec | 1.2.C | 2.B | M | stem-only | — | — | D | free | .1 | choose / scenario-fact / remedy | unique-passphrase-storage | A3.1 |  |
| 06 | rec | 5.3.B | 2.D | M | command-output | — | — | D | free | .4 | apply-rule / command-output / remedy | select-file-decryption-operation | A3.8 |  |
| 07 | app | 5.2.D | 2.C | M | command-output | — | — | A | free | .2, .3 | infer / permission-bits / forward | effective-group-access | A3.8 | Reserved (new row): group access only; C(iii) owns the repair. |
| 08 | app | 4.2.D | 2.D | M | config-table | — | — | B | natural-numeric | .5 | apply-rule / table-row / remedy | lockout-threshold | A3.6 | Reserved against B(i). |
| 09 | jud | 5.1.C | 1.C | H | stem-only | — | — | D | free | .1, .2 | evaluate / scenario-fact / forward | sensitive-record-loss | A3.8 |  |
| 10 | app | 4.2.A | 2.C | H | command-output | — | — | B | free | .5, .6 | compare / crypto-parameter / consequence | salted-verification-outcomes | A3.6 | Reserved against E5 B(iii). |
| 11 | rec | 3.5.A | 3.A | M | log | — | — | D | free | .4 | explain / log-line / forward | multi-device-correlation | A3.5 |  |
| 12 | app | 4.4.C | 3.C | H | config-table | — | — | A | free | .1 | apply-rule / table-row / consequence | endpoint-scan-latency-against-alert-deadline | A3.7 | Reserved (form row). |
| 13 | rec | 3.4.A | 2.A | E | message-document | — | — | A | free | .3 | explain / message-body / forward | connection-state-awareness | A3.5 |  |
| 14 | jud | 4.4.B | 3.B | M | stem-only | — | — | D | free | .2 | choose / scenario-fact / remedy | per-device-licence-coverage | A3.7 | Reserved (form row). |
| 15 | rec | 1.1.B | 1.B | E | message-document | s01 | — | B | free | .2 | explain / message-body / forward | fear-driven-compliance | A3.10 | Set s01. See advisory A8. |
| 16 | rec | 2.1.A | 1.A | E | message-document | s01 | — | A | alpha | .3 | classify / message-body / forward | authority-claim | A3.10 | Set s01. See advisory A8. |
| 17 | app | 1.4.B | 2.A | M | message-document | s01 | — | D | free | .1 | apply-rule / policy-clause / remedy | shared-secret-check | A3.10 |  |
| 18 | rec | 2.2.A | 1.A | E | stem-only | — | — | B | alpha | .5 | classify / scenario-fact / forward | discarded-record-recovery | A3.3 |  |
| 19 | rec | 3.3.A | 2.A | E | figure | — | — | B | free | .1 | classify / diagram-element / forward | screened-subnet-role | A3.4 |  |
| 20 | jud | 5.2.A | 2.B | M | stem-only | — | — | D | free | .2 | choose / scenario-fact / remedy | lifecycle-protection-pair | A3.8 |  |
| 21 | jud | 4.1.D | 1.D | M | config-table | — | yes | B | free | .1, .3 | document / table-row / forward | remote-device-risk | A3.6 |  |
| 22 | rec | 3.1.A | 1.A | M | stem-only | — | — | C | free | .2 | infer / scenario-fact / forward | switch-table-saturation | A3.4 |  |
| 23 | jud | 2.4.B | 3.B | H | figure | — | — | A | free | .1 | choose / diagram-element / remedy | tamper-resistant-sightline | A3.3 |  |
| 24 | app | 3.5.E | 3.D | M | log | s02 | — | D | free | .2 | infer / log-line / forward | geographic-limits-of-radio-interference-evidence | A3.11 | Reserved (set s02). |
| 25 | rec | 1.3.B | 1.A | M | log | s02 | — | C | free | .2 | predict / log-line / consequence | jammed-wireless-availability | A3.11 | Reserved (set s02). |
| 26 | jud | 3.5.B | 3.C | H | log | s02 | yes | D | free | .3, .4 | evaluate / alert-detail / consequence | model-cutoff-misses | A3.11 | Reserved (set s02 and 3.5.B row). |
| 27 | rec | 5.3.A | 2.A | E | stem-only | — | — | A | alpha | .1 | classify / scenario-fact / forward | ciphertext-state | A3.8 |  |
| 28 | jud | 4.2.B | 1.C | M | stem-only | — | — | D | free | .2 | compare / scenario-fact / consequence | service-lockout-limits | A3.6 | Reserved against B(i). |
| 29 | jud | 5.2.C | 2.B | H | stem-only | — | — | C | free | .2, .7 | evaluate / scenario-fact / remedy | restricted-role-bundle | A3.8 |  |
| 30 | app | 1.2.A | 1.A | E | log | — | — | A | free | .2 | locate / log-line / inverse | atypical-login-cluster | A3.1 |  |
| 31 | jud | 3.1.C | 1.D | M | stem-only | — | — | C | free | .3, .6 | document / scenario-fact / forward | low-yield-network-exposure | A3.4 |  |
| 32 | app | 3.1.B | 1.B | M | config-table | s03 | — | A | free | .1 | trace / table-row / consequence | unfiltered-disruption-route | A3.11 |  |
| 33 | app | 3.4.B | 2.C | M | config-table | s03 | — | B | free | .1, .3 | apply-rule / table-row / forward | outbound-service-decision | A3.11 | Service and direction. Cites no first-match statement, which D(i) owns. |
| 34 | jud | 3.4.D | 2.D | H | config-table | s03 | — | C | free | .1, .2 | choose / config-setting / remedy | scoped-inbound-exception | A3.11 | Rule order immaterial (3.4.D row). |
| 35 | app | 2.4.C | 3.D | M | log | — | — | C | free | .3 | compare / log-line / forward | abnormal-door-dwell | A3.3 |  |
| 36 | rec | 5.4.A | 2.A | E | stem-only | — | — | B | free | .2, .4 | explain / scenario-fact / forward | public-encryption-role | A3.9 |  |
| 37 | jud | 4.2.C | 2.B | M | stem-only | — | — | C | free | .1, .2, .3 | evaluate / scenario-fact / remedy | pre-access-identity-checks-under-recall-and-copying-constraints | A3.6 | Reserved against B(ii). |
| 38 | rec | 3.2.B | 2.D | E | stem-only | — | — | A | free | .3 | apply-rule / scenario-fact / remedy | wireless-encryption-upgrade | A3.4 |  |
| 39 | jud | 1.5.A | 2.C | H | config-table | — | yes | C | free | .1 | evaluate / config-setting / remedy | proposed-access-restriction | A3.1 |  |
| 40 | jud | 2.2.C | 1.D | H | message-document | s04 | — | C | free | .1, .2 | document / message-body / forward | open-records-room-rating | A3.10 |  |
| 41 | jud | 2.3.B | 2.B | M | message-document | s04 | — | A | free | .3, .4 | choose / policy-clause / remedy | badge-and-cabinet-layers | A3.10 |  |
| 42 | rec | 2.4.A | 3.A | E | message-document | s04 | — | A | free | .2 | explain / message-body / inverse | guard-intervention-cue | A3.10 |  |
| 43 | app | 2.1.G | 2.C | H | message-document | s04 | — | D | free | .1, .3 | predict / policy-clause / consequence | surviving-access-barrier | A3.10 |  |
| 44 | rec | 4.1.A | 1.A | E | stem-only | — | — | A | alpha | .4 | classify / scenario-fact / forward | embedded-controller-exposure | A3.6 |  |
| 45 | jud | 3.5.C | 3.B | H | config-table | — | — | B | free | .2 | evaluate / table-row / remedy | clean-traffic-baseline | A3.5 |  |
| 46 | rec | 5.1.B | 1.B | M | stem-only | — | — | A | free | .7, .8 | trace / scenario-fact / consequence | excess-input-damage | A3.8 |  |
| 47 | jud | 3.3.B | 2.B | H | figure | — | — | B | free | .2, .3 | choose / diagram-element / remedy | isolation-and-zone-policy | A3.4 |  |
| 48 | app | 4.4.A | 3.A | E | command-output | — | — | D | free | .4 | locate / command-output / inverse | unexpected-service-entry | A3.7 |  |
| 49 | app | 2.2.B | 1.B | M | figure | — | — | A | free | .3 | trace / diagram-element / consequence | single-power-dependency | A3.3 |  |
| 50 | jud | 4.3.D | 2.D | H | config-table | — | — | B | free | .3, .4 | apply-rule / config-setting / remedy | unauthorized-transfer-filter | A3.7 | Reserved (new row): one rule or disjoint rules. |
| 51 | jud | 5.1.A | 1.C | H | log | s05 | — | C | free | .3 | evaluate / log-line / consequence | shared-edit-disruption | A3.11 | Reserved (new row): disruption in the edit log. |
| 52 | app | 5.6.A | 3.A | E | log | s05 | — | D | free | .1 | locate / log-line / forward | audit-attribution | A3.11 |  |
| 53 | jud | 5.6.C | 3.C | M | log | s05 | — | B | free | .3 | predict / alert-detail / consequence | unchanged-copy-blind-spot | A3.11 |  |
| 54 | rec | 4.3.B | 2.A | E | stem-only | — | — | B | free | .1 | explain / scenario-fact / forward | removal-deletes-confirmed-malicious-file | A3.7 | Reserved against E(iv). |
| 55 | app | 5.4.B | 2.C | E | stem-only | — | — | D | natural-numeric | .1 | calculate / scenario-fact / forward | binary-keyspace | A3.9 |  |
| 56 | rec | 5.5.B | 2.A | E | stem-only | — | — | C | free | .2 | explain / scenario-fact / forward | data-entry-checks | A3.9 |  |
| 57 | app | 2.1.D | 1.D | M | config-table | — | — | A | free | .3, .7 | document / table-row / forward | risk-register-completeness | A3.2 |  |
| 58 | jud | 5.6.B | 3.B | H | stem-only | — | — | C | free | .3 | apply-rule / scenario-fact / remedy | monitoring-gaps-across-regulated-data-classes | A3.9 | Reserved against E(iii). |
| 59 | app | 4.4.D | 3.D | M | log | — | yes | B | free | .3 | infer / log-line / forward | account-group-scope-of-rapid-attempt-alert | A3.7 | Reserved against E3 B(i). |
| 60 | app | 5.6.D | 3.D | M | command-output | — | — | C | free | .1, .3 | compare / command-output / forward | baseline-digest-mismatch | A3.9 |  |

### Exam 2

| Q | Dem | LO | Skill | Diff | Exhibit | Set | AI | Key | Order | Statements | Fingerprint | Concept | Cluster | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 | jud | 3.4.D | 2.D | M | config-table | — | — | A | free | .3 | apply-rule / table-row / remedy | explicit-final-denial | A3.5 | Reserved with Q54 (form row). |
| 02 | app | 3.1.A | 1.A | E | log | — | — | C | alpha | .3 | classify / log-line / forward | misdirected-name-record | A3.4 |  |
| 03 | rec | 1.2.B | 1.B | M | stem-only | — | — | A | free | .1 | explain / scenario-fact / forward | predictable-date-substitution | A3.1 |  |
| 04 | rec | 5.3.B | 2.A | M | config-table | — | — | A | free | .2 | compare / crypto-parameter / forward | invariant-block-size | A3.8 |  |
| 05 | rec | 1.4.A | 1.A | M | stem-only | — | — | C | free | .2 | predict / scenario-fact / consequence | fluent-message-trust | A3.1 |  |
| 06 | app | 2.4.C | 3.D | M | log | — | — | C | free | .2 | infer / alert-detail / forward | motion-alert-corroboration | A3.3 |  |
| 07 | jud | 2.1.D | 1.C | M | stem-only | — | — | B | free | .4 | compare / scenario-fact / forward | adversary-capability-weight | A3.2 |  |
| 08 | rec | 3.3.A | 2.A | E | stem-only | — | — | C | free | .3 | choose / scenario-fact / forward | virtual-lan-recognition | A3.4 |  |
| 09 | app | 5.1.B | 1.B | H | log | — | — | D | free | .5, .6 | infer / log-line / forward | persistent-script-effect | A3.8 |  |
| 10 | jud | 3.1.C | 1.D | H | config-table | — | — | A | free | .1, .4 | evaluate / table-row / forward | traffic-integrity-rating | A3.4 |  |
| 11 | rec | 3.5.A | 3.A | E | stem-only | — | — | D | free | .3 | explain / scenario-fact / consequence | inline-automatic-blocking | A3.5 |  |
| 12 | rec | 4.4.C | 3.C | M | stem-only | — | — | A | free | .2 | explain / scenario-fact / consequence | late-interception-value | A3.7 |  |
| 13 | rec | 5.2.B | 2.A | E | stem-only | — | — | B | free | .1 | explain / scenario-fact / forward | key-management-policy | A3.8 |  |
| 14 | rec | 1.1.A | 1.A | E | message-document | — | — | A | free | .1 | infer / message-body / forward | information-elicitation | A3.1 |  |
| 15 | jud | 2.3.B | 2.B | H | figure | — | — | C | free | .2, .5 | prioritize / diagram-element / remedy | perimeter-and-entry-barriers | A3.3 |  |
| 16 | app | 3.5.E | 3.D | H | log | — | — | B | free | .4 | trace / event-sequence / forward | switch-address-surge | A3.5 |  |
| 17 | rec | 2.1.B | 1.A | E | message-document | s01 | — | D | free | .3 | infer / message-body / forward | authorized-insider-status | A3.10 |  |
| 18 | rec | 4.3.A | 2.A | E | message-document | s01 | — | D | free | .1 | classify / policy-clause / forward | peripheral-use-policy | A3.10 |  |
| 19 | app | 2.2.B | 1.B | M | message-document | s01 | — | A | free | .4, .5 | explain / message-body / consequence | physical-copy-exposure | A3.10 |  |
| 20 | rec | 5.3.A | 2.C | M | stem-only | — | — | D | free | .3 | compare / scenario-fact / consequence | shared-key-search-effort | A3.8 |  |
| 21 | app | 4.2.A | 2.D | E | command-output | — | — | C | free | .1, .4 | choose / crypto-parameter / remedy | retired-hash-replacement | A3.6 |  |
| 22 | jud | 5.1.A | 1.C | M | stem-only | — | — | C | free | .1 | predict / scenario-fact / consequence | unencrypted-media-theft | A3.8 |  |
| 23 | app | 1.2.A | 1.A | M | log | s02 | — | B | free | .1, .2 | compare / event-sequence / inverse | guessing-warning-pattern | A3.11 | Reserved (1.2.A row). |
| 24 | app | 4.2.D | 2.D | M | log | s02 | — | B | natural-numeric | .4 | choose / log-line / remedy | history-window-setting | A3.11 |  |
| 25 | app | 4.4.D | 3.D | E | log | s02 | — | C | free | .2 | locate / log-line / inverse | successful-login-outside-stated-hours | A3.11 | Reserved against C(ii). |
| 26 | app | 4.4.A | 3.A | H | log | s02 | — | B | free | .3, .6 | infer / event-sequence / forward | elevated-access-trail | A3.11 |  |
| 27 | jud | 3.2.B | 2.D | M | figure | — | — | B | free | .2 | choose / diagram-element / remedy | signal-footprint-adjustment | A3.4 |  |
| 28 | app | 2.1.C | 1.B | M | log | — | — | A | free | .2, .3 | trace / log-line / forward | initial-foothold-sequence | A3.2 |  |
| 29 | app | 5.6.E | 3.D | H | log | — | — | A | free | .1 | trace / event-sequence / forward | suspicious-query-field | A3.9 |  |
| 30 | jud | 4.2.C | 2.B | M | stem-only | — | — | D | free | .3, .4, .6 | compare / scenario-fact / forward | possession-and-biometric-pair | A3.6 | Reserved against C(iii). |
| 31 | jud | 1.5.A | 3.C | M | message-document | s03 | yes | C | free | .3 | predict / message-body / consequence | unreviewed-detection-rule | A3.10 | Set s03. AI slot. |
| 32 | app | 3.2.A | 2.D | M | message-document | s03 | — | A | free | .2 | apply-rule / policy-clause / remedy | port-security-record | A3.10 |  |
| 33 | jud | 3.1.B | 1.C | H | message-document | s03 | yes | D | free | .3 | evaluate / message-body / consequence | exposed-switch-risk | A3.10 | Set s03. AI slot. |
| 34 | app | 2.2.C | 1.D | M | stem-only | — | — | C | free | .4 | apply-rule / scenario-fact / forward | unlikely-low-value-loss | A3.3 |  |
| 35 | app | 5.4.C | 2.D | M | command-output | — | — | B | free | .3 | locate / command-output / forward | public-export-artifact | A3.9 |  |
| 36 | jud | 3.5.D | 3.C | H | log | — | — | C | free | .4 | evaluate / log-line / consequence | service-loss-after-a-missed-attack | A3.5 | Reserved (form row). |
| 37 | jud | 2.4.B | 3.C | M | figure | — | — | A | free | .2 | evaluate / diagram-element / consequence | hallway-nuisance-alarms | A3.3 |  |
| 38 | jud | 5.5.A | 2.C | M | stem-only | — | — | B | free | .1, .2 | evaluate / scenario-fact / consequence | vendor-accountability | A3.9 |  |
| 39 | app | 4.1.C | 1.B | M | config-table | s04 | — | D | free | .1 | infer / table-row / consequence | unpatched-system-route | A3.11 |  |
| 40 | jud | 4.1.D | 1.D | H | config-table | s04 | — | C | free | .2 | evaluate / config-setting / forward | essential-node-likelihood | A3.11 |  |
| 41 | jud | 4.3.C | 2.B | M | config-table | s04 | — | D | free | .2 | choose / config-setting / remedy | os-and-application-updates | A3.11 |  |
| 42 | jud | 2.1.E | 2.C | H | stem-only | — | — | A | free | .4, .5 | evaluate / scenario-fact / consequence | retained-exposure | A3.2 |  |
| 43 | rec | 5.4.A | 2.D | M | stem-only | — | — | B | free | .3 | choose / scenario-fact / remedy | private-key-custody | A3.9 |  |
| 44 | jud | 4.2.B | 1.C | M | log | — | — | D | free | .3 | predict / log-line / consequence | reuse-across-accounts | A3.6 | Reserved against C(i). |
| 45 | rec | 5.6.A | 3.A | E | stem-only | — | — | B | free | .2 | explain / scenario-fact / forward | why-decoy-access-is-unusual | A3.9 |  |
| 46 | app | 5.6.D | 3.D | E | config-table | — | — | B | free | .3 | locate / table-row / forward | modified-release-file | A3.9 |  |
| 47 | rec | 3.5.C | 3.B | E | stem-only | — | — | D | free | .3 | choose / scenario-fact / forward | hybrid-monitoring-for-critical-service | A3.5 | Reserved (form row). |
| 48 | rec | 5.2.A | 2.A | M | message-document | s05 | — | A | free | .3, .5 | explain / policy-clause / forward | handling-label-purpose | A3.10 |  |
| 49 | app | 5.1.C | 1.D | H | message-document | s05 | — | D | free | .3 | document / message-body / forward | restricted-data-risk | A3.10 |  |
| 50 | jud | 5.6.B | 3.B | H | message-document | s05 | — | D | free | .3 | choose / policy-clause / remedy | classification-led-monitoring | A3.10 | Reserved (cross-section list). |
| 51 | rec | 1.3.C | 2.C | M | figure | — | — | D | free | .3 | trace / diagram-element / consequence | vpn-observer-shift | A3.1 |  |
| 52 | jud | 4.4.B | 3.B | H | stem-only | — | — | C | free | .1 | evaluate / scenario-fact / forward | detector-fit-under-cpu-and-memory-limits | A3.7 | Reserved (form row). |
| 53 | rec | 2.3.A | 2.A | E | stem-only | — | — | A | alpha | .2 | classify / scenario-fact / forward | clean-desk-requirement | A3.3 |  |
| 54 | app | 3.4.B | 2.C | H | config-table | — | — | C | free | .2 | predict / config-setting / consequence | shadowed-outbound-deny | A3.5 | Reserved with Q01 (form row). |
| 55 | rec | 4.1.A | 1.A | E | stem-only | — | — | C | free | .1 | infer / scenario-fact / inverse | shared-service-role | A3.6 |  |
| 56 | rec | 3.5.B | 3.A | M | log | — | yes | A | free | .1, .2 | explain / alert-detail / forward | high-volume-event-sorting | A3.5 |  |
| 57 | rec | 4.1.B | 1.A | M | command-output | — | — | B | free | .3 | classify / command-output / forward | memory-resident-threat | A3.6 |  |
| 58 | jud | 5.6.C | 3.C | M | log | — | — | B | free | .1, .2 | compare / log-line / forward | live-and-late-alerts | A3.9 |  |
| 59 | app | 5.2.D | 2.D | M | command-output | — | — | B | free | .5, .7 | apply-rule / permission-bits / remedy | symbolic-execute-removal | A3.8 | Symbolic form. E(iii) writes a numeric mode. |
| 60 | jud | 3.4.C | 2.B | M | stem-only | — | — | D | free | .3 | choose / scenario-fact / remedy | all-internet-boundaries | A3.5 |  |

### Exam 3

| Q | Dem | LO | Skill | Diff | Exhibit | Set | AI | Key | Order | Statements | Fingerprint | Concept | Cluster | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 | jud | 4.4.C | 3.C | M | stem-only | — | — | D | free | .1 | evaluate / scenario-fact / forward | resource-contention | A3.7 | Reserved (form row). |
| 02 | rec | 5.4.C | 2.A | E | stem-only | — | — | A | free | .1 | classify / scenario-fact / forward | asymmetric-family-recognition | A3.9 |  |
| 03 | jud | 4.1.D | 1.D | M | stem-only | — | — | A | free | .4 | apply-rule / scenario-fact / forward | limited-device-damage | A3.6 |  |
| 04 | jud | 5.5.A | 2.B | M | config-table | — | — | C | free | .1, .3 | choose / config-setting / remedy | protective-initial-settings | A3.9 |  |
| 05 | jud | 5.1.C | 1.D | M | stem-only | — | — | B | free | .4 | apply-rule / scenario-fact / inverse | low-sensitivity-file-rating | A3.8 |  |
| 06 | app | 4.3.A | 2.D | M | message-document | — | — | D | free | .3 | apply-rule / message-body / remedy | managed-installation-request | A3.7 | Reserved against A(i) and A(ii). |
| 07 | jud | 3.5.C | 3.B | M | stem-only | — | — | D | free | .1 | prioritize / scenario-fact / remedy | peak-traffic-monitor-with-current-signatures | A3.5 | Reserved (form row). |
| 08 | rec | 1.4.A | 1.B | E | stem-only | — | — | C | free | .1 | explain / scenario-fact / forward | synthetic-voice-trust | A3.1 |  |
| 09 | jud | 4.2.B | 1.C | H | log | — | — | D | free | .5 | compare / log-line / forward | relative-risk-of-unchanged-factory-logins | A3.6 | Reserved against B(i). |
| 10 | rec | 2.4.A | 3.A | E | stem-only | — | — | A | free | .3 | infer / scenario-fact / inverse | motion-sensor-purpose | A3.3 |  |
| 11 | rec | 1.1.A | 1.A | E | stem-only | — | — | D | free | .2 | compare / scenario-fact / forward | deadline-versus-threat | A3.1 |  |
| 12 | jud | 4.4.C | 3.C | H | log | — | — | D | free | .3 | predict / log-line / consequence | signature-evasion-gap | A3.7 | Reserved (new row): approval controls omitted. |
| 13 | app | 3.3.A | 2.A | M | figure | — | — | A | free | .1 | locate / diagram-element / inverse | screened-zone-between-public-and-private-networks | A3.4 | Reserved with Q33. |
| 14 | jud | 4.2.D | 2.D | M | config-table | — | — | B | free | .1, .2 | evaluate / config-setting / remedy | length-and-complexity-policy | A3.6 |  |
| 15 | app | 3.4.B | 2.C | H | config-table | — | — | A | free | .3 | infer / table-row / inverse | source-address-and-action-match | A3.5 | CHANGED SLOT. See section 4. Advisory A3. |
| 16 | rec | 5.2.B | 2.A | E | stem-only | — | — | B | free | .2 | classify / scenario-fact / inverse | web-protection-scope | A3.8 |  |
| 17 | app | 5.6.E | 3.D | H | log | — | — | C | free | .4 | compare / log-line / inverse | abnormal-path-evidence | A3.9 |  |
| 18 | rec | 2.1.F | 3.A | E | stem-only | — | — | C | free | .3 | explain / scenario-fact / forward | corrective-versus-detective | A3.2 |  |
| 19 | app | 5.2.D | 2.D | M | command-output | s01 | — | C | free | .2, .3, .6 | predict / permission-bits / consequence | proposed-mode-outcome | A3.11 | Reserved (new row): owner execute held constant. |
| 20 | app | 5.1.A | 1.B | H | command-output | s01 | — | B | free | .3 | trace / permission-bits / consequence | unauthorized-edit-path | A3.11 | Added 5.1.A row. |
| 21 | jud | 5.6.B | 3.B | M | command-output | s01 | — | C | free | .1 | evaluate / command-output / remedy | transfer-monitoring-across-staff-file-owners | A3.11 | Reserved (form row). |
| 22 | rec | 4.3.B | 2.B | E | stem-only | — | — | A | free | .1, .2 | choose / scenario-fact / remedy | known-malware-containment | A3.7 | Reserved against C(iii). |
| 23 | app | 3.5.B | 3.A | M | log | — | yes | A | free | .2, .3 | infer / alert-detail / inverse | maliciousness-probability | A3.5 |  |
| 24 | jud | 2.1.G | 2.B | M | stem-only | — | — | D | free | .2 | choose / scenario-fact / remedy | complementary-controls | A3.2 |  |
| 25 | jud | 4.4.D | 3.D | M | log | — | — | A | free | .1 | evaluate / event-sequence / forward | single-account-failure-burst | A3.7 |  |
| 26 | app | 3.1.A | 1.A | M | log | — | — | D | free | .4 | infer / log-line / inverse | broadcast-denial-signal | A3.4 |  |
| 27 | rec | 1.1.C | 1.C | M | message-document | s02 | — | C | free | .2 | predict / message-body / consequence | exposed-login-code | A3.10 | Set s02. See advisory A1. |
| 28 | jud | 1.2.C | 2.C | H | message-document | s02 | — | B | free | .3 | evaluate / policy-clause / consequence | code-sharing-residual-risk | A3.10 | Set s02. See advisory A1. |
| 29 | rec | 2.1.A | 1.A | E | message-document | s02 | — | A | free | .2 | infer / message-body / inverse | fabricated-support-role | A3.10 |  |
| 30 | rec | 2.3.A | 2.A | E | stem-only | — | — | C | free | .1 | locate / scenario-fact / inverse | badge-training-objective | A3.3 |  |
| 31 | app | 3.1.B | 1.B | H | figure | — | — | C | free | .6 | explain / diagram-element / forward | unauthorized-access-point-path | A3.4 |  |
| 32 | app | 4.4.A | 3.A | M | command-output | — | — | B | free | .5 | compare / crypto-parameter / forward | known-malware-digest | A3.7 | Reserved (form row). |
| 33 | rec | 3.3.B | 2.C | M | stem-only | — | — | D | free | .1, .2 | predict / scenario-fact / consequence | restricted-cross-zone-impact | A3.4 | Reserved with Q13. |
| 34 | app | 2.4.C | 3.D | H | log | s03 | — | C | free | .1 | trace / event-sequence / forward | camera-route-reconstruction | A3.11 |  |
| 35 | rec | 2.2.A | 1.A | E | log | s03 | — | B | free | .2, .3 | compare / log-line / forward | assisted-entry-awareness | A3.11 |  |
| 36 | rec | 2.3.B | 2.A | E | log | s03 | — | B | free | .5 | explain / log-line / remedy | single-person-passage | A3.11 |  |
| 37 | app | 5.6.A | 3.A | M | log | — | — | C | free | .3 | infer / log-line / inverse | digest-inventory-signal | A3.9 | Reserved (form row). |
| 38 | rec | 5.6.D | 3.A | M | command-output | — | — | A | free | .2 | locate / command-output / inverse | zsh-sha256-option | A3.9 | Reserved (form row). |
| 39 | app | 4.3.D | 2.D | H | config-table | — | — | D | free | .1, .2 | document / table-row / forward | local-acl-placement-for-internal-traffic | A3.7 | Reserved against E(i). |
| 40 | app | 3.5.A | 3.A | E | log | — | — | D | natural-numeric | .2 | locate / log-line / inverse | passive-sensor-alert | A3.5 |  |
| 41 | app | 5.2.C | 2.C | H | config-table | — | — | B | free | .5, .6 | apply-rule / table-row / forward | confidentiality-level-decision | A3.8 |  |
| 42 | rec | 1.5.B | 3.A | E | message-document | s04 | yes | D | free | .2, .4 | explain / message-body / forward | rapid-event-labeling | A3.10 | Set s04. AI slot. See advisory A4. |
| 43 | jud | 5.5.B | 2.C | H | message-document | s04 | yes | C | free | .1, .2 | evaluate / message-body / remedy | unsafe-character-filtering | A3.10 | Set s04. AI slot. Reserved with Q44. |
| 44 | app | 5.1.B | 1.B | M | message-document | s04 | — | C | free | .2 | trace / policy-clause / forward | unchecked-input-boundary | A3.10 | Set s04. Reserved with Q43. |
| 45 | jud | 5.6.C | 3.C | M | message-document | s04 | yes | A | free | .2 | explain / message-body / consequence | immediate-review-benefit | A3.10 | Set s04. AI slot. Reserved (5.6.C row). |
| 46 | app | 2.1.C | 1.B | M | log | — | — | C | free | .4, .5 | compare / event-sequence / forward | persistence-versus-movement | A3.2 |  |
| 47 | jud | 4.4.B | 3.B | M | config-table | — | — | B | free | .3 | prioritize / table-row / remedy | sensitive-endpoint-pair | A3.7 | Reserved (form row). |
| 48 | rec | 3.2.A | 2.A | E | stem-only | — | — | C | alpha | .3 | classify / scenario-fact / forward | remote-tunnel-policy | A3.4 |  |
| 49 | app | 4.1.C | 1.B | M | log | — | — | D | free | .4 | trace / log-line / consequence | removable-media-autorun | A3.6 |  |
| 50 | jud | 3.2.B | 2.D | M | config-table | s05 | — | B | free | .1, .3 | compare / config-setting / forward | beacon-and-protection-settings | A3.11 |  |
| 51 | app | 3.5.E | 3.D | M | config-table | s05 | — | B | free | .1 | locate / table-row / forward | deceptive-network-name | A3.11 | Reserved against E4 A(ii). |
| 52 | app | 3.1.C | 1.D | H | config-table | s05 | — | D | free | .2, .5 | justify / table-row / inverse | scanner-disclosure-record | A3.11 |  |
| 53 | rec | 4.1.B | 1.A | M | stem-only | — | — | A | free | .2 | compare / scenario-fact / forward | conditional-trigger-versus-encryption | A3.6 |  |
| 54 | rec | 4.2.A | 2.A | M | stem-only | — | — | A | free | .3 | explain / scenario-fact / forward | repeatable-digest-length | A3.6 | Reserved (form row). |
| 55 | jud | 2.2.C | 1.C | H | figure | — | — | B | free | .1, .3 | evaluate / diagram-element / consequence | secondary-access-foothold | A3.3 | Reserved (2.2.C row). |
| 56 | jud | 3.5.D | 3.C | H | stem-only | — | — | D | free | .2 | evaluate / scenario-fact / forward | detector-budget-tradeoff | A3.5 |  |
| 57 | jud | 5.4.B | 2.C | M | config-table | — | — | B | free | .3, .5 | evaluate / crypto-parameter / consequence | same-algorithm-strength | A3.9 |  |
| 58 | jud | 3.4.C | 2.B | H | figure | — | — | A | free | .1, .2 | prioritize / diagram-element / remedy | independent-zone-filters | A3.5 |  |
| 59 | rec | 5.3.B | 2.A | E | stem-only | — | — | A | free | .1 | explain / scenario-fact / forward | stored-file-aes | A3.8 |  |
| 60 | rec | 1.3.A | 1.A | E | stem-only | — | — | B | free | .1 | classify / scenario-fact / forward | novel-tool-capability | A3.1 |  |

### Exam 4

| Q | Dem | LO | Skill | Diff | Exhibit | Set | AI | Key | Order | Statements | Fingerprint | Concept | Cluster | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 | jud | 1.5.B | 3.C | M | log | — | yes | C | free | .3 | evaluate / alert-detail / consequence | automatic-response-delay | A3.1 |  |
| 02 | app | 5.2.D | 2.D | E | command-output | — | — | A | free | .4 | locate / permission-bits / inverse | extended-permission-indicator | A3.8 |  |
| 03 | app | 4.4.A | 3.A | M | log | — | — | B | free | .1, .2 | apply-rule / log-line / forward | system-event-indicator | A3.7 |  |
| 04 | rec | 3.3.A | 2.A | E | stem-only | — | — | D | free | .1, .2 | compare / scenario-fact / inverse | public-zone-versus-internal-segment | A3.4 |  |
| 05 | app | 5.6.C | 3.C | M | log | — | — | C | free | .1 | infer / log-line / inverse | decoy-notification-timing | A3.9 |  |
| 06 | app | 3.5.D | 3.C | M | stem-only | — | — | C | free | .1 | infer / scenario-fact / inverse | traffic-volume-behind-network-detection-lag | A3.5 | Reserved (form row). |
| 07 | app | 5.4.C | 2.D | M | command-output | — | — | C | free | .3 | apply-rule / command-output / remedy | decryption-key-selection | A3.9 | Reserved (new row): custody left to C and D(i). |
| 08 | rec | 1.2.B | 1.B | M | stem-only | — | — | D | free | .2 | infer / scenario-fact / inverse | dictionary-guess-source | A3.1 | Reserved (new row): attack not named. |
| 09 | jud | 4.1.D | 1.D | H | log | — | — | C | free | .1, .2 | infer / log-line / consequence | storage-extortion-severity | A3.6 |  |
| 10 | jud | 3.5.C | 3.B | H | stem-only | — | — | B | free | .4 | justify / scenario-fact / inverse | novel-threat-resource-fit | A3.5 | Reserved (form row). |
| 11 | jud | 4.4.B | 3.B | H | config-table | — | — | B | free | .2 | compare / table-row / forward | central-alerting-budget | A3.7 | Reserved (form row). |
| 12 | jud | 5.6.B | 3.B | M | stem-only | — | — | A | free | .2 | compare / scenario-fact / forward | closer-monitoring-for-critical-data | A3.9 | Reserved (form row). |
| 13 | rec | 5.1.A | 1.B | E | stem-only | — | — | B | free | .2 | explain / scenario-fact / forward | excessive-administrator-reach | A3.8 |  |
| 14 | app | 4.4.D | 3.D | H | log | — | — | B | free | .4 | compare / event-sequence / inverse | default-login-burst | A3.7 | Reserved (cross-section list). |
| 15 | rec | 3.5.A | 3.A | E | stem-only | — | — | C | free | .1 | infer / scenario-fact / forward | network-record-origin | A3.5 |  |
| 16 | app | 5.6.E | 3.D | M | log | s01 | yes | A | free | .2 | infer / alert-detail / forward | client-script-alert | A3.11 | Reserved with Q17. |
| 17 | jud | 5.1.B | 1.C | H | log | s01 | — | B | free | .6 | evaluate / event-sequence / consequence | repeated-viewer-exposure | A3.11 | Reserved with Q16. |
| 18 | app | 5.6.A | 3.A | H | log | s01 | — | D | free | .1 | trace / event-sequence / inverse | audit-sequence-for-submission | A3.11 |  |
| 19 | jud | 3.4.A | 2.C | H | config-table | — | — | C | free | .2, .3 | compare / table-row / consequence | return-traffic-treatment | A3.5 |  |
| 20 | rec | 5.2.A | 2.A | E | stem-only | — | — | C | alpha | .4 | classify / scenario-fact / forward | sensitive-record-class | A3.8 |  |
| 21 | jud | 4.2.D | 2.C | M | config-table | — | — | B | free | .3 | predict / config-setting / consequence | predictable-replacements-under-mandatory-expiry | A3.6 | Reserved with Q55. |
| 22 | rec | 4.4.C | 3.C | M | stem-only | — | — | B | free | .3 | infer / scenario-fact / inverse | low-false-alarm-profile | A3.7 | Reserved (form row). |
| 23 | app | 5.1.C | 1.D | M | config-table | — | — | A | free | .1 | translate / table-row / forward | data-integrity-risk-record | A3.8 |  |
| 24 | rec | 2.1.D | 1.A | E | stem-only | — | — | D | alpha | .1, .2 | classify / scenario-fact / inverse | threatened-intangible-asset | A3.2 |  |
| 25 | jud | 1.4.B | 2.B | M | message-document | s02 | — | A | free | .4 | choose / message-body / remedy | independent-checks | A3.10 |  |
| 26 | rec | 1.4.A | 1.A | M | message-document | s02 | — | D | free | .4 | infer / message-body / forward | polluted-training-sources | A3.10 |  |
| 27 | rec | 2.1.B | 1.A | E | message-document | s02 | — | B | free | .2 | locate / message-body / inverse | cause-driven-motive | A3.10 |  |
| 28 | jud | 5.3.A | 2.B | M | stem-only | — | — | A | free | .2, .4 | choose / scenario-fact / remedy | shared-secret-handling | A3.8 |  |
| 29 | rec | 4.3.B | 2.A | E | stem-only | — | — | B | free | .2 | infer / scenario-fact / inverse | matching-signature-evidence | A3.7 |  |
| 30 | jud | 3.1.C | 1.D | H | log | — | yes | D | free | .4 | document / log-line / consequence | service-interruption-risk | A3.4 |  |
| 31 | app | 2.2.A | 1.A | E | figure | — | — | C | free | .4 | locate / diagram-element / inverse | visual-observation-route | A3.3 |  |
| 32 | app | 3.3.B | 2.C | M | config-table | — | — | B | free | .4 | explain / config-setting / consequence | switch-port-limit | A3.4 |  |
| 33 | jud | 2.2.B | 1.C | H | config-table | s03 | — | D | free | .1, .3 | prioritize / table-row / forward | outage-severity | A3.11 |  |
| 34 | jud | 2.3.B | 2.B | M | config-table | s03 | — | A | free | .7, .8 | compare / table-row / remedy | standby-power-coverage | A3.11 |  |
| 35 | rec | 2.1.F | 2.A | M | config-table | s03 | — | A | free | .2, .3 | classify / config-setting / forward | control-type-and-function | A3.11 |  |
| 36 | jud | 2.4.B | 3.B | H | config-table | s03 | — | D | free | .4 | apply-rule / table-row / remedy | guard-coverage-plan | A3.11 |  |
| 37 | jud | 4.2.B | 1.C | M | log | — | — | B | free | .4 | evaluate / event-sequence / forward | account-risk-across-a-confirmed-password-spray | A3.6 | Reserved against E3 B(i). |
| 38 | app | 3.4.D | 2.D | H | config-table | — | — | D | free | .1, .2 | justify / config-setting / inverse | required-source-boundary | A3.5 | Service fixed; rule order immaterial. |
| 39 | app | 3.5.E | 3.D | H | log | — | — | B | free | .5 | justify / log-line / inverse | redirection-record-check | A3.5 |  |
| 40 | app | 4.3.C | 2.D | M | command-output | — | — | C | free | .1, .2 | document / command-output / remedy | security-update-status | A3.7 |  |
| 41 | rec | 5.5.B | 2.C | M | stem-only | — | — | B | free | .2 | predict / scenario-fact / consequence | rejected-untrusted-data | A3.9 |  |
| 42 | rec | 4.1.C | 1.B | M | stem-only | — | — | C | free | .3 | infer / scenario-fact / forward | firmware-configuration-risk | A3.6 |  |
| 43 | rec | 5.2.C | 2.C | M | stem-only | — | — | A | free | .4 | infer / scenario-fact / forward | discretionary-owner-authority | A3.8 |  |
| 44 | rec | 1.3.B | 1.A | E | message-document | s04 | — | A | free | .3 | classify / message-body / forward | beacon-survey-activity | A3.10 |  |
| 45 | jud | 1.3.C | 2.B | M | message-document | s04 | — | D | free | .1, .2 | choose / policy-clause / remedy | trusted-name-and-data-sensitivity | A3.10 | Reserved (new row): no duplicate names. |
| 46 | app | 3.1.B | 1.B | M | message-document | s04 | — | D | free | .7 | trace / message-body / forward | exposed-wireless-payload | A3.10 |  |
| 47 | app | 5.4.B | 2.C | M | stem-only | — | — | C | natural-numeric | .2 | infer / scenario-fact / inverse | key-length-from-average-guesses | A3.9 |  |
| 48 | rec | 4.1.A | 1.A | E | figure | — | — | A | free | .3 | compare / diagram-element / forward | handheld-computing-role | A3.6 |  |
| 49 | rec | 3.2.A | 2.A | E | stem-only | — | — | C | free | .4 | locate / scenario-fact / inverse | wireless-policy-scope | A3.4 |  |
| 50 | app | 2.4.A | 3.A | E | figure | — | — | A | free | .1 | locate / diagram-element / forward | recorded-camera-coverage | A3.3 |  |
| 51 | jud | 2.2.C | 1.D | M | stem-only | — | — | D | free | .2 | justify / scenario-fact / inverse | uncontrolled-entry-rating | A3.3 |  |
| 52 | jud | 3.5.B | 3.C | M | log | — | yes | D | free | .4 | choose / alert-detail / remedy | lowered-alarm-threshold | A3.5 |  |
| 53 | app | 4.4.D | 3.D | H | message-document | s05 | — | D | free | .2 | explain / message-body / consequence | suspicious-origin-predating-reported-exposure | A3.10 | Reserved against B(ii). |
| 54 | rec | 4.2.A | 2.A | M | message-document | s05 | — | B | free | .4 | explain / policy-clause / consequence | deprecated-digest-collision-weakness | A3.10 | Reserved against B(iii). |
| 55 | jud | 4.3.A | 2.D | H | message-document | s05 | — | A | free | .2 | document / policy-clause / remedy | password-policy-revision | A3.10 | Reserved against B(iii). |
| 56 | rec | 1.1.B | 1.B | E | stem-only | — | — | C | free | .3 | predict / scenario-fact / consequence | compressed-deliberation | A3.1 |  |
| 57 | app | 5.6.D | 3.A | M | command-output | — | — | D | free | .2 | choose / command-output / remedy | matching-digest-utility | A3.9 |  |
| 58 | rec | 3.1.A | 1.A | M | figure | — | — | A | free | .1 | explain / diagram-element / forward | false-address-binding | A3.4 |  |
| 59 | app | 5.3.B | 2.D | M | command-output | — | — | C | free | .4 | trace / command-output / forward | password-consistency-across-file-operations | A3.8 |  |
| 60 | jud | 2.1.E | 2.C | H | stem-only | — | — | A | free | .2, .6 | compare / scenario-fact / remedy | activity-retirement-cost | A3.2 |  |

### Exam 5

| Q | Dem | LO | Skill | Diff | Exhibit | Set | AI | Key | Order | Statements | Fingerprint | Concept | Cluster | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 | app | 2.2.A | 1.A | E | log | — | — | D | free | .6 | infer / event-sequence / forward | duplicated-badge-activity | A3.3 |  |
| 02 | rec | 2.4.A | 3.A | E | stem-only | — | — | B | alpha | .4 | classify / scenario-fact / forward | personnel-reporting | A3.3 |  |
| 03 | rec | 3.3.A | 2.A | E | figure | — | — | C | free | .2 | explain / diagram-element / consequence | subnet-breach-containment | A3.4 | See advisory A2. |
| 04 | jud | 5.4.B | 2.C | M | stem-only | — | — | B | free | .4 | predict / scenario-fact / consequence | hardware-speed-and-key-choice | A3.9 |  |
| 05 | app | 4.1.B | 1.A | E | log | — | — | B | natural-numeric | .1, .2 | locate / log-line / inverse | disguised-software-indicator | A3.6 |  |
| 06 | jud | 5.1.A | 1.C | M | log | — | — | C | free | .3 | infer / log-line / forward | illicit-read-severity | A3.8 |  |
| 07 | rec | 5.4.A | 2.C | M | stem-only | — | — | D | free | .1, .2 | infer / scenario-fact / inverse | recipient-key-requirement | A3.9 |  |
| 08 | app | 2.4.C | 3.D | M | log | — | — | B | free | .2 | apply-rule / log-line / inverse | confirmed-motion-event | A3.3 |  |
| 09 | jud | 3.1.C | 1.C | H | figure | — | — | B | free | .1, .3 | compare / diagram-element / consequence | critical-segment-spillover | A3.4 | See advisory A2. |
| 10 | rec | 2.1.B | 1.A | M | stem-only | — | — | C | free | .5 | compare / scenario-fact / forward | organized-financial-motive | A3.2 | Reserved with Q34. |
| 11 | app | 4.1.C | 1.B | H | command-output | — | — | A | free | .5, .6 | compare / command-output / forward | unfiltered-service-access | A3.6 |  |
| 12 | app | 3.4.C | 2.D | H | figure | — | — | D | free | .3 | locate / diagram-element / forward | uncovered-egress-path | A3.5 |  |
| 13 | jud | 4.3.C | 2.C | M | log | — | — | D | free | .1 | evaluate / log-line / consequence | update-coverage-gap | A3.7 |  |
| 14 | jud | 3.5.D | 3.C | H | config-table | — | — | A | free | .1, .3 | prioritize / table-row / remedy | alert-workload-reduction | A3.5 | Reserved (form row). |
| 15 | rec | 4.2.C | 2.C | M | stem-only | — | — | C | free | .1, .5 | predict / scenario-fact / consequence | changed-location-acceptance | A3.6 |  |
| 16 | app | 2.4.B | 3.B | E | figure | — | — | A | free | .3, .4 | locate / diagram-element / forward | stationary-guard-at-vestibule-chokepoint | A3.3 |  |
| 17 | jud | 4.1.D | 1.D | H | stem-only | — | — | D | free | .2, .3 | compare / scenario-fact / consequence | sensitive-endpoint-rating | A3.6 |  |
| 18 | jud | 1.5.A | 2.C | M | message-document | s01 | yes | B | free | .2 | compare / message-body / forward | code-review-accountability | A3.10 | Reserved (1.5.A row). |
| 19 | app | 5.1.B | 1.B | M | message-document | s01 | — | D | free | .1, .2 | infer / message-body / inverse | input-trust-assumption | A3.10 | Reserved with Q57. |
| 20 | jud | 5.5.A | 2.B | H | message-document | s01 | — | C | free | .1 | evaluate / policy-clause / remedy | development-stage-safeguards | A3.10 |  |
| 21 | jud | 3.3.B | 2.B | M | stem-only | — | — | D | free | .3 | compare / scenario-fact / forward | distinct-zone-safeguards | A3.4 |  |
| 22 | rec | 1.5.B | 3.A | E | stem-only | — | — | D | free | .1 | infer / scenario-fact / inverse | event-volume-bottleneck | A3.1 |  |
| 23 | rec | 5.3.A | 2.A | M | stem-only | — | — | C | free | .5 | explain / scenario-fact / inverse | chunk-processing-characteristic | A3.8 |  |
| 24 | rec | 3.2.A | 2.A | E | message-document | — | — | B | free | .1 | explain / policy-clause / forward | router-account-policy | A3.4 |  |
| 25 | jud | 2.3.B | 2.B | M | stem-only | — | — | A | free | .1, .6 | evaluate / scenario-fact / remedy | removable-device-controls | A3.3 |  |
| 26 | app | 3.1.B | 1.B | M | log | s02 | — | C | free | .2 | predict / event-sequence / consequence | peer-device-reach | A3.11 | Set s02. See advisory A2. |
| 27 | app | 3.5.E | 3.D | M | log | s02 | yes | D | free | .7 | evaluate / alert-detail / forward | unusual-internal-scan | A3.11 |  |
| 28 | jud | 3.5.C | 3.B | M | log | s02 | — | C | free | .2 | apply-rule / log-line / inverse | baseline-suitability | A3.11 | Reserved (3.5.C row). |
| 29 | app | 5.6.E | 3.D | H | log | — | — | A | free | .3 | evaluate / alert-detail / inverse | request-size-outliers | A3.9 | Reserved (5.6.E row). |
| 30 | app | 3.4.B | 2.C | H | config-table | — | — | A | free | .1, .2 | evaluate / config-setting / forward | first-applicable-rule | A3.5 | Reserved (new row): first of two matching rules. |
| 31 | rec | 4.2.A | 1.A | M | stem-only | — | — | A | free | .2, .3 | compare / scenario-fact / inverse | collision-risk-conditions | A3.6 |  |
| 32 | app | 4.4.D | 3.D | H | log | — | yes | C | free | .5 | justify / alert-detail / forward | limits-of-ai-all-clear-after-hash-exposure | A3.7 | Reserved against B(i) to B(iii). |
| 33 | app | 2.1.D | 1.D | M | config-table | — | — | B | free | .5, .6 | translate / table-row / consequence | annual-operational-loss-record | A3.2 |  |
| 34 | rec | 1.3.A | 1.A | E | stem-only | — | — | D | free | .2 | locate / scenario-fact / inverse | adversary-motivation | A3.1 | Reserved with Q10. |
| 35 | app | 1.1.C | 1.B | M | message-document | s03 | — | D | free | .3 | trace / message-body / forward | counterfeit-sign-in-loss | A3.10 |  |
| 36 | jud | 1.2.C | 2.B | M | message-document | s03 | — | C | free | .2, .3 | compare / policy-clause / remedy | personal-hints-and-second-factor | A3.10 |  |
| 37 | jud | 4.2.B | 1.C | H | message-document | s03 | — | A | free | .1 | evaluate / message-body / consequence | password-only-rights | A3.10 |  |
| 38 | rec | 2.1.A | 1.A | E | message-document | s03 | — | A | free | .6, .8 | compare / message-body / consequence | scarcity-versus-urgency-effects | A3.10 |  |
| 39 | rec | 3.1.A | 1.C | M | stem-only | — | — | D | free | .2 | predict / scenario-fact / consequence | broadcast-exposure | A3.4 |  |
| 40 | app | 4.4.A | 3.A | M | log | — | — | A | free | .6 | infer / log-line / inverse | expected-behavior-indicator | A3.7 |  |
| 41 | rec | 4.2.D | 2.D | E | stem-only | — | — | C | free | .2 | document / scenario-fact / forward | minimum-length-compliance | A3.6 |  |
| 42 | rec | 5.3.B | 2.A | E | command-output | — | — | B | free | .3 | locate / command-output / inverse | symmetric-tool-recognition | A3.8 |  |
| 43 | app | 5.6.D | 3.D | H | command-output | s04 | — | D | free | .1, .3 | trace / crypto-parameter / forward | change-window-between-last-match-and-first-mismatch | A3.11 | Reserved with Q44. |
| 44 | jud | 5.6.C | 3.C | M | command-output | s04 | — | A | free | .2 | evaluate / command-output / forward | retrospective-review-limit | A3.11 | Reserved against A(iii). |
| 45 | app | 5.2.D | 2.C | M | command-output | s04 | — | B | free | .1, .3 | compare / command-output / inverse | authorized-writer-class | A3.11 | Reserved (new row): group write held constant. |
| 46 | rec | 3.5.A | 3.A | M | log | — | — | C | free | .2, .3 | compare / log-line / consequence | sensor-and-blocker-events | A3.5 |  |
| 47 | jud | 2.2.C | 1.D | H | config-table | — | — | D | free | .3 | compare / table-row / forward | indirect-physical-risk | A3.3 | Reserved (2.2.C row). |
| 48 | rec | 3.4.A | 2.A | E | stem-only | — | — | B | free | .4 | locate / scenario-fact / inverse | application-inspection-capability | A3.5 |  |
| 49 | rec | 4.1.A | 1.A | E | config-table | s05 | — | C | free | .5 | locate / table-row / forward | connected-appliance-role | A3.11 |  |
| 50 | jud | 4.3.D | 2.D | H | config-table | s05 | — | A | free | .4 | choose / table-row / remedy | service-specific-source-filter | A3.11 | Reserved against C(ii). |
| 51 | jud | 4.4.B | 3.B | M | config-table | s05 | — | A | free | .1 | justify / table-row / inverse | limited-local-capacity | A3.11 | Reserved (form row). |
| 52 | jud | 5.1.C | 1.D | H | stem-only | — | — | B | free | .2 | justify / scenario-fact / consequence | regulated-file-loss | A3.8 | Reserved (5.1.C row). |
| 53 | rec | 1.4.B | 2.A | E | stem-only | — | — | B | free | .3 | explain / scenario-fact / remedy | chatbot-disclosure-restraint | A3.1 |  |
| 54 | jud | 4.4.C | 3.C | H | stem-only | — | — | A | free | .2 | prioritize / scenario-fact / remedy | preventable-loss-after-perimeter-bypass | A3.7 | Reserved (form row). |
| 55 | jud | 5.6.B | 3.B | M | stem-only | — | — | A | free | .1, .2 | justify / scenario-fact / inverse | affordable-integrity-monitoring | A3.9 |  |
| 56 | app | 2.1.C | 1.B | M | log | — | — | B | free | .6, .7 | infer / log-line / consequence | missing-activity-records | A3.2 |  |
| 57 | app | 5.5.B | 2.D | H | config-table | — | — | C | free | .2 | apply-rule / config-setting / remedy | boundary-validation-change | A3.9 | Reserved against A(iv). |
| 58 | rec | 3.5.B | 3.A | E | log | — | yes | B | free | .3 | apply-rule / log-line / forward | model-score-interpretation | A3.5 | Reserved (3.5.B row). |
| 59 | rec | 5.6.A | 3.A | M | stem-only | — | — | C | free | .2 | predict / scenario-fact / consequence | which-file-event-triggers-decoy-alert | A3.9 | Reserved (5.6.A row). |
| 60 | app | 5.2.C | 2.D | M | config-table | — | — | D | free | .1, .3 | document / config-setting / forward | rule-based-operation-condition | A3.8 |  |

