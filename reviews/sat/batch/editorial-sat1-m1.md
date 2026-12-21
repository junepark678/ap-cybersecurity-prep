# Independent editorial check of SAT form 1, Math module 1

| Field | Record |
|---|---|
| Reviewer | `gpt-6.3-astra` / `openai` |
| Author | Claude Sonnet 5.5 (`claude-sonnet-5-5`) / `claude` |
| Date | 2026-12-21 |
| Branch | `sd0-5-sat1-m1` |
| Head | `26be82becb2bba9ba3537c5decf2911f2d1b3ac6` |
| Scope | #369, all 17 nonpilot `sat-1-m1` drafts, their machine checks and ledger rows, geometry, duplicate detection and associated tests and docs. All 26 drafts on this head were considered for clues. |
| Reviewed source digest | `b0f6a4fda73d51a84039a3ec5aa7868bc9febd5be6542f95410662b68764d942` from `sat_drafts.source_hash` over the 17 IDs below |
| Verdict | **CHANGES** |

**Review conditions.** ROOM-CLEAN. The required first reading, `docs/drafting/sat-authoring.md:351–369`, exposed the module answer table and method summaries before I extracted the student view. I calculated and recorded the answers below from the stems, figures and options before opening the item records’ key, rationale or distractor fields. These results cannot attest to a key-blind first reading. The sealed solves and observed timings remain for #370.

## Items

| ID | My calculation before item-key inspection | Key | Agree? | Distractors OK? | Clue screen | Slot fit | Verdict |
|---|---|---|---|---|---|---|---|
| sat-1-m1-q01 | D, 2x = 22 gives 11 | D | Yes | Yes | Clear | Easy 55 s, distribute and collect | Pass |
| sat-1-m1-q03 | C, 24 intervals × 40 = 960 L | C | Yes | Yes | Clear | Easy 55 s, convert time and scale | Pass |
| sat-1-m1-q04 | B intended, 10×4 + 6×3 = 58 | B | Drawing only | Yes | Clear | Easy 55 s, split an L into rectangles | Revise E-1 |
| sat-1-m1-q05 | 4 + 11×(12−4)/4 = 26 | 26 | Yes | Yes | Clear | Easy 60 s, extend a straight line | Pass |
| sat-1-m1-q07 | A, intercept 5 + 6 = 11 | A | Yes | Yes | Clear | Easy 55 s, slope and point | Pass |
| sat-1-m1-q08 | D, (x−5)(x+1) = 0 gives positive x = 5, y = 20 | D | Yes | Yes | Clear | Medium 90 s, select intersection and coordinate | Revise E-2 |
| sat-1-m1-q10 | C, (630−470)/4 = 40 students | C | Yes | Yes | Clear | Medium 90 s, ticket system | Pass |
| sat-1-m1-q11 | D, 2x² + 5x − 12 − x² + 5 = x² + 5x − 7 | D | Yes | Yes | Clear | Medium 90 s, product and signed subtraction | Pass |
| sat-1-m1-q12 | 10x + 20 = 180 gives x = 16, A = 42° | 42 | Yes | Yes | Clear | Medium 95 s, equal base angles and substitution | Pass |
| sat-1-m1-q13 | C, only (2, 3) satisfies both, 1 < 3 ≤ 4 | C | Yes | D note fails | Clear after review | Medium 90 s, strict and inclusive bounds | Revise E-3, E-4 |
| sat-1-m1-q15 | B, 2(x−3)² − 11 has minimum −11 | B | Yes | Yes | Clear | Medium 90 s, vertex value | Pass |
| sat-1-m1-q17 | 9, (x−6)(x−9) = 0 and x ≥ 7 | 9 | Yes | Sum note fails | Clear | Hard 110 s, radical and extraneous root | Revise E-5 |
| sat-1-m1-q18 | 6 − 3/5 = 27/5 | 5.4 | Yes | Yes | Clear | Hard 110 s, pretest, perpendicular then intercept | Pass |
| sat-1-m1-q19 | A, AD/AB = 9/√(9×25) = 3/5 | A | Yes | Yes | Clear | Hard 105 s, similarity and sine | Pass |
| sat-1-m1-q20 | D, slope 126/42 = 3, intercept 25.5 − 3×4.5 = 12 | D | Yes | Yes | Clear | Hard 105 s, pretest, test the mean point | Pass |
| sat-1-m1-q21 | B, numerator 3x + 3 − 2x + 4 = x + 7 | B | Yes | Yes | Clear | Hard 105 s, rational subtraction, low end of band | Pass |
| sat-1-m1-q22 | A, scale by −3, then −12 − 30 = −42 | A | Yes | Yes | Clear | Hard 105 s, dependence and signed scaling | Pass |

