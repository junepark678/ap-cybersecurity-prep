# Exam 1 · Fable round 1

**Result: not cleared.** Two findings are open (`fable-r1-01` under criterion 2, `fable-r1-02` under criterion 6). Criterion 9 is unset because `make setup`, `make check` and the ENV-PDF render were reserved to the parent and I did not run them, so Overall is unset too. All 60 blind answers equal the key and my blind FRQ response earns 14 of 14.

## 1. Header

| Field | Value |
|---|---|
| Exam | `exam-1` |
| Stage | `fable` |
| Round | 1 |
| Reviewer model | `claude-fable-5-2` |
| Date | 2026-12-19 (Asia/Seoul) |
| `exam_hash` | `bc36b7d20db785e3a0f52c45dc8beea0ffbc7a55bb6ed1a3570a1c0c63f60e94` |
| Scope | `full`: 60 Section I items, the FRQ (14 criteria), 65 rendered pages in 7 documents |
| Commit | `b8174b779522a0fd77e46cb92693284612d9882b` (frozen archive supplied by the parent) |

### Inputs and hashes

| Input | SHA-256 or value | Check |
|---|---|---|
| `docs/drafting/review-brief.md` | `ddc09a4708754c76dd16d561d0c0ddb4e84121534f96fc376837e4b983eddd27` | recomputed, equals the value in the delegation and in `verified-scope.json` |
| `build/exam-1/hashes.json` | `ab9bc06f9ca7c9f1511ab9acdf81bbfc71d65fe406eb67038ae0883157c1904f` | recomputed, equals `hashes_sha256` in `verified-scope.json` |
| Manifest hash | `2ecb5061eed7458fdf9e58bece2204136028d5c2815ce51bac626ecf3a8449c7` | equals `exams/exam-1/README.md` |
| `frq_hash` | `c5866c5c639691f9613b72ae98453b11a3f72143d2abbee356497d0a70019def` | equals the bundle solve table and the README |
| 60 item hashes | listed in section 6 | all 60 equal the bundle's blank `solve-table.yaml` and `hashes.json` |
| `out/SHA256SUMS` | `957d790edf6fe97760253e82c1ee9cfce3bc5af727fb99e77bb5db66b8f87601` | equals `pdf_inventory_sha256`; `sha256sum -c` gave 74 OK, 0 failed |
| `out/exam-1/pdf/pages.json` | `b6edf0dac3cf8835f0af6803553747fa625c317be6baab3a8ebb223ce63cff33` | 65 rows; I recomputed each row's text-layer hash from the PDFs, 0 of 65 differ |
| `out/exam-1/pdf/render-check.json` | `failures: 0` | read |
| Bundle booklets (`section-i.pdf`, `section-ii.pdf`, `answer-sheet.pdf`) | byte-identical to the copies under `out/exam-1/pdf` | compared |
| Bundle `sealed/` (4 PDFs) | byte-identical to the copies under `out/exam-1/pdf` | compared after the freeze |
| Clean index (P2) | certified at `13f168582f370567c35e911fc40006091c6ee1d0` in `docs/clean-room/wall-log.md` | the parent certified it unchanged; I followed no source locator |

### Room attestation

ROOM-CLEAN. I worked only from the frozen archive, the parent's `verified-scope.json` and `out/exam-1/pdf`, and my own general knowledge. I did not open the live checkout, `reviews/`, `audits/`, any other agent's report, any other archive or any outside source. I delegated nothing and wrote nothing to GitHub. Every file I wrote is under `build/fable-r1/`. I made no ledger edit.

### Blind-solve attestation

- I worked all 60 questions and wrote all 14 FRQ responses from the unsealed booklets in `build/review-bundle/exam-1/fable/` before opening any answer-bearing file.
- Frozen at **2026-12-19T17:51:26+09:00** (08:51:26 UTC), then set read-only:

| Frozen file | SHA-256 | mtime |
|---|---|---|
| `build/fable-r1/prekey/solve-table.yaml` | `f279b3c1baf75047898c9f5366aa8ee88691ea77a2728ba1de08421c73270074` | 2026-12-19T17:51:26+09:00 |
| `build/fable-r1/prekey/frq-response.md` | `aeb9902c14cd8b602381976bba184fd6f5c3dd7c5db0b770bfe462ab0a897374` | 2026-12-19T17:51:21+09:00 |

- Opened before the freeze: the review brief; the bundle's `bundle.json`, blank `solve-table.yaml` and three booklets; rendered images of Section I pages 6, 7, 16 and 17 (the figure pages, same content as the booklet); the parent scope files `commit`, `verified-scope.json` (hash lists only) and the first 150 lines of `next.json` (a scope listing, no answers).
- Closed until after the freeze: `sealed/`, the item, stimulus and FRQ records, `package.json`, `key.csv`, `alignment.csv`, blueprints, all verification output, the scoring guidelines and the explanations.
- No solve was changed after the freeze. Both hashes were re-verified when this report was written. Appendices A and B reproduce the frozen content so the solves survive outside `build/`.

