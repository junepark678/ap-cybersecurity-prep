# Trainer comparison audit: cy

Issue #558. Read-only comparison of the Trainer's `cy` material with the published course description and with our five mock exams. Room: ROOM-DIRTY-AUDIT. Date: 2026-12-26.

The row table is [cy-items.csv](cy-items.csv), 1,635 rows. It is part of this report.

**Result.** No near-copy was found. Two rows repeat a pattern of one published sample question (`CY-01`, `CY-02`). Fourteen rows give away one mock question each (`CY-03` to `CY-16`), eight with high and six with medium confidence. This report states facts and classes only.

## 1. What was audited

Commit `c96878dc3c298c4d7594a329d25be78f9b3fa260` (branch `te-train-12`), read on branch `tr0-3-audit-cy`.

| Material | Location | Rows |
| --- | --- | --- |
| Hand-written questions of the Trainer | `trainer/content/cy/<skill>/items.yaml` | 1,067 |
| Topic drill items that the Trainer also serves (ids `-d01` and up) | `study/drills/unit-*/topic-*/items/` | 85 |
| Worked examples, with those under `more` | `trainer/content/cy/<skill>/sheet.yaml` | 144 |
| Key ideas and mistake notes | the same sheets | 149 |
| Template variants, sampled | drawn at load time | 190 of 1,466 |
| **Total** | | **1,635** |

Variant sample: for each of the 38 template levels, the five variants whose ids have the lowest SHA-256.

The five mock exams were cut into 400 units: 300 multiple-choice questions, 30 free-response sources and 70 free-response criteria.

### State of the repository before and after

| Command | Before | After |
| --- | --- | --- |
| `git status --short` | empty | only `audits/trainer/` |
| `git diff --stat c96878dc3` | empty | only `audits/trainer/cy.md` and `audits/trainer/cy-items.csv` |

## 2. Reference

| Reference | Path | SHA-256 |
| --- | --- | --- |
| AP Cybersecurity Course and Exam Description, 192 PDF pages | `<course-description.pdf>` | `169ac424ba436754de71c2ba2e09541eb43bfaf170435f39f4cec55c67c597da` |

The document was already on this machine. Nothing was downloaded, so there is no address or download date to record, and nothing failed to fetch. Printed page = PDF page − 7. All pages below are printed pages.

It was cut into 437 units: 335 essential-knowledge statements, sample questions Q1 to Q22, the sample free-response question (introduction, six sources, five parts, five model answers), 14 scoring points, 14 unit scenarios, and the figure and overview pages. Exhibits that are images in the PDF were read on the page and typed into the scratch data.

## 3. Method

### Measures

Every row was measured against all 437 reference units and all 400 mock units:

- the longest common word run, and every shared run of 8 words or more
- cosine over stemmed content words, weighted by rarity
- overlap (Jaccard) of 3-word shingles over content words
- the same three with numbers and names blanked
- the count of shared numbers that are rare in the material
- against mocks only: cosine of question with question, and of answer with answer

A blended score orders the pairs. It is the highest of: cosine, 0.9 × blanked cosine, run ÷ 20, 10 × shingle overlap, 8 × blanked shingle overlap and, for mocks, question cosine + 0.3 × answer cosine. "Nearest" in the CSV means highest by this score, so the nearest unit of a finding is not always the unit the finding is about. The CSV column `matched_unit` names that one.

### Thresholds

A pair is over the threshold if any one of these holds.

| Measure | Threshold |
| --- | --- |
| Longest run, or longest run with blanks | 7 words |
| Cosine; blanked cosine | 0.35; 0.40 |
| Shingle overlap; blanked | 0.03; 0.04 |
| Rare shared numbers | 3, or 2 with a mock question on the same learning objective |
| Question cosine (mocks) | 0.33 |
| Answer cosine (mocks) | 0.55, with question cosine 0.18, or 0.10 on the same learning objective |
| Question cosine + half the answer cosine (mocks) | 0.48 |

This gave 777 pairs on 235 rows: 220 with the reference and 557 with mocks. Of the 777, 495 are in `cy-3-4`, where every firewall table shares the same column labels and rule words.

### Lowering the threshold

The random sample of 60 rows below every threshold (Python `random.seed(558)`) held two real matches, `CY-03` and `CY-08`. The thresholds were therefore lowered and the reading was repeated:

