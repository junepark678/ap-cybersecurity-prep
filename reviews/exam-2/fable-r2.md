# Practice Exam 2: Fable round 2

## Header

| Field | Value |
|---|---|
| Exam | exam-2 |
| Stage | fable |
| Round | 2 |
| Reviewer model | claude-fable-5-2 |
| Date | 2026-12-20 |
| exam_hash | `14efd829c8ab340603d44d198e555722e78e200bce51474915e997317bf12477` |
| frq_hash | `914727d928bb467b41002e6b2714d140756df405b2a7772c839f955da147e570` (unchanged) |
| Reviewed commit | `2585fe4c131f9fd5d1677b76152cbc1e8bf58e3b` on `review/fable-r2-2` (exam content equal to `9addbad` on `fix/53-batch-r2`) |
| Scope | changed (ruling R16): exam-2-q54. Criteria 5, 7 and 9 for the whole exam (P32). Criterion 8 on section-i.pdf pages 19 and 20 and explanations.pdf page 14 (P33). No removed pages. |
| Build | rendered in the container (`render-container.sh`, render check 0 failures). `build/exam-2/hashes.json` sha256 `937b81b8…d150b4`, `pages.json` sha256 `f3d196bd…52bb38c5`, 66 rows. |

`uv run apcy council next exam-2` confirmed the scope on this build: stage `fable`, scope `changed`, the single item exam-2-q54, criteria 1 to 9 and Overall, criterion 8 on the three pages above, no removed pages and no unresolved finding.

Against my round 1 records, only the exam hash and the exam-2-q54 hash differ in `hashes.json`, and only those three pages differ in the page rows. `git diff 3f09cf7 HEAD -- exams/exam-2` touches `items/q54.yaml`, two README lines (reading load and exam hash) and a page-proof note.

**Solve before the key (P8 to P11).** I solved Q54 from Section I page 19 (150 dpi raster and text) before I opened `sealed/`, the key CSV, any item record, the diff, the ledger or another report. The answer and reasoning were saved at 2026-12-20 06:19:47 KST and not edited afterwards.

| Saved file | sha256 |
|---|---|
| `build/review-bundle/exam-2/fable/solve-table.yaml` | `76641bf73f2e9dbe5415f60a6c71423247a5568adf7d28b07c06e1c5c3412c79` |
| `build/review-bundle/exam-2/fable/solve-notes-fable-r2.md` | `8719698a30e3c8fb1eeeb87d1510a639e001b3250eb9a5548b99beecbc5cc44e` |

The other 59 items and the FRQ keep my round 1 full solves at unchanged hashes (P34).

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 54 | `exam-2-q54` | `712b4c53adaf` | C | C | yes | agree | - |

Reasoning recorded before the key. All four packets are outbound on port 53, ranges are inclusive, and the first matching rule decides.

| Option | Packet | Trace | Result |
|---|---|---|---|
| A | TCP from .24 | Rule 1 is UDP. Rule 2 (Deny TCP, .16 to .31) matches. | Dropped |
| B | UDP from .20 | Rule 1 (Deny UDP, .20 to .22) matches. | Dropped |
| C | UDP from .25 | Outside rule 1's range. Rule 2 is TCP. Rule 3 (Allow UDP, .16 to .27) matches. | Passes |
| D | UDP from .30 | Outside rule 1. Rules 2 and 4 are TCP. Rule 3 ends at .27. Rule 5 (Deny UDP, .28 to .35) matches. | Dropped |

The decisive evidence is rule 2's Protocol cell. The rule was inserted to block UDP but is written for TCP, so the annex's UDP request from .25 goes on to the allow in rule 3. C is also the only packet that passes if any matching deny wins. Only a last-match reading would pass A and B too, and the index teaches first match (EK 3.4.B.2), so there is no tie.

FRQ: not in scope. The `frq_hash` is unchanged and my round 1 solve carries over.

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
| Overall | 100 | lowest of 1 to 9 |

## Findings

No Fable finding was open or disputed coming into this round (round 1 recorded none). This round records no new finding.

### Old decision and cross-exam check (issue #53)

**The old decision is gone.** Batch finding batch-opus-r1-06 named a deny made unreachable by an earlier, broader allow. In the old Q54, rule 2 allowed .16 to .23 ahead of the inserted deny in rule 3. In the new table the inserted deny (rule 2) sits above both allows and fails for UDP only because its protocol is TCP. No deny now has an overlapping allow above it: rules 1 and 2 come first, and rule 5's range (.28 to .35) does not overlap rule 3's (.16 to .27). Whether the batch finding closes is for the batch stage.

