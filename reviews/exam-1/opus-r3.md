# Exam 1 · Opus · round 3

## 1. Header

| Field | Value |
|---|---|
| Exam | exam-1 |
| Stage | opus |
| Round | 3 |
| Reviewer model | claude-opus-5-5 |
| Date | 2026-12-19 |
| Commit | `d429b62b14648641496156fec667d1522f1d87f5` |
| `exam_hash` | `930963ce30dd143157b24cf3ba621ce50b25de7b04de207e02f2ec88ef916487` |
| `frq_hash` | `26c800dfb9b3488c2f935f19d65979b2c211872872ad38fdb5eb4e164d0efe85` |
| `hashes.json` sha256 | `6d52eddffb4b7931bb3dc1db05ce4200ca82d62283ea399f32e8fd9e5a4326f2` (equals verified-scope) |
| Review brief sha256 | `ddc09a4708754c76dd16d561d0c0ddb4e84121534f96fc376837e4b983eddd27` (equals verified-scope) |
| Scope | `changed`: item `frq` (full re-solve). Criterion 8 on changed pages section-ii.pdf p6, section-ii.pdf p7, scoring-guidelines.pdf p1; no removed pages. Criteria 5, 7, 9 for the whole exam (exam hash changed). |
| Carried | 60 MCQs, unchanged hashes since Opus R2 (P34). Opus R2 scored all criteria 100 with no open findings; no Opus finding to restate (P30). |

## 2. Solve table

Section I items are out of scope and carry over. FRQ rows: points before (tentative, frozen) and after reading the guidelines.

