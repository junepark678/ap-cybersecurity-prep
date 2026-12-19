# Practice Exam 4: Fable review, round 2

## Header

| Field | Value |
|---|---|
| Exam | `exam-4` |
| Stage | `fable` |
| Round | 2 |
| Reviewer model | `claude-fable-5-2` |
| Date | 2026-12-20 |
| Commit reviewed | `a5d6c5be495471c97e339a1917cf0bf61ee06e6d` |
| `exam_hash` | `20175a72846eccaf9c03013ab8d4460a6a024bce6a0b270438a9faa6585893af` |
| `frq_hash` | `7fc91b8c15c007df84e46e7274bd367ae2ac9f4bea0229145e1a740bb108be8a` (unchanged since round 1) |
| `manifest_hash` | `a06c82c3c39ca3f2e12aa79adbf77b68b3a4c57ce327db11c76c01c7779782b6` (unchanged since round 1) |
| Scope | `changed` (ruling R16): items `exam-4-q28` and `exam-4-q43`, criteria 1 to 9 and Overall, and criterion 8 over all 68 pages of the seven documents |

`uv run apcy council next exam-4` named stage `fable`, scope `changed`, items `exam-4-q28` and `exam-4-q43`, all ten score keys, `criterion_8.scope: all` with 68 pages, and the unresolved findings fable-r1-01 and fable-r1-02. The `exam_hash` in `build/exam-4/hashes.json` equals the one above and the one in `exams/exam-4/README.md`.

**Result: cleared at this stage.** Both round-1 findings are fixed, both changed items hold, and every score is 100.

Order of work (P7 to P11):

1. Checked out `a5d6c5b` on `review/fable-r2-4`, compiled and rendered in the Debian TeX container (42 render checks, 0 failures), and built the bundle with `uv run apcy council bundle exam-4 --stage fable`.
2. Read Q28 and Q43 from the bundle's `section-i.pdf` (pages 9 and 15, as text and as 150 dpi images).
3. Saved both answers with reasoning and evidence in `build/review-bundle/exam-4/fable/solve-table.yaml` (sha256 `6305a293ebd5e7bbd668e63989f9bc957493c5c311dd2b9cb53ece978f43c991`). The file was not changed afterwards.
4. Only then opened my round-1 report, the ledger, the two item records and their diff, `sealed/` and the gate output.

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 28 | `exam-4-q28` | `9ecf51fc0eb7` | A | A | yes | `agree` | - |
| 43 | `exam-4-q43` | `67e90b48dd0b` | A | A | yes | `agree` | - |

Reasoning recorded before the key:

- **Q28 (A).** The tool is symmetric, so one shared key both encrypts and decrypts. The weakness the scenario states is that the key travels in the same email as the encrypted file. A keeps the encryption and moves the key to a separate channel, so the thread no longer holds both. B leaves the key beside the file, and key length does nothing for a key that is disclosed. C cannot work with a symmetric tool, because a different key does not decrypt the file. D removes the protection.
- **Q43 (A).** Under discretionary access control the owner grants access without outside approval, and an administrator can still override the setting. B describes mandatory access control (an outside authority assigns matching levels). C describes role-based access control. D describes rule-based access control (a time rule checked first).

The other 58 items and the FRQ keep their round-1 full solves (P34). A comparison of `reviews/exam-4/hashes-fable-r1.json` with this build shows that only the hashes of Q28 and Q43 changed, and `frq_hash` is the same. No FRQ part is in scope, so there is no FRQ row. Neither changed item is computable (`verification.kind: none`), and both truly rest on judgment or recognition, so P12 adds nothing to recompute.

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
| Overall | 100 | lowest of 1 to 9 |

What each score rests on:

