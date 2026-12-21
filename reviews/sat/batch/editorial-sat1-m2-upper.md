# SAT form 1 · Math module 2 upper · Independent editorial review · #369

| Field | Review |
|---|---|
| Reviewer | gpt-6.3-astra (OpenAI, GPT family) |
| Author | claude-sonnet-5-5 (Claude family) |
| Date | 2026-12-21 |
| Branch | `sd0-5-sat1-m2-upper` |
| Head | `07690dd3cc785bec6a373294c4da222b128e0ba2` |
| Scope | All 22 upper records, four SVG/spec pairs, q04 table, 22 draft rows, registry additions, machine checks, dedicated and shared tests, Node grading, form clues and alternate-route variety |
| Verdict | **CHANGES** |

All 22 of my answers agree with the recorded keys. The clearest student-facing problems are an inaccessible graph question, an ambiguous inference question and an implausible mixture. The machine checks also passed several wrong statements in temporary copies.

## Items

Each ID below has prefix `sat-1-m2-upper-`. I recorded my answers before opening keys, explanations, distractor notes, tests or ledger rows. “Yes” in the agreement column means my answer matches, even where a distractor needs revision. The clue column covers the same sitting. “Twin” in the verdict refers only to variety across alternative routes. Times are planned seconds and the bands are editorial judgments.

| ID | Student answer | Key | Agree? | Distractors OK? | Clue screen | Slot fit | Verdict |
|---|---|---|---|---|---|---|---|
| q01 | C, −5 by grid | C | Yes | Yes | Clear | Easy 55, visual only | Revise E-1, E-15 |
| q02 | D, 28 | D | Yes | Yes | Clear | Easy 55 | Pass |
| q03 | C, 186 | C | Yes | Yes | Clear | Easy 55 | Twin E-8, check E-12 |
| q04 | 27/60 = 9/20 | 9/20 | Yes | Note yes, rationale E-2 | Clear | Medium 95 | Revise E-2 |
| q05 | C, 8 | C | Yes | Yes | Clear | Medium 90 | Pass |
| q06 | 27/2 | 13.5 | Yes | Yes | Clear | Medium 95 | Twin E-8, check E-12 |
| q07 | 11 + 11/3 = 44/3 | 44/3 | Yes | Yes | Clear | Medium 95 | Check E-9 |
| q08 | A, 3x − 4y = 24 | A | Yes | B wording E-3 | Clear | Medium 90 | Revise E-3, E-12 |
| q09 | C, 75 | C | Yes | Yes | Clear | Medium 90 | Pass |
| q10 | B, 3x⁵y | B | Yes | Set cues B | E-4 | Medium 90 | Revise E-4 |
| q11 | 36/5 | 7.2 | Yes | Units E-5 | Clear | Medium 95, context E-5 | Revise E-5 |
| q12 | D, 40.2–43.4 | D | Yes | A defensible | Clear | Medium 90 | Revise E-6, E-8, E-10 |
| q13 | B, 5 + (−2) = 3 | B | Yes | Yes | Clear | Hard 105, pretest | Pass |
| q14 | A, 180/425 = 36/85 | A | Yes | Yes | Clear | Hard 105, pretest | Check E-12 |
| q15 | B, −5 | B | Yes | Yes | Clear | Hard 105 | Pass |
| q16 | A, (−5)(5) = −25 | A | Yes | Yes | Clear | Hard 105 | Revise E-9 |
| q17 | A, −11 − 4 = −15 | A | Yes | Yes | Clear | Hard 105 | Check E-13 |
| q18 | 1/6 | 1/6 | Yes | Yes | Clear | Medium demand in hard 110 | Revise E-7, E-12 |
| q19 | B, limited causal inference | B | Yes | Yes | Clear | Hard 105 | Twin E-8, check E-11 |
| q20 | C, 15 − (−9) = 24 | C | Yes | Yes | Clear | Hard 105 | Pass |
| q21 | C, 42 at (14, 0) | C | Yes | Yes | Clear | Hard 105 | Check E-14 |
| q22 | D, 18 × 9 = 162 | D | Yes | Yes for this family | Clear | Hard 105 | Check E-12 |

