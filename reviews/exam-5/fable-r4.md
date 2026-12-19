# Practice Exam 5: Fable review, round 4

## Header

| Field | Value |
|---|---|
| Exam | `exam-5` |
| Stage | `fable` |
| Round | 4, changed-item re-review under ruling R16 |
| Reviewer model | `claude-fable-5-2` |
| Date | 2026-12-20 |
| Commit reviewed | `86d9fa7612e5725410d62a917d5976c8a782cd7e` (from `review/opus-r5-5`), checked out as `review/fable-r4-5` |
| `exam_hash` | `9657ea8c30d561015d7cdad43add799d7e132e1f6ecd8506c19732aa82ef3309` |
| `manifest_hash` | `0667c3880adde0db23bcdb06a3c0866b85389f8dcb0bbf28dae6f78da49e2893` (unchanged since round 1) |
| `frq_hash` | `73d6d47bc6edef66d63e0ae2e1e34a5ae034b5f4112a6fe2ace470e7b5bb94a1` (unchanged since round 1) |
| Issue | #53 (batch findings `batch-opus-r1-01`, `-03`, `-04` and `-06`, then the Astra round 8 fixes) |
| Scope | `changed`. Items: `exam-5-q08`, `exam-5-q29`, `exam-5-q30`, `exam-5-q32`. Criteria 1–9 and Overall, with 5, 7 and 9 rescored for the whole exam. Criterion 8: `section-i.pdf` pages 3, 4, 5, 6, 11 and 12, and `explanations.pdf` pages 3 and 9. No pages removed |

**Result: not cleared.** Eight criteria are at 100. Criterion 2 is at 99 for one minor finding on Q08, so Overall is 99.

I compiled and rendered the exam in the Debian TeX container, and the render check ended with `render check: 0 failure(s)`. On the host, `uv run apcy council next exam-5` named stage `fable`, the four items above, every criterion, the eight pages above and no unresolved findings. That matches the expected scope.

### Order of work

1. Built the bundle with `council bundle exam-5 --stage fable`.
2. Solved Q08, Q29, Q30 and Q32 from the bundle's `section-i.pdf` pages 3, 11 and 12, viewed as 150 dpi images. I saved the answers and my reasoning in `solve-table.yaml` at 2026-12-19T21:47:22Z (UTC).
3. Read all of Section I (pages 1–21) and Section II (pages 1–19) from the booklets.
4. Only then opened `sealed/`, the four item records, the ledger, `fable-r3.md`, `reviews/batch/opus-r1.md`, the fix brief, `astra-r9.md` and `opus-r5.md`.

I read `astra-r9.md` and `opus-r5.md` after my solves were saved and took none of their scores.

The FRQ and the other 56 items keep their Fable full solves under P34. I checked each current hash in `build/exam-5/hashes.json` against the Fable rounds in the ledger. The four scoped items were the only ones without a Fable full solve.

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 8 | `exam-5-q08` | `e897f4eebf08` | B | B | yes | flawed | `fable-r4-01` |
| 29 | `exam-5-q29` | `adcc96aa7454` | A | A | yes | agree | - |
| 30 | `exam-5-q30` | `d561f0951691` | A | A | yes | agree | - |
| 32 | `exam-5-q32` | `c8ca32f2dc97` | C | C | yes | agree | - |

My reasoning, written before I opened the key:

- **Q08 (B).** The detector is in the yard zone, which is closed to everyone, and it alerted at 19:07:10. All three clips fall inside the six-second window (:04, :08 and :14), so the zone and the subject decide.
  - The lamp clip is in the yard but shows an animal, so it is no breach.
  - The booth clip shows a person, but in the lot zone. The stem never closes the lot, and it is not the detector's zone.
  - The shed clip shows a person in the closed yard, which is a genuine breach. Switching off panel breakers cuts power and breaks nothing.
  - A fails on the zone, C on the attack and D on both the subject and the attack.
- **Q29 (A).** Q8's 1,030-byte cookie is over the 1,024-byte limit and the gateway forwarded it, so the request suggests a buffer overflow attempt. Row 2 has the same status and reply size as the ordinary request Q9. A normal reply proves neither failure nor success. B and C each claim an outcome the log does not show. D names script injection, but the evidence is a length.
- **Q30 (A).** Rule 6 denies outbound TCP 443 from .20–.30. That lies wholly inside rule 3, which denies outbound TCP 443 from .18–.37, so rule 6 never decides.
  - Rule 5 keeps .58–.67 after rule 4.
  - Rule 7 is port 8443 and rule 4 is port 443.
  - Rule 4 is inbound and rule 2 is outbound.
  - Rule 1 is UDP, and the rule 2 and rule 3 ranges do not overlap. Rule 6 is the only fully covered rule.
