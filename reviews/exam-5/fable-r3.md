# Practice Exam 5: Fable review, round 3

## Header

| Field | Value |
|---|---|
| Exam | `exam-5` |
| Stage | `fable` |
| Round | 3, changed-item re-review under ruling R16 |
| Reviewer model | `claude-fable-5-2` |
| Date | 2026-12-20 |
| Commit reviewed | `59e73dd9ca5555429523f1714f044e4401d17600` (from `integrate/53`), checked out as `review/fable-r3-5` |
| `exam_hash` | `e27151380172f18f0224881077fd11ec88749f31ff3e4aa01a847c382cdb7c54` |
| `manifest_hash` | `0667c3880adde0db23bcdb06a3c0866b85389f8dcb0bbf28dae6f78da49e2893` (unchanged since round 1) |
| `frq_hash` | `73d6d47bc6edef66d63e0ae2e1e34a5ae034b5f4112a6fe2ace470e7b5bb94a1` (unchanged since round 1) |
| Issue | #53 (batch finding `batch-astra-r1-06`) |
| Scope | `changed`. Item: `exam-5-q32`. Criteria 1–9 and Overall, with 5, 7 and 9 rescored for the whole exam. Criterion 8: `section-i.pdf` page 12 and `explanations.pdf` page 9. No pages removed |

I compiled and rendered the exam in the Debian TeX container, and the render check ended with `render check: 0 failure(s)`. On the host, `uv run apcy council next exam-5` named stage `fable`, the single item `exam-5-q32`, every criterion, the two pages above and no unresolved findings. That matches the expected scope.

### Order of work

1. Built the bundle with `council bundle exam-5 --stage fable`.
2. Solved Q32 from the bundle's `section-i.pdf` page 12, viewed as a 160 dpi image. I saved the answer in `solve-table.yaml` and my reasoning in a notes file beside it at 2026-12-19T18:21:50Z (UTC).
3. Read all of Section I (pages 1–21) and Section II (pages 1–19) from the booklets.
4. Only then opened `sealed/`, `items/q32.yaml`, its commit history, the ledger, `fable-r2.md`, the batch finding, the other exams' 4.4.D records and `opus-r4.md`.

I did not open `astra-r7.md`. I read `opus-r4.md` after my solve was saved and took none of its scores.

The FRQ and the other 59 items keep their Fable round 1 full solves under P34. I checked each current hash in `build/exam-5/hashes.json` against the Fable rounds in the ledger, and Q32 was the only one without a Fable full solve.

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 32 | `exam-5-q32` | `ab5fea735f87` | C | C | yes | agree | - |

My reasoning, written before I opened the key:

- The hashes were copied at 09:10. The AI's premise is true: guesses against a copy never reach the service. Its conclusion is too broad, because a password recovered that way is later used at the service, and that use is an ordinary accepted sign-in.
- **A** fails twice. The 09:04 failure is before the copy, and an offline guess is never a line in this log.
- **B** is false. Offline guesses do not contact the service, so they are not failed sign-ins.
- **C** is right. The 09:18 sign-in is accepted and comes after the copy. "Could be" is the right strength, and a possibility is enough to keep reviewing the log.
- **D** overclaims. The account holder would produce the same row, so the row cannot show that a password was recovered.
- No tie and no missing information. The closest wrong option is D.

The FRQ is out of scope for a re-solve because its hash is unchanged.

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

- My saved answer equals the key.
- The stimulus agrees with itself. The four rows run forward in time (09:04, 09:06, 09:18, 09:24), all inside the stated 09:00–09:30 window, and the copy time of 09:10 falls between rows 2 and 3.
- The explanation and the four evidence lines are true of the printed text. The failure is six minutes before the copy, and the success is eight minutes after it.
- `apcy verify exams/exam-5` lists Q32 as conceptual. `kind: none` is right: a helper could order the times, but whether a success can count as evidence, and how strongly, is a judgment.

### C2 · Framework alignment and calibration

