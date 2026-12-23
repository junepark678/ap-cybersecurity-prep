# SAT batch screen: final independent keyed review at ledger 855a2b6b (#408)

- Reviewer: Claude Opus 5.6 (`claude-opus-5-6`), acting as review sub-agent
- Date: 2026-12-24
- Subject: screen dispositions attributed to `gpt-6.2-sol`, rounds 1 to 32
- **Disposition: ACCEPTED. No blocking issues.**
- **Attribution: AUTHORIZED** for this ledger digest only, within the scope below.

The acceptance covers the 10,149 Sol dispositions that close current detector matches, the seven Sol manual comparisons, and the ten Sol closures of earlier disputes in round 32. It does not judge any decision attributed to `claude-opus-5-6`, including the 46 current matches those rows close. Those rows were used only to check coverage and links. This was a keyed review, so it gives no solve, timing or form-check credit.

## Digests

| Input | SHA256 |
|---|---|
| `reviews/sat/batch/screen.yaml` (uncommitted) | `855a2b6ba241716e6648d2d1d159cd1375134c859daeef0253ac9be844737b79` |
| Round 32 inventory hash | `5e7fb05c4155f4558beb09a7a484b000ae0db8e4c20cf0c9280c6e5b13f537e3` |
| Previously reviewed ledger, rounds 1 to 27 | `663cc47f576fae4a5d0d474a9b6b4964044fc7d2c52b44d17cb53e73b207c49c` |
| `registry/scenarios.yaml` | `be6a56809b694ee4c356ff35745c1458375a819029b46f5e242df2dd24b07dc0` |
| `tools/apcy/dupes/sat_screen.py` | `83c53d40f04bb9f7170e8dfa82aaa09da971a3599db40a92478300598457e094` |
| `tools/apcy/dupes/sat_screen_text.py` | `0128f95fad08ee89f4978d6eba9f1e180cc6775f4522e4cda791888b0524d9be` |
| `tests/test_sat_manifests.py` | `76f9c1218d44c89d23e8697060d6cd2d2a5ba9b1a1dfb3bc5b6f54919fce6e04` |
| `tests/test_sat_pair_screen.py` | `53450feb39f0397480d95a3047c3ba882a8d44e99331bacad324c1ff52fe6288` |
| `tests/test_sat_multi_evidence.py` (uncommitted change) | `09154abe39a128f50fec1a3360f2764c0882d4f2ac385c5de31f6263ac750e07` |

HEAD was `cdfd875d6ef4ef91b2a865e89c8f93981d656a2d`. Items, registry and tools had no uncommitted changes. The ledger digest was the same at the start and end of the checks.

## Complete checks (by script)

I ran the full detector offline and joined its output to the ledger by rule, ordered items and ordered hashes.

| Check | Result |
|---|---|
| Items and unordered pairs | 735 and 269,745 |
| Live item hashes, inventory hash and pair count against round 32 | identical |
| Current detector matches | 10,195 |
| Exactly one unsuperseded, closed row at the current hashes | 10,195 of 10,195 |
| Closed by Sol; closed by Opus-attributed rows | 10,149; 46 |
| Score mismatches | 0 |
| Raw detector evidence preserved in the row chain, Sol rows | 10,149 of 10,149 |
| `check_screen` violations | 0 |
| Rows superseded twice; dangling links; live open or disputed rows | 0; 0; 0 |
| Rounds 1 to 17 against HEAD; rounds 1 to 27 against the previous ledger | identical |

| Rule | Current matches closed by Sol |
|---|---:|
| stem-identical | 6,923 |
| answer-phrase | 2,153 |
| key-leak | 737 |
| option-multiset | 278 |
| stimulus-similarity | 46 |
| fingerprint-match | 5 |
| math-template | 5 |
| prompt-similarity | 2 |

One Opus-attributed row (`sat-d-3483`) does not carry the current raw evidence string in its chain. Its hashes and closure are current. It is outside this acceptance and is noted for the reviewer of the Opus rows.

