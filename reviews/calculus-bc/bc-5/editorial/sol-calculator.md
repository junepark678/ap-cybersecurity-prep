# BC-5 keyed adjudication by Sol

## bc-5-mcq-a-q05 — PASS

`40905c43c63c35a502f4b6ec2dc88bae891db87fbda59940970732ef36301803`

Previous hash — `362f7f211eccb9c692cc0a8273c73d16eea98af9b683f8b5b04439eb2f2906b3`

Original dissenting lines — `[]`. Astra and Terra both selected D on the previous hash in 5 and 3 seconds, respectively.

Disposition — `item-revised`. The prior wording “can apply once nearby” allowed a reading that capped the number of permissible applications at one. The revised D states the punctured-neighborhood hypothesis directly and retains the correct key.

The numerator and denominator tend to zero and are differentiable on \((-1/4,1/4)\). The denominator derivative is \(2x\), which is nonzero everywhere in that interval except at zero. The first derivative quotient is \((2/(1+2x)-2)/(2x)=-2/(1+2x)\) for \(x\ne0\), so its limit is \(-2\) and the initial application is valid. In its unsimplified form, the derivative quotient is again \(0/0\), and its denominator derivative is 2, so a second application is also permissible and gives the same result. A tests the denominator derivative at the excluded point. B imposes a condition on the numerator derivative there. C incorrectly rules out another application. D is uniquely correct.

The task assesses selection of a calculus procedure under the frozen analytic logarithmic `u4-lhospital` slot. Substitution and one derivative check suffice by hand within the 120-second medium allowance. The nonnumeric options have comparable lengths. The student-facing A05 in each supplied booklet shows its stem and all four choices together.

BC-1 A11 uses similar cancellation but asks for the value of an exponential limit, and BC-3 A20 asks for a ratio from tabulated derivatives at a common zero. BC-5 A03 is the closest same-form item because it uses the same logarithm and approach point. A03 asks for the value of a first-order logarithmic limit. Its student-facing stem only states the punctured domain, and its choices do not supply A05's condition on the denominator derivative or the decision about reapplication. A05 in turn does not give A03's value. The assessed decisions and solution skeletons remain distinct.

## bc-5-mcq-b-q03 — REVISE

`3c6b5c546ad721884ccf9687264c28860a9a4cafa7689643197823aabfde680b`

Previous hash — `875abfb3ca80ac1a008f6a32c3f434ad17dada12554e076666c5eaf6bb52cf2f`

Original dissenting lines — `[]`. Astra and Terra both selected D on the previous hash by hand in 4 and 3 seconds, respectively.

Disposition — `item-revised` describes the replacement of the prior worked solution and table path. The numerical repair and key pass. The current item still needs revision for the frozen calculator-active slot.

For \(x>0\), division by \(x\) gives \((3+\sin(x)/x)/\sqrt{7+4/x^2}\). Boundedness of sine gives a limit of \(3/\sqrt7\). Equivalently, put \(u=1/x\) and squeeze between \((3-u)/\sqrt{7+4u^2}\) and \((3+u)/\sqrt{7+4u^2}\). The reference is \(1.1338934190276816816\ldots\), which rounds to D, \(1.134\), and truncates to \(1.133\). In units of \(0.001\), its distance from the nearest half-integer or integer is \(0.1065809723\), clearing the \(0.05\) margin. Rounding \(\sqrt7\) prematurely to \(2.646\) still gives \(1.134\). The ascending distractors are distinct and match the recorded errors, giving zero, \(3/7\approx0.429\), and \(3/(\sqrt7+4)\approx0.451\). The stem and choices pose a determinate mathematical question and appear together in both supplied booklets.

I independently evaluated the documented expression with sine in radians, range reduction and a Taylor series in decimal arithmetic. Start x = 20,000 and Step = 20,000 put all 21 rows, through 420,000, within the evaluator's strict trigonometric argument bound of \(|x|<2^{19}\pi\approx1{,}647{,}099.33\). The old inputs 500,500,000 and 1,000,000,000 exceed that bound and trigger `illConditioned`. The old input 1,000,000 falls within it.

| Input x | Independent value | Six decimal places | Eight decimal places and pinned table display |
|---:|---:|---:|---:|
| 20000 | 1.13390441669594328443 | 1.133904 | 1.13390442 |
| 40000 | 1.13390236278426310074 | 1.133902 | 1.13390236 |
| 60000 | 1.13389945041128341957 | 1.133899 | 1.13389945 |

Every sampled value rounds to 1.134 at three decimal places, and their errors decrease from about 0.00001100 to 0.00000603. Fixed six significant digits would yield 1.13390 for all three, displayed without the trailing zero as `1.1339`. Running the pinned `formatColumn` over the full 21-row column selects nine significant digits to distinguish adjacent unequal cells. For these values that yields the eight decimal places above, exactly as printed in the proposed solution and path. The squeeze argument establishes the limit.

