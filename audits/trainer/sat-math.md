# Comparison audit: `sat-math` practice questions (#558)

Read-only audit in a dirty room. The auditor read the published references and our repository, changed no product file and suggests no wording. This report gives facts and classes only. It does not judge whether anything is lawful.

- Commit audited: `c96878dc3c298c4d7594a329d25be78f9b3fa260` (branch `te-train-12`)
- Date: 2026-12-26
- Per-row results: [`sat-math-items.csv`](sat-math-items.csv)

## Result

| Class | Rows | Findings |
|---|---:|---|
| `near-copy` | 0 | none |
| `pattern` | 59 | SAT-MATH-14 to SAT-MATH-16: three template forms, no hand-written question |
| `mock spoiler` | 24 | SAT-MATH-01 to SAT-MATH-13: 3 hand-written questions and 21 template variants |
| `theme only` | 387 | |
| `none` | 1,063 | |
| **Total** | **1,533** | 16 findings, 83 rows |

No question is a near-copy of a reference question, and no question has the same set of numbers as a reference question on the same task. The main result is overlap with our own mock forms: small whole-number equations that a template drew, or a writer chose, are also in a mock.

`sat-m-am-04-s18` beside `sat-4-m1-q02`, the pair with the gate's highest prompt similarity (0.83), was read. It is `theme only`. The two share the stock line "Which expression is equivalent to" and nothing else: ours cubes the monomial (-3x^2), and the mock expands 3(x+4)+2x.

## What was audited

| Kind | Rows | How chosen |
|---|---:|---|
| `authored` | 684 | all hand-written questions |
| `variant` | 610 | 540 sampled + 70 added |
| `worked-example` | 120 | all worked examples and "more" questions in the 20 sheets |
| `sheet-text` | 119 | all key points and traps in the 20 sheets |
| **Total** | **1,533** | |

The bank holds 4,320 variants: 40 for each of 108 template levels (18 skills; `sat-m-pda-06` and `sat-m-pda-07` have none). The sample is the five variants of each level whose ids have the lowest SHA-256. The 70 added rows are variants outside that sample that belong to a finding. They were found by the searches over the whole bank described below, so the class counts for variants are not an estimate of a rate.

Compared against:

- 330 mock questions: the math sections of `items/sat/sat-1` to `sat-5`, 66 for each form, including both second modules.
- 452 reference units: 20 sample math questions in the assessment framework (printed pages 81 to 101) and 432 questions in eight practice tests (54 each).

## References

All files are from `https://satsuite.collegeboard.org/media/pdf/`, fetched without a login on 2026-12-26 with HTTP status 200.

| Document | File | SHA-256 |
|---|---|---|
| Assessment framework | `assessment-framework-for-digital-sat-suite.pdf` | `e1238b7840eb4c9af93a20e1bc415eafbf316b6a8adc6c131df5345ddca9549b` |
| Practice test 4, questions | `sat-practice-test-4-digital.pdf` | `5d4a55e241f46beec90c6f273c346be6b6d5231127d73068083d881aa2a37d7a` |
| Practice test 4, answers | `sat-practice-test-4-answers-digital.pdf` | `ee2ed6b3a5d77994b6e6ad460137f6959c5b142695ae20e0bb28089171649b56` |
| Practice test 5, questions | `sat-practice-test-5-digital.pdf` | `1dc2a1f5cbae120433b84417306d68b4f1917f5a0283838f95aad145a86d269f` |
| Practice test 5, answers | `sat-practice-test-5-answers-digital.pdf` | `5d2c03b2b32713c7aad5e209947b48eee9e0e012297f178df8ce01058fb1f006` |
| Practice test 6, questions | `sat-practice-test-6-digital.pdf` | `8875ed0d09ae88a42aa7464897c10adc1ac5a1d90eb3f72c59de7d9926860cb4` |
| Practice test 6, answers | `sat-practice-test-6-answers-digital.pdf` | `23d75907303981196f06d0abb22f46388271d4f163cd84fa54898e10855c7806` |
| Practice test 7, questions | `sat-practice-test-7-digital.pdf` | `143e32c84c0ab481e21d5736763b6504fadbb4067fcb381520816c179c9257a0` |
| Practice test 7, answers | `sat-practice-test-7-answers-digital.pdf` | `8e3ab9aae3020e98efecbc74e192c861eb4ef95b81255f83996d3113bf6f317d` |
| Practice test 8, questions | `sat-practice-test-8-digital.pdf` | `b1599121d38fd6f1f3207774c4bad4d73aceac43dd46ad3dd95f08c60f145b63` |
| Practice test 8, answers | `sat-practice-test-8-answers-digital.pdf` | `bdfd870bbf13da9d01bffcf2f6a0738e6c9c397193ae8733087ca57e2f1401cc` |
| Practice test 9, questions | `sat-practice-test-9-digital.pdf` | `ff929c946ebfa8d8d7f199e52e1eb12d7cf7d68256b894846725df0da87a6d69` |
| Practice test 9, answers | `sat-practice-test-9-answers-digital.pdf` | `5c06af4bd2379763fbaabdae16f9cd03e14cabc7ee041131ba6b2837f5bf4696` |
| Practice test 10, questions | `sat-practice-test-10-digital.pdf` | `4dda8203caba0f4a377f6b0ff72b194799483cd39e3145e96f68dfc872d1cc2c` |
| Practice test 10, answers | `sat-practice-test-10-answers-digital.pdf` | `50ef64c8c9dd47e63eef7a247ef09f258451dabd68e93ea2f0dca5674f5f2d6f` |
| Practice test 11, questions | `sat-practice-test-11-digital.pdf` | `c5376d25a691f6774fa328a83516c068c226b33e3683055a0873e2fb7b0bd428` |
| Practice test 11, answers | `sat-practice-test-11-answers-digital.pdf` | `049ecb1ea0fe13557964803a724b279f58243bd8ada18c0d794654c54a86ea4d` |

