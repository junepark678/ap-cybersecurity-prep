# Exam 2 Opus review, round 1

## Header

| Field | Value |
|---|---|
| Exam | exam-2 |
| Stage | opus |
| Round | 1 |
| Reviewer model | claude-opus-5-5 |
| Date | 2026-12-19 |
| exam_hash | `9640ff6f099d208641057a1de7735edebef41177d198074357a65179fe61c8ec` |
| Scope | full (q01-q60, frq, 67 pages) |
| Source | frozen export `W=/home/june/.cache/proof2opus.kEnA3g`, `src/` at commit f7e59caeec0256008b160ea914ae5df6fc9bdc27 (`W/commit`) |
| Review brief | `docs/drafting/review-brief.md`, sha256 ddc09a47...eddd27, equal to `review_brief_sha256` in `W/verified-scope.json` |

**Blind solve and freeze (P9, P10).** I solved all 60 questions and wrote answers to all 14 written criteria from the public student PDFs in `src/build/review-bundle/exam-2/opus` before opening any key, explanation, scoring guideline or author record. The solves were frozen read-only at **2026-12-19T14:50:02Z** (UTC) in `build/opus-r1/frozen/`. Before the freeze I opened only the clean framework index, the drafting docs and the student booklets and their page images. The frozen hashes were rechecked when this report was written (`sha256sum -c`, all OK):

| Frozen file | sha256 |
|---|---|
| `solve-table.yaml` | `a62c3be1c8a085b5820eff933a7f99fb6b9ed3e1919641f935864ba3a00a164f` |
| `frq-responses.md` | `c5e79dcef9fb79e6d7d5ba361ba72e56b36e6185103d97635cc244af669514e6` |
| `tentative-scores.md` | `fa2872396c25fe2319429c7498c399d5d63c8f027aa7c8e6d4803d9cd3dfa301` |
| `frozen-at.txt` | `246223afc2dabd66e396414f6a0051630f783e5ad6c611aab4b05c524f1730fb` |

`tentative-scores.md` recorded, before keys: FRQ self-score 14/14 under my own reading, answer distribution A15 B15 C15 D15, and two concerns to check after the key (Q47, the S1 map).

## Solve table

My answers equal `build/exam-2/key.csv` on all 60 questions. The rationale behind each answer is in the frozen `solve-table.yaml`.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 1 | exam-2-q01 | `9d0a062c09d1` | A | A | yes | agree | - |
| 2 | exam-2-q02 | `c423d0c10310` | C | C | yes | agree | - |
| 3 | exam-2-q03 | `c0276e25fb37` | A | A | yes | agree | - |
| 4 | exam-2-q04 | `70107ae43489` | A | A | yes | agree | opus-r1-02, opus-r1-03 |
| 5 | exam-2-q05 | `4ac2b90c5781` | C | C | yes | agree | - |
| 6 | exam-2-q06 | `cd0c8dd66580` | C | C | yes | agree | - |
| 7 | exam-2-q07 | `0ea2147afa3f` | B | B | yes | agree | opus-r1-02, opus-r1-03 |
| 8 | exam-2-q08 | `7ef946e99a2c` | C | C | yes | agree | - |
| 9 | exam-2-q09 | `152c6634a272` | D | D | yes | agree | - |
| 10 | exam-2-q10 | `596e69d51cdd` | A | A | yes | agree | - |
| 11 | exam-2-q11 | `1a69f4339cc2` | D | D | yes | agree | - |
| 12 | exam-2-q12 | `4ffebeba35ed` | A | A | yes | agree | - |
| 13 | exam-2-q13 | `f19a880f3f09` | B | B | yes | agree | - |
| 14 | exam-2-q14 | `e83ee68ec216` | A | A | yes | agree | - |
| 15 | exam-2-q15 | `f6a0c17f5135` | C | C | yes | agree | - |
| 16 | exam-2-q16 | `2de1fff15e6f` | B | B | yes | agree | opus-r1-02, opus-r1-03 |
| 17 | exam-2-q17 | `b33a0f1442fb` | D | D | yes | agree | - |
| 18 | exam-2-q18 | `1fd3d4d8d8ba` | D | D | yes | agree | - |
| 19 | exam-2-q19 | `6337b52f60e7` | A | A | yes | agree | - |
| 20 | exam-2-q20 | `e4fd216f5cba` | D | D | yes | agree | - |
| 21 | exam-2-q21 | `636c062b70c1` | C | C | yes | agree | opus-r1-02, opus-r1-03 |
| 22 | exam-2-q22 | `c39816ea6134` | C | C | yes | agree | opus-r1-02, opus-r1-03 |
| 23 | exam-2-q23 | `ae596031d32b` | B | B | yes | agree | opus-r1-02, opus-r1-03 |
| 24 | exam-2-q24 | `eefb74e9ffe9` | B | B | yes | agree | - |
| 25 | exam-2-q25 | `c36d8315044d` | C | C | yes | agree | - |
| 26 | exam-2-q26 | `d4d0ac26bd89` | B | B | yes | agree | opus-r1-01, opus-r1-02, opus-r1-03 |
| 27 | exam-2-q27 | `0654aab21753` | B | B | yes | agree | opus-r1-02, opus-r1-03 |
| 28 | exam-2-q28 | `f0c72f1abeb2` | A | A | yes | agree | - |
| 29 | exam-2-q29 | `dc4b7e9163bd` | A | A | yes | agree | opus-r1-02, opus-r1-03 |
| 30 | exam-2-q30 | `60e799474b53` | D | D | yes | agree | - |
| 31 | exam-2-q31 | `acca21643376` | C | C | yes | agree | opus-r1-02, opus-r1-03 |
| 32 | exam-2-q32 | `fe9d591940c9` | A | A | yes | agree | - |
| 33 | exam-2-q33 | `47ed025fd483` | D | D | yes | agree | - |
| 34 | exam-2-q34 | `c80a2adb0012` | C | C | yes | agree | opus-r1-02, opus-r1-03 |
| 35 | exam-2-q35 | `1fa8b957df02` | B | B | yes | agree | - |
| 36 | exam-2-q36 | `df6451688c78` | C | C | yes | agree | - |
| 37 | exam-2-q37 | `9881afc06800` | A | A | yes | agree | opus-r1-02, opus-r1-03 |
| 38 | exam-2-q38 | `0a2cc0fc0aaa` | B | B | yes | agree | - |
| 39 | exam-2-q39 | `ac7fd69575dc` | D | D | yes | agree | opus-r1-02, opus-r1-03 |
| 40 | exam-2-q40 | `c55ecaf17189` | C | C | yes | agree | - |
| 41 | exam-2-q41 | `ca29da33d350` | D | D | yes | agree | - |
| 42 | exam-2-q42 | `eb09ff773196` | A | A | yes | agree | opus-r1-02, opus-r1-03, opus-r1-05 |
| 43 | exam-2-q43 | `8fa2bc9688af` | B | B | yes | agree | - |
| 44 | exam-2-q44 | `a7c895394803` | D | D | yes | agree | - |
| 45 | exam-2-q45 | `05b7644414e9` | B | B | yes | agree | - |
| 46 | exam-2-q46 | `91286bd4ff23` | B | B | yes | agree | - |
| 47 | exam-2-q47 | `34809436c775` | D | D | yes | agree | - |
| 48 | exam-2-q48 | `ece1854ed86a` | A | A | yes | agree | - |
| 49 | exam-2-q49 | `bc8c8172255e` | D | D | yes | agree | - |
| 50 | exam-2-q50 | `761cd67736bd` | D | D | yes | agree | - |
| 51 | exam-2-q51 | `79d597379455` | D | D | yes | agree | - |
| 52 | exam-2-q52 | `30612613033d` | C | C | yes | agree | opus-r1-02, opus-r1-03 |
| 53 | exam-2-q53 | `9b8ed3de7a60` | A | A | yes | agree | opus-r1-02, opus-r1-03 |
| 54 | exam-2-q54 | `c9d319812194` | C | C | yes | agree | - |
| 55 | exam-2-q55 | `f5698191962c` | C | C | yes | agree | - |
| 56 | exam-2-q56 | `bd9f496047f9` | A | A | yes | agree | opus-r1-02, opus-r1-03 |
| 57 | exam-2-q57 | `2676b34e37d6` | B | B | yes | agree | - |
| 58 | exam-2-q58 | `8fb1e679752e` | B | B | yes | agree | - |
| 59 | exam-2-q59 | `31413950a54b` | B | B | yes | agree | opus-r1-06 |
| 60 | exam-2-q60 | `a9a7cd34ebe8` | D | D | yes | agree | opus-r1-07 |
| FRQ | frq | `7bfc383fabc7` | frozen `frq-responses.md` | scoring guidelines | yes | agree | opus-r1-04 |

