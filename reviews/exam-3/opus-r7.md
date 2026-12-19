# Exam 3 · Opus council review · round 7

## 1. Header

| Field | Value |
|---|---|
| Exam | exam-3 |
| Stage | opus |
| Round | 7 |
| Reviewer model | claude-opus-5-5 |
| Date | 2026-12-20 |
| Commit reviewed | `f59973d32cc25336dc474056f4d343d24e1f39d7` (branch `review/opus-r7-3`, from `review/astra-r12-3`). The content change is `1b974f1`. |
| exam_hash | `2652418e05098a1ae0589e3b49bfdb02387a3fcca9cc84f33f91fa778980acff`. It matches in the bundle's `solve-table.yaml`, in `build/exam-3/hashes.json` after the container render, and in the exam README (`tests/test_exam_readme.py exam-3` passes). |
| frq_hash | `58e39514a8a6c7afedaaa1296134c577770ca3351fc06f8db7c5bf84b57d3f61` (unchanged) |
| manifest_hash | `9e2d04a35fd4afef8c36a3ffcca1802d85c269ad5e508c995f4f812507b8e3ed` (unchanged) |
| Scope | `changed` (ruling R16): exam-3-q38. I score criteria 1–9 and Overall, and I rescore 5, 7 and 9 over the whole exam. Criterion 8 covers Section I p. 13, the only page `council next` lists. No pages were removed. `council next` lists opus-r6-01 as unresolved. |

Astra approved this `exam_hash` at 100 in round 12, which is the last ledger round before this one. The stage order therefore holds (P5).

`reviews/exam-3/hashes-opus-r6.json` and the current `build/exam-3/hashes.json` differ only in `exam_hash` and in the item hash of exam-3-q38. Under `exams/`, commit `1b974f1` changes only the text of options C and D in `q38.yaml` and the README's reading-load and exam-hash lines. The page inventory differs from my round-6 rows on one page, Section I p. 13.

Order of work:

1. Fetched `review/astra-r12-3`, checked out `f59973d` as `review/opus-r7-3`, and ran `make setup`.
2. Rendered exam 3 in the Debian TeX container. The render check reported 0 failures.
3. Ran `council next exam-3` and `council bundle exam-3 --stage opus`.
4. Solved Q38 from the bundle `section-i.pdf` p. 13, viewed at 150 dpi, and saved `solve-table.yaml`. The saved copy's SHA-256 is `54f1db0a69c88bdf43b774e77bb1246d14095440f020ce5e3ea0417da49b2d8d`. I opened no other file before saving.
5. Only after saving did I open `sealed/`, `q38.yaml`, commit `1b974f1`, `specs/framework/unit-5.yaml` (5.6.D), my `opus-r6.md`, `astra-r12.md` and the ledger.

## 2. Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 38 | `exam-3-q38` | `9b1aacbb2a43` | A | A | yes | agree | - (opus-r6-01 fixed) |

I saved this reasoning before opening the key.

**Q38.** The printed digest has 40 hex characters (I counted them with `wc -c`), so plain `shasum` produced SHA-1, its default, not SHA-256. A SHA-1 digest compared with a SHA-256 baseline mismatches whether or not the file changed. The mismatch is therefore no evidence of change, and B is wrong. In `shasum`, the `-a` flag chooses the algorithm, so `shasum -a 256` gives SHA-256 (A). C now reads "Rerunning shasum in PowerShell". The shell does not change which algorithm `shasum` uses, so the same command still lacks `-a 256` and C is false. D reads "Rerunning the check with md5sum". md5sum computes MD5, a 32-hex digest, not SHA-256, so D is false. Each option now names what it reruns, so the referent question from round 6 no longer arises.

**FRQ.** Not in scope. Its hash `58e39514a8a6…` is unchanged, so my round-1 score of 14/14 carries over.

## 3. Scores

