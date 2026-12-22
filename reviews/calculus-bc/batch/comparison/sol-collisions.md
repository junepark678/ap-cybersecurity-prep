# #405 · Calculus BC bank collision review

Sol (GPT-6.2, `gpt-sol`) · Offline keyed technical review of `bc-2027-r1` at `740f86ab2f8ce27caf57745dfa9eb0017840b4ea`. The evidence here is editorial and supplies zero blind solves, scoring approvals, or independent approvals of my own work.

## Coverage and disposition

The source contains 240 questions, comprising 210 MCQs and 30 FRQs with 112 scored parts. I reproduced both lexical reports byte for byte. They show zero failures, zero waivers, and zero pairs at or above 0.50. I checked all 51 same-form phrase rows against the item text, grouped by directional parent-question pair. They reduce to 29 pairs. Forms 1–5 contribute 18, 0, 5, 3, and 25 rows. The 43 key rows match split decimals, intervals, coordinates, or adjacent digits. The eight explanation rows match series notation or generic derivative tests. None of those 51 rows establishes a direct clue. For example, `bc-5-mcq-a-q26` gives a distance of 2.5, whereas `bc-5-frq-b-q01/c` prints the interval [2,5]. The series hit on `bc-1-mcq-a-q24` is in distractor D. Its separate task overlap is below.

| Form added | Numeric-hit rows | Within that form | Between forms |
| --- | ---: | ---: | ---: |
| BC-1 | 1,891 | 1,891 | 0 |
| BC-2 | 4,539 | 1,304 | 3,235 |
| BC-3 | 7,240 | 1,312 | 5,928 |
| BC-4 | 9,460 | 1,197 | 8,263 |
| BC-5 | 13,543 | 1,562 | 11,981 |
| Total | 36,673 | 7,266 | 29,407 |

Python reproduced every TSV row. The 36,673 distinct directed hits come from 103,362 possible ordered unit pairs. Removing 182 within-question FRQ hits and collapsing repeated shared-stem hits leaves 20,481 directed question pairs. In 35,918 raw rows every matched value is an integer from 0 to 10. For closer review I grouped the remaining values by frequency and role. I prioritised fractions or values ≥10 present in at most two prompt units, plus complete answer-token matches containing such a value present in at most five prompt units. The union gives 42 rows across 29 directional question pairs. The rarer hits include 96 as an error bound and as a pigment mass, 32 as an average and as a velocity-formula coefficient, and 7/8 as a computed parametric derivative and as an intermediate partial sum. These supply no result in the other task.

A separate signed rational grouping of 194 plain scalar keys or FRQ value fields yielded 21 repeated values, covering 31 within-form and 102 cross-form pairs. I also grouped all 322 units by 74 strands (639 same-strand unit pairs in separate questions), then read neighbouring tasks by mathematical operation, formula, and setting. All 30 FRQ archetype labels and all 35 recorded scenario labels are distinct. None of the 29 structured tables repeats an identical row payload. Actual letter keys match the plan, with 10–11 of each letter per form, runs of at most two, and pairwise distances of 29–36 out of 42.

## Findings to resolve

Resolve the BC-5 continuity cue and record dispositions for the structural repeats before closing the bank screen.

- **BC-5 same-form clue.** `bc-5-mcq-a-q09` prints continuity data with both limits and the function value equal to 5 at 𝑥 = 2. That is precisely the limit and function value for `bc-5-frq-b-q01/a`. It gives the student one requested result and the number to put on the right of 2𝑘 − 1 = 5. Change the join and matched value in one item. Also separate the numerator families in `bc-5-mcq-a-q03` and `bc-5-mcq-a-q05`. A03 foregrounds the same ln(1 + 2𝑥) and two zeros at the origin that A05 asks the student to classify. A05 still requires the L’Hôpital applicability condition.
- **Harmonic-series template across forms.** `bc-1-mcq-a-q18`, `bc-3-frq-b-q04/b`, and `bc-4-frq-b-q04/b` reduce by affine substitution, reflection, or an overall sign to ∑ zⁿ/n. Their endpoint tests transfer directly, with harmonic divergence at z = 1 and alternating harmonic convergence at z = −1. The first two even share the included 𝑥 = −2 endpoint. `bc-2-mcq-a-q22` repeats the radius step only. The logarithm identity from Form 4 also supplies the exact-sum route in `bc-3-frq-b-q04/c`, whose convergence justification repeats the left-endpoint argument from (b). Change the coefficient family and endpoint behaviour on a full-interval task, and make the exact-sum part assess fresh work.
- **Reusable Taylor expansions.** `bc-2-frq-b-q04/a` produces the exact cubic needed by `bc-5-mcq-b-q01`. `bc-3-mcq-a-q15` gives the same polynomial under the substitution 𝑥 ↦ 2𝑥. Assign a different base expansion to the Form 5 integral. Separately, `bc-1-frq-b-q04/a` expands arctan(3𝑥)/3. Rescaling gives the full input series for `bc-5-frq-b-q04/a`, leaving one integration. Form 5’s endpoint parts add distinct work. Change the base expansion in one part (a). `bc-1-mcq-a-q24` also rehearses integrating an even-power series with the same divisor 2n + 1 on the same form, although its exponential coefficients differ.
- **Constant changes alone.** `bc-2-frq-b-q03/c` and `bc-3-frq-b-q03/c` ask for the same logarithmic divergence proof after translating the variable and moving the finite lower limit. Replace one with a genuinely different improper-integral argument. `bc-1-mcq-b-q02`, `bc-3-frq-b-q01/c`, and `bc-5-mcq-b-q07` all turn a four-entry rate table into a liquid volume by summing three trapezoids. Change one target to a comparison or reconstruction that requires more than resumming the table. On BC-5, `bc-5-mcq-b-q11` uses left endpoints and `bc-5-frq-a-q01/a` compares left and right sums, so their shared 14 and accumulation context carry no answer.

I would adjudicate two further clusters for bank variety. `bc-2-frq-b-q04/b`, `bc-4-frq-b-q04/c`, and `bc-5-mcq-a-q23` all reuse the cubic remainder factor 1/384 at distance 1/2 from the centre, with different fourth-derivative bounds. Change degree and evaluation distance if retaining all three. `bc-1-mcq-a-q23` and `bc-3-frq-b-q02/a` reuse the 9–12–15 triangle and −1.5 ft/s in distinct roles. The ladder’s vertical rate is the dolly problem’s given cable rate. Neither computes the other result. Change the ladder geometry if retaining both.

In BC-1, the repeated key 3 in `bc-1-mcq-a-q05` and `bc-1-frq-b-q01/b` comes from opposite derivative sign changes on different graphs. The two BC-3 cart settings, `bc-3-frq-a-q01` and `bc-3-mcq-b-q08`, use different motion models and ask for different quantities.

## Independence and limits

I wrote or substantively edited material on BC-2 through BC-5, including BC-2 written B04, BC-3 A15 and written B01–03, BC-4 written B04, and BC-5 written A01, B01 and B04. I also reviewed the BC-5 A05 replacement with the key. Assign independent disposition to the continuity pair, the harmonic and Taylor pairs involving my work, and the improper-integral, trapezoid, remainder, and triangle pairs involving my edits. Source authorship history matters where the ledger credits the original author. For any remedy, preserve the frozen slot requirements and recheck the affected content and screens.

The number search takes absolute values, retains fraction components, repeats shared FRQ text and omits options as numeric destinations. It cannot infer units, mathematical roles, equivalence, or geometry from unlabeled paths. The keyed source review focused on actionable leads. It provides neither exhaustive semantic pairwise coverage nor evidence from print or student sittings.
