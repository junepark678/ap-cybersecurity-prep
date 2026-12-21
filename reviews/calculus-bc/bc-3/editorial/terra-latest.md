# BC-3 keyed independent recheck

Pinned commit: 453bd986. Hashes below are the full corresponding SHA-256 values supplied in `hashes-453bd986.yaml`; not independently recomputed. Scope: specified parts and MCQ, adjacent dependencies, and the concerns in `terra-scoring.md`. No outside materials, rendering, empirical scoring, or full blueprint audit.

## bc-3-frq-b-q02/d — REVISE

SHA-256: `8343a2b7740ab157e3b5f4c0ae23c90624748b0b9f55996c281f81e815620c30`

At x=9, y=12 and dy/dt=−(9/12)(2)=−3/2 ft/s; descending at 1.5 ft/s is correct. d1 and d2 allow consistent direction and magnitude follow-through; the conversion example 2 ft/s ≈ 0.610 m/s is correct and the non-earning 2 m/s example correctly rejects an unconverted value. The previous units defect is resolved. However, d1 still does not specify a carried zero rate: height is momentarily stationary and speed zero, not rising or descending. State how that case earns, including its sign explanation. Figure long description is consistent with the given dimensions and geometry; no rendering was checked.

## bc-3-frq-b-q04/b — REVISE

SHA-256: `85b5a7679bd36ac34732430711106f4eade402c3a42c74e976b03444ef2a4be7`

The ratio limit is |x−2|/4, R=4. At −2 the alternating harmonic series converges; at 6 the harmonic series diverges; the interval is [−2,6). b2 correctly permits carrying a wrong radius, and b3 allows correctly tested carried endpoints. The prior missing interval-conclusion requirement remains: b3's earns clause requires endpoint classifications but not an assembled interval, although its example verdict says assembly is required. Require an interval consistent with the tests and carried work. The new accessible verbal earning example also contains a numerical error: for center 2 and carried radius 3 the endpoints are −1 and 5, three units below and above the center, not one below and three above. Both endpoint series converge absolutely, yielding [−1,5] for the carried interval; provide suitable reasons in the example. A root-test method is listed although b1 explicitly names a limiting ratio; clarify that an equivalent root-test derivation earns without a ratio calculation.

## bc-3-frq-b-q04/c — REVISE

SHA-256: `5e496ec7000e91d32393e0120c33ddc944240de92450d28f0fa1d212f4a8886c`

At −2, terms are (−1)^n/n, converge by the alternating series test, and sum to −ln 2. The finite geometric remainder bound in the solution is correct; c3's weaker 1/(N+1) bound is also valid. c1 now explicitly denies follow-through for an incorrect endpoint, and c2 explicitly permits it; for carried −1, (−3/4)^n/n converges absolutely and sums to −ln(7/4). These resolve the prior policy ambiguity and add a c2 example. However, c3's earning example asserts the carried value without the justification c3 explicitly requires, while its verdict claims a valid justification; add an applicable logarithmic-series identity or derivation for that carried value. Its verbal example also incorrectly calls the carried endpoint one unit below center: −1 is three units below center 2, as implied by ratio −3/4. The decimal metadata is a numerical approximation to the correct exact sum, although the stem and rubric require an exact value.

## bc-3-mcq-b-q11 — PASS

SHA-256: `4273055691a4c208cb11009518d861ce40326fca3693d6f505836007e4f53c04`

Euler updates at t=0, 0.2, 0.4 give 1.2, 1.356, 1.4592; rounded to three decimals this is 1.459, uniquely B. A is the first update, C freezes the initial slope for three steps, and D omits the time term, yielding 1.2³=1.728. Options are distinct and numerically ordered; solution, calculator expression, parameters, and textual stem agree. No separate figure is involved.
