# Council review: exam-4, Opus round 1

## Header

| Field | Value |
|---|---|
| Exam | `exam-4` |
| Stage | `opus` |
| Round | 1 |
| Reviewer model | `claude-opus-5-5` |
| Date | 2026-12-19 |
| `exam_hash` | `0a3409ce0f830b7e5bd752b10efe32582a65c1732dfac333b716180cf8784e6a` |
| `frq_hash` | `7fc91b8c15c007df84e46e7274bd367ae2ac9f4bea0229145e1a740bb108be8a` |
| Scope | `full`: 60 Section I items, the FRQ (5 parts, 14 subparts) and all 68 rendered pages |
| Source commit (verified-scope.json) | `c1847e09dbcf250d4ec04da461c32e8cc26c9ff1` |
| `hashes.json` sha256 | `4960a7fb52e13930a6dfa2f5c27aa7c32eb3e0dc40b72fac823e6711670006b3` (equals `hashes_sha256` in verified-scope.json) |
| `pages.json` sha256 | `386c7140f695c3ca852e5ad22647b1e0a0fc8c901754bacae5cca8574e71886e` |
| PDF inventory sha256 (`out/SHA256SUMS`) | `9d0fa86c…ab14e`, matching `pdf_inventory_sha256`; `sha256sum -c` passed for all 77 files |
| Review brief sha256 | `ddc09a4708754c76dd16d561d0c0ddb4e84121534f96fc376837e4b983eddd27` (equals `review_brief_sha256`) |
| Bundle | `build/review-bundle/exam-4/opus`: its PDFs are byte-identical to `build/exam-4/pdf/*.pdf` |

### Solve freeze (P8–P11)

I wrote my solves from `section-i.pdf` and `section-ii.pdf` only and froze them before I opened `sealed/`, item records, `package.json`, blueprints, verify output or any ledger. The frozen files are read-only (mode 444) under `build/opus-r1/frozen/`:

| File | sha256 |
|---|---|
| `mcq-answers.tsv` (60 answers with decisive evidence) | `d46d57db487e1d31a3a4d8897a309c7e5056613fd4574e3fdc72ee8c4655398f` |
| `frq-responses.md` (14 written subparts with a tentative self-score) | `d7eb5293be180511b762ddd56cd2a353b0520ddffe70a09635ad5529a8713aae` |
| `solve-table.yaml` (bundle solve table, 61 rows, `full_solve: true`) | `e4812017de22874aef0a9f09884e917c87ed0c2d0d7bfd914bac9674ca67202d` |
| `FREEZE.txt` (manifest of the three above) | `da1c51c3eb9b9ce05993c4cda5df33ea0677fef3831dab5b63777b885558026e` |

- **Frozen at:** 2026-12-19T14:40:20Z.
- **First sealed-document extraction:** 2026-12-19T14:40:25Z, five seconds after the freeze, as the file times in `build/opus-r1/tmp/` show.
- **Rehash after the review:** all four hashes are unchanged.
- **MCQ answer string, Q1–Q60:** `CABDCCCDCBBABDCBBDCCBAADADBABDCBDAADBDBCBDAACDCACADDDBACBACA`

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 1 | `exam-4-q01` | `b3d9eb8fcc53` | C | C | yes | `agree` | opus-r1-02 (pattern) |
| 2 | `exam-4-q02` | `919185e0bc5b` | A | A | yes | `agree` | - |
| 3 | `exam-4-q03` | `23f11aadcef1` | B | B | yes | `agree` | - |
| 4 | `exam-4-q04` | `722a820b21a0` | D | D | yes | `agree` | opus-r1-02 (pattern) |
| 5 | `exam-4-q05` | `34351a84f5ba` | C | C | yes | `agree` | - |
| 6 | `exam-4-q06` | `6c6d6b00ae37` | C | C | yes | `agree` | - |
| 7 | `exam-4-q07` | `4a9265583e56` | C | C | yes | `agree` | - |
| 8 | `exam-4-q08` | `cfb13366fe79` | D | D | yes | `agree` | - |
| 9 | `exam-4-q09` | `0e41650f57e0` | C | C | yes | `agree` | - |
| 10 | `exam-4-q10` | `1cc374e4ab93` | B | B | yes | `agree` | - |
| 11 | `exam-4-q11` | `51576a9470c4` | B | B | yes | `agree` | - |
| 12 | `exam-4-q12` | `c95a30d30089` | A | A | yes | `agree` | - |
| 13 | `exam-4-q13` | `2f7661440442` | B | B | yes | `agree` | opus-r1-02 (pattern) |
| 14 | `exam-4-q14` | `3e28e37a41f1` | D | D | yes | `agree` | - |
| 15 | `exam-4-q15` | `9461c3330312` | C | C | yes | `agree` | - |
| 16 | `exam-4-q16` | `876ade5a1d37` | B | B | yes | `agree` | - |
| 17 | `exam-4-q17` | `c1599afda740` | B | B | yes | `agree` | opus-r1-02 (pattern) |
| 18 | `exam-4-q18` | `0abf7965c30d` | D | D | yes | `agree` | - |
| 19 | `exam-4-q19` | `94ff9f21bbfa` | C | C | yes | `agree` | - |
| 20 | `exam-4-q20` | `a8491ef005cd` | C | C | yes | `agree` | opus-r1-02 (pattern) |
| 21 | `exam-4-q21` | `0e7a8a43164b` | B | B | yes | `agree` | - |
| 22 | `exam-4-q22` | `e8a598b5bd02` | A | A | yes | `agree` | opus-r1-02 (pattern) |
| 23 | `exam-4-q23` | `8d5acd33ca47` | A | A | yes | `agree` | - |
| 24 | `exam-4-q24` | `ce42474cb544` | D | D | yes | `agree` | - |
| 25 | `exam-4-q25` | `b03b0bf094e4` | A | A | yes | `agree` | - |
| 26 | `exam-4-q26` | `15809f9b8fd2` | D | D | yes | `agree` | - |
| 27 | `exam-4-q27` | `2de4792a05da` | B | B | yes | `agree` | - |
| 28 | `exam-4-q28` | `2167dd622139` | A | A | yes | `flawed` | opus-r1-03 |
| 29 | `exam-4-q29` | `32b5de1ece33` | B | B | yes | `agree` | - |
| 30 | `exam-4-q30` | `abb3f52d0376` | D | D | yes | `agree` | - |
| 31 | `exam-4-q31` | `6ae428e7a4f0` | C | C | yes | `agree` | - |
| 32 | `exam-4-q32` | `f98d54c74e9e` | B | B | yes | `agree` | - |
| 33 | `exam-4-q33` | `7d808bfb6e68` | D | D | yes | `flawed` | opus-r1-01, opus-r1-03 |
| 34 | `exam-4-q34` | `cdc89bb7270c` | A | A | yes | `flawed` | opus-r1-03 |
| 35 | `exam-4-q35` | `a718828da9b4` | A | A | yes | `agree` | - |
| 36 | `exam-4-q36` | `cb599b04a564` | D | D | yes | `agree` | - |
| 37 | `exam-4-q37` | `8fa25ac8ef4d` | B | B | yes | `flawed` | opus-r1-03 |
| 38 | `exam-4-q38` | `f5664a3b10e0` | D | D | yes | `agree` | - |
| 39 | `exam-4-q39` | `d3d770d5109f` | B | B | yes | `agree` | - |
| 40 | `exam-4-q40` | `2fa04677317e` | C | C | yes | `agree` | - |
| 41 | `exam-4-q41` | `19d3727c7256` | B | B | yes | `agree` | - |
| 42 | `exam-4-q42` | `32731cc46cdb` | D | D | yes | `agree` | - |
| 43 | `exam-4-q43` | `6dd3986bcf7f` | A | A | yes | `flawed` | opus-r1-03 |
| 44 | `exam-4-q44` | `8dfa1b276b61` | A | A | yes | `agree` | - |
| 45 | `exam-4-q45` | `7e14961dee19` | C | C | yes | `agree` | opus-r1-02 (pattern) |
| 46 | `exam-4-q46` | `5236ece6f761` | D | D | yes | `agree` | - |
| 47 | `exam-4-q47` | `2c53c5d4eac7` | C | C | yes | `agree` | - |
| 48 | `exam-4-q48` | `0da223cd254a` | A | A | yes | `agree` | opus-r1-02 (pattern) |
| 49 | `exam-4-q49` | `c49dfa71095d` | C | C | yes | `agree` | opus-r1-02 (pattern) |
| 50 | `exam-4-q50` | `c7d183b51735` | A | A | yes | `agree` | - |
| 51 | `exam-4-q51` | `88b9caae75b8` | D | D | yes | `agree` | opus-r1-02 (pattern) |
| 52 | `exam-4-q52` | `5c3bd85a1043` | D | D | yes | `agree` | - |
| 53 | `exam-4-q53` | `5b05c2ce0609` | D | D | yes | `flawed` | opus-r1-03 |
| 54 | `exam-4-q54` | `bc963b7d38c5` | B | B | yes | `flawed` | opus-r1-03 |
| 55 | `exam-4-q55` | `396f6f51c0c0` | A | A | yes | `flawed` | opus-r1-03 |
| 56 | `exam-4-q56` | `81f2e2761756` | C | C | yes | `agree` | - |
| 57 | `exam-4-q57` | `f25b385f133b` | B | B | yes | `agree` | - |
| 58 | `exam-4-q58` | `2f2e1023f096` | A | A | yes | `agree` | - |
| 59 | `exam-4-q59` | `fe1f8f9a569c` | C | C | yes | `agree` | - |
| 60 | `exam-4-q60` | `53e13e1fc1be` | A | A | yes | `agree` | - |

