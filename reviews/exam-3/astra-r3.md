# Practice Exam 3 · Astra round 3

## Header

**Decision — Astra clears this build at 100.** The only outstanding finding, `astra-r1-13`, is fixed. The intended numeric order is now enforced. The student still sees the same four packets and the same unique answer.

| Field | Value |
| --- | --- |
| Exam, stage and round | exam-3 · astra · 3 |
| Reviewer model and date | gpt-6.3-astra · 2026-12-19 |
| Frozen commit | `579f5627eef52434f230572029ab74685a0afa69` |
| Exam hash | `42170842a1880b2d2b096c465348382265189e436f2b1547ca2ee1e82c6990bf` |
| Prior Astra exam hash | `46e901a8b3c768943e8a0c0dc668b4aabb45246d69b9ae92fa3cc7645036f88a` |
| Scope | Changed · `exam-3-q15` only · no new, changed or removed pages |
| Coverage | One new blind solve and 60 matching Astra solves, including the FRQ. All 67 pages carried. Whole exam reread for C5, C7 and C9. |

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 15 | exam-3-q15 | 15f731f60b53 | A | A | yes | agree | — |

**Blind solve.** I read the public Section I booklet, including the image of page 5, before opening any authored question, blueprint, answer, verification result or prior report. Every request is inbound TCP on port 443 to 10.53.7.5. All sources start with 10.53.6. Rule 2 allows 40 through 57, so A starts at its lower endpoint. B and C are 58 and 85, the two inclusive limits of deny rule 3. D begins deny rule 5 at 100. No choice lies in the other permitted range, 86–99. A is the only possible listed request.

**Blind objections and disposition.** The lost field does not identify a unique host in the network. The question asks which *listed packet could* have passed, so the other hosts create no tie. Each candidate matches exactly one rule. Order of precedence and the default action are immaterial. Both B and D overextend an allowance by one address, but they test different intervals. C errs on the other side of the second interval. These are plausible boundary errors and the printed inclusivity resolves each one. D's extra digit cannot select A. The remaining question about enforcement was reserved for the post-solve check below. No missing information or substantive objection remains.

I froze the solve and objections at **2026-12-19T14:43:28Z**. At **14:43:34Z** I bound them to the blank bundle row and input digests. I rechecked the following hashes without revising the solve.

| Frozen evidence | SHA-256 |
| --- | --- |
| `build/astra-r3/solve-table.yaml` | `6bbfee322ae119d7bf77012e1be3f3bcd7287cf336a1a68c659b39c18f67a848` |
| `build/astra-r3/objections.md` | `84187d3f0c9bda75391d866eaa0e270886fc0086edc24fee81522ab5105ce365` |
| `build/astra-r3/blind.sha256` | `830e7722c9d9cf9774613033dc9e1ebfd5107f71d70fbae8e3e89840f33e711b` |
| `build/astra-r3/freeze.txt` | `5d07f563bb61fafed1f9c7be83fc7e203cc780494588581565fb0b0a906c5edc` |
| Public `section-i.pdf` | `98161b2bfc831ac7b1ad762188565215008876173ab8aeb6b25fc8585acf6233` |
| Blank bundle table | `ba9961269be8464a795a08b59e9ba5c9a594b2227245e5c20f1da69ef3180cdb` |
| `verified-scope.json` | `2c31ed654b8e66bb902287a666afcaf58345415811515c125ad57df31032742f` |

P34 carries the unchanged FRQ, including the 14 Astra R2 subpart responses and their before/after scores. No new written response was in scope.

## Scores

| Criterion | Score | Findings lowering this score |
| --- | ---: | --- |
| C1 · Item correctness | 100 | — |
| C2 · Framework alignment and calibration | 100 | — |
| C3 · Distractor quality and answer spotting | 100 | — |
| C4 · Novelty and leakage | 100 | — |
| C5 · Whole-exam construction | 100 | — |
| C6 · FRQ and scoring guidelines | 100 | — |
| C7 · Diversity inside the exam | 100 | — |
| C8 · Presentation | 100 | — |
| C9 · Other findings | 100 | — |
| Overall · Minimum of C1–C9 | 100 | — |

## Findings

### astra-r1-13 · Q15 packet order

