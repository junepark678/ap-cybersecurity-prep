# Digital SAT wall certification · Astra (X) · round 1 · [#366](https://github.com/junepark678/ap-cybersecurity-prep/issues/366)

**Four files certified. One returned for sanitization.** The last scoring instruction can reverse two of the file's own accepted examples (X1). All six character counts pass. I found no imported expressive material in the five files.

## Scope and verdicts

ROOM-DIRTY-AUDIT, 2026-12-21. I read every line of each Git object at main commit `46175032b04f3cd39585804f330dfb4b07e846da`, tree `specs/sat` at `a9692f7a5f5bc8e15886c47526a6526a93e513a4`. Each key below identifies a file for the line references throughout this report.

| Key | File | Git blob | Result |
|---|---|---|---|
| I | `specs/sat/README.md` | `ae8e716ad9a2819be3acf1ccc2cd8bf40e31fe82` | CERTIFIED |
| B | `specs/sat/blueprint.md` | `82c43957bac2b7be4d9d411caa4b1ef06db87e37` | CERTIFIED |
| C | `specs/sat/calculator.md` | `4b1466ad3f685d07868ca67226d517f2abcf61bc` | CERTIFIED |
| R | `specs/sat/responses-and-scoring.md` | `829cfeb9d4e601c135f37878f599f1b17c6b508b` | RETURNED FOR SANITIZATION |
| S | `specs/sat/sources.md` | `cc4fb3ff7e50d57550d3b62462da3e5d9a5014df` | CERTIFIED |

This is an independent review of the merged contents. I did not rely on the PR review or consult the other certification. I read reference data in memory, executed no reference code and changed no product file. This report records one vote. The gate owner handles reconciliation and wall-log entries. A changed file needs both certifications at its new main revision.

## Sources and method

