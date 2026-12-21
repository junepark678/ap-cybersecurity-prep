# BC-5 keyed written-part review — 27181fb7

Reviewer: gpt-6.1-terra (Codex). Revision bc-2027-r1; source git archive 27181fb7ac0f3f4c81cc1078ca085e7f1781e67e. Canonical part hashes are reproduced from all5.yaml, not independently recomputed. Keyed, offline review; prior keyed review was consulted for unchanged point-by-point arithmetic, while all changed rubric text and examples were rechecked. No blind solve, solver timing trial, rendered accessibility test, external sources, or release claim.

Screen: compared the 23 BC-5 part solution templates with all five forms’ FRQ skeletons and reviewed the supplied text and number candidate reports. Same-skeleton flags identify substantive template overlap despite setting, constants or calculator differences; final adjudication may distinguish legitimate shared skills. Number matches alone are not evidence of leakage. The text detector has no flagged BC-5 FRQ duplicate pairs, but misses conceptual repetitions.

The q01 table is fully described in alt text; q02 has polar formula/domain and long description, but rendered accessibility was not tested. For each part below, PASS/REVISE combines scoring and the requested screens; it is not a certification.

## bc-5-frq-a-q01/a — REVISE
Hash `49c121bbe28f9652f159e8f6899fc52f84dc6bd71aa11fb58dd36b94d35e18df`.

Linear interpolation gives signed interval changes 0.7, 9.9, 0, −37.5, total −26.9 °C over [0,14]. Trapezoids and geometric signed areas both work; no calculator is needed. a1 correctly requires interval widths and signs; the earning sum and non-earning left sum are correctly classified. a2 correctly requires a1 and the signed change, rather than final temperature; both examples are correctly classified. Units and bounds are consistent.

Duplicate: bc-3-frq-b-q01/c: same signed trapezoid sum for unequal time intervals; changed context and numbers. Clues: bc-5-mcq-a-q26 shares 2.5 with a rate, not its optimization answer as a worked result. Figure: Table values and units in alt text; rendered accessibility untested. Scope: AB-common: trapezoidal accumulation is AB.

## bc-5-frq-a-q01/b — CLEAR
Hash `e206e3052deb796270e9ed109b5b402e834b74c12ce578c612e3490c4f3c18f2`.

With F(t)=−(7/0.36)cos(0.36t)−1.8t−0.09t², 720+F(10)−F(0)=729.881413651 °C. The integral path uses radians, correct bounds and adds the initial value; rounded and truncated both give 729.881. b1 and b2's required dependency, evaluation/units and all four examples are appropriate. Either numerical integration or an evaluated antiderivative works.

Duplicate: bc-4-frq-b-q01/b also adds accumulated rate to an initial value, but uses a graph and partial constant-rate segment. Clues: The rate model and initial value are inputs; no other item supplies 729.881. Figure: Table values and units in alt text; rendered accessibility untested. Scope: AB-common: FTC and accumulation are AB.

## bc-5-frq-a-q01/c — REVISE
Hash `6b36b540b3971c12130e79cc6df93f88c2dc94050c57b98e0a7eee4e3447c8d7`.

Rate zeros are approximately 0.780236102 and 7.435252271 min; T at 0, first zero, second zero, 14 is 720, 719.302804, 738.466242, 690.347572 °C. The proposed root brackets and integrals give the stated 738.466 °C at 7.435 min. On the first sine half-wave, strict concavity with signs −,+,− bounds the roots; thereafter r<0. A graph plus closed-interval comparison or full sign analysis plus comparison with T(0) gives a global justification. c1 correctly identifies r=0 rather than r'=0; c2 requires all candidates or the global sign alternative; c3 requires c1, accumulation, comparison, time and temperature. All six examples fit their point criteria in context. Calculator root/integral steps and units are coherent. A graph-based exhaustiveness claim is accepted by the rubric; analytical concavity argument supplies a more rigorous option.

