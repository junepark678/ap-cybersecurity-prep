# Trainer audit: SAT Reading and Writing (`sat-rw`)

Issue #558. Read-only comparison of the hand-written practice material with the published reference and with our own mock forms. Dirty room. Date: 2026-12-26.

The row table is [sat-rw-items.csv](sat-rw-items.csv), 1,360 rows. It is part of this report.

**Result.** No near-copy and no pattern was found against the published reference. One mock spoiler was found, SAT-RW-01. One cross-cutting fact about shared question directions is left to the owner (section 7). This report gives facts and classes only. It does not judge whether anything is lawful.

## 1. What was audited

Commit `c96878dc3c298c4d7594a329d25be78f9b3fa260`, branch `tr0-3-audit-sat-rw`.

| Material | Location | Rows |
| --- | --- | --- |
| Hand-written questions | `trainer/content/sat-rw/<skill>/items.yaml` | 1,230 |
| Worked examples, with those under `more` | `trainer/content/sat-rw/<skill>/sheet.yaml` | 60 |
| Key ideas (30) and trap notes (40) | the same sheets | 70 |
| Template variants | the program has no templates | 0 |
| **Total** | | **1,360** |

`sat-rw-c-01` has 150 questions. The other nine skills have 120 each. Every sheet has 6 worked examples, 3 key ideas and 4 trap notes. The loader gives 1,230 questions and no variant.

The feedback of every option and the explanation were measured with their question.

| Compared with | Units |
| --- | --- |
| Paper practice tests 4 to 11: 8 tests, 2 modules, 33 questions each, with the published explanations | 528 |
| Sample questions of the assessment framework | 16 |
| **Reference units** | **544** |
| Reading and Writing questions of our mock forms `sat-1` to `sat-5` (81 each) | **405** |

## 2. References

All were fetched on 2026-12-26 with plain `curl -L` from `https://satsuite.collegeboard.org/media/pdf/`. They are kept in `<scratch>/pdf/`, outside the repository.

| File | SHA-256 |
| --- | --- |
| `assessment-framework-for-digital-sat-suite.pdf` | `e1238b7840eb4c9af93a20e1bc415eafbf316b6a8adc6c131df5345ddca9549b` |
| `sat-practice-test-4-digital.pdf` | `5d4a55e241f46beec90c6f273c346be6b6d5231127d73068083d881aa2a37d7a` |
| `sat-practice-test-5-digital.pdf` | `1dc2a1f5cbae120433b84417306d68b4f1917f5a0283838f95aad145a86d269f` |
| `sat-practice-test-6-digital.pdf` | `8875ed0d09ae88a42aa7464897c10adc1ac5a1d90eb3f72c59de7d9926860cb4` |
| `sat-practice-test-7-digital.pdf` | `143e32c84c0ab481e21d5736763b6504fadbb4067fcb381520816c179c9257a0` |
| `sat-practice-test-8-digital.pdf` | `b1599121d38fd6f1f3207774c4bad4d73aceac43dd46ad3dd95f08c60f145b63` |
| `sat-practice-test-9-digital.pdf` | `ff929c946ebfa8d8d7f199e52e1eb12d7cf7d68256b894846725df0da87a6d69` |
| `sat-practice-test-10-digital.pdf` | `4dda8203caba0f4a377f6b0ff72b194799483cd39e3145e96f68dfc872d1cc2c` |
| `sat-practice-test-11-digital.pdf` | `c5376d25a691f6774fa328a83516c068c226b33e3683055a0873e2fb7b0bd428` |
| `sat-practice-test-4-answers-digital.pdf` | `ee2ed6b3a5d77994b6e6ad460137f6959c5b142695ae20e0bb28089171649b56` |
| `sat-practice-test-5-answers-digital.pdf` | `5d2c03b2b32713c7aad5e209947b48eee9e0e012297f178df8ce01058fb1f006` |
| `sat-practice-test-6-answers-digital.pdf` | `23d75907303981196f06d0abb22f46388271d4f163cd84fa54898e10855c7806` |
| `sat-practice-test-7-answers-digital.pdf` | `8e3ab9aae3020e98efecbc74e192c861eb4ef95b81255f83996d3113bf6f317d` |
| `sat-practice-test-8-answers-digital.pdf` | `bdfd870bbf13da9d01bffcf2f6a0738e6c9c397193ae8733087ca57e2f1401cc` |
| `sat-practice-test-9-answers-digital.pdf` | `5c06af4bd2379763fbaabdae16f9cd03e14cabc7ee041131ba6b2837f5bf4696` |
| `sat-practice-test-10-answers-digital.pdf` | `50ef64c8c9dd47e63eef7a247ef09f258451dabd68e93ea2f0dca5674f5f2d6f` |
| `sat-practice-test-11-answers-digital.pdf` | `049ecb1ea0fe13557964803a724b279f58243bd8ada18c0d794654c54a86ea4d` |

