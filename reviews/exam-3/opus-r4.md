# Exam 3 · Opus council review · round 4

## 1. Header

| Field | Value |
|---|---|
| Exam | exam-3 |
| Stage | opus |
| Round | 4 |
| Reviewer model | claude-opus-5-5 |
| Date | 2026-12-20 |
| Commit reviewed | `65cbac974fe2b3a61ff6b88a377f6f9fbb8e7104` (branch `review/opus-r4-3`, from `integrate/r5`) |
| exam_hash | `2ce681aba86bdfab164a1e7c9a59a7e3068afd85952c0c75efe3e40a7827b169`. Confirmed three ways: the bundle's `solve-table.yaml`, `build/exam-3/hashes.json` after compiling and rendering, and `python tests/test_exam_readme.py exam-3`. |
| frq_hash | `58e39514a8a6c7afedaaa1296134c577770ca3351fc06f8db7c5bf84b57d3f61` (unchanged since Opus round 1) |
| manifest_hash | `9e2d04a35fd4afef8c36a3ffcca1802d85c269ad5e508c995f4f812507b8e3ed` (unchanged) |
| Scope | `changed` (ruling R16): item exam-3-q39. Criteria 1–9 and Overall, with 5, 7 and 9 rescored over the whole exam. Criterion 8 is scoped to changed pages: `council next` lists none changed and none removed. `council next` lists no unresolved Opus finding. |

Astra approved this `exam_hash` in its round 8, the last ledger round before this one, so the stage order holds (P5).

Since my round 3 (`3f09cf7`), `git diff` over `exams/exam-3`, `registry/` and `specs/` shows two changes:

- In `exams/exam-3/items/q39.yaml`, `scenario:` changed from `whiteplume-frame-nas-local-acl` to `whiteplume-audio-nas-local-acl`.
- The exam hash in `exams/exam-3/README.md` was updated to match.

Nothing else changed. `reviews/exam-3/hashes-opus-r3.json` and the current `build/exam-3/hashes.json` differ in only two keys: `exam_hash`, and the hash of `items[38]`, which is exam-3-q39. The FRQ hash is unchanged, so my round-1 FRQ solve carries over (P34). The other 59 items keep their earlier full solves at unchanged hashes.

Order of work:

1. Fetched `integrate/r5`, checked out the commit and ran `make setup`.
2. Rendered exam 3 in the Debian TeX container. Render check: 0 failures.
3. Ran `council next` and `council bundle exam-3 --stage opus`.
4. Solved Q39 from the bundle `section-i.pdf`, p. 14, and saved `solve-table.yaml`.
5. Only then opened the item record, the diff, the registry, my `opus-r3.md` and the ledger.

## 2. Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 39 | `exam-3-q39` | `260c1a90dab9` | D | D | yes | agree | - |

I saved this reasoning before opening the key:

- mix-02 (10.53.40.13) and audio-nas share the switch, and their traffic never crosses the boundary firewall. A rule on the boundary firewall (A) therefore never sees it.
- mix-desk is not on the path from mix-02 to audio-nas, so a rule in mix-desk's ACL (B) never processes this traffic.
- Rule 1 allows only port 443 and rule 2 denies only port 23. Inbound 445 currently falls through to the implicit allow.
- C denies every source, so it also blocks mix-desk, which must keep its access.
- D adds a deny on audio-nas, the host that receives the traffic, and the deny matches only 10.53.40.13 → 10.53.40.20 on inbound 445. mix-desk keeps the implicit allow.

D is the only defensible option. The stem says each proposed rule matches traffic that no existing rule matches, so rule order cannot change the result. The `firewall.local-acl` hook passes under `apcy verify`, and my recomputation above agrees with it.

FRQ: not in scope. Its hash `58e39514a8a6…` is unchanged, so the round-1 score of 14/14 carries over. That score was the same before and after reading the guidelines.

## 3. Scores

