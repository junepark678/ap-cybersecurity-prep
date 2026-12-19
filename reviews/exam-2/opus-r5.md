# Exam 2 Opus review, round 5

## Header

| Field | Value |
|---|---|
| Exam | exam-2 |
| Stage | opus |
| Round | 5 |
| Reviewer model | claude-opus-5-5 |
| Date | 2026-12-20 |
| exam_hash | `14efd829c8ab340603d44d198e555722e78e200bce51474915e997317bf12477` |
| Scope | changed (ruling R16): exam-2-q54; criteria 5, 7 and 9 for the whole exam (P32); criterion 8 on section-i.pdf pages 19 and 20 and explanations.pdf page 14 (P33), no removed pages |
| Source | commit 8e5a1c2477753413b1a8eee84c05a0cbeff7742c on branch `review/opus-r5-2` (exam content equal to `9addbad` on `fix/53-batch-r2`), rendered in the container (`render-container.sh`, render check 0 failures) |
| Review brief | `docs/drafting/review-brief.md`, sha256 ddc09a47...eddd27 |
| Build | `build/exam-2/hashes.json` sha256 937b81b8...d150b4 (identical to `hashes-astra-r7.json`); manifest `f998a6a08be1...`; frq_hash `914727d928bb...` (unchanged); `pages.json` sha256 f3d196bd...52bb38c5, 66 rows |

`uv run apcy council next exam-2` confirmed this scope at this build: stage opus, `scope.type` changed with the single item exam-2-q54, criteria 1-9 and overall, criterion 8 scope `changed` with section-i.pdf pages 19 and 20 and explanations.pdf page 14, no removed pages, and no unresolved findings. The exam_hash in the build equals the hash in `exams/exam-2/README.md`.

The diff since my round 4 commit (`git diff 7e08fff HEAD -- exams/exam-2`) touches `items/q54.yaml` (table rows, caption, stem, options A, C and D, option_evidence, misconception_tags, explanation and fingerprint concept), the README reading load and exam hash, and a page-proof note. The key (C), LO, EK, skill, difficulty, est_seconds, the FRQ, stimuli, layout and the other 59 records are unchanged. Against my round 4 `hashes-opus-r4.json`, only the exam hash and the exam-2-q54 hash differ. Against my round 4 `pages` rows, only section-i.pdf pages 19 and 20 and explanations.pdf page 14 changed. The current 66 page digests are identical to Astra round 7's rows.

**Blind solve (P9, P31).** I solved Q54 from the Section I booklet (page 19, pdftotext and a 150 dpi raster) before opening `sealed/`, the key CSV, the item record, the diff, any ledger, Astra's round 7 report or the batch report. The solve was saved at 2026-12-20T06:13:22+09:00 and was not edited afterwards:

| Saved file | sha256 |
|---|---|
| `build/review-bundle/exam-2/opus/solve-table.yaml` (and a scratch copy) | `0c4e6a298912a6e198cb9a207a30346a973c72e44788c858c9ae56606f5fe650` |

The other 59 items and the FRQ keep my earlier full solves at unchanged hashes (P34).

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 54 | exam-2-q54 | `712b4c53adaf` | C | C | yes | agree | - |

**Solve reasoning, recorded before the key.** The first matching rule decides (EK 3.4.B.2; scope-boundaries "Use the action of the first matching ACL rule"), and the stem says ranges are inclusive. All four packets are outbound on port 53.

| Option | Packet | Trace | Outcome |
|---|---|---|---|
| A | TCP from .24 | Rule 1 is UDP. Rule 2 (TCP 53, .16-.31) matches. | Denied |
| B | UDP from .20 | Rule 1 (UDP 53, .20-.22) matches. | Denied |
| C | UDP from .25 | Rule 1 range misses; rule 2 is TCP; rule 3 (UDP 53, .16-.27) matches. | Allowed |
| D | UDP from .30 | Rule 1 range misses; rules 2 and 4 are TCP; rule 3 ends at .27; rule 5 (UDP 53, .28-.35) matches. | Denied |

