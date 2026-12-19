# Exam 3 · Opus council review · round 1

## 1. Header

| Field | Value |
|---|---|
| Exam | exam-3 |
| Stage | opus |
| Round | 1 |
| Reviewer model | claude-opus-5-5 |
| Date | 2026-12-20 (local; work started 2026-12-19T14:57:59Z, freeze 2026-12-19T15:00:56Z) |
| exam_hash | `42170842a1880b2d2b096c465348382265189e436f2b1547ca2ee1e82c6990bf` |
| frq_hash | `58e39514a8a6c7afedaaa1296134c577770ca3351fc06f8db7c5bf84b57d3f61` |
| manifest_hash | `9e2d04a35fd4afef8c36a3ffcca1802d85c269ad5e508c995f4f812507b8e3ed` |
| Scope | `full`: 61 items (exam-3-q01 to exam-3-q60, frq) and all 67 pages of `build/exam-3/pdf/pages.json` |
| Source | Frozen export, commit `8951b765b52d236f794d3cfa88d97d97665839f0`. Brief sha256 `ddc09a47…` matches `review_brief_sha256` in verified-scope.json. |
| Inventory | `pdf_inventory_sha256` `e93c09d8178a5465b1ce98eda7a27da901e3ae2464b6cc14e8e7a34ab7125b79` equals sha256 of `out/SHA256SUMS`, and the 76 files listed there check OK |

### Freeze record (P6, independent solve)

I solved all 60 MCQs and wrote all 14 FRQ responses from the public student booklets only: `build/review-bundle/exam-3/opus/section-i.pdf`, `section-ii.pdf` and `answer-sheet.pdf`. Before opening anything else, I froze the timestamped hashes below. The items not opened before the freeze were the sealed folder, item records, key.csv, explanations, scoring guidelines, blueprints, verification output, ledgers and other reports. The frozen files are read-only.

| File (under `build/opus-r1/frozen/`) | sha256 |
|---|---|
| `mcq-solves.tsv` (60 answers, each with a full-solve flag and reasoning) | `b6369b09f4bc70079a13bc5c77be0d0d8a5999d8788eb1c09ea1b51fde11c253` |
| `frq-responses.md` (14 written responses) | `6ab72282e7ca42bb45e82807a638a64a41e78ea1ae361d7c58bdc36091a725ec` |
| `solve-table.yaml` (bundle solve table, filled) | `9f25089ad1ae5804122c1fdd8899ff2f0f03ad1c110e8f3414e9499dd9a241f7` |
| `tentative-scores.yaml` (FRQ points before guidelines) | `de33e364f1d41f3d7b3cd8f59ade6d35b706d6e493b35dbc6fdb4d75ae8163fa` |
| `FREEZE.yaml` (frozen_at_utc 2026-12-19T15:00:56Z, lists the four digests above) | `1159dc7a96b0c3443e58843fbfdb969026076faaf7808d7068929780a0256fb6` |

I re-hashed all five files after the review, and they are unchanged.

## 2. Solve table

All 60 frozen answers match `build/exam-3/key.csv` (key string `DAACBDDCDADDABABCCCBCAADADCBACCBDCBBCADDBDCCACBCDBBDAABDBAAB`). Each item hash below is the first 12 hex characters of the `hashes.json` value, and it also equals the value printed in the bundle solve table and a fresh `apcy hash`.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 1 | `exam-3-q01` | `e6fd3b67dd19` | D | D | yes | agree | - |
| 2 | `exam-3-q02` | `6ba809604dfe` | A | A | yes | agree | - |
| 3 | `exam-3-q03` | `ba700cd21396` | A | A | yes | agree | - |
| 4 | `exam-3-q04` | `fc49b6490b32` | C | C | yes | agree | - |
| 5 | `exam-3-q05` | `b5247edcc811` | B | B | yes | agree | - |
| 6 | `exam-3-q06` | `a2577af41e19` | D | D | yes | agree | - |
| 7 | `exam-3-q07` | `28447847c221` | D | D | yes | agree | - |
| 8 | `exam-3-q08` | `906e7838ab65` | C | C | yes | agree | - |
| 9 | `exam-3-q09` | `d34eab1eb964` | D | D | yes | agree | - |
| 10 | `exam-3-q10` | `6d0f369cb25b` | A | A | yes | agree | - |
| 11 | `exam-3-q11` | `9640f0d2c398` | D | D | yes | agree | - |
| 12 | `exam-3-q12` | `6efd687907d4` | D | D | yes | agree | - |
| 13 | `exam-3-q13` | `55c2f06bf046` | A | A | yes | agree | - |
| 14 | `exam-3-q14` | `20f075dbad45` | B | B | yes | agree | - |
| 15 | `exam-3-q15` | `15f731f60b53` | A | A | yes | agree | - |
| 16 | `exam-3-q16` | `988bf6d4ed59` | B | B | yes | agree | - |
| 17 | `exam-3-q17` | `9c01fef40dab` | C | C | yes | agree | - |
| 18 | `exam-3-q18` | `f1e04cd92667` | C | C | yes | agree | - |
| 19 | `exam-3-q19` | `3efbf1717c89` | C | C | yes | agree | opus-r1-02 |
| 20 | `exam-3-q20` | `71b1702114bd` | B | B | yes | agree | - |
| 21 | `exam-3-q21` | `2cc8d320388e` | C | C | yes | agree | opus-r1-02 |
| 22 | `exam-3-q22` | `17327de542e1` | A | A | yes | agree | - |
| 23 | `exam-3-q23` | `0ae8199eceb4` | A | A | yes | agree | opus-r1-01 |
| 24 | `exam-3-q24` | `64e505e3d693` | D | D | yes | agree | - |
| 25 | `exam-3-q25` | `bac680dbdc04` | A | A | yes | agree | - |
| 26 | `exam-3-q26` | `977d39e9cce6` | D | D | yes | agree | - |
| 27 | `exam-3-q27` | `577ce408513c` | C | C | yes | agree | - |
| 28 | `exam-3-q28` | `0d756d8f5909` | B | B | yes | agree | - |
| 29 | `exam-3-q29` | `c3047a3bda67` | A | A | yes | agree | - |
| 30 | `exam-3-q30` | `32ecd21b1566` | C | C | yes | agree | - |
| 31 | `exam-3-q31` | `10fff4b01b37` | C | C | yes | agree | - |
| 32 | `exam-3-q32` | `a47a293ef326` | B | B | yes | agree | opus-r1-02 |
| 33 | `exam-3-q33` | `1445b9e44394` | D | D | yes | agree | - |
| 34 | `exam-3-q34` | `4e03b49941cc` | C | C | yes | agree | - |
| 35 | `exam-3-q35` | `bf6802d30f33` | B | B | yes | agree | - |
| 36 | `exam-3-q36` | `685c0933eec9` | B | B | yes | agree | - |
| 37 | `exam-3-q37` | `b1ea93d11296` | C | C | yes | agree | opus-r1-02 |
| 38 | `exam-3-q38` | `a8dcb0e55368` | A | A | yes | agree | opus-r1-01 (style), opus-r1-02 |
| 39 | `exam-3-q39` | `9f06974d0350` | D | D | yes | agree | opus-r1-01 (style) |
| 40 | `exam-3-q40` | `2f41380596d9` | D | D | yes | agree | opus-r1-01 |
| 41 | `exam-3-q41` | `c39342ea1960` | B | B | yes | agree | - |
| 42 | `exam-3-q42` | `bc60ff4e8d72` | D | D | yes | agree | - |
| 43 | `exam-3-q43` | `393afd339647` | C | C | yes | agree | - |
| 44 | `exam-3-q44` | `aa3385f3fa3d` | C | C | yes | agree | - |
| 45 | `exam-3-q45` | `8ee39933a530` | A | A | yes | agree | - |
| 46 | `exam-3-q46` | `22982a4f3663` | C | C | yes | agree | - |
| 47 | `exam-3-q47` | `da0a9780834b` | B | B | yes | agree | - |
| 48 | `exam-3-q48` | `bc2efcc99eb2` | C | C | yes | agree | - |
| 49 | `exam-3-q49` | `30683c7096e2` | D | D | yes | agree | opus-r1-02 |
| 50 | `exam-3-q50` | `7710036f88ea` | B | B | yes | agree | - |
| 51 | `exam-3-q51` | `c2907fc3fec3` | B | B | yes | agree | - |
| 52 | `exam-3-q52` | `7c1e32784012` | D | D | yes | agree | - |
| 53 | `exam-3-q53` | `8242077513d1` | A | A | yes | agree | - |
| 54 | `exam-3-q54` | `53232dfa7b55` | A | A | yes | agree | - |
| 55 | `exam-3-q55` | `2003c2d6841a` | B | B | yes | agree | - |
| 56 | `exam-3-q56` | `8dbdd3b00fc6` | D | D | yes | agree | - |
| 57 | `exam-3-q57` | `8b46d90944f1` | B | B | yes | agree | - |
| 58 | `exam-3-q58` | `6831d98f161c` | A | A | yes | agree | - |
| 59 | `exam-3-q59` | `939d9aa60be5` | A | A | yes | agree | - |
| 60 | `exam-3-q60` | `698960082e95` | B | B | yes | agree | - |

