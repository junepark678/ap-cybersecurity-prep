# Practice Exam 4 · Astra round 3

## Header

**Astra approves this build at 100/100.** Q54 has one defensible answer, B. The revised explanation resolves the one open finding. The proposed entry records this stage only.

| Field | Value |
|---|---|
| Exam, stage, round | exam-4 · astra · 3 |
| Reviewer model and review date | gpt-6.3-astra · 2026-12-19 |
| Frozen revision | `ba4be8e0967349f67000ac77eca176d99153e995` |
| Current exam_hash | `0a3409ce0f830b7e5bd752b10efe32582a65c1732dfac333b716180cf8784e6a` |
| Previous exam_hash | `83dd1030cf70b68e860a65ffdb65709256dd0f339685c1de8d72ebc533d45c86` |
| Manifest hash | `a06c82c3c39ca3f2e12aa79adbf77b68b3a4c57ce327db11c76c01c7779782b6` |
| FRQ hash | `7fc91b8c15c007df84e46e7274bd367ae2ac9f4bea0229145e1a740bb108be8a` |
| Scope | changed · exam-4-q54 · explanations.pdf p. 15 · no removals |
| Scope SHA-256 | `16bcfab94d1e7991f1bd59a6bf817aad72f886b6df75a63bd4611e45efb218c6` |
| Review brief SHA-256 | `ddc09a4708754c76dd16d561d0c0ddb4e84121534f96fc376837e4b983eddd27` |
| Compiled hashes.json SHA-256 | `4960a7fb52e13930a6dfa2f5c27aa7c32eb3e0dc40b72fac823e6711670006b3` |
| Qualification SHA256SUMS digest | `9d0fa86ceecc7a9b3e367943f49ecde7076da32315df65d08807c3e584dab14e` |
| Current pages.json SHA-256 | `386c7140f695c3ca852e5ad22647b1e0a0fc8c901754bacae5cca8574e71886e` |

**Room and independence.** I read the council brief first. I used only the frozen repository and its supplied evidence. I did not use the live checkout, outside references, comparison results, excluded materials, GitHub, or another reviewer to perform this review. I followed no source locator. The certification log records the clean framework, skills, boundaries, calibration and format at `13f168582f370567c35e911fc40006091c6ee1d0` with no reopening shown. I used that index for alignment and the calibration profile only as a limited design reference. This is an editorial review of the printed claims and answer alignment. I did no cryptanalytic work.

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---:|---|---|:---:|:---:|:---:|---|---|
| 54 | exam-4-q54 | bc963b7d38c5 | B | B | yes | agree | — |

Full Q54 hash is `bc963b7d38c5a7d654fda07b2c91b5eab6d3af07a234bc827b774d1baaad91a8`. The FRQ is unchanged. P34 carries all fourteen parts from the prior same-stage full solve. No new written-answer scores are claimed.

### Blind evidence and objections

Before comparison I read only the brief, the neutral scope fields, the blank solve table and the public Section I booklet at p. 20. I saved my answer and objections at **2026-12-19T14:24:32+00:00**, hashed them and made the saved files and hash list read-only. The time comes from the local clock. I opened the finding details, records, sealed documents, plans and check evidence only after this freeze. The only file opened under reviews was `reviews/exam-4/astra-r2.md`, after the freeze. I rechecked the original hashes without changing my solve.

| Frozen input or output | SHA-256 |
|---|---|
| Public section-i.pdf | `aed2644abe62c8f765069083952651b2c0a2a857ba84868406d6bbd16d44bfbf` |
| Bundle blank table | `16be7ac4916794c9de8b31ae59978940e77a9111e26604e259232ebd1aa409e6` |
| section-i-p20.txt | `87ab2df1a2f078fd21ab40cce8cf893c33d0be4183bb17e97418dc9ba21f4bdb` |
| Scoped solve-table.yaml | `d552376a16f3e47b3718d3990ca7687934164c494f2dc2d64f576559563c2dca` |
| objections.md | `ede0bb356c5a286eebf07a9a977252a42e85d50b9e2bbd8c3850800c2f278b6d` |
| blind.sha256 | `e05c3fb08084d69c5d6d74be71b110f4614516ff170a4679adbd6e78e435495c` |