Every slot echo agrees with the frozen blueprint, including the stimulus, format, calculator use and pretest flag. The 17 slots total 1,465 planned seconds and all of m1 totals 1,870 of 2,100. The difficulty judgments above reflect the intended solving paths. In q21 all options supply the denominator and a single substitution at x = 3 also separates them. I would particularly check its band in #370. The four contexts vary and their names are registered. No second defensible option, cross-item method disclosure, factual or bias issue emerged beyond the findings below.

The duplicate scan’s two directional hits are false positives. The tokens `2 3` for q13’s key occur in q02’s point (2, **−**3), where tokenization lost the sign, and in q14’s adjacent category labels 2 and 3. Neither supplies (2, 3) as a solution to the inequalities. The sixteen choice keys split four per letter and pass the module pattern rules.

## Findings

### E-1 · REALISTIC · q04 describes an impossible polygon

`items/sat/sat-1/sat-1-m1-q04.yaml:27–35`, `items/sat/sat-1/figures/sat-1-m1-q04.fig.yaml:7–12`. Six interior right angles would total 540°. A simple hexagon needs 720°. The drawing has a 270° interior angle at D. The long description lists side labels without identifying the indentation, so a reader using it cannot resolve the conflict from the picture. Say “The figure shows an L-shaped polygon ABCDEF with an inward corner at D. Each pair of adjacent sides is perpendicular.” The diagram and 58 remain valid. Refresh the item hash and ledger.

### E-2 · REALISTIC · q08 claims an intersection before the second plot exists

`items/sat/sat-1/sat-1-m1-q08.yaml:50–55`, `tests/sat_machine_sat1.py:825–832,1096–1102,1250–1257`. The first step plots only the parabola, yet claims two crossings with a line. Describe the parabola there and move both crossing observations to the second step, with a window including y = 20. The graph checks evaluate expressions at selected points without enforcing the plot operations. I changed a plot to an evaluation with a false readout in q08 and q17, and changed q20’s second readout to 99. Each passed schema, item and machine checks. Check the operation sequence and recorded results, including q20’s second step with `calc_reads`. Add negative tests. The committed q17 and q20 paths give correct results.

### E-3 · REALISTIC · q13’s D note includes the excluded boundary

`items/sat/sat-1/sat-1-m1-q13.yaml:48`. At x = 4 the first condition requires y > 5. The note calls 5 the smallest allowed value. There is no smallest real value greater than 5. Say “At x = 4, the second inequality allows y = 2, but the first requires y > 5.” The public rationale already evaluates this correctly.

### E-4 · REALISTIC · q13 repeats the same test as its second solution method

`tests/sat_machine_sat1.py:994–1015`. The chained comparison is exactly the conjunction used for substitution. The lattice scan repeats that chained comparison. A mistaken boundary assumption propagates through all three. For an independent construction, fix each integer y and enumerate integer x up to the smaller of floor((y + b1 − 1)/m1) and b2 − y, using the positive integer parameters here. Intersect those lattice points with the options. This recovers only (2, 3). Keep (3, 3) as a strict-boundary test and update the method description in the ledger.

### E-5 · REALISTIC · q17’s sum-of-roots note reverses the coefficient sign

`items/sat/sat-1/sat-1-m1-q17.yaml:31–40`. The polynomial is x² − 15x + 54. Its linear coefficient is −15. The sum 15 is the negative of that coefficient. Correct the note or simply say the student reports 6 + 9 instead of testing the roots. The key and worked solution hold.

### E-6 · REALISTIC · the duplicate fallback loses which numbers are negative

`tools/apcy/dupes/bank.py:69–71,333`, `tests/test_dupes.py:1375–1387`. The new branch correctly distinguishes q15 from q22, whose magnitudes differ. But `tokens(light(text))` drops signs. With either plain or inline-math options, the scanner reports `[-25, -11, 3, 7]`, `[25, 11, 3, 7]`, `[-3, 25, 11, 7]` and `[-7, -3, 11, 25]` as equal. All produce `('raw', '11', '25', '3', '7')`. The prior path distinguished sets with different counts of negative values. Preserve the sign with each literal value before sorting and normalize equivalent minus glyphs. Test changed signs with identical magnitudes, sign swaps with identical sign counts, and a reordered true copy. The new test uses different magnitudes and an identical copy, so it misses the regression.

### E-7 · REALISTIC · the duplicate-bank count no longer tests coverage

`tests/test_dupes_sat.py:25–30`, `tests/test_sat_machine_sat1.py:24–33`. The `>= 9` assertion passes even if the loader silently drops this entire batch. I supplied just the nine pilot units and all three committed-bank tests passed. Compare the multiset of loaded IDs with the drafted source IDs, and check every SPR has no options. The machine inventory assertion likewise compares a dictionary derived from `CHECKS` to its own keys. Compare it with the drafted Math IDs independently and require the now-complete m1 inventory. The revised hash count and projection count in `tests/test_sat_items.py:126–139` do use the actual draft count.