## 2. Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 1 | `exam-1-q01` | `0a3cb98cc8a4` | C | C | yes | agree | - |
| 2 | `exam-1-q02` | `bf2e93e75866` | D | D | yes | agree | - |
| 3 | `exam-1-q03` | `f4745292f31d` | B | B | yes | agree | - |
| 4 | `exam-1-q04` | `6b843568b302` | C | C | yes | agree | - |
| 5 | `exam-1-q05` | `746c4d59137f` | D | D | yes | agree | - |
| 6 | `exam-1-q06` | `58100a4be9ea` | D | D | yes | agree | - |
| 7 | `exam-1-q07` | `afdd209e1a71` | A | A | yes | agree | - |
| 8 | `exam-1-q08` | `72d750f96015` | B | B | yes | agree | - |
| 9 | `exam-1-q09` | `ac2f0e0d5ff7` | A | A | yes | agree | - |
| 10 | `exam-1-q10` | `e7d5cebe5352` | B | B | yes | agree | - |
| 11 | `exam-1-q11` | `afbe074f7a8f` | D | D | yes | agree | - |
| 12 | `exam-1-q12` | `af8b2a995727` | A | A | yes | agree | - |
| 13 | `exam-1-q13` | `a4391b7b9ba9` | A | A | yes | agree | - |
| 14 | `exam-1-q14` | `6c5ffb9db79f` | C | C | yes | agree | - |
| 15 | `exam-1-q15` | `466b0e4161dc` | B | B | yes | agree | - |
| 16 | `exam-1-q16` | `50cc1b7b0c3f` | C | C | yes | agree | - |
| 17 | `exam-1-q17` | `6fb83d383897` | D | D | yes | agree | - |
| 18 | `exam-1-q18` | `9fd027a49602` | B | B | yes | agree | - |
| 19 | `exam-1-q19` | `bd48a34c04fb` | B | B | yes | agree | - |
| 20 | `exam-1-q20` | `a25f7ebdd8c6` | D | D | yes | agree | - |
| 21 | `exam-1-q21` | `36c8fe3452f8` | B | B | yes | agree | - |
| 22 | `exam-1-q22` | `8622eabfdb81` | C | C | yes | agree | - |
| 23 | `exam-1-q23` | `ad65ad4853ed` | A | A | yes | agree | - |
| 24 | `exam-1-q24` | `aaaf8a2da2d8` | D | D | yes | agree | - |
| 25 | `exam-1-q25` | `66f52e15f1dd` | C | C | yes | agree | - |
| 26 | `exam-1-q26` | `476ea565d993` | D | D | yes | agree | - |
| 27 | `exam-1-q27` | `1b23fa341258` | A | A | yes | agree | - |
| 28 | `exam-1-q28` | `de9c74b69021` | D | D | yes | agree | - |
| 29 | `exam-1-q29` | `179a4725059f` | A | A | yes | agree | - |
| 30 | `exam-1-q30` | `8563512026df` | A | A | yes | agree | - |
| 31 | `exam-1-q31` | `f984d470e77e` | C | C | yes | agree | - |
| 32 | `exam-1-q32` | `2c95c8a0809d` | A | A | yes | agree | - |
| 33 | `exam-1-q33` | `e4c2ea15b7b8` | B | B | yes | agree | - |
| 34 | `exam-1-q34` | `7caa5f12a295` | D | D | yes | agree | - |
| 35 | `exam-1-q35` | `58739cf7ab8a` | C | C | yes | agree | - |
| 36 | `exam-1-q36` | `76c081415c8e` | B | B | yes | agree | - |
| 37 | `exam-1-q37` | `b96226bf0f03` | B | B | yes | agree | - |
| 38 | `exam-1-q38` | `fc283b353f12` | A | A | yes | agree | - |
| 39 | `exam-1-q39` | `0ed6a1060da1` | C | C | yes | agree | - |
| 40 | `exam-1-q40` | `e740c8874445` | C | C | yes | agree | - |
| 41 | `exam-1-q41` | `a8db70bd3ccc` | A | A | yes | agree | - |
| 42 | `exam-1-q42` | `d56edd6e737b` | A | A | yes | agree | - |
| 43 | `exam-1-q43` | `79b553608148` | D | D | yes | agree | - |
| 44 | `exam-1-q44` | `5d5a603bd8fe` | A | A | yes | agree | - |
| 45 | `exam-1-q45` | `2ce8a3c4b882` | B | B | yes | agree | - |
| 46 | `exam-1-q46` | `7fa7cab7231a` | A | A | yes | agree | - |
| 47 | `exam-1-q47` | `4670d2d616fa` | D | D | yes | agree | - |
| 48 | `exam-1-q48` | `6dead270d586` | D | D | yes | agree | - |
| 49 | `exam-1-q49` | `8cb35eeed022` | C | C | yes | agree | - |
| 50 | `exam-1-q50` | `9be1240ed498` | B | B | yes | agree | - |
| 51 | `exam-1-q51` | `da05a3546cd5` | C | C | yes | agree | - |
| 52 | `exam-1-q52` | `037e5c2324fb` | D | D | yes | agree | - |
| 53 | `exam-1-q53` | `e5a29b148eca` | B | B | yes | agree | - |
| 54 | `exam-1-q54` | `25bd69aa4187` | B | B | yes | agree | - |
| 55 | `exam-1-q55` | `3da2314dcfc7` | D | D | yes | agree | - |
| 56 | `exam-1-q56` | `8792e84c14a5` | C | C | yes | agree | - |
| 57 | `exam-1-q57` | `6993874730a0` | A | A | yes | agree | - |
| 58 | `exam-1-q58` | `43ea94e62f41` | C | C | yes | agree | - |
| 59 | `exam-1-q59` | `d58d4acbcebd` | B | B | yes | agree | - |
| 60 | `exam-1-q60` | `45f6e7ac15ba` | C | C | yes | agree | - |
| FRQ | `frq` | `c5866c5c6396` | 14 subparts written | scoring guidelines | yes | flawed | fable-r1-01, fable-r1-02 |

60 of 60 answers equal the key. My reasoning for each is in Appendix A.

### FRQ parts and subparts

Points are mine out of the subpart's points. "Before" is my own expectation for each frozen response, judged against the prompt alone before the guidelines were open; that estimate was made at the freeze but is not written in the frozen file. "After" is the score under the printed guidelines.

| Part | Verb | Skill | LO | Before guidelines | After guidelines | Findings |
|---|---|---|---|---|---|---|
| A(i) | Determine | 3.D | 1.2.B, 4.4.D | 1 / 1 | 1 / 1 | fable-r1-02 |
| A(ii) | Identify | 3.D | 1.2.B, 4.4.D | 1 / 1 | 1 / 1 | fable-r1-02 |
| B(i) | Explain | 2.A | 4.2.D | 1 / 1 | 1 / 1 | - |
| B(ii) | Describe | 2.B | 4.2.C, 4.2.D | 1 / 1 | 1 / 1 | - |
| C(i) | Identify | 2.C | 5.2.D | 1 / 1 | 1 / 1 | - |
| C(ii) | Explain | 2.C | 5.2.D | 1 / 1 | 1 / 1 | - |
| C(iii) | Write | 2.D | 5.2.D | 1 / 1 | 1 / 1 | - |
| D(i) | Determine | 2.C | 4.3.D | 1 / 1 | 1 / 1 | - |
| D(ii) | Describe | 2.D | 4.3.D | 1 / 1 | 1 / 1 | - |
| D(iii) | Explain | 2.C | 4.3.D | 1 / 1 | 1 / 1 | - |
| E(i) | Identify | 3.D | 4.4.A | 1 / 1 | 1 / 1 | fable-r1-01 |
| E(ii) | Describe | 3.D | 4.4.A | 1 / 1 | 1 / 1 | - |
| E(iii) | Determine | 3.B | 5.6.B | 1 / 1 | 1 / 1 | - |
| E(iv) | Explain | 2.A | 4.3.B | 1 / 1 | 1 / 1 | - |

Total 14 / 14 before and 14 / 14 after. My C(iii) command was `chmod 664 release.csv`, which the guidelines list as earning credit beside the model's `chmod o-w release.csv`. My B(ii) limit was a threshold of three failures, which matches the second earn example. The FRQ verdict is `flawed`: the scoring is right for every response I tested, but two defects sit under other criteria.

### Recomputation (P12)

`apcy verify exams/exam-1` reports 22 script-verified and 38 conceptual items. I recomputed all 22 from the printed text during the blind solve, without the hooks:

| Q | Recomputed from the page |
|---|---|
| 4 | Two-part totals by request id: K7 480, R2 490, M4 530, P5 500 against a 512-byte limit, so M4 only |
| 7 | Group triplet is `rw-` on `fares.txt` and `r--` on `shifts.log` |
| 8 | Operator row with the 20-minute duration gives 4 failures |
| 10 | Salt 62 column: Copper 74, Silver 47, Bronze 26, Gold 62; the verifier is 47 |
| 12 | J is faster at both loads; heavy load 8 + 4 = 12 s against 11 s, 1 s late |
| 14 | 8 tablets + 2 computers = 10 licences at $9 = $90, under the $96 pack and $108 for twelve |
| 23 | West wall 3.1 m > 2.3 m reach and sees both doors; east wall 3.6 − 1.5 = 2.1 m is within reach |
| 24 | Staff lounge failed 9 of 9 then 8 of 8; ticket hall kept 50 of 64 and 51 of 66; no scan was run |
| 25 | The emitter floods the wireless link in both directions; the print cable is separate |
| 26 | ev-43 (88%) and ev-46 (84%) were malicious, under 90% and raised no alert |
| 30 | Rows 1 and 4 show the unrecognised device |
| 32 | Only the annex route has no firewall at either end |
| 33 | Rule 1 allows the outbound TCP 443 search; the others fall to rules 3, 4 or the default denial |
| 34 | Inbound TCP to server port 8444 is image delivery alone |
| 35 | Side door open 13 s against a 4 to 7 s range; 16 s and 18 s are within 12 to 18 s at the main door |
| 36 | Encrypt with the reader's public key; only his private key opens it |
| 49 | The display and clock hang off the strip; radio and ticket terminal have their own panels |
| 50 | Rule 3 names 10.51.8.9 as the web server; deny TCP 21 there only |
| 52 | Row 6: `zrist` moved the image; row 2 is `alind` opening it; a digest names no account |
| 53 | The digest warning repeats; the copy goes to the workstation, which the archive-only monitor misses |
| 55 | 2^8 = 256 |
| 57 | Rare edits give low likelihood; a month lost exceeds the one-week threshold, so high severity |

