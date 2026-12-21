# 0004: Offline calculator

- Status: accepted (2026-12-21), issue #345
- Applies to: the optional scientific and graphing calculator and its later implementation issues
- Room: clean. Decision and corpus come from the two independent answers and their binding reconciliation; no restricted reference material was read.
- Authors: Claude Fable 5.2 and GPT-6.3 Astra answered independently; the orchestrator (Claude Opus 5.5) reconciled them.

## Summary

Build a small in-house calculator under `app/src/calculator/` with no new runtime dependency. It runs offline from the Linux x86-64 AppImage and local files. It is separate from SAT answer validation, adds no official-score claim, and never embeds a vendor service.

## 1. Implementation and dependency boundary

**Ruling.** Use TypeScript, native single-line expression inputs with keypad insertion, an interpreted Pratt parser producing an AST, and Canvas 2D plotting. Do not use a worker. Add no runtime dependency. The incremental minified JavaScript and CSS budget is at most 150 KiB, measured by #351 at release-build time.

**Reason.** One cooperative main-thread implementation works in file mode without changing CSP or qualifying a second execution path. Existing app infrastructure supplies the UI and build. The 150 KiB cap is the reconciled decision; Fable's 40 kB is an expected size, not a gate.

Use injected scheduling with computation slices no longer than 8 ms. Each request has a generation token; cancellation is observed within 50 ms and stale results are discarded. Keep offline file operation and Linux x86-64 AppImage operation. Do not embed Desmos, call its API, access the network, or execute arbitrary code.

**Candidate-library evaluation.** MathLive, math.js-class libraries and plotting frameworks were considered and not selected. Based on general knowledge, unspiked for this project, WYSIWYG math fields may inject inline styles blocked by `style-src 'self'`; some math.js-class expression evaluators use dynamic evaluation that conflicts with the no-`eval` CSP boundary, and they may include symbolic algebra outside this calculator's scope; plotting frameworks also add to the bundle-size budget. Their exact size and behavior under the app's CSP, offline file mode and WebKitGTK remain unverified. No candidate was spiked or measured. The in-house implementation keeps the agreed 150 KiB incremental minified JS/CSS cap.

**Reproducible corpus verification.** Run `uv run pytest -q tests/test_calculator_corpus.py`. To repeat from a clean clone with networking disabled, run `git clone https://github.com/junepark678/ap-cybersecurity-prep.git /tmp/ap-cybersecurity-prep-clean`, then `cd /tmp/ap-cybersecurity-prep-clean`, then `unshare -rn uv run --offline --locked pytest -q tests/test_calculator_corpus.py`.

## 2. Inputs, syntax and limits

**Ruling.** Inputs are editable plain-text rows with keypad insertion. Support decimal and scientific notation; `+ - * / ^`; parentheses; implicit multiplication at multiplication precedence; constants `pi`, `e`; variable `x`; calls `sqrt`, `nthroot`, `abs`, `exp`, `ln`, `log`, `sin`, `cos`, `tan`, `asin`, `acos`, `atan`, `floor`, `min`, `max`; factorial `!`; and single-argument definitions `f(x)=...`. Powers are right-associative and bind tighter than unary minus (`-2^2` is `-4`). Literal rational exponents with odd denominators take the real root. Support radians and degrees, row references and topological recomputation; reject dependency cycles.

**Reason.** This union preserves the reconciled Fable function/token list and Astra's angle, variable and dependency behavior while pinning precedence and real odd roots for portable fixtures.

