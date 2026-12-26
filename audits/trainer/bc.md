# Comparison audit of the Trainer, program `bc` (#558)

A read-only comparison of the AP Calculus BC practice material with (1) the published course and exam description and the published free-response questions, and (2) our own five BC mock exams. Nothing was fixed and no replacement wording is suggested. Reference questions are named by page and number only and are never quoted.

**Result.** 20 findings: 1 `pattern` (two of our questions, one reference question), 19 `mock spoiler`, 0 `near-copy`. Of the 19 spoilers, 10 are strong, 6 moderate and 3 weak. 13 findings include hand-written material, and 7 are only in template variants.

## 1. What was audited

Commit `c96878dc3c298c4d7594a329d25be78f9b3fa260` (branch `te-train-12`).

| Material | In the bank | Measured | Read |
| --- | ---: | ---: | ---: |
| hand-written questions (`authored`) | 1,159 | 1,159 | 1,159 |
| worked examples of the 74 sheets, with those under `more` | 388 | 388 | 388 |
| key ideas (194) and mistake notes (271) of the sheets (`sheet-text`) | 465 | 465 | 465 |
| template variants: sample, five of each of 367 template levels | 14,044 | 1,835 | 1,394 |
| template variants added because of a finding | | 30 | 30 |
| **Rows in the CSV** | | **3,877** | **3,436** |

Sampling rule: the five variants of a template level (`id.rsplit('-', 1)[0]`) with the lowest SHA-256 of their id. The 30 added variants are the last 30 lines of the CSV. They were found by the search of all 14,044 variants (section 3) and are not part of the sample.

Mock side: `items/calculus-bc/bc-1` to `bc-5`, 322 units (210 multiple-choice questions, 112 free-response parts).

`git status --short` and `git diff --stat c96878dc3` were empty before the work. After it, only the two files under `audits/trainer/` differ.

## 2. References

Fetched on 2026-12-26 with plain `curl -L` from `https://apcentral.collegeboard.org/media/pdf/`, kept in `<scratch>/ref/`.

| File | SHA-256 | Used for |
| --- | --- | --- |
| `ap-calculus-ab-and-bc-course-and-exam-description.pdf` (`<course-description.pdf>`) | `fd571cdc252c24d33a75ed556ee20d9261ef1ad3dbb718d0caf78acecc8253ca` | 22 multiple-choice and 4 free-response samples, printed pp. 203–215 (PDF page = printed page + 5) |
| `ap24-frq-calculus-bc.pdf` | `9ddd4d069db41e83a69ae1ad9095a7ce94dd7c9366645ff289a6dce671172f76` | 6 BC questions |
| `ap25-frq-calculus-bc.pdf` | `fe679745bd851cfbca60f160af87ba1438e21ddb24c61dd00b6209720d9148fd` | 6 BC questions |
| `ap26-frq-calculus-bc.pdf` | `7bb68c544a8f6e636d287d452616560b9b0f73e694c497f27c5b414a6204adc0` | 6 BC questions |
| `ap24-frq-calculus-ab.pdf` | `070c3a4cd277d6aa74c5cb1b0dd5ae631458d71ac7cf5f7dfe2460814aaf08bd` | 3 AB-only questions, extra |
| `ap25-frq-calculus-ab.pdf` | `5d1d881d7c3f4a66965276c8a5e169104718daaeba0faf60fcf698a5ff527725` | 3 AB-only questions, extra |
| `ap26-frq-calculus-ab.pdf` | `385d4eaf3a2eb5ee29e05f0cffbae6950009440a6e4a03cea03182f2d0b5ca3f` | 3 AB-only questions, extra |

Counted by part, these give 142 reference units. The names in the CSV are `CED-Q1` to `CED-Q22`, `CED-F1A` and so on (sample free response), and `BC24-Q1a` and so on (year, question, part).

**Could not be fetched:** the free-response questions of 2022 (the link leads to the general page of past questions) and of 2023 (the link leads to AP Classroom, which needs a login), BC and AB. The public page of past questions lists only 2024 to 2026. No other copy was looked for.

## 3. Method

**Measures.** Every row against every reference unit and every mock unit:

