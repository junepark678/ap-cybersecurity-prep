# Calculator numerics: derivatives and integrals

Tolerance, precision and failure rules for `derivative(expression, at)` and `integral(expression, lower, upper)`
in the offline calculator (issue #359, ADR [0004](../decisions/0004-offline-calculator.md) sections 3 and 4). The
code is `app/src/calculator/calculus.ts`; the evaluator that samples the expression is `evaluator.ts`. The
variable is always `x`. Everything here is numerical: there is no symbolic algebra, and no result is an official
score or a claim about every input.

## What a result means

A result is a number or a failure, never both. A number is a best estimate whose error estimate met the rule
below; it is not a proof. The corpus tolerances of ADR 0004 (derivative 1e-8 relative, integral 1e-9) are what
the pinned fixtures must meet. They are not a promise for every input, and the rules below are what the code
really enforces.

| Code | When |
| --- | --- |
| `notConverged` | A derivative whose estimates do not settle or whose two one-sided slopes disagree (cusp, jump, singular point). An integral whose error estimate cannot be brought within tolerance (an unresolved singularity, too many oscillations, a divergent integrand). |
| `undefinedInInterval` | A sample strictly inside the integration interval has no value: the expression is undefined there (`invalidDomain`, `divisionByZero` or `overflow` at that sample). |
| `illConditioned` | Kept from the evaluator: a trigonometric argument too large to be meaningful, anywhere in a sample. |
| `overflow` | The integral itself is too large to represent. No infinity is ever published. |
| `limitExceeded` | Derivatives and integrals nested more than `LIMITS.maxCalculusDepth` (4) deep. |
| `budgetExceeded` | The job ran out of evaluation steps (ADR 0004: 100,000 per job). |

Only an undefined sample is turned into `undefinedInInterval`. Every other failure inside the expression, such as
`illConditioned`, `notConverged` from a nested derivative, `unknownName` or `budgetExceeded`, keeps its own code.
A derivative whose steps all fall outside the function's domain (`derivative(sqrt(x),0)`) reports that sample's own
failure (`invalidDomain`).

## Derivatives

Ridders' extrapolation of central differences (ratio 1.4, ten levels). Each table entry is judged by its own error
measure, the distance to its two neighbours plus `4 * noise / step`, where `noise` is machine epsilon times the
largest function value sampled. The best entry is the one with the least such error, and the table stops when that
error starts to grow, which is where rounding takes over.

* **Steps** start at `max(1, |x|)` and are tried first at 1, then 1/8, 1/64 ... down to 1/8^6 of that, so a
  function with features near `x` (`1/x` at 0.001) and a step that would leave the domain (`sqrt(x)` at 0.5) are
  both reached; then at 8, 64 ... 8^5 times that, so a function resting on a large offset (`1e10 + x`) gets a step
  large enough that its rounding noise does not matter.
* **Tolerance** is 1e-8 relative to `max(|d|, s)`, where `d` is the estimate and `s` is the largest slope
  `|f(x +- h) - f(x)| / h` the samples showed. `s` stands in for `|d|` where the derivative is zero (`sin` at
  pi/2), and is why the tolerance is not an unreachable relative-to-zero.
* **Agreement.** An estimate counts only when the next start step gives the same value (to 1e-6 relative), so an
  accident of one step size is not enough.
* **One-sided check.** The accepted value must agree with a Romberg estimate of the slope from each side (steps
  `h, h/2 ... h/16`, to 1e-6 relative plus eight times that estimate's own error). A cusp (`abs(x)` at 0 or at
  1e-12, or `1e9 + abs(x)` at 0) or a jump gives different slopes on the two sides and fails with `notConverged`.
  Slope jumps below 1e-6 relative cannot be told from smoothness.
* **Zero.** A value no larger than its own error estimate is shown as exactly 0 (`derivative(sin(x), pi/2)`), and a
  function that is unchanged on every sample, near and at a far distance, has the derivative 0.
* A function sitting on an offset so large that no step resolves the derivative (`1e15 + sin(x)`) fails with
  `notConverged`; it is never answered with a plausible 0.

## Integrals

Adaptive Gauss-Kronrod (7, 15) with the standard QUADPACK QK15 nodes and weights, bisecting the interval with
the largest error first, up to 300 intervals and 50 levels of bisection.

* **Precision.** The estimated error of the whole integral (the sum over intervals of `max(|K15 - G7|, 50 *
  epsilon * K15(|f|))`) must be at most **1e-9 times the integral of |f|**. The scale is the integrand's own size
  on the interval, not a fixed number: an absolute 1e-9 would accept `integral(1e-12/x, 0, 1)`, whose every
  estimate is below 1e-9, and would be unreachable for an integrand of size 1e15. For the corpus fixtures the
  integral of |f| is below 1, so this is at least as strict as the absolute 1e-9 of ADR 0004. Because the scale is
  the integral of |f|, cancellation is paid for: the answer is only as accurate as that scale allows.
* **Divergence guard.** The same samples estimate the integral of |f|, and that estimate must itself be
  resolved to 1% (`K15(|f|)` against `G7(|f|)`). Two ends cannot cancel to hide a divergence: `tan(x)` on [-2, 2]
  or `x/(x^2-1)` on [-2, 2] are odd, so their two halves sum to zero exactly, but the integral of |f| diverges and
  refinement ends in a failure. The price is that integrands with a great many sign changes (hundreds) can exhaust
  the 300 intervals and report `notConverged`; `sin(100*x)` on [0, 10] still converges.
* **Roundoff floor and zero.** A result no larger than `50 * epsilon * integral(|f|)` is within the rounding error
  of its own estimate and is shown as exactly 0 (`integral(1e15*(3*x^2-1), 0, 1)`, `integral(sin(x), -pi, pi)`).
* **Endpoints.** The Gauss-Kronrod rules never sample an interval's own ends, so a narrow feature at an end can
  hide from all fifteen samples (`exp(-x)` on [0, 10000], `x^10000` on [0, 1]). The integrand is also evaluated at
  the ends of every interval. When an end value is more than twice the largest interior sample, the interval
  counts as unresolved by `(end - largest) * half-width` and is bisected until the samples can see it.
* **A non-finite endpoint value** (the integrand is undefined or infinite exactly at an end, as `ln(x)` and `1/x`
  are at 0) is **not an error and is ignored by that check**: the integral is improper there, and only the interior
  samples decide. `integral(ln(x), 0, 1)` is -1 (to 1e-9 of 1, the integral of |ln x|), while `integral(1/x, 0, 1)`
  diverges, never converges and reports `notConverged`. Singularities that converge too slowly for 50 bisections
  (`integral(1/sqrt(x), 0, 1)`) also report `notConverged`, never a wrong number.
* **Undefined interior.** Any interior sample that is undefined, or infinite, is `undefinedInInterval` at once
  (`1/x` on [-1, 1], `ln(x)` on [-1, 1]). A pole that refinement closes in on is eventually sampled exactly and
  reported the same way (`tan(x)` on [-2, 2], `1/(x-0.1)` on [0, 1]).
* **Large numbers.** The midpoint is `lower/2 + upper/2` and the half-width `upper/2 - lower/2`, each weighted term
  is formed before it is added, and every sum is checked, so limits near 1e308 work (`integral(1/x, 1e308, 1.5e308)`
  is ln 1.5) and an integral that does not fit reports `overflow` (`integral(5e307, 0, 4)`).
* **Limits.** Equal limits give 0 without sampling; reversed limits negate the result.
* **What no sampling method can see.** A feature narrower than the spacing of the samples, away from the ends
  (a very narrow spike in the middle of the interval) is invisible to this method, as to any quadrature. It is not
  reported.

## Responsiveness

Every sample of the expression is a cooperative evaluator walk, and the work between two samples is a bounded
constant: a table of at most ten entries, or a scan of at most 300 intervals. So the scheduler's slice limit and
cancellation bound of ADR 0004 (8 ms, 50 ms) hold for calculus the same as for arithmetic: a new request or
`cancel` stops the job at its next step, and nothing it computed is published or cached. A single step cannot be
interrupted, so a slice can end one step past the limit. Steps are microseconds long; a slice that runs over in
practice contains a stall of the host (garbage collection, JIT) of its own, not a long step of the calculator.
Nesting is bounded (`LIMITS.maxCalculusDepth`) because each nested calculus call is one more generator on the
call stack; the limits, not the expression, are what are evaluated without recursion.

## Verifying and repeating offline

Run the focused suites with `npx --no-install vitest run src/calculator` from `app/`, and the independent
Python oracle with `uv run pytest -q tests/test_calculator_corpus.py` from the repository root. Neither needs
the network. To repeat the calculus fixtures from a clean checkout of a pushed commit, with networking disabled,
and compare the output with a run in the working tree (`/path/to/app/node_modules` is an installed
`app/node_modules`; the only step that touches the network is the clone, which happens before the isolated run):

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