- **Same topic:** no threshold. Every hand-written question, worked example, key idea and mistake note was read beside all mock questions of its topic.
- **Other topics:** every pair with a mock at a blended score of 0.255 or more: 237 pairs on 122 rows. None was a match.

Nine of the 16 findings are on rows that no first threshold had caught.

### What was read

| Reading | Pairs |
| --- | --- |
| Pairs over a threshold, hand-written questions and sheets, each one | 419 |
| Ten nearest pairs of each skill, or three where fewer than ten rows were over a threshold | 121 |
| Nearest reference unit and nearest mock unit of all 190 variants and of the 60 sampled rows | 484 |
| Cross-topic pairs after the threshold was lowered | 237 |
| **Distinct pairs, overlaps removed, with the 16 findings** | **1,128** |

All 1,635 rows were read, so the CSV column `read` is `yes` throughout. The column `over_threshold` shows which rows the first thresholds caught. Three limits apply:

- The same-topic reading used a short form: exhibit, stem and correct answer. The other options were opened when a pair looked close. These pairs are not in the 1,128.
- Of the 358 variant pairs over a threshold, 64 were opened. The other 294 are not in the count. They come from the same template levels, and each of those variants was read beside its two nearest units.
- All 1,466 variants, not only the sample, were also scanned by program for exact coincidences with the sample questions and mocks: addresses, digests, names, permission strings and amounts.

### Classes

The brief's five classes were used, with this working rule. Recalling a course definition or doing a standard exercise that happens to have the same answer is **theme only**. **Mock spoiler** needs the same decisive step and also the same situation, exhibit or twist that the course does not dictate.

Findings were classed by reading. For the other rows, the line between **none** and **theme only** was drawn by rule: theme only if the row was over a threshold, has a nearest pair at 0.255 or more, or is in the list in section 6. Otherwise the class is none.

## 4. Classes

| Class | Authored | Worked example | Sheet text | Variant | Total |
| --- | --- | --- | --- | --- | --- |
| none | 730 | 78 | 89 | 77 | 974 |
| theme only | 410 | 62 | 60 | 113 | 645 |
| pattern | 1 | 1 | 0 | 0 | 2 |
| near-copy | 0 | 0 | 0 | 0 | 0 |
| mock spoiler | 11 | 3 | 0 | 0 | 14 |
| **Total** | **1,152** | **144** | **149** | **190** | **1,635** |

By skill:

| Skill | Authored | Worked | Sheet text | Variants | none | theme only | pattern | mock spoiler |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cy-1-1 | 48 | 6 | 6 | 0 | 50 | 10 | 0 | 0 |
| cy-1-2 | 48 | 6 | 6 | 0 | 52 | 8 | 0 | 0 |
| cy-1-3 | 48 | 6 | 7 | 0 | 41 | 17 | 0 | 3 |
| cy-1-4 | 48 | 6 | 5 | 0 | 47 | 11 | 0 | 1 |
| cy-1-5 | 48 | 6 | 6 | 0 | 50 | 10 | 0 | 0 |
| cy-2-1 | 48 | 6 | 10 | 15 | 42 | 36 | 0 | 1 |
| cy-2-2 | 48 | 6 | 6 | 0 | 41 | 17 | 0 | 2 |
| cy-2-3 | 48 | 6 | 7 | 0 | 29 | 32 | 0 | 0 |
| cy-2-4 | 48 | 6 | 6 | 0 | 36 | 22 | 0 | 2 |
| cy-3-1 | 48 | 6 | 6 | 0 | 36 | 23 | 0 | 1 |
| cy-3-2 | 48 | 6 | 5 | 0 | 37 | 22 | 0 | 0 |
| cy-3-3 | 48 | 6 | 5 | 15 | 45 | 29 | 0 | 0 |
| cy-3-4 | 48 | 6 | 7 | 25 | 8 | 76 | 1 | 1 |
| cy-3-5 | 48 | 6 | 7 | 15 | 46 | 30 | 0 | 0 |
| cy-4-1 | 48 | 6 | 5 | 0 | 39 | 20 | 0 | 0 |
| cy-4-2 | 48 | 6 | 6 | 0 | 32 | 26 | 1 | 1 |
| cy-4-3 | 48 | 6 | 5 | 0 | 39 | 20 | 0 | 0 |
| cy-4-4 | 48 | 6 | 5 | 15 | 55 | 19 | 0 | 0 |
| cy-5-1 | 48 | 6 | 7 | 0 | 44 | 17 | 0 | 0 |
| cy-5-2 | 48 | 6 | 7 | 65 | 50 | 76 | 0 | 0 |
| cy-5-3 | 48 | 6 | 7 | 0 | 25 | 36 | 0 | 0 |
| cy-5-4 | 48 | 6 | 6 | 25 | 27 | 58 | 0 | 0 |
| cy-5-5 | 48 | 6 | 6 | 0 | 48 | 11 | 0 | 1 |
| cy-5-6 | 48 | 6 | 6 | 15 | 55 | 19 | 0 | 1 |

