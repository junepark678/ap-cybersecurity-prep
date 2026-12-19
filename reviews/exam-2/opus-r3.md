# Exam 2 Opus review, round 3

## Header

| Field | Value |
|---|---|
| Exam | exam-2 |
| Stage | opus |
| Round | 3 |
| Reviewer model | claude-opus-5-5 |
| Date | 2026-12-20 |
| exam_hash | `dc884e743f7e48103692b23e13719426895594ba1231c05e9739c1933a27326d` |
| Scope | changed (ruling R16): exam-2-q60; criteria 5, 7 and 9 for the whole exam (P32); criterion 8 on section-i.pdf page 20 and explanations.pdf page 15 (P33), no removed pages |
| Source | commit 3b75f334e90c50047b6cf331cf392011f70e4587 on branch `review/opus-r3-2`, rendered in the container (`render-container.sh`, render check 0 failures) |
| Review brief | `docs/drafting/review-brief.md`, sha256 ddc09a47...eddd27 |
| Build | `build/exam-2/hashes.json` sha256 91b9ec76...0e0977; manifest `f998a6a08be1...`; frq_hash `914727d928bb...` (unchanged); `pages.json` sha256 9eb29582...10f69b, 66 rows |

`uv run apcy council next exam-2` confirmed this scope at this build: stage opus, `scope.type` changed with the single item exam-2-q60, criteria 1-9 and overall, criterion 8 scope `changed` with section-i.pdf page 20 and explanations.pdf page 15, no removed pages, and the unresolved finding opus-r1-07. The exam_hash matches the hash the task named.

The diff since my round 2 commit (`git diff 925ca60 3b75f33 -- exams/exam-2`) touches only `items/q60.yaml` and the README counts and hashes. The FRQ, the stimuli, the layout and the other 59 records are unchanged.

**Blind solve (P9, P31).** I re-solved Q60 from the Section I booklet (page 20, pdftotext and a 150 dpi PNG). I opened no key, item record, explanation, ledger or earlier report until the solve was saved. The solve was saved at 2026-12-20T01:49:29+09:00 and was not edited afterwards:

| Saved file | sha256 |
|---|---|
| `build/review-bundle/exam-2/opus/solve-table.yaml` (and a scratch copy) | `4500ff182b37ce2c76d7ba2e77e0c152253942a77c96c837e28169127044d9b8` |

The other 59 items and the FRQ keep my earlier full solves. Each hash in `build/exam-2/hashes.json` equals the hash in my round 1 or round 2 `covered_items` (P34).

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 60 | exam-2-q60 | `880cf9ee9ad1` | D | D | yes | flawed | opus-r3-01 |

**Solve reasoning, recorded before the key.** The second orchard has two internet entry points. The wired line enters at the packing barn and is used in normal operation. The radio link enters at the hilltop well house and is used as backup. The private cable joins the barn and the well house, and the grading hut hangs off the barn through a local switch. A firewall belongs at each place data enters from the internet, so the live path is filtered in either mode. That gives D. A filters the barn line and the internal cable, so the well house and the radio link have no boundary filter during backup. B leaves the barn line unfiltered in normal operation. C filters two internal paths and leaves both lines open. There was no tie and nothing was missing.

FRQ: not in scope. The frq_hash is unchanged and my round 2 full solve (14/14) carries over.

## Scores

| Criterion | Score | Findings that lowered it |
|---|---|---|
| 1 Item correctness | 100 | - |
| 2 Framework alignment and calibration | 100 | - |
| 3 Distractor quality and answer spotting | 99 | opus-r3-01 |
| 4 Novelty and leakage | 100 | - |
| 5 Whole-exam construction | 100 | - |
| 6 FRQ and scoring guidelines | 100 | - |
| 7 Diversity inside the exam | 100 | - |
| 8 Presentation | 100 | - |
| 9 Other findings | 100 | - (opus-r1-07 fixed) |
| Overall | 99 | lowest of 1-9 |

## Findings

### opus-r1-07

