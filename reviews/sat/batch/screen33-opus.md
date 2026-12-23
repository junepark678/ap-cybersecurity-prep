# SAT batch screen: keyed delta review at ledger 68b2ee02 (#408)

- Reviewer: Claude Opus 5.6 (`claude-opus-5-6`), acting as review sub-agent
- Date: 2026-12-24
- Subject: `gpt-6.2-sol` dispositions changed since ledger `855a2b6b`, at revision `2dc6c4fd`
- **Disposition: HOLD. Three Sol closing reasons describe the wrong item.**
- **Attribution: full clearance of the Sol decisions at this digest is NOT authorized.**

Structure, hashes and detector coverage are complete. The mechanical correction to `sat-d-23040` and `sat-d-23042` is verified. This was an offline keyed review and gives no solve, timing or form-check credit.

## Blocking finding

Each reason below explains a different item from the one its row names. The withdrawal therefore has no recorded comparison of the actual pair.

| Row | Pair named | What the named item asks | What the reason describes |
|---|---|---|---|
| `sat-d-28716` | `sat-2-r2-upper-q02`, `sat-3-r2-upper-q01` | Ice-shedding film on aluminum plates, keyed D, "promising" | Two hearing transcriptions and audience reactions, which is `sat-3-r1-q01` |
| `sat-d-28722` | `sat-2-r2-upper-q02`, `sat-3-r2-upper-q04` | Stage pieces made for two productions, keyed B, "bespoke" | A budget ledger's filing basis, which is `sat-3-r1-q04` |
| `sat-d-28726` | `sat-2-r2-upper-q02`, `sat-4-r1-q02` | A recurring station clock in a novel, keyed D, "trace" | A legend added to a canal map, which is `sat-4-r1-q03` |

I compared the three named pairs myself. They share only the standard vocabulary stem, and I found no clue passing either way. The `withdrawn` outcome is right in each case. The recorded reasons need replacing, not the items.

**To clear:** Sol replaces the three reasons with comparisons of the named items. If only those three reasons change, a delta check of those rows at the new ledger digest is enough.

## Digests

| Input | SHA256 |
|---|---|
| `reviews/sat/batch/screen.yaml` (provisional) | `68b2ee0269711761e39813df4a1fe2716cc9ed27d25857b8d03a5202cbf48184` |
| Previous reviewed ledger, rounds 1 to 32 | `855a2b6ba241716e6648d2d1d159cd1375134c859daeef0253ac9be844737b79` |
| Round 33 inventory hash | `413885d13199a49630da758ae295510e1e108177f2473ebd9df9181e4dfb74c7` |
| Supplied detector output | `f8004317c81b0069c5fb97f92f8f0b97a61ac9021d7fa056c972577256d5633e` |
| `registry/scenarios.yaml` | `35f38e2e2e644843e4ff3ddfcfd8ace7936305b03b38c504ee15fb0da7ab6525` |
| `tools/apcy/dupes/sat_screen.py` | `83c53d40f04bb9f7170e8dfa82aaa09da971a3599db40a92478300598457e094` |
| `tools/apcy/dupes/sat_screen_text.py` | `0128f95fad08ee89f4978d6eba9f1e180cc6775f4522e4cda791888b0524d9be` |

Both detector files are unchanged from the previous review. Items, registry and tools in the reviewed archive match revision `2dc6c4fd`.

## Integrity checks (complete, by script)

| Check | Result |
|---|---|
| Fresh full detector run against the supplied output | identical |
| Items; unordered pairs; current matches | 735; 269,745; 10,195 |
| Item hashes, inventory hash and pair count against round 33 | identical |
| Matches with exactly one unsuperseded closed row at current hashes | 10,195 of 10,195 |
| Closed by Sol; by Opus-attributed rows | 10,148; 47 |
| Score mismatches | 0 |
| Detector evidence preserved in the row chain, Sol rows | 10,148 of 10,148 |
| `check_screen` violations | 0 |
| Rows superseded twice; dangling links; live open or disputed rows | 0; 0; 0 |
| Rounds 1 to 32 against the previous ledger | identical except two reasons in round 31 |

