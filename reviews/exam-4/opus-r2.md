# Council review: exam-4, Opus round 2

## Header

| Field | Value |
|---|---|
| Exam | `exam-4` |
| Stage | `opus` |
| Round | 2 |
| Reviewer model | `claude-opus-5-5` |
| Date | 2026-12-20 |
| `exam_hash` | `44ad9fcef421ec734b1bf7a68d2361b360030ce0dc447b1c03638c3df16a035b` |
| `frq_hash` | `7fc91b8c15c007df84e46e7274bd367ae2ac9f4bea0229145e1a740bb108be8a` (unchanged since Opus round 1) |
| Source commit | `925ca60bc10562cd0f406bfd32f0d5a0e9a53bf3` |
| Scope | `changed` (ruling R16): items q04, q13, q28, q33, q34, q37, q43, q48, q51, q53, q54 and q55. Criteria 1–9 and Overall. Criterion 8 covers all 68 pages of all seven documents, because Opus round 1 recorded no page inventory. |

`uv run apcy council next exam-4` at this build returned stage `opus` and scope `changed` with the 12 items above, criteria 1–9 and Overall, `criterion_8.scope: all` (68 pages) and unresolved findings opus-r1-01, opus-r1-02 and opus-r1-03. The compiled `hashes.json` matches `exams/exam-4/README.md` and is byte-identical to `reviews/exam-4/hashes-astra-r5.json`. Against `reviews/exam-4/hashes-opus-r1.json`, exactly the 12 scoped items changed hash. The FRQ hash is the same, so the FRQ keeps my round-1 full solve (P34).

### Build and solve order (P7–P11)

1. I checked out `925ca60` on branch `review/opus-r2-4`, then compiled and rendered exam-4 in the Debian TeX container (render check: 0 failures). I built the bundle with `uv run apcy council bundle exam-4 --stage opus`.
2. I read the whole of `section-i.pdf`, `section-ii.pdf` and `answer-sheet.pdf` from the bundle (text extraction, then the 150 dpi page images).
3. I solved the 12 changed items from the booklet and saved `build/review-bundle/exam-4/opus/solve-table.yaml` with each answer and its reasoning. A copy is in my scratchpad. Saved 2026-12-20 01:17 KST, sha256 `3975d6a9c34cdefd70946b5493d357632e5f2a2cea53b8e52ed44601f2235943`.
4. Only then did I open `key.csv`, the item records, the explanations, `reviews/exam-4/opus-r1.md` and the ledger. I changed no solve after that.
5. `reviews/exam-4/disputes.md` does not exist, so no finding is disputed.

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 4 | `exam-4-q04` | `5d7cf77d1767` | D | D | yes | `agree` | - |
| 13 | `exam-4-q13` | `95920ce07e80` | B | B | yes | `agree` | - |
| 28 | `exam-4-q28` | `5b7ce8e68312` | A | A | yes | `agree` | - |
| 33 | `exam-4-q33` | `dc604b17123c` | D | D | yes | `agree` | - |
| 34 | `exam-4-q34` | `0cb959c7deae` | A | A | yes | `agree` | - |
| 37 | `exam-4-q37` | `aff6308d8565` | B | B | yes | `agree` | - |
| 43 | `exam-4-q43` | `cb83e241d9b2` | A | A | yes | `agree` | - |
| 48 | `exam-4-q48` | `db84a070d7e2` | A | A | yes | `agree` | - |
| 51 | `exam-4-q51` | `56078c696e98` | D | D | yes | `agree` | - |
| 53 | `exam-4-q53` | `b712617c5cc8` | D | D | yes | `agree` | - |
| 54 | `exam-4-q54` | `4f76537eb790` | B | B | yes | `agree` | - |
| 55 | `exam-4-q55` | `820f2a604cf0` | A | A | yes | `agree` | - |

**Agreement:** all 12 of 12 saved answers equal the key. The 48 unchanged items keep their round-1 full solves at unchanged hashes. All 60 agreed with the key in round 1.

### Decisive evidence for each solve (recorded before the key)

