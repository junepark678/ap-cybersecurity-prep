# Exam 1 · Opus · Round 6

## 1. Header

| Field | Value |
|---|---|
| Exam | exam-1 |
| Stage | opus |
| Round | 6 |
| Reviewer model | claude-opus-5-5 |
| Date | 2026-12-20 |
| Commit | `93c312f869c2179e82fb01c015873038d0263471` (fetched from `integrate/53`) |
| `exam_hash` | `75cbff9f99fc1f0e53c06440d33d49a4928993b1cfd959b22d9712c72dac4693` |
| `frq_hash` | `1eed74a47d2015a66d2466a0a9a89bd3e66572365c7adc62aabe072c91da426d` |
| Manifest hash | `2ecb5061eed7458fdf9e58bece2204136028d5c2815ce51bac626ecf3a8449c7` |
| Issue | #53 |
| Scope | `changed`: item `frq`; criteria 1–9 and Overall; criterion 8 on no pages (none changed, none removed); unresolved finding `opus-r5-01` |

I compiled and rendered exam 1 in the Debian TeX container (`render check: 0 failure(s)`). Then I ran `uv run apcy council next exam-1` on the host. It named stage `opus`, the item `frq`, an empty criterion-8 page list with no removed pages, and `opus-r5-01` as unresolved. That matches the task.

The only content change since round 5 is commit `1a89c02`. It changes FRQ D(ii)'s `fingerprint.concept` from `bound-the-general-allow` to `reorder-shadowed-host-denial` in `exams/exam-1/frq.yaml`, `blueprints/exam-1.yaml` and `blueprints/frq-matrix.yaml`. It also updates the README hashes and the freeze hashes in `tests/test_blueprint_freeze.py`. No printed text changed. All 60 MCQ hashes equal those in `hashes-opus-r5.json`, so the earlier Opus full solves carry over under P34. Under P31, the changed FRQ got a full re-solve. Under P32, I rescored criteria 5, 7 and 9 for the whole exam.

## Clean-room attestations

- I worked only from this repository at the commit above and from general knowledge. I did not open, search for or fetch the course and exam description PDF or text from it, scratchpad discovery files, `bluebook-refs/`, `clones/`, `audits/`, reference screenshots, or the real exam app or its guides. I asked no one for a summary.
- Until my solve was saved, I kept closed: `sealed/`, item records, `frq.yaml`, `package.json`, blueprints, verify output, ledgers and every report, including `astra-r9.md`.
- I wrote only this report, `hashes-opus-r6.json` and one ledger round.

## Evidence: blind solve and freeze

1. I read all 19 pages of the bundle's `section-ii.pdf`.
2. I wrote a response for every FRQ subpart in the bundle's `solve-table.yaml` and saved it at **2026-12-20T03:33:52+09:00**, sha256 `7a041c0db3b8a309078919ed4c467c5adf0711930f3061cf067a5d55b1a3eba4`. A copy is at `build/review-bundle/exam-1/opus/solve-table-opus-r6.yaml`.
3. Only then did I open `sealed/scoring-guidelines.pdf`, my round 5 report, the ledger, the diff since round 5 and `astra-r9.md`.

## 2. Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| FRQ | frq | `1eed74a47d20` | 14/14 | 14 | yes | agree | - |

| Part | Points | Mine before guidelines | Mine after guidelines | My response in brief |
|---|---:|---:|---:|---|
| A(i) | 1 | 1 | 1 | Online. The service logged five failures for ipike two seconds apart (S1 rows 6–10), and the program submitted list entries to the service (S2 row 2). |
| A(ii) | 1 | 1 | 1 | The second list, ipike, process 864, family names or anniversaries. |
| B(i) | 1 | 1 | 1 | Four failures in 60 s lock the account for 5 min across connections. That cuts guessing from about one try every 2 s to about four tries per lock cycle. |
| B(ii) | 1 | 1 | 1 | Lock at the third failure (06:40:05), which refuses the 06:40:07 retry; the proposal first blocks 06:40:09. Also require a possession factor (token or authenticator code). |
| C(i) | 1 | 1 | 1 | release.csv: the `w` in the others triad. |
| C(ii) | 1 | 1 | 1 | A user outside spoolsrv and elmops could no longer reorder or drop job numbers. |
| C(iii) | 1 | 1 | 1 | `chmod o-w release.csv` (or `chmod 664 release.csv`). |
| D(i) | 1 | 1 | 1 | Rules 20, 30 and 40 match. Rule 20 allows first, so the logged ALLOW agrees. |
| D(ii) | 1 | 1 | 1 | Move Rule 30 above Rule 20. Traced the printer, the desk, new devices, 10.51.6.49 and other ports and protocols. |
| D(iii) | 1 | 1 | 1 | UDP now meets the inserted denial in place of Rule 40. TCP still passes at Rule 10. Neither verdict changes. |
| E(i) | 1 | 1 | 1 | Ransomware: payment demanded for the unlock key. |
| E(ii) | 1 | 1 | 1 | 24 at 06:43:10, 36 more at 06:43:18, and the notice 3 s later. |
| E(iii) | 1 | 1 | 1 | Ticket jobs, compared with the approval copy; alert on any difference. One check costs 2 h, within the 3 h budget. |
| E(iv) | 1 | 1 | 1 | Quarantine isolates seal.bin from execution or access while keeping it on the server. |
| Total | 14 | 14 | 14 | |

