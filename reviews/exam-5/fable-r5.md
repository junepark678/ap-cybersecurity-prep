# Practice Exam 5: Fable review, round 5

## Header

| Field | Value |
|---|---|
| Exam | `exam-5` |
| Stage | `fable` |
| Round | 5, changed-item re-review under ruling R16 |
| Reviewer model | `claude-fable-5-2` |
| Date | 2026-12-20 |
| Commit reviewed | `f9dbc023cf5153cc9c83741277c094477c603383` (from `integrate/53-r2`), checked out as `review/fable-r5-5` |
| `exam_hash` | `381479eba573324f724ea1560853c2ebba14b08b50c6ab2d97d4e7593b1101a3` |
| `manifest_hash` | `0667c3880adde0db23bcdb06a3c0866b85389f8dcb0bbf28dae6f78da49e2893` (unchanged since round 1) |
| `frq_hash` | `73d6d47bc6edef66d63e0ae2e1e34a5ae034b5f4112a6fe2ace470e7b5bb94a1` (unchanged since round 1) |
| Issue | #53 (Q03 for batch finding `batch-astra-r3-01`, Q08 for `fable-r4-01`) |
| Scope | `changed`. Items: `exam-5-q03`, `exam-5-q08`. Criteria 1–9 and Overall, with 5, 7 and 9 rescored for the whole exam. Criterion 8: `section-i.pdf` pages 1 and 3, and `explanations.pdf` pages 1–3. No pages removed |

**Result: cleared at this hash.** All nine criteria and Overall are at 100. `fable-r4-01` is closed as `fixed`, and I record no new finding.

I compiled and rendered the exam in the Debian TeX container, and the render check ended with `render check: 0 failure(s)`. On the host, `uv run apcy council next exam-5` named stage `fable`, the two items above, every criterion, the five pages above, no removed pages and one unresolved finding, `fable-r4-01`. That matches the expected scope.

### Order of work

1. Built the bundle with `council bundle exam-5 --stage fable`.
2. Solved Q03 and Q08 from the bundle's `section-i.pdf` pages 1 and 3, viewed as 170 dpi images. I saved the answers and my reasoning in `solve-table.yaml` at 2026-12-19T22:18:30Z (UTC).
3. Only then opened `sealed/`, the two item records, the figure source, the ledger, my round 4 report, `reviews/batch/astra-r3.md`, the fix summary and `opus-r6.md`.
4. Read all of Section I (pages 1–21) and Section II (pages 1–19) from the booklets for criteria 5, 7 and 9.

I read `opus-r6.md` after my solves were saved and took none of its scores. Of `astra-r10.md` I read only its line saying that it carried no open finding.

The FRQ and the other 58 items keep their Fable full solves under P34. I checked each current hash in `build/exam-5/hashes.json` against the Fable rounds in the ledger. Q03 and Q08 were the only items without a Fable full solve at their current hash.

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 3 | `exam-5-q03` | `5c887873db52` | C | C | yes | agree | - |
| 8 | `exam-5-q08` | `20ff102091e6` | B | B | yes | agree | - |

My reasoning, written before I opened the key:

- **Q03 (C).** Traffic is blocked between subnets, so a compromised device reaches only the other devices in its own subnet. Any device could be the start, so the worst case is the largest subnet less the compromised device.
  - Plan 1: 8 − 1 = 7 others. Plan 2: 16 − 1 = 15 others. Plan 1 allows fewer, and C gives the deciding fact.
  - A is Plan 2's best case, not its worst.
  - B counts subnets, and the count does not bound the reach.
  - D is true of the blocking, but 15 peers remain inside the 16-device subnet.
- **Q08 (B).** The detector is in the yard zone, which is closed to everyone, and it alerted at 19:07:10. The window runs 19:07:04 to 19:07:16, so all three clips are in time and the zone and subject decide.
  - The lamp clip is in the yard but shows an animal, so it is no breach.
  - The booth clip shows a person, but in the lot zone.
  - The shed clip shows a person in the closed yard, which is a genuine breach. Switching off panel breakers cuts power and destroys nothing.
  - A fails on the zone, C on the description and D on the subject.

