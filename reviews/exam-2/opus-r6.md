# Exam 2 Opus review, round 6

## Header

| Field | Value |
|---|---|
| Exam | exam-2 |
| Stage | opus |
| Round | 6 |
| Reviewer model | claude-opus-5-5 |
| Date | 2026-12-20 |
| exam_hash | `3dc0421245e584040d4ede5e0160665b8379728ef203419c98515f673804ebe7` |
| Scope | changed (ruling R16): exam-2-q02, exam-2-q11, exam-2-q34 and exam-2-q59; criteria 5, 7 and 9 for the whole exam (P32); criterion 8 on section-i.pdf pages 1, 12, 20 and 21 and explanations.pdf pages 1-7 and 9-16 (P33), no removed pages |
| Source | commit d1e93ac6f97baade5ad9739162b588ca1a5a4738 (`fix/318-exam2`, issue #318) checked out as `review/e2-opus-r6`, rendered in the container (`render-container.sh`, render check 0 failures) |
| Review brief | `docs/drafting/review-brief.md`, sha256 ddc09a47...eddd27 |
| Build | `build/exam-2/hashes.json` sha256 366daa4b...9280fb (identical to `hashes-astra-r9.json`); manifest `f998a6a08be1...` (unchanged); frq_hash `914727d928bb...` (unchanged); `pages.json` sha256 e3b663cf...4da7a4, 68 rows |

`uv run apcy council next exam-2` confirmed this scope at this build: stage opus, `scope.type` changed with exam-2-q02, q11, q34 and q59, criteria 1-9 and overall, criterion 8 scope `changed` with the 19 pages above, no removed pages, and no unresolved findings. The exam_hash in the build equals the hash in `exams/exam-2/README.md`.

Against my round 5 `hashes-opus-r5.json`, only the exam hash and the hashes of q02, q11, q34 and q59 differ. Against my round 5 `pages` rows, the 19 pages above changed. Two of them are new: section-i.pdf p.21, because Q59 grew and moved Q59-Q60 off p.20, and explanations.pdf p.16. The 68 current page digests are identical to Astra round 9's rows. Since `7d99232` (main), the branch changes `items/q02.yaml`, `q11.yaml` (one explanation sentence), `q34.yaml` and `q59.yaml`, the README statistics and hash, the new hook `permissions.remaining-change` with its tests and recipe row, and Astra's review files. The FRQ, stimuli, sets, keys, slots and the other 56 records are unchanged.

**Blind solve (P9, P31).** I solved Q2, Q11, Q34 and Q59 from the Section I booklet (pdftotext of pages 1, 3, 12 and 21) before I opened `sealed/`, the key, any item record, the diff, the drafter's item notes, any ledger or any review report. I saved the solves to the bundle's `solve-table.yaml` with a scratch copy and did not edit them afterwards:

| Saved file | sha256 |
|---|---|
| `build/review-bundle/exam-2/opus/solve-table.yaml` | `5fce51fc9591e1e1521420bb6f45b85a4b1ec1c355e9802f1b5318fa168f1971` |

The other 56 items and the FRQ keep my earlier full solves at unchanged hashes (P34).

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 2 | exam-2-q02 | `80d91314d2a5` | C | C | yes | agree | - |
| 11 | exam-2-q11 | `50a4b392447a` | D | D | yes | agree | - |
| 34 | exam-2-q34 | `72222ffc9cb2` | C | C | yes | agree | opus-r6-01 (C7; item correct) |
| 59 | exam-2-q59 | `b90ffe851765` | B | B | yes | agree | - |

opus-r6-01 is a whole-exam diversity finding between Q34 and Q49. It does not make Q34 defective under C1-C4, so Q34's verdict stays `agree`.

**Solve reasoning, recorded before the key.**

- **Q2.** Row 2 sets staff.oatspire.test to .105 by a sender posing as the station's name server, and row 3 shows jbenet opening the sign-in page at .105 and submitting the form there. The password went to a counterfeit sign-in page (C). No row shows anything on jbenet's computer (A) or anyone observing traffic in transit (B). There is no series of failures, and row 4's first-attempt success fits reuse of a harvested password, not guessing (D).
- **Q11.** A NIPS placed inline both detects the attack and drops the packets before delivery, so it needs no separate detector and no firewall (D).
- **Q34.** Likelihood: the weekly tour has a guide, so only the two open studio days count. Two is fewer than four, so likelihood is low, and the 60 visitors a day change the number of people, not the number of days. Harm: 12 × $6 = $72, under $100, so harm is low. The $900 kiln load is not what could be taken. Overall: an unlikely theft of a low-value item is low risk (C). A has the right components but raises the overall rating to moderate with nothing to support it. B takes harm from the kiln load. D counts tours or visitors.
- **Q59.** The file starts at 777. `go-x` gives 766 (`-rwxrw-rw-`). The requirement is 744: owner rwx, group and others read only. The remaining gap is write for both group and others (B). A is already done. C leaves others with write. D treats `o` as the owner, but `go-x` did not touch the owner's execute bit.

FRQ: not in scope. The frq_hash is unchanged, and my round 2 full solve (14/14) carries over.

## Scores

| Criterion | Score | Findings that lowered it |
|---|---|---|
| 1 Item correctness | 100 | - |
| 2 Framework alignment and calibration | 100 | - |
| 3 Distractor quality and answer spotting | 100 | - |
| 4 Novelty and leakage | 100 | - |
| 5 Whole-exam construction | 100 | - |
| 6 FRQ and scoring guidelines | 100 | - |
| 7 Diversity inside the exam | 98 | opus-r6-01 (minor, 2) |
| 8 Presentation | 100 | - |
| 9 Other findings | 100 | - |
| Overall | 98 | lowest of 1-9 |

## Findings

No open or disputed Opus findings entered this round. My last round (r5) recorded none, and `council next` lists no unresolved findings. There is no `reviews/exam-2/disputes.md`.

### opus-r6-01

- **Criterion:** 7 (diversity inside the exam).
- **Severity and deduction:** minor, 2.
- **Location:** `exams/exam-2/items/q34.yaml` (stem, options, `misconception_tags`), read against `exams/exam-2/items/q49.yaml` and set s05 ("Access review" excerpt). The pages are section-i.pdf p.12 and p.17 (Q49).
- **Rule:** C7 asks reviewers to read for "repeated decisions, formulaic stems, interchangeable sets or options, and runs of identical work, even when the counts pass" (review brief, C7; content rule 1.3 in spirit, since the two items sit under different LOs).
- **Finding:** The Astra r8 fix (0755571e) recast Q34's options as likelihood, harm and overall-risk triples. Q34 now asks the same kind of question as Q49 in the same exam, in the same form:
  - Both are skill 1.D and ask "which entry should staff record" (Q34) or "which risk entry correctly documents the likelihood, impact and overall risk" (Q49).
  - Both answer with a three-part rating.
  - Both give a frequency cutoff for likelihood and a harm cutoff.
  - Both use the same trap: counting people instead of occasions. In Q34, D's tag `visitor-count-for-days` is backed by the "about 60 visitors a day" detail and D's note on "the 120 visitors a year". In Q49, C's tag `staff-count-as-frequency` comes with "because six clerks have access".

  Once names and numbers are removed, the component step is the same in both items: count occasions against a stated cutoff, ignore the head count, apply the harm cutoff and write the triple. The decisive step differs only partly. Q34's A-versus-C split rests on EK 2.2.C.4, because the stem does not state the combination rule, while s05 states "Two moderate ratings give moderate risk". A student who meets Q34 on p.12 has already practised the trap that Q49's option C sets 15 questions later. This is a repeated decision and a near-interchangeable option format, not a wrong key. The LOs differ (2.2.C physical, 5.1.C data), and both items are individually sound.
- **Verified by opening:** both item records at this build (`key`, `options`, `misconception_tags`, `option_evidence`), section-i.pdf p.12 and the s05 page in pdftotext, and the four 1.D rows (Q10, Q34, Q40 and Q49) in the fingerprint listing I generated from the records. Q10 evaluates a register entry against test evidence. Q40 also documents an overall rating from two stated conditions, which is natural for skill 1.D, but its options are single ratings with reasons and it sets no head-count trap. The finding therefore rests on the Q34-Q49 pair alone: the same triple and the same trap.
- **Candidate fix (a candidate only, P18/P26):** Remove the head-count lure from Q34 so that D's likelihood error rests only on counting the escorted weekly tours (`supervised-visits-counted`). For example, drop "about 60 visitors a day" from the stem and the "120 visitors a year" clause from D's note, and remove `visitor-count-for-days`. Another option is to phrase Q34's options as a register line, not as a likelihood/harm/overall triple. Either change keeps the key, the slot and the EK 2.2.C.4 decision.
- **Status:** open.

**Observations without deduction.**

- **Q2.** Option C's "sign-in page" repeats row 3's wording. D's "passwords" also repeats the stem, and the decisive word "Counterfeit" does not appear in the log ("posing as" does). I see no cue strong enough for a deduction on an easy 1.A item. The key is the longest option (24 characters against 22, 19 and 17), but these are two- or three-word labels in alphabetical order. Across the form the key is uniquely longest in 7 of 60 items.
- **Hook `permissions.remaining-change`.** The hook does not check that an entry's finding and its fix name the same permission. "Group and others can still read the file; remove their write permission" would pass, because the finding is true and the fix meets the requirement. This matches the recipe row in `docs/drafting/verify-hooks.md` and does not affect Q59, whose four entries each pair a finding with its own permission. I recomputed Q59 by hand (777 → `go-x` → 766 → `go-w` → 744). This is a note for future items that reuse the recipe, not a defect in this exam.

## Criterion notes

**C1 Item correctness: 100.** All four saved answers equal the key (records `key:` C, D, C, B; `sealed/answer-key.pdf` rows 2, 11, 34 and 59). Each item has exactly one defensible option, as the reasoning above shows.

- **Q2.** Every row is consistent: the times rise, both name records apply to one name, and the address in row 3 matches row 2. The explanation and all four notes are true of the log. In particular, "consistent with reuse" in D's note and the explanation claims only what row 4 supports.
- **Q11.** The new explanation sentence ("Packets bound for the workshop server pass through the NIPS, which can recognize the attack in them on its own") is true and agrees with D and with the record.
- **Q34.** The arithmetic holds: 12 × $6 = $72 < $100, and 2 < 4. D's note rests on 2 × 60 = 120. `kind: none` is right, because the overall rating comes from the EK and not from a stated formula.
- **Q59.** The item is `computed` with `permissions.remaining-change`. `apcy verify exams/exam-2` reports ok (14 script-verified, 46 conceptual), and q59 is not in the conceptual list. My hand computation matches it. The explanation's code spans (`-rwxrwxrwx`, `chmod go-x pump.sh`, `-rwxrw-rw-`, `-rwxr--r--`) are correct. `tests/test_verify_remaining_change.py` passes (included in the 44 tests I ran).

**C2 Alignment: 100.** I checked each item against the certified index. `git diff 13f1685 d1e93ac6 -- specs/` touches only `specs/ui/`, and the wall-log shows no reopening.

| Item | Index entries | Skill | Fit |
|---|---|---|---|
| Q2 | 3.1.A.3 (credential harvesting through a counterfeit login site, with DNS poisoning by an impostor name server as the named example) | 1.A | Naming the exposure route is exactly that EK. Easy and 52 s are honest. |
| Q34 | 2.2.C.4 ("little value together with a small chance of exploitation makes a physical vulnerability low risk"); A's moderate reading is the 2.2.C.3 foothold case, correctly excluded | 1.D (record the rated probability and damage) | Fits. Medium and 74 s are honest for 139 words and three ratings. |
| Q59 | 5.2.D.5 and 5.2.D.7 (symbolic chmod with u/g/o/a) | 2.D (put a mitigation in place and record it) | Fits the "follow-up entry". Medium and 75 s are honest. |
| Q11 | unchanged apart from the explanation | - | - |

For all four, `ai_support: none` is right and the id nesting holds. Nothing the keys need lies outside the index.

**C3 Distractors: 100.** I tried each option against the stem.

- **Q2.** The options are parallel labels in alphabetical order (`option_order: fixed`). Each distractor names a real exposure route that a student could pick from partial reading. The tags `exposure-at-device`, `redirection-as-interception` and `harvest-as-guessing` match those errors.
- **Q34.** The options are four parallel triples, 42-48 characters long, with B the longest. A and C share the right components, so the overall inference decides between them. B and D each misread one cutoff. Convergence does not single out the key: by shared components, A and C tie at 5, and B and D score 3 each. The tags match the errors. `option_evidence` is true and specific.
- **Q59.** The options are four parallel finding-plus-fix entries, 73-77 characters long, with D, a distractor, the longest. A ignores the command already run, C leaves out the others class, and D reads `o` as owner. The tags `applied-change-ignored`, `class-left-out` and `others-read-as-owner` match.

For all three, `judgment: false` and `runner_up: null` suit one-answer items. `keys check --complete` is ok across all five exams, and the key letters stay 15/15/15/15 at the planned positions.

**C4 Novelty and leakage: 100.** `apcy dupes` reports 385 items and 70 FRQ parts, with 0 failing, 0 waived, 0 reported and 0 leak candidates. I read `build/dupes.md` and `build/leaks.md` ("Candidates: 0").

- **Q2.** Q2 gives nothing to Q16 (MAC flooding from a switch address surge, with ARP ruled out) or to Q23 (otern's failure burst as online guessing). Q23's key does not explain Q2, and Q2's D note does not decide Q23. No option names an attack technique, so the old Q2's ARP, DNS, MAC and DoS option set is gone.
- **Q59.** The key (remove write from group and others) does not repeat the FRQ permission task (numeric `chmod 640` on calibration.csv).
- **Q34.** Q34 shares its scenario family (Cinderbay) with Q1 and Q10 but no decision with either. Its overlap with Q49 is a diversity matter and is recorded under C7 (P15).

The fingerprints (classify/misdirected-name-record, apply-rule/unlikely-low-value-loss, apply-rule/symbolic-execute-removal) are true of the items. `novelty: original` holds.

**C5 Whole-exam construction: 100.** The exam hash changed, so I reran the whole-exam gates on this build:

- `blueprint conform --complete exams/exam-2`: ok (notice: one exam, so the batch reading-load mean is not checked). The same command over `exams/exam-[1-5]`: ok (5 exams).
- `keys check --complete`: ok for exam-2 and for all five.
- `validate exams/exam-2`: ok. `blueprint check`: ok (5 blueprints).
- `python tests/test_exam_readme.py exam-2`: exit 0. It reprints the README counts: units 6/10/14/14/16, skill categories 20/23/17, stimulus mix 4/8/4/14/10/20, difficulty 14/32/14, answers 15 each, reading load 6,305 words, time 3,993 s and exam hash `3dc04212...ebe7`. `pytest tests/test_exam_readme.py` passed.

No slot field changed, so the unit, skill, stimulus, difficulty and key counts hold. The reading load rose from 6,196 to 6,305 words, and the time rose by 17 s to 3,993 s. Both are realistic against 80 minutes plus the FRQ plan. Directions, timings, the FRQ plan and the R3 and R6 assumptions are unchanged.

**C6 FRQ: 100.** Not in the changed scope. The frq_hash `914727d9...` is unchanged since my round 2 full solve (14/14). `frq check exams/exam-2/frq.yaml` passes (2 script-verified, 12 judgment-only).

**C7 Diversity: 98.** I grouped the items by LO, skill, task shape, evidence kind, direction, scenario and misconception, using a listing generated from all 60 records.

- **Q2** keeps its 3.1 neighbours apart: Q10 rates traffic integrity, Q33 rates switch exposure, and Q16 traces MAC flooding.
- **Q59** is Exam 2's only 5.2.D item and is separate from the FRQ permission task. Its new remedy direction ("what is left after a change") appears nowhere else in the exam.
- **Q11** changed only its explanation.
- **Q34** repeats Q49's risk-entry decision and head-count trap (opus-r6-01).

The key spread is 15/15/15/15, with no content pattern in the letters.

**C8 Presentation: 100.** I viewed each scoped page as a 150 dpi raster and checked its pdftotext.

- **section-i.pdf p.1.** The header and directions are present. Q1's table and options follow. Q2's caption ("LOG Oatspire Radio staff site records") is shown, and its four rows wrap with continuation arrows and keep their row numbers 1-4. The stem and the four short options come next, then Q3, above the footer ("1"). Nothing is clipped.
- **p.12.** Q34's two paragraphs and options A-D appear in full, followed by Q35's terminal block and Q36's seven-row log and options, above the footer.
- **p.20.** Q57's terminal block and options and Q58's five-row log with its continuation arrow appear. The rest of the page is blank because Q59 does not fit. This is a page break, not a defect.
- **p.21.** Q59's three-line terminal block (prompt, listing, chmod) sits with its stem and four entries. Q60 follows. The curly apostrophe in "group’s" and "owner’s" renders.
- **explanations.pdf pp.1-7 and 9-16.** Every block from Q1 to Q60 on these pages carries "Answer X" equal to the key, its paragraph and rows A-D. I checked the Q2, Q11, Q34 and Q59 blocks against their records word for word. Q59's code spans render in monospace. Pages break between questions with no split blocks. p.16 holds Q60 alone. The text is student-facing, with no production notes.

There are no removed pages. The other 49 pages have the same digests as my round 5 rows, so their earlier inspection carries over (P33).

**C9 Other: 100.** Light verification (orchestrator ruling of 2026-12-20). `gh api .../commits/<sha>/statuses` returned no statuses for d1e93ac6 or for the content commit 0755571e. The verified-content and verified-guard statuses were therefore pending when I scored this criterion. I cite the drafter's result from `318-summary.md`: `make -k check` with PDFs removed exited 0, with 5,039 passed and 29 skipped, and guard, council check and dupes all passed. The orchestrator confirms the statuses before merge. I ran `make setup` (ok) and every command in `exams/exam-2/README.md`'s ENV-PY block except `make check`:

- validate;
- verify;
- blueprint conform --complete;
- keys check --complete;
- compile;
- compile --check;
- `tests/test_exam_readme.py exam-2`.

Every command exited 0. `registry check` passed, `lint safety` passed, and `lint style` passed; its only warnings are the three known fx-verify fixture option lengths (q02, q08, q09). After the host compile, `build/exam-2/hashes.json` was byte-identical to `hashes-astra-r9.json`. `pytest tests/test_verify_remaining_change.py tests/test_exam_readme.py` gave 44 passed.

The identifiers belong to Exam 2's namespace: Oatspire Radio, the `.test` domain, 203.0.113.0/24 (a documentation range), Cinderbay Kilns, Spiralfin and pond-fs. The content is introductory and defensive. The new hook is confined to `tools/apcy/verify/hooks/permissions.py`, with its own test file and a docs row. It changes no existing hook. I did not run `apcy guard` in the worktree, where it lists the gitignored render output. I did not run the ENV-PDF qualification script; the container render (render check 0 failures) stands in for it.

## Coverage

I read these in full:

- **Booklet.** section-i.pdf pp.1, 3, 12 and 21 in pdftotext, before any key. I read p.8 in the same pass while locating Q11.
- **Pages for C8.** section-i.pdf pp.1, 12, 20 and 21, and explanations.pdf pp.1-7 and 9-16, each at 150 dpi and in pdftotext.
- **Records.** `items/q02.yaml`, `q34.yaml` and `q59.yaml` in full, the `q11.yaml` diff, and `q49.yaml` with the s05 page. I also generated a fingerprint and slot listing of all 60 records and the option lengths of all 60.
- **Tooling.** The hook diff in `tools/apcy/verify/hooks/permissions.py` and the recipe row in `docs/drafting/verify-hooks.md`.
- **Build files.** `exams/exam-2/README.md`, `build/exam-2/hashes.json` and `pages.json`, `build/dupes.md`, `build/leaks.md`, and `sealed/answer-key.pdf`.
- **Specs.** `specs/framework/unit-2.yaml` 2.2.C, `unit-3.yaml` 3.1.A, `unit-5.yaml` 5.2.D, and `skills.yaml` 1.A, 1.D and 2.D. I checked the wall-log's certification status at `13f1685` without following any link into `audits/`.
- **Reviews and notes.** These were all opened after the solves were saved: the drafter summary (`318-summary.md`), my round 5 report, and the ledger, including Astra round 9's entry and page rows. I did not open Astra's or Fable's reports.

I did not read or do the following:

- I did not re-solve the other 56 items or the FRQ. They carry over at unchanged hashes (P34).
- I did not re-inspect the 49 pages whose digests are unchanged.
- I did not run `make check`, per the light-verification ruling. I did not run `apcy guard` or the ENV-PDF qualification script.
- I did not open the CED, `bluebook-refs/`, `clones/` or `audits/` (P1).

## Ledger entry

The round is appended to `reviews/exam-2/ledger.yaml`. It has four covered items at their current hashes, one open finding and 68 `pages` rows copied from `build/exam-2/pdf/pages.json`. `reviews/exam-2/hashes-opus-r6.json` is a copy of `build/exam-2/hashes.json`.

```yaml
- stage: opus
  reviewer_model: claude-opus-5-5
  date: '2026-12-20'
  exam_hash: 3dc0421245e584040d4ede5e0160665b8379728ef203419c98515f673804ebe7
  scores: {'1': 100, '2': 100, '3': 100, '4': 100, '5': 100, '6': 100, '7': 98, '8': 100, '9': 100, overall: 98}
  covered_items:
  - {id: exam-2-q02, hash: 80d91314d2a5229abcfdea26100a2e45034a2fbf30c1ce2b418a3aea4a8f6605, full_solve: true}
  - {id: exam-2-q11, hash: 50a4b392447a730fc73abae969e802426243f93b625c6dce2ea2b45a5bc447cc, full_solve: true}
  - {id: exam-2-q34, hash: 72222ffc9cb2f780d0cb7012f921145d462eef00855eaefb350c89be9fedf10a, full_solve: true}
  - {id: exam-2-q59, hash: b90ffe851765530ff6f8ba78b980eed3ca3682a35e6cb6cf244fae7e9fd3fd61, full_solve: true}
  findings:
  - {id: opus-r6-01, status: open, item: exam-2-q34, criterion: '7', summary: Q34 now repeats Q49's likelihood/harm/overall risk entry and its head-count-for-frequency trap.}
  report: reviews/exam-2/opus-r6.md
  pages: [68 rows from build/exam-2/pdf/pages.json]
```
