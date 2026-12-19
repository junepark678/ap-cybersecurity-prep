# exam-1 · Opus · round 1

## Header

| Field | Value |
|---|---|
| Exam | exam-1 |
| Stage | opus |
| Round | 1 (standalone; no edits to `reviews/`) |
| Reviewer model | claude-opus-5-5 |
| Date | 2026-12-19 |
| `exam_hash` | `42bce9a2ec7475b093c7a5887f68106f83a91adb19b5dddcb9d50aacb669aa88` |
| Scope | full: 60 items, the FRQ (14 parts) and 65 pages |
| Commit | `78347252752b379db2548a91635fe39c453031ec` (frozen archive `[local archive path redacted]`) |
| `review_brief_sha256` | `ddc09a4708754c76dd16d561d0c0ddb4e84121534f96fc376837e4b983eddd27` (matches `docs/drafting/review-brief.md` and `verified-scope.json`) |
| `hashes_sha256` | `9b835fe98dba546a14f2841ef09d5846d9e04d19f8fbaf88dcf0089ad0473007` (matches `build/exam-1/hashes.json` and my fresh compile) |
| `pdf_inventory_sha256` | `6f3c3840896d92d468e4019298bff86c5b2c22ad7d2b6e4eb8bfdcf91bccc763` (= sha256 of `out/SHA256SUMS`; `sha256sum -c` gives 74/74 OK) |
| `frq_hash` | `c5866c5c639691f9613b72ae98453b11a3f72143d2abbee356497d0a70019def` |
| `manifest_hash` | `2ecb5061eed7458fdf9e58bece2204136028d5c2815ce51bac626ecf3a8449c7` |
| Pre-key solve table | `build/opus-r1/solve-table.pre-key.yaml`, sha256 `1dd648268f37d99276301b09d32bfd0638ecdf5d2a0a88e0c0e2be2cc691a13f`, read-only, mtime 2026-12-19T16:53:54+09:00 |
| Pre-key solves and FRQ response | `build/opus-r1/pre-key-solves.md`, sha256 `e3ff0767ef1bda7ffa1365fda5e19e151bbfbeb8915e9b942a39a1cb831d37b3`, read-only, mtime 2026-12-19T16:53:51+09:00 |

**Clean-room attestation (P1, P2).** I worked only from the frozen archive, `../verified-scope.json` and the `../out` exam-1 PDFs and images, plus my own general knowledge. I did not open, search for or fetch:
- the course and exam description, or any text extracted from it
- scratchpad discovery files, reference screenshots, exam-app clones, or the real app and its guides
- `audits/`, `reviews/` (including any ledger, report, dispute or solve file), or any historical report

I asked no other agent for anything. For alignment I used only the clean index under ruling R7: `specs/framework/unit-1..5.yaml`, `skills.yaml`, `specs/scope-boundaries.md`, `specs/calibration.yaml` (for calibration only) and `specs/exam-format.md`. The parent's P2 wall check found no change to these files since the certified commit 13f1685. All my working files are under `build/opus-r1/` in the archive, including TMPDIR.

**Blind attestation (P8–P11).** I solved all 60 questions and wrote a complete Section II response from the blind bundle only: `build/review-bundle/exam-1/opus/section-i.pdf`, `section-ii.pdf`, `answer-sheet.pdf` and the blank `solve-table.yaml`. The three booklets are byte-identical to `out/`. I then froze the two pre-key files above (read-only, digests in `pre-key.sha256`; both still verify OK). Until then I had not opened:
- `sealed/` or the `out/` key PDFs
- item records, `package.json`, blueprints, verification output or `frq.yaml`

