# BC-5 MCQ-B keyed review — gpt-6.1-terra

Archive revision: `27181fb7ac0f3f4c81cc1078ca085e7f1781e67e`. Offline repository sources and supplied scratch candidate reports only. This is a keyed editorial review, not a blind solve. No timed trials; estimates below are judgment. Supplied canonical hashes are copied from all5.yaml, not independently recomputed. SVG conclusions based on archived specification and source, not a new rendered visual inspection. Candidate similarity search used all five forms’ item skeletons and supplied 5-gram and numerical reports; the very large numerical candidate list was not individually exhaustively adjudicated. No release claim.

All 13 embedded slot values match their archived blueprint entries, including key, calculator class/operations and time. Total 2160 s (36 min). Most allocations appear plausible as planning estimates; q12 and q13 at 220 s may be generous; q08 at 220 s includes root and integration. q01 at 160 s requires deriving and integrating a cubic. No empirical timing evidence.

The supplied text near-duplicate report flags no pair involving these items; numerical overlaps include q07=23 and q11=14, evaluated below. The supplied leak report flags q13 vs bc-5-frq-b-q04/b: that prompt discloses the first-omitted-term rule. This is a real method clue, though not the numerical answer; placement/module access should be considered when revising. Other reported bc-5 leaks involving q06/q07/q10/q11 are incidental single numbers (e.g., q11 contains 1 and 2); they do not establish the other item’s keyed answer.


## bc-5-mcq-b-q01 — PASS

Canonical hash (supplied): `539c57a89474ac6a5b2c1da111abc988da882e4bf34f3ad347fc742824ec2664`. Frozen time: 160 s.

C: ∫(1+x+x²/2+x³/6)=41/24=1.708333; distractors and both calculator paths agree.

Comparison: bc-5-frq-b-q04/a also integrates series; geometric variable-limit expansion differs from cubic definite integral.

Figure: no figure


## bc-5-mcq-b-q02 — PASS

Canonical hash (supplied): `f4307cbff55fd85702e0d92e683174b5b2f6a4d61fdf93637a9a3db16ca446dc`. Frozen time: 110 s.

B: solve e^(t/2)=e−1; t=2 ln(e−1)=1.08265; unique; paths and distractors agree.

Comparison: bc-3-mcq-b-q12 solves derivative=secant too, but uses log and explicit MVT; bc-2-mcq-a-q13 uses a cubic.

Figure: no figure


## bc-5-mcq-b-q03 — PASS

Canonical hash (supplied): `875abfb3ca80ac1a008f6a32c3f434ad17dada12554e076666c5eaf6bb52cf2f`. Frozen time: 160 s.

D: divide by x>0; limit 3/√7=1.133893. Table is supporting evidence; distractors and path agree.

Comparison: bc-5-mcq-a-q11 uses trigonometry for implicit differentiation, not relative-growth limit.

Figure: no figure


## bc-5-mcq-b-q04 — PASS

Canonical hash (supplied): `18cb650902d6b3fd8b31f1ba6d26426fcf1395c0423792675aaadce97faa72ba`. Frozen time: 110 s.

A: g′(2)=8/11=0.727273; path and distractors agree. YAML doubled quotes encode single primes.

Comparison: bc-2-mcq-a-q03 differentiates a power-plus-log sum; this is a log composite chain rule.

Figure: no figure


## bc-5-mcq-b-q05 — PASS

Canonical hash (supplied): `2a60936073b5a0401096bc701aa96ee083b552503df60e62999a10b1e21d3065`. Frozen time: 160 s.

A: |e^.2−1.2|=.021402758; options and evaluator agree.

Comparison: bc-4-mcq-b-q05 compares a trapezoid and integral, not tangent-line error.

Figure: no figure


## bc-5-mcq-b-q06 — PASS

Canonical hash (supplied): `daf12cc88270ba2b0d97fa60a0525620f52d7e94a490a79f895f1773ce877a7d`. Frozen time: 160 s.

