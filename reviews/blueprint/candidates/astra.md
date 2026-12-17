# Issue #23 independent bakeoff verdict

**Select A (e39c566) as the integration base, subject to corrections before freeze.** Both candidates pass the production checks on main 3ba5884. A offers better protection against drift between issues, blueprints, the FRQ matrix and the published tables. Its numbered evidence plans also make the five device cases easier to defend. B (e4889ee) has more three-field differences, leaner EK assignments and useful ideas worth porting.

I used #23 and the scope lines and acceptance criteria of #25–35, the certified framework, calibration, scope boundaries and exam format, and the repository's drafting rules, contracts and checks. The review concerns plan data only. No draft questions, reference material, external research or other verdicts informed the scoring.

## Score

These weights are my judging choices. The acceptance findings below take precedence over the score.

| Criterion | Max | A | B | Reason |
|---|---:|---:|---:|---|
| Batch, IDs, coverage, skills and planned keys | 20 | 20 | 20 | Both pass all quantitative gates and the independent recount. |
| Issue ownership and set design | 15 | 15 | 12 | A explicitly covers all required exhibit families on each form. B needs three set-mix exceptions resolved. |
| MCQ decision diversity and alignment | 25 | 20 | 20 | A spreads LOs better. B varies more fingerprint fields and reuses fewer EKs across pairs. Both have close decisions or weak alignments. |
| Section II evidence and diversity | 20 | 18 | 14 | Both satisfy R3. A specifies source roles and corroboration. B leaves evidence gaps and a closer pair of password variants. |
| Avoid-list and regression protection | 10 | 9 | 6 | A catches same-LO paraphrases, wrong owners and stale reports. B adds useful cross-LO aliases. |
| R6, documentation and scenario capacity | 10 | 10 | 7 | A documents the planning budget and generates tables. B omits several assumptions but has larger exam pools. |
| **Total** | **100** | **92** | **79** | **A wins.** |

## All ten acceptance items

| # | Check | A | B |
|---:|---|---|---|
| 1 | Batch, zero waivers | Pass, five real forms | Pass, five real forms |
| 2 | Registry alone | Pass, also with study and fixtures | Pass, also with study and fixtures |
| 3 | Every slot has an owner, cap 45 | Pass, largest 41 | Pass, largest 40. Clarify figure set with #35. |
| 4 | Avoided MCQ fingerprints and added test | Pass on actual data. Conservative same-LO guard. | Pass on actual data. Alias gaps under mutation. |
| 5 | LO × exam table and fingerprint distance | Pass, 474 pairs, minimum 2 | Pass, 490 pairs, minimum 2 |
| 6 | Five distinct devices, password variants, second attacks, firewall failures and permission tasks, no forbidden pairing | Pass. Five distinct password EKs. | Pass at variant level. Require distinct evidence for default versus stolen credentials. |
| 7 | Unique skill splits and pairwise key distance | Pass, 44–50 | Pass, 41–48 |
| 8 | All assumptions specified and labelled | Pass | **Incomplete** under R6 and the exam-format assumptions |
| 9 | R3 splits and source-to-part mappings | Pass, five distinct mappings | Pass, five distinct mappings |
| 10 | Complete planned keys, counts, runs, periods, sets and distances | Pass | Pass |

Each form's file stem, embedded exam ID, matrix key and registry namespace match exactly from `exam-1` through `exam-5`. Numbers run from 1 to 60 in order. All 25 set IDs per candidate use their own exam prefix and suffixes s01–s05. Neither batch relies on fixture IDs. All required slot fields, including calibration anchors, are present. The controlled vocabularies include all four directions and cover every planned slot and subpart. No item prose was added.

## Evidence from main

Both tips are direct children of provisional integration 5488f37. An ordinary branch merge imports unrelated provisional history and produces conflicts. I isolated the tip delta with `git merge-tree --write-tree --merge-base=5488f37 -Xtheirs 3ba5884 <tip>` and used `git archive` on the result. Before conflict selection, only the contracts paragraph and scenario registry conflicted with this explicit base. Both candidates retain all six Pinecross reservations. I verified each resulting tree against its tip for all 14 changed paths. Only the two-line main study-check addition in the contracts document differs. Neither candidate replaces main's checker code.