Each of the 38 `kind: none` items needs judgment that no recipe in `docs/drafting/verify-hooks.md` computes. I found none that an existing hook could decide.

`apcy frq check` reports 3 script-verified and 11 judgment-only criteria. Recomputed by hand from the printed sources (rule 6.4):

- **S3 against S4, all ten rows.** Rows 1, 3, 6 and 9 (10.51.6.52, TCP 631) fall to Rule 20, Allow. Row 4 (10.51.6.49, TCP 631) matches Rules 20, 30 and 40 and falls to Rule 20, Allow. Rows 2 and 5 (TCP 443) fall to Rule 40, Block. Rows 7 and 10 (UDP 631) fall to Rule 40, Block. Row 8 (10.51.6.17, TCP 631) falls to Rule 10, Allow. All ten logged verdicts agree.
- **D(iii).** With a deny for port 631, every source, every protocol inserted after Rule 10: the printer's TCP request still stops at Rule 10 and is allowed; its UDP request misses Rule 10 and is denied by the inserted rule in place of Rule 40. Neither verdict changes.
- **C(iii).** `release.csv` is `rw-rw-rw-` (666). Removing write for others gives `rw-rw-r--` (664), which is the S2 row 5 policy. Both commands name only that file.
- **E(ii).** 24 files at 06:43:10, 36 more at 06:43:18, 24 + 36 = 60 = the run in S6 rows 1 and 3; the notice at 06:43:21 is 3 s after the second report.
- **Timeline across sources.** Each desk connection in S4 (rows 1, 3, 6, 9) precedes its first password check in S1 by 1 to 4 s under a new process number (821, 839, 864, 872). S1 lists every password check from 06:31 to 06:42 and shows none for the 06:39:02 connection from 10.51.6.49. The 06:42 listing in S5 shows `release.csv` modified at 06:41, matching the save at 06:41:40 in S6 row 1, and `fares.txt` at 06:20, before its revision at 06:43:06.

## 3. Scores

| Criterion | Score | Findings that lowered it |
|---|---|---|
| 1 Item correctness | 100 | - |
| 2 Framework alignment and calibration | 96 | `fable-r1-01` (−4) |
| 3 Distractor quality and answer spotting | 100 | - |
| 4 Novelty and leakage | 100 | - |
| 5 Whole-exam construction | 100 | - |
| 6 FRQ and scoring guidelines | 96 | `fable-r1-02` (−4) |
| 7 Diversity inside the exam | 100 | - |
| 8 Presentation | 100 | - |
| 9 Other findings | unset | coverage incomplete: `make setup`, `make check` and the ENV-PDF render not run by me |
| Overall | unset | criterion 9 is unset |

Criterion 9 is unset, not zero (P23). I found no defect under it in what I covered. It cannot be 100 on my evidence because C9 requires the README commands run and `make check` passing, and nothing in my permitted inputs shows that result.

### Evidence for each criterion

**C1, 100.** 60 of 60 blind answers equal the key, each with exactly one defensible option. The FRQ response earns 14 of 14, and the alternatives I wrote (numeric `chmod`, a lower lockout threshold, a possession factor) are credited. All 22 computed items pass their hooks and were recomputed by hand. Every stimulus agrees with itself: I rechecked the log arithmetic in the sets for questions 24 to 26 and 51 to 53, the six FRQ sources and their cross-source timeline, and every row the guidelines cite. I found no false statement in any explanation or model response. Gates: `apcy validate` ok; `apcy verify` ok (22 / 38); `apcy frq check` passes.

**C2, 96.** I read the LO and EK text for every item and every FRQ part in `specs/framework/`. For the 60 items the key rests on a tagged EK and the reasoning is the action in the skill letter. No EK used is `named-only`. No answer needs a `not_taught` term; the one option term absent from the index ("guest network", question 19 option A) is a distractor decided by the figure alone. Open points are honoured where they arise: the default action is printed where a rule table needs it ("Unmatched traffic is denied" in the set for questions 32 to 34, "Unlisted traffic is denied" in question 50), S3 states first-match order and ends with an explicit deny-all rule, question 38's stem lists WPS among the protocols to compare, and S5 states that the displayed permissions alone govern access. Log and table grammars match `specs/calibration.yaml` for the kinds used. The AI-support tags (questions 21, 26, 39 and 59, all output review) are true of the items, and hard items need more steps than easy ones on neighbouring LOs. `apcy blueprint conform --complete` ok. One finding: `fable-r1-01`.

**C3, 100.** I tried each option in its stem. Every distractor is plausible and decidably wrong from printed facts. Options are parallel in grammar and kind. Across the form the keyed option is strictly the longest in 7 of 60 items and strictly the shortest in 13 of 60, so length does not cue the key. Twenty items set `judgment: true`; each prints the deciding constraint and its `runner_up` loses where the record says. `option_evidence` lines are true of the printed text. `apcy keys check --complete` ok; `apcy lint style` passes with no warning for exam 1.

**C4, 100.** I compared every fingerprint with `avoid.mcq` and found no four-field match. The FRQ uses a Linux print server with an online tailored-dictionary attack and ransomware, which is not the `avoid.frq` device and attack pair. `apcy dupes` over 385 items and 70 FRQ parts: 0 failing, 0 waived, 0 reported, 0 leak candidates; I read both `dupes.md` and `leaks.md`. I checked each of the five sets with neighbours covered and then together, and searched both sections for give-aways. Pairs read closely: 7 with C(i), 8 with B(i), 33 and 50 with D(i) to D(iii), 54 with E(iv), 1 with E(i), 30 and 59 with A(i), 60 with 53 and E(iii), 24 with 25. None states or points to another answer. All 60 items are `novelty: original`.