## 5. Findings

"Cos" is the cosine and "run" the longest common word run with the matched unit. Paths without a folder are under `trainer/content/cy/`.

### Matches with a published sample question

| Finding | Our item | Location | Class | Source | Cos | Run | Confidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CY-01 | `cy-4-2/more-3` | `cy-4-2/sheet.yaml:120` | pattern | sample question 5, p. 151 | 0.12 | 3 | high |
| CY-02 | `cy-3-4-s09` | `cy-3-4/items.yaml:495` | pattern | sample question 4, p. 151 | 0.30 | 4 | medium |

- **CY-01.** Both show the output of two hash functions, where two files agree under one function and differ under the other, and both ask what follows, with a collision in one function as the answer and the files being the same as a wrong option. The digests, the files and the story differ.
- **CY-02.** Both show an ordered rule list where one client cannot reach a server because a deny for its enclosing address range stands above an allow on the same port, and both ask for the one change to the list that restores access. The addresses, the port, the number of rules and the added condition about other staff differ. Rule order itself is course content, which is why the confidence is medium. The rc-1 audit gave the same class to the `rule-swap` drill family (`audits/questions/fable-rc1.md`, F-01).

### Mock spoilers

| Finding | Our item | Location | Mock question | Cos | Run | Confidence |
| --- | --- | --- | --- | --- | --- | --- |
| CY-03 | `cy-1-3/more-4` | `cy-1-3/sheet.yaml:105` | `exam-2-q51` | 0.24 | 4 | high |
| CY-04 | `cy-2-1/more-4` | `cy-2-1/sheet.yaml:89` | `exam-3-q18` | 0.38 | below 3 | high |
| CY-05 | `cy-2-2-s16` | `cy-2-2/items.yaml:640` | `exam-5-q01` | 0.21 | 3 | high |
| CY-06 | `cy-2-2/more-4` | `cy-2-2/sheet.yaml:89` | `exam-3-q35` | 0.19 | 3 | high |
| CY-07 | `cy-2-4-s44` | `cy-2-4/items.yaml:1855` | `exam-1-q35` | 0.28 | 3 | high |
| CY-08 | `cy-3-1-s28` | `cy-3-1/items.yaml:1617` | `exam-4-q46` | 0.11 | 4 | high |
| CY-09 | `cy-5-5-d03` | `study/drills/unit-5/topic-5.5/items/q03.yaml:2` | `exam-2-q38` | 0.39 | below 3 | high |
| CY-10 | `cy-5-6-s26` | `cy-5-6/items.yaml:963` | `exam-3-q38` | 0.29 | 3 | high |
| CY-11 | `cy-1-3-s18` | `cy-1-3/items.yaml:735` | `exam-3-q60` | 0.21 | below 3 | medium |
| CY-12 | `cy-1-3-s23` | `cy-1-3/items.yaml:948` | `exam-5-q34` | 0.12 | 4 | medium |
| CY-13 | `cy-1-4-s28` | `cy-1-4/items.yaml:1192` | `exam-1-q17` | 0.19 | 3 | medium |
| CY-14 | `cy-2-4-s13` | `cy-2-4/items.yaml:525` | `exam-5-q02` | 0.46 | 5 | medium |
| CY-15 | `cy-3-4-s01` | `cy-3-4/items.yaml:4` | `exam-5-q48` | 0.44 | 5 | medium |
| CY-16 | `cy-4-2-s21` | `cy-4-2/items.yaml:1143` | `exam-5-q32` | 0.21 | 4 | medium |