- LO 4.4.D, EK 4.4.D.5, skill 3.D and `ai_support: output-review` describe the task. The student examines sign-in evidence alongside an AI assessment and decides what it can show about a password attack.
- Rule 2.4 holds. Without 4.4.D.5 a student cannot tell the AI's true premise from option B, so the key is out of reach.
- Rule 2.7 holds. The keyed idea, that a stolen password shows up as a sign-in, is inside 4.4.D (4.4.D.1 and 4.4.D.2). The item names no attack kind, so it does not rest on the unit 4 open point about which attacks count as offline.
- `hard` at 96 seconds is honest. The item needs the time order, the offline fact and the difference between "could be" and "shows".
- `blueprint conform --complete` passes, so the slot fields, the EK set and the planned key equal the plan.

### C3 · Distractor quality and answer spotting

- The options run 66, 70, 68 and 68 characters in one sentence form. The key is not the longest.
- Strength of claim does not mark the key. A and C both say "could be". B and D both make firm claims. C shares its subject with D and its hedge with A, so no single surface feature picks it out. A student who discards the two firm options still has to use the copy time to choose between A and C.
- Each distractor is plausible and decidably wrong: A links an event from before the copy, B is the belief that offline guesses are logged, and D turns a possibility into proof.
- `judgment: false` and `runner_up: null` fit a stem that asks which finding justifies a revision. The key sits at planned C. `keys check --complete` and `lint style` pass.
- The three `misconception_tags` match the three errors.

### C4 · Novelty and leakage

- `apcy dupes`: 385 items and 70 FRQ parts, with 0 failing, 0 waived, 0 reported and 0 leak candidates. I read `build/dupes.md` and `build/leaks.md`.
- Avoid list. The nearest `avoid.mcq` entry is Q12 (explain / login records / no evidence / suspected account misuse to log utility). Q32 is now about what a sign-in log is good for, so I checked this one with care. It differs in shape (justify), in evidence (a four-row log, a copy time and an AI assessment) and in direction (from dated rows to a supported finding). It does not match.
- The fingerprint is true of the item. `alert-detail` matches the blueprint slot and the way the bank labels items that judge an AI or monitor output. `novelty: original` holds.
- Leakage inside Exam 5. Q32 names no attack kind, no reset rule and no salt, so it gives nothing to FRQ B(i)–(iii). Section II holds no sign-in log to interpret, so it gives nothing back. Q31 (hash collisions) and Q35–38 (the sign-in report set) neither answer Q32 nor are answered by it.

**The old decision is gone.** The earlier Q32 and Exam 4 FRQ B(ii) both turned on one inference: guesses made away from the service leave no sign-in record, so a quiet log proves nothing about them. In the new Q32 the AI assessment states that point itself, correctly. The keyed decision is the opposite side: what the log can still record after a copy, and how strongly a later success supports it. Knowing the Exam 4 B(ii) answer removes option B here and nothing more. The formal status of `batch-astra-r1-06` belongs to the batch round, so I left `reviews/batch/ledger.yaml` alone.

**No new collision with Exam 4 Q53.** Q53 (EK 4.4.D.2; explain / message-body / consequence) gives a sign-in from an address never seen before, dated three days before a verifier exposure. Its key is possible theft by some other route.

- The two items share one step: place a sign-in before or after the copy to decide whether the copy can be its source. In Q53 that step separates the key from option A. In Q32 it removes option A and supports the key.
- The decisions still differ once names and numbers are removed. Q53 judges one anomalous sign-in against a baseline of usual addresses. Q32 has no baseline and no anomaly. It asks whether a log can hold evidence about a copy at all, and at what strength.
- The outcomes point opposite ways (before, so not from the copy; after, so possibly from it), and the fingerprints differ in all three fields rule 1.4 counts.

I record the shared step as an observation for the batch round, with no deduction here.

**Other 4.4.D cells.** None asks Q32's decision:

| Exam | Items and parts | Decision |
|---|---|---|
| 1 | Q59; FRQ A(i), A(ii) | Scope of a spray alert; online or offline from a sign-in pattern; which recovered list fed the guesses |
| 2 | Q25; FRQ C(i), C(ii) | A success outside stated hours; a burst matched to exposed pairs; the row with an unusual source |
| 3 | Q25; FRQ B(i), B(ii) | A failure burst for one account; spraying from a burst; an alert design |
| 4 | Q14; Q53; FRQ B(ii) | A default-credential burst; Q53 as above; why confirmed guesses left no trace |
| 5 | Q32; FRQ B(ii) | Q32 as above; which accounts must reset and when |

