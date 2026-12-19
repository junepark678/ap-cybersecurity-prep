# Exam 5 · Opus council review, round 2

## Header

| Field | Value |
|---|---|
| Exam | `exam-5` |
| Stage | `opus` |
| Round | 2 (`opus-r2`), changed-item re-review under ruling R16 |
| Reviewer model | `claude-opus-5-5` |
| Date | 2026-12-20 |
| `exam_hash` | `535cc9133b3ff28a26646e3ff1caa1349c6ab244c3eac8244df186982e999332` |
| `frq_hash` | `73d6d47bc6edef66d63e0ae2e1e34a5ae034b5f4112a6fe2ace470e7b5bb94a1` (unchanged since `opus-r1`) |
| `manifest_hash` | `0667c3880adde0db23bcdb06a3c0866b85389f8dcb0bbf28dae6f78da49e2893` |
| Build commit | `9aa193418832e075f6f6fa7c17bcc5714f3d0229` (from `integrate/r3-fixes`), checked out as `review/opus-r2-5` |
| Scope | `changed`. Items: `exam-5-q13`, `q14`, `q17`, `q18`, `q30`, `q31`, `q43`, `q44`, `q45`, `q46`, `q58`. Criteria 1–9 and Overall. Criterion 8: all 68 pages, because `council next` reports `criterion_8.scope: all` |

`uv run apcy council next exam-5`, run after the container compile and render, returned stage `opus`, the 11 items above, every criterion, all 68 pages, and unresolved findings `opus-r1-01` to `opus-r1-06`. The build's `hashes.json` gives the same `exam_hash`.

### Order of work

1. Compiled and rendered Exam 5 in the Debian TeX container (`render check: 0 failure(s)`). Ran `council next` and `council bundle exam-5 --stage opus`. The bundle PDFs are byte-identical to `build/exam-5/pdf`.
2. Solved the 11 scoped items from `section-i.pdf` alone and saved them to the bundle's `solve-table.yaml` at 01:47 KST. A scratch copy went to my session scratchpad.
3. Only after that did I open `opus-r1.md`, the ledger, `key.csv`, the item records, `sealed/` and the record diff since the round 1 build (`de6b68a`).

The FRQ hash is unchanged from round 1 (`73d6d47b…`), so the FRQ keeps its round 1 full solve under P34. I did not solve it again.

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 13 | `exam-5-q13` | `1492cecfe612` | D | D | yes | agree | - |
| 14 | `exam-5-q14` | `db4f7caf0319` | D | D | yes | agree | - |
| 17 | `exam-5-q17` | `504186819d74` | D | D | yes | agree | - |
| 18 | `exam-5-q18` | `47c5f5972997` | B | B | yes | agree | - |
| 30 | `exam-5-q30` | `c3b41e3715f7` | A | A | yes | agree | - |
| 31 | `exam-5-q31` | `a138b54339f8` | A | A | yes | agree | - |
| 43 | `exam-5-q43` | `d07f92677ff0` | C | C | yes | agree | - |
| 44 | `exam-5-q44` | `9f3e0be4342a` | C | C | yes | agree | - |
| 45 | `exam-5-q45` | `a969261769d9` | B | B | yes | agree | - |
| 46 | `exam-5-q46` | `c41f258b6237` | C | C | yes | agree | - |
| 58 | `exam-5-q58` | `e5725287cf8a` | B | B | yes | agree | - |

My reasoning before I opened any key:

- **Q13 (D).** UP-27 installed on mint-scan and mint-pad. It failed on mint-kiosk (disk full), so the kiosk is still exposed. mint-ws lacks the label-scan service, so it is not exposed to this flaw. B and C both call mint-ws exposed, and A ignores the failure.
- **Q14 (D).** The courier sorting hub has 310 false alerts a day, and every threat it faces has a published signature. Moving it to signature-based detection cuts the most workload and keeps detection. B would leave the dispatch office blind to two unsigned tools. A and C add or keep anomaly noise.
- **Q17 (D).** The lobby tablet stores the pay records and is used unsupervised every day, so it is high. The office tablet never saved the records and is supervised, so it is moderate. C has the right ratings, but the stem says the printing loss does not interrupt deliveries.
- **Q18 (B).** A programmer can assess the code. The rule hides the phone number, and the change leaves it visible. C objects to the town, which is allowed. D's clerk is not qualified.
- **Q30 (A).** Rule 6 (deny inbound TCP 443 from .38) lies entirely inside rule 4 (allow inbound TCP 443 from .38 to .57), so rule 6 never decides a packet. Rule 5 still decides .58 to .67, rule 7 is port 8443, and rule 2 is outbound. I checked every other rule: only rule 6 is fully shadowed.
- **Q31 (A).** By the pigeonhole principle, more distinct inputs than digest values forces a collision. C is a repeated input, not two different records. B compares a count with bits. D describes something that is not a hash.
- **Q43 (C).** orders.csv matched at 08:20 and first differs at 08:45, and no approval covers it. That is possible tampering, after 08:20 and by 08:45. binmap.txt changed between 08:20 and 08:30, but its new digest is the approved 5c8ecbbe update, so B mislabels it. A and D give wrong intervals.
- **Q44 (C).** Reports run at 08:00, 09:00 and 10:00, and the edit is at 09:05. The first report that can show it is 10:00, which is 40 minutes after the 09:20 due time. D counts from the edit instead. A comes before the edit, and B is not a scheduled report.
- **Q45 (B).** In `-r--rw----` the owner has `r--`, the group `rw-` and others `---`. Only the group class can write.
- **Q46 (C).** The block is at 13:50:06, so the alert came at 13:50:03. Two alerts about P carry that time: row 2 (NIDS, which cannot block) and row 3 (NIPS). That leaves row 3. Row 1 concerns Q, and row 4 comes 2 s before the block.
- **Q58 (B).** The cutoff is 80% and the score is 84%. The alert says the model rates the event as probably malicious, so it needs checking. It is not confirmation (A), not a share of packets (C), and not below the cutoff (D).

`apcy verify exams/exam-5` script-verifies Q30 and Q43 to Q46 and lists Q13, Q14, Q17, Q18, Q31 and Q58 as conceptual. I recomputed Q30, Q43, Q44, Q45 and Q46 by hand above. The six conceptual items need judgment or a definition, as their `kind: none` says.

### Section II (`frq`, 14 points)

The FRQ hash equals round 1's, so its round 1 solve carries over (P34). That solve scored 14 of 14 before and after reading the guidelines. I reread all 19 Section II pages and all 8 scoring-guideline pages at this build for criteria 5, 7 and 8. Their content is unchanged.

## Scores

| Criterion | Score | Lowered by |
|---|---|---|
| 1 Item correctness | 100 | - |
| 2 Framework alignment and calibration | 100 | - (opus-r1-01 fixed) |
| 3 Distractor quality and answer spotting | 100 | - (opus-r1-02 fixed) |
| 4 Novelty and leakage | 100 | - |
| 5 Whole-exam construction | 100 | - |
| 6 FRQ and scoring guidelines | 100 | - |
| 7 Diversity inside the exam | 100 | - (opus-r1-05 fixed) |
| 8 Presentation | 100 | - (opus-r1-03, opus-r1-04 fixed) |
| 9 Other findings | 100 | - (opus-r1-06 fixed) |
| **Overall** | **100** | Lowest of 1 to 9 |

Coverage behind each score:

- **C1, C2, C3, C4 and C6** rest on full solves of all 60 items and the FRQ at current hashes. That is the 11 items solved here, plus 49 items and the FRQ whose hashes have not changed since my round 1 full solves.
- **C2.** For the changed items, I read each LO and EK in `specs/framework/unit-3/4/5.yaml` and each skill in `skills.yaml`:
  - Q30 traces to 3.4.B.2 (first match) and Q46 to 3.5.A.2/3.5.A.3.
  - Q45 traces to 5.2.D.3 (owner, group, others order). Its 2.C tag fits as "what the setting actually grants": the unusual owner mode `r--` is the trap.
  - Q13 traces to 4.3.C.1/2, Q14 to 3.5.D, Q31 to 4.2.A.2, Q43 to 5.6.D, Q44 to 5.6.C.2 and Q58 to 3.5.B.
  - `blueprint conform --complete` passes.
- **C4.** `apcy dupes` covered 385 items and 70 FRQ parts with 0 failing, 0 waived and 0 reported pairs. `build/leaks.md` lists 0 candidates. I read both reports.
  - The rewritten Q30, Q45 and Q46 give nothing away. No other item says a NIDS cannot block, and no item or FRQ source names a shadowed ACL rule or Q45's `r--rw----` mode.
- **C5.** The README's recorded `exam_hash`, reading load (6,238 words) and time (4,065 s, about 68 of 80 minutes) match the build. `tests/test_exam_readme.py exam-5` passes.
  - The key grid is 15 each of A, B, C and D. The longest run of one letter is 3.
  - `blueprint check`, `blueprint conform --complete` and `keys check --complete` pass.
