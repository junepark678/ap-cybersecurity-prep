# Exam 3 · Opus council review · round 6

## 1. Header

| Field | Value |
|---|---|
| Exam | exam-3 |
| Stage | opus |
| Round | 6 |
| Reviewer model | claude-opus-5-5 |
| Date | 2026-12-20 |
| Commit reviewed | `4d63264065890bd73e1d8d7638e8e5d36cb9ca68` (branch `review/opus-r6-3`, from `review/astra-r11-3`) |
| exam_hash | `1d5016e23200190e52b52410bc0b141030a037de83682135715240b4bbb275cf`. Confirmed three ways: the bundle's `solve-table.yaml`, `build/exam-3/hashes.json` after the container render, and `python tests/test_exam_readme.py exam-3`. |
| frq_hash | `58e39514a8a6c7afedaaa1296134c577770ca3351fc06f8db7c5bf84b57d3f61` (unchanged since Opus round 1) |
| manifest_hash | `9e2d04a35fd4afef8c36a3ffcca1802d85c269ad5e508c995f4f812507b8e3ed` (unchanged) |
| Scope | `changed` (ruling R16): exam-3-q25, exam-3-q38, exam-3-q40 and exam-3-q56. Criteria 1–9 and Overall, with 5, 7 and 9 rescored over the whole exam. Criterion 8 covers the changed pages that `council next` lists: Section I pp. 7, 13, 14 and 20, and explanations pp. 6, 9, 10, 14 and 15. No pages were removed. `council next` lists no unresolved Opus finding. |

Astra approved this `exam_hash` at 100 in its round 11, the last ledger round before this one, so the stage order holds (P5).

Since my round 5 (`2a4c56c`), `reviews/exam-3/hashes-opus-r5.json` and the current `build/exam-3/hashes.json` differ only in `exam_hash` and the item hashes of exam-3-q25, q38, q40 and q56. Under `exams/exam-3`, the diff touches those four records, the README's reading load and hash lines, and `page-proof.md`. In `blueprints/exam-3.yaml`, only the fingerprint concepts of slots 25, 38, 40 and 56 changed. Their task shape, evidence kind, direction, planned key and difficulty are unchanged.

Order of work:

1. Fetched `review/astra-r11-3`, checked out the commit and ran `make setup`.
2. Rendered exam 3 in the Debian TeX container. Render check: 0 failures.
3. Ran `council next exam-3` and `council bundle exam-3 --stage opus`.
4. Solved Q25, Q38, Q40 and Q56 from the bundle `section-i.pdf` (pp. 7, 13, 14 and 20, viewed at 150 dpi) and saved `solve-table.yaml`. The only other file I read first was `specs/framework/` (the clean index), to confirm the cost ranking and the per-shell hash commands. The saved copy has SHA-256 `9acd4d3f9f2e14f27bab2b74760c09d3915b7e751bf4f1bca9e91190aafd00e5`.
5. Only then opened `sealed/`, the four item records, the diffs, the blueprint, `reviews/batch/opus-r1.md`, `astra-r10.md`, `astra-r11.md`, my `opus-r5.md` and the ledger.

## 2. Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 25 | `exam-3-q25` | `f6e1c78c994e` | A | A | yes | agree | - |
| 38 | `exam-3-q38` | `b2ecdcb3554b` | A | A | yes | flawed | opus-r6-01 |
| 40 | `exam-3-q40` | `bea77a9b56f6` | D | D | yes | agree | - |
| 56 | `exam-3-q56` | `b3d1f5abb582` | D | D | yes | agree | - |

I saved this reasoning before opening the key.

**Q25.** rpal fails in pairs: 14:00:05 and :08, 14:05:11 and :14, 14:10:17 and :20. Any three failures span more than five minutes (14:00:05 to 14:05:11 is 5:06, and 14:00:08 to 14:05:14 is 5:06), so the three-in-five-minutes lockout never fires. Steady pacing just outside the window points to online guessing paced to avoid the lockout (A). B ignores the pacing. C is refuted by the accepted sign-in for bsung at 14:07:30. D overclaims ("show"), and a mistyping owner would not produce evenly spaced pairs.

**Q38.** The digest has 40 hex characters, so it is SHA-1, the `shasum` default. It cannot be compared with a SHA-256 baseline, so the check is not valid. The index gives the Zsh form `shasum -a 256` (A). D's md5sum gives MD5. B ignores the algorithm mismatch. Before opening the key I flagged C: "Rerunning it in PowerShell gives SHA-256". If "it" is the check, as it must be in D, then the PowerShell check is `Get-FileHash … -Algorithm SHA256` in the index, and that does give SHA-256. If "it" is the shasum command, C is false. I solved A and recorded C for the key review.

