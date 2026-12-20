# Practice Exam 5: Fable review, round 6

## Header

| Field | Value |
|---|---|
| Exam | `exam-5` |
| Stage | `fable` |
| Round | 6, changed-item re-review under ruling R16 |
| Reviewer model | `claude-fable-5-2` |
| Date | 2026-12-20 |
| Commit reviewed | `5b73b11ce1c99ab66336e3cfb42aab42ec29610a` (from `fix/320-exam5`), checked out as `review/e5-fable-r6` |
| `exam_hash` | `e683eb07d2098a3f76c09fdbafbe8b0c5de8297910b533cc6a9efb7754045e0f` |
| `manifest_hash` | `0667c3880adde0db23bcdb06a3c0866b85389f8dcb0bbf28dae6f78da49e2893` (unchanged since round 1) |
| `frq_hash` | `431fca0c2bfe1b7fb371a294ba50c9ab46287ef8a8d689743ce34b34728ab7ad` (was `73d6d47bc6ed…` at round 5) |
| Issue | #320 (FRQ Part A rework: S2, A(i) to A(iv) and their scoring) |
| Scope | `changed`. Item: `frq`. Criteria 1–9 and Overall, with 5, 7 and 9 rescored for the whole exam. Criterion 8: `section-ii.pdf` pages 2 and 6–9, and `scoring-guidelines.pdf` pages 1–3. No pages removed |

**Result: cleared at this hash.** All nine criteria and Overall are at 100. I record no new finding, and no earlier Fable finding is open.

I compiled and rendered the exam in the Debian TeX container, and the render check ended with `render check: 0 failure(s)`. On the host, `uv run apcy council next exam-5` named stage `fable`, the one item `frq`, every criterion, the eight pages above, no removed pages and no unresolved finding.

### Order of work

1. Built the bundle with `council bundle exam-5 --stage fable`.
2. Read all 19 pages of the bundle's `section-ii.pdf` and wrote a response to every one of the 14 parts. A changed FRQ needs a full re-solve (P31), so I did not limit this to Part A. I saved the responses and the `frq` row of `solve-table.yaml` at 2026-12-20T09:09:14Z (UTC).
3. Only then opened `sealed/scoring-guidelines.pdf`, `exams/exam-5/frq.yaml`, the blueprint, the framework index, the fix summary and the ledger.
4. Read all of Section I (pages 1–21) from the booklet for criteria 4, 5, 7 and 9.
5. Inspected the eight scoped pages as 150 dpi images.

The 60 Section I items keep their Fable full solves under P34. `council next` listed `frq` as the only item without a Fable full solve at its current hash.

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| FRQ | `frq` | `431fca0c2bfe` | 14 responses, below | 14 / 14 | yes | agree | - |

### FRQ (`frq`, hash `431fca0c2bfe`)

"Before" is the credit I expected from the prompt alone. "After" is my score against the published criteria.

