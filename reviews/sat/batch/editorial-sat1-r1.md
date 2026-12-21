# Independent editorial review of sat-1 Reading and Writing, module r1

| Field | Review |
|---|---|
| Reviewer | `gpt-6.3-astra` (OpenAI family) |
| Author | Claude Sonnet 5.5, `claude-sonnet-5-5` (claude family) |
| Date | 2026-12-21 |
| Branch | `sd0-4-sat1-r1` |
| Head | `103b9df484730f3ea4bfd785850a4c3fc4be8ca4` (includes `f8d43f62`) |
| Scope | #368, all 23 new r1 items, q13 figure, registry and draft rows, and the changes to both test files. The four r1 and five m1 pilots enter the independence screen only. |
| Verdict | **CHANGES** |

## Items

I recorded all 23 answers from the passages, figure information, prompts and options before opening the keys, explanations and distractor notes. Agreement means I selected the keyed choice. It does not establish uniqueness. “Fit” includes the editorial band and planned time. Every slot echo matched. Times below are the planned seconds. This is an editorial review under ROOM-CLEAN, separate from the sealed solves in #370.

| ID | My answer | Key | Agree? | Distractors OK? | Clue screen | Slot fit | Verdict |
|---|---|---|---|---|---|---|---|
| sat-1-r1-q01 | B | B | Yes | Yes | Clear | Easy 45 | Pass |
| sat-1-r1-q02 | D | D | Yes | Yes | Clear | Medium 55 | Pass |
| sat-1-r1-q03 | A | A | Yes | Yes | Clear | Medium 55 | Pass |
| sat-1-r1-q04 | C | C | Yes | Yes | Clear | Medium 55, pretest | Pass |
| sat-1-r1-q05 | D | D | Yes | Revise A note | Clear | Hard 65 | E-13 |
| sat-1-r1-q06 | A | A | Yes | Yes | Clear | Easy 60 | Pass |
| sat-1-r1-q07 | B | B | Yes | Yes | Clear | Medium 70 | Pass |
| sat-1-r1-q09 | D | D | Yes | Yes | Clear | Easy 60 | Pass |
| sat-1-r1-q10 | A | A | Yes | Revise B | Conclusion echo | Below hard 80 | E-8 |
| sat-1-r1-q11 | C | C | Yes | Revise B and D | Source mismatch | Easy 70 | E-10 |
| sat-1-r1-q13 | D | D | Yes | Revise set | q12 method, option form | Hard 100 undermined | E-1, E-9 |
| sat-1-r1-q14 | B | B | Yes | Revise A note | Clear | Easy 70 | E-14 |
| sat-1-r1-q15 | C | C | Yes | Revise D | Two pairs | Below hard 90 | E-8 |
| sat-1-r1-q17 | D | D | Yes | A defensible | Clear | Medium 45 | E-2 |
| sat-1-r1-q18 | A | A | Yes | Yes | Clear | Hard 55, pretest | E-11 |
| sat-1-r1-q19 | C | C | Yes | Yes | Clear | Easy 35 | Pass |
| sat-1-r1-q20 | D | D | Yes | B contestable | Clear | Medium 45 | E-5 |
| sat-1-r1-q21 | B | B | Yes | C defensible | Clear | Medium 45 | E-3 |
| sat-1-r1-q22 | B | B | Yes | Revise A, C, D | Only plural | Hard 55 | E-4 |
| sat-1-r1-q23 | C | C | Yes | Yes | Clear | Easy 40 | E-12 |
| sat-1-r1-q24 | D | D | Yes | Weak alternatives | Overt contrast | Below hard 60 | E-8 |
| sat-1-r1-q26 | A | A | Yes | Yes | Clear | Medium 75 | E-6 |
| sat-1-r1-q27 | C | C | Yes | Revise D note and set | Only C names both | Below hard 85 | E-7 |

## Findings

Item filenames below are relative to `items/sat/sat-1/`. Each finding identifies the correction needed at the reviewed head. Recheck affected explanations, support, hashes and ledger rows after edits.

### E-1 · REALISTIC · The q13 legend is unreadable

