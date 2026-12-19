# Exam 2 Opus review, round 2

## Header

| Field | Value |
|---|---|
| Exam | exam-2 |
| Stage | opus |
| Round | 2 |
| Reviewer model | claude-opus-5-5 |
| Date | 2026-12-20 |
| exam_hash | `86ad41b0ab1d6c1bf617abc37acbb589aca2328978014392b2496a1638dda71e` |
| Scope | changed (ruling R16): exam-2-q04, q07, q22, q26, q27, q29, q34, q42, q53, q59, q60 and frq; criteria 5, 7 and 9 for the whole exam (P32); criterion 8 on all 66 pages, because my round 1 has no matching page inventory (P33) |
| Source | commit 925ca60bc10562cd0f406bfd32f0d5a0e9a53bf3 on branch `review/opus-r2-2`, rendered in the container (`render-container.sh`, 0 failures) |
| Review brief | `docs/drafting/review-brief.md`, sha256 ddc09a47...eddd27 |
| Build | `build/exam-2/hashes.json` sha256 38ac7012...45875b (equal to the Astra round 4 freeze); manifest `f998a6a08be1...`; frq_hash `914727d928bb...`; `pages.json` sha256 adb6d27d...979c72, 66 rows |

`uv run apcy council next exam-2` confirmed this scope at this build: stage opus, `scope.type` changed with the 11 items and frq above, criteria 1-9 and overall, criterion 8 scope `all` (66 pages: section-i 20, section-ii 19, answer-sheet 1, answer-key 2, explanations 15, scoring-guidelines 8, score-worksheet 1), and unresolved findings opus-r1-01 to opus-r1-08. Against my round 1 inventory, 32 pages changed and section-i page 21 was removed (Section I now ends on page 20).

**Blind solve and freeze (P9, P10, P31).** I re-solved the 11 changed questions from the Section I booklet. I also wrote a full response to every one of the 14 FRQ parts from the Section II booklet. All of this came before I opened `sealed/`, any item record, `key.csv`, the explanations, the scoring guidelines, or my round 1 report. The solves were saved at 2026-12-19T16:17:47Z (`solve-table.yaml`) and 16:18:07Z (`frq-responses.md`) and were not edited afterwards:

| Saved file | sha256 |
|---|---|
| `build/review-bundle/exam-2/opus/solve-table.yaml` | `20f50c879ad6caab0d305ec3c908b2065c46c1eca7398b8ecd887caf8f846cdf` |
| `frq-responses.md` (session scratch copy) | `5767496385f93597a329298c0a0770e92e1c355ac668283a85e4be35263f80b4` |

Both digests were rechecked when this report was written. The 49 unchanged items keep their round 1 full solves: each hash in `build/exam-2/hashes.json` equals the hash in my round 1 `covered_items` (P34).

## Solve table

My answers equal `build/exam-2/key.csv` on all 11 changed questions.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 4 | exam-2-q04 | `76914663e2e6` | A | A | yes | agree | - |
| 7 | exam-2-q07 | `f79a42ae934d` | B | B | yes | agree | - |
| 22 | exam-2-q22 | `7155416aae30` | C | C | yes | agree | - |
| 26 | exam-2-q26 | `53abdbd8b470` | B | B | yes | agree | - |
| 27 | exam-2-q27 | `a0d0ca637658` | B | B | yes | agree | - |
| 29 | exam-2-q29 | `14ab8ec89c03` | A | A | yes | agree | - |
| 34 | exam-2-q34 | `36ba15d2bc96` | C | C | yes | agree | - |
| 42 | exam-2-q42 | `bf96adac74d7` | A | A | yes | agree | - |
| 53 | exam-2-q53 | `64a7d67d99e1` | A | A | yes | agree | - |
| 59 | exam-2-q59 | `04ea17332c98` | B | B | yes | agree | - |
| 60 | exam-2-q60 | `999c02fe2eb2` | D | D | yes | agree | opus-r1-07 |
| FRQ | frq | `914727d928bb` | `frq-responses.md` | scoring guidelines | yes | agree | - |

Agreement: 11/11. Basis of each answer, as saved before the key:
- **Q4.** AES uses a 128-bit block for every key length. The 256-bit key on rainpost is longer than the 192-bit key on repair-tab, so A.
- **Q7.** The smaller group has exploited similar flaws, which makes it the likelier source. The backup takes over after five minutes with no data lost, so the stop lasts five minutes. That gives B.
- **Q22.** The drive is unencrypted and has been removed, so the sign-in password does not protect the files. The office keeps a current offline copy, so staff can still consult it. That gives C.
- **Q26.** Session 46 links icorso's sign-in (row 8), the grant (row 11) and the access-policy change that needs administrator rights (row 13), so B. A fails because sessions 46 and 47 each have two access entries.
- **Q27.** On the figure, P and Q lie inside the east reduced-power lobe, which stays within the studio walls, so B.
- **Q29.** K3's field order is finish, part, so the template places WHERE in the part field, which gives A.
- **Q34.** Only the public price cards combine low harm (worth pennies, public) with low likelihood (rare, escorted tours), so C.
- **Q42.** Lockout and a second factor lower likelihood. Impact is unchanged because all 40,000 files are still readable. The owners tolerate low risk, so they are accepting residual risk: A.
- **Q53.** A clean desk policy removes sensitive papers from desks, so it addresses the printout by the keyboard: A.
- **Q59.** `go-x` on `-rwxr-xr-x` gives `-rwxr--r--`, so B.
- **Q60.** The office line (normal service) and the radio link (backup service) are the two internet entry points, so the firewalls go at both: D.

