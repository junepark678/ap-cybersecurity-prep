# Astra · rc-2 question re-audit · #103

**All nine filed items resolved.** No blocking or should-review finding. Two notes document residual similarities. No pattern or near-copy survived or appeared in the changed material.

| Audit record | Value |
|---|---|
| Room and branch | ROOM-DIRTY-AUDIT · `audit/rc2-103-astra` |
| Base on main | `7d99232099c106c4e770f6740fe7d392dbb2a47d` |
| Candidate HEAD before comparison | `dc11b1d7f864992517eec2e13e2a1ed9ee76d5c7` |
| HEAD after comparison, before report commit | `dc11b1d7f864992517eec2e13e2a1ed9ee76d5c7` |
| Scope | `git diff 7d99232 dc11b1d7 -- exams study/drills tools/apcy/drills docs/study` · 59 files |
| Prior record | `audits/questions/astra-rc1.md`, including its embedded item tables, and the checklists in #318–#321 |
| Item evidence | [astra-rc2-items.csv](astra-rc2-items.csv) · 256 changed records plus one source for context |

I ran `uv run apcy compile exams/exam-N -o build/exam-N` serially and read `exam_hash` from each `build/exam-N/hashes.json`. All five match the supplied candidate hashes.

| Exam | SHA-256 | Relative to rc-1 |
|---|---|---|
| 1 | `7d3b6ad14cf35c499437f7ed257237d6853c5c71550a30a268ee2eddbe16194c` | unchanged |
| 2 | `7a8652e3a47de270aa307ef5c37484657221608a725375422848aed698353732` | changed |
| 3 | `2652418e05098a1ae0589e3b49bfdb02387a3fcca9cc84f33f91fa778980acff` | unchanged |
| 4 | `1f57bd8fce6127d9e5de47a42ba27c1c85c1068b5984568c308a523efcbcec80` | changed |
| 5 | `e683eb07d2098a3f76c09fdbafbe8b0c5de8297910b533cc6a9efb7754045e0f` | changed |

## References and method

I used the local `ap-cybersecurity-course-and-exam-description.pdf` (SHA-256 `169ac424ba436754de71c2ba2e09541eb43bfaf170435f39f4cec55c67c597da`), `ceb.txt` and the index in `discovery-ced.md` §§5 and 7. References below use printed pages. Add seven for one-based PDF pages. I checked all 22 MCQs on pp. 149–158, the FRQ and sources on pp. 158–166, the key on p. 167, prompts and models on pp. 169–170 and scoring on pp. 171–184. Poppler layout extraction of PDF pp. 156–191 matched the supplied text slice byte for byte. I supplemented it with in-memory 190 dpi Tesseract readings of the 35 nonblank pages, including the list missing from extracted Q22. OCR can miss symbols and line breaks.

I compared the evidence available to a student, the answer required, distractor roles and scoring dependencies, including rejected answers. I checked whether a change merely substituted labels, constants or answer polarity, supplied the former answer in the prompt, or retained the same task with its exhibit. R3, R5, Constraint 7 and accepted rc-1 decisions stand. This is a similarity assessment. Legal judgments remain with the owner.

**Axes in order** are S for scenario, E for stimulus form and content, D for decision, and O for options or scoring criteria. N means none or absent. T means theme only, including routine technical forms. P means a recognizable pattern in task, evidence, linked steps or choice design. C means near-copy with little beyond surface substitutions. The highest axis controls. P and C block. Source rows assess S and E alone. Criterion rows consider their sources, with the source text counted separately for lexical measurements.

| Records | Rows | None | Theme only | Pattern | Near-copy |
|---|---:|---:|---:|---:|---:|
| Exam 2 MCQs | 4 | 0 | 4 | 0 | 0 |
| FRQ sources including Exam 5 S1 for context | 4 | 0 | 4 | 0 | 0 |
| FRQ criteria | 7 | 0 | 7 | 0 | 0 |
| Topic drills | 2 | 1 | 1 | 0 | 0 |
| rule-swap | 120 | 0 | 120 | 0 | 0 |
| request-class | 120 | 0 | 120 | 0 | 0 |
| All records | 257 | 1 | 256 | 0 | 0 |

## Filed items

Each row covers one issue checklist item. The CSV separates the individual criteria, sources and 240 generated instances. The first four rows are under `exams/exam-2/items/`. All lines refer to the candidate.