Agreement: 60/60.

**FRQ parts.** Points are my frozen response's score, out of the part's points, before and after reading the scoring guidelines.

| Part | Points | Before | After | My response (frozen) |
|---|---|---|---|---|
| A(i) | 1 | 1 | 1 | Radio jamming of zone 41 (north block). All 14 links lost in about three seconds (S2 rows 3-5); 0 of 14 linked, 56 rejoin attempts, 0 succeeded (row 9). Zone 42 stayed 12 of 12 and the self-test passed. |
| A(ii) | 1 | 1 | 1 | North block. Measure signal strength and noise floor on the sensors' channel with a spectrum analyzer during the outage. A strong unauthorized signal or raised noise explains the loss. |
| B(i) | 1 | 1 | 1 | 10.52.60.25 to TCP 8443: rules 1 and 2 miss, rule 3 (10.52.0.0/16) matches, so Allow by rule 3. Breaks S1 row 8, which admits only 10.52.8.0/28. |
| B(ii) | 1 | 1 | 1 | Change rule 3's source to 10.52.8.0/28. Maintenance addresses still match rule 3. Other sources fall to rule 4 and are denied. |
| C(i) | 1 | 1 | 1 | Credential stuffing. One address, 10.52.60.37, tries the five S5 usernames once each. nleto fails (password changed in July), icorso's password is correct but the token is missing, koren is accepted (same password). |
| C(ii) | 1 | 1 | 1 | S4 row 9: koren accepted from 10.52.60.37, a staff-wireless address outside the maintenance addresses used for every prior success. |
| C(iii) | 1 | 1 | 1 | No. icorso's method is password plus a physical token. Row 8 shows the password correct but no token, and only an accepted sign-in opens a session. |
| D(i) | 1 | 1 | 1 | WPA3 (at least WPA2-AES) instead of original WPA; individual staff authentication or a secret passphrase not displayed at the counter. |
| D(ii) | 1 | 1 | 1 | Before: 25 other sensors (11 south, 14 north). After: only the other 11 south-block sensors, because the gateway forwards nothing between blocks. |
| D(iii) | 1 | 1 | 1 | Ridge pump house 10.52.30.0/24; subnetting puts pump control on a separate subnet from the sensors. |
| E(i) | 1 | 1 | 1 | nleto is in fieldcal, so the group class rw- applies: read and write. That breaks S1 row 13 (read only). |
| E(ii) | 1 | 1 | 1 | Least privilege: only the right to view delivery times. |
| E(iii) | 1 | 1 | 1 | `chmod 640 calibration.csv` |
| E(iv) | 1 | 1 | 1 | otern can read and write, because otern owns the file and the owner class (rw-) applies. |
| **Total** | **14** | **14** | **14** | |

I recomputed the computed FRQ results by hand (rule 6.4). The S3 verdict for 10.52.60.25 on TCP 8443 is Allow by rule 3. With the mode 640 the owner has rw-, the group r-- and others ---, which meets S1 rows 12-14. The worksheet arithmetic was checked: 37 correct and 9 points gives 62.45%.

## Scores

| Criterion | Score | Findings that lowered it |
|---|---|---|
| 1 Item correctness | 100 | - |
| 2 Framework alignment and calibration | 96 | opus-r1-01 |
| 3 Distractor quality and answer spotting | 100 | - |
| 4 Novelty and leakage | 100 | - |
| 5 Whole-exam construction | 100 | - |
| 6 FRQ and scoring guidelines | 100 | - |
| 7 Diversity inside the exam | 96 | opus-r1-02, opus-r1-03 |
| 8 Presentation | 97 | opus-r1-04, opus-r1-05, opus-r1-06 |
| 9 Other findings | 96 | opus-r1-07, opus-r1-08 |
| Overall | 96 | lowest of 1-9 |

## Findings

### opus-r1-01

- **Criterion:** 2
- **Severity and deduction:** Major, -4
- **Location:** `exams/exam-2/items/q26.yaml` field `skill`; Section I page 9 (set Questions 23-26), Question 26
- **Rule:** Content rule 2.5; C2 item 1 (the decision traces to the action in its skill letter); brief P14 lists "A skill tag that misstates the task" as Major
- **Finding:** Q26 is tagged 3.A, "Recognize ways of watching over systems and say how they reveal an attack." The stem asks "Which account trail shows that someone obtained and then used elevated privileges in the same signed-in session?" The student matches session 46 and session 47 across the sign-in and access rows of the shared log to tell which user's trail holds the login, the admin grant and a restricted change. The record's own explanation opens "Follow the session numbers across the sign-in and access records." That is examining digital evidence to find an attack and say what kind it is, skill 3.D. The task never asks the student to recognize a monitoring method or say how it reveals the attack. The form's other 3.A items do ask that: Q11 (what a NIPS can do), Q45 (why opening a decoy stands out) and Q56 (what the AI monitor's labels mean). Q25, which reads the same log for an out-of-hours sign-in, is tagged 3.D. The LO (4.4.A) and EKs (4.4.A.3, 4.4.A.6) fit the item. Only the skill letter is wrong.
- **Opened to verify:** items/q26.yaml (skill, stem, option_evidence, explanation); the shared stimulus for Questions 23-26 on Section I page 9 at 150 dpi; specs/framework/skills.yaml entries 3.A and 3.D; EKs 4.4.A.3 and 4.4.A.6 in the unit-4 index; skill tags of Q11, Q25, Q45 and Q56.
- **Candidate fix:** Re-slot Q26 as 3.D. Category 3 would then be 3.A 3, 3.B 3, 3.C 5, 3.D 6 of 17, which still meets the 15% letter floor (3 of 17 is 17.6%). Alternatively, keep 3.A and recast the stem so the student says how the records reveal the elevation, for example which logged field ties the grant to the later change.
- **Status:** open

### opus-r1-02

