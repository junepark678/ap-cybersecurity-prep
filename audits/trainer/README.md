# Comparison of the Trainer's material (#558, #626)

Four auditors compared the practice material at `c96878dc3c298c4d7594a329d25be78f9b3fa260` with the published reference of its program and with our own 15 mock forms. Each was a fresh Claude Opus 5.6 session in the dirty room that had written none of the material. They changed nothing outside this folder.

| Program | Report | Rows measured | Pairs read | Near-copy | Pattern | Mock spoiler |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Cybersecurity | [cy.md](cy.md) | 1,635 | 1,128 | 0 | 2 findings | 14 findings |
| Calculus BC | [bc.md](bc.md) | 3,877 | about 13,100 | 0 | 1 finding | 19 findings |
| SAT Reading and Writing | [sat-rw.md](sat-rw.md) | 1,360 | 875 | 0 | 0 | 1 finding |
| SAT Math | [sat-math.md](sat-math.md) | 1,533 | 3,202 | 0 | 3 findings | 13 findings |

The rows include every hand-written question, worked example and study sheet, and at least five variants of every template level. The questions of #623 and every text replaced since were written later: see [Material added afterwards](#material-added-afterwards-626).

## Rulings

The orchestrator read the findings beside our own texts and decided each one. A clean-room author who replaces a question gets its id and a neutral reason, and does not open this folder.

**Rule used.** A practice question is replaced or withdrawn when it repeats a choice particular to one published question, or when a learner who did it would know one particular mock answer or its decisive step. A question stays when what it shares is what every course teaches: a definition, the standard first example of a rule, or a method on other numbers.

A template variant costs nothing to withdraw, since the learner has its many sisters. So a variant is also withdrawn on a weaker match, when it uses the curve, triangle or line of the mock question itself.

| Finding | Ruling |
| --- | --- |
| CY-01, CY-02 | replace |
| CY-03, CY-04, CY-05, CY-06, CY-07, CY-08, CY-10, CY-12, CY-13 | replace |
| CY-11 | replace the fifth case of the list |
| CY-09 | withdraw `cy-5-5-d03` from the Trainer and write another question. The topic drill it comes from stays in the study kit, whose own audit covered it |
| CY-14 | replace: the scene is the same, not only the options |
| CY-15 | keep: telling two programs on one port apart is what application filtering is for |
| CY-16 | keep: the two ask different questions and have different answers |
| BC-01 | replace the worked example, withdraw `bc-u9-polar-area-t2h-012` |
| BC-02 | replace `bc-u8-area-s04`, withdraw `bc-u8-area-t1e-001` and `-t1e-024` |
| BC-03, BC-04, BC-05, BC-06, BC-17 | replace |
| BC-07 | keep: the series of 1/(n ln n) is the standard example for this test, and the course expects it to be known |
| BC-08 | withdraw the four variants |
| BC-09 | withdraw `bc-u9-polar-area-between-t1e-035` |
| BC-10 | withdraw the four variants |
| BC-11 | withdraw `bc-u8-volume-revolution-t2m-029` |
| BC-12 | keep: another interval, another question and other values. The areas must be worked out again |
| BC-13 | change the starting point: the field is another one, but the start and the conclusion are the same |
| BC-14, BC-15 | withdraw the ten variants. Keep `bc-u9-parametric-arc-length-s14`: a standard curve over another interval, where the learner still has to differentiate, simplify and integrate |
| BC-16 | withdraw `bc-u10-alt-error-t2h-022`, whose value is the mock's answer |
| BC-18 | withdraw the two variants |
| BC-19, BC-20 | keep: facts that the course teaches |
| SAT-RW-01 | replace |
| SAT-RW, question lines (section 7 of the report) | rewrite in our own words, as #517 did for the mock forms |
| SAT-MATH-01, -03 to -07, -10 to -13 | withdraw the 21 variants |
| SAT-MATH-02, SAT-MATH-08, SAT-MATH-09 | replace |
| SAT-MATH-14, SAT-MATH-15, SAT-MATH-16 | replace the three template forms |

## Second search

A fresh Claude Fable 5.2 session reviewed the four reports, agreed with every finding it opened, found no text of a reference in them, and searched 1,427 mock questions and free-response parts again with other methods: by the decisive step in Cybersecurity, and by comparing formulas as numbers in mathematics. It found two more matches and named some pairs that needed a ruling.