**C5, 100.** Directions, counts, timings and weights match `specs/exam-format.md`: 60 questions in 80 minutes at 70%, one question in 50 minutes at 30%. Recounted from the records: units 6 / 10 / 14 / 14 / 16; skill categories 18 / 24 / 18; stimulus mix log 13, config-table 10, message-document 8, command-output 5, figure 4, stem-only 20; difficulty easy 16, medium 29, hard 15, with the first eight items medium and hard items spread 3 / 3 / 5 / 4 by quarter; keys 15 each; five sets at questions 15 to 17, 24 to 26, 32 to 34, 40 to 43 and 51 to 53; estimated time 4,003 s against the 4,400 s limit. The FRQ follows its plan: one device, six sources, parts A to E, 2 / 2 / 3 / 3 / 4, with A(i), D(i), D(iii) and E(iii) each needing two sources read together. The R6 assumptions are labelled as assumptions in `exams/exam-1/README.md`, and R3 in `specs/exam-format.md` and `blueprint-rules.md`. Gates: `apcy blueprint check` ok (5 blueprints); `apcy blueprint conform --complete` ok, with the notice that the batch reading-load mean is not checked for one exam; `apcy keys check --complete` ok; `apcy validate` ok. The reading-load figure (5,956 words) is the tool's count, confirmed by `tools/readme_counts.py --check`; I did not count words by hand.

**C6, 96.** Every scored behaviour is asked for in its printed prompt. Every cited row holds its evidence. The model responses earn every point, and each of the 28 earn and 28 no-earn examples falls on the side its rule gives. The Write command works and leaves the other two files alone. The split and totals match the plan. `apcy frq check` and `apcy frq gate` pass. One finding: `fable-r1-02`.

**C7, 100.** Grouped by LO, task shape, evidence kind, direction, scenario and misconception. The 60 items cover 59 LOs; 4.4.A appears twice (questions 3 and 48) with a different task shape and evidence kind. The FRQ returns to eight LOs that Section I also tests (4.2.C, 4.2.D, 4.3.B, 4.3.D, 4.4.A, 4.4.D, 5.2.D, 5.6.B) and asks a different decision each time. I found no formulaic stem pattern, no interchangeable set and no run of identical work. Key letters do not follow content.

**C8, 100.** I viewed all 65 rendered pages (table in section 5). No clipping, overflow or illegible text. Logs, tables, the four figures and the terminal blocks are readable, row numbers are present, wrapped log lines carry the continuation arrow, and set continuation headers and footers are right for questions 24 to 26 and 32 to 34. Each FRQ subpart has a full ruled page. The answer sheet has 60 rows of four bubbles. The answer key matches `key.csv` and the records. The worksheet's example (37 and 9 give 62.45%) is right. Explanations are student-facing, hold no production note and agree with the records.

**C9, unset.** Covered: `apcy registry check`, `apcy lint safety`, `apcy lint style`, `apcy validate`, `apcy compile exams/exam-1 --check` and `apcy framework check` all pass; `tests/test_exam_readme.py` and `tools/readme_counts.py --check` exit 0; identifiers are fictional, addresses are private or documentation ranges, the content is introductory and defensive, and the wording is original as far as I can judge without outside sources. Not covered: `make setup`, `make check`, `apcy compile exams/exam-1` (the parent ran it) and the ENV-PDF `qualify-pdf.sh` run (I verified its 74 output hashes only). `apcy guard` exits 1 in the frozen archive; see observation 6.

## 4. Findings

### fable-r1-01

- **Criterion:** 2
- **Severity and deduction:** Major, 4
- **Location:** `exams/exam-1/frq.yaml`, part E(i), field `lo`; top-level `assessed_lo`; the same tag in the FRQ plan of `blueprints/exam-1.yaml`.
- **Rule:** C2 requirement 1 (each decision traces to its LO); rule 4.13 read with rule 2.4.
- **Finding:** E(i)'s single earn rule scores naming ransomware and linking the payment demand to unlocking the files. The fact that decides it is EK 4.1.B.2 (ransomware encrypts files and offers a key for payment), under LO 4.1.B, "Recognize malware categories from their effects and behavior". The part lists only 4.4.A. None of 4.4.A's six EKs describes a malware category, so a student holding only the listed LO cannot reach the classification. `assessed_lo` therefore omits 4.1.B. The plan's own fingerprint for the part is `task_shape: classify, concept: ransomware`.
- **Why it matters:** the alignment record understates what the FRQ assesses. Rule 2.7 still holds because the knowledge is inside the index, and nothing a student sees changes. The letter of rule 4.13 is met (4.4.A does hold an assessed action, reading the notice as an endpoint artifact); the gap is the scored classification that sits under no listed LO. That is why the deduction is at the bottom of the band.
- **Verified by opening:** `frq.yaml` E(i) `lo`, earn rule and notes; `assessed_lo`; `specs/framework/unit-4.yaml` 4.1.B.1 to 4.1.B.3 and 4.4.A.1 to 4.4.A.6; `blueprints/exam-1.yaml` E(i); scoring guidelines page 6.
- **Candidate fix:** list 4.1.B beside 4.4.A in E(i) `lo` and in the plan, and add it to `assessed_lo`.
- **Status:** open

### fable-r1-02

- **Criterion:** 6
- **Severity and deduction:** Major, 4
- **Location:** `exams/exam-1/frq.yaml`, parts A(i) and A(ii), earn and no-earn rules; scoring guidelines page 1.
- **Rule:** 4.10 (no error is charged twice).
- **Finding:** Both criteria score the same reading of S2 rows 1 and 2. A(i) earns only for "a list tailored to the account holder" and its no-earn rule names "a common word list". A(ii) earns only for "the confirmed use of the second list" plus "one kind of personal information used to build it". A response that takes the first list as the one used, or that misses the personal basis of the list, loses both points for one error. The notes make the two points independent in procedure (A(ii) is scored even if A(i) misclassifies), and a response can miss A(i) for another reason and still earn A(ii). They do not remove the shared element.
- **Why it matters:** one misreading costs 2 of 14 points, against the rule's own wording.
- **Verified by opening:** `frq.yaml` A(i) and A(ii) earn rules, no-earn rules, examples and notes; scoring guidelines page 1; Section II pages 2, 6 and 7.
- **Candidate fix:** let one subpart carry the choice of list. For example, keep A(i) as written and score A(ii) on the tie alone (the account, the process number and one kind of information from the list the response names), or move the list choice wholly to A(ii) and score A(i) on online testing and the sign-in pattern.
- **Status:** open

### Observations, no deduction

1. The explanations for questions 26 and 44 name option letters and run to two paragraphs; the other 58 do not. No rule forbids it and both are accurate.
2. Question 3 is tagged skill 3.A and is a log trace. It fits 3.A because the student uses a monitoring record to show how the activity began, but it sits close to 3.D.
3. E(iii) asks for a file set, a method, an alert condition and a four-part justification for one point. Every element is in the printed prompt, so rule 4.7 holds. It is the hardest single point to earn.
4. Question 50 and D(ii) both revise a host firewall table under LO 4.3.D. The decisions differ: one flips the action on a rule for a withdrawn service, the other narrows the source of an over-broad allow.
5. Question 44's `review_note` names a finding id from an earlier stage. I read it after the freeze and took nothing from it.
6. `apcy guard` fails in the frozen archive with 79 violations, every one a PDF or PNG under `build/exam-1/pdf/` or `build/review-bundle/exam-1/fable/`. `tools/apcy/guard.py` walks the working tree and does not skip the ignored `build/` directory, so the guard fails wherever a bundle or a render exists under `build/`, and `make check` runs the guard. I did not record this as a finding because I could not run `make check` in its stated context (a tree without those outputs). The parent should confirm the guard result there.

## 5. Coverage

### Read in full