Exam 4's S4 row 7 mentions that staff checked successful sign-ins against shift sheets. That is a stimulus detail, and no Exam 4 point scores it.

### C5 · Whole-exam construction

Since my round 2 commit (`a8b5510`), three Exam 5 files changed: `items/q32.yaml`, `README.md` (reading load 6,238 to 6,251 words, and the exam hash) and `page-proof.md` (a dated note). The blueprint changed only the `concept` of slot 32. The manifest, layout, FRQ and stimuli did not change.

I recounted the README figures from the 60 item records:

- 60 questions, 16 of them in 5 sets;
- units 6/10/14/14/16 and skill categories 20/22/18;
- difficulty 15 easy, 29 medium and 16 hard;
- keys 15 each;
- 4,065 estimated seconds, which is within the 4,400 limit and leaves 735 seconds of the 80 minutes.

`tests/test_exam_readme.py exam-5` reproduces every README count line. `blueprint conform --complete` and `keys check --complete` pass for Exam 5 alone and for all five exams together, which covers the reading-load band and the 40-place key-grid rule. The directions on Section I page 1 and Section II page 1 still state 60 questions in 80 minutes and one question in 50 minutes. The FRQ is unchanged and matches its plan.

### C6 · FRQ and scoring guidelines

The FRQ hash is unchanged, so my round 1 full solve and score stand. I reread Section II for leakage in both directions and found none. `apcy frq check exams/exam-5/frq.yaml` passes with 2 script-verified and 12 judgment-only criteria.

### C7 · Diversity inside the exam

I reread the whole exam and regrouped it around the changed item.

- Q32 is the only multiple-choice question on 4.4.D. FRQ B(ii) shares the LO and asks for a reset requirement.
- Four questions show AI output: Q18, Q27, Q32 and Q58. Q27 and Q32 both test an AI reading against a log. Q27 offers accept-or-reject verdicts about a scan. Q32 offers four findings about a hash copy. Their LOs, option forms and decisions differ.
- Q32's time comparison does not start a run. Q29 to Q31 before it are a size check, a rule trace and a counting argument. Q33 after it is arithmetic.
- The key string is unchanged. Q32 is C between Q31 (A) and Q33 (B).

I found no repeated decision, formulaic stem or interchangeable option set.

### C8 · Presentation (changed pages)

I compared all 68 rows of `build/exam-5/pdf/pages.json` with my round 2 inventory. Only the two scoped pages differ, and none was added or removed. I inspected both at 160 dpi.

- **`section-i.pdf` page 12.** Q32 is complete on the page: the two-line lead-in, the LOG block with four numbered rows and no wrapped line, the AI assessment, the stem and four one-line options. Q33's table and Q34 follow with clear rules between them. Nothing is clipped, and the header, footer and page number are intact.
- **`explanations.pdf` page 9.** Q29 to Q32 are complete. Q32 shows "Answer C", the explanation paragraph and evidence lines A to D. The text matches `items/q32.yaml`, speaks to the student and holds no production note.

The answer-key row reads `32 C 3.D 4.4.D 4.4 hard`. The other 66 pages are byte-identical to pages I inspected in rounds 1 and 2.

### C9 · Other findings

- The `exams/exam-5/README.md` commands ran clean, apart from `make setup && make check` (step 4a).
- `apcy guard` passes on a clean `git archive` export of the commit. In the worktree it lists only the untracked PDFs my own render wrote under the ignored `build/` folder.
- `registry check`, `lint safety` and `lint style` pass. Rivermint Dispatch, `parcel-mon`, `lperri`, `sirie` and the 10.55.3.x addresses are the same registry entries as before the revision.
- Q32 stays introductory and defensive: an inert log and an interpretation task.

## Findings

No new findings. `fable-r1-01`, my only earlier finding, was closed as `fixed` in round 2 and does not reopen: page 12 keeps Q32 to Q34 whole, and the changed pages introduce no break problem.

