# Exam 5 · Opus council review, round 1

## Header

| Field | Value |
|---|---|
| Exam | `exam-5` |
| Stage | `opus` |
| Round | 1 (`opus-r1`) |
| Reviewer model | `claude-opus-5-5` |
| Date | 2026-12-20 |
| `exam_hash` | `b57352b2c204126c2dc1928b6df980239fe789abde001336a008b5dad5241a43` |
| `frq_hash` | `73d6d47bc6edef66d63e0ae2e1e34a5ae034b5f4112a6fe2ace470e7b5bb94a1` |
| `manifest_hash` | `0667c3880adde0db23bcdb06a3c0866b85389f8dcb0bbf28dae6f78da49e2893` |
| Build commit | `de6b68af5bdab35fc8675f759d97e1b0764dc59a` (from `W/verified-scope.json`) |
| Scope | `full`: all 60 Section I items, all 14 Section II criteria, all 68 rendered pages |
| Working set | Frozen export `W=/home/june/.cache/proof5opus.l6Z1BI`, `W/src`. Every write is under `W/src/build/opus-r1/`. |

### Freeze (written before any key or author record was opened)

The solves, written responses and tentative scores came from the public student PDFs in `build/review-bundle/exam-5/opus` alone: Section I, Section II and the answer sheet. Their hashes were recorded in `frozen/FREEZE.txt` at **2026-12-19T15:04:33Z**. Only after that did I open `key.csv`, the answer-key PDF, the explanations, the scoring guidelines, the item and FRQ records, `package.json` or `sealed/`. All four frozen files are read-only, and their hashes were checked again when this report was written:

| File | sha256 |
|---|---|
| `frozen/solve-table.yaml` | `59deb0a1d89753886b4eab4f45e3eb0a89348060557274d34490db1536131b29` |
| `frozen/frq-responses.md` | `404fec2d20e476feaec9638eb781d186e4b2fa72d855e01d9edb8c9195c8197d` |
| `frozen/tentative-scores.yaml` | `444fda2336794bb4d98b6fd1f91d1a40b8e20762634bd872967b39b6d0577edd` |

Tentative scores before the key was opened: MCQ 60 of 60 answered, all fully solved; FRQ 14/14 by self-score. I listed four concerns before opening the key: `exam-5-q46`, `exam-5-q43`, FRQ E(ii)'s assumed state, and the file names in FRQ S4. How each was resolved is under Objections.

## Solve table

### Section I

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 1 | `exam-5-q01` | `0253b98122bc` | D | D | yes | agree | - |
| 2 | `exam-5-q02` | `451b0415a3f9` | B | B | yes | agree | - |
| 3 | `exam-5-q03` | `1e33da8e0135` | C | C | yes | agree | - |
| 4 | `exam-5-q04` | `df25bdf10fad` | B | B | yes | agree | - |
| 5 | `exam-5-q05` | `4747c57f25c8` | B | B | yes | agree | - |
| 6 | `exam-5-q06` | `c633da5fa577` | C | C | yes | agree | - |
| 7 | `exam-5-q07` | `8636a042e22d` | D | D | yes | agree | - |
| 8 | `exam-5-q08` | `cb5c07c003a0` | B | B | yes | agree | - |
| 9 | `exam-5-q09` | `c7ba1f68e2fe` | B | B | yes | agree | - |
| 10 | `exam-5-q10` | `5718b905642c` | C | C | yes | agree | - |
| 11 | `exam-5-q11` | `952f5fde3f25` | A | A | yes | agree | - |
| 12 | `exam-5-q12` | `9db5e74f9a90` | A | A | yes | agree | - |
| 13 | `exam-5-q13` | `cb77f3ab5e0a` | D | D | yes | agree | opus-r1-03, opus-r1-06 |
| 14 | `exam-5-q14` | `fd94a70de9bc` | D | D | yes | agree | opus-r1-03 |
| 15 | `exam-5-q15` | `2400f32b67d3` | C | C | yes | agree | - |
| 16 | `exam-5-q16` | `97248a6316a4` | A | A | yes | agree | - |
| 17 | `exam-5-q17` | `893fd133f2b5` | D | D | yes | agree | opus-r1-02 |
| 18 | `exam-5-q18` | `baac57b6c883` | B | B | yes | agree | opus-r1-04 |
| 19 | `exam-5-q19` | `81ce98606364` | D | D | yes | agree | - |
| 20 | `exam-5-q20` | `3a9aa2d14d68` | C | C | yes | agree | - |
| 21 | `exam-5-q21` | `96e037e22cf2` | D | D | yes | agree | - |
| 22 | `exam-5-q22` | `bf3f1b0c6b26` | D | D | yes | agree | - |
| 23 | `exam-5-q23` | `206b2b536541` | A | A | yes | agree | - |
| 24 | `exam-5-q24` | `e7b8f491f75a` | B | B | yes | agree | - |
| 25 | `exam-5-q25` | `28a436744c41` | A | A | yes | agree | - |
| 26 | `exam-5-q26` | `bc087389a197` | C | C | yes | agree | - |
| 27 | `exam-5-q27` | `15ea0b813f80` | D | D | yes | agree | - |
| 28 | `exam-5-q28` | `924cda7a4152` | C | C | yes | agree | - |
| 29 | `exam-5-q29` | `e66d53140a3c` | A | A | yes | agree | - |
| 30 | `exam-5-q30` | `a0a8982f3913` | A | A | yes | agree | opus-r1-05 |
| 31 | `exam-5-q31` | `b1ba254d2c8e` | A | A | yes | agree | opus-r1-04 |
| 32 | `exam-5-q32` | `7b3486468ff3` | C | C | yes | agree | - |
| 33 | `exam-5-q33` | `a04956168f8a` | B | B | yes | agree | - |
| 34 | `exam-5-q34` | `5312677225d2` | D | D | yes | agree | - |
| 35 | `exam-5-q35` | `373dfe6f549f` | D | D | yes | agree | - |
| 36 | `exam-5-q36` | `6a7929b8f24a` | C | C | yes | agree | - |
| 37 | `exam-5-q37` | `ac038dabf12d` | A | A | yes | agree | - |
| 38 | `exam-5-q38` | `08f579d2eb40` | A | A | yes | agree | - |
| 39 | `exam-5-q39` | `fb0671fdb615` | D | D | yes | agree | - |
| 40 | `exam-5-q40` | `a7592d4b3e94` | A | A | yes | agree | - |
| 41 | `exam-5-q41` | `98e52ffd8812` | C | C | yes | agree | - |
| 42 | `exam-5-q42` | `17635fcb3095` | B | B | yes | agree | - |
| 43 | `exam-5-q43` | `dce4754a4740` | C | C | yes | agree | - |
| 44 | `exam-5-q44` | `d9a60885702f` | C | C | yes | agree | - |
| 45 | `exam-5-q45` | `c5354c87cb96` | B | B | yes | agree | opus-r1-05 |
| 46 | `exam-5-q46` | `3616bad0b53a` | C | C | yes | agree | opus-r1-01, opus-r1-06 |
| 47 | `exam-5-q47` | `64af270bcf23` | D | D | yes | agree | - |
| 48 | `exam-5-q48` | `332091d9a86d` | B | B | yes | agree | - |
| 49 | `exam-5-q49` | `ed88784811f4` | C | C | yes | agree | - |
| 50 | `exam-5-q50` | `7ec91eb08350` | A | A | yes | agree | - |
| 51 | `exam-5-q51` | `453025886388` | B | B | yes | agree | - |
| 52 | `exam-5-q52` | `33672d9f0b2a` | B | B | yes | agree | - |
| 53 | `exam-5-q53` | `6bc842859d04` | A | A | yes | agree | - |
| 54 | `exam-5-q54` | `242c3a44e66a` | A | A | yes | agree | - |
| 55 | `exam-5-q55` | `2b627d0670e3` | D | D | yes | agree | - |
| 56 | `exam-5-q56` | `1105746be418` | B | B | yes | agree | - |
| 57 | `exam-5-q57` | `bf1e029ca999` | C | C | yes | agree | - |
| 58 | `exam-5-q58` | `132f9ed7fed3` | B | B | yes | agree | opus-r1-03 |
| 59 | `exam-5-q59` | `f167dfb69f52` | A | A | yes | agree | - |
| 60 | `exam-5-q60` | `f5df6c8f89f8` | D | D | yes | agree | - |