| Evidence | A | B |
|---|---|---|
| Merged tree | `a1d9c4fda65e3d6c638987994be9efc02c3568f1` | `0bb0d08c0472f1911f03560388d62c024b4deebf` |
| `apcy blueprint check` | `apcy blueprint check: ok (5 blueprint(s))` | Same |
| `apcy registry check` in a fresh directory with registry alone | `content lint passed` | Same |
| `apcy registry check` with repository content | `content lint passed` | Same |
| `apcy framework check` | `apcy framework check: ok` | Same |
| Two-form fixture blueprint check | `ok (2 blueprint(s))` | Same |
| Relevant pytest run | 1,016 passed | 1,022 passed |
| Candidate-only tests included above | 7 passed | 13 passed |
| Ruff, safety and style | Pass | Pass |

The real batch gate printed `notice: index: specs/framework` and no skipped-coverage notice. The waiver list is empty. Style reported the same pre-existing option-length warnings on fx-verify q02, q08 and q09. An initial concurrent pytest run produced a temporary-directory cleanup warning for A. Dedicated temporary roots cleared it. Include the main Makefile in the archive. Omitting it in a reduced rerun caused the gate-registration test to fail on both candidates. Restoring that unmodified file produced the passing totals shown here.

For reproduction, use Python 3.12.13 with the locked packages and put each archive's `tools` first on `PYTHONPATH`. Run the commands above at that archive root, except for the isolated registry run, which retains the same import path. Use `apcy blueprint check blueprints/fixtures --index blueprints/fixtures/index.yaml --exams 2` for fixtures. Run `pytest -q` on the following modules in `tests`, with a separate temporary root per candidate.

- Both — `test_blueprint.py`, `test_drafted.py`, `test_content_lint.py`, `test_guide_scenarios.py`, `test_framework.py`, `test_contracts.py` and the framework and calibration cases of `test_specs_structure.py` (`test_framework_ids_are_gap_free_and_source_pages_present` and `test_calibration_schema_count_and_short_fields`).
- A — `test_exam_plans.py`. B — `test_blueprint_batch.py`.

## Independent count tables

I recomputed the unit, topic, skill-letter, stimulus, difficulty, key, option-order and cluster rows from the 600 slots and checked the README cells. All matched. I checked question numbers and all four fingerprint components against every LO × form cell. The counts here describe the candidates' practice assumptions under R6. A1 means candidate A, exam 1. The stimulus order is log, configuration/table, message/document, command output, figure and stem-only. Runs give longest run and number of three-letter runs.

| Form | Units 1–5 | Skills 1–3 | Stimuli | Easy/medium/hard | AI | Distinct LOs / EKs | Runs |
|---|---|---|---|---|---:|---:|---|
| A1 | 6/10/14/14/16 | 18/24/18 | 13/10/8/5/4/20 | 16/29/15 | 4 | 59 / 80 | 2/0 |
| A2 | 6/10/14/14/16 | 20/23/17 | 14/8/10/4/4/20 | 14/32/14 | 3 | 60 / 76 | 3/2 |
| A3 | 6/10/14/14/16 | 18/23/19 | 13/10/8/5/4/20 | 16/29/15 | 4 | 59 / 78 | 3/1 |
| A4 | 7/10/13/14/16 | 19/23/18 | 12/10/9/5/4/20 | 14/31/15 | 4 | 59 / 73 | 3/2 |
| A5 | 6/10/14/14/16 | 20/22/18 | 14/9/8/5/4/20 | 15/29/16 | 4 | 60 / 82 | 3/1 |
| B1 | 7/10/13/14/16 | 20/21/19 | 11/12/10/4/4/19 | 15/30/15 | 3 | 57 / 67 | 3/2 |
| B2 | 6/10/13/14/17 | 19/22/19 | 12/9/10/4/3/22 | 15/30/15 | 3 | 57 / 67 | 3/1 |
| B3 | 7/10/14/14/15 | 20/22/18 | 12/8/10/5/4/21 | 15/30/15 | 3 | 58 / 70 | 3/2 |
| B4 | 6/11/13/14/16 | 18/23/19 | 11/11/8/7/2/21 | 15/30/15 | 5 | 58 / 71 | 3/2 |
| B5 | 7/9/15/15/14 | 19/23/18 | 12/12/8/6/4/18 | 15/30/15 | 3 | 58 / 75 | 2/0 |

