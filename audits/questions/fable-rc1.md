# Questions and drills audit of rc-1 (Fable)

Issue #103. Read-only comparison of the mock-exam questions and drills in release candidate rc-1 with the published sample questions. Auditor: Fable (dirty room). Date: 2026-12-20.

The row table is [fable-rc1-items.csv](fable-rc1-items.csv), 1,710 rows. It is part of this report.

**Result.** No near-copy was found. One pattern was found, in the generated `rule-swap` drill family (120 rows, finding F-01, blocking). Nine further findings are for the owner to review and six are notes. Whether any similarity is lawful is the owner's decision. This report gives facts and classes only.

## 1. What was audited

| Item | Value |
| --- | --- |
| Repository | `junepark678/ap-cybersecurity-prep` |
| Tag | `rc-1` (annotated tag object `d03e1a2603ce760d7e7ada56af49bf657ad3cffd`) |
| Commit | `b06755f29361850a8ab27b9c5cc7943c43bd2cab` |
| Bundle | `/home/june/.cache/apcy-rc1/release.zip` |
| AppImage | `/home/june/.cache/apcy-rc1/Practice_Exam-release-x86_64.AppImage` |

### Checksums before and after

| Check | Before (2026-12-20T06:45:14Z) | After (2026-12-20T07:16:00Z) |
| --- | --- | --- |
| `git rev-parse rc-1^{commit}` | `b06755f29361850a8ab27b9c5cc7943c43bd2cab` | `b06755f29361850a8ab27b9c5cc7943c43bd2cab` |
| SHA-256 of `release.zip` | `f0569ace313b5e506076a1fc798953e723f79ca904cca6b1ed24740fc035adcf` | `f0569ace313b5e506076a1fc798953e723f79ca904cca6b1ed24740fc035adcf` |
| SHA-256 of the AppImage | `8317d72b28071d624b8ff9ac6ff52064fafc00d087bdc92cb2ffa692df6dd74f` | `8317d72b28071d624b8ff9ac6ff52064fafc00d087bdc92cb2ffa692df6dd74f` |

The two sets are identical. They equal the values in the brief and in `release/CANDIDATE.md` on branch `release/rc-1` (commit `64e7c1ab`). Nothing was written into `/home/june/.cache/apcy-rc1`. The bundle was inspected through a copy in my scratch folder.

### Exam hashes

Computed in my worktree at the tagged commit with `uv run apcy compile exams/exam-N` and `uv run apcy council status exam-N`. Each equals the tracker's value as listed in the brief and in `release/CANDIDATE.md`.

| Exam | Hash audited | Equal to tracker |
| --- | --- | --- |
| exam-1 | `7d3b6ad14cf35c499437f7ed257237d6853c5c71550a30a268ee2eddbe16194c` | yes |
| exam-2 | `14efd829c8ab340603d44d198e555722e78e200bce51474915e997317bf12477` | yes |
| exam-3 | `2652418e05098a1ae0589e3b49bfdb02387a3fcca9cc84f33f91fa778980acff` | yes |
| exam-4 | `544ffa83d8a916f76ffaefc28374bff6c98dd377b2336ae4c3712e307d8641d0` | yes |
| exam-5 | `381479eba573324f724ea1560853c2ebba14b08b50c6ab2d97d4e7593b1101a3` | yes |

### Material covered

| Material | Location | Rows |
| --- | --- | --- |
| Multiple-choice questions | `exams/exam-1` to `exams/exam-5`, `items/q01.yaml` to `q60.yaml` | 300 |
| Shared stimuli | `exams/exam-N/stimuli/*.yaml` | 25 |
| FRQ sources | `exams/exam-N/frq.yaml`, `sources` | 30 |
| FRQ criteria, with their scoring rules and examples | `exams/exam-N/frq.yaml`, `parts` | 70 |
| Topic drill items | `study/drills/unit-*/topic-*/items/q*.yaml` | 85 |
| Generated drill problems | `study/drills/generated/<family>/seed-*-12.md`, 10 families, 10 worksheets each, 12 problems each | 1,200 |

The generated worksheets in the repository are the ones shipped: the seed lists match the 100 generated-drill PDFs in the bundle.

## 2. References used

| Reference | Path | SHA-256 |
| --- | --- | --- |
| AP Cybersecurity Course and Exam Description, 192 PDF pages | `/home/june/Downloads/ap-cybersecurity-course-and-exam-description.pdf` | `169ac424ba436754de71c2ba2e09541eb43bfaf170435f39f4cec55c67c597da` |
| Text extraction of the same document, 7,946 lines | `/tmp/claude-1000/-home-june-ap-cy/d4bdb68c-0949-4167-9f7b-754db5d2e322/scratchpad/ceb.txt` | `cca540e8f9e29f4eaada9f57526d525fd26616f118b1ec2056dfa2421975392c` |

No reference is a clone, so there are no reference commits. No reference code was built, installed or run. `discovery-ced.md` in the same folder was not needed and was not read.

Parts of the reference compared (printed page numbers; PDF page = printed page + 7):

| Part | Pages |
| --- | --- |
| Exam overview and the general description of the free-response question | 147–148 |
| Sample multiple-choice questions 1–22 | 149–158 |
| Sample free-response question, six sources and Parts A–E | 158–166 |
| Answer key and alignment table | 167 |
| Scoring guidelines, 14 points | 169–184 |

Sample question pages: Q1 149; Q2–Q3 150; Q4–Q5 151; Q6–Q7 152; Q8 153; Q9–Q11 154; Q12–Q15 155; Q16–Q17 156; Q18–Q21 157; Q22 158. Several sample exhibits are images in the PDF. I read those on the page and typed their text into my scratch data so they could be measured. The other auditor's report was not read.

## 3. Method and parameters

**Reading.** I read all 300 MCQs, all 25 shared stimuli, all 85 topic drill items, all five FRQs (30 sources, 70 criteria with their earn rules, no-earn rules and examples), and worksheets from all ten generated families, each beside the samples. For the generated families I also read the generator code that fixes each family's exhibit and task.

**Sample units.** The reference was cut into 52 units: Q1 to Q22, the two set stimuli (`set-8-10`, `set-17-20`), the FRQ introduction (`frq-intro`), six sources (`frq-S1` to `frq-S6`), the directions (`frq-directions`), five parts (`frq-partA` to `frq-partE`), the model response (`frq-model`) and the 14 scoring points (`sg-P1-Ai` to `sg-P14-Eiv`). These names appear in the row table.

