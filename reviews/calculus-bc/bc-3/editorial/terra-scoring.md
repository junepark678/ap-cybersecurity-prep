# Targeted FRQ scoring review

Reviewer/model: gpt-6.1-terra (OpenAI). Date: 2026-12-22. Pinned commit: `6c1b3a7d`. Individual SHA-256 hashes below are supplied in `hashes-6c1b3a7d.yaml`; they were not independently recomputed.

Scope: keyed review of A01(c), B02(d), B04(b) and B04(c), with adjacent parts consulted for dependencies, against the specific concerns in `terra-frq.md` and the blueprint requirements visible in the supplied material (precision, follow-through, units, rubric and examples). No outside sources, empirical scoring, rendering, or independent full-blueprint audit. Earlier review concerned commit `47927240`; verdicts below apply only to the pinned versions.

## A01(c) — PASS

SHA-256: `edb239813dcc1f97fa28c7128da44fcc99b526253d430180fee2f398a12212aa`

The exact zeros are 1.1252 and 3, and the signs are +, −, +. c1 explicitly accepts 1.125 as a nearest-thousandth boundary, and c2 accepts that time for the first sign-change reversal; their earning examples demonstrate both. c3 correctly requires evidence for all signs and its test values are consistent. The previous three-place boundary concern is resolved. c2 requires c1, so this is acceptance of a properly rounded correct earlier answer, not general credit for an arbitrary incorrect zero.

## B02(d) — REVISE

SHA-256: `2ddbb425123139aacbb22f997afa09907f3e2614cc048d8ae77651fa5f7820e1`

The actual rate is −3/2 ft/s, so the top descends at 1.5 ft/s. d1 now credits a consistently interpreted positive carried rate; d2 credits the magnitude of a carried rate, with examples for both. The earlier sign and magnitude follow-through concern is substantially resolved. However, d2 accepts any length-per-time units while requiring the same numerical magnitude: a carried −2 ft/s must yield 2 ft/s or an equivalent converted speed, not 2 m/s; conversely a correct conversion changes the number. Specify equivalent units with conversion. d1 also leaves a carried zero rate unstated: a consistent interpretation is momentarily stationary, with speed zero, rather than rising or descending. The non-earning units example correctly rejects feet alone.

## B04(b) — REVISE

SHA-256: `6174a9bccbe0605f8857345cb5f1c615ad06aeddbd91dcb5c783331752ee2e7b`

The original series has radius 4 and interval [−2, 6): the left endpoint is alternating harmonic, the right harmonic. b2 now clearly follows a mistaken radius, and b3 explicitly accepts and correctly classifies carried endpoints in the original series; the previous conflicting dependency is resolved. The given earning example correctly tests the actual endpoints, but no rubric point explicitly requires reporting the resulting interval, despite the stem requesting it: a response giving a radius, open interval, and two justified endpoint tests but never assembling the interval meets all three earns clauses. Add an explicit interval conclusion consistent with the endpoint tests, with follow-through. An example for carried endpoints would make the intended scoring more concrete: radius 3 gives endpoints −1 and 5, both convergent in the original series, hence [−1, 5] under that carried interval.

## B04(c) — REVISE

SHA-256: `49ca8819cad29a92dd6bc2008721aa56cad9283c5328a0673973d23729a69634`

At the actual left endpoint −2 the series is Σ(−1)^n/n, converges by the alternating series test, and sums to −ln 2. The solution and c3 earning example justify the geometric integration at the endpoint using a finite remainder tending to zero; the stated 1/(N+1) bound is loose but valid (the displayed indexing gives the sharper 1/(N+2)). This resolves the endpoint justification concern. c2 now follows c1 and can credit a valid argument for a consistently carried expression, while c3 no longer requires c2 and permits a consistent carried logarithmic value. However, c1 still requires substitution of −2, so a correct substitution of a wrong left endpoint carried from (b) cannot earn c1; explicitly state whether that loss is intended. More materially, c2 and c3 lack carried-error examples, so the limits of follow-through remain ambiguous: for a carried endpoint −1 the terms are (−3/4)^n/n, converge absolutely, and sum to −ln(7/4); these should earn c2 and c3 under their present wording, while c1 is lost. Add that example and clarify that c3's value must be justified for the substituted convergent series.
