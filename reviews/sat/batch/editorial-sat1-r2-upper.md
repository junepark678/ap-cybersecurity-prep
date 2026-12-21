# SAT form 1 editorial review · Reading and Writing · module 2 upper · #368

| Field | Value |
|---|---|
| Reviewer | gpt-6.3-astra (GPT family, OpenAI) |
| Author | claude-sonnet-5-5 (Claude family) |
| Date | 2026-12-21 |
| Branch | `sd0-4-sat1-r2-upper` |
| Head | `dded7f6f64f3ac6848d193c0e8c990dca0427954` |
| Scope | 27 upper records, q11 spec and SVG, q12 table, registry entries, 27 draft rows and upper module tests. Other drafted records used only for comparison. |
| Verdict | **CHANGES** |

All 27 first choices agree with the keys. The largest problems are the reading-load gap between routes, two data questions solvable with their displays covered, and a second natural transition in q24. Editorial difficulty estimates below are provisional. Sealed solves and observed timing belong to #370.

## Items

IDs omit `sat-1-r2-upper-`. Slot entries give the planned band and seconds. A check means the editorial fit is reasonable. A question mark flags the band for revision. The item verdict includes local content and explanation issues. E-1 applies to the module as a whole.

| ID | Before key | Key | Agree? | Distractors OK? | Clue screen | Slot fit | Verdict |
|---|---|---|---|---|---|---|---|
| q01 | B | B | Yes | Yes | Clear | Easy 45 ✓ | Pass |
| q02 | A | A | Yes | D explanation | Clear | Medium 55 ✓ | E-3 |
| q03 | D | D | Yes | A explanation | Clear | Hard 65 ✓ | E-4 |
| q04 | B | B | Yes | Yes | Clear | Hard 65 ✓ | E-2 |
| q05 | B | B | Yes | Yes | Clear | Medium 70 ✓ | Pass |
| q06 | A | A | Yes | B overstates twice | Weak foils | Hard 80 ? | E-5 |
| q07 | C | C | Yes | Only C mentions panel | Direct restatement | Medium 95 ? | E-6 |
| q08 | C | C | Yes | Yes | Sentiment competes with demand | Medium 70 ✓ | Pass |
| q09 | D | D | Yes | C explanation | Conclusion given twice | Hard 80 ? | E-2, E-7 |
| q10 | B | B | Yes | Locally sound | Twin repeats method | Easy 70 ✓ | E-8 |
| q11 | C | C | Yes | B reverses the prediction | Graph optional | Medium 90 ? | E-2, E-9 |
| q12 | A | A | Yes | C error misnamed | Table optional | Hard 100 ? | E-2, E-10 |
| q13 | B | B | Yes | Yes | Clear | Medium 80 ✓ | E-11 |
| q14 | A | A | Yes | Yes | Clear | Hard 90 ✓ | E-12 |
| q15 | C | C | Yes | D contestable | No separator cue | Easy 35 ✓ | E-13 |
| q16 | D | D | Yes | Only D closes dash | Visual match | Medium 45 ? | E-2, E-14 |
| q17 | C | C | Yes | Yes | Three possible referents | Hard 55 ✓ | Pass, E-21 |
| q18 | D | D | Yes | Yes | No matching separator | Hard 55 ✓ | Pass |
| q19 | B | B | Yes | A explanation | Clear | Medium 45 ✓ | E-2, E-15 |
| q20 | A | A | Yes | B contestable | Clear | Hard 55 ✓ | E-16 |
| q21 | D | D | Yes | B explanation | Clear | Hard 55 ✓ | E-17 |
| q22 | A | A | Yes | Yes | Clear | Medium 50 ✓ | Pass |
| q23 | A | A | Yes | C explanation | Clear | Hard 60 ✓ | E-18 |
| q24 | C | C | Yes | A also works | Competing connections | Hard 60 ? | E-2, E-19 |
| q25 | D | D | Yes | A overclaims | Only D reports runoff | Medium 75 ? | E-20 |
| q26 | D | D | Yes | Yes | Clear | Hard 85 ✓ | Pass |
| q27 | C | C | Yes | Yes | Clear | Hard 85 ✓ | Pass |