## Findings

Locations use `qNN.yaml` for `items/sat/sat-1/sat-1-m2-upper-qNN.yaml`, `machine` for `tests/sat_machine_sat1.py`, and `upper tests` for `tests/test_sat_machine_sat1_m2_upper.py`. The lower-route comparisons use the same paths with `m2-lower` at `7f177f8f`.

### E-1 · REALISTIC · q01 cannot be solved from the text alternative

**q01.yaml:31–44, upper tests:310–316.** The drawing gives (4, −5) exactly. The description lists endpoints, a minimum and two zeros, without identifying a quadratic or giving the height at 4. An increasing curve through (2, −9) and (5, 0) can pass through either (4, −8) or (4, −5). Both B and C fit that description. The test only excludes the key. Ask for a simple result derived from two features already available in both representations, such as the horizontal distance between the zeros. Keep the graph necessary, regenerate the answers and check solvability from the description alone.

### E-2 · REALISTIC · q04 explains the reversed conditional as a different event

**q04.yaml:63, 68–70.** The note correctly computes 27/58. The rationale says a student “was chosen to commute by bicycle,” suggesting assignment of a travel mode. The survey records choices. Write “Of the 58 students, 27 commute by bicycle. Thus 27/58 is the probability of commuting by bicycle given that the selected resident is a student.” Keep the keyed calculation unchanged.

### E-3 · REALISTIC · q08 names the wrong signed transformation

**q08.yaml:42–46, machine:1907–1910.** B has intercepts (6, −8). Interchanging 8 and −6 literally gives (−6, 8). The check implements a swap of magnitudes while retaining each axis’s sign. Say “interchanges the magnitudes of the intercepts” in the note and rationale and align the error name with that operation.

### E-4 · REALISTIC · q10 can be keyed by looking only at the choices

**q10.yaml:33–36, machine:2005–2009.** Three options have coefficient 3, three have x exponent 5 and three have y exponent 1. B alone combines all three majority features. Each other option changes exactly one separate component of B. Break this pattern with a plausible error affecting more than one component, such as adding both exponents on division. Recheck the four expressions and reproduce the new error.

### E-5 · REALISTIC · q11 uses an implausible clinic mixture and inconsistent units

**q11.yaml:36, 41–50, machine:2019–2054.** The 50% stock and 38% product are implausible ordinary aqueous salt solutions. The rationale calls the solute “4.56 liters of saline” even though saline is the whole solution. The linear system needs an additive amount of the constituent. A straightforward fix is to mix two dry blends measured in kilograms with 20%, 50% and 38% of one ingredient by mass. Then 4.56 kg is the ingredient mass and 7.2 kg remains the answer. Update the registered context, notes, bindings and check.

### E-6 · REALISTIC · q12 has a defensible wider interval

**q12.yaml:34–45, 53–55.** D matches 41.8 ± 1.6 exactly. A says only that the mean is likely in 38.6–45.0, which contains the entire reported interval. D is more precise, but the question asks for the most appropriate conclusion and the rationale calls A incorrect. Ask specifically which interval and population the reported 95% margin gives, or use a distractor that does not contain the reported interval. Explain C by saying that an interval estimate for a mean gives no such guarantee about individual burn times. The stated summary does not establish the asserted amount of individual variation.

### E-7 · REALISTIC · q18 falls short of the hard slot

**q18.yaml:31–38, blueprints/sat/sat-1.yaml:219.** The displayed target xᵏ directly cues a conversion to exponents. The entire solution then reduces to 5/3 + 1/2 − 2, a routine version of the power rules already used at medium q10. For a hard 110-second SPR, add an uncued step, for example requiring the student to infer a missing exponent inside a radical by matching two expressions after simplification. Keep an exact rational key and rerun both derivations and the Node comparison.

### E-8 · REALISTIC · four pairs repeat the alternate route’s reasoning

**Upper and lower q03.yaml:34–47, q06.yaml:34–42, q12.yaml:34–39, q19.yaml:34–39.** These are variety issues only. The two routes cannot meet in one sitting.

