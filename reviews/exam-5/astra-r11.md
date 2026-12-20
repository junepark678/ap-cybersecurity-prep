# Practice Exam 5 · Astra round 11

Reviewer `gpt-6.3-astra` · 2026-12-20 · issue #320 · ROOM-CLEAN

Reviewed commit `55c6cbddbd9ebe3d1783105fb44a436f94016a0e`

Exam hash `a63b60d71a5bcdce5658d1ca5658d08ab6f1af38ffdbf67b64a8157b2c31f8b9`

**Changed scope under R16.** `council next exam-5` assigned Astra the entire `frq`, Section II pages 2 and 6–9 and scoring guidelines pages 1–3. No pages were removed. I reread the whole form for C5, C7 and C9.

## Solve table

I worked from the Astra booklet and saved all 14 responses, reasons and provisional points in `solve-table.yaml` before opening the sealed materials, records, plans, drafter summary, reports or ledger. The saved file's SHA-256 is `9380c5eb04d2c5ac2d885fda2fcbd71ab8dc9e8578594ee34c8eb9518202576a`. All 60 Section I item hashes match round 10 and have earlier full Astra solves under P34.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| II | frq | 4887663e9dcf | A–E below, 14/14 | 14/14 | yes | flawed | astra-r11-01, astra-r11-02 |

| Part | My response and decisive evidence | Before | After |
|---|---|---:|---:|
| A | Application evidence and controls | 4/4 | 4/4 |
| A(i) | Likely false alarm. S2 rows 5–7 show four digits, lowercase letters and a missing hyphen in variants of the accepted row 9 number. | 1/1 | 1/1 |
| A(ii) | Suspected SQL injection. In S2 row 11, TF-20418 ends with the fifth digit required by S1 row 2. WHERE follows the complete number. | 1/1 | 1/1 |
| A(iii) | Have stockwatch flag any rejected lookup with a suffix. S2 row 2 qualifies. Every bayops lookup stops before a query, so none could return the decoy. | 1/1 | 1/1 |
| A(iv) | S1 row 3 allows quantity updates to existing rows. A changed query could still act within that permission. The check kept the extra FROM in S2 row 10 out of query construction. | 1/1 | 1/1 |
| B | Incident evidence and recovery | 3/3 | 3/3 |
| B(i) | Precomputed lookup, called a rainbow table attack in the index. S3 rows 1 and 3–5 tie the five matches to the unchanged November 21 index, already present before the November 30 copy. | 1/1 | 1/1 |
| B(ii) | Reset all eight before restoring access. The three unmatched records were also exposed. The two December 11 accounts were absent. November 15 to December 9 is only 24 days, so normal 90-day expiry misses the next day's reopening. | 1/1 | 1/1 |
| B(iii) | Different digests expected. The old equal-password test in S3 row 7 had equal inputs. The distinct salts in row 8 now change the inputs. | 1/1 | 1/1 |
| C | Incoming service policy | 2/2 | 2/2 |
| C(i) | S6 rows 1, 2 and 4 hit S5 rule 5. The source 10.55.4.21 excludes 1, 2 and 4. TCP excludes ICMP rule 3. The final deny covers the destination and port. | 1/1 | 1/1 |
| C(ii) | Immediately before rule 5, allow inbound TCP from 10.55.4.21 alone to 10.55.2.10 port 8443. Printers, UDP and other services remain outside this exception. | 1/1 | 1/1 |
| D | Worksheet permissions | 3/3 | 3/3 |
| D(i) | S4 row 1 has mode 640. Stock lacks write under S1 row 7. Owner and others already comply. | 1/1 | 1/1 |
| D(ii) | `chmod 660 orders.csv` gives owner and group read plus write and others nothing. | 1/1 | 1/1 |
| D(iii) | Stockclerk is neither floorlead nor on the stock roster. The others class has no access under the required policy. | 1/1 | 1/1 |
| E | Application and host access | 2/2 | 2/2 |
| E(i) | Role-based access control. S1 rows 4–5 assign operations by job and one job to each account. | 1/1 | 1/1 |
| E(ii) | Moving bayops from auditor to stock lead enables quantity corrections. The transfer alone leaves bayops in stock with the same read-only rights in S4 row 1. | 1/1 | 1/1 |
| Total | One binary point per subpart | 14/14 | 14/14 |

