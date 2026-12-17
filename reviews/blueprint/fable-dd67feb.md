# Blueprint freeze review: independent report (Fable)

| | |
|---|---|
| Gate | #24, A2.3 "Review and freeze the five blueprints" |
| Commit reviewed | `dd67feb281d4eeab3077830ae82a9dd8dc2cf7f7` ("Plan five exam blueprints and verify question diversity (#156)") |
| Reviewer | Claude Fable 5.2 (`claude-fable-5-2`), acting as an independent clean-room review agent |
| Date | 2026-12-17 |
| Room | ROOM-CLEAN |
| Verdict | **CHANGES** |

## 1. Verdict

**CHANGES.** The production check passes and every count, set, key, difficulty and cluster rule is met. The full read of the objective-by-exam table found no row where five forms ask one decision.

The findings are of a kind the check cannot see. It compares slots only within one objective and only inside Section I. On the same form, seven slots repeat or state a Section II criterion (F-1), and nine groups of standalone slots from neighboring objectives share one keyed fact (F-2). One more slot is a synonym of an excluded sample item (F-3).

Twenty slot edits fix all of it. Nineteen change the knowledge statement and concept label; one changes the task shape. No count, key, position, difficulty or set changes. I applied the 20 edits to a scratch copy: `apcy blueprint check` still passes, and so do the 102 plan tests.

One gate criterion outside the blueprint is also unmet: `docs/drafting/` does not yet say how a slot change is requested after the freeze.

**Main has moved since this commit.** When I finished, `origin/main` was at `c027bc3`, three commits ahead. One of them, `e8c4d29` ("Separate five repeated decisions across exam sections (#23) (#162)"), changes `blueprints/exam-2.yaml`, `blueprints/exam-4.yaml`, `blueprints/frq-matrix.yaml` and `tests/test_exam_plans.py`. I did not read those commits, since my brief was this commit only. They may already cover part of F-1 (Exam 2 Q25, Exam 4 Q53 and Q54 are candidates). The hashes in Appendix B describe `dd67feb` and are not the hashes to freeze.

### Minimum fixes

Each row changes `ek` and `fingerprint.concept` only, unless marked. The concept labels are suggestions; any unused label will do.

| # | Slot | Now | Change to | Finding |
|---|---|---|---|---|
| 1 | Exam 1 Q14 (4.4.B) | `[4.4.B.1]` low-memory-monitor | `[4.4.B.2]` per-device-licence-fit | F-2 |
| 2 | Exam 1 Q54 (4.3.B) | `[4.3.B.1]` quarantine-isolation | `[4.3.B.2]` recurring-signature-comparison | F-1 |
| 3 | Exam 1 Q58 (5.6.B) | `[5.6.B.2]` high-value-data-monitoring | `[5.6.B.3]` regulated-data-monitoring-duty | F-1 |
| 4 | Exam 2 Q25 (4.4.D) | `[4.4.D.2]` unusual-origin-success | `[4.4.D.3]` many-account-attempt-lines | F-1 |
| 5 | Exam 2 Q36 (3.5.D) | `[3.5.D.1]` peak-load-detection-lag | `[3.5.D.4]` undetected-variant-harm | F-2 |
| 6 | Exam 2 Q47 (3.5.C) | `[3.5.C.1]` fast-known-pattern-monitor | `[3.5.C.3]` critical-service-hybrid-fit | F-2 |
| 7 | Exam 2 Q52 (4.4.B) | `[4.4.B.2]` fleet-monitoring-cost | `[4.4.B.1]` weak-hardware-detector-fit | F-2 |
| 8 | Exam 3 Q07 (3.5.C) | `[3.5.C.3]` critical-traffic-hybrid | `[3.5.C.1]` high-volume-signature-fit | F-2 |
| 9 | Exam 3 Q09 (4.2.B) | `[4.2.B.4]` broad-guess-exposure | `[4.2.B.5]` preset-login-exposure | F-1 |
| 10 | Exam 3 Q13 (3.3.A) | `[3.3.A.2]` subnet-boundary | `[3.3.A.1]` screened-zone-location | F-2 |
| 11 | Exam 3 Q21 (5.6.B) | `[5.6.B.2]` critical-file-review | `[5.6.B.1]` low-cost-file-monitor | F-2 |
| 12 | Exam 3 Q37 (5.6.A) | `[5.6.A.3]` digest-inventory-signal | `[5.6.A.1]` seldom-used-file-access-signal | F-2 |
| 13 | Exam 3 Q39 (4.3.D) | `task_shape: trace` | `task_shape: apply-rule` (statements and concept stay) | F-3 |
| 14 | Exam 4 Q06 (3.5.D) | `[3.5.D.4]` silent-detector-warning | `[3.5.D.1]` faster-response-evidence | F-2 |
| 15 | Exam 4 Q12 (5.6.B) | `[5.6.B.1]` organization-wide-transfer-monitor | `[5.6.B.2]` closer-watch-for-critical-data | F-2 |
| 16 | Exam 4 Q37 (4.2.B) | `[4.2.B.5]` default-account-exposure | `[4.2.B.4]` common-password-across-accounts | F-1, F-2 |
| 17 | Exam 4 Q53 (4.4.D) | `[4.4.D.5]` offline-evidence-limit | `[4.4.D.2]` unexpected-origin-sign-in-signal | F-1 |
| 18 | Exam 4 Q54 (4.2.A) | `[4.2.A.6]` cross-account-hash-separation | `[4.2.A.4]` deprecated-digest-retirement | F-1 |
| 19 | Exam 5 Q32 (4.4.D) | `[4.4.D.1, 4.4.D.5]` | `[4.4.D.5]` only (concept stays) | F-1 |
| 20 | Exam 5 Q54 (4.4.C) | `[4.4.C.1, 4.4.C.3]` low-overhead-scan-tradeoff | `[4.4.C.2]` last-line-host-detection | F-2 |

Outside the blueprint:

| # | Where | Minimum fix | Finding |
|---|---|---|---|
| 21 | `docs/drafting/` | State the post-freeze procedure: a slot change needs an issue, a recorded decision, and an update of the pinned hash in the same pull request. | G-1 |
| 22 | Tracker and tests | After the fix commit, post the new hashes on #24 and pin them in a test. | G-2 |

The other acceptable route for F-2 is any assignment under which no form keys two standalone slots to the same mirrored fact. The table above is one assignment that I have verified.

## 2. Scope, room and method

**Read.** A `git archive` of the commit, unpacked in a temporary directory outside the checkout. From it: `blueprints/` (five exam plans, the Section II matrix, the vocabulary, the README), `registry/scenarios.yaml`, `registry/gates.txt`, `docs/drafting/` (blueprint rules, content rules, drafter brief, review brief), `docs/contracts.md`, `specs/framework/unit-1.yaml` to `unit-5.yaml`, `specs/exam-format.md`, `specs/calibration.yaml`, `specs/scope-boundaries.md`, `tools/apcy/` and the two plan test modules. Issue #24 on the tracker.

**Not read.** Any other review, anything under `reviews/` or `audits/`, the interface specs, any original reference or discovery file, and any source outside the repository. I did not read the other freeze report, so this one is independent of it. I did not read the three commits after `dd67feb`.

**Not done.** No item or free-response text was drafted. The checkout and the tracker were not written to. No other agent was used.

**Method.** I ran the repository's own checks, then recomputed every count table with my own scripts and compared the results with the generated tables in the README. I read all 300 slots beside the framework text of their knowledge statements, row by row for the 79 objectives. I then compared slots across objectives on the same form, including against the 14 Section II criteria of that form, because the fingerprint rule does not look there. Last, I applied my proposed fixes to a second scratch copy and reran the checks.

## 3. Tool checks at the commit

| Check | Result |
|---|---|
| `uv sync --locked` | ok |
| `uv run apcy blueprint check` (production plans) | `apcy blueprint check: ok (5 blueprint(s))`, exit 0 |
| `uv run apcy blueprint check blueprints/fixtures --index blueprints/fixtures/index.yaml --exams 2` | `ok (2 blueprint(s))`, exit 0 |
| `uv run apcy registry check` | `content lint passed`, exit 0 |
| `uv run pytest -q tests/test_exam_plans.py tests/test_blueprint.py` | 102 passed |
| `make check` (ruff, the full test suite, then every line of `registry/gates.txt`) | exit 0; 2,236 tests passed, 19 skipped |
| Check runs recorded on the commit | `guard`, `content`, `dupes`, `app`, `app-e2e`: all success |

## 4. Count tables

My recomputation matches the README tables on every line.

| Measure | Rule | Exam 1 | Exam 2 | Exam 3 | Exam 4 | Exam 5 |
|---|---|---|---|---|---|---|
| Slots | 60 | 60 | 60 | 60 | 60 | 60 |
| Units 1 to 5 | band per unit | 6/10/14/14/16 | 6/10/14/14/16 | 6/10/14/14/16 | 7/10/13/14/16 | 6/10/14/14/16 |
| Skill categories 1/2/3 | each in band, splits differ | 18/24/18 | 20/23/17 | 18/23/19 | 19/23/18 | 20/22/18 |
| Demand rec/app/jud | 20/20/20 | 20/20/20 | 20/20/20 | 20/20/20 | 20/20/20 | 20/20/20 |
| Difficulty E/M/H | 15/30/15, each within 2 | 16/29/15 | 14/32/14 | 16/29/15 | 14/31/15 | 15/29/16 |
| Stem-only | 20 | 20 | 20 | 20 | 20 | 20 |
| Keys per letter | 15 | 15 each | 15 each | 15 each | 15 each | 15 each |
| Longest key run; runs of 3 | 3; at most 2 | 2; 0 | 3; 2 | 3; 1 | 3; 2 | 3; 1 |
| Sets; slots in sets | 5; 15 to 18 | 5; 16 | 5; 16 | 5; 16 | 5; 16 | 5; 16 |
| AI output reviews | 3 to 6 | 4 | 3 | 4 | 4 | 4 |
| Planned seconds | at most 4,400 | 4,255 | 4,270 | 4,255 | 4,295 | 4,300 |
| Distinct objectives | | 59 | 60 | 59 | 59 | 60 |
| Section II criteria | 14 | 14 | 14 | 14 | 14 | 14 |

Across the batch: 79 of 79 objectives are used, each at least twice (13 objectives twice, 22 three times, 15 four times, 26 five times, 3 six times). 298 of 335 knowledge statements are keyed at least once (89.0%). The four named-only statements in use (1.3.A.2, 3.3.A.3, 5.3.B.3, 5.4.C.1) all sit at recognition and easy. Key grids differ in 44 to 50 positions between forms. No set uses one letter throughout.

The scenario registry gives each form its own namespace, and the first hostname of each matches the Section II device (press-elm, dew-hub, cel-forge, cairn-kit, tally-bay).

## 5. Full read of the objective-by-exam table

I read every one of the 79 rows. Appendix A lists each row with all of its slots and a verdict, and accounts for all 79.

**No row has five equivalent decisions.** Within a row, slots differ in at least two of task shape, evidence kind and direction. Of the 474 same-objective pairs, 274 differ in two fields and 200 in all three, which matches the README. More to the point, the slots of a row mostly rest on different knowledge statements. The four rating objectives (2.2.C, 3.1.C, 4.1.D, 5.1.C) were the likeliest place for five identical answers, and the plan avoids it: each form takes a different statement and so lands in a different rating band.

