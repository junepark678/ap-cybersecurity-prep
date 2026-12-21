# BC-5 MCQ B keyed editorial review — 5752c6d3

Methods and limits: Read all 13 item YAML files and frozen blueprint from `git show` at the specified commit; canonical hashes below are copied from the supplied local `all1.yaml`, not recomputed or independently attested. Inspected both frozen SVG graphs directly via in-memory rasterization; checked figure descriptions, table accessibility, formulas, option and distractor arithmetic, calculator paths, units, intervals and precision. Used independent analytic and numerical calculations after seeing keys; this is keyed editorial review, not blind-solve evidence. No web, PR, tracker, or repository edits.

Frozen slot comparison: every item’s embedded slot fields match its corresponding blueprint slot, including keys, calculator classification and seconds; the keyed sequence is CBDAACCDDBBCA. Content-level misalignment is noted below. Frozen estimates total 2,160 seconds (36 minutes); individual allocations below are planning estimates, not observed solve times. Overall plausibility is editorial judgment only; no timed trials were performed. The direct-integral q01 is substantially easier and different from its intended series task; q12 and q13 may be generous at 220 s, while other allocations are plausible without timing evidence.

## bc-5-mcq-b-q01 — REVISE

Supplied hash: `57868ad2caa58d90acb89c55da45d9ac7521319f9fd2d72c3dd605215c162201`. Frozen time: 160 s.

C: integral = e−1 = 1.718281828; all listed distractor calculations and both calculator values are consistent. Material: the stem supplies no cubic, yet the solution refers to “the displayed cubic”; the evaluated polynomial is never specified. More importantly, the actual question directly asks for the exact exponential integral, so no Taylor series or approximation is used; this does not realize the frozen unit-10 series-integral concept, task shape, or required evaluate operation. Restore a specified series approximation and ask for its integral, reconciling options, solution and key with the frozen slot.

## bc-5-mcq-b-q02 — PASS

Supplied hash: `f4307cbff55fd85702e0d92e683174b5b2f6a4d61fdf93637a9a3db16ca446dc`. Frozen time: 110 s.

B: average rate (e−1)/2 equals 0.5e^(t/2) uniquely at t=2 ln(e−1)=1.082649709 h, on [0,2]; root instruction and all distractors are consistent. Derivative path at 1 is a sample derivative, while the root expression supplies the actual equation.

## bc-5-mcq-b-q03 — PASS

Supplied hash: `1b6354d7071f6e32a38d5f777df58c4d37f7ec40467e9149dfdc987ec4c6dad4`. Frozen time: 160 s.

D: dividing by positive x gives (3+sin(x)/x)/sqrt(9+4/x²) → 1.000. Distractors correspond to the stated mistakes; table is supporting evidence, not a proof, and the solution supplies a proof. Calculator input is correct.

## bc-5-mcq-b-q04 — PASS

Supplied hash: `18cb650902d6b3fd8b31f1ba6d26426fcf1395c0423792675aaadce97faa72ba`. Frozen time: 110 s.

A: g′(x)=4x/(2x²+3), so g′(2)=8/11=0.7272727; calculator derivative and three distractor calculations check. YAML single-quoted doubled apostrophes decode to single derivative primes.

## bc-5-mcq-b-q05 — PASS

Supplied hash: `2a60936073b5a0401096bc701aa96ee083b552503df60e62999a10b1e21d3065`. Frozen time: 160 s.

A: L(x)=1+x; |e^0.2−1.2|=0.021402758, rounds 0.021. Remaining options match their described errors, and calculator precision is adequate.

## bc-5-mcq-b-q06 — PASS

Supplied hash: `daf12cc88270ba2b0d97fa60a0525620f52d7e94a490a79f895f1773ce877a7d`. Frozen time: 160 s.

C: graph of f′ crosses from positive to negative at x=1; signs across the zeros −2, 1, 4 are −,+,−,+. Directly inspected the frozen SVG: zeros and curve agree with the figure specification and long description. The description conveys the relevant signs via the crossings and extrema; A, B and D are false as explained.