The first sealed extraction (`post/*.txt`) is timestamped 16:53:57, after both freezes. I did not change any solve after reading the key. The one disagreement (Q51) is kept as my solve and recorded as a finding.

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 1 | exam-1-q01 | 0a3cb98cc8a4 | C | C | yes | agree | - |
| 2 | exam-1-q02 | bf2e93e75866 | D | D | yes | agree | - |
| 3 | exam-1-q03 | f4745292f31d | B | B | yes | agree | - |
| 4 | exam-1-q04 | 6b843568b302 | C | C | yes | agree | - |
| 5 | exam-1-q05 | 746c4d59137f | D | D | yes | agree | - |
| 6 | exam-1-q06 | 58100a4be9ea | D | D | yes | agree | - |
| 7 | exam-1-q07 | afdd209e1a71 | A | A | yes | agree | - |
| 8 | exam-1-q08 | 72d750f96015 | B | B | yes | agree | - |
| 9 | exam-1-q09 | ac2f0e0d5ff7 | A | A | yes | agree | - |
| 10 | exam-1-q10 | e7d5cebe5352 | B | B | yes | agree | - |
| 11 | exam-1-q11 | afbe074f7a8f | D | D | yes | agree | - |
| 12 | exam-1-q12 | af8b2a995727 | A | A | yes | agree | - |
| 13 | exam-1-q13 | a4391b7b9ba9 | A | A | yes | agree | - |
| 14 | exam-1-q14 | 6c5ffb9db79f | C | C | yes | agree | - |
| 15 | exam-1-q15 | 466b0e4161dc | B | B | yes | agree | - |
| 16 | exam-1-q16 | 50cc1b7b0c3f | C | C | yes | agree | - |
| 17 | exam-1-q17 | 6fb83d383897 | D | D | yes | agree | - |
| 18 | exam-1-q18 | 9fd027a49602 | B | B | yes | agree | - |
| 19 | exam-1-q19 | bd48a34c04fb | B | B | yes | agree | - |
| 20 | exam-1-q20 | a25f7ebdd8c6 | D | D | yes | agree | - |
| 21 | exam-1-q21 | 36c8fe3452f8 | B | B | yes | agree | - |
| 22 | exam-1-q22 | 8622eabfdb81 | C | C | yes | agree | - |
| 23 | exam-1-q23 | ad65ad4853ed | A | A | yes | agree | - |
| 24 | exam-1-q24 | aaaf8a2da2d8 | D | D | yes | agree | - |
| 25 | exam-1-q25 | 66f52e15f1dd | C | C | yes | agree | - |
| 26 | exam-1-q26 | 476ea565d993 | D | D | yes | agree | - |
| 27 | exam-1-q27 | 1b23fa341258 | A | A | yes | agree | - |
| 28 | exam-1-q28 | de9c74b69021 | D | D | yes | agree | - |
| 29 | exam-1-q29 | 179a4725059f | A | A | yes | agree | - |
| 30 | exam-1-q30 | 8563512026df | A | A | yes | agree | - |
| 31 | exam-1-q31 | f984d470e77e | C | C | yes | agree | - |
| 32 | exam-1-q32 | 2c95c8a0809d | A | A | yes | agree | - |
| 33 | exam-1-q33 | e4c2ea15b7b8 | B | B | yes | agree | - |
| 34 | exam-1-q34 | 7caa5f12a295 | D | D | yes | agree | - |
| 35 | exam-1-q35 | 58739cf7ab8a | C | C | yes | agree | - |
| 36 | exam-1-q36 | 76c081415c8e | B | B | yes | agree | - |
| 37 | exam-1-q37 | b96226bf0f03 | B | B | yes | agree | - |
| 38 | exam-1-q38 | fc283b353f12 | A | A | yes | agree | - |
| 39 | exam-1-q39 | 0ed6a1060da1 | C | C | yes | agree | - |
| 40 | exam-1-q40 | e740c8874445 | C | C | yes | agree | - |
| 41 | exam-1-q41 | a8db70bd3ccc | A | A | yes | agree | - |
| 42 | exam-1-q42 | d56edd6e737b | A | A | yes | agree | - |
| 43 | exam-1-q43 | 79b553608148 | D | D | yes | agree | - |
| 44 | exam-1-q44 | 5d5a603bd8fe | A | A | yes | agree | - |
| 45 | exam-1-q45 | 2ce8a3c4b882 | B | B | yes | agree | - |
| 46 | exam-1-q46 | 7fa7cab7231a | A | A | yes | agree | - |
| 47 | exam-1-q47 | 4670d2d616fa | D | D | yes | agree | - |
| 48 | exam-1-q48 | 5c51bffed163 | D | D | yes | flawed | opus-r1-02 |
| 49 | exam-1-q49 | 8cb35eeed022 | C | C | yes | agree | - |
| 50 | exam-1-q50 | 9be1240ed498 | B | B | yes | agree | - |
| 51 | exam-1-q51 | db6457197bbd | A | C | yes | flawed | opus-r1-01 |
| 52 | exam-1-q52 | 037e5c2324fb | D | D | yes | agree | - |
| 53 | exam-1-q53 | e5a29b148eca | B | B | yes | agree | - |
| 54 | exam-1-q54 | 25bd69aa4187 | B | B | yes | agree | - |
| 55 | exam-1-q55 | 3da2314dcfc7 | D | D | yes | agree | - |
| 56 | exam-1-q56 | 8792e84c14a5 | C | C | yes | agree | - |
| 57 | exam-1-q57 | 6993874730a0 | A | A | yes | agree | - |
| 58 | exam-1-q58 | 43ea94e62f41 | C | C | yes | agree | - |
| 59 | exam-1-q59 | d58d4acbcebd | B | B | yes | agree | - |
| 60 | exam-1-q60 | 45f6e7ac15ba | C | C | yes | agree | - |

My answers match the key on 59/60 items. For all 22 `computed` items I recomputed the result by hand from the printed text, and every one matches: q04, q07, q08, q10, q12, q14, q23, q24, q25, q26, q30, q32–q36, q49, q50, q52, q53, q55, q57. `apcy verify` gives 22 script-verified and 38 conceptual. For each `kind: none` item I checked whether any existing recipe could decide it, and found none; each needs judgment (P12).

**FRQ parts (1 point each, 14 points).** "Before" means before I read the scoring guidelines. I wrote a complete response to every part before unsealing, but I did not freeze a separate numeric self-score. The "before" column is therefore my self-assessment of the frozen text and is not a frozen number (see Limitations). "After" is the score under the guidelines.