- **Q4 (D).** A screened subnet gives outsiders more access than the internal care subnet, and separation contains a breach of the public host. A reverses the exposure. B and C deny separation.
- **Q13 (B).** The clerk is an administrator only on the ticket computer, so only there can coworkers' accounts be disabled. Server rights are ordinary, which rules out C. Accounts are individual, so changing the clerk's own password (A) blocks only the clerk. File access (D) does not control sign-in.
- **Q28 (A).** The symmetric key must reach the clinic by a separate channel. B leaves the key with the ciphertext. C is impossible with one shared key. D drops confidentiality.
- **Q33 (D).** The line falls about twice a winter, usually in rain or snow, and repairs take up to two days, so nights are lost and the mirror is exposed. The breaker tripped once in five winters and was reset in 5 minutes. The transformer has had no damage in 20 years. The lot lights feed no observing equipment.
- **Q34 (A).** The computer (0.4 kW, 2-second tolerance) needs a UPS for $900, because the generators take 15 s to start. The motor (6 kW, needed from 30 s) needs a generator. The dome generator's 7 kW covers 6.4 kW. Total $7,500 + $900 = $8,400 ≤ $9,000.
  - C costs $8,500 + $900 = $9,400, over budget.
  - B fails because the UPS carries at most 1 kW for 30 minutes.
  - D leaves a 15 s gap for the computer.
- **Q37 (B).** One common password was tried on sarlen, ealto, kfoss and tbain. It failed on three, and kfoss has been reset. The four untried accounts (phan, lreed, asorel, ldemir) could still use it.
- **Q43 (A).** Under DAC the owner grants access without outside approval, and an administrator can override the grant. B is MAC, C is RBAC and D is rule-based access control.
- **Q48 (A).** K (15 cm touch screen, battery) is the handheld, and it is easy to lose with its notes. B fails because a battery survives a camp power cut. L is a notebook. N is embedded in an instrument.
- **Q51 (D).** The high rating rests on the morning tests, when both dials were reached unchallenged. Only the south dial can make the incubators lethal. A uses the harmless north dial. B and C rest on afternoon access, when guards stopped the inspectors.
- **Q53 (D).** The 11 May sign-in from a never-seen address came three days before the 14 May exposure. It stays suspicious, so another theft route is implied. A and C reverse the timeline. B dismisses the anomaly.
- **Q54 (B).** Collisions can be produced efficiently. A is true of every fixed-length hash. C and D are false.
- **Q55 (A).** A uses an encrypted manager, gives each of the four observers a separate sign-in, logs each view and destroys the card.
  - B uses no encrypted storage.
  - C keeps a printed copy outside encrypted storage.
  - D does not record retrievals.

### FRQ: field-survey-laptop (14 points), carried over

The FRQ hash `7fc91b8c15c0…` is unchanged since Opus round 1, so the round-1 full solve carries over (P34).

- My frozen round-1 response scored 14/14 before and after the guidelines. That table is in `reviews/exam-4/opus-r1.md`.
- I re-read Section II pages 1–19 and scoring-guidelines pages 1–7 at this build for criteria 6 and 8.
- `apcy frq gate` passes for exam-4: 3 script-verified and 11 judgment-only.

| Part | Points | Before guidelines (r1) | After guidelines (r1) |
|---|---|---|---|
| A(i)–A(iii) | 3 | 3/3 | 3/3 |
| B(i)–B(iv) | 4 | 4/4 | 4/4 |
| C(i)–C(ii) | 2 | 2/2 | 2/2 |
| D(i)–D(ii) | 2 | 2/2 | 2/2 |
| E(i)–E(iii) | 3 | 3/3 | 3/3 |
| **Total** | **14** | **14/14** | **14/14** |

## Scores

| Criterion | Score | Findings that lowered it |
|---|---|---|
| 1 Item correctness | 100 | - |
| 2 Framework alignment and calibration | 100 | - |
| 3 Distractor quality and answer spotting | 100 | - (opus-r1-01 fixed) |
| 4 Novelty and leakage | 100 | - |
| 5 Whole-exam construction | 100 | - |
| 6 FRQ and scoring guidelines | 100 | - |
| 7 Diversity inside the exam | 100 | - (opus-r1-02 fixed) |
| 8 Presentation | 100 | - (opus-r1-03 fixed) |
| 9 Other findings | 100 | - |
| **Overall** (minimum of 1–9) | **100** | - |

### Basis for each score

