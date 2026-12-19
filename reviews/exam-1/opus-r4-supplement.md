# Exam 1 · supplemental evidence for the Opus round-four review

This file goes beside the Opus round-four report. It is separate evidence from a different session. It was not written by the round-four reviewer and is not part of that report. It is not a new blind solve, a new round or a ledger entry. Every solve on record stays frozen at its current hash.

An audit found that the round-four documentation was too narrow for review-brief P22 (whole-exam coverage), P31 (changed items, leakage pairs and batch cells) and P32 (whole-exam re-score of criteria 5, 7 and 9). This supplement covers those three clauses.

## 1. Header

| Field | Value |
|---|---|
| Exam | `exam-1` |
| Stage context | Opus round four, supplemental coverage only |
| Session model | `claude-opus-5-5`, an independent session separate from the round-four reviewer |
| Date | 2026-12-19 |
| `exam_hash` | `a282153edfa8b46dd639c342fa850977d41bea3f59fb25bdd027e6a18dfc373d` |
| `frq_hash` | `c4cf7bdc6b882497a8674d372c35067aca6f9c85ebc343302b20ed7c88b2809c` |
| `manifest_hash` | `2ecb5061eed7458fdf9e58bece2204136028d5c2815ce51bac626ecf3a8449c7` |
| Source commit (frozen archive) | `0d718669ee268aa4ea400fb1e47a59c55c0f94f1` |
| Review brief `docs/drafting/review-brief.md` | sha256 `ddc09a4708754c76dd16d561d0c0ddb4e84121534f96fc376837e4b983eddd27` |
| PDF inventory | sha256 `cd65d923675d1a999963ed95ec301a1f5e0236390f6807551982afd0c0b69e2b` |
| `council next` scope at this hash | `changed`, items `[frq]`, criteria 1–9 and overall, criterion 8 limited to `section-ii.pdf` page 2, unresolved `opus-r3-01` |
| Scope of this supplement | Whole-exam re-score of C5, C7 and C9 (P32). Whole-exam reading coverage (P22). Leakage pairs and cross-form cells touched by Q48, Q51 and the FRQ (P31). |
| Not in scope | C1, C2, C3, C4, C6, C8 and Overall. The `opus-r3-01` ruling (C2). |

## 2. Room and inputs

ROOM-CLEAN held throughout. I used only these inputs:

- the frozen archive at the commit above;
- `../out` (rendered PDFs, page images, `SHA256SUMS`, `render-check.json`, `pages.json`);
- `../verified-scope.json`, `../build-evidence.json` and `../offline.log`.

All writes went to `src/build/opus-r4-supplement/`, with `TMPDIR` set there.

**What I did not open.** I did not open any other review report in `reviews/` (Astra, Fable or Opus rounds 1–3), `reviews/exam-1/ledger.yaml`, `reviews/exam-1/finding-classes.md`, any `audits/` folder or any file in `build/opus-r4/`. That includes the round-four report, blind response, solve table, tentative scores, `round.yaml`, freeze files and that folder's text extractions. I made my own extractions from the PDFs. I also did not use a live checkout, GitHub, an external source, the course description, reference screenshots, any clone code or a delegate.

**One disclosure.** `apcy council status` prints a ledger summary as part of its normal output. From it I saw the stage satisfaction flags, an Opus C2 value of 96, the open id `opus-r3-01`, two Fable finding ids, and that Fable has C9 unset. I opened no report behind those values, and none of them informs a judgment below. `apcy council check` also read the ledger, but only as tool input.

**Input integrity.** I took sha256 manifests of every file under `src` (excluding this folder and `.venv`), every file under `out`, and the three parent JSON and log inputs. I took them before any command ran and again at the end. All three manifests are byte-identical (`tmp/*-before.txt` and `tmp/*-after.txt`). `out/SHA256SUMS` verifies. The bundle booklets are byte-identical to `out/exam-1/pdf`. The four compiled artifacts (`hashes.json`, `key.csv`, `alignment.csv`, `package.json`) are byte-identical to `src/build/exam-1`. To keep the original tree untouched, I ran the gates on a private copy at `work/`, which I deleted afterwards.

## 3. Reading order

