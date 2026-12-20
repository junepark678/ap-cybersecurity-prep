# Council review: exam-4, Opus round 6

## Header

| Field | Value |
|---|---|
| Exam | `exam-4` |
| Stage | `opus` |
| Round | 6 |
| Reviewer model | `claude-opus-5-5` |
| Date | 2026-12-20 |
| `exam_hash` | `1f57bd8fce6127d9e5de47a42ba27c1c85c1068b5984568c308a523efcbcec80` |
| `frq_hash` | `c857d3425464ae960a6c3e6c7d48fe99d086bc642c51f6f3a60b606e7d4dcc8c` |
| Source commit | `a75d6856c0272f57ec81b5541dcc66a814845f32` on `fix/319-exam4` (issue #319). The content commit is `9666f277`. `a75d6856` adds only Astra round 10's report, hashes and ledger round. |
| Scope | `changed` (ruling R16): item `frq`. Criteria 1–9 and Overall. Criterion 8 covers `scoring-guidelines.pdf` p. 7 only. |

At this build, `uv run apcy council next exam-4` returned:

- stage `opus` and scope `changed`, with the single item `frq`;
- criteria 1–9 and Overall;
- `criterion_8.scope: changed`, listing only `scoring-guidelines.pdf` p. 7;
- no removed pages, and no unresolved Opus findings.

`council status exam-4` shows Astra satisfied at this `exam_hash` (round 10), so the stage order of P5 holds. It also lists Fable's `fable-r4-01` as unresolved. That finding belongs to the Fable stage. I give it no status here (see Findings).

The compiled `build/exam-4/hashes.json` is byte-identical to `reviews/exam-4/hashes-astra-r10.json`. Its exam, manifest (`a06c82c3…82b6`) and FRQ hashes match `exams/exam-4/README.md`. Section I item hashes are unchanged, so only the FRQ is in scope.

### What changed since my round 5

`git diff 5c001e54 9666f277` touches four files:

- `exams/exam-4/frq.yaml`, in Part E(ii) only:
  - `e-ii-order` is narrowed: an altered rule must give the new value of each field it changes, and only an added rule must give every field;
  - a fourth earn example, "Change the port in rule 130 from 4443 to 443.", is added;
  - two sentences are added to the scorer note.
- `exams/exam-4/README.md`: the exam and FRQ hashes.
- `exams/exam-4/page-proof.md`: a "Later change (#319)" note.
- `tests/test_exam_4_evidence.py`: the replay parses the new example. The commit adds two mutations and the test `test_altered_rule_keeps_its_unstated_fields`.

The prompt, the model response, the other earn and no-earn rules and examples, and Parts A to D, E(i) and E(iii) are unchanged.

### Build and solve order (P7–P11)

1. I checked out `a75d6856` as `review/e4-opus-r6` and ran `make setup`. I compiled exam-4 and rendered it in the Debian TeX container (`render-container.sh`), with 0 render failures. Then I built the bundle with `uv run apcy council bundle exam-4 --stage opus`.
2. I read `section-ii.pdf` pp. 1–19 from the bundle booklet. I wrote my own response to all 14 subparts, A(i) to E(iii), because a changed FRQ needs a full re-solve (P31).
3. I saved `build/review-bundle/exam-4/opus/solve-table.yaml` with my FRQ responses and `full_solve: true` (sha256 `6d7be05a945bf8c535119d3c96f831519a84cb037ce7720a5283b0c6c08f0cee`). A copy is in my scratchpad.
4. Only after that did I open:
   - `sealed/scoring-guidelines.pdf`;
   - `exams/exam-4/frq.yaml`;
   - the #319 drafter summary;
   - my round 5 report;
   - the ledger.

   I changed no solve afterwards. I did not open `fable-r4.md` or any other later-stage report (P6). For fable-r4-01, I relied only on the task brief and the drafter summary.
5. `reviews/exam-4/disputes.md` does not exist.

## Solve table

Section I is out of scope. The 60 items keep my earlier Opus full solves at unchanged hashes (P34), and all of those agreed with the key.

| Part | Points | Before guidelines | After guidelines | My response (saved before the key) | Verdict | Findings |
|---|---|---|---|---|---|---|
| A(i) | 1 | 1/1 | 1/1 | Evil twin. Radio 02:b3:5e:72:1d:44 broadcasts Cairnpath-Field (S1 row 4 or 7). S2 row 1 approves that name only for 02:54:c1:00:0a:01. | agree | - |
| A(ii) | 1 | 1/1 | 1/1 | Two identifiers advertise Cairnpath-Field in the same scan, at 13:02:10 (rows 3 and 4) and at 19:02:10 (rows 6 and 7). One radio changing channel keeps one identifier and appears once per scan. | agree | - |
| A(iii) | 1 | 1/1 | 1/1 | Scan at setup and then repeatedly through the stay, not only at setup and pack-up. Each time, compare every name and identifier with S2, and flag an unregistered Cairnpath-Field identifier or two radios on that name. | agree | - |
| B(i) | 1 | 1/1 | 1/1 | Offline dictionary attack. Row 4 shows a published word list. Row 5 shows digests computed during the run, with no precomputed table. | agree | - |
| B(ii) | 1 | 1/1 | 1/1 | The guesses were compared offline against the copied file on outside equipment (rows 1 and 5). They never reached the laptop's sign-in. | agree | - |
| B(iii) | 1 | 1/1 | 1/1 | (a) A per-password salt answers the unsalted digests in row 2. (b) A 14-character minimum excludes the 6–8 letter words that rows 3 and 6 show. | agree | - |
| B(iv) | 1 | 1/1 | 1/1 | Store the SHA-256 digest, hash the typed password and compare. The hash is one-way, so the file reveals only digests. Only the three word-list passwords matched; ealto, phan and lreed did not. | agree | - |
| C(i) | 1 | 1/1 | 1/1 | kfoss and ealto read the file through the group (fieldops). phan, lreed and camptech read it through others. Row 11 allows only the custodian. | agree | - |
| C(ii) | 1 | 1/1 | 1/1 | `chmod 600 survey.key` | agree | - |
| D(i) | 1 | 1/1 | 1/1 | survey.key is the private key that matches the public key HQ encrypts with. Any reader can decrypt the assignments. | agree | - |
| D(ii) | 1 | 1/1 | 1/1 | Subject sarlen, object survey.key, operations read and write. Reason: least privilege. Sol opens assignments and replaces the key, while Kenji's bearing checks need no key. | agree | - |
| E(i) | 1 | 1/1 | 1/1 | S5 row 6, allowed by rule 130. The port field holds 4443 against the 443 in S6 row 7. | agree | - |
| E(ii) | 1 | 1/1 | 1/1 | Rule 130 keeps Allow, 10.54.20.15, 203.0.113.146, Outbound and TCP, and its port becomes 443. Rules 110, 120 and 190 are unchanged. | agree | - |
| E(iii) | 1 | 1/1 | 1/1 | Yes, the clock stays synchronized through 10.54.0.1 (rule 120; S5 rows 3 and 10 allowed). Do not add an allow, because S6 row 6 authorizes only 10.54.0.1. Fix the client setting instead. | agree | - |
| **Total** | 14 | 14/14 | 14/14 | | | |

### Recomputation (P12)

I replayed the printed S6 table by first match for every S5 row:

- Rows 1 and 8 are allowed by rule 110, and rows 3 and 10 by rule 120.
- Row 6 is allowed by rule 130.
- Rows 2, 4, 5, 7 and 9 fall to rule 190.

Every ALLOW and BLOCK tag in S5 agrees with this replay. Both `frq.firewall-verdict` hooks also match it: allow for E(i) and deny for E(iii).

I applied each of the eight E(ii) examples to the table.

- **The new earn example** (port 4443 to 443 in rule 130, other fields kept) leaves exactly three allows ahead of the deny:
  - UDP 53 to 10.54.0.1;
  - UDP 123 to 10.54.0.1;
  - TCP 443 to 203.0.113.146.

  It names the rule and gives the new value of the one field it changes, so the narrowed `e-ii-order` does not catch it. It earns.
- **The other three earn examples** still give every field of each added or rewritten rule, and each leaves exactly the three services.
- **The four no-earn examples** still fail on the same grounds as before:
  - rule 130 kept, so 4443 passes (`e-ii-open`);
  - ALL ports (`e-ii-open`);
  - the allow numbered 200, behind the deny (`e-ii-order`);
  - DNS lost (`e-ii-order`).

  The narrowing removes only the field-restatement requirement for altered rules, so none of the four moves sides.

`tests/test_exam_4_evidence.py`, `tests/test_exam_readme.py` and `tests/test_blueprint_freeze.py` pass together: 42 tests.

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
| **Overall** (minimum of 1–9) | **100** | - |

### Basis for each score

**C1 (100).**
- My saved responses earn all 14 points, before and after reading the guidelines.
- Facts in the sources, prompts and model responses are unchanged and true of the printed scenario.
- `apcy verify exams/exam-4` reports 11 script-verified and 49 conceptual items. `apcy frq check` reports 3 script-verified and 11 judgment-only points.
- E(ii) is rightly `kind: none`, because a valid answer takes several forms. All eight examples are still replayed by the evidence test.

**C2 (100).**
- Unchanged: E(ii) is LO 4.3.D, skill 2.D (put a mitigation in place), verb Describe.
- The change alters only how a response's wording is read, not what the student must know.
- Nothing outside the index is needed.

**C3 (100).**
- The FRQ has no options.
- The no-earn rules still name the plausible errors: a kept 4443 permission, a widening, an allow behind the deny, and a lost DNS or time rule.
- No prompt changed, so no new cue exists.
- `apcy keys check --complete` is ok. `apcy lint style` warns only on fixtures.

**C4 (100).**
- `apcy dupes` reports 385 items and 70 FRQ parts, with 0 failing, 0 waived, 0 reported and 0 leak candidates. I read both `build/dupes.md` and `build/leaks.md`.
- The fingerprints are unchanged, and the change adds no source or prompt text that could leak.

**C5 (100).**
- I re-read Section II in full. It is unchanged since round 5 at the page-digest level; only scoring-guidelines p. 7 differs.
- The split stays 3/4/2/2/3, and E stays at 3 points.
- The README reading load (6,448 words) and time (4,048 s) are unchanged and correct, and its hashes match the build.
- Gates:
  - `apcy blueprint check`: ok (5).
  - `apcy blueprint conform --complete exams/exam-4`: ok.
  - `apcy keys check --complete exams/exam-4`: ok.
  - `apcy validate exams/exam-4`: ok.
  - `apcy compile exams/exam-4 --check`: ok.
  - `apcy frq gate`: exam-4 passes.

**C6 (100).**
- E(ii) is now decidable for the bare port edit, which my round 5 observation and fable-r4-01 both raised.
- The rule set is consistent in four places:
  - `e-ii-upload-rule` accepts "an in-place port correction to rule 130";
  - `e-ii-order` now requires only the number of an altered rule and the new value of each field it changes;
  - the scorer note states that an altered rule keeps its unchanged printed fields, and that an added rule must give every field;
  - the new earn example sits on the earn side.
- Every scored behaviour is asked for in the printed prompt: the rule number, and the fields, or the printed fields kept.
- The rule is slightly more lenient than the prompt's wording ("give its rule number and every field, or state which printed fields it keeps"). "Change the port in rule 130 from 4443 to 443" states the kept fields only implicitly. Leniency costs a student who follows the prompt nothing, and no point is scored that the prompt does not ask for, so this is not a defect. It follows the orchestrator's ruling on fable-r4-01.
- The model response and the other seven examples fall on their stated sides (Recomputation).
- E(i) and E(iii) are untouched and independent of E(ii). The E(iii) note still pins rule 120 to its printed number.

**C7 (100).**
- Unchanged. Part E asks three different decisions: find an over-permission, rebuild the table to the exact service set, and predict an outcome and judge that a denial is intended.
- Parts A to E use different sources and decision kinds.

**C8 (100).**
- Only `scoring-guidelines.pdf` p. 7 changed digest against my round 5 inventory. The current 69-row `pages.json` equals Astra round 10's inventory row for row.
- The counts are Section I 22, Section II 19, answer sheet 1, answer key 2, explanations 16, scoring guidelines 8 and worksheet 1. No page was removed.
- I viewed p. 7 at 150 dpi (1241×1754 PNG). It holds:
  - the E(ii) heading and point value;
  - the +1 rule and both 0 rules;
  - the model response;
  - four earn and four no-earn examples, each with its label;
  - the evidence line;
  - the longer scorer note.

  Nothing is clipped or overflows. The rule ends above a clear foot margin, and the footer and page number are intact. Labels stay with their examples, and the two-line examples wrap cleanly.

**C9 (100).**
- Under step 4a I did not run `make check`. `gh api …/commits/<sha>/statuses` shows no `verified-content` or `verified-guard` status yet on `a75d6856` or on the content commit `9666f277`; both lists are empty.
- I therefore cite the drafter's result from the #319 summary: `make -k check` exit 0, with pytest 5,009 passed and 29 skipped, and guard, study, content lint and council check passing. The orchestrator confirms the statuses before merge.
- `make setup` ran cleanly.
- Every command in `exams/exam-4/README.md` other than `make check` passed: validate, verify (11/49), blueprint conform, keys check, compile, compile `--check` and `tests/test_exam_readme.py exam-4`.
- `apcy registry check`, `apcy lint safety` and `apcy lint style` pass. The style lint warns only on fixtures.
- `exams/exam-4/page-proof.md` now records the 7-to-8 page growth, which my round 5 noted as missing. The note is accurate.

## Findings

No new findings. I have no earlier open or disputed Opus findings on exam-4. opus-r1-01 to opus-r1-03 were closed as `fixed` in round 2, and rounds 3 to 5 added none.

Both round 5 observations are resolved:

- **E(ii) bare port edit.** In round 5 I read the bare port edit as earning 0 under `e-ii-order` and suggested a note to settle it. The orchestrator ruled that it earns, and the drafter settled it that way. My round 5 reading is superseded by the ruling.
- **Page proof.** The #319 page-growth note is now present.

`fable-r4-01` is a Fable finding. Under P17 and P28 its status is set by the Fable stage, so I record none. On my reading, the change addresses the defect that the brief describes.

## Coverage

| Document | Pages | Read | Viewed at 150 dpi |
|---|---|---|---|
| `section-ii.pdf` | 19 | 1–19 (text); FRQ fully solved | - (digests unchanged since round 5) |
| `scoring-guidelines.pdf` | 8 | 7 (text and image); the rules for Parts A–D, E(i) and E(iii) read in `frq.yaml` | 7 |
| `section-i.pdf` | 22 | unchanged; read in full in earlier Opus rounds | - |
| `answer-sheet.pdf`, `answer-key.pdf`, `explanations.pdf`, `score-worksheet.pdf` | 20 | digests unchanged since round 5; not re-viewed | - |

- **Records read after the solve:**
  - `exams/exam-4/frq.yaml`, Part E in full;
  - the `9666f277` diff;
  - `exams/exam-4/README.md` and `page-proof.md`;
  - the #319 summary;
  - my round 5 report;
  - the ledger.
- **Not opened:**
  - the course and exam description;
  - any discovery, screenshot or third-party material;
  - `audits/`, `bluebook-refs/` and `clones/`;
  - any later-stage report (`fable-r1.md` to `fable-r4.md`);
  - Astra round 10's report.
- **Not run:**
  - `make check` (step 4a), whose statuses are still pending as above;
  - mutation or permutation sweeps;
  - the ENV-PDF `qualify-pdf.sh` step, for which the rendering container stood in.
- **Not re-solved:** the 60 unchanged Section I items, whose hashes equal my earlier full solves.

## Ledger entry

Appended to `reviews/exam-4/ledger.yaml`:

- `frq` at its current hash, with `full_solve: true`;
- every score set to 100;
- no findings;
- 69 `pages` rows copied from `build/exam-4/pdf/pages.json`.

The hashes file is `reviews/exam-4/hashes-opus-r6.json`, a byte copy of `build/exam-4/hashes.json`.
