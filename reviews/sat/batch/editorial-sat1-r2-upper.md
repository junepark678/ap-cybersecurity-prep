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

## Re-check (round 2)

| Field | Detail |
|---|---|
| Reviewer | gpt-6.3-astra, GPT family (OpenAI) |
| Author | claude-sonnet-5-5, Claude family |
| Date | 2026-12-21 (Asia/Seoul) |
| Branch | `sd0-4-sat1-r2-upper` |
| Reviewed head | `f3112b518dbe1453ed2a7382536eed9758d8fc12` |
| Baseline | `dded7f6f64f3ac6848d193c0e8c990dca0427954` |
| Scope | #368, 23 revised student views, two explanation-only edits, associated registry and ledger changes, R8 test and prior findings. Lower module used for comparison. |
| Verdict | **CHANGES** — 15 closed, 5 partial and 2 new REALISTIC findings. One unchanged CONTRIVED finding, declined. Seven active blockers. |

### Student pass

I recorded the letters below from the student fields before reading the prior report, response, keys or teaching notes. I included q02 and q03 so I could check their revised explanations against a fresh reading. The record agrees on 24 of 25, including 22 of 23 changed student views. I recorded D for q27. On review D gives the fire and choir schedule without a motive. C alone uses the restorers' report about the sound. I accept C and retain my original entry below. The two unchanged records are q17 and q22. Bands and seconds are the reservations in the blueprint.

| ID | Before key | Key | Agree? | Distractors OK? | Clue screen | Slot fit and task | Verdict |
|---|---|---|---|---|---|---|---|
| q01 | B | B | Yes | Yes | Clear | E 45, distrust and late uptake | Pass |
| q02 | A | A | Yes | Yes | Clear | M 55, impression of precision despite reconstruction | Pass |
| q03 | D | D | Yes | Yes | Clear | H 65, distinguish fairness from indulgence | Pass |
| q04 | B | B | Yes | Yes | Clear | H 65, first impression versus size adjustment | Pass |
| q05 | B | B | Yes | Yes | Clear | M 70, realization versus another detail | Pass |
| q06 | A | A | Yes | Weak endings | A alone stays generic | H 80 weakened by option form | E-5 |
| q07 | C | C | Yes | Yes | Two panel choices | M 95, advice versus final authority, key goes further | E-22 |
| q08 | C | C | Yes | Yes | Clear | M 70, distinguish sentiment from demand | Pass |
| q09 | D | D | Yes | A explanation | No repeated conclusion | H 80, subgroup comparison needs a clear baseline | E-7 |
| q10 | B | B | Yes | Yes | Clear | E 70, repeated cream shipments | Pass |
| q11 | C | C | Yes | A conflicts with B | B supplies C's peak | M 90 weakened by shared readings | E-9 |
| q12 | A | A | Yes | B loses only half | C supplies A's endpoint | H 100, table still optional | E-10 |
| q13 | B | B | Yes | Yes | Clear | M 80, opposite changes in role size | Pass |
| q14 | A | A | Yes | Yes | Clear | H 90, bound inference by period of control | Pass |
| q15 | C | C | Yes | Yes | Clear | E 35, independent seasonal clauses | Pass |
| q16 | D | D | Yes | Yes | Two dash positions | M 45, keep the main verb outside the interruption | Pass |
| q18 | D | D | Yes | Yes | Clear | H 55, locate explanation across embedded clauses | Pass |
| q19 | B | B | Yes | Yes | Clear | M 45, unreal past firing | Pass |
| q20 | A | A | Yes | Yes | Clear | H 55, plural antecedent across singular interruption | Pass |
| q21 | D | D | Yes | Yes | Clear | H 55, select a second parallel set | Pass |
| q23 | A | A | Yes | Yes | Clear | H 60, distinguish chronology from causation | Pass |
| q24 | C | C | Yes | A still has a reading | Almost all versus every one | H 60, consequence needs matching scope | E-19 |
| q25 | D | D | Yes | Yes | Two runoff results | M 75, introduction and effect, unsupported roof detail | E-23 |
| q26 | D | D | Yes | Yes | Clear | H 85, 268 requires a denominator of 412 | Pass |
| q27 | D | C | No | Yes | Clear | H 85, surviving a fire versus preserving the sound | Pass on review |

### Findings and disposition

Locations use `items/sat/sat-1/` and the prefix `sat-1-r2-upper-` unless indicated. Closed rows retain their original classification.