Each response matches an earn example or the +1 line. B(ii) matches the second earn example. The scoring guidelines are byte-identical to round 5 (every page hash unchanged), so my round 5 checks of the examples and scorer notes still hold.

### Independent recomputation (P12)

- **D(i) and D(iii)** are `computed` (`frq.firewall-verdict`). My hand trace agrees: 10.51.6.49 on TCP 631 is allowed under the original table by Rule 20. Under the table with the inserted rule, 10.51.6.17 on TCP 631 is allowed by Rule 10 and on UDP 631 is denied by the inserted rule. `apcy frq check exams/exam-1/frq.yaml` reports 3 script-verified and 11 judgment-only parts.
- **D(ii)** is `kind: none`, which is correct for a design task.

## 3. Scores

| Criterion | Score | Findings |
|---|---:|---|
| 1 Item correctness | 100 | - |
| 2 Framework alignment and calibration | 100 | - |
| 3 Distractor quality and answer spotting | 100 | - |
| 4 Novelty and leakage | 100 | opus-r5-01 fixed |
| 5 Whole-exam construction | 100 | - |
| 6 FRQ and scoring guidelines | 100 | - |
| 7 Diversity inside the exam | 100 | - |
| 8 Presentation | 100 | - |
| 9 Other findings | 100 | - |
| Overall | 100 | Lowest of 1–9 |

### Per-criterion assessment

**C1 (100).** My saved FRQ response earns 14 of 14 and agrees with every model response. No printed fact changed, and my round 5 recount of S1, S4, S5 and S6 still applies. The 57 unchanged MCQs and Q24, Q34 and Q59 carry their Opus full solves at unchanged hashes.

**C2 (100).** D(ii) still traces to 4.3.D and skill 2.D, with `source_refs: [S2, S3]`. The new concept label describes that decision. The fingerprint is the only plan field that changed, and `blueprint conform --complete` passes against the updated frozen plans.

**C3 (100).** The FRQ has no options, and the MCQs are unchanged. `keys check --complete` passes on each exam and on all five together.

**C4 (100).** opus-r5-01 is fixed. The D(ii) concept now reads `reorder-shadowed-host-denial`, which names the repair the part scores: moving the 10.51.6.49 denial ahead of the general TCP 631 allow. `bound-the-general-allow` no longer appears anywhere in `exams/` or `blueprints/`. The new label appears only in exam 1's `frq.yaml`, `blueprints/exam-1.yaml` and `blueprints/frq-matrix.yaml`, and those three agree.

I compared it with the nearby firewall fingerprints:
- Exam 1 D(i) is `shadowed-deny`, a diagnosis with direction `consequence`. D(ii) is a remedy, and the two parts form a diagnose-then-repair pair.
- Exam 2 q54 is `shadowed-outbound-deny`: predict, consequence.
- Exam 5's FRQ parts are `missing-allow-before-default-deny` and `limited-stockroom-exception`.
- Exam 3's is `unaffected-render-traffic`.

None repeats the reorder repair. `apcy dupes` reports 385 items and 70 FRQ parts: 0 failing, 0 waived, 0 reported pairs and 0 leak candidates. The batch FRQ matrix row for exam 1 now records the decision the part asks, which was the point of the finding.

**C5 (100).** No printed page changed, so my round 5 whole-exam read stands. I reconfirmed it with this round's gates:
- Reading load is still 5,941 words and the estimated time 3,991 s; the README test reproduces both.
- `blueprint conform --complete` and `keys check --complete` pass on each exam and on all five together.
- `blueprint check` passes for 5 blueprints.

