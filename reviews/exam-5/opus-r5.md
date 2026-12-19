# Exam 5 · Opus council review, round 5

## Header

| Field | Value |
|---|---|
| Exam | `exam-5` |
| Stage | `opus` |
| Round | 5 (`opus-r5`), changed-item re-review under ruling R16 |
| Reviewer model | `claude-opus-5-5` |
| Date | 2026-12-20 |
| `exam_hash` | `9657ea8c30d561015d7cdad43add799d7e132e1f6ecd8506c19732aa82ef3309` |
| `frq_hash` | `73d6d47bc6edef66d63e0ae2e1e34a5ae034b5f4112a6fe2ace470e7b5bb94a1` (unchanged since `opus-r1`) |
| `manifest_hash` | `0667c3880adde0db23bcdb06a3c0866b85389f8dcb0bbf28dae6f78da49e2893` |
| Build commit | `f8fb329bddb2c4f06b406bc37bedf046236950f8` (from `review/astra-r9-5`), checked out as `review/opus-r5-5` |
| Issue | #53 (batch fix round 2, then the fixes for Astra round 8) |
| Scope | `changed`. Items: `exam-5-q08`, `exam-5-q29`, `exam-5-q30`, `exam-5-q32`. Criteria 1–9 and Overall, with 5, 7 and 9 rescored for the whole exam. Criterion 8: `section-i.pdf` pages 3, 4, 5, 6, 11 and 12, and `explanations.pdf` pages 3 and 9. No pages removed |

I compiled and rendered the exam in the Debian TeX container (`render check: 0 failure(s)`). On the host, `uv run apcy council next exam-5` returned:

- stage `opus`;
- the four items above;
- every criterion;
- the eight pages above;
- no unresolved findings.

The page list includes Section I page 12, which Astra round 9 did not list. My last round was on an older page inventory, and page 12 holds Q32, so the difference is expected.

### Order of work

1. Built the bundle with `council bundle exam-5 --stage opus`.
2. Solved Q08, Q29, Q30 and Q32 from the bundle's `section-i.pdf` alone. I saved the answers and reasoning in `solve-table.yaml`, with a copy in my session scratchpad.
3. Only after saving did I open the following:
   - `sealed/` and `build/exam-5/key.csv`;
   - the four item records;
   - the record diff since my round 4 build (`d790af5`);
   - the ledger and my round 4 report;
   - `reviews/batch/opus-r1.md`;
   - `astra-r9.md`;
   - the neighbouring records in Exams 1–4.

   I did not open any Fable report for this exam.

The FRQ hash is unchanged, so the FRQ keeps my round 1 full solve under P34. The other 56 items keep their earlier Opus full solves, because their hashes are unchanged.

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 8 | `exam-5-q08` | `e897f4eebf08` | B | B | yes | agree | - |
| 29 | `exam-5-q29` | `adcc96aa7454` | A | A | yes | agree | - |
| 30 | `exam-5-q30` | `d561f0951691` | A | A | yes | agree | - |
| 32 | `exam-5-q32` | `c8ca32f2dc97` | C | C | yes | agree | - |

My reasoning before I opened any key:

- **Q08 (B).** The alert is in the yard zone at 19:07:10, so the window runs from 19:07:04 to 19:07:16. All three clips fall inside it.
  - Lamp (19:07:04, yard): an animal. It explains the motion but shows no breach.
  - Booth (19:07:08, lot): wrong zone, so it cannot confirm the yard alert, whatever it shows.
  - Shed (19:07:14, yard): a person in a zone closed to everyone confirms the breach. Switching off panel breakers cuts power and destroys nothing, so the attack is power disruption.
  - C pairs the right clip with the wrong label.
  - The key does not depend on reading the window as inclusive. If the lamp clip at exactly six seconds were excluded, D would still be wrong.
- **Q29 (A).** The cookie is 1,030 bytes against a 1,024-byte limit, which suggests an overflow attempt.
  - The status and reply size match the ordinary request Q9. A normal reply cannot show that the attempt failed (B).
  - Forwarding shows that the request was delivered, not that it had any effect (C).
  - Nothing about script content is logged (D).