- **Criterion:** 7
- **Severity and deduction:** Minor, -2
- **Location:** Section I, Questions 4, 7, 16, 21, 22, 23, 26, 27, 29, 31, 34, 37, 39, 42, 52, 53, 56 (options in `exams/exam-2/items/q*.yaml`)
- **Rule:** C7 (formulaic or interchangeable options and runs of identical work, read even when the counts pass)
- **Finding:** Seventeen items (28% of Section I) build their options in the same way. Two binary claims are crossed, and each value appears in exactly two options. Examples: Q21 SHA-1 or SHA-256 crossed with binary or hexadecimal; Q22 disclosure likely or unlikely crossed with access kept or lost; Q27 east or west crossed with full or reduced power; Q53 clean desk or device locking crossed with paperwork or a signed-in computer. Q10, Q33, Q40 and Q43 use a half-crossed version. The items cluster: Q21, Q22 and Q23 run consecutively, then Q26 and Q27, then Q52 and Q53. The set Q23-Q26 uses the template twice. Each item is sound alone, and none breaks a count gate. But in more than a quarter of the form the student repeats the same routine: settle one half, then the other. C7 asks for exactly this kind of repetition to be flagged.
- **Opened to verify:** Extracted the options of all 60 records and classified each option set. Checked the runs against the rendered Section I pages 2-20.
- **Candidate fix:** Recast four to six of these items with single-claim options. Start with one item in each run, for example Q22, Q27 and Q53, so that no two consecutive items share the template.
- **Status:** open

### opus-r1-03

- **Criterion:** 7
- **Severity and deduction:** Minor, -2
- **Location:** Keys of Questions 4, 7, 16, 21, 22, 23, 26, 27, 29, 31, 34, 37, 39, 42, 52, 53, 56 (`build/exam-2/key.csv`)
- **Rule:** C7 (key letters do not follow content patterns); content rule 3.7 sets keys by planned_key, so the fix runs through the plan
- **Finding:** Across the 17 crossed-option items the keys are A 6, B 5, C 5, D 1. Only Q39 is keyed D. Across the other 43 items D is the key 14 times. With a 25% base rate, one D or fewer in 17 draws has a probability of about 5%. A student who notices the crossed format can drop D on those items, and the per-letter count gate (15 each) cannot see this.
- **Opened to verify:** build/exam-2/key.csv cross-tabulated against the template classification behind opus-r1-02. The keys equal my frozen answers on all 60 items.
- **Candidate fix:** Give two or three of the crossed items a D key through their slots' planned_key, with compensating moves elsewhere so the 15-per-letter and run limits still hold. Recasting items under opus-r1-02 would also reduce the skew.
- **Status:** open

### opus-r1-04

- **Criterion:** 8
- **Severity and deduction:** Minor, -1
- **Location:** section-ii.pdf page 1, source S1 (`frq.yaml` S1 block of `type: code`)
- **Rule:** C8 (legibility, labels and references on every rendered page)
- **Finding:** The ASCII site map of Dewbasket Orchards is headed "CODE", which is the block type, in the same style as the "TABLE" label below it. The S1 paragraph says "On the map, an address range beside an area's name ..." and inventory row 5 says "See the site map". A student is pointed to a map that is labelled as code. The map itself is aligned and legible.
- **Opened to verify:** section-ii-01.png at 150 dpi; frq.yaml S1 blocks.
- **Candidate fix:** Render this block with a map label or a caption such as "Site map" (a `variant` or caption on the block). Keep the monospaced body.
- **Status:** open

### opus-r1-05

- **Criterion:** 8
- **Severity and deduction:** Minor, -1
- **Location:** explanations.pdf page 11, Question 42 (`items/q42.yaml` explanation and option_evidence)
- **Rule:** Content rule 6.5; C8 (explanations are student-facing and agree with the records)
- **Finding:** The Q42 entry has a second prose paragraph ("B claims impact fell ... C treats ... D makes both mistakes") that discusses each distractor. The per-option rows below it then repeat that analysis. The rows also differ from every other explanation in the document: they use semicolon chains and parentheticals such as "(likelihood down)" and "(impact unchanged)", and the prose ends "so Reedmarsh is accepting it (A)." The result is the longest entry in the document, with nothing new in its second half. The content is correct.
- **Opened to verify:** explanations-11.png at 150 dpi; items/q42.yaml explanation and option_evidence; the other 59 entries on explanations pages 1-15.
- **Candidate fix:** Drop the second prose paragraph and rewrite row A as one or two plain sentences, matching the other entries.
- **Status:** open

### opus-r1-06

- **Criterion:** 8
- **Severity and deduction:** Minor, -1
- **Location:** explanations.pdf page 15, Question 59 rows A, C and D, and the prose paragraph
- **Rule:** C8 (legibility); content rule 6.5
- **Finding:** Row A reads "a selects owner, group and others, so the owner pumptech would also lose x." Row C begins "-rx removes ...", and row D reads "o selects others alone ...". Each sets a chmod class letter or mode in ordinary body type at the start of a sentence. The prose paragraph also sets "chmod go-x pump.sh", "rwxr-xr-x" and "rwxr--r--" as plain text, while the options on the same item render commands in code type. A student can work them out, but "a selects" and "o selects" read as an article and a stray letter.
- **Opened to verify:** explanations-15.png at 150 dpi; items/q59.yaml explanation and option_evidence; the Q59 options as rendered in Section I page 21.
- **Candidate fix:** Set the tokens, modes and command in code type, or rephrase, for example "The class a selects owner, group and others ...".
- **Status:** open

### opus-r1-07

- **Criterion:** 9
- **Severity and deduction:** Minor, -2
- **Location:** Section I page 21, Question 60 (`items/q60.yaml`, scenario orchard-internet-links); section-ii.pdf page 1, S1 map and inventory rows 1-6; also Question 22 ("main office")
- **Rule:** C9 item 4 (a defect no earlier criterion holds). Content rule 5.2 covers only the sources of one scenario, and these are two scenarios of the same organization.
- **Finding:** Q60 says Dewbasket Orchards "has two independent internet connections, an office line and a backup radio link at the ridge pump house" and that "the shed connects to the office through a local switch." FRQ S1 shows the same organization differently. The internet router shed-edge sits in the orchard irrigation shed, with rainpost on a filtered segment "reachable from the internet". The ridge pump house holds only the pump controller, tank-probe and a dedicated switch cabled to dew-hub. No office or radio uplink appears. Q22 also places a "main office" at Dewbasket. No key changes: Q60 is decided by its own stem, and Section I is closed before Section II opens. But in one sitting the student meets two contradictory networks for one named orchard. Under the S1 picture, Q60's distractor C (the shed switch) would sit beside an internet exit.
- **Opened to verify:** items/q60.yaml and items/q22.yaml stems; frq.yaml S1 paragraph, map and inventory; section-ii-01.png and the Section I page 21 image at 150 dpi; registry/scenarios.yaml exam-2 namespace.
- **Candidate fix:** Move Q60 to an exam-2 organization that does not appear in Section II, for example Spiralfin Hatchery with its own sites. Or rewrite Q60's sites so they agree with S1.
- **Status:** open

### opus-r1-08

- **Criterion:** 9
- **Severity and deduction:** Minor, -2
- **Location:** `exams/exam-2/page-proof.md` (table and SHA256SUMS digest); `exams/exam-2/README.md` line 6 link
- **Rule:** C9 item 1 (every advertised count recounted from the files)
- **Finding:** The page proof states that section-i.pdf has 20 pages, so its table totals 66 pages. It also gives the A4 SHA256SUMS digest be01756c... for build 99ed1e2. The current build at f7e59cae has 21 Section I pages and 67 pages in all (confirmed by pdfinfo, pages.json and verified-scope.json), and its inventory digest is d5e292e4.... The proof's coverage table therefore does not include Section I page 21 or the current images. The exam README still presents it as the A4 page proof.
- **Opened to verify:** page-proof.md; README.md line 6; pdfinfo of build/exam-2/pdf/section-i.pdf; pages.json; sha256 of out/SHA256SUMS against verified-scope pdf_inventory_sha256.
- **Candidate fix:** Refresh page-proof.md at the current build. Or label it as covering 99ed1e2 only and drop the README's present-tense link.
- **Status:** open

