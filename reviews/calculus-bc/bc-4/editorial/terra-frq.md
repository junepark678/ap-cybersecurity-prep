# Keyed independent editorial review — bc-4 FRQ

Archive commit df2ce6f7391f698168c75d8fd0792e94c44dea48; hashes supplied in hashes-frq.yaml, copied verbatim, not independently recomputed. This is keyed editorial review, not blind solve or release evidence. No external sources. PASS means no concrete defect found for this part, not a release decision. REVISE identifies specific changes.

Cross-cutting: BC-A4 and authoring F4 require rounded OR truncated three-place answers and longer decimals consistent in the first three places. Several decimal-answer criteria explicitly say only the keyed value; clarify their prose so a grader does not reject longer valid decimals. A-q01/c additionally omits the distinct truncated value in rounding.accepted.

Figure: a-q01 spec and SVG plot 2x and x², upper/lower on [0,2], points (0,0),(2,4), matching the alt and long description. SVG viewBox is width 248; point label (2, 4) starts at x=226 and extends beyond the right edge, so it is clipped. The parabola label at x=207 may also extend past the edge. Widen or move labels and visually verify. b-q01 spec and SVG show connected vertices (0,2),(2,6),(5,6),(8,0), consistent with description and graph-derived results. This was source-coordinate inspection, not a rendered visual/accessibility audit.

Slot and time: six 9-point questions, 810 seconds each, 81 minutes allocated in total versus 90 minutes across FRQ modules; each module allocates 27 or 54 of 30 or 60 minutes. Parts match the frozen named strands, calculator classes, answer forms, point ids, skills and counts on inspection; AB-common questions use AB topics. The tasks look feasible in allocations but no timed independent trial was run. Parts share givens and intentional methods: area setup supports volumes, derivatives support later parametric parts, logistic integral assists solution, and Taylor coefficients support convergence; no unintended answer-revealing clue identified. Calculator operations are root/integral/derivative, no symbolic calculator required. No claim of machine validation or cross-form duplicate screening.

## bc-4-frq-a-q01/a — REVISE
Hash: `0353eae90aedad87578672f2f2f01240c7cbf09d037187037f5a96a2dd54ce97`
Derivation: ∫₀²(2x−x²)dx=4/3=1.333333… square units.
Point decisions: a1 PASS upper-minus-lower setup; reversed integrand fails. a2 REVISE: correct evaluated integral required; 1.300 fails, but the wording should explicitly permit longer consistent decimals under BC-A4. a3 PASS square units follow an arithmetic error; cubic units fail.
Finding / note: The shared region SVG clips the (2,4) point label at the right edge; move label inward or enlarge canvas.

## bc-4-frq-a-q01/b — REVISE
Hash: `a3891598e3396ee1d4d97be19e746e83f400659e2b43dad9188ccfacbd417dfe`
Derivation: π∫₀²(4x²−x⁴)dx=64π/15=13.404128… cubic units.
Point decisions: b1 PASS washer setup; disk alone fails, although its example explanation mistakenly says the outer disk is not subtracted: it actually omits the outer disk. b2 REVISE: requires b1, evaluation and rounding; 13.400 fails, but explicitly permit longer consistent decimals under BC-A4. b3 PASS cubic units follow arithmetic error; square units fail.
Finding / note: Shared region SVG label clipping; fix the b1 non-earning explanation.

## bc-4-frq-a-q01/c — REVISE
Hash: `f5b256821754fa282e86ac976824369afc5e6281c746c7aa44faeed3c6fdbce6`
Derivation: ∫₀²(2x−x²)²dx=16/15=1.066666… cubic units.
Point decisions: c1 PASS correct squared side and bounds; unsquared side fails. c2 REVISE: requires c1 but accepts only 1.067, wrongly excluding 1.066 truncated under BC-A4/F4 and longer consistent decimals; add them to prose and accepted metadata. c3 REVISE: earning example connects side to area but does not say integrating gives volume, required by earns; harmonize example and criterion, including follow-through.
Finding / note: Shared figure clipping; correct the point criteria above.

## bc-4-frq-a-q02/a — PASS
Hash: `06c2433d3cd2d7cb49b4a9d5f2079b48749689e3151519b116905394daa35416`
Derivation: x′=1+2t, y′=3t²−2cos t, dy/dx=(3t²−2cos t)/(1+2t), denominator positive.
Point decisions: a1 PASS both derivatives, sign error fails; a2 PASS correct quotient and explicit consistent carried derivatives earn, inversion fails.

## bc-4-frq-a-q02/b — REVISE
Hash: `1a7ae09c5a0246ece71c698c2906531ea547c59eafd954c59393d0aad2b99858`
Derivation: ∫₀²√[(1+2t)²+(3t²−2cos t)²]dt=10.497143944… meters (Simpson numerical integration).
Point decisions: b1 PASS speed integral; endpoint displacement fails. b2 REVISE requires b1 but prose allows only 10.497 and rejects fewer than three decimals, without accepting longer consistent decimals as BC-A4 requires; 10.50 correctly fails.
Finding / note: Explicitly accept longer correct decimals.