| Criterion | Score | Findings that lowered it | Basis |
|---|---|---|---|
| 1 Correctness | 100 | – | The re-solve agrees with the key. The 40-character digest is consistent with SHA-1 from a plain `shasum`. The key, option evidence and explanation are all true of the printed terminal output. Q38 is `kind: none`, which is correct: deciding whether a proposed rerun repairs a cross-algorithm mismatch needs judgment that no value-comparison hook can make. The other 59 items and the FRQ keep full Opus solves at unchanged hashes (P34). |
| 2 Alignment | 100 | – | Q38 traces to LO 5.6.D and EK 5.6.D.2. `unit-5.yaml` line 768 names `shasum -a 256` as the Zsh SHA-256 command, `Get-FileHash` for PowerShell and `sha256sum` for Bash. The key needs only the Zsh selector, which is in the index. Skill 3.A fits, because the student judges whether the monitor's comparison can detect a change. The item stays `ai_support: none`, medium difficulty, 60 s, as before. `blueprint conform --complete` passes over all five exams. |
| 3 Distractors | 100 | – | opus-r6-01 is fixed (see section 4). Each option is now decidably wrong or right under every reading. C names `shasum`, so the PowerShell `Get-FileHash` reading is no longer available, and the explanation's line "Running the same command in PowerShell would still leave out -a 256" now matches the option's wording. D names "the check" and `md5sum`, and it is false on any reading. The options are parallel: each has a verdict sentence plus a rerun claim, and the lengths are A 71, B 81, C 73 and D 74 characters. The key is not the longest option. A shares its verdict with C and D and its program with C, so neither wording nor length points to it. The option-evidence lines and the three misconception tags still fit. `keys check --complete` passes over all five exams. |
| 4 Novelty | 100 | – | `apcy dupes` reports 385 items and 70 FRQ parts, with 0 failing, 0 waived, 0 reported and 0 leak candidates. The change touches option wording only, so Q38's decision and fingerprint (`locate`, command output, inverse) are unchanged from round 6. Batch finding batch-opus-r1-08 stays resolved for this item (section 4). No other item in either section names `shasum -a 256` or settles Q38's question. |
| 5 Whole-exam construction | 100 | – | Over all five exams, validate, verify, `blueprint conform --complete`, `keys check --complete`, `compile`, `compile --check` and each README test pass (35 of 35). `blueprint check` passes. The key string is unchanged, and Q38 keeps A. Each letter appears 15 times and the longest run is 3. The README's figures (60 questions, 16 in 5 shared sets, 6,218 words, 4,007 s) are reproduced by `test_exam_readme.py`. The one-word rise in reading load comes from "it" becoming "shasum" in C and "the check" in D. That leaves 793 s of the 80 minutes. Difficulty is 16 easy, 29 medium and 15 hard. Sets, the FRQ plan and the R3 and R6 assumptions are unchanged. |
| 6 FRQ | 100 | – | The FRQ is unchanged (same `frq_hash`). `apcy frq check exams/exam-3/frq.yaml` passes (5 script-verified, 9 judgment-only), and so does `apcy frq gate`. |
| 7 Diversity | 100 | – | The only change is the referents in two options, so the LO, task-shape, evidence and direction groupings from round 6 hold. Q37 and Q38 are still the only adjacent pair on digest baselines. Q37 asks which comparison shows a change, and Q38 asks whether a cross-algorithm mismatch shows anything. The decisions differ. Across the form, the key is the unique longest option on only 4 of 60 items (Q20, Q25, Q42 and Q59, by raw option text), and key letters do not follow task content. I found no formulaic run or interchangeable set. |
| 8 Presentation | 100 | – | Exactly one of the 66 page hashes differs from my round-6 rows: Section I p. 13, which is the page `council next` lists. None was removed. I viewed p. 13 at 150 dpi. Q37's four-row log, including its wrapped rows with continuation arrows, and its stem and options are legible. Q38's two-line terminal block, stem and four options sit together below Q37 without clipping, and the new option text fits on one line each. The page shows no production notes. Explanations p. 9 is unchanged, and its Q38 text agrees with the current options. The host compile left `hashes.json` and `pages.json` byte-identical to the container output. |
| 9 Other | 100 | – | All 35 README commands for Exams 1–5 exit 0. `registry check`, `lint safety` and `lint style` pass. The only style warnings are on fixture fx-verify. `apcy guard` fails only on 14 git-ignored PDFs under `build/`, as in round 6. Highreed Conservatory and `reed-pc` are fictional and belong to the exam-3 namespace. The content is introductory and defensive. The three exam-3 test files pass (59 tests), and so do the plans and blueprint-freeze tests (119). `make check` was not run (step 4a). This commit has no published statuses yet, and the orchestrator runs the full local gate before merge. |
| **Overall** | **100** | – | Lowest of criteria 1–9. |