| Part | Points before | Points after | Verdict | My response in brief | Findings |
|---|---|---|---|---|---|
| A(i) | 1 / 1 | 1 / 1 | agree | No, a false alarm. Rows 5–7 are three format slips at one number with no suffix; row 9 accepts TF-09072 | - |
| A(ii) | 1 / 1 | 1 / 1 | agree | SQL injection. In row 2, TF-20418 is complete at its fifth digit under S1 row 2, and a single quote follows | - |
| A(iii) | 1 / 1 | 1 / 1 | agree | A stockwatch trigger on any rejected lookup with a suffix; row 2 fires it. The decoy stays silent because rejected entries reach no query | - |
| A(iv) | 1 / 1 | 1 / 1 | agree | The login still permits quantity updates on existing rows. The check kept row 10's FROM out of any query | - |
| B(i) | 1 / 1 | 1 / 1 | agree | Rainbow table. Copied digests matched the November 21 file, complete nine days before the November 30 theft | - |
| B(ii) | 1 / 1 | 1 / 1 | agree | All eight reset before access returns. Three unmatched digests were copied too. November 15 plus 90 days is February 13 | - |
| B(iii) | 1 / 1 | 1 / 1 | agree | Different digests, because different account salts change the hashed input | - |
| C(i) | 1 / 1 | 1 / 1 | agree | Rule 5. Rule 1 fails on source, rules 2 and 4 on source and port, rule 3 on protocol | - |
| C(ii) | 1 / 1 | 1 / 1 | agree | Allow 10.55.4.21 to 10.55.2.10, inbound TCP 8443, anywhere above rule 5 | - |
| D(i) | 1 / 1 | 1 / 1 | agree | No. The stock group has `r--` and lacks write | - |
| D(ii) | 1 / 1 | 1 / 1 | agree | `chmod 660 orders.csv` | - |
| D(iii) | 1 / 1 | 1 / 1 | agree | None. stockclerk is neither owner nor in stock, so the others class applies and stays `---` | - |
| E(i) | 1 / 1 | 1 / 1 | agree | Role-based access control. Operations come through the one assigned job profile | - |
| E(ii) | 1 / 1 | 1 / 1 | agree | Auditor to stock lead adds corrections. File editing is unchanged because bayops stays on the stock roster | - |
| Total | 14 / 14 | 14 / 14 | | | |

### My Part A responses in full, as saved before the key was open

- **A(i).** No. The row 8 alert is a false alarm. floorlead's three rejected entries are rows 5–7: `TF-9072` (four digits, leading zero dropped), `tf-09072` (lowercase letters) and `TF09072` (hyphen missing). Each breaks the S1 row 2 format in a different small way and each is a try at the same number. None has a suffix field: nothing follows the number, no punctuation or query words. The count rule only saw three rejections in 2 min 21 s (10:22:10 to 10:24:31). Row 9, 31 seconds later from the same account and address, is `TF-09072` accepted. These are typing mistakes.
- **A(ii).** SQL injection. Row 2 has `part=[TF-20418] suffix=[single quote]`. S1 row 2 allows two capital letters, one hyphen and exactly five digits, so the valid number is complete at the final 8. What follows is a single quote, which is no part of a part number and ends a text value inside a database query. Rows 4, 10 and 11 add two hyphens, FROM and WHERE.
- **A(iii).** The new stockwatch trigger: alert on any rejected lookup whose line has a suffix field. Row 2 (10:06:15) fires it, on the first bayops attempt. The existing count never fired for bayops because the four rejections are 805, 802 and 866 seconds apart. The decoy row would have stayed silent. Every bayops entry (rows 2, 4, 10, 11) is rejected, the caption says a rejected entry goes no further, so no query ran and none could return the decoy.
- **A(iv).** The login limits which tables and operations a query may use, not what a query does inside those limits. It may still update quantities on existing stock rows, so added query text could still change quantities, the data the December count depends on. The check stops that text arriving: row 10, `TF-20418` followed by FROM, was rejected whole, so FROM never became part of a query. Without the check, only the login stands between that text and the stock table, and it permits quantity updates.

### Recomputed results (P12)

| Result | My computation from the printed sources |
|---|---|
| floorlead alert | Rejections at 10:22:10, 10:23:05 and 10:24:31 span 141 seconds, so the third completes three in 10 minutes. The alert in row 8 carries the timestamp of row 7 |
| No bayops alert | Rejections at 10:06:15, 10:19:40, 10:33:02 and 10:47:28. Gaps are 805, 802 and 866 seconds, so no two fall within 10 minutes, let alone three |
| Three in 30 minutes | Rows 2, 4, 10 span 26 min 47 s and rows 4, 10, 11 span 27 min 48 s. The count completes at row 10 and again at row 11. Row 4 is the second rejection |
| Two in 15 minutes | Would complete at rows 4, 10 and 11 (805, 802 and 866 seconds are each under 900) |
| B(ii) | November 15 to December 10 is 25 days. November 15 plus 90 days is February 13 |
| C(i) | TCP 8443 from 10.55.4.21 misses rules 1 to 4 and matches rule 5 |
| D(ii) | `rw-r-----` with `chmod 660` becomes `rw-rw----` |

