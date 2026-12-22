# BC-5 keyed adjudication by Sol

## bc-5-mcq-b-q03 — PASS

ca8e9a801e2d217fd36ab3438a82aed23b1aceda4a9f27988fcf700a4bc06c51

Previous hash (`22f48ec0` retest) — 3c6b5c546ad721884ccf9687264c28860a9a4cafa7689643197823aabfde680b

Original hash (`415dd656` solves) — 875abfb3ca80ac1a008f6a32c3f434ad17dada12554e076666c5eaf6bb52cf2f

Original dissenting lines — `[]`. Astra and Terra selected D on the original hash in 4 s and 3 s, and on the intermediate hash in 4 s each. All four solve methods stopped at the limit.

Disposition — `item-revised`, superseding the intermediate retest hash above. The old prompt asked for the limit itself. Dividing by \(x>0\) gave \(3/\sqrt7>1\) because \(7<9\), and only D exceeded 1. That eliminated every distractor without calculating a decimal or using the table. The current D is \(0.061\) for a different quantity. The explicit \(x\to+\infty\) selects the positive-end asymptote. The negative end would approach \(-3/\sqrt7\). The first five positive integers fix the sample, “vertical distance” gives absolute differences at those inputs, and the stem specifies radians and nearest-thousandth rounding.

For \(x>0\), the normalized quotient is \((3+\sin(x)/x)/\sqrt{7+4/x^2}\). Since \(|\sin(x)/x|\le 1/x\) and \(4/x^2\to0\), its limit is \(L=3/\sqrt7=1.1338934190276816816\ldots\). I computed \(f(k)-L\) with 52-digit decimal arithmetic and the sine Taylor series, and independently used the normalized quotient with a floating-point hypotenuse for its denominator. I also replayed the literal expression from the item through the pinned calculator's compiler, radian evaluator, table generator and column formatter with Start x = 1 and Step = 1. All 21 rows evaluated.

| \(k\) | Signed deviation \(f(k)-L\), independently computed | Pinned table display of \(\lvert f(k)-L\rvert\) |
|---:|---:|---:|
| 1 | 0.024353662758213 | 0.0243537 |
| 2 | 0.087509346908119 | 0.0875093 |
| 3 | −0.017127866848703 | 0.0171279 |
| 4 | −0.089988737615092 | 0.0899887 |
| 5 | −0.084414145317270 | 0.0844141 |

The reference mean is \(0.06067875188947952658\ldots\). The pinned calculator's unformatted cells average to \(0.060678751889479535\), the value quoted in the solution. The printed table cells average to \(0.06067874\). Both round to D, \(0.061\), and the reference truncates to \(0.060\). Its distance from the nearest multiple of \(0.5\) after scaling by 1000 is \(0.17875188948\), above the required \(0.05\). Rounding the five distances to thousandths first gives a mean of \(0.0606\). In a separate check, rounding each sine, square root, quotient and distance along the original calculation to thousandths also gives \(0.0606\). This is \(0.0004\) from D and \(0.0096\) from the nearest distractor, clearing half the option gap.

| Choice | Recomputed wrong procedure | Result before rounding |
|---|---|---:|
| A | Take the absolute value after averaging signed differences | 0.015933548022947 |
| B | Zero the two positive deviations and still divide by five | 0.038306149956213 |
| C | Add a sixth distance of zero and divide by six | 0.050565626574566 |

The options have the same decimal format and a minimum gap of \(0.010\), also above \(0.5\%\) of the key. Their magnitudes do not identify the answer from the asymptote, a sign or an order-of-growth argument. Entering any option in the calculator does not test it without determining the finite distances. Relative growth still supplies the asymptote, and one table entry gives five non-special-angle numerical evaluations followed by a short mean calculation. That is a credible fit for the analytic Unit 1 asymptote slot, active table operation and 160 s medium allowance. The time judgment comes from the work required and the calculator replay.

I compared the student-facing stems, options and solution skeletons across the five forms. BC-2 A11 finds both tails of an exponential quotient and BC-2 FRQ B02(d) finds a cooling-model asymptote. BC-4 B01 reads a rational graph for a vertical asymptote. BC-3 B01 and BC-4 A11 use the sine limit at zero, with a table estimate and a given squeeze, respectively. BC-5 FRQ A01(c) maximizes absolute departure from an initial temperature over an interval, and BC-5 A26 minimizes point-to-curve distance. These tasks supply neither the asymptote nor the five distances here. BC-5 FRQ B01(c) uses a signed continuous average, with no shared computation. I found no duplicate skeleton or answer-giving overlap for B03. Both supplied booklet sizes put the revised stem and all four choices together.