Limits are 32 rows, 512 characters per row, 256 syntax nodes per row, nesting depth 32 and 100,000 evaluation steps per job. Limit failures use `limitExceeded` or `budgetExceeded` as applicable. At most four calculus bodies (`derivative`, `integral`) may be active at once, including through user functions; exceeding this bound returns `limitExceeded` (amendment, #359). The syntax-depth limit stays 32 and the 100,000 evaluation-step budget is shared by every sample of every nested body.

## 3. Values, diagnostics and numerical behavior

**Ruling.** An operation returns either a value or `{code, span}`, never both. Supported codes are `syntax`, `unknownName`, `arity`, `limitExceeded`, `invalidDomain`, `divisionByZero`, `overflow`, `noRoot`, `notConverged`, `undefinedInInterval`, `illConditioned`, `insufficientData`, `budgetExceeded`, and `cycle`.

**Reason.** Explicit failures prevent partial, stale or misleading numbers from looking valid. Spans anchor syntax and expression diagnostics; numerical errors may omit a span.

Use bisection for bracketed simple roots and reject brackets that indicate a pole or growing absolute residual as they shrink. Find tangent roots by extremum search on absolute residual and accept only when the residual meets tolerance. Use golden-section extrema, Ridders extrapolation with independently convergent one-sided estimates, adaptive G7K15 integration, and centered/scaled QR regression. Exponential regression is linear regression on `ln(y)` and requires positive responses. Reject derivatives at corners, cusps, jumps and vertical tangents, and rank-deficient fits. The precision rules the calculus implementation enforces, its reliability contract and limitations, and how to repeat its fixtures offline, are in [calculator numerics](../app/calculator-numerics.md).

Corpus tolerances are elementary values: 1e-12 relative; simple root coordinate: 1e-8; tangent root coordinate: 1e-6 and residual 1e-8; extremum coordinate: 1e-6; derivative: 1e-8 relative; integral and regression: 1e-9. These are fixture acceptance tolerances, not claims about every input. For calculus the scaling and zero conventions are documented in the numerics document and the frozen contract corpus (`app/src/calculator/calculus-contract-corpus.json`, checked by `tests/test_calculus_contract_corpus.py`): an integral converges when its summed error estimate is at most max(100 ε ∫|f|, 1e-9 min(∫|f|, max(1, |I|))) (ε is the double-precision machine epsilon) and its offset-free diagnostic converges to 1e-9 of its own mass; a result no larger than 50 ε ∫|f| (fifty units of the rounding error of the estimate, not fifty ulps of the result) is exactly 0; a derivative certified as zero is exactly 0; fixture derivatives keep 1e-8 relative. Fixture integrals keep their 1e-9 absolute or relative acceptance tests, with these frozen exceptions for integrands that are not smooth, recorded per row in the corpus: jumps use 1e-8 relative (`floor(3*x)` on [0, 2.5] and `floor(x+0.749)` on [0, 1], with and without a smooth term), `floor(x)` on [0, 2.5] 2e-8 absolute, `abs(x-1)` on [0, 3] 2.5e-8 absolute, `1/sqrt(1-x^2)` on [0, 1] (a square-root endpoint singularity, the value π/2) 1.6e-8 absolute, `sin(x)/x` on [0, π] 1.9e-9 absolute, and `exp(-x^2)` on [-1000, 1000] 1.8e-9 absolute. A leaf is also checked once, before an answer is accepted, at its interior edges (a sample just inside each edge compared with the nearest node), because the nodes of a Gauss-Kronrod rule stop short of the ends of their leaf and a jump in that gap would otherwise be missed.

**Amendment (#359, 2026-12-21): the calculus contract.** Numerical derivatives use Ridders-style extrapolation on a step ladder that only shrinks; the central estimate and each one-sided estimate must converge on their own and agree, and no step bridges a gap in the domain. Adaptive G7K15 may use a change of variables, and only strict interior points are quadrature samples; the integration limits are never sampled. An undefined interior sample (`invalidDomain`, `divisionByZero` or `overflow`) fails with `undefinedInInterval`. A convergent improper limit at either end is allowed, so the integrand need not be defined there; an unresolved or divergent endpoint, a pole that no sample lands on, or exhausted refinement fails with `notConverged`. A Cauchy principal value is never assigned, and nothing returns a partial sum. Failures of any other kind (a trigonometric argument too large, a nested failure, a step budget, `illConditioned` from inadequate binary64 resolution) keep their own code. No result is ever a number that the contract does not allow: for each frozen probe it is the required value, a required failure, or one enumerated alternative.

This replaces the earlier blanket wording "any non-finite sample fails" and "reject singular integrals", which contradicted improper integrals such as `integral(ln(x),0,1)`, supported since #359 round 1.

## 4. Plotting, responsiveness and failures

**Ruling.** Plot on Canvas 2D, sampling by pixel column and refining roots by bisection. Poles, jumps and undefined samples create separate segments or gaps; never draw a bridge across an undefined point. Provisional responsiveness targets are keyboard feedback under 50 ms, graph refresh under 250 ms, and cancellation within 50 ms.

**Reason.** A visible gap communicates undefined regions and avoids false continuity. Targets remain provisional until #351 measures them on the AppImage.

For roots, report `noRoot` when a valid root cannot be established; do not treat a pole as a crossing. For calculus, report `notConverged` for an unresolved derivative or an integral that does not converge, `undefinedInInterval` for an undefined or non-finite integral sample strictly inside the interval, and `illConditioned` when the abscissa has too little binary64 resolution for the interval. For regression, report `insufficientData` when there are too few distinct abscissas and `illConditioned` when the fit is rank deficient or unstable. No failed operation may leave a prior value presented as current.

**Amendment (#348): graph step budget, root checking and saved tables.** The 100,000 evaluation steps of section 2 are per job; a graph job is several functions, so the budget is split:

- `LIMITS.plotFunctionSteps` = 100,000 for one function and `LIMITS.plotJobSteps` = 200,000 for the whole job (`app/src/calculator/limits.ts`). The job's steps are shared out evenly, not in row order: each function is granted the smaller of 100,000 and an equal share of what is left (the remaining steps divided by the functions still to draw), and what a function does not spend flows on to the ones after it, so a costly row early in the list cannot leave a plain one at the end with nothing. A function that needs more than its grant is drawn from what it was given when its column samples fit, with the places it did not settle flagged as unresolved and nothing drawn across them, and reported `budgetExceeded` when they do not. A function the audited columns show cannot be followed (`sin(5000x)`) stops there: it is `coarse`, draws nothing, lists no root or break, and costs little. A table job shares one `LIMITS.maxSteps` for the whole table, and the definitions of named rows have their own `LIMITS.maxSteps`; the trace reads its value in a cancellable job of its own, with the same slices. A step is a node visit, the unit the evaluator counts; the scheduler yields about 1.5 times as often.
- A function spends 70 percent of its steps on sampling and refining by column, worst interval first, and the rest on checking sign changes. Smooth intervals far outside the view cost nothing.
- A sign change is a root only when bisection closes the bracket (under 2^-36 of a column, or adjacent doubles) with |f| at both ends below a thousandth of a pixel of height, an absolute size and not a share of what an end was. A pole (|f| grows as the bracket shrinks) or a jump (the step between the ends does not fall at least as the fifth root of the bracket, measured against the step the search started with, however small the step is; a step that stays within a factor of two over the last six halvings is a break too, once the values well to each side of the bracket stay within a quarter of the step of the ends beside them, which a multiple root's rounding noise does not) ends the piece and is a break, rejected before any root is returned; the root is the end of the final bracket, never an earlier sample, so `1/x` over a view of thousands never lists 0 as a root and `floor(x) - 1e-7` never lists 1. A sign change the budget could not settle is withheld, not drawn as a chord, and its place is listed as unresolved; a curve that touches zero without crossing (`(x - 1)^2`) is found by extremum search on |f| (when the search collapses with two tied best samples it also tries their midpoint) and listed as a root when |f| is zero there, or reaches zero to within what the values on each side leave over: |f| is read at 32, 64 and 96 spacings of doubles each side of the minimum, the line through the nearest two of each side is carried back to the minimum, and the mean of the two must be at most three times how far the third samples lie from their lines plus 16 rounding errors (16 * 2^-52) of the largest value read, so `(x - 1)^2 + 0.0001` and `3 |x - 9| + 1e-14` are never touches, `|x^2 - 2|` is, and no tolerance in a root, a break or a touch has a size of its own: a function times a constant, on a view times the same constant, lists the same roots, breaks and pieces; a root, touching root or zero stretch is reported at the nearest column unit (a tenth of a column or finer, 0 included) only when f at that value meets the same rule, so `tan(x)` reads 0 and `1e8 (x - 1e-11)` keeps its root; a run of exact zeros is reported as a stretch, not as a root. An interval the budget could not resolve is never declared a break, and the interval next to an undefined x is refined like any other and looked at off-centre (at fractions that are neither halvings nor the golden ratio too) before it is believed; a place where the function exists but cannot be trusted (`illConditioned`, as for a trig argument beyond 2^20 pi / 2) is listed as unresolved, one entry for each run of them; an interval the budget could not refine is drawn as no edge at all (the piece ends before it and starts after it), and a sign change across one is checked in the second pass; a curve with such a place is never described as having a complete list of roots, or as having none. A curve the sampling cannot follow at all (`tan(x)` over 1e8) says so and lists no roots or breaks.
- Saved graph state is `{viewport, tables}`; the graph owns `tables[0]` and keeps the rest as given.

Measured on the development machine (Node, warm, 800 columns; times are for the whole job, two runs): three typical functions (one of them `tan(x)`) about 34,000 scheduler steps and 51 to 56 ms; 8 typical functions about 54,000 steps and 55 to 69 ms; 8 functions of `1/sin(x)` over x from -1000 to 1000 about 105,000 steps and 53 to 65 ms; 4 and 8 functions of `sin(5000x)` about 30,000 and 56,000 steps and 14 to 30 ms, because a curve that is too fine to read is recognised by its audit trial and stops early (nothing is drawn, and the legend says so). An earlier version allowed 1,500,000 steps per function and took 1.5 s on a cold start for four `sin(5000x)`. Slices stay within 8 ms and cancellation within 50 ms by the simulated-clock tests in `jobs.test.ts` and by the counted-clock tests in `e2e/graph.spec.ts`; the AppImage measurement remains #351's.

**Amendment (#349): points in the view, and the graph in the calculator tool.** The graph lists the roots, intersections, local maxima and minima and domain endpoints that lie in the view. Every point is found numerically and checked before it is listed (`app/src/calculator/plot/points.ts`). There is no symbolic algebra, and the sampler's tolerances are unchanged (they are #351's).

- Roots are the sampler's own: its bisected sign changes and its touches. They are not derived again. Each one is checked again: f must have a value there and |f| must be under the sampler's root bar. The root is then polished until |f| is within the rounding noise of zero. A break is never a root, because the sampler has already rejected it.
- Two roots closer than a column can look like one root, or like none, to the sampler (`x^2 - 0.0001` at the calculator's default size, where a column is 0.062 wide). So each turn of the curve is searched for its top. Where the top is clear of zero on one side and a sample beside it is on the other, a root must lie between them. If none is listed there, it is found by bisection and checked like any other root. Where that check fails, the place is reported as unresolved. A root is never dropped silently.
- Intersections of f and g are the roots of h = f - g, sampled by the same sampler over the same view and size, so a pole or a jump of either function is a break of h and never an intersection. The turns of h are searched for close crossings in the same way. Intersections are found between every pair of the first 8 drawn functions (28 pairs). When more functions are drawn, the panel says so.
- An intersection is listed only where f and g both have a value, at the x that was found and at the x as printed. Its y must also be known to within a pixel. Where both functions run to infinity together (`1/(x - 1)` and `1/(x - 1) + x - 1`), h can still cross zero, but there is no meeting point, so the place is reported in words instead.
- Two rows can be the same curve computed two ways, so their values differ only by rounding. Examples: `x` and `(x + 0.1) - 0.1`; `cos(x)` and `sin(pi/2 - x)`; `(x + 1)^2` and `x^2 + 2x + 1`; `sin(x)^2 + cos(x)^2` and `1`; a fitted curve and the row it fits exactly (#460 review, rounds 3 to 5). There, f - g is a scatter of zeros and units in the last place, and each of its sign changes and turns is rounding, not a crossing.
  - Every row reports a bound on its own rounding at x, through running error analysis to first order (`plot/rounding.ts`, #460 review, round 5). Each value the evaluation works with carries a bound on its error. A literal or a constant starts with half a unit of its own rounding, x starts exact, and a value another row defines starts with that row's own bound. Each operation carries its operands' errors through its partial derivatives and adds one unit (2^-52) of its own result. A unit is twice what a correctly rounded operation loses, so a library function within an ulp is covered too. An operation that cannot round adds nothing: a sign, `abs` and `floor` are exact, and `min` and `max` return one of their arguments unchanged with that argument's error. Below 1, `max(1, x)` is the exact 1, so `floor(max(1, x))` there is exact, and a line a millionth off it still crosses it at 1/2. Where another argument is within both errors of the one returned, either may be the exact pick, and the larger error is kept.
  - The bound therefore covers the rounding of every internal argument, not only of the output. `sin(pi/2 - x)` near a zero of cos carries the rounding of pi/2 and of the subtraction, which is far larger than its value there. Near x = -1, `x^2 + 2x + 1` carries the rounding of terms near 1.
  - A fitted curve reports 16 units of the size of the terms it sums at x, plus the rows' largest |y|. Its coefficients come out of sums over the rows, so their rounding is smooth and relative to those terms, not to its value.
  - A row with a derivative or an integral in it gives no bound: those are numeric, with errors of their own. Neither does a place where the row has no value, or where first order says nothing: the factorial of an inexact number, a negative base to an inexact power, or `asin` or `acos` of an inexact 1 or -1. A root at an inexact 0 does have a bound, though its slope there is infinite: `sqrt` of a value within e of 0 is within sqrt(e) of 0, and `nthroot` of index n within the nth root of e. At x = 0, `sqrt((x + 0.1) - 0.1)` is bounded by about 6.7e-9.
  - Some runs of samples are checked against rounding: three or more samples of one piece across more than a column, all within the root bar or within the rows' bound, and not all exactly zero. A sample above the root bar is in a run only beside one within it, and only when the bound covers it: within an ulp of the hole of `(x^2 - 0.01)/(x - 0.1)`, the value is off by about 1e-3. The sampler can cut a piece at a sign change of the scatter that it cannot bisect, ending one piece and starting the next at the same sample; such pieces are joined first.
  - Each sample is judged on its own, against the rounding where it is, never against noise measured elsewhere. It is rounding when it is exactly zero, or when its value is within 2 times the bound of its rows there, summed (f and g for f - g). The factor allows for second-order terms. At 2,001 x across the view the bound alone covers every difference of the typed identities above (`rounding.test.ts`).
  - Where no row gives a bound, a sample is rounding when f - g wanders there by as much as its value: at one of the spacings `noiseAt` uses, 8 times the residual of a quadratic through seven values reaches |f - g|. Only a run where one of 9 evenly spaced samples wanders is looked at that way. The samples at the ends of a piece cut by a break are not asked: next to a jump, values wander by the jump.
  - Three or more rounding samples in a row, across more than a column, form a band. If the samples just outside it are not rounding and have opposite signs, the curves cross once in it, as far as rounding can tell. That is one intersection, placed anywhere between those two samples.
  - Otherwise the rows are equal across the band, and the panel says so as one stretch: `y1 and Fitted curve are equal from x = -10 to 10`. Each end lies between the last sample that is not rounding and the first that is, or exactly at the edge of the view.
  - Two such stretches that run up to a break from both sides, less than a column apart, are one stretch: a hole or pole both rows share, such as `(x^2 - 1)/(x - 1)` and `x + 1` at 1, or `tan(x)` and `sin(x)/cos(x)` at 90 degrees. The answer is then the same whether or not a sample falls on that x. A wider stretch where neither row has a value keeps the two stretches apart (`sqrt(x^2 - 1)` twice). A stretch is said once, and every x of it, exact ones included, is covered: an end of a domain inside it is no point of its own.
  - A single function that is zero only to within rounding is said the same way, judged by its own bound: `sin(x)^2 + cos(x)^2 - 1`, and `(x + 0.1) - 0.1 - x`.
  - A small value far above its own rounding is not zero. `e^(-2x^2)` at x = 5 is 1.9e-22 with a bound near 1e-35, so it has no stretch of zeros, and `e^(-2x^2) sin(x)` keeps its roots at +/-2 pi and +/-3 pi. `x` and `x + 1e-6`, and `sin(x)` and `sin(x) + 1e-4`, neither meet nor are equal. `sin(x)` and `x - x^3/6 + x^5/120` cross once, at 0. A fitted line a hair off y = x crosses it once, at 5/3.
  - Limit: at 800 by 400, the difference of `cos(2x)` and `1 - 2sin(x)^2`, or of `cos(2x)` and `2cos(x)^2 - 1`, spends all or nearly all of the pair's step budget in the sampler, which bisects the sign changes of their rounding before any point is looked at. The budget then runs out either in the sampler or in the rounding pass that follows it. For `1 - 2sin(x)^2` the sampler leaves none of the 100,000 steps and also reports a place it could not resolve near 9.99. For `2cos(x)^2 - 1` it leaves 532, which the rounding pass uses up. The panel says the search is unfinished, as it did before #460. At 321 by 199 both are one stretch, and so is `sin(2x)` and `2sin(x)cos(x)` at both sizes.
- An extremum is bracketed by a sign change in the forward differences of the drawn samples of one piece, never across a break, and refined by golden-section search on f (at most 96 probes). It is kept only when its value stands clear of the rounding noise on both sides, against at least one of the 4 nearest samples on each side and against the ends of the bracket.
  - A neighbour that passes the top beyond the noise is where the extremum really is, so the check moves there, up to 16 times. The search can stop one double short of the best point: `(x - 5)^2` at 4.999999999999999.
  - A point at the edge of the view or at a break is not an extremum.
  - A turn that is level for 3 or more equal samples spanning more than a column is described in words (a level maximum or minimum from x to x) instead of being listed.
  - At most 32 extrema are listed per function.
- An endpoint is either a break where f has a value on one side only, or an edge of the view where the domain ends exactly there. Such an edge is bisected to adjacent doubles and is kept only when f approaches a finite value. So `sqrt(x)` has an endpoint at 0, but `ln(x)` does not.
  - An endpoint where f is zero is a root too: `sqrt(4 - x^2)` at ±2.
  - An end of the domain of f - g where it is zero is an intersection: `sqrt(x - 1)` and `x - 1` at 1.
  - An end printed to the nearest digit can fall just outside the domain. It is then printed one unit inward: `sqrt(3 - x^2)` ends at 1.73205080756, not 1.73205080757.
- Every point is listed only where each function it names has a value, both at the x that was found and at the x as printed.
  - A hole is reported in words, never as a point. Examples are `(x^2 - 1)/(x - 1) - 2` at 1 and `sin(x)/x` at 0.
  - So is an open end of a domain, such as `x ln(x)` at 0.
  - This cannot catch a hole at an x that is not printed exactly, such as one at π (`(x^2 - pi^2)/(x - pi)`). There the point is listed with only the few digits the noise allows.
- The ends of a stretch where f is exactly zero, or level at an extreme, are found by bisection to adjacent doubles. They are printed with the digits that search supports, never taken from where the samples happened to fall. So `floor(x)/100` is zero from 0 to 1, and `max(1, x^2)` is level from -1 to 1.
- Rounding noise is measured, not assumed. A quadratic is fitted through seven values at each of several spacings, from 4 units in the last place up to 2^-20 of a column. The noise is 4 times the largest residual, and never less than 16 rounding errors of the values themselves.
- Each coordinate carries the half-width that its residual and bracket justify. It is printed with the legend's `formatNumber`, with the last digit in the place of the smallest power of ten at or above that half-width, and never more than 12 significant digits (`honestText`).
- Points are listed by x as printed, then by kind (root, intersection, maximum, minimum, endpoint), then by row. Anything that cannot be listed as a point is reported in words, never as a partial result:
  - a row that is not drawn, with its failure;
  - a curve too fine to read;
  - an unresolved place;
  - a stretch of exact zeros;
  - a level turn;
  - more points than are listed;
  - a sign change rejected by the check;
  - a place a function has no value at (a hole, or an open end);
  - a task the budget did not finish;
  - the pair limit.
- The legend's roots and the Previous root and Next root buttons use the same checked roots as the points list. Until the points are found, the legend says it is checking the roots and the buttons say to try again. A root reached with the buttons is chosen as a point.
- `LIMITS.pointsJobSteps` = 600,000 steps for one points job. The job starts only after the plot job has finished for the same view and size. Every graph job (plot, points, table, trace) is started and cancelled in a layout effect, in the same task as the render that changes its view or rows. A passive effect would wait for the next frame, and the old points search would keep running and be counted in the next redraw's time; Astra's review saw that. The steps are shared out like the plot job's: each function and each pair is granted the smaller of `LIMITS.plotFunctionSteps` and an equal share of what is left. A task that runs out keeps the points it has already verified, and the panel says it is unfinished.
- The points are a list box: one tab stop after the trace controls, with `aria-activedescendant`, arrow keys, Home and End, and selection that follows focus. A filter selects one kind of point. A marker can also be chosen with the pointer, within 10 px. Choosing a point moves the trace there, and the readout says what the point is.
- The production calculator draws the graph (G5 of the PR #455 review). In graphing mode the workspace draws `GraphPanel` from the store's rows, angle and saved `{viewport, tables}`.
  - The store's `setPlotState` saves the view and the graph's table of values, `tables[0]`. Changing them is not an undo step, and undo and redo keep the view. The entries after the first, the paired data of #375, change only through `setFitTable`, which is an undo step.
  - The paired-data table of #375 is drawn above this graph in graphing mode. The graph draws its data points and its fitted curve. The fitted curve is a function like any row: it is in the legend, the trace can follow it, and its roots, extrema and intersections with the rows are found and checked as points.
  - A row drawn as a function reads "Graphed as y1". It is not counted as an error and is not added to history.
  - In a plan sitting the stores read and write the attempt's own `tools.calculator` (#350), so the plot is kept through leaving, resuming, export and import. The calculator lab keeps its own stores in local storage.
  - The tool's `graphPanel` option is kept as an override for tests and gallery labs. The calculator lab and the plan sitting's test harness draw the production graph.

`app/src/calculator/plot/points-corpus.json` pins 69 views with closed forms and derivations written by hand, including one malformed row. 32 of them are at the calculator's own size, 321 by 199. The 29 added in #460 review round 5 are the battery of rows equal to within rounding, and of rows that are not, each at both sizes. Their notes pin the ends of each stretch and the place of each gap. `points.corpus.test.ts` checks that every point claims no more than it knows. `tests/test_graph_points_corpus.py` checks the same records independently: it uses 60-digit `decimal` arithmetic, verifies the defining property of each point, and scans 200,000 samples per view for any point that was missed.

Measured on the development machine (Node, warm, 800 columns, unsliced; three runs each):

| Functions | Steps | Time |
| --- | --- | --- |
| `x^2 - 2` and `x` | about 9,600 | 8 to 14 ms |
| `x^2 - 2`, `sin(x)` and `tan(x)` | about 59,000 | 43 to 51 ms |
| 8 typical functions (36 tasks, 97 points) | about 351,000 | 203 to 253 ms |
| `1/x`, `tan(x)` and `1/(x - 2)^2` | about 86,000 | 52 to 58 ms |

In every case the plot is drawn first, and the list follows. With the search for close roots added, 8 typical functions went from about 304,000 steps to 351,000.

In the graph lab's counted-clock test, a redraw of `1/x`, `tan(x)` and `1/(x - 2)^2` reads 29,172 to 34,493 times, the same in both browsers. The limit is 50,000, which is 250 ms. Reads past 50,000 came from the previous view's points search, which ran until the next frame.

**Amendment (#376): relations, inequalities and systems.** The graph draws equations and inequalities in x and y as well as functions of x (`app/src/calculator/plot/relation.ts`). Every boundary and region is found numerically, as functions are. There is no symbolic algebra, and nothing is solved for y.

- Grammar. `<`, `<=`, `>`, `>=` and `=` compare two whole expressions and bind looser than all arithmetic. They are parsed in one place, `parseComparison` in `parser.ts`, which a later syntax with conditions (#363) will read. A row that starts `name =` stays a definition, so `a = 2` and `y = 2x + 1` keep their meaning in every view: beside `y = 2`, `f(x) = x + y` is x + 2 in the graph too. The graph also draws a definition of `x` or `y` as the equation it is (`relationOf` in `ast.ts`). A call of a built-in function is never a definition head, so `abs(x) = y` and `sqrt(x + 1) = y` are relations, as `y = abs(x)` is. Any other comparison is a row of kind `relation`. It has no single value, so the scientific calculator reports a syntax failure at its operator, and the graph draws it.
- Forms (`classifyRelation` in `plot/compile.ts`).
  - `y op f(x)`, with no y in f and either way round, is f with a side. It is sampled, traced, tabulated and searched for points like any function, and its region runs from each drawn piece to the edge of the view.
  - `x op g(y)`, with no x in g, is sampled the same way with the view turned on its side, one sample per pixel row, so `x = 3` falls on its exact column.
  - Anything else in x and y is implicit: F = left - right, compared with 0.
  - A chain (`1 < x < 3`) and a comparison with neither x nor y are not drawn. The legend says why for each, and the canvas label still names the row.
- Implicit relations.
  - F is evaluated on a grid at the finest spacing in `RELATIONS.gridPx` (4 to 32 pixels) whose points fit in 60 percent of the relation's steps. The rest of the steps refine crossings.
  - Every grid edge whose ends differ, in sign or in having a value at all, is bisected to a 64th of the edge, at most 12 times. A sign change joins the curve only when |F| at the closed bracket is at most a third of |F| at the edge's ends. Otherwise it is a pole or a jump: an edge of the region, never part of the curve. A cell whose corners alternate is settled by its centre.
  - When a boundary crosses more than a quarter of the cells, the relation is `coarse`: nothing is drawn, and the legend says so.
  - The legend always gives the grid spacing and two limits: a part smaller than a cell can be missed, and so can a curve where the two sides touch without crossing. F does not change sign there, so such a curve is drawn only through grid points where F is exactly 0: `(x - y)^2 = 0` is drawn, but `(x - y - 0.0123)^2 = 0` is not.
  - Steps come from the plot job's shared budget, as for functions (#348 amendment above). Crossings left unchecked when the steps run out are left out of the boundary, and the legend says so.
  - Known limit: the shrinking of |F| alone can accept a jump of a step function as a crossing, so an implicit relation built on a step function can draw spurious segments at its jumps (`floor(x) + 5x = -0.5` draws a false vertical line at x = 0).
- Drawing and cues.
  - A strict boundary is dashed (7 pixels on, 5 off) and an inclusive one is solid, 2.5 pixels wide, whatever the row's own dash. The row keeps its colour.
  - A region is tinted at 10 percent and hatched with lines 9 pixels apart, at an angle set by its row: 45, 135, 0, 90, 22.5, 112.5, 67.5 and 157.5 degrees for the first eight rows. Where regions overlap, their hatching crosses.
  - The legend says the side, the hatch direction and whether the boundary is included, and its swatch draws the same hatch and boundary.
  - Under `prefers-contrast: more` there is no tint, and the hatch is solid and thicker. Under `forced-colors: active` the canvas draws only in the system's text colour on its canvas colour, read from the canvas's computed style.
  - Dash and hatch angle carry the meaning, never colour alone.
- Systems. With two or more shaded rows, a separate overlap job runs once the drawing for the view is in, within `LIMITS.maxSteps`.
  - It reads what was drawn on a lattice 4 pixels apart and takes the lattice point deepest inside every region.
  - It moves that point to the roundest coordinates nearby and checks every row there by evaluation. A point that passes is printed as an example in the panel.
  - When no lattice point lies in all the regions, the panel says only that sampling at that spacing found none in this view. Regions that touch along a boundary (`x^2 + y^2 <= 4` and `y >= 2` at (0, 2), `x >= 2` and `x <= 2`) or meet in a strip narrower than the lattice can still share points, so it never says they do not overlap, and suggests zooming in or out.
- Points (#349 amendment above).
  - A relation meets a function f where h(x) = F(x, f(x)) is zero, and meets the x axis where F(x, 0) is zero.
  - A relation `x = g(y)` meets any other relation where F(g(y), y) is zero, searched along y.
  - h goes through the same sampler, root checks and rounding rules as f - g, so a pole or a jump is never a point.
  - Two relations of which neither is `x = g(y)` (two circles) are not searched for where they meet, and the panel says so for that pair.
  - A point on a relation can be chosen and read like any other. Only a relation of form `y op f(x)` is traced.
- Pinned cases.
  - `app/src/calculator/plot/relations-corpus.json` pins 16 views with points, inside and outside samples, notes and overlap outcomes, all derived by hand.
  - They include a vertical line, a circle and a line, a tangent at two sizes, sideways parabolas, strict and inclusive half-planes, a triangle system, a parallel (empty) system, regions that only touch, nested discs, domain-clipped regions, a narrow strip at 325 columns (where the grid's last cell is short) and unsupported rows.
  - `relations.corpus.test.ts` checks the app against them, and checks that each drawn boundary lies within a pixel of the true curve.
  - `tests/test_graph_relations_corpus.py` checks the same records independently, in 60-digit `decimal`, and scans each view for points the fixture missed.

Measured on the development machine (Node, warm, 800 columns by 400 pixels, view -10 to 10 on both axes, unsliced; three runs each). Plot, points and overlap are separate jobs, run one after another.

| Rows | Plot steps | Plot time | Points steps | Points time | Overlap |
| --- | --- | --- | --- | --- | --- |
| `x = 3` and `y = x^2 - 4` | 7,968 | 2 to 3 ms | 12,752 | 5 to 6 ms | none |
| `x^2 + y^2 = 25` and `y = x + 1` | 71,827 | 20 ms | 30,328 | 10 ms | none |
| `y < 2x + 1` and `y >= -x - 2` | 13,561 | 3 to 4 ms | 15,357 | 5 to 6 ms | 213 steps, 1 to 3 ms |
| `y <= -0.5x + 4`, `y > x - 2` and `x >= -3` | 15,515 | 4 to 5 ms | 39,769 | 15 ms | 216 steps, 2 ms |
| `x^2 + y^2 <= 25` and `x^2 + y^2 < 4` (8-pixel grid) | 128,587 | 25 to 29 ms | 25,234 | 7 to 9 ms | 222 steps, 1 ms |
| 8 mixed: 4 implicit (16-, 10- and 5-pixel grids), 1 along y, 3 of form y | 178,403 | 43 to 59 ms | 483,963 | 146 to 193 ms | 100 steps, 1 to 2 ms |

The function sets of this section and of the #349 table take the same number of steps as on main (1e8a283c), plot and points. Measured in one process with main's modules, alternating runs, the points times for `x^2 - 2`, `sin(x)` and `tan(x)`, for 8 typical functions, and for `1/x`, `tan(x)` and `1/(x - 2)^2` have medians of 27, 238 and 35 ms against main's 31, 230 and 33 ms. That is within run-to-run noise.

## 5. Font, state and access

**Ruling.** Reuse `app/src/assets/fonts/noto-sans-math/noto-sans-math-latin-400-normal.woff2` and its adjacent `OFL.txt`; add no font or other dependency notice. If the math font or an individual glyph fails, retain usable ASCII syntax and labels (`sqrt`, `pi`, `<=`). Store `{v:1, angle, mode, expressions:[{id,text,visible}], viewport, tables}` in the attempt's `tools.calculator`; persist source text and recompute derived values. An unknown state version resets with a notice.

**Reason.** The font is already vendored with its OFL notice, and ASCII input keeps the calculator usable when fonts do not load. Versioned source-only state is portable and deterministic.

On expiry or loss of calculator access, hide the calculator and cancel active work immediately. Apply the exam profile's reset policy on entry. Calculator state and execution remain outside SAT answer grammar and answer validation. Enforce import separation in both directions between `app/src/calculator/` and the SAT answer grammar (#372). Provide no copy-to-answer control.

**In a sitting (#350).** The frame draws the Calculator from the part's tools (`partTools`) and nothing else, so a part whose mode is `off`, and every legacy Cybersecurity sitting (DEC-15), has no Calculator button, panel or focus stop.
- **State.** Each change is a `calculator` edit of the plan session, saved, exported and imported with the responses. A refused change shows the sitting's refused-edit warning.
- **Stores.** The stores are keyed by attempt and part. Each part reads the state after the session has applied `onEnter`: a `clear` part starts empty, and a `keep` part continues from the part before. A part whose mode is `off` keeps the state untouched, even when its `onEnter` is `clear`: the rule applies only on entering a part that offers a calculator.
- **Panel.** The panel opens docked at the right of the content band, which narrows by its width. Dragging its title bar or edges, or the arrow keys on its Move and Resize handles, make it float over the band. Dock puts it back.
- **Placement.** The panel is clamped inside the band in script while it moves and in CSS whenever the band changes size: a smaller window, or the five-minute notice. Its place and whether it is open are the window's view, never saved, so the reset rule and the panel's visibility stay separate.
- **Access.** Expiry and a confirmed finish turn the policy off. A pause, leaving and the end of a part take the sitting out of its working screens. Either way the panel unmounts and its work is cancelled at once.
- **Mode switch (#377).** The tool exposes `modes`, `mode` and `setMode`. Under `switchable` the panel's title bar holds
  the one Scientific/Graphing switch, on that `setMode`, so the mode stays in view however the workspace is scrolled;
  the workspace below draws none of its own (`modeSwitch`), and keeps its toolbar switch only on its own, as in the
  calculator lab. The workspace says a change of mode once, whichever switch made it. The mode is part of the stored
  state, so it is kept with the attempt, and `onEnter: clear` returns it to scientific with the rows.
- **Beside the sheet (#377).** While the reference sheet is open the tool layer starts at the sheet's edge, and a floating
  place is kept in band coordinates, so a box over the sheet moves beside it and comes back when the sheet closes. In a
  window narrower than 1280 px the open sheet makes a docked panel float at the band's right (`crowded`): it has no
  Dock, the band keeps its full width, and the docked place is kept for when the sheet closes.

## 6. Pinned fixtures and ownership

**Ruling.** `app/src/calculator/corpus.json` is the single JSON source for future Vitest and Python tests. Each record has `{id, op, input, expected, tolerance, derivation}`. The independent pytest oracle in `tests/test_calculator_corpus.py` uses only Python standard-library `decimal` and test-local numerical routines; Python is not shipped to users.

**Reason.** The app source location is directly readable by Vitest and repository tests can resolve it from the repository root. This issue records and pins evidence; implementation and UI work remain with later issues.

Fixtures cover precedence and degree mode, elementary evaluation, simple and tangent roots, transcendental equations, derivatives, finite and singular integrals, linear and quadratic regression, invalid domains, syntax spans, poles, cusps, and ill-conditioned or insufficient data. Plot segment structure is not asserted by this scalar oracle and belongs to #348. #346 owns evaluator integration; #349 roots/extrema; #359 calculus; #375 regression; #351 offline qualification, bundle size and timing measurements.

No symbolic algebra, arbitrary code execution, network dependency, embedded vendor service, or official score claim is in scope. No new runtime dependency is approved.

## 7. Reconciliation

1. **C1 — Worker.** Fable's no-worker ruling wins over Astra's optional same-origin worker. A single path needs no second CSP/file-mode qualification.
2. **C2 — Slice length.** Fable's 8 ms wins over Astra's 4 ms. The binding reconciliation chose 8 ms with generation cancellation and a 50 ms cancellation bound.
3. **C3 — Limits.** Astra's 32 rows, 512 characters per row, 256 nodes per row, depth 32 and 100,000 steps/job win over Fable's 12 expressions and 256-character cap. These limits also bound work explicitly.
4. **C4 — Size.** Astra's 150 KiB incremental minified JS/CSS cap wins over Fable's 40 kB budget. Forty kB remains an expectation, not the acceptance gate.
5. **C5 — Timing.** Astra's keyboard <50 ms, graph <250 ms and cancellation <50 ms targets win over Fable's 16/100/100 ms targets. Targets are provisional pending AppImage measurements.
6. **C6 — Syntax.** The union wins over either narrower list: Fable's operators, functions, factorial and rational powers plus Astra's angle modes, row variables, user functions, dependency ordering and cycle rejection. Power precedence is right-associative above unary minus.
7. **C7 — Font.** Astra's vendored Noto Sans Math and OFL notice win over Fable's ASCII-only font proposal. Fable's ASCII fallback remains required if the font or glyph fails.
8. **C8 — Results.** Fable's value-or-error shape and code list win over Astra's less specific diagnostics; reconciliation adds `cycle`. This pins machine-readable failures and optional spans.
9. **C9 — Numerics.** Fable's bisection, golden-section, Ridders, G7K15 and centered/scaled QR methods win over unspecified equivalents. Astra's rejection requirements are included; tangent roots use extremum search on absolute residual.
10. **C10 — Tolerances.** Fable's tighter reconciled tolerances win over Astra's looser derivative and integral tolerances. Tangent roots additionally use Astra's coordinate and residual pair.
11. **C11 — State.** The union wins over either state shape: Fable's expression rows and viewport plus Astra's tables, with angle and mode. Only source text persists; results are recomputed.
12. **C12 — Separation.** Both answers agree; the reconciliation makes the boundary lint-enforced in both directions. Either-direction imports could couple calculator behavior to SAT answer validation.

13. **Calculus reliability (#359, PR #428).** The two independent decisions on the calculus numerics (Fable 5.2 and GPT-6.3 Astra, both in a clean room) were reconciled by the orchestrator: Astra's mapped adaptive quadrature and dyadic Richardson ladder, with Fable's antisymmetric null rule added to the leaf error estimate; the union of their 60 and 60 probes is the frozen corpus. The amendment above and the rewritten numerics document record the result. Method names, error codes, the shared 100,000-step budget, the scheduler, the offline boundary and every release guardrail are unchanged.

The five-point linear-fit source proposal stated R²=0.81, which independently recomputes to 0.81. The corpus derivation records SSE=1.9 and SST=10. The independent oracle also checks every expected numeric field within its pinned tolerance.

## 8. Paired-data fitting (#375)

Use ordinary least squares with centered, scaled x and an orthogonal basis (QR). Linear fits use `y = m·x + b` and report `m`, `b`, Pearson `r` and `r²`. Quadratic fits use `y = a·x² + b·x + c` and report those coefficients and `R² = 1 − SSE/SST` on the original response scale. Exponential fits use `y = a·bˣ`. Fit a line to `ln(y)` and exponentiate its intercept and slope to obtain `a` and `b`. This minimises squared residuals in `ln(y)` rather than in `y`. Report `a`, `b` and the squared correlation of `x` and `ln(y)` labelled **r² (log-linear fit)**. A constant response makes these correlation or determination statistics undefined. A fit can still predict the constant response.

Predict and plot by evaluating the fitted model in centered coordinates with full precision. Display coefficients, fit statistics and predictions with up to 12 significant digits, using scientific notation outside the calculator's fixed decimal range (magnitudes below 1e-6 or at least 1e12).

Cells accept finite signed decimal literals including scientific notation. A blank pair is ignored. Missing cells and invalid numbers identify their one-based row and column. Exponential fitting requires positive y and lists all rows with nonpositive responses. Repeated x values contribute as separate observations. Linear and exponential fits need two distinct x values and quadratic fits need three. Coincident x values, numerical rank deficiency and unrepresentable coefficients produce diagnostics and suppress the fit and prediction.

Keep up to 32 pairs with up to 64 characters per cell. The calculator stores raw pairs, model selection and prediction input in a tagged `paired-data` entry after the graph's function-value table. Recompute scatter points, fits and predictions when the state is restored.

Compare the independent Decimal oracle with `python app/src/calculator/fit/reference.py | diff - app/src/calculator/fit/reference.json`. From `app/`, run `npx --no-install vitest run src/calculator/fit` and the `fit.spec.ts` and `plan-transitions.spec.ts` Playwright specs in the HTTP projects. The numerical tests and the paired-data fixture require no external assets or services. To repeat, build from a clean checkout with the locked dependencies available locally, disable external networking, regenerate and diff the oracle output, then rerun the numerical and browser fixtures. For manual checks in a development build, use `gallery-calculator.html?fit&policy=graphing` or `gallery-graph.html?fit`.
