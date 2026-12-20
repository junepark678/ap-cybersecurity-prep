# Exam 5 · Opus council review, round 8

## Header

| Field | Value |
|---|---|
| Exam | `exam-5` |
| Stage | `opus` |
| Round | 8 (`opus-r8`), changed-item re-review under ruling R16 |
| Reviewer model | `claude-opus-5-5` |
| Date | 2026-12-20 |
| `exam_hash` | `e683eb07d2098a3f76c09fdbafbe8b0c5de8297910b533cc6a9efb7754045e0f` |
| `frq_hash` | `431fca0c2bfe1b7fb371a294ba50c9ab46287ef8a8d689743ce34b34728ab7ad` |
| `manifest_hash` | `0667c3880adde0db23bcdb06a3c0866b85389f8dcb0bbf28dae6f78da49e2893` (unchanged since `opus-r6`) |
| Build commit | `140e942f8702494e5aac63ae8cd451397aa36119` (from `fix/320-exam5`), checked out as `review/e5-opus-r8` |
| Issue | #320 (rework of FRQ Part A), fix round after `opus-r7` |
| Scope | `changed`. Items: `frq` (a full FRQ re-solve under P31). Criteria 1–9 and Overall, with 5, 7 and 9 rescored for the whole exam. Criterion 8: `section-ii.pdf` page 8. No pages removed. Unresolved finding: `opus-r7-01` |

I compiled and rendered the exam in the Debian TeX container (`render check: 0 failure(s)`). On the host, `uv run apcy council next exam-5` returned stage `opus`, the item `frq`, every criterion, the single page above, no removed pages and the unresolved finding `opus-r7-01`.

### Order of work

1. Built the bundle with `council bundle exam-5 --stage opus`.
2. Solved every FRQ part and subpart, A(i) to E(ii), from the bundle's `section-ii.pdf` alone (all 19 pages read as text; page 8 rasterised at 150 dpi). I saved the responses in `solve-table.yaml`, with a copy in my session scratchpad (sha256 `bca7be40c80d…`).
3. Only after saving did I open:
   - `sealed/scoring-guidelines.pdf`, `exams/exam-5/frq.yaml` and the diff from `a0ad384e` (my round 7 build plus its record) to `140e942f`;
   - my round 7 report, the ledger and the "Fix round after Opus r7" section of the drafter summary.

I did not open any Fable report or `astra-r13.md`. The 60 Section I items keep my earlier Opus full solves under P34, because their hashes have not changed (`build/exam-5/hashes.json` is byte-identical to `hashes-astra-r13.json`, and its item rows equal those of my round 7 build).

### What changed

The diff from `a0ad384e` to `140e942f` touches two content files:

- `exams/exam-5/frq.yaml`: the second sentence of the A(iii) prompt. "If you choose stockwatch, give the trigger and an S2 row that would set it off." became "For the addition you choose, state what would make it alert and give an S2 row that would do so."
- `exams/exam-5/README.md`: the Exam and FRQ hash rows.

The rest of the diff is Astra's round 13 record (report, hashes file, ledger). No source, rule, example, note, fingerprint, blueprint or Section I record changed.

## Solve table

| Part | Item id | Hash (first 12) | My points before guidelines | My points after guidelines | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| A(i) | `frq` | `431fca0c2bfe` | 1/1 | 1/1 | yes | agree | - |
| A(ii) | `frq` | `431fca0c2bfe` | 1/1 | 1/1 | yes | agree | - |
| A(iii) | `frq` | `431fca0c2bfe` | 1/1 | 1/1 | yes | agree | `opus-r7-01` (fixed) |
| A(iv) | `frq` | `431fca0c2bfe` | 1/1 | 1/1 | yes | agree | - |
| B(i) | `frq` | `431fca0c2bfe` | 1/1 | 1/1 | yes | agree | - |
| B(ii) | `frq` | `431fca0c2bfe` | 1/1 | 1/1 | yes | agree | - |
| B(iii) | `frq` | `431fca0c2bfe` | 1/1 | 1/1 | yes | agree | - |
| C(i) | `frq` | `431fca0c2bfe` | 1/1 | 1/1 | yes | agree | - |
| C(ii) | `frq` | `431fca0c2bfe` | 1/1 | 1/1 | yes | agree | - |
| D(i) | `frq` | `431fca0c2bfe` | 1/1 | 1/1 | yes | agree | - |
| D(ii) | `frq` | `431fca0c2bfe` | 1/1 | 1/1 | yes | agree | - |
| D(iii) | `frq` | `431fca0c2bfe` | 1/1 | 1/1 | yes | agree | - |
| E(i) | `frq` | `431fca0c2bfe` | 1/1 | 1/1 | yes | agree | - |
| E(ii) | `frq` | `431fca0c2bfe` | 1/1 | 1/1 | yes | agree | - |
| **Total** | | | **14/14** | **14/14** | | | |

