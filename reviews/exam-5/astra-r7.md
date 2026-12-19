# Practice Exam 5 · Astra round 7

Reviewer `gpt-6.3-astra` · 2026-12-20 · issue #53

Reviewed commit `2357143eb7cf7e45aa1cd80bb810698ac540c8d5`

Exam hash `e27151380172f18f0224881077fd11ec88749f31ff3e4aa01a847c382cdb7c54`

**Changed scope under R16.** After compilation and the container A4 render, `council next exam-5` returned exam-5-q32, Section I page 12 and Explanations page 9. No pages were removed. I rescored C5, C7 and C9 across the whole exam.

## Solve table

I saved my answer and reasoning from the Astra booklet in `solve-table.yaml` before opening the key, explanations, records, blueprint, ledger or reports. The printed key on page 2 agrees.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 32 | exam-5-q32 | ab5fea735f87 | C | C | yes | agree | - |

The 09:04 failure and 09:06 success both precede the 09:10 copy. That rules out A. B confuses a comparison made elsewhere with a submission to this service. Row 3 records a password accepted eight minutes after the copy. Someone using a recovered password could produce that entry, and so could the account holder. The session end in row 4 does nothing to distinguish them. C gives a reason to keep investigating. D claims more than the entry establishes.

I matched the other 59 items and the FRQ against full Astra solves by hash. The [round 4 FRQ table](astra-r4.md#frq--73d6d47bc6ed) retains each part and subpart before and after scoring, 14/14 in both columns. The FRQ hash remains `73d6d47bc6ed…` and no part required a new solve under P34.

## Scores

| Criterion | Score | Findings lowering score |
|---|---:|---|
| 1 · Item correctness | 100 | - |
| 2 · Framework alignment and calibration | 100 | - |
| 3 · Distractor quality and answer spotting | 100 | - |
| 4 · Novelty and leakage | 100 | - |
| 5 · Whole-exam construction | 100 | - |
| 6 · FRQ and scoring guidelines | 100 | - |
| 7 · Diversity inside the exam | 100 | - |
| 8 · Presentation | 100 | - |
| 9 · Other findings | 100 | - |
| Overall | 100 | - |

## Findings

No new finding. No Astra exam finding was open or disputed. `astra-r1-01` through `astra-r1-11`, `astra-r2-01` and `astra-r4-01` remain fixed.

**Batch follow-up.** The overlap in `batch-astra-r1-06` (minor, 2 points) is resolved in the changed item. The formal disposition belongs to the batch round. I left its ledger untouched.

## Coverage

### C1–C4 · Q32 and the affected comparisons

The framework, skills, boundaries, calibration and format files match the certified revision `13f1685`. Slot 32 is a hard application of 4.4.D.5 with skill 3.D. The student reviews an AI recommendation, distinguishes offline comparisons from subsequent online use and identifies possible misuse in an actual authentication entry. The EK rules out B and explains which part of the AI statement holds. Neither an expected address nor a recovery time estimate is required. Applying that limit and separating possibility from proof justify the difficulty and 96-second allowance. All four numbered rows match the authentication grammar. The log helpers can locate or count events but cannot decide what this success establishes, so `kind: none` fits.

The four factual claims occupy 66, 70, 68 and 68 characters. A and C both use “could” and C and D use the same success, so neither a hedge nor a timestamp identifies C alone. The choices have no natural sort. The planned C, free order, false judgment flag and absent runner-up fit the stem. The evidence lines and error tags distinguish timing, logging and attribution. Only Q26, Q31 and Q49 key the uniquely longest option on the form.

I checked the original fingerprint against the calibration exclusions. Q12 there asks about the general utility of login records without an exhibit. Q32 asks which logged event justifies reconsidering a specific AI recommendation after an exposure. The new concept captures the distinction between a guess and later use. I read both generated comparison reports, including the empty waiver list. Across 385 items and 70 FRQ parts there were zero failing, waived or reported pairs and zero leak candidates.

I compared the current 4.4.D decisions across forms after removing names and numbers.

| Exam | Evidence and decision |
|---|---|
| 1 | Q59 uses failures across sources to judge a proposed alert restriction. A(i–ii) connect live submissions and a recovered list to an account and process. Q28 separately ranks harm under different lockouts. |
| 2 | Q25 identifies an out-of-hours success. C(i–ii) compare a burst with exposed pairs and identify a suspect session by its origin and surrounding failures. |
| 3 | Q25 interprets repeated failures for one user. B(i–ii) use a common password across accounts and design a distinct-user alert. |
| 4 | Q14 isolates rapid factory-pair failures. Q53 uses the unusual origin to suspect theft and the 11 May sign-in to exclude a 14 May exposure. B(ii) uses S4 rows 5–7 to explain why confirmed comparisons left the log quiet. |
| 5 | Q32 asks whether a later **successful** sign-in warrants review even though the guesses themselves cannot appear. B(ii) sets reset scope and timing from exposure, account dates and password age. |

The quiet-log explanation that earns Exam 4 B(ii) is now a premise in Q32. It cannot separate C from D. Exam 4 Q53 has a baseline for the address and a sign-in that predates the copy. Q32 has no such baseline and the copy remains a possible source. The other Exam 4 B points concern candidate selection, storage safeguards and partial recovery. I found no new repeated decision.

I checked both sections, captions and alternative text for answers in either direction. Q35–38 concern disclosed credentials, enrollment, authority and pressure. Section II S3 gives actual matches and dates but no authentication entry to interpret. Q32 supplies neither the evidence of a pre-existing index nor the reset population or salt comparison. I checked each shared set with neighbouring questions covered and again together. None requires a sibling answer.

### C5–C7 · Whole exam and FRQ

The manifest, directions, answer sheet, answer key and worksheet agree on 60 four-choice questions in 80 minutes, a ten-minute break and one 50-minute device analysis. Weights are 70% and 30%. The worked 37/60 and 9/14 example gives 62.45%. All 60 printed key rows and explanation headings match the compiled grid. Each letter occurs 15 times. Distances to Exams 1–4 are 46, 46, 45 and 51.

- Unit counts are 6/10/14/14/16 across 24 topics. Skill categories split 20/22/18. The plan assigns 20 each to recognition, application and judgment. Q18, Q27, Q32 and Q58 use AI output. The 40 exhibit questions use 14 logs, 9 configurations or tables, 8 documents, 5 command outputs and 4 figures.
- The five sets cover application review (18–20), switch records (26–28), a sign-in report (35–38), file checks (43–45) and equipment inventory (49–51). These 16 items mix prose, logs, terminal output and tables. The 15 easy, 29 medium and 16 hard items put 4/4/3/5 hard questions in successive quarters and none in the first eight.
- I counted 6,251 words against a five-form mean of 6,191.6. Stems and options average 73.4 words, with 55 on Q32. Quarter budgets of 1,034, 1,037, 921 and 1,073 seconds leave 735 seconds for marking and review. In Section II, ten minutes for five source pages and 35 minutes for 14 short answers leave five minutes to check. Allocation and pacing are R6 assumptions without a student trial. The written split is an R3 assumption.
- The stockroom database host, six ordered sources, verbs, skills, LOs and source references match all 14 planned subparts. The 4/3/2/3/2 split and scoring guidance carry over. I read the prompts, model responses, examples and independent-credit notes. In C(i), S6 rows 1, 2 and 4 miss all four S5 permits and reach rule 5. In D(ii), adding group write to 640 gives 660. E(ii) separates the new application role from the unchanged host roster.
- I grouped all 60 MCQs by LO, task, evidence, direction, scenario and misconception. They use 60 LOs, 14 task shapes, 11 evidence kinds, four directions, 49 scenarios and 180 distinct error tags. Only shared sets repeat a scenario label. Q27 checks an AI claim against destination spread, Q32 checks attribution after exposure and Q58 interprets a threshold and probability. Q29–31 share a key letter while moving from request sizes to rule coverage to digest counts. I found no content cue to key position, interchangeable sets or run of identical decisions.

### C8 · Rendered pages

I read the text of all seven documents. The 68 page rows match Astra round 6 except for the two below. I inspected both changed pages in full as 150 dpi images. The other 66 retain their prior visual coverage. The fresh qualification PDFs and page inventory matched the review build byte for byte.

| Document | Pages read | Visual inspection this round |
|---|---|---|
| section-i.pdf | 1–21 | 12 |
| section-ii.pdf | 1–19 | unchanged |
| answer-sheet.pdf | 1 | unchanged |
| answer-key.pdf | 1–2 | unchanged |
| explanations.pdf | 1–16 | 9 |
| scoring-guidelines.pdf | 1–8 | unchanged |
| score-worksheet.pdf | 1 | unchanged |

Section I page 12 keeps the four numbered rows, AI statement and all choices together. Both 09:18 claims fit on one line each. Q33’s cost table and Q34 clear the footer. Explanations page 9 holds Q29–32 intact. Q32’s answer C, timing, evidence lines and qualification about proof are legible above the bottom rule. I found no clipping, production language or broken references.

### C9 · Reproduction and packaging

The registry assigns Rivermint Dispatch, `parcel-mon`, `lperri`, `sirie` and the private address block to Exam 5. All 60 records declare original material. Three use the system-log calibration anchor and 57 have none. I checked the fictional examples, defensive scope, student language and compiled question fields. Alignment, keys, explanations and scoring stay in the separate answers object.

- I ran `make setup` with Python 3.12.13. Guard, registry, safety and style passed. The three style warnings concern only option lengths in fixture `fx-verify`. The blueprint check, FRQ gate and direct Exam 5 FRQ check passed, with two computed and twelve judgment criteria on this form.
- Validation and verification passed on Exams 1–5, with 21/14/15/11/22 script-verified MCQs respectively. Exam 5 lists 38 conceptual items including Q32. Complete key and blueprint checks passed both individually and over all five together. The batch run checked reading load against the mean.
- I ran the exam README compile, check, statistics and offline PDF qualification commands for all five forms. The refresh commands produced no diff. All seven README tests passed. The checksum lists verified 74/75/75/77/77 files respectively. Exam 5 had zero render failures on generation and recheck.
- The root inventory check confirmed 5 guides, 85 drill items, 24 topic and 100 generated worksheets, 300 exam MCQs, 5 FRQs, 5 print manifests and no released form. The pilot compile, render and both checks passed. The local fixture release build and check verified 173 ZIP members, 172 PDFs and five exam hashes.
- Under the issue #53 light-verification instruction, I omitted `make check`. No published statuses were available for this commit. The orchestrator will run the full local gate before merge.

## Ledger entry

I appended one Astra round to [the exam ledger](ledger.yaml) with the new Q32 solve and all 68 current page rows. The [hash snapshot](hashes-astra-r7.json) is a copy of the compiler output. Astra covers the current hash. Opus and Fable still need their reviews.

```yaml
- stage: astra
  reviewer_model: gpt-6.3-astra
  date: '2026-12-20'
  exam_hash: e27151380172f18f0224881077fd11ec88749f31ff3e4aa01a847c382cdb7c54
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
  - id: exam-5-q32
    hash: ab5fea735f875362100d6e289d2097e94914228422c905ec1537394733ca7ccf
    full_solve: true
  findings: []
  report: reviews/exam-5/astra-r7.md
  pages:
  - document: section-i.pdf
    page: 1
    sha256: 7ed1230eb8264a303a3d567de902ba501d3152975198ba84e10c31b0804317be
  - document: section-i.pdf
    page: 2
    sha256: 1df6dcdff52499aced872866ec814699126845c085563bafa91a695011c73664
  - document: section-i.pdf
    page: 3
    sha256: 9f77bc08bad4c71cd242922cb2aff77f036ed50526de1bf0d1ab8f2c46399cb9
  - document: section-i.pdf
    page: 4
    sha256: 9ae2460a3a11c0e3584d59e4056d8c54ae97d2e03b28c2f6c5ad2887dc7acaf3
  - document: section-i.pdf
    page: 5
    sha256: 25f2d1b9899ed8d577e5000368e4fd92a7594cd0d8c02952bba4dd00a118e06f
  - document: section-i.pdf
    page: 6
    sha256: 0a7a2ccf469e93b3c2314b21fb8e2ff41efdfa63b4e8f95e735757215111a097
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
    sha256: c576780e17652784934648af5cc47e9a8b560b7002353e1d047fca4fc25b6bf4
  - document: section-i.pdf
    page: 12
    sha256: c318e694dddab6fa8b399ed376ed8b0ef949792db34bbb8ebc8082d2d0c7ad89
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
    sha256: 73f3b5847b4fdc6baee4a051c06dab3bc8aaf37ebae3c0906718850ee8ab580e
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
    sha256: d34f6d95731fa4b2973a544e63222bf0dafaaba8d3ebda6fefb2ef9a200abe50
  - document: section-ii.pdf
    page: 7
    sha256: 78f7d77d1f4a4bce27b49239896c257e134ff3a223b5454d791a9bc148ca5633
  - document: section-ii.pdf
    page: 8
    sha256: 4f43b9af451c914469877b5bc7fba36d7039dfa9506ffc2830052f52a58547e7
  - document: section-ii.pdf
    page: 9
    sha256: fc96a04e17ac4d731d7d8e80c40fe4b65cf8410adb3fe634eaa3fd82c63eec05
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
    sha256: 32269775a3e80d7ea37f7b75772f18b52717beb9d6f14ff826046cfcbd00139d
  - document: explanations.pdf
    page: 2
    sha256: 7435cb046dd274f781d5f42acd895ea470cc427d60ed5eb2268b6e2e7ec19b5d
  - document: explanations.pdf
    page: 3
    sha256: f3b0ec4b9ff0a71bb36b585f0eaf0613dfee25c4996abbc25641a198628b34f1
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
    sha256: 8fb35d5c3311b3286dae6c0825b004cd4279fa4b95dcfbad347f22bdef4f6daa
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
    sha256: 1fc6a5bc2569b3f7fa910b458572005c0c5254d522713cc7524313dbd62a8dbd
  - document: scoring-guidelines.pdf
    page: 2
    sha256: a03eef047565658e40d6c19abc2bcf213a5e23885ea9bc550f4775d69551e89c
  - document: scoring-guidelines.pdf
    page: 3
    sha256: 230d25e17e49368eacd5030e32fd6245d8a91e284b1a6980dc732d62ba19a8a6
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
