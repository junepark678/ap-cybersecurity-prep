# Wall gate SD0.2 (#366): digital SAT specification, certifier F, round 1

- **Commit reviewed:** `46175032b04f3cd39585804f330dfb4b07e846da` on `main` (the merge of PR #418). Files were read with `git show 46175032:<path>`.
- **Room:** ROOM-DIRTY-AUDIT, read-only. No spec file was changed. This report is the only file written.
- **Reference inputs read:** the College Board *Assessment Framework for the Digital SAT Suite* PDF at the URL in `specs/sat/sources.md` line 10, and the seven official pages in lines 9 and 11 to 16 of that file, all fetched 2026-12-21. Nothing else. I did not read any other `audit/366-*` branch or the other certifier's work.
- **Result:** four files CERTIFIED, one RETURNED FOR SANITIZATION. One blocking finding (F1) and ten non-blocking findings (F2 to F11).

| File | Git blob at `46175032` | Lines | Result |
|---|---|---:|---|
| `specs/sat/README.md` | `ae8e716ad9a2819be3acf1ccc2cd8bf40e31fe82` | 18 | CERTIFIED |
| `specs/sat/blueprint.md` | `82c43957bac2b7be4d9d411caa4b1ef06db87e37` | 83 | CERTIFIED (F6, F7, F8 open, non-blocking) |
| `specs/sat/calculator.md` | `4b1466ad3f685d07868ca67226d517f2abcf61bc` | 61 | CERTIFIED (F9 open, non-blocking) |
| `specs/sat/responses-and-scoring.md` | `829cfeb9d4e601c135f37878f599f1b17c6b508b` | 67 | **RETURNED FOR SANITIZATION** (F1 blocking; F2 to F5 non-blocking) |
| `specs/sat/sources.md` | `cc4fb3ff7e50d57550d3b62462da3e5d9a5014df` | 46 | CERTIFIED (F10, F11 open, non-blocking) |

A certification holds only for the blob listed. `specs/sat/` holds these five files and nothing else at the reviewed commit.

## 1. Reference editions seen

| Reference | What I saw on 2026-12-21 |
|---|---|
| Framework PDF | 245 PDF pages. Title page reads version 4, September 2026. The change log lists v1.0 as June 2022 and v4.0 as September 2026. File creation date in the PDF metadata is 2026-09-03. SHA-256 `e1238b7840eb4c9af93a20e1bc415eafbf316b6a8adc6c131df5345ddca9549b`. Printed page *n* is PDF page *n* + 9. All page numbers below are printed page numbers. |
| Structure page | One short article with a three-row table. |
| Content Domains page | Two domain tables and a section on practice score reports. |
| Reading and Writing page | Passage format and four domain descriptions. |
| Math page | A title and one line of text, with links to child pages that `sources.md` does not list. |
| Student-Produced Responses page | One paragraph of four sentences. |
| Calculator policy page | Full policy text and a five-question FAQ. No effective date. |
| Scores page | Score tables and report sections. |

The edition and dates in `sources.md` lines 10 and 20 to 23 match the PDF.

## 2. Method

1. **Facts.** I read every statement under a "Verified facts" heading, the domain table, the reference-sheet paragraph and the provenance record, and checked each against the page or URL that `sources.md` names. Section 3 lists 56 checked facts. I recomputed every derived number and counted the characters of every invented entry by script.
2. **Longest shared runs.** Each spec file and each reference text was reduced to lower-case word tokens. Punctuation and markdown link targets were dropped, and a hyphenated term counts as one token. Each spec file was compared with each PDF page, with the three Appendix D pages, and with each of the seven web pages. I report every maximal shared run of four or more tokens.
3. **Sentence tracking.** Each spec sentence, list item and table cell of five or more words was paired with its closest reference sentence, scored by shared content words and by longest common subsequence. I read the 40 closest pairs by hand. For the pairs in section 4.2 I also mapped number words to digits before measuring.
4. **Assets and prohibited content.** I searched the five files for image links, HTML, embedded data, code blocks and third-party product names, and searched the tree for reference files.
5. **Structure.** I checked that each file separates verified facts from local assumptions, and looked for places where two cited sources disagree.

### Limits

- Web pages were read as served HTML without running scripts. Content added by scripts, if any, was not seen.
- The Math page links to child pages. `sources.md` does not list them, so I did not open them.
- Framework pages 204 to 206 are images with no text layer. I read them by eye. To measure them I typed their text into a scratch file outside the repository.
- Other image-only content in the PDF, such as figures, was not measured for wording.
- I did not run the test suite. Section 8 lists the two checks I ran.

## 3. Fact sample

"R&S" is `specs/sat/responses-and-scoring.md`. "BP" is `specs/sat/blueprint.md`. "CALC" is `specs/sat/calculator.md`. "SRC" is `specs/sat/sources.md`. "FW" is the Framework PDF.

### 3.1 Modules, counts, timing, break, pretest, routing

| # | Fact | Our location | Spec value | Reference pointer | Result |
|---|---|---|---|---|---|
| 1 | Reading and Writing modules | BP 10 | 2 | FW p. 37, Table 7; structure page | PASS |
| 2 | Reading and Writing questions | BP 10 | 27 per module, 54 | FW pp. 37, 38, 204; structure page | PASS |
| 3 | Reading and Writing scored questions | BP 10, 17 | 50 | FW pp. 37, 38 (25 per module) | PASS |
| 4 | Reading and Writing time | BP 10 | 2 × 32 = 64 min | FW p. 37; structure page | PASS |
| 5 | Reading and Writing average time | BP 10 | about 71 sec | FW p. 37 gives 1.19 min, which is 71.4 sec; 3840 / 54 is 71.1 | PASS |
| 6 | Math questions | BP 11 | 22 per module, 44 | FW pp. 37, 69, 204; structure page | PASS |
| 7 | Math scored questions | BP 11, 17 | 40 | FW pp. 37, 38 (20 per module) | PASS |
| 8 | Math time | BP 11 | 2 × 35 = 70 min | FW p. 37; structure page | PASS |
| 9 | Math average time | BP 11 | about 95 sec | FW p. 37 gives 1.59 min, which is 95.4 sec; 4200 / 44 is 95.5 | PASS |
| 10 | Totals | BP 12 | 4 modules, 98 questions, 90 scored, 134 min | Structure page gives 98 and 134; 90 is 50 + 40 | PASS |
| 11 | Pretest questions | BP 14 to 15 | 2 per module, unscored | FW pp. 37, 38; §2.2.4, p. 13 | PASS |
| 12 | Break | BP 19 | 10 minutes between sections | Structure page. FW p. 38 says only that it is short. | PASS |
| 13 | Timers | BP 19 | one per module | FW p. 37, §2.3.1 | PASS |
| 14 | Routing | BP 20 to 21 | first module spans difficulty; second module is higher or lower difficulty by performance | FW pp. 11, 37; structure page | PASS |
| 15 | Routing threshold | BP 21 to 22, 81 to 83 | not public | FW p. 12 gives no numeric cut. It does say in general terms where the break point sits and what share of test takers take each path. | PASS for numbers; see F7 |
| 16 | Six modules, four paths | BP 66 to 67 | practice assumption from tracker #336 | Tracker #336, milestone SD0: two first modules and four second modules per form. 2 sections × 2 second modules gives 4 paths. | PASS; see E1 |

### 3.2 Passages, graphics, question types

| # | Fact | Our location | Spec value | Reference pointer | Result |
|---|---|---|---|---|---|
| 17 | Stimulus per question | BP 24 to 25, 27 to 28 | one text or one pair; one question each | FW §2.2.5, p. 13; Reading and Writing page | PASS |
| 18 | Stimulus length | BP 26 | 25 to 150 standardized words | FW p. 37, Table 7; p. 43 | PASS. "generally" is ours. |
| 19 | Word-count rule | BP 26 to 27 | characters divided by six; a pair counted together | FW §2.3.10, p. 40; §3.1.8, p. 45 | PASS |
| 20 | Reading and Writing graphics | BP 28 | tables, bar graphs, line graphs | FW pp. 37, 43; §3.1.9, p. 45 | PASS |
| 21 | Math question types | BP 29 to 30 | discrete; four-choice multiple choice and SPR | FW pp. 37, 70 | PASS |
| 22 | Math graphics | BP 31 to 32 | data displays, geometric figures, coordinate graphs | FW pp. 37, 70 | PASS |
| 23 | Multiple-choice share in Math | R&S 10 to 11 | approximately 75% | FW pp. 37, 70; Student-Produced Responses page | PASS |

### 3.3 Domains and skills

| # | Fact | Our location | Spec value | Reference pointer | Result |
|---|---|---|---|---|---|
| 24 | Reading and Writing shares | BP 43 to 46; SRC 25 to 26 | 26, 28, 20, 26% | FW p. 49, Table 10 | PASS |
| 25 | Math shares | BP 47 to 50; SRC 26 to 27 | 35, 35, 15, 15% | FW p. 75, Table 16 | PASS |
| 26 | Reading and Writing skills | BP 43 to 46 | 3, 3, 2, 2 names | FW p. 49. The Content Domains page spells two Craft and Structure names differently; the spec follows the Framework. | PASS |
| 27 | Algebra skills | BP 47 | 5 names | FW p. 75; pp. 183 to 186; Content Domains page | PASS |
| 28 | Advanced Math skills | BP 48 | 4 names | Content Domains page lists 4. FW p. 75 and pp. 187 to 189 list 3: one testing point covers both M-AM-02 and M-AM-03. | Sources differ; see F6 |
| 29 | Problem-Solving and Data Analysis skills | BP 49 | 7 names | FW p. 75; pp. 190 to 192; Content Domains page. Three names use parentheses where both sources use a colon. | PASS |
| 30 | Geometry and Trigonometry skills | BP 50 | 4 names | FW p. 75; pp. 193 to 194; Content Domains page | PASS |

### 3.4 Reference sheet

| # | Fact | Our location | Spec value | Reference pointer | Result |
|---|---|---|---|---|---|
| 31 | Inventory | BP 57 to 60 | rectangle area, triangle area, five volumes, circle circumference and area, Pythagorean theorem, special right triangles, 360 degrees, 2π radians, 180-degree angle sum | FW p. 206. Every item on the sheet is listed, and nothing listed is absent from the sheet. | PASS |

### 3.5 Student-produced responses

| # | Fact | Our location | Spec value | Reference pointer | Result |
|---|---|---|---|---|---|
| 32 | Entry limit | R&S 14 | 5 characters positive, 6 negative | FW p. 205 | PASS |
| 33 | What counts | R&S 15 | minus sign and decimal point count | FW p. 205 states the sign. The decimal point follows from the page's five-character entries that begin with a point. | PASS |
| 34 | Accepted forms | R&S 16, 18 | integers, decimals, slash fractions; equivalent forms | FW p. 205 | PASS |
| 35 | Disallowed entries | R&S 16 to 17 | mixed numbers, commas, spaces, percent signs | FW p. 205 | PASS with note; see F5 |
| 36 | Fraction too long | R&S 17 to 18 | must fit | FW p. 205 | PASS |
| 37 | Decimal too long | R&S 19 to 20 | fill the field, truncated or rounded | FW p. 205 names the digit position; it equals what fits in 5 or 6 characters. | PASS |
| 38 | Several valid answers | R&S 12 to 13 | enter one | FW p. 205; Student-Produced Responses page | PASS |
| 39 | Entry control | R&S 12; R&S 59 to 60 | "response field"; "official visual grid" | FW p. 28 describes one entry field with a typed preview. No listed reference mentions a grid. | Line 12 PASS; lines 59 to 60 see F3 |
| 40 | Comparison rule | R&S 65 to 67 | exact equivalence unless the item asks for rounding | Conflicts with R&S 19 to 20 and with rows 42 and 43 below | **FAIL; see F1** |

Invented examples, R&S lines 26 to 31. Character counts were taken with `len()` on the entry text.

| # | Line | Entry | Stated | Counted | Stated result | Check | Result |
|---|---:|---|---:|---:|---|---|---|
| 41 | 26 | `3/8` | 3 | 3 | accepted | fits; exact | PASS |
| 42 | 27 | `3.141` | 5 | 5 | accepted | 3.1415926 cut to the field | PASS |
| 43 | 28 | `2.718` | 5 | 5 | accepted | 2.71849 gives the same entry cut or rounded | PASS; see F4 |
| 44 | 29 | `0.6` | 3 | 3 | rejected | 0.625 fits in full, so 0.6 is a different value | PASS; see F4 |
| 45 | 30 | `1 1/2` | 5 | 5 | rejected | mixed number; the space counts | PASS |
| 46 | 31 | `-12.34` | 6 | 6 | accepted | fits the negative limit | PASS |

None of the eight numbers in these rows occurs in the Framework text, in Appendix D or on any of the seven pages. The source's own examples use other values.

### 3.6 Scores

| # | Fact | Our location | Spec value | Reference pointer | Result |
|---|---|---|---|---|---|
| 47 | Total scale | R&S 35 | 400 to 1600 | Scores page; FW p. 29 | PASS |
| 48 | Section scales | R&S 36 to 37 | 200 to 800 each | Scores page; FW pp. 43, 70 | PASS |
| 49 | Total | R&S 38 | sum of the two sections | FW p. 38, §2.3.7 | PASS |
| 50 | Scoring model | R&S 39 to 40 | not a raw count; difficulty matters | FW §2.2.8.1, p. 29 | PASS; locator see F11 |
| 51 | Domain reporting | R&S 41 to 42 | eight domains, no separate domain score | Scores page | PASS |

### 3.7 Calculator

| # | Fact | Our location | Spec value | Reference pointer | Result |
|---|---|---|---|---|---|
| 52 | Access | CALC 8 | all of Math | FW p. 205; calculator policy page | PASS |
| 53 | Modes | CALC 8 to 10 | scientific and graphing, switchable during Math | Calculator policy page; FW §2.2.7.2, p. 23 | PASS |
| 54 | Handheld | CALC 11 to 12 | approved handheld allowed; none required | Calculator policy page | PASS |
| 55 | CAS | CALC 13 to 15 | prohibited | Calculator policy page | PASS |
| 56 | Reading and Writing; availability | CALC 16 to 17 | no calculator; tool open to all students | Calculator policy page; FW §2.2.7.2, p. 23 | PASS; locator see F11 |

### 3.8 Provenance locators in `sources.md`

| Locator | Check | Result |
|---|---|---|
| Table 7, p. 37 | Table 7 is on p. 37 | PASS |
| Table 8, p. 42 | starts on p. 42, continues on p. 43 | PASS; see F11 |
| Table 15, p. 69 | starts on p. 69, continues on p. 70 | PASS; see F11 |
| §3.4, p. 49; §4.3, p. 74 | both headings are on the stated pages | PASS |
| Appendix B, pp. 181 to 194 | Tables A34 to A38 span exactly these pages | PASS |
| Appendix D, pp. 204 to 206 | overview and Reading and Writing directions p. 204; Math directions p. 205; reference sheet p. 206 | PASS |
| §§2.2.3 to 2.2.4, pp. 10 to 13 | §2.2.3 starts on p. 10; §2.2.4 is on p. 13 | PASS |
| Table 10, p. 49; Table 16, p. 75 | both on the stated pages | PASS |
| Calculator page has no effective date (lines 15, 28 to 29) | the page text carries none | PASS |

**Totals:** 56 rows. 53 pass, some with a note. Rows 28 and 39 are split results that point to F6 and F3. Row 40 fails (F1).

## 4. Wording overlap

### 4.1 Longest shared runs

| File | Tokens | Runs of 4 or more | Longest | What the longest run is |
|---|---:|---:|---:|---|
| `README.md` | 109 | 2 | 4 | two phrases that name the test |
| `blueprint.md` | 712 | 30 | 9 | the M-PDA-03 skill label |
| `calculator.md` | 390 | 7 | 5 | the technical term for CAS with its abbreviation |
| `responses-and-scoring.md` | 457 | 8 | 6 | a clause of the entry-limit rule (F2) |
| `sources.md` | 497 | 7 | 11 | the Framework's title followed by its edition line, in a citation |

Every run of five or more tokens, with its class:

| File and line | Run (our text) | Tokens | Reference | Class |
|---|---|---:|---|---|
| SRC 10 | "Assessment Framework for the Digital SAT Suite" + "Version 4, September 2026" | 11 | FW title page | Citation: title and edition, in two table cells |
| BP 49 | "One-variable data (distributions and measures of center and spread)" | 9 | FW p. 75; Content Domains page | **Label** (M-PDA-03) |
| SRC 41 to 42 | the same label, quoted in the self-check | 9 | same | **Label**, quoted as a measurement |
| BP 47 | "Systems of two linear equations in two variables" | 8 | FW p. 75 | **Label** (M-A-04) |
| BP 49 | "Inference from sample statistics and margin of error" | 8 | FW p. 75 | **Label** (M-PDA-06) |
| BP 47 | "Linear inequalities in one or two variables" | 7 | FW p. 75 | **Label** (M-A-05) |
| BP 49 | "Evaluating statistical claims (observational studies and experiments)" | 7 | FW p. 75 | **Label** (M-PDA-07) |
| SRC 16 | "What Do My SAT Suite Scores Mean?" | 7 | Scores page | Citation: page title |
| BP 48 | "Systems of equations in two variables" | 6 | Content Domains page | **Label** (M-AM-03) |
| BP 49 | "Ratios, rates, proportional relationships, and units" | 6 | FW p. 75 | **Label** (M-PDA-01) |
| BP 19 | "There is a 10-minute break between" | 6 | Structure page | Prose; see F8 |
| BP 28 | "tables, bar graphs, and line graphs" | 6 | FW pp. 37, 40, 43, 45 | A list of three type names |
| R&S 14 | "characters for a positive answer and" | 6 | FW p. 205 | Prose; see F2 |
| R&S 38 | "sum of the two section scores" | 6 | FW pp. 28, 38 | A plain statement of one arithmetic fact |
| BP 47 | "Linear equations in one variable"; "Linear equations in two variables" | 5 each | FW p. 75 | **Labels** (M-A-01, M-A-03) |
| BP 48 | "Nonlinear equations in one variable" | 5 | Content Domains page | **Label** (M-AM-02) |
| BP 49 | "Two-variable data (models and scatterplots)" | 5 | FW p. 75 | **Label** (M-PDA-04) |
| BP 21 | "higher- or lower-difficulty second module" | 5 | FW p. 44 | A technical phrase |
| BP 31 | "data displays, geometric figures, and" | 5 | FW pp. 37, 70 | A list of type names |
| CALC 13 | "Computer algebra system (CAS) functionality" | 5 | Calculator policy page | A technical term |
| CALC 50 | "in Reading and Writing and" | 5 | FW, many pages | A section name |
| R&S 36 | "Reading and Writing section range" | 5 | Reading and Writing page | A section name plus one word |
| SRC 9 | "How the SAT Is Structured" | 5 | Structure page | Citation: page title |

Runs of exactly four tokens: 30 across the five files. They are domain and skill labels, some with their share (10), section and test names, page titles, the column heading "Average time per question", "student-produced response (SPR)", and ordinary four-word phrases. The only two that sit in a sentence discussed below are "into a response field" (R&S 12) and "for a negative answer" (R&S 14 to 15), both under F2.

**Labels.** Eleven of the 23 rows above, covering twelve runs, are official domain or skill labels used as identifiers. They include the five longest runs in `blueprint.md`. The author's self-check in `sources.md` lines 39 to 45 reports nine, eight and eight words for M-PDA-03, M-A-04 and M-PDA-06. My counts agree. Outside labels and citations the longest shared run in any file is six tokens, or seven when number words are mapped to digits.

**No sentence is copied.** No spec sentence equals a reference sentence.

### 4.2 Sentences closest to a source sentence

Counts are in tokens, with number words mapped to digits, hyphenated terms split and the percent sign counted as a token. "In order" is the longest common subsequence.

| Our text | Our tokens | In order with the source | Shared runs of 3 or more | Reference |
|---|---:|---:|---|---|
| BP 19: "There is a 10-minute break between sections." | 8 | 7 | one of 7 | Structure page, paragraph 2 |
| R&S 10 to 11: "In Math, approximately 75% are multiple choice and the remainder use student-produced responses (SPR)." | 16 | 11 | two of 3 | Student-Produced Responses page, sentence 1; FW p. 39 |
| R&S 12: "An SPR answer is typed into a response field." | 9 | 5 | one of 4 | same page, sentence 2 |
| R&S 12 to 13: "More than one numeric response can be mathematically valid for an item, although a student enters one." | 17 | 6 | one of 3 | same page, sentence 4 |
| R&S 14 to 15: "The entry limit is five characters for a positive answer and six for a negative answer; the decimal point and minus sign each count as characters." | 26 | 12 | one of 7, one of 4 | FW p. 205, second direction on SPR entry |
| BP 28: "Permitted graphic types are tables, bar graphs, and line graphs." | 10 | 7 | one of 6 | FW §3.1.9, p. 45 |
| BP 31 to 32: "Math contexts may include data displays, geometric figures, and coordinate graphs." | 11 | 6 | one of 5 | FW p. 37, Table 7 |
| BP 20 to 21: "The first module samples a range of difficulty, and performance on it routes the student to a higher- or lower-difficulty second module." | 23 | 10 | one of 3 | Structure page, paragraph 2 |
| R&S 19 to 20: "If a decimal answer is longer than the available space, enter as many digits as fit, either truncated or rounded." | 20 | 7 | none | FW p. 205 |
| CALC 8 to 10: "The embedded calculator provides scientific and graphing modes; the mode can be changed during Math." | 15 | 5 | one of 3 | Calculator policy page |
| CALC 13 to 15: "Symbolic manipulation, symbolic equation solving, and exact symbolic algebra are examples of disallowed capabilities." | 14 | 3 | none | Calculator policy page |
| BP 57 to 60: the reference-sheet paragraph | 45 | 9 | one of 3 | FW p. 206 |

Every other spec sentence scored lower than these. The practice-assumption, local-tool and unresolved sections have no close reference sentence at all.

Two places need a ruling. They are F2 and F8.

### 4.3 Order of the response rules

FW p. 205 gives six directions for SPR entry in this order: several answers, limit, long fraction, long decimal, mixed number, symbols. `responses-and-scoring.md` lines 12 to 20 give: several answers, limit, accepted forms, mixed numbers and symbols, long fraction, equivalent forms, long decimal. The first two positions match. The rest are reordered, and two of our seven statements have no direction behind them. The block does not follow the directions sentence by sentence.

### 4.4 Assets, extracted text, prohibited files

- No image link, HTML tag, embedded data, code block or script occurs in any of the five files.
- No third-party product name or trademark symbol occurs in any of the five files. `calculator.md` names no calculator vendor.
- The tree at `46175032` holds no PDF or image that belongs to the SAT references.
- The reference sheet is given as an inventory of fourteen items in our own order. No formula, figure or variable letter from p. 206 is written out.
- The example table in `responses-and-scoring.md` has one row per case with five columns. The source table has three rows and three columns and uses other numbers. Neither its values nor its layout is reproduced.
- No sample question, passage, answer choice or explanation from the Framework occurs in any file.

## 5. Findings

### F1. Blocking. `specs/sat/responses-and-scoring.md` lines 65 to 67, against lines 19 to 20, 27 to 28 and 46 to 47

The third item under "Unresolved implementation questions" tells the reader to compare by exact equivalence "unless the item explicitly requires rounding or truncation". The verified rule at lines 19 to 20 says a decimal too long for the field is entered cut or rounded and that "The question need not specify which". Lines 27 and 28 show two such entries as accepted. Lines 46 to 47 tell the implementer to apply "the official entry grammar, length and rounding rules above".

These statements give opposite answers to one question: is a field-length cut or rounding of a long decimal accepted when the item says nothing about rounding? The verified rule and the examples say yes. Lines 65 to 67 say no.

The file also does not say who produces the cut and rounded forms. Line 46 has each item store "each valid equivalent SPR response". Line 47 has the rules applied. A cut decimal is not equivalent to the exact value, so a drafter could leave it out of the stored list while an engineer relies on that list.

A reading exists that removes the conflict: lines 65 to 67 may only mean that no tolerance band is used and that stored forms are matched exactly. The text does not say so, and two implementers could reasonably build different graders from it.

Acceptance for #366 asks that uncertain rules be resolved as explicit practice assumptions. This rule is uncertain, is written as a directive, and sits in a section of open questions. It fails checks 3 and 4 for this file.

### F2. Non-blocking. `specs/sat/responses-and-scoring.md` lines 10 to 15

Two measurements, both in section 4.2.

- Lines 10 to 13 hold three statements. They follow sentences 1, 2 and 4 of the single paragraph on the Student-Produced Responses page, in the same order. Sentence 3 has no counterpart. The first statement keeps 11 of its 16 tokens in source order. The third keeps the source's two-part shape and its joining word.
- Lines 14 to 15 follow one on-screen direction on FW p. 205. With number words mapped to digits the first clause shares a run of seven tokens and then a run of four with that direction.

Each statement carries one fact, the shared words are mostly terms of the test, and no sentence is copied. The wall log's disposition of note F-20 in the UI gate treated a short overlap of this kind as a functional constraint. I rate this non-blocking on that precedent. It is the closest any of the five files comes to tracking a source passage, and the second item tracks instructional text from a screen, so it needs the judge's ruling.

### F3. Non-blocking. `specs/sat/responses-and-scoring.md` lines 59 to 60

The first open question refers to "the official visual grid". No listed reference describes a grid for the digital test. FW p. 28 describes a single entry field with a preview of the typed response, and line 12 of the same file says "response field". The phrase points the SAT tech issue at a control the sources do not show.

### F4. Non-blocking. `specs/sat/responses-and-scoring.md` lines 28 and 29

All six character counts are right. Two rows do not test what their case names say.

- Line 28, "Rounded decimal": 2.71849 gives `2.718` whether it is cut or rounded. A grader that only cuts passes every row.
- Line 29, "Too-short decimal": 0.625 fits in full, so `0.6` is rejected as a different value. No row shows a long decimal entered with fewer digits than fit.

### F5. Non-blocking. `specs/sat/responses-and-scoring.md` lines 16 to 17

The list of entries to avoid includes "spaces". The directions on FW p. 205 state no rule about spaces; the only space in them is inside a rejected mixed-number example. The directions name one more symbol that the list leaves out. The statement stands under "Verified facts", so the part about spaces is an inference presented as verified.

### F6. Non-blocking. `specs/sat/blueprint.md` lines 36 to 39 and 48

Lines 36 to 37 say the skill names are official. Lines 38 to 39 give two sources for them: the Content Domains page and Framework v4, Appendix B. For Advanced Math the two sources differ. The page lists four skills, and line 48 matches it exactly. FW Table 16 (p. 75) and Table A36 (pp. 187 to 189) list three testing points, one of which covers both M-AM-02 and M-AM-03. The file does not record the difference or say which source governs.

Two smaller points of the same kind. For two Craft and Structure skills the page's spelling differs from the Framework's, and line 44 follows the Framework without saying so. Three names in line 49 use parentheses where both sources use a colon.

I rate this non-blocking because line 48 matches a listed, dated first-party page word for word, the spec states no skill count, and no number depends on it. If the council reads check 3 as covering any difference between two cited sources, this is the item that fails it.

### F7. Non-blocking. `specs/sat/blueprint.md` lines 21 to 22 and 81 to 83

Both passages say public sources do not give the routing threshold. No numeric cut is public, so the statement holds for numbers. FW p. 12, inside the range that `sources.md` line 10 cites for adaptive design, does state in general terms where the break point lies on the score scale and what share of test takers is sent to each second module. Issue #371 will set a local routing rule and is told here that nothing is known.

### F8. Non-blocking. `specs/sat/blueprint.md` line 19

"There is a 10-minute break between sections." With the hyphenated term counted as one token, six of the sentence's seven tokens form one run shared with a clause of the structure page. With the term split it is seven of eight. It is a single fact with a number. The UI gate ruled a four-word clause of this kind acceptable; this one is longer, so I list it for the judge.

### F9. Non-blocking. `specs/sat/calculator.md` lines 5 to 6, against `specs/sat/sources.md` lines 15 and 28 to 29

`calculator.md` says the policy "and its effective date" are recorded in `sources.md`. The record says no effective date is asserted, and explains why. The pointer promises a date the record declines to give.

### F10. Non-blocking. `specs/sat/sources.md` lines 13 and 14

- Line 14 credits the Student-Produced Responses page with "entry limits, notation and rounding". As served on 2026-12-21 the page holds one paragraph: the format split, the entry field, and the several-answers rule. It states no limit, notation or rounding rule. Those rules are verifiable at FW p. 205, which the same row names as a cross-check, so the numerical rule does have a dated edition.
- Line 13 credits the Math page with "Math format and domain coverage". As served, the page holds a title and one line, and links to child pages the record does not list.

See the first limit in section 2.

### F11. Non-blocking. `specs/sat/sources.md` line 10

Every locator is correct as far as it goes (section 3.8). Four are incomplete.

- Table 8 continues on p. 43 and Table 15 on p. 70. The rows for word count, graphics, score scale and the format split are on the continuation pages. Table 7 on p. 37 carries the same values, so no rule is left without a page.
- The divide-by-six rule is spelled out at pp. 40 and 45, which are not cited. Page 37 states the six-character word.
- `responses-and-scoring.md` lines 39 to 40 rest on FW §2.2.8.1, p. 29. `calculator.md` line 17 rests on FW §2.2.7.2, p. 23. Neither section is in the record. Neither statement is numerical.

### Editorial observations

These fail no check.

| Id | Location | Observation |
|---|---|---|
| E1 | `blueprint.md` 66 | "two possible first modules" can be read as two alternatives. In tracker #336 the two first modules are one per section. |
| E2 | `blueprint.md` 15 to 17, 60 to 62 | Two statements about local practice sit under fact headings. Each is worded as local guidance, so a reader can tell them apart. |
| E3 | `calculator.md` 57 to 61 | The file calls tables, regression, inequality shading and root commands undecided. Tracker #336 milestones ME1 and ST1 plan numeric roots, tables, regression and inequalities. This concerns our own tool, not a source fact. |
| E4 | `sources.md` 39 to 45 | The self-check's "longest exact overlap is nine words" holds for the prose and labels it covers. The citation in line 10 forms a longer run of title plus edition, which is not prose. |

## 6. Acceptance checks per file

| Check | `README.md` | `blueprint.md` | `calculator.md` | `responses-and-scoring.md` | `sources.md` |
|---|---|---|---|---|---|
| 1. No imported wording, assets, images, extracted text or prohibited files | Pass | Pass; F8 for ruling | Pass | Pass; F2 for ruling | Pass |
| 2. Every numerical rule has a dated edition in the record | No rules | Pass | No numerical rules | Pass | Pass; F10, F11 |
| 3. Facts separated from assumptions; conflicting editions resolved | Pass | Pass; F6, E2 | Pass; F9 | **Fail: F1**; also F5 | Pass |
| 4. No unresolved conflict that would mislead drafting or engineering | Pass | Pass; F7 | Pass | **Fail: F1**; also F3 | Pass |

## 7. Result

| File | Blob | Result |
|---|---|---|
| `specs/sat/README.md` | `ae8e716ad9a2819be3acf1ccc2cd8bf40e31fe82` | CERTIFIED |
| `specs/sat/blueprint.md` | `82c43957bac2b7be4d9d411caa4b1ef06db87e37` | CERTIFIED |
| `specs/sat/calculator.md` | `4b1466ad3f685d07868ca67226d517f2abcf61bc` | CERTIFIED |
| `specs/sat/responses-and-scoring.md` | `829cfeb9d4e601c135f37878f599f1b17c6b508b` | RETURNED FOR SANITIZATION |
| `specs/sat/sources.md` | `cc4fb3ff7e50d57550d3b62462da3e5d9a5014df` | CERTIFIED |

BLOCKING: F1.
OPEN NOTES: F2 to F11, non-blocking; editorial E1 to E4.

A change to any certified file reopens the gate for that file under the protocol. `sources.md` line 35 names `responses-and-scoring.md` in its self-check scope, so a revision of the returned file may also touch the record.

## 8. Checks run

Both were run on branch `audit/366-fable` with this report as the only change against `46175032`.

| Command | Result |
|---|---|
| `git diff --check` | no output, exit 0 |
| `uv run apcy guard` | "Clean-room guard passed", exit 0 |

The full suite was not run.