| Name | Meaning | Read if at least |
| --- | --- | ---: |
| run | longest common word run, a formula counted as one word | 7 |
| run, blanked | the same, with numbers, names and formulas blanked | 9 |
| cosine | TF-IDF cosine over the content words of stem and options | 0.45 |
| cosine, blanked | the same, prose only | 0.60 |
| 3-shingles | Jaccard overlap | 0.12 |
| 3-shingles, blanked | the same, prose only | 0.15 |
| formula shape | weighted Jaccard of formulas with numbers and letters blanked | 0.60 |
| formula, numbers kept | the same with only the letters blanked | 0.25 |
| number set | weighted Jaccard of the numbers other than 0, 1, 2 | 0.50 |
| figure points | shared coordinates in the figure descriptions | 0.40 |

The last four also need a minimum weight, so that `f(x)` or a lone number does not count (8, 12, 9, and two points). The CSV gives the nearest unit by a combined order, with its plain run and cosine. A separate pass measured the longest shared run with the whole text of the fetched question documents.

**Over a threshold:** 2,087 rows (983 on the reference side in 2,450 pairs, 1,846 on the mock side in 4,833 pairs). 1,760 sampled rows are below every threshold on both sides.

**Exact search of the whole bank.** Thresholds on words miss a short question with the same formula. So all 14,044 variants, all hand-written questions and all sheet rows (16,056 in total) were also searched, in several normal forms, for:

- formulas of a mock or reference question, with `\frac`, slashes, brackets and letter names removed
- the same with sine and cosine merged and signs dropped
- shared short formulas together with an equal answer, or with half or double the answer

Every hit list was read.

**Read.**

- Every hand-written question and worked example, listed under all mock questions of its skill, with its nearest mock and reference unit and those over a threshold (at most four mocks and three references). This covers the ten nearest pairs of every skill, and the three nearest of the five skills with fewer than ten rows over a threshold.
- Every sheet text, skill by skill, and each one over a threshold beside its pairs.
- The first sampled variant of all 367 template levels, and every other sampled variant over a threshold.
- 60 random rows below every threshold (seed 558). No match was found there, so the thresholds were not lowered.

The reading lists name about 13,100 pairs: about 9,500 with a mock unit and about 3,600 with a reference unit. The 441 sampled variants not read are below every threshold, and the exact search covered them.

## 4. Classes

| Class | authored | worked example | sheet text | variant | All |
| --- | ---: | ---: | ---: | ---: | ---: |
| none | 415 | 116 | 378 | 91 | 1,000 |
| theme only | 734 | 266 | 87 | 1,300 | 2,387 |
| pattern | 0 | 1 | 0 | 1 | 2 |
| near-copy | 0 | 0 | 0 | 0 | 0 |
| mock spoiler | 10 | 5 | 0 | 32 | 47 |
| not read | 0 | 0 | 0 | 441 | 441 |

`pattern` and `mock spoiler` were given by reading. For the other rows read, reading found no match, and the split was then made by rule: `theme only` if a pair is over a threshold or the nearest mock question tests the same skill, otherwise `none`.

## 5. Closest matches by measure

| Measure | Reference: highest | Mocks: highest |
| --- | --- | --- |
| run | 10: `bc-u10-series-operations-s06` and `bc-u10-taylor-series-s04`, 2026 BC p. 9 question 6 | 14: `bc-u5-first-derivative-t1h-009`, `bc-1-frq-b-q01/b` |
| run, blanked | 12: `bc-u8-average-value-s04` and three others, 2025 BC question 3 | 17: `bc-u5-first-derivative-s01`, `bc-1-mcq-a-q05` |
| cosine | 0.84: `bc-u4-rectilinear-motion-t1e-038`, 2024 AB question 2 | 0.93: `bc-u2-product-quotient-t2e-028`, `bc-4-mcq-a-q03` |
| 3-shingles | 0.31: `bc-u7-slope-field-s03`, sample question 9, p. 206 | 0.48: `bc-u6-partial-fractions-t1e-031`, `bc-2-mcq-a-q21` |
| formula, numbers kept | 1.00: `bc-u6-riemann-s10`, sample free response 1B, p. 212 | 1.00: `bc-u5-mvt/sheet/worked-2`, `bc-5-frq-b-q01/b` (BC-03) |

Except for BC-03, all of these are `theme only`. The long runs are standard task or reason wording: "changes from positive to negative so f has a relative maximum", the instruction for a trapezoidal sum, the request for a general term. The runs of 9 against the reference are of the same kind (sample question 14, p. 208; 2026 BC p. 4).

The table shows why the findings below pass the gate `apcy trainer check`, which compares wording. At this commit it prints no near-duplicate, and its highest score against `calculus-bc` is 0.59 (its limits are 0.50 to 0.70 by kind of comparison). In most of the findings the wording differs and the mathematics is the same. 13 of the 50 finding pairs are below every threshold of section 3 too. They come from reading the hand-written rows and from the exact search.