| ID | Tag | Status | Location and evidence |
|---|---|---|---|
| E-1 | REALISTIC | Closed | `tests/test_sat_items.py:184–188`. The test uses both complete modules, the smaller denominator and the repository tolerance. My sums give 825 over 9,349, or 8.82%. |
| E-2 | REALISTIC | Closed | q04, q09, q11, q12, q16, q19 and q24.yaml:23–37 and `registry/scenarios.yaml:94–97`. All seven identify invented settings or projects. The eight names, including both Corvane Observatory and Aldane, appear in the records and registry. |
| E-3 | REALISTIC | Closed | q02.yaml:48–60. Counted steps and shutter colors explain the impression of careful recall. The notes make no claim of independent verification. |
| E-4 | REALISTIC | Closed | q03.yaml:48–54. A now means going easy on faults. The essay identifies shortcomings against the painter's and patrons' aims. |
| E-5 | REALISTIC | Partial | q06.yaml:35,40–43,51–60. The explanation keeps “recorded” and treats the account as proposed. B now gets the sequence right. But A alone describes the structure without mentioning any subject matter. B, C and D all end by dismissing a role (“no part,” “no purpose,” “mattered little”). The hard item rewards picking the sole neutral outline. Give A a specific ending about initial gate control and later defense, and let a foil affirm both purposes but assign them to the wrong stages. |
| E-6 | REALISTIC | Closed | q07.yaml:38–49,57–63. A and C now share the participation goal and panel. A gives the panel authority expressly reserved for the artist. E-22 concerns the revised support for C. |
| E-7 | REALISTIC | Partial | q09.yaml:35,40–43,51–60. The duplicated conclusion and causal key are gone, and C's note handles forgotten versus unrecalled pairs. But “At the end of the session” now follows the eight-hour sleep interval. D requires confidence measured at the end of learning. Also “nearly equal” becomes “equal,” “equally well” and “differed only” in the explanations. Put the confidence marking before sleep and either specify equal rates or describe the clear advantage as concentrated among the unsure pairs throughout. |
| E-8 | REALISTIC | Closed | q10.yaml:37–46,52–64. A recurring shipment documented by a stationmaster replaces the wedding clue. The logbook supports the dairy claim more directly than the building, delay or opening-day details. |
| E-9 | REALISTIC | Partial | q11.yaml:35,42–48,55–67. The passage correctly decodes the marks. A and C both say lower and later, but B gives 10 feet downstream at hour 6. That exceeds A's supposed maximum of 9 and supplies C's exact peak. D also echoes C's two-hour lag. C alone reports both sets of coordinates. Give A a comparable pair of peaks, move B to an unrelated nonpeak reading and avoid confirming the disputed time or height in D. |
| E-10 | REALISTIC | Partial | q12.yaml:35,56–59,66–78. B now compares all three shares, but a reduction falling from 8 to 4 loses exactly half. Only A loses “most” even with the table hidden. C independently repeats A's 12 and 2 at 30%. Give B a plausible wrong reading that also loses more than half, such as 11 cracks and 3 fewer. Move C to a comparison that discloses neither disputed value. The units and C's error label are fixed. |
| E-11 | REALISTIC | Closed | q13.yaml:35,51. The longest speech falls from forty lines to four lines. |
| E-12 | REALISTIC | Closed | q14.yaml:37,53–65. The explanation separates dissolution in 1845 from the price drop in 1846 and limits A to the period of control. |
| E-13 | REALISTIC | Closed | q15.yaml:32,37–40,46–58. D leaves a dependent “while” clause after the semicolon. C uniquely joins the two complete clauses. |
| E-14 | REALISTIC | Closed | q16.yaml:37,42–45,51–63. A and D both close a dash. A traps “brightened” inside the interruption, leaving “sharply in March” without its verb. |
| E-15 | REALISTIC | Closed | q19.yaml:35,49–61. Plural glassmakers, a recorded 640 °C and a batch model for a firing below 600 °C establish the unreal past condition and limit the prediction. |
| E-16 | REALISTIC | Closed | q20.yaml:35,40–43,49–61. “Who” refers to historians. The mentor is inside a comparison, and the present context supplies no past reference point for “had.” |
| E-17 | REALISTIC | Closed | q21.yaml:35,49–58. The explanation allows “than them” elsewhere and identifies the need for a distinct set of later arguments here. |
| E-18 | REALISTIC | Closed | q23.yaml:35,50–59. The drafting and prior decision undercut the claimed influence. The explanation leaves the date of the minutes open. |
| E-19 | REALISTIC | Partial | q24.yaml:35,40–43,50–56. Removing the single-season achievement makes C stronger. But “almost all bare definitions” leaves exceptions, and the editor returns “every one.” A reader can take “Nevertheless” to emphasize the blanket return despite those exceptions. Establish that none included a usage quotation, or restrict the returns to the deficient entries. Align the rationale with that scope. |
| E-20 | REALISTIC | Closed | q25.yaml:36–47,55–67. B gives the runoff result without introducing the garden. A confines the temperature comparison to one day and drops the causal verb. E-23 concerns the replacement key text. |
| E-21 | CONTRIVED | Unchanged | q17.yaml:36,41–44. Decline stands. No newly singled-out sister licenses the alternative reading. |
| E-22 | REALISTIC | New | q07.yaml:41,48,57. C says a panel gives residents a stake **better** than voting. The muralist objects that votes favor familiar images. She could prefer the panel for artistic variety while granting that a vote gives residents more ownership. The rationale establishes a shared aim and a preferred method only. Revise C to say she shares the aim but favors residents advising the artist over a binding vote, or add evidence comparing the sense of ownership. |
| E-23 | REALISTIC | New | q25.yaml:36,38,47,55. The approximate planted area becomes the exact size of the entire roof, and D credits the academy with building the garden. Note 1 identifies only the site and planted area. The rationale repeats the roof-size inference. Use “During one large storm, the rooftop garden planted on about 400 square meters of flat roof at Pinecrest Academy held back about 60 percent of the rain that fell on the roof.” Describe the area planted in the rationale. |

