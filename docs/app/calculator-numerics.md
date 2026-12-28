# Calculator numerics: derivatives and integrals

The reliability contract, tolerances and limitations of `derivative(expression, at)` and
`integral(expression, lower, upper)` in the offline calculator (issue #359, ADR
[0004](../decisions/0004-offline-calculator.md) sections 3 and 4, amended by #359). The code is
`app/src/calculator/calculus.ts`; the evaluator that samples the expression is `evaluator.ts`. The variable is
always `x`. Everything here is numerical: there is no symbolic algebra, no expression is recognised by its shape,
and no result is an official score or a claim about every input.

## What a result means

A result is **one number or one failure** (`{code, span, message}`), never both, and never a stale or partial
value. The contract does not promise a number for every input. It promises that, for the inputs it names, the
outcome is exactly one of these:

* **A required value**, within its tolerance: well-resolved smooth functions, steep powers and exponentials,
  resolved offsets, genuinely locally constant pieces, jumps and corners in integrals, ordinary oscillation,
  concentrated mass at a limit, large and small scales, and the named improper integrals.
* **A required failure**: a corner, cusp, jump or vertical tangent at the point of a derivative; a pole or other
  non-integrable singularity; an undefined sample inside the interval; a result that does not fit; too little
  numerical resolution.
* **An enumerated alternative**: for a few probes the contract allows the value *or* one named failure
  (`derivative(1e10+x, 1)` is 1 or `notConverged`), and never any other number.

A number that is wrong for an input of a class the contract names is a defect. The classes, and the probes that
pin them, are the frozen corpus `app/src/calculator/calculus-contract-corpus.json` (77 rows: 75 gates and 2 documented
limitations). Its expected values were derived independently, from closed forms and series evaluated with
`decimal` (`tests/calculus_contract_oracle.py`), never from running the calculator, and
`tests/test_calculus_contract_corpus.py` checks them. Inputs outside the corpus are covered only by the
documented limitations below; for them a plausible wrong number is possible.

| Code | When |
| --- | --- |
| `notConverged` | A derivative whose estimates do not settle, whose one-sided slopes disagree or diverge (corner, cusp, jump, vertical tangent), or whose function sits on an offset too large to resolve it. An integral that does not converge: an unresolved or divergent endpoint, a pole that no sample lands on, more than 300 intervals, or a node that rounds onto a limit. |
| `undefinedInInterval` | A sample strictly inside the integration interval has no value: the expression is undefined there (`invalidDomain`, `divisionByZero` or `overflow` at that sample), including an exactly representable pole found when a leaf has shrunk to a few doubles. |
| `illConditioned` | The interval has too little binary64 resolution for its position (no distinct interior samples, as for a subnormal width), a nonzero integral result is lost in final scaling, or the evaluator reports a trigonometric argument too large to be meaningful. |
| `overflow` | The integral or the derivative itself is too large to represent (the scaled calculation can succeed where its result does not fit). No infinity is ever published. |
| `limitExceeded` | More than `LIMITS.maxCalculusDepth` (4) derivatives and integrals active at once, through user functions too. |
| `budgetExceeded` | The job ran out of evaluation steps (ADR 0004: 100,000 per job, shared by every nested sample). |

Only an undefined sample is turned into `undefinedInInterval`. Every other failure inside the expression, such as
`illConditioned`, `notConverged` from a nested derivative, `unknownName` or `budgetExceeded`, keeps its own code.
A failure of a limit or of the point of a derivative keeps its own code as well. A derivative whose steps all fall
outside the function's domain (`derivative(sqrt(x),0)`) reports that sample's own failure (`invalidDomain`).

## Tolerances and conventions

* **Derivatives: 1e-8 relative** to the value. A derivative certified as zero is shown as exactly 0 (below).
* **Integrals** are judged against independent values at 1e-9, absolute or relative as the corpus marks each row
  (absolute for results of order 1, relative for scaled results); corners and jumps use 1e-8 of the integral of
  |f|. These are acceptance tests, written down separately from the internal error estimates, which only decide
  when to stop and never certify an answer.
* **Convergence of an integral** (what the implementation checks): the summed error estimate of the integrand `E`
  is at most `max(100 ε A, 1e-9 min(A, max(1, |I|)))` (each leaf's own error is floored at `50 ε Aᵢ`, and summing those floors over the leaves gives `50 ε A`;
  the aggregate floor of `100 ε A` deliberately doubles that sum, so that a sum of floors is never what keeps a
  smooth integral from converging), where `A` is the integral of `|f|` and `I` the integral;
  **and** the same samples, taken as the integrand less its value at the midpoint of the interval, have their own
  summed error at most 1e-9 of their own mass. The second test is what stops a constant offset (`20 + tan(x)`)
  from buying an allowance for an unresolved pole: the offset cancels in it.
* **Exact zero.** A result no larger than `50 ε A` (fifty units of the rounding error of the estimate; `ε` is the
  machine epsilon 2^-52 and `A` the integral of `|f|`, not fifty ulps of the result) is within the rounding error
  of its own estimate and is shown as exactly 0 (`integral(1e15*(3*x^2-1), 0, 1)`, `integral(sin(x), -pi, pi)`). Equal limits give 0 without
  sampling. Reversed limits negate the result.
* **Scaling.** Ordinates are divided by a common power of two and widths carried as a mantissa and an exponent
  before anything is differenced or summed, so a huge integrand over a subnormal width, or limits near the
  largest double, neither overflow nor underflow on the way to a representable answer
  (`integral(1/x, 1e308, 1.5e308)` is ln 1.5). A result that does not fit is `overflow`. Underflow is treated
  differently by the two operations: a **nonzero integral** that is lost, or is rounded onto the sparse
  subnormals with more than 1e-9 relative loss in the final conversion, is `illConditioned`; a **nonzero
  derivative** whose scaled value, converted back, differs from it by more than 1e-8 relative is `notConverged`
  (a derivative is an estimate that has not settled to the tolerance in the caller's units, not an interval that
  cannot be resolved), and a derivative that is certified zero is never taken from subnormal ordinates.

## Derivatives

### By the rules (#720)

A derivative is first worked out by the rules for slopes (`slope.ts` walks the expression, `jets.ts` has the numbers).
A function near a place is a *jet*: f, f', f''/2 ... there, as many as are asked for, each with a bound on its rounding error. The
letter is the jet (x, 1, 0 ...), a constant is one number. Sums, products, quotients, powers and the built-in functions
make jets from jets; a derivative inside is a jet one longer; the slope of an integral is its integrand at each bound
times the slope of the bound. Whole numbers and short binary fractions are exact, so x³ − 3x has the slope 0 at 1.

* **No answer from the rules** where they do not hold or cannot tell, within the error: abs, min, max or a condition whose
  two sides meet, floor at a whole number, a root or a power at 0, asin at ±1, a median or a spread of something that
  moves, a letter from outside in a derivative or an integral. The measured slope (below) then answers, or refuses.
* **A value that is shown** needs an error of at most 1e-11 of itself. Up to 1e-8 only its known digits are shown. It is 0 when it is no larger
  than its error and the error is at most 1e-10. Beyond that the slope is measured, and if that finds none, or 0, the known
  digits are shown when there are at least two: `f'(1.000001)` for x³ − 3x + 1 is 0.000006000003.
* **Inside an integral** an error is also small enough at 1e-12 of the steepest slope the integral has met or of
  |f| / max(1, |x|): beside a zero of f' the value of f' itself says nothing. A measured slope is allowed 1e-10 of the steepest one there.
  A place where the slope has no value, a corner, becomes a bound of two integrals, at most four times over (ruling K13).
* **For a curve** the bound is 1e-7 in the same way.

The measured slope can be fooled by an offset, which the rules do not see: `derivative(1e15+sin(x), 1)` is cos 1 (ruling K12).

### Measured

Richardson extrapolation of central differences (Ridders' method) on a ladder of steps that only shrinks.

* **Ladder.** S is the power of two at or just below `max(1, |x|)`. The steps are S/16, S/32, ... S·2^-31 (28
  rows, each a pair of samples at `x ± h`), plus one independent *pilot* pair at `S·ε^(1/3)`, where truncation
  and rounding balance. The steps really taken are `(x+h) - x` and `x - (x-h)`, so rounding of `x ± h` does not
  enter. A sample that is undefined away from `x` (a domain edge, an overflow) discards that row and everything
  before it: **nothing is carried across a gap and no step reaches out to a remote slope**. If every row misses,
  the first miss is reported (`invalidDomain` for `sqrt(x)` at 0).
* **Tables.** The same samples give three tables: the central slope `(R - L)/2h` and the two one-sided slopes
  `(R - f)/h`, `(f - L)/h`. Five consecutive rows give four extrapolation columns (exact ratios 4^j centrally,
  2^j on each side). The error of an estimate is its distance to the two estimates of the previous column, plus a
  rounding allowance `4ε·max(|R|,|L|,|f|)/h` (four times as much on a side).
* **A row qualifies** when the central estimate `d` has error at most `1e-8 |d|` **and** each one-sided estimate
  converges on its own (its error) and agrees with `d` to within 1e-6 of the local slope scale
  `max(|d|, |right slope|, |left slope|)`; **and** the two extrapolated one-sided slopes agree with each other to
  1e-6 of their own (extrapolated) size plus 8 times the rounding allowance, **and nothing for truncation**. The
  second test is separate because strong smooth curvature inflates the raw slopes the first one is measured in
  (`1e9*x^2 + abs(x) + 10*x` at 0 has one-sided slopes 9 and 11 under raw slopes of millions), and a large
  truncation spread must not be allowed to cover a gap between two sides that have each extrapolated to a
  different value (`1e10*x^2 + 1e8*abs(x)^5 + abs(x) + 10*x` at 0 extrapolates to exactly 9 and 11 with spreads
  of tens) and so hide a corner. A cusp, a corner or a jump
  fails because one side diverges or the two sides settle on different values.
* **Result.** Two adjacent qualifying rows must agree to 1e-8; the finer one is returned. A derivative whose
  estimate is no larger than its own error, with that error at most 1e-10 (absolute), is certified as exactly 0
  (`derivative(sin(x), pi/2)`); it needs both side tests too, and is never certified from subnormal ordinates, nor
  is a flat stencil (below)
  (below about 2.2e-308 a double has fewer than 53 bits, and the rounding allowance carries the absolute spacing
  2^-1074 as its floor, so `derivative(1e-320*x, 0)` is `notConverged`, not a slope with a 20% error). Rows are
  reset by every miss. The scaled result is converted back to the caller's units and must still be finite:
  `derivative(1e308*(1+2*x), 0)` is `overflow`, never an infinity. It must also survive the way back: the
  result converted to the caller's binary64 and scaled again must agree with the working-scale value to 1e-8, or the
  result is `notConverged` (`derivative(1e-300*(x/1e17), 1e17)` is 1e-317, a subnormal with 5e-7 relative
  precision, and `…x/1e25…` would be 0, however accurate the working-scale estimate was).
* **Flat stencils.** A stencil whose samples all equal `f(x)` (the pilot pair included) is believed constant only
  if **every row of the unbroken run so far was flat** (variation seen on a coarser row is not forgotten) and
  rounding of the samples could hide no slope above 1e-8, on two windows in a row: `floor(x)` at 0.5 and
  `max(x,0)` at -1 are 0, `derivative(5,1)` is 0, while `1e15 + sin(x)` (rounding hides the whole function), a
  pilot that differs from the centre, and `(1e12 + 1.1*x) - 1e12` or `(1e14 + x) - 1e14` at 1 (steps that become
  flat only after coarse rows saw the staircase) are not flat, and neither is a stencil with a subnormal ordinate
  (`derivative(1e-320*(1+x/1000), 0)` is `notConverged`, as is the derivative of the constant `1e-320`). A function that is constant only from some step on
  (`floor(x)` at 0.99) is therefore `notConverged`, not 0.
* **An offset that rounding cannot resolve** (`1e10 + x`, `1e15 + sin(x)`) fails here with `notConverged`, never with a
  plausible 0. For `1e10 + x` the value 1 would need samples hundreds of units away, and stepping outward is what
  produced the zeros of round 1, so the contract accepts 1 *or* `notConverged`. Offsets of order 1e4 relative to
  the slope scale still resolve; from about 1e5 the result is `notConverged`.
* At most `1 + 2 + 2·28 = 59` samples (the centre, the pilot pair and 28 rows of two); smooth functions settle
  much sooner (14 samples for `exp(x)` at 1, 30 for `x^1000` at 1).

## Integrals

Adaptive Gauss-Kronrod (7, 15) with the standard QUADPACK QK15 nodes and weights, bisecting worst leaf first, up to
300 leaves and 50 levels.

* **The limits are never sampled.** The interval is split at a safe midpoint `m` (sampled as an interior point:
  an undefined `m` is `undefinedInInterval`, as for `1/x` on [-1, 1]). Each of the two panels is mapped by the
  smoothstep `x = p + (q - p)·s²(3 - 2s)` and bisected in `s` on that same map, always measured from the nearer end
  of the panel so that nothing is computed as a difference of two numbers near 1. The map gives quadratic spacing
  towards the ends, so a square-root divergence becomes bounded (`integral(1/sqrt(x), 0, 1)` is 2) and a layer of
  width 1/10000 at a limit is seen before the leaf is accepted (`exp(-x)` on [0, 10000], `x^10000` on [0, 1]).
  A value at a limit has no measure: the integral is improper wherever the integrand is undefined there
  (`integral(ln(x), 0, 1)` is -1), and a jump at a limit costs nothing (`integral(floor(x), 0, 1)` is 0).
* **Error estimate** per leaf and channel: QUADPACK's `max(50 ε A, V·min(1, (200 |K - G|/V)^1.5))`, with the
  larger of the symmetric null rule `|K15 - G7|` and Fable's antisymmetric null rule
  `|Σ (wk - wg)·ξ·(g(c + hξ) - g(c - hξ))|` in place of `|K - G|`. The antisymmetric rule is what sees an
  integrand that is odd about the centre of a leaf, which the symmetric rule cannot; together with the offset-free
  diagnostic it makes `tan(x)` on [-2, 2], `20 + tan(x)` and `3 + x/(x²-1)` fail instead of cancelling.
* **Two channels.** The integrand and the integrand less its value at `m`, from the same samples. Both must meet
  their targets (above); the leaf with the largest error in the channel furthest above its target is bisected.
  The target of the second channel is never below the rounding of the sum itself: over a short range the
  integrand hardly differs from its value at `m`, and `integral(cos(x^2), 0, 0.01)` was `notConverged` for it (#720).
* **Poles.** An undefined sample inside is `undefinedInInterval`. A pole that no node lands on is closed in on until
  a leaf spans at most 128 adjacent doubles; those doubles (strictly inside the limits) are then scanned one by
  one. An undefined one is `undefinedInInterval` (`integral(1/(x-0.1), 0, 1)`), and if all are finite the integral
  is unresolved there: `notConverged`. A divergent endpoint (`1/x` on [0, 1], `1/(1-x)` on [0, 1]) never
  converges, and a node that rounds onto a limit is a failure to resolve, never an endpoint value to integrate
  (`notConverged`). Principal values are never assigned: `1/x` on [-1, 1] is `undefinedInInterval`, not 0.
* **Edge guard.** The outermost node of a leaf is a fraction of a percent of its width inside the leaf's end *in
  the parameter s* of the smoothstep map (0.43% of s for a whole panel's leaf). The map is quadratic there, so the
  physical offset is `S(0.00427) = 5.46e-5` of the panel's width, or 2.73e-5 of the interval when a panel is half
  of it; the parameter-space and the physical displacement are different numbers and only the physical one is
  the length of the gap. A jump in that gap is seen by neither rule, and a leaf that looks smooth would be
  accepted with a wrong value (`floor(x + 0.749)` on [0, 1] was 0.75 for 0.749). Before an answer is accepted,
  every leaf is therefore checked once at each of its edges, by one probe sample per edge. Any one check that
  finds a step adds its area (the residual times the physical gap, in the same scaled units) to both error
  channels of the leaf, so that the ordinary worst-first refinement resumes and narrows the gap until a node
  sees the step. Each leaf is checked once, so a smooth integral costs at most two more samples per leaf, and the
  300-leaf and 100,000-step limits are unchanged. The probe samples are strict interior points like all others.
  * **Interior edges** (between two leaves). The probe is 2^-30 of the physical edge-to-node distance inside the
    edge (the neighbouring double if rounding would put it on the edge) and is compared with the nearest nodes
    in three ways, any one of which flags a step. (1) *Variation:* its difference from the nearest node exceeds
    16 times the variation between the two nearest nodes plus 8ε of the largest ordinate. (2) *Line:* smooth
    variation can cover a step from (1) (`floor(x + 0.749) + 8*x` on [0, 1] was 4.75 for 4.749), so the residual
    from the line through the two nearest nodes, extended to the probe, exceeds 16 times the curvature the third
    node shows (the second divided difference times the product of the probe's distances from the two nodes)
    plus 8ε of the largest ordinate times `1 + 2|t|` (`t` the probe's distance from the nearest node in node
    spacings). (3) *Neville:* a quadratic, exponential or oscillating term of size 1e3 to 1e4 beside a jump of 1
    can still stay inside the line check's curvature allowance (`floor(x + 0.749) + 5000*x^2` was 1667.4167 for
    1667.4157, with the line residual 0.92 under an allowance of 1.22), so the seven nearest nodes are
    extrapolated to the probe by Neville's scheme and the probe's residual from the seven-node value must exceed
    16 times the difference between the six-node and the seven-node estimates, plus 16 times the line check's
    rounding allowance.
  * **Outer gaps** (between the outer limit and the nearest node, 2.73e-5 of the interval for `[a, b]` split in
    two halves). The limit itself is never sampled; the probe is as close to it as for an interior edge (2^-30 of the physical
    gap inside it, or the neighbouring double if rounding would put it on the limit), because a jump between the
    limit and a coarser probe (1/1024 of the gap was tried) is missed: `floor(x + 2e-8)` on [0, 1] was 0 for 2e-8.
    (a) *A
    plateau:* if the three nearest ordinates agree exactly (`floor(x + 0.00002)` on [0, 1] was 0 for 0.00002;
    `floor(x + 0.99998)` was 1 for 0.99998), the variation check (1) applies. (b) *A smooth outer gap:* if the
    six- and seven-node extrapolations agree to 1e-6 of the local spread of the seven nearest (scaled) ordinates
    from the nearest one, plus 64ε of the largest ordinate, the Neville check (3) applies,
    which catches a step beside a smooth term (`floor(x + 0.99998) + 100*x`). Where the extrapolation is not
    consistent, an outer gap is not probed, because there the integrand may be singular at the limit (`1/sqrt(x)`,
    `ln(x)`) and a comparison with an extrapolation of a diverging function would never settle. The agreement
    is measured against the spread, not the size, of the ordinates, so that a constant offset on a singular end
    (`1e8 + 1/sqrt(1-x)` is 100000002) neither makes it look consistent nor makes it give up: with the size as the
    scale, that integral was `notConverged`.
  The guards are pinned by a sweep of 999 single jumps, `floor(x + k/1000)` for k = 1 to 999 on [0, 1]
  (`calculus-guards.test.ts`), by the round-2 families `floor(x+c) + a*x` (162 cases) and `floor(x+c) +
  sin(b*x)` (60 cases), by the width × ordinate-scale sweep of `calculus-sweeps.test.ts` (widths 0.01, 1, 100;
  scales 1e-6, 1, 1e6; 90 plain, 360 each for linear, quadratic and exponential mixtures, 720 oscillatory and 36
  outer-gap, 1,926 cases in all, plus 36 outer-gap mixtures, the 36 + 4 cases of jumps within 2.7e-8 of a limit,
  the five exact reproductions of review round 3 and the three shifted singular endpoints of round 4: 2,010
  cases in that file), and by corpus rows cc75 to cc77.
* **Resolution.** If the starting grid has repeated or endpoint-rounded nodes (a subnormal width, an interval
  narrower than the spacing of its own position) the result is `illConditioned`:
  `integral(1e300, 0, 1e-320)` is a correct value or `illConditioned`, never a corrupted number. The check also
  covers the final conversion: the scaled result, converted back to the caller's binary64 and then to the working
  scale again, must agree with the unrounded one to 1e-9, or the integral is `illConditioned` (a derivative
  that fails the same round trip at 1e-8 is `notConverged`, above). A result that
  rounds onto the sparse subnormals loses more than that (`integral(1e-10, 0, 3e-314)*1e308` would be 4.9e-16 for
  3e-16).
* **Cost.** A smooth integral takes 31 samples (30 for the two panels, one for `m`) up to a few hundred, plus at
  most two edge-guard samples per leaf; the worst case is `1 + 2·15 + 298·30` = 8,971 samples, at most 1,196 guard
  samples and at most 129 for a terminal scan. That is about 41,000 evaluator steps for a four-node body, so a body
  of more than about ten nodes, or a nested calculation, reaches the shared 100,000-step budget first and returns
  `budgetExceeded`. `sin(100*x)` on [0, 10] (159 periods) takes 9,001 samples (282 leaves, 54,299
  evaluator steps with the Neville and outer-gap guards; 281 leaves and 54,082 steps at the previous head `c44dc5ba`); ten times the frequency needs more than 300 leaves and returns `notConverged`.

## Documented limitations

These are not judged by the corpus, and are listed so that a number from the calculator is read with them in mind.
For a detected failure to resolve, the calculator returns the diagnostic above; the cases below are the ones it
cannot detect.

* **Features between samples.** No sampling method can see a spike between every node, a layer much narrower than
  the first graded samples (2.73e-5 of the interval from its end when it is split in two, the physical position of the nearest node), an exact alias of an oscillation, a pole hidden by
  symmetry on every tested panel, a removable hole, or near-coincident corners. `integral(exp(-(x-300)^2), -1000, 1000)`
  returns 0 although the integral is √π, and `integral(exp(x-1e9), 0, 1e9)` returns 0 although it is 1. **Split
  the interval at a known narrow feature.**
* **A step in an outer gap where the integrand is not consistent.** A jump within about 2.7e-5 of an end of
  the interval, beside a term that the seven nearest nodes cannot extrapolate (a singular end, a large oscillation
  there), is not probed: it costs at most the step times the 2.73e-5 gap. A singular-slope end with a jump
  (`floor(x + 0.000005) + sqrt(1 - x)` on [0, 1] is 0.6666667 for 0.6666717) is the known case (R19), left to #351.
  Split the interval at the jump.
* **Finite outer resolution.** The outer probe is 2^-30 of the outer gap from the limit (approximately 2.54e-14 of the
  interval for a gap of 2.7e-5), and a jump nearer a limit than that falls between the limit and the probe:
  `integral(floor(x + 1e-14), 0, 1)` is 0 for 1e-14 (the missed area is at most the step times approximately 2.54e-14). Between
  about 1e-10 and 1e-8 of a limit the plain jump is `notConverged` or accurate (the jump is found, but its
  area is not resolved within the leaf limits for every scale: of the 36 scaled cases of
  `floor(x+2e-8)`, `floor(x+0.99999998)` and the same with `+ x`, 27 are accurate and 9 are `notConverged`),
  never silently wrong.
* **Weak singularities and weak poles.** A pole whose contribution is far below the tolerance on a much larger
  smooth term (`5 + 1e-12/x` on [0, 1]) may be reported as the smooth term's integral or as `notConverged`.
  Slowly converging improper endpoints (`1/x^0.9` on [0, 1]) report `notConverged` rather than a number.
* **Cancellation and zero.** Severe signed cancellation can exhaust the precision of the estimate, and a very small
  true residual cannot be told from zero at the roundoff floor (`50 ε A` for an integral, 1e-10 for a derivative).
* **Structure beyond 300 leaves** (more than about 160 periods of an oscillation, many jumps) is `notConverged`.
* **Derivatives that are once but not twice differentiable with the value 0** (`x*abs(x)` at 0): the central
  extrapolation cannot certify them, so they are `notConverged`; `x*exp(-abs(x))` at 0 is 1 (to 5e-9). Very weak
  corners (a slope jump below 1e-6 of the slope) cannot be told from smoothness.
* **Features invisible at the first steps**: a derivative of the form `x*exp(-1e8*x^2)` at 0 may return the derivative
  of the outer function. A derivative whose function sits on a large offset (`1e5 + sin(x)`, about 1e5 times its
  own variation, or more) is `notConverged`. Derivative values below the rounding noise of f are certified as 0 only
  when the error is below 1e-10, otherwise `notConverged`.
* **Errors already in the expression.** The calculator differentiates and integrates the function it can evaluate in
  doubles: rounding or underflow inside the scalar expression (`(1e12 + x) - 1e12`, a staircase) is part of the
  function. The contract allows its derivative to be 1 or `notConverged` and never 0. A staircase that rounds
  *consistently* defeats this: `derivative((1e12+1.001*x)-1e12, 1)` returns 1 for a true slope of 1.001 (a sweep of
  coefficients found 267 such values in 5,994 cases), because every row sees the same quantised function. Only a
  function whose scalar rounding is visible to the ladder fails; this one is a documented limitation of
  differentiating a function that is already rounded, tracked with further adversarial probing in #351.

## Resource use and responsiveness

Every sample of the expression is a cooperative evaluator walk, and the work between two samples is a bounded
constant: five rows of a small table, or one pair of Gauss-Kronrod rules and a scan of at most 300 leaves. So the
scheduler's slice limit and cancellation bound of ADR 0004 (8 ms, 50 ms) hold for calculus the same as for
arithmetic: a new request or `cancel` stops the job at its next step, and nothing it computed is published or
cached. Measured with the real clock after the Neville and outer-gap guards (Node, one job at a time; the machine was
loaded, so the figures are medians of 7 runs, with the best run in brackets): the 282-leaf `sin(100*x)` integral
(54,299 steps) had a longest stretch between two yields of 1.4 ms (0.26 ms) and a longest slice of 7.82 ms
(7.72 ms); `floor(3*x)` on [0, 2.5] (191 leaves, 36,772 steps) 0.28 ms (0.20 ms) and 7.82 ms (7.76 ms);
`floor(x+0.749)+5000*x^2` (21 leaves, 9,707 steps) 0.13 ms and 4.9 ms; the over-budget nested integral (150,746
steps) 0.35 ms (0.25 ms) and 8.00 ms (7.99 ms); across the 999 single-jump integrals the median longest slice
was 2.7 ms and the maximum 6.3 ms. A single step cannot be interrupted, so a slice can end one step past the
limit (7.99 to 8.13 ms above), and a wall-clock ceiling is therefore the slice limit plus one step, not a
guarantee.
Nesting is bounded (`LIMITS.maxCalculusDepth`) because each nested calculus call is one more generator on the call
stack. No worker is used.

## Verifying and repeating offline

Run the calculator suite with `npx --no-install vitest run src/calculator` from `app/` (the contract corpus is
`calculus-contract.test.ts`, the procedural gates `calculus-scheduling.test.ts`), and the independent Python
oracle with `uv run pytest -q tests/test_calculator_corpus.py tests/test_calculus_contract_corpus.py` from the
repository root. Neither needs the network. `calculus-contract-baseline-c394eed7.json` records what the module
returned for corpus rows cc01 to cc74 before the contract was implemented (the later rows cc75 to cc77 were added
after it and are not in it). To repeat the calculus fixtures from a clean
checkout of a pushed commit, with networking disabled, and compare the output with a run in the working tree
(`/path/to/app/node_modules` is an installed `app/node_modules`; the only step that touches the network is the
clone, which happens before the isolated run):

```sh
OUT=$(mktemp -d); SHA=$(git rev-parse HEAD)
(cd app && CALCULUS_FIXTURE_OUTPUT=$OUT/worktree.json npx --no-install vitest run src/calculator/fixture-output.test.ts)
CLEAN=$(mktemp -d) && git clone "$(git remote get-url origin)" "$CLEAN" && git -C "$CLEAN" checkout --detach "$SHA"
ln -s "$PWD/app/node_modules" "$CLEAN/app/node_modules"
(cd "$CLEAN/app" && node scripts/gen.mjs \
  && unshare -rn env CALCULUS_FIXTURE_OUTPUT=$OUT/clean.json npx --no-install vitest run src/calculator)
cmp "$OUT/worktree.json" "$OUT/clean.json" && echo identical
```

`unshare -rn` runs the tests in an empty network namespace, so any attempt to reach the network fails. Without
`unshare` (a kernel without user namespaces), disconnect the machine instead; the tests themselves open no sockets.
The fixture output covers the pinned calculus records, the examples of this document and every row of the frozen
corpus.

## Graph sampling limitations recorded in ME1.7

These limits concern the bounded numerical plot at a particular viewport. Zoom changes its sampling grid.

- Rapid oscillation around a single undefined point can alias at particular widths. Examples include `sin(1/x)` at 943 or 1,885 columns, `cos(1/x)` at 471 and 473 columns (38 roots can be listed without a caveat) and at the other widths named in `sweep.test.ts`, and `x*sin(1/x)` at 171 columns over [−1, 1]. A caveat may be absent or a single chord may cross the unresolved point. Even with a caveat, individual chords near such a point may be inaccurate.
- Very wide trigonometric plots, such as `tan(x)` at ±1e8 and `tan(x)` or `sin(x)` at ±5e8 or ±1e9, can alias or miss the small region where argument reduction is trustworthy. The ill-conditioned location uses the boundary nearest trustworthy samples when the grid finds them. A trustworthy region smaller than a column can be missed.
- At extreme amplitude or offsets, the last few bits can hide a step or make a strictly positive corner look like a touch. Examples are the 2e-15 jump in a scaled step and `100*abs(x-9)+1e-14`. Large functions drawn in the default y range can omit roots at the edge of visible steep segments, including million-scale absolute-value functions. Fitting the y range recovers the tested million-scale examples.
- The root list is capped at 32 per function. Beyond the cap, a sign-changing jump beneath the sampling residual can remain visually uncut. Unresolved locations currently summarize runs as points rather than bounding every unresolved interval.
- Sampling a derivative or an integral can fail numerically even where the exact graph is smooth. For example, `derivative(sin(x),x)` near a zero of cos and `integral(2,1,x)` near 1 can be unresolved. `derivative(x^3-3*x,x)` can exhaust the plot budget at 800 columns. The graph withholds the unavailable values.

- An extreme coordinate zoom can place a visibly steep continuous change between adjacent representable x values. For example, `nthroot(x-1,3)` over x = 1 ± 8e-10 and y = ±1e-3 can read as a break at 800 columns. The ordinary-view odd-root probes cover larger, numerically resolvable brackets.

- At some widths and scales, numerical verification can leave a gap or unresolved point around an odd-root vertical tangent. The tested seventh-root connectivity cases are in `app/src/calculator/plot/regression.test.ts`.
- Expanded multiple roots in narrow windows can show a root displaced by up to about 1e-3, with an interval that may exclude the true root. Rounding can also produce an apparent zero stretch. The two expanded-power sweeps in `app/src/calculator/plot/regression.test.ts` record this as an expected failure. [Issue #483](https://github.com/junepark678/ap-cybersecurity-prep/issues/483)