| Step | What | Evidence |
|---|---|---|
| 1 | Read the blind `section-i.pdf` (20 pages, Q1–Q60, every option). I viewed the figure pages as images: Q19 on p6, Q23 on p7, Q47 on p16, Q49 on p17. | `reading-answers-section-i.txt`, saved 2026-12-19T10:26:11Z, sha256 `738bab3e…4354` |
| 2 | Read the blind `section-ii.pdf` (19 pages: S1–S6 on pp1–5, prompts A(i)–E(iv) on pp6–19). I wrote a response to every part. | `reading-answers-section-ii.txt`, saved 2026-12-19T10:26:37Z, sha256 `832a5dff…c641` |
| 3 | Only then opened the sealed documents: `answer-key.pdf` (2 pp), `explanations.pdf` (15 pp), `scoring-guidelines.pdf` (7 pp), `score-worksheet.pdf` (1 p), plus `answer-sheet.pdf` (1 p). | text extractions in this folder |
| 4 | Read records: `items/q01–q60.yaml`, `stimuli/exam-1-s01–s05.yaml`, `frq.yaml`, `manifest.yaml`, both READMEs, `content-rules.md`, `blueprint-rules.md`, `exam-format.md` and `registry/scenarios.yaml`. | `gates/c5c7-recount.txt` |
| 5 | Cross-form reading: every Exam 2–5 MCQ and FRQ part on an LO touched by Q48, Q51 or the FRQ, and all five `frq.yaml` records in full. | `gates/cells-part1.txt`, `gates/cells-part2.txt`, `gates/frq-records.txt` |

These reading answers are evidence of coverage. They are not a solve table, and nothing here changes a frozen solve.

## 4. Whole-exam reading coverage (P22)

### 4.1 Section I: every item read; my booklet answer and the key

All 60 of my booklet answers match the key. I checked this by script against `out/exam-1/pdf/key.csv`, and the 60 answer-key rows match key.csv too.

| Q | Ans | Key | Decisive evidence I used | Q | Ans | Key | Decisive evidence I used |
|---|---|---|---|---|---|---|---|
| 1 | C | C | propagated device to device, nobody signed in (worm) | 31 | C | C | rare expertise and a 1 s public delay: low |
| 2 | D | D | fatigue leads staff to dismiss the real alert | 32 | A | A | annex has no firewall at either end |
| 3 | B | B | helper 401 ← preview 312 ← reader at 08:31:05 | 33 | B | B | rule 1 allows outbound TCP 443 |
| 4 | C | C | M4 = 210 + 320 = 530 > 512 (others 480, 490, 500) | 34 | D | D | new image delivery is inbound TCP to server port 8444 |
| 5 | D | D | a separate long random phrase per service | 35 | C | C | side door 13 s against a 4–7 s norm |
| 6 | D | D | `-d` decrypts | 36 | B | B | recipient's public key and private key |
| 7 | A | A | group `rw-` on fares.txt, `r--` on shifts.log | 37 | B | B | passphrase plus token, checked before showing results |
| 8 | B | B | operator, 20 min → 4 | 38 | A | A | strongest supported protocol, WPA3 |
| 9 | A | A | combined reports reveal named trips | 39 | C | C | plan G keeps catalog entry for both roles; test it in a copy first |
| 10 | B | B | salt 62 column: Silver = 47 = verifier | 40 | C | C | routine unattended access to open deeds |
| 11 | D | D | session 38 links origin and request | 41 | A | A | reader logs and refuses badges; locked cabinet |
| 12 | A | A | J (signature) heavy 8 + 4 = 12 > 11 | 42 | A | A | camera blind; first motion alert at 10:14, after the stop |
| 13 | A | A | state table maps packets to open sessions | 43 | D | D | current session: search and sale scan only |
| 14 | C | C | 10 × $9 = $90 < $96 | 44 | A | A | embedded; limited capacity to detect malware |
| 15 | B | B | fear of losing income | 45 | B | B | S lies wholly in the clean period and has both operations |
| 16 | C | C | claimed supervisor's order | 46 | A | A | overwrite adjacent memory, then crash |
| 17 | D | D | speaker supplies the phrase unprompted | 47 | D | D | desks together; rigs and displays alone |
| 18 | B | B | discarded sheet (dumpster diving) | 48 | D | D | file sharing running though it must be inactive |
| 19 | B | B | public services in a separate zone: screened subnet | 49 | C | C | strip feeds route display and clock |
| 20 | D | D | encrypt in transit; limit views | 50 | B | B | .9 is the web host; deny its port 21 only |
| 21 | B | B | weak check and disruption: moderate | 51 | C | C | 8 of 10 shifts with access; batches held, not spoiled |
| 22 | C | C | 1,987 source MACs from one host | 52 | D | D | log row 6: zrist moved the file to the archive |
| 23 | A | A | west 3.1 m covers both dots; east 3.6 − 1.5 = 2.1 m is reachable | 53 | B | B | mismatch repeats; workstation copy not flagged |
| 24 | D | D | lounge 9/9 and 8/8 failed; no scan was run | 54 | B | B | removal deletes the stored file |
| 25 | C | C | jamming hits both wireless directions; cable is unaffected | 55 | D | D | 2^8 = 256 |
| 26 | D | D | ev-43 at 88% and ev-46 at 84%, both malicious, no alert | 56 | C | C | input validation |
| 27 | A | A | ciphertext; only the key holder can read it | 57 | A | A | rare → low; a month > a week → high |
| 28 | D | D | offline trials bypass lockouts; halt costs more | 58 | C | C | passenger exports and payment edits |
| 29 | A | A | common role reads routes; guides add; planners edit | 59 | B | B | .83 tries a new account each time |
| 30 | A | A | rail-gate is not recognized: May 12 a.m. and May 13 p.m. | 60 | C | C | a rename keeps the content digest; swatch digest changed |