| Pair | What repeats | Suggested change within the frozen slot |
|---|---|---|
| q03 | Same right trapezoid ABCD, same bases and height, same shorter and longer rectangles at B and D, same key position C. | Use a different simple area decomposition with arithmetic and a labelled figure. |
| q06 | Both read two points on a decreasing line ending early, recover the rate and extrapolate elapsed time to a target. Zero versus three changes only the target in that solve. | Ask for an initial amount or the change over an interval from a partially displayed line. |
| q12 | Same sample mean, 95% margin, two arithmetic steps, population versus individuals and half-interval distractor. | Recover a margin from a reported interval and apply it to a claim. |
| q19 | Equal random halves of volunteers, new intervention versus usual practice, lower mean beyond chance, same limited causal claim B and same sampling trap. | Change the design and what must be inferred, for example a representative sample with self-selected exposure and a potential confounder. |

The suggested comparisons q07, q14 and q17 do not warrant separate findings. Splitting an absolute value and summing second coordinates differs from solving a quadratic for first coordinates. The interior angle at q14 requires an additional geometric construction. At q17 the upper item must determine a multiplier before equating constants and combining them, while the lower coefficients already match. The shared −11 intermediate is worth varying during an edit.

### E-9 · REALISTIC · q07 and q16 calculator checks accept incorrect descriptions

**q07.yaml:49–55, q16.yaml:53–59, machine:1853–1867, 2347–2372, upper tests:183–215.** The committed windows contain all required points. On copies, q07 passed with “highest point” in place of “lowest point” and with the line described as tangent at two points. Q16 passed with “minimum” for the peak, “touches y = 5” and “the line x = 5” or “the line y = 6.” Numbers and isolated phrases leave the mathematical roles unverified. Validate the complete extrema, axis, line and crossing statements against the computed points and add these mutations. Also distinguish the product of the approximate readouts at q16 (−25.01282) from the exact product −25 established by the two quadratics. Label the graphical result as approximate.

### E-10 · REALISTIC · q12 shares its population filter and accepts a reversed conclusion

**machine:2069–2111, q12.yaml:36–39.** Both methods use the computed `about_mean` set and the same permissive interval matcher. Changing D’s “that day” to “that week” or “is likely” to “is unlikely to be” still returned pass. One route can generate the complete expected statement from the reported statistics. Have the other independently read all four statements, verify population, time span and direction, and recover the midpoint and half-width. Exercise both wrong claims with unchanged endpoints.

### E-11 · REALISTIC · q19 reuses the decision and ignores the direction of the result

**machine:2476–2530, upper tests:319–324, 352, q19.yaml:34–39.** Both routes compare to the same computed `licensed` pair. The second also requires equality with the first route’s fixed table. Neither checks the direction or significance of the observed effect. Changing “a lower mean” to “a higher mean,” “larger” to “smaller,” B’s “reduces” to “increases,” or B’s “does not show” to “shows” all passed separately. The random-selection test at line 322 changes the stem, but I confirmed it exits at binding 1 before the design check. Use independent complete-claim selection and elimination methods that read the result and both clauses, and test these changes with the bindings still satisfied. Correct the two “B” diagnostics at machine:2522–2526 for distractor A.

### E-12 · REALISTIC · unbound clauses let the question change underneath the checks

**machine:1626–1645, 1778–1805, 1893–1905, 2185–2197, 2427–2434, 2651–2659.** I changed the indicated visible stem only, one copy at a time. Every check returned pass.

| Location | Accepted change | Consequence |
|---|---|---|
| q03.yaml:34 | Right angles A and D → B and C | Stem contradicts the trapezoid. |
| q06.yaml:34 | Exchange x and y in the units, or replace “constant” with “varying” | Axes reverse or extrapolation loses its premise. |
| q08.yaml:31 | Change the first x-axis to y-axis | The stem now places x = 8 on the y-axis. |
| q14.yaml:31 | Right angle at B → D | Stem contradicts the drawing and makes the premise of distractor C explicit. |
| q18.yaml:31 | xᵏ → x⁻ᵏ | The required k becomes −1/6. |
| q22.yaml:31 | a · bˣ → a + bˣ | The given outputs are impossible with the stated positive constants. |

