# Study and framework re-audit · #102 · rc-2

**Astra · ROOM-DIRTY-AUDIT · independent post-build comparison**

Base `7d99232099c106c4e770f6740fe7d392dbb2a47d` → integration `d598909801a5a26adf756d07d6b09a9ea52c7618`. Audit HEAD before inspection and after comparison, before the report commit, was the integration commit in both checks. Only the three reports are committed.

`S` means `/tmp/claude-1000/-home-june-ap-cy/d4bdb68c-0949-4167-9f7b-754db5d2e322/scratchpad`. Line numbers refer to the integration commit unless marked base. R1–R5 and Constraint 7 apply. I classify similarity and leave legal decisions to the owner.

**0 blocking, 10 should-review, 1 note.** The three blocking items in #317 are resolved. Across the 68 checklist rows below, 51 are resolved, 12 partly resolved and five not resolved. This counts each short definition and knowledge line separately, before the five additional checks. The outstanding questions concern grammatical frames and example selection in the revised text. These are comparison findings, without a technical-accuracy or build verdict.

## Inputs and measurement

Reference is `/home/june/Downloads/ap-cybersecurity-course-and-exam-description.pdf`, SHA-256 `169ac424ba436754de71c2ba2e09541eb43bfaf170435f39f4cec55c67c597da`. I used Poppler default and raw text, `S/ceb.txt` as the layout extraction, and `S/discovery-ced.md` for navigation. Page numbers are physical PDF pages from 1. The map is outside the word count.

I enumerated all 62 changed paths under `study` and `specs/framework` from the zero-context diff. I checked removals against the issue and measured the resulting blocks touched by added or replaced lines. Count a whole paragraph, list entry, table cell, individual YAML value or SVG title, description or text node. Remove markup, link destinations, glossary keys and cross-references, and checklist IDs and navigation. Keep figure alt text. Of the 46 drill paths, exclude questions, options, stimuli and item metadata under #103. Retain changed directions before question 1, explanations, answer sheets and option evidence. I checked the requested operand substitution separately without assessing the question.

Normalize NFKC, case-fold, drop soft hyphens and apostrophes, then take ASCII alphanumeric runs. Compare with and without joining line-end hyphens. Reference runs stop at blank lines and page breaks. No stemming or stop-word removal. At each start take the longest exact contiguous match across streams, discard contained spans and count each candidate occurrence once. Maximum search length 55. I screened 498 blocks, with 56 fenced lines, 17 command entries and six term entries checked separately. I also checked selection, progression of clauses and examples against the corresponding LO or EK. A common term or necessary procedural sequence alone does not establish tracking.

**Longest retained run 10 words, seven occurrences of six or more.** The nine raw six-plus hits in the 498 blocks include one expanded name with article (F3:40, six) and one selector list (C:299, seven), both excluded. The seven retained mixed hits are F1:285 (6), F3:33 (8), F3:40 (6), F3:297 (9), F3:392 (7), F4:214 (10) and C:216 (6). This conservative count includes connectors between technical names and an article across a punctuation boundary. For sensitivity, setting aside both naming formulas at F4:214 and C:216 leaves five hits and a maximum of nine. No entire revised LO or EK reproduces its source statement.

**Location key.** F1–F5 = `specs/framework/unit-N.yaml`, G1–G5 = `study/guides/unit-N.md`, L = `study/glossary.md`, K = `study/checklist.md`, V = `study/assets/unit-5/traversal-climb.svg`. C, R and P denote `study/reference/crypto-and-hashing.md`, `study/reference/log-indicators.md` and `study/reference/permissions.md`. D denotes `study/drills/unit-5/`. Runs in item tables are raw maxima in the named passage against the entire PDF, including terms. A cited page is the structural comparator. A short maximum may occur elsewhere. Base numbers identify the #317 checklist, including rows shifted by wrapping.

## #317 blocking items

