# C0.4 · Sample question audit · Astra · rc-1

Independent dirty-room comparison for #103. **250 blocking rows in seven groups**, 10 should-review rows in eight groups and two notes. All blockers are pattern matches. No near-copy was found. A pattern identifies a comparison worth changing or adjudicating. It does not establish copying, intent or legal status.

## Candidate and references

I checked out `rc-1` in the prepared worktree. The release record is `release/CANDIDATE.md` at `64e7c1ab99906dbb6c0046d5991a81e9e1df28b4`. Both sets below are identical and match that record. The first row is the dereferenced commit. The next two are SHA-256 digests under `/home/june/.cache/apcy-rc1/`. I read those two files only for hashing. I inspected the versioned question content, with no build or execution of either artifact or any reference.

| Object | Before | After |
|---|---|---|
| rc-1 commit | `b06755f29361850a8ab27b9c5cc7943c43bd2cab` | `b06755f29361850a8ab27b9c5cc7943c43bd2cab` |
| release.zip | `f0569ace313b5e506076a1fc798953e723f79ca904cca6b1ed24740fc035adcf` | `f0569ace313b5e506076a1fc798953e723f79ca904cca6b1ed24740fc035adcf` |
| Practice_Exam-release-x86_64.AppImage | `8317d72b28071d624b8ff9ac6ff52064fafc00d087bdc92cb2ffa692df6dd74f` | `8317d72b28071d624b8ff9ac6ff52064fafc00d087bdc92cb2ffa692df6dd74f` |

I recomputed each exam hash using the candidate's `tools/apcy/package.py` function `build_package` per `docs/contracts.md`, with its manifest, items, resolved stimuli and FRQ. All five equal both the tracker values supplied for this audit and the release record.

| Exam | Recomputed SHA-256 |
|---|---|
| 1 | `7d3b6ad14cf35c499437f7ed257237d6853c5c71550a30a268ee2eddbe16194c` |
| 2 | `14efd829c8ab340603d44d198e555722e78e200bce51474915e997317bf12477` |
| 3 | `2652418e05098a1ae0589e3b49bfdb02387a3fcca9cc84f33f91fa778980acff` |
| 4 | `544ffa83d8a916f76ffaefc28374bff6c98dd377b2336ae4c3712e307d8641d0` |
| 5 | `381479eba573324f724ea1560853c2ebba14b08b50c6ab2d97d4e7593b1101a3` |

Reference material was local. No reference clones were involved.

- `/home/june/Downloads/ap-cybersecurity-course-and-exam-description.pdf`, SHA-256 `169ac424ba436754de71c2ba2e09541eb43bfaf170435f39f4cec55c67c597da`. Page numbers below are printed. Add seven for one-based PDF pages. MCQs 1–22 occupy pp. 149–158, the FRQ pp. 158–166, the key p. 167, repeated prompts and models pp. 169–170 and the 14 scoring pages pp. 171–184.
- `/tmp/claude-1000/-home-june-ap-cy/d4bdb68c-0949-4167-9f7b-754db5d2e322/scratchpad/ceb.txt`. Fresh Poppler layout extraction of PDF pp. 156–191 was byte-identical to the corresponding text slice. Some rendered details were absent in both, including lists in Q1, Q21, Q22 and source 6. I supplemented the text with in-memory 190 dpi page renders and Tesseract, page segmentation mode 6, on all these pages except blank PDF p. 175. OCR is a second reading and can miss details.
- `/tmp/claude-1000/-home-june-ap-cy/d4bdb68c-0949-4167-9f7b-754db5d2e322/scratchpad/discovery-ced.md`, used for the sample index and structural cross-check. The PDF controls page references.

## How to read the results

I compared the five exam banks, 25 shared records, 30 FRQ sources, 70 one-point prompts with their full scoring materials, 85 topic questions and every problem in 100 generated worksheets with the corresponding answers. The 48 topic worksheet and answer renders were checked separately for text runs and counted once via YAML. I excluded fixtures, general study prose and administrative metadata. A set question inherits its exhibit. A source or shared exhibit has its own row for the evidence alone. The same source can support differently classified tasks.

Each row has four independent judgments. **S** covers setting, actors and stakes. **E** covers the exhibit's form and information. **D** covers the decision, including dependencies across adjacent parts. **O** covers the alternatives and distractor logic regardless of order. **N** means none, including an absent axis. **T** means theme only, including a shared concept, routine format or standard terminology. **P** means pattern, a recognizable task with its evidence, ordered dependency or distractor construction even after changing labels or values. **C** means near-copy, where substantive choices persist with little more than surface substitution. Highest axis wins. Shared form alone, including the R3 split, is insufficient for P. These are comparative judgments, not scores from a lexical threshold.

I used scenario and concept tags, task shapes, actual stems, exhibits, option roles, answer material and the sample key to compare items in both directions. I looked for changed names, values, polarity, supplying the diagnosis in a new stem, and changing the keyed role while preserving a choice family. Generated problems were grouped by common directions and checked for changes in task, data and available responses across seeds. Closest means the strongest functional parallel on that axis, with a representative for ties. A weak nearest neighbor may share only the medium or subject. No item reproduced a complete sample answer by simple inversion of the same evidence.

### Coverage

| Rows | Total | None | Theme only | Pattern | Near-copy |
|---|---:|---:|---:|---:|---:|
| Exam MCQs | 300 | 92 | 206 | 2 | 0 |
| Shared MCQ exhibits | 25 | 3 | 22 | 0 | 0 |
| FRQ sources | 30 | 1 | 29 | 0 | 0 |
| FRQ criteria | 70 | 3 | 60 | 7 | 0 |
| Topic drills | 85 | 35 | 49 | 1 | 0 |
| Generated drills | 1200 | 240 | 720 | 240 | 0 |
| All rows | 1710 | 374 | 1086 | 250 | 0 |

## Findings for filing

Each P row below is an individual blocking finding. Its ID is the group plus its unique row key. The summaries below supply common sanitized filing text. The item tables supply exact paths and start lines, including the seed and problem for every generated instance. Thus a family can be handled together without dropping any occurrence. A review group covering several parts uses the same convention. The two notes classify overlap types, without adding items. Filing and decisions belong to the orchestrator and owner.

| ID | Severity | Class | Our location | Reference | Measurement | Sanitized description |
|---|---|---|---|---|---|---|
| B1 | blocking | pattern | `exams/exam-2/items/q59.yaml:15`, choices L26 | Q2 p. 150 | 1 item, 4/4 command choices, 4-token maximum | A single long listing feeds a four-command permissions decision. Symbolic edits and a different permission delta distinguish the details. Change the combination of evidence and response design. |
| B2 | blocking | pattern | `exams/exam-2/items/q02.yaml:13`, choices L38 | Q14 p. 155 | 1 item, 3/4 attack categories shared, 4-token maximum | A compact address discrepancy log leads to attack identification with most alternatives retained. Changing the network layer changes the key. Reconsider the log and distractors together. |
| B3 | blocking | pattern | `study/drills/unit-5/topic-5.1/items/q01.yaml:14`, choices L19 | Q20 p. 157, also Q11 and Q18 | 1 item, 4/4 mechanism families, 3-token maximum | The four mechanism descriptions preserve the whole contrast set while a different mechanism becomes correct. Rework the alternative set and its relationship to the given symptom. |
| B4 | blocking | pattern | `exams/exam-4/frq.yaml:832`, L886, L939, example L924, sources L206 and L239 | FRQ D p. 166, sources 1 and 3 pp. 158, 160–162, model p. 170, scoring pp. 178–180 | 3 parts, same rule ordinal in a worked edit, 6 exact tokens and 7 after masking | The outbound upload case links diagnosis, a port repair and a follow-up traffic decision. The same worked edit structure survives the changed service and direction. Revisit the three dependencies and example together. |
| B5 | blocking | pattern | `exams/exam-5/frq.yaml:227`, L285, L348, L410, source L58 | FRQ E p. 166, source 4 pp. 162–164, scoring pp. 181–184 | 4 ordered roles, 0 runs of six | The stock lookup log drives a four-stage application analysis. The opening pair and the progression to live monitoring and a separate safeguard remain recognizable. Warning instead of interdiction and a different attack reduce the match. Rework the chain and its scoring dependencies. |
| B6 | blocking | pattern | `study/drills/generated/rule-swap/seed-*-12.md` L5 and each problem below | Q4 p. 151 | 120/120 give four exchanges, 66 five-row and 54 six-row tables, 68 allow and 52 deny outcomes | All seeds combine the same policy-table task with a four-way row exchange. Varying packet values, labels and outcome direction leaves that design intact. Reconsider the template and option construction. |
| B7 | blocking | pattern | `study/drills/generated/request-class/seed-*-12.md` L5 and each problem below | Q11 p. 154 and Q18 p. 157 | 120/120 use all four diagnostic families plus a fifth outcome, 94 positive and 26 negative cases | A redacted request still leads to the same four diagnostic choices across the bank. The extra outcome and single-record format distinguish it. Reconsider the shared choice bank and task pairing across all seeds. |
| R1 | should-review | theme only | `exams/exam-1/frq.yaml:441`, L489, L542 | FRQ C p. 165, scoring pp. 175–177 | 3 adjacent points, no six-token run | Similar permissions progression in the same slot. The print order rule fixes a single target and requires an operational consequence. Check that dependency when revisiting the form. |
| R2 | should-review | theme only | `exams/exam-2/items/q34.yaml:14` | Q16 p. 156 | 4 physical cases, changed rating, 3-token maximum | Similar risk sorting. Visitor frequency and replacement cost supply an independent decision rule. |
| R3 | should-review | theme only | `exams/exam-5/items/q15.yaml:14` | Q21 p. 157 | 1 named factor, 2 trials, 3-token maximum | The stem names a concept assessed by the sample. The two trial results require a different inference. Check for cueing. |
| R4 | should-review | theme only | `exams/exam-3/items/q54.yaml:14` | Q15 p. 155 | 1 shared property in a two-property grid, no 3-token run | Fixed storage width hints at the concept. Our answer also needs repeatability. The choices test both independently. |
| R5 | should-review | theme only | `exams/exam-2/items/q14.yaml:13` | Q8–10 pp. 153–154 | 1 contact request, no 3-token run | Internal-looking mail asks for private contact details. Our single task asks for the sought action, without a pressure sequence. |
| R6 | should-review | theme only | `exams/exam-4/items/q58.yaml:13` | Q14 p. 155 | 1 supplied diagnosis, 3-token maximum | The incident name could cue the tested concept. The drawing and alternatives require tracing delivery, without the sample evidence. |
| R7 | should-review | theme only | `exams/exam-2/frq.yaml:971`, model L996 | Q2 p. 150 | Same terminal mode, 3-token maximum | The ordinary mode value agrees. Separate roster and policy sources drive a constructed answer from another starting state. Check the numeric coincidence alongside B1. |
| R8 | should-review | theme only | `exams/exam-2/stimuli/exam-2-s03.yaml:22` and `exams/exam-2/items/q33.yaml:14` | Q1 p. 149 | 1 shared exposure and rating direction, 3-token maximum in the question record | The visitor-accessible jack is a close scenario parallel. Our item evaluates a single machine-generated assessment with a separate operational cost. |
| N1 | note | theme only | H, L and F locations below | Q4 and FRQ sources 1 and 3 | 67 rows | Repeated table labels, row values and machine-generated fields explain these runs. B6 is evaluated separately on task design. |
| N2 | note | theme only | V6 and N6 locations below | Q22 p. 158 | 2 rows | Standard monitoring vocabulary accounts for two short overlaps in different contexts. |

## Shared text and substitutions

I used NFKC, case folding and maximal ASCII alphanumeric tokens, splitting punctuation and retaining digits, articles and technical terms. I stripped recurring contents footers and joined lower-case line-break hyphenation in the extracted reference. I indexed consecutive six-token windows by page and extended each matching pair in both directions to its maximal common run. I also read the scoring columns separately using the two score headings as boundaries. I searched rendered text fields, including inline code as text, options in source order, evidence, explanations, accessible figure text and the text nodes of 20 SVGs. Fields were separated, with rows and cells flattened within a field. A run across a heading and a data row is explicitly identified. Shared records are scanned once. References to the same run in OCR, layout, multiple log lines or a generated topic render count once per record and run type. Counts are affected records, not occurrence totals.

There are **nine distinct maximal token sequences on 70 records**. There are 34 at length six, 19 at seven, 15 at eight and two at nine. H6–H9 are nested prefixes on different records. Only P6 is linked to the scoring example in B4. The table identifies runs without reprinting the content. Each code also appears beside every applicable item.

| Code | Tokens | Rows | Our locations | Reference | What matched |
|---|---:|---:|---|---|---|
| H6 | 6 | 30 | 1s03 L35–41, 13 packet-trace and 16 rule-swap | Q4 p. 151 | End of table header through initial row action |
| H7 | 7 | 16 | 8 packet-trace and 8 rule-swap | Q4 p. 151 | Same, through direction |
| H8 | 8 | 15 | 2q01 L17–19, 5q11 L27–28, d3.4q02 L21–29, 5 packet-trace and 7 rule-swap | Q4 p. 151 | Same, through protocol |
| H9 | 9 | 2 | packet-trace/09/08 and rule-swap/05/05 | Q4 p. 151 | Same, through port |
| L7 | 7 | 3 | 1S4 L146, 3S6 L158, 5S6 L205 | FRQ source 3 pp. 161–162 | Kernel event and interface fields |
| F6 | 6 | 1 | 2S3 L151 | FRQ source 1 p. 158 | Catch-all row values |
| V6 | 6 | 1 | 2q11 L46 | Q22 p. 158, rendered list | Common monitoring description |
| P6 | 6 | 1 | 4E2 L924 | FRQ D model p. 170 | Worked rule edit with the same ordinal |
| N6 | 6 | 1 | d3.5q01 L43 | Q22 p. 158 | Expanded technical name |

Topic render duplicates occur in `study/drills/unit-3/topic-3.4/worksheet.md:22` and `study/drills/unit-3/topic-3.5/worksheet.md:24`. In the generated table problems H begins on the fourth line after the problem heading. The two longest runs are exhibit boundaries, with no nine-token prose match.

A second pass replaced long hexadecimal strings of at least 16 digits, dotted IPv4 values and digit sequences with typed placeholders, then repeated the six-token search. It found 98 distinct maximal sequences over 369 records, including purely numeric work. The longest was 16 tokens in 5S6, a machine log. Those are screening hits, not literal runs. I also compared roles independent of names, checked changed answer direction and reviewed similar tasks with little word overlap. For example, packet-trace uses the same header family as B6 but asks for the deciding row on a fixed table. The login-window drills add interval bounds, counts and independent context. Neither reproduces the corresponding choice or reasoning sequence.

## Nearest items for each sample

Keys below resolve to the item tables. A lowercase s is a shared MCQ exhibit. Uppercase S is an FRQ source. A leading digit is the exam. The letter d starts a topic drill. Generated keys give family, seed and problem. For a tied family I give one concrete problem. A comparison can appear here without meeting the threshold for a positive axis in its own row.

| Sample · page | S | E | D | O | Why |
|---|---|---|---|---|---|
| 1 · 149 | 2q33 | 2s03 | 2q33 | 2q34 | R8 has the closest network exposure. The alternatives in 2q34 compare different physical objects. |
| 2 · 150 | 2E3 | 2q59 | 2q59 | 2q59 | B1 retains the listing and command selection. R7 independently reaches the same mode in a constructed response. |
| 3 · 150 | 5q60 | 2q14 | 5E1 | 5q60 | A timed operation, message format and model identification occur separately. The decision records in 5q60 supply no competing model list. |
| 4 · 151 | 1q34 | rule-swap/05/05 | rule-swap/01/01 | rule-swap/01/01 | B6. The archive question adds a policy exception. The procedural bank retains the exchange design. |
| 5 · 151–152 | 2q46 | 1q60 | 5q31 | 4q54 | Revision checks, collision conditions and property comparisons occur independently. No repeated multi-function deduction. |
| 6 · 152 | 2q30 | 1q37 | 1q37 | 2q30 | The hatchery uses a pair of checks. The lab weighs recall and copying together. Neither asks for the same single best factor. |
| 7 · 152 | 5q32 | 4S4 | 4B2 | 5q32 | The sample is conceptual. Ours test missing records or timing against separate facts. |
| 8 · 153 | 2q14 | 2q14 | d1.1q02 | d1.1q02 | R5 is the closest message. The drill instead compares two groups with a measured behavior change. |
| 9 · 154 | 1q16 | 1s01 | 1q16 | 4q56 | An authority claim and a countdown replace the central cue. Similar persuasion categories occur without the same stimulus. |
| 10 · 154 | 2q14 | 2q14 | 5q35 | 5q35 | R5 concerns what is sought. The driver's submitted credentials and page interaction determine a different loss. |
| 11 · 154 | 3q17 | 3q17 | request-class/01/06 | request-class/01/06 | B7. The exam asks which session supports a given suspicion, with lookalike paths and session choices. |
| 12 · 155 | 1q30 | 2s02 | 2q23 | 4q53 | These items require selecting observed activity or explaining its timing. None asks for the general investigative value in the same way. |
| 13 · 155 | 5q14 | 4q10 | 3q12 | 4q22 | Trial errors, costs and workload drive separate decisions. The two-by-two choice grid changes the inference. |
| 14 · 155 | 4q58 | 2q02 | 2q02 | 2q02 | B2 preserves much of the contrast set. R6 gives the diagnosis but requires a different consequence. |
| 15 · 155 | 3q54 | 3q54 | 3q54 | 3q54 | R4 is the closest across the board. Its applied setting and independent second property limit the parallel. |
| 16 · 156 | 4q51 | 2q34 | 2q34 | 2q34 | R2 changes the rating and the way exposure is established. The refuge case justifies one rating. |
| 17 · 156 | 3q60 | 4s02 | 3q60 | 5q10 | The opposite capability cue in 3q60 changes the inference. The other choices distinguish groups by motive. No shared incident narrative. |
| 18 · 157 | 5A1 | 2q29 | 5A1 | request-class/01/05 | B7 for choices. B5 uses a different evidence chain from this MCQ. The repair log asks about fields after naming a possible diagnosis. |
| 19 · 157 | 5A4 | 5s01 | 1q56 | 3q43 | Our items test layers, purpose or variants of one transformation. The options do not reproduce the competing control set. |
| 20 · 157 | 5A4 | 2q29 | 2q09 | d5.1q01 | B3 is the choice-family match. The comment-history item instead traces timing and persistence. |
| 21 · 157 | 5q15 | d4.2q02 | 5q15 | 2q30 | R3 supplies the factor. The drill compares pairs and the hatchery offers combinations, not individual labels. |
| 22 · 158 | d3.5q01 | 3q40 | d3.5q01 | d3.5q01 | The incident requires changing the response. Two choices vary an existing detector. N2 concerns vocabulary only. |
| FRQ · 158–166 | 1S1 | 4S6 | 4E2 | none | The print server is the closest multi-service host. B4 has the strongest worked-answer correspondence. There is no option set. |

### FRQ sequence, sources and scoring

The sample uses six sources and 14 points. The reference location key below also identifies the strongest individual counterparts within the FRQs. Source numbering in this section always belongs to the indicated exam or reference. The sample parts have no options.

| Sample part · prompt · scoring pages | Closest setting | Closest evidence | Closest decisions in subpart order | Assessment |
|---|---|---|---|---|
| A · 165 · 171–172 | 3A2 | 3S1 | 3A2, 2D1 | Our install and radio policies govern unrelated operations. |
| B · 165 · 173–174 | 1A1 | 1S1 | 3B1, 1A2 | A separate audit or list linkage is necessary. The second decision needs an account and process rather than an address alone. |
| C · 165 · 175–177 | 1C1 | 1S5 | 3D1, 1C2, 1C3 | R1. The render script requires a launch diagnosis. The transit case fixes the policy and file. |
| D · 166 · 178–180 | 4E1 | 4S5 and 4S6 | 4E1, 4E2, 4E3 | B4. A third test uses a specific unrelated endpoint rather than general impact. |
| E · 166 · 181–184 | 5A1 | 5S2 | 5A1, 5A2, 5A3, 5A4 | B5. The ordered four roles survive, while the target and required evidence differ. |

Reference source locators are 1 p. 158, 2 pp. 159–160, 3 pp. 160–162, 4 pp. 162–164, 5 p. 164 and 6 p. 165. The corresponding nearest evidence types are 5S5, 3S3, 1S1 with 5S6, 5S2, 1S5 and 3S1 respectively. These are type comparisons. The cases, row populations and dependencies differ. Our 30 source records appear individually below.

