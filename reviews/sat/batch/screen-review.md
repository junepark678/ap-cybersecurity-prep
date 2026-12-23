# SAT batch screen: keyed delta review at ledger 412da83e (#408)

- Reviewer: Claude Opus 5.6 (`claude-opus-5-6`), acting as review sub-agent
- Date: 2026-12-24
- Subject: `gpt-6.2-sol` dispositions changed since ledger `68b2ee02`, at revision `afe32b37`
- **Disposition: ACCEPTED, with one non-blocking wording error in `sat-d-28958`.**
- **Attribution: clearance of the Sol decisions is AUTHORIZED** at this exact ledger digest, within the scope and limits below.

The three reasons that caused the previous hold now describe the items their rows name. All 43 new Sol closures in round 34 reach the right outcome. This was an offline keyed review and gives no solve, timing or form-check credit. No Opus-attributed decision was judged.

## Digests

| Input | SHA256 |
|---|---|
| `reviews/sat/batch/screen.yaml` (uncommitted) | `412da83e49089d0e61c9a4a754631635f29cb77c3751aaa15e96d9ac066ec2f3` |
| Previous reviewed ledger, rounds 1 to 33 | `68b2ee0269711761e39813df4a1fe2716cc9ed27d25857b8d03a5202cbf48184` |
| Round 34 inventory hash | `6f77029cf9d7d874447e4722733122a19db097d2acbc966de23c249651b47f5b` |
| Supplied detector output (`screen9b.json`) | `4036f7c8c6df8ba5951384adb4dcf2e1d99ae8603e772cffcdcfe926cf2597ce` |
| `registry/scenarios.yaml` | `35f38e2e2e644843e4ff3ddfcfd8ace7936305b03b38c504ee15fb0da7ab6525` |
| `tools/apcy/dupes/sat_screen.py` | `83c53d40f04bb9f7170e8dfa82aaa09da971a3599db40a92478300598457e094` |
| `tools/apcy/dupes/sat_screen_text.py` | `0128f95fad08ee89f4978d6eba9f1e180cc6775f4522e4cda791888b0524d9be` |

The registry and both detector files are unchanged from the previous review. Items, registry and tools had no uncommitted changes. The ledger digest was the same before and after the checks.

## Integrity checks (complete, by script)

| Check | Result |
|---|---|
| Fresh full detector run against the supplied output | identical |
| Items; unordered pairs; current matches | 735; 269,745; 10,182 |
| Item hashes and inventory hash against round 34 | identical |
| Matches with exactly one unsuperseded closed row at current hashes | 10,182 of 10,182 |
| Closed by Sol; by Opus-attributed rows | 10,135; 47 |
| Score mismatches | 0 |
| Detector evidence preserved in the row chain, Sol rows | 10,135 of 10,135 |
| Rows superseded twice; dangling links; live open or disputed rows | 0; 0; 0 |
| Round 34 closures linked to an open row with the same rule, items and hashes | 43 of 43 |
| `check_screen` violations | 0 |
| Rounds 1 to 33 against the previous ledger | identical except the three reasons below |

`test_sat_manifests.py`, `test_sat_pair_screen.py` and `test_sat_multi_evidence.py` gave 46 passed, 0 failed.

The Opus-attributed row `sat-d-3483` still lacks the current raw evidence string in its chain. It is outside this review.

## Revised reasons in round 33

Only the `reason` field changed, in place. I compared each with the passage, choices and key of both items.

| Row | Pair | Finding |
|---|---|---|
| `sat-d-28716` | `sat-2-r2-upper-q02`, `sat-3-r2-upper-q01` | Resolved. It describes the coated-plate trial and the cautious judgment behind "promising". |
| `sat-d-28722` | `sat-2-r2-upper-q02`, `sat-3-r2-upper-q04` | Resolved. It describes the luggage-tag rack and fixed dial, made for separate productions, behind "bespoke". |
| `sat-d-28726` | `sat-2-r2-upper-q02`, `sat-4-r1-q02` | Resolved. It describes the recurring station clock and the change from leaving to staying behind "trace". |

## Round 34 closures

Exactly four item hashes changed: `sat-3-r2-upper-q10`, `sat-4-r2-lower-q10`, `sat-5-m2-lower-q11` and `sat-5-m2-lower-q16`. Round 34 has 86 rows: 43 opened and 43 closed, all by Sol. They cover every current match that involves a changed item.

I read all 43 closing reasons beside the text, choices, key and explanation of both items, and beside the detector evidence.

| Group | Rows | Finding |
|---|---:|---|
| Answer-phrase, Reading and Writing changed items | 17 | Accepted. Each reason names the right items, and the shared wording gives no usable clue. |
| Answer-phrase, math changed items | 5 | Accepted. |
| Key-leak | 3 | Accepted. The 7 dollars, 4 dollars and y = 0 matches are given values or an excluded endpoint, not transferred answers. |
| Option-multiset | 18 | Accepted. The evidence is only a shared pattern of one negative and three other numbers. One reason has the wording error below. |

I recalculated both changed math items. The delivery equation has exactly the positive pairs (14, 4) and (7, 8), so key D (two pairs) is right. The absolute-value equation has roots 5 and −1, so key B (4) is right. The calculations and key letters cited in the reasons agree with the items.

**Wording error, not blocking: `sat-d-28958`** (`sat-3-m2-upper-q02`, `sat-5-m2-lower-q16`). The reason calls 5 and 6 "coincident choices". The substitution item offers −9, 2, 5 and 9, so only 5 is a choice in both items. The 6 is a term in its worked solution. The row names the right items, solves the system correctly and gives the right roles for 5 and 6 in the absolute-value item. The two keys, 9 and 4, come from unrelated work, so the `withdrawn` outcome stands. This differs from the earlier hold, where the reasons described other items altogether. Correcting it is recommended when the ledger next changes; that would create a new digest needing a check of this row.

A word-overlap ranking of the four changed items against the bank gave no near copy. The closest related task is `sat-1-m2-upper-q16`, another absolute-value equation. It is on a different form, asks for a product of four solutions and is keyed −25.

## Scope and limits

- Accepted here: the three revised reasons and all 43 new Sol closures.
- The other 10,092 current Sol closures include the three revised rows. Apart from those three, they are unchanged, as are the seven Sol manual comparisons and the earlier dispute closures. For them I rely on my two previous reports.
- Those reports carry their limits forward. Hashes, scores, evidence and links were checked completely, but not every reason from rounds 1 to 27 was read in full. Item naming in round 32 was tested by a word-matching script plus reading of weak results, which is strong evidence but not a proof.
- Neither the detector nor the word-overlap ranking finds every paraphrase or algebraic equivalent.
- I did not inspect figures visually, or review the registry gate, form records, package evidence or aggregate narrative. Some of those files were changing during this review.
- I used no network, third-party material or delegate.

## Permitted statement

The record may state that Claude Opus 5.6 independently reviewed and accepted the Sol screen decisions at ledger digest `412da83e49089d0e61c9a4a754631635f29cb77c3751aaa15e96d9ac066ec2f3`, relying on its earlier reviews for unchanged rows, and noted one non-blocking wording error in `sat-d-28958`. It must not state that this review approved any Opus-attributed decision, read every earlier reason in full, or solved any item blind. A change to an item, the registry, the detector or the ledger needs a new scan where applicable and a review of the affected rows.

Signed: Claude Opus 5.6 (`claude-opus-5-6`), 2026-12-24
