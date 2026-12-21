# BC-5 keyed re-review of four MCQs

Reviewer: OpenAI gpt-6.1-terra; 2026-12-22 (Asia/Seoul). Offline archived commit `c31d9e4e6b620ff754c2c9e024d76d2c01d7a794`; canonical hashes below supplied by `all9.yaml`, not independently recomputed. Keyed editorial review, not blind or timed. Compared archived forms 1–5, especially the cited method neighbors; `dupes9` has no normalized 5-gram pairs at or above 0.50, which does not detect mathematical duplication. Sampled `numbers9.tsv` and checked `dupes9/leaks.md`; this is not an exhaustive adjudication of all numerical overlaps. Timing estimates are editorial, not measured. No explicit written scope designation was found for these MCQ slots. Each embedded slot agrees with the corresponding blueprint fields; the blueprint's choice-4 response format is met by four choices. Figure was rendered with rsvg-convert and visually inspected at native 381×403 pixels; final print layout was not tested.

## bc-5-mcq-a-q16 — PASS

Canonical hash: `bd4f11391d669982c8dc4b336d546a1b31ad793122eb41f0f2c60062f76ea4ab`.

C=9: dy/dt is positive on 0≤y≤2 and T=∫₀²dy/((y+1)(y+4))=(ln 2)/3; ln 8=3 ln 2, so k=9. A=1 follows using 3 rather than 1/3 in T; B=3 drops that coefficient; D=15 follows the documented mistaken root substitution and coefficient 1/5. All distractor notes now give reproducible errors, addressing the earlier weak A/D. Exact, no calculator; slot hard, 170 s, estimate 100–170 s. No figure.

Comparison: `bc-1-frq-b-q03/c` also separates a rational IVP and integrates partial fractions, but solves a logistic model for y rather than finding an elapsed time and logarithmic multiplier. The core technique repeats, with different output and algebra; no direct answer transfer identified.

## bc-5-mcq-a-q22 — PASS

Canonical hash: `7119c9e93282bcc160cc6821eaaeb1884818f40d82d723b397af3aa958d42c41`.

B=6: sin(3θ)≥0 on the stated interval, making the square-root curve outermost; (1/2)∫₀^(π/3)18 sin(3θ)dθ=6. A=0 follows the documented incorrect sine antiderivative, C=18 omits the chain divisor, D=54 multiplies by 3 rather than dividing. The prior unsupported A/C explanations are replaced by explicit arithmetic, although the errors are elementary. Exact, no calculator; hard slot 170 s, estimate 60–120 s, potentially easier than the designation. No figure.

Comparison: `bc-2-frq-a-q02/a` likewise integrates half a difference of squared radii, but finds an intersection and evaluates a different numerical area. No direct value transfer identified.

## bc-5-mcq-a-q25 — PASS

Canonical hash: `72c13a1865124e8f7677b59848655f622ae37a50bbca213daf6565d435775c71`.

B: at t=−1 velocity is (−1.9,3), so up and left. A reverses both signs, C reverses horizontal only, D reverses vertical only; the earlier A explanation is corrected. Rendered SVG now has a 315×332.5 px plotting window and legible separated endpoint labels at native size; path and arrow point from (1.32,−1.728) toward (0.56,−0.512), consistent with the equations and long description. The intermediate points also agree. The global arrow and long description reveal the direction here, making the item easier, but both are accurate and support its graphical interpretation. Final page-scale/print legibility remains unverified. Medium, noncalculator, 120 s; estimate 35–80 s.

Comparison: `bc-3-frq-a-q02` uses a different parametric trajectory and motion tasks. `dupes9/leaks.md` flags numbers 1 and 2 from `bc-5-mcq-a-q10` in this stimulus; these do not supply the velocity signs.

## bc-5-mcq-b-q13 — REVISE

Canonical hash: `b08c4bf69209a280d1c755b4b4779bbddfa0ff98e4f87a0c97d5477b2374cd96`.

Item mathematics independently passes: first omitted index is 6 and decreasing alternating magnitudes give error ≤5(0.51)^6/6=0.014663573…, which rounds upward to A=0.015 and remains a valid bound. The actual error is about 0.0102243, so all listed choices are bounds and A is smallest. B=0.035 uses k=5; C=0.088 omits the denominator; D=0.113 uses power 4 and denominator 3. The −2 adds no error. Calculator evaluate, hard, 220 s, estimate 60–120 s, generous. No figure.

The prior direct clue is resolved: archived student-facing `bc-5-frq-b-q04/b` no longer states the first-omitted-term rule or B13's number. However, both questions on the same form ask students to bound an alternating-series approximation error using the first omitted term; B04/b adds error direction and a nontrivial endpoint justification, while B13 calculates and scales the bound. This is substantial repeated central reasoning, even though no numerical answer transfers. Revise one task or explicitly accept this overlap at form level. Across forms, `bc-2-mcq-b-q09` instead solves for minimum term count at a tolerance; `bc-4-mcq-a-q13` asks for a signed interval from an already supplied omitted term; `bc-1-frq-b-q04/c` also computes an alternating-series error bound for a different approximation.