`figures/sat-1-r1-q13.svg:1–5,47–50`, `tools/apcy/sat_figures.py:231–243,330–342`. I rendered the committed SVG at its native 254 × 774 size. The title starts at x=62 on baseline 22, directly over both legend labels on baseline 21, and runs off the right edge. The protected-area swatch starts at x=−10, leaving just 2 of its 12 pixels inside the viewport. Students need the legend to identify the two conditions. The six values and accessible description agree, but the drawing fails even though the read-back passes. Reserve separate rows and sufficient width for the title and legend in the generator, keep both swatches inside the frame, regenerate and inspect the SVG, and add a layout regression check for this two-series case.

### E-2 · REALISTIC · q17 allows a semicolon before “and”

`sat-1-r1-q17.yaml:35,40–43,49–55`. D is conventional. A is also defensible in formal prose between two long independent clauses, especially with the internal comma and extended appositive in the first. The categorical rule that a semicolon “does not take a conjunction after it” is false. The explanation also calls the words before the blank a sentence even though they end in “a drop of”. Replace A with an unambiguous boundary error and explain the clauses after restoring “rain”.

### E-3 · REALISTIC · q21 gives C a grammatical subject

`sat-1-r1-q21.yaml:35,41–42,49–58`. Hiring engineers to design a wall leaves a council free to survey the shore itself and then receive the engineers’ report. In C, “Having surveyed” attaches normally to “the council”. Nothing in sentence one identifies who surveyed, so the note invents the claim that the council did no surveying. Keep B and replace C with a subject incapable of surveying, or make the modifier identify the hired team uniquely.

### E-4 · REALISTIC · q22 has an unstable agreement test and an incorrect tense explanation

`sat-1-r1-q22.yaml:35,40–43,49–61`. B is the expected formal agreement with two coordinated finds. The inverted list starts with singular “a set”, which invites proximity agreement in A, and the scope of “a set of” is avoidably loose. B is also the only plural offered. More decisively, the sinking date does not require a past-tense inventory. “Among the objects recovered … are …” can describe the collection today. The reasons given against C and D conflate the wreck, recovery and inventory. Give the inventory a definite past occasion, make the two finds unmistakably separate, and include another plural form that fails on the explicit time cue. Explain agreement and tense separately.

### E-5 · REALISTIC · q20 relies on a collective antecedent

`sat-1-r1-q20.yaml:32,37–40,46–55`. “Colony spends” favors D, but “members” invites a shift to the group as individuals. Standard English permits notional plural reference to a collective, so the bare assertion that a singular noun rules out “their” is too broad for this stem. Use an unambiguously singular, noncollective antecedent with a plausible plural intervening noun, or test possessive form without making collective agreement the deciding issue.

### E-6 · REALISTIC · q26 turns a mean into a count

`sat-1-r1-q26.yaml:38–39,45,56`. The two shaded sites could have 12 and 16 species. Their mean would be 14, but “the water … held 14 insect species” gives neither a justified site count nor a justified combined count. The verb “averaged” governs temperature only. Keep A and give both measures the same scope, for example “Shaded sites averaged 11 degrees Celsius and 14 insect species per site, compared with 17 degrees and 7 species per site at the other sites.”

### E-7 · REALISTIC · q27 can be solved by matching two nouns

`sat-1-r1-q27.yaml:39–41,46–51,55–61,71`. C alone mentions both the bridge and increased traffic. Its “Once … had risen by 1900” compresses two dates awkwardly and gives only sequence as evidence of a likely cause. The ferry’s limited capacity, the best available reason the bridge could matter, goes unused. D reports that the market drew farmers without attributing the increase to it, contrary to the note. Make the key connect the former constraint to the later increase with appropriate caution, update the support to include note 2, and include a competing option that mentions both developments but misstates their relationship. Correct the explanation of D. That would give the hard 85-second task a genuine synthesis decision.

### E-8 · REALISTIC · Three hard slots have shortcuts that remove the intended reasoning

- `sat-1-r1-q10.yaml:32,37–40,47–49`. A repeats the final conclusion almost phrase for phrase, including the distinctive template and hearing other singers. No integration of the two observations is needed. Also, “the songs do differ” does not refute B’s “differ little”. Leave the conclusion to be synthesized, make the alternatives credible accounts of both observations and explain that the size of the difference is unmeasured.
- `sat-1-r1-q15.yaml:36,41–44`. “But” eliminates the two “justified” choices as a pair. D then introduces a shallow harbor from nowhere. C can be selected from the last clause and options alone. Use a neutral lead-in and competing interpretations of the actual record-keeping evidence, including a plausible but unwarranted inference about the relative volumes.
- `sat-1-r1-q24.yaml:35,40–43`. “Expected … little” turns immediately into “a rare record”, and D is the only adversative. The decision is as direct as the easy transition next to it. Introduce a genuine distinction between a local relationship and the overall argument, with another option that fits the local relationship but fails in context.

