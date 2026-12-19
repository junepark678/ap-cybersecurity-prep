# exam-1 · Opus · round 2

## Header

| Field | Value |
|---|---|
| Exam | exam-1 |
| Stage | opus |
| Round | 2: a changed-item re-review under ruling R16 (P29–P34). This report is standalone and makes no edits to `reviews/`. |
| Reviewer model | claude-opus-5-5 |
| Date | 2026-12-19 |
| `exam_hash` | `bc36b7d20db785e3a0f52c45dc8beea0ffbc7a55bb6ed1a3570a1c0c63f60e94` |
| Scope | `changed`. Items: exam-1-q48 and exam-1-q51. Criterion 8 pages: section-i.pdf pp. 16 and 18, explanations.pdf p. 12; no pages removed. Unresolved findings: opus-r1-01 and opus-r1-02. Criteria: 1–9 and Overall. The scope comes from `../next.json` and `../verified-scope.json`. |
| Commit | `d4099b5a5348b9ac5b5c9c7ed108aee8566a16c7`, in the frozen archive `[local archive path redacted]` |
| `review_brief_sha256` | `ddc09a4708754c76dd16d561d0c0ddb4e84121534f96fc376837e4b983eddd27`. It matches `docs/drafting/review-brief.md` and `verified-scope.json`. |
| `hashes_sha256` | `ab9bc06f9ca7c9f1511ab9acdf81bbfc71d65fe406eb67038ae0883157c1904f`. It matches `build/exam-1/hashes.json`. My fresh sandbox compile is byte-identical. |
| `pdf_inventory_sha256` | `957d790edf6fe97760253e82c1ee9cfce3bc5af727fb99e77bb5db66b8f87601`, the sha256 of `out/SHA256SUMS`. Running `sha256sum -c` on it gives 0 failures. |
| `frq_hash` | `c5866c5c639691f9613b72ae98453b11a3f72143d2abbee356497d0a70019def`. It has not changed since round 1. |
| Pre-key solve table | `build/opus-r2/solve-table.yaml`, sha256 `65d30ab4168d252c9b627f00967e99eaff8f7827174bd8e4a9a95738ec2eb864`. It is read-only, with mtime 2026-12-19T17:24:39+09:00. The digest is in `solve-table.sha256` and still verifies OK. |

**Clean-room attestation (P1, P2).** I worked only from three sources: the frozen archive at `d4099b5`, `../verified-scope.json` (plus `../next.json` for scope) and `../out/exam-1/pdf`, together with my own general knowledge. I did not open, search for or fetch any of these:
- the course and exam description, or any text extracted from it
- any scratchpad discovery file, reference screenshot folder, third-party exam-app clone, or the real app, its help pages or its guides
- `audits/`, GitHub or the live checkout
- any review ledger, dispute file or report other than my stage's `reviews/exam-1/opus-r1.md`, which I opened only after the solve table was frozen

I delegated nothing. For alignment I used only the clean index under ruling R7: `specs/framework/unit-4.yaml`, `unit-5.yaml`, `skills.yaml` and `specs/scope-boundaries.md`. The parent's P2 wall check found these files unchanged since the certified commit 13f1685, and I followed no `source_page` locator. All my writes, including TMPDIR, are under `build/opus-r2/`.

**Blind attestation (P8–P11, P31).** I solved Q48 and Q51 from the bundle booklet `build/review-bundle/exam-1/opus/section-i.pdf`. Its sha256 `5888450396aa…` is byte-identical to `build/exam-1/pdf/section-i.pdf` and to `out/`. I wrote the solve table with reasoning and decisive evidence, hashed it and recorded the time (17:24:39). Only then did I open:
- `key.csv`
- `exams/exam-1/items/q48.yaml` and `q51.yaml`
- the sealed explanations
- the blueprint
- `opus-r1.md`

No solve changed after unsealing.

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 48 | exam-1-q48 | 6dead270d586 | D | D | yes | agree | - |
| 51 | exam-1-q51 | da05a3546cd5 | C | C | yes | agree | - |

