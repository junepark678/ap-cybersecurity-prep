# #405 · BC-5 ROOM-CLEAN keyed editorial recheck

**Reviewer** Sol (`gpt-6.2-sol`, OpenAI) · 2026-12-22 · offline keyed editorial review.

**Source pins** Current `236e3aef1fe28b53f14ba9471b2d58d8dd60838b`, baseline `740f86ab2f8ce27caf57745dfa9eb0017840b4ea`. Repository references are relative to the repository root. An item ID resolves to `items/calculus-bc/bc-N/<item-id>.yaml`. The comparison reports are the supplied `sol-collisions.md` and `terra-collisions.md`.

I recomputed all 65 current BC-5 item and part content digests against `current5.yaml` and the current ledger. Exactly five differ from the baseline ledger. For those five I recomputed the baseline digests directly from their pinned source and verified both digests against `diff5`. I also recomputed current bank item and part digests for the counterparts cited below. Each cited counterpart has the same digest in the baseline ledger and current source. All five passed the structural item check against the frozen blueprint. The editorial findings below also cover the actual mathematical family, solution, methods, distractor notes and bindings. Some of those annotations fall outside the canonical content digest.

**Involvement and limits.** The ledger credits Luna as form author. I previously adjudicated the A05 wording as `bc-5-A001`, contributed to BC-5 written A01, B01 and B04, and contributed to comparison items including BC-2 written B04, BC-3 A15 and written B01, and BC-4 written B04. I authored the earlier Sol collision report. Treat the affected comparisons as keyed technical evidence with those conflicts. This memo supplies zero blind solves, timing observations, scoring approvals or independent clearance of my prior work. I reviewed the authored calculator path algebraically and consulted the supplied replay log. The current B01 ledger still records `calc_path: pending`. This review does not include a print or screen-reader check, or an exhaustive new semantic collision screen. All timings below are editorial judgments.

**Dissent.** Both historical Astra and Terra solves agreed with the key on each of the five baseline digests. All five carry `superseded_dissenting_lines: []`. The earlier A05 adjudication, `bc-5-A001`, also has an empty list. Preserve the original ledger evidence on all other rows and the two reports' dissenting judgments about transfer. A PASS here supports an `item-revised` disposition on the reviewed replacement. It provides no fresh solve evidence under `bc-checks/3`.

## bc-5-mcq-a-q05 — REVISE

Current digest `949af573f45b425388f20b87ec7f4be092e189d22be182fc6112d64a2d2e48ce`
Old digest `40905c43c63c35a502f4b6ec2dc88bae891db87fbda59940970732ef36301803`

**Key and rationale.** D is uniquely correct. Substitution into \((e^{3x}-1-3x)/(x\cdot x)\) gives \(0/0\). Both functions are differentiable and the denominator derivative \(2x\) is nonzero on a deleted neighborhood. The first derivative quotient \((3e^{3x}-3)/(2x)\) is still \(0/0\), and a second application gives the finite limit \(9/2\). A tests \(2x\) at the excluded point, B tests \(3e^{3x}-3\) there, and C correctly identifies the first quotient's form but wrongly uses it to prohibit another application. The statements, explanatory notes and instantiated formula agree.

**Slot and transfer.** The analytic, calculator-off Unit 4 task fits 120 seconds and planned D, but the frozen slot specifies the logarithmic family. The new numerator is exponential. The old numerator shared \(\ln(1+2x)\) with A03. Sol asked to separate the numerator families, while Terra kept the old pair as a shared elementary substep. Terra observed that every old A05 choice already disclosed \(0/0\), and the decisive step was applicability on a deleted neighborhood. The current change removes that specific same-form overlap, but recreates the baseline cross-form template flagged in `editorial/sol-calculator.md`. BC-1 A11 evaluates \((e^{10t}-1-10t)/(5t^2)\). Under \(t=3x/10\), its quotient times \(9/20\) is exactly the new A05 quotient. The double cancellation, first derivative quotient's \(0/0\), and \(2x\)-type denominator check transfer from a solved A11. The printed A11 stem asks for a value, so this is a cross-form structural repeat. Use a distinct logarithmic construction and recheck its options and applicability rationale. Refresh BC-5 A03's ledger comparison, which still describes the old A05 expression.