C: f′ changes + to − at 1; crossings at −2 and 4 instead give minima.

Comparison: bc-2-mcq-a-q01 uses a derivative sign table to find increasing intervals, rather than graph and maximum justification.

Figure: SVG/spec zeros and signs agree; long description encodes crossings and extrema.


## bc-5-mcq-b-q07 — PASS

Canonical hash (supplied): `f0e48a0acedd03a255989bcdb54436dca5739524f026690ff860d688755c04bf`. Frozen time: 160 s.

C: width 2 trapezoids 8+9+6=23 L. Shared number 23 with bc-2-mcq-a-q05 is an initial value in Euler, not its answer.

Comparison: bc-1-mcq-b-q02 uses unequal-width trapezoids; bc-5-mcq-b-q11 uses left rectangles.

Figure: Accessible table includes all four pairs and units.


## bc-5-mcq-b-q08 — PASS

Canonical hash (supplied): `b2d6bd9e7571b8be5d7b4b573b4c82a971704c7bea912b1fd314f1e297c9ddb8`. Frozen time: 220 s.

D: t=asin(.8)=.927295; integral 2t+1−cos t=2.254590; distractor C now correctly uses .8 as time.

Comparison: bc-4-mcq-b-q04 integrates a trigonometric velocity across reversal for signed displacement; no speed-target root.

Figure: no figure


## bc-5-mcq-b-q09 — PASS

Canonical hash (supplied): `2a4f16cbf62be44c2d366d325deea13106df960def2dfc9059593bd5227bdb4b`. Frozen time: 160 s.

D: even integrand gives 2π³/3=20.670851; radian path and distractors agree. Skeleton mentions odd terms absent here.

Comparison: bc-2-mcq-b-q02 uses linearity of given integrals, unlike direct symmetric integral.

Figure: no figure


## bc-5-mcq-b-q10 — PASS

Canonical hash (supplied): `360dac5d3b3bb9ffcdc54091a330b85c337a22f42ead96083251ebaa6a33e011`. Frozen time: 160 s.

B: V(1)=4, V′(1)=2, V″=−2; increasing with decreasing rate.

Comparison: bc-4-mcq-b-q11 reads value/slope/concavity to construct a Taylor polynomial; this interprets volume graph.

Figure: SVG/spec parabola matches; stem supplies formula for accessible concavity; axes in SVG generic.


## bc-5-mcq-b-q11 — PASS

Canonical hash (supplied): `11096ec30d7de1982766fb4c2c87eb4c5495d9ac07c894d1a44ea6d38e5731ed`. Frozen time: 160 s.

B: 1(2+3+4+5)=14 L; other choices match stated errors.

Comparison: bc-5-mcq-b-q07 uses trapezoids, not left endpoints. Shared 14 with bc-1-mcq-a-q13 is a trig coefficient, not the same task.

Figure: No figure; verbal readings provide five pairs.


## bc-5-mcq-b-q12 — PASS

Canonical hash (supplied): `36fad59732234b44b52ef3a70037b17499809439ca55b0ff904829c72e243194`. Frozen time: 220 s.

C: M=240e^(.18t), M(3)=411.841647; all options and calculator path agree.

Comparison: bc-2-mcq-b-q08 also starts at 240, but models decay and solves for threshold time, not IVP growth at fixed time.

Figure: no figure


## bc-5-mcq-b-q13 — REVISE

Canonical hash (supplied): `4c0523c4ee3e260303e7f381cfd5398102f732a463b7a31eec555d830891ca17`. Frozen time: 220 s.

A: .9⁷/7=.068328129 rounds .068; FRQ prompt gives away the governing rule. The stem already gives the omitted term.

Comparison: bc-5-frq-b-q04/b explicitly reveals first-omitted-term bound used here; bc-4-mcq-a-q13 also tests remainder sign and size.

Figure: no figure