**C1 (100).**
- All 12 changed items have one defensible option, and my saved answer equals the key on each. The 48 unchanged items keep their round-1 agreement.
- I recomputed Q34 from the printed row 8: computer and motor load 6.4 kW against 7 kW, $8,400 within budget, and the site generator with a UPS at $9,400 over it.
- `apcy verify exams/exam-4` reports 11 script-verified and 49 conceptual, the same computed set as round 1.
- The changed items that are `kind: none` (q04, q13, q28, q33, q37, q43, q48, q51, q53–q55) are classification or best-fit judgments, not disguised computations.
- Every new or edited explanation and option-evidence line is true against its stimulus. I checked each one:
  - Q4, Q13, Q48 and Q54 have new evidence lines.
  - Q37, Q43, Q53, Q54 and Q55 have shortened explanations.
  - Q28, Q33 and Q34 lost their second paragraphs.

**C2 (100).**
- Every changed item keeps its LO, EK and skill. I checked each EK in the clean index, and all are depth `taught`:
  - q04: 3.3.A.1–.2.
  - q13: 5.1.A.2.
  - q28: 5.3.A.2, .4.
  - q33: 2.2.B.1, .3.
  - q34: 2.3.B.7–.8.
  - q37: 4.2.B.4.
  - q43: 5.2.C.4. The administrator override is in the EK text.
  - q48: 4.1.A.3. Handhelds are smaller than PCs and run on batteries.
  - q51: 2.2.C.2.
  - q53: 4.4.D.2.
  - q54: 4.2.A.4. MD5 and SHA-1 are deprecated because collisions can be produced efficiently.
  - q55: 4.3.A.2. Policy can recommend a password manager in place of written passwords.
- Difficulty labels and `est_seconds` are unchanged. `apcy blueprint conform --complete` is ok for exam-4 alone and for all five exams together.

**C3 (100).**
- Every distractor in the changed items is plausible and decidably wrong from the printed evidence.
- Max-to-min option-length ratios for the changed items run from 1.04 to 1.44.
- Across the form:
  - The key is the unique longest option in 5 of 60 items and the unique shortest in 14 of 60. Both are at or below chance.
  - Q54's key B is now the unique longest (141 characters against 118). It is the only changed item where that holds, and its length comes from the "so a digest alone may fail…" clause that every option has. I record it as an observation, not a cue.
- The key grid is still 15/15/15/15. The only runs of three are CCC at Q5–7 and DDD at Q51–53, as in round 1.
- `apcy keys check --complete` is ok for all five exams. `apcy lint style` warns only on fixtures.
- opus-r1-01 is fixed; see Findings.

**C4 (100).**
- `apcy dupes`: 385 items and 70 FRQ parts, with 0 failing, 0 waived, 0 reported and 0 leak candidates. I read `build/dupes.md` and `build/leaks.md`.
- I re-checked the leakage pairs the changes touch:
  - Q37's account names against the Q16–18 log and FRQ S3.
  - Q48's Cairnpath devices against the FRQ's Cairnpath laptop.
  - Q53–Q55 (stolen verifier file, MD5/SHA-1) against FRQ B (unsalted SHA-256, offline dictionary attack).
  - Q4 (screened subnet) against the rest of Section I.
- No fact or label in one gives away another's answer.

**C5 (100).**
- I re-read the whole exam. Counts, timings and weights are unchanged and reconcile with `specs/exam-format.md`:
  - 60 MCQ in 80 minutes, with a 10-minute break.
  - 1 FRQ in 50 minutes.
  - The worksheet weights 70/60 and 30/14 reproduce 62.45% for 37/60 and 9/14.
- `exams/exam-4/README.md` matches the build:
  - Reading load 6,439 words. It was 6,467 before the explanation and stem edits.
  - Time 4,048 s.
  - Units 7/10/13/14/16, skill categories 19/23/18, difficulty E14/M31/H15 and stimuli 5/10/4/12/9/20.
  - Keys 15 of each letter.
  - The exam, manifest and FRQ hashes are correct.
  - `tests/test_exam_readme.py exam-4` passes.
- The R6 assumptions are stated in the README. The page-proof sentence now points to the council reports for later page checks.
- Gates:
  - `apcy blueprint check`: ok, 5 blueprints.
  - `apcy blueprint conform --complete`: ok.
  - `apcy keys check --complete`: ok.
  - `apcy validate exams/exam-4`: ok.

