# Exam 3 · Opus council review · round 2

## 1. Header

| Field | Value |
|---|---|
| Exam | exam-3 |
| Stage | opus |
| Round | 2 |
| Reviewer model | claude-opus-5-5 |
| Date | 2026-12-20 |
| Commit reviewed | `3b75f334e90c50047b6cf331cf392011f70e4587` (branch `review/opus-r2-3`) |
| exam_hash | `5079ebc6658e8f5f50746f51f790b1b2428db5e143d3552196f9e2cf5ee172e9` (confirmed by `uv run apcy council next exam-3` after compiling and rendering) |
| frq_hash | `58e39514a8a6c7afedaaa1296134c577770ca3351fc06f8db7c5bf84b57d3f61` (unchanged since Opus round 1) |
| manifest_hash | `9e2d04a35fd4afef8c36a3ffcca1802d85c269ad5e508c995f4f812507b8e3ed` |
| Scope | `changed` (ruling R16): items exam-3-q23, q26, q32, q37, q38, q39, q40, q47 and q49; criteria 1–9 and Overall; criteria 5, 7 and 9 over the whole exam; criterion 8 over all 66 pages, because `council next` scoped `criterion_8: all` |

None of the nine changed items belongs to a shared-stimulus set. The five sets (q19–21, q27–29, q34–36, q42–45 and q50–52) and their stimuli have unchanged hashes, so P31 adds no set items. The FRQ hash is unchanged, so my round-1 full FRQ solve carries over (P34).

Order of work: I fetched and checked out the commit, ran `make setup`, and rendered exam 3 in the Debian TeX container. I then compiled on the host and ran `council next` and `council bundle exam-3 --stage opus`. I solved the nine items from `build/review-bundle/exam-3/opus/section-i.pdf` and saved `solve-table.yaml`, with an extra copy in my scratchpad. Only then did I open `sealed/`, the item records, `key.csv`, the explanations, the earlier reports and the ledger, including my own `opus-r1.md`.

## 2. Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 23 | `exam-3-q23` | `8554a566c710` | A | A | yes | agree | - |
| 26 | `exam-3-q26` | `5bad2bd863b4` | D | D | yes | agree | - |
| 32 | `exam-3-q32` | `05f861b7c263` | B | B | yes | agree | - |
| 37 | `exam-3-q37` | `7e3d55d3ab9e` | C | C | yes | agree | - |
| 38 | `exam-3-q38` | `c7b908081f72` | A | A | yes | agree | - |
| 39 | `exam-3-q39` | `f97493bf9bc1` | D | D | yes | agree | - |
| 40 | `exam-3-q40` | `70d1fba303f9` | D | D | yes | agree | - |
| 47 | `exam-3-q47` | `3ddcfd7145a8` | B | B | yes | agree | - |
| 49 | `exam-3-q49` | `b24b6156662c` | D | D | yes | agree | - |

Reasoning saved before the key was opened:

- **Q23.** Only row 2 gives event 7 on rig-02 with `label=malicious` and a 91% `p_malicious`. Row 3's 91% is link utilization, row 4 is event 12 on cel-02, and row 5 is CPU load.
- **Q26.** In a smurf attack, spoofed broadcast requests make many hosts send echo replies to the victim. Row 3's replies fill mix-desk's incoming link. Row 2 would be a direct flood, not a smurf. Both "outgoing" options contradict "mix-desk sent no requests".
- **Q32.** All 64 hex characters of cast.txt equal jacket.pdf. cel.png shares only the prefix `a267bd4`, dialog.csv shares only the suffix `c7d3b`, and timings.txt shares nothing.
- **Q37.** K9 compares mix.txt with its own approved baseline and reports `different`. H2 was equal a week earlier, M6 checks another file, and B4 compares mix.txt with a different file.
- **Q38.** `shasum -a 256 music.txt` prints `8a93474a…`. The other digests are tempo.txt's SHA-256, a 40-character `shasum` default (not SHA-256) and an MD5.
- **Q39.** mix-02 reaches audio-nas on the same switch, so a boundary rule never sees the traffic. mix-desk's ACL is the wrong host. Source ANY would also cut off mix-desk. Option D blocks only 10.53.40.13 on port 445, and the default-allow leaves mix-desk working.
- **Q40.** kit-scan runs passive on a copy of the traffic, so it is the NIDS, and row 7 is its alert. leaf-edge is inline-prevent (a NIPS), so rows 3 and 5 are its alerts even when the response is report-only. Row 4 records a drop, not an alert.
- **Q47.** Exposure and cost are equal, so priority goes by impact. Play stops without score-ws, and club-ws holds private injury reports. court-pad and kit-scan hold public data and have substitutes.
- **Q49.** The drive connected at :10 and process 418 started at :11 (autorun). The file was erased at :13, before the folder was opened at :20. Nothing opened the cue list, and the file was erased, not replaced.