- **CY-03.** Both send traffic through a VPN to a site that has no encryption of its own and ask where the contents can be read. Both answers rest on the VPN protecting the path only as far as its operator. Ours: "From the VPN company onward to the site". Mock: "The VPN operator alone, since it removes the tunnel's protection".
- **CY-04.** Both describe an alert on an unwanted event followed by restoring the original data, and both ask for the function of each. The answer to both is that the alert is detective and the restoring is corrective. The wrong options relabel the same two parts.
- **CY-05.** Both show a badge log in which one badge is accepted at two sites within less time than the 20-minute trip between them. Ours says that this shows a badge in two copies and asks for the two rows. The mock shows the two rows and asks for the attack, which is a duplicate card.
- **CY-06.** Both have an intruder let in at one door by a helper who believes a false story, and at a second door behind a worker who does not notice. Both ask what to call each entry. The answer to both is piggybacking at the first door and tailgating at the second.
- **CY-07.** Both list four openings at two doors with different usual times, with the open time in seconds. In both, the long openings at the slower door are normal, and the answer is the one opening at the faster door that is far above that door's usual time (9 seconds against 4; 13 seconds against 4 to 7).
- **CY-08.** In both, the encryption of a wireless network has failed. One device's data relied on it alone, and another's was also encrypted by itself. Both ask which data is exposed, and the answer to both is the data that relied on the wireless encryption alone.
- **CY-09.** In both, a vendor has a named director coordinating the fix of a flaw but holds back the notice to customers until a periodic publication (a quarterly bulletin; an annual report). The answer to both is that customers must be told sooner. In both, appointing someone to lead the fix is not the gap.
- **CY-10.** In both, someone runs `shasum` without choosing an algorithm and compares the 40-character result with a recorded SHA-256 value. In both, the mismatch is taken as a changed file, or offered as one, and the answer is that the command computed a different hash. The mock adds the option that corrects the command.
- **CY-11.** Ours counts high-skilled intruders among five, and the fifth "wrote their own program to use a flaw published years ago". The mock asks for the category of an adversary who writes a new program for a publicly known weakness. The answer to both is high-skilled because of the new program. The decisive case is one of five in ours.
- **CY-12.** Both ask which item of evidence shows revenge as the motive. The answer to both is a message, from a person who had been thrown out, that the target will be sorry or will regret it. Boasting is a wrong option in both.
- **CY-13.** In both, a phrase agreed in advance guards against an imitated voice. In both, the decisive step is that the person checking must not say the phrase first. Ours asks at which line it lost its use; the mock asks which check is valid.
- **CY-14.** In both, a food or drink worker phones security about a stranger near a storage or server room, and both ask which method detected the stranger. The answer to both is the employee, and the three wrong options are the same three methods: guard, camera and motion sensor. The task is a standard one, which is why the confidence is medium.
- **CY-15.** In both, one program must be stopped and another allowed while both use the same port. The answer to both is that a next-generation firewall can tell applications apart. Tracking the state of the connection is a wrong option in both.
- **CY-16.** In both, password hashes are copied and later the log shows one clean sign-in with no failures. The answer to both is that the right password may already have been in hand, and that the entry does not show how it was found. Ours does not cover the mock's point about revising an AI assessment.

## 6. Closest matches that are not findings

### By measure

| Measure | Closest with the reference | Closest with a mock |
| --- | --- | --- |
| Longest run | 8 words: `cy-3-4-d02` with Q4; `cy-5-4-s33` with statement 5.4.C.3, p. 137 | 12 words: `cy-3-4-d02` with `exam-2-q01` |
| Cosine | 0.673: `cy-5-3/key-4` with statement 5.3.B.4, p. 133 | 0.586: `cy-5-6/key-4` with `exam-4-q57` |
| Blanked cosine | 0.665: `cy-5-4-s33` with statement 5.4.C.3 | 0.657: `cy-3-5-d02` with `exam-1-frq-S4` |
| Shingle overlap | 0.063: `cy-5-4-s33` with statement 5.4.C.3 | 0.060: `cy-3-4-t1e-020` with `exam-1-q33` |
| Blanked shingle overlap | 0.081: `cy-3-4-s19` with statement 3.4.D.3, p. 80 | 0.113: `cy-3-5-d02` with `exam-1-frq-S4` |

