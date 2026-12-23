# ROOM-CLEAN #516 · BC-1 question 6

**Keyed editorial review by `gpt-6.3-astra`** of `bc-1-frq-b-q04` at `50fbcf29906129523fd683cd0163d19df9ada656`. The predecessor ledger is from `81f5369f`. The replacement changes the mathematical tasks in all three parts. All three keys are correct. **Clear (a) for an editorial `item-revised` decision. Hold (b) and (c) for rubric changes.**

The predecessor records `agree` with no adjudication or associated finding for each part. Use `superseded_dissenting_lines: []` for each revision. The supplied hash manifest and predecessor ledger cover the same 65 rows. Exactly these three hashes changed. The table uses the supplied part hashes.

| Part | Replacement item_hash | Predecessor supersedes_hash |
|---|---|---|
| (a) | `607e22e34cee84163777f1cbb2dfa59e7bc84094e0d837c467c3f5147c745e17` | `6e7a4655439dd028608902a010aa70f1ec3f24c6a72f74030cae452766ea465a` |
| (b) | `0ed02429e80f3f10bbce35311c8b561d1ee528d60d7a5b388c6124b31883ece5` | `de6043376ea8211a367bbf6523decb438a4ad57d635bd67bf1338b7b854ff64d` |
| (c) | `6430027ea6e52df943ee246ce99adeff36fe2566306f16fe5db62ad9a4d615c1` | `e8dd987ea63df0a58414c9bc9840713b33d1f7bbf143fdf920e203f9eaa861ac` |

## Decisions by part

**(a) Clear.** The request for a general term, starting index and derivation from \(F\) is explicit. Reflection multiplies coefficient \(m\) by \((-1)^m\), so averaging keeps only even powers with coefficients \(1/(2n)^2\). Inside the radius, applying \(x\,d/dx\) gives \(\sum_{n=1}^\infty x^{2n}/(2n)\). Criteria a1–a3 distinguish parity, the differential operation and valid indexing. Equivalent indexed forms are covered. Part (b) repeats the target without giving its coefficients.

**(b) Hold for b1, line 181.** The stem asks for simultaneous convergence of the series, including both boundaries. For \(t\notin\{0,1\}\) the two ratio limits are \(t^2\) and \((t-1)^2\). Both are below one precisely on \((0,1)\). Outside \([0,1]\) at least one exceeds one. At 0 the shifted input is \(-1\), and at 1 the unshifted input is \(1\). Each gives half the divergent harmonic series. This proves the complete answer without classifying the other series at either boundary. The reference correctly observes that input zero gives all zero terms, but b1 makes this additional fact compulsory. Allow a direct two-input argument that treats the boundaries separately. Keep b2 for intersection and exterior exclusion and b3 for the two decisive boundary tests. In b2 the failure description would be clearer as “Uses a union or fails to rule out exterior values.”

**(c) Hold for c1 and c3, lines 295 and 333–335.** The prompt requests a two-term approximation, use of its error and both strict comparisons. \(S_2=-11/36\) and the next term is \(-1/243\). The signed solution \(S_3=-301/972<F(-1/3)<S_2\) is valid. There is also a complete solution using only absolute error. Signs alternate and the magnitude ratio \(n^2/[3(n+1)^2]<1/3\) ensures strict decrease to zero. Thus \(|F(-1/3)-S_2|\le 1/243\), giving

\[
-31/100 < -301/972 \le F(-1/3) \le -293/972 < -30/100 .
\]

The strict outer gaps are \(2/6075\) and \(7/4860\). Hence \(k=-31\) uniquely. The prompt never requires the error direction. Accept the first omitted magnitude in c1 and a justified signed or absolute bound in c3. Retain c2 for comparing both hundredths and identifying the integer. Update the method and examples accordingly.

## Machine and delivery coverage

The archived test's task and binding literals agree with the item and expand to the displayed data. I inspected the check source and recomputed the mathematics independently. Its imported project helpers are outside the archive, so I did not execute the full harness.

- **(a) Structural.** The check parses the index and tests nine terms plus a centered difference of the original average. I checked coefficients through degree 400 and 161 real inputs from −0.8 to 0.8 against \(-\tfrac12\log(1-x^2)\). The maximum centered-difference discrepancy was below \(1.5\times10^{-10}\). The coefficient argument establishes the general case.
- **(b) Exact.** Interval intersection agrees with \(\max(|t|,|t-1|)=|t-1/2|+1/2\). The code checks the endpoint inputs, interval data and open-interval text. Harmonic divergence and the ratio argument require mathematical review.
- **(c) Exact.** I recomputed \(S_3<S_{13}<S_{14}<S_2\) using rational sums. All four give the same floor after multiplication by 100. The test checks the keyed signed enclosure and integer. Neither exact check addresses rubric coverage of other valid proofs.

The frozen blueprint hash matches the predecessor ledger. Question 6 matches the BC-only analytic series slot, paper response, no calculator or figure, no named method, three Unit 10 strands, all nine criterion IDs, kinds and skill groups, and practice allocation [2, 1, 5, 1]. The plan allows 270 seconds per part. The compiled prompts, rationales and criteria match the archived source. Both A4 and Letter have all prompts on booklet page 5, response pages 14–16 and the review on page 6. Both archived render checks report zero failures.

## Clue and duplicate screens

**Clear for all three parts.** The five-form comparison covers 210 MCQs and 112 FRQ parts. Zero pairs reached the 0.50 reporting threshold. None of 45 leak candidates involves this question. BC-1 A18 tests a single shifted series with different endpoint behavior. A24 integrates an exponential. A10 and A26 use standard convergence facts. No prompt supplies the reflected derivative, joint convergence set or hundredth. The other forms' differentiation, inverse-tangent integration and alternating-error exercises have different data and tasks.

- The five numeric files contain 1,111 directed rows involving Q6, respectively 232, 217, 209, 217 and 236. Six are internal to Q6. Across 310 other item or part IDs, external outgoing/incoming counts are 265/98 for (a), 257/98 for (b) and 263/124 for (c). Of the 1,111 rows, 1,092 use only 0, 1, 2 or 3. The exact interval in BC-3 B12 and BC-5 A17 is an unrelated hypothesis.
- All 19 remaining rows concern (c). On BC-1, A04 uses 0.3 as a geometric ratio, A06 and B02 have 11 in tables, and A20 has positive 31 in a table. Across forms the remaining 11, 30, 31 and 36 hits involve unrelated data or intervals. The reverse 1/3 flag from BC-5 FRQ B04(a) concerns an integrated inverse-tangent expansion. No match gives the signed input together with the required enclosure or integer.
- The study screen covers 43 files and 1,433 passages. None of its 278 candidate pairs involves Q6. Direct Unit 10 review found an integrated geometric series, a single shifted interval with convergent endpoints, and a four-term alternating inverse-square exercise. They share techniques without the reflection, simultaneous evaluations or hundredth comparison.

Figure and common-scope screens are inapplicable. Timing remains open. This review carries no timed solve credit and makes no score or blind-vote decisions. Recheck affected hashes after edits and use fresh independent whole-form solves for the final version.
