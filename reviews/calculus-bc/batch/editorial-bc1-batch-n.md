# Calculus BC form 1, batch N — independent editorial check for PR #464

- Reviewer — gpt-6.3-astra (family openai)
- Author — Claude Sonnet 5.5 (family claude)
- Head — `0a6846dc8720a235365b34f28eff997633d97ed1`
- Date — 2026-12-21
- Verdict — CHANGES

I solved the seven calculator-active items from the stems and options before opening any keys or slot plans. This editorial review under `bc-checks/1` leaves the sealed solves to #357.

| id | your answer before reading key | key | agree? | distractors ok? | clue screen | slot fit | verdict |
|---|---|---|---|---|---|---|---|
| bc-1-mcq-b-q01 | A 3.705 | A 3.705 | yes | yes | clear | easy 110 s, derivative | pass |
| bc-1-mcq-b-q03 | D 9 | D 9 | yes | yes, see E-2 | clear | medium 160 s, plot and root | revise E-1 |
| bc-1-mcq-b-q05 | B 14.052 | B 14.052 | yes | yes | clear | medium 160 s, integral | revise E-4 |
| bc-1-mcq-b-q07 | C 6.452 | C 6.452 | yes | errors plausible | flagged E-5 | hard 220 s, root and integral | revise E-5, E-6 |
| bc-1-mcq-b-q10 | B 6.733 | B 6.733 | yes | yes | clear | medium 160 s, extremum and evaluate | revise E-7 |
| bc-1-mcq-b-q12 | C 0.235 | C 0.235 | yes | errors plausible | flagged E-8 | hard 220 s, root and derivative | revise E-8, E-9 |
| bc-1-mcq-b-q13 | B 0.383 | B 0.383 | yes | yes | clear | medium 160 s, evaluate | pass |

## Independent calculations

Each key is unique. The margin below is the distance from 1000 times the answer to the nearest multiple of 0.5. All six decimal answers clear the 0.05 minimum.

- q01 — The product rule gives 1.75 exp(0.75) = 3.70475002907. Margin 0.24997.
- q03 — There are 17 interior crossings, nine upward and eight downward. The zero at 0 is excluded. The count is exact.
- q05 — Composite midpoint integration of the velocity norm gives 14.0522236521. Margin 0.22365.
- q07 — Comparing 3 + 4 sin x − x²/4 at both endpoints and all three stationary points gives 6.45184455110 at x ≈ 1.39546614. Margin 0.15545.
- q10 — The derivative vanishes at x ≈ 5.35669398. The value 6.73260552441 is below both endpoint values. Margin 0.10552.
- q12 — The preimage is approximately 1.833112175. The reciprocal slope is 0.23527575295. Margin 0.22425.
- q13 — The absolute difference between sin(2.2) and 2.2 − 2.2³/6 is 0.38316307049. Margin 0.16307.

All seven match the planned strand, analytic representation, calculator class, operations, answer form, difficulty and seconds. The time judgments assume the intended methods. The expressions use the ADR 0004 subset within its limits, and the ADR 0005 notation compiles. I reproduced the named errors. No other drafted item supplies an answer or method, and the duplicate scan found no matches or leaks among the 15 available items. I used only repository material and calculus.

## Findings