The frozen plans changed only in the fingerprint line, and `tests/test_blueprint_freeze.py` passes with the new freeze hashes.

**C6 (100).** The prompts, guidelines, model responses and examples are unchanged; scoring-guidelines pages 1–7 match round 5 hash for hash. I scored my fresh response under them: 14 of 14. `apcy frq check` and `apcy frq gate` pass.

**C7 (100).** The whole-form grouping from round 5 still holds. The relabel makes the records match the decisions I grouped then: FRQ D diagnoses the shadowing, repairs it by reordering, and then traces an insertion. No key letter changed.

**C8 (100).** `council next` lists no changed or removed pages. All 65 rows in `build/exam-1/pdf/pages.json` match my round 5 `pages` rows by document, page and sha256. Under P33 no page needs fresh inspection, and my round 5 inspection of the then-changed pages covers the identical renders.

**C9 (100).** This is light verification under step 4a. I did not run `make check`. For it I cite the integration commit's published verified-content and verified-guard statuses on `93c312f`; I did not look them up myself (the orchestrator confirms them before merge). I ran these on the host after `make setup`:

- Over each of exams 1–5: `apcy validate`, `apcy verify`, `apcy blueprint conform --complete`, `apcy keys check --complete`, `apcy compile` and `apcy compile --check`. All exited 0. `verify` reports 21, 14, 15, 11 and 22 script-verified items for exams 1–5.
- `tests/test_exam_readme.py exam-N` for each exam. All exited 0. These are the exam README commands, except `make setup && make check`, the `--write` form and the PDF qualification container.
- `apcy validate` over all five exams together: ok (5 targets).
- `apcy dupes`, `apcy frq check exams/exam-1/frq.yaml`, `apcy frq gate`, `apcy blueprint check`, `apcy lint safety`, `apcy lint style` and `apcy registry check`. All passed.
- `uv run python -m pytest -q tests/test_exam_1_evidence.py tests/test_exam_plans.py tests/test_blueprint_freeze.py`: 122 passed.

The change touches records and tests only. Identifiers, directions and student-facing text are unchanged.

## 4. Findings

### opus-r5-01 · FRQ D(ii) fingerprint still names the removed repair

- **Criterion:** 4. **Severity:** Minor. **Deduction:** 0 (fixed; −1 in round 5).
- **Location:** `exams/exam-1/frq.yaml`, part D sub ii, `fingerprint.concept`.
- **Rule:** 6.7.
- **Status change:** open → **fixed**.
- **Reason:** At `93c312f` the concept is `reorder-shadowed-host-denial`, which is the candidate fix I suggested. It describes the repair the earn rule `refusal-first` scores. `task_shape: document`, `evidence_kind: table-row` and `direction: remedy` are kept. Both frozen plans carry the same fingerprint. The old label is gone from `exams/` and `blueprints/`. `dupes`, `blueprint conform --complete` and `tests/test_blueprint_freeze.py` all pass.
- **Verified by:** `git diff f6818de 93c312f -- exams blueprints`, which shows exactly the three one-line fingerprint changes. Also a repository grep for both labels, and the gate runs above.

### New findings

None.

## 5. Coverage

- **Solved in full:** the FRQ (all 14 subparts) at `frq_hash` `1eed74a47d20…`. The 60 MCQs carry their earlier Opus full solves at hashes identical to round 5 (P34).
- **Read in full this round:** section-ii.pdf pp. 1–19 and scoring-guidelines.pdf pp. 1–7 (text).
- **Criterion 8:** no pages in scope. All 65 page hashes match round 5; none was re-rasterised this round.
- **Records read after the freeze:** the diff of `exams/exam-1/frq.yaml`, `blueprints/exam-1.yaml`, `blueprints/frq-matrix.yaml`, `exams/exam-1/README.md` and `tests/test_blueprint_freeze.py` since round 5. I also read the `concept` fields of the firewall FRQ parts in exams 1–5 and `exams/exam-2/items/q54.yaml`.
- **Not done:** `make check` (step 4a), mutation or permutation sweeps, and the PDF qualification container in the README.

## 6. Ledger entry

The round is appended to `reviews/exam-1/ledger.yaml`. It covers `frq` with a full solve, gives opus-r5-01 status `fixed`, sets every score to 100, and includes all 65 `pages` rows from `build/exam-1/pdf/pages.json`. The hashes file is `reviews/exam-1/hashes-opus-r6.json`, a copy of `build/exam-1/hashes.json`.
