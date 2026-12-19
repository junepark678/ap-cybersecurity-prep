# Exam 1 · Opus · Round 5

## 1. Header

| Field | Value |
|---|---|
| Exam | exam-1 |
| Stage | opus |
| Round | 5 |
| Reviewer model | claude-opus-5-5 |
| Date | 2026-12-20 |
| Commit | `f6818dea44cf92cbf9b1c0c42a68227da00f4ce1` (fetched from `integrate/53`) |
| `exam_hash` | `9a66f0844447e48e18435561204cb2c0d1587cdad3209d68f9f382f8c9a7fec4` |
| `frq_hash` | `580af98a691357eae74379b9b1b2b7b2fe4fbc043522143be9a6b4d170306456` |
| Manifest hash | `2ecb5061eed7458fdf9e58bece2204136028d5c2815ce51bac626ecf3a8449c7` |
| Issue | #53 (batch-diversity fixes) |
| Scope | `changed`: items `exam-1-q24`, `exam-1-q34`, `exam-1-q59` and `frq`; criteria 1–9 and Overall; criterion 8 on section-i.pdf pp. 8, 12, 20; section-ii.pdf p. 2; explanations.pdf pp. 6, 8–15; scoring-guidelines.pdf p. 5; no removed pages; no unresolved findings |

I compiled and rendered exam 1 in the Debian TeX container (`render check: 0 failure(s)`). Then I ran `uv run apcy council next exam-1` on the host. It named stage `opus` and the scope above, which matches the task. The other 57 MCQs are unchanged at their hashes, so the earlier Opus full solves carry over under P34. Under R16 and P32, I rescored criteria 5, 7 and 9 over the whole exam. Under P31, the changed FRQ got a full re-solve.

## Clean-room attestations

- I worked only from this repository at the commit above and from general knowledge. I did not open, search for or fetch the course and exam description PDF or text from it, scratchpad discovery files, `bluebook-refs/`, `clones/`, `audits/`, reference screenshots, or the real exam app or its guides. I asked no one for a summary.
- I judged alignment against the clean index only: `specs/framework/unit-3.yaml`, `unit-4.yaml` and `skills.yaml`, for EKs 3.5.E.2, 3.4.D.1–3, 4.4.D.3 and skills 2.D and 3.D.
- Until my solves were saved I kept closed: `sealed/`, item records, `frq.yaml`, `package.json`, blueprints, verify output, ledgers and every report. After the freeze I read `reviews/batch/astra-r1.md` findings 01–08 with the FRQ matrix, the exam 1 ledger, and the other exams' records that the collision check needed. I did not read `reviews/exam-1/astra-r8.md`. Its approval appears in this report only from the ledger line.
- I wrote only this report, `hashes-opus-r5.json` and one ledger round.

## Evidence: blind solve and freeze

1. I read `section-i.pdf` pp. 8, 9, 11, 12 and 20, and all 19 pages of `section-ii.pdf`, from the bundle. The bundle's `section-i.pdf` is byte-identical to `build/exam-1/pdf/section-i.pdf`.
2. I wrote my solve table, with reasoning for each MCQ and a response for each FRQ subpart, and saved it at **2026-12-20T03:16:35+09:00**, sha256 `ef439f7baca848dc5a42b9eed3aaf1defd8e0d72741fae64277ef14ad0650c3b`. A copy is at `build/review-bundle/exam-1/opus/solve-table-opus-r5.yaml`.
3. Only then did I open `sealed/answer-key.pdf`, `sealed/scoring-guidelines.pdf`, `sealed/explanations.pdf`, the item records and `frq.yaml`.

Blind reasoning in brief:

- **Q24 → D.** EK 3.5.E.2 sets the pattern: every device in one area fails. The lounge shows it at 08:10 and 08:15 (9/9, then 8/8 failed). The hall kept 50 of 64 and 51 of 66 connected. A uses a raw count. B uses persistence, which the lounge shares. C uses recovery at 08:20, which the lounge also shows, so recovery cannot rule jamming out.
- **Q34 → D.** Ports are destination ports. Image delivery is served on TCP 8444 and arrives from 203.0.113.85, so the rule is Inbound TCP 8444. A uses the client port 52012. B repeats Rule 2 (page preview) and opens nothing new. C points the wrong way. Choosing TCP alone keeps UDP 8444 (delivery status) denied.
- **Q59 → B.** Eight different accounts fail within four seconds from four addresses outside 10.51.6.0/24, two accounts per address. An alert narrowed to one address sees two failures. A picks an address arbitrarily. C is false, because no address retries an account. D assumes a spray needs one source, which 4.4.D.3 rejects.
- **FRQ.** My response earns all 14 points (table below). For D(ii) I moved Rule 30 above Rule 20, kept Rule 10, Rule 20 (ALL) and Rule 40, and traced the printer, the desk, new print devices, 10.51.6.49 and other ports and protocols.

## 2. Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 24 | exam-1-q24 | `71536a6b5a4e` | D | D | yes | agree | - |
| 34 | exam-1-q34 | `0774ef6619a0` | D | D | yes | agree | - |
| 59 | exam-1-q59 | `595f011922db` | B | B | yes | agree | - |
| FRQ | frq | `580af98a6913` | 14/14 | 14 | yes | flawed | opus-r5-01 |

| Part | Points | Mine before guidelines | Mine after guidelines | Note |
|---|---:|---:|---:|---|
| A(i) | 1 | 1 | 1 | Online; S1 rows 6–10 and S2 row 2 |
| A(ii) | 1 | 1 | 1 | Second list, ipike, process 864, family names or anniversaries |
| B(i) | 1 | 1 | 1 | Lock pauses checking; at most four guesses per lock cycle |
| B(ii) | 1 | 1 | 1 | Lock at the third failure (06:40:05) refuses 06:40:07; add a possession factor. Matches the second earn example |
| C(i) | 1 | 1 | 1 | `w` in the others triad of release.csv |
| C(ii) | 1 | 1 | 1 | Outsiders could reorder or drop job numbers |
| C(iii) | 1 | 1 | 1 | `chmod 664 release.csv` |
| D(i) | 1 | 1 | 1 | Rules 20, 30 and 40 match; Rule 20 allows first; the log agrees |
| D(ii) | 1 | 1 | 1 | Move Rule 30 above Rule 20; full traffic trace |
| D(iii) | 1 | 1 | 1 | TCP still allowed by Rule 10; UDP now denied by the inserted rule instead of Rule 40 |
| E(i) | 1 | 1 | 1 | Ransomware; payment for the unlock key |
| E(ii) | 1 | 1 | 1 | 24 at 06:43:10, 36 at 06:43:18, notice 3 s later |
| E(iii) | 1 | 1 | 1 | Ticket jobs, approval-copy comparison, alert on any difference, 2 h ≤ 3 h |
| E(iv) | 1 | 1 | 1 | Quarantine isolates seal.bin while keeping it |
| Total | 14 | 14 | 14 | |

The FRQ verdict is `flawed` only because of the record defect in opus-r5-01. The key and the scoring are right.

### Independent recomputation (P12)

- **Q34** is `computed` (`firewall.service-addition`). I recomputed it by hand. Inbound TCP 8444 from .85 matches none of Rules 1–4, so without a new rule the default denial blocks it. After the addition only image delivery is admitted. `apcy verify exams/exam-1` passes, with 21 items script-verified.
- **Q24** changed from `computed` (`logs.radio-evidence`) to `kind: none`. That recipe returns the zone with no connected devices and the need for a scan. It cannot choose between the two "No" options, which give different reasons, so `none` is correct.
- **Q59** is `kind: none`. No recipe judges a scope recommendation for a distributed spray, so `none` is correct. I counted the rows myself: 8 accounts, 4 addresses, 2 each, within 02:14:01–02:14:04.
- **FRQ D(i) and D(iii)** are `computed` (`frq.firewall-verdict`). My hand trace agrees: .49 TCP 631 is allowed under the original table, and .17 TCP 631 is allowed under the table with the inserted rule. `apcy frq check` reports 3 script-verified and 11 judgment-only parts. **D(ii)** is `kind: none`, which is correct for a design task.

## 3. Scores

