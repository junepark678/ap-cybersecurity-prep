# Questions and drills re-audit of the rc-2 changes (Fable)

Issue #103. Read-only comparison of the exam and drill material that changed after `rc-1` with the published sample questions. Auditor: Fable (dirty room). Date: 2026-12-20.

The row table is [fable-rc2-items.csv](fable-rc2-items.csv), 256 rows. It is part of this report. The rc-1 report is [fable-rc1.md](fable-rc1.md). This report uses its sample units, measurements and class definitions.

**Result.** No near-copy and no pattern was found in the changed material, so there is no blocking finding. All nine items filed in #318 to #321 are resolved: each is now classed none or theme only on every axis. Two findings are for the owner to review and three are notes. Whether any similarity is lawful is the owner's decision. This report gives facts and classes only.

## 1. What was audited

| Item | Value |
| --- | --- |
| Repository | `junepark678/ap-cybersecurity-prep` |
| Commit audited | `dc11b1d7f864992517eec2e13e2a1ed9ee76d5c7` (`integrate/rc2`) |
| Base of the comparison | `7d99232`, the state that `rc-1` reached on `main` |
| Scope | `git diff 7d99232 dc11b1d7 -- exams study/drills tools/apcy/drills docs/study`: 59 files, 1,873 added lines |
| Branch of this report | `audit/rc2-103-fable` |

`git rev-parse HEAD` before the audit: `dc11b1d7f864992517eec2e13e2a1ed9ee76d5c7`. The only change to the branch is the commit that adds this report and its row table.

### Exam hashes

Computed at the audited commit with `uv run apcy compile exams/exam-N -o build/exam-N`, read from `build/exam-N/hashes.json`. Each equals the value expected in the brief.

| Exam | Hash | Equal to expected | Changed since rc-1 |
| --- | --- | --- | --- |
| exam-1 | `7d3b6ad14cf35c499437f7ed257237d6853c5c71550a30a268ee2eddbe16194c` | yes | no |
| exam-2 | `7a8652e3a47de270aa307ef5c37484657221608a725375422848aed698353732` | yes | yes |
| exam-3 | `2652418e05098a1ae0589e3b49bfdb02387a3fcca9cc84f33f91fa778980acff` | yes | no |
| exam-4 | `1f57bd8fce6127d9e5de47a42ba27c1c85c1068b5984568c308a523efcbcec80` | yes | yes |
| exam-5 | `e683eb07d2098a3f76c09fdbafbe8b0c5de8297910b533cc6a9efb7754045e0f` | yes | yes |

### Material covered

| Material | Location | Rows |
| --- | --- | --- |
| Changed multiple-choice questions | `exams/exam-2/items/q02.yaml`, `q11.yaml`, `q34.yaml`, `q59.yaml` | 4 |
| Changed FRQ sources | `exams/exam-4/frq.yaml` S5 and S6, `exams/exam-5/frq.yaml` S2 | 3 |
| Changed FRQ criteria, with scoring rules and examples | Exam 4 E(i) to E(iii), Exam 5 A(i) to A(iv) | 7 |
| Changed topic drill items | `study/drills/unit-5/topic-5.1/items/q01.yaml`, `topic-5.3/items/q02.yaml` | 2 |
| Regenerated drill problems | `study/drills/generated/rule-swap/seed-*-12.md` and `request-class/seed-*-12.md`, 10 worksheets and 12 problems each per family, with their answer files | 240 |

The brief asks for at least 12 problems from each regenerated family. All 120 problems of each family are in the table. I read 22 `rule-swap` problems in full (all of seed 01, problems 6 to 8 of seeds 02, 05 and 09, and seed 03 problem 3) and 20 `request-class` problems (all of seed 01, seed 02 problems 1 to 5 and seed 07 problems 9 to 11), with their answers. I also read both generators (`tools/apcy/drills/network.py`, `tools/apcy/drills/records.py`). The other rows were classed from the generator's fixed task and exhibit and from the measurements.

The diff also touches `docs/study/drills.md`, the README hash lines of the three exams, `exams/exam-4/page-proof.md` and the worksheet and answer renders of the two topic drills. They were read and included in the run scan. They have no rows of their own.

## 2. References used

| Reference | Path | SHA-256 |
| --- | --- | --- |
| AP Cybersecurity Course and Exam Description, 192 PDF pages | `<course-description.pdf>` | `169ac424ba436754de71c2ba2e09541eb43bfaf170435f39f4cec55c67c597da` |
| Text extraction of the same document | `<scratch>/ceb.txt` | `cca540e8f9e29f4eaada9f57526d525fd26616f118b1ec2056dfa2421975392c` |