- **C7.** The whole exam was reread. Q30 now asks for the rule that first-match order makes unreachable. No other item or FRQ part asks that: Q11 asks about the default action, Q50 about scoping Allow rules, C(i) about tracing a packet and C(ii) about placing a rule.
  - Q45 now asks which classes a mode lets write. D(i) checks a mode against a policy, D(iii) maps a named non-member to others, and E(ii) separates application roles from file rights. Q45 maps no account to a class.
- **C8.** I inspected all 68 pages at 150 dpi. See Coverage.
- **C9.** README commands, `validate`, `verify`, `dupes`, `registry check`, `lint safety`, `lint style`, `compile --check` and `guard` were all run and read. `make setup` and `make check` were not run, per orchestrator ruling 4a: verified-content/guard published on `9aa193418832`. Results are under Coverage.

## Findings

No new findings. Each round 1 finding, checked again at this build:

### opus-r1-01 · Criterion 2 · Major · −4 → fixed

- **Then:** the key relied on a NIDS alert triggering a NIPS block, a hand-off the index never teaches.
- **Now:** `exams/exam-5/items/q46.yaml` and Section I page 17 show a new stem: "One system acted on its own alert about source P by blocking that source exactly 3 seconds later. Which alert prompted the block?" The key is C, "The NIPS alert in row 3". The log has a NIPS alert on Q (row 1), a NIDS alert on P (row 2) and a NIPS alert on P (row 3), all at 13:50:03, plus a NIPS alert on P at 13:50:04 (row 4).
  - The key now rests only on 3.5.A.2 (a NIDS only reports) and 3.5.A.3 (a NIPS acts on its own analysis). Explanations page 13 says so.
  - The candidate fix from round 1 was adopted, and I reviewed it as a new item (solve above).
- **Status:** fixed.

### opus-r1-02 · Criterion 3 · Minor · −1 → fixed

- **Then:** `runner_up` named A. C was the closest wrong letter.
- **Now:** `q17.yaml` sets `runner_up.option: C`, with the reason that C predicts a halt to deliveries while the flaw exhausts printing without interrupting them. That matches my solve. Stem and options are unchanged (Section I page 7 hash unchanged).
- **Status:** fixed.

### opus-r1-03 · Criterion 8 · Minor · −1 → fixed

- **Then:** the Q13, Q14 and Q58 explanations used rubric labels and "X is correct" openers.
- **Now:** explanations pages 4 (Q13), 5 (Q14) and 16 (Q58) state the reasoning directly, and the option lines carry no "Defeated:" or "Supported:" label. A text search of `explanations.pdf` for `is correct`, `is best supported`, `Defeated` and `Supported:` returns nothing.
  - Each distractor is still explained on its own option line, as rule 6.5 requires.
- **Status:** fixed.

### opus-r1-04 · Criterion 8 · Minor · −1 → fixed

- **Then:** the Q18 option A line had no verb, and Q31 printed `2^n`.
- **Now:** explanations page 6 reads "Hiding the street removes only one of the two prohibited details." Page 9 reads "2 to the power n". No caret appears anywhere in `explanations.pdf`.
- **Status:** fixed.

### opus-r1-05 · Criterion 7 · Minor · −2 → fixed

- **Then:** two decisions repeated across sections: first-match tracing (Q30 and C(i)) and resolving the permission class for a named account (Q45, D(iii) and E(ii)).
- **Now:**
  - Q30 (`q30.yaml`, Section I page 11) asks which rule cannot decide any packet under first-match order, and which earlier rule causes this. That is shadowed-rule detection. C(i) still traces one packet through the rules, which is a different decision on the same EK.
  - Q45 (`q45.yaml`, `exam-5-s04`, Section I page 16) now reads `-r--rw----` and asks which classes can write. It no longer maps a named account to a class, so D(iii) and E(ii) do not repeat it. D(i) also reads a triplet, but its decision is a policy gap in one class. Q45's decision is which classes a mode lets write.
- **Status:** fixed.

### opus-r1-06 · Criterion 9 · Minor · −1 → fixed

- **Then:** in Q13 and Q46, host names crossed between the exam's fictional organizations.
- **Now:**
  - The Q13 clients are mint-scan, mint-pad, mint-kiosk and mint-ws. "mint-" is Rivermint's prefix (mint-sort in Q6 and Q54), and the update server parcel-mon is Rivermint's too.
  - The Q46 Bricklace log now comes from lace-sensor. All new names are in the exam-5 hostname namespace in `registry/scenarios.yaml`, and `registry check` passes.
- **Status:** fixed.

### Observations without deduction

