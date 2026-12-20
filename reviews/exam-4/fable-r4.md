# Practice Exam 4: Fable review, round 4

## Header

| Field | Value |
|---|---|
| Exam | `exam-4` |
| Stage | `fable` |
| Round | 4 |
| Reviewer model | `claude-fable-5-2` |
| Date | 2026-12-20 |
| Commit reviewed | `be0513e2c7a5589cdcd2002a9405931f7b22d1b7` (`fix/319-exam4`, issue #319). The content commits are `5c00b613` and `df8a33b5`. The other three add only Astra and Opus reports, hashes and ledger rounds. |
| `exam_hash` | `e202cfedb185ae1a90be83d6092b34eb0087c0e4f82de4b2a49902baca559e28` |
| `frq_hash` | `e291c654043f578ad28cae33e1e8f30ed6518f0e692d532f143e985e55e57fba` (was `7fc91b8c…be8a` in round 3) |
| `manifest_hash` | `a06c82c3c39ca3f2e12aa79adbf77b68b3a4c57ce327db11c76c01c7779782b6` (unchanged since round 1) |
| Scope | `changed` (ruling R16): item `frq`, criteria 1 to 9 and Overall, and criterion 8 on `section-ii.pdf` pages 5, 17, 18 and 19 and `scoring-guidelines.pdf` pages 6, 7 and 8 |

`uv run apcy council next exam-4` named stage `fable`, scope `changed`, the single item `frq`, all ten score keys, `criterion_8.scope: changed` with the seven pages above, no removed page and no unresolved finding. `council status exam-4` shows Astra (round 9) and Opus (round 5) satisfied at this `exam_hash`, so the stage order of P5 holds.

**Result: not cleared at this stage.** One open finding under criterion 6, fable-r4-01, on how E(ii) scores a port-only edit. Every other criterion is at 100. Overall is 97.

Order of work (P7 to P11):

1. Checked out `be0513e` on `review/e4-fable-r4`, ran `make setup`, compiled and rendered in the Debian TeX container (0 render failures), then ran `council status`, `council next` and `council bundle exam-4 --stage fable` on the host.
2. Read `section-ii.pdf` pages 1 to 19 from the bundle booklet as text, and pages 5, 17, 18 and 19 as 150 dpi images. Wrote my own response to all 14 subparts, because a changed FRQ needs a full re-solve (P31).
3. Saved the responses in `build/review-bundle/exam-4/fable/solve-table.yaml` (sha256 `1519a1aa7e62a68f54cac9192fcf4db18c10c8eb231da90ad4892f52a7ffa8cf`). The file was not changed afterwards.
4. Only then opened `sealed/`, `exams/exam-4/frq.yaml` and its diff, the blueprint and matrix diffs, the ledger, my round-3 report and the gate output. I read the Astra round-8 and round-9 and Opus round-5 reports last, after my own view of Part E was formed (see Process disclosures).

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| II | `frq` | `e291c654043f` | 14/14 | 14/14 | yes | `flawed` | fable-r4-01 |

The 60 Section I item hashes equal `reviews/exam-4/hashes-fable-r3.json`, so those items keep their earlier Fable full solves (P34).

| Part | Points | Before | After | My response and the decisive evidence | Verdict |
|---|---:|---:|---:|---|---|
| A(i) | 1 | 1/1 | 1/1 | Evil twin. Radio 02:b3:5e:72:1d:44 uses the name Cairnpath-Field in S1 row 4 (and 7). S2 row 1 registers only 02:54:c1:00:0a:01 for it. | agree |
| A(ii) | 1 | 1/1 | 1/1 | Two identifiers carry the camp name in one snapshot at 13:02:10 (rows 3 and 4) and 19:02:10 (rows 6 and 7). One radio changing channel keeps its identifier (rows 1 and 3). | agree |
| A(iii) | 1 | 1/1 | 1/1 | Scan at setup, at intervals through the stay and before packing. Each time compare name and identifier pairs with S2 row 1. | agree |
| B(i) | 1 | 1/1 | 1/1 | Dictionary guessing. Row 4: every candidate from a word list. Row 5: digests computed during the run, no precomputed table. | agree |
| B(ii) | 1 | 1/1 | 1/1 | Guesses were compared with the copied file on outside equipment, so none reached cairn-kit's sign-in. | agree |
| B(iii) | 1 | 1/1 | 1/1 | (a) for the unsalted digests in row 2. (b) because a 6-character minimum admitted the 6 to 8 letter words in row 6. | agree |
| B(iv) | 1 | 1/1 | 1/1 | Hash the typed password and compare digests. The copy held digests only, so only the three list words matched. | agree |
| C(i) | 1 | 1/1 | 1/1 | kfoss and ealto through the group class, phan, lreed and camptech through others. All five exceed S3 row 11. | agree |
| C(ii) | 1 | 1/1 | 1/1 | `chmod 600 survey.key` | agree |
| D(i) | 1 | 1/1 | 1/1 | survey.key is the private key matching the public key HQ encrypts with, so any other reader could decrypt the assignments. | agree |
| D(ii) | 1 | 1/1 | 1/1 | sarlen only, survey.key, read and write. Sol opens assignments and replaces the key. Kenji checks bearings and needs no key. | agree |
| E(i) | 1 | 1/1 | 1/1 | S5 row 6. Rule 130 (S6 row 3) is its first match. Port field: 4443 where S6 row 7 requires 443. | agree |
| E(ii) | 1 | 1/1 | 1/1 | Alter rule 130 only: it keeps Allow, 10.54.20.15, 203.0.113.146, Outbound and TCP, and its port changes from 4443 to 443. Rules 110, 120 and 190 stay as printed. | flawed · fable-r4-01 |
| E(iii) | 1 | 1/1 | 1/1 | Yes: rule 120, and S5 rows 3 and 10, show time requests to 10.54.0.1 passing. Do not change the rules: S6 row 6 authorizes 10.54.0.1 only, so the block of 10.54.0.2 is intended. | agree |
| **Total** | 14 | 14/14 | 14/14 | | |

My E(ii) response states the kept fields, so it earns under either reading of the rules. The finding concerns a shorter response.

Recomputation (P12). First match for each S5 row under the printed table: rows 1 and 8 by rule 110, rows 3 and 10 by rule 120, row 6 by rule 130, and rows 2, 4, 5, 7 and 9 by rule 190. Every ALLOW and BLOCK tag agrees, and row 6 is the only allowed connection outside the three services. Both `frq.firewall-verdict` hooks (allow for E(i), deny for E(iii)) match my replay, and `frq.chmod-result` matches 644 to 600. I applied all seven printed E(ii) examples to the table by hand. The three earn examples each leave exactly the three services ahead of the deny. The four no-earn examples leave 4443 open, open all ports, put the upload allow behind rule 190, and lose DNS. E(ii) is rightly judgment-only, because a valid answer takes several forms.

## Scores

| Criterion | Score | Findings that lowered it |
|---|---|---|
| 1 Item correctness | 100 | - |
| 2 Framework alignment and calibration | 100 | - |
| 3 Distractor quality and answer spotting | 100 | - |
| 4 Novelty and leakage | 100 | - |
| 5 Whole-exam construction | 100 | - |
| 6 FRQ and scoring guidelines | 97 | fable-r4-01 (−3) |
| 7 Diversity inside the exam | 100 | - |
| 8 Presentation | 100 | - |
| 9 Other findings | 100 | - |
| Overall | 97 | lowest of 1 to 9 |

What each score rests on:

- **C1.** The sources agree with themselves and each other.
  - The S5 paragraph matches the log: three upload attempts at 08:02:12, 08:03:12 and 08:05:12, the fallback attempt one second later, and the technician's lookup and clock checks at 08:20 to 08:21.
  - "No survey arrived that day" does not contradict the ALLOW in row 6. Passing the firewall on port 4443 does not mean the server accepts uploads there.
  - The Sep 14 survey (bearings.csv, 18:05) precedes the Sep 15 upload, and the rule table was loaded on Sep 14.
  - Every fact in the three Part E model responses is true of the printed text, and every cited row holds its evidence.
  - `apcy validate`, `apcy verify exams/exam-4` (11 script-verified, 49 conceptual) and `apcy frq check` (3 script-verified, 11 judgment-only) pass.
- **C2.** Part E stays on LO 4.3.D in `specs/framework/unit-4.yaml`.
  - E(i) and E(iii) use first match (4.3.D.2), the blocking of unneeded services (4.3.D.3) and filtering by address, port and protocol (4.3.D.4).
  - E(i) and E(iii) assess what the table actually permits (skill 2.C). E(ii) puts a mitigation in place and records it (2.D).
  - The table has an explicit final deny, so nothing rests on the open point about a default action.
  - S6 names each service with its port, so no outside port knowledge is needed.
  - The framework, skills, scope, format and calibration files are unchanged since the certified commit `13f1685`.
- **C3.** No option changed. All 60 item hashes equal my round-3 inventory, so the round-1 to round-3 work stands.
- **C4.** `apcy dupes` reports 0 failing, 0 waived and 0 reported pairs and 0 leak candidates over 385 items and 70 FRQ parts. I read both reports.
  - I searched Section I for firewall, port, time-server and address text. Q15, Q19 and Q38 touch firewalls but give no S5 row, no port correction and no clock judgment. Part E gives away nothing they ask.
  - Inside Part E, E(i) says an unauthorized allow exists but not which row, rule or field. E(ii) and E(iii) name no answer of another subpart.
  - The three fingerprints describe the parts as drafted. The device and attack pair differs from `avoid.frq`.
- **C5.** `tests/test_exam_readme.py exam-4` exits 0 and the README hashes equal the build.
  - `blueprint check`, `blueprint conform --complete` and `keys check --complete` pass for Exam 4 and for the five exams together.
  - Part E keeps 3 points, the 3/4/2/2/3 split, 14 criteria, its verbs, skills and source references.
  - The E(iii) concept changed to `unlisted-time-server-rejection` in `blueprints/exam-4.yaml` and `blueprints/frq-matrix.yaml` together, with both freeze hashes updated. `tests/test_blueprint_freeze.py` passes.
  - The Section II reading load is inside the 1,600 to 2,400 word band that `tests/test_exam_4_evidence.py` checks.
- **C6.** 97, for fable-r4-01. Everything else holds:
  - every behaviour E(i) and E(iii) score is asked for in the printed prompt, including the support for the prediction;
  - the model responses earn, and all printed examples fall on their stated side;
  - the notes keep the three criteria independent, and E(iii) is scored on the printed table whatever E(ii) did;
  - parts A to D are unchanged since round 3, and my fresh responses earn all 11 of their points.
- **C7.** The three subparts ask three different decisions: find an over-permission, rebuild the table to an exact service set, and judge that a block is intended. No Section I item is on 4.3.D, and none repeats one of these decisions. Key letters are unchanged.
- **C8.** All seven changed pages seen at 150 dpi.
  - `section-ii.pdf` page 5 holds all ten S5 events with their wrap arrows, both S6 tables and the closing policy paragraph, with no clipping.
  - Pages 17, 18 and 19 each show the right subpart, verb, point value and a full ruled response area.
  - `scoring-guidelines.pdf` page 6 holds D(ii) and E(i), page 7 holds E(ii) with its seven examples, and page 8 holds E(iii). Labels, evidence lines and scorer notes stay with their criteria.
  - The other 62 page hashes equal my round-3 inventory. The seven LaTeX logs hold no overfull or underfull box.
- **C9.** Gate results are under Coverage. The score is conditional on the orchestrator's full gate, because no `verified-content` or `verified-guard` status is published yet on this commit or on `df8a33b5`.

## Findings

I have no open or disputed finding from earlier rounds. fable-r1-01 and fable-r1-02 were closed as `fixed` in round 2, and round 3 added none. `reviews/exam-4/disputes.md` does not exist.

### fable-r4-01 · criterion 6 · minor · −3 · open

**Location.** `exams/exam-4/frq.yaml`, Part E(ii): earn rule `e-ii-upload-rule`, no-earn rule `e-ii-order` and `notes`. Printed on `scoring-guidelines.pdf` page 7. Prompt on `section-ii.pdf` page 18.

**Rule.** 4.11: the earn and no-earn rules and examples separate borderline responses.

**Finding.** The guidelines do not settle the likeliest short answer, "Change the port in rule 130 from 4443 to 443." Two printed rules point opposite ways:

- `e-ii-upload-rule` says "Accept an in-place port correction to rule 130." That response is exactly an in-place port correction, and the table it produces allows exactly the three services.
- `e-ii-order` gives no credit to a response that "omits the rule number or fields of an added or altered rule." The response names one field and does not state which printed fields the rule keeps, as the prompt asks.

Nothing else decides between them:

- The note "Rules the response does not mention stand as printed" covers rules, not fields.
- The note "Score the traffic the whole table allows" favours credit. The prompt's last sentence favours none.
- No printed example shows the bare form. The model response and the first earn example both state every field.
- The earlier version of this part carried an earn example and a note for a port-only edit by reference. Both were removed in the rework and nothing replaced them.

**Why it matters.** A student who scores their own paper cannot tell whether this answer earns the point, and two scorers can disagree on it. Opus round 5 read the same response as earning 0 and took no deduction. I read the acceptance clause as covering it. That two council readers split is the evidence that the rules do not separate it.

**What I opened.** `frq.yaml` Part E(ii) in full and its diff from `563bfe27`, `scoring-guidelines.pdf` page 7 at 150 dpi, and `section-ii.pdf` page 18.

**Candidate fix (either direction closes it).**

- To credit the bare edit: add a note that an edit to one field of rule 130 keeps its other printed fields.
- To deny it: add the bare form as a no-earn example, and limit the acceptance clause to a correction that states the kept fields.

## Observations (no deduction)

1. **E(ii), a shadowing deny.** A response could add a deny for TCP 4443 numbered below 130 and a 443 allow below 190, leaving rule 130 in the table. The traffic allowed is then exactly the three services. `e-ii-open` reads "Leaves the port 4443 permission in rule 130", which taken literally gives 0. The note "Score the traffic the whole table allows, not which rule numbers survive" settles it in favour of credit, so I take no deduction. The no-earn rule would be clearer as "leaves port 4443 permitted".
2. **E(iii), "not needed" reasoning.** A response may predict correctly with support and then say the rules should stay because the clock already works through 10.54.0.1, without saying that S6 lists only that server. `e-iii-unsupported` gives it 0, and the rule is decidable. A no-earn example for this near miss would help a scorer.
3. **Page proof.** `exams/exam-4/page-proof.md` has a "Later change" note for #53 and none for #319, which took the scoring guidelines from 7 to 8 pages. The README points to the council reports for later page checks, and this report records the change, so nothing in the proof is false. The drafter lists it as a follow-up.
4. **Cross-exam.** Exam 2 B(ii) also asks for an exact edit to one field of one rule. There the field is an over-broad source range, and here it is a wrong service port with the whole permitted set scored. The E(ii) fingerprint did not change in #319, so the pairing is as it was when the batch was reviewed.

## Coverage

| Material | Coverage |
|---|---|
| `section-ii.pdf` | pages 1 to 19 read as text, all 14 subparts solved. Pages 5, 17, 18 and 19 inspected at 150 dpi |
| `scoring-guidelines.pdf` | pages 1 to 8 read as text after the solve. Pages 6, 7 and 8 inspected at 150 dpi |
| `section-i.pdf` | pages 1 to 22 searched as text for overlap with Part E. Not re-solved: all 60 hashes equal round 3 |
| Other pages | not inspected again. Their 62 hashes equal the inventory of my round 3 |
| Records | `exams/exam-4/frq.yaml` Part E in full and the whole-file diff from `563bfe27`. The diffs of `blueprints/exam-4.yaml`, `blueprints/frq-matrix.yaml`, `tests/test_blueprint_freeze.py` and `exams/exam-4/README.md`. `exams/exam-4/page-proof.md` |
| Other exams | every FRQ part and MCQ on LO 4.3.D in Exams 1, 2, 3 and 5, by prompt, model response and fingerprint |
| Clean references | `specs/framework/unit-4.yaml` (LO 4.3.D), `skills.yaml` (2.C, 2.D), `specs/calibration.yaml` (`avoid.frq`). Unchanged since `13f1685`, the commit the wall log certifies |

Criterion 8 covers 7 of 7 changed pages. The seven PDFs in the bundle are byte-identical to `build/exam-4/pdf/`. `build/exam-4/hashes.json` is byte-identical to `reviews/exam-4/hashes-opus-r5.json` and is copied to `reviews/exam-4/hashes-fable-r4.json`. The 69 page hashes in the ledger round are the rows of `build/exam-4/pdf/pages.json` from this build.

Commands run at `be0513e` and their results:

| Command | Result |
|---|---|
| `make setup` | ok |
| Compile and render in the PDF container | 0 render failures |
| `uv run apcy council next exam-4` | stage `fable`, scope `changed`, item `frq`, 7 pages, no unresolved finding |
| `uv run apcy validate` on Exam 4 and on exams 1 to 5 | ok |
| `uv run apcy verify exams/exam-4` | ok: 11 script-verified, 49 conceptual |
| `uv run apcy dupes` | 0 failing, 0 waived, 0 reported, 0 leak candidates |
| `uv run apcy blueprint conform --complete` and `keys check --complete`, Exam 4 and all five | ok |
| `uv run apcy blueprint check` | ok, 5 blueprints |
| `uv run apcy compile exams/exam-4 --check` | ok |
| `uv run python tests/test_exam_readme.py exam-4` | exit 0, every README count and hash matches |
| `uv run apcy frq check exams/exam-4/frq.yaml`, `frq gate` | pass |
| `uv run apcy registry check`, `lint safety`, `lint style` | passed. 3 style warnings, all in fixture fx-verify |
| `uv run pytest -q tests/test_exam_4_evidence.py tests/test_blueprint_freeze.py tests/test_exam_readme.py` | 39 passed |
| `uv run apcy guard` | passes with my untracked `build/` moved aside. In place it fails only on the rendered PDFs under `build/` |

Not run or not verified, and why:

- `make check`: not run, under step 4a. A read of the commit statuses for `be0513e`, `bdc6fc2` and `df8a33b` returned none, so `verified-content` and `verified-guard` were pending at review time. The drafter's hand-in reports `make -k check` at exit 0 with 5,006 passed and 29 skipped on `df8a33b`. The orchestrator confirms the statuses before merge, and criterion 9 at 100 depends on that.
- The exam README's ENV-PDF qualification script: not run. The container compile and render stood in for it.
- No mutation or permutation sweeps, under step 4a.
- The tracker decision-log entry for the E(iii) fingerprint change (issue #1): not read. I made no GitHub call beyond the status read above, and I rely on the orchestrator's statement that the decision is logged.
- No batch score is assigned here.

Process disclosures:

- I read `reviews/exam-4/astra-r8.md`, `astra-r9.md` and `opus-r5.md` after my solve was saved and after I had noted the port-only question myself. Opus lists the same response as an observation with no deduction. I disagree with that outcome for the reason in the finding. No solve changed.
- My first run of the gate loop failed on a shell quoting error and printed usage text. I reran it, and the results above are from the rerun.

Nothing in scope was left uncovered.

## Ledger entry

One round appended to `reviews/exam-4/ledger.yaml`:

```yaml
- stage: fable
  reviewer_model: claude-fable-5-2
  date: '2026-12-20'
  exam_hash: e202cfedb185ae1a90be83d6092b34eb0087c0e4f82de4b2a49902baca559e28
  scores: {'1': 100, '2': 100, '3': 100, '4': 100, '5': 100, '6': 97, '7': 100, '8': 100, '9': 100, overall: 97}
  covered_items:
  - {id: frq, hash: e291c654043f578ad28cae33e1e8f30ed6518f0e692d532f143e985e55e57fba, full_solve: true}
  findings:
  - {id: fable-r4-01, status: open, item: frq, criterion: "6", summary: E(ii) rules point both ways on a port-only edit to rule 130 that does not state the kept fields.}
  report: reviews/exam-4/fable-r4.md
  pages: the 69 rows of build/exam-4/pdf/pages.json
```