**C3 · minor · open → fixed · deduction 1 → 0 this round.** R1 deducted two points under rules 3.6–3.7 for a scrambled numeric field. R2 restored the displayed order and planned A, meeting 3.7. Its remaining one-point objection under 3.6 was that both records still permitted a shuffle.

I opened Section I p. 5, answer key p. 1, explanations p. 4, `exams/exam-3/items/q15.yaml` (options, evidence, key and order), `blueprints/exam-3.yaml` slot 15, the packet contract in `docs/contracts.md` and the parser and checks in `tools/apcy/drafted.py`. The item is now `fixed`, the slot is `natural-numeric` and the planned and actual keys are A. The packet fields held constant agree. The code converts the source address to its numeric value, so 100 follows 85. The full sequence is 40, 58, 85, 100.

| Test on scratch data | Observed result |
| --- | --- |
| Complete authored form with the actual blueprint | `apcy keys check --complete` passed. |
| Swap B and C with their evidence and tags, leaving A and the key grid intact | 40, 85, 58, 100 produced exactly one error at `exam-3-q15`, “numbers ascending from A to D”. |
| Run the complete key checker on all permutations with the slot and key held fixed | Only ABCD passed. Each of the other 23 failed the numeric ordering test. |
| Duplicate source, missing destination, or one change to direction, protocol, port or destination | The checker rejected each control. |

The scratch test isolates the ordering rule from the planned key. The student page and the authoring constraints now agree. Logs are in `build/astra-r3/order.log` and `permutations.log`.

No new finding or dispute. The withdrawals of `astra-r1-01` and `astra-r1-02` stand. Q21 C does cover both owners within budget. S6 row 2 is the export request, and row 3 concerns status. These were earlier reviewer errors. The fourteen other findings fixed in R2 remain closed. Only the outstanding id receives a status update below.

## Coverage

### Scope and hashes

I read the review brief and verified scope first. After the freeze I used only the two earlier Astra reports in `reviews/exam-3` for review history. Their embedded rounds supply 61 initial solves and 17 refreshed solves. Selecting the latest full solve per id and comparing all 64 digits left just Q15 unmatched, as in the supplied scope and next output. Forty-four R1 MCQs and fifteen R2 MCQs plus the R2 FRQ carry. Replacing only `option_order` by `free` in memory exactly reconstructed both the R2 Q15 hash and the R2 exam hash. All four compiled records and four figures compared byte for byte with a fresh scratch compilation.

| Record | SHA-256 |
| --- | --- |
| R2 Q15 | `344d93875cca683a8c07f8c8e4257fd07887cf90f2d5f16aef12ed037d886352` |
| R3 Q15 | `15f731f60b532f7b2f858589fc447c94fa93d0bb9ed19c05f622c3bd506bf03b` |
| FRQ | `58e39514a8a6c7afedaaa1296134c577770ca3351fc06f8db7c5bf84b57d3f61` |
| Manifest | `9e2d04a35fd4afef8c36a3ffcca1802d85c269ad5e508c995f4f812507b8e3ed` |
| Compiler `hashes.json` | `915bf94da207aa4b70859d57c2f583b307a1060b19bd5f05603059f1eff81f89` |
| PDF inventory `out/SHA256SUMS`, R2 and R3 | `e93c09d8178a5465b1ce98eda7a27da901e3ae2464b6cc14e8e7a34ab7125b79` |
| `pages.json` | `1ec42f939ae899368e28e272483e6f8e6e4396a43e4ca1486d92f4167eca6b55` |
| Review brief | `ddc09a4708754c76dd16d561d0c0ddb4e84121534f96fc376837e4b983eddd27` |

### C1–C3 · Correctness, alignment and answer spotting

The key, explanation and four option evidence lines agree with the blind calculation. A second calculation on the authored inclusive intervals returned rule numbers 2, 3, 3 and 5 and verdicts allow, deny, deny and deny. The declared `firewall.packet-allowed` recipe is appropriate. The fresh verification passed 15 computed items and listed 45 conceptual items. The earlier full solves and checks of whether a recipe applies carry for the unchanged items.

The wall log lists the clean framework, skills, boundaries, calibration and format files as certified at `13f1685`. Under Unit 3, topic 3.4, LO 3.4.B and taught EK 3.4.B.3, the decision depends on applying the action of a matching rule to traffic. Without that connection, comparing endpoint values cannot identify the allowed source. Skill 2.C asks for an assessment of what a safeguard changes. Here the student works back from the effect of the filter to a request it admits. The five rows match the six fields and grammar of `firewall_network`. The ranges are supplied. No subnet calculation, outside convention, vendor command, AI output or deeper protocol knowledge is needed.