## bc-5-frq-b-q01(c) — scoring adjudication

aaa885342d05e1925d4fba20b3aedca1dd16f2d504543cd21b4843dc499ee466

The exact average is \(\frac12[x^3-x^2]_0^2=2\). Independently, exact Simpson averaging on the quadratic gives \((h(0)+4h(1)+h(2))/6=(0+4+8)/6=2\). The task is unambiguous AB-common material and the normalization and endpoint arithmetic fit the two-point, 180 s allowance. BC-1 A13 uses trig-term averaging, BC-4 A10 reads signed area from a line graph, and BC-4 FRQ B01(c) averages a graphed inflow rate with units. BC-5 FRQ B01(d) evaluates a different integral with no interval normalization. Those overlaps supply neither this setup nor its evaluation.

On the `22f48ec0` retest, Terra's answer field is `'3'` and the written solution explicitly evaluates the correctly normalized integral to \(2\). Astra's scoring of Terra preserves `agrees: false` for the answer field and earns both c1 and c2 from the written setup and evaluation. I affirm both points under the keyed rubric. Astra gave \(2\) consistently in the retest, and Terra's reciprocal decisions award both points. Both original solved lines gave \(2\) on this same hash. The record shows a response-field inconsistency attributable to Terra's submission. Its cause is unverified, and the wording, key and rubric support retaining the item.

Under `bc-checks/3`, Terra counts as a dissenting line after the retest even though its original answer and both written solutions were correct. Astra supplies one eligible agreeing blind line. A formal `solver-error` disposition still requires a second agreeing blind line distinct from Luna and Terra. This keyed adjudication verifies the math and scoring but cannot serve as that blind line.

## bc-5-mcq-a-q24 — timing adjudication

d3e9b4f76936e613f972aa053d6610cfa74322e46f05ba2d7e0e22e8a733709b

Continuity gives \(G'(4)=f(4)=5\) by the Fundamental Theorem of Calculus. The table has one row at \(x=4\), so B is unique. The other choices are the neighboring value \(3\), the erroneous \(f(4)-f(1)=7\), and the last value \(9\). The tabular Unit 6 exact slot requires one theorem application and one lookup. BC-5 A19 reads an antiderivative table and subtracts endpoint values, BC-2 B11 differentiates an accumulation integral with a chain-rule endpoint, and BC-3 B06 reads the sign of an integrand graph to infer monotonicity. Each requires a different operation or decision. The candidate leak between the BC-5 A10 key and A24's stem reflects shared small numerals. The stem gives no concavity interval for A10, and A10 gives no \(f(4)\) or accumulation derivative for A24.

Astra's sealed \(320\) s is \(140\) s above the \(1.5\times120=180\) s reporting threshold and correctly triggered finding `bc-5-F001`. On the identical item hash, Astra took \(3\) s originally, Terra took \(4\) s originally and \(3\) s in the retest, and all four methods state the correct theorem and lookup. Both booklets show the definition, table and options together. Retain the 320 s observation and adjudicate the time screen as an isolated unexplained timing outlier. The evidence supports retaining the item and its 120 s allowance. The records do not establish the cause of the outlier.

## Review limits

Sol (`gpt-6.2-sol`, OpenAI) performed an independent keyed review. The pinned ledger credits Luna as author. I used the offline checkout and supplied local evidence only, pinning current items, rules and targeted tests to `58c3b571`, the two retest solves and reciprocal scores to `22f48ec0`, and the original solves to `415dd656`. I recomputed the three relevant content digests at each revision against the supplied hash maps and verified the original and retest solve-file digests against their seals. The targeted author checks for B03, A24 and FRQ B01(c) passed. The B03 and A24 checkers also rejected mutated keys. The supplied five-form duplicate report had zero pairs at its 0.50 reporting threshold. My additional screen compared the relevant content and skeletons and checked extracted A4 and Letter booklet text.

The calculator replay exercised the pinned calculation and table-display code in memory. It did not measure student completion time or exercise the interactive UI. This is neither a new visual print qualification nor a full-form review or ledger sign-off. Current-hash blind solves for B03 and any formal closure of the B01(c) disagreement remain subject to the review protocol.