## bc-4-frq-a-q02/c — REVISE
Hash: `d2e4e1c33408fdd9a968a39e8414afea6e3664308eb0005b654033aafa0cf46d`
Derivation: q=3t²−2cos t, q(0)=−2, q(2)>0, q′=6t+2sin t>0 on (0,2); root 0.7107946878; x′>0. Rounded 0.711; truncated 0.710.
Point decisions: c1 PASS correct vertical-rate zero; position zero fails. c2 PASS rigorous at-most-one proof on carried rate; one calculator root alone fails. c3 REVISE correctly accepts rounded/truncated and requires c1 and x′≠0, but excludes longer consistent decimals in prose; non-earning example correctly rejects no x′ check.
Finding / note: Accept longer correct decimals. Existence is in the solution; the uniqueness point alone tests at most one zero, while the correct root demonstrates existence numerically.

## bc-4-frq-a-q02/d — REVISE
Hash: `db2e499f9046e5cff86532a98b02fa1b06aea85e70d5a9b3591fe53bc8bb6c89`
Derivation: (1/(1+2t))d/dt[(3t²−2cos t)/(1+2t)] at .75 = 2.2735918841/2.5 = 0.9094367536 m⁻¹.
Point decisions: d1 PASS slope derivative divided by x′ at .75; omitting division fails. d2 REVISE requires d1 and correct units; premature 0.910 fails as specified, but earns names only 0.909 and excludes longer agreeing decimals required by BC-A4.
Finding / note: Permit longer correct decimals; keep premature-rounding exclusion.

## bc-4-frq-b-q01/a — PASS
Hash: `955bf1916c0a36cb687f8756e9b804e5fe35988832276b1d7163850cfb9791e1`
Derivation: Area 2(2+6)/2 + 3·6 = 26 liters net increase.
Point decisions: a1 PASS full graph-area setup; omission of first interval fails. a2 PASS consistent sum of carried contributions and liters; liters/min fails.

## bc-4-frq-b-q01/b — PASS
Hash: `7ab24553e70f20de127763ce8eb9a3e2181caa8504b8f5565d7f54725944917a`
Derivation: V(7)=12+8+18+2(6+2)/2=46 liters.
Point decisions: b1 PASS initial quantity plus full accumulation; omitting initial amount fails. b2 PASS explains initial 12 and consistently adds carried inflow; bare 46 fails.

## bc-4-frq-b-q01/c — PASS
Hash: `c0e858ef548e23bfc61fc2e10dba9c2536e00de3739f490266baa14dd877ee8f`
Derivation: (8+18+3·6/2)/8=35/8 liters/min.
Point decisions: c1 PASS integral divided by 8; endpoint average fails. c2 PASS correct rate units with consistent carried total; liters alone fails.

## bc-4-frq-b-q01/d — PASS
Hash: `e341c4c4b0ba58ac9ac9690dae90f0f3c764729abb5b5709aa835eb7487d34f4`
Derivation: V′=r decreases only on (5,8), so V is concave down there; V′(6)=r(6)=4 liters/min and V increases.
Point decisions: d1 PASS derivative relation, not sign of r. d2 PASS full open interval and falling graph; flat graph fails. d3 PASS correct direction/rate/units; graph slope as rate fails.

## bc-4-frq-b-q02/a — PASS
Hash: `353094f2b23f7739b39d1d8b96f01b6760b669c320f2739711ef617352f9bfc1`
Derivation: f′=2u+6−8/u²=2(u−1)(u+2)²/u². On I, u>0 and derivative changes − to + at x=2; decreasing on (3/2,2).
Point decisions: a1 PASS derivative, reciprocal sign error fails. a2 PASS sign/maximality and correct interval; one test point fails.

## bc-4-frq-b-q02/b — PASS
Hash: `841cb461843f35134e5ce332e51a071d6fcf58e32df0883f1ad89ca090487f31`
Derivation: f″=2+16/u³=2(u+2)((u−1)²+3)/u³, negative exactly −2<u<0; x∈(−1,1).
Point decisions: b1 PASS derivative; coefficient 8 fails. b2 PASS both outside intervals concave up; only one fails. b3 PASS correct translated interval and sign; u bounds given as x bounds fail.

## bc-4-frq-b-q02/c — PASS
Hash: `acb4f5c06ab3eddd08fa05df243d3204e0e7e4299057715ae8230dd917c9a58e`
Derivation: On I only stationary point x=2. f(3/2)=77/4, f(2)=15, f(4)=89/3, so minimum 15.
Point decisions: c1 PASS value, location alone fails. c2 PASS complete comparison, monotonicity or attained bound, with consistent arithmetic follow-through; stationary point alone fails.

