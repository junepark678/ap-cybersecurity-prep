# Exam 1 · Opus · Round 4

## 1. Header

| Field | Value |
|---|---|
| Exam | exam-1 |
| Stage | opus |
| Round | 4 |
| Reviewer model | claude-opus-5-5 |
| Date | 2026-12-19 |
| Commit | `0d718669ee268aa4ea400fb1e47a59c55c0f94f1` |
| `exam_hash` | `a282153edfa8b46dd639c342fa850977d41bea3f59fb25bdd027e6a18dfc373d` |
| `frq_hash` | `c4cf7bdc6b882497a8674d372c35067aca6f9c85ebc343302b20ed7c88b2809c` |
| Manifest hash | `2ecb5061eed7458fdf9e58bece2204136028d5c2815ce51bac626ecf3a8449c7` |
| `hashes.json` sha256 | `ab8894a19ad74fa8e0bf897a15de944a8cac84007ca4f6459e821d02579ae1a6` |
| Review brief sha256 | `ddc09a4708754c76dd16d561d0c0ddb4e84121534f96fc376837e4b983eddd27` |
| PDF inventory digest (sha256 of `out/SHA256SUMS`) | `cd65d923675d1a999963ed95ec301a1f5e0236390f6807551982afd0c0b69e2b` |
| Scope | `changed`: item `frq`; criteria 1–9 and Overall; criterion 8 on `section-ii.pdf` page 2; no removed pages; unresolved finding `opus-r3-01` |

The scope comes from `verified-scope.json` and the bundle's `next.json`, and both agree. The 60 MCQs are unchanged at their hashes, so their Opus full solves carry over under P34. Opus r3 scored C2 and Overall at 96 and every other criterion at 100.

## Clean-room attestations

- I worked only from the frozen tree `[local archive path redacted]`, `../verified-scope.json` and `../out/exam-1/pdf` (plus `../next.json`, which repeats the scope). Only after the freeze did I open `../opus-after-freeze.json`, `../build-evidence.json`, `../offline.log` and `../out/SHA256SUMS`.
- I did not open, search for or fetch the course and exam description PDF or any text from it, any scratchpad discovery file, reference screenshots, any third-party exam-app clone, the real exam app or its guides.
- I did not open `audits/`, `reviews/`, any earlier report, the live checkout, GitHub or any outside source. I started no delegate or subagent and asked no one for a summary.
- `apcy council status exam-1` reads the ledger. I read only the Opus stage summary it printed: 3 rounds, `frq` missing, `opus-r3-01` unresolved, and C2 and Overall at 96. All of that was already in the brief.
- Alignment was judged against the clean index only: `specs/framework/unit-1..5.yaml`, `skills.yaml`, `specs/scope-boundaries.md` and `specs/exam-format.md`.
- I wrote only inside `src/build/opus-r4/`, with `TMPDIR` set there. I made no ledger edits.

## Evidence: blind solve and freeze

Order of work:

1. Read `section-ii.pdf`, sha256 `3626b74c…cd5c5`, identical in `out/` and in the bundle.
2. Wrote `blind-response.md`, `tentative-scores.yaml` (14/14) and `solve-table.yaml`.
3. Made those files read-only and hashed them at **2026-12-19T19:11:47+09:00**:

| File | sha256 |
|---|---|
| `blind-response.md` | `5bc99bbb25209e8c44d13448fe48cd5148a96b74e768f0d9eb55a05281a7f4eb` |
| `tentative-scores.yaml` | `f811da9bf3442a640e2362084f967116ea8a2bcb387d20d541c2047babb508a2` |
| `solve-table.yaml` | `022e53ee53f957b7050c750e8f0fea7d9ffe4241c604b63086d3a39e2f35d3f3` |

4. Only then did I open `sealed/`, `frq.yaml`, the blueprint, the post-freeze JSON files and the gate output.

Blind response in brief (the frozen file holds the full text):

