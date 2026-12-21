# Independent keyed FRQ editorial review

Reviewer: gpt-6.1-terra (OpenAI); pinned commit: 47927240. Scope: six FRQs, all 22 parts, 54 rubric points and their 108 earning/non-earning examples, solutions, methods, cross-part dependence, pacing, accessibility and the two associated figure specifications/SVG text, against the blueprint rules. Keyed editorial review, not a blind solve or an empirical timed administration. I did not run a rendering or screen-reader test; pacing judgments are estimates, not measured solving times.

Overall: REVISE. The principal mathematical keys check out; the actionable findings concern scoring precision and cross-part follow-through. The four questions of frq-b do not rely on frq-a. No further cross-question answer clue identified. The allocated 810 seconds per question and 180–270 seconds per part are plausible but unmeasured; the endpoint logarithmic-series justification in question 6(c) is relatively demanding. Both figure descriptions carry essential information; the ladder is explicitly not to scale, and the parametric figure describes direction and endpoints. The ladder SVG floor label and vertex B label both sit at y=213/212 and may visually collide; inspect rendered output for legibility.

## bc-3-frq-a-q01/a — PASS
SHA-256: `8429195156c5a128332bb2e0da98ad5e10ea99909fe0f59076dfb2549cd7ba3c`

a1–a2: velocity zeros 1.1252 and 3; first rounds/truncates to 1.125. Set-zero and later-root examples discriminate correctly.

## bc-3-frq-a-q01/b — PASS
SHA-256: `096a5b3f0a9ee6638048f2fb8f3849db66590850c8eca3daeffffd78e27452ca`

b1–b2: signed integral is 3439/1875 = 1.834133… m; 1.813 reflects the cited premature rounding. Both examples are consistent.

## bc-3-frq-a-q01/c — REVISE
SHA-256: `5dbf52857cab33169d35efdc6c2138fcdef3a060b784faa4b419bcf007b37955`

c1–c3: signs +, −, + and reversals at 1.1252 and 3 are correct; test-value examples check out. However c1 says any incorrect boundary loses the point without accepting 1.125, the rounded first zero explicitly requested in (a); accept interval boundaries at permitted three-decimal accuracy, with appropriate follow-through. c2 similarly should accept that rounded reversal time.

## bc-3-frq-a-q01/d — PASS
SHA-256: `c27a2fd3015dfe282abd2caf67eabda7813364ec8cbd232f31b90c07ce231b5f`

d1–d2: v′(2)=−0.1252, displayed −0.125 m/s². Units point explicitly follows an incorrect value; examples consistent.

## bc-3-frq-a-q02/a — PASS
SHA-256: `eef9ff5fee3142f0279e6e4520d2a8eb6651be06a536ef7bce2058be2d0bbb54`

a1–a2: velocity (1,2), speed √5 = 2.236…; both examples and dependency are consistent.

## bc-3-frq-a-q02/b — PASS
SHA-256: `e0b8ab48ddb43267e0700152db97a43ed016622a2ccd68dc2a32ed0610cdbbdc`

b1–b3: integral ∫₀²√(1+4t²)dt = 4.646783…; 4.647 rounded and 4.646 truncated accepted. Chord example is incorrect as stated.

## bc-3-frq-a-q02/c — PASS
SHA-256: `938df57eccb49519827b4a06791ef7328ad39bc18c9d2752bcf60fe67a6a6e21`

c1–c2: x′(t)=1 throughout, hence never zero; examples distinguish position and velocity.

## bc-3-frq-a-q02/d — PASS
SHA-256: `eef1dd858ffe16e059b10a3e53bffda2998f3abd24d83d6352ae3804ec6757af`

d1–d2: speed derivative at 1 is 4/√5 > 0, with units m/s²; units follow-through is explicit.

## bc-3-frq-b-q01/a — PASS
SHA-256: `b421a5ed840cfd5aacba1bd7a4fa32caa6aa8012bef62a7db9f7854edad43eef`

a1–a2: continuity on [3,7] and 7<8<10 establish an interior point by IVT. Examples support the points.

## bc-3-frq-b-q01/b — PASS
SHA-256: `c49598e4d8ecd7b23ebf1b4b54b546332450bb3ac537a18cf9603cfa283e02d8`

b1–b2: MVT hypotheses hold and the secant slope (11−6)/10=1/2. Examples support the points.

## bc-3-frq-b-q01/c — PASS
SHA-256: `046e6d16aafffee6e8b60c697bf08215c8e3facb83f0a473003e493b45bfe966`

c1–c3: trapezoid contributions 24, 34, 27 total 85 L; width and arithmetic errors receive explicit separate follow-through, as examples show.