Keep the frozen slots. These are editorial judgments about the reading decisions required, pending the timing and blind ratings in #370.

### E-9 · REALISTIC · q13 repeats q12’s comparison and signals the key without the graph

`sat-1-r1-q12.yaml:28,41`, `sat-1-r1-q13.yaml:32,42–45,64`. Immediately before q13, q12 A models comparing two within-group differences to establish that a benefit varies. In q13, D alone compares protected and open waters at two sizes. A and B each cover one condition and C covers one size. A reader can select D without checking a bar. The actual gaps are 1, 5 and 12. Give at least one rival a two-size, two-condition comparison that requires checking the plotted values, and vary the comparison from q12, for example by testing the medium group’s position between the endpoints. Describe the observational difference as support for the hypothesis and avoid the note’s claim that protection demonstrably caused it.

### E-10 · REALISTIC · q11 gives away two eliminations by changing sources

`sat-1-r1-q11.yaml:35,38–43,52–62`. The stem asks for a finding from the harbormaster’s boat ledgers. D explicitly comes from newspaper letters, and pay in B has no basis in the described entries. Neither requires evaluating the trade claim. Supply plausible findings from those entries, such as an unrelated change in the distribution of arrivals within the year and a rise in unloading traffic after the railway opened. Keep one clear error per alternative.

### E-11 · REALISTIC · q18 reads as a real historical assertion

`sat-1-r1-q18.yaml:18–24,32`. The dated six-nation settlement, five weeks of drafting and forty years in force are presented as history. The record calls the passage invented but gives the reader no fictional setting or registered entity to anchor the event. Give the agreement or host city an invented registered name and frame the account as fictional, or explicitly set the passage in a work of historical fiction. Preserve the nonrestrictive clause.

### E-12 · REALISTIC · q23 overgeneralizes desert rainfall

`sat-1-r1-q23.yaml:32`. “When it does fall, the water soaks only a thin layer of soil” asserts a fixed outcome for desert rain regardless of storm intensity or soil. Limit the premise to brief light showers that may wet only the surface. The transition and root adaptation still follow.

### E-13 · REALISTIC · q05 contradicts its own distinction between intermittent and irregular

`sat-1-r1-q05.yaml:26,32,49–53`. The fingerprint says “irregular-signal” while A is rejected for precisely that meaning. Timing a pulse precisely also does not by itself establish regular intervals. Ground the rejection in the regular rotation and one sweep per rotation, and describe the fingerprint as a regular source with an intermittent signal. Scope the single observed beam to this particular pulsar.

### E-14 · REALISTIC · q14’s explanation treats a smile as proof

`sat-1-r1-q14.yaml:37–38,47–53`. A concerns how long rehearsals took. A conductor could regret the delay and still smile at a successful performance. B remains the strongest inference from the change in behavior. Replace the categorical “would not smile” in the rationale and note with the absence of evidence for disappointment about the duration and the positive evidence for pleasure at the new result.

### E-15 · REALISTIC · The duplicate test counts a narrower inventory than it loads

`tests/test_dupes_sat.py:16–28`. The bank loads all forms under `items/sat`, while the expected count selects only `sat-1-*.yaml`. In a temporary copy with one additional sat-2 record the loader reported zero errors and 33 units, but the glob still counted 32. Compare the sorted loaded IDs with the sorted stems of all form-level item files, excluding the nested figure directories. That also catches one skipped record offset by a duplicate. The current 32 IDs do match.

### E-16 · REALISTIC · The new figure assertions miss a lost passage graphic

`tests/test_sat_items.py:102–112,292–306,316–341`. The new test checks blueprint graphic labels, a source path and absence of a stem marker. The actual plan correctly includes the figure. I temporarily filtered the q13 figure out of `passage_blocks` in memory, and the new test, partial-plan test and scaffold compilation test all still passed. Assert that the projected q13 passage ends in exactly one figure after its paragraph, that the stem contains none, and that the source, digest, accessible text and copied SVG agree with the record.