I also read every option line in `explanations.pdf` for Q1–Q60. I found no explanation that contradicts the printed stem or stimulus.

**Coverage by item range:** Q1–Q14 standalone; set s01 Q15–Q17; Q18–Q23; set s02 Q24–Q26; Q27–Q31; set s03 Q32–Q34; Q35–Q39; set s04 Q40–Q43; Q44–Q50; set s05 Q51–Q53; Q54–Q60. Every shared stimulus (s01–s05) was read once in the booklet and once in its record.

### 4.2 Section II: every source and part read; my response against the guidelines

| Part | My booklet response, in short | Points under the guidelines |
|---|---|---|
| A(i) | Online. S2 row 2 says the program submitted entries to the service; S1 rows 6–10 show five failures for ipike on release[864] | 1/1 |
| A(ii) | Second list (family names and anniversaries); ipike; process 864 | 1/1 |
| B(i) | Lock on the 4th failure for 5 min caps the testing rate; the 06:40:09 try is refused | 1/1 |
| B(ii) | Lock on the 3rd failure (06:40:05) so the 06:40:07 retry is refused; add a possession factor | 1/1 (matches an Earns example) |
| C(i) | release.csv, the `w` in the others triad | 1/1 |
| C(ii) | Outsiders keep read access but can no longer reorder or delete job numbers | 1/1 |
| C(iii) | `chmod o-w release.csv` | 1/1 |
| D(i) | Rules 20, 30 and 40 match; 20 is first and allows; the log agrees | 1/1 |
| D(ii) | Allow .17 and .52 on TCP 631, then deny everything else; remove the ALL-source allow | 1/1 |
| D(iii) | TCP: rule 10 first, still allowed. UDP: misses rule 10, the new rule denies it. No change. | 1/1 |
| E(i) | Ransomware: the notice demands payment for the key | 1/1 |
| E(ii) | 24 at 06:43:10, 36 more at 06:43:18, notice 3 s later | 1/1 |
| E(iii) | Ticket jobs; local comparison with the approved copy; alert on any mismatch; 2 h ≤ 3 h | 1/1 |
| E(iv) | Quarantine isolates seal.bin so it cannot run, while keeping it | 1/1 |

I recomputed the FRQ timeline and rule results by hand. S1 and S4 times interleave consistently: every ALLOW from .52 precedes its release process by 4 s. The .49 ALLOW at 06:39:02 has no password check in S1, which agrees with "every password check" and with S2's "no link established". The chmod result is 666 − 002 = 664. The worksheet example checks out: 37 × 70/60 + 9 × 30/14 = 43.167 + 19.286 = 62.45%.

### 4.3 Documents and pages

| Document | Pages | How read |
|---|---|---|
| section-i.pdf | 1–20 | full text; images of pp6, 7, 16 and 17 for the figures |
| section-ii.pdf | 1–19 | full text |
| answer-sheet.pdf | 1 | full text (60 rows, A–D) |
| answer-key.pdf | 1–2 | full text (key, skill, LO, topic and difficulty for each Q) |
| explanations.pdf | 1–15 | full text |
| scoring-guidelines.pdf | 1–7 | full text; image of p4 to confirm that merged labels in the text extraction are not on the page |
| score-worksheet.pdf | 1 | full text |

This is reading coverage for C5, C7 and C9. It is not the page-by-page visual inspection that C8 requires. C8 is not scored here.

## 5. Criterion 5 · Whole-exam construction (P32)

**Score: 100. Findings: none.**

