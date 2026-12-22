# #405 · BC-5 ROOM-CLEAN keyed editorial recheck

**Reviewer and model line** Sol · `gpt-6.2-sol` (OpenAI) · 2026-12-22 · offline keyed editorial review.

**Source pins** Current `34b324f1327c7488e9cbd090a3d4d8e90de3b2d8`, baseline `740f86ab2f8ce27caf57745dfa9eb0017840b4ea`, intermediate `236e3aef1fe28b53f14ba9471b2d58d8dd60838b`. Compared the pinned item, blueprint and review sources with `diff5`, `diff5a`, `sol-bank5.md`, `sol-collisions.md` and `terra-collisions.md`. Item IDs resolve to `items/calculus-bc/bc-N/<item-id>.yaml` relative to the repository root. A suffix such as `/a` identifies an FRQ part.

I recomputed all 65 BC-5 item and part digests at each pin with the repository's canonical hasher and matched them to the three ledgers and the current hash inventory. Exactly the five listed items differ from baseline at either later pin. All five passed structural checks against the identical frozen blueprint at all three pins. Each named comparison counterpart has the same digest at the three pins. I checked the keyed mathematics, distractors, authored paths and slot fit, including annotations outside the canonical digest. The five current item-specific author check functions ran successfully. The slot timings below are editorial estimates.

**Involvement and limits.** The ledger credits Luna as author of these rows. I previously adjudicated A05 as `bc-5-A001`, contributed to BC-5 written A01, B01 and B04 and to comparison items including BC-2 written B04, BC-3 A15 and written B01, and BC-4 written B04. I wrote the earlier Sol collision and keyed review notes. Terra's comparison report records prior scoring of the forms involved and earlier editorial reviews of several of these items. Treat the comparison judgments as keyed evidence with those conflicts. This review supplies zero blind solves, timing observations, scoring approvals or independent clearance of prior work. Coverage is source-level and restricted to the five changes and their relevant comparisons. I did not run a calculator UI replay, print or screen-reader inspection, or a fresh bank-wide semantic screen.

**Dissent and disposition.** The historical Astra and Terra solves agreed with the planned key on each baseline digest. Preserve those pinned solves, the earlier A05 adjudication and its `superseded_dissenting_lines: []`, and the Sol/Terra editorial disagreements below. The five proposed `item-revised` dispositions have no superseded solver dissent (`[]`). The intermediate review's three REVISE findings remain on their original digests. The current pinned rows still have empty solve lists and null adjudications. PASS here is keyed editorial support for the current replacement under `bc-checks/3`. Fresh solve, scoring and release evidence remain separate requirements of that protocol.

## bc-5-mcq-a-q05 — PASS

Current digest `d3af55178d5dda3c2bf7c16d5cd2b6684a0ed6734fe9198b869d420d87e6e6b7`
Baseline digest `40905c43c63c35a502f4b6ec2dc88bae891db87fbda59940970732ef36301803`
Intermediate digest `949af573f45b425388f20b87ec7f4be092e189d22be182fc6112d64a2d2e48ce`

**Disposition** `item-revised`.

**Key and slot.** D is uniquely correct. For \(\ln(1+9x^2)/(9x^2)\), substitution gives \(0/0\), both functions are differentiable near zero, and the denominator derivative \(18x\) is nonzero throughout a punctured neighborhood. The derivative quotient simplifies for \(x\ne0\) to \(1/(1+9x^2)\), so its limit exists and equals \(1\). A checks the denominator derivative at the excluded point. B imposes a condition on the numerator derivative \(18x/(1+9x^2)\) at that point. C gives the correct simplified quotient and falsely uses the simplification to disqualify the original application. Its erroneous inference is conspicuous, and the inherited error tag `mistake-zero-over-zero-for-disqualification` describes the old C more precisely than the new one. The explanation, binding and planned D agree. The logarithmic calculation restores the actual fit to frozen analytic Unit 4 `u4-lhospital`, calculator-off, medium 120-second statement selection.

**Transfer and dissent.** The baseline limit \([\ln(1+2x)-2x]/x^2\) is \(-2\). Sol requested separation from the literal \(\ln(1+2x)\) in BC-5 A03. Terra judged the common zero-substitution step an optional variety concern because the original A05 answer depends on the applicability hypothesis. The intermediate exponential limit was \(9/2\) and its quotient was exactly \(9/20\) times BC-1 A11's quotient under the input substitution \(t=3x/10\). The current change removes that exponential cancellation template. There is a residual same-form equivalence worth recording. If \(g(t)=\ln(1+2t)/t\) is A03's function, the new A05 quotient is \(g(9x^2/2)/2\) for \(x\ne0\). A solved A03 thus gives A05's ancillary limit value. A03's choice C also foregrounds the zero substitution. A05 asks whether L'Hôpital applies, and A03's solved value and constant-denominator-derivative check supply neither \(18x\) nor the decisive punctured-neighborhood check. This supports a keyed pass on the stated response while retaining Sol's variety concern and Terra's narrower materiality judgment. BC-5 A03's current ledger description still says A05 subtracts the linear part. That historical comparison needs updating when recording the new screen.