Two runs of 8 words or more are shared with the reference: the column labels of a firewall table, and a standard OpenSSL command. Seventy are shared with mocks. All of those are firewall-table labels and rule rows, or the standard sentence about the first matching rule. The high cosines are commands, key sizes and log formats that the course names.

### Borderline pairs, classed theme only

These share a course fact, a standard task or a common setting, and an owner may want to look at them. They are not findings.

- **`cy-5-2/worked-2`:** the permissions asked for, and so the octal answer, equal an illustrative example in statement 5.2.D.6, p. 128. The four numeric modes offered recall the form of sample question 2, p. 150. The story and the wrong options are different.
- **`cy-5-3/more-5`, `cy-5-3-s42`** with `exam-4-q28`: send the key by a separate channel.
- **`cy-3-4-d02`** with `exam-3-q15`: which connection does a described rule cover. Other addresses.
- **`cy-3-5-d02`** with `exam-1-frq-S4`: the same firewall log format; other rows and another task.
- **`cy-5-4-d03`** with `exam-3-q57`: the same published key sizes.
- **`cy-3-5-s35`** with `exam-3-q51` and `exam-4-frq-Ai`: recognizing an evil twin.
- **`cy-1-2-s08`** with `exam-1-q05`: three options of the same kind about password managers.
- **`cy-2-2-s05`** with `exam-1-q18`, **`cy-2-2-s02`, `-s14`, `-s24`** with `exam-3-q35`: naming a physical attack from its definition.
- **`cy-2-4-s14`, `-d01`** with `exam-4-q50`; **`cy-2-4-s21`, `-s27`** with `exam-1-q23`: placing or choosing a detection method.
- **`cy-3-4-s25`** with `exam-5-q30`: finding a rule that never applies. A standard exercise.
- **`cy-4-1-s01`, `-s08`, `-s27`** with `exam-3-q53`; **`cy-4-3-d03`, `-s10`, `-s31`** with `exam-4-q40`; **`cy-4-4-s07`** with `exam-2-q47` and `exam-4-q11`: standard choices of a host control or detection method.
- **`cy-5-2-s40` to `-s43`, `-d03`** with `exam-2-q59`: reading a file listing and changing one permission.
- **`cy-5-6-s01`, `cy-5-6/key-4`** with `exam-4-q57`: the hash command of each system.
- **`cy-5-6-s10`, `-s28`, `-d01`** with `exam-2-q45`; **`cy-5-6/worked-1`, `-s27`** with `exam-5-q29`: naming a web attack from a log line.

### Templates

- **Firewall tables (`cy-3-4` templates).** Table notation as in sample question 4 and in our mocks, which the rc-1 audit classed as theme only (F-02). The template that moves a rule states the move and asks which rule decides before and after. It does not ask for the change that restores access, so it does not repeat the pattern of `CY-02`.
- **Request log (`cy-5-6` template).** One log line and the course's attack names. Theme only, in line with rc-1 F-07.
- **Permissions (`cy-5-2` templates).** Exact coincidences are limited to common permission strings. One variant outside the sample, `cy-5-2-t2e-027`, has the same mode as sample question 2 and as several mock listings. Theme only.
- No address, digest, name or whole exhibit of a sample question or mock came back in any of the 1,466 variants.

## 7. Not covered, and limits

- 1,276 variants were scanned by program only and not read.
- Trainer figures were not compared as pictures, only through their text. Rendered pages were not looked at.
- Feedback of each option and explanations were measured as part of the row's text. In the reading, they were opened for candidates only.
- Free-response criteria of the mocks were compared as spoiler targets by topic. Whole free-response tasks were not re-solved after the practice material.
- Mocks were compared with practice one row at a time. Whether several harmless rows together give away a mock question was not studied.
- Only the published course description was used as a reference. Other courses, textbooks and websites were not searched.
- The line between a mock spoiler and a standard exercise is a judgment. The six medium findings and the list in section 6 are where another reader might decide differently. Most findings score low on wording, so a further one of the same kind may have been missed.
- The first reading sheets left out text set as code, such as commands and permission strings. The measures were run again with it. The 22 questions and examples whose text changed most were read again. Nothing new was found.