Neither item had a tie or missing information. The FRQ is out of scope for a re-solve because its hash is unchanged.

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

Criterion 9 is scored under light-verification step 4a. I did not run `make check`, and this commit has no published `verified-content` or `verified-guard` status yet. The 100 rests on the orchestrator's full local gate before merge. Everything else behind it I ran myself (see Coverage).

### C1 · Item correctness

- Both saved answers equal the key.
- **Q03.** The explanation's "at most 7 others" and "15 others" are 8 − 1 and 16 − 1. Both plans total 24 (8 + 8 + 8 and 4 + 4 + 16). All four evidence lines are true of the figure.
  - The key holds on either reading of the stem. In the worst case Plan 1 gives 7 and Plan 2 gives 15. Averaged over the 24 possible starting devices, Plan 1 gives 7 and Plan 2 gives 11.
  - The item is `kind: none`. The count is simple, but no recipe in `verify-hooks.md` reads subnet sizes from a figure, so rule 6.2 allows `none`. I recomputed the result by hand.
- **Q08.** The three rows run forward in time. The explanation's window of 19:07:04 through 19:07:16 is six seconds either side of the alert. The key does not depend on whether the boundary is inclusive, because the lamp clip fails on its subject. The item passes `logs.camera-clip`, and I recomputed it by zone, window and action.
- `apcy verify exams/exam-5` reports 21 script-verified and 39 conceptual items.

**Q03 figure against its alt text.** I compared the printed figure on Section I page 1, the SVG source and the `alt` field in `q03.yaml`.

| Fact | Printed figure and SVG text | Alt text |
|---|---|---|
| Two plans, 24 devices each | "Plan 1 / 24 devices" and "Plan 2 / 24 devices" | "Two plans each place 24 devices" |
| Three subnets in each plan | Three boxes in each row | "in three subnets" |
| Plan 1 sizes | 8, 8, 8 | "three subnets of 8 devices each" |
| Plan 2 sizes | 4, 4, 16 | "two subnets of 4 devices each and one subnet of 16 devices" |
| Blocking | Two dashed dividers in each row, and the legend "Traffic blocked between subnets" | "with traffic blocked between subnets" |

The alt text states every fact the figure shows and adds none. A student who has only the alt text can answer the question. The SVG title ("Two Bricklace Workshops subnet plans for 24 devices") and the caption agree with both. The built figure and the alt text in `build/exam-5/package.json` are identical to the source.

### C2 · Framework alignment and calibration

Judged against the clean index certified at `13f1685`. `specs/framework/`, `specs/calibration.yaml`, `specs/scope-boundaries.md` and `specs/exam-format.md` have no diff since that commit.

- **Q03** (3.3.A / 3.3.A.2, skill 2.A, easy, 48 seconds). The EK says a subnet "limits the breach and reduces how many devices are exposed", and the item asks exactly that of two plans. Skill 2.A asks why a measure lowers risk, and each option pairs a plan with a reason. The figure prints device counts, so no address arithmetic is needed. The item uses the framework's own word, subnet, and no working label. The slot keeps its LO, EK, skill, difficulty and planned key.
- **Q08** (2.4.C / 2.4.C.2, skill 3.D, medium, 65 seconds). The tagged EK still removes A and D. The step between B and C is now plain description of what the recorded action does.
- `blueprint conform --complete` passes for Exam 5 alone and for all five exams together.

### C3 · Distractor quality and answer spotting

| Item | Option lengths (characters) | Key | Notes |
|---|---|---|---|
| Q03 | 55, 67, 66, 79 | C | The key is neither the longest nor the shortest option. Each distractor carries one error: A the smallest subnet, B the subnet count, D the walled-off large group. "Plan 2" appears twice and "Plan 1" once, so a student who picks the more frequent plan is led away from the key |
| Q08 | 69, 58, 68, 58 | B | One frame for all four options. The shed and each description appear twice, so no single word marks the key. A fails on the zone, C on the description and D on the subject |