**Measurements on every row.**

| Measurement | Parameters |
| --- | --- |
| Longest common word run | Our full item text (exhibit, stem, options, explanation, option evidence; for an FRQ criterion the prompt, model response and scoring text) against the whole sample section, extracted twice (layout order and reading order) plus the typed image text. Lower case, quotes and dashes normalised, tokens split on white space with surrounding punctuation removed. |
| Shared runs | Every maximal common run of 6 or more tokens, with the tokeniser above and again with a letters-and-digits tokeniser. |
| Cosine | TF-IDF over content words (common function words removed, tokens of 2 or more characters), weight (1 + ln tf) · ln((N + 1) / (df + 1)), against each of the 52 units. For a set member the shared stimulus is included. |
| Shingle overlap | Jaccard index of content-word 3-shingles against each unit; the maximum is recorded. |
| Option labels | Our option texts and each sample question's option texts, normalised (lower case, articles and the words attack, system, factor removed), then counted when equal. |
| Constants and identifiers | Addresses, digests, file names, modes, command strings and 42 names and phrases from the samples, searched for in every row. |

The same run scan was repeated over the text of 136 PDFs from the bundle copy: 35 exam PDFs, 100 generated-drill PDFs and the combined key.

**Classes.** Each row has a class on four axes: scenario, stimulus form and content, decision required, and option set.

| Class | Meaning used here |
| --- | --- |
| none | Nothing in common with any sample beyond the course subject. |
| theme only | Shares only what the course framework, or the document's own general description of a question type, dictates: the learning objective's concept, an exhibit genre, a task verb, a term of art used as an option label. Facts, data, reasoning path and wording are different. |
| pattern | Reproduces a construction choice that is specific to one sample and is not dictated by the framework: its distinctive task, its exhibit design in particulars, or its option-set design. Names, constants and wording are different. |
| near-copy | Sample content with substitutions, or shared passages beyond labels and formats. |

**Rules applied to the axes.**

- *Decision.* Theme only when the item assesses a learning objective that a sample question also assesses, or one on the sample FRQ's list, or when my reading placed it in the same family of task. Pattern or near-copy only by reading.
- *Stimulus.* Theme only when the exhibit is of a genre the samples also use: rule table, firewall decision log, file listing, digest list, email, request log, sign-in log, policy text.
- *Option set.* Theme only when one or more normalised option labels equal a sample's. Pattern or near-copy only by reading.
- *Scenario.* Theme only when the situation type also appears in a sample. Assigned by reading.
- An axis that a row does not have is recorded as none: a stimulus has no decision and no options, a free-response problem has no options.
- `nearest_sample` is the sample unit the classes refer to. `nearest_basis` says how it was chosen: by reading, by shared learning objective, by exhibit genre, or, for rows classed none, simply the unit with the highest cosine.

**Two judgment calls that the owner may want to overrule.**

1. *Notation.* `specs/calibration.yaml` (`formats`, lines 68–134) carries the samples' exhibit notations into the clean room as measured facts: column orders, row prefixes, line grammars. Rows that use one of these notations are tagged in the `notation` column and gathered in finding F-02. I did not class a row as pattern for notation alone. If the owner treats a notation itself as something to avoid, the 892 tagged rows move to pattern on the stimulus axis.
2. *FRQ progression.* Ruling R3 lets Exams 1–3 keep the 2/2/3/3/4 split and asks Exams 4–5 to vary the split and the mapping of sources to parts. It does not say whether a part may keep the sample's sequence of steps. I classed each criterion on its own content and reported the sequences in section 7 and findings F-03 to F-05. If the owner reads R3 as not covering step sequences, the 17 criteria named there move to pattern on the decision axis.

## 4. Item classes

Overall class of a row is the highest class on any axis. Every row is in the CSV.

| Row type | Rows | none | theme only | pattern | near-copy |
| --- | --- | --- | --- | --- | --- |
| MCQ | 300 | 154 | 146 | 0 | 0 |
| Shared stimulus | 25 | 11 | 14 | 0 | 0 |
| FRQ source | 30 | 13 | 17 | 0 | 0 |
| FRQ criterion | 70 | 18 | 52 | 0 | 0 |
| Topic drill item | 85 | 49 | 36 | 0 | 0 |
| Generated drill problem | 1,200 | 240 | 840 | 120 | 0 |
| **All** | **1,710** | **485** | **1,105** | **120** | **0** |

By axis (rows that are not none):

| Row type | Scenario | Stimulus | Decision | Option set |
| --- | --- | --- | --- | --- |
| MCQ | 5 theme only | 64 theme only | 125 theme only | 1 theme only |
| Shared stimulus | 1 theme only | 13 theme only | 0 | 0 |
| FRQ source | 0 | 17 theme only | 0 | 0 |
| FRQ criterion | 0 | 0 | 52 theme only | 0 |
| Topic drill item | 0 | 13 theme only | 32 theme only | 0 |
| Generated drill problem | 0 | 840 theme only | 840 theme only, 120 pattern | 120 theme only, 120 pattern |

By bank:

| Bank | Rows | none | theme only | pattern | near-copy |
| --- | --- | --- | --- | --- | --- |
| exam-1 MCQ | 60 | 31 | 29 | 0 | 0 |
| exam-2 MCQ | 60 | 36 | 24 | 0 | 0 |
| exam-3 MCQ | 60 | 28 | 32 | 0 | 0 |
| exam-4 MCQ | 60 | 32 | 28 | 0 | 0 |
| exam-5 MCQ | 60 | 27 | 33 | 0 | 0 |
| exam-1 stimuli / FRQ sources / FRQ criteria | 5 / 6 / 14 | 3 / 2 / 1 | 2 / 4 / 13 | 0 | 0 |
| exam-2 stimuli / FRQ sources / FRQ criteria | 5 / 6 / 14 | 3 / 3 / 6 | 2 / 3 / 8 | 0 | 0 |
| exam-3 stimuli / FRQ sources / FRQ criteria | 5 / 6 / 14 | 1 / 2 / 2 | 4 / 4 / 12 | 0 | 0 |
| exam-4 stimuli / FRQ sources / FRQ criteria | 5 / 6 / 14 | 3 / 3 / 6 | 2 / 3 / 8 | 0 | 0 |
| exam-5 stimuli / FRQ sources / FRQ criteria | 5 / 6 / 14 | 1 / 3 / 3 | 4 / 3 / 11 | 0 | 0 |
| Topic drills | 85 | 49 | 36 | 0 | 0 |
| Generated: `chmod` | 120 | 0 | 120 | 0 | 0 |
| Generated: `file-access` | 120 | 0 | 120 | 0 | 0 |
| Generated: `key-exchange` | 120 | 120 | 0 | 0 | 0 |
| Generated: `keyspace` | 120 | 120 | 0 | 0 | 0 |
| Generated: `login-window` | 120 | 0 | 120 | 0 | 0 |
| Generated: `numeric-to-string` | 120 | 0 | 120 | 0 | 0 |
| Generated: `packet-trace` | 120 | 0 | 120 | 0 | 0 |
| Generated: `request-class` | 120 | 0 | 120 | 0 | 0 |
| Generated: `rule-swap` | 120 | 0 | 0 | 120 | 0 |
| Generated: `string-to-numeric` | 120 | 0 | 120 | 0 | 0 |

Every pattern row is one of the 120 `rule-swap` problems. They are finding F-01.

### Measurement summary

| Row type | Longest common run (words): rows | Highest cosine (row, sample unit) |
| --- | --- | --- |
| MCQ | 2: 114, 3: 158, 4: 19, 5: 6, 6: 1, 8: 2 | 0.444 (exam-3 q54, Q15) |
| Shared stimulus | 2: 17, 3: 6, 4: 1, 6: 1 | 0.255 (exam-1-s03, Q4) |
| FRQ source | 2: 8, 3: 12, 4: 6, 5: 3, 6: 1 | 0.332 (exam-5 S5, Q4) |
| FRQ criterion | 2: 17, 3: 38, 4: 14, 6: 1 | 0.319 (exam-1 C(ii), sample Part A) |
| Topic drill item | 2: 29, 3: 44, 4: 9, 5: 1, 6: 1, 8: 1 | 0.413 (drill 3.4 q02, Q4) |
| Generated drill problem | 0–3: 960, 4–5: 181, 6–9: 59 | 0.419 (`rule-swap` seed 05 problem 10, Q4) |

The highest 3-shingle Jaccard index of any row is 0.076 (`packet-trace` seed 04 problem 9). Every run of 6 or more words is listed in section 5. For one-token problems such as a bare octal mode the cosine is not meaningful.

### Notation tags

Rows whose exhibit uses a notation that `specs/calibration.yaml` records from the samples:

| Notation (name in the spec) | What is shared | MCQ | Shared stimulus | FRQ source | Topic drill | Generated |
| --- | --- | --- | --- | --- | --- | --- |
| `firewall_network` | Six columns in the order Rule, Action, Direction, Protocol, Port, Source; `ALL` as wildcard; ranges written `a - b` | 8 | 1 | 0 | 1 | 240 (`packet-trace`, `rule-swap`) |
| `firewall_host` | Seven columns in the order Rule, Action, Source, Destination, Direction, Port, Protocol | 5 | 1 | 5 | 1 | 0 |
| `firewall_log` | Lines of the form `host kernel: [UFW BLOCK] IN=… OUT=… SRC=… DST=… PROTO=… PORT=…` | 0 | 0 | 4 | 1 | 0 |
| `permissions` | Long-listing lines: mode, links, owner, group, size, date, name | 8 | 2 | 5 | 1 | 360 (`chmod`, `file-access`, `string-to-numeric`) |
| `digests` | Lines of the form `name - digest` | 5 | 1 | 0 | 1 | 0 |
| `email_header` | From, To, Subject block with role names in place of addresses | 5 | 1 | 0 | 0 | 0 |
| `auth_log` row prefix | Log rows numbered `N - ` before the timestamp | 0 | 0 | 0 | 0 | 120 (`login-window`) |
| `web_log_compact` | Lines of the form `[date:time] "METHOD path HTTP/x" status bytes` | 0 | 0 | 0 | 0 | 120 (`request-class`) |

892 rows carry one tag or more: 52 exam and topic-drill rows and 840 generated problems. No row uses the samples' address-resolution log notation.

## 5. Shared runs of six or more words

Scanned: 704 source files under `exams/exam-1` to `exams/exam-5` and `study/drills`, and the text of 136 bundle PDFs. All runs found:

| # | Shared run | Words | Our location | Sample location | What it is |
| --- | --- | --- | --- | --- | --- |
| 1 | "direction protocol port source 1 allow" and its longer forms up to "… inbound tcp 22" | 6–9 | Table header and first row in `exams/exam-1/stimuli/exam-1-s03.yaml`, `exams/exam-2/items/q01.yaml`, `exams/exam-5/items/q11.yaml`, `study/drills/unit-3/topic-3.4/items/q02.yaml`; 27 `packet-trace` and 32 `rule-swap` problems (9 words in `packet-trace/seed-09-12.md` problem 8 and `rule-swap/seed-05-12.md` problem 5) | Q4 exhibit, p. 151 | Column labels followed by the cell values of a first rule. A consequence of the `firewall_network` notation (F-02). |
| 2 | "analyzes network traffic for signs of" | 6 | `exams/exam-2/items/q11.yaml:46`, explanation: "A NIPS analyzes network traffic for signs of an attack." Also in the bundle's `exam-2-explanations.pdf`. | Q22 exhibit, p. 158 | A phrase in running text. The framework paraphrase for 3.5.A does not contain it. Finding F-08. |
| 3 | "deny all all inbound all all" | 6 | `exams/exam-2/frq.yaml:151`, last row of Source S3 | FRQ Source 1, last row, p. 158 | The cell values of a catch-all deny rule in the `firewall_host` column order. Finding F-13. |
| 4 | "the port in rule 2 to" | 6 | `exams/exam-4/frq.yaml:924`, an example of a creditable answer for E(ii): "Change only the port in rule 2 to 443." Also in the bundle's `exam-4-scoring-guidelines.pdf`. | Scoring guidelines for Part D, pp. 178–180 | Same rule number and same field named in a sentence about editing a rule. Finding F-05. |
| 5 | "security information and event management system" | 6 | `study/drills/unit-3/topic-3.5/items/q01.yaml`, option C | Q22, option D, p. 158 | A term of art that framework 3.5.A names. |
| 6 | "2.a 2.b 2.c 2.d 3.b 3.d" | 6 | `exams/exam-1/frq.yaml:1024` and `exams/exam-3/frq.yaml:959`, `assessed_skills` | Alignment table, p. 167 | Skill codes. Identifiers, not shown to students. Finding F-14. |
| 7 | "kernel ufw block in eth0 out src" (letters-and-digits tokeniser only) | 7 | FRQ log sources: `exams/exam-1/frq.yaml` (S4), `exams/exam-3/frq.yaml` (S6), `exams/exam-5/frq.yaml` (S6) | FRQ Source 3, pp. 160–161 | Fixed field names of the `firewall_log` notation (F-02). |

