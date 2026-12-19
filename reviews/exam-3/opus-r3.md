# Exam 3 · Opus council review · round 3

## 1. Header

| Field | Value |
|---|---|
| Exam | exam-3 |
| Stage | opus |
| Round | 3 |
| Reviewer model | claude-opus-5-5 |
| Date | 2026-12-20 |
| Commit reviewed | `3f09cf782583284f75b094db3b32eb6d73a0daee` (branch `review/opus-r3-3`) |
| exam_hash | `1d729fa56885ff1d0ea1e166c1a1661c46796e51cca0071b95568f3fd1d6c8ed` (confirmed by `uv run apcy council next exam-3` after compiling and rendering) |
| frq_hash | `58e39514a8a6c7afedaaa1296134c577770ca3351fc06f8db7c5bf84b57d3f61` (unchanged since Opus round 1) |
| manifest_hash | `9e2d04a35fd4afef8c36a3ffcca1802d85c269ad5e508c995f4f812507b8e3ed` |
| Scope | `changed` (ruling R16): item exam-3-q40; criteria 1–9 and Overall; criteria 5, 7 and 9 over the whole exam; criterion 8 on `section-i.pdf` p. 14 and `explanations.pdf` p. 10, with no removed pages. `council next` listed opus-r2-01 as unresolved. |

Q40 belongs to no shared-stimulus set, so P31 adds no set items. Since my round 2 (`3b75f33`), `git diff` on `exams/exam-3` and `registry/` shows three changes. Q40's two sensor names changed: `leaf-edge` became `volley-mon` and `kit-scan` became `serve-mon`, in the log rows, `option_evidence` and the explanation. The exam README's exam hash was updated. `volley-mon` and `serve-mon` were added to the exam-3 hostnames in `registry/scenarios.yaml`. Nothing else in exam 3 changed. The FRQ hash is unchanged, so my round-1 FRQ solve carries over (P34). The 59 unchanged items keep their earlier full solves at unchanged hashes.

Order of work: I fetched `integrate/r3-fixes` and checked out the commit, then ran `make setup`. I rendered exam 3 in the Debian TeX container (render check: 0 failures). I ran `council next` and `council bundle exam-3 --stage opus`. I solved Q40 from `build/review-bundle/exam-3/opus/section-i.pdf` p. 14 and saved `solve-table.yaml`. Only then did I open the item record, the explanations, my `opus-r2.md`, the ledger and the diff.

## 2. Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 40 | `exam-3-q40` | `62439f154bb5` | D | D | yes | agree | - |

Reasoning saved before the key was opened: a NIDS watches a copy of traffic and alerts without blocking, while a sensor running inline in prevent mode is an IPS. Row 1 starts volley-mon in `mode=inline-prevent` and row 2 starts serve-mon in `mode=passive` on a copy of court traffic. Row 3 is an IPS alert that blocks the source. Row 4 is a drop record from the IPS, not an alert. Row 5 is `report-only`, but it comes from the inline IPS, so the response field alone does not make it a NIDS alert. Only row 7, an alert from the passive sensor, supports the NIDS attribution. The decisive evidence is the `mode=` value in rows 1–2, matched to the sensor name in rows 5 and 7. There is no tie and no missing information.

FRQ: not in scope. Hash `58e39514a8a6…` is unchanged, so the round-1 score of 14/14 (before and after reading the guidelines) carries over.

## 3. Scores

