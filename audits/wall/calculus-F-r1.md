# Wall gate BCD0.2 (#353): Calculus specs, certifier F, round 1

- **Commit reviewed:** `b7f16348bc0d43457b572f68f1919f34af2bfa71` on `main` (the merge of PR #417). Files were read with `git show b7f16348:<path>`; the copies I measured hash to the blob ids below.
- **Room:** ROOM-DIRTY-AUDIT, read-only. No product file was changed. This report is the only file written.
- **Independence:** I read no other certifier's branch or report for this gate.
- **Verdict:** `specs/calculus/bc-draft.md` is RETURNED FOR SANITIZATION (two blocking findings, F1 and F2, both about provenance and edition handling; none about imported wording). `specs/calculus/bc-tech.md` is CERTIFIED with non-blocking notes.

## Files under certification

The result applies to these blobs only. Any change to a file reopens the gate for that file.

| File | Git blob at `b7f16348` | Lines | Result |
|---|---|---:|---|
| `specs/calculus/bc-draft.md` | `e120c2b5470675ebd4454f6cbedbb1e1ff866289` | 148 | RETURNED FOR SANITIZATION |
| `specs/calculus/bc-tech.md` | `d7976c7c298ce642587b221613d846a6dde0f329` | 87 | CERTIFIED |

The merge adds these two files and nothing else (`git diff --stat b7f16348^1 b7f16348`: 2 files, 235 insertions).

## References read

All were fetched on 2026-12-21 into a scratch folder outside the repository. Nothing from them is stored in the repository.

| Key | Reference | Identity on the day |
|---|---|---|
| CED | AP Calculus AB and BC Course and Exam Description, the PDF at the URL the specs cite | 230 pages. Cover label "Effective Fall 2020". Copyright line on printed p. ii is dated 2026. PDF metadata: created 2026-06-02, modified 2026-06-23. SHA-256 begins `fd571cdc252c24d3`. |
| NOTICE | The two-page clarifications PDF linked from the "Clarifications and Exam Updates for 2026-27" box on the exam and course pages | Its title says effective Fall 2026. PDF created 2026-05-22. SHA-256 begins `915d8bdfd3234810`. |
| EXAM-AB, EXAM-BC | AP Central exam pages for Calculus AB and BC | Live pages carrying the 2026-27 box and the May 2027 format. |
| COURSE-AB, COURSE-BC | AP Central course pages for Calculus AB and BC | Live pages with unit weights and practice ranges. |
| POLICY | AP Exams Calculator Policy page | Live page with the 2026-27 calculator list. |

CED page numbers below are printed page numbers. In this PDF the PDF page is the printed page plus 5.

## Method

1. **Facts.** I checked 32 facts from the two files against the references, covering timings, counts, weights, unit codes, BC-only topics, calculator rules and FRQ structure. Each row names our line and the reference location.
2. **Citations.** I opened every page that the provenance sections cite and checked that it holds what the spec attributes to it.
3. **Longest shared runs.** Both sides were lower-cased and split into word and number tokens (a range such as 10–15 gives two tokens; Markdown punctuation is dropped). For each spec file I found every contiguous token run of 4 or more that also occurs in a reference, across the whole of each reference, including the CED's sample-question pages.
4. **Sentence tracking.** Each spec sentence, table cell and list item was compared with every reference sentence. The measure is the share of our content words (stop words removed) that appear in the same order in the reference sentence. I then read by hand every pair at 0.45 or above, and every passage where consecutive spec sentences follow consecutive reference sentences.
5. **Assets and prohibited files.** I listed the files the merge adds and searched both files for images, embedded HTML, code blocks, data URIs and extracted text.

### Limits

- The CED text came from `pdftotext -layout`. Multi-column pages interleave, so runs inside the CED's tables may be under-counted. The course pages repeat the unit and practice tables as plain text and were measured as well.
- I read only the references named above. I did not read any earlier printing of the CED, so statements about what an earlier printing contains rest on NOTICE alone.
- The live pages can change. The facts below are as fetched on 2026-12-21.
- I ran no test suite. Checks run are listed at the end.

## Fact sample

"Draft" is `specs/calculus/bc-draft.md` and "Tech" is `specs/calculus/bc-tech.md`.

| # | Fact in our file | Our location | Reference location | Result |
|---:|---|---|---|---|
| 1 | Section I Part A: 29 items, 62 min, no calculator | Draft 15; Tech 11–12 | EXAM-AB and EXAM-BC, Exam Format, Section I; CED p. 198 | PASS |
| 2 | Section I Part B: 13 items, 38 min, graphing calculator required | Draft 16; Tech 10–11 | Same | PASS |
| 3 | Section II Part A: 2 questions, 30 min, graphing calculator required | Draft 17; Tech 11 | EXAM-AB and EXAM-BC, Section II; CED p. 198 | PASS |
| 4 | Section II Part B: 4 questions, 60 min, no calculator | Draft 18; Tech 12–13 | Same | PASS |
| 5 | Whole exam: 42 MCQ and 6 FRQ in 190 min | Draft 19 | EXAM pages (1 h 40 min plus 1 h 30 min); CED p. 198 (3 h 10 min) | PASS |
| 6 | Section I and Section II each carry 50% | Draft 21 | EXAM-AB and EXAM-BC | PASS |
| 7 | Section I parts carry 35% and 15% | Draft 15–16 | CED p. 198 only. Not on the exam pages, course pages or NOTICE. | Value PASS; source not identified, see F1 |
| 8 | Section II parts carry 16.7% and 33.3% | Draft 17–18, 22 | CED p. 198 only | Value PASS; see F1 |
| 9 | Hybrid digital: MCQ and FRQ viewing in the app, FRQ answers handwritten on paper | Draft 9–11 | EXAM-AB and EXAM-BC, Exam Overview | PASS |
| 10 | Function types and representation types that questions may use | Draft 22–24 | EXAM pages, Section I; CED p. 200 | PASS |
| 11 | FRQs: balanced procedural and conceptual mix; at least two with a real-world setting | Draft 24–26 | EXAM pages, Section II; CED p. 201 | PASS |
| 12 | Three of the six FRQs are common to AB and BC and within AB scope, at CED p. 201 | Draft 26–27 | CED p. 201 (PDF p. 206) | Value and page PASS; evidence status wrong, see F2 |
| 13 | AB MCQ unit weights, Units 1–8 (eight ranges) | Draft 38–45 | CED p. 199; COURSE-AB | PASS, all eight |
| 14 | BC MCQ unit weights, Units 1–10 (ten ranges) | Draft 38–47 | CED p. 199; COURSE-BC | PASS, all ten |
| 15 | Big-idea codes CHA, LIM, FUN | Draft 52–53 | CED p. 13 | PASS |
| 16 | Four practices, numbered 1–4 | Draft 57–60 | CED p. 12 | PASS |
| 17 | Skill ids 1.A–1.F, 2.A–2.E, 3.A–3.G, 4.A–4.E; 1.A, 1.B and 3.A not assessed | Draft 70–78 | CED p. 12 | PASS |
| 18 | Identifier levels: family, enduring understanding, topic, learning objective, essential knowledge | Draft 62–65 | CED pp. 59–60 (one topic page shows all four code forms) | PASS |
| 19 | CHA-3, CHA-5 and FUN-3 are used in shared units and in Unit 9 | Draft 83–85 | CED pp. 80–87 and 164–169 (CHA-3); 144–158 and 173–174 (CHA-5); 52–75 and 172 (FUN-3) | PASS |
| 20 | MCQ practice ranges 50–70%, 15–30%, 10–20%; Practice 4 not in MCQ | Draft 89–90 | CED p. 200; COURSE-AB and COURSE-BC | PASS |
| 21 | FRQ practice ranges 35–60%, 10–20%, 35–60%, 10–25% | Draft 90–91 | CED p. 201; COURSE pages | PASS |
| 22 | BC-only topics inside shared units: 6.11–6.13, 7.5, 7.9, 8.13 | Draft 101–104 | CED pp. 123–125, 136, 140, 159 | PASS. A search of every BC-only marker in Units 1–8 finds no other topic. |
| 23 | Units 9 and 10 are BC only | Draft 46–47, 85–86 | CED pp. 199, 161 | PASS |
| 24 | Unit 9 and Unit 10 scope summaries | Draft 97–101 | CED pp. 166–174 (topics 9.1–9.9), 181–195 (10.1–10.15) | PASS as far as stated; incomplete, see F9 |
| 25 | Exam date May 10, 2027 | Draft 112–113 | EXAM-AB and EXAM-BC, Exam Date | PASS |
| 26 | No break length, skip rule, within-part navigation, cross-part revisit or calculator-restoration rule is stated | Draft 120–123 | Searched EXAM, COURSE, NOTICE and the CED exam section: none found | PASS |
| 27 | Accessible-technology paragraph at printed p. 198, PDF p. 203 | Draft 124; Tech 67–69 | CED p. 198 | Location PASS; edition attribution in Draft, see F3 |
| 28 | Built-in digital calculator only in the calculator-required parts | Tech 13–14 | POLICY, note on Calculus AB, BC and Precalculus | PASS |
| 29 | Approved handheld also permitted; up to two; no sharing; a student may sit without one | Tech 14–17 | POLICY, opening notes | PASS |
| 30 | Four expected calculator capabilities | Tech 22–25, 28–29 | CED p. 8 | PASS |
| 31 | A written response that relies on a calculator result needs the setup and the result | Tech 34–37 | CED p. 8 | PASS |
| 32 | A table of values is not one of the listed minimum capabilities | Tech 29–32 | CED p. 8 (the table appears among example uses, not in the capability list) | PASS |

Totals: 32 facts checked. No value is wrong. Three rows carry a provenance or status defect (rows 7, 8 and 12) and one a wrong edition attribution (row 27).

### Page citations in the provenance record

Draft 138–139 cites CED pp. 12, 59–64, 123–125, 136, 140, 159 and 201. Each is a printed page and each holds what the spec uses it for: the skills table (12), topic pages showing the identifier levels (59–64), topics 6.11–6.13 (123–125), topic 7.5 (136), topic 7.9 (140), topic 8.13 (159), and the FRQ paragraph and FRQ practice ranges (201). Draft 124 cites p. 198 with its PDF page, correctly.

Not in the list: p. 198 as the source of the part weights (F1), p. 199 (unit weights) and p. 200 (MCQ practice ranges). The last two are also on the cited course pages, so those rules have a dated source in the record.

## Overlap measurements

### Longest shared token runs

| File | Reference | Runs of 4+ tokens | Longest | What the longest runs are |
|---|---|---:|---:|---|
| Draft | CED | 36 | 12 | The document's title with its edition label, in our citation (Draft 137–138) |
| Draft | EXAM-AB, EXAM-BC | 10 each | 9 | The CED's title (Draft 147); the name of the 2026-27 box, 7 tokens (Draft 133–134) |
| Draft | COURSE-AB, COURSE-BC | 12, 14 | 9 | Same titles; unit-table rows |
| Draft | POLICY | 5 | 12 | The CED's title with edition label, which the policy page also cites |
| Draft | NOTICE | 5 | 9 | The CED's title |
| Tech | CED | 11 | 12 | Title with edition label (Tech 79–80) |
| Tech | EXAM-AB, EXAM-BC | 9 each | 9 | Title; `Part A 2 questions 30 minutes` and `Part B 4 questions 60 minutes`, 6 tokens each (Tech 11–12) |
| Tech | COURSE-AB, COURSE-BC | 3, 4 | 9 | Title |
| Tech | POLICY | 6 | 12 | Title with edition label; the policy page's own name |
| Tech | NOTICE | 4 | 9 | Title |

Every run of 6 or more tokens, classified:

| Tokens | Our location | Our text | Class | Finding |
|---:|---|---|---|---|
| 12 | Draft 137–138; Tech 79–80 | the CED's title followed by "effective Fall 2020" | Citation of a document by its title | None |
| 9 | Draft 147; Tech 87 | the CED's title as link text | Citation | None |
| 8 | Tech 67–68 | "for students who are blind or visually impaired" | Running prose | F6 |
| 8 | Draft 38, 45 | unit number, a three-word unit name and four numerals | Table row: identifier, name, numbers | F8 for the names |
| 7 | Draft 44 | unit number, a two-word unit name and four numerals | Table row | F8 |
| 7 | Draft 133–134 | the name of the 2026-27 box, in quotation marks | Citation of a notice by its heading | None |
| 6 | Tech 11, 12 | part label, a count and a duration | Labels and numbers | None |

**Longest run in running prose, outside titles, table rows and numbers:** 8 tokens in Tech (67–68); 5 tokens in Draft ("Practice 4 is not assessed", line 90; "not assessed on the exam", line 75). All other prose runs are 4 tokens: lists of function types (Draft 23), "definition, theorem, or test" (Draft 76), "with or without technology" (Draft 72), "blind or visually impaired" (Draft 124), "calculator features or programs" (Tech 36), "evaluate a definite integral" (Tech 25), "the calculator-required parts" (Tech 13–14).

No run of any length matches the CED's sample questions, scoring notes or instructional notes. The only hits on those pages are fragments of the exam's name.

### Sentence tracking

Highest ordered shares among prose sentences (titles, links and bare table labels excluded):

| Share | Our location | Reference | Reading |
|---:|---|---|---|
| 0.56 | Draft 97–98 (Unit 9 summary) | CED course-at-a-glance page | The match is against a page of topic titles, not a sentence. Shared words are topic nouns. No finding. |
| 0.54 | Draft 22–24 | EXAM pages, Section I bullets | Two category lists kept in source order. F7. |
| 0.50 | Tech 36–37 | CED p. 8 | F5. |
| 0.35 | Tech 67–69; Draft 124 (0.36) | CED p. 198 | One sentence condensing two; F6 for the shared run. |
| 0.33 | Draft 24–26 | EXAM pages, Section II bullets | Same passage as F7. |
| below 0.25 | Tech 34–36 | CED p. 8 | F5 (order only). |

The two interpretation tables (Draft 57–60 and 70–78) score at most 0.44 against the CED's practice and skill statements on p. 12. Each of our rows merges two to five source skills into one short line in different words. I read all thirteen rows against p. 12 and find no row that follows a source sentence.

No spec sentence is a copy of a reference sentence. No passage follows the source sentence by sentence beyond the short passages in F5 and F7.

### Assets, extracted text and prohibited files

- The merge adds two Markdown files and no other file. The tree at `b7f16348` holds no PDF and no other file under `specs/calculus/`.
- Neither file contains an image, an image link, embedded HTML, a code block, a data URI or a table copied as extracted text. Non-ASCII characters are en dashes, em dashes and one pair of curly quotes.
- Neither file contains a question, a worked example, a scoring sample or a calculator screen description.
- The links in the two provenance sections point to public College Board pages. They are citations; no reference content is placed in the tree.
- Tech does not name the commercial calculator product or the testing app. Draft names the publisher and its site only in citations.

## Findings

Blocking means the file fails one of the four acceptance checks in the brief. Line numbers are those of the blobs above.

### F1 (blocking): `specs/calculus/bc-draft.md` lines 15–18, 22, 110–112, 132–141

**The per-part score shares have no identified source in the provenance record.** Check 2.

- The four values (35%, 15%, 16.7%, 33.3%) are stated as verified facts (lines 110–112) that "come from the source record below".
- The record attributes the May 2027 format to the live exam pages (lines 132–134). Those pages give 50% per section and no per-part share. The course pages and NOTICE give none either.
- The only reference that carries the four values is the exam overview table on CED p. 198. The record's page list (lines 138–139) does not include p. 198 for this purpose; the page is cited only in the accommodations row (line 124).
- The record labels the CED "effective Fall 2020" and treats it as separate from the 2026-27 update (lines 26–29, 139–140). The PDF at the cited URL is the revised file: it is dated 2026 (printed p. ii; PDF metadata), and its p. 198 carries the May 2027 counts and timings. NOTICE p. 2 lists the count and timing changes made to that table and says nothing about weights. A reader who follows the record cannot tell which printing the 35% and 15% come from, or whether an earlier printing under the same cover label gives different values.
- The values themselves match the live CED (fact rows 7 and 8).

### F2 (blocking): `specs/calculus/bc-draft.md` lines 26–29, 139–140

**The common-FRQ count is resolved against an edition conflict that the references do not show, and a sourced fact is labelled unverified.** Check 3.

- The spec says the count comes from "the Fall 2020 CED" and that it is unverified for May 2027 because the exam pages do not repeat it.
- The statement is on p. 201 of the same CED file whose p. 198 states the May 2027 format (42 MCQ, the new part counts and timings). The exam pages introduce that file as updated for 2026-27 and link to it as the description of the exam. NOTICE lists the exam-information changes and does not list any change to the common-question statement.
- So the split described in lines 26–29 and 139–140 (an older CED on one side, the 2027 pages on the other) is not what the references show. The conflict that does exist between printings (the multiple-choice counts and timings, NOTICE p. 2) is mentioned only in passing on lines 134–135.
- Effect on later work: the AB/BC common-question structure is an FRQ-structure fact that drafting of a BC form depends on. The file tells drafters to treat it as unverified.

### F3 (non-blocking): `specs/calculus/bc-draft.md` line 124

The accommodations row attributes the accessible-technology paragraph to "the Fall 2020 CED". NOTICE p. 2 (Exam Overview, General) records that this paragraph was added by the Fall 2026 clarifications. The page reference is right and the row's conclusion (a local decision is needed) does not depend on the edition. The same row says the 2026-27 notice gives no detailed accommodation behaviour, which is true, but the notice is the document that records the paragraph's addition.

### F4 (non-blocking): `specs/calculus/bc-draft.md` lines 137–138, 147; `specs/calculus/bc-tech.md` lines 79–82, 87

Both records identify the CED by its cover label and the consultation date only. The cover label is the document's official name (POLICY cites it the same way), so the citation is not wrong. It does not record which revision was read: the copyright year (2026), the PDF dates, or that the file already includes the Fall 2026 clarifications. In Tech, lines 80–82 rely on the notice's statement that course content is unchanged; NOTICE p. 1 also lists the technology section, which Tech 19–37 draws on, among the sections revised. Every Tech value can be found where its record points, so this does not block Tech. In Draft this weakness is the root of F1 and F2.

### F5 (non-blocking): `specs/calculus/bc-tech.md` lines 34–37

The two sentences cover the same two points, in the same order, as two consecutive sentences on CED p. 8 (what a free response must show when a calculator capability produced the result; what other calculator features do not excuse). Measurements: longest shared run 4 tokens ("calculator features or programs"); ordered content-word share below 0.25 for the first sentence and 0.50 for the second. The wording is ours and the passage is two sentences long. It states one rule that has few plain forms. I do not class it as a near-paraphrase that fails check 1, and I record it for the judge.

### F6 (non-blocking): `specs/calculus/bc-tech.md` lines 67–68

An 8-token run, "for students who are blind or visually impaired", is shared with CED p. 198 and NOTICE p. 2. It is the longest prose run in either file. It is a conventional phrase naming a group of people, inside a sentence that condenses two source sentences into one and leaves out part of each (ordered share 0.35). Draft 124 states the same fact with a 4-token run.

### F7 (non-blocking): `specs/calculus/bc-draft.md` lines 22–26

These two sentences restate four consecutive bullets of the exam pages' format list in the same order, and both category lists keep the source's item order. Longest shared run 4 tokens (four function-type names); ordered shares 0.54 and 0.33. The shared material is two closed lists of category names and two counts. Recorded as measured; not a failure of check 1.

### F8 (non-blocking): `specs/calculus/bc-draft.md` lines 34, 38, 44, 45, 47, 57–60

Line 34 calls the unit names "concise scope labels". Four of the ten (Units 1, 7, 8 and 10) are word for word the titles the CED and the course pages give those units (2 to 4 words each), and two more (Units 3 and 9) are light rearrangements. The four practice names on lines 57–60 are the CED's names for the practices. These are names of mathematical topics and identifiers of framework parts, a class the sanitizer clause allows. The note is that line 34's description of them is only partly accurate.

### F9 (non-blocking): `specs/calculus/bc-draft.md` lines 97–98

The Unit 9 summary lists derivatives and motion for parametric curves, vector-valued operations and motion, polar derivatives and polar area. The CED's Unit 9 also has a topic on the arc length of parametrically defined curves (topic 9.3, p. 168) and one on integrating vector-valued functions (topic 9.5, p. 170). Line 104 mentions arc length only for topic 8.13. The summary does not claim to be exhaustive, and no stated fact is wrong, so this does not fail check 4. A drafter using the summary as the Unit 9 boundary would not see those two topics.

### Observation, no id

Draft lines 3–4 and Tech line 4 say the file is not independently certified. That text is part of the reviewed blobs. Editing it later changes the blob and reopens the gate for the file.

## Result by acceptance check

| Check | `bc-draft.md` | `bc-tech.md` |
|---|---|---|
| 1. No imported wording, assets, images, extracted text or prohibited files | Pass. Longest prose run 5 tokens. Notes F7, F8. | Pass. Longest prose run 8 tokens. Notes F5, F6. |
| 2. Every numerical rule has a dated source edition in the provenance record | **Fail: F1.** Counts, timings, section shares, unit weights and practice ranges are sourced and dated. The four part shares are not. | Pass. Counts and timings (exam pages), the two-calculator limit (policy page) and the four capabilities (CED) are each found where the record points. Note F4. |
| 3. Verified facts separated from practice assumptions; conflicting editions resolved explicitly | **Fail: F2.** The separation table (lines 116–128) is otherwise sound: all five flow rows are confirmed as unstated in the references. Note F3. | Pass. Lines 28–32, 41–46 and 57–63 mark the table capability, the offline tool and the engineering choices as practice decisions. |
| 4. No unresolved format conflict that would mislead drafting or engineering | No wrong value in 27 sampled facts. F2 leaves one FRQ-structure fact marked unverified. Note F9. | Pass. 10 sampled facts (rows 1–4 and 27–32), all correct, and consistent with Draft. |

## Per-file result

| File | Blob | Result | Blocking | Non-blocking |
|---|---|---|---|---|
| `specs/calculus/bc-draft.md` | `e120c2b5470675ebd4454f6cbedbb1e1ff866289` | **RETURNED FOR SANITIZATION** | F1, F2 | F3, F4, F7, F8, F9 |
| `specs/calculus/bc-tech.md` | `d7976c7c298ce642587b221613d846a6dde0f329` | **CERTIFIED** | none | F4, F5, F6 |

## Checks run

- `git diff --check`: clean.
- `uv run apcy guard`: "Clean-room guard passed".
- The full test suite was not run.
