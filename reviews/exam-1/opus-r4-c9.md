# Exam 1 · supplemental criterion 9 for the Opus round-four review

This file is supplemental evidence for criterion 9 only. A separate, independent session wrote it. I am not the round-four reviewer, and I am not the author of `build/opus-r4-supplement/`. It is not a new round, a new solve or a ledger entry. All solves stay frozen at their current hashes, and I made no ledger edit.

It closes the gap the earlier supplement left in §7. That supplement could not run two README command blocks, "Compile and render the pilot" and "Rehearse a fixture release", so it left C9 unset.

## 1. Header

| Field | Value |
|---|---|
| Exam | `exam-1` |
| Stage context | Opus round four. Supplemental re-score of C9 under P22 and P32 |
| Session model | `claude-opus-5-5`, an independent session |
| Date | 2026-12-19 |
| Source commit (frozen archive) | `0d718669ee268aa4ea400fb1e47a59c55c0f94f1` (`../commit`) |
| `exam_hash` | `a282153edfa8b46dd639c342fa850977d41bea3f59fb25bdd027e6a18dfc373d` |
| `frq_hash` | `c4cf7bdc6b882497a8674d372c35067aca6f9c85ebc343302b20ed7c88b2809c` |
| `manifest_hash` | `2ecb5061eed7458fdf9e58bece2204136028d5c2815ce51bac626ecf3a8449c7` |
| Review brief | `docs/drafting/review-brief.md`, sha256 `ddc09a47…dd27`, which matches `verified-scope.json` |
| PDF inventory | sha256 `cd65d923…9e2b` (`build-evidence.json`) |
| Scope | C9 only: whole exam read (P22) and whole-exam re-score (P32) |
| Not in scope | C1–C8 and Overall. `opus-r3-01`. Batch candidates. |

## 2. Room and inputs

**ROOM-CLEAN held.** I worked only from files in the frozen repository archive and from general knowledge. I did not open the course and exam description, any text taken from it, a scratchpad discovery file, reference screenshots, a third-party clone, the real exam app or its guides, or `audits/`. I used no live checkout, GitHub or web source, and I asked no delegate or other agent for anything.

Inputs I opened:

- the frozen archive `<frozen source>`: the exam records, both READMEs, `docs/drafting/{review-brief,content-rules}.md`, `docs/release-check.md`, `docs/pdf.md` (headings only), `registry/scenarios.yaml`, `specs/framework/unit-5.yaml` (EK 5.3.B.4 and its open point), `tools/verify_readme_commands.py`, `tools/readme_counts.py` (I ran it but did not read it), `tests/test_exam_readme.py`, and the compiled `build/exam-1/` (PDFs, page images, `hashes.json`);
- the same-stage evidence `../build-evidence.json`, `../offline.log`, `../out/`, `../verified-scope.json` and `src/build/opus-r4-supplement/opus-r4-supplement.md`;
- the new local evidence in `<README rehearsal>`: `commit`, `print.log`, `print2.log`, `print/`, `fx-full.log`, `study.log`, `proofs/`, `setup.log`, `scanner.log`, `clone.log`, `fixture-setup.log`, `fixture.log`, `fixture2.log`, `fixture/…/release.zip`, plus `check.log` and `exam.log` once they had finished.

I did **not** open any other file in `reviews/`, the ledger, `build/opus-r4/`, the reading-answer or extraction files of `build/opus-r4-supplement/`, or the contents of its `gates/` and `tmp/` folders (I saw only their file listing). I made my own text extractions from the PDFs.

**Writes.** Everything I wrote is under `src/build/opus-r4-c9/`, with `TMPDIR` set to `src/build/opus-r4-c9/tmp`. I hashed every file in `src` (excluding this folder and `.venv`) before my gate runs and again afterwards. The two manifests, `tmp/src-before.txt` and `tmp/src-after.txt` (1,993 files), are byte-identical, so the frozen source is unchanged. I wrote nothing to `pilot-c9.rmzXqN`, `../out` or any other folder.

## 3. Whole-exam reading (P22, C9 coverage)

I read the whole exam myself in this session, from my own `pdftotext -layout` extractions of the seven built PDFs (`read/*.txt`, with hashes in `read/pdf.sha256`). The order was the booklets first, then the answer documents.

