# Council review: exam-4, Opus round 3

## Header

| Field | Value |
|---|---|
| Exam | `exam-4` |
| Stage | `opus` |
| Round | 3 |
| Reviewer model | `claude-opus-5-5` |
| Date | 2026-12-20 |
| `exam_hash` | `20175a72846eccaf9c03013ab8d4460a6a024bce6a0b270438a9faa6585893af` |
| `frq_hash` | `7fc91b8c15c007df84e46e7274bd367ae2ac9f4bea0229145e1a740bb108be8a` (unchanged since Opus round 1) |
| Source commit | `5c6dbf1e0b185553373dd6e0562b5907f0d539ab` |
| Scope | `changed` (ruling R16): items q28 and q43. Criteria 1–9 and Overall. Criterion 8 covers `section-i.pdf` pp. 9 and 15 and `explanations.pdf` pp. 7 and 11. |

`uv run apcy council next exam-4` at this build returned stage `opus`, scope `changed` with items `exam-4-q28` and `exam-4-q43`, criteria 1–9 and Overall, and `criterion_8.scope: changed` with the four pages above. It listed no removed pages and no unresolved findings. The compiled `hashes.json` matches `exams/exam-4/README.md` and is byte-identical to `reviews/exam-4/hashes-astra-r6.json`. The only content commit since my round 2 (`44ad9fce…`) is `9c078cb`. It adds a final period to every option of Q28 and Q43, and it rewrites the option B evidence lines of both items without the word "stem". The README hash row changes with it.

### Build and solve order (P7–P11)

1. I checked out `5c6dbf1` on branch `review/opus-r3-4`. I compiled and rendered exam-4 in the Debian TeX container, and the render check reported 0 failures. I then built the bundle with `uv run apcy council bundle exam-4 --stage opus`.
2. I read Q28 and Q43 from the bundle's `section-i.pdf` (pp. 9 and 15).
3. I solved both items from the booklet. I saved `build/review-bundle/exam-4/opus/solve-table.yaml` with each answer and its reasoning (sha256 `67cdd4a2cf2cc98f47b0f4bb5302210b41fa9dcef9d9d9e3350eacdb2dbcc6e5`), and a copy is in my scratchpad.
4. Only after that did I open `key.csv`, the two item records and their diff, the explanations, and the ledger. I changed no solve afterwards.
5. `reviews/exam-4/disputes.md` does not exist, and I have no open Opus findings on this exam.

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 28 | `exam-4-q28` | `9ecf51fc0eb7` | A | A | yes | `agree` | - |
| 43 | `exam-4-q43` | `67e90b48dd0b` | A | A | yes | `agree` | - |

**Agreement:** both saved answers equal the key. The 58 unchanged items keep their earlier Opus full solves at unchanged hashes. All of those agreed with the key.

### Decisive evidence for each solve (recorded before the key)

- **Q28 (A).** The tool is symmetric, so the clinic must hold the same shared key. The weakness is that the key travels in the same email as the ciphertext. A keeps the encryption and moves the key to a separate channel. B leaves the key with the file, and a longer key changes nothing about that. C is impossible with one shared key. D gives up confidentiality.
- **Q43 (A).** Under DAC the owner grants access at their own discretion, with no outside approval, and an administrator can still override the grant. B describes MAC (an administrator assigns matching levels), C describes RBAC and D describes rule-based (time) control.

### FRQ: carried over

The FRQ hash is unchanged since Opus round 1, so my round-1 full solve (14/14 before and after the guidelines) carries over (P34). `apcy frq check exams/exam-4/frq.yaml` and `apcy frq gate` both pass, with 3 script-verified points and 11 judgment-only.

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
- Each item has exactly one defensible option, and my saved answer equals the key on both.
- I checked the edited evidence lines against the item text:
  - Q28 B now reads "The weakness is that the key travels with the file, and a longer key does not change that." That is true of the printed scenario.
  - Q43 B now reads "…not the discretionary model Marblebrook Maps uses." The question states that Marblebrook Maps uses discretionary access control, so the line is true.
- Both items are `kind: none`, and both are classification or best-fit judgements rather than disguised computations. `apcy verify exams/exam-4` reports 11 script-verified and 49 conceptual items, the same split as round 2.

**C2 (100).**
- Neither item's LO, EKs, skill, difficulty or `est_seconds` changed. I verified them in round 2: q28 maps to 5.3.A.2 and .4, and q43 maps to 5.2.C.4, all at depth `taught`.
- `apcy blueprint conform --complete exams/exam-4` is ok.

**C3 (100).**
- Every option in both items is now a full sentence ending in a period. That matches the form's convention: every other item whose options are sentences ends them with periods, and the options without periods are all noun phrases (for example Q12, Q23, Q34, Q39, Q44, Q46 and Q48) or command and row labels (Q2, Q5, Q14, Q18, Q47).
- Each period adds one character to every option, so the length ratios are effectively unchanged. Neither key is the unique longest option.
- The `runner_up`, `judgment`, `misconception_tags` and A, C and D evidence lines are unchanged. The two rewritten B lines are true and specific.
- `apcy keys check --complete exams/exam-4` is ok, and `apcy lint style` warns only on fixtures.