| Check | Rule | Recounted from records | Result |
|---|---|---|---|
| Counts and timing | exam-format facts | 60 MCQs, 80 min, 70%; 1 FRQ, 50 min, 30%; 10-min break in manifest and README | match |
| Units | blueprint-rules | 6 / 10 / 14 / 14 / 16 | on target |
| Topics | each ≥1 and ≤5 | all 24 topics present; maximum 5 (3.5, 4.4, 5.6) | pass |
| LO use | ≤2 per exam | only 4.4.A repeats (Q3, Q48) | pass |
| Skill categories | 15–24 each | 18 / 24 / 18 | pass |
| Skill letters | ≥15% of their category | 1.C = 3 of 18, 2.D = 5 of 24, 3.B = 4 and 3.C = 4 of 18 | pass |
| AI support | 3–6, stimulus-backed | Q21, Q26, Q39, Q59 (all have stimuli) | pass |
| Sets | 5 sets of 3–4; 15–18 items; between Q15 and Q55 | s01 15–17, s02 24–26, s03 32–34, s04 40–43, s05 51–53 = 16 | pass |
| Stimulus mix | ±2 of 13/10/8/5/4/20 | log 13, table 10, excerpt 8, terminal 5, figure 4, stem-only 20 | exact |
| Keys | 15 each; runs; periodicity; sets | 15/15/15/15; longest run 2; no period-2 to period-6 pattern; no set with a single letter | pass |
| Difficulty | about 15/30/15; first 8 E or M; 3–5 H per quarter | 16 / 29 / 15; first 8 all M; H per quarter 3, 3, 5, 4 | pass |
| Time | ≤4,400 s | `est_seconds` sum 4,003 (66.7 min of 80) | pass; realistic for my reading pace |
| Reading load | 5,500–7,000 words | my independent count 5,956, matching the README | pass |
| Key grid | answer sheet, key, package | answer sheet has 60 A–D rows; answer-key.pdf = key.csv = compiled key | reconciled |
| FRQ against plan | 4.1, 4.4, 4.6 | device, source kinds and order (log, table, table, log, table, log), verbs, skills, LOs and split 2/2/3/3/4 match `frq-matrix.yaml`; A(i), D(iii) and E(iii) need two or more sources | pass |
| Assumptions written as assumptions | 2.12, R3, R6 | both READMEs say "project assumptions" (R6) and "Timing estimates have not been validated"; the worksheet says "No official cut scores" | pass |
| Gates | P22, C5 | `blueprint check` ok (5), `blueprint conform --complete` ok, `keys check --complete` ok, `validate` ok, `compile --check` ok (6.9) | all exit 0 |

## 6. Criterion 7 · Diversity inside the exam (P32)

**Score: 100. Findings: none.** I recorded four observations (O1–O4) without a deduction. The reasons are given with each.

**Grouping read** (`gates/c5c7-recount.txt`):

- **Task shapes:** apply-rule 8, explain 7, evaluate 7, choose 7, trace 5, classify 5, compare 4, document 4, infer 4, locate 4, predict 4, calculate 1.
- **Evidence kinds:** 12 kinds; scenario-fact 20, log-line 10.
- **Directions:** forward 27, remedy 17, consequence 12, inverse 4.
- **Misconception tags:** none repeats.
- **Scenarios:** spread across the six registry organizations.

**Same-LO pairs within the exam, including the FRQ parts (rule 1.3).** Every pair asks for a different decision:

| LO | Pair | Decision A | Decision B |
|---|---|---|---|
| 4.4.A | Q3 · Q48 · E(i) · E(ii) | Q3: trace a process's ancestor by PID | Q48: find the prohibited running service and say what a state display can and cannot show. E(i): classify from the notice. E(ii): stage-by-stage count. |
| 4.1.B | Q1 · E(i) | worm, from unattended propagation | ransomware, from a payment-for-key demand |
| 4.4.D | Q59 · A(i) · A(ii) | spraying source, to scope an alert | online vs offline testing; which list, account and process |
| 4.2.D | Q8 · B(i) · B(ii) | read the threshold from a table | lockout's effect on guess rate; an earlier limit plus a factor |
| 4.2.C | Q37 · B(ii) | choose a factor pair under recall and copying constraints | add a factor of another category |
| 5.2.D | Q7 · C(i) · C(ii) · C(iii) | group read/write | find the others-write bit; effect of the policy; command |
| 4.3.D | Q50 · D(i) · D(ii) · D(iii) | withdraw one allow by destination and port | first match among several matches; bound a broad allow; effect of an inserted rule |
| 5.6.B | Q58 · E(iii) | fill monitoring gaps across data classes | prioritize a file set, pick a method, check the budget |
| 4.3.B | Q54 · E(iv) | what removal does | what quarantine does while the file is kept |

**Key letters against content:** the crossed two-by-two items have keys A, D, A, B, D, C, D, B, C (Q12, Q24, Q27, Q36, Q48, Q51, Q52, Q53, Q60). The fixed-order numeric items are keyed by value. The longest option is uniquely the key on only 7 of 60 items (below chance). I found no content pattern.

**Observations (no deduction):**

