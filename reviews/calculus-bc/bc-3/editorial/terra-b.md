# Independent keyed review: BC-3 MCQ B q01–q13

Reviewer: OpenAI gpt-6.1-terra; 2026-12-22 KST. Pinned revision: `b6d1e92b5a26191961f0b6677fae5445bdbbc954`. Hashes below are the complete supplied canonical hashes from `hashes-b6d1e92b.yaml`; they are identifiers as supplied, not independently recomputed. Item texts, q06 figure specification and SVG were read directly from the pinned Git revision. Independent arithmetic used standard-library calculations, numerical Simpson integration and bisection where useful. Calculator compatibility is assessed from the stated functions and inputs, not an actual device run; accessibility is assessed from source descriptions, not a screen-reader/rendering test. Syllabus fit and timing are informed judgment, not a formal standards or field-timing audit. No outside sources consulted.

**Concrete defects**

1. **q03 accessible table description:** its alt text says `x = f''(x); 1 = −12; 3 = −2; 5 = 5`. Read literally, this asserts false equalities and omits the pairing relationship. Replace it with, for example, “For x equal to 1, 3, and 5, f double prime of x is respectively −12, −2, and 5.” The actual table and keyed calculation are correct; the impact depends on whether the presentation exposes this alt text.
2. **q12 calculator path:** the specified `derivative` operation is evaluated only at x=1, yet its readout claims the general formula `f'(x)=1/(x+1)`. A numerical derivative at one point gives only 0.5 and cannot establish the function for the root operation. Obtain the derivative analytically as the solution does, or specify an appropriate supported symbolic operation. The root input and answer remain correct.

## Item review

### q01 — pass
Hash: `f164b2758352a515bbba020ec5784973866d60cb63cefb055b6ead253c3d3c6f`. Independently, sin(5x)/(7x) tends to 5/7 = 0.714285714; values at ±0.003 are 0.714258929 and at ±0.001 are 0.714282738. Key C, 0.714, is correctly rounded. A is the degree-mode limit 0.01247, B is 1/7, D is 7/5; all distinct and their stated errors match. Explanation and table inputs agree; radian mode and parentheses are specified and the odd-step sequence skips the undefined zero. Text-only access is adequate. Trigonometric limits fit BC; 110 seconds is plausible.

### q02 — pass
Hash: `eb3d491402ced834dfbf9b967c769a133be4cffe03b19a58d878378db004766f`. Independently ∫R = 45(1−e^−0.8) = 24.780196615 and ∫S = 10, hence net removal 14.780196615 kJ. Key B, 14.780, is correctly rounded. A = 2(R(2)−S(2)) = 2.1758427; C omits entry; D adds entry: 34.780. The signs, units and explanation agree. The stated definite-integral input is standard with the entire S term subtracted. Text access adequate; net accumulation fits BC; 160 seconds plausible.

### q03 — revise accessibility
Hash: `0e60fb4a4b121e7dcdc5112f757490d80d78f67f6b08700dffbfab6cbdff4e71`. Since f'' increases from −12 to 5, max |f''| = 12; the degree-one Lagrange bound is 12·(5−1)^2/2 = 96. Key A is exact, so no rounding. B = 12·4^3/6 = 128; C = 17·16/2 = 136; D = 12·25/2 = 150; stated errors match. Explanation is valid and no calculator is needed. The visible table is sufficient, but its alternate text is incorrect as described above. Taylor remainder bounds fit BC; 160 seconds plausible.

### q04 — pass
Hash: `5d7329c044d745b2dec5510269d10921951905dec2cc7d6028cb92a51e323e2b`. Independent numerical integration gives 0.5763325744, so key D, 0.576, is correctly rounded. A = result/ln(10) ≈ 0.250; B = integral to 1.05 ≈ 0.289401; C = 2.1 f(2.1) ≈ 0.439176. The explanation, bounds, parentheses, and calculator integral input agree. Text access adequate; definite integrals fit BC; 110 seconds plausible.

### q05 — pass
Hash: `93314d399d025f173b38db85824fa821a84489f4e605543164ecac4496ecc7b0`. x(1)=2+∫₀¹e^t dt=1+e=3.718281828; key C rounds to 3.718. A=e−1=1.718; B=2+1−e^−1=2.632; D=2+e²−1=8.389, matching the stated mistakes. Explanation correctly gives y(1)=1.632121 as extra context; integral path produces x displacement and requires adding 2 as explained. Text access adequate; parametric motion fits BC; 220 seconds is generous but plausible.