FRQ: hash `58e39514a8a6…` is unchanged since Opus round 1, so the round-1 14/14 before and after solve carries over (P34). I re-read all seven scoring-guideline pages and all six source pages at this build as part of the page inspection, and they match the texts I scored in round 1.

## 3. Scores

| Criterion | Score | Findings that lowered it | Basis |
|---|---|---|---|
| 1 Correctness | 100 | – | All 9 re-solves agree with the key, and each key is the only defensible option. Every fact in the changed stems, stimuli and explanations matches its stimulus. Q32's digests were compared character by character. `apcy verify exams/exam-3`: 15 script-verified, 45 conceptual. The changed items are all `kind: none` and each needs judgment. The other 51 items and the FRQ keep their round-1 full solves at unchanged hashes. |
| 2 Alignment | 100 | – | The changed items trace to the clean index (frameworks unchanged since the certified `13f1685`): q23 → 3.5.B.2/.3, q26 → 3.1.A.4, q32 → 4.4.A.5, q37 → 5.6.A.3, q38 → 5.6.D.2 (`shasum -a 256` is listed), q39 → 4.3.D.1/.2, q40 → 3.5.A.2 (the NIDS/NIPS classification is in 3.5.A), q47 → 4.4.B.3 and q49 → 4.1.C.4 (autorun). The skill letters fit the actions. q40 is tagged easy and q39 hard, both honest. |
| 3 Distractors | 100 | – | Each changed item has three plausible, single-flaw distractors. Q40 C (a report-only alert from the inline sensor) and Q49 A (wrong chronology) are strong but decidably wrong. Options are parallel: q26, q37, q38 and q40 have equal lengths. The key is uniquely longest on 4 of 60 items (q20, q39 by 1 character, q42, q59). |
| 4 Novelty | 100 | – | `apcy dupes`: 385 items, 70 FRQ parts, 0 failing, 0 waived, 0 reported, 0 leak candidates. I read `build/dupes.md` and `build/leaks.md`. All new identifiers are registered for exam 3 in `registry/scenarios.yaml` and appear in no other exam. |
| 5 Whole-exam construction | 100 | – | validate, blueprint conform `--complete` (5 exams), keys check `--complete`, blueprint check and both compile forms all pass. Recounted: keys A/B/C/D 15 each, one run of 3 (q17–19), difficulty E/M/H 16/29/15, hard per quarter 3/3/5/4, q1–8 easy or medium. Reading load 6,119 words, time 4,016 s ≤ 4,400 s, 5 sets / 16 questions, stimulus mix as in the README. |
| 6 FRQ | 100 | – | FRQ unchanged (same `frq_hash`). The round-1 solve carries over. `apcy frq check exams/exam-3/frq.yaml` and `apcy frq gate` pass (5 script-verified, 9 judgment-only). |
| 7 Diversity | 100 | – | Read the whole exam. The renamed hosts and files remove the round-1 cross-site echoes. The three hash items now test different decisions: q32 matches a full digest to a known sample, q37 picks the baseline comparison, and q38 picks the algorithm output. The key letters follow no content pattern. |
| 8 Presentation | 100 | – | All 66 pages were rendered at 150 dpi and inspected, with no clipping, overflow, bad breaks or illegible tables, logs or figures. Wrapped log lines carry continuation arrows. opus-r1-01 is fixed. |
| 9 Other | 99 | opus-r2-01 | README commands run and counts recounted. guard, registry check, lint safety and lint style pass. One residual namespace conflict inside Firline Sports (see opus-r2-01). `make setup`/`make check` were not run by me (ruling 4a): verified-content/guard published on `3b75f33`. |
| **Overall** | **99** | opus-r2-01 | Lowest of criteria 1–9. |

## 4. Findings

### Restated round-1 findings (P30)

#### opus-r1-01 · criterion 8 · Minor −2 → **fixed**

