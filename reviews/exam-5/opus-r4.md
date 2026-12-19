# Exam 5 · Opus council review, round 4

## Header

| Field | Value |
|---|---|
| Exam | `exam-5` |
| Stage | `opus` |
| Round | 4 (`opus-r4`), changed-item re-review under ruling R16 |
| Reviewer model | `claude-opus-5-5` |
| Date | 2026-12-20 |
| `exam_hash` | `e27151380172f18f0224881077fd11ec88749f31ff3e4aa01a847c382cdb7c54` |
| `frq_hash` | `73d6d47bc6edef66d63e0ae2e1e34a5ae034b5f4112a6fe2ace470e7b5bb94a1` (unchanged since `opus-r1`) |
| `manifest_hash` | `0667c3880adde0db23bcdb06a3c0866b85389f8dcb0bbf28dae6f78da49e2893` |
| Build commit | `d790af535063d887bbb4764ea0944d16b34ddc6c` (from `integrate/53`), checked out as `review/opus-r4-5` |
| Issue | #53 (batch finding `batch-astra-r1-06`) |
| Scope | `changed`. Item: `exam-5-q32`. Criteria 1–9 and Overall, with 5, 7 and 9 rescored for the whole exam. Criterion 8: `section-i.pdf` page 12 and `explanations.pdf` page 9. No pages removed |

I compiled and rendered the exam in the Debian TeX container. The render check reported `render check: 0 failure(s)`. On the host, `uv run apcy council next exam-5` returned:

- stage `opus`;
- item `exam-5-q32`;
- every criterion;
- the two pages above;
- no unresolved findings.

The build's `hashes.json` gives the same `exam_hash`. `council status` listed `exam-5-q32` as the only Opus item missing a solve.

### Order of work

1. Built the bundle with `council bundle exam-5 --stage opus`.
2. Solved Q32 from the bundle's `section-i.pdf` alone, using a 150 dpi image of page 12. I saved the answer and my reasoning in `solve-table.yaml`, with a copy in my session scratchpad.
3. Only after saving did I open the following:
   - `sealed/`;
   - `items/q32.yaml`;
   - the record diff since my round 3 build (`d60609c`);
   - the ledger and my round 3 report;
   - `reviews/batch/astra-r1.md` (finding `batch-astra-r1-06`);
   - the other exams' 4.4.D records;
   - `astra-r7.md`.

   I did not open any Fable report for this exam.

The FRQ hash is unchanged, so the FRQ keeps my round 1 full solve under P34. The other 59 items keep their earlier Opus full solves, because their hashes are unchanged.

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 32 | `exam-5-q32` | `ab5fea735f87` | C | C | yes | agree | - |

My reasoning before I opened the key:

- **Q32 (C).** The copy happened at 09:10.
  - The AI's premise is right: guesses against copied hashes happen away from the service, so they leave no sign-in record. Its conclusion is wrong. A password recovered from the copy is useful only when someone signs in with it, so this log can hold evidence tied to the copy.
  - Row 3 (09:18, accepted for sirie) comes after the copy and could be such a use. To refute "cannot hold any evidence", a possibility is enough.
  - A is wrong because the 09:04 failure precedes the 09:10 copy, and offline guesses are not sign-ins in any case.
  - B contradicts the premise. Comparisons against stolen hashes never reach the service.
  - D overclaims. An accepted sign-in alone cannot show how the password was obtained, since the account holder could produce the same row.
  - No tie. The decisive evidence is the 09:10 copy time against rows 1 and 3.

`apcy verify exams/exam-5` lists Q32 as conceptual (`kind: none`). That fits. A log helper could find the rows after 09:10, but it cannot decide whether a success can count as evidence. That is the judgment the item asks for.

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

Coverage behind each score:

- **C1.** My answer equals the key.
  - Every fact in the record holds: the copy time, the four log rows, the evidence lines and the explanation.
  - The explanation's "nothing in the row proves it" keeps the key at "could", which matches my solve.
  - The 09:06 success for lperri also precedes the copy. It could in principle relate to how the intruder got in, but no option makes that claim, so it gives no second defensible answer. A is about guesses "against the copied hashes", and that remains wrong whatever the 09:06 row shows.
- **C2.** LO 4.4.D, EK 4.4.D.5, skill 3.D and `ai_support: output-review` match the task.
  - The student reviews AI output about authentication evidence. Rule 2.4 holds: without 4.4.D.5, option B would look like a valid refutation, so the tagged EK is needed to reach C.
  - The idea that a later sign-in could use a stolen password stays within 4.4.D (4.4.D.1 and 4.4.D.2 support it). It rests on no `open_points` entry.
  - The difficulty is `hard`, with 96 s. That suits one log of four rows, a two-part AI claim and the "could" versus "shows" distinction. `blueprint conform --complete` passes, so the slot fields equal the plan.