## 4. Findings

### Earlier findings restated (P30)

#### opus-r6-01 · Q38 · criterion 3 · Major · −4 → fixed

- **Was:** In C, "Rerunning it in PowerShell gives SHA-256", "it" could mean the check, as it must in D. On that reading, PowerShell's indexed `Get-FileHash … -Algorithm SHA256` does give SHA-256, so C was not decidably wrong (rules 3.2 and 3.3).
- **Now:** Commit `1b974f1` sets C to "Rerunning shasum in PowerShell gives SHA-256" and D to "Rerunning the check with md5sum gives SHA-256". C names the program, so a student cannot read it as switching to `Get-FileHash`. `shasum` without `-a 256` produces SHA-1 in any shell, so C is false on its only reading. D names the tool, md5sum, which produces MD5, so D is false whether "the check" means the command or the monitor's comparison. A names the program and the flag. The option evidence for C ("Changing the shell leaves the command unchanged, and shasum without -a 256 still does not compute SHA-256") and the explanation sentence now apply to exactly what C says.
- **Verified by:** `exams/exam-3/items/q38.yaml` at `f59973d` (options and option evidence), `git show 1b974f1`, Section I p. 13 at 150 dpi, `sealed/explanations.pdf` p. 9 as text, and `specs/framework/unit-5.yaml` lines 764–778.
- **Residual check:** C and D now use different nouns for the thing they rerun ("shasum", "the check"). Each is unambiguous, and neither difference cues the key, so this is not a defect under rule 3.3.
- **Status:** fixed.

Earlier Opus findings `opus-r1-01`, `opus-r1-02` and `opus-r2-01` stay fixed. Astra's round 12 records no findings.

### New findings

None.

### Batch findings behind this change

I read `reviews/batch/opus-r1.md` finding 08 again after saving my solve.

- **batch-opus-r1-08 (Exam 3 Q38 and Exam 4 Q57): still gone.** The change touches only C's and D's referents. Q38 still gives one output for a fixed file and asks whether a mismatch can show a change. Exam 4 Q57 still asks the student to choose `Get-FileHash` and the right file. Exam 1 Q60 (a renamed file matches), Exam 2 Q46 (the required revision) and Exam 5 Q43 (the change window) differ from Q38. The new wording of C, which names `shasum` in PowerShell, brings Q38 no closer to Exam 4 Q57's tool choice, because Q38's student does not choose a PowerShell tool. No new collision.
- The neighbours flagged in the common brief (e1 q22/e5 q39, e5 q08/e2 q06/e1 q18, e1 q33/e2 q54 and e3 q40/e2 q11) are untouched by this change. My round-6 rulings on them stand.

## 5. Coverage

### Pages

| Document | Pages | How |
|---|---|---|
| section-i.pdf | 13 | Rasterized with `pdftoppm -r 150` and viewed before the key was opened. I solved Q38 from this page. |
| explanations.pdf (sealed) | 9 | Read as text after the solve was saved, to check that the Q38 explanation agrees with the new options. Its page hash is unchanged. |
| All seven documents (66 pages) | other 65 | Not re-inspected. Each SHA-256 in `build/exam-3/pdf/pages.json` equals the matching row of my round-6 ledger entry. |

