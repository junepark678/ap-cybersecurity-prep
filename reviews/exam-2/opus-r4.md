# Exam 2 Opus review, round 4

## Header

| Field | Value |
|---|---|
| Exam | exam-2 |
| Stage | opus |
| Round | 4 |
| Reviewer model | claude-opus-5-5 |
| Date | 2026-12-20 |
| exam_hash | `2b7f15794d9012e05d16890c027bb057a6ae11fe26d55c263e34dcdeff50e8c4` |
| Scope | changed (ruling R16): exam-2-q60; criteria 5, 7 and 9 for the whole exam (P32); criterion 8 on explanations.pdf page 15 (P33), no removed pages |
| Source | commit e3f0ae043867cfebb7dc322ebb745131b58d7900 on branch `review/opus-r4-2`, rendered in the container (`render-container.sh`, render check 0 failures) |
| Review brief | `docs/drafting/review-brief.md`, sha256 ddc09a47...eddd27 |
| Build | `build/exam-2/hashes.json` sha256 47cfec64...869c89; manifest `f998a6a08be1...`; frq_hash `914727d928bb...` (unchanged); `pages.json` sha256 c493f20c...702992, 66 rows |

`uv run apcy council next exam-2` confirmed this scope at this build: stage opus, `scope.type` changed with the single item exam-2-q60, criteria 1-9 and overall, criterion 8 scope `changed` with explanations.pdf page 15 only, no removed pages, and the unresolved finding opus-r3-01. The exam_hash in the build equals the hash in `exams/exam-2/README.md`.

The diff since my round 3 commit (`git diff 3b75f33 e3f0ae0 -- exams/exam-2`) touches one line of `items/q60.yaml` (`option_evidence.A`) and the exam hash in the README. The stem, options, key, runner-up, explanation paragraph, FRQ, stimuli, layout and the other 59 records are unchanged. The only other non-review change in the range, `registry/scenarios.yaml`, adds two hostnames to the Exam 3 namespace and does not touch Exam 2. Against my round 3 `hashes-opus-r3.json`, only the exam hash and the exam-2-q60 hash differ. Against my round 3 `pages` rows, only explanations.pdf page 15 changed.

**Blind solve (P9, P31).** I re-solved Q60 from the Section I booklet (page 20, pdftotext) before opening `sealed/`, the item record, the diff, any ledger or my round 3 report. The solve was saved at 2026-12-20T02:01:16+09:00 and was not edited afterwards:

| Saved file | sha256 |
|---|---|
| `build/review-bundle/exam-2/opus/solve-table.yaml` (and a scratch copy) | `d71f5d19968156bcfe56e7d09d9d99ae51fbc6d7e15c9b463e5016cde1bf529a` |

The other 59 items and the FRQ keep my earlier full solves at unchanged hashes (P34).

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 60 | exam-2-q60 | `d445526bfe80` | D | D | yes | agree | - |

**Solve reasoning, recorded before the key.** The second orchard has two internet entry points: the wired line at the packing barn (normal) and the radio link at the hilltop well house (backup). The private cable and the hut switch are internal. Filtering both entry points covers every building in both modes, which gives D. A leaves the radio link unfiltered, so the well house is exposed in backup; the cable filter shields only the barn and the hut. B leaves the barn line unfiltered in normal operation. C filters only internal links and leaves both internet paths open. No tie, nothing missing.

FRQ: not in scope. The frq_hash is unchanged and my round 2 full solve (14/14) carries over.

## Scores

| Criterion | Score | Findings that lowered it |
|---|---|---|
| 1 Item correctness | 100 | - |
| 2 Framework alignment and calibration | 100 | - |
| 3 Distractor quality and answer spotting | 100 | - (opus-r3-01 fixed) |
| 4 Novelty and leakage | 100 | - |
| 5 Whole-exam construction | 100 | - |
| 6 FRQ and scoring guidelines | 100 | - |
| 7 Diversity inside the exam | 100 | - |
| 8 Presentation | 100 | - |
| 9 Other findings | 100 | - |
| Overall | 100 | lowest of 1-9 |

## Findings

### opus-r3-01