- **Q48.** The policy requires remote support and file sharing to be inactive. Only file sharing is Running against that policy, which makes it an unexpected service and a host-based indicator under EK 4.4.A.4. A service status listing shows current state only. It does not show that files were copied (B) or that anyone connected (C). Remote support is Stopped, so A misreads the table.
- **Q51.** The stem now fixes the condition: "Workers will have edit access next shift." The rate that applies is therefore the conditional one: omissions on 8 of the 10 shifts with access, so another omission is likely. Under the same checks, log row 5 shows two batches *held* on revision 7, and row 8 shows them *started* after the restore. The impact is a delay, not spoilage.
- **Verification kind.** Both items are `kind: none`. Neither is arithmetic that a hook could decide. Q48 needs a judgment about what counts as an indicator and what the evidence can show. Q51 needs a choice of denominator from the stated condition and a reading of impact from the log. `apcy verify exams/exam-1` reports 22 script-verified and 38 conceptual items, with Q48 and Q51 in the conceptual list.
- **FRQ.** Section II is not in scope: `frq_hash` is unchanged, so the round 1 full solve carries over (P34). This report does not repeat those responses.

## Scores

| Criterion | Score | Findings that lowered it |
|---|---|---|
| 1 Item correctness | 100 | – |
| 2 Framework alignment and calibration | 100 | – |
| 3 Distractor quality and answer spotting | 100 | – (opus-r1-01 and opus-r1-02 are now `fixed`) |
| 4 Novelty and leakage | 100 | – |
| 5 Whole-exam construction | 100 | – |
| 6 FRQ and scoring guidelines | 100 | – |
| 7 Diversity inside the exam | 100 | – |
| 8 Presentation | 100 | – |
| 9 Other findings | 100 | – |
| **Overall** | **100** | the lowest of criteria 1–9 |

Basis for each score:
- **C1.** Both keys equal my frozen blind solves, and each item has exactly one defensible option (rules 3.1 and 3.2).
  - Every fact in the stems, the stimulus rows cited (s05 rows 5, 7 and 8) and the explanations on p. 12 (Q48) and p. 13 (Q51) is true of what the student sees.
  - The Q51 explanation says "Restoring revision 6 left worker access unchanged." The new stem sentence now states this outright, so the two agree.
- **C2.** Q48 traces to 4.4.A, EK 4.4.A.4 ("unexpected services" as host-based indicators) and skill 3.A (say how monitoring reveals an attack). Q51 traces to 5.1.A, EK 5.1.A.3 (overbroad edit permission leads to interruption of the application) and skill 1.C (judge probability and damage). Both use explicit likelihood and consequence facts, as `scope-boundaries.md` requires for risk ratings.
  - Every slot field matches `blueprints/exam-1.yaml` slots 48 and 51: unit, topic, LO, EK, skill, stimulus type, set, difficulty, `option_order`, `planned_key` and fingerprint. `blueprint conform --complete` passes.
  - The difficulties (Q48 easy at 55 s, Q51 hard at 91 s) are honest; see observation 2.
- **C3.** Each item's options are parallel two-factor options (entry × claim; likelihood × impact). Every distractor fails on one decidable factor or more.
  - Neither stem cues an option grammatically. `judgment` is false for Q48 (no superlative) and true for Q51 ("most defensible"). Q51's `runner_up` is A, and its `why` is now backed by the stem.
  - `option_evidence` and `misconception_tags` match the errors each option invites.
  - The key is the unique longest option in 7 of 60 items and the unique shortest in 13 of 60, Q48 and Q51 among them. Both counts are below chance, so length gives no cue.
- **C4.** `apcy dupes` checked 385 items and 70 FRQ parts and found 0 failing, 0 waived, 0 reported and 0 leak candidates. I read both `build/dupes.md` and `build/leaks.md`.
  - Affected pairs I checked by hand:
    - Q48 with Q03, the other 4.4.A item. Their decisions differ, and so do three fingerprint fields: shape, evidence and concept.
    - Q48 with Q45 and set s05, which share the dye-loft setting. Neither states or points to another's answer.
    - Q51 with Q52 and Q53 under rules 1.9 and 1.10. Each is answerable with its neighbours covered.
  - Neither fingerprint matches an avoid entry, and both items are `novelty: original`.
