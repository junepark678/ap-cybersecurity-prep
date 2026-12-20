# Practice Exam 5 · Astra round 12

Reviewer `gpt-6.3-astra` · 2026-12-20 · ROOM-CLEAN · #320

Reviewed commit `102beb38d3f2f909064cbeb00341f928a6fabbe0`

Exam hash `b6280469c5429e103a9215b1c01275d46350537dc46cfda384c4e639a089ae93`

**Changed scope under R16.** After compilation, `council next exam-5` assigned the full `frq` and pages 1–2 of `scoring-guidelines.pdf`. No pages were removed. I reread the whole exam for C5, C7 and C9.

## Solve table

I saved my 14 responses and provisional marks in the Astra bundle's `solve-table.yaml` before opening the sealed materials, records, plans, drafter summary, ledger or prior report. Its SHA-256 is `b28d3aa565d3c8cb312770e210ebff6a7a97450bc16a74689b2569419f1ac4ca`. I checked all 60 current Section I item hashes against earlier full Astra solves. All carry forward under P34.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| II | frq | 45290f845602 | A–E below | 14/14 | yes | agree | — |

| Part | My response and evidence | Before | After |
|---|---|---:|---:|
| A | Application monitoring and controls | 4/4 | 4/4 |
| A(i) | Likely false alarm. S2 rows 5–7 have four digits, lowercase letters and a missing hyphen respectively. They look like attempts to enter the number accepted in row 9. | 1/1 | 1/1 |
| A(ii) | Suspected SQL injection. In S2 row 11, TF-20418 ends at the fifth digit under S1 row 2. WHERE follows the complete identifier. | 1/1 | 1/1 |
| A(iii) | Alert in stockwatch on a rejection with a nonempty suffix. S2 row 10 has FROM. Rejection stops processing before any query can return the decoy. | 1/1 | 1/1 |
| A(iv) | The login can update existing quantities under S1 row 3. Removing validation could let extraneous query text affect a permitted update. The check excluded the whole entry with WHERE in S2 row 11. | 1/1 | 1/1 |
| B | Incident response and storage | 3/3 | 3/3 |
| B(i) | Precomputed lookup. S3 rows 4–5 tie the five stolen digest matches to a list complete on November 21, before the November 30 theft, and unchanged through December 9. | 1/1 | 1/1 |
| B(ii) | Reset each of the eight exposed accounts before restoring its access. The three unmatched accounts were also exposed. December 11 additions were absent. Only 24 days had elapsed since November 15 at notice time, so the 90-day rule would let the old passwords survive reopening. | 1/1 | 1/1 |
| B(iii) | Expect different digests. In S3 row 7 the shared password gave equal results. Row 8 shows distinct salt prefixes, making the combined inputs different. | 1/1 | 1/1 |
| C | Host traffic policy | 2/2 | 2/2 |
| C(i) | S5 rule 5 denies S6 rows 1, 2 and 4. The source 10.55.4.21 misses rules 1, 2 and 4. TCP misses the ICMP requirement in rule 3. The destination matches the final deny. | 1/1 | 1/1 |
| C(ii) | Immediately before rule 5 allow inbound TCP from 10.55.4.21 alone to 10.55.2.10 on destination port 8443. | 1/1 | 1/1 |
| D | Worksheet access | 3/3 | 3/3 |
| D(i) | No. S4 row 1 gives stock only read access. Group write is missing under S1 row 7. | 1/1 | 1/1 |
| D(ii) | `chmod 660 orders.csv` | 1/1 | 1/1 |
| D(iii) | Stockclerk is outside both ownership and the stock roster in S4. Others have no rights, meeting S1 row 7. | 1/1 | 1/1 |
| E | Job changes and file rights | 2/2 | 2/2 |
| E(i) | Role-based access control. S1 rows 4–5 assign operations to each job profile and one profile to each user. | 1/1 | 1/1 |
| E(ii) | Moving bayops from auditor to stock lead adds quantity correction. The transfer leaves bayops in stock with the same read-only worksheet rights shown in S4 row 1. | 1/1 | 1/1 |
| Total | Fourteen independently scored responses | 14/14 | 14/14 |