- **C1.** Both saved answers equal the key, each item has one defensible option, and the explanations state nothing false of the printed text. `apcy validate` and `apcy verify exams/exam-4` pass (11 script-verified, 49 conceptual). The change added eight final periods and reworded two evidence lines, so no fact or key moved.
- **C2.** Q28 traces to EK 5.3.A.2 and 5.3.A.4 (decryption with the appropriate key, and one shared key in a symmetric system). Q43 traces to EK 5.2.C.4, which states both halves of the key: the owner chooses, and administrators can override. Both are tagged `depth: taught` in `specs/framework/unit-5.yaml`, which is unchanged since round 1. Skill, difficulty and `ai_support: none` are unchanged and still honest. `apcy blueprint conform --complete` passes.
- **C3.** Each distractor is plausible and decidably wrong (see the reasoning above). The options of each item stay parallel: Q28 has four imperative sentences of 81 to 88 characters, Q43 four declarative sentences of 83 to 92, and the key is the longest in neither. Across the form the key is the unique longest option in 5 of 60 items, each letter is the key 15 times, and the only runs are CCC (Q5 to Q7) and DDD (Q51 to Q53), all as in round 1. `apcy keys check --complete` and `apcy lint style` pass.
- **C4.** `apcy dupes` reports 0 failing, 0 waived, 0 reported pairs and 0 leak candidates over 385 items and 70 FRQ parts, and `build/dupes.md` and `build/leaks.md` hold no Exam 4 entry. The change touches punctuation and two evidence lines, so no leakage pair or fingerprint moved.
- **C5.** `tests/test_exam_readme.py exam-4` exits 0: 60 questions, 16 in 5 sets, units 7/10/13/14/16, skills 19/23/18, difficulty 14/31/15, keys 15 each, reading load 6,439 words and 4,048 seconds all match the files. Only the Exam hash row of the README changed since round 1. Directions, timings and weights on the rendered pages agree with round 1.
- **C6.** `frq.yaml` and `frq_hash` are unchanged, so my round-1 full solve and 14 of 14 stand. `apcy frq check` passes (3 script-verified, 11 judgment-only). I read all 19 Section II pages and all 7 scoring-guideline pages again for criterion 8 and saw nothing that differs from round 1.
- **C7.** 59 distinct LOs across 60 items, as before. Fingerprints, scenarios and misconception tags of Q28 and Q43 are unchanged, and the key letters did not move.
- **C8.** All 68 pages seen at 150 dpi. The four changed pages carry the fixes and nothing else moved on them: no reflow, no new line break, no clipping. The seven LaTeX logs hold no overfull or underfull box. A word search of every `explanation`, `option_evidence` and `runner_up.why` field finds no item-writing vocabulary.
- **C9.** Gate results are under Coverage. The punctuation convention now holds across the form without exception.

## Findings

No new finding. The two earlier findings, restated with their new statuses (P30):

### fable-r1-01

- **Criterion:** 8
- **Severity and deduction:** Minor, 1 in round 1. Now 0.
- **Location:** `exams/exam-4/items/q28.yaml` and `q43.yaml`, `option_evidence.B`. Printed in `explanations.pdf` on pages 7 and 11.
- **Rule:** 6.5.
- **Finding in round 1:** both evidence lines addressed the student with the item-writing word "stem".
- **Opened to verify now:** the diff of both records from `32b8b31` to `a5d6c5b`, both fields at this commit, and the rendered pages 7 and 11. Q28 B reads "The weakness is that the key travels with the file, and a longer key does not change that." Q43 B reads "Levels set by an outside administrator describe mandatory access control, not the discretionary model Marblebrook Maps uses." A word search of all 60 explanations, 240 evidence lines and the runner-up notes for "stem", "distractor", "item" and "keyed" returns no hit. Both lines are true of the printed scenario and name it directly. The drafter adopted my candidate wording, and I reviewed it as any other change (P18, P26).
- **Status:** `open` to `fixed`.

### fable-r1-02

- **Criterion:** 9
- **Severity and deduction:** Minor, 1 in round 1. Now 0.
- **Location:** `exams/exam-4/items/q28.yaml` and `q43.yaml`, options A to D. Printed in `section-i.pdf` on pages 9 and 15.
- **Rule:** none numbered (P15, criterion 9).
- **Finding in round 1:** the eight options were complete sentences printed with no final period, unlike the 39 items whose sentence options end with one.
- **Opened to verify now:** both records, the rendered pages 9 and 15, and the same script over the `options` of all 60 records. All eight options now end with a period. The form has 41 items with a period on all four options, 19 with none and no mixed item. I read the 19 sets without periods again (Q2, Q5, Q7, Q8, Q12, Q14, Q15, Q16, Q18, Q23, Q31, Q34, Q35, Q39, Q44, Q46, Q47, Q48 and Q50): every one is a command, a row list, a value or a fragment, and none is a complete sentence. Q43 B no longer reads as cut off after "the file's". The periods cue nothing, because all four options of each item carry them.
- **Status:** `open` to `fixed`.

`reviews/exam-4/disputes.md` does not exist, so there is no dispute entry to resolve.

## Coverage

Criterion 8, and which P33 case applied: my round-1 ledger entry does hold a page inventory of 68 rows. Compared with this build's `pages.json` it gives four changed pages (`section-i.pdf` pages 9 and 15, `explanations.pdf` pages 7 and 11) and no removed page. `council next` still scoped all 68 pages, for a different reason: criterion 8 stood at 99 in my round 1, and `tools/apcy/council.py` scopes every page when the latest round of the stage left criterion 8 below 100 (P34, a criterion not at 100 is scored again). I followed the listing and inspected all 68 pages, which includes the four changed ones.