## Criterion notes

What each score rests on, beyond the findings above.

**C1 Item correctness: 100.** All 60 answers matched the key at the frozen hashes. I solved each question from the booklet before reading its key. For the 14 script-verified items (`exam.log`: verify ok, 14 script-verified and 46 conceptual), I recomputed every computed key by hand, including Q16 (4,000 and 3,500 against 5,900 and 6,000), Q24 (seven saved hashes), Q52 (14% and 220 MB against 10% and 250 MB), Q54 (first match over the .20 to .31 ranges) and Q56 (3,500,000 records, 8,939 labels, 22 flagged). For each `kind: none` item I confirmed the decision needs judgment from the printed facts. Every stimulus agrees with itself. The FRQ sources agree across S1 to S6: clocks run forward, addresses keep their roles, the S3 rule order gives the verdicts the guidelines state, the S5 rows match the S4 outcomes, and the S6 modes match the register. The Q60 and FRQ disagreement is a cross-scenario realism defect that changes no key, so it is recorded under C9 (opus-r1-07).

**C2 Alignment: 96.** I built the LO and EK trace for all 60 items. Each key depends on a fact in a tagged EK. Rule 2.7 holds: Q21's retirement of SHA-1 rests on 4.2.A.4, Q47's choice of hybrid on 3.5.C.3, Q57's fileless malware on 4.1.B.3, Q11's NIPS on 3.5.A.3, and Q8's named-only VLAN EK (3.3.A.3) is tested only for recognition. Each LO is used once, and units are 6/10/14/14/16. Skill categories are 20/23/17, and every letter meets the 15% floor (3.B needs at least 1 and has 3). Difficulty is 14 easy, 32 medium and 14 hard, which matches the slots. AI-support items are Q31, Q33 and Q56, all output-review and all true of the item. One skill tag misstates its task (opus-r1-01). I also checked Q35 (2.D, recording the exported public key from an RSA export transcript, EK 5.4.C.3) and Q21 (2.D, recording a replacement hash setting). Both fit "put mitigations into place and keep a record of them" closely enough, so neither is recorded.

**C3 Distractors: 100.** I tried every option in its stem. Each distractor fails for a reason the printed text makes decidable, and `option_evidence` is true of the text for all 60 records. The 15/15/15/15 keys, longest run 3, two runs of 3 and planned_key placement match `keys check --complete ok` (`exam.log`). The key is the unique longest option on only 4 of 60 items. No option length-ratio warnings were raised for exam-2 (`make.log` lint style). `judgment` flags match the stems. The only gate mismatch was Q46, a regex false positive on "first" in "first eight characters". Objection considered on Q47 (judgment false, no runner_up): B (anomaly with a baseline) is the nearest distractor because a small climate-control network suggests steady traffic. But the stem states no steady-traffic or budget condition, and it states irreplaceable loss, which 3.5.C.3 ties to hybrid. The record's misconception tag for B is `budget-rule-misapplied`. B is decidably wrong, so no finding.

**C4 Novelty and leakage: 100.** I compared all 60 fingerprints with `specs/calibration.yaml` `avoid.mcq`. The nearest pairs are Q2 (classify DNS poisoning from a name-record log) against avoid Q14 (classify ARP poisoning from an ARP log), which differ in concept; Q1 and Q54 against avoid Q04 (trace a rule swap), which differ in shape and direction; Q59 against Q02 (translate to octal), which differs in shape; and Q46 against Q05 (infer a collision), which differs in shape and concept. None matches. The FRQ (orchard sensor gateway; credential stuffing and jamming) is not the `avoid.frq` device and attack pair (Linux web server; online password attack and directory traversal). Every set reads in isolation, and I searched both sections for leaks. Section II reuses Section I names (icorso, otern, rotation.txt, moisture.log, rainpost and others) but gives away no Section I answer, and Section I closes before Section II. `make.log` dupes reports "385 items, 70 FRQ parts; 0 failing, 0 waived, 0 reported, 0 leak candidates". `page-proof.md` says the leak scan found no candidates. Limitation: `build/dupes.md` and `build/leaks.md` are not in the frozen export, so I relied on the logged counts, which list no pair and no candidate to read.

**C5 Whole-exam construction: 100.** Directions, counts, timings, weights and the key grid match `specs/exam-format.md` and `blueprint-rules.md`. The 16 set questions are in 5 sets (17-19, 23-26, 31-33, 39-41, 48-50), all between positions 15 and 55. The stimulus mix recounts exactly to the README: command-output 4, config-table 8, figure 4, log 14, message-document 10, stem-only 20. The estimated time is 3,976 s (limit 4,400 s), and the reading load is 6,064 words (range 5,500 to 7,000). The first 8 items are easy or medium, and the quarters hold 3, 3, 4 and 4 hard items. The FRQ follows the 2/2/3/3/4 split of ruling R3, and the README calls the R6 values project assumptions. Gate results recorded from the supplied logs: `validate`, `verify`, `blueprint conform --complete` (with the batch notice "1 of 5 exams: reading-load mean not checked"), `keys check --complete`, `compile` and `compile --check`, `blueprint check` twice, and `frq gate` (exam-2 passes, 2 script-verified and 12 judgment-only).

