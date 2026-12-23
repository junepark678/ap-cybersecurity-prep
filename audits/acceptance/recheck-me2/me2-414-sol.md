# #414 independent C0 review after #517

**Disposition for the reviewed scope — pass.** #517 clears the prior systemic Reading and Writing direction finding. The remaining overlaps reviewed below are routine task wording, terminology and one retained short direction worth recording. The disposition of the Sol-authored #516 item `bc-1-frq-b-q04` belongs to other reviewers. It was counted for inventory and excluded from my judgment. This report does not close #414 across that exclusion.

Signed by Sol, GPT-6.2 Sol, for `81f5369f5cf1be215fb07c5b4e7b158282cc67b8`. Reviewed under ROOM-DIRTY-AUDIT in `docs/clean-room/protocol.md`. No solve credit or reliance on current votes.

## Corpus and method

Fetched the 15 public references listed in `specs/calculus/bc-draft.md`, `specs/calculus/bc-tech.md` and `specs/sat/sources.md`. This includes embedded examples and available keys and explanations. The AP CED, its clarifications and the SAT Framework had 230, 2 and 245 nonblank extractable pages respectively. Their SHA-256 digests match the prior corpus recorded in [the initial Sol audit](../initial-me2/me2-414-sol.md). The public HTML corpus comprised five AP pages and seven SAT pages. References were held in memory. Only public reference URLs were requested.

The measurement is the longest consecutive normalized token sequence shared within a product string and a reference page, using a five-token minimum. I used Unicode NFKC, case folding and runs of letters and numbers. YAML and decoded package JSON were screened as individual scalar strings, including authored prompts, passages, choices, rubric and explanation fields, distractors and provenance. HTML excluded scripts and styles. PDFs used page boundaries and layout-mode text extraction. Study files were screened whole. SVG text was screened both with and without tags. Reference page numbers below use the one-based PDF index.

The candidate inventory matched all 320 staged distribution hashes and file paths. All 120 staged BC/SAT plan and content scripts matched the copies under `plans` and the corresponding 120 scripts matched the paper compilation inputs. All 524 BC/SAT PDFs matched the paper checksum record. Source-to-package IDs matched exactly. BC contributes 145 calculator-free MCQs, 65 calculator MCQs, 10 calculator FRQs and 20 calculator-free FRQs. SAT contributes 135 RW items per module route and 110 Math items per module route. Both alternate second-module routes were included. SAT packaged answers cover the 675 scored IDs. The 60 absent IDs match the source pretest set, including 30 RW pretests. Source pretest explanations entered the authored screen. All 735 SAT items carry originality attestations. The attestations are evidence of declarations and do not independently establish author input history.

| Text screen | BC units at 5+ / total, maximum | SAT units at 5+ / total, maximum |
| --- | ---: | ---: |
| Authored items | 135 / 239, 13 | 496 / 735, 9 |
| Packaged questions | 108 / 239, 13 | 132 / 735, 9 |
| Packaged explanations and answers | 40 / 239, 7 | 375 / 675, 8 |
| Study source files, including guides, drills, answer keys and assets | 24 / 46, 7 | 19 / 37, 10 |
| Exam SVG copies, source plus staged | 60 / 90, 8 | 4 / 169, 5 |
| Exam print pages, A4 and Letter | 252 / 691, 12 | 491 / 1,154, 9 |
| Study print pages, A4 and Letter | 65 / 155, 7 | 42 / 91, 10 |

The screen covered 150 BC and 220 SAT exam PDFs and 84 BC and 70 SAT study PDFs. I excluded 20 nonblank BC 1 FRQ B paper pages conservatively because their extracted text could include the excluded #516 question or its solution. This may omit neighboring printed content. The other BC 1 FRQ B items entered the authored and packaged screens individually. All 45 BC and 84 SAT staged exam SVGs were byte-identical to their sources. The SAT source-only SVG identified in the initial audit also entered the source screen. The study trees, all exam SVGs and all other BC item files were unchanged against final-E. The 289 changed SAT item files include 284 stem changes and 289 provenance changes. The full SAT screen also covers changed passages, choices and explanations.

## Independent RW measurements

| Longest stem run per item | Final-E | Candidate |
| --- | ---: | ---: |
| Under 5 | 121 | 392 |
| 5 | 10 | 10 |
| 6 | 13 | 2 |
| 7 | 19 | 1 |
| 8–14 | 139 | 0 |
| 15 | 103 | 0 |
| Total | 405 | 405 |