Of the 79 rows, 48 are clean, 19 carry a watch note for drafters, and 12 contain a slot named in a finding below.

### F-1. A Section I slot states or repeats a Section II criterion on the same form

Content rule 1.7 forbids any stem, option or stimulus from stating the answer to another question on the form, free response included. Rule 1.3 wants two questions on one objective to ask different decisions. `apcy blueprint conform` binds a drafted item to its slot's statement set, so a slot keyed to the fact a free-response criterion asks for stays keyed to it.

| Form | Section I slot | Section II criterion | Why it matters | Fix |
|---|---|---|---|---|
| 4 | Q53, 4.4.D.5: sign-in records cannot show guessing done away from the service. Explain, consequence, set s05. | B.ii, 4.4.D: explain the absence of login attempts. Justify, consequence. | Same explanation, same form. The set and the free response are also both hash-exposure incidents. | #17. Relabel set s05 so the form does not carry two digest-exposure stories. |
| 4 | Q54, 4.2.A.6: per-account salts. | B.iii salt and length controls; B.iv purpose of the stored verifier (4.2.A). | The keyed fact of Q54 is a scoring point of B.iii. | #18 |
| 2 | Q25, 4.4.D.2: locate the success from an unusual origin. Locate, log line, inverse. | C.ii, 4.4.D: locate the anomalous session origin. Locate, event sequence, inverse. | Same task on the same evidence type; one field apart. | #4 |
| 3 | Q09, 4.2.B.4: one common password tried across many accounts. | B.i: determine that the login results show that attack. The matrix names 4.2.B.4 as the password statement of this form. | The only form whose free-response password statement is also a Section I key basis. | #9 with #16 |
| 1 | Q54, 4.3.B.1: quarantine isolates a malicious file. Explain. | E.iv, 4.3.B: explain containment by quarantine. Explain. | Same explanation. | #2 |
| 1 | Q58, 5.6.B.2: prioritize monitoring of high-value data. Prioritize, remedy. | E.iii, 5.6.B: prioritize a queue integrity monitor. Prioritize, remedy. | One field apart, same statement family. | #3 |
| 5 | Q32, 4.4.D.1 with 4.4.D.5. | B.ii, 4.4.D: reset policy for exposed accounts. | The second sentence of 4.4.D.1 is the reset rule that B.ii asks the student to produce. | #19 |

### F-2. Two standalone slots on one form are keyed to the same fact

The framework states several facts three times, once each for networks, endpoints and data: which detector is faster, which suits weak hardware, which misses new attacks, and that critical assets earn closer watching. The fingerprint rule compares only slots that share an objective, so these mirrors pass. A student who knows the one fact answers both questions.

| Form | Slots | Shared fact | Fix |
|---|---|---|---|
| 1 | Q12 (4.4.C.1), Q14 (4.4.B.1) | Signature matching is lighter and faster on weak devices. | #1 |
| 2 | Q36 (3.5.D.1), Q47 (3.5.C.1) | High volume favors signature matching because it is faster. | #5, #6 |
| 3 | Q07 (3.5.C.3), Q21 (5.6.B.2), Q47 (4.4.B.3) | Critical assets earn hybrid or closer monitoring. Q07 and Q47 are both prioritize and remedy. | #8, #11 |
| 3 | Q37 (5.6.A.3), Q38 (5.6.D.1) | Digest against baseline. Adjacent, both infer and inverse. | #12 |
| 3 | Q13 (3.3.A.2), Q33 (3.3.B.1, .2) | A subnet limits how far a breach spreads. | #10 |
| 4 | Q06 (3.5.D.4), Q10 (3.5.C.4) | Signature matching misses new or evaded attacks. Both stem-only and inverse. | #14 |
| 4 | Q11 (4.4.B.2), Q12 (5.6.B.1) | A third-party service costs more and covers the whole fleet or organization. Adjacent, both compare and forward. | #15 |
| 4 | Q14 (4.4.D.4), Q37 (4.2.B.5) | Attempts with default credentials. Both event sequences. | #16 |
| 5 | Q51 (4.4.B.1), Q54 (4.4.C.1, .3); Q14 (3.5.D.1, .3) against Q54 | Signature matching on limited hardware; false-alarm rate. | #20 |

Two residues remain after the fixes and are acceptable with care. Exam 4 Q10 (3.5.C.4) and Q22 (4.4.C.3) both touch signature evasion; Q22 must be drafted on the false-alarm half of its statement. Exam 3 Q07 moves to detector speed under load while Exam 3 Q01 (4.4.C.1) stays; Q01 must be drafted on the host slowdown in its statement, which its concept label `resource-contention` already points to.

### F-3. A synonym of an excluded sample item

The README's calibration exclusions reject a trace of rule precedence "regardless of exhibit or direction". Exam 3 Q39 (4.3.D.1 and .2, trace, table row, forward, concept `host-priority-outcome`) is that task on a host firewall. The alias list in `tests/test_exam_plans.py` catches `acl-precedence`, `precedence`, `rule-order` and `first-match`, and misses `priority`.

Fix #13 changes the task shape to `apply-rule`. It keeps two-field distance from Exam 1 Q50 and Exam 5 Q50, and it also separates Q39 from Section II part E.i on Exam 3 (a trace of a reversed filter), which is one field away today. Adding `priority` to the alias list is recommended.

## 6. Higher-order starvation

Counts over all five forms, by topic. "jud" is judgment demand; H is hard.

| Topic | Slots | rec/app/jud | E/M/H | Topic | Slots | rec/app/jud | E/M/H |
|---|---|---|---|---|---|---|---|
| 1.1 | 6 | 5/1/0 | 4/2/0 | 3.4 | 13 | 2/6/5 | 2/3/8 |
| 1.2 | 7 | 3/2/2 | 1/5/1 | 3.5 | 25 | 8/8/9 | 5/12/8 |
| 1.3 | 6 | 5/0/1 | 3/3/0 | 4.1 | 17 | 8/4/5 | 5/8/4 |
| 1.4 | 6 | 4/1/1 | 2/4/0 | 4.2 | 18 | 5/4/9 | 2/13/3 |
| 1.5 | 6 | 2/0/4 | 2/3/1 | 4.3 | 12 | 4/3/5 | 4/4/4 |
| 2.1 | 19 | 9/6/4 | 7/9/3 | 4.4 | 23 | 2/12/9 | 2/12/9 |
| 2.2 | 12 | 2/5/5 | 4/4/4 | 5.1 | 15 | 2/6/7 | 1/7/7 |
| 2.3 | 7 | 3/0/4 | 3/3/1 | 5.2 | 14 | 5/7/2 | 4/8/2 |
| 2.4 | 12 | 3/6/3 | 5/4/3 | 5.3 | 9 | 7/1/1 | 3/6/0 |
| 3.1 | 15 | 3/7/5 | 1/8/6 | 5.4 | 10 | 4/4/2 | 3/7/0 |
| 3.2 | 7 | 4/1/2 | 4/3/0 | 5.5 | 7 | 2/1/4 | 1/3/3 |
| 3.3 | 9 | 5/2/2 | 4/4/1 | 5.6 | 25 | 3/13/9 | 3/15/7 |

**No topic is fully starved.** Every topic has at least one application or judgment slot, and every unit has judgment slots on every form.

Two topics are thin:

- **1.1** has no judgment slot and no hard slot in six uses. Its three objectives are worded at recognition level, so this follows the framework.
- **5.3** is 7 of 9 at recognition and is recognition-only on Exams 1, 2, 3 and 5. Its one judgment slot is Exam 4 Q28.

Six topics have no hard slot in the batch: 1.1, 1.3, 1.4, 3.2, 5.3, 5.4. Fourteen objectives are recognition-only: 1.1.A, 1.1.B, 1.2.B, 1.3.A, 1.3.B, 1.4.A, 2.1.A, 2.1.B, 2.1.F, 2.3.A, 4.1.A, 4.3.B, 5.2.B, 5.4.A. Most are "recognize" or "identify" objectives. Five are worded "explain" or "determine" (1.1.B, 1.2.B, 1.4.A, 4.3.B, 5.4.A) and could carry more.

I do not make this a required change. The 20/20/20 demand quota is fixed per form, so lifting one topic lowers another, and the heavy topics (3.4, 3.5, 4.4, 5.1, 5.6) are the ones the Section II task draws on. If the gate owner wants more margin, the cheapest lift is one application slot in 5.3 on Exam 2 or Exam 5, traded with a 5.6 slot on the same form.

One observation sits above the blueprint. `specs/calibration.yaml` profiles the sample at 2 recognition items of 22 (9%); the plan uses 20 of 60 (33%) under the R6 assumption in `specs/exam-format.md`. That is a decision of the format spec, recorded as an assumption, and not a blueprint defect. It does make the forms easier in mix than the sample profile.

## 7. Set positions

| Form | s01 | s02 | s03 | s04 | s05 | Gaps between sets |
|---|---|---|---|---|---|---|
| 1 | Q15–17 message | Q24–26 log | Q32–34 table | Q40–43 message | Q51–53 log | 6, 5, 5, 7 |
| 2 | Q17–19 message | Q23–26 log | Q31–33 message | Q39–41 table | Q48–50 message | 3, 4, 5, 6 |
| 3 | Q19–21 command output | Q27–29 message | Q34–36 log | Q42–45 message | Q50–52 table | 5, 4, 5, 4 |
| 4 | Q16–18 log | Q25–27 message | Q33–36 table | Q44–46 message | Q53–55 message | 6, 5, 7, 6 |
| 5 | Q18–20 message | Q26–28 log | Q35–38 message | Q43–45 command output | Q49–51 table | 5, 6, 4, 3 |

All 25 sets sit between Q15 and Q55, are consecutive, and start at a different question on each form. Each form has four sets of three and one of four. Every set spans at least two skill categories. Message sets belong to cluster A3.10 and evidence sets to A3.11, with no mismatch. The positions are plausible: no form opens with a set, and each leaves at least three standalone questions between sets.

Notes for drafters and the council, none blocking:

- Six sets open with their hard question (Exam 1 s04 and s05, Exam 3 s03, Exam 4 s03 and s05, Exam 5 s04). The student meets the hardest question while still reading the exhibit.
- Three four-question sets are prose exhibits (Exam 1 s04, Exam 3 s04, Exam 5 s03). Four independent questions from 150 words is tight.
- Chains to watch under the set-independence rules: Exam 1 Q24 to Q25 (interference evidence and its consequence), Exam 4 Q16 to Q17, Exam 3 Q27 and Q28, Exam 5 Q36 and Q37, Exam 2 Q39 to Q41, Exam 3 Q43 and Q44, Exam 2 Q32 and Q33, and three pattern questions on one login log at Exam 2 Q23, Q25 and Q26.

## 8. Difficulty quarters

Easy, medium and hard per quarter of 15 questions:

| Form | Q1–15 | Q16–30 | Q31–45 | Q46–60 | First eight | First easy | First hard |
|---|---|---|---|---|---|---|---|
| 1 | 2/10/3 | 5/7/3 | 4/6/5 | 5/6/4 | MMMMMMMM | Q13 | Q9 |
| 2 | 5/7/3 | 4/8/3 | 1/10/4 | 4/7/4 | MEMMMMME | Q2 | Q9 |
| 3 | 4/8/3 | 5/7/3 | 4/6/5 | 3/8/4 | MEMMMMME | Q2 | Q9 |
| 4 | 4/7/4 | 4/7/4 | 2/9/4 | 4/8/3 | MEMEMMMM | Q2 | Q9 |
| 5 | 4/7/4 | 3/8/4 | 4/8/3 | 4/6/5 | EEEMEMMM | Q1 | Q9 |

