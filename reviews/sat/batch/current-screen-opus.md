# SAT batch screen: final independent review at the current digest (#408)

- Reviewer: Claude Opus 5.6 (`claude-opus-5-6`), acting as review sub-agent
- Date: 2026-12-24
- Subject: terminal screen dispositions attributed to `gpt-6.2-sol`, and the record changes since the previous screen
- **Disposition: ACCEPTED. No blocking issues.** Both earlier blockers are resolved.

The acceptance covers the 10,136 Sol dispositions of current detector matches and the seven Sol manual dispositions at the ledger digest below. It gives no blind-solve, timing or form-check credit. It does not judge any row attributed to `claude-opus-5-6`, including the 41 current detector matches those rows close and the Opus-attributed opening rows in round 26. Those rows were used only to check coverage and links.

## Digests

| Input | SHA256 |
|---|---|
| `reviews/sat/batch/screen.yaml` | `663cc47f576fae4a5d0d474a9b6b4964044fc7d2c52b44d17cb53e73b207c49c` |
| Round 27 inventory hash | `7cabc3e5c0612d418348cc140d80580d13a9256f73b2fe030e6a8009f55cd8de` |
| Previous screen ledger | `40d73fddf6fffe3e1d20cf50dd0d9307e2d115e1d4f9dc3e9493ca9be36a3654` |
| `registry/scenarios.yaml` | `b6a0dd0263091b1e3341d0bc10b34aa3899b85b7795cf8c4359d2c4108b977ca` |
| `tools/apcy/dupes/sat_screen.py` | `83c53d40f04bb9f7170e8dfa82aaa09da971a3599db40a92478300598457e094` |
| `tools/apcy/dupes/sat_screen_text.py` | `0128f95fad08ee89f4978d6eba9f1e180cc6775f4522e4cda791888b0524d9be` |
| `tests/test_sat_manifests.py` | `76f9c1218d44c89d23e8697060d6cd2d2a5ba9b1a1dfb3bc5b6f54919fce6e04` |

HEAD was `1c9f84882be8f6bc9fe0e44c29c88d12cdd2b0c9`. The ledger was uncommitted. At the start, items, registry, tools and tests had no uncommitted changes. During the review a staged change appeared in `tests/test_sat_multi_evidence.py`; I did not run or review that file. The digests in this table did not change.

## Earlier blockers

### 1. Missing numeric clone: resolved

`sat-4-m2-lower-q01` now asks for the factored form of `14x^2+21x` (answer `7x(2x+3)`). `sat-5-m2-lower-q10` is unchanged and still simplifies `3(4x+5)-7x` to `5x+15`. The operation, the answer form and the distractors differ.

- The masked-prompt score fell from 1,000,000 to 105,263 ppm, which is 2 of 19 shingles. I recomputed this value and it matches row `sat-d-22912`.
- The math templates differ.
- The original clone is recorded in round 26 under three rules (manual, math-template, prompt-similarity). Each has a linked closing row in round 27.
- The detector now recognizes a plain-text polynomial at the end of an "equivalent to" question, which was the cause of the miss.

### 2. Stale 13-point margin: resolved

I checked `sat-d-7218`, `sat-d-7220`, `sat-d-7226` and `sat-d-7228` against both current items in each pair. The 13-point sentence is gone, and each reason now compares only its two named items. The calculations are correct: 43 + 6 = 49, 58 − 4 = 54, 69 + 8 = 77, 0.58 × 2,000 = 1,160 and 46 − 7 = 39. No endpoint supplies an input to the other item.

Only the `reason` field changed in these rows. They were in uncommitted round 25, so the in-place correction rewrites no committed history.

## Record changes

- All 17 rounds committed at HEAD are unchanged at the start of the ledger.
- Rounds 1 to 24 match the previous screen. Round 25 differs only in the four reasons above.
- Round 26 adds nine opening rows at the old hashes. Round 27 adds 103 rows: seven manual closures, two detector-rule closures, and 47 pairs of opening and closing rows for new stem matches.
- The previous and current inventories differ in exactly three items: `sat-4-m2-lower-q01`, `sat-4-m2-lower-q13` and `sat-3-r2-upper-q01`.

## Coverage at current hashes

I ran the full scan offline and joined it to the ledger by rule, ordered items and ordered hashes.

| Check | Result |
|---|---|
| Items and unordered pairs | 735 and 269,745 |
| Inventory rows, inventory hash and pair count against round 27 | identical |
| Current detector matches | 10,177 |
| Exactly one unsuperseded, closed resolution at current hashes | 10,177 of 10,177 |
| Closed by Sol; closed by Opus-attributed rows | 10,136; 41 |
| Score mismatches | 0 |
| Raw detector evidence preserved in the row chain, Sol rows | 10,136 of 10,136 |
| `check_screen` violations | 0 |
| Unsuperseded rows still open or disputed | 0 |

| Rule | Sol terminal rows on current matches |
|---|---:|
| stem-identical | 6,831 |
| answer-phrase | 2,203 |
| key-leak | 765 |
| option-multiset | 278 |
| stimulus-similarity | 47 |
| fingerprint-match | 5 |
| math-template | 5 |
| prompt-similarity | 2 |