| Criterion | Score | Findings that lowered it | Basis |
|---|---|---|---|
| 1 Correctness | 100 | – | My re-solve agrees with key D, and D is the only defensible option (the rename does not touch the reasoning). The explanation and all four `option_evidence` lines name the right sensor for each row. `apcy verify exams/exam-3`: 15 script-verified, 45 conceptual. Q40 is `kind: none` and needs judgment about sensor placement. The other 59 items and the FRQ keep their full solves at unchanged hashes. |
| 2 Alignment | 100 | – | Still traces to 3.5.A / 3.5.A.2 (NIDS versus IPS by placement and response), skill 3.A. Rated easy, which is honest because the modes are stated outright. The frameworks are unchanged at the certified commit. |
| 3 Distractors | 100 | – | The options are unchanged ("Row 3/4/5/7", equal length, natural order). C (a report-only alert from the inline sensor) is still the strong, decidably wrong lure. Neither new name cues a role (see opus-r2-01 below). `keys check --complete` passes. |
| 4 Novelty | 100 | – | `apcy dupes`: 385 items, 70 FRQ parts, 0 failing, 0 waived, 0 reported, 0 leak candidates. I read `build/dupes.md` and `build/leaks.md` (Candidates: 0). `volley-mon` and `serve-mon` appear nowhere else in any exam, stimulus, figure or FRQ. |
| 5 Whole-exam construction | 100 | – | validate, blueprint conform `--complete` (exam 3 and all five), keys check `--complete`, blueprint check, both compile forms and the README test pass. The rename changes no count. Reading load is 6,119 words and time 4,016 s, both matching the README, which `test_exam_readme.py` confirms. The key grid, difficulty mix and sets are unchanged from my round-2 recount. |
| 6 FRQ | 100 | – | The FRQ is unchanged (same `frq_hash`). `apcy frq check exams/exam-3/frq.yaml` passes (5 script-verified, 9 judgment-only), and so does `apcy frq gate`. |
| 7 Diversity | 100 | – | Whole exam: the only change since my round-2 full read is these two names, as the diff and page hashes show. Q40 is still the only sensor-mode decision in the exam. Q07 (Firline traffic method) and Q18 (Firline score-edit monitor) test different decisions and use no sensor names. |
| 8 Presentation | 100 | – | `section-i.pdf` p. 14 and `explanations.pdf` p. 10 were rasterized at 150 dpi and inspected: no clipping or overflow, the wrapped log rows 2, 3, 5 and 7 carry continuation arrows, and the explanation reads in student voice and matches the record. The other 64 page hashes equal my round-2 ledger rows, and no page was removed. |
| 9 Other | 100 | – | opus-r2-01 fixed. README commands run, and registry check, lint safety and lint style pass (style warnings only on fixtures). `apcy guard` fails only on 14 git-ignored PDFs under `build/`, and passes with `build/` moved aside. `make setup` ran. `make check` was not run (ruling 4a): verified-content/guard published on `3f09cf7`. |
| **Overall** | **100** | – | Lowest of criteria 1–9. |

## 4. Findings

### Restated earlier finding (P30)

#### opus-r2-01 · criterion 9 · Minor −1 → **fixed**

- **Was:** Within Firline Sports, `kit-scan` was the equipment-records endpoint in Q09 and Q47 but the passive NIDS sensor in Q40. `leaf-edge` was a court-times device in Q09 but the inline IPS in Q40.
- **Checked at this build:** Q40 (`section-i.pdf` p. 14, `exams/exam-3/items/q40.yaml`) now names the inline sensor `volley-mon` and the passive sensor `serve-mon`, consistently in all seven log rows, the four `option_evidence` lines and the explanation (`explanations.pdf` p. 10). `kit-scan` and `leaf-edge` now appear only in Q09 and Q47. `kit-scan` keeps one identity there, an equipment host: "erase equipment records" in Q09 and "Public equipment list" in Q47. `leaf-edge` appears only in Q09.
- **Collision check:** I grepped every file under `exams/` (items, stimuli, figures, `frq.yaml`), the rendered `section-i.pdf` and `section-ii.pdf` text, and `registry/scenarios.yaml`. `volley-mon` and `serve-mon` occur only in Q40 and in the exam-3 hostname list. Neither occurs in exams 1, 2, 4 or 5 or in the exam-3 FRQ. The other Firline items (Q07, Q09, Q18, Q47, Q55) use no names that clash with them. `apcy registry check` passes.
- **Role-cue check:** Both names pair a volleyball stroke with the same `-mon` suffix, so they are symmetric and fit the "indoor playing court" setting. Neither word suggests inline, passive, prevent, detect or block, so a student can tell the roles apart only from rows 1–2. "serve" could be read as "server", but that points to no sensor role and favours no option.
- **Status:** fixed.

### New findings

None.

### Observations considered and not recorded