Every quarter has 3 to 5 hard slots, and no form has a hard slot in its first eight. The quarters are plausible.

Three patterns are worth knowing, none blocking:

- The first hard slot is Q9 on all five forms. A student who sits two forms can learn that.
- Exam 1 has no easy slot before Q13, and Q9, Q10 and Q12 are hard. It has the stiffest opening of the five. Moving one easy slot into Q1–8 would match the other forms.
- Exam 3 places five judgment slots in its first eight questions (the others place 0 to 2), all at medium.

## 9. AI support

| Form | Slots tagged output review | Skills | Demand |
|---|---|---|---|
| 1 | Q21 (4.1.D), Q26 (3.5.B, s02), Q39 (1.5.A), Q59 (4.4.D) | 1.D, 3.C, 2.C, 3.D | jud, jud, jud, app |
| 2 | Q31 (1.5.A, s03), Q33 (3.1.B, s03), Q56 (3.5.B) | 3.C, 1.C, 3.A | jud, jud, rec |
| 3 | Q23 (3.5.B), Q42 (1.5.B, s04), Q43 (5.5.B, s04), Q45 (5.6.C, s04) | 3.A, 3.A, 2.C, 3.C | app, rec, jud, jud |
| 4 | Q01 (1.5.B), Q16 (5.6.E, s01), Q30 (3.1.C), Q52 (3.5.B) | 3.C, 3.D, 1.D, 3.C | jud, app, jud, jud |
| 5 | Q18 (1.5.A, s01), Q27 (3.5.E, s02), Q32 (4.4.D), Q58 (3.5.B) | 2.C, 3.D, 3.D, 3.A | jud, app, app, rec |

The counts (4, 3, 4, 4, 4) are inside the 3 to 6 rule, and every tagged slot has a stimulus. The tags fall in Units 1, 3, 4 and 5; Unit 2 has none. The plan is plausible. Four notes:

- **Exam 2 sits at the floor**, and two of its three slots share one set. If the council rejects one, the form fails the count rule. Tagging one more slot adds margin; Exam 2 Q10 (a table evaluation at skill 1.D) is a natural candidate.
- **Three tagged slots are at recognition demand** (Exam 2 Q56, Exam 3 Q42, Exam 5 Q58). The README says an AI topic alone earns no tag and that the student reviews a displayed output against evidence, and content rule 2.6 says the output is shown "for the student to judge". A recognition slot can meet that only if the drafter makes the student read the output. Otherwise these three should be lifted to application.
- **Exam 3 puts three of its four slots in one memo set** (s04). A weak exhibit there costs the form three AI slots at once.
- Across the batch the tags fall on skills 3.C (5), 3.A (4), 3.D (4), 2.C (3), 1.D (2) and 1.C (1). None falls on 1.A or 2.D.

## 10. Section II: can each matrix be answered in 50 minutes?

The README plans 8 minutes to read six sources, 35 minutes for 14 criteria at 2½ minutes each, and 7 minutes to review. It calls this an assumption to test with timed solves. I judged each matrix against that plan by its number of criteria, the verbs, how many criteria need more than one source, and how the sources are shared.

All five matrices have 14 binary criteria, one per subpart, six row-numbered sources, all five verbs, and exactly one Write criterion (a permission command). Each exam file's `frq` block equals the matrix.

| Form and device | Points A–E | Criteria needing 2+ sources | Most-cited source | Write task | Verdict |
|---|---|---|---|---|---|
| 1 · Station print server | 2/2/3/3/4 | 9 of 14 (one needs 3) | S2, 9 criteria | Remove write for others | Feasible; heaviest with Exam 3 |
| 2 · Orchard sensor gateway | 2/2/3/3/4 | 8 of 14 | S1, 10 criteria | Numeric mode from duties | Feasible; hardest Write |
| 3 · Render workstation | 2/2/3/3/4 | 9 of 14 (one needs 3) | S1, 9 criteria | Grant owner execute | Feasible; heaviest with Exam 1 |
| 4 · Field survey laptop | 3/4/2/2/3 | 4 of 14 | S3 and S4, 4 each | Limit key file to owner | Feasible; lightest |
| 5 · Stockroom database host | 4/3/2/3/2 | 8 of 14 | S1, 8 criteria | Add group write | Feasible |

**Exam 1.** Feasible. S2 (policy and confirmed findings) serves nine criteria, so the student reads it once and returns to it, which saves time. Part D uses three sources for three criteria and part E carries four criteria; those two parts need about half the answering time.

**Exam 2.** Feasible. S1 is a mixed source (a zone map with numbered access requirements) and serves ten criteria, so it carries the reading load of the whole task. It must stay short. The Write criterion asks for a numeric mode worked out from duties, which is the longest of the five Write tasks; 2½ minutes is enough if the duties table has three classes and no more.

**Exam 3.** Feasible. Nine criteria cite two or more sources, and part E uses three sources for four criteria. The risk is part E arriving last with little time left; its sources (traffic controls and transfer decisions) should be the shortest on the form.

**Exam 4.** Feasible with room to spare. Only four criteria need two sources. Part B places four criteria on one source (S4), which reads quickly. This form can afford the longest sources of the five.

**Exam 5.** Feasible. Part A has four criteria over two sources. S6 is cited by one criterion only; the student pays to read it for one point. Either keep S6 very short or give it a second citation.

The criteria themselves are the right size. Each asks for one identification, one determination, a one or two sentence explanation, or one command. None requires an essay, a multi-step calculation or a tool the format excludes.

**What is missing is a size limit.** Nothing in the content rules, review brief, schema or `apcy frq` caps the rows or words of a Section II source. The 8-minute reading plan holds only if sources are short, and a drafter has no number to work to. I recommend one line in the README's device analysis assumptions, to be confirmed by the timed solves: for example at most 12 numbered rows per source and at most 60 rows across the six. This is a recommendation (G-3), not a condition of the freeze, because the README already labels the timing an assumption.

Section I and Section II repeat some kinds of evidence work on the same form with different data: reading permissions on every form, walking a rule list on Exams 1, 3 and 5, a lockout setting on Exam 1 (Q08 and B.i), a look-alike network name on Exam 4 (Q45 and part A), an input check on Exam 5 (Q57 and A.iv), a host rule scoped to one source on Exam 5 (Q50 and C.ii). I accept these as practice of a skill, provided the exhibits differ. They are not the same as the F-1 cases, where the answer itself is shared.

## 11. Cluster sizes

| Cluster | A3.1 | A3.2 | A3.3 | A3.4 | A3.5 | A3.6 | A3.7 | A3.8 | A3.9 | A3.10 | A3.11 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Slots | 16 | 12 | 21 | 24 | 31 | 29 | 27 | 29 | 31 | 39 | 41 |

The eleven clusters cover exactly 300 slots: 220 standalone in A3.1 to A3.9 and 80 set slots in A3.10 and A3.11. The largest is 41, under the cap of 45. No slot's cluster disagrees with its set membership.

The sizes are workable. Three remarks:

- A3.10 (12 message sets) and A3.11 (13 evidence sets) each span all five units. Their drafters need the whole framework, where A3.1 to A3.9 need one to three topics each.
- A3.2 holds 12 slots, all in topic 2.1. It is small and could be done with A3.1 by one drafter.
- A3.7 is uneven across forms (7, 2, 8, 6, 4). That is harmless, since clusters draft across forms.

The proposed fixes move no slot between clusters.

## 12. Gate acceptance criteria

| Criterion from #24 | Status at this commit |
|---|---|
| Two independent reports name the commit reviewed | This report names `dd67feb281d4eeab3077830ae82a9dd8dc2cf7f7`. I did not read the other report. |
| Each report covers every row of the objective-by-exam table and says so | Met here: all 79 rows, Appendix A. |
| No open finding remains; disputes are recorded with their resolution | **Not met.** F-1, F-2 and F-3 are open. |
| `apcy blueprint check` passes at the frozen commit | Passes at `dd67feb`. Must be rerun at the commit that carries the fixes. |
| The frozen hashes are on the tracker and pinned by a test | **Not met.** #24 had no comment when I read it, and no test pins the plan hashes. The hashes will change with the fixes, so this follows the fix commit (G-2). |
| `docs/drafting/` states how a slot change is requested after the freeze | **Not met** (G-1). The only text is one line in the drafter brief telling a drafter to ask for a slot change. Nothing names the issue, the decision, or the hash update. |
| No drafting issue has `status:in-progress` before this gate closes | No exam-drafting (A3) issue carries the label. Five open issues do: #132 (desktop shell) and #55 to #58 (unit study guides). The gate owner should confirm that study-guide writing is outside this criterion. |
| Every self-gate a drafting pull request must pass is merged and green on `main` | All nine commands exist in the tool at this commit. `validate`, `verify`, `dupes`, `registry check`, `lint safety`, `lint style` and a free-response gate run in `registry/gates.txt`, and `make check` exits 0. `blueprint conform`, `keys check` and `frq check` have no drafted exam to run on yet; they are covered by tests (`tests/test_drafted.py`, `tests/test_frq.py`) and are not lines in `gates.txt`. The gate comment should say so. |

## 13. Advisories for drafters and the council

None of these blocks the freeze.

**Pairs across forms that pass the two-field rule and still need different facts in the stem:**