- **O1. Crossed two-by-two option design is concentrated late in the form.** It appears on Q12, Q24, Q27, Q36, Q48, Q51, Q52, Q53 and Q60. All three questions of set s05 (Q51–Q53) use it. With Q48 and Q60, that is 5 of the last 13 items. *No deduction:* each item's decision differs, the options stay decidable, and rule 3.3 favours parallel options. No numbered rule limits the format. The orchestrator may want to spread it out in a later revision.
- **O2. Seven items share a likelihood-and-impact rating frame.** They are Q9, Q21, Q28, Q31, Q40, Q51 and Q57. The four 1.D items (Q21, Q31, Q40, Q57) all use the task shape `document`, and Q21 and Q31 share the option grammar "Level risk. Reason." *No deduction:* skills 1.C and 1.D define this action, and the deciding drivers differ in every item: a weak check with disruption, rare expertise, routine access with severe harm, a missing register component, an aggregation, an offline lockout gap, a base rate.
- **O3. Four items flag the record that deviates from a printed norm.** They are Q4 (URL length), Q30 (unrecognized device), Q35 (door dwell) and Q48 (service allowlist), on four different LOs and spread across the form. *No deduction:* the decisions and evidence differ, and there is no run.
- **O4. The same people and files recur across organizations.** ipike/Inez Pike appears at Elmloop (Q7, Q30, Q59, FRQ), Brightquay (s05 row 3) and in the lab note of Q36. famari appears at Elmloop and in Cloudspur's Q10. `seal.bin` is an encrypted archive file in Q6 but malware in FRQ S6, and `release.csv` is a Brightquay file in Q60 but the print order in FRQ S5. *No deduction:* `registry/scenarios.yaml` gives each exam a shared pool, not a pool per organization, so this is by design, and none of it gives away an answer (see §8).

## 7. Criterion 9 · Other findings (P32)

**Score: unset.** I found no C9 defect in what I covered, but coverage of C9.1 is incomplete (see the last rows of the table). Under P23 the score stays unset rather than at 100.

| Requirement | What I ran or read | Result |
|---|---|---|
| `make check` (lint, test, gates) | `ruff check`; `pytest` (whole suite); `python -m apcy.gates` (all 22 registered gates) from the frozen venv, offline, on the private copy | ruff passes; 4,425 passed, 24 skipped, 0 failed; gates exit 0 |
| `make setup` (`uv sync --locked`) | not rerun: uv would need the network. I used the frozen `.venv`. `build-evidence.json` records `make setup && make check` passing at this commit with the same counts. | relied on frozen evidence |
| `apcy guard` | passes on a clean copy. On the archive as shipped, guard reports the PDFs and PNGs in `build/exam-1/pdf` and `build/review-bundle`, which is expected because the README says the guard "rejects PDFs even in ignored folders". | pass (repository files) |
| `registry check`, `lint safety`, `lint style`, `validate`, `verify` | run | all exit 0. `verify`: 22 script-verified, 38 conceptual. |
| `compile` and `compile --check` | run, output to this folder | identical to `src/build/exam-1` |
| exam README block | `validate`, `verify`, `blueprint conform --complete`, `keys check --complete`, `compile`, `compile --check`, `tests/test_exam_readme.py` | all pass |
| exam README ENV-PDF block | not reproducible on this host. Frozen `offline.log` and `render-check.json` show 0 failures; `out/SHA256SUMS` verifies. | relied on frozen evidence |
| Advertised counts | `tools/readme_counts.py --check` exits 0. Recounted: 5 exams × 60 = 300 MCQs, 5 FRQs, 1 manifest, empty `released.yaml`. Exam README: 60 Q, 16 in 5 sets, 5,956 words, 4,003 s, every count table. | all match |
| Safe identifiers (5.4, 5.5) | addresses 10.51.x and 203.0.113.83/.84/.85/.90 (inside 203.0.113.80/28); every name in the exam-1 registry | pass |
| Defensive and introductory (5.6) | Q4, Q46 and the FRQ show inert evidence only; no payloads or working exploit steps | pass |
| Student-facing text (6.8) | read all of Section I, Section II, explanations and guidelines; found no production notes or keys in the booklets | pass |
| Package separation | the booklets hold no answers; answers appear only in the sealed documents | pass |
| `calibration_anchor` (6.7) | 58 `none`, plus `formats.auth_log` and `formats.system_log` (identifiers, not quoted text) | pass |
| Originality (5.7) | judged on wording only; ROOM-CLEAN forbids comparing with outside material | no concern seen; comparison not possible |
| **README "Compile and render the pilot"** | the compile steps pass. `apcy render` and `render --check` fail on this host because the local LuaLaTeX lacks `lmroman10` font metrics (`gates/readme-print.log`). That is a host toolchain gap, not a repository defect. | **not reproduced here** |
| **README "Rehearse a fixture release"** and `tools/verify_readme_commands.py` | need fixture proofs from the PDF toolchain; not run here, and absent from the frozen evidence | **not run: coverage gap** |

Once the fixture release rehearsal and the render block have run in their stated contexts, C9 can be scored. On my coverage I would expect 100, since I recorded no C9 finding.

## 8. Leakage pairs touched by Q48, Q51 and the FRQ (P31, within the exam)

Section I is closed before Section II starts, so an FRQ cannot leak into Section I. I checked Section I → FRQ and FRQ part → FRQ part (rules 1.7 and 1.9).