- **Q30 (A).** Rule 6 (Deny, Outbound, TCP 443, .20–.30) lies wholly inside rule 3 (Deny, Outbound, TCP 443, .18–.37). Rules 1 and 2 match none of those packets: rule 1 is inbound UDP, and rule 2 starts at .38.
  - Rule 5 is only partly covered by rule 4, because rule 4 ends at .57 and rule 5 reaches .67.
  - Rule 7 is on port 8443, which rule 4 does not cover.
  - Rule 4 is inbound and rule 2 is outbound, so rule 2 cannot take rule 4's traffic.
- **Q32 (C).** Guessing against copied hashes happens offline and leaves no record at the service, so the AI's premise holds. Its conclusion does not: a password recovered from the copy is still used by signing in, so the 09:18 success could be such a use.
  - A treats the sign-in as an offline guess.
  - B contradicts offline guessing.
  - D turns a possibility into proof. A legitimate sign-in leaves the same row.

I recomputed both computed items myself: Q08 (`logs.camera-clip`) by the zone and time window, and Q30 (`firewall.overlapping-rules`) by range containment. `apcy verify exams/exam-5` lists Q29 and Q32 as conceptual (`kind: none`). That fits, because a size comparison or a sign-in count cannot decide what the log may claim.

## Scores

| Criterion | Score | Lowered by |
|---|---|---|
| 1 Item correctness | 100 | - |
| 2 Framework alignment and calibration | 100 | - |
| 3 Distractor quality and answer spotting | 100 | - |
| 4 Novelty and leakage | 100 | - |
| 5 Whole-exam construction | 100 | - |
| 6 FRQ and scoring guidelines | 100 | - |
| 7 Diversity inside the exam | 100 | - |
| 8 Presentation | 100 | - |
| 9 Other findings | 100 | - |
| **Overall** | **100** | Lowest of 1 to 9 |

## Findings

No new findings. Opus has no open or disputed finding to restate: my round 4 recorded none, and every earlier Opus finding was closed by then. The four Astra round 8 findings belong to Astra, which closed them in round 9. I checked the state each one describes, and none survives:

- Q08 no longer pairs Exam 3 Q34's two classifications (dumpster diving and shoulder surfing).
- The Q29 explanation and evidence B compare only the logged status and reply size.
- Q30 rule 3 reads `Outbound` on Section I page 11 and explanations page 9.
- Q32 evidence A no longer excludes an ordinary sign-in.

## Coverage and criterion detail

### C1 · Item correctness

All four answers equal the key. Every fact in the four stems, logs, tables, `option_evidence` lines and explanations holds against the printed exhibit:

- The Q08 window in the explanation ("19:07:04 through 19:07:16") matches the six-second rule.
- The Q29 explanation compares only the logged status and reply size, and claims nothing about the reply bodies.
- In the Q30 explanation, "Rules 1 and 2 match none of those packets" is true for .20–.30 outbound.
- The Q32 explanation keeps the key at "could" ("nothing in the row proves it").

### C2 · Framework alignment and calibration (index certified at `13f1685`, no diff since)

**Q08: classifying the attack by 2.2.B.3 and 2.2.B.5 while tagged 2.4.C.2.** I judge this sound.

- Rule 2.2 requires each EK to nest under the item's LO. Content from 2.2.B therefore cannot be tagged on a 2.4.C item, and the record correctly carries only 2.4.C.2.
- Rule 2.4 requires the key to depend on at least one tagged EK. It does.
  - 2.4.C.2 is "pair a motion detector with cameras … verify whether a physical breach is genuine".
  - That step removes A (a clip from the wrong zone) and D (an animal, not a breach).
  - Without it, a student who classifies attacks well cannot pick between A and B, because each names its own clip's attack correctly.
- Rule 2.7 holds, because 2.2.B.3 and 2.2.B.5 are in the index.
  - 2.2.B.3 names "tampering with an electrical panel's fuses or breakers" under power disruption, with "breaker" among its terms.
  - 2.2.B.5 names outright hardware destruction under "physical destruction".
  - The B-against-C step therefore rests on index wording, not on outside knowledge.