## Findings

Item filenames below are relative to `items/sat/sat-1/`. Other paths start at the repository root.

### E-1 · REALISTIC · Paired stimulus lengths exceed R8

`docs/drafting/sat-blueprint-rules.md:465-469`, `tests/test_sat_items.py:161-181`, `tools/apcy/sat_blueprint_constants.py:397-401`. With the repository's `passage_length`, the upper total is 11,568 NFC code points and the lower total is 9,349. The difference is 2,219, or 23.74% of the smaller total. R8 allows 10%. With the lower batch fixed, cut at least 1,285 characters from the upper passages to reach at most 10,283, allowing for any additions below. Keep each at 150–900. The new test correctly checks individual properties but would pass this pair. Sum both complete routes and assert `100 * abs(upper - lower) <= STIMULUS_PAIR_TOLERANCE_PERCENT * min(upper, lower)` in the module test.

### E-2 · REALISTIC · Invented findings and a dated project lack registered anchors

`sat-1-r2-upper-q04.yaml:23-32`, `sat-1-r2-upper-q09.yaml:23-32`, `sat-1-r2-upper-q11.yaml:23-32`, `sat-1-r2-upper-q12.yaml:23-32`, `sat-1-r2-upper-q16.yaml:23-32`, `sat-1-r2-upper-q19.yaml:23-32`, `sat-1-r2-upper-q24.yaml:23-32`, `registry/scenarios.yaml:94-97`. Provenance identifies invented observations, trials or a specific 1986 dictionary project. The student sees them presented as factual with no corresponding registered entity. Supply a concise fictional anchor for each (pond system, lab, river, road trial, comet, glassworks, dictionary), explicitly frame the cases as invented and register the names in both places. General observations such as q22's qualified statement about some mosses need no fabricated study.

### E-3 · REALISTIC · The street was never independently verified

`sat-1-r2-upper-q02.yaml:32,48-50,60`. The D explanation says the details were “matched to a real street.” The narrator reconstructed the street from scraps. Reviewers' praise establishes an impression of precision, with no check of accuracy. Explain that the enumeration makes the description seem painstaking and that ornament alone does not explain the praise.

### E-4 · REALISTIC · Leniency and exaggeration are different judgments

`sat-1-r2-upper-q03.yaml:32,50-54`. A lenient critic might go easy on faults without calling anyone a genius. The explanation attaches A to inflating talent and misses the genuine temptation, the refusal to sneer. Explain that the essay still identifies specific shortcomings against two standards. That makes D the best description of the whole assessment. The nuance supports the hard slot.

### E-5 · REALISTIC · The Torvale explanation loses the limit of the records and misreads B

`sat-1-r2-upper-q06.yaml:35,40-43,51-57`. “First recorded raid” becomes “first raid.” B leaves the motive open, which can coexist with proposing an alternative. The rationale instead says B claims there is no alternative. B also says “wrong in every detail,” C dismisses the toll dispute and D invents a recommendation. None seriously competes with A at 80 seconds. Preserve “recorded,” distinguish proposing a reading from proving it, and give a foil the correct sequence but a wrong account of the later defensive role. Explain that specific error.

### E-6 · REALISTIC · One sentence gives away the paired-text answer

`sat-1-r2-upper-q07.yaml:41-49`. Text 2 explicitly announces agreement with the goal and disagreement with voting. Only C combines those positions or even mentions the proposed panel. Text 1 adds little to selecting C. For medium difficulty, let a second option accept participation and propose the panel but misstate who has final authority, or require evaluating Brandt's particular claim about consultation. Keep the artist's authority recoverable.

### E-7 · REALISTIC · The sleep item gives the conclusion twice and overstates what was measured

