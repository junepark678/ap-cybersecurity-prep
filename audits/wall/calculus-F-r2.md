# Wall gate BCD0.2 (#353): Calculus draft spec, certifier F, round 2

- **Commit reviewed:** `a498913799170a697b969444befeb76971f1bc90`, the head of branch `bcd0-2-calculus-draft-fix` (PR #421). The file was read with `git show a4989137:specs/calculus/bc-draft.md`; the copy I measured hashes to the blob id below.
- **Scope:** `specs/calculus/bc-draft.md` only. `specs/calculus/bc-tech.md` was certified in round 1 and is unchanged (`git diff b7f16348 a4989137 -- specs/calculus/bc-tech.md` is empty).
- **Room:** ROOM-DIRTY-AUDIT, read-only. No product file was changed. This report is the only file written.
- **Independence:** I read no other certifier's branch or report. The two ids X1 and X2 are the other certifier's; I know them only from the one-line descriptions in my brief and checked the conditions those lines describe.
- **Verdict:** `specs/calculus/bc-draft.md` is **CERTIFIED** at this blob. All eight round-1 ids in my brief are closed. Two new non-blocking findings, F10 and F11, are in text the fix added.

## File under certification

The result applies to this blob only. Any change to the file reopens the gate for it.

| File | Git blob at `a4989137` | Lines | Result |
|---|---|---:|---|
| `specs/calculus/bc-draft.md` | `54380310be1122e945a44ec26451636cd002910e` | 154 | CERTIFIED |

The commit changes this one file (22 insertions, 16 deletions). The round-1 blob was `e120c2b5470675ebd4454f6cbedbb1e1ff866289` at `b7f16348`. The certified commit is on a PR branch, not yet on `main`; the blob id is what the result attaches to.

## References read

All were fetched again on 2026-12-21 into a scratch folder outside the repository. Nothing from them is stored in the repository.

| Key | Reference | Identity on the day |
|---|---|---|
| CED | AP Calculus AB and BC Course and Exam Description, the PDF at the URL the spec cites | 230 pages. Cover label "Effective Fall 2020". Copyright line on printed p. ii dated 2026. PDF created 2026-06-02, modified 2026-06-23. SHA-256 begins `fd571cdc252c24d3`, the same file as in round 1. |
| NOTICE | The two-page clarifications PDF linked from the "Clarifications and Exam Updates for 2026-27" box | SHA-256 begins `915d8bdfd3234810`, the same file as in round 1. Its p. 1 says the changes are for Fall 2026; its p. 2 lists the exam-information changes. |
| EXAM-AB, EXAM-BC | AP Central exam pages for Calculus AB and BC | Live pages with the 2026-27 box and the May 2027 format. |
| COURSE-AB, COURSE-BC | AP Central course pages for Calculus AB and BC | Live pages. |
| POLICY | AP Exams Calculator Policy page | Live page. |

CED page numbers are printed page numbers. From printed p. 1 on, the PDF page is the printed page plus 5.

## Method

1. I read the whole file at `a4989137` and the diff from `b7f16348`.
2. For each round-1 id I opened the lines that were changed and the reference page each one now cites.
3. I re-ran the two overlap measurements over the whole new blob against all seven references, and read by hand every changed sentence against its source page.
4. I re-checked the unchanged format values against the live exam pages and CED pp. 198–201.

### Limits

- The round-1 scripts were not kept, so the measurements come from a re-implementation with the same definitions. On the round-1 blob it counts 39 runs of 4 or more tokens against the CED where round 1 counted 36, and gives the same longest run (12). Counts below are comparable with each other, not exactly with round 1.
- The CED text came from `pdftotext -layout`. Runs inside multi-column tables may be under-counted.
- I searched the extracted CED text for a notice about the 2026 revision (see F10). Text that exists only as an image or an annotation would not be found that way.
- The live pages can change. Values are as fetched on 2026-12-21.
- I ran no test suite. Checks run are listed at the end.

## Ledger of round-1 findings

| Id | Round-1 finding | Status | Evidence at `a4989137` |
|---|---|---|---|
| F1 | Part score shares had no p. 198 citation and no identified revision | **Resolved** | Line 21–22 cites the "2026-revised CED, printed p. 198". Lines 141–143 say the revised CED supports the part weights and list p. 198. CED p. 198 carries 35%, 15%, 16.7% and 33.3% beside the May 2027 counts and timings. |
| F2 | Three common FRQs labelled unverified for May 2027 | **Resolved** | Lines 27–29 record the count as a verified May 2027 fact at printed p. 201. The sentence about the exam pages not confirming it is gone (old lines 26–29 and 139–140). CED p. 201 states it; the exam pages' 2026-27 box says the CED was updated for 2026-27. |
| X1 | Same as F2 (other certifier) | **Resolved** | Same lines as F2. |
| X2 | Provenance omitted pp. 198 and 200 (other certifier) | **Resolved** | Both pages are in the prose record (lines 142–143) and in the link list (line 153). p. 200 holds the MCQ practice ranges. |
| F3 | Accessibility paragraph attributed to "the Fall 2020 CED" | **Resolved** | Line 126 now attributes it to the CED's Fall 2026 clarifications, with the same correct page pair. NOTICE p. 2 records that paragraph as added. |
| F4 | Revision of the CED not identified | **Resolved** | Lines 139–140 and 153 record the cover label and the 2026 copyright year, and lines 141–143 call the file the revised CED. Both attributes are true of the file (cover; printed p. ii). A third identifier added in the same sentence points to the wrong place: see F10. |
| F8 | Unit and practice titles described as the spec's own labels | **Resolved** | Line 34–35 no longer calls them "concise scope labels" and says official titles are used. That is now true of the four practice names and the four unit names round 1 listed. The new sentence over-reaches for the other six unit names: see F11. |
| F9 | Unit 9 summary omitted topics 9.3 and 9.5 | **Resolved** | Lines 98–100 add parametric arc length and integration of vector-valued functions. Checked against the nine Unit 9 topic titles (CED pp. 166–174): every topic now falls under one of the listed items. |

Not in my brief's list, for completeness: F7 (two category lists kept in source order, non-blocking) is unchanged text at lines 23–27 and stands as recorded in round 1. F5 and F6 concern `bc-tech.md`.

## Fact check of the changed text

| # | Statement in the changed text | Our location | Reference location | Result |
|---:|---|---|---|---|
| 1 | Section I and Section II each carry 50%, cited to CED p. 198 | 21–22 | CED p. 198 gives the four part shares, which sum to 50 and 50. The exam pages state 50% per section directly. | PASS. The page supports it by addition, not by a printed 50%. |
| 2 | Section II Part A 16.7%, Part B 33.3% | 22–23 | CED p. 198 | PASS |
| 3 | Three of the six FRQs are common to AB and BC and within AB scope | 27–29 | CED p. 201 | PASS |
| 4 | That count is a verified May 2027 fact | 28–29 | CED p. 198 of the same file carries the May 2027 counts; EXAM pages' 2026-27 box says the CED was updated; NOTICE lists no change to that statement | PASS |
| 5 | Official unit and practice titles are used as identifiers | 34–35 | CED pp. 12, 199 and contents page | Practices: PASS, 4 of 4. Units: 4 of 10 are the official titles. See F11. |
| 6 | Unit 9 scope: seven listed items | 98–100 | CED pp. 166–174, topics 9.1–9.9 | PASS |
| 7 | Accessible technology for blind or visually impaired students; exam use needs an accommodation request; p. 198, PDF p. 203 | 126 | CED p. 198 (PDF p. 203) | PASS |
| 8 | That paragraph belongs to the Fall 2026 clarifications | 126 | NOTICE p. 2, Exam Overview, General | PASS |
| 9 | CED cover says effective Fall 2020; copyright is 2026 | 139–140, 153 | CED cover; printed p. ii | PASS |
| 10 | "the printed p. 2 notice describes Fall 2026 clarifications" | 140–141, 153 | CED printed p. 2 (PDF p. 7) | **Not found there.** See F10. |
| 11 | Revised CED supports part weights, practice ranges and common-FRQ count at pp. 198, 200, 201 | 141–143 | CED p. 198 (part weights), p. 200 (MCQ practice ranges), p. 201 (FRQ practice ranges and the common-question statement) | PASS |
| 12 | pp. 12, 59–64, 123–125, 136, 140, 159 support units, identifier levels, skill exclusions and BC-only topics | 143–144 | Same pages as round 1 | PASS, unchanged from round 1 |
| 13 | The 2026-27 notice covers the May 2027 format | 144–145 | EXAM pages' box; NOTICE p. 2 (the two multiple-choice parts) | PASS |
| 14 | Live exam pages do not establish the flow details | 145–146 | Searched EXAM-AB and EXAM-BC | PASS, as in round 1 |

Unchanged values re-checked on the day: 29, 13, 2 and 4 items; 62, 38, 30 and 60 minutes; 42 and 6 totals; 50% per section; May 10, 2027 (EXAM-AB, EXAM-BC); all ten unit-weight pairs (CED p. 199). All match lines 15–19, 39–48 and 114.

## Overlap measurements

### Longest shared token runs, whole file

Both sides lower-cased and split into word and number tokens; hyphens, dashes and Markdown punctuation separate tokens.

| Reference | Runs of 4+ tokens | Longest | What the longest runs are |
|---|---:|---:|---|
| CED | 39 | 9 | The CED's title, in our citation (lines 139, 153) |
| EXAM-AB, EXAM-BC | 10 each | 10 | The CED's title followed by "PDF" (lines 139, 153); the name of the 2026-27 box, 7 tokens (lines 135–136) |
| COURSE-AB, COURSE-BC | 12, 14 | 10 | Same titles; unit-table rows |
| POLICY | 5 | 9 | The CED's title |
| NOTICE | 5 | 9 | The CED's title |

The 12-token run of round 1 (title plus the edition label) is gone, because the citation was reworded.

Runs of 4 or more tokens that fall on changed lines (21–29, 34–35, 98–100, 126, 134–147, 153):

| Tokens | Our location | Our text | Class |
|---:|---|---|---|
| 10 | 139, 153 | the CED's title plus "PDF" | Citation of a document by its title |
| 7 | 135–136 | the name of the 2026-27 box, in quotation marks (unchanged text) | Citation of a notice by its heading |
| 4 | 126 | "blind or visually impaired" | Conventional phrase; same 4-token run as round 1 |
| 4 | 24 | four function-type names (unchanged text, re-wrapped) | Closed list, F7 of round 1 |
| 4 | 134 | "AB and BC exam" (unchanged text) | Name fragment |

**Longest run in running prose in the changed text, outside titles and citations:** 4 tokens (line 126). No changed sentence shares a run of 5 or more tokens with any reference. For the whole file the longest prose run is still 5 tokens (lines 76 and 91, unchanged from round 1).

No run of any length matches the CED's sample questions, scoring notes or instructional notes.

### Sentence tracking, changed sentences

Share of our content words (stop words removed) that appear in the same order in the reference sentence. "Two" is the best score against two consecutive reference sentences taken together.

| Our sentence | Location | Closest reference | One sentence | Two |
|---|---|---|---:|---:|
| Section shares with the p. 198 citation | 21–22 | EXAM pages format list | 0.14 | 0.21 |
| Common-FRQ statement | 27–29 | CED p. 201 | 0.20 | 0.24 |
| Titles used as identifiers | 34–35 | COURSE-BC | 0.18 | n/a |
| Unit 9 scope | 98–100 | CED Unit 9 overview page (a page of topic titles, not a sentence) | 0.60 against the whole page | n/a |
| Accommodations cell, first clause pair | 126 | CED p. 198; NOTICE p. 2 | 0.23; 0.23 | 0.32; 0.27 |
| Provenance sentences | 137–146 | POLICY, EXAM pages | 0.29 or below, except the six-word sentence on line 144–145 (0.50 on dates and the words "May 2027" alone) | n/a |

Reading:

- **Common-FRQ statement (27–29).** One clause states one fact that CED p. 201 states in one sentence. Our clause shares the count, the course letters, "common", "assess" and "course" with it. The only shared run of 3 tokens is the pair of course letters joined by "and". The rest of our sentence is our own record-keeping. Not a tracking paraphrase.
- **Unit 9 scope (98–100).** Round 1 measured 0.56 for the shorter version against a page of topic titles. The new version scores 0.60 against the unit's overview page. The shared words are topic nouns (the curve types, "arc", "motion", "area"). Our list groups nine topic titles into seven items and does not follow any one title: these lines share no run of 3 or more tokens with the CED. It keeps the unit's topic order, which is the natural order of a closed list. No finding.
- **Accommodations cell (126).** One sentence condensing two CED sentences, with a 4-token shared run. Round 1 measured 0.36 for the earlier wording; the new wording is no closer.

No changed sentence is a copy of a reference sentence, and no changed passage follows a source passage sentence by sentence.

### Assets, extracted text and prohibited files

- The commit touches one Markdown file. `specs/calculus/` at `a4989137` holds the two Markdown files and nothing else.
- The file contains no image, image link, embedded HTML, code block or data URI. Non-ASCII characters are en dashes, em dashes, one pair of curly quotes and one copyright sign (line 153).
- The file contains no question, worked example, scoring sample or screen description.

## New findings

Both are in text added by the fix. Neither fails an acceptance check. Line numbers are those of the blob above.

### F10 (non-blocking): `specs/calculus/bc-draft.md` lines 140–141 and 153

**The record places a notice about the Fall 2026 clarifications on the CED's printed p. 2. The CED has no such notice there.**

- In both places the phrase sits inside the description of the CED PDF, between its copyright year and its consulted page list, so a reader takes "printed p. 2" as a page of the CED.
- CED printed p. 2 (PDF p. 7) is front matter about the AP program. The extracted text of all 230 pages contains no occurrence of "clarif", "Fall 2026", "2026-27" or "2027". The only mark of the revision inside the file is the copyright year on printed p. ii, plus the revised content itself (p. 198).
- A document that does describe the Fall 2026 clarifications is NOTICE, a separate two-page PDF. Its p. 1 gives the Fall 2026 date and its p. 2 lists the exam-information changes. The record names that notice by the box heading (lines 135–136) but does not give its URL in the link list.
- Why this does not block: the revision is still identified by two attributes that are true and checkable (cover label, 2026 copyright year) and by the consultation date, and every numerical rule's page citation resolves (fact rows 1, 2, 11, 12). No value in the file depends on this pointer. Round 1 treated a wrong edition attribution with a correct page (F3) the same way.
- What to correct at the next change to the file: say which document and which page carry the description of the Fall 2026 clarifications.

### F11 (non-blocking): `specs/calculus/bc-draft.md` lines 34–35, with rows 40–44 and 47

**The sentence says official unit titles are used. Six of the ten unit names in the table are not the official titles.**

- Units 1, 7, 8 and 10 carry the CED's titles. The four practice names (lines 58–61) are the CED's names.
- Units 2, 4 and 5 carry labels written for this spec. Units 3, 6 and 9 carry shortened or rearranged forms of the official titles. The CED itself prints two different titles for Units 2 and 5 (contents page and p. 199); our labels match neither.
- For the wall this is the safe direction: fewer source titles are reused than the sentence claims. The cost is accuracy. A clean-room reader is told that all ten are official names.
- This is the mirror of round-1 F8, which is closed because the names it listed are now correctly described.

### Observations, no id

- Line 21–22 cites CED p. 198 for the 50% section shares. That page prints the four part shares, not a 50% figure. The exam pages print 50% for each section. The citation holds by addition (fact row 1).
- Lines 3–4 still say the file is not independently certified. That text is part of the certified blob. Editing it changes the blob and reopens the gate.

## Result by acceptance check

| Check | `bc-draft.md` at `54380310` |
|---|---|
| 1. No imported wording, assets, images, extracted text or prohibited files | Pass. Longest prose run in changed text 4 tokens; in the whole file 5 tokens. Highest sentence share in changed text 0.32 over two source sentences. Round-1 note F7 stands. |
| 2. Every numerical rule has a dated source edition in the provenance record | Pass. Part shares, practice ranges and the common-FRQ count are tied to the 2026-revised CED at pp. 198, 200 and 201; counts and timings to the live exam pages and the 2026-27 notice; unit weights to the course pages. Note F10. |
| 3. Verified facts separated from practice assumptions; conflicting editions resolved explicitly | Pass. The common-FRQ count is recorded as verified. The only difference between printings that the references show (multiple-choice counts and timings) is attributed to the 2026-27 notice. The five flow rows remain open decisions. |
| 4. No unresolved format conflict that would mislead drafting or engineering | Pass. No wrong value in the 14 changed statements or the re-checked unchanged values. Note F11. |

## Result

| File | Blob | Result | Blocking | Non-blocking |
|---|---|---|---|---|
| `specs/calculus/bc-draft.md` | `54380310be1122e945a44ec26451636cd002910e` | **CERTIFIED** | none | F10, F11 (new); F7 (carried from round 1) |

## Checks run

- `git diff --check`: clean.
- `uv run apcy guard`: "Clean-room guard passed".
- The full test suite was not run.