The 60 words in the stem and options plus five densely spaced intervals fit the profile. The inverse task and one-address differences justify the hard application slot and 95-second allowance, though a quick reader could finish sooner. The item has one table, no AI support, no calibration anchor, no judgment call and no runner-up. The three misconception tags correspond to extending the first permit, rounding up to the next permit and extending the second permit. All options have eight words and the same grammatical frame. Their character counts are 49, 49, 49 and 50. Across all 60 items the key is uniquely longest by characters at Q20, Q42 and Q59 and tied for longest at 20 others. It is uniquely longest by word count at Q3, Q5 and Q42. Length gives no reliable selection rule.

### C4 · Novelty, leakage and affected comparisons

I read both duplicate and leak reports for the regular and cross-bank runs. They covered 385 MCQs including drills, 70 FRQ parts, 85 × 370 drill comparisons and 112 × 370 guide comparisons. No failed, waived or reported pair and no leak candidate appeared. Against the clean avoid list, the nearest entry is Q04, which changes precedence by swapping overlapping rules. Q15 reconstructs a source using disjoint ranges without editing the table. Its original designation, music-library scenario and inverse inference from a table row are accurate.

I compared the actual 3.4.B decisions with names, addresses, numbers and letter positions removed. These are the affected cells, not a batch score.

| Form | Decision and evidence | Shape / evidence / direction |
| --- | --- | --- |
| 1 · Q33 | Decide which service request may leave a known host using the route rules, protocol and default denial. | apply-rule / table-row / forward |
| 2 · Q54 | Find traffic still permitted after a broader denial was added. Two earlier rules and overlaps determine the outcome. | predict / config-setting / consequence |
| 3 · Q15 | Recover a possible missing source from an allow and disjoint inclusive intervals. | infer / table-row / inverse |
| 4 | No 3.4.B item or written part. | — |
| 5 · Q30 | Given a packet, identify both matching rules and which takes precedence. | evaluate / config-setting / forward |

All six MCQ pairs differ on at least two dimensions. The closest comparison is Exam 2. There the same source can fall under competing actions, so ignoring order changes the outcome. Here each source hits one row. No written part on the five forms has this LO. The FRQ hash and source mapping for Exam 3 carry without a changed batch row.

Within the paper, Q13 asks about reachability, Q31 about a path around a perimeter, Q39 about the device and scope of a local rule, Q58 about placement and E about direction, protocol, evidence of delivery and port. None supplies the music library intervals or the missing source. The same library in Q27 concerns credentials and privacy. An allowed network request says nothing about satisfying the separate login challenge. Neither section gives away the other's answers.

### C5 · Construction and pacing

The manifest, public directions, answer sheet, keys and worksheet agree on 60 four-choice questions in 80 minutes, a 10-minute break and one 50-minute written question. Weights are 70% and 30%. The worksheet uses 70/60 and 30/14 per raw point, producing 0%, 62.45% for 37 and 9, and 100% at the printed endpoints. There is no cutoff claim. R6 governs the practice allocations and R3 the written split. These are design assumptions.

| Recount | Result |
| --- | --- |
| Units 1–5 | 6 / 10 / 14 / 14 / 16. All 24 topics occur one to five times. |
| Skill categories 1–3 | 18 / 23 / 19 as planned. A–D counts are 6/6/3/3, 8/4/6/5 and 8/3/4/4. |
| Sets and exhibits | 44 standalone and 16 set members. 13 logs, 10 configuration tables, 8 messages or documents, 5 command outputs, 4 figures and 20 stem-only. AI output review at Q23, Q42, Q43 and Q45. |
| Demand and difficulty | 20 each recognition, application and judgment in the plan. 16 easy, 29 medium and 15 hard. First eight easy or medium. Hard counts by quarter are 3/3/5/4. |
| Load | 6,123 words with each shared source counted once. Stems and options average 69.83. The prose bulletins use 142 and 134 words. The 177-word entrance exhibit is a numbered log with a short introduction. |
| Time | Quarters take 965, 964, 1,076 and 1,011 estimated seconds. Total 4,016 seconds leaves 13 minutes 4 seconds for checking or slower reading. |