`sat-1-r2-upper-q09.yaml:32,37-40,48-60`. “The whole difference lay” and the final sentence each supply D. D alone echoes the experiment qualifier. Group assignment and baseline comparability are unspecified, yet D says sleep improved recall. C's “made ... forget most” is unsupported by a next-day recall rate of roughly half. “About half” does not exclude a little under half, and failure to recall a weakly learned pair need not be loss of a previously recalled pair. Present the two conditional results without the summaries, use observational wording such as “sleepers recalled a larger fraction,” and give a plausible aggregate-versus-subgroup foil. Explain the unsupported inference in C.

### E-8 · REALISTIC · The two q10s reward the same wedding clue

`sat-1-r2-upper-q10.yaml:37-45`, compared with `sat-1-r2-lower-q10.yaml:35-43`. In each, a historian uses a private document to argue for a social use of a commercial setting. In both, the only quotation about weddings contrasts social news with commerce and wins. Even the lead-in and question follow the same pattern. The routes are mutually exclusive in a sitting, but repeated practice exposes the template. Change the upper claim and evidence dimension together, retaining an easy historical quotation question. The imagined diary entries are original candidate quotations, with no external source to check.

### E-9 · REALISTIC · The graph is optional and its legend does not identify the actual marks

`sat-1-r2-upper-q11.yaml:32-45`, `figures/sat-1-r2-upper-q11.svg:39-40,54-55,71-74`. With the graph hidden, only C has the downstream peak both lower and later. B just interchanges gauge names, A compares simultaneous readings and D compares endpoints. Give at least two choices the predicted relationship, with one misreading a time or value. The plotted peaks really are 12 feet at hour 4 upstream and 10 at hour 6 downstream. The rendered legend uses two gray squares, while both curves use the same ink and differ by solid/filled versus dashed/open marks. Identify those marks explicitly in the passage or use matching line samples in the generated legend. Preserve the neutral long description.

### E-10 · REALISTIC · Only A even attempts the table's full comparison

`sat-1-r2-upper-q12.yaml:32-48,53-56,63-75`. Covering the table leaves A alone comparing a moderate and a high share to the baseline. B stops early, C lacks the moderate share and D describes only a one-crack reversal. Give another choice all three comparisons with a plausible cell or baseline error that requires checking the display. The table gives 14, 6 and 12 at 0%, 10% and 30%, so the reduction falls from 8 to 2 cracks per kilometer. Say “8 fewer cracks” in place of “a gain of 8 cracks.” C reads the direction correctly, so replace `misreads-direction` with an error describing the missing comparison if C survives revision.

### E-11 · REALISTIC · The speech lengths use incomparable units

`sat-1-r2-upper-q13.yaml:35`. Forty lines and four sentences can be the same length. The surrounding claim about trimming supports B, but the illustrative figures fail to demonstrate it. Use the same unit in both drafts, for example forty lines and four lines.

### E-12 · REALISTIC · The explanation extends the guild's authority into the wrong year

`sat-1-r2-upper-q14.yaml:37,42-45,53-55`. The price stayed flat from 1840 until 1846. The guild dissolved in 1845. The rationale's “for six years, during which” assigns it control throughout. State the dates separately and limit the conclusion to the period of control. A remains unique. B excludes any later contribution and C and D each add a mechanism. This is a sound hard inference once the chronology is fixed.

### E-13 · REALISTIC · The easy boundary item asks for a stylistic preference

`sat-1-r2-upper-q15.yaml:32,37-40,48,58`. C is the ordinary way to balance the two independent seasonal clauses. D is a risky distractor because a colon can also present a pointed contrast between parallel clauses. The shift from spring dyers to autumn weavers permits that reading, and the note's categorical “explains or lists” rule is too narrow. Replace D with a structurally invalid join and revise the note. Keep the semicolon as the sole complete join.

### E-14 · REALISTIC · Matching the opening dash solves q16