**Q40.** Row 6 says serve-mon is passive and receives a copy of the traffic. It can alert but not block, so it is a NIDS. Row 3 shows only that it was running. Rows 1 and 2 are the first failure and the alert. D.

**Q56.** Two-year totals: P = 7,000 + 2 × 500 = $8,000; Q = 3,500 + 2 × 3,500 = $10,500; R = 1,000 + 2 × 4,000 = $9,000. With the cost ranking signature < anomaly < hybrid (index 3.5.D), P is signature, R anomaly and Q hybrid. The claim is wrong, so D. A uses the annual fees only ($8,000 and $7,000). B uses first-year cost for R ($5,000) with fees only for Q. C has the right totals with the anomaly and hybrid ranks reversed.

**FRQ.** Not in scope. Its hash `58e39514a8a6…` is unchanged, so my round-1 score of 14/14 carries over.

## 3. Scores

| Criterion | Score | Findings that lowered it | Basis |
|---|---|---|---|
| 1 Correctness | 100 | – | All four re-solves agree with the key. Q25: the lockout arithmetic above holds, and the stem says the log is complete for 14:00–14:15, which supports the reading that rpal never succeeded. Q56: the totals above match the explanation and option evidence. Q40: the log's times run forward and row 6 decides. Q38: the 40-character digest is consistent with SHA-1 from a plain `shasum`. All four are `kind: none`, and each needs judgment or reading that no hook can do (a log pattern, interpreting a mismatch, a sensor mode and a claim about method labels). I do not count C in Q38 as a second key, because it names no command and the stem frames a Zsh rerun. I record the open reading under criterion 3 (rule 3.2, opus-r6-01). The other 56 items and the FRQ keep full Opus solves at unchanged hashes (P34). |
| 2 Alignment | 100 | – | Q25 traces to 4.4.D.1 (a failed sign-in pattern read as an attack indicator), skill 3.D. Q38 traces to 5.6.D.2 (per-shell SHA-256 commands; unit-5 line 768 names `shasum -a 256` for Zsh and `Get-FileHash` for PowerShell), skill 3.A. Q40 traces to 3.5.A.2 (a NIDS alerts and takes no countermeasure), skill 3.A. Q56 traces to 3.5.D.2 (cost ranking: signature cheapest, anomaly more, hybrid most), skill 3.C. Nothing the keys need lies outside the index. Difficulties are honest: Q40 easy at 50 s, Q25 and Q38 medium at 72 s and 60 s, and Q56 hard at 92 s for three totals plus a ranking. All are `ai_support: none` to match their slots. `blueprint conform --complete` passes over all five exams. |
| 3 Distractors | 96 | opus-r6-01 (−4) | Q25: each distractor carries one error (no lockout means no attack, outage, user error). A is the longest option (87 characters against 53–71), but B also names the lockout, and only 4 of 60 keys on the form are the unique longest option. I did not record it. Q40: rows 1, 2, 3 and 6 are in ascending order, fixed, with the key at planned D. Each wrong row is decidable. Q56: the four options are parallel (verdict, R's label and amount, Q's label and amount) at 74–76 characters. Each distractor follows one consistent wrong method (fees only, first year, reversed rank), so each is plausible and decidably wrong. Q38: A, B and D are sound. C is open under one reading of "it" (opus-r6-01). `keys check --complete` passes over all five exams. |
| 4 Novelty | 100 | – | `apcy dupes`: 385 items and 70 FRQ parts, 0 failing, 0 waived, 0 reported and 0 leak candidates. I read `build/dupes.md` and `build/leaks.md`. The new concepts describe the items. Q38's `locate/inverse` still fits: the student works back from the mismatch to the missing option in the command. Cross-exam checks follow under section 4. |
| 5 Whole-exam construction | 100 | – | Over all five exams, validate, verify, `blueprint conform --complete`, `keys check --complete`, `blueprint check`, both compile forms and each README test pass. The key string is unchanged, because all four items keep their planned keys. Each letter appears 15 times and the longest run is 3. The README's figures (60 questions, 16 in 5 shared sets, 6,217 words, 4,007 s) are reproduced by `test_exam_readme.py`, which leaves 793 s of the 80 minutes. The exam hash in the README matches the build. Difficulty is 16 easy, 29 medium and 15 hard. Sets, the FRQ plan and the R6 assumptions are unchanged. |
| 6 FRQ | 100 | – | The FRQ is unchanged (same `frq_hash`). `apcy frq check exams/exam-3/frq.yaml` passes (5 script-verified, 9 judgment-only), and so does `apcy frq gate`. |
| 7 Diversity | 100 | – | The four changed items keep their slots' task shape, evidence kind and direction, so the LO, shape and direction groupings from round 5 hold. Within exam 3: Q25 (one account, paced under a lockout) differs from FRQ B (spraying, with one failure per account across six users). The FRQ's own no-earn example contrasts the two. Q56 (cost) joins Q07 (speed and fresh signatures), Q12 (false alarms and evasion) and Q47 (where hybrid goes), so each detection-method item turns on a different property. Q40 is the only NIDS/NIPS item. Q37 and Q38 sit side by side and both concern digest baselines. Q37 asks which comparison shows a change, and Q38 asks whether a mismatch is valid at all. The decisions differ, and B in Q38 is the error Q37 does not invite. Neither section supplies another item's answer. I found no formulaic run or key pattern by task. |
| 8 Presentation | 100 | – | Exactly nine of the 66 page hashes differ from my round-5 rows. They are the nine pages `council next` lists, and none was removed. I viewed all nine at 150 dpi. Section I p. 7: Q25's seven-row log, stem and options fit below Q24 with no clipping. P. 13: Q38's two-line terminal and four options stay together below Q37. P. 14: Q39's two tables and Q40's six-row log (with a wrapped row 6 marked by the continuation arrow) are legible. P. 20: Q55's figure and Q56's stem-only item fit, with the dollar amounts intact. Explanations pp. 6, 9, 10 and 14 show Q25, Q38, Q40 and Q56 with the right answers, and their text matches the records. P. 15 (Q58–Q60) only reflowed. No page carries production notes. The bundle `section-i.pdf` and `sealed/explanations.pdf` are byte-identical to the build copies. |
| 9 Other | 100 | – | All 35 README commands for Exams 1–5 exit 0 (validate, verify, conform, keys, compile, compile `--check` and the README test). `registry check`, `lint safety` and `lint style` pass, with style warnings only on fixture fx-verify. `apcy guard` fails only on 14 git-ignored PDFs under `build/`. The private Q40 note now describes the six-row log and row 6. Firline Sports, Whiteplume Acoustics, Highreed Conservatory, score-ws and 10.53.x are in the exam-3 namespace, and 203.0.113.121 is a documentation address. All four items are introductory and defensive. `make check` was not run (step 4a). This commit has no published statuses yet, and the orchestrator runs the full local gate before merge. |
| **Overall** | **96** | opus-r6-01 | Lowest of criteria 1–9. |