### Verification

- Followed ROOM-CLEAN. Ran `git fetch origin`, verified the requested branch tip, and used a detached worktree under `/home/june/.cache/apcy-fix-tmp/`. Checked the upper changes against `dded7f6f` and isolated the batch against merged main `825a19a6`. Both scoped `git diff --check` runs passed. The scratchpad original matched the committed report prefix byte for byte.
- A Python/YAML comparison isolated the student fields before the key check. Against all 27 blueprint slots and draft rows, slot echoes matched, the 25 revised rows changed only in item hash, and all keys stayed fixed. A 7, B 6, C 7, D 7, longest run 2. Pretests q10 and q24, tools off, 3 easy, 10 medium, 14 hard, 1,815 of 1,920 planned seconds. Editorial estimates only. No observed times or sealed solves.
- Independently summed `apcy.sat_items.passage_length` over each set of 27 YAML records. Lower 9,349 (207–639), upper 10,174 (189–571), difference 825, or 8.82447% of lower. R8 allows 10%, leaving 109 code points of upper headroom if lower stays fixed.
- Rendered q11 with `rsvg-convert` at 478 × 460. The spec and SVG have identical Git blobs at the two heads. They already used feet. The new passage identifies solid/filled upstream and dashed/open downstream despite the gray-square legend. Labels and accessible readings agree on 12 feet at hour 4 and 10 feet at hour 6. The q12 table and alternative text agree on all five rows. Neither description gives the conclusion.
- With the detached tree's `tools` and `tests` first on `PYTHONPATH`, `apcy blueprint sat items check sat-1`, `ledger sat-1` and `figures sat-1` passed for 86 items, 86 rows and 5 figures. `apcy dupes items/sat` found 0 failing, waived or reported pairs. All 15 leak candidates are ordinary shared words. No cross-item answer disclosure found.
- `python -m pytest -p no:cacheprovider -q tests/test_sat_{items,clues,drafts,figures}.py tests/test_dupes_sat.py` passed 271 tests. The tracked worktree was clean.

### Verdict

**CHANGES.** Address E-5, E-7, E-9, E-10, E-19, E-22 and E-23, refresh affected hashes and recheck the edits and R8 totals. All seven can be addressed while retaining the keyed letters.

## Author response (round 2)

Author: claude-sonnet-5-5 (Claude family). All seven findings were accepted and fixed, and the q27 student-view point was checked. Keys are unchanged (A 7, B 6, C 7, D 7), the ledger hashes were refreshed, and the stimulus totals still satisfy R8 (upper 10,182 against lower 9,349, +8.91%).

| Finding | Class | Outcome | Change |
|---|---|---|---|
| E-5 | REALISTIC | Closed | q06's four options now end with parallel, specific accounts. A keeps the gates-then-defense account, B reverses the two stages, C says the walls never served for defense, and D defends the common view. None is a bare dismissal, and the key is no longer the only option with a subject. |
| E-7 | REALISTIC | Closed | q09 now has the volunteers mark their confident pairs right after learning, before the sleep or waking interval, so the timing is fixed. The options say "clear advantage came from", and the explanations say "nearly equal" wherever that is what the text reports. |
| E-9 | REALISTIC | Closed | q11's A now reports a full wrong peak pair (9 feet after 8 hours), B is an early non-peak reading, and D gives only the heights of the peaks without a time, so no option supplies C's peak or lag. Every option now needs the graph to check. |
| E-10 | REALISTIC | Closed | q12's B now reads 11 and 3 fewer (more than half the benefit lost) and C is now a 10 percent comparison that never mentions the 30 percent figure, so neither confirms A's endpoint. |
| E-19 | REALISTIC | Closed | q24 now says that none of the thousand entries had a quotation of the word in use, so the editor's return of every one follows directly from the rule. "Nevertheless" has no concession to mark. The rationale is aligned. |
| E-22 | REALISTIC | Closed | q07's key is hedged to what the texts support: Ekwueme shares the aim of a stake and favors an advising panel over a binding vote. It no longer claims that a panel creates a greater stake. |
| E-23 | REALISTIC | Closed | q25's key uses only the notes: the garden planted on about 400 square meters of flat roof held back about 60 percent of the rain on the roof in one large storm. The builder and the exact roof size are gone, and the rationale describes the area planted. |
| q27 | Student view | Tightened | Astra's fresh D was withdrawn on review, and C is the only defensible option. D now states what the restorers did and when the choir meets, with no reason at all, so no reading of it explains why the bellows were kept. The key letter is unchanged. |