- 4.2.C: Exam 1 Q37 and Exam 2 Q30 (factor pairs).
- 5.6.D: Exam 1 Q60 and Exam 2 Q46 (find the mismatch).
- 3.4.B: Exam 2 Q54 and Exam 5 Q30 (first match).
- 3.5.B: Exam 3 Q23 and Exam 5 Q58 (score as probability); Exam 1 Q26 and Exam 4 Q52 (threshold).
- 3.5.C: Exam 1 Q45 and Exam 5 Q28 (baseline).
- 5.6.E: Exam 1 Q04 and Exam 5 Q29 (same statement, oversized request).
- 5.6.A: Exam 2 Q45 and Exam 5 Q59 (decoy).
- 5.3.B: Exam 1 Q06 and Exam 4 Q59 (decryption step).
- 3.4.C: Exam 2 Q60 and Exam 5 Q12.
- 3.3.A: Exam 3 Q13 and Exam 5 Q03 (removed by fix #10).
- 2.4.C: Exam 2 Q06 and Exam 5 Q08 (motion alert).
- 4.4.A: Exam 4 Q03 and Exam 5 Q40 have generic concept labels.

**Same form, related content, acceptable if drafted apart:**

- Exam 3: assisted entry at Q30, Q35 and Q36; hash repeatability at Q38 and Q54 (Q54 should rest on fixed length); AI labeling at Q23 and Q42; a single-account burst at Q25 beside the many-account attack of part B.
- Exam 5: Q34 needs a non-financial motive, since Q10 is organized financial crime.
- Exam 2: Q02 is alphabetical with key C; its options cannot include two attack names that both fit a misdirected name record.

**Close to the avoid list, currently outside it:**

- Exam 1 Q12 compares detector speed; its concept label avoids the alias `signature`.
- Exam 3 Q60 classifies an adversary's skill at the high end.
- Statement 2.2.C.3 is used at Exam 3 Q55 and Exam 5 Q47, both with shapes other than choose.

**Balance across forms:**

- Direction `inverse` appears 4, 3, 14, 18 and 16 times. Exams 1 and 2 are mostly forward; Exams 3 to 5 ask many more backward questions. The forms will feel different.
- Exam 5 Q12 pairs a locate task with skill 2.D.

## 14. Verification of the proposed fixes

I unpacked a second copy of the commit, applied the 20 slot edits of section 1, and regenerated the README tables with `tests/blueprint_tables.py`.

| Check on the edited copy | Result |
|---|---|
| `apcy blueprint check` | `ok (5 blueprint(s))`, exit 0 |
| `pytest -q tests/test_exam_plans.py tests/test_blueprint.py` | 102 passed |
| Same-objective pairs | 474: 275 differ in two fields, 199 in three; none in fewer |
| Distinct concept labels | 300 |
| Knowledge statements keyed | 297 of 335 (88.7%), one fewer: 5.6.A.3 loses its only use |
| Counts, keys, positions, difficulty, sets, clusters | unchanged |
| Same-form mirror scan | The classes in F-1 and F-2 are cleared, apart from the two residues noted under F-2 and the set chains in section 7 |

If losing 5.6.A.3 is unwelcome, fix #12 can be replaced by moving Exam 3 Q38 off statement 5.6.D.1 instead. I did not verify that alternative.

The edited copy is a feasibility proof. It is not a patch for the repository: the blueprint change belongs to the blueprint issue (#23), and the labels are the owner's to choose.

## Appendix A. Every objective row

Reading the slot cells: form and question; knowledge statements keyed; demand and difficulty; skill; set and AI tag if any; task shape / evidence kind / direction; concept label. "Least distance" is the smallest number of differing fingerprint fields between any two slots of the row.

All 79 objectives of the framework index appear below, and each row lists every slot planned for it. The slot counts sum to 300.

### Unit 1

| Objective | Planned slots | Least distance | Verdict |
|---|---|---|---|
| **1.1.A** (2) Recognize the typical red flags of a social engineering attempt. | **E2 Q14** .1 · rec/E · 1.A · infer / message-body / forward · information-elicitation<br>**E3 Q11** .2 · rec/E · 1.A · compare / scenario-fact / forward · deadline-versus-threat | 2 | Distinct. One slot infers an elicitation cue from a message; the other weighs a deadline against a threat. Different knowledge statements and different work. |
| **1.1.B** (2) Explain why the psychological tactics of social engineering lead victims to act as the adversary intends. | **E1 Q15** .2 · rec/E · 1.B · s01 · explain / message-body / forward · fear-driven-compliance<br>**E4 Q56** .3 · rec/E · 1.B · predict / scenario-fact / consequence · compressed-deliberation | 3 | Distinct. Fear as the lever on one form, compressed thinking time on the other; one explains, one predicts. |
| **1.1.C** (2) Describe the harm a social engineering victim may suffer. | **E3 Q27** .2 · rec/M · 1.C · s02 · predict / message-body / consequence · exposed-login-code<br>**E5 Q35** .3 · app/M · 1.B · s03 · trace / message-body / forward · counterfeit-sign-in-loss | 2 | Distinct. A leaked login code versus loss through a counterfeit sign-in page; both sit in sets, on different forms. |
| **1.2.A** (2) Recognize the evidence that a login is being attacked by password guessing. | **E1 Q30** .2 · app/E · 1.A · locate / log-line / inverse · atypical-login-cluster<br>**E2 Q23** .1,.2 · app/M · 1.A · s02 · compare / event-sequence / inverse · guessing-warning-pattern | 2 | Distinct, watch. Locating an odd cluster in a log versus comparing two warning patterns. Exam 2 asks three pattern questions of one login log (Q23, Q25, Q26); see F-1 for Q25. |
| **1.2.B** (2) Explain how an adversary uses predictable password habits to choose which guesses to submit. | **E2 Q03** .1 · rec/M · 1.B · explain / scenario-fact / forward · predictable-date-substitution<br>**E4 Q08** .2 · rec/M · 1.B · infer / scenario-fact / inverse · dictionary-guess-source | 2 | Distinct. Date substitution explained forward; dictionary source inferred backward. |
| **1.2.C** (3) Explain which practices make a login harder to compromise. | **E1 Q05** .1 · rec/M · 2.B · choose / scenario-fact / remedy · unique-passphrase-storage<br>**E3 Q28** .3 · jud/H · 2.C · s02 · evaluate / policy-clause / consequence · code-sharing-residual-risk<br>**E5 Q36** .2,.3 · jud/M · 2.B · s03 · compare / policy-clause / remedy · personal-hints-and-second-factor | 2 | Distinct, watch. Storage choice, residual risk of code sharing, and a hint-plus-second-factor comparison. Set chains to watch: Exam 3 Q27/Q28 share the stolen code; Exam 5 Q36/Q37 share the second factor. |
| **1.3.A** (2) Classify an adversary by skill level and motive. | **E3 Q60** .1 · rec/E · 1.A · classify / scenario-fact / forward · novel-tool-capability<br>**E5 Q34** .2 · rec/E · 1.A · locate / scenario-fact / inverse · adversary-motivation | 2 | Distinct, watch. Skill on one form, motive on the other; both named-only statements sit at recognition and easy as the rules require. Exam 3 Q60 is close to the avoid list (classify adversary skill); Exam 5 Q34 needs a non-financial motive so it does not repeat Q10. |
| **1.3.B** (2) Name and tell apart the wireless attacks the course covers. | **E1 Q25** .2 · rec/M · 1.A · s02 · predict / log-line / consequence · jammed-wireless-availability<br>**E4 Q44** .3 · rec/E · 1.A · s04 · classify / message-body / forward · beacon-survey-activity | 3 | Distinct, watch. Jamming consequence versus survey activity. Exam 1 Q25 follows Q24 in its set: the evidence Q24 asks for is the availability loss Q25 asks about. |
| **1.3.C** (2) Describe personal habits that lower the exposure of private data on the internet and on wireless networks. | **E2 Q51** .3 · rec/M · 2.C · trace / diagram-element / consequence · vpn-observer-shift<br>**E4 Q45** .1,.2 · jud/M · 2.B · s04 · choose / policy-clause / remedy · trusted-name-and-data-sensitivity | 3 | Distinct. Who can observe traffic through a tunnel versus choosing a network by name and data sensitivity. |
| **1.4.A** (3) Explain how attackers put AI-powered tools to work so that their attacks become more effective. | **E2 Q05** .2 · rec/M · 1.A · predict / scenario-fact / consequence · fluent-message-trust<br>**E3 Q08** .1 · rec/E · 1.B · explain / scenario-fact / forward · synthetic-voice-trust<br>**E4 Q26** .4 · rec/M · 1.A · s02 · infer / message-body / forward · polluted-training-sources | 2 | Distinct. Fluent text, cloned voice and polluted training data: three statements, three decisions. |
| **1.4.B** (3) Explain what a person can do to blunt attacks that make use of AI. | **E1 Q17** .1 · app/M · 2.A · s01 · apply-rule / policy-clause / remedy · shared-secret-check<br>**E4 Q25** .4 · jud/M · 2.B · s02 · choose / message-body / remedy · independent-checks<br>**E5 Q53** .3 · rec/E · 2.A · explain / scenario-fact / remedy · chatbot-disclosure-restraint | 2 | Distinct. Applying a shared-secret rule, choosing independent checks, and explaining restraint with a chatbot. |
| **1.5.A** (3) Explain how security teams apply AI tools to guard networks, software and information. | **E1 Q39** .1 · jud/H · 2.C · AI · evaluate / config-setting / remedy · proposed-access-restriction<br>**E2 Q31** .3 · jud/M · 3.C · s03 · AI · predict / message-body / consequence · unreviewed-detection-rule<br>**E5 Q18** .2 · jud/M · 2.C · s01 · AI · compare / message-body / forward · code-review-accountability | 2 | Distinct. All three review a displayed AI output, each on a different statement (access restriction, detection rule, code review). |
| **1.5.B** (3) Explain how AI assistance is making threat spotting and response quicker and less error-prone. | **E3 Q42** .2,.4 · rec/E · 3.A · s04 · AI · explain / message-body / forward · rapid-event-labeling<br>**E4 Q01** .3 · jud/M · 3.C · AI · evaluate / alert-detail / consequence · automatic-response-delay<br>**E5 Q22** .1 · rec/E · 3.A · infer / scenario-fact / inverse · event-volume-bottleneck | 3 | Distinct, watch. Labeling speed, automatic response and event volume. Exam 3 Q42 is a recognition-level output review; see section 9. |

### Unit 2

| Objective | Planned slots | Least distance | Verdict |
|---|---|---|---|
| **2.1.A** (3) Identify the kinds of social engineering attack. | **E1 Q16** .3 · rec/E · 1.A · s01 · classify / message-body / forward · authority-claim<br>**E3 Q29** .2 · rec/E · 1.A · s02 · infer / message-body / inverse · fabricated-support-role<br>**E5 Q38** .6,.8 · rec/E · 1.A · s03 · compare / message-body / consequence · scarcity-versus-urgency-effects | 2 | Distinct. Authority, pretext role, and scarcity against urgency; three sets on three forms. |
| **2.1.B** (3) Recognize the different categories of adversary. | **E2 Q17** .3 · rec/E · 1.A · s01 · infer / message-body / forward · authorized-insider-status<br>**E4 Q27** .2 · rec/E · 1.A · s02 · locate / message-body / inverse · cause-driven-motive<br>**E5 Q10** .5 · rec/M · 1.A · compare / scenario-fact / forward · organized-financial-motive | 2 | Distinct. Insider, cause-driven actor, organized crime. |
| **2.1.C** (3) Describe, step by step, how an attack unfolds from first research to covering tracks. | **E2 Q28** .2,.3 · app/M · 1.B · trace / log-line / forward · initial-foothold-sequence<br>**E3 Q46** .4,.5 · app/M · 1.B · compare / event-sequence / forward · persistence-versus-movement<br>**E5 Q56** .6,.7 · app/M · 1.B · infer / log-line / consequence · missing-activity-records | 2 | Distinct. Each form takes a different pair of phases (.2/.3, .4/.5, .6/.7). |
| **2.1.D** (4) Describe how an organization goes about rating its risks. | **E1 Q57** .3,.7 · app/M · 1.D · document / table-row / forward · risk-register-completeness<br>**E2 Q07** .4 · jud/M · 1.C · compare / scenario-fact / forward · adversary-capability-weight<br>**E4 Q24** .1,.2 · rec/E · 1.A · classify / scenario-fact / inverse · threatened-intangible-asset<br>**E5 Q33** .5,.6 · app/M · 1.D · translate / table-row / consequence · annual-operational-loss-record | 2 | Distinct. Register completeness, capability weighting, asset type, annual loss record. |
| **2.1.E** (2) Recognize the ways an organization can respond to a risk it has found. | **E2 Q42** .4,.5 · jud/H · 2.C · evaluate / scenario-fact / consequence · retained-exposure<br>**E4 Q60** .2,.6 · jud/H · 2.C · compare / scenario-fact / remedy · activity-retirement-cost | 2 | Distinct. Retained exposure versus the cost of retiring an activity; both hard, on different statements. |
| **2.1.F** (2) Distinguish the categories into which security controls fall. | **E3 Q18** .3 · rec/E · 3.A · explain / scenario-fact / forward · corrective-versus-detective<br>**E4 Q35** .2,.3 · rec/M · 2.A · s03 · classify / config-setting / forward · control-type-and-function | 2 | Distinct. Corrective against detective in prose; type and function from a configuration. |
| **2.1.G** (2) Explain what makes stacking several kinds of protection essential for a well-defended organization. | **E1 Q43** .1,.3 · app/H · 2.C · s04 · predict / policy-clause / consequence · surviving-access-barrier<br>**E3 Q24** .2 · jud/M · 2.B · choose / scenario-fact / remedy · complementary-controls | 3 | Distinct. Predicting which barrier survives versus choosing complementary controls. |
| **2.2.A** (4) Recognize the physical attacks that occur most often. | **E1 Q18** .5 · rec/E · 1.A · classify / scenario-fact / forward · discarded-record-recovery<br>**E3 Q35** .2,.3 · rec/E · 1.A · s03 · compare / log-line / forward · assisted-entry-awareness<br>**E4 Q31** .4 · app/E · 1.A · locate / diagram-element / inverse · visual-observation-route<br>**E5 Q01** .6 · app/E · 1.A · infer / event-sequence / forward · duplicated-badge-activity | 2 | Distinct, watch. Four different attacks. Exam 3 carries assisted entry three times (Q30, Q35, Q36); the three must not answer each other. |
| **2.2.B** (3) Explain how ordinary weaknesses in physical security allow threats to cause an asset to be lost, harmed, knocked offline or destroyed. | **E1 Q49** .3 · app/M · 1.B · trace / diagram-element / consequence · single-power-dependency<br>**E2 Q19** .4,.5 · app/M · 1.B · s01 · explain / message-body / consequence · physical-copy-exposure<br>**E4 Q33** .1,.3 · jud/H · 1.C · s03 · prioritize / table-row / forward · outage-severity | 2 | Distinct. Power dependency, exposed paper copies, outage severity. |
| **2.2.C** (5) Rate the risk that a physical weakness creates and write that rating up. | **E1 Q40** .1,.2 · jud/H · 1.D · s04 · document / message-body / forward · open-records-room-rating<br>**E2 Q34** .4 · app/M · 1.D · apply-rule / scenario-fact / forward · unlikely-low-value-loss<br>**E3 Q55** .1,.3 · jud/H · 1.C · evaluate / diagram-element / consequence · secondary-access-foothold<br>**E4 Q51** .2 · jud/M · 1.D · justify / scenario-fact / inverse · uncontrolled-entry-rating<br>**E5 Q47** .3 · jud/H · 1.D · compare / table-row / forward · indirect-physical-risk | 2 | Distinct, watch. The rating band differs on every form through the statement chosen, so five ratings cannot be answered alike. Statement .3 appears on Exams 3 and 5 with shapes other than choose, which keeps it off the avoid list. |
| **2.3.A** (2) Recognize the policies and training programs that serve as managerial protections for physical spaces. | **E2 Q53** .2 · rec/E · 2.A · classify / scenario-fact / forward · clean-desk-requirement<br>**E3 Q30** .1 · rec/E · 2.A · locate / scenario-fact / inverse · badge-training-objective | 2 | Distinct. Clean desk versus badge training. |
| **2.3.B** (5) Choose suitable ways to reduce risk that stems from physical weaknesses. | **E1 Q41** .3,.4 · jud/M · 2.B · s04 · choose / policy-clause / remedy · badge-and-cabinet-layers<br>**E2 Q15** .2,.5 · jud/H · 2.B · prioritize / diagram-element / remedy · perimeter-and-entry-barriers<br>**E3 Q36** .5 · rec/E · 2.A · s03 · explain / log-line / remedy · single-person-passage<br>**E4 Q34** .7,.8 · jud/M · 2.B · s03 · compare / table-row / remedy · standby-power-coverage<br>**E5 Q25** .1,.6 · jud/M · 2.B · evaluate / scenario-fact / remedy · removable-device-controls | 2 | Distinct. Five different control pairs: badge and cabinet, perimeter and entry, single-person passage, standby power, removable devices. |
| **2.4.A** (4) Name the means by which a physical attack can be noticed. | **E1 Q42** .2 · rec/E · 3.A · s04 · explain / message-body / inverse · guard-intervention-cue<br>**E3 Q10** .3 · rec/E · 3.A · infer / scenario-fact / inverse · motion-sensor-purpose<br>**E4 Q50** .1 · app/E · 3.A · locate / diagram-element / forward · recorded-camera-coverage<br>**E5 Q02** .4 · rec/E · 3.A · classify / scenario-fact / forward · personnel-reporting | 2 | Distinct. Guard, motion sensor, camera, staff reporting. |
| **2.4.B** (4) Decide where detection controls should be positioned to work well against physical attacks. | **E1 Q23** .1 · jud/H · 3.B · choose / diagram-element / remedy · tamper-resistant-sightline<br>**E2 Q37** .2 · jud/M · 3.C · evaluate / diagram-element / consequence · hallway-nuisance-alarms<br>**E4 Q36** .4 · jud/H · 3.B · s03 · apply-rule / table-row / remedy · guard-coverage-plan<br>**E5 Q16** .3,.4 · app/E · 3.B · locate / diagram-element / forward · stationary-guard-at-vestibule-chokepoint | 2 | Distinct. Sightline, nuisance alarms, guard coverage, vestibule chokepoint. |
| **2.4.C** (4) Apply detective measures and records to tell when a physical attack is underway. | **E1 Q35** .3 · app/M · 3.D · compare / log-line / forward · abnormal-door-dwell<br>**E2 Q06** .2 · app/M · 3.D · infer / alert-detail / forward · motion-alert-corroboration<br>**E3 Q34** .1 · app/H · 3.D · s03 · trace / event-sequence / forward · camera-route-reconstruction<br>**E5 Q08** .2 · app/M · 3.D · apply-rule / log-line / inverse · confirmed-motion-event | 2 | Distinct, watch. Door dwell, alert corroboration, route reconstruction, confirmed motion. Exams 2 and 5 both rest on statement .2; they differ in all three fields and the second must apply a rule backward. |

### Unit 3

| Objective | Planned slots | Least distance | Verdict |
|---|---|---|---|
| **3.1.A** (5) Recognize the network attacks that appear most frequently. | **E1 Q22** .2 · rec/M · 1.A · infer / scenario-fact / forward · switch-table-saturation<br>**E2 Q02** .3 · app/E · 1.A · classify / log-line / forward · misdirected-name-record<br>**E3 Q26** .4 · app/M · 1.A · infer / log-line / inverse · broadcast-denial-signal<br>**E4 Q58** .1 · rec/M · 1.A · explain / diagram-element / forward · false-address-binding<br>**E5 Q39** .2 · rec/M · 1.C · predict / scenario-fact / consequence · broadcast-exposure | 2 | Distinct. Five attacks or consequences; statement .2 is used twice (identify on Exam 1, consequence on Exam 5), three fields apart. |
| **3.1.B** (5) Explain how flaws in network design and configuration let adversaries capture, interrupt or ruin data traffic. | **E1 Q32** .1 · app/M · 1.B · s03 · trace / table-row / consequence · unfiltered-disruption-route<br>**E2 Q33** .3 · jud/H · 1.C · s03 · AI · evaluate / message-body / consequence · exposed-switch-risk<br>**E3 Q31** .6 · app/H · 1.B · explain / diagram-element / forward · unauthorized-access-point-path<br>**E4 Q46** .7 · app/M · 1.B · s04 · trace / message-body / forward · exposed-wireless-payload<br>**E5 Q26** .2 · app/M · 1.B · s02 · predict / event-sequence / consequence · peer-device-reach | 2 | Distinct. Five different design flaws (.1, .3, .6, .7, .2). |
| **3.1.C** (5) Rate the risk that a network weakness creates and record the finding. | **E1 Q31** .3,.6 · jud/M · 1.D · document / scenario-fact / forward · low-yield-network-exposure<br>**E2 Q10** .1,.4 · jud/H · 1.D · evaluate / table-row / forward · traffic-integrity-rating<br>**E3 Q52** .2,.5 · app/H · 1.D · s05 · justify / table-row / inverse · scanner-disclosure-record<br>**E4 Q30** .4 · jud/H · 1.D · AI · document / log-line / consequence · service-interruption-risk<br>**E5 Q09** .1,.3 · jud/H · 1.C · compare / diagram-element / consequence · critical-segment-spillover | 2 | Distinct. Rating bands differ by statement on every form. |
| **3.2.A** (4) Recognize the written policies that act as managerial protections for networks. | **E2 Q32** .2 · app/M · 2.D · s03 · apply-rule / policy-clause / remedy · port-security-record<br>**E3 Q48** .3 · rec/E · 2.A · classify / scenario-fact / forward · remote-tunnel-policy<br>**E4 Q49** .4 · rec/E · 2.A · locate / scenario-fact / inverse · wireless-policy-scope<br>**E5 Q24** .1 · rec/E · 2.A · explain / policy-clause / forward · router-account-policy | 2 | Distinct. Port security, remote tunnel, wireless scope, router accounts. |
| **3.2.B** (3) Set up the security options available on wireless networks. | **E1 Q38** .3 · rec/E · 2.D · apply-rule / scenario-fact / remedy · wireless-encryption-upgrade<br>**E2 Q27** .2 · jud/M · 2.D · choose / diagram-element / remedy · signal-footprint-adjustment<br>**E3 Q50** .1,.3 · jud/M · 2.D · s05 · compare / config-setting / forward · beacon-and-protection-settings | 2 | Distinct. Encryption upgrade, signal footprint, beacon and protection settings. No hard slot in topic 3.2; see section 6. |
| **3.3.A** (5) Recognize the methods used to divide a network into parts. | **E1 Q19** .1 · rec/E · 2.A · classify / diagram-element / forward · screened-subnet-role<br>**E2 Q08** .3 · rec/E · 2.A · choose / scenario-fact / forward · virtual-lan-recognition<br>**E3 Q13** .2 · app/M · 2.A · locate / diagram-element / inverse · subnet-boundary<br>**E4 Q04** .1,.2 · rec/E · 2.A · compare / scenario-fact / inverse · public-zone-versus-internal-segment<br>**E5 Q03** .2 · rec/E · 2.A · explain / diagram-element / consequence · subnet-breach-containment | 2 | **CHANGES**. F-2: Exam 3 Q13 and Q33 (3.3.B) are both keyed to the fact that a subnet limits a breach. Move Q13 to statement .1. Cross-form watch: Exam 3 Q13 and Exam 5 Q03 share statement .2 today. |
| **3.3.B** (4) Explain why splitting a network into parts can make it safer. | **E1 Q47** .2,.3 · jud/H · 2.B · choose / diagram-element / remedy · isolation-and-zone-policy<br>**E3 Q33** .1,.2 · rec/M · 2.C · predict / scenario-fact / consequence · restricted-cross-zone-impact<br>**E4 Q32** .4 · app/M · 2.C · explain / config-setting / consequence · switch-port-limit<br>**E5 Q21** .3 · jud/M · 2.B · compare / scenario-fact / forward · distinct-zone-safeguards | 2 | Distinct. Other half of the F-2 pair on Exam 3; Q33 keeps its statements. The four slots otherwise ask different decisions. |
| **3.4.A** (3) Distinguish the kinds of firewall that operate on a network. | **E1 Q13** .3 · rec/E · 2.A · explain / message-body / forward · connection-state-awareness<br>**E4 Q19** .2,.3 · jud/H · 2.C · compare / table-row / consequence · return-traffic-treatment<br>**E5 Q48** .4 · rec/E · 2.A · locate / scenario-fact / inverse · application-inspection-capability | 3 | Distinct. State awareness, return traffic, application inspection. |
| **3.4.B** (4) Explain how a firewall's rule list governs which traffic may cross the network boundary in either direction. | **E1 Q33** .1,.3 · app/M · 2.C · s03 · apply-rule / table-row / forward · outbound-service-decision<br>**E2 Q54** .2 · app/H · 2.C · predict / config-setting / consequence · shadowed-outbound-deny<br>**E3 Q15** .3 · app/H · 2.C · infer / table-row / inverse · direction-and-service-match<br>**E5 Q30** .1,.2 · app/H · 2.C · evaluate / config-setting / forward · first-applicable-rule | 2 | Distinct, watch. Exam 2 Q54 and Exam 5 Q30 both turn on first match; they differ in two fields and need different rule orders. Rule walking also appears in Section II on these forms with other data. |
| **3.4.C** (3) Work out where in a network firewalls do the most good. | **E2 Q60** .3 · jud/M · 2.B · choose / scenario-fact / remedy · all-internet-boundaries<br>**E3 Q58** .1,.2 · jud/H · 2.B · prioritize / diagram-element / remedy · independent-zone-filters<br>**E5 Q12** .3 · app/H · 2.D · locate / diagram-element / forward · uncovered-egress-path | 2 | Distinct, watch. Exam 2 Q60 (cover every boundary) and Exam 5 Q12 (find the uncovered path) mirror each other across forms. Exam 5 Q12 pairs a locate task with skill 2.D. |
| **3.4.D** (3) Configure a firewall's rules to permit and block the intended traffic. | **E1 Q34** .1,.2 · jud/H · 2.D · s03 · choose / config-setting / remedy · scoped-inbound-exception<br>**E2 Q01** .3 · jud/M · 2.D · apply-rule / table-row / remedy · explicit-final-denial<br>**E4 Q38** .1,.2 · app/H · 2.D · justify / config-setting / inverse · required-source-boundary | 2 | Distinct. Scoped exception, final denial, source boundary. |
| **3.5.A** (5) Recognize the automated tools that watch for network attacks. | **E1 Q11** .4 · rec/M · 3.A · explain / log-line / forward · multi-device-correlation<br>**E2 Q11** .3 · rec/E · 3.A · explain / scenario-fact / consequence · inline-automatic-blocking<br>**E3 Q40** .2 · app/E · 3.A · locate / log-line / inverse · passive-sensor-alert<br>**E4 Q15** .1 · rec/E · 3.A · infer / scenario-fact / forward · network-record-origin<br>**E5 Q46** .2,.3 · rec/M · 3.A · compare / log-line / consequence · sensor-and-blocker-events | 2 | Distinct. Correlation, inline blocking, passive sensing, record origin, sensor against blocker. |
| **3.5.B** (5) Explain how organizations can use AI to detect and respond to threats. | **E1 Q26** .3,.4 · jud/H · 3.C · s02 · AI · evaluate / alert-detail / consequence · model-cutoff-misses<br>**E2 Q56** .1,.2 · rec/M · 3.A · AI · explain / alert-detail / forward · high-volume-event-sorting<br>**E3 Q23** .2,.3 · app/M · 3.A · AI · infer / alert-detail / inverse · maliciousness-probability<br>**E4 Q52** .4 · jud/M · 3.C · AI · choose / alert-detail / remedy · lowered-alarm-threshold<br>**E5 Q58** .3 · rec/E · 3.A · AI · apply-rule / log-line / forward · model-score-interpretation | 2 | Distinct, watch. Exam 3 Q23 and Exam 5 Q58 both read a score as a probability; Exam 1 Q26 and Exam 4 Q52 mirror on thresholds. Exam 2 Q56 is a recognition-level output review. |
| **3.5.C** (5) Choose the detection approach that fits a particular network. | **E1 Q45** .2 · jud/H · 3.B · evaluate / table-row / remedy · clean-traffic-baseline<br>**E2 Q47** .1 · rec/E · 3.B · choose / scenario-fact / forward · fast-known-pattern-monitor<br>**E3 Q07** .3 · jud/M · 3.B · prioritize / scenario-fact / remedy · critical-traffic-hybrid<br>**E4 Q10** .4 · jud/H · 3.B · justify / scenario-fact / inverse · novel-threat-resource-fit<br>**E5 Q28** .2 · jud/M · 3.B · s02 · apply-rule / log-line / inverse · baseline-suitability | 2 | **CHANGES**. F-2: Exam 2 Q47, Exam 3 Q07 and Exam 4 Q10 each share a keyed fact with another slot on the same form. Swap statements between Exams 2 and 3. Watch Exam 1 Q45 and Exam 5 Q28 (both baseline). |
| **3.5.D** (5) Evaluate what adopting a particular detection approach means for a network. | **E1 Q02** .3 · rec/M · 3.C · predict / scenario-fact / consequence · investigation-fatigue<br>**E2 Q36** .1 · jud/H · 3.C · evaluate / log-line / consequence · peak-load-detection-lag<br>**E3 Q56** .2 · jud/H · 3.C · evaluate / scenario-fact / forward · detector-budget-tradeoff<br>**E4 Q06** .4 · app/M · 3.C · infer / scenario-fact / inverse · silent-detector-warning<br>**E5 Q14** .1,.3 · jud/H · 3.C · prioritize / table-row / remedy · alert-workload-reduction | 2 | **CHANGES**. F-2: Exam 2 Q36 mirrors Q47; Exam 4 Q06 mirrors Q10. Swap statements .1 and .4 between the two slots. |
| **3.5.E** (5) Apply detection techniques, log analysis among them, to uncover signs that a network is under attack. | **E1 Q24** .2 · app/M · 3.D · s02 · infer / log-line / forward · local-radio-interference<br>**E2 Q16** .4 · app/H · 3.D · trace / event-sequence / forward · switch-address-surge<br>**E3 Q51** .1 · app/M · 3.D · s05 · locate / table-row / forward · deceptive-network-name<br>**E4 Q39** .5 · app/H · 3.D · justify / log-line / inverse · redirection-record-check<br>**E5 Q27** .7 · app/M · 3.D · s02 · AI · evaluate / alert-detail / forward · unusual-internal-scan | 2 | Distinct. Five statements, five evidence types. |

### Unit 4

| Objective | Planned slots | Least distance | Verdict |
|---|---|---|---|
| **4.1.A** (4) Classify a computing device from its function and form. | **E1 Q44** .4 · rec/E · 1.A · classify / scenario-fact / forward · embedded-controller-exposure<br>**E2 Q55** .1 · rec/E · 1.A · infer / scenario-fact / inverse · shared-service-role<br>**E4 Q48** .3 · rec/E · 1.A · compare / diagram-element / forward · handheld-computing-role<br>**E5 Q49** .5 · rec/E · 1.A · s05 · locate / table-row / forward · connected-appliance-role | 2 | Distinct. Four device classes. |
| **4.1.B** (4) Recognize malware categories from their effects and behavior. | **E1 Q01** .2 · rec/M · 1.B · trace / log-line / forward · self-propagating-malware<br>**E2 Q57** .3 · rec/M · 1.A · classify / command-output / forward · memory-resident-threat<br>**E3 Q53** .2 · rec/M · 1.A · compare / scenario-fact / forward · conditional-trigger-versus-encryption<br>**E5 Q05** .1,.2 · app/E · 1.A · locate / log-line / inverse · disguised-software-indicator | 2 | Distinct. Worm, memory-resident threat, logic bomb against ransomware, trojan indicator. |
| **4.1.C** (4) Explain how common device weaknesses can be abused and what damage or disruption can follow. | **E2 Q39** .1 · app/M · 1.B · s04 · infer / table-row / consequence · unpatched-system-route<br>**E3 Q49** .4 · app/M · 1.B · trace / log-line / consequence · removable-media-autorun<br>**E4 Q42** .3 · rec/M · 1.B · infer / scenario-fact / forward · firmware-configuration-risk<br>**E5 Q11** .5,.6 · app/H · 1.B · compare / command-output / forward · unfiltered-service-access | 2 | Distinct. Unpatched system, removable media, firmware, open service. |
| **4.1.D** (5) Assign and document a device risk rating using likelihood and potential harm. | **E1 Q21** .1,.3 · jud/M · 1.D · AI · document / table-row / forward · remote-device-risk<br>**E2 Q40** .2 · jud/H · 1.D · s04 · evaluate / config-setting / forward · essential-node-likelihood<br>**E3 Q03** .4 · jud/M · 1.D · apply-rule / scenario-fact / forward · limited-device-damage<br>**E4 Q09** .1,.2 · jud/H · 1.D · infer / log-line / consequence · storage-extortion-severity<br>**E5 Q17** .2,.3 · jud/H · 1.D · compare / scenario-fact / consequence · sensitive-endpoint-rating | 2 | Distinct. Rating bands differ by statement on every form. |
| **4.2.A** (5) Explain why systems store password hashes and how that choice supports authentication. | **E1 Q10** .5,.6 · app/H · 2.C · compare / crypto-parameter / consequence · salted-verification-outcomes<br>**E2 Q21** .1,.4 · app/E · 2.D · choose / crypto-parameter / remedy · retired-hash-replacement<br>**E3 Q54** .3 · rec/M · 2.A · explain / scenario-fact / forward · repeatable-digest-length<br>**E4 Q54** .6 · rec/M · 2.A · s05 · explain / policy-clause / consequence · cross-account-hash-separation<br>**E5 Q31** .2,.3 · rec/M · 1.A · compare / scenario-fact / inverse · collision-risk-conditions | 2 | **CHANGES**. F-1: Exam 4 Q54 (salts) cues Section II parts B.iii and B.iv on the same form. Move it to statement .4. That also removes the Exam 1 Q10 / Exam 4 Q54 salt pair. |
| **4.2.B** (5) Explain which weaknesses make password attacks possible. | **E1 Q28** .2 · jud/M · 1.C · compare / scenario-fact / consequence · service-lockout-limits<br>**E2 Q44** .3 · jud/M · 1.C · predict / log-line / consequence · reuse-across-accounts<br>**E3 Q09** .4 · jud/H · 1.C · compare / log-line / forward · broad-guess-exposure<br>**E4 Q37** .5 · jud/M · 1.C · evaluate / event-sequence / forward · default-account-exposure<br>**E5 Q37** .1 · jud/H · 1.C · s03 · evaluate / message-body / consequence · password-only-rights | 2 | **CHANGES**. F-1: Exam 3 Q09 is keyed to the statement Section II part B.i of Exam 3 asks the student to determine. Swap statements with Exam 4 Q37. |
| **4.2.C** (3) Classify ways to verify a user's identity and recognize multifactor combinations. | **E1 Q37** .2,.3,.6 · jud/M · 2.B · evaluate / scenario-fact / remedy · independent-factor-pair<br>**E2 Q30** .3,.4,.6 · jud/M · 2.B · compare / scenario-fact / forward · possession-and-biometric-pair<br>**E5 Q15** .1,.5 · rec/M · 2.C · predict / scenario-fact / consequence · changed-location-acceptance | 2 | Distinct, watch. Exam 1 Q37 and Exam 2 Q30 both judge a factor pair; they differ in two fields and need different factor categories. |
| **4.2.D** (5) Set the sign-in policy options of a device so that its accounts are harder to compromise. | **E1 Q08** .5 · app/M · 2.D · apply-rule / table-row / remedy · lockout-threshold<br>**E2 Q24** .4 · app/M · 2.D · s02 · choose / log-line / remedy · history-window-setting<br>**E3 Q14** .1,.2 · jud/M · 2.D · evaluate / config-setting / remedy · length-and-complexity-policy<br>**E4 Q21** .3 · jud/M · 2.C · predict / config-setting / consequence · predictable-replacements-under-mandatory-expiry<br>**E5 Q41** .2 · rec/E · 2.D · document / scenario-fact / forward · minimum-length-compliance | 2 | Distinct. Five different policy options (.5, .4, .1/.2, .3, .2 as compliance record). |
| **4.3.A** (3) Identify policies that govern secure device use. | **E2 Q18** .1 · rec/E · 2.A · s01 · classify / policy-clause / forward · peripheral-use-policy<br>**E3 Q06** .3 · app/M · 2.D · apply-rule / message-body / remedy · managed-installation-request<br>**E4 Q55** .2 · jud/H · 2.D · s05 · document / policy-clause / remedy · password-policy-revision | 2 | Distinct. Peripheral policy, managed installation, policy revision. |
| **4.3.B** (3) Explain how signature scanning and quarantine by anti-malware software protect a device. | **E1 Q54** .1 · rec/E · 2.A · explain / scenario-fact / forward · quarantine-isolation<br>**E3 Q22** .1,.2 · rec/E · 2.B · choose / scenario-fact / remedy · known-malware-containment<br>**E4 Q29** .2 · rec/E · 2.A · infer / scenario-fact / inverse · matching-signature-evidence | 2 | **CHANGES**. F-1: Exam 1 Q54 states what Section II part E.iv of Exam 1 asks the student to explain. Move it to statement .2. |
| **4.3.C** (3) Explain the security effect of applying software updates. | **E2 Q41** .2 · jud/M · 2.B · s04 · choose / config-setting / remedy · os-and-application-updates<br>**E4 Q40** .1,.2 · app/M · 2.D · document / command-output / remedy · security-update-status<br>**E5 Q13** .1 · jud/M · 2.C · evaluate / log-line / consequence · update-coverage-gap | 2 | Distinct. Update choice, update status record, coverage gap. |
| **4.3.D** (3) Configure traffic rules for an individual host. | **E1 Q50** .3,.4 · jud/H · 2.D · apply-rule / config-setting / remedy · unauthorized-transfer-filter<br>**E3 Q39** .1,.2 · app/H · 2.D · trace / table-row / forward · host-priority-outcome<br>**E5 Q50** .4 · jud/H · 2.D · s05 · choose / table-row / remedy · service-specific-source-filter | 2 | **CHANGES**. F-3: Exam 3 Q39 traces which host rule wins, a synonym of the excluded trace-precedence item. Change its task shape to apply-rule. |
| **4.4.A** (6) Explain how endpoint records and artifacts reveal suspicious activity. | **E1 Q03** .1 · app/M · 3.A · trace / event-sequence / inverse · prior-process-events<br>**E1 Q48** .4 · app/E · 3.A · locate / command-output / inverse · unexpected-service-entry<br>**E2 Q26** .3,.6 · app/H · 3.A · s02 · infer / event-sequence / forward · elevated-access-trail<br>**E3 Q32** .5 · app/M · 3.A · compare / crypto-parameter / forward · known-malware-digest<br>**E4 Q03** .1,.2 · app/M · 3.A · apply-rule / log-line / forward · system-event-indicator<br>**E5 Q40** .6 · app/M · 3.A · infer / log-line / inverse · expected-behavior-indicator | 2 | Distinct, watch. Six slots on five statements. Two concept labels are generic (Exam 4 Q03, Exam 5 Q40) and give a drafter little to separate them. |
| **4.4.B** (5) Choose a detection control given endpoint resources, budget and criticality. | **E1 Q14** .1 · jud/M · 3.B · choose / scenario-fact / remedy · low-memory-monitor<br>**E2 Q52** .2 · jud/H · 3.B · evaluate / scenario-fact / forward · fleet-monitoring-cost<br>**E3 Q47** .3 · jud/M · 3.B · prioritize / table-row / remedy · sensitive-endpoint-pair<br>**E4 Q11** .2 · jud/H · 3.B · compare / table-row / forward · central-alerting-budget<br>**E5 Q51** .1 · jud/M · 3.B · s05 · justify / table-row / inverse · limited-local-capacity | 2 | **CHANGES**. F-2: Exam 1 Q14 mirrors Q12 (4.4.C); Exam 4 Q11 mirrors Q12 (5.6.B); Exam 5 Q51 mirrors Q54. Swap statements between Exam 1 Q14 and Exam 2 Q52. |
| **4.4.C** (6) Evaluate endpoint detection by its operational cost and its effect during an attack. | **E1 Q12** .1 · app/H · 3.C · compare / table-row / consequence · scanning-delay<br>**E2 Q12** .2 · rec/M · 3.C · explain / scenario-fact / consequence · late-interception-value<br>**E3 Q01** .1 · jud/M · 3.C · evaluate / scenario-fact / forward · resource-contention<br>**E3 Q12** .3 · jud/H · 3.C · predict / log-line / consequence · signature-evasion-gap<br>**E4 Q22** .3 · rec/M · 3.C · infer / scenario-fact / inverse · low-false-alarm-profile<br>**E5 Q54** .1,.3 · jud/H · 3.C · prioritize / scenario-fact / remedy · low-overhead-scan-tradeoff | 2 | **CHANGES**. F-2: Exam 5 Q54 repeats Q51 and overlaps Q14 (3.5.D). Move it to statement .2. Exam 4 Q22 must rest on the false-alarm half of statement .3. Exam 1 Q12 is close to the avoid list. |
| **4.4.D** (6) Use authentication evidence to recognize possible password attacks. | **E1 Q59** .3 · app/M · 3.D · AI · infer / log-line / forward · rapid-multi-account-attempts<br>**E2 Q25** .2 · app/E · 3.D · s02 · locate / log-line / inverse · unusual-origin-success<br>**E3 Q25** .1 · jud/M · 3.D · evaluate / event-sequence / forward · single-account-failure-burst<br>**E4 Q14** .4 · app/H · 3.D · compare / event-sequence / inverse · default-login-burst<br>**E4 Q53** .5 · app/H · 3.D · s05 · explain / message-body / consequence · offline-evidence-limit<br>**E5 Q32** .1,.5 · app/H · 3.D · AI · justify / alert-detail / forward · offline-guessing-risk-after-confirmed-hash-exposure | 2 | **CHANGES**. F-1: Exam 2 Q25, Exam 4 Q53 and Exam 5 Q32 each duplicate or state a Section II criterion on the same form. Three statement changes. |

### Unit 5

| Objective | Planned slots | Least distance | Verdict |
|---|---|---|---|
| **5.1.A** (5) Explain how exploiting weaknesses in applications and files can expose, damage or destroy data or disrupt operations. | **E1 Q51** .3 · jud/H · 1.C · s05 · evaluate / log-line / consequence · shared-edit-disruption<br>**E2 Q22** .1 · jud/M · 1.C · predict / scenario-fact / consequence · unencrypted-media-theft<br>**E3 Q20** .3 · app/H · 1.B · s01 · trace / permission-bits / consequence · unauthorized-edit-path<br>**E4 Q13** .2 · rec/E · 1.B · explain / scenario-fact / forward · excessive-administrator-reach<br>**E5 Q06** .3 · jud/M · 1.C · infer / log-line / forward · illicit-read-severity | 2 | Distinct. Disruption, media theft, edit path, administrator reach, read severity. |
| **5.1.B** (5) Explain which application weaknesses enable common attacks and how each attack takes advantage of them. | **E1 Q46** .7,.8 · rec/M · 1.B · trace / scenario-fact / consequence · excess-input-damage<br>**E2 Q09** .5,.6 · app/H · 1.B · infer / log-line / forward · persistent-script-effect<br>**E3 Q44** .2 · app/M · 1.B · s04 · trace / policy-clause / forward · unchecked-input-boundary<br>**E4 Q17** .6 · jud/H · 1.C · s01 · evaluate / event-sequence / consequence · repeated-viewer-exposure<br>**E5 Q19** .1,.2 · app/M · 1.B · s01 · infer / message-body / inverse · input-trust-assumption | 2 | Distinct, watch. Five different weaknesses. Set chains to watch: Exam 4 Q16 to Q17, Exam 3 Q43 and Q44. |
| **5.1.C** (5) Assess what risks arise from weaknesses in applications or data, then document your findings. | **E1 Q09** .1,.2 · jud/H · 1.C · evaluate / scenario-fact / forward · sensitive-record-loss<br>**E2 Q49** .3 · app/H · 1.D · s05 · document / message-body / forward · restricted-data-risk<br>**E3 Q05** .4 · jud/M · 1.D · apply-rule / scenario-fact / inverse · low-sensitivity-file-rating<br>**E4 Q23** .1 · app/M · 1.D · translate / table-row / forward · data-integrity-risk-record<br>**E5 Q52** .2 · jud/H · 1.D · justify / scenario-fact / consequence · regulated-file-loss | 2 | Distinct. Rating bands differ by statement on every form. |
| **5.2.A** (3) Explain why data state and sensitivity affect the kind and strength of safeguards needed. | **E1 Q20** .2 · jud/M · 2.B · choose / scenario-fact / remedy · lifecycle-protection-pair<br>**E2 Q48** .3,.5 · rec/M · 2.A · s05 · explain / policy-clause / forward · handling-label-purpose<br>**E4 Q20** .4 · rec/E · 2.A · classify / scenario-fact / forward · sensitive-record-class | 2 | Distinct. Lifecycle pair, label purpose, record class. |
| **5.2.B** (2) Identify the scope of cryptography and web application security policies. | **E2 Q13** .1 · rec/E · 2.A · explain / scenario-fact / forward · key-management-policy<br>**E3 Q16** .2 · rec/E · 2.A · classify / scenario-fact / inverse · web-protection-scope | 2 | Distinct. Key management policy versus web protection scope. |
| **5.2.C** (4) Determine which access control model suits an application or data protection requirement. | **E1 Q29** .2,.7 · jud/H · 2.B · evaluate / scenario-fact / remedy · restricted-role-bundle<br>**E3 Q41** .5,.6 · app/H · 2.C · apply-rule / table-row / forward · confidentiality-level-decision<br>**E4 Q43** .4 · rec/M · 2.C · infer / scenario-fact / forward · discretionary-owner-authority<br>**E5 Q60** .1,.3 · app/M · 2.D · document / config-setting / forward · rule-based-operation-condition | 2 | Distinct. Four access models, one per form. |
| **5.2.D** (5) Read Linux file permissions and write changes in numeric or symbolic form. | **E1 Q07** .2,.3 · app/M · 2.C · infer / permission-bits / forward · effective-group-access<br>**E2 Q59** .5,.7 · app/M · 2.D · apply-rule / permission-bits / remedy · symbolic-execute-removal<br>**E3 Q19** .2,.3,.6 · app/M · 2.D · s01 · predict / permission-bits / consequence · proposed-mode-outcome<br>**E4 Q02** .4 · app/E · 2.D · locate / permission-bits / inverse · extended-permission-indicator<br>**E5 Q45** .1,.3 · app/M · 2.C · s04 · compare / command-output / inverse · authorized-writer-class | 2 | Distinct, watch. Five different permission tasks. Every form also reads permissions in Section II; the listings must differ. |
| **5.3.A** (4) Explain how encryption keeps file contents confidential. | **E1 Q27** .1 · rec/E · 2.A · classify / scenario-fact / forward · ciphertext-state<br>**E2 Q20** .3 · rec/M · 2.C · compare / scenario-fact / consequence · shared-key-search-effort<br>**E4 Q28** .2,.4 · jud/M · 2.B · choose / scenario-fact / remedy · shared-secret-handling<br>**E5 Q23** .5 · rec/M · 2.A · explain / scenario-fact / inverse · chunk-processing-characteristic | 2 | Distinct. Ciphertext state, key search effort, secret handling, block processing. No hard slot in topic 5.3. |
| **5.3.B** (5) Use a symmetric cipher to encrypt and recover a file. | **E1 Q06** .4 · rec/M · 2.D · apply-rule / command-output / remedy · select-file-decryption-operation<br>**E2 Q04** .2 · rec/M · 2.A · compare / crypto-parameter / forward · invariant-block-size<br>**E3 Q59** .1 · rec/E · 2.A · explain / scenario-fact / forward · stored-file-aes<br>**E4 Q59** .4 · app/M · 2.D · trace / command-output / forward · password-consistency-across-file-operations<br>**E5 Q42** .3 · rec/E · 2.A · locate / command-output / inverse · symmetric-tool-recognition | 2 | Distinct, watch. Exam 1 Q06 and Exam 4 Q59 both run the decryption step from command output; they differ in two fields. The named-only statement .3 sits at recognition and easy. |
| **5.4.A** (3) For each side of an encrypted exchange, determine which key from the asymmetric pair is needed. | **E1 Q36** .2,.4 · rec/E · 2.A · explain / scenario-fact / forward · public-encryption-role<br>**E2 Q43** .3 · rec/M · 2.D · choose / scenario-fact / remedy · private-key-custody<br>**E5 Q07** .1,.2 · rec/M · 2.C · infer / scenario-fact / inverse · recipient-key-requirement | 2 | Distinct. Public key role, private key custody, recipient key. |
| **5.4.B** (4) Explain how key length affects search effort and performance. | **E1 Q55** .1 · app/E · 2.C · calculate / scenario-fact / forward · binary-keyspace<br>**E3 Q57** .3,.5 · jud/M · 2.C · evaluate / crypto-parameter / consequence · same-algorithm-strength<br>**E4 Q47** .2 · app/M · 2.C · infer / scenario-fact / inverse · key-length-from-average-guesses<br>**E5 Q04** .4 · jud/M · 2.C · predict / scenario-fact / consequence · hardware-speed-and-key-choice | 2 | Distinct. Keyspace forward, key length backward, same-algorithm strength, hardware speed. |
| **5.4.C** (3) Use public-key tools to generate keys and encrypt or decrypt a file. | **E2 Q35** .3 · app/M · 2.D · locate / command-output / forward · public-export-artifact<br>**E3 Q02** .1 · rec/E · 2.A · classify / scenario-fact / forward · asymmetric-family-recognition<br>**E4 Q07** .3 · app/M · 2.D · apply-rule / command-output / remedy · decryption-key-selection | 2 | Distinct. Exams 2 and 4 share statement .3 (locate the export, select the key); two fields apart. |
| **5.5.A** (3) Identify application security principles for building in safeguards and enabling them by default. | **E2 Q38** .1,.2 · jud/M · 2.C · evaluate / scenario-fact / consequence · vendor-accountability<br>**E3 Q04** .1,.3 · jud/M · 2.B · choose / config-setting / remedy · protective-initial-settings<br>**E5 Q20** .1 · jud/H · 2.B · s01 · evaluate / policy-clause / remedy · development-stage-safeguards | 2 | Distinct. Vendor accountability, initial settings, stage safeguards. |
| **5.5.B** (4) Explain how checking application input reduces attack risk. | **E1 Q56** .2 · rec/E · 2.A · explain / scenario-fact / forward · data-entry-checks<br>**E3 Q43** .1,.2 · jud/H · 2.C · s04 · AI · evaluate / message-body / remedy · unsafe-character-filtering<br>**E4 Q41** .2 · rec/M · 2.C · predict / scenario-fact / consequence · rejected-untrusted-data<br>**E5 Q57** .2 · app/H · 2.D · apply-rule / config-setting / remedy · boundary-validation-change | 2 | Distinct, watch. Entry checks, character filtering, rejected data, boundary change. Exam 5 Q57 sits beside Section II part A.iv; different data required. |
| **5.6.A** (5) Explain how activity records, decoys and integrity checks reveal attacks on data. | **E1 Q52** .1 · app/E · 3.A · s05 · locate / log-line / forward · audit-attribution<br>**E2 Q45** .2 · rec/E · 3.A · explain / scenario-fact / forward · why-decoy-access-is-unusual<br>**E3 Q37** .3 · app/M · 3.A · infer / log-line / inverse · digest-inventory-signal<br>**E4 Q18** .1 · app/H · 3.A · s01 · trace / event-sequence / inverse · audit-sequence-for-submission<br>**E5 Q59** .2 · rec/M · 3.A · predict / scenario-fact / consequence · which-file-event-triggers-decoy-alert | 2 | **CHANGES**. F-2: Exam 3 Q37 and Q38 (5.6.D) are adjacent and both infer backward from digest against baseline. Move Q37 to statement .1. Watch Exam 2 Q45 and Exam 5 Q59 (both decoy). |
| **5.6.B** (5) Choose data or application monitoring based on cost, value and classification. | **E1 Q58** .2 · jud/H · 3.B · prioritize / scenario-fact / remedy · high-value-data-monitoring<br>**E2 Q50** .3 · jud/H · 3.B · s05 · choose / policy-clause / remedy · classification-led-monitoring<br>**E3 Q21** .2 · jud/M · 3.B · s01 · evaluate / command-output / remedy · critical-file-review<br>**E4 Q12** .1 · jud/M · 3.B · compare / scenario-fact / forward · organization-wide-transfer-monitor<br>**E5 Q55** .1,.2 · jud/M · 3.B · justify / scenario-fact / inverse · affordable-integrity-monitoring | 2 | **CHANGES**. F-1: Exam 1 Q58 repeats Section II part E.iii. F-2: Exam 3 Q21 and Exam 4 Q12 mirror other slots on their forms. Three statement changes. |
| **5.6.C** (5) Evaluate a detector's timing and blind spots. | **E1 Q53** .3 · jud/M · 3.C · s05 · predict / alert-detail / consequence · unchanged-copy-blind-spot<br>**E2 Q58** .1,.2 · jud/M · 3.C · compare / log-line / forward · live-and-late-alerts<br>**E3 Q45** .2 · jud/M · 3.C · s04 · AI · explain / message-body / consequence · immediate-review-benefit<br>**E4 Q05** .1 · app/M · 3.C · infer / log-line / inverse · decoy-notification-timing<br>**E5 Q44** .2 · jud/M · 3.C · s04 · evaluate / command-output / forward · retrospective-review-limit | 2 | Distinct. Unchanged copy, live against late, immediate review, decoy timing, retrospective limit. |
| **5.6.D** (5) Use a hash comparison to identify any change to a file. | **E1 Q60** .1,.3 · app/M · 3.D · compare / command-output / forward · baseline-digest-mismatch<br>**E2 Q46** .3 · app/E · 3.D · locate / table-row / forward · modified-release-file<br>**E3 Q38** .1 · rec/M · 3.D · infer / command-output / inverse · unchanged-file-expectation<br>**E4 Q57** .2 · app/M · 3.A · choose / command-output / remedy · matching-digest-utility<br>**E5 Q43** .1,.3 · app/H · 3.D · s04 · trace / crypto-parameter / forward · change-window-between-last-match-and-first-mismatch | 2 | Distinct, watch. Exam 1 Q60 and Exam 2 Q46 both find a mismatch; two fields apart. Exam 3 Q38 keeps its statement once Q37 moves. |
| **5.6.E** (5) Analyze log files to find and report signs that an application has been attacked. | **E1 Q04** .3 · app/M · 3.D · locate / log-line / forward · excessive-request-length<br>**E2 Q29** .1 · app/H · 3.D · trace / event-sequence / forward · suspicious-query-field<br>**E3 Q17** .4 · app/H · 3.D · compare / log-line / inverse · abnormal-path-evidence<br>**E4 Q16** .2 · app/M · 3.D · s01 · AI · infer / alert-detail / forward · client-script-alert<br>**E5 Q29** .3 · app/H · 3.D · evaluate / alert-detail / inverse · request-size-outliers | 2 | Distinct, watch. Exam 1 Q04 and Exam 5 Q29 share statement .3 (oversized request); they differ in three fields. |

Rows: 79 of 79. Distinct: 48. Distinct with a watch note: 19. Changes required: 12.

## Appendix B. SHA-256 of the reviewed inputs

These identify what was reviewed at `dd67feb`. They are not the hashes to freeze.

| File | SHA-256 |
|---|---|
| `blueprints/exam-1.yaml` | `c6cdc29da692b4bc5ecdfdff9be466877f31c9e499fb301d59baadbfba84fdc6` |
| `blueprints/exam-2.yaml` | `868b363a359ea07a73fb00c8fd812b683847c1f77d65c0a7ca0a3cf170613ae2` |
| `blueprints/exam-3.yaml` | `d1262d12a1167060937bde524aaf6a2279b8ef05f528b92f871acd46e8a72a17` |
| `blueprints/exam-4.yaml` | `4202f48a1297109fe68c167d047c5386ddc83dd49a8fc3eee06127d1384369d7` |
| `blueprints/exam-5.yaml` | `64e0736b4720a17c95831bb4fb142affd09106fbd47514a9528138f9123dbc92` |
| `blueprints/frq-matrix.yaml` | `244a8e78bb01efcafa96c7ef93474f90ff9a001fc2617efa1ae482756fcbc37e` |
| `blueprints/vocab.yaml` | `63246d4fea6e1a88837a3826a8b6917e428e5660bf495146b820f85c0a713257` |
| `blueprints/README.md` | `9ded147e3dd1a7daf5b78aeea3e63f2894b8050b0c9c092eeab509b8bf789b66` |
| `registry/scenarios.yaml` | `7f0f4eb3efcfee7530f7a0fafc443242e9982dd741b42965efec00dadf78b5f6` |
| `docs/drafting/blueprint-rules.md` | `0764b24a0bf682c78a7abb0270ae076eabad444186e30c49dded69650ed01bde` |