- **A(i):** online. Five failures for ipike on release[864] two seconds apart (S1 6–10), and S2 row 2 says the program submitted the list entries *to the service*.
- **A(ii):** the second list; ipike, process 864; family names and anniversaries of Inez Pike.
- **B(i):** at most 4 checks, then a 5-minute refusal, counted across connections. That is about 4 per 5 minutes instead of unlimited, and the 06:40:09 attempt would be refused.
- **B(ii):** lock after the 3rd failure. The 06:40:05 failure locks out 06:40:07. Add a possession factor (an issued token or authenticator code).
- **C(i):** release.csv, the `w` in the final (others) triad of `-rw-rw-rw-`.
- **C(ii):** removing others' write keeps everyone reading the file. A non-member could now reorder, delete or duplicate job numbers; after the change they could not.
- **C(iii):** `chmod 664 release.csv` (equivalently `chmod o-w release.csv`).
- **D(i):** Rules 20, 30 and 40 match. Rule 20 is first, so the request is allowed and the logged ALLOW agrees with S3.
- **D(ii):** Rule 20's source becomes 10.51.6.52, inserted before the old rule is removed. Rule 30 is redundant. Rule 40 stays last. I traced required and prohibited traffic against S4.
- **D(iii):** S4 row 8 (TCP) is still allowed by Rule 10. S4 row 7 (UDP) misses Rule 10 and is now blocked by the inserted rule instead of Rule 40. Neither verdict changes.
- **E(i):** ransomware, because the notice demands payment for the key that unlocks the files.
- **E(ii):** 24 at 06:43:10, another 36 at 06:43:18, and the notice 3 s after the last report.
- **E(iii):** ticket jobs, using the approval-copy comparison and alerting on any difference. Justified by the S6 damage, restricted passenger data, the whole run being invalidated, and 2 h ≤ 3 h (4 h and 6 h are over budget).
- **E(iv):** quarantine isolates seal.bin so it cannot run or be opened, while it is kept for analysis.

## 2. Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| FRQ | frq | `c4cf7bdc6b88` | see blind response | scoring guidelines | yes | agree | opus-r3-01 (fixed) |
| 1–60 | exam-1-q01 … q60 | unchanged | carried over (P34) | — | yes (Opus earlier round) | carried over | - |

| Part | Points | Before guidelines | After guidelines | Note |
|---|---|---|---|---|
| A(i) | 1 | 1 | 1 | Online, plus the S1 pattern and the S2 row 2 submission (earn rule `online-dictionary-guessing`) |
| A(ii) | 1 | 1 | 1 | Second list, ipike, 864, family names and anniversaries |
| B(i) | 1 | 1 | 1 | Temporary refusal lowers the guessing rate |
| B(ii) | 1 | 1 | 1 | Matches earn example 2 (three failures, 06:40:05 → 06:40:07, token) |
| C(i) | 1 | 1 | 1 | `w` in the others triad. I wrote "ninth permission character", but it is the 9th character of the mode string (8th of the permission bits); the triad description alone earns |
| C(ii) | 1 | 1 | 1 | A specific reorder, delete or duplicate is prevented |
| C(iii) | 1 | 1 | 1 | `chmod 664 release.csv`, an earn example |
| D(i) | 1 | 1 | 1 | 20, 30, 40 match; 20 decides |
| D(ii) | 1 | 1 | 1 | Ordered, both clients kept, everything else denied |
| D(iii) | 1 | 1 | 1 | Both deciding rules given; verdicts unchanged |
| E(i) | 1 | 1 | 1 | Ransomware plus the payment-for-key demand |
| E(ii) | 1 | 1 | 1 | 24 at :10, 36 at :18, 3 s |
| E(iii) | 1 | 1 | 1 | Local comparison on ticket jobs, a trigger, the incident, sensitivity, the run, the cost |
| E(iv) | 1 | 1 | 1 | Containment of the retained file |
| **Total** | **14** | **14** | **14** | |

### Independent recomputation (P12, rule 6.4)

- **C(iii):** 666 minus the others' write value 2 gives 664 = `rw-rw-r--`. This matches the computed `verification.command: chmod o-w release.csv`.
- **D(i):** the packet is TCP 631 from 10.51.6.49. It misses Rule 10 on source and matches 20, 30 and 40, so Rule 20 allows it. This matches `expect: allow`.
- **D(iii):**
  - The TCP 631 request from .17 matches Rule 10, which sits above the inserted rule, so it is allowed. This matches the hook.
  - The hook does not cover the UDP request. I recomputed it by hand: Rule 10 fails on protocol, and the inserted deny on 631 for all protocols matches. Without the insertion, Rule 40 denies it, so it stays BLOCK.