**FRQ parts.** Points my saved response earns, out of the part's points, before and after reading the scoring guidelines.

| Part | Points | Before | After | My response (saved) |
|---|---|---|---|---|
| A(i) | 1 | 1 | 1 | Radio jamming of zone 41 (north block). All 14 links were lost within three seconds (S2 rows 3-5), with 0 of 14 linked and 0 of 56 rejoins succeeding (rows 6 and 9). Zone 42 stayed at 12 of 12, batteries were healthy and the gateway radio passed its self-test. |
| A(ii) | 1 | 1 | 1 | Go to the north block during the outage and use a spectrum analyzer on the sensors' channel. Measure the noise floor and the signal-to-noise ratio, and compare with the south block. A strong signal or raised noise means a jammer. |
| B(i) | 1 | 1 | 1 | Allow, by rule 3 (10.52.0.0/16 contains 10.52.60.25). This breaks S1 row 8, which allows only 10.52.8.0/28. |
| B(ii) | 1 | 1 | 1 | Change rule 3's source to 10.52.8.0/28. Maintenance addresses still match rule 3. Every other source falls to rule 4 and is denied. |
| C(i) | 1 | 1 | 1 | Credential stuffing. One address, 10.52.60.37, tried the five exposed S5 usernames once each. nleto and rweiss had changed their passwords, and icorso's password was correct but the token was missing. |
| C(ii) | 1 | 1 | 1 | S4 row 9: koren was accepted from 10.52.60.37, a staff-wireless address, not one of the maintenance devices. |
| C(iii) | 1 | 1 | 1 | No. icorso's sign-in needs a password plus a physical token that S5 does not expose. Row 8 shows the token was not presented. |
| D(i) | 1 | 1 | 1 | WPA3 (at least WPA2-AES) in place of original WPA. Individual staff authentication (802.1X) or a secret passphrase not displayed at the counter. |
| D(ii) | 1 | 1 | 1 | Before the change, all 25 other sensors receive the flood. After it, only the other 11 south-block sensors do, because the gateway forwards nothing between blocks. |
| D(iii) | 1 | 1 | 1 | The ridge pump house uses 10.52.30.0/24. Subnetting places it on a separate /24 from the sensors' 10.52.40.0/24. |
| E(i) | 1 | 1 | 1 | nleto is in fieldcal, so the group class rw- applies, giving read and write. This breaks S1 row 13 (read only). |
| E(ii) | 1 | 1 | 1 | Least privilege: grant only the right to view delivery times. |
| E(iii) | 1 | 1 | 1 | `chmod 640 calibration.csv` |
| E(iv) | 1 | 1 | 1 | otern keeps read and write because otern owns the file, so the owner class applies. |
| **Total** | **14** | **14** | **14** | |

The computed results were rechecked by hand. Under the original rules, S3 lets 10.52.60.25 reach TCP 8443 by rule 3, and mode 640 gives owner rw-, group r-- and others ---. The worksheet's worked example is also correct: 37 × 70/60 + 9 × 30/14 = 43.1667 + 19.2857 = 62.45%.

## Scores

| Criterion | Score | Findings that lowered it |
|---|---|---|
| 1 Item correctness | 100 | - |
| 2 Framework alignment and calibration | 100 | - (opus-r1-01 fixed) |
| 3 Distractor quality and answer spotting | 100 | - |
| 4 Novelty and leakage | 100 | - |
| 5 Whole-exam construction | 100 | - |
| 6 FRQ and scoring guidelines | 100 | - |
| 7 Diversity inside the exam | 100 | - (opus-r1-02, opus-r1-03 fixed) |
| 8 Presentation | 100 | - (opus-r1-04, opus-r1-05, opus-r1-06 fixed) |
| 9 Other findings | 99 | opus-r1-07 |
| Overall | 99 | lowest of 1-9 |

## Findings

This round raises no new finding. Below, each round 1 finding is restated with its status at this build (P30).

### opus-r1-01

- **Criterion:** 2
- **Severity and deduction:** was Major, -4; now none
- **Location:** `exams/exam-2/items/q26.yaml`; Section I page 9 (set Questions 23-26, log on page 8)
- **Rule:** Content rule 2.5; C2 item 1
- **Finding:** In round 1, the 3.A tag misstated a task in which the student traced session ids. The stem now reads "Which statement explains how a log monitor can identify the account that used newly granted administrator rights in these records?" The options are monitoring methods: counting access entries, grouping by session, the first operation after the grant, and the last session before the grant. That asks how a way of watching a system reveals the attack, which is skill 3.A ("Recognize ways of watching over systems and say how they reveal an attack"). The LO is 4.4.A and the EKs are 4.4.A.3 and 4.4.A.6, as before, and both still fit. I checked every claim in option_evidence against the log. Sessions 46 and 47 each have two access entries, so the count method ties (A). Session 46 holds the sign-in, the grant and the policy change (B). The first operation after the grant is a public schedule view (C). Session 47 was denied (D). The skill letter counts are unchanged: 3.A 4, 3.D 5.
- **Opened to verify:** items/q26.yaml (skill, stem, options, option_evidence, explanation); section-i-08.png and section-i-09.png at 150 dpi; specs/framework/skills.yaml 3.A and 3.D.
- **Status:** fixed