My frozen answers match `key.csv` and the answer-key PDF on all 60 items. Every key is A, B, C or D exactly 15 times, and the longest run of one letter is 3.

### Section II (`frq`, 14 points)

| Part | Points | Mine before guidelines | Mine after guidelines | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|
| A(i) | 1 | 1 | 1 | yes | agree | - |
| A(ii) | 1 | 1 | 1 | yes | agree | - |
| A(iii) | 1 | 1 | 1 | yes | agree | - |
| A(iv) | 1 | 1 | 1 | yes | agree | - |
| B(i) | 1 | 1 | 1 | yes | agree | - |
| B(ii) | 1 | 1 | 1 | yes | agree | - |
| B(iii) | 1 | 1 | 1 | yes | agree | - |
| C(i) | 1 | 1 | 1 | yes | agree | opus-r1-05 |
| C(ii) | 1 | 1 | 1 | yes | agree | - |
| D(i) | 1 | 1 | 1 | yes | agree | - |
| D(ii) | 1 | 1 | 1 | yes | agree | - |
| D(iii) | 1 | 1 | 1 | yes | agree | opus-r1-05 |
| E(i) | 1 | 1 | 1 | yes | agree | - |
| E(ii) | 1 | 1 | 1 | yes | agree | opus-r1-05 |

My responses are in `frozen/frq-responses.md`, summarized here:

- **A(i):** SQL injection.
- **A(ii):** The single quote in S2 row 3 and the double hyphen in row 4, each after the five-digit TF-20418.
- **A(iii):** Live alert on 2 rejections in 5 minutes. It fires at 10:42:31, before the 10:45:54 and 10:49:12 rejections.
- **A(iv):** The row 4 rejection. The least-privilege login cannot touch prices or suppliers and cannot create or delete rows.
- **B(i):** Rainbow table. The Nov 21 table predates the Nov 30 copy.
- **B(ii):** Reset all 8 accounts before access resumes on Dec 10. The 90-day age counted from Nov 15 runs to about Feb 13, so the usual policy acts too late.
- **B(iii):** Different salts give different digests.
- **C(i):** Rule 5, with a field mismatch shown for each permit.
- **C(ii):** Allow TCP 8443 from 10.55.4.21 to 10.55.2.10, placed before the deny.
- **D(i):** The stock group lacks write.
- **D(ii):** `chmod 660 orders.csv`.
- **D(iii):** stockclerk falls in others, which has no access.
- **E(i):** RBAC, because each account gets the operations of its job profile.
- **E(ii):** bayops gains quantity corrections in the application. Its direct file rights stay the same because its stock membership is unchanged.

Each response meets its +1 rule as printed. None matches a no-credit example.

## Scores

| Criterion | Score | Lowered by |
|---|---|---|
| 1 Accuracy | 100 | - |
| 2 Alignment and calibration | 96 | opus-r1-01 (-4) |
| 3 Answer spotting | 99 | opus-r1-02 (-1) |
| 4 Novelty and leakage | 100 | - |
| 5 Blueprint and whole exam | 100 | - |
| 6 Free response | 100 | - |
| 7 Diversity | 98 | opus-r1-05 (-2) |
| 8 Presentation | 98 | opus-r1-03 (-1), opus-r1-04 (-1) |
| 9 Other findings | 99 | opus-r1-06 (-1) |
| **Overall** | **96** | Lowest of 1 to 9 (criterion 2) |

Criteria 1–4 and 6 score per item. Each rests on a full solve of every item at the current hash: 60 MCQ plus `frq`.

## Findings

### opus-r1-01 · Criterion 2 · Major · −4 · open

