# Independent editorial check of Calculus BC form 1, batch S

| Field | Record |
|---|---|
| Reviewer | `gpt-6.3-astra` / `openai` |
| Author | Claude Sonnet 5.5 (`claude-sonnet-5-5`) / `claude` |
| Date | 2026-12-21 |
| Pull request | #466, batch S of #355, branch `bcd0-4-bc1-batch-s` |
| Head | `f6f3ecc160c227c71e20fb268b295d91ca6e8bce` |
| Protocol | `bc-checks/1` independent editorial check. Sealed solves follow in #357. |
| Verdict | **CHANGES** for E-1 and E-2. All twelve keys are unique and correct. |

I read the authoring and blueprint rules first, then worked from stems, options, figures and calculator
status. I recorded all twelve answers before opening the keys, solutions and distractor notes. I used
only the repository and general calculus. Part A is calculator-free. Part B q06 is calculator-neutral.
The slot assessments below are editorial estimates against planned seconds. The common id prefix is
`bc-1-mcq-`.

| id | answer before reading key | key | agree? | distractors ok? | clue screen | slot fit | verdict |
|---|---|---|---|---|---|---|---|
| a-q01 | D, polynomial derivative times cosine minus polynomial times sine | D | yes | yes | clear | analytic product rule, easy 75 s | pass |
| a-q09 | B, −1/6 times the log of the absolute denominator | B | yes | math yes, note E-1 | dependent, E-1 | analytic substitution, medium 120 s | revise |
| a-q12 | D, left limit 3 and right limit 1 | D | yes | yes | clear | graphical continuity, medium 120 s | pass |
| a-q15 | C, (1 + 3(e^{2t} − 1)/2, 5 + 2t²) | C | yes | yes | advisory E-3 | analytic vector motion, medium 120 s | pass |
| a-q17 | A, −x cos(3x)/3 + sin(3x)/9 + C | A | yes | yes | clear | analytic parts, medium 120 s | pass |
| a-q20 | B, secant slope 6/4 on [2,6] | B | yes | yes, solution E-2 | fraction, E-2 | tabular MVT, hard 170 s including exclusions | revise |
| a-q22 | A, ln(P/3) = sin(2t)/2 | A | yes | yes | clear | analytic separable equation, medium 120 s | pass, E-4 |
| a-q24 | C, integrate each power to x^{2n+1}/(2n+1) | C | yes | yes | clear | analytic series operations, hard 170 s | pass |
| a-q25 | A, width 3y − y² for 0 ≤ y ≤ 3 | A | yes | yes | clear | graphical area, medium 120 s | pass |
| a-q26 | C, ratio to 1/n² tends to 1 | C | yes | yes | clear | verbal comparison argument, hard 170 s | pass |
| a-q28 | D, (−1)^n(n+1)/3^n in powers of x − 2 | D | yes | yes | advisory E-3 | verbal Taylor pattern, light for hard 170 s | pass |
| b-q06 | D, drainage rate falling by 2.4 thousand gallons per hour per hour at t = 3 | D | yes | yes | clear | verbal rate interpretation, easy 110 s | pass |

## Findings

**E-1 — REALISTIC, a-q09, options A–D and note A (lines 33–36 and 61).**
All choices share the same logarithm. C is exactly twice B and A + C equals B on every interval
of the domain. This violates the dependent-option screen even though the automated arithmetic rule
only handles plain numbers. Replace C with a different named error, for example dropping the square
inside the logarithm while keeping the −1/6 factor. In note A, the derivative −6x is positive for
negative x. Describe losing the minus sign in the coefficient of x.

**E-2 — REALISTIC, a-q20, options and solution (lines 47–65).**
Bounding the derivative between 1 and 6 still allows 5 on (2,6). The last sentence omits the
condition that excludes C. Give a witness. Start at f(0) = 4 and let f′ be linear between successive
points (0,4.5), (2,1.5), (6,1.5), (7,5.7), (9,5.7). Its integrals over the three table intervals
are 6, 6 and 15. It stays positive and below 6, and equals 1.5 throughout (2,6), so A, C and D all
fail for this one function. B follows for every admissible function by the Mean Value Theorem.
B also stands out as the only stacked fraction. A reciprocal-slope distractor of 2/3 on (2,6)
would give a second fraction and still be excluded by this witness.

