# Comparison audit of the material added after the first audit (#626)

A read-only comparison of the newest Trainer material with (1) the published references and (2) our own mock exams. It continues the first audit (#558) with its sources, classes and rules. Nothing was fixed and no replacement wording is suggested. Reference questions are named by page and number only and are never quoted.

**Result.** The current texts have no finding: no `pattern`, no `near-copy` and no `mock spoiler`. The 13 findings of batches 1 to 4 (`ADD-01` to `ADD-13`) are gone, since all of those texts were changed. `bc-u5-graph-connections-s24`, which had four of them, now has another idea and is `theme only`; its weak likenesses are in section 8. The old matches of the texts replaced in #660 are gone too.

## 1. What was audited

The rows and classes describe commit `715587440f90e42b95250cc952deaceb455f6311` (branch `te-train-13`). Batch 1 is what `b05e43d4a19ef58079a0370830f9bf8ec5dd018a` added to `c96878dc3c298c4d7594a329d25be78f9b3fa260`. Batch 2 is what changed from `b05e43d4…` to `0c7b5181bed08ce599b1021aa724740c3377c2f4`, batch 3 from there to `6355d1c270f4b10ea539e2e7b97d4aaa34d9d717`, batch 4 from there to `affb7acf3a67fb3be5b0f0f3f264ebdf5724a25e`, and batch 5 from there to `71558744…`. Each time both banks were loaded and compared row by row. A row is listed here if its own text is new or different.

| Batch | Material | Rows | Measured | Read |
| --- | --- | ---: | ---: | ---: |
| 1 | BC, units 5 and 8, hand-written questions: 116 new, 1 replaced (`bc-u8-area-s04`) | 117 | 117 | 117 |
| 1 | BC, units 5 and 8, worked examples: 56 new, 1 replaced (`bc-u5-mvt/sheet/worked-2`) | 57 | 57 | 57 |
| 1 | SAT Math, changed variants: `sat-m-a-04-t2h` 25, `sat-m-am-02-t2m` 22, `sat-m-am-01-t2h` 18 | 65 | 65 | 65 |
| 1 | SAT Reading and Writing, new question `sat-rw-c-01-s04` | 1 | 1 | 1 |
| 2 | BC, new texts for ADD-01 to ADD-08: 7 questions, 1 worked example. They take the place of their old rows | (8) | 8 | 8 |
| 2 | Cybersecurity: 10 questions replaced, 1 new (`cy-5-5-s45`), 4 worked examples replaced | 15 | 15 | 15 |
| 2 | SAT Math: 3 questions replaced | 3 | 3 | 3 |
| 2 | BC: 3 questions and 4 worked examples replaced | 7 | 7 | 7 |
| 3 | New texts for ADD-09 to ADD-11: 2 BC questions, 1 SAT Math question. They take the place of their old rows | (3) | 3 | 3 |
| 4 | New text for ADD-12, `bc-u5-graph-connections-s24`. It takes the place of its old row | (1) | 1 | 1 |
| 5 | New text for ADD-13, the same question. It takes the place of its old row | (1) | 1 | 1 |
| | **Rows in `added-items.csv`** | **265** | **265** | **265** |

- The SAT-RW questions whose question line alone changed (1,187) are not rows. The 18 lines of `trainer/question-lines.yaml` were compared once instead (section 7).
- No key idea or mistake note of a BC sheet changed, and no BC variant. In batches 2 to 5 no variant changed at all.
- The 49 entries of `trainer/withdrawn.yaml` are not rows. Four of them name only revision 1 of `sat-m-am-02-t2m-003`, `-015`, `-027` and `-040`, so their current texts stay in batch 1.

Mock side: 322 units of `bc-1` to `bc-5`, 330 SAT Math questions, 405 SAT Reading and Writing questions, 400 Cybersecurity units of `exam-1` to `exam-5`.

## 2. References

The downloads of the first audit were used again, after each file was hashed and found equal to the SHA-256 in `cy.md`, `bc.md`, `sat-math.md` and `sat-rw.md`. Nothing new was fetched. 142 BC units, 452 SAT Math units, 543 SAT Reading and Writing units and 437 Cybersecurity units were compared.

| File | SHA-256 |
| --- | --- |
| `<course-description.pdf>` (AP Calculus AB and BC) | `fd571cdc252c24d33a75ed556ee20d9261ef1ad3dbb718d0caf78acecc8253ca` |
| `<course-description.pdf>` (AP Cybersecurity) | `169ac424ba436754de71c2ba2e09541eb43bfaf170435f39f4cec55c67c597da` |
| `ap24-frq-calculus-bc.pdf` | `9ddd4d069db41e83a69ae1ad9095a7ce94dd7c9366645ff289a6dce671172f76` |
| `ap25-frq-calculus-bc.pdf` | `fe679745bd851cfbca60f160af87ba1438e21ddb24c61dd00b6209720d9148fd` |
| `ap26-frq-calculus-bc.pdf` | `7bb68c544a8f6e636d287d452616560b9b0f73e694c497f27c5b414a6204adc0` |
| `ap24-frq-calculus-ab.pdf` | `070c3a4cd277d6aa74c5cb1b0dd5ae631458d71ac7cf5f7dfe2460814aaf08bd` |
| `ap25-frq-calculus-ab.pdf` | `5d1d881d7c3f4a66965276c8a5e169104718daaeba0faf60fcf698a5ff527725` |
| `ap26-frq-calculus-ab.pdf` | `385d4eaf3a2eb5ee29e05f0cffbae6950009440a6e4a03cea03182f2d0b5ca3f` |
| `assessment-framework-for-digital-sat-suite.pdf` | `e1238b7840eb4c9af93a20e1bc415eafbf316b6a8adc6c131df5345ddca9549b` |
| SAT practice tests 4 to 11, questions and answers (16 files) | as in `sat-math.md`, section 2 |

## 3. Method

**Words and formulas.** Every row against every unit of both sides, with the measures and thresholds of the first audit.

- BC: run 7, run blanked 9, cosine 0.45, cosine blanked 0.60, 3-shingles 0.12, blanked 0.15, formula shape 0.60, formula with numbers 0.25, number set 0.50, figure points 0.40.
- Cybersecurity: the thresholds of `cy.md`, section 3, and every pair with a mock of another topic at a blended score of 0.255 or more.
- SAT Math: run 9, cosine 0.50 (with explanations 0.36, blanked 0.80), 3-shingles 0.16 (blanked 0.32), formula shape 0.75, number set 0.90.

**Numbers and curves (BC).** Each formula was evaluated and compared with the formulas of both sides after a shift, a stretch, a mirror image or an exchange of x and y. Regions were compared by width and height. This gave 835 hits in 60 rows in batch 1 and 130 in 9 rows in batch 2. In unit 8, hits between two plain quadratics were filtered first, because any two of them match after a stretch.

**Figures (BC).** The 40 figures of our rows in batch 1, the 4 in batch 2, the 3 in batch 3 and the 2 each in batches 4 and 5 were compared by their data with the 45 mock figures (`figures/*.fig.yaml`), again with shifts, mirror images and scales. Curves were also compared with the derivative of a mock curve. In batch 4 this found nothing, because our curve had an extra factor e^(x/4), and ADD-13 was found by comparing the zeros and signs of f′. So in batch 5 the graph of f′ and the four candidate graphs were also compared with every mock curve and its derivative by their turning points and by the best fit after a shift, a mirror image, a stretch and a move up or down. Reference figures were compared by looking at the pages.

**Answers (BC).** The value of each mock answer was looked for in our keys and explanations.

**Decisive step.** For each of the 174 BC rows, what the learner must see was written down in a few words and compared with the 66 mock units of units 5 and 8, and with other mock units read beside it. 42 rows share a step with a mock question (47 pairs). In 6 of these rows the curve or region is the same too, and those are ADD-01 to ADD-06. In the others the shared step is the method that the skill teaches. In batch 2, 11 of the 15 BC rows share a step (14 pairs), and in 2 of them the objects are the same too: ADD-09 and ADD-10. The same holds for the row of batch 4: ADD-13. The row of batch 5 shares only the step, with `bc-3-mcq-a-q17` and two others (section 8). For SAT Math the step was compared by form of question, since a template repeats its forms.

**SAT Math, further.** The quadratics of the border, garden and height forms were compared by their coefficients, also mirrored, with those of all mocks and references, and the given lines of the systems by slope and intercept. No match in batch 1; in batch 2 this found ADD-11, and in batch 3 there was none. For batch 2 all mock questions of the two skills were read as well.

**Cybersecurity.** Each of the 15 rows was read beside every mock question of its topic (155 units in 11 topics, 191 pairs) and compared by decisive step, situation and answer. All 400 mock units were searched for the new deciding ideas.

**Read.** Every row in full, beside its three nearest reference units and its three nearest mock units, all pairs over a threshold, and the pairs with a shared step. These are 1,597 pairs in batch 1 (an earlier version of this report said 1,598, which was an adding error), 420 in batch 2, 35 in batch 3, 17 in batch 4 and 28 in batch 5, together 2,097:

| Batch and program | Reference | Mock | Over a threshold |
| --- | ---: | ---: | --- |
| 1, BC | 567 | 596 | 103 reference pairs (32 rows), 157 mock pairs (71 rows) |
| 1, SAT Math | 211 | 217 | 25 reference pairs, 55 mock pairs (27 rows together) |
| 1, SAT-RW, new question | 3 | 3 | none |
| 2, BC, 15 rows | 50 | 71 | 12 reference pairs (4 rows), 39 mock pairs (10 rows) |
| 2, SAT Math | 12 | 10 | 4 reference pairs (1 row) |
| 2, Cybersecurity | 45 | 232 | 3 reference pairs (1 row), 7 mock pairs (4 rows) |
| 3, BC and SAT Math, 3 rows | 18 | 17 | 13 reference pairs (2 rows), 10 mock pairs (2 rows) |
| 4, BC, 1 row | 8 | 9 | 8 reference pairs, 8 mock pairs |
| 5, BC, 1 row | 12 | 16 | 8 reference pairs, 8 mock pairs |

## 4. Classes

| Class | BC question | BC worked example | SAT Math question | SAT Math variant | SAT-RW question | CY question | CY worked example | All |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| none | 41 | 21 | 1 | 34 | 1 | 2 | 2 | 102 |
| theme only | 79 | 40 | 2 | 31 | 0 | 9 | 2 | 163 |
| pattern | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| near-copy | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| mock spoiler | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Of the 25 added rows, 19 are `theme only` and 6 are `none`. Before the changes, batch 1 had 96 `none`, 136 `theme only`, 2 `pattern` and 6 `mock spoiler`. After batch 2 there were 102 `none`, 160 `theme only` and 3 `mock spoiler`, after batch 3 there were 102, 162 and 1 `pattern`, and after batch 4 there were 102, 162 and 1 `mock spoiler`.

`pattern` and `mock spoiler` were given by reading. The split of the rest follows the rule of the first audit: `theme only` if a pair is over a threshold or the nearest mock question tests the same skill, otherwise `none`. `bc-u8-arc-length-s11` is `theme only` by reading (see ADD-08). For Cybersecurity it follows `cy.md`: over a threshold, a nearest pair at 0.255 or more, or listed in section 8.

## 5. Closest matches by measure

| Measure | Reference: highest | Mocks: highest |
| --- | --- | --- |
| BC, run | 8: `bc-u8-volume-cross-section-s11`, `bc-u8-motion-integral-s09`, 2025 BC question 3 | 16: `bc-u5-graph-connections-s22` and `-s24`, `bc-2-mcq-b-q10` and `bc-3-mcq-a-q21` |
| BC, cosine | 0.60: `bc-u8-area/sheet/more-2`, sample question 10, p. 206 | 0.77: `bc-u10-alternating/sheet/worked-1`, `bc-4-mcq-a-q17` |
| BC, 3-shingles | 0.14: `bc-u3-higher-order/sheet/worked-1`, 2025 BC question 5 (a) | 0.26: `bc-u5-graph-connections-s24`, `bc-2-mcq-b-q10` |
| BC, formula with numbers | 0.51: `bc-u5-mvt-s36`, 2026 AB question 6 | 1.00: `bc-u5-evt-critical/sheet/more-2`, `bc-2-mcq-a-q13` |
| SAT Math, run | 7: `sat-m-am-01-t2h-040`, test 9, module 2, question 7 | 14: `sat-m-a-04-t2h-026`, `-030`, `-039` and others, `sat-1-m2-lower-q21` |
| SAT Math, cosine | 0.59: `sat-m-a-04-t2h-010`, test 7, module 1, question 12 | 0.64: `sat-m-am-02-t2m-003`, `sat-1-m2-upper-q05` |
| Cybersecurity, run | 5: `cy-3-4-s09`, statement 3.4.D.3, p. 80 | 6: `cy-5-6-s26`, `exam-4-frq-S4`; `cy-3-4-s09`, `exam-2-q54` |
| Cybersecurity, cosine | 0.37: `cy-3-4-s09`, sample question 4, p. 151 | 0.30: `cy-2-4-s44`, `exam-3-q10` |

These pairs are all `theme only`. The long runs are standard task wording. Six of the eight finding pairs of batch 1 and two of the three of batch 2 are below every threshold of section 3, so words alone would have missed them.

## 6. Findings

Paths: `trainer/content/bc/<skill>/items.yaml` or `sheet.yaml`, with the line of the question. The texts of ADD-01 to ADD-13 are those of batches 1 to 4 and are no longer in the bank.

### Batch 1, mock spoilers (all gone)

**ADD-01 · strong** · `bc-u8-arc-length/sheet/more-4` (`sheet.yaml`:147) and `bc-3-frq-b-q03/a` (line 21). Both have the curve y = (2/3)x^(3/2) from x = 0. The mock gives the end 3 and asks for the length, 14/3. Ours gives the length 14/3 and asks for the end, 3. Our solution prints the integral of √(1 + x) and its antiderivative, which is the whole working of the mock. Found by the equal answer; run 2, cosine 0.20, below every threshold.
**Now:** gone. The curve is y = ¼(e^(2x) + e^(−2x)), the length 15/16 and the end ln 2. No mock has this curve or asks for this length.

**ADD-02 · strong** · `bc-u8-area-s15` (`items.yaml`:622) and `bc-2-frq-b-q01/a` (line 24). Both use the region between y = x² and y = 4. Ours asks for the level that halves it, and the explanation says "The whole region has area 32/3", which is the mock's answer. Found by the region and the answer; run 3, cosine 0.21, below every threshold.
**Now:** gone. The region lies below y = 1 and its area is 4/3. The explanation still prints the general area below y = k, (4/3)k^(3/2), which is a step in the mock's solution and gives 32/3 for k = 4. That is the standard formula, not the mock's numbers.

**ADD-03 · moderate** · `bc-u5-graph-connections-s24` (`items.yaml`:1294) and `bc-4-mcq-a-q18`. Both ask which of four graphs could be the graph of f. In both, f′ is negative, touches 0, is negative again, then crosses to positive, and the right graph (C in both) falls, is level without turning, and falls on to a low point. Our f′ is the derivative of the mock's right graph, moved by 1 and scaled. Wrong graph A is the mock's wrong graph A moved by 1, and wrong graph D is a single dip in both, at another place. The mock gives the signs of f′ in a table, ours gives the graph of f′. Found by the figure data; run 8, cosine 0.35.
**Now:** gone. f′ touches 0 at −2 and crosses at 1 and at 3. But the new graph has the turning points of another mock question: see ADD-09.

**ADD-04 · moderate** · `bc-u8-area-s11` (`items.yaml`:417) and `bc-2-frq-b-q01/a` (line 24). Our key says that the integral of 4 − x² from 0 to 2 is the area bounded by y = x², y = 4 and the y-axis. That is the right half of the mock's region and its integral. The value is not given. This is the match of `bc-u8-area-t1e-001` in BC-02. Found by comparing regions; run 3, cosine 0.28, below every threshold.
**Now:** gone. The integral is of 16 − x² from 0 to 4, with y = 16. No mock has this region.

**ADD-05 · weak** · `bc-u5-first-derivative-s13` (`items.yaml`:508) and `bc-1-mcq-a-q10`. Our function x/(x² + 4), with its derivative (4 − x²)/(x² + 4)² printed, is the function whose decrease from 2 on the mock needs for the series of n/(n² + 4). Ours says nothing about a series or about absolute convergence. Found by comparing formulas as numbers; number set 1.00, run 2, cosine 0.01.
**Now:** gone. The function is (x − 1)/(x² + 3) with least value −1/2. It is not a shift or a stretch of a mock function.

**ADD-06 · weak** · `bc-u5-implicit-behavior-s11` (`items.yaml`:456) and `bc-4-mcq-a-q28`. Both have the curve x² + xy + y² = 7. Our explanation prints y′ = −(2x + y)/(x + 2y), the first step of the mock. The mock asks for the second derivative at (1, 2), which ours does not touch. This is the curve of BC-08. Found by the formula with numbers (0.58); run 2, cosine 0.13.
**Now:** gone. The curve is x² + 3xy + 4y² = 8 with slope −2/3 at both points. No mock has this curve.

### Batch 1, reference (both gone)

**ADD-07 · pattern** · `bc-u8-arc-length-s13` (`items.yaml`:560). Source: 2024 BC free response, question 5 part (a), p. 9. Both give a table of values of a derivative and ask for the rate of change, at one input of the table, of the function that measures the length of the graph from 0. The numbers differ, and ours describes the length in words. Found by reading; run 3, cosine 0.20, below every threshold, not among the three nearest by words.
**Now:** gone. The table is of f itself, and the question is which integral is the length of the part on or above a line. It asks for no rate of change. Part (b) of the same question asks what such an integral means, which is course content.

**ADD-08 · pattern, borderline** · `bc-u8-arc-length-s11` (`items.yaml`:468). Source: 2026 BC free response, question 5 part C, p. 8. Both ask for an expression with an integral for the perimeter of a region under one rising curve, closed by the x-axis and a vertical line on the right. The curve and the numbers differ. Found by words as the nearest unit and by reading; run 3, cosine 0.37, below every threshold.
**Now:** gone as a pattern. The region lies between a parabola and a slanted segment, with neither the axis nor a vertical side. What remains is the kind of task, an expression for a perimeter. But the new curve was that of a mock question: see ADD-10. In batch 3 the region lies between y = x³/3 and a slanted segment. The kind of task is still the same, and the class stays `theme only`.

### Batch 2, mock spoilers (all gone)

**ADD-09 · moderate, gone** · `bc-u5-graph-connections-s24` (text of batch 2) and `bc-3-mcq-a-q21`. Both asked which of four graphs could be the graph of f, and both right graphs had a high point at 1 and a low point at 3, which our explanation named. Ours did not give the mock's last step, the choice by f(0) = 1. Found by words and by the zeros of f′; run 16, cosine 0.53. **Now:** gone since batch 3, whose graph of f′ led to ADD-12.

**ADD-10 · moderate** · `bc-u8-arc-length-s11` (`items.yaml`:468, text of batch 2) and `bc-2-mcq-b-q01`. Both have the curve y = x²/2 and need its length. The mock asks for the length from 0 to 2 as a decimal. Our key has the integral of √(1 + x²) from −2 to 4 and says "y′ = x on the curve". Apart from the limits, this is the whole setup of the mock, which then needs only the calculator. The mock's value, 2.958, is not given. Found by reading the mocks of the skill; run 4, cosine 0.02, below every threshold.
**Now:** gone. The curve is y = x³/3 from 0 to 3, with the integral of √(1 + x⁴). No mock has this curve or this integral.

**ADD-11 · moderate** · `sat-m-am-03-s02` (`trainer/content/sat-math/sat-m-am-03/items.yaml`:61) and `sat-4-m2-upper-q07`. The mock asks for the positive x with x² = 2x + 15, which is 5. Our system is y = x² − 15 and y = 2x, which is the same equation in two parts. Our feedback says that (5, 10) and (−3, −6) are its solutions, so both roots of the mock are given. Ours never writes the mock's equation and asks for a point that is not a solution. This is the equation of SAT-MATH-04. Found by comparing coefficients; run 0, cosine 0.13, below every threshold.
**Now:** gone. The system is y = x² − 18 and y = −3x, so x² + 3x − 18 = 0 with the roots 3 and −6. No mock and no reference question has this equation.

### Batch 3, reference (gone)

**ADD-12 · pattern, moderate, gone** · `bc-u5-graph-connections-s24` (text of batch 3). Source: 2026 BC free response, question 4, p. 7. Both graphs of f′ had a zero at −2, a hump with its top near 1, a touch at 3 where f does not turn, and a rise to the right end at 4. The direction at −2, one more zero in ours and the questions differed. Found by looking at the page; run 7, cosine 0.22. **Now:** gone since batch 4, whose graph of f′ led to ADD-13.

### Batch 4, mock spoiler (gone)

**ADD-13 · moderate, gone** · `bc-u5-graph-connections-s24` (text of batch 4) and `bc-1-mcq-a-q05`. In both, f′ crossed upward, crossed downward 3 further on and touched 0 from below 2 further on: at −3, 0 and 2 in ours, at 0, 3 and 5 in the mock. Moved by 3, the two differed only by a positive factor. The mock asks where f has a relative maximum, and our explanation settled all three places. Found by the zeros of f′; run 7, cosine 0.20.
**Now:** gone. f′ has no zero on [0, 7]. It stays above the axis, with a high point at 2 and a low point at 5, so f has no maximum or minimum inside the interval and only its bend changes. No mock has this graph of f′ or one of the graphs A and B.

### The old matches of the texts replaced in #660

All are gone. Checked against the text of each finding in `cy.md`, `bc.md` and `sat-math.md`, and for `cy-1-1-s39` against the README:

- **Cybersecurity:** CY-01 to CY-08 and CY-10 to CY-14, and `cy-1-1-s39` with `exam-3-q27`. For CY-09, `cy-5-5-d03` was withdrawn, and `cy-5-5-s45` is on another idea (secure by default).
- **BC:** BC-01, BC-04, BC-05, BC-06, BC-17. For BC-13 the start is now (0, 3), as decided: the solution falls to 2 instead of rising to it. The level row at 2 is still the same.
- **SAT Math:** SAT-MATH-02, SAT-MATH-08, SAT-MATH-09. The first new text for SAT-MATH-02 was ADD-11, which is gone as well.

## 7. SAT Reading and Writing: question lines

Each of the 18 lines was compared with all 543 reference units and with the question and passage of all 405 mock questions.

- **Reference:** no line is the same. The longest shared run is 6 words, in the lines for main purpose and main idea, where it names what is asked. The others share 2 to 5 words.
- **Mocks:** two lines are the same as in our mock forms, those for notes ("Which version best draws on the notes …") and for grammar ("Select the option that completes …"). These are neutral task lines and give nothing away.
- `sat-rw-c-01-s04` (a word in context): cosine 0.13 with the nearest reference and 0.12 with the nearest mock, run 2 in both. No mock or reference question tests the word or has its answer. Class `none`.

## 8. Looked at closely and not a finding

**The three replaced SAT Math forms** (SAT-MATH-14 to -16) no longer repeat the published questions named there. No new quadratic, system or answer set is that of a mock question.

| Ours | Compared with | What is shared |
| --- | --- | --- |
| `bc-u5-evt-critical-s18` | `bc-1-frq-b-q01/d` | the same question about the least value, and two edges of the graph of f′ after a shift; other values, and the least value is at an end (BC-12 was kept) |
| `bc-u8-volume-cross-section-s10` | `bc-2-mcq-a-q23` | squares on a base under c − x², 4 for 9; ours goes from the integral to the base |
| `bc-u8-volume-revolution/sheet/more-3` | `bc-2-frq-b-q03/c` | the integral of 1/x grows without bound (the match of BC-19, which was kept) |
| `bc-u8-area-s04`, `bc-u8-area-s14` | `bc-2-mcq-a-q23`, `bc-2-frq-b-q01` | a region of the same size and shape, turned or moved; ours gives no value |
| `bc-u8-net-change-s16` | `bc-4-frq-b-q01` | two points of the inflow graph; ours has an outflow |
| `bc-u8-motion-integral-s16`, `-s17` | `bc-3-frq-a-q01`, `bc-2-mcq-a-q16` | a similar quadratic; four edges of a velocity graph, mirrored |
| `bc-u5-evt-critical-s16`, `/sheet/more-2` | `bc-5-mcq-a-q01`, `bc-2-mcq-a-q13` | comparing candidates; the function x³ − 3x with another question |
| `bc-u5-implicit-behavior-s10`, `-s15` | `bc-2-mcq-a-q29`, `bc-4-mcq-a-q28` | the rule for a vertical tangent; x² + kxy + y² = 7, where k is asked |
| `bc-u5-graph-connections-s20`, `bc-u5-first-derivative-s17` | `bc-1-frq-b-q01/c` | the rule for concave down; a similar graph of f′ |
| `sat-m-am-02-t2m-003` | `sat-1-m2-upper-q05` | a flare, and a height starting with −5t²; other numbers and answer |
| `sat-m-am-02-t2m-040` | `sat-1-m1-q06` | width from area and difference of the sides; other numbers |
| `sat-m-am-01-t2h-040` | `sat-1-m2-upper-q22` | a · bˣ given at 1 and 3; other values, another input asked |
| `sat-m-a-04-t2h`, choice form | `sat-1-m2-lower-q21` | "describes all values of k …"; the mock has inequalities |
| `bc-u8-area/sheet/more-2` | sample question 10, p. 206 | area of a region in slices of y |
| `bc-u8-arc-length/sheet/more-1` | 2024 BC question 5 (b), p. 9 | what the length integral means |
| `bc-u5-concavity-s18` | sample free response 2D, p. 213 | a power of x times f, second derivative test at a point |

Batches 2 to 5. These pairs are all `theme only`:

| Ours | Compared with | What is shared |
| --- | --- | --- |
| `cy-2-2-s16` | `exam-1-q18` | the answer, dumpster diving, and two wrong options; ours is decided by when the code changed, the mock by the description |
| `cy-2-1/sheet/more-4` | `exam-2-q42` | which of likelihood and severity moved; ours goes up for another reason, and the mock also asks about the remaining risk |
| `cy-1-3/sheet/more-4` | scenario 1C, p. 29; `exam-2-frq-Di` | a false network in a café with a notice on the wall; a Wi-Fi password on display at a counter. The question and the reasoning differ in both |
| `cy-3-4-s09` | sample question 4, p. 151; `exam-1-frq-Dii` | two rules change places; ours states the swap and asks for its effect |
| `cy-3-1-s28` | `exam-2-q32`, `exam-3-q31` | port security on a jack; an access point behind the firewall |
| `cy-1-3-s18`, `cy-1-4-s28` | `exam-3-q60`, `exam-1-q17` | the course's rule for high-skilled; an agreed secret word |
| `cy-5-5-s45` | `exam-3-q04` | the safe setting counts at first use; the mock reads it from a table |
| `bc-u2-definition-s06` | `bc-3-mcq-a-q12` | the definition of the derivative; another point and another task |
| `bc-u10-alternating/sheet/worked-1` | `bc-1-mcq-a-q10` | sizes that rise first and then decrease; another series |
| `sat-m-am-03-s02` (batch 3) | `sat-1-m1-q08` | y = x² less a number with y a multiple of x; other equations and solutions |
| `bc-u5-graph-connections-s24` (batch 5) | sample question 7, p. 205 | a graph of a derivative that turns at 2 and at 5, but upside down; it crosses the axis three times, and the question is about those crossings, which ours does not have |
| same | 2025 BC question 4 (B), p. 7; 2026 BC question 4 (B, C), p. 7 | a derivative that rises, falls and rises, and the rule that its turns are changes of bend. In 2025 two turns fall on ours after a shift by 1, but the graph is made of semicircles and a segment; in 2026 the turns are 2 apart, not 3 |
| same | sample question 14, p. 208; sample free response 2A, p. 213 | the same rule; other functions and graphs |
| same | `bc-5-mcq-b-q06` | moved by 2.5 and up by about 1, the mock's graph of f′ is close to ours, with the same window (fit 0.96). The mock asks for the maximum of f where f′ crosses the axis, and ours has no crossing. Ours helps only to reject one wrong option, by the general rule |
| same | `bc-3-mcq-a-q17`, `bc-1-frq-b-q01/c`, `bc-4-mcq-b-q02` | the rule that f changes its bend where f′ turns; other graphs, and other numbers of turns |
| same | `bc-5-mcq-a-q04`, `bc-2-mcq-a-q16` | a similar wave after a mirror image or upside down (fit 0.99), as the graph of f or of a velocity; signs of slopes and a distance are asked |
| same | `bc-3-mcq-a-q21`, `bc-4-mcq-a-q18`, `bc-2-mcq-b-q10` | which of four graphs could be f. Our wrong graph C has its turns 3 apart, like the wrong graph A of the first two; the right graphs have nothing in common |

## 9. Not covered, limits and state of the repository

- The free-response questions of 2022 and 2023 could not be fetched in the first audit and were not looked for again.
- Reference figures were compared by eye, not by data.
- `strong`, `moderate` and `weak` are judgments. Another reader might place the rest of ADD-08 differently, and `bc-u5-graph-connections-s24` with sample question 7, `cy-2-2-s16`, `cy-2-1/sheet/more-4` and `cy-1-3/sheet/more-4` in section 8.
- Cybersecurity variants and texts outside the 15 rows were not compared again.
- After the work, `git diff --stat 715587440f90e42b95250cc952deaceb455f6311` shows only `audits/trainer/added.md` and `audits/trainer/added-items.csv`. Scripts and extracted texts stay in `<scratch>`.
