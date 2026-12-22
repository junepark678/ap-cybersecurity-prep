## bc-3-frq-a-q01/b — PASS

Current digest (b7d7064b) `006f227a9097d3b63afaa14846610a9fd6b5e21829bdd85f8104f421c10c62c5`

Previous digest (6ff2bb28) `096a5b3f0a9ee6638048f2fb8f3849db66590850c8eca3daeffffd78e27452ca`

A005 · outcome `item-revised` · gpt-6.3-astra · 2026-12-22 · #405

**Decision.** The revision makes the arithmetic behind the unchanged key explicit and clarifies how to award partial credit. The original gpt-terra dissent reported 1.832 m versus the keyed 1.834 m. The discrepancy occurs in the final addition. The new intermediate line exposes that step.

**Worked solution and calculator.** Differentiating \(t^3/3-2.0626t^2+3.3756t\) recovers the given velocity. Its antiderivative has value zero at 0. At 4 the last two terms sum to \(-33.0016+13.5024=-19.4992\), so the signed displacement is \(64/3-19.4992=3439/1875=1.834133\ldots\) m. The active calculator path integrates `x^2-4.1252*x+3.3756` from 0 to 4. Independently, Simpson’s rule is exact for this quadratic and gives \((4/6)[3.3756+4(-0.8748)+2.8748]=3439/1875\). This verifies the seven-place display 1.8341333 and nearest-thousandth answer 1.834 m.

**Rubric and examples.** Both points cover calculator integration and antiderivative evaluation.

- **b1** (1.C-1.D, setup) accepts the signed integral or equivalent endpoint difference. The earning example \(\int_0^4 v(t)\,dt\) uses the correct bounds and integrand. The non-earning example \(\int_0^4 |v(t)|\,dt\) gives distance. Incorrect limits also fail b1. A later arithmetic error preserves a correct setup.
- **b2** (4.A-4.E, units) requires b1, the correct rounded value and meters. The earning example shows the signed integral and 1.834 meters. The non-earning example shows the same setup and 1.813 meters, consistent with \(0.333(64)-19.4992=1.8128\). It retains b1 alone. Missing setup, a wrong value or missing or incorrect units each preclude b2.

**Frozen slot and hashes.** The applied, analytic, AB-common linear-motion question and part b match the frozen plan. Unit 8 `u8-motion-integral` retains active integral use, decimal-3, numeric checking, no named method, 180 seconds and the two specified points. Both canonical part hashes match `diff3`. Both blueprint hashes match their ledgers and the question slot hash is unchanged at `5ada21c3b4ae73e5050ea618a43fbd4519ffe8bd6b54c351bd60870407b56f84`.

**Limitations.** This is an offline keyed review of the revision alone, independent of author lines Luna and Sol (b68dddb2) and dissenting line gpt-terra. Astra had prior solving and cross-scoring exposure. I did not adjudicate my earlier scoring. This review supplies no blind solve, independent sitting or timing evidence.