**Counterparts.** `bc-5-mcq-a-q03` `57181f6e0b9dbf67bfabae0014e84232bc2a1d9c338a559c08e5ee6775a1c9ac`. `bc-1-mcq-a-q11` `81fba06989f833c03b8a49605423cd8c088b6fbd3b6f23424207271874e5be89`.

## bc-5-mcq-a-q09 — PASS

Current digest `5c674e7c4062382f53df2f52b6e6d820cf433d8b20953479d8cf154d11b6e0f2`
Baseline digest `dfbf2fda31e0512a4f13b455d3c6ece2906ad76b9622aeb40cc185763e3ab54c`

**Disposition** `item-revised`.

**Key and slot.** Both one-sided limits at \(-3\) equal \(7=h(-3)\), so A follows by the definition of continuity. The example \(h(x)=7+|x+3|+\mathbf 1_{[0,\infty)}(x)\) satisfies the stem and refutes B, C and D because it has a corner and a local minimum at \(-3\), and a jump at zero. The parameters, binding, choices, rationale and planned A use the same point and value. The verbal Unit 1 continuity-justification slot is calculator-off with a medium 120-second allowance. The intermediate and current sources agree.

**Transfer.** Both reports called for removing the same-form cue. Baseline A09 printed \(5\) at \(x=2\), while the written B01(a) branch gives \(2^2+1=5\) and its continuity condition is \(2k-1=5\), yielding \(k=3\). The new pair \((-3,7)\) gives away neither the join nor the required value. The common continuity definition remains applicable and the FRQ still requires the branch and parameter work.

**Counterpart.** `bc-5-frq-b-q01/a` `a87a3288f665008cca9140d7833b9085376aed3df209b90b08062b70734d3c48`.

## bc-5-mcq-a-q23 — PASS

Current digest `6f58088f49a2204d76071b4a7e6b7cb4bef693e33901d6941ecce5cbeb8dec3d`
Baseline digest `b1cae62c4c76903d59aebc5957fb314449c2f105aec339af25087ce1c31e21e9`

**Disposition** `item-revised`.

**Key and slot.** \(P_3=x-x^3/3!\) and \(f^{(4)}=\sin x\). The stipulated \(M=1\) gives the uniform bound \((3/4)^4/4!=27/2048\), D. A uses \(1/4\) and gives \(1/6144\). B uses \(5!\) and gives \(27/10240\). C uses \(M=1/3\) and gives \(9/2048\). The arithmetic, rational ordering and bound parameter agree. A and C are weak but reproducible wrong inputs. The worked solution correctly treats \(1\) as a bound. The method summary and skeleton loosely say “maximum,” although the attained maximum is \(\sin(3/4)\). The stated \(M\) unambiguously fixes the requested Lagrange calculation. The unchanged trigonometric Unit 10 slot is calculator-off, hard, 170 seconds, and keyed D. The prompt supplies the polynomial and derivative bound, so the work is a short application within that allowance. Selection records the resulting exact bound. The intermediate and current sources agree.

**Transfer and dissent.** The baseline \(h=1/2\) gave the factor \(1/384\) in this item and both written counterparts. BC-2 B04(b) multiplies it by \(2\) to get \(1/192\) and BC-4 B04(c) derives \(M=6\) and gets \(1/64\). Sol preferred changing both degree and distance. Terra regarded the recurrence as ordinary use of the formula and a distance edit as optional. The distance \(3/4\) removes the reusable evaluated factor from A23 while retaining the general degree-three formula. The two FRQ counterparts retain their common factor and their different bound work.

**Counterparts.** `bc-2-frq-b-q04/b` `aff54ab130455ea1c7ca60662394320c5835d100e48974d9b83db93282441b22`. `bc-4-frq-b-q04/c` `1728b90fa0e574427120bc3abefd627e3c58a2b575af4c8851975ae7694a3565`.

## bc-5-mcq-b-q01 — PASS

Current digest `cc93067c779425da482104e0c50ee5aca1191bace398d9b02e321323392baf91`
Baseline digest `539c57a89474ac6a5b2c1da111abc988da882e4bf34f3ad347fc742824ec2664`
Intermediate digest `8f55bd7d2f511ba09744772f4fc34fa0aa701dfe8399176b157c49aef4b4035a`

**Disposition** `item-revised`.