**Agreement:** 60 of 60 frozen answers equal the key. No answer was changed after the key was opened.

- **`flawed` verdicts:** the key is right, and the item carries a finding under another criterion.
- **"(pattern)":** marks the items that make up the whole-exam finding opus-r1-02. Those items keep `agree` because none is defective alone.

### FRQ: field-survey-laptop (14 points)

The before score is my self-score at the freeze. The after score is my frozen response scored under the printed guidelines.

| Part | Points | My response, in brief | Before guidelines | After guidelines |
|---|---|---|---|---|
| A(i) | 1 | Evil twin by radio 02:b3:5e:72:1d:44; S1 row 4 (and row 7) against S2 row 1 | 1/1 | 1/1 |
| A(ii) | 1 | Two IDs together at 13:02:10 (rows 3–4) and 19:02:10 (rows 6–7), contrasted with one ID moving channel 1 to 6 (rows 1 and 3) | 1/1 | 1/1 |
| A(iii) | 1 | Scan at setup and at repeated intervals through each stay; compare name and ID with S2 each time | 1/1 | 1/1 |
| B(i) | 1 | Offline dictionary attack; row 4 word list, row 5 digests computed during the run | 1/1 | 1/1 |
| B(ii) | 1 | Guesses compared on outside equipment against the copy, so none reached the sign-in log | 1/1 | 1/1 |
| B(iii) | 1 | (a) fresh salt per password, linked to row 2; (b) 14-character minimum, linked to rows 3 and 6 | 1/1 | 1/1 |
| B(iv) | 1 | Hash and compare at sign-in; the copy holds digests only; 3 matched and 3 were not recovered | 1/1 | 1/1 |
| C(i) | 1 | kfoss and ealto read via group; phan, lreed and camptech via other; this breaks row 11 | 1/1 | 1/1 |
| C(ii) | 1 | `chmod 600 survey.key` | 1/1 | 1/1 |
| D(i) | 1 | survey.key is the private key matching HQ's encryption key, so any reader can decrypt the routes | 1/1 | 1/1 |
| D(ii) | 1 | Subject sarlen, object survey.key, read and write only; Sol's key duties vs Kenji's bearing checks | 1/1 | 1/1 |
| E(i) | 1 | S5 row 2; S6 rule 2; Port field 4443 | 1/1 | 1/1 |
| E(ii) | 1 | Rule 2 corrected in place to port 443 with all other fields and position kept; rules 1, 3 and 4 unchanged | 1/1 | 1/1 |
| E(iii) | 1 | Still denied: rules 1–3 do not match TCP 21 to .150, so rule 4 is the first match | 1/1 | 1/1 |
| **Total** | **14** | | **14/14** | **14/14** |

## Scores

| Criterion | Score | Findings that lowered it |
|---|---|---|
| 1 Item correctness | 100 | - |
| 2 Framework alignment and calibration | 100 | - |
| 3 Distractor quality and answer spotting | 97 | opus-r1-01 (−3) |
| 4 Novelty and leakage | 100 | - |
| 5 Whole-exam construction | 100 | - |
| 6 FRQ and scoring guidelines | 100 | - |
| 7 Diversity inside the exam | 98 | opus-r1-02 (−2) |
| 8 Presentation | 98 | opus-r1-03 (−2) |
| 9 Other findings | 100 | - |
| **Overall** (minimum of 1–9) | **97** | via opus-r1-01 |

### Basis for each score

**C1 (100).**
- All 60 frozen answers equal the key. Every item has one defensible option.
- I recomputed each computable item from the printed text before opening the key:
  - Q5: alert gaps of 3, 4 and 4 seconds.
  - Q11: $198 + 6 × $3 = $216, within $220.
  - Q34: 0.4 + 6 = 6.4 kW, under 7 kW, at $8,400.
  - Q38: range .36–.61.
  - Q47: 2^10 = 1,024, half-space 512.
  - Q52: 45 true alerts and 6 false at 70%.
  - Q60: $5,000 < $6,000.
  - Also Q1, Q17, Q18, Q36 and Q50.
