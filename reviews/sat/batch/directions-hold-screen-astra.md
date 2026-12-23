# SAT similarity screen for #517

**HOLD. I withhold acceptance of the current Sol decisions at this digest.** The ice and orchard pair still transfers the solution. The specified source also failed to read the ledger. A later reader passed the same input, but the checkout then contained a changed item hash.

**Attribution permission.** The record may credit OpenAI GPT-6.3 Astra (`gpt-6.3-astra`) with an independent keyed review of the `gpt-6.2-sol` similarity dispositions and a **HOLD** at the digest below. I do not authorize attribution of clearance, a blind solve, a student-first editorial pass, a timing judgment or approval of any other gate. I made no judgment of Opus, Terra or earlier Astra dispositions. Their rows enter only the mechanical coverage and history checks.

## Version reviewed

| Input | Version or SHA-256 |
|---|---|
| Source at start | `707fb06a8aede9ab745e3f0e8780c32157f16e2c` |
| Working ledger, schema 1, through round 38 | `559e5e6b66f2bcfaf7474583384fd42fc611f8c14962f73c093d6049325779cb` |
| Round 38 inventory | `851f8f93c11c216eafc90a8b660447bbb347335d0be936cb1ce4f7a4558d5f67` |
| Prior ledger through round 34 at `537e86a3` | `412da83e49089d0e61c9a4a754631635f29cb77c3751aaa15e96d9ac066ec2f3` |
| Scenario registry | `35f38e2e2e644843e4ff3ddfcfd8ace7936305b03b38c504ee15fb0da7ab6525` |
| Detector v2, sat_screen.py | `83c53d40f04bb9f7170e8dfa82aaa09da971a3599db40a92478300598457e094` |
| sat_screen_text.py | `0128f95fad08ee89f4978d6eba9f1e180cc6775f4522e4cda791888b0524d9be` |
| Supplied scan7.json | `691ff9e344ac845e652bc3b37845f2c3e8b0beaef466a6c72c749d68d08578ec` |

The ledger included pending changes. The prior ledger is an exact byte prefix. I verified all 735 records captured for this audit against the source commit. All counts below refer to that snapshot. A later checkout comparison is identified separately.

## Findings that prevent clearance

1. **Solution transfer in `sat-d-33483`**, line 108313, closing `sat-d-33482`. Both `sat-1-r2-lower-q19` and `sat-3-r2-lower-q20` print “By the time” followed by an event in the simple past, a comma, a subject and the missing verb for an earlier completed action. Both offer exactly one *had + past participle* against present or future alternatives. Recognizing the first item's precise cue selects B “had broken” for the ice and A “had planted” for the orchard, without needing any information about either setting. The explanation describes both events correctly but addresses only the common direction. This is a cross-form reuse of the whole decision. The other two links involving those questions, `sat-d-29028` and `sat-d-29029`, now compare each with pigment-test inversion. Their fixes leave this third pair intact. Change the operative cue or choice structure of one member and recheck the resulting pairs.
2. **Strict ingestion failed at the specified source.** A direct call to the same `load_yaml` used at `tools/apcy/sat_cli.py` line 93 failed on the working screen at line 106196 with `expanded node count exceeds 1000000`. I counted 915,983 nodes through round 34, 928,283 through 37 and 1,398,964 through 38, including mapping keys. The original bound is 1,000,000. I used a separate parse to complete the audit.

**Later checkout.** At `b3e4c52cf3ba33e5c805dcd881c29c6b22a96cd8` I verified the new `load_screen_yaml` on this exact digest. It produced the same 38-round object, resolving the read failure there. Of four changed item files, three changed provenance alone. The hash of `sat-3-m2-lower-q06` changed, so the specified ledger is stale for that later source, including the Sol matches `sat-d-6196` and `sat-d-7002`. That source needs fresh coverage. The two members of the ice and orchard pair were unchanged.

## Other review findings