| Item | Current location | PDF p. | Verdict | Run and structure |
|---|---|---|---|---|
| B-01 / W1 | G2:153, L:180 | 59 | resolved | 10 → 3. A period-based decision test replaces the borrowed predicate. The glossary repeats that test. |
| E3 | G5:105–125,183–188, V:2–3,24–53, L:14,16,698, F5:124–128 | 129 | resolved | Guide 3, SVG 3, glossary 3, index 3. All four discretionary particulars changed. The catalog context, start, depth and destination agree across guide, alt text, SVG description, labels and glossary. The index retains no stored path case. The four upward transitions and destination labels agree with the new account. |
| T1 | F5:356–359,372–373, G5:362–373,418–445, C:295–300 | 135–136 | resolved | 0/3 original numeric demonstrations and 0/1 original symbolic demonstration in the new set. The new operand and prediction exercise carry through the table, progressive edits and sheet. Raw 7 for selector syntax, 5 in surrounding prose. |

## #317 prose and objective items

| Item | Current location | PDF p. | Verdict | Run and structure |
|---|---|---|---|---|
| ACL / W2 | G3:337 | 85 | resolved | 9 → 4. Operation precedes the name. Only the expanded name with acronym reaches four. Separate index issue A05. |
| Firewall placement / W3 | G3:325 | 86 | resolved | 8 → 2 in the disputed sentence, 3 in its paragraph. Library-specific path tracing replaces the endpoint formula. |
| Smurf evidence / W4 | R:356 cell 2 | 92 | resolved | 8 → 2. Observation and attribution are organized differently. |
| Scanner / W5 | G3:87, F3:103 | 78 | resolved | 3 each. Changed ordering on both surfaces, plus a different framing of the checks and report. |
| Hybrid detection | G3:524, G4:440, L:372 | 91,119 | resolved | 2 in the definition at all sites. Describes concurrent checks in operational terms. |
| Hash definition and examples | C:216, F4:214–222 | 106 | partly resolved | 6 and 10. The sheet uses new input examples and four algorithms. The index preserves all six algorithm choices, rearranged, and an exact naming frame. A07. |
| Data in use | G5:452–453, L:200 | 131 | resolved | 4 including the term and copula. The definition turns on what a running program does. |
| Symmetric encryption | G5:677–678, L:803 | 139–140 | resolved | 3 including the term. Different subject and linked actions. |
| Security guard | G2:459, L:729 | 68–69 | resolved | 2. Concrete interventions replace the general predicate. |
| Target value | G2:102, L:866 | 58 | resolved | 5 for the name with article. Now a question about the actor's gain. |
| Embedded computer | G4:72, L:289 | 102–103 | resolved | 2. The containing machine comes first and the job is illustrated independently. |
| Recommendation / W11 | F5:545–547, G5:782–785 | 143 | resolved | 6 → 3 in each block. The old paired opening is gone. The explanation and examples have new placement. |
| LO 3.5.B | F3:405, K:61 | 90 | resolved | 2. AI is now the actor, with the organization's actions expressed as verbs. |
| LO 2.1.A | F2:15, K:31 | 55 | resolved | 3. Adds a given situation before the classification task. |
| LO 5.2.C | F5:245–246, K:92 | 133 | resolved | 3. The requirement precedes the choice. |
| LO 1.5.A | F1:281, K:26 | 48 | resolved | 2. Changes the actor and reverses the objects. |

## #317 knowledge lines

Each row addresses one cited base line. References to A-numbers below use the suffix of the findings ID.

