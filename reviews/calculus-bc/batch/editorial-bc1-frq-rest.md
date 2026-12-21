# Independent editorial check of Calculus BC form 1, remaining free response

| Field | Record |
|---|---|
| Reviewer | `gpt-6.3-astra` / `openai` |
| Author | Claude Sonnet 5.5 (`claude-sonnet-5-5`) / `claude` |
| Date | 2026-12-21 |
| Pull request | #472, remaining four questions of #356, branch `bcd0-5-bc1-frq-rest` |
| Head | `a153378e859e071718148db9b72b9a6d4f655e6c` against `0520e68e` |
| Protocol | `bc-checks/1` editorial check in ROOM-CLEAN. Sealed solves follow in #357. |
| Verdict | **CHANGES** for E-1 through E-9. The intended answers agree on all 15 parts. |

## Independent answers

The requested initial `gh pr view 472` printed the author's summary table of keys. I then extracted only
the shared and part stems, worked every part independently and recorded the results before opening
the item keys, solutions, rubrics or machine code. The prior exposure rules out calling these blind
solves or entering them in the ledger. I used repository material and general calculus, with my own
numerical routines for the silo. The common item prefix is `bc-1-frq-`.

| id | independent work from prompts | key agrees? | slot time |
|---|---|---|---|
| a-q01 | (a) Integrate R = 14 + 18 sin(t/3) − 3t from 0 to 6 for 106.471929174 tons. (b) R(9) = −10.459839855 tons/h, decreasing. (c) R increases until π and falls thereafter, crossing zero at 7.785126555 h. The maximum is 150 plus the integral to that root, 268.212892058 tons. End amounts are 150 and 247.010396254. (d) [L(6) − L(0)]/6 = 3 sin 2 = 2.727892280 tons/h², the average hourly increase in loading rate. | yes | 180/180/270/180 s |
| b-q02 | (a) x − y + (3y − x)y′ = 0, so y′ = (y − x)/(3y − x) where defined. (b) y − 2 = 2(x − 10), giving 9/5 on the nearby branch. (c) y = x gives 2x² = 72, hence x = 6 in quadrant I with denominator 12. (d) (3y − x)y″ = 2y′ − 1 − 3(y′)² gives 9/4, concave up. | yes | 180/180/270/180 s |
| b-q03 | (a) The half-step map T(y) = 2y − y²/4 takes 3 to 15/4, then 255/64. (b) Greater. The solution stays between 3 and 4 for positive x and is concave down since y″ = (2 − y)y′. Each tangent overshoots and T increases on [3,4], so the first overshoot preserves the second inequality. (c) Separation gives ln(y/(4 − y)) = 2x + ln 3, hence f(x) = 4/(1 + exp(−2x)/3). (d) The exponential vanishes, so the limit is 4. | yes | 180/180/360/90 s |
| b-q04 | (a) Integrate the geometric expansion of f′ from zero. The first terms are x − 3x³ + 81x⁵/5 − 729x⁷/7 and term n is (−9)ⁿx^(2n+1)/(2n+1), n ≥ 0. (b) The absolute ratio tends to 9x² for x ≠ 0. At ±1/3 the terms alternate with magnitude 1/[3(2n+1)] decreasing to zero. The interval is [−1/3,1/3]. (c) At 1/6 the magnitude ratio is below 1/4, so the fourth term bounds absolute error by 1/(6·64·7) = 1/2688. | yes | 270/270/270 s |

## Findings

Line numbers are at the reviewed head. Item names below refer to the YAML records in
`items/calculus-bc/bc-1/`. Only REALISTIC findings block.