- `judgment: false` and `runner_up: null` fit both stems. Both keys sit at their planned letters.
- The `misconception_tags` match the errors.
- Across the form, the key is the longest option in 7 of 60 items, and neither changed item is among them.
- `keys check --complete` and `lint style` pass.

### C4 · Novelty and leakage

`apcy dupes` covered 385 items and 70 FRQ parts, with 0 failing, 0 waived, 0 reported and 0 leak candidates. I read `build/dupes.md` and `build/leaks.md`. No `avoid.mcq` entry in `specs/calibration.yaml` concerns subnets, segments, cameras or motion detectors.

**Has each old decision gone?**

| Item | Old decision | Decision now | Status |
|---|---|---|---|
| Q03 | `batch-astra-r3-01`: one shared network split in two, one compromised device, and which peers stay exposed. Exam 2 D(ii) asks the same, and both carried the overclaim that same-group peers are protected | Two plans that are already segmented, with equal totals and equal subnet counts. The largest subnet decides the worst case | Gone. No before-and-after state, no named sender and no same-group overclaim remains |
| Q08 | `batch-opus-r1-04`, then `astra-r8-01`: an entry method named from camera evidence, as in Exam 3 Q35 and Q34 | Confirm a breach by zone and subject, then say whether the action cuts power or destroys equipment | Still gone. This round changed wording only |

**New collisions.** I read every item on LOs 3.3.A and 3.3.B in all five exams, and Exam 2 D(ii) and D(iii) with their source rows and scoring rules.

| Pair | Finding |
|---|---|
| Q03 and Exam 2 D(ii) (3.3.B) | D(ii) fixes one sender and asks who receives its flood before and after a split. Counts are optional there. Q03 shares the premise that reach stops at the subnet boundary, which its legend prints. Its decision is a worst case taken over every subnet, and D(ii) never asks for that |
| Q03 and Exam 2 D(iii) (3.3.A) | D(iii) locates an address range and names subnetting. Q03 asks neither |
| Q03 and Exam 1 Q19, Exam 3 Q13 (3.3.A.1) | Both identify a screened subnet. No group sizes |
| Q03 and Exam 2 Q08 (3.3.A.3) | Recognizes a VLAN. No shared decision |
| Q03 and Exam 4 Q04 (3.3.A.1–2) | Supports the label "screened subnet". Containment appears only in the wording of its key |
| Q03 and Exam 1 Q47, Exam 3 Q33, Exam 4 Q32 (3.3.B) | Grouping by requirements, service loss during a flood, and a per-port address cap. None compares group sizes |
| Q08 and Exam 2 Q06, Exam 1 Q18 | Neither neighbour changed since round 4. Q06 orders a staff exit and a visitor entry. Q18 classifies a trash search. My round 4 reading stands |

The same-LO pairs for Q03 each differ in at least two of task shape, evidence kind and direction, as rule 1.4 requires.

**Leakage inside Exam 5.** Q03 states no fact that Q09, Q21 or Q26 asks for. Q26's set prints its own rule that devices on different LANs cannot reach each other. Section II holds no subnet question. Q08 shares no fact with another item.

### C5 · Whole-exam construction

Since my round 4 commit (`86d9fa7`), these Exam 5 files changed: the two item records, the Q03 figure, `README.md` (reading load 6,199 to 6,221 words, time 4,035 to 4,041 seconds, and the exam hash) and `page-proof.md` (one dated note). The blueprint changed only the fingerprint of slot 3. The manifest, layout, FRQ and stimuli did not change.

I recounted the README figures from the 60 item records:

- 60 questions, 16 of them in 5 sets;
- units 6/10/14/14/16 and skill categories 20/22/18;
- difficulty 15 easy, 29 medium and 16 hard;
- keys 15 each, with no run longer than three;
- 4,041 estimated seconds, which is within the 4,400 limit and leaves 759 seconds of the 80 minutes;
- 6,221 words of reading, inside the 5,500–7,000 band.

`tests/test_exam_readme.py exam-5` reproduces every README count line. `blueprint conform --complete` and `keys check --complete` pass for Exam 5 alone and for all five exams together, which covers the reading-load mean and the key-grid rule. The directions on Section I page 1 and Section II page 1 still state 60 questions in 80 minutes and one question in 50 minutes. The FRQ is unchanged and matches its plan. The README still writes the R6 values as assumptions. The page-proof note agrees with what I saw: Q04 now starts explanations page 2 and Q07 starts page 3.

### C6 · FRQ and scoring guidelines

The FRQ hash is unchanged, so my round 1 full solve and score stand. I reread Section II for leakage in both directions and found none. `apcy frq check exams/exam-5/frq.yaml` passes with 2 script-verified and 12 judgment-only criteria, and `apcy frq gate` passes.

### C7 · Diversity inside the exam

I reread the whole exam and regrouped it around the two changed items.

- Q03 is the only item that compares group sizes, and the only one on 3.3.A.
- Q03, Q09 and Q26 all concern how far a compromise travels. I checked the three with care and do not deduct.
  - Q03 counts worst-case reach from subnet sizes.
  - Q09 holds likelihood fixed and rates the harm of opening a path to a critical segment.
  - Q26 reads a link log to find which device shared a LAN with the tablet at one moment.
  - No one of them can be answered from another's rule. See observation 1.
- Q08 is still the only item that describes what a 2.2.B action does. Q01 (a duplicate card) and Q02 (a detection method) are the nearest, and neither shares its decision.
- The numeric items (Q33, Q44, Q54, Q55 and now Q03) each use a different operation: an annual total, a time gap, a remaining count, a budget comparison and a largest group.
- The key string is unchanged from round 4. The run of A at Q29–Q31 still covers three unrelated tasks.

I found no repeated decision, formulaic stem or interchangeable option set.

### C8 · Presentation (changed pages)

I compared all 68 rows of `build/exam-5/pdf/pages.json` with my round 4 inventory. Only the five scoped pages differ, and none was added or removed. All 68 hashes equal the Astra round 10 and Opus round 6 inventories, so this render reproduces theirs exactly.

| Document | Page | Resolution | Inspection |
|---|---|---|---|
| `section-i.pdf` | 1 | 170 dpi | Directions, Q01, Q02 and Q03 are complete. The Q03 figure shows both rows whole, with every label inside its box, both dividers in each row and the legend beneath. The stem and four options clear the footer |
| `section-i.pdf` | 3 | 170 dpi | Q07, Q08 and Q09 are complete. Q08's three log rows fit on one line each. Q09's figure and options clear the footer |
| `explanations.pdf` | 1 | 150 dpi | Q01 to Q03 show the answer, the paragraph and evidence lines A to D. Q03's text matches the record |
| `explanations.pdf` | 2 | 150 dpi | Q04 to Q06 are complete. No entry is split across pages |
| `explanations.pdf` | 3 | 150 dpi | Q07 to Q10 are complete. Q08's text matches the record and holds neither old label |

Nothing is clipped. Headers, footers and page numbers are intact. The explanation text speaks to the student and holds no production note. The answer-key pages are unchanged, because no key letter moved.

### C9 · Other findings