### opus-r1-02

- **Criterion:** 7
- **Severity and deduction:** was Minor, -2; now none
- **Location:** Section I option sets
- **Rule:** C7
- **Finding:** The recast items Q4, Q7, Q22, Q26, Q27, Q29, Q34 and Q53 now use options that each make one claim. I re-classified all 60 option sets. Full crossed 2x2 sets remain on Q16, Q21, Q23, Q31, Q37, Q39, Q42, Q52 and Q56, 9 of 60 (15%), down from 17. No two of these items are consecutive. The round 1 runs (Q21-Q23, Q26-Q27, Q52-Q53) are broken, and set Questions 23-26 uses the template once. At this rate the template is one format among several, not a routine.
- **Opened to verify:** options of all 60 records; rendered Section I pages 1-20.
- **Status:** fixed

### opus-r1-03

- **Criterion:** 7
- **Severity and deduction:** was Minor, -2; now none
- **Location:** keys of the 9 remaining crossed items (`build/exam-2/key.csv`)
- **Rule:** C7
- **Finding:** The keys on the remaining crossed items are A 3 (Q42, Q52, Q56), B 2, C 3 and D 1 (Q39). With a 25% base rate, a count of one D or fewer in 9 has probability of about 0.30. That gives a student no usable cue. The form still keys 15 of each letter, and the longest run is 3 (`keys check --complete` ok).
- **Opened to verify:** key.csv, cross-tabulated with the classification under opus-r1-02.
- **Status:** fixed

### opus-r1-04

- **Criterion:** 8
- **Severity and deduction:** was Minor, -1; now none
- **Location:** section-ii.pdf page 1, S1
- **Rule:** C8
- **Finding:** `frq.yaml` gives the S1 block `variant: map`, and the block now renders under the label "MAP". The monospaced body is unchanged and stays aligned. The label now matches the paragraph ("On the map ...") and inventory row 5 ("See the site map").
- **Opened to verify:** section-ii-01.png at 150 dpi; frq.yaml S1.
- **Status:** fixed

### opus-r1-05

- **Criterion:** 8
- **Severity and deduction:** was Minor, -1; now none
- **Location:** explanations.pdf page 11, Question 42
- **Rule:** Content rule 6.5; C8
- **Finding:** The second prose paragraph has been removed. The option rows are now plain sentences with no semicolon chains or parenthetical tags, matching the neighbouring entries. The explanation still agrees with the key (A) and the record.
- **Opened to verify:** explanations-11.png at 150 dpi; items/q42.yaml explanation and option_evidence.
- **Status:** fixed

### opus-r1-06

- **Criterion:** 8
- **Severity and deduction:** was Minor, -1; now none
- **Location:** explanations.pdf page 15, Question 59
- **Rule:** C8; content rule 6.5
- **Finding:** The rows now begin "The class selector a includes the owner ...", "The selector go ...", "The change -rx ..." and "The selector o targets only others ...". None begins with a bare token, so none reads as broken prose. The prose paragraph sets `chmod go-x pump.sh`, `-rwxr-xr-x` and `-rwxr--r--` in code type, which is legible at 150 dpi. A residual nit, with no deduction: the short tokens inside the rows (a, go, -rx, o) are still in body type. Each now follows a noun that names it, so it reads correctly.
- **Opened to verify:** explanations-15.png at 150 dpi; items/q59.yaml.
- **Status:** fixed

### opus-r1-07

- **Criterion:** 9
- **Severity and deduction:** Minor, -1 (was -2)
- **Location:** Section I page 20, Question 60 (`items/q60.yaml`); section-ii.pdf page 1, S1 map and inventory rows 2, 5 and 6
- **Rule:** C9 item 4. Content rule 5.2 covers only the sources of one scenario.
- **Finding:** The stem now begins "Dewbasket Orchards runs a second orchard with two independent internet connections, an office line and a backup radio link at the ridge pump house. A private cable joins the sites. The shed connects to the office through a local switch." Placing Q60 at a second orchard removes the outright contradiction. Two orchards of one company can have different networks. The defect is reduced but not gone. Q60 still uses the definite names "the ridge pump house" and "the shed" without saying they belong to the second orchard. In FRQ S1 those are named buildings of Dewbasket's main orchard. The RIDGE PUMP HOUSE (10.52.30.0/24) holds only the pump controller, tank-probe and a dedicated switch, with no radio uplink. The ORCHARD IRRIGATION SHED holds the internet router shed-edge, which Q60 does not mention. A student who reads both sections meets one company with two buildings of the same name, configured differently. "A private cable joins the sites" can also be read as joining the two orchards, a link S1 does not show. No key changes: Q60 is decided by its own stem, and Section I closes before Section II opens. I therefore lowered the deduction to the bottom of the Minor band rather than closing the finding.
- **Opened to verify:** items/q60.yaml (stem, options, explanation); section-i-20.png and section-ii-01.png at 150 dpi; frq.yaml S1 paragraph, map and inventory; the exam-2 diff from f7e59cae to 925ca60.
- **Candidate fix:** Give the second orchard's buildings names that S1 does not use, for example "the hilltop well house" and "the packing barn". Also say which sites the private cable joins. Or move Q60 to an exam-2 organization that does not appear in Section II.
- **Status:** open