Duplicate: bc-1-frq-a-q01/c: same closed-interval maximum of an accumulated quantity from rate zeros, integrals and sign comparison. Clues: No item supplies the 7.435-minute maximum; sign and values require solving. Figure: Table values and units in alt text; rendered accessibility untested. Scope: AB-common: rate sign and closed-interval extrema are AB.

## bc-5-frq-a-q01/d — CLEAR
Hash `8c639926de7c850cbf6ef0896dcd0029d18e5c0bbb78ef2c27dedfea0a472304`.

r'(7)=−2.228639133 and [r(10)−r(3)]/7=−1.504478250; difference −0.724160883 °C/min², hence rounded and truncated −0.724. d1 correctly requires tangent minus secant, or average derivative; d2 requires d1 and value and units. Earning and non-earning examples distinguish average rate from average value and flag the −0.725 early-rounding result. Calculator derivative and direct evaluations suffice.

Duplicate: bc-1-frq-a-q01/d finds a rate secant only; this additionally subtracts it from an instantaneous derivative. Clues: Common endpoints and numbers do not supply the derivative-minus-secant answer. Figure: Table values and units in alt text; rendered accessibility untested. Scope: AB-common: derivatives and average rates are AB.

## bc-5-frq-a-q02/a — REVISE
Hash `026f2d3c242cea03458234a326f0173523dd0138c4af4d94ecb370e26bc61448`.

Revised a3 accepts equivalent exact evaluated trigonometric quotients; numerical example and -0.264 are consistent. Derivative setup alone remains insufficient.

Duplicate: bc-1-frq-a-q02/a and bc-4-frq-a-q02/a: same component-derivative ratio evaluated at a time; polar conversion adds work. Clues: bc-5-frq-b-q03/a also asks dy/dx by derivative ratio but gives Cartesian parameters and has no shared numerical answer. Figure: Polar plot described by formula, domain and long description; rendered accessibility untested. Scope: BC: polar parameterization and polar differentiation.

## bc-5-frq-a-q02/b — CLEAR
Hash `992d98e671e0743dea1178393ffa0484fba1c8a75864f5c3ff1686316d5993d2`.

Revised b2 accepts an equivalent exact evaluated definite-integral value and keeps an unevaluated integral insufficient; 3.758 rounded and 3.757 truncated are correct.

Duplicate: bc-2-frq-a-q02/a computes area between two polar curves, requiring intersection and difference of squares; this is one swept radius. Clues: No supplied item states the 3.757732 area. Figure: Polar plot described by formula, domain and long description; rendered accessibility untested. Scope: BC: polar-area integral.

## bc-5-frq-a-q02/c — REVISE
Hash `d3ecb9d823b9a1af0ff27d273956649145de0e397c7500e8d3013d53b5a0f06f`.

Revised c2 accepts an exact evaluated radical with substituted trig values and units; 4.101 m/s and examples are consistent.

Duplicate: bc-3-frq-a-q02/a: both evaluate magnitude of planar velocity at a time, with polar versus Cartesian components. Clues: No other question supplies both components or the numerical speed 4.101. Figure: Polar plot described by formula, domain and long description; rendered accessibility untested. Scope: BC: polar motion with radial and angular components.

## bc-5-frq-a-q02/d — CLEAR
Hash `c9002175a54c3bbef634ede618b54bf088db0533e2b52c34575390a3441931f7`.

For 0<t<1.12, 0<2t²<2.5088<π, r'<0, r≥1, and sin t, cos t>0, hence x'=r'cos t−r sin t<0; no interior vertical tangent. d1 checks the radial sign on the whole interval; d2 requires a valid nonzero horizontal derivative and conclusion, including alternative arguments. Both earning and non-earning examples of each point are sound; there is no imposed dependency. Endpoints are excluded. Figure information is analytically recoverable.

Duplicate: bc-3-frq-a-q02/c also excludes zero horizontal velocity, but its Cartesian rate argument differs from the polar product-sign proof. Clues: No other prompt establishes the sign of this x-prime on the whole interval. Figure: Polar plot described by formula, domain and long description; rendered accessibility untested. Scope: BC: polar horizontal tangency.