**C6 (100).**
- The FRQ is unchanged, and my round-1 solve (14/14) carries over.
- I re-read every guideline page at this build. Each earn and no-earn example still falls on the right side, and the C(ii) alternatives (`chmod go-r`, `chmod u=rw,go=`) are still valid.
- `apcy frq gate` is ok.

**C7 (100).**
- I re-grouped all 60 items by LO, task shape, option design, scenario and misconception.
- The crossed two-by-two option grid recorded in opus-r1-02 now appears in Q1 (partial), Q17, Q20, Q22, Q45, Q49 and Q53, down from about one in six items. No two are adjacent.
- Q53 already had this shape at round 1. I did not list it then, and I have now counted it.
- The recast items Q4, Q13, Q48 and Q51 now use single-claim options with distinct content, which removes the run of interchangeable grids.

**C8 (100).**
- I viewed all 68 pages at 150 dpi (1241×1754 PNG, viewed two pages side by side) and logged them below.
- No clipping, overflow, broken table, misnumbering or orphaned heading, including Q33–36 across pages 12–13 with the "continued" header.
- Section II response pages are ruled and labelled. The answer sheet has 60 rows. The answer-key grid matches `key.csv`. The worksheet arithmetic is right.
- The explanations are student-facing and speak in one register. No "X is correct" opener, letter-grade summary or duplicated option paragraph remains.
- I recomputed all 68 `pages.json` digests from the PDFs (`pdftotext -layout -eol unix` per page): 0 mismatches.

**C9 (100).**
- `make setup && make check` passes: 4,855 passed, 27 skipped. Guard, study, registry, safety and style lint, dupes, verify, blueprint and council check are all ok.
  - The first run failed `apcy guard` only because my own rendered PDFs and review bundle sat untracked under `build/`.
  - I moved `build/` out of the worktree and reran `make check`, which passed. Then I restored `build/`.
  - The README's PDF qualification writes to `/out`, not to `build/`, so this is not an exam defect.
- I ran each command in `exams/exam-4/README.md` from the repository root, and all are ok:
  - `apcy validate`, `apcy verify` (11/49), `apcy blueprint conform --complete` and `apcy keys check --complete`.
  - `apcy compile` reproduced `hashes.json` byte for byte. `apcy compile --check` is ok.
  - `tests/test_exam_readme.py exam-4` passes.
- I also ran `apcy guard` (passed), `apcy registry check`, `apcy lint safety` and `apcy lint style` (fixture warnings only).
- I did not run the ENV-PDF `qualify-pdf.sh` step. The brief's container script did the equivalent compile, render and check, with 0 failures.
- Identifiers stay fictional:
  - documentation addresses 203.0.113.x and private addresses 10.54.x.x, 172.23.x.x;
  - invented organizations and names.
- The content is defensive and introductory, with no third-party marks.

## Findings

No new findings. Status of the earlier Opus findings at this build:

### opus-r1-01: fixed

| Field | Value |
|---|---|
| Criterion | 3 |
| Severity | Minor, −3 (round 1); 0 now |
| Location | `exam-4-q33`, options A–D (`section-i.pdf` p. 12) |
| Rule | C3.2: parallel grammar, no cueing wording |
| Status | **fixed** |

- **Evidence:** the options now read:
  - A "The main breaker is tripped in the unlocked corridor."
  - B "The transformer is vandalized inside its locked enclosure."
  - C "The cable supplying the parking-lot lights is cut."
  - D "The overhead power line is brought down by ice."
- All four are passive event statements with the equipment as subject. The "Someone …" frame that singled out D is gone, so the student must weigh frequency and harm from rows 1–4.
- **No new defect:**
  - Lengths are 53/58/50/47.
  - The explanation lost its redundant second paragraph, and the per-option lines still carry each distractor's reason.
  - `git diff c1847e0 925ca60 -- exams/exam-4/items/q33.yaml` shows only these edits.

### opus-r1-02: fixed

| Field | Value |
|---|---|
| Criterion | 7 |
| Severity | Minor, −2 (round 1); 0 now |
| Location | Whole exam (`section-i.pdf`) |
| Rule | C7: no formulaic stems or interchangeable options |
| Status | **fixed** |

