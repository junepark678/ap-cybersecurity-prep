# Exam 5 · Opus council review, round 6

## Header

| Field | Value |
|---|---|
| Exam | `exam-5` |
| Stage | `opus` |
| Round | 6 (`opus-r6`), changed-item re-review under ruling R16 |
| Reviewer model | `claude-opus-5-5` |
| Date | 2026-12-20 |
| `exam_hash` | `381479eba573324f724ea1560853c2ebba14b08b50c6ab2d97d4e7593b1101a3` |
| `frq_hash` | `73d6d47bc6edef66d63e0ae2e1e34a5ae034b5f4112a6fe2ace470e7b5bb94a1` (unchanged since `opus-r1`) |
| `manifest_hash` | `0667c3880adde0db23bcdb06a3c0866b85389f8dcb0bbf28dae6f78da49e2893` |
| Build commit | `4e152cfadda69feb2792fd41cfe7c29f0db83f9f` (from `review/astra-r10-5`), checked out as `review/opus-r6-5` |
| Issue | #53 (Q03 for `batch-astra-r3-01`, Q08 for `fable-r4-01`) |
| Scope | `changed`. Items: `exam-5-q03`, `exam-5-q08`. Criteria 1–9 and Overall, with 5, 7 and 9 rescored for the whole exam. Criterion 8: `section-i.pdf` pages 1 and 3, and `explanations.pdf` pages 1–3. No pages removed |

I compiled and rendered the exam in the Debian TeX container (`render check: 0 failure(s)`). On the host, `uv run apcy council next exam-5` returned stage `opus`, the two items above, every criterion, the five pages above, no removed pages and no unresolved findings. That matches the task's expected scope.

### Order of work

1. Built the bundle with `council bundle exam-5 --stage opus`.
2. Solved Q03 and Q08 from the bundle's `section-i.pdf` (pages 1 and 3, rasterised at 150 dpi) alone. I saved the answers and reasoning in `solve-table.yaml`, with a copy in my session scratchpad (sha256 `32ec13f9…`).
3. Only after saving did I open:
   - `sealed/` and the two item records, the Q03 figure source and the record diff since my round 5 build (`f8fb329`);
   - the ledger, my round 5 report, `fable-r4.md` (for `fable-r4-01`), `reviews/batch/astra-r3.md` (for `batch-astra-r3-01`) and `astra-r10.md`;
   - every 3.3.A and 3.3.B item and FRQ part in Exams 1–5.

The FRQ hash is unchanged, so the FRQ keeps my round 1 full solve under P34. The other 58 items keep their earlier Opus full solves, because their hashes are unchanged.

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 3 | `exam-5-q03` | `5c887873db52` | C | C | yes | agree | - |
| 8 | `exam-5-q08` | `20ff102091e6` | B | B | yes | agree | - |

My reasoning before I opened any key:

- **Q03 (C).** Traffic is blocked between subnets, so a compromise that spreads by local traffic stays in its own subnet. Any of the 24 devices may be the start, so the worst case is the largest subnet minus the compromised device.
  - Plan 1: largest subnet 8, so 7 others.
  - Plan 2: largest subnet 16, so 15 others.
  - Plan 1 allows fewer, because of its largest subnet (C).
  - A reasons from Plan 2's small subnets, which is the best case, not the worst.
  - B counts subnets, which are equal and do not decide.
  - D credits the inter-subnet block, which both plans have and which does nothing inside the 16-device subnet.
- **Q08 (B).** The alert is in the yard zone at 19:07:10, so the window runs 19:07:04–19:07:16.
  - Lamp (19:07:04, yard): an animal, so no breach.
  - Booth (19:07:08, lot): the wrong zone, whatever it shows.
  - Shed (19:07:14, yard): a person in a zone closed to everyone confirms the breach. Switching off panel breakers cuts power and destroys nothing.
  - C pairs the right clip with the wrong effect. D pairs the animal clip with a person's effect.
  - The key does not depend on reading the window as inclusive, because the lamp clip fails on its subject.

Q08 (`logs.camera-clip`) passes its hook, and I recomputed it by zone, window and action. Q03 is `kind: none`. That fits rule 6.2: the arithmetic is trivial (8 − 1 against 16 − 1), but the item asks which plan and *why*, and the distractors are reasons. No catalogue recipe judges a reason, and the decision is interpreting containment, not computing a count.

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

No new findings. Opus has no open or disputed finding to restate. My round 5 recorded none, and every earlier Opus finding was closed before that.

Two findings from other stages drove this change. Their formal status belongs to those stages, but I checked the state each describes:

- **`fable-r4-01` (Fable, Q08 working label): the defect is gone.** Q08's stem now asks "what does it show?" rather than "what attack does it show?". The options read "shows power being cut" and "shows equipment being destroyed". The explanation and evidence B and C describe the effect ("cuts the power but leaves the equipment intact"). A search of `exams/` finds no remaining "power disruption" or "physical destruction". The unit 2 `open_points` note (ids `["2"]`) is now met. My round 5 report said no `open_points` entry conflicted. That was true of LO 2.2.B but missed this unit-level note, and Fable was right to record it.
- **`batch-astra-r3-01` (Astra batch, Exam 2 D(ii) against Exam 5 Q03): the repeated decision is gone.** See C4.

## Coverage and criterion detail

### C1 · Item correctness

Both answers equal the key. Every fact in the two stems, the figure, the log, `option_evidence` and the explanations holds against the printed exhibits:

- Q03: "at most 7 others" and "15 others" match 8 − 1 and 16 − 1. "Both plans use three subnets" matches the figure.
- Q08: the explanation's window ("19:07:04 through 19:07:16") is six seconds either side of 19:07:10. "Switching off breakers cuts the power but leaves the equipment intact" is true.

**Figure against alt text (Q03).** I compared three sources:
- the printed figure (Section I p. 1, 150 dpi);
- the alt text in `q03.yaml`;
- the SVG's `<title>` and text nodes.

All three give the same facts. Two plans each hold 24 devices in three subnets. Plan 1 is 8/8/8 and Plan 2 is 4/4/16, and 4 + 4 + 16 = 24. Two dashed dividers in each row match the legend "Traffic blocked between subnets", and the alt text states that blocking. Neither the alt text nor the SVG title adds anything that the printed figure lacks, and neither leaves any printed fact out.

### C2 · Framework alignment and calibration (index certified at `13f1685`, no diff since)

- **Q03** (3.3.A / 3.3.A.2, skill 2.A, easy, 48 s).
  - 3.3.A.2 reads "if one device is compromised, its subnet limits the breach and reduces how many devices are exposed". That is exactly the decision.
  - Skill 2.A asks the student to explain why a measure lowers risk, and the options pair a plan with its reason.
  - The figure gives device counts, so the item needs no address or mask arithmetic, which fits `easy`.
  - The blueprint slot changes only the fingerprint (`compare`, `largest-subnet-sets-breach-reach`). LO, EK, skill, difficulty and `planned_key` C are unchanged.
- **Q08** (2.4.C / 2.4.C.2, skill 3.D, medium, 65 s).
  - The tagged EK (pair a motion detector with cameras to verify a breach) still removes A and D.
  - The B-against-C step rests on 2.2.B.3 (breaker tampering) and 2.2.B.5 (hardware destruction), which are in the index and `taught`, and is now stated in plain description.
  - Skill 3.D ("say what kind it is") is met by stating what the attack does. The unit 2 terminology note allows that description and forbids presenting a working label as framework vocabulary.

`blueprint conform --complete` passes for Exam 5 alone and for the five exams together.

### C3 · Distractor quality and answer spotting

| Item | Option lengths (characters) | Key at `planned_key` | Notes |
|---|---|---|---|
| Q03 | 55, 67, 66, 79 | C | The key is neither the longest nor the shortest option. A, C and D share the frame "Plan N, because …". B is the natural "equal" option. Each distractor carries its tagged misconception: smallest subnet as the limit, subnet count as containment, and the large group as protected by the boundary |
| Q08 | 69, 58, 68, 58 | B | All four options use one frame. Each distractor fails one test: A the zone, C the effect, D the subject. The key ties for the shortest option |

The wording is parallel, with no absolutes and no grammar cue from stem to option. `runner_up: null` and `judgment: false` fit both items. Across the form, the key is the single longest option only at Q26, Q31 and Q49. Neither changed item is among them. `keys check --complete` passes for all five exams.

### C4 · Novelty and leakage, and the 3.3.A/3.3.B check

`apcy dupes` covered 385 items and 70 FRQ parts and found 0 failing, 0 waived, 0 reported pairs and 0 leak candidates. I read `build/dupes.md` and `build/leaks.md`.

**Q03 against every 3.3.A and 3.3.B decision in the five exams.** I listed each item and FRQ part whose LO or EK is in topic 3.3:

| Cell | Decision | Shared with Q03? |
|---|---|---|
| E1 Q19 (3.3.A.1) | Name zone X's role: a screened subnet | No |
| E1 Q47 (3.3.B.2–3) | Choose which groups to merge and which need a login rule | No |
| E2 Q08 (3.3.A.3) | Recognize a VLAN on shared switches | No |
| E2 FRQ D(ii) (3.3.B) | For one fixed sender, which sensors receive its flood before and after a split. Credit needs both blocks now, only same-block peers after, and the boundary as the cause | See below |
| E2 FRQ D(iii) (3.3.A) | Locate the controller's address range and name subnetting | No |
| E3 Q13 (3.3.A.1) | Locate the screened subnet from connection direction | No |
| E3 Q33 (3.3.B.1–2) | What a desk can still do when one subnet is flooded and only label traffic crosses | No |
| E4 Q04 (3.3.A.1–2) | Which comparison supports calling the public subnet "screened" | No. It mentions containment only as part of the key's wording |
| E4 Q32 (3.3.B.4) | How port security limits MAC flooding | No |
| E5 Q21 (3.3.B.3) | Which login and device checks each zone needs | No |