**Neighbours I compared, with no exam finding.**

| Neighbour | What separates it from Q54 |
|---|---|
| Exam 1 Q33 with s03 (flagged by the drafter) | Same answer form ("Outbound TCP port … from …") and the same LO and skill. Q33 matches one host's request against four non-overlapping rules. Rule order never matters there, and UDP is one distractor that falls to the default deny. Q54 has overlapping ranges, depends on rule order, and turns on a rule written for the wrong protocol. Different decisions. |
| Exam 5 Q30 | Names a redundant deny under an earlier two-way deny. No protocol question. |
| Exam 3 Q15 | Recovers a lost source from disjoint ranges with a default deny. |
| Exam 5 Q50, Exam 1 Q50, Exam 3 Q39 | Each designs or records a rule (remedy). None predicts what an existing table does. |
| Exam 4 FRQ E(i), Exam 3 FRQ E(i) | A rule that misses its traffic through the wrong port (exam 4) or the wrong direction (exam 3). Same family as Q54's wrong protocol, but a different field in each, and the drafter chose protocol for that reason. |

**One pair for the batch stage to rule on.** Two FRQ parts in other exams use the same mechanic as Q54's key: on one port, a TCP-only rule does not match a UDP packet, which then falls to the next matching rule.

- **Exam 1 FRQ D(iii)** (`exams/exam-1/frq.yaml`, concept `retained-printer-access`, skill 2.C, predict/consequence, the same task shape and direction as Q54). A deny is inserted after Rule 10. The student explains that the printer's UDP request misses the TCP allow and is blocked by the inserted deny, while its TCP request still passes under Rule 10.
- **Exam 3 FRQ E(iii)** (`exams/exam-3/frq.yaml`, concept `outbound-protocol-constraint`). The student sets a new first deny to TCP so that UDP status traffic on the same port still reaches the allow in rule 2.

I judge these to be different decisions from Q54. In exam 1 the TCP-only rule is the allow and the UDP packet ends up denied. In exam 3 the student chooses the protocol on purpose. Q54 is a mistaken deny, the UDP packet ends up allowed, and the student must still sort three UDP sources across rules 1, 3 and 5. Both parts are on LO 4.3.D, not 3.4.B, so rule 1.3 does not apply and no exam criterion holds this. I record it because P21 asks the batch to note a stimulus trick reused across exams, because Astra's batch round 1 treated a same-port TCP and UDP pairing as a finding (batch-astra-r1-04), and because neither Astra round 7, Opus round 5 nor the drafter's sweep compared Q54 with exam 1 D(iii). Astra round 7 did compare it with exam 3 E(iii).

## Criterion notes