- `apcy verify exams/exam-4` reports 11 script-verified and 49 conceptual. The computed set is q01, q05, q11, q17, q18, q34, q36, q47, q50, q52 and q60.
- The 49 `kind: none` items need judgment (classification, risk rating, best-fit control). No `kind: none` item is a disguised computation.
- FRQ:
  - The three computed parts reproduce. `apcy frq check` gives 3 script-verified and 11 judgment-only.
  - `chmod 600` yields `rw-------`.
  - TCP 443 to .146 is denied under the printed S6.
  - TCP 21 to .150 is denied after the in-place fix.
- The S1–S6 rows are consistent with each other and with every row the guidelines cite. I re-read S5 and S6 for E(i)'s evidence rows S6 rows 2, 4 and 7; row 7 is the required-services row.

**C2 (100).**
- I traced every item's LO and EKs in the clean index (`specs/framework/unit-1..5.yaml`), with skill letters from `skills.yaml` and depth checked against `scope-boundaries.md`. Examples:
  - Q6: 3.5.D.1.
  - Q43: 5.2.C.4, administrator override under DAC.
  - Q44: war driving on foot.
  - Q47: 2^(n−1) half-space estimate.
  - Q57: 5.6.D.2, Bash `sha256sum`, Zsh `shasum`, PowerShell `Get-FileHash`.
- No key needs content outside the index.
- AI-support items are honest: Q1, Q16, Q30 and Q52, four in all.
- Difficulty labels fit the demand I met while solving. The 15 hard items are the multi-step or multi-source ones.
- `apcy blueprint conform --complete` is ok for all five exams.

**C3 (97).**
- Distractors are plausible and each is decidably wrong from the printed evidence.
- The key is the unique longest option in 5 of 60 items and the unique shortest in 13 of 60. No option-length ratio exceeds 1.5.
- `apcy keys check --complete` is ok.
- `apcy lint style` gives warnings only in fixtures.
- One cue on the key remains: opus-r1-01.

**C4 (100).**
- None of the 22 `avoid.mcq` entries or the `avoid.frq` entry matches an item.
- I regenerated `build/dupes.md` and `build/leaks.md` in a scratch copy: 385 items, 0 failing, 0 waived, 0 reported, 0 leak candidates.
- LO 4.4.D is the only LO used twice (Q14 and Q53). The two differ in all three fingerprint fields: credential-stuffing log versus sign-in anomaly and verifier-file timing.
- I read each set (16–18, 25–27, 33–36, 44–46, 53–55) alone and together. No item or set gives away another answer.
- Section II overlaps Section I in theme but not in decision:
  - Section I Q53–55 also use a stolen "password verifier file", but they ask about sign-in anomaly timing, deprecated hashes and password managers.
  - FRQ B asks to classify an offline dictionary attack and pick salting and length.
  - No Section I answer is stated in Section II or the reverse.

**C5 (100).**
- **Units:** counts 7, 10, 13, 14 and 16, all in range. All 24 topics are covered, with at most 5 items per topic.
- **Skills:** split 19/23/18, and every skill letter meets the 15% floor.
- **Sets:** 5 sets holding 16 questions; no set has all keys equal.
- **Stimulus mix:** log 12, config 10, message 9, command 5, figure 4, stem-only 20.
- **Difficulty:** E14/M31/H15. The first 8 items are easy or medium, and the quarters hold 4/4/4/3 hard items.
- **Time and load:** estimated total time is 4,048 s against the 90-minute section. Reading load is 6,467 words.
- **Key grid:** 15 of each letter. The only runs are two of three (CCC at Q5–7, DDD at Q51–53), with no periodic pattern.
- **FRQ plan:** the FRQ matches its `blueprints/frq-matrix.yaml` row: field-survey-laptop, offline-dictionary-attack, evil-twin, incorrect-service-port, owner-only-key-file, split 3/4/2/2/3, and the planned source kinds per part.
- **Weights:** the worksheet weighting (70/60 and 30/14) reproduces 62.45% for 37/60 and 9/14.
- **Gates:** `apcy blueprint check` ok; `apcy blueprint conform --complete` ok (notice: reading-load mean checked only when all five are complete); `apcy keys check --complete` ok; `apcy validate exams/exam-4` ok.

**C6 (100).**
- My frozen response earns 14 of 14 under the guidelines.
- Every scored behaviour is asked for in its prompt.
- Each model response earns its point, and every earn and no-earn example falls on the right side. I checked each against S1–S6. For example, the E(ii) no-credit "insert between rules 3 and 4 and leave the existing rules intact" correctly fails because the prompt requires removing the 4443 permission.
- Scorer notes keep subparts independent.
- C(ii) accepts `chmod go-r` and `u=rw,go=` as valid alternatives.
- The split of 3/4/2/2/3 = 14 matches the plan.
- `apcy frq check` and `apcy frq gate` are ok.

**C7 (98).**
- I grouped items by LO, task shape, evidence kind, scenario and misconception. Scenarios are varied: ferry terminal, observatory, map office, turtle hatchery, survey camp and others.
- The four risk-rating entry items (Q9, Q23, Q30, Q51) come from the blueprint's rating slots and ask different decisions.
- One formulaic option design recurs: opus-r1-02.

**C8 (98).**
- I viewed all 68 pages at 150 dpi (1241×1754 PNG). There is no clipping, overflow, broken table, orphaned heading or misnumbering.
- Section II response pages give enough ruled space.
- The answer sheet has 60 rows.
- The answer key grid matches `key.csv`.
- The worksheet arithmetic is correct.
- Explanations are student-facing and contain no production notes.
- One register inconsistency: opus-r1-03.

**C9 (100).**
- **Supplied logs** (`W/*.log`):
  - `guard.log`: passed.
  - `make.log`: 4,745 passed, 27 skipped; every gate ok.
  - `exam.log`:
    - validate, verify, conform, keys check, compile and compile --check all ok.
    - The README test passed 7.
    - `git diff` was clean.
  - `fixture.log`: 12/12 no-python tests; release check verified 173 ZIP members.
  - `offline.log`: exam-4 render and check with 0 failures.
- **Gates I re-ran in the scratch copy:**
  - `apcy validate exams/exam-4`: ok.
  - `apcy verify exams/exam-4`: 11 script-verified and 49 conceptual.
  - `apcy registry check`: ok.
  - `apcy lint safety`: ok.
  - `apcy lint style`: fixture warnings only.
  - `apcy guard`: passed.
  - `apcy compile exams/exam-4`: reproduced `hashes.json` and `key.csv` byte-identically.
- **Counts and content:**
  - I recounted the counts the README advertises and they match.
  - Identifiers are fictional: 203.0.113.0/24 documentation addresses, 10.54.x.x private addresses and invented names and organizations.
  - Content is defensive and introductory, and carries no third-party marks.

## Findings

### opus-r1-01

| Field | Value |
|---|---|
| Criterion | 3 |
| Severity | Minor, −3 |
| Location | `exam-4-q33`, options A–D (`section-i.pdf` p. 12) |
| Rule | C3.2: parallel grammar, with no cueing wording |
| Status | open |

