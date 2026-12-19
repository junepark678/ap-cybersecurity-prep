# Exam 1 · Fable · Round 6

## 1. Header

| Field | Value |
|---|---|
| Exam | `exam-1` (Practice Exam 1) |
| Stage and round | Fable, round 6 (changed-item re-review, P29–P34, ruling R16) |
| Reviewer model | `claude-fable-5-2` |
| Date | 2026-12-20 |
| Commit | `cdea3877fe18d708a70359e7f9026addae2ca695` (fetched from `fix/53-e1-fable-r5`) |
| `exam_hash` | `7d3b6ad14cf35c499437f7ed257237d6853c5c71550a30a268ee2eddbe16194c` (unchanged since round 5) |
| `frq_hash` | `1eed74a47d2015a66d2466a0a9a89bd3e66572365c7adc62aabe072c91da426d` (unchanged since round 3) |
| Manifest hash | `2ecb5061eed7458fdf9e58bece2204136028d5c2815ce51bac626ecf3a8449c7` |
| `hashes.json` sha256 | `6de523059dabafa33c2710145eb6f30eaae8b63d85bf1af35cd0e8c5c5af190e` (byte-identical to `hashes-fable-r5.json`) |
| Review brief sha256 | `ddc09a4708754c76dd16d561d0c0ddb4e84121534f96fc376837e4b983eddd27` |
| Issue | #53 |
| Scope | `changed`. Items: none. Pages: none. Removed pages: none. Criteria that `council next` names: 9 and Overall. Unresolved earlier finding: `fable-r5-01`. |

**Result.** The fix holds. `ap-north`, `ap-south` and `ap-lounge` are now in the `exam-1` hostnames, they appear in no other namespace, and `uv run apcy registry check` passes. I close `fable-r5-01` as fixed. Criterion 9 returns to 100, and with criteria 1–8 carried from round 5, every score including Overall is 100. I raise no new finding.

I compiled and rendered Exam 1 in the Debian TeX container (`render check: 0 failure(s)`). The exam hash is the one in my round 5 record. `uv run apcy council status exam-1` shows Astra (12 rounds) and Opus (8 rounds) satisfied at that hash, with no unresolved finding and no score below 100. Before this round, `uv run apcy council next exam-1` named stage `fable`, no items, no pages, criteria 9 and Overall, and the one unresolved finding. That matches the task.

### What changed since round 5

The diff from `4caa266` (my round 5 commit) to `cdea387` touches one line of one file:

```
registry/scenarios.yaml | 2 +-
-    hostnames: [press-elm, …, line-ops, elm-watch]
+    hostnames: [press-elm, …, line-ops, elm-watch, ap-north, ap-south, ap-lounge]
```

No exam record, stimulus, blueprint, tool, test or document changed. The registry is outside the exam hash, so the item hashes, `frq_hash`, the manifest hash and all 65 page hashes equal my round 5 rows.

### Clean-room attestation

- I worked only from this repository at the commit above and from general knowledge. I did not open, search for or fetch the course and exam description or text from it, any scratchpad discovery file, `bluebook-refs/`, `clones/`, `audits/`, reference screenshots, or the real exam app or its guides. I asked no one for a summary and followed no source locator. My repository searches excluded the dirty-room folders.
- The only change under `docs/clean-room/` since `13f1685` is additions to `wall-log.md`. The clean index files are unchanged.
- I wrote only this report, `hashes-fable-r6.json` and one ledger round.

### Solve-before-key attestation

No item is in scope, so no solve was due this round. The round 5 solves of Q24–Q26 were saved before their keys were opened, as that report records, and the three item hashes are unchanged.

## 2. Solve table

No item is in scope. The table restates the three items the finding touched, so the carried solves can be checked against the current hashes.

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 24 | `exam-1-q24` | `302d1ff29d60` | D | D | yes (round 5, carried) | agree | `fable-r5-01`, now fixed |
| 25 | `exam-1-q25` | `ded7a01a2b5d` | C | C | yes (round 5, carried) | agree | - |
| 26 | `exam-1-q26` | `0cf8449b243e` | D | D | yes (round 5, carried) | agree | - |