Both checksums equal those in the rc-1 report. `discovery-ced.md` was not needed and was not read. The other auditor's reports were not read. What I know of the other auditor's findings comes from the text of issues #318 to #321.

Sample locations cited below (printed page numbers): Q2 p. 150; Q4 p. 151; Q11 p. 154; Q14 p. 155; Q16 p. 156; Q18 and Q20 p. 157; Q22 p. 158; FRQ Source 4 pp. 162–164; FRQ Parts D and E p. 166; model responses p. 170; scoring guidelines for Part C (i) p. 175, Part D pp. 178–180, Part E pp. 181–184.

## 3. Method

The method is that of the rc-1 report, section 3, applied to the changed rows.

- **Reading.** Each changed item, source and criterion was read beside its rc-1 version, the fix issue that names it, and the sample it was filed against.
- **Measurements.** Longest common word run, shared runs of six or more words (two tokenisers), TF-IDF cosine against each of the 52 sample units, 3-shingle Jaccard index, equal option labels, and the search for the samples' constants and 42 identifiers. The reference corpus is the one built for rc-1: two text extractions of the sample section plus the typed text of the image exhibits. Document frequencies were recomputed over the item bank at the audited commit.
- **Run scan of the diff.** Every changed file was scanned whole, and the added lines of each diff hunk were scanned separately, against the sample section and, as an extra, against the whole document. Runs of five words in added lines were listed for information.
- **Classes and axes.** none, theme only, pattern, near-copy, on four axes: scenario, stimulus form and content, decision required, option set or criterion set. The definitions and the rules for each axis are those of the rc-1 report. A row's overall class is its highest class on any axis.
- **Verdict.** An item is resolved when it is none or theme only on every axis and the construction that the fix issue describes is no longer in it. Facts that remain close to a sample are reported as findings below the blocking level.
- **Rulings.** R3, R5 and Constraint 7 were taken as given. The rc-1 findings the orchestrator accepted (notation, Exam 1 FRQ step order, Exam 3 Q54) were not reopened. Rows that use a notation recorded in `specs/calibration.yaml` are tagged as before and are not classed on that account.

## 4. Filed findings

One row per item in the checklists of #318 to #321. Sc scenario, St stimulus, D decision, O option set or criterion set.

| Issue | Item | Location now | Sc | St | D | O | Class at rc-1 (mine; as filed) | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| #318 | Exam 2 Q59 | `exams/exam-2/items/q59.yaml`, exhibit `:15`, stem `:23`, options `:28` | none | theme only | theme only | none | theme only; filed as pattern | resolved |
| #318 | Exam 2 Q2 | `exams/exam-2/items/q02.yaml`, exhibit `:13`, stem `:34`, options `:39` | theme only | none | theme only | none | theme only (F-06); filed as pattern | resolved; note Q04 |
| #318 | Exam 2 Q34 | `exams/exam-2/items/q34.yaml`, stem `:14`, options `:26` | none | none | theme only | none | theme only (F-10) | resolved |
| #318 | Exam 2 Q11, one explanation sentence | `exams/exam-2/items/q11.yaml:46–47` | none | none | theme only | none | theme only (F-08) | resolved |
| #319 | Exam 4 FRQ Part E, three points, worked example, sources 5 and 6 | `exams/exam-4/frq.yaml`, E(i) `:837`, E(ii) `:885`, E(iii) `:941`, S5 `:206`, S6 `:244` | none | theme only | theme only | none | theme only (F-05); filed as pattern | resolved; review Q02 |
| #320 | Exam 5 FRQ Part A, four points and its log source | `exams/exam-5/frq.yaml`, A(i) `:228`, A(ii) `:294`, A(iii) `:356`, A(iv) `:424`, S2 `:58` | none | none | theme only | none | theme only (F-04); filed as pattern | resolved; note Q03 |
| #321 | `rule-swap` family, 120 problems | `study/drills/generated/rule-swap/seed-*-12.md`; generator `tools/apcy/drills/network.py:14–59`, `:85–107`, `:125–133`; `docs/study/drills.md:28`, `:40–42` | none | theme only | theme only | none | pattern on D and O (F-01) | resolved; review Q01 for one problem |
| #321 | `request-class` family, 120 problems | `study/drills/generated/request-class/seed-*-12.md`; generator `tools/apcy/drills/records.py:85–168`, `:210–224`; `docs/study/drills.md:30`, `:53–58` | none | theme only | theme only | none | theme only on St, D and O (F-07); filed as blocking | resolved; note Q05 |
| #321 | Topic 5.1 drill Q1 | `study/drills/unit-5/topic-5.1/items/q01.yaml`, stem `:14`, options `:19`; `worksheet.md:7`; `answers.md:5` | none | none | theme only | none | theme only; filed as blocking | resolved |