- **E-1 REALISTIC — q03, stem.** The plot-dependent item gives all real numbers and an open counting interval. The precision rule requires an explicit closed plotting domain. Give the derivative on [0, 19] and ask for minima in (0, 19). Keep the endpoint zero out of the count and update the bindings.
- **E-2 CONTRIVED — q03, window distractors.** A and B test the same oversight at two plausible window settings. Restricting the visible graph to positive x gives exactly two minima through 5 and five through 10. The notes could say “visible within the requested interval” to exclude negative x. The shared idea creates no ambiguity or answer clue.
- **E-3 CONTRIVED — q03, crowding.** The closest zeros are 17.017891 and 17.529393, about 6.46 columns apart even at 240 columns. The repository sampler resolved both and every other zero at 240, 320 and 800 columns on [0, 19] with vertical range [−10, 10]. No zoom is needed.
- **E-4 REALISTIC — q05, calculator readout.** The calculator core and quadrature both give 14.05222365231. Correct the four-place readout from 14.0521 to 14.0522. The three-place key stays B.
- **E-5 REALISTIC — q07, dependent options.** B and C have identical decimal tails and differ by exactly the initial value printed in the stem. Adding 3 to B picks C without locating a maximum or integrating. Replace B with an unrelated named error and recompute it.
- **E-6 REALISTIC — q07, solution and methods.** The maximum occurs at a root r ≈ 1.3955. The derivative at 1.3955 is about −0.0001503, so identify the maximum as F(r) and use approximation signs for rounded substitutions. Include the direct antiderivative and candidate comparison as an in-scope method. The recorded path shows only the first root and integral. Explain how to repeat the comparison for the other candidates.
- **E-7 REALISTIC — q10, solution.** The Extreme Value Theorem guarantees existence for continuous f on [3, 8]. The interior critical-point condition follows from Fermat’s theorem. Separate those statements and use f″(x) = 2 − 4/x > 0 to justify uniqueness. The endpoint evaluation step should also mention repeating it at 8.
- **E-8 REALISTIC — q12, dependent options.** In an inverse-function question, 1/4.250 rounds to C and C² rounds to B. A student can recover the reciprocal slope from D and recognise its square without solving for the preimage or differentiating. Replace the linked distractors with independent errors.
- **E-9 REALISTIC — q12, solution.** The equality g′(8) = 1/4.2503 treats a rounded derivative as exact. Keep 1/f′(g(8)) exact and use ≈ before the numerical reciprocal.

Refresh the affected item hashes and rerun the checks after revision. The calculator probes above do not certify a full UI replay.

## Author response

- **E-1** fixed: q03 now gives f′ on the closed interval 0 ≤ x ≤ 19 and counts minima on the open interval (0, 19); both sentences are bound (`lower`, `upper`) and the check requires f′(0) = 0 to be excluded.
- **E-2** left as CONTRIVED (reviewer's own judgment): the two window distractors stay.
- **E-3** left as CONTRIVED: the closest zeros stay 0.51 apart and the check still requires a gap above 0.5.
- **E-4** fixed: the q05 calculator readout is 14.0522.
- **E-5** fixed: q07 option B no longer differs from the key by the stem's constant 3. It was first the value at the last relative maximum (−6.582); after the merge with batch E that option set had the same sign pattern as `bc-1-mcq-a-q29` and failed the dupes check (same option set after normalization), so B is now the place of the maximum, 1.395 (`gave-the-place-of-the-maximum-instead-of-its-value`). The key is unchanged; the option set is −24.176, 1.395, 6.452, 6.939.
- **E-6** fixed: the q07 solution calls F(r₁) the maximum with the root r₁ of F′ kept exact, uses approximation signs for every rounded substitution, adds the direct antiderivative F(x) = 3 + 4 sin x − x²/4 as a second in-scope method, and says how to repeat the root and integral steps at the other zero and the endpoints.
- **E-7** fixed: the q10 solution credits the Extreme Value Theorem with existence only, Fermat's theorem with the candidate points, and f″(x) = 2 − 4/x > 0 with the single zero; the evaluate step also reads f(8).
- **E-8** fixed: q12 options B and D are replaced by independent errors, the dropped chain-rule factor (1/(3 + e^{g(8)/2}) ≈ 0.182) and g(8) ≈ 1.833. The key is unchanged and no option is the reciprocal or a power of another.
- **E-9** fixed: the q12 solution keeps g′(8) = 1/(3 + ½e^{g(8)/2}) exact and writes ≈ before the numerical reciprocal.
- **Code 1** fixed: `bc_machine_bc1.py` no longer imports a batch while it is imported. `CHECKS` and the batch check functions are found on demand through a module `__getattr__`, `registries()` lists the pilot and each batch, and `fold_in_batches()` merges them and fails on a repeated item id. New tests cover both import orders and require the disjoint union of the registries to equal the drafted item records and the ledger rows.
- **Code 2** fixed: the second q07 method no longer starts from the first method's root. It samples the antiderivative at 200001 points over the whole interval, takes the largest, refines it by golden-section search and only then compares it with the first method.