I traced the key grid `DAACBDDCDA DDABABCCCB CAADADCBAC CBDCBBCADD BDCCACBCDB BDAABDBAAB` to all 60 planned positions. Each letter occurs 15 times. Only Q17–19 runs to three, with no longer run, prohibited period of 2–6 or single-letter set. The new fixed group Q15, Q40, Q48 and Q51 uses A, D, C and B.

Across forms the reading loads are 5,956 / 6,064 / 6,123 / 6,467 / 6,637. All fall within 8% of 6,249.4. Difficulty means of 1.9833 / 2 / 1.9833 / 2.0167 / 2.0167 meet the tolerance around 2. Exam 3 differs from forms 1, 2, 4 and 5 at 47, 44, 44 and 45 key positions. All five set layouts differ. The densest quarter couples the entrance log to the triage memo, but the short prompts and shared reading keep the time plausible. Section II permits about ten minutes for reading and close to three minutes per response thereafter. These estimates lack student timing trials.

### C6 · Written question

The unchanged Astra R2 solve earned 14/14 before and after comparison. I reread all sources, prompts, earn and no-earn examples, models and scorer notes. The workstation, two tables followed by two logs, one table and one log, and all 14 part identifiers, verbs, skill letters, objectives and source references match the blueprint and matrix. Categories 2 and 3 alone appear. The 2/2/3/3/4 split follows R3. These are carry checks on the existing response.

| Part | Evidence and scoring boundary |
| --- | --- |
| A · 2 | S1 rows 1–2 require name and build together. S3 rows 9–12 link the unapproved installation to the overwrite. Blocking that harm can be scored independently of the approval answer. |
| B · 2 | S4 rows 4, 5, 7, 8, 10 and 11 cover six accounts in ten seconds. Row 14 confirms the common guess. The prior five-distinct-users-in-15-seconds rule fires at 09:24:19 and ignores single-user retries without needing the audit. |
| C · 3 | S1 row 2 and S3 rows 8–12 connect the apparent preview to damage. Row 16 shows disclosure by spool after row 14, distinct from the earlier overwrite. The scan in row 7 predates installation in row 9. |
| D · 3 | S1 row 3 and S2 row 1 require direct execution as owner. All three classes initially lack execute. On a scratch file `chmod u+x render.sh` changed 640 to 740. Group read remained, group write stayed absent. The minimum-change comparison stands even after an incorrect command. |
| E · 4 | S5 rule 1 misses outbound S6 row 2. Rule 4 permits it without proving delivery. A narrow TCP 4700 block preserves UDP status under rule 2, while ALL would block status. TCP 4740 in S6 row 4 still reaches rule 3. The prompts specify each independent comparison. |

### C7 · Within-form diversity

I grouped all 60 items by LO, shape, evidence, direction, scenario and misconception, and compared their keys. The scratch tables `shape.tsv` and `groups.tsv` retain the individual rows. There are 59 LOs, 13 task shapes, 12 evidence kinds, 49 scenarios and 179 distinct misconception tags. The 25 forward, 14 inverse, 11 remedy and 10 consequence decisions do different work even when they use the same nouns. The only repeated LO, 4.4.C, asks about processor contention at Q1 and rates, detector identity and likely misses at Q12.

I read each shared source with its members separately, then together. The evidence needed for each answer remains available when adjacent questions are covered.

| Set and keys | Independent decisions |
| --- | --- |
| Q19–21 · CBC | Predict group permissions, identify an active account with write rights and budget for transfer coverage by owner. |
| Q27–29 · CBA | Compare likelihood and harm, distinguish expired approval from a live session and identify a fabricated pretext. |
| Q34–36 · CBB | Track one coat over time, classify entry by awareness and prevent multiple passages per scan. |
| Q42–45 · DCCA | Prioritize events, preserve valid punctuation, distinguish type from range and reassess an alert after delay. |
| Q50–52 · BBD | Separate discovery from frame protection, compare observed network names and interpret a directory exposure. |

Q37–38 both mention cue.txt, but selecting the correct approved baseline differs from selecting the output for the right file and algorithm. Q55–57 move from a path diagram to a two-year budget and then a time-constrained comparison within a family. I checked the run of B answers among table items, including Q50–51. It spans independent decisions and the scanner question in the same set takes D. Neither the common exhibit nor the recurring “which” wording reliably selects a letter. No interchangeable set, sustained run of identical work or repeat decision emerged.