### FRQ parts (frq, hash `58e39514a8a6…`)

Before = my points from my own reading of the prompt, frozen before I opened the guidelines. After = my points for the same frozen response, applying the printed scoring guidelines.

| Part | Points | Before | After | Note after reading the guidelines |
|---|---|---|---|---|
| A(i) | 1 | 1 | 1 | Name and build together, as one entry (S1 row 1); frame preview build 6 |
| A(ii) | 1 | 1 | 1 | Originals intact (S1 row 2) vs 14 replaced (S3 row 12); the block prevents spool from starting |
| B(i) | 1 | 1 | 1 | Password spraying; six accounts from .42 in 10 s, plus the audit's common password (row 14) |
| B(ii) | 1 | 1 | 1 | Per source, 30 s window, 3 or more distinct usernames; mnoll's retries counted once |
| C(i) | 1 | 1 | 1 | Trojan; posed as the approved preview while spool damaged and exposed drawings |
| C(ii) | 1 | 1 | 1 | Disclosure by spool[518], S3 row 16, after preview closed (row 14) |
| C(iii) | 1 | 1 | 1 | The allowlist prevents the install; the 09:00 scan finished before it, so a repeat scan detects known signatures afterward |
| D(i) | 1 | 1 | 1 | No execute bit in any class, so no ordinary user can launch it directly |
| D(ii) | 1 | 1 | 1 | `chmod u+x render.sh`. I also wrote the equivalent `chmod 740` in parentheses. Both are listed as earning credit, but a strict reader of "single working command" might object (see Objections) |
| D(iii) | 1 | 1 | 1 | Group stays `r--`: read yes and edit no, both before and after |
| E(i) | 1 | 1 | 1 | Direction: rule 1 is Inbound, S6 row 2 is outbound, rule 4 allows it |
| E(ii) | 1 | 1 | 1 | Blocking closes the export path; an ALLOW is not proof of transfer |
| E(iii) | 1 | 1 | 1 | TCP; UDP status still reaches rule 2; ALL would deny it first |
| E(iv) | 1 | 1 | 1 | Rule 3, S6 row 4; port 4740 vs 4700 |
| **Total** | **14** | **14** | **14** | No rescoring. Every model response and every earn/no-earn example was checked against S1–S6 and judged correct. |

## 3. Scores