- Section I: all 60 questions, five shared stimuli and four figures, from the booklet and then from the records (`exams/exam-1/items/`, `stimuli/`, `figures/`): metadata, `option_evidence`, `explanation`, tags, `runner_up`, `review_note`.
- Section II: six sources and 14 prompts from the booklet; `frq.yaml` in full; the scoring guidelines in full.
- `exams/exam-1/README.md`, `manifest.yaml`, `layout.yaml`, `page-proof.md`; `blueprints/exam-1.yaml`; `build/exam-1/hashes.json`, `key.csv`, `alignment.csv`.
- `docs/drafting/review-brief.md`, `content-rules.md`, `blueprint-rules.md`, the recipe list of `verify-hooks.md`; `specs/exam-format.md`, `scope-boundaries.md`, `calibration.yaml`, `framework/skills.yaml`, and the framework LO and EK entries for every item and FRQ part; `docs/clean-room/wall-log.md`.

### Rendered pages seen

Images under `out/exam-1/pdf/images`, 150 dpi.

| Document | Pages | Count | Seen |
|---|---|---|---|
| `section-i.pdf` | 1 to 20 | 20 | all |
| `section-ii.pdf` | 1 to 19 | 19 | all |
| `answer-sheet.pdf` | 1 to 1 | 1 | all |
| `answer-key.pdf` | 1 to 2 | 2 | all |
| `explanations.pdf` | 1 to 15 | 15 | all |
| `scoring-guidelines.pdf` | 1 to 7 | 7 | all |
| `score-worksheet.pdf` | 1 to 1 | 1 | all |

65 of 65 pages.

### Commands run and results

All with the archive's Python 3.12 environment, offline, with the temporary directory inside `build/fable-r1/`. Saved output is in `build/fable-r1/gates/`.

| Command | Result |
|---|---|
| `apcy validate exams/exam-1` | ok |
| `apcy verify exams/exam-1` | ok: 22 script-verified, 38 conceptual |
| `apcy frq check exams/exam-1/frq.yaml` | passes: 3 script-verified, 11 judgment-only |
| `apcy frq gate` | passes for all eight FRQ files |
| `apcy blueprint conform --complete exams/exam-1` | ok (notice: reading-load mean not checked for 1 of 5 exams) |
| `apcy keys check --complete exams/exam-1` | ok |
| `apcy blueprint check` | ok (5 blueprints) |
| `apcy lint style` | passed; warnings only for exam 3 question 48 and fixtures |
| `apcy lint safety` | passed |
| `apcy registry check` | passed |
| `apcy compile exams/exam-1 --check` | ok |
| `apcy dupes` (reports written to my folder) | 385 items, 70 FRQ parts; 0 failing, 0 waived, 0 reported, 0 leak candidates |
| `apcy framework check` | ok |
| `apcy guard` | **exit 1**, 79 violations, all under `build/` (observation 6) |
| `python tests/test_exam_readme.py` | exit 0 |
| `python tools/readme_counts.py --check` | exit 0 |
| `ruff check --no-cache .` | no error in repository sources; the only hits were my own scratch scripts, since removed |
| `sha256sum -c SHA256SUMS` in `out/` | 74 OK |

### Not done, and limitations

- **Not run:** `make setup`, `make check`, `pytest` as a whole, `apcy compile exams/exam-1` (without `--check`), `.github/qualify-pdf.sh`, and every `apcy council` command. The parent reserved make, the ledger and the final checks. This is why criterion 9 is unset.
- **Not opened:** `reviews/`, `audits/`, other agents' reports, the live checkout, other archives, the parent's `offline.log`, any outside source.
- **Disclosure 1.** Before the freeze I read the first 150 lines of the parent's `next.json`, though only `verified-scope.json` was named. It lists scope and holds no answer.
- **Disclosure 2.** After the freeze I read about the first 60 lines of `docs/drafting/review-inventory.md` while looking for rule documents. It says to keep it out of blind packets and names two earlier cue pairs for exam 1 (question 60 toward 53, and 24 toward 25). It could not affect the blind solves. I assessed both pairs on the current text myself and found no leak: question 53 prints its own digest premise, question 60's changed digest is visible in its own terminal block, and row 9 of the set stimulus concerns a third zone and does not name the zone or the conclusiveness that question 24 asks for.
- **Calibration** was scored as fit to the profile and the blueprint rules only (P3). I compared nothing with published material.
- **Originality** (rule 5.7) is judged from the repository alone. A clean-room reviewer cannot compare against outside text.
- **Reading load** is the tool's figure.
- Page hashes in `pages.json` are text-layer hashes. I confirmed all 65 against the PDFs and viewed all 65 images, and the image files are covered by the 74-line `SHA256SUMS` check.

### Objections

- I do not clear this exam. Two findings are open and criterion 9 is unset.
- A score for criterion 9 needs `make setup` and `make check` passing at this commit in their stated context, and the guard result of observation 6 explained.

## 6. Ledger entry

Not added to any ledger. The same round is in `build/fable-r1/round.yaml` as a bare mapping.