F denotes the [Assessment Framework](https://satsuite.collegeboard.org/media/pdf/assessment-framework-for-digital-sat-suite.pdf) at S10. I verified version 4, September 2026 on PDF page 2 and the revision history on PDF page 4. June 2022 dates the initial release. All F numbers below are printed pages, nine lower than the one-based PDF page numbers. The 245-page PDF had SHA-256 `e1238b7840eb4c9af93a20e1bc415eafbf316b6a8adc6c131df5345ddca9549b`.

The web evidence is the edition of each linked page accessed 2026-12-21. S3 and S9–16 record this date. The following keys link directly to the pages used in the tables.

| Key | Locator | Scope checked |
|---|---|---|
| W9 | [Structure](https://satsuite.collegeboard.org/sat/whats-on-the-test/structure) | Section table, break and routing |
| W11 | [Domains](https://satsuite.collegeboard.org/practice/content-domains) | Two skill lists and practice diagnostics |
| W12 | [Reading and Writing](https://satsuite.collegeboard.org/sat/whats-on-the-test/reading-writing) | Passage units, graphics and item format |
| W13 | [Math](https://satsuite.collegeboard.org/sat/whats-on-the-test/math) | Domain index and response types |
| W14 | [Student-produced responses](https://satsuite.collegeboard.org/sat/whats-on-the-test/math/student-produced) | Response mix, field and number of answers |
| W15 | [Calculator policy](https://satsuite.collegeboard.org/in-school-assessments/calculator-policy) | Permitted tools, mode changes and prohibitions |
| W16 | [Score reporting](https://satsuite.collegeboard.org/scores/what-scores-mean) | SAT score table and domain display |

I checked the entire scoped tree and merge inventory. Both contain only the five regular Markdown files above (275 lines). I checked links, markup, examples and the surrounding prose. The seven local links resolve within the tree. The eight external links are source citations in S. No embedded or linked-in assets, image markup, screenshots, artwork, code, styles, extracted passages, source questions, reference dumps or other prohibited files were present. C35 is conventional function notation. B57–62 is an inventory of mathematical facts. Neither transfers the reference design.

### Longest contiguous matches

I compared each file with each of the seven HTML text streams (excluding scripts, styles, noscript and SVG) and each PDF page in default, raw and layout Poppler extractions. I also compared OCR of F204–206 and visually checked F205–206, since plain text extraction misses the entry directions. Matches stay within a single source page but can cross lines or cells in our files. I reviewed the longest matches in context and separately compared the sequence of explanations and examples for close paraphrase.

Literal counts use case-sensitive whitespace tokens with punctuation and Markdown retained. Normalized counts omit Markdown link destinations, apply NFKC and lowercase, drop soft hyphens and use ASCII alphanumeric runs, first retaining internal hyphens and then splitting them. The latter two columns count words under those respective conventions.

| File | Literal | Retain | Split | Longest normalized matches and classification |
|---|---:|---:|---:|---|
| I | 3 | 4 | 4 | I3, F2 and F34. Test name with adjacent function words. |
| B | 7 | 9 | 10 | B49, W11 and F75. M-PDA-03 is a skill identifier. M-PDA-06 and M-A-04 (B47) each reach 8. |
| C | 5 | 5 | 5 | C13, W15. Standard CAS terminology. C50, W16. Section name with surrounding conjunction and preposition. |
| R | 6 | 6 | 6 | R14, F205. Field-length terminology. R38, F28 and F38. Arithmetic definition. With splitting, R10 also ties at F50 on response type. |
| S | 5 | 11 | 11 | S10, PDF page 2. Bibliographic title followed by version and date across a table cell boundary. S41–42 repeats M-PDA-03 at 9/10. |

B8–10 also reaches seven normalized words by joining a column heading to the section label in F37. Outside the table and skill identifiers, B19 (W9) and B30 (F69) reach 6/7 on break timing and response names. B28 (W12, F45) reaches 6/6 on the three graphic types. S41–44's nine-word label maximum is reproducible after punctuation normalization and separating bibliography from content. The 11-word run is citation metadata. No match carries over a source sentence, distinctive explanation, or instructional sequence. The six examples in R26–31 use different answer and entry combinations from F205.

## Fact sample and numerical provenance

I traced the official numbers to S9–16 and S20–29. Derived values below use those dated inputs. I treated issue numbers, local IDs, self-check measurements and invented answer values as identifiers or audit data. Practice parameters have separate project origins.

| # | Lines | Evidence | Result |
|---:|---|---|---|
| 1 | B8–12 | W9, F37 | PASS. Reading and Writing then Math, two separately timed modules each, four taken. |
| 2 | B10,14–17 | F37–38, F42 | PASS. Each reading module has 25 scored and 2 pretest items, giving 27 each, 54 seen and 50 scored. |
| 3 | B11,14–17 | F37–38, F69–70 | PASS. Each Math module has 20 scored and 2 pretest items, giving 22 each, 44 seen and 40 scored. |
| 4 | B12,14–17 | W9, F38 | PASS. 98 seen minus 8 pretest gives 90 scored. Pretests support future use and contribute no score. |
| 5 | B10 | W9, F37 | PASS. 2 × 32 = 64 minutes. 3,840/54 ≈ 71.11 seconds each. |
| 6 | B11 | W9, F37 | PASS. 2 × 35 = 70 minutes. 4,200/44 ≈ 95.45 seconds each. |
| 7 | B12,19 | W9, F38 | PASS. 134 testing minutes exclude the 10-minute inter-section break. |
| 8 | B19–22,69–70,81–83 | W9, F11–12, F37 | PASS. Each section routes from mixed difficulty to one of two average difficulty levels. F12 places the split near the median without supplying an implementable cutoff. |
| 9 | B24–28 | W12, F37, F45 | PASS. One question per text or related pair. The combined 25–150 standardized words use total characters divided by six. |
| 10 | B25,28 | W12, F45 | PASS. Optional tables, bar graphs or line graphs. |
| 11 | B29–32 | F37, F69–70, W13–14 | PASS. Discrete Math items, four-choice or typed, with data, geometry or coordinate graphics possible. |
| 12 | B36–46, S25–27 | F49 table 10, W11–12 | PASS. Approximate operational shares in B order are 26 + 28 + 20 + 26 = 100%. |
| 13 | B47–53, S25–27 | F74–75 table 16, F78, W13 | PASS. SAT operational shares are 35 + 35 + 15 + 15 = 100%. These are approximate across forms. |
| 14 | B41–50 | W11, F49, F75, F181–194 | PASS. Eight distinct domain IDs and 30 distinct skill IDs, 10 reading and 20 Math. See naming check below. |
| 15 | B57–59 | F206 | PASS. Rectangle, triangle and circle areas, circle circumference, Pythagorean relation and both special right-triangle families represented by category. |
| 16 | B57–59 | F206 | PASS. Five volume types cover rectangular prism, cylinder, sphere, cone and pyramid. |
| 17 | B59–60 | F206 | PASS. One revolution is 360° or 2π radians. Triangle angles sum to 180°. |
| 18 | C8–12,16–17 | W15, F23, F45, F205 | PASS. Universal access in both Math modules, approved handheld optional, no calculator in Reading and Writing. |
| 19 | C8–10,13–15 | W15, F202 | PASS. Graphing and scientific modes can be switched during Math. CAS and symbolic algebra are barred. See X2 for dating. |
| 20 | R10–11, B24–30 | W12, W14, F37, F45, F78 | PASS for the roughly 75% Math multiple choice and remaining SPR share. See X3 on reading coverage. |
| 21 | R12–13 | W14, F71, F205 | PASS. A typed item may admit multiple correct answers. The student supplies one. |
| 22 | R14–16 | F119, F205 | PASS. Positive limit 5, negative limit 6 including sign. Decimal points consume space. The specific signed limits come from the directions. |
| 23 | R16–18 | F21, F119, F205 | PASS. Integer, decimal and slash-fraction forms. Mixed notation, spaces, commas and percent signs are excluded. |
| 24 | R19–20,46–47,65–67 | F29, F119, F205 | **FAIL X1.** Full-field truncation or rounding can apply without an item-specific instruction. The final comparison rule conflicts with that case. |
| 25 | R35–38 | W16, F28, F38 | PASS. Each section spans 200–800. Adding them yields 400–1600. |
| 26 | R39–42 | F11, F29, W16 | PASS. Difficulty and response patterns matter. The eight domains have performance indicators distinct from scaled section scores. |
| 27 | B66–70 | [#336](https://github.com/junepark678/ap-cybersecurity-prep/issues/336), SD0 and ST0 | PASS. Local design has one first and two second modules per section, six authored and 2 × 2 paths. |
| 28 | B15–17,71–77, R44–55 | #336 decisions of 2026-12-21, F29, F37 | PASS. Practice 1/0 points on all authored items, raw reporting, persistence and locking are expressly local. No calibrated conversion claimed. |

**Naming and editions.** After case and punctuation normalization, 28 of the 30 skill names match W11 entries. RW-C-02 and RW-C-03 at B44 follow F49 and F181–182 where W11 differs in a connective and grammatical number. M-AM-02 and M-AM-03 at B48 follow W11's split of a combined F75 entry. These choices preserve the same scope. B36–39 distinguishes local codes from official names. I found no competing numerical edition left unresolved. S20–27 identifies the current framework and tables. F119's general maximum is refined by F205. S14 points to that page for the grammar, while W14 establishes the mix and response format. S28–29 correctly declines to infer a policy start date from W15.

**Practice boundary.** I3–5,16–18 describes the project and its originality constraint. B15–17 explicitly qualifies local scoring even within the facts section. B64–83 separates local decisions and unknowns. C19–61 makes its offline implementation, feature limits, state lifetime and exclusions local. R22 identifies invented data and R44–64 separates practice scoring and unresolved implementation choices. X1 concerns the effect of the instruction immediately following that boundary.

### Independent SPR recount

I counted characters inside each entry's backticks, including the slash, decimal point, sign and interior space as applicable. I compared the numeric entries with their mathematical values as exact fractions. The disposition column tests the entry rules at R14–20 against F205.

| R line | Project entry | Count / stated | Disposition |
|---|---|---|---|
| 26 | `3/8` | 3 / 3 | Accept. Exact fraction. |
| 27 | `3.141` | 5 / 5 | Accept. Truncation leaves a difference of 0.0005926. |
| 28 | `2.718` | 5 / 5 | Accept. Rounding leaves a difference of 0.00049. Truncation coincides. |
| 29 | `0.6` | 3 / 3 | Reject. The exact value fits and the entry differs by 0.025. |
| 30 | `1 1/2` | 5 / 5 | Reject. Mixed notation despite fitting the length limit. |
| 31 | `-12.34` | 6 / 6 | Accept. Exact signed decimal at the limit. |

## Findings

- **X1 · Blocking · R65–67 against R19–20,27–28,46–47.** F205 and F119 permit shortening an overlength decimal under the general directions. R65–67 makes the exception to exact equivalence depend on an explicit item instruction. For an item silent on precision, comparing against the mathematical answer would reject both accepted entries above. Comparing against a precomputed set of permitted entries could accept both. R leaves these materially different grading outcomes unresolved. No general floating-point tolerance is needed to demonstrate the conflict.
- **X2 · Non-blocking · C5–6 against S15,28–29 and W15.** C says the source record contains a policy effective date. It contains the check date and expressly disclaims an effective date. The current access rules and the dated source are independently verifiable.
- **X3 · Non-blocking · B24–30 and R10–11, W12 and F37,45.** The spec describes the reading stimulus unit and an overall majority response type without explicitly identifying every Reading and Writing item as four-option single-answer multiple choice. This is a coverage gap for drafters. Neither file assigns a competing response format to that section.