**C6 FRQ: 100.** I wrote and froze all 14 responses before reading the guidelines, and each earns its point under the guidelines (14/14 before and after). Every scored behaviour is asked for in its prompt. Cited rows hold their evidence. Criteria are independent. Eight scorer notes state the independence explicitly. Examples: A(i) "Score independently of A(ii)", B(i) "Use the original rules regardless of B(ii)", D(iii) "Score independently of D(ii)", and the Write part graded "against S1 and S6 directly, regardless of earlier answers". The model responses earn every point, and each earn and no-earn example falls on the right side. Valid alternatives are credited: D(iii) accepts "network segmentation" (the index's "segment, also called a subnet"), and D(i) accepts MAC filtering, which the index lists as a join restriction. The Write command `chmod 640 calibration.csv` gives exactly rows 12-14 and sets no execute bit. Assessed LOs and skills equal the union of the parts' values, all in categories 2 and 3.

Cross-form FRQ checks against the frq.yaml files of exams 1, 3, 4 and 5 (the P21 collision fields) found no repeats:

| Field | Exam 2 | Others |
|---|---|---|
| Device | orchard sensor gateway | station print server, render workstation, survey laptop, database host |
| Password attack | credential stuffing | online guessing, spraying, offline dictionary, rainbow table |
| Second attack | jamming | ransomware, trojan, evil twin, SQL injection |
| Firewall failure | over-broad source range | shadowed deny, reversed direction, wrong port, missing allow |
| Permission task | numeric mode for owner rw and group r | remove other write, grant owner execute, owner-only key, add group write |

**C7 Diversity: 96.** I grouped the items by LO, task shape, evidence kind, direction, scenario and misconception. LOs are all distinct. Task shapes are spread (choose, explain, infer, evaluate, compare, trace, classify, apply-rule, locate, predict, prioritize, document). There are three firewall-order decisions (Q1 placing a final deny, Q54 predicting a shadowed deny, and FRQ B fixing an over-broad allow), and each asks for a different decision. Risk ratings span high (Q10, Q40), moderate (Q49) and low (Q34), with different evidence. The repeated crossed-option template (opus-r1-02) and the key-letter skew that goes with it (opus-r1-03) are the two defects.

**C8 Presentation: 97.** I inspected all 67 pages at 150 dpi. Legibility, clipping, breaks, tables, logs, figures (Q15, Q27, Q37, Q51), row labels, numbering, cross-references and answer space are sound. The explanations are student-facing, contain no production notes, and agree with the records and the key. Observations without deduction:
- Section II response pages 7, 9, 10, 14 and 15 (three-line prompts) end the last ruled line about 22 px above the footer rule.
- In S2, row 11 wraps early after "queued reading".
- The Q9 explanation row C ("Saving records content.") is a fragment.

**C9 Other: 96.** Results taken from the supplied logs: `make check` (ruff passed; pytest 4745 passed, 27 skipped), `guard`, `registry check`, `lint safety`, `lint style` (warnings only on the fx-verify fixtures), `validate`, `compile` (`make.log`, `guard.log`), the offline render check (0 failures twice, `offline.log`), the release fixture (`fixture.log`: node release-no-python 12 pass, 5 exam hashes, 35 PDFs) and the pilot render (`pilot.log`, exam-1 only, all PASS). The README commands ran in their stated context per `exam.log`, and `test_exam_readme` passed 7 tests with a clean diff. I recounted every advertised count in `exams/exam-2/README.md` from the records, and all match. Identifiers come from the exam-2 namespace; addresses are private or documentation ranges and domains are `.test`. Content is introductory and defensive, and no College Board, Bluebook or AP mark appears in the student PDFs. Observation: the exam-2 namespace deliberately shares one cast (otern, icorso, nleto, rweiss and others) across six organizations, so the same people appear at Cinderbay, Oatspire and Dewbasket. Rule 5.4 allows this because it restricts only sharing across exams, so I took no deduction. It does make opus-r1-07 easier for a student to notice.

## Coverage

Read in full:
- Booklets and page images. All 67 pages viewed as 150 dpi PNGs from `src/build/exam-2/pdf/images`: section-i 1-21, section-ii 1-19, answer-sheet 1, answer-key 1-2, explanations 1-15, scoring-guidelines 1-8, score-worksheet 1. I also read the pdftotext of every bundle PDF.
- Inventory checks:
  - The bundle PDFs in `build/review-bundle/exam-2/opus` are byte-identical to `build/exam-2/pdf`.
  - `sha256sum -c out/SHA256SUMS` passed for 7 PDFs, 67 PNGs, pages.json and render-check.json.
  - pdfinfo page counts are 21/19/1/2/15/8/1.
  - The pages.json (document, page) set equals the verified-scope pages.
- Records: all 60 `items/q*.yaml`, `frq.yaml`, `manifest.yaml`, `README.md` and `page-proof.md` for exam-2, plus `build/exam-2/hashes.json` and `key.csv`. The shared stimuli were read as rendered in the booklet.
- Specs and docs:
  - `docs/drafting/review-brief.md`, `content-rules.md` and `blueprint-rules.md`.
  - `specs/exam-format.md`, `specs/framework/skills.yaml` and the unit-1 to unit-5 index (LO, EK and classification lookups for every item).
  - `specs/calibration.yaml` (avoid lists), `registry/scenarios.yaml` (exam-2 namespace), `schemas/review-ledger.schema.json` and the round checks in `tools/apcy/council.py`.
- Evidence: `W/verified-scope.json`, `W/build-evidence.json` and `W/commit`, and the logs guard, make, offline, exam, fixture and pilot. The build-evidence log hashes match. The extra log sha256 values are exam.log f2a8b42e...51db, fixture.log 95a1b188...1d76 and pilot.log 3ac55f26...b4c1d7.

Not read or not done:
- `reviews/` and `audits/` were not opened, as instructed.
- No gate was re-run (no uv or make, to keep writes inside `build/opus-r1`). Gate results come from the supplied logs.
- `build/dupes.md` and `build/leaks.md` are absent from the export (see C4).
- `layout.yaml` and the separate stimulus files were not read as records. Their rendered output was inspected on every page.
- The repository root `README.md` commands were not run. The supplied logs cover make setup and check.

## Limitations

1. The export has no `.git`. I could not confirm that the spec files are byte-identical to clean-room certification commit 13f1685 (`docs/clean-room/wall-log.md`). `framework check` passed per `make.log`.
2. Gates were not re-run. Every gate result above comes from the supplied logs, whose hashes I checked.
3. `build/dupes.md` and `build/leaks.md` are missing (see C4).
4. The sha256 values in pages.json are not the PNG file hashes, and I did not determine their method. They are copied verbatim into the ledger round's `pages`, and the PNGs and pages.json are covered by the verified `SHA256SUMS`.
5. The batch reading-load mean is not checked at single-exam scope (the `blueprint conform` notice). It belongs to the batch review.
6. The ledger round's report path is `reviews/exam-2/opus-r1.md`, as instructed. This report sits at `build/opus-r1/opus-r1.md` and must be copied there before `apcy council check` can pass the `report` check.
7. Stage order is not checked. `council check` requires an earlier astra round with every score 100 on the same exam hash and page inventory, and I did not open `reviews/` to confirm one exists.

## Ledger entry

The bare round below is also written to `build/opus-r1/round.yaml`. It has 61 covered items, 8 findings and 67 pages, and it passed a structural check against `schemas/review-ledger.schema.json` and the round rules in `tools/apcy/council.py` (see the validation note at the end).

```yaml
stage: opus
reviewer_model: claude-opus-5-5
date: "2026-12-19"
exam_hash: 9640ff6f099d208641057a1de7735edebef41177d198074357a65179fe61c8ec
scores:
  "1": 100
  "2": 96
  "3": 100
  "4": 100
  "5": 100
  "6": 100
  "7": 96
  "8": 97
  "9": 96
  overall: 96
covered_items:
  - {id: exam-2-q01, hash: 9d0a062c09d159f219526998be9675e8622be7da91cdf6e854b45a2043f4941d, full_solve: true}
  - {id: exam-2-q02, hash: c423d0c1031013ed40f6e299e409616af4d9fea855419f3c9b52edfdac7a3915, full_solve: true}
  - {id: exam-2-q03, hash: c0276e25fb37a897e0f933566f2133764431177e255cfc436316c94fe6f488e4, full_solve: true}
  - {id: exam-2-q04, hash: 70107ae434890bceed70aff7a79c1c1f07e77c5e6d978175c88c7a8c24b54e90, full_solve: true}
  - {id: exam-2-q05, hash: 4ac2b90c57810643af4997e5674c60df765bd51e7e621e63a654742ea8b1342c, full_solve: true}
  - {id: exam-2-q06, hash: cd0c8dd66580740103fd8b0d68cad276c9297c4276d74c31d0a5b78199d41e2c, full_solve: true}
  - {id: exam-2-q07, hash: 0ea2147afa3f27271b75cdfbf4876e35ce260525ad19376500cd32ea3a4805ab, full_solve: true}
  - {id: exam-2-q08, hash: 7ef946e99a2cd520ebc08ff193f1cff1170418cf175d02f0dfa6404b2c2b123b, full_solve: true}
  - {id: exam-2-q09, hash: 152c6634a272caecbf8e66b3e3d992e3d2fcc98ba32ee21e1c498caf4b76f50f, full_solve: true}
  - {id: exam-2-q10, hash: 596e69d51cdd6cd3e60cb5e7d350659cdedef59f24cfb17ce668e865e9e0cdc6, full_solve: true}
  - {id: exam-2-q11, hash: 1a69f4339cc2f6d4fecbbcf3d701854292c572b69e3f9b3057c0e2ff0b9e7abf, full_solve: true}
  - {id: exam-2-q12, hash: 4ffebeba35edff3dc7b8a57aaf0d2c898e43d578aea817505a7cbd1075a1d961, full_solve: true}
  - {id: exam-2-q13, hash: f19a880f3f09169325ff59265a5a003ac3ba891d8b40ca46e2418cf917aa6240, full_solve: true}
  - {id: exam-2-q14, hash: e83ee68ec216ed4f2d50c6aa55d710d6b631f7eecbc2ed2197d9ea5484f2f415, full_solve: true}
  - {id: exam-2-q15, hash: f6a0c17f51358e0d6e67f348d2bd03bcab3e6473710bba0b003c764099ea7133, full_solve: true}
  - {id: exam-2-q16, hash: 2de1fff15e6f773075ea38e4e30fab3cd54110797ccf8444a4d1e3fa72e0a5e3, full_solve: true}
  - {id: exam-2-q17, hash: b33a0f1442fb5824e6c5685adbeeacabc6883ebd335d3823575284a7e66b7e90, full_solve: true}
  - {id: exam-2-q18, hash: 1fd3d4d8d8ba80884bdd6257c04ea3675d7da19ed9c4f2f6c4bb9e8c628e4985, full_solve: true}
  - {id: exam-2-q19, hash: 6337b52f60e7e7910cc376655a82437bb97987c4f2e4643eecc61556d4c417e5, full_solve: true}
  - {id: exam-2-q20, hash: e4fd216f5cbad588e76c122eeebc810c4f80cdb97bed1a8376776f2940262eb5, full_solve: true}
  - {id: exam-2-q21, hash: 636c062b70c120eb270385499fe18e19a71ce81c25190c231830795bbc6e8591, full_solve: true}
  - {id: exam-2-q22, hash: c39816ea6134e565a91841bff178a28481e1fae7de140fa242f5923faa4e26a0, full_solve: true}
  - {id: exam-2-q23, hash: ae596031d32b77cb05f9504eb8e9a3f1a94105b3e7653ef6408fc52805359acc, full_solve: true}
  - {id: exam-2-q24, hash: eefb74e9ffe9aee5631abd0d26318ce7300313e94c32e6c2cfaa35aa34a42cbe, full_solve: true}
  - {id: exam-2-q25, hash: c36d8315044ded991e810301ccc179231c5d30bf8b945b30a24a7dcb4fd0e9ce, full_solve: true}
  - {id: exam-2-q26, hash: d4d0ac26bd89a8af562ec6ef208ee25164e670713c12cd1891f455734bf32743, full_solve: true}
  - {id: exam-2-q27, hash: 0654aab2175354b74f5f2839b3e32f652c13e1168ea796f35b60e67406264861, full_solve: true}
  - {id: exam-2-q28, hash: f0c72f1abeb2d2f9644eb133bdb1bc1065e1bb833ec01a9075674a30a630fe2d, full_solve: true}
  - {id: exam-2-q29, hash: dc4b7e9163bd9ba61443d95303a7a3e1c95066b3e6d5c361eb36c13b72c6a76e, full_solve: true}
  - {id: exam-2-q30, hash: 60e799474b530aa9e6621b0ad9d0606dae4a23f2193e2fbbd73062c6b6a64037, full_solve: true}
  - {id: exam-2-q31, hash: acca21643376a449604ff2d4933e48faf3ac070f77fb665bcdba9485943b5b84, full_solve: true}
  - {id: exam-2-q32, hash: fe9d591940c9b97997c43c1c8f1f94edd0daa750c98c4c97329ad1bd3127fec5, full_solve: true}
  - {id: exam-2-q33, hash: 47ed025fd4837f079f349c397e63dc5bfd630814b3c7d6e7df66154c729fd88e, full_solve: true}
  - {id: exam-2-q34, hash: c80a2adb00123ac472b2dd6fc213ff2c12a2f18178daa455662ee973a01801c4, full_solve: true}
  - {id: exam-2-q35, hash: 1fa8b957df021cd28b7a8fb61c473e78bcaeae2a592585437fb600c48ba0fdfb, full_solve: true}
  - {id: exam-2-q36, hash: df6451688c78d644e31f16db6be32640e1af923c07b83b94dc9253e309b8716c, full_solve: true}
  - {id: exam-2-q37, hash: 9881afc0680009c325c2d55627d43d31b44ac92f9109510895647ddcf4db08de, full_solve: true}
  - {id: exam-2-q38, hash: 0a2cc0fc0aaae9907df8712ff0514c9c1ace3c15bf88ed81461eb8fa538f581d, full_solve: true}
  - {id: exam-2-q39, hash: ac7fd69575dc6cd3e003bbec7d9a8ac823ff4592204debdbebca62ac66622e96, full_solve: true}
  - {id: exam-2-q40, hash: c55ecaf17189bfcf6e263361a03472d7c8e4f82231b4a3b794714687eee0697e, full_solve: true}
  - {id: exam-2-q41, hash: ca29da33d350dab468d2a641e646edc04da028f3e9f52edff60c25235cdcb576, full_solve: true}
  - {id: exam-2-q42, hash: eb09ff773196dafdfed7173cb00a8342acbdac41669ab81e8aec106164f11919, full_solve: true}
  - {id: exam-2-q43, hash: 8fa2bc9688afe30b3551e8b1fd3ce18bfc5e194729e2c21dfb1025669b125f27, full_solve: true}
  - {id: exam-2-q44, hash: a7c895394803755fa8abc3ff256127900d4d69a4ba186c21ec2e5cc7d90487ff, full_solve: true}
  - {id: exam-2-q45, hash: 05b7644414e99c968b1c7c99e24291df8cb02112ed429e849b3ba62f80df55fb, full_solve: true}
  - {id: exam-2-q46, hash: 91286bd4ff2398845941937b1505163df46efa645c9cd4f6ad6646362f6f0b95, full_solve: true}
  - {id: exam-2-q47, hash: 34809436c77527e6f3881a4efa0d5641df28b5bcab0a989e4536e5aea6429697, full_solve: true}
  - {id: exam-2-q48, hash: ece1854ed86a2f96e4824570179ad006f59e701b525e4cfe70dd6508c1dcf3a6, full_solve: true}
  - {id: exam-2-q49, hash: bc8c8172255e991647619a60ea331a66b2b5d3a4eb4e9a792b6600db1a5aad02, full_solve: true}
  - {id: exam-2-q50, hash: 761cd67736bda21f758e7870b8eae8d3467cef696493da033dc33b5688418da3, full_solve: true}
  - {id: exam-2-q51, hash: 79d5973794552379782d6043a2f140f37fa6ea9268240756e45c506b984c6a9a, full_solve: true}
  - {id: exam-2-q52, hash: 30612613033df61ef0eca84d2f324929b0f88ea4228c008d2c76a23ecd95eb1d, full_solve: true}
  - {id: exam-2-q53, hash: 9b8ed3de7a60283015da061595f36ebed68814ad55cf5600ad95ec8175895d0e, full_solve: true}
  - {id: exam-2-q54, hash: c9d31981219436e27e1fbc13975e7e7e8f00c4876af348f2d1ed61cc8314e79a, full_solve: true}
  - {id: exam-2-q55, hash: f5698191962ca1e33ca325bea72b6f44688c1f365c05dd2e95d18712129cdce3, full_solve: true}
  - {id: exam-2-q56, hash: bd9f496047f9c5ce45376339bf97c8992eef742e9694974d84b8d2dc1327dd82, full_solve: true}
  - {id: exam-2-q57, hash: 2676b34e37d64ed6c5135802e436a7a1b5ebc57e86f409b1073b11df87774e48, full_solve: true}
  - {id: exam-2-q58, hash: 8fb1e679752e133eac85072608f9a01b176e71a381d9243a3a6ef2ef486fc507, full_solve: true}
  - {id: exam-2-q59, hash: 31413950a54b23767b2daf499ba05832264700ad109e9ea1cbc284113c570333, full_solve: true}
  - {id: exam-2-q60, hash: a9a7cd34ebe846b2563a60c535c65ed198a627ebe48cfd04838556ec3f737db7, full_solve: true}
  - {id: frq, hash: 7bfc383fabc7452660149efd5dfe2d2bcd53a9a480a5fc6210652947eb677453, full_solve: true}
findings:
  - {id: opus-r1-01, status: open, item: exam-2-q26, criterion: "2", summary: "Skill 3.A misstates Q26, which asks the student to trace session ids through sign-in and access records (3.D)."}
  - {id: opus-r1-02, status: open, item: exam-2-q21, criterion: "7", summary: "17 of 60 MCQs use one 2x2 crossed-option template, with runs at Q21-Q23, Q26-Q27 and Q52-Q53."}
  - {id: opus-r1-03, status: open, item: exam-2-q39, criterion: "7", summary: "Key letter follows the crossed-option format: D keys only Q39 among the 17 crossed items, against 14 of the other 43."}
  - {id: opus-r1-04, status: open, item: frq, criterion: "8", summary: "The S1 site map renders under the block label CODE, though the source and row 5 call it the map."}
  - {id: opus-r1-05, status: open, item: exam-2-q42, criterion: "8", summary: "Q42's explanation covers distractors B-D twice and departs from the form's explanation style."}
  - {id: opus-r1-06, status: open, item: exam-2-q59, criterion: "8", summary: "Q59's explanation rows open with the bare symbolic tokens a, -rx and o in body type, so they read as broken prose."}
  - {id: opus-r1-07, status: open, item: exam-2-q60, criterion: "9", summary: "Q60 gives Dewbasket Orchards an office line and a pump-house radio uplink; FRQ S1 puts its internet router in the shed and shows no office or radio link."}
  - {id: opus-r1-08, status: open, item: exam-2, criterion: "9", summary: "exams/exam-2/page-proof.md, linked from the exam README as the A4 page proof, describes build 99ed1e2: Section I 20 pages, 66 in all."}
report: reviews/exam-2/opus-r1.md
pages:
  - {document: section-i.pdf, page: 1, sha256: da0901f1bc16a019805503129712aaeb6935e94a6b4f33615128534bd69b2a91}
  - {document: section-i.pdf, page: 2, sha256: 77f581c5fc6bc945f61af432f856b7609d78a43ca59acac34342e07d5b3c444e}
  - {document: section-i.pdf, page: 3, sha256: 9516f4917819018cc520a86a5ba8147b2489b2f3abbf3c010d9ccca54726025e}
  - {document: section-i.pdf, page: 4, sha256: cec8edf41b419f30865de8a8265614ff90c52b869e720300830f99d943a33035}
  - {document: section-i.pdf, page: 5, sha256: 16bd70aeb6f9903169357fc945ab170a3fe2458ed4299fb01b6cac4a76c6465c}
  - {document: section-i.pdf, page: 6, sha256: 69e2cc96c4e2c645c8a7dd0ccb02449b08d296b2b6922aff15abadf5e2db951f}
  - {document: section-i.pdf, page: 7, sha256: bd5d4338d82f9434763abf0ab842621918a4effd4f7ef6c2117877d15cdc8512}
  - {document: section-i.pdf, page: 8, sha256: 23d6f9cdace34d325a6c239d3611ba6639f70c3bf9f5b6452d1f80d1454d6de2}
  - {document: section-i.pdf, page: 9, sha256: b0666e9c2efc859fcbd61aef3450a886ab884d133c25a8110fddebba1291d7b4}
  - {document: section-i.pdf, page: 10, sha256: 2953494f1998d933cfac0585e01d153da060ecc6540869a6f5951854e52c6042}
  - {document: section-i.pdf, page: 11, sha256: 238de353d6ed99e1298166140b3674596dac1f44bf87ab9aed1dc8c164736b4b}
  - {document: section-i.pdf, page: 12, sha256: 0d93bfdfcee93e0f123b3ed080c67905146b1f2e0502bc74f562e8120dabafb6}
  - {document: section-i.pdf, page: 13, sha256: 7a6584f894bc541e9de4e6210f71207702fbaa02a3bcb2f566f28c5030eccbd6}
  - {document: section-i.pdf, page: 14, sha256: c5276561179001233e2ac55e65c043b053dfe730885a8d55fefae757335c4e34}
  - {document: section-i.pdf, page: 15, sha256: 198f1fc3a88741c3baf64a557c6bfdeb951faa39d9521cbe39eafaecdb8eaa3c}
  - {document: section-i.pdf, page: 16, sha256: 994d22e800a1001f8355f8fa7a942c578ad509d6819fa9b5c5a2d3458193ca30}
  - {document: section-i.pdf, page: 17, sha256: 0aa2b23bd754088134f7d7e11b9ffda85cbfa3b362efd34e5620dd90325b775b}
  - {document: section-i.pdf, page: 18, sha256: 09a87f9a7d9ccd859471063b768452fde10419cd50719bb3b4c6542bbb50fa8d}
  - {document: section-i.pdf, page: 19, sha256: dd6aa19baf65ca90be7d5d23d3d25819a6629912274981ebf6ed89dd8862694b}
  - {document: section-i.pdf, page: 20, sha256: 2f9770a5d6f7731d0cf4665450969c9668ac48fafeacff60adae34b639bb4a59}
  - {document: section-i.pdf, page: 21, sha256: ce3c5766cf2c7427bd1daa5ab80c0ef9e143fbfd1e2890dc1accb219ba671ccc}
  - {document: section-ii.pdf, page: 1, sha256: 2bb5724cd4d671bc9c8fefa6c3d646df3d7fc42379c74d930e51ebfba0e1a411}
  - {document: section-ii.pdf, page: 2, sha256: 9d2ece903b3a4138ecef807b86e59592e66ace67add1d3350a0063ce6e4002d0}
  - {document: section-ii.pdf, page: 3, sha256: e9117994b1452dba263e19a56f2b2ed93cebb913ec730338b4a1dc969ed06ceb}
  - {document: section-ii.pdf, page: 4, sha256: 1bda1f3b91b781b2357b690606b46fb10c809fdd2ac3a3c84361371b3325fa35}
  - {document: section-ii.pdf, page: 5, sha256: bfba433be862f83ee72b1c91af0c31dd76c62418ca8696e581ab970ab1a220ee}
  - {document: section-ii.pdf, page: 6, sha256: deba94059bafe07c4c75ac7eda093272277c7bb9259e77a2ab61190daffa187d}
  - {document: section-ii.pdf, page: 7, sha256: 8635d2301a0667cf3983d8e6c3b3307511eb59337436ee61f6ef3493bf7cb7f9}
  - {document: section-ii.pdf, page: 8, sha256: bf63faddd1423cc9488176ff154e461c05bc8417b69625d7f8e23e00f556a1ac}
  - {document: section-ii.pdf, page: 9, sha256: b8d77137313baae4a41a83fc9c76ce33185ae086890dec340cdd9cd02773df6c}
  - {document: section-ii.pdf, page: 10, sha256: 11a472f85d4f0a753adee159f77fecc1c2f808f99c7684ec6a8955982768b13d}
  - {document: section-ii.pdf, page: 11, sha256: 432592ebbc856abc5482759e4901bac0682208116acb4db864d3853f905df084}
  - {document: section-ii.pdf, page: 12, sha256: 0c104d73eb53eb8a7b306116fc67f8ca87dfeef32387a8921d140b10cec81373}
  - {document: section-ii.pdf, page: 13, sha256: 35e26cf419f94b8e2d53c2dcd76e3ed3cb63d80238aa830e3b2d5fca14d9245b}
  - {document: section-ii.pdf, page: 14, sha256: 0e9217b284cbe82365a87e09d6f0eead96d333e6b94bf9f9e8adda751cb21149}
  - {document: section-ii.pdf, page: 15, sha256: 7094cba0c90be9e5eca7aaeb0bfc1feb78b3fe73a4b432aa15f2d5e871d4a1fa}
  - {document: section-ii.pdf, page: 16, sha256: 618758096206db9ab90c23c0c095d6aa2797a408625634676658a38783ae520e}
  - {document: section-ii.pdf, page: 17, sha256: 518a28583ecaa9f2a2e3ad5fe9f533fb612c6e42bef1ffdd01400baa0b697ef7}
  - {document: section-ii.pdf, page: 18, sha256: 32de26b63748ab7cd0de2d6f62b26767b3acd19846c16b2f9b1f438a26f66c33}
  - {document: section-ii.pdf, page: 19, sha256: c4bba143ae835255bb7175b30df55117e58294a8ddedd38a7d6d0bc76b030840}
  - {document: answer-sheet.pdf, page: 1, sha256: 6e0bec6669870a2eeb24f8d90cc77cc3d467fee2ca551ac8175f75c19c6e7f99}
  - {document: answer-key.pdf, page: 1, sha256: ed9cbf8a2e0511c0b595f1467ca208c454ac689ebf93823055f049147015eaed}
  - {document: answer-key.pdf, page: 2, sha256: b0f414f034162dafbae3be856a9473330e32d32e52793c1452e139df6bc7a9de}
  - {document: explanations.pdf, page: 1, sha256: c43306972e6cfcc652c6c498eb6adbbd750cf3fbaa294ce8257204d370be3f07}
  - {document: explanations.pdf, page: 2, sha256: 651d2550f8c9b25291d1444136841ec4fa5e0d2e4fd7d7729b6d630b3f6547cd}
  - {document: explanations.pdf, page: 3, sha256: 3fe073a004bc1b45410d3e2043711cb955117d80d38f285f7d883630871f0681}
  - {document: explanations.pdf, page: 4, sha256: d6c203a89173722427752af8e115d6c6f489370efa43fed1175ee7be4fd7efb2}
  - {document: explanations.pdf, page: 5, sha256: e580839eb659f31d0258b713bdbff4647d0733733b60232b7e2f78358061f4c8}
  - {document: explanations.pdf, page: 6, sha256: 1a3a711823503ea621b02a37208524518953a1894918df3161d344023ec8a19a}
  - {document: explanations.pdf, page: 7, sha256: 501108736f9cb300849c8c7bd7985ed0beff1b8a1658533190e9d02f772787d1}
  - {document: explanations.pdf, page: 8, sha256: 16213125e03a2e8360876be27409067dd62e041d30573b98b095df15c8e8024c}
  - {document: explanations.pdf, page: 9, sha256: b7ce899cfece50a7d4f538413e1472d7ff22e241b59e675b8dff8d521e927439}
  - {document: explanations.pdf, page: 10, sha256: 08458dd9bf7f0ef4f0796d1c72bb92b1f90098ca1f1a8ebdf4b1cc9ba3e3b479}
  - {document: explanations.pdf, page: 11, sha256: 3c9d8975e691b09814ee6a4b446c50cefdbe2f2a147ece56f47601ff327e2d0d}
  - {document: explanations.pdf, page: 12, sha256: 41d0bd9b187614b9bc80d1e9f6b517a5391c54db06c881619030a19b1ffec18b}
  - {document: explanations.pdf, page: 13, sha256: faf745a07bfbc951b8a3b11159438b1ac7ef9fef3b8c0dcc736f1a34470875c4}
  - {document: explanations.pdf, page: 14, sha256: db6ded88930985e23d373c27559db0bf3d9c7910592c49ed43483d1f69a5f5d2}
  - {document: explanations.pdf, page: 15, sha256: 49e04017c3965749e922f05d4ba05251a8456d3b250ebbdf242485b9b208a3f4}
  - {document: scoring-guidelines.pdf, page: 1, sha256: 7e0eb6209e71b65af769dcd3199f999f7ffe897232bfb699853d486d112dd47f}
  - {document: scoring-guidelines.pdf, page: 2, sha256: 1cc064e83f6074ad18c5cb4f39d6284f7be9e52bf223092e52d9a155acf9e3f3}
  - {document: scoring-guidelines.pdf, page: 3, sha256: e013628b0d41e6b31f84d592d2e0c6f15ba311a241dac98b9b4159771f676f38}
  - {document: scoring-guidelines.pdf, page: 4, sha256: d1549e9f413c493cdf6bc255fdd025d85cdbe9ee809d0f4815b2287047d68905}
  - {document: scoring-guidelines.pdf, page: 5, sha256: cfa2761691e80083363f440e57e4c4a112a82028a57d1ff9893947e523cc78f4}
  - {document: scoring-guidelines.pdf, page: 6, sha256: 8eca641839e167c83b328a3623bcad6bd7326ed7ed430e41d0442ae2992a0c5a}
  - {document: scoring-guidelines.pdf, page: 7, sha256: 35e81e3a0c4c2b84536a3724a871514fd3eb2029fdb0a64eda1de7251a2709de}
  - {document: scoring-guidelines.pdf, page: 8, sha256: e315261279ea06c60bc13064f63a060f8bf480e22156961ce3feca7e685d7949}
  - {document: score-worksheet.pdf, page: 1, sha256: 4fd14d23c4e00c1df63fbee47b9c5333b084577b94f837003d4d0e17f9723b38}
```

### Validation note

`round.yaml` was checked with `python3 -I` against every constraint in `schemas/review-ledger.schema.json` (jsonschema is not installed in the system Python, so each constraint was checked by hand) and against the round rules in `tools/apcy/council.py`. The checks passed with no errors:
- Keys are only the allowed fields.
- The date is a string.
- Hashes are 64 lowercase hex characters.
- Score keys "1" to "9" are quoted, and overall equals the minimum of the nine.
- Each score equals 100 minus its findings' deductions, and every deduction is inside its severity band.
- There are 61 unique covered items, with hashes equal to `build/exam-2/hashes.json` (frq by `frq_hash`), all `full_solve: true`.
- There are 8 unique `opus-r1-NN` findings, with quoted criteria.
- The `pages` rows are identical to `build/exam-2/pdf/pages.json`: 67 unique (document, page) pairs.
- Every solve-table row matches the frozen answers and 12-character hashes.

`apcy council check` itself was not run. The frozen solve files rechecked OK after the report was written. No file outside `build/opus-r1/` changed: `SHA256SUMS`, `hashes.json` and the inventory digests still match `verified-scope.json`.