**Not fetched:** paper practice tests 1, 2 and 3. The address in the form above returned a web page, not a PDF, and the form without `-digital` returned 404. No login, question bank or third-party copy was used.

Names of reference units: `pt6-m1-q29` is practice test 6, Reading and Writing module 1, question 29. `fw-01` to `fw-16` are the framework's sample questions in page order, on printed pages 52, 53, 54, 55, 56, 58, 59, 60, 61, 62, 63, 65, 66, 67, 68 and 152. Page numbers in this report are printed pages.

## 3. Method

Every row was measured against every one of the 544 reference units and 405 mock questions. "Text" below is the passage and the options. "Full text" adds the question line, the explanation and the option feedback. The standard sentence that opens every student-notes question was removed first, because all 120 `e-01` questions share it.

| Measure | Definition | Read at or above: reference | Read at or above: mock |
| --- | --- | --- | --- |
| Run | longest common run of words in the text (runs under 4 words are recorded as 0) | 6 | 6 |
| Cosine | TF-IDF over words, light stemming, words in more than 15% of units dropped | 0.20 | 0.24 |
| Full cosine | the same on the full text | 0.20 | 0.24 |
| Masked cosine | the same on the text with names and numbers blanked | 0.24 | 0.26 |
| Shingles | 3-word shingle overlap (Jaccard) over content words | 0.024 | 0.012 |
| Masked shingles | the same with names and numbers blanked | 0.050 | 0.038 |
| Meaning | cosine of `bge-small-en-v1.5` embeddings of passage and correct answer | 0.75 | 0.79 |
| Options | number of identical options | 3 | 3 |
| Names | shared rare people, places and works | 2 | 2 |
| Numbers | shared numbers of two or more digits | 4 | 4 |

The gate in `tools/apcy/dupes/trainer.py` uses shingle overlap only, with much higher limits (0.5 and 0.7). The meaning, option, name and number measures look for what it cannot see: a retold passage, the same exhibit, the same set of options.

**Pairs read side by side: 875** (440 with a reference unit, 435 with a mock question), on 460 rows.

| Why it was read | Pairs |
| --- | --- |
| Over a threshold on any measure (211 rows) | 379 |
| Nearest pairs of each skill on each side: the ten highest by cosine and the five highest by meaning, where not already counted | 186 |
| Very similar correct answers, or the same one-word answer in `c-01` | 84 |
| Random sample below every threshold: seed 558, 60 of 1,093 rows, their nearest units | 213 |
| A word we test in `c-01` is the answer of the other question | 2 |
| Selected in a first run, before a parsing fix changed the measures | 11 |

**What the sample says.** The 60 rows below every threshold gave no pair above `theme only`, so the thresholds were not lowered. By the usual rule of three, a sample with no hit in 60 is compatible with up to about 5% missed rows. It does not prove that nothing was missed.

SAT-RW-01 itself was caught by one measure only (full cosine 0.248 against a limit of 0.24). For that reason the word lists of `c-01` were then checked directly: every tested word and every one-word answer against every tested word and one-word answer of the mocks and references. This found no second spoiler, only the borderline pair in section 7.

## 4. Classes

| Class | Pairs with a reference | Pairs with a mock | All pairs |
| --- | --- | --- | --- |
| none | 343 | 345 | 688 |
| theme only | 97 | 89 | 186 |
| pattern | 0 | 0 | 0 |
| near-copy | 0 | 0 | 0 |
| mock spoiler | – | 1 | 1 |

By row, with the highest class among the pairs read:

| Skill | Rows | Not read | none | theme only | mock spoiler |
| --- | --- | --- | --- | --- | --- |
| `sat-rw-c-01` | 163 | 113 | 35 | 14 | 1 |
| `sat-rw-c-02` | 133 | 77 | 51 | 5 | 0 |
| `sat-rw-c-03` | 133 | 90 | 37 | 6 | 0 |
| `sat-rw-e-01` | 133 | 103 | 21 | 9 | 0 |
| `sat-rw-e-02` | 133 | 73 | 36 | 24 | 0 |
| `sat-rw-i-01` | 133 | 103 | 27 | 3 | 0 |
| `sat-rw-i-02` | 133 | 91 | 36 | 6 | 0 |
| `sat-rw-i-03` | 133 | 78 | 47 | 8 | 0 |
| `sat-rw-s-01` | 133 | 97 | 33 | 3 | 0 |
| `sat-rw-s-02` | 133 | 75 | 23 | 35 | 0 |
| **All** | **1,360** | **900** | **346** | **113** | **1** |