What changed in each item, and why the class follows:

- **Exam 2 Q59.** At rc-1 a listing fed a choice among four permission commands. Now the exhibit is one listing line followed by a symbolic command that has already been run, and the question asks what the technician must still record to meet a stated requirement. The four options are prose findings about who can still do what. None is a command. The item no longer selects a command for a listing. A listing line is an exhibit genre the samples also use, and the learning objective is one a sample assesses, so stimulus and decision are theme only. Cosine with sample Q2 is 0.063.
- **Exam 2 Q2.** At rc-1 a three-row log led to naming a network attack, and three of four option labels equalled a sample's. Now the log has four rows of three kinds, the question asks by which route a user's password was exposed, and the options are four routes of exposure. None of the four labels equals a label of sample Q14, and none names a network attack. Cosine with Q14 fell from 0.251 to 0.044. Rows 1 and 2 keep the form of a name tied first to one address and then to another, so the scenario axis stays theme only (note Q04). The key depends on row 3, which shows where the sign-in form was submitted.
- **Exam 2 Q34.** At rc-1 the item asked which of four described situations belonged in a named risk tier. Now it describes one asset, states two cutoffs of its own (days without staff, replacement cost), and asks for the entry to record. The options are four combinations of two component ratings and an overall level. The choice among four situations is gone. Cosine with sample Q16 is 0.040.
- **Exam 2 Q11.** Only the first sentence of the explanation changed. The six-word run reported in rc-1 section 5 row 2 is gone. The longest run with the samples is now four words, a term of art that the framework names.
- **Exam 4 Part E.** See section 6. Two of the three points ask for a different decision, the chain of dependent steps is broken, the rule numbers are our own, and the six-word run is gone.
- **Exam 5 Part A.** See section 6. The opening point is new, two sample steps are held in one point, and each of the four decisions differs from the sample's point in the same position.
- **`rule-swap`.** At rc-1 each problem listed four two-rule swaps and asked which one changed the packet's action. Now each problem states one row move ("Move rule 60 immediately before rule 30.") and asks for the first matching rule and its action before and after it. The answer is written, not chosen. No problem lists alternatives, and the word swap does not occur in any problem. A before-and-after comparison of one stated reordering is what the framework's own example for statement 3.4.D.3 does. The decision is therefore theme only and the option-set axis is none. The six-column table is the rc-1 notation question (F-02). The family keeps its identifier `rule-swap` in directory and file names. Its printed title is "When does rule order matter?".
- **`request-class`.** At rc-1 every problem offered the same bank of four attack families and a fifth outcome. Now there are two tasks and no bank. 72 problems name a suspicion and ask the student to name the field and cite the clue for it. 48 problems ask whether the original request is below, at or above a stated size cutoff and by how many bytes. Both answers are written. The record lines are the same as at rc-1; only the task below each record and the worksheet instructions changed. Each named suspicion and its clue is a framework statement (5.6.E.1, 5.6.E.2, 5.6.E.4), and the size comparison applies 5.6.E.3. The decision is theme only and the option-set axis is none.
- **Topic 5.1 Q1.** At rc-1 the four options described four different attack mechanisms. Now the stem gives a crash while storing a long input, and the four options are four ways the program might handle that one input. The option set no longer contrasts attack mechanisms. Cosine with sample Q20 is 0.026.

## 5. Changed items

Every row is in the CSV. Counts by overall class:

| Row type | Rows | none | theme only | pattern | near-copy |
| --- | --- | --- | --- | --- | --- |
| MCQ | 4 | 0 | 4 | 0 | 0 |
| FRQ source | 3 | 1 | 2 | 0 | 0 |
| FRQ criterion | 7 | 0 | 7 | 0 | 0 |
| Topic drill item | 2 | 1 | 1 | 0 | 0 |
| Generated drill problem, `rule-swap` | 120 | 0 | 120 | 0 | 0 |
| Generated drill problem, `request-class` | 120 | 0 | 120 | 0 | 0 |
| **All** | **256** | **2** | **254** | **0** | **0** |

