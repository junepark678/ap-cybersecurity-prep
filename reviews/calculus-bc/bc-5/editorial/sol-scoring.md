# BC-5 Terra scoring review at 75fb9d9f

Retain all five deductions under the printed criteria. Terra's final answers agree with the keys in all three parts. Record a rubric finding with the reasons for the point differences. No prompt, key, or rubric revision is required.

Sol contributed to earlier work, including B01 and B04. This is a check against the printed scoring criteria only. I read the pinned materials offline with git show. The sealed response digest matches Astra's scoring records, and the item hashes match between Terra's response and Astra's score for the three parts reviewed.

## A01(c), c2 and c3

**c2 stays unearned.** Terra lists the correct two interior rate zeros and compares deviations there and at both endpoints. The justification that these are the only zeros is incorrect. The derivative of the rate, r′(t) = 2.52 cos(0.36t) − 0.18, changes sign twice on [0,14], at approximately 4.165 and 13.289 minutes. The precise gap is the completeness of the candidate list.

An earning response can use r(0) < 0, r(4) > 0, and r(8) < 0. Strict concavity of r on the first sine half-wave gives at most two zeros there, and r is strictly negative from π/0.36 through 14 because the sine is nonpositive and the other terms are strictly negative. Compare the two rate zeros and both endpoints. Any return to the initial temperature has zero deviation and can be ruled out implicitly, as the rubric allows. A valid global sign or bound argument also earns the point.

**c3 stays unearned.** Terra's antiderivative and numerical comparison are correct. At t = 0, 0.780236…, 7.435252…, and 14, the signed changes are 0, −0.697196…, 18.466242…, and −29.652428… °C. The earning criterion requires the comparison to establish the global answer. With the candidate list justified as above, Terra's own accumulation formula and absolute-value comparison support 29.652 °C at 14.000 min. The printed dependency is c1, which Terra earned. The c3 deduction follows from c3's own global-justification criterion.

## B01(a), a2

**a2 stays unearned.** Terra correctly evaluates the left-hand limit as 5, states f(2) = 2k − 1, and matches them to obtain k = 3 and f(2) = 5. The response leaves implicit why the right-hand limit equals f(2), which a2 expressly requires the response to explain. One clause supplies the missing link. The same linear branch applies to the right of 2 and at 2, so its right-hand limit and f(2) both equal 2k − 1. Continuity therefore requires that common value to equal the left-hand limit 5. Equivalent wording or an equation showing all three quantities suffices.

## B04(b), b1 and b2

**b1 stays unearned.** Terra correctly identifies the alternating endpoint terms and says their magnitudes decrease to zero. The statement that the endpoint identity follows by integrating the finite geometric identity with remainder names a sound method, but leaves the remainder and the bound that makes it vanish unstated. Part (a) gives the identity for x < 1. Part (c) proves absolute convergence of the numerical endpoint series. Establishing that its sum equals F(1) still requires a continuity or remainder argument.

A compact earning response along Terra's route uses the finite geometric identity through index N for 1/(1+u²). Its remainder is (−1)^(N+1) u^(2N+2)/(1+u²). Integrating twice bounds the absolute remainder at x = 1 by 1/[(2N+3)(2N+4)], which tends to zero. The endpoint identity then follows, and Terra's alternating and decreasing-to-zero conditions apply. An earning response may also derive a signed bound for the three-term error directly.

**b2 stays unearned.** Given the endpoint identity, the next term −1/56 correctly gives the direction and the bound 0 < 9/20 − F(1) ≤ 1/56 < 1/50. The actual error is about 0.0111754, so Terra's strict bound is also true. The written bound relies on the unestablished endpoint identity, and b2 explicitly requires b1. For a direct earning argument, take N = 2 in the finite identity. The signed overestimate is the integral from 0 to 1 of (1−u)u⁶/(1+u²). The integrand is positive in the interior and bounded above by (1−u)u⁶, whose integral is 1/56. This proves both the direction and the tolerance. The exact three-term sum 9/20 earns b3.

## Scoring record

The blueprint rules distinguish answer agreement from written point evidence under “Running a sealed solve,” step 4. The check-ledger rule for point differences on an agreeing solve calls for a rubric finding. The findings above explain the five deductions without requiring a change to the printed material.