**Saved decision.** The word “unlike” requires a distinguishing reason. B gives one and relates it to what a match can establish. A describes a shared property, C varies output length with the input, and D asserts an unsupported size comparison and storage problem. No calculation, tie or missing information.

**Saved objections and resolution.** A is a true observation at the level of the printed course model. It still fails the comparison. I also checked whether the explanation implied anything about a specific existing verifier or the cause of the earlier sign-in. The explanation stays with the general policy question. It draws neither incident conclusion. The second policy concerns a separate decision. The notice, stem, key and student explanation thus agree.

## Scores

| Criterion | Score | Active deductions |
|---|---:|---|
| C1 · Item correctness | 100 | — |
| C2 · Framework alignment and calibration | 100 | — |
| C3 · Distractors and answer spotting | 100 | — |
| C4 · Novelty and leakage | 100 | — |
| C5 · Whole-exam construction | 100 | — |
| C6 · Free response and scoring | 100 | — |
| C7 · Diversity within the exam | 100 | — |
| C8 · Presentation | 100 | — |
| C9 · Other findings | 100 | — |
| **Overall** | **100** | Minimum of the nine scores |

## Findings

### astra-r2-01 · C3 · minor · 1 point → 0 · fixed

**Where and why.** Rule 6.1 requires each choice annotation to be true of that choice. The previous note for Q54 A extended a statement about some inputs to every output value. This could teach a stronger claim than the choice supported.

**Verification.** I compared `exams/exam-4/items/q54.yaml` fields `options.A`, `option_evidence.A` and both explanation paragraphs with the actual notice in `stimuli/exam-4-s05.yaml`, Section I p. 20, Answer Key p. 2, the compiled explanation, the Explanations p. 15 text and the full-size image. The note now says “With a fixed output length, some different inputs must share a digest.” It then explains why this observation also applies to suitable alternatives. The quantifier agrees with choice A, the main explanation and EKs 4.2.A.1–2. The printed note gives the actual reason A fails. B remains the key. The old universal wording no longer appears in the student material. A loose shorthand remains in the private `review_note` only. It is outside the printed claim and absent from the student package.

This disposes of the only open or disputed Astra finding identified by the supplied scope and the previous round. I found no new scoring defect. The ten earlier fixed entries remain closed.

## Coverage

### Scope and carry under P29–P34

The supplied `verified-scope.json`, `next.json`, `status.json` and reconciled Astra status agree. Only Q54 lacked a current solve. I verified the compiler's hash chain against the records and matched all 61 identities and hashes to the bundle. The R2 table directly confirms unchanged hashes for Q14, 16, 17, 22, 29, 32, 37, 42, 55, 57, 58 and the FRQ. Its old Q54 hash was `5202b1c9e4c49e5bd29a8e6ac57197d7ed31e576f32deb6f981939b3e86c29fa`. R2 documents 48 earlier matching MCQs. I relied on the supplied current status for that carry without opening R1 or a ledger. An unchanged Q55 hash also confirms the resolved common notice is unchanged.

That gives 59 carried MCQs, one carried FRQ and one fresh MCQ, or **61/61** at current hashes. I reassessed C1–C4 on Q54, the C6 implications for the unchanged FRQ, C5/C7/C9 across the full exam and C8 on the changed page. The single R3 coverage row is the actual new solve.

### Q54 and affected decisions