- **Criterion:** 9
- **Severity and deduction:** was Minor, -1; now none
- **Location:** Section I page 20, Question 60 (`items/q60.yaml`); section-ii.pdf page 1, S1 map and inventory
- **Rule:** C9 item 4
- **Finding:** The stem now reads "Dewbasket Orchards runs a second orchard with two independent internet connections, a wired line at its packing barn and a backup radio link at its hilltop well house. A private cable joins these two buildings. The grading hut connects to the packing barn through a local switch." This resolves both parts of the round 2 finding.
  - **Names.** I searched every exam-2 record (`items/*.yaml`, `frq.yaml`, `stimuli/`, `figures/`, README) for barn, well house, hilltop, grading, hut, packing and "second orchard". The new names occur only in q60.yaml. S1 names its buildings NORTH BLOCK, SOUTH BLOCK, BARREL STORE, ORCHARD IRRIGATION SHED and RIDGE PUMP HOUSE, and its switches as "the shed switch" and the pump house's dedicated switch. None of these matches a Q60 name. "Barrel store" and "packing barn" are distinct. The only other Dewbasket item is Q22, a stolen laptop (harvest-ws), which names no building. The word "radio" appears in S1 and S2 as the sensor radio network, a local sensor link that is not an internet connection. Q60's "backup radio link" is explicitly an internet connection of the second orchard, so the two do not collide.
  - **Site relationship.** "Its packing barn" and "its hilltop well house" tie both buildings to the second orchard. "These two buildings" can only mean the barn and the well house, so the cable can no longer be read as a link between the two orchards. The hut's attachment is stated. The options now use the same nouns as the stem ("barn line", "cable between buildings", "hut switch", "radio link").
  - **Agreement with Section II.** A student who reads both sections meets two orchards with different buildings, and nothing in either section contradicts the other.
- **Opened to verify:** section-i-20.png at 150 dpi and pdftotext of page 20; items/q60.yaml; frq.yaml S1 to S2; items/q22.yaml; a grep of exams/exam-2; the q60 diff 925ca60..3b75f33.
- **Status:** fixed

### opus-r3-01

- **Criterion:** 3
- **Severity and deduction:** Minor, -1
- **Location:** `items/q60.yaml` `option_evidence.A`; rendered on explanations.pdf page 15, Question 60, row A
- **Rule:** Content rule 6.1 (option_evidence "is true of the printed text"); C3 item 4
- **Finding:** Row A reads "The independent radio link bypasses both filters." Under option A, the firewalls sit on the barn line and on the private cable. The stem now states that the cable "joins these two buildings", the packing barn and the well house where the radio link lands. In backup, radio traffic bound for the barn or the grading hut therefore crosses the cable filter. Only the well house segment and the radio link's own boundary go unfiltered. The line overstates the case, and a student who checks it against the stem will find that it does not hold for most of the network.

  The item's own `runner_up.why` states the defect correctly: A "leaves the independent radio link at the well house unfiltered". The key is not affected. D is still the only pair that puts a filter at both internet entry points (EK 3.4.C.3), and D covers everything A covers, plus the well house.

  The same sentence was in the round 2 record, where the cable "joins the sites", and I did not flag it then. I am raising it now because the rename fixes the cable's two ends to named buildings, which makes the overstatement checkable against the printed text, and because this round re-scores C3 for Q60.
- **Opened to verify:** items/q60.yaml (stem, option_evidence, runner_up, explanation); explanations-15.png at 150 dpi; section-i-20.png; specs/framework/unit-3.yaml 3.4.C.3.
- **Candidate fix:** For example: "The radio link enters at the well house without a boundary filter, so the well house is exposed during backup." This is a candidate only (P18).
- **Status:** open

## Criterion notes

**C1 Item correctness: 100.** My saved answer D equals the key (`key.csv` row 60: D). The option is decidable from the stem alone, and the explanation paragraph is true. Q60 is `kind: none`, and it does need judgment: "best protects" asks for a ranking of placements, not a computation. `apcy verify exams/exam-2` reports ok (14 script-verified, 46 conceptual, Q60 among the conceptual). The stem agrees with itself: two internet connections, one cable, one switch, and every option names a component the stem defines. The overstatement in row A of the explanation is a rule 6.1 defect and is recorded once, under C3 (P15).