| Document | Pages | What I read |
|---|---|---|
| `section-i.pdf` | 1–20 | Directions, all 60 stems with every option, and every stimulus: the logs, tables and terminals, the five shared sets (Q15–17, Q24–26, Q32–34, Q40–43, Q51–53) and the four figures. I viewed the figures as page images: Q19 on p6, Q23 on p7, Q47 on p16 and Q49 on p17. |
| `section-ii.pdf` | 1–19 | Directions, sources S1–S6 (pp1–5) and all 14 prompts A(i)–E(iv) (pp6–19) |
| `answer-sheet.pdf` | 1 | 60 rows, A–D |
| `answer-key.pdf` | 1–2 | Key, skill, LO, topic and difficulty for each of the 60 questions |
| `explanations.pdf` | 1–15 | Every explanation and every option line, Q1–Q60 |
| `scoring-guidelines.pdf` | 1–7 | Each part's criterion, model response, earn and no-credit examples, evidence rows and scorer notes |
| `score-worksheet.pdf` | 1 | Formula and worked examples |

This was a reading, not a solve. Nothing here changes a frozen solve. Two arithmetic checks on what I read: the worksheet example gives 37 × 70/60 + 9 × 30/14 = 43.167 + 19.286 = 62.45%, as printed, and the guidelines total 14 one-point parts in a 2/2/3/3/4 split, which matches the worksheet's "/ 14".

## 4. Criterion 9 · Other findings

**Score: 100. Findings: none.**

### 4.1 C9.1 · README commands in their stated context

I checked that the three `bash` fences in `README.md` are byte-identical to the three scripts in `tools/verify_readme_commands.py` (`check`, `print`, `fixture`). The harness runs each script with `bash -eu` and fails on any nonzero exit.

| README block | Stated context | Evidence at commit `0d718669…` | Result |
|---|---|---|---|
| **Set up and check** (`make setup`, `make check`) | Bash, repository root, uv, Python 3.12 | `setup.log`: `uv sync`, then "Clean-room guard passed". `check.log`: the `check` script ran under the harness; `ruff` reported "All checks passed!"; pytest gave **4425 passed, 24 skipped**; every registered gate passed, ending in `apcy council check: ok`; "1 passed" in 290.71 s. `build-evidence.json` records the same counts, and its `offline.log` sha256 `ee5fa41e…6f1616` matches. | **pass** |
| **Compile and render the pilot** | print tools installed (`docs/pdf.md`) | `print2.log`: the `print` script ran in the pinned print container. Both `apcy compile` steps passed, both renders passed, and both `render check` runs reported **0 failure(s)**. The checks included canonical `key.csv`, the leak checks on the booklets, the sheet, key and worksheet checks, and `pages.json`. The **seven PDFs in `print/` are byte-identical** to `src/build/exam-1/pdf/*.pdf` and to the entries in `../out/SHA256SUMS` (`tmp/print-pdfs.txt`). | **pass** |
| **Rehearse a fixture release** | the fixture rehearsal guide (`docs/release-check.md`): a clean disposable checkout, tools installed, proofs rendered, `PROOFS` set | `clone.log`, then `git -C checkout`: HEAD is `0d718669…`, and the working tree is clean. `fixture-setup.log`: `uv sync`, then guard passed on the checkout. `scanner.log`: `node --test` of the release scanner passed 12 of 12. `fx-full.log` and `study.log`: the proofs were rendered in the pinned print container, both render checks reported 0 failures, and the study PDF tests gave "9 passed". `proofs/` holds **7 fx-full and 136 study PDFs (143)** and **531 PNGs**. `fixture2.log`: the `fixture` script passed. `release build` and `release check --proofs` each reported **173 ZIP members, 172 manifest entries, 5 exam hashes, 35 exam PDFs, 136 study PDFs, 1 combined key, 0 desktop files**, and `check-no-python` ran on 3,724 decoded streams. | **pass** |
| Exam README, ENV-PY block | repository root, ENV-PY | `exam.log` covers all eight commands: `make setup && make check` (as above), `validate` ok, `verify` ok (22 script-verified and 38 conceptual), `blueprint conform --complete` ok, `keys check --complete` ok, `compile` ok, `compile --check` ok, and `tests/test_exam_readme.py`, whose printed statistics I diffed against the README section with **no difference** (`tmp/exam-log-table.txt`, `tmp/readme-table.txt`). | **pass** |
| Exam README, ENV-PDF block | `TARGET=exam EXAM=exam-1 bash .github/qualify-pdf.sh` with a fresh `/out`, then `sha256sum -c` | `build-evidence.json` records the offline ENV-PDF run, with 42 render checks, 0 failures and 74 verified files. I reran `(cd out && sha256sum -c SHA256SUMS)`: **74 OK, exit 0** (`gates/out-sha256sums.log`). `out/exam-1/pdf` holds the seven PDFs, `render-check.json`, `pages.json` and 65 page images at 1241 × 1754 px, which is 150 dpi on A4. The PDFs are A4 (595.28 × 841.89 pt). | **pass** |

