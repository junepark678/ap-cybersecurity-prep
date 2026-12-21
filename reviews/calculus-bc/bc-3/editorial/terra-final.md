# BC-3 final targeted recheck

Pinned commit: `6f430f3a`. Reviewed q02 and q04, especially the three changed parts, against `terra-latest.md` and `screen-frq.md`. The complete q02 and q04 YAML files in `full4/items` are byte-for-byte identical to the corresponding `git show` files. The full hashes below are the entries in `full4/hashes.yaml`, also matching `hashes-6f430f3a.yaml`; I did not independently recompute the part-hash serialization.

## q02/d — PASS

SHA-256: `13b0b6264ca5583b848e617e69053ca2fefa12411af7288ee9a3eeb24c157d30`

At the shown instant y=12 and dy/dt=−3/2 ft/s, so d(x+y)/dt=2−3/2=1/2 ft/s: the route length increases at 0.5 ft/s. The new prompt does not disclose the vertical rate requested in (a); its dependence on a student's earlier result is intentional follow-through, not an answer clue. d1 and d2 consistently accept carried signed vertical rates and interpret positive, negative, and zero sums. The zero-sum example correctly awards stationary behavior, resolving the earlier concern. The unit rule accepts converted equivalent length-per-time units and rejects unconverted values. The earning and non-earning examples match their stated criteria.

## q04/b — PASS

SHA-256: `80b29dd58d393e2aa89ceabfe8405487752e24230f5c9414eb94e1729b961ae5`

The ratio or root limit is |x−2|/4, giving radius 4 and interior (−2,6). The original series is alternating harmonic and convergent at −2, harmonic and divergent at 6, so the correct interval is [−2,6). b1 accepts a root-test derivation, b2 carries a consistently applied incorrect radius, and b3 now requires reasoned endpoint tests and an assembled interval. With carried radius 3, endpoints −1 and 5 are each three units from center 2; each gives absolute convergence, so the example's carried interval [−1,5] is consistent. The prior example arithmetic and missing assembly requirement are resolved. The revised (c) asks whether convergence occurs and does not state the endpoint outcome demanded in (b).

## q04/c — REVISE: divergent carried endpoint

SHA-256: `5283377ffaa48a9c18f2f5ec4206af2756af9a94193b90a377bc23d4370f08a5`

For the actual left endpoint −2, the substituted series is Σ(−1)^n/n, converges by the alternating series test, and sums to −ln 2. The finite geometric remainder bound in the solution, 1/(N+2), and the rubric's weaker 1/(N+1) bound are valid. c1 explicitly disallows credit for an incorrect endpoint; c2 and c3 provide follow-through for the convergent carried endpoint −1, where the terms are (−3/4)^n/n and the exact sum is −ln(7/4). The c3 example now supplies the applicable logarithmic identity and correct center-to-endpoint distance, resolving the earlier concerns. The decimal `value` is an approximation; the answer text, prompt, and rubric require the exact value.

Material scoring issue: c2 only awards a justification of **convergence**, although the revised prompt asks whether the series converges and c2 expressly carries an incorrect endpoint. For example, if a student consistently carries radius 5 from (b), the left endpoint is −3 and the terms are (−5/4)^n/n; these do not tend to zero, so a justified divergence conclusion is correct for the carried series but cannot earn c2 as written. The conditional sum request also means no sum exists for that carried result. Specify how to award c2 for a correctly justified divergence under follow-through and how c3 is handled in that case. This concerns scoring a legitimate carried response, not the correct endpoint's mathematics.

Optional design preference: the conditional request for a sum may suggest that convergence is plausible, but it does not assert convergence or reveal the endpoint result; I do not flag it as a material answer clue.

Limits: targeted review only; no blind administration, empirical scoring, rendered-figure inspection, full-form rescreen, or independent hash recomputation. No external sources were consulted.