- **Unused roster in set 43–45.** `exam-5-s04` still prints `shifttech members: tnovik, ejin`, and the set introduction still mentions a "complete group roster". No item in the set now needs the roster. It lengthens reading slightly, and because ejin is both owner and a group member, it makes option C more tempting. Q45 asks about classes, so the item stays decidable. This is not a defect under any rule.
- **Unattributed host lists.** Q42's software inventory lists slate-ws, lace-kiosk, part-scan and bench-ap without naming an organization. Q54 (Rivermint) lists fern-dock and part-scan, which no other item ties to another organization. Neither shows a host used by two named organizations, which was the defect in opus-r1-06. Both items are unchanged since round 1.
- **Q45 and D(i).** Both read a permission triplet for the write bit. Their decisions differ, as set out under opus-r1-05.

## Coverage

**Read in full at this build:**

| Document | Pages | How |
|---|---|---|
| `section-i.pdf` | 1–21 | 150 dpi PNG. Pages 6, 11, 16 and 17 (changed) were viewed one per image; the rest two per image. Text extraction also used. Items in scope were solved before any key. |
| `section-ii.pdf` | 1–19 | 150 dpi PNG, two per image, plus text extraction |
| `answer-sheet.pdf` | 1 | 150 dpi PNG |
| `answer-key.pdf` | 1–2 | 150 dpi PNG. Keys and alignment checked against `key.csv` and my solves |
| `explanations.pdf` | 1–16 | 150 dpi PNG. Pages 4, 5, 6, 9, 12, 13 and 16 (changed) viewed one per image; the rest two per image. Text searched for labels and carets |
| `scoring-guidelines.pdf` | 1–8 | 150 dpi PNG, two per image |
| `score-worksheet.pdf` | 1 | 150 dpi PNG. The worked example 37×70/60 + 9×30/14 = 62.45 is correct |

That makes 68 pages, matching the 68 rows of `build/exam-5/pdf/pages.json`. Compared with my round 1 page inventory, 11 page hashes changed: Section I pages 6, 11, 16 and 17, and explanations pages 4, 5, 6, 9, 12, 13 and 16. No page was removed. On every page I checked legibility, clipping, page breaks, tables, logs, figures, numbering, references and answer space. I found no defect.

**Records and specs read:**

- The 11 changed item records and `exam-5-s04`, plus the full record diff from `de6b68a` (the round 1 build) to this commit.
- `exams/exam-5/README.md`, `registry/scenarios.yaml` (exam-5 namespace), and the skills and LOs listed under C2.
- `build/dupes.md`, `build/leaks.md` and my own round 1 report.

**Gates run on the host at this commit:**

| Command | Result |
|---|---|
| `apcy validate exams/exam-5` | ok |
| `apcy verify exams/exam-5` | ok: 22 script-verified, 38 conceptual |
| `apcy blueprint conform --complete exams/exam-5` | ok (notice: reading-load mean not checked, 1 of 5 exams) |
| `apcy keys check --complete exams/exam-5` | ok |
| `apcy compile exams/exam-5 --check` | ok |
| `apcy blueprint check` | ok (5 blueprints) |
| `apcy frq check exams/exam-5/frq.yaml` | passes: 2 script-verified, 12 judgment-only |
| `apcy dupes` | 0 failing, 0 waived, 0 reported, 0 leak candidates |
| `apcy registry check` | content lint passed |
| `apcy lint safety` | content lint passed |
| `apcy lint style` | passed; warnings only on `fx-verify` fixtures, none on exam-5 |
| `apcy guard` | passed on a clean `git archive` export of this commit. In the worktree it flags only the gitignored render output under `build/` |
| `tests/test_exam_readme.py exam-5` | exit 0 |
| `make setup && make check` | not run (ruling 4a); verified-content/guard published on `9aa193418832` |

**Not read:** the course PDF, scratchpad discovery files, `bluebook-refs/`, `clones/`, `audits/`, and any later-stage report. I did not open the Astra reports for Exam 5. From the ledger I read only its structure and earlier rounds' hashes and scores, and only after my solves were saved.

**Limitations:**

1. I did not re-solve the FRQ. Its hash is unchanged, so P34 carries my round 1 solve forward.
2. I did not re-solve the 49 unchanged items. Their hashes match my round 1 full solves.

## Ledger entry

This round is appended to `reviews/exam-5/ledger.yaml`. It has stage `opus`, reviewer `claude-opus-5-5`, date 2026-12-20 and `exam_hash` `535cc913…`, with every score 100 including Overall. `covered_items` holds the 11 items above at their current hashes, each with `full_solve: true`. The findings are `opus-r1-01` to `opus-r1-06`, all `fixed`. The report is `reviews/exam-5/opus-r2.md`, and the 68 `pages` rows come from `build/exam-5/pdf/pages.json`. The hashes file is `reviews/exam-5/hashes-opus-r2.json`, a copy of `build/exam-5/hashes.json`.