| Exam | Split A–E | Sequence and source differences |
|---|---|---|
| 1 | 2/2/3/3/4 | S1–2 link the sign-in case and proposed controls first. S5 joins policy for the printer task. S3–4 test rule order and a separate proposed denial. S6 ends on damaged jobs, cost and retention. C is R1. |
| 2 | 2/2/3/3/4 | Radio diagnostics and a map open the orchard case. Firewall work moves to B, account evidence to C, network isolation to D and calibration rights to E. The map and requirements recur across those later parts. |
| 3 | 2/2/3/3/4 | Workflow approval opens. S4 supports account analysis, followed by package and process history. Script launch comes in D. S5–6 close with outbound service differences and preservation of a render path. |
| 4 | 3/4/2/2/3 | Paired scans and inventory open. S4 supports four credential findings. S3 serves both rights and key custody. S5–6 close with the three linked upload tasks in B4. |
| 5 | 4/3/2/3/2 | S1–2 start with B5. Credential findings follow. S5–6 move filtering to C. S4 and operating policy link file access to an application-role comparison at the end. |

The first three splits follow R3. The last two change both weighting and source mapping. I compared each earn and no-earn rule with all 14 scoring pages separately from examples. The longest common span per criterion is two tokens for 38 criteria, three for 28 and four for four. No such rule reaches six. The criterion rows give that maximum and a witness scoring page, with + marking ties, plus the evidence-source numbers and our positive-rule ID. A witness is lexical and may differ from the closest conceptual part. P6 occurs in a positive example, outside the rule text.

## Item register

Each location is relative to the candidate root and one-based. Ref gives the principal sample question numbers or FRQ letters, with a dash where no meaningful counterpart was identified. A plus or slash separates comparisons. Run codes point to the shared-text table. The finding key combines the summary ID and row key. The four axis codes and overall class use N for none, T for theme only, P for pattern and C for near-copy.

### Exam MCQs

| Key | Location | Ref | S | E | D | O | Class | Run | Finding |
|---|---|---|---|---|---|---|---|---|---|
| 1q01 | `exams/exam-1/items/q01.yaml:13` | — | N | N | N | N | N | — | — |
| 1q02 | `exams/exam-1/items/q02.yaml:14` | 13 | T | N | T | N | T | — | — |
| 1q03 | `exams/exam-1/items/q03.yaml:13` | 12/B | N | T | T | N | T | — | — |
| 1q04 | `exams/exam-1/items/q04.yaml:13` | 11/18 | N | T | T | N | T | — | — |
| 1q05 | `exams/exam-1/items/q05.yaml:14` | — | N | N | N | N | N | — | — |
| 1q06 | `exams/exam-1/items/q06.yaml:13` | — | N | N | N | N | N | — | — |
| 1q07 | `exams/exam-1/items/q07.yaml:13` | 2/C | N | T | T | N | T | — | — |
| 1q08 | `exams/exam-1/items/q08.yaml:13` | — | N | N | N | N | N | — | — |
| 1q09 | `exams/exam-1/items/q09.yaml:14` | 1 | N | N | T | N | T | — | — |
| 1q10 | `exams/exam-1/items/q10.yaml:13` | 7 | N | N | T | N | T | — | — |
| 1q11 | `exams/exam-1/items/q11.yaml:13` | 22 | T | N | T | N | T | — | — |
| 1q12 | `exams/exam-1/items/q12.yaml:13` | — | N | N | N | N | N | — | — |
| 1q13 | `exams/exam-1/items/q13.yaml:13` | 4/D | T | N | N | N | T | — | — |
| 1q14 | `exams/exam-1/items/q14.yaml:14` | — | N | N | N | N | N | — | — |
| 1q15 | `exams/exam-1/items/q15.yaml:14` | 8–10 | T | T | T | T | T | — | — |
| 1q16 | `exams/exam-1/items/q16.yaml:14` | 8–10 | T | T | T | T | T | — | — |
| 1q17 | `exams/exam-1/items/q17.yaml:14` | 21+8–10 | T | T | N | N | T | — | — |
| 1q18 | `exams/exam-1/items/q18.yaml:14` | 16 | T | N | N | N | T | — | — |
| 1q19 | `exams/exam-1/items/q19.yaml:13` | — | N | N | N | N | N | — | — |
| 1q20 | `exams/exam-1/items/q20.yaml:14` | — | N | N | N | N | N | — | — |
| 1q21 | `exams/exam-1/items/q21.yaml:13` | 1 | T | N | T | N | T | — | — |
| 1q22 | `exams/exam-1/items/q22.yaml:14` | 14 | T | N | T | N | T | — | — |
| 1q23 | `exams/exam-1/items/q23.yaml:13` | — | N | N | N | N | N | — | — |
| 1q24 | `exams/exam-1/items/q24.yaml:14` | 14 | T | T | N | N | T | — | — |
| 1q25 | `exams/exam-1/items/q25.yaml:14` | 14 | T | T | N | N | T | — | — |
| 1q26 | `exams/exam-1/items/q26.yaml:15` | 13+14 | T | T | T | N | T | — | — |
| 1q27 | `exams/exam-1/items/q27.yaml:14` | — | N | N | N | N | N | — | — |
| 1q28 | `exams/exam-1/items/q28.yaml:14` | 1/7 | T | N | T | T | T | — | — |
| 1q29 | `exams/exam-1/items/q29.yaml:14` | 3 | T | N | T | N | T | — | — |
| 1q30 | `exams/exam-1/items/q30.yaml:13` | 12/B | T | T | T | N | T | — | — |
| 1q31 | `exams/exam-1/items/q31.yaml:14` | 1 | T | N | T | N | T | — | — |
| 1q32 | `exams/exam-1/items/q32.yaml:14` | 4/D | T | T | N | N | T | — | — |
| 1q33 | `exams/exam-1/items/q33.yaml:15` | 4/D | T | T | T | N | T | — | — |
| 1q34 | `exams/exam-1/items/q34.yaml:15` | 4/D | T | T | T | N | T | — | — |
| 1q35 | `exams/exam-1/items/q35.yaml:13` | — | N | N | N | N | N | — | — |
| 1q36 | `exams/exam-1/items/q36.yaml:14` | — | N | N | N | N | N | — | — |
| 1q37 | `exams/exam-1/items/q37.yaml:14` | 6 | T | N | T | T | T | — | — |
| 1q38 | `exams/exam-1/items/q38.yaml:15` | 1 | T | N | N | N | T | — | — |
| 1q39 | `exams/exam-1/items/q39.yaml:13` | 3 | T | N | T | N | T | — | — |
| 1q40 | `exams/exam-1/items/q40.yaml:15` | 16 | T | T | T | T | T | — | — |
| 1q41 | `exams/exam-1/items/q41.yaml:15` | 16 | T | T | N | N | T | — | — |
| 1q42 | `exams/exam-1/items/q42.yaml:14` | 16 | T | T | N | N | T | — | — |
| 1q43 | `exams/exam-1/items/q43.yaml:15` | 16 | T | T | N | N | T | — | — |
| 1q44 | `exams/exam-1/items/q44.yaml:15` | — | N | N | N | N | N | — | — |
| 1q45 | `exams/exam-1/items/q45.yaml:13` | 13 | T | N | N | N | T | — | — |
| 1q46 | `exams/exam-1/items/q46.yaml:14` | 20 | N | N | T | N | T | — | — |
| 1q47 | `exams/exam-1/items/q47.yaml:13` | 3 | T | N | N | N | T | — | — |
| 1q48 | `exams/exam-1/items/q48.yaml:13` | 12/B | N | T | T | N | T | — | — |
| 1q49 | `exams/exam-1/items/q49.yaml:13` | — | N | N | N | N | N | — | — |
| 1q50 | `exams/exam-1/items/q50.yaml:13` | 4/D | N | T | T | N | T | — | — |
| 1q51 | `exams/exam-1/items/q51.yaml:14` | 1+12/B | N | T | T | N | T | — | — |
| 1q52 | `exams/exam-1/items/q52.yaml:14` | 12/B | N | T | T | N | T | — | — |
| 1q53 | `exams/exam-1/items/q53.yaml:14` | 12/B | N | T | N | N | T | — | — |
| 1q54 | `exams/exam-1/items/q54.yaml:14` | — | N | N | N | N | N | — | — |
| 1q55 | `exams/exam-1/items/q55.yaml:14` | — | N | N | N | N | N | — | — |
| 1q56 | `exams/exam-1/items/q56.yaml:14` | 19 | N | N | T | N | T | — | — |
| 1q57 | `exams/exam-1/items/q57.yaml:13` | 1 | N | N | T | N | T | — | — |
| 1q58 | `exams/exam-1/items/q58.yaml:14` | — | N | N | N | N | N | — | — |
| 1q59 | `exams/exam-1/items/q59.yaml:14` | 12/B | T | T | T | N | T | — | — |
| 1q60 | `exams/exam-1/items/q60.yaml:13` | 5 | N | T | T | N | T | — | — |
| 2q01 | `exams/exam-2/items/q01.yaml:13` | 4/D | N | T | T | N | T | H8 | — |
| 2q02 | `exams/exam-2/items/q02.yaml:13` | 14 | T | T | P | P | P | — | B2·2q02 |
| 2q03 | `exams/exam-2/items/q03.yaml:14` | — | N | N | N | N | N | — | — |
| 2q04 | `exams/exam-2/items/q04.yaml:14` | — | N | N | N | N | N | — | — |
| 2q05 | `exams/exam-2/items/q05.yaml:14` | 8–10 | T | N | N | N | T | — | — |
| 2q06 | `exams/exam-2/items/q06.yaml:13` | — | N | N | N | N | N | — | — |
| 2q07 | `exams/exam-2/items/q07.yaml:14` | 17 | N | N | T | N | T | — | — |
| 2q08 | `exams/exam-2/items/q08.yaml:14` | — | N | N | N | N | N | — | — |
| 2q09 | `exams/exam-2/items/q09.yaml:13` | 20 | N | N | T | N | T | — | — |
| 2q10 | `exams/exam-2/items/q10.yaml:13` | 1 | T | N | T | N | T | — | — |
| 2q11 | `exams/exam-2/items/q11.yaml:14` | 22 | T | N | T | N | T | V6 | — |
| 2q12 | `exams/exam-2/items/q12.yaml:14` | — | N | N | N | N | N | — | — |
| 2q13 | `exams/exam-2/items/q13.yaml:15` | — | N | N | N | N | N | — | — |
| 2q14 | `exams/exam-2/items/q14.yaml:13` | 3/8–10 | T | T | T | N | T | — | R5·2q14 |
| 2q15 | `exams/exam-2/items/q15.yaml:13` | — | N | N | N | N | N | — | — |
| 2q16 | `exams/exam-2/items/q16.yaml:13` | 14 | T | N | T | N | T | — | — |
| 2q17 | `exams/exam-2/items/q17.yaml:14` | 17+A | T | T | T | N | T | — | — |
| 2q18 | `exams/exam-2/items/q18.yaml:14` | A | T | T | T | N | T | — | — |
| 2q19 | `exams/exam-2/items/q19.yaml:15` | 16+A | T | T | T | N | T | — | — |
| 2q20 | `exams/exam-2/items/q20.yaml:14` | — | N | N | N | N | N | — | — |
| 2q21 | `exams/exam-2/items/q21.yaml:13` | 15 | N | N | T | N | T | — | — |
| 2q22 | `exams/exam-2/items/q22.yaml:15` | 16 | T | N | N | N | T | — | — |
| 2q23 | `exams/exam-2/items/q23.yaml:15` | 12/B | T | T | T | N | T | — | — |
| 2q24 | `exams/exam-2/items/q24.yaml:14` | 12/B | T | T | N | N | T | — | — |
| 2q25 | `exams/exam-2/items/q25.yaml:14` | 12/B | T | T | T | N | T | — | — |
| 2q26 | `exams/exam-2/items/q26.yaml:15` | 12/B | T | T | T | N | T | — | — |
| 2q27 | `exams/exam-2/items/q27.yaml:13` | 1 | T | N | N | N | T | — | — |
| 2q28 | `exams/exam-2/items/q28.yaml:13` | — | N | N | N | N | N | — | — |
| 2q29 | `exams/exam-2/items/q29.yaml:13` | 11/18 | N | T | T | N | T | — | — |
| 2q30 | `exams/exam-2/items/q30.yaml:14` | 6 | T | N | T | T | T | — | — |
| 2q31 | `exams/exam-2/items/q31.yaml:14` | 13 | T | T | T | N | T | — | — |
| 2q32 | `exams/exam-2/items/q32.yaml:14` | 1 | T | T | N | N | T | — | — |
| 2q33 | `exams/exam-2/items/q33.yaml:14` | 1 | T | T | T | N | T | — | R8·2q33 |
| 2q34 | `exams/exam-2/items/q34.yaml:14` | 16 | T | N | T | T | T | — | R2·2q34 |
| 2q35 | `exams/exam-2/items/q35.yaml:13` | — | N | N | N | N | N | — | — |
| 2q36 | `exams/exam-2/items/q36.yaml:13` | 13 | T | N | T | N | T | — | — |
| 2q37 | `exams/exam-2/items/q37.yaml:13` | — | N | N | N | N | N | — | — |
| 2q38 | `exams/exam-2/items/q38.yaml:14` | — | N | N | N | N | N | — | — |
| 2q39 | `exams/exam-2/items/q39.yaml:14` | 1 | T | T | N | N | T | — | — |
| 2q40 | `exams/exam-2/items/q40.yaml:14` | 1 | T | T | T | N | T | — | — |
| 2q41 | `exams/exam-2/items/q41.yaml:14` | A+1 | T | T | T | N | T | — | — |
| 2q42 | `exams/exam-2/items/q42.yaml:16` | 1 | N | N | T | N | T | — | — |
| 2q43 | `exams/exam-2/items/q43.yaml:14` | — | N | N | N | N | N | — | — |
| 2q44 | `exams/exam-2/items/q44.yaml:13` | 8–10 | T | N | N | N | T | — | — |
| 2q45 | `exams/exam-2/items/q45.yaml:14` | — | N | N | N | N | N | — | — |
| 2q46 | `exams/exam-2/items/q46.yaml:13` | 5 | N | T | T | N | T | — | — |
| 2q47 | `exams/exam-2/items/q47.yaml:14` | 13 | T | N | T | N | T | — | — |
| 2q48 | `exams/exam-2/items/q48.yaml:15` | — | N | N | N | N | N | — | — |
| 2q49 | `exams/exam-2/items/q49.yaml:14` | 1 | N | N | T | N | T | — | — |
| 2q50 | `exams/exam-2/items/q50.yaml:14` | — | N | N | N | N | N | — | — |
| 2q51 | `exams/exam-2/items/q51.yaml:13` | — | N | N | N | N | N | — | — |
| 2q52 | `exams/exam-2/items/q52.yaml:14` | — | N | N | N | N | N | — | — |
| 2q53 | `exams/exam-2/items/q53.yaml:14` | 16 | T | N | N | N | T | — | — |
| 2q54 | `exams/exam-2/items/q54.yaml:13` | 4/D | N | T | T | N | T | — | — |
| 2q55 | `exams/exam-2/items/q55.yaml:14` | — | N | N | N | N | N | — | — |
| 2q56 | `exams/exam-2/items/q56.yaml:13` | 22 | T | N | N | N | T | — | — |
| 2q57 | `exams/exam-2/items/q57.yaml:13` | — | N | N | N | N | N | — | — |
| 2q58 | `exams/exam-2/items/q58.yaml:13` | E | N | N | T | N | T | — | — |
| 2q59 | `exams/exam-2/items/q59.yaml:15` | 2 | T | T | P | P | P | — | B1·2q59 |
| 2q60 | `exams/exam-2/items/q60.yaml:14` | — | N | N | N | N | N | — | — |
| 3q01 | `exams/exam-3/items/q01.yaml:14` | — | N | N | N | N | N | — | — |
| 3q02 | `exams/exam-3/items/q02.yaml:14` | — | N | N | N | N | N | — | — |
| 3q03 | `exams/exam-3/items/q03.yaml:14` | 1 | N | N | T | N | T | — | — |
| 3q04 | `exams/exam-3/items/q04.yaml:13` | — | N | N | N | N | N | — | — |
| 3q05 | `exams/exam-3/items/q05.yaml:14` | 1 | N | N | T | N | T | — | — |
| 3q06 | `exams/exam-3/items/q06.yaml:13` | A | T | N | T | N | T | — | — |
| 3q07 | `exams/exam-3/items/q07.yaml:14` | 13 | T | N | N | N | T | — | — |
| 3q08 | `exams/exam-3/items/q08.yaml:14` | 8–10 | T | N | N | N | T | — | — |
| 3q09 | `exams/exam-3/items/q09.yaml:13` | 1 | T | N | T | N | T | — | — |
| 3q10 | `exams/exam-3/items/q10.yaml:14` | — | N | N | N | N | N | — | — |
| 3q11 | `exams/exam-3/items/q11.yaml:14` | 8–10 | T | N | T | T | T | — | — |
| 3q12 | `exams/exam-3/items/q12.yaml:13` | 13 | T | N | T | N | T | — | — |
| 3q13 | `exams/exam-3/items/q13.yaml:14` | — | N | N | N | N | N | — | — |
| 3q14 | `exams/exam-3/items/q14.yaml:13` | — | N | N | N | N | N | — | — |
| 3q15 | `exams/exam-3/items/q15.yaml:13` | 4/D | N | T | T | N | T | — | — |
| 3q16 | `exams/exam-3/items/q16.yaml:14` | — | N | N | N | N | N | — | — |
| 3q17 | `exams/exam-3/items/q17.yaml:13` | 11/18 | N | T | T | N | T | — | — |
| 3q18 | `exams/exam-3/items/q18.yaml:14` | — | N | N | N | N | N | — | — |
| 3q19 | `exams/exam-3/items/q19.yaml:16` | 2/C | N | T | T | N | T | — | — |
| 3q20 | `exams/exam-3/items/q20.yaml:14` | 2/C | N | T | T | N | T | — | — |
| 3q21 | `exams/exam-3/items/q21.yaml:14` | 2/C | N | T | N | N | T | — | — |
| 3q22 | `exams/exam-3/items/q22.yaml:14` | — | N | N | N | N | N | — | — |
| 3q23 | `exams/exam-3/items/q23.yaml:13` | — | N | N | N | N | N | — | — |
| 3q24 | `exams/exam-3/items/q24.yaml:14` | A | T | N | T | N | T | — | — |
| 3q25 | `exams/exam-3/items/q25.yaml:13` | 12/B | T | T | T | N | T | — | — |
| 3q26 | `exams/exam-3/items/q26.yaml:13` | — | N | N | N | N | N | — | — |
| 3q27 | `exams/exam-3/items/q27.yaml:14` | 8–10 | T | T | T | N | T | — | — |
| 3q28 | `exams/exam-3/items/q28.yaml:14` | 8–10 | T | T | N | N | T | — | — |
| 3q29 | `exams/exam-3/items/q29.yaml:14` | 8–10 | T | T | T | N | T | — | — |
| 3q30 | `exams/exam-3/items/q30.yaml:15` | — | N | N | N | N | N | — | — |
| 3q31 | `exams/exam-3/items/q31.yaml:13` | 14 | T | N | T | N | T | — | — |
| 3q32 | `exams/exam-3/items/q32.yaml:13` | 5 | N | T | T | N | T | — | — |
| 3q33 | `exams/exam-3/items/q33.yaml:14` | — | N | N | N | N | N | — | — |
| 3q34 | `exams/exam-3/items/q34.yaml:14` | — | N | N | N | N | N | — | — |
| 3q35 | `exams/exam-3/items/q35.yaml:15` | — | N | N | N | N | N | — | — |
| 3q36 | `exams/exam-3/items/q36.yaml:14` | — | N | N | N | N | N | — | — |
| 3q37 | `exams/exam-3/items/q37.yaml:13` | 5 | N | T | T | N | T | — | — |
| 3q38 | `exams/exam-3/items/q38.yaml:14` | 5 | N | T | T | N | T | — | — |
| 3q39 | `exams/exam-3/items/q39.yaml:15` | 4/D | N | T | T | N | T | — | — |
| 3q40 | `exams/exam-3/items/q40.yaml:13` | 22 | T | N | T | N | T | — | — |
| 3q41 | `exams/exam-3/items/q41.yaml:13` | 3 | T | N | T | N | T | — | — |
| 3q42 | `exams/exam-3/items/q42.yaml:15` | 19 | T | T | N | N | T | — | — |
| 3q43 | `exams/exam-3/items/q43.yaml:15` | 19 | T | T | T | N | T | — | — |
| 3q44 | `exams/exam-3/items/q44.yaml:14` | 19 | T | T | T | N | T | — | — |
| 3q45 | `exams/exam-3/items/q45.yaml:14` | E+19 | T | T | T | N | T | — | — |
| 3q46 | `exams/exam-3/items/q46.yaml:13` | — | N | N | N | N | N | — | — |
| 3q47 | `exams/exam-3/items/q47.yaml:13` | 13 | T | N | T | N | T | — | — |
| 3q48 | `exams/exam-3/items/q48.yaml:15` | 3 | T | N | N | N | T | — | — |
| 3q49 | `exams/exam-3/items/q49.yaml:13` | A | T | N | T | N | T | — | — |
| 3q50 | `exams/exam-3/items/q50.yaml:15` | 14 | T | T | N | N | T | — | — |
| 3q51 | `exams/exam-3/items/q51.yaml:14` | 14 | T | T | T | N | T | — | — |
| 3q52 | `exams/exam-3/items/q52.yaml:15` | 1 | T | N | N | N | T | — | — |
| 3q53 | `exams/exam-3/items/q53.yaml:14` | — | N | N | N | N | N | — | — |
| 3q54 | `exams/exam-3/items/q54.yaml:14` | 15 | N | N | T | T | T | — | R4·3q54 |
| 3q55 | `exams/exam-3/items/q55.yaml:13` | 16 | T | N | T | N | T | — | — |
| 3q56 | `exams/exam-3/items/q56.yaml:14` | 13 | N | N | T | N | T | — | — |
| 3q57 | `exams/exam-3/items/q57.yaml:13` | — | N | N | N | N | N | — | — |
| 3q58 | `exams/exam-3/items/q58.yaml:13` | 4/D | T | N | N | N | T | — | — |
| 3q59 | `exams/exam-3/items/q59.yaml:14` | — | N | N | N | N | N | — | — |
| 3q60 | `exams/exam-3/items/q60.yaml:14` | 17 | N | N | T | T | T | — | — |
| 4q01 | `exams/exam-4/items/q01.yaml:13` | 22 | T | N | N | N | T | — | — |
| 4q02 | `exams/exam-4/items/q02.yaml:13` | 2/C | N | T | N | N | T | — | — |
| 4q03 | `exams/exam-4/items/q03.yaml:13` | 12/B | N | T | T | N | T | — | — |
| 4q04 | `exams/exam-4/items/q04.yaml:14` | — | N | N | N | N | N | — | — |
| 4q05 | `exams/exam-4/items/q05.yaml:13` | 12 | N | T | N | N | T | — | — |
| 4q06 | `exams/exam-4/items/q06.yaml:14` | 13 | T | N | N | N | T | — | — |
| 4q07 | `exams/exam-4/items/q07.yaml:13` | — | N | N | N | N | N | — | — |
| 4q08 | `exams/exam-4/items/q08.yaml:14` | 7 | T | N | N | N | T | — | — |
| 4q09 | `exams/exam-4/items/q09.yaml:13` | 1 | N | N | T | N | T | — | — |
| 4q10 | `exams/exam-4/items/q10.yaml:14` | 13 | T | N | T | N | T | — | — |
| 4q11 | `exams/exam-4/items/q11.yaml:13` | 22 | T | N | N | N | T | — | — |
| 4q12 | `exams/exam-4/items/q12.yaml:14` | — | N | N | N | N | N | — | — |
| 4q13 | `exams/exam-4/items/q13.yaml:14` | 3 | T | N | N | N | T | — | — |
| 4q14 | `exams/exam-4/items/q14.yaml:13` | 12/B | T | T | T | N | T | — | — |
| 4q15 | `exams/exam-4/items/q15.yaml:14` | 22 | T | N | N | N | T | — | — |
| 4q16 | `exams/exam-4/items/q16.yaml:14` | 11/18 | N | T | T | N | T | — | — |
| 4q17 | `exams/exam-4/items/q17.yaml:14` | 1+11/18 | N | T | T | N | T | — | — |
| 4q18 | `exams/exam-4/items/q18.yaml:14` | 12/B+11/18 | T | T | N | N | T | — | — |
| 4q19 | `exams/exam-4/items/q19.yaml:13` | 4/D | T | N | N | N | T | — | — |
| 4q20 | `exams/exam-4/items/q20.yaml:14` | — | N | N | N | N | N | — | — |
| 4q21 | `exams/exam-4/items/q21.yaml:13` | — | N | N | N | N | N | — | — |
| 4q22 | `exams/exam-4/items/q22.yaml:14` | 13 | T | N | T | N | T | — | — |
| 4q23 | `exams/exam-4/items/q23.yaml:13` | 1 | N | N | T | N | T | — | — |
| 4q24 | `exams/exam-4/items/q24.yaml:14` | — | N | N | N | N | N | — | — |
| 4q25 | `exams/exam-4/items/q25.yaml:14` | 6+17 | T | T | N | N | T | — | — |
| 4q26 | `exams/exam-4/items/q26.yaml:14` | 8–10+17 | T | T | N | N | T | — | — |
| 4q27 | `exams/exam-4/items/q27.yaml:14` | 17 | N | T | T | N | T | — | — |
| 4q28 | `exams/exam-4/items/q28.yaml:16` | — | N | N | N | N | N | — | — |
| 4q29 | `exams/exam-4/items/q29.yaml:14` | 13 | T | N | N | N | T | — | — |
| 4q30 | `exams/exam-4/items/q30.yaml:13` | 1 | T | N | T | N | T | — | — |
| 4q31 | `exams/exam-4/items/q31.yaml:13` | 16 | T | N | N | N | T | — | — |
| 4q32 | `exams/exam-4/items/q32.yaml:13` | 14 | T | N | N | N | T | — | — |
| 4q33 | `exams/exam-4/items/q33.yaml:15` | 1+16 | T | T | T | N | T | — | — |
| 4q34 | `exams/exam-4/items/q34.yaml:15` | 16 | T | T | N | N | T | — | — |
| 4q35 | `exams/exam-4/items/q35.yaml:15` | 16 | T | T | N | N | T | — | — |
| 4q36 | `exams/exam-4/items/q36.yaml:14` | 16 | T | T | N | N | T | — | — |
| 4q37 | `exams/exam-4/items/q37.yaml:14` | 12/B | T | T | T | N | T | — | — |
| 4q38 | `exams/exam-4/items/q38.yaml:13` | 4/D | N | T | T | N | T | — | — |
| 4q39 | `exams/exam-4/items/q39.yaml:13` | 14 | T | N | T | N | T | — | — |
| 4q40 | `exams/exam-4/items/q40.yaml:13` | A | T | N | T | N | T | — | — |
| 4q41 | `exams/exam-4/items/q41.yaml:14` | 19 | N | N | T | N | T | — | — |
| 4q42 | `exams/exam-4/items/q42.yaml:14` | 1 | T | N | N | N | T | — | — |
| 4q43 | `exams/exam-4/items/q43.yaml:15` | 3 | T | N | T | N | T | — | — |
| 4q44 | `exams/exam-4/items/q44.yaml:14` | 14 | T | N | N | N | T | — | — |
| 4q45 | `exams/exam-4/items/q45.yaml:15` | — | N | N | N | N | N | — | — |
| 4q46 | `exams/exam-4/items/q46.yaml:14` | — | N | N | N | N | N | — | — |
| 4q47 | `exams/exam-4/items/q47.yaml:14` | — | N | N | N | N | N | — | — |
| 4q48 | `exams/exam-4/items/q48.yaml:13` | — | N | N | N | N | N | — | — |
| 4q49 | `exams/exam-4/items/q49.yaml:14` | 1 | T | N | N | N | T | — | — |
| 4q50 | `exams/exam-4/items/q50.yaml:13` | — | N | N | N | N | N | — | — |
| 4q51 | `exams/exam-4/items/q51.yaml:14` | 16 | T | N | T | T | T | — | — |
| 4q52 | `exams/exam-4/items/q52.yaml:13` | 13 | N | N | T | N | T | — | — |
| 4q53 | `exams/exam-4/items/q53.yaml:14` | 12/B | T | T | T | N | T | — | — |
| 4q54 | `exams/exam-4/items/q54.yaml:14` | 5+12/B | T | T | T | N | T | — | — |
| 4q55 | `exams/exam-4/items/q55.yaml:14` | 12/B | T | T | N | N | T | — | — |
| 4q56 | `exams/exam-4/items/q56.yaml:14` | 8–10 | T | N | T | T | T | — | — |
| 4q57 | `exams/exam-4/items/q57.yaml:13` | 5 | N | T | N | N | T | — | — |
| 4q58 | `exams/exam-4/items/q58.yaml:13` | 14 | T | T | T | N | T | — | R6·4q58 |
| 4q59 | `exams/exam-4/items/q59.yaml:13` | — | N | N | N | N | N | — | — |
| 4q60 | `exams/exam-4/items/q60.yaml:14` | — | N | N | N | N | N | — | — |
| 5q01 | `exams/exam-5/items/q01.yaml:13` | — | N | N | N | N | N | — | — |
| 5q02 | `exams/exam-5/items/q02.yaml:15` | — | N | N | N | N | N | — | — |
| 5q03 | `exams/exam-5/items/q03.yaml:13` | — | N | N | N | N | N | — | — |
| 5q04 | `exams/exam-5/items/q04.yaml:14` | — | N | N | N | N | N | — | — |
| 5q05 | `exams/exam-5/items/q05.yaml:15` | — | N | N | N | N | N | — | — |
| 5q06 | `exams/exam-5/items/q06.yaml:14` | 1 | N | N | T | N | T | — | — |
| 5q07 | `exams/exam-5/items/q07.yaml:16` | — | N | N | N | N | N | — | — |
| 5q08 | `exams/exam-5/items/q08.yaml:13` | 16 | T | N | N | N | T | — | — |
| 5q09 | `exams/exam-5/items/q09.yaml:13` | 1 | T | N | T | N | T | — | — |
| 5q10 | `exams/exam-5/items/q10.yaml:14` | 17 | N | N | T | T | T | — | — |
| 5q11 | `exams/exam-5/items/q11.yaml:15` | 1/4 | T | T | N | N | T | H8 | — |
| 5q12 | `exams/exam-5/items/q12.yaml:13` | — | N | N | N | N | N | — | — |
| 5q13 | `exams/exam-5/items/q13.yaml:14` | A | T | N | N | N | T | — | — |
| 5q14 | `exams/exam-5/items/q14.yaml:13` | 13 | T | N | T | N | T | — | — |
| 5q15 | `exams/exam-5/items/q15.yaml:14` | 21 | T | N | T | N | T | — | R3·5q15 |
| 5q16 | `exams/exam-5/items/q16.yaml:13` | — | N | N | N | N | N | — | — |
| 5q17 | `exams/exam-5/items/q17.yaml:14` | 1 | T | N | T | N | T | — | — |
| 5q18 | `exams/exam-5/items/q18.yaml:14` | 19 | T | T | N | N | T | — | — |
| 5q19 | `exams/exam-5/items/q19.yaml:15` | 19 | T | T | T | N | T | — | — |
| 5q20 | `exams/exam-5/items/q20.yaml:14` | 19 | T | T | N | N | T | — | — |
| 5q21 | `exams/exam-5/items/q21.yaml:14` | 3 | T | N | N | N | T | — | — |
| 5q22 | `exams/exam-5/items/q22.yaml:14` | 22 | T | N | N | N | T | — | — |
| 5q23 | `exams/exam-5/items/q23.yaml:14` | — | N | N | N | N | N | — | — |
| 5q24 | `exams/exam-5/items/q24.yaml:13` | — | N | N | N | N | N | — | — |
| 5q25 | `exams/exam-5/items/q25.yaml:14` | A | T | N | T | N | T | — | — |
| 5q26 | `exams/exam-5/items/q26.yaml:14` | 14 | T | T | N | N | T | — | — |
| 5q27 | `exams/exam-5/items/q27.yaml:14` | 14 | T | T | T | N | T | — | — |
| 5q28 | `exams/exam-5/items/q28.yaml:14` | 13+14 | T | T | N | N | T | — | — |
| 5q29 | `exams/exam-5/items/q29.yaml:13` | 11/18 | N | T | T | N | T | — | — |
| 5q30 | `exams/exam-5/items/q30.yaml:13` | 4/D | N | T | T | N | T | — | — |
| 5q31 | `exams/exam-5/items/q31.yaml:14` | 5 | N | N | T | N | T | — | — |
| 5q32 | `exams/exam-5/items/q32.yaml:13` | 7/12/B | T | T | T | T | T | — | — |
| 5q33 | `exams/exam-5/items/q33.yaml:13` | — | N | N | N | N | N | — | — |
| 5q34 | `exams/exam-5/items/q34.yaml:15` | 17 | N | N | T | N | T | — | — |
| 5q35 | `exams/exam-5/items/q35.yaml:14` | 8–10 | T | T | T | T | T | — | — |
| 5q36 | `exams/exam-5/items/q36.yaml:15` | 8–10/21 | T | T | T | T | T | — | — |
| 5q37 | `exams/exam-5/items/q37.yaml:14` | 21+8–10 | T | T | N | N | T | — | — |
| 5q38 | `exams/exam-5/items/q38.yaml:15` | 8–10 | T | T | T | T | T | — | — |
| 5q39 | `exams/exam-5/items/q39.yaml:14` | — | N | N | N | N | N | — | — |
| 5q40 | `exams/exam-5/items/q40.yaml:13` | — | N | N | N | N | N | — | — |
| 5q41 | `exams/exam-5/items/q41.yaml:14` | — | N | N | N | N | N | — | — |
| 5q42 | `exams/exam-5/items/q42.yaml:13` | — | N | N | N | N | N | — | — |
| 5q43 | `exams/exam-5/items/q43.yaml:15` | 5+2/C·5 | N | T | T | N | T | — | — |
| 5q44 | `exams/exam-5/items/q44.yaml:14` | 2/C·5 | N | T | N | N | T | — | — |
| 5q45 | `exams/exam-5/items/q45.yaml:15` | 2/C+2/C·5 | N | T | T | N | T | — | — |
| 5q46 | `exams/exam-5/items/q46.yaml:13` | 22 | T | N | T | N | T | — | — |
| 5q47 | `exams/exam-5/items/q47.yaml:13` | 16 | T | N | T | N | T | — | — |
| 5q48 | `exams/exam-5/items/q48.yaml:14` | 4/D | T | N | N | N | T | — | — |
| 5q49 | `exams/exam-5/items/q49.yaml:14` | 1 | T | T | N | N | T | — | — |
| 5q50 | `exams/exam-5/items/q50.yaml:14` | 4/D+1 | T | T | T | N | T | — | — |
| 5q51 | `exams/exam-5/items/q51.yaml:14` | 1 | T | T | N | N | T | — | — |
| 5q52 | `exams/exam-5/items/q52.yaml:14` | 1 | N | N | T | N | T | — | — |
| 5q53 | `exams/exam-5/items/q53.yaml:14` | — | N | N | N | N | N | — | — |
| 5q54 | `exams/exam-5/items/q54.yaml:14` | — | N | N | N | N | N | — | — |
| 5q55 | `exams/exam-5/items/q55.yaml:14` | — | N | N | N | N | N | — | — |
| 5q56 | `exams/exam-5/items/q56.yaml:13` | 12/B | N | T | T | N | T | — | — |
| 5q57 | `exams/exam-5/items/q57.yaml:13` | 19 | N | N | T | N | T | — | — |
| 5q58 | `exams/exam-5/items/q58.yaml:13` | — | N | N | N | N | N | — | — |
| 5q59 | `exams/exam-5/items/q59.yaml:14` | — | N | N | N | N | N | — | — |
| 5q60 | `exams/exam-5/items/q60.yaml:15` | 3 | T | N | T | N | T | — | — |