- **Q32 (C).** The AI's premise is true: guesses against a copy never reach the service. Its conclusion is too broad, because a recovered password is then used at the service and that sign-in is logged. The 09:18 success comes eight minutes after the copy, so it could be such a use.
  - A calls the sign-in itself a guess against the copy, which happens away from the service.
  - B is false, and the complete log holds no failures.
  - D overclaims, because the account holder would produce the same row.

No item had a tie or missing information. The FRQ is out of scope for a re-solve because its hash is unchanged.

## Scores

| Criterion | Score | Lowered by |
|---|---|---|
| 1 Item correctness | 100 | - |
| 2 Framework alignment and calibration | 99 | `fable-r4-01` (−1) |
| 3 Distractor quality and answer spotting | 100 | - |
| 4 Novelty and leakage | 100 | - |
| 5 Whole-exam construction | 100 | - |
| 6 FRQ and scoring guidelines | 100 | - |
| 7 Diversity inside the exam | 100 | - |
| 8 Presentation | 100 | - |
| 9 Other findings | 100 | - |
| **Overall** | **99** | Lowest of 1 to 9 |

Criterion 9 is scored under light-verification step 4a. I did not run `make check`, and this commit has no published `verified-content` or `verified-guard` status yet. The 100 rests on the orchestrator's full local gate before merge. Everything else behind it I ran myself (see Coverage).

### C1 · Item correctness

- My four saved answers equal the key.
- Each exhibit agrees with itself.
  - Q08: the three rows run forward in time, and the explanation's window of 19:07:04 through 19:07:16 is six seconds either side of the alert. The key does not depend on whether the boundary is inclusive, because the lamp clip fails on its subject.
  - Q29: rows 1 and 2 share id Q8 and a timestamp. Row 3 shows an ordinary request with the same status and reply size.
  - Q30: all seven rows match the certified `firewall_network` grammar, with `Inbound` or `Outbound` in every row.
  - Q32: both rows fall inside the stated 09:10–09:30 window and follow the 09:10 copy.
- The explanations and all 16 evidence lines are true of the printed text. Q29's explanation claims only the logged status and reply size. Q32's evidence A no longer rules out an ordinary sign-in.
- `apcy verify exams/exam-5` reports 21 script-verified and 39 conceptual items. Q08 (`logs.camera-clip`) and Q30 (`firewall.overlapping-rules`) pass their hooks, and I recomputed both by hand. Q29 and Q32 are `kind: none`, which is right: each asks how strong a claim the evidence supports, and no recipe decides that.

### C2 · Framework alignment and calibration

Judged against the clean index certified at `13f1685`. `specs/framework/` and `specs/calibration.yaml` have no diff since that commit.

- **Q08** (2.4.C / 2.4.C.2, skill 3.D). The key depends on the tagged EK: pairing a motion detector with cameras to verify a breach removes A and D. The step between B and C rests on 2.2.B.3 and 2.2.B.5, which are in the index and `taught`. Rule 2.2 keeps them off the tag list. The item breaks the unit 2 terminology note, recorded as `fable-r4-01` below.
- **Q29** (5.6.E / 5.6.E.3, 3.D). An oversized cookie as a buffer overflow signal is the tagged EK. The item uses the framework's own terms, buffer overflow and cross-site scripting.
- **Q30** (3.4.B / 3.4.B.1–2, 2.C). First match decides, applied to a whole range.
- **Q32** (4.4.D / 4.4.D.5, 3.D, `output-review`). The item describes guessing "away from the service" in plain words and does not rest on a label.
- The three `hard` items need several steps or a fine distinction, and Q08's `medium` at 65 seconds fits a three-row filter and one classification.
- `blueprint conform --complete` passes for Exam 5 alone and for all five exams together.

### C3 · Distractor quality and answer spotting

| Item | Option lengths (characters) | Key | Notes |
|---|---|---|---|
| Q08 | 59–64 | B | Each distractor fails one test: A the zone, C the attack, D the subject. The shed and each attack appear twice, so no single word marks the key |
| Q29 | 87–97 | A | The key is the shortest option. "Suggests" is in A, B and D. A student who drops the two outcome claims still needs the attack class to choose between A and D |
| Q30 | 49 each | A | Each distractor is a real overlap that fails on one field: range end, port or direction |
| Q32 | 66–70 | C | "Could" is in A and C, and the 09:18 sign-in is in A, C and D |