- **C1.** The record, compiled answer, printed alignment row, answer CSV and p. 15 headline all give B. The two paragraphs and all four notes agree with the record. No verification recipe computes a reason for a stated policy from these prose choices. The conceptual classification and empty hook are appropriate.
- **C2.** Slot 54 and the item agree on Unit 4, topic 4.2, LO 4.2.A, EK 4.2.A.4, skill 2.A, no AI support, set 05, message, medium, free order and B. The first policy identifies the safeguard. Recognizing why it reduces risk needs the distinction in the taught EK. The notice supplies the change alone. EKs 4.2.A.1–3 and the boundaries supply the vocabulary needed to dismiss the distractors. There is no dependency on a named-only mechanism, command or unresolved classification. The 103 prompt and option words, contrast with A and shared reading make 70 seconds and moderate difficulty credible for a recognition task.
- **C3.** All four alternatives are full causal statements. The errors are treating a shared property as distinctive, assuming variable output length and confusing storage size with policy suitability. Each maps to a tag and an accurate annotation. The question asks for an explanation of a defined distinction, so `judgment: false` and no runner-up fit even with a tempting A. Visible lengths A–D are 98, 120, 109 and 118 characters. B exceeds D by two characters. No exclusive grammar or length cue emerges. Across the exam only Q18, 20, 25, 29 and 54 have a uniquely longest key, 5/60. Another five keys tie for longest.
- **C4 and C6.** The original fingerprint describes explaining the consequence behind a policy clause. The nearest clean avoidance tuple, Q05, asks for an inference from two groups of displayed values. The action, evidence and direction differ. No Section II prompt or scoring example depends on the changed annotation. The FRQ full solve and rubric comparison carry at the unchanged hash. I read the present prompts, guidelines, examples, row references and notes, and confirmed the two sets of fourteen labels agree. No FRQ answer or score needed revision.

I reviewed the five shared sets both by isolating each question's required evidence and by reading the neighboring choices together. Q16–18 separate an alert, a replay and revision attribution. Q25–27 use independent records, snapshot dates and motive. Q33–36 use outage history, equipment constraints, monitoring and guard placement. Q44–46 distinguish an observation, a travel choice and a separate radio incident. On p. 20, Q53 rests on origin and chronology, Q54 on policy 1 and Q55 on custody and retrieval under policy 2. None supplies a neighbor's answer.

I searched the student text, including figure alternatives and the FRQ, for related claims. Q21 and Q37 concern replacement and remaining exposure. Q57 needs a utility and baseline target. S4 and B(i–iv) concern incident evidence, local logging, protective changes and the purpose of stored verifiers. No item gives Q54's distinguishing explanation, and Q54 supplies none of their required decisions. The revised sentence appears only in the review material. Both normal and cross-bank duplicate and leakage reports were read in full. Across 385 items and 70 written parts they list zero failures, waivers, reported pairs and leak candidates. The cross-bank pass includes 41,440 guide comparisons.

**P31 affected batch cell, LO 4.2.A.** I checked the actual records on all five forms after removing incidental names and numbers. Distances below count unlike fields among task shape, evidence kind and direction for each MCQ against exam 4 Q54.

| Form | Decision and required evidence | Distance |
|---|---|---:|
| 1 | Q10 selects the accepted sign-in from a simulated table and saved settings. | 2 |
| 2 | Q21 chooses a replacement while preserving the display format in the configuration report. It shares an EK but asks for a setting. | 3 |
| 3 | Q54 relates a fixed-width field and an unchanged input to two required properties. | 2 |
| 4 | Q54 explains the retirement in the first policy clause. B(iii) selects two controls from the findings and B(iv) explains the stored comparison and partial disclosure using S4. | — |
| 5 | Q31 chooses a condition sufficient for a collection-wide guarantee. B(iii) predicts the outcome of a repeated two-account test under the revised storage policy. | 3 |

The changed decision duplicates none of these. No FRQ row changed. I checked the five source orders and point splits against their plans. This is the affected-cell check for an exam round, without a batch score.

### C5 · Whole-exam construction

I reconciled the clean format, blueprint, manifest, booklets, answer sheet, both printed key pages, CSVs, package and worksheet. All 60 questions have four choices and one key. All 60 bubble rows occur once. Every printed key, skill, LO, topic and difficulty agrees with the alignment table and the package. Each explanation heading gives the same key. Directions allow 80 minutes, the project uses a 10-minute break and the one written question allows 50 minutes. The worksheet weights the sections 70/30. With exact denominators 60 and 14, 37 and 9 give 62.45238…%, displayed as 62.45%. The endpoints are 0% and 100%. No official cut scores are asserted.