By axis (rows that are not none):

| Row type | Scenario | Stimulus | Decision | Option set |
| --- | --- | --- | --- | --- |
| MCQ | 1 theme only | 1 theme only | 4 theme only | 0 |
| FRQ source | 0 | 2 theme only | 0 | 0 |
| FRQ criterion | 0 | 0 | 7 theme only | 0 |
| Topic drill item | 0 | 0 | 1 theme only | 0 |
| Generated drill problem | 0 | 240 theme only | 240 theme only | 0 |

At rc-1 the same 256 row positions held 120 pattern rows (`rule-swap`) and 121 rows with a theme-only option set (`request-class` and Exam 2 Q2). Now no row has a class on the option-set axis.

### Measurements

| Row | Longest run (words) | Cosine with the sample it was filed against | Highest cosine (unit) | Option labels equal |
| --- | --- | --- | --- | --- |
| Exam 2 Q2 | 2 | 0.044 (Q14); 0.251 at rc-1 | 0.108 (scoring point B(ii)) | 0; 3 at rc-1 |
| Exam 2 Q11 | 4 | 0.119 (Q22) | 0.167 (scoring point E(iii)) | 0 |
| Exam 2 Q34 | 2 | 0.040 (Q16) | 0.043 (FRQ directions) | 0 |
| Exam 2 Q59 | 5 | 0.063 (Q2) | 0.270 (scoring point C(i)) | 0 |
| Exam 4 S5 | 3 | 0.187 (FRQ Source 3) | 0.187 | n/a |
| Exam 4 S6 | 4 | 0.124 (FRQ Source 1) | 0.163 (Q4) | n/a |
| Exam 4 E(i) | 2 | 0.108 (scoring point D(i)) | 0.108 | n/a |
| Exam 4 E(ii) | 5; 6 at rc-1 | 0.092 (scoring point D(ii)) | 0.092 | n/a |
| Exam 4 E(iii) | 3 | 0.056 (scoring point D(iii)) | 0.111 (scoring point D(i)) | n/a |
| Exam 5 S2 | 3 | 0.072 (FRQ Source 4) | 0.105 (FRQ Source 3) | n/a |
| Exam 5 A(i) | 3 | 0.070 (scoring point E(i)) | 0.129 (Part B text) | n/a |
| Exam 5 A(ii) | 4 | 0.144 (E(i)); 0.060 (E(ii)) | 0.146 (scoring point D(ii)) | n/a |
| Exam 5 A(iii) | 3 | 0.050 (scoring point E(iii)) | 0.105 (Part A text) | n/a |
| Exam 5 A(iv) | 3 | 0.048 (scoring point E(iv)) | 0.111 (scoring point C(ii)) | n/a |
| Topic 5.1 Q1 | 3 | 0.026 (Q20) | 0.044 (Q18) | 0 |
| Topic 5.3 Q2 | 3 | not filed | 0.040 (scoring point C(iii)) | 0 |

The highest 3-shingle Jaccard index of any changed exam or topic-drill row is 0.018. Exam 2 Q59 has the highest cosine of these rows, 0.270, with the sample's scoring text for reading a file's permission triplets. Both texts name the owner, the group and others and the three rights. The item's task and options are different.

### Regenerated families

| Measure | `rule-swap` | `request-class` |
| --- | --- | --- |
| Problems | 120 | 120 |
| Task | One stated row move; give the first matching rule and action before and after | 72 cite field and clue for a named suspicion; 48 compare request size with a cutoff |
| Listed alternatives | None in any problem | None in any problem |
| Breakdown | Action changes in 84 problems (51 allow to deny, 33 deny to allow) and stays the same in 36. The moved rule is the new deciding rule in all 120. Tables have 5 rules (64) or 6 rules (56), numbered in ones (58) or tens (62). | Named suspicion: directory traversal 26, cross-site scripting 25, SQL injection 21. Size: below the cutoff 26, above it 22. Response status 200 in 63 problems and 400 in 57. |
| Sample-like particulars | 1 problem has an inbound TCP 443 packet (2 at rc-1); see Q01 | Of the 26 traversal problems, 13 show status 400 and 13 status 200; the path has 1 to 3 parent steps and a redacted target |
| Highest cosine | 0.385 (seed 03 problem 3, Q4); median 0.221; 0.419 at rc-1 | 0.202 (seed 01 problem 5, Q11); 0.197 at rc-1 |
| Longest run | 9 words; 29 problems have a run of 6 or more (32 at rc-1), all of them column labels followed by first-row cells | 3 words; no run of 6 or more |
| Highest 3-shingle Jaccard | 0.076 | 0.010 |
| Notation tag | `firewall_network`, 120 | `web_log_compact`, 120 |