The bundle scan found the same runs and, in addition, only number sequences such as "5 6 7 8 9 10" and a row of six wildcard cells in an exam-5 table. No rendered scoring-guideline heading matched a heading of the sample's guidelines. No run in any stem, option or FRQ prompt reaches six words apart from the table cells in row 1.

## 6. Checks for disguised copies

| Check | What was done | Result |
| --- | --- | --- |
| Swapped constants | Searched every row for the samples' addresses, digests, hardware addresses, file names, account names, modes and commands. Read each item that shares a learning objective with a sample for the same design with other numbers. | No sample address, digest, name or file name occurs. Shared constants are generic only: port numbers such as 443, common modes, clock times. Closest designs with different constants: the `rule-swap` family (F-01) and exam-2 q34, which asks for a different risk tier (F-10). |
| Renamed scenarios | Searched for the samples' settings and distinctive nouns. Compared each sample scenario with the nearest items by reading. | None of the samples' settings is reused. One example detail recurs: a device model visible to visitors as an example of disclosure (F-11). |
| Inverted questions that give a sample's answer away | Read each item nearest to a sample for a stem or exhibit that states what the sample asks. | Three items state a fact that a sample question tests. Each fact is a framework statement, so any item on that objective would reveal it. Drill 3.5 q01 shows an alert-only tool and asks for the blocking one (F-12). Exam-3 q54's stem mentions a fixed-width digest field (F-09). Exam-3 q17 names the suspected request pattern and asks for the rows. |
| Recognizable stimulus-and-task combinations | Compared each exhibit-and-task pair with the samples and with the `avoid` list in `specs/calibration.yaml` (lines 157–182). | One match: `rule-swap` (F-01). Three partial matches are reported for review: exam-2 q02 (F-06), `request-class` (F-07), exam-2 q34 (F-10). No MCQ offers four numeric chmod commands for a shown listing. No MCQ or topic drill asks for a rule swap. No item infers a collision from two functions' digest lists. |

## 7. FRQ structure

The document's general description of the question (pp. 147–148) says the question gives several sources about one device, which may include policies, firewall configurations, file permissions and logs, and that it tests identifying issues, detecting attacks, describing the effect of configuration or permission changes, and judging how security controls affect traffic and the device (firewalls and automated tools are named). It also lists five task verbs, including one for writing a command. I treated those ingredients as dictated. What is specific to the sample is its count of six sources, its five parts, its split of 14 points, the topic and place of each part, and the sequence of steps inside each part.

The sample in outline, by position only: sources are a rule table, a system log, a sign-in log with firewall lines, a request log, a file listing and a policy. Part A (2 points) is on the policy, Part B (2) on a password attack, Part C (3) on permissions ending in a written command, Part D (3) on the firewall, Part E (4) on a second attack.

### Per exam

| Exam | Split | Device | Parts in order (points) | Sources in order | How the structure differs from the sample |
| --- | --- | --- | --- | --- | --- |
| 1 | 2/2/3/3/4 | Print server | A password guessing (2), B lockout and sign-in changes (2), C permissions with a written command (3), D firewall (3), E ransomware (4) | Sign-in log, findings and rules, rule table, decision log, listing, file-activity log | Split kept (R3). Parts C, D and E have the sample's letter, topic, points and step sequence (F-03). Parts A and B hold the sample's two topics in the other order. The listing is Source 5, as in the sample. The second attack and all facts differ. |
| 2 | 2/2/3/3/4 | Sensor gateway | A radio jamming (2), B firewall (2), C credential stuffing (3), D wireless and segmentation (3), E permissions with a written command (4) | Map and requirements, radio log, rule table, sign-in log, exposure report, ownership table | Split kept (R3). No part has the sample's topic at the sample's letter. No source is a policy document; the requirements are part of the map source. Part D has no counterpart in the sample. |
| 3 | 2/2/3/3/4 | Render workstation | A installation policy (2), B password spraying (2), C trojan (3), D permissions with a written command (3), E firewall (4) | Workflow policy, listing, process log, sign-in log, rule table, decision log | Split kept (R3). Parts A and B have the sample's topics at the sample's letters with different steps: A is about one requirement and its effect, B ends with an alert design. C, D and E hold the sample's remaining topics in a different order. |
| 4 | 3/4/2/2/3 | Field laptop | A evil twin (3), B offline dictionary attack and hashing (4), C permissions with a written command (2), D key custody (2), E firewall (3) | Scan log, access-point register, listing and custody notice, password findings, decision log, rule table | Split and mapping varied (R3). Part B is the password part and Part C the permissions part, at the sample's letters, with 4 and 2 points instead of 2 and 3 and different steps. Part E has the same three steps as the sample's Part D, one of them with a shared six-word run (F-05). Part D has no counterpart in the sample. |
| 5 | 4/3/2/3/2 | Database host | A SQL injection (4), B rainbow table and resets (3), C firewall (2), D permissions with a written command (3), E access control model (2) | Application policy, validation log, sign-in findings, listing, rule table, blocked-connection log | Split and mapping varied (R3). Part A has the same four steps as the sample's Part E, with a different attack (F-04). Part B is the password part, at the sample's letter, with 3 points instead of 2 and different steps. Part E has no counterpart in the sample. |

Facts common to all five exams:

- Six sources each, the sample's count (F-16).
- One criterion in each exam asks for a written chmod command: exam-1 C(iii), exam-2 E(iii), exam-3 D(ii), exam-4 C(ii), exam-5 D(ii). The verb and the command are in the document's general description.
- Each exam has a password-attack part, a firewall part built on a rule table, and a permissions part built on a listing. Four of the five also have a firewall decision log (all but Exam 2). The rule tables use the `firewall_host` column order and the four decision logs use the `firewall_log` line form (F-02).
- Exams 1–3 use online password attacks (tailored dictionary guessing, credential stuffing, spraying). `specs/calibration.yaml:179–182` lists the pair of device type and attacks to avoid. No exam uses that device type or that second attack. The online password attack alone recurs (F-15).
- The scoring text for each criterion is organised as rules for earning, rules for not earning, examples of each and notes. The rendered guidelines share no heading with the sample's.

### Criterion wording

Each of the 70 criteria was compared with the 14 sample scoring points, the five part texts and the model response. The CSV has one row per criterion with its nearest sample point.

| Measure | Result |
| --- | --- |
| Longest common run in a criterion's prompt, model response and scoring text | 2 words: 17 criteria; 3: 38; 4: 14; 6: 1 (exam-4 E(ii), section 5 row 4) |
| Highest cosine | 0.319, exam-1 C(ii) against the sample's Part A text. Both speak of a policy protecting something; the task and facts differ. Next: 0.230, 0.209, 0.192, 0.188. |
| Criteria in the same family of task as a sample point | 52 of 70, classed theme only on the decision axis |
| Criteria with no counterpart | 18 of 70, classed none |
| Task verbs | All five verbs are the ones the document lists. Criteria whose verb equals the sample's at the same part and subpart: exam-1 three, exam-2 one, exam-3 three, exam-4 three, exam-5 one. |

Number of our criteria nearest each sample point, across the five exams: A(i) 2, A(ii) 1, B(i) 5, B(ii) 2, C(i) 7, C(ii) 2, C(iii) 5, D(i) 5, D(ii) 5, D(iii) 3, E(i) 5, E(ii) 4, E(iii) 3, E(iv) 2. One more criterion, exam-5 E(i), is nearest to sample Q3.

## 8. Closest items for each published sample

Axes: Sc scenario, St stimulus, D decision, O option set. Cosine values are against that sample unit. "Same objective" lists items that assess the sample's learning objective.