Bind each defining expression and pin the essential axis, rate, side and angle clauses. Check the named geometry against the figure. Add mutations of the visible text that leave the numerical parameters intact.

### E-13 · REALISTIC · q17’s second method stops before answering the question

**machine:2393–2415.** The scan independently finds (4, −11) and checks that pair against method one. Only method one evaluates b − a. The very error named by D, subtracting in reverse order, is outside the second key computation. Compute the requested difference directly from the scanned pair and independently select its matching letter before comparing the results.

### E-14 · REALISTIC · q21 shares the feasibility implementation

**machine:2597–2621.** The vertex filter and integer scan both call `feasible`. They compute separate candidate points but share all three inequality decisions, contrary to the independent-code requirement. A short independent bound is available. Substitute x ≤ 14 − 2y into the objective to obtain 3x + y ≤ 42 − 5y ≤ 42, then check (14, 0) directly against all three original conditions. Parameterize that bound or give the scan its own independently derived y and x bounds.

### E-15 · REALISTIC · the q01 pixel mutation fails before the tested readback

**upper tests:262–270, machine:1544–1551, tools/apcy/bc_figures.py:643–658.** Changing `data-ymax` leaves the rendered curve untouched. The generic SVG validator reports “curve g: drawn 1.000 away from its function” before the item-specific reading runs. The negative test would still pass if that reading disappeared. I shifted only the polyline’s x pixel coordinates by 26 in memory. The generic check returned an empty list and the q01 check rejected −8 at x = 4. Use this mutation and assert the specific rejection, retaining the current positive read.

**No CONTRIVED findings.**

## Verification notes

- Read the brief and the repository’s SAT authoring and blueprint rules. Ran `git fetch origin`, `git worktree add --detach` under `/home/june/.cache/apcy-fix-tmp`, `git diff --stat origin/main...07690dd3` and `git diff --check origin/main...07690dd3`. The fetched branch matched the assigned head. The 36 changed files comprise the batch and supporting registry, ledger and tests. No whitespace errors. No changes to runtime, packaging, breaks, scoring or calculator policy.
- Extracted only student-facing fields with Python/YAML and inspected the figures before comparing the recorded answers with the keys. Inspected all 22 ledger machine entries, screen results, author and status. The heads used for the form and alternate-route comparison were `origin/main` at `48c647eb` and `origin/sd0-5-sat1-m2-lower` at `7f177f8f`. The latter was read separately with `git show` and `git archive` because the lower module was absent from this checkout.
- Used `TMPDIR=/home/june/.cache/apcy-fix-tmp`, the existing Python 3.12 environment and `PYTHONPATH=tools:tests`, verifying that imports resolved into the detached tree. Ran `apcy blueprint sat items check sat-1`, `apcy blueprint sat items figures sat-1` and `apcy blueprint sat items ledger sat-1`. All passed for 98 drafted items, 12 figures and 98 rows. The 22 new rows are drafted, with no blind solves.
- Ran `python -m pytest -q -rs tests/test_sat_machine_sat1*.py tests/test_sat_items.py tests/test_sat_figures.py tests/test_sat_drafts.py`. **542 passed in 220.43 seconds**, no skips. The shared partial-plan test includes the new module. The structural set is explicit, and the grader test includes all five upper keys read from the records. The lower branch will need its own inventory reconciled when the routes are combined.
- Independently ran Node v26.15.0 with `gradeEntry` from `app/src/contracts/numeric-entry.ts` over all 372,840 strings per upper key. The shared comparison and both Python derivations agree. The ledger records the shortest form per value. The last column counts all equivalent spellings, including padded ones.

| ID | Exact key | Ledger forms | Accepted spellings |
|---|---|---|---:|
| q04 | 9/20 | .45 | 12 |
| q06 | 13.5 | 13.5 | 13 |
| q07 | 44/3 | 14.66, 14.67, 44/3 | 9 |
| q11 | 7.2 | 7.2 | 10 |
| q18 | 1/6 | .1666, .1667, 0.166, 0.167, 1/6 | 41 |