**Exam 2 D(ii).** The old Q03 repeated it: a shared network split in two, one compromised device, "which peers remain exposed", and a same-group overclaim distractor. The new Q03 has:

- no before state and no split. Both plans are already segmented, with the same boundary rule, device total and subnet count;
- no fixed starting device. The student takes the worst case over all 24;
- a decisive step that D(ii) never asks for: comparing the largest group in each plan.

A full-credit D(ii) answer ("only same-block peers after the split") cannot pick between the Q03 plans, and Q03's answer says nothing about D(ii)'s before-and-after reach. The two share the general principle of 3.3.A.2 and 3.3.B.2, that a subnet contains local spread. Rule 1.3 targets repeated decisions, and the decisions differ.

Q03's D ("blocking separates its 16-device subnet") is not the old same-group distractor. It does not claim that peers inside the sender's subnet are protected. It credits Plan 2 for a boundary that Plan 1 has too. I record no finding.

**Q08 against its neighbours.** Only the effect wording changed, so the round 5 comparison with E1 Q18 and Q49, E2 Q06, E3 Q34 and Q35, and E4 Q33 still holds. No other item in the five exams now asks a student to tell cutting power from destroying equipment at a confirmed breach.

**Leakage inside Exam 5.** Only Q02, Q03 and Q08 mention subnets, breakers or cameras. Q02's option "Camera monitoring" says nothing about Q08's zone or time filter. No other item and no FRQ source mentions subnets, so nothing gives Q03's worst-case reasoning away. Neither changed item states another item's answer.

### C5 · Whole-exam construction

The diff from my round 5 build `f8fb329` to `4e152cf` touches these Exam 5 files:

- `items/q03.yaml`, `items/q08.yaml` and `figures/q03-subnets.svg`;
- `README.md`, where the reading load moves from 6,199 to 6,221 words and the time from 4,035 to 4,041 s;
- `page-proof.md`;
- one fingerprint in `blueprints/exam-5.yaml`.

No `layout.yaml`, `manifest.yaml`, `frq.yaml`, stimulus, registry or spec file changed.

The form still holds:

- 60 questions, 16 of them in 5 sets;
- units 6/10/14/14/16;
- skill categories 20/22/18;
- 15 easy, 29 medium and 16 hard;
- 15 of each key letter, with a longest run of 3;
- every fingerprint concept unique.

Q01–Q03 open the form easy. Gates:

- `blueprint conform --complete` passes for each exam and for all five together;
- `keys check --complete` and `blueprint check` pass.

The answering time (4,041 s against 4,800 s) leaves about 12½ minutes to review. That is an estimate. The R3 and R6 assumptions are still written as assumptions in the README.

### C6 · FRQ and scoring guidelines

The FRQ hash is unchanged, so my round 1 solve carries. `apcy frq check exams/exam-5/frq.yaml` passes (2 script-verified, 12 judgment-only), and `apcy frq gate` passes. I reread the FRQ for leakage against the two changed items (see C4).

### C7 · Diversity inside the exam

The two changed fingerprints are distinct from each other and from the rest of the form:

| Item | Task shape | Concept | Evidence | Direction |
|---|---|---|---|---|
| Q03 | compare | largest-subnet-sets-breach-reach | diagram-element | consequence |
| Q08 | apply-rule | closed-zone-breaker-tampering | log-line | inverse |

**Q03 and Q09: considered, not a finding.** Q03 now shares task shape, evidence kind and direction with Q09 (3.1.C, `critical-segment-spillover`). Both print two rows of boxed network segments with a blocking mark. I judged them different decisions:

- The LOs differ (3.3.A against 3.1.C).
- Q09 holds the entry point fixed and asks how likelihood and impact change when a path opens to a critical asset.
- Q03 has no path to an asset, no likelihood axis and no change. It asks which existing plan has the smaller worst-case reach.
- An answer to one does not settle the other. Rule 1.4 applies only within one LO.

The revision also moves Q03 away from Q09's Existing/Proposed framing (old Q03 was before/after), which lowers the overlap. Across the 60 items I found no interchangeable sets, formulaic run or key pattern that follows content.

### C8 · Presentation (changed pages)

I rasterised each listed page at 150 dpi from the bundle. `explanations.pdf` in `sealed/` is byte-identical to `build/exam-5/pdf/`. All 68 page hashes in `pages.json` equal the Astra round 10 inventory. Against my round 5 inventory, exactly the five scoped pages differ.