| ID | Tag | Location | Finding |
|---|---|---|---|
| E-1 | REALISTIC | b-q03:162–181, 190–230 | Concavity alone does not justify the two-step Euler comparison. The scoring rules also disagree about carried errors. |
| E-2 | REALISTIC | b-q03:252, 276–280, 289–299, 316–325, 342–350, 366–380 | The rubric requires partial fractions and an explicit integration constant even for other valid solutions. The c4 example omits its sign argument. |
| E-3 | REALISTIC | b-q04:45–46, 66–76, 85–95, 111–119, 135–150 | The rubric excludes valid series derivations and requires more than the prompt or worked solution provides. The earning example has three terms. |
| E-4 | REALISTIC | b-q04:216–227, 244–257, 303–306, 350–363, 395–406 | The radius rules conflict and exclude a standard method. The error-bound question hides a justification requirement and the c1 example drops the sign. |
| E-5 | REALISTIC | a-q01:173–174, 219–250 | A quick exact inequality answers (b) without the planned calculator evaluation. |
| E-6 | REALISTIC | a-q01:334–348, 360–406, 462–465, 474–516 | Dependent examples omit required work. The slope-integral method is listed but the scoring text demands the difference quotient. |
| E-7 | REALISTIC | b-q02:61–82, 99–109, 136–139, 172–178, 265–273, 314–322, 391–398 | Two points have the specified abscissa. The scoring text excludes equivalent derivative and tangent work. |
| E-8 | REALISTIC | tests/bc_machine_frq.py:547, 782, 823–844, 995, 1046, 1155, 1282–1283, 1354, 1390 | Seven changed reference answers passed the machine checks, including a change in interval closure. |
| E-9 | REALISTIC | tests/bc_machine_frq.py:823–844, 1125–1144, 1189–1194, 1340–1359, 1366–1395 | Some second checks reuse the first computation or check only a consequence. |
| E-10 | CONTRIVED | a-q01:306–314, 390–404, 452 | A rounded critical time is used as an exact sign boundary. The final value is stable. |
| E-11 | CONTRIVED | tests/test_bc_machine_frq.py:357–361, tests/test_bc_items.py:718–729 | One mutant is an equivalent rewrite. The full-form CLI test skips the warning checks. |

### E-1. Two Euler steps

The second segment starts at the Euler point, generally off the solution. For example, starting at 0
with y′ = 3(1 − y), the true solution 1 − exp(−3x) is concave down. Two half steps give 1.5 and 0.75,
below the true final value of about 0.950. The reference explanation would predict the opposite.

For this item, let T(y) = 2y − y²/4. The exact solution stays in [3,4) for x ≥ 0 by the equilibrium
barrier. At x = 0 it equals 3, so the strict inequality on line 173 needs correction.
Concavity gives f(1/2) < 15/4 and f(1) < T(f(1/2)). Since T′(y) = 2 − y/2 ≥ 0 on [3,4],
T(f(1/2)) ≤ T(15/4) = 255/64. Add this step to the solution, b2 and its example. Also accept a
direct comparison using the explicit solution. The inequality f(1) < 255/64 reduces to e² < 85.
Resolve b2's `follows` credit for a student's own sign against the unconditional rejection of
“less than” on line 224.

### E-2. Logistic solution

The slot has `method_named: false`. A student can identify the logistic family
4/(1 + C exp(−2x)), verify it in the differential equation and obtain C = 1/3. Another can
separate and integrate from 3 to y and from 0 to x, incorporating the initial condition without
writing +C. Both deserve full credit. Map equivalent setup, verification or integration, use of
the initial condition and explicit solution to c1–c4. Even on the intended route, c4 asks for a
reason to choose the positive branch. Add the initial ratio 3 > 0 to the example where that
choice is made.

### E-3. Maclaurin series

The conditions give f(x) = arctan(3x)/3. Substitution into the standard arctangent series with
the factor 1/3 is a valid derivation. Explicitly credit it. The listed derivatives-at-zero method
also need not integrate a series as a2 requires. For a3 accept an indexed general term as given in
the worked solution on line 66. The question never requests sigma notation. The example on line
148 stops after the x⁵ term even though a3 requires four terms. Include −729x⁷/7 and avoid
charging a missing fourth term twice when the indexed formula is correct.

### E-4. Radius and error bound

Termwise integration preserves radius. A student may use the geometric series for f′ to get
9x² < 1 and then independently test both endpoints for f. Credit that route in b1 and b2.
A provisional open interval is exactly the interior result the worked solution gives on line 189.
Reject an open interval as the final answer after omitting or mishandling endpoint tests under b3.
Clarify when `follows` applies if the student's ratio actually yields a different radius.