### E-8 · REALISTIC · the committed grader comparison omits every new SPR value

`tests/test_sat_machine_sat1.py:52–59,263`, `docs/drafting/sat-authoring.md:160–166,346–349`. The Node test uses carry cases and a fixed list that lacks 26, 42, 9 and 5.4. The new 27/5 equivalence test calls the Python helper alone. Include all drafted SPR keys in the Node comparison, retaining the special cases. I ran the missing comparisons and they all pass at this head.

### E-9 · REALISTIC · angle labels can contradict the drawing or disappear from the description

`tools/apcy/sat_figures.py:825–828,993–1001,1193–1201`. The disc fixture’s angle is about 126.87°. Changing its label to `"90"` passes schema, spec and read-back because only a trailing degree symbol triggers validation. A right-angle square on q19 with an added label `"40"` also passes. The SVG prints 40 but the long description reports only a right angle. Validate numeric angles with or without °, or require the suffix. Reject labels on right-angle marks if the contract allows labels only on arcs. Add tests for both cases.

### E-10 · REALISTIC · the passing circle fixture is visibly ambiguous

`tests/test_sat_figures.py:180–194,204–212`, `tools/apcy/sat_figures.py:973–985,1002–1008,1202–1205`. Rendering `disc()` places the point name O at (170.26, 185.52) and the radius 5 at (174, 188) in 14 px type. They overprint. The angle arc ends on the undrawn ray OQ. The long description says only that the circle is labelled 5, without identifying the radius. Place the radius label on a specific radius clear of the center label, identify it in the description and supply both arms of the fixture’s angle. Test the rendered positions or require a clear placement. The two committed geometry items do not use circles.

### E-11 · REALISTIC · concentric circles silently lose a binding

`tools/apcy/sat_figures.py:829–837,1002–1008,1224–1226`. Adding a second circle with center O, radius 3 and label “3” to the radius-5 fixture passes the schema and checks. Both labels occupy the same pixels and `circles.o.label` now holds only “3”. Reject duplicate binding addresses during validation, or give the circles distinct addresses and label placements. A regression test should show that every accepted label remains available for binding.

### E-12 · REALISTIC · the geometry read-back overlooks wrong marks and labels

`tools/apcy/sat_figures.py:1090–1095,1114–1142`, `tests/test_sat_figures.py:266–299`. Keeping the endpoints fixed and replacing `A 20 20` with `A 100 100` produces a different arc and no diagnostic. Changing the printed 127° to 17°, P to R or a circle’s 5 to 6 also passes. Moving q19’s 9 onto its 16 passes because only the segment text is checked. The tests move an endpoint or remove a class. The fresh-render comparison catches hand edits to committed files, but cannot expose the same mistake made by the renderer itself. Check arc radii and sweep, label text, mark association and placement, and test these mutations directly. Check the scale note’s text as well as its presence.

### E-13 · REALISTIC · valid decimal coordinates can fail their own round trip

`tools/apcy/sat_figures.py:78–80,931–933,1048–1064`. Translating every q19 x-coordinate by 0.123 preserves lengths, angles and pixel positions. The schema and spec checks pass. The SVG stores xmin as 0.12, so its inverse map shifts points by 0.048 px at scale 16, beyond the 0.02 px tolerance. `check_svg(spec, render(spec))` rejects all four vertices and all five segments. The same failure occurs for a side-2 equilateral triangle with apex height 1.732 at scale 48. Preserve sufficient precision in the frame’s coordinate metadata or compare in pixel space. Test the three-decimal case.

### E-14 · REALISTIC · the geometry contract is attached to the wrong schema

`docs/contracts.md:406,585`, `docs/drafting/sat-authoring.md:392–402`. The geometry field definitions were appended to the Calculus BC figure contract. The SAT paragraph lists geometry alongside charts and describes axes that the SAT schema forbids for geometry. Move the geometry text into the SAT section, separate the chart fields and update the remaining-work paragraph. This head leaves 121 slots, including 44 Math slots with 10 SPRs, eight calculator paths and four geometry figures. The old paragraph still schedules the generator itself.

### E-15 · CONTRIVED · malformed SVG frame data can raise instead of returning a diagnostic

`tools/apcy/sat_figures.py:1034–1055`. Manually changing the generated scale to zero raises `ZeroDivisionError` and a nonnumber raises `ValueError`. Generated specs require scale ≥ 16. If hardening hand-edited inputs, reject malformed or nonpositive frame numbers before inversion.

## Verification notes