- `judgment: false` and `runner_up: null` fit all four stems. The keys sit at their planned letters.
- The `misconception_tags` match the errors.
- `keys check --complete` and `lint style` pass.

### C4 · Novelty and leakage

`apcy dupes` covered 385 items and 70 FRQ parts, with 0 failing, 0 waived, 0 reported and 0 leak candidates. I read `build/dupes.md` and `build/leaks.md`. No changed fingerprint matches an `avoid.mcq` entry. The nearest are Q04 (an access-restoring rule swap) for Q30 and Q12 (what login records are for) for Q32, and both differ in shape, evidence and direction.

**Has each old decision gone?**

| Item | Old decision (`reviews/batch/opus-r1.md`) | Decision now | Status |
|---|---|---|---|
| Q08 | `batch-opus-r1-04`: piggybacking against tailgating from camera counts and badge approvals, as in Exam 3 Q35. The batch round 2 version then repeated Exam 3 Q34's dumpster diving against shoulder surfing (`astra-r8-01`) | Confirm a breach by zone and subject, then tell cutting power from destroying equipment | Gone. No entry method and no 2.2.A attack remains |
| Q29 | `batch-opus-r1-01`: find the request whose length is over the limit, as in Exam 1 Q04 | The oversized request is given. A, B and C all accept the overflow suspicion, and the key turns on what a normal reply and forwarding can show | Gone. The length check now removes only D |
| Q30 | `batch-opus-r1-06`: a host deny under an earlier, broader allow, as in Exam 1 FRQ D(i) | A deny range wholly inside an earlier, wider deny. Removing it changes no outcome | Gone as the finding defines it. See the note below |
| Q32 | `batch-opus-r1-03`: an event before the copy ruled out by its time, as in Exam 4 Q53 | Every logged event follows the copy. The key turns on "could" against "shows" | Gone |

Note on Q30. The stem is unchanged, and the student still finds a rule that an earlier rule covers completely. That is the core of 3.4.B.2, and the batch finding did not object to it. What it objected to was a deny defeated by an allow, and that pattern now appears only in distractor B, where the cover is partial. Exam 1 D(i) traces one packet to a verdict. Q30 makes a claim about every packet of a rule. I judge these to be different decisions.

**New collisions.** I read every item on LOs 2.4.C, 2.2.A, 2.2.B, 5.6.E, 3.4.B and 4.4.D in all five exams.

| Pair | Finding |
|---|---|
| Q08 and Exam 2 Q06 (both 2.4.C.2, 3.D) | Both check a motion alert against camera footage, which is the EK itself. Q06 orders a staff exit and a visitor entry to decide whether an escort was present. Q08 filters clips by zone and subject and then names the attack. The decisions differ, and so do task shape, evidence kind and direction |
| Q08 and Exam 1 Q18 (2.2.A.5) | Q18 classifies a trash search as dumpster diving. No shared attack and no detection step |
| Q08 and Exam 1 Q49, Exam 4 Q33 (2.2.B.3) | Q49 traces a power cut to the services lost. Q33 ranks power threats by risk. Neither asks whether an action cuts power or destroys equipment |
| Q29 and Exam 1 Q04 (5.6.E.3) | Q04 asks which request is over the limit. Q29 never asks that |
| Q30 and Exam 2 Q54, Exam 1 Q33, Exam 3 Q15 (3.4.B) | Q54 turns on a protocol mismatch, and Q33 and Q15 are single-packet verdicts. None asks for a redundant rule |
| Q32 and Exam 4 Q53, Exam 4 FRQ B(ii) (4.4.D) | Q53's date exclusion has no counterpart now. B(ii)'s point, that guessing against a copy leaves the log quiet, is the premise the AI states correctly in Q32. It removes A and B and leaves the "could" against "shows" step |

**Leakage inside Exam 5.** Q08 shares no fact with another item. Q29 names no query marker, so it gives nothing to FRQ A. Q30 does not show a missing allow, so it gives nothing to FRQ C(i). Q32 names no attack kind, salt or reset rule, so it gives nothing to FRQ B.

### C5 · Whole-exam construction

Since my round 3 commit (`59e73dd`), these Exam 5 files changed: the four item records, `README.md` (reading load 6,251 to 6,199 words, time 4,065 to 4,035 seconds, and the exam hash) and `page-proof.md` (two dated notes). The blueprint changed only the `concept` of slots 8, 29 and 30. The manifest, layout, FRQ and stimuli did not change.