Topic counts run in index order, grouped by unit. Skill counts run A–D within each category. Each digit is one count.

| Form | Topics by unit | Skill letters by category |
|---|---|---|
| A1 | 12111 / 3313 / 31235 / 3425 / 332215 | 6534 / 7665 / 5445 |
| A2 | 12111 / 4222 / 32135 / 4424 / 332215 | 7544 / 6458 / 4355 |
| A3 | 21111 / 4222 / 32225 / 3335 / 331225 | 6633 / 8465 / 7345 |
| A4 | 11221 / 4312 / 31225 / 3335 / 332215 | 7534 / 6476 / 5454 |
| A5 | 11112 / 4213 / 31235 / 4424 / 322225 | 7544 / 6475 / 6435 |
| B1 | 21211 / 4222 / 31135 / 3425 / 432115 | 6833 / 9444 / 4339 |
| B2 | 11121 / 4222 / 22135 / 3434 / 342314 | 8443 / 8446 / 6238 |
| B3 | 22111 / 5212 / 31235 / 4334 / 431214 | 9353 / 8545 / 3438 |
| B4 | 11211 / 5213 / 31135 / 4325 / 331324 | 6633 / 9455 / 5347 |
| B5 | 22111 / 5211 / 31245 / 4434 / 241223 | 7543 / 8645 / 3258 |

Every grid contains exactly 15 each of A, B, C and D. I independently scanned all contiguous windows of length `max(8, 2p)` for each period p from 2 through 6. None repeat. No set has a single key. Each form has 16 set members. Each candidate has 25 sets of 3–4 consecutive members inside q15–55. All five form layouts differ, and every set mixes at least two skill categories.

| Form pair | 12 | 13 | 14 | 15 | 23 | 24 | 25 | 34 | 35 | 45 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A differing keys | 46 | 44 | 45 | 49 | 44 | 46 | 47 | 47 | 50 | 50 |
| B differing keys | 44 | 46 | 48 | 41 | 42 | 44 | 44 | 45 | 46 | 46 |

## Ownership against #25–35

I derived standalone ownership from topic, and checked set membership, type, common owner and skill mix separately. Each candidate has 220 standalones and 80 set members. The issue estimates are nonbinding.

| Issue | Cluster | Scope | A | B |
|---|---|---|---:|---:|
| #25 | A3.1 | 1.1–1.5 | 16 | 20 |
| #26 | A3.2 | 2.1 | 12 | 15 |
| #27 | A3.3 | 2.2–2.4 | 21 | 20 |
| #28 | A3.4 | 3.1–3.3 | 24 | 19 |
| #29 | A3.5 | 3.4–3.5 | 31 | 32 |
| #30 | A3.6 | 4.1–4.2 | 29 | 29 |
| #31 | A3.7 | 4.3–4.4 | 27 | 30 |
| #32 | A3.8 | 5.1–5.3 | 29 | 28 |
| #33 | A3.9 | 5.4–5.6 | 31 | 27 |
| #34 | A3.10 | Document sets | 39 | 40 |
| #35 | A3.11 | Technical evidence sets | 41 | 40 |

B's `exam-3-s04` (q43–45) is a network figure assigned to #35. It is plausible technical evidence, but figures are outside that issue's listed shared stimulus examples. There are no wrong standalone owners. In B exams 2, 3 and 5, no set is typed `config-table`. The exam-format assumption calls for at least one log, one configuration/table and one prose set per form. Resolve B's three omissions or explicitly justify deviations. The digest terminal output in `exam-2-s03`, figure in `exam-3-s04` and file listing in `exam-5-s02` would be the first reservations to reconsider. Any conversion must preserve stimulus bands and type derivation. A already meets all three targets in every form.