## Scores

| Criterion | Score | Findings lowering score |
|---|---:|---|
| 1 · Item correctness | 100 | – |
| 2 · Framework alignment and calibration | 100 | – |
| 3 · Distractor quality and answer spotting | 100 | – |
| 4 · Novelty and leakage | 100 | – |
| 5 · Whole-exam construction | 100 | – |
| 6 · FRQ and scoring guidelines | 94 | astra-r11-01, astra-r11-02 |
| 7 · Diversity inside the exam | 100 | – |
| 8 · Presentation | 100 | – |
| 9 · Other findings | 100 | – |
| Overall | 94 | Minimum at C6 |

## Findings

There were no open or disputed Astra findings from earlier rounds. No earlier status changed.

### astra-r11-01 · A(i) allows inconsistent credit for the accepted lookup alone

**C6 · minor · −2 · open · rule 4.11.** I compared [A(i)'s prompt, earn rule, no-earn rule and note](../../exams/exam-5/frq.yaml#L234) with Section II pages 2 and 6 and scoring guidelines page 1. The prompt and `a-i-false-alarm` require content from rejected entries. The note at lines 279–283 lists the corrected lookup in row 9 alone as one sufficient reason. Row 9 is accepted.

Consider “False alarm. Floorlead corrected the number to TF-09072 in row 9.” That gives the correction the note accepts, yet says nothing about the content of any rejection. Under `a-i-no-content` it can earn zero. The printed examples and model all make the intended distinction, so the ambiguity is confined to the scorer note.

**Candidate fix.** Allow row 9 as support when the response connects it to a feature of the rejected entries, such as a missing digit or hyphen. Say that a later accepted lookup alone is insufficient.

### astra-r11-02 · A(iii) does not check the student's triggering row

**C6 · major · −4 · open · rule 4.11.** I opened [A(iii), lines 354–410](../../exams/exam-5/frq.yaml#L354), Section II pages 2 and 8 and scoring guidelines page 2. The prompt requires a trigger **and an S2 row that would set it off**. The earn rule tests whether some bayops row would fire the trigger. Neither `a-iii-unsupported` nor the note requires the response to identify a matching row. Both credit examples do supply one.

For example, “Use stockwatch for three rejections by one account within 30 minutes. Row 4 triggers it. The decoy stays silent because all bayops requests stopped before a query.” Row 4 is only the second rejection. Row 10 is the third, 26 minutes 47 seconds after row 2. The trigger works and the decoy explanation is correct, so this satisfies the written earn rule even with a wrong row. Omitting the row also satisfies it. This can award the entire point despite a demonstrably incorrect reading of the log.

**Candidate fix.** Require a correct matching bayops entry in the earn rule, by row number or an unambiguous description. Add a missing or mismatched entry to the no-earn rule. Keep the existing flexibility on the trigger and independence from A(i) and A(ii).

## Coverage

### Correctness, alignment and grading

I compared the full FRQ record and printed sources with the prompts, every cited row, 14 model answers, 28 earn examples, 28 no-earn examples and scorer notes. My answers earn every point. The examples fall on their stated sides. The two findings concern other borderline responses. No solution requires credit from a previous part.

- S2 rows 5–7 span 141 seconds. The row 8 alert coincides with the third rejection. The other account's successive gaps are 805, 802 and 866 seconds. Its first three rejections fit the longer example window. No bayops request made it to a query. The format filter and the login's rights address different risks. The model's comparison is between those two controls.
- In S3, five recovered plus three unmatched accounts exhaust the copied roster. Reopening is 25 days after the last password change. A reset before normal access at next sign-in fits. Naming only five accounts fails the exposure test. The salt comparison depends on the two test accounts alone.
- Tracing S6 rows 1–11 yields S5 rule numbers 5, 5, 5, 5, 5, 1, 5, 5, 2, 4, 5. Only rows 1, 2 and 4 change under the single terminal exception. Any insertion before the final deny works. A wider range changes other traffic. S4 lists modes 640, 644 and 750 consistently. Adding group write to the first yields 660. The symbolic examples preserve the other classes, while 664 grants outsiders read and 620 loses group read. D(iii) uses the required state. E(ii) asks about a transfer alone.
- The two FRQ hooks check C(i)'s verdict and D(ii)'s resulting mode. The remaining twelve require evaluating evidence, interpreting a policy, proposing a change or giving a reason beyond those hooks. The trace and mode above were computed from the booklet before comparison.
- The clean framework, skills, scope boundaries, calibration and format match certified commit `13f168582f370567c35e911fc40006091c6ee1d0`. A(i) and A(ii) apply 3.D and 5.6.E to exclude a spurious alert and identify the supported suspicion from field contents. A(iii) uses 3.B, 5.6.A and 5.6.C.3 to select monitoring given a decoy's blind spot. A(iv) uses 2.B, 5.5.B and 5.2.C to justify retaining complementary controls. B uses 4.2.A/B/D and 4.4.D.1, C uses 4.3.D, D uses 5.2.D and E uses 5.2.C. The six assessed skills and eleven objectives match the union. Address ranges, log fields and decoy behavior are provided. The system log, firewall log and listings fit the certified formats.

### Novelty, leakage and diversity

I read both generated reports. Across 385 items and 70 FRQ parts, there were zero failures, waivers, reported pairs or leak candidates. The calibration avoid list's FRQ device and attack combination is absent. The article-based MCQ entries do not duplicate the policy and log comparison. I compared the changed decisions with the overlapping objectives across the five forms and checked the FRQ matrix.

| Objective | Closest checks and distinctions |
|---|---|
| 5.6.E | Exam 2 Q29 supplies the suspected attack and asks which submitted field contains an indicator, separating templates from submissions. Here A(i) evaluates a count alert and A(ii) infers the attack and locates added text. Exam 1 Q04, Exam 3 Q17, Exam 4 Q16 and this form's Q29 use URL length, paths, script evidence and the limits of a cookie report. |
| 5.6.A and 5.6.C | Q59 distinguishes a preview from a listing and identifies the unused file. A(iii) instead needs a working alert before any database access. Q44 concerns the next scheduled check. Exam 1 Q53 predicts two monitor outcomes after a copy, Exam 2 Q45 asks why decoy access matters and Exam 4 Q05 checks notification times. |
| 5.5.B and 5.2.C | Q57 locates and specifies a field check. Q60 records a time-based refusal. A(iv) asks which permitted change remains a risk if a layer is removed. Exam 1 Q56, Exam 3 Q43 and Exam 4 Q41 ask about a check's purpose, an editing proposal and the result of rejection. E distinguishes job assignments from host rights. |

Q11 concerns the retired setup explicitly separated in S1. Q58 interprets an AI score and supplies no diagnosis of floorlead. Q31, Q32, Q37 and Q41 require different reasoning from the S3 incident. Q45 reads the writer class on another file and Q50 narrows two existing rules. Across the five plans the device, incident variants, firewall failure and permission task remain distinct. Exam 4 has 3/4/2/2/3 and different source assignments. Exams 1–3 have the R3 split of 2/2/3/3/4.

I read Section I pages 1–21 and Section II pages 1–19 in full. I compared all five sets item by item and as groups. Q18–20 cover review qualifications, browser reliance and release testing. Q26–28 separate network membership, alert interpretation and baseline selection. Q35–38 cover submitted information, enrollment, account exposure and urgency. Q43–45 separate the change interval, deadline and file class. Q49–51 ask about device authority, service filters and detector capacity. Each can be answered without its neighbors.

Grouping the 60 MCQs yielded 60 LOs, 14 task shapes, 11 evidence kinds, four directions, 49 scenarios and 180 distinct misconception tags. Only the sets repeat scenarios. Q9–11 alternate impact, motive and service exposure despite the shared comparison shape. The only triple key, A at Q29–31, spans evidence limits, rule coverage and a counting condition. Only Q26, Q31 and Q49 have uniquely longest keys. No changed MCQ distractors or content-based key pattern emerged.

### Whole-exam construction

I reconciled the manifest, blueprint and matrix, booklets, answer sheet, two key pages, compiled CSV and worksheet. The schedule is 60 four-choice items in 80 minutes, a 10-minute break and one device question in 50 minutes. The worksheet applies 70/60 and 30/14 to raw counts. Its 37 and 9 example rounds to 62.45%. The grid has 15 per letter and differs from forms 1–4 in 46, 46, 45 and 51 places.

- All 24 topics occur. Unit counts are 6/10/14/14/16. Skill totals are 20/22/18 with A–D counts 7/5/4/4, 6/4/7/5 and 6/4/3/5. Q18, Q27, Q32 and Q58 review AI output.
- Sixteen items share five exhibits. Fourteen logs, nine configuration or table items, eight documents, five command outputs and four figures leave 20 stem-only questions. Easy/medium/hard counts are 15/29/16. Hard counts are 4/4/3/5 by quarter and zero in the first eight.
- At 6,221 words against a five-form mean of 6,222.4, Section I fits the reading budget. The estimated 4,041 seconds leave 12 minutes 39 seconds. Section II has 1,938 words and six sources in table/log/table/table/table/log order. Ten minutes to read, 35 for the fourteen responses and five to check looks feasible given the short answers and repeated sources. These are project estimates under R3/R6, without a timed student trial.
- All fourteen verbs, subparts, skills, source mappings and fingerprints match the plan. The split is 4/3/2/3/2. A(ii), A(iv), C, D and E(ii) require combining sources. The blueprint changes for A(i–ii) agree across both plans and their freeze hashes. I checked the revised alert replay and row assertions in the evidence test.

### Presentation

I inspected all eight changed pages as complete 150 dpi Poppler images. Qualification regenerated the same 68 page rows byte for byte. No pages were removed.

| Document | Pages seen at 150 dpi | Result |
|---|---|---|
| Section II | 2 | All eleven row labels, continuation arrows, suffixes and timestamps are readable. The alert stays distinct from the preceding entry. |
| Section II | 6–9 | A(i) through A(iv) each have the correct verb, reference, single point and ample ruled space. No clipped prompts or footer collisions. |
| Scoring guidelines | 1–3 | A(i), A(ii–iii), then A(iv) and B(i) fit with their model answers, examples, references and notes. Labels and evidence remain legible on the denser second page. |

P33 retains the other 60 pages by matching digest. They are Section I 1–21, Section II 1 and 3–5 and 10–19, answer sheet 1, answer key 1–2, explanations 1–16, scoring guidelines 4–8 and score worksheet 1. I did not repeat visual inspection of those pages.

### Reproduction and safety

- I ran `make setup` with Python 3.12, compiled and rendered in the offline Debian TeX container, and ran the host status, next and bundle commands. The seven PDFs passed with zero render failures. Exam 5's README qualification and checksum commands passed all 77 entries.
- Exam validation, verification (21 script-verified and 39 conceptual), complete blueprint conformity and keys, compilation and compile check passed. Both five-form complete checks passed. The statistics and refresh commands left the README unchanged and all seven README tests passed. Blueprint check, FRQ check and gate, dupes, registry, safety, style and guard passed. The three style warnings concerned only fx-verify. I moved generated PDFs and PNGs outside the checkout before the guard.
- The root inventory check recounted five guides, 85 drill items, 24 topic plus 100 generated worksheets, 300 MCQs, five FRQs, five manifests and five catalogued forms. Pilot compile, render and both checks passed. I rendered and checked the fixture and study proofs in the container. The local rehearsal build and check each verified 173 archive members, 172 PDFs and five exam hashes. Nothing was published.
- Under the light verification ruling I used the drafter's `make -k check` result on `55c6cbddbd9ebe3d1783105fb44a436f94016a0e` (exit 0, 5,002 passed, 29 skipped, registered gates passed). The verified-content and verified-guard statuses were pending at review time. I did not rerun the full suite or additional mutation or permutation sweeps.
- The package separates keys, alignment, explanations and scoring from both student sections. I checked the Exam 5 namespace, private addresses, fictional users and files, original records, calibration anchors and defensive scope. The evidence is inert. This clean review makes no comparison with outside sources.

## Ledger entry

The [ledger](ledger.yaml) records one new full FRQ solve, both open C6 findings and all 68 current page hashes. The [hash snapshot](hashes-astra-r11.json) is an exact copy of the compiler output. Astra has no missing solves. The two open findings keep the stage and exam uncleared.

```yaml
- stage: astra
  reviewer_model: gpt-6.3-astra
  date: '2026-12-20'
  exam_hash: a63b60d71a5bcdce5658d1ca5658d08ab6f1af38ffdbf67b64a8157b2c31f8b9
  scores:
    '1': 100
    '2': 100
    '3': 100
    '4': 100
    '5': 100
    '6': 94
    '7': 100
    '8': 100
    '9': 100
    overall: 94
  covered_items:
  - id: frq
    hash: 4887663e9dcf7a4a099324eb6b2c8cd7389a7a1c7282e22ec45bd840d30af331
    full_solve: true
  findings:
  - id: astra-r11-01
    status: open
    item: frq
    criterion: '6'
    summary: A(i) lists the accepted row 9 correction as sufficient even though the earn rule requires content from rejected entries.
  - id: astra-r11-02
    status: open
    item: frq
    criterion: '6'
    summary: A(iii) checks whether a trigger works but does not require the student to identify a correct triggering row as requested.
  report: reviews/exam-5/astra-r11.md
  pages:
  - document: section-i.pdf
    page: 1
    sha256: d6a55bc137e573ec89126a8913e3ab764f8ab825ac05611d1c1525d12f4f79c5
  - document: section-i.pdf
    page: 2
    sha256: 1df6dcdff52499aced872866ec814699126845c085563bafa91a695011c73664
  - document: section-i.pdf
    page: 3
    sha256: 6b5a8b590c04311cf5187933b01b0e1d1d04de99d674c8a1283b3fa9bfb8de8c
  - document: section-i.pdf
    page: 4
    sha256: 933c566fe553ee50a50631223549dc5a4239e0c27968f042be7d92cb86dbe56f
  - document: section-i.pdf
    page: 5
    sha256: ebe3b6581686a47972087b3b6fe06ce46de780578b54298b5c10eb7763605d6d
  - document: section-i.pdf
    page: 6
    sha256: 5df0153328f2f34565d0b86ef37e211bebf7d3cce209660ab476e0cfef8ded39
  - document: section-i.pdf
    page: 7
    sha256: f6e942d57ef5b69882baec68e7cb873cf4ad67c4a58682e4ae13456071fa0837
  - document: section-i.pdf
    page: 8
    sha256: ec0ef6c93eb7181828b6d21864ff3f3e8c4a04a296c0474f8eb1ddcfbc2d6564
  - document: section-i.pdf
    page: 9
    sha256: 49418f99e9d1e97c4efa05ba3deb1271d2679497b5d8eb6d19dedcb09b473d46
  - document: section-i.pdf
    page: 10
    sha256: 04209378fba5da61c2c0e6523a735170036d6895a0cfb596fce710da6e9d2339
  - document: section-i.pdf
    page: 11
    sha256: aa783b266e33ac979a13576e4986133d82c49ad5d261fc02e618c34121151045
  - document: section-i.pdf
    page: 12
    sha256: ccdc3e5021893f5555cee9f4eb066b002d329085d464c62ad9f2dfeea627fff2
  - document: section-i.pdf
    page: 13
    sha256: 8d4f4c30fa53497e3e13e0586022141afbb2e653634c9900a7863566949a85e7
  - document: section-i.pdf
    page: 14
    sha256: 76bd044062e8e381b6b54c91d79fd76c91aca07f3a38a2479d318e794a27b69e
  - document: section-i.pdf
    page: 15
    sha256: f828c68ae79fd4e3dccdcd44b99cc283a52d7d7e958d8de1f39f7a95f03bd1c1
  - document: section-i.pdf
    page: 16
    sha256: c5679533a30592901b50133dcdf56104c0ddbfb73ec54e952237bd8a58d8f33d
  - document: section-i.pdf
    page: 17
    sha256: 10d3a5447ec6a3e4c384eccf98f02efec94fa38b2ffdb1d1ec4f315ca541da7e
  - document: section-i.pdf
    page: 18
    sha256: ad0cfc764a4fd611e5659837b7fef8ec314a35cf425391f8dcc951ebb9d7550d
  - document: section-i.pdf
    page: 19
    sha256: 0a6a7ffcbb52e8aa22f2b526411892cb489934664fa7d6c72986a8d15950c9dc
  - document: section-i.pdf
    page: 20
    sha256: 0a107e7f8e8602103be4d5f55cbc06163900d110c510e746cb35eff5a257a802
  - document: section-i.pdf
    page: 21
    sha256: f3b390f7d1f212dcecaf14c6f28f40fda8a33feccb99dbff7b7a8fe849154c23
  - document: section-ii.pdf
    page: 1
    sha256: 0b89628abeb34c30a711f8fbafbf3d0b778624cec64d3400a60544b7070ec2a6
  - document: section-ii.pdf
    page: 2
    sha256: 26124d0c4fbcd43f99f916cffda8114c75f246af2283e031192afcb31947cdd8
  - document: section-ii.pdf
    page: 3
    sha256: de1433d6f66a512661015c4a09f6e67d3adc3a5fcb84f66f2c821d1acd438fbd
  - document: section-ii.pdf
    page: 4
    sha256: 778db60197a2499a8219b7e94135735ea754e24d256bbd678c7003758b9aef60
  - document: section-ii.pdf
    page: 5
    sha256: 9abb993b3dacc1aaa43bbec49ef9a9f2959a201d04509a9bbfcd2b09c853bba0
  - document: section-ii.pdf
    page: 6
    sha256: 20e7ce4f35dded2401b9654da527644d2d9a560840661d4c4e3dfc75cd71b1f6
  - document: section-ii.pdf
    page: 7
    sha256: b587d4792066a5b49506124699a694d744680525faa4d247554e37e99a90f3eb
  - document: section-ii.pdf
    page: 8
    sha256: 9df0619651d5033c044f23317dc745578f5d0b616e1a5114657d33fefe7904bf
  - document: section-ii.pdf
    page: 9
    sha256: 8edcc5136e5ecc603265dfb27772d05a23f39c6468aa7d34881bf3cfae0a1a49
  - document: section-ii.pdf
    page: 10
    sha256: 79a8d0d0d4af6a97a47672387a44980b454fdd1f39522cc2cc51d05e467c986c
  - document: section-ii.pdf
    page: 11
    sha256: 53393f98930f27ef9399ec3a613050de1fbc7a5e1aa8d3ede6e3f10f372cdb13
  - document: section-ii.pdf
    page: 12
    sha256: ee7722d30cfa2ce20483a4e2a6bd364c72e31dbef34f9c6eda1e69823f4ab776
  - document: section-ii.pdf
    page: 13
    sha256: 139dd91f85ab7188e9cf5f5232590f4b04286f39d72035f27a1379cfd1c8bd12
  - document: section-ii.pdf
    page: 14
    sha256: dae77c29975ce67334440ef83fcbcfe067979e6eafc5e30d528501db4dd8f5ad
  - document: section-ii.pdf
    page: 15
    sha256: 2f489f8854a1d17b05252fc574de51f5f9a0d1b9c1c9aad844387e08cf7f9af7
  - document: section-ii.pdf
    page: 16
    sha256: 53c7a85e1efbc176deac9739b94320cd46d7fa5e03d9ab535a77ced9c1c99f0c
  - document: section-ii.pdf
    page: 17
    sha256: e5e2294312d16f3abeeba299b47accbbcd19947e5771532563999390317f68b1
  - document: section-ii.pdf
    page: 18
    sha256: bf0f5e33940454cc975beea38a61308d1d2a761c9ccb9c05e74ad897d1bfac06
  - document: section-ii.pdf
    page: 19
    sha256: 0a1c30355fdf4270d8f4bcf9d1635e1c68f511aa876ef7fe450f9d622e9f7ac4
  - document: answer-sheet.pdf
    page: 1
    sha256: 8bc925905be966d20d5039c0fd903eb8a54534a04afc1d16b94e523cdff2721b
  - document: answer-key.pdf
    page: 1
    sha256: 95233182660cd7a82fe81115da18a31192f45ee42c7202ab4fc3fa668c629720
  - document: answer-key.pdf
    page: 2
    sha256: d2a6c957f14ffc277a1373e2e97e284de483cc8b5521f41b69866b278cc2d383
  - document: explanations.pdf
    page: 1
    sha256: 3a7b8f29f931b0e30067a8098866dd30a4974cc8eed2609426053144fbd6a470
  - document: explanations.pdf
    page: 2
    sha256: 68aa4519e77470f051d42b953cf7fcccfa71930d18cd70a27fa0feb5c07d4479
  - document: explanations.pdf
    page: 3
    sha256: 31ce5d905a6d1cc4863869eef52f6c4a07effaba859f31d73bfb36fa85b688bf
  - document: explanations.pdf
    page: 4
    sha256: 18ba8f9e976b589dc141d01d21524a3be6ff37d4523f279cff1b651fe8664c26
  - document: explanations.pdf
    page: 5
    sha256: b0adad48453fa7f8a99d1f0748c822c0b6ca114d89511feaff76b4e99581d6ae
  - document: explanations.pdf
    page: 6
    sha256: 7f6ebbadab0139e451f5e8f37b065f1bfdc66862e1174f72d5aeef9a5f78b46f
  - document: explanations.pdf
    page: 7
    sha256: 47e97685ecdb85f74dd2b08aaf992b83cff09a177d0b05569f842f41db976486
  - document: explanations.pdf
    page: 8
    sha256: af4d13c2f5297d2b197a51a8096e56897e69dd3c42dfdb98294db15fbcac577a
  - document: explanations.pdf
    page: 9
    sha256: 91e77c1c55ca436c0762ee6c41426288173adf4013a802336d74d3aa5210b267
  - document: explanations.pdf
    page: 10
    sha256: 05858aca5a3e20939db7093e4ccc3021073c2e4f96696a9e7ad52ebeb3a42a87
  - document: explanations.pdf
    page: 11
    sha256: 4a00673576de0c4bae0e71a7c7de0c3beeca23f2a6e8daa8c364c4c1b7039c1c
  - document: explanations.pdf
    page: 12
    sha256: 76ecfd818d4274bce7d288385d3fe9a6eace81c39ad7ef4c5f11668e5b45ec78
  - document: explanations.pdf
    page: 13
    sha256: 6fd2e05c1d0510e06962e543ff56192ff70f2efa4947cb2e28ff6a9463dac6d0
  - document: explanations.pdf
    page: 14
    sha256: 8a31518caed138007b96e8ea7cd3bf0df33fd2c2011e51ad9f59ee7665e4b08c
  - document: explanations.pdf
    page: 15
    sha256: c26034c8ca5500a1c018789070b469b2d59efa13471f1bff87e4e373a7fb95bd
  - document: explanations.pdf
    page: 16
    sha256: 2fe840b27ad9d49ca4a5df2ee1c24c276621b03cfc8df31bb70ba52e2bf03122
  - document: scoring-guidelines.pdf
    page: 1
    sha256: d963d44c5326b2338a308285a6660343bace1607332642b3aaef4533ab7b7ad8
  - document: scoring-guidelines.pdf
    page: 2
    sha256: 76532233e7269fedfe6855cea7a3ee0c1d5d1021d73145c48f5c06d1c7e81cbc
  - document: scoring-guidelines.pdf
    page: 3
    sha256: d12a70757fcce849a99f6be21917eb2565597dc80c51e82c10feacc1d1cd038a
  - document: scoring-guidelines.pdf
    page: 4
    sha256: e533ebe4f28d2d4a2996e289d7daa5d4fd71ff6c9c0815fbbdde09f7d7cc2e9f
  - document: scoring-guidelines.pdf
    page: 5
    sha256: f3a689d5b1790fb236caa75d3839d155873f580478e23f1d8f4326875efdf2c2
  - document: scoring-guidelines.pdf
    page: 6
    sha256: 7c680ed84fe293b0ab17757b5dda88f5cda2c30c5ebcd78612d68ab6263ec13b
  - document: scoring-guidelines.pdf
    page: 7
    sha256: 3669061f9966c315b88d30c94a093c2674160eeb751e2cae002d47ade6e4df21
  - document: scoring-guidelines.pdf
    page: 8
    sha256: 3d2010873f632782baf66b39dcb6b8671f52d79c91df77b774903218a945a72d
  - document: score-worksheet.pdf
    page: 1
    sha256: 0a14ed7ef58cb87efd538b36da4955c63ab0d39c0236bd699cd287da7c162de8
```