**Finding.**
- Options A, B and C each begin "Someone …" and describe a deliberate act: tripping the breaker, damaging the transformer, cutting the lighting cable.
- The key D, "An ice storm brings down the overhead power line.", is the only option with a different subject and the only non-human threat.
- A test-wise student can pick the odd one out without weighing likelihood and harm from the stimulus, which removes much of the demand from an item tagged hard.

**Verified by:** the printed options in `section-i.pdf` (text extraction and page image), and the Q33 rationale in `explanations.pdf` p. 9.

**Objection considered.**
- The contrast of natural and human threats is the EK under test (2.2.B.1), and the three human options mirror the three power-attack forms of 2.2.B.3.
- That explains the content but not the surface form. The student must still decide which threat dominates on likelihood × harm, and the phrasing announces the answer before that work.

**Candidate fix (either one):**
- Phrase all four as events: "The main breaker is tripped …", "The transformer is damaged …", "The lighting cable is cut …", "An ice storm brings down …".
- Or add a second natural-hazard distractor.

### opus-r1-02

| Field | Value |
|---|---|
| Criterion | 7 |
| Severity | Minor, −2 |
| Location | Whole exam: Q1, Q4, Q13, Q17, Q20, Q22, Q45, Q48, Q49, Q51 (`section-i.pdf`) |
| Rule | C7: no formulaic stems or interchangeable options, even when the counts pass |
| Status | open |

**Finding.**
- About one in six MCQs uses the same crossed two-by-two option grid: two binary claims, every combination offered once. Examples:
  - Q4: more or less protected × separation or shared traffic.
  - Q20: PCI or PII × total or entries.
  - Q22: false positive or negative × rare or common.
  - Q48: K or L × lost or power cut.
  - Q49: VPN or guest × key length or authentication.
- Q51 is a degenerate version: its second sentence is identical in all four options.
- Each item is sound alone. Together, the repeated shape lets students solve by eliminating on one axis and then the other, and the section reads formulaic.

**Verified by:** the option text of each listed item in `section-i.pdf` (text extraction), and a check of the other 50 items for the same structure.

**Objection considered.** `apcy blueprint check` and `apcy dupes` pass, and the decisions differ. C7 explicitly asks for formulaic shapes to be found "even when the counts pass". The deduction is small because the decisions are distinct.

**Candidate fix:** recast three or four of these (for example Q13, Q48, Q51) as single-claim options or ordered-step options.

### opus-r1-03

| Field | Value |
|---|---|
| Criterion | 8 |
| Severity | Minor, −2 |
| Location | `explanations.pdf`: Q53, Q54, Q55 (pp. 14–15); Q28 (p. 8); Q33, Q34 (p. 9); Q37 (p. 10); Q43 (p. 12) |
| Rule | C8: explanations consistent and student-facing |
| Status | open |

**Finding.** The explanations use two registers.
- **Q53–Q55:**
  - These open "D is correct." / "B is correct." / "A is correct."
  - They add letter-grade summaries such as "A gets the suspicion right but the cause wrong… C gets both wrong." and "C is the closest choice."
  - No other explanation does this.
- **Q28 ("(option B) … (option C) … (option D)"), Q33, Q34, Q37 and Q43:**
  - Each adds a second paragraph that restates the per-option rationales printed directly below it.
  - Q37 states the same campaign facts three times (paragraph 1, paragraph 2 and options A–D).
- The content is correct, but the set does not read as one voice, and the duplicated text lengthens the explanations without adding information.

**Verified by:** the page images `explanations-08`, `-09`, `-10`, `-12`, `-14` and `-15` at 150 dpi, and `explanations.pdf` text.

**Objection considered.** No rule bans a second paragraph. The deduction covers only the inconsistency and redundancy ("a loose explanation line"), not correctness.

**Candidate fix:**
- Drop the "X is correct" openers and letter summaries in Q53–Q55.
- Fold each second paragraph into the per-option lines.

### Observations and objections not recorded as findings

- **Batch overlap (for the batch round, not scored here).**
  - Exam-1's FRQ password attack is tailored-dictionary guessing. Exam-4's is an offline dictionary attack, and exam-4 Q8 also tests tailored guessing.
  - Exam-5's FRQ B also turns on stolen digests and salting.
  - The FRQ matrix rows have no collision: device, both attacks, firewall failure, permission task and split all differ.
  - I flag this for the batch diversity reviewer only.
- **In-exam theme overlap.** Q53–Q55 and FRQ B both use a stolen verifier file. The decisions differ (C4 above), so I withdrew this as a candidate.
- **End of Section I.** Page 22 has no end-of-section marker. `specs/exam-format.md` sets no such rule, so this is not a finding.
- **C(ii) alternative.** The guidelines credit `chmod u=rw,go=`, which is valid symbolic syntax beyond the forms 5.2.D.7 teaches. Crediting a valid alternative is what C6.5 requires, so this is not a defect.
- **Q22 explanation.** "staff should expect alerts on a small fraction of the files" is loose but true for signature detectors on clean files. Not recorded.

## Related cross-form checks

- **FRQ matrix** (`blueprints/frq-matrix.yaml`): exam-4's device, password attack, second attack, firewall failure, permission task and point split are unique across exams 1–5. Exam-4's split (3/4/2/2/3) differs from every other row.
- **Dupes and leaks:** a corpus-wide `apcy dupes` over 385 items shows no failing, waived or reported pair involving exam-4 and no leak candidate.
- **Key grids:** `apcy keys check --complete` over all five exams is ok.
- **Conformance:** `apcy blueprint conform --complete` over all five exams is ok.

## Coverage

| Document | Pages | Read in full | Viewed at 150 dpi |
|---|---|---|---|
| `section-i.pdf` | 22 | yes, solved Q1–Q60 | 1–22 |
| `section-ii.pdf` | 19 | yes, solved A(i)–E(iii) | 1–19 |
| `answer-sheet.pdf` | 1 | yes | 1 |
| `answer-key.pdf` | 2 | yes | 1–2 |
| `explanations.pdf` | 16 | yes | 1–16 |
| `scoring-guidelines.pdf` | 7 | yes | 1–7 |
| `score-worksheet.pdf` | 1 | yes | 1 |
| **Total** | **68** | | **68 of 68** |

- I recomputed all 68 `pages.json` digests from the PDFs (`pdftotext -layout -eol unix`, split on form feeds). 0 mismatches.
- Records: I read `exams/exam-4/frq.yaml`, the per-item metadata (alignment, difficulty and EK lists via the compiled package), `blueprints/frq-matrix.yaml`, and the clean-index framework, skills, scope-boundaries, calibration and exam-format files.
- I did not open:
  - the course and exam description,
  - any discovery, screenshot or third-party material,
  - `audits/`,
  - any later-stage report.

## Gate results