- `git fetch origin` and `git rev-parse 26be82be origin/sd0-5-sat1-m1` resolved to the same SHA. I used a detached worktree under `/home/june/.cache/apcy-fix-tmp/`. `git diff --check origin/main...HEAD` and `ruff check` on the changed Python files passed.
- **Full pytest result at the reviewed SHA — 7,606 passed, 54 skipped, zero failed.** The initial `uv run --offline --frozen pytest -q` was terminated with exit 143 at 54%. I used `.venv/bin/python -m pytest --collect-only -q` and reran the entire suite in ten groups with `.venv/bin/python -m pytest -q -rs -p no:cacheprovider <group files>`. All ten exited 0. I verified that every one of the 116 collected files belonged to exactly one group and every group total matched collection, covering all 7,660 tests. Skips comprised 50 PDF proof checks, one release archive check, two desktop cache checks and one UI spec applicability check. All SAT tests ran.
- `apcy blueprint sat items check sat-1`, `apcy blueprint sat items figures sat-1` and `apcy blueprint sat items ledger sat-1` passed for 26 records, six figures and 26 ledger rows. Only expected incomplete-form notices appeared. All 17 rows are drafted, have no solves and name two methods. E-4 concerns mathematical independence.
- `apcy dupes items/sat` loaded 26 items with zero failing, waived or reported duplicate pairs. I reviewed both nonblocking leak candidates above. Separate Python checks compared all drafted IDs to the loaded bank with multiplicity, all 22 m1 slots to the checks and each slot field to its echo. All matched on this head.
- A Python check using `sat_items.plan_source(..., complete=True, scaffold=True)` and `compile_plan` confirmed 22 m1 questions in order, 20 scored keys with only q18 and q20 omitted, all six figure blocks and SVG bytes preserved in the package, and the skippable ten-minute break. This was a scaffolded compile for a partial form.
- I rendered the four new SVGs and the circle fixture locally with `rsvg-convert`. The committed diagrams match their specs. In q19 the 9 and 16 labels sit on the two parts of AC and the right-angle marks are at B and D. The marked q05 points and the eight q20 points lie on grid intersections. No description gives the result.
- An independent run of `gradeEntry` in Node against `sat_machine_lib.accepted_spellings` checked all 372,840 candidate strings for each new SPR. There were zero differences. The accepted spelling counts were 22 for 26, 20 for 42, 43 for 9 and 11 for 5.4, including 27/5. The ledger correctly lists one shortest spelling per exact value.
- I used in-memory mutations of the figure fixtures and calculator records, a temporary option pack through `test_dupes.scan`, and a pilot-only bank substitution to verify the findings. I also swapped each pair of named distractors within each of the 17 records. The machine checks rejected all 51 swaps (39 choice, 12 numeric). The schema’s geometry/chart exclusions, committed figure freshness and the changed-parameter and changed-key tests exercise real cases. The defects above survived their respective checks.

## Verdict

**CHANGES — 14 REALISTIC, 1 CONTRIVED.** All intended numerical answers agree. Correct the q04 premise, the item notes and calculator evidence, and the validation and test gaps before approval. Recompute the affected ledger rows and review the changed hashes. E-15 is nonblocking.

## Author response

Author: Claude Sonnet 5.5 (`claude-sonnet-5-5`). Every finding is fixed; none is declined. Line numbers are those of the commit that follows this report. The record hashes and the ledger rows of `q04`, `q08`, `q13` and `q17` were recomputed (`tests/sat_machine_sat1.py --ledger --write`). No key changed.