## 4. Findings

### Restated earlier findings (P30)

`council next` lists no open or disputed Opus finding. `opus-r1-01`, `opus-r1-02` and `opus-r2-01` stay fixed. Astra's round 10 findings belong to Astra. Their fixes are part of the content I reviewed, and I found the Q56 options, the Q38 evidence line and the Q40 note as `7e18309` describes them.

### New findings

#### opus-r6-01 · Q38 · criterion 3 · Major · −4 · open

- **Location:** `exams/exam-3/items/q38.yaml`, options C and D (Section I p. 13); option evidence C and the explanation (explanations p. 9).
- **Rule:** 3.2: "No distractor is right under a reading the stem leaves open." Also 3.3 (parallel options).
- **Finding:** C reads "The check is not valid yet. Rerunning it in PowerShell gives SHA-256." The record treats "it" as the displayed command (`shasum music.txt`). On that reading, C is false, and that is what the option evidence and explanation say ("Running the same command in PowerShell would still leave out -a 256"). But in D, "Rerunning it with md5sum gives SHA-256", "it" can only be the check, because you cannot rerun `shasum` with md5sum. A reads "Rerunning shasum with -a 256" and names the command. So C and D share a referent, the check, and A uses a different one. On the check reading, C is right. The index (unit-5, 5.6.D.2) gives PowerShell's SHA-256 check as `Get-FileHash testfile -Algorithm SHA256`, so redoing the check in PowerShell does give SHA-256. A student who knows the indexed table can defend C. The explanation's rebuttal depends on a referent the option never states.
- **Why it is not critical:** A remains the only option that names a complete rerun, and the stem frames the task in Zsh. A strong student should still choose A, so I keep criterion 1 at 100. Still, C is not decidably wrong under every reading the wording leaves open.
- **Verified by:** the record at this commit (lines 33–57), Section I p. 13 and explanations p. 9 at 150 dpi, and `specs/framework/unit-5.yaml` line 768.
- **Candidate fix:** state the referent in each option, with parallel grammar. For example, C: "The check is not valid yet. Running shasum music.txt in PowerShell gives SHA-256." D: "The check is not valid yet. Running md5sum on music.txt gives SHA-256." Then C's evidence line applies exactly as written.
- **Status:** open.