## bc-4-frq-b-q02/d — PASS
Hash: `e9871da4aff9d4f5495e12da13683ec11aa35fd7ab0c77c16e5ab5036130f95a`
Derivation: u→0+ as x→1+, so 8/u→+∞ and other terms tend to 0; vertical asymptote x=1.
Point decisions: d1 PASS x-coordinate 1, x=0 fails. d2 PASS either correct one-sided divergence; denominator zero alone fails.

## bc-4-frq-b-q03/a — PASS
Hash: `19ef9c88877bdc87b250df125283c193aa85291cec4c7b883fa07e816b0bc97e`
Derivation: P=800/(1+3e^(−t ln 3)); P=600 implies 3e^(−t ln 3)=1/3 and t=2 weeks.
Point decisions: a1 PASS logistic form or valid separation; exponential-only model fails. a2 PASS apply both counts with valid follow-through for a shown earlier model error; unsupported time fails.

## bc-4-frq-b-q03/b — PASS
Hash: `01810fba43b4ec5729fbc3fb9e0ccc710a3c8e20dc1d83a772f81ba1044ab7e5`
Derivation: 800/[P(800−P)]=1/P+1/(800−P); integral ln|P|−ln|800−P|+C, independently chosen on each of (−∞,0),(0,800),(800,∞).
Point decisions: b1 PASS proper factors or supported substitution; squared factor fails. b2 PASS unit coefficients or equivalent converted integral; wrong sign fails. b3 PASS consistent integration of carried fractions, including inner sign; incorrect sign fails. b4 PASS real logs on all components plus C; log without absolute value fails outside (0,800).

## bc-4-frq-b-q03/c — PASS
Hash: `e61e35d2275f54fecdca19718867b5c0a34765fcfe04b695d80ae011881f9e8b`
Derivation: P(800−P)=160000−(P−400)²; positive prefactor gives max at 400 passengers, reached by solution.
Point decisions: c1 PASS establishes maximum, stationary point alone fails. c2 PASS 400 is passenger count; 400 passengers/week fails.

## bc-4-frq-b-q03/d — PASS
Hash: `8f79968b28e2bdfe28af3401345206408f9ba9ee6a51d12acc70c8b3b42d4631`
Derivation: P(t)=800/(1+3·3^(−t))→800 passengers as t→∞.
Point decisions: d1 PASS approach 800 in context; assertion of finite-time attainment fails.

## bc-4-frq-b-q04/a — PASS
Hash: `150bf261ec6c4f3573f77008bb1ce9443542570273b529e3d1f20dffa4b717ba`
Derivation: f⁽ⁿ⁾=(−1)ⁿ⁻¹(n−1)!/(1+x)ⁿ; derivatives at 0 are 0,1,−1,2; P₃=x−x²/2+x³/3.
Point decisions: a1 PASS general formula plus pattern; list alone fails. a2 PASS center values; wrong third fails. a3 PASS factorial scaling including consistent carried values; 2/3 fails. a4 PASS finite polynomial with carried coefficients placed correctly; ellipsis fails.

## bc-4-frq-b-q04/b — PASS
Hash: `882b53b069bff4688b71f58f3c06fccdbe172eb1218aca7a2bf930d45a4e505a`
Derivation: Taylor series Σₙ≥1(−1)ⁿ⁻¹xⁿ/n has ratio limit |x|, R=1; at −1 negative harmonic diverges, at 1 alternating harmonic converges; (−1,1].
Point decisions: b1 PASS valid radius argument; domain alone fails. b2 PASS both endpoint tests and matching brackets, including consistent carried interval with valid tests; reversed brackets fail.
Finding / note: The carried-interval example correctly tests the actual series at ±1/2, but it is deliberately forgiving of an incorrect radius.

## bc-4-frq-b-q04/c — PASS
Hash: `1728b90fa0e574427120bc3abefd627e3c58a2b575af4c8851975ae7694a3565`
Derivation: |f⁽⁴⁾(x)|=6/(1+x)⁴≤6 on [0,1/2], equality at 0; remainder ≤6(1/2)⁴/4!=1/64.
Point decisions: c1 PASS bound and attained maximum; checking only .5 fails. c2 PASS order 4 and distance .5 with positive carried M; order 3 fails. c3 PASS exact bound and consistent carried M, not claim of equality with error.

Limitations: keyed access to solutions, rubrics and supplied hashes; numerical integral independently checked with composite Simpson rule (10,000 panels), root by bisection and derivative by analytic evaluation. No timed student trials, source hash recomputation, rendering, full-form MCQ clue/duplicate screen, machine validation, or external exam materials. These results cannot establish blind independence or release readiness.