### opus-r1-08

- **Criterion:** 9
- **Severity and deduction:** was Minor, -2; now none
- **Location:** `exams/exam-2/README.md` lines 6-8; `exams/exam-2/page-proof.md`
- **Rule:** C9 item 1
- **Finding:** The README now says "The A4 assembly proof records the original build reproduced at `99ed1e2`. See the council reports for page checks on later revisions." The council reports link resolves to `reviews/exam-2/`. page-proof.md is titled "Practice Exam 2 print proof". It dates its inspection to `1ba13eb` and its rebuild to `99ed1e2`, so its 20-page Section I count is clearly historical. Neither file presents an outdated count as current. The current build also has 20 Section I pages and 66 in all, so the proof's counts match it again. The fix introduced no new problem.
- **Opened to verify:** README.md; page-proof.md; build/exam-2/pdf/pages.json; pdf page counts.
- **Status:** fixed

## Criterion notes

**C1 Item correctness: 100.** All 11 changed answers matched the key, each solved from the booklet before I read the key. Q4 (AES key and block sizes) and Q59 (`go-x` on `-rwxr-xr-x`) were rechecked by hand, and Q26 was checked row by row against the log. `apcy verify exams/exam-2` reports ok (14 script-verified, 46 conceptual). For each conceptual changed item, the decision rests on printed facts. Every stimulus is consistent with itself. The FRQ sources S1-S6 agree with each other: times run forward, addresses keep their roles, the S3 rule order gives the guideline verdicts, the S5 rows match the S4 outcomes, and the S6 modes match the register. The unchanged 49 items keep their round 1 solves at unchanged hashes.

**C2 Alignment: 100.** For the 11 changed items I traced LO, EK and skill:
- Q4: 2.A, 5.3.B
- Q7: 1.C, 2.1.D
- Q22: 1.C, 5.1.A
- Q26: 3.A, 4.4.A
- Q27: 2.D, 3.2.B
- Q29: 3.D, 5.6.E
- Q34: 1.D, 2.2.C
- Q42: 2.C, 2.1.E
- Q53: 2.A, 2.3.A. Per the clean framework index, EK 2.3.A.2 makes clearing papers the clean-desk rule and treats device locking and screen privacy as separate controls.
- Q60: 2.B, 3.4.C

Each key depends on a fact in a tagged EK. The README recount from the records matches:
- units 6/10/14/14/16
- skill categories 20/23/17, with every letter at or above the 15% floor
- difficulty 14/32/14

Q26 is fixed (opus-r1-01).

**C3 Distractors: 100.** I tested every option against its stem. Each distractor fails for a reason the printed text settles, and each option_evidence line is true of the text. The key is the unique longest option on 6 of 60 items. In the changed items the margins are small: Q7 98 against 94 characters, Q42 77 against 74, Q53 78 against 77. In Q60 the key is the shortest option. `lint style` raised no length warning for exam-2. Keys are 15 per letter with a longest run of 3, and `keys check --complete` is ok. Observation, no deduction: Q27's option D ("Use reduced power, aiming ...") has a slightly different grammatical frame from A-C, which gives no cue toward the key B.

**C4 Novelty and leakage: 100.** `apcy dupes` reports 385 items, 70 FRQ parts, 0 failing, 0 waived, 0 reported pairs and 0 leak candidates. I read `build/dupes.md` and `build/leaks.md` (both "None"). I compared the changed items' fingerprints with the avoid lists in `specs/calibration.yaml` and found no match. Q59 (symbolic chmod) and avoid Q02 (octal translation) differ in shape. I checked the recast Q22 ("separate offline drive") and Q60 against the FRQ for leaks: neither gives away an FRQ answer, and Section II gives away no Section I answer.

**C5 Whole-exam construction: 100.** I re-ran the README commands at this build and all passed:
- `validate` ok
- `verify` ok
- `blueprint conform --complete` ok, with the batch notice "1 of 5 exams: reading-load mean not checked"
- `keys check --complete` ok
- `compile` and `compile --check` ok
- `tests/test_exam_readme.py exam-2` exit 0, and its generated block is identical to README lines 12-24

The figures:
- Reading load: 6,179 words (range 5,500-7,000).
- Estimated time: 3,976 s (limit 4,400). I recomputed it as the sum of est_seconds.
- Shared sets: 16 questions in 5 sets of 3/4/3/3/3, inside positions 15-55.
- Stimulus mix: 4/8/4/14/10/20.