`apcy frq check` script-verifies two criteria and leaves twelve to judgment. All four Part A criteria are `kind: none`, and no recipe could decide them: each needs a written reason.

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

Criterion 9 is scored under light-verification step 4a. I did not run `make check`. No `verified-content` or `verified-guard` status was published on `57361a73` (the drafter's last commit), `140e942f` or `5b73b11c` when I checked: the statuses API returned an empty list for each. I cite the drafter's result in the fix summary (`make -k check` exit 0, ruff clean, 5,002 passed and 29 skipped, all gates in `registry/gates.txt` passing). The orchestrator confirms the statuses before merge. Everything else behind the score I ran myself (see Coverage).

### C1 · Item correctness

- All 14 of my saved responses earn their point under the published rules, and none needed a rule stretched.
- **S2 agrees with itself.** Timestamps never decrease. `stockapp[2207]` and `stockwatch[2310]` keep their process ids. Each account keeps one address (stockclerk .14, floorlead .19, bayops .27), all inside the counter range of S1 row 6. The caption's rule reproduces the log exactly: one alert, for floorlead, at row 8, and none for bayops.
- **S2 agrees with the other sources.** S1 row 2 gives the format that every rejected entry breaks and every accepted entry meets. S1 row 5 makes bayops an auditor, who may look up parts, so the lookups themselves are in role. S6 rows 5 and 6 reuse 10.55.13.27 as the counter terminal of the December 15 test, which rule 1 allows on 8443 and rule 5 blocks on 22.
- **Each key is the one defensible answer.**
  - A(i): the three entries are one number with one slip each, none has a suffix, and the corrected number is accepted 31 seconds later. Nothing in them is an indicator under 5.6.E.
  - A(ii): single quote, two hyphens, FROM and WHERE after a complete number are the 5.6.E.1 indicators of SQL injection, and no other indexed attack fits them.
  - A(iii): no bayops entry reached a query, so no query could return the decoy. The existing count rule never fired for bayops, so a new trigger is needed, and any trigger of the kinds the note lists fires on a bayops row.
  - A(iv): S1 row 3 lists the login's only rights. Updating quantities on existing rows is the one change it permits; prices, supplier records, new rows and deletions are outside it.
- **Every cited row holds its evidence.** I checked each row number in the Part A model responses, eight examples and four notes against S2: row 2 single quote, row 4 two hyphens, row 5 `TF-9072`, rows 5–7 in the order "digit missing, lowercase letters, no hyphen", row 9 the accepted `TF-09072`, row 10 FROM at 10:33:02, row 11 WHERE.
- `apcy verify exams/exam-5` reports 21 script-verified and 39 conceptual items, as before.

### C2 · Framework alignment and calibration

Judged against the clean index certified at `13f1685`. `specs/framework/`, `specs/calibration.yaml`, `specs/scope-boundaries.md` and `specs/exam-format.md` have no diff since that commit.

| Part | LO and skill | What the student does | Fit |
|---|---|---|---|
| A(i) | 5.6.E, 3.D | Reads three rejected entries and finds none of the indicators an application log would show for an attack | 5.6.E.1 names the indicators. Skill 3.D is examining evidence to find an attack, and a supported negative is that examination |
| A(ii) | 5.6.E, 3.D | Names SQL injection from delimiters and capitalized query words in a data field | 5.6.E.1, including its terms single quote, `--`, FROM and WHERE |
| A(iii) | 5.6.A and 5.6.C, 3.B | Chooses between automated log analysis and a decoy for this activity | 5.6.A.2 and 5.6.C.1 for what each detector reacts to, and 5.6.C.3 for the decoy's blind spot. Skill 3.B is picking a detection approach that suits the situation |
| A(iv) | 5.5.B and 5.2.C, 2.B | Shows why an input check and a restricted login are both needed | 5.5.B.2 (rejecting input defends against SQL injection), 5.2.C.1 and 5.2.C.7 (the login as a subject limited to named operations). Skill 2.B is overlapping safeguards |

- Nothing the keys need lies outside the index. A(i) accepts "false alarm" or any equivalent and needs no term. A(iii) defines the decoy in the prompt and needs no SQL knowledge. A(iv) needs no attack name, as its note says.
- The log shows punctuation by name and two bare keywords. It holds no working query text, so rule 5.6 is met.
- The verbs fit the tasks: Determine a verdict, Identify an attack, Describe a choice with its trigger, Explain a reason.
- Demand rises across the chain: a supported verdict, a classification with one cross-source step, a two-option choice with a blind spot, then a two-control argument. That fits a four-point Part A.

### C3 · Distractor quality and answer spotting

The FRQ has no options, so this criterion has nothing new to score in the changed item. The 60 Section I items are unchanged, and my earlier full solves stand. `keys check --complete` and `lint style` pass.

The one choice in the FRQ is A(iii)'s. Its prompt gives the same follow-up work to either addition ("For the addition you choose, state what would make it alert and give an S2 row that would do so"). I found no wording that marks the stockwatch branch.

### C4 · Novelty and leakage

`apcy dupes` covered 385 items and 70 FRQ parts, with 0 failing, 0 waived, 0 reported and 0 leak candidates. I read `build/dupes.md` and `build/leaks.md`.

**Avoid list.** The `avoid.frq` entry is a Linux web server with an online password attack and directory traversal. Exam 5 is a stockroom database host with a rainbow table attack and SQL injection. The nearest `avoid.mcq` entries are Q18 (classify, SQL injection, from an article) and Q11 (classify, directory traversal, from rejected paths in a web log). A(ii) differs from Q18 in evidence, an application log read against a format rule, and from Q11 in concept. Neither is a match under rule 1.1 whichever of `infer` or `classify` names the task shape.

**Same-LO decisions in the bank.** I listed every unit on 5.6.E, 5.6.A, 5.6.C and 5.5.B in all five exams and compared the decisions.

| Pair | Finding |
|---|---|
| A(i) and Exam 5 Q29 (5.6.E.3) | Q29 keeps an alert as a true attempt and limits the claim about its outcome. A(i) dismisses an alert because the entries hold no indicator. Different EK, opposite verdict, different evidence |
| A(ii) and Exam 2 Q29 (5.6.E.1) | Q29 finds which field of which request holds a query word. A(ii) names the attack and places the boundary of a valid value. The EK is shared; the decision is not |
| A(iii) and Exam 5 Q59 (5.6.A.2) | Q59 predicts which file action trips a decoy. A(iii) asks which detector suits activity that a decoy cannot see |
| A(iii) and Exam 1 Q53 (5.6.C.3) | Q53 uses the digest half of the EK (an unchanged copy). A(iii) uses the decoy half |
| A(iii) and Exam 5 Q44, Exam 2 Q58, Exam 3 Q45, Exam 4 Q05 (5.6.C.1–2) | All four turn on timing. A(iii) no longer does |
| A(iv) and Exam 5 Q57, Exam 1 Q56, Exam 3 Q43, Exam 4 Q41 (5.5.B) | Placement of a check, purpose of a check, a filtering proposal and the result of a rejection. None weighs the check against a restricted login |

No FRQ part in Exams 1–4 sits on any of these LOs.

**Leakage inside Exam 5.** I read all 60 Section I questions against the new Part A.

- No Section I question names SQL injection or shows a query word in a field, so nothing gives A(ii) away.
- Q59 says what trips a decoy, which A(iii)'s prompt states outright anyway. Neither supplies the other's deciding fact.
- Q57 places a format check before a layout step. It says nothing about a database login.
- Q11 shows tally-bay in its earlier parts-counter role. S1 says that configuration was retired on November 1, so the two agree.
- Inside the FRQ, the later Part A prompts take the bayops lookups as the matter of concern. That does not give A(i) away, because its point needs the content of floorlead's entries and a bare verdict earns nothing (see observation 3).

**Fingerprints.** The four Part A fingerprints in `frq.yaml`, `blueprints/exam-5.yaml` and `blueprints/frq-matrix.yaml` agree with each other and describe the parts as drafted (see observations 4 and 5).

### C5 · Whole-exam construction

The rework changed six files outside `reviews/`: `exams/exam-5/frq.yaml`, the Exam 5 README (hashes only), the two blueprint files (two fingerprints), `tests/test_blueprint_freeze.py` and `tests/test_exam_5_evidence.py`. No Section I record, stimulus, figure or manifest entry changed.

- **Section I.** `tests/test_exam_readme.py exam-5` reproduces every README count line: 60 questions, 16 in 5 sets, units 6/10/14/14/16, skill categories 20/22/18, difficulty 15/29/16, keys 15 each, 6,221 words and 4,041 seconds. I recounted the sets from the booklet: 18–20, 26–28, 35–38, 43–45 and 49–51.
- **Section II against its plan.** Device, six sources in the order table, log, table, table, table, log, 14 one-point parts, split 4/3/2/3/2, and each part's verb, skill, LO and source references equal `blueprints/exam-5.yaml`. `blueprint check` passes for all five plans. A(ii) and A(iv) each need S1 and S2 read together, which meets rule 4.6. C(i), C(ii), all of D and E(ii) also read two sources together.
- **FRQ matrix.** The Exam 5 row still reads rainbow-table attack, SQL injection, missing allow before default deny, and add group write. None repeats in another exam's row.
- **Reading and time.** My own count of sources and prompts is 1,971 words (the evidence test's count is inside its 1,600–2,400 range), with 192 words of Part A prompts. I estimate about 8 minutes of reading and 34 minutes of writing for the 14 parts, inside the 50 minutes. This is an estimate, not a timed trial, and the README says the same of all timings.
- **Directions.** Section I page 1 and Section II page 1 still state 60 questions in 80 minutes and one question in 50 minutes, as `specs/exam-format.md` requires. The README still writes the R6 values as assumptions.
- `blueprint conform --complete`, `keys check --complete`, `validate` and `compile --check` pass.

### C6 · FRQ and scoring guidelines

**Every scored behaviour is asked for (rule 4.7).**

| Part | The earn rule scores | Where the prompt asks for it |
|---|---|---|
| A(i) | A no-attack conclusion supported by the content of floorlead's rejected entries | "Determine whether … reports an attack"; "Support your answer with what floorlead's rejected entries contain" |
| A(ii) | SQL injection, and the extra text placed after the fifth digit of a complete number in one bayops entry | "Identify the type of attack"; "Choose one of those lookups and use S1 to show where its valid part number ends and what comes after it" |
| A(iii) | The stockwatch choice, a trigger, a bayops row that fires it, and why the decoy stays silent | "Describe which of two additions would have warned staff about the bayops lookups"; "state what would make it alert and give an S2 row that would do so"; "explain why the other addition would have stayed silent" |
| A(iv) | Quantity updates as a change still permitted, and a suffixed S2 entry showing what the check keeps out | "Identify a change to stock data that the login would still permit"; "Use one rejected S2 entry with text after its part number to show what the check keeps out of queries" |

**Models and examples.** I scored each of the four model responses and all sixteen Part A examples under the printed rules.

- Each model response earns its point.
- Every earn example earns. The two that need care do: A(ii)'s second names no attack but describes one, which the note accepts, and A(iii)'s second uses a count whose third rejection is row 10.
- Every no-earn example fails for the reason its rule gives.
  - A(i), "floorlead corrected the number … in row 9": it cites only the accepted entry and says nothing of what the rejected ones contain, which the prompt asks for. The note states this line.
  - A(iii), "three rejections … in 30 minutes. Row 4 sets it off": row 4 is the second rejection, so the row does not fire the stated trigger.
  - A(iv), "It rejects mistakes like TF-9072 in S2 row 5": row 5 has no text after its number, so it shows nothing the check keeps out of a query.

**Near misses I tested against the rules.**

| Response | Outcome under the rules | Sound? |
|---|---|---|
| A(i): "Not an attack. The entries were rejected for format." | No credit. It repeats the logged reason and gives no feature of rows 5–7 | Yes. The same reason is logged for the bayops rows |
| A(ii): "SQL injection. Row 2 has a single quote after TF-20418." | Credit. The entry is named and the extra text is placed after the complete number | Yes. The rule scores placement, and the note says showing the format suffices, not that it is required |
| A(iii): a trigger of two rejections in 15 minutes, citing row 4 | Credit. Row 4 completes that count (805 seconds) | Yes |
| A(iii): any-rejection trigger, citing row 5 | No credit. Row 5 is floorlead's, and the rule needs a bayops row | Yes. The prompt asks what would have warned staff about the bayops lookups (see observation 2) |
| A(iii): decoy silent "because bayops only asked for TF-20418" | No credit. The rule needs the reason that no entry reached a query | Yes, see observation 1 |
| A(iv): "The login can still read every quantity." | No credit alone. The prompt asks for a change to stock data | Yes, and the note says so |

**Independence (rule 4.10).** A(iii) and A(iv) are scored "regardless of earlier answers". A(ii) is scored without reference to A(i), and A(i) loses nothing when a response also flags other entries. A student who calls the floorlead alert an attack can still earn the other three points, and no error is charged twice.

**Gates.** `apcy frq check exams/exam-5/frq.yaml` passes with 2 script-verified and 12 judgment-only criteria, and `apcy frq gate` passes. The Write part, D(ii), is unchanged and its command does what the prompt asks.

### C7 · Diversity inside the exam

- Part A now asks four different kinds of work: evaluate an alert, infer an attack, choose a detector, explain a pair of controls. No two share a task shape, and the first is a negative finding, which no other part or question in the exam is.
- Across the 14 parts the shapes are evaluate, infer, choose, explain, classify, document, predict, trace, choose, evaluate, apply-rule, justify, classify and compare. The three repeats (choose in A(iii) and C(ii), evaluate in A(i) and D(i), classify in B(i) and E(i)) sit on different sources and different LOs.
- Section I and the FRQ overlap in topic at three places only (Q29 and A(i), Q59 and A(iii), Q57 and A(iv)), and C4 shows the decisions differ in each.
- The Section I key string and item order are unchanged since round 5.

I found no repeated decision, formulaic stem or run of identical work.

### C8 · Presentation (changed pages)

I compared all 68 rows of `build/exam-5/pdf/pages.json` with my round 5 inventory in the ledger. Only the eight scoped pages differ, and none was added or removed.

| Document | Page | Resolution | Inspection |
|---|---|---|---|
| `section-ii.pdf` | 2 | 150 dpi | S2 title, four-line caption and all 11 numbered rows. Each row wraps once with a continuation arrow, and no field is split inside its brackets except `suffix=[two` / `hyphens]` in row 4, which breaks at the space and stays readable. Row numbers align |
| `section-ii.pdf` | 6 | 150 dpi | Part A(i): heading, "1 point", verb label, two-line prompt and a full ruled response area above the footer |
| `section-ii.pdf` | 7 | 150 dpi | Part A(ii): the same layout with a two-line prompt |
| `section-ii.pdf` | 8 | 150 dpi | Part A(iii): four-line prompt, complete, with the response area intact |
| `section-ii.pdf` | 9 | 150 dpi | Part A(iv): four-line prompt, complete, with the response area intact |
| `scoring-guidelines.pdf` | 1 | 150 dpi | Title, "14 points" and Part A(i) with its rule, two zero rules, model response, four examples, evidence line and note |
| `scoring-guidelines.pdf` | 2 | 150 dpi | Parts A(ii) and A(iii) complete. The A(iii) note ends above the closing rule and clears the footer |
| `scoring-guidelines.pdf` | 3 | 150 dpi | Parts A(iv) and B(i) complete |

Nothing is clipped. Headers, footers and page numbers are intact, labels ("Earns credit", "No credit", "Evidence", "Scorer note") sit on their lines, and I saw no broken character. The printed guideline text equals the record field for field.

### C9 · Other findings

- The `exams/exam-5/README.md` commands ran clean, apart from `make setup && make check` (step 4a). I ran `make setup` alone. The three record hashes in the README equal `build/exam-5/hashes.json`.
- `apcy guard` passes on a clean `git archive` export of the commit. In the worktree it lists only the PDFs my own build wrote under `build/`.
- `registry check`, `lint safety` and `lint style` pass. The only style warnings are on the `fx-verify` fixture. The new names (`stockwatch`, the 10.55.13.x addresses, `TF-` part numbers) pass the registry and safety checks.
- Part A stays introductory and defensive: an inert log, interpretation, a detector choice and a safeguard argument. It holds no payload and no steps.
- The wording of the new prompts and guidelines is plain and addressed to the student or the scorer. I found no production note in student-facing text.
- `tests/test_exam_5_evidence.py`, `tests/test_blueprint_freeze.py` and `tests/test_exam_readme.py` pass (18 tests). The evidence test recomputes the alert and the bayops gaps from the record and reaches the figures I computed by hand.
- I searched the repository outside `reviews/` for the old Part A labels and found no stale reference. `exams/exam-5/page-proof.md` makes no statement about S2 or Part A.

## Findings

### Earlier findings

| Id | Criterion | Earlier status | Status now | Reason |
|---|---|---|---|---|
| `fable-r1-01` | 8 | fixed (round 2) | fixed | Does not reopen. The changed pages break cleanly |
| `fable-r4-01` | 2 | fixed (round 5) | fixed | Does not reopen. Q08 is unchanged at hash `20ff102091e6` |

### New findings

None.

### Observations without deduction

1. **A(iii), a second reason for the decoy's silence.** A student may write that the decoy stays silent because every bayops lookup names `TF-20418`, a real part, and never the decoy's number. The earn rule requires the reason that no entry reached a query, so this response does not earn. I think that is right: the added text is there to change what a query returns, so a lookup that names another part could still return the decoy if it ran. The rejection is what keeps it silent. The rule decides the case, but no example or note shows it. A candidate note: "Saying only that the lookups name another part number does not explain the silence."
2. **A(iii), "an S2 row".** The prompt asks for "an S2 row that would do so" and the rule for "a bayops row". The first sentence of the prompt sets the purpose, warning staff about the bayops lookups, so a floorlead row does not answer it, and I do not deduct. A candidate wording that removes any doubt: "give one of those S2 rows that would do so".
3. **The chain presupposes its first answer in part.** A(ii) and A(iii) take the bayops lookups as an attack to be named and detected. A student unsure of A(i) may infer from them that the floorlead alert is the harmless one. The A(i) point still needs the content of rows 5–7, and its second zero rule refuses a verdict without that content, so the answer is not given away. I record it because rule 1.7 is the rule it would fall under if the verdict alone earned.
4. **A(iii) concept label.** The fingerprint concept is still `live-query-event-review`, the label from before the rework, and a test pins it. It is true of the keyed choice, a live trigger on lookup events. It does not say that the decision is now about a decoy's blind spot. A label such as `log-trigger-versus-decoy-blind-spot` would describe it better if the pin is ever lifted. This is for the batch tables, not this exam's score.
5. **A(ii) task shape.** A(ii) is `infer` and B(i), a like task on password attacks, is `classify`. Either word is true of A(ii), and the avoid list is clear under both (see C4), so nothing turns on it.
6. **A trigger that floods still earns.** The A(iii) note accepts any trigger that fires on a bayops row, including one on every rejection, which would also alert on each of floorlead's mistakes. After A(i) a student has just seen what that costs. Scoring alert quality would need a second point, so the rule is reasonable as it stands.

## Coverage

**Read in full at this build:**

| Document | Pages | How |
|---|---|---|
| `section-ii.pdf` | 1–19 | Text of every page, solved before any key was open. Pages 2 and 6–9 also as 150 dpi images |
| `section-i.pdf` | 1–21 | Text of every page, for C4, C5, C7 and C9 |
| `scoring-guidelines.pdf` | 1–8 | Text of every page, to score all 14 responses. Pages 1–3 also as 150 dpi images |

**Records and specs read:**

- `exams/exam-5/frq.yaml` (sources and Part A in full, the other parts through the rendered guidelines), `exams/exam-5/README.md` and the search of `page-proof.md`;
- the FRQ plan in `blueprints/exam-5.yaml`, the five rows of `blueprints/frq-matrix.yaml`, and the diff of `tests/test_exam_5_evidence.py`;
- `specs/framework/unit-5.yaml` (5.2.C, 5.5.B and all of 5.6), `skills.yaml`, and the avoid lists in `specs/calibration.yaml`;
- `docs/drafting/review-brief.md` and `docs/drafting/content-rules.md` in full;
- the stem and fingerprint of every unit on 5.6.E, 5.6.A, 5.6.C and 5.5.B in Exams 1–5;
- `build/dupes.md` and `build/leaks.md`;
- the fix summary, the ledger (round list, scores and my round 5 entry) and my round 1 and round 5 reports for format.

**Gates run on the host at this commit:**

| Command | Result |
|---|---|
| `apcy validate exams/exam-5` | ok |
| `apcy verify exams/exam-5` | ok, 21 script-verified and 39 conceptual |
| `apcy blueprint conform --complete exams/exam-5` | ok |
| `apcy keys check --complete exams/exam-5` | ok |
| `apcy compile exams/exam-5` and `--check` | ok. The host compile reproduced the container's `hashes.json` |
| `tests/test_exam_readme.py exam-5` | exit 0. Its output lines appear verbatim in the README |
| `apcy dupes` | 0 failing, 0 waived, 0 reported, 0 leak candidates |
| `apcy frq check exams/exam-5/frq.yaml` and `apcy frq gate` | pass |
| `apcy blueprint check` | ok, 5 blueprints |
| `apcy registry check`, `apcy lint safety`, `apcy lint style` | pass |
| `apcy guard` | passes on a clean export of `5b73b11` |
| `pytest` on `test_exam_5_evidence`, `test_blueprint_freeze` and `test_exam_readme` | 18 passed |
| `apcy council check` | ok before and after my entry |
| `make setup` | `uv sync --locked` ran clean |
| `make check` | not run (step 4a). No status is published yet on the commits named under Scores |

**Not read:** the course PDF, scratchpad discovery files, `bluebook-refs/`, `clones/` and `audits/`.

**Room note.** After my solves and scores were written, I ran one repository-wide text search for the old Part A labels. My filter to leave out `audits/`, `reviews/` and `build/` did not apply, because the search tool prints paths without a leading `./`. The search printed 20 lines: 11 from the Exam 5 blueprint and record, 7 from batch and blueprint reports under `reviews/`, and 2 from `reviews/exam-5/opus-r8.md`. None came from `audits/`. I opened none of those files and took nothing from the lines. I report it so the orchestrator can judge it.

**Limitations:**

- I did not re-solve the 60 Section I items. Their hashes equal those of my earlier full solves.
- I did not view the 60 unchanged pages again as images. Their hashes equal pages I inspected in earlier rounds.
- I did not run `make check`, the root README's render and release commands, or any mutation or permutation sweep.
- The time estimate for Section II is mine and untimed.
- I did not score the batch. The 5.6.E, 5.6.A, 5.6.C and 5.5.B cells and the Exam 5 FRQ row are the ones this change touches.

## Ledger entry

Appended to `reviews/exam-5/ledger.yaml`:

- stage `fable`, reviewer `claude-fable-5-2`, date 2026-12-20, `exam_hash` `e683eb07d209…`;
- scores 100 for criteria 1–9 and 100 Overall;
- `covered_items`: `frq` at `431fca0c2bfe…` with `full_solve: true`;
- no findings;
- report `reviews/exam-5/fable-r6.md`;
- `pages`: the 68 rows of `build/exam-5/pdf/pages.json`.

The build's `hashes.json` is copied to `reviews/exam-5/hashes-fable-r6.json`.
