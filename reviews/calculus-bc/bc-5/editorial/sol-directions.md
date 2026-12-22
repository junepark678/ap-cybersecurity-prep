# BC-5 keyed adjudication by GPT-6.2 Sol

## bc-5-frq-a-q01/c — REVISE

d348deda32dde588718a194f292d2001a8160849ba656da36ee24c56d61fb633

Previous hash — 728796fff301245a814090c0185a1a699fbb933c67a3da2859fe395daf8330d9

Original dissenting lines — []. Astra and Terra both gave both keyed extrema at the previous hash in the 9ad07cc9 returns. Terra's c2 loss is a point-score difference. See the scoring section below.

Disposition — item-revised. Luna's change in 16cf8d65 explicitly asks for proof that the critical-time list is complete, adds temperature setup to c3 and replaces its earning example with one that shows \(T'=r=0\) and the temperature integral. These address the proof requirement and the missing mathematical work identified in sol-independent.md, lines 25–31. Three details still affect whether a response earns c3.

- The student prompt asks for proof and comparison, and c3 separately requires the written temperature setup. The supplied A4 booklet cover gives hand-response and calculator directions. Part (b) explicitly requests setup for its own calculation. Part (c) should also say to show the temperature setup, per bc-tech.md, lines 34–37. A student could give the requested proof and candidate comparison with calculator temperatures and still lose c3.
- The new c3 earning example shows the equation, setup and comparison but gives the two final times without minutes. The criterion says to require units and times. Label the two quantities in the comparison and give the final times as \(7.435\) min and \(14.000\) min so the example models the requested reporting.
- Keep the listed monotonic-interval method fully creditable. State that a sign argument can establish some of the required temperature comparisons, with any remaining comparisons justified from the temperature setup and the final values reported. For example, the rate signs give \(T(t_1)<T(0)\) and \(T(14)<T(t_2)\). Comparing \(T(t_2)\) to \(T(0)\) and \(T(14)\) to \(T(t_1)\) then suffices to establish both global extrema. This accounts for every candidate without requiring four separate numerical evaluations.

