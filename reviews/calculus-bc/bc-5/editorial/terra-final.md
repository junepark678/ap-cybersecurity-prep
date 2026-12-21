# BC-5 keyed recheck — 7847c166

Reviewer: OpenAI gpt-6.1-terra. Date: 2026-12-22 (Asia/Seoul). Source: local git commit `7847c166223a374ee0219ae38219676e6f65b917`, read with `git show`; five canonical content hashes are supplied by `all10.yaml`, not independently recomputed. Consulted `terra-frq3.md`, `terra-mcq5.md`, and the rules at the pinned commit. This is a keyed editorial recheck, not a blind sealed solve, full-form or exhaustive cross-form screen. Arithmetic checked independently; no timed trial, rendered print or screen-reader accessibility test. Earlier reviews' other findings are not re-adjudicated here.

## bc-5-frq-a-q01/a — PASS

Hash `dc3de3faae407ff8985f608754a888bc09de351c4115a30513c154394ad6accc`.

Left and right endpoint sums are −0.2 and −53.6, so the requested difference is 53.4 °C. The new a1 explicitly accepts the four grouped width-times-rate-difference contributions, addressing the earlier exclusion. Its earning example sums to 53.4; its non-earning example asserts 54.4 for the same terms and is arithmetically wrong as described. a2's 53.4 and reversed −53.4 examples match the required order; a2 depends on a1. BC-3 B01/c's trapezoids differ from subtracting endpoint estimates. No identified numeric clue transfers the answer. The table alt includes all rates, times and units; rendering untested. AB-common Riemann sums.

## bc-5-frq-a-q01/c — REVISE

Hash `5ac6b11d20a9ceb7a847034a52efadca9a50d2a92349bfe4850d615f54f1697a`.

The endpoint and critical-time deviations are 0, 0.697196, 18.466242 and 29.652428 °C at 0, 0.780236, 7.435252 and 14 minutes, respectively. The keyed maximum and rate-zero exhaustion argument are correct. The revised c1–c3 credit equivalent global sign or bound arguments, addressing the earlier scoring restriction; their other examples and numerical comparisons are consistent. **However c3's earning example falsely claims that negative rate makes absolute deviation increase throughout the interval after the later zero.** At t=8 it is 18.067, below 18.466 at the zero; it decreases until temperature returns to its initial value, then increases. Replace that claim with comparison of endpoint deviations on the monotone-temperature interval, or split at the return to the initial temperature. Also clarify c2/c3's `not_earned` omission language so an omitted candidate ruled out by an accepted bound is not penalized. BC-1 A01/c maximizes temperature, whereas this compares absolute deviations on both sides. No identified clue gives the answer. Table alt includes values and units; rendering untested. AB-common extrema and accumulation.

## bc-5-frq-a-q02/a — PASS

Hash `9b06e8f6251805456c13e65a916045610a23e9cb68af4b1dc8348a6782ea20b5`.

At 0.66, the corrected point is (2.088667483, 1.621025095), derivatives are (−3.216706506, 0.850251300), slope −0.264323555 and intercept 2.173109109 m. The corrected solution and a3 earning example agree with the key 2.173. All a1–a3 earning and non-earning examples are consistent, including the incorrect radial derivative and slope-only responses. BC-1 and BC-4 A02/a use derivative ratios but this also constructs a polar point and intercept; B03/a does not supply it. Polar figure spec, alt and long description identify the curve, domain and endpoints; actual print and assistive rendering untested. BC polar differentiation.

## bc-5-mcq-b-q13 — REVISE

Hash `b08c4bf69209a280d1c755b4b4779bbddfa0ff98e4f87a0c97d5477b2374cd96`.

The key is mathematically sound: the omitted index is 6; 5(0.51)^6/6 = 0.014663573… ≤ 0.015, so A is the smallest listed guaranteed bound. The additive constant adds no error. B, C and D follow the stated index, denominator and exponent mistakes. No figure; BC alternating-series error.

**Same-form adjudication with B04/b:** both slots require `u10-alt-error`, but skill overlap alone does not establish a repeated constant-stripped solution. Here B13 identifies the omitted logarithm term, checks decreasing magnitudes, scales it and selects a rounded bound. B04/b instead sums an integrated polynomial, establishes a signed overestimate and a strict tolerance at the endpoint, using an integrated pointwise error (or separately justified endpoint series). That additional integration or endpoint justification and direction proof change the solution skeleton, not merely constants. B04/b's prompt states no first-omitted-term rule; neither prompt supplies the other's numerical result or method explicitly. Thus I do not sustain the earlier same-form duplicate or direct-clue finding solely on shared alternating-error reasoning.

**Remaining cross-form duplicate concern:** BC-1 FRQ B04/c also checks an alternating series' decreasing-to-zero hypotheses and calculates the magnitude of its first omitted term as a bound at a specified point. Removing constants, B13 follows that same central route; its scale and multiple-choice rounding/selection add arithmetic, rather than an additional proof or integration. Under the rules' prohibition on repeated skeletons across forms, revise B13 or obtain a documented adjudication of this pair; do not mark its duplicate screen clear merely because B04/b differs.

## bc-5-frq-b-q04/b — PASS

Hash `09a03330185eb9293256b2b39451075f6af5dcf89077030d0691e99181c24fa9`.

The exact sum is 1/2−1/12+1/30 = 9/20. With P(t)=t−t³/3+t⁵/5, derivative comparison gives 0<P(t)−arctan(t)≤t⁷/7 for 0<t<1, hence integration yields 0<9/20−F(1)≤1/56<1/50; this establishes both direction and endpoint tolerance without assuming endpoint series convergence. The b1–b3 earning and non-earning examples match their criteria, including the negative tail indicating an overestimate and the incorrect 13/30 sum. The accepted alternative of a separately justified endpoint series is also valid. Same-form B13 comparison and clue assessment are above; its shared strand does not alone make a repeated skeleton. BC-1 B04/c directly evaluates an omitted term at an interior point, without the integrated-error or endpoint proof here. No figure; BC series and error analysis.