- The `exams/exam-5/README.md` commands ran clean, apart from `make setup && make check` (step 4a). I ran `make setup` alone.
- `apcy guard` passes on a clean `git archive` export of the commit.
- `registry check`, `lint safety` and `lint style` pass. The only style warnings are on the `fx-verify` fixture.
- Both items stay introductory and defensive: a diagram of device counts and an inert camera log, with interpretation tasks. Q03 prints no address, and Q08's host name is fictional.
- The requested suites pass: 268 tests across `test_exam_5_access`, `test_exam_5_distinct`, `test_exam_5_evidence`, `test_verify_access` and `test_verify_runner`, and 127 across `test_exam_plans`, `test_blueprint_freeze` and `test_exam_readme`.
- The `logs.camera-clip` hook, its fixture, its tests and `docs/drafting/verify-hooks.md` now print the two descriptions in place of the two labels. The test also asserts that neither label appears in any Q08 option.

## Findings

### Earlier findings

| Id | Criterion | Earlier status | Status now | Reason |
|---|---|---|---|---|
| `fable-r1-01` | 8 | fixed (round 2) | fixed | Does not reopen. The changed pages introduce no break problem |
| `fable-r4-01` | 2 | open, minor, −1 | **fixed** | See below |

**`fable-r4-01` · Q08 presented a working label as the name of an attack.** The drafter adopted the candidate fix, and I reviewed the result as a change in its own right.

- The stem now ends "what does it show?" where it read "what attack does it show?".
- Options B and D end "shows power being cut". Options A and C end "shows equipment being destroyed".
- The explanation says "Switching off breakers cuts the power but leaves the equipment intact. Smashing the ticket machine destroys equipment". Evidence lines B and C describe the action in the same way.
- Neither "power disruption" nor "physical destruction" remains anywhere under `exams/` or in `blueprints/README.md`. I checked `q08.yaml`, Section I page 3 and explanations page 3.
- The unit 2 `open_points` note with ids `["2"]` asks a question to "use the framework's own name for the idea or describe it". Q08 now describes it.
- The key, the zone and window check, the LO, the EK, the skill and the difficulty are unchanged. The reworded options are parallel and bring no new cue (see C3).

No dispute entry exists for this finding, and none was needed. It takes off nothing now.

### New findings

None.

### Observations without deduction

1. **Q03 and Q09 now share a fingerprint triple.** Both are compare / diagram-element / consequence, both print a two-row layout figure, and they sit on pages 1 and 3. Rule 1.4 applies only to items on one LO, and these are on 3.3.A and 3.1.C. The decisions also differ, as C7 explains. If either item is revised again, a different task shape or exhibit for one of them would widen the gap.
2. **Q03's verification kind.** The answer is a count, yet the item is `kind: none` because no recipe reads a figure of subnet sizes. That is within rule 6.2. A small `figures` recipe that takes the sizes from the alt text would let `apcy verify` guard the key against a later edit to the figure.
3. **Study material still defines both labels.** `study/glossary.md` and `study/guides/unit-2.md` list "power disruption" and "physical destruction" as key terms. The guide states that they are our own phrases. This is outside the exam and outside my scope.
4. **Exam 1 Q22 and Exam 5 Q39 (3.1.A.2).** Neither item changed since round 4, so my round 4 observation stands unchanged. I leave it to the batch round.

## Coverage

**Read in full at this build:**

| Document | Pages | How |
|---|---|---|
| `section-i.pdf` | 1–21 | Text of every page for C5 and C7. Pages 1 and 3 also as 170 dpi images, solved before any key was open |
| `section-ii.pdf` | 1–19 | Text of every page, for C5, C7 and leakage |
| `explanations.pdf` | 1–3 | 150 dpi images |

**Records and specs read:**

- the two item records, the Q03 figure source and the Exam 5 diff since `86d9fa7`;
- the diffs of `blueprints/exam-5.yaml`, `blueprints/README.md`, `docs/drafting/README.md`, `docs/drafting/verify-hooks.md`, `tools/apcy/verify/hooks/access.py`, the fixture and the three changed test files;
- `specs/framework/unit-3.yaml` (3.3.A, 3.3.B and the open points), `skills.yaml` (2.A) and the avoid list in `specs/calibration.yaml`;
- `docs/drafting/review-brief.md`, the novelty rules and rules 6.2 to 6.6 and 6.8 in `content-rules.md`, and the recipe tables in `verify-hooks.md`;
- every item on LOs 3.3.A and 3.3.B in Exams 1–5, and Exam 2 FRQ D(ii) with its source rows;
- `reviews/batch/astra-r3.md` (finding `batch-astra-r3-01`), `build/dupes.md` and `build/leaks.md`;
- the ledger, `fable-r4.md`, `opus-r6.md` through its C4 section, and the fix summary.