### Observations without deduction

1. **Shared step with Exam 4 Q53.** Both items order a sign-in against a hash copy, as described under C4. The decisions differ, so this is a note for the batch round, not a finding here.
2. **EK list.** Q32 tags 4.4.D.5 alone. The key also leans on 4.4.D.1 and 4.4.D.2. Rule 2.1 ties the tag to the slot and rule 2.4 needs one tagged EK the key depends on, and both hold.
3. **Option B wording.** "Each guess … would appear" is a universal claim. "Each" is not on the absolute-words list and is used as an ordinary word elsewhere in this exam, and firm wording is balanced two against two across the options. A candidate that drops the quantifier is "A guess against the copied hashes would appear as a failed sign-in." Adopting it would need its own review.

## Coverage

**Read in full at this build:**

| Document | Pages | How |
|---|---|---|
| `section-i.pdf` | 1–21 | Text of every page for C5 and C7. Page 12 also as a 160 dpi image, solved before any key was open |
| `section-ii.pdf` | 1–19 | Text of every page, for C5, C7 and leakage |
| `explanations.pdf` | 9 | 160 dpi image |
| `answer-key.pdf` | the Q31–Q33 rows | Text |

**Records and specs read:** `items/q32.yaml` and its two #53 commits; the Exam 5 blueprint slots 18, 27, 32 and 58; `README.md` and `page-proof.md` diffs since round 2; `specs/framework/unit-4.yaml` (4.4.D and the unit's open points); `specs/framework/skills.yaml` (3.D); the `avoid.mcq` list; `docs/drafting/content-rules.md`; the 4.4.D items of Exams 1–4, `exam-4-s05` and every FRQ part tagged 4.4.D; `reviews/batch/astra-r1.md` (finding 06); `build/dupes.md` and `build/leaks.md`; the ledger, `fable-r2.md` and `opus-r4.md`.

**Gates run on the host at this commit:**

| Command | Result |
|---|---|
| `apcy validate exams/exam-5`, and over all five exams | ok |
| `apcy verify exams/exam-5`, and over all five exams | ok. Exam 5: 22 script-verified, 38 conceptual, Q32 conceptual |
| `apcy blueprint conform --complete` | ok for Exam 5 alone and for all five together |
| `apcy keys check --complete` | ok for Exam 5 alone and for all five together |
| `apcy compile exams/exam-5` and `--check` | ok |
| `tests/test_exam_readme.py exam-5` | exit 0; all 18 output lines appear verbatim in the README |
| `apcy dupes` | 0 failing, 0 waived, 0 reported, 0 leak candidates |
| `apcy frq check exams/exam-5/frq.yaml` and `apcy frq gate` | pass |
| `apcy registry check`, `apcy lint safety`, `apcy lint style` | pass. The only style warnings are on the `fx-verify` fixture |
| `apcy guard` | passes on a clean export of `59e73dd` |
| `make setup` | `uv sync --locked` ran clean |
| `make check` | not run (step 4a). No status is published on `59e73dd` yet; the orchestrator runs the full local gate before merge |

**Not read:** the course PDF, scratchpad discovery files, `bluebook-refs/`, `clones/`, `audits/` and `astra-r7.md`.

**Limitations:**

- I did not re-solve the FRQ or the 59 unchanged items. Their hashes equal those of my round 1 full solves.
- I did not view the 66 unchanged pages again as images. Their hashes equal pages I inspected in earlier rounds.
- I did not run `make check`, `pytest`, or the root README's pilot render and release commands in this round.

## Ledger entry

Appended to `reviews/exam-5/ledger.yaml`:

- stage `fable`, reviewer `claude-fable-5-2`, date 2026-12-20, `exam_hash` `e27151380172…`;
- every score 100, including Overall;
- `covered_items`: `exam-5-q32` at `ab5fea735f87…` with `full_solve: true`;
- no findings;
- report `reviews/exam-5/fable-r3.md`;
- the 68 `pages` rows from `build/exam-5/pdf/pages.json`.

The hashes file is `reviews/exam-5/hashes-fable-r3.json`, a copy of `build/exam-5/hashes.json`.
