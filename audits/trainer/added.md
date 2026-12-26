# Comparison audit of the material added after the first audit (#626)

A read-only comparison of the newest Trainer material with (1) the published references and (2) our own mock exams. It continues the first audit (#558) with its sources, classes and rules. Nothing was fixed and no replacement wording is suggested. Reference questions are named by page and number only and are never quoted.

**Result.** 8 findings, all in Calculus BC: 6 `mock spoiler` (2 strong, 2 moderate, 2 weak), 2 `pattern`, 0 `near-copy`. SAT Math and SAT Reading and Writing have none.

## 1. What was audited

Commit `b05e43d4a19ef58079a0370830f9bf8ec5dd018a` (branch `te-train-13`), compared with `c96878dc3c298c4d7594a329d25be78f9b3fa260`. Both banks were loaded and compared row by row. A row is listed here if its own text is new or different.

| Batch | Material | Rows | Measured | Read |
| --- | --- | ---: | ---: | ---: |
| 1 | BC, units 5 and 8, hand-written questions: 116 new, 1 replaced (`bc-u8-area-s04`) | 117 | 117 | 117 |
| 1 | BC, units 5 and 8, worked examples: 56 new, 1 replaced (`bc-u5-mvt/sheet/worked-2`) | 57 | 57 | 57 |
| 1 | SAT Math, changed variants: `sat-m-a-04-t2h` 25, `sat-m-am-02-t2m` 22, `sat-m-am-01-t2h` 18 | 65 | 65 | 65 |
| 1 | SAT Reading and Writing, new question `sat-rw-c-01-s04` | 1 | 1 | 1 |
| | **Rows in `added-items.csv`** | **240** | **240** | **240** |

- The SAT-RW questions whose question line alone changed (1,187) are not rows. The 18 lines of `trainer/question-lines.yaml` were compared once instead (section 7).
- No key idea or mistake note of a BC sheet changed, and no BC variant.
- The replaced texts of #660 are not in this commit. They can be added as batch 2: rows at the end of the CSV and findings from ADD-09 on.

Mock side: 322 units of `bc-1` to `bc-5`, 330 SAT Math questions, 405 SAT Reading and Writing questions.

## 2. References

The downloads of the first audit were used again, after each file was hashed and found equal to the SHA-256 in `bc.md`, `sat-math.md` and `sat-rw.md`. Nothing new was fetched. 142 BC units, 452 SAT Math units and 543 SAT Reading and Writing units were compared.

| File | SHA-256 |
| --- | --- |
| `<course-description.pdf>` (AP Calculus AB and BC) | `fd571cdc252c24d33a75ed556ee20d9261ef1ad3dbb718d0caf78acecc8253ca` |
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
- SAT Math: run 9, cosine 0.50 (with explanations 0.36, blanked 0.80), 3-shingles 0.16 (blanked 0.32), formula shape 0.75, number set 0.90.

**Numbers and curves (BC).** Each formula was evaluated and compared with the formulas of both sides after a shift, a stretch, a mirror image or an exchange of x and y. Regions were compared by width and height. This gave 835 hits in 60 rows. In unit 8, hits between two plain quadratics were filtered first, because any two of them match after a stretch.

**Figures (BC).** The 40 figures of our rows were compared by their data with the 45 mock figures (`figures/*.fig.yaml`), again with shifts, mirror images and scales. Curves were also compared with the derivative of a mock curve. Reference figures were compared by looking at the pages.

**Answers (BC).** The value of each mock answer was looked for in our keys and explanations.

**Decisive step.** For each of the 174 BC rows, what the learner must see was written down in a few words and compared with the 66 mock units of units 5 and 8, and with other mock units read beside it. 42 rows share a step with a mock question (47 pairs). In 6 of these rows the curve or region is the same too, and those are ADD-01 to ADD-06. In the others the shared step is the method that the skill teaches. For SAT Math the step was compared by form of question, since a template repeats its forms.

**SAT Math, further.** The quadratics of the border, garden and height forms were compared by their coefficients, also mirrored, with those of all mocks and references, and the given lines of the systems by slope and intercept. No match.

**Read.** Every row in full, beside its three nearest reference units and its three nearest mock units, all pairs over a threshold, and the pairs with a shared step. These are 1,598 pairs:

| | Reference | Mock | Over a threshold |
| --- | ---: | ---: | --- |
| BC | 567 | 596 | 103 reference pairs (32 rows), 157 mock pairs (71 rows) |
| SAT Math | 211 | 217 | 25 reference pairs, 55 mock pairs (27 rows together) |
| SAT-RW, new question | 3 | 3 | none |

## 4. Classes

| Class | BC question | BC worked example | SAT Math variant | SAT-RW question | All |
| --- | ---: | ---: | ---: | ---: | ---: |
| none | 41 | 20 | 34 | 1 | 96 |
| theme only | 69 | 36 | 31 | 0 | 136 |
| pattern | 2 | 0 | 0 | 0 | 2 |
| near-copy | 0 | 0 | 0 | 0 | 0 |
| mock spoiler | 5 | 1 | 0 | 0 | 6 |

`pattern` and `mock spoiler` were given by reading. The split of the rest follows the rule of the first audit: `theme only` if a pair is over a threshold or the nearest mock question tests the same skill, otherwise `none`.

## 5. Closest matches by measure

| Measure | Reference: highest | Mocks: highest |
| --- | --- | --- |
| BC, run | 8: `bc-u8-volume-cross-section-s11`, `bc-u8-motion-integral-s09`, 2025 BC question 3 | 16: `bc-u5-graph-connections-s22` and `-s24`, `bc-2-mcq-b-q10` and `bc-3-mcq-a-q21` |
| BC, cosine | 0.60: `bc-u8-area/sheet/more-2`, sample question 10, p. 206 | 0.66: `bc-u8-volume-cross-section-s14`, `bc-2-mcq-a-q23` |
| BC, 3-shingles | 0.11: `bc-u8-motion-integral-s16`, 2024 AB question 2 | 0.28: `bc-u5-graph-connections-s24`, `bc-3-mcq-a-q21` |
| BC, formula with numbers | 0.51: `bc-u5-mvt-s36`, 2026 AB question 6 | 1.00: `bc-u5-evt-critical/sheet/more-2`, `bc-2-mcq-a-q13` |
| SAT Math, run | 7: `sat-m-am-01-t2h-040`, test 9, module 2, question 7 | 14: `sat-m-a-04-t2h-026`, `-030`, `-039` and others, `sat-1-m2-lower-q21` |
| SAT Math, cosine | 0.59: `sat-m-a-04-t2h-010`, test 7, module 1, question 12 | 0.64: `sat-m-am-02-t2m-003`, `sat-1-m2-upper-q05` |

All of these are `theme only`, apart from `-s24`, whose finding is with another mock question. The long runs are standard task wording. Six of the eight finding pairs are below every threshold of section 3, so words alone would have missed them.

## 6. Findings

Paths: `trainer/content/bc/<skill>/items.yaml` or `sheet.yaml`, with the line of the question.

### Mock spoilers

**ADD-01 · strong** · `bc-u8-arc-length/sheet/more-4` (`sheet.yaml`:147) and `bc-3-frq-b-q03/a` (line 21). Both have the curve y = (2/3)x^(3/2) from x = 0. The mock gives the end 3 and asks for the length, 14/3. Ours gives the length 14/3 and asks for the end, 3. Our solution prints the integral of √(1 + x) and its antiderivative, which is the whole working of the mock. Found by the equal answer; run 2, cosine 0.20, below every threshold.

**ADD-02 · strong** · `bc-u8-area-s15` (`items.yaml`:622) and `bc-2-frq-b-q01/a` (line 24). Both use the region between y = x² and y = 4. Ours asks for the level that halves it, and the explanation says "The whole region has area 32/3", which is the mock's answer. Found by the region and the answer; run 3, cosine 0.21, below every threshold.

**ADD-03 · moderate** · `bc-u5-graph-connections-s24` (`items.yaml`:1294) and `bc-4-mcq-a-q18`. Both ask which of four graphs could be the graph of f. In both, f′ is negative, touches 0, is negative again, then crosses to positive, and the right graph (C in both) falls, is level without turning, and falls on to a low point. Our f′ is the derivative of the mock's right graph, moved by 1 and scaled. Wrong graph A is the mock's wrong graph A moved by 1, and wrong graph D is a single dip in both, at another place. The mock gives the signs of f′ in a table, ours gives the graph of f′. Found by the figure data; run 8, cosine 0.35.

**ADD-04 · moderate** · `bc-u8-area-s11` (`items.yaml`:417) and `bc-2-frq-b-q01/a` (line 24). Our key says that the integral of 4 − x² from 0 to 2 is the area bounded by y = x², y = 4 and the y-axis. That is the right half of the mock's region and its integral. The value is not given. This is the match of `bc-u8-area-t1e-001` in BC-02. Found by comparing regions; run 3, cosine 0.28, below every threshold.

**ADD-05 · weak** · `bc-u5-first-derivative-s13` (`items.yaml`:508) and `bc-1-mcq-a-q10`. Our function x/(x² + 4), with its derivative (4 − x²)/(x² + 4)² printed, is the function whose decrease from 2 on the mock needs for the series of n/(n² + 4). Ours says nothing about a series or about absolute convergence. Found by comparing formulas as numbers; number set 1.00, run 2, cosine 0.01.

**ADD-06 · weak** · `bc-u5-implicit-behavior-s11` (`items.yaml`:456) and `bc-4-mcq-a-q28`. Both have the curve x² + xy + y² = 7. Our explanation prints y′ = −(2x + y)/(x + 2y), the first step of the mock. The mock asks for the second derivative at (1, 2), which ours does not touch. This is the curve of BC-08. Found by the formula with numbers (0.58); run 2, cosine 0.13.

### Reference

**ADD-07 · pattern** · `bc-u8-arc-length-s13` (`items.yaml`:560). Source: 2024 BC free response, question 5 part (a), p. 9. Both give a table of values of a derivative and ask for the rate of change, at one input of the table, of the function that measures the length of the graph from 0. The numbers differ, and ours describes the length in words. Found by reading; run 3, cosine 0.20, below every threshold, not among the three nearest by words.

**ADD-08 · pattern, borderline** · `bc-u8-arc-length-s11` (`items.yaml`:468). Source: 2026 BC free response, question 5 part C, p. 8. Both ask for an expression with an integral for the perimeter of a region under one rising curve, closed by the x-axis and a vertical line on the right. The curve and the numbers differ. Found by words as the nearest unit and by reading; run 3, cosine 0.37, below every threshold.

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

## 9. Not covered, limits and state of the repository

- The free-response questions of 2022 and 2023 could not be fetched in the first audit and were not looked for again.
- Reference figures were compared by eye, not by data.
- `strong`, `moderate` and `weak` are judgments. ADD-03, ADD-04 and ADD-08 are the ones another reader might place differently.
- `git status --short` and `git diff --stat b05e43d4a19ef58079a0370830f9bf8ec5dd018a` were empty before the work. After it, they show only `audits/trainer/added.md` and `audits/trainer/added-items.csv`. Scripts and extracted texts stay in `<scratch>`.