| Sample | Closest of ours on each axis | Concern |
| --- | --- | --- |
| Q1, p. 149 | Sc: exam-3-s05 and exam-3 q52 share one example detail (F-11). St: none lists mixed findings to rank; highest cosine drill 3.1 q03, 0.120. D: same objective in exam-1 q31, exam-2 q10, exam-4 q30, exam-5 q09, exam-3 q52, drill 3.1 q03; each rates or justifies one described risk. O: none. | No. Different settings, and no item asks for the highest risk among several findings. |
| Q2, p. 150 | Sc: none. St: listing lines in exam-1 q07, exam-3-s01, exam-5-s04, drill 5.2 q03 and three generated families (notation, F-02). D: `string-to-numeric` asks for octal digits from a listing as a free response; drill 5.2 q03 asks for the mode after a command; exam-2 q59 asks for a symbolic command from a stated requirement. O: exam-2 q59 offers four commands, all symbolic. | No. Reading a mode and converting it is framework 5.2.D. No item pairs a shown listing with four numeric commands. |
| Q3, p. 150 | Sc: exam-5 q60, access rules with time conditions. St: none; our three emails are on other subjects. D: same objective in exam-1 q29, exam-3 q41, exam-4 q43, exam-5 q60, drill 5.2 q04 and FRQ criterion exam-5 E(i). O: none; no item offers the four model names as its options. | No. Working-hours conditions are in framework 5.2.C. |
| Q4, p. 151 | Sc: none; no item has a person unable to reach a service. St: six-column tables in the sample's column order in exam-1-s03, exam-2 q01, exam-2 q54, exam-3 q15, exam-5 q11, exam-5 q30, drill 3.4 q02, `packet-trace`, `rule-swap`; cosine up to 0.419. D: `rule-swap` asks for the swap that changes a packet's action. Exam items ask which packet passes, which rule is shadowed, or which rule to add. O: `rule-swap` lists four two-rule swaps. | Yes for `rule-swap` (F-01, blocking). Notation for the rest (F-02). |
| Q5, p. 151 | Sc: none. St: digest lists in exam-1 q60 (two labelled groups from one function), exam-3 q32, exam-5-s04, drill 5.6 q02. D: exam-5 q31 asks when a collision must exist, with no exhibit; exam-3 q32 and drill 5.6 q02 read equal digests as equal content. O: none. | No. No item compares two functions' outputs or infers a collision from a list. Notation in F-02. |
| Q6, p. 152 | D: same objective in exam-1 q37, exam-2 q30, drill 4.2 q02 (0.119); each chooses or tests a combination of factors. Other axes: none. | No. |
| Q7, p. 152 | D: exam-1 q28 ranks two services after a hash theft; drill 4.2 q01 (0.185) asks how a stored hash is checked; FRQ parts exam-4 B and exam-5 B. Other axes: none. | No. |
| Q8, p. 153 | Sc and St: emails in exam-2 q14 and exam-4-s05, on other requests. D: exam-3 q11 (0.101) and exam-5 q38 separate urgency from another tactic, in a call and in notices. O: none. | No. No item asks for the feature of an email that shows a named tactic. |
| Q9, p. 154 | D: same objective in exam-1 q15, exam-1 q16, exam-3 q29, exam-4 q56 (0.094), drill 1.1 q02, drill 2.1 q02. One option of exam-1 q16 names conformity as a wrong answer. Other axes: none. | No. |
| Q10, p. 154 | Sc: exam-2 q14, an impostor's email asking for personal details. D: exam-5 q35 asks what is lost after details are entered on a page; exam-3 q27; drill 1.1 q03 (0.110). O: none. | No. The request, the details and the reasoning differ. |
| Q11, p. 154 | Sc: none. St: `request-class` uses the sample's line notation (F-02); exam-3 q17 (0.135) shows request rows in a different notation. D: `request-class` classifies one request; exam-3 q17 works the other way, from a named suspicion to the rows. O: the four classes of `request-class` equal the sample's four option labels and are the four indicators of framework 5.6.E.1–4. | Review (F-07). |
| Q12, p. 155 | St: sign-in logs in exam-2-s02 (0.143) and others. D: exam-1 q30, exam-2 q23–q26, exam-3 q25 and others read particular rows. Other axes: none. | No. No item asks what login records are useful for in general. |
| Q13, p. 155 | D: exam-5 q14 (0.267) chooses which network segment should change detection method from a table; exam-2 q47 (0.196), drill 3.5 q04 (0.195), exam-3 q12, exam-1 q02. O: none. | No. The terms are framework 3.5.D terms. No item asks for the one effect of choosing one method over the other. |
| Q14, p. 155 | Sc and D: exam-2 q02 (0.251) shows a name tied to a second address and asks which attack. St: no row uses the sample's log notation. D also: exam-2 q16, exam-4 q39, exam-4 q58, drill 3.1 q01. O: exam-2 q02 shares three of four labels. | Review (F-06). |
| Q15, p. 155 | D: exam-3 q54 (0.444, the highest in the bank) tests the same property together with a second one; drill 4.2 q01 (0.208), exam-5 q31, exam-4 q54. Other axes: none. | Review (F-09). |
| Q16, p. 156 | D: exam-2 q34 asks which of four described situations belongs in a named tier; exam-1 q40, exam-3 q55, exam-4 q51, exam-5 q47 (0.094), drill 2.2 q03 rate given conditions. Other axes: none. | Review (F-10). |
| Q17, p. 156 | D: exam-3 q60 judges an adversary's skill level; exam-2 q17, exam-4 q27, exam-5 q10, exam-5 q34, drill 1.3 q01 classify adversaries. St: prose incident excerpts exist, for example exam-2-s01; highest cosine with the sample's article is 0.080. | No. |
| Q18, p. 157 | D: exam-2 q29 finds a query keyword in a submitted field; exam-5 q29 (0.088). Other axes: none. | No. |
| Q19, p. 157 | D: same objective in exam-1 q56, exam-3 q43, exam-3 q44, exam-4 q41, exam-5 q57, drill 5.5 q02, drill 5.5 q04; each applies a stated input rule. Other axes: none. | No. |
| Q20, p. 157 | D: same objective in exam-1 q46, exam-2 q09, exam-4 q17, exam-5 q19, drill 5.1 q01 (0.096), drill 5.1 q04; each explains a different weakness in its own setting. | No. |
| Q21, p. 157 | Sc and D: exam-5 q15 (0.217) applies a location check to two requests and asks for the outcomes. O: none; no item offers four factor names. | No. Location signals are in framework 4.2.C. |
| Q22, p. 158 | D: drill 3.5 q01 (0.238) starts from the alert-only tool and asks for the change that blocks (F-12); exam-2 q11 (0.119, F-08), exam-5 q46, exam-4 q15, exam-1 q11. O: drill 3.5 q01 names three of the sample's four system types inside full-sentence options; all three are in framework 3.5.A. | Notes only (F-08 for the phrase, F-12). |
| Set stimulus for Q8–Q10, p. 153 | St: three email exhibits (exam-2 q14, exam-3 q06, exam-4-s05) in the role-name header form (F-02). Highest cosine 0.102. | No, beyond F-02. |
| Set stimulus for Q17–Q20, p. 156 | Highest cosine 0.080 (exam-2 q22). No article exhibit about a breach. | No. |
| FRQ Source 1, p. 158 | St: the five FRQ rule tables, exam-1 q50, exam-3 q39, exam-5-s05, drill 4.3 q04 use its seven-column order; exam-2 S3 also has its catch-all row (F-13). Highest cosine 0.256. | Notation (F-02). |
| FRQ Sources 2 and 3, pp. 159–161 | St: sign-in logs in exam-1 S1, exam-2 S4, exam-3 S4; decision logs in exam-1 S4, exam-3 S6, exam-4 S5, exam-5 S6 (0.266) in its line form. No account, host or address is shared. | Notation (F-02). |
| FRQ Source 4, pp. 162–164 | St: none in its notation; exam-3 q17 (0.116) is the only exam item with request paths. | No. |
| FRQ Source 5, p. 164 | St: the five FRQ listings (highest 0.125) and exam-4 q02 (0.163). No file, owner or group name is shared. | Notation (F-02). |
| FRQ Source 6, p. 165 | St: policy excerpts in seven shared stimuli and in drill 2.3 q02 (0.144) and exam-2 q18 (0.130), which concern storage devices, a subject of framework 4.3.A. The FRQ sources that state rules (exam-1 S2, exam-3 S1, exam-4 S3, exam-5 S1) are tables of operating rules for the device, not a use policy of that kind. | No. |
| FRQ Part A, p. 165 | Exam-3 A(i), A(ii) (policy requirement and its effect); exam-1 B(ii). Highest cosine 0.319, exam-1 C(ii). | No. |
| FRQ Part B, p. 165 | Exam-1 A, exam-2 C(i)–(ii), exam-3 B(i), exam-4 B(i), exam-5 B(i); `login-window`. Highest cosine 0.230. | Note F-15. |
| FRQ Part C, p. 165 | Exam-1 C, exam-2 E, exam-3 D, exam-4 C, exam-5 D. Highest cosine 0.209. | Review for exam-1 (F-03). |
| FRQ Part D, p. 166 | Exam-1 D, exam-2 B, exam-3 E, exam-4 E, exam-5 C. Highest cosine 0.112. | Review for exam-1 (F-03) and exam-4 (F-05). |
| FRQ Part E, p. 166 | Exam-1 E, exam-3 C, exam-4 A, exam-5 A. Highest cosine 0.138. | Review for exam-1 (F-03) and exam-5 (F-04). |

## 9. Findings

Severity: blocking, should-review, note. Every pattern or near-copy row is blocking. Reference locations are page and question number in the Course and Exam Description.