Directions, timings, weights and the key grid match the format. The FRQ follows the 2/2/3/3/4 split (R3), and the README calls the R6 values project assumptions.

**C6 FRQ: 100.** I wrote all 14 responses before reading the guidelines. Each earns its point (14/14 before and after). Every scored behaviour is asked for in its prompt, and every cited row holds its evidence. The scorer notes keep the criteria independent, for example D(ii) "Score independently of A and the other D answers", D(iii) "Score independently of D(ii)", E(iii) "regardless of earlier answers" and E(iv) "Do not carry forward a mode or class error". The model responses earn their points, and every earn and no-earn example falls on the correct side. Two examples check the boundaries. D(iii) gives no credit for "10.52.30.0/24, a VLAN" or for a physical separation alone. E(iii) gives no credit for the symbolic `chmod g-w,o-r`, which produces the right mode but is not the numeric command the prompt requires. I read the S1 MAP relabel, the only FRQ change that renders, on page 1. `frq check` and `frq gate` pass (2 script-verified, 12 judgment-only).

**C7 Diversity: 100.** The crossed-option template is down to 9 isolated items, and its key skew is gone (opus-r1-02 and opus-r1-03 fixed). The recast items add new task shapes: comparing three devices (Q4), picking one register entry (Q34), matching a control to one of four incidents (Q53) and choosing a monitoring method (Q26). None of them duplicates the decision of another item. LOs stay distinct, and scenarios and misconceptions remain spread across the exam.

**C8 Presentation: 100.** I inspected all 66 pages at 150 dpi: section-i 1-20, section-ii 1-19, answer-sheet 1, answer-key 1-2, explanations 1-15, scoring-guidelines 1-8 and score-worksheet 1. Text is legible and nothing is clipped. Tables, logs, figures (including the recast Q27 figure), numbering, cross-references, answer bubbles and response space are sound. The explanations are written for students and agree with the key. Observations, no deduction:
- The Q23-26 set's log sits on page 8 and Q26 on page 9. These are facing pages and carry a continuation marker.
- On Section II response pages 7, 9, 10, 14 and 15 the last ruled line sits close to the footer rule, as in round 1.
- The opus-r1-06 nit above.

**C9 Other: 99.** I ran `make setup && make check` in this worktree:
- `make setup`: locked sync ok.
- `ruff`: passed.
- `pytest`: 4,855 passed, 27 skipped.

The gate step then stopped at its first command, `apcy guard`, which listed the 14 PDFs my container render had just written to the gitignored `build/exam-2/pdf` and `build/review-bundle`. That is an artifact of the review render, not of the commit. On a clean `git archive` export of 925ca60, `apcy guard` passed. I then ran the other 21 registered gates in order in this worktree, and each exited 0:
- `study lint`, `study coverage --require-full`, `study run-examples`
- `validate` (fixtures, samples and drills), `draft gate`, `verify study/drills`
- `study drills --check`, `study index --check`, `drills generate --check`
- `frq gate`, `framework check`, `compile fx-mini`
- `registry check`, `lint safety`, `lint style` (warnings only on fx-verify fixtures)
- `dupes`, `verify exams/fixtures`, both `blueprint check` runs, `council check`

`build/exam-2/hashes.json` and `pages.json` were byte-identical before and after the gates. I recounted every advertised README count from the records, and all match. Identifiers are in the exam-2 namespace, addresses are in private or documentation ranges, and the domains are `.test`. One defect is still open: opus-r1-07 (Q60 and S1 place names).

## Coverage

Read in full:
- Booklets: all 66 rendered pages as 150 dpi PNGs, plus the pdftotext of all seven PDFs. Section I 1-20 and Section II 1-19 were read before any key.
- Records: the 11 changed `items/q*.yaml` and `frq.yaml`; for C3 and C7, the options, keys and option_evidence of all 60 records; `README.md`, `page-proof.md` and `manifest.yaml` for exam-2; `build/exam-2/hashes.json`, `key.csv` and `pages.json`; `build/dupes.md` and `build/leaks.md`.
- Diff: `git diff f7e59cae 925ca60 -- exams/exam-2`.
- Specs and docs: `docs/drafting/review-brief.md`; `specs/framework/skills.yaml`; the clean framework index entries for the changed items' LOs and EKs; `specs/calibration.yaml` avoid lists; `tools/apcy/council.py` (round and coverage rules); `registry/gates.txt`.
- Reviews: my round 1 report `reviews/exam-2/opus-r1.md` (opened after the solves were saved) and `reviews/exam-2/ledger.yaml`. There is no `reviews/exam-2/disputes.md`.

Not read or not done:
- The 49 unchanged items were not re-solved. They carry over at unchanged hashes (P34). Their records were read only for the whole-exam criteria.
- `layout.yaml` and the stimulus files were not read as records; their rendered output was inspected on every page.
- The CED, `bluebook-refs/`, `clones/` and `audits/` were not opened (P1).

## Ledger entry

The round below is appended to `reviews/exam-2/ledger.yaml`. It has 12 covered items (the 11 changed items at their current hashes, and frq by frq_hash), the 8 round 1 findings restated, and 66 `pages` rows copied from `build/exam-2/pdf/pages.json`. `reviews/exam-2/hashes-opus-r2.json` is a copy of `build/exam-2/hashes.json`.