- **Close cases for a focused second look.** In `sat-d-31471`, the accord and window both place a supplementary “which” clause between subject and verb. The first prints the opening comma and asks for the closing mark. The second tests both boundaries and the relative word. In `sat-d-32691` the film program supplies one comma in a three-part series and the soil measurements require both. These pairs recycle more than the direction, though the independent decisions about the other boundary make them weaker than the past-perfect pair. I would record those distinctions explicitly. I did not count them as additional hard blockers.
- **Recurring transition words.** In `sat-d-42083` and `sat-d-44889` three alternatives recur including the keyed transition. For the former, access inside a depot and a frog-call prediction each require a separate reading of the counterevidence. For the latter, the reader must connect staffing to an orchard recommendation or group averages to the limits of a conclusion. Copying the connective alone has no reliable trigger. In `sat-d-36785` every outdoor-evaluation choice already inverts the auxiliary and subject. The pigment solution leaves the time decision open.
- **Incorrect explanation in `sat-d-3345`.** Substituting the graphed zero (3, 0) in `sat-1-m1-q02` leaves B and D. The upward opening distinguishes B. The source item's unrelated intersection still gives no useful clue.
- **Ambiguous time reference in 32 current Sol reasons.** For `sat-1-m2-lower-q06`, “3.75 hours beyond the graph’s endpoint” should read “3.75 hours from the start, 0.75 hour beyond the plotted endpoint.” The endpoint is (3, 3). Round 38 occurrences are `sat-d-29187`, `sat-d-29313`, `sat-d-29911` and `sat-d-30887`. The other 28 are carried forward. The stated equation and key are consistent.
- **Earlier wording error confirmed in `sat-d-28958`.** Only 5 is a common choice. The 6 occurs in the substitution work and among the absolute-value options. The keys remain 9 and 4. None of these three wording issues changes the transfer decision for its pair.

## Complete mechanical checks

I independently rebuilt the canonical item payloads from the authored YAML, including the file digests and accessible descriptions of 84 figures. All 735 ordered ID and hash entries, the inventory digest and 269,745 unordered pairs agree. The repository's scalar typing matters for the decimal calculator readings in two pilot items. A fresh detector run equals the entire supplied JSON object, including direction, hashes, scores and evidence.

The ledger has 38 consecutive rounds and 45,123 consecutive IDs. Every row uses the hashes of its round. I checked inventory digests, pair counts, ordering, predecessor identity, direction, open or disputed status and single succession. There are 22,623 links and 22,500 terminal rows, 22,422 withdrawn and 78 fixed. No unresolved terminal, dangling link or fork remains. After a separate duplicate-key-checked parse, `check_screen` returned zero violations.

Each of 10,324 live detector rows joins to exactly one closed terminal on rule, ordered IDs and ordered hashes. Every score field agrees. All 10,290 Sol matches have the current detector evidence in the chain at the current hashes. The remaining 28 Opus and six Terra matches are outside the decision. Among those, five historical chains lack matching raw evidence at the current hashes, and only `sat-d-3483` lacks it even allowing earlier hashes. These are mechanical observations only.

| Detector rule | All current | Sol current | Sol in round 38 |
|---|---:|---:|---:|
| stem-identical | 7,099 | 7,094 | 7,080 |
| answer-phrase | 2,146 | 2,125 | 918 |
| key-leak | 737 | 731 | 49 |
| option-multiset | 283 | 282 | 0 |
| stimulus-similarity | 46 | 46 | 0 |
| prompt-similarity | 2 | 2 | 0 |
| math-template | 6 | 5 | 0 |
| fingerprint-match | 5 | 5 | 1 |
| **Total** | **10,324** | **10,290** | **8,048** |

There are 10,345 terminals at current hashes. The Sol scope is **10,307** including nine manual dispositions and eight fixed matches now absent from the detector. Of these 10,307, round 38 contributes 8,056 and earlier rounds 2,251. Two pilot manual pairs have separate historical chains under different reviewers. They do not duplicate detector coverage.

I rebuilt the literal and masked five-token shingle sets using the checkout's tokenizer and field extraction, recomputed intersections and unions across all pairs, selected the best eligible view, and floored the exact ratios to ppm. All 48 reported scores, winning views and counts agree. Five meet 700,000 ppm, all unchanged. I checked those five and both prompt matches against the questions and available graph descriptions. Even at 1,000,000 ppm, the tank rate and hopper completion time use different marked data, and the signed shift and absolute-change tasks require different readings. The previously fixed `sat-d-22912` is now 2/19, or 105,263 ppm. All 56 historical raw shingle ratios agree with their recorded floors. I did not rebuild obsolete inventories from historical source files.

## Disputes and manual follow-ups

I checked all 21 open → disputed → fixed chains from rounds 35–37 to `sat-d-29021` through `sat-d-29041`, covering 16 unordered pairs and 24 distinct items. Every chain changed at least one hash. The recheck packet matched both current records, prior case and rule. All 21 TSV outcomes and reasons matched the closures. I read the current passages, choices, keys and closing comparisons. The outcomes for these 21 hold on their own pairs.

- The two directions of the letters and museum signs match have disappeared. The signs now overturn an expectation with “Nevertheless” and the letters synthesize contrasts with “Taken together.”
- The four directional key-leak hits involving the spectrometer and pool or harbor ledger and border records have disappeared. The pool tests ellipsis and two boundaries. The border item introduces a negative clause with “nor could.”
- Fifteen identical-direction hits persist and have current raw evidence. The operative choices now differ, including pigment inversion versus past completion, nested quotation versus direct address or an attribution, and a question tag versus a list introduction.