Not obtained: practice tests 1, 2 and 3 (the addresses tried returned a web page, not a PDF) and practice test 12 (HTTP 404). Nothing was sought from a question bank, a site with a login or a third party. The files, extracted text and scripts are in `<scratch>` and not in the repository.

## Method

### 1. Measurements

Each of the 1,533 rows was compared with each of the 782 units. For each pair:

| Measure | What it compares | Read when at least |
|---|---|---|
| run | longest shared run of words, over question, choices and explanation; runs of 8 or more listed | 9 words |
| cos | TF-IDF cosine over content words of question and choices | 0.50 |
| fcos | the same, over question, choices, feedback and explanation | 0.36 |
| s3 | shared 3-word shingles (Jaccard) | 0.16 |
| mcos, ms3 | cos and s3 with numbers and names blanked | 0.80, 0.32 |
| form | shared formula shapes, with numbers and letters blanked (Jaccard) | 0.75, with one long shape shared |
| nums | shared numbers, weighted so that rare numbers count more | 0.90, with three numbers shared |

The "nearest" unit in the CSV is the pair with the highest combined score: the largest ratio of a measure to its threshold, plus 0.15 times the sum of the ratios for cos, mcos, fcos, nums and ms3. The combined score only orders the pairs.

### 2. Searches over the whole bank

The wording measures cannot see one equation in two different stories. Three more searches therefore ran over all 4,320 variants and all 923 other rows, against the 782 units:

1. **Same numbers or same equation string**, with the answer included, then again loosely (at least 60% to 75% of the unit's numbers shared).
2. **Same normal form.** Each quadratic was reduced to x^2 + px + q, also when it came from a system or stood only in an explanation. Lines, crossing points and circles were reduced too, and left-right mirror images were included.
3. **Same right triangle.** Whole-number side triples in a question, answer or explanation, for the geometry skills and `sat-m-am-02`.

### 3. Reading

| Set | Pairs | Rows |
|---|---:|---:|
| Over at least one threshold | 2,927 | 590 |
| Added so that each skill has its ten nearest, on each side | 73 | 45 |
| Random sample below every threshold (`random.Random(558)`, from the 828 rows with no selected pair) | 120 | 60 |
| Rows singled out by the searches or by hand | 12 | 12 |
| Variants added for findings | 70 | 70 |
| **Read** | **3,202** | **777** |

`read` is `yes` in the CSV for these 777 rows. Groups of variants that differ only in their numbers were read as a group, with one printed in full. In addition, every hand-written question, worked example and sheet text was read once beside the full list of mock questions for its skill and the reference questions nearest to that skill. Rows seen only that way are marked `no`.

**Below the thresholds.** The random sample contained no finding. The searches did find real matches that the wording thresholds had missed, among them the hand-written `sat-m-gt-04-s24` and the sampled variant `sat-m-am-01-t2h-021`. The searches have no wording threshold at all, and they served as the lowered threshold. Their hits were read, with variants of one level grouped. For the loose number search, that means the five closest groups for each unit.

### 4. Classes

- `none` or `theme only`: a read row is `theme only` when a pair with a question on the same skill passed a wording or formula threshold, or when the reader noted the same kind of task or story. Otherwise it is `none`. Unread rows are `none`.
- `pattern`: repeats a choice particular to a source question that the course does not dictate.
- `mock spoiler`: the mock's own equation, figure or data (or its mirror image) is in our question or printed explanation, and with it the mock's answer or its decisive step. The same method with other numbers is not a spoiler.

## Findings: overlap with our mock questions

The mock files are at `items/sat/sat-<n>/<mock id>.yaml`. Template files are in `tools/apcy/trainer/templates/sat_math/`. "Run" and "cos" are the highest for the finding. The strength is the auditor's own judgement.

| Finding | Our item | Mock question | Run | Cos | Strength |
|---|---|---|---:|---:|---|
| SAT-MATH-01 | `sat-m-am-01-t1h-010`, `-038`, `-040` (`m_am_01.py:338`) | `sat-1-m2-lower-q22` | 9 | 0.47 | strong |
| SAT-MATH-02 | `sat-m-am-03-s02` (`trainer/content/sat-math/sat-m-am-03/items.yaml:61`) | `sat-3-m1-q02` | 5 | 0.18 | strong |
| SAT-MATH-03 | `sat-m-am-02-t1e-017` (`m_am_02.py:111`) | `sat-3-m1-q12` | 4 | 0.58 | strong |
| SAT-MATH-04 | `sat-m-am-02-t1m-025` (`m_am_02.py:171`) | `sat-4-m2-upper-q07` | 7 | 0.15 | strong |
| SAT-MATH-05 | `sat-m-am-02-t1h-019` (`m_am_02.py:423`), `-030`, `-040` (`m_am_02.py:381`) | `sat-4-m1-q08` | 4 | 0.27 | strong |
| SAT-MATH-06 | `sat-m-am-02-t2m-003`, `-015`, `-027`, `-040` (`m_am_02.py:625`); `sat-m-am-02-t1h-028` (`:423`), `-037` (`:381`) | `sat-2-m1-q15` | 6 | 0.18 | strong |
| SAT-MATH-07 | `sat-m-am-04-t2e-022` (`m_am_04.py:475`); `sat-m-am-02-t1h-020` (`m_am_02.py:423`) | `sat-1-m2-lower-q10` | 6 | 0.67 | strong; `t1h-020` weaker |
| SAT-MATH-08 | `sat-m-gt-04-s10` (`trainer/content/sat-math/sat-m-gt-04/items.yaml:218`) | `sat-2-m2-lower-q14` | 7 | 0.44 | strong |
| SAT-MATH-09 | `sat-m-gt-04-s24` (`trainer/content/sat-math/sat-m-gt-04/items.yaml:827`) | `sat-2-m2-upper-q14` | 3 | 0.29 | medium |
| SAT-MATH-10 | `sat-m-gt-04-t1h-022` (`m_gt_04.py:307`) | `sat-1-m2-lower-q20` | 10 | 0.72 | medium |
| SAT-MATH-11 | `sat-m-gt-03-t2m-025` (`m_gt_03.py:664`) | `sat-1-m2-lower-q14` | 6 | 0.51 | weak |
| SAT-MATH-12 | `sat-m-gt-03-t1e-028`, `-029` (`m_gt_03.py:99`) | `sat-2-m2-upper-q09` | 3 | 0.37 | weak |
| SAT-MATH-13 | `sat-m-a-03-t1m-001` (`m_a_03.py:347`) | `sat-1-m1-q07` | 6 | 0.74 | weak |

What is alike:

- **SAT-MATH-01.** `-010` and the mock describe the same parabola (zeros -6 and 2, through (0, -36)), ask for its minimum and have the answer -48. `-040` is its left-right mirror image, with the same answer. `-038` is the same parabola upside down, with the answer 48.
- **SAT-MATH-02.** Both use the system y = x^2, y = 2x + 3. Ours asks for the negative x (-1) and the mock for the rightmost x (3). Our explanation says "The roots are 3 and −1".
- **SAT-MATH-03.** Both use (x - 2)^2 = 49. Ours asks for the positive solution, the mock for the greater one. Both answers are 9.
- **SAT-MATH-04.** Ours asks for the solution set of x^2 - 2x - 15 = 0, which is {-3, 5}. The mock asks for the positive x with x^2 = 2x + 15, which is 5.
- **SAT-MATH-05.** The mock asks for the greater solution of x^2 - 13x + 36 = 0, which is 9. Our three explanations print this equation and its roots 4 and 9. In `-019` the answer is also 9.
- **SAT-MATH-06.** The mock asks for the positive x-intercept of y = x^2 - 6x - 7, which is 7. The four height questions use h = -5t^2 + 30t + 35, print t^2 - 6t - 7 = 0 and have the answer 7. The two others print x^2 - 6x - 7 = 0 and its roots 7 and -1.
- **SAT-MATH-07.** The mock asks for the factors of x^2 - 5x - 24. `-t2e-022` divides this expression by x + 3, and its explanation prints (x + 3)(x - 8). `-t1h-020` prints x^2 - 5x - 24 = 0 and its roots 8 and -3.
- **SAT-MATH-08.** Both show two circles that touch from outside with centers 10 apart, give one radius and ask for the other. Ours gives 7 and asks for 3; the mock gives 3 and asks for 7.
- **SAT-MATH-09.** The mock has radius 10 and chord 12 and asks for the distance from the center, 8. Ours has radius 10 and chords 16 and 12, and its explanation prints the distance 8 for the chord of 12 as a step.
- **SAT-MATH-10.** Ours is x^2 + y^2 - 12x - 4y = -15 and the mock is the same with +4y. Our explanation prints (x - 6)^2 + (y - 2)^2 = 25. The mock's radius (5) and center x-coordinate (6) are the same, and its center y-coordinate is the opposite (-2).
- **SAT-MATH-11.** Both have a triangle with the right angle at C, sin A = 5/13 (the mock gives AB = 13 and BC = 5) and ask for tan A, 5/12. The 5-12-13 triangle is very common.
- **SAT-MATH-12.** Both use the right triangle with sides 27, 120 and 123. The mock gives tan = 9/40 and hypotenuse 123 and has the answer 27. Our `-029` gives 123 and 27 and has the answer 120; `-028` gives 27 and 120 and has the answer 123.
- **SAT-MATH-13.** Both have the line y = -2x + 11 as the correct choice, through (3, 5). The mock gives the slope -2, and ours has the reader compute it from a second point.

## Findings: patterns shared with the reference

These are forms of a template, not single questions. In each, our numbers differ from the source's. The class rests on the form alone.

| Finding | Our item | Source location | Run | Cos | What is alike |
|---|---|---|---:|---:|---|
| SAT-MATH-14 | `sat-m-am-02-t2m`, 16 of 40 variants (`m_am_02.py:660`) | Test 11, module 1, question 21 (printed p. 37, PDF p. 39); test 7, module 2, question 20 (printed p. 46, PDF p. 48) | 9 | 0.52 | A quadratic is given, its solutions are shown as one fraction with an unknown constant under the root, and that constant is asked. |
| SAT-MATH-15 | `sat-m-am-01-t2h`, 18 of 40 variants (`m_am_01.py:744`) | Test 5, module 2, question 25 (printed p. 48, PDF p. 50); related: test 4, module 2, question 23 (printed p. 45) | 9 | 0.28 | An exponential model is given in one time unit, and the length of one growth step is asked as an unknown number of another unit. Borderline. |
| SAT-MATH-16 | `sat-m-a-04-t2h`, 25 of 40 variants (`m_a_04.py:732`) | Test 9, module 1, question 19 (printed p. 35, PDF p. 37); test 6, module 2, question 27 (printed p. 50, PDF p. 52) | 14 | 0.46 | The first equation has y-terms on both sides, and an unknown coefficient in the second is asked from the number of solutions. Borderline: the 14-word run is standard wording. |

Variants:

- SAT-MATH-14: 001, 004, 007, 008, 009, 013, 014, 024, 026, 030 to 035, 037.
- SAT-MATH-15: 002, 004, 007, 009, 012 to 016, 018, 021, 023, 025, 027, 029, 034, 035, 040.
- SAT-MATH-16: 001, 004 to 012, 014, 015, 018, 023 to 027, 030 to 032, 036 to 039.

Each form is in two published tests (for SAT-MATH-15 the second is only related), which makes it less particular to one question. It was still reported because the skill can be tested without the form.

## Closest pairs by measure

Among the 1,463 rows chosen in advance. Runs of 8 or more words occur 1,472 times but are only 225 different strings, all standard wording of tasks or figure descriptions.

| Measure | Nearest to a reference | Nearest to a mock |
|---|---|---|
| run | `sat-m-a-02-t2h-007` and test 6, module 1, question 26: 15 | `sat-m-pda-01-s12` and `sat-1-m2-lower-q03`: 20 (figure description) |
| cos | `sat-m-a-03-t1m-027` and test 5, module 2, question 13: 0.92 | `sat-m-a-01#worked-1` and `sat-4-m2-lower-q21`: 0.90 |
| fcos | `sat-m-a-03#more-1` and test 8, module 1, question 10: 0.54 | `sat-m-a-04-s11` and `sat-1-m1-q13`: 0.63 |
| s3 | `sat-m-a-02-s05` and test 8, module 2, question 7: 0.52 | `sat-m-a-03-s29` and `sat-1-m1-q18`: 0.39 |

The blanked measures, number sets and formula shapes reach 1.00 for many very short questions. All the pairs in this table are `theme only` or `none`.

## Close pairs judged `theme only`

- **Same task as a mock, other numbers:** `sat-m-a-03-s29` and `sat-1-m1-q18` (perpendicular line, then x-intercept); `sat-m-a-04-s05` and `sat-1-m1-q22`; `sat-m-am-02-s27` and `sat-5-m2-lower-q16`; `sat-m-gt-04-s30` and `sat-1-m2-lower-q20`; `sat-m-gt-03-s02` and `sat-5-m2-upper-q14`; `sat-m-gt-01-s01` and `sat-1-m1-q04`; `sat-m-am-04-s24` and `sat-2-m2-lower-q07`; the area form of `sat-m-gt-02-t2h` and `sat-1-m2-upper-q09`.
- **Same kind of story as a mock, other numbers:** the rug form of `sat-m-am-02-t2m` and `sat-1-m1-q06`; the height form and `sat-1-m2-upper-q05`.
- **One shared equation or triangle that does not give the mock's answer:** `sat-m-am-02-t2m-012` and `-025` print t^2 - 2t - 3 = 0, which the system in `sat-3-m1-q02` leads to; `sat-m-am-04-t1e-008` factors x^2 - 4x - 5, which the system in `sat-1-m1-q08` leads to; `sat-m-a-04-s17` and `sat-4-m1-q01` share 3x + y = 17; `sat-m-am-01#worked-2` and `sat-4-m1-q17` share a parabola; `sat-m-gt-03-t2m-013` and `sat-3-m1-q19` share the 7-24-25 triangle. A stricter reader could call some of these weak spoilers.
- **Near a reference:** `sat-m-am-03-s05` and test 5, module 1, question 13; the budget form of `sat-m-a-05-t2h` and test 8, module 1, question 21; `sat-m-am-01-s10` and test 11, module 2, question 22; `sat-m-pda-03-s02` and test 9, module 2, question 17; `sat-m-gt-02-s14` and framework sample 17. In each, the task is a standard one and the story or numbers differ.

## Not covered

- Practice tests 1, 2, 3 and 12, and any question that is only in a login service or an app.
- Of the 4,320 variants, 3,710 went through the three searches only, not the wording measures.
- Reference figures were compared through the text in the PDF. Graphs and some formulas, mostly fractions and roots, are extracted badly, so a match that is only in a picture could be missed. The reference pages named in the findings were located in the PDFs.
- Mock figures were compared through their text descriptions, not as drawings.
- The search for equal quadratics covers whole equations in x or t. An equation written in words was found only if its numbers matched.

## State of the repository

Before the audit, `git status --short` was empty at the audited commit. After it, only the two files of this audit under `audits/trainer/` differ from `c96878dc3`, by `git status --short` and `git diff --stat c96878dc3`. The test suite was not run.