The decisive evidence is that rule 2, meant for UDP, was written as TCP, so annex UDP from .16-.19 and .23-.27 still reaches the allow in rule 3. Only a last-match reading would pass A (through rule 4), and that reading is outside the index. One defensible answer, no tie, nothing missing.

FRQ: not in scope. The frq_hash is unchanged and my round 2 full solve (14/14) carries over.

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
| Overall | 100 | lowest of 1-9 |

## Findings

No open or disputed Opus findings entered this round (opus-r3-01 was closed as fixed in round 4). No new findings.

**batch-opus-r1-06 (batch finding, Exam 2 contribution).** The old Q54 decision is gone. Before, the inserted deny (old rule 3) was shadowed by an earlier, broader allow (old rule 2, .16-.23), and the key .23 was the request "the new rule cannot block". That was the same trick as Exam 1 FRQ D(i) and Exam 5 Q30: a deny made unreachable by an allow above it. Now the inserted deny (rule 2) sits above both allows. It fails for UDP only because its protocol field is TCP, and it does decide option A. No deny in the new table is preceded by an overlapping allow: rule 1 and rule 2 come first, and rule 5's range (.28-.35) does not overlap rule 3's (.16-.27). Closure of the batch finding belongs to the batch stage.

## Criterion notes

**C1 Item correctness: 100.** My saved answer C equals the key (record `key: C`; key.csv row 54 `C`; explanations.pdf p.14 "Answer C"). Exactly one option passes, as the table above shows. Q54 is `computed` with hook `firewall.packet-allowed`. `apcy verify exams/exam-2` reports ok (14 script-verified, 46 conceptual), and Q54 is not in the conceptual list. My trace matches it. Every sentence of the explanation is true of the table. "Rule 3 allows .16 through .27" names rule 3's own range right after the sentence about rule 1, and the paragraph opens with first match, so it does not mislead. The four row notes are each true.

**C2 Alignment: 100.** LO 3.4.B, EK 3.4.B.2 (first applicable rule found working down the list) in certified `unit-3.yaml`. The specs are unchanged since `13f1685` (`git diff 13f1685 HEAD -- specs/` touches only `specs/ui/`). Matching on protocol is in the index: 3.4.A ("IP addresses, ports, protocols") and the rule notation in 3.4.D name the protocol field. The item needs only that TCP and UDP are different labels, with no protocol internals (scope-boundaries line 20). Skill 2.C fits, because the student judges what the administrator's protective change actually does. Difficulty `hard` and 86 s are honest for a five-rule, four-packet trace with a protocol trap. `ai_support: none` is correct. The id nesting is 3 / 3.4 / 3.4.B / 3.4.B.2. The reading load rose by 10 words to 6,196, as the README states. Estimated time is unchanged at 3,976 s.

**C3 Distractors: 100.** The options are parallel packet descriptions of equal length (36 characters each), so no option is longest. They are ordered by protocol and then by ascending source. A is the only TCP option. That odd one out is a distractor, so it cues nothing toward the key. Each distractor is plausible and decidably wrong:
- A tempts a student who lets the later TCP allow (rule 4) override rule 2 (`later-permit-overrides-earlier-denial`).
- B tempts a student who skips rule 1 and applies rule 3 (`overlook-earlier-denial`).
- D tempts a student who applies rule 4's TCP allow to UDP (`permit-protocol-ignored`).

The tags match those errors. `judgment: false` and `runner_up: null` suit a deterministic trace. All four `option_evidence` lines are true and specific. `keys check --complete` reports ok, and the key letters are 15/15/15/15. The key stays at the planned C.

**C4 Novelty and leakage: 100.** `apcy dupes` reports 385 items, 70 FRQ parts, 0 failing, 0 waived, 0 reported and 0 leak candidates (`build/dupes.md`, `build/leaks.md`). Q54 names port 53 but not DNS, so it gives nothing to Q2 (DNS poisoning). It shares nothing with the Exam 2 FRQ, whose firewall failure is an overbroad source range. Cross-exam checks for the changed item:

| Neighbour | What separates the decision |
|---|---|
| Exam 1 Q33 (s03), flagged by the drafter | Q33 asks which packet a fixed single-host allow lets out. Its options vary direction, port and protocol, and it involves no change and no precedence. Q54 asks whether an intended deny takes effect, over overlapping ranges, and three UDP options must be traced through different rules. The option format is similar, but the decision differs. |
| Exam 5 Q30 | A rule shadowed by an earlier two-way deny (redundant rule). There is no protocol trap. |
| Exam 3 Q15 | Recovering a missing source from disjoint ranges with a default deny (inverse). |
| FRQ firewall failures (P21 table) | e1: deny shadowed by an allow. e3: reversed direction. e4: wrong service port in an allow. e5: missing allow before default deny. A deny with the wrong protocol is in none of them. The e4 FRQ is a cousin (one wrong field), but its field and its effect (legitimate traffic blocked) differ. |

The other flagged neighbours that touch Exam 2 also stay distinct. Exam 2 Q06 (an escort rule inferred from footage) and Exam 5 Q08 (picking the confirming clip in a closed zone and naming dumpster diving) share EK 2.4.C.2, but the decisions differ. Exam 2 Q11 (a NIPS can detect and drop inline) and Exam 3 Q40 (locating the row that shows a passive sensor) are inverse decisions. Both pairs belong to the batch stage. I record no exam finding.

**C5 Whole-exam construction: 100.** The exam hash changed, so I reran the whole-exam gates on this build:
- `blueprint conform --complete exams/exam-2` ok (notice: the batch reading-load mean is not checked with one exam).
- `keys check --complete` ok.
- `validate exams/exam-2` ok.
- `tests/test_exam_readme.py exam-2` printed counts and hashes equal to the README: units 6/10/14/14/16, skill categories 20/23/17, difficulty 14/32/14, answers 15 each, reading load 6,196 words, time 3,976 s, exam hash `14efd829...`.

The Q54 edit changes no field that feeds a count other than the reading load: unit, topic, skill, stimulus kind (config-table), difficulty and key are all unchanged. Directions, timings, the FRQ plan and the R3 and R6 assumptions are unchanged.

**C6 FRQ: 100.** Not in the changed scope. The frq_hash `914727d9...` is unchanged since my round 2 full solve (14/14).

**C7 Diversity: 100.** Only Q54's concept changed, from `shadowed-outbound-deny` to `protocol-mismatched-outbound-deny`. Its task shape (predict), evidence kind, direction and scenario are unchanged. Exam 2's other rule-table items are Q01 (placing an explicit final deny) and Q60 (firewall placement at boundaries). The FRQ's firewall part tests an overbroad source range. None repeats Q54's decision. The key spread stays 15/15/15/15 with no content pattern. The other groupings I read in rounds 2-4 stand.

**C8 Presentation: 100.** I viewed each page as a 150 dpi raster and checked its pdftotext.
- **section-i.pdf p.19.** Q54's caption, the five-row table, the stem and options A-D sit together. The table columns align and nothing is clipped. Q55 and Q56, including Q56's two-line log, follow intact above the footer ("19").
- **section-i.pdf p.20.** Q57-Q60 render complete: the Q57 terminal block, the Q58 log with its continuation arrow, the Q59 terminal and options, and the Q60 text and options, above the footer ("20").
- **explanations.pdf p.14.** Q53-Q56 are complete. The Q54 block shows "Answer C", and the paragraph and rows A-D agree with the record. The text is student-facing, with no production notes.

There are no removed pages. The other 63 pages have the same hashes as in my round 4 rows, so their earlier inspection carries over (P33).

**C9 Other: 100.** This commit has no published statuses. Under the issue #53 brief, I did not run `make setup && make check`, and the orchestrator runs the full gate on the PR. `make setup` was run to install the tools. From the repository root, for each of the five exams, I ran `validate`, `verify`, `blueprint conform --complete`, `keys check --complete`, `compile`, `compile --check` and `python tests/test_exam_readme.py exam-N`. Every command exited 0. Verify reported script-verified/conceptual counts of 21/39, 14/46, 15/45, 11/49 and 21/39. I also ran these, and each passed:
- `python tests/test_exam_readme.py` with no argument;
- `pytest -q tests/test_exam_readme.py` (7 passed);
- `dupes` (0 failing);
- `pytest -q tests/test_exam_plans.py tests/test_blueprint_freeze.py` (119 passed);
- `pytest -q tests/test_exam_2_evidence.py tests/test_verify_network_decisions.py` (79 passed).