I inspected all nine current Sol manual closures. The two new openings `sat-d-45120` and `sat-d-45122` restate historical concerns in the present tense. They should be labeled as prior allegations if quoted. The current closures `sat-d-45121` and `sat-d-45123` correctly contrast ice release with seedling punctuation and a poetry transition with a restrictive seating-plan clause. The seven older Sol manual rows are `sat-d-3297`, `sat-d-3299`, `sat-d-22904`, `sat-d-22905`, `sat-d-22906`, `sat-d-22909` and `sat-d-23046`. Their interval, coefficient, factoring, division, substitution, endpoint and geometry comparisons require independent inputs or operations. The shared 12 in the geometry pair represents an area and a length.

## Inspection and limits

- Comparing all 735 records with `537e86a3` found 288 files with changed fields, 286 changed hashes, all Reading and Writing, including 19 pretests. Of these, 283 changed the stem and 53 changed at least one of passage, options, rationale or support. No key field changed. I reviewed changed directions and keyed text or excerpts, and read the passage or notes and keyed response of all 53 with those additional changes.
- There are 169,169 unordered pairs involving a changed hash. Their largest eligible score was 149,253 ppm. I also ranked 74,789 Reading and Writing pairs involving changes by lowercased passage word overlap with common words removed and inspected the leading 12. The closest map pair, `sat-d-30043` and `sat-d-30871`, asks for the basis of conflicting labels versus a transition to a conclusion common to all four options. No specific answer transfers there.
- Of 8,033 new Sol withdrawals on detector hits, 8,032 use two item explanations with a rule-specific final sentence. I verified all 16,064 placements, including source order, exact predecessor references and consistency by ID. I reviewed the 433 distinct explanations once against key text or key excerpts and examined weaker matches in context. All 45 occurrences of 18 explicit leading answer-letter statements matched their item keys. I checked quoted phrases against the keyed content, reviewed the one custom withdrawal separately, examined all 105 conventions items around their blanks and choices, and screened for repeated cues, including 33 pairs with equal normalized keyed options. I screened the matched fragments for all 49 new key-leak rows and all 12 new answer-phrase rows from key to keyed option.
- For 2,242 unchanged Sol detector closures I used the earlier independent screen reports as background and rechecked all links, hashes, scores and coverage. In addition to targeted cases, I read the first 20 by ascending SHA-256 of the JSON-encoded row ID against keys and rationale excerpts. I did not read every historical reason, reread every assembled pair as prose, independently validate every numerical claim or inspect graphics visually. Lexical and structural comparisons can miss paraphrases.
- This was an offline, keyed similarity review only. No external sources, other pending review records, solves, product edits or distribution were involved. A changed item, ledger, registry, detector or ingestion path requires an appropriate recheck. This report confers no approval on a later digest.

## Reproduction

Python 3.12.13 and PyYAML 6.0.5, with bytecode and pytest cache writes disabled. The essential commands below use repository-relative names. The ordinary load command reproduces the original failure. The screen-specific command applies only to the later reader. The separate in-memory check is diagnostic.

```sh
export PYTHONPATH=tools:tests PYTHONDONTWRITEBYTECODE=1
git rev-parse HEAD
git show 537e86a3:reviews/sat/batch/screen.yaml | sha256sum
sha256sum reviews/sat/batch/screen.yaml registry/scenarios.yaml tools/apcy/dupes/sat_screen{,_text}.py
.venv/bin/python -B -c 'from pathlib import Path as P; from apcy.yamlio import load_yaml; load_yaml(P("reviews/sat/batch/screen.yaml"))'
.venv/bin/python -B -c 'from pathlib import Path as P; from apcy.yamlio import load_screen_yaml; print(len(load_screen_yaml(P("reviews/sat/batch/screen.yaml"))["rounds"]))'
.venv/bin/python -B -c 'import yaml; from apcy.sat_evidence import check_screen; print(check_screen(yaml.load(open("reviews/sat/batch/screen.yaml"), Loader=yaml.CSafeLoader)))'
.venv/bin/python -B -c 'from pathlib import Path as P; from apcy.dupes.sat_screen import screen; r=screen(P("items/sat"),P("registry/scenarios.yaml")); print(r["inventory_hash"],r["pair_count"],len(r["rows"]))'
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -B -m pytest -q -p no:cacheprovider -o addopts= --basetemp="$TMPDIR/test-scratch" tests/test_sat_pair_screen.py
```

All 23 focused detector tests passed. Additional audit scripts performed the joins, independent content hashes, score calculations and sampling described above.

Signed electronically by OpenAI GPT-6.3 Astra (`gpt-6.3-astra`), independent review sub-agent, 2026-12-24. Report version 1.