| Criterion | Score | Findings |
|---|---:|---|
| 1 Item correctness | 100 | - |
| 2 Framework alignment and calibration | 100 | - |
| 3 Distractor quality and answer spotting | 100 | - |
| 4 Novelty and leakage | 99 | opus-r5-01 (−1) |
| 5 Whole-exam construction | 100 | - |
| 6 FRQ and scoring guidelines | 100 | - |
| 7 Diversity inside the exam | 100 | - |
| 8 Presentation | 100 | - |
| 9 Other findings | 100 | - |
| Overall | 99 | Lowest of 1–9 |

### Per-criterion assessment

**C1 (100).** All three keys match my saved solves, each with exactly one defensible option. Every stated fact checks out against the stimuli, recount included: hall 14/64 and 15/66 failed, lounge 9/9 and 8/8; Q59's eight accounts from four addresses. Q24's opening sentence repeats EK 3.5.E.2 word for word. The FRQ model responses earn their points. The new D(ii) model, moving Rule 30 above Rule 20, satisfies S2 row 6 in full: the printer passes by Rule 10, the desk and new devices by Rule 20, .49 meets the deny first, and everything else falls to Rule 40.

**C2 (100).** Q24 traces to 3.5.E / 3.5.E.2 / skill 3.D. Q34 traces to 3.4.D / 3.4.D.1–2 / skill 2.D, with destination-port notation as 3.4.D.2 states it. Q59 traces to 4.4.D / 4.4.D.3 / skill 3.D. Q59's `ai_support: output-review` is honest, since the student judges an AI recommendation. FRQ D(ii) rests on 3.4.D.3 and 4.3.D ("a specific rule placed after a broader one … may never get to apply"). Difficulty and timing are plausible: Q24 medium at 65 s, Q34 hard at 84 s, Q59 medium at 80 s.

**C3 (100).** Every distractor is plausible and decidably wrong.
- Q24 C gives the right conclusion with a reason that the lounge refutes in the same log. It is the natural runner-up, and its explanation says why it loses.
- Q34 B (8443, the adjacent preview port) and A (the client port) are real confusions.
- Q59's distractors map to its three tags.

Options are parallel and free of absolutes. None of the three keys is the unique longest option (Q24: B longest; Q34: near-equal; Q59: D longest). Across the form the key is the unique longest in 6 of 60 items. `keys check --complete` and `lint style` pass.

**C4 (99).** The old decisions are gone:
- **Q24** no longer selects the zone with zero connections or asks for a noise scan. It asks whether a high but partial failure count meets the pattern, so it runs the opposite way from exam 2 A(i–ii). The FRQ now holds the only scan step.
- **Q34** has no UDP option, so the TCP-versus-UDP choice of exam 3 E(iii) is no longer tested. The decision is now server port versus client port. No other exam has a client/server port decision; I searched items, stimuli and FRQs in exams 2–5.
- **Q59** no longer contrasts rotating with single-account sources. It rejects narrowing to one source for a spray spread over four sources. Exam 3 B(ii) designs a per-source alert. Exam 4 q37 ranks accounts after a confirmed spray. No other exam asks this decision.
- **FRQ D(ii)** no longer narrows an overbroad source. It reorders a shadowed host denial. Exam 2 B(ii) narrows /16 to /28. Exam 5 C(ii) adds a missing exception before the final deny. Exam 3 E fixes direction and protocol, and exam 4 E fixes a port. Exam 2 q01 places a new broad deny after its permits, and exam 2 q54 predicts a partly shadowed deny without repairing it. These sit near D(ii) under EK 3.4.D.3, but none repairs a host denial by moving it ahead of a general allow. I found no new collision.

`apcy dupes` reports 0 failing, 0 waived, 0 reported pairs and 0 leak candidates. I read `build/dupes.md` and `build/leaks.md`. A manual leak pass found nothing: Q24 and Q25 share a set, but Q24's reasoning does not decide Q25's transfers; Q34 versus Q33; Q59 and the FRQ share account names only. One deduction remains: **opus-r5-01**, the stale D(ii) fingerprint.