### q06 — pass
Hash: `2eea6dc3e03c6e6a53b9635673e99b4b5c72e5c3d54dcaf3ef910ec75cea5386`. From the pinned SVG and spec, the integrand crosses from positive to negative at −1 and negative to positive at 1. FTC gives F'=f; hence F decreases on (−1,1), with local max at −1 and local min at 1: key D, exact statement, no rounding. A reverses the middle behavior and mislabels the second extremum; B reverses behavior before the first zero and mislabels its extremum; C correctly states the later increase but mislabels its extremum. Solution is correct, no calculator needed. The long description accurately conveys sign crossings and shape, though the shorter alt alone does not; effective access depends on delivery of the long description. Accumulation/FTC fits BC; 160 seconds plausible.

### q07 — pass
Hash: `90dd567f84d6e2a482f7581a2b3b9378e14dfd0276299577505cbdc55d727257`. Curves meet at π/4; integrating cos−sin then sin−cos gives 2(√2−1)=0.828427125, key A, rounded 0.828. B is the interval width π/2 rounded to nearest half unit = 1.500; C is ∫(sin+cos)=2; D adds π/2 to the correct area, yielding 2.399223; notes match, though B and D are weak errors. Explanation and intersection/absolute-difference integration inputs work in radian mode; the full-precision π/2 is used. Text access adequate. Area between curves fits BC; 160 seconds plausible.

### q08 — pass
Hash: `958aaec8893bc3f95976b26ffecbc99bd32ac0eaff784b297f7969742f8f72ab`. v(1.34)=2.52(1.34)^2−11.44(1.34)+8.91=−1.894688, so speed is 1.894688 and key B rounds to 1.895. A reports signed velocity, C is s(1.34)=3.68969536, and D is |s''(1.34)|=4.6864; all match the distractor notes and thousandth rounding. Explanation and numerical-derivative path agree. Text access adequate; rectilinear motion fits BC; 160 seconds plausible.

### q09 — pass
Hash: `9337ea8c27e01c72a9bd0096c4dbd6f8d24a8605b25794860c210530c4be16c6`. R=pq and R'=800e^−.043p(1−.043p)+260e^−.024p(1−.024p). Independent bisection gives p=27.572761383 and revenue ≈10438.774; key C rounds to 27.573. R' is positive below 1/.043 and negative above 1/.024; both terms decrease between those endpoints because kp<2, establishing the unique maximum. A is the demand-maximizing endpoint; B and D are the separate-component peaks 1/.043 and 1/.024. Explanation and specified graph window/maximum input agree and include the peak; actual device precision was not tested. Text access adequate; optimization fits BC; 220 seconds plausible.

### q10 — pass
Hash: `f7977874d97fdb16cd676f50b71f4baf4589aad0b03137aff58bd160f6b62f56`. At x=1.63, solving 1.63²+2e^y+3y−10=0 yields y=0.864753249865; strict positivity of its y derivative ensures uniqueness. Implicit differentiation gives y'=−2x/(2e^y+3)=−0.420708118, key A rounded −0.421. B uses −x²/denominator ≈−0.342877; C substitutes x in the exponent ≈−0.246825; D loses the negative sign. Explanation, root interval and substitution into evaluation input agree; variable substitution is explicitly explained and calculator root is sufficiently precise. Text access adequate; implicit differentiation fits BC; 160 seconds plausible.

### q11 — pass
Hash: `da3b56c540d41f07f878a3cb1e3b3c0e57ed992a826db2ed435d722a2f2217a4`. Euler updates with h=.2 give 1.2, then 1.2+.2(.8)=1.36, then 1.36+.2(.56)=1.472. Key B is exact to the displayed three decimals. A stops at step 1; C freezes initial slope, 1+3(.2)=1.600; D uses y'=y and gives 1.2³=1.728. Explanation and arithmetic path are correct; ordinary calculator evaluation suffices. Text access adequate; Euler's method fits BC; 160 seconds plausible.

### q12 — revise calculator path
Hash: `3cb47ed8208f727b5fb60301bf7534f8089b5ae7aba07ca267147e77f748b026`. f is continuous and differentiable on the stated interval, and its secant slope is ln 2. Solving 1/(c+1)=ln 2 yields c=1/ln 2−1=0.442695041, key D, correctly rounded 0.443; monotonic derivative makes it unique. A and B are unsupported guesses, C gives the root rounded to one decimal as 0.400; these are distinct, although A/B are weak distractors. The mathematical explanation and root operation are correct, but the derivative path asserts a symbolic formula from a point derivative as noted above. Text access adequate; MVT fits BC; 160 seconds plausible.

### q13 — pass
Hash: `0bd666c7f93afb0cf2612d2b6496c0cafef57ac724a32aa92bf21a2db3467a0a`. Both radii lie in [1,3], and on every ray the shared region extends from 0 to min(2+sin θ,2−sin θ)=2−|sin θ|. Thus A is the exact common-area setup; integrating independently gives (9π/2)−8≈6.13717, with no rounding required by the item. B sums both full areas, C squares the radial gap, and D uses the larger radius; these do not equal A. Explanation is sound, no calculator needed. Text and displayed expressions provide access without a figure. Polar area fits BC; 220 seconds plausible.