| Id | Severity | Class | Our location | Reference location | Measurement | Description |
| --- | --- | --- | --- | --- | --- | --- |
| F-01 | blocking | pattern (decision, option set) | `study/drills/generated/rule-swap/seed-01-12.md` to `seed-10-12.md` and their answer files, 120 problems; generator `tools/apcy/drills/network.py:15–57`, `:86–94`, `:132–138`; `docs/study/drills.md:28`; `study/drills/README.md:74`; 10 PDFs `study/rule-swap-seed-*.pdf` in the bundle | Q4, p. 151 | Cosine up to 0.419; longest run 9 words (labels and first-row cells); 32 problems with a 6+ word run; 68 of 120 keyed swaps turn a denied packet into an allowed one, 52 the reverse; tables have 5 or 6 rules numbered in tens; 2 packets are inbound TCP 443 | Each problem gives a first-match rule table in the six-column order, one packet, and four listed swaps of two rules, and asks which one swap changes the packet's action. A published sample question is built the same way: a rule table, one connection, four listed two-rule swaps as the choices, one of which changes the result. Our tables, addresses, ports, rule numbers and wording are our own, and no text is shared beyond column labels and cell values. `specs/calibration.yaml:162` already lists this combination as one to avoid. What needs to change is the task and its answer format: choosing one of several listed swaps. The framework statement that rule order changes outcomes (3.4.D.3) does not require that format. The `packet-trace` family, which uses the same tables for a plain first-match trace, is not part of this finding. |
| F-02 | should-review | theme only (notation) | 892 rows tagged in the CSV `notation` column; counts by notation in section 4 | Q2 p. 150, Q4 p. 151, Q5 p. 151, Q8–Q10 p. 153, Q11 p. 154, FRQ Sources 1, 3 and 5, pp. 158–164 | 8 notations; 52 exam and topic-drill rows, 840 generated problems; section 5 rows 1, 3 and 7 are consequences | Exhibits follow the samples' notations as recorded in `specs/calibration.yaml:68–134`: column orders of the two rule-table forms, the firewall log line form, the listing form, the `name - digest` form, the role-name email header, the numbered log-row prefix and the compact request-log line. Data in the exhibits is our own. Where a rule table starts with a rule that allows a common inbound service, the column labels and first cells line up with the sample's for 6 to 9 words. The owner should decide whether these notations may be used as they are. If not, what would change is column order, labels and line layout, not content. |
| F-03 | should-review | theme only | `exams/exam-1/frq.yaml`, criteria C(i) `:441`, C(ii) `:489`, C(iii) `:542`, D(i) `:594`, D(ii) `:657`, D(iii) `:721`, E(i) `:790`, E(ii) `:840`, E(iii) `:900`, E(iv) `:974`; Source S5 `:156` | FRQ Parts C, D, E, pp. 165–166; scoring guidelines pp. 175–184 | 10 of 14 points; cosine per criterion 0.000–0.188; longest run 3 words; verbs equal to the sample's at C(iii), D(ii), E(ii) | Parts C, D and E of Exam 1 sit at the sample's letters with the sample's topics, point counts and order of steps: reading a permission, its effect or change, a written command; a logged firewall decision and its rule, a rule revision, the effect on other traffic; then a second attack classified, evidenced, monitored and contained. Parts A and B carry the sample's two remaining topics in the other order. The listing is the fifth source, as in the sample. The device, the second attack, the data and every sentence are different. R3 allows the split; the owner should confirm whether it also allows this part-by-part correspondence. If not, what would change is which topic sits in which part and the order of steps inside C, D and E. |
| F-04 | should-review | theme only | `exams/exam-5/frq.yaml`, criteria A(i) `:227`, A(ii) `:285`, A(iii) `:348`, A(iv) `:410` | FRQ Part E, p. 166; scoring guidelines pp. 181–184 | 4 points; cosine 0.013–0.142; longest run 3 words | Part A of Exam 5 has four steps in the same order as the sample's four-point part: name the attack from rejected log entries, point to the marks in the entries, describe a way to be warned while it is happening, then explain a further safeguard. The attack, the log, the application and the wording are different, and the part is first rather than last. The owner should decide whether a relocated part may keep the sample's step order. |
| F-05 | should-review | theme only | `exams/exam-4/frq.yaml`, criteria E(i) `:832`, E(ii) `:886`, E(iii) `:939`; example answer at `:924` | FRQ Part D, p. 166; scoring guidelines pp. 178–180 | 3 points; cosine 0.020–0.109; one 6-word run (section 5 row 4) | Part E of Exam 4 has three steps in the same order as the sample's firewall part: tie a logged block to a rule, repair the rule, state the effect on other traffic. One example of a creditable answer names the same rule number and the same field as the sample's guidelines do in a similar sentence, which produces the six-word run. Direction of traffic, the fault and the data differ. For the owner: the step order, and whether that example sentence should name a different rule position. |
| F-06 | should-review | theme only | `exams/exam-2/items/q02.yaml:29` (stem), options at `:38–50` | Q14, p. 155 | Cosine 0.251; 3 of 4 option labels equal; longest run 4 words; key differs | The item shows a short log in which a name is tied first to an approved address and then to another, and asks which attack is responsible. The sample shows an address tied to two different hardware addresses and asks the same kind of question. Three of our four option labels are among the sample's four; our four labels are exactly the four attacks that framework 3.1.A names. Our log is a narrated audit log that labels the record unauthorized, the correct answer is a different attack, and the stem adds a consequence. This is the closest single MCQ to a sample in design. For the owner: whether a classify-from-log item with this option set is acceptable. |
| F-07 | should-review | theme only | `study/drills/generated/request-class/seed-*-12.md`, 120 problems; generator `tools/apcy/drills/records.py:173` | Q11, p. 154 | Cosine up to 0.197; longest run 3 words; keys: 26 no indicator, 26 directory traversal, 25 cross-site scripting, 22 buffer overflow, 21 SQL injection; of the 26 traversal problems, 13 show a 400 status and 13 a 200 status | Each problem gives one request line in the sample's compact log notation plus a review line, and asks for one of four attack classes or no indicator. The four classes equal the sample question's four option labels and are the four indicators of framework 5.6.E.1–4. Problems keyed to directory traversal show a path that steps up a directory, half of them with a refused status, which is the situation `specs/calibration.yaml:168` lists. Ours is one line, with a redacted path, a fifth choice and a second evidence line. For the owner: whether the log notation and the traversal problems are acceptable together. |
| F-08 | should-review | theme only | `exams/exam-2/items/q11.yaml:46` (explanation) | Q22 exhibit, p. 158 | One 6-word run: "analyzes network traffic for signs of" | The first sentence of the explanation shares six consecutive words with the sample's description of a monitoring tool. The framework paraphrase for 3.5.A does not use this phrase, so it is not inherited from there. The question itself differs in task and options. For the owner: whether that sentence should be reworded. |
| F-09 | should-review | theme only | `exams/exam-3/items/q54.yaml:14` | Q15, p. 155 | Cosine 0.444, the highest of any row; longest run 2 words; 0 option labels equal | The item tests the same property of a hash function as the sample question and adds a second property. The stem states the storage design, and the four options are the four combinations of two properties, two of them contrasting a set length with a length that grows, as two of the sample's options do. The property is a framework statement (4.2.A). For the owner: whether the overlap in tested fact and option contrast is acceptable. |
| F-10 | should-review | theme only | `exams/exam-2/items/q34.yaml:14` | Q16, p. 156 | Cosine 0.032; longest run 3 words; 0 option labels equal | The item asks which of four described physical situations belongs in a named risk tier, which is the form of the sample question. The tier asked for is different, the setting is different, the four situations are about theft of objects rather than access to systems, and the stem gives its own rating rule. `specs/calibration.yaml:172` lists the sample's form with its own tier as one to avoid. For the owner: whether the same form with another tier is acceptable. |
| F-11 | note | theme only | `exams/exam-3/stimuli/exam-3-s05.yaml:54`; `exams/exam-3/items/q52.yaml:17`, `:38`, `:48`; `study/drills/unit-3/topic-3.1/items/q03.yaml:30` | Q1, p. 149 | Cosine 0.120 or lower; longest run 4 words | A device model visible to visitors is used as the example of an information disclosure rated below high risk. One finding in the sample uses the same example detail. The framework statement speaks only of learning about systems or devices. Settings, exhibits and tasks differ. |
| F-12 | note | theme only | `study/drills/unit-3/topic-3.5/items/q01.yaml:30` | Q22, p. 158 | Cosine 0.238; one 6-word run that is a term of art (section 5 row 5) | The drill runs in the opposite direction to the sample question: it shows the alert-only tool and asks what would add automatic blocking. Three of the sample's four system types appear inside our full-sentence options; all three are named by framework 3.5.A. |
| F-13 | note | theme only | `exams/exam-2/frq.yaml:151` | FRQ Source 1, last row, p. 158 | One 6-word run of cell values | The final catch-all deny row of the Exam 2 rule table has the same cell values as the sample's. This follows from the seven-column notation (F-02) and the usual default-deny rule. |
| F-14 | note | none (identifiers) | `exams/exam-1/frq.yaml:1024`, `exams/exam-3/frq.yaml:959` (`assessed_skills`) | Alignment table, p. 167 | One 6-token run of skill codes | The list of skill codes equals the sample question's list. These are framework identifiers kept in metadata and not printed for students. |
| F-15 | note | theme only | `exams/exam-1/frq.yaml` Part A, `exams/exam-2/frq.yaml` Part C, `exams/exam-3/frq.yaml` Part B; `blueprints/frq-matrix.yaml:10`, `:126`, `:242` | FRQ Part B, p. 165 | Not a text measure | Exams 1–3 each use an online password attack shown through failed sign-ins, as the sample does, in three different named forms. `specs/calibration.yaml:179–182` lists an online password attack together with a device type and a second attack as the combination to avoid. No exam matches the combination; this one element recurs. |
| F-16 | note | theme only | `exams/exam-1/frq.yaml` to `exams/exam-5/frq.yaml`, `sources` | Sample FRQ, pp. 158–165 | Six sources in each of five exams | Every FRQ has six sources, the sample's count. The general description says only "several". R3 does not mention the count. |

