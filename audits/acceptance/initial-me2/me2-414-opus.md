# ME2.5 #414 final comparison adjudication

**Decision: hold at revision `537e86a3f0a34cf63b7951b6316930980da56437`.** Both blocking flags in `me2-414-sol.md` are sustained, with a changed scope for each. The four other BC flags need a documented disposition and no content change. This report describes similarity against the project's own rules. It draws no legal conclusion and gives no fresh-solve credit.

**Reviewer.** Claude Opus (`claude-opus-5-6`), ROOM-DIRTY-AUDIT under `docs/clean-room/protocol.md`, 2026-12-24. The only other ME2 report read was `me2-414-sol.md`, which was supplied for adjudication, so this review was not blind to its findings.

**Revision check.** The frozen source has no git metadata. All 6,576 blobs in the commit's tree were hashed against the frozen files, with none missing and none different.

## Decisions

| # | Flag | Decision | Content change | Provenance clarification | Written disposition |
| --- | --- | --- | --- | --- | --- |
| 1 | `bc-1-frq-b-q04`, series FRQ | Blocking, pattern on the task axis plus copied direction wording | **Yes** | No | No, a disposition would not be enough |
| 2 | SAT Reading and Writing directions | Blocking on direction wording only. Passages, options and tasks are clear | **Yes, directions only**, unless the owner rules otherwise | **Yes** | Required if any direction is kept |
| 3 | `bc-1-frq-b-q01`, derivative graph FRQ | Theme only | No | No | Yes |
| 4 | `bc-1-mcq-b-q05`, planar distance | Theme only | No | No | Yes |
| 5 | `bc-1-frq-b-q02` part b, tangent line | Theme only, term-driven wording | No | No | Yes |
| 6 | `bc-1-mcq-a-q06`, table introduction | Theme only, term-driven wording | No | No | Yes |
| 7 | `bc-5-frq-b-q04`, series FRQ (new in this review) | Theme only, should-review | No | No | Yes |

## The standard applied

The earlier C0 audits supply these anchors.