- The `-mon` suffix for a monitoring host also appears in exam 4 (`ridge-mon`, Q52) and exam 5 (`parcel-mon`). The names differ, and a shared suffix is not a namespace collision under 5.4. I leave it to the batch diversity pass and do not record it here.
- The Q40 `review_note` says the key lands at D because row 7 is the latest listed record. This is a production note in the record only and is not printed in any student document.

## 5. Coverage

### Pages inspected at 150 dpi

| Document | Pages | How |
|---|---|---|
| section-i.pdf | 14 | Rasterized with `pdftoppm -r 150` and viewed. Q40 solved from it before the key. Text of pp. 13–15 read with `pdftotext -layout`. |
| explanations.pdf | 10 | Rasterized at 150 dpi and viewed (Q39–Q42). Q40 checked against its record. |
| All other pages (64) | – | Not re-inspected. Their SHA-256 in `build/exam-3/pdf/pages.json` equal the rows of my round-2 ledger entry, where all 66 pages were inspected. The bundle `section-i.pdf` is byte-identical to `build/exam-3/pdf/section-i.pdf`. |

### Records and files read

`exams/exam-3/items/q40.yaml` (after the solve), the diff of `exams/exam-3` and `registry/` from `3b75f33` to `3f09cf7`, the Firline lines of Q07, Q09, Q18, Q47 and Q55, the exam-3 README commands, `docs/drafting/review-brief.md`, `reviews/exam-3/opus-r2.md` (after the solve) and the ledger. I did not open the CED, scratchpad discovery files, `bluebook-refs/`, `clones/` or `audits/`.

### Commands run at this commit

| Command | Result |
|---|---|
| `sh render-container.sh . 3` (compile and render in the container) | render check: 0 failures |
| `apcy council next exam-3` | stage opus, changed scope q40, criterion 8 on section-i p. 14 and explanations p. 10, unresolved opus-r2-01 |
| `apcy council bundle exam-3 --stage opus` | ok |
| `apcy validate exams/exam-3` | ok |
| `apcy verify exams/exam-3` | ok: 15 script-verified, 45 conceptual |
| `apcy blueprint conform --complete exams/exam-3`, and all five exams | ok (notice: reading-load mean not checked) |
| `apcy keys check --complete exams/exam-3` | ok |
| `apcy compile exams/exam-3` and `--check` | ok |
| `python tests/test_exam_readme.py exam-3`; `pytest -q tests/test_exam_readme.py` | hashes match; 7 passed |
| `apcy dupes` | 0 failing, 0 waived, 0 reported, 0 leak candidates |
| `apcy blueprint check` | ok (5 blueprints) |
| `apcy frq check exams/exam-3/frq.yaml`; `apcy frq gate` | pass |
| `apcy registry check`, `apcy lint safety`, `apcy lint style` | pass (style warnings only on fixtures) |
| `apcy guard` | Fails only on 14 git-ignored `build/` PDFs. With `build/` moved aside: passed. |
| `make setup` | ok |
| `make check` | Not run (ruling 4a). verified-content/guard published on `3f09cf7`. |

### Not covered

- `make check` was not run by me, by ruling 4a.
- I did not re-solve the 59 unchanged items or the FRQ. Their earlier full solves carry over at unchanged hashes (P34).
- I did not re-view the 64 pages whose hashes are unchanged since my round-2 full inspection.

## 6. Ledger entry

Appended to `reviews/exam-3/ledger.yaml`:

```yaml
- stage: opus
  reviewer_model: claude-opus-5-5
  date: '2026-12-20'
  exam_hash: 1d729fa56885ff1d0ea1e166c1a1661c46796e51cca0071b95568f3fd1d6c8ed
  scores: {'1': 100, '2': 100, '3': 100, '4': 100, '5': 100, '6': 100, '7': 100, '8': 100, '9': 100, overall: 100}
  covered_items: [exam-3-q40 at 62439f154bb5…, full_solve true]
  findings:
  - {id: opus-r2-01, status: fixed, item: exam-3-q40, criterion: '9'}
  report: reviews/exam-3/opus-r3.md
  pages: [66 rows from build/exam-3/pdf/pages.json]
```

The hashes file is `reviews/exam-3/hashes-opus-r3.json`, copied from `build/exam-3/hashes.json`.