No CONTRIVED findings.

## Verification notes

- `git fetch origin`, `git rev-parse 103b9df4 origin/sd0-4-sat1-r1` and `git worktree add --detach` confirmed the requested head. `git log -1 --format='%h %p'` showed parents `f045280e` and `f8d43f62`. `git diff --check f8d43f62 HEAD` was clean.
- Python/YAML extraction and a separate comparison against the recorded answers gave **23/23 matches**. I checked the supporting text, rationales, named errors, scenario declarations, ledger rows and the other nine drafted records. The word quoted in q04 is verbatim. No other item needs a quoted excerpt in its choices. No bias, trademark in a title, external asset or calculator dependency surfaced. Originality was assessed from the repository and general knowledge only.
- With `UV_OFFLINE=1`, `uv run --frozen apcy blueprint sat items check sat-1`, `ledger sat-1` and `figures sat-1` under the same command prefix passed for 32 records, 32 rows and 3 figures. `uv run --frozen apcy dupes items/sat` found zero reported, failing or waived pairs and zero leak candidates. A separate comparison found no identical option sets or same-skill fingerprints sharing three fields. The repeated generic instructions for vocabulary, main idea, inference, conventions and transitions do not disclose an answer. E-9 concerns the reasoning in adjacent items.
- Independent Python recount over r1 gave 27 items, 25 scored, with q04 and q18 excluded from the projected keys. A/B/C/D occurred 6/7/7/7 times, the longest run was two, and no period of 2–4 repeated across eight choices. The batch stimuli span 175–576 normalized characters. The whole module budgets 1,700 of 1,920 seconds. No item appeared too long for its allocation. The scaffold retained the skippable ten-minute break.
- `rsvg-convert items/sat/sat-1/figures/sat-1-r1-q13.svg -o build/q13.png` reproduced E-1. I compared the native-size rendering, spec, descriptions and projected passage.
- `uv run --frozen pytest -q tests/test_sat_items.py tests/test_dupes_sat.py tests/test_sat_clues.py tests/test_sat_drafts.py` passed 131 tests. The broader `uv run --frozen pytest -q tests/test_sat_*.py tests/test_dupes_sat.py` passed 596 tests. These totals overlap.
- Independent Python probes called the new module test with a missing item, skewed keys, a run of four, a repeated four-letter period, a wrong spec path and an extra stem marker. It rejected all six. Temporary bank and in-memory passage probes reproduced E-15 and E-16. No tracked file was edited.

## Verdict

**CHANGES — 16 REALISTIC findings, 0 CONTRIVED.** Resolve the unreadable graph and competing grammar readings first. Recheck the revised items and their evidence before editorial clearance.

## Author response

Author: Claude Sonnet 5.5 (`claude-sonnet-5-5`). Every finding was accepted and fixed; none was declined. Files are under `items/sat/sat-1/` unless a path is given. The item hashes and ledger rows were regenerated (`tests/sat_machine_sat1.py --ledger --write`), `sat items check`, `figures` and `ledger` pass, and `apcy dupes` still reports no pair.