### C8 · Documents and page coverage

I reread the layout text of every page of all seven documents, including both sections, instructions, choices, all exhibits, subparts, all key and explanation entries, all scoring examples and notes, and the worksheet. I reproduced the 67 independent layout-text digests from the bundle PDFs with `pdftotext -layout -eol unix`. Each document, page and SHA-256 triple equals the current build and Astra R2. The qualification inventory covers the seven PDFs, 67 page images and two JSON files. I verified all 76 checksums and the inventory digest against the R2 digest. This also checks for layout changes that text equality alone would miss.

| Document | Full range reread and visual coverage carried | New / changed / removed |
| --- | --- | --- |
| Section I | 1–22 | 0 / 0 / 0 |
| Section II | 1–18 | 0 / 0 / 0 |
| Answer sheet | 1 | 0 / 0 / 0 |
| Answer key | 1–2 | 0 / 0 / 0 |
| Explanations | 1–16 | 0 / 0 / 0 |
| Scoring guidelines | 1–7 | 0 / 0 / 0 |
| Score worksheet | 1 | 0 / 0 / 0 |

P33–34 carry 35 pages whose coverage dates to R1 and 32 inspected in R2. I also visually spot-checked Section I p. 5, explanations p. 4 and scoring guidelines p. 5. The packet table keeps endpoints and verdicts aligned. The four option lines and their rationales are complete. The extracted “Scorer noteGrade” is visibly spaced in the rendered guidelines. The 60 answer rows, continuation at Q52, four figure descriptions, source numbers and one response page per subpart remain consistent. No printing or assistive technology trial was performed.

### C9 · Reproduction and limits

I reviewed both READMEs. The root recount passed with five unit guides, 85 topic drill items, 24 topic and 100 generated worksheets, 300 exam MCQs, five FRQs, five print manifests and zero released exams. The Exam 3 recount matched the advertised totals, distributions and three hashes. The supplied build evidence and logs cover commands requiring the clean build environment. I rehashed the three logs identified by `build-evidence.json`.

| Evidence | Result |
| --- | --- |
| Locked sync, guard, setup and check in the supplied clean run | Guard and Ruff passed. 4,773 tests passed and 27 were skipped. Registered gates passed, including framework, FRQ, registry, safety, style, duplicates, blueprints and the existing five-ledger check. The three length warnings were confined to verification fixtures. |
| Supplied exam and offline logs | Validate, verify, complete conformance, keys, compile and compile check passed. The README rewrite check left a clean tree and its seven tests passed. A4 qualification recorded 42 passing checks and no failures. |
| Supplied pilot and fixture logs | Exam 1 compile, render and both checks passed. The synthetic fixture release built and checked with 173 archive members and 172 PDFs, comprising 35 exam PDFs, 136 study PDFs and one combined key. No desktop files were included. |
| Independent frozen checks | I reran Exam 3 validation, verification, FRQ check, compilation and README counts. I ran blueprint check, complete conformance and keys over all five forms, duplicate and leak checks including cross-bank comparisons, packet controls, qualification hashes and the council build reader. FRQ check reported five computed and nine judgment-only criteria. |

Question records expose only numbers, identifiers, layout, stimuli, stems and choices in the compiled Section I questions. The Section II parts expose only part, subpart, verb, prompt and points. Keys, alignments, explanations and scoring are separate under `answers`. The public bundle contains the two booklets and answer sheet, with review PDFs under `sealed/`. I reconciled all 60 printed key, skill, LO, topic and difficulty rows and all 60 explanation headings. Highreed and the private 10.53 addresses belong to the Exam 3 registry. The rest of the paper uses fictional organizations and inert evidence. Reading the logs and choosing safeguards require no live target, working credential or operational attack. I found no exposed solution or production note in the student materials.

**Limits and handling.** This is a changed-item clean review. I used the certified index as recorded in the frozen wall log and followed no source locator. Calibration rests on the limited clean profile. I made no outside originality comparison, fresh blind solve of unchanged questions, fresh visual pass over all 67 pages, or new batch decision. I relied on the supplied environment logs for setup, the full suite, fixture release and pilot. The exam README links an older dated print proof with 15 explanation pages. The current qualification and matching R2 coverage govern the 16-page booklet here.

