# SAT-1 duplicate and clue screen

## First review on 2026-12-21

GPT-6.3 Astra recorded the candidates in [screen.yaml](screen.yaml) from the 147 items
at `e76ef28b`. At `257cdfd9`, run the [SAT pair screen](../../../docs/dupes.md#sat-draft-pair-evidence)
from the repository root. The inventory hash was
`387ef70cc82ff07e7685448c794db0314e151c7514ea1c23d748e7b67969f8ab`.
The run covered all 10,731 pairs, including the 1,213 pairs between alternatives of the
same section. It preserved clue direction, pretests and comparisons across subjects.

| Candidate | Count |
| --- | ---: |
| Same stem | 326 |
| Repeated short answer phrase | 118 |
| Key or rationale clue | 41 |
| Matching option multiset | 9 |
| Matching math template | 3 |
| Matching task fingerprint | 2 |
| Stimulus similarity at or above 0.50 | 2 |
| Prompt similarity at or above 0.50 | 0 |

Each candidate has an opening row with detector evidence. Two independent GPT-6.2 Sol
sessions inspected the source material, one for repeated stems and one for the other
rules. They dismissed 469 findings individually and disputed 32 on 20 distinct pairs.
A separate GPT-6.3 Astra reviewer read those 20 pairs and their objections. Reusing
a skill can be appropriate when both prompts still require independent evidence or
computation. The reviewer closed 22 of the 32 findings on that basis or on the
specific distinctions recorded for the pair.

Ten findings across four pairs required edits. Follow the `supersedes` links for the
original objections and their dispositions. A paired item on the other route can
still reveal a result during repeat practice.

| Item needing revision | Related item | Reason |
| --- | --- | --- |
| m2-lower q14 | m2-upper q14 | The upper solution supplies the missing side of the lower triangle. |
| m2-lower q17 | m2-upper q17 | Each item supplies the other's intermediate constant, with the arithmetic reversed. |
| r2-upper q18 | r2-upper q15 | The same three punctuation errors eliminate all the distractors in both questions. |
| r2-upper q22 | r2-lower q22 | Each passage immediately contradicts a categorical belief about an organism and repeats the same transition traps. |

The [earlier text scan](sat1-six-module-screen.md) used a narrower rule set.
Its 32 matches are a different set from the 32 disputed findings here.
This round records detector review only. The [independent reading requirement](../../../docs/decisions/0009-sat-screening.md)
also covers the items without a detector flag.

## Review of the first edits on 2026-12-21

At `35621da5` the [four edits](sat1-copyedits.md) changed the inventory to
`5f8045c465bc97a7d286f00a0236026e3abdac1809594058e11aeec3fa1a7c95`.
The same detector covered all 10,731 pairs again. Of 501 findings, 460 retained both
item hashes. An independent GPT-6.2 Sol editor read the 41 changed findings and all ten
prior objections, including two that no longer triggered the detector. Eight were in
both groups. The ledger combines the two assessments for each such finding and links
them to the original objection.

The editor dismissed 35 of the 41 detector findings. Four of these also resolved the
Mathematics objections. The two revised computations now require independent work.
Eight distinct findings still require revision in Reading and Writing. The new theater
distractor can be eliminated by punctuation alone, leaving the two other eliminations
in the same positions as the weaving item. The moss passage still supports a contrasting
transition as well as an example. The ledger keeps both clue directions where applicable.

## Revised pilot at 4240afd3

Inventory `d20f044769fe70bb6dc9f17831c1c3d1f45998642b3b13f346598895ce0d32ad`
covers all 147 items and 10,731 pairs. There were 480 detector hits, of which 146 retained
the same ordered item hashes and a closed finding. Independent GPT-6.2 Sol editors
read all 221 other stem matches, 113 other detector matches and eight earlier objections.
The ledger combines repeat observations about the same rule and ordered pair.

Four findings still need work. Both directions of the weaving and theater rationale
comparison and their shared stem show that the same three punctuation errors remain.
The coach and pulsar also use a clock cue to signal regularity. The moss and bat
transition questions now distinguish the intended relations. A separate defect in
the comet sentence is recorded under the Reading and Writing editorial pass.

## Revised pilot at 4fcba4df

Inventory `0a9830e91c8c7a9004cad19a5661becf7f857f362d8255e2c6a2b7ba4bba8ec2`
covers all 147 items and 10,731 pairs. Of 482 hits, 386 had unchanged hashes
and existing dispositions. A separate GPT-6.2 Sol editor reviewed 54 new stem
matches and 42 other candidates, finding no cross-item clue. All four earlier
objections were resolved. The theater question now compares colon positions
and the pulsar question no longer uses the clock analogy. Two new observations
also cover prior objections. The ledger combines both reasons at each of these
ordered pairs. Standalone defects in upper reading items 9, 25 and 27 remain
in the editorial and solve reports.

## Revised pilot at 66df5858

Inventory `62decaf923cec5aa54cc22f8f2607dcd377f64acdf9c18d871a62e06b6ebec80`
covers 147 items and all 10,731 pairs. Of 484 hits, 383 had unchanged
dispositions. GPT-6.2 Sol reviewed 61 stem matches and 40 other candidates.
The editor cleared 100. One objection remains on the two animal-call tasks.
The warbler explanation in r1 question 10 repeats the rejected assumption
needed to answer r2-lower question 4. The planned repair retains the
inheritance and learning comparison while removing the shared argument.

## Revised pilot at 77510def

Inventory `59bf270ba81c34ca34b9cc45f13ac417bbdff90424663ee1fa636b2adb054955`
covers 147 items and all 10,731 pairs. Of the 475 candidates, 398 had
unchanged dispositions. GPT-6.2 Sol cleared 63 new stem matches and 14
other candidates. The warbler question now compares song learning in
different rearing conditions. It no longer supplies the prairie-dog inference.
The reviewer also caught two individual explanations that disagree with
their options. The separate editorial round records both corrections needed.

## Revised pilot at 937ee5e1

Inventory `eaaee093fd6797d7a534893e2c5ac7a33826d411673647361de38d5f3b6b5171`
covers all 10,731 pairs of the 147 items. Of 461 hits, 328 retained
unchanged dispositions. GPT-6.2 Sol cleared 118 of 119 new stem matches
and all 14 other candidates. Both question 18s on the upper route test
closing a relative clause and rejecting a colon between a subject and its
verb. That pair remains disputed pending a new set of distractors.

## Revised pilot at 647cfc49

Inventory `99a55352dba32322b5cb2a93c2112859029a05aa2e9122f0d7d3572a5fb19cdf`
covers the same 147 slots and 10,731 pairs. Of 462 hits, 391 retained their
previous decisions. GPT-6.2 Sol cleared 59 of 62 new stem matches and all
nine other candidates. The new theater item resolves the objection to the
two question 18s. Upper Reading 17 still repeats the placement of a closing
mark before the main verb with first Reading 18, lower Reading 17 and
upper Reading 16. All three objections remain open at this revision.

## Revised pilot at 11f77410

Inventory `dc592778dabfa8bd67d6ed8f1a2cd0cf53879c50b27e2818af2137b670b62f3c`
covers 147 items and 10,731 pairs. Of 462 hits, 439 retained their
decisions. GPT-6.2 Sol cleared 19 of 20 fresh stem pairs and all three
other hits. The new journal sentence removes two repetitions involving
the comet and the initial module. Both second modules still invite the
same way to eliminate a lone comma and a semicolon before the verb in
question 17. That objection stays open.

## Revised pilot at 8eed8377

Inventory `4bae6bef0a1e7c40855d896d20983bfda1b387309957ec41967a5e6be0cad5f2`
covers 147 items and 10,731 pairs. Of 467 hits, 425 retained their
decisions. GPT-6.2 Sol cleared 31 of 34 fresh stem matches and all
eight other hits. This includes a recheck of the previous comma
objection. The journal item now requires distinguishing identifying
and supplementary names. All three pairings of upper Reading questions
22, 23 and 24 still ask for a concluding transition followed by an
inference. These three findings require distinct transition tasks.

## Revised pilot at f5186343

Inventory `5aaae34c8e28b380435f97182de4f8a7b4883534179ec508dc72103acf6d396d`
covers 147 items and 10,731 pairs. Of 444 hits, 416 retained their
decisions. GPT-6.2 Sol cleared all 19 changed stem matches and nine
other hits. All three previous disputes cleared. Students now illustrate
a difference in recovery times, qualify evidence linking a speech to
the wording of an ordinance, and apply a dictionary eligibility rule.

## Revised pilot at 4e477f06

Inventory `79c47e85e20671f78bfca8eb9eded4d4d0b010c99d7d0a2cf403019aad51552c`
covers 147 items and 10,731 pairs. Of 442 hits, 399 retained their
decisions. GPT-6.2 Sol cleared 36 of 37 changed stem matches and all
six lexical matches. First Reading 19 and upper Reading 18 both use
a singular subject with a plural noun in an intervening modifier
to eliminate two alternatives in a theater context. Upper Reading 18
needs a different second decision.

## Revised pilot at 842a6f9a

Inventory `7aeb664c1247b5548d3aeb06a641e8f2a8bc3af9a76223ccfc007a9ef34a874b`
covers 147 items and 10,731 pairs. Of 442 hits, 422 retained their
decisions. GPT-6.2 Sol cleared 19 changed stem matches and one
answer-phrase match. The theater question now requires colon placement
and parallel phrasing, resolving the earlier agreement objection.

## Revised pilot at 53e1c6c8

Inventory `1916a51cdb03b003628a7a3338dffc712c9f67986bcda9cea626329e2a4f9bd3`
covers all 147 items and 10,731 pairs. All 442 detector hits had prior
dispositions on the same hashes. The two changed Reading items were
reviewed in both passes in [E020](../sat-1/editorial/reading-round-fourteen.md).
Neither produced a new hit.

### Two manual comparisons across Math alternatives

GPT-6 Luna reported these concerns in [E018](../sat-1/editorial/math-round-supplemental-cross.md). GPT-6.3 Astra compared the actual tasks with the earlier [uncertainty](../sat-1/editorial/math-round-three-cross.md) and [identity](../sat-1/editorial/math-round-five-cross.md) reviews. Both pairs are on alternate routes. Both were evaluated even though a single sitting cannot present both items in a pair.

**sat-1-F109 withdrawn in sat-d-3061.** Lower 12 constructs the interval 29 to 35 minutes from a rider mean and a stated margin. Upper 12 recovers the 1.4 mm half-width and distinguishes a population estimate from a prediction for another sample. The interpretation is shared, but neither prompt supplies the other’s inputs, direction or distractor decision.

**sat-1-F110 withdrawn in sat-d-3063.** Lower 17 already has equal x-coefficients. Expanding and matching the constant gives -9. Upper 17 needs both 3a = b + 23 and 5 − 4a = b, then b − a. The identity principle is shared, but the single constant in the first equation cannot determine either parameter in the second.

## Independent recheck at 69a084d7

The [two-pass Math review](../sat-1/editorial/math-round-fifteen.md) covers all 22 upper Math items. E018 and the Astra dispositions above remain as history. Luna had edited questions and Astra was a primary solver, so neither is the editor of record here. GPT-6.2 Sol independently [compared all 67 cross-module pairs](../sat-1/editorial/math-round-fifteen-cross.md). The pilot excludes Sol’s prior supplemental solve from every decision.

The inventory `f4aeea219055d8d2e54b0f8e614bf863a90f551e70680b1d5be479decd6da93e` covers 147 items and 10,731 pairs. All 103 refreshed stem and 13 lexical matches were false positives. The separate editorial comparison found a repeated weighted-total task in Math, recorded as F117 for revision.

**sat-1-F109 withdrawn in sat-d-3297.** B12 adds and subtracts a supplied margin from a supplied sample mean to construct a population-mean interval. C12 halves the width of a supplied interval and interprets the margin for the population mean.

**sat-1-F110 withdrawn in sat-d-3299.** B17 matches a single constant after expansion because the x coefficients already match. C17 matches two independent coefficients in a one-variable identity and subtracts the resulting constants.

## Recheck at 5fbd0121

Inventory `901629edba50c53c662d2911bf05f2986a5ce30083caad7fed3785e50b7499fa`
contains 444 candidates. Of the 22 refreshed comparisons, 21 were false
positives. The chess explanation gives a partial meaning clue for the word
“reluctant” on the other route. Replace the related distractor. The independent
[Math editor](../sat-1/editorial/math-round-sixteen-cross.md) cleared the
mixture question but flagged two items whose full graphing solution is to
read two intersections and add a pair of coordinates. Revise the upper task.

## Final check at 06f5e10c

Inventory `a8e734292070a6ea7dc7f5adf975ae5ee96c5509a270e0db559e9379eceef5d1`
covers all 10,731 pairs. The chess distractor now refers to embarrassment.
The editor checked the earlier objection and all 13 refreshed pairs, with
no open dispute among 444 detector matches. The [upper Math recheck](../sat-1/editorial/math-round-seventeen-cross.md)
distinguishes a coordinate sum from finding a midpoint and its horizontal
distance to a vertex. The [student reading](../sat-1/editorial/reading-round-seventeen.md)
also supports the revised chess item.