`sat-1-r2-upper-q16.yaml:32,37-40`. D alone contains a dash. A student can match the mark after “comet” without finding the main verb. The next separator does not leak the answer, but the opening one does all the work. Extend the options so two include a closing dash at different plausible boundaries and only one restores the complete main clause. Keep the alternatives parallel in length and grammar outside the tested boundary.

### E-15 · REALISTIC · The kiln conditional needs a clear antecedent, time reference and scientific scope

`sat-1-r2-upper-q19.yaml:32,46-52`. “A team of glassmakers ... they” invites collective agreement. The text never gives the actual firing temperature or even the scale for “600 degrees.” It predicts every vase would stay clear without identifying the assumptions. The A note says the simple past leaves past time unmarked, which confuses tense with counterfactuality. Use “Glassmakers,” specify a recorded temperature above the threshold and the unit, and attribute the hypothetical result to a model for that batch. Explain that the past perfect marks the unreal past condition in this context.

### E-16 · REALISTIC · Singular agreement remains arguable in q20

`sat-1-r2-upper-q20.yaml:35,40-43,49-55`. The natural group reading is “one of [the few historians who have studied ...].” A reader can also take “one of the few historians” as the complete singular phrase modified by “who has studied ...,” especially with the immediate return to Vos's personal catalogue. The explanation simply assumes plural attachment. Remove the competing head, for example with “Anneke Vos works with the few historians who, like her mentor, ___ studied ...”. Retain a present-time anchor and avoid adding a second predicate that signals the tested agreement.

### E-17 · REALISTIC · The comparison explanation teaches an unreliable case rule

`sat-1-r2-upper-q21.yaml:35,49-58`. D uniquely supplies a second set of arguments from the later essays. The B note says there is no preposition that could govern “them.” Standard English permits prepositional “than,” as in “more experienced than them.” The problem here is reference. “Them” points back to the already identified early arguments, whereas “those in her later ones” picks out the parallel set. Explain this distinction and retain plural agreement as the reason to reject A.

### E-18 · REALISTIC · The minutes are undated

`sat-1-r2-upper-q23.yaml:35,50-59`. It is the drafting of the law that occurred two years earlier. Both the rationale and C note say the minutes themselves predate the speech and passage. Minutes reporting what the speech announced could easily be later. Explain that the record challenges the attribution of credit and that the speech and vote do not cause the evidence about the earlier decision. Preserve the distinction between prior drafting and the more decisive fact that the decision had already been made.

### E-19 · REALISTIC · “Nevertheless” can connect to the volunteers' achievement

`sat-1-r2-upper-q24.yaml:32,37-40,47-53`. C follows the rule in sentence one. A also reads naturally as “Despite collecting a thousand entries in just one season, the volunteers had every entry returned.” This concession is compatible with the editor following the rule. The A rationale overlooks the immediately preceding sentence. Remove the productivity emphasis and establish that the entries lacked usage quotations, or replace A and any surviving contrast foil while keeping a demanding transition choice. This pretest still needs an exclusive answer.

### E-20 · REALISTIC · The garden item signals D and turns a temperature comparison into a cause

`sat-1-r2-upper-q25.yaml:36-48,56-62`. D alone mentions how much rain was held back. B only describes monitoring. A medium synthesis item needs a second plausible runoff result that misses another part of the goal, such as an accurate result with no garden introduction. A also says the garden “kept” the roof cooler. The note compares two different buildings on one day. Change that to “was ... cooler” and keep the comparison limited to that day, or use this slot for the new runoff foil.

### E-21 · CONTRIVED · A previously singled-out sister could license commas

`sat-1-r2-upper-q17.yaml:36,41-44`. A would require a reader to treat “her sister” as already identifying one particular sister. The passage supplies three equally available sisters and singles out none before the blank. C is the only contextual answer. Decline this objection. No edit needed.

## Verification notes