- **Questions** (`audits/questions/fable-rc1.md`, section 3, and `astra-rc1.md:35`). Rows are judged on scenario, stimulus, decision and options. *Theme only* covers what the framework dictates, with different facts, reasoning and wording. *Pattern* is a recognizable task construction specific to one sample, even with new values. Pattern findings were changed before release.
- **Wording** (`audits/text/fable-rc2.md:121`). A shared prose run of 10 or more words is blocking, 6 to 9 is should-review, and expected or term-driven matches are notes. That rubric was written for study text. It is used here by analogy because the question audit set no run-length severity.
- **Interface text** (`audits/visual/fable-rc2.md:83`). A string identical to a reference sentence of five or more words is too close, which is blocking. A short autosave caption was changed under this rule (#316).
- **No earlier acceptance covers this case.** `audits/questions/fable-rc1.md`, section 5, reports no run of six words in any stem, option or FRQ prompt apart from table cells. Earlier acceptances covered control labels, notations, terms and generic idioms.
- **Project rules.** `docs/drafting/sat-blueprint-rules.md:492` requires every prompt to be original and bars quotation of other text. Constraint 7 in the protocol lists prose and questions among the things not copied.

## Flag 1: BC 1 series FRQ

Location: `items/calculus-bc/bc-1/bc-1-frq-b-q04.yaml`, stem at line 17, parts at lines 42, 176 and 318. Reference: Calculus CED p. 215 (PDF 220), Question 4, with scoring on PDF 228–229.

| Product part | Closest sample part | Runs of 5 or more tokens | Tokens in those runs / part length |
| --- | --- | --- | ---: |
| a, series by term-by-term integration, opening terms and general term | C | 11 | 11 / 16 |
| b, interval of convergence with work shown | A | 18 | 18 / 19 |
| c, alternating series at a small unit fraction, with an error bound | B | 8, 6, 5 | 19 / 60 |

- **The overlap is broader than first reported.** The Sol report pairs two parts. Part a also matches sample part C, so all three parts have a counterpart and no part of the sample is unused. Only the order changes.
- **What differs.** The product starts from a rational derivative with its own coefficients, while the sample gives the series and integrates it later. The radius, evaluation point, number of terms, bound and point split (3/3/3 against 5/2/2) are different. The sample names the convergence test in its direction and the product does not. This is not a near-copy.
- **Why it is still a pattern.** Each skill is ordinary BC content, but the framework does not dictate this set of three in one question. The series FRQs in BC 2 to BC 5 use other sets. The combined task and the nearly whole direction in part b reinforce each other.
- **Blueprint.** The slot at `blueprints/calculus-bc/bc-1.yaml:1080` fixes the three strands and the archetype `maclaurin-ratio-alt-error`. The slot explains the item's shape but does not clear it. Exam 4 Part E and Exam 5 Part A were changed through recorded slot decisions in the same situation.
- **Contrary precedent considered.** Exam 1 FRQ Parts C to E were accepted with matching topics and step order. Their longest run was 3 words, against 18 here.

**Required change.** The question must stop matching the sample's three tasks one for one, and the directions in parts a, b and c must stop tracking the sample's wording. Rewording alone would leave the pattern. This needs a recorded blueprint slot decision and an independent clean-room revision.

## Flag 2: SAT directions

Reference: SAT Framework v4, sample questions on PDF 61–77. The table covers every Reading and Writing stem, 405 items including pretests.

| Longest run in the stem | Items |
| --- | ---: |
| 10 or more tokens | 233 |
| 6 to 9 tokens | 41 |
| Below 6 | 131 |

The whole stem equals a sample direction, token for token, in 214 items.

| Direction type | Tokens | Whole-stem matches | Reference PDF page | Example |
| --- | ---: | ---: | ---: | --- |
| Standard English Conventions | 15 | 102 | 76, 77 | `items/sat/sat-1/sat-1-r1-q16.yaml` |
| Words in Context, two-noun form | 14 | 48 | 67, 69 | `items/sat/sat-1/sat-1-r1-q01.yaml` |
| Words in Context, short form | 12 | 7 | 67, 69 | `items/sat/sat-3/sat-3-r2-lower-q04.yaml` |
| Rhetorical Synthesis | 14 | 1 | 74 | `items/sat/sat-5/sat-5-r2-upper-q27.yaml` |
| Transitions | 10 | 31 | 75 | `items/sat/sat-1/sat-1-r1-q23.yaml` |
| Main idea | 10 | 7 | 61 | `items/sat/sat-1/sat-1-r1-q09.yaml` |
| Main purpose | 10 | 3 | 70 | `items/sat/sat-1/sat-1-r1-q06.yaml` |
| Logical completion | 7 | 15 | 65 | `items/sat/sat-1/sat-1-r1-q14.yaml` |

- **The count of 103.** This is the exact number of authored items holding the 15-token conventions direction, once each: 21 each in SAT 1, 3, 4 and 5, and 19 in SAT 2. By module it is 33 in RW 1, 35 in RW 2 lower and 35 in RW 2 upper. One of the 103, `sat-1-r2-upper-q17`, adds a clause of its own. The staged question scripts also hold 103.
- **The issue is wider than conventions items.** Another 130 items have a direction run of 10 or more tokens. Eleven further Rhetorical Synthesis items carry the full 14-token direction after a goal sentence of their own.
- **Notes lead-in.** `items/sat/sat-1/sat-1-r1-q25.yaml` has an 11-token match in its notes lead-in (PDF 74). Five other items have a 7-token match there.
- **Substance is clear on this screen.** Outside those lead-ins, no passage or option field shares more than 6 consecutive tokens with the framework, and 344 of 405 items share no run of 4. The example `sat-5-r2-upper-q21` uses an invented archive and a verb-form task. The sample on the same page uses a different subject and tests punctuation. These items are theme only on scenario, stimulus, decision and options.
- **Math stems.** The longest run is 9 tokens, at `items/sat/sat-5/sat-5-m2-upper-q01.yaml`. The reviewed runs of 6 or more are standard mathematical phrasing and need no change.

**Arguments for keeping the directions.** They are short, functional and shared across a whole question type. Part of the conventions direction is the name of the tested domain. Constraint 5 asks for a realistic exam. These reasons are real, and an owner could accept them.

**Why they do not clear the flag here.** The match is whole-sentence, systematic and above both C0 wording anchors. The project's rule names prompts as original. The bank already uses other wording for the same tasks, for example `sat-2-r1-q16` and `sat-2-r1-q17`, so the function does not force this text. The rows closed as false positives in `reviews/sat/batch/screen.yaml` compare our items with each other. They do not address the reference.

**Required change.** Directions with a sample-matching run of 10 or more tokens need independent wording, as does the 11-token notes lead-in. Runs of 6 to 9 tokens need review in the same pass. Passages, options, keys and tasks do not need to change for this finding. The alternative is an explicit owner ruling that excepts standard directions and amends the originality rule. No such ruling was found in the frozen source, and this auditor cannot grant one.

**Provenance.** Of the 214 whole-stem matches, 166 have a statement that names the prompt as the author's composition. The other 48 use narrower statements. All SAT records say published items were not consulted. The matching text does not show that anyone consulted the reference, since these directions are widely known. It does mean that originality of the prompt wording cannot rest on the statement alone. The clean specifications, SAT blueprints and drafting guides contain no run from these directions, so they are not the visible source. The records need to separate the authored passage, options and explanations from the direction wording, and state how the direction was obtained.

## Flags 3 to 7: BC dispositions

| Item | Reference and measurement | Reason for no change |
| --- | --- | --- |
| `bc-1-frq-b-q01`, parts at lines 272 and 359 | CED p. 213 (PDF 218), Q2 A–B. Runs of 9 and 8 tokens | Two of four tasks correspond. The product has a polygonal graph, its own coordinates and anchor value, and accumulation and relative-minimum parts absent from the sample. The sample supplies areas and tangencies, asks for a combined condition, and goes on to an integral and a product derivative. Finding extrema from a derivative graph is a standard framework task. The slot fixes strands, not the sample's figure or data. |
| `bc-1-mcq-b-q05:29` | CED p. 214 (PDF 219), Q3. Run of 12 tokens, of which 4 are coordinate notation, and a second run of 7 | The product is one multiple-choice question that gives positions directly. The sample is a four-part question that gives derivatives and a known point. Component functions, interval and distractors are the product's own. The prose is conventional motion wording. |
| `bc-1-frq-b-q02:144` | CED p. 214 (PDF 219), Q3 A. Run of 13 tokens | The run passes the 10-word line, so it needs a written ruling. Its content words are the mathematical terms of the task. It appears in an implicit-curve question, with a different method and an added approximation. The other three parts do not follow this sample. |
| `bc-1-mcq-a-q06:30` | CED p. 209 (PDF 214), Q16. Run of 10 tokens | The run also passes the 10-word line. It describes a table of function values in standard terms. The product asks for the derivative of a composition, and the sample asks for a definite integral. |
| `bc-5-frq-b-q04`, parts at lines 25, 105 and 190 | CED p. 215 (PDF 220), Q4 B–C. Longest run 6 tokens | Two of three tasks are related: a series for an integral with its general term, and an alternating error below a stated value. The function, evaluation point, direction-of-error question and third task are different. This stays below pattern. Any revision of `bc-1-frq-b-q04` should be screened against it as well as the sample. |

**Why the tangent-line run is treated differently from the SAT directions.** Both pass 10 words. The tangent-line run consists mainly of required mathematical terms, occurs in one part of a different question and was not part of a repeated set. The SAT directions are general instructions, repeated across the bank, under a statement or rule that expressly covers prompts. An owner who prefers a purely numeric rule should also change flags 5 and 6, and flag 4 if notation counts.

## Follow-up classification

| Follow-up | Class | Closes when |
| --- | --- | --- |
| Rework the BC 1 series FRQ | Content and blueprint slot change, blocking | The three-part correspondence and the sustained wording are gone, and both comparison reviewers confirm it |
| Reword the matching SAT directions and the long notes lead-in | Direction text change, blocking unless the owner rules otherwise | A fresh scan covers all 405 Reading and Writing stems and lead-ins, or an owner ruling is recorded |
| Correct SAT provenance scope | Provenance clarification, required under either SAT outcome | Records describe the direction wording accurately |
| Record flags 3 to 7 | Documented disposition | A ruling names each item and reason |

Changed item hashes void the evidence attached to them under the project's own rules. The candidate, papers and comparison evidence must then be renewed at the new revision.

## Reproduction

1. Fetch the two public PDFs named in `specs/calculus/bc-draft.md` and `specs/sat/sources.md`. SHA-256 values were `fd571cdc252c24d33a75ed556ee20d9261ef1ad3dbb718d0caf78acecc8253ca` (Calculus CED) and `e1238b7840eb4c9af93a20e1bc415eafbf316b6a8adc6c131df5345ddca9549b` (SAT Framework). Both equal the values in the Sol report.
2. Extract each with `pdftotext -layout - -` and split on form feeds.
3. Normalize with NFKC and casefold, then tokenize with `re.findall(r'[^\W_]+', text)`.
4. For each authored item, join the `stem` block text. Extend every shared five-token window forward within one reference page and keep the longest run. A whole-stem match means the run length equals the stem length. FRQ parts are measured separately.
5. For passages and options, scan each string alone with four-token windows, extending the longest match at each position without overlap. The per-part run figures for flags 1 and 3 to 7 use the same scan.

## Limits

- The comparison used the two PDFs above. Separate item banks, released exams and practice tests were not compared.
- Exact-token scanning can miss paraphrase, renamed problems and equivalent equations. The seven BC items above and the SAT examples named were read against the samples. The remaining items were screened by scan, and all other BC series FRQs were read for their task sets.
- Paper PDFs were not available in the frozen folder. Paper page findings rest on the Sol report. The staged scripts were scanned only for the conventions direction.
- Figures were compared from their specifications and the extracted page text, not as rendered images. The visual coverage gap in the Sol report remains open.
- Drafting sessions were not inspected, so this report cannot establish how any wording was produced.

Only public reference URLs were requested, and no product data was sent. No product file, git state, build or publication was changed. This report is the only file written.