## Do the five forms ask different things?

I grouped all slots by LO and compared each unordered pair, including within-form pairs. The distance is the count of unequal fields among task shape, evidence kind and direction. The concept label contributes zero.

| Measure | A | B |
|---|---:|---:|
| Distinct concepts / LOs / EKs | 300 / 79 / 298 | 300 / 79 / 297 |
| Lowest and highest uses of an LO | 2–6 | 2–10 |
| Same-LO pairs at distance 0 or 1 | 0 | 0 |
| Distance 2 / 3 | 276 / 198 | 207 / 283 |
| Same-LO pairs on the same form | 3 | 12 |
| Pairs with at least one common EK | 102 | 56 |
| Pairs with identical EK sets | 25 | 28 |
| Pairs with identical EK sets, skill and exhibit type | 9 | 7 |
| Slots carrying 1 / 2 / 3 EKs | 214 / 83 / 3 | 251 / 48 / 1 |

B earns credit for 57.8% of pairs differing in all three fields versus A's 41.8%. A covers 59–60 LOs per exam versus B's 57–58. B uses 3.5.E twice on every exam. Overlap is a review signal. A has more multi-EK assignments, so its raw overlap count alone overstates duplication.

- **A, strong separation.** On 4.4.D, exam-1-q59, exam-2-q25, exam-3-q25, exam-4-q14, exam-4-q53 and exam-5-q32 separate rapid attempts across accounts, unusual successful origin, single-account failures, factory login activity, limits of online records and the scope of a reset. The two exam 4 decisions remain distinct when the scenario names are removed.
- **A, close decisions.** Exam-2-q45 and exam-5-q59 share 5.6.A.2, skill 3.A, stem-only context and scenario facts. Explaining decoy contact and predicting a decoy signal can collapse into the same alert rule. Exam-1-q06 and exam-4-q59 both use 5.3.B.4, 2.D and terminal output. Separate the operation being selected from the credential requirement. On exam-1-q60 and exam-5-q43, require an actual time interval from multiple observations in the latter. Otherwise the shift from command output to crypto parameter leaves another digest mismatch decision.
- **B, strong separation.** Exam-3-q03 and exam-4-q01 use the same 5.3.B.4 and 2.D but distinguish finding the operation indicator from reasoning about credential consistency. Exam-2-q60 and exam-5-q54 distinguish a suspected wireless disruption from confirmation with a separate measurement under 3.5.E.2.
- **B, close decisions.** Exam-2-q09 and exam-4-q29 both ask about an unusual login origin from an authentication log under 4.4.D.2. The change from log line to alert detail needs a different decision. Exam-2-q32 and exam-3-q30 both resolve a changed file by digest mismatch. Exam-4-q24 and exam-5-q01 both resolve the recipient's public encryption key. A different display by itself does little here.

### Avoid list

I checked the 20 calibration exclusions by shape, concept and synonyms, evidence and reasoning direction, with the sample ID to LO join as an additional screen. A has zero same-LO plus same-shape hits. B has ten near matches, listed below. I found no complete forbidden MCQ tuple in either real batch. A's 33 Q anchors calibrate a different LO. B's 63 anchors reference format grammars.

| B slot | Avoid ID | Distinguishing feature |
|---|---|---|
| exam-1-q16 | Q08 | Sender mismatch. The alignment problem is separate. |
| exam-2-q17 | Q14 | Wireless lookalike evidence, no ARP association. |
| exam-2-q37 | Q06 | Possession factor. |
| exam-2-q47 | Q17 | Financial motive, different adversary classification. |
| exam-3-q17 | Q20 | Browser script impact, different attack and exhibit. |
| exam-3-q29 | Q05 | Salting, different property and reasoning direction. |
| exam-3-q39, exam-4-q03 | Q21 | Factor diversity and knowledge/biometric sorting, no geographic rule. |
| exam-4-q14 | Q12 | Unexpected startup service, different evidence. |
| exam-5-q22 | Q03 | Group access from permissions, different decision. |