### Shared MCQ exhibits

| Key | Location | MCQs | Ref | S | E | D | O | Class | Run | Finding |
|---|---|---|---|---|---|---|---|---|---|---|
| 1s01 | `exams/exam-1/stimuli/exam-1-s01.yaml:6` | 15–17 | 8–10 | T | T | N | N | T | — | — |
| 1s02 | `exams/exam-1/stimuli/exam-1-s02.yaml:6` | 24–26 | 14 | T | T | N | N | T | — | — |
| 1s03 | `exams/exam-1/stimuli/exam-1-s03.yaml:6` | 32–34 | 4/D | T | T | N | N | T | H6 | — |
| 1s04 | `exams/exam-1/stimuli/exam-1-s04.yaml:6` | 40–43 | 16 | T | T | N | N | T | — | — |
| 1s05 | `exams/exam-1/stimuli/exam-1-s05.yaml:6` | 51–53 | 12/B | N | T | N | N | T | — | — |
| 2s01 | `exams/exam-2/stimuli/exam-2-s01.yaml:6` | 17–19 | A | T | T | N | N | T | — | — |
| 2s02 | `exams/exam-2/stimuli/exam-2-s02.yaml:6` | 23–26 | 12/B | T | T | N | N | T | — | — |
| 2s03 | `exams/exam-2/stimuli/exam-2-s03.yaml:6` | 31–33 | 1 | T | T | N | N | T | — | — |
| 2s04 | `exams/exam-2/stimuli/exam-2-s04.yaml:6` | 39–41 | 1 | T | T | N | N | T | — | — |
| 2s05 | `exams/exam-2/stimuli/exam-2-s05.yaml:6` | 48–50 | — | N | N | N | N | N | — | — |
| 3s01 | `exams/exam-3/stimuli/exam-3-s01.yaml:6` | 19–21 | 2/C | N | T | N | N | T | — | — |
| 3s02 | `exams/exam-3/stimuli/exam-3-s02.yaml:6` | 27–29 | 8–10 | T | T | N | N | T | — | — |
| 3s03 | `exams/exam-3/stimuli/exam-3-s03.yaml:6` | 34–36 | — | N | N | N | N | N | — | — |
| 3s04 | `exams/exam-3/stimuli/exam-3-s04.yaml:6` | 42–45 | 19 | T | T | N | N | T | — | — |
| 3s05 | `exams/exam-3/stimuli/exam-3-s05.yaml:6` | 50–52 | 14 | T | T | N | N | T | — | — |
| 4s01 | `exams/exam-4/stimuli/exam-4-s01.yaml:6` | 16–18 | 11/18 | N | T | N | N | T | — | — |
| 4s02 | `exams/exam-4/stimuli/exam-4-s02.yaml:6` | 25–27 | 17 | N | T | N | N | T | — | — |
| 4s03 | `exams/exam-4/stimuli/exam-4-s03.yaml:6` | 33–36 | 16 | T | T | N | N | T | — | — |
| 4s04 | `exams/exam-4/stimuli/exam-4-s04.yaml:6` | 44–46 | — | N | N | N | N | N | — | — |
| 4s05 | `exams/exam-4/stimuli/exam-4-s05.yaml:6` | 53–55 | 12/B | T | T | N | N | T | — | — |
| 5s01 | `exams/exam-5/stimuli/exam-5-s01.yaml:6` | 18–20 | 19 | T | T | N | N | T | — | — |
| 5s02 | `exams/exam-5/stimuli/exam-5-s02.yaml:6` | 26–28 | 14 | T | T | N | N | T | — | — |
| 5s03 | `exams/exam-5/stimuli/exam-5-s03.yaml:6` | 35–38 | 8–10 | T | T | N | N | T | — | — |
| 5s04 | `exams/exam-5/stimuli/exam-5-s04.yaml:6` | 43–45 | 2/C·5 | N | T | N | N | T | — | — |
| 5s05 | `exams/exam-5/stimuli/exam-5-s05.yaml:6` | 49–51 | 1 | T | T | N | N | T | — | — |

### FRQ sources

| Key | Location | Source title | Ref | S | E | D | O | Class | Run | Finding |
|---|---|---|---|---|---|---|---|---|---|---|
| 1S1 | `exams/exam-1/frq.yaml:6` | Device profile and release service sign-ins | B | T | T | N | N | T | — | — |
| 1S2 | `exams/exam-1/frq.yaml:44` | Incident findings and operating rules | A | T | T | N | N | T | — | — |
| 1S3 | `exams/exam-1/frq.yaml:116` | Inbound firewall rules on press-elm | D | T | T | N | N | T | — | — |
| 1S4 | `exams/exam-1/frq.yaml:134` | Connection decisions on press-elm | D | T | T | N | N | T | L7 | — |
| 1S5 | `exams/exam-1/frq.yaml:156` | Spool directory on press-elm | C | T | T | N | N | T | — | — |
| 1S6 | `exams/exam-1/frq.yaml:181` | File activity and security alerts on press-elm | E | N | T | N | N | T | — | — |
| 2S1 | `exams/exam-2/frq.yaml:6` | Orchard map, network segments and requirements | 1 | T | N | N | N | T | — | — |
| 2S2 | `exams/exam-2/frq.yaml:88` | dew-hub sensor radio diagnostics | — | N | N | N | N | N | — | — |
| 2S3 | `exams/exam-2/frq.yaml:127` | dew-hub local firewall rules | D | T | T | N | N | T | F6 | — |
| 2S4 | `exams/exam-2/frq.yaml:153` | dew-hub console sign-ins | B | T | T | N | N | T | — | — |
| 2S5 | `exams/exam-2/frq.yaml:192` | Confirmed credential exposure report | B | T | N | N | N | T | — | — |
| 2S6 | `exams/exam-2/frq.yaml:218` | Calibration file ownership and group membership | C | T | T | N | N | T | — | — |
| 3S1 | `exams/exam-3/frq.yaml:6` | Celgrove Studio render workflow | A | T | T | N | N | T | — | — |
| 3S2 | `exams/exam-3/frq.yaml:37` | Batch directory at the failed launch | C | T | T | N | N | T | — | — |
| 3S3 | `exams/exam-3/frq.yaml:65` | Installation and process history | source 2/E | N | T | N | N | T | — | — |
| 3S4 | `exams/exam-3/frq.yaml:93` | Sign-in results and an independent audit finding | B | T | T | N | N | T | — | — |
| 3S5 | `exams/exam-3/frq.yaml:119` | Host firewall on cel-forge | D | T | T | N | N | T | — | — |
| 3S6 | `exams/exam-3/frq.yaml:145` | Transfer decisions on cel-forge | D | T | T | N | N | T | L7 | — |
| 4S1 | `exams/exam-4/frq.yaml:6` | Wireless scans recorded by cairn-kit | 14 | T | N | N | N | T | — | — |
| 4S2 | `exams/exam-4/frq.yaml:47` | Approved access points and known nearby networks | 14 | T | N | N | N | T | — | — |
| 4S3 | `exams/exam-4/frq.yaml:78` | Working folder, accounts and key custody notice | C | T | T | N | N | T | — | — |
| 4S4 | `exams/exam-4/frq.yaml:153` | Password incident findings for cairn-kit | 7 | T | N | N | N | T | — | — |
| 4S5 | `exams/exam-4/frq.yaml:206` | Outbound firewall events on cairn-kit | D | T | T | N | N | T | — | — |
| 4S6 | `exams/exam-4/frq.yaml:239` | Outbound rules and required services for cairn-kit | D | T | T | N | N | T | — | — |
| 5S1 | `exams/exam-5/frq.yaml:6` | Stockroom operations on tally-bay | A | T | T | N | N | T | — | — |
| 5S2 | `exams/exam-5/frq.yaml:58` | Part number checks on tally-bay | E | T | T | N | N | T | — | — |
| 5S3 | `exams/exam-5/frq.yaml:91` | Findings from the staff sign-in investigation | 7 | T | N | N | N | T | — | — |
| 5S4 | `exams/exam-5/frq.yaml:146` | Inventory files on tally-bay | C | T | T | N | N | T | — | — |
| 5S5 | `exams/exam-5/frq.yaml:173` | Incoming firewall rules on tally-bay | D | T | T | N | N | T | — | — |
| 5S6 | `exams/exam-5/frq.yaml:193` | Blocked connections and comparison tests | D | T | T | N | N | T | L7 | — |