"Before" is my own judgment of my response against the prompt. "After" is the printed rule.

My responses, saved before I opened any key:

- **A(i).** Not an attack. floorlead's rows 5–7 are TF-9072 (four digits), tf-09072 (lower case) and TF09072 (no hyphen): format slips on one number with no suffix, and row 9 accepts TF-09072. Earns under the rule, with reasons from rows 5–7 as the note requires.
- **A(ii).** SQL injection. In row 2, TF-20418 is complete after the 8 under S1 row 2, and a single quote follows.
- **A(iii).** The new stockwatch trigger: alert on any rejected lookup whose suffix holds SQL punctuation or a query word. Row 2 (single quote) fires it. The decoy stays silent: the S2 caption says a rejected entry goes no further, so none of rows 2, 4, 10 and 11 reached a query that could return the decoy. I also noted that a count of two rejections in 15 minutes would fire at row 4 (805 s after row 2), and that the existing 10-minute count never fires for bayops.
- **A(iv).** The login still permits updating quantities on existing stock rows, so injected text could overwrite quantities on any or all rows. Row 2's quote after TF-20418 is what the check keeps out of queries.
- **B to E.** Rainbow table (precomputed lookup in the Nov 21 file, complete before the Nov 30 theft). Reset all eight accounts in the stolen copy before access resumes, not the two Dec 11 accounts; Nov 15 + 90 days is about Feb 13. Different digests, because each account has its own salt. Rule 5, with the field mismatches against rules 1–4. Allow 10.55.4.21 to TCP 8443 on 10.55.2.10, placed before rule 5. The group class lacks write. `chmod 660 orders.csv`. stockclerk falls under others, with no access. RBAC through assigned job profiles. bayops gains corrections; its direct editing rights stay as the unchanged stock roster sets them.

**Recomputation.** From S2: bayops's rejections at 10:06:15, 10:19:40, 10:33:02 and 10:47:28 are 805 s, 802 s and 866 s apart, so the 10-minute count never fires for bayops; three in 30 minutes completes at row 10 (26 min 47 s) or row 11, never row 4. Earn example 2 ("bayops reaches three at 10:33:02 in row 10") and no-earn example 2 ("Row 4 sets it off") fall on the right sides. Both earn-example triggers in A(iii) fire on the rows they cite (suffix on row 4; three in 30 minutes at row 10). My two-in-15-minutes alternative completes its count at row 4 and earns under the note's "longer count window" clause.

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

No new finding this round.

### `opus-r7-01` · Criterion 6 · Minor (−2) · open → fixed

- **Location:** `exams/exam-5/frq.yaml`, part A(iii) `prompt`, printed on `section-ii.pdf` page 8.
- **Was:** "If you choose stockwatch, give the trigger and an S2 row that would set it off." Only the stockwatch branch carried follow-up work, which cued the keyed choice.
- **Now:** "For the addition you choose, state what would make it alert and give an S2 row that would do so." The request is the same for either choice. A student who picks the decoy must say a query returning the row makes it alert, then look for an S2 row that does so and find none. That search is the blind-spot reasoning (a decoy misses activity that never reaches it) the part assesses, not a cue. The first sentence still offers both additions in neutral terms, and the last sentence ("explain why the other addition would have stayed silent") is symmetric.
- **Rules still asked for (rule 4.7):** for a stockwatch choice, "what would make it alert" is the trigger and "an S2 row that would do so" is the firing row, so `a-iii-placement` asks nothing the prompt omits. `a-iii-decoy` and `a-iii-unsupported` are unchanged and still fall on the right sides. The model response, both earn examples, both no-earn examples and the note read correctly under the new wording.
- **Residual reading I considered:** the prompt says "an S2 row", while the rule says "a bayops row in S2". The prompt frames the question as which addition "would have warned staff about the bayops lookups", so the row that makes the chosen addition alert about those lookups is a bayops row. The old wording had the same phrase, and I do not record it.
- **Verified:** the `frq.yaml` A(iii) prompt, the rendered Section II page 8 at 150 dpi (same wording, four lines) and the unchanged A(iii) block on scoring guidelines page 2.
- **Status:** fixed.