I recounted the README figures from the 60 item records:

- 60 questions, 16 of them in 5 sets;
- units 6/10/14/14/16 and skill categories 20/22/18;
- difficulty 15 easy, 29 medium and 16 hard;
- keys 15 each;
- 4,035 estimated seconds, which is within the 4,400 limit and leaves 765 seconds of the 80 minutes.

`tests/test_exam_readme.py exam-5` reproduces every README count line. `blueprint conform --complete` and `keys check --complete` pass for Exam 5 alone and for all five exams together, which covers the reading-load band and the 40-place key-grid rule. The directions on Section I page 1 and Section II page 1 still state 60 questions in 80 minutes and one question in 50 minutes. The FRQ is unchanged and matches its plan. The README still writes the R6 values as assumptions.

### C6 · FRQ and scoring guidelines

The FRQ hash is unchanged, so my round 1 full solve and score stand. I reread Section II for leakage in both directions and found none. `apcy frq check exams/exam-5/frq.yaml` passes with 2 script-verified and 12 judgment-only criteria, and `apcy frq gate` passes.

### C7 · Diversity inside the exam

I reread the whole exam and regrouped it around the four changed items.

- Q08 is the only item that classifies a 2.2.B attack. Q01 (a duplicate card) and Q02 (a detection method) are the nearest, and neither shares its decision.
- Q30 is the only rule-redundancy item. Q11 (a default allow) and Q50 (choosing port and protocol for two allows) differ.
- Q29 and Q32 now both reward the cautious reading of a log. I checked this pair with care and do not deduct. The LOs, the evidence and the knowledge each needs differ: a normal reply read as a failed attack in Q29, and an offline guess read as a sign-in in Q32. Neither item can be answered from the other's rule. See observation 2.
- The four AI-output items (Q18, Q27, Q32 and Q58) still differ in LO and option form.
- The key string is unchanged. The run of A at Q29–Q31 covers an incident claim, a rule table and a digest count, so it does not follow content.

I found no repeated decision, formulaic stem or interchangeable option set.

### C8 · Presentation (changed pages)

I compared all 68 rows of `build/exam-5/pdf/pages.json` with my round 3 inventory. Only the eight scoped pages differ, and none was added or removed. All 68 hashes equal the Opus round 5 inventory, so this render reproduces that one exactly. I inspected the eight pages at 150 dpi.

| Document | Page | Inspection |
|---|---|---|
| `section-i.pdf` | 3 | Q07, Q08 and Q09 are complete. Q08's three log rows fit on one line each. Q09's figure, both layouts and four options clear the footer |
| `section-i.pdf` | 4 | Q10 and Q11 are complete. The terminal columns align. The lower part of the page is blank because Q12's figure starts page 5 |
| `section-i.pdf` | 5 | Q12's figure, caption line and options are whole. Q13's wrapped log rows carry their arrows |
| `section-i.pdf` | 6 | Q14's table wraps cleanly in every cell. Q15 is complete |
| `section-i.pdf` | 11 | Q29's log, Q30's seven-row table and Q31 are complete. Both endpoints of each range are legible |
| `section-i.pdf` | 12 | Q32 keeps its lead-in, two-row log, AI assessment, stem and four options together. Q33 and Q34 follow |
| `explanations.pdf` | 3 | Q08 to Q10 show the answer, the paragraph and evidence lines A to D |
| `explanations.pdf` | 9 | Q29 to Q32 are complete and match the records |

Nothing is clipped. Headers, footers and page numbers are intact. The explanation text speaks to the student and holds no production note. The answer-key pages are unchanged, because no key letter moved.

### C9 · Other findings

- The `exams/exam-5/README.md` commands ran clean, apart from `make setup && make check` (step 4a). I ran `make setup` alone.
- `apcy guard` passes on a clean `git archive` export of the commit.
- `registry check`, `lint safety` and `lint style` pass. The only style warnings are on the `fx-verify` fixture.
- The four items stay introductory and defensive: inert logs and a rule table, with interpretation tasks.
- The requested suites pass: 488 tests across `test_exam_plans`, `test_blueprint_freeze`, the four `test_exam_5_*` files, `test_verify_access`, `test_verify_network_decisions` and `test_verify_runner`.

## Findings

### Earlier findings

