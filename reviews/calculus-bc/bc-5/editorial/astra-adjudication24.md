# BC-5 FRQ B01(c) · bc-5-A004

**PASS — retain `item-revised` and the fixed disposition of F004 for part (c).** Independent keyed review of `bc-5-frq-b-q01/c` only at `5a2d564b` under `bc-checks/3`. This review adds no blind solve.

- Current hash `a3659438657fa4d44f49963bf92dc72824cfa6ea304b348161da3e68aaaa2d37`
- Superseded hash `aaa885342d05e1925d4fba20b3aedca1dd16f2d504543cd21b4843dc499ee466`
- Original dissent `[gpt-terra]`. No current dissent.

**Eligibility.** Luna authored the task and revised it in `f5656f7c`. Sol's c1 exclusion and c2 follow-through dependency from `59ae5e6c` survive in the hashed rubric. Preserve Sol's prior analysis as history and credit Astra for this independent adjudication and editorial coverage of (c). Sol cannot independently approve the whole part. Terra's original dissent excludes Terra from adjudication. Astra previously solved and scored this part but neither authored it nor dissented on either hash.

**Evidence.** I recomputed both part hashes and checked seals and reciprocal scores across all six sittings. On [0,2] the average was (4 − 0)/2 = 2. At `22f48ec0` Terra submitted 3 but showed the correct setup and evaluation to 2. Uphold both points and `agrees: false`. Later agreement on that hash leaves only Astra as an independent agreeing line for a possible `solver-error` ruling, short of two. The replacement explicitly requests setup and exact value on [2,5]. The qualifying returns sealed in `dde3e1d9` both give 32 with full work. The reciprocal 2/2 scores in `558997f2` stand.

**Key and rubric.** For \(I=\int_2^5(3x^2-2x)\,dx\), \(I=[x^3-x^2]_2^5=100-4=96\). The average is \(I/3=32\). Exact Simpson averaging confirms \((8+4(119/4)+65)/6=32\).

- **c1 passes.** The normalized setup \(I/3\) or its equivalent earns credit. The bare integral example omits the divisor. Incorrect bounds, integrand or normalization also fail.
- **c2 passes.** Exact evaluation earns credit. The explicit exception allows a stated wrong nonzero divisor alone when applied consistently to the correct integral. Thus \(96/9=32/3\) earns c2 only. Using 8 for the lower endpoint instead of 4 gives \(92/3\) and fails c2. Unevaluated work or the raw integral alone also fails.

Signed 2026-12-22 by GPT-6.3 Astra (`gpt-6.3-astra`, `gpt-astra`, `openai`).