Part (c) asks only for the bound and supplies alternation. Ask students to justify using the bound
if c3 requires verifying every condition. The fourth term is −1/2688. Label the positive expression
on line 360 as its **magnitude**, as the rule and worked solution do.

### E-5. Calculator use

Since 5π/6 < 3 < π, sin 3 < 1/2. Thus L(9) < 33 < 37 = S(9). This is a complete reason
within 180 seconds. The blueprint defines active as needing a listed operation to finish in time
(`calculus-bc-blueprint-rules.md:99`). Request a numerical evaluation of the net rate as evidence
for the statement and accept the rounded or truncated value. The other three parts exercise the
intended integral, root followed by integral, and numerical difference quotient.

### E-6. Silo scoring

The c2 and c3 examples omit the equation required by c1. The d2 example gives the quotient,
number and units but omits the contextual interpretation required by d1. Include the prerequisite
work or state what has already been earned. As written, missing c1 also loses both c2 and c3,
despite F3's statement that one miss costs at most two points. A student showing the net-rate
sign chart and a correct accumulation can lose all three for omitting the separate equation.
Allow equivalent evidence of the zero in c1 and assess the justification independently where
it establishes the maximum. Accept (1/6) times the integral of L′ from 0 to 6 in d1 and d2
with the same interpretation and units. The setup remains visible on this route.

### E-7. Implicit curve

At x = 9.9 the two ordinates are approximately 1.81003 and 4.78997. The stated tangent gives a
unique estimate. Specify “on the branch through (10, 2)” to identify the intended point.
The quadratic formula gives y = (x ± √(216 − 2x²))/3. Differentiating both branches works for
(a), and using the minus branch gives slope 2 and second derivative 9/4 at x = 10.
The current criteria demand implicit work and even a fixed side of the equals sign. Accept
equivalent isolated equations and explicit-branch work. For (c), completing the square gives
(x − y)² + 2y² = 72. The uppermost point has y = 6 and x = 6. The upper branch is smooth
there, so its tangent is horizontal. Allow that justification without demanding a specific
quotient denominator.

### E-8. Changed keys

I patched the loader in memory and ran each registered check. All seven of these independent
changes to `answer.text` passed with unchanged numeric fields.

| Part | Change accepted by the machine |
|---|---|
| a-q01/a | 106.473 tons |
| a-q01/c | Maximum time 7.875 |
| b-q02/b | Tangent slope 3 in the equation, leaving the estimate unchanged |
| b-q03/a | 245/64 in place of 255/64 |
| b-q04/a | Delete the ellipsis, equating a finite polynomial to the full series |
| b-q04/b | Both brackets changed to parentheses |
| b-q04/c | 1/480 in place of 1/2688 |

The ledger and hash tests catch an unrefreshed edit. Once regenerated they preserve whatever text
the author supplied. The interval's two numeric endpoints carry no inclusion flags, so the open
interval case changes the mathematical answer with no change to either checked number.
Check the reference text against recomputed values, equation and interval delimiters. Require
the ellipsis before stripping it. Add text-only mutants alongside the existing scalar ones.

### E-9. Independence

- For a-q01(c) the second integral uses the author's typed time, checked against the first root.
  Only one root finder runs. Independently solve the typed expression by Newton's method and
  compare the two times as well as the two amounts.
- For b-q03(c) both listed methods call the same `slope` function. The separated integral already
  checked on lines 1201–1212 supplies an independent route if promoted to the second check.
  The Euler table and polynomial in (a) have separate updates but share the computed step size.
  Derive the second update directly from the two-step interval or use the exact deficit recurrence
  4 − T(y) = (4 − y)²/4. The explicit half-step assertions already protect this particular h.
- For b-q04(b) the numerical check takes the first method's radius and probes around it.
  For (c) both methods call `coefficient`. Showing that the actual error lies below the first
  bound cannot identify the requested first-omitted-term bound. Independently recover the radius
  from the geometric derivative and compute the fourth term from the arctangent series,
  (1/2)⁷/(3·7). Keep the numerical probes as useful additional checks.