| Pair | Checked | Verdict |
|---|---|---|
| Q48 against every other item | Q48 names no file, account or answer used elsewhere. The dye-tab and dye loft setting is shared with Q45 only, whose decision is unrelated. | no leak |
| Q51 against Q52, Q53 and Q60 | Set s05 neighbours: Q51's stem gives shift counts only, and its options name no account or monitor. Q52 and Q53 are answerable with Q51 covered (1.10). Q60 shares weave.csv and release.csv names but no fact Q51–Q53 need. | no leak |
| Q28 → FRQ A(i) | Q28's key says lockouts do not limit offline trials on copied hashes. That teaches the concept but does not state or point to the A(i) verdict, which needs S1 and S2. | no leak (1.7) |
| Q8 → B(i) and B(ii); Q37 → B(ii) | Q8 is a table lookup; Q37's factor pair does not answer B(ii)'s timing requirement | no leak |
| Q7 → C(i)–C(iii) | shared names fares.txt and shifts.log, and shifts.log has the same `-rw-r-----` mode in both. Q7 asks about group rights; C(i) asks about others-write on release.csv. | no leak |
| Q32–Q34, Q50 → D(i)–D(iii) | first-match and default-deny are taught in Section I, but no Section I table resembles S3 | no leak |
| Q1, Q54 → E(i), E(iv) | Q1 is a worm. Q54's "deletes" is the opposite of E(iv)'s "while retaining it". | no leak |
| Q6 → FRQ S6 (`seal.bin`) | the same file name with a different role (encrypted archive vs malware) | no leak; see O4 |
| Q52, Q53, Q60 → E(iii) | digest monitoring is taught, but nothing points to "ticket jobs, comparison method, 2 h" | no leak |
| A(i) ↔ A(ii) | S2 row 2 states that the second list was submitted for ipike. A(ii) must cite it by design. A(i) is scored independently of the list. | no leak between parts. The low demand of A(ii) belongs to C2/C6, outside this scope. |
| D(i) ↔ D(ii) ↔ D(iii) | each prompt fixes its own starting table | no leak |
| E(i) ↔ E(ii) | the E(ii) prompt says "new notice" without its content | no leak |

## 9. Cross-form cells in Exams 2–5 (P31, P34)

I read every MCQ and FRQ part in Exams 2–5 on each LO that Q48, Q51 or any FRQ part touches. That is 11 LO rows, listed in `gates/cells-part1.txt` and `gates/cells-part2.txt`, and every row comparison was made from the actual records.

### 9.1 Row by row

| LO row | Cells compared (ids) | Result |
|---|---|---|
| 5.1.A (Q51) | E2 Q22, E3 Q20, E4 Q13, E5 Q6 | all decisions differ (theft consequence, edit path, admin reach, read severity) |
| 4.4.A (Q48, E(i), E(ii)) | E2 Q26, E3 Q32, E3 FRQ B(ii), C(i), C(ii), E4 Q3, E5 Q40 | Q48 against E4 Q3: both flag a deviation from a rule, but the decision differs (Q48 adds what state evidence cannot show). E(ii) has no counterpart. Note: E1 Q3 and E3 C(ii) both read PID lineage, but in opposite directions (ancestor vs descendant); Q3 did not change. |
| 4.4.D (A(i), A(ii)) | E2 Q25, C(i), C(ii); E3 Q25, B(i); E4 Q14, Q53, B(i), B(ii); E5 Q32, B(i), B(ii) | **BC-2** below |
| 1.2.B (A(ii)) | E2 Q3, E4 Q8 | decisions differ (predictable substitution; research source; vs linking a personal-info list to a log) |
| 4.1.B (E(i)) | E2 Q57, E3 Q53, E5 Q5 | **BC-3** below |
| 4.2.D (B(i), B(ii)) | E2 Q24, E3 Q14, E4 Q21, E4 B(iii), E5 Q41, E5 B(ii) | all differ |
| 4.2.C (B(ii)) | E2 Q30, E2 C(iii), E5 Q15 | all differ (factor-category pairs, a token defeats stolen credentials, location factor) |
| 5.2.D (C(i)–C(iii)) | E2 Q59, E(i), E(iii), E(iv); E3 Q19, D(i)–D(iii); E4 Q2, C(i), C(ii); E5 Q45, D(i)–D(iii) | the permission tasks differ: E1 removes others-write (666→664); E2 numeric 640; E3 `u+x`; E4 600; E5 `g+w` |
| 4.3.D (D(i)–D(iii)) | E2 B(i), B(ii); E3 Q39, E(i)–E(iv); E4 E(i)–E(iii); E5 Q50, C(i), C(ii) | **BC-1** and **O5** below |
| 5.6.B (E(iii)) | E2 Q50, E3 Q21, E4 Q12, E5 Q55 | **BC-4** below |
| 4.3.B (E(iv)) | E3 Q22, E3 C(iii), E4 Q29 | E(iv) explains quarantine as containment while the file is kept. E3 Q22 chooses quarantine and then removal. Partly overlapping knowledge, different decision; noted, not a candidate. |

### 9.2 FRQ matrix built from the actual records (P21)

