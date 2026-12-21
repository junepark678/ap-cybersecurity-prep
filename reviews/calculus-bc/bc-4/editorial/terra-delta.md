# Independent keyed delta recheck

Revision: `741d1205dc4ec13eaf1ff211e4400f46313481d2`, read using `git show`; only the requested repository content and named local reports/hash manifest were consulted. Hashes below are copied from `full1/hashes.yaml`, not independently recomputed; they identify the supplied manifest entries and are not a verification of every field or figure. PASS means no material defect found in this keyed recheck; REVISE flags an actionable issue.

The first-three-decimal policy is in the pinned `docs/drafting/calculus-bc-blueprint-rules.md`, precision paragraph: accept rounded or truncated three-place answers and longer decimals matching the unrounded reference in the first three places. BC-A5 says every equivalent form earns the point. The FRQ equivalence flags below concern how that rule interacts with prompts explicitly requesting decimals; clarify scoring so exact correct forms are treated consistently.

## bc-4-mcq-a-q05 — REVISE

Supplied hash: `3e91368b63a23b7c971c120fd331047d702fcd0a3fd8047462db5be5d1d1542c`

The actual stem gives f(x)=sin(2πx), interval [0,2], and asks for MVT points in (0,2). The secant slope is 0; f′=2πcos(2πx) vanishes at 1/4, 3/4, 5/4, 7/4, so A=4 is uniquely correct. B=5 is described as adding an endpoint, although neither endpoint has horizontal tangent. C=6 is attributed to combining interior zero crossings (3) with turning points (4), which yields 7, not 6. D=7 is attributed to the five closed-interval zeros, which yields 5, not 7. Repair B/C/D with distinct plausible derivations that actually yield the options. The plot represents the sinusoid and the description states its extrema and zeros correctly, but raster inspection shows the dense x-axis tick labels run together; reduce tick density or increase graph width and re-render. The earlier weak cubic distractors were replaced, but the replacement rationales remain defective.

## bc-4-mcq-a-q27 — PASS

Supplied hash: `3877a0c2fe1748fb55ca13dd85a84bfa65ee755968ab99697218191ef106236e`

The actual displayed expression, task and parameter binding all explicitly say 3+4Σ[(-1)^n(π/6)^(2n+1)/(2n+1)!], resolving the prior operation ambiguity. The sum is sin(π/6)=1/2, so B=5. A=1 comes from reversing the series signs; C=7 from substituting 1 for the sine value; D=11 from substituting cosecant 2. C and D are weaker misconceptions but reproduce the displayed options. Exact expressions and explanations agree.

## bc-4-mcq-b-q01 — PASS

Supplied hash: `4907f6193f64d8538d344b2f385b76607a9a14657eb888be0e74e69aefb56b9e`

The actual prompt now gives f(x)=1−1/(x−2) and says the branches extend beyond the window. D, x=2, is the only offered true asymptote: the left and right limits are +∞ and −∞. A y=0 is not the horizontal asymptote (y=1 is); B x=3 is the x-intercept; C y=1.5 is the y-intercept. Graph spec and inspected rendering agree. The long description still gives only finite endpoints and the intercept, not divergence or tail behavior, but the newly supplied explicit formula makes the correct answer accessible mathematically; explicitly describing divergence would improve graphical accessibility.

## bc-4-mcq-b-q08 — PASS

Supplied hash: `ce6411bbf007fdf7003b8c66caf6ee335ee1641357cdaeca405040deeb57f2b6`

The stem and binding now define t as elapsed seconds and request seconds. Minimizing g=(t−2)²+sin²t gives g′=2(t−2)+sin(2t), with g″=2+2cos(2t)≥0 and isolated zeros, so g′ is strictly increasing. Its unique zero is t≈2.483804, D=2.484, and is the global minimum. A=0 is the start, B=1.333 is one third of the interval, and C=2 zeros only the horizontal component; each matches its explanation. The solution, calculator path, rounding, and units agree.

## bc-4-mcq-b-q11 — PASS

Supplied hash: `728622eb53cf2ce07a33d9ba374098fbe0a6d828484aef81b34d586ec3446e26`

The actual prompt now identifies the dashed graph as cos x in radians; f(0)=1, f′(0)=0, f″(0)=−1, giving 1−x²/2. The plotted D is the less steep downward parabola with zeroes near ±1.414. A is 1, B is 1−x², and C is 1+x²/2, matching their distractor notes and the figure specification. Raster inspection and the long description support identifying D; the prose names the dashed reference and explicitly supplies its formula. The earlier unsupported exact curvature objection is resolved. The solution mentions cosine zeroes near ±π/2 outside the shown x-window; these are mathematical extrapolation, not visible crossings.

## bc-4-frq-a-q01/a — REVISE

Supplied hash: `ea726834eead99db062418e634f2d650e722d8ddedf41e3535029da0e318f246`

Prompt: area of R, show a definite integral and report three decimals. ∫₀²(2x−x²)dx=4/3=1.333333… square units. a1 accepts equivalent correct setups; its reversed integral fails. a2 correctly requires a1 and accepts 1.333 and longer decimals beginning 1.333; 1.300 fails. a3 correctly follows arithmetic error for square units and rejects cubic units. The previous longer-decimal defect is fixed. However, a2 requires a decimal result and does not explicitly allow exact 4/3 alone, even though BC-A5 says every equivalent form earns the point; clarify explicit acceptance of exact equivalent results. Shared plot now has readable labels away from marks and shading in the inspected raster; region and descriptions agree.

