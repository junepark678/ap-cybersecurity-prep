# Practice Exam 3 · Fable review, round 3

## Header

| Field | Value |
|---|---|
| Exam | `exam-3` (issue #53) |
| Stage | `fable` |
| Round | 3 |
| Reviewer model | `claude-fable-5-2` |
| Date | 2026-12-20 |
| Commit reviewed | `68108dba550ee07f442bb823b993943dc3a0f011` (branch `review/fable-r3-3`, from `integrate/53`) |
| `exam_hash` | `ac8bf098d127fdd6af6d70f05de87d2b9997ffc842b14f8ded36fe840d88959e` |
| `frq_hash` | `58e39514a8a6c7afedaaa1296134c577770ca3351fc06f8db7c5bf84b57d3f61` (unchanged since round 1) |
| `manifest_hash` | `9e2d04a35fd4afef8c36a3ffcca1802d85c269ad5e508c995f4f812507b8e3ed` (unchanged since round 1) |
| Scope | `changed` (ruling R16): items `exam-3-q15` and `exam-3-q53`; criteria 1 to 9 and Overall, with 5, 7 and 9 rescored for the whole exam; criterion 8 on Section I pages 5 and 19 and explanations pages 4 and 13; no removed page; no unresolved Fable finding |

`uv run apcy council next exam-3` reported stage `fable`, scope `changed`, items `exam-3-q15` and `exam-3-q53`, the four criterion 8 pages above, `removed_pages: []` and `unresolved_findings: []`. This matches the scope the round brief expected.

Astra round 9 and Opus round 5 are the two ledger rounds before this one. Both are on this `exam_hash` with every score 100 and no finding, so the stage order holds (P5).

### What changed since round 2

`reviews/exam-3/hashes-fable-r2.json` and the current `build/exam-3/hashes.json` differ in three values only: `exam_hash` and the hashes of `exam-3-q15` and `exam-3-q53`. The other 58 item hashes, the FRQ hash and the manifest hash are equal.

- **Q15.** The rule table went from five contiguous ranges to four separate ones in a shuffled order. The stem now states that a request matching no rule is denied. All four candidate sources are new.
- **Q53.** The second program changed from ransomware to a rootkit, in the stem, three options, the option evidence and the explanation. `est_seconds` went from 57 to 60.
- **Blueprint.** Only slot 53's fingerprint concept changed, to `conditional-trigger-versus-concealed-control`.
- **README and page proof.** The reading load is now 6,132 words and the estimated time 4,019 seconds. `page-proof.md` gained a note on the four changed pages.

### Order of work

1. Fetched `integrate/53`, checked out the commit and read the common brief and `docs/drafting/review-brief.md`.
2. Rendered the exam in the container (`render check: 0 failure(s)`), ran `council next` and built the bundle.
3. Solved Q15 and Q53 from `section-i.pdf` pages 5 and 19 at 150 dpi. Saved `solve-table.yaml` (SHA-256 `cf7a6efa8c4404ee1045379449d6f457808db34ae9f7220c6d925a7ae3cc3c6b`) and my reasoning at 2026-12-19T18:21:37Z, which is 2026-12-20 local time.
4. Read both booklets in full for criteria 5, 7 and 9.
5. Only then opened the two item records, the key, the explanations, the diff, the ledger, my round 2 report, batch findings 03 and 07, and the other exams' items.

I did not read the Astra round 9 report. After my own analysis was complete I read excerpts of `reviews/exam-3/opus-r5.md` (its scope line, solve rows, score lines and notes) while checking how earlier rounds handled one option pattern. I took no score or verdict from it. One of its notes, on the endpoint sentence in Q15, is one I had not written down myself. I agree with it and credit it under Observations.

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 15 | `exam-3-q15` | `8600d4b7b9a8` | A | A | yes | agree | - |
| 53 | `exam-3-q53` | `4aaa82f6c8e6` | A | A | yes | agree | - |

My reasoning, written before the key was open:

**Q15.** Every candidate is inbound TCP 443 to 10.53.7.5, so only the source decides. The four ranges do not overlap, so rule order cannot change a verdict.

| Option | Source | Rule that holds it | Verdict |
|---|---|---|---|
| A | 10.53.6.57 | Rule 2, Allow, 10.53.6.50 to .69 | Allowed |
| B | 10.53.6.74 | None (69 < 74 < 80) | Denied by the stated default |
| C | 10.53.6.126 | Rule 1, Deny, 10.53.6.110 to .139 | Denied |
| D | 10.53.8.91 | None (every rule lists 10.53.6 addresses) | Denied by the stated default |

Exactly one option is allowed. There is no tie and nothing is missing. `apcy verify` runs the item's `firewall.packet-allowed` hook and passes, and the hand trace above gives the same result (P12).

**Q53.** Deleting files when the calendar reaches a preset date is a time trigger, which is a logic bomb. Taking control of much of the operating system while hiding its own files and processes is a rootkit.

- **B** swaps the two labels.
- **C** needs a program that spreads itself. Nothing in the stem spreads.
- **D** needs a program that reports user activity. The stem describes control and concealment only.

A is the only defensible option. The item is `kind: none`, which is right: no recipe can classify malware from prose.

The other 58 items and the FRQ keep their round 1 and round 2 full solves at unchanged hashes (P34). The FRQ was not in scope, so there are no free-response rows this round.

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

- **1.** Both solves equal the key, and each item has one defensible option. Every fact in the two stems, the Q15 table, the eight option evidence lines and the two explanations is true of the printed text. Q15 is `computed`, its hook passes and I recomputed it by hand. Q53 needs judgment.
- **2.**
  - Q15 and blueprint slot 15 agree on LO 3.4.B, EK 3.4.B.3, skill 2.C, no AI support, `hard` and a configuration table. The index gives 3.4.B.3 as a rule's action applied to traffic in a direction that matches a criterion such as an IP address. Reading which source a rule set allows is skill 2.C, assessing what a protection changes. The default denial is printed in the stem, so the key needs nothing outside the index. `hard` is honest: four lookups in an unsorted table, read from verdict back to source, with two different no-match cases.
  - Q53 and slot 53 agree on LO 4.1.B, EK 4.1.B.2, skill 1.A, `medium` and stem-only. The index entry lists logic bombs, which trigger on conditions such as a date, and rootkits, which control much of an operating system while hiding. Worm and spyware, the two distractor labels, are in the same entry. Naming threats is skill 1.A.
- **3.**
  - Q15: each distractor carries one distinct error that the table decides: a gap between two permitted blocks (B), a listed block whose action is Deny (C), and a last number that fits rule 4 in an address no rule lists (D). The options are in ascending address order with `option_order: fixed`, the key is at planned A, and the options are 49 or 50 characters long. The three `misconception_tags` name these errors.
  - Q53: the four options share one sentence frame and are 48 to 54 characters long. The key is at planned A. The tags `reverses-trigger-and-concealment`, `damage-as-spread` and `concealment-as-surveillance` match B, C and D. One note on its option pattern is under Observations.
- **4.** `apcy dupes` reports 385 items and 70 FRQ parts with 0 failing, 0 waived and 0 reported pairs and 0 leak candidates. I read `build/dupes.md` and `build/leaks.md`. Neither fingerprint matches an `avoid.mcq` entry in `specs/calibration.yaml`: the one firewall entry there is a trace of overlapping rules to a rule swap, and there is no malware entry. Both fingerprints are true of the items as drafted. "Logic bomb" and "rootkit" appear nowhere else in Exam 3, so no other question gives away Q53, and Q53 names no Trojan, so it does not give away FRQ part C(i). The cross-exam checks are below.
- **5.** Rescored for the whole exam. `apcy validate`, `apcy blueprint check`, `apcy blueprint conform --complete` and `apcy keys check --complete` pass, the last two over all five exams. `tests/test_exam_readme.py exam-3` recounts every README figure and exits 0. My own recount from the 60 records: 15 keys on each letter, longest key run 3, 4,019 estimated seconds, 16 easy, 29 medium and 15 hard, units 6/10/14/14/16, skill categories 18/23/19, and five sets covering 16 items. The time estimate rose by 3 seconds from round 2, all from Q53. The directions, the timings (80 and 50 minutes) and the FRQ's part and point layout in the booklets are as in round 1.
- **6.** The FRQ hash is unchanged and `apcy frq check` passes (5 script-verified, 9 judgment-only). My round 1 solve of all 14 parts stands. I read the whole Section II booklet again this round and saw nothing that the Section I changes affect.
- **7.** Rescored for the whole exam. I regrouped the 60 records: 59 distinct LOs (4.4.C twice, as before), 13 task shapes, 12 evidence kinds, 4 directions, 60 distinct concepts, 179 misconception tags with none repeated, and 49 scenario labels where the only repeats are the five sets.
  - Q15 is the only 3.4.B item. The other firewall decisions are different in kind: Q13 identifies a screened subnet from allowed directions, Q31 explains a bypass through an access point, Q39 picks the device and rule for a local ACL, Q58 places firewalls, and FRQ part E traces direction, protocol and port.
  - Q53 is the only 4.1.B question in Section I. FRQ C(i) identifies a Trojan from a mismatch between stated and actual function. Q22 chooses antivirus actions, Q32 matches digests and Q49 explains an autorun sequence.
- **8.** Exactly four of the 66 page hashes in `build/exam-3/pdf/pages.json` differ from my round 2 rows: Section I pages 5 and 19 and explanations pages 4 and 13. These are the four pages `council next` lists. No page was removed and all seven page counts are unchanged. I viewed all four at 150 dpi.
  - Section I page 5: Q15's four-row table, stem and options sit together above Q16 and Q17. Nothing is clipped and the table columns line up.
  - Section I page 19: Q52 closes the set under the "Questions 50–52 continued" heading, then Q53 and Q54 follow as separate questions.
  - Explanations page 4: Q15 shows Answer A, the paragraph and four option lines. Page 13: Q53 shows Answer A, the paragraph and four option lines. Both entries speak to the student, hold no production note and agree with the records.
- **9.** Rescored for the whole exam. Gate results are below. The identifiers in both items are in the exam-3 namespace and `apcy registry check` passes. Addresses are private. Both items are interpretation tasks with no attack detail. The page-proof note is accurate: I confirmed its page counts, its list of changed pages and its two layout statements against this build. I found no defect that another criterion does not hold.

### Checks the round brief asked for

**The old decisions are gone.**

- Batch finding 03 said old Q15 and Exam 2 Q54 both hide the one allowed source at an inclusive edge of a permit. In new Q15 no candidate is on a range endpoint. The key .57 is 7 above the low end of rule 2 and 12 below the high end. The three rejections are a gap, an explicit deny and an address in a different block. Exam 2 Q54 still turns on first-match order among overlapping ranges with its key on an endpoint. The two items now ask different decisions.
- Batch finding 07 said old Q53 and Exam 1 FRQ E(i) both classify a payment demand for decryption as ransomware. New Q53 holds no encryption, payment or key. A search for "ransom" under `exams/exam-3` finds nothing.

**No new collision with the other four exams.**

- "Rootkit" and "logic bomb" appear in no item, stimulus or FRQ of Exams 1, 2, 4 and 5. The other 4.1.B items ask about a worm (Exam 1 Q1), fileless malware (Exam 2 Q57) and proof of a Trojan (Exam 5 Q5). Exam 4 has none.
- The other 3.4.B items are Exam 1 Q33, Exam 2 Q54 and Exam 5 Q30. Exam 5 Q30 finds a rule that an earlier rule shadows. Exam 1 Q33 is the nearest to new Q15 and is covered in the first observation below.
- None of the three items changed alongside these in other exams (Exam 1 Q24, Exam 4 Q12, Exam 5 Q32) is a firewall or malware-type question.
- In the study material, drill `drill-4-1-q01` uses "hides its own running processes" as a distractor for a keylogger question. `apcy dupes` compares drills with exams and reports no pair.

## Findings

No new finding this round. `fable-r1-01` was closed as `fixed` in round 2 and needs no restatement.

### Observations (no deduction)

1. **Default denial in Exam 1 Q33 and new Q15, for the batch stage.** Both ask which of four packets a table allows, and both now reject at least one option by a stated default denial. The deciding fields differ. Exam 1 Q33 fixes the source and varies port, protocol and direction. Q15 fixes those and varies the source against separate ranges. The fingerprints differ in two of three fields (rule 1.4), so I see different decisions, not a repeat. I record it because old Q15 had no default-denial step.
2. **Q53 option pattern.** The key shares one label with each of B, C and D, so a student who picks the option with the most shared labels lands on A. Each clue still has to be read to separate A from C and from D. No content rule covers this pattern, the old Q53 had it too, and the Fable batch pre-review looked at it across the bank and did not treat it as a finding. I do the same.
3. **Q53 explanation wording.** The sentence "A rootkit can control much of an operating system while hiding itself" equals the certified index paraphrase of 4.1.B.2. The index is the project's own wording, so I see no breach of rule 5.7 from inside the clean room. The orchestrator may want the later comparison audit to look at it.
4. **Q15 endpoint sentence.** "The ranges include both endpoints" no longer decides any option. It is accurate and gives nothing away. Opus round 5 noted this first.

## Gates and counts

| Command | Result |
|---|---|
| `uv sync --locked` | exit 0 |
| `sh render-container.sh <worktree> 3` | `render check: 0 failure(s)`; 7 documents, 66 pages |
| `uv run apcy council next exam-3` | stage `fable`, changed scope as in the header |
| `uv run apcy validate` over all five exams | ok (5 targets) |
| `uv run apcy verify exams/exam-3` | ok; 15 script-verified, 45 conceptual; Q15 script-verified, Q53 conceptual |
| `uv run apcy blueprint conform --complete` over all five exams | ok (5 exams) |
| `uv run apcy keys check --complete` over all five exams | ok (5 exams) |
| `uv run apcy compile exams/exam-3` and `--check` | ok; `pages.json` from the container build untouched |
| `uv run python tests/test_exam_readme.py exam-3` | exit 0 |
| `uv run apcy dupes` | exit 0; 385 items and 70 FRQ parts, 0 failing, 0 waived, 0 reported, 0 leak candidates |
| `uv run apcy blueprint check` | ok (5 blueprints) |
| `uv run apcy frq check exams/exam-3/frq.yaml` and `uv run apcy frq gate` | pass |
| `uv run apcy lint style`, `lint safety`, `registry check` | pass; no style warning for exam-3 |
| `uv run apcy council check`, `council status exam-3` | see Ledger entry |
| `make setup && make check` | not run, as the round brief directs |

This commit has no published `verified-content` or `verified-guard` status. The orchestrator runs the full local gate on the pull request before merging, and criterion 9 here rests on the commands above plus that gate.

Not run this round: `make check`, `apcy guard`, the ENV-PDF qualification script in the exam README, `pytest`, and any mutation or permutation sweep.

## Coverage

| Document | Pages | What I did this round |
|---|---|---|
| `section-i.pdf` | 1 to 22 | Read every page as text. Inspected pages 5 and 19 at 150 dpi and solved Q15 and Q53 from them |
| `section-ii.pdf` | 1 to 18 | Read every page as text |
| `explanations.pdf` | 4, 13 | Inspected at 150 dpi after the solves |
| `answer-key.pdf` | 1, 2 | Read the Q15 and Q53 rows as text after the solves. Both print key A |
| All seven documents | 1 to 66 | Compared every page hash with my round 2 rows; 62 are equal and the 4 that differ are the pages above |

Also read in full: `exams/exam-3/items/q15.yaml` and `q53.yaml`, their diff from the commit before the fix, blueprint slots 15 and 53, the 3.4.B.3 and 4.1.B entries in `specs/framework/unit-3.yaml` and `unit-4.yaml`, skills 1.A and 2.C, the numbered content rules, the firewall and malware entries of `avoid.mcq`, `exams/exam-3/README.md` and the new section of `page-proof.md`, `build/dupes.md` and `build/leaks.md`, and batch findings 03 and 07 in `reviews/batch/astra-r1.md`. For the collision check I read the stem, options and fingerprint of every 3.4.B and 4.1.B item in all five exams, plus Exam 1 Q24, Exam 4 Q12, Exam 5 Q11, Q32 and Q50, the Exam 1 shared rule table and the study drill named above. I read the key, LO, difficulty, time, scenario, fingerprint and misconception fields of all 60 records by script for the recounts.

Not covered: a second line-by-line read of the 58 unchanged records and the FRQ scoring guidelines (unchanged hashes; the round 1 read carries over); a visual inspection of the 62 unchanged pages; the answer sheet, scoring guidelines and worksheet beyond their page hashes; `make check` and `apcy guard`; the batch tables and batch score, which belong to the batch round. I opened no course description, discovery file, reference screenshot, clone or audit.

## Ledger entry

One round appended to `reviews/exam-3/ledger.yaml`:

```yaml
- stage: fable
  reviewer_model: claude-fable-5-2
  date: '2026-12-20'
  exam_hash: ac8bf098d127fdd6af6d70f05de87d2b9997ffc842b14f8ded36fe840d88959e
  scores: {'1': 100, '2': 100, '3': 100, '4': 100, '5': 100, '6': 100, '7': 100, '8': 100, '9': 100, overall: 100}
  covered_items:
  - {id: exam-3-q15, hash: 8600d4b7b9a87c7b1fc40d056098147364a9b55d398f9307acf85d30504ed6b8, full_solve: true}
  - {id: exam-3-q53, hash: 4aaa82f6c8e6dbf8851cb46f9b71c763ca9515c3f5c33fa789c055264f07dc4b, full_solve: true}
  findings: []
  report: reviews/exam-3/fable-r3.md
  pages: the 66 rows of build/exam-3/pdf/pages.json
```

Hashes for this round are in `reviews/exam-3/hashes-fable-r3.json`, a copy of `build/exam-3/hashes.json`. With this round in the ledger:

- `uv run apcy council check` prints `ok (6 ledgers)`.
- `uv run apcy council status exam-3` reports `cleared: true` at this `exam_hash`. Astra (9 rounds), Opus (5 rounds) and Fable (3 rounds) are each satisfied, with no missing item, no unresolved finding and no score unset or below 100.
- `uv run apcy council next exam-3` reports no stage left and `cleared: true`.