- **E(ii):** 24 + 36 = 60, which equals the "60 approved ticket jobs" in S6 row 3. 06:43:21 − 06:43:18 = 3 s.
- **B(ii):** the original proposal first blocks the 5th attempt (06:40:09). A threshold of 3 blocks 06:40:07. famari's single failure is unaffected.
- **Score worksheet:**
  - 37 × 70/60 + 9 × 30/14 = 43.1667 + 19.2857 = 62.45%, as printed.
  - 60/60 and 14/14 give 100.00%.

## 3. Scores

| Criterion | Score | Findings that lowered it |
|---|---|---|
| 1 Item correctness | 100 | - |
| 2 Framework alignment and calibration | 100 | - (opus-r3-01 fixed) |
| 3 Distractor quality and answer spotting | 100 | - |
| 4 Novelty and leakage | 100 | - |
| 5 Whole-exam construction | 100 | - |
| 6 FRQ and scoring guidelines | 100 | - |
| 7 Diversity inside the exam | 100 | - |
| 8 Presentation | 100 | - |
| 9 Other findings | 100 | - |
| Overall | 100 | Lowest of 1–9 |

### Per-criterion assessment

**C1 (100).**

- My frozen solve agrees with the guidelines on all 14 parts.
- Every stated fact in S1–S6 holds against the others:
  - S4 ALLOW lines precede each S1 desk sign-in by 4 s (06:31:11/15, 06:36:16/20, 06:40:00/01, 06:41:24/28).
  - release.csv's 06:41 mtime in S5 matches S6 row 1 (06:41:40).
  - The S5 listing at 06:42 comes before the fares.txt revision at 06:43:06.
  - 24 + 36 = 60.
  - The S3 first-match results equal the S4 verdicts for every row: .63/443 → 40 BLOCK, .17/UDP → 40 BLOCK, .63/UDP → 40 BLOCK, .49/443 → 40 BLOCK, .49/TCP 631 → 20 ALLOW.
- Every cited row holds the evidence its claim needs.
- The 60 unchanged MCQs carry over (P34).

**C2 (100).** Under P30 I rechecked opus-r3-01 against the current record; the finding is fixed (see Findings).

- A(i) now carries `lo: [4.4.D]` and skill 3.D:
  - Its earn rule (classify the attempts as online, from the S1 failures and the S2 submission) is the action in 4.4.D ("use authentication evidence to recognize possible password attacks"). It rests on 4.4.D.1 (repeated failures for one account → online guessing) and 4.4.D.5 (logs cannot show offline guessing).
  - The scope-boundaries rule supports it: "lockout and authentication logs apply to online attempts".
- A(ii) carries `[1.2.B, 4.4.D]`:
  - It has to name the tailored list and the personal information behind it, which is 1.2.B.1 and 1.2.B.2 (family names and anniversaries, a tailored dictionary).
  - It ties the list to the account and process from the sign-in log (4.4.D).
- `assessed_lo` is still the union and still includes 1.2.B. `apcy validate` passes.
- The other parts' LO and skill actions all hold:

  | Part | LO / EK | Skill |
  |---|---|---|
  | B(i) | 4.2.D.5 | 2.A |
  | B(ii) | 4.2.C.1/3/4/6, 4.2.D.5 | 2.B |
  | C(i–iii) | 5.2.D.2/3/6/7 | 2.C / 2.C / 2.D |
  | D(i–iii) | 4.3.D.2/4 | 2.C / 2.D / 2.C |
  | E(i) | 4.1.B.2 | 3.D |
  | E(ii) | 4.4.A.1/4 | 3.D |
  | E(iii) | 5.6.B.1/2 | 3.B |
  | E(iv) | 4.3.B.1/2 | 2.A |

- Nothing the guidelines require lies outside the index.

**C3 (100).** No MCQ is in scope and none changed. FRQ parts have no options.

**C4 (100).**

- `apcy dupes` (output in `build/opus-r4/dupes/`) reports 385 items and 70 FRQ parts, with 0 failing, 0 waived, 0 reported and 0 leak candidates. I read both `dupes.md` and `leaks.md`.
- The change adds the pair A(i)–q59 on 4.4.D:
  - q59 decides whether the evidence is spraying from one source or single-account repetition, and which source to keep in the alert.
  - A(i) decides online versus offline testing.
  - The decisions differ, and neither gives the other away.
- I also rechecked q30 (Inez Pike, 1.2.A, an atypical-device cluster) against A(ii). They ask different decisions, and q30 says nothing about recovered lists.
- No changed FRQ wording names an MCQ answer.