- **C3.** The four options run 66–70 characters and share one sentence form.
  - A and C both say "could", and C and D share the 09:18 sign-in. Neither a hedge nor a timestamp marks the key alone.
  - Each distractor is plausible and decidably wrong:
    - A attributes an event that came before the copy;
    - B is the logged-guess misconception;
    - D turns a possibility into proof.
  - `option_evidence` lines are true and specific. The `misconception_tags` (`pre-exposure-attribution`, `offline-guesses-logged`, `success-proves-recovery`) match those errors. `runner_up: null` and `judgment: false` fit. The key sits at planned C, and `keys check --complete` passes.
- **C4.** `apcy dupes` reported 385 items and 70 FRQ parts, with 0 failing, 0 waived, 0 reported and 0 leak candidates. I read `build/dupes.md` and `build/leaks.md`. The fingerprint (justify / alert-detail / forward) does not match the `avoid.mcq` entry Q12 (explain / none / misuse to log utility): it differs in shape, evidence and direction. The batch checks requested for this round are below.
- **C5, C7 and C9.** Whole exam, below.
- **C6.** The FRQ is unchanged. I reread Section II in full for leakage in both directions (see C4 detail below).
- **C8.** Changed pages, below.

### Batch checks requested for this round (C4, rule 1.3)

**`batch-astra-r1-06` no longer applies to Q32.** The old Q32 turned on the same decision as Exam 4 FRQ B(ii): a quiet sign-in log cannot rule out offline guessing.

- In the new Q32, that point is a premise the AI already states correctly ("happens away from the service").
- The keyed decision is a different one: what this log can still show after the copy, namely a later successful sign-in that might use a recovered password.
- Exam 4 B(ii) asks why `cairn-kit`'s log holds no trace of confirmed guesses. Knowing that answer rules out only option B here. It cannot separate C from D or from A.

The formal batch status belongs to the batch round, so I left `reviews/batch/ledger.yaml` untouched.

**No new collision with Exam 4 Q53.** Q53 (LO 4.4.D, EK 4.4.D.2; explain / message-body / consequence) asks the student to judge a sign-in from an address never seen before. That sign-in comes three days before a verifier exposure, and the key is "possible theft by some other route".

- Q32 shares one sub-step with it: an event before an exposure cannot come from that exposure. In Q32 that step only removes distractor A.
- The keyed decisions point in opposite directions with different evidence:
  - Q53 uses a baseline anomaly (an unfamiliar address) to keep suspicion while excluding the exposure.
  - Q32 has no anomaly and no baseline. Its only link is that the sign-in came after the copy, and it asks whether the log can hold evidence at all.
- The fingerprints differ in all three of task shape, evidence kind and direction (rule 1.4).

**Other 4.4.D cells across the batch.** With names and numbers removed, none asks Q32's decision:

| Exam | Items and parts | What each asks |
|---|---|---|
| 1 | Q59; FRQ online-or-offline part and recovered-list part | Q59: a spray scope. FRQ: online versus offline from a sign-in pattern, and linking a recovered list to an account |
| 2 | Q25; FRQ burst part and suspicious-row part | Q25: a success outside stated hours. FRQ: a burst compared with exposed pairs, and a suspicious session row |
| 3 | Q25; FRQ attack-type part and alert-design part | Q25: a failure burst for one account. FRQ: the attack type from a burst, and an alert design |
| 4 | Q14; Q53; FRQ B(ii) | Q14: a default-login burst. Q53: as above. B(ii): the quiet-log explanation |

The nearest is Exam 2 Q25, which picks a stolen-password sign-in by its unusual hour. Q32's success has nothing unusual about it beyond following the copy, and the item asks whether such a row can count as evidence at all, not which row is anomalous.

**Leakage inside Exam 5.** Exam 5 FRQ B(i)–(iii) also concern a copied sign-in file (S3).

- Q32 does not name the precomputed-table attack, the five recovered accounts, the reset population or timing, or salting. It gives away nothing B(i)–B(iii) ask.
- S3 and the B prompts contain no authentication log to interpret, so they do not answer Q32.
- Q35–38 share the Rivermint name but concern a phishing page, enrollment, risk and pressure tactics. None touches Q32's decision.

### C5 · Whole-exam construction

The record diff from my round 3 build `d60609c` to `d790af5` touches exam-5 in three files only:

- `items/q32.yaml`: AI assessment, options, evidence, tags, explanation and fingerprint concept. The log, key, slot fields, difficulty and `est_seconds` are unchanged.
- `README.md`: the reading load moves from 6,238 to 6,251 words, and the `exam_hash` line changes.
- `page-proof.md`: a dated note on the batch round 1 change.

No `layout.yaml`, `manifest.yaml`, `frq.yaml`, stimulus, registry or spec file changed for exam-5.

The exam still holds:

- 60 questions, 16 of them in 5 sets;
- units 6/10/14/14/16;
- skill categories 20/22/18;
- difficulty 15 easy, 29 medium and 16 hard;
- keys 15/15/15/15.

The key string is `DBCBBCDBBCAADDCADBDCDDABACDCAAACBDDCAADACBCCBCDBCABBAADBCBAD`. Its longest run is three (Q29–31, A), followed by Q32 C, and the gates pass. An estimated 4,065 s leaves 735 s of the 80 minutes. `test_exam_readme.py exam-5` passes, so the README counts match the build.

Gates passed:

- `blueprint check` (5 blueprints);
- `blueprint conform --complete` and `keys check --complete`, each over exam-5 alone and over all five exams together;
- `validate` over all five exams.

### C7 · Diversity inside the exam

I reread all of Section I (pages 1–21) and Section II (pages 1–19) as text. I regrouped the 60 MCQs by LO, task shape, evidence kind, direction, scenario and misconception:

- Q32 is the only MCQ on 4.4.D.
- Four items use AI output: Q18, Q27, Q32 and Q58.
- Q27 and Q32 both reject an AI reading of a log, with skill 3.D, `alert-detail` and `forward`. Their decisions differ:
  - Q27: a switch burst to 38 addresses points to an unapproved scan;
  - Q32: a sign-in after the copy can still be evidence.
- Q27 offers accept-or-reject verdicts with reasons. Q32 offers findings.
- Q58 interprets a probability threshold, and Q18 is about code review responsibility.

I found no repeated decision, interchangeable option set, formulaic run or key pattern tied to content. Q32 shares a key letter with neither neighbour: Q31 is A and Q33 is B.

### C8 · Presentation (changed pages)

All 68 rows of `build/exam-5/pdf/pages.json` were compared with my round 3 ledger inventory. Only `section-i.pdf` page 12 and `explanations.pdf` page 9 changed. None was added or removed. Both were inspected at 150 dpi:

- **`section-i.pdf` page 12.**
  - Q32 is complete: the two-line lead-in, the four-row LOG block with line numbers and no wrap, the AI assessment paragraph, the stem and options A–D, each on one line.
  - Q33's table and options and Q34's options follow, clear of the footer. Nothing is clipped.
  - The header, footer and page number 12 are intact.
- **`explanations.pdf` page 9.**
  - Q29–Q32 are complete. The "Question 32 / Answer C" heading appears, followed by the explanation paragraph and evidence lines A–D.
  - The text agrees with `items/q32.yaml` word for word. It is student-facing and has no production note.
  - The bottom rule and page number 9 are intact.

The answer-key row for Q32 reads `32 C 3.D 4.4.D 4.4 hard`. The other 66 pages are byte-identical to pages I inspected in earlier rounds.

### C9 · Other findings

I ran and read these commands on the host at this commit:

- the `exams/exam-5/README.md` commands, for all five exams: `validate`, `verify`, `blueprint conform --complete`, `keys check --complete`, `compile`, `compile --check` and `tests/test_exam_readme.py exam-N`;
- `pytest -q tests/test_exam_readme.py`: 7 passed;
- `dupes`, `frq check exams/exam-5/frq.yaml`, `registry check`, `lint safety` and `lint style`;
- `guard` on a clean `git archive` export of `d790af5`;
- `tools/readme_counts.py --check`.

`apcy guard` run in the worktree itself lists only the untracked PDFs that my render and bundle wrote under `build/`. On the clean export it passes.

The names Rivermint Dispatch, `parcel-mon`, `lperri` and `sirie` and the address 10.55.3.x are unchanged registry entries, and `registry check` passes. Q32 is fictional, defensive and student-facing.

I did not run `make setup && make check`, per light-verification step 4a. No `verified-content` or `verified-guard` status has been published for `d790af5` yet. The orchestrator will run the full local gate on the PR before merge.

## Findings

No new findings. I had no open or disputed Opus findings on this exam before this round: `opus-r1-01` to `opus-r1-06` were closed as `fixed` in round 2, and none reopens.

### Observations without deduction