## Coverage and criterion detail

### C1 · Item correctness

My 14 points match the guidelines' 14. The changed sentence adds no fact. S1 row 2 and the S2 caption still agree that a rejected entry goes no further, which is what makes the decoy silent and the A(iii) choice single. No source, model response or example changed, and the cited rows (S2 rows 2, 4, 10, 11 for A(iii)) still hold what the claims need. Every Part A subpart is `kind: none` and needs judgment.

### C2 · Framework alignment and calibration (index certified at `13f1685`, no diff since)

A(iii) keeps LOs 5.6.A and 5.6.C and skill 3.B. Choosing between an automated log trigger (5.6.C.1) and a decoy (5.6.A.2), with the decoy's blind spot (5.6.C.3), is unchanged by the rewording. Section II reading grows by four words (drafter: 1,942 words; `test_exam_5_evidence.py` passes), well inside the 1,600–2,400 range. The demand still fits a 1-point subpart.

### C3 · Distractor quality and answer spotting

The scope holds no multiple-choice item. The A(iii) choice cue that I scored under C6 last round is gone (see `opus-r7-01`).

### C4 · Novelty and leakage

`apcy dupes` covered 385 items and 70 FRQ parts: 0 failing, 0 waived, 0 reported, 0 leak candidates. I read `build/dupes.md` and `build/leaks.md` ("Candidates: 0"). The new sentence names no S2 row, trigger or answer, so it gives nothing away to A(i), A(ii) or A(iv), and no Section I item touches it. The leakage pairs and batch cells I checked in round 7 (Q59 decoy action, E4 Q05, E2 Q45 and the others listed there) are unaffected, because the decision A(iii) asks for is unchanged.

### C5 · Whole-exam construction

The form is unchanged: 60 questions, 16 in 5 sets; units 6/10/14/14/16; skill categories 20/22/18; 15 easy, 29 medium, 16 hard; 15 of each key letter. The FRQ keeps the device, sources S1–S6, parts A–E, verbs, skills and the 4/3/2/3/2 split (14 points). `blueprint check`, `blueprint conform --complete` and `keys check --complete` pass. The README's Section I counts (6,221 words, 4,041 s) are unchanged and correct, since the edit is in Section II; `tests/test_exam_readme.py exam-5` regenerates the same block, including the new Exam and FRQ hashes. The R3 and R6 assumptions are still written as assumptions. Four more words do not change the 50-minute estimate.

### C6 · FRQ and scoring guidelines

- My response earns 14/14, and every scored behaviour is asked for in its prompt. A(iii) now asks every student for an alert condition and a firing row, which covers `a-iii-placement`'s trigger and row for the keyed choice.
- The model responses earn their points, and each earn and no-earn example falls on its rule's side (recomputed above).
- The criteria stay independent ("regardless of earlier answers" in A(iii) and A(iv)).
- Valid alternatives remain covered: any trigger that fires on a bayops row, including a longer count window or one that also flags floorlead.
- `apcy frq check` passes (2 script-verified, 12 judgment-only), and so does `apcy frq gate`.
- `opus-r7-01` is fixed, so nothing is deducted.

### C7 · Diversity inside the exam

The Part A fingerprints are unchanged (A(i) evaluate / A(ii) infer / A(iii) choose / A(iv) explain, with distinct concepts, evidence kinds and directions). Across the 60 items and 14 parts, I found no interchangeable sets, formulaic run or key pattern that follows content.

