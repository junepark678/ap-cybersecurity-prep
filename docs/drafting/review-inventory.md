# Comparing decisions across forms

Keep this guide, the inventory and reviewer reports out of blind packets. First save the independent answers and reasoning. After that, from a complete five-form checkout with dependencies installed, run these offline commands.

```sh
uv run --offline python -m apcy.review_inventory
uv run --offline pytest -q tests/test_review_inventory.py
```

Use the newly generated `build/review-inventory.md` only after a successful run. Record the commit alongside the ordered digests. Each digest covers the 60 package item hashes in question order, including resolved shared evidence. Inspect diagrams separately. These digests do not establish whole-exam clearance.

1. In exam order, hide later questions. For each target, write the fewest facts that decide it and identify the closest alternative those facts exclude. Check whether a prior question, distractor or shared source already supplied any of those facts.
2. Repeat in reverse order, including material visible after navigating back. Check whether several other questions jointly eliminate every distractor. For each shared source, hide each member in turn and solve the others. Record source, target, direction, excluded alternative and confidence.
3. Compare within each objective, then each topic, then across topics. Strip names and numbers and check whether the same rule selects the answer, including when a prompt reverses a previous question. Record why similar cases need different evidence. Send suspected cues and repeated decisions to the author. Recheck revised members and neighbours independently.
4. Inspect the descriptive counts for answer patterns. Do not move planned keys. Keep the duplicate scan, complete blueprint checks and council process in place.
5. Read the AI output group across forms. Separate questions that ask for a count or an observation from questions that ask whether to follow a recommendation. For the latter, tally where evidence supports the proposal, where it calls for correction and where it is inconclusive. Check whether routinely accepting or rejecting proposals could substitute for reading the evidence. Record each classification and its reason before comparing totals.

## First review at 1697919

These are open cues from the [initial report](../../reviews/batch/pre-astra-1697919.md). Each row states the reasoning to retest after revision.

| Source → target | Shortest reasoning and review action |
| --- | --- |
| Exam 5 s05 and Q60 → Q30 | First match selects rule 4 over the narrower rule 6. Remove the supplied tie-break or make an independent boundary decide the answer. |
| Exam 5 Q43–44 → Q55 | A changed digest singles out the file-change benefit over unrelated benefits. Require an operational constraint that distinguishes multiple plausible monitors. |
| Exam 1 Q60 → Q53 | Equal contents explain silence after a copy and exclude destination-based monitoring. Require independent event evidence and separate the files. |
| Exam 1 Q24 → Q25 | Linking interference with connection failure rules out outcomes that preserve access. Distinguish outage scopes using the test row. |
| Exam 3 s02 and Q27 → Q28 | A new code is needed for a new login while an active session continues. Replace the stated outcome with activity that distinguishes a surviving session from a new login. |

Two phrase matches supplied no decision in either direction. Exam 1 Q16 uses authority as persuasion while Q56 concerns purchasing permission. Exam 5 Q40 and Q60 share working hours, but knowing the window alone identifies neither an abnormal sign-in nor the applicable access rule.

On the 827e3b3 draft, 79 objectives and 25 shared sources cover 300 questions. Counts in A through D order were 20, 17, 18, 25 for the 80 shared items and 55, 58, 57, 50 for the 220 standalone items. Each letter totals 75. Recompute after changes.