| Check | Current result |
|---|---|
| Units 1–5 and topics | 7 / 10 / 13 / 14 / 16. All 24 topics occur one to five times. |
| Skills | Category totals 19 / 23 / 18. A–D within each are 7/5/3/4, 6/4/7/6 and 5/4/5/4. AI reviews occur at Q1, 16, 30 and 52. |
| Stimuli | 12 logs, 10 configurations or tables, 9 messages or documents, 5 command outputs, 4 figures and 20 stem-only. The five sets have 16 items. |
| Difficulty | 14 easy, 31 medium, 15 hard. First eight easy or medium. Hard counts by quarter are 4 / 4 / 4 / 3. |
| Demand | The blueprint reserves 20 recognition, 20 application and 20 judgment slots. The 21 best-answer flags encode wording constraints. Q53 asks for the best-supported application of chronology. |
| Key grid | `CABDCCCDCBBABDCBBDCCBAADADBABDCBDAADBDBCBDAACDCACADDDBACBACA` |
| Key checks | 15 each. Only Q5–7 and Q51–53 form triples. No forbidden periodic run. Set grids are BBD, ADB, DAAD, ACD and DBA. |
| Timing and load | 6,467 words counting shared evidence once. Stems and options total 4,443 words, averaging 74.05. The three shared prose exhibits use 140, 113 and 124 words. The 280-word overnight table serves four items. |

The estimate of 4,048 seconds leaves 752 seconds for transfers and review within 80 minutes. The dense passage and options on Q51 warrant more reading time than short items such as Q56. As a feasibility check, reading at 160 words per minute would consume about 40.4 minutes, leaving about 39.6 minutes for decisions and marking. Section II could use 10 minutes to orient to the sources, 35 minutes to write and five to review. A short single-command part leaves flexibility for the longer evidence comparisons. These are estimates without student timing data.

The FRQ concerns one field survey laptop. The six numbered sources are a log, three tables, a log and a table. I checked each subpart's letter, verb, skill, LO, fingerprint, cited source set and one-point value against the plan. A combines S1 and S2, B uses S4, C and D use S3 for distinct purposes and E combines S5 and S6. C(ii) is the Write task. The fourteen points split 3/4/2/2/3. Exam 5 uses 4/3/2/3/2 with a different source mapping. The allocations, mix, demand, timing estimates and raw conversion are practice design assumptions under R6, with the varied written splits under R3.

Across all forms the reading counts are 5,956 / 6,064 / 6,123 / 6,467 / 6,637. Exam 4 is 3.48% above the 6,249.4 mean. Its difficulty index is 2.0167 against a batch mean of 2.0. Its key grid differs from exams 1, 2, 3 and 5 in 44, 44, 44 and 51 places. The set positions differ across forms. The 300 records cover all 79 objectives at least twice and 298 distinct EKs.

### C7 · Diversity within the exam

I grouped the records by LO, task shape, evidence kind, direction, scenario, misconception, stem opening and key. The 60 MCQs span 59 LOs, 14 shapes, 11 evidence kinds, four directions and 49 scenario labels. Only 4.4.D repeats. Q14 compares a rapid series by origin and credential type. Q53 separates evidence of unusual access from an impossible cause by date. B(ii) uses a different question about the absence of local records.

I checked the substance behind the 180 distinct misconception strings. For example, matching an adjacent event to the wrong file in Q5, taking the nearest save in Q18 and using a recent file instead of the baseline target in Q57 involve different evidence tests. Q10–12 share skill 3.B, yet require threat and budget fit, constrained coverage and operational priority. Q41–43 move from rejected input through startup risk to authority over a file. The longest run of one task shape is two. Q53 and Q54 both ask for explanations but change the evidence and the decision.

Topic 4.2 has B at Q21, 37 and 54. I examined this small cluster against topic 4.4 and the rest of the form. Across the two topics the keys are B B D B A B D B in question order. Within skill 2.A they are D C B A C B. The three separated Bs do not supply a dependable selection cue. The three consecutive Ds span physical access, an alert threshold and a sign-in chronology. I found no repeatable content shortcut or interchangeable set.

### C8 · Reading and visual coverage

I read all seven current documents in full from their text layers and the changed page image. I checked the four figure descriptions as part of the whole-exam reading. The supplied scope designates one changed image and no removals. I independently recomputed all 68 text digests from the PDFs. Comparison to the R2 page rows yields the same 68 identities, one changed digest and zero removals. I used the supplied visual scope for layout changes because the earlier image directory is outside this review. Equal text hashes alone cannot show that layout stayed the same.