## bc-3-frq-b-q01/d — PASS
SHA-256: `778354a0abae22840ff0de43bbeed15e6a4f130443cedf846cbc04f9e49e16c7`

d1–d2: at 3 min the volume increases at 10 L/min; examples distinguish instantaneous rate and accumulated change.

## bc-3-frq-b-q02/a — PASS
SHA-256: `958fd8fe15427854f3ac410a556777e368591d1e9e38b5028724143f59d84fe9`

a1–a3: x²+y²=225, y=12, and y′=−9(2)/12=−3/2 ft/s. The permitted chain-rule method is equivalent; scoring examples check.

## bc-3-frq-b-q02/b — PASS
SHA-256: `7be82f0d5f4f43e8c70a3b4cfc98c31936e1401334626d5c8a83fbaf5fc2bd5e`

b1–b2: dy/dx=−3/4 and Δy≈(−3/4)(0.2)=−0.15 ft. Follow-through is stated and both examples are coherent.

## bc-3-frq-b-q02/c — PASS
SHA-256: `b732aa0415a6b3fdd1bfd8a15c0a9eb2551202b2464ecb70dbdbd6c6f54943c9`

c1–c2: h″=−225/(225−x²)^(3/2)<0 on (0,15). Decreasing-slope alternative is valid; examples correctly require interval-wide evidence.

## bc-3-frq-b-q02/d — REVISE
SHA-256: `072ad8137e70a1eb6514049a8f16cab396194ca2b941795c4583e8bf88e9dd8a`

d1–d2: descending at 1.5 ft/s is correct, but d1 requires a negative rate and d2 requires 1.5 without follow-through from (a). A student who consistently carries y′=+3/2 into an explanation of upward motion or y′=−2 into a speed of 2 ft/s is denied both corresponding interpretation points despite a coherent interpretation. Specify consistent sign and magnitude follow-through from the student’s prior rate.

## bc-3-frq-b-q03/a — PASS
SHA-256: `a6db8ab0ba4df99e959f95297c7f51c0a748b260ec91dd5e93309a8e3152b112`

a1–a3: derivative √x gives ∫₀³√(1+x)dx=14/3; exact evaluation and carried derivative/endpoint errors are addressed.

## bc-3-frq-b-q03/b — PASS
SHA-256: `d4e76b6ca46a47fed5763956cde0b705cceacc347237d4a87da0403544948767`

b1–b3: limit of −1/b+1/2 is 1/2; p-integral and finite-endpoint-error follow-through are valid. Examples support the points.

## bc-3-frq-b-q03/c — PASS
SHA-256: `c15e576796e4675b092249f7afc7bc1177afd171f2d26febdb0db1aec5aec6e6`

c1–c3: ln(b+1)−ln2→∞; alternatively 1/(x+1)≥1/(2x) for x≥1. Substitution also works; examples correctly distinguish upper and lower comparison.

## bc-3-frq-b-q04/a — PASS
SHA-256: `6007f0b5f6195b1aa59079710d48aba50a83e24bed3710c6199b2b76c9b6b197`

a1–a3: derivative series is Σₙ≥₁(x−2)ⁿ⁻¹/4ⁿ = Σₖ≥₀(x−2)ᵏ/4ᵏ⁺¹ within radius. Examples and reindexing are correct.

## bc-3-frq-b-q04/b — REVISE
SHA-256: `17b16c0efcb04e3f27b501be9414be5d1b1a461aa7cbdd585a106eb619cb63ef`

b1–b3: R=4, endpoints −2 alternating harmonic convergent and 6 harmonic divergent, interval [−2,6). b2 is marked follows b1 but its earns requires the correct fixed interval and not_earned rejects a wrong radius; this conflicts with follow-through for an otherwise correctly applied erroneous radius. b3 requires b2 while requiring the correct original endpoints, leaving no clear credit for correct endpoint testing of a carried interval. Specify what mathematical errors can be carried and score the work consistently.

## bc-3-frq-b-q04/c — REVISE
SHA-256: `2f08f2556e6067aedd13412c39159d0253010cdf2052beff075bae830937f6a2`

c1–c3: the actual left endpoint gives Σ(−1)ⁿ/n=−ln2, convergent by AST. c3 expressly accepts a value consistent with an earlier endpoint substitution error but requires c2, which only credits convergence of the alternating harmonic series; c1 likewise requires −2. A valid convergence proof and sum for a carried wrong endpoint cannot satisfy c2 as written. Clarify the allowed follow-through and dependency. The integrate-geometric method must also justify passing to the endpoint (e.g. a valid endpoint theorem or direct integral argument).