**C5 (100).**

- Section II directions say 6 sources, 50 minutes, parts A–E and 14 points. The worksheet weights are 70/30 with ×70/60 and ×30/14.
- The FRQ matches `blueprints/exam-1.yaml`:
  - device and source kinds log/table/table/log/table/log;
  - every part's verb, skill, LO and fingerprint;
  - split 2/2/3/3/4 (R3 is written as an assumption in `exam-format.md` and `blueprint-rules.md`).
- Section I counts recounted from the records equal the README. These include 60 items, 16 in 5 sets, est. 4,003 s (≤ 4,400), and the unit, topic, skill, difficulty and key counts.
- `blueprint conform --complete`, `keys check --complete` and `blueprint check` pass.
- R6 values are written as assumptions in the README.

**C6 (100).**

- Every scored behaviour is asked for in its printed prompt.
- The model responses earn their points.
- Each earn and no-earn example falls on the right side.
- The notes state independence, and no point depends on an earlier one.
- The Write command works.
- `frq check` passes with 3 script-verified and 11 judgment-only parts, and `frq gate` passes.

**C7 (100).** I re-read the FRQ fingerprints against the MCQs on shared LOs (q01, q03, q05, q07, q08, q30, q37, q48, q50, q54, q58, q59). Their decisions differ, and no run of identical work appears.

**C8 (100).**

- I viewed `section-ii.pdf` page 2 at 150 dpi. The S2 table (10 rows) is legible, with no clipping, a correct header and footer, and page number 2.
- The doubled rule under the table is the end-of-source separator. It looks the same on page 3, so it is not a defect.
- Row 2 now reads "...matched the desk program's record of submissions to the account and times in the sign-in log...", which matches `frq.yaml`.
- Page inventory:
  - `pages.json` holds 65 rows (section-i 20, section-ii 19, explanations 15, scoring-guidelines 7, answer-key 2, answer-sheet 1, worksheet 1).
  - It is identical to `build/exam-1/pdf/pages.json`.
  - `sha256sum -c SHA256SUMS` verifies all 74 files.

**C9 (100).**

- `build-evidence.json` for commit `0d71866` records:
  - `uv sync --locked && uv run --locked apcy guard` passed;
  - `make setup && make check` passed (4,425 passed, 24 skipped, 22 gates including council check);
  - the offline ENV-PDF qualify passed (42 render checks, 0 failures; `offline.log` sha256 `ee5fa41e…6f1616` matches its record);
  - `sha256sum -c` passed for 74 files.
- My own runs (logs in `build/opus-r4/gates/`):
  - all exit 0: `validate`, `verify` (22 script-verified, 38 conceptual), `frq check`, `frq gate`, `blueprint conform --complete`, `keys check --complete`, `blueprint check`, `registry check`, `lint safety`, `lint style` (fixture warnings only), `dupes`, `council check`;
  - `compile -o build/opus-r4/compile` reproduces `hashes.json`, `key.csv`, `alignment.csv` and `package.json` byte for byte, and `compile --check` passes;
  - `tests/test_exam_readme.py` passes;
  - `tools/readme_counts.py --check` passes.
- Fictional identifiers are in private ranges, and the content is introductory and defensive.
- Per instruction, I did not run guard on generated outputs.

## 4. Findings

| Id | Criterion | Severity / deduction | Location | Rule | Status |
|---|---|---|---|---|---|
| opus-r3-01 | 2 | Major, was −4 → 0 | `exams/exam-1/frq.yaml` part A(i) `lo` | 4.13 | **fixed** |

**opus-r3-01: fixed.**

- **Previous finding:** A(i) was tagged LO 1.2.B, but its earn rule and scorer note assess only online testing and leave the list's choice and contents to A(ii). So 1.2.B held no assessed action in A(i).
- **Verified now:** `frq.yaml` A(i) has `lo: [4.4.D]`, and `blueprints/exam-1.yaml` A(i) also has `lo: [4.4.D]`. The earn rule, model response and notes assess online classification from authentication evidence, which is the action of 4.4.D (EKs 4.4.D.1 and 4.4.D.5).
- **1.2.B is still covered:** it remains on A(ii), which assesses the tailored list and the personal information it was built from, and it remains in `assessed_lo`.
- **Supporting change:** S2 row 2 now ties the submissions to "the account and times in the sign-in log" without the process number, so A(ii) needs S1 for process 864. The prompt asks for this, and the evidence rows cite S1 6–10.
- `apcy validate` and `frq check` pass, so the rule 4.13 breach is gone.