### Records and files read

- Before the solve: the bundle `section-i.pdf` p. 13 only.
- After the solve: `exams/exam-3/items/q38.yaml`, `git show 1b974f1`, `specs/framework/unit-5.yaml` 5.6.D, the explanations p. 9 text, the key, difficulty and option-length fields of all 60 exam-3 records, the README, `reviews/exam-3/opus-r6.md`, `astra-r12.md`, `hashes-opus-r6.json` and the ledger, and `reviews/batch/opus-r1.md` finding 08.
- I did not open the CED, scratchpad discovery files, `bluebook-refs/`, `clones/` or `audits/`. I read no Fable report.

### Commands run at this commit

| Command | Result |
|---|---|
| `make setup` | ok |
| `sh render-container.sh . 3` (compile and render in the container) | render check: 0 failures |
| `apcy council next exam-3` | stage opus; changed scope q38; criterion 8 page section-i 13; no removed pages; unresolved opus-r6-01 |
| `apcy council bundle exam-3 --stage opus` | ok |
| README commands for each of Exams 1–5: `validate`, `verify`, `blueprint conform --complete`, `keys check --complete`, `compile`, `compile --check`, `python tests/test_exam_readme.py exam-N` | All 35 exit 0. The host compile left `build/exam-3/hashes.json` and `pages.json` byte-identical to the container output. |
| `apcy validate` over all five exams | ok (5 targets) |
| `apcy verify exams/exam-3` | ok; 15 script-verified, 45 conceptual (Q38 conceptual) |
| `apcy dupes` | 385 items, 70 FRQ parts; 0 failing, 0 waived, 0 reported, 0 leak candidates |
| `apcy blueprint check` | ok (5 blueprints) |
| `apcy frq check exams/exam-3/frq.yaml`; `apcy frq gate` | pass |
| `apcy registry check`, `apcy lint safety`, `apcy lint style` | pass (style warning only on fixture fx-verify) |
| `pytest -q tests/test_exam_3_evidence.py tests/test_exam_3_access_and_integrity.py tests/test_exam_3_routes.py` | 59 passed |
| `pytest -q tests/test_exam_plans.py tests/test_blueprint_freeze.py` | 119 passed |
| `pytest -q tests/test_exam_readme.py` | 7 passed |
| `apcy guard` | Fails only on 14 git-ignored PDFs under `build/`. |
| `make check` | Not run (step 4a). No published statuses on `f59973d` yet. The orchestrator runs the full local gate before merge. |

### Not covered

- I did not run `make check` myself (step 4a), and no verified status has been published on `f59973d` yet.
- I did not re-solve the 59 unchanged items or the FRQ. Their earlier full Opus solves carry over at unchanged hashes (P34).
- I did not re-view the 65 unchanged pages. Their hashes equal my round-6 rows.
- I did not set any batch finding's status. That belongs to the batch round.

## 6. Ledger entry

Appended to `reviews/exam-3/ledger.yaml`:

```yaml
- stage: opus
  reviewer_model: claude-opus-5-5
  date: 2026-12-20
  exam_hash: 2652418e05098a1ae0589e3b49bfdb02387a3fcca9cc84f33f91fa778980acff
  scores: {'1': 100, '2': 100, '3': 100, '4': 100, '5': 100, '6': 100, '7': 100, '8': 100, '9': 100, overall: 100}
  covered_items:
    - {id: exam-3-q38, hash: 9b1aacbb2a43098f2c7829360de04177e389e117dd70757b8e37ead153bc7f7f, full_solve: true}
  findings:
    - {id: opus-r6-01, status: fixed, item: exam-3-q38, criterion: '3', summary: ...}
  report: reviews/exam-3/opus-r7.md
  pages: [66 rows from build/exam-3/pdf/pages.json]
```
