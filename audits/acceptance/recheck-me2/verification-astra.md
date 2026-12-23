# Offline verification review for #410–412

All seven concerns are resolved for revision `81f5369f5cf1be215fb07c5b4e7b158282cc67b8`. I reviewed the relevant changes since `45f9cfdb` and checked the supplied product outputs. No blocking findings.

1. Desktop intake passed. Seven altered inventories failed, including a missing module pair, a cross-profile module, incorrect route keys and mismatched or unknown profiles.
2. All three programs had the correct five cards in order. Eight changes to membership, order, selection or card metadata failed.
3. The verifier rebuilds the legacy plan from packages and checks the built data. Independent tallies of 18, 18, 16, 14 and 12 matched both engines. Empty targets, a changed break and a 999-point tally failed.
4. All 60 SAT export snapshots passed the route ledger checks, with 98 responses per snapshot including blanks and 735 distinct item IDs overall. Eight changes to nested identity, completion, visits, locks, timing, routing or responses failed.
5. BC checks the request count after acknowledgment and before sending End Section in each section. All ten full sittings recorded zero early requests and the four expected answer assets. This samples Playwright events up to that callback.
6. All 320 candidate files matched the web output. The 281 sealed hashes covered app.js and every exam asset. Both altered hash checks failed. The other 39 files were checked against web output only.
7. All ten legacy answer sheets passed. Split, stacked, extra and reordered rows failed.

I used existing reports and focused offline checks. I did not rebuild, launch browsers, re-extract native assets or assess academic content, acceptance or provenance.