## bc-5-frq-b-q01/a — CLEAR
Hash `a87a3288f665008cca9140d7833b9085376aed3df209b90b08062b70734d3c48`.

Left limit 5, right limit and f(2) both 2k−1; matching gives k=3 and f(2)=5. a1 checks equation and k; a2 independently requires the matching value and continuity rationale, so its separate earning and non-earning examples are consistent despite the latter supplying a correct value without that explanation. The rubric asks for explanation even though the stem says find and state: show-work instruction covers the matching, but scorers should accept equivalent work demonstrating the equality rather than insist on particular prose.

Duplicate: bc-5-frq-b-q01/b tests differentiability at another join, not finding a matching branch parameter. Clues: Numerical candidates 2, 3 and 5 occur elsewhere without this matching equation or its solution. Figure: No figure. Scope: AB-common: piecewise continuity is AB.

## bc-5-frq-b-q01/b — CLEAR
Hash `1dc1012b312d7acd9d0b0a2c6d2094bc9bf55f51095e495d867a2178e64179f7`.

Both limits and g(1) equal 1; left difference quotient tends to 2 and right is 2, so differentiable. b1 checks continuity, b2 both one-sided derivatives anchored at the join, b3 follows b2 for a supported comparison including an arithmetic slip. All six examples are consistent; derivatives of matching branch extensions are an alternative to difference quotients.

Duplicate: bc-5-frq-b-q01/a matches a continuity parameter; here continuity plus one-sided derivatives determine differentiability. Clues: The other join does not state the two one-sided derivatives here. Figure: No figure. Scope: AB-common: continuity and differentiability at a join.

## bc-5-frq-b-q01/c — CLEAR
Hash `aaa885342d05e1925d4fba20b3aedca1dd16f2d504543cd21b4843dc499ee466`.

Average is ½[x³−x²]₀²=2. c1 checks [0,2], integrand and normalization; c2 follows c1 for an evaluation with a wrong nonzero normalization. Both examples for each point match that intended follow-through, including ¼·4=1.

Duplicate: bc-4-frq-b-q01/c averages a graphically given rate; this evaluates the average of an analytic polynomial. Clues: Repeated small numbers do not provide the definite integral and normalization. Figure: No figure. Scope: AB-common: average value of a function.

## bc-5-frq-b-q01/d — CLEAR
Hash `0214c461936d58b26bd2bcc7a0b36680dc4e79cf2de821240eb86358294fb404`.

F=x⁴+2x, F(2)−F(−1)=20−(−1)=21. d1 accepts an antiderivative up to a constant; d2 follows d1 when endpoint subtraction of an incorrect but defined antiderivative is correctly performed. Both earning and non-earning examples are arithmetically and directionally sound; bounds are −1 and 2.

Duplicate: bc-3-frq-a-q01/b integrates velocity for displacement; here a generic polynomial integral has different context and integrand. Clues: bc-5-mcq-a-q10 numeric overlap 1 and 2 is incidental, not its concavity answer or this integral. Figure: No figure. Scope: AB-common: polynomial antiderivative and FTC.

## bc-5-frq-b-q02/a — CLEAR
Hash `381cbee7fc6f8eca18a3179f8d138b89167ae3899789806ba984fbb919a4f44a`.

Revised a3 now expressly awards consistent use of a wrong carried k with both substitutions, resolving the prior contradiction. Given examples are consistent; a wrong-k follow-through example would help.

Duplicate: bc-2-frq-b-q02/c solves a linear ambient-temperature ODE; this determines a decay coefficient from two observations. Clues: The two observations are necessary model data; they intentionally supply the later target in part c. Figure: No figure. Scope: AB-common: separable exponential growth/decay.

## bc-5-frq-b-q02/b — CLEAR
Hash `30b0455ecde00c43a1558e4df86ba613746d75ff4e7302ccbefea0934206c1bf`.