- **Was:** The Q23 and Q40 explanations opened with "A/D is correct." and labelled options "Supported:"/"Defeated:" (Q23 B unlabelled). Q38 and Q39 also had a verdict paragraph.
- **Checked at this build:** `explanations.pdf` p. 5 (Q23), p. 9 (Q37, Q38), p. 10 (Q39, Q40) at 150 dpi. Each is now one rationale paragraph plus one plain line per option, in the same voice as the other 56. In the records, `exams/exam-3/items/q23.yaml`, `q38.yaml`, `q39.yaml` and `q40.yaml` have a single `explanation` paragraph, and their `option_evidence` carries no labels. `pdftotext explanations.pdf | grep -E "Supported:|Defeated:|is correct"` finds nothing, and `grep -l "Supported:\|Defeated:" exams/*/items/*.yaml` finds nothing in any exam.
- **Status:** fixed.

#### opus-r1-02 · criterion 9 · Minor −2 → **fixed**

- **Was:** frames.bin was the Q19–21 studio player and also "a known malware sample" in Q32. cue.txt, asorrel, score-ws, rig-02, prop-bay and tone-desk recurred across organizations or in conflicting roles.
- **Checked at this build:** Q32 (section-i p. 10) now uses jacket.pdf as the malware sample and cast.txt as the match, so frames.bin and cue.txt appear only in the Q19–21 listing. Q38 (p. 13) is now `ipell@reed-pc` with music.txt and tempo.txt. Q23 (p. 7) uses cel-01 and cel-02 in place of score-ws and prop-bay. Q26 and Q39 (pp. 8, 14) use mix-desk, mix-02 and audio-nas at Whiteplume, so tone-desk appears only in Q06 and Q49 (both Highreed rehearsal). Q37 uses mix.txt, beats.txt and takes.csv. Q47 uses club-ws, and Q49 uses part.txt. A script over every exam-3 item, stimulus and the FRQ (names with hyphens, file names, user@host) now finds these names in one organization each: score-ws (Firline), rig-02 and frame-nas (Celgrove), prop-bay (Thorncap) and tone-desk (Highreed). Every new name is registered for exam 3 and absent from exams 1, 2, 4 and 5.
- **Status:** fixed. The residual instance below is new and was not listed in round 1, so it gets its own id (P17).

### New finding

#### opus-r2-01

- **Criterion:** 9 (other: scenario realism and namespace coherence)
- **Severity / deduction:** Minor, −1
- **Location:** `section-i.pdf` p. 3 (Q09), p. 14 (Q40) and p. 17 (Q47). Records: `exams/exam-3/items/q09.yaml`, `q40.yaml` and `q47.yaml`.
- **Rule:** content-rules 5.4 (exam namespace) and the realism standard applied in opus-r1-02: a name keeps one identity within a form.
- **Finding:** Two Firline Sports hosts take incompatible roles:
  - **kit-scan.** In Q09 it is a device whose sole account can "erase equipment records". In Q47 it is a league endpoint whose workload is the "Public equipment list", and an outage means "Use printed copies". In Q40 it is `kit-scan ids[118]`, a passive network sensor that receives a copy of court traffic and is the NIDS the key depends on.
  - **leaf-edge.** In Q09 it is a device whose factory account can "change court times". In Q40 it is `leaf-edge ids[221]`, the inline-prevent sensor that blocks sources.

  No key is affected, because Q40's rows 1–2 state each sensor's mode. But a student meets the equipment-list endpoint as the network IDS, and a court-scheduling device as the inline IPS. That weakens the realism of independent items in the same way opus-r1-02 did. Q40 was revised in this cycle (commit `0d01db0`) and kept these names. This is milder than the frames.bin case because it stays within one organization and involves no malware reversal.
- **Opened to verify:** section-i pp. 3, 14 and 17 at 150 dpi. The three item records. `registry/scenarios.yaml` (both names are registered exam-3 hostnames). The name-to-item script described under opus-r1-02.
- **Candidate fix:** In Q40, use two unused registered or new exam-3 sensor names (for example `court-ids` and `court-ips`) for the two sensors, or rename the hosts in Q09 and Q47. A suggestion only (P26).
- **Status:** open. I missed this pair in round 1, where I listed only cross-organization reuse.

### Observations considered and not recorded

- **Q26 row 2** ("Burst of ICMP requests addressed to mix-desk") is a decoy row that a pure smurf does not need. It exists to separate a direct flood from reflected replies, and the stem's "fits that diagnosis" makes D unique.
- **Q49's stem** now states that autorun was enabled. That leaves the chronology (row 4 after row 3) as the deciding step against A. It still fits 1.B and the item is honestly tagged `judgment: true` with runner-up A.
- **Q38** pairs `md5sum` with macOS-style `shasum` in Zsh, as noted in round 1. The index names only `shasum -a 256`, and the 40-character and MD5 distractors are ruled out by the command shown. Not recorded.
- **Q39** gains the uniquely-longest key by one character (65 vs 64). The form total of 4 of 60 is far below the 30% limit.