**Tests:** `test_sat_manifests.py`, `test_sat_pair_screen.py` and `test_sat_multi_evidence.py` gave 46 passed, 0 failed.

## Rounds 28 to 32

The inventory differs from round 27 in 71 items. Round 32 has 2,773 Sol closures:

| Group | Count |
|---|---:|
| Current matches closed | 2,769 |
| Key-leak matches that no longer occur after a rewrite | 2 |
| Manual comparisons | 2 |

Each of the 2,769 has a changed item on at least one side. The other eight current matches with a changed item are closed by Opus-attributed rows.

What I read:

- The passage, prompt, choices and key of all 71 changed items.
- Every distinct sentence used in the 2,773 closing reasons. Many reasons combine the same item-level explanations, so I read each explanation once, not every combination.
- In full: all 12 "fixed" rows and the 75 reasons made mostly of pair-specific wording.

All 1,609 answer letters cited in the withdrawn round 32 rows match the current keys. The explanations agree with the items as printed. I recalculated the changed math items and the calculations in the reasons for the changed data items, with no error.

## Earlier disputes

| Pair | Finding |
|---|---|
| `sat-2-r2-lower-q18`, `sat-5-r2-lower-q18` | Resolved. The tank item now closes a parenthesis before a second verb with the same subject. The gauge semicolon does not transfer. |
| `sat-4-r1-q18`, `sat-5-r2-lower-q18` | Resolved. The tank opener's comma is printed, and the aside is in the main clause. |
| `sat-2-r2-upper-q16`, `sat-3-r2-lower-q15` | Resolved. The second item now tests a quoted word used as a name. It has no date or library. |
| `sat-3-r2-upper-q15`, `sat-4-r1-q16` | Resolved. "Check the label to see" takes no mark. The old comma answer is gone. |
| `sat-5-r1-q18`, `sat-5-r2-upper-q16` | Resolved. The maps item prints its closed interruption and tests subject and verb without punctuation. |
| `sat-5-r2-upper-q15`, `sat-5-r2-upper-q16` (three rows) | Resolved. Only the greenhouse item still needs a colon. |
| `sat-1-r1-q22`, `sat-5-r2-upper-q20` | Resolved. Past inversion is replaced by a relative clause and a main verb in the present. |
| `sat-5-r1-q16`, `sat-5-r2-lower-q15` | Resolved. The second item now ends a direct question, so a capital "The" or "A" does not select the mark. |

## Seven manual comparisons

| Row | Pair | Finding |
|---|---|---|
| `sat-d-22904` | `sat-4-m2-lower-q01`, `sat-5-m2-lower-q10` | Accepted. Factoring against distributing and combining. |
| `sat-d-22905` | `sat-4-m2-lower-q13`, `sat-4-m2-upper-q01` | Accepted. Division with a remainder against distributing. |
| `sat-d-22906` | `sat-2-m1-q05`, `sat-3-m1-q01` | Accepted. The same routine substitution gives 2 and 5 from different totals. |
| `sat-d-22907` | `sat-3-r2-upper-q01`, `sat-4-r1-q17` | Accepted. An ice-coating vocabulary item against bean-seedling punctuation. |
| `sat-d-23045` | `sat-3-r1-q23`, `sat-3-r2-upper-q16` | Accepted. **Repeated name removed.** The items now name Tali Quist and Lyra Penn. Mara Venn is in neither, and now appears in only one item, `sat-2-r2-lower-q16`. |
| `sat-d-22909` | `sat-2-m1-q14`, `sat-3-m2-lower-q04` | Accepted. Different estimates, margins and directions give 54 and 77. |
| `sat-d-23046` | `sat-4-m1-q04`, `sat-5-m2-upper-q03` | Accepted. **Repeated rectangle task removed.** One finds an area from sides 3 and 4. The other finds a triangle's base from area 30 and height 5. Both answers are 12 under letter A, which is a coincidence across forms. |