- **Criterion:** 3
- **Severity and deduction:** was Minor, -1; now none
- **Location:** `items/q60.yaml` `option_evidence.A`; rendered on explanations.pdf page 15, Question 60, row A
- **Rule:** Content rule 6.1 (option_evidence "is true of the printed text"); C3 item 4
- **Finding:** Row A now reads "The radio link enters at the well house without a boundary filter, so the well house is exposed during backup." This is the candidate I suggested in round 3, so I reviewed it as a new line (P18, P26):
  - **True of the printed text.** Under option A the firewalls sit on the barn line and on the cable that "joins these two buildings". The radio link lands at the well house, which is on the far side of the cable filter from the barn and the hut. So the radio link has no boundary filter, and in backup the well house alone is exposed. The line no longer claims that the radio link bypasses both filters, which was the overstatement.
  - **Agrees with the runner-up note.** `runner_up.why` says filtering the cable "leaves the independent radio link at the well house unfiltered". Row A says the same thing about the same link and building.
  - **Agrees with the explanation paragraph.** "Substituting the cable for either filter leaves that public connection uncovered." Under A the cable stands in for the radio-link filter, and row A names the uncovered public connection.
  - **Specific.** It names the unfiltered entry point, the exposed building and the mode, which is what separates A from the key D.
- **Opened to verify:** items/q60.yaml (stem, options, runner_up, option_evidence, explanation); explanations.pdf page 15 at 150 dpi and pdftotext; section-i.pdf page 20 pdftotext; `git diff 3b75f33 e3f0ae0 -- exams/exam-2`; content-rules.md rule 6.1.
- **Status:** fixed

No new findings.

## Criterion notes

**C1 Item correctness: 100.** My saved answer D equals the key (record `key: D`; explanations.pdf p.15 "Answer D"). Exactly one option puts a filter on both internet entry points. Q60 is `kind: none` and needs judgment ("best protects" ranks placements). `apcy verify exams/exam-2` reports ok (14 script-verified, 46 conceptual, Q60 among the conceptual). Every line of the explanation, including the revised row A, is true of the stem.

**C2 Alignment: 100.** Unchanged since round 3: LO 3.4.C, EK 3.4.C.3 (a firewall belongs at every point where data enters or leaves the internal network to or from the public internet), skill 2.B. Difficulty medium, 62 s, `ai_support: none`, id nesting 3 / 3.4 / 3.4.C / 3.4.C.3. The edit is in `option_evidence`, which is not printed in Section I, so the README reading load (6,186 words) and time (3,976 s) are unchanged, as the README states.

**C3 Distractors: 100.** Options are unchanged: parallel noun phrases of 7-9 words, key D the shortest, no absolute or grammar cue. A, B and C are each plausible and decidably wrong. `runner_up` A and `judgment: true` are sound. `misconception_tags` (private-cable-as-exit, omitted-barn-line, internal-coverage-only) match A, B and C. All four `option_evidence` lines are now true and specific (opus-r3-01 fixed). `keys check --complete` ok; key letters 15/15/15/15.

**C4 Novelty and leakage: 100.** `apcy dupes`: 385 items, 70 FRQ parts, 0 failing, 0 waived, 0 reported, 0 leak candidates. I read `build/dupes.md` and `build/leaks.md`. The edited line is in the explanations only and names nothing another item or the FRQ asks for. Q60 remains the exam's only firewall-placement item.

**C5 Whole-exam construction: 100.** The exam hash changed, so I rechecked the whole-exam gates against this build. `blueprint check` ok (5 blueprints). `blueprint conform --complete exams/exam-2` ok (notice: the batch reading-load mean is not checked with one exam). `keys check --complete` ok. `validate` ok. `tests/test_exam_readme.py exam-2` printed counts and hashes equal to the README (units, skills, difficulty 14/32/14, answers 15 each, exam hash `2b7f1579...`). Since round 3, when I recounted every README count from the 60 records, no record field that feeds a count changed. Directions, timings, the FRQ plan and the R3 and R6 assumptions are unchanged.

**C6 FRQ: 100.** Not in the changed scope. frq_hash `914727d9...` is unchanged since my round 2 full solve (14/14). `apcy frq check exams/exam-2/frq.yaml` passes (2 script-verified, 12 judgment-only).

**C7 Diversity: 100.** The change is one explanation line. No item's LO, task shape, evidence kind, direction, scenario, misconception or key changed, so the groupings and runs I read in rounds 2 and 3 stand. The key spread stays 15/15/15/15 with no content pattern.