**Counterparts.** `bc-5-mcq-a-q03` `57181f6e0b9dbf67bfabae0014e84232bc2a1d9c338a559c08e5ee6775a1c9ac`. `bc-1-mcq-a-q11` `81fba06989f833c03b8a49605423cd8c088b6fbd3b6f23424207271874e5be89`.

## bc-5-mcq-a-q09 — PASS

Current digest `5c674e7c4062382f53df2f52b6e6d820cf433d8b20953479d8cf154d11b6e0f2`
Old digest `dfbf2fda31e0512a4f13b455d3c6ece2906ad76b9622aeb40cc185763e3ab54c`

**Disposition** `item-revised`.

**Key and rationale.** A follows because the two-sided limit is 7 and \(h(-3)=7\). B infers differentiability from agreement of function limits and C infers a local maximum. The example \(h(x)=7+|x+3|\) satisfies the stem and refutes both. D incorrectly extends a condition at one point to the entire real line. The new point and value agree across the stem, choices, solution and parameters. The verbal Unit 1 continuity justification, calculator-off medium slot, 120 seconds and planned A fit.

**Transfer.** Both reports called for revising the same-form cue. The old stem printed a common limit and function value of \(5\) at \(2\). BC-5 written B01(a) asks for \(f(2)\) and the continuity parameter, with \(2^2+1=5\) and \(2k-1=5\) giving \(k=3\). The new \((-3,7)\) pairing supplies neither the join nor the value. The common continuity definition is still useful course knowledge and the FRQ's branch calculations remain distinct.

**Counterpart.** `bc-5-frq-b-q01/a` `a87a3288f665008cca9140d7833b9085376aed3df209b90b08062b70734d3c48`.

## bc-5-mcq-a-q23 — PASS

Current digest `6f58088f49a2204d76071b4a7e6b7cb4bef693e33901d6941ecce5cbeb8dec3d`
Old digest `b1cae62c4c76903d59aebc5957fb314449c2f105aec339af25087ce1c31e21e9`

**Disposition** `item-revised`.

**Key and rationale.** \(P_3=x-x^3/3!\) is correct and \(f^{(4)}=\sin x\). Using the stipulated upper bound \(M=1\), the uniform degree-3 Lagrange bound on the stated interval is \((3/4)^4/4!=27/2048\), D. A uses \(1/4\) and yields \(1/6144\), B uses \(5!\) and yields \(27/10240\), and C uses \(M=1/3\) and yields \(9/2048\). The choices are correctly ordered. A and C use weak but reproducible wrong inputs. The worked solution correctly describes \(M=1\) as a bound. The method summary and skeleton loosely say “maximum” even though the actual maximum on this interval is \(\sin(3/4)\). The stem's explicit \(M=1\) fixes the calculation being assessed. The trigonometric, calculator-off Unit 10 Lagrange slot, 170 seconds and planned D fit. Since the choices are numbers, the response records selection of the bound.

**Transfer.** Sol preferred changing degree and evaluation distance for variety. Terra recommended keeping the shared formula and regarded a distance change alone as an optional variety edit. The old distance \(1/2\) gave all three items the exact factor \(1/384\), multiplied by \(M=2\), \(6\), and \(1\) in BC-2 B04(b), BC-4 B04(c), and BC-5 A23 respectively. The new distance removes the reusable evaluated factor from A23. The general cubic-remainder procedure still transfers. BC-4 also requires determining its derivative bound. That residual is ordinary formula use and does not give this item’s arithmetic or answer. The BC-2/BC-4 resemblance itself persists.

**Counterparts.** `bc-2-frq-b-q04/b` `aff54ab130455ea1c7ca60662394320c5835d100e48974d9b83db93282441b22`. `bc-4-frq-b-q04/c` `1728b90fa0e574427120bc3abefd627e3c58a2b575af4c8851975ae7694a3565`.

## bc-5-mcq-b-q01 — REVISE

Current digest `8f55bd7d2f511ba09744772f4fc34fa0aa701dfe8399176b157c49aef4b4035a`
Old digest `539c57a89474ac6a5b2c1da111abc988da882e4bf34f3ad347fc742824ec2664`