### FRQ criteria

| Key | Location | Sources | Credit rule ID | Rule tokens @ page | Ref | S | E | D | O | Class | Run | Finding |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1A1 | `exams/exam-1/frq.yaml:205` | S1, S2 | `online-dictionary-guessing` | 2 @ 171+ | B/7 | T | T | T | N | T | — | — |
| 1A2 | `exams/exam-1/frq.yaml:264` | S1, S2 | `linked-finding` | 3 @ 178+ | B/7 | T | T | N | N | T | — | — |
| 1B1 | `exams/exam-1/frq.yaml:323` | S2 | `limited-trials` | 3 @ 171+ | A/B | T | N | T | N | T | — | — |
| 1B2 | `exams/exam-1/frq.yaml:372` | S1, S2 | `paired-safeguards` | 2 @ 171+ | A/B | T | T | T | N | T | — | — |
| 1C1 | `exams/exam-1/frq.yaml:441` | S5 | `edit-bit` | 3 @ 176 | C | T | T | T | N | T | — | R1·1C1 |
| 1C2 | `exams/exam-1/frq.yaml:489` | S2, S5 | `protect-order` | 3 @ 171+ | C | T | T | T | N | T | — | R1·1C2 |
| 1C3 | `exams/exam-1/frq.yaml:542` | S2, S5 | `restrict-queue` | 3 @ 179 | C | T | T | T | N | T | — | R1·1C3 |
| 1D1 | `exams/exam-1/frq.yaml:594` | S3, S4 | `first-match` | 2 @ 171+ | D | T | T | T | N | T | — | — |
| 1D2 | `exams/exam-1/frq.yaml:657` | S2, S3 | `refusal-first` | 3 @ 175 | D | T | T | T | N | T | — | — |
| 1D3 | `exams/exam-1/frq.yaml:721` | S2, S3, S4 | `printer-retained` | 2 @ 172+ | D | T | T | T | N | T | — | — |
| 1E1 | `exams/exam-1/frq.yaml:790` | S6 | `payment-demand` | 2 @ 171+ | E | N | T | T | N | T | — | — |
| 1E2 | `exams/exam-1/frq.yaml:840` | S6 | `change-sequence` | 2 @ 171+ | E | N | T | T | N | T | — | — |
| 1E3 | `exams/exam-1/frq.yaml:900` | S2, S6 | `monitor-job-integrity` | 3 @ 179 | E | N | T | T | N | T | — | — |
| 1E4 | `exams/exam-1/frq.yaml:974` | S6 | `isolate-copy` | 3 @ 171+ | E | N | T | N | N | T | — | — |
| 2A1 | `exams/exam-2/frq.yaml:256` | S2 | `ai-jamming` | 2 @ 172+ | E | N | T | N | N | T | — | — |
| 2A2 | `exams/exam-2/frq.yaml:320` | S1, S2 | `aii-scan-north` | 2 @ 171+ | — | N | N | N | N | N | — | — |
| 2B1 | `exams/exam-2/frq.yaml:379` | S1, S3 | `bi-allowed` | 3 @ 183 | D | T | T | T | N | T | — | — |
| 2B2 | `exams/exam-2/frq.yaml:442` | S1, S3 | `bii-limit-source` | 2 @ 171+ | D | T | T | T | N | T | — | — |
| 2C1 | `exams/exam-2/frq.yaml:503` | S4, S5 | `ci-stuffing` | 3 @ 178+ | B | T | T | T | N | T | — | — |
| 2C2 | `exams/exam-2/frq.yaml:572` | S4 | `cii-origin` | 2 @ 171+ | B | T | T | T | N | T | — | — |
| 2C3 | `exams/exam-2/frq.yaml:635` | S4, S5 | `ciii-possession` | 2 @ 172+ | B | T | T | N | N | T | — | — |
| 2D1 | `exams/exam-2/frq.yaml:690` | S1 | `di-two-settings` | 3 @ 172 | A | N | N | T | N | T | — | — |
| 2D2 | `exams/exam-2/frq.yaml:745` | S1 | `dii-confined` | 2 @ 171+ | — | N | N | N | N | N | — | — |
| 2D3 | `exams/exam-2/frq.yaml:798` | S1 | `diii-subnet` | 4 @ 174 | — | N | N | N | N | N | — | — |
| 2E1 | `exams/exam-2/frq.yaml:868` | S1, S6 | `ei-group-write` | 3 @ 175 | C | T | T | T | N | T | — | — |
| 2E2 | `exams/exam-2/frq.yaml:920` | S1 | `eii-handover` | 2 @ 172+ | 3 | N | N | T | N | T | — | — |
| 2E3 | `exams/exam-2/frq.yaml:971` | S1, S6 | `eiii-640` | 2 @ 175+ | 2/C | T | T | T | N | T | — | R7·2E3 |
| 2E4 | `exams/exam-2/frq.yaml:1038` | S1, S6 | `eiv-owner` | 2 @ 171+ | C | T | T | T | N | T | — | — |
| 3A1 | `exams/exam-3/frq.yaml:167` | S1 | `match-entry` | 2 @ 171+ | A | T | T | T | N | T | — | — |
| 3A2 | `exams/exam-3/frq.yaml:214` | S1, S3 | `protect-originals` | 2 @ 171+ | A | T | T | T | N | T | — | — |
| 3B1 | `exams/exam-3/frq.yaml:269` | S4 | `identify-attack` | 3 @ 182 | B | T | T | T | N | T | — | — |
| 3B2 | `exams/exam-3/frq.yaml:326` | S4 | `select-alert` | 2 @ 175+ | B | T | T | T | N | T | — | — |
| 3C1 | `exams/exam-3/frq.yaml:388` | S1, S3 | `classify-package` | 2 @ 171+ | E | N | T | T | N | T | — | — |
| 3C2 | `exams/exam-3/frq.yaml:448` | S3 | `locate-process` | 3 @ 183 | E | N | T | T | N | T | — | — |
| 3C3 | `exams/exam-3/frq.yaml:504` | S1, S3 | `pair-controls` | 2 @ 171+ | E | N | T | T | N | T | — | — |
| 3D1 | `exams/exam-3/frq.yaml:562` | S1, S2 | `diagnose-launch` | 2 @ 171+ | C | T | T | T | N | T | — | — |
| 3D2 | `exams/exam-3/frq.yaml:612` | S1, S2 | `enable-launch` | 3 @ 177 | C | T | T | T | N | T | — | — |
| 3D3 | `exams/exam-3/frq.yaml:662` | S2 | `compare-group` | 3 @ 175 | C | T | T | T | N | T | — | — |
| 3E1 | `exams/exam-3/frq.yaml:717` | S5, S6 | `trace-miss` | 2 @ 171+ | D | T | T | T | N | T | — | — |
| 3E2 | `exams/exam-3/frq.yaml:777` | S1, S6 | `limit-export` | 2 @ 171+ | D | T | T | N | N | T | — | — |
| 3E3 | `exams/exam-3/frq.yaml:832` | S1, S5 | `record-protocol` | 3 @ 180 | D | T | T | T | N | T | — | — |
| 3E4 | `exams/exam-3/frq.yaml:895` | S1, S5, S6 | `preserve-render` | 2 @ 172+ | D | T | T | T | N | T | — | — |
| 4A1 | `exams/exam-4/frq.yaml:311` | S1, S2 | `a-i-evil-twin` | 2 @ 174+ | 14 | T | N | T | N | T | — | — |
| 4A2 | `exams/exam-4/frq.yaml:355` | S1 | `a-ii-concurrent` | 2 @ 173+ | 14 | T | N | N | N | T | — | — |
| 4A3 | `exams/exam-4/frq.yaml:403` | S1, S2 | `a-iii-repeat` | 2 @ 171+ | 14 | T | N | N | N | T | — | — |
| 4B1 | `exams/exam-4/frq.yaml:455` | S4 | `b-i-word-list` | 2 @ 172+ | 7 | T | N | T | N | T | — | — |
| 4B2 | `exams/exam-4/frq.yaml:499` | S4 | `b-ii-not-at-service` | 3 @ 182 | 7 | T | N | T | N | T | — | — |
| 4B3 | `exams/exam-4/frq.yaml:547` | S4 | `b-iii-salt-length` | 2 @ 171+ | 7 | T | N | N | N | T | — | — |
| 4B4 | `exams/exam-4/frq.yaml:594` | S4 | `b-iv-verifier` | 2 @ 171+ | 7 | T | N | T | N | T | — | — |
| 4C1 | `exams/exam-4/frq.yaml:642` | S3 | `c-i-readers` | 2 @ 175+ | C | T | T | T | N | T | — | — |
| 4C2 | `exams/exam-4/frq.yaml:696` | S3 | `c-ii-command` | 3 @ 175+ | C | T | T | T | N | T | — | — |
| 4D1 | `exams/exam-4/frq.yaml:744` | S3 | `d-i-decrypt` | 3 @ 171 | C | N | T | N | N | T | — | — |
| 4D2 | `exams/exam-4/frq.yaml:786` | S3 | `d-ii-entry` | 3 @ 175 | C | N | T | N | N | T | — | — |
| 4E1 | `exams/exam-4/frq.yaml:832` | S5, S6 | `e-i-port` | 4 @ 177 | D | T | T | P | N | P | — | B4·4E1 |
| 4E2 | `exams/exam-4/frq.yaml:886` | S6 | `e-ii-rule` | 4 @ 179 | D | T | T | P | N | P | P6 | B4·4E2 |
| 4E3 | `exams/exam-4/frq.yaml:939` | S5, S6 | `e-iii-still-denied` | 3 @ 178+ | D | T | T | P | N | P | — | B4·4E3 |
| 5A1 | `exams/exam-5/frq.yaml:227` | S2 | `a-i-attack` | 2 @ 173+ | E/18–20 | T | T | P | N | P | — | B5·5A1 |
| 5A2 | `exams/exam-5/frq.yaml:285` | S1, S2 | `a-ii-markers` | 2 @ 173+ | E/18–20 | T | T | P | N | P | — | B5·5A2 |
| 5A3 | `exams/exam-5/frq.yaml:348` | S2 | `a-iii-live` | 2 @ 172+ | E/18–20 | T | T | P | N | P | — | B5·5A3 |
| 5A4 | `exams/exam-5/frq.yaml:410` | S1, S2 | `a-iv-layers` | 3 @ 171+ | E/18–20 | T | T | P | N | P | — | B5·5A4 |
| 5B1 | `exams/exam-5/frq.yaml:478` | S3 | `b-i-rainbow` | 2 @ 172+ | 7 | T | N | T | N | T | — | — |
| 5B2 | `exams/exam-5/frq.yaml:539` | S3 | `b-ii-scope` | 3 @ 171 | 7 | T | N | N | N | T | — | — |
| 5B3 | `exams/exam-5/frq.yaml:614` | S3 | `b-iii-differ` | 3 @ 171 | 7 | T | N | N | N | T | — | — |
| 5C1 | `exams/exam-5/frq.yaml:673` | S5, S6 | `c-i-rule` | 3 @ 179 | D | T | T | T | N | T | — | — |
| 5C2 | `exams/exam-5/frq.yaml:741` | S1, S5 | `c-ii-exception` | 4 @ 179 | D | T | T | T | N | T | — | — |
| 5D1 | `exams/exam-5/frq.yaml:803` | S1, S4 | `d-i-gap` | 3 @ 176 | C | T | T | T | N | T | — | — |
| 5D2 | `exams/exam-5/frq.yaml:856` | S1, S4 | `d-ii-command` | 3 @ 175 | C | T | T | T | N | T | — | — |
| 5D3 | `exams/exam-5/frq.yaml:912` | S1, S4 | `d-iii-others` | 2 @ 171+ | C | T | T | T | N | T | — | — |
| 5E1 | `exams/exam-5/frq.yaml:971` | S1 | `e-i-rbac` | 2 @ 171+ | 3 | T | N | T | N | T | — | — |
| 5E2 | `exams/exam-5/frq.yaml:1027` | S1, S4 | `e-ii-separate` | 2 @ 171+ | 3/C | T | T | N | N | T | — | — |

### Topic drills

| Key | Location | Ref | S | E | D | O | Class | Run | Finding |
|---|---|---|---|---|---|---|---|---|---|
| d1.1q01 | `study/drills/unit-1/topic-1.1/items/q01.yaml:15` | 8–10 | T | N | N | N | T | — | — |
| d1.1q02 | `study/drills/unit-1/topic-1.1/items/q02.yaml:15` | 8–10 | T | N | T | T | T | — | — |
| d1.1q03 | `study/drills/unit-1/topic-1.1/items/q03.yaml:15` | 8–10 | T | N | T | N | T | — | — |
| d1.2q01 | `study/drills/unit-1/topic-1.2/items/q01.yaml:14` | — | N | N | N | N | N | — | — |
| d1.2q02 | `study/drills/unit-1/topic-1.2/items/q02.yaml:14` | 12/B | T | T | T | N | T | — | — |
| d1.2q03 | `study/drills/unit-1/topic-1.2/items/q03.yaml:15` | 21 | N | N | T | N | T | — | — |
| d1.3q01 | `study/drills/unit-1/topic-1.3/items/q01.yaml:15` | 17 | N | N | T | N | T | — | — |
| d1.3q02 | `study/drills/unit-1/topic-1.3/items/q02.yaml:16` | — | N | N | N | N | N | — | — |
| d1.3q03 | `study/drills/unit-1/topic-1.3/items/q03.yaml:14` | — | N | N | N | N | N | — | — |
| d1.4q01 | `study/drills/unit-1/topic-1.4/items/q01.yaml:14` | 8–10 | T | N | N | N | T | — | — |
| d1.4q02 | `study/drills/unit-1/topic-1.4/items/q02.yaml:14` | 8–10 | T | N | N | N | T | — | — |
| d1.4q03 | `study/drills/unit-1/topic-1.4/items/q03.yaml:15` | — | N | N | N | N | N | — | — |
| d1.5q01 | `study/drills/unit-1/topic-1.5/items/q01.yaml:15` | 22 | T | N | T | N | T | — | — |
| d1.5q02 | `study/drills/unit-1/topic-1.5/items/q02.yaml:16` | — | N | N | N | N | N | — | — |
| d1.5q03 | `study/drills/unit-1/topic-1.5/items/q03.yaml:16` | E | N | N | T | N | T | — | — |
| d2.1q01 | `study/drills/unit-2/topic-2.1/items/q01.yaml:15` | — | N | N | N | N | N | — | — |
| d2.1q02 | `study/drills/unit-2/topic-2.1/items/q02.yaml:14` | 8–10 | T | N | N | N | T | — | — |
| d2.1q03 | `study/drills/unit-2/topic-2.1/items/q03.yaml:15` | 17 | N | N | T | N | T | — | — |
| d2.1q04 | `study/drills/unit-2/topic-2.1/items/q04.yaml:15` | 16 | T | N | N | N | T | — | — |
| d2.2q01 | `study/drills/unit-2/topic-2.2/items/q01.yaml:16` | — | N | N | N | N | N | — | — |
| d2.2q02 | `study/drills/unit-2/topic-2.2/items/q02.yaml:15` | — | N | N | N | N | N | — | — |
| d2.2q03 | `study/drills/unit-2/topic-2.2/items/q03.yaml:16` | 16 | T | N | T | T | T | — | — |
| d2.3q01 | `study/drills/unit-2/topic-2.3/items/q01.yaml:14` | — | N | N | N | N | N | — | — |
| d2.3q02 | `study/drills/unit-2/topic-2.3/items/q02.yaml:15` | 6 | T | N | N | N | T | — | — |
| d2.3q03 | `study/drills/unit-2/topic-2.3/items/q03.yaml:16` | 16 | T | N | N | N | T | — | — |
| d2.4q01 | `study/drills/unit-2/topic-2.4/items/q01.yaml:14` | — | N | N | N | N | N | — | — |
| d2.4q02 | `study/drills/unit-2/topic-2.4/items/q02.yaml:14` | 16 | T | N | N | N | T | — | — |
| d2.4q03 | `study/drills/unit-2/topic-2.4/items/q03.yaml:15` | — | N | N | N | N | N | — | — |
| d3.1q01 | `study/drills/unit-3/topic-3.1/items/q01.yaml:15` | 14 | T | N | T | N | T | — | — |
| d3.1q02 | `study/drills/unit-3/topic-3.1/items/q02.yaml:14` | 1 | T | N | N | N | T | — | — |
| d3.1q03 | `study/drills/unit-3/topic-3.1/items/q03.yaml:16` | 1 | T | N | T | N | T | — | — |
| d3.2q01 | `study/drills/unit-3/topic-3.2/items/q01.yaml:14` | 1 | T | N | N | N | T | — | — |
| d3.2q02 | `study/drills/unit-3/topic-3.2/items/q02.yaml:14` | — | N | N | N | N | N | — | — |
| d3.2q03 | `study/drills/unit-3/topic-3.2/items/q03.yaml:15` | 1 | T | N | N | N | T | — | — |
| d3.3q01 | `study/drills/unit-3/topic-3.3/items/q01.yaml:14` | — | N | N | N | N | N | — | — |
| d3.3q02 | `study/drills/unit-3/topic-3.3/items/q02.yaml:16` | — | N | N | N | N | N | — | — |
| d3.3q03 | `study/drills/unit-3/topic-3.3/items/q03.yaml:15` | — | N | N | N | N | N | — | — |
| d3.4q01 | `study/drills/unit-3/topic-3.4/items/q01.yaml:15` | 4/D | T | N | N | N | T | — | — |
| d3.4q02 | `study/drills/unit-3/topic-3.4/items/q02.yaml:14` | 4/D | N | T | T | N | T | H8 | — |
| d3.4q03 | `study/drills/unit-3/topic-3.4/items/q03.yaml:15` | 4/D | N | T | T | N | T | — | — |
| d3.4q04 | `study/drills/unit-3/topic-3.4/items/q04.yaml:15` | 4/D | T | N | N | N | T | — | — |
| d3.5q01 | `study/drills/unit-3/topic-3.5/items/q01.yaml:16` | 22 | T | N | T | T | T | N6 | — |
| d3.5q02 | `study/drills/unit-3/topic-3.5/items/q02.yaml:14` | D | N | T | N | N | T | — | — |
| d3.5q03 | `study/drills/unit-3/topic-3.5/items/q03.yaml:15` | 13 | N | N | T | N | T | — | — |
| d3.5q04 | `study/drills/unit-3/topic-3.5/items/q04.yaml:17` | 13 | T | N | T | N | T | — | — |
| d4.1q01 | `study/drills/unit-4/topic-4.1/items/q01.yaml:14` | — | N | N | N | N | N | — | — |
| d4.1q02 | `study/drills/unit-4/topic-4.1/items/q02.yaml:14` | — | N | N | N | N | N | — | — |
| d4.1q03 | `study/drills/unit-4/topic-4.1/items/q03.yaml:13` | A | T | N | T | N | T | — | — |
| d4.1q04 | `study/drills/unit-4/topic-4.1/items/q04.yaml:14` | 1 | T | N | T | N | T | — | — |
| d4.2q01 | `study/drills/unit-4/topic-4.2/items/q01.yaml:14` | 7 | N | N | T | N | T | — | — |
| d4.2q02 | `study/drills/unit-4/topic-4.2/items/q02.yaml:13` | 21 | T | N | T | N | T | — | — |
| d4.2q03 | `study/drills/unit-4/topic-4.2/items/q03.yaml:13` | — | N | N | N | N | N | — | — |
| d4.2q04 | `study/drills/unit-4/topic-4.2/items/q04.yaml:13` | 8–10 | T | N | N | N | T | — | — |
| d4.3q01 | `study/drills/unit-4/topic-4.3/items/q01.yaml:14` | A | T | N | T | N | T | — | — |
| d4.3q02 | `study/drills/unit-4/topic-4.3/items/q02.yaml:13` | 13 | T | N | N | N | T | — | — |
| d4.3q03 | `study/drills/unit-4/topic-4.3/items/q03.yaml:13` | A | T | N | T | N | T | — | — |
| d4.3q04 | `study/drills/unit-4/topic-4.3/items/q04.yaml:13` | 4/D | N | T | T | N | T | — | — |
| d4.4q01 | `study/drills/unit-4/topic-4.4/items/q01.yaml:14` | — | N | N | N | N | N | — | — |
| d4.4q02 | `study/drills/unit-4/topic-4.4/items/q02.yaml:13` | — | N | N | N | N | N | — | — |
| d4.4q03 | `study/drills/unit-4/topic-4.4/items/q03.yaml:13` | — | N | N | N | N | N | — | — |
| d4.4q04 | `study/drills/unit-4/topic-4.4/items/q04.yaml:13` | 12/B | T | T | T | N | T | — | — |
| d5.1q01 | `study/drills/unit-5/topic-5.1/items/q01.yaml:14` | 20 | N | N | T | P | P | — | B3·d5.1q01 |
| d5.1q02 | `study/drills/unit-5/topic-5.1/items/q02.yaml:13` | 2/C | T | N | T | N | T | — | — |
| d5.1q03 | `study/drills/unit-5/topic-5.1/items/q03.yaml:13` | — | N | N | N | N | N | — | — |
| d5.1q04 | `study/drills/unit-5/topic-5.1/items/q04.yaml:14` | 20 | N | N | T | N | T | — | — |
| d5.2q01 | `study/drills/unit-5/topic-5.2/items/q01.yaml:14` | — | N | N | N | N | N | — | — |
| d5.2q02 | `study/drills/unit-5/topic-5.2/items/q02.yaml:13` | 2/C | T | N | T | N | T | — | — |
| d5.2q03 | `study/drills/unit-5/topic-5.2/items/q03.yaml:13` | 2/C | N | T | T | N | T | — | — |
| d5.2q04 | `study/drills/unit-5/topic-5.2/items/q04.yaml:14` | 3 | T | N | T | N | T | — | — |
| d5.3q01 | `study/drills/unit-5/topic-5.3/items/q01.yaml:14` | — | N | N | N | N | N | — | — |
| d5.3q02 | `study/drills/unit-5/topic-5.3/items/q02.yaml:13` | — | N | N | N | N | N | — | — |
| d5.3q03 | `study/drills/unit-5/topic-5.3/items/q03.yaml:14` | — | N | N | N | N | N | — | — |
| d5.3q04 | `study/drills/unit-5/topic-5.3/items/q04.yaml:13` | — | N | N | N | N | N | — | — |
| d5.4q01 | `study/drills/unit-5/topic-5.4/items/q01.yaml:13` | — | N | N | N | N | N | — | — |
| d5.4q02 | `study/drills/unit-5/topic-5.4/items/q02.yaml:13` | — | N | N | N | N | N | — | — |
| d5.4q03 | `study/drills/unit-5/topic-5.4/items/q03.yaml:13` | — | N | N | N | N | N | — | — |
| d5.4q04 | `study/drills/unit-5/topic-5.4/items/q04.yaml:14` | — | N | N | N | N | N | — | — |
| d5.5q01 | `study/drills/unit-5/topic-5.5/items/q01.yaml:14` | — | N | N | N | N | N | — | — |
| d5.5q02 | `study/drills/unit-5/topic-5.5/items/q02.yaml:13` | 19 | N | N | T | N | T | — | — |
| d5.5q03 | `study/drills/unit-5/topic-5.5/items/q03.yaml:13` | — | N | N | N | N | N | — | — |
| d5.5q04 | `study/drills/unit-5/topic-5.5/items/q04.yaml:13` | 19 | N | N | T | N | T | — | — |
| d5.6q01 | `study/drills/unit-5/topic-5.6/items/q01.yaml:14` | — | N | N | N | N | N | — | — |
| d5.6q02 | `study/drills/unit-5/topic-5.6/items/q02.yaml:13` | 5 | N | T | T | N | T | — | — |
| d5.6q03 | `study/drills/unit-5/topic-5.6/items/q03.yaml:13` | — | N | N | N | N | N | — | — |
| d5.6q04 | `study/drills/unit-5/topic-5.6/items/q04.yaml:13` | 11/18 | N | T | T | N | T | — | — |