### Counts

| Severity | Findings | Ids |
| --- | --- | --- |
| blocking | 1 | F-01 |
| should-review | 9 | F-02 to F-10 |
| note | 6 | F-11 to F-16 |

| Class | Findings |
| --- | --- |
| near-copy | 0 |
| pattern | 1 (F-01) |
| theme only | 14 (F-02 to F-13, F-15, F-16) |
| none (identifiers) | 1 (F-14) |

Rows linked to each finding in the CSV `findings` column: F-01 120; F-02 892; F-03 10; F-04 4; F-05 3; F-06 1; F-07 120; F-08 1; F-09 1; F-10 1; F-11 3; F-12 1; F-13 1. F-14 to F-16 are not row-level.

## 10. Limits

- The classes are one reader's judgment, applied with the rules in section 3. The two judgment calls stated there decide whether F-02 and F-03 to F-05 stay at should-review.
- Sample exhibits that are images were typed by hand for measurement. A typing slip there would affect measured runs for Q1, Q2, Q4, Q5, Q21, Q22 and FRQ Source 6, not the reading.
- The run scan compares our text with the sample section (pp. 147–185). Comparison with the framework text of the same document belongs to another audit.
- The bundle scan covered the 136 exam, generated-drill and key PDFs. The unit study PDFs and the desktop payload in the bundle were not scanned here; topic drills were audited from their sources at the tagged commit.
- The AppImage was checksummed, not run. Nothing was built in a container.
- Compiling the exams for their hashes wrote only to the ignored `build/` folder of my worktree. No product file was changed.

## Row table columns

| Column | Meaning |
| --- | --- |
| `id`, `kind`, `bank` | Row identity. Generated problems are `gen-<family>-seed-NN-12-pNN`. |
| `path`, `line` | Our file and the line of the stem, source, criterion or problem. |
| `lo` | Learning objective codes of the item. |
| `nearest_sample`, `nearest_basis` | Sample unit the classes refer to and how it was chosen. |
| `longest_run_words`, `runs6` | Longest common run and number of runs of 6 or more words. |
| `cos_nearest`, `cos_max`, `cos_max_unit` | Cosine with the nearest unit; highest cosine and its unit. |
| `jaccard3_max` | Highest 3-shingle Jaccard index against any unit. |
| `option_labels_shared` | Option labels equal to a sample question's after normalisation. |
| `scenario`, `stimulus`, `decision`, `option_set`, `overall` | Classes. |
| `notation` | Notation tags (finding F-02). |
| `findings` | Finding ids that include the row. |
| `note` | Reason for the class, in our words. |