## 6. Findings

Paths: `trainer/content/bc/<skill>/items.yaml` or `sheet.yaml`, with the line of the question. A variant (`-t…`) has no line of its own: it is drawn from `tools/apcy/trainer/templates/bc/`, and the file is named. A mock is at `items/calculus-bc/<form>/<id>.yaml`. "Sampled" marks variants inside the sample.

### Reference

**BC-01 · pattern.** Source: `<course-description.pdf>`, printed p. 211 (PDF page 216), sample question 21.

- `bc-u9-polar-area/sheet/worked-1` (`sheet.yaml`:14). Formula shape 1.00, 3-shingles 0.13, cosine 0.42, run 2. It uses the same polar curve as the source, up to a reflection, and asks for the area of the same part of it, so the value is the same.
- `bc-u9-polar-area-t2h-012` (`u9_polar_area.py`). Formula 1.00, cosine 0.32, run 6. It uses the same polar curve but asks for another region. The value the source asks for is among its options and in its explanation.

No wording is shared beyond the name of the task, and the area of such a region is a standard exercise. What repeats is the choice of coefficients together with the region.

### Mock spoilers, strong

The answer or the whole decisive step is given.

**BC-02** · `bc-2-frq-b-q01/a` (line 24): area of the region enclosed by y = x² and y = 4, answer 32/3.
- `bc-u8-area-t1e-024` (`u8_area.py`): the same question with the same answer. Formula shape 1.00, numbers 1.00, cosine 0.33.
- `bc-u8-area-t1e-001`: the right half of the region, answer 16/3.
- `bc-u8-area-s04` (`items.yaml`:137): the same region with x and y exchanged. The key is the integral of 4 − y² from −2 to 2. Cosine 0.37, below every threshold.

**BC-03** · `bc-5-frq-b-q01/b` (line 61): is g differentiable at 1, where g is x² for x ≤ 1 and 2x − 1 for x > 1.
- `bc-u5-mvt/sheet/worked-2` (`sheet.yaml`:33): the same function under the name f. The solution states that the two values and the two slopes agree at 1, so f is continuous and differentiable there. That is the whole answer of the mock. Formula with numbers 1.00, cosine 0.12.

**BC-04** · `bc-3-mcq-a-q12`: which limit always equals f′(3).
- `bc-u2-definition-s06` (`items.yaml`:174): the same f, differentiable at 3. The mock's key, the quotient of f(3 + h) − f(3) over h, is an option marked "This is the definition". The mock's first distractor, with f(3 + h) − f(3 − h), is the practice key, explained as 2f′(3). Cosine 0.69, 3-shingles 0.31, numbers 1.00.

**BC-05** · `bc-2-frq-b-q03/a` and `/b` (lines 23 and 68): an antiderivative of (ln x)/x², then its improper integral from 1.
- `bc-u6-improper-s17` (`items.yaml`:548): the same integrand from e instead of 1. The explanation prints the antiderivative −(ln x + 1)/x and its limit 0. That answers part a and leaves one substitution for part b. Cosine 0.25, below every threshold.

**BC-06** · `bc-1-mcq-a-q10`: how the alternating series of n/(n² + 4) behaves.
- `bc-u10-alternating/sheet/worked-1` (`sheet.yaml`:12): the same series, apart from the sign of the first term. It gives the same argument: the sizes go to 0, and the derivative is negative for x > 2. The mock also asks about absolute convergence, which the example does not treat. Numbers 1.00, cosine 0.21, below every threshold.

**BC-07** · `bc-4-mcq-a-q06`: the series of 1/(n ln n) and the Integral Test; it diverges.
- `bc-u10-integral-p-s04` (`items.yaml`:111): the same series is one of five, and a feedback line says that it diverges. 3-shingles 0.13, cosine 0.20.
- `bc-u10-integral-p/sheet/worked-2` (`sheet.yaml`:23) and `/sheet/more-3` (`sheet.yaml`:106): the same series is a wrong choice for "which converges".
- `bc-u10-integral-p-t2m-025` (`u10_integral_p.py`): the same series is the key of "which diverges". Formula with numbers 1.00.
- `bc-u10-integral-p-t2m-022` (sampled): the same series is a wrong choice for "which converges". `-t2m-002`, `-004`, `-006`, `-013` and `-032` do so with a constant multiple of it.

