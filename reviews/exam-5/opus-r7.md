# Exam 5 · Opus council review, round 7

## Header

| Field | Value |
|---|---|
| Exam | `exam-5` |
| Stage | `opus` |
| Round | 7 (`opus-r7`), changed-item re-review under ruling R16 |
| Reviewer model | `claude-opus-5-5` |
| Date | 2026-12-20 |
| `exam_hash` | `b6280469c5429e103a9215b1c01275d46350537dc46cfda384c4e639a089ae93` |
| `frq_hash` | `45290f845602137146aced7bc2ac83d4d5ad3cdc008deb60bbed4cac698a5d12` |
| `manifest_hash` | `0667c3880adde0db23bcdb06a3c0866b85389f8dcb0bbf28dae6f78da49e2893` (unchanged since `opus-r6`) |
| Build commit | `da315438f45692a32caa2281d5c222ab19fdf467` (from `fix/320-exam5`), checked out as `review/e5-opus-r7` |
| Issue | #320 (rework of FRQ Part A) |
| Scope | `changed`. Items: `frq` (a full FRQ re-solve under P31). Criteria 1–9 and Overall, with 5, 7 and 9 rescored for the whole exam. Criterion 8: `section-ii.pdf` pages 2 and 6–9, and `scoring-guidelines.pdf` pages 1–3. No pages removed |

I compiled and rendered the exam in the Debian TeX container (`render check: 0 failure(s)`). On the host, `uv run apcy council next exam-5` returned stage `opus`, the item `frq`, every criterion, the eight pages above, no removed pages and no unresolved findings.

### Order of work