| Part | My frozen response (summary) | Before | After |
|---|---|---|---|
| A(i) | Online, tailored dictionary attack. Release[864] logged five failures for ipike in eight seconds (S1 rows 6–10), with the list built from personal details (S2 rows 1–2) | 1 (unfrozen) | 1/1 |
| A(ii) | ipike, process 864 and the second list, built from Inez Pike's family names and anniversaries | 1 (unfrozen) | 1/1 |
| B(i) | The lock stops checks on the account for a period, which cuts the number of online guesses per unit of time | 1 (unfrozen) | 1/1 |
| B(ii) | Lock after the second failure, so the 06:40:05 attempt is blocked, plus a hardware token or authenticator app | 1 (unfrozen) | 1/1 |
| C(i) | release.csv: the w in the others triplet (S5 row 2) | 1 (unfrozen) | 1/1 |
| C(ii) | Users outside the owner and group can still read the queue but can no longer reorder or alter it | 1 (unfrozen) | 1/1 |
| C(iii) | `chmod 664 release.csv` | 1 (unfrozen) | 1/1 |
| D(i) | Rules 20, 30 and 40 match and rule 20 comes first, so the logged ALLOW agrees with the table | 1 (unfrozen) | 1/1 |
| D(ii) | Source of rule 20 changed to 10.51.6.52; keep 10 and 40; everything else is denied | 1 (unfrozen) | 1/1 |
| D(iii) | Printer TCP is still allowed by rule 10. Printer UDP is now denied by the new rule instead of rule 40. Neither verdict changes | 1 (unfrozen) | 1/1 |
| E(i) | Ransomware: the notice demands payment for the decryption key | 1 (unfrozen) | 1/1 |
| E(ii) | 24 jobs at 06:43:10, 36 more at 06:43:18, notice 3 s after the second report | 1 (unfrozen) | 1/1 |
| E(iii) | Local comparison of ticket jobs with their approved copies, alert on any difference. Justified by the incident, passenger-data sensitivity and run impact; 2 h fits the 3 h budget | 1 (unfrozen) | 1/1 |
| E(iv) | Quarantine isolates seal.bin so it cannot be opened or run in normal use | 1 (unfrozen) | 1/1 |

## Scores

| Criterion | Score | Findings that lowered it |
|---|---|---|
| 1 Item correctness | 100 | – |
| 2 Framework alignment and calibration | 100 | – |
| 3 Distractor quality and answer spotting | 90 | opus-r1-01 (−6), opus-r1-02 (−4) |
| 4 Novelty and leakage | 100 | – |
| 5 Whole-exam construction | 100 | – |
| 6 FRQ and scoring guidelines | 100 | – |
| 7 Diversity inside the exam | 100 | – |
| 8 Presentation | 100 | – |
| 9 Other findings | 100 | – |
| **Overall** | **90** | the lowest of 1–9 (criterion 3) |

Basis for each criterion at 100:
- **C1.** All 60 keys are uniquely defensible on my post-key reading. That includes Q51, where A is not defensible once the set intro's present-tense access sentence is weighed; see opus-r1-01. All 22 computed keys were recomputed.
- **C2.** Every item's LO, EK and skill traces to the clean index (`ek-map.txt`). Distractor terms are either in the index or self-describing. Difficulty is E16/M29/H15, the first 8 items are E or M, H per quarter is 3/3/5/4, and `blueprint conform --complete` passes.
- **C4.** `apcy dupes`: 385 items and 70 FRQ parts, 0 failing and 0 leak candidates. No collision with the `avoid.mcq`/`avoid.frq` lists. The FRQ device and second attack differ from the avoided combination.
- **C5.** Counts recounted from the records match the README:
  - units 6/10/14/14/16; categories 18/24/18
  - keys 15 per letter, no run of 3
  - 16 set items in 5 sets; 4 AI items (q21, q26, q39, q59)
  - est_seconds 3990; reading load 5,917 words
  - `keys check --complete` ok
  - the key is the unique longest option in 7/60 items (11.7%), so there is no length cue
- **C6.** The FRQ matches its blueprint plan: device, verbs, skills, LOs, fingerprints, source refs, and the 2/2/3/3/4 split under ruling R3. The S1/S4/S5/S6 timeline is consistent, and every cited row holds its evidence. Every earn and no-earn example falls on the correct side. A(i) and D(iii) are the two-source parts. `frq check` passes (3 script-verified, 11 judgment-only). Worksheet arithmetic: 37×70/60 + 9×30/14 = 62.45 ✓.
- **C7.** LO 4.4.A is used twice (q03, q48), and the two items differ in two fingerprint fields. No other LO repeats.
- **C8.** I viewed all 65 pages; see Coverage. There is no clipping, overflow, broken numbering, orphaned option, production note or third-party mark. Alt text on the q19, q23, q47 and q49 figures is accurate.
- **C9.** Gates:
  - all pass: validate, compile, `compile --check`, guard on the tracked tree, `registry check`, `lint safety`, `lint style` (warnings only for fixtures and exam-3), `framework check`, `blueprint check`
  - `hash` equals `exam_hash`
  - `tests/test_exam_readme.py` run as a script exits 0
  - README counts and hashes recounted

  The language is student-facing, the identifiers fictional and the directions complete. Package separation holds: no key or answer appears in a student booklet.

## Findings

### opus-r1-01 · Q51 leaves the access regime for next shift open

- **Criterion:** 3. **Severity:** Major, −6. **Status:** open.
- **Location:** `exams/exam-1/items/q51.yaml` `stem`, read with `exams/exam-1/stimuli/exam-1-s05.yaml` `blocks[0]`; section-i.pdf page with Q51; explanations p. 13.
- **Rule:** content-rules 3.2: "No distractor is right under a reading the stem leaves open."
- **Finding:** The stem says "Workers could edit weave.csv on 10 of the last 100 shifts and omitted a dye quantity on 8. With access and checks unchanged, …". The key (C, 8 in 10) depends on next shift being one of the with-access shifts. The record's `runner_up.why` asserts "Next shift they still can." The only support for that is the set intro's present-tense clause "the shared folder lets any worker edit it", several items earlier. Read alone, the stem frames access as a 10-in-100 regime, and "access unchanged" naturally means that regime continues. Under that reading, 8 in 100 (option A) is the correct per-shift rate. I chose A in my blind solve for exactly this reason, and I flagged the tension in my frozen note before unsealing (`pre-key-solves.md`, row 51). After reading the key I accept C as the better-supported answer: the intro's present tense settles current access, and A is not defensible on a close reading. So this is a C3 distractor-quality defect, not a C1 key defect. The cost is still real: the decisive fact sits outside the stem, and a careful solver can follow the stem's own framing to A.
- **Verified by:** opening q51.yaml (stem, `runner_up`, `option_evidence`), exam-1-s05.yaml (intro sentence and rows 3, 5, 7, 8), the rendered Q51 in section-i.pdf, and the explanations page 13 image ("Restoring revision 6 left worker access unchanged…").
- **Candidate fix:** State in the stem that access remains open, for example: "Worker edit access, opened 10 shifts ago, is still in place. Workers omitted a dye quantity on 8 of those 10 shifts. With access and checks unchanged, …". Alternatively drop the 100-shift denominator and let option A carry the 8-in-100 misreading explicitly. Either change goes through full re-review (P26).

