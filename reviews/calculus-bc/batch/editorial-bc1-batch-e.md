# Independent editorial check: Calculus BC form 1, batch E (15 exact-check items)

| | |
|---|---|
| Protocol | `bc-checks/1`, independent editorial check (not the sealed blind solve of #357) |
| Reviewer | `claude-fable-5-2`, family `claude` |
| Author | `gpt-6-2-sol`, family `openai` |
| Pull request | #463, branch `bcd0-4-bc1-batch-e`, head `4fd7b75cf93d4dfeb263beb3fb41f3a846df9abf` |
| Date | 2026-12-21 |
| Verdict | **CHANGES**: 11 of 15 items pass; one blocker (E-1), three small fixes (E-2, E-3) |

## Method

Each item was worked from the student view only (stem, options, figure, calculator status) and the
answer written down before the key, the worked solution, the methods and the distractor notes were
opened. The sources were the repository at the head above and general calculus; no outside material
was opened. `docs/drafting/calculus-bc-authoring.md` and `calculus-bc-blueprint-rules.md` were read first.

Run at the head, in a temporary checkout that was removed afterwards:

- `apcy blueprint bc items check bc-1`: ok (23 items), which covers the slot echo, the option-relation
  rule, natural-numeric order and the ADR 0005 preflight;
- `apcy blueprint bc items figures bc-1`: ok;
- `apcy blueprint bc items plan bc-1` then `apcy compile-plan`: exit 0, so every formula passes the
  ADR 0005 checker.

Every distractor value was recomputed by hand from its named error. All 15 reproduce.

## Items

| id | my answer before reading the key | key | agree? | distractors ok? | clue screen | slot fit | verdict |
|---|---|---|---|---|---|---|---|
| a-q02 | A, 0.80 (derivative form: 24/10 over 3) | A | yes | yes | clear | fits | revise (E-3) |
| a-q03 | B, 126 | B | yes | yes | clear | fits | pass |
| a-q04 | B, 18.0 | B | yes | yes | clear | fits | revise (E-2) |
| a-q06 | C, 77 | C | yes | yes | clear | fits | pass |
| a-q08 | D, 4.00 | D | yes | yes | clear | fits | pass |
| a-q11 | C, 10.00 | C | yes | yes | clear | fits | pass |
| a-q13 | D, 27 | D | yes | yes | clear | tight for easy, 75 s (E-4) | pass |
| a-q14 | B, (5, ∞) | B | yes | **no**: C and D are also true (E-1) | flagged | fits | **revise** |
| a-q16 | C, 0.300 | C | yes | yes | clear | fits | pass |
| a-q19 | A, −0.65 | A | yes | yes | clear | fits | pass |
| a-q21 | D, 4.0 | D | yes | yes | clear | fits | pass |
| a-q27 | A, −26 | A | yes | yes | clear; figure clear | fits | revise (E-2) |
| a-q29 | A, −1.600 (also by the Cartesian circle) | A | yes | yes | clear (see E-6) | fits | pass |
| b-q02 | D, 111.5 | D | yes | yes | clear | fits | pass |
| b-q08 | A, 18 | A | yes | yes | clear | fits | pass |

All 15 keys agree with the independent answers and with the planned keys. No item gives away the key
or the method of another item of the form (the batch was read against the eight items already drafted).

### a-q27, the figure

The five marked points (−3, 0), (0, 4), (2, 0), (3, −2) and (8, 0) are on grid intersections and are
filled dots; the zero at x = 2 that splits the two triangles is one of them. The graph is named
`y = f(x)` and the label is clear of the curve. The SVG was rasterised and read: both axes are
numbered at every unit and the figure is legible in grayscale. The alt text names the curve, the
interval and the number of marked points and states no area or value of the integral. The long
description lists all five points and the sign change at x = 2. The integral of f from −3 to 8 is
10 − 6 = 4, the constant adds 22, and the reversed bounds give −26.

Applied settings. b-q02: liters per minute over minutes gives liters, and a rinse flow that falls from
18 to 6 liters per minute in nine minutes is plausible. b-q08: square millimeters throughout, and the
start (47) is below half the capacity (65), so the fastest growth is still ahead; see E-7.

## Findings

Triage follows the owner guidance. REALISTIC: a student or teacher would be misled, a key is wrong or
not unique, or a rule of the protocol is broken. CONTRIVED: advisory, nobody is misled. The stem,
the options and the methods are part of the item hash, so E-1 to E-3 should land before the solves of
#357 are sealed.

**E-1. a-q14. Blocker. REALISTIC.** The key is not the only true option. The stem asks "On which
interval is the graph of f(x) = (x − 7)eˣ concave up?" and f″(x) = (x − 5)eˣ. Options C, (6, ∞),
and D, (7, ∞), lie inside (5, ∞), so the graph is concave up on each of them as well. A student who
makes the first-derivative error and picks C has chosen a true statement and is marked wrong. The
protocol rejects a distractor that is correct under a reasonable reading. Fix: ask for the whole set,
`What are all values of \(x\) for which the graph of \(f(x)=(x-7)e^x\) is concave up?` The options,
the key and `task: concave up?` stay as they are. Update the binding template in the record and the
expected binding in `tests/bc_machine_bc1_e.py` (line 568), then the item hash of the ledger row, and
say in the row's clue screen that nested intervals were checked. Replacing C and D with (−∞, 6) and
(−∞, 7) is not a fix: the key would then be the only option of its form.

**E-2. a-q04, a-q27. Nit. REALISTIC.** Each stem gives an instruction and then ends the formula with a
question mark: "Find the sum of the series. Σ …?" and "Evaluate the integral. ∫ …?". a-q02, a-q03, a-q11
and a-q21 use the same pattern with a full stop. Fix: end both with a full stop (stem, binding and the
expected bindings near lines 498 and 608 of `tests/bc_machine_bc1_e.py`). In the same pass, remove the
double space after the first sentence of the b-q02 and b-q08 stems.

**E-3. a-q02. Should. REALISTIC.** The `methods` list has the conjugate and the derivative definition
but not L'Hôpital's rule, which is in scope (`u4-lhospital`), is the fastest route here and is listed
for a-q16. The protocol asks for every in-scope method that reaches the answer in the time budget.
Fix: add `lhopitals-rule`: the quotient has the form 0/0, the derivatives are 12/√(25 + 24x) and 3,
and the limit is 12/15 = 0.8.

**E-4. a-q13. Should. CONTRIVED (advisory).** The slot is easy at 75 seconds. The item needs two
power-reducing identities, or the unstated fact that sin² and cos² each average one half over whole
periods, so it reads as a medium item. It is correct and unambiguous and a fluent solver finishes in
time, so it does not block. Watch the time screen in #357; if a solve passes 112 seconds, replace it
with one elementary antiderivative, for example f(x) = 9 + 14π sin(πx) on [0, 1], whose average is 37.

**E-5. Batch. Nit. CONTRIVED.** Ten stems are an instruction followed by a bare formula: "Find the
tangent slope at the indicated parameter. t = 0" (a-q08, a-q29), "Find the indicated derivative. g′(3)"
(a-q06), "Find the average value on the given interval. f(x) = …" (a-q13, which never says the
average value of what). Nothing is ambiguous, but the pilot items of the form read as sentences.
Suggested: state the object, then ask, as the authoring guide shows for a-q10, for example "What is
the slope of the line tangent to the curve at the point where \(t=0\)?"

**E-6. a-q29 (and a-q02, a-q08, a-q11, a-q19). Nit. CONTRIVED.** The key is the option the others are
built from: in a-q29, −1.600 is the negative of D and the reciprocal of B, so a guesser who picks the
option that shares most with the rest is right. `option relation` passes; this is a test-wise cue,
not a rule break. For the hard a-q29, replace D, 1.600 (`take-absolute-slope`, a weak error) with
−1.000, the tangent taken as perpendicular to the radial line: −1.600, −1.000, −0.625, 1.000, key A.

**E-7. b-q08. Nit. CONTRIVED.** At 3.2 per hour the colony nearly fills its 130 square millimeters in
about an hour, which no fungus does. Measure t in days (stem, binding, note of D); the answer stays.

**E-8. b-q02. Nit. CONTRIVED.** "Use the trapezoidal rule" names, in many textbooks, the equal-width
formula, which is distractor C (108.0). The sentence before it already fixes the subintervals, so the
stem is not ambiguous; "Use a trapezoidal sum" would remove the echo.

## Author response

- E-1. Asked for all x-values, kept the options, key and task, and recorded the nested-interval clue check.
- E-2. Fixed the punctuation in a-q04 and a-q27 and removed doubled spaces in b-q02 and b-q08.
- E-3. Added L'Hôpital's rule to the worked solution and method list for a-q02.
- E-4. Kept the item for the independent timing check because the identities are in scope.
- E-5. Kept the instruction-and-formula stems because the requested quantities are clear.
- E-6. Kept the distractors because their arithmetic relations pass the option screen and each follows a named error.
- E-7. Changed the fungal growth time unit to days in the stem, binding and distractor note.
- E-8. Changed the rinse-flow instruction to “Use a trapezoidal sum.”
- Astra 1. Added disjoint registry coverage against the source bank and ledger, with a regression test that removes a registration.
- Astra 2. Bound all q27 vertex coordinates to item parameters and tested both per-coordinate mutations and a same-area change to the lobes.
- Astra 3. Computed the three distractors from the linear approximation, limiting antiderivative and radial-line coordinates.