**C5 (100).** I read all 20 Section I pages and all 19 Section II pages.
- Reading load is 5,941 words, within 5,500–7,000 and −4.0% from the five-exam mean of 6,191.6 (limit ±8%).
- Estimated time is 3,991 s, at most 4,400.
- `blueprint conform --complete` passes on each exam and on all five together. `keys check --complete` passes on each and together, and `blueprint check` passes.
- Keys at Q24 D, Q34 D and Q59 B are unchanged, so the grid is unchanged.
- The README counts and hashes are reproduced by `tests/test_exam_readme.py exam-1`.

**C6 (100).**
- Every scored behaviour is asked for in a printed prompt. D(ii)'s prompt names "the full service access policy in S2" and asks for order, required traffic and prohibited traffic, which matches the +1 line.
- The new S2 row 6 rules out the earlier narrowing answer: "open to every source except one the operator refuses". The guidelines say so in both the no-earn rule and the scorer note.
- The earn and no-earn examples fall on the right sides. Putting Rule 30 first is valid, because Rule 10 never matches .49. Removing Rule 20 loses the desk.
- D(iii) still cites S2 row 6 only for the printer's address, which the new text keeps.
- The timeline across S1, S4, S5 and S6 holds: each S4 ALLOW from the desk comes 1–4 s before its S1 process, .49 has no password check, release.csv was saved at 06:41 and listed at 06:42.

**Realism of S2 row 6.** Asked for in the task. The policy is realistic for an internal print server. IPP on 631 is often left open on a station LAN because printers and terminals are added ad hoc. Refusing one suspect host during an investigation is ordinary containment. Two non-deducted observations:
- "every source" is not limited to the station network. That is permissive but plain, and it is what blocks a /24 narrowing. The +1 line ("keeps that allow for other sources") already scores such a narrowing as no credit.
- "Refuse 10.51.6.49 … while the investigation continues" sits beside an S3 Rule 30 that was already in effect during the shift. Read with the S2 caption, it can suggest the refusal was configured before the post-incident review. Nothing says when the investigation began, so it is not a contradiction. "Keep refusing 10.51.6.49 …" would remove the wrinkle.

**C7 (100).** I grouped the whole form by LO and decision.
- Password items each turn on a different decision: Q8 threshold lookup, Q28 lockout versus offline hashes, Q30 unrecognised device, Q59 distributed spray scope, FRQ A online tailored list, FRQ B lockout and factor.
- Firewall items do too: Q13 state table, Q32 unfiltered route, Q33 outbound match, Q34 server port, Q50 change action, FRQ D shadowing, reorder and insertion.
- Wireless items: Q24 pattern test and Q25 test effect.
- D(i) diagnose followed by D(ii) repair is a natural pair, and D(iii) adds protocol matching, so the three D parts do not repeat work.
- Q24, Q34 and Q59 changed no keys, so key letters still follow no content pattern.

**C8 (100).** I inspected all 14 changed pages rasterised at 150 dpi (list under Coverage). Text, tables and the wrapped log lines (Q59 → markers) are legible, unclipped and correctly numbered. Set headers and "continue" footers are correct. The explanations are student-facing, free of production notes, and agree with the records (`option_evidence` matches the explanation lines word for word). Scoring-guidelines p. 5 shows the new D(ii) text in full, with no overflow.

**C9 (100).** Light verification under step 4a. I did not run `make check`. This commit has no published `verified-content`/`verified-guard` statuses yet, and the orchestrator runs the full local gate on the PR before merging. Commands run on the host, all exit 0, over exams 1–5:
- `apcy validate`, `apcy verify`, `apcy blueprint conform --complete`, `apcy keys check --complete`, `apcy compile` and `apcy compile --check`, plus `tests/test_exam_readme.py exam-N`, which are the exam README commands except `make setup && make check` and the `--write` form. `make setup` was run.
- `apcy dupes`, `apcy frq check exams/exam-1/frq.yaml`, `apcy frq gate`, `apcy lint style` (warnings only on fixtures), `apcy lint safety`, `apcy registry check` and `apcy blueprint check`.
- `uv run python -m pytest -q tests/test_exam_1_evidence.py tests/test_exam_plans.py`: 121 passed.
- `apcy guard` fails only on the PDFs that my container render wrote under the git-ignored `build/`. With `build/` moved outside the tree it passes. No tracked file is flagged.

