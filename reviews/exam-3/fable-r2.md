# Practice Exam 3 · Fable review, round 2

## Header

| Field | Value |
|---|---|
| Exam | `exam-3` (issue #48) |
| Stage | `fable` |
| Round | 2 |
| Reviewer model | `claude-fable-5-2` |
| Date | 2026-12-20 |
| Commit reviewed | `935891516b0818e2111f142a30d5a857e137d839` (branch `review/fable-r2-3`, from `integrate/r6`) |
| `exam_hash` | `2ce681aba86bdfab164a1e7c9a59a7e3068afd85952c0c75efe3e40a7827b169` |
| `frq_hash` | `58e39514a8a6c7afedaaa1296134c577770ca3351fc06f8db7c5bf84b57d3f61` (unchanged since round 1) |
| `manifest_hash` | `9e2d04a35fd4afef8c36a3ffcca1802d85c269ad5e508c995f4f812507b8e3ed` (unchanged since round 1) |
| Scope | `changed` (ruling R16): item `exam-3-q39`; criteria 1 to 9 and Overall, with 5, 7 and 9 rescored for the whole exam; criterion 8 on changed pages, of which there are none; unresolved finding `fable-r1-01` |

`uv run apcy council next exam-3` reported stage `fable`, scope `changed`, items `exam-3-q39`, criterion 8 pages `[]`, removed pages `[]` and unresolved findings `fable-r1-01`. Astra round 8 and Opus round 4 are the two ledger rounds before this one and both are on this `exam_hash` with every score 100 and no open finding, so the stage order holds (P5).

I confirmed the `exam_hash` four ways, and all agree: the bundle's `solve-table.yaml`, `build/exam-3/hashes.json` from the container build, `build/exam-3/hashes.json` from a separate host `apcy compile` (byte-identical to the container file), and `python tests/test_exam_readme.py exam-3`.

### What changed since round 1

`reviews/exam-3/hashes-fable-r1.json` and the current `build/exam-3/hashes.json` differ in two values only: `exam_hash`, and the hash of `exam-3-q39` (`f97493bf9bc1` to `260c1a90dab9`). The other 59 item hashes, the FRQ hash and the manifest hash are equal. In `exams/exam-3/items/q39.yaml` the one changed line is `scenario:`, from `whiteplume-frame-nas-local-acl` to `whiteplume-audio-nas-local-acl`.

### Order of work

1. I fetched `integrate/r6`, checked out the commit, and ran `git diff c72f2f2 9358915 -- . ':!reviews'` as the round brief asks (result under Gates).
2. I rendered the exam in the container (`render check: 0 failure(s)`) and built the bundle.
3. I solved Q39 from `section-i.pdf` page 14 (text and the 150 dpi page image) and saved `build/review-bundle/exam-3/fable/solve-table.yaml` at 2026-12-19T17:37:04Z, which is 2026-12-20 local time (SHA-256 `41a2767907c08a3f4557211e87fe4e77391bc6ba9a8eaac5cf9443657f4ca7a9`).
4. Only then did I open the Q39 record, the key, the explanation, `registry/scenarios.yaml`, my round 1 report and the ledger.

One disclosure about step 1. I ran the full diff, not only `--stat`, before solving. Besides the changed `scenario:` line it printed six context lines of the Q39 record: the fingerprint's `concept`, `evidence_kind` and `direction`, `artifacts: - table` and the word `verification:`. It printed no key, option, option evidence or explanation. My solve rests on the printed tables alone, as the reasoning below shows, and I count it as a full solve. I record this so that the orchestrator can judge it.

I did not read the Astra round 8 report. After my solve was saved I read the first 40 lines of `reviews/exam-3/opus-r4.md` (its header and one solve row) and the ledger's stage, date, hash, score and finding rows, to match the layout. I took no score or verdict from them.

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 39 | `exam-3-q39` | `260c1a90dab9` | D | D | yes | agree | - |

My reasoning, written before the key was open:

- The task is to stop mix-02 (10.53.40.13) reaching audio-nas (10.53.40.20) on inbound TCP port 445 while mix-desk (10.53.40.12) keeps that access.
- **A** fails. The host table says mix-02's path to audio-nas is the same switch and does not pass the boundary firewall, so a rule there never sees the traffic.
- **B** fails. A local ACL on mix-desk filters traffic that arrives at mix-desk. Traffic from mix-02 to audio-nas never does.
- **C** fails. It is on the right device, but source `ANY` also denies mix-desk.
- **D** is right. The rule is on audio-nas, where the traffic arrives, and it matches only source 10.53.40.13 on port 445. The caption says unmatched traffic is allowed, so mix-desk keeps port 445. Existing rules 1 and 2 cover ports 443 and 23, so rule order cannot change the result.

There is no tie and no missing information. The key in `build/exam-3/key.csv` and on `answer-key.pdf` page 2 is D. `apcy verify` runs the item's `firewall.local-acl` hook and passes, and my own trace of the four options against the two tables gives the same result (P12).

The other 59 items and the FRQ keep their round 1 full solves at unchanged hashes (P34). The FRQ was not in scope, so there are no free-response rows this round.

## Scores

| Criterion | Score | Findings that lowered it |
|---|---|---|
| 1 Item correctness | 100 | - |
| 2 Framework alignment and calibration | 100 | - |
| 3 Distractor quality and answer spotting | 100 | - |
| 4 Novelty and leakage | 100 | - |
| 5 Whole-exam construction | 100 | - |
| 6 FRQ and scoring guidelines | 100 | - |
| 7 Diversity inside the exam | 100 | - |
| 8 Presentation | 100 | - |
| 9 Other findings | 100 | - |
| Overall | 100 | - |

Overall is the lowest of the nine scores. No finding is open or disputed.

### Basis for each score

- **1.** Q39 has one defensible option and it is the key. Every fact in the stimulus, stem, option evidence and explanation is true of the tables. The item is `computed` and its hook passes.
- **2.** The record and blueprint slot 39 agree on LO 4.3.D, EKs 4.3.D.1 and 4.3.D.2, skill 2.D, no AI support, `hard`, and a configuration table. `specs/framework/unit-4.yaml` gives 4.3.D as configuring traffic rules for one host, 4.3.D.1 as a local firewall protecting one host even on a compromised network, and 4.3.D.2 as a host firewall using an ACL locally. Skill 2.D is putting a mitigation in place and recording it, which the change-record task does. Nothing the key needs lies outside those statements. The label change does not touch any of this.
- **3.** Each distractor is plausible and decidably wrong for one stated reason: perimeter rule for internal traffic, rule on the wrong host, and a source that is too broad. The four options share one grammar and near-equal length, and the key sits at `planned_key` D. The three `misconception_tags` match those errors.
- **4.** `apcy dupes` reports 385 items and 70 FRQ parts with 0 failing, 0 waived and 0 reported pairs and 0 leak candidates, and I read `build/dupes.md` and `build/leaks.md`. The fingerprint (`document`, `local-acl-placement-for-internal-traffic`, `table-row`, `forward`) is true of the item and equals the blueprint's. No other item in the exam shares its concept, and the two other topic 4.3 items (Q6 and Q22) ask different decisions.
- **5.** Rescored for the whole exam. `apcy validate`, `apcy blueprint check`, `apcy blueprint conform --complete` and `apcy keys check --complete` pass. `tests/test_exam_readme.py exam-3` recounts every figure in the exam README from the records and exits 0. My own recount from the 60 records: 15 keys on each letter, longest key run 3, 4,016 estimated seconds, 16 easy, 29 medium and 15 hard, five sets covering 16 items. These equal my round 1 counts.
- **6.** The FRQ hash is unchanged and `apcy frq check` passes (5 script-verified, 9 judgment-only). My round 1 solve of all 14 parts stands.
- **7.** Rescored for the whole exam. I regrouped the 60 records by LO, task shape, evidence kind, direction, scenario and misconception. There are 59 distinct LOs (4.4.C twice, as in round 1), no repeated concept, 179 misconception tags with none repeated, and 49 distinct scenario labels, where the only repeats are the five sets. The new Q39 label is unique in this exam and in all five exams. The four Whiteplume items (Q26, Q39, Q48 and Q56) carry four different labels and ask four different decisions.
- **8.** Scope is changed pages, and there are none. All 66 page hashes in my `build/exam-3/pdf/pages.json` equal the 66 page rows of my round 1 ledger entry, document by document and page by page. The scenario label is not printed. I still looked at the Q39 page (`section-i.pdf` page 14) at 150 dpi while solving, and read the Q39 entry on `explanations.pdf` page 10 and `answer-key.pdf` page 2. They are clean and agree with the record.
- **9.** Rescored for the whole exam. `fable-r1-01` is fixed, and I found nothing new. Gate results are below.

For criteria 5, 7 and 9, "the whole exam read" rests on my round 1 read of every record and page, together with the byte-level evidence above that nothing but the Q39 label has changed since. I did not read all 60 records line by line again this round.

## Findings

### fable-r1-01

- **Criterion:** 9
- **Severity and deduction:** Minor, 1 point in round 1. No deduction now.
- **Location:** `exams/exam-3/items/q39.yaml`, line 123, field `scenario`
- **Rule:** content rule 6.7, "`fingerprint` and `scenario` describe the item as drafted."
- **Round 1 finding:** the label read `whiteplume-frame-nas-local-acl`, but the item's file server had been renamed `audio-nas`, and `frame-nas` is another site's host (Celgrove Studio, Q46 and shared stimulus `exam-3-s01`).
- **Status change:** `open` to `fixed`.
- **Reason:** the field now reads `whiteplume-audio-nas-local-acl`, which is the candidate fix from round 1. Each part of the label describes the item as printed:
  - `whiteplume`: the first table's caption names Whiteplume Acoustics, an organization in the exam-3 namespace of `registry/scenarios.yaml`.
  - `audio-nas`: the file server in the host table, the second caption, the stem and three options. It is in the exam-3 `hostnames` list.
  - `local-acl`: the second table is "Local ACL on audio-nas", and the keyed entry changes that ACL.
- **Verified by:**
  - `grep -n 'audio-nas\|frame-nas' exams/exam-3/items/q39.yaml` gives 11 lines with `audio-nas` and none with `frame-nas`.
  - The old label now appears in no file except earlier review reports.
  - I repeated the round 1 scan of all 60 labels for a registry host name that the item and its shared stimulus lack. Q39 no longer appears. The one remaining match is Q55's `court-pad-service-access`, which I checked in round 1 and still accept: it describes the court display the item is about.
  - The label is unique across the items of all five exams.
- **The fix itself:** reviewed like any other change (P18). It alters one metadata line. The item hash changed as expected and no printed page changed.

No new finding this round.

## Gates and counts

| Command | Result |
|---|---|
| `git diff --stat c72f2f2 9358915 -- . ':!reviews'` | 2 files, 2 insertions, 2 deletions: `exams/exam-3/README.md` (the Exam hash line) and `exams/exam-3/items/q39.yaml` (the `scenario:` line) |
| `uv sync --locked` | exit 0 |
| `sh render-container.sh <worktree> 3` | `render check: 0 failure(s)`; 7 documents, 66 pages |
| `uv run apcy validate exams/exam-3` | ok |
| `uv run apcy verify exams/exam-3` | ok; 15 script-verified, 45 conceptual; Q39 is script-verified |
| `uv run apcy blueprint conform --complete exams/exam-3` | ok |
| `uv run apcy keys check --complete exams/exam-3` | ok |
| `uv run apcy compile exams/exam-3` and `--check` | ok; `hashes.json` byte-identical to the container build |
| `uv run python tests/test_exam_readme.py exam-3` | exit 0 |
| `uv run apcy dupes` | exit 0; 385 items and 70 FRQ parts, 0 failing, 0 waived, 0 reported, 0 leak candidates |
| `uv run apcy blueprint check` | ok |
| `uv run apcy frq check exams/exam-3/frq.yaml` and `uv run apcy frq gate` | pass |
| `uv run apcy lint style`, `lint safety`, `registry check` | pass; no style warning for exam-3 |
| `uv run apcy council check`, `council status exam-3` | ok (5 ledgers); `cleared: true` (details under Ledger entry) |
| `make setup && make check` | not run, as the round brief directs (light verification) |

For `make check` I rely on verified-content/guard published on `c72f2f2`. I did not look up those statuses myself; the orchestrator confirms them before merge. The diff in the first row shows that the only non-review changes between `c72f2f2` and the reviewed commit are the two lines named there, and every gate above that reads those two files passes at the reviewed commit.

Not run this round: `apcy guard` (covered by the published guard status; in round 1 it passed on the clean tree), the ENV-PDF qualification script in the exam README, and any mutation or permutation sweep.

## Coverage

| Document | Pages | What I did this round |
|---|---|---|
| `section-i.pdf` | 14 | Solved Q39 from the text and inspected the page image at 150 dpi |
| `explanations.pdf` | 10 | Read the Q39 entry as text after the solve |
| `answer-key.pdf` | 2 | Read the Q39 row as text after the solve |
| All seven documents | 1 to 66 | Compared every page hash with my round 1 rows; all 66 are equal, so no page needed a new inspection |

Also read in full: `exams/exam-3/items/q39.yaml`, blueprint slot 39 in `blueprints/exam-3.yaml`, the 4.3.D entry in `specs/framework/unit-4.yaml`, skill 2.D in `specs/framework/skills.yaml`, the exam-3 namespace in `registry/scenarios.yaml`, `exams/exam-3/README.md`, `build/dupes.md` and `build/leaks.md`. I read the `scenario`, fingerprint, LO, key, difficulty, time and misconception fields of all 60 records by script for the recounts.

Not covered: a second line-by-line read of the 59 unchanged records, the five shared stimuli and the FRQ (unchanged hashes; round 1 read carries over); a second visual inspection of the 65 pages other than Section I page 14 (unchanged page hashes); `make setup`, `make check` and `apcy guard`; the other four exams and the batch comparison. I opened no course description, discovery file, reference screenshot, clone or audit.

## Ledger entry

One round appended to `reviews/exam-3/ledger.yaml`:

```yaml
- stage: fable
  reviewer_model: claude-fable-5-2
  date: '2026-12-20'
  exam_hash: 2ce681aba86bdfab164a1e7c9a59a7e3068afd85952c0c75efe3e40a7827b169
  scores: {'1': 100, '2': 100, '3': 100, '4': 100, '5': 100, '6': 100, '7': 100, '8': 100, '9': 100, overall: 100}
  covered_items:
  - {id: exam-3-q39, hash: 260c1a90dab9bcf3287cc3cef631323e6b8a850f0ed38d56b9fb5e35064ec073, full_solve: true}
  findings:
  - {id: fable-r1-01, status: fixed, item: exam-3-q39, criterion: '9', summary: The scenario label now names audio-nas, the file server the item contains (rule 6.7)}
  report: reviews/exam-3/fable-r2.md
  pages: the 66 rows of build/exam-3/pdf/pages.json
```

Hashes for this round are in `reviews/exam-3/hashes-fable-r2.json`, a copy of `build/exam-3/hashes.json`. With this round in the ledger:

- `uv run apcy council check` prints `ok (5 ledgers)`.
- `uv run apcy council status exam-3` reports `cleared: true` at this `exam_hash`. Astra (8 rounds), Opus (4 rounds) and Fable (2 rounds) are each satisfied, with no missing item, no unresolved finding and no score unset or below 100.
- `uv run apcy council next exam-3` reports no stage left and `cleared: true`.