| Base | Current line and EK | PDF p. | Verdict | Run and structure |
|---|---|---|---|---|
| F1:103 | F1:103 · 1.2.B.1 | 42 | partly resolved | 5. The groups change places but the same personal examples and constructed pattern remain. A09. |
| F1:168 | F1:168 · 1.3.B.2 | 45 | resolved | 4. Condition and effect precede attribution. |
| F1:242 | F1:242 · 1.4.A.6 | 47 | partly resolved | 4. Three uses remain in reverse order. A09. |
| F1:252 | F1:252 · 1.4.B.1 | 47 | resolved | 5. Agreement and later use now form a time sequence. |
| F1:258 | F1:258 · 1.4.B.2 | 47 | not resolved | 3. The direction, conditional case and further check track together. A01. |
| F1:285 | F1:285 · 1.5.A.1 | 48 | partly resolved | 6. Review moves first, but both illustrative settings now occur together in source order. A09. |
| F1:292 | F1:292 · 1.5.A.2 | 48 | resolved | 3. Reviewer leads, with the tool's role subordinate. |
| F2:166 | F2:166 · 2.1.D.3 | 57 | resolved | 3. Two estimates framed as questions, in a different order. |
| F2:179 | F2:179 · 2.1.D.5 | 58 | resolved | 3. New subject and loss grouping, no stored case. |
| F2:228 | F2:228 · 2.1.E.5 | 59 | not resolved | 4. Three conceptual steps and the internal list now follow in parallel. A02. |
| F2:250 | F2:250 · 2.1.F.2 | 60 | resolved | 4. Classification order changes and illustrative bundles drop out. |
| F2:315 | F2:315 · 2.2.A.3 | 63 | resolved | 3. Participant-led event precedes the label. |
| F2:322 | F2:322 · 2.2.A.4 | 63 | resolved | 2. Means of observation moved into the opening clause. |
| F2:494 | F2:494 · 2.4.A.2 | 68 | resolved | 2. The observed event drives the sentence. |
| F2:546 | F2:546 · 2.4.C.1 | 69 | not resolved | 5. Three uses and two qualifying clauses track closely. A03. |
| F3:19 | F3:19 · 3.1.A.1 | 76 | resolved | 5. Category introduced up front, broader explanation at end. Remaining causal order follows the process. |
| F3:33 | F3:33 · 3.1.A.3 | 77 | not resolved | 8. The new sequence and a verb-bearing bridge track. A04. |
| F3:40 | F3:40 · 3.1.A.4 | 77 | resolved | 6 twice. The classification now precedes the specific process. Short overlaps are constrained. A11. |
| F3:69 | F3:69 · 3.1.B.4 | 78 | resolved | 4. Consequences precede the coverage condition. |
| F3:116 | F3:116 · 3.1.C.4 | 79 | partly resolved | 4. Three illustrations survive in reverse order. A09. |
| F3:154 | F3:154 · 3.2.A.2 | 80 | resolved | 3. Different control examples and new grammatical subject. |
| F3:167 | F3:167 · 3.2.A.4 | 81 | resolved | 4. A technical authentication relationship remains, but the surrounding policy package changes. |
| F3:247 | F3:247 · 3.3.B.3 | 83 | resolved | 5. Outcome before condition, with a shared technical noun group. |
| F3:286 | F3:286 · 3.4.A.4 | 85 | partly resolved | 5. Baseline moves but the complete three-feature sequence remains. A08. |
| F3:297 | F3:297 · 3.4.B.1 | 85 | not resolved | 9. Same actor, naming insertion and relative clause. A05. |
| F3:392 | F3:392 · 3.5.A.3 | 89 | partly resolved | 7. The comparison and added capability still lead into the same three actions, reversed. A06. |
| F3:490 | F3:490 · 3.5.D.4 | 92 | resolved | 3. Consequences precede the comparison of systems. |
| F4:40 | F4:40–41 · 4.1.A.3 | 102 | partly resolved | 2. Properties move first but the device trio only rotates. A09. |
| F4:58 | F4:59–61 · 4.1.A.5 | 103 | resolved | 3. New groupings by setting and several new examples. |
| F4:356 | F4:356–358 · 4.2.C.3 | 109 | resolved | 3. Evaluation comes first and the objects change. |
| F4:554 | F4:554–555 · 4.3.D.4 | 116 | resolved | 4. Match fields regrouped by kind, endpoints last. |
| F4:601 | F4:601–603 · 4.4.A.4 | 117 | resolved | 3. Observations precede the label and the evidence sources. |
| F4:668 | F4:668–670 · 4.4.C.2 | 119 | resolved | 5. Benefit before the earlier conditions. |
| F4:677 | F4:677–678 · 4.4.C.3 | 119 | resolved | 3. Trade-off reversed and condensed. |
| F5:51 | F5:51–52 · 5.1.B.1 | 127 | resolved | 3. The execution alternatives switch places and definition moves last. |
| F5:265 | F5:266 · 5.2.C.3 | 133 | partly resolved | 5. Model layering moves first, but the time restriction still illustrates the override. A10. |
| F5:271 | F5:272 · 5.2.C.4 | 134 | resolved | 4. Exception before general authority. |
| F5:387 | F5:388 · 5.3.A.1 | 139 | resolved | 4. The inverse operation leads, purpose comes last. |
| F5:482 | F5:483 · 5.4.A.1 | 142 | resolved | 4. The parties and condition precede the method. |
| F5:500 | F5:501–503 · 5.4.A.3 | 142 | resolved | 5. Contingency first, ordinary handling second. The condition and its necessary consequence stay paired. |
| F5:637 | F5:640 · 5.5.B.1 | 147 | partly resolved | 3. New opening, same three examples reversed. A09. |
| F5:717 | F5:720–721 · 5.6.B.3 | 149 | partly resolved | 3. Requirement first, same four categories reversed. A09. |
| F5:738 | F5:741–743 · 5.6.C.2 | 149 | partly resolved | 3. Time groups inverted, with the same two and three illustrations. A09. |