### Generated drills

Each subsection gives its directory. For seed X, Q line is in `seed-X-12.md` and A line is in `seed-X-12-answers.md`. Preserve the seed digits as shown. Each row identifies one numbered problem, including prompts under shared directions. The detail column records the task variant or result where it differentiates the match.

#### `study/drills/generated/chmod/`

| Key | Q line | A line | Detail | Ref | S | E | D | O | Class | Run | Finding |
|---|---|---|---|---|---|---|---|---|---|---|---|
| chmod/01/01 | 9 | 5 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/01/02 | 16 | 7 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/01/03 | 23 | 9 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/01/04 | 30 | 11 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/01/05 | 37 | 13 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/01/06 | 44 | 15 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/01/07 | 51 | 17 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/01/08 | 58 | 19 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/01/09 | 65 | 21 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/01/10 | 72 | 23 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/01/11 | 79 | 25 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/01/12 | 86 | 27 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/02/01 | 9 | 5 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/02/02 | 16 | 7 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/02/03 | 23 | 9 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/02/04 | 30 | 11 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/02/05 | 37 | 13 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/02/06 | 44 | 15 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/02/07 | 51 | 17 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/02/08 | 58 | 19 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/02/09 | 65 | 21 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/02/10 | 72 | 23 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/02/11 | 79 | 25 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/02/12 | 86 | 27 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/03/01 | 9 | 5 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/03/02 | 16 | 7 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/03/03 | 23 | 9 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/03/04 | 30 | 11 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/03/05 | 37 | 13 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/03/06 | 44 | 15 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/03/07 | 51 | 17 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/03/08 | 58 | 19 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/03/09 | 65 | 21 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/03/10 | 72 | 23 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/03/11 | 79 | 25 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/03/12 | 86 | 27 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/04/01 | 9 | 5 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/04/02 | 16 | 7 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/04/03 | 23 | 9 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/04/04 | 30 | 11 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/04/05 | 37 | 13 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/04/06 | 44 | 15 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/04/07 | 51 | 17 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/04/08 | 58 | 19 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/04/09 | 65 | 21 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/04/10 | 72 | 23 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/04/11 | 79 | 25 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/04/12 | 86 | 27 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/05/01 | 9 | 5 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/05/02 | 16 | 7 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/05/03 | 23 | 9 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/05/04 | 30 | 11 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/05/05 | 37 | 13 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/05/06 | 44 | 15 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/05/07 | 51 | 17 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/05/08 | 58 | 19 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/05/09 | 65 | 21 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/05/10 | 72 | 23 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/05/11 | 79 | 25 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/05/12 | 86 | 27 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/06/01 | 9 | 5 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/06/02 | 16 | 7 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/06/03 | 23 | 9 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/06/04 | 30 | 11 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/06/05 | 37 | 13 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/06/06 | 44 | 15 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/06/07 | 51 | 17 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/06/08 | 58 | 19 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/06/09 | 65 | 21 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/06/10 | 72 | 23 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/06/11 | 79 | 25 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/06/12 | 86 | 27 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/07/01 | 9 | 5 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/07/02 | 16 | 7 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/07/03 | 23 | 9 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/07/04 | 30 | 11 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/07/05 | 37 | 13 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/07/06 | 44 | 15 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/07/07 | 51 | 17 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/07/08 | 58 | 19 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/07/09 | 65 | 21 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/07/10 | 72 | 23 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/07/11 | 79 | 25 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/07/12 | 86 | 27 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/08/01 | 9 | 5 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/08/02 | 16 | 7 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/08/03 | 23 | 9 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/08/04 | 30 | 11 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/08/05 | 37 | 13 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/08/06 | 44 | 15 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/08/07 | 51 | 17 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/08/08 | 58 | 19 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/08/09 | 65 | 21 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/08/10 | 72 | 23 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/08/11 | 79 | 25 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/08/12 | 86 | 27 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/09/01 | 9 | 5 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/09/02 | 16 | 7 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/09/03 | 23 | 9 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/09/04 | 30 | 11 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/09/05 | 37 | 13 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/09/06 | 44 | 15 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/09/07 | 51 | 17 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/09/08 | 58 | 19 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/09/09 | 65 | 21 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/09/10 | 72 | 23 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/09/11 | 79 | 25 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/09/12 | 86 | 27 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/10/01 | 9 | 5 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/10/02 | 16 | 7 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/10/03 | 23 | 9 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/10/04 | 30 | 11 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/10/05 | 37 | 13 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/10/06 | 44 | 15 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/10/07 | 51 | 17 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/10/08 | 58 | 19 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/10/09 | 65 | 21 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/10/10 | 72 | 23 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/10/11 | 79 | 25 | mode change | 2/C | N | T | T | N | T | — | — |
| chmod/10/12 | 86 | 27 | mode change | 2/C | N | T | T | N | T | — | — |

#### `study/drills/generated/file-access/`

| Key | Q line | A line | Detail | Ref | S | E | D | O | Class | Run | Finding |
|---|---|---|---|---|---|---|---|---|---|---|---|
| file-access/01/01 | 7 | 5 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/01/02 | 14 | 7 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/01/03 | 21 | 9 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/01/04 | 28 | 11 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/01/05 | 35 | 13 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/01/06 | 42 | 15 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/01/07 | 49 | 17 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/01/08 | 56 | 19 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/01/09 | 63 | 21 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/01/10 | 70 | 23 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/01/11 | 77 | 25 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/01/12 | 84 | 27 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/02/01 | 7 | 5 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/02/02 | 14 | 7 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/02/03 | 21 | 9 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/02/04 | 28 | 11 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/02/05 | 35 | 13 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/02/06 | 42 | 15 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/02/07 | 49 | 17 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/02/08 | 56 | 19 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/02/09 | 63 | 21 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/02/10 | 70 | 23 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/02/11 | 77 | 25 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/02/12 | 84 | 27 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/03/01 | 7 | 5 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/03/02 | 14 | 7 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/03/03 | 21 | 9 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/03/04 | 28 | 11 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/03/05 | 35 | 13 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/03/06 | 42 | 15 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/03/07 | 49 | 17 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/03/08 | 56 | 19 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/03/09 | 63 | 21 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/03/10 | 70 | 23 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/03/11 | 77 | 25 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/03/12 | 84 | 27 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/04/01 | 7 | 5 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/04/02 | 14 | 7 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/04/03 | 21 | 9 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/04/04 | 28 | 11 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/04/05 | 35 | 13 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/04/06 | 42 | 15 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/04/07 | 49 | 17 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/04/08 | 56 | 19 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/04/09 | 63 | 21 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/04/10 | 70 | 23 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/04/11 | 77 | 25 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/04/12 | 84 | 27 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/06/01 | 7 | 5 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/06/02 | 14 | 7 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/06/03 | 21 | 9 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/06/04 | 28 | 11 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/06/05 | 35 | 13 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/06/06 | 42 | 15 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/06/07 | 49 | 17 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/06/08 | 56 | 19 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/06/09 | 63 | 21 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/06/10 | 70 | 23 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/06/11 | 77 | 25 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/06/12 | 84 | 27 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/10/01 | 7 | 5 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/10/02 | 14 | 7 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/10/03 | 21 | 9 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/10/04 | 28 | 11 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/10/05 | 35 | 13 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/10/06 | 42 | 15 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/10/07 | 49 | 17 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/10/08 | 56 | 19 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/10/09 | 63 | 21 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/10/10 | 70 | 23 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/10/11 | 77 | 25 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/10/12 | 84 | 27 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/13/01 | 7 | 5 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/13/02 | 14 | 7 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/13/03 | 21 | 9 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/13/04 | 28 | 11 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/13/05 | 35 | 13 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/13/06 | 42 | 15 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/13/07 | 49 | 17 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/13/08 | 56 | 19 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/13/09 | 63 | 21 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/13/10 | 70 | 23 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/13/11 | 77 | 25 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/13/12 | 84 | 27 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/14/01 | 7 | 5 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/14/02 | 14 | 7 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/14/03 | 21 | 9 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/14/04 | 28 | 11 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/14/05 | 35 | 13 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/14/06 | 42 | 15 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/14/07 | 49 | 17 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/14/08 | 56 | 19 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/14/09 | 63 | 21 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/14/10 | 70 | 23 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/14/11 | 77 | 25 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/14/12 | 84 | 27 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/26/01 | 7 | 5 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/26/02 | 14 | 7 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/26/03 | 21 | 9 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/26/04 | 28 | 11 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/26/05 | 35 | 13 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/26/06 | 42 | 15 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/26/07 | 49 | 17 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/26/08 | 56 | 19 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/26/09 | 63 | 21 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/26/10 | 70 | 23 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/26/11 | 77 | 25 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/26/12 | 84 | 27 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/53/01 | 7 | 5 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/53/02 | 14 | 7 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/53/03 | 21 | 9 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/53/04 | 28 | 11 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/53/05 | 35 | 13 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/53/06 | 42 | 15 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/53/07 | 49 | 17 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/53/08 | 56 | 19 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/53/09 | 63 | 21 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/53/10 | 70 | 23 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/53/11 | 77 | 25 | rights | 2/C | N | T | T | N | T | — | — |
| file-access/53/12 | 84 | 27 | rights | 2/C | N | T | T | N | T | — | — |

#### `study/drills/generated/key-exchange/`

| Key | Q line | A line | Detail | Ref | S | E | D | O | Class | Run | Finding |
|---|---|---|---|---|---|---|---|---|---|---|---|
| key-exchange/01/01 | 7 | 5 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/01/02 | 14 | 7 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/01/03 | 21 | 9 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/01/04 | 28 | 11 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/01/05 | 35 | 13 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/01/06 | 42 | 15 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/01/07 | 49 | 17 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/01/08 | 56 | 19 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/01/09 | 63 | 21 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/01/10 | 70 | 23 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/01/11 | 77 | 25 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/01/12 | 84 | 27 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/02/01 | 7 | 5 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/02/02 | 14 | 7 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/02/03 | 21 | 9 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/02/04 | 28 | 11 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/02/05 | 35 | 13 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/02/06 | 42 | 15 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/02/07 | 49 | 17 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/02/08 | 56 | 19 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/02/09 | 63 | 21 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/02/10 | 70 | 23 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/02/11 | 77 | 25 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/02/12 | 84 | 27 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/04/01 | 7 | 5 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/04/02 | 14 | 7 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/04/03 | 21 | 9 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/04/04 | 28 | 11 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/04/05 | 35 | 13 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/04/06 | 42 | 15 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/04/07 | 49 | 17 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/04/08 | 56 | 19 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/04/09 | 63 | 21 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/04/10 | 70 | 23 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/04/11 | 77 | 25 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/04/12 | 84 | 27 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/05/01 | 7 | 5 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/05/02 | 14 | 7 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/05/03 | 21 | 9 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/05/04 | 28 | 11 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/05/05 | 35 | 13 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/05/06 | 42 | 15 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/05/07 | 49 | 17 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/05/08 | 56 | 19 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/05/09 | 63 | 21 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/05/10 | 70 | 23 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/05/11 | 77 | 25 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/05/12 | 84 | 27 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/11/01 | 7 | 5 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/11/02 | 14 | 7 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/11/03 | 21 | 9 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/11/04 | 28 | 11 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/11/05 | 35 | 13 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/11/06 | 42 | 15 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/11/07 | 49 | 17 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/11/08 | 56 | 19 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/11/09 | 63 | 21 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/11/10 | 70 | 23 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/11/11 | 77 | 25 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/11/12 | 84 | 27 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/15/01 | 7 | 5 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/15/02 | 14 | 7 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/15/03 | 21 | 9 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/15/04 | 28 | 11 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/15/05 | 35 | 13 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/15/06 | 42 | 15 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/15/07 | 49 | 17 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/15/08 | 56 | 19 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/15/09 | 63 | 21 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/15/10 | 70 | 23 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/15/11 | 77 | 25 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/15/12 | 84 | 27 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/25/01 | 7 | 5 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/25/02 | 14 | 7 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/25/03 | 21 | 9 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/25/04 | 28 | 11 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/25/05 | 35 | 13 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/25/06 | 42 | 15 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/25/07 | 49 | 17 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/25/08 | 56 | 19 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/25/09 | 63 | 21 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/25/10 | 70 | 23 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/25/11 | 77 | 25 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/25/12 | 84 | 27 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/32/01 | 7 | 5 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/32/02 | 14 | 7 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/32/03 | 21 | 9 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/32/04 | 28 | 11 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/32/05 | 35 | 13 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/32/06 | 42 | 15 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/32/07 | 49 | 17 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/32/08 | 56 | 19 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/32/09 | 63 | 21 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/32/10 | 70 | 23 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/32/11 | 77 | 25 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/32/12 | 84 | 27 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/55/01 | 7 | 5 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/55/02 | 14 | 7 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/55/03 | 21 | 9 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/55/04 | 28 | 11 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/55/05 | 35 | 13 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/55/06 | 42 | 15 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/55/07 | 49 | 17 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/55/08 | 56 | 19 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/55/09 | 63 | 21 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/55/10 | 70 | 23 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/55/11 | 77 | 25 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/55/12 | 84 | 27 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/69/01 | 7 | 5 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/69/02 | 14 | 7 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/69/03 | 21 | 9 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/69/04 | 28 | 11 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/69/05 | 35 | 13 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/69/06 | 42 | 15 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/69/07 | 49 | 17 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/69/08 | 56 | 19 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/69/09 | 63 | 21 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/69/10 | 70 | 23 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/69/11 | 77 | 25 | key roles | — | N | N | N | N | N | — | — |
| key-exchange/69/12 | 84 | 27 | key roles | — | N | N | N | N | N | — | — |

#### `study/drills/generated/keyspace/`