B's exam-1-s01 also reconvenes all three LOs of the calibration email set in the same exhibit family. The actual cues differ, so this is a set-level resemblance risk. Reserve a different combination before reusing that set. A's exam-3-q17 and B's exam-4-q41 require special care around Q11. Preserve the comparison or rule decision and avoid reducing either to naming an attack from a rejected path.

## Section II

Every matrix projects exactly to the five form records, including all 70 subparts per candidate. Each exam references all six sources, uses all five verbs, assesses only skill categories 2–3 and has one permission command under Write. The number of ordered subparts per letter equals the split. There are 14 binary reservations per exam. I reconstructed the following mappings by unioning the source kinds referenced within each letter, ignoring source IDs, reference order and duplicate mentions. L means log, T table, X mixed, S scenario, M message and E excerpt.

| Form | Points A–E | Source kinds A / B / C / D / E | Multi-source subparts | Write |
|---|---|---|---:|---|
| A1 | 2/2/3/3/4 | L / LT / T / LT / LT | 7 | C(iii) |
| A2 | 2/2/3/3/4 | LX / XT / LT / X / XT | 8 | E(iii) |
| A3 | 2/2/3/3/4 | LT / L / LT / T / LT | 9 | D(ii) |
| A4 | 3/4/2/2/3 | LT / T / T / T / LT | 4 | C(ii) |
| A5 | 4/3/2/3/2 | LT / T / LT / T / T | 8 | D(ii) |
| B1 | 2/2/3/3/4 | EL / L / ST / ST / L | 4 | C(iii) |
| B2 | 2/2/3/3/4 | EL / E / LST / ST / LST | 5 | D(iii) |
| B3 | 2/2/3/3/4 | LT / LM / ST / MS / LT | 4 | C(iii) |
| B4 | 3/3/2/4/2 | LT / ST / T / ST / LST | 4 | C(ii) |
| B5 | 4/2/2/3/3 | LS / LM / ST / ST / LM | 4 | C(ii) |

Both pass all R3 comparisons. Mapping variation is stronger in A at the decision level. For example, Write rotates through C, E and D. B keeps the second attack in E on exams 1–3 and Write in C on four forms. Neither uses the prohibited web-server and attack pairing. No case pairs an online password attack with directory traversal.

| Form | Device | Password evidence | Second attack | Firewall failure | Permission decision |
|---|---|---|---|---|---|
| A1 | Station print server | Single-account guesses, 4.4.D.1 | Ransomware | Shadowed deny | Remove other write |
| A2 | Orchard gateway | Confirmed stolen credentials, 4.2.B.5 | Jamming | Source too broad | Numeric duties |
| A3 | Render workstation | Spraying, 4.2.B.4 | Trojan | Reversed direction | Owner execute |
| A4 | Survey laptop | Offline dictionary, 4.2.B.6 | Evil twin | Wrong port | Owner-only key |
| A5 | Stock database | Precomputed matches, 4.2.B.7 | SQL injection | Missing allow before default deny | Add group write |
| B1 | Retail database | Spraying, 4.4.D.3 | SQL injection | Rule order | Numeric change |
| B2 | Clinic file server | Factory credentials, 4.4.D.4 | ARP poisoning | Source too broad | Remove other write |
| B3 | Automation gateway | Tailored guesses, 1.2.B.2 | Smurf | Wrong port | Owner execute |
| B4 | Developer workstation | Rainbow table, 4.2.B.7 | Trojanized tool | State tracking | Owner-only key |
| B5 | Label print server | Stolen credentials, 4.4.D.2 and 4.2.B.3 | Overflow attempt | Missing default deny | Group-only read |

A records the password EK explicitly. The B references are my crosswalk. Under 4.2.B.5 factory and stolen credentials both fall within credential stuffing. B2 A(i–ii) and B5 B(i) can be distinct variants because their indicators differ. Require explicit confirmation in B5 S6 and a factory-account baseline in B2 S6. Unexpected origin alone is only suspicious. B3 B(ii) should distinguish a confirmed tailored list from mere knowledge of public details. The index names tailored lists under 1.2.B.2.