- Skill 3.D is "find an attack and say what kind it is". Naming the attack type is the second half of that action, so the cross-topic knowledge serves the tagged skill rather than adding a second task.
- Both EKs are `depth: taught`, and 2.2.B carries no `classification` field or `open_points` entry that conflicts.

The difficulty is `medium` at 65 s. That fits three log rows, a zone and time filter and one classification. The blueprint diff from `d790af5` changes only the fingerprint concepts of slots 8, 29 and 30. No LO, EK, skill, difficulty or key changed, and `blueprint conform --complete` passes for each exam and for the five together.

**Q29, Q30 and Q32.** The tags are unchanged and still fit:

| Item | LO and EK | Skill | Difficulty | What the decision rests on |
|---|---|---|---|---|
| Q29 | 5.6.E / 5.6.E.3 | 3.D | hard, 80 s | An oversized input as an overflow signal, and what the log can show about the outcome |
| Q30 | 3.4.B / 3.4.B.1–2 | 2.C | hard, 94 s | First-match evaluation of complete against partial containment |
| Q32 | 4.4.D / 4.4.D.5 | 3.D | hard, 90 s | Reviewing AI output (`output-review`) on whether a log can hold evidence of a copied-hash compromise |

Rule 2.11 still holds for each item at `hard`:

- Q29 needs the attack class and then the overclaim judgment.
- Q30 needs a universal claim over a range, with near-miss containment on port, direction and range end.
- Q32 needs the student to separate the AI's true premise from its false conclusion, and then "could" from "shows".

### C3 · Distractor quality and answer spotting

| Item | Option lengths (characters) | Key at `planned_key` | Notes |
|---|---|---|---|
| Q08 | 59–64 | B | Each distractor fails one test: A the zone, C the classification, D breach against motion |
| Q29 | 87–97 | A | The key is the shortest option. "Suggests" appears in A, B and D, so hedged wording does not mark the key |
| Q30 | 49 each | A | Each distractor is a real overlap that fails on one dimension: range end, port or direction |
| Q32 | 66–70 | C | "Could" appears in A and C, and the 09:18 sign-in in A, C and D. Neither marks the key |

- Only Q26, Q31 and Q49 have a key that is the single longest option on the form.
- The `misconception_tags` on all four items match the errors that the distractors carry.
- `runner_up: null` and `judgment: false` fit, because each item has one defensible answer.
- `keys check --complete` passes for all five exams.

### C4 · Novelty and leakage, and the batch checks for this round

`apcy dupes` covered 385 items and 70 FRQ parts and reported 0 failing, 0 waived, 0 reported and 0 leak candidates. I read `build/dupes.md` and `build/leaks.md`.

**Has each old decision gone?** Yes, for all four items (from `reviews/batch/opus-r1.md` and the item history):

| Item | Old decision | New decision | Status |
|---|---|---|---|
| Q08 | `batch-opus-r1-04`: camera counts against badge approvals, keyed as tailgating, the same piggybacking and tailgating contrast as Exam 3 Q35. The batch round 2 version named dumpster diving, which Astra round 8 matched to Exam 3 Q34 | A breach confirmed by zone and time, then power disruption against physical destruction | Gone. No tailgating, piggybacking, dumpster diving or shoulder surfing remains |
| Q29 | `batch-opus-r1-01`: flag the request whose length is over the limit, the same move as Exam 1 Q04 | The oversized request is given. A, B and C all accept the overflow suspicion, and the key turns on what a normal reply and forwarding can show | Gone |
| Q30 | `batch-opus-r1-06`: a host deny shadowed by an earlier, broader allow, Exam 1 FRQ D(i)'s failure | A deny made redundant by an earlier, wider deny. Removing it changes no outcome | Gone. No permit defeats a deny |
| Q32 | `batch-opus-r1-03`: a pre-copy event ruled out by timing, as in Exam 4 Q53 | Every logged event follows the copy, and the decision is "could" against "shows" | Gone |

