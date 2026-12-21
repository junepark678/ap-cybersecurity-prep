# Independent editorial recheck

Model: GPT-6.1 Terra (OpenAI). Date: 2026-12-22 (Asia/Seoul). Commit: fe107550650eeab03ca386d725149fd0478ac431; comparison BC-4 commit a3b93c23.

Methods: compared all12/all13 hashes; reviewed full13 item text, keys, rubric examples, calculator paths and duplicate/leak output; independently checked calculations and compared BC-2 and BC-4 source contexts, including BC-4 from git archive at the specified commit. No external sources.

Limitations: editorial and mathematical review only; no timed student trial, calculator execution, print or assistive-technology rendering. Duplicate and clue screening is bounded by the available local material and is not an exhaustive semantic proof.

## bc-5-frq-a-q01/c — PASS

Hash `623edfe33268ce2252cc3b61cbad0f7ee4e4c987a5c7121dab0a7771e715694d`.

The signed changes at t=0, 0.780236, 7.435252 and 14 are 0, -0.697196, 18.466242 and -29.652428; the greatest absolute deviation is 29.652 °C at 14. Concavity on the positive sine half-wave and negativity thereafter establish the two roots; returns to 720 cannot be positive maxima. The prefix rule accepts 29.652428... and any longer decimal beginning 29.652, including numbers with inaccurate later digits; it is a prefix policy rather than a full-precision accuracy guarantee. The example in c2 identifies all candidates, while c3 supplies the numerical comparison. The root/integral path is suitable for calculator-active work; 270 seconds is plausible but not timed. BC-2 cooling targets equilibrium, and BC-4 A01 is geometry, not this absolute accumulated deviation. The table has alt text; rendering was not tested.

## bc-5-frq-b-q02/a — REVISE

Hash `80829defad7f39fc89ec13a615b83e9fa991aea3574d1f9b06b02a42044ace4c`.

The model A=120(4/5)^(t/3) and k=ln(5/4)/3 satisfy both observations; the incorrect-k follow-through example policy explicitly allows honest failed verification. However part d prints dA/dt=-kA, directly supplying the differential equation requested and scored in a1; remove that cue or redesign the point. The 270-second no-calculator solution is feasible symbolically but not timed. BC-2 FRQ B02 solves a shifted cooling equation with a supplied rate law; BC-4 MCQ A12 solves a supplied proportional growth law, distinct but related. Practice-point metadata assigns a four and b one, while rubrics list three and two entries respectively; confirm intended scoring allocation.

## bc-5-frq-b-q02/b — REVISE

Hash `86668454e06ec19e23d20989fbc6b2b5b85c728759a4ca15eab17919b6cc8c41`.

The derivative -40 ln(5/4)e^(-t ln(5/4)/3) is correct, and the unsimplified form in answer.text is exactly equivalent. Yet b1's earning example is that same unsimplified form, while b2 says an answer left unevaluated beyond derivative setup does not earn credit and simultaneously accepts equivalent expressions. Clarify that the stated unsimplified answer earns b2; align the 1-point practice allocation with the two rubric entries. The rate equation in part d also offers a direct equivalent method, which the chain-rule-only b1 wording should accept. No-calculator 180 seconds is plausible, untimed. BC-2 B02's shifted cooling is related but not the same task; BC-4 A12 asks for a growth solution, not its rate.

## bc-5-frq-b-q02/c — PASS

Hash `82353c63ccea528df7e27a54213e684841d3f4161bb6d19f942e992f4809a5ad`.

61.44/120=0.512=(4/5)^3, so three three-hour intervals give t=9 hours. A is positive and A'=-kA<0, giving uniqueness for nonnegative t. The c1 ratio example, c2 exact time and c3 monotonicity example are consistent; c2 allows consistent algebraic follow-through. BC-2 MCQ B08 is also exponential decay to a threshold, a substantive shared method, but has a different context, numbers, and does not require uniqueness; BC-4 B03 FRQ is logistic. No exact answer clue identified in the form. Three no-calculator minutes plus algebra make 270 seconds plausible but untested.

## bc-5-frq-b-q02/d — PASS

Hash `105bc7c611dd03f3050f0ba837a1d44a4fd89a5860ed2b3d7c522cec0a56e366`.

A' has mg/hour and A has mg, so k has units hour^-1. Both scoring examples are correct. The printed equation is sufficient for this independent dimensional task, though it clues part a and should be changed in coordination with that revision. BC-2 cooling and BC-4 logistic work use rate laws but do not pose this same unit question. No calculator is needed; 90 seconds is plausible but untimed.

## bc-5-mcq-b-q08 — PASS

Hash `af880e115c9407b8b6a2e37b53dc0d8af1bbc5d8b9cc42d6f4ef4e1e4f044fbb`.

v=2+sin t is always positive; the first target time is arcsin(0.8)=0.927295..., giving distance 2t+1-cos t=2.254590... and uniquely D=2.255. A=0.400 drops the constant term, B is the time, and C=1.903 substitutes 0.8 for time; all are distinct plausible errors. BC-4 B08 minimizes vector speed and B03 integrates speed over a fixed time; this is scalar distance to an endogenous first-speed time. BC-2 B08 is a decay threshold, not motion. No answer-giving clue found. Root and integral are calculator-active, 220 seconds plausible but untimed; the straight-flight scalar task is AB-common despite the unit 9 planar-motion label.