The total fell by two from the previous 10,179. The rewrites removed two answer-phrase matches, `sat-4-m2-lower-q13` with `sat-3-m2-lower-q13` and `sat-3-r2-upper-q01` with `sat-3-r2-upper-q10`. No new detector identity appeared. The 47 stem matches involving the rewritten vocabulary item recur at its new hash.

### Tests

`tests/test_sat_manifests.py` and `tests/test_sat_pair_screen.py`: 40 passed, 0 failed. The earlier stale-ledger failure in `test_all_eleven_strict_freeze_files_and_the_batch_screen_exist` is repaired. Current per-form check hashes agree with the screen inventory.

## Changed items: complete review

| Item | Current detector matches |
|---|---:|
| `sat-4-m2-lower-q01` | 0 |
| `sat-4-m2-lower-q13` | 0 |
| `sat-3-r2-upper-q01` | 47, all `stem-identical` |

I read all 47 closing reasons against both items. Each has a distinct, accurate comparison, and all 94 cited keys match the current files. The shared stem is the standard vocabulary direction. No partner passage supplies "promising" or its supporting evidence.

The two closest cases are correctly handled:

- `sat-3-r1-q03` is another coating trial, and a student can meet it in the same sitting. Its apparent effect disappears after correction, while the ice-shedding advantage remains. The answers and distractors differ.
- `sat-3-r1-q01` shares the distractor "routine". It is rejected there on different grounds, so no elimination transfers.

I also calculated every changed-item comparison below the reporting level. The highest score was 181,818 ppm for lower q01 and 214,285 ppm for lower q13. The new vocabulary passage shares no five-word shingle with any other passage. I read the closest algebra items and the items with related ice, film or coating contexts, and found no clone or answer transfer.

## Seven manual dispositions

| Closing row | Pair | Finding |
|---|---|---|
| `sat-d-22904` | `sat-4-m2-lower-q01`, `sat-5-m2-lower-q10` | Accepted. Common-factor extraction replaces the clone. |
| `sat-d-22905` | `sat-4-m2-lower-q13`, `sat-4-m2-upper-q01` | Accepted. Lower q13 now divides a cubic and keeps a remainder. Upper q01 still distributes and combines. |
| `sat-d-22906` | `sat-2-m1-q05`, `sat-3-m1-q01` | Accepted. Routine substitution gives 2 and 5 from different totals. No answer or elimination transfers. |
| `sat-d-22907` | `sat-3-r2-upper-q01`, `sat-4-r1-q17` | Accepted. The old passage repeated the bean trial and modeled the comma-plus-"although" answer. The new passage has neither. |
| `sat-d-22908` | `sat-3-r1-q23`, `sat-3-r2-upper-q16` | Accepted. The repeated name gives no clue to the transition or the clause punctuation. |
| `sat-d-22909` | `sat-2-m1-q14`, `sat-3-m2-lower-q04` | Accepted. Different estimates, margins and directions give 54 and 77. The method is a routine skill. |
| `sat-d-22910` | `sat-4-m1-q04`, `sat-5-m2-upper-q03` | Accepted. The figure sources confirm 3 by 4 and 8 by 5. The areas are 12 and 40. |

## Diversity and remaining risk

The revisions improve variety. SAT-4 loses two repeated distribute-and-combine tasks and gains factoring and polynomial division. The bean-seedling scenario no longer repeats.

Observations, not blockers:

- `sat-4-m1-q15` and `sat-4-m2-lower-q01` can occur in one sitting, and both extract a common factor. The first also needs a difference of squares. The factors, answers and distractors differ.
- SAT-3 has several material-coating contexts. Two are in the lower Reading route, which cannot occur with the rewritten upper-route item. The Module 1 case is discussed above.
- Mara Venn still appears with two occupations in one possible SAT-3 sitting. This is a continuity point only.
- Some older reasons give two correct solutions without stating the conclusion. The conclusion can be inferred.

## Sampling and limitations

- Read for this review: every closing reason in round 27, every manual opening reason in round 26, the four corrected rows, and the student text, choices and keys of both items in every manual and changed-item match. The 47 stem-match opening rows carry identical boilerplate and were checked by script.
- The other 10,085 Sol dispositions of current matches are unchanged in every field. For these I rely on my previous screen, which combined complete category checks, targeted reading and random samples. I did not read all of their reasons in full, then or now.
- The detector cannot find every paraphrase or algebraic equivalent. Its new plain-text handling covers one question form, so other undelimited math still depends on manual reading.
- Figures were checked through their sources and descriptions, not by visual inspection.
- I used no network, reference material or other reviewer's decision. The `all-forms.md` report cited by the rounds was not opened and is not covered by this acceptance.

## Clearance

Opus acceptance of the Sol screen dispositions may be recorded at ledger digest `663cc47f576fae4a5d0d474a9b6b4964044fc7d2c52b44d17cb53e73b207c49c` only. A later change to an item, the registry, the detector or the ledger needs a new scan and a review of the affected rows. The Opus-attributed rows still need an independent reviewer from another model.

Signed: Claude Opus 5.6 (`claude-opus-5-6`), 2026-12-24