| Issue · rc-1 | Location | Reference | S E D O | Verdict | Measurement and reason |
|---|---|---|---|---|---|
| #318 · B1 | `q59.yaml:15`, L23, 28 | Q2 p. 150, FRQ C pp. 165, 175–177 | T T T T | Resolved | The listing is still present. A completed symbolic edit intervenes before the student audits what remains. Four prose findings pair a claimed state with a remedy. Zero command choices. The initial state alone gives the wrong basis for judging them. |
| #318 · B2 | `q02.yaml:13`, L34, 39 | Q14 p. 155, Q7 p. 152, Q10 p. 154 | T T T T | Resolved | A changed mapping survives in two of four events. The form submission now determines the exposure route. Zero of four Q14 attack labels remain. Two broad password mechanisms also occur in Q7, with different evidence and key. |
| #318 · R2 | `q34.yaml:14`, L26 | Q16 p. 156, Q1 p. 149 | T N T T | Resolved | One asset group replaces four cases. Two unsupervised days and $72 total replacement cost drive two thresholds. Four rating triples test the component judgments and their combination. |
| #318 · N2/V6 | `q11.yaml:46–47` | Q22 p. 158 | T N T N | Resolved | The replacement sentence tracks packets through the specified equipment. Its longest match is under three tokens. The full item peaks at four in a device name. |
| #319 · B4 | `exams/exam-4/frq.yaml:837`, L885, 941 | FRQ D pp. 166, 170, 178–180 | T T T T | Resolved | Three individually scored decisions. No answer depends on an earlier proposed change. The former six-token example is gone. See the scoring comparison and note Q02. |
| #320 · B5 | `exams/exam-5/frq.yaml:228`, L294, 356, 424 | FRQ E pp. 166, 170, 181–184 | T T T T | Resolved | Four points now separate two accounts, combine diagnosis with a field boundary, compare two alert locations and test a claim about existing rights. No later point needs a prior answer. |
| #321 · B6 | `tools/apcy/drills/network.py:14`, L85, 125 and `docs/study/drills.md:28` | Q4 p. 151 | N T T N | Resolved | 120 specified moves and 120 paired traces. No exchange menus. In 36 cases the action stays the same. |
| #321 · B7 | `tools/apcy/drills/records.py:101`, L130, 210 and `docs/study/drills.md:30` | Q11 p. 154, Q18 p. 157, FRQ E(ii) p. 182 | N T T N for 72, N T N N for 48 | Resolved | 72 field-and-clue responses and 48 numerical comparisons. Zero diagnostic choice banks. |
| #321 · B3 | `study/drills/unit-5/topic-5.1/items/q01.yaml:14`, L19 | Q20 p. 157, Q11 p. 154, Q18 p. 157 | N N T T | Resolved | The named condition changes the direction of reasoning. All four alternatives now vary the handling of one caption, reducing the contrast from four mechanism families to one. |

The additional change at `study/drills/unit-5/topic-5.3/items/q02.yaml:13` and L23, 49 is **N N N N**. The two filenames changed within our existing operation-by-direction grid. Neither Q2 (p. 150) nor Q5 (pp. 151–152) pairs that evidence with that decision. I checked both topics' worksheet and answer renders, counted once per YAML item. The CSV gives their heading lines. The three exam READMEs and Exam 4 page proof change metadata or production notes only.

## FRQ structure and scoring

### Exam 4 Part E

The 3/4/2/2/3 split stands. In `exams/exam-4/frq.yaml`, S5 L206 contains ten outbound events including fallback and clock traffic. S6 L244 pairs four rules with three required services and an explicit scope limit. Against reference sources 3 (pp. 160–162) and 1 (p. 158), logs and rule columns are familiar. The separate service specification lets the student distinguish policy from actual behavior. The controlling difference from D (pp. 166, 169–170) is the absence of a dependency from the initial incident through the proposed edit to its effect.

| Point · prompt / earn / no-earn lines | Sources | Reference scoring | Comparison of requirements | Longest exact run in earn / no-earn text |
|---|---|---|---|---|
| E(i) · 842 / 858 / 861 | S5, S6 | p. 178 | A reversal alone would be weak. Credit requires the unauthorized success, rule and discrepant field together. A failed upload or a correct rule with the wrong field fails. No repair value is needed. | <3 / <3 |
| E(ii) · 890 / 914 / 917 | S6 | p. 179 | The port correction remains a close topic parallel. Credit depends on the entire permitted set, preserving two other services and eliminating the excess. Equivalent replacements earn. Simply adding the intended service fails. Four earning examples at L923–926 peak at four exact tokens. | 3 / <3 |
| E(iii) · 946 / 968 / 971 | S5, S6 | p. 180 | The original table controls a separate clock question. A supported continuity prediction and justification for keeping a particular denial both matter. An unsupported outcome or broader permission fails even if the upload was fixed. | <3 / <3 |

### Exam 5 Part A

The 4/3/2/3/2 split stands. In `exams/exam-5/frq.yaml`, the source at L58 is **S2**. S1 at L6 is unchanged context, particularly rows 2–3. S2 now interleaves eleven application and monitor records. Against reference source 4 (pp. 162–164) and E (pp. 166, 169–170), the application topic and broad move toward protection remain. The alert concerns a different account from the later analysis. The last two scores depend on where processing stops and what the existing login permits.