## #317 examples and additional changes

| Item | Current location | PDF p. | Verdict | Run and structure |
|---|---|---|---|---|
| Device tiers / E1 | G4:66, F4:178–201,739–740 | 105 | resolved | Guide 2, index 5 including classification fields. 0/3 stored cases remain. A paired local contrast replaces the attributed aside. |
| Data tiers / E2 | G5:152–158, F5:151,160,169 | 130 | resolved | Guide 3, index 4. 0/3 stored cases remain. A change in contents drives the new comparison. |
| Impersonation / E4 | G1:516–523,532–535,559–564,568–611 | 37,46–47 | resolved | 3. Only the underlying impersonation premise remains of three flagged particulars. The working relationship, requested act and evidence checks form a distinct case. |
| Policy examples / T3 | F3:147,154,160,167, G3:140–145 | 80–81 | resolved | Index 4/3/5/4, guide ≤4. All four example bundles change. A named protocol and its verification relationship recur, but the former paired technical requirements no longer travel together. |
| Command arguments | C:77–110,118–163,172–211, G5:608–621,814–822, F5:466–467,588–597,777–779, D topic-5.3/items/q02.yaml:17 and worksheet.md:20 | 140,144,150 | resolved | Up to 7 syntax tokens. Accompanying sheet and guide prose ≤3, index narrative 4. The sample names, password and output references change consistently across all three families. The two drill sites agree on the substitution. Only that substitution was checked inside the question. |
| Stored rules | F3:354–355,363–364 | 86–87 | resolved | Up to 5 syntax tokens. 0/4 complete rules repeat. Changes include decisions, address blocks and the precedence case. |
| Additional permission explanation | P:83–84 (`go+x`) | 136,182–183 | resolved | 4. The scope of the example and its preserved settings change. |
| Additional example 2 | P:111–114,120,126–127 | 136 | resolved | 2 prose words. The selected value, interpretation and displayed result all change. |
| Additional example 9 | P:228–230,234–243 | 136,182–183 | resolved | 4. Different starting state and symbolic edit. The prose follows the modified exercise. |
| Regenerated glossary | L:14,16,180,200,289,372,698,729,803,866 | 58–59,68–69,91,102–103,119,129,131,139–140 | resolved | 10/10 definitions occur verbatim after normalization in their revised guides. Maxima in line order 2,2,3,4,2,2,3,2,3,5. No independent addition. |
| Regenerated checklist | K:26,31,61,92 | 48,55,90,133 | resolved | 4/4 objective texts equal their updated index values after normalization. Maxima 2,3,2,3. |

