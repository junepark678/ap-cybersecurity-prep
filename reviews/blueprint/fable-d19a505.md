# Blueprint freeze assessment for #24 (Fable)

**Commit reviewed:** `d19a50590ce9fd3ace1a107f3c5ab497f2c45374` on `main` (tree `ccf669b107498364bd4ee332eb3464a6d7918b9f`, committed 2026-12-17T15:19:27+09:00).

**Verdict: CHANGES.**

The counts, keys, sets, difficulty, timing and distance rules all hold, and my own recount reproduces every table in `blueprints/README.md`. The blueprint is close to freezable. Three findings about repeated decisions are open, and the first two should be resolved before the hashes are pinned:

- **F1.** On Exams 1, 2, 3 and 5 a Section I key rests on the same statement that decides a Section II criterion on the same form, with no reservation. On Exam 4 one reservation does not name the rule it relies on. The blueprint already forbids this overlap for the password attack and four named criteria.
- **F2.** Exam 1 Q37 and Exam 2 Q30 (LO 4.2.C) are the same decision.
- **F3.** Fifteen groups of slots rest on one statement with no stated discriminator: twelve across forms inside one LO row, and three on one form.

Every fix can be made in `blueprints/README.md` reservations and `tests/test_exam_plans.py` pins. No position, key, difficulty, skill or count has to move. Ten observations (O1 to O10) need a recorded disposition but do not block the freeze.

This report covers every one of the 79 LO rows of the LO × exam table individually, in section 6.

## 1. Scope, method and room

I worked read-only from a `git archive` of the commit in a disposable directory. I made no checkout edits, no GitHub writes and used no subagents.

Room: ROOM-CLEAN. I read only repository specs, plans, tools and tests: `blueprints/`, `specs/` (framework index, exam format, scope boundaries, calibration), `docs/drafting/`, `docs/contracts.md`, `docs/ci.md`, `docs/decisions/practice-and-results.md`, `registry/`, `tools/apcy/blueprint*.py`, `tests/test_exam_plans.py`. I removed `audits/` and `reviews/` from my reading copy before opening anything. I did not open the course description, any extract, any scratchpad discovery file, any reference image, or any prior review or verdict. Other review files exist in `/tmp` for this issue; I saw their names when checking that my output path was free and did not open them.

Method:

1. Ran the repository's own checks on an untouched second extract of the commit.
2. Recomputed every count, key rule, set rule, difficulty rule, timing sum and fingerprint distance from the five exam files with my own script, and compared the results with the README tables.
3. Read all 300 slots grouped by LO against the framework index, then all 70 Section II criteria against the same-form Section I slots.
4. Listed every pair of slots inside one LO that shares an essential-knowledge statement (98 pairs) and judged each.