- Q32's EK list names 4.4.D.5 alone. The keyed inference, that a later sign-in might use a recovered password, also draws on 4.4.D.1 (a breached hash database makes its passwords untrustworthy). Rule 2.1 ties `ek` to the slot, and rule 2.4 needs only one tagged EK that the key depends on. Both hold, so I made no deduction.
- Rivermint Dispatch is the setting of Q32, as before the revision, and of 15 other questions: eight single items (Q6, Q13, Q14, Q16, Q17, Q24, Q33 and Q54) and the Q26–28 and Q35–38 sets. The scenario labels differ, and the registry and blueprint gates pass. The revision did not add to this, so I made no deduction.

## Coverage

**Read in full at this build:**

| Document | Pages | How |
|---|---|---|
| `section-i.pdf` | 1–21 | Text extraction of all pages for C5 and C7. Page 12 also as a 150 dpi PNG, solved from before any key |
| `section-ii.pdf` | 1–19 | Text extraction, for C5, C7 and leakage |
| `explanations.pdf` | 9 | 150 dpi PNG |
| `answer-key.pdf` | the Q32 row | Text extraction |

**Records and specs read:**

- exam-5: `items/q32.yaml`, `items/q18.yaml`, `items/q27.yaml` and `items/q58.yaml` (fingerprints), `README.md` and `page-proof.md`;
- the record diff from `d60609c` to `d790af5`;
- `specs/framework/unit-4.yaml` (4.4.D) and `specs/framework/skills.yaml` (3.D);
- the `avoid.mcq` list in `specs/calibration.yaml` and `specs/scope-boundaries.md` for 4.4.D;
- `docs/drafting/content-rules.md` sections 1–2;
- `exams/exam-4/items/q53.yaml`, and the 4.4.D MCQs and FRQ prompts of Exams 1–4;
- `reviews/batch/astra-r1.md` (`batch-astra-r1-06` and its neighbours);
- `build/dupes.md`, `build/leaks.md`, the ledger, my round 3 report and `astra-r7.md`. I read Astra's report only after my solve was saved, and took none of its scores.

**Gates run on the host at this commit:**

| Command | Result |
|---|---|
| `apcy validate exams/exam-1 … exams/exam-5` | ok (5 targets), and ok for each exam alone |
| `apcy verify exams/exam-N`, N = 1–5 | ok: 21/14/15/11/22 script-verified. Exam 5 lists Q32 as conceptual |
| `apcy blueprint conform --complete` | ok for each exam alone and for all five together |
| `apcy keys check --complete` | ok for each exam alone and for all five together |
| `apcy compile exams/exam-N` and `--check`, N = 1–5 | ok |
| `tests/test_exam_readme.py exam-N`, N = 1–5 | exit 0. `pytest -q tests/test_exam_readme.py`: 7 passed |
| `apcy blueprint check` | ok (5 blueprints) |
| `apcy frq check exams/exam-5/frq.yaml` | passes: 2 script-verified, 12 judgment-only |
| `apcy dupes` | 0 failing, 0 waived, 0 reported, 0 leak candidates |
| `apcy registry check` | content lint passed |
| `apcy lint safety` | content lint passed |
| `apcy lint style` | passed. The only warning is on the `fx-verify` fixture |
| `apcy guard` | passed on a clean `git archive` export of `d790af5` |
| `tools/readme_counts.py --check` | exit 0 |
| `make setup && make check` | not run (step 4a). No status published on `d790af5` yet. The orchestrator runs the full local gate before merge |

**Not read:** the course PDF, scratchpad discovery files, `bluebook-refs/`, `clones/` and `audits/`, and any Fable report for this exam.

**Limitations:**

- I did not re-solve the FRQ or the 59 unchanged items. Their hashes match my earlier full solves (P34).
- I did not view the 66 unchanged pages again as images, because their hashes are identical to the pages I inspected in earlier rounds.
- I did not run the root README's pilot render or fixture release on the host. The host TeX lacks luaotfload, so exam 5 was rendered in the container instead.

## Ledger entry

This round is appended to `reviews/exam-5/ledger.yaml` with these fields:

- Stage `opus`, reviewer `claude-opus-5-5`, date 2026-12-20, `exam_hash` `e27151380172…`.
- Every score is 100, including Overall.
- `covered_items` lists `exam-5-q32` at `ab5fea735f87…` with `full_solve: true`.
- There are no findings.
- The report is `reviews/exam-5/opus-r4.md`.
- The 68 `pages` rows come from `build/exam-5/pdf/pages.json`.

The hashes file is `reviews/exam-5/hashes-opus-r4.json`, a copy of `build/exam-5/hashes.json`.