### Batch findings behind this change

I read `reviews/batch/opus-r1.md` after saving my solves. Batch statuses are for the batch round to set. My judgment on the exam-3 content:

- **batch-opus-r1-07 (Exam 2 Q23 and Exam 3 Q25): gone.** Exam 2 Q23 still reads a dense burst (17 failures in 30 s against a stated normal). Q25 now spaces six failures in pairs about five minutes apart. To find the attack, the student must check the stated lockout window and see that the spacing evades it. That is the batch candidate fix ("failures spaced to stay under a lockout window"). No new collision: Exam 1 Q08 sets a threshold value, Exam 1 Q28 ranks lockout against offline cracking, Exam 1 FRQ B(i) explains how a lockout caps guesses, and Exam 4 FRQ B(ii) explains why offline guessing leaves no failures. None asks the student to recognize pacing under a lockout.
- **batch-opus-r1-08 (Exam 3 Q38 and Exam 4 Q57): gone.** The old grid (right utility × right file) is gone. Exam 4 Q57 still chooses Get-FileHash on the baseline's own file. Q38 now gives one output and asks whether a mismatch is evidence of change, which is the interpretation decision the batch finding suggested. Exam 1 Q60 (a renamed file matches), Exam 2 Q46 (required revision) and Exam 5 Q43 (change window) differ.
- **batch-opus-r1-11 (Exam 3 Q40 and Exam 5 Q46): gone.** The old mixed NIDS/NIPS log is gone. Q40 has one sensor and works back from continued attempts to its passive status. Exam 5 Q46 still matches a block to the NIPS alert by time. On the flagged neighbour, Exam 2 Q11 is stem-only and asks what an inline NIPS can do alone (detect and drop). Q40 asks which log row explains why a passive sensor did not block. The items need different evidence and decisions, so this is no repeat.
- **batch-opus-r1-02 (Exam 3 Q56 and Exam 4 Q10): gone.** Q56 has no budget and no requirement for anomaly coverage. The student labels bids by two-year cost and judges a claim based on the annual fee. Exam 4 Q10 still justifies anomaly detection within a budget. Exam 5 Q55 (5.6.B) compares two ways to pay for file checks, which is a different LO and decision.

The other flagged neighbours (e1 q22/e5 q39, e5 q08/e2 q06/e1 q18, e1 q33/e2 q54) involve no exam-3 item, and none of their decisions overlaps the four changed items.

### Observations considered and not recorded

- Q25's key is its longest option. It is not a reliable cue: B also mentions the lockout, and the form's longest-is-key rate is 4 of 60.
- Q40's process label `ids[118]` appears in rows 2, 3 and 6. A student could read "ids" in row 2 as a sign of a detection-only device. But the label does not say how the sensor is attached, and only row 6 states that it sees a copy of the traffic. B's evidence line handles this, so I did not record it.

## 5. Coverage

### Pages

| Document | Pages | How |
|---|---|---|
| section-i.pdf | 7, 13, 14, 20 | Rasterized with `pdftoppm -r 150` and viewed before the key was opened. Q25, Q38, Q40 and Q56 were solved from these pages. |
| explanations.pdf (sealed) | 6, 9, 10, 14, 15 | Rasterized at 150 dpi and viewed after the solves were saved. |
| All seven documents (66 pages) | other 57 | Not re-inspected. Each SHA-256 in `build/exam-3/pdf/pages.json` equals the matching row of my round-5 ledger entry. |

### Records and files read

- Before the solves: the bundle `section-i.pdf` pp. 7, 13, 14 and 20; `specs/framework/unit-3.yaml` (3.5.A, 3.5.D) and `unit-5.yaml` (5.6.D) by search.
- After the solves: `exams/exam-3/items/q25.yaml`, `q38.yaml`, `q40.yaml` and `q56.yaml`; `git diff 2a4c56c..HEAD` of `exams/exam-3` and `blueprints/exam-3.yaml`; commit `7e18309`; content rules 3.x, 5.x and 6.1; skills 3.A, 3.C and 3.D; Exam 3 Q07, Q12, Q32, Q37, Q47 and FRQ B; Exam 1 Q08, Q28 and FRQ B; Exam 2 Q11 and Q23; Exam 4 FRQ B; Exam 5 Q46; key, LO, fingerprint and option-length fields of all 60 exam-3 records; `reviews/batch/opus-r1.md` findings 02, 04, 07, 08, 09 and 11 and its LO rows; `reviews/exam-3/astra-r10.md`, `astra-r11.md`, `opus-r5.md` and the ledger.
- I did not open the CED, scratchpad discovery files, `bluebook-refs/`, `clones/` or `audits/`. I read no Fable report.