After freezing my answers, one mistaken relative directory listing displayed names and file metadata one level above the assigned workspace. I opened and used no file there. Two mistargeted checksum paths failed. I recorded the correct brief and scope hashes in the timestamped freeze record before opening the prior reports. All review writes, including scratch copies and temporary files, stayed under `build/astra-r3/`. I used no live checkout, audit, external source, delegate or other stage's report. No input or ledger was edited.

## Ledger entry

The bare P36 round below is identical to `round.yaml`. It updates the one previously open finding and includes precisely the new solve and all 67 current page records. I validated the three Astra rounds in memory against the repository schema and council stage logic, using scratch copies for the report existence check. The staged result has no missing item, unresolved finding, pending whole-exam criterion or page difference. The report path names the requested destination. Publication and any live ledger change are outside this review.

```yaml
stage: astra
reviewer_model: gpt-6.3-astra
date: '2026-12-19'
exam_hash: 42170842a1880b2d2b096c465348382265189e436f2b1547ca2ee1e82c6990bf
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
  - id: exam-3-q15
    hash: 15f731f60b532f7b2f858589fc447c94fa93d0bb9ed19c05f622c3bd506bf03b
    full_solve: true
findings:
  - id: astra-r1-13
    status: fixed
    item: exam-3-q15
    criterion: "3"
    summary: Q15 fixes the source address order in the item and blueprint. Only the authored numeric sequence passes the key check.
report: reviews/exam-3/astra-r3.md
pages:
  - {document: section-i.pdf, page: 1, sha256: ce2a3044837d3d73b98b9f59b6fecc776f96b4c6f563c4e934bbdaa8eb465d09}
  - {document: section-i.pdf, page: 2, sha256: bdff9831086527d9254fdce7c99a31f9e326dc3711ed1d40bd914dca2c846e11}
  - {document: section-i.pdf, page: 3, sha256: df7bcbe166b77d81eb20ca0ea416b3b25fc34c9b56937985b7b25f6f29eb3260}
  - {document: section-i.pdf, page: 4, sha256: fcd6f231dc91783b8e54e47487d8fa22d7e15466635633b400bb34dfd0bdb7bf}
  - {document: section-i.pdf, page: 5, sha256: 61bc54f21c83a5def8eeb83a0c5644747cccb0272965845116f96c0a74616e6e}
  - {document: section-i.pdf, page: 6, sha256: 717d2908478f7b65ca994de4eca5c55a04afa6fdf07f30cb245214dac6046302}
  - {document: section-i.pdf, page: 7, sha256: 9b0a7006c1059e10a1844f425f91a2225891a0eaf8b1ef7e69bfa59f1c2ea914}
  - {document: section-i.pdf, page: 8, sha256: 311bb0102fe7fe5033f5aeae372eb7f14a6815ce10552a687c031291e1476b53}
  - {document: section-i.pdf, page: 9, sha256: a2e75c399a6bea46a49265130f990d1e2989578872182f3d677aefbe23b31321}
  - {document: section-i.pdf, page: 10, sha256: e93024f11a51f79612af6d09f6e869f079e61b16e24dbada721a4eef6a828ed6}
  - {document: section-i.pdf, page: 11, sha256: 04a87f259e2c8c67c1fe200a177be414615af59024151e024ffc2b1d7304020e}
  - {document: section-i.pdf, page: 12, sha256: 0fdf2a424110a3b07dfb06b61912869312d71a85da2bd7b9feb16cd389e15675}
  - {document: section-i.pdf, page: 13, sha256: 89377b360f3691cea6fd9bea60a3d3eff8b23a921a7758f63d1f4ed343adba6a}
  - {document: section-i.pdf, page: 14, sha256: 2c1492c80c78669d6ce20def3d53f23dd3a73ae4a924ca85d73d737ca2156cf3}
  - {document: section-i.pdf, page: 15, sha256: 654716bc1f3d7adc15507ad1e22e1f5caf1827e0d50861da0dcdd7d88327dd31}
  - {document: section-i.pdf, page: 16, sha256: 392d2cc7e0fc6e3b0f22ecb98d419edaf0ce3a6bd0726ceafe85f23a8caa1d85}
  - {document: section-i.pdf, page: 17, sha256: 8286e87df401998a27bfdb02f56d6ea8f55295de83651716f609dad67505169b}
  - {document: section-i.pdf, page: 18, sha256: cd30cf992d9a0575a4e2862d709155b89ba794d0f75d51ed009aae86bb228266}
  - {document: section-i.pdf, page: 19, sha256: d8a3cc48b0f3221b7be8179646d24718821ea6afff86d224d4a1455deb62ce42}
  - {document: section-i.pdf, page: 20, sha256: a7e8631ffa93efa18664a6111ee4a6ee380805ff748ad2a345bf4b513a8fb2ef}
  - {document: section-i.pdf, page: 21, sha256: 7ded4603d9006004ff7e0f43dc0c6be8347ab64f28f6bd6ff097e46e75981a16}
  - {document: section-i.pdf, page: 22, sha256: 61e974ae00977eecc96fe4a692b0264593370c815c747607997349e7d3d749a9}
  - {document: section-ii.pdf, page: 1, sha256: d3043f30f92a94f10916079323147cd8705531022e06693767757ff55f8abd00}
  - {document: section-ii.pdf, page: 2, sha256: 14e16b021520fd391506f31eaee7eecbd854929ac19af852e1446b430b425f26}
  - {document: section-ii.pdf, page: 3, sha256: ec39bd12b0a04120589754695080f2d7561da80521773b4246d8070cf2cc09e4}
  - {document: section-ii.pdf, page: 4, sha256: 2d487a88ea7a67520d6d4ac7966cf6a85e9e54070e6b47fb873d5b344cbc9940}
  - {document: section-ii.pdf, page: 5, sha256: da0141096aedf308a17c41272e65d9878d10e989debd923b9982c9a7eb9428f2}
  - {document: section-ii.pdf, page: 6, sha256: 951ffd005a2401a805e2fbbfed0e3a0afad1d298c5df3c267ed333f12f242e6f}
  - {document: section-ii.pdf, page: 7, sha256: 23d9b751b7b109b12f932f2ca16836d1534d31f417c3dce42cb64c150911e6da}
  - {document: section-ii.pdf, page: 8, sha256: 8450e05235c0b49f17df1ee06d36bccadab40e1a5b8619ae5dc19e5e56ddf2e4}
  - {document: section-ii.pdf, page: 9, sha256: 93e7ec9ad9d9b459a8e19c85a9ad367d3f6a3b9e676103d0bfb994fe0b2bf918}
  - {document: section-ii.pdf, page: 10, sha256: fc04093acc1c9b26176a1fb27b41465cc0bd1a86025dff0de28750a0753ab84c}
  - {document: section-ii.pdf, page: 11, sha256: 2f41ef37a263cc0d580bfe5cd7103519e9779218ae5c8d540e37a80bc9086f20}
  - {document: section-ii.pdf, page: 12, sha256: b700f336a4d32ce52117cbf12d462746d591246b2698b56adea4a38d7eb33f8a}
  - {document: section-ii.pdf, page: 13, sha256: 8ed85cfdc02affaa78cec1ae9860979dd499388ec2be63a92a7df220b10511be}
  - {document: section-ii.pdf, page: 14, sha256: 3b2f9c55c3f2ef1f65df24f992cf62160f5d93da8a8bb3f7d2592a6616d4121b}
  - {document: section-ii.pdf, page: 15, sha256: 9fde9e580f3e66c239e381e8dcedaa0b416e94b1a43a8db3f99df057d1bf49b6}
  - {document: section-ii.pdf, page: 16, sha256: 72ec0775e76dbf0dedfc44f83c967bd31a5116d4e06b62beda6fe7faee216403}
  - {document: section-ii.pdf, page: 17, sha256: b9c79a272199933bf2f6b835c505b57c785b30bc2b2551d2ba668c692efd1ea0}
  - {document: section-ii.pdf, page: 18, sha256: 2fcf9141d262907432ced993fec28e7cea10bef8c6c5e1a91730a1a19c22e9be}
  - {document: answer-sheet.pdf, page: 1, sha256: 066c7524e1bf0f21cc8f8da3a0f057422a64d06bd7b2590fede445153d9d5335}
  - {document: answer-key.pdf, page: 1, sha256: a6014d21073ce9c09e6884998b8fd7f632bcfa7e5e58f3d548dda5f035c97398}
  - {document: answer-key.pdf, page: 2, sha256: b817330089cfac263761346002dec10b76eee4a9c6a498702c52d676f8cd559c}
  - {document: explanations.pdf, page: 1, sha256: 0f92fcb554dc1839b2a095607fe069c655d1d83888df821bfe49084a6a7f0313}
  - {document: explanations.pdf, page: 2, sha256: f3bfb8708b91d445c3de0c66b191d5e497765073160fcecac8afeefdeb751950}
  - {document: explanations.pdf, page: 3, sha256: 6c144e6c1ccca0119e450a2eff1226f621b2d81369e5a7fea66ed31bf0791edb}
  - {document: explanations.pdf, page: 4, sha256: 8078229bea4c15cda6c6e20d1f528492c0056e7beab49f68b6ea4ff4260b1dd3}
  - {document: explanations.pdf, page: 5, sha256: 2ecfdf19052d43b497aec2de5fbffe3fc5694acfb243eed48a1f0a99c7200c24}
  - {document: explanations.pdf, page: 6, sha256: b2815e456d8b239ff06df77ef38a72c7b8c3e1657d567a953a123ffccaf3db71}
  - {document: explanations.pdf, page: 7, sha256: 984d64b3568a2e58958ac7c1741558cf752fcb84035616542b30627d578ea74f}
  - {document: explanations.pdf, page: 8, sha256: a29cf38a8b06da0bdc9a237b025aa43d9f5094e74298ccb3836ba17a6d6e160c}
  - {document: explanations.pdf, page: 9, sha256: d42b4ae2fba55032204385aafb769f3f68b9432f77aec1ff2c0feba8f520e1c2}
  - {document: explanations.pdf, page: 10, sha256: c8891b51898cee1fd7a4c1f87e3d207e15597389bb10f5f3e60d21c1f55600dc}
  - {document: explanations.pdf, page: 11, sha256: d7391d7f37993ebffc5e1db422554d37cfdcff059b61916b5ef155313b8ac08e}
  - {document: explanations.pdf, page: 12, sha256: 1b49e167dc798d2468d87d06d967a27085693a922115434934787444dd5baab2}
  - {document: explanations.pdf, page: 13, sha256: e1d631eecebed9c2c53c809b75a3c711cb8590aba7711f8224e16b15a73b94c7}
  - {document: explanations.pdf, page: 14, sha256: 6be5c2553fa3fe2d8557f810c5b282ef4cc2d4d00804f18026419fbfc805d28f}
  - {document: explanations.pdf, page: 15, sha256: 4e322234405f31e23aa88452b91b7d879b44671f4674bffffb3ca90efe2e270b}
  - {document: explanations.pdf, page: 16, sha256: 45d5d63dc2911c5b42ab59805b22e3997c597df6919ed18ef0a86f760c1a030d}
  - {document: scoring-guidelines.pdf, page: 1, sha256: 0bb572cdcabcc998d5a85993f01c99ed1f2e74b0c63f5b1523702535ef2dd2c5}
  - {document: scoring-guidelines.pdf, page: 2, sha256: ea43d4a903f1cbf01f86d981757720137814bb589bfdbca4dca52bf6eb36ffa3}
  - {document: scoring-guidelines.pdf, page: 3, sha256: ae8ba4fe3e3dd057bf6aee79ee63c158c463c4dad490712dd30a7893fedb8087}
  - {document: scoring-guidelines.pdf, page: 4, sha256: c666e59c6909fbf346501b1f7a11bbbdd4630ee07dd9f32d3613e26106c4675d}
  - {document: scoring-guidelines.pdf, page: 5, sha256: a36933653021cd2dcfa69dbbc7286125e1811f64bfc9713d4ad160d251f473b1}
  - {document: scoring-guidelines.pdf, page: 6, sha256: 6b60b9c08cf8f6466b725529c969fc77ea5248f1e60c0cb454a2716c3cb1bc96}
  - {document: scoring-guidelines.pdf, page: 7, sha256: 4e65d012e1b2f673e97fa30337c556c2f0a5c85147f87b2d86cd356d7a7c2d2f}
  - {document: score-worksheet.pdf, page: 1, sha256: 36e431f874707593a5d4d0eda431e8c36789479d77f4d6fcf9243dc734fe6b1b}
```