The PDF in the release ZIP matches what the README and guide advertise. I opened `release.zip` (sha256 `accffd20…99af7`) and found 173 members: 172 PDFs plus `MANIFEST.json`. All 35 exam-slot PDFs are byte-identical to the 7 `proofs/fx-full/pdf` PDFs, repeated five times, as the guide says. All 136 study PDFs are byte-identical to `proofs/study`. `release/` sits next to `release.zip`, as the README says.

**Earlier failures (not defects).** `print.log` failed because a container mount was missing ("workdir … does not exist"), which is a host error. `fixture.log` failed because the source archive has no `.git`, so `git rev-parse --verify HEAD` exited 128 and the release step failed closed. The README asks for "Git" and the guide asks for a "clean disposable checkout", so this run was outside the stated context. The rerun in a real checkout (`fixture2.log`) passed.

### 4.2 C9.1 · Advertised counts, recounted from files

| Advertised (top-level README) | Recount | Match |
|---|---|---|
| Unit guides 5 | `study/guides/unit-1..5.md` | yes |
| Topic drill items 85 | `items/` per topic: unit 1 15, unit 2 13, unit 3 17, unit 4 16, unit 5 24 | yes |
| Drill worksheets 124 (24 + 100) | 24 topic `worksheet.md` files, and 200 generated files (100 worksheets + 100 answer sheets, which the README does not count) | yes |
| MCQ items 300 | `exams/exam-{1..5}/items`: 60 each | yes |
| FRQs 5 | one `frq.yaml` in each of exams 1–5 | yes |
| Forms with a print manifest 1 | only `exams/exam-1/manifest.yaml`, with fixtures excluded as the README states | yes |
| Release catalogue 0 | `exams/released.yaml`: `exams: []` | yes |
| `tools/readme_counts.py --check` | exit 0 (`gates/readme-counts.log`) | yes |

| Advertised (exam README) | Recount | Match |
|---|---|---|
| 60 questions; 16 in 5 shared sets | 60 numbered stems; sets of 3, 3, 3, 4 and 3 | yes |
| Unit, topic, skill category, skill, difficulty, answer tables | recounted from my `answer-key.pdf` extraction (all 60 rows) | every value matches |
| Stimulus mix: command-output 5, config-table 10, figure 4, log 13, message-document 8, stem-only 20 | counted from the printed labels: TERMINAL 6, 7, 10, 48, 60; TABLE 8, 12, 21, 32–34, 39, 45, 50, 57; FIGURE 19, 23, 47, 49; LOG 1, 3, 4, 11, 24–26, 30, 35, 51–53, 59; EXCERPT 13, 15–17, 40–43; none for the other 20 | yes |
| Estimated time 4,003 s | sum of `est_seconds` over 60 items = 4,003 | yes |
| Reading load 5,956 words | tool output (`exam.log`) and the earlier supplement's independent count | yes (not recounted by me) |
| Exam, manifest and FRQ hashes | `build/exam-1/hashes.json` and my fresh compile | yes |
| Timing: 80 min, 10-min break, 50 min | Section I and II directions | yes |

### 4.3 C9.2 · Gate results recorded

I ran these from the frozen `.venv` (`src/.venv/bin/apcy`), writing only into this folder. Logs are in `gates/`.