A reserves roles and numbered evidence for each host, including a numbered table for a mixed source. B leaves the row plan implicit. Eleven B subparts refer only to scenario, excerpt or message kinds, including all of B3 D. The contract recognizes evidence rows in logs or numbered tables. Reserve a numbered component for each such source or change the kind and recompute R3. B4 D(i–ii) cites S6 alone. Under 5.6.D.3 a baseline mismatch establishes a change. It cannot on its own classify a Trojan. Require corroborating behavior or an independently identified malicious digest. A3 C(i) already combines approval context and process history. Verify actual joint reasoning and row citations after drafting.

## R6 and registry

A distinguishes the stated format from the practice assumptions throughout its README. Its demand comments give 20 recognition, 20 application and 20 judgment slots per exam. The stated word budget recomputes to 60 × 68 + 24 × 55 + 5 × 120 = 6,000 words per form. Weighting easy/medium/hard by 50/70/95 seconds reproduces 4,255, 4,270, 4,255, 4,295 and 4,300 seconds. These are planning estimates. Actual timing, reading load and independent solvability remain unverified until items exist.

B labels 17 assumptions but leaves out the demand target, per-form exhibit minimums, average prompt-plus-choice and shared prose budgets, counting shared text once, the ±8% reading-load band and the no-calculator/no-reference-sheet assumption. Its timing paragraph defers estimates, which are optional at slot level. The omissions in the assumptions list and undocumented set deviations are the acceptance gap. Clarify the key rule as a maximum run of three with the exact period thresholds. B5 has a maximum run of two.

Both registries preserve the six existing Pinecross identifiers, all nine categories and the fixture pool. A supplies six organizations, eight settings, eight people, 12 hosts, six domains and three blocks for each exam and for study. B supplies 9–12 organizations, 12–15 settings, 14–16 people, 14–16 hosts, 5–7 domains and 5–6 address blocks per exam, including IPv6. Its study pool has two organizations, four settings, three people, five hosts, one domain and four blocks. This suffices for the current study reservation. B itself flags the need for future expansion. No gate requires a separate organization per slot.

## Negative controls

All changes below were made to disposable copies, one defect at a time unless a compensating swap is stated. A rejection means a nonzero command or failing named test. A surviving mutation identifies a gap in regression coverage.

| Mutation | Main gate result | Candidate tests |
|---|---|---|
| Give exam 2 the embedded ID of exam 1 | Both reject file/ID and set-prefix mismatch | No added test needed |
| Copy exam-1-q01's three fields, keep a new concept, to A exam-2-q57 or B exam-3-q27 | Both reject distance 0 | Renaming alone fails |
| Remove exam-1-q01's key | Both reject missing required field | Schema |
| Force ABABABAB or DDDD at the start of exam 1 by swapping later keys while retaining 15 of each letter | Both reject period 2 over eight or run length 4 | Key gate |
| Set exam-1-s01 to A, swapping with later A positions to preserve counts | Both reject uniform set | Key gate |
| Copy exam 1 key grid onto exam 2 | Both reject 0/60 distance | Key gate |
| Give exam 4 the standard split, or give exam 5 exam 4's split | Both reject each mutation | R3 gate |
| Give exam 4 exam 1's source kinds and per-letter union of references, retaining exam 4's split | Both reject repeated mapping | R3 gate |
| Swap only matrix rows 4 and 5 | Both blueprint checks pass | Both matrix consistency tests reject |
| Duplicate the first exam 1 host into exam 2 | Both registries reject | A reports press-elm, B reports hl-invdb01 |
| Change exam-1-q01 to A3.1 | Both pass | A fails ownership and generated tables. All 13 B tests pass. |
| Replace the first slot's concept only in the README | Outside the gate | A fails generated tables. All 13 B tests pass. |
| B only, exchange 1.A and 2.A on exam-1-q11 and q19 | Pass, preserving all totals | All 13 pass with only category 1 left in exam-1-s01. A explicitly checks each set. |

For the avoid tests I ran A's `test_avoid_list_has_no_mcq_collisions` and B's `test_no_slot_matches_an_avoid_entry` against changed YAML. The generic blueprint command accepted the following same-LO controls, so the additional tests matter.