**Q08 against the neighbours named in the task:**

| Neighbour | What it asks | Shared decision with Q08 |
|---|---|---|
| Exam 1 Q18 (2.2.A.5, 1.A) | Classify a trash search as dumpster diving | None. A different attack family, and no detection step |
| Exam 1 Q49 (2.2.B.3, 1.B) | Trace a disconnected outlet strip to the two services it takes down | Same EK, different decision. Q49 gives the power cut and asks for its effect. Q08 asks whether an observed action is power disruption at all |
| Exam 2 Q06 (2.4.C.2, 3.D) | Order a badge, a staff exit and a visitor entry around one alert to decide whether an escort was present | Same EK and skill. Q06 asks about permission from sequence. Q08 filters clips by zone and time, then classifies the attack. No shared decision |
| Exam 3 Q34 (2.4.C.1, 3.D) | Follow one coat through camera rows and match a 2.2.A observation to a route | A shared two-part shape ("which evidence, and which attack"), but different EKs (2.4.C.1 against 2.4.C.2), attack families (2.2.A against 2.2.B) and second steps (route against alert verification). Not a repeated decision |
| Exam 3 Q35 (2.2.A.2–3, 1.A) | Piggybacking against tailgating from interviews | None. Q08 now has no assisted or unnoticed entry |
| Exam 4 Q33 (2.2.B.1, 2.2.B.3, 1.C) | Rank power threats by likelihood and harm. Option A is a tripped main breaker | The breaker appears in both. Q33 weighs risk among power threats that are already identified. Q08 tells breaker tampering apart from destruction. No shared decision |

**Q08 inside Exam 5.** Only Q02 (2.4.A: employee observation against camera, motion and patrol) touches detection, and no other item classifies a 2.2.B attack. No collision.

**Q29, Q30 and Q32 against neighbours:**

- Q29 against Exam 1 Q04: Q04 joins logged URL parts to find the over-limit request. Q29 never asks which request is oversized.
- Q30 against the 3.4.B and 4.3.D cells:
  - Exam 1 Q33 and Exam 3 Q15 are plain first-match evaluations.
  - Exam 2 Q54 turns on a range deny partly pre-empted by an allow.
  - Exam 1 FRQ D(i) and D(ii) concern a shadowed host deny.
  - Exam 5 FRQ C(i) is a missing allow before a default deny.
  - None asks for a redundant rule under a same-action superset.
- Q32 against Exam 4 Q53 and B(ii): Q53's date exclusion has no counterpart now. B(ii)'s point that offline guessing leaves the log quiet is a premise that the AI states correctly in Q32.

**Other neighbours flagged by the drafter.** Exam 1 Q22 against Exam 5 Q39 (3.1.A.2) is outside my changed scope, because Q39's hash is unchanged. On a read, Q22 asks for the MAC-flooding mechanism. Q39 states that mechanism in its stem and keys on the consequence together with which data is in transit and which is on disk. They share the mechanism as background, and Q39 adds a decision of its own. That pair, Exam 1 Q33 against Exam 2 Q54, and Exam 3 Q40 against Exam 2 Q11 are batch cells that do not involve a changed Exam 5 item. I left them to the batch round.

**Leakage inside Exam 5.**

- Q29 names neither SQL injection nor any query marker, so it gives away nothing in FRQ A.
- Q30 gives away nothing about FRQ C(i)'s missing allow.
- Q32 names neither the precomputed-table attack nor salting nor the reset scope, so it gives away nothing in FRQ B(i)–(iii).
- Q08 shares no fact with any other item.

### C5 · Whole-exam construction

The diff from my round 4 build `d790af5` to `f8fb329` (58 commits) touches these exam-5 files:

- the four item records;
- `README.md`, where the reading load moves from 6,251 to 6,199 words and the time from 4,065 to 4,035 s;
- `page-proof.md`;
- three fingerprint concepts in `blueprints/exam-5.yaml`.