The mathematics checks. For \(0<t<\pi/0.36\), \(r''(t)=-0.9072\sin(0.36t)<0\). The rate has signs \(−,+,−\) at \(0,4,8\), giving two roots by continuity. Strict decrease of \(r'\), with Rolle's theorem, rules out three zeros on the first half-wave. For \(\pi/0.36\le t\le14\), the argument is between \(\pi\) and \(5.04<2\pi\). The sine is nonpositive and \(-1.8-0.18t<0\), so the rate is negative throughout that interval. The temperature is continuous and differentiable as modeled, so the two endpoints and two rate zeros exhaust the candidates. The prompt uses the model's derivative for this task. The table contains recorded rates for the shared trial and supplies no temperature comparison.

Bisection and Newton gave the same two critical times to the shown precision. The integrated expression \(720+(7/0.36)(1-\cos(0.36t))-1.8t-0.09t^2\) and composite Simpson integration of the rate agreed to 12 decimal places for the candidate temperatures.

| Time (min) | Temperature (°C) |
| ---: | ---: |
| 0 | 720.000000000000 |
| 0.780236102169 | 719.302804148797 |
| 7.435252270466 | 738.466242102856 |
| 14 | 690.347571653478 |

The maximum is \(738.466\) °C at \(7.435\) min and the minimum is \(690.348\) °C at \(14.000\) min. The minimum truncates to \(690.347\) °C. Its scaled distance from the nearest half-unit boundary is 0.07165, above 0.05. The maximum temperature and its time also clear the margin. Evaluating at the roots rounded to three places yields the same displayed candidate temperatures. The maximum exceeds the next highest candidate by 18.466 °C and the minimum is 28.955 °C below the next lowest.

The Unit 5 AB-common plan calls for a setup point and two justification points, with root and integral operations. A hand proof of root completeness, two numerical zeros, three integrals and a compact comparison fit about 185–260 seconds of the 270-second slot and one response page. BC-1 FRQ A01(c), the closest reasoning parallel, evaluates a sinusoidal net-rate accumulation at a single interior maximum. The kiln requires a two-root proof and both extrema. BC-2 FRQ A01 supplies the closest normalized text, mainly through the shared rate-table context. Its part (c) interprets a rate rather than establishing extrema. BC-5 MCQ A01 hands the solver a complete table for an unrelated absolute minimum. It gives away neither the kiln's critical times nor their completeness proof. BC-5 FRQ A01(b) requests an integral to a different time, and A02(d) uses signs of a different derivative to exclude vertical tangents. Neither delivers a required result for A01(c).

## bc-5-frq-b-q02/b — PASS

d40073e2bde93745c8448b9c4f80d7ef6b3d7c17a84be025078f11d2406060f9

Previous hash — 5a29a0ab5bb8ff7af43f9eaa3fe9b6e518075282159340977d3a8931e051a3f4

Original dissenting lines — []. At the previous hash, Astra and Terra both gave the exact keyed rate with units, earning 2/2 in 6 and 5 seconds respectively.

Disposition — item-revised. Luna's a7cf69a4 change identifies the later observation and asks students to show how they set up the instantaneous rate. Both requests are visible in the supplied student booklet and resolve the two concerns at sol-independent.md, lines 41–47. The stem fixes the later observation at \(t=3\), hence the requested time is \(t=6\). The new key explanation and b1 example explicitly credit the proportional-rate equation, and b1 also accepts differentiating the fitted model. An exact signed rate with correct units can still earn the independent b2 point.

From \(96/120=4/5\), \(k=\ln(4/5)/3\ \mathrm{h}^{-1}\) and \(A(6)=120(4/5)^2=384/5\) mg. The rate law gives \(A'(6)=(128/5)\ln(4/5)\) mg/h, equivalently \(-(128/5)\ln(5/4)\) mg/h. Differentiating \(120(4/5)^{t/3}\) and substituting \(t=6\) gives the same signed result. The mean rate \((96-120)/3\) addresses a different quantity and receives no setup credit. Three or four written equations fit comfortably in one page and about 60–110 seconds of the 180-second Unit 7 AB-common no-calculator slot.

The shared stem independently determines the model. B02(a) requests that model and B02(c) asks for a different threshold time. B02(d) asks for units of the constant. Those related tasks leave the fitted rate at \(t=6\) to the solver. BC-2 MCQ B08 asks for a decay-threshold time, BC-4 MCQ A12 solves a growth IVP with a given constant, and BC-2 FRQ B02(b) gives a cooling equation and asks for an initial tangent line. BC-1 MCQ B01 has the closest text match and takes an instantaneous derivative of a given product in a different context. BC-5 MCQ B12 supplies a growth constant and asks for a projected amount with a calculator. These use overlapping tools without duplicating the fit-and-evaluate reasoning, coefficients or output.

## Historical FRQ scoring

At 9ad07cc9, Terra earned c1 and c3 but lost c2 on A01(c), and Astra earned all three. Both answer-level records say `agrees: true`. Terra showed a correct explicit temperature function, located both roots, and compared the four candidate values with units. Its statement that solving \(r(t)=0\) gives two roots supplies no reason why there are no more. The then-written c2 criterion therefore supports the recorded 2/3. The then-present prompt said to compare all candidates and left the standard of completeness implicit. The point loss illustrates the directions gap. The new proof instruction closes it and the same work would still need a completeness argument to earn c2. Astra supplied a valid one using \(r'\), its two sign changes and the negative final rate. This is distinct from Terra's 1/3 at 75fb9d9f on the earlier absolute-deviation prompt, where Terra made a false claim about the number of sign changes of \(r'\). Neither is an answer-key dissent. B02(b) was 2/2 from each solver in the 9ad07cc9 scoring.

## Historical timing — BC-5 MCQ A20

The item digest is fb5aa69bf0bb1c2f08d21271572b96fb35f4141e8a5bf710d781541b823d5267 in both supplied maps and all five sealed sessions. Every answer was A.

| Sealed session at commit | Astra (s) | Terra (s) |
| --- | ---: | ---: |
| 6c45f7fc | 4 | 4 |
| 22f48ec0 | 5 | 5 |
| 0e30120d | 3 | 3 |
| 75fb9d9f | 6 | 4 |
| 9ad07cc9 | 335 | 4 |

The planned 75 seconds give a 112.5-second finding threshold. Astra's 335 seconds exceed it by 222.5 seconds, and 9ad07cc9 records open finding bc-5-F001. Astra's other MCQ A entries in that session are 4–8 seconds. Its 320-second entry in 22f48ec0 was on A24. Its A20 integrating-factor method at 9ad07cc9 is the same valid method it used in 4 and 6 seconds in two prior sessions. A direct route checks \(y(0)=1\), which leaves A and B, then uses the product rule to verify \(y'-y=e^x\) for A and \(y'-y=0\) for B. This is a short AP-scope verification and fits the easy slot. The supplied evidence supports adjudicating F001 as an isolated timing outlier and retaining the original time, with no item revision on pacing grounds. The cause of the time is unknown. The repeated Astra and Terra sessions represent two solver lines and give no student pacing distribution. The over-limit observation still requires the ledger's time finding and adjudicated time screen.

## Attribution, duplicate screening and limits

The supplied assignment attributes the two replacement edits to Luna, and the diffs isolate A01(c) at 16cf8d65 and B02(b) at a7cf69a4 under 580799e5. The draft commit c9a37147 expressly credits Luna with the original A01 drafts and Sol with earlier item, rubric and verification work. Git's human author field cannot identify the model that made either replacement. This review applies to Luna's replacement directions and criteria. The inherited kiln model and Sol's earlier authored material are context for checking their effect. They have no independent authorship review from Sol here.

I recomputed all 65 content digests at 84c99dda, 9ad07cc9 and 580799e5 and matched final20.yaml and final21.yaml. The maps differ only on the two parts above, and their slot fields and frozen plans match. I verified both seals in each of the five cited sessions against the raw answer files and checked that the score records reference those seals. The pinned five-form comparison covered 210 choices and 112 written parts. No comparison reached 0.50 or produced a structural duplicate flag in the local tool. Among literal phrase hits involving the changed parts, A26's keyed 2.5 matches the kiln table's punctuation-normalized numerals and conveys no answer or method. The reasoning comparisons above consider the five local forms and their neighboring items.

This review is keyed. The independent numerical calculations were local mathematical checks. Response-space and time estimates are editorial judgments, informed by the supplied booklet text and historical records. Calculator-engine replay, physical print, drills and guides, and fresh student-view solves were outside this review. The preceding FRQ seals are for final20 hashes and establish historical answers and point decisions. Under bc-checks/3 a revised row needs fresh agreement from two eligible independent lines and current-hash FRQ point scoring before acceptance.
