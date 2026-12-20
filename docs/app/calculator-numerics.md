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
| `illConditioned` | The interval has too little binary64 resolution for its position (no distinct interior samples, as for a subnormal width), a nonzero result is lost in final scaling, or the evaluator reports a trigonometric argument too large to be meaningful. |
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
  (`integral(1/x, 1e308, 1.5e308)` is ln 1.5). A result that does not fit is `overflow`; a nonzero result lost
  below the smallest double is `illConditioned`.

## Derivatives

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
* **An offset that rounding cannot resolve** (`1e10 + x`, `1e15 + sin(x)`) fails with `notConverged`, never with a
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
  the length of the gap. A jump in that gap is seen by neither rule, and a leaf that looks smooth
  would be accepted with a wrong value (`floor(x + 0.749)` on [0, 1] was 0.75 for 0.749). Before an answer is
  accepted, every leaf is therefore checked once at each of its interior edges (not the outer limits, which are
  never sampled): a sample is taken 2^-30 of the edge-to-node gap inside the edge (the neighbouring double if
  rounding would put it on the edge; this is 2^-30 of the physical edge-to-node distance, not of the parameter),
  and compared with the nearest nodes in two ways. First, a difference from the nearest node above 16 times the
  variation between the two nearest nodes plus 8ε of the largest ordinate. Second, because smooth variation can
  cover a step from that comparison (`floor(x + 0.749) + 8*x` on [0, 1] was 4.75 for 4.749, and a similar
  fraction of the `floor(x+c) + a*x` and `floor(x+c) + sin(b*x)` families), the residual from the line through
  the two nearest nodes, extended to the probe: above 16 times the curvature the third node shows (the second
  divided difference times the product of the probe's distances from the two nodes) plus 8ε of the largest
  ordinate times `1 + 2|t|` (`t` the probe's distance from the nearest node in node spacings). Either one takes
  the difference to hide a step, and its area (that difference times the gap, in the same scaled units) is added to both error channels of the leaf, so
  the ordinary worst-first refinement resumes and narrows the gap until the step is seen by a node. Each leaf is
  checked once, so a smooth integral costs at most two more samples per leaf. The 300-leaf and 100,000-step limits
  are unchanged. This is pinned by a sweep of 999 single jumps, `floor(x + k/1000)` for k = 1 to 999 on [0, 1], all
  within 1e-8 of k/1000 (`calculus-guards.test.ts`), and by corpus rows cc75 to cc77.
* **Resolution.** If the starting grid has repeated or endpoint-rounded nodes (a subnormal width, an interval
  narrower than the spacing of its own position) the result is `illConditioned`:
  `integral(1e300, 0, 1e-320)` is a correct value or `illConditioned`, never a corrupted number. The check also
  covers the final conversion: the scaled result, converted back to the caller's binary64 and then to the working
  scale again, must agree with the unrounded one to 1e-9, or the result is `illConditioned`. A result that
  rounds onto the sparse subnormals loses more than that (`integral(1e-10, 0, 3e-314)*1e308` would be 4.9e-16 for
  3e-16).
* **Cost.** A smooth integral takes 31 samples (30 for the two panels, one for `m`) up to a few hundred, plus at
  most two edge-guard samples per leaf; the worst case is `1 + 2·15 + 298·30` = 8,971 samples, at most 1,196 guard
  samples and at most 129 for a terminal scan. That is about 41,000 evaluator steps for a four-node body, so a body
  of more than about ten nodes, or a nested calculation, reaches the shared 100,000-step budget first and returns
  `budgetExceeded`. `sin(100*x)` on [0, 10] (159 periods) takes about 8,900 samples (280 leaves, about 54,000
  evaluator steps); ten times the frequency needs more than 300 leaves and returns `notConverged`.

## Documented limitations

These are not judged by the corpus, and are listed so that a number from the calculator is read with them in mind.
For a detected failure to resolve, the calculator returns the diagnostic above; the cases below are the ones it
cannot detect.

* **Features between samples.** No sampling method can see a spike between every node, a layer much narrower than
  the first graded samples (2.73e-5 of the interval from its end when it is split in two, the physical position of the nearest node), an exact alias of an oscillation, a pole hidden by
  symmetry on every tested panel, a removable hole, or near-coincident corners. `integral(exp(-(x-300)^2), -1000, 1000)`
  returns 0 although the integral is √π, and `integral(exp(x-1e9), 0, 1e9)` returns 0 although it is 1. **Split
  the interval at a known narrow feature.**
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
cached. Measured with the real clock after the edge guard (Node, one job at a time, cold then warm): the 280-leaf
`sin(100*x)` integral took 53,877 steps, the longest stretch between two yields was 0.98 ms cold and 0.17 ms
warm, and the longest slice 8.01 ms cold and 7.86 ms warm; `floor(3*x)` on [0, 2.5] (191 leaves, 36,760 steps)
0.19 ms and 7.90 ms; the over-budget nested integral (150,748 steps) 0.60 ms and 7.90 ms cold, and once 1.9 ms and
8.08 ms warm (a single slow step, probably a garbage collection); across the 999 single-jump integrals the longest
slice was 5.3 ms. A single step cannot be interrupted, so a slice can end one step past the limit (8.01 to 8.08 ms
above), and a wall-clock ceiling is therefore the slice limit plus one step, not a guarantee.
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