**BC-08** · `bc-4-mcq-a-q28`: second derivative on x² + xy + y² = 7 at (1, 2), answer −42/125.
- `bc-u3-higher-order-t2h-028` (`u3_higher_order.py`): the same curve at the opposite point (−1, −2), with the same slope −4/5 and answer 42/125. Formula 0.70, numbers 0.83.
- `-t2h-002`, `-t2h-009` and `-t2h-029`: the same curve and task at (3, −2), (−3, 2) and (−2, 3), with other answers. Formula with numbers 1.00.

**BC-09** · `bc-2-frq-a-q02/a` (line 37): area inside r = 2 + cos θ and outside r = 2, upper half only.
- `bc-u9-polar-area-between-t1e-035` (`u9_polar_area_between.py`): the same region, both halves. The key is the integral with its limits −π/2 and π/2, and the mock needs the half from 0. Formula 0.55, cosine 0.30.

**BC-10** · `bc-1-mcq-a-q28`: Taylor series about 2 from the rule f⁽ⁿ⁾(2) = (−1)ⁿ(n + 1)!/3ⁿ.
- `bc-u10-taylor-polynomial-t1m-006` (sampled), `-t1m-001`, `-t2m-020`, `-t2m-023` (`u10_taylor_polynomial.py`): the same rule for the derivatives, about another center. The t1m pair asks for one coefficient and shows the division by n!. The t2m pair gives the polynomial of degree 3. The mock's four options differ only in that division, the sign and the center. Cosine 0.42 to 0.48, run 7.

**BC-11** · `bc-2-frq-b-q01/b` (line 69): the region of BC-02 turned about the x-axis, answer 256π/5.
- `bc-u8-volume-revolution-t2m-029` (`u8_volume_revolution.py`): the right half of the region about the same axis. The integral of 4² − (x²)² is printed, with 128π/5, half the mock's answer. Formula shape 1.00, cosine 0.34.

### Mock spoilers, moderate

The decisive step is shown, and other numbers or another question remain.

**BC-12** · `bc-1-frq-b-q01/d` (line 348): absolute minimum of f from a graph of f′ made of segments, f(0) = 3.
- `bc-u5-evt-critical-s10` and `-s11` (`items.yaml`:442 and 490): the same graph of f′ moved 4 to the right and cut at 8, also with f(0) = 3. They ask for the maximum value and for the place of the minimum. The method and the areas carry over, the values do not. Formula with numbers 1.00, cosine 0.30.

**BC-13** · `bc-4-mcq-a-q01`: how the solution through (0, 1) behaves in the slope field of 2 − y.
- `bc-u7-slope-field-s04` (`items.yaml`:91): another field with a level row at y = 2, the same starting point and the same conclusion: the solution rises and approaches 2. Cosine 0.47.

**BC-14** · `bc-5-mcq-a-q27`: length of x = 3t − t³, y = 3t² from 0 to 1.
- `bc-u9-parametric-arc-length-s14` (`items.yaml`:575) and variants `-t2m-011`, `-012`, `-018`, `-029` (`u9_parametric_arc_length.py`): x = t³/3 − t, y = t², which is the same curve mirrored and three times smaller, over other intervals. The perfect square t² + 1 under the root, the decisive step, is shown. Blanked cosine 0.69 to 0.85, run 5 to 7.

**BC-15** · `bc-3-frq-b-q03/a` (line 21): length of y = (2/3)x^(3/2) from 0 to 3.
- `bc-u8-arc-length-t1m-016` (sampled), `-006`, `-014`, `-015`, `-020`, `-023` (`u8_arc_length.py`): the same curve with other limits. The explanation prints 1 + (y′)² = 1 + x and the integral. 3-shingles 0.13 to 0.15.

**BC-16** · `bc-4-frq-b-q04/c` (line 138): bound for the error of the third-degree polynomial of ln(1 + x) at 0.5, answer 1/64.
- `bc-u10-alt-error-t2h-022` (`u10_alt_error.py`): the same function, degree and point, with the alternating series bound. Its key (0.5)⁴/4 equals 1/64. The mock wants the bound from the fourth derivative. Formula 0.45, cosine 0.44.

**BC-17** · `bc-4-mcq-a-q16`: what kind of point (0, 2) is on x² + y² = 4.
- `bc-u3-higher-order/sheet/worked-1` (`sheet.yaml`:12): the same circle. It derives y′ = −x/y and y″ = −4/y³, and putting in (0, 2) gives the mock's answer. Cosine 0.06, below every threshold.

