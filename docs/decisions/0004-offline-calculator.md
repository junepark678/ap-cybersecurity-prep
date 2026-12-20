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

13. **Calculus reliability (#359, PR #428).** The two independent decisions on the calculus numerics (Fable 5.2 and GPT-6.3 Astra, both in a clean room) were reconciled by the orchestrator: Astra's mapped adaptive quadrature and dyadic Richardson ladder, with Fable's antisymmetric null rule added to the leaf error estimate; the union of their 60 and 60 probes is the frozen corpus. The amendment above and the rewritten numerics document record the result. Method names, error codes, the shared 100,000-step budget, the scheduler, the offline boundary and every release guardrail are unchanged.

The five-point linear-fit source proposal stated R²=0.81, which independently recomputes to 0.81. The corpus derivation records SSE=1.9 and SST=10. The independent oracle also checks every expected numeric field within its pinned tolerance.