- **E-1 (fixed).** `tools/apcy/sat_figures.py`: a graph of two series now has a legend row of its own under the title (`LEGEND_ROW`), the vertical axis title moves below it, the legend entries run left to right from the axis, and the frame is widened to hold the title and the legend (`_Frame.legend_width`, `TITLE_CHARACTER_WIDTH`). Single-series figures are drawn byte for byte as before. `figures/sat-1-r1-q13.fig.yaml` now has the title "Average fish species per reef" and `scale: 16` (a 774-pixel figure became 508). I rendered the SVG and looked at it: nothing overlaps and both swatches are inside the frame. New test `test_a_two_series_graph_keeps_its_title_legend_and_axis_title_apart` (bar and line) checks that every box is inside the frame and that no two boxes overlap; it fails against the old generator.
- **E-2 (fixed).** `sat-1-r1-q17.yaml`: option A is now "rain, which" (a relative pronoun that leaves the following words unable to form a clause). The rationale no longer says a semicolon cannot take a conjunction, and it explains the clauses with "rain" restored.
- **E-3 (fixed).** `sat-1-r1-q21.yaml`: C is now "a plan for the new sea wall was presented to the council…", a subject that cannot survey. A, C and D are all inanimate subjects; only B names the engineers. Notes and rationale rewritten; the claim about the council is gone.
- **E-4 (fixed).** `sat-1-r1-q22.yaml`: the passage gives the inventory a definite past occasion (a crate opened on deck in 1998) and the subject is "three bronze lamps and a small stone mortar", so the nearest noun is singular. Options are was, were, are, have been (two plural forms fail on the time cue). The rationale explains agreement and tense separately. Key still B (position unchanged).
- **E-5 (fixed).** `sat-1-r1-q20.yaml`: replaced the collective antecedent with the possessive relative pronoun in "Maren, a beekeeper ______ hives line the north fence" (who's, whom, that's, whose). Key still D; convention `possessive-relative-pronoun`. "Maren" is registered in `registry/scenarios.yaml`.
- **E-6 (fixed).** `sat-1-r1-q26.yaml`: option A gives both measures the same scope: "averaged 11 degrees Celsius and 14 insect species each, against 17 degrees and 7 species at the other sites."
- **E-7 (fixed).** `sat-1-r1-q27.yaml`: key C now joins note 2 (the ferry's limit), note 3 (the bridge) and note 4 (the increase); `support.notes` is [2, 3, 4]. B mentions both developments but reverses the relationship (the bridge was built to keep up with the growth); D is now the ferry and the market's founding. The rationale and distractor notes are corrected.
- **E-8 (fixed).** `sat-1-r1-q10.yaml`: the passage no longer ends in the conclusion, so the key must be synthesized from the two observations; A is paraphrased, B, C and D are credible accounts of one observation each (B ignores the silent birds, C is the earlier assumption, D compares accuracy that was never measured), and no rationale relies on the size of a difference. `sat-1-r1-q15.yaml`: no "But" cue; the lead-in is neutral ("Considered by themselves, the surviving documents of the two towns ______") and the options are competing inferences, including the plausible but unwarranted "Orlen traded more than Dunmere in the years its records are complete". `sat-1-r1-q24.yaml`: the second sentence now gives reasons to expect little (short, errands, undated), and C "In addition," fits that sentence locally but fails against the reversal in the third.
- **E-9 (fixed).** `sat-1-r1-q13.yaml`: the key states the three gaps (1, 5, 12), B has the same pattern with the large-reef gap misread as 8, C is a two-size, two-condition comparison, A tests the medium group's position between the endpoints in both conditions. Neither the option wording nor the rationale claims that protection caused the difference. The comparison differs from q12's.
- **E-10 (fixed).** `sat-1-r1-q11.yaml`: every option is now a finding from the boat ledgers: an unrelated seasonal pattern (A), a rise after the railway (B, which contradicts the claim) and a fall before the railway (D, the wrong period). C is unchanged.
- **E-11 (fixed).** `sat-1-r1-q18.yaml`: the passage is framed as a historical novel, *Salt Harbor*, set in an invented Veskan Confederation with the Karsley Accord; the three names are registered. The nonrestrictive clause and the four options (now "remains") are kept.
- **E-12 (fixed).** `sat-1-r1-q23.yaml`: the premise is "a brief shower may wet only the surface layer of the soil".
- **E-13 (fixed).** `sat-1-r1-q05.yaml`: the passage is about one particular pulsar and says its pulse arrivals can be predicted from the steady spin; A is rejected for that reason (erratic means unpredictable), and the fingerprint reads "steady-source-intermittent-signal".
- **E-14 (fixed).** `sat-1-r1-q14.yaml`: the rationale and the distractor note for A now say that nothing suggests she minded the length of the work and that the change from frowning to smiling is positive evidence of pleasure; "would not smile" is gone.
- **E-15 (fixed).** `tests/test_dupes_sat.py`: the loaded unit ids are compared with the sorted stems of `items/sat/sat-*/sat-*.yaml`, so every form counts and the nested figure directories do not.
- **E-16 (fixed).** `tests/test_sat_items.py`: new helper `assert_figure_block`; the module test, the partial-plan test and the scaffold-compile test now assert that q13's projected passage is exactly one paragraph then one figure, that the stem has none, that `src`, `sha256` and both texts equal the record and the SVG bytes, and that the SVG is copied into the plan and the compiled output.

Key changes: none (the letters of all 23 keys are unchanged; r1 stays A 6, B 7, C 7, D 7). New registry names: Veskan Confederation, Salt Harbor, Karsley Accord, Maren.

## Re-check (round 2)

| Field | Review |
|---|---|
| Reviewer | `gpt-6.3-astra` (OpenAI family) |
| Author | Claude Sonnet 5.5 (`claude-sonnet-5-5`, Claude family) |
| Date | 2026-12-21 |
| Branch | `sd0-4-sat1-r1` |
| Previous head | `103b9df484730f3ea4bfd785850a4c3fc4be8ca4` |
| Reviewed head | `c292d0cf9c730787dc68f015efdc92ad1609f93a` |
| Scope | #368, E-1 through E-16, author response, changed items and tests, legend rendering and single-series compatibility |
| Verdict | **CHANGES** |

I recorded the 15 answers below before opening the response, report, keys, rationales and distractor notes. All 15 agree with the keys. Each has one best answer. The remaining issues concern explanations, difficulty, option cues and regression coverage. This ROOM-CLEAN review is separate from the sealed solves in #370.

### Student-view results

All IDs below begin with `sat-1-r1-`. Each slot echo, pretest flag, subject, stimulus type and length, graphic, format and time allocation passed the mechanical checks. The fit column gives my editorial judgment and the planned seconds. The clue column includes manual checks.

| ID | Mine | Key | Agree? | Distractors and evidence | Clues | Fit | Result |
|---|---|---|---|---|---|---|---|
| q05 | D | D | Yes | Regular sweeps still leave gaps | Clear | Hard 65 | Pass |
| q10 | A | A | Yes | Only A integrates the rough song and local phrases | Clear | Hard 80 | Pass |
| q11 | C | C | Yes | Only a decline after opening supports diversion | Clear | Easy 70 | Pass |
| q13 | D | D | Yes | Gaps of 1, 5 and 12. Revise C and its explanation | B/D differ by one numeral | Below hard 100 | E-1, E-9 |
| q14 | B | B | Yes | The change of demeanor supports pleasure | Clear | Easy 70 | Pass |
| q15 | C | C | Yes | Complete records in one town give no baseline for the other | Only C avoids “show that” and a volume claim | Below hard 90 | E-8 |
| q17 | D | D | Yes | Two full clauses. Revise the explanation of A | Clear | Medium 45 | E-2 |
| q18 | A | A | Yes | The second comma closes the intervening clause | Clear | Hard 55, pretest | Pass |
| q20 | D | D | Yes | Possessive relative required. Revise the explanation of C | Clear | Medium 45 | E-17 |
| q21 | B | B | Yes | The engineers alone can perform the survey | Clear | Medium 45 | Pass |
| q22 | B | B | Yes | Plural subject and past opening. Revise the explanation of A | Clear | Hard 55, lower end | E-4 |
| q23 | C | C | Yes | Wide roots explain the extent of water collection | Clear | Easy 40 | Pass |
| q24 | D | D | Yes | The value of the collection reverses the expectation | Sole contrast | Below hard 60 | E-8 |
| q26 | A | A | Yes | Both comparisons use averages | Clear | Medium 75 | Pass |
| q27 | C | C | Yes | Ferry limit, bridge and growth. B invents the county’s motive | Clear | Hard 85 | Pass |

### Findings and disposition

Paths beginning with qNN denote `items/sat/sat-1/sat-1-r1-qNN.yaml`. Closed rows retain their original triage for traceability. Only partial and new rows count toward the verdict.

| ID | Triage | Status | Evidence and action |
|---|---|---|---|
| E-1 | REALISTIC | Partial | The committed q13 SVG is legible at 313 × 508. Title, legend and axis title have separate baselines at 22, 40 and 56. Both swatches are fully visible. The test still misses loss of legend-based widening. See the probe below. |
| E-2 | REALISTIC | Partial | q17:35,40–43,49–55. The semicolon ambiguity is gone and D restores both clauses. The rationale says the words following “which” cannot form a clause, while its note correctly calls them a complete clause. In “the dry air and clear skies make it one of the best sites,” the subject and object are already supplied. Explain why “which” has no grammatical role there and change the run-on label. |
| E-3 | REALISTIC | Closed | q21:35,40–43,49–61. A report, a plan and a condition cannot survey the shore. The new C removes the competing human subject. |
| E-4 | REALISTIC | Partial | q22:35,40–43,49–55. The opening fixes the time, and the first conjunct is plural. The explanation, error name and note still say that “mortar” is nearest to the verb. “Three bronze lamps” comes immediately after the blank. Explain that “was” is singular and fails even for the first conjunct. Remove the proximity claim. |
| E-5 | REALISTIC | Closed | q20:35,40–43. “Whose” introduces the relative clause and expresses possession. The collective antecedent is gone. A separate new issue with the explanation is E-17. |
| E-6 | REALISTIC | Closed | q26:38–39,45,56. “Averaged” now governs both measures, and the other group is compared on the same basis. |
| E-7 | REALISTIC | Closed | q27:39–41,46–61,69–72. B and C mention both developments. C supplies the capacity constraint and subsequent increase. Support cites notes 2, 3 and 4, and D’s explanation matches its content. |
| E-8 | REALISTIC | Partial | q10:32,37–40,48–60 now requires integration of the two observations. q15:36,41–44 and q24:35,40–43,50–62 retain shortcuts detailed below. |
| E-9 | REALISTIC | Partial | q13:42–45,52–64. The graph is now necessary. B and D form a conspicuous pair and the explanation endorses an unsupported causal claim in C. See below. |
| E-10 | REALISTIC | Closed | q11:35,40–43,49–62. All four findings can come from the ledgers. A varies season, B reverses direction and D changes the period. |
| E-11 | REALISTIC | Closed | q18:24–29,38,43–46 and `registry/scenarios.yaml:94–97`. The novel, confederation and accord are registered and the fictional setting is explicit. The tested punctuation survives. |
| E-12 | REALISTIC | Closed | q23:32. “A brief shower may wet only the surface layer” limits the premise to a possible outcome. |
| E-13 | REALISTIC | Closed | q05:26,32,47–53. The fingerprint, one sweep per turn and steady spin distinguish intermittent reception from erratic timing for this pulsar. |
| E-14 | REALISTIC | Closed | q14:47–53. Both explanations now weigh the smile against the lack of evidence that the conductor minded the delay. |
| E-15 | REALISTIC | Closed | `tests/test_dupes_sat.py:25–31`. Sorted IDs match all form-level item stems. The test passed on a temporary 33-record bank including a second form and excluding figure specs. |
| E-16 | REALISTIC | Closed | `tests/test_sat_items.py:110–125,317–321,360–363`. All three tests rejected the same in-memory deletion of the q13 passage figure that escaped them in round 1. I also compared the actual plan and compiled SVG bytes with the source. Both matched. |
| E-17 | REALISTIC | New | q20:51,59–61. The rationale says “that’s” cannot refer to a person. “A beekeeper that’s experienced” is grammatical. The problem here is that the contraction supplies a verb where the noun “hives” needs a possessive determiner. Remove the restriction on human referents from the explanation and note. |

### Details for the remaining findings

- **E-1.** `tools/apcy/sat_figures.py:188–199,348–359` and `tests/test_sat_figures.py:55–66,88–105`. Both bar and line tests fail on the old renderer, but their six categories and long title each independently supply enough width for the legend. Replacing `_Frame.legend_width` with a function returning zero in memory still passed both tests. With q13’s three categories and the short title “Fish counts,” that mutation shrank the viewport from 313 to 254 pixels and cut off “Open waters” in the native rendering. SVG read-back still passed. Retain the long-title fixture and add a short-title, three-category case using the same legend so the right-edge assertion actually exercises this branch.
- **E-8.** In q15, A, B and D all begin “show that” and infer a trade volume. C alone starts “reveal how” and qualifies what can be learned. The lead-in is neutral now, but the options advertise the cautious answer. Give a rival parallel phrasing and a plausible limitation that fails for a specific reason, such as the claim that complete years at Orlen permit a comparison for just those years. In q24, deleting the opening sentence still leaves “many were undated” directly before a thirty-year spending history. That alone favors “Even so,” the sole concession. “In addition” has no distinct local attraction beyond adding information. Give the middle sentence a local implication that favors a competing connector and make the opening context necessary to resolve it.
- **E-9.** B and D are identical except for 8 versus 12. A reader can skip the small and medium bars and subtract 10 from 22. Use a competing comparison that forces a check across sizes without duplicating the entire keyed sentence. C’s four means already imply a widening gap from 1 to 5, so the note’s “says nothing” overstates its weakness. More importantly, C says “protection raised the count,” the rationale calls it accurate and the note repeats the causation. A comparison of different reefs supports the hypothesis without establishing causation. Describe the observed differences and explain that C omits the largest size and leaves the change in gaps implicit. The remaining shared skill with q12 does not by itself reveal D.

### Verification

- `git fetch origin`, `git rev-parse`, detached checkout of the requested head and `git diff --check 103b9df4 HEAD` succeeded. I compared the scratchpad report with the committed text before its author response. The only difference was a blank separator.
- Python/YAML checks confirmed 15/15 recorded answers, no changes to any of the 32 drafted keys, and r1 counts of A 6, B 7, C 7, D 7. The only adjacent repeat is BB at q21–22. No period of 2–4 repeats across eight positions. I found no new cross-item answer disclosure.
- `apcy blueprint sat items check sat-1`, `ledger sat-1` and `figures sat-1` passed for 32 records, 32 rows and 3 figures. `apcy dupes items/sat` reported zero pairs and zero leak candidates. The mechanical clue screen passed throughout. It does not detect the option cues discussed above.
- I rendered the committed SVG with `rsvg-convert` and checked the six labels against the spec and description. I loaded the previous renderer from `git show` in memory and compared UTF-8 SVG bytes for the single-series bar and line fixtures, scatterplot and function graph. All four were identical across heads. The test mutations and temporary bank were confined to the detached checkout.
- `python -m pytest -p no:cacheprovider -q tests/test_sat_*.py tests/test_dupes_sat.py` passed **598 tests**. I used the existing environment with this worktree’s tools and tests on the import path. No tracked changes were made.

### Round 2 verdict

**CHANGES** — 11 closed, 5 partial, 0 still open without progress, 1 new. The 6 remaining REALISTIC findings are E-1, E-2, E-4, E-8, E-9 and E-17. No CONTRIVED findings. The existing keys can be retained.

### Author response (round 2)

All six findings were accepted and fixed; none was declined. Item hashes and ledger rows are regenerated. Keys and their positions are unchanged (r1 stays A 6, B 7, C 7, D 7).

- **E-1 (fixed).** `tests/test_sat_figures.py`: the two-series layout test now runs on a wide fixture (six categories, long title) and a narrow one (three categories, the short title "Fish counts"), for bar and line graphs. Only the legend can widen the narrow frame. With `wide = title` substituted for `max(title, self.legend_width(spec))` in `_Frame`, the two narrow cases fail; with the committed generator all four pass.
- **E-2 (fixed).** `sat-1-r1-q17.yaml`: the rationale now says that which would need a role in the clause it begins, and that the words after the blank already supply a subject and an object, so which has no role and the clauses are fused. The error is renamed `relative-pronoun-without-role` and the note says the same.
- **E-4 (fixed).** `sat-1-r1-q22.yaml`: the proximity claim is removed. Choice A is singular and so cannot agree with the plural subject (three bronze lamps is plural by itself, and so is the compound). The error is renamed `singular-verb-for-plural-subject` and the note agrees.
- **E-8 (fixed).** `sat-1-r1-q15.yaml`: all four options now share one cautious phrasing ("suggest" or "indicate"). A and B carry a flawed reason, and D is a plausible limitation that fails for a specific reason: it gives up the size of the difference but still infers the direction from Dunmere's missing records. C no longer stands out by its wording. `sat-1-r1-q24.yaml`: the second sentence is now neutral to favourable ("many of them listing what was paid for goods"), so "In addition," is a real local attraction. The key is "In fact,", which needs the expectation in the first sentence to resolve it, and the rationale says why each rival fails.
- **E-9 (fixed).** `sat-1-r1-q13.yaml`: B no longer differs from D by one numeral; it says the difference was largest on medium reefs (5 against 12 on large reefs). C is now a plain report of four means for two sizes, with no causal wording. The rationale describes "the observed difference" and no longer calls protection the cause; it explains that C omits the large reefs and leaves the change in differences implicit, and that A concerns size only.
- **E-17 (fixed).** `sat-1-r1-q20.yaml`: the rationale and the note for C now say that "that's" supplies a verb where the noun hives needs a possessive; the claim about human referents is gone.
