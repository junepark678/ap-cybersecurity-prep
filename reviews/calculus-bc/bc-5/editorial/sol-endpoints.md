# BC-5 keyed adjudication by Sol

## bc-5-mcq-a-q16 — PASS

`d14e78dcd71f4dd2f42d487dee93e274c69f38dc64389f19f759bc4b0ec0d8b5`

Previous hash — `bd4f11391d669982c8dc4b336d546a1b31ad793122eb41f0f2c60062f76ea4ab`

Original dissenting lines — `["gpt-terra"]`. Both lines selected C on `22f48ec0`. At `0e30120d` Astra again selected C, while Terra submitted `answer: B` and wrote “3T=ln 2, not ln 8; actually 9T=ln 8.” The sealed selection is wrong and its own calculation supports C, \(k=9\). The cause of the conflict between fields is unverified.

Disposition — `item-revised`. Luna's `a603ea7a` asks for the positive multiplier of \(T\) giving \(\ln 16\), with new options and error rationales. The prior mathematics supports its original key.

On the path from \(y=0\) to \(y=2\) the derivative is positive. Separation gives \(T=\tfrac13[\ln((y+1)/(y+4))]_0^2=\tfrac13\ln((1/2)/(1/4))=\tfrac13\ln 2\). Independently, the ratio \(r=(y+1)/(y+4)\) satisfies \(dr/dt=3r\) and grows from \(1/4\) to \(1/2\), so \(e^{3T}=2\). Thus \(k=12\), uniquely C. Using \(\ln 2\) as the target, dropping \(1/3\), or getting \(1/5\) from the sign error in the partial fraction identity yields A \(=3\), B \(=4\), or D \(=20\), respectively. The options are distinct ascending integers with comparable form. The partial fractions and logarithmic comparison fit the hard, analytic, exact Unit 6 slot and the 170-second no-calculator budget. The old submissions took 4–6 seconds. Both supplied booklet sizes place the stem and four choices together on page 6.

BC-4 FRQ B03(a) is the closest overlap. Its direct integration route also finds a threshold time, and the given logistic model admits a standard explicit solution. Its part (b) asks for a general antiderivative across singular intervals. A16 uses two shifted same-sign factors and asks for a logarithmic multiplier of the resulting time. BC-1 FRQ B03(c) separates a rational IVP to solve for the particular solution as a function. BC-2 A21 and BC-3 A10 stop at the decomposition. In BC-5, A13's logistic carrying-capacity answer of 12 is incidental. FRQ B02(c) and MCQ B12 use exponential models with different givens and decisions. The comparisons show shared procedures and distinct assessed computations.

## bc-5-frq-b-q01/c — PASS

`a3659438657fa4d44f49963bf92dc72824cfa6ea304b348161da3e68aaaa2d37`

Previous hash — `aaa885342d05e1925d4fba20b3aedca1dd16f2d504543cd21b4843dc499ee466`

Original dissenting lines — `["gpt-terra"]`. At `22f48ec0` Terra's `answer: '3'` conflicts with its written \((8-4)/2=2\). Astra correctly recorded `agrees: false` and awarded c1 and c2 for the normalized integral and its exact evaluation. Astra answered 2 and received both points from Terra. At `0e30120d` both fields give 2 for both lines and both score 2/2. The later agreement covers the old hash.

Disposition — `item-revised`. Luna's `f5656f7c` changes the interval to \([2,5]\), explicitly requires setup and exact value, and aligns the rubric and examples. Sol contributed to the superseded B01. This adjudication covers Luna's replacement.

The setup is \(\tfrac13\int_2^5(3x^2-2x)\,dx\). The antiderivative \(x^3-x^2\) gives \((100-4)/3=32\). Exact Simpson averaging for a quadratic independently gives \((8+4(119/4)+65)/6=32\). The setup and evaluation are distinct. A correct integral with a stated wrong nonzero divisor still earns c2 when evaluated and divided consistently, as the \(96/9=32/3\) example shows. The endpoint error yielding \(92/3\) fails c2. Equivalent exact presentations satisfy the rubric.

The self-contained AB-common Unit 8 task uses routine arithmetic at 180 seconds for two points. Historical submissions took 4–5 seconds. Both supplied booklet sizes show the complete prompt on FRQ B page 2 and direct students to a separate response page.

BC-1 A13 uses full-period trigonometric identities, BC-4 A10 reads a line graph, and BC-4 FRQ B01(c) averages graphical inflow with units. Each reaches the accumulated value by a different route. BC-5 B01(d) shares endpoint subtraction, with its own integrand and an antiderivative and signed-change task. These items supply neither c's setup nor its answer.

## bc-5-frq-b-q01/d — PASS

`9246f8268b37228cde187f318d2c5b1166bc3076e144cc7637b69a6f966cb7ff`

Previous hash — `0214c461936d58b26bd2bcc7a0b36680dc4e79cf2de821240eb86358294fb404`

Original dissenting lines — `["gpt-astra"]`. At `22f48ec0` both lines gave 21 with correct endpoint work and earned both points. At `0e30120d` Astra submitted “19, using F(x)=x⁴+2x.” Its solution gives \(F(2)-F(-1)=(16+4)-(1-2)=21\). Terra correctly recorded `agrees: false` and awarded d1 and d2 for the antiderivative and the correctly evaluated signed difference. Terra answered 21 with both points earned.

Disposition — `item-revised`. Luna's `e1d440cb` changes the bounds to \([-2,1]\) and explicitly asks for the signed endpoint difference. Sol contributed to the superseded B01. This adjudication covers Luna's replacement.