- **Location:** `exam-5-q46`, Section I page 17 (log and options) and explanations page 13.
- **Rules:** 2.4 and 2.7. The key must depend on a tagged EK and on nothing outside `specs/framework/unit-*.yaml`.
- **Finding:** The key, "The NIDS alert in row 3 led to a block by the NIPS", needs a mechanism the index never teaches: one system's alert triggering a block by another. EK 3.5.A.2 says a NIDS takes no countermeasure. EK 3.5.A.3 says a NIPS does its own analysis and then acts. Under that model, the natural reading is that the NIPS blocked P on its own detection, and the NIPS did alert on P in rows 1 and 4. The stem's "exactly 3 seconds" rule is the only thing that sends the student to row 3, so the item comes down to an arithmetic filter on an invented hand-off. The explanation says only that "the NIDS can notify staff, while the NIPS can enforce the block". It never explains why a NIDS alert would set off a NIPS block, or why the NIPS's own alerts did not. The stem still makes the key reachable (B fails on timing, A on source, D on the NIDS being unable to block), so there is one defensible answer and this is not Critical. But the reasoning tested is outside the tagged EKs.
- **Verified by:** the printed log and stem; `ek-map` text for 3.5.A.2 and 3.5.A.3; the item record (`verification: logs.alert-response`, misconceptions `time-without-source`, `latest-alert`, `reporting-as-enforcement`); explanations page 13.
- **Candidate fix:** Make the triggering alert the NIPS's own. Put a NIPS alert on P at 13:50:03 and a NIDS alert on P at 13:50:03 or 13:50:04, ask which system's detection led to the block, and keep C as "the NIPS alert in row 3 led to a block by the NIPS". Alternatively, drop the hand-off and ask which row is consistent with a block exactly 3 s after the blocking system's own alert.

### opus-r1-02 · Criterion 3 · Minor · −1 · open

- **Location:** `exam-5-q17`, item record `runner_up`.
- **Rule:** 3.9. `runner_up.option` is the closest wrong letter.
- **Finding:** The record names A as runner-up. But C gives the keyed ratings exactly ("Lobby high and office moderate") and fails only on its reason: the stem says the printing loss happens "without interrupting deliveries". A gets both ratings wrong. C is the closest wrong letter, and the explanation's own line for C ("The ratings fit, but…") agrees.
- **Verified by:** Section I page 7 and the item summary from the record.
- **Candidate fix:** Set `runner_up: {option: C, why: "C has the keyed ratings, but the stem says exhausting the printing budget leaves deliveries running."}`.

### opus-r1-03 · Criterion 8 · Minor · −1 · open

- **Location:** explanations pages 4–5 (`exam-5-q13`, `exam-5-q14`) and 16 (`exam-5-q58`).
- **Rule:** 6.5. The explanation speaks to the student in the item's own terms.
- **Finding:** Q14 and Q58 start every option line with a rubric label ("Defeated:" or "Supported:") and open with "D is correct." or "B is correct.". Q13 ends its paragraph with "D is best supported.". The other 57 explanations state the reasoning directly. The labels read as grader notes rather than student-facing explanation, and they break consistency across the document.
- **Verified by:** the rendered explanations pages and `explanations.txt` lines 178, 195–207 and 737–747.
- **Candidate fix:** Remove the labels and the "X is correct" openers, and keep the reasons.

### opus-r1-04 · Criterion 8 · Minor · −1 · open