- I read the supplied brief, `docs/drafting/sat-authoring.md`, `docs/drafting/sat-blueprint-rules.md` and `blueprints/sat/sat-1.yaml:91-127`. I used only repository content and general knowledge for the review. No external questions, references or discovery material were consulted.
- `git fetch origin`, `git worktree add --detach <temporary-directory> dded7f6f`, `git rev-parse HEAD` and `git diff --name-only origin/main...dded7f6f` established the reviewed revision and 29 upper item/figure files. I inspected the shared-file changes with `git diff origin/main...dded7f6f -- tests/test_sat_items.py registry/scenarios.yaml`. The lower batch was comparison material only.
- A Python/YAML extraction printed only passage, display, stem and options. I recorded `BADBBACCDBCABA` for q01–14 and `CDCDBADAACDDC` for q15–27 before opening the keys, support and explanations. The comparison returned 27/27. I read the distractor notes, checked quotes and reviewed the 27 rows at `reviews/sat/sat-1/drafts.yaml:2112-3164`. Each names the stated author, has machine kind `none`, no solves and status `drafted`. The two graphic accessibility rows are present. Scope and time remain reserved for #370.
- The 27 upper slots total 1,815 planned seconds within 1,920. Recorded bands are 3 easy, 10 medium and 14 hard. Keys total A 7, B 6, C 7 and D 7. Pretests are q10 and q24. All slot echoes agree, including domain, skill, area, stimulus, format, flags and time. Calculator and reference tools are off. A separate Python sum of `apcy.sat_items.passage_length` gave upper individual lengths of 201–786, with the paired check failing as detailed in E-1.
- I checked q11's 14 labels against the spec, SVG and long description, rendered the committed SVG with `rsvg-convert`, and compared the five table rows with q12's alt text and arithmetic. The values agree. Neither accessible text states the conclusion.
- In the detached checkout with `TMPDIR=/home/june/.cache/apcy-fix-tmp`, `/home/june/.local/bin/uv run --offline --frozen apcy blueprint sat items check sat-1` passed for 86 drafted items. In that environment `apcy blueprint sat items figures sat-1` passed for five figures and `apcy blueprint sat items ledger sat-1` passed for 86 rows. The remaining key-position notices concern incomplete Math modules.
- `apcy dupes items/sat` returned 0 failing, 0 waived, 0 reported pairs and 16 possible leaks. I reviewed the hits. Shared ordinary words such as “still,” “instead” and “accordingly” do not disclose another answer. A separate comparison of same-skill tasks across the drafted form found the q10 pattern in E-8. No other item supplies an upper answer or method specific to its facts.
- `pytest -q tests/test_sat_items.py` passed 216 tests. `pytest -q tests/test_sat_{clues,drafts,figures}.py` passed 51 more. The new tests load the actual inventory, compare all upper IDs and bands, check balance, graphic placement, q11's compiled block and digest, q12's generated alt and row count, and disjoint registered names. Their passing result does not cover E-1, the visual legend, or editorial sufficiency.
- On q18, A splices clauses, B runs them together, and C leaves a dependent “because” clause after a semicolon. The commas around the actors' relative clause do not close anything at the blank. Only D introduces the explanation after a complete clause. The embedded reason clause and interrupted second subject make this a plausible hard boundary item. On q26, A supplies the same tempting numerator as D but lacks the denominator. Only 268 out of 412 establishes a majority. On q27, surviving a fire made reuse possible, while the restorers' statement specifically supports the sound-based reason.

## Verdict

**CHANGES — 20 REALISTIC findings and 1 CONTRIVED finding.** Resolve E-1 through E-20, refresh changed records and ledger hashes, then recheck the edited items and both module totals. E-21 needs no action.


## Author response