The other pairs use distinct computational routes. The curve checks compare implicit results
with explicit-branch derivatives or a maximum search. They use the branch to select sample points
for (a). The silo checks use quadrature against a primitive, rate against derivative, and a secant
against a mean slope. Series coefficients are compared with sums against quadrature. Shared
parsing and input data remain common. The three editorial parts have sanity checks and correctly
record no machine methods under F5.

### E-10 and E-11. Nonblocking details

Use a symbol for the exact critical time and state its approximation separately. At 7.7851 the
net rate is still positive, about 0.000216. The inequalities with the rounded boundary are
literally false in a narrow interval. Use approximation signs for rounded intermediate values
such as L(6) as well.

Dividing by x instead of x − 0 on line 359 leaves the quotient unchanged. The test detects
a different path string. Removing the denominator would exercise the named arithmetic error.
The revised all-six tests preserve the pilot assertions on question order, point ids, sums,
hashes and ledger membership. The partial projection still asserts both warning messages via
the API. The CLI test now skips those checks for a full form. It could assert warning absence
and run a partial projection through the CLI too.

## Verification notes

- I compared all 36 criteria, their 72 examples, dependencies and methods with the prompts and
  the frozen slots. Outside the findings above the earning and non-earning examples distinguish
  the intended cases. The answer carriers in a-q01 are units, procedure or justification points.
  The setup requirements are explicit even though none is literally tagged `answer`.
  The IDs, kinds, skill groups, unit tags, calculator metadata, named methods, planned seconds and
  one-page allocations match the blueprint. Each question totals 810 seconds. All three Part B
  questions can be worked by hand in that time. The estimates are editorial and exclude any
  claim of timed blind solving. I found no ADR 0005 syntax failure or ADR 0006 packaging issue.
- I used composite Simpson integration with 65,536 panels and bisection, then checked the root by
  Newton iteration and the amounts by a primitive. BC-A4 rounded/truncated pairs are
  106.472/106.471, 268.213/268.212 and 2.728/2.727. The scaled margins are 0.070826,
  0.107942 and 0.107720, each above 0.05. The statement in (b) uses −10.460, truncated
  −10.459. Using 7.785 as the upper limit gives 268.212891993. Using 40.367 for L(6)
  gives 2.727833333. Neither changes the rounded answer, and (a) needs no intermediate
  on its listed path. The three null premature entries are justified.
- I found no apparent copying within the permitted material. The silo scenario is registered.
  The six new matches are three against mcq-a-q24 D, which uses (2n+1)! and powers of −3,
  and three against mcq-a-q28 A, B and D, which share only the alternating sum header.
  No new answer is disclosed by another question or its figure. The 4 in b-q03 is an
  equilibrium visible in the equation. A bare 4 earns nothing and the student must distinguish
  the limiting equilibrium using the initial condition and direction or the explicit solution.
  The existing mcq-a-q05 figure issue is outside this diff.
- `uv run pytest -q tests/test_bc*.py tests/test_dupes*.py` passed 1,221 tests. The focused
  `-k changed_answer_or_rubric_value` run passed **20** parametrized cases. The PR description
  reports 21. The generic guard ran 856 generated cases for these four questions
  (370, 183, 151 and 152). The seven extra probes above are separate.
- `uv run apcy blueprint bc items check bc-1` passed 48 items. Fresh `items hashes bc-1` and
  `ledger reviews/calculus-bc/bc-1/checks.yaml --hashes` passed 65 rows. I compared all 42
  fresh MCQ hashes to the base ledger and found them unchanged. Both `conform --complete` and
  `keys --complete` passed the generated projection.
- `uv run apcy dupes items/calculus-bc` gave 42 MCQs, 23 FRQ parts, 0 failing, 0 waived,
  0 reported and 18 leak candidates in total. `bc items plan` and `compile-plan` succeeded.
  I read back the compiled question and answer files. Part A has two questions, Part B four,
  with 23 parts and nine one-point criteria per question.

## Verdict

**CHANGES.** The intended keys agree. Revise the prompts, scoring examples, equivalent-method
rules and machine checks identified in E-1 through E-9 before approval.

## Author response