| Key | Q line | A line | Detail | Ref | S | E | D | O | Class | Run | Finding |
|---|---|---|---|---|---|---|---|---|---|---|---|
| keyspace/01/01 | 7 | 5 | size | — | N | N | N | N | N | — | — |
| keyspace/01/02 | 9 | 7 | size | — | N | N | N | N | N | — | — |
| keyspace/01/03 | 11 | 9 | size | — | N | N | N | N | N | — | — |
| keyspace/01/04 | 13 | 11 | size | — | N | N | N | N | N | — | — |
| keyspace/01/05 | 15 | 13 | size | — | N | N | N | N | N | — | — |
| keyspace/01/06 | 17 | 15 | size | — | N | N | N | N | N | — | — |
| keyspace/01/07 | 19 | 17 | size | — | N | N | N | N | N | — | — |
| keyspace/01/08 | 21 | 19 | size | — | N | N | N | N | N | — | — |
| keyspace/01/09 | 23 | 21 | size | — | N | N | N | N | N | — | — |
| keyspace/01/10 | 25 | 23 | size | — | N | N | N | N | N | — | — |
| keyspace/01/11 | 27 | 25 | size | — | N | N | N | N | N | — | — |
| keyspace/01/12 | 29 | 27 | size | — | N | N | N | N | N | — | — |
| keyspace/02/01 | 7 | 5 | size | — | N | N | N | N | N | — | — |
| keyspace/02/02 | 9 | 7 | size | — | N | N | N | N | N | — | — |
| keyspace/02/03 | 11 | 9 | size | — | N | N | N | N | N | — | — |
| keyspace/02/04 | 13 | 11 | size | — | N | N | N | N | N | — | — |
| keyspace/02/05 | 15 | 13 | size | — | N | N | N | N | N | — | — |
| keyspace/02/06 | 17 | 15 | size | — | N | N | N | N | N | — | — |
| keyspace/02/07 | 19 | 17 | size | — | N | N | N | N | N | — | — |
| keyspace/02/08 | 21 | 19 | size | — | N | N | N | N | N | — | — |
| keyspace/02/09 | 23 | 21 | size | — | N | N | N | N | N | — | — |
| keyspace/02/10 | 25 | 23 | size | — | N | N | N | N | N | — | — |
| keyspace/02/11 | 27 | 25 | size | — | N | N | N | N | N | — | — |
| keyspace/02/12 | 29 | 27 | size | — | N | N | N | N | N | — | — |
| keyspace/03/01 | 7 | 5 | size | — | N | N | N | N | N | — | — |
| keyspace/03/02 | 9 | 7 | size | — | N | N | N | N | N | — | — |
| keyspace/03/03 | 11 | 9 | size | — | N | N | N | N | N | — | — |
| keyspace/03/04 | 13 | 11 | size | — | N | N | N | N | N | — | — |
| keyspace/03/05 | 15 | 13 | size | — | N | N | N | N | N | — | — |
| keyspace/03/06 | 17 | 15 | size | — | N | N | N | N | N | — | — |
| keyspace/03/07 | 19 | 17 | size | — | N | N | N | N | N | — | — |
| keyspace/03/08 | 21 | 19 | size | — | N | N | N | N | N | — | — |
| keyspace/03/09 | 23 | 21 | size | — | N | N | N | N | N | — | — |
| keyspace/03/10 | 25 | 23 | size | — | N | N | N | N | N | — | — |
| keyspace/03/11 | 27 | 25 | size | — | N | N | N | N | N | — | — |
| keyspace/03/12 | 29 | 27 | size | — | N | N | N | N | N | — | — |
| keyspace/04/01 | 7 | 5 | size | — | N | N | N | N | N | — | — |
| keyspace/04/02 | 9 | 7 | size | — | N | N | N | N | N | — | — |
| keyspace/04/03 | 11 | 9 | size | — | N | N | N | N | N | — | — |
| keyspace/04/04 | 13 | 11 | size | — | N | N | N | N | N | — | — |
| keyspace/04/05 | 15 | 13 | size | — | N | N | N | N | N | — | — |
| keyspace/04/06 | 17 | 15 | size | — | N | N | N | N | N | — | — |
| keyspace/04/07 | 19 | 17 | size | — | N | N | N | N | N | — | — |
| keyspace/04/08 | 21 | 19 | size | — | N | N | N | N | N | — | — |
| keyspace/04/09 | 23 | 21 | size | — | N | N | N | N | N | — | — |
| keyspace/04/10 | 25 | 23 | size | — | N | N | N | N | N | — | — |
| keyspace/04/11 | 27 | 25 | size | — | N | N | N | N | N | — | — |
| keyspace/04/12 | 29 | 27 | size | — | N | N | N | N | N | — | — |
| keyspace/05/01 | 7 | 5 | size | — | N | N | N | N | N | — | — |
| keyspace/05/02 | 9 | 7 | size | — | N | N | N | N | N | — | — |
| keyspace/05/03 | 11 | 9 | size | — | N | N | N | N | N | — | — |
| keyspace/05/04 | 13 | 11 | size | — | N | N | N | N | N | — | — |
| keyspace/05/05 | 15 | 13 | size | — | N | N | N | N | N | — | — |
| keyspace/05/06 | 17 | 15 | size | — | N | N | N | N | N | — | — |
| keyspace/05/07 | 19 | 17 | size | — | N | N | N | N | N | — | — |
| keyspace/05/08 | 21 | 19 | size | — | N | N | N | N | N | — | — |
| keyspace/05/09 | 23 | 21 | size | — | N | N | N | N | N | — | — |
| keyspace/05/10 | 25 | 23 | size | — | N | N | N | N | N | — | — |
| keyspace/05/11 | 27 | 25 | size | — | N | N | N | N | N | — | — |
| keyspace/05/12 | 29 | 27 | size | — | N | N | N | N | N | — | — |
| keyspace/06/01 | 7 | 5 | size | — | N | N | N | N | N | — | — |
| keyspace/06/02 | 9 | 7 | size | — | N | N | N | N | N | — | — |
| keyspace/06/03 | 11 | 9 | size | — | N | N | N | N | N | — | — |
| keyspace/06/04 | 13 | 11 | size | — | N | N | N | N | N | — | — |
| keyspace/06/05 | 15 | 13 | size | — | N | N | N | N | N | — | — |
| keyspace/06/06 | 17 | 15 | size | — | N | N | N | N | N | — | — |
| keyspace/06/07 | 19 | 17 | size | — | N | N | N | N | N | — | — |
| keyspace/06/08 | 21 | 19 | size | — | N | N | N | N | N | — | — |
| keyspace/06/09 | 23 | 21 | size | — | N | N | N | N | N | — | — |
| keyspace/06/10 | 25 | 23 | size | — | N | N | N | N | N | — | — |
| keyspace/06/11 | 27 | 25 | size | — | N | N | N | N | N | — | — |
| keyspace/06/12 | 29 | 27 | size | — | N | N | N | N | N | — | — |
| keyspace/07/01 | 7 | 5 | size | — | N | N | N | N | N | — | — |
| keyspace/07/02 | 9 | 7 | size | — | N | N | N | N | N | — | — |
| keyspace/07/03 | 11 | 9 | size | — | N | N | N | N | N | — | — |
| keyspace/07/04 | 13 | 11 | size | — | N | N | N | N | N | — | — |
| keyspace/07/05 | 15 | 13 | size | — | N | N | N | N | N | — | — |
| keyspace/07/06 | 17 | 15 | size | — | N | N | N | N | N | — | — |
| keyspace/07/07 | 19 | 17 | size | — | N | N | N | N | N | — | — |
| keyspace/07/08 | 21 | 19 | size | — | N | N | N | N | N | — | — |
| keyspace/07/09 | 23 | 21 | size | — | N | N | N | N | N | — | — |
| keyspace/07/10 | 25 | 23 | size | — | N | N | N | N | N | — | — |
| keyspace/07/11 | 27 | 25 | size | — | N | N | N | N | N | — | — |
| keyspace/07/12 | 29 | 27 | size | — | N | N | N | N | N | — | — |
| keyspace/08/01 | 7 | 5 | size | — | N | N | N | N | N | — | — |
| keyspace/08/02 | 9 | 7 | size | — | N | N | N | N | N | — | — |
| keyspace/08/03 | 11 | 9 | size | — | N | N | N | N | N | — | — |
| keyspace/08/04 | 13 | 11 | size | — | N | N | N | N | N | — | — |
| keyspace/08/05 | 15 | 13 | size | — | N | N | N | N | N | — | — |
| keyspace/08/06 | 17 | 15 | size | — | N | N | N | N | N | — | — |
| keyspace/08/07 | 19 | 17 | size | — | N | N | N | N | N | — | — |
| keyspace/08/08 | 21 | 19 | size | — | N | N | N | N | N | — | — |
| keyspace/08/09 | 23 | 21 | size | — | N | N | N | N | N | — | — |
| keyspace/08/10 | 25 | 23 | size | — | N | N | N | N | N | — | — |
| keyspace/08/11 | 27 | 25 | size | — | N | N | N | N | N | — | — |
| keyspace/08/12 | 29 | 27 | size | — | N | N | N | N | N | — | — |
| keyspace/09/01 | 7 | 5 | size | — | N | N | N | N | N | — | — |
| keyspace/09/02 | 9 | 7 | size | — | N | N | N | N | N | — | — |
| keyspace/09/03 | 11 | 9 | size | — | N | N | N | N | N | — | — |
| keyspace/09/04 | 13 | 11 | size | — | N | N | N | N | N | — | — |
| keyspace/09/05 | 15 | 13 | size | — | N | N | N | N | N | — | — |
| keyspace/09/06 | 17 | 15 | size | — | N | N | N | N | N | — | — |
| keyspace/09/07 | 19 | 17 | size | — | N | N | N | N | N | — | — |
| keyspace/09/08 | 21 | 19 | size | — | N | N | N | N | N | — | — |
| keyspace/09/09 | 23 | 21 | size | — | N | N | N | N | N | — | — |
| keyspace/09/10 | 25 | 23 | size | — | N | N | N | N | N | — | — |
| keyspace/09/11 | 27 | 25 | size | — | N | N | N | N | N | — | — |
| keyspace/09/12 | 29 | 27 | size | — | N | N | N | N | N | — | — |
| keyspace/17/01 | 7 | 5 | size | — | N | N | N | N | N | — | — |
| keyspace/17/02 | 9 | 7 | size | — | N | N | N | N | N | — | — |
| keyspace/17/03 | 11 | 9 | size | — | N | N | N | N | N | — | — |
| keyspace/17/04 | 13 | 11 | size | — | N | N | N | N | N | — | — |
| keyspace/17/05 | 15 | 13 | size | — | N | N | N | N | N | — | — |
| keyspace/17/06 | 17 | 15 | size | — | N | N | N | N | N | — | — |
| keyspace/17/07 | 19 | 17 | size | — | N | N | N | N | N | — | — |
| keyspace/17/08 | 21 | 19 | size | — | N | N | N | N | N | — | — |
| keyspace/17/09 | 23 | 21 | size | — | N | N | N | N | N | — | — |
| keyspace/17/10 | 25 | 23 | size | — | N | N | N | N | N | — | — |
| keyspace/17/11 | 27 | 25 | size | — | N | N | N | N | N | — | — |
| keyspace/17/12 | 29 | 27 | size | — | N | N | N | N | N | — | — |

#### `study/drills/generated/login-window/`

| Key | Q line | A line | Detail | Ref | S | E | D | O | Class | Run | Finding |
|---|---|---|---|---|---|---|---|---|---|---|---|
| login-window/01/01 | 14 | 5 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/01/02 | 34 | 7 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/01/03 | 58 | 9 | password spraying | 12/B | T | T | T | N | T | — | — |
| login-window/01/04 | 79 | 11 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/01/05 | 101 | 13 | password spraying | 12/B | T | T | T | N | T | — | — |
| login-window/01/06 | 123 | 15 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/01/07 | 145 | 17 | password spraying | 12/B | T | T | T | N | T | — | — |
| login-window/01/08 | 169 | 19 | online guessing | 12/B | T | T | T | N | T | — | — |
| login-window/01/09 | 190 | 21 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/01/10 | 212 | 23 | insufficient evidence | 12/B | T | T | T | N | T | — | — |
| login-window/01/11 | 232 | 25 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/01/12 | 252 | 27 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/02/01 | 14 | 5 | password spraying | 12/B | T | T | T | N | T | — | — |
| login-window/02/02 | 36 | 7 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/02/03 | 57 | 9 | online guessing | 12/B | T | T | T | N | T | — | — |
| login-window/02/04 | 79 | 11 | password spraying | 12/B | T | T | T | N | T | — | — |
| login-window/02/05 | 101 | 13 | password spraying | 12/B | T | T | T | N | T | — | — |
| login-window/02/06 | 123 | 15 | insufficient evidence | 12/B | T | T | T | N | T | — | — |
| login-window/02/07 | 144 | 17 | insufficient evidence | 12/B | T | T | T | N | T | — | — |
| login-window/02/08 | 168 | 19 | insufficient evidence | 12/B | T | T | T | N | T | — | — |
| login-window/02/09 | 191 | 21 | password spraying | 12/B | T | T | T | N | T | — | — |
| login-window/02/10 | 211 | 23 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/02/11 | 233 | 25 | online guessing | 12/B | T | T | T | N | T | — | — |
| login-window/02/12 | 256 | 27 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/03/01 | 14 | 5 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/03/02 | 37 | 7 | online guessing | 12/B | T | T | T | N | T | — | — |
| login-window/03/03 | 59 | 9 | insufficient evidence | 12/B | T | T | T | N | T | — | — |
| login-window/03/04 | 83 | 11 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/03/05 | 105 | 13 | insufficient evidence | 12/B | T | T | T | N | T | — | — |
| login-window/03/06 | 128 | 15 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/03/07 | 152 | 17 | password spraying | 12/B | T | T | T | N | T | — | — |
| login-window/03/08 | 172 | 19 | password spraying | 12/B | T | T | T | N | T | — | — |
| login-window/03/09 | 196 | 21 | online guessing | 12/B | T | T | T | N | T | — | — |
| login-window/03/10 | 218 | 23 | online guessing | 12/B | T | T | T | N | T | — | — |
| login-window/03/11 | 240 | 25 | password spraying | 12/B | T | T | T | N | T | — | — |
| login-window/03/12 | 262 | 27 | insufficient evidence | 12/B | T | T | T | N | T | — | — |
| login-window/04/01 | 14 | 5 | insufficient evidence | 12/B | T | T | T | N | T | — | — |
| login-window/04/02 | 34 | 7 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/04/03 | 58 | 9 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/04/04 | 80 | 11 | password spraying | 12/B | T | T | T | N | T | — | — |
| login-window/04/05 | 100 | 13 | online guessing | 12/B | T | T | T | N | T | — | — |
| login-window/04/06 | 120 | 15 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/04/07 | 140 | 17 | insufficient evidence | 12/B | T | T | T | N | T | — | — |
| login-window/04/08 | 162 | 19 | online guessing | 12/B | T | T | T | N | T | — | — |
| login-window/04/09 | 184 | 21 | online guessing | 12/B | T | T | T | N | T | — | — |
| login-window/04/10 | 206 | 23 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/04/11 | 228 | 25 | online guessing | 12/B | T | T | T | N | T | — | — |
| login-window/04/12 | 252 | 27 | online guessing | 12/B | T | T | T | N | T | — | — |
| login-window/05/01 | 14 | 5 | online guessing | 12/B | T | T | T | N | T | — | — |
| login-window/05/02 | 36 | 7 | insufficient evidence | 12/B | T | T | T | N | T | — | — |
| login-window/05/03 | 57 | 9 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/05/04 | 78 | 11 | online guessing | 12/B | T | T | T | N | T | — | — |
| login-window/05/05 | 100 | 13 | insufficient evidence | 12/B | T | T | T | N | T | — | — |
| login-window/05/06 | 124 | 15 | insufficient evidence | 12/B | T | T | T | N | T | — | — |
| login-window/05/07 | 144 | 17 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/05/08 | 167 | 19 | password spraying | 12/B | T | T | T | N | T | — | — |
| login-window/05/09 | 187 | 21 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/05/10 | 209 | 23 | online guessing | 12/B | T | T | T | N | T | — | — |
| login-window/05/11 | 230 | 25 | online guessing | 12/B | T | T | T | N | T | — | — |
| login-window/05/12 | 251 | 27 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/06/01 | 14 | 5 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/06/02 | 36 | 7 | password spraying | 12/B | T | T | T | N | T | — | — |
| login-window/06/03 | 58 | 9 | password spraying | 12/B | T | T | T | N | T | — | — |
| login-window/06/04 | 82 | 11 | password spraying | 12/B | T | T | T | N | T | — | — |
| login-window/06/05 | 104 | 13 | password spraying | 12/B | T | T | T | N | T | — | — |
| login-window/06/06 | 126 | 15 | online guessing | 12/B | T | T | T | N | T | — | — |
| login-window/06/07 | 150 | 17 | password spraying | 12/B | T | T | T | N | T | — | — |
| login-window/06/08 | 170 | 19 | online guessing | 12/B | T | T | T | N | T | — | — |
| login-window/06/09 | 193 | 21 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/06/10 | 216 | 23 | insufficient evidence | 12/B | T | T | T | N | T | — | — |
| login-window/06/11 | 238 | 25 | online guessing | 12/B | T | T | T | N | T | — | — |
| login-window/06/12 | 260 | 27 | password spraying | 12/B | T | T | T | N | T | — | — |
| login-window/07/01 | 14 | 5 | password spraying | 12/B | T | T | T | N | T | — | — |
| login-window/07/02 | 34 | 7 | online guessing | 12/B | T | T | T | N | T | — | — |
| login-window/07/03 | 55 | 9 | online guessing | 12/B | T | T | T | N | T | — | — |
| login-window/07/04 | 79 | 11 | online guessing | 12/B | T | T | T | N | T | — | — |
| login-window/07/05 | 102 | 13 | password spraying | 12/B | T | T | T | N | T | — | — |
| login-window/07/06 | 122 | 15 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/07/07 | 143 | 17 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/07/08 | 164 | 19 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/07/09 | 186 | 21 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/07/10 | 206 | 23 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/07/11 | 229 | 25 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/07/12 | 251 | 27 | insufficient evidence | 12/B | T | T | T | N | T | — | — |
| login-window/08/01 | 14 | 5 | password spraying | 12/B | T | T | T | N | T | — | — |
| login-window/08/02 | 38 | 7 | online guessing | 12/B | T | T | T | N | T | — | — |
| login-window/08/03 | 62 | 9 | online guessing | 12/B | T | T | T | N | T | — | — |
| login-window/08/04 | 83 | 11 | online guessing | 12/B | T | T | T | N | T | — | — |
| login-window/08/05 | 105 | 13 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/08/06 | 126 | 15 | online guessing | 12/B | T | T | T | N | T | — | — |
| login-window/08/07 | 147 | 17 | online guessing | 12/B | T | T | T | N | T | — | — |
| login-window/08/08 | 170 | 19 | password spraying | 12/B | T | T | T | N | T | — | — |
| login-window/08/09 | 191 | 21 | password spraying | 12/B | T | T | T | N | T | — | — |
| login-window/08/10 | 215 | 23 | insufficient evidence | 12/B | T | T | T | N | T | — | — |
| login-window/08/11 | 235 | 25 | password spraying | 12/B | T | T | T | N | T | — | — |
| login-window/08/12 | 257 | 27 | insufficient evidence | 12/B | T | T | T | N | T | — | — |
| login-window/09/01 | 14 | 5 | online guessing | 12/B | T | T | T | N | T | — | — |
| login-window/09/02 | 37 | 7 | password spraying | 12/B | T | T | T | N | T | — | — |
| login-window/09/03 | 59 | 9 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/09/04 | 81 | 11 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/09/05 | 103 | 13 | insufficient evidence | 12/B | T | T | T | N | T | — | — |
| login-window/09/06 | 125 | 15 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/09/07 | 147 | 17 | password spraying | 12/B | T | T | T | N | T | — | — |
| login-window/09/08 | 168 | 19 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/09/09 | 189 | 21 | online guessing | 12/B | T | T | T | N | T | — | — |
| login-window/09/10 | 210 | 23 | insufficient evidence | 12/B | T | T | T | N | T | — | — |
| login-window/09/11 | 234 | 25 | password spraying | 12/B | T | T | T | N | T | — | — |
| login-window/09/12 | 256 | 27 | insufficient evidence | 12/B | T | T | T | N | T | — | — |
| login-window/10/01 | 14 | 5 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/10/02 | 34 | 7 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/10/03 | 56 | 9 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/10/04 | 80 | 11 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/10/05 | 102 | 13 | online guessing | 12/B | T | T | T | N | T | — | — |
| login-window/10/06 | 123 | 15 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/10/07 | 144 | 17 | password spraying | 12/B | T | T | T | N | T | — | — |
| login-window/10/08 | 166 | 19 | online guessing | 12/B | T | T | T | N | T | — | — |
| login-window/10/09 | 190 | 21 | credential stuffing | 12/B | T | T | T | N | T | — | — |
| login-window/10/10 | 213 | 23 | password spraying | 12/B | T | T | T | N | T | — | — |
| login-window/10/11 | 236 | 25 | password spraying | 12/B | T | T | T | N | T | — | — |
| login-window/10/12 | 260 | 27 | password spraying | 12/B | T | T | T | N | T | — | — |

#### `study/drills/generated/numeric-to-string/`

