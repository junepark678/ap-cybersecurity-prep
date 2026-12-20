# Digital SAT wall certification · Astra (X) · round 2 · [#366](https://github.com/junepark678/ap-cybersecurity-prep/issues/366)

**APPROVE [PR #422](https://github.com/junepark678/ap-cybersecurity-prep/pull/422). All four changed files are CERTIFIED at the reviewed head.** The blocking X1/F1 conflict is resolved. Four prior notes remain partially open. The two new observations below are non-blocking.

## Scope and objects

ROOM-DIRTY-AUDIT, 2026-12-21. I reviewed the objects at `8650016bb97de512d8ca597c4ac1a97058b438b0` (SAT tree `b88f2ad4f5d166cedea732f50da46d7e767965fc`). Both the PR head and fetched branch matched that commit. The three-dot diff from `417c6c23` is confined to the four Markdown files below, with 43 insertions and 29 deletions. I compared the full SAT diff from round one's `46175032` and read the surrounding files at the new head. Findings concern changed text. The keys below identify paths for all line references.

| Key | Path | Blob | Result |
|---|---|---|---|
| B | `specs/sat/blueprint.md` | `8bbf0180858a9112ac172eeababe0157325a6b39` | CERTIFIED |
| C | `specs/sat/calculator.md` | `ae48b8033529e726ac40fcf68cf86910a5f50346` | CERTIFIED |
| R | `specs/sat/responses-and-scoring.md` | `f54e18f244f3e90d8e71aab41740cc71630d77db` | CERTIFIED |
| S | `specs/sat/sources.md` | `5acca2441925a40d538cf8c548217cf1f7d03ad9` | CERTIFIED |

`specs/sat/README.md` retains blob `ae8e716ad9a2819be3acf1ccc2cd8bf40e31fe82` at round one, the PR base and the reviewed head. Its prior certification carries forward. This report records one independent vote at the PR head. It does not record a merge or a second certifier's decision.

## Evidence and ledger

P numbers are printed pages of the [Assessment Framework](https://satsuite.collegeboard.org/media/pdf/assessment-framework-for-digital-sat-suite.pdf), v4, September 2026, nine below the one-based PDF page numbers. Its 245-page file matched the round-one SHA-256 `e1238b7840eb4c9af93a20e1bc415eafbf316b6a8adc6c131df5345ddca9549b`. W numbers refer to the official web links on the corresponding lines of S, checked 2026-12-21. I used only the supplied list of the other reviewer's findings. All OPEN entries are non-blocking.

| ID | Status | Review at this head |
|---|---|---|
| X1 | RESOLVED | R23–25,32–34,51–54,71–73 and P205. The grader derives both full-length decimals from the exact value. Neither depends on a prompt-specific instruction. |
| X2 | RESOLVED | C5–6 points to the policy source. S15,28–29 correctly distinguish the access date from an effective date. [W15](https://satsuite.collegeboard.org/in-school-assessments/calculator-policy), P23. |
| X3 | OPEN | B31–33 and R10–12 now cover all Reading and Writing items and the four choices. The single best answer per item remains implicit. P45 and P204 state it explicitly. No competing format is assigned. |
| F1 | RESOLVED | Same defect and evidence as X1. The two formerly conflicting scoring paths agree on all six examples under the entry rules. |
| F2 | OPEN | R10–14 still orders the Math facts as share, typed field, then multiple valid answers with one entry, as on [W14](https://satsuite.collegeboard.org/sat/whats-on-the-test/math/student-produced). The opening now combines sections and R15–25 reorganizes the entry rules. Only factual order persists. The source's explanatory rationale and distinctive wording are absent. |
| F3 | RESOLVED | R66–67 concerns a field and preview, both documented at P28 and P119. No claim of a grid remains. |
| F4 | RESOLVED | R32–34 now compares three distinct outcomes for one overlength value. See the independent recount. |
| F5 | OPEN | R16–22 correctly labels space rejection as local. P205 also names the dollar sign among excluded symbols. R18–19 still omits it. The numeric grammar gives no permission to enter currency symbols. |
| F6 | RESOLVED | B39–42,51,58–61. [W11](https://satsuite.collegeboard.org/practice/content-domains) separates the two equation skills M-AM-02 and M-AM-03 that share a testing point in P75 table 16. Four local IDs map to three testing points. |
| F7 | RESOLVED | B19–24,77–78,89–91. P11–12 and P37 support mixed first modules, different average difficulties and a near-median split with approximately half routed each way. The operational cutoff remains unknown. |
| F8 | RESOLVED | B19–20 retains the ten-minute interval and separate timing. The prior six-token run with [W9](https://satsuite.collegeboard.org/sat/whats-on-the-test/structure) is gone. P37 supports the timing. |
| F9 | RESOLVED | Same pointer correction as X2 at C5–6 and S15,28–29. |
| F10 | RESOLVED | S13–14 narrows reliance on the [Math overview](https://satsuite.collegeboard.org/sat/whats-on-the-test/math) and W14. W14 supports the field, one-response rule and approximate mix. P37 and P70 independently support the mix. P205 supplies the entry directions. |
| F11 | OPEN | S10 now covers table continuations P42–43 and P69–70, calculator P23 and word counts P40,45. The report locator is inconsistent (X4). The new preview detail R67 is verifiable at P28,119 but neither page is indexed for it. |

## Independent SPR recount

I counted the characters inside each entry's backticks, including punctuation, signs and the interior space. I checked exact entries as rational values and computed truncation and nearest rounding independently with decimal arithmetic. The fourth fractional digit of 4.37682 is 8, so the two five-character results differ. The shorter prefix leaves one usable place empty. P205 supports these outcomes without an extra item instruction.

| R line | Mathematical answer | Entry | Count / stated | Result |
|---|---|---|---|---|
| 31 | 3/8 | `3/8` | 3 / 3 | Accept, exact |
| 32 | 4.37682 | `4.376` | 5 / 5 | Accept, truncated |
| 33 | 4.37682 | `4.377` | 5 / 5 | Accept, rounded |
| 34 | 4.37682 | `4.37` | 4 / 4 | Reject, too short |
| 35 | 1.5 | `1 1/2` | 5 / 5 | Reject, mixed notation |
| 36 | −12.34 | `-12.34` | 6 / 6 | Accept, exact at signed limit |

## Overlap and wall review

I compared all four files against each of the seven HTML pages in S9,11–16, excluding scripts, styles, noscript and SVG, and against each PDF page separately in default, raw and layout Poppler extraction. I included OCR of P204–206 and inspected the P205 rendering. Matches could cross lines in a spec. The changed columns count runs touching an added line, including retained words on a modified line.

Each triple reports the longest consecutive run under three tokenizations. Literal uses case-sensitive whitespace tokens with punctuation and Markdown. Both normalized variants remove Markdown link destinations, apply NFKC and lowercase, drop soft hyphens and tokenize ASCII letters and digits. The first retains internal hyphens and the second splits them.

| File | Whole file, literal / retain / split | Changed lines, literal / retain / split | Interpretation |
|---|---|---|---|
| B | 7 / 9 / 10 | 5 / 5 / 5 | B21 and P37 describe average difficulty. B52's longer match is a skill label. |
| C | 5 / 5 / 5 | 2 / 2 / 2 | C5 and W15 share the policy name. |
| R | 6 / 6 / 6 | 3 / 3 / 3 | R10–12 shares section and format terminology with W9 and W14. The longer arithmetic definition at R43 is unchanged. |
| S | 5 / 11 / 11 | 5 / 11 / 11 | S10 retains bibliographic title, version and date across cells from PDF page 2. S13–14 reaches 2 / 3 / 3. |

I separately compared the sequence of explanations and the example data. F2 is residual ordering of short facts. The revised text carries no copied sentence, close expressive paraphrase, example set, screen instructions, graphic, code or other reference asset. The examples use original values. The local assumptions are identifiable as such.

## New findings

- **X4 · Non-blocking · S10, P28–29,31–32 · overlaps F11.** The new locator pairs §2.2.9 with P29. That page discusses scoring under §2.2.8.1 and starts §2.2.8.2. The student report section §2.2.9 starts on P31 and continues on P32. [W16](https://satsuite.collegeboard.org/scores/what-scores-mean) independently supports the reported score ranges and domain information.
- **X5 · Non-blocking · R71–73 against R23–25,34,51–54 · related to X1/F1.** Read alone, “any fitting” could include `4.37` for 4.37682. The explicit full-length requirement, rejection example and instruction to apply that grammar settle the result in context. The prior condition requiring an item instruction has been removed. This is a precision issue in the summary, with no remaining conflict over when rounding is available.

## Checks

The PR diff and the round-one SAT diff both passed whitespace checks. The clean-room guard passed locally on an export of the pinned commit and on the audit checkout. GitHub reported that all five PR jobs (app, app-e2e, content, dupes and guard) failed to start due to billing or spending limits. No hosted test results were available.