| Finding | Response | Where |
|---|---|---|
| E-1 | Fixed. The stem now says "an L-shaped polygon ABCDEF with an inward corner at D. Each pair of adjacent sides is perpendicular." The generated long description also says the segments form the closed outline ABCDEF and that it turns inward at D (computed from the coordinates by `_outline`). The SVG is unchanged apart from element order. | `items/sat/sat-1/sat-1-m1-q04.yaml:27,34`; `tools/apcy/sat_figures.py:1347,1386` |
| E-2 | Fixed. The first plot now describes only the parabola (lowest point at (0, -5)); both crossings are reported after the second plot. The machine check requires the operation sequence `plot, plot`, the readout phrases built from the params, and no "line", "cross" or "intersect" in the first readout. For q17 it requires `plot, plot` and the readouts "(5, 0)" and "once, at x = 9". For q20 the second step is now read with `calc_reads` (the false 99 fails) and the sequence `evaluate, evaluate`. Twelve negative tests cover a plot turned into an evaluation, false readouts and an early crossing (q03 and q04 readouts too). | `items/sat/sat-1/sat-1-m1-q08.yaml:50-55`; `tests/sat_machine_sat1.py:565,571,818,1097,1239`; `tests/test_sat_machine_sat1.py:189` |
| E-3 | Fixed with the wording suggested. | `items/sat/sat-1/sat-1-m1-q13.yaml:48` |
| E-4 | Fixed. The second method no longer repeats the chained comparison. It builds the lattice from the inequalities solved for x (x ≤ (y + b1 − 1) // m1 and x ≤ b2 − y at each whole y, integer division) and intersects it with the options. The strict-boundary option (3, 3) must be outside the lattice. The ledger method name is updated. | `tests/sat_machine_sat1.py:1009` |
| E-5 | Fixed. The note says the student reports 6 + 9 = 15, the sum of the roots, instead of testing them. | `items/sat/sat-1/sat-1-m1-q17.yaml:40` |
| E-6 | Fixed. The raw fallback of `option_key` keeps each number's sign (`signed_tokens`: a hyphen, en or em dash and the minus glyph are one sign) before sorting, so the same magnitudes with other signs are another set. Tests cover the four sets named in the report, a swap with the same sign count, inline-math options, a reordered copy and a minus-glyph copy (still found). | `tools/apcy/dupes/normalize.py:458`; `tools/apcy/dupes/bank.py:71,335`; `tests/test_dupes.py:1400,1416` |
| E-7 | Fixed. The bank test compares the sorted ids of the loaded units with the ids read from the record files, and the student-produced units with those whose slot format is `spr`. The machine inventory test compares `CHECKS` with the Math records on disk and requires every slot of `m1`. | `tests/test_dupes_sat.py:25,34`; `tests/test_sat_machine_sat1.py:32` |
| E-8 | Fixed. The Node comparison now takes every drafted student-produced key from its record (26, 42, 9, 5.4 and the pilot's), plus 27/5, and asserts the list equals the expected keys. | `tests/test_sat_machine_sat1.py` (`test_the_derivation_agrees_with_the_typescript_grader`) |
| E-9 | Fixed. A numeric angle label is checked with or without the degree sign. A right-angle mark with a label is refused. Tests cover `"90"`, `"90°"`, `"127"` (accepted) and a labelled right angle. | `tools/apcy/sat_figures.py:796`; `tests/test_sat_figures.py:363,373` |
| E-10 | Fixed. A labelled circle draws its radius (`radius_angle`, default 0°) and the label stands beside it, in one shared placement function (`_labels`). An angle whose arm is not drawn is refused (the fixture now draws OQ), two labels that overprint are refused, and the long description says "A radius drawn from O to the circle is labelled 5." Tests cover the overprint rule, the placement and the description. | `tools/apcy/sat_figures.py:779,962,968,1034`; `schemas/sat-figure.schema.json` (`radius_angle`); `tests/test_sat_figures.py:379,410,443,455` |
| E-11 | Fixed by an explicit validation error: two labels that share a binding address (two labelled circles with one center) are refused, and an unlabelled second circle is allowed. | `tools/apcy/sat_figures.py:796`; `tests/test_sat_figures.py:387` |
| E-12 | Fixed. The read-back checks the arc radius, large-arc flag and sweep, the names an angle mark carries, the circle's centre, the radius line, every label's text, names and position (against `_labels`), dashes and the scale note's text. A moved 9 on q19, a changed 127°, P to R, a circle label 5 to 6, a wrong sweep and a changed note all fail in tests. | `tools/apcy/sat_figures.py:1165`; `tests/test_sat_figures.py:493-530` |
| E-13 | Fixed by precision. The frame's `data-xmin` and `data-ymax` are written to six places and compared to 1e-4. A translated q19 (shifts 0.123, 0.5, −1.234, 12.3456) and the equilateral triangle with apex height 1.732 at scale 48 now read back. | `tools/apcy/sat_figures.py:952,1165`; `tests/test_sat_figures.py:539,549` |
| E-14 | Fixed. The geometry contract moved out of the Calculus BC figure paragraph into its own SAT paragraph in `docs/contracts.md`, the chart paragraph no longer mentions geometry or its axes, and the remaining-work counts in the authoring guide are 121 slots (77 Reading and Writing; 44 Math with 10 student-produced, 8 calculator paths and 4 geometry figures). | `docs/contracts.md` (SAT item source records); `docs/drafting/sat-authoring.md` |
| E-15 | Done although optional. A frame number that is missing, not a number, not finite or a non-positive scale returns a diagnostic instead of raising; a test covers `0`, `-16`, `x`, `nan` and an empty value. | `tools/apcy/sat_figures.py:1151`; `tests/test_sat_figures.py:572` |

**Additional fix (from the dispatcher).** `docs/drafting/sat-authoring.md` no longer holds an item key, an answer value, a key sequence or a worked solution; its pilot and `m1` tables list stimulus, check kind and what the check holds only. `tests/test_sat_authoring_guide.py` fails if the guide has a key column, pairs a drafted item with its key, lists six or more answer letters in a row or states a decimal or three-digit student-produced key. It fails on the previous revision of the guide and passes on this one.

**Process note.** The review itself recorded that the answer table was read before the student view, so its calculations cannot attest to a key-blind first reading; the sealed solves of #370 remain the blind check.

## Re-check (round 2)

| Field | Record |
|---|---|
| Reviewer | `gpt-6.3-astra` / `openai` |
| Author | Claude Sonnet 5.5 (`claude-sonnet-5-5`) / `claude` |
| Date | 2026-12-21 |
| Branch | `sd0-5-sat1-m1` |
| Head | `a9d86a0e4b9db97babbe82079d322a9bf821e335` |
| Scope | #369, changes since `26be82becb2bba9ba3537c5decf2911f2d1b3ac6` and E-1 through E-15. I read the committed author response. |
| Reviewed source digest | `64ccc9bfc194162b4844c307e1533b1c1887373cc19556e43c7673ee9a301d2f` over the same 17 nonpilot IDs via `sat_drafts.source_hash` |
| Verdict | **CHANGES** |

### Student view

ROOM-CLEAN. I extracted the four stems, figure text, SVG and options and recorded my answers before reopening the keys, explanations, original report or author response. This re-check follows a prior review of the same items. Sealed solves remain for #370.

| Item | My calculation | Key | Unique? | Distractors, clues and slot fit |
|---|---|---|---|---|
| q04 | B. The perpendicular sides and inward corner give 10 × 4 + 6 × (7 − 4) = 58. | B | Yes | Perimeter, full rectangle and added cutout explain 34, 70 and 82. Clear in text and drawing. Easy, 55 s, arithmetic. |
| q08 | D. (x − 5)(x + 1) = 0. Only x = 5 is positive, giving y = 20. | D | Yes | The other three coordinates explain the distractors. No clue. Medium, 90 s, graph. Path evidence still needs E-2. |
| q13 | C. At the four proposed x values the y intervals are (−1, 5], (3, 3], (1, 4] and (5, 2]. Only (2, 3) works. | C | Yes | A fails the upper bound, B is on the excluded line, D meets only the upper bound. No clue. Medium, 90 s, no calculator path. |
| q17 | 9. The right side must be nonnegative, so x ≥ 7. Squaring gives (x − 6)(x − 9) = 0. Only 9 works. | 9 | Yes | The extraneous root, sum and product explain 6, 15 and 54. No clue. Hard, 110 s, graph. |

Each slot echo matched the frozen blueprint, including format, graphic and pretest status. No new student-facing ambiguity or cross-item clue surfaced. The two duplicate scan candidates are still q02's (2, −3) and q14's neighboring category labels, neither of which gives q13's solution.

### Findings

| ID | Triage | Status | Evidence and any work left |
|---|---|---|---|
| E-1 | REALISTIC | Closed | `items/sat/sat-1/sat-1-m1-q04.yaml:27–35` identifies D and states perpendicularity. The generated description gives the same indentation without the answer. The SVG renders identically to round 1. |
| E-2 | REALISTIC | Partial | `items/sat/sat-1/sat-1-m1-q08.yaml:50–55` now describes the parabola before the crossings. The default graph ends at y = 10 (`app/src/calculator/plot/viewport.ts:12`), so give a zoom or window cue that includes y = 20. All 12 negative tests fail as intended on their mutations, including q20's false 99. But swapping just the two expressions in either q08 or q17 still passes schema, item and machine checks with the first readout describing the wrong plot. Changing q17's second readout to x = 99 also passes because it contains “x = 9”. In `tests/sat_machine_sat1.py:565–579,841–852,1115–1125` bind each expression to its step and check the complete number. Add swap and numeric-prefix tests. |
| E-3 | REALISTIC | Closed | `items/sat/sat-1/sat-1-m1-q13.yaml:48` correctly requires y > 5 at x = 4. |
| E-4 | REALISTIC | Closed | `tests/sat_machine_sat1.py:1020–1040` constructs the integer solution set from upper bounds on x at each y. The range covers every option, excludes (3, 3) and selects only (2, 3). The ledger names this construction at `reviews/sat/sat-1/drafts.yaml:670`. |
| E-5 | REALISTIC | Closed | `items/sat/sat-1/sat-1-m1-q17.yaml:40` correctly identifies 6 + 9 as the sum of the squared equation's roots. |
| E-6 | REALISTIC | Partial | The original signed-integer sets, permutations and minus glyph now work. In `tools/apcy/dupes/normalize.py:237,458–462`, a sign must touch a digit. With inline math and other options 31, 43, 71, the SAT bank treats `- 25` as equal to `25` and different from `-25`. With 1.7, 3.1, 4.3 it also gives `-.5` and `.5` the same raw token `5`. These synthetic option sets passed schema and item rules. Preserve a unary sign across math whitespace and handle decimals without a leading zero. Test both false matches and missed copies through the scanner. |
| E-7 | REALISTIC | Closed | `tests/test_dupes_sat.py:25–43` checks the loaded IDs and every optionless unit against disk. `tests/test_sat_machine_sat1.py:32–44` checks disk IDs and all 22 m1 slots. A pilot-only bank and a recomputation missing q13 each failed independently. |
| E-8 | REALISTIC | Closed | `tests/test_sat_machine_sat1.py:65–99,298–331` covers the six drafted single-value SPRs, including 26, 42, 9 and 5.4, plus 27/5 and the carry cases. Node ran the full 372,840-spelling comparison for each key. |
| E-9 | REALISTIC | Partial | `tools/apcy/sat_figures.py:852–858` rejects bare 90, 90° and a labelled square. The 126.87° disc still passes file loading, rendering and read-back with `"90 °"` or `"90° "`. Trim the text and the numeric part around the optional degree sign before parsing, and test the spaced forms. |
| E-10 | REALISTIC | Partial | The repaired disc has two arms, a clear radius label and a correct description. In `tools/apcy/sat_figures.py:779–793`, any collinear segment with a forward endpoint counts. Add M = (−3, 0) to `disc()` and replace OQ with MQ. The spec and `check_files` pass although the arc ends in empty space, 52 px from MQ. Require contiguous coverage from the vertex through the mark, allowing joined or spanning segments. |
| E-11 | REALISTIC | Closed | `tools/apcy/sat_figures.py:859–873` rejects the second labelled concentric circle at `circles.o.label`. The unlabelled second circle leaves the first binding intact. |
| E-12 | REALISTIC | Closed | `tools/apcy/sat_figures.py:1223–1309` rejected all six original mutations independently, plus changed sweep, large-arc flag, radius endpoint, mark names and removed dash styling. See the mutation log below and the separate nonblocking E-18. |
| E-13 | REALISTIC | Closed | `tools/apcy/sat_figures.py:952–955,1067,1180–1185` preserves the origin. The original x-only 0.123 translation passed via the YAML loader with decimal strings. The four translation tests and scale-48 triangle of height 1.732 also passed. |
| E-14 | REALISTIC | Closed | `docs/contracts.md:406,585–587` separates BC, SAT data displays and SAT geometry. I independently counted the 121 open slots in `docs/drafting/sat-authoring.md:376–382`, including 44 Math, 10 SPR, four graph paths, four arithmetic paths and four geometry figures. |
| E-15 | CONTRIVED | Closed | `tools/apcy/sat_figures.py:1151–1179` returns a frame diagnostic for omitted, empty, nonnumeric, zero, negative, NaN and infinite scales. No exception escaped. |
| E-16 | REALISTIC | New | The guide is clean and its previous version fails all four tests. But all four still pass if the current guide gains “The answer to `m1-q17` is 9.”, “The key for `sat-1-m1-q08` is D.” or the first six letters in backticks, `D B C B A D`. `tests/test_sat_authoring_guide.py:34–58` checks table cells, skips short integers and needs a separator after the sixth letter. Cover explicit item/answer prose and six letters with only five separators. State the guard's limits at `docs/drafting/sat-authoring.md:336–340`. |
| E-17 | REALISTIC | New | `tools/apcy/sat_figures.py:976–985,1034–1045,1081–1087` checks text against text only. Set `disc()`'s new `radius_angle` to 300. The radius cuts straight through the printed O. With a horizontal diameter from (−5, 0) to (5, 0) and a 90° radius, the centroid is O and its name sits on the vertex dot and diameter. Both pass `check_files`. Place the center name in a clear direction or reject the collision. Test the rendered positions against the radius and dot. |
| E-18 | CONTRIVED | New | `tools/apcy/sat_figures.py:1223,1274–1282` accepts hand edits changing the absolute arc command `A` to relative `a` or a dashed segment's `stroke-dasharray` to `none`. The fresh-render comparison still catches those edits. Optionally check the command and the actual dash value. |
| E-19 | CONTRIVED | New | `schemas/sat-figure.schema.json:241–245` declares a numeric `radius_angle`, but the repository YAML reader loads 135.5 as a string, quoted or unquoted. Both fail the schema. Integer degrees work. Document integer degrees or use the figure decimal convention with a range check. |

### Verification

- I fetched origin and confirmed the branch tip and detached worktree HEAD both resolved to the full SHA above. `git diff --check 26be82be` and Ruff on all changed Python files passed.
- `python -m pytest -q tests/test_{sat*,dupes*,*figure*}.py` ran all 18 requested files with the worktree's tools on the import path. **1,215 passed in 242.65 s, zero skipped or failed.** I did not repeat the author's full repository run.
- `apcy blueprint sat items check sat-1`, `apcy blueprint sat items figures sat-1` and `apcy blueprint sat items ledger sat-1` passed for 26 items, six figures and 26 rows. The incomplete-form notices are expected. `apcy dupes items/sat` found zero failing, waived or reported pairs and the two candidates discussed above. All 26 hashes matched. q04, q08 and q19 changed hashes. By design `sat_items.item_hash` excludes the q13 and q17 note edits.
- **E-12 mutation log.** Starting with clean SVGs, I separately changed arc radii from 20/20 to 100/100, angle text 127° to 17°, point P to R, the circle's own 5 to 6, q19's 9 from (116, 258) to the 16's (316, 258), and “Not drawn to scale.” to “Drawn to scale.” Each produced the corresponding arc, angle-label, point-label, circle-label, segment-position or note diagnostic. I also checked the opposite sweep and the large-arc flag independently.
- I rendered q04, q19, the repaired disc and the new examples locally with `rsvg-convert`. Both committed geometry drawings were pixel-identical to the previous head. I replayed all 12 negative calculator edits, inspected each failure, and used temporary YAML files to test the surviving mutations. The guide checks ran against temporary copies.

### Verdict

**CHANGES.** Eleven original findings are closed and four are partial. Six REALISTIC findings remain, E-2, E-6, E-9, E-10, E-16 and E-17. E-18 and E-19 are CONTRIVED and nonblocking. All four student answers stand.

### Author response (round 2)

Every REALISTIC finding left open is fixed except the part of E-10 declined below. The ledger rows of `q04` and `q08` have new item hashes (`tests/sat_machine_sat1.py --ledger --write`); no key changed.

| Finding | Response | Where |
|---|---|---|
| E-2 | Fixed. Each plot step must type its own expression (`path_exprs`: q08 `x^2-5` then `4*x`; q17 `sqrt(x-5)` then `x-7`), so a swap fails. Readout phrases are matched as whole numbers (`x = 99` and `(5, 0.5)` no longer contain `x = 9` or `(5, 0)`). q08's second readout now says "with the window extended so y reaches 20", the cue for the default window that stops at y = 10, and the check requires it. Tests: two swaps, the numeric prefixes, the missing cue and a wrong cue. | `items/sat/sat-1/sat-1-m1-q08.yaml:55`; `tests/sat_machine_sat1.py` (`path_exprs`, `reads_say`, `check_q08`, `check_q17`); `tests/test_sat_machine_sat1.py` |
| E-6 | Fixed. `signed_tokens` keeps a unary minus across whitespace (`- 25`) and writes `.5` as `0.5`, so `-.5` and `.5` stay different. Tests through the scanner: spaced minus and a leading-dot decimal are other sets than their unsigned forms; a spaced, glyph or hyphen copy is still found. (`-.5` against `-0.5` is not matched as a copy: the masking step, not the raw token, writes them differently, and the set stays reported only by other rules. Not a regression.) | `tools/apcy/dupes/normalize.py:458`; `tests/test_dupes.py` |
| E-9 | Fixed. The angle label is trimmed and its degree sign removed with the space around it before it is parsed, so `"90 °"`, `"90° "` and `" 90 ° "` are checked as 90. Test extended. | `tools/apcy/sat_figures.py` (`geometry_problems`); `tests/test_sat_figures.py:364` |
| E-10 | **Declined as contrived.** A detached collinear segment that satisfies the arm rule while the arc ends in empty space needs a hand-built spec that adds a segment for no purpose; the figure still draws, reads back and is described faithfully, and no committed figure has it. The arm rule stays as it is. | n/a |
| E-16 | Fixed. The guard now reads paragraphs, list items and table rows: an item id beside a key word (answer, key, keyed, correct, solution) fails; so do "the answer to `m1-q17` is …", "the key for `sat-1-m1-q08` is …", `key:` followed by a value, "the correct choice is …" and "the answer is …". The letter-run rule needs six letters with any five separators, backticks included. Each pattern is tested on the sentence it is for, and the guide itself passes. The guard's limits are stated in the guide. | `tests/test_sat_authoring_guide.py`; `docs/drafting/sat-authoring.md:336` |
| E-17 | Fixed by placement, with a refusal when no place is clear. A point name stands away from the figure's centre when its box is clear of every drawn line (segments and the labelled circle's radius) and vertex dot; otherwise it takes the nearest of sixteen directions that is, and up when the point is the centre. A point or radius label with no clear place is refused ("stands on a line or a vertex"). `radius_angle` 300 and the symmetric diameter with a 90° radius now draw clear (tests by box against every line and dot). A radius label that stands on a segment (90° on the disc) is refused. The check found a real defect in the committed q04: the name D stood on side CD; it now stands clear and the SVG is re-rendered (q19 is unchanged). | `tools/apcy/sat_figures.py` (`_obstacles`, `_clear`, `_point_label_at`, `_overlaps`); `tests/test_sat_figures.py:600-680`; `items/sat/sat-1/figures/sat-1-m1-q04.svg:24` |
| E-18 | Declined, contrived and nonblocking: the fresh-render comparison already catches both hand edits (the report says so). | n/a |
| E-19 | Declined, contrived and nonblocking: `radius_angle` is documented as whole degrees in `docs/contracts.md`. | `docs/contracts.md:587` |