A'(t)=−40 ln(5/4)e^(−t ln(5/4)/3) mg/h, equivalently −kA(t). b1 checks the exponent chain factor and b2 follows b1 for the equivalent rate function; both pairs of examples are correct. Accept the unsimplified product explicitly, since it is the same evaluated derivative and BC-A5 does not require simplification. The equation in a supplies another method.

Duplicate: bc-2-frq-b-q02/c obtains an exponential solution rather than differentiating a given model for its rate. Clues: The ODE in the shared stimulus gives the equivalent rate -kA; this is intended within-question scaffolding. Figure: No figure. Scope: AB-common: chain rule for exponentials.

## bc-5-frq-b-q02/c — REVISE
Hash `d723249defc0af7ffb3d96ee9eca0626a2e083d6862ad6dc3005efaecb607aa9`.

c1 now accepts citing A(3)=96, and c2 permits algebraic follow-through. However c2 requires solving an equation and its negative example says an equation must be solved: a fully valid direct citation plus t=3 and strict decrease may still lose c2. Explicitly award c2 for the observation-based route. The given target also makes the time itself a direct intra-question leak.

Duplicate: bc-4-frq-b-q03/a finds a model time, but logistic separation and a distinct target require different algebra. Clues: Shared observation A(3)=96 directly supplies requested time; uniqueness remains to prove. This is an intra-question answer leak. Figure: No figure. Scope: AB-common: exponential equation and monotonicity.

## bc-5-frq-b-q02/d — CLEAR
Hash `608819efb0ac5b63f9e69b0c101651d70b6ecf59b7e87a423497fc1e4c4296cc`.

Since A' is mg/h and A is mg, k is h⁻¹. d1 and its earning/non-earning examples give correct dimensional credit; no calculation is needed.

Duplicate: bc-3-frq-b-q01/d interprets a tabulated rate, whereas this determines the units of a proportionality constant. Clues: Other occurrences of hours or milligrams do not directly give inverse hours. Figure: No figure. Scope: AB-common: dimensional analysis of an ODE.

## bc-5-frq-b-q03/a — REVISE
Hash `701a543b06865bc7d767d434f2652d0901fbfdf4eb1a4748dd2534f88f560ffc`.

x'=2t, y'=3t²−2; dy/dx=(3t²−2)/(2t)=1/2 at t=1 where x'≠0. a1 and a2 check setup and exact evaluation; their examples are correct. a2 `follows` a1, but exact 1/2 wording does not explicitly spell out a wrong-derivative follow-through; recommend clarifying if that is intended. Equivalent exact forms should earn.

Duplicate: bc-1-frq-a-q02/a and bc-4-frq-a-q02/a: same component derivative ratio at a parameter, with different functions/calculator access. Clues: bc-5-mcq-a-q29 repeats 1/2 as generic text/options, not this curve or its computed slope. Figure: No figure. Scope: BC: parametric slope.

## bc-5-frq-b-q03/b — REVISE
Hash `2a4082d9bc2845ce1bd001f3ca93781788d93b18f977f92664387ef46901b92f`.

Differentiating 3t/2−1/t then dividing by 2t gives (3/2+1/t²)/(2t), equal to 5/4 at 1. b1 checks the parametric chain rule; b2 follows b1 and checks differentiation/evaluation. Both example pairs are sound. As in a2, clarify follow-through of an earlier erroneous first derivative if intended.

Duplicate: bc-4-frq-a-q02/d: same differentiate parametric slope and divide by dx/dt at a stated parameter. Clues: Part a supplies the prior slope task, not the requested second derivative 5/4. Figure: No figure. Scope: BC: second derivative for parametric curves.

## bc-5-frq-b-q03/c — CLEAR
Hash `5a7f4a0767a2876cc4fe77f2e9b8888eff7a77d371c5217ea05b6d9d0a867ec3`.

c2 now specifies consistent integration of an incorrect coherent setup; c3 accepts any correct integration-by-parts application, including the polynomial-term example. Its example [2t^5]-integral 8t^4 equals 2/5 and the remaining -4/3 gives -14/15.