| Exam | Device | Source kinds in order | Split | Source kinds → parts | Password attack | Second attack | Firewall failure (as scored) | Permission task |
|---|---|---|---|---|---|---|---|---|
| 1 | station print server press-elm | log, table, table, log, table, log | 2/2/3/3/4 | A: log + table; B: table (+ log); C: table + table; D: table + log + table; E: log + table | online, tailored dictionary from personal details | ransomware | allow with source ALL on TCP 631 above a specific deny; repair bounds the allow's source (D(ii)) | remove others-write, 666→664 |
| 2 | orchard sensor gateway dew-hub | mixed, log, table, log, table, table | 2/2/3/3/4 | A: log + mixed; B: mixed + table; C: log + table; D: mixed; E: mixed + table | credential stuffing | wireless jamming | allow with source 10.52.0.0/16 instead of /28; repair narrows the allow's source (B(ii)) | numeric 640 (remove group write and others read) |
| 3 | render workstation cel-forge | table, table, log, log, table, log | 2/2/3/3/4 | A: table + log; B: log; C: table + log; D: table + table; E: table + log | password spraying | trojan | deny written Inbound instead of Outbound | add owner execute (`u+x`) |
| 4 | field survey laptop cairn-kit | log, table, table, table, log, table | 3/4/2/2/3 | A: log + table; B: table; C: table; D: table; E: log + table | offline dictionary on unsalted digests | evil twin | wrong service port, 4443 instead of 443 | owner-only key, 600 |
| 5 | stockroom database host tally-bay | table, log, table, table, table, log | 4/3/2/3/2 | A: log + table; B: table; C: table + log; D: table + table; E: table (+ table) | rainbow table | SQL injection | missing allow before the default deny | add group write (`g+w`) |

Devices, second attacks and permission tasks do not repeat. Exams 4 and 5 use different splits, from each other and from the R3 split, and different source-to-part mappings.

### 9.3 Batch candidates for the batch stage

These are not exam-1 C5, C7 or C9 findings. Under rule 1.3 and P19–P21, repeats across exams are batch findings and carry no criterion. I record them so the batch reviewer can verify them. Each one is touched by the FRQ change at this hash: P34 says the Exam 1 FRQ row and its LO cells must be redone, and I redid them.

- **BC-1 · Firewall failure mode, Exam 1 against Exam 2 (P21 collision candidate).** The planned labels differ: `shadowed-deny` for Exam 1 and `overbroad-source-range` for Exam 2. The scored records do not. In Exam 1, D(ii)'s earn rule and model response fix the table by narrowing Rule 20's source from ALL to 10.51.6.52. Its no-credit example rejects reordering Rule 30, because "Blocking just one unauthorized address leaves other sources able to connect", and the plan concept is `bound-the-general-allow`. In Exam 2, B(ii)'s model response replaces rule 3's source 10.52.0.0/16 with 10.52.8.0/28. Both FRQs therefore score the same failure: an allow rule for a restricted service whose source is broader than policy, fixed by narrowing that one field. Exam 1 adds a shadowed deny in D(i), so the decisions are not identical, but the repaired failure mode is. *Suggested severity if confirmed:* a P21 finding. *Candidate fix:* make Exam 1's D(ii) failure a genuine ordering defect, so that moving the specific rule would suffice, or change Exam 2's.
- **BC-2 · LO 4.4.D, online vs offline determination (rule 1.3 candidate).** Exam 1 A(i) asks the student to "determine whether the desk program tested password guesses online or offline" from a sign-in pattern and a finding about where entries were submitted. Exam 4 B(i) asks for "the row showing where and how they were tested" (offline), and B(ii) asks why the log "holds no trace" (offline). Exam 5 Q32 hinges on the same "the log leaves offline guessing unresolved" point. Exam 3 Q25 concludes "online password guessing against rpal" from repeated failures on one account. With names and numbers removed, A(i)'s decision (online or offline, from where the guesses were checked) is the same decision as Exam 4 B(i)/B(ii) with the opposite answer, and close to Exam 3 Q25. A(i) joined the 4.4.D row at this hash, after the round-three retag from 1.2.B. *Severity:* for the batch reviewer to decide; I rate the overlap with Exam 4 B(i)/B(ii) as substantial.
- **BC-3 · LO 4.1.B, ransomware from "encryption plus payment for the key" (partial overlap).** Exam 1 E(i) identifies ransomware from a notice demanding payment for the key. Exam 3 Q53's second program "makes scenes unreadable through encryption and offers the key for payment", and the key pairs it with ransomware. Q53 also requires a logic-bomb classification, so the decisions overlap in part only.
- **BC-4 · LO 5.6.B, monitoring priority and budget (partial overlap).** Exam 1 E(iii) justifies monitoring the critical set over files "staff can replace … in minutes … without interrupting a ticket run" (S2 row 8). Exam 4 Q12 picks the critical file over files "staff can quickly rebuild … without interrupting service", in nearly the same words. Exam 5 Q55 justifies local per-file digest checks over a plan because of budget. E(iii) combines both decisions, and adds a choice of method and an alert condition.