The other 57 questions and the FRQ keep their earlier Fable full solves under P34. Every item hash in `build/exam-1/hashes.json` equals its row in `hashes-fable-r5.json`.

## 3. Scores

| Criterion | Score | Findings that lowered it | Basis this round |
|---|---:|---|---|
| 1 Item correctness | 100 | - | Carried from round 5; no item hash changed |
| 2 Framework alignment and calibration | 100 | - | Carried from round 5 |
| 3 Distractor quality and answer spotting | 100 | - | Carried from round 5 |
| 4 Novelty and leakage | 100 | - | Carried from round 5; `apcy dupes` rerun, 0 failing and 0 leak candidates |
| 5 Whole-exam construction | 100 | - | Carried from round 5; the exam hash is unchanged, so P32 asks for no new read |
| 6 FRQ and scoring guidelines | 100 | - | Carried from round 3; `frq_hash` unchanged |
| 7 Diversity inside the exam | 100 | - | Carried from round 5 |
| 8 Presentation | 100 | - | Carried; all 65 page hashes equal my round 5 rows, and `council next` lists no page |
| 9 Other findings | 100 | - | Scored again under P34. `fable-r5-01` is fixed, and the light verification of step 4a passes |
| Overall | 100 | - | Lowest of 1–9 |

### Criterion 9, scored again

Criterion 9 was at 99 in round 5, so P34 has it scored again. Its one deduction was `fable-r5-01`. With that closed, I looked for anything the fix could have introduced and found nothing.

- **The fix adds names and nothing else.** The twelve earlier `exam-1` hostnames are unchanged and in the same order.
- **The registry is well formed.** `apcy registry check` validates the file against `schemas/registry.schema.json` before it harvests, and it passes. The three names are DNS labels, and the namespace now holds 15 hostnames; Exams 3 and 5 hold 21 and 17.
- **The names now get the cross-namespace search.** `docs/contracts.md` says each registered hostname is searched for in the text of every other namespace, and a hostname with a hyphen is matched anywhere. This is the protection whose absence made round 5's finding matter. The check passes, so no other exam, the study pool or a fixture uses the three names.
- **The content rules still hold.** `apcy lint safety` and `apcy lint style` pass.

## 4. Findings

### Earlier findings (P30)

#### fable-r5-01 · The three new access-point names are not in the Exam 1 namespace

**Fixed · criterion 9 · was Minor, −1 · deduction removed.**

- **What I asked for.** Content rule 5.4 puts every host in the exam's own namespace in `registry/scenarios.yaml`. In round 5, `ap-north`, `ap-south` and `ap-lounge` were printed in the Q24–Q26 source and in Q24 but were not registered.
- **What changed.** `cdea387` appends the three names to `namespaces.exam-1.hostnames`. This is the candidate fix I suggested. P18 says adopting a candidate closes nothing by itself, so I checked it as I would any change.
- **Registered.** I loaded the registry and read the list. It holds 15 names and the last three are `ap-north`, `ap-south` and `ap-lounge`, spelled as the exam prints them. The 19 uses under `exams/exam-1/` (8 in `stimuli/exam-1-s02.yaml`, 11 in `items/q24.yaml`) use only those three spellings.
- **No collision.** I walked every value in every category of all seven namespaces.
  - Each of the three names occurs once, under `exam-1` hostnames.
  - No other registry value contains any of them.
  - No hostname repeats within or across namespaces, and no value of any category sits in two namespaces.
  - A search of the repository outside `reviews/` and the dirty-room folders finds the names only in `registry/scenarios.yaml`, `exams/exam-1/stimuli/exam-1-s02.yaml` and `exams/exam-1/items/q24.yaml`.
- **Gate.** `uv run apcy registry check` prints `content lint passed` and exits 0. `tests/test_content_lint.py` and `tests/test_content_context.py`, which hold the registry tests, pass (797 tests).
- **Exam untouched.** `git diff 4caa266 cdea387` shows the registry line only, and the rebuilt `hashes.json` and `pages.json` are byte-identical to round 5's.

### New findings

None.

### Observations with no deduction