1. Built the bundle with `council bundle exam-5 --stage opus`.
2. Solved every FRQ part and subpart, A(i) to E(ii), from the bundle's `section-ii.pdf` alone. I read all 19 pages and rasterised pages 2 and 6–9 at 150 dpi. I saved the responses and reasoning in `solve-table.yaml`, with a copy in my session scratchpad (sha256 `0ed29c8d…`).
3. Only after saving did I open:
   - `sealed/scoring-guidelines.pdf`, `exams/exam-5/frq.yaml` and the diff from `7d99232` (before #320) to `da31543`;
   - the ledger, my round 6 report, `astra-r11.md` and `astra-r12.md` (for the two Astra findings this branch closed);
   - the framework index for 5.2.C, 5.5.B, 5.6.A, 5.6.C and 5.6.E and for skills 2.B, 3.B and 3.D;
   - every 5.5.B, 5.6.A, 5.6.C and 5.6.E item, and the FRQ parts on 5.2.C, 5.5.B and 5.6, in Exams 1–5.

I did not open any Fable report. The 60 Section I items keep my earlier Opus full solves under P34, because their hashes have not changed.

## Solve table

| Part | Item id | Hash (first 12) | My points before guidelines | My points after guidelines | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| A(i) | `frq` | `45290f845602` | 1/1 | 1/1 | yes | agree | - |
| A(ii) | `frq` | `45290f845602` | 1/1 | 1/1 | yes | agree | - |
| A(iii) | `frq` | `45290f845602` | 1/1 | 1/1 | yes | flawed | `opus-r7-01` |
| A(iv) | `frq` | `45290f845602` | 1/1 | 1/1 | yes | agree | - |
| B(i) | `frq` | `45290f845602` | 1/1 | 1/1 | yes | agree | - |
| B(ii) | `frq` | `45290f845602` | 1/1 | 1/1 | yes | agree | - |
| B(iii) | `frq` | `45290f845602` | 1/1 | 1/1 | yes | agree | - |
| C(i) | `frq` | `45290f845602` | 1/1 | 1/1 | yes | agree | - |
| C(ii) | `frq` | `45290f845602` | 1/1 | 1/1 | yes | agree | - |
| D(i) | `frq` | `45290f845602` | 1/1 | 1/1 | yes | agree | - |
| D(ii) | `frq` | `45290f845602` | 1/1 | 1/1 | yes | agree | - |
| D(iii) | `frq` | `45290f845602` | 1/1 | 1/1 | yes | agree | - |
| E(i) | `frq` | `45290f845602` | 1/1 | 1/1 | yes | agree | - |
| E(ii) | `frq` | `45290f845602` | 1/1 | 1/1 | yes | agree | - |
| **Total** | | | **14/14** | **14/14** | | | |

"Before" is my own judgment of my response against the prompt. "After" is the printed rule.

My Part A responses, saved before I opened any key:

- **A(i).** No. The row 8 alert is a false alarm. floorlead's rows 5–7 are TF-9072 (four digits), tf-09072 (lowercase) and TF09072 (no hyphen). These are mistyped forms of one number, TF-09072, with no suffix and no text after a number. The correct entry is accepted in row 9. Under `a-i-false-alarm` the reasons come from rows 5–7, which the scorer note requires.
- **A(ii).** SQL injection. In row 10, TF-20418 is complete under S1 row 2: the capitals TF, one hyphen and the five digits 20418. The valid number ends after the 8, and FROM follows it. Row 2's single quote, row 4's two hyphens and row 11's WHERE make the same case.
- **A(iii).** I chose stockwatch, with an alert on any lookup whose suffix field is not empty. Row 2 (10:06:15) sets it off. The decoy stays silent because a query must return it, and every bayops entry was rejected. S2 says a rejected entry goes no further. I also noted that the existing 10-minute count missed bayops, whose rejections are 13–14 minutes apart.
- **A(iv).** The login limits tables and operations, not rows or values. It still permits updating quantities on existing stock rows. Without the check, row 2's single quote after TF-20418 would reach a query and end the part-number string. The rest of the entry would then run as SQL, for example an update that zeroes every quantity. The login allows that update, though bayops's auditor profile does not. The check rejects any text after the five digits.
- **B to E.** These parts are unchanged since round 1, and each of my responses earns under its printed rule. My responses: rainbow table, matched against the index built on Nov 21, before the Nov 30 theft. Reset all eight accounts before access resumes; Nov 15 + 90 days falls on Feb 13. Different digests, because the per-account salts differ. Rule 5, with the field mismatches against rules 1–4. Allow 10.55.4.21 to TCP 8443, placed before rule 5. The group class lacks write. `chmod 660 orders.csv`. stockclerk falls under others, with no access. RBAC. bayops gains corrections; its editing rights are unchanged, set by the stock roster.

**Recomputation.** I replayed S2 from `frq.yaml`:

- floorlead's rejections at 10:22:10, 10:23:05 and 10:24:31 span 2 min 21 s, so the 10-minute count fires on row 7. Row 8's alert has the same timestamp.
- bayops's rejections at 10:06:15, 10:19:40, 10:33:02 and 10:47:28 are 805 s, 802 s and 866 s apart, so the 10-minute count never fires for bayops.
- With three in 30 minutes, the count fires at row 10 (rows 2/4/10, 26 min 47 s) and row 11 (rows 4/10/11, 27 min 48 s), never at row 4.
- A(i)'s "three rejections in under three minutes" (no-earn example 1) is true.
- A(iii)'s "bayops reaches three at 10:33:02 in row 10" (earn example 2) is true.

Every Part A subpart is `kind: none`, and each needs a judgment, so that tag is right.

## Scores

| Criterion | Score | Lowered by |
|---|---|---|
| 1 Item correctness | 100 | - |
| 2 Framework alignment and calibration | 100 | - |
| 3 Distractor quality and answer spotting | 100 | - |
| 4 Novelty and leakage | 100 | - |
| 5 Whole-exam construction | 100 | - |
| 6 FRQ and scoring guidelines | 98 | `opus-r7-01` (−2) |
| 7 Diversity inside the exam | 100 | - |
| 8 Presentation | 100 | - |
| 9 Other findings | 100 | - |
| **Overall** | **98** | Lowest of 1 to 9 |

## Findings

### `opus-r7-01` · Criterion 6 · Minor (−2) · open

- **Location:** `exams/exam-5/frq.yaml`, part A(iii) `prompt`. It is printed on `section-ii.pdf` page 8.
- **Rule:** C6 item 1, read with the cue standard of rule 3.5 and P14. The prompt asks for every scored behaviour (rule 4.7 holds), but it also tells the student which branch of its own two-way choice is keyed.
- **Finding:** The prompt offers two additions, "a new stockwatch trigger, or a decoy stock row", and asks which one would have warned staff. It then says: "If you choose stockwatch, give the trigger and an S2 row that would set it off." It gives no matching instruction for the decoy. So only one branch carries follow-up work, and that tells a test-wise student which choice the guidelines want. The next sentence, "explain why the other addition would have stayed silent", does not add to the cue, because a "which" question presumes one answer.
- **Why it matters:** The choice is half of `a-iii-placement`. The blind-spot reasoning (5.6.C.3: a decoy misses activity that never reaches it) is what the part assesses, and the cue lets a student skip half of that decision. The point is not given away, because the student must still explain why the decoy stays silent. That is why I rate it minor and not major.
- **Verified:** The `frq.yaml` A(iii) prompt text, and the rendered Section II page 8 at 150 dpi, where the wording is the same. Astra rounds 11 and 12 did not discuss this wording.
- **Candidate fix:** Make the request the same for both choices, for example: "Name the addition you choose, what would make it alert, and an S2 row that would do so. Use S2 to explain why the other addition would have stayed silent." A student who picks the decoy then has to say what makes it alert (a query that returns the decoy row). Finding no S2 row that does so is the realisation the part tests. The earn and no-earn rules work unchanged under this wording. Section II page 8 has room for one more line. This is a candidate only (P26).

**Earlier findings.** Opus has no open or disputed finding to restate. My round 6 recorded none. Astra's `astra-r11-01` and `astra-r11-02` belong to Astra, but I checked the state each describes at this build:

- The A(i) scorer note now limits the reason to rows 5–7. Its no-earn example "A false alarm. floorlead corrected the number to TF-09072 in row 9" fails under `a-i-no-content`, as the prompt's "what floorlead's rejected entries contain" requires.
- The A(iii) rule and note now require a bayops row that fires the stated trigger. The replaced no-earn example (three in 30 minutes, row 4) fails, because row 4 is only bayops's second rejection.

## Coverage and criterion detail

### C1 · Item correctness

My 14 points match the guidelines' 14. The facts in S2, the prompts, the model responses, the examples and the notes hold against the printed sources:

- S1 row 2 says that only accepted entries go into a query. The S2 caption says a rejected entry goes no further. These agree, and the A(iii) and A(iv) reasoning rests on both.
- S1 row 3 grants the login read access plus updates to quantities on existing rows. Prices, suppliers and deletes are outside its rights, so `a-iv-forbidden-change` is correct, and quantity updates are the only change still permitted.
- S1 row 5 makes bayops an auditor, and S6 rows 5–6 put 10.55.13.27 on a parts counter terminal. Neither conflicts with the new S2 rows.
- Every evidence row cited in Part A holds what the claim needs. A(i) cites rows 5–9, A(ii) S1 row 2 and S2 rows 2/4/10/11, A(iii) S2 rows 2/4/10/11, and A(iv) S1 rows 2–3 and S2 rows 2/4/10/11. No row the student needs is left uncited.

Each subpart has one defensible conclusion:

- A(i): the entries are format variants of a single valid number, then accepted.
- A(ii): the suffixes are SQL markers named in 5.6.E.1.
- A(iii): the decoy cannot fire on rejected input.
- A(iv): quantity updates are the only change the login permits.

### C2 · Framework alignment and calibration (index certified at `13f1685`, no diff since)

- **A(i)** (5.6.E, 3.D). 5.6.E is "analyze log files to find and report signs that an application has been attacked". Deciding from the entries' content that a count alert shows no attack signs is that analysis, and it uses the same indicators as 5.6.E.1. Skill 3.D ("find an attack and say what kind it is") includes the negative finding. `evaluate` fits the task.
- **A(ii)** (5.6.E, 3.D). SQL injection is named in 5.6.E.1. The single quote, `--`, FROM and WHERE are all listed terms there. The "capitalized SQL keywords" heuristic in the classification note matches FROM and WHERE.
- **A(iii)** (5.6.A + 5.6.C, 3.B).
  - 5.6.C.3 says "a decoy misses activity that never touches it", which is exactly the blind spot.
  - 5.6.A.2 (decoy) and 5.6.C.1 (automated log analysis) supply the two candidates.
  - Skill 3.B ("pick approaches for spotting attacks that suit the situation") matches the choice.
- **A(iv)** (5.5.B + 5.2.C, 2.B).
  - 5.5.B.1–2 cover control characters, rejection and SQL injection.
  - The login's right to update quantities is the subject–operation–object decision of 5.2.C.1.
  - Skill 2.B (overlapping safeguards) matches the rebuttal of removing one layer.

The LO and skill tags are unchanged from the plan. Nothing the key needs lies outside the index, and the depths are `taught`. Part A's reading grows by 51 words of prompt and 26 words of S2 caption. Section II stays within the 1,600–2,400-word test range (the drafter reports 1,938, and `test_exam_5_evidence.py` passes). The demand fits a 1-point subpart.

### C3 · Distractor quality and answer spotting

The scope holds no multiple-choice item. The FRQ has no options, so the A(iii) cue is scored under C6 and not here.

### C4 · Novelty and leakage

`apcy dupes` covered 385 items and 70 FRQ parts and found 0 failing, 0 waived, 0 reported and 0 leak candidates. I read `build/dupes.md` and `build/leaks.md` ("Candidates: 0").

**Avoid lists.** `avoid.frq` (FRQ01: Linux web server, online password attack plus directory traversal) is not this FRQ's device or attack pair. The new A(ii) shape `infer` is not avoid entry Q18 (`classify`, SQL injection, article). Q18 is an MCQ entry under rule 1.1 anyway.

**Within Exam 5.** I compared the new Part A with the Section I items that share its LOs or ideas:

| Item | Decision | Shared with Part A? |
|---|---|---|
| Q29 (5.6.E.3) | What an incident report may claim about an oversized cookie that was forwarded | No. Different indicator, and it asks about the strength of a claim, not whether an attack happened |
| Q44 (5.6.C.2) | The earliest scheduled digest report and how late it is | No. It is about timing, not a blind spot |
| Q57 (5.5.B.2) | Where and how strictly to place a label check | No. A(iv) asks what a check protects that a restricted login does not |
| Q58 (3.5.B.3) | What an 84% model score means | No. Different LO, and it interprets a model score, not entry contents |
| Q59 (5.6.A.2) | Which file action (preview or list, project or sample) trips a honeypot | Related, not repeated. Both rest on "a decoy must be touched". Q59 picks the touching action. A(iii) picks a detector, because input rejected upstream never reaches the decoy, and must give a trigger and row that fire. An answer to one does not settle the other |

No Section I stem, option or stimulus states a Part A answer. Q57's "Control characters can alter the layout step" names the 5.5.B.1 idea but not A(iv)'s quantity-update gap or any S2 row. Within the FRQ, no Part A prompt answers another. A(iv)'s "text after its part number" repeats what A(ii)'s prompt and the S2 caption already say. Parts B–E use different sources.

**Batch cells touched.** I listed every 5.5.B, 5.6.A, 5.6.C and 5.6.E item and the FRQ parts on 5.2.C and 5.6 in Exams 1–5. The closest are:

- E2 Q29 (trace which field carries WHERE);
- E1 Q53 (a digest check misses an unchanged copy);
- E4 Q05 (decoy alert timing);
- E2 Q45 (why access to a decoy is unusual);
- E3 Q43 and E4 Q41 (input checks).

None asks for a false-alarm determination from entry contents or for a decoy blind spot behind upstream rejection. The SQL-injection classification only moved from A(i) to A(ii), so the batch FRQ matrix row (second attack `sql-injection`) is unchanged.

### C5 · Whole-exam construction

The diff from `7d99232` to `da31543` touches these Exam 5 content files:

- `frq.yaml` (S2 and Part A only);
- two Part A fingerprints in `blueprints/exam-5.yaml` and `blueprints/frq-matrix.yaml`;
- the record hashes in `exams/exam-5/README.md`.

The tests that follow these are `test_blueprint_freeze.py` (repinned hashes) and `test_exam_5_evidence.py`. No Section I item, layout, manifest, registry or spec file changed.

The form holds:

- 60 questions, 16 of them in 5 sets;
- units 6/10/14/14/16 and skill categories 20/22/18;
- 15 easy, 29 medium and 16 hard;
- 15 of each key letter.

The FRQ keeps the device, the source order S1–S6, parts A–E, verbs, skills and the 4/3/2/3/2 split (14 points). `blueprint check`, `blueprint conform --complete` and `keys check --complete` pass. The README's Section I counts (6,221 words, 4,041 s) are unchanged and match `tests/test_exam_readme.py exam-5`. The R3 and R6 assumptions are still written as assumptions. Part A grows by about 75 words of reading and one two-way choice, which still fits the 50 minutes. That is an estimate; no timed solve was recorded.

### C6 · FRQ and scoring guidelines

- My own response earns 14/14. Every scored behaviour in Part A is asked for in its prompt (rule 4.7). A(i) asks for "what floorlead's rejected entries contain", which makes the "row 9 alone" no-earn fair. A(iii) asks for "the trigger and an S2 row". A(iv) asks for "a change to stock data" and "one rejected S2 entry with text after its part number".
- The model responses earn their points. Each earn and no-earn example falls on the side its rule gives:
  - A(i) no-earn 2 cites only row 9.
  - A(ii) no-earn 2 treats the internal hyphen as the extra text.
  - A(iii) no-earn 2 gives row 4 for a three-in-30 count.
  - A(iv) no-earn 2 uses TF-9072, which has no suffix.
- The criteria are independent. A(iii) and A(iv) say "regardless of earlier answers", and A(i) is scored on floorlead's rows alone.
- Valid alternatives are covered: false positive or false alarm; any of S2 rows 2/4/10/11; any trigger that fires on a bayops row, including one that also flags floorlead; "correcting counts" for quantity updates.
- `apcy frq check` passes (2 script-verified, 12 judgment-only), and so does `apcy frq gate`. Each part has exactly two earn and two no-earn examples.
- Deduction: `opus-r7-01` (−2).

### C7 · Diversity inside the exam

| Part | Task shape | Concept | Evidence | Direction |
|---|---|---|---|---|
| A(i) | evaluate | count-alert-on-entry-mistakes | log-line | forward |
| A(ii) | infer | sql-injection | cross-source-match | forward |
| A(iii) | choose | live-query-event-review | event-sequence | remedy |
| A(iv) | explain | input-check-and-restricted-role | policy-clause | remedy |

The four decisions differ: a false alarm, a classification with its boundary, the placement of a detector, and the rebuttal of removing a layer. A(i) and Q29 share LO 5.6.E and the shape `evaluate`, but they make different decisions (see C4). The concept label `live-query-event-review` on A(iii) was kept because `test_reserved_frq_decisions` pins it. It still describes live review of lookup events, so I record no finding. Across the 60 items and 14 parts, I found no interchangeable sets, formulaic run or key pattern that follows content.

### C8 · Presentation (changed pages)

I rasterised each listed page at 150 dpi from the bundle. `section-ii.pdf` and `scoring-guidelines.pdf` in the bundle are byte-identical to `build/exam-5/pdf/`. All 68 page hashes in `pages.json` equal Astra round 12's inventory. Against my round 6 inventory, exactly the eight scoped pages differ, and none was removed.

| Document | Page | Inspection |
|---|---|---|
| Section II | 2 | S2 caption and 11 numbered rows. The wrapped lines carry the → mark, and every row stays within the shaded box. Row numbers 1–11 are legible, and rows 7 and 8 share 10:24:31 as recorded |
| Section II | 6 | A(i) heading, 1 point, Determine label, two-line prompt and full response lines |
| Section II | 7 | A(ii), Identify, two-line prompt and response lines |
| Section II | 8 | A(iii), Describe, four-line prompt and response lines. The wording matches the record (see `opus-r7-01`) |
| Section II | 9 | A(iv), Explain, four-line prompt and response lines |
| Scoring guidelines | 1 | Title and 14 points. A(i) rules, model response, four examples, evidence and the revised note, clear of the footer |
| Scoring guidelines | 2 | A(ii) and A(iii) complete. The A(iii) note ends above the rule and footer |
| Scoring guidelines | 3 | A(iv) complete, and B(i) unchanged |

I found no clipping, overlap, broken characters or production wording. The guidelines agree with `frq.yaml`. Page 1 leaves the lower half empty because A(ii) and A(iii) are kept together on page 2. That is a page break between parts, not a defect.

### C9 · Other findings

I ran these with Python 3.12 through uv. Under the light-verification ruling of 2026-12-20, I did not run `make check`. No `verified-content` or `verified-guard` status is published yet on `da31543` or on the content commit `102beb3`. I cite instead the drafter's `make -k check` in `320-summary.md`: exit 0, ruff clean, pytest 5002 passed and 29 skipped, all gates passed. The orchestrator confirms the statuses before merge.

| Command | Result |
|---|---|
| `make setup` | ok |
| `apcy validate exams/exam-5` | ok |
| `apcy verify exams/exam-5` | ok (21 script-verified, 39 conceptual) |
| `apcy blueprint conform --complete exams/exam-5` | ok |
| `apcy keys check --complete exams/exam-5` | ok |
| `apcy compile exams/exam-5` and `--check` | ok. Hashes equal the README and `hashes-astra-r12.json` |
| `python tests/test_exam_readme.py exam-5` | Generated block matches the README |
| `apcy frq check exams/exam-5/frq.yaml`, `apcy frq gate` | ok |
| `apcy blueprint check` | ok (5) |
| `apcy dupes` | 0 failing, 0 waived, 0 reported, 0 leaks |
| `apcy registry check`, `apcy lint safety`, `apcy lint style` | Passed. Style warns only on fixture fx-verify Q02, Q08 and Q09 |
| `pytest -q tests/test_exam_5_evidence.py tests/test_blueprint_freeze.py tests/test_exam_readme.py` | 18 passed |

The new S2 content is defensive and introductory. The SQL markers are named, not given as a working payload. `stockwatch` is a generic process name inside the registered Tallyfern Supply and `tally-bay` scenario. The prompts are student-facing, and the scoring guidelines sit only in the sealed package. I did not run `apcy guard`, because the generated PDFs under `build/` would only repeat the known in-checkout flag. The drafter's run reports that the clean-room guard passed.

### What I did not cover

- I did not re-solve the 60 Section I items. Their hashes are unchanged, so my earlier Opus full solves carry under P34.
- I did not run `make check`, `apcy guard` or any mutation or permutation sweep, by the light-verification ruling.
- I did not record a timed solve of Section II.
- I made no batch entry. `reviews/batch/ledger.yaml` is untouched.

## Ledger entry

I appended one round to `reviews/exam-5/ledger.yaml`, with the FRQ solve, one open finding and all 68 page rows from `build/exam-5/pdf/pages.json`. I copied `build/exam-5/hashes.json` to `reviews/exam-5/hashes-opus-r7.json`.

```yaml
- stage: opus
  reviewer_model: claude-opus-5-5
  date: '2026-12-20'
  exam_hash: b6280469c5429e103a9215b1c01275d46350537dc46cfda384c4e639a089ae93
  scores: {'1': 100, '2': 100, '3': 100, '4': 100, '5': 100, '6': 98, '7': 100, '8': 100, '9': 100, overall: 98}
  covered_items:
  - {id: frq, hash: 45290f845602137146aced7bc2ac83d4d5ad3cdc008deb60bbed4cac698a5d12, full_solve: true}
  findings:
  - {id: opus-r7-01, status: open, item: frq, criterion: '6', summary: A(iii) prompt gives follow-up instructions only for the stockwatch branch, cueing the keyed choice.}
  report: reviews/exam-5/opus-r7.md
  pages: <68 rows from build/exam-5/pdf/pages.json>
```