Most `theme only` pairs are questions that offer the same three or four standard options: the forms of one common verb, "its" and "their", or common transition words. The passages and sentences differ.

**How to read the table file.** The nearest units are chosen by cosine, and the run and cosine given are those of that pair. `read` is "yes" if any pair of the row was read. `class` is the highest class among them, or `not read`. `classed_against` names the unit that decided a class above `none`. It can differ from the nearest unit.

## 5. Closest matches by measure

| Measure | Highest against the reference | Highest against the mocks |
| --- | --- | --- |
| Run in the text | 7 words: `e-02-s77` with `pt11-m1-q28` (a row of transition options) and `i-03-sheet-more-2` with `pt6-m1-q13` (words of a question direction) | 6 words, six rows, all everyday phrases |
| Cosine | 0.388, `e-01-s110` with `pt6-m1-q29` | 0.410, `e-01-s14` with `sat-5-r2-lower-q22` |
| Masked cosine | 0.319 | 0.465, the same pair |
| Shingles, plain and masked | 0.016 and 0.083 | 0.018 and 0.059 |
| Meaning | 0.905, `e-01-s110` with `pt6-m1-q29` | 0.886, `e-01-s23` with `sat-1-r2-upper-q09` |

Longest run in the text, by row:

| Words | Under 4 | 4 | 5 | 6 | 7 | 8 or more |
| --- | --- | --- | --- | --- | --- | --- |
| Rows, against the reference | 1,063 | 247 | 44 | 4 | 2 | 0 |
| Rows, against the mocks | 1,072 | 258 | 24 | 6 | 0 | 0 |

Runs of 8 or more words occur only in the full text. Every one is a question direction (section 7), sometimes with a few words next to it. None comes from a passage, an option or an exhibit alone.

Nearest pairs with the reference. All are `theme only`, except the last.

| Our row | Reference | Cosine | Meaning | What is alike, and what is not |
| --- | --- | --- | --- | --- |
| `e-01-s110` | `pt6-m1-q29`, page 13 | 0.388 | 0.905 | Known facts about Inca quipus: their use for numbers, and the open question of other content. A run of 5 words names the people and the region. The task and the answer differ |
| `c-03-s54` | `pt6-m1-q10`, page 6 | 0.149 | 0.783 | A trial of ancient cave lighting. The argument and the question differ. The nearest thing to a `pattern` in this audit |
| `c-01-s08` | `pt4-m1-q20`, page 11 | 0.224 | 0.827 | Frogs that survive freezing. Ours is a vocabulary question, the other a grammar question |
| `e-01-s44` | `pt4-m2-q29`, page 26 | 0.279 | 0.741 | Two calendars compared, one with 365 days. Different calendars and task |
| `e-01-s42` | `pt11-m2-q27`, page 26 | 0.196 | 0.750 | How paper marbling is done. Different task |
| `s-01-s83` | `pt6-m1-q25`, page 12 | 0.221 | 0.758 | How a pinhole camera works. Different sentence and mark tested |
| `i-02-s115` | `pt8-m1-q13`, page 6 | 0.324 | 0.63 | Names of months only (class `none`) |

Nearest pairs with the mocks. All are `theme only`.

| Our row | Mock question | Cosine | Meaning | Why it is not a spoiler |
| --- | --- | --- | --- | --- |
| `e-01-s14` | `sat-5-r2-lower-q22` | 0.410 | 0.839 | Both have a bus-lane trial. The mock asks for a transition word |
| `e-01-s23` | `sat-1-r2-upper-q09` | 0.301 | 0.886 | Both test sleep and word pairs. The mock's answer rests on its own design and data |
| `e-02-s113` | `sat-4-r2-lower-q25` | 0.220 | 0.854 | Both name what street trees do. The mock gives those facts in its notes |
| `c-03-s94` | `sat-5-r2-upper-q06` | 0.21 | 0.841 | Both debate the staging of a play, with different positions |
| `s-01-s112` | `sat-1-r2-lower-q09` | 0.297 | 0.834 | Both have the kelp and urchin chain. Ours is a punctuation question, and the mock passage states the chain itself |
| `c-03-s51` | `sat-1-r2-upper-q07` | 0.18 | 0.833 | Both debate how a mural is chosen or made, with different positions |
| `s-02-s81` | `sat-1-r1-q10` | 0.21 | 0.824 | Both have young birds learning song. Ours is a grammar question |
| `i-03-s69` | `sat-5-r2-upper-q10` | 0.322 | 0.774 | Both compare two museum labels. The figures and the conclusion differ |
| `s-01-s30` | `sat-1-r2-upper-q16` | 0.328 | 0.76 | Both are about comets with an aside. Marking an aside is the standard skill |
| `c-02-s02` | `sat-1-r2-lower-q26` | 0.302 | 0.772 | Both are about lamplighters. Structure question against notes question |