| Part | Item id | Hash (first 12) | My answer (summary) | Before | After | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|---|
| A(i) | frq | `26c800dfb9b3` | Online; five failures for ipike on release[864] 2 s apart + S2 row 2 program submitted list entries to the service | 1/1 | 1/1 | yes | flawed | opus-r3-01 |
| A(ii) | frq | `26c800dfb9b3` | Second list (Inez Pike's family names/anniversaries); ipike; release[864] | 1/1 | 1/1 | yes | agree | - |
| B(i) | frq | `26c800dfb9b3` | Lock after 4th failure/60 s for 5 min across connections: ~4 guesses per 5 min vs unlimited; 06:40:09 not checked | 1/1 | 1/1 | yes | agree | - |
| B(ii) | frq | `26c800dfb9b3` | Lock at 2nd failure (06:40:03), refusing 06:40:05 onward; plus possession factor (token/app code) | 1/1 | 1/1 | yes | agree | - |
| C(i) | frq | `26c800dfb9b3` | release.csv, w in others triplet of -rw-rw-rw- | 1/1 | 1/1 | yes | agree | - |
| C(ii) | frq | `26c800dfb9b3` | rw-rw-r--; outsiders can no longer reorder/delete job numbers | 1/1 | 1/1 | yes | agree | - |
| C(iii) | frq | `26c800dfb9b3` | `chmod o-w release.csv` (664 → `-rw-rw-r--`) | 1/1 | 1/1 | yes | agree | - |
| D(i) | frq | `26c800dfb9b3` | Rules 20, 30, 40 match; Rule 20 first → ALLOW; agrees | 1/1 | 1/1 | yes | agree | - |
| D(ii) | frq | `26c800dfb9b3` | Keep 10; add allow .52 TCP 631; delete 20; 40 last; traced all S4 rows | 1/1 | 1/1 | yes | agree | - |
| D(iii) | frq | `26c800dfb9b3` | TCP 631 still Rule 10 ALLOW; UDP 631 now new deny (was 40) BLOCK; no verdict changes | 1/1 | 1/1 | yes | agree | - |
| E(i) | frq | `26c800dfb9b3` | Ransomware; payment demanded for the key | 1/1 | 1/1 | yes | agree | - |
| E(ii) | frq | `26c800dfb9b3` | 24 at 06:43:10, 36 more at 06:43:18; notice 3 s later | 1/1 | 1/1 | yes | agree | - |
| E(iii) | frq | `26c800dfb9b3` | Ticket jobs, local comparison with approved copy, alert on any mismatch; 2 h ≤ 3 h | 1/1 | 1/1 | yes | agree | - |
| E(iv) | frq | `26c800dfb9b3` | Quarantine isolates seal.bin so it cannot run or be used, while retained | 1/1 | 1/1 | yes | agree | - |
| Total | | | | 14/14 | 14/14 | | | |

Recomputation (P12, 6.4): D(i) by hand: .49→.10 TCP 631 misses Rule 10 (source), matches 20, 30, 40; first match 20 = Allow = S4 row 4 ALLOW. D(iii) by hand: S4 row 7 (.17 UDP 631) misses 10 (TCP), hits inserted deny (was Rule 40); row 8 (.17 TCP 631) hits Rule 10. C(iii): 666 − 2 (others write) = 664 = `rw-rw-r--`. A(i) interval 06:40:01→06:40:09 = 8 s, five failures. E(ii) 06:43:18→06:43:21 = 3 s; 24 + 36 = 60 = S6 row 3 count. `apcy frq check`: 3 script-verified, 11 judgment-only; the 11 `kind: none` parts truly need judgment.

### Blind response (frozen before unsealing)

Freeze record `build/opus-r3/freeze.sha256`, written 2026-12-19T18:42:07+09:00 before `sealed/scoring-guidelines.pdf` was opened:

| File | sha256 |
|---|---|
| `blind-response.md` (full 14-part response) | `505898a07434a5a3a1389673549fd39d2461c45230f72973245b03bb978c1811` |
| `tentative-scores.yaml` (14 × 1 = 14) | `6521a897b4b2f145a66d469ec89e7f32f2fed728c6f496ee9c9192b637fea251` |
| `solve-table.yaml` (frq, full_solve true) | `d1d13348fb68f427fc6fe55be7101fe0bc8ac986a1e2e142db72cb779fb6e9d8` |

The full response text is in `build/opus-r3/blind-response.md` and is unchanged since the freeze. Key extracts for the changed parts:

- **A(i):** "Online. In S1 every guess is a live password check by the release service: release[864] logs five 'Failed password for ipike' lines from 10.51.6.52 two seconds apart … S2 row 2 confirms the desk program submitted entries from the second list to the service for ipike, so each guess was sent to and checked by the running service …"
- **A(ii):** "The second list, the combinations drawn from family names and anniversaries specific to Inez Pike. Account ipike, process release[864] … The family names (or anniversaries) belong to Inez Pike, the holder of ipike."

## 3. Scores

| Criterion | Score | Findings |
|---|---|---|
| 1 Item correctness | 100 | - |
| 2 Framework alignment and calibration | 96 | opus-r3-01 (−4) |
| 3 Distractor quality and answer spotting | 100 | - |
| 4 Novelty and leakage | 100 | - |
| 5 Whole-exam construction | 100 | - |
| 6 FRQ and scoring guidelines | 100 | - |
| 7 Diversity inside the exam | 100 | - |
| 8 Presentation | 100 | - |
| 9 Other findings | 100 | - |
| Overall | 96 | lowest of 1–9 |

### Per-criterion notes

- **C1.** Full FRQ re-solve agrees with every earn rule. Every fact in the changed prompts, model responses and examples checks against S1 rows 6–11 and S2 rows 1–2. Cited rows hold their evidence. 60 MCQs carried at unchanged hashes; `apcy verify exams/exam-1` ok (22 script-verified, 38 conceptual).
- **C2.** Assessed under 4.13 per part and per LO (table below). The skills fit: 3.D for A(i)/A(ii) (examine evidence, say what kind of attack). No key needs anything outside the index: online guessing and offline attacks are in 4.4.D.1 and 4.4.D.5, and the tailored list in 1.2.B.1–2. One defect: opus-r3-01.
- **C3.** No MCQ changed; FRQ change affects no option set. Carried.
- **C4.** Affected pairs rechecked: FRQ A(i)↔A(ii)↔B(i), and FRQ A↔Q59 (4.4.D; shares account names ipike, famari, hdaro on a different host; decision is spraying source vs single-account retries, not online/offline or list attribution), Q28 (lockouts and offline recovery: ranks risk, does not state the A(i) answer), Q08 (lockout threshold lookup). The A(ii) prompt's phrase "repeated failures" restates the visible S1 pattern but not the A(i) decision. `apcy dupes --out-dir build/opus-r3/dupes`: 0 failing, 0 reported, 0 waived, 0 leak candidates. A(i) fingerprint `tailored-dictionary-guessing` names the scenario attack being classified; accepted as describing the drafted part (see objections).
- **C5.** README counts recounted from `exams/exam-1/items/*.yaml`: 60 items, 16 in 5 sets (4+3+3+3+3), units 6/10/14/14/16, skills and categories, difficulty 16/29/15, keys 15×4, est_seconds 4,003. `blueprint conform --complete` ok for exam-1 and for all five exams together; `keys check --complete` ok; `blueprint check` ok (5 blueprints). FRQ matches plan: device, six sources log/table/table/log/table/log, parts and verbs, skills, 2/2/3/3/4 (R3, labelled assumption in exam README and exam-format spec). Section II directions (one question, 6 sources, 50 minutes, label subparts) agree with exam-format.
- **C6.** 14 criteria, each 1 point, 2+2+3+3+4. A(i) and A(ii) are now independent, with each part's notes saying so (4.10). Every scored behaviour is asked for in the printed prompt (4.7). Each part's model response earns its point; every earn/no-earn example lands on the side its rule gives (4.12). I accept the A(i) earn example "directly against the live service" as identifying online testing in substance.
- **C7.** Whole exam read for repeated decisions through records and fingerprints; A(i) (online vs offline) and A(ii) (list attribution) are distinct decisions from each other and from Q59/Q28/Q08. Within-exam diversity unchanged otherwise. Batch cells touched: Exam 4 B(i) classifies an offline dictionary attack (selection + location); Exam 1 A(i) decides only the testing mode from the opposite evidence. Different decisions; no batch finding (batch scored separately).
- **C8.** Changed pages viewed at 150 dpi: section-ii-06.png, section-ii-07.png, scoring-guidelines-1.png. Headers, part titles, verb labels, point values, prompt text, ruled response space (22 lines each), footers, page numbers; guidelines +1/0 rows, model responses, earn/no-earn labels, evidence, scorer notes. All legible, unclipped, and consistent with `frq.yaml`. Nothing on any of the three pages leaks an answer or carries a production note.
- **C9.** From `../build-evidence.json` (read after freeze): `uv sync --locked && uv run --locked apcy guard`, `make setup && make check` (4,425 passed, 24 skipped; 22 gates incl. guard, registry, lint safety, lint style, dupes, frq gate, council check), offline ENV-PDF render (42 checks, 0 failures) and `sha256sum -c` (74 files). I re-verified `out/SHA256SUMS` (74 OK), `offline.log` sha256 `7c55f52d…` equals the evidence entry, `pages.json` identical in `out` and `src/build`. My own read-only runs (TMPDIR and outputs in `build/opus-r3/`): validate, verify, frq check, frq gate, blueprint check, conform --complete, keys check --complete, dupes, registry check, lint safety, lint style (no exam-1 warnings), compile to a scratch dir (hashes.json and key.csv byte-identical to `build/exam-1`), `compile --check`, `tests/test_exam_readme.py`, council status/next. All exit 0. Guard not run on generated outputs, per instruction. Fictional identifiers in documentation/private ranges; content defensive.

### Rule 4.13 per part (all 14)

| Part | Skill | LOs | Assessed action per LO | Holds |
|---|---|---|---|---|
| A(i) | 3.D | 1.2.B, 4.4.D | 4.4.D: classify online guessing from repeated failures + submission to service. **1.2.B: none.** List choice and contents are excluded by the scorer note | **no (opus-r3-01)** |
| A(ii) | 3.D | 1.2.B, 4.4.D | 1.2.B: recognize the tailored list from the holder's personal information (1.2.B.1–2). 4.4.D: tie ipike/release[864] from the auth log to the attack | yes |
| B(i) | 2.A | 4.2.D | Explain how the lockout limits repeated guessing (4.2.D.5) | yes |
| B(ii) | 2.B | 4.2.C, 4.2.D | 4.2.D: tighter lockout or delay applied to the burst. 4.2.C: distinct factor category | yes |
| C(i) | 2.C | 5.2.D | Read others triplet write bit | yes |
| C(ii) | 2.C | 5.2.D | Assess the effect of removing other-write | yes |
| C(iii) | 2.D | 5.2.D | Write chmod | yes |
| D(i) | 2.C | 4.3.D | First-match evaluation | yes |
| D(ii) | 2.D | 4.3.D | Ordered rule revision | yes |
| D(iii) | 2.C | 4.3.D | Predict with protocol field | yes |
| E(i) | 3.D | 4.1.B, 4.4.A | 4.1.B: classify ransomware. 4.4.A: notice/watch entries as indicators | yes |
| E(ii) | 3.D | 4.4.A | Reconstruct from system log | yes |
| E(iii) | 3.B | 5.6.B | Choose monitoring by cost, value, classification | yes |
| E(iv) | 2.A | 4.3.B | Explain quarantine | yes |

`assessed_lo` [1.2.B, 4.1.B, 4.2.C, 4.2.D, 4.3.B, 4.3.D, 4.4.A, 4.4.D, 5.2.D, 5.6.B] and `assessed_skills` [2.A, 2.B, 2.C, 2.D, 3.B, 3.D] equal the unions (`apcy validate` ok).

## 4. Findings

### opus-r3-01 · C2 · Major · −4 · open

- **Location:** `exams/exam-1/frq.yaml` part A sub i, `lo: [1.2.B, 4.4.D]`. The plan `blueprints/exam-1.yaml` frq part A/i has the same LO list.
- **Rule:** 4.13: "each listed LO holds an assessed action in the part". Also review-brief C2.1: each decision traces to its LO.
- **Finding:** LO 1.2.B is "Explain how an adversary uses predictable password habits to choose which guesses to submit." After the independence change, A(i)'s only earn rule credits identifying online guessing and linking the S1 failures to the program's submission of list entries. Its scorer note says: "Credit the testing method and evidence even if the response names the first list. Score the choice and contents of the list only in A(ii). A formal attack name … optional here." A full-credit A(i) response therefore never says how the guesses were chosen or which habits they used, so 1.2.B has no assessed action in A(i). The tag says A(i) assesses 1.2.B when it does not. That misstates the part's alignment, as a wrong skill tag would (P14 Major), and it puts A(i) into the 1.2.B row of alignment reporting and the batch LO table. Exam-level `assessed_lo` is unaffected because A(ii) still carries 1.2.B.
- **Verified by opening:** `frq.yaml` lines 203–260 (A(i) `lo`, earn rule, notes); scoring-guidelines.pdf p1 (rendered scorer note); `specs/framework/unit-1.yaml` LO 1.2.B and EKs; `blueprints/exam-1.yaml` lines 922–928.
- **Candidate fix:** set A(i) `lo: [4.4.D]` in both `frq.yaml` and the blueprint plan. `assessed_lo` stays the same through A(ii). Optionally, retitle A(i)'s fingerprint `concept` to the online-vs-offline decision. The other route would put a 1.2.B element back into A(i), but that would undo the independence fix. Either change is reviewed in full (P26).
- **Status:** open.

No other finding. No earlier Opus finding is open or disputed.

### Objections considered and not recorded

1. *A(i) earn example 1 never says "online".* "Tried entries … directly against the live service" states the online condition in substance, and the +1 is about identifying online guessing, not a keyword. Not a defect.
2. *A(i) fingerprint concept `tailored-dictionary-guessing`.* It names the scenario's attack that A(i) classifies and matches the plan and FRQ matrix. Arguably loose after the change, but not false under 6.7. No deduction; mentioned in the candidate fix.
3. *S2 row 2 nearly states the A(i) and A(ii) answers.* It is the intended evidence for one-point Determine/Identify parts and fits their demand. No calibration finding.
4. *A(ii) prompt "repeated failures" previews A(i)'s S1 pattern.* The pattern is in plain view in S1, and the A(i) decision (online vs offline) is not given. Not a leak under 1.7.
5. *Is A(ii)'s Identify an "explain" action for 1.2.B?* Naming the personal information that ties the list to its holder is the recognition core of 1.2.B.1–2, and 3.D is the governing skill. Accepted as an assessed action.

## 5. Coverage

- **Read in full:** `section-ii.pdf` pp. 1–19 (blind, before unsealing); `scoring-guidelines.pdf` pp. 1–7 (after the freeze); `exams/exam-1/frq.yaml` parts A(i), A(ii) and all part LO, skill and fingerprint metadata; `blueprints/exam-1.yaml` FRQ plan; `blueprints/frq-matrix.yaml` rows for the five exams; `exams/exam-1/README.md`; Section I records Q08, Q28, Q59 (affected pairs); fingerprints and counts of all 60 items; FRQ A-family parts of exams 2–5 (batch cells); `specs/framework/unit-1,4,5.yaml` LOs listed in the 4.13 table, `skills.yaml`, `exam-format.md` Section II and R3/R6 paragraphs; `docs/drafting/review-brief.md`, `content-rules.md`, `blueprint-rules.md` excerpts, `contracts.md` review-ledger section; `docs/clean-room/wall-log.md`.
- **Page images inspected (C8):** section-ii-06.png, section-ii-07.png, scoring-guidelines-1.png (the three changed pages per `council next`). No removed pages.
- **Not re-read this round (carried, P34):** the 60 MCQs and their answer key and explanations pages; Section I, answer sheet, answer key, explanations and worksheet page images, whose text hashes are unchanged. Scoring-guidelines pp. 2–7 were read as text for C6 but their images were not re-inspected (unchanged hashes).
- **Not done:** I did not compare spec files byte for byte with the certified commit `13f1685` (the frozen source has no git history), and I did not reproduce `pdf_inventory_sha256` (`2c6cf655…`; its derivation is not documented in the frozen tree). I verified `pages.json` identity and SHA256SUMS instead. `apcy council check` was not run against a ledger with this round, since the ledger lives under `reviews/`, which is out of bounds. The round was schema-validated with the repository's strict loader instead.

### Clean-room attestations

- I worked only from `[local archive path redacted]` (frozen archive of `d429b62`), `../verified-scope.json`, `../next.json`, `../commit`, `../out/exam-1/pdf`, and, after the freeze, `../build-evidence.json`, `../offline.log` and `../out/SHA256SUMS`.
- I did not open the course and exam description or any text from it, scratchpad discovery files, reference screenshots, third-party exam-app clones, the real exam app or its guides, `audits/`, `reviews/`, earlier reports, the live checkout, GitHub or any web source. I used no delegate or other agent.
- Alignment was judged against the clean index only: `specs/framework/unit-*.yaml`, `skills.yaml`, `scope-boundaries.md`, `exam-format.md`. The wall log records these as certified at `13f1685`, with no reopened entry.
- Sealed files, item keys and FRQ records stayed closed until the blind response, tentative scores and solve table were frozen and hashed.
- All writes went to `src/build/opus-r3/` (TMPDIR `src/build/opus-r3/tmp`). I made no ledger edits.

## 6. Ledger entry

Bare round in `build/opus-r3/round.yaml` (stage first, 65 page rows, schema-valid under `schemas/review-ledger.schema.json` with the strict loader):

```yaml
stage: opus
reviewer_model: claude-opus-5-5
date: 2026-12-19
exam_hash: 930963ce30dd143157b24cf3ba621ce50b25de7b04de207e02f2ec88ef916487
scores: {"1": 100, "2": 96, "3": 100, "4": 100, "5": 100, "6": 100, "7": 100, "8": 100, "9": 100, overall: 96}
covered_items:
  - {id: frq, hash: 26c800dfb9b3488c2f935f19d65979b2c211872872ad38fdb5eb4e164d0efe85, full_solve: true}
findings:
  - {id: opus-r3-01, status: open, item: frq, criterion: "2", summary: "..."}
report: reviews/exam-1/opus-r3.md
pages: [65 rows from out/exam-1/pdf/pages.json]
```

round.yaml sha256: `0391462e6e0c2a3e85a7febb54ccba01a48b193f9fbedcfda08c5357a498f79f`