`test_sat_manifests.py`, `test_sat_pair_screen.py` and `test_sat_multi_evidence.py` gave 46 passed, 0 failed. These checks cannot detect a reason that describes the wrong item.

The Opus-attributed row `sat-d-3483` still lacks the current raw evidence string in its chain. It is outside this review.

## Item changes

Exactly two item hashes changed:

| Item | Change |
|---|---|
| `sat-2-r2-upper-q02` | Character renamed from Inez to Ivara, with its registration. Choices, key and explanations are unchanged. |
| `sat-5-r2-upper-q15` | Botanist renamed from Neri to Nerin, with its registration. The explanation of choice C now calls the resulting clause interrogative. Choices and key are unchanged. |

The edits create no match for a rule and pair that lacked a closed row before.

## Round 33 decisions

Round 33 has 314 rows: 157 opened and 157 closed. Every closure answers a current match involving one changed item. Sol closed 155 and Opus-attributed rows closed two, `sat-d-28580` and `sat-d-28582`. The second pair was previously closed by Sol, which explains the count moving from 10,149 to 10,148.

I read all 155 Sol reasons beside the passage, choices and key of the named items:

| Group | Rows | Finding |
|---|---:|---|
| Shared vocabulary or conventions stem, standard comparison text | 138 | Accepted. All stated key words and letters match, and each item explanation already appeared in an earlier ledger reason for that item. |
| Answer-phrase and key-leak | 9 | Accepted. Each reason covers the actual shared text: "Standard English", "alone cannot", or the ordinary comma-splice rule. |
| Shared vocabulary stem, new pair-specific text | 8 | Five accepted; three blocked above. |

**Observation, not blocking:** many reasons say the mural and ledger "independently" give the same names. The passage establishes agreement, not independence. The conclusions do not depend on that word.

## Direction correction

`sat-d-23040` and `sat-d-23042` are ordered source, then target. The glass item is `sat-1-r2-upper-q12` and the tray item is `sat-4-r1-q13`.

| Row | Direction | Reason now recorded |
|---|---|---|
| `sat-d-23040` | glass to tray | The glass explanation does not supply the tray savings or percentages |
| `sat-d-23042` | tray to glass | The tray explanation does not supply the crack reduction or the share later lost |

The two reason strings were exchanged exactly, character for character. No other field changed. This is the correction Sol requested, and the direction is now right. It was made in place in round 31, not by a new row. I confirm only the mechanical exchange. I do not approve these or any other Opus-attributed decisions, which Sol will assess.

## Scope and limits

- Accepted at this digest: 152 of Sol's 155 new closures.
- The other 9,993 current Sol closures, the seven Sol manual comparisons and the earlier dispute closures are unchanged. For them I rely on my previous review, including its limits: hashes, scores, evidence and links were checked completely, but not every earlier reason was read in full.
- The three mismatches passed every automated check. My previous report tested item naming in round 32 with a word-matching script and read only the weak results, so that evidence remains strong but not a proof.
- I did not review the registry gate, form records, package evidence or aggregate narrative, and did not inspect figures visually.
- I used no network, outside source or delegate.

## Permitted statement

The record may state that Claude Opus 5.6 reviewed the Sol delta at ledger digest `68b2ee0269711761e39813df4a1fe2716cc9ed27d25857b8d03a5202cbf48184`, accepted 152 of 155 new closures, and withheld clearance over `sat-d-28716`, `sat-d-28722` and `sat-d-28726`. It must not state that the Sol decisions are cleared at this digest, or that this review approved any Opus-attributed decision.

Signed: Claude Opus 5.6 (`claude-opus-5-6`), 2026-12-24