`fable-r1-01`, my only earlier finding, was closed as `fixed` in round 2 and does not reopen. Page 12 keeps Q32 to Q34 whole, and the changed pages introduce no break problem.

### fable-r4-01 · Q08 presents a working label as the name of an attack

| Field | Value |
|---|---|
| Criterion | 2 |
| Severity | Minor, −1 |
| Location | `exams/exam-5/items/q08.yaml`: options B and D, `option_evidence` B and C, and the explanation. Printed on `section-i.pdf` page 3 and `explanations.pdf` page 3 |
| Rule | 2.10, and the unit 2 `open_points` entry with ids `["2"]` in `specs/framework/unit-2.yaml` |
| Status | open |

**Finding.** The stem ends "what attack does it show?", and options B and D answer "shows power disruption". The explanation then says "tampering with breakers to cut electricity is power disruption", and evidence lines B and C repeat "is power disruption".

The certified index says this about the unit 2 `terms` lists: "Some are our own descriptive labels, not wording the framework uses (for example power disruption, unlikely exploitation, control selection). A question must not present a label of that kind as vocabulary the framework teaches; use the framework's own name for the idea or describe it."

Q08 uses that exact label as the answer to a naming question, opposite "physical destruction", and the explanation teaches it three times as what the action "is". A student takes away "power disruption" as a category name the course teaches. The index says the framework does not use it.

**Why it is minor.** The key is not at risk. The phrase is plain English, and a student can tell cutting power from destroying equipment without having met it as a term. Only the labelling is wrong.

**What I opened.**

- `q08.yaml`, and the two rendered pages.
- `specs/framework/unit-2.yaml` lines 356–357 (2.2.B.3, where the phrase is a `terms` entry) and line 581 (the note). The note is present at the certified commit `13f1685`.
- Every other use of the phrase. Q08 is the only item in the five exams that prints it. Exam 1 Q49 and Exam 4 Q33 test the same EK by describing the action. `study/guides/unit-2.md` uses the phrase only with a statement that it is "outside the framework's formal vocabulary".
- `astra-r9.md` and `opus-r5.md`. Neither mentions the note. `opus-r5.md` states that no `open_points` entry conflicts, which holds for LO 2.2.B but not for the unit-level entry.

**Candidate fix.** Describe what each action does instead of naming it. For example, change the stem's last clause to "and what does the intruder's action do?", with options ending "and shows power being cut" and "and shows equipment being destroyed", and an explanation that says switching off breakers cuts power to the devices on that panel without damaging them. The `logs.camera-clip` closed-zone form and its entry in `docs/drafting/verify-hooks.md` print the same label, so they would change with the item. This is a candidate only and would need its own review.

### Observations without deduction

1. **Exam 1 Q22 and Exam 5 Q39 (3.1.A.2), for the batch round.** Q39 is unchanged, so this is outside my item scope. Exam 1 Q22 now keys on "the frames fill the switch's address table, so it broadcasts frames, which reach the laptop's port too". Q39 states the flooding in its stem and asks whether the listener's chance of capture rises and what a captured report reveals. A student who has worked Q22 knows the chance rises, which removes A and C in Q39. The step between B and D, data in transit against data on disk, belongs to Q39 alone. The fingerprints differ in task shape and direction. I record no Exam 5 deduction.
2. **Q29 and Q32 share a form of key.** Both keys are the cautious claim, and both items carry a distractor that says "shows". They sit three questions apart. The decisions differ, as C7 explains. If either item is revised again, varying the wording of the overclaiming distractor would lower the chance that a student learns to avoid "shows".
3. **Q29's log format.** Row 2 (`web: id=Q8 status=200 reply=5120`) and row 3 (`web: id=Q9 cookie=310 total=1290 status=200 reply=5120`) come from the same process with different field sets. The rows do not contradict each other and the key does not depend on it, so no rule is broken. A fourth row, or the same fields on both `web` rows, would read more like one program's output.
4. **Q30 and the batch finding.** The pattern the finding named is gone. The general operation, finding a rule that an earlier rule covers, remains and is core to 3.4.B.2. I leave the formal status of `batch-opus-r1-06` to the batch round.

## Coverage

**Read in full at this build:**

| Document | Pages | How |
|---|---|---|
| `section-i.pdf` | 1–21 | Text of every page for C5 and C7. Pages 3, 4, 5, 6, 11 and 12 also as 150 dpi images. Pages 3, 11 and 12 were solved before any key was open |
| `section-ii.pdf` | 1–19 | Text of every page, for C5, C7 and leakage |
| `explanations.pdf` | 3 and 9 | 150 dpi images |

