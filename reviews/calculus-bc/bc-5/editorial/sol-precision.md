## bc-5-frq-a-q01/c — PASS

d723f3d0773a9bf1a0dabe81963e6c1ad3023bce7ceedfed5a988f989b0eef4f

Previous hashes

- Historical, final20.yaml at 9ad07cc9 (`supersedes_hash`) — 728796fff301245a814090c0185a1a699fbb933c67a3da2859fe395daf8330d9
- Intermediate, final23.yaml at 906c43c6 — 1daf089958320be680b076e53304daea0016809e71b4a8af1fb1b1646c4682f1

Original dissenting lines — `[]`. I verified both historical answer-file seals and their matching point-score records at 9ad07cc9. Astra and Terra agreed with both extrema in 15 and 25 seconds, respectively. Astra earned c1, c2 and c3. Terra earned c1 and c3. The c2 deduction stands because Terra located both roots and compared all four temperatures without proving that the list was complete.

Disposition — `item-revised`. The prompt now explicitly requires a proof of critical-time completeness and a temperature setup. The c3 rubric accepts comparisons established by monotonicity and requires the temperature setup for the remaining comparisons. The key agrees with the recomputation. The two issues in sol-final.md are resolved at c21d2411.

- The c3 example now says \(r<0\) on \([\pi/0.36,14]\). This is consistent with \(r(4)=4.420208437\ldots\) °C/min and with the full rate sign pattern. The example identifies both rate zeros for c1 and compares all four candidate temperatures with a setup, times and units for c3. The brief mention of monotonicity is unnecessary to that numerical comparison. The c2 example illustrates the separate completeness argument.
- For a decimal beyond three places, c3 now explicitly uses the first three decimal digits of the unrounded reference, including for times. For the minimum \(690.347571653\ldots\), \(690.348\) (rounded), \(690.347\) (truncated) and \(690.3475\) (matching prefix) earn credit with the required work and units. \(690.3481\) fails the prefix rule. This implements the blueprint precision rule.

The model gives \(T'=r\). Continuity and the signs \(r(0)<0<r(4)\) and \(r(8)<0\) give a zero in each of \((0,4)\) and \((4,8)\). On \(0<t<\pi/0.36\), \(r''(t)=-0.9072\sin(0.36t)<0\). Strict concavity excludes three zeros because the middle zero would have to lie strictly above the chord joining the other two. On \([\pi/0.36,14]\), \(0.36t\) lies in \([\pi,5.04]\subset[\pi,2\pi]\) and \(-1.8-0.18t<0\), so \(r(t)<0\). The two roots and two endpoints exhaust the candidates by continuity of \(T\) on the closed interval and differentiability in its interior.

Bisection and Newton agreed on both roots within \(10^{-12}\) min. Composite Simpson integration of \(r\), with \(720\) added, agreed with \(T(t)=720+(7/0.36)(1-\cos(0.36t))-1.8t-0.09t^2\) within \(1.2\times10^{-13}\) °C at the four candidates.

| Time (min) | Temperature (°C) |
| ---: | ---: |
| 0 | 720.000000000000 |
| 0.780236102169 | 719.302804148797 |
| 7.435252270466 | 738.466242102856 |
| 14 | 690.347571653478 |

The maximum is \(738.466\) °C at \(7.435\) min and the minimum is \(690.348\) °C at \(14.000\) min. Using the critical times rounded to thousandths preserves the displayed candidate temperatures. The signs of \(r\) between the endpoints and roots are negative, positive and negative in order. Those signs give adjacent comparisons. Evaluating \(T(t_2)>T(0)\) and \(T(14)<T(t_1)\) then settles the two remaining comparisons for a monotonicity solution.

The three points fit the frozen AB-common Unit 5 slot. c1 identifies the rate-zero setup, c2 establishes completeness and c3 gives a supported comparison and both contextual answers. c3 depends on c1, so a sound comparison with an incomplete root-count proof still receives c3. Calculator root and integral operations match the plan. The proof and comparison fit the 270-second allocation and one response page by editorial estimate.

Attribution and limits. The assignment and local replacement history attribute the replacement to GPT-6 Luna. The replacement edits are isolated in 16cf8d65, bccc42fe and c21d2411. Commit c9a37147 and drafts.md credit GPT-6.2 Sol with work on the superseded A01 and record GPT-6.3 Astra’s earlier application of the decimal-prefix convention. Git records the edits under a human committer identity. This independent keyed review covers Luna’s replacement wording and scoring guidance. The inherited model and rubric serve as context for verifying the replacement.

This review used pinned Git objects and supplied local evidence offline. I recomputed the four A01 canonical part hashes at each of the three revisions and matched all three maps. The final23-to-final24 map change is confined to A01(c). This pass is keyed adjudication only. Current-hash blind solves, point scoring, calculator-engine replay and rendered print inspection are outside this review. Under bc-checks/3, the revised row still needs fresh agreement from two eligible independent blind solver lines and current-hash point scoring.