## 6. FRQ structure

Both parts keep their blueprint slot, as the fix issues required: letter, point count, split (R3), learning objectives, skills and task verbs are those of rc-1. What changed is what each point asks, how the points depend on each other, the scoring text, and parts of the sources.

### Exam 4 Part E (3 points) against the sample's firewall part (Part D, 3 points)

Sources. The sample part draws on a rule table and on firewall lines in a log. Ours draws on S5, an outbound decision log, and S6, a four-row outbound rule table with a list of three required services. S5 gained one allowed row on a fallback port and a sentence saying that the clock settings list two time servers. S6's rules are now numbered 110, 120, 130 and 190, and the upload rule is third instead of second.

| Subpart | Verb (ours; sample's at that position) | What our point asks, in our words | Role of the sample's point at that position | Longest run | Cosine with that point |
| --- | --- | --- | --- | --- | --- |
| E(i) | Identify; Explain | Find the one connection that passed the firewall although the service list does not authorize it, the rule that let it through, and the field in which that rule departs from its service | Account for a blocked attempt with log evidence | 2 | 0.108 |
| E(ii) | Describe; Describe | Change the rule table so that it allows exactly the three listed services, giving the number and fields of each rule added or altered | Change one rule so that the blocked attempt is allowed | 5 | 0.092 |
| E(iii) | Explain; Describe | Given a blocked request to a second time server, predict whether the service continues under the printed rules, support that from the log or a rule, and say whether the rules should admit the blocked traffic | State another effect of the student's own rule change | 3 | 0.056 |

How the reworked chain differs from the sample's:

- **Dependence.** The sample's three steps form a chain: the second changes a rule for the attempt chosen in the first, and the third describes an effect of the change made in the second. Ours are three separate judgments about one table. The scoring notes say each is scored independently, E(iii) concerns the printed table whatever the student wrote in E(ii), and E(iii) is about a different connection from E(i) and E(ii).
- **E(i).** The decision is the reverse case from the sample's: an allowed connection that should not have been allowed, not a blocked one. It has one correct row, and it needs the service list as well as the log and the rule table.
- **E(ii).** This is still a rule revision. Its goal is different: the table must match a stated list exactly, so the response must remove a permission as well as provide one. An added rule beside the faulty one does not earn. The keyed repair is still a change to the port field of one allow rule (Q02).
- **E(iii).** No sample point asks whether a block should stand. The expected answer is that the rules should not change.
- **Wording.** The prompts share at most 3 consecutive words with the sample section. The rc-1 six-word run in an E(ii) earn example is gone. A five-word run remains in the E(ii) notes and a four-word run in one earn example (section 7, Q02).

At rc-1 the three points had the roles of the sample's three steps in the same order, with one shared six-word run. Now the first and third points have different decisions, and the first two keep only the general order of diagnosis before repair.

### Exam 5 Part A (4 points) against the sample's second-attack part (Part E, 4 points)

Sources. The sample part draws on a web request log. Ours draws on S1, a table of operating requirements, and S2, an application log of part-number checks. S2's rows were rearranged and partly replaced, and one line from a monitor was added: an alert raised by a count of rejected entries. The caption now says that a rejected entry goes no further and describes the monitor.

| Subpart | Verb (ours; sample's at that position) | What our point asks, in our words | Role of the sample's point at that position | Longest run | Cosine with that point |
| --- | --- | --- | --- | --- | --- |
| A(i) | Determine; Determine | Decide whether an existing alert reports an attack, from what one account's rejected entries contain. The expected answer is that it does not | Name the attack shown in a log | 3 | 0.070 |
| A(ii) | Identify; Describe | Name the attack that another account's rejected entries suggest and, for one entry, use the format rule in S1 to show where the valid value ends and what follows it | Point to the log content that shows the named attack | 4 | 0.060 (0.144 with the sample's first point) |
| A(iii) | Describe; Describe | Choose which of two stated additions would have warned staff, give a trigger and a row that sets it off, and explain from the log why the other addition would have stayed silent | Say how an automated system could stop the attack as it happens | 3 | 0.050 |
| A(iv) | Explain; Identify | Explain why removing a stated input check would leave a weakness although the database login is restricted, name a change that login still permits, and use one rejected entry | Name a further countermeasure of another kind | 3 | 0.048 |

How the reworked chain differs from the sample's:

- **Opening.** The part now begins with a judgment about the monitor itself, and the answer is that there is no attack in those rows. No sample point evaluates an alert.
- **Merging.** Naming the attack and citing its evidence, two points in the sample, are one point here. The evidence required is specific to our source: the boundary of a valid value under a stated format rule.
- **A(iii).** The student compares two given detective measures and must explain why one fails. The sample asks for one way to halt the attack. Ours is about being warned, not about stopping.
- **A(iv).** The safeguard is given in the source, and the student defends it against a stated argument and ties it to what a restricted login still permits. The sample asks the student to name a safeguard.
- **Dependence.** The sample's second, third and fourth points refer back to the attack named in the first. Our notes score A(iii) and A(iv) from the sources "regardless of earlier answers", and neither needs an attack name. A(i) is scored on one account's rows only.
- **Order.** Three roles keep the sample's relative order, in A(ii), A(iii) and A(iv): the attack and its evidence, then automated warning, then a safeguard of another kind (note Q03). The first point is new.
- **Wording.** The longest run in any prompt is four words, a common phrase about naming a kind of attack. No run reaches six words in prompts, model responses or scoring text.

## 7. Shared runs of six or more words

Scanned: the 59 changed files, whole, and the 1,873 added lines by diff hunk.

| # | Shared run | Words | Our location | Sample location | What it is |
| --- | --- | --- | --- | --- | --- |
| 1 | "direction protocol port source 1 allow" and its longer forms up to "… inbound tcp 22" | 6–9 | 29 problems in the 10 `rule-swap` worksheets; 9 words in `seed-04-12.md` problem 9 and `seed-06-12.md` problem 7 | Q4 exhibit, p. 151 | Column labels followed by the cells of a first rule. The label line is unchanged text. The first rows are regenerated. A consequence of the `firewall_network` notation (rc-1 F-02, section 5 row 1). |
| 2 | "kernel ufw block in eth0 out src" (letters-and-digits tokeniser only) | 7 | `exams/exam-5/frq.yaml`, Source S6, lines not changed | FRQ Source 3, pp. 160–161 | Fixed field names of the `firewall_log` notation (rc-1 section 5 row 7). |
| 3 | "2 b 4 2 c 7" (letters-and-digits tokeniser only) | 6 | `exams/exam-4/README.md:20`, `exams/exam-5/README.md:20`, lines not changed | Alignment table, p. 167 | Skill codes and counts in a README table. Identifiers and numbers. Not shown to students. |

**In the added lines alone, no run of six or more words was found with either tokeniser.** The two rc-1 runs in running text that the fix issues named are gone: rc-1 section 5 row 2 (Exam 2 Q11 explanation) and row 4 (an Exam 4 E(ii) earn example).

Against the whole document, the scan found one further run, in a line that did not change: "a network intrusion prevention system nips" (6 words, `exams/exam-2/items/q11.yaml`), a term of art with its abbreviation that framework statement 3.5.A names.

Runs of five words in added lines, for information:

| Run | Our location | Sample location | What it is |
| --- | --- | --- | --- |
| "changing the port in rule" | `exams/exam-4/frq.yaml:932`, scoring notes for E(ii). The same sentence form, without its first word, is the earn example at `:926` (4 words). | Model response for the firewall part, p. 170 | A sentence about editing one rule. Rule number and values differ. Finding Q02. |
| "while the group and others" | `exams/exam-2/items/q59.yaml:25`, stem | Scoring guidelines for Part C (i), p. 175 | The names of two permission classes after a conjunction. |
| Seven sequences of table cells, for example "allow inbound tcp 443 all" and "1 allow inbound tcp 22" | Several `rule-swap` worksheets | Q4 exhibit, p. 151 | Cell values of single rules in the six-column order. |

## 8. Checks for disguised copies

| Check | What was done | Result |
| --- | --- | --- |
| Swapped constants | Searched the 256 rows for the samples' addresses, digests, hardware addresses, file names, account names, modes, commands and 42 names and phrases. Read each changed item against the sample it was filed against for the same design with other numbers. | No sample address, digest, name or file name occurs. Shared constants are generic: port 443 and two values that also occur as numbers elsewhere in the sample section. Exam 2 Q2 keeps its two addresses from the documentation range, with host numbers that no sample uses. One generated problem draws a packet and a pair of rules that coincide with a sample's situation (Q01). |
| Renamed scenarios | Compared each changed scenario with the samples' settings. | None of the samples' settings is used. The settings are those of rc-1: a radio station's staff site, a kiln store, a pump script, a field laptop, a stockroom host. |
| Inverted questions | Read each changed item for a sample question turned around. | Exam 4 E(i) takes the opposite case from the sample's first firewall point (allowed where the sample has blocked) and adds requirements the sample lacks; classed theme only (section 6). The 72 evidence problems of `request-class` run from a named attack to its clue, the reverse of two sample questions; each pairing they state is a framework statement. Exam 5 A(i) asks whether an alert shows an attack; no sample point is its reverse. |
| Recognizable stimulus-and-task combinations | Compared each exhibit-and-task pair with the samples and with the `avoid` list in `specs/calibration.yaml:157–182`, which did not change. | No match. `rule-swap` no longer offers swaps (avoid entry Q04). Exam 2 Q59 offers no commands (entry Q02). Exam 2 Q2 no longer names a network attack; two of its log rows keep the earlier form (entry Q14, note Q04). Exam 2 Q34 no longer sorts situations into a tier (entry Q16). `request-class` no longer asks for an attack type; its traversal problems pair a request of that kind with an evidence task (entry Q11 and the FRQ list, note Q05). |

## 9. Findings

Severity: blocking, should-review, note. Every pattern or near-copy row would be blocking. There is none. Reference locations are page and question number in the Course and Exam Description.

### Blocking findings

None.

### All findings

| Id | Severity | Class | Our location | Reference location | Measurement | Description |
| --- | --- | --- | --- | --- | --- | --- |
| fable-rc2-Q01 | should-review | theme only | `study/drills/generated/rule-swap/seed-09-12.md:80` (problem 6), answer at `seed-09-12-answers.md:15`; generator `tools/apcy/drills/network.py:14–59` | Q4, p. 151 | Cosine 0.298 (family maximum 0.385); one 5-word run of cell values, "allow inbound tcp 443 all"; 1 of 120 problems has an inbound TCP 443 packet | In this one problem the packet is "Inbound TCP port 443", it is denied by an earlier, narrower rule, a later rule reads "Allow, Inbound, TCP, 443, ALL", and the stated move puts that rule first so that the packet is allowed. A published sample question rests on the same situation: that port, direction and protocol, the same relationship between its two deciding rules, and the same effect of reordering them. Ours has five rules, our own addresses and other rows, states the move, and asks for a written trace. The generator draws port, direction, protocol and rule forms at random, so the coincidence is a draw, not a design. For the owner: whether the generator should exclude this draw, a packet on inbound TCP 443 that an earlier rule denies and a later allow-from-ALL rule for exactly that port would allow, or whether this seed should be replaced. The other 119 problems are not part of this finding. |
| fable-rc2-Q02 | should-review | theme only | `exams/exam-4/frq.yaml:912` (model response for E(ii)), `:926` (earn example), `:932` (scoring notes) | FRQ Part D (ii), p. 166; model response, p. 170 | One 5-word run and one 4-word run; cosine 0.092; the rc-1 six-word run is gone | Issue #319 named two things in the worked example: a kind of edit and its phrasing. The rule numbers are now our own and no six-word run remains. Two facts remain. First, the keyed repair for E(ii) is still a change to the port field of a single allow rule, which is the kind of edit the sample's model response gives for its rule-revision point. Second, the earn example at `:926` and one clause of the notes at `:932` word that edit as a verb, then the field, then the rule, which gives a five-word run with the sample's model response. Our task around the edit is different: the table must match a list of services exactly, and three other earn examples take other routes. For the owner: whether a one-field port correction may stay as the keyed repair, and whether those two sentences should name the rule and the field in another order. |
| fable-rc2-Q03 | note | theme only | `exams/exam-5/frq.yaml`, A(ii) `:294`, A(iii) `:356`, A(iv) `:424`; A(i) `:228` | FRQ Part E, p. 166; scoring guidelines, pp. 181–184 | Cosine 0.048–0.144; longest run 4 words; task verb equal to the sample's at subparts (i) and (iii) | After the rework, three roles of the sample's four-point part keep their relative order in the last three points: the attack with its evidence, then automated warning, then a safeguard of another kind. Each decision is different from the sample's (section 6), the first point is new, two sample steps are held in one point, and the points no longer depend on each other. The verbs are fixed by the blueprint slot, which the fix issue said to keep. Recorded so the owner can see what of the sample's order remains. |
| fable-rc2-Q04 | note | theme only | `exams/exam-2/items/q02.yaml:18–25` (log rows 1 and 2) | Q14, p. 155 | Cosine 0.044 (0.251 at rc-1); 0 of 4 option labels equal (3 at rc-1); longest run 2 words | The first two rows of the log still show one name tied to one address and then, minutes later, to another, each on a timestamped line. That is the form of evidence the sample question uses for a different kind of record. Ours states who made each change, adds two rows of other kinds, asks a different question and offers different alternatives, and the key depends on row 3. The rows enact framework statement 3.1.A.3. Recorded because issue #318 asked for the log and the alternatives to be reworked together, and this part of the log was kept. |
| fable-rc2-Q05 | note | theme only | `study/drills/generated/request-class/seed-*-12.md`, the 26 problems whose task names directory traversal; generator `tools/apcy/drills/records.py:89–94`, `:111–113` | Q11, p. 154; FRQ Source 4, pp. 162–164, with Part E (ii), p. 166 | 26 of 120 problems; 13 with status 400; cosine up to 0.182 with Q11 and 0.094 with scoring point E(ii); longest run 3 words | These problems show a GET request whose path steps up one to three directories, in the compact log notation, and ask for the field and clue that support suspected directory traversal. The record lines are the same as at rc-1. A sample free-response point also asks for the log content that shows that attack, and a sample question shows requests of that kind. The clue is framework statement 5.6.E.4, the target of the path is redacted, half the requests succeed, and no choice bank is offered. The part of rc-1 finding F-07 about the choice bank is resolved. What remains is the pairing of this exhibit with an evidence task in the notation that the owner has already ruled on. |

### Counts

| Severity | Findings | Ids |
| --- | --- | --- |
| blocking | 0 | none |
| should-review | 2 | fable-rc2-Q01, fable-rc2-Q02 |
| note | 3 | fable-rc2-Q03 to fable-rc2-Q05 |

| Class | Findings |
| --- | --- |
| near-copy | 0 |
| pattern | 0 |
| theme only | 5 |

Rows linked to each finding in the CSV `findings` column: Q01 1; Q02 1; Q03 4; Q04 1; Q05 26.

## 10. Limits

- The classes are one reader's judgment, applied with the rules of the rc-1 report. The two judgment calls stated there (notation, and FRQ step sequences under R3) still decide whether Q03 and the notation-tagged rows stay below pattern.
- 42 of the 240 generated problems were read in full. The rest were classed from the generators, which fix the task and the exhibit form of every problem, and from measurements on all 240.
- No rendered PDF was scanned. `apcy compile` writes the hashes and data but no PDF, and there is no rc-2 bundle in the brief. The sources that the PDFs are rendered from were scanned.
- The sample exhibits that are images were typed by hand at rc-1. A typing slip there would affect measured runs for Q1, Q2, Q4, Q5, Q21, Q22 and FRQ Source 6, not the reading.
- Unchanged material was not re-audited. The run scan covered whole changed files, so it reports runs in unchanged lines of those files as well.
- Compiling the exams wrote only to the ignored `build/` folder of my worktree. No product file was changed.

## Row table columns

| Column | Meaning |
| --- | --- |
| `id`, `kind`, `bank` | Row identity. Generated problems are `gen-<family>-seed-NN-12-pNN`. |
| `path`, `line` | Our file and the line of the stem, source, criterion or problem at the audited commit. |
| `lo` | Learning objective codes of the item. |
| `fix_issue`, `rc1_finding` | The issue that reworked the row and my rc-1 finding for it, if any. |
| `nearest_sample`, `nearest_basis` | Sample unit the classes refer to and how it was chosen. |
| `longest_run_words`, `runs6` | Longest common run and number of runs of 6 or more words. For generated problems the answer text is included. |
| `cos_nearest`, `cos_max`, `cos_max_unit` | Cosine with the nearest unit; highest cosine and its unit. |
| `jaccard3_max` | Highest 3-shingle Jaccard index against any unit. |
| `option_labels_shared` | Option labels equal to a sample question's after normalisation. |
| `scenario`, `stimulus`, `decision`, `option_set`, `overall` | Classes at rc-2. |
| `rc1_overall` | Overall class of the same row at rc-1. |
| `verdict` | resolved, not resolved, or not filed. |
| `notation` | Notation tags (rc-1 finding F-02). |
| `findings` | Finding ids of this report that include the row. |
| `note` | Reason for the class, in our words. |