## bc-5-mcq-b-q07 — PASS

Supplied hash: `f0e48a0acedd03a255989bcdb54436dca5739524f026690ff860d688755c04bf`. Frozen time: 160 s.

C: trapezoids of width 2 give 8+9+6=23 liters; A=15, B=17, D=24 match explanations. Table headers, units, rows and alt text convey all data; estimate uses all [0,6].

## bc-5-mcq-b-q08 — REVISE

Supplied hash: `b2d6bd9e7571b8be5d7b4b573b4c82a971704c7bea912b1fd314f1e297c9ddb8`. Frozen time: 220 s.

D: v≥1, first root in [0,π/2] is arcsin(0.8)=0.927295218 s and distance is 2t+1−cos(t)=2.254590436 m → 2.255; A and B explanations and calculator instructions check. Material distractor explanation: C obtains 1.903 by using t=0.8, but 0.927295 does not round to 0.8 at any usual decimal precision (nearest tenth is 0.9). Correct the stated mistake or replace the distractor; keep full root precision.

## bc-5-mcq-b-q09 — PASS

Supplied hash: `2a4f16cbf62be44c2d366d325deea13106df960def2dfc9059593bd5227bdb4b`. Frozen time: 160 s.

D: integrand is even; 2∫₀^π(x²+cos x)dx=2π³/3=20.670851120 →20.671. Calculator uses radian mode and correct limits; A/B/C each match the described mistakes. Skeleton incorrectly mentions odd contributions although none are present; remove that misleading metadata, a nonblocking editorial cleanup.

## bc-5-mcq-b-q10 — REVISE

Supplied hash: `4203cbef10f9c624c8843fa9bab9ad9f48b713bb34594264c51d43989a036ad9`. Frozen time: 160 s.

B: frozen SVG directly inspected; V(t)=5−(t−2)², so V(1)=4 L, V′(1)=2 L/h and V″=−2 L/h². A/C/D are false. Material accessibility: long description gives only endpoints and peak, not concavity or changing slopes near t=1; many curves with those three points have different concavity at 1. Add an equivalent non-answer-revealing description of the curved shape/slopes, or the defining function. Also rewrite “V(1) is increasing” as “V is increasing at t=1”: a fixed number does not increase. SVG axes say x and y rather than t and V, although the stem supplies units.

## bc-5-mcq-b-q11 — PASS

Supplied hash: `11096ec30d7de1982766fb4c2c87eb4c5495d9ac07c894d1a44ea6d38e5731ed`. Frozen time: 160 s.

B: left rates 2+3+4+5=14 liters over four 1-minute intervals; A=12, C=16, D=18 as explained. All five time/rate pairings are accessible in text; the representation is verbal despite the phrase “Table values.”

## bc-5-mcq-b-q12 — PASS

Supplied hash: `36fad59732234b44b52ef3a70037b17499809439ca55b0ff904829c72e243194`. Frozen time: 220 s.

C: M=240e^(0.18t); at 3 days 411.841646924 kg → 411.842. B=240(1+.54)=369.600; D=240e^.62=446.143; A is initial value. Input and output units and calculator precision are consistent.

## bc-5-mcq-b-q13 — REVISE

Supplied hash: `69784f4f9abaaa0f9afdc820794a9d1b7db400ed159b25b2e6da64195c96d53d`. Frozen time: 220 s.

A is the rounded first-omitted-term bound: 0.9⁷/7=0.06832812857 → 0.068; B, C, D match the explained arithmetic. Material: the actual fourth term in arctan x=x−x³/3+x⁵/5−x⁷/7+… is −x⁷/7, not +x⁷/7 as stated; call x⁷/7 its magnitude. “Maximum possible error” conflates an upper bound with the actual error of this fixed approximation, which is about 0.042283; explicitly ask for the alternating-series error-bound estimate. Since 0.068 is below the exact bound, retain extra digits when asserting an inequality, or say the bound rounded to nearest thousandth is 0.068.