Other in-scope drill material contributes 274 blocks. `study/drills/generated/{request-class,rule-swap}/` contributes 20 revised introductions at line 5 and 240 answer entries at lines 5–27 across the changed seeds. D `topic-5.1/items/q01.yaml:37–40,44–50` and `topic-5.1/answers.md:5–15`, plus `topic-5.3/items/q02.yaml:48–51` and `topic-5.3/answers.md:17`, contribute 14 explanation and evidence blocks. Maximum 3 against the PDF, including pp. 86–87,129,140,151. No new tracking found in the explanations, evidence or directions. The two topic worksheets contain only question changes. Generated question text and the technical quality of the exercises belong to other reviews.

## Findings

Severity reflects the type and extent of overlap. No complete copied knowledge sentence or comparably specific reused walkthrough emerged. I grouped selection-only cases under A09 so the number of affected lines remains visible without treating each permutation as a separate severity decision. All proposed actions concern our own passages.

| ID | Severity | Class | Our location | PDF p. | Measurement | Sanitized description |
|---|---|---|---|---|---|---|
| astra-rc2-A01 | should-review | structure | F1:258 | 47 | 3 words, 3 aligned moves | The new two-sentence division puts the direction, a particular conditional example and the remaining requirement in the same progression. Reconsider the conditioning and illustration together. |
| astra-rc2-A02 | should-review | structure | F2:228 | 59 | 4 words, 3/3 stages | The rewrite restores the same progression of definition, tolerance and qualification, including the ordered trio inside the definition. Reorganize the explanation beyond clause merging. |
| astra-rc2-A03 | should-review | structure | F2:546 | 69 | 5 words plus two 4-word runs | The three camera uses now follow the same progression with matching conditional transitions. Reconsider the grouping and grammatical links. |
| astra-rc2-A04 | should-review | structure and wording | F3:33 | 77 | 5 → 8 words | A new verb phrase bridges a technical name and the next action. The wider paragraph also tracks the example's progression. Separate the explanation from that sequence. |
| astra-rc2-A05 | should-review | structure and wording | F3:297 | 85 | 5 → 9 words | The new subject, inserted definition and relative clause track together on both sides of the fixed name. Rework the sentence frame. The guide counterpart is already clear. |
| astra-rc2-A06 | should-review | selection and wording | F3:392 | 89 | 4 → 7 words, 3/3 choices | Reversal of the same action list leaves the comparison and a new shared middle clause. Review the illustration and comparison together. |
| astra-rc2-A07 | should-review | naming frame and selection | F4:214–222, C:216 | 106 | 10 and 6 words, 6/6 index choices | Two technical names account for most of the longest run. The shared link between them and the preserved index set merit review. The sheet changes the examples and the rest of the definition. Retain required names while reassessing the explanatory frame and discretionary selection. |
| astra-rc2-A08 | should-review | ordered selection | F3:286 | 85 | 5 words, 3/3 features in order | The outer comparison changes direction but the feature list still presents all three items in sequence. Review the list apart from the mandatory vocabulary. |
| astra-rc2-A09 | should-review | selection | F1:103,242,285, F3:116, F4:40–41, F5:640,720–721,741–743 | 42,47–48,79,102,147,149 | Respective runs 5,4,6,4,2,3,3,3 | Eight revisions retain the illustrative sets detailed above. Several simply reverse or rotate them. F1:285 newly joins both examples in a six-word run. Check which choices are required facts and independently select discretionary illustrations under #317. |
| astra-rc2-A10 | should-review | retained example | F5:266 | 133 | 5 words, 1 paired condition and outcome | The time-based exception to otherwise authorized access remains the sole illustration. The detailed setting is absent. Review the discretionary condition separately from the rule. |
| astra-rc2-A11 | note | mixed term and connective | F3:40 | 77 | 5 → 6 words after filtering | A prepositional phrase and the next article meet across punctuation. The surrounding definition is reordered and the remaining process has a natural sequence. No separate rewrite indicated. |

Accepted rc-1 findings remain outside this review. No reference image or code was reproduced.