**C2 Alignment: 100.** Q60 is LO 3.4.C ("work out where in a network firewalls do the most good"), EK 3.4.C.3 ("a firewall belongs at every point where data enters or leaves the internal network on its way to or from the public internet") and skill 2.B ("choose a set of overlapping safeguards that together cover the known weaknesses"). The key follows directly from the EK, and choosing a pair of filters is a 2.B selection. Difficulty medium, 62 s, `ai_support: none` and the id nesting (3 / 3.4 / 3.4.C / 3.4.C.3) all hold. The stem grew from 90 to 97 words, which accounts for the README reading-load change from 6,179 to 6,186 words. I recounted that change myself. The estimated time is unchanged at 3,976 s.

**C3 Distractors: 99.** All four options are parallel noun phrases of 7 to 9 words. The key is not the longest (A, B and C are each 8 words and D is 7), and no option has an absolute or a grammar cue. Each distractor is plausible and decidably wrong. A is the runner-up, a misconception about an internal choke point. B omits the primary line. C confuses internal segmentation with boundary protection. The `misconception_tags` (private-cable-as-exit, omitted-barn-line, internal-coverage-only) match A, B and C. `judgment: true` with runner-up A is sound. The key stays at its planned letter (`keys check --complete` ok; A/B/C/D 15/15/15/15). One deduction: opus-r3-01.

**C4 Novelty and leakage: 100.** `apcy dupes` reports 385 items and 70 FRQ parts, with 0 failing, 0 waived and 0 reported pairs and 0 leak candidates. I read `build/dupes.md` and `build/leaks.md`. Q60 is the exam's only firewall-placement item. Q1 (3.4.D, rule order) and Q54 (3.4.B, shadowed deny) ask different decisions. Nothing in Section II gives away Q60's answer, and Q60 gives away no FRQ answer: S1 names one internet router (shed-edge) and the FRQ asks about rule evaluation, not placement. Fingerprint and `novelty: original` are true of the item.

**C5 Whole-exam construction: 100.** I reread the whole exam against this build: README counts, blueprint and key grid. `blueprint check` ok (5 blueprints). `blueprint conform --complete exams/exam-2` ok (notice: the batch reading-load mean is not checked with one exam). `keys check --complete` ok. `validate` ok. I recounted every count in `exams/exam-2/README.md` from the 60 records:
- units 6/10/14/14/16
- skill categories 20/23/17
- difficulty 14 easy, 32 medium, 14 hard
- 16 questions in 5 sets
- stimulus mix 4/8/4/14/10/20
- answers 15 of each letter

All of them match. Directions, timings and the FRQ plan are unchanged since round 2, and the R3 and R6 assumptions are still written as assumptions in the README.

**C6 FRQ: 100.** Not in the changed scope. The frq_hash `914727d9...` is unchanged since my round 2 full solve (14/14). `apcy frq check exams/exam-2/frq.yaml` passes (2 script-verified, 12 judgment-only). The renamed Q60 buildings do not touch any FRQ source, prompt or guideline.

**C7 Diversity: 100.** The Q60 change is a rename, so the item's LO, task shape (choose), evidence kind (scenario-fact), direction (remedy) and scenario keep their distinct place in the exam. The crossed-option count (9, none consecutive) and the key spread are as verified in round 2. Q58, Q59 and Q60 at the end of Section I are a log, a terminal and a stem-only scenario, with keys B, B and D. No run of identical work forms.

**C8 Presentation: 100.** I inspected the two changed pages at 150 dpi.
- **section-i.pdf page 20 (Q58-Q60).** The Q60 stem wraps over five lines, the four options are on one line each, nothing is clipped, and the numbering and footer ("20") are correct. Q58 and Q59 render as before.
- **explanations.pdf page 15 (Q57-Q60).** The Q60 explanation and the A-D rows render cleanly with "Answer D". They agree with the record, and the paragraph uses the new names (barn line, hut switch). The wording of row A is a content defect under C3 (opus-r3-01), not a layout one.

There are no removed pages. The other 64 pages are unchanged at their round 2 hashes, so their earlier inspection carries over (P33).