| Criterion | Score | Findings that lowered it | Basis |
|---|---|---|---|
| 1 Correctness | 100 | – | My re-solve agrees with key D, and D is the only defensible option. The only change is the unprinted `scenario` label, and it touches no stem, option, `option_evidence` line or explanation. `apcy verify exams/exam-3`: ok, 15 script-verified and 45 conceptual. Q39 is one of the 15 script-verified items (`kind: computed`, hook `firewall.local-acl`). The other 59 items and the FRQ keep their full solves at unchanged hashes. |
| 2 Alignment | 100 | – | Unchanged. Q39 traces to 4.3.D with EKs 4.3.D.1 and 4.3.D.2: a local firewall protects one host even on a compromised segment, through its local ACL. The skill is 2.D. `hard` is honest, since the student must reject a perimeter rule, a rule on the wrong host and an overbroad source. `blueprint conform --complete` passes. |
| 3 Distractors | 100 | – | The options are unchanged. A, B and C each carry one distinct misconception: `perimeter-rule-for-internal-traffic`, `rule-on-wrong-host` and `overbroad-source`. B and D differ only in the device named, and C and D only in the source, so each distractor is decidably wrong on one factor. The options are parallel in grammar and length. The key is at `planned_key` (`keys check --complete` passes). |
| 4 Novelty | 100 | – | `apcy dupes`: 385 items and 70 FRQ parts; 0 failing, 0 waived, 0 reported, 0 leak candidates. I read `build/dupes.md` and `build/leaks.md` (Candidates: 0). The fingerprint is unchanged and still describes the item. The new scenario label is unique among the 60 exam-3 records. |
| 5 Whole-exam construction | 100 | – | validate, `blueprint conform --complete`, `keys check --complete`, `blueprint check`, both compile forms and the README test pass. A label change alters no count, time or reading load. The README's figures (60 questions, 16 in 5 shared sets, 6,119 words, 4,016 s) are confirmed by `test_exam_readme.py` (7 passed). Its exam hash `2ce681ab…` matches the build. There are 60 item files. |
| 6 FRQ | 100 | – | The FRQ is unchanged (same `frq_hash`). `apcy frq check exams/exam-3/frq.yaml` passes (5 script-verified, 9 judgment-only), and so does `apcy frq gate`. |
| 7 Diversity | 100 | – | Over the whole exam, the only change since my round-3 read is this label, as the diff and the item-hash comparison show. The exam has three Whiteplume scenario labels: `whiteplume-reply-burst`, `whiteplume-audio-nas-local-acl` and `whiteplume-remote-access`. They are distinct, and Q39 is still the only local-ACL placement decision. No scenario label repeats except the planned shared-set labels. |
| 8 Presentation | 100 | – | All 66 page hashes in this build's `pages.json` equal the 66 `pages` rows of my round-3 ledger entry, which carry exam hash `1d729fa5…`. No page changed and none was removed. `pdftotext` of all seven documents finds neither the old label nor the new one, so the label does not print. The bundle `section-i.pdf` is byte-identical to `build/exam-3/pdf/section-i.pdf`. I also viewed `section-i.pdf` p. 14 (Q39 and Q40) at 150 dpi: no clipping, and the tables and options are intact. |
| 9 Other | 100 | – | The README commands run, and so do `registry check`, `lint safety` and `lint style` (style warnings appear only on fixtures). `apcy guard` fails only on 14 git-ignored PDFs under `build/`, and it passes with `build/` moved aside. `make setup` ran. `make check` was not run (ruling 4a). The commit under review, `65cbac9`, and the Q39 commit, `b37def2`, have no published statuses. verified-content and verified-guard were published as success on `c72f2f2`, an ancestor of `65cbac9`. From `c72f2f2` to `65cbac9`, the only changes to files that are not reviews are the Q39 `scenario` line and the exam-3 README hash line. The new label matches the registry: Whiteplume Acoustics is an exam-3 organization, `audio-nas` is an exam-3 hostname, and the `10.53.40.0/24` segment lies inside the exam-3 block `10.53.0.0/16`. It also matches the item. The first caption names Whiteplume Acoustics. The path heading "Path to audio-nas", the file-server row, the ACL caption "Local ACL on audio-nas", the stem, options C and D, the option evidence for B and D, and the explanation all name audio-nas. `frame-nas` now appears only in Q46 and stimulus `exam-3-s01`, at Celgrove Studio. |
| **Overall** | **100** | – | Lowest of criteria 1–9. |

## 4. Findings

### Restated earlier findings (P30)

`council next` lists no open or disputed Opus finding. Fable recorded fable-r1-01, which concerned this label. I leave it for Fable to close and give it no status here.

### New findings

None.

### Observations considered and not recorded