Outside the exam, `tools/apcy/verify/hooks/access.py` and its tests changed. No `layout.yaml`, `manifest.yaml`, `frq.yaml`, stimulus, registry or spec file changed for exam-5.

The form still holds:

- 60 questions, 16 of them in 5 sets;
- units 6/10/14/14/16;
- skill categories 20/22/18;
- 15 easy, 29 medium and 16 hard;
- 15 of each key letter;
- stimuli: 14 logs, 9 configuration tables, 8 message documents, 5 command outputs, 4 figures and 20 stem-only items.

The longest run of one key letter is A at Q29–Q31, three in a row, and `keys check --complete` passes. Q29–Q31 concern an incident claim, an ACL and a digest count, so the run does not follow content.

Gate results:

- `blueprint conform --complete` passes for each exam and for all five together. The five-exam run checks the reading-load mean.
- `keys check --complete` passes for each exam.
- `blueprint check` passes for all 5 blueprints.

The timing (4,035 s of answering against 4,800 s) leaves about 13 minutes to mark and review. That is an estimate, and no student has trialled it. The R3 and R6 assumptions are still written as assumptions in the README.

### C6 · FRQ and scoring guidelines

The FRQ hash is unchanged, so my round 1 solve carries. `apcy frq check exams/exam-5/frq.yaml` passes (2 script-verified, 12 judgment-only), and `apcy frq gate` passes. I reread the FRQ prompts for leakage against the four changed items (see C4).

### C7 · Diversity inside the exam

The four changed fingerprints are distinct from each other and from the rest of the form:

| Item | Task shape | Concept | Evidence | Direction |
|---|---|---|---|---|
| Q08 | apply-rule | closed-zone-breaker-tampering | log-line | inverse |
| Q29 | evaluate | oversized-cookie-report-claim | alert-detail | inverse |
| Q30 | evaluate | redundant-rule-under-wider-deny | config-setting | forward |
| Q32 | justify | logged-use-after-hash-exposure | alert-detail | forward |

**Q29 and Q32: considered, not a finding.** Q29 and Q32 both reward the cautious reading of a log ("suggests … outcome unknown" against "failed" or "succeeded"; "could" against "shows"). I checked whether this is a repeated decision and judged it is not:

- The LOs differ (5.6.E against 4.4.D).
- The evidence differs (gateway sizes against sign-in rows).
- The misconception each item targets differs. In Q29 it is a normal reply read as a failed attack. In Q32 it is an offline guess read as a sign-in.
- In Q32 the hedge sits in a distractor too (A says "could"). A student cannot answer either item from the other's rule.

Across the 60 items, I found no interchangeable sets and no run of identical work.

### C8 · Presentation (changed pages)

I rasterised each listed page at 150 dpi from `build/exam-5/pdf/`. The `section-i.pdf` there is byte-identical to the bundle's copy. All 68 page hashes in `pages.json` equal the Astra round 9 inventory, so this render reproduces that one exactly.

| Document | Page | Inspection |
|---|---|---|
| Section I | 3 | Q07 complete. All three Q08 log rows sit on single lines with no wrapping. The stem and all four options are present. The Q09 figure, its labels and its options clear the footer |
| Section I | 4 | Q10, and Q11's terminal block with aligned columns and the default-action line |
| Section I | 5 | The Q12 figure, its caption and options. Q13's continuation arrows are distinct from the numbered rows |
| Section I | 6 | The Q14 table's wrapped headers and four rows, and the Q15 options |
| Section I | 11 | Q29's three rows fit on single lines, and option C wraps cleanly. The Q30 table has seven rows, rule 3 reads "Outbound", and both range endpoints are legible. Q31 complete |
| Section I | 12 | The Q32 intro, its two-row log, the AI assessment and the options. The Q33 table and Q34 |
| Explanations | 3 | Q08–Q10 have answer letters and four evidence lines each. The Q08 time window and both camera actions are clear |
| Explanations | 9 | Q29–Q32 are complete. The Q29 reply comparison is limited to status and size, Q30 shows rule 3 as outbound, and Q32 evidence A is qualified |