**C9 Other: 100.** I followed step 4a and did not run `make setup && make check`. `verified-content`/`verified-guard` were published on 3b75f334e90c50047b6cf331cf392011f70e4587, and the orchestrator confirms them before merge. From the repository root I ran the exam README commands except `make setup && make check`, and every one exited 0:
- `validate exams/exam-2`: ok
- `verify exams/exam-2`: ok, 14 script-verified and 46 conceptual
- `blueprint conform --complete exams/exam-2`: ok
- `keys check --complete exams/exam-2`: ok
- `compile exams/exam-2`: ok
- `compile exams/exam-2 --check`: ok
- `python tests/test_exam_readme.py exam-2`: printed the hash table, which matches the README

I also ran these:
- `blueprint check`: ok
- `dupes`: 0 failing
- `registry check`: passed
- `lint safety`: passed
- `lint style`: passed, with warnings only on the fx-verify fixtures
- `frq check exams/exam-2/frq.yaml`: passes

In this worktree `apcy guard` listed only the 14 PDFs my container render had written to the gitignored `build/exam-2/pdf` and `build/review-bundle`. That is an artifact of the review render. On a clean `git archive` export of 3b75f33, `apcy guard` passed. `build/exam-2/hashes.json` and `pages.json` were byte-identical before and after the gates.

The ENV-PDF `qualify-pdf.sh` step was not run. The container render (`apcy compile` and `apcy render` inside the Debian TeX image, render check 0 failures) stands in for it.

Identifiers stay in the exam-2 namespace. The new building names are generic nouns, not registry identifiers, and `registry check` passes. Content stays introductory and defensive. opus-r1-07 is fixed (see above).

## Coverage

Read in full:
- Booklet: section-i.pdf page 20 (pdftotext and a 150 dpi PNG), before any key.
- Pages for C8: section-i.pdf p.20 and explanations.pdf p.15 at 150 dpi.
- Records:
  - `items/q60.yaml` and `items/q22.yaml`
  - S1 and S2 of `frq.yaml`
  - a grep of every exam-2 record for the new names
  - the LO, fingerprint, key and scenario fields of the 3.4 items
  - `exams/exam-2/README.md`
  - `build/exam-2/key.csv`, `hashes.json` and `pages.json`
  - `build/dupes.md` and `build/leaks.md`
- Diff: `git diff 925ca60 3b75f33 -- exams/exam-2`.
- Specs and docs: `docs/drafting/review-brief.md`; `docs/drafting/content-rules.md` rules 6.1 and 6.5; `specs/framework/unit-3.yaml` 3.4.C; `specs/framework/skills.yaml` 2.B.
- Reviews: my round 2 report `reviews/exam-2/opus-r2.md` and the ledger, opened after the solve was saved. There is no `reviews/exam-2/disputes.md`.

Not read or not done:
- The other 59 items and the FRQ were not re-solved. They carry over at unchanged hashes (P34).
- The other 64 pages were not re-inspected. Their hashes are unchanged since my round 2 inspection.
- `make setup && make check` was not run, per ruling 4a.
- The ENV-PDF qualification script was not run. The container render stands in for it.
- The CED, `bluebook-refs/`, `clones/` and `audits/` were not opened (P1).

## Ledger entry

The round is appended to `reviews/exam-2/ledger.yaml`. It has one covered item (exam-2-q60 at its current hash), the restated finding opus-r1-07 (fixed) and the new finding opus-r3-01 (open). It also carries 66 `pages` rows copied from `build/exam-2/pdf/pages.json`. `reviews/exam-2/hashes-opus-r3.json` is a copy of `build/exam-2/hashes.json`.

```yaml
- stage: opus
  reviewer_model: claude-opus-5-5
  date: '2026-12-20'
  exam_hash: dc884e743f7e48103692b23e13719426895594ba1231c05e9739c1933a27326d
  scores: {'1': 100, '2': 100, '3': 99, '4': 100, '5': 100, '6': 100, '7': 100, '8': 100, '9': 100, overall: 99}
  covered_items:
  - {id: exam-2-q60, hash: 880cf9ee9ad1d3621092cca956b00e0c0dcc7372bcc660b16baf12c57b0b1194, full_solve: true}
  findings:
  - {id: opus-r1-07, status: fixed, item: exam-2-q60, criterion: '9'}
  - {id: opus-r3-01, status: open, item: exam-2-q60, criterion: '3'}
  report: reviews/exam-2/opus-r3.md
  pages: [66 rows from build/exam-2/pdf/pages.json]
```
