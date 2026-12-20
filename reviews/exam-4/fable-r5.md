# Practice Exam 4: Fable review, round 5

## Header

| Field | Value |
|---|---|
| Exam | `exam-4` |
| Stage | `fable` |
| Round | 5 |
| Reviewer model | `claude-fable-5-2` |
| Date | 2026-12-20 |
| Commit reviewed | `8813a6805850ca42536c0c826e488d4b7c9543c4` (`fix/319-exam4`, issue #319). The content commit since my round 4 is `9666f277`. The other two add only the Astra round 10 and Opus round 6 reports, hashes and ledger rounds. |
| `exam_hash` | `1f57bd8fce6127d9e5de47a42ba27c1c85c1068b5984568c308a523efcbcec80` |
| `frq_hash` | `c857d3425464ae960a6c3e6c7d48fe99d086bc642c51f6f3a60b606e7d4dcc8c` (was `e291c654…57fba` in round 4) |
| `manifest_hash` | `a06c82c3c39ca3f2e12aa79adbf77b68b3a4c57ce327db11c76c01c7779782b6` (unchanged since round 1) |
| Scope | `changed` (ruling R16): item `frq`, criteria 1 to 9 and Overall, and criterion 8 on `scoring-guidelines.pdf` page 7 |

`uv run apcy council next exam-4` named stage `fable`, scope `changed`, the single item `frq`, all ten score keys, `criterion_8.scope: changed` with one page (`scoring-guidelines.pdf` page 7), no removed page and one unresolved finding, fable-r4-01. `council status exam-4` shows Astra (round 10) and Opus (round 6) satisfied at this `exam_hash`, so the stage order of P5 holds.

**Result: cleared at this stage.** fable-r4-01 is `fixed`. No new finding. All nine criteria and Overall are at 100. Criterion 9 rests on the orchestrator's gate statuses, which were not yet published (see Coverage).

Order of work (P7 to P11):

1. Checked out `8813a68` on `review/e4-fable-r5`, ran `make setup`, compiled and rendered in the Debian TeX container (0 render failures), then ran `council status`, `council next` and `council bundle exam-4 --stage fable` on the host.
2. Read `section-ii.pdf` pages 1 to 19 from the bundle booklet as text and wrote my own response to all 14 subparts, because a changed FRQ needs a full re-solve (P31).
3. Saved the responses in `build/review-bundle/exam-4/fable/solve-table.yaml` (sha256 `84e27c2990c1faf89393c44fc89df8a2c43d0ee3167b69e16fd931c4d8e829b9`). With them I saved my judgment of the fable-r4-01 response and nine probe responses for E(ii), each with the side I expected. The file was not changed afterwards.
4. Only then opened `sealed/`, my round 4 report, `exams/exam-4/frq.yaml` and its diff, the test diff, the ledger and the gate output. I skimmed the Astra round 10 and Opus round 6 reports last (see Process disclosures).

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| II | `frq` | `c857d3425464` | 14/14 | 14/14 | yes | `agree` | - |

The 60 Section I item hashes equal `reviews/exam-4/hashes-fable-r4.json`, so those items keep their earlier Fable full solves (P34).

| Part | Points | Before | After | My response and the decisive evidence | Verdict |
|---|---:|---:|---:|---|---|
| A(i) | 1 | 1/1 | 1/1 | Evil twin. Radio 02:b3:5e:72:1d:44 uses the name Cairnpath-Field in S1 row 4 (and 7). S2 row 1 registers only 02:54:c1:00:0a:01 for it. | agree |
| A(ii) | 1 | 1/1 | 1/1 | Two identifiers carry the camp name in one snapshot at 13:02:10 (rows 3 and 4) and 19:02:10 (rows 6 and 7). One radio changing channel keeps its identifier (rows 1 and 3). | agree |
| A(iii) | 1 | 1/1 | 1/1 | Scan at setup, at a short fixed interval through the stay and at pack-up. Each time compare name and identifier pairs with the S2 register. | agree |
| B(i) | 1 | 1/1 | 1/1 | Dictionary guessing. Row 4: every candidate from a word list. Row 5: digests computed during the run, no precomputed table. | agree |
| B(ii) | 1 | 1/1 | 1/1 | Guesses were compared with the copied file on outside equipment, so none reached cairn-kit's sign-in. | agree |
| B(iii) | 1 | 1/1 | 1/1 | (a) for the unsalted digests in row 2. (b) because the 6-character minimum admitted the 6 to 8 letter words in row 6. | agree |
| B(iv) | 1 | 1/1 | 1/1 | Hash the typed password and compare digests. The copy held digests only, so only the three list words matched and three accounts stayed unknown. | agree |
| C(i) | 1 | 1/1 | 1/1 | kfoss and ealto through the group class, phan, lreed and camptech through others. All five exceed S3 row 11. | agree |
| C(ii) | 1 | 1/1 | 1/1 | `chmod 600 survey.key` | agree |
| D(i) | 1 | 1/1 | 1/1 | survey.key is the private key matching the public key HQ encrypts with, so any other reader could decrypt the assignments. | agree |
| D(ii) | 1 | 1/1 | 1/1 | sarlen only, survey.key, read and write. Sol opens assignments and replaces the key. Kenji checks bearings against the site list and needs no key. | agree |
| E(i) | 1 | 1/1 | 1/1 | S5 row 6. Rule 130 (S6 row 3) is its first match. Port field: 4443 where S6 row 7 requires 443. | agree |
| E(ii) | 1 | 1/1 | 1/1 | Alter rule 130: port 443 in place of 4443. It keeps its number, Allow, 10.54.20.15, 203.0.113.146, Outbound and TCP. Rules 110, 120 and 190 stay as printed. | agree |
| E(iii) | 1 | 1/1 | 1/1 | Yes: rule 120, and S5 rows 3 and 10, show time requests to 10.54.0.1 passing. Do not change the rules: S6 row 6 authorizes 10.54.0.1 only, so the block of 10.54.0.2 is intended. | agree |
| **Total** | 14 | 14/14 | 14/14 | | |

Recomputation (P12), from the printed booklet with my own replay, not the repository test:

- First match for each S5 row under the printed table: rows 1 and 8 by rule 110, rows 3 and 10 by rule 120, row 6 by rule 130, and rows 2, 4, 5, 7 and 9 by rule 190. Every ALLOW and BLOCK tag agrees, and row 6 is the only allowed connection outside the three services.
- I applied the model response and all eight printed E(ii) examples to the table.
  - The model response and the four earn examples each leave exactly UDP 53 and UDP 123 to 10.54.0.1 and TCP 443 to 203.0.113.146 ahead of the deny. The new bare example produces the same table as the model response.
  - The four no-earn examples leave 4443 open, open every port, put the upload allow behind rule 190, and lose DNS.
- `frq.firewall-verdict` (allow for E(i), deny for E(iii)) and `frq.chmod-result` (644 to 600) match my replay. E(ii) is rightly judgment-only, because a valid answer takes several forms.

## Scores

| Criterion | Score | Findings that lowered it |
|---|---|---|
| 1 Item correctness | 100 | - |
| 2 Framework alignment and calibration | 100 | - |
| 3 Distractor quality and answer spotting | 100 | - |
| 4 Novelty and leakage | 100 | - |
| 5 Whole-exam construction | 100 | - |
| 6 FRQ and scoring guidelines | 100 | - (fable-r4-01 fixed) |
| 7 Diversity inside the exam | 100 | - |
| 8 Presentation | 100 | - |
| 9 Other findings | 100 | - |
| Overall | 100 | lowest of 1 to 9 |

What each score rests on:

- **C1.** No source, prompt, model response or evidence row changed since round 4. The new earn example and note sentences are true of the printed table (see Recomputation). `apcy validate`, `apcy verify exams/exam-4` (11 script-verified, 49 conceptual) and `apcy frq check` (3 script-verified, 11 judgment-only) pass.
- **C2.** Part E keeps LO 4.3.D, skills 2.C, 2.D and 2.C and its verbs. Nothing the changed scoring needs lies outside what S6 prints. The clean index files are untouched by this change.
- **C3.** No option changed. All 60 item hashes equal my round 4 inventory.
- **C4.** `apcy dupes` reports 0 failing, 0 waived and 0 reported pairs and 0 leak candidates over 385 items and 70 FRQ parts. I read both reports. The booklets are byte-identical to round 4, so no student-facing text was added that could give away an answer. The fingerprints are unchanged.
- **C5.** `tests/test_exam_readme.py exam-4` exits 0 and the README hashes equal the build. `blueprint check`, `blueprint conform --complete` and `keys check --complete` pass for Exam 4 and for the five exams together. Part E keeps 3 points and the 3/4/2/2/3 split. The reading load and timing are unchanged, because no prompt or source changed.
- **C6.** 100. The four places that score a port-only edit now agree (see fable-r4-01 below).
  - Every behaviour E(ii) scores is asked for in the printed prompt: the rule number and the fields of an added rule, and the changed value of an altered one. The scoring asks for less than the prompt's last sentence, never more.
  - The model response earns, and all eight printed examples fall on their stated side.
  - All nine probes I fixed before opening the guidelines are decided by the printed rules, each on the side I expected (table below).
  - E(i) and E(iii) are untouched and stay independent of E(ii). Parts A to D are unchanged, and my fresh responses earn all 11 of their points.
- **C7.** Unchanged. The three subparts of Part E ask three different decisions, and no Section I item repeats one. Key letters are unchanged.
- **C8.** The one changed page, `scoring-guidelines.pdf` page 7, seen at 150 dpi.
  - It holds the E(ii) earn rule, both no-earn rules, the model response, four "Earns credit" and four "No credit" examples, the evidence line and the longer scorer note.
  - Every label stays with its text, nothing is clipped, and about a fifth of the page is free above the footer.
  - The other 68 page hashes equal my round 4 ledger rows. The seven LaTeX logs hold no overfull or underfull box.
- **C9.** Gate results are under Coverage. `exams/exam-4/page-proof.md` now carries a "Later change (#319)" note that records the growth of the scoring guidelines from 7 to 8 pages and points to the council reports. That is accurate: my round 4 report and this one record the page checks. The score is conditional on the orchestrator's full gate, because no `verified-content` or `verified-guard` status is published yet on `8813a68`, `a75d685` or `9666f27`.

E(ii) probes, fixed before the guidelines were opened:

| Response | Expected | Decided by | Result |
|---|---|---|---|
| "Change the port in rule 130 to 443." (no old value) | earn | `e-ii-upload-rule`, note on altered rules | earn |
| "Rule 130 should use port 443." | earn | same | earn |
| "Fix the port of the upload rule to 443." (no rule number) | no earn | `e-ii-order`: omits the number of a rule it alters | no earn |
| "Delete rule 130. Add rule 125: Allow, 10.54.20.15, 203.0.113.146, Outbound, 443, TCP." | earn | `e-ii-upload-rule`: replacement with the same limits | earn |
| "Delete rule 130 and add rule 125 allowing TCP 443 to 203.0.113.146." (source omitted) | no earn | `e-ii-order`: omits a field of an added rule | no earn |
| "Change the port in rule 130 from 4443 to 443 and its source to ALL." | no earn | `e-ii-open`: widens the source | no earn |
| "Change the port in rule 130 from 4443 to 443 and delete rule 190." | no earn | `e-ii-upload-rule`: the final deny is not kept | no earn |
| "Change rule 130 to port 443 and protocol UDP." | no earn | `e-ii-upload-rule`: TCP 443 is not admitted | no earn |
| "Add rule 140: Allow, …, 443, TCP." with rule 130 kept | no earn | `e-ii-open`, first no-earn example | no earn |

## Findings

### fable-r4-01 · criterion 6 · minor · was −3 · open → **fixed**

**Location.** `exams/exam-4/frq.yaml`, Part E(ii): `e-ii-order`, `earn_examples` and `notes`. Printed on `scoring-guidelines.pdf` page 7.

**What round 4 found.** `e-ii-upload-rule` accepted "an in-place port correction to rule 130", while `e-ii-order` gave no credit to a response that "omits the rule number or fields of an added or altered rule". The answer "Change the port in rule 130 from 4443 to 443." fell under both, and no note or example settled it.

**What changed.** The orchestrator ruled that the bare edit earns. Commit `9666f277` applies that ruling in three places and leaves the prompt and `e-ii-upload-rule` as they were:

- `e-ii-order` now reads "…omits the number of a rule it adds or alters, omits a field of an added rule, or alters a rule without giving the new value of each field it changes." The bare edit gives the number and the one new value, so this rule no longer reaches it.
- The note adds: "An altered rule keeps every printed field the response does not change, so a response that names the rule and gives the new value of each field it changes need not restate the others: changing the port in rule 130 from 4443 to 443 earns. An added rule must give every field."
- A fourth earn example prints the response itself: "Change the port in rule 130 from 4443 to 443."

**Why it is fixed.** The earn rule, the no-earn rule, the note and the example now point the same way, so a student and two scorers reach the same result. The stricter demand stays where it belongs: an added rule has no printed fields to fall back on, so it must give every field. Applied to the printed table, the bare edit produces exactly the three authorized services.

**What I opened.** `frq.yaml` Part E(ii) in full, its diff from `5c001e54`, `scoring-guidelines.pdf` page 7 as text and at 150 dpi, `section-ii.pdf` page 18 as text, and the diff of `tests/test_exam_4_evidence.py`. The replay test now applies the bare example to the table, and two new mutations (port to ALL, wrong old value) fail as intended. `tests/test_exam_4_evidence.py` passes.

**Earlier findings.** fable-r1-01 and fable-r1-02 were closed as `fixed` in round 2. Rounds 3 and 5 add none. `reviews/exam-4/disputes.md` does not exist.

## Observations (no deduction)

1. **E(ii), prompt and scoring.** The prompt's last sentence asks a student to "give its rule number and every field, or state which printed fields it keeps". The bare edit states the kept fields only by implication, and it earns. The scoring is therefore a little more lenient than the prompt. A student who follows the prompt loses nothing, and no point depends on something the prompt does not ask, so this is not a defect. It follows the orchestrator's ruling.
2. **E(ii), "names the rule".** The note says a response that "names the rule" need not restate its fields, while `e-ii-order` requires "the number" of an altered rule. A response that points to the rule as "S6 row 3" or "the upload rule" gets 0 under the explicit no-earn rule, which matches the prompt's "give its rule number". The note would be tighter as "gives the rule's number".
3. **E(ii), a value given by reference.** "Change the port in rule 130 to the port in S6 row 7" does not state 443. I read `e-ii-order` ("without giving the new value") and the E(i) note ("E(ii) alone scores the corrected value") as requiring the value itself. This form is uncommon, and a no-earn example would settle it.
4. **E(ii), a shadowing deny (carried from round 4).** A deny for TCP 4443 numbered below 130 plus a 443 allow leaves rule 130 in the table but allows exactly the three services. The note "Score the traffic the whole table allows" gives it credit, although `e-ii-open` read alone ("Leaves the port 4443 permission in rule 130") does not. The no-earn rule would be clearer as "leaves port 4443 permitted".
5. **E(iii), "not needed" reasoning (carried from round 4).** Unchanged. `e-iii-unsupported` decides it, and a no-earn example would help a scorer.

## Coverage

| Material | Coverage |
|---|---|
| `section-ii.pdf` | pages 1 to 19 read as text, all 14 subparts solved. Not viewed as images: all 19 page hashes equal my round 4 rows |
| `scoring-guidelines.pdf` | pages 1 to 8 read as text after the solve. Page 7 inspected at 150 dpi |
| `section-i.pdf`, `answer-sheet.pdf`, `answer-key.pdf`, `explanations.pdf`, `score-worksheet.pdf` | not read again. Their 42 page hashes and all 60 item hashes equal my round 4 inventory |
| Records | `exams/exam-4/frq.yaml` Part E(ii) in full and the whole diff from `5c001e54` (`frq.yaml`, `README.md`, `page-proof.md`, `tests/test_exam_4_evidence.py`). `exams/exam-4/README.md` and `page-proof.md` in full |
| Reports | my round 4 report in full. Astra round 10 and Opus round 6 skimmed after my own view was formed |

Criterion 8 covers 1 of 1 changed page. The seven PDFs in the bundle are byte-identical to `build/exam-4/pdf/`. `build/exam-4/hashes.json` is byte-identical to `reviews/exam-4/hashes-opus-r6.json` and is copied to `reviews/exam-4/hashes-fable-r5.json`. The 69 page hashes in the ledger round are the rows of `build/exam-4/pdf/pages.json` from this build, and they equal the Opus round 6 rows.

Commands run at `8813a68` and their results:

| Command | Result |
|---|---|
| `make setup` | ok |
| Compile and render in the PDF container | 0 render failures |
| `uv run apcy council next exam-4` | stage `fable`, scope `changed`, item `frq`, 1 page, unresolved fable-r4-01 |
| `uv run apcy validate` on Exam 4 and on exams 1 to 5 | ok |
| `uv run apcy verify exams/exam-4` | ok: 11 script-verified, 49 conceptual |
| `uv run apcy dupes` | 385 items, 70 FRQ parts: 0 failing, 0 waived, 0 reported, 0 leak candidates |
| `uv run apcy blueprint conform --complete` and `keys check --complete`, Exam 4 and all five | ok |
| `uv run apcy blueprint check` | ok, 5 blueprints |
| `uv run apcy compile exams/exam-4 --check` | ok |
| `uv run python tests/test_exam_readme.py exam-4` | exit 0, every README count and hash matches |
| `uv run apcy frq check exams/exam-4/frq.yaml`, `frq gate` | pass |
| `uv run apcy registry check`, `lint safety`, `lint style` | passed. Style warnings only in fixture fx-verify |
| `uv run pytest -q tests/test_exam_4_evidence.py tests/test_blueprint_freeze.py tests/test_exam_readme.py` | 42 passed |
| `uv run apcy council check`, `council status exam-4` | pass after this round was added (see Ledger entry) |

Not run or not verified, and why:

- `make check`: not run, under step 4a. A read of the commit statuses for `8813a68`, `a75d685` and `9666f27` returned none, so `verified-content` and `verified-guard` were pending at review time. The drafter's hand-in reports `make -k check` at exit 0 with 5,009 passed and 29 skipped on `9666f27`. The orchestrator confirms the statuses before merge, and criterion 9 at 100 depends on that.
- `uv run apcy compile exams/exam-4` (without `--check`): run inside the container only, as part of the render.
- The exam README's ENV-PDF qualification script: not run. The container compile and render stood in for it.
- No mutation or permutation sweeps, under step 4a.
- No batch score is assigned here.

Process disclosures:

- I skimmed the findings and observations of `reviews/exam-4/astra-r10.md` and `opus-r6.md` after my solve was saved and after my own reading of E(ii) was complete. I took no solve or score from them.
- My first run of the gate loop failed on shell word splitting and printed usage text. I reran it under bash, and the results above are from the rerun.
- The only GitHub call was the read of commit statuses that step 4a names.

Nothing in scope was left uncovered.

## Ledger entry

One round appended to `reviews/exam-4/ledger.yaml`:

```yaml
- stage: fable
  reviewer_model: claude-fable-5-2
  date: '2026-12-20'
  exam_hash: 1f57bd8fce6127d9e5de47a42ba27c1c85c1068b5984568c308a523efcbcec80
  scores: {'1': 100, '2': 100, '3': 100, '4': 100, '5': 100, '6': 100, '7': 100, '8': 100, '9': 100, overall: 100}
  covered_items:
  - {id: frq, hash: c857d3425464ae960a6c3e6c7d48fe99d086bc642c51f6f3a60b606e7d4dcc8c, full_solve: true}
  findings:
  - {id: fable-r4-01, status: fixed, item: frq, criterion: "6", summary: "E(ii) rules, note and a new earn example now agree that a port-only edit to rule 130 earns."}
  report: reviews/exam-4/fable-r5.md
  pages: the 69 rows of build/exam-4/pdf/pages.json
```