| Document | Pages read | Visual coverage |
|---|---:|---|
| Section I | 1–22 | Prior Astra coverage carries |
| Section II | 1–19 | Prior coverage carries, including response pages 6–19 |
| Answer sheet | 1 | Carried |
| Answer key | 1–2 | Carried |
| Explanations | 1–16 | 15 inspected now, 1–14 and 16 carried |
| Scoring guidelines | 1–7 | Carried |
| Score worksheet | 1 | Carried |

I inspected `build/exam-4/pdf/images/explanations-15.png` at 1241 × 1754, A4 at 150 dpi. The Q54 A note wraps cleanly to two lines with its own letter. Q54, Q55 and Q56 retain their correct B, A and C headings, complete annotations and separate rules. The last line clears the footer. The printed page number is 15. I saw no clipped lines, overlap, broken characters, missing labels or editorial notes.

| Page evidence | SHA-256 |
|---|---|
| R2 text | `4fdcfc556411735dd6651de66f99617a07b742040b0a053dc93e351b7d918129` |
| R3 text | `2fe2989280ad172598dc23e98db7023d0c3cd5120c911a7fbc65baeed3762e58` |
| R3 PNG file | `1537c9aab5f42673966b8e59a9e9b1b363a29a275bbf6fd9da570f8f23679deb` |

### C9 · Checks, provenance and limits

I read both READMEs. I used the supplied clean-run transcripts for commands that refresh source files, run the repository-wide suite, typeset the PDFs or rehearse a release. I ran the targeted checks below in the frozen environment with all output directed into the review staging directory. The transcripts establish those earlier runs. I did not rerun setup, the full suite, the pilot, the rehearsal or the typesetter.

| Evidence | Result |
|---|---|
| build-evidence.json, guard.log, make.log | I verified the listed guard, make and offline log hashes. Locked setup, guard and Ruff passed. Tests recorded 4,745 passed and 27 skipped. The registered gates passed, including the existing five-ledger council check. Guard measures repository content only. |
| pilot.log and fixture.log | The root exam-1 pilot compile and check succeeded, and the A4 render and check each recorded zero failures. Fixture build and check verified 173 ZIP members, 172 manifest entries, 35 exam PDFs, 136 study PDFs, one combined key and zero desktop files. |
| exam.log | Validation, explicit verification, complete conformance, complete keys, compile and check, statistics, refresh and seven README tests passed with no reported diff. The one-form command omitted the batch mean. I checked it across the five forms. These three supplied transcripts have no separate hash binding in build-evidence.json. |
| offline.log and qualified output | Both offline render passes report zero failures. The render record has 42 successful checks. I matched all 77 manifest entries in both trees, including the seven PDFs, 68 PNGs and two JSON files. The seven auxiliary logs and key CSV sit outside that checksum list and also match between trees. Every bundle PDF matches its qualified counterpart. |
| New local checks | Validation, verification (11 computed and 49 conceptual), FRQ check (3 computed and 11 judgment), FRQ gate, framework check, blueprint check, complete five-form conformance and key checks, registry, safety, style, both duplicate passes and A4 render check passed. The three style warnings concern only the fx-verify fixture. An isolated compile and compile check produced the same package, hashes, alignment and key bytes as the supplied build. The separate printer key agrees. |
| Inventory recount | Root count verification passed for five guides, 85 topic items, 24 topic and 100 generated worksheets, 300 exam MCQs, five FRQs, five print manifests and zero release entries. The regenerated exam-4 statistics, including every topic and skill count and all three hashes, match its README and the supplied transcript. |

I checked the six fictional organizations and the names, hosts, files and addresses against the exam's registry. Its address blocks are 10.54.0.0/16, 172.23.0.0/16 and 203.0.113.128/27. The scenarios use inert evidence and defensive tasks. I found no real target, live credential, operational attack instructions or unsafe task. All 60 items declare original work with no calibration anchor. I saw no evidence of reuse within the allowed materials. No comparison to external questions was performed.

I inspected all field names recursively in both student section objects. The package keeps keys, alignment, explanations and scoring in the separate answers object. The printed booklets and sheet passed the independent leak checks. No amendment to a record, booklet, proof or ledger was made.

## Ledger entry