Duplicate: bc-2-frq-b-q03/a uses integration by parts on a logarithmic negative power; here it is a parametric polynomial definite integral. Clues: bc-5-mcq-a-q28 uses integration by parts on an improper exponential tail; it does not provide this integral or -14/15. Figure: No figure. Scope: BC: parametric integration; integration by parts.

## bc-5-frq-b-q03/d — REVISE
Hash `c7e3533453ff19b8387e83b16ea4fbafeda63bacb29107b55f0eb1cdec5f227b`.

Length is ∫₀¹√(4t²+(3t²−2)²)dt; speed is the magnitude of (2t,3t²−2). x is strictly increasing on (0,1], so no repeated segment complicates length. d1 checks bounds and both components; d2 follows d1 for a velocity-magnitude explanation. Both pairs of examples are correct; no evaluation is requested.

Duplicate: bc-4-frq-a-q02/b: same integral of parametric speed; this asks setup and explanation while form 4 also evaluates it. Clues: No other prompt supplies these two velocity components and the resulting radical. Figure: No figure. Scope: BC: parametric arc length.

## bc-5-frq-b-q04/a — REVISE
Hash `751b4c94bd4c17ae81580d89b408bb7bb2615b52d828ccf1253a849f523c6dd7`.

For 0≤x<1, geometric ratio −t³ gives ∑(−1)^n x^(3n+1)/(3n+1)=x−x⁴/4+x⁷/7−x¹⁰/10+⋯. Uniform convergence on each [0,x] justifies integration; coefficient matching also works. a1 checks expansion, a2 follows it and integrates the student's expansion, a3 follows a2 and checks formula/list consistency. All six examples fit, including follow-through of the incorrect positive signs. Bounds and exactness are correct.

Duplicate: bc-1-frq-b-q04/a: same geometric series in a power followed by termwise integration to construct a general term. Clues: Part b supplies an endpoint identity but not the general series at x. Figure: No figure. Scope: BC: operations on power series.

## bc-5-frq-b-q04/b — REVISE
Hash `5cdfc8cf87f050b042786516fb38b2404bf0954a034c6433a82de14b01a1ed8e`.

First four endpoint terms give 1−1/4+1/7−1/10=111/140. Alternating terms decrease to zero and |error|≤1/13; alternatively remainder ∫₀¹t¹²/(1+t³)dt lies between 1/26 and 1/13. b1 checks hypotheses or valid remainder inequality, b2 the justified bound, b3 the supported approximation. All six examples are consistent; the rejected 1/40 bound is indeed too small. The endpoint identity is explicitly supplied in the prompt.

Duplicate: bc-1-frq-b-q04/c and bc-5-mcq-b-q13: first-omitted alternating-series error bound; this also computes a four-term sum. Clues: bc-5-mcq-b-q13 states omitted-term magnitude; this prompt itself requests that bound, so it cues the method, not 1/13. Figure: No figure. Scope: BC: alternating-series remainder and series approximation.

## bc-5-frq-b-q04/c — CLEAR
Hash `a650e58d9953d325eff532b8f8a8ae2b83c02d1ac7391cdc15cf11201c9781e3`.

At x=1 the series ∑(−1)^n/(3n+1) converges by alternating-series test, but its absolute series diverges since 1/(3n+1)≥1/[3(n+1)]; convergence is conditional. Pairing terms with the unpaired term tending to zero and harmonic limit comparison are valid alternatives. c1 checks substitution, c2 convergence, c3 absolute divergence and conclusion; all six examples correctly illustrate their point. This is a distinct series from part a, though it shares the endpoint values.

Duplicate: bc-1-frq-b-q04/b tests both endpoints after a radius calculation; this classifies one supplied endpoint series for absolute convergence. Clues: Part b names the alternating-series bound and cues convergence; it does not establish divergence of absolute terms. Figure: No figure. Scope: BC: conditional versus absolute convergence.