**C1 Item correctness: 100.** My saved answer C equals the key in the record, in `key.csv` row 54 and on explanations page 14. Exactly one option passes. Q54 is `computed` with hook `firewall.packet-allowed`. `apcy verify exams/exam-2` reports 14 script-verified and 46 conceptual, and Q54 is not in the conceptual list. My own trace gives the same result. Each sentence of the explanation and each of the four option lines is true of the table. The table agrees with itself and with the stem (annex .16 to .31, rule 2's source range).

One wording note, not deducted: the explanation says "no UDP request ever meets it". In context "meets" means "matches", the sentence before defines a match, and option line C says the UDP request "reaches rule 3". A candidate is "no UDP request ever matches it".

**C2 Framework alignment and calibration: 100.** LO 3.4.B and EK 3.4.B.2 (the first applicable rule found working down the list decides) in `specs/framework/unit-3.yaml`, certified at `13f1685` in the wall log with no later change to the framework files. First match is the taught knowledge under test, so the booklet rightly does not restate it. `scope-boundaries.md` says to use the action of the first matching ACL rule. Every option matches some rule, so the item needs no default action, which the index leaves unstated. Skill 2.C fits: the student judges what a protective change really does. `hard` and 86 seconds are honest for a five-rule, four-packet trace with a protocol trap. `ai_support: none` is correct. The blueprint slot for number 54 matches the record, and `blueprint conform --complete` passes.

**C3 Distractors and answer spotting: 100.** I tried each option in the stem.
- A draws the student who trusts the stem's "block UDP" and takes TCP as untouched, or who lets the allow in rule 4 override rule 2.
- B draws the student who goes straight to the UDP allow in rule 3 and skips rule 1.
- D draws the student who sees that rule 2 fails for UDP but then reads rule 4's wider range without its protocol, or misses rule 3's upper bound.

All three are decidably wrong by one named rule. The options are parallel and each is 36 characters long, so none is longest. A is the only TCP option and is a distractor, so the odd one out does not point to the key. The stem has no grammar cue. The tags (`later-permit-overrides-earlier-denial`, `overlook-earlier-denial`, `permit-protocol-ignored`) match A, B and D. `judgment: false` and `runner_up: null` suit a deterministic trace. The key is at planned C. Across the form the uniquely longest option is the key in 6 of 45 items that have one. Keys are 15 each and the longest run is 3.

**C4 Novelty and leakage: 100.** `apcy dupes` reports 385 items, 70 FRQ parts, 0 failing, 0 waived, 0 reported pairs and 0 leak candidates. I read `build/dupes.md` and `build/leaks.md`. The avoid list's Q04 (overlapping rules to an access-restoring swap) is a remedy by reordering, and Q54 predicts an outcome with no swap. `novelty: original` and the fingerprint (predict, `protocol-mismatched-outbound-deny`, config-setting, consequence) are true of the item. Inside the exam, Q54 gives nothing to Q1 (placing a final deny), Q2 (the stem names port 53 but not DNS), Q47 or Q60, and nothing in Section I or II states its answer. Section II's S3 states the first-match convention, but students cannot return to Section I, and the convention is taught knowledge. Q54's range (10.52.8.16 to .35) does not overlap the FRQ's maintenance range (10.52.8.0 to .15). Cross-exam comparisons are in the Findings section above.

**C5 Whole-exam construction: 100.** I read both booklets in full this round. Gates on this build: `validate` ok, `blueprint conform --complete` ok, `keys check --complete` ok, `blueprint check` ok (5 blueprints), `compile` and `compile --check` ok. I recounted from the item records: 60 items, 16 in 5 sets (3, 4, 3, 3, 3), units 6/10/14/14/16, skill categories 20/23/17, difficulty 14 easy, 32 medium and 14 hard spread across all four quarters, keys 15 each, and estimated time 3,976 seconds (about 66 of the 80 minutes). These equal the README, and `tests/test_exam_readme.py exam-2` prints a block identical to it, including the 6,196-word reading load. Directions give 80 minutes for 60 questions and 50 minutes for one question with six sources and five parts. The R3 and R6 allocations stay labelled as project assumptions in the README. The Q54 edit changes no counted field except reading load.

**C6 FRQ and scoring guidelines: 100.** Not in the changed scope. The FRQ and its hash are unchanged since my round 1 full solve, and `frq check exams/exam-2/frq.yaml` passes (2 script-verified, 12 judgment-only).

**C7 Diversity inside the exam: 100.** All 60 items sit on 60 different LOs. Task shapes spread over 12 kinds (largest 9), directions are 30 forward, 16 consequence, 11 remedy and 3 inverse, and 12 evidence kinds appear. Only Q54's concept changed. The exam's other firewall work asks for different decisions: Q1 places an explicit final deny, Q60 picks boundary locations, and FRQ B tests an over-broad source range. No stem pattern, option set or run of work repeats, and the key letters follow no content pattern.

**C8 Presentation: 100.** Each page inspected as a 150 dpi raster and in text.
- **section-i.pdf page 19.** Q54's caption, five-row table, stem and four options sit together. Columns align and the source ranges are not clipped. Q55 and Q56 (with its two-row log) are complete above the footer. The space below Q56 is because Q57 does not split.
- **section-i.pdf page 20.** Q57 to Q60 are complete: the Q57 terminal block, the Q58 log with its continuation arrow, the Q59 listing and commands, and Q60. Footer reads 20.
- **explanations.pdf page 14.** Q53 to Q56 are complete. Q54 shows Answer C, and its paragraph and lines A to D equal the record. The text is student-facing with no production notes.

No page was removed. The other 63 pages have the hashes of my round 1 rows, so that inspection carries over (P33). The page-proof note is accurate: 20 and 15 pages, Q54 whole on page 19, Q57 opening page 20.

**C9 Other findings: 100.** This commit has no published statuses. Under the issue #53 brief I did not run `make check`. The orchestrator runs the full gate on the PR. I ran `make setup`, then from the repository root, for each of the five exams: `validate`, `verify`, `blueprint conform --complete`, `keys check --complete`, `compile`, `compile --check` and `python tests/test_exam_readme.py exam-N`. All exited 0. Verify counts (script-verified/conceptual) were 21/39, 14/46, 15/45, 11/49 and 21/39. Also run, all passing:

| Command | Result |
|---|---|
| `uv run apcy dupes` | 0 failing, 0 waived, 0 reported, 0 leak candidates |
| `uv run python -m pytest -q tests/test_exam_plans.py tests/test_blueprint_freeze.py` | 119 passed |
| `uv run python -m pytest -q tests/test_exam_2_evidence.py tests/test_verify_network_decisions.py` | 79 passed |
| `uv run apcy blueprint check` | ok (5 blueprints) |
| `uv run apcy frq check exams/exam-2/frq.yaml` | passes |
| `uv run apcy registry check`, `lint safety`, `lint style` | pass (style warnings only in the `fx-verify` fixture) |
| `uv run apcy guard` on a clean export of the tracked tree | passes |
| `uv run apcy council check` | ok (6 ledgers) |

In the worktree itself `apcy guard` exits 1 because it lists my gitignored render output under `build/`. On `git archive HEAD` it passes. `apcy frq check exams/exam-2` (a directory) is a usage error, and the command takes the `frq.yaml` path. Reedmarsh Storage, the annex and 10.52.8.x are in Exam 2's namespace, the addresses are private-range, and the item is introductory and defensive.

## Coverage

Read in full:
- **Booklets.** section-i.pdf pages 1 to 20 and section-ii.pdf pages 1 to 19 as text this round, for criteria 5, 7 and 9. Page 19 was read before any key.
- **Pages for criterion 8.** section-i.pdf pages 19 and 20 and explanations.pdf page 14 at 150 dpi and as text.
- **Records.** `items/q54.yaml`, its `key.csv` row and its blueprint slot. The fingerprint, LO, key and difficulty fields of all 60 Exam 2 records, for the recounts. For the cross-exam check: Exam 1 Q33 with s03, Exam 1 Q50, Exam 3 Q15 and Q39, Exam 5 Q30, Q50 and s05, Exam 1 FRQ S3, D(i) and D(iii), Exam 3 FRQ E(iii) and E(iv), and the Exam 4 FRQ E(i) guidelines.
- **Specs and docs.** `docs/drafting/review-brief.md`, the 3.4.B entries in `unit-3.yaml`, 4.3.D in `unit-4.yaml`, skill 2.C, `scope-boundaries.md`, the avoid list in `calibration.yaml`, the novelty rules in `content-rules.md` and the wall log.
- **Reports, opened after the solve was saved.** Batch finding batch-opus-r1-06 and its 3.4.B and 4.3.D table rows, Opus round 5, the C4 section of Astra round 7, the drafter's round 2 summary and the ledger. There is no `reviews/exam-2/disputes.md`.

Not covered:
- The other 59 items and the FRQ were not re-solved. They carry over at unchanged hashes (P34).
- The other 63 pages were not re-inspected. Their hashes equal my round 1 rows.
- `make check` and the ENV-PDF qualification script were not run. The container render stands in for the latter.
- I did not rebuild the batch P20 and P21 tables. The cross-exam check above covers the firewall rows that Q54 touches.
- I did not open the CED, `bluebook-refs/`, `clones/` or `audits/` (P1).

## Ledger entry

Appended to `reviews/exam-2/ledger.yaml`, with 66 `pages` rows copied from `build/exam-2/pdf/pages.json`. `reviews/exam-2/hashes-fable-r2.json` is a copy of `build/exam-2/hashes.json`.

```yaml
- stage: fable
  reviewer_model: claude-fable-5-2
  date: '2026-12-20'
  exam_hash: 14efd829c8ab340603d44d198e555722e78e200bce51474915e997317bf12477
  scores: {'1': 100, '2': 100, '3': 100, '4': 100, '5': 100, '6': 100, '7': 100, '8': 100, '9': 100, overall: 100}
  covered_items:
  - {id: exam-2-q54, hash: 712b4c53adaf179fd360b042e424fed9c0f338ea1ac3aca7639f47abe932edc0, full_solve: true}
  findings: []
  report: reviews/exam-2/fable-r2.md
  pages: [66 rows from build/exam-2/pdf/pages.json]
```