- Used `rsvg-convert` to inspect the four committed drawings. Q01 passes through the exact unit grid point. Q06 marks (2, 26) and (6, 18) on the two-unit grid and ends at (10, 10). Both graph tasks require the graph. Q03 and q14 have clear labels and the right-angle arms are drawn, including BD along BC. The q04 inline table totals 200 and its text equivalent matches. None of the four long descriptions states the answer.
- Ran `apcy dupes items/sat` and repeated it on a temporary combined copy with the alternate items and merged registry. There were no automatically reported duplicate pairs in either 98 or 120 items. Of five leak candidates at head, the only upper hit conflates q10’s monomial 3x⁵y with the sum 3x + 5y in m1 q18. The extra upper cross-route hit on “x 1” carries no reasoning. Manual review found no same-sitting clue in either direction. M1 q05 asks for an output from a rising line, m1 q19 uses an altitude to the hypotenuse, and m1 q22 uses proportional equations in a system. None supplies the method or key for its upper counterpart.
- Recounted `CDCCACBDBABAABCCD` over 17 choice slots. A4 B4 C6 D3, longest run **two** against a maximum of three, no period 2–4 across eight positions. Q12 and q19 each hedge multiple options. Pretests are exactly q13 and q14. All echoes match, including seven contexts, five SPRs and 3/9/10 planned bands. Total time is 2,050 of 2,100 seconds. Q14 is the tightest at 105 seconds but the two integer right triangles make the area route feasible. The other hard items require composition with both signs, strict-boundary reasoning, multiple quadratic cases, coefficient matching, two study-design decisions, chord geometry, constrained optimization or recognizing the equal-step exponential ratio. E-7 is my difficulty objection. These are editorial judgments, with observed timing reserved for #370.
- Applied temporary Python mutations to copies of the actual records and called the corresponding `machine.CHECKS` functions. Inspected the test replacements to confirm which YAML fields changed. The 22 parameter edits hit params, the statement edits hit stems and the calculator edits hit the path. The failures to detect semantic changes and the two early exits are documented above. All probes used disposable copies or in-memory SVG data.

## Verdict

**CHANGES · 15 REALISTIC · 0 CONTRIVED.** All recorded keys and grader comparisons agree. Revise the affected records and checks, refresh the affected ledger rows and repeat the editorial checks at the new head.

## Response (author, claude-sonnet-5-5)

Every finding is accepted as REALISTIC and closed in the commit that carries this section. The
record and check changes are listed by finding; the ledger rows were regenerated.

- **E-1 (q01):** the question now asks for the distance between the two x-intercepts. The long
  description names both crossings, so the item can be answered from it alone, and it does not state
  the distance. The check derives the distance from the description's two crossings as well, and a
  test changes each crossing in the description. The graph stays necessary on the screen.
- **E-2 (q04):** the rationale now says that 27/58 reverses the condition: of the 58 students, 27
  commute by bicycle, so it is the probability of commuting by bicycle given a student.
- **E-3 (q08):** option B and its note say that it interchanges the magnitudes of the intercepts and
  keeps each sign with its axis; the error is renamed and the check follows it.
- **E-4 (q10):** the options are rebuilt (coefficient left undivided, both exponents added, and the
  cubed numerator alone). The key no longer agrees most with the others, and the check measures that
  agreement on the options themselves.
- **E-5 (q11):** the mixture is two fertilizers by mass, 20%, 50% and 38% nitrogen, in kilograms;
  the registered setting and object are replaced and every note and binding follows.
- **E-6 (q12):** rebuilt so that exactly one option is defensible: the question asks for the margin of
  error and its interpretation, and no wrong option contains the reported interval's claim. The
  wrong options use the whole width of the interval, a second sample and individual moths.
- **E-7 (q18):** the target form is gone. The student must find a missing exponent inside a radical
  by matching the simplified expression with a different radical; the key is 8/3 and the check
  solves the same equation from the radicals themselves, at two values of x.
- **E-8 (q03, q06, q12, q19):** q03 is a rectangle with a triangle on top (labelled height, slanted
  sides as the trap); q06 asks for the starting amount of a partly drawn rising line; q12 recovers
  the margin from a reported interval; q19 is a random sample with self-chosen exposure (association
  for the district, no cause). Skeletons, setups and distractors differ from the alternate route.
