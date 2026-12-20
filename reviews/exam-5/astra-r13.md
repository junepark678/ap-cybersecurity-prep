# Exam 5 · Astra round 13

| Field | Value |
|---|---|
| Reviewer | gpt-6.3-astra |
| Date | 2026-12-20 |
| Candidate | `57361a736f0ec674fceacff83c3186a3e2d1f671` |
| Exam hash | `e683eb07d2098a3f76c09fdbafbe8b0c5de8297910b533cc6a9efb7754045e0f` |
| Scope | Changed under R16. Full `frq` solve, Section II page 8, no removals. Whole exam for C5, C7 and C9. |

## Solve table

I saved the 14 responses and their provisional scores in the Astra bundle before opening the scoring material or records. The 60 Section I item hashes match the prior inventory and all 60 have Astra full solves.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| II | frq | 431fca0c2bfe | 4/3/2/3/2 | 4/3/2/3/2 | yes | agree | – |

| Part | My response and decisive evidence | Before | After |
|---|---|---:|---:|
| A(i) | Likely false positive. S2 rows 5–7 show a missing digit, wrong case and missing hyphen in 141 seconds. Row 9 confirms the correction. | 1/1 | 1/1 |
| A(ii) | Suspected SQL injection. Under S1 row 2 the fifth digit ends TF-20418. WHERE follows that boundary in S2 row 11. | 1/1 | 1/1 |
| A(iii) | Have stockwatch flag rejected lookups with a suffix. Row 11 has one. All four bayops lookups stop at rejection, so no query can return the decoy. | 1/1 | 1/1 |
| A(iv) | S1 row 3 still allows existing quantities to change. S1 row 2 keeps extra query text such as the suffix in S2 row 11 out of queries that use those privileges. | 1/1 | 1/1 |
| **A** | **Log interpretation, detection and safeguards** | **4/4** | **4/4** |
| B(i) | S3 rows 1 and 3–5 document five matches to the precomputed table already complete November 21, before the November 30 theft. The note accepts this description. | 1/1 | 1/1 |
| B(ii) | Reset all eight exposed accounts before restoring access, including the three without confirmed recoveries. The two new accounts came later. At 24 days old on December 9, those passwords would still be under 90 days at reopening. S3 rows 1, 2, 5 and 6. | 1/1 | 1/1 |
| B(iii) | S3 rows 7–8 show the old match and different new salt prefixes. Different inputs now make different digests likely despite equal test passwords. | 1/1 | 1/1 |
| **B** | **Incident evidence and account protection** | **3/3** | **3/3** |
| C(i) | S6 rows 1, 2 and 4 reach S5 rule 5. Source 10.55.4.21 fails 1, 2 and 4. TCP fails rule 3's ICMP test. | 1/1 | 1/1 |
| C(ii) | Between S5 rules 4 and 5 allow inbound TCP 8443 from 10.55.4.21 alone to 10.55.2.10 for S1 row 6. | 1/1 | 1/1 |
| **C** | **Firewall decisions** | **2/2** | **2/2** |
| D(i) | S4 row 1 gives stock read only. S1 row 7 also requires group write. | 1/1 | 1/1 |
| D(ii) | `chmod 660 orders.csv` sets owner and group to 4 + 2 each and others to zero, affecting only the named worksheet. | 1/1 | 1/1 |
| D(iii) | S4 row 1 excludes stockclerk from ownership and stock membership. S1 row 7 leaves others without access. | 1/1 | 1/1 |
| **D** | **File permissions** | **3/3** | **3/3** |
| E(i) | Role-based access control. S1 rows 4–5 give each user the operations attached to a single job profile. | 1/1 | 1/1 |
| E(ii) | Auditor to stock lead adds corrections. As a nonowner still in stock under S4 row 1, bayops retains read-only access on the original file. | 1/1 | 1/1 |
| **E** | **Application and host access** | **2/2** | **2/2** |
| **Total** | | **14/14** | **14/14** |

## Scores

| Criterion | Score | Findings lowering score |
|---|---:|---|
| 1. Item correctness | 100 | – |
| 2. Framework alignment and calibration | 100 | – |
| 3. Distractor quality and answer spotting | 100 | – |
| 4. Novelty and leakage | 100 | – |
| 5. Whole-exam construction | 100 | – |
| 6. FRQ and scoring guidelines | 100 | – |
| 7. Diversity inside the exam | 100 | – |
| 8. Presentation | 100 | – |
| 9. Other findings | 100 | – |
| **Overall** | **100** | – |

## Findings

No new findings. Astra had no open or disputed findings. The earlier fixes for `astra-r11-01` and `astra-r11-02` remain intact. A(i) still needs content from the rejected entries, and A(iii) still requires a row that fires the stated trigger. Opus owns the disposition of `opus-r7-01`.

## Coverage

### Prompt and scoring

I compared the rendered A(iii) on Section II page 8 with the source record, the compiled student prompt and scoring guidelines page 2. The revised follow-up applies to either choice. Both require an alert condition, a firing row and an explanation of the other mechanism's silence. The student must still use S2 to decide which mechanism can observe a rejected lookup.