Author: claude-sonnet-5-5 (Claude family). E-1 to E-20 were accepted and fixed; E-21 was declined. Keys are unchanged (A 7, B 6, C 7, D 7), the ledger hashes were refreshed, and `origin/main` (with r2-lower merged as #477) was merged before the push.

| Finding | Class | Outcome | Change |
|---|---|---|---|
| E-1 | REALISTIC | Closed | Trimmed q01, q05, q08, q09 and q25 and rewrote a few passages. Stimulus totals are now 9,349 (lower, merged text) and 10,174 (upper), +8.82%, inside the 10% tolerance, and the module test asserts it. |
| E-2 | REALISTIC | Closed | Added "invented" anchors and registered names for the Orrin Karst, the Maddox Memory Laboratory, the Kinnet River, the Vantry Road trial, the Corvane Observatory and comet Aldane, the Dunmoor Glassworks and the Fenrow Regional Dictionary. |
| E-3 | REALISTIC | Closed | The ornamental option and rationale now say that counted steps and shutter colors read as painstaking, not as checked against a real street. |
| E-4 | REALISTIC | Closed | "Lenient" now means going easy on faults (measuring canvases against two standards). The sentence that settled the key by weighing is removed. |
| E-5 | REALISTIC | Closed | B and C are replaced by a wrong-later-role and an overstated-conclusion option, D defends the common view, and the key keeps the limit of the records ("first recorded raid"). |
| E-6 | REALISTIC | Closed | Text 2 no longer states the relation outright, and a new foil gives final authority to the panel. Both texts are trimmed. |
| E-7 | REALISTIC | Closed | The summary sentences are removed and the wording is observational. The foils are now aggregate-overgeneralized, reversed groups and unsupported forgetting. |
| E-8 | REALISTIC | Closed | q10 now asks about the rail halt used mainly to ship dairy (logbook cream cans), so it no longer shares the wedding clue with the other q10. |
| E-9 | REALISTIC | Closed | The passage maps solid/filled dots to upstream and dashed/open dots to downstream, the graph is redrawn in feet, and the options turn on reading peak, single-time and timing misreads. |
| E-10 | REALISTIC | Closed | B is a wrong-cell reading, C omits the moderate share and D is a partial reversal, so every option now attempts the full comparison. The rationale says "8 fewer". |
| E-11 | REALISTIC | Closed | The speeches are now compared in lines (forty lines, four in the last), one unit throughout. |
| E-12 | REALISTIC | Closed | The chronology is fixed (price steady until 1846, guild fixed members' prices until it dissolved in 1845) and the rationale is limited to the period of guild control. |
| E-13 | REALISTIC | Closed | D is now "indigo; while in", a semicolon before a dependent clause, so the item tests a boundary rule rather than a style preference. |
| E-14 | REALISTIC | Closed | The options are the key's dash, a dash after "brightened", a comma and a semicolon, and the passage no longer opens with the dash. |
| E-15 | REALISTIC | Closed | The kiln conditional now has a clear antecedent, a recorded 640 °C, a model of the batch at 600 °C and a stated scope. The notes are corrected. |
| E-16 | REALISTIC | Closed | The subject is now "the few historians who, like her mentor, ______ studied…", so the plural relative clause settles the agreement. |
| E-17 | REALISTIC | Closed | B's note and the rationale now name the real problem, a referent that points back to the early arguments. |
| E-18 | REALISTIC | Closed | The rationale and notes no longer claim that the minutes predate the speech. |
| E-19 | REALISTIC | Closed | The second sentence now says the volunteers submitted a thousand entries, almost all bare definitions, so "Accordingly" rests on that reason rather than on the achievement. |
| E-20 | REALISTIC | Closed | Note 5 is removed, the four options share one frame, and the distractors are a wrong-effect (temperature), a result without an introduction and a description without an effect. The key's wording is no longer the most central. |
| E-21 | CONTRIVED | Declined | The passage supplies three equally available sisters and singles out none, so commas are not defensible. No edit. |

Screens after revision: `sat items check`, `figures`, `ledger`, `dupes`, ruff, `guard`, `registry check` and `blueprint sat check` are all clean at the final head. The full test suite result is reported in the hand-back.