**E-3 — CONTRIVED, a-q15 and a-q28, option patterns.**
In q15 the most frequent first and second components combine to give C. In q28 the most frequent
sign, factorial treatment and center combine to give D. This guessing strategy offers no mathematical
guarantee. Each error is credible. Check q28's difficulty during #357 since one factorial cancellation
does most of the work.

**E-4 — CONTRIVED, a-q22, stem (lines 31–33).**
The phrase “the count begins changes with the seasons” is awkward, and the model repeats every π
weeks. A simpler introduction would define P(t) and its units, then say the population follows the
given equation. The stated equation and initial value are unambiguous.

## Verification notes

- I inspected both rendered SVGs in grayscale. For q12 the hollow (2,3) and filled (2,1) are on the
  unit grid. The value exists, the two-sided limit fails, and matching the right limit alone does
  not establish continuity. Both outer endpoints are filled. The descriptions give the graph data.
- In q25 the two filled intersections (0,0) and (9,3) are on the grid. The hatching follows the
  square root above the line between them. The numeric bound 9 is correct. Vertical slices give
  9/2, while B, C and D give 27/2, 2√3 − 3/2 and 27/2 − 2√3. Neither description states the
  horizontal width or area. Both figures have readable labels and neither supplies its answer.
- In q26 A uses a divergent upper bound, B reverses the inequality and D uses an inconclusive zero
  ratio. In b-q06 neither the instantaneous flow nor the total follows from the derivative, and C
  reverses the sign. The rate units and sign are the skill being assessed. Calculator substitution
  offers no shortcut. I reproduced the remaining named errors by hand.
- I found no cross-item disclosure or apparent duplication. The eight leak candidates are unrelated
  digit runs from q18 and q23. The 35-item checks, figure checks, ADR 0005 plan compilation, registry
  check and ledger with fresh hashes passed. The requested test suite passed all 1,551 tests.

## Author response

- E-1. q09: replaced C with −(1/6)·ln|1 − 3x| (named error: dropped the square inside the logarithm, factor kept), so no option is a multiple or a sum of the others; rewrote the note of A to say the minus sign of the coefficient of x in du = −6x dx was lost. Key unchanged.
- E-2. q20: replaced the 5-on-(2,6) distractor with the reciprocal slope 2/3 on (2,6), so two options are fractions; the worked solution now gives the witness (f′ falling from 4.5 to 1.5 on [0,2], 1.5 on [2,6], rising to 8.5 at 9; integrals 6, 6, 15), and the machine check builds that witness from the table and tests every other statement against it. Key unchanged.
- E-3. Kept q15 and q28 as drafted (CONTRIVED); q28's difficulty is left to the timing and blind solves of #357.
- E-4. Kept the q22 stem (CONTRIVED, unambiguous); no change.
- Code 1. `tests/test_dupes_math.py` now pins the eight adjudicated leak candidates (source, target, field, matched text) and fails on any other.
- Code 2. q17 check: all four options are compared with their exact text built from the frequency, and structural options may not write a decimal in place of an exact form.
- Code 3. `tests/bc_machine_lib.py`: a bare `{...}` is no longer a parenthesis (braces group only in `\frac`, `\sqrt` and exponents); a swapped brace now raises `TexError`.
- Code 4. q17 check: every option is evaluated at C = 1, −2.5 and 0, and must differ from its C = 0 value by exactly C.
- Code 5. q12 and q25 checks: every marked point is tested against its own curve (q25: against both curves) to 1e-9, and the marks must be exactly the ends of the curves (q25: the two intersections).
- Code 6. q26 check: each argument's premises (the comparison series does what it says, the inequality or limit holds) are tested separately from whether the test can reach the conclusion, and each distractor must fail in the way its named error says; changing the shift to 5 now fails at option A.