| Command | Result |
|---|---|
| `make setup`, `make check` | pass (`setup.log`, `check.log`, `build-evidence.json`), not rerun by me |
| `apcy guard` | passed on the pilot src (`setup.log`) and on the clean checkout (`fixture-setup.log`). On the frozen archive as shipped it exits 1 (`gates/guard-archive.log`), listing 79 generated files under `build/exam-1/` (72) and `build/review-bundle/` (7): 14 PDFs and 65 raster images. These are compiled outputs, not repository files, and the README warns that the guard "rejects PDFs even in ignored folders". None of them is in this folder. My one attempt to pass the guard a path argument was rejected by its argument parser (`gates/guard-checkout.log`, exit 2). That was my mistake in calling it, not a result. |
| `apcy registry check` | exit 0 |
| `apcy lint safety` | exit 0 |
| `apcy lint style` | exit 0. Four warnings, all on Exam 3 and fixture items, none on Exam 1. |
| `apcy validate exams/exam-1` | exit 0 |
| `apcy compile exams/exam-1 -o …` and `--check` | exit 0. `hashes.json`, `key.csv`, `alignment.csv` and `package.json` are byte-identical to `src/build/exam-1/` (rule 6.9). |

### 4.4 C9.3 · Content checks from my reading

| Check | Rule | Observation | Result |
|---|---|---|---|
| Safe fictional identifiers | 5.4, 5.5 | Every organization (Elmloop, Barrowmere, Settlefin, Cloudspur, Needlethorn, Brightquay), person, username, host and file name I read is in the `exam-1` namespace of `registry/scenarios.yaml`. The addresses are 10.51.4.8, 10.51.6.10/.17/.49/.52/.63 and 10.51.8.3/.7/.9 (inside 10.51.0.0/16), and 203.0.113.83/.84/.85/.90 (inside the documentation block 203.0.113.80/28). No domain appears. | pass |
| Introductory and defensive | 5.6 | The evidence is inert: logs, listings, tables and digests. Q4 and Q46 treat overflow conceptually, with no payload. The FRQ asks for defences. The only commands are `openssl enc -d` (Q6) and `chmod` (C(iii)). Q6 asks only for the option, as the 5.3.B.4 open point directs, and EK 5.3.B.4 lists the `openssl enc` commands as taught. | pass |
| Original material | 5.7 | Wording, scenarios and figures read as original. The figures are simple schematic SVGs. ROOM-CLEAN forbids any outside comparison, so this is judged on internal evidence only. | pass (limited, see §6) |
| Student-facing language and no marks | 6.8 | I searched all seven extractions: no "College Board", "Bluebook", "Advanced Placement" or AP mark (the only regex hits were the hostname `tour-ap`), no hook or field names, no production notes, no broken characters. | pass |
| Package separation | 6.8 | The booklets and answer sheet carry no key or explanation. Answers appear only in the four sealed review documents. | pass |
| Directions | C9.3 | Section I says 60 questions in 80 minutes, with no return after the break. Section II gives 6 sources, 50 minutes and five parts, and says to label responses by subpart and to write commands as entered. These agree with both READMEs and the worksheet. | pass |
| `calibration_anchor` | 6.7 | The earlier supplement reports 58 `none` plus two identifiers. `apcy validate` (form) passes. I did not re-read all 60 records for this field. | pass (on gate and same-stage evidence) |

### 4.5 C9.4 · Other defects

None recorded. The observations below carry no deduction. Each belongs to another criterion, or to none, and none breaks a numbered rule:

- **N1, spelling.** Q14 and its explanation use the British "licence(s)", while the rest of the exam uses American spellings ("behavior", "color", "catalog"). The verify hook is itself named `capacity.licence-cost`. No content rule sets a spelling variety. This is for the C8 or C3 reviewer to judge.
- **N2, explanation layout.** The explanations for Q26 and Q44 add a paragraph that walks through each distractor before the standard per-option lines, so their reasoning appears twice. The other 58 use one summary paragraph. This is presentation, for C8.
- **N3, exam README test command.** `uv run python tests/test_exam_readme.py`, run directly, prints the statistics block and asserts nothing. The assertion `test_pilot_statistics_match_source` runs under pytest inside `make check`, which `check.log` shows passing. The printed block equals the README. This is not a defect, but a reader may expect the command to fail on a mismatch.

## 5. Score