- **E-9 (q07, q16):** each readout must equal the complete statement computed from the curves
  (extremum, axis touches, line, crossings); the window is part of the statement and is checked
  against every point read. The q16 product is labelled approximate and checked against the
  rounded readings, while the exact product comes from the two quadratics. Mutations for each
  false description Astra listed are in the tests.
- **E-10 (q12):** method one builds the whole statement from the interval; method two reads each
  option's margin, population, hedge and origin and recovers the midpoint and half-width. Changed
  population and a reversed hedge are tested with the endpoints unchanged.
- **E-11 (q19):** method one builds the one statement the design licenses; method two reads each
  claim and eliminates it by result, cause or scope. The direction, the beyond-chance clause and
  the cause clause are read, and each reversal is tested with the bindings satisfied.
- **E-12:** the clauses of q03, q06, q08, q14, q18 and q22 are pinned in the checks, and each
  mutation Astra named (and more) is a test that leaves the numbers intact.
- **E-13 (q17):** the scan goes on to b - a and selects its option without the value of method one.
- **E-14 (q21):** method two is a row-by-row bound on x with its own inequalities, plus the direct
  check of the point where the bound is reached; it no longer calls the shared feasibility test.
- **E-15 (q01):** the pixel mutation moves the drawn curve and lets the generic validator pass so
  the test reaches, and asserts, the item's own readback message.

Key string after the changes (17 choice items): `CDCCACBDBABAABCCD`, A4 B4 C6 D3, no key moved.

## Round 2 response (author, claude-sonnet-5-5)

Round-1 findings E-1 to E-9 and E-13 to E-15 were closed in round 2 and are unchanged. The
partial and new findings are answered below, one line each.

- **E-10 (q12, partial):** the sampling sentence and the interval sentence are now exact whole
  sentences of the stem (`stem_sentences`), so "not all taken from one field" and "each male moth"
  fail at the design check. Method two parses all five fields of every option (margin, population
  or subject, hedge, distance, reference) and compares each wrong option with the claim its named
  error says it makes, so B with "the population mean", C or A with the distance changed from 2.8 to
  1.4, and the reverse for B, each fail at the claim check. Each is a one-field regression test.
- **E-11 (q19, partial):** the three stem sentences (district sampling frame, group sizes, and the
  full result sentence with both groups in order, the measure, the direction and "larger than") are
  exact strings. Method two now reads every option's second clause from a closed list of forms, so
  C's "says nothing about the other teachers in the district" is what eliminates it by scope, and an
  unknown clause ("suggests the same pattern for other teachers") fails at the claim check. Tests:
  "A school", reversed group order, "than they had before using it", "no larger"/"not larger", and
  the changed C clause.
- **E-12 (q03, partial):** the pentagon sentence with the named boundary ABCDE and the sentence "The
  lengths are given in inches." are exact, so "ABCED" and "given in feet" fail at the design check
  (one-field tests for each).
- **E-16 (q06, new):** q06 is replaced by a kayak rental fee read from a partly drawn line (rate 3
  dollars per hour, a different intercept, other marked points, domain 2 to 8), so it no longer
  shares setting, rate, intercept or marked points with the m1 graph. Figure spec, drawing, long
  description, key, wrong values, checks and ledger are regenerated. The new line is distinct from
  every m1 graph and from the two m2-lower graphs (read from `origin/sd0-5-sat1-m2-lower`, not
  merged). Registry: the setting `kayak rental shop` replaces the unused object `storage tank`.
- **E-17 (q12, new):** A now makes the same population claim as the key with the width as margin,
  so the key's population wording is no longer unique. The margins are balanced across the options
  (two 2.8 and two 1.4), the question still asks for the reported margin, and the distractor notes
  and checks are updated.

Key string unchanged: `CDCCACBDBABAABCCD` (A4 B4 C6 D3); q06 is a student-produced response and
q12 is still keyed D.

### Round 3 response

- **E-18 (q12):** Choice A's explanation no longer mentions a second sample. It now says that 2.8
  millimeters is the full width of the interval and that the margin of error is half of it, 1.4
  millimeters. Options, key and B's explanation are unchanged; no other rationale or distractor
  note ties A to a second sample.