| Criterion | Score | Findings that lowered it | Basis |
|---|---|---|---|
| 1 Correctness | 100 | – | 60 of 60 independent solves agree with the key. Each key is uniquely defensible, and the explanation facts match the stimuli. All five script-verifiable FRQ results (verdicts, mode, command) were recomputed by hand. The guidelines' facts are consistent with S1–S6. |
| 2 Alignment | 100 | – | Skill, LO and topic tags match what each item asks. Only one LO repeats, 4.4.C (q1, q12), and the two differ in all three fingerprint fields. AI-support tagging is consistent with the stems. |
| 3 Distractors | 100 | – | Every distractor is a plausible, single-flaw misreading of the stimulus. None is defensible as correct. The key is uniquely the longest option on only 3 of 60 items (q20, q42, q59). |
| 4 Novelty | 100 | – | The dupes gate (make.log) reports 0 failing and 0 leak candidates across 385 items and 70 FRQ parts. The registry check passes. No item is a near-copy of another exam (cross-form LO fingerprints below). |
| 5 Whole-exam construction | 100 | – | All blueprint, key, difficulty, time and reading-load checks pass (table in §5). |
| 6 FRQ | 100 | – | The split is 2/2/3/3/4 and sources are consistent. All 14 rubric points are atomic and earnable from the printed sources. Earn and no-earn examples discriminate correctly. The scenario is unique in the FRQ matrix. |
| 7 Diversity | 100 | – | Six organizations, six sectors and eight settings vary, and stimulus types are mixed (13/10/8/5/4 plus 20 stem-only). There are five sets with differing letters. Exam-wide diversity checks against the other four exams pass (§5). |
| 8 Presentation | 98 | opus-r1-01 | All 67 pages were rendered at 150 dpi and inspected, with no clipping, overflow or illegible text. The 67 supplied PNGs are pixel-identical to fresh renders. Deduction: explanation format inconsistency. |
| 9 Other (realism, namespace coherence) | 98 | opus-r1-02 | Names reused in conflicting roles within one form. |
| **Overall** | **98** | opus-r1-01, opus-r1-02 | Minimum of 1 to 9. |

## 4. Findings

### opus-r1-01

- **Criterion:** 8 (presentation)
- **Severity / deduction:** Minor, −2
- **Location:** `explanations.pdf` p. 6 (Q23) and p. 11 (Q40). A lesser instance is on p. 10 (Q38, Q39). Source: `exams/exam-3/items/q23.yaml`, `q40.yaml`, `q38.yaml`, `q39.yaml`.
- **Rule:** content-rules 6.5. The explanation speaks to the student in the item's own terms, with no production notes.
- **Finding:** 56 of the 60 explanations share one voice: a short rationale paragraph, then one line per option with no label. Two explanations differ:
  - Q23 and Q40 open with "A is correct." and "D is correct.", and prefix options with "Supported:" and "Defeated:". These are verification-annotation labels, not student prose.
  - Within Q23 the labeling is inconsistent. A, C and D carry a prefix, but B has none.
  - Q38 ("so option A is correct") and Q39 ("D is the correct record") also break the convention with a second "verdict" paragraph. This is milder, since it is still student-facing prose.

  The labels pass `lint style` because the production-word list does not contain them. A student reading the booklet sees two items whose explanations read like reviewer notes.
- **Opened to verify:** explanations.pdf pp. 6, 10 and 11 at 150 dpi, plus the text extract. I also grepped every exam's items for the prefixes: exam-3 q23 and q40 only (exam-5 q14 and q58 also use them; see the cross-form note).
- **Candidate fix:** Drop the "A is correct." and "D is correct." lead-ins and the "Supported:" and "Defeated:" prefixes. Rewrite each option line in the plain form used for the other items. For example, Q23 C becomes "Row 4 has the same label and probability, but for event 12 on prop-bay, not event 7." Optionally fold the Q38 and Q39 verdict sentences into the rationale paragraph.
- **Status:** open

### opus-r1-02

- **Criterion:** 9 (other: realism and namespace coherence)
- **Severity / deduction:** Minor, −2
- **Location:** `section-i.pdf` p. 6 (Q19–21 set) vs p. 10 (Q32). Also Q21, Q37, Q38 and Q49 (cue.txt), and Q09, Q23, Q25, Q38 and Q47 (score-ws).
- **Rule:** content-rules 5.4 (exam namespace) and general scenario realism. A name keeps one identity within a form.
- **Finding:** Within this one form, several names take on contradictory roles:
  - **frames.bin.** In the Q19–21 studio set it is lroe's player file. Shared stimulus `exam-3-s01` lists `-rwxrw-r-- 1 lroe riglead … frames.bin`, and Q19 proposes `chmod 754 frames.bin`. In Q32 it is "a known malware sample, frames.bin", and the key turns on `cue.txt` matching its digest.
  - **cue.txt.** It is tdel's cue file in the Q19–21 stimulus (exam-3-s01) and in Q21, matches the malware digest in Q32, is a plume-mix audit target in Q37, and is a Highreed file on `asorrel@score-ws` in Q38.
  - **asorrel.** The Celgrove riglead member in Q20 reappears as the user on Highreed's score-ws in Q38.
  - **score-ws.** It is a Firline host in Q09, Q25 and Q47, a Celgrove host in Q23, and a Highreed host in Q38.
  - **rig-02, prop-bay and tone-desk** each appear under two organizations: rig-02 under Celgrove (Q23) and Whiteplume (Q39), prop-bay under Celgrove (Q23) and Firline (Q47), and tone-desk under Whiteplume (Q26, Q39) and Highreed (Q49).

  The registry is flat and the registry check passes, so this is not a rule-5.4 violation between exams. But a student working in order meets the studio's own player file as "known malware" 11 questions later. That invites a wrong inference ("is the Q19 studio infected?") and weakens the realism of independent items. No key is affected.
- **Opened to verify:** section-i.pdf p. 6 (Q19–21), p. 10 (Q32) and p. 13 (Q37, Q38), plus a grep of `exams/exam-3/items/*.yaml` and `registry/scenarios.yaml`.
- **Candidate fix:** In Q32, use the exam-3 registry file names that no item uses yet, `jacket.pdf` and `cast.key`, for the malware sample and the matching file. Optionally bind recurring hosts and users to a single organization, or vary them in the items that cross organizations.
- **Status:** open. Severity is open to challenge if the project treats the namespace as deliberately shared across items. With no key affected, I would accept a downgrade to −1, but not withdrawal, because the frames.bin and malware reversal is a direct contradiction.

### Objections and observations considered but not recorded as findings