The bare P36 entry below is identical to the staged `round.yaml`. It gives the intended integration path `reviews/exam-4/astra-r3.md` and includes all 68 current page rows. The file's SHA-256 is `f86703288e46c3eae04cff7035202677c5983d5e81106941bc560b1ed237c456`.

I validated the proposed data against the repository ledger schema and checked it with the round embedded in the permitted R2 report. For the report-existence check only, an in-memory copy pointed to the staged report. I reconciled the new solve with the supplied pre-round missing-item list. The full repository council check in the evidence predates this proposal. I did not edit or open a ledger or run a repository-wide check on an installed R3. Other stages and release approval remain separate.

```yaml
stage: astra
reviewer_model: gpt-6.3-astra
date: '2026-12-19'
exam_hash: 0a3409ce0f830b7e5bd752b10efe32582a65c1732dfac333b716180cf8784e6a
scores:
  "1": 100
  "2": 100
  "3": 100
  "4": 100
  "5": 100
  "6": 100
  "7": 100
  "8": 100
  "9": 100
  overall: 100
covered_items:
- id: exam-4-q54
  hash: bc963b7d38c5a7d654fda07b2c91b5eab6d3af07a234bc827b774d1baaad91a8
  full_solve: true
findings:
- id: astra-r2-01
  status: fixed
  item: exam-4-q54
  criterion: "3"
  summary: The note for A now says some inputs share a digest, matching the choice and the printed explanation on page 15.
report: reviews/exam-4/astra-r3.md
pages:
- document: section-i.pdf
  page: 1
  sha256: cd3345a394f2188c9bec28dba4e5e530365b609b01681c9dddf034cb3255ded6
- document: section-i.pdf
  page: 2
  sha256: 6cf97ddcdd43411365e8aae8b1d40164cf5047af0f67da088421da68cea6098e
- document: section-i.pdf
  page: 3
  sha256: 1296a73f6e00fb6c530d55a592b1d89931794302e5cb0c732fd091da472494c2
- document: section-i.pdf
  page: 4
  sha256: 64d28b5cebca8050bc6471fc0d8f34a6fab0eccb9675cf14ac88103503647aac
- document: section-i.pdf
  page: 5
  sha256: a75dabc20e62692ed699bdeab1b6703d80ef8121500226e8f85d344fbcc04a41
- document: section-i.pdf
  page: 6
  sha256: ea1f768709f80dbc9bbae62556cfd6c3b198c5b0213625b1e01a795d60d96640
- document: section-i.pdf
  page: 7
  sha256: 392d6da841c58c81c57d62c0bbeafc1d0503d9355ffca9e18be44b15b41597b3
- document: section-i.pdf
  page: 8
  sha256: f3c8e5ca9a9962a5aa83725f03e7d7027b792545c8dd6b348590ab8977727d50
- document: section-i.pdf
  page: 9
  sha256: d8519695a49b372602ae1986ee3a72c0f4db06966f897ac215b6af2d82a39918
- document: section-i.pdf
  page: 10
  sha256: d736233614b426471f02636263190e20d34d35a4b13b40f736d6f198d40627f9
- document: section-i.pdf
  page: 11
  sha256: 0196f59bd679ff979befdbc17b14948c017800d4cd149e21c567ee96358ab5ee
- document: section-i.pdf
  page: 12
  sha256: 4862e28f2cc17f079339653308953720777d89d8847c6c8eb71fe66a9d4c5f21
- document: section-i.pdf
  page: 13
  sha256: 77a64860c68e4afb9f55db6dd9f0b0e6819a02ed54886b072392a18f920ad5d0
- document: section-i.pdf
  page: 14
  sha256: 816a31a33c5e73f165005a3e59552f748c8cc0e7da070a7c21008955aa304beb
- document: section-i.pdf
  page: 15
  sha256: 093c84598d61e1200e398fa50d750170112e14e65a50e4595f453a975aa8d84f
- document: section-i.pdf
  page: 16
  sha256: 98cf5263a62bf1eae88ed6902f1747b5802b83656a8be9f73a3673737da414a3
- document: section-i.pdf
  page: 17
  sha256: 84fd04e9f8291d5edbb0233221ad2c6e8b0f7694d35026b2ad47baf1914e19f9
- document: section-i.pdf
  page: 18
  sha256: 48646b2fa1b50a2a60b9689c49239ab5c34ec89f7caca2c9c0d5774ec0670f91
- document: section-i.pdf
  page: 19
  sha256: bd8b2d6cdc058e8e780210d15f1cfeb3155ac5ada815998870725ce56b399ded
- document: section-i.pdf
  page: 20
  sha256: 86d2809a6146ef5a6d75a8081224755d78b97a116670cd9e2281c610be33c35b
- document: section-i.pdf
  page: 21
  sha256: e56c85a58e563c88ab4c01fc1e33f0e90a1b02f0b1c9f91178ddd9c7d8d0952f
- document: section-i.pdf
  page: 22
  sha256: d564851b186850d71a1d824bf6adaf1ad33b6373ec1946209aeea1b956429fdb
- document: section-ii.pdf
  page: 1
  sha256: 45f771af7a79ff46636b14c726533ae20e36b4eac83083097373ec84b5747cd3
- document: section-ii.pdf
  page: 2
  sha256: 1b6cc3decaea88553921b969b39998a02f9063b761d970625c45440102eae9da
- document: section-ii.pdf
  page: 3
  sha256: 4ccce7f43e6777478ea2889be4f127b20a65444a4044885702b9c547648c800c
- document: section-ii.pdf
  page: 4
  sha256: ec7fd472a412ad9e7c2460f2290071012d3f4cf1e2fc6bb539ffc1e34217c7f3
- document: section-ii.pdf
  page: 5
  sha256: 4c7f71a02e731753f1c9cb49b20fa5acfc6c523ca36fe4600ce3851e5f956cf6
- document: section-ii.pdf
  page: 6
  sha256: 7cdf9d75f67e1d6799bda57d082d7f622557c8ada53122abb71fdc8ccca9d893
- document: section-ii.pdf
  page: 7
  sha256: 746725078669caebb29773bf7a103e870c18f83da5efd90c7f7d8458369dd581
- document: section-ii.pdf
  page: 8
  sha256: 2b01b352588d5a6c8dd03538ea1f848849739c0f415db3e5074bd2fc810b0d98
- document: section-ii.pdf
  page: 9
  sha256: 0fcf579077ed45aadc0c7a591da5dfd370d713fb0611d2facfce995077ad422c
- document: section-ii.pdf
  page: 10
  sha256: e740e2d64f7a15da3d39ae8bd2209dc7d378168fed595bf9ba873f688f995b20
- document: section-ii.pdf
  page: 11
  sha256: c6592ba6d3dfd015bdac4720816bc292d9f6c40044b998495b91badff5e274fc
- document: section-ii.pdf
  page: 12
  sha256: c0a2965825361af28598e984c6b95dcb20f86c4f0a90d60ae1555c94d70a1651
- document: section-ii.pdf
  page: 13
  sha256: 3db937fec458ce3e4977915659612e437cc1a40ebf39d7ca874089cd07751294
- document: section-ii.pdf
  page: 14
  sha256: 43bf10dea92753bda3771df00c12d7869bb83b17ca139c92f30a3908b33e4b87
- document: section-ii.pdf
  page: 15
  sha256: 69cb7d541af91e2190e5a4e8b55fcc639cd02ada957b1c19ace11b915d63e55c
- document: section-ii.pdf
  page: 16
  sha256: bd4b919b151f9199d19cb5834c8fdae69024dd8297265ffc6c53310f4a5853fe
- document: section-ii.pdf
  page: 17
  sha256: 58c214ae6cd3c70c74442b79da477842ed6c3079e945d9f245993bad595e1a9d
- document: section-ii.pdf
  page: 18
  sha256: 49421242e149ca5e0e5200762ad499359d052ea609c22314ba32dc9d18298f9e
- document: section-ii.pdf
  page: 19
  sha256: 4ad5ec24bc749345227f6cbb4f03cb5dfde100d43b99c79881b3930c3012c312
- document: answer-sheet.pdf
  page: 1
  sha256: 833a29b24490402228898fe736074e07088a18207ba4db8eb2c90090ce697477
- document: answer-key.pdf
  page: 1
  sha256: ec3e1128f7f97fdeccb39c6b1096d449b429fb760b606582153290ede012656a
- document: answer-key.pdf
  page: 2
  sha256: 9f45e80adc45c4d39626fb495f3fe21d74073a2d99a06564f275db10c46ffb05
- document: explanations.pdf
  page: 1
  sha256: 45494d6b1f68e4b228100438e4d7ea90ce07ebf9846ec7a9a1f94bbc7b901ff2
- document: explanations.pdf
  page: 2
  sha256: 4e95a21b8e8418a314a79f467e00a34343ca12fdaa90151946a8671478b9bf26
- document: explanations.pdf
  page: 3
  sha256: 4ed1e2b31b175b141ea9bf48578d925211f544def25724a5d37b1abefc3062db
- document: explanations.pdf
  page: 4
  sha256: 66b96879d9e33b48541590c5edad5022965c70c40afb795d251d6fa9cec35586
- document: explanations.pdf
  page: 5
  sha256: eac4ca54f7a97c97ed200a3699169503b0ddaa2b4bdb3c6a6f3a4d911afb2142
- document: explanations.pdf
  page: 6
  sha256: 976fb1e0853f961f67b8bd9f3fe24a376b78e259324d327ba2cc826bfa4a04da
- document: explanations.pdf
  page: 7
  sha256: 22b718baa9b702ee2a4a369c1967c4de47d75a840ff80ab7ab7b70d89e3885bd
- document: explanations.pdf
  page: 8
  sha256: 4a09e5bc58fff199e2b1c4efa1e6efd351c853fa70efcd937b20c3e1f53b9d5a
- document: explanations.pdf
  page: 9
  sha256: cfb3c311a2ac13d2937056a4069a5306dd013f6a74dcb42c494cfe9675c6bfa2
- document: explanations.pdf
  page: 10
  sha256: 2b6c3abc675c80671945dc1762d617ac2eb659459a12639ebd3c954b074bcd20
- document: explanations.pdf
  page: 11
  sha256: 45a58e506a9ec16d0c869c5027ea3e7735604fd77c0c9ba374088a2ad8406507
- document: explanations.pdf
  page: 12
  sha256: a3f20b32b467c6ed4f839e395cea0701a836bd72d46d217632c7cff90f8ba9c5
- document: explanations.pdf
  page: 13
  sha256: 6fa174041bdce6ce25ee9e75e1e776a64eaff05237774a89bccd0a0988d38b77
- document: explanations.pdf
  page: 14
  sha256: 96d57859f5fd08f4ee6640a4d5aa33f31b69d0e37f052045518711e447575eeb
- document: explanations.pdf
  page: 15
  sha256: 2fe2989280ad172598dc23e98db7023d0c3cd5120c911a7fbc65baeed3762e58
- document: explanations.pdf
  page: 16
  sha256: ad322397fbef72d5985d7bd23718baee19e43e9efd15f6db16c73b1eaa7a10ea
- document: scoring-guidelines.pdf
  page: 1
  sha256: 6849f80612be441e730e75edd806d9b0dca31d6597d21832567d4b1ae4f67ecd
- document: scoring-guidelines.pdf
  page: 2
  sha256: 51af39b52e7077c5e8ee48bb2ea209d0bd2b46044599b7e20a4f049d49be99f0
- document: scoring-guidelines.pdf
  page: 3
  sha256: a197603d7def9463d77652415922a2c5bb46ae1268699e4e900c2c2963d2d8c3
- document: scoring-guidelines.pdf
  page: 4
  sha256: 6c83597deb151a4da5ddf875b4d96032a2f2f9c5a76b474ff93aff346e7d740f
- document: scoring-guidelines.pdf
  page: 5
  sha256: 32530deca359e32ad08bb621960fc72683ef93bdd77eab927177ae5a25164a1e
- document: scoring-guidelines.pdf
  page: 6
  sha256: fe91bf0c23e389a031d2cffed22a04ace15e8e6576b8f142e2bb36d4a8dffe30
- document: scoring-guidelines.pdf
  page: 7
  sha256: aef318743bcff785210626866b549c9d0e3d111524da655dcb28564325e1b0a3
- document: score-worksheet.pdf
  page: 1
  sha256: fd5be93e100aec7afd8a8c4408f5c0db3057b66a8ade03d9ea419e4ae32e50d5
```