- **Evidence:** the round-1 candidate fix asked for three or four of the crossed grids to be recast. Four were:
  - Q4 now compares exposure with containment in four distinct claims.
  - Q13 replaces the server-password option with "Remove coworkers' access to the ticket files".
  - Q48 now offers K, K, L and N with different risks.
  - Q51 has four distinct sentences, and the shared second sentence is gone.
- The remaining two-factor grids (Q1, Q17, Q20, Q22, Q45, Q49, Q53) are spread through the section, never adjacent, and each crosses a different pair of decisions.
- **No new defect:**
  - Each recast distractor is decidably wrong: Q13 D concerns file access, not sign-in. Q48 C names the notebook. Q48 D names the embedded panel. Q51 B and C rest on the afternoon, when guards intervened.
  - None leaks an answer.

### opus-r1-03: fixed

| Field | Value |
|---|---|
| Criterion | 8 |
| Severity | Minor, −2 (round 1); 0 now |
| Location | `explanations.pdf` pp. 7, 9, 10, 11, 14 |
| Rule | C8: explanations consistent and student-facing |
| Status | **fixed** |

- **Evidence:**
  - Q53, Q54 and Q55 (p. 14) now open with the reasoning, not "X is correct". Their letter-verdict paragraphs ("A gets the suspicion right…", "C is the closest choice") are gone.
  - The extra paragraphs that restated the option rationales are gone from Q28 (p. 7), Q33 and Q34 (p. 9), Q37 (p. 10) and Q43 (p. 11).
  - A search of `explanations.pdf` text and every item's `explanation` field finds no item with more than one paragraph and no "[A–D] is correct/wrong/closest" phrasing.
- **No new defect:** the shortened explanations are accurate, and each still has its four per-option lines.

### Observations not recorded as findings

- **Q55, option B evidence line.** It adds "Logging folder openings also fails to record which passwords each observer viewed". The notice requires only that "each retrieval is recorded", and opening the document arguably is a retrieval. The line is factually true, and B fails decisively on the first sentence (no encrypted storage), so the key and the item are sound. The drafter might trim the second sentence.
- **Q54 key length.** Covered under C3 above. It stays within lint limits and the form's longest-is-key rate is 5/60.
- **Q28 option B evidence line.** It says "The stem's weakness…". "Stem" is test-maker vocabulary, but it is readable and unchanged since round 1.

## Coverage

| Document | Pages | Read in full | Viewed at 150 dpi |
|---|---|---|---|
| `section-i.pdf` | 22 | yes; the 12 changed items solved, the rest re-read | 1–22 |
| `section-ii.pdf` | 19 | yes; FRQ re-read, solve carried from r1 | 1–19 |
| `answer-sheet.pdf` | 1 | yes | 1 |
| `answer-key.pdf` | 2 | yes | 1–2 |
| `explanations.pdf` | 16 | yes | 1–16 |
| `scoring-guidelines.pdf` | 7 | yes | 1–7 |
| `score-worksheet.pdf` | 1 | yes | 1 |
| **Total** | **68** | | **68 of 68** |

- **Records read after the solves:**
  - the 12 changed item records and their diff from `c1847e0` (round 1) to `925ca60`;
  - `key.csv`;
  - `exams/exam-4/README.md`;
  - the clean-index EK entries for the changed items;
  - `reviews/exam-4/opus-r1.md`;
  - the exam-4 ledger, to copy its structure.
- **Not opened:**
  - the course and exam description;
  - any discovery, screenshot or third-party material;
  - `audits/`, `bluebook-refs/` and `clones/`;
  - any later-stage report.
- **Not re-solved:** the 48 unchanged items and the FRQ, whose hashes are unchanged since my round-1 full solves.
- **Not run:** the ENV-PDF `qualify-pdf.sh` step. The rendering container stood in for it.

## Ledger entry

Appended to `reviews/exam-4/ledger.yaml`. It covers the 12 changed items at their current hashes with `full_solve: true`, sets every score to 100, lists opus-r1-01 to opus-r1-03 as `fixed`, and carries 68 `pages` rows copied from `build/exam-4/pdf/pages.json`. The hashes file is `reviews/exam-4/hashes-opus-r2.json`, a byte copy of `build/exam-4/hashes.json`.