- **Q46.** "Gains write access on a second machine" as lateral movement. This is supported by framework 2.1.C.5: pivoting to other machines or accounts with wider permissions. The key stands.
- **Q12.** It infers signature vs anomaly from false-alarm rate, then evasion. Framework 3.5 statements support both steps. "M raised more alerts but flagged 0.5%" is a deliberate base-rate trap and is fair.
- **Q51.** Calling the lookalike SSID "Rehearsal 62" a possible evil twin, with intent left open, is careful and correct.
- **Q38.** `md5sum` in a Zsh session on what reads like macOS (`shasum`) is slightly unusual, since macOS ships `md5`. md5sum is commonly installed, and the item labels the shell, not the OS, so it is plausible. Not recorded.
- **FRQ D(ii).** My frozen response gives `chmod u+x render.sh` with the equivalent `chmod 740` in parentheses. The 0-point line says "fails to give a single working command". Both commands are listed as earning credit and are equivalent, so I scored 1. The guideline could say explicitly how a response with two equivalent correct commands is scored. This is a suggestion, not a finding.
- **Section II response pages.** On the response pages the last ruled line sits close to the footer rule. Nothing is clipped. Not recorded.
- **Cross-form note (outside exam-3 scope).** exam-5 q14 and q58 use the same "Supported:" and "Defeated:" option labels as opus-r1-01. If exam-5's reviewers fix that, the two exams stay consistent. I make no finding against exam-5 here.

## 5. Coverage

### Pages read in full and inspected visually at 150 dpi (67 of 67)

| Document | Pages | How |
|---|---|---|
| section-i.pdf | 1–22 | Read and solved before the freeze, plus visual inspection |
| section-ii.pdf | 1–18 | Read and answered before the freeze, plus visual inspection |
| answer-sheet.pdf | 1 | Visual |
| answer-key.pdf | 1–2 | Text checked against key.csv and alignment, plus visual |
| explanations.pdf | 1–16 | All 60 explanations read, plus visual |
| scoring-guidelines.pdf | 1–7 | All 14 parts read and applied, plus visual |
| score-worksheet.pdf | 1 | Formula and worked examples recomputed (37/60 and 9/14 give 62.45%), plus visual |

The bundle booklets are byte-identical to the `build/exam-3/pdf` copies, and the sealed copies are identical to the build copies. All 67 `pages.json` digests were recomputed from `pdftotext -layout` page text, and all match. All 67 supplied PNGs are pixel-identical to fresh `pdftoppm -r 150` renders.

### Records read

`exams/exam-3/items/q01–q60.yaml`, `frq.yaml`, `README.md`, `blueprints/exam-3.yaml`, `blueprints/frq-matrix.yaml`, `registry/scenarios.yaml`, the framework units cited by keys, and docs/drafting `review-brief.md`, `content-rules.md` and `blueprint-rules.md`. For cross-form checks I read the item and blueprint records of exams 1, 2, 4 and 5, but none of their reviews.

### Checks I ran myself (private copy under `build/opus-r1/tmp/run`, own uv env; log `build/opus-r1/gates-opus.log`)

| Check | Result |
|---|---|
| validate exams/exam-3 | ok |
| verify exams/exam-3 | ok: 15 script-verified, 45 conceptual (I hand-solved all 60) |
| blueprint conform --complete exam-3 | ok, with notice "reading-load mean not checked" |
| blueprint conform --complete on all five exams | ok, resolving the notice |
| keys check --complete exam-3 | ok |
| frq check exam-3 | passes: 5 script-verified, 9 judgment-only |
| frq gate | all FRQs pass |
| registry check, lint safety, lint style | pass (lint style warnings are fixtures only) |
| council check, council status exam-3 | ok (5 ledgers); Opus 0 rounds and 61 items missing before this round |
| compile exams/exam-3 --check | ok |
| hash exams/exam-3 | All 60 item hashes, frq_hash and manifest_hash equal hashes.json and the scope |
| blueprint check | ok (5 blueprints) |
| guard | Passes on a copy without `build/` and `.venv` (see the limitation below) |

Supplied evidence: `W/build-evidence.json` reports 4806 passed, 27 skipped, 42 render checks, 0 failures and 76 verified files. Its `log_sha256` values for guard.log, make.log and offline.log were verified. The logs say:

- **guard.log:** passed.
- **exam.log:** validate, verify, conform, keys, compile, README test (7) and git-diff-clean all ok.
- **make.log:** ruff, pytest 4806/27, frq gate, dupes (385 items, 70 FRQ parts, 0 failing, 0 waived, 0 leak candidates), blueprint check, council check ok.
- **offline.log:** the exam-3 render passes every check with 0 failures.
- **fixture.log:** release build and check OK, and 12 node tests pass.
- **pilot.log:** an exam-1 render pilot with 0 failures.

### Whole-exam checks recomputed by hand (C5, C7)

| Check | exam-3 | Rule | Pass |
|---|---|---|---|
| Key letters | A15 B15 C15 D15 | 15 each | yes |
| Longest same-letter run | 3 (CCC, q17–19), only one such run | at most 3, with at most two runs of 3 | yes |
| Periodic key patterns | none | none | yes |
| Units | 6/10/14/14/16 | blueprint | yes |
| Topics | each 1–5 | blueprint | yes |
| Skill categories | 18/23/19 | blueprint | yes |
| Repeated LO | 4.4.C (q1, q12), all three fingerprint fields differ | allowed | yes |
| AI output-review items with stimulus | 4 (q23, q42, q43, q45) | 3–6 | yes |
| Sets | 5 sets, 16 questions (q19–21, q27–29, q34–36, q42–45, q50–52), none single-letter | within Q15–Q55 | yes |
| Stimulus mix | 13/10/8/5/4, plus 20 stem-only | blueprint | yes |
| Difficulty E/M/H | 16/29/15; q1–8 all E or M; hard per quarter 3/3/5/4 | about 15/30/15; 3–5 per quarter | yes |
| Estimated time | 4,016 s | ≤ 4,400 s | yes |
| Reading load | 6,123 words; five-exam mean 6,180.2 (−0.93%) | 5,500–7,000 and within ±8% | yes |
| Key is uniquely longest | 3 of 60 | ≤ 30% | yes |
| Option orders | `fixed` used only for numeric and alpha slots | rule 3.6 | yes |
| FRQ split | 2/2/3/3/4 | exams 1–3 | yes |

### Related cross-form checks (C7, C4)