### opus-r1-02 · Q48 distractors B and C are eliminated by the word "active"

- **Criterion:** 3. **Severity:** Major, −4. **Status:** open.
- **Location:** `exams/exam-1/items/q48.yaml` `stem` and `options.B`, `options.C`; Q48 in section-i.pdf; explanations p. 12.
- **Rule:** content-rules 3.2: "Each distractor fails for a reason the stem or stimulus makes decidable". Each option should fail on the security decision the item tests (P14 Major band: weak or implausible distractor).
- **Finding:** The stem asks "Which entry shows an unexpected active service?" Options B ("Label printing is stopped.") and C ("Remote support is stopped.") each describe a stopped service. The word "active" rules both out without reference to the tablet's policy, so the item becomes a two-way choice between A (required and running) and D (restricted and running). The intended misconception tags for B and C (`optional-service-stopped`, `installed-means-active`) cannot attract a student who reads the option text, because that text itself says "stopped".
- **Verified by:** opening q48.yaml (stem, options, `misconception_tags`, `option_evidence`) and the rendered Q48 in section-i.pdf and on explanations page 12.
- **Candidate fix:** Keep the four-row listing but make every option a running service, so that each distractor fails on policy alone. For example, add a running optional service (e.g. "Label printing is running", optional, so not unexpected) and a running required service, and keep D. Alternatively ask "Which entry departs from the tablet's required configuration?" so that a stopped required service becomes a live distractor.

### Observations without deduction

- The Q26 explanation opens with "D is correct." followed by one paragraph per distractor, and Q44 uses two paragraphs. Both differ from the single-paragraph house style. Both are accurate and student-facing, and I found no content rule they break, so there is no deduction (P16).

## Coverage

Read in full:
- **Blind:**
  - bundle `section-i.pdf` (20 pp.), `section-ii.pdf` (19 pp.) and `answer-sheet.pdf` (1 p.), as text and rendered images
  - blank `solve-table.yaml`
- **Sealed, after freezing:**
  - `answer-key.pdf` (2 pp.), `explanations.pdf` (15 pp.), `scoring-guidelines.pdf` (7 pp.) and `score-worksheet.pdf` (1 p.), as text and rendered images
  - all 60 item records, 5 set stimuli, `frq.yaml`, `manifest.yaml`, the figures and alt text, and `README.md`
  - exam-1's blueprint and `avoid` lists
  - the clean-index files listed above
- **Pages (criterion 8), all 65 seen as rendered images:**

  | Document | Pages |
  |---|---|
  | section-i.pdf | 1–20 |
  | section-ii.pdf | 1–19 |
  | answer-sheet.pdf | 1 |
  | answer-key.pdf | 1–2 |
  | explanations.pdf | 1–15 |
  | score-worksheet.pdf | 1 |
  | scoring-guidelines.pdf | 1–7 |

  Page hashes come from `out/exam-1/pdf/pages.json` and are carried into the ledger entry.

Not read: `reviews/`, `audits/` and any historical report or solve, all forbidden by the brief. I read other exams' records only as far as `apcy dupes` and `blueprint check`/`conform` read them as tools.

**Commands and gates.** These ran in a sandbox copy (`build/opus-r1/tree`) with `TMPDIR=build/opus-r1/tmp`. Outputs are in `build/opus-r1/gates/`. Results are summarised under C9 above. `guard.txt` (exit 1) is the run made before I removed my own gitignored copy of `build/exam-1/pdf` from the sandbox. `guard-nobuildpdf.txt` (exit 0) is the run on the tracked tree.

**Limitations.**
1. The interpreter was system Python 3.14.11, not the required 3.12, with `markdown_it` and `mdurl` vendored from the local uv cache into `build/opus-r1/pylib`. pytest was not available, so only `tests/test_exam_readme.py` ran, as a script.
2. `make setup` and `make check` were not run; the parent handles the full make and the fresh PDF jobs. The parent's `offline.log` records render and PDF checks passing.
3. `apcy council check`, `council status`, `council next` and `council bundle` were not run, because they read `reviews/`, which this round may not open. `round.yaml` was validated instead:
   - against `schemas/review-ledger.schema.json` with jsonschema (Draft 2020-12, format checking), loaded with the repository's `apcy.yamlio.StrictLoader`
   - against `build/exam-1/hashes.json`: 61 covered rows, every hash equal, `exam_hash` equal
   - 65 page rows

   Stage order (P5) and dates not decreasing across the existing ledger were not checked.
4. FRQ "before" points were not frozen as numbers; the frozen file holds the full responses only.
5. The `report:` path in the entry is `reviews/exam-1/opus-r1.md`, where this file is meant to land. It does not exist in the archive, because this round writes only under `build/opus-r1`.

This round signs off nothing outside the Opus stage, and with Overall at 90 it does not clear the Opus stage either.

## Ledger entry

Proposed standalone round (`build/opus-r1/round.yaml`). It is not appended to any ledger.