**Gates run on the host at this commit:**

| Command | Result |
|---|---|
| `apcy validate`, for each of the five exams | ok |
| `apcy verify`, for each of the five exams | ok. Script-verified counts 21, 14, 15, 11 and 21. Exam 5: Q08 script-verified, Q03 conceptual |
| `apcy dupes` | 0 failing, 0 waived, 0 reported, 0 leak candidates |
| `apcy keys check --complete` | ok for each exam and for all five together |
| `apcy blueprint conform --complete` | ok for each exam and for all five together |
| `apcy blueprint check` | ok, 5 blueprints |
| `apcy compile` and `--check`, for each of the five exams | ok. The host compile of Exam 5 reproduced the container's `hashes.json` byte for byte |
| `tests/test_exam_readme.py exam-N`, for N = 1 to 5 | exit 0. The Exam 5 output lines appear verbatim in its README |
| `pytest` on `test_exam_5_access`, `test_exam_5_distinct`, `test_exam_5_evidence`, `test_verify_access` and `test_verify_runner` | 268 passed |
| `pytest` on `test_exam_plans`, `test_blueprint_freeze` and `test_exam_readme` | 127 passed |
| `apcy frq check exams/exam-5/frq.yaml` and `apcy frq gate` | pass |
| `apcy registry check`, `apcy lint safety`, `apcy lint style` | pass |
| `apcy guard` | passes on a clean export of `f9dbc02` |
| `make setup` | `uv sync --locked` ran clean |
| `make check` | not run (step 4a). No status is published on `f9dbc02` yet; the orchestrator runs the full local gate before merge |

**Not read:** the course PDF, scratchpad discovery files, `bluebook-refs/` and `clones/`. For `audits/`, see the room note.

**Room note.** After my solves were saved, I searched the repository for leftover uses of the two labels and did not exclude `audits/`. The search printed one line of `audits/wall/framework-O-r4.md`. That line says the example labels in the unit notes do not occur in the framework's wording. The certified unit 2 note already says the same of "power disruption", and I had relied on that note in round 4. I did not open the file, and every later search stayed outside `audits/`. The line changed no solve, score or status in this report. I report it so the orchestrator can judge it.

**Limitations:**

- I did not re-solve the FRQ or the 58 unchanged items. Their hashes equal those of my earlier full solves.
- I did not view the 63 unchanged pages again as images. Their hashes equal pages I inspected in earlier rounds.
- I did not run `make check`, the root README's pilot render and release commands, or any mutation sweep.
- The PDFs carry no embedded alt text. I checked the alt text in the item record and in `build/exam-5/package.json`.
- The formal status of `batch-astra-r3-01` belongs to the Astra batch round. I left `reviews/batch/ledger.yaml` alone.

## Ledger entry

Appended to `reviews/exam-5/ledger.yaml`:

- stage `fable`, reviewer `claude-fable-5-2`, date 2026-12-20, `exam_hash` `381479eba573…`;
- scores 100 for criteria 1–9 and 100 Overall;
- `covered_items`: `exam-5-q03` and `exam-5-q08` at their current hashes, each with `full_solve: true`;
- one finding, `fable-r4-01`, `fixed`, item `exam-5-q08`, criterion `"2"`;
- report `reviews/exam-5/fable-r5.md`;
- the 68 `pages` rows from `build/exam-5/pdf/pages.json`.

The hashes file is `reviews/exam-5/hashes-fable-r5.json`, a copy of `build/exam-5/hashes.json`.