| Document | Page | Inspection |
|---|---|---|
| Section I | 1 | The directions, and Q01–Q02 complete. The Q03 figure shows two labelled rows of three boxes, readable counts, two dashed dividers in each row and a legend that matches. The stem and all four options sit below the figure, clear of the footer |
| Section I | 3 | Q07 complete. All three Q08 log rows fit on single lines. The stem and the four options are parallel. The Q09 figure and its options clear the footer |
| Explanations | 1 | Q01–Q03. Q03 has answer C, gives 7 and 15 others, and has four evidence lines |
| Explanations | 2 | Q04–Q06 complete, with no orphaned lines |
| Explanations | 3 | Q07–Q10. Q08 has answer B, the window and the effect wording, and none of the old labels |

I found no clipping, overlap, broken reference or production wording, and the explanations agree with the records. No other page changed, so the rest carry over.

### C9 · Other findings

I ran these with Python 3.12 through uv. Per the light-verification ruling for #53, I did not run `make check`. This commit has no published `verified-content` or `verified-guard` status yet, and the orchestrator runs the full gate before merge.

| Command | Result |
|---|---|
| `make setup` | ok |
| `apcy validate` (all five exams) | ok |
| `apcy verify exams/exam-N` (N = 1–5) | ok. Script-verified counts are 21, 14, 15, 11 and 21 |
| `apcy blueprint conform --complete` | ok for Exam 5 and for all five together |
| `apcy keys check --complete` | ok for all five |
| `apcy compile exams/exam-N --check` | ok for each |
| `python tests/test_exam_readme.py exam-N` | Each generated block matches its README. Exam 5 has 6,221 words and 4,041 s |
| `apcy dupes` | 0 failing, 0 waived, 0 reported, 0 leaks |
| `apcy guard` | Passed with `build/` moved out of the checkout. Inside the checkout it flags only the generated PDFs under `build/` |
| `apcy registry check`, `apcy lint safety`, `apcy lint style` | Passed. Style warns only on fixture fx-verify Q02, Q08 and Q09 |
| `apcy blueprint check`, `apcy frq gate` | ok |
| `pytest -q tests/test_exam_5_access.py tests/test_exam_5_distinct.py tests/test_exam_5_evidence.py tests/test_verify_access.py tests/test_verify_runner.py` | 268 passed |
| `pytest -q tests/test_exam_plans.py tests/test_blueprint_freeze.py` | 120 passed |
| `pytest -q tests/test_exam_readme.py` | 7 passed |

**Tool change.** I read the diff to `tools/apcy/verify/hooks/access.py`, `docs/drafting/verify-hooks.md`, `tests/fixtures/verify/discarded-papers.yaml` and `tests/test_exam_5_access.py`:

- The closed-zone stem regex now requires "what does it show?".
- The action map gives "power being cut" and "equipment being destroyed" for the two 2.2.B actions, and keeps dumpster diving and shoulder surfing, which the framework names.
- The guide's recipe text matches that map and the printed Q08.
- The fixture follows the new stem.

The zone, window, person and option-pair checks are untouched, and the tests pass.

Bricklace Workshops and `bricklace.test` are registered in `registry/scenarios.yaml`. Both changed items are defensive and introductory, with no production wording.

### What I did not cover

- I did not re-solve the 58 unchanged items or the FRQ. Their hashes are unchanged, so their earlier Opus full solves carry under P34.
- I did not run `make check` or any mutation sweep, by the #53 light-verification ruling.
- I set no batch status. `reviews/batch/ledger.yaml` is untouched. `batch-astra-r3-01` is formally Astra's to close in its next batch round.

## Ledger entry

I appended one round to `reviews/exam-5/ledger.yaml`, with the two current solves, no findings and all 68 page rows from `build/exam-5/pdf/pages.json`. I copied `build/exam-5/hashes.json` to `reviews/exam-5/hashes-opus-r6.json`.

```yaml
- stage: opus
  reviewer_model: claude-opus-5-5
  date: '2026-12-20'
  exam_hash: 381479eba573324f724ea1560853c2ebba14b08b50c6ab2d97d4e7593b1101a3
  scores: {'1': 100, '2': 100, '3': 100, '4': 100, '5': 100, '6': 100, '7': 100, '8': 100, '9': 100, overall: 100}
  covered_items:
  - {id: exam-5-q03, hash: 5c887873db5268b7fe9fef2b3cd1f7e926d92554ec3560b67e13b065f942a2cc, full_solve: true}
  - {id: exam-5-q08, hash: 20ff102091e69d494e95d2f44afb2d859383de15dd5a0d593f33f8fbd01e3df3, full_solve: true}
  findings: []
  report: reviews/exam-5/opus-r6.md
  pages: <68 rows from build/exam-5/pdf/pages.json>
```