**Key and rationale.** With \(u=x-1\), the required quadratic is \(2(1+u+u^2/2)\). The integral over \(u=0\) to \(1\) is \(2(1+1/2+1/6)=10/3\), or C, \(3.333\) to three decimals. A omits the linear term and gets \(7/3\to2.333\), B omits the quadratic and gets \(3.000\), and D substitutes the upper endpoint into \(P\) and gets \(5.000\). The options, notes, path expressions and readings agree. The integral and evaluate operations give the same reference, and the pinned replay fixture expects \(10/3\) for both. The analytic family and Unit 10 Taylor integration strand, medium 160-second allowance, calculator-active `[integral, evaluate]` path and planned decimal key C fit formally. The short rational sum allows efficient hand evaluation, so the calculator adds mainly numerical convenience.

**Transfer.** Both reports asked for a different base expansion. The exact old cubic and old key \(41/24\) are gone, but construction still transfers by truncation and an affine substitution. Delete the cubic term of the BC-2 written B04(a) answer and multiply by 2 with \(u=x-1\). From BC-3 A15, substitute its input \(u/2\), truncate and multiply by 2. Both operations give the entire new integrand on the same normalized interval \([0,1]\). The new answer is even twice the unrounded quantity behind the old B01's omit-cubic distractor. Integration and rounding remain, so this is the original cross-form bank-variety finding rather than a new same-form cue. Keep the frozen exponential family and calculator contract while making the expansion or required coefficient work substantively different.

**Counterparts.** `bc-2-frq-b-q04/a` `640b84cb6c67f39cdd38b8097ed26344fc944838136a95ea4986699437056ef7`. `bc-3-mcq-a-q15` `439428cde511e51de01338c1b1cba2d2b9a7bf55157b44faaa4967c762e87085`.

## bc-5-mcq-b-q07 — REVISE

Current digest `ba1f4152527c21996b4b8821f5a5f8ab0af7b3962e14069cff4109bd62d3f010`
Old digest `f0e48a0acedd03a255989bcdb54436dca5739524f026690ff860d688755c04bf`

**Key and rationale.** Widths \(1,2,3\) multiply the endpoint-average rates \(1,1/2,1\), so the signed volume change is \(1+1+3=5\) L and the final amount is C, \(25\) L. A omits the last interval and gets \(22\) L, B omits the first and gets \(24\) L, and D substitutes the left sum and gets \(20+4-4+9=29\) L. Each rationale matches its choice. The table, text alternative, bindings and arithmetic agree. The tabular, applied Unit 8 net-change format, neutral calculator slot, 160 seconds and planned C fit. The stem now describes a reservoir and a signed rate, while the annotations still describe basin inflow monitoring and an inflow sensor. Align the narrative and registered scenario when revising. The same-form B10 also uses the word “reservoir” but reads slope and concavity from an amount graph and supplies no B07 result.

**Transfer and blocking distractor gap.** The old item estimated the 23 L entering over three equal widths with four positive rates. Sol recommended a target that required more than resumming the table, while Terra regarded the three tasks as normal curricular recurrence with an optional variety edit. The new stem adds signed rates, unequal widths and a start-to-final conversion. BC-1 B02 and BC-3 written B01(c) still rehearse the weighted trapezoids and give different results, 111.5 and 85 L. BC-5 B11 and BC-5 written A01(a) use rectangle sums for other targets and do not supply the new result. However, the old BC-5 equal-width recipe still gets the new key after the added starting volume. Replacing the widths by their average of 2 yields \(20+2(1+1/2+1)=25\). The equal first and last endpoint averages cancel the width errors. As a result, correctness gives no evidence that the solver used the actual widths. Choose data that separate actual-width and common-width calculations, and consider making the common-width result a distractor. BC-1 B02 already models that misconception with a distinct wrong choice.

**Counterparts.** `bc-1-mcq-b-q02` `674a30a6378e28d9f96472ff5fce2090fbd655d19e2dac4beb6956b8c724d5b0`. `bc-3-frq-b-q01/c` `046e6d16aafffee6e8b60c697bf08215c8e3facb83f0a473003e493b45bfe966`. `bc-5-mcq-b-q11` `11096ec30d7de1982766fb4c2c87eb4c5495d9ac07c894d1a44ea6d38e5731ed`. `bc-5-frq-a-q01/a` `dc3de3faae407ff8985f608754a888bc09de351c4115a30513c154394ad6accc`. `bc-5-mcq-b-q10` `360dac5d3b3bb9ffcdc54091a330b85c337a22f42ead96083251ebaa6a33e011`.