**Records and specs read:**

- the four item records and their diff since `59e73dd`;
- the Exam 5 `README.md` and `page-proof.md` diffs, and the blueprint diff for slots 8, 29 and 30;
- `specs/framework/unit-2.yaml` (2.2.B, 2.4.C and the open points), `unit-3.yaml` (3.4.B), `unit-4.yaml` (4.4.D.5), `unit-5.yaml` (5.6.E.3 and the open points), `skills.yaml` (3.D) and `specs/calibration.yaml` (formats and the avoid list);
- `docs/drafting/content-rules.md`, `docs/clean-room/wall-log.md` and the `logs.camera-clip` section of `docs/drafting/verify-hooks.md`;
- every item on LOs 2.2.A, 2.2.B, 2.4.C, 3.4.B, 4.4.D and 5.6.E in Exams 1–5, plus Exam 1 Q22 and Exam 5 Q39;
- `reviews/batch/opus-r1.md` (findings 01, 03, 04 and 06), `build/dupes.md` and `build/leaks.md`;
- the ledger, `fable-r3.md`, `astra-r9.md`, `opus-r5.md` and the Astra round 8 fix brief;
- the diff of `tools/apcy/verify/hooks/access.py` for the closed-zone form.

**Gates run on the host at this commit:**

| Command | Result |
|---|---|
| `apcy validate`, for each of the five exams | ok |
| `apcy verify`, for each of the five exams | ok. Script-verified counts 21, 14, 15, 11 and 21. Exam 5: Q08 and Q30 script-verified, Q29 and Q32 conceptual |
| `apcy dupes` | 0 failing, 0 waived, 0 reported, 0 leak candidates |
| `apcy keys check --complete` | ok for each exam and for all five together |
| `apcy blueprint conform --complete` | ok for each exam and for all five together |
| `apcy blueprint check` | ok, 5 blueprints |
| `apcy compile` and `--check`, for each of the five exams | ok |
| `tests/test_exam_readme.py exam-N`, for N = 1 to 5 | exit 0. All 16 Exam 5 output lines appear verbatim in its README |
| `pytest tests/test_exam_readme.py` | 7 passed |
| `pytest` on `test_exam_plans`, `test_blueprint_freeze`, `test_exam_5_access`, `test_exam_5_distinct`, `test_exam_5_evidence`, `test_exam_5_monitoring`, `test_verify_access`, `test_verify_network_decisions` and `test_verify_runner` | 488 passed |
| `apcy frq check exams/exam-5/frq.yaml` and `apcy frq gate` | pass |
| `apcy registry check`, `apcy lint safety`, `apcy lint style` | pass |
| `apcy guard` | passes on a clean export of `86d9fa7` |
| `make setup` | `uv sync --locked` ran clean |
| `make check` | not run (step 4a). No status is published on `86d9fa7` yet; the orchestrator runs the full local gate before merge |

**Not read:** the course PDF, scratchpad discovery files, `bluebook-refs/`, `clones/` and `audits/`.

**Limitations:**

- I did not re-solve the FRQ or the 56 unchanged items. Their hashes equal those of my earlier full solves.
- I did not view the 60 unchanged pages again as images. Their hashes equal pages I inspected in earlier rounds.
- I did not run `make check`, the root README's pilot render and release commands, or any mutation sweep.
- I cannot say what the framework's own name for the 2.2.B.3 idea is, because the index gives only a paraphrase. The candidate fix therefore describes the action and names nothing.
- The formal statuses of the batch findings belong to the batch round. I left `reviews/batch/ledger.yaml` alone.

## Ledger entry

Appended to `reviews/exam-5/ledger.yaml`:

- stage `fable`, reviewer `claude-fable-5-2`, date 2026-12-20, `exam_hash` `9657ea8c30d5…`;
- scores 100 for criteria 1 and 3–9, 99 for criterion 2 and 99 Overall;
- `covered_items`: `exam-5-q08`, `exam-5-q29`, `exam-5-q30` and `exam-5-q32` at their current hashes, each with `full_solve: true`;
- one finding, `fable-r4-01`, `open`, item `exam-5-q08`, criterion `"2"`;
- report `reviews/exam-5/fable-r4.md`;
- the 68 `pages` rows from `build/exam-5/pdf/pages.json`.

The hashes file is `reviews/exam-5/hashes-fable-r4.json`, a copy of `build/exam-5/hashes.json`.