**Other cross-exam observations (P21 last bullet: stimulus tricks):**

- **O5.** Exam 1 D(iii) and Exam 3 E(iii) both turn on one port carrying TCP and UDP traffic, so the decision depends on the protocol field (TCP only vs ALL).
- **O6.** Exam 1 Q59, the Exam 3 FRQ S4 with B(ii), and Exam 4 Q14 all interleave an attack source with a benign source retrying one account. Q59 is unchanged and on a different LO from Exam 3 B(ii), so rule 1.3 does not apply formally, but the trick repeats three times in the batch.

## 10. Objections and open points

1. **Scope tools disagree on criterion 8.** `council status` lists `whole_exam_criteria_due: ["5", "7", "8", "9"]` for Opus, while `council next` scopes criterion 8 to `section-ii.pdf` page 2 only. P33 supports `next`, which covers changed pages. The orchestrator should confirm which scope applies to C8. This supplement does not score C8.
2. **`opus-r3-01` is not ruled on here.** For the record, the current `frq.yaml` and `frq-matrix.yaml` both tag A(i) `lo: [4.4.D]` and A(ii) `lo: [1.2.B, 4.4.D]`. The ruling is a C2 matter.
3. **The guard fails on the archive as shipped.** This is a property of the frozen build folders, not of the repository. Any future evidence bundle should note it so that a guard failure is not mistaken for a repository defect.
4. **The C9 coverage gap** in §7 comes from the host toolchain and from the frozen evidence never having covered the fixture release rehearsal.

## 11. Limitations

- I did not rerun `make setup` with uv (offline). I used the frozen venv. `.venv` was outside the before and after manifests.
- On this host, `apcy render` cannot typeset because LuaLaTeX lacks `lmroman10` metrics. The PDF evidence rests on the frozen ENV-PDF run, whose checksums I verified.
- I inspected page images only for section-i pp6, 7, 16 and 17 and scoring-guidelines p4. All other pages were read as text. That is enough for C5, C7 and C9, but not for C8.
- Originality (5.7) could be judged only on internal evidence. ROOM-CLEAN forbids outside comparison.
- I read the cross-form cells for the 11 touched LO rows, not all 79 rows. Rows untouched by Q48, Q51 or the FRQ were not redone (P34).
- I saw council-status ledger summaries as disclosed in §2.

## 12. Scores from this supplement

| Criterion | Score | Basis |
|---|---|---|
| 1, 2, 3, 4, 6 | not assessed | outside P22/P31/P32 scope; frozen solves stand |
| 5 | **100** | whole exam read; all construction checks and gates pass; no finding |
| 7 | **100** | whole exam read; no repeated decision on any LO; observations O1–O4 carry no deduction |
| 8 | not assessed | see objection 1 |
| 9 | **unset** | no finding, but the README release rehearsal and render block were not run in their stated context |
| Overall | unset | C9 unset, and criteria outside this scope |

## 13. Verdict

- **Reading coverage is complete.** The whole of Exam 1 was read at hash `a282153e…373d`: all 60 MCQs with every option, all five shared stimuli, four figures, all six FRQ sources and 14 parts, the key, all explanations, the scoring guidelines and the worksheet. All 60 booklet answers agree with the key, and my FRQ response earns 14/14.
- **Criteria 5 and 7 re-score at 100,** with no finding.
- **Criterion 9 stays unset** because two README command blocks could not be run here. I found no C9 defect.
- **Within-exam leakage:** no leak in the pairs touched by Q48, Q51 or the FRQ.
- **Cross-form:** four batch candidates (BC-1 to BC-4) go to the batch stage. BC-1 (the same scored firewall failure in Exams 1 and 2) and BC-2 (online vs offline determination repeated on LO 4.4.D) are the substantive ones.

This file does not change any original input, report or ledger.

## 14. Evidence files

All paths are relative to `src/build/opus-r4-supplement/`. Hashes are in `opus-r4-supplement.sha256`.

- `reading-answers-section-i.txt` and `.time`; `reading-answers-section-ii.txt` and `.time`
- text extractions: `section-i.txt`, `section-ii.txt`, `answer-sheet.txt`, `answer-key.txt`, `explanations.txt`, `scoring-guidelines.txt`, `score-worksheet.txt`
- `gates/*.log` (every command with its exit code), `gates/compile/exam-1/`, `gates/dupes-out/`, `gates/c5c7-recount.txt`, `gates/reading-load.txt`, `gates/cells-part1.txt`, `gates/cells-part2.txt`, `gates/frq-records.txt`
- `tmp/*-before.txt` and `tmp/*-after.txt` (input integrity manifests); `tmp/*.py` and `tmp/bin/uv` (the scripts and offline shim I used)