Identifiers are fictional (203.0.113.0/24 is a documentation range; 10.51.x is private). The content is introductory and defensive. Directions are unchanged.

## 4. Findings

### opus-r5-01 · FRQ D(ii) fingerprint still names the removed repair

- **Criterion:** 4. **Severity:** Minor. **Deduction:** −1.
- **Location:** `exams/exam-1/frq.yaml`, part D sub ii, `fingerprint.concept: bound-the-general-allow`.
- **Rule:** 6.7. The `fingerprint` describes the item as drafted (C4 for the fingerprint).
- **Finding:** The #53 revision changed D(ii) from limiting the general allow's source to moving the 10.51.6.49 denial ahead of it. The earn rule id is now `refusal-first`, and the no-earn rule now rejects "narrowing the general allow to named clients". The concept label was left unchanged. It still describes bounding the general allow, which is the repair the part now scores as no credit and the decision that batch-astra-r1-01 asked to remove. Fingerprints feed `apcy dupes`' same-LO comparison and the batch decision tables, so the label records the old decision.
- **Verified by:** reading `frq.yaml` at this commit, and `git diff a9d613e f6818de -- exams/exam-1/frq.yaml`, which shows the earn rules, examples and notes changed and the fingerprint untouched. The other 4.3.D FRQ fingerprints in exams 2–5 differ from both labels, so no dupes match is hidden today.
- **Candidate fix:** `concept: reorder-shadowed-host-denial` (or similar). Keep `task_shape: document`, `evidence_kind: table-row` and `direction: remedy`.
- **Status:** open.

### Objections considered and not recorded (P16)

- **Q24 option C has a true premise and the right conclusion.** The question asks about "those two hall reports". C reasons from a third report, and the lounge row shows the reason does not separate jamming from non-jamming. It is decidably wrong, and `judgment: false` fits a non-"best" stem (rule 3.8).
- **The Q34 stimulus still lists Delivery status, UDP 8444.** No option tests the protocol now. The row backs "preserving the restrictions on other services" and the D evidence line. The stimulus pairing that batch-astra-r1-04 described remains as background only. I leave any residual weight to the batch stage.
- **Q59 against exam 3 B(ii).** Exam 3 designs a per-source alert for a single-source spray. Q59 shows that a one-source scope misses a spread spray. The two complement each other and do not repeat a decision.
- **The S2 row 6 timing wording** is noted under C6. There is no contradiction, so no deduction.

### Earlier findings

There were no open or disputed Opus findings. `council next` lists none unresolved, and opus-r3-01 was closed as fixed in round 4.

## 5. Coverage

- **Solved in full:** Q24, Q34, Q59 and the FRQ (all 14 subparts). The other 57 MCQs carry their earlier Opus full solves at unchanged hashes (P34).
- **Read in full for C5, C7 and C9:** section-i.pdf pp. 1–20 and section-ii.pdf pp. 1–19 (text), and `sealed/scoring-guidelines.pdf` pp. 1–7 (text).
- **Rasterised at 150 dpi and inspected for C8:**
  - section-i.pdf pp. 8, 12, 20
  - section-ii.pdf p. 2
  - explanations.pdf pp. 6, 8, 9, 10, 11, 12, 13, 14, 15
  - scoring-guidelines.pdf p. 5
- **Not inspected as images this round:** unchanged pages outside the `council next` list, including answer-key.pdf, answer-sheet.pdf and score-worksheet.pdf. P33 does not require them, and their page hashes match the earlier inventory.
- **Item records read after the freeze:** q24, q34, q59, `frq.yaml`, `exam-1-s03` (services rows); exams 2–5 FRQ 4.3.D parts; exam 2 q01, q54 and FRQ A; exam 3 FRQ B; exam 4 q37, q44.
- **Not done:** `make check` (step 4a), and no mutation or permutation sweeps.

## 6. Ledger entry

The round is appended to `reviews/exam-1/ledger.yaml`. It covers the four items in scope, opus-r5-01 open under criterion 4, scores 100 except C4 and Overall at 99, and all 65 `pages` rows from `build/exam-1/pdf/pages.json`. The hashes file is `reviews/exam-1/hashes-opus-r5.json`, a copy of `build/exam-1/hashes.json`.