- E-1. b-q03 b: the solution, answer, rubric and example now give the two-step argument: f is concave down (y > 2, y′ > 0), the first Euler value 15/4 is above f(1/2), and the step map T(y) = 2y − y²/4 is increasing on [3, 4] with the tangent at the graph point above the graph, so f(1) < T(f(1/2)) < T(15/4) = 255/64. The explicit-solution comparison (e² < 85) is a listed method. b2 `follows` b1 and its not-earned list no longer rejects a conclusion that agrees with the student's own point b1 (it now rejects concavity alone with no account of the second step). The machine check tests the step map, the chain of inequalities and e² < 85.
- E-2. b-q03 c: a second method (the logistic family 4/(1 + Ce^(−2x)) verified in the equation, C = 1/3) and definite integrals from (0, 3) to (x, y) are accepted in c1 to c3; c4 states the sign reason (the ratio is 3 > 0 at x = 0) and its earning example shows it.
- E-3. b-q04 a: the arctangent series for (1/3) arctan(3x) and the derivatives at 0 are accepted for a1 and a2; a3 asks only for the general term with its index (the prompt does not ask for sigma notation), is consistent with the student's own terms and does not charge a missing fourth term again; the earning example has four terms and the general term, and the not-earning example has no general term.
- E-4. b-q04 b and c: a1 and b1 accept the geometric condition |−9x²| < 1 for f′ with separate end point tests; an open interval is a correct intermediate in b2 and a wrong final answer only in b3, and b3 follows the student's own radius R. The prompt of part c now asks the student to check the conditions of the alternating series test, which c3 requires; the c1 example gives the sign (−729/7 · (1/6)⁷) and the magnitude.
- E-5. a-q01 b: changed the time from 9 to 7.7, where L(7.7) ≈ 33.788 and S(7.7) = 33.1 (net rate 0.688, increasing), so the bound sin > 1/2 (L > 33) cannot decide it and the evaluate operation is needed. Parts a, c and d are unchanged. The answer, solution, rubric, calculator path and machine check were recomputed, and the check tests that the sin bound falls short. The answer only shows that the maximum of part c is after 7.7 (7.785 is not stated); this is recorded in the ledger clue screen.
- E-6. a-q01: the c2 and d2 earning examples now carry the work of c1 and d1; c3 `follows` c1 (a miss in c1 costs at most two points) and c1 accepts a sign chart that locates the zero; d1 and d2 accept (1/6) times the integral of L′ with the same meaning and unit.
- E-7. b-q02: part b now says "the point on the curve near (10, 2) with x-coordinate 9.9" (bindings and the machine constant updated); a, b, c and d list the explicit branch y = (x − √(216 − 2x²))/3 as an equivalent method, a2 accepts dy/dx on either side, b1 accepts any form of the tangent line, and c1 and c3 accept the greatest-y argument from (x − y)² + 2y² = 72 with no fixed denominator.
- E-8. `tests/bc_machine_frq.py` now compares the whole answer text of every keyed part with text built from the recomputed value: a-q01 a to d, b-q02 b to d, b-q03 a, b and d, and b-q04 a (the ellipsis is required), b (square brackets and both end points) and c. The seven mutants of the report, and the wrong direction of a-q01 b, are in `MUTANT_ANSWERS` (27 cases: the 20 earlier ones, with the wrong direction of a-q01 b flipped in place, and the 7 new text mutants) and each fails the check.
- E-9. a-q01 c: the second method finds the root by the secant rule on the typed expression and integrates to it (both roots are compared). b-q03 a: the second method follows the gap to the cap, g(1 − hy/den), with no table. b-q03 c: method 1 puts the answer into the equation as written, method 2 puts it into the separated integral; neither calls the other's function, and the Runge-Kutta run is an extra check. b-q04 b: the radius is found from the growth of the terms (bisection) and rounded to a fraction before the end points are summed. b-q04 c: method 2 is the term of the arctangent series, (1/2)⁷ / (3 · 7), which uses no coefficient of f.
- E-10. Kept as drafted (CONTRIVED): the rounded 7.785 is an exact sign boundary only in a 0.0001 interval and the answer is stable.
- E-11. Kept (CONTRIVED); the partial-projection test in `tests/test_bc_frq.py` already asserts both warning messages through the API.

## Re-check (round 2)