## 6. Findings

### SAT-RW-01: mock spoiler

| | Ours, practice | Ours, mock |
| --- | --- | --- |
| Id | `sat-rw-c-01-s04` | `sat-1-r1-q04` |
| Location | `trainer/content/sat-rw/sat-rw-c-01/items.yaml:58` | `items/sat/sat-1/sat-1-r1-q04.yaml` |
| Tested word | "tempers", in "tempers the enthusiasm" | "tempered", in "early enthusiasm … was tempered by a doubt" |
| Correct answer | "moderates" | "moderated" |
| Other options | provokes, toughens, rejects | hardened, strengthened, disguised |

Measures: cosine 0.171, masked cosine 0.171, full cosine 0.248, meaning 0.607, no shared run of 4 words, no identical option.

Both questions ask for the meaning of the same verb in the same sense. In both it is applied to the same thing, an early enthusiasm that a later caution lowers. Both have the same correct answer, apart from the ending of the verb, and both set the same trap, the tempering of steel. Our explanation says outright that "to temper is to moderate". A learner who did the practice question would know the answer to the mock question without reading its passage closely.

There are no other findings.

## 7. For the owner, not numbered findings

**Question directions.** 406 of the 1,230 question lines are word for word a question direction of the published tests, apart from punctuation and capitals. There are six such directions.

| Skill | Task | Questions |
| --- | --- | --- |
| `e-02` | transition | 120 |
| `i-02` | logical completion | 120 |
| `i-01` | main idea | 78 |
| `c-02` | overall structure | 41 |
| `c-02` | main purpose | 39 |
| `i-03` | completing a statement from a table | 8 |

The 120 `e-01` questions also use the published lead-in and closing line for student notes. The 240 questions of `s-01` and `s-02` share only an opening run of 8 words with the published grammar direction. The remaining question types share the set part of a direction, in runs of up to 16 words.

These are standard task formulas, so they are not classed above `theme only` here. The mock forms were treated differently: their directions were rewritten under #517, and only 6 of the 405 mock question lines are still identical to a published one. Whether the practice questions should follow the same rule is the owner's decision.

**One borderline pair.** `sat-rw-c-01-s22` (`trainer/content/sat-rw/sat-rw-c-01/items.yaml:382`) teaches "qualified" in the sense "conditional". In `sat-2-r1-q05` the word to choose for the blank is "qualified", in the related sense "stated with a reservation". Knowing that sense helps, but the learner must still work out from the passage what kind of attribution it describes. The word "conditional" is also the answer of `sat-2-r2-lower-q04`, in an unrelated passage. Both pairs are classed `theme only`.

**Same answer word, different passage and task.** Five more `c-01` rows share a one-word answer with a mock question. None gives the mock answer away.

| Ours | Mock | Word |
| --- | --- | --- |
| `c-01-s19` | `sat-5-r1-q04` | revealed |
| `c-01-s32` | `sat-2-r1-q02` | deliberate |
| `c-01-s37` | `sat-3-r2-upper-q02` | subtle |
| `c-01-s84` | `sat-3-r2-lower-q03` | impartial |
| `c-01-sheet-more-1` | `sat-5-r2-lower-q01` | legible |

## 8. What was not covered

- Practice tests 1, 2 and 3, the test maker's online question bank, and any other published SAT material. A match with those would not show here.
- The 900 rows marked `not read` were measured on every measure but not read side by side.
- Text inside charts of the reference was extracted with noise. Charts were compared through their numbers and labels, not as pictures. 44 of our questions carry a table, all in `i-03`.
- In eight reference units the question line could not be split from the passage. They were measured with the two together.
- The Math section and the other two programs belong to other reports. The practice questions were not compared with each other.
- Whether our questions are correct was not reviewed.

## 9. State of the repository

`git status --short` was empty before the work, and the branch started at `c96878dc3`. After the work, `git status --short` and `git diff --stat c96878dc3` show only the two files of this report under `audits/trainer/`. No product file was changed. No reference file or extracted text is in the repository. No reference code was run.

This report quotes nothing from the reference.