| Material | Coverage |
|---|---|
| `section-i.pdf` | pages 1 to 22 inspected at 150 dpi. Q28 and Q43 solved from pages 9 and 15 |
| `section-ii.pdf` | pages 1 to 19 inspected: sources S1 to S6 on pages 1 to 5, response pages A(i) to E(iii) on pages 6 to 19 |
| `answer-sheet.pdf` | page 1 inspected: rows 1 to 60, four circles each |
| `answer-key.pdf` | pages 1 and 2 inspected, and all 60 keys compared with the records |
| `explanations.pdf` | pages 1 to 16 inspected. Pages 7 and 11 compared line by line with the records of Q28 and Q43 |
| `scoring-guidelines.pdf` | pages 1 to 7 inspected |
| `score-worksheet.pdf` | page 1 inspected |
| Records | `items/q28.yaml` and `items/q43.yaml` in full, the diff of `exams/exam-4` from `32b8b31` to `a5d6c5b` (those two records and one README hash row), the options, keys, explanations and evidence lines of all 60 records by script, `README.md` |
| Clean references | `specs/framework/unit-5.yaml` (EK 5.2.C.4, 5.3.A.2, 5.3.A.4). `specs/` and `docs/clean-room/` are unchanged since round 1 |

That is 68 of 68 pages. The seven PDFs in the bundle are byte-identical to `build/exam-4/pdf/`, and the 68 page hashes in the ledger round are the rows of `build/exam-4/pdf/pages.json` from this build. The 64 pages outside the four changed ones carry the same hashes as in my round-1 inventory.

Commands run at `a5d6c5b` and their results:

| Command | Result |
|---|---|
| Compile and render in the PDF container | 42 render checks, 0 failures |
| `uv run apcy council next exam-4` | stage `fable`, scope `changed`, 2 items, 68 pages, 2 unresolved findings |
| `uv run apcy validate exams/exam-4` | ok |
| `uv run apcy verify exams/exam-4` | ok, 11 script-verified, 49 conceptual |
| `uv run apcy blueprint conform --complete exams/exam-4` | ok (notice: reading-load mean not checked with 1 of 5 exams) |
| `uv run apcy keys check --complete exams/exam-4` | ok |
| `uv run apcy compile exams/exam-4 --check` | ok |
| `uv run apcy frq check exams/exam-4/frq.yaml` | passes, 3 script-verified, 11 judgment-only |
| `uv run apcy blueprint check` | ok, 5 blueprints |
| `uv run apcy lint style` | passed, 3 warnings, all in fixtures |
| `uv run apcy lint safety` | passed |
| `uv run apcy registry check` | passed |
| `uv run apcy dupes` | 0 failing, 0 waived, 0 reported, 0 leak candidates |
| `uv run python tests/test_exam_readme.py exam-4` | exit 0, every README count and hash matches |
| `uv run pytest -q tests/test_exam_readme.py` | 7 passed |
| `TARGET=exam EXAM=exam-4 bash .github/qualify-pdf.sh` in the PDF container with a fresh `/out` | exit 0, `sha256sum -c SHA256SUMS` 77 of 77 OK, seven PDFs byte-identical to the reviewed build |

Not run, and why:

- `make setup && make check`: not run, under step 4a of the council instructions. Criterion 9 relies on verified-content/guard published on `a5d6c5b`. I did not query those statuses. The orchestrator confirms them before merge.
- `uv run apcy guard` reports only the rendered PDFs under my untracked `build/` directory (every line is under `build/`). `git status` was clean before I wrote the review files. This is an artifact of rendering locally, as in round 1.
- No mutation or permutation sweeps, under step 4a.

Process disclosures:

- After my solves, page inspection and gate runs were done, I read the first 40 lines of `reviews/exam-4/opus-r3.md` and the Opus round-3 ledger entry to match the format of a changed-scope round. They show Opus's answers to Q28 and Q43, which equal mine. Neither changed a solve, a score or a status.
- I read the finding summaries of the earlier Astra and Opus rounds when I listed the ledger rounds. None concerns Q28 or Q43 at this hash.

Nothing in scope was left uncovered.

## Ledger entry

One round appended to `reviews/exam-4/ledger.yaml`:

```yaml
- stage: fable
  reviewer_model: claude-fable-5-2
  date: '2026-12-20'
  exam_hash: 20175a72846eccaf9c03013ab8d4460a6a024bce6a0b270438a9faa6585893af
  scores: {'1': 100, '2': 100, '3': 100, '4': 100, '5': 100, '6': 100, '7': 100, '8': 100, '9': 100, overall: 100}
  covered_items:
  - {id: exam-4-q28, hash: 9ecf51fc0eb756996f73fa8b4fe930a6d64b5c5d00a2310e980bf5e9605548bd, full_solve: true}
  - {id: exam-4-q43, hash: 67e90b48dd0bc05b8d6dcf1031fd0707f7778a7a21927eab5704871dd38bb99a, full_solve: true}
  findings:
  - {id: fable-r1-01, status: fixed, item: exam-4-q28, criterion: '8', summary: Evidence lines B of Q28 and Q43 now name the scenario and no longer use the item-writing word 'stem'}
  - {id: fable-r1-02, status: fixed, item: exam-4-q28, criterion: '9', summary: All eight options of Q28 and Q43 now end with a period, so every sentence option on the form does}
  report: reviews/exam-4/fable-r2.md
  pages: the 68 rows of build/exam-4/pdf/pages.json
```
