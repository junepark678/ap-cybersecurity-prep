# BC-3 bank revision: offline keyed editorial review

Reviewer line: Terra (GPT-6.1-terra), keyed editorial recheck for #405, target commit 880573f3; baseline 740f86ab. The working tree's BC-3 items and reviews match the target commit; HEAD is later. The supplied diff3 lists old digest first, current second; each section below reverses that order. Digests identify supplied part-level hashes, not file SHA-256 values independently reproduced here.

Prior exposure: Terra's BC-3 solves, keyed reviews, scoring, and the comparative terra-collisions review are in the supplied record; Sol reports editing BC-3 B01–B03. This sitting has seen the keys, solutions, rubrics, and prior reviews. It is not a fresh, blind or independent solve, scoring approval, or independent reapproval of Terra's prior work. It covers the targeted changes and stated comparisons only; no exhaustive bank search, print review, or new student sitting is claimed.

## bc-3-frq-b-q03/c — PASS

Current digest: 8445ab57554f54f5ce6e39faf06c81e0acdd39da1a654283fc842152b202342b
Old digest: c15e576796e4675b092249f7afc7bc1177afd171f2d26febdb0db1aec5aec6e6

Disposition: item-revised. The singularity is at the finite lower endpoint: ∫ₐ¹x^(−3/2)dx=2/√a−2→∞ as a→0+. Alternatively x^(−3/2)≥1/x>0 for 0<x≤1, so a divergent lower comparison works; the finite-endpoint p-test with p=3/2 also works. The answer and all three methods are sound. The 3-point rubric distinguishes a valid setup (c1), evaluation or valid comparison/p-test (c2), and a stated supported conclusion (c3); its dependencies and all earning/non-earning examples fit those criteria. The named improper-integral strand and procedure/justification skill groups fit. The earlier BC-2 B03/c logarithmic tail proof no longer directly transfers as the same translated proof; the old endpoint and integrand were replaced, though comparison with 1/x remains an accepted general method.

## bc-3-frq-b-q04/a — REVISE

Current digest: f49c869fd65ea11a48962105ceda09215d48bb311c80e1e943ba09b1183f7fae
Old digest: 6007f0b5f6195b1aa59079710d48aba50a83e24bed3710c6199b2b76c9b6b197

Differentiation gives Σ[n(2n+1)(x−1)^(n−1)/3ⁿ], n≥1, valid for |x−1|<3; a reindexed series is equally valid. The series-operations strand and power-rule procedure/notation skills fit. The earning and non-earning examples for a1 and a2 correctly distinguish applying the power rule and retaining the original coefficient, though those two points overlap substantially. The a3 earning example is valid, but its non-earning example lacks both the n factor and the summation sign, while its stated reason only cites the omitted factor. This conflicts with a3's stated notation criterion and follow-through from a2: a consistently written derivative series with an incorrect coefficient is explicitly creditable. Revise the a3 example/reason to identify the missing series notation, or otherwise make the criterion, dependency and example agree. The mathematical replacement itself breaks the old harmonic-series derivative connection.

## bc-3-frq-b-q04/b — REVISE

Current digest: aa04d5921da4a61a00ec800ba42e5d504622bed1652829dc3097724e1abe0f2b
Old digest: 80b29dd58d393e2aa89ceabfe8405487752e24230f5c9414eb94e1729b961ae5

Ratio/root limit is |x−1|/3, so R=3 and the interior is (−2,4). At −2 the terms (2n+1)(−1)ⁿ fail to approach zero; at 4, 2n+1 also fails. Both diverge, so the keyed open interval is correct. The interval strand and radius/justification skills fit. b1 and b2 criteria and examples are sound; b3's correct-work and untested-endpoint examples are sound. However, b3 simultaneously requires testing by showing terms fail to approach zero and promises acceptance of consistently carried endpoint choices. A student carrying an erroneous radius R=1 could correctly test x=0 and x=2 and show both series converge by ratio test; the first requirement bars the promised follow-through. Revise b3 to accept correct classifications and justification for consistently carried endpoints, including convergence by an appropriate test, while retaining the correct interval for error-free work. The original harmonic/alternating endpoint pattern shared with BC-1 A18 and BC-4 B04/b is removed; one former endpoint value, −2, remains but its behavior differs.