## bc-4-frq-a-q01/b — REVISE

Supplied hash: `e9e9040e978c23c6330f0063778e07d53041a2b06fd62f6b1e646bfc229f5277`

Prompt: rotate R about the x-axis, show the integral and report three decimals. π∫₀²[(2x)²−(x²)²]dx=64π/15=13.404128… cubic units. b1's washer setup and inner-disk-only counterexample are correct. b2 requires b1 and properly accepts 13.404 and longer decimals starting 13.404; 13.400 fails. b3 follows arithmetic error for cubic units and correctly rejects square units. Explicitly accept exact equivalent values such as 64π/15 alone under BC-A5; the current decimal-only wording leaves this unclear. The repaired shared graph and descriptions agree.

## bc-4-frq-a-q01/c — REVISE

Supplied hash: `92be9fe2e26507f53d98e01329969bad013523d8bff94f6de47eed918d9c5c70`

Prompt: base R, square sections perpendicular to x-axis, show integral and report three decimals. ∫₀²(2x−x²)²dx=16/15=1.066666… cubic units. c1 correctly squares the side and rejects the unsquared integral. c2 requires c1, explicitly accepts rounded 1.067, truncated 1.066 and longer 1.066… answers; the example 1.060 fails. c3 follows c1 and correctly credits the side-area-volume explanation, rejecting circles. Explicitly accept exact equivalent values such as 16/15 alone under BC-A5; decimal-only wording leaves this unclear. The previously colliding shared figure labels are clear in the inspected raster.

## bc-4-frq-a-q02/a — PASS

Supplied hash: `06c2433d3cd2d7cb49b4a9d5f2079b48749689e3151519b116905394daa35416`

Prompt: find dy/dx as a function of t, showing work, for x=t+t², y=t³−2sin t, 0≤t≤2, in radians. x′=1+2t>0 and y′=3t²−2cos t, so (3t²−2cos t)/(1+2t). a1's correct and wrong-sign examples are accurate; a2 accepts equivalent expressions and consistently carried derivatives, while reversing the quotient fails. No decimal rule applies.

## bc-4-frq-a-q02/b — REVISE

Supplied hash: `01300e22326cb0802d0097859ca44ee2b62f13e4b4851aeb32963191ba11e269`

Prompt: curve length on [0,2], show setup and give three decimals. ∫₀²√[(1+2t)²+(3t²−2cos t)²]dt=10.497143944… meters. b1 correctly credits the speed integral and rejects endpoint distance; b2 requires b1, credits 10.497 and longer decimals beginning 10.497, and rejects 10.50. The previous rounding-to-key error is fixed: 10.4979 is accepted and 10.4966 is not. Clarify acceptance under BC-A5 of an exact equivalent value expressed by the correct definite integral, given that the answer criterion explicitly requires a decimal evaluation.

## bc-4-frq-a-q02/c — REVISE

Supplied hash: `5a7aba9919c43d33cd3669261d1bf30231034942a9c1b7d7b4f808e8decea946`

Prompt: find the interior t with horizontal tangent, give three decimals, justify uniqueness. q=3t²−2cos t changes sign from −2 to positive and q′=6t+2sin t>0 on (0,2); its unique root is 0.7107946878…, while x′=1+2t>0. c1 correctly requires the rate equation; c2 follows a carried rate and its worked monotonicity example is valid; c3 requires c1 and nonzero x′ and credits 0.711, 0.710, and longer decimals beginning 0.710. Thus 0.7109 earns but 0.7096 and 0.7112 do not, fixing the previous rule. A valid exact equivalent root description together with existence, uniqueness and nonzero x′ is not explicitly credited by c3's decimal-only wording; clarify its treatment under BC-A5.

## bc-4-frq-a-q02/d — REVISE

Supplied hash: `cad4d1a1be947eb8f48cc6ef87efc306163129f366777d804b8178ef7163bf35`

Prompt: find d²y/dx² at t=0.75, show setup and give three decimals with units. [d/dt((3t²−2cos t)/(1+2t))]/(1+2t)=0.9094367536… m⁻¹. d1 correctly includes the extra division and rejects its omission. d2 requires d1 and units, accepts 0.909 and longer decimals beginning 0.909, and rejects the prematurely rounded 0.910. Thus 0.9099 earns and 0.9086 does not, fixing the earlier rule. Explicitly clarify acceptance of an exact equivalent evaluated expression with inverse-meter units under BC-A5; d2 currently requires 0.909 or a longer decimal.

## Scope and limits

Keyed editorial review only, not blind solving or release approval. Examined the literal prompts, choices, solutions, distractor notes, all seven FRQ parts with scoring criteria and worked earning/non-earning examples, and the four supplied figures and specs; SVGs were rasterized and visually inspected in one local renderer. No external material or network was used. No complete form review, timed trial, independent item-hash computation, machine validation, PDF/browser rendering, or screen-reader audit was performed. A16 was excluded as requested.