**New findings:** none.

### Objections considered and not recorded (P16)

1. **E(iii) alternative: the "who opens" tool.**
   - The question is whether a student could defend alerting on an unexpected process opening ticket files.
   - Not recorded. The prompt asks for a check suited to the incident and the files. Ticket contents "must remain fixed until collection", so the approval-copy comparison detects exactly the observed damage.
   - The access tool would also fire on routine printer collection. The guidelines explicitly exclude it, and S2 row 10 says it reports "only who opens a file".
2. **A(ii) verb Identify against the 1.2.B verb Explain.** Rule 4.13 needs an assessed action, not a matching verb. Naming the personal information used to build the targeted list is the 1.2.B.2 content. Not a defect.
3. **S2 caption "no link between the sign-in attempts, the connections from 10.51.6.49 and the later damage".** It means no link among those three, and row 2 links the program to the sign-ins, which is a different pair. Consistent.
4. **D(iii)'s computed hook checks only the TCP packet against the original S3.** The result is still right because Rule 10 precedes the insertion. I recomputed the UDP half by hand. The judgment-only share is reported honestly (3/11).
5. **Reused account names (ipike, famari, hdaro) across S1 and q59, and Elmloop Transit in q58.** These all belong to the exam's own namespace, `registry check` passes, and none leaks an answer.

## 5. Coverage

| Read in full | Range |
|---|---|
| `section-ii.pdf` text | pp. 1–19 |
| `section-ii.pdf` rendered image | p. 2 (in scope), plus p. 3 for comparison |
| `scoring-guidelines.pdf` text | pp. 1–7 |
| `score-worksheet.pdf` text | p. 1 |
| `exams/exam-1/frq.yaml` | in full |
| FRQ plan in `blueprints/exam-1.yaml` | in full |
| `review-brief.md`, `content-rules.md`, `blueprint-rules.md`, `exam-format.md` | in full |
| `scope-boundaries.md` | the 4.2/4.4 rules |
| Framework LOs | the 10 FRQ LOs and 6 skills |
| MCQ records | q59 in full; the FRQ-LO MCQ stems listed under C7 |
| Section I records | counts recounted |
| Inventories, gates and evidence | `pages.json`, `SHA256SUMS`, gate logs, `build-evidence.json`, `offline.log`, `opus-after-freeze.json` |

**Not covered in this round, and why:**

- Section I item re-solves: unchanged hashes, carried over under P34.
- Rendered pages other than section-ii p. 2: their page content is unchanged per `next.json`, and their C8 coverage carries.
- The answer key and explanations: extracted but not re-read, because MCQ content is unchanged.

**Limitations:**

- The frozen tree has no `.git`, so I could not show byte identity of the spec files with the certified commit `13f1685`. I relied on `framework check` in `make check` and on no reopen being recorded in `wall-log.md`.
- `pages.json` `sha256` values are renderer page digests, not PNG file hashes. I copied them unchanged as P36 directs.
- `round.yaml` validates against `schemas/review-ledger.schema.json` (wrapped as a one-round ledger and loaded with `apcy.yamlio`). Its `report` path `reviews/exam-1/opus-r4.md` exists only once the parent copies this report there, so I could not run `apcy council check` on the new entry.

## 6. Ledger entry

The bare, stage-first round is in `build/opus-r4/round.yaml`. It is schema-valid and includes all 65 `pages.json` rows:

```yaml
stage: opus
reviewer_model: claude-opus-5-5
date: 2026-12-19
exam_hash: a282153edfa8b46dd639c342fa850977d41bea3f59fb25bdd027e6a18dfc373d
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
  - {id: frq, hash: c4cf7bdc6b882497a8674d372c35067aca6f9c85ebc343302b20ed7c88b2809c, full_solve: true}
findings:
  - {id: opus-r3-01, status: fixed, item: frq, criterion: "2", summary: "Part A(i) now carries only LO 4.4.D, whose EKs 4.4.D.1 and 4.4.D.5 its online-testing earn rule assesses; 1.2.B stays on A(ii) (rule 4.13)."}
report: reviews/exam-1/opus-r4.md
pages:   # 65 rows, see round.yaml
```