```yaml
exam: exam-1
rounds:
  - stage: opus
    reviewer_model: claude-opus-5-5
    date: 2026-12-19
    exam_hash: 42bce9a2ec7475b093c7a5887f68106f83a91adb19b5dddcb9d50aacb669aa88
    scores:
      "1": 100
      "2": 100
      "3": 90
      "4": 100
      "5": 100
      "6": 100
      "7": 100
      "8": 100
      "9": 100
      overall: 90
    covered_items:
      - {id: exam-1-q01, hash: 0a3cb98cc8a4edb7f7f62f4cce5b542c1241f51e52ae37d0d27e8e913effeeef, full_solve: true}
      - {id: exam-1-q02, hash: bf2e93e75866c212a3533ec42cf2d513e2f89796300b00917c81051b54084c07, full_solve: true}
      - {id: exam-1-q03, hash: f4745292f31dcc36b24329fac169581fa89ee8f3f75ce91f9c7290bdb4fabcb5, full_solve: true}
      - {id: exam-1-q04, hash: 6b843568b3023146e3e3c0af6a72e7a8581ee3a8266e0dca4dbfcd4aa61ad774, full_solve: true}
      - {id: exam-1-q05, hash: 746c4d59137fe621f8a6a48fe6b50b914b8e54be3ed65c6948ead39bb4122c95, full_solve: true}
      - {id: exam-1-q06, hash: 58100a4be9ea8298b2a8f391940044f08a596727868ebbfa6e6b3c920b7d0628, full_solve: true}
      - {id: exam-1-q07, hash: afdd209e1a71e9c2d5e547f9139461faeaa86601e4b4081547fb3737ea99fd3c, full_solve: true}
      - {id: exam-1-q08, hash: 72d750f96015c8f402fa7ecab6d56ead20d9357f90c0d65ec992975c121927c6, full_solve: true}
      - {id: exam-1-q09, hash: ac2f0e0d5ff72ebeef52879a833fc6e25d147e0172ca54fb998572d24e0291ea, full_solve: true}
      - {id: exam-1-q10, hash: e7d5cebe53525c90a33c2f2c0262425b3bcd9b5bf044ce6834ad4826b0fdb681, full_solve: true}
      - {id: exam-1-q11, hash: afbe074f7a8f00cca4af75c9331ad2ca35ede3574746f8ce96e8805e4f845671, full_solve: true}
      - {id: exam-1-q12, hash: af8b2a995727149dced49f66c5e81bc325119abd0469c924215837db72d294e8, full_solve: true}
      - {id: exam-1-q13, hash: a4391b7b9ba9b70a42063032c66c7725d86f9659ca8cde3a672844dc4aa79c8c, full_solve: true}
      - {id: exam-1-q14, hash: 6c5ffb9db79fb875ecb4eaeb6e8de40be37564862e9748655cc21180a45eaa5a, full_solve: true}
      - {id: exam-1-q15, hash: 466b0e4161dcdc1e34a2434d79e9f70db53febe16773e8f1ab109193ae1a4ff3, full_solve: true}
      - {id: exam-1-q16, hash: 50cc1b7b0c3fb497f4a8485b9eeee5db8882304995a80b742e1ea31638ea4475, full_solve: true}
      - {id: exam-1-q17, hash: 6fb83d383897c71979ca46fa80972395fb84f84770b65f060a710b4f5f5277c2, full_solve: true}
      - {id: exam-1-q18, hash: 9fd027a49602eab2a673794679d2c37f51d0fdce6755186b2e81ddbad33e4e24, full_solve: true}
      - {id: exam-1-q19, hash: bd48a34c04fb0f6dbc3d4647ff6dd4dfe87306f50e1d4dc89e1f8616372ac56e, full_solve: true}
      - {id: exam-1-q20, hash: a25f7ebdd8c694f9d7ca7dab5b7d5af3c734287e664dbef0cc9b5254b329b2d8, full_solve: true}
      - {id: exam-1-q21, hash: 36c8fe3452f881cda0490d69bb0ae2640c3c013e172c25aab9b5e50e5d228d59, full_solve: true}
      - {id: exam-1-q22, hash: 8622eabfdb8151c0fab0812733c997bb61a972717e4d8f13f3917730b3084efb, full_solve: true}
      - {id: exam-1-q23, hash: ad65ad4853ed8fcc66bd30ea08ec9221b1935f19c1c53effe0409881417af2bf, full_solve: true}
      - {id: exam-1-q24, hash: aaaf8a2da2d8a5eb767150fb5418380a3150b1c0259f0e356413d06a034474d7, full_solve: true}
      - {id: exam-1-q25, hash: 66f52e15f1dd6e2494b4d1f7b88030718e06d4f55f91edc1b6a4ccd5a3ae7cfa, full_solve: true}
      - {id: exam-1-q26, hash: 476ea565d993d1504fff8dd150efcdfb6b1a81d8bd6bd29c5a147a51d7703415, full_solve: true}
      - {id: exam-1-q27, hash: 1b23fa341258432e7e501cdaf29c2a8ff66669e669f343be768a9208052dc4a6, full_solve: true}
      - {id: exam-1-q28, hash: de9c74b6902127d3dc2a2e1900fb8bc034c02845c1c0ac513f77c2a0e3ecdf74, full_solve: true}
      - {id: exam-1-q29, hash: 179a4725059fb4dab1200ed0e6952c831e38f5e8927c2e5edc5fac98d3046111, full_solve: true}
      - {id: exam-1-q30, hash: 8563512026dfaf9279cda88bc001657fce6a5676a4318cf73ca2f2c769382c56, full_solve: true}
      - {id: exam-1-q31, hash: f984d470e77e0a320667c9e2b7965a27402ac90993959d9e1ac25745b493238a, full_solve: true}
      - {id: exam-1-q32, hash: 2c95c8a0809d619884cb2d011b041d13c9e1afba18f299d7b271dd13b4bb0d1d, full_solve: true}
      - {id: exam-1-q33, hash: e4c2ea15b7b87fb6fd39624876ec33e3bd9680d7020e1ae878f128b1a6e3bdd3, full_solve: true}
      - {id: exam-1-q34, hash: 7caa5f12a295ebe0f97ffd381ea2d1cb1f7bb8a46b5c2d7767b15655be566c28, full_solve: true}
      - {id: exam-1-q35, hash: 58739cf7ab8a42be2f9180e3b676e0115fbac20433ad2bedb82fbfc98542a656, full_solve: true}
      - {id: exam-1-q36, hash: 76c081415c8ea0d40319b82f5f741d86e3ae80979205f78a340a5318acaf1d84, full_solve: true}
      - {id: exam-1-q37, hash: b96226bf0f03c7b2e80af759b32f2711c26d9702ae2b5a0d0b1193e25c910a5e, full_solve: true}
      - {id: exam-1-q38, hash: fc283b353f1211013a96df9724af8ebbd34a7bbe5840452d82fc91bf30b844ee, full_solve: true}
      - {id: exam-1-q39, hash: 0ed6a1060da1c1fd8a1ad3629d6f6de9a1856c696600c52304da0028a4ac37a1, full_solve: true}
      - {id: exam-1-q40, hash: e740c8874445f896d8484a632bf6a5c1479b4a2455618d2df05d6b0478931f2b, full_solve: true}
      - {id: exam-1-q41, hash: a8db70bd3ccca16dcca1d9db6733a3bd0d4cbc7ec043b8af34164fd31bf0a0bc, full_solve: true}
      - {id: exam-1-q42, hash: d56edd6e737bdacd6f4e4be25be7ccac66b34b139d160f1ad54909415d5c47f2, full_solve: true}
      - {id: exam-1-q43, hash: 79b5536081485a0ff9568a4ef34d443e5202e7d0c27cdd402eaaaceacb63125d, full_solve: true}
      - {id: exam-1-q44, hash: 5d5a603bd8fe8ed45073e8d1b498916e851b3057047ca744894d27b07cff1c68, full_solve: true}
      - {id: exam-1-q45, hash: 2ce8a3c4b88210a07affe57c53c75b840a28851000cf1ec9402b9c6fc9672db2, full_solve: true}
      - {id: exam-1-q46, hash: 7fa7cab7231a2f44b85f2abe99615aa7f036faedad292d7be807cbefe3a7336d, full_solve: true}
      - {id: exam-1-q47, hash: 4670d2d616fa6abe898bf635d19589176939eb2a877cfab12867f91b545e5521, full_solve: true}
      - {id: exam-1-q48, hash: 5c51bffed1636c8425eeb79bd0c431bcff980cf14f7632cfb4a5ae97597a9ba3, full_solve: true}
      - {id: exam-1-q49, hash: 8cb35eeed022fc0b100d8c34ab928ff2938ecd04842cfa5518e12465b87c94f0, full_solve: true}
      - {id: exam-1-q50, hash: 9be1240ed4986721c79ef7ea831aea468c5de607690f8593393372de0194e8d7, full_solve: true}
      - {id: exam-1-q51, hash: db6457197bbd95f52f4aaa8dfe1faa6ee4a4aa78a9c37b5520c6bb960e1306e2, full_solve: true}
      - {id: exam-1-q52, hash: 037e5c2324fb3848cc3820058e39c50872be73236b34a5d3b3c01d5210f63376, full_solve: true}
      - {id: exam-1-q53, hash: e5a29b148eca7c415c84d9f2ef34bbd9b17245d75b7d0ad65263172f2a1a15f5, full_solve: true}
      - {id: exam-1-q54, hash: 25bd69aa418743692fbb395108caa869e4d15d1071dc28dfef256f296951e52c, full_solve: true}
      - {id: exam-1-q55, hash: 3da2314dcfc72d0265acd739608bfd47a65cef96571a1e5b8355a35d3cf87b02, full_solve: true}
      - {id: exam-1-q56, hash: 8792e84c14a5c53a0a3a79f69f582557e40514ad195326e1431996df273b97dc, full_solve: true}
      - {id: exam-1-q57, hash: 6993874730a02b4df88281d894ec96d13f5721f54e1f53b1ccb500b47323778f, full_solve: true}
      - {id: exam-1-q58, hash: 43ea94e62f41e46357e6783b09aaba1dddbc9ee9d7616f4df2f48c87aa2cf1e5, full_solve: true}
      - {id: exam-1-q59, hash: d58d4acbcebdc6c78d7bbdd2fc2f1a090ba8c8440ae9e403492deeca71d026ff, full_solve: true}
      - {id: exam-1-q60, hash: 45f6e7ac15ba235ffeb84aeb59d7c29632d6e344c720e47891995fb1a35e142b, full_solve: true}
      - {id: frq, hash: c5866c5c639691f9613b72ae98453b11a3f72143d2abbee356497d0a70019def, full_solve: true}
    findings:
      - {id: opus-r1-01, status: open, item: exam-1-q51, criterion: "3", summary: "Q51 stem leaves open whether next shift keeps the 10-in-100 worker-access regime; 'access unchanged' plus the bare 10/100 count invites the 8-in-100 reading (A) the key rejects (rule 3.2)."}
      - {id: opus-r1-02, status: open, item: exam-1-q48, criterion: "3", summary: "Q48 asks for an 'unexpected active service', and B and C each state a stopped service, so the word 'active' eliminates two distractors without any security reasoning (rule 3.2)."}
    report: reviews/exam-1/opus-r1.md
    pages:
      - {document: section-i.pdf, page: 1, sha256: a9e262522d8bad577704d9c3788a1c56b2f18e5c49803508e34418645b450393}
      - {document: section-i.pdf, page: 2, sha256: 55fc2308241692c80c14a9728bb3f5652f6c0d7ff633d2eb8a5977b6ac7e5c20}
      - {document: section-i.pdf, page: 3, sha256: c6aed6b24a29b434fd921536f84fe3b723c7d33e9c94d8821cb89d35a09d7df3}
      - {document: section-i.pdf, page: 4, sha256: f7c157b1ea70eabfe18036d5569ffdbab3942e6597a34b452e00563918774052}
      - {document: section-i.pdf, page: 5, sha256: fc33178efeab7d75a24043ad47b74c862069f561e572846a61d4b270487a8b2c}
      - {document: section-i.pdf, page: 6, sha256: 7d6007aefc44b3068009d76475bfbe8b7e8e09718510aaea9c53cd9d41047c7d}
      - {document: section-i.pdf, page: 7, sha256: 7902069e8fe881557696f2174a772bdbd9bf0639fcd7e20637abf146a82675bc}
      - {document: section-i.pdf, page: 8, sha256: 029b08cc152dc5b33d8d9c289aa58ea985c7ca459d0cc64d3897f46b0a2c7e36}
      - {document: section-i.pdf, page: 9, sha256: edb7d98dd9189eec4b16bc2290ace6c0a675020e59608dfe2f8c3b70587c4d47}
      - {document: section-i.pdf, page: 10, sha256: f6f5a28418f001d04c28c617c26551351454e8371061f7c2facc2acd505df6d0}
      - {document: section-i.pdf, page: 11, sha256: a91c3721c8c2df815a21daecb942c5099bd580bf89c722fc43aaf47f98e42022}
      - {document: section-i.pdf, page: 12, sha256: 495db4d6685c32169ab7f257520d45072a9ac8edf9015eda0f088c0110603ff7}
      - {document: section-i.pdf, page: 13, sha256: 232b747ea01a4d2f4d429ae4bb9bda5dc01c3774225564d6125bc4a9c75b6db7}
      - {document: section-i.pdf, page: 14, sha256: b8e9bb1dd5bc8795b697217f7d7abd65b9e5ed3f5672bcd6d5860a13105c62cb}
      - {document: section-i.pdf, page: 15, sha256: 36993499536df02a5e1f47344d12034eedf590130889ebdf6f82608b49a9bb91}
      - {document: section-i.pdf, page: 16, sha256: f4dbaf92dcd82aa8ae4520329e7faf60de9f6de121e47a3bec034618af1de392}
      - {document: section-i.pdf, page: 17, sha256: 022e2e686114d1a3e39fa99100c425f5ab4c1a1a61bba7b3b21acc23fad6d9a7}
      - {document: section-i.pdf, page: 18, sha256: 6c402be545ed586e1be054e1586d011c8741f150f48d216dbc8f84f80609513f}
      - {document: section-i.pdf, page: 19, sha256: 59e580181a44bccfab535935bf91e6f6b6c1e3d83a80b1ede8e24e48c9ee01d7}
      - {document: section-i.pdf, page: 20, sha256: f525e375f996935c2937e0245ac9f8bacfd8053aa7b723e8936e68bc1ce9ba62}
      - {document: section-ii.pdf, page: 1, sha256: 15c22e444080852bff979aa4b83c94cb83fef1627b26b520a50b784b3212ab1b}
      - {document: section-ii.pdf, page: 2, sha256: cfd06800365e14c12244c1c415b8fa33a466f2ac269f5162f024895a8ca327ff}
      - {document: section-ii.pdf, page: 3, sha256: fb53d2aa673266319b7c2d249d3216de6094e9a0757e77dccf2a2ebe642de035}
      - {document: section-ii.pdf, page: 4, sha256: 45efba7ed433ad20fd4bbbf03ce26e36cd180d5d88a212c1dcf5a52ef14a1100}
      - {document: section-ii.pdf, page: 5, sha256: 1b6eab59717aa97ed9cc467a6d15ddc4f9b1008897cb4d926636bed6ff083907}
      - {document: section-ii.pdf, page: 6, sha256: 1f38d53c54ab06378aa88ad1c772d19fcec8466b50af9411b8923e81b402bd50}
      - {document: section-ii.pdf, page: 7, sha256: cf8bddf8437e766fa72edccac7cd47ac5b6288632ae056e81b0a20a434ee2c77}
      - {document: section-ii.pdf, page: 8, sha256: 0524339106cd3c3014b6a59c47cec68040a398439cfb6813ef853b49f0239eca}
      - {document: section-ii.pdf, page: 9, sha256: 0b9882faafa32440d809a649a28f531f81eb5f67081111b44a3aa162e9b5d435}
      - {document: section-ii.pdf, page: 10, sha256: c00de01fc1b72cf35253be62b21fdc622840e517ca44a4de0abdc6d8ddc45930}
      - {document: section-ii.pdf, page: 11, sha256: fcc9a82456b5e8c59b0e8c1e603c96c05b9c72d9a286a0b2c907df18fa54177e}
      - {document: section-ii.pdf, page: 12, sha256: e2c8288870187f37e22f86c009db8a260907e0429119ea358b8941f1b56d051e}
      - {document: section-ii.pdf, page: 13, sha256: 123ee047572348689c54cd8ce76d6f7ddc809ccacbe9aaf2b8050c9b72774b60}
      - {document: section-ii.pdf, page: 14, sha256: 7afd976354b1c83eb1ac39755dbe400acc858eee94bdf931e24158adc9adf2bb}
      - {document: section-ii.pdf, page: 15, sha256: 9bfa1ad8db23226e51fdfa4f3e3df1cb61df4f8ee270053e68e141c056f51263}
      - {document: section-ii.pdf, page: 16, sha256: 1b98efddde2066a80e679485a4f303ab0b1eddcb6e0c28caa158bee26dba80dd}
      - {document: section-ii.pdf, page: 17, sha256: 743d546b4f357dc7ca23e11d69fa3070b932c49f3f2eca740a9360595eff9c67}
      - {document: section-ii.pdf, page: 18, sha256: 6b7c2f062b7f7ac62dbb6cc73b846b746de1ccb785dd52fe59d188d4e8ceeea8}
      - {document: section-ii.pdf, page: 19, sha256: f7f1c46f04b1d232c9a845153956e39155d5109c0e56bf1e0b78569d81a2e044}
      - {document: answer-sheet.pdf, page: 1, sha256: 5747196d4eeeeb11f191e534b4e9d9a8728b7f706350bbef867e1f989e059fac}
      - {document: answer-key.pdf, page: 1, sha256: f1cfd0c716c96d05b8b1236bb6d93f7883511ba77906c9b311c8cfff2066e8f0}
      - {document: answer-key.pdf, page: 2, sha256: a22f4e163340aeb67df5a21f31273d01d2cf9580b0890cd23f3273aaf237c7be}
      - {document: explanations.pdf, page: 1, sha256: ff011bfc744f42ae914555738b2484b25a3a1f395eec383bdfd0139910e124a1}
      - {document: explanations.pdf, page: 2, sha256: 8ef9e26790da0c1339439c186fda2c1e3ef5d7ce28ae0fc838619fb4c417636b}
      - {document: explanations.pdf, page: 3, sha256: f0fd3f9355f18fc128572075ec53f23f116f581f291654deb850dfd433a70ae6}
      - {document: explanations.pdf, page: 4, sha256: 06f773a2aab3bc0ea9d22d19454a61878ce449fd4448e2d877f3b4dc3a059c12}
      - {document: explanations.pdf, page: 5, sha256: 5189282599a7a54b292d288906220be8753cc67396047316636cdec3f486d752}
      - {document: explanations.pdf, page: 6, sha256: bfc5ad7c91292c84f7a2a28c93dad09bf1977e454f65b5d5affb01c27f78c6d9}
      - {document: explanations.pdf, page: 7, sha256: ee4b807916da273032ee9505129d688b4748d9bab49f22f63862208fb075c972}
      - {document: explanations.pdf, page: 8, sha256: 419293f8de6fc883549691a2da565c941a1bc8c5ee2fc0c23e384fd922825cec}
      - {document: explanations.pdf, page: 9, sha256: 763f89cfabc95af88623672d3093d3083dfa67c5464a4c82031463ddc864db2c}
      - {document: explanations.pdf, page: 10, sha256: 68468e73d8f986a56463f4cb961bd4678ee99e44058848dd00cd8412d691aa79}
      - {document: explanations.pdf, page: 11, sha256: 266aeb0c047d2e4dae085ba0a7fd7fa799f4a1dd36aacaf82805573f320bcca4}
      - {document: explanations.pdf, page: 12, sha256: d95759a80a5c621d11cfbe1aff2983c8d6a797847f622d76a7aeb9346487e93e}
      - {document: explanations.pdf, page: 13, sha256: 35e4574bd100520cdc99d30096d788a17c8a6526299a4353aafcd6acb09c2a00}
      - {document: explanations.pdf, page: 14, sha256: 1dc9ea0a1283b67b5fc36d181fa0e83d3103e05f3eccdfae3ad8f4e60c9c4676}
      - {document: explanations.pdf, page: 15, sha256: 0330c1bab2424d835ba2cf86d7390c4a3e7839af12d8dff9221d6d2ee5927d0e}
      - {document: scoring-guidelines.pdf, page: 1, sha256: 70c337c4528d325288b3c9d1979e928d4ade1b0b1b73cfc10893a2afef2b3b3d}
      - {document: scoring-guidelines.pdf, page: 2, sha256: a01d0364178656b16ff8861188d89e0de251cdd5721a4b99d6a94a9a39af58d2}
      - {document: scoring-guidelines.pdf, page: 3, sha256: 2e91c3562994981da9142f636a1474dfc17ebdf4ed81b40494a27c8e72ef5b49}
      - {document: scoring-guidelines.pdf, page: 4, sha256: 0fe817111825396da3dd1b447711443724a5f5832fc4f683ab3d8924788f8707}
      - {document: scoring-guidelines.pdf, page: 5, sha256: 3c2dbe43ab3e0a7bcd6f15d6bfba0df6f801209d03cd770fde52b19d20d5dabe}
      - {document: scoring-guidelines.pdf, page: 6, sha256: ec5576b045991b09064e6e1b39fa08cd4c8bfa8710bddf7fa780a0b693c2ff28}
      - {document: scoring-guidelines.pdf, page: 7, sha256: f86faf27ffc7d425479f399822602321b9a41f21c3bd351a55048268706ea3c3}
      - {document: score-worksheet.pdf, page: 1, sha256: f45c62943a9e40830346f7cfa74416bdb038eb657fe191d079765b152ccc9650}
```