```yaml
exam: exam-1
rounds:
  - stage: fable
    reviewer_model: claude-fable-5-2
    date: 2026-12-19
    exam_hash: bc36b7d20db785e3a0f52c45dc8beea0ffbc7a55bb6ed1a3570a1c0c63f60e94
    scores:
      "1": 100
      "2": 96
      "3": 100
      "4": 100
      "5": 100
      "6": 96
      "7": 100
      "8": 100
      "9": null
      overall: null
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
      - {id: exam-1-q48, hash: 6dead270d586757382a965f6d2ede7b88d951ef8e7a7257632a7e25ae8d4563a, full_solve: true}
      - {id: exam-1-q49, hash: 8cb35eeed022fc0b100d8c34ab928ff2938ecd04842cfa5518e12465b87c94f0, full_solve: true}
      - {id: exam-1-q50, hash: 9be1240ed4986721c79ef7ea831aea468c5de607690f8593393372de0194e8d7, full_solve: true}
      - {id: exam-1-q51, hash: da05a3546cd539aaa54dd04eb07578ff4d1059a06b25b1742021677d1ebee5c5, full_solve: true}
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
      - {id: fable-r1-01, status: open, item: frq, criterion: "2", summary: "FRQ E(i) scores a malware-category decision that rests on LO 4.1.B (EK 4.1.B.2), but the part lists only 4.4.A and assessed_lo omits 4.1.B"}
      - {id: fable-r1-02, status: open, item: frq, criterion: "6", summary: "FRQ A(i) and A(ii) both score recognising the tailored second list, so one misreading of S2 rows 1-2 is charged twice (rule 4.10)"}
    report: reviews/exam-1/fable-r1.md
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
      - {document: section-i.pdf, page: 16, sha256: ec84f559a350a216b90ae13ca5dfc11a7c4c89fd488b842c088e58d7d86bc4d6}
      - {document: section-i.pdf, page: 17, sha256: 022e2e686114d1a3e39fa99100c425f5ab4c1a1a61bba7b3b21acc23fad6d9a7}
      - {document: section-i.pdf, page: 18, sha256: c7c689ed8941456f053c1d95e0af8dd4a5d559ae9004466672746800bdc07893}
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
      - {document: explanations.pdf, page: 12, sha256: bfed7cbc8eb948e2659fe647df1eae1ff2aac6c0cc108db7029f3ed7e84d31ea}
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

## Appendix A. Frozen blind solves

Reasoning copied from `prekey/solve-table.yaml`, written before any key was open.

| Q | Answer | Reasoning and decisive evidence |
|---|---|---|
| 1 | C | No user was signed in on the receiving devices, and rows 2-3 show the program passing device to device and starting a new process each hop. Self-propagation without user action is a worm. A, B and D each need an operator or staff action the stem rules out. |
| 2 | D | Alert fatigue is desensitisation after many false alarms; the harm is that the one true warning is ignored. A is the opposite behaviour, B is a false positive not fatigue, C is a tuning change not the risk asked. |
| 3 | B | Row 5 helper[401] was started by preview[312] (row 4). Process 312 was started by reader[65] at 08:31:05 (row 2). Row 1 started 310, which only opened a PDF. C and D are later events in the chain, not the start of 312. |
| 4 | C | Sum the two parts per id: K7 380+100=480; R2 120+370=490; M4 210+320=530; P5 300+200=500. Limit 512 inclusive. Only M4 (530) exceeds it. |
| 5 | D | Needs both length/randomness (hard to guess) and uniqueness (one breach does not expose others). A reuses, B is short and guessable, C is derivable once the base leaks. |
| 6 | D | Restoring a readable file from ciphertext is decryption; openssl enc uses -d to decrypt, -e to encrypt; -in/-out name files and are not the operation flag. |
| 7 | A | ipike is not owner of either file, is in group railtech. fares.txt group bits rw- (read+write); shifts.log group bits r-- (read only). So read both, edit fares.txt only. |
| 8 | B | Row with Operator and 20 minutes gives 4 failed sign-ins. 3 is Supervisor/20, 5 Supervisor/10, 6 Operator/10. |
| 9 | A | Joining the two reports on trip code yields named travel histories: disclosure, so confidentiality. Stated high impact and high likelihood give high risk. Nothing is edited (not integrity) and service continues (not availability). D ignores the join. |
| 10 | B | Stored record: salt 62, verifier 47. Read the salt-62 column: Copper 74, Silver 47, Bronze 26, Gold 62. Only Silver equals 47. Copper's 47 is under salt 26 and Bronze's 47 under salt 74, which are the wrong salt; Gold's 62 equals the salt, not the verifier. |
| 11 | D | Neither event alone alerts; the shared session number 38 lets the SIEM correlate the external source address (row 1) with the file request (row 2). A overclaims proof, B and C describe checks the log does not show. |
| 12 | A | Signature matching is the lighter, faster method and anomaly analysis the slower, so by the usual ranking J is signature. Heavy load: scan 8 s then delivery 4 s = 12 s after scan start; due at 11 s, so 1 s late. B forgets delivery (8 vs 11). C and D use trial K, the anomaly method (13+4=17, 6 late). |
| 13 | A | A stateful firewall's session (state) table lets it match each arriving packet to an established connection. B, C and D describe static allow lists, which the note says are a separate list. |
| 14 | C | The detector is licensed per device: 8 tablets + 2 computers = 10 devices. 10 x $9 = $90, cheaper than the $96 pack. Licensing 12 guides costs $108 and is the wrong unit; 8 tablets ($72) leaves the computers uncovered. |
| 15 | B | The threat 'you could lose your paid shifts' is intimidation/fear of loss of income, pushing a rushed release. A is social proof, C reward, D reciprocity/familiarity; none is in the quoted call. |
| 16 | C | 'I am your supervisor ... a direct order' invokes authority. No deadline, peers or friendship is mentioned. |
| 17 | D | The rule needs proof known only to the two people. Only having the other party produce the private phrase unprompted does that. A is defeated by a copied voice, B discloses the phrase, C is public directory data. |
| 18 | B | Searching discarded material put out for collection is dumpster diving. No card, no watching of a screen, no following through a door. |
| 19 | B | Zone X holds the Internet-facing services (public calendar, booking site) kept apart from internal payroll and schedules behind the firewall: a screened subnet (DMZ). D describes zone Y; A and C match nothing drawn. |
| 20 | D | Interception in transit is answered by encrypting the connection; trainees seeing only assigned results is answered by limiting views by assignment. A and C limit edits, not views; B and C do not protect the transmission. |
| 21 | B | The AI rated on confidentiality only. The table shows an integrity/availability exposure: a short shared password lets someone post false times and tours are delayed until corrected, with no reach to other systems. Likelihood is possible but unlikely, so Moderate with 'occasional' is the fit. A calls the delays negligible (contradicts the table), C contradicts 'No access', D contradicts 'unlikely' and names booking operations. Noted before the key: the Moderate level itself is a judgment; the wrong options are excluded by facts rather than by the level alone. |
| 22 | C | Almost every frame carries a new source MAC: that fills the switch's address table (MAC flooding). Spoofing copies one address, ARP and DNS poisoning do not produce thousands of source MACs. |
| 23 | A | Both doors are inside the shaded view only for the west wall and the east wall. Reach is 2.3 m above the surface below: west wall, clear floor, 2.3 < 3.1 m so out of reach; east wall, 1.5 m platform, 1.5+2.3 = 3.8 > 3.6 m so reachable. Center and side beams each miss a door. |
| 24 | D | Jamming blocks every device in range: staff-lounge shows connected=0 with all 9 and all 8 devices failing at 08:10 and 08:15, then full recovery at 08:20. Ticket hall loses only 14 and 15 of 64-66. The log shows the effect, not the cause, and no frequency scan was run, so a scan is needed to confirm. |
| 25 | C | Flooding the zone's wireless frequencies blocks traffic in both directions over the air (tablet reports up, schedules down). The desktop's print jobs use a separate cable and are unaffected. |
| 26 | D | Malicious per staff review: ev-41 (96, alert), ev-43 (88, none), ev-45 (91, alert), ev-46 (84, none). Two confirmed attacks fell below 90% with no alert: ev-43 and ev-46. C counts only one; A ignores misses; B argues the wrong direction. |
| 27 | A | The encrypted stored form is ciphertext; only the key holder (designer) can read the pattern. Having a copy of the file gives the visitor nothing readable. |
| 28 | D | Lockout limits online guesses only; copied hashes are attacked offline, so neither lockout helps. Likelihood is stated equal, so impact ranks them: halting production (dye) outweighs caption edits (swatch). |
| 29 | A | Shared need: read routes -> common role. Guide additionally records attendance: 'add' suffices and gives no view of earlier entries, so it is less than 'edit'. Planner additionally edits routes and has no attendance need. B gives planners attendance, C over-grants edit, D gives guides route editing. |
| 30 | A | Times and counts are normal, so the only anomaly is the device. Pike recognises line-ops and hall-radio only; rows 1 and 4 come from rail-gate: May 12 08:02 (morning) and May 13 14:03 (afternoon). |
| 31 | C | Likelihood low: needs rare expertise even from inside. Impact low: one-second delay to a public preview, no data, no production effect. A and B invent impact, D misstates who can trigger it. |
| 32 | A | A flood that met no traffic limit crossed a route with no firewall at either end: the Annex row (No/No). Main has two, Storage and Office one each. |
| 33 | B | Rule 1 allows Outbound TCP 443 from 10.51.4.8. A is denied by rule 3, C is inbound and denied by rule 4, D is UDP, matches nothing and falls to the default deny. |
| 34 | D | New image delivery is TCP with server (destination) port 8444; the supplier is the source, so the rule is Allow Inbound TCP 8444 from 203.0.113.85. A uses the client port, B the UDP status service, C the wrong direction. |
| 35 | C | Compare each open time with its door's normal range: main 16 s and 18 s lie within 12-18; side 6 s lies within 4-7; side badge 35 at 13 s is about double the side-door range, consistent with a second person following through. |
| 36 | B | For confidentiality the sender encrypts with the recipient's public key; only the recipient's private key decrypts. A and C mismatch the pair; D would let only Inez read it. |
| 37 | B | Knowledge factor: passphrase (remembered; PIN often forgotten). Possession factor: token (badges are much easier to copy). The check must come before results are shown, which rules out D. |
| 38 | A | WEP is insecure; of the supported options WPA3 is the strongest encryption protocol. WPA is weaker, WPS is a setup feature not encryption, hiding the beacon is not encryption. |
| 39 | C | Plan H removes catalog entry from assistants, which blocks their required access to public deeds. Plan G keeps both roles' public access and limits sealed deeds to archivists. The AI's recommendation still needs human testing before deployment, in a copy rather than in production. |
| 40 | C | Inspection: visitors routinely wander in unattended and the deeds lie open (high likelihood); one disclosed deed seriously harms its owner (severe impact). High x severe = high. The login protects the catalog, not the paper; nothing needs to be removed to be read. |
| 41 | A | Proposal has three needs: log badge, place and time; refuse unauthorized badges; keep the scanner physically secured even with the door open. A meets all three. B only alarms, C admits everyone, D loses per-person identity. |
| 42 | A | The aisle was outside the camera's view (not C), the first motion alert came at 10:14, after the 10:12 stop (not B), and the archivist arrived at 10:14 (not D). A person on the spot is the only consistent explanation. |
| 43 | D | A staff session inside the vault allows title searches generally. Reading needs approval for that deed in that session: the sale deed is approved in this session; the gift approval belonged to an earlier session and does not carry over. |
| 44 | A | A small controller built into a machine running specialised instructions is an embedded computer; such devices have little capacity for anti-malware. It holds no rider records and is not handheld. |
| 45 | B | A baseline must be known-clean and represent both operations. P includes 07:50-08:00 (compromised). Q runs 09:30-10:30 but the network is certified clean only from 10:15. R is packing only. S (11:00-12:00) is clean and has both operations. |
| 46 | A | Unchecked copy writes past the buffer's end into adjacent memory, corrupting it so the program crashes and sales stop. Disk, auto-growth and rejection are not what an unchecked fixed buffer does. |
| 47 | D | Four groups, three subnets, so one pair shares a subnet. The desks must exchange files and subnets cannot exchange traffic, so the desks combine; rigs and displays each stay alone (keep traffic local). Login is needed on the desks and the rigs, not the displays. A wrongly logs in the displays; B and C break the file exchange and the rigs' locality. |
| 48 | D | File sharing should be inactive but is Running. The listing shows only that the service is active, not that anyone copied files or connected. Remote support is Stopped, as required. |
| 49 | C | Outlet strip feeds only the route display and the clock. The radio is fed directly from the west panel; the ticket terminal and lamp from the east panel. |
| 50 | B | The server offering both FTP (21) and web (443) is 10.51.8.9. Revoking FTP there means rule 2 (TCP 21 to 10.51.8.9) becomes Deny, leaving FTP to .7 and web to .9. A and D cut FTP to .7; C also cuts web. |
| 51 | C | Condition on shifts where workers could edit: 8 omissions in 10 such shifts, and workers can edit next shift, so likely. With the same checks, rows 5 and 8 show the batch check holds batches until the file is restored: a delay, not spoilage. 8 in 100 uses the wrong base. |
| 52 | D | Row 6: zrist moved swatch.png to archive, which takes the original out of its folder; the file audit log records it. alind only opened it, dtoma's copy leaves the original in place. A move does not change contents, so the digest monitor would not report it. |
| 53 | B | The digest monitor reports every mismatch including repeats and the original still mismatches after an unchanging copy, so the warning repeats. The transfer monitor flags only copies to the archive; the 08:09 copy went to a workstation, so it is missed. |
| 54 | B | Successful removal by antivirus deletes the malicious file so it cannot be run from storage later. It does not patch the entry flaw or cancel downloads; ending a running process is not what 'removal' of a downloaded file reports. |
| 55 | D | 8 binary positions, all combinations allowed including all-zeros and all-ones: 2^8 = 256. |
| 56 | C | Checking field contents before use is input validation: it stops unexpected or crafted input from altering processing. A is authorization, B confidentiality, D auditing. |
| 57 | A | Overall risk (Moderate) is already entered. Missing are likelihood and severity. Rare -> low likelihood; a month-long halt exceeds a week -> high severity. B and D repeat the overall rating; C understates severity. |
| 58 | C | Required: passenger reads+exports, payment exports+edits. Covered now: passenger reads, payment exports (passenger edits and payment reads are extra). Gaps: passenger exports and payment edits, exactly two monitors. |
| 59 | B | 203.0.113.83 (rows 1,3,5,7,9) failed once each on five different accounts: the spraying pattern. 203.0.113.90 (even rows) failed five times on the single account zrist: repeated guessing at one account, not spraying. Six accounts in total = five sprayed plus zrist. So narrowing the spraying alert to .83 is supported. A swaps the sources; C's count is true but is not the spraying criterion; D is false for .90 and passwords are not shown. |
| 60 | C | The report hashes contents, so a rename leaves the digest unchanged: weave.csv equals the release.csv baseline (3ac9...63be), as expected. swatch.png's digest differs (b183... vs 613f...), so its contents changed. |

## Appendix B. Frozen blind FRQ response

Copied from `prekey/frq-response.md`, written before the scoring guidelines were open.

> # Exam 1, Section II: blind response (Fable round 1)
>
> Written from the unsealed `section-ii.pdf` only, before the scoring guidelines or any other answer-bearing file was opened. Fourteen subparts.
>
> ## A(i) Determine
>
> The repeated failures are an online dictionary attack that uses a personalised word list aimed at one account.
>
> - How the guesses were chosen: S2 row 2 confirms the desk program submitted entries from the second recovered list, and S2 row 1 says that list held combinations drawn from family names and anniversaries specific to Inez Pike. The guesses were therefore picked from a prepared list built from personal information about the target. They were not every possible combination (not brute force) and not one password tried across many accounts (not spraying).
> - Online or offline: online. Each guess was submitted to the live release service on press-elm and checked by it; S1 logs each one as a password check. Nothing shows a copied set of password hashes being tested away from the server.
> - Sign-in pattern: S1 rows 6 to 10 show five `Failed password for ipike` entries from 10.51.6.52 on the single connection `release[864]`, two seconds apart from 06:40:01 to 06:40:09, with no accepted password, and row 11 closes the connection without a session.
>
> ## A(ii) Identify
>
> The second list, the one with combinations drawn from family names and anniversaries specific to Inez Pike. The account is `ipike` and the process number is 864 (`release[864]`, S1 rows 6 to 11); S2 row 2 says investigators matched the desk program's submissions to that account and to the times recorded by `release[864]`. One example of the information used to build the list: a family name (an anniversary date is another).
>
> ## B(i) Explain
>
> Today the service sets no limit, so a rapid series can go on indefinitely; at the S1 rate of one guess every two seconds that is about 30 passwords a minute. Under the proposal, the fourth failed check on the account inside 60 seconds locks that account for 5 minutes, so a sustained rapid series gets four guesses and is then refused for five minutes. That caps the attacker at four passwords per lockout cycle (about four every five minutes) in place of an unlimited number. Because failures are counted on the account across all connections, opening a new connection does not reset the count.
>
> ## B(ii) Describe
>
> 1. Interrupt the burst earlier: lower the threshold so the account locks immediately after its third failed check within 60 seconds (keeping the 5-minute lock and the count across connections). In S1 the failures are at 06:40:01, 06:40:03, 06:40:05, 06:40:07 and 06:40:09. The proposal as written locks after the fourth failure at 06:40:07 and so refuses only the retry at 06:40:09. With a threshold of three, the lock starts after the failure at 06:40:05, so the retry at 06:40:07 (the fourth attempt) is refused too, one retry earlier.
> 2. Add a second factor of a different kind: keep the password (something the employee knows) and also require something the employee has, such as a one-time code from a hardware token or authenticator app issued to that employee, before access is granted. A fingerprint (something the employee is) would also be a different kind of factor. A second password or a PIN would not, since it is the same kind.
>
> ## C(i) Identify
>
> `release.csv`. Its mode is `-rw-rw-rw-`. The edit by someone who is neither owner `spoolsrv` nor in group `elmops` is allowed by the `w` in the last three characters, the "other" (world) triplet `rw-`. The other two files give others `r--` (`fares.txt`) and `---` (`shifts.log`).
>
> ## C(ii) Explain
>
> S2 row 5 lets every local user read the order file, lets its owner and group edit it, lets no one else edit it and lets no one execute it: `rw-rw-r--`. Bringing `release.csv` into line means removing write permission from "other". After that, a local user outside `spoolsrv` and `elmops` can still read the order but cannot alter it, so only the owner and group can decide the order in which the printer collects jobs. That protects the integrity of the print order. Example of a change possible now and prevented by the policy: any local account that is not in `elmops` could open `release.csv` and swap, delete or add job numbers, so the printer would collect tickets in the wrong order or skip jobs in the next run.
>
> ## C(iii) Write
>
> ```
> chmod 664 release.csv
> ```
>
> (`chmod o-w release.csv` has the same effect here.) Owner and group keep read and write, others keep read only, nobody has execute, and no other file is named.
>
> ## D(i) Determine
>
> Yes, the logged decision agrees with S3 as written. The 06:39:02 request is inbound TCP to port 631 on 10.51.6.10 from 10.51.6.49, and it was logged as ALLOW.
>
> - Rule 10: no match (source must be 10.51.6.17).
> - Rule 20: match (source ALL, inbound TCP 631), action Allow.
> - Rule 30: match (source 10.51.6.49, inbound TCP 631), action Deny.
> - Rule 40: match (ALL), action Deny.
>
> The table is read top to bottom and the first matching rule decides, so Rule 20 decides before Rule 30 is reached and the verdict the firewall should give is Allow. The firewall followed its table; the table itself is the problem, because Rule 30 is shadowed by Rule 20 and can never take effect.
>
> ## D(ii) Describe
>
> Policy (S2 row 6): only the printer 10.51.6.17 and the dispatch desk 10.51.6.52 may reach TCP 631; every other source, port and protocol inbound stays closed.
>
> Revised table, top to bottom:
>
> 1. Rule 10, unchanged: Allow, source 10.51.6.17, destination 10.51.6.10, Inbound, port 631, TCP.
> 2. Rule 20, changed: Allow, source 10.51.6.52 (in place of ALL), destination 10.51.6.10, Inbound, port 631, TCP.
> 3. Rule 30: delete it (it is now redundant; leaving it below the two allows would also be harmless).
> 4. Rule 40, unchanged and last: Deny, ALL sources, destination 10.51.6.10, Inbound, ALL ports, ALL protocols.
>
> The two specific allows must sit above the general deny. Handling: TCP 631 from the printer matches Rule 10 and is allowed; TCP 631 from the desk matches the new Rule 20 and is allowed; TCP 631 from 10.51.6.49 or any other source no longer matches an allow and falls to Rule 40, denied; TCP 443 and UDP 631 from any source match only Rule 40 and are denied.
>
> ## D(iii) Explain
>
> The printer is 10.51.6.17. S4 holds two requests from it: row 7 at 06:41:08, UDP port 631, BLOCK, and row 8 at 06:41:12, TCP port 631, ALLOW. The test table is Rule 10, then the new rule (Deny, source ALL, Inbound, port 631, protocol ALL), then Rules 20, 30 and 40.
>
> - TCP 631 request (06:41:12): Rule 10 matches first and allows it. The new rule sits below Rule 10 and is never reached. The verdict stays ALLOW.
> - UDP 631 request (06:41:08): Rule 10 does not match because its protocol is TCP. The new rule is the first match and denies it. In the original table Rules 10, 20 and 30 are all TCP, so Rule 40 denied it. The deciding rule changes from Rule 40 to the new rule, but the verdict stays BLOCK.
>
> Neither recorded verdict changes.
>
> ## E(i) Identify
>
> Ransomware. S6 rows 5 and 7 report the waiting ticket files being encrypted, and the deciding detail is in the new notice at 06:43:21 (row 8): it demands payment for the key to unlock the ticket files.
>
> ## E(ii) Describe
>
> - 06:43:00 (row 3): all 60 approved ticket jobs are readable and waiting.
> - 06:43:10 (row 5): 24 waiting ticket files are found encrypted; 36 are still readable.
> - 06:43:18 (row 7): another 36 are encrypted, making 60 of 60; no waiting job remains readable.
> - The new notice appeared at 06:43:21 (row 8), 3 seconds after the last of those reports at 06:43:18.
>
> ## E(iii) Determine
>
> Monitor the ticket jobs first, with the local check that compares each file with the protected copy saved at approval. Alert condition: raise an alert whenever a waiting ticket job differs in any way from its approved copy before collection.
>
> Justification:
>
> - Incident: the attack in S6 hit the ticket files (24, then 36 more, all 60 unreadable) and put the run on hold, while the fare notice was revised and previewed normally at 06:43:06 and 06:43:14.
> - Sensitivity and operational value: ticket jobs are Restricted, hold passenger names and travel details, and one damaged job invalidates the whole run and delays distribution until staff check and reissue the tickets. Fare notices are Public and can be replaced in minutes from a published copy without interrupting a run.
> - Fit of the tool: a ticket job must stay fixed after approval, so any difference from the approved copy is a true alarm. The tool that reports only who opens a file would not show that contents changed. Fare notices are revised during the shift, so they are the weaker first target.
> - Cost: one local check costs 2 hours a week, inside the 3 hours available, leaving 1 hour. Two local checks would cost 4 hours and the managed service 6 hours, both over 3.
>
> ## E(iv) Explain
>
> The pending action is quarantine. The scanner would move `seal.bin` into an isolated, restricted holding area on press-elm where it cannot be opened, run or reached by other programs and users. Held there, the flagged file cannot execute again, encrypt more files or be copied onward, so further harm is limited. It is not deleted: the file stays on the server, so staff can examine it as evidence or restore it if the match proves to be a false alarm.