### Mock spoilers, weak

The shared step is a fact or setup that the course itself teaches. They are listed because the particulars also agree.

**BC-18** · `bc-2-mcq-a-q23`: solid on the region under y = 9 − x² with square sections.
- `bc-u8-volume-cross-section-t1e-005` and `-t1e-031` (`u8_volume_cross_section.py`): the same curve, right half only, with semicircles and with right triangles. The side 9 − x² and its square are in every option. Cosine 0.68 and 0.64, run 8.

**BC-19** · `bc-2-frq-b-q03/c` (line 115): does the integral of 1/x from 1 to infinity converge.
- `bc-u6-improper-s06` (`items.yaml`:148): the key states that the integral of 1/x from 1 to b is ln b and grows without bound. That is the mock's full answer. Cosine 0.07, below every threshold.

**BC-20** · `bc-4-mcq-a-q11`: limit of (sin x)/x from the bounds cos x and 1.
- `bc-u1-squeeze-s02` (`items.yaml`:32): the same inequality, with the limit 1 stated in the feedback and the explanation. Cosine 0.09, below every threshold.

## 7. Looked at closely and classed `theme only`

**Reference.**

- `bc-u6-riemann-s10` (and variant `bc-u6-riemann-t1m-023`), sample free response 1B, p. 212: the same input row of the table and the same kind of sum. The values, the setting and the answer differ.
- `bc-u6-substitution-s14`, sample free response 2C, p. 213: the same standard integral form over the same interval. What is given and the answer differ.
- Variants `bc-u9-polar-area-t2h-006`, `-t2h-013` and `-t1h-025`, sample question 21, p. 211: the curve of BC-01 turned to the other axis. They ask for another region.
- `bc-u4-related-rates-s14`, sample question 5, p. 204: both use a cylinder.

**Mocks.** The same formula, curve or figure appears, but the mock turns on something else, or no value is given away.

| Ours | Mock | What is shared |
| --- | --- | --- |
| `bc-u10-ratio-t1h-004` | `bc-4-mcq-a-q17` | the same series; the mock turns on the endpoints |
| `bc-u4-lhospital-t1m-013` | `bc-1-mcq-a-q11` | the same form of limit with other numbers (the highest score of the gate) |
| `bc-u4-lhospital-t2e-034` | `bc-5-mcq-a-q03` | ln(1 + 2x)/x shown as 0/0, no value |
| `bc-u10-taylor-series-t1m-007`, `-038` | `bc-3-mcq-a-q28` | the series of xⁿ/(n + 1) |
| `bc-u5-implicit-behavior-t1h-006`, `-015` | `bc-1-frq-b-q02` | a similar conic, other questions |
| `bc-u8-volume-revolution/sheet/worked-2`, `-t2e-001`, `bc-u8-volume-cross-section-t1h-008`, `-019` | `bc-2-frq-b-q01` | y = x² and y = 4, another solid |
| `bc-u8-volume-revolution-t2m-028`, `-038` | `bc-1-mcq-a-q25` | the curves √x and x/3 |
| `bc-u9-polar-area-t1m-024` | `bc-2-mcq-b-q12` | r = 2 + 2 cos θ |
| `bc-u10-absolute-conditional-s10`, `/sheet/worked-2` | `bc-1-mcq-a-q10` | n/(n² + 1), another constant |
| `bc-u10-comparison/sheet/more-1` | `bc-5-mcq-a-q29` | 1/(4ⁿ + n), another base |
| `bc-u2-definition-s11` | `bc-5-mcq-b-q10` | three figure points |
| `bc-u8-average-value-s03` | `bc-4-frq-b-q01` | three figure points |

## 8. Not covered, and limits

- The free-response questions of 2022 and 2023 (section 2), and any AP Classroom or secure question.
- 441 sampled variants below every threshold were not read, and the other 12,179 variants were neither measured by words nor read. All were searched for shared formulas and answers. A variant with the same idea but no shared formula or answer could be missed there.
- Reference figures were compared through the page images and a typed description, not by image matching.
- The line between a moderate or weak spoiler and a standard exercise is a judgment. The measures and both ids are given so that each case can be checked again.
- The variants are drawn at load time. A change of a template or its seed moves the variant ids above.
- One departure from the brief: the repository's own loader started up to eight processes (all `nice -n 19`) while it drew the variants. Everything else ran one process at a time.