**CHANGES** at `35f02155e03f05c83cb0544c7613cf8d714a770d`, including `c8154c3e`.
I used the repository and general calculus only. I worked from the stems before opening the keys
at this head. The review brief already described several answers, so these are editorial checks.
The 17 requested Part B criteria and their 34 examples give the intended decisions on the supplied
responses. Three issues remain in the solution or the handling of other valid student work.

### Findings at the new head

| ID | Tag | Location | Evidence and correction |
|---|---|---|---|
| E-1 | REALISTIC | b-q03:183 | The new worked proof says T′(y) > 0 throughout [3,4]. Substitution gives T′(4) = 2 − 4/2 = 0. State that T′ is positive on [3,4) and zero at 4, so T is strictly increasing on [3,4]. The comparison and answer stand. |
| E-4 | REALISTIC | b-q04:216–220, 228–240, 256–264 | The geometric method earns b1, yet b1's written setup lists only the two limit tests and b2 still demands a limit. A student can write “The geometric expansion of f′ requires 9x² < 1. Integration preserves its radius, so R = 1/3,” then test both endpoints correctly. This matches the listed method and has no limit to evaluate. Include the geometric condition in b1 setup and explicitly credit its solution plus preservation of radius in b2. |
| E-7 | REALISTIC | b-q02:79–89, 105–114 | Part (b) is fixed. In (a), a1 now accepts differentiation of an equivalent equation but still rejects a nonzero right side. For example, x² + 3y² = 72 + 2xy gives 2x + 6yy′ = 2y + 2xy′, a correct response that meets both rules. Restrict that rejection to differentiating the constant 72 incorrectly. In a2 replace “alone on the left” with “isolated on either side” to agree with the later permission. |

The scoring conflicts matter under the authoring guide's F2 rule at lines 455–465. A valid listed
method should earn credit even when it omits work specific to a different method.

### Prompt calculations and disposition

- **E-1, partial.** For 3 ≤ y < 4, y″ = (2 − y)y′ < 0. The first tangent gives f(1/2) < 15/4.
  The next tangent and monotonicity give f(1) < T(f(1/2)) < T(15/4) = 255/64. Direct
  comparison with 12e²/(1 + 3e²) reduces to e² < 85. The b1 pair distinguishes the chain rule
  from a missing y′. The b2 pair distinguishes the two-step argument from concavity alone,
  and b2 follows b1. Correct the endpoint statement above.
- **E-2, closed.** Integration from the initial point gives ln(y/(4 − y)) − ln 3 = 2x.
  Substitution in 4/(1 + Ce^(−2x)) gives the same solution with C = 1/3. The four pairs
  distinguish division from multiplication, the factor 1/4, use of the initial condition,
  and a solved expression from an implicit one. The positive initial ratio justifies c4.
- **E-3, closed.** Integrating the geometric expansion gives x − 3x³ + 81x⁵/5 − 729x⁷/7
  and (−9)ⁿx^(2n+1)/(2n+1) for n ≥ 0. The alternatives using derivatives and arctan(3x)/3
  are credited. The pairs isolate alternating signs, division by the new powers and the
  indexed term. Only a2 charges a missing fourth term.
- **E-4, partial.** The ratio limit is 9x² away from zero. At ±1/3 the series has terms
  ±(−1)ⁿ/[3(2n+1)], giving the closed interval. The b examples distinguish the correct
  ratio, the solved inequality and the endpoint tests. The provisional open interval is
  allowed. At 1/6 the magnitudes 1/[6·4ⁿ(2n+1)] decrease to zero with ratio below 1/4.
  The fourth term is −1/2688. The c examples distinguish its magnitude from 1/480
  and a full test from mere alternation. The prompt now requests those checks.
- **E-5, closed.** Direct radian evaluation gives L(7.7) = 33.787908203816 to 12 decimals,
  S(7.7) = 33.1, and net +0.687908203816 tons/h, so the amount increases. The derivative
  of the net rate is about −8.035 and answers a different question. The familiar-angle
  bound sin(77/30) > 1/2 gives L > 33, short of the comparison with 33.1. A more involved
  hand estimate is possible. The sign is sufficiently close for the planned evaluation.
  A primitive of the net rate and bisection give 106.471929174 tons in (a) and a maximum
  268.212892058 tons at 7.785126555 h in (c). Part (d) gives 3 sin 2 = 2.727892280 tons/h².
  I compared the four slots, calculator operations and all nine point IDs, kinds and skill
  groups programmatically against the frozen blueprint. All matched.