1. **The harvest still does not read an `ap=` field.** `apcy registry check` would again pass if a later edit put an unregistered name in such a field, because the harvest reads `host=`, `hostname=`, `Host:` and syslog hosts. That is a limit of the tool, and no content rule is broken today, so I record it without a deduction (P16). Round 5 scanned the `key=value` log fields of all five exams and found only these three names outside a namespace, and no exam content has changed since.
2. **"The wireless access point" in Q25.** My round 5 observation stands unchanged. The text is the same and no rule is broken.

## 5. Coverage

### Read or checked in full

| Material | Coverage |
|---|---|
| Diff | `git diff 4caa266 cdea387` in full (one line of `registry/scenarios.yaml`) |
| Registry | `registry/scenarios.yaml`: every value of every category in all seven namespaces, by script and by reading the `exam-1` block |
| Contract | The Registry section of `docs/contracts.md` (schema, harvest table and cross-namespace search) |
| Exam 1 uses | Every line under `exams/exam-1/` that prints one of the three names |
| Build | `build/exam-1/hashes.json` and `build/exam-1/pdf/pages.json`, compared with `hashes-fable-r5.json` and my round 5 ledger rows |
| Reports | `fable-r5.md` in full; the round list of `reviews/exam-1/ledger.yaml` |

Carried under P34: the earlier full solves of all 60 questions and the FRQ, the whole-exam reads behind criteria 5 and 7, and the inspection of all 65 pages. I viewed no page image this round, because no page hash changed and `council next` lists none.

### Commands run (step 4a)

All on the host, except the container render. All exited 0.

- Container: `apcy compile` and `apcy render` for Exam 1, `render check: 0 failure(s)`.
- `apcy registry check`, `apcy lint safety` and `apcy lint style`: `content lint passed` each.
- Each of Exams 1–5: `apcy validate`, `apcy verify`, `apcy keys check --complete` and `apcy blueprint conform --complete`. Exam 1 verifies as 21 script-verified and 39 conceptual items.
- Exam 1 README: `apcy compile exams/exam-1`, `apcy compile exams/exam-1 --check` and `python tests/test_exam_readme.py`. The host compile left `hashes.json` and `pages.json` byte-identical to the container output.
- `apcy dupes`: 385 items and 70 FRQ parts, 0 failing, 0 waived, 0 reported, 0 leak candidates.
- `uv run python -m pytest -q tests/test_exam_plans.py tests/test_blueprint_freeze.py tests/test_exam_readme.py tests/test_exam_1_evidence.py tests/test_verify_radio.py tests/test_verify_set1.py`: 190 passed.
- `uv run python -m pytest -q tests/test_content_lint.py tests/test_content_context.py`: 797 passed.
- `apcy council check` and `apcy council status exam-1` after adding the ledger round.

### Not covered

- **`make check`.** Not run, by the step 4a instruction. This commit has no published `verified-content` or `verified-guard` status. The orchestrator's full local gate on the PR stands in for it and must pass before merge.
- **`apcy guard`, `apcy frq gate` and `apcy frq check`.** Not run this round. They are part of the gate above, and the FRQ is unchanged.
- **README PDF qualification** (`qualify-pdf.sh` in ENV-PDF). Not run. I used the container render script from the common brief.
- **Exam 2–5 README commands beyond those listed.** I ran `compile`, `compile --check` and the README script for Exam 1 only. The pytest README file covers all five.
- **A new read of the exam.** None was due: no item, stimulus or page changed, so I solved nothing again and re-read no booklet.
- No mutation or permutation sweeps, per step 4a. In particular I did not plant a colliding name to watch the registry check fail; the repository's own tests cover that case.

## 6. Ledger entry

One round is appended to `reviews/exam-1/ledger.yaml`: stage `fable`, the three items the closed finding touched with their carried full solves, scores of 100 for criteria 1–9 and Overall, the finding `fable-r5-01` as `fixed`, and all 65 `pages` rows from `build/exam-1/pdf/pages.json`. `reviews/exam-1/hashes-fable-r6.json` is a copy of `build/exam-1/hashes.json`.
