# Practice Exam 2: Fable round 3

## Header

| Field | Value |
|---|---|
| Exam | exam-2 |
| Stage | fable |
| Round | 3 |
| Reviewer model | claude-fable-5-2 |
| Date | 2026-12-20 |
| exam_hash | `7a8652e3a47de270aa307ef5c37484657221608a725375422848aed698353732` |
| frq_hash | `914727d928bb467b41002e6b2714d140756df405b2a7772c839f955da147e570` (unchanged) |
| Reviewed commit | `68bc6ffeff049c0220e40d321f1c6b71ab6f9899` on `fix/318-exam2`, checked out as `review/e2-fable-r3` (issue #318) |
| Scope | changed (ruling R16): exam-2-q02, exam-2-q11, exam-2-q34, exam-2-q59. Criteria 5, 7 and 9 for the whole exam (P32). Criterion 8 on section-i.pdf pages 1, 12, 20 and 21 and explanations.pdf pages 1 to 7 and 9 to 16 (P33). No removed pages. |
| Build | rendered in the container (`render-container.sh`, render check 0 failures). `build/exam-2/hashes.json` sha256 `2baa6bed…8239a9`, `pages.json` sha256 `438ac150…14ead05`, 68 rows. |

`uv run apcy council next exam-2` confirmed the scope on this build: stage `fable`, scope `changed`, the four items above, criteria 1 to 9 and Overall, criterion 8 on the 19 pages above, no removed pages and no unresolved finding.

Against my round 2 records, the exam hash and the hashes of Q2, Q11, Q34 and Q59 differ in `hashes.json`. The page rows differ on exactly the 19 scoped pages. Section I grew from 20 to 21 pages and the explanations from 15 to 16. The 68 page digests of my render equal the rows Opus recorded in round 7.

**Solve before the key (P8 to P11), with one departure.** I solved the four items from Section I pages 1, 3, 12 and 21 (150 dpi rasters and text) before I opened `sealed/`, the key CSV, any item record, the diff, the ledger or another reviewer's report. The solves were saved at 2026-12-20 17:59:29 KST and not edited afterwards.

The departure: before solving I read the drafter summary `318-summary.md`, which the task supplied. It states the keys of Q2, Q34 and Q59 and the intended solving path of each. It does not state Q11's key. So my solves of Q2, Q34 and Q59 were not blind to the key. Each is still a complete derivation from the printed booklet, given below, and each was checked against every distractor. I report the three as full solves on that basis and leave it to the orchestrator to decide whether a blind solve is required.

| Saved file | sha256 |
|---|---|
| `build/review-bundle/exam-2/fable/solve-table.yaml` | `2658b5f660a3e5076885e1c23773ba3d9495430eb4c21274a56645e477bb464b` |

The other 56 items and the FRQ keep my earlier full solves at unchanged hashes (P34).

## Solve table

| Q | Item id | Hash (first 12) | My answer | Key | Full solve | Verdict | Findings |
|---|---|---|---|---|---|---|---|
| 2 | `exam-2-q02` | `80d91314d2a5` | C | C | yes | agree | - |
| 11 | `exam-2-q11` | `50a4b392447a` | D | D | yes | agree | - |
| 34 | `exam-2-q34` | `448d99a93365` | C | C | yes | agree | - |
| 59 | `exam-2-q59` | `b90ffe851765` | B | B | yes | agree | - |

Reasoning recorded before the key.

**Q2 (C).** Row 2 has an impostor posing as the name server repoint staff.oatspire.test to 203.0.113.105. Row 3 has jbenet open the sign-in page at that address and submit the form there, so the password goes to a page the impostor controls. Row 4, a first-attempt sign-in from an unregistered device, fits reuse of that password. No row shows a recorder on jbenet's computer (A), anyone observing data on its way to the real site at .100 (B), or failed attempts before the success (D).

**Q11 (D).** A NIPS in the traffic path inspects the packets itself and can drop them before they reach the server. It needs neither a separate detector nor a firewall, which rules out A, B and C.

**Q34 (C).**

| Rating | Printed facts | Result |
|---|---|---|
| Likelihood | A guide stays with the weekly tour, so only the two open studio days count. 2 is fewer than 4. | Low |
| Harm | What could be taken is the 12 stilts. 12 × $6 = $72, under $100. The $900 kiln load is not on the shelf. | Low |
| Overall | An unlikely theft of a low-value item. | Low |

A has the right two ratings but raises the overall rating with no fact to support it. B takes harm from the kiln load. D counts the guided tours.

**Q59 (B).**

| Step | Mode |
|---|---|
| Listing | `-rwxrwxrwx` (777) |
| After `chmod go-x` | `-rwxrw-rw-` (766) |
| Required: owner alone runs or changes, group and others keep read | `-rwxr--r--` (744) |
| Remaining change | remove write from group and others |

A describes what `go-x` already did. C removes only the group's write and leaves 746. D reads `o` as owner, and the owner's execute bit was never touched.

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

No Fable finding was open or disputed coming into this round (rounds 1 and 2 recorded none). There is no `reviews/exam-2/disputes.md`. This round records no new finding.

### Observations without deduction

I looked at each of these as a possible finding and did not record it. The reason is given with each.

- **Q34, shared ratings in two options.** A and C carry the same two ratings, and B and D each differ from them in one. A student who reads only the options can narrow the choice to A or C without applying either cutoff. I did not deduct. The step that then separates A from C is the tagged fact, EK 2.2.C.4, so the shortcut does not bypass what the item tests, and it does not single out the key. Astra's round 8 finding asked for exactly this pair. If the drafter wants to close the shortcut, a candidate is a second pair that shares its ratings, so that no pair stands out.
- **Q2, words shared with the stem and log.** Option C repeats "sign-in page" from row 3 and "sign in" from the stem. Option D repeats "passwords" from the stem. Two options echo the stem, so the echo does not mark the key under rule 3.5. The deciding word, "Counterfeit", has to be inferred from rows 1 and 2.
- **Q59, modes in body type in the option rows.** On explanations page 15, rows A to D print `go-x`, `rwxrw-rw-` and `rwxr--r--` in body type, while the paragraph above sets the same strings in code type. I checked a 300 dpi crop: the double hyphens stay as two hyphens and every string is legible. No row opens with a bare token, which was the defect in opus-r1-06.
- **Section I page 20 is about 40% blank.** Q59 would fit below Q58. The renderer keeps the final two questions together to avoid a lone last question (`tools/apcy/pdf/documents.py`, line 56), so Q59 and Q60 open page 21. This is a tool rule, not a layout fault.
- **`exams/exam-2/page-proof.md` has no note for #318.** Its last note, dated to the render of `2b8432f` for issue #53, says Section I has 20 pages and the explanations 15. The current build has 21 and 16. The note is tied to a commit, and the README sends readers to the council reports for later revisions, so neither file presents an old count as current (the resolution of opus-r1-08). A candidate is a short #318 note with the new counts.
- **For the batch stage: Exam 1 Q40 and Exam 2 Q34.** Both are on LO 2.2.C with skill 1.D, and both now answer with a likelihood, impact and overall-risk entry. The decisions differ. Exam 1 Q40 rates an open records room high from EKs 2.2.C.1 and 2.2.C.2. Exam 2 Q34 applies two numeric cutoffs and rates a low-value, unlikely theft low from EK 2.2.C.4. Their fingerprints differ in task shape and evidence kind, which meets rule 1.4. The old Q34 did not share this answer format, so the batch reviewer should look at the 2.2.C row again.

## Criterion notes

**C1 Item correctness: 100.** All four saved answers equal the key in the records and on `sealed/answer-key.pdf` (rows 2, 11, 34 and 59: C, D, C, B). Each item has exactly one defensible option.

- **Q2.** The log agrees with itself: times run forward, both name records concern one name, and row 3's address is the one set in row 2. Every sentence of the explanation and each option line claims only what the rows show. `kind: none` is right, because no recipe decides a classification.
- **Q11.** The reworded sentence is true of an inline NIPS and agrees with option D and EK 3.5.A.3.
- **Q34.** 12 × $6 = $72 and 2 < 4 hold. No sentence relies on a visitor count. `kind: none` is right: the overall rating comes from the EK, not from a printed formula.
- **Q59.** Declared `computed` with `permissions.remaining-change`. `apcy verify exams/exam-2` reports ok (14 script-verified, 46 conceptual), and Q59 is not in the conceptual list. I recomputed it by hand (777, 766, 744). I also read the hook: it marks an entry true when its finding holds after the command and its one fix gives 744, which is the reading the item needs. Its 44 tests pass with the README test.

**C2 Framework alignment and calibration: 100.** Judged against the index certified at `13f1685` in the wall log. No framework file has changed since.

| Item | Index entries | Skill | Fit |
|---|---|---|---|
| Q2 | 3.1.A.3: credential harvesting through a counterfeit login site, with DNS poisoning by an impostor name server as the named example | 1.A | The student names the technique by description. The options describe four techniques without using a label the framework does not teach. Easy and 52 s are honest. |
| Q34 | 2.2.C.4: little value with a small chance of exploitation is low risk. A's moderate reading is the 2.2.C.3 foothold case, which the facts exclude. | 1.D | The answer is a register entry of rated likelihood, harm and overall risk. Medium and 72 s are honest for 135 words and two cutoffs. |
| Q59 | 5.2.D.5 and 5.2.D.7: symbolic `chmod` with u, g, o and a | 2.D | The student applies a change already made and records the fix that remains. Medium and 75 s are honest. |
| Q11 | 3.5.A.3 | 3.A | Only the explanation changed. It does not classify the control type, so the corrective-filing note for 2.1.F.3 is not engaged. |

`ai_support: none` is right for all four. Id nesting holds (`validate` ok) and every slot field matches (`blueprint conform --complete` ok). Nothing a key needs lies outside the index. Q59 treats execute as permission to run the file, which is the depth the index gives.

**C3 Distractors and answer spotting: 100.** I tried each option in its stem.

- **Q2.** Four short labels in alphabetical order (`option_order: fixed`). Each distractor is a real route a student could pick from a partial reading, and each fails on what the rows show. The tags match A, B and D.
- **Q34.** Four parallel entries of 42 to 48 characters, with distractor B the longest. B and D each fail on one printed cutoff. A fails because nothing in the stem gives the stilts a route to other resources. The tags match the three errors. See the first observation above for the shared ratings.
- **Q59.** Four parallel finding-and-fix entries of 73 to 77 characters, with distractor D the longest. A ignores the command already run, C leaves out the others class and D reads `o` as owner. The tags match.

`judgment: false` and `runner_up: null` suit all four. All `option_evidence` lines are true of the printed text. Across the form, 47 items have a uniquely longest option and it is the key in 7. Keys are 15 per letter at the planned positions, and the longest run is 3.

**C4 Novelty and leakage: 100.** `apcy dupes`: 385 items, 70 FRQ parts, 0 failing, 0 waived, 0 reported, 0 leak candidates. I read `build/dupes.md` and `build/leaks.md`.

- **Avoid list.** Q2 shares the classify shape with the avoid entry on ARP poisoning but not its concept or EK. Q34 differs from the physical-risk-tier entry in shape and direction (a low rating from cutoffs, not a foothold rated moderate). Q59 is not a translation from a listing to an octal command.
- **Inside the exam.** I searched both booklets. Q2 gives nothing to Q16 (MAC flooding), Q19 (keystroke recorder), Q23 (guessing) or FRQ part C (credential stuffing), and none of them states Q2's answer. Q49's excerpt prints "Two moderate ratings give moderate risk" for another organization and another scale. It does not state Q34's answer. Q59's key (remove write from group and others, in prose) does not give FRQ E(iii), which asks for a numeric `chmod` on another file.
- **Other exams on the same LOs.** I read every item on 3.1.A, 2.2.C and 5.2.D in the five exams. No decision repeats. The one pair worth the batch stage's attention is in the observations.

Fingerprints and `novelty: original` are true of the items as drafted.

**C5 Whole-exam construction: 100.** I read both booklets in full this round. Gates on this build: `validate` ok, `blueprint check` ok (5 blueprints), `blueprint conform --complete` ok for exam-2 and for all five exams (the reading-load band included), `keys check --complete` ok for exam-2 and for all five, `compile` and `compile --check` ok. `tests/test_exam_readme.py exam-2` prints a block equal to the README: 60 questions, 16 in 5 sets, units 6/10/14/14/16, skill categories 20/23/17, difficulty 14/32/14, keys 15 each, 6,301 words and 3,991 seconds. My own recount from the records gives the same key counts and 3,991 seconds, about 67 of the 80 minutes. No slot field changed. Directions give 80 minutes for 60 questions and 50 minutes for one question with six sources. The FRQ plan and the R3 and R6 assumptions are unchanged.

**C6 FRQ and scoring guidelines: 100.** Not in the changed scope. The FRQ hash is unchanged since my round 1 full solve, and `frq check exams/exam-2/frq.yaml` passes (2 script-verified, 12 judgment-only).

**C7 Diversity inside the exam: 100.** I grouped all 60 records by LO, skill, task shape, evidence kind, direction, scenario and misconception. The 60 items sit on 60 different LOs.

- **Risk-rating items.** Q10, Q34, Q40 and Q49 are the four skill 1.D items, and Q33 and Q42 also weigh likelihood and impact. Each uses different evidence and a different deciding step. Q34 counts unstaffed days and a replacement cost and then applies the EK with no rule given. Q49 reads frequency from access rights under a stated rule. Q40 tests two stated conditions. Q34 and Q49 share an answer format, which skill 1.D invites, but no trap or deciding step. The head-count lure that Opus recorded in round 6 is gone from Q34.
- **Q2** is the only item that classifies an exposure route. **Q59** is the only 5.2.D item, and its "what is left after a change" decision appears nowhere else.

No stem pattern, option set or run of work repeats, and the key letters follow no content pattern.

**C8 Presentation: 100.** Each scoped page inspected as a 150 dpi raster and in text.

- **section-i.pdf page 1.** Header, directions, Q1 with its table, Q2 with its caption and four numbered rows that wrap with continuation arrows, and Q3. Nothing clipped.
- **Page 12.** Q34's two paragraphs and four entries, Q35's terminal block and Q36's seven-row log, all complete above the footer.
- **Page 20.** Q57 and Q58 complete. The blank space below is explained in the observations.
- **Page 21.** Q59's three-line terminal block, stem and four entries, then Q60. Apostrophes render.
- **explanations.pdf pages 1 to 7 and 9 to 16.** Every block from Q1 to Q28 and Q33 to Q60 shows "Answer X" equal to the key, its paragraph and rows A to D. No block splits across pages. I compared the Q2, Q11, Q34 and Q59 blocks with their records word for word. The text is student-facing with no production notes.

No page was removed. The other 49 pages have the digests of my round 2 rows, so that inspection carries over (P33).

**C9 Other findings: 100.** Light verification under the orchestrator ruling of 2026-12-20. `gh api .../commits/<sha>/statuses` returned no statuses for `68bc6ffe` or for the content commit `056814c5`, so verified-content and verified-guard were pending when I scored this criterion. I cite the drafter's result in `318-summary.md`: `make -k check` with the PDFs removed exited 0, with 5,039 passed and 29 skipped, and guard, content lint, council check and dupes passed. The orchestrator confirms the statuses before merge.

I ran `make setup` and every command in the README's ENV-PY block except `make check`. All exited 0:

| Command | Result |
|---|---|
| `apcy validate exams/exam-2` | ok |
| `apcy verify exams/exam-2` | ok (14 script-verified, 46 conceptual) |
| `apcy blueprint conform --complete exams/exam-2` | ok |
| `apcy keys check --complete exams/exam-2` | ok |
| `apcy compile exams/exam-2` and `--check` | ok |
| `python tests/test_exam_readme.py exam-2` | exit 0, block equal to the README |
| `apcy dupes` | 0 failing, 0 waived, 0 reported, 0 leak candidates |
| `apcy registry check`, `lint safety`, `lint style` | pass (style warnings only in the `fx-verify` fixture) |
| `pytest tests/test_verify_remaining_change.py tests/test_exam_readme.py` | 44 passed |

After the host compile, `build/exam-2/hashes.json` was byte-identical to the container's and to `hashes-opus-r7.json`. The new text stays in Exam 2's namespace: Oatspire Radio, `staff.oatspire.test`, 203.0.113.100 and .105 inside the exam's documentation block, Cinderbay Kilns and its barrel store, `pumptech`, `pondshift` and `pond-fs`. The content is introductory and defensive. The new hook is confined to `tools/apcy/verify/hooks/permissions.py`, with its own test file and one row in `docs/drafting/verify-hooks.md` that describes it accurately. It changes no existing hook.

## Coverage

Read in full:

- **Booklets.** section-i.pdf pages 1 to 21 and section-ii.pdf pages 1 to 19 as text this round, for criteria 5, 7 and 9. Pages 1, 3, 12 and 21 were read before any key.
- **Pages for criterion 8.** section-i.pdf pages 1, 12, 20 and 21 and explanations.pdf pages 1 to 7 and 9 to 16 at 150 dpi and as text, plus a 300 dpi crop of the Q59 explanation.
- **Records.** `items/q02.yaml`, `q11.yaml`, `q34.yaml` and `q59.yaml`, their answer-key rows, and the old Q2, Q34 and Q59 at `7d992320`. The slot and fingerprint fields of all 60 Exam 2 records. Every item on LOs 3.1.A, 2.2.C and 5.2.D in the five exams. The Exam 2 namespace in `registry/scenarios.yaml`.
- **Tooling.** The diff of `tools/apcy/verify/hooks/permissions.py`, `tests/test_verify_remaining_change.py` and `docs/drafting/verify-hooks.md` against `7d992320`, and the page-break rule in `tools/apcy/pdf/documents.py`.
- **Specs and docs.** `docs/drafting/review-brief.md`, `content-rules.md`, the entries for 3.1.A, 2.2.C, 3.5.A.3 and 5.2.D in the framework index, skills 1.A, 1.D, 2.D and 3.A, the avoid list in `calibration.yaml` and the wall log.
- **Reports, opened after the solve was saved.** The findings and criterion notes of Astra rounds 8 to 10 and Opus rounds 6 and 7, opus-r1-06 and opus-r1-08, my round 2 report and the ledger.

Not covered:

- The drafter summary was read before the solve, as stated in the header. My solves of Q2, Q34 and Q59 were not blind to the key.
- The other 56 items and the FRQ were not re-solved. They carry over at unchanged hashes (P34).
- The other 49 pages were not re-inspected. Their digests equal my round 2 rows.
- `make check`, `apcy guard` and the ENV-PDF qualification script were not run. The container render stands in for the last.
- I did not rebuild the batch P20 and P21 tables. The cross-exam check covers the three LO rows the change touches.
- I did not open the CED, `bluebook-refs/`, `clones/` or `audits/` (P1).

## Ledger entry

Appended to `reviews/exam-2/ledger.yaml`, with 68 `pages` rows copied from `build/exam-2/pdf/pages.json`. `reviews/exam-2/hashes-fable-r3.json` is a copy of `build/exam-2/hashes.json`.

```yaml
- stage: fable
  reviewer_model: claude-fable-5-2
  date: '2026-12-20'
  exam_hash: 7a8652e3a47de270aa307ef5c37484657221608a725375422848aed698353732
  scores: {'1': 100, '2': 100, '3': 100, '4': 100, '5': 100, '6': 100, '7': 100, '8': 100, '9': 100, overall: 100}
  covered_items:
  - {id: exam-2-q02, hash: 80d91314d2a5229abcfdea26100a2e45034a2fbf30c1ce2b418a3aea4a8f6605, full_solve: true}
  - {id: exam-2-q11, hash: 50a4b392447a730fc73abae969e802426243f93b625c6dce2ea2b45a5bc447cc, full_solve: true}
  - {id: exam-2-q34, hash: 448d99a9336587f7d0b2eb94cfe68e8de212eff8e786acf98909e4ee2c249db2, full_solve: true}
  - {id: exam-2-q59, hash: b90ffe851765530ff6f8ba78b980eed3ca3682a35e6cb6cf244fae7e9fd3fd61, full_solve: true}
  findings: []
  report: reviews/exam-2/fable-r3.md
  pages: [68 rows from build/exam-2/pdf/pages.json]
```