| Key | Q line | A line | Detail | Ref | S | E | D | O | Class | Run | Finding |
|---|---|---|---|---|---|---|---|---|---|---|---|
| numeric-to-string/01/01 | 7 | 5 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/01/02 | 9 | 7 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/01/03 | 11 | 9 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/01/04 | 13 | 11 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/01/05 | 15 | 13 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/01/06 | 17 | 15 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/01/07 | 19 | 17 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/01/08 | 21 | 19 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/01/09 | 23 | 21 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/01/10 | 25 | 23 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/01/11 | 27 | 25 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/01/12 | 29 | 27 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/04/01 | 7 | 5 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/04/02 | 9 | 7 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/04/03 | 11 | 9 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/04/04 | 13 | 11 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/04/05 | 15 | 13 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/04/06 | 17 | 15 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/04/07 | 19 | 17 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/04/08 | 21 | 19 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/04/09 | 23 | 21 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/04/10 | 25 | 23 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/04/11 | 27 | 25 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/04/12 | 29 | 27 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/06/01 | 7 | 5 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/06/02 | 9 | 7 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/06/03 | 11 | 9 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/06/04 | 13 | 11 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/06/05 | 15 | 13 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/06/06 | 17 | 15 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/06/07 | 19 | 17 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/06/08 | 21 | 19 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/06/09 | 23 | 21 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/06/10 | 25 | 23 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/06/11 | 27 | 25 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/06/12 | 29 | 27 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/07/01 | 7 | 5 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/07/02 | 9 | 7 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/07/03 | 11 | 9 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/07/04 | 13 | 11 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/07/05 | 15 | 13 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/07/06 | 17 | 15 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/07/07 | 19 | 17 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/07/08 | 21 | 19 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/07/09 | 23 | 21 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/07/10 | 25 | 23 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/07/11 | 27 | 25 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/07/12 | 29 | 27 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/10/01 | 7 | 5 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/10/02 | 9 | 7 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/10/03 | 11 | 9 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/10/04 | 13 | 11 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/10/05 | 15 | 13 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/10/06 | 17 | 15 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/10/07 | 19 | 17 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/10/08 | 21 | 19 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/10/09 | 23 | 21 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/10/10 | 25 | 23 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/10/11 | 27 | 25 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/10/12 | 29 | 27 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/11/01 | 7 | 5 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/11/02 | 9 | 7 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/11/03 | 11 | 9 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/11/04 | 13 | 11 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/11/05 | 15 | 13 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/11/06 | 17 | 15 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/11/07 | 19 | 17 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/11/08 | 21 | 19 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/11/09 | 23 | 21 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/11/10 | 25 | 23 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/11/11 | 27 | 25 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/11/12 | 29 | 27 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/158/01 | 7 | 5 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/158/02 | 9 | 7 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/158/03 | 11 | 9 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/158/04 | 13 | 11 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/158/05 | 15 | 13 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/158/06 | 17 | 15 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/158/07 | 19 | 17 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/158/08 | 21 | 19 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/158/09 | 23 | 21 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/158/10 | 25 | 23 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/158/11 | 27 | 25 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/158/12 | 29 | 27 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/18/01 | 7 | 5 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/18/02 | 9 | 7 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/18/03 | 11 | 9 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/18/04 | 13 | 11 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/18/05 | 15 | 13 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/18/06 | 17 | 15 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/18/07 | 19 | 17 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/18/08 | 21 | 19 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/18/09 | 23 | 21 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/18/10 | 25 | 23 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/18/11 | 27 | 25 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/18/12 | 29 | 27 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/45/01 | 7 | 5 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/45/02 | 9 | 7 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/45/03 | 11 | 9 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/45/04 | 13 | 11 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/45/05 | 15 | 13 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/45/06 | 17 | 15 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/45/07 | 19 | 17 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/45/08 | 21 | 19 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/45/09 | 23 | 21 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/45/10 | 25 | 23 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/45/11 | 27 | 25 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/45/12 | 29 | 27 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/88/01 | 7 | 5 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/88/02 | 9 | 7 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/88/03 | 11 | 9 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/88/04 | 13 | 11 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/88/05 | 15 | 13 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/88/06 | 17 | 15 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/88/07 | 19 | 17 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/88/08 | 21 | 19 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/88/09 | 23 | 21 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/88/10 | 25 | 23 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/88/11 | 27 | 25 | decode | 2/C | N | N | T | N | T | — | — |
| numeric-to-string/88/12 | 29 | 27 | decode | 2/C | N | N | T | N | T | — | — |

#### `study/drills/generated/packet-trace/`

| Key | Q line | A line | Detail | Ref | S | E | D | O | Class | Run | Finding |
|---|---|---|---|---|---|---|---|---|---|---|---|
| packet-trace/01/01 | 7 | 5 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/01/02 | 19 | 7 | Outbound | 4/D | N | T | T | N | T | H6 | — |
| packet-trace/01/03 | 30 | 9 | Inbound | 4/D | N | T | T | N | T | H7 | — |
| packet-trace/01/04 | 43 | 11 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/01/05 | 55 | 13 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/01/06 | 68 | 15 | Outbound | 4/D | N | T | T | N | T | H6 | — |
| packet-trace/01/07 | 81 | 17 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/01/08 | 93 | 19 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/01/09 | 104 | 21 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/01/10 | 116 | 23 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/01/11 | 128 | 25 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/01/12 | 141 | 27 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/02/01 | 7 | 5 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/02/02 | 19 | 7 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/02/03 | 32 | 9 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/02/04 | 45 | 11 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/02/05 | 57 | 13 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/02/06 | 69 | 15 | Outbound | 4/D | N | T | T | N | T | H6 | — |
| packet-trace/02/07 | 81 | 17 | Outbound | 4/D | N | T | T | N | T | H6 | — |
| packet-trace/02/08 | 94 | 19 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/02/09 | 106 | 21 | Inbound | 4/D | N | T | T | N | T | H8 | — |
| packet-trace/02/10 | 119 | 23 | Inbound | 4/D | N | T | T | N | T | H6 | — |
| packet-trace/02/11 | 132 | 25 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/02/12 | 144 | 27 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/03/01 | 7 | 5 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/03/02 | 19 | 7 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/03/03 | 32 | 9 | Inbound | 4/D | N | T | T | N | T | H7 | — |
| packet-trace/03/04 | 45 | 11 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/03/05 | 56 | 13 | Inbound | 4/D | N | T | T | N | T | H7 | — |
| packet-trace/03/06 | 67 | 15 | Outbound | 4/D | N | T | T | N | T | H6 | — |
| packet-trace/03/07 | 79 | 17 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/03/08 | 92 | 19 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/03/09 | 103 | 21 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/03/10 | 114 | 23 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/03/11 | 126 | 25 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/03/12 | 139 | 27 | Outbound | 4/D | N | T | T | N | T | H6 | — |
| packet-trace/04/01 | 7 | 5 | Inbound | 4/D | N | T | T | N | T | H7 | — |
| packet-trace/04/02 | 18 | 7 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/04/03 | 31 | 9 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/04/04 | 43 | 11 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/04/05 | 55 | 13 | Outbound | 4/D | N | T | T | N | T | H6 | — |
| packet-trace/04/06 | 68 | 15 | Inbound | 4/D | N | T | T | N | T | H8 | — |
| packet-trace/04/07 | 80 | 17 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/04/08 | 92 | 19 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/04/09 | 104 | 21 | Inbound | 4/D | N | T | T | N | T | H8 | — |
| packet-trace/04/10 | 117 | 23 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/04/11 | 130 | 25 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/04/12 | 142 | 27 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/05/01 | 7 | 5 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/05/02 | 19 | 7 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/05/03 | 30 | 9 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/05/04 | 41 | 11 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/05/05 | 53 | 13 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/05/06 | 65 | 15 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/05/07 | 77 | 17 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/05/08 | 90 | 19 | Outbound | 4/D | N | T | T | N | T | H6 | — |
| packet-trace/05/09 | 102 | 21 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/05/10 | 114 | 23 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/05/11 | 126 | 25 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/05/12 | 137 | 27 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/06/01 | 7 | 5 | Inbound | 4/D | N | T | T | N | T | H7 | — |
| packet-trace/06/02 | 18 | 7 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/06/03 | 31 | 9 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/06/04 | 44 | 11 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/06/05 | 57 | 13 | Outbound | 4/D | N | T | T | N | T | H6 | — |
| packet-trace/06/06 | 68 | 15 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/06/07 | 80 | 17 | Inbound | 4/D | N | T | T | N | T | H6 | — |
| packet-trace/06/08 | 91 | 19 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/06/09 | 103 | 21 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/06/10 | 114 | 23 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/06/11 | 127 | 25 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/06/12 | 138 | 27 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/07/01 | 7 | 5 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/07/02 | 20 | 7 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/07/03 | 32 | 9 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/07/04 | 44 | 11 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/07/05 | 56 | 13 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/07/06 | 69 | 15 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/07/07 | 81 | 17 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/07/08 | 94 | 19 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/07/09 | 106 | 21 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/07/10 | 118 | 23 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/07/11 | 130 | 25 | Outbound | 4/D | N | T | T | N | T | H6 | — |
| packet-trace/07/12 | 143 | 27 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/08/01 | 7 | 5 | Inbound | 4/D | N | T | T | N | T | H8 | — |
| packet-trace/08/02 | 20 | 7 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/08/03 | 32 | 9 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/08/04 | 44 | 11 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/08/05 | 56 | 13 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/08/06 | 69 | 15 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/08/07 | 82 | 17 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/08/08 | 95 | 19 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/08/09 | 107 | 21 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/08/10 | 119 | 23 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/08/11 | 132 | 25 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/08/12 | 144 | 27 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/09/01 | 7 | 5 | Inbound | 4/D | N | T | T | N | T | H7 | — |
| packet-trace/09/02 | 20 | 7 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/09/03 | 32 | 9 | Outbound | 4/D | N | T | T | N | T | H7 | — |
| packet-trace/09/04 | 43 | 11 | Outbound | 4/D | N | T | T | N | T | H7 | — |
| packet-trace/09/05 | 55 | 13 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/09/06 | 68 | 15 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/09/07 | 80 | 17 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/09/08 | 92 | 19 | Inbound | 4/D | N | T | T | N | T | H9 | — |
| packet-trace/09/09 | 104 | 21 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/09/10 | 117 | 23 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/09/11 | 129 | 25 | Outbound | 4/D | N | T | T | N | T | H6 | — |
| packet-trace/09/12 | 141 | 27 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/10/01 | 7 | 5 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/10/02 | 19 | 7 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/10/03 | 32 | 9 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/10/04 | 44 | 11 | Inbound | 4/D | N | T | T | N | T | H8 | — |
| packet-trace/10/05 | 57 | 13 | Outbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/10/06 | 69 | 15 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/10/07 | 80 | 17 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/10/08 | 92 | 19 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/10/09 | 105 | 21 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/10/10 | 117 | 23 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/10/11 | 129 | 25 | Inbound | 4/D | N | T | T | N | T | — | — |
| packet-trace/10/12 | 142 | 27 | Inbound | 4/D | N | T | T | N | T | — | — |

#### `study/drills/generated/request-class/`

| Key | Q line | A line | Detail | Ref | S | E | D | O | Class | Run | Finding |
|---|---|---|---|---|---|---|---|---|---|---|---|
| request-class/01/01 | 9 | 5 | no indicator | 11/18 | N | T | T | P | P | — | B7·request-class/01/01 |
| request-class/01/02 | 16 | 7 | no indicator | 11/18 | N | T | T | P | P | — | B7·request-class/01/02 |
| request-class/01/03 | 23 | 9 | cross-site scripting | 11/18 | N | T | T | P | P | — | B7·request-class/01/03 |
| request-class/01/04 | 30 | 11 | cross-site scripting | 11/18 | N | T | T | P | P | — | B7·request-class/01/04 |
| request-class/01/05 | 37 | 13 | SQL injection | 11/18 | N | T | T | P | P | — | B7·request-class/01/05 |
| request-class/01/06 | 44 | 15 | directory traversal | 11/18 | N | T | T | P | P | — | B7·request-class/01/06 |
| request-class/01/07 | 51 | 17 | no indicator | 11/18 | N | T | T | P | P | — | B7·request-class/01/07 |
| request-class/01/08 | 58 | 19 | cross-site scripting | 11/18 | N | T | T | P | P | — | B7·request-class/01/08 |
| request-class/01/09 | 65 | 21 | buffer overflow | 11/18 | N | T | T | P | P | — | B7·request-class/01/09 |
| request-class/01/10 | 72 | 23 | buffer overflow | 11/18 | N | T | T | P | P | — | B7·request-class/01/10 |
| request-class/01/11 | 79 | 25 | no indicator | 11/18 | N | T | T | P | P | — | B7·request-class/01/11 |
| request-class/01/12 | 86 | 27 | directory traversal | 11/18 | N | T | T | P | P | — | B7·request-class/01/12 |
| request-class/02/01 | 9 | 5 | cross-site scripting | 11/18 | N | T | T | P | P | — | B7·request-class/02/01 |
| request-class/02/02 | 16 | 7 | directory traversal | 11/18 | N | T | T | P | P | — | B7·request-class/02/02 |
| request-class/02/03 | 23 | 9 | no indicator | 11/18 | N | T | T | P | P | — | B7·request-class/02/03 |
| request-class/02/04 | 30 | 11 | no indicator | 11/18 | N | T | T | P | P | — | B7·request-class/02/04 |
| request-class/02/05 | 37 | 13 | no indicator | 11/18 | N | T | T | P | P | — | B7·request-class/02/05 |
| request-class/02/06 | 44 | 15 | buffer overflow | 11/18 | N | T | T | P | P | — | B7·request-class/02/06 |
| request-class/02/07 | 51 | 17 | directory traversal | 11/18 | N | T | T | P | P | — | B7·request-class/02/07 |
| request-class/02/08 | 58 | 19 | SQL injection | 11/18 | N | T | T | P | P | — | B7·request-class/02/08 |
| request-class/02/09 | 65 | 21 | directory traversal | 11/18 | N | T | T | P | P | — | B7·request-class/02/09 |
| request-class/02/10 | 72 | 23 | no indicator | 11/18 | N | T | T | P | P | — | B7·request-class/02/10 |
| request-class/02/11 | 79 | 25 | directory traversal | 11/18 | N | T | T | P | P | — | B7·request-class/02/11 |
| request-class/02/12 | 86 | 27 | SQL injection | 11/18 | N | T | T | P | P | — | B7·request-class/02/12 |
| request-class/03/01 | 9 | 5 | cross-site scripting | 11/18 | N | T | T | P | P | — | B7·request-class/03/01 |
| request-class/03/02 | 16 | 7 | SQL injection | 11/18 | N | T | T | P | P | — | B7·request-class/03/02 |
| request-class/03/03 | 23 | 9 | cross-site scripting | 11/18 | N | T | T | P | P | — | B7·request-class/03/03 |
| request-class/03/04 | 30 | 11 | SQL injection | 11/18 | N | T | T | P | P | — | B7·request-class/03/04 |
| request-class/03/05 | 37 | 13 | no indicator | 11/18 | N | T | T | P | P | — | B7·request-class/03/05 |
| request-class/03/06 | 44 | 15 | cross-site scripting | 11/18 | N | T | T | P | P | — | B7·request-class/03/06 |
| request-class/03/07 | 51 | 17 | directory traversal | 11/18 | N | T | T | P | P | — | B7·request-class/03/07 |
| request-class/03/08 | 58 | 19 | directory traversal | 11/18 | N | T | T | P | P | — | B7·request-class/03/08 |
| request-class/03/09 | 65 | 21 | directory traversal | 11/18 | N | T | T | P | P | — | B7·request-class/03/09 |
| request-class/03/10 | 72 | 23 | cross-site scripting | 11/18 | N | T | T | P | P | — | B7·request-class/03/10 |
| request-class/03/11 | 79 | 25 | SQL injection | 11/18 | N | T | T | P | P | — | B7·request-class/03/11 |
| request-class/03/12 | 86 | 27 | buffer overflow | 11/18 | N | T | T | P | P | — | B7·request-class/03/12 |
| request-class/04/01 | 9 | 5 | SQL injection | 11/18 | N | T | T | P | P | — | B7·request-class/04/01 |
| request-class/04/02 | 16 | 7 | buffer overflow | 11/18 | N | T | T | P | P | — | B7·request-class/04/02 |
| request-class/04/03 | 23 | 9 | directory traversal | 11/18 | N | T | T | P | P | — | B7·request-class/04/03 |
| request-class/04/04 | 30 | 11 | no indicator | 11/18 | N | T | T | P | P | — | B7·request-class/04/04 |
| request-class/04/05 | 37 | 13 | no indicator | 11/18 | N | T | T | P | P | — | B7·request-class/04/05 |
| request-class/04/06 | 44 | 15 | cross-site scripting | 11/18 | N | T | T | P | P | — | B7·request-class/04/06 |
| request-class/04/07 | 51 | 17 | SQL injection | 11/18 | N | T | T | P | P | — | B7·request-class/04/07 |
| request-class/04/08 | 58 | 19 | no indicator | 11/18 | N | T | T | P | P | — | B7·request-class/04/08 |
| request-class/04/09 | 65 | 21 | cross-site scripting | 11/18 | N | T | T | P | P | — | B7·request-class/04/09 |
| request-class/04/10 | 72 | 23 | cross-site scripting | 11/18 | N | T | T | P | P | — | B7·request-class/04/10 |
| request-class/04/11 | 79 | 25 | buffer overflow | 11/18 | N | T | T | P | P | — | B7·request-class/04/11 |
| request-class/04/12 | 86 | 27 | cross-site scripting | 11/18 | N | T | T | P | P | — | B7·request-class/04/12 |
| request-class/05/01 | 9 | 5 | no indicator | 11/18 | N | T | T | P | P | — | B7·request-class/05/01 |
| request-class/05/02 | 16 | 7 | no indicator | 11/18 | N | T | T | P | P | — | B7·request-class/05/02 |
| request-class/05/03 | 23 | 9 | cross-site scripting | 11/18 | N | T | T | P | P | — | B7·request-class/05/03 |
| request-class/05/04 | 30 | 11 | SQL injection | 11/18 | N | T | T | P | P | — | B7·request-class/05/04 |
| request-class/05/05 | 37 | 13 | directory traversal | 11/18 | N | T | T | P | P | — | B7·request-class/05/05 |
| request-class/05/06 | 44 | 15 | buffer overflow | 11/18 | N | T | T | P | P | — | B7·request-class/05/06 |
| request-class/05/07 | 51 | 17 | cross-site scripting | 11/18 | N | T | T | P | P | — | B7·request-class/05/07 |
| request-class/05/08 | 58 | 19 | cross-site scripting | 11/18 | N | T | T | P | P | — | B7·request-class/05/08 |
| request-class/05/09 | 65 | 21 | SQL injection | 11/18 | N | T | T | P | P | — | B7·request-class/05/09 |
| request-class/05/10 | 72 | 23 | buffer overflow | 11/18 | N | T | T | P | P | — | B7·request-class/05/10 |
| request-class/05/11 | 79 | 25 | no indicator | 11/18 | N | T | T | P | P | — | B7·request-class/05/11 |
| request-class/05/12 | 86 | 27 | no indicator | 11/18 | N | T | T | P | P | — | B7·request-class/05/12 |
| request-class/06/01 | 9 | 5 | SQL injection | 11/18 | N | T | T | P | P | — | B7·request-class/06/01 |
| request-class/06/02 | 16 | 7 | cross-site scripting | 11/18 | N | T | T | P | P | — | B7·request-class/06/02 |
| request-class/06/03 | 23 | 9 | directory traversal | 11/18 | N | T | T | P | P | — | B7·request-class/06/03 |
| request-class/06/04 | 30 | 11 | SQL injection | 11/18 | N | T | T | P | P | — | B7·request-class/06/04 |
| request-class/06/05 | 37 | 13 | buffer overflow | 11/18 | N | T | T | P | P | — | B7·request-class/06/05 |
| request-class/06/06 | 44 | 15 | buffer overflow | 11/18 | N | T | T | P | P | — | B7·request-class/06/06 |
| request-class/06/07 | 51 | 17 | directory traversal | 11/18 | N | T | T | P | P | — | B7·request-class/06/07 |
| request-class/06/08 | 58 | 19 | directory traversal | 11/18 | N | T | T | P | P | — | B7·request-class/06/08 |
| request-class/06/09 | 65 | 21 | buffer overflow | 11/18 | N | T | T | P | P | — | B7·request-class/06/09 |
| request-class/06/10 | 72 | 23 | no indicator | 11/18 | N | T | T | P | P | — | B7·request-class/06/10 |
| request-class/06/11 | 79 | 25 | buffer overflow | 11/18 | N | T | T | P | P | — | B7·request-class/06/11 |
| request-class/06/12 | 86 | 27 | no indicator | 11/18 | N | T | T | P | P | — | B7·request-class/06/12 |
| request-class/07/01 | 9 | 5 | cross-site scripting | 11/18 | N | T | T | P | P | — | B7·request-class/07/01 |
| request-class/07/02 | 16 | 7 | directory traversal | 11/18 | N | T | T | P | P | — | B7·request-class/07/02 |
| request-class/07/03 | 23 | 9 | cross-site scripting | 11/18 | N | T | T | P | P | — | B7·request-class/07/03 |
| request-class/07/04 | 30 | 11 | buffer overflow | 11/18 | N | T | T | P | P | — | B7·request-class/07/04 |
| request-class/07/05 | 37 | 13 | buffer overflow | 11/18 | N | T | T | P | P | — | B7·request-class/07/05 |
| request-class/07/06 | 44 | 15 | directory traversal | 11/18 | N | T | T | P | P | — | B7·request-class/07/06 |
| request-class/07/07 | 51 | 17 | no indicator | 11/18 | N | T | T | P | P | — | B7·request-class/07/07 |
| request-class/07/08 | 58 | 19 | directory traversal | 11/18 | N | T | T | P | P | — | B7·request-class/07/08 |
| request-class/07/09 | 65 | 21 | no indicator | 11/18 | N | T | T | P | P | — | B7·request-class/07/09 |
| request-class/07/10 | 72 | 23 | SQL injection | 11/18 | N | T | T | P | P | — | B7·request-class/07/10 |
| request-class/07/11 | 79 | 25 | directory traversal | 11/18 | N | T | T | P | P | — | B7·request-class/07/11 |
| request-class/07/12 | 86 | 27 | SQL injection | 11/18 | N | T | T | P | P | — | B7·request-class/07/12 |
| request-class/08/01 | 9 | 5 | SQL injection | 11/18 | N | T | T | P | P | — | B7·request-class/08/01 |
| request-class/08/02 | 16 | 7 | buffer overflow | 11/18 | N | T | T | P | P | — | B7·request-class/08/02 |
| request-class/08/03 | 23 | 9 | directory traversal | 11/18 | N | T | T | P | P | — | B7·request-class/08/03 |
| request-class/08/04 | 30 | 11 | SQL injection | 11/18 | N | T | T | P | P | — | B7·request-class/08/04 |
| request-class/08/05 | 37 | 13 | buffer overflow | 11/18 | N | T | T | P | P | — | B7·request-class/08/05 |
| request-class/08/06 | 44 | 15 | SQL injection | 11/18 | N | T | T | P | P | — | B7·request-class/08/06 |
| request-class/08/07 | 51 | 17 | buffer overflow | 11/18 | N | T | T | P | P | — | B7·request-class/08/07 |
| request-class/08/08 | 58 | 19 | SQL injection | 11/18 | N | T | T | P | P | — | B7·request-class/08/08 |
| request-class/08/09 | 65 | 21 | no indicator | 11/18 | N | T | T | P | P | — | B7·request-class/08/09 |
| request-class/08/10 | 72 | 23 | buffer overflow | 11/18 | N | T | T | P | P | — | B7·request-class/08/10 |
| request-class/08/11 | 79 | 25 | directory traversal | 11/18 | N | T | T | P | P | — | B7·request-class/08/11 |
| request-class/08/12 | 86 | 27 | SQL injection | 11/18 | N | T | T | P | P | — | B7·request-class/08/12 |
| request-class/09/01 | 9 | 5 | directory traversal | 11/18 | N | T | T | P | P | — | B7·request-class/09/01 |
| request-class/09/02 | 16 | 7 | directory traversal | 11/18 | N | T | T | P | P | — | B7·request-class/09/02 |
| request-class/09/03 | 23 | 9 | SQL injection | 11/18 | N | T | T | P | P | — | B7·request-class/09/03 |
| request-class/09/04 | 30 | 11 | directory traversal | 11/18 | N | T | T | P | P | — | B7·request-class/09/04 |
| request-class/09/05 | 37 | 13 | no indicator | 11/18 | N | T | T | P | P | — | B7·request-class/09/05 |
| request-class/09/06 | 44 | 15 | cross-site scripting | 11/18 | N | T | T | P | P | — | B7·request-class/09/06 |
| request-class/09/07 | 51 | 17 | cross-site scripting | 11/18 | N | T | T | P | P | — | B7·request-class/09/07 |
| request-class/09/08 | 58 | 19 | buffer overflow | 11/18 | N | T | T | P | P | — | B7·request-class/09/08 |
| request-class/09/09 | 65 | 21 | buffer overflow | 11/18 | N | T | T | P | P | — | B7·request-class/09/09 |
| request-class/09/10 | 72 | 23 | directory traversal | 11/18 | N | T | T | P | P | — | B7·request-class/09/10 |
| request-class/09/11 | 79 | 25 | SQL injection | 11/18 | N | T | T | P | P | — | B7·request-class/09/11 |
| request-class/09/12 | 86 | 27 | no indicator | 11/18 | N | T | T | P | P | — | B7·request-class/09/12 |
| request-class/12/01 | 9 | 5 | cross-site scripting | 11/18 | N | T | T | P | P | — | B7·request-class/12/01 |
| request-class/12/02 | 16 | 7 | cross-site scripting | 11/18 | N | T | T | P | P | — | B7·request-class/12/02 |
| request-class/12/03 | 23 | 9 | buffer overflow | 11/18 | N | T | T | P | P | — | B7·request-class/12/03 |
| request-class/12/04 | 30 | 11 | directory traversal | 11/18 | N | T | T | P | P | — | B7·request-class/12/04 |
| request-class/12/05 | 37 | 13 | buffer overflow | 11/18 | N | T | T | P | P | — | B7·request-class/12/05 |
| request-class/12/06 | 44 | 15 | no indicator | 11/18 | N | T | T | P | P | — | B7·request-class/12/06 |
| request-class/12/07 | 51 | 17 | cross-site scripting | 11/18 | N | T | T | P | P | — | B7·request-class/12/07 |
| request-class/12/08 | 58 | 19 | cross-site scripting | 11/18 | N | T | T | P | P | — | B7·request-class/12/08 |
| request-class/12/09 | 65 | 21 | no indicator | 11/18 | N | T | T | P | P | — | B7·request-class/12/09 |
| request-class/12/10 | 72 | 23 | directory traversal | 11/18 | N | T | T | P | P | — | B7·request-class/12/10 |
| request-class/12/11 | 79 | 25 | no indicator | 11/18 | N | T | T | P | P | — | B7·request-class/12/11 |
| request-class/12/12 | 86 | 27 | cross-site scripting | 11/18 | N | T | T | P | P | — | B7·request-class/12/12 |

