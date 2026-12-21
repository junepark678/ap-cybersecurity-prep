# Keyed re-review — BC-4 FRQ A01 and A02

Reviewed git archive of commit `49b193c7e491128e5f33759022e8671535027baf`, using local material and independent calculations. Part hashes below are copied from `hashes-b.yaml`, not independently recomputed. PASS means no specific defect found, not release approval; REVISE identifies remaining defects. All seven parts and every change in the two item YAMLs and shared figure were checked. Policy reference: local `docs/drafting/calculus-bc-blueprint-rules.md` BC-A4 requires rounded or truncated three-place values and longer decimals agreeing with the reference in the first three places.

Shared figure — REVISE: the wider window fixes the earlier right-edge clipping. I rendered the archived generated SVG with `rsvg-convert` at 2x and visually inspected it: the `y = 2x` label runs through the line, parabola and hatching; `y = x^2` touches/overlaps the parabola; `(2, 4)` overlaps the curve near the point; `(0, 0)` overlaps the point and axes. Reposition labels clear of marks, curves and hatching and visually recheck. Curves, shaded region and marked intersections otherwise match the mathematical description; the figure still draws the curves only to x=2.1 as its description states, even though the window now extends to 2.8. The shared figure issue affects all three A01 parts.

## bc-4-frq-a-q01/a — REVISE
Hash: `e21a0e1785912c2378434fba8c7d9361570827771e40787862e3fbd5af233399`
Area ∫₀²(2x−x²)dx = 4/3 = 1.333333… square units; both three-place rounded and truncated values are 1.333. a1 correctly requires upper-minus-lower; its reversed-integrand example fails. a2 correctly requires the integral and evaluation, but still says only “1.333 to three decimal places” and does not explicitly accept longer consistent decimals (e.g. 1.3333), the earlier unresolved rubric ambiguity. a3 correctly awards square units with arithmetic follow-through; cubic units fail. Also fix the shared figure collisions.

## bc-4-frq-a-q01/b — REVISE
Hash: `0b05b606f29046768d1c57b21de6f60a0fffaa17ca2b33bc08643fdd88c290db`
Volume π∫₀²(4x²−x⁴)dx = 64π/15 = 13.404128… cubic units; rounded and truncated are both 13.404. b1 setup and examples are correct: the revised non-earning explanation now correctly identifies the inner disk alone and omission of the outer disk. b2 requires b1 and accepts consistent additional decimals; 13.400 is wrong. b3 correctly recognizes cubic units with arithmetic follow-through. Revise the shared figure collisions.

## bc-4-frq-a-q01/c — REVISE
Hash: `e588da1c8e7a324be1d31dd8eb6a80afa667722ee5062a645ea71540fa62186d`
Volume ∫₀²(2x−x²)²dx = 16/15 = 1.066666… cubic units; 1.067 rounded and 1.066 truncated are now both in accepted metadata, and the revised criterion accepts consistent additional decimals. c1 correctly requires squared side and full bounds; unsquared fails. c2 requires c1 and has correct evaluation and examples. c3's revised solution and earning example now explain the side, square area and integration to volume; the circle example fails correctly, with follow-through allowed. The criterion's 1.067 wording could explicitly name 1.066 alongside the metadata for clarity. Revise the shared figure collisions.

## bc-4-frq-a-q02/a — PASS
Hash: `06c2433d3cd2d7cb49b4a9d5f2079b48749689e3151519b116905394daa35416`
The derivatives are x′=1+2t and y′=3t²−2cos t, so dy/dx=(3t²−2cos t)/(1+2t), with positive denominator on the interval. a1 correctly requires both derivatives and rejects the sign error. a2 correctly requires vertical rate divided by horizontal rate, allowing explicitly consistent carried derivatives; reversed quotient fails. No decimal acceptance applies.

## bc-4-frq-a-q02/b — REVISE
Hash: `504051d4e76c730c44f25edf98175357c96e412a19de974f361bfb40ec5f5016`
Length ∫₀²√[(1+2t)²+(3t²−2cos t)²]dt = 10.497143944… meters; rounded/truncated are both 10.497. b1 setup and endpoint-distance counterexample are correct; b2 properly requires b1 and rejects 10.50. The new longer-decimal rule instead requires rounding to 10.497: 10.4979 agrees in the first three places as BC-A4 requires but rounds to 10.498 and is excluded, whereas 10.4966 rounds to 10.497 but does not agree in the first three places. State the policy's first-three-place agreement, not rounding to the key.

## bc-4-frq-a-q02/c — REVISE
Hash: `cc9365e54d6180088f88e1f28349b163afee9fc58baf84c608b86c0850649bc3`
Set q(t)=3t²−2cos t=0. q(0)=−2, q(2)>0 and q′=6t+2sin t>0 on (0,2), so the unique root is 0.7107946878…; x′>0. c1 correctly requires the rate equation; c2 correctly accepts a valid at-most-one argument, including for a carried rate, and rejects one calculator zero alone. c3 correctly lists 0.711 rounded and 0.710 truncated and requires nonzero x′. However, the new longer-decimal instruction accepts anything rounding to either value: for example 0.7096 rounds to 0.710 but disagrees with the reference in its first three places; 0.7112 rounds to 0.711 but likewise disagrees. Replace with agreement with the reference in the first three places. Examples otherwise align; the solution supplies existence as well as uniqueness.

## bc-4-frq-a-q02/d — REVISE
Hash: `3ef284d6a6df3d103a24a4e29d59029f54c743ffd99deb9fe632166ad4666d92`
At t=.75, d²y/dx² = [d/dt((3t²−2cos t)/(1+2t))]/(1+2t) = 2.273591884…/2.5 = 0.9094367536… m⁻¹. Rounded and truncated are both 0.909. d1 correctly requires differentiation of slope and division by x′; the missing-division example fails. d2 has correct units, dependency and premature-rounding example (2.274/2.5 gives 0.910). The new longer-decimal instruction rejects 0.9099, which agrees in the first three places but rounds to 0.910, and accepts 0.9086, which rounds to 0.909 but disagrees in the first three places. Replace it with the BC-A4 first-three-place rule, preserving the separate premature-intermediate-rounding exclusion.

Limitations: keyed editorial review, not blind solving. Hashes copied from the supplied manifest rather than independently recomputed; no timed trial, full-form clue/duplicate screening, machine validation, browser accessibility audit, or external exam material. Rendering inspected with one local SVG renderer and font environment; other rendering environments were not checked.