| Synthetic fingerprint on matching LO | A | B |
|---|---|---|
| Q11, A exam-1-q04 or B exam-1-q33, classify / directory-traversal / log-line / forward | Rejected | Rejected |
| Same with concept `path-escape` | Rejected | Missed |
| Q08, A exam-2-q14 or B exam-1-q16, locate / urgency / message-body / inverse | Rejected | Rejected |
| Same with concept `deadline-pressure` | Rejected | Missed |

As a separate matcher-only probe I placed `classify / directory-traversal-from-web-log / log-line / forward` on each exam-1-q01, outside the sample LO. B caught the expanded concept and A missed it. This probes the name matcher, without claiming the seeded LO fits that concept. A's guard also rejects some harmless same-LO/shape combinations. Combine the two approaches with explicit alias tests and keep a human check for semantic equivalence.

## Corrections before freezing A

1. **Resolve the named-only conflict.** A exam-5-q03 is labelled recognition but specifies `explain / diagram-element / consequence` on 3.3.A.3 alone. The index marks VLANs named-only and content rule 2.9 excludes consequence testing. A exam-2-q08 also says `explain` on that EK. Keep the latter strictly at identification level. For q03 a subnet isolation effect under taught 3.3.A.2 fits the same LO and figure. Check its distinction from exam-3-q13, which locates a boundary. Recheck the table after any edit.
2. **Constrain the evidence.** A exam-5 FRQ B(iii) uses `salt-defeats-precomputation` under 4.2.A alone. The Unit 4 open point explicitly identifies that connection as implied. Supply the dependency in S3 or assess the stated cross-account digest property. For exam-4-q21 specify which rotation policy applies under 4.2.D.3. For exam-5-q32 keep the 3.D decision anchored in evidence of exposure, since choosing a reset alone is mitigation.
3. **Separate the close pairs above.** Prioritize the decoy and symmetric-file pairs. Record the actual decision difference in the planning metadata and rerun the distance check and generated tables. Keep A's five FRQ mappings, cluster allocations and key grids.
4. **Retain the current main tools and study behavior.** Apply only the tip delta, preserve the study-check paragraph and Pinecross registrations and rerun both registry modes. Keep the real registry test. Both existing archives pass without weakening the main checker.

### Best ports from B

- **First choice** — use the decision separation in B exam-3-q03 and exam-4-q01 to refine A exam-1-q06 and exam-4-q59. Borrow B exam-1-q56 versus exam-4-q02's distinction between locating an event and explaining its significance for A exam-2-q45 versus exam-5-q59. Preserve A's counts and verify any change of exhibit type.
- **Evidence planning** — adapt B's explicit part links and derived source-mapping equality check, along with A's host, source roles, password EK and numbered-row commitments. B exam-4 A(i–iii) is a useful alternative state-tracking decision if a firewall case must change.
- **Automation** — add B's cross-LO concept aliases and seeded controls, with the two missed synonyms above, and generate the visible key grids and set-level skill summaries with A's table generator. Consider the explicit AI-recommendation evidence type where the recommendation itself is being evaluated.
- **Selective format anchors** — B exam-2-q30–32 has coherent digest-format anchors. Check every proposed port against the available fields. B exam-2-q26 depends on cookie length, absent from the combined web log grammar. B exam-2-q08 assigns a network firewall grammar to a wall-port security finding. B exam-1-q16 relies on a sender-domain discrepancy beyond the two tagged EKs' stated cues, and B exam-1-q27's digest utility selection needs a clearer match to the 3.D attack-identification skill. Leave these out pending correction.
- **Scenario breadth** — B's separate IPv6 prefixes and larger exam name pools are useful if more names are needed. Add only disjoint entries and retain A's larger study pool. B's synthetic lint-test isolation is optional because A passes the main tests with the populated registry.

**Decision boundary.** A is the stronger blueprint contract for #23. Approval to freeze should follow the alignment fixes and a rerun of the gates. A passing plan cannot establish that future wording is novel, that a source actually proves an answer or that a student can finish the drafted form in time.