## 5. Coverage

### Pages inspected at 150 dpi (66 of 66)

Every page was rasterized with `pdftoppm -r 150` and viewed. Text was also read with `pdftotext -layout`. The bundle booklets are byte-identical to `build/exam-3/pdf`.

| Document | Pages | How |
|---|---|---|
| section-i.pdf | 1–22 | Read in full. Q23, 26, 32, 37–40, 47 and 49 solved before the key. All pages inspected visually. |
| section-ii.pdf | 1–18 | Sources S1–S6 and all 14 part pages read and inspected visually |
| answer-sheet.pdf | 1 | Visual |
| answer-key.pdf | 1–2 | Checked against `key.csv` and the item tags. Visual. |
| explanations.pdf | 1–15 | All 60 explanations read (now 15 pages, was 16). Visual. |
| scoring-guidelines.pdf | 1–7 | All 14 parts read. Visual. |
| score-worksheet.pdf | 1 | Worked example recomputed: 37×70/60 + 9×30/14 = 62.45%. Visual. |

### Records and files read

Item records q01–q60 (the nine changed items in full, the rest for the namespace and whole-exam checks), the five shared stimuli, `frq.yaml`, `exams/exam-3/README.md`, `registry/scenarios.yaml`, `specs/framework/unit-3.yaml` to `unit-5.yaml` and `skills.yaml` (certified at `13f1685`, no later change), `docs/drafting/review-brief.md`, `reviews/exam-3/opus-r1.md` (after the solves were saved) and `reviews/exam-3/finding-classes.md`. I did not open the CED, scratchpad discovery files, `bluebook-refs/`, `clones/` or `audits/`.

### Commands run at this commit

| Command | Result |
|---|---|
| `sh render-container.sh . 3` (compile and render in the container) | render check: 0 failures |
| `apcy council next exam-3` | stage opus, changed scope of the 9 items, criterion 8 all pages, unresolved opus-r1-01 and opus-r1-02 |
| `apcy validate exams/exam-3` | ok |
| `apcy verify exams/exam-3` | ok: 15 script-verified, 45 conceptual |
| `apcy blueprint conform --complete exams/exam-3` | ok (notice: reading-load mean not checked) |
| `apcy blueprint conform --complete` on all five exams | ok (5 exams) |
| `apcy keys check --complete exams/exam-3` | ok |
| `apcy compile exams/exam-3` and `--check` | ok |
| `python tests/test_exam_readme.py exam-3`; `pytest -q tests/test_exam_readme.py` | counts and hashes match; 7 passed |
| `apcy dupes` | 0 failing, 0 waived, 0 reported, 0 leak candidates |
| `apcy frq check exams/exam-3/frq.yaml`; `apcy frq gate` | pass |
| `apcy blueprint check` | ok (5 blueprints) |
| `apcy registry check`, `apcy lint safety`, `apcy lint style` | pass (lint style warnings only on fixtures) |
| `apcy guard` | Fails only on 14 ignored `build/` PDFs and PNGs. With `build/` moved aside: passed. |
| `make setup` | ok |
| `make check` | Not run (ruling 4a). verified-content/guard published on `3b75f33`. |

### Not covered

- `make check` and the ENV-PDF qualification script were not run by me, by ruling 4a.
- The 51 unchanged items and the FRQ were not re-solved. Their round-1 full solves carry over at unchanged hashes (P34).

## 6. Ledger entry

Appended to `reviews/exam-3/ledger.yaml`:

```yaml
- stage: opus
  reviewer_model: claude-opus-5-5
  date: '2026-12-20'
  exam_hash: 5079ebc6658e8f5f50746f51f790b1b2428db5e143d3552196f9e2cf5ee172e9
  scores: {'1': 100, '2': 100, '3': 100, '4': 100, '5': 100, '6': 100, '7': 100, '8': 100, '9': 99, overall: 99}
  covered_items: [exam-3-q23, q26, q32, q37, q38, q39, q40, q47, q49 at their current hashes, full_solve true]
  findings:
  - {id: opus-r1-01, status: fixed, item: exam-3-q23, criterion: '8'}
  - {id: opus-r1-02, status: fixed, item: exam-3-q32, criterion: '9'}
  - {id: opus-r2-01, status: open, item: exam-3-q40, criterion: '9'}
  report: reviews/exam-3/opus-r2.md
  pages: [66 rows from build/exam-3/pdf/pages.json]
```

The hashes file is `reviews/exam-3/hashes-opus-r2.json`, copied from `build/exam-3/hashes.json`.
