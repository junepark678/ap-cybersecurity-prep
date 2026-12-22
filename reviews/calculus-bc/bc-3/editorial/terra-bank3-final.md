# BC-3 bank revision: offline keyed editorial recheck

Reviewer line: Terra, GPT-6.1-terra. Target 34b324f1327c7488e9cbd090a3d4d8e90de3b2d8; baseline 740f86ab and intermediate 236e3aef. This is a keyed review with prior exposure to solutions, keys, rubrics, scores and collision reports, not a blind solve, new student sitting, independent scoring approval, or independent reapproval of Terra's earlier work. The part digests below are transcribed from supplied diff3/diff3a and identify part payloads; I did not independently reproduce their hashing process. Frozen slot fit is checked against the committed BC-3 blueprint and item metadata, not a print or timing trial. No exhaustive bank screening was rerun; another eligible reviewer must supply any required independent approval.

## bc-3-frq-b-q03/c — PASS

Current digest: 8445ab57554f54f5ce6e39faf06c81e0acdd39da1a654283fc842152b202342b
Baseline digest: c15e576796e4675b092249f7afc7bc1177afd171f2d26febdb0db1aec5aec6e6

Disposition: item-revised. Intermediate digest equals current. At the finite singular endpoint, ∫ₐ¹ x^(−3/2) dx = 2/√a − 2 → +∞ as a → 0+. The alternative lower comparison x^(−3/2) ≥ 1/x > 0 on (0,1], and the finite-endpoint p-test with p=3/2, also establish divergence. The setup, evaluation/comparison, and supported conclusion each match the three rubric points; the examples and dependencies are consistent, including rejection of a larger divergent comparison function. The improper-integral strand, statement/editorial response, noncalculator class, three skill/kind points and 270-second allocation match the frozen slot; a paper fit and actual timing were not tested. The baseline BC-2 B03/c and old BC-3/c were translated logarithmic tail proofs; this replacement changes both endpoint and dominant power. General comparison with 1/x still transfers as a standard method, not the same translated calculation.

## bc-3-frq-b-q04/a — PASS

Current digest: 57253dd5bdc7fcb174af2dceed3adf3dada4f84f785220658b5459e79a151e8b
Baseline digest: 6007f0b5f6195b1aa59079710d48aba50a83e24bed3710c6199b2b76c9b6b197
Intermediate digest: f49c869fd65ea11a48962105ceda09215d48bb311c80e1e943ba09b1183f7fae

Disposition: item-revised. Termwise differentiation gives Σ from n=1 to ∞ of n(2n+1)(x−1)^(n−1)/3ⁿ for |x−1|<3; consistent reindexing is equivalent. The a1 power rule and a2 coefficient/exponent criteria overlap, but their stated examples are correct. The earlier a3 objection is resolved: the non-earning example now has the correct term but no series notation, and its reason identifies that defect; a3 also allows consistent coefficient/exponent follow-through. Its earning example is valid. The series-operations strand, expression/structural check, noncalculator class, three skill/kind points and 270-second allocation match the frozen blueprint. The old coefficient cancellation producing a geometric derivative from a harmonic-family series no longer applies.

## bc-3-frq-b-q04/b — PASS

Current digest: b30d41c3eaa411137e3493c99c1c77e331cc3e83fa2053e56c918d46c1bfdfb2
Baseline digest: 80b29dd58d393e2aa89ceabfe8405487752e24230f5c9414eb94e1729b961ae5
Intermediate digest: aa04d5921da4a61a00ec800ba42e5d504622bed1652829dc3097724e1abe0f2b

Disposition: item-revised. The ratio/root limit is |x−1|/3, giving R=3 and interior (−2,4). At −2 terms are (2n+1)(−1)ⁿ; at 4 they are 2n+1. Neither tends to zero, so the interval is (−2,4). The b1 and b2 examples match their radius and open-interval criteria; b3's examples properly distinguish two justified endpoint tests from an untested endpoint. The intermediate objection is resolved: b3 now expressly permits justified convergence at consistently carried endpoints. For example, an erroneous R=1 leads to 0 and 2, where ratio 1/3 proves both series converge; the consistently assembled carried interval [0,2] can earn b3, although it is not the true convergence interval. The interval/exact, noncalculator, skill/kind, point-count and time metadata match the frozen slot. Both Sol and Terra identified the former shared harmonic/alternating endpoint template with BC-1 A18 and BC-4 B04/b; this replacement removes that transfer for BC-3, although BC-1 and BC-4 retain their mutual overlap and −2 remains an endpoint with changed behavior here. BC-2 A22 remains radius-only and shares ordinary technique, not the numerical interval.

## bc-3-frq-b-q04/c — REVISE

Current digest: e9cf776cb50efa2b70bce1908765aed4c4bab121ff8a3f6da6b8c8ffb955ae7a
Baseline digest: f1d1d9d11ba0de443cea3e83eaf5b9983ca4a5a33318017784a9d8716fd0f3ed

Disposition: item-revised. Intermediate digest equals current. At x=2, set r=1/3: Σ(2n+1)rⁿ = 2r/(1−r)² + r/(1−r) = 2(3/4)+1/2 = 2. The series converges absolutely. The c1 substitution and c3 geometric calculation examples and dependencies are sound; c2's examples correctly accept the geometric argument and reject a bare term limit. However, c2's earning language lists only the interior condition from (b) or a geometric-series convergence argument. A direct ratio test on (2n+1)/3ⁿ has limit 1/3 and is a valid independent convergence justification, but is not clearly accepted by that list. The prompt asks for justification without naming a required convergence method. Broaden c2 to accept any valid convergence argument, including this ratio test; retain the separate geometric manipulation required by c3. This is a further issue missed in my intermediate PASS. The geometric strand, exact-number check, noncalculator class, skill/kind points and 270-second allocation match the frozen slot. The prior repeated left-endpoint convergence and BC-4 logarithmic-sum route are removed: (b) can provide interior convergence, while (c) requires a new geometric evaluation.

## Other collision dispositions and preserved dissent

Sol recommended changing one of the BC-1 B02 / BC-3 B01/c / BC-5 B07 three-trapezoid tasks; Terra recommended keeping this recurring curricular operation, with optional variety. I retain that disagreement: differing tables and results prevent a direct numerical answer leak, but the same three-trapezoid operation transfers. Sol also recommended changing the BC-1 A23 / BC-3 B02/a triangle geometry; Terra considered it optional because the shared 9–12–15 geometry and −1.5 play different roles and do not supply the dolly's two-constraint answer. Neither judgment should be represented as consensus.

The BC-2 B04/a / BC-3 A15 / BC-5 B01 exponential-cubic transfer and BC-1 / BC-5 arctangent derivation transfer remain bank-level matters: Sol recommended changes, whereas Terra regarded the latter as ordinary reusable method unless greater variety is required. This BC-3 recheck does not certify a BC-5 remedy. The remainder-factor cluster likewise retains Sol's recommended variety edit and Terra's keep/optional-variety position. The BC-3 motion items have different models and tasks. Historical BC-3 B06 F001 was withdrawn under the plotted interval: both local and absolute readings select D, with tied absolute extrema; an unstated extension beyond the graph cannot establish global extrema. Historical F002's withdrawal for the then-distinct exact sum and the later recommendation to remove a repeated convergence step address different scopes.