| Part | Calculator operations | Point IDs and kinds |
|---|---|---|
| a | integral | a1 setup, a2 units |
| b | evaluate | b1 procedure, b2 justification |
| c | root, integral | c1 setup, c2 procedure, c3 justification |
| d | evaluate | d1 interpretation, d2 units |

- **E-6, closed.** The c2 and d2 examples include the required prior work. The zero may be
  shown by a sign chart, c3 follows c1, and both d points accept the mean of L′.
- **E-7, partial.** The minus branch (x − √(216 − 2x²))/3 has slope 2 at x = 10.
  The local line is y = 2x − 18 and gives 9/5. The b pairs reject the reciprocal slope
  and the wrong increment sign. The question identifies the nearby branch. See (a) above.
- **E-8, closed for all seven probes.** I changed only answer text in memory, keeping each
  numeric field intact. The unmodified checks rejected 106.473, 7.875, tangent slope 3,
  245/64, the missing ellipsis, the open interval and 1/480 separately.
- **E-9, closed.** I checked the secant root with quadrature, the gap recurrence, numerical
  integration of the separated equation, the radius estimate from term growth and the
  arctangent fourth term. Each supplies an independent result for comparison.

### Verification at the new head

- **CONTRIVED follow-up on E-8 reporting.** The focused run collected 27 cases, all passing.
  The previous 20 already included the direction test, which changed in place. Seven cases
  were added. Full-string equality also overstates the checks on editorial prose. For example,
  changing (2 − y) to (2 + y) in b-q03(b) survived the prefix and substring checks at
  `tests/bc_machine_frq.py:1246–1248`. Part (d) checks a prefix at line 1317. F5 assigns
  these editorial parts no machine key. This limits the claim about coverage.
- `uv run apcy blueprint bc items check bc-1` passed 48 items. Fresh `items hashes bc-1`
  followed by `ledger reviews/calculus-bc/bc-1/checks.yaml --hashes` passed 65 rows.
- `uv run apcy blueprint bc items plan bc-1` and `uv run apcy compile-plan` succeeded.
  The compiled plan digest was `660e803d8bfb691fd3134fe3f3e1f02f5151080f51bd821db14e3b9019760518`.
- `uv run pytest -q tests/test_bc*.py tests/test_dupes*.py` passed 1,256 tests in 135.42 s.
- `uv run pytest -q tests/test_bc_machine_frq.py -k changed_answer_or_rubric_value` passed 27 cases, with 23 deselected.

### Author response (round 2)

- E-1. b-q03 b: the solution, answer, rubric (b2 and the method summary) and the earning example now say that T′(y) = 2 − y/2 is positive on [3, 4) and zero only at 4, so T is strictly increasing on [3, 4]; the machine check's statement test follows the new wording.
- E-4. b-q04 b: the b1 setup text lists the geometric condition |−9x²| < 1 for the series of f′; b2 is earned on the geometric route with no limit (the radius is kept by integration), and the "limit that keeps n in it" rejection applies to the ratio and root routes only. The ratio route is unchanged.
- E-7. b-q02 a: a1 accepts any correct implicit-differentiation equation with the terms on either side (the example 2x + 6y·dy/dx = 2y + 2x·dy/dx is given) and rejects only a differentiated constant 72 with a nonzero value; a2 says dy/dx is isolated on one side, either side, which removes the contradiction.
- Count. The focused run collects 27 cases for `changed_answer_or_rubric_value`: `MUTANT_ANSWERS` has 20 earlier cases (the PR description's 21 counted the `changed_answer_value` test) plus the 7 new text mutants. The round-1 line above said 28 for the same list and is corrected to 27; no mutant is missing.
- Editorial prose. The statement parts (b-q03 b and d, b-q02 d) keep prefix and substring checks only, as F5 assigns them no machine key.