## Scores

| Criterion | Score | Findings lowering score |
|---|---:|---|
| 1 · Item correctness | 100 | — |
| 2 · Framework alignment and calibration | 100 | — |
| 3 · Distractor quality and answer spotting | 100 | — |
| 4 · Novelty and leakage | 100 | — |
| 5 · Whole-exam construction | 100 | — |
| 6 · FRQ and scoring guidelines | 100 | — |
| 7 · Diversity inside the exam | 100 | — |
| 8 · Presentation | 100 | — |
| 9 · Other findings | 100 | — |
| Overall | 100 | — |

## Findings

### astra-r11-01 · A(i) support for the false alarm

**Fixed · C6 · rule 4.11 · minor · previous deduction 2, current 0.** I compared [the A(i) rules, examples and note](../../exams/exam-5/frq.yaml#L234) with Section II pages 2 and 6 and scoring guidelines page 1. The old note allowed the accepted correction alone. The new note requires a reason from the rejected entries in rows 5–7. The replacement no-credit example gives only the correction in row 9. It fails that requirement. The first credit example uses the absence of suffixes in the rejections and connects them to the corrected number. A student can also earn without mentioning row 9 by identifying a relevant formatting error.

### astra-r11-02 · A(iii) evidence for the proposed trigger

**Fixed · C6 · rule 4.11 · major · previous deduction 4, current 0.** I checked [A(iii)'s prompt, rules, examples and note](../../exams/exam-5/frq.yaml#L356) against Section II pages 2 and 8 and scoring guidelines page 2. Previously a viable trigger could earn despite a missing or incorrect citation. The revised rules require a matching bayops event, identified by number or clear description. I tested the same row under two triggers. Row 4 carries a suffix and earns with the suffix rule. It is only the second bayops rejection, so it fails the three-in-30-minutes rule. Rows 2, 4 and 10 span 26 minutes 47 seconds. Rows 4, 10 and 11 span 27 minutes 48 seconds. Either row 10 or row 11 completes a qualifying window. The revised note preserves alternatives and independence from earlier answers.

No new findings. Both previous cases now give consistent results under the printed rules.

## Coverage

### Answers and alignment

I read all six sources, all 14 prompts and the complete FRQ record. I checked the evidence citations, model responses, 28 credit examples, 28 no-credit examples, rules and notes against the booklet. Each model earns its point. The examples fall on their stated sides and no point depends on a prior response.

- The S2 alert occurs with the third floorlead rejection, 141 seconds after the first. Even the shortest gap between successive bayops rejections is 802 seconds. This explains the existing monitor's silence. A(iv) distinguishes the input check from the rights remaining under the restricted login.
- The eight records in S3 account for five confirmed matches and three further exposures. The passwords would be 25 days old at reopening. The guidelines accept a mandatory change before normal access at next sign-in and do not require an exact day count. The two comparison accounts sit outside the incident.
- Applying S5 to S6 in order gives rules 5, 5, 5, 5, 5, 1, 5, 5, 2, 4, 5. The proposed exception changes only rows 1, 2 and 4. Any position before the final deny works. The original S4 modes are 640, 644 and 750. Adding group write on the first gives 660. Both symbolic examples do this. Mode 664 adds outsider read and 620 removes group read. D(iii) uses the policy-compliant result and E(ii) isolates the transfer.
- The two FRQ hooks cover C(i)'s verdict and D(ii)'s mode. I worked both from the booklet. The other twelve require an interpretation, recommendation or explanation beyond those hooks. The split is 4/3/2/3/2. All verbs, skills, objectives, source references and fingerprints match the blueprint and matrix. A(ii), A(iv), C, D and E(ii) combine evidence from multiple sources.
- The alignment files match the wall log's certified revision `13f168582f370567c35e911fc40006091c6ee1d0`. A(i–ii) apply 3.D and 5.6.E.1 to distinguish routine errors from suspicious content. A(iii) uses 3.B, 5.6.A and 5.6.C.3 to select a detector that sees rejected events. A(iv) uses 2.B, 5.5.B.2 and 5.2.C.7 to assess complementary controls. B draws on 4.2.B.7, 4.2.D.3, 4.4.D.1 and 4.2.A.6. C applies 4.3.D.2 and 4.3.D.4. D uses 5.2.D and E uses 5.2.C.2. The unions cover eleven objectives and six assessed skills. The booklet defines the address ranges and detector behavior. Log and listing formats fit the calibration profile and the required actions stay within the clean index.

### Whole form, leakage and diversity

I read Section I pages 1–21 and Section II pages 1–19, checked figure descriptions and compared the manifest, answer sheet page 1, key pages 1–2, compiled key and worksheet page 1. The schedule allows 80 minutes for 60 four-choice questions, a 10-minute break and 50 minutes for one device question. Weighting 37/60 by 70 and 9/14 by 30 gives 62.45% after rounding. The following design counts and pacing estimates are project assumptions under R3 and R6.

- The form covers 24 topics. Unit counts are 6/10/14/14/16. Skill categories total 20/22/18 with A–D counts of 7/5/4/4, 6/4/7/5 and 6/4/3/5. Four AI reviews occur at Q18, Q27, Q32 and Q58. Fourteen logs, nine configuration or table items, eight documents, five command outputs and four figures accompany 20 stem-only items.
- Easy, medium and hard counts are 15/29/16. There are no hard items in the first eight and 4/4/3/5 per quarter. Section I has 6,221 words against a five-form mean of 6,222.4. Stems and choices average about 73 words. The estimated 4,041 seconds leave 759 seconds. Allowing ten minutes for the six sources, 35 for fourteen short answers and five for review fits Section II on paper. There was no timed student trial.
- I grouped the items by objective, shape, evidence, direction, scenario and misconception. There are 60 distinct MCQ objectives, 14 shapes, 11 evidence kinds, four directions, 49 scenarios and 180 distinct misconception tags. The only repeated scenarios belong to the five sets. Each of the 16 set questions works with adjacent questions covered. Q18–20 separate reviewer competence, input trust and release testing. Q26–28 separate LAN membership, event interpretation and baseline selection. Q35–38 distinguish disclosure, enrollment, account risk and urgency. Q43–45 use a change interval, a deadline and permission classes. Q49–51 use equipment authority, service restrictions and resource limits.
- No MCQ changed. Each key occurs 15 times. The grid differs from Exams 1–4 in 46, 46, 45 and 51 places. Q29–31 share A across three distinct decisions. Only Q26, Q31 and Q49 have a uniquely longest key. I found no pattern tying a correct letter to the work requested.
- I read both generated duplicate and leakage reports. Across 385 items and 70 FRQ parts there were zero failures, waivers, reported pairs or leak candidates. The two edits are scorer-only. Q11's host configuration was retired in S1. Q29 asks what a reply proves, Q44 asks about a scheduled check, Q58 interprets a probability and Q59 distinguishes opening a decoy from listing it. None supplies the diagnosis or timing evidence for the new scoring examples.
- I checked the affected 5.6.E, 5.6.A and 5.6.C decisions across the plans. Exam 2 Q29 gives the suspected attack and asks which submitted field carries an indicator. Exam 5 A(i) assesses a count alert. A(iii) requires a working trigger and evidence that a decoy would miss the events. Exam 1 Q53 concerns copying, Exam 2 Q45 concerns unusual access and Exam 4 Q05 concerns notification timing. The five FRQ matrix rows still differ in device, incident variants, firewall failure and permission task. Exam 4's 3/4/2/2/3 split and source assignments differ from this form. Exams 1–3 retain 2/2/3/3/4. The clean calibration avoid list has no matching FRQ combination or repeated decision.

### Presentation

I inspected both changed pages in full as 150 dpi Poppler images. Page 1 keeps A(i)'s revised example, references and complete note together. Page 2 keeps A(ii) and A(iii) separate and readable. The final line of the longer A(iii) note clears the rule and footer. Point labels and row references are intact. No clipping or broken characters appeared.

The second render matched the 68-row page inventory byte for byte. P33 carries 66 unchanged pages from prior coverage. They comprise Section I 1–21, Section II 1–19, answer sheet 1, answer key 1–2, explanations 1–16, scoring guidelines 3–8 and score worksheet 1. I did not repeat visual inspection of those pages.

### Reproduction and safety

- I ran `make setup` with Python 3.12, compiled and rendered all seven Exam 5 PDFs in the offline Debian TeX container and ran council status, next and bundle on the host. Render checks had zero failures. Exam 5 qualification and all 77 checksum checks passed.
- Validation, verification (21 script-verified and 39 conceptual), complete blueprint conformity and key checks for Exam 5 and for all five forms, compilation and compile check passed. The statistics and refresh commands left the README unchanged. All seven exam README tests passed. Blueprint check, FRQ check and gate, duplicate check, registry check, safety lint, style lint and guard passed. The three style warnings were confined to the fx-verify fixture. I moved generated PDFs and page images outside the checkout before the guard.
- The root inventory check confirmed five guides, 85 drill items, 24 topic and 100 generated worksheets, 300 exam MCQs, five FRQs, five manifests and five catalogued exams. I ran the pilot compile and render commands and both checks. I rendered and checked the fixture and study proofs. Local rehearsal build and check each verified 173 archive members, 172 PDFs and five exam hashes. No release was published.
- Under the light verification ruling I used the drafter's final `make -k check` on `102beb38d3f2f909064cbeb00341f928a6fabbe0`, recorded in the #320 summary under “Fix round after Astra r11”. It exited 0 with 5,002 tests passed, 29 skipped and registered gates passing. Confirmation of the published verified-content and verified-guard statuses was pending with the orchestrator. I did not use the GitHub API, rerun the full suite or run mutation or permutation sweeps.
- I checked student-facing text, the Exam 5 namespace and package separation. The stockroom sources use fictional accounts, reserved private addresses and inert evidence. The compiled student sections exclude keys, explanations, scoring notes and alignment. The calibration anchors are identifiers or none. This review covers the repository's clean materials only.

## Ledger entry

The [ledger](ledger.yaml) records one new full solve, both earlier findings as fixed and all 68 page rows. The [hash snapshot](hashes-astra-r12.json) copies the current compiler output. Astra clears this hash. Exam 5 still requires Opus and Fable at the same hash.

```yaml
- stage: astra
  reviewer_model: gpt-6.3-astra
  date: '2026-12-20'
  exam_hash: b6280469c5429e103a9215b1c01275d46350537dc46cfda384c4e639a089ae93
  scores:
    '1': 100
    '2': 100
    '3': 100
    '4': 100
    '5': 100
    '6': 100
    '7': 100
    '8': 100
    '9': 100
    overall: 100
  covered_items:
  - id: frq
    hash: 45290f845602137146aced7bc2ac83d4d5ad3cdc008deb60bbed4cac698a5d12
    full_solve: true
  findings:
  - id: astra-r11-01
    status: fixed
    item: frq
    criterion: '6'
    summary: A(i) requires evidence from rejected entries and gives no credit for citing accepted row 9 alone.
  - id: astra-r11-02
    status: fixed
    item: frq
    criterion: '6'
    summary: A(iii) requires a bayops row that fires the proposed trigger and rejects a missing or mismatched row.
  report: reviews/exam-5/astra-r12.md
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
    sha256: 7d62b566c0e49789366cdd34997ccdb0388767f77f5e137e6ce55cbcd9fb62c2
  - document: scoring-guidelines.pdf
    page: 2
    sha256: 84cb11ad37bff88b67681bf2d6161693945a61e291c3c305710e9a714ad99ea1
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