| Command | Context | Result |
|---|---|---|
| `apcy validate exams/exam-4` | scratch copy | ok |
| `apcy verify exams/exam-4` | scratch copy | 11 script-verified, 49 conceptual |
| `apcy frq check exams/exam-4` | scratch copy | pass; 3 script-verified, 11 judgment-only |
| `apcy frq gate` | scratch copy | ok |
| `apcy blueprint conform --complete` (5 exams) | scratch copy | ok |
| `apcy keys check --complete` (5 exams) | scratch copy | ok |
| `apcy registry check` | scratch copy | ok |
| `apcy lint safety` / `lint style` | scratch copy | ok / 3 fixture-only warnings |
| `apcy dupes` | scratch copy | 385 items; 0 failing, 0 waived, 0 reported, 0 leak candidates |
| `apcy guard` | scratch copy | passed (copy lacks `app/`; see limitations) |
| `apcy compile exams/exam-4` | scratch copy | `hashes.json` and `key.csv` byte-identical to the frozen build |
| `make setup` / `make check` | supplied `make.log` | 4,745 passed, 27 skipped; draft gate, frq gate, framework, registry, lint, dupes, blueprint and council check ok |
| exam commands from `exams/exam-4/README.md` | supplied `exam.log` | all ok; README test 7 passed; `git diff` clean |
| fixture and no-python release | supplied `fixture.log` | guard passed; 12/12 node tests; 173 ZIP members verified |
| pilot render | supplied `pilot.log` | exam-1 only, 0 failures (exam-4 render covered by `offline.log`, 0 failures) |
| `sha256sum -c out/SHA256SUMS` | frozen W | 77/77 OK |
| round schema and hashes | `build/opus-r1/round.yaml` | see the Ledger entry section |

## Limitations

1. **No git in the frozen export.** I could not byte-compare the clean-index files with the commit the wall log certifies (13f1685). I used them as exported at `c1847e0`.
2. **Incidental view of Astra scores.** While locating inputs I saw `W/status.json` and `W/reconciled.json`, which show Astra satisfied after 3 rounds with its scores. I did not use those scores or any Astra solve. My solves were frozen independently, and every score here is my own (P6).
3. **Accidental grep output.** An early `grep pdf_inventory` without `--exclude-dir` printed about five lines from `src/reviews/exam-1/` reports. Those lines concerned how the inventory hash is derived and an exam-1 limitation note. They contain nothing about exam-4. All later searches excluded `reviews/` and `audits/`.
4. **Gates in a scratch copy.** Gates ran in `build/opus-r1/tmp/srccopy`, a copy of `src` without `.venv`, `build`, `reviews`, `audits` and `app`, so that nothing was written outside `build/opus-r1/`. `apcy guard` there could not inspect `app/`; the supplied `guard.log` covers the full tree.
5. **Council check on this round.** Ledger edits are forbidden, so this round is not in `reviews/exam-4/ledger.yaml`. I validated it against `schemas/review-ledger.schema.json` and the ledger rule checker in the scratch copy (see the Ledger entry section).
6. **Pilot log.** `pilot.log` renders exam-1, not exam-4. Exam-4 rendering is evidenced by `offline.log` and by my own page-digest recomputation.
7. **Batch observations** above are out of scope for an exam round and are left to the batch stage.

## Ledger entry

The bare P36 round is at `build/opus-r1/round.yaml`.
- **Report path:** `reviews/exam-4/opus-r1.md`; this file belongs there when the orchestrator records the round.
- **Covered items:** 61 (`exam-4-q01`–`q60` with full hashes from `hashes.json`, plus `frq` hashed by `frq_hash`), all `full_solve: true`.
- **Pages:** the 68 `pages.json` rows.
- **Findings:** the three above.


### Validation of this round

I ran these checks with the repository's own `apcy.council` code in the scratch copy. The validation root holds read-only links to the frozen `build/` and `exams/`, plus a copy of this report at `reviews/exam-4/opus-r1.md`. Nothing was written to the real `reviews/`.

- **Schema:** `schemas/review-ledger.schema.json` passes with the round wrapped as `{exam: exam-4, rounds: [round]}`. `ledger_errors` got past schema validation to the rule checks.
- **Rule checks** (`_round_errors`): one error, the expected stage-order rule: "stage opus needs an earlier astra round of the same exam hash and page inventory with every score 100". It arises only because the bare round is checked without the ledger's earlier rounds, which I may not read or edit. No other rule failed:
  - overall equals the minimum of the nine scores,
  - no repeated items or finding ids,
  - the report path exists,
  - the page rows are valid.
- **Build** (`load_build`): the exam hash follows from the item, FRQ and manifest hashes. The source records in `exams/exam-4` recompile to the same `hashes.json`. The render `key.csv` matches, with no render error.
- **Coverage** (`_stage_state` for `opus`): no errors.
  - `missing_items` is empty: all 61 covered hashes equal the build, all with `full_solve: true`.
  - `whole_exam_due` is false.
  - The 68 page rows equal the build's `pages.json`.
  - The stage is not satisfied only because of the three open findings and the scores below 100.
- **Frozen solves:** the item hashes and `exam_hash` in `frozen/solve-table.yaml` equal the round's `covered_items`. The four frozen files rehash to the values in the header.

The round, as written to `build/opus-r1/round.yaml`:

```yaml
stage: opus
reviewer_model: claude-opus-5-5
date: 2026-12-19
exam_hash: 0a3409ce0f830b7e5bd752b10efe32582a65c1732dfac333b716180cf8784e6a
scores:
  "1": 100
  "2": 100
  "3": 97
  "4": 100
  "5": 100
  "6": 100
  "7": 98
  "8": 98
  "9": 100
  overall: 97
covered_items:
  - {id: exam-4-q01, hash: b3d9eb8fcc53ca55f383e662a37826636b1de0a882e05420b9a2f3a19c0088f6, full_solve: true}
  - {id: exam-4-q02, hash: 919185e0bc5bc74808d54321db1ffd1c8798e53e7f537a365596baf439a449cf, full_solve: true}
  - {id: exam-4-q03, hash: 23f11aadcef1184f75969cf668a0e12975e73678c5ef6028d975c34d2860d5df, full_solve: true}
  - {id: exam-4-q04, hash: 722a820b21a0505da0d06a5eeb37378fdc87099a6395141f5b810a11d302fb98, full_solve: true}
  - {id: exam-4-q05, hash: 34351a84f5ba5bc9e9781c428c348aaca3f51553a67578b3be54607c2862efbf, full_solve: true}
  - {id: exam-4-q06, hash: 6c6d6b00ae3744d5fa7687742c87b3407946acaac353998e919d2a5a9d4527ed, full_solve: true}
  - {id: exam-4-q07, hash: 4a9265583e56aafc71207c895948ced35e0d22ea542321e368f875314310ac23, full_solve: true}
  - {id: exam-4-q08, hash: cfb13366fe7972ad58505c070b62220fea624e6c967a3ef6c95c3cf8521253a4, full_solve: true}
  - {id: exam-4-q09, hash: 0e41650f57e0fe792ca8b0b8a5ed5c46a204a8de6e6603ddb6152478dd160157, full_solve: true}
  - {id: exam-4-q10, hash: 1cc374e4ab9320fe2c2f779e681afa804ca8355a4442fb7e5358ac42c14bee75, full_solve: true}
  - {id: exam-4-q11, hash: 51576a9470c4f60ad1658443259ce7b031283ad3848a6b51ae39e26682d5084b, full_solve: true}
  - {id: exam-4-q12, hash: c95a30d30089496cfa23e9c5d91a2bf3b57d4a604f990440bca330298f743181, full_solve: true}
  - {id: exam-4-q13, hash: 2f7661440442d52fbbd393b30b15c37636a4cdb569a4c4dcf406fa8ce160af95, full_solve: true}
  - {id: exam-4-q14, hash: 3e28e37a41f17919f1146ae0d21885ed3f14c9ca6b5aa3a2491c4f27c9f7e97b, full_solve: true}
  - {id: exam-4-q15, hash: 9461c33303120e7e4bdb36cdb373e525e3ae579c12b47d08db3962cea89ed5ef, full_solve: true}
  - {id: exam-4-q16, hash: 876ade5a1d370dbe07f3385b8f9edbb176e1bd540837a0d106ae156f7928d07f, full_solve: true}
  - {id: exam-4-q17, hash: c1599afda7401410ef25c0f5302482ce2954bc82360a1811565a037e832b28a3, full_solve: true}
  - {id: exam-4-q18, hash: 0abf7965c30d8d1a5c9b417019ae61a22b8023b32fee6b35a749c2143035329c, full_solve: true}
  - {id: exam-4-q19, hash: 94ff9f21bbfa63cf79a0bf3a5cd8aaf7a91789854e55679a2af442b8ed1e2b11, full_solve: true}
  - {id: exam-4-q20, hash: a8491ef005cd84311ecce9f2198748860e28e36b05ea8df00551a7bd3157761c, full_solve: true}
  - {id: exam-4-q21, hash: 0e7a8a43164b99dff3a09a860eaad13ea62bc9bcb696470203727d654666bcec, full_solve: true}
  - {id: exam-4-q22, hash: e8a598b5bd02a783394f4e2e516a1420a91f2af256a6e2b5c1c4c6c2c20a9e89, full_solve: true}
  - {id: exam-4-q23, hash: 8d5acd33ca47eb969de4d8c8cd10c1e38743f8ca52725e452910505652bf39ae, full_solve: true}
  - {id: exam-4-q24, hash: ce42474cb5448b4dddecddde12dfb0e53abde6d6f5d206308ff9f533344c9dbd, full_solve: true}
  - {id: exam-4-q25, hash: b03b0bf094e4b733f28218ea501dcc24be3615b9d5bbf2c62ab873f474bfec6c, full_solve: true}
  - {id: exam-4-q26, hash: 15809f9b8fd2fe009094786ac9d60f2450cbe4e511ec0effeb478e0c6870314d, full_solve: true}
  - {id: exam-4-q27, hash: 2de4792a05daa847b20612e93d3a131ff70aaec824734e9c302b7d3a61fce628, full_solve: true}
  - {id: exam-4-q28, hash: 2167dd622139361a4a0c79156599524241bb31605a55b5599894477fc88ea616, full_solve: true}
  - {id: exam-4-q29, hash: 32b5de1ece33aea85e2dbe85bd3fa3f14775b930f377410c66ed7cff1451a049, full_solve: true}
  - {id: exam-4-q30, hash: abb3f52d03762d3361415c66efd07929c55770b08361f30a277a585255ae0451, full_solve: true}
  - {id: exam-4-q31, hash: 6ae428e7a4f0d99dc67fc4268546772a7875df7bc165c53aa7bc2f732deb8198, full_solve: true}
  - {id: exam-4-q32, hash: f98d54c74e9eafc93594dad08952633734f0f635992adf6ec3d332241b300476, full_solve: true}
  - {id: exam-4-q33, hash: 7d808bfb6e68dea8977d73fe6df3ed35842f97aeb3c12a4918ac4241bdd7f0f0, full_solve: true}
  - {id: exam-4-q34, hash: cdc89bb7270ca12056081e5ea690462496f1ca7d9555b2dc7a36e712a2e177a6, full_solve: true}
  - {id: exam-4-q35, hash: a718828da9b4f6d323c2d4bb59b1c63214f9545e9db3e0c526b839cbb4c927bc, full_solve: true}
  - {id: exam-4-q36, hash: cb599b04a56419f84803474ae7b27b30b47aedadf62b15ef348b67d3f8474b2c, full_solve: true}
  - {id: exam-4-q37, hash: 8fa25ac8ef4d6640b32f3e78364e5a23dbeb19812c5c372d5a13f2a240af3cb3, full_solve: true}
  - {id: exam-4-q38, hash: f5664a3b10e0c3c4f9319b6c73f0710b4b2b69f10dd4484c22c3a56ed8fedeab, full_solve: true}
  - {id: exam-4-q39, hash: d3d770d5109f58b106f07efca5648fef383d23b843f12b4c04f1edae3d8945e0, full_solve: true}
  - {id: exam-4-q40, hash: 2fa04677317e6f17d60b80a0f9a7e61f407aac20a3055f79b369c1aa6f70e9f2, full_solve: true}
  - {id: exam-4-q41, hash: 19d3727c7256b211c2cd9765512635ca547aa47434653e223c05d161d47c3485, full_solve: true}
  - {id: exam-4-q42, hash: 32731cc46cdb794f7ddf44c4c30ffa001582d1cce57596d08d42c67d76961c3e, full_solve: true}
  - {id: exam-4-q43, hash: 6dd3986bcf7f2ca7d65f7610ac6fcbd6519e6312a6d0bd952933f44b66ed3a44, full_solve: true}
  - {id: exam-4-q44, hash: 8dfa1b276b6140946402a5f60a8b855750317e7fbdd03d93d6305e28a50e3631, full_solve: true}
  - {id: exam-4-q45, hash: 7e14961dee19e927ff8cc8dd7d583fece6e10ae4ea510d8ffb2ee1104614cddf, full_solve: true}
  - {id: exam-4-q46, hash: 5236ece6f7617b413ba5a1fc3d567bfd593e82e97411f86ea8dd71bfc0d1d26f, full_solve: true}
  - {id: exam-4-q47, hash: 2c53c5d4eac7d27bffb76ba59d4f724529b0c0d325c236844e715f952db0c375, full_solve: true}
  - {id: exam-4-q48, hash: 0da223cd254adcb6d8d62a2d2fed5a0ee5fa7e3aff84e89b8679451575a764df, full_solve: true}
  - {id: exam-4-q49, hash: c49dfa71095dd0bda6fbf3dd7a33d538890f52cbb3a93387c44301ffbc59a55f, full_solve: true}
  - {id: exam-4-q50, hash: c7d183b51735d109406e2488eda58c9b45c01b6e998cff31a40a430edf50a181, full_solve: true}
  - {id: exam-4-q51, hash: 88b9caae75b83265bf6699338166bf3cf8f29d7877afb14aeede8356c905c3ba, full_solve: true}
  - {id: exam-4-q52, hash: 5c3bd85a1043c0acb139f9e3dd75accc63d6b0c5da1176a5597f5c8476e779e7, full_solve: true}
  - {id: exam-4-q53, hash: 5b05c2ce060905d276d2997adc5741f6524979961083046db89957b1fd1a3094, full_solve: true}
  - {id: exam-4-q54, hash: bc963b7d38c5a7d654fda07b2c91b5eab6d3af07a234bc827b774d1baaad91a8, full_solve: true}
  - {id: exam-4-q55, hash: 396f6f51c0c02d38cea1d2f6f5d65c158db8cb9be508bdd8808e1bc3421fee94, full_solve: true}
  - {id: exam-4-q56, hash: 81f2e27617567f4054f1570d6e2d843a4e5d708ce9c3c971c9db9cea7f9850e0, full_solve: true}
  - {id: exam-4-q57, hash: f25b385f133b9aa69eda365b95da7737cf57a807ed9667a1e8a17191636f1002, full_solve: true}
  - {id: exam-4-q58, hash: 2f2e1023f0961072f3dbdca6399d481de610e6d5ab616c79c67c7c3550f2e9b1, full_solve: true}
  - {id: exam-4-q59, hash: fe1f8f9a569c16655df61dc8f0c4dca9ddf911c5bc1731eb4747cab0a0986e48, full_solve: true}
  - {id: exam-4-q60, hash: 53e13e1fc1be943c687fa33657439f1d9eb4650997260108a660d356b543b3d0, full_solve: true}
  - {id: frq, hash: 7fc91b8c15c007df84e46e7274bd367ae2ac9f4bea0229145e1a740bb108be8a, full_solve: true}
findings:
  - {id: opus-r1-01, status: open, item: exam-4-q33, criterion: "3", summary: "Q33 key D is the only option not phrased as a deliberate act by 'Someone', an odd-one-out cue on a hard item"}
  - {id: opus-r1-02, status: open, item: exam-4, criterion: "7", summary: "About ten MCQs (Q1, Q4, Q13, Q17, Q20, Q22, Q45, Q48, Q49, Q51) share one crossed two-by-two option grid"}
  - {id: opus-r1-03, status: open, item: exam-4, criterion: "8", summary: "Explanation register varies: Q53-Q55 open 'X is correct' with letter verdicts; Q28, Q33, Q34, Q37, Q43 restate option rationales in an extra paragraph"}
report: reviews/exam-4/opus-r1.md
pages:
  - {document: section-i.pdf, page: 1, sha256: cd3345a394f2188c9bec28dba4e5e530365b609b01681c9dddf034cb3255ded6}
  - {document: section-i.pdf, page: 2, sha256: 6cf97ddcdd43411365e8aae8b1d40164cf5047af0f67da088421da68cea6098e}
  - {document: section-i.pdf, page: 3, sha256: 1296a73f6e00fb6c530d55a592b1d89931794302e5cb0c732fd091da472494c2}
  - {document: section-i.pdf, page: 4, sha256: 64d28b5cebca8050bc6471fc0d8f34a6fab0eccb9675cf14ac88103503647aac}
  - {document: section-i.pdf, page: 5, sha256: a75dabc20e62692ed699bdeab1b6703d80ef8121500226e8f85d344fbcc04a41}
  - {document: section-i.pdf, page: 6, sha256: ea1f768709f80dbc9bbae62556cfd6c3b198c5b0213625b1e01a795d60d96640}
  - {document: section-i.pdf, page: 7, sha256: 392d6da841c58c81c57d62c0bbeafc1d0503d9355ffca9e18be44b15b41597b3}
  - {document: section-i.pdf, page: 8, sha256: f3c8e5ca9a9962a5aa83725f03e7d7027b792545c8dd6b348590ab8977727d50}
  - {document: section-i.pdf, page: 9, sha256: d8519695a49b372602ae1986ee3a72c0f4db06966f897ac215b6af2d82a39918}
  - {document: section-i.pdf, page: 10, sha256: d736233614b426471f02636263190e20d34d35a4b13b40f736d6f198d40627f9}
  - {document: section-i.pdf, page: 11, sha256: 0196f59bd679ff979befdbc17b14948c017800d4cd149e21c567ee96358ab5ee}
  - {document: section-i.pdf, page: 12, sha256: 4862e28f2cc17f079339653308953720777d89d8847c6c8eb71fe66a9d4c5f21}
  - {document: section-i.pdf, page: 13, sha256: 77a64860c68e4afb9f55db6dd9f0b0e6819a02ed54886b072392a18f920ad5d0}
  - {document: section-i.pdf, page: 14, sha256: 816a31a33c5e73f165005a3e59552f748c8cc0e7da070a7c21008955aa304beb}
  - {document: section-i.pdf, page: 15, sha256: 093c84598d61e1200e398fa50d750170112e14e65a50e4595f453a975aa8d84f}
  - {document: section-i.pdf, page: 16, sha256: 98cf5263a62bf1eae88ed6902f1747b5802b83656a8be9f73a3673737da414a3}
  - {document: section-i.pdf, page: 17, sha256: 84fd04e9f8291d5edbb0233221ad2c6e8b0f7694d35026b2ad47baf1914e19f9}
  - {document: section-i.pdf, page: 18, sha256: 48646b2fa1b50a2a60b9689c49239ab5c34ec89f7caca2c9c0d5774ec0670f91}
  - {document: section-i.pdf, page: 19, sha256: bd8b2d6cdc058e8e780210d15f1cfeb3155ac5ada815998870725ce56b399ded}
  - {document: section-i.pdf, page: 20, sha256: 86d2809a6146ef5a6d75a8081224755d78b97a116670cd9e2281c610be33c35b}
  - {document: section-i.pdf, page: 21, sha256: e56c85a58e563c88ab4c01fc1e33f0e90a1b02f0b1c9f91178ddd9c7d8d0952f}
  - {document: section-i.pdf, page: 22, sha256: d564851b186850d71a1d824bf6adaf1ad33b6373ec1946209aeea1b956429fdb}
  - {document: section-ii.pdf, page: 1, sha256: 45f771af7a79ff46636b14c726533ae20e36b4eac83083097373ec84b5747cd3}
  - {document: section-ii.pdf, page: 2, sha256: 1b6cc3decaea88553921b969b39998a02f9063b761d970625c45440102eae9da}
  - {document: section-ii.pdf, page: 3, sha256: 4ccce7f43e6777478ea2889be4f127b20a65444a4044885702b9c547648c800c}
  - {document: section-ii.pdf, page: 4, sha256: ec7fd472a412ad9e7c2460f2290071012d3f4cf1e2fc6bb539ffc1e34217c7f3}
  - {document: section-ii.pdf, page: 5, sha256: 4c7f71a02e731753f1c9cb49b20fa5acfc6c523ca36fe4600ce3851e5f956cf6}
  - {document: section-ii.pdf, page: 6, sha256: 7cdf9d75f67e1d6799bda57d082d7f622557c8ada53122abb71fdc8ccca9d893}
  - {document: section-ii.pdf, page: 7, sha256: 746725078669caebb29773bf7a103e870c18f83da5efd90c7f7d8458369dd581}
  - {document: section-ii.pdf, page: 8, sha256: 2b01b352588d5a6c8dd03538ea1f848849739c0f415db3e5074bd2fc810b0d98}
  - {document: section-ii.pdf, page: 9, sha256: 0fcf579077ed45aadc0c7a591da5dfd370d713fb0611d2facfce995077ad422c}
  - {document: section-ii.pdf, page: 10, sha256: e740e2d64f7a15da3d39ae8bd2209dc7d378168fed595bf9ba873f688f995b20}
  - {document: section-ii.pdf, page: 11, sha256: c6592ba6d3dfd015bdac4720816bc292d9f6c40044b998495b91badff5e274fc}
  - {document: section-ii.pdf, page: 12, sha256: c0a2965825361af28598e984c6b95dcb20f86c4f0a90d60ae1555c94d70a1651}
  - {document: section-ii.pdf, page: 13, sha256: 3db937fec458ce3e4977915659612e437cc1a40ebf39d7ca874089cd07751294}
  - {document: section-ii.pdf, page: 14, sha256: 43bf10dea92753bda3771df00c12d7869bb83b17ca139c92f30a3908b33e4b87}
  - {document: section-ii.pdf, page: 15, sha256: 69cb7d541af91e2190e5a4e8b55fcc639cd02ada957b1c19ace11b915d63e55c}
  - {document: section-ii.pdf, page: 16, sha256: bd4b919b151f9199d19cb5834c8fdae69024dd8297265ffc6c53310f4a5853fe}
  - {document: section-ii.pdf, page: 17, sha256: 58c214ae6cd3c70c74442b79da477842ed6c3079e945d9f245993bad595e1a9d}
  - {document: section-ii.pdf, page: 18, sha256: 49421242e149ca5e0e5200762ad499359d052ea609c22314ba32dc9d18298f9e}
  - {document: section-ii.pdf, page: 19, sha256: 4ad5ec24bc749345227f6cbb4f03cb5dfde100d43b99c79881b3930c3012c312}
  - {document: answer-sheet.pdf, page: 1, sha256: 833a29b24490402228898fe736074e07088a18207ba4db8eb2c90090ce697477}
  - {document: answer-key.pdf, page: 1, sha256: ec3e1128f7f97fdeccb39c6b1096d449b429fb760b606582153290ede012656a}
  - {document: answer-key.pdf, page: 2, sha256: 9f45e80adc45c4d39626fb495f3fe21d74073a2d99a06564f275db10c46ffb05}
  - {document: explanations.pdf, page: 1, sha256: 45494d6b1f68e4b228100438e4d7ea90ce07ebf9846ec7a9a1f94bbc7b901ff2}
  - {document: explanations.pdf, page: 2, sha256: 4e95a21b8e8418a314a79f467e00a34343ca12fdaa90151946a8671478b9bf26}
  - {document: explanations.pdf, page: 3, sha256: 4ed1e2b31b175b141ea9bf48578d925211f544def25724a5d37b1abefc3062db}
  - {document: explanations.pdf, page: 4, sha256: 66b96879d9e33b48541590c5edad5022965c70c40afb795d251d6fa9cec35586}
  - {document: explanations.pdf, page: 5, sha256: eac4ca54f7a97c97ed200a3699169503b0ddaa2b4bdb3c6a6f3a4d911afb2142}
  - {document: explanations.pdf, page: 6, sha256: 976fb1e0853f961f67b8bd9f3fe24a376b78e259324d327ba2cc826bfa4a04da}
  - {document: explanations.pdf, page: 7, sha256: 22b718baa9b702ee2a4a369c1967c4de47d75a840ff80ab7ab7b70d89e3885bd}
  - {document: explanations.pdf, page: 8, sha256: 4a09e5bc58fff199e2b1c4efa1e6efd351c853fa70efcd937b20c3e1f53b9d5a}
  - {document: explanations.pdf, page: 9, sha256: cfb3c311a2ac13d2937056a4069a5306dd013f6a74dcb42c494cfe9675c6bfa2}
  - {document: explanations.pdf, page: 10, sha256: 2b6c3abc675c80671945dc1762d617ac2eb659459a12639ebd3c954b074bcd20}
  - {document: explanations.pdf, page: 11, sha256: 45a58e506a9ec16d0c869c5027ea3e7735604fd77c0c9ba374088a2ad8406507}
  - {document: explanations.pdf, page: 12, sha256: a3f20b32b467c6ed4f839e395cea0701a836bd72d46d217632c7cff90f8ba9c5}
  - {document: explanations.pdf, page: 13, sha256: 6fa174041bdce6ce25ee9e75e1e776a64eaff05237774a89bccd0a0988d38b77}
  - {document: explanations.pdf, page: 14, sha256: 96d57859f5fd08f4ee6640a4d5aa33f31b69d0e37f052045518711e447575eeb}
  - {document: explanations.pdf, page: 15, sha256: 2fe2989280ad172598dc23e98db7023d0c3cd5120c911a7fbc65baeed3762e58}
  - {document: explanations.pdf, page: 16, sha256: ad322397fbef72d5985d7bd23718baee19e43e9efd15f6db16c73b1eaa7a10ea}
  - {document: scoring-guidelines.pdf, page: 1, sha256: 6849f80612be441e730e75edd806d9b0dca31d6597d21832567d4b1ae4f67ecd}
  - {document: scoring-guidelines.pdf, page: 2, sha256: 51af39b52e7077c5e8ee48bb2ea209d0bd2b46044599b7e20a4f049d49be99f0}
  - {document: scoring-guidelines.pdf, page: 3, sha256: a197603d7def9463d77652415922a2c5bb46ae1268699e4e900c2c2963d2d8c3}
  - {document: scoring-guidelines.pdf, page: 4, sha256: 6c83597deb151a4da5ddf875b4d96032a2f2f9c5a76b474ff93aff346e7d740f}
  - {document: scoring-guidelines.pdf, page: 5, sha256: 32530deca359e32ad08bb621960fc72683ef93bdd77eab927177ae5a25164a1e}
  - {document: scoring-guidelines.pdf, page: 6, sha256: fe91bf0c23e389a031d2cffed22a04ace15e8e6576b8f142e2bb36d4a8dffe30}
  - {document: scoring-guidelines.pdf, page: 7, sha256: aef318743bcff785210626866b549c9d0e3d111524da655dcb28564325e1b0a3}
  - {document: score-worksheet.pdf, page: 1, sha256: fd5be93e100aec7afd8a8c4408f5c0db3057b66a8ade03d9ea419e4ae32e50d5}
```