**C8 Presentation: 100.** explanations.pdf page 15 (Q57-Q60) at 150 dpi: the Q60 block shows "Answer D", the unchanged paragraph and rows A-D. Row A now wraps to a second line ("during backup.") with a correct hanging indent, nothing is clipped, the rule below Q60 and the footer ("15") are in place, and the page ends with spare space. The rows agree with the record and are student-facing. Q57-Q59 render as before. No removed pages. The other 65 pages have the same hashes as in my round 3 `pages` rows, so their earlier inspection carries over (P33).

**C9 Other: 100.** I followed step 4a and did not run `make setup && make check`; verified-content/guard published on e3f0ae043867cfebb7dc322ebb745131b58d7900, which the orchestrator confirms before merge. From the repository root I ran the other README commands and each exited 0: `validate exams/exam-2` ok; `verify exams/exam-2` ok (14 script-verified, 46 conceptual); `blueprint conform --complete exams/exam-2` ok; `keys check --complete exams/exam-2` ok; `compile exams/exam-2` ok; `compile exams/exam-2 --check` ok; `python tests/test_exam_readme.py exam-2` matched the README. I also ran `blueprint check` (ok), `dupes` (0 failing), `registry check` (passed), `lint safety` (passed), `lint style` (passed; warnings only on the fx-verify fixtures) and `frq check` (passes). `apcy guard` passed on a clean `git archive` export of e3f0ae0 (in the worktree it would list only the gitignored render output). `build/exam-2/hashes.json` and `pages.json` were byte-identical before and after the gates. The ENV-PDF `qualify-pdf.sh` step was not run; the container render (render check 0 failures) stands in for it. The edited line uses only Q60's own building names and stays introductory and defensive.

## Coverage

Read in full:
- Booklet: section-i.pdf page 20 (pdftotext), before any key.
- Pages for C8: explanations.pdf p.15 at 150 dpi and pdftotext.
- Records: `items/q60.yaml`; `exams/exam-2/README.md`; `build/exam-2/hashes.json` and `pages.json`; `build/dupes.md` and `build/leaks.md`.
- Diffs: `git diff 3b75f33 e3f0ae0` (stat, `exams/exam-2`, `registry/scenarios.yaml`); hashes against `reviews/exam-2/hashes-opus-r3.json`; page hashes against my round 3 ledger rows.
- Specs and docs: `docs/drafting/review-brief.md`; `docs/drafting/content-rules.md` rule 6.1.
- Reviews: my round 3 report `reviews/exam-2/opus-r3.md` and the ledger, opened after the solve was saved. There is no `reviews/exam-2/disputes.md`.

Not read or not done:
- The other 59 items and the FRQ were not re-solved. They carry over at unchanged hashes (P34).
- The other 65 pages were not re-inspected. Their hashes are unchanged since my round 3 rows.
- `make setup && make check` was not run, per ruling 4a.
- The ENV-PDF qualification script was not run. The container render stands in for it.
- The CED, `bluebook-refs/`, `clones/` and `audits/` were not opened (P1).

## Ledger entry

The round is appended to `reviews/exam-2/ledger.yaml`. It has one covered item (exam-2-q60 at its current hash), the restated finding opus-r3-01 (fixed) and 66 `pages` rows copied from `build/exam-2/pdf/pages.json`. `reviews/exam-2/hashes-opus-r4.json` is a copy of `build/exam-2/hashes.json`.

```yaml
- stage: opus
  reviewer_model: claude-opus-5-5
  date: '2026-12-20'
  exam_hash: 2b7f15794d9012e05d16890c027bb057a6ae11fe26d55c263e34dcdeff50e8c4
  scores: {'1': 100, '2': 100, '3': 100, '4': 100, '5': 100, '6': 100, '7': 100, '8': 100, '9': 100, overall: 100}
  covered_items:
  - {id: exam-2-q60, hash: d445526bfe80094a734b18e3d3807794d54ea7f5617bafbb86e0eb94c4a00f91, full_solve: true}
  findings:
  - {id: opus-r3-01, status: fixed, item: exam-2-q60, criterion: '3'}
  report: reviews/exam-2/opus-r4.md
  pages: [66 rows from build/exam-2/pdf/pages.json]
```