- The registry has no per-scenario entries. `registry/scenarios.yaml` holds namespace pools. I therefore checked the label's parts against those pools, as recorded under criterion 9. No registry-level scenario id exists that could disagree with the label.

## 5. Coverage

### Pages

| Document | Pages | How |
|---|---|---|
| section-i.pdf | 14 | Rasterized with `pdftoppm -r 150` and viewed. Q39 was solved from it before the key was opened. Text of pp. 13–14 read with `pdftotext -layout`. |
| All seven documents (66 pages) | all | Not re-inspected. Each page's SHA-256 in `build/exam-3/pdf/pages.json` equals the matching row of my round-3 ledger entry, where pages had last been checked. Text of every document was grepped for the scenario label (0 hits). |

### Records and files read

- After the solve: `exams/exam-3/items/q39.yaml`; the diff of `exams/exam-3`, `registry/` and `specs/` from `3f09cf7` to `65cbac9`; the exam-3 namespace in `registry/scenarios.yaml`; the `scenario:` field of all 60 exam-3 item records; the `frame-nas` mentions in Q46 and `exam-3-s01`.
- Also read: `reviews/exam-3/opus-r3.md` and `hashes-opus-r3.json`, the ledger, `docs/drafting/review-brief.md` and the exam-3 README.
- A repository-wide `grep` for the label also printed matching lines from two other reports: two lines of `reviews/exam-3/fable-r1.md`, a later stage, and one line of `astra-r8.md`. The solve was already saved when this happened. I did not open those reports, and I took no score or solve from them.
- I did not open the CED, scratchpad discovery files, `bluebook-refs/`, `clones/` or `audits/`.

### Commands run at this commit

| Command | Result |
|---|---|
| `sh render-container.sh . 3` (compile and render in the container) | render check: 0 failures |
| `apcy council next exam-3` | stage opus; changed scope q39; criterion 8 pages `[]`, removed `[]`; no unresolved findings |
| `apcy council bundle exam-3 --stage opus` | ok |
| `apcy validate exams/exam-3` | ok |
| `apcy verify exams/exam-3` | ok: 15 script-verified, 45 conceptual (q39 script-verified) |
| `apcy blueprint conform --complete exams/exam-3` | ok (notice: reading-load mean not checked) |
| `apcy keys check --complete exams/exam-3` | ok |
| `apcy compile exams/exam-3` and `--check` | ok; `hashes.json` unchanged by the host compile |
| `python tests/test_exam_readme.py exam-3`; `pytest -q tests/test_exam_readme.py` | hashes match; 7 passed |
| `apcy dupes` | 0 failing, 0 waived, 0 reported, 0 leak candidates |
| `apcy blueprint check` | ok (5 blueprints) |
| `apcy frq check exams/exam-3/frq.yaml`; `apcy frq gate` | pass |
| `apcy registry check`, `apcy lint safety`, `apcy lint style` | pass (style warnings only on fixtures) |
| `apcy guard` | Fails only on 14 git-ignored `build/` PDFs. With `build/` moved aside: passed. |
| `make setup` | ok |
| `make check` | Not run (ruling 4a). Statuses: none on `65cbac9` or `b37def2`; verified-content and verified-guard success on ancestor `c72f2f2`. |

### Not covered

- I did not run `make check` myself (ruling 4a), and no verified status is published on `65cbac9`.
- I did not re-solve the 59 unchanged items or the FRQ. Their earlier full solves carry over at unchanged hashes (P34).
- I did not re-view the 65 pages other than `section-i.pdf` p. 14. Their hashes are unchanged since round 3.

## 6. Ledger entry

Appended to `reviews/exam-3/ledger.yaml`:

```yaml
- stage: opus
  reviewer_model: claude-opus-5-5
  date: '2026-12-20'
  exam_hash: 2ce681aba86bdfab164a1e7c9a59a7e3068afd85952c0c75efe3e40a7827b169
  scores: {'1': 100, '2': 100, '3': 100, '4': 100, '5': 100, '6': 100, '7': 100, '8': 100, '9': 100, overall: 100}
  covered_items: [exam-3-q39 at 260c1a90dab9…, full_solve true]
  findings: []
  report: reviews/exam-3/opus-r4.md
  pages: [66 rows from build/exam-3/pdf/pages.json]
```

The hashes file is `reviews/exam-3/hashes-opus-r4.json`, copied from `build/exam-3/hashes.json`.