## bc-3-frq-b-q04/c — PASS

Current digest: e9cf776cb50efa2b70bce1908765aed4c4bab121ff8a3f6da6b8c8ffb955ae7a
Old digest: f1d1d9d11ba0de443cea3e83eaf5b9983ca4a5a33318017784a9d8716fd0f3ed

Disposition: item-revised. At x=2, r=1/3 and Σ(2n+1)rⁿ=2r/(1−r)²+r/(1−r)=2(3/4)+1/2=2. Absolute convergence follows from the interior ratio or the convergent geometric and differentiated geometric series. The geometric-series strand, substitution, convergence and exact manipulation fit the stated skills. c1 identifies original-series substitution, c2 accepts a valid interior or geometric argument, and c3 requires an actual geometric evaluation and 2; their examples and dependencies support those distinct criteria. Part (b) may supply an interior convergence fact but (c) now asks for new geometric summation; the former repeated left-endpoint justification and BC-4 logarithm-sum transfer are gone. The sum is not a simple geometric series until it is decomposed, as the requested manipulation correctly acknowledges.

## Unchanged MCQ B06 and earlier disagreement

The historical F001 in reviews/calculus-bc/bc-3/revision.md was withdrawn: it correctly recorded that D is true under both local and absolute readings on the displayed interval, with endpoint ties. This new keyed sitting agrees with that disposition for the plotted function, while identifying the wording as potentially clearer if “local” is stated. Figure spec and SVG show f(x)=x²−1 on [−2,2], so F(x)=x³/3−x; F(−2)=F(1)=−2/3 and F(−1)=F(2)=2/3. Thus −1 is an absolute maximum and 1 an absolute minimum, each non-unique, on that interval, as well as the strict local extrema. F decreases on (−1,1). A and B reverse the monotonicity, C mislabels the second zero; D is the sole correct option. The prompt itself shows a graph rather than an explicit formula or a stated domain, so the absolute conclusion is conditional on the plotted function and displayed interval; sign changes alone guarantee only local extrema, and an unspecified extension outside the displayed interval need not preserve global extrema. This qualification does not overturn the keyed local reading or the historical finding. The historical Terra and Astra submissions both chose D; they are not new sitting evidence.

Historical F002 was also withdrawn for the then-current item: its old part (c) had a distinct exact sum despite a repeated endpoint test. The later bank-collision review nevertheless recommended changing that repeated step for variety. These are compatible scopes rather than a finding of an earlier incorrect key: the current item was revised, and the exact repeated endpoint calculation is gone.

## Remaining targeted transfers

- BC-3 B01/c versus BC-1 B02 and BC-5 B07: same three-trapezoid rate-table operation, different data and results; keep as recurring curricular practice, with optional variety edit. This retains Terra's earlier judgment against Sol's suggested change; no direct answer leak established.
- BC-3 B02/a versus BC-1 A23: 9–12–15 geometry and −1.5 occur in different roles; BC-3's two-constraint result is not supplied by the ladder problem. Keep, optional geometry variety.
- BC-3 A15 versus BC-2 B04/a and BC-5 B01: related exponential cubic transfers under scaling; BC-3 A15 is unchanged here. Follow the BC-5 replacement's own review before deciding whether that bank-level issue is resolved; no unsupported clearance of another form.
- BC-2 A22 remains a radius-only task; the revised BC-3 B04/b now has different coefficients and endpoint behavior. Standard radius technique transfers, not the numeric interval. The BC-1/BC-4 harmonic overlap with each other remains outside this BC-3 edit.
- BC-3 A01 versus B08 remains common motion context with distinct models and targets, not a direct answer cue. BC-2/BC-4/BC-5 remainder-factor, BC-1/BC-5 arctan, and BC-5 continuity and logarithm clusters are outside these four parts; this review does not certify their present dispositions.

These targeted judgments are conditioned on exposure to other forms and on the supplied baseline collision reports. The prior Terra line already reviewed or scored these forms, so a separate eligible reviewer must decide any required independent approval. No numerical or lexical screening was rerun.