**C4 (100).**
- `apcy dupes` reports 385 items and 70 FRQ parts, with 0 failing, 0 waived, 0 reported and 0 leak candidates.
- The edits add no new fact or label. Q28 B and Q43 B now restate only what each question already says, so no new leakage pair is possible.

**C5 (100).**
- I re-read the whole of Section I (pp. 1–22) at this build.
- Counts, timings and weights are unchanged and reconcile with `specs/exam-format.md`: 60 MCQ in 80 minutes, a 10-minute break and 1 FRQ in 50 minutes.
- `exams/exam-4/README.md` matches the build:
  - The reading load stays at 6,439 words, because periods add no words. The time estimate stays at 4,048 s.
  - All count tables match, and the key grid is 15/15/15/15.
  - The exam, manifest and FRQ hashes are correct, and `tests/test_exam_readme.py exam-4` passes.
- Gates:
  - `apcy blueprint check`: ok (5 blueprints).
  - `apcy blueprint conform --complete exams/exam-4`: ok.
  - `apcy keys check --complete exams/exam-4`: ok.
  - `apcy validate exams/exam-4`: ok.
  - `apcy compile exams/exam-4 --check`: ok.

**C6 (100).** The FRQ is unchanged, my round-1 solve carries over and the FRQ gates pass.

**C7 (100).**
- In the whole-exam re-read I found the same grouping as round 2. The edits change punctuation and one evidence clause each, and they introduce no repeated decision, formulaic stem or new option pattern.
- The key letters are unchanged.

**C8 (100).**
- I viewed the four changed pages at 150 dpi (1241×1754 PNG): `section-i.pdf` pp. 9 and 15, and `explanations.pdf` pp. 7 and 11.
- On those pages:
  - Every Q28 and Q43 option ends with a period, and no option wraps or clips.
  - The Q25–27 set on p. 9 keeps its header and rules.
  - The Q28 and Q43 explanations are student-facing. Each has one paragraph and four per-option lines, and no line contains "stem" or any other production term.
  - The per-option lines match the item records.
- I recomputed all 68 `pages.json` digests the way the renderer does (whole-document `pdftotext -layout -eol unix`, split on form feeds) and found 0 mismatches.
- Against my round-2 inventory, exactly these four pages changed digest, and no page was added or removed.

**C9 (100).**
- `make setup && make check` were not run, under step 4a (the light-verification ruling). They are covered by the verified-content and verified-guard statuses published on `5c6dbf1e0b185553373dd6e0562b5907f0d539ab`.
- I ran every `apcy` command in `exams/exam-4/README.md` from the repository root:
  - `apcy validate`, `apcy verify` (11/49), `apcy blueprint conform --complete`, `apcy keys check --complete`, `apcy compile` and `apcy compile --check` are all ok.
  - `tests/test_exam_readme.py exam-4` passes.
- `apcy registry check`, `apcy lint safety` and `apcy lint style` pass, and the style lint warns only on fixtures.
- `apcy guard` fails only on my own untracked rendered PDFs under `build/`. That is the same local artifact as in round 2, not an exam defect.
- Identifiers stay fictional, and the content stays defensive and introductory.

## Findings

No new findings. I have no earlier open or disputed Opus findings on exam-4: opus-r1-01 to opus-r1-03 were closed as `fixed` in round 2.

The round-2 observation on Q28's option B evidence line ("The stem's weakness…") is resolved. The line no longer uses test-maker vocabulary.

## Coverage

| Document | Pages | Read | Viewed at 150 dpi |
|---|---|---|---|
| `section-i.pdf` | 22 | 1–22 (text); Q28 and Q43 solved | 9, 15 |
| `explanations.pdf` | 16 | 7, 11 | 7, 11 |
| `section-ii.pdf`, `answer-sheet.pdf`, `answer-key.pdf`, `scoring-guidelines.pdf`, `score-worksheet.pdf` | 30 | unchanged digests since round 2; not re-viewed | - |

- **Records read after the solves:**
  - `key.csv`;
  - `exams/exam-4/items/q28.yaml` and `q43.yaml`, with the diff in `9c078cb`;
  - `exams/exam-4/README.md`;
  - `reviews/exam-4/opus-r2.md`;
  - the ledger, for its structure.
- **Not opened:**
  - the course and exam description;
  - any discovery, screenshot or third-party material;
  - `audits/`, `bluebook-refs/` and `clones/`;
  - any later-stage report, including `fable-r1.md`.
- **Not run:**
  - `make setup && make check` (step 4a);
  - the ENV-PDF `qualify-pdf.sh` step, for which the rendering container stood in.
- **Not re-solved:** the 58 unchanged items and the FRQ, whose hashes are unchanged since my earlier full solves.

## Ledger entry

Appended to `reviews/exam-4/ledger.yaml`:
- Q28 and Q43 at their current hashes, with `full_solve: true`.
- Every score set to 100, with no findings.
- 68 `pages` rows copied from `build/exam-4/pdf/pages.json`.

The hashes file is `reviews/exam-4/hashes-opus-r3.json`, a byte copy of `build/exam-4/hashes.json`.