The blueprint paths are byte-identical between `6ece8ed` (#23) and this commit; `d19a505` (#89) changed only the practice timing decision.

## 2. Mechanical verification

| Check | Result |
|---|---|
| `uv run ruff check .` | Clean |
| `uv run pytest` | 2,303 passed, 19 skipped |
| `uv run python -m apcy.gates` (all 19 lines of `registry/gates.txt`) | All pass, exit 0 |
| `uv run apcy blueprint check` | ok, 5 blueprints, no waivers |
| Fixture batch check, `registry check`, `framework check` | ok |
| Framework index | 79 LOs, 335 EKs |
| Every slot's `lo`, `topic`, `unit` and `ek` ids consistent with the index | Yes, 300 of 300 |
| LO use across the batch | Every LO at least twice. 13 LOs twice, 22 three times, 15 four, 26 five, 3 six |
| LO use per form | At most twice (4.4.A on Exam 1, 4.4.C on Exam 3, 4.4.D on Exam 4) |
| EK coverage | 298 of 335 (89.0%), against a 60% floor |
| Unit counts | 6/10/14/14/16 on four forms, 7/10/13/14/16 on Exam 4, all in range |
| Topic counts | Every topic 1 to 5 on every form |
| Skill categories | 18/24/18, 20/23/17, 18/23/19, 19/23/18, 20/22/18. Five different splits, all within 15 to 24 |
| Skill letters | Every letter at or above 15% of its category on every form. Lowest is 16% (3 of 19) |
| Stimulus mix | Every type within 2 of target; 20 stem-only on every form |
| Sets | 5 per form, sizes 3 or 4, 16 slots, consecutive, inside 15 to 55, one stimulus type and one cluster per set, at least two skill categories, no uniform key, five different layouts, a log, a table and a prose set on every form |
| Keys | 15 per letter. Longest run 3; runs of 3: 0/2/1/2/1. No period 2 to 6 pattern over the stated span |
| Key grids | Pairwise distances 44 to 50 (README matrix reproduced exactly) |
| Difficulty | 16/29/15, 14/32/14, 16/29/15, 14/31/15, 15/29/16. No hard slot in 1 to 8. Hard by quarter matches the README. Means 1.983 to 2.017 |
| Demand comments | 20/20/20 on every form |
| AI output reviews | 4/3/4/4/4, none stem-only |
| Timing | 4,255 / 4,270 / 4,255 / 4,295 / 4,300 seconds at 50/70/95, under 4,400 |
| Same-LO pairs | 474 pairs, 275 at distance 2 and 199 at distance 3, none below 2 |
| Concept labels | 300 distinct in Section I, 70 distinct in Section II, none shared |
| Clusters | 16/12/21/24/31/29/27/29/31 standalone (220), 39 and 41 in sets (80). Largest is 41, under the cap of 45 |
| Named-only EKs | Used four times, always at recognition. 2.1.G.4 and 5.4.C.2 unused |
| Section II | 14 criteria per form matching each split, all five verbs on every form, categories 2 and 3 only, one Write per form at 2.D, every source cited, five distinct devices, password attacks, second attacks, firewall failures, permission tasks and source-kind mappings. Exam file projections equal the matrix |

I found no discrepancy between the files and any README table.

The 37 unused statements are 1.1.B.1, 1.1.C.1, 1.3.B.1, 1.4.A.3, 1.4.A.5, 1.4.A.6, 1.4.B.2, 2.1.A.1, 2.1.A.4, 2.1.A.5, 2.1.A.7, 2.1.B.1, 2.1.B.4, 2.1.C.1, 2.1.E.1, 2.1.E.3, 2.1.F.1, 2.1.G.4, 2.2.A.1, 2.2.B.2, 3.1.B.4, 3.1.B.5, 3.2.B.4, 3.4.A.1, 3.5.E.3, 3.5.E.6, 4.1.A.2, 4.1.C.2, 4.1.C.7, 4.2.B.6, 4.2.B.7, 5.1.B.3, 5.1.B.4, 5.1.B.9, 5.1.B.10, 5.2.A.1 and 5.4.C.2. Most omissions are deliberate: 4.2.B.6 and B.7 belong to the Exam 4 and 5 password attacks, 5.1.B.3 and B.4 to Exam 5 Part A, and 1.1.C.1, 2.1.A.5, 2.1.B.1, 3.5.E.3, 5.1.B.9 and B.10 sit on calibration exclusions. Risk transfer (2.1.E.3) is the one widely taught idea that no slot assesses.

## 3. Findings

### F1. A Section I key basis repeats a same-form Section II criterion, with no reservation

**Severity: high for (a), (d), (e); medium for the rest. Resolve before the freeze.**

The blueprint's own rule is that Section I key bases leave the Section II decisions open. `test_mcq_key_bases_leave_frq_decisions_open` enforces it for each form's `password_ek` and for four named criteria, and the README section "Distinct decisions across sections" reserves more pairs by facet in ten entries. The pairs below have the same shape and are not covered by either.

Section II parts carry LOs and a concept but no EK field. The EK I name for each criterion is my inference from its LO and concept label. Where the LO has one statement that fits, the inference is firm and I say so.

| | Form | Section I slot and its EKs | Section II criterion | Why they meet |
|---|---|---|---|---|
| a | 1 | Q08 `lockout-threshold` [4.2.D.5] | B(i) `temporary-lockout-purpose` (4.2.D) and the throttling half of B(ii) | Firm. D.5 is the only lockout statement. Exam 1 also has Q28 `service-lockout-limits` [4.2.B.2], whose correct option will state what lockout does to online guessing. |
| b | 1 | Q37 `independent-factor-pair` [4.2.C.2, C.3, C.6] | B(ii) `second-factor-and-throttling` (4.2.C, 4.2.D) | The second-factor half of B(ii) is C.6. |
| c | 2 | Q30 `possession-and-biometric-pair` [4.2.C.3, C.4, C.6] | C(iii) `independent-proof-of-possession` (4.2.C) | C.3 with C.6. |
| d | 2 | Q44 `reuse-across-accounts` [4.2.B.3], a log slot | C(i) `credential-stuffing` (`password_ek` 4.2.B.5) | The test passes because the EK ids differ. The second sentence of B.3 is the stuffing premise: an adversary starts with leaked or stolen credentials. B.3 and B.5 are mirrored statements and are missing from `test_mirrored_statements_share_at_most_one_slot_per_form`. |
| e | 3 | Q06 `managed-installation-request` [4.3.A.3]; Q22 `known-malware-containment` [4.3.B.1, B.2] | A(i) `installation-approval-boundary`, A(ii) `unapproved-plugin-impact`, C(iii) `approval-plus-scanning` (4.3.A, 4.3.B) | Firm for A.3: it is the only installation statement. Q06 and Q22 together are the two halves of C(iii). |
| f | 5 | Q57 `boundary-validation-change` [5.5.B.2]; Q44 `retrospective-review-limit` [5.6.C.2] | A(iv) `input-check-and-restricted-role` (5.5.B, 5.2.C); A(iii) `live-query-event-review` (5.6.A, 5.6.C) | B.2 is the input-check statement. C.2 states both the live and the retrospective half. |
| g | 4 | Q55 `password-policy-revision` [4.3.A.2] | B(iii) `salt-and-length-controls` (4.2.A, 4.2.D) | The README says only that Q55 "uses a separate password rule". A.2 includes minimum length and a ban on dictionary words, which are the natural remedies for B(iii) on a form whose attack is an offline dictionary attack. |

Recommended fix, per pair, in order of preference:

1. Add a README line that names the facet each side owns, as was done for Exam 1 Q54 and E(iv), and pin the Section I concept in `test_distinctions_that_ek_checks_alone_cannot_protect`. Suggested splits:
   - (a) Q08 owns the threshold value and lockout duration as settings. B(i) owns the effect on repeated guessing. Q28 must not state that effect in its key; keep it on what offline guessing never touches.
   - (b) and F2 together: see F2.
   - (c) Q30 owns which pair mixes two kinds. C(iii) owns why a held item defeats a replayed password.
   - (d) Q44 owns how far harm spreads across one person's other services, with no sign-in activity shown. C(i) owns classifying the attempts. Add `{"4.2.B.3", "4.2.B.5"}` to the mirrored-statements test or record why not.
   - (e) Q06 owns the request route for needed software that is not listed. Parts A and C(iii) own the approved-list boundary and its effect. Q22 owns quarantine and removal after a match; C(iii) owns why approval and scanning cover different gaps.
   - (f) Q57 owns where the check sits and what it accepts. A(iv) owns why the check and the restricted role cover different failures. Q44 owns what a later digest review cannot do. A(iii) owns choosing a live review.
   - (g) Name Q55's rule in the README and exclude minimum length and dictionary-word bans.
2. Or move the Section I slot to an unused sibling statement of the same LO. That changes an `ek` list and the generated tables.
3. Or record in the decision log that the overlap is accepted, with the reason.

### F2. LO 4.2.C: Exam 1 Q37 and Exam 2 Q30 are one decision

**Severity: high. Resolve before the freeze.**

| | Exam 1 Q37 | Exam 2 Q30 |
|---|---|---|
| Fingerprint | evaluate / scenario-fact / remedy | compare / scenario-fact / forward |
| Concept | `independent-factor-pair` | `possession-and-biometric-pair` |
| EKs | 4.2.C.2, C.3, C.6 | 4.2.C.3, C.4, C.6 |
| Skill, demand, difficulty, stimulus | 2.B, judgment, medium, stem-only | 2.B, judgment, medium, stem-only |

Both ask which pairing of factors is real multifactor authentication, and both are decided by C.6: at least two different kinds. The concept labels differ only in which kinds appear in the right answer. The fingerprint distance of 2 comes from the verb (evaluate, compare) and the direction label (remedy, forward), and neither changes what the student decides. A student who has done Exam 1 answers Exam 2 Q30 the same way.

Each slot also meets a Section II criterion on its own form (F1b, F1c), so 4.2.C.6 decides four things across Exams 1 and 2.

Recommended fix: keep Exam 2 Q30 as the two-kinds decision. Reserve Exam 1 Q37 for a different facet, with every candidate pair already mixing two kinds. The choice then turns on how hard the held item is to obtain or copy (C.3) or on the guess-against-recall trade-off of the knowledge factor (C.2). This can be a README reservation with the EK list unchanged, or the list can drop C.6. It also weakens F1b.

### F3. Pairs that rest on one statement with no stated discriminator

**Severity: medium. Resolve by reservation, or record acceptance, before the freeze.**

The README table "Separating related decisions within each form (#23)" fixes what determines each neighbouring decision on one form. Nothing equivalent exists for the same statement used on two forms. The pairs below pass the distance rule and can still be drafted as one decision. For skills that need fresh work each time (reading a rule table, reading mode bits), repetition across parallel forms is normal and I have not listed those.

Across forms, inside one LO row:

| # | Slots | Shared statement | Suggested discriminator |
|---|---|---|---|
| 1 | E2 Q06, E5 Q08 | 2.4.C.2 | E2: decide from the camera view whether the alert is genuine. E5: pick which of several records completes the confirmation. |
| 2 | E2 Q45, E5 Q59 | 5.6.A.2 | E2: why the alert can be trusted. E5: which of several file events fires it, with edits to real files as distractors. |
| 3 | E1 Q09, E5 Q52 | 5.1.C.2 | E1: decide by the property at stake (C.1) and its severity. E5: decide by likelihood, with regulated data that is unlikely to be reached as the trap. |
| 4 | E1 Q60, E2 Q46 (and E3 Q37 under 5.6.A.3) | 5.6.D.3 | E1: use D.1, with a renamed identical file as the trap. E2: locate the changed file in a table. E3: as the README states. |
| 5 | E1 Q04, E5 Q29 | 5.6.E.3 | E1: one clear outlier in one length field. E5: several large requests; decide which length field supports the conclusion. |
| 6 | E1 Q45, E5 Q28 | 3.5.C.2 | E1: the capture was made while uncompromised. E5: the traffic is steady enough. |
| 7 | E2 Q58, E3 Q45, E5 Q44, and E4 Q05 | 5.6.C.2 and C.1 | Four timing decisions and one blind spot. Move E3 Q45 or E5 Q44 to the unused decoy blind spot in C.3, or state the facet each owns. |
| 8 | E1 Q26, E4 Q52; E3 Q23, E5 Q58 | 3.5.B.4; 3.5.B.3 | E1: what a high cut-off costs. E4: what lowering it costs. E3: which alert detail is the probability. E5: apply a stated threshold to a score. |
| 9 | E1 Q19, E3 Q13, E4 Q04 | 3.3.A.1 | E1: what the segment hosts. E3: where it sits (README). E4: its protection level against the internal network. |
| 10 | E2 Q11, E3 Q40, E5 Q46 | 3.5.A.2, A.3 | E2: what the prevention system can do. E3: find the record with an alert and no action. E5: attribute paired events to the two devices. |
| 11 | E1 Q36, E5 Q07 | 5.4.A.2 | E1: the sender's side. E5: the recipient's side with no shared secret arranged (A.1). |
| 12 | E3 Q55, E5 Q47 | 2.2.C.3 | E3: the onward path on the diagram. E5: two table rows that differ only in onward reach. Both sit on the concept of calibration Q16; neither uses its shape. |

On one form, in Section I:

| # | Slots | Why | Suggested discriminator |
|---|---|---|---|
| 13 | Exam 2 Q01 [3.4.D.3], Q54 [3.4.B.2] | Mirrored statements (order and shadowing), both table standalones in cluster A3.5, not in the mirrored-statements test | Q01: where the final deny belongs. Q54: what happens to named traffic under the shadowed deny. |
| 14 | Exam 5 Q19 [5.1.B.1, B.2], Q57 [5.5.B.2] | Mirrored statements (missing check, added check) | Q19: which assumption the design made. Q57: which change to the check closes it. |
| 15 | Exam 5 Q10 [2.1.B.5], Q34 [1.3.A.2] | Both turn on adversary motive | Give Q34 a non-financial motive. |

No LO row has five interchangeable decisions. The tightest rows are 5.6.C (four timing decisions), 5.5.B (four slots on B.2), 3.3.A (three on the screened subnet) and 3.5.A (three on alert against act).

## 4. Observations

These need a recorded disposition. None blocks the freeze by itself.

**O1. Direction is not parallel across forms.** Inverse decisions number 4, 3, 14, 18 and 16 on Exams 1 to 5. Forward decisions number 27, 30, 25, 20 and 21. The rule asks only for three or more inverse slots. Exams 1 and 2 read as one style and Exams 3 to 5 as another, so stem style and felt difficulty will differ between forms at equal labelled difficulty. Either set a band (for example 8 to 16) or record that the spread is accepted.

**O2. Every form turns hard at Q9.** Q9 is hard on all five forms, and Q9 to Q15 hold 3, 3, 3, 4 and 4 hard slots. Exam 4 has Q9, Q10 and Q11 hard in a row. This follows from combining "no hard slot in 1 to 8" with "3 to 5 hard per quarter", which forces at least three hard slots into seven positions. A student who sits several forms will learn the pattern. Relaxing the first quarter to 2 hard slots, or shortening the protected opening, would remove it; that is a rule change under R6.

**O3. Higher-order demand is thin in three topics.**

| Topic | Slots | Recognition / application / judgment | Hard |
|---|---|---|---|
| 5.3 | 9 | 7 / 1 / 1 | 0 |
| 1.1 | 6 | 5 / 1 / 0 | 0 |
| 1.3 | 6 | 5 / 0 / 1 | 0 |

Topic 5.3 is the one I would call starved. Its only application and judgment slots are both on Exam 4, and LO 5.3.B, whose verb is "use", is assessed at recognition four times out of five. Topics 1.4, 3.2 and 5.4 also have no hard slot. Fourteen LO rows are recognition only: 1.1.A, 1.1.B, 1.2.B, 1.3.A, 1.3.B, 1.4.A, 2.1.A, 2.1.B, 2.1.F, 2.3.A, 4.1.A, 4.3.B, 5.2.B and 5.4.A.

Nineteen recognition slots pair an exhibit with an interpretive shape, for example E1 Q06 (apply-rule on command output), E1 Q01 (trace on a log) and E5 Q58 (apply-rule on a log). The calibration's own method calls mapping case evidence to a category application. So either those labels understate the demand, or the items will be drafted below what the fingerprint describes. The demand label is a comment that `blueprint conform` does not check, so this affects reviewers more than gates.

**O4. AI output reviews lean on the AI topics.** Nine of the 19 tagged slots carry skills 3.A or 3.C, whose definitions in `specs/exam-format.md` do not include AI support. Exams 2 and 3 each have one tagged slot on a skill that does (E2 Q33, E3 Q43). Exam 3 has three of its four tagged slots in one set. E2 Q56 and E3 Q42 are recognition "explain" slots; the README says an AI topic by itself earns no tag, and Exam 2 sits at the minimum of three. `docs/drafting/blueprint-rules.md` is satisfied as written, because it asks only that the stimulus be AI output.

**O5. Section II workload is not parallel.** Criteria that need two or more sources number 9, 8, 9, 4 and 8 of 14. The calibration sample has 2 of 14. One source carries most of the load on four forms: S2 on Exam 1 (9 criteria), S1 on Exam 2 (10), S1 on Exam 3 (9), S1 on Exam 5 (8). Exam 4 is clearly lighter. See section 7.

**O6. Sets are built as incident chains, and three prose sets are tight.** Most sets run from attack to risk to remedy on one incident, so neighbouring members share an insight: Exam 3 Q27 and Q28 (a shared code), Exam 2 Q39 to Q41 (an unpatched system), Exam 2 Q32 and Q33 (port security), Exam 1 Q24 and Q25 (jamming), Exam 4 Q16 and Q17 (stored script). The calibration sample's article set has the same shape, so I do not treat this as a defect. The drafting brief should tell set drafters that no stem may name the answer to a neighbour. Separately, three prose sets carry four members (Exam 1 s04, Exam 3 s04, Exam 5 s03) inside a 150-word exhibit budget, and Exam 1 s01 holds a transcript and a memo. These are the likeliest sources of a post-freeze slot change.

**O7. One planned key in natural order may be unreachable from in-topic terms.** Exam 2 Q02 is `alpha` with key C for a DNS poisoning classification. The four attack names in 3.1.A sort as ARP poisoning, DNS poisoning, MAC flooding, smurf, which puts the key at B; the four category names put credential harvesting at A. Key C needs a distractor from another topic that sorts before it. The other fifteen natural-order slots are reachable with in-topic terms.

**O8. One registry token straddles two forms.** `stockroom.pdf` is an Exam 2 file name. The Exam 5 device is `stockroom-database-host`, with the concept `limited-stockroom-exception`, and the Exam 5 settings pool has no stockroom. `registry check` passes because device labels are planning labels. Rename the Exam 2 file or add the setting to Exam 5 before drafting.

**O9. Category 2 runs at the top of the published band.** It holds 22 to 24 slots on every form (37% to 40%), with Exam 1 at exactly 40%, and 9 or 10 of the 14 Section II criteria. Within the stated 25% to 40%; noted so the tilt is a choice on record.

**O10. Exam 1's Section II criterion roles follow the calibration sample closely.** Parts C, D and E have the same roles in the same order as the sample record in `specs/calibration.yaml`: read permissions, propose, write the command; link a log line to a rule, bound the rule, name another consequence; classify the second attack, cite evidence, detect, add a safeguard. Device, attacks, failure mode and permission task all differ, and R3 fixes the split for Exams 1 to 3. I raise it only so the later comparison audit looks at this form first.

## 5. Scope items the issue names

| Item | Assessment |
|---|---|
| Count tables | Correct. Every table reproduced from the files (section 2). |
| Five decisions answered the same way | No row has five. F2 is one outright duplicate; F3 lists the pairs and triples that need a discriminator. |
| Topic starved of higher-order skills | Topic 5.3 (O3). Topics 1.1 and 1.3 are thin, which suits introductory material. |
| Set positions | Plausible. Sets start at 15 to 19, 23 to 27, 31 to 35, 39 to 44 and 48 to 53; no two layouts match; Q1 to Q14 and Q56 to Q60 never hold a set. |
| AI-support items | Count rule met. Placement and skill alignment are uneven (O4). |
| Difficulty quarters | Rule met. The opening cliff at Q9 is the same on all forms (O2). |
| Section II answerable in 50 minutes | Plausible on all five, with Exams 1, 2, 3 and 5 heavier than Exam 4 (O5, section 7). Not provable before a timed solve. |
| Cluster sizes | Workable: 12 to 41 slots against a cap of 45. A3.10 and A3.11 hold 80 slots and all 25 shared exhibits across five namespaces, so they carry the most coordination. |
| Decision separation | The within-form table and the cross-section list are accurate against the slots I checked (every slot they name has the EK they describe). They are incomplete (F1, F3). |

## 6. LO × exam table: all 79 rows

Columns: slots; EK statements used over statements in the LO; minimum fingerprint distance between any two slots in the row; demand as recognition / application / judgment.

Verdicts: 56 rows pass, 22 pass with a condition that drafting must hold, 1 is a finding.

| LO | Slots | EKs | Min Δ | Demand | Verdict | Assessment |
|---|---|---|---|---|---|---|
| 1.1.A | E2 Q14, E3 Q11 | 2/2 | 2 | 2/0/0 | Pass | Elicitation as the goal of a message (A.1) against telling a deadline from a threat (A.2). Different statements, both easy recall. Clear of the calibration locate-urgency tuple. |
| 1.1.B | E1 Q15, E4 Q56 | 2/3 | 3 | 2/0/0 | Pass | Fear behind intimidation (B.2) against lost deliberation under urgency (B.3). Δ3. |
| 1.1.C | E3 Q27, E5 Q35 | 2/3 | 2 | 1/1/0 | Pass | Shared login code (C.2) against counterfeit sign-in page (C.3). On Exam 3 the set neighbour Q28 (1.2.C.3) turns on the same shared-code insight; see O6. |
| 1.2.A | E1 Q30, E2 Q23 | 2/2 | 2 | 0/2/0 | Pass, with a condition | Both slots use A.2 and both are inverse readings of a sign-in log. Keep E1 Q30 on odd hours or unfamiliar devices and E2 Q23 on the failure burst, or they collapse into one decision. |
| 1.2.B | E2 Q03, E4 Q08 | 2/2 | 2 | 2/0/0 | Pass | Predictable recipe (B.1) against a researched word list (B.2). Exam 1 carries no 1.2.B slot, which keeps its Part A basis (1.2.B.2) open. E4 Q08 sits on the form whose Part B is a dictionary attack: different statement, mild term priming only. |
| 1.2.C | E1 Q05, E3 Q28, E5 Q36 | 3/3 | 2 | 1/0/2 | Pass | Unique stored passphrase (C.1), residual risk of a shared code (C.3), personal hints with a second factor (C.2+C.3). Three decisions. |
| 1.3.A | E3 Q60, E5 Q34 | 2/2 | 2 | 2/0/0 | Pass, with a condition | Tool-making skill (A.1) against the named-only motive list (A.2, recognition as required). E5 Q34 shares Exam 5 with Q10 (2.1.B.5, financial motive); give Q34 a non-financial motive. |
| 1.3.B | E1 Q25, E4 Q44 | 2/3 | 3 | 2/0/0 | Pass | Jamming effect (B.2) against war driving (B.3). Δ3. Evil twin (B.1) is left to Exam 4 Part A and E3 Q51. |
| 1.3.C | E2 Q51, E4 Q45 | 3/3 | 3 | 1/0/1 | Pass | Who can observe VPN traffic (C.3) against name check with data sensitivity (C.1+C.2). Δ3. All three statements used. |
| 1.4.A | E2 Q05, E3 Q08, E4 Q26 | 3/6 | 2 | 3/0/0 | Pass | Fluent phishing (A.2), cloned voice (A.1), planted training claims (A.4). Three statements; all recognition. |
| 1.4.B | E1 Q17, E4 Q25, E5 Q53 | 3/4 | 2 | 1/1/1 | Pass | Shared secret (B.1), independent confirmation of AI output (B.4), nothing sensitive into a chatbot (B.3). |
| 1.5.A | E1 Q39, E2 Q31, E5 Q18 | 3/3 | 2 | 0/0/3 | Pass, with a condition | A.1, A.2 and A.3 are one rule (a qualified person reviews before use) applied to settings, code and detection rules. The three slots stay distinct only if each key turns on the defect in the displayed proposal. A key that says only 'have an expert review it' answers all three. |
| 1.5.B | E3 Q42, E4 Q01, E5 Q22 | 4/4 | 3 | 2/0/1 | Pass | Rapid labelling (B.2+B.4), alert or automatic response (B.3), event volume (B.1). E5 Q22 and E2 Q56 (3.5.B.1) rest on the same volume fact across forms; acceptable. |
| 2.1.A | E1 Q16, E3 Q29, E5 Q38 | 4/8 | 2 | 3/0/0 | Pass | Authority, pretexting, scarcity against urgency. Three tactics. All easy recognition from a message. |
| 2.1.B | E2 Q17, E4 Q27, E5 Q10 | 3/5 | 2 | 3/0/0 | Pass | Insider, hacktivist, criminal organization. Three categories. |
| 2.1.C | E2 Q28, E3 Q46, E5 Q56 | 6/7 | 2 | 0/3/0 | Pass | Recon to first access, persistence against lateral movement, action and concealment. Six phases over three slots, all application. |
| 2.1.D | E1 Q57, E2 Q07, E4 Q24, E5 Q33 | 7/7 | 2 | 1/2/1 | Pass | Write-up completeness, likelihood drivers, asset kind, quantitative loss record. Seven statements over four slots. |
| 2.1.E | E2 Q42, E4 Q60 | 4/6 | 2 | 0/0/2 | Pass | Mitigate and accept residual (E.4+E.5) against avoid and cost-effectiveness (E.2+E.6). Transfer (E.3) is never assessed in the batch. |
| 2.1.F | E3 Q18, E4 Q35 | 2/3 | 2 | 2/0/0 | Pass, with a condition | Both slots use F.3. E3 Q18 explains detective against corrective; E4 Q35 classifies type and function from a table. Keep Q35's key on the type axis (F.2). |
| 2.1.G | E1 Q43, E3 Q24 | 3/4 | 3 | 0/1/1 | Pass | Surviving barrier after a bypass (G.1+G.3) against matching controls to threats (G.2). Δ3. Named-only G.4 unused. |
| 2.2.A | E1 Q18, E3 Q35, E4 Q31, E5 Q01 | 5/6 | 2 | 2/2/0 | Pass | Dumpster diving, piggybacking against tailgating, shoulder surfing, card cloning. Four attacks. |
| 2.2.B | E1 Q49, E2 Q19, E4 Q33 | 4/5 | 2 | 0/2/1 | Pass | Power dependency path (B.3), copying after entry (B.4+B.5), outage severity (B.1+B.3). |
| 2.2.C | E1 Q40, E2 Q34, E3 Q55, E4 Q51, E5 Q47 | 4/4 | 2 | 0/1/4 | Pass, with a condition | Five slots over three tiers: high (E1, E4), low (E2), moderate (E3, E5). E1 Q40 and E4 Q51 share C.2 and differ by direction. E3 Q55 and E5 Q47 share C.3 (foothold gives moderate). See F3. |
| 2.3.A | E2 Q53, E3 Q30 | 2/2 | 2 | 2/0/0 | Pass | Workstation policy rule (A.2) against a training objective (A.1). |
| 2.3.B | E1 Q41, E2 Q15, E3 Q36, E4 Q34, E5 Q25 | 8/8 | 2 | 1/0/4 | Pass | Eight statements over five slots. Only B.5 repeats (E2 Q15 with perimeter, E3 Q36 alone). |
| 2.4.A | E1 Q42, E3 Q10, E4 Q50, E5 Q02 | 4/4 | 2 | 3/1/0 | Pass | Guards, motion sensor, recorded camera, staff reports. Four statements. |
| 2.4.B | E1 Q23, E2 Q37, E4 Q36, E5 Q16 | 4/4 | 2 | 0/1/3 | Pass, with a condition | Camera siting, sensor false alarms, guard plan, stationary guard at a choke point. E4 Q36 and E5 Q16 share B.4; put Q36 on the patrol half and Q16 on the choke point. |
| 2.4.C | E1 Q35, E2 Q06, E3 Q34, E5 Q08 | 3/3 | 2 | 0/4/0 | Pass, with a condition | E2 Q06 and E5 Q08 both rest on C.2 alone (motion alert checked against a camera). See F3. |
| 3.1.A | E1 Q22, E2 Q02, E3 Q26, E4 Q58, E5 Q39 | 4/4 | 2 | 3/2/0 | Pass | MAC flooding cause (E1) and its exposure (E5), DNS poisoning, smurf, ARP poisoning. E3 Q26 does the smurf log reading that 3.5.E.6 would otherwise carry. |
| 3.1.B | E1 Q32, E2 Q33, E3 Q31, E4 Q46, E5 Q26 | 5/7 | 2 | 0/4/1 | Pass | Five slots on five statements (B.1, B.3, B.6, B.7, B.2). The best separated row. |
| 3.1.C | E1 Q31, E2 Q10, E3 Q52, E4 Q30, E5 Q09 | 6/6 | 2 | 0/1/4 | Pass | Low, high by interception, moderate from a scanner record, high by denial of service, spillover. E2 Q10 evaluates a rating from a table; keep it from asking for the highest-risk finding, which is the calibration Q01 tuple. |
| 3.2.A | E2 Q32, E3 Q48, E4 Q49, E5 Q24 | 4/4 | 2 | 3/1/0 | Pass | Switch, VPN, wireless, router policy. Four statements. |
| 3.2.B | E1 Q38, E2 Q27, E3 Q50 | 3/4 | 2 | 1/0/2 | Pass | Encryption upgrade (B.3), signal footprint (B.2), beacon with protection (B.1+B.3). |
| 3.3.A | E1 Q19, E2 Q08, E3 Q13, E4 Q04, E5 Q03 | 3/3 | 2 | 4/1/0 | Pass, with a condition | Three of five slots use A.1 (E1 Q19, E3 Q13, E4 Q04). E1 Q19 and E3 Q13 are both figure slots and mirror each other (segment to label, label to segment). See F3. |
| 3.3.B | E1 Q47, E3 Q33, E4 Q32, E5 Q21 | 4/4 | 2 | 1/1/2 | Pass | Zone policy choice, contained impact, port limit, distinct safeguards. README separates E3 Q33 from Q13. |
| 3.4.A | E1 Q13, E4 Q19, E5 Q48 | 3/4 | 3 | 2/0/1 | Pass | Connection state (A.3), stateless against stateful return traffic (A.2+A.3), application inspection (A.4). |
| 3.4.B | E1 Q33, E2 Q54, E3 Q15, E5 Q30 | 3/3 | 2 | 0/4/0 | Pass | Table-reading decisions with fresh data each time. E2 Q54 and E5 Q30 both use first match (B.2); neither is a trace, so the calibration Q04 tuple is clear. E2 Q54 shares Exam 2 with Q01 (3.4.D.3); see F3. |
| 3.4.C | E2 Q60, E3 Q58, E5 Q12 | 3/3 | 2 | 0/1/2 | Pass, with a condition | E2 Q60 and E5 Q12 both rest on C.3 alone. The stem-only choice and the diagram search differ enough in work done. |
| 3.4.D | E1 Q34, E2 Q01, E4 Q38 | 3/3 | 2 | 0/1/2 | Pass, with a condition | E1 Q34 and E4 Q38 carry the same two statements and both read a configuration. Forward remedy against inverse justification is the only separator. |
| 3.5.A | E1 Q11, E2 Q11, E3 Q40, E4 Q15, E5 Q46 | 4/4 | 2 | 4/1/0 | Pass, with a condition | E2 Q11, E3 Q40 and E5 Q46 all turn on alert-only against able-to-act (A.2, A.3). See F3. |
| 3.5.B | E1 Q26, E2 Q56, E3 Q23, E4 Q52, E5 Q58 | 4/4 | 2 | 2/1/2 | Pass, with a condition | Five slots over four statements. E1 Q26 and E4 Q52 mirror each other on the threshold (B.4). E3 Q23 and E5 Q58 both read the score as a probability (B.3). See F3. |
| 3.5.C | E1 Q45, E2 Q47, E3 Q07, E4 Q10, E5 Q28 | 4/4 | 2 | 1/0/4 | Pass, with a condition | E1 Q45 and E5 Q28 both rest on C.2 alone. See F3. README separates the same-form neighbours. |
| 3.5.D | E1 Q02, E2 Q36, E3 Q56, E4 Q06, E5 Q14 | 4/4 | 2 | 1/1/3 | Pass | False alarms, missed attack, cost, speed, alert workload. README separates the same-form neighbours. E3 Q56 (cost) is the one Exam 3 detector slot the README table leaves out. |
| 3.5.E | E1 Q24, E2 Q16, E3 Q51, E4 Q39, E5 Q27 | 5/7 | 2 | 0/5/0 | Pass | Five slots on five statements (E.2, E.4, E.1, E.5, E.7). No clash with the Exam 2 and Exam 4 Part A attacks. |
| 4.1.A | E1 Q44, E2 Q55, E4 Q48, E5 Q49 | 4/5 | 2 | 4/0/0 | Pass | Embedded, server, mobile, connected appliance. Four statements, all easy. |
| 4.1.B | E1 Q01, E2 Q57, E3 Q53, E5 Q05 | 3/3 | 2 | 3/1/0 | Pass | Worm, fileless, logic bomb against ransomware, trojan. B.2 lists nine types, so three uses do not repeat a decision. |
| 4.1.C | E2 Q39, E3 Q49, E4 Q42, E5 Q11 | 5/7 | 2 | 1/3/0 | Pass | Unpatched flaw, autorun, firmware settings, reachable service with missing filter. |
| 4.1.D | E1 Q21, E2 Q40, E3 Q03, E4 Q09, E5 Q17 | 4/4 | 2 | 0/0/5 | Pass | Moderate, high, low, severity by importance, high against moderate. Five readings of four statements. |
| 4.2.A | E1 Q10, E2 Q21, E3 Q54, E4 Q54, E5 Q31 | 6/6 | 2 | 3/2/0 | Pass | Salted verification, retired hash replacement, fixed repeatable output, why collisions matter, collision conditions. README reserves E1 Q10, E4 Q54 and Exam 5 B(iii). |
| 4.2.B | E1 Q28, E2 Q44, E3 Q09, E4 Q37, E5 Q37 | 5/7 | 2 | 0/0/5 | Pass, with a condition | Five slots on five statements, all judgment under 1.C (documented alignment choice). E2 Q44 (B.3) shares Exam 2 with Part C(i); see F1d. |
| 4.2.C | E1 Q37, E2 Q30, E5 Q15 | 6/6 | 2 | 1/0/2 | Finding | E1 Q37 and E2 Q30 are the same decision. See F2. Each also meets a same-form Section II criterion; see F1b and F1c. |
| 4.2.D | E1 Q08, E2 Q24, E3 Q14, E4 Q21, E5 Q41 | 5/5 | 2 | 1/2/2 | Pass | Lockout, history, length with complexity, expiry, minimum length. E1 Q08 (D.5) shares Exam 1 with Part B(i); see F1a. |
| 4.3.A | E2 Q18, E3 Q06, E4 Q55 | 3/3 | 2 | 1/1/1 | Pass | Acceptable use, installation, password policy. E3 Q06 (A.3) shares Exam 3 with Parts A and C(iii); see F1e. E4 Q55 against B(iii); see F1g. |
| 4.3.B | E1 Q54, E3 Q22, E4 Q29 | 2/2 | 2 | 3/0/0 | Pass | Removal, containment of known malware, signature match. All three are easy stem-only recall. E3 Q22 shares Exam 3 with C(iii); see F1e. |
| 4.3.C | E2 Q41, E4 Q40, E5 Q13 | 2/2 | 2 | 0/1/2 | Pass | Update as remedy, update status record, coverage gap. |
| 4.3.D | E1 Q50, E3 Q39, E5 Q50 | 4/4 | 2 | 0/1/2 | Pass | Outbound transfer filter, local ACL placement, service-specific filter. README reserves E3 Q39 and E5 Q50. |
| 4.4.A | E1 Q03, E1 Q48, E2 Q26, E3 Q32, E4 Q03, E5 Q40 | 6/6 | 2 | 0/6/0 | Pass | Six slots over six statements. E1 Q03 and E4 Q03 share A.1 (reconstruction against indicator). E2 Q26 and E5 Q40 share A.6 (privilege trail against expected behaviour). |
| 4.4.B | E1 Q14, E2 Q52, E3 Q47, E4 Q11, E5 Q51 | 3/3 | 2 | 0/0/5 | Pass | Licence cost against coverage, capable device limits, criticality, central alerting cost, device that cannot run a detector. README names each facet. |
| 4.4.C | E1 Q12, E2 Q12, E3 Q01, E3 Q12, E4 Q22, E5 Q54 | 3/3 | 2 | 2/1/3 | Pass | Scan speed, late interception, host slowdown, evasion, false alarms, preventable loss. README names each facet. E2 Q12 and E5 Q54 share C.2 at different depth. |
| 4.4.D | E1 Q59, E2 Q25, E3 Q25, E4 Q14, E4 Q53, E5 Q32 | 5/5 | 2 | 0/5/1 | Pass | Six slots on five statements. E2 Q25 (time) and E4 Q53 (origin with exposure timing) split D.2 as the README states. |
| 5.1.A | E1 Q51, E2 Q22, E3 Q20, E4 Q13, E5 Q06 | 3/3 | 2 | 1/1/3 | Pass | Three slots share A.3 on different facets: edit and disruption, edit path through mode bits, read severity. Plus A.1 and A.2. |
| 5.1.B | E1 Q46, E2 Q09, E3 Q44, E4 Q17, E5 Q19 | 6/10 | 2 | 1/3/1 | Pass, with a condition | Stored script appears twice (E2 Q09 path, E4 Q17 severity) and missing input check twice (E3 Q44, E5 Q19). SQL injection and traversal are unused in Section I, which protects the calibration tuples and Exam 5 Part A. |
| 5.1.C | E1 Q09, E2 Q49, E3 Q05, E4 Q23, E5 Q52 | 4/4 | 2 | 0/2/3 | Pass, with a condition | High (E1, E5), moderate, low, and the threatened property. E1 Q09 and E5 Q52 share C.2 and are both stem-only hard judgments. See F3. |
| 5.2.A | E1 Q20, E2 Q48, E4 Q20 | 4/5 | 2 | 2/0/1 | Pass | Data states, labels and tiers, PII. |
| 5.2.B | E2 Q13, E3 Q16 | 2/2 | 2 | 2/0/0 | Pass | Cryptography policy against web application security policy. |
| 5.2.C | E1 Q29, E3 Q41, E4 Q43, E5 Q60 | 7/7 | 2 | 1/2/1 | Pass | Role-based with least privilege, mandatory with Bell-LaPadula, discretionary, rule-based. E5 Q60 documents a rule-based condition; keep it away from the calibration Q03 tuple (time and origin conditions to a model name). |
| 5.2.D | E1 Q07, E2 Q59, E3 Q19, E4 Q02, E5 Q45 | 7/7 | 2 | 0/5/0 | Pass | Effective access, symbolic removal, numeric outcome, extended-permission mark, writer class. No translate shape. Each form's Section I form (symbolic or numeric) differs from its Write criterion. |
| 5.3.A | E1 Q27, E2 Q20, E4 Q28, E5 Q23 | 5/5 | 2 | 3/0/1 | Pass | Ciphertext, keyspace effort, shared key handling, block against stream. |
| 5.3.B | E1 Q06, E2 Q04, E3 Q59, E4 Q59, E5 Q42 | 4/4 | 2 | 4/1/0 | Pass | Decrypt operation, block size, AES for stored files, same password both ways, named tools. E1 Q06 and E4 Q59 split B.4 (operation flag, same password); the index carries the command lines both need. |
| 5.4.A | E1 Q36, E2 Q43, E5 Q07 | 4/4 | 2 | 3/0/0 | Pass, with a condition | E1 Q36 and E5 Q07 mirror each other on which key each side uses (A.2). See F3. |
| 5.4.B | E1 Q55, E3 Q57, E4 Q47, E5 Q04 | 5/5 | 2 | 0/2/2 | Pass | Keyspace, average guesses, same-algorithm strength, hardware speed. No calculator needed with powers left symbolic. |
| 5.4.C | E2 Q35, E3 Q02, E4 Q07 | 2/3 | 2 | 1/2/0 | Pass | Public export, family names (named-only at recognition), decryption key. E2 Q35 and E4 Q07 split C.3. |
| 5.5.A | E2 Q38, E3 Q04, E5 Q20 | 3/3 | 2 | 0/0/3 | Pass | Vendor accountability, protective defaults, development-stage safeguards. E5 Q20 is a hard judgment on the one-line A.1; supply the criteria in the exhibit. |
| 5.5.B | E1 Q56, E3 Q43, E4 Q41, E5 Q57 | 2/2 | 2 | 2/1/1 | Pass, with a condition | All four slots carry B.2. Facets: general purpose (E1), sanitizing (E3), rejecting (E4), a configuration change (E5). E1 Q56 and E4 Q41 are both stem-only; keep E1 off the reject outcome. E5 Q57 shares Exam 5 with A(iv); see F1f. |
| 5.6.A | E1 Q52, E2 Q45, E3 Q37, E4 Q18, E5 Q59 | 3/3 | 2 | 2/3/0 | Pass, with a condition | Attribution, decoy (twice), digest signal, access sequence. E2 Q45 and E5 Q59 both rest on A.2 alone. See F3. |
| 5.6.B | E1 Q58, E2 Q50, E3 Q21, E4 Q12, E5 Q55 | 3/3 | 2 | 0/0/5 | Pass | Regulated duties (twice, separated by the README), transfer monitoring, criticality, affordable checks. |
| 5.6.C | E1 Q53, E2 Q58, E3 Q45, E4 Q05, E5 Q44 | 3/3 | 2 | 0/1/4 | Pass, with a condition | Four of five slots are about when a detector reports (C.1, C.2); only E1 Q53 covers a blind spot, and the decoy blind spot in C.3 is unused. See F3. E5 Q44 shares Exam 5 with A(iii); see F1f. |
| 5.6.D | E1 Q60, E2 Q46, E3 Q38, E4 Q57, E5 Q43 | 3/3 | 2 | 1/4/0 | Pass, with a condition | E1 Q60 and E2 Q46 are both 'find the file whose digest differs' (D.3), in a terminal and in a table. E3 Q38 and E4 Q57 are the two D.2 lookups the README separates. See F3. |
| 5.6.E | E1 Q04, E2 Q29, E3 Q17, E4 Q16, E5 Q29 | 4/4 | 2 | 0/5/0 | Pass, with a condition | Oversized request twice (E1 Q04, E5 Q29), SQL markers, traversal path, script tags. See F3. E5 uses E.3 because its Part A owns E.1. |

## 7. Section II matrix

| Form | Device | Split | Criteria needing two or more sources | Busiest source | Assessment |
|---|---|---|---|---|---|
| 1 | Station print server | 2/2/3/3/4 | 9 (one needs three) | S2, 9 criteria | Coherent. A(i) and A(ii) share LOs and sources but ask for the variant and for the corroborating finding, so they score independently. See F1a, F1b, O10. |
| 2 | Orchard sensor gateway | 2/2/3/3/4 | 8 | S1 (mixed), 10 criteria | The widest form: Units 3, 4 and 5, with a zone map as S1. Part D asks three decisions from S1 alone, two of them read from the diagram. Contracts allow a `mixed` source. See F1c, F1d. |
| 3 | Render workstation | 2/2/3/3/4 | 9 (one needs three) | S1, 9 criteria | Coherent; 13 of 16 LO references are Unit 4. Every Section II LO also has a Section I slot on this form, which is why F1e lands here. |
| 4 | Field survey laptop | 3/4/2/2/3 | 4 | S3 and S4, 4 each | The lightest form. All four Part B criteria read S4 alone, and Parts C and D read S3 alone. README reserves A(ii) and B(ii) carefully. See F1g. |
| 5 | Stockroom database host | 4/3/2/3/2 | 8 | S1, 8 criteria | Coherent. S6 supports one criterion only. As on Exam 3, every Section II LO also has a Section I slot here. See F1f, O8. |

Each form has 14 binary criteria, all five verbs, one Write criterion at 2.D on LO 5.2.D, one 2.B and one 3.B criterion, and skills from the same six the calibration lists. No two forms share a device, password attack, second attack, firewall failure, permission task or source-kind mapping. No form uses the calibration's device role or its second attack.

**Fifty minutes.** The plan is 8 minutes to read six sources, 35 minutes for 14 criteria and 7 minutes to check citations. The arithmetic is right and the per-criterion allowance of 2½ minutes is reasonable for single-source criteria. For Exams 1, 2, 3 and 5, more than half the criteria require cross-reading, and one source is consulted for 8 to 10 criteria. I judge all five answerable in 50 minutes if each source stays short, and Exam 4 comfortably so. The blueprint sets no row or word budget for Section II sources. Add one to the drafting issue for Section II, and make a timed solve of each form a condition of its review, as the README already anticipates.

## 8. Section I timing and reading

| Form | Easy / medium / hard | Planned seconds | Share of 4,800 |
|---|---|---|---|
| 1 | 16 / 29 / 15 | 4,255 | 88.6% |
| 2 | 14 / 32 / 14 | 4,270 | 89.0% |
| 3 | 16 / 29 / 15 | 4,255 | 88.6% |
| 4 | 14 / 31 / 15 | 4,295 | 89.5% |
| 5 | 15 / 29 / 16 | 4,300 | 89.6% |

The forms differ by 45 seconds at most and leave about 8 minutes of the 80-minute window. The working reading budget adds up: 60 × 68 words, plus 24 individual exhibits × 55, plus 5 sets × 120, gives 6,000 words against a range of 5,500 to 7,000. A 55-word exhibit is roughly six log rows at the length of the calibration's example lines, which is short for slots such as E1 Q59 (many accounts) or E5 Q43 (a change window); the 1,000-word headroom covers that. These are R6 assumptions that only drafted items can confirm, as the README says.

The practice timing decision merged at this commit uses 80 and 50 minutes for standard timing and scores Section II out of 14, which agrees with the blueprint.

## 9. Gate acceptance criteria at this commit

| Criterion | Status from the tree |
|---|---|
| Two independent reports name the commit | This report names `d19a50590ce9fd3ace1a107f3c5ab497f2c45374`. I did not read the other. |
| Each report covers every LO row and says so | Yes. Section 6 has all 79 rows. |
| No open finding remains | F1, F2 and F3 are open. O1 to O10 need dispositions. |
| `apcy blueprint check` passes at the frozen commit | Passes at this commit. A fix commit will need a re-run. |
| Frozen hashes on the tracker and pinned by a test | No test pins blueprint hashes in this tree. Staged separately by the parent, as stated in my brief. |
| `docs/drafting/` states how a slot change is requested | Not in this tree. `drafter-brief.md` tells a drafter to "ask for a slot change" without a procedure. Staged separately by the parent. |
| No drafting issue in progress | Not checked; I made no GitHub reads beyond issue 24. `exams/exam-1` to `exam-5` hold only a README each. |
| Self-gates merged and green | All nine exist and run: `validate`, `verify`, `blueprint conform`, `keys check`, `dupes`, `registry check`, `lint safety`, `lint style`, `frq check` and `frq gate`. Their tests pass. |

One point for the gate comment: `registry/gates.txt` runs `validate` and `verify` on fixtures only and does not run `blueprint conform` or `keys check` at all. On the empty exam directories those two commands exit 0 with a warning. So `make check` and CI will not apply four of the nine self-gates to `exams/exam-N` when drafting starts, unless `gates.txt` gains those lines or each drafting PR runs them by hand. `review-brief.md` P12 already says this for `verify`.

## 10. File hashes at this commit (SHA-256)

Computed from the `git archive` of the commit, for cross-checking against the tracker.

| File | SHA-256 |
|---|---|
| `blueprints/README.md` | `2bb0e19fec825c6a81251e1d6b63d49ee4b55e7d4e5d5ab9a75ad5efbb4b3ed9` |
| `blueprints/exam-1.yaml` | `7d74ae641f76df85ab2a39da332f04bdcfa428a69487ccdf6898b53492e79d94` |
| `blueprints/exam-2.yaml` | `8ac6ed838dbf31cd12b5bddfa69f2083d6b67bf05eb243db8491abd212443e0c` |
| `blueprints/exam-3.yaml` | `d554ab330eeb615345d0baec0a76110c3397117a6c4c7cf524aaef71f10a73e7` |
| `blueprints/exam-4.yaml` | `928038275ff83dc8c7b3cfeb88fe721dcf93d13def567222f5ffa9d8bddd9172` |
| `blueprints/exam-5.yaml` | `ff1fbfbd9a8b42b816fb08c0c69606114ec35d193af843e3f4d21d151bdb52c5` |
| `blueprints/frq-matrix.yaml` | `2e63a5ffe983720b7223c0c36d8fc250e7ef20b5c5d3a2a4c83a9a07236f2f5d` |
| `blueprints/vocab.yaml` | `63246d4fea6e1a88837a3826a8b6917e428e5660bf495146b820f85c0a713257` |
| `registry/scenarios.yaml` | `7f0f4eb3efcfee7530f7a0fafc443242e9982dd741b42965efec00dadf78b5f6` |

Resolving F1 to F3 as recommended changes `blueprints/README.md`, and the exam files only if an `ek` list is moved, so these hashes are not the ones to pin.

## 11. What would turn this into APPROVE

1. F1: a reservation and a test pin for each of the seven pairs, or a recorded acceptance for each.
2. F2: Exam 1 Q37 reserved to a facet other than the two-kinds rule.
3. F3: a cross-form reservation table for the fifteen entries, or a recorded acceptance.
4. A disposition line for each of O1 to O10.
5. `apcy blueprint check` and `pytest tests/test_exam_plans.py` green at the fix commit, and a re-check of the changed lines.