| Criterion | Score | Findings | Basis |
|---|---|---|---|
| 9 | **100** | none | I read the whole exam in this session (§3). All five README command blocks ran in their stated contexts at commit `0d718669…` and passed (§4.1). Every advertised count matches my recount (§4.2). The C9.2 gates are recorded (§4.3). The C9.3 content checks pass (§4.4). No open or disputed C9 finding. |
| 1–8, Overall | not assessed | — | outside this scope |

This replaces the earlier supplement's "C9 unset". Its reason for leaving C9 unset was the two un-run README blocks, and both now have passing runs at the same commit.

## 6. Limits

- **I did not execute the container or fixture runs myself.** `print2.log`, `fx-full.log`, `study.log`, `scanner.log`, `fixture-setup.log`, `fixture2.log`, `setup.log`, `check.log` and `exam.log` were produced by the session that ran the pilot in `pilot-c9.rmzXqN`. I verified what they produced, independently:
  - the pilot `src/` and `checkout/` are identical to the frozen archive (`diff -rq`, excluding `build`, `.venv` and `.git`);
  - the checkout is at the commit and its tree is clean;
  - the seven `print/` PDFs are byte-identical to the frozen ENV-PDF build;
  - the `release.zip` members are byte-identical to the proofs, and its counts are as stated.
- **The print container image** (local ID `eedff7d4…`, seen in the process list) could not be matched to a digest in `docs/pdf.md`, which describes a digest-pinned base. Its outputs being byte-identical to the frozen `../out` qualification run is the evidence that it is equivalent.
- **The fixture proofs may not come from `.github/release-render.sh`.** The guide renders them with `MODE=fixture bash .github/release-render.sh`. The logs show the same renders (`/out/fx-full/pdf` and `/out/study/pdf`, 0 failures) but not the wrapper invocation. The README block's job is to build and check from those proofs, and that passed, with `--proofs` comparing byte for byte.
- **Reruns.** `make setup` and the full `make check` were not rerun by me, as instructed. I rely on `build-evidence.json` and the finished duplicate `check.log`.
- **Originality (5.7)** is judged on internal evidence only, because ROOM-CLEAN forbids outside comparison.
- **Reading load.** I did not recount 5,956 words.
- **`calibration_anchor`.** I did not read the field in all 60 records.
- **Page images.** I viewed images only for section-i pp6, 7, 16 and 17. The rest I read as text. That is enough for C9 but is not C8 page coverage.
- **What was read.** This report rests on what is listed in §2 and nothing else.

## 7. Objections and open points

1. **The guard fails on the archive as shipped,** because of compiled PDFs and PNGs under `build/`. This is expected and not a repository defect, but any future evidence bundle should say so, so that it is not mistaken for one. The earlier supplement raised the same point.
2. **N1–N3** are passed to the orchestrator and later C8 reviewers as observations only.
3. **C9 at 100 does not clear Opus round four.** Clearance needs every criterion at 100 with no open or disputed finding (P25), and `opus-r3-01` (C2) and the C8 scope question raised in the earlier supplement are outside this file.

## 8. Clean-room statement

I am a clean-room agent and followed ROOM-CLEAN. I worked only from files inside this repository's frozen archive at `0d718669…`, from the named same-stage and pilot evidence derived from that commit, and from my own general knowledge. I did not open, search for or fetch:

- the course and exam description or any text extracted from it;
- any scratchpad discovery file or reference screenshots;
- any third-party exam-app clone;
- the real exam app, its screenshots or its published guides;
- `audits/`.

I did not ask another agent to summarize any of them. I used no delegate, no GitHub access and no live checkout. I created no artwork. I wrote no ledger entry and changed no file outside `src/build/opus-r4-c9/`.

## 9. Evidence files

All paths are relative to `src/build/opus-r4-c9/`. Hashes are in `opus-r4-c9.sha256`.

- `read/*.txt`: my extractions of the seven PDFs. `read/pdf.sha256` holds the hashes of the PDFs I read.
- `gates/*.log`: each command with its exit code. `gates/compile/exam-1/` is my fresh compile.
- `tmp/src-before.txt`, `tmp/src-after.txt`: the source integrity manifests, which are identical.
- `tmp/print-pdfs.txt`: hashes of the pilot `print/` PDFs.
- `tmp/exam-log-table.txt`, `tmp/readme-table.txt`: the exam README statistics diff inputs.