- **C5.** I re-read the whole Section I booklet and the Section II booklet text, then ran the gates and recounted the advertised figures.
  - Gates: `blueprint check`, `blueprint conform --complete`, `keys check --complete` and `validate` all pass.
  - Counts in `exams/exam-1/README.md`, all confirmed by `tests/test_exam_readme.py` (exit 0):
    - units 6/10/14/14/16 and skill categories 18/24/18
    - difficulty E16/M29/H15 and keys 15 per letter
    - reading load 5,956 words and 4,003 s, which fits within the 80 minutes
- **C6.** The FRQ is unchanged at `c5866c5c…`. `frq check` passes with 3 script-verified and 11 judgment-only parts, and `frq gate` passes. The round 1 score of 100 carries over under P34.
- **C7.** The form still has a single same-LO pair (4.4.A: Q03 and Q48), and its decisions differ. I read the revised Q48 against the form for repeated decisions and runs of identical work; see observation 1.
- **C8.** I inspected the changed pages as 110 dpi renders: section-i.pdf pp. 16 and 18, and explanations.pdf p. 12.
  - On every page: no clipping, no overflow and no orphaned option. Numbering, the set header and the continuation arrows are correct.
  - Q48's terminal block is legible, and the p. 12 explanation for Q48 agrees with `q48.yaml`.
  - No production notes or third-party marks appear.
  - The other 62 page hashes are identical to round 1, where every page was seen. No pages were removed.
- **C9.** Commands ran in a sandbox copy `build/opus-r2/tree` with the supplied Python 3.12.13. The outputs are in `build/opus-r2/gates/`.
  - `ruff check .` passes.
  - `pytest`: 4,424 passed and 24 skipped.
  - `python -m apcy.gates`, the `make check` gate step, exits 0.
  - These also exit 0: `validate`, `verify`, `compile`, `compile --check`, `hash` (equal to `exam_hash`), `registry check`, `lint safety`, `lint style` (warnings only for exam-3 and fixtures), `framework check`, `guard`, `dupes` and `frq check/gate`.
  - `dye-tab` and `seam-station` are registered hostnames. The language is student-facing, and no key appears in a student booklet.

## Findings

### opus-r1-01 · Q51 left the access regime for next shift open — **fixed**

- **Criterion:** 3. The −6 deduction is removed.
- **Re-check:** The `q51.yaml` stem and the rendered Q51 (section-i.pdf p. 18) now read: "Workers could edit weave.csv on 10 of the last 100 shifts and omitted a dye quantity on 8. Workers will have edit access next shift. With the same checks in place, …".
- **Result:** The decisive condition is now in the stem itself. The 8-in-100 reading (A) is decidably wrong, because it counts 90 shifts without access. My blind solve reached C directly, with no tension noted.

### opus-r1-02 · Q48 distractors were eliminated by the word "active" — **fixed**

- **Criterion:** 3. The −4 deduction is removed.
- **Re-check:** The `q48.yaml` stem and the rendered Q48 (section-i.pdf p. 16) now ask "Which entry gives the technician a reason to investigate a possible intrusion, and what does it show?" The stem no longer contains "active".
- **Result:** The options are a 2×2 of entry (remote support or file sharing) and claim (prohibited service active, or evidence of use). Each distractor fails on security reasoning:
  - A needs the student to read the service state against the policy.
  - B and C confuse a status listing with an activity record, which are the `service-availability-as-file-transfer` and `service-status-as-session-history` tags.

**New findings:** none.

### Observations without deduction

1. **Q48 and Q52 have a similar two-factor shape.** Each asks for an entity together with what the evidence source can establish ("which entry … and what does it show"; "which account … and how can staff tell"). Both are 3.A, `locate`, easy and set in the dye loft, four questions apart. The primary decisions differ: recognizing an unexpected service as an indicator of compromise, versus attributing an action from an audit log. The LOs also differ (4.4.A and 5.6.A), so rule 1.3 does not apply. I found no rule they break (P16).
2. **Q51 difficulty.** The added sentence makes the denominator choice more direct. "Hard" is still defensible, because the item needs two inferences: the conditional rate, and the held-versus-spoiled reading from rows 5 and 8. I hold no evidence beyond judgment, so there is no deduction.

## Coverage

