# SAT form 1 duplicate and clue review

GPT-6.3 Astra reviewed the combined 147 questions on 2026-12-21 for #369.
The item sources are those at `50b252fd`. Run `uv run apcy dupes items/sat`
from the repository root at this revision. The report lists zero failing,
waived or reported pairs. The 32 text matches in `build/leaks.md` have
SHA-256 `8a0fbc2f9173c45f9fe39635416b73f604c9d86970a25308fd1eeb29ee229d68`.

| Source of possible clue | Matches | Disposition |
| --- | ---: | --- |
| Reading and Writing transitions in r2-lower q23–24 and r2-upper q22–24 | 14 | Common connective words occur in unrelated passages or options. They supply no logical link between the sentences in the target question. |
| m1 q13 | 4 | Two adjacent digits also occur in diagram descriptions and exponential expressions. The occurrences give no evidence that an ordered pair satisfies both inequalities. |
| m1 q14 | 1 | Tokenization equates a decimal with the coordinates of a point in m2-lower q06. The point describes a walking route and supplies no summary statistic. |
| m2-lower q08 | 1 | The graph-reading phrase occurs in m2-upper q01. These alternatives never appear together. |
| m2-lower q15 | 11 | Removing signs and relation symbols leaves the variable and a single digit. Quadratic graphs and rational expressions elsewhere do not resolve the direction or bound of the inequality. |
| m2-upper q10 | 1 | Removing mathematical punctuation conflates a monomial containing an exponent with a linear sum in m1 q18. The latter does not resolve the exponent calculation. |

All 32 matches are cleared for this revision. No duplicate waiver was used.
The independent blind solves, timings and route proofs are tracked in #370.