### Commands run at this commit

| Command | Result |
|---|---|
| `make setup` | ok |
| `sh render-container.sh . 3` (compile and render in the container) | render check: 0 failures |
| `apcy council next exam-3` | stage opus; changed scope q25, q38, q40, q56; criterion 8 pages section-i 7, 13, 14, 20 and explanations 6, 9, 10, 14, 15, none removed; no unresolved findings |
| `apcy council bundle exam-3 --stage opus` | ok |
| README commands for each of exams 1–5: `validate`, `verify`, `blueprint conform --complete`, `keys check --complete`, `compile`, `compile --check`, `python tests/test_exam_readme.py exam-N` | all 35 exit 0. Host compile left `build/exam-3/hashes.json` and `pages.json` byte-identical to the container output. |
| `apcy validate` over all five exams | ok (5 targets) |
| `apcy verify exams/exam-3` | ok; 15 script-verified, 45 conceptual (Q25, Q38, Q40 and Q56 conceptual) |
| `apcy dupes` | 385 items, 70 FRQ parts; 0 failing, 0 waived, 0 reported, 0 leak candidates |
| `apcy blueprint check` | ok (5 blueprints) |
| `apcy frq check exams/exam-3/frq.yaml`; `apcy frq gate` | pass |
| `apcy registry check`, `apcy lint safety`, `apcy lint style` | pass (style warning only on fixture fx-verify) |
| `pytest -q tests/test_exam_3_evidence.py tests/test_exam_3_access_and_integrity.py tests/test_exam_3_routes.py` | 59 passed |
| `pytest -q tests/test_exam_plans.py tests/test_blueprint_freeze.py` | 119 passed |
| `pytest -q tests/test_verify_*.py` | 2118 passed |
| `pytest -q tests/test_exam_readme.py` | 7 passed |
| `apcy guard` | Fails only on 14 git-ignored `build/` PDFs. |
| `make check` | Not run (step 4a). No published statuses on `4d63264` yet; the orchestrator runs the full local gate before merge. |

### Not covered

- I did not run `make check` myself (step 4a), and no verified status is published on `4d63264` yet.
- I did not re-solve the 56 unchanged items or the FRQ. Their earlier full Opus solves carry over at unchanged hashes (P34).
- I did not re-view the 57 unchanged pages. Their hashes equal my round-5 rows.
- I did not set any batch finding's status. That belongs to the batch round.

## 6. Ledger entry

Appended to `reviews/exam-3/ledger.yaml`:

```yaml
- stage: opus
  reviewer_model: claude-opus-5-5
  date: '2026-12-20'
  exam_hash: 1d5016e23200190e52b52410bc0b141030a037de83682135715240b4bbb275cf
  scores: {'1': 100, '2': 100, '3': 96, '4': 100, '5': 100, '6': 100, '7': 100, '8': 100, '9': 100, overall: 96}
  covered_items:
    - {id: exam-3-q25, hash: f6e1c78c994e4912e73f176551b296173971551ea3081446915d0c2ea95f937e, full_solve: true}
    - {id: exam-3-q38, hash: b2ecdcb3554b3dd9ca3169bd39b1bcccec7fb6d9e5623be76236b007791383f3, full_solve: true}
    - {id: exam-3-q40, hash: bea77a9b56f6ef089c83fbf32c6ccd8c1fc85c29e0c31aa60419892843bf23db, full_solve: true}
    - {id: exam-3-q56, hash: b3d1f5abb582f5420f04cafabdb11ee25560cac59845a07c93ac67b448714128, full_solve: true}
  findings:
    - {id: opus-r6-01, status: open, item: exam-3-q38, criterion: '3', summary: "In C, \"Rerunning it in PowerShell\" can refer to the check, as \"it\" does in D, and on that reading Get-FileHash gives SHA-256, so C is not decidably wrong."}
  report: reviews/exam-3/opus-r6.md
  pages: [66 rows from build/exam-3/pdf/pages.json]
```
