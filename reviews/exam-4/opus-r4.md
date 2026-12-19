# Council review: exam-4, Opus round 4

## Header

| Field | Value |
|---|---|
| Exam | `exam-4` |
| Stage | `opus` |
| Round | 4 |
| Reviewer model | `claude-opus-5-5` |
| Date | 2026-12-20 |
| `exam_hash` | `544ffa83d8a916f76ffaefc28374bff6c98dd377b2336ae4c3712e307d8641d0` |
| `frq_hash` | `7fc91b8c15c007df84e46e7274bd367ae2ac9f4bea0229145e1a740bb108be8a` (unchanged since Opus round 1) |
| Source commit | `9f84c846625a781bc40d0a1286d0b5cebba4fd13` (issue #53) |
| Scope | `changed` (ruling R16): item q12. Criteria 1–9 and Overall. Criterion 8 covers `section-i.pdf` p. 4 and `explanations.pdf` p. 3. |

At this build, `uv run apcy council next exam-4` returned:

- stage `opus` and scope `changed`, with the single item `exam-4-q12`;
- criteria 1–9 and Overall;
- `criterion_8.scope: changed`, with `section-i.pdf` p. 4 and `explanations.pdf` p. 3;
- no removed pages and no unresolved findings.

The compiled `hashes.json` is byte-identical to `reviews/exam-4/hashes-astra-r7.json` and matches `exams/exam-4/README.md`. Against my round 3 (`20175a72…`), the only item hash that changed is `exam-4-q12`. The content commit is `f512bd7`, which rewrites the Q12 stem, all four options, `runner_up`, `option_evidence`, the `misconception_tags`, the explanation and the fingerprint concept. The README's reading-load and exam-hash rows change with it, and `page-proof.md` gains a note on the batch round 1 change.

### Build and solve order (P7–P11)

1. I checked out `9f84c84` on branch `review/opus-r4-4`. I compiled and rendered exam-4 in the Debian TeX container, and the render check reported 0 failures. I then built the bundle with `uv run apcy council bundle exam-4 --stage opus`.
2. I read the whole of Section I (pp. 1–22) and Section II (pp. 1–19) as text from the bundle booklets. I solved Q12 from `section-i.pdf` p. 4.
3. I saved `build/review-bundle/exam-4/opus/solve-table.yaml` with the answer and its reasoning (sha256 `bdf9a839ad7677f6cb3888bc2cae31e5fba0b8b5253db4bf49f2fb2c620d134a`), and kept a copy in my scratchpad.
4. Only after that did I open the following. I changed no solve afterwards.
   - `key.csv` and the answer key;
   - `exams/exam-4/items/q12.yaml` and its diff in `f512bd7`;
   - the explanations;
   - finding `batch-astra-r1-08` in `reviews/batch/astra-r1.md`;
   - the ledger.
5. `reviews/exam-4/disputes.md` does not exist, and I have no open Opus findings on this exam.

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 12 | `exam-4-q12` | `bc63e151572b` | A | A | yes | `agree` | - |

**Agreement:** my saved answer equals the key. The 59 unchanged items keep their earlier Opus full solves at unchanged hashes. All of those agreed with the key.

### Decisive evidence for the solve (recorded before the key)

**Q12 (A).** The stem rules out the other grounds for closer monitoring:

- exposure, because the files are equally accessible;
- recoverability, because each is backed up nightly;
- service impact, because a day's loss delays no sailing;
- price, because monitoring costs the same for every file.

What remains is data sensitivity. The deck codes file holds the keypad codes for the crew-only doors, so its disclosure or alteration compromises physical access. Size (B), the rate of routine edits (C) and age (D) do not make a file more sensitive or more attractive to attack. One defensible answer, with no tie.

### FRQ: carried over

The FRQ hash is unchanged since Opus round 1, so my round-1 full solve (14/14 before and after the guidelines) carries over (P34). `apcy frq check exams/exam-4/frq.yaml` passes, with 3 script-verified points and 11 judgment-only.

## Scores

| Criterion | Score | Findings that lowered it |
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
| **Overall** (minimum of 1–9) | **100** | - |

### Basis for each score

**C1 (100).**
- Q12 has exactly one defensible option, and my saved answer equals the key.
- Every fact in the stem, the explanation and the evidence lines is true of the printed scenario.
  - "Losing any file for a day would not delay sailings" is the stem's own premise.
  - "Backed up like the others" restates "each is backed up nightly".
- The item is `kind: none`. It is a judgement about which file warrants monitoring, not a disguised computation. `apcy verify exams/exam-4` reports 11 script-verified and 49 conceptual items, the same split as round 3.

**C2 (100).**
- LO 5.6.B ("choose data or application monitoring based on cost, value and classification") and EK 5.6.B.2 ("sensitive or critical applications and data attract more attacks and warrant closer monitoring") fit the key directly. Both are at depth `taught`.
- The new version tests the sensitivity half of the EK, where the old version tested the criticality half. Both halves are inside the EK, so the change keeps the item within the index.
- Skill 3.B ("pick approaches for spotting attacks that suit the situation") matches the task, which is choosing where to apply monitoring.
- `ai_support: none` is true of the item.
- `difficulty: medium` and `est_seconds: 72` are unchanged and still honest. The student must notice that the stem rules out exposure, backup and service impact, and then reject three attributes that are concrete but irrelevant. The new stem has 120 words of stem and options against the old 111. That is still within a 72-second read.
- `apcy blueprint conform --complete` is ok for exam-4 alone and for all five exams together.

**C3 (100).**
- Each distractor names a plausible but wrong reason to prioritise a file:
  - B, size;
  - C, the rate of routine edits;
  - D, age.
- Each distractor is decidably wrong, because none of those attributes makes a file sensitive and the stem rules out every other difference.
- C is the strongest distractor, and `runner_up: C` is sound.
- All four options share the frame "The <file> because <reason>", with no closing period. That matches the form's convention for noun-phrase options.
- The lengths are 54, 57, 62 and 60 characters. The key is the shortest option, so length gives it no cue.
- The stem never uses the word "sensitive". The key's rationale has to be inferred from what the codes open.
- The four `option_evidence` lines are true and specific.
- `size-as-sensitivity` and `age-as-sensitivity` name the errors in B and D. `edit-rate-as-impact` kept its old name. It still describes the error C invites, which is reading a busy file as one with higher stakes, so I take no deduction (see Observations).
- `apcy keys check --complete` is ok for exam-4 and for all five exams. The key grid stays 15/15/15/15. The keys of Q10–Q14 are B, B, A, B, D, so there is no run.

**C4 (100).**
- `apcy dupes` reports 385 items and 70 FRQ parts, with 0 failing, 0 waived, 0 reported and 0 leak candidates. I read both `build/dupes.md` and `build/leaks.md`.
- Within the exam, no other item turns on door codes or a sensitivity-based monitoring choice:
  - Q20 classifies PII for publication;
  - Q55 is about storing and retrieving dome passwords.
- Neither gives away Q12, and Q12 gives neither away.
- The fingerprint (`compare` / `closer-monitoring-for-sensitive-data` / `scenario-fact` / `forward`) and `scenario: ferry-file-priority` describe the item as drafted.

**C5 (100).**
- I re-read the whole of Section I (pp. 1–22) and Section II (pp. 1–19) at this build.
- Counts, timings and weights reconcile with `specs/exam-format.md`: 60 MCQ in 80 minutes, a 10-minute break and 1 FRQ in 50 minutes.
- `exams/exam-4/README.md` matches the build:
  - The reading load is 6,448 words. It rose by 9 from 6,439, which matches the +9 words I counted in Q12's stem and options.
  - The time estimate stays at 4,048 s, which is under the 4,400 s cap.
  - All the count tables are unchanged, because Q12 keeps its unit, topic, LO, skill, stimulus type, difficulty and key.
  - The exam, manifest and FRQ hashes are correct, and `tests/test_exam_readme.py exam-4` passes.
- Gates:
  - `apcy blueprint check`: ok (5 blueprints).
  - `apcy blueprint conform --complete` over all five exams: ok, with the batch reading-load mean checked.
  - `apcy keys check --complete` over all five exams: ok.
  - `apcy validate` over all five exams: ok.
  - `apcy compile exams/exam-4 --check`: ok.

**C6 (100).** The FRQ is unchanged, my round-1 solve carries over and `apcy frq check` passes.

**C7 (100).**
- I grouped the whole exam again by LO, task shape, evidence, direction, scenario and misconception. Q12 is the only 5.6.B item in Section I.
- Q10–Q12 are three nearby choices about detection or monitoring, each with a different decision:
  - Q10, a detection method under a budget and a threat profile (3.5.C);
  - Q11, console-alert arithmetic (4.4.B);
  - Q12, which asset warrants monitoring when cost is equal (5.6.B).
- The new Q12 dropped all cost reasoning, so it shares less with Q10 and Q11 than before.
- The key letters do not follow content patterns.

**C8 (100).**
- I viewed both changed pages at 150 dpi (1241×1754 PNG).
- `section-i.pdf` p. 4: Q11's table and options, Q12 and Q13 lay out cleanly. Q12's stem runs to five lines. No option wraps or clips, the rules and numbering are intact, and the lower half of the page is white space as before.
- `explanations.pdf` p. 3: the Q12 explanation is one student-facing paragraph followed by four per-option lines that match `option_evidence`. It contains no production terms.
- I recomputed all 68 `pages.json` digests the way the renderer does (whole-document `pdftotext -layout -eol unix`, split on form feeds) and found 0 mismatches.
- Against my round-3 inventory, exactly these two pages changed digest, and no page was added or removed. The page counts are 22, 19, 1, 2, 16, 7 and 1. The current inventory equals the one in Astra round 7's ledger entry.

**C9 (100).**
- `make check` was not run, under step 4a (the light-verification ruling) and this round's instruction. No `verified-content` or `verified-guard` status is published on `9f84c84` yet. The orchestrator runs the full local gate on the PR before merging, and this C9 score relies on that gate.
- `make setup` ran cleanly.
- I ran every `apcy` command in `exams/exam-4/README.md` from the repository root:
  - `apcy validate`, `apcy verify` (11/49), `apcy blueprint conform --complete`, `apcy keys check --complete`, `apcy compile` and `apcy compile --check` are all ok;
  - `tests/test_exam_readme.py exam-4` passes.
- `apcy registry check`, `apcy lint safety` and `apcy lint style` pass, and the style lint warns only on fixtures.
- `apcy guard` fails in my worktree only on my own untracked, git-ignored rendered PDFs under `build/`. On a clean `git archive` export of `9f84c84` it passes.
- The `page-proof.md` addition is accurate. It says the changed pages are Section I 4 and explanations 3, with page counts unchanged, and I confirmed both.
- Identifiers stay fictional ("Lowbell Ferry"), and the content stays defensive and introductory.

## Findings

No new findings. I have no earlier open or disputed Opus findings on exam-4. opus-r1-01 to opus-r1-03 were closed as `fixed` in round 2, and rounds 3 and 4 add none.

### Checks requested for batch-astra-r1-08 (after the solve)

**The old decision is gone.** The finding was that old Q12 and Exam 1 FRQ E(iii) both rank a file whose corruption can halt transport above material that is quickly rebuilt. I compared the two versions of Q12:

- Old Q12 keyed "the clearance list because service depends on its accuracy" against three rebuildable files.
- New Q12 removes that contrast. It states that losing any of the four files for a day would not delay sailings, and it keys sensitivity (the door codes).

The service-impact contrast that Astra matched to E(iii) is therefore no longer in the item.

**No new collision at P20 or rule 1.3.** I compared new Q12 with every other 5.6.B item and part in the batch, masking names and numbers:

- **Exam 1 q58 (5.6.B.3):** fills gaps in monitoring across regulated data classes. This is a different decision.
- **Exam 1 E(iii) (5.6.B):** a multi-factor plan. The student chooses a file set, a method and an alert condition. The justification must cover the incident, sensitivity *and* operational value, and the cost against the review hours. The chosen set is both sensitive and critical, and the rejected set is public and replaceable. Q12 isolates one principle, sensitivity, with criticality and cost held equal, against three attributes that do not bear on sensitivity. The decision differs after masking. What the two share is the EK's general principle, not a choice.
- **Exam 2 q50 (5.6.B.3):** which events to log and alert on under a classification clause. This is a different decision.
- **Exam 3 q21 (5.6.B.1):** DLP coverage under a budget. This is a different decision.
- **Exam 5 q55 (5.6.B.1–.2):** monthly cost totals for monitoring the files critical to production. That is criticality plus arithmetic, which is a different decision.

**Nearest neighbour outside the LO row (not a finding).** Exam 3 q47 (4.4.B) chooses two of four devices for hybrid detection, at equal exposure and cost. Its key pairs a critical device with a sensitive one, and its explanation says the private injury reports on club-ws "warrant closer monitoring even though paper forms could cover an outage." New Q12 rehearses the sensitivity half of that reasoning, with outage impact ruled out.

- The two items sit on different LOs.
- q47 requires combining two criteria to choose a pair. Q12 asks for one choice that rejects irrelevant attributes.
- I judge that the difference survives masking, and I record no finding.
- The batch stage may want to note this pair when it redoes the cells the change touches.

I found no other door-code or monitoring-priority overlap (`grep` over all five exams): Exam 1 q41 uses a shared door code as a weak access control, and Exam 5 q06 treats door codes as private file contents in a read-permission question. Neither asks Q12's decision.

### Observations (no deduction)

- **Tag name.** `misconception_tags` keeps `edit-rate-as-impact` from the old version, while the other two tags were renamed to `-as-sensitivity`. The tag still names the error C invites (reading a busy file as one with higher stakes), so it meets rule 3.10. `edit-rate-as-sensitivity` would match its siblings if the item is touched again.
- **Item ease.** B (largest) and D (oldest) are the weakest distractors. They carry over unchanged from the version every stage accepted, and each names a common novice error about what to protect. The item sits at the easy end of `medium`, which is still defensible given what the stem has to rule out.

## Coverage

| Document | Pages | Read | Viewed at 150 dpi |
|---|---|---|---|
| `section-i.pdf` | 22 | 1–22 (text); Q12 solved | 4 |
| `section-ii.pdf` | 19 | 1–19 (text) | - |
| `explanations.pdf` | 16 | 3 | 3 |
| `answer-key.pdf` | 2 | 1 (key row for Q12) | - |
| `answer-sheet.pdf`, `scoring-guidelines.pdf`, `score-worksheet.pdf` | 9 | digests unchanged since round 3; not re-viewed | - |

- **Records read after the solve:**
  - `key.csv` and `answer-key.pdf` p. 1;
  - `exams/exam-4/items/q12.yaml`, with its diff in `f512bd7`;
  - `exams/exam-4/README.md` and the `page-proof.md` diff;
  - `batch-astra-r1-08` and the batch report's own comparison notes;
  - Exam 1 `frq.yaml` E(iii);
  - the 5.6.B items of exams 1, 2, 3 and 5;
  - Exam 3 q47, Exam 1 q41 and Exam 5 q06;
  - `reviews/exam-4/opus-r3.md` and the ledger, for format and the page inventory.
- **Not opened:**
  - the course and exam description;
  - any discovery, screenshot or third-party material;
  - `audits/`, `bluebook-refs/` and `clones/`;
  - any later-stage report (`fable-r1.md`, `fable-r2.md`);
  - Astra round 7's report.
- **Not run:**
  - `make check` (step 4a and this round's instruction), with no statuses yet published on `9f84c84`;
  - the ENV-PDF `qualify-pdf.sh` step, for which the rendering container stood in.
- **Not re-solved:** the 59 unchanged items and the FRQ, whose hashes are unchanged since my earlier full solves.

## Ledger entry

Appended to `reviews/exam-4/ledger.yaml`:
- Q12 at its current hash, with `full_solve: true`.
- Every score set to 100, with no findings.
- 68 `pages` rows copied from `build/exam-4/pdf/pages.json`.

The hashes file is `reviews/exam-4/hashes-opus-r4.json`, a byte copy of `build/exam-4/hashes.json`.
