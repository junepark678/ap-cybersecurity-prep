# ME2.5 #414 independent clean-room acceptance review

**Decision — hold at revision `537e86a3f0a34cf63b7951b6316930980da56437`.** Resolve the BC free-response similarity finding and the repeated SAT direction finding, then renew the comparison on the replacement candidate. Visual and semantic coverage also remains open. This review grants no fresh-solve credit.

**Reviewer** — Sol, GPT-6.2 Sol, in ROOM-DIRTY-AUDIT under `docs/clean-room/protocol.md`. The frozen source archive was identified by the staging index. All 320 staged distribution file hashes matched the candidate manifest, with zero extra files. The comparison covered BC and SAT exam and study material, including both print sizes. Legacy subjects and application interface design were outside this comparison. No other ME2 audit was read.

## Reference corpus

The scan retrieved the official originals named in `specs/calculus/bc-draft.md`, `specs/calculus/bc-tech.md` and `specs/sat/sources.md` on 2026-12-24. It included sample questions and available explanations embedded in the named documents. Links onward to separate item banks, practice forms and released exams were outside the named corpus. Only public reference URLs were sent externally.

- [AP Calculus AB and BC Course and Exam Description](https://apcentral.collegeboard.org/media/pdf/ap-calculus-ab-and-bc-course-and-exam-description.pdf), effective Fall 2020, © 2026, 230 extractable pages and 43,751 normalized tokens. SHA-256 `fd571cdc252c24d33a75ed556ee20d9261ef1ad3dbb718d0caf78acecc8253ca`.
- [AP Calculus AB and BC CED Clarifications and Corrections](https://apcentral.collegeboard.org/media/pdf/ap-calculus-ab-bc-course-and-exam-description-clarifications.pdf), 2 extractable pages and 456 tokens. SHA-256 `915d8bdfd3234810715848588e71197324addbc5e048c2a66a23a33be90124af`.
- AP public course, exam and calculator pages, 5 HTML documents and 5,243 tokens. [AB course](https://apcentral.collegeboard.org/courses/ap-calculus-ab), [BC course](https://apcentral.collegeboard.org/courses/ap-calculus-bc), [AB exam](https://apcentral.collegeboard.org/courses/ap-calculus-ab/exam), [BC exam](https://apcentral.collegeboard.org/courses/ap-calculus-bc/exam), [calculator policy](https://apcentral.collegeboard.org/exam-administration-ordering-scores/administering-exams/exam-policies/calculator-policy).
- [Assessment Framework for the Digital SAT Suite](https://satsuite.collegeboard.org/media/pdf/assessment-framework-for-digital-sat-suite.pdf), version 4, September 2026, 245 extractable pages and 102,705 tokens. SHA-256 `e1238b7840eb4c9af93a20e1bc415eafbf316b6a8adc6c131df5345ddca9549b`.
- SAT public pages, 7 HTML documents and 8,198 tokens. [Structure](https://satsuite.collegeboard.org/sat/whats-on-the-test/structure), [content domains](https://satsuite.collegeboard.org/practice/content-domains), [Reading and Writing](https://satsuite.collegeboard.org/sat/whats-on-the-test/reading-writing), [Math](https://satsuite.collegeboard.org/sat/whats-on-the-test/math), [student-produced responses](https://satsuite.collegeboard.org/sat/whats-on-the-test/math/student-produced), [calculator policy](https://satsuite.collegeboard.org/in-school-assessments/calculator-policy), [score interpretation](https://satsuite.collegeboard.org/scores/what-scores-mean).

## Coverage and reproducibility

Enumerate authored YAML by item filenames ending in `-q` plus digits and safely parse the files under `items/calculus-bc` and `items/sat`. Extract the JSON string argument to `JSON.parse` from each staged question and answer script, decode twice, and read `payload.items` without executing scripts. Reconcile bundle IDs with source IDs and compare source `slot.pretest` IDs to the set absent from staged answers.

| Inventory | BC | SAT |
| --- | ---: | ---: |
| Authored item IDs and staged question IDs, exact set match | 240 | 735 |
| All positions across five forms | 145 MCQ A, 65 MCQ B, 10 FRQ A, 20 FRQ B | 110 each in Math 1, Math 2 lower and Math 2 upper. 135 each in RW 1, RW 2 lower and RW 2 upper |
| Staged answer IDs | 240 | 675 scored |
| Authored pretests | 0 | 60, two per module per form |
| Study source files | 46 | 37 |
| SVG copies screened, authored + staged + study | 45 + 45 + 3 | 85 + 84 + 1 |
| Staged paper PDFs including study PDFs | 234, of which 84 study | 290, of which 70 study |
| Nonblank extracted paper pages | 866 | 1,245 |

The 60 SAT IDs absent from the staged answer bundles matched the authored pretest set exactly. The prompts, choices and available explanations for those items entered through the authored YAML. For study, BC coverage included 10 each of guides, practice worksheets, answer keys and reference files, plus 3 overview files and 3 assets. SAT coverage included 8 guides, 8 practice files, 6 sets, 13 answer files, 1 plan and 1 asset. All 45 BC and 84 SAT staged exam SVGs matched the corresponding authored files byte for byte. The extra source-only SAT SVG is `items/sat/sat-2/figures/sat-2-m1-q09.svg:2`. Its item has no figure field, the staged figure directory omits it, and its text was screened with the authored assets.

Run `pdftotext -layout - -` with PDF bytes on stdin and split stdout on form feeds. Treat each official HTML page as one comparison unit, retaining text outside script and style tags, with spaces around common block elements. For product YAML and staged item JSON, walk scalar string values recursively, including prompts, stimuli, options, descriptions, provenance, explanations, distractors, rubrics and other authoring fields. Keep scalar boundaries. Read each Markdown or SVG file as a single string, also screening SVG text between tags. Compare each nonblank paper page independently. Normalize each string using Unicode NFKC and casefold, then tokenize with Python `re.findall(r'[^\W_]+', text)`. Build a five-token index over same-subject reference pages, including prose and samples. For each shared window extend the exact run forward and take the longest run per product unit. A unit below five produces zero recorded hits. Equation punctuation and layout can change token adjacency. Raw markup and paper answer letters can contribute tokens.

| Screen | BC units with a run of at least 5 / total | BC max | SAT units with a run of at least 5 / total | SAT max |
| --- | ---: | ---: | ---: | ---: |
| Authored exam items | 136 / 240 | 18 | 579 / 735 | 15 |
| Staged question records | 109 / 240 | 18 | 396 / 735 | 15 |
| Staged answer records | 41 / 240 | 7 | 379 / 675 | 8 |
| Study source files | 24 / 46 | 7 | 19 / 37 | 10 |
| SVG file copies | 2 / 93 | 6 | 4 / 170 | 5 |
| Paper pages | 325 / 866 | 18 | 765 / 1,245 | 16 |

All 735 SAT item records contain provenance and declare originality. Those declarations were screened as source text and are author attestations. BC item YAML uses scenario, task, binding and other authoring fields, with reference provenance recorded at the specification level in `specs/calculus/bc-draft.md:133`. Source and staged outputs cannot independently establish author input history.

## Findings

Page references below use printed numbers followed by one-based PDF page numbers.

| Classification | Product location | Reference location and measurement | Judgment |
| --- | --- | --- | --- |
| Blocking, wording and multipart structure | `items/calculus-bc/bc-1/bc-1-frq-b-q04.yaml:15`, parts at lines 42, 176 and 318. Both paper sizes, BC 1 FRQ B booklet p. 5 | Calculus CED p. 215 (PDF 220), Q4, especially A and B. 18 consecutive tokens in the convergence direction. The staged answer also has a 7-token run against the scoring guidelines, PDF 229 | The product derives the series from a rational derivative and uses different coefficients, endpoints, evaluation point and truncation. The neighboring convergence and alternating-error tasks still occur together, with a sustained match in the convergence instruction. The convergence and error sequence needs an independent clean-room revision. |
| Blocking, repeated direction and provenance | `items/sat/sat-5/sat-5-r2-upper-q21.yaml:18` and `:37` illustrate a direction whose 15-token run is the longest for 103 staged items | SAT Framework p. 67 (PDF 76), first Standard English Conventions sample. 15 tokens in the exact direction. The page-level paper maximum is 16 with the following choice label | The example item's invented archival scenario and verb choices differ from the dandelion sample and its punctuation choices. The direction is nevertheless reproduced verbatim throughout the bank alongside originality attestations that expressly cover prompts. Reconcile the repeated direction's treatment with the protocol and provenance. The 103 count measures per-item maxima and is a lower bound on occurrences. |
| Review flag, shared task and figure concept | `items/calculus-bc/bc-1/bc-1-frq-b-q01.yaml:15`, especially parts at lines 272 and 359 | Calculus CED p. 213 (PDF 218), Q2 A–B, 9 consecutive tokens | Both use a derivative graph and ask about concavity and an absolute minimum. The product specifies a polygonal graph with different coordinates and anchor and asks for different intermediate results. The CED uses curved regions and supplies areas and horizontal tangencies. The retained similarity is at the task and representation level on this review. |
| Review flag, shared motion wording and task | `items/calculus-bc/bc-1/bc-1-mcq-b-q05.yaml:29` | Calculus CED p. 214 (PDF 219), Q3 introduction and C, 12 consecutive tokens | Both use planar particle distance. The product is a standalone MCQ giving positions directly with polynomial and sine components. The reference supplies derivative data and a position anchor for a four-part problem. The matching boilerplate and shared distance task merit checking in the renewed BC pass. |
| Conventional operation | `items/calculus-bc/bc-1/bc-1-frq-b-q02.yaml:144` | Calculus CED p. 214 (PDF 219), Q3 A, 13 consecutive tokens | Tangent-line instruction in both. The product starts with an implicit curve and also asks for a local approximation. The reference uses parametric motion with component rates. |
| Conventional table introduction | `items/calculus-bc/bc-1/bc-1-mcq-a-q06.yaml:30` | Calculus CED p. 209 (PDF 214), Q16, 10 consecutive tokens | Both introduce tabulated function and derivative values. Product asks for a derivative of a composition. Reference asks for a definite integral involving the derivative. |
| Standard terminology and formula examples | `study-sat/guides/m-pda.md:40`, `study-sat/answers/reference.md:11`, `study-sat/answers/graphing.md:46`, `study-sat/answers/mixed.md:42`, `study-bc/guides/unit-10.md:138` | SAT Framework PDF 100, 108 and 84, runs of 10, 9, 8 and 7. Calculus CED PDF 198, run of 7 | The strongest study matches reviewed were skill labels, a standard formula, or standard convergence vocabulary. |
| Explanation and figure-label hits | `items/sat/sat-1/sat-1-m1-q15.yaml:38` and `items/calculus-bc/bc-4/figures/bc-4-mcq-a-q10.svg:2` | SAT Framework PDF 95, 8 tokens. Calculus CED PDF 151, 6 tokens | SAT uses ordinary language distinguishing a minimizing input from the minimum value. The BC SVG match is a generic domain description. The duplicated source and staged hits are the same image file. |

## Limits and disposition

This was a same-subject exact-text screen with targeted reading of the closest cases above. Every authored item and all study source files entered that screen. The screen has limited sensitivity to paraphrases, problems that change only names or numbers, equation equivalence, answer-choice permutations and parallel scaffolding without shared text. Fixed scalar and page boundaries can break runs. Page extraction missed some formula and option text visible in the original PDFs. HTML extraction included navigation text and covered the fetched HTML without executing scripts. A repeated formula, skill label or answer letter can inflate a match.

All SVGs entered the text screen and staged copies were reconciled with source bytes. Visual geometry, artwork and page arrangement were not exhaustively compared against the originals. Paper PDFs were screened as extracted text. No screenshot-based comparison or OCR of non-extractable regions was performed. No exhaustive independent semantic comparison of all sample pairings, review of drafting-session inputs, or separate review of native package contents was performed. These limitations leave residual uncertainty about structural similarity, graphics and attribution.

Any fixes must be made in independent clean-room sessions using sanitized findings. Renew the evidence against the resulting pinned source, distribution and papers, with targeted visual and semantic review of the remaining coverage gaps. The only file written was this report. Before and after hashing of the frozen source tree showed this report as the sole changed path. No product file was changed, and no git, build, install or publishing action was taken.