#### `study/drills/generated/rule-swap/`

| Key | Q line | A line | Detail | Ref | S | E | D | O | Class | Run | Finding |
|---|---|---|---|---|---|---|---|---|---|---|---|
| rule-swap/01/01 | 7 | 5 | 6 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/01/01 |
| rule-swap/01/02 | 22 | 7 | 5 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/01/02 |
| rule-swap/01/03 | 36 | 9 | 5 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/01/03 |
| rule-swap/01/04 | 50 | 11 | 5 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/01/04 |
| rule-swap/01/05 | 64 | 13 | 5 rows, Allow | 4 | N | T | P | P | P | H6 | B6·rule-swap/01/05 |
| rule-swap/01/06 | 78 | 15 | 6 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/01/06 |
| rule-swap/01/07 | 93 | 17 | 5 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/01/07 |
| rule-swap/01/08 | 107 | 19 | 6 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/01/08 |
| rule-swap/01/09 | 122 | 21 | 5 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/01/09 |
| rule-swap/01/10 | 136 | 23 | 6 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/01/10 |
| rule-swap/01/11 | 151 | 25 | 5 rows, Allow | 4 | N | T | P | P | P | H6 | B6·rule-swap/01/11 |
| rule-swap/01/12 | 165 | 27 | 6 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/01/12 |
| rule-swap/02/01 | 7 | 5 | 5 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/02/01 |
| rule-swap/02/02 | 21 | 7 | 5 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/02/02 |
| rule-swap/02/03 | 35 | 9 | 6 rows, Deny | 4 | N | T | P | P | P | H7 | B6·rule-swap/02/03 |
| rule-swap/02/04 | 50 | 11 | 6 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/02/04 |
| rule-swap/02/05 | 65 | 13 | 5 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/02/05 |
| rule-swap/02/06 | 79 | 15 | 5 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/02/06 |
| rule-swap/02/07 | 93 | 17 | 5 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/02/07 |
| rule-swap/02/08 | 107 | 19 | 6 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/02/08 |
| rule-swap/02/09 | 122 | 21 | 5 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/02/09 |
| rule-swap/02/10 | 136 | 23 | 5 rows, Allow | 4 | N | T | P | P | P | H6 | B6·rule-swap/02/10 |
| rule-swap/02/11 | 150 | 25 | 6 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/02/11 |
| rule-swap/02/12 | 165 | 27 | 5 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/02/12 |
| rule-swap/03/01 | 7 | 5 | 5 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/03/01 |
| rule-swap/03/02 | 21 | 7 | 5 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/03/02 |
| rule-swap/03/03 | 35 | 9 | 6 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/03/03 |
| rule-swap/03/04 | 50 | 11 | 5 rows, Allow | 4 | N | T | P | P | P | H6 | B6·rule-swap/03/04 |
| rule-swap/03/05 | 64 | 13 | 6 rows, Allow | 4 | N | T | P | P | P | H8 | B6·rule-swap/03/05 |
| rule-swap/03/06 | 79 | 15 | 6 rows, Allow | 4 | N | T | P | P | P | H8 | B6·rule-swap/03/06 |
| rule-swap/03/07 | 94 | 17 | 5 rows, Allow | 4 | N | T | P | P | P | H8 | B6·rule-swap/03/07 |
| rule-swap/03/08 | 108 | 19 | 6 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/03/08 |
| rule-swap/03/09 | 123 | 21 | 5 rows, Deny | 4 | N | T | P | P | P | H7 | B6·rule-swap/03/09 |
| rule-swap/03/10 | 137 | 23 | 6 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/03/10 |
| rule-swap/03/11 | 152 | 25 | 6 rows, Deny | 4 | N | T | P | P | P | H8 | B6·rule-swap/03/11 |
| rule-swap/03/12 | 167 | 27 | 5 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/03/12 |
| rule-swap/04/01 | 7 | 5 | 6 rows, Allow | 4 | N | T | P | P | P | H7 | B6·rule-swap/04/01 |
| rule-swap/04/02 | 22 | 7 | 6 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/04/02 |
| rule-swap/04/03 | 37 | 9 | 5 rows, Allow | 4 | N | T | P | P | P | H8 | B6·rule-swap/04/03 |
| rule-swap/04/04 | 51 | 11 | 6 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/04/04 |
| rule-swap/04/05 | 66 | 13 | 5 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/04/05 |
| rule-swap/04/06 | 80 | 15 | 6 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/04/06 |
| rule-swap/04/07 | 95 | 17 | 6 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/04/07 |
| rule-swap/04/08 | 110 | 19 | 5 rows, Deny | 4 | N | T | P | P | P | H6 | B6·rule-swap/04/08 |
| rule-swap/04/09 | 124 | 21 | 5 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/04/09 |
| rule-swap/04/10 | 138 | 23 | 6 rows, Allow | 4 | N | T | P | P | P | H6 | B6·rule-swap/04/10 |
| rule-swap/04/11 | 153 | 25 | 6 rows, Allow | 4 | N | T | P | P | P | H6 | B6·rule-swap/04/11 |
| rule-swap/04/12 | 168 | 27 | 6 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/04/12 |
| rule-swap/05/01 | 7 | 5 | 5 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/05/01 |
| rule-swap/05/02 | 21 | 7 | 6 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/05/02 |
| rule-swap/05/03 | 36 | 9 | 6 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/05/03 |
| rule-swap/05/04 | 51 | 11 | 5 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/05/04 |
| rule-swap/05/05 | 65 | 13 | 5 rows, Deny | 4 | N | T | P | P | P | H9 | B6·rule-swap/05/05 |
| rule-swap/05/06 | 79 | 15 | 6 rows, Allow | 4 | N | T | P | P | P | H8 | B6·rule-swap/05/06 |
| rule-swap/05/07 | 94 | 17 | 6 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/05/07 |
| rule-swap/05/08 | 109 | 19 | 5 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/05/08 |
| rule-swap/05/09 | 123 | 21 | 6 rows, Allow | 4 | N | T | P | P | P | H8 | B6·rule-swap/05/09 |
| rule-swap/05/10 | 138 | 23 | 5 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/05/10 |
| rule-swap/05/11 | 152 | 25 | 6 rows, Deny | 4 | N | T | P | P | P | H6 | B6·rule-swap/05/11 |
| rule-swap/05/12 | 167 | 27 | 5 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/05/12 |
| rule-swap/06/01 | 7 | 5 | 5 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/06/01 |
| rule-swap/06/02 | 21 | 7 | 6 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/06/02 |
| rule-swap/06/03 | 36 | 9 | 5 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/06/03 |
| rule-swap/06/04 | 50 | 11 | 6 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/06/04 |
| rule-swap/06/05 | 65 | 13 | 6 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/06/05 |
| rule-swap/06/06 | 80 | 15 | 5 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/06/06 |
| rule-swap/06/07 | 94 | 17 | 6 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/06/07 |
| rule-swap/06/08 | 109 | 19 | 5 rows, Allow | 4 | N | T | P | P | P | H7 | B6·rule-swap/06/08 |
| rule-swap/06/09 | 123 | 21 | 5 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/06/09 |
| rule-swap/06/10 | 137 | 23 | 5 rows, Deny | 4 | N | T | P | P | P | H7 | B6·rule-swap/06/10 |
| rule-swap/06/11 | 151 | 25 | 5 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/06/11 |
| rule-swap/06/12 | 165 | 27 | 5 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/06/12 |
| rule-swap/07/01 | 7 | 5 | 5 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/07/01 |
| rule-swap/07/02 | 21 | 7 | 6 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/07/02 |
| rule-swap/07/03 | 36 | 9 | 6 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/07/03 |
| rule-swap/07/04 | 51 | 11 | 5 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/07/04 |
| rule-swap/07/05 | 65 | 13 | 5 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/07/05 |
| rule-swap/07/06 | 79 | 15 | 5 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/07/06 |
| rule-swap/07/07 | 93 | 17 | 6 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/07/07 |
| rule-swap/07/08 | 108 | 19 | 5 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/07/08 |
| rule-swap/07/09 | 122 | 21 | 6 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/07/09 |
| rule-swap/07/10 | 137 | 23 | 6 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/07/10 |
| rule-swap/07/11 | 152 | 25 | 6 rows, Allow | 4 | N | T | P | P | P | H6 | B6·rule-swap/07/11 |
| rule-swap/07/12 | 167 | 27 | 5 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/07/12 |
| rule-swap/08/01 | 7 | 5 | 5 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/08/01 |
| rule-swap/08/02 | 21 | 7 | 6 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/08/02 |
| rule-swap/08/03 | 36 | 9 | 5 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/08/03 |
| rule-swap/08/04 | 50 | 11 | 5 rows, Allow | 4 | N | T | P | P | P | H7 | B6·rule-swap/08/04 |
| rule-swap/08/05 | 64 | 13 | 6 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/08/05 |
| rule-swap/08/06 | 79 | 15 | 6 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/08/06 |
| rule-swap/08/07 | 94 | 17 | 5 rows, Deny | 4 | N | T | P | P | P | H7 | B6·rule-swap/08/07 |
| rule-swap/08/08 | 108 | 19 | 5 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/08/08 |
| rule-swap/08/09 | 122 | 21 | 6 rows, Deny | 4 | N | T | P | P | P | H6 | B6·rule-swap/08/09 |
| rule-swap/08/10 | 137 | 23 | 5 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/08/10 |
| rule-swap/08/11 | 151 | 25 | 5 rows, Deny | 4 | N | T | P | P | P | H6 | B6·rule-swap/08/11 |
| rule-swap/08/12 | 165 | 27 | 6 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/08/12 |
| rule-swap/09/01 | 7 | 5 | 5 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/09/01 |
| rule-swap/09/02 | 21 | 7 | 6 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/09/02 |
| rule-swap/09/03 | 36 | 9 | 5 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/09/03 |
| rule-swap/09/04 | 50 | 11 | 6 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/09/04 |
| rule-swap/09/05 | 65 | 13 | 6 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/09/05 |
| rule-swap/09/06 | 80 | 15 | 6 rows, Allow | 4 | N | T | P | P | P | H6 | B6·rule-swap/09/06 |
| rule-swap/09/07 | 95 | 17 | 5 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/09/07 |
| rule-swap/09/08 | 109 | 19 | 5 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/09/08 |
| rule-swap/09/09 | 123 | 21 | 5 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/09/09 |
| rule-swap/09/10 | 137 | 23 | 5 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/09/10 |
| rule-swap/09/11 | 151 | 25 | 6 rows, Allow | 4 | N | T | P | P | P | H6 | B6·rule-swap/09/11 |
| rule-swap/09/12 | 166 | 27 | 5 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/09/12 |
| rule-swap/10/01 | 7 | 5 | 6 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/10/01 |
| rule-swap/10/02 | 22 | 7 | 5 rows, Deny | 4 | N | T | P | P | P | H6 | B6·rule-swap/10/02 |
| rule-swap/10/03 | 36 | 9 | 5 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/10/03 |
| rule-swap/10/04 | 50 | 11 | 5 rows, Deny | 4 | N | T | P | P | P | H6 | B6·rule-swap/10/04 |
| rule-swap/10/05 | 64 | 13 | 6 rows, Allow | 4 | N | T | P | P | P | H6 | B6·rule-swap/10/05 |
| rule-swap/10/06 | 79 | 15 | 5 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/10/06 |
| rule-swap/10/07 | 93 | 17 | 5 rows, Allow | 4 | N | T | P | P | P | H7 | B6·rule-swap/10/07 |
| rule-swap/10/08 | 107 | 19 | 6 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/10/08 |
| rule-swap/10/09 | 122 | 21 | 6 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/10/09 |
| rule-swap/10/10 | 137 | 23 | 5 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/10/10 |
| rule-swap/10/11 | 151 | 25 | 5 rows, Allow | 4 | N | T | P | P | P | — | B6·rule-swap/10/11 |
| rule-swap/10/12 | 165 | 27 | 6 rows, Deny | 4 | N | T | P | P | P | — | B6·rule-swap/10/12 |

#### `study/drills/generated/string-to-numeric/`

| Key | Q line | A line | Detail | Ref | S | E | D | O | Class | Run | Finding |
|---|---|---|---|---|---|---|---|---|---|---|---|
| string-to-numeric/01/01 | 7 | 5 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/01/02 | 9 | 7 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/01/03 | 11 | 9 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/01/04 | 13 | 11 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/01/05 | 15 | 13 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/01/06 | 17 | 15 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/01/07 | 19 | 17 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/01/08 | 21 | 19 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/01/09 | 23 | 21 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/01/10 | 25 | 23 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/01/11 | 27 | 25 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/01/12 | 29 | 27 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/03/01 | 7 | 5 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/03/02 | 9 | 7 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/03/03 | 11 | 9 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/03/04 | 13 | 11 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/03/05 | 15 | 13 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/03/06 | 17 | 15 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/03/07 | 19 | 17 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/03/08 | 21 | 19 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/03/09 | 23 | 21 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/03/10 | 25 | 23 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/03/11 | 27 | 25 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/03/12 | 29 | 27 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/04/01 | 7 | 5 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/04/02 | 9 | 7 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/04/03 | 11 | 9 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/04/04 | 13 | 11 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/04/05 | 15 | 13 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/04/06 | 17 | 15 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/04/07 | 19 | 17 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/04/08 | 21 | 19 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/04/09 | 23 | 21 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/04/10 | 25 | 23 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/04/11 | 27 | 25 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/04/12 | 29 | 27 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/05/01 | 7 | 5 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/05/02 | 9 | 7 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/05/03 | 11 | 9 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/05/04 | 13 | 11 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/05/05 | 15 | 13 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/05/06 | 17 | 15 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/05/07 | 19 | 17 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/05/08 | 21 | 19 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/05/09 | 23 | 21 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/05/10 | 25 | 23 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/05/11 | 27 | 25 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/05/12 | 29 | 27 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/109/01 | 7 | 5 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/109/02 | 9 | 7 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/109/03 | 11 | 9 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/109/04 | 13 | 11 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/109/05 | 15 | 13 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/109/06 | 17 | 15 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/109/07 | 19 | 17 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/109/08 | 21 | 19 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/109/09 | 23 | 21 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/109/10 | 25 | 23 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/109/11 | 27 | 25 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/109/12 | 29 | 27 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/27/01 | 7 | 5 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/27/02 | 9 | 7 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/27/03 | 11 | 9 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/27/04 | 13 | 11 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/27/05 | 15 | 13 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/27/06 | 17 | 15 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/27/07 | 19 | 17 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/27/08 | 21 | 19 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/27/09 | 23 | 21 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/27/10 | 25 | 23 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/27/11 | 27 | 25 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/27/12 | 29 | 27 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/39/01 | 7 | 5 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/39/02 | 9 | 7 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/39/03 | 11 | 9 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/39/04 | 13 | 11 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/39/05 | 15 | 13 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/39/06 | 17 | 15 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/39/07 | 19 | 17 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/39/08 | 21 | 19 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/39/09 | 23 | 21 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/39/10 | 25 | 23 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/39/11 | 27 | 25 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/39/12 | 29 | 27 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/55/01 | 7 | 5 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/55/02 | 9 | 7 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/55/03 | 11 | 9 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/55/04 | 13 | 11 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/55/05 | 15 | 13 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/55/06 | 17 | 15 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/55/07 | 19 | 17 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/55/08 | 21 | 19 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/55/09 | 23 | 21 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/55/10 | 25 | 23 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/55/11 | 27 | 25 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/55/12 | 29 | 27 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/67/01 | 7 | 5 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/67/02 | 9 | 7 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/67/03 | 11 | 9 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/67/04 | 13 | 11 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/67/05 | 15 | 13 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/67/06 | 17 | 15 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/67/07 | 19 | 17 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/67/08 | 21 | 19 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/67/09 | 23 | 21 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/67/10 | 25 | 23 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/67/11 | 27 | 25 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/67/12 | 29 | 27 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/84/01 | 7 | 5 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/84/02 | 9 | 7 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/84/03 | 11 | 9 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/84/04 | 13 | 11 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/84/05 | 15 | 13 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/84/06 | 17 | 15 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/84/07 | 19 | 17 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/84/08 | 21 | 19 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/84/09 | 23 | 21 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/84/10 | 25 | 23 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/84/11 | 27 | 25 | encode | 2/C | N | T | T | N | T | — | — |
| string-to-numeric/84/12 | 29 | 27 | encode | 2/C | N | T | T | N | T | — | — |