```yaml
- stage: opus
  reviewer_model: claude-opus-5-5
  date: '2026-12-20'
  exam_hash: 86ad41b0ab1d6c1bf617abc37acbb589aca2328978014392b2496a1638dda71e
  scores:
    '1': 100
    '2': 100
    '3': 100
    '4': 100
    '5': 100
    '6': 100
    '7': 100
    '8': 100
    '9': 99
    overall: 99
  covered_items:
  - id: exam-2-q04
    hash: 76914663e2e6dbe357559a75c0fae8d1e11defa1858777f3450b61aad9d7d5ff
    full_solve: true
  - id: exam-2-q07
    hash: f79a42ae934d098c92fd2fbc98b71740272e6a5ef06f5c6b29a1c80ac75c19a4
    full_solve: true
  - id: exam-2-q22
    hash: 7155416aae3046d3cd8b5156decfd6455012c2ce88e6ae581735567f22f4c042
    full_solve: true
  - id: exam-2-q26
    hash: 53abdbd8b4702c02988a4aaa9a624ea66b3b5b5f1a85b0a1d7bf4ed4d18bb98a
    full_solve: true
  - id: exam-2-q27
    hash: a0d0ca63765842667a277ffbb4ceeb176272745723914c75f4d65f79daf46909
    full_solve: true
  - id: exam-2-q29
    hash: 14ab8ec89c039828c6cdd4625c53659e7baec6befe86179c60fb3c147fb84d6b
    full_solve: true
  - id: exam-2-q34
    hash: 36ba15d2bc96e8df5e79327273986a4cde651097eb1963b08ccf1c70702fc7d2
    full_solve: true
  - id: exam-2-q42
    hash: bf96adac74d7e2ca6ea38e7c42c68073c93bcefb546d6c431772d8319e738ce4
    full_solve: true
  - id: exam-2-q53
    hash: 64a7d67d99e155b83290b92bb6c7745042d7715b522ae3cf9babcf232cf4817c
    full_solve: true
  - id: exam-2-q59
    hash: 04ea17332c9854df176ec87d0e4758c6c3c0a07f2fa89d439045c1ad18952bb2
    full_solve: true
  - id: exam-2-q60
    hash: 999c02fe2eb266d4b464219ce6561e877b58ba483c6b8d063706db0b60bd2be4
    full_solve: true
  - id: frq
    hash: 914727d928bb467b41002e6b2714d140756df405b2a7772c839f955da147e570
    full_solve: true
  findings:
  - id: opus-r1-01
    status: fixed
    item: exam-2-q26
    criterion: '2'
    summary: "Q26 now asks how a log monitor identifies the account that used the new administrator rights, which fits skill 3.A."
  - id: opus-r1-02
    status: fixed
    item: exam-2-q21
    criterion: '7'
    summary: "Full crossed 2x2 option sets fell from 17 to 9 of 60 (Q16, Q21, Q23, Q31, Q37, Q39, Q42, Q52, Q56), with no two consecutive."
  - id: opus-r1-03
    status: fixed
    item: exam-2-q39
    criterion: '7'
    summary: "Keys on the 9 remaining crossed items are A3 B2 C3 D1, which is no longer a detectable skew against D."
  - id: opus-r1-04
    status: fixed
    item: frq
    criterion: '8'
    summary: "The S1 site map now renders under the label MAP (variant: map)."
  - id: opus-r1-05
    status: fixed
    item: exam-2-q42
    criterion: '8'
    summary: "Q42's explanation is one paragraph and its option rows are plain sentences in the form's style."
  - id: opus-r1-06
    status: fixed
    item: exam-2-q59
    criterion: '8'
    summary: "Q59's rows now name the selector or change in words, and the command and modes are set in code type."
  - id: opus-r1-07
    status: open
    item: exam-2-q60
    criterion: '9'
    summary: "Q60 now describes a second Dewbasket orchard but still puts its radio uplink at the ridge pump house and a switch in the shed, the names FRQ S1 uses for the first orchard's buildings."
  - id: opus-r1-08
    status: fixed
    item: exam-2
    criterion: '9'
    summary: "The README and page-proof.md now frame the A4 proof as the historical 99ed1e2 build and point to the council reports for later pages."
  report: reviews/exam-2/opus-r2.md
  pages:
  - document: section-i.pdf
    page: 1
    sha256: da0901f1bc16a019805503129712aaeb6935e94a6b4f33615128534bd69b2a91
  - document: section-i.pdf
    page: 2
    sha256: 9eb8a41737710de4b91b2008ca25abd837876bdbc7071fa80f0b263f7b2233ce
  - document: section-i.pdf
    page: 3
    sha256: 0bd29475d837ae30118abc1c2b37590b7600c06415f3ea2539524c2eeb76b4a4
  - document: section-i.pdf
    page: 4
    sha256: 344a5ed8fa9f730bc5d35c9d16f2ba74038ad305375291529c1e84d2e9e28da9
  - document: section-i.pdf
    page: 5
    sha256: e7c27ce14c9abdebf7ad582c98db3e34cdbcb53f6f75a1903975e65c3de879cd
  - document: section-i.pdf
    page: 6
    sha256: e3081a8ea5d46ebbc6f3df630e4d6cbbb7f34feb4f948fbc4398e482fe8b9535
  - document: section-i.pdf
    page: 7
    sha256: 835b8ba744552e44505e398c04c6e520554d4cead3b1ffb95b4c5010ffafacc7
  - document: section-i.pdf
    page: 8
    sha256: 59fcb0d45678017764e7ffd86e68e260b113ce6f6c5a5ba1b0994e4a47402efd
  - document: section-i.pdf
    page: 9
    sha256: 6bfc1039dbba353ecc6575ba6da1104fe43d35117184cad9d51f55a9eeaa9c84
  - document: section-i.pdf
    page: 10
    sha256: 69d082c3966863f68191f0496ba7ac9a1a2c9f497af65a439d94fe2bf66d64d9
  - document: section-i.pdf
    page: 11
    sha256: b341ef49ef75cb727518f516aaa63b34dcdc85a27b512cb096329360cc636827
  - document: section-i.pdf
    page: 12
    sha256: 0560fa213bb2d20e848bb1cef00c9b230eaa28cf4e584800cb24427e28ecfb68
  - document: section-i.pdf
    page: 13
    sha256: 6be846cfe1f91d8ecc261152fa8559a71f57e455405e124c6da23f6bf9593fb8
  - document: section-i.pdf
    page: 14
    sha256: debd1e35de8ba18f53724a48c2973e9780ac5a6bf464b3a755a81fb45c15a98e
  - document: section-i.pdf
    page: 15
    sha256: f1ca7c00a90c785a2822edf7bc49aebb7a388bce8f555a2ef875ad903764370c
  - document: section-i.pdf
    page: 16
    sha256: 5488f22ae2de4e6a6ca23394f88331837399ff6fd8c8bb392f918bc141f791ac
  - document: section-i.pdf
    page: 17
    sha256: 815cf6282addd3bd7dbcdadd9ef4e0a6f8be1bcf002dac59ce5e29ba2f1f1a0b
  - document: section-i.pdf
    page: 18
    sha256: 5ae61cd13ff04f1501aa5a892778ee5f5b2fc75d8c14c60dfca838dc278d747e
  - document: section-i.pdf
    page: 19
    sha256: e7627a89361e1cd87562ea393d020e319445400c7860a20fc5e7ff0a3912eb49
  - document: section-i.pdf
    page: 20
    sha256: ee26d8b029ec12ce623fc0eca86410947e8f2f54f248a44351b938283c591439
  - document: section-ii.pdf
    page: 1
    sha256: a79fa16a52925f9040200f5952d0023869b4a9abd90d85276716f8978bda9b3b
  - document: section-ii.pdf
    page: 2
    sha256: 9d2ece903b3a4138ecef807b86e59592e66ace67add1d3350a0063ce6e4002d0
  - document: section-ii.pdf
    page: 3
    sha256: e9117994b1452dba263e19a56f2b2ed93cebb913ec730338b4a1dc969ed06ceb
  - document: section-ii.pdf
    page: 4
    sha256: 1bda1f3b91b781b2357b690606b46fb10c809fdd2ac3a3c84361371b3325fa35
  - document: section-ii.pdf
    page: 5
    sha256: bfba433be862f83ee72b1c91af0c31dd76c62418ca8696e581ab970ab1a220ee
  - document: section-ii.pdf
    page: 6
    sha256: deba94059bafe07c4c75ac7eda093272277c7bb9259e77a2ab61190daffa187d
  - document: section-ii.pdf
    page: 7
    sha256: 8635d2301a0667cf3983d8e6c3b3307511eb59337436ee61f6ef3493bf7cb7f9
  - document: section-ii.pdf
    page: 8
    sha256: bf63faddd1423cc9488176ff154e461c05bc8417b69625d7f8e23e00f556a1ac
  - document: section-ii.pdf
    page: 9
    sha256: b8d77137313baae4a41a83fc9c76ce33185ae086890dec340cdd9cd02773df6c
  - document: section-ii.pdf
    page: 10
    sha256: 11a472f85d4f0a753adee159f77fecc1c2f808f99c7684ec6a8955982768b13d
  - document: section-ii.pdf
    page: 11
    sha256: 432592ebbc856abc5482759e4901bac0682208116acb4db864d3853f905df084
  - document: section-ii.pdf
    page: 12
    sha256: 0c104d73eb53eb8a7b306116fc67f8ca87dfeef32387a8921d140b10cec81373
  - document: section-ii.pdf
    page: 13
    sha256: 35e26cf419f94b8e2d53c2dcd76e3ed3cb63d80238aa830e3b2d5fca14d9245b
  - document: section-ii.pdf
    page: 14
    sha256: 0e9217b284cbe82365a87e09d6f0eead96d333e6b94bf9f9e8adda751cb21149
  - document: section-ii.pdf
    page: 15
    sha256: 7094cba0c90be9e5eca7aaeb0bfc1feb78b3fe73a4b432aa15f2d5e871d4a1fa
  - document: section-ii.pdf
    page: 16
    sha256: 618758096206db9ab90c23c0c095d6aa2797a408625634676658a38783ae520e
  - document: section-ii.pdf
    page: 17
    sha256: 518a28583ecaa9f2a2e3ad5fe9f533fb612c6e42bef1ffdd01400baa0b697ef7
  - document: section-ii.pdf
    page: 18
    sha256: 32de26b63748ab7cd0de2d6f62b26767b3acd19846c16b2f9b1f438a26f66c33
  - document: section-ii.pdf
    page: 19
    sha256: c4bba143ae835255bb7175b30df55117e58294a8ddedd38a7d6d0bc76b030840
  - document: answer-sheet.pdf
    page: 1
    sha256: 6e0bec6669870a2eeb24f8d90cc77cc3d467fee2ca551ac8175f75c19c6e7f99
  - document: answer-key.pdf
    page: 1
    sha256: ed9cbf8a2e0511c0b595f1467ca208c454ac689ebf93823055f049147015eaed
  - document: answer-key.pdf
    page: 2
    sha256: b0f414f034162dafbae3be856a9473330e32d32e52793c1452e139df6bc7a9de
  - document: explanations.pdf
    page: 1
    sha256: f77ca8517113a2c5e0443b40fea865cdd4b34753106c4542048d690425f8554a
  - document: explanations.pdf
    page: 2
    sha256: cda4c310c40e2ea75909923f6aabf41692e919761ace87bb249ff311a761b860
  - document: explanations.pdf
    page: 3
    sha256: 3fe073a004bc1b45410d3e2043711cb955117d80d38f285f7d883630871f0681
  - document: explanations.pdf
    page: 4
    sha256: d6c203a89173722427752af8e115d6c6f489370efa43fed1175ee7be4fd7efb2
  - document: explanations.pdf
    page: 5
    sha256: e580839eb659f31d0258b713bdbff4647d0733733b60232b7e2f78358061f4c8
  - document: explanations.pdf
    page: 6
    sha256: 98ac632a731a6e83660237d509267e3277607999e974ea69c151daf1caa184a7
  - document: explanations.pdf
    page: 7
    sha256: 01281f95e9196735c0be92d41a956f3119b862bede42cf1b2bb17662bbf95706
  - document: explanations.pdf
    page: 8
    sha256: 9616d198efe1bfe0e1aee810f85c9d1a265007216803e2e7ec0937a9d09f38d9
  - document: explanations.pdf
    page: 9
    sha256: b69a67d81566d2facc3425dcb3ffd063ef8d65f538137e16c20e77bc57bc3fce
  - document: explanations.pdf
    page: 10
    sha256: cd1da9d3d52b4214b4e0c616dbb7a7a15e018184e2d1b874d6e6d3350a7fc18c
  - document: explanations.pdf
    page: 11
    sha256: 2ac015409b41567955413dc40cca1294c57bcb0ed4c42700f0e571fea3eb26f5
  - document: explanations.pdf
    page: 12
    sha256: 9e1a3473a42719fa604a97cc5bec3a67080f88489dd5e5626ea36539be6f806a
  - document: explanations.pdf
    page: 13
    sha256: 00ac1c5e03699232a4bcbfd6f4f107eb066cf9ecc501c18ad1b28782f92f1e5b
  - document: explanations.pdf
    page: 14
    sha256: 94f9615c17cd7369dbcbcc925e77422e4011344ba0857737b7d95172195bc797
  - document: explanations.pdf
    page: 15
    sha256: d5d6d9b191c189af93b7ad87141f493ccba7c19661e8aceda9f4a4e52e86f4c8
  - document: scoring-guidelines.pdf
    page: 1
    sha256: 7e0eb6209e71b65af769dcd3199f999f7ffe897232bfb699853d486d112dd47f
  - document: scoring-guidelines.pdf
    page: 2
    sha256: 1cc064e83f6074ad18c5cb4f39d6284f7be9e52bf223092e52d9a155acf9e3f3
  - document: scoring-guidelines.pdf
    page: 3
    sha256: e013628b0d41e6b31f84d592d2e0c6f15ba311a241dac98b9b4159771f676f38
  - document: scoring-guidelines.pdf
    page: 4
    sha256: d1549e9f413c493cdf6bc255fdd025d85cdbe9ee809d0f4815b2287047d68905
  - document: scoring-guidelines.pdf
    page: 5
    sha256: cfa2761691e80083363f440e57e4c4a112a82028a57d1ff9893947e523cc78f4
  - document: scoring-guidelines.pdf
    page: 6
    sha256: 8eca641839e167c83b328a3623bcad6bd7326ed7ed430e41d0442ae2992a0c5a
  - document: scoring-guidelines.pdf
    page: 7
    sha256: 35e81e3a0c4c2b84536a3724a871514fd3eb2029fdb0a64eda1de7251a2709de
  - document: scoring-guidelines.pdf
    page: 8
    sha256: e315261279ea06c60bc13064f63a060f8bf480e22156961ce3feca7e685d7949
  - document: score-worksheet.pdf
    page: 1
    sha256: 4fd14d23c4e00c1df63fbee47b9c5333b084577b94f837003d4d0e17f9723b38
```