I found no clipping, overlap, broken reference or production wording. The explanations agree with the records. No answer-space page changed. The other 60 pages are unchanged and carry over.

### C9 · Other findings

I ran these with Python 3.12 through uv. Per the light-verification ruling for #53, I did not run `make check`. This commit has no published `verified-content` or `verified-guard` status yet, and the orchestrator runs the full gate before merge.

| Command | Result |
|---|---|
| `make setup` | ok |
| `apcy validate exams/exam-N` (N = 1–5) | ok for each |
| `apcy verify exams/exam-N` | ok. Script-verified counts are 21, 14, 15, 11 and 21 |
| `apcy blueprint conform --complete` | ok, for each exam and for all five together |
| `apcy keys check --complete` | ok for each |
| `apcy compile exams/exam-N` and `--check` | ok for each |
| `python tests/test_exam_readme.py exam-N` | Each generated block appears verbatim in its README |
| `pytest -q tests/test_exam_readme.py` | 7 passed |
| `apcy dupes` | 0 failing, 0 waived, 0 reported, 0 leaks |
| `apcy guard` | Passed with `build/` moved out of the checkout. Inside the checkout it flags only the generated PDFs under `build/` |
| `apcy registry check`, `apcy lint safety`, `apcy lint style` | Passed. Style warns only on fixture fx-verify Q02, Q08 and Q09 |
| `apcy blueprint check`, `apcy frq gate` | ok |
| `pytest -q` on the seven test files below | 369 passed |
| `pytest -q tests/test_exam_plans.py tests/test_blueprint_freeze.py` | 119 passed |

The seven test files in the 369-test run were `test_exam_5_access.py`, `test_exam_5_distinct.py`, `test_exam_5_evidence.py`, `test_exam_5_monitoring.py`, `test_verify_access.py`, `test_verify_network_decisions.py` and `test_verify_runner.py`.

The README's reading load (6,199 words) and time (4,035 s) are regenerated from the records and match. The changed items use registered fictional names (Slatebird Design, Rivermint Dispatch, Goldfinch Bay Bakery, `parcel-mon`, `slate-ws`) and addresses in the 10.55.x range. Their content is defensive and introductory. They contain no production wording.

### What I did not cover

- I did not re-solve the 56 unchanged items or the FRQ. Their hashes are unchanged, so their earlier Opus full solves carry under P34.
- I did not run `make check` or any mutation sweep, by the #53 light-verification ruling.
- I set no batch status. `reviews/batch/ledger.yaml` is untouched.

## Ledger entry

I appended one round to `reviews/exam-5/ledger.yaml`. It has the four current solves, no findings and all 68 page rows from `build/exam-5/pdf/pages.json`. I copied `build/exam-5/hashes.json` to `reviews/exam-5/hashes-opus-r5.json`.

```yaml
- stage: opus
  reviewer_model: claude-opus-5-5
  date: '2026-12-20'
  exam_hash: 9657ea8c30d561015d7cdad43add799d7e132e1f6ecd8506c19732aa82ef3309
  scores: {'1': 100, '2': 100, '3': 100, '4': 100, '5': 100, '6': 100, '7': 100, '8': 100, '9': 100, overall: 100}
  covered_items:
  - {id: exam-5-q08, hash: e897f4eebf08c8f9404f3d37a78fcd033bdfbf4dd0749fdce42f4dce070bd003, full_solve: true}
  - {id: exam-5-q29, hash: adcc96aa74542e4780ff668fe47829f1518a24e73df3cbf3e90659a9b8f4bac0, full_solve: true}
  - {id: exam-5-q30, hash: d561f095169193a6d96f2b941654044e794fbe50b6dfa92db874d1a2ddde30ba, full_solve: true}
  - {id: exam-5-q32, hash: c8ca32f2dc971d2f597b246ed390267bd5488109ec24016dbdc09fc327780ce1, full_solve: true}
  findings: []
  report: reviews/exam-5/opus-r5.md
  pages: <68 rows from build/exam-5/pdf/pages.json>
```
