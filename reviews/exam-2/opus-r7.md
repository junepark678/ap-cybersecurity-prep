# Exam 2 Opus review, round 7

## Header

| Field | Value |
|---|---|
| Exam | exam-2 |
| Stage | opus |
| Round | 7 |
| Reviewer model | claude-opus-5-5 |
| Date | 2026-12-20 |
| exam_hash | `7a8652e3a47de270aa307ef5c37484657221608a725375422848aed698353732` |
| Scope | changed (ruling R16): exam-2-q34; criteria 5, 7 and 9 for the whole exam (P32); criterion 8 on section-i.pdf p.12 and explanations.pdf p.9 (P33), no removed pages; unresolved finding opus-r6-01 (P30) |
| Source | commit bc296a464fc71b3e9c915d7be2b7e638d18a33fd (`fix/318-exam2`, issue #318; content commit 056814c5) checked out as `review/e2-opus-r7`, rendered in the container (`render-container.sh`, render check 0 failures) |
| Review brief | `docs/drafting/review-brief.md`, sha256 ddc09a47...eddd27 (unchanged since round 6) |
| Build | `build/exam-2/hashes.json` sha256 2baa6bed...48239a9 (byte-identical to `hashes-astra-r10.json`); manifest `f998a6a08be1...` (unchanged); frq_hash `914727d928bb...` (unchanged); `pages.json` sha256 438ac150...4ead05, 68 rows |

`uv run apcy council next exam-2` confirmed this scope at this build: stage opus, `scope.type` changed with exam-2-q34 only, criteria 1-9 and overall, criterion 8 scope `changed` with section-i.pdf p.12 and explanations.pdf p.9, no removed pages, and `unresolved_findings: [opus-r6-01]`. The build's exam_hash equals the Exam row of `exams/exam-2/README.md`.

Against my round 6 `hashes-opus-r6.json`, only `exam_hash` and exam-2-q34's item hash differ (`72222ffc9cb2...` → `448d99a93365...`). Against my round 6 `pages` rows, exactly the two scoped pages changed; the other 66 digests are identical. `git diff 13af6ca4 bc296a46 --stat` shows `items/q34.yaml`, the README statistics and hash, and Astra's round 10 files. No `specs/` file changed, so the index certification I checked in round 6 still applies.

**Blind solve (P9, P31).** I solved Q34 from the Section I booklet (section-i.pdf p.12 at 150 dpi and in pdftotext) before I opened `sealed/`, the key, the item record, the diff, the drafter's notes for this round, any ledger or any report. I saved the solve to the bundle's `solve-table.yaml` with a scratch copy and did not edit it afterwards:

| Saved file | sha256 |
|---|---|
| `build/review-bundle/exam-2/opus/solve-table.yaml` | `66542466b5395db0ba7cb92ed9154da9bb9b9c0199af0caffa5076817890258c` |

The other 59 items and the FRQ keep my earlier full solves at unchanged hashes (P34).

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 34 | exam-2-q34 | `448d99a93365` | C | C | yes | agree | - (opus-r6-01 fixed) |

**Solve reasoning, recorded before the key.** Likelihood counts days on which visitors reach the shelf without staff. The weekly tour has a guide, so only the two open studio days count; 2 < 4, so likelihood is low (rules out D). Harm is the cost of replacing what could be taken: 12 × $6 = $72 < $100, so harm is low. The $900 kiln load is a dependent loss, not what is taken (rules out B). With both components low, an unlikely theft of a low-value item is low overall risk, not moderate (rules out A). One answer: C.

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
| 7 Diversity inside the exam | 100 | - (opus-r6-01 fixed) |
| 8 Presentation | 100 | - |
| 9 Other findings | 100 | - |
| Overall | 100 | lowest of 1-9 |

## Findings

No new findings this round.

### opus-r6-01 (earlier finding, P30)

- **Criterion:** 7. **Severity:** minor, 2 in round 6.
- **Round 6 finding:** Q34 repeated Q49's three-part risk entry together with its people-instead-of-occasions trap (Q34 D backed by "about 60 visitors a day" and the "120 visitors a year" note, tag `visitor-count-for-days`; Q49 C "because six clerks have access", tag `staff-count-as-frequency`).
- **Change (056814c5):** The stem's last sentence of the first paragraph now reads "On two open studio days a year, visitors pass it with no staff present." D's note now reads "Likelihood counts days without staff, not the weekly guided tours. The two open studio days are fewer than four, so likelihood is low." `visitor-count-for-days` is removed from `misconception_tags`, and the explanation's head-count clause is gone. Options, key, slot, fingerprint, scenario and the A-versus-C decision are unchanged.
- **Verified by opening:** `exams/exam-2/items/q34.yaml` at this build (stem, `option_evidence`, `misconception_tags`, `explanation`), the diff `13af6ca4..056814c5`, section-i.pdf p.12 and explanations.pdf p.9 at 150 dpi, and `exams/exam-2/items/q49.yaml` (stem, options, tags). No number of people appears anywhere in Q34's stem, options, notes or explanation. A repository search finds `supervised-visits-counted` only in q34.yaml, and `staff-count-as-frequency` stays Q49's alone.
- **Assessment:** The repeated trap is gone. D's likelihood error now rests on counting escorted weekly tours, a supervision misreading that Q49 does not test. What remains shared is that both are skill 1.D items whose answer is a likelihood/impact/overall entry. As I noted in round 6 for Q40, documenting a rated risk is what skill 1.D asks for, so that shape alone is not a repeated decision. The decisive steps now differ: Q34 turns on EK 2.2.C.4 (the stem gives no combination rule, and A and C differ only in the overall rating), while Q49 turns on frequency read from access rights under s05's stated combination rule ("Two moderate ratings give moderate risk"), with its own head-count lure.
- **Status:** open → **fixed**.

There is no `reviews/exam-2/disputes.md`, and no other Opus finding is open or disputed.

## Criterion notes

**C1 Item correctness: 100.** My saved answer equals the key (record `key: C`; `sealed/answer-key.pdf` row 34 "C 1.D 2.2.C 2.2 medium"). Exactly one option is defensible, as the solve shows. Every fact holds: 12 × $6 = $72 < $100 and 2 < 4. The stem no longer states the visitor count, and no note or explanation sentence relies on it. The explanation and all four notes are true of the stem. `verification: {kind: none}` is right, because the overall rating comes from EK 2.2.C.4 and not from a stated formula. `apcy verify exams/exam-2`: ok (14 script-verified, 46 conceptual; q34 in the conceptual list).

**C2 Alignment: 100.** The item stays on LO 2.2.C, EK 2.2.C.4 ("Little value together with a small chance of exploitation makes a physical vulnerability low risk", `specs/framework/unit-2.yaml`), and A's moderate reading is the 2.2.C.3 foothold case, which is correctly excluded. Skill 1.D fits recording the rated likelihood, harm and overall risk. `ai_support: none` is right. The difficulty stays medium, which is honest. `est_seconds` 74 → 72 for 135 words, two cutoffs and the combination step is realistic and in line with Q7 and Q22. No slot field changed.

**C3 Distractors: 100.** The options are unchanged: four parallel triples, 42-48 characters, with B (a distractor) the longest. D is still plausible without the head count, because a student who counts the weekly guided tours as exposure days gets 52 days, which is four or more, so likelihood is high. D is decidably wrong because the stem says a guide stays with each tour. The tags now match the errors one to one: A `low-ratings-raised-to-moderate`, B `harm-from-dependent-asset`, D `supervised-visits-counted`. `option_evidence` is true and specific. `judgment: false` and `runner_up: null` suit a one-answer item. `keys check --complete` is ok for exam-2 and for all five exams.

**C4 Novelty and leakage: 100.** `apcy dupes`: 385 items, 70 FRQ parts; 0 failing, 0 waived, 0 reported, 0 leak candidates. I read `build/dupes.md` and `build/leaks.md` ("Candidates: 0"). Removing the head count adds no fact that bears on another item. Q34 still shares only its scenario family (Cinderbay) with Q1 and Q10, and no decision. The fingerprint (apply-rule / scenario-fact / forward / unlikely-low-value-loss) and `novelty: original` hold.

**C5 Whole-exam construction: 100.** The exam hash changed, so I reran the whole-exam gates on this build:

- `blueprint conform --complete exams/exam-2`: ok. Over all five exams: ok (5 exams, including the reading-load mean band).
- `keys check --complete`: ok for exam-2 and for all five.
- `validate exams/exam-2`: ok. `blueprint check`: ok (5 blueprints).
- `python tests/test_exam_readme.py exam-2`: exit 0; `pytest -q tests/test_exam_readme.py`: 7 passed. The README now gives a reading load of 6,301 words, a time of 3,991 s and exam hash `7a8652e3...3732`.

No slot field changed, so the unit, skill, stimulus, difficulty and key counts hold. The reading load and time fell by 4 words and 2 s, which is still realistic. Directions, timings, the FRQ plan and the R3 and R6 assumptions are unchanged.

**C6 FRQ: 100.** Not in the changed scope. The frq_hash `914727d9...` is unchanged since my round 2 full solve (14/14).

**C7 Diversity: 100.** opus-r6-01 is fixed, as above. Of the four 1.D items, Q10 evaluates a register entry against test evidence, Q40 gives single ratings with reasons from two stated conditions, Q49 rates frequency from access rights under a stated rule, and Q34 rates exposure days and replacement cost and then applies EK 2.2.C.4 with no rule given. No two now share a trap or a decisive step. The key spread is still 15/15/15/15, with no content pattern in the letters.

**C8 Presentation: 100.** I viewed both scoped pages at 150 dpi and checked their pdftotext.

- **section-i.pdf p.12.** Q34's two paragraphs and options A-D appear in full. The new sentence ends the first paragraph on its third line. Q35's terminal block and options and Q36's seven-row log and options follow, above the footer ("12"). Nothing is clipped, and the page breaks are unchanged.
- **explanations.pdf p.9.** Q33, Q34 and Q35 blocks are shown, each with "Answer X" equal to the key. I checked Q34's explanation and notes A-D word for word against the record. p.10 still opens with Q36 (its digest is unchanged). The text is student-facing, with no production notes.

There are no removed pages. The other 66 pages keep the digests of my round 6 rows, so their earlier inspection carries over (P33).

**C9 Other: 100.** Light verification (orchestrator ruling of 2026-12-20). `gh api .../commits/<sha>/statuses` returned no statuses for bc296a46 or for the content commit 056814c5, so verified-content and verified-guard were pending when I scored this criterion. I cite the drafter's result in `318-summary.md` ("Fix round after Opus r6"): `make -k check` with PDFs removed exited 0, with 5,039 passed and 29 skipped, and guard, content lint, study checks, council check and dupes passed. The orchestrator confirms the statuses before merge. I ran `make setup` (ok) and every command in `exams/exam-2/README.md`'s ENV-PY block except `make check`:

- validate;
- verify;
- blueprint conform --complete;
- keys check --complete;
- compile;
- compile --check;
- `tests/test_exam_readme.py exam-2`.

Every command exited 0. `registry check` passed, `lint safety` passed, and `lint style` passed; its only warnings are the three known fx-verify fixture option lengths (q02, q08, q09). After the host compile, `build/exam-2/hashes.json` was byte-identical to `hashes-astra-r10.json`. The changed text keeps Exam 2's fictional namespace (Cinderbay Kilns) and is introductory and defensive. I did not run `apcy guard` in the worktree, where it lists the gitignored render output. I did not run the ENV-PDF qualification script; the container render (render check 0 failures) stands in for it.

## Coverage

I read these in full:

- **Booklet.** section-i.pdf p.12, at 150 dpi and in pdftotext, before any key.
- **Pages for C8.** section-i.pdf p.12 and explanations.pdf p.9, each at 150 dpi and in pdftotext.
- **Records.** `items/q34.yaml` in full and its diff from round 6; the stem, options and tags of `items/q49.yaml`.
- **Build files.** `exams/exam-2/README.md` and its diff, `build/exam-2/hashes.json` (compared with `hashes-opus-r6.json`), `pages.json` (compared with my round 6 rows), `build/dupes.md`, `build/leaks.md`, and `sealed/answer-key.pdf` row 34.
- **Specs.** `specs/framework/unit-2.yaml` 2.2.C.3 and 2.2.C.4.
- **Reviews and notes.** These were all opened after the solve was saved: the drafter summary (`318-summary.md`, "Fix round after Opus r6"), my round 6 report, and the ledger's round list and my round 6 rows. I did not open Astra's or Fable's reports.

I did not read or do the following:

- I did not re-solve the other 59 items or the FRQ. They carry over at unchanged hashes (P34).
- I did not re-inspect the 66 pages whose digests are unchanged.
- I did not run `make check`, per the light-verification ruling. I did not run `apcy guard` or the ENV-PDF qualification script.
- I did not open the CED, `bluebook-refs/`, `clones/` or `audits/` (P1).

## Ledger entry

The round is appended to `reviews/exam-2/ledger.yaml`. It has one covered item at its current hash, opus-r6-01 marked fixed, and 68 `pages` rows copied from `build/exam-2/pdf/pages.json`. `reviews/exam-2/hashes-opus-r7.json` is a copy of `build/exam-2/hashes.json`.

```yaml
- stage: opus
  reviewer_model: claude-opus-5-5
  date: '2026-12-20'
  exam_hash: 7a8652e3a47de270aa307ef5c37484657221608a725375422848aed698353732
  scores: {'1': 100, '2': 100, '3': 100, '4': 100, '5': 100, '6': 100, '7': 100, '8': 100, '9': 100, overall: 100}
  covered_items:
  - {id: exam-2-q34, hash: 448d99a9336587f7d0b2eb94cfe68e8de212eff8e786acf98909e4ee2c249db2, full_solve: true}
  findings:
  - {id: opus-r6-01, status: fixed, item: exam-2-q34, criterion: '7', summary: Q34 no longer repeats Q49's head-count-for-frequency trap; D's likelihood error now rests on counting the guided tours.}
  report: reviews/exam-2/opus-r7.md
  pages: [68 rows from build/exam-2/pdf/pages.json]
```