| Our item | Mock question | Ruling |
| --- | --- | --- |
| `cy-1-1-s39` | `exam-3-q27` | mock spoiler, replace: one shared password, a code given away for the harmless service only, likelihood and impact rated for each |
| `bc-u8-arc-length-t1m-035` | `bc-3-frq-b-q03/a` | mock spoiler, withdraw: the mock's curve moved by one, with the same length |
| `cy-3-4` sheet, `more` example 5 | `exam-2-q54` | keep: that a TCP rule does not stop UDP is course content, and the mock turns on address ranges as well |
| `cy-5-4-s32` | `exam-4-q47` | keep: half of all keys on average is the definition, and the two go in opposite directions |
| `cy-5-2-s39` | `exam-3-q19` | keep: one permission mode, asked about in different ways |
| the `bc-u3-implicit-t2h` family | `bc-1-frq-b-q02` | keep: a general conic with another constant |
| `bc-u4-related-rates-t1m-012`, `-017`, `-038` | `bc-3-frq-b-q02` | keep: a 3-4-5 ladder with other rates and other answers |

Not covered by either search: Cybersecurity variants one by one, matches of Cybersecurity questions across topics beyond the first audit's, and mock questions that exist only as a graph or a table, which were compared by their answers and numbers.

## Material added afterwards (#626)

A fifth auditor, a fresh Claude Opus 5.6 session under the same rules, compared the 265 questions, worked examples and variants that were new or changed after the first audit: [added.md](added.md). It read 2,097 pairs and found no near-copy. Each text that replaced a finding was compared again, so there were five batches. In the current material no finding is left.

| Finding | Ruling |
| --- | --- |
| ADD-01 to ADD-08 | replace. The texts were not released yet, so the two weak matches (ADD-05, ADD-06) and the borderline one (ADD-08) were replaced as well |
| ADD-09, ADD-12, ADD-13 | all three are the question `bc-u5-graph-connections-s24`, as ADD-03 was. Other numbers led to another match each time, so the question got another idea: a derivative that stays above the axis |
| ADD-10 | replace the curve |
| ADD-11 | other numbers |
| what remains of ADD-08 | keep: an expression for a perimeter is a kind of task. The region, the curve and the numbers are others |
| `bc-u5-graph-connections-s24` and sample question 7, p. 205 | keep: both graphs of a derivative turn at 2 and at 5, but one is the other upside down, and the published question asks about crossings, which ours does not have |
| `cy-2-2-s16`, `cy-2-1/sheet/more-4`, `cy-1-3/sheet/more-4` | keep: the answer or the setting is shared, the reasoning that leads to it is not |
| the other rows of section 8 | keep: they share course content, or a method on other numbers |

## Integrity

SHA-256 of each file as its auditor pushed it:

| File | SHA-256 |
| --- | --- |
| `added.md` | `6f7379e20ca70de27bb957277d2fb354bc338345ab6f3c82f8cac7b0411176f3` |
| `added-items.csv` | `bdc1b3d4529a3bbbc5d56f554b700f5d0dde72a70e4a8c6e129702283bf4f9d3` |
| `bc.md` | `f8100b8c5bf1b977d35e3b293ffbfd4b9f144a973945478a7a7c32c6860203b5` |
| `bc-items.csv` | `19761bfcd552cad307efe8631f6431e073492f7ca9243c1631081e3146846bf0` |
| `cy.md` | `7fead1d0455cbdaffa369ae13ac97f85f83049ed75655ece3a958322db2ba1d6` |
| `cy-items.csv` | `53cbc96168f9af566e8ad9007f2c39c072dca115726bab24075927a2998aa268` |
| `sat-math.md` | `f35802ac26c4d03902f72044608d97c6be57b57ebd479623caff140fb2c124ca` |
| `sat-math-items.csv` | `573f196c2b9b67a8208eae28fc904df8b0f7cc25d3af18df8903ccec8fb28596` |
| `sat-rw.md` | `68dec61de6c2c4d2de7dffa1a40eb7014fd2bf519b2ddff112258a510404c8a1` |
| `sat-rw-items.csv` | `15e4d9bf870334c6c43ddbd23f8e8f16974e890b021ac572362f1a18f4f17f5f` |