- **Location:** explanations page 6 (`exam-5-q18`, option A) and page 9 (`exam-5-q31`).
- **Rules:** 6.5 and 6.8.
- **Finding:** The Q18 option A line reads "Removing the street addresses just one of the two prohibited details." It has no verb ("addresses" can't serve as one here). Q31 writes "2^n" in caret notation, which appears nowhere in the student booklet. Both are copy errors on student-facing pages.
- **Verified by:** rendered pages and `explanations.txt` lines 258 and 411.
- **Candidate fix:** "Removing the street covers just one of the two prohibited details." Write "2 to the power n" or use a superscript.

### opus-r1-05 · Criterion 7 · Minor · −2 · open

- **Location:** whole exam. `exam-5-q30` against FRQ C(i); `exam-5-q45` against FRQ D(iii) and E(ii). `exam-5-q11` and `exam-5-q50` are related.
- **Rule:** C7 diversity across the whole exam: no decision repeated across sections.
- **Finding:** The same decision appears in both sections twice:
  1. Tracing one packet down an ordered rule list to the first match (Q30, then C(i), which also traces 10.55.x sources against port, protocol and source fields). Q11 and Q50 also read rule tables, though they ask for other decisions.
  2. Resolving which permission class (owner, group, others) governs a named account from a listing and a group roster (Q45, then D(iii) and E(ii)).

  Each part is sound by itself, and the scenarios differ. But a student meets each decision twice, which narrows the exam's coverage of Unit 3 and Unit 5 decisions.
- **Verified by:** Section I pages 11 and 15–16, Section II S4 and S5 pages, and the scoring guidelines pages 5–8.
- **Candidate fix:** Re-aim Q30 at a different firewall decision, such as rule placement or the effect of a default action, or re-aim Q45 at a decision about who may change permissions.

### opus-r1-06 · Criterion 9 · Minor · −1 · open

- **Location:** `exam-5-q13` (Section I page 6) and `exam-5-q46` (Section I page 17).
- **Rule:** C9.3, safe and consistent fictional identifiers.
- **Finding:** Host names move between the exam's fictional organizations:
  - `parcel-mon` is Rivermint's host in Q13, Q26–28 and Q32, but writes the Bricklace Workshops log in Q46.
  - `slate-ws` is Slatebird Design's in Q5, Q8 and Q40, but is listed as a Rivermint update client in Q13.
  - `lace-kiosk` is Bricklace's in Q60, but is a Rivermint client in Q13.

  The exam is otherwise careful here. FRQ S1 explicitly reconciles `tally-bay`'s earlier role in Q11. A student following the cast may wonder whether the organizations share infrastructure.
- **Verified by:** the Section I text extraction and `registry/scenarios.yaml` for the exam-5 namespace.
- **Candidate fix:** Rename the Q46 host, for example to a Bricklace sensor, and replace the Q13 clients with Rivermint-only names.

### Observations without deduction

- Section II pages 8–12 and 14 have three- or four-line prompts, and their last response rule sits about 20 px above the footer rule. No text is clipped and the answer space remains ample.
- The Q60 explanation uses "him" for the user `byu` (Benno Yu). This matches the stem's named person and is not a finding.
- Q43's phrase "a file's earliest mismatch" was a pre-key concern. Only C is fully true under the printed times, so I withdrew it.

## Objections

- **Q46 is Major, not Critical.** P14 rates "a key that needs something outside the index" as Critical. Here the stem supplies the 3-second trigger rule, and the index supplies that only a NIPS blocks. With both, a student reaches C and only C. The defect is that the tested reasoning rests on an invented, untaught integration and leaves the NIPS's own alerts unexplained. That damages alignment but not answerability, so Major (−4).
- **FRQ S4 file names.** Before the key, I flagged the S4 roster lines that mention "flour mills" and "joinery" as off-scenario. `registry/scenarios.yaml` lists `flour.txt` and `joinery.sh` in the exam-5 namespace, so they are deliberate set dressing. Withdrawn.
- **FRQ E(ii) assumed state.** The prompt itself says "Assume the transfer changes no host account or group setting", which settles the question. Withdrawn.
- **Distractor length.** The key is the unique longest option in 3 of 60 items and the unique shortest in 9. That is not a pattern, so there is no C3 finding.
- **Cross-form.** The FRQ split is 4/3/2/3/2 against exam-4's 3/4/2/2/3. Source kinds are table, log, table, table, table, log, which differs from exam-4. The B(i) concept is rainbow table, against exam-4's offline dictionary and exam-1's tailored dictionary guessing. `apcy dupes` across 385 items and 70 FRQ parts reports 0 failing, 0 waived and 0 leak candidates. No C4 or C5 finding.

## Coverage

**Read in full:**

| Document | Pages | How |
|---|---|---|
| `section-i.pdf` | 1–21 | 150 dpi PNG plus text extraction, solved before any key |
| `section-ii.pdf` | 1–19 | 150 dpi PNG plus text extraction, answered before the guidelines |
| `answer-sheet.pdf` | 1 | 150 dpi PNG |
| `answer-key.pdf` | 1–2 | 150 dpi PNG; compared with `key.csv` and with the alignment columns in the README |
| `explanations.pdf` | 1–16 | 150 dpi PNG plus text |
| `scoring-guidelines.pdf` | 1–8 | 150 dpi PNG plus text |
| `score-worksheet.pdf` | 1 | 150 dpi PNG. Worked example: 37×70/60 + 9×30/14 = 43.1667 + 19.2857 = 62.45. Correct. |

That is 68 pages, matching the 68 rows of `build/exam-5/pdf/pages.json`. Bundle PDFs are byte-identical to `build/exam-5/pdf`, and `sha256sum -c` passes for all 77 files in `W/out` and `W/src/build`.

**Records and specs read:** `docs/drafting/review-brief.md` (sha `ddc09a47…`, which matches the scope file), `content-rules.md`, `blueprint-rules.md`, `specs/exam-format.md`, `specs/framework/unit-1..5.yaml`, `skills.yaml`, `scope-boundaries.md` and `calibration.yaml`. Also all 60 item records and the FRQ record (through a summary dump), `key.csv`, `exams/exam-5/README.md` with every count recomputed, `registry/scenarios.yaml`, the exam-4 FRQ for cross-form checks, and `frq-matrix` for exam-1.

**Whole-exam checks (C5):** I recomputed every count in the exam-5 README, and all of them match. Units are 6/10/14/14/16. Skill categories are 20/22/18. Difficulty is 15 easy, 29 medium and 16 hard; the first 8 items are easy or medium, and hard items fall 4, 4, 3 and 5 per quarter. There are 5 sets covering 16 questions, 4 AI-support items, and all 24 topics with at most 5 items per topic. No LO repeats. The stimulus mix is 14 logs, 9 tables, 8 excerpts, 5 terminals, 4 figures and 20 stem-only items. Estimated time is 4,085 s and the reading load is 6,291 words.

**Gates (C9):** I re-ran these in a scratch copy, `tmp/repo`, with `PYTHONPATH` set to the copy's tools. Output is in `gate-runs.log`.

| Gate | Result |
|---|---|
| `validate` | ok |
| `verify` | ok: 22 script-verified, 38 conceptual |
| `blueprint conform --complete` | ok, with a notice that the reading-load mean was not checked |
| `keys check --complete` | ok |
| `frq check` | ok: 2 script-verified, 12 judgment-only |
| `registry check` | ok |
| `lint safety` | ok |
| `lint style` | ok; warnings only on fixtures |
| `dupes` | 0 failing |
| `compile --check` | ok |
| `blueprint check` | ok |
| `guard` | passed |

`guard` passed on the rerun. The first run failed only because I had copied `build/exam-5` into the scratch copy; both runs are logged. For `make check`, the fixture run and the pilot, I used the supplied `W/build-evidence.json` and logs:

- `make.log`: `make check` passes, including council check on 5 ledgers; 4806 passed and 27 skipped.
- `exam.log`: README test passes 7 of 7; git diff is clean.
- `fixture.log`: node no-python tests pass 12 of 12; release check verifies 5 exam hashes.
- `pilot.log`: exam-1 render pilot with 0 failures and pages.json PASS.
- `offline.log`: A4 pages with embedded fonts.

**Not read:**
- `reviews/` and `audits/`. I listed `reviews/` file names once in a grep and opened none of them.
- The course PDF, scratchpad files, reference screenshots, third-party clones and the real exam app.

**Limitations:**
1. Early in the session I partly read `W/reconciled.json`, which shows the earlier Astra stage's first and latest scores. I stopped reading it, and my scores were set independently from my own solves and page inspection. I disclose it anyway.
2. I did not run `make setup` and `make check` myself. They come from the supplied evidence.
3. I ran `apcy council check` only on a scratch ledger that holds this round alone. The stage-order rule needs prior Astra rounds that I may not read, so the stage-order error is expected. The schema, hash and coverage checks are reported under Validation.
4. pages.json hashes cover page text content, not the PNG bytes. I inspected the PNGs visually, and their PDF sources pass `sha256sum`.

## Ledger entry

This is a bare round for `reviews/exam-5/ledger.yaml` (also at `build/opus-r1/round.yaml`, sha256 `f8b56751d8a4f52c6f2cc22f4a11b91f7994377d328951ff6e3c82f7a709552d`):

```yaml
- stage: opus
  reviewer_model: claude-opus-5-5
  date: 2026-12-20
  exam_hash: b57352b2c204126c2dc1928b6df980239fe789abde001336a008b5dad5241a43
  scores:
    "1": 100
    "2": 96
    "3": 99
    "4": 100
    "5": 100
    "6": 100
    "7": 98
    "8": 98
    "9": 99
    overall: 96
  covered_items:
    - {id: exam-5-q01, hash: 0253b98122bc945bf917c43682534a5eeb926a75862cdfdaf723d2dcdab9aa84, full_solve: true}
    - {id: exam-5-q02, hash: 451b0415a3f9fc61b8c17214036bee4a289deeecd8f7837b3f3fbb2eb79b047e, full_solve: true}
    - {id: exam-5-q03, hash: 1e33da8e01359026ad77c97c55f416f3c96e33c60b434da50635932653bed015, full_solve: true}
    - {id: exam-5-q04, hash: df25bdf10fadf9e82751988fd88fdccc4bfdd81f9e2df4d896dc843ed47dd1c1, full_solve: true}
    - {id: exam-5-q05, hash: 4747c57f25c8f7251b9dae56d6918997e6063a8b03f8c88051bcb7bfd67cde86, full_solve: true}
    - {id: exam-5-q06, hash: c633da5fa57735b017180bef146a0c1062e76bfff2b7b734b49f80b7e7bb4b8b, full_solve: true}
    - {id: exam-5-q07, hash: 8636a042e22da5016b1cef04c9fa13846f4752cb57cfbff9e9cc9e851f2c7fad, full_solve: true}
    - {id: exam-5-q08, hash: cb5c07c003a0280990776a88ec76d50000fb7ad80f107922d3d3f27423d85060, full_solve: true}
    - {id: exam-5-q09, hash: c7ba1f68e2fe6f859662fe36e170c1f3fb97325d2ae12d5e1ac76590f586c8d3, full_solve: true}
    - {id: exam-5-q10, hash: 5718b905642c83827acead00f386d197107d0d214e29024b4c0d8ad7be9cbf43, full_solve: true}
    - {id: exam-5-q11, hash: 952f5fde3f25df2e1acc0d580e77d21282c85e54fdd6862793f4d1668c105cde, full_solve: true}
    - {id: exam-5-q12, hash: 9db5e74f9a90df3644345e58beebb9fe811f90a93739e6cca5b0b735adb6f79e, full_solve: true}
    - {id: exam-5-q13, hash: cb77f3ab5e0a369414c94a7337c9dd10ef5404ad807e5749691bb4491826ce57, full_solve: true}
    - {id: exam-5-q14, hash: fd94a70de9bc5608f8aa6ecf5eab6778aaa55231fcfb78b9f53da7148dce240b, full_solve: true}
    - {id: exam-5-q15, hash: 2400f32b67d38faaa785b803b66a6b950b58888bcc1956f36225bb1dafb7ad25, full_solve: true}
    - {id: exam-5-q16, hash: 97248a6316a40b16aff5b936b3542a09353cf87dd5a671396a1d6f3093097611, full_solve: true}
    - {id: exam-5-q17, hash: 893fd133f2b58d2c9ea0935c3c1d7df38c0f81f76cdd73ccacb0a21b1c6f4745, full_solve: true}
    - {id: exam-5-q18, hash: baac57b6c8831f1db8646353285521ac6df6dd24bdeb97a81fd500da10dc1450, full_solve: true}
    - {id: exam-5-q19, hash: 81ce98606364e23e2683c90ed3664adf807882e2f74ee6956b530c073f934552, full_solve: true}
    - {id: exam-5-q20, hash: 3a9aa2d14d68a07055927b3af7250cb13a53005445b6685219c31cefde375d79, full_solve: true}
    - {id: exam-5-q21, hash: 96e037e22cf208c92848cf7dcc21d9c817c8d06d39b63a790c2301fbf68cbcd7, full_solve: true}
    - {id: exam-5-q22, hash: bf3f1b0c6b26dd2751cc0f6b6c05076eb40a9342988e9df29d07ac983fd58630, full_solve: true}
    - {id: exam-5-q23, hash: 206b2b5365414606851b99831e98ce1238d1a8c04cf608dd6d4c7f0d39d92944, full_solve: true}
    - {id: exam-5-q24, hash: e7b8f491f75a72a29ba03af67a5a558ea379446e7ba784c833f6b71ff611ef5f, full_solve: true}
    - {id: exam-5-q25, hash: 28a436744c41d39401baf2c0e083db796c3252ee5b7e82827beca79059f15332, full_solve: true}
    - {id: exam-5-q26, hash: bc087389a197e0c12219868cc868ce2184737170ca146cd25b408d5cef0f0dad, full_solve: true}
    - {id: exam-5-q27, hash: 15ea0b813f80cc703f75764ac80b47d1b06a6ea96cc1a25a3ca001ee74fd2804, full_solve: true}
    - {id: exam-5-q28, hash: 924cda7a4152dda5226f0e62ddee20b1900ad28d9289e59bc498e8ecaa40a387, full_solve: true}
    - {id: exam-5-q29, hash: e66d53140a3c826766b8aeffd25a09316b0dcf720592a59c74e629e299678d36, full_solve: true}
    - {id: exam-5-q30, hash: a0a8982f3913b44dd930814b4b70a7fa315f2c22e05bb2669d081916eaca6150, full_solve: true}
    - {id: exam-5-q31, hash: b1ba254d2c8e48eb41c9ee62c5405e25507d16e8ac35ca33aa74da3cbca38a13, full_solve: true}
    - {id: exam-5-q32, hash: 7b3486468ff3f1222769dde37abb8222cab40c6ce87c616978bf327ad9a17c1a, full_solve: true}
    - {id: exam-5-q33, hash: a04956168f8a1929a811a552e43a9b84937f3771450cf5355eeaaf92dc95b076, full_solve: true}
    - {id: exam-5-q34, hash: 5312677225d2b7d2a9502c21d12720617848f3f06fac9ca830976e05aeb1ef7e, full_solve: true}
    - {id: exam-5-q35, hash: 373dfe6f549f104eeb4e2e369b93257f257451c32f5e5d64cae0c79b71068d57, full_solve: true}
    - {id: exam-5-q36, hash: 6a7929b8f24ab86009f7646496c2eeddded77c33e824669781e1f2d530a1ff39, full_solve: true}
    - {id: exam-5-q37, hash: ac038dabf12d896e9cc349066c62dd9792c33457267f35cc2890a92f46e5fb7e, full_solve: true}
    - {id: exam-5-q38, hash: 08f579d2eb4087e59152c88bf992e439ba04a5b671ca16988fd779107034c6b6, full_solve: true}
    - {id: exam-5-q39, hash: fb0671fdb61597d5b8938a4e493a3e0952af2ab0f7ee9a68d61a174ecf9af4aa, full_solve: true}
    - {id: exam-5-q40, hash: a7592d4b3e94f11a82208ffe26ac57f7168bade3caec863bd88d6383f474a4a7, full_solve: true}
    - {id: exam-5-q41, hash: 98e52ffd881220377a312ce5be6b2bfd592b964e1649847991a8e292e5815295, full_solve: true}
    - {id: exam-5-q42, hash: 17635fcb3095868c6ae955cf7325db51e053c1447992c2b9ecaa2ceae7ee693d, full_solve: true}
    - {id: exam-5-q43, hash: dce4754a47408f863edaf63a05aefe1af72f9ea25c1e48f6e978406f6ec9ea6b, full_solve: true}
    - {id: exam-5-q44, hash: d9a60885702fa5de0624e9ecbbf8a2c2957016f8d807074c211ce87a36bb984d, full_solve: true}
    - {id: exam-5-q45, hash: c5354c87cb96768a3124aee51dc5de36ec2e0504fc100e1380e838ed2e6aa0c9, full_solve: true}
    - {id: exam-5-q46, hash: 3616bad0b53a989d4caea2a40eb07049507e89b05daf96fdd45cf2bc978fa541, full_solve: true}
    - {id: exam-5-q47, hash: 64af270bcf239218d26512a322e60e1e88052b912ed342c1b4eaa89bd8ae287d, full_solve: true}
    - {id: exam-5-q48, hash: 332091d9a86dff1443750f6a52c825ca33496bd9a15e11b9baf7a9fb7cfa4b71, full_solve: true}
    - {id: exam-5-q49, hash: ed88784811f4e421f6fda1d4669c99b84f74530cb1c5daffe37be6bff66112ca, full_solve: true}
    - {id: exam-5-q50, hash: 7ec91eb08350176507afa67e5cef71cfa435cd317a5ab12befe7372b81a941d8, full_solve: true}
    - {id: exam-5-q51, hash: 453025886388435c63222543129493c4449d8d1732108f269b4748084066006a, full_solve: true}
    - {id: exam-5-q52, hash: 33672d9f0b2a6ca8188e928fee3cbb8f12821de9d309d2b3bbd8b6a0ff085710, full_solve: true}
    - {id: exam-5-q53, hash: 6bc842859d0491921c835360705b78221c4db33b05091410105e05fb9f1bdb9c, full_solve: true}
    - {id: exam-5-q54, hash: 242c3a44e66a4e6dbb0275201dfa57b1cd2ea30bac27893a8e2effbacad7c46b, full_solve: true}
    - {id: exam-5-q55, hash: 2b627d0670e3c06b43c8011f2250a1b2898ebec6646730dc020cadb564372696, full_solve: true}
    - {id: exam-5-q56, hash: 1105746be4180a788c29fd802668f4de367c1a77df7d69cdba068ca52f31958e, full_solve: true}
    - {id: exam-5-q57, hash: bf1e029ca999aeb64764d2afc37fe2a6ffd2f5f92da3ac6909839eb1d2c64f1a, full_solve: true}
    - {id: exam-5-q58, hash: 132f9ed7fed3c769ec20d8f4664d72ac5fe0ac3b0353a9544d3fefd2786bba91, full_solve: true}
    - {id: exam-5-q59, hash: f167dfb69f52d52da7601da1679e53ab0716f221ec5cd1a1bb1c90027194c159, full_solve: true}
    - {id: exam-5-q60, hash: f5df6c8f89f8d3e4832c0682e8cd1d0488f0a580e7c1a392efb698e361b28223, full_solve: true}
    - {id: frq, hash: 73d6d47bc6edef66d63e0ae2e1e34a5ae034b5f4112a6fe2ace470e7b5bb94a1, full_solve: true}
  findings:
    - {id: opus-r1-01, status: open, item: "exam-5-q46", criterion: "2", summary: "Key C rests on a NIDS alert triggering a NIPS block, a hand-off the index never teaches; the NIPS's own alerts on P are left unexplained (rules 2.4, 2.7)."}
    - {id: opus-r1-02, status: open, item: "exam-5-q17", criterion: "3", summary: "runner_up names A, but C (keyed ratings, wrong reason) is the closest wrong letter (rule 3.9)."}
    - {id: opus-r1-03, status: open, item: "exam-5-q14, exam-5-q58, exam-5-q13", criterion: "8", summary: "Explanations use rubric labels (Defeated:/Supported:, 'D is correct.', 'D is best supported.') unlike the other items (rule 6.5)."}
    - {id: opus-r1-04, status: open, item: "exam-5-q18, exam-5-q31", criterion: "8", summary: "Q18 option A evidence line lacks a verb; Q31 explanation prints 2^n in caret notation (rules 6.5, 6.8)."}
    - {id: opus-r1-05, status: open, item: "exam-5-q30, exam-5-q45, frq C(i), frq D(iii), frq E(ii)", criterion: "7", summary: "Two decisions repeat across sections: first-match rule tracing (Q30, C(i)) and permission-class resolution from owner and roster (Q45, D(iii), E(ii))."}
    - {id: opus-r1-06, status: open, item: "exam-5-q13, exam-5-q46", criterion: "9", summary: "Hostnames cross organizations: parcel-mon (Rivermint) logs for Bricklace in Q46; slate-ws and lace-kiosk appear as Rivermint clients in Q13."}
  report: reviews/exam-5/opus-r1.md
  pages:
    - {document: section-i.pdf, page: 1, sha256: 7ed1230eb8264a303a3d567de902ba501d3152975198ba84e10c31b0804317be}
    - {document: section-i.pdf, page: 2, sha256: 1df6dcdff52499aced872866ec814699126845c085563bafa91a695011c73664}
    - {document: section-i.pdf, page: 3, sha256: 9f77bc08bad4c71cd242922cb2aff77f036ed50526de1bf0d1ab8f2c46399cb9}
    - {document: section-i.pdf, page: 4, sha256: 9ae2460a3a11c0e3584d59e4056d8c54ae97d2e03b28c2f6c5ad2887dc7acaf3}
    - {document: section-i.pdf, page: 5, sha256: 25f2d1b9899ed8d577e5000368e4fd92a7594cd0d8c02952bba4dd00a118e06f}
    - {document: section-i.pdf, page: 6, sha256: 19af371fd578100b86d25605888523bb1b1ea0bef39063ddff1160d59e5e08e5}
    - {document: section-i.pdf, page: 7, sha256: f6e942d57ef5b69882baec68e7cb873cf4ad67c4a58682e4ae13456071fa0837}
    - {document: section-i.pdf, page: 8, sha256: ec0ef6c93eb7181828b6d21864ff3f3e8c4a04a296c0474f8eb1ddcfbc2d6564}
    - {document: section-i.pdf, page: 9, sha256: 49418f99e9d1e97c4efa05ba3deb1271d2679497b5d8eb6d19dedcb09b473d46}
    - {document: section-i.pdf, page: 10, sha256: 04209378fba5da61c2c0e6523a735170036d6895a0cfb596fce710da6e9d2339}
    - {document: section-i.pdf, page: 11, sha256: 4048e0dcb234cff978fb5bfb70a770b1f22672df03ef7496644daa248299b2cf}
    - {document: section-i.pdf, page: 12, sha256: ae90b25a23e2053eb7f9e71226b6322ec9739d1caafa1a896c647f6c619cc92a}
    - {document: section-i.pdf, page: 13, sha256: d1ca31453b5a9e3705fc96f318419693623f2049f35a9ee578d46361ef380d71}
    - {document: section-i.pdf, page: 14, sha256: 34220b8e1b82a9516d97f7d085f265334de86625e2a6566d5a5a373f8b0eda49}
    - {document: section-i.pdf, page: 15, sha256: f828c68ae79fd4e3dccdcd44b99cc283a52d7d7e958d8de1f39f7a95f03bd1c1}
    - {document: section-i.pdf, page: 16, sha256: 56457cb42981352e4c867c1bd3275aeeddd315e9c29b7bae214028d4ff3171d9}
    - {document: section-i.pdf, page: 17, sha256: 7a2e81911e241722dd287db2d3ec8478dfcd95dbb22496f97abf401d80f6a430}
    - {document: section-i.pdf, page: 18, sha256: ad0cfc764a4fd611e5659837b7fef8ec314a35cf425391f8dcc951ebb9d7550d}
    - {document: section-i.pdf, page: 19, sha256: 0a6a7ffcbb52e8aa22f2b526411892cb489934664fa7d6c72986a8d15950c9dc}
    - {document: section-i.pdf, page: 20, sha256: 0a107e7f8e8602103be4d5f55cbc06163900d110c510e746cb35eff5a257a802}
    - {document: section-i.pdf, page: 21, sha256: f3b390f7d1f212dcecaf14c6f28f40fda8a33feccb99dbff7b7a8fe849154c23}
    - {document: section-ii.pdf, page: 1, sha256: 0b89628abeb34c30a711f8fbafbf3d0b778624cec64d3400a60544b7070ec2a6}
    - {document: section-ii.pdf, page: 2, sha256: 73f3b5847b4fdc6baee4a051c06dab3bc8aaf37ebae3c0906718850ee8ab580e}
    - {document: section-ii.pdf, page: 3, sha256: de1433d6f66a512661015c4a09f6e67d3adc3a5fcb84f66f2c821d1acd438fbd}
    - {document: section-ii.pdf, page: 4, sha256: 778db60197a2499a8219b7e94135735ea754e24d256bbd678c7003758b9aef60}
    - {document: section-ii.pdf, page: 5, sha256: 9abb993b3dacc1aaa43bbec49ef9a9f2959a201d04509a9bbfcd2b09c853bba0}
    - {document: section-ii.pdf, page: 6, sha256: d34f6d95731fa4b2973a544e63222bf0dafaaba8d3ebda6fefb2ef9a200abe50}
    - {document: section-ii.pdf, page: 7, sha256: 78f7d77d1f4a4bce27b49239896c257e134ff3a223b5454d791a9bc148ca5633}
    - {document: section-ii.pdf, page: 8, sha256: 4f43b9af451c914469877b5bc7fba36d7039dfa9506ffc2830052f52a58547e7}
    - {document: section-ii.pdf, page: 9, sha256: fc96a04e17ac4d731d7d8e80c40fe4b65cf8410adb3fe634eaa3fd82c63eec05}
    - {document: section-ii.pdf, page: 10, sha256: 79a8d0d0d4af6a97a47672387a44980b454fdd1f39522cc2cc51d05e467c986c}
    - {document: section-ii.pdf, page: 11, sha256: 53393f98930f27ef9399ec3a613050de1fbc7a5e1aa8d3ede6e3f10f372cdb13}
    - {document: section-ii.pdf, page: 12, sha256: ee7722d30cfa2ce20483a4e2a6bd364c72e31dbef34f9c6eda1e69823f4ab776}
    - {document: section-ii.pdf, page: 13, sha256: 139dd91f85ab7188e9cf5f5232590f4b04286f39d72035f27a1379cfd1c8bd12}
    - {document: section-ii.pdf, page: 14, sha256: dae77c29975ce67334440ef83fcbcfe067979e6eafc5e30d528501db4dd8f5ad}
    - {document: section-ii.pdf, page: 15, sha256: 2f489f8854a1d17b05252fc574de51f5f9a0d1b9c1c9aad844387e08cf7f9af7}
    - {document: section-ii.pdf, page: 16, sha256: 53c7a85e1efbc176deac9739b94320cd46d7fa5e03d9ab535a77ced9c1c99f0c}
    - {document: section-ii.pdf, page: 17, sha256: e5e2294312d16f3abeeba299b47accbbcd19947e5771532563999390317f68b1}
    - {document: section-ii.pdf, page: 18, sha256: bf0f5e33940454cc975beea38a61308d1d2a761c9ccb9c05e74ad897d1bfac06}
    - {document: section-ii.pdf, page: 19, sha256: 0a1c30355fdf4270d8f4bcf9d1635e1c68f511aa876ef7fe450f9d622e9f7ac4}
    - {document: answer-sheet.pdf, page: 1, sha256: 8bc925905be966d20d5039c0fd903eb8a54534a04afc1d16b94e523cdff2721b}
    - {document: answer-key.pdf, page: 1, sha256: 95233182660cd7a82fe81115da18a31192f45ee42c7202ab4fc3fa668c629720}
    - {document: answer-key.pdf, page: 2, sha256: d2a6c957f14ffc277a1373e2e97e284de483cc8b5521f41b69866b278cc2d383}
    - {document: explanations.pdf, page: 1, sha256: 32269775a3e80d7ea37f7b75772f18b52717beb9d6f14ff826046cfcbd00139d}
    - {document: explanations.pdf, page: 2, sha256: 7435cb046dd274f781d5f42acd895ea470cc427d60ed5eb2268b6e2e7ec19b5d}
    - {document: explanations.pdf, page: 3, sha256: f3b0ec4b9ff0a71bb36b585f0eaf0613dfee25c4996abbc25641a198628b34f1}
    - {document: explanations.pdf, page: 4, sha256: fcc49865c46adfe7ac534d5bb3ecefbcb4186543aab8c08ac9ac5f5f616f651b}
    - {document: explanations.pdf, page: 5, sha256: d5cb28c6db576b830c1c4ede00cfa3c018a94a76c31175e52b41cd555043ed22}
    - {document: explanations.pdf, page: 6, sha256: 4859ad2f2e6521640b3088f468fcec063d9ba0e1cf101cf83d7c2d905aae5fe6}
    - {document: explanations.pdf, page: 7, sha256: 47e97685ecdb85f74dd2b08aaf992b83cff09a177d0b05569f842f41db976486}
    - {document: explanations.pdf, page: 8, sha256: af4d13c2f5297d2b197a51a8096e56897e69dd3c42dfdb98294db15fbcac577a}
    - {document: explanations.pdf, page: 9, sha256: ed8ae8574364d874e70e130c3635611ae8b469538caec803d59d6a697c287291}
    - {document: explanations.pdf, page: 10, sha256: 05858aca5a3e20939db7093e4ccc3021073c2e4f96696a9e7ad52ebeb3a42a87}
    - {document: explanations.pdf, page: 11, sha256: 4a00673576de0c4bae0e71a7c7de0c3beeca23f2a6e8daa8c364c4c1b7039c1c}
    - {document: explanations.pdf, page: 12, sha256: 029d3d1d92b12b4a0ed4c45d01f3ce4a2c54ee7d135d40a50bb52f5e468ea638}
    - {document: explanations.pdf, page: 13, sha256: 9e1a2d7a762dd0098c1605525c0a9f80ccca34becf966e3647b464b5f23d749e}
    - {document: explanations.pdf, page: 14, sha256: 8a31518caed138007b96e8ea7cd3bf0df33fd2c2011e51ad9f59ee7665e4b08c}
    - {document: explanations.pdf, page: 15, sha256: c26034c8ca5500a1c018789070b469b2d59efa13471f1bff87e4e373a7fb95bd}
    - {document: explanations.pdf, page: 16, sha256: 77fc2719fbf80bb6c6db8dba1b9d654d01549b99efd0c9e8e3725e16990f2107}
    - {document: scoring-guidelines.pdf, page: 1, sha256: 1fc6a5bc2569b3f7fa910b458572005c0c5254d522713cc7524313dbd62a8dbd}
    - {document: scoring-guidelines.pdf, page: 2, sha256: a03eef047565658e40d6c19abc2bcf213a5e23885ea9bc550f4775d69551e89c}
    - {document: scoring-guidelines.pdf, page: 3, sha256: 230d25e17e49368eacd5030e32fd6245d8a91e284b1a6980dc732d62ba19a8a6}
    - {document: scoring-guidelines.pdf, page: 4, sha256: e533ebe4f28d2d4a2996e289d7daa5d4fd71ff6c9c0815fbbdde09f7d7cc2e9f}
    - {document: scoring-guidelines.pdf, page: 5, sha256: f3a689d5b1790fb236caa75d3839d155873f580478e23f1d8f4326875efdf2c2}
    - {document: scoring-guidelines.pdf, page: 6, sha256: 7c680ed84fe293b0ab17757b5dda88f5cda2c30c5ebcd78612d68ab6263ec13b}
    - {document: scoring-guidelines.pdf, page: 7, sha256: 3669061f9966c315b88d30c94a093c2674160eeb751e2cae002d47ade6e4df21}
    - {document: scoring-guidelines.pdf, page: 8, sha256: 3d2010873f632782baf66b39dcb6b8671f52d79c91df77b774903218a945a72d}
    - {document: score-worksheet.pdf, page: 1, sha256: 0a14ed7ef58cb87efd538b36da4955c63ab0d39c0236bd699cd287da7c162de8}
```

## Validation

See `build/opus-r1/validation.log`:

- The round validates against `schemas/review-ledger.schema.json`.
- There are 61 `covered_items`. Their hashes equal `hashes.json` and `frq_hash`, all with `full_solve: true`.
- There are 68 `pages` rows, equal to `pages.json`.
- Every hash is 64 lowercase hex.
- The `scores` digit keys are quoted, and Overall equals the lowest of 1 to 9.
- The `FREEZE.txt` hashes match the frozen files.
- `apcy council check` ran in the scratch copy against a ledger holding only this round. Its one error is the expected stage-order rule: opus needs an earlier approved Astra round, and prior rounds are not readable under ROOM-CLEAN.
- council's own `_stage_state("opus")` on the recompiled build reports no errors and no missing items. Its recompiled `exam_hash` equals the round's. It lists the six open findings as unresolved, and criteria 2, 3, 7, 8, 9 and Overall below 100.
