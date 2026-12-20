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

Limits are 32 rows, 512 characters per row, 256 syntax nodes per row, nesting depth 32 and 100,000 evaluation steps per job. Limit failures use `limitExceeded` or `budgetExceeded` as applicable.

## 3. Values, diagnostics and numerical behavior

**Ruling.** An operation returns either a value or `{code, span}`, never both. Supported codes are `syntax`, `unknownName`, `arity`, `limitExceeded`, `invalidDomain`, `divisionByZero`, `overflow`, `noRoot`, `notConverged`, `undefinedInInterval`, `illConditioned`, `insufficientData`, `budgetExceeded`, and `cycle`.

**Reason.** Explicit failures prevent partial, stale or misleading numbers from looking valid. Spans anchor syntax and expression diagnostics; numerical errors may omit a span.

Use bisection for bracketed simple roots and reject brackets that indicate a pole or growing absolute residual as they shrink. Find tangent roots by extremum search on absolute residual and accept only when the residual meets tolerance. Use golden-section extrema, Ridders differences with a one-sided agreement check, adaptive G7K15 integration (any non-finite sample fails), and centered/scaled QR regression. Exponential regression is linear regression on `ln(y)` and requires positive responses. Reject cusp derivatives, singular integrals and rank-deficient fits.

Corpus tolerances are elementary values: 1e-12 relative; simple root coordinate: 1e-8; tangent root coordinate: 1e-6 and residual 1e-8; extremum coordinate: 1e-6; derivative: 1e-8 relative; integral and regression: 1e-9. These are fixture acceptance tolerances, not claims about every input.

## 4. Plotting, responsiveness and failures

**Ruling.** Plot on Canvas 2D, sampling by pixel column and refining roots by bisection. Poles, jumps and undefined samples create separate segments or gaps; never draw a bridge across an undefined point. Provisional responsiveness targets are keyboard feedback under 50 ms, graph refresh under 250 ms, and cancellation within 50 ms.

**Reason.** A visible gap communicates undefined regions and avoids false continuity. Targets remain provisional until #351 measures them on the AppImage.

For roots, report `noRoot` when a valid root cannot be established; do not treat a pole as a crossing. For calculus, report `notConverged` for an unresolved derivative and `undefinedInInterval` for a non-finite integral sample. For regression, report `insufficientData` when there are too few distinct abscissas and `illConditioned` when the fit is rank deficient or unstable. No failed operation may leave a prior value presented as current.

**Amendment (#348): graph step budget, root checking and saved tables.** The 100,000 evaluation steps of section 2 are per job; a graph job is several functions, so the budget is split:

- `LIMITS.plotFunctionSteps` = 100,000 for one function and `LIMITS.plotJobSteps` = 200,000 for the whole job (`app/src/calculator/limits.ts`). The job's steps are shared out evenly, not in row order: each function is granted the smaller of 100,000 and an equal share of what is left (the remaining steps divided by the functions still to draw), and what a function does not spend flows on to the ones after it, so a costly row early in the list cannot leave a plain one at the end with nothing. A function that needs more than its grant is drawn from what it was given when its column samples fit, with the places it did not settle flagged as unresolved and nothing drawn across them, and reported `budgetExceeded` when they do not. A function the audited columns show cannot be followed (`sin(5000x)`) stops there: it is `coarse`, draws nothing, lists no root or break, and costs little. A table job shares one `LIMITS.maxSteps` for the whole table, and the definitions of named rows have their own `LIMITS.maxSteps`; the trace reads its value in a cancellable job of its own, with the same slices. A step is a node visit, the unit the evaluator counts; the scheduler yields about 1.5 times as often.
- A function spends 70 percent of its steps on sampling and refining by column, worst interval first, and the rest on checking sign changes. Smooth intervals far outside the view cost nothing.
- A sign change is a root only when bisection closes the bracket (under 2^-36 of a column, or adjacent doubles) with |f| at both ends below a thousandth of a pixel of height, an absolute size and not a share of what an end was. A pole (|f| grows as the bracket shrinks) or a jump (the step between the ends does not fall at least as the fifth root of the bracket, however small the step is) ends the piece and is a break, rejected before any root is returned; the root is the end of the final bracket, never an earlier sample, so `1/x` over a view of thousands never lists 0 as a root and `floor(x) - 1e-7` never lists 1. A sign change the budget could not settle is withheld, not drawn as a chord, and its place is listed as unresolved; a curve that touches zero without crossing (`(x - 1)^2`) is found by extremum search on |f| and listed as a root when |f| there is within 16 rounding errors (16 * 2^-52) of the magnitude of the values beside it, or of 1, a bound that does not depend on the height of the view, so `(x - 1)^2 + 0.0001` is never a touch; a root, touching root or zero stretch is reported at the nearest column unit (a tenth of a column or finer, 0 included) only when f at that value meets the same rule, so `tan(x)` reads 0 and `1e8 (x - 1e-11)` keeps its root; a run of exact zeros is reported as a stretch, not as a root. An interval the budget could not resolve is never declared a break, and the interval next to an undefined x is refined like any other and looked at off-centre before it is believed; an interval the budget could not refine is drawn as no edge at all (the piece ends before it and starts after it), and a sign change across one is checked in the second pass; a curve with such a place is never described as having a complete list of roots, or as having none. A curve the sampling cannot follow at all (`tan(x)` over 1e8) says so and lists no roots or breaks.
- Saved graph state is `{viewport, tables}`; the graph owns `tables[0]` and keeps the rest as given.

Measured on the development machine (Node, warm, 800 columns; times are for the whole job, two runs): three typical functions (one of them `tan(x)`) about 34,000 scheduler steps and 51 to 56 ms; 8 typical functions about 54,000 steps and 55 to 69 ms; 8 functions of `1/sin(x)` over x from -1000 to 1000 about 105,000 steps and 53 to 65 ms; 4 and 8 functions of `sin(5000x)` about 30,000 and 56,000 steps and 14 to 30 ms, because a curve that is too fine to read is recognised by its audit trial and stops early (nothing is drawn, and the legend says so). An earlier version allowed 1,500,000 steps per function and took 1.5 s on a cold start for four `sin(5000x)`. Slices stay within 8 ms and cancellation within 50 ms by the simulated-clock tests in `jobs.test.ts` and by the counted-clock tests in `e2e/graph.spec.ts`; the AppImage measurement remains #351's.

## 5. Font, state and access

**Ruling.** Reuse `app/src/assets/fonts/noto-sans-math/noto-sans-math-latin-400-normal.woff2` and its adjacent `OFL.txt`; add no font or other dependency notice. If the math font or an individual glyph fails, retain usable ASCII syntax and labels (`sqrt`, `pi`, `<=`). Store `{v:1, angle, mode, expressions:[{id,text,visible}], viewport, tables}` in the attempt's `tools.calculator`; persist source text and recompute derived values. An unknown state version resets with a notice.

**Reason.** The font is already vendored with its OFL notice, and ASCII input keeps the calculator usable when fonts do not load. Versioned source-only state is portable and deterministic.

On expiry or loss of calculator access, hide the calculator and cancel active work immediately. Apply the exam profile's reset policy on entry. Calculator state and execution remain outside SAT answer grammar and answer validation. Enforce import separation in both directions between `app/src/calculator/` and the SAT answer grammar (#372). Provide no copy-to-answer control.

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

The five-point linear-fit source proposal stated R²=0.81, which independently recomputes to 0.81. The corpus derivation records SSE=1.9 and SST=10. The independent oracle also checks every expected numeric field within its pinned tolerance.