## Search for remaining duplication

I scored all 49,629 pairs with a changed item, including those below the reporting level, and ran a separate word-overlap ranking of the full bank. I read the top results of the word-overlap ranking for Reading and Writing, and for all pairs with a changed item.

- The highest detector score for a changed item is 514,084 ppm, `sat-2-m2-upper-q02` with `sat-5-m2-upper-q08`. The shared text is the generated graph description. One interpolates at x = 9 on a rising line. The other finds the input at height 14 on a falling line.
- No changed Reading and Writing item is a near copy of another passage. The highest overlap in that group is `sat-2-r1-q10` with `sat-4-r1-q24`. Both concern longer library hours with a second possible cause, but one asks for evidence and the other for a transition.

I found no remaining material duplicate and no item that gives away another item's key. These are the closest cases, recorded as observations:

1. **`sat-5-m1-q22` and `sat-5-m2-upper-q15`** can occur in one sitting. Both reach x + y and x − y, then ask for xy. The answers are 28 and 7. The second item gives x + y and first needs an unknown coefficient. The final step repeats, but no value or choice transfers. This is the best candidate for a later variety edit. The detector does not report it.
2. **`sat-4-m1-q02`** (`3(x+4)+2x`) resembles `sat-5-m2-lower-q10` (`3(4x+5)-7x`) across forms, and `sat-4-m2-upper-q01` (`5(3x-4)+2(2x+7)`) in one possible sitting. The coefficients, signs, answers and structure differ. This is one routine skill tested again.
3. **No-punctuation answers** recur within some sittings: `sat-4-r1-q16` with `sat-4-r2-lower-q15`, and `sat-5-r1-q17` with either `sat-5-r2-lower-q16` or `sat-5-r2-upper-q16`. All five are keyed A, but the constructions differ.
4. **Coating trials** remain common, for example `sat-4-r1-q20` with `sat-4-r2-lower-q09`. The first tests a verb form and gives no data.

## Diversity after the edits

The edits improve variety. The changed grammar items now include a direct question, a pronoun case choice, a quoted word used as a name, a closing parenthesis, a relative clause with two agreement decisions, and an appositive in a semicolon list. They replace several repeated joins between clauses. The changed math items replace a rectangle area and an elementary system with an inverse area task and a system with an unknown coefficient. I judged variety from the items themselves and did not audit skill counts against the blueprint.

## Sampling and limitations

- The other 7,380 Sol closures of current matches come from rounds 1 to 27 and are unchanged in every field. I checked their hashes, scores, evidence and links completely. For their reasons I rely on my previous review plus a new random sample of 25, which showed no error. I have not read all of them in full.
- For round 32, letter citations were checked completely. Whether each reason names the right two items was checked by a script that looks for distinctive words from both, followed by reading weak results. That test is strong but not a proof.
- Some reasons are thin. They state both solutions and then use a stock sentence about local evidence. The conclusion can be verified from the two solutions, so I do not treat this as a defect that blocks acceptance.
- Neither the detector nor the word-overlap ranking finds every paraphrase or algebraic equivalent.
- Figures were checked through their data and descriptions, not by visual inspection.
- I used no network, outside source or delegate. I used my own previous review. While checking links I also saw Opus-attributed decision text in the ledger, and I did not rely on it for any verdict. The aggregate narrative and the uncommitted form records were not reviewed.

## Clearance

The record may state that Claude Opus 5.6 independently reviewed and accepted the Sol screen decisions at ledger digest `855a2b6ba241716e6648d2d1d159cd1375134c859daeef0253ac9be844737b79`. It must not state that this review approved any Opus-attributed decision, read every earlier reason in full, or solved any item blind. A change to an item, the registry, the detector or the ledger needs a new scan and a review of the affected rows.

Signed: Claude Opus 5.6 (`claude-opus-5-6`), 2026-12-24