**Key and slot.** Compose the exponential expansion with \(u=x+x^2\). Through degree two, \(1+u+u^2/2\) gives \(P(x)=1+x+3x^2/2\), agreeing with the authored product-of-series derivation. The endpoint evaluation \(0.82+0.82^2/2+0.82^3/2=1.431884\) rounds to C, \(1.432\), and truncates to \(1.431\). A drops the linear term and gives \(1.095684\to1.096\). B drops the quadratic term and gives \(1.1562\to1.156\). D evaluates the upper-endpoint polynomial and gives \(2.8286\to2.829\). The ordered choices, rationales, parameters, bounds and key agree. The integral and evaluate path entries compute the same value, and the pinned `app/src/testing/bc-paths.ts` fixture expects \(1.431884\) for both. The path's displayed readings give the thousandth result. The ledger retains `calc_path: pending`. The analytic Unit 10 exponential Taylor-series/integration slot still fits its medium 160-second allowance, active `[integral, evaluate]` contract and decimal-3 planned C. The decimal bounds give the calculator a practical role after the coefficient work.

**Transfer.** Both reports asked for new expansion work. Baseline B01 integrated \(1+x+x^2/2+x^3/6\) on \([0,1]\) to get \(41/24\). BC-2 B04(a) gives that polynomial and BC-3 A15 yields it under input rescaling. The intermediate \(2e^{x-1}\) quadratic and \(10/3\) integral still let a solver truncate and rescale either earlier answer. Now the quadratic input contributes a new \(x^2\) term, which must be combined with \(x^2/2\) from the ordinary exponential coefficients. Rescaling the input in either prior polynomial while matching the constant and linear terms leaves the quadratic coefficient \(1/2\). A solved earlier item supplies the familiar base expansion, while the composed coefficient and the new integral on \([0,0.82]\) still require work. This resolves the exact polynomial transfer identified for bank variety.

**Counterparts.** `bc-2-frq-b-q04/a` `640b84cb6c67f39cdd38b8097ed26344fc944838136a95ea4986699437056ef7`. `bc-3-mcq-a-q15` `439428cde511e51de01338c1b1cba2d2b9a7bf55157b44faaa4967c762e87085`.

## bc-5-mcq-b-q07 — PASS

Current digest `3a62cc5ac71f8fa2150e135000da8626e982b4d6a9fa8ed02c84601970c7c21f`
Baseline digest `f0e48a0acedd03a255989bcdb54436dca5739524f026690ff860d688755c04bf`
Intermediate digest `ba1f4152527c21996b4b8821f5a5f8ab0af7b3962e14069cff4109bd62d3f010`

**Disposition** `item-revised`.

**Key and slot.** With widths \(1,2,3\) and endpoint averages \(1,\tfrac12,2\), the signed trapezoids are \(1,1,6\) liters. The final basin amount is \(20+8=28\) L, C. A omits the last interval and gives \(22\). B uses a common width of \(2\) and gives \(20+2(1+\tfrac12+2)=27\). A weighted right-endpoint sum also gives \(27\), so B captures either error. D uses weighted left endpoints and gives \(20+4-4+9=29\). Each note reproduces the named error, and the table, its text alternative, binding, solution, ordering and planned C agree. The stem restores the registered basin object and explicitly says signed net flow. The scenario label “basin inflow monitoring” and “inflow sensor” still describe inflow monitoring in a stem that allows net outflow. The applied, tabular Unit 8 net-change slot remains calculator-neutral, medium 160 seconds, with an exact numerical response.

**Transfer and dissent.** Baseline B07 estimated 23 L entering over equal widths. Sol preferred a less repetitive target, such as reconstruction or comparison. Terra regarded the common trapezoid operation as ordinary curricular recurrence and the edit as optional bank variety. The intermediate final-volume question accidentally yielded \(25\) with either actual widths or the average width because its first and last endpoint averages matched. The current terminal rate gives different endpoint averages and moves the common-width result to B. BC-1 B02 and BC-3 written B01(c) still rehearse unequal-width trapezoids from four rate entries, with \(111.5\) and \(85\) L respectively. B07 adds a signed net-rate interpretation and conversion from integrated change to ending volume. The close operation-level resemblance remains, as does Sol's preference for a stronger change in target. BC-5 B11 and written A01(a) use endpoint rectangles for different quantities. B10 uses a reservoir amount graph for a different rate-interpretation task, and the revised B07 uses a basin table. These comparisons supply no B07 value.

**Counterparts.** `bc-1-mcq-b-q02` `674a30a6378e28d9f96472ff5fce2090fbd655d19e2dac4beb6956b8c724d5b0`. `bc-3-frq-b-q01/c` `046e6d16aafffee6e8b60c697bf08215c8e3facb83f0a473003e493b45bfe966`. `bc-5-mcq-b-q11` `11096ec30d7de1982766fb4c2c87eb4c5495d9ac07c894d1a44ea6d38e5731ed`. `bc-5-frq-a-q01/a` `dc3de3faae407ff8985f608754a888bc09de351c4115a30513c154394ad6accc`. `bc-5-mcq-b-q10` `360dac5d3b3bb9ffcdc54091a330b85c337a22f42ead96083251ebaa6a33e011`.