The slot requires a table operation to finish in time under “Calculator classes” in the blueprint rules. The stem requests the rounded limit and supplies no table-dependent task. The two historical solves demonstrate the short hand route on the identical stem and choices. In fact, the exact limit exceeds 1 because \(\sqrt7<3\), so only D can represent it even if a student never computes a decimal. The supported table run fits within the 160-second medium allowance, but the current question can be solved far inside that allowance without a calculator and the option magnitudes bypass the requested precision. A revision should make the table operation consequential to the answer and remove that shortcut.

BC-2 A11 compares the two tails of an exponential ratio, BC-4 B01 identifies a vertical asymptote from a rational graph, and BC-2 FRQ B02(d) interprets an exponential cooling asymptote. BC-3 B01 also uses a calculator table for a trigonometric limit, in that case a two-sided estimate near finite zero using the local sine ratio. BC-4 A11 presents a squeeze of \(\sin x/x\) near zero. None poses the same positive-infinity comparison of dominant linear and radical growth or supplies its limiting coefficient ratio. I found no cross-item leak into B03.

## bc-5-frq-a-q01(c) — scoring adjudication

`623edfe33268ce2252cc3b61cbad0f7ee4e4c987a5c7121dab0a7771e715694d` in both hash maps.

Terra correctly writes \(D(t)=T(t)-720=(7/0.36)(1-\cos(0.36t))-1.8t-0.09t^2\), finds the two actual zeros of \(D'=r\), evaluates both endpoints, compares absolute deviations, and gives the correct positive value and time with units. The claim that these candidates exhaust the possibilities rests on the explicit statement that \(r'(t)=2.52\cos(0.36t)-0.18\) changes sign only once on \([0,14]\). Solving \(\cos(0.36t)=1/14\) gives sign changes near \(4.164741325\) and \(13.288551195\) minutes. At the latter, \(r\) has a local minimum.

A complete argument splits at \(\pi/0.36\approx8.726646260\). On the first interval \(r''<0\) in the interior and \(r(0)<0<r(4)\), with \(r(\pi/0.36)<0\). Thus there are exactly two zeros there by continuity and strict concavity. On the second interval the sine is nonpositive and the rest of the rate is strictly negative, so there are no further rate zeros. Bisection gives \(t_1\approx0.7802361022\) and \(t_2\approx7.4352522705\). The signed changes at the endpoints and these two times, in order of time, are \(0,-0.697195851,18.466242103,-29.652428347\) degrees Celsius. A return to the starting temperature has zero deviation. This independently verifies the global answer of 29.652 degrees Celsius at 14.000 minutes. Astra supplied the split-interval argument in the original solve. Terra's sealed response omits the second-interval exclusion.

| Point | Astra for Terra | Sol adjudication under the printed criterion |
|---|---|---|
| c1 | Earned | Earned. Terra sets \(D'=T'=r=0\) to find interior candidates. This meets the setup criterion. |
| c2 | Withheld | Withheld. The full-interval justification depends on a false sign-change count. Listing both endpoints and two genuine zeros does not establish that all interior candidates are covered. The rubric explicitly permits zero-deviation times to be ruled out implicitly, so omitting a separate search for them costs no point. |
| c3 | Withheld | Withheld. Terra meets the dependency on c1, uses the equivalent antiderivative, compares magnitudes, and gives the required value, time and units. The criterion also requires a rigorous global evaluation of all required candidates or an equivalent sign or bound argument. The false exhaustion claim leaves that requirement unmet independently of the c2 decision. |

I agree with Astra's `agrees: true` and 1/3 point tally for Terra. The difference between agreement on the numerical answer and the point tally comes from the global-justification requirements of c2 and c3. Terra's reciprocal 3/3 score for Astra is consistent with the stronger explanation in Astra's sealed response. These are adjudication findings. The recorded scores were left intact.

## Review limits

Sol (`gpt-6.2-sol`, OpenAI) reviewed the keyed material independently of authorship. The pinned ledger credits Luna as author of both MCQs. I used the offline repository and supplied local artifacts, with item and blueprint sources pinned to `e9438850` and solve, seal and reciprocal scoring evidence pinned to `6c45f7fc`. I recomputed the canonical content digests against the two supplied maps and verified the historical solve-file byte digests against their recorded seals. I used source-level math checks, the pinned table-column formatter, the supplied booklets and review PDFs for text and point criteria, and cross-form source comparisons on relevant strands and methods. The supplied five-form duplicate report shows zero reported pairs at its 0.50 threshold, and its same-form leak report lists neither reviewed MCQ.

This was a keyed adjudication. The historical solves and times apply to the previous hashes. Current-hash blind solves and full acceptance evidence are separate requirements under `bc-checks/3`. The calculator check here used the pinned evaluator limits and formatter with independently computed values. I did not run a fresh interactive calculator session, a visual print qualification, a full duplicate suite, or a timed student sitting.