### C8 · Presentation (changed pages)

`section-ii.pdf` in the bundle is byte-identical to `build/exam-5/pdf/section-ii.pdf`. Against my round 7 inventory, exactly one of the 68 page hashes differs, `section-ii.pdf` page 8, and none was removed. The inventory equals Astra round 13's.

| Document | Page | Inspection (150 dpi) |
|---|---|---|
| Section II | 8 | A(iii) heading, "1 point", Describe label, four-line prompt matching the record, the RESPONSE label and full response lines. Footer "Practice Exam 5 / Section II" and page number 8 intact. No clipping, overlap, broken characters or production wording |

### C9 · Other findings

I ran these with Python 3.12 through uv. Under the light-verification ruling of 2026-12-20, I did not run `make check`. No `verified-content` or `verified-guard` status is published yet on `140e942f` or on the content commit `57361a73` (`gh api …/commits/<sha>/statuses` returned none). I cite instead the drafter's `make -k check` in `320-summary.md`: exit 0, ruff clean, pytest 5002 passed and 29 skipped, clean-room guard passed, all gates passed. The orchestrator confirms the statuses before merge.

| Command | Result |
|---|---|
| `make setup` | ok |
| `apcy validate exams/exam-5` | ok |
| `apcy verify exams/exam-5` | ok (21 script-verified, 39 conceptual) |
| `apcy blueprint conform --complete exams/exam-5` | ok |
| `apcy keys check --complete exams/exam-5` | ok |
| `apcy compile exams/exam-5` and `--check` | ok. Hashes equal the README and `hashes-astra-r13.json` |
| `python tests/test_exam_readme.py exam-5` | Generated block matches the README |
| `apcy frq check exams/exam-5/frq.yaml`, `apcy frq gate` | ok |
| `apcy blueprint check` | ok (5) |
| `apcy dupes` | 0 failing, 0 waived, 0 reported, 0 leaks |
| `apcy registry check`, `apcy lint safety`, `apcy lint style` | Passed. Style warns only on fixture fx-verify Q02, Q08 and Q09 |
| `pytest -q tests/test_exam_5_evidence.py tests/test_blueprint_freeze.py tests/test_exam_readme.py` | 18 passed |

The new sentence is student-facing and defensive, and it names no identifier outside the registered Tallyfern Supply and `tally-bay` scenario. The scoring guidelines stay in the sealed package only.

### What I did not cover

- I did not re-solve the 60 Section I items. Their hashes are unchanged, so my earlier Opus full solves carry under P34.
- I did not run `make check`, `apcy guard` or any mutation or permutation sweep, by the light-verification ruling.
- I inspected only the one changed page; the other 67 pages are byte-identical to my round 7 inventory, where I last inspected them.
- I did not record a timed solve of Section II.
- I made no batch entry. `reviews/batch/ledger.yaml` is untouched.

## Ledger entry

I appended one round to `reviews/exam-5/ledger.yaml`, with the FRQ solve, `opus-r7-01` as fixed and all 68 page rows from `build/exam-5/pdf/pages.json`. I copied `build/exam-5/hashes.json` to `reviews/exam-5/hashes-opus-r8.json`.

```yaml
- stage: opus
  reviewer_model: claude-opus-5-5
  date: '2026-12-20'
  exam_hash: e683eb07d2098a3f76c09fdbafbe8b0c5de8297910b533cc6a9efb7754045e0f
  scores: {'1': 100, '2': 100, '3': 100, '4': 100, '5': 100, '6': 100, '7': 100, '8': 100, '9': 100, overall: 100}
  covered_items:
  - {id: frq, hash: 431fca0c2bfe1b7fb371a294ba50c9ab46287ef8a8d689743ce34b34728ab7ad, full_solve: true}
  findings:
  - {id: opus-r7-01, status: fixed, item: frq, criterion: '6', summary: A(iii) prompt now asks for the alert condition and a firing S2 row for either choice, removing the cue.}
  report: reviews/exam-5/opus-r8.md
  pages: <68 rows from build/exam-5/pdf/pages.json>
```