A bare `apcy validate` with no path exits 2 with a usage error. The command needs a path, and the README never runs it that way. After the host compile, `build/exam-2/hashes.json` was still byte-identical to `hashes-astra-r7.json`. Reedmarsh Storage, the cold storage annex and the 10.52.8.x block belong to Exam 2's namespace. The item is introductory and defensive. `registry check` (exit 0), `lint safety` (passed), `lint style` (passed; its only warnings are option lengths in the fx-verify fixture Q02, Q08 and Q09) and `frq check exams/exam-2/frq.yaml` (passes; 2 script-verified, 12 judgment-only) also passed. I did not run `apcy guard` in the worktree, where it lists the gitignored render output.

## Coverage

I read these in full:
- **Booklet.** section-i.pdf p.19 (pdftotext and 150 dpi), before any key. The page-20 neighbours were read on the same pass.
- **Pages for C8.** section-i.pdf pp.19-20 and explanations.pdf p.14, each at 150 dpi and in pdftotext.
- **Records.** `items/q54.yaml` and its key.csv row. I also read the stems and options of Exam 1 Q33 with s03 (rule table), Exam 5 Q30, Exam 3 Q15, Exam 1 Q50, Exam 3 Q39, Exam 2 Q01, Q06 and Q11, Exam 5 Q08, Exam 1 Q18 and Exam 3 Q40. I grepped the Exam 4 FRQ firewall rows and Exam 5 s05.
- **Build files.** `exams/exam-2/README.md`, `build/exam-2/hashes.json` and `pages.json`, `build/dupes.md` and `build/leaks.md`.
- **Diffs.** `git diff 7e08fff HEAD -- exams/exam-2`. I compared hashes against `hashes-opus-r4.json` and page hashes against my round 4 and Astra round 7 ledger rows.
- **Specs and docs.** `docs/drafting/review-brief.md`; the clean index entries for 3.4.A, 3.4.B and 3.4.D in `specs/framework/unit-3.yaml`; `specs/framework/skills.yaml` 2.C; `specs/scope-boundaries.md`; `docs/clean-room/wall-log.md` (certified at `13f1685`, no reopening).
- **Reviews.** All of these were opened after the solve was saved: the batch finding batch-opus-r1-06 and its P21 table in `reviews/batch/opus-r1.md`, Astra's round 7 report, my round 4 report and the ledger. There is no `reviews/exam-2/disputes.md`.

I did not read or do the following:
- I did not re-solve the other 59 items or the FRQ. They carry over at unchanged hashes (P34).
- I did not re-inspect the other 63 pages. Their hashes are unchanged since my round 4 rows.
- I did not run `make check`, per the issue #53 brief. I did not run `apcy guard` or the ENV-PDF qualification script. The container render (render check 0 failures) stands in for the qualification script.
- I did not open the CED, `bluebook-refs/`, `clones/` or `audits/` (P1).

## Ledger entry

The round is appended to `reviews/exam-2/ledger.yaml`. It has one covered item (exam-2-q54 at its current hash), no findings and 66 `pages` rows copied from `build/exam-2/pdf/pages.json`. `reviews/exam-2/hashes-opus-r5.json` is a copy of `build/exam-2/hashes.json`.

```yaml
- stage: opus
  reviewer_model: claude-opus-5-5
  date: '2026-12-20'
  exam_hash: 14efd829c8ab340603d44d198e555722e78e200bce51474915e997317bf12477
  scores: {'1': 100, '2': 100, '3': 100, '4': 100, '5': 100, '6': 100, '7': 100, '8': 100, '9': 100, overall: 100}
  covered_items:
  - {id: exam-2-q54, hash: 712b4c53adaf179fd360b042e424fed9c0f338ea1ac3aca7639f47abe932edc0, full_solve: true}
  findings: []
  report: reviews/exam-2/opus-r5.md
  pages: [66 rows from build/exam-2/pdf/pages.json]
```