Read in full:
- **Blind:** the bundle `section-i.pdf` (all 20 pages as text, with pp. 16 and 18 also rendered) and the blank `solve-table.yaml`.
- **After freezing:**
  - `key.csv` and the `q48.yaml`, `q51.yaml`, `q03`/`q24`/`q44`/`q45`/`q52`/`q53` records (fingerprints)
  - blueprint slots 48–52, `registry/scenarios.yaml` (hostnames), `content-rules.md` rules 1.x and 3.x
  - explanations.pdf pp. 12–13 as text, with p. 12 also rendered
  - the full `section-ii.pdf` text, `exams/exam-1/README.md`, `reviews/exam-1/opus-r1.md`, and the clean-index entries listed above
- **Criterion 8 pages seen this round:** section-i.pdf pp. 16 and 18, and explanations.pdf p. 12. Coverage of the other 62 pages carries over from round 1 at identical page hashes (P33).

Not read: other stages' reports, ledgers, disputes, `audits/` and GitHub. I did not re-view the 62 unchanged pages, the answer key, the scoring guidelines or the worksheet PDFs.

**Limitations and objections.**
1. **`make setup` was not run;** the parent handles the full `make` and the PDF jobs. However, `python -m apcy.gates` calls `uv run`, which created `build/opus-r2/tree/.venv` inside my write area. I did not check whether uv used the network or only its cache.
2. **Some tools read `reviews/` internally.** `apcy.gates` ends with `uv run apcy council check`, which printed only "ok (1 ledgers)", and the pytest suite may read `reviews/` fixtures or ledgers. I saw only pass counts and no ledger contents. I did not run `council status`, `council next` or `council bundle` myself.
3. **Ledger checks not run.** `round.yaml` was validated against `schemas/review-ledger.schema.json` (Draft 2020-12 with format checking, loaded with `apcy.yamlio.StrictLoader`) and against `build/exam-1/hashes.json` and `pages.json`. I did not check stage order (P5) or that dates do not decrease against the live ledger.
4. **Carried scores.** Criteria 6 and 8 at 100 rest partly on round 1 coverage, carried over by unchanged hashes (P34, P33). I re-scored criteria 5, 7 and 9 over the whole exam from this round's reading and gate runs (P32).
5. **Report path.** `report:` points to `reviews/exam-1/opus-r2.md`, the path this file is meant to take. It does not exist in the archive, because this round writes only under `build/opus-r2`.

All scores are 100, and no finding is open or disputed. This round would clear the Opus stage at `bc36b7d2…` once the parent appends the entry and `apcy council check` and `council status` pass.

## Ledger entry

This is a proposed standalone round (`build/opus-r2/round.yaml`, sha256 `32057a5d6190150dd98c4ae1c512506f454d05fc6ee5f796f9bbc171844b3960`). It is not appended to any ledger.

```yaml
exam: exam-1
rounds:
  - stage: opus
    reviewer_model: claude-opus-5-5
    date: 2026-12-19
    exam_hash: bc36b7d20db785e3a0f52c45dc8beea0ffbc7a55bb6ed1a3570a1c0c63f60e94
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
      - {id: exam-1-q48, hash: 6dead270d586757382a965f6d2ede7b88d951ef8e7a7257632a7e25ae8d4563a, full_solve: true}
      - {id: exam-1-q51, hash: da05a3546cd539aaa54dd04eb07578ff4d1059a06b25b1742021677d1ebee5c5, full_solve: true}
    findings:
      - {id: opus-r1-01, status: fixed, item: exam-1-q51, criterion: "3", summary: "Q51 stem now states that workers will have edit access next shift, so the 8-in-100 reading (A) is no longer left open (rule 3.2)."}
      - {id: opus-r1-02, status: fixed, item: exam-1-q48, criterion: "3", summary: "Q48 stem no longer asks for an 'active' service; each distractor now fails on the service state or on what a status listing can show (rule 3.2)."}
    report: reviews/exam-1/opus-r2.md
    pages:
      - {document: explanations.pdf, page: 12, sha256: bfed7cbc8eb948e2659fe647df1eae1ff2aac6c0cc108db7029f3ed7e84d31ea}
      - {document: section-i.pdf, page: 16, sha256: ec84f559a350a216b90ae13ca5dfc11a7c4c89fd488b842c088e58d7d86bc4d6}
      - {document: section-i.pdf, page: 18, sha256: c7c689ed8941456f053c1d95e0af8dd4a5d559ae9004466672746800bdc07893}
```