An antiderivative is \(F(x)=x^4+2x+C\), hence \(F(1)-F(-2)=(1+2)-(16-4)=-9\). The constant cancels. Exact Simpson integration of the cubic independently gives \(\tfrac36(-30+4(3/2)+6)=-9\). “The signed endpoint difference” naturally applies to the antiderivative just requested. The interval fixes upper minus lower in this FTC task, and the negative result tests that order. The d2 earning example uses an eligible incorrect antiderivative with a consistent difference \(6-60=-54\). The reversed difference \(9\) fails d2. The two-point rubric distinguishes finding an antiderivative from showing and evaluating its endpoint difference.

The AB-common Unit 6 work fits the 180-second no-calculator budget and a few lines on its response page. Historical submissions took 4–5 seconds. Both student booklet sizes put the complete prompt on FRQ B page 2.

BC-5 A19 evaluates an integral using supplied table entries, while d requires finding and evaluating a symbolic antiderivative. BC-1 A03 evaluates an exponential definite integral with a logarithmic bound. BC-3 FRQ A01(b) finds displacement from velocity and BC-4 B09 integrates net subscriber gain. These share the FTC, with distinct calculations and given information. I found no duplicate keyed decision or cross-item answer transfer.

## bc-5-frq-b-q04/b — PASS

`09a03330185eb9293256b2b39451075f6af5dcf89077030d0691e99181c24fa9`

Previous hash — `09a03330185eb9293256b2b39451075f6af5dcf89077030d0691e99181c24fa9`

Original dissenting lines — `[]` for answer agreement. The disputed point deduction is Astra's score of Terra at `0e30120d`. Both lines answered \(9/20\), overestimate, with the required tolerance, and both scores record answer agreement. Both earned 3/3 at `22f48ec0`. At `0e30120d` Astra earned 3/3 and Terra earned 1/3, with b1 and b2 withheld and b3 awarded.

Disposition — uphold the retest deduction under the written rubric. Terra computed \(1/2-1/12+1/30=9/20\), earning b3. “Integrating the finite geometric expansion of 1/(1+t²) shows that F(1) has the alternating series” asserts the endpoint identification. The response never exhibits the finite remainder, shows that its integral tends to zero, or invokes an endpoint limit theorem. Decreasing terms establish the alternating tail bound for the series sum. Connecting that sum to \(F(1)\) is the missing step for b1. The `requires` dependency and the unsupported bound for \(F(1)\) also leave b2 unearned. The answer field gives a strict \(1/56\) bound and the written work gives a weak one. Either suffices for the requested strict \(1/50\) bound once the endpoint link is established. Terra's earlier response explicitly appeals to continuity and the endpoint limit of the power series, readable as invoking Abel's endpoint theorem. That is a valid route when the endpoint series converges, though the earlier solution is terse about that justification.

For a self-contained check of the proof standard, \(1/(1+u^2)=1-u^2+u^4-u^6/(1+u^2)\). Integrating from 0 to \(t\), then from 0 to 1, gives \(9/20-F(1)=\int_0^1\int_0^t u^6/(1+u^2)\,du\,dt\). This integral is positive and strictly less than \(\int_0^1 t^7/7\,dt=1/56<1/50\). Astra wrote this direct bound at both commits. For the endpoint-series route, the analogous identity through index \(N\) leaves a twice-integrated remainder of absolute value at most \(1/((2N+3)(2N+4))\), which vanishes. Either route gives the missing link.

The prompt distinguishes the exact partial sum, error direction and justified tolerance. These fit the BC-only series-error strand and 270 seconds for three points. Historical answers took 6–9 seconds. Both supplied FRQ B booklets present the complete prompt on page 5. BC-1 FRQ B04(c) also bounds a three-term alternating error, at an interior point where the stem supplies alternation and the power-series identity needs no endpoint justification. BC-4 A13 gives the omitted term and hypotheses and asks for an interval. BC-5 MCQ B13 combines two separate signed logarithmic bounds, giving neither this sum nor an endpoint argument. Within B04, the student's work in part (a) supplies coefficients and the student still supplies the endpoint justification in (b). This is a scoring assessment on the existing hash. Sol contributed to B04's earlier revision and verification.

## Review limits

ROOM-CLEAN, offline and keyed. Current item content came from `3342dd62` and historical solves and scores from `22f48ec0` and `0e30120d`. I recomputed the canonical row SHA-256 digests against `final18.yaml` and `final19.yaml`, confirmed both raw solver seals at each historical commit and checked the scorer seal references for the named parts. I screened 240 source items for related tasks and compared the relevant student prompts and solution skeletons across all five forms. Printed placement is from text extraction of the supplied `full19` A4 and Letter artifacts. Timing judgments use the work required and the frozen budgets. The historical solver seconds are model observations on the historical hashes.

The tracked draft attribution credits Luna with the form and records Sol's earlier B01 and B04 work in `59ae5e6c`, `ab6cd1e0`, `0a2c7cce` and `8bbfcc10`. Git records the human commit author. Line attribution of the replacement changes follows the task brief and the tracked draft account. Independence is limited to evaluating Luna's replacement changes for A16 and B01(c)/(d). B04(b) is limited to keyed scoring assessment. Under `bc-checks/3` a formal revising disposition requires two agreeing eligible blind lines on each new hash. The supplied seals for the three replacements cover only the superseded hashes. This report provides keyed review evidence only.