The S2 caption ends processing at rejection. Rows 2, 4, 10 and 11 are all rejected and each has a suffix. Any of the four supports the model's suffix trigger. For three rejections in 30 minutes, rows 2 through 10 for bayops span 26 minutes 47 seconds and rows 4 through 11 span 27 minutes 48 seconds. Thus 10 and 11 each complete a rolling count. Row 4 is only the second rejection. The original ten-minute rule never fires for bayops. No row shows a returned decoy. The model, both earn examples, both no-credit examples and the note agree with the revised question. A valid alert can also flag another account. Neither an attack label nor a prior point is required.

I checked all 14 model responses, cited rows, examples and independence notes against the six printed sources. The model earns 14. The incident timeline puts reopening 25 days after the last change. In S6 order the first matching S5 rules are 5, 5, 5, 5, 5, 1, 5, 5, 2, 4, 5. Only rows 1, 2 and 4 change under the proposed exception. The worksheet starts at 640. Adding group write yields 660, as do the symbolic examples. Mode 664 exposes the file to others and 620 drops group read. The transfer in E(ii) is independent of any change proposed in D. C(i) and D(ii) are the computed checks. The other 12 require evidence interpretation, policy judgment or a proposed control.

### Alignment, leakage and construction

I checked the wall log and unchanged certified files, the Unit 4 and 5 objectives, skills, scope boundaries, calibration and format. A(iii) uses 3.B to select monitoring from an event sequence under 5.6.A and 5.6.C. The printed description supplies the decoy behavior. A's other decisions use 5.6.E, 5.5.B and 5.2.C. B uses 4.2.A/B/D and 4.4.D, C uses 4.3.D, D uses 5.2.D and E uses 5.2.C. The six source kinds in order, all part verbs, skill and LO lists, source references and fingerprints agree with the plan. The ordered host rules supply ranges. The logs supply the fields needed for the decisions.

I read both booklets in full, checked shared questions separately and together and read both duplicate and leak reports. Across 385 items and 70 FRQ parts there were zero failing, waived or reported pairs and zero leak candidates. Q11 concerns the old installation. Q44 tests digest reporting delay, Q57 checks label validation and Q59 requires recognizing a file open. None supplies an S2 firing event. A(ii) and A(iv) neither specify a monitor nor establish a count. The other forms' 5.6.A/C decisions cover attribution, decoy access significance, digest changes and alert timing. None asks for a trigger on rejected lookups plus evidence of a blind spot. The stockroom device, incident types, missing permit, group-write task and source mapping remain distinct in the FRQ matrix and clear the calibration avoid entry.

I grouped all 60 items by LO, task, evidence, direction, scenario and misconception. There are 60 distinct primary LOs, 14 task shapes, 11 evidence kinds and four directions. The five sets at 18–20, 26–28, 35–38, 43–45 and 49–51 alternate application review, switch events, sign-in reports, file checks and equipment tables. The same exhibits support different decisions. No run or key pattern gives away the work. Only Q26, Q31 and Q49 have a uniquely longest keyed option. Each letter occurs 15 times.

The R6 assumptions reconcile with 6/10/14/14/16 unit counts, 20/22/18 skill categories, four AI reviews, 40 stimulus-backed items and 15/29/16 easy/medium/hard items. Hard counts by quarter are 4/4/3/5. At 6,221 words and 4,041 estimated seconds, Section I leaves 759 seconds for review within 80 minutes. Section II allows 50 minutes after the ten-minute break. Six sources and 14 short responses fit that estimate. The 4/3/2/3/2 split is an R3 design assumption. The worksheet weights are 70% and 30%.

### Presentation and checks

I inspected Section II page 8 at 155 dpi. The prompt fits four lines. Its label, point value, row reference, response lines and footer are clear and separate. The two render inventories agree. The other 67 pages carry forward by unchanged Astra hashes under R16.

| Document | Newly inspected visually | Carried forward |
|---|---|---|
| Section I | – | 1–21 |
| Section II | 8 | 1–7, 9–19 |
| Answer sheet | – | 1 |
| Answer key | – | 1–2 |
| Explanations | – | 1–16 |
| Scoring guidelines | – | 1–8 |
| Score worksheet | – | 1 |

Python 3.12 setup, compilation and compile check, exam validation, verification (21 script-verified and 39 conceptual), blueprint check, complete conformance and keys checks for the form and five forms, FRQ check and gate, dupes, guard, registry, safety and style passed. Style gave no Exam 5 warnings. The exam README statistics and refresh agreed with disk, seven README tests passed and the project inventory check passed. The offline PDF qualification and render check passed with all 77 checksums verified. The package separates scoring from the student sections. The change introduces no identifiers, commands or external material.

Under the light verification ruling I used the drafter's `make -k check` result for `57361a736f0ec674fceacff83c3186a3e2d1f671` in the “Fix round after Opus r7” summary. It reports exit 0, 5,002 passed, 29 skipped, clean Ruff, guard and all gates passing. Confirmation of `verified-content` and `verified-guard` was pending with the orchestrator. I did not query GitHub or rerun the full suite. No R16 scope remains uncovered.

## Ledger entry

Astra round 13 in `reviews/exam-5/ledger.yaml` records one new full solve for `frq`, all 68 page hashes, ten scores of 100 and no findings. The matching inventory is `reviews/exam-5/hashes-astra-r13.json`. This clears Astra only. Opus and Fable still need rounds on this exam hash.