| Point · prompt / earn / no-earn lines | Sources | Reference scoring | Comparison of requirements | Longest exact run in earn / no-earn text |
|---|---|---|---|---|
| A(i) · 234 / 253 / 258 | S2 | p. 181 | Assess an alert using the content of three entry errors. A count or later success alone fails. No attack name is needed. | <3 / <3 |
| A(ii) · 300 / 318 / 323 | S1, S2 | pp. 181–182, also Q18 p. 157 | A different account supplies four eligible records. Credit couples the diagnosis to locating the boundary after a valid identifier. Naming the category or pointing inside the identifier alone fails. | <3 / <3 |
| A(iii) · 362 / 384 / 389 | S2 | p. 183 | Choose between two monitoring positions, give a firing condition and matching row, and justify the other monitor's silence. Several triggers earn. The explanation rests on rejection before query execution. | 3 / 3 |
| A(iv) · 430 / 453 / 459 | S1, S2 | p. 184, also Q19–20 p. 157 | Evaluate the claimed redundancy of two existing controls. A permitted quantity update and one excluded suffix must both appear. A forbidden operation or an ordinary typo fails. | <3 / 3 |

## Generated families and disguised copies

I regenerated the 20 worksheet and answer pairs in memory with `apcy.drills.pages`. All 40 files matched byte for byte. I checked every problem and answer by template and instance, including the stated move, response format and before/after outcomes or evidence and size category. CSV locations under `study/drills/generated/` point to problem headings and corresponding answer lines. Common directions start at L5. The family descriptions and guidance at `docs/study/drills.md:28–30`, L40–42 and L53–58 agree with those outputs.

- **rule-swap**, seeds 01–10. There are 64 five-row and 56 six-row tables. The deciding label changes in all 120. Actions change in 51 allow-to-deny and 33 deny-to-allow cases. Another 20 stay allow and 16 stay deny. In 17 cases the move is an adjacent exchange, including ten action changes. Even there the move is given, and the response records both traces. No case requires finding an exchange among candidate edits. The other 103 moves shift intervening rows.
- **request-class**, seeds 01–09 and 12. The 72 named suspicions cover 26 path, 25 script and 21 database cases. The 26 path cases are the closest inversion check against Q11 and FRQ E(ii). Each gives one redacted record and a named hypothesis. Identifying a field and isolated clue needs neither a differential diagnosis nor a previous classification. The remaining 48 require a byte difference, 26 below and 22 above the cutoff, with none exactly at it. The retained log syntax carries neither the former response bank nor the same inference.

## Shared runs and findings

I normalized with NFKC and case folding, joined lowercase line-break hyphenation, removed recurring reference footers and tokenized ASCII letters and digits in maximal alphanumeric runs. I extended every shared three-token start to its maximal run within the field and reference page, including separate readings of the scoring columns. The CSV reports maxima across all reference pages. I included inline code, tables flattened across headers and rows, option rationales, models, scoring examples and notes, generated tasks and answers. I also screened added diff hunks outside the generated worksheets and checked the common directions separately. Repeated extraction, OCR and renders are counted once. The same scan recovers both old six-token controls at base Q11 L46 and Exam 4 L924.

**All 29 literal matches of at least six tokens** cross a heading into the first row of a rule-swap table. They comprise four nested lengths. No six-word prose match survives. The CSV's `run_location` gives the precise header line and `max_exact_tokens` the length for every occurrence.

| Exact tokens | Records | Boundary reached | Example under `study/drills/generated/rule-swap/` | Reference |
|---:|---:|---|---|---|
| 6 | 19 | first action | `seed-01-12.md:126` | Q4 p. 151 |
| 7 | 3 | direction | `seed-01-12.md:26` | Q4 p. 151 |
| 8 | 5 | protocol | `seed-01-12.md:55` | Q4 p. 151 |
| 9 | 2 | port | `seed-04-12.md:126` and `seed-06-12.md:99` | Q4 p. 151 |

Replacing long hexadecimal strings (16+ digits), IPv4 addresses and digit runs with typed placeholders yielded 52 distinct sequences of six or more across 113 records. These include 94 rule tables (maximum 13 at `seed-07-12.md:55`), 16 request records (timestamp and route fields), Exam 4 S5 (eight machine fields), Exam 4 E(ii) and Exam 5 A(iii) (six tokens each, the latter a row and timestamp at L380). These are screening hits. The two substantive residual comparisons are recorded below.

| ID | Severity | Class | Our location | Reference | Measurement | Sanitized description |
|---|---|---|---|---|---|---|
| astra-rc2-Q01 | note | theme only | `study/drills/generated/rule-swap/seed-04-12.md:126`, L99 in `seed-06-12.md`, all locations in CSV | Q4 p. 151 | 29/120 tables, 6–9 exact tokens | Conventional header and opening values recur. The supplied move and two constructed traces remove the answer-selection pattern. |
| astra-rc2-Q02 | note | theme only | `exams/exam-4/frq.yaml:932`, examples L923–926 | FRQ D model p. 170 | 5 exact, 6 with rule number masked in notes. Examples ≤4 exact. | A short port-edit expression survives in scoring guidance. The identifier differs and credit tests the whole service set. The prior worked-example match and dependency are gone. |

**Filing totals** are 0 blocking, 0 should-review and 2 notes, both theme only. There are no blocking rows to file.
