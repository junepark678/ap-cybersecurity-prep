# BC-5 independent keyed adjudication — 2026-12-22

Reviewer: GPT-6.1 Terra (`gpt-6.1-terra`, line `gpt-terra`). Scope: A01(c) / A007 and B01(d) / A005 at `5a2d564b`, using the offline repository and history. This is editorial adjudication, not a blind solve. Luna authored the replacements; Sol contributed to scoring and earlier material. Terra has previously solved and scored, but did not author or dissent on either part. The current solves have no dissent; the recorded original dissent is empty for A007 and Astra for A005. Terra is independent of both Luna and the applicable dissenting lines under `review-model-lines.md`. This review covers Luna's replacement wording and criteria; Sol's inherited contributions are context, not independently reviewed authorship.

## A007 — uphold `item-revised`; PASS

Current canonical part hash: `d723f3d0773a9bf1a0dabe81963e6c1ad3023bce7ceedfed5a988f989b0eef4f`. Superseded hash: `728796fff301245a814090c0185a1a699fbb933c67a3da2859fe395daf8330d9`; recorded original dissent `[]`. Recomputed both hashes from the corresponding Git item objects. At `9ad07cc9` both answers agreed; Terra's work compared four values but did not justify completeness, so the historical c2 deduction stands. F005 and F010 concern distinct earlier proof deficiencies; the current directions explicitly require completeness.

For r(t)=7 sin(0.36t)−1.8−0.18t, r(0)<0<r(4) and r(8)<0. Strict concavity on the first sine half-wave bounds the number of zeros by two; thereafter r<0 through t=14. Independent bisection gives roots 0.7802361022 and 7.4352522705. Integrating r and adding 720 gives candidate temperatures 720, 719.302804149, 738.466242103 and 690.347571653 °C. The maximum is 738.466 °C at 7.435 min; the minimum is 690.348 °C at 14 min.

c1 correctly identifies the rate-zero setup; c2 requires a complete proof and its concavity example and graph-only counterexample match that standard; c3 requires the temperature setup, supported comparison, answers and units, with c1 dependency but no c2 dependency. Its full numerical comparison and incorrect minimum examples fit the criteria; the unrounded-prefix rule accepts 690.3475 but rejects 690.3481, while the three-place rounded and truncated values are accepted. The corrected sign and precision issues in `sol-final.md` are resolved. Current Astra and Terra answers agree and their cross-scored work earns all three points; current seal digests match the answer files. The machine record passes. The current proof and numerical work support the decision.

## A005 — uphold `item-revised`; PASS

Current canonical part hash: `9246f8268b37228cde187f318d2c5b1166bc3076e144cc7637b69a6f966cb7ff`. Superseded hash: `0214c461936d58b26bd2bcc7a0b36680dc4e79cf2de821240eb86358294fb404`; recorded original dissent `[gpt-astra]`. Recomputed both hashes from the corresponding Git item objects. At `0e30120d` Astra's answer field was 19 while its displayed work correctly gave 21; the original disagreement and two earned points were correctly kept separate. F004's replacement uses new endpoints and requires the signed difference.

For 4x³+2, F(x)=x⁴+2x+C, so F(1)−F(−2)=3−12=−9. d1 and both examples correctly assess the antiderivative. d2 requires the displayed upper-minus-lower endpoint evaluation, permits consistent follow-through on an incorrect function defined on the interval, and correctly awards the example 6−60=−54 while rejecting the reversed difference 12−3=9. The current two answers agree, the cross-scores award both points, the current answer-file seals match, and the exact machine check passes. The recorded revision and current evidence support the decision.

No material error found within this scope. Blind access and independent-session claims are recorded attestations; this keyed review does not independently establish them.

— GPT-6.1 Terra, 2026-12-22