| Check | Result |
|---|---|
| Key-grid differences vs exams 1, 2, 4, 5 | 47, 44, 44 and 45 of 60 positions |
| Mean difficulty | 1.983 vs batch mean 2.000 |
| Set positions | different from every other exam |
| Same-LO pairs across exams | none differ in fewer than two fingerprint fields |
| FRQ matrix row | device (animation-render-workstation, host cel-forge), password attack (spraying), second attack (trojan), firewall failure (reversed filter direction) and permission task (grant owner execute) are each unique across exams 1–5. Sources are table/table/log/log/table/log. |

### Not covered, and limitations

- **Not a git repository.** `src` is an export, so I could not confirm the wall-log certification of the spec files byte for byte.
- **Dupes reports absent.** `build/dupes.md` and `leaks.md` are not in the export. For novelty I relied on the hash-verified make.log (0 failing, 0 leak candidates).
- **Not re-run by me:** `make setup`, `make check`, dupes and the full render. The supplied logs are hash-verified, and I re-rendered the 67 pages independently from the PDFs.
- **Pilot scope.** pilot.log covers exam-1, not exam-3. The exam-3 render evidence is offline.log plus my own re-render.
- **Guard and the export.** `apcy guard` on a straight copy of the export fails on `build/` PDFs and PNGs, which a git checkout would ignore. On a copy without `build/` and `.venv` it passes. I treat this as an artifact of reviewing an export, not a finding.
- **No council check with this round.** I did not run `council check` with this round inserted, because that would require reading `reviews/exam-3/ledger.yaml`, and reviews/ is off-limits for this run. Instead, `round.yaml` was validated against `schemas/review-ledger.schema.json`, wrapped as `{exam: exam-3, rounds: [round]}`. Its 61 `covered_items` were checked equal to hashes.json and the scope, and its 67 `pages` rows equal pages.json. Date monotonicity against earlier rounds and the existence of `reviews/exam-3/opus-r1.md` must be checked when the round is filed.
- **Directory listing of reviews/.** I listed the file names in `reviews/exam-3/` once while checking paths. I opened none of them, and did not open audits/, any other stage's report, or reconciled scores as input to my scores. reconciled.json was seen in the scope bundle, but its scores were not adopted (P6).
- **Read-only inputs.** All inputs are preserved. The sha256 of 2,993 input files, taken before work began (`inputs-before.sha256`), was re-verified after work (see `MANIFEST.sha256`).

## 6. Ledger entry

The same text is in `build/opus-r1/round.yaml`, to be filed as one round in `reviews/exam-3/ledger.yaml`:

```yaml
stage: opus
reviewer_model: claude-opus-5-5
date: 2026-12-20
exam_hash: 42170842a1880b2d2b096c465348382265189e436f2b1547ca2ee1e82c6990bf
scores:
  "1": 100
  "2": 100
  "3": 100
  "4": 100
  "5": 100
  "6": 100
  "7": 100
  "8": 98
  "9": 98
  overall: 98
covered_items:
  - {id: exam-3-q01, hash: e6fd3b67dd19f6d16a630ef7dc851fec229b0cf70426664eda6117b84842892b, full_solve: true}
  - {id: exam-3-q02, hash: 6ba809604dfe922a514554a7d718e9e2a14b4e49887ee76cb6cf275be14fedc9, full_solve: true}
  - {id: exam-3-q03, hash: ba700cd21396ccaaf40b804791115878729f90971fcb0852d5577351df233b7c, full_solve: true}
  - {id: exam-3-q04, hash: fc49b6490b328a1dfd368e4b8e0e7e6a8cd6e99e3699309ad05e566cd20d2e53, full_solve: true}
  - {id: exam-3-q05, hash: b5247edcc811e99bb2079781f0669967b8d35b9e77376dd9dc9ad2ce6a44f226, full_solve: true}
  - {id: exam-3-q06, hash: a2577af41e1966f107e9a12f4266424db4e55f811a90c1b3b48f933e1ad0a699, full_solve: true}
  - {id: exam-3-q07, hash: 28447847c221c9ee6315a4afccaddbed22642033547452d3526a707bc29d99b5, full_solve: true}
  - {id: exam-3-q08, hash: 906e7838ab6590fe89a9743cb2d507a7c5eed3d20f65a072e800da406c55e24f, full_solve: true}
  - {id: exam-3-q09, hash: d34eab1eb96418eed78eb1aeab55b37b41bd2baa840385be2eff038ac3a3037d, full_solve: true}
  - {id: exam-3-q10, hash: 6d0f369cb25bcc6938e656f1fb2ad6ce42b25c46434db6879274332360e0939f, full_solve: true}
  - {id: exam-3-q11, hash: 9640f0d2c3980ef492756dde960e35b1ad4b42e6a9339e834a08bbcd4cf23c8f, full_solve: true}
  - {id: exam-3-q12, hash: 6efd687907d41add3f61a741edf1d7e009f334d6003e768288648e1ed8609edc, full_solve: true}
  - {id: exam-3-q13, hash: 55c2f06bf04645905b060686e0d898c85e8eff5a9902e17e6cec83461828723b, full_solve: true}
  - {id: exam-3-q14, hash: 20f075dbad4521e78d9d67389e9ee01d3e18415cc7d547f1aad8ea376599e6d7, full_solve: true}
  - {id: exam-3-q15, hash: 15f731f60b532f7b2f858589fc447c94fa93d0bb9ed19c05f622c3bd506bf03b, full_solve: true}
  - {id: exam-3-q16, hash: 988bf6d4ed59ea34cc74e70897a07eb1184bc76557f1e0e3daf1a9ca00fcc5cd, full_solve: true}
  - {id: exam-3-q17, hash: 9c01fef40dab39af924614b417910097182122a3c498e1d6deb02c77e514c842, full_solve: true}
  - {id: exam-3-q18, hash: f1e04cd9266739ce731878c4d9c61cdb794501b9b7dda40e45853d34c12bf3b7, full_solve: true}
  - {id: exam-3-q19, hash: 3efbf1717c897df01928e499186ddfd7eb6c4b6aeb4a0941de864b02b8b4c41d, full_solve: true}
  - {id: exam-3-q20, hash: 71b1702114bd179d110d1f667097ebbc9047609ebe83fc80faf171c21139f453, full_solve: true}
  - {id: exam-3-q21, hash: 2cc8d320388ee50cab06eace1b51c7499147fb8c9dbbc9d8bcf904e05b11b813, full_solve: true}
  - {id: exam-3-q22, hash: 17327de542e17b7c09a0a577752fa4a6d38a6e3c6ee21be7b0a14ac55e7eeb22, full_solve: true}
  - {id: exam-3-q23, hash: 0ae8199eceb4a72d2ab2baed370793b7b31760130b0ec4c634e139ffe4ec7fab, full_solve: true}
  - {id: exam-3-q24, hash: 64e505e3d693ddcf425ab73275f734fc7d1dad2d09fdd803da4275db28c16880, full_solve: true}
  - {id: exam-3-q25, hash: bac680dbdc04efd3bee6f6a60775f96cd712ade39c94185f1b6f1e803ec952e6, full_solve: true}
  - {id: exam-3-q26, hash: 977d39e9cce625346d302ad67b3ee0f38ffbb4a5d7da8f2f1a42286c50068559, full_solve: true}
  - {id: exam-3-q27, hash: 577ce408513c418e6cdc304083a5068f65addd79b7bc06a833bc7d8104ecbc04, full_solve: true}
  - {id: exam-3-q28, hash: 0d756d8f5909bf9d47c766be5baf0e54a1fc3e2ec46c76348fd23762fa0cd3b6, full_solve: true}
  - {id: exam-3-q29, hash: c3047a3bda672bfe5a18a64f2db55e8982e0c367b3bd84d258ed966c3412b803, full_solve: true}
  - {id: exam-3-q30, hash: 32ecd21b15666b5030bf6068a54fdb69725ebf885cc9ec866bf3dce4bf181a25, full_solve: true}
  - {id: exam-3-q31, hash: 10fff4b01b37ba7a9496929a91728bd18cdb4cd0f60932e6e5546150cafedc54, full_solve: true}
  - {id: exam-3-q32, hash: a47a293ef326565f01e3afb9391f913497ab7aacc446598944e678ccc976594a, full_solve: true}
  - {id: exam-3-q33, hash: 1445b9e443940802c1b0e648b7979a485277e737c1db43e5cc1a21a6bf8d627a, full_solve: true}
  - {id: exam-3-q34, hash: 4e03b49941cc6838aff50e68dcbf399af441b5e7948dabc913b6ba5b89146938, full_solve: true}
  - {id: exam-3-q35, hash: bf6802d30f33cc837dcb5597a2b12a41ab834e414b944eae4d2327a106b30613, full_solve: true}
  - {id: exam-3-q36, hash: 685c0933eec9b8fdabd8022f6cf80d21b7f92ec1b3ffc91e1cbda5ce09374fce, full_solve: true}
  - {id: exam-3-q37, hash: b1ea93d112966e2c616b49ed0201ebda640dfb5f51ac56e8b1ca5e6b380c3c53, full_solve: true}
  - {id: exam-3-q38, hash: a8dcb0e5536811105b0f40cf4b764796913011323b9f1551d24edd923873094f, full_solve: true}
  - {id: exam-3-q39, hash: 9f06974d0350a14dbb89ebeb8c293f73215f7b402ba3b895376644375023905f, full_solve: true}
  - {id: exam-3-q40, hash: 2f41380596d9a581ca6fa8246cee25e9810e05d17b4ebd810afc95b4802c0684, full_solve: true}
  - {id: exam-3-q41, hash: c39342ea196039736c4599ffc2f7b86fb9c3d84e6fd225e50af31002c307e110, full_solve: true}
  - {id: exam-3-q42, hash: bc60ff4e8d728a5f174e2a0f26f7c1b1c543761e663f5364a95a3e8f92bad56b, full_solve: true}
  - {id: exam-3-q43, hash: 393afd339647da6c835c404f5a1d94fd9cf1c40cf59915e7e793fb7935bcf384, full_solve: true}
  - {id: exam-3-q44, hash: aa3385f3fa3d025c91af84f0ef82174b0702d39736046f00868a2b86a5428894, full_solve: true}
  - {id: exam-3-q45, hash: 8ee39933a530f2ff57bddd67043520144e661a27e63dd46e6f6d2099d400b150, full_solve: true}
  - {id: exam-3-q46, hash: 22982a4f366337dabe35db22ae864c5e163daa23482c855ac0f189eb727c138e, full_solve: true}
  - {id: exam-3-q47, hash: da0a9780834b4bcf3f8b7581fa2d515a861505bad060b811dbe793d0354a0632, full_solve: true}
  - {id: exam-3-q48, hash: bc2efcc99eb26c1a2bfa648b2ca48f621e25b992d8654ab6f713e2d0e7a90c29, full_solve: true}
  - {id: exam-3-q49, hash: 30683c7096e2edeefc835be2699c101a149737167bad1a6bb95ab79a0af0e4ee, full_solve: true}
  - {id: exam-3-q50, hash: 7710036f88eaa16473032ce820e25ba6e1f0431220589440e3652f6e21a518dd, full_solve: true}
  - {id: exam-3-q51, hash: c2907fc3fec3d76a3f75b99035b23ba8baf6a827147c133f6f2d12fa0839f518, full_solve: true}
  - {id: exam-3-q52, hash: 7c1e327840128a1bc75a00069790eb3799c36fb67d1f384a64aac814c6c64d3f, full_solve: true}
  - {id: exam-3-q53, hash: 8242077513d1764d0b8db1a5bae677b9c692aa5ab46a74d00a7e68a985b6218a, full_solve: true}
  - {id: exam-3-q54, hash: 53232dfa7b55e461d3a91754dd4b6eabda69ad08d83048da4d569a283d1332fd, full_solve: true}
  - {id: exam-3-q55, hash: 2003c2d6841aa22340316160e600f500ffa39b6f4dbde671143c5ba487893209, full_solve: true}
  - {id: exam-3-q56, hash: 8dbdd3b00fc6a824a044bb875d388b740eedfeba1af2505cbcdefaaf7038b730, full_solve: true}
  - {id: exam-3-q57, hash: 8b46d90944f14dc66a2745dbb09dc11dca844aa4999223adf8b4e61303ecf571, full_solve: true}
  - {id: exam-3-q58, hash: 6831d98f161ca21fbf5daaed1b7049fc2f3203ba4cd7fd480da08f432cd6cf1b, full_solve: true}
  - {id: exam-3-q59, hash: 939d9aa60be540dc6103200c5c5981247d6bf99ffee38f7301000e4efe02750a, full_solve: true}
  - {id: exam-3-q60, hash: 698960082e954457aa97807d503e01bfa35bd9a71ced1c1886a5ffc0b3fc4d8b, full_solve: true}
  - {id: frq, hash: 58e39514a8a6c7afedaaa1296134c577770ca3351fc06f8db7c5bf84b57d3f61, full_solve: true}
findings:
  - {id: opus-r1-01, status: open, item: exam-3-q23, criterion: "8", summary: "Q23 and Q40 explanations open with 'A/D is correct.' and tag options 'Supported:'/'Defeated:' (Q23 B untagged), unlike the other 58 student-facing explanations"}
  - {id: opus-r1-02, status: open, item: exam-3-q32, criterion: "9", summary: "frames.bin is a studio file in Q19 but 'a known malware sample' in Q32; cue.txt, score-ws, rig-02, asorrel and other names recur in conflicting roles across organizations within the form"}
report: reviews/exam-3/opus-r1.md
pages:
  - {document: section-i.pdf, page: 1, sha256: ce2a3044837d3d73b98b9f59b6fecc776f96b4c6f563c4e934bbdaa8eb465d09}
  - {document: section-i.pdf, page: 2, sha256: bdff9831086527d9254fdce7c99a31f9e326dc3711ed1d40bd914dca2c846e11}
  - {document: section-i.pdf, page: 3, sha256: df7bcbe166b77d81eb20ca0ea416b3b25fc34c9b56937985b7b25f6f29eb3260}
  - {document: section-i.pdf, page: 4, sha256: fcd6f231dc91783b8e54e47487d8fa22d7e15466635633b400bb34dfd0bdb7bf}
  - {document: section-i.pdf, page: 5, sha256: 61bc54f21c83a5def8eeb83a0c5644747cccb0272965845116f96c0a74616e6e}
  - {document: section-i.pdf, page: 6, sha256: 717d2908478f7b65ca994de4eca5c55a04afa6fdf07f30cb245214dac6046302}
  - {document: section-i.pdf, page: 7, sha256: 9b0a7006c1059e10a1844f425f91a2225891a0eaf8b1ef7e69bfa59f1c2ea914}
  - {document: section-i.pdf, page: 8, sha256: 311bb0102fe7fe5033f5aeae372eb7f14a6815ce10552a687c031291e1476b53}
  - {document: section-i.pdf, page: 9, sha256: a2e75c399a6bea46a49265130f990d1e2989578872182f3d677aefbe23b31321}
  - {document: section-i.pdf, page: 10, sha256: e93024f11a51f79612af6d09f6e869f079e61b16e24dbada721a4eef6a828ed6}
  - {document: section-i.pdf, page: 11, sha256: 04a87f259e2c8c67c1fe200a177be414615af59024151e024ffc2b1d7304020e}
  - {document: section-i.pdf, page: 12, sha256: 0fdf2a424110a3b07dfb06b61912869312d71a85da2bd7b9feb16cd389e15675}
  - {document: section-i.pdf, page: 13, sha256: 89377b360f3691cea6fd9bea60a3d3eff8b23a921a7758f63d1f4ed343adba6a}
  - {document: section-i.pdf, page: 14, sha256: 2c1492c80c78669d6ce20def3d53f23dd3a73ae4a924ca85d73d737ca2156cf3}
  - {document: section-i.pdf, page: 15, sha256: 654716bc1f3d7adc15507ad1e22e1f5caf1827e0d50861da0dcdd7d88327dd31}
  - {document: section-i.pdf, page: 16, sha256: 392d2cc7e0fc6e3b0f22ecb98d419edaf0ce3a6bd0726ceafe85f23a8caa1d85}
  - {document: section-i.pdf, page: 17, sha256: 8286e87df401998a27bfdb02f56d6ea8f55295de83651716f609dad67505169b}
  - {document: section-i.pdf, page: 18, sha256: cd30cf992d9a0575a4e2862d709155b89ba794d0f75d51ed009aae86bb228266}
  - {document: section-i.pdf, page: 19, sha256: d8a3cc48b0f3221b7be8179646d24718821ea6afff86d224d4a1455deb62ce42}
  - {document: section-i.pdf, page: 20, sha256: a7e8631ffa93efa18664a6111ee4a6ee380805ff748ad2a345bf4b513a8fb2ef}
  - {document: section-i.pdf, page: 21, sha256: 7ded4603d9006004ff7e0f43dc0c6be8347ab64f28f6bd6ff097e46e75981a16}
  - {document: section-i.pdf, page: 22, sha256: 61e974ae00977eecc96fe4a692b0264593370c815c747607997349e7d3d749a9}
  - {document: section-ii.pdf, page: 1, sha256: d3043f30f92a94f10916079323147cd8705531022e06693767757ff55f8abd00}
  - {document: section-ii.pdf, page: 2, sha256: 14e16b021520fd391506f31eaee7eecbd854929ac19af852e1446b430b425f26}
  - {document: section-ii.pdf, page: 3, sha256: ec39bd12b0a04120589754695080f2d7561da80521773b4246d8070cf2cc09e4}
  - {document: section-ii.pdf, page: 4, sha256: 2d487a88ea7a67520d6d4ac7966cf6a85e9e54070e6b47fb873d5b344cbc9940}
  - {document: section-ii.pdf, page: 5, sha256: da0141096aedf308a17c41272e65d9878d10e989debd923b9982c9a7eb9428f2}
  - {document: section-ii.pdf, page: 6, sha256: 951ffd005a2401a805e2fbbfed0e3a0afad1d298c5df3c267ed333f12f242e6f}
  - {document: section-ii.pdf, page: 7, sha256: 23d9b751b7b109b12f932f2ca16836d1534d31f417c3dce42cb64c150911e6da}
  - {document: section-ii.pdf, page: 8, sha256: 8450e05235c0b49f17df1ee06d36bccadab40e1a5b8619ae5dc19e5e56ddf2e4}
  - {document: section-ii.pdf, page: 9, sha256: 93e7ec9ad9d9b459a8e19c85a9ad367d3f6a3b9e676103d0bfb994fe0b2bf918}
  - {document: section-ii.pdf, page: 10, sha256: fc04093acc1c9b26176a1fb27b41465cc0bd1a86025dff0de28750a0753ab84c}
  - {document: section-ii.pdf, page: 11, sha256: 2f41ef37a263cc0d580bfe5cd7103519e9779218ae5c8d540e37a80bc9086f20}
  - {document: section-ii.pdf, page: 12, sha256: b700f336a4d32ce52117cbf12d462746d591246b2698b56adea4a38d7eb33f8a}
  - {document: section-ii.pdf, page: 13, sha256: 8ed85cfdc02affaa78cec1ae9860979dd499388ec2be63a92a7df220b10511be}
  - {document: section-ii.pdf, page: 14, sha256: 3b2f9c55c3f2ef1f65df24f992cf62160f5d93da8a8bb3f7d2592a6616d4121b}
  - {document: section-ii.pdf, page: 15, sha256: 9fde9e580f3e66c239e381e8dcedaa0b416e94b1a43a8db3f99df057d1bf49b6}
  - {document: section-ii.pdf, page: 16, sha256: 72ec0775e76dbf0dedfc44f83c967bd31a5116d4e06b62beda6fe7faee216403}
  - {document: section-ii.pdf, page: 17, sha256: b9c79a272199933bf2f6b835c505b57c785b30bc2b2551d2ba668c692efd1ea0}
  - {document: section-ii.pdf, page: 18, sha256: 2fcf9141d262907432ced993fec28e7cea10bef8c6c5e1a91730a1a19c22e9be}
  - {document: answer-sheet.pdf, page: 1, sha256: 066c7524e1bf0f21cc8f8da3a0f057422a64d06bd7b2590fede445153d9d5335}
  - {document: answer-key.pdf, page: 1, sha256: a6014d21073ce9c09e6884998b8fd7f632bcfa7e5e58f3d548dda5f035c97398}
  - {document: answer-key.pdf, page: 2, sha256: b817330089cfac263761346002dec10b76eee4a9c6a498702c52d676f8cd559c}
  - {document: explanations.pdf, page: 1, sha256: 0f92fcb554dc1839b2a095607fe069c655d1d83888df821bfe49084a6a7f0313}
  - {document: explanations.pdf, page: 2, sha256: f3bfb8708b91d445c3de0c66b191d5e497765073160fcecac8afeefdeb751950}
  - {document: explanations.pdf, page: 3, sha256: 6c144e6c1ccca0119e450a2eff1226f621b2d81369e5a7fea66ed31bf0791edb}
  - {document: explanations.pdf, page: 4, sha256: 8078229bea4c15cda6c6e20d1f528492c0056e7beab49f68b6ea4ff4260b1dd3}
  - {document: explanations.pdf, page: 5, sha256: 2ecfdf19052d43b497aec2de5fbffe3fc5694acfb243eed48a1f0a99c7200c24}
  - {document: explanations.pdf, page: 6, sha256: b2815e456d8b239ff06df77ef38a72c7b8c3e1657d567a953a123ffccaf3db71}
  - {document: explanations.pdf, page: 7, sha256: 984d64b3568a2e58958ac7c1741558cf752fcb84035616542b30627d578ea74f}
  - {document: explanations.pdf, page: 8, sha256: a29cf38a8b06da0bdc9a237b025aa43d9f5094e74298ccb3836ba17a6d6e160c}
  - {document: explanations.pdf, page: 9, sha256: d42b4ae2fba55032204385aafb769f3f68b9432f77aec1ff2c0feba8f520e1c2}
  - {document: explanations.pdf, page: 10, sha256: c8891b51898cee1fd7a4c1f87e3d207e15597389bb10f5f3e60d21c1f55600dc}
  - {document: explanations.pdf, page: 11, sha256: d7391d7f37993ebffc5e1db422554d37cfdcff059b61916b5ef155313b8ac08e}
  - {document: explanations.pdf, page: 12, sha256: 1b49e167dc798d2468d87d06d967a27085693a922115434934787444dd5baab2}
  - {document: explanations.pdf, page: 13, sha256: e1d631eecebed9c2c53c809b75a3c711cb8590aba7711f8224e16b15a73b94c7}
  - {document: explanations.pdf, page: 14, sha256: 6be5c2553fa3fe2d8557f810c5b282ef4cc2d4d00804f18026419fbfc805d28f}
  - {document: explanations.pdf, page: 15, sha256: 4e322234405f31e23aa88452b91b7d879b44671f4674bffffb3ca90efe2e270b}
  - {document: explanations.pdf, page: 16, sha256: 45d5d63dc2911c5b42ab59805b22e3997c597df6919ed18ef0a86f760c1a030d}
  - {document: scoring-guidelines.pdf, page: 1, sha256: 0bb572cdcabcc998d5a85993f01c99ed1f2e74b0c63f5b1523702535ef2dd2c5}
  - {document: scoring-guidelines.pdf, page: 2, sha256: ea43d4a903f1cbf01f86d981757720137814bb589bfdbca4dca52bf6eb36ffa3}
  - {document: scoring-guidelines.pdf, page: 3, sha256: ae8ba4fe3e3dd057bf6aee79ee63c158c463c4dad490712dd30a7893fedb8087}
  - {document: scoring-guidelines.pdf, page: 4, sha256: c666e59c6909fbf346501b1f7a11bbbdd4630ee07dd9f32d3613e26106c4675d}
  - {document: scoring-guidelines.pdf, page: 5, sha256: a36933653021cd2dcfa69dbbc7286125e1811f64bfc9713d4ad160d251f473b1}
  - {document: scoring-guidelines.pdf, page: 6, sha256: 6b60b9c08cf8f6466b725529c969fc77ea5248f1e60c0cb454a2716c3cb1bc96}
  - {document: scoring-guidelines.pdf, page: 7, sha256: 4e65d012e1b2f673e97fa30337c556c2f0a5c85147f87b2d86cd356d7a7c2d2f}
  - {document: score-worksheet.pdf, page: 1, sha256: 36e431f874707593a5d4d0eda431e8c36789479d77f4d6fcf9243dc734fe6b1b}
```