The stem measurement includes every scalar in the stem, including complete directions and any lead-in text. As a second check, I separated paragraph blocks preceding the final stem paragraph and sentences preceding that paragraph’s last sentence. This syntactic measure found lead-ins in 24 items in each revision. Three reached five tokens in each revision and none reached six. It does not identify lead-ins embedded in the last sentence. The separate passage-field screen found 10 candidate hits of at least five tokens among 405 items, with a maximum of six. Support had one five-token match. Rationales had 294 runs of five or more, with a maximum of six, largely reflecting answer-explanation framing. Provenance had no five-token run. The 405 textual stems matched between source and package and were found in each corresponding A4 and Letter module booklet after normalization.

## Severity and locations

- **Resolved prior blocker.** The repeated Standard English direction exemplified at `items/sat/sat-5/sat-5-r2-upper-q21.yaml:22` and `:37` previously reached 15 tokens on Framework PDF p. 76, the first conventions sample. The candidate has zero 15-token RW stems and no stem exceeds seven. The example item also records the authorship of the shared direction separately from its passage and choices.
- **Low, retained whole short direction.** `items/sat/sat-3/sat-3-r2-upper-q13.yaml:44` matches seven consecutive tokens on Framework PDF p. 65. This is the whole brief instruction for choosing a logical completion. The overlap is confined to the conventional operation and the form of the prompt. If the project requires original phrasing even for a short functional direction, send this one location for clean-room review. The two six-token peaks, `items/sat/sat-4/sat-4-r2-lower-q05.yaml:38` and `items/sat/sat-2/sat-2-r2-upper-q08.yaml:42`, match Framework PDF pp. 71 and 61 and concern ordinary purpose and central-claim language.
- **BC review flags carried forward at the task level.** `items/calculus-bc/bc-1/bc-1-frq-b-q01.yaml:272` and `:359` retain the nine-token derivative-graph comparison against CED PDF p. 218, Q2. The product graph uses a polygonal representation with distinct coordinates and anchor. `items/calculus-bc/bc-1/bc-1-mcq-b-q05.yaml:29` retains 12 tokens against CED PDF p. 219, Q3. Its direct position functions and standalone choice format distinguish it from the reference’s multipart rate-based task. These items and their source figures are unchanged from final-E. The [initial comparison](../initial-me2/me2-414-sol.md) provides the fuller pairing.
- **Routine procedure and explanations.** `items/calculus-bc/bc-1/bc-1-frq-b-q02.yaml:144` matches 13 tokens on CED PDF p. 219, Q3 A, for a tangent-line instruction applied to a different representation. `items/calculus-bc/bc-1/bc-1-mcq-a-q06.yaml:30` matches 10 on PDF p. 214, Q16, in a table introduction. `items/calculus-bc/bc-5/bc-5-mcq-a-q01.yaml:30` matches nine on PDF p. 218 in the standard absolute-minimum task. `items/sat/sat-5/sat-5-m2-upper-q01.yaml:36` matches nine on Framework PDF p. 91 in a graph-coordinate question, also present in both module booklets. `items/sat/sat-1/sat-1-m1-q15.yaml:36` matches eight on Framework PDF p. 95 in an explanation of a quadratic’s minimum.
- **Routine study and figure language.** The unchanged study high points include `study-sat/guides/m-pda.md:40` at 10 tokens on Framework PDF p. 100, a skill label also present in both printed versions, and `study-bc/guides/unit-10.md:138` at seven on CED PDF p. 198, convergence language. The exam SVG maxima include `items/calculus-bc/bc-4/figures/bc-4-mcq-a-q10.svg:2` against CED PDF p. 210, eight tokens when adjacent SVG text nodes are flattened, and `items/sat/sat-3/figures/sat-3-m2-upper-q15.svg:2` against Framework PDF p. 91, five tokens. Flattening allows number and axis-label sequences to contribute hits. The count measures text adjacency and does not establish geometric similarity.

## Limits

Exact-text screening and targeted interpretation do not exhaustively measure semantic equivalence, mathematical isomorphism, translated or paraphrased expression, figure geometry, layout or artwork. I verified figure delivery and screened figure text. I did not perform a comprehensive visual inspection of reference and product graphics or OCR of non-extractable paper regions. Package coverage here is the staged distribution and paper compilation inputs. Native installer payloads were outside the authorized inputs. This report is the only file written. No product edits or GitHub actions were taken.
