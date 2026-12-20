# Wall gate SD0.2 (#366): digital SAT specification, certifier F, round 2

- **Commit reviewed:** `8650016bb97de512d8ca597c4ac1a97058b438b0`, the head of branch `sd0-2-sat-spec-fix` (PR #422). Files were read with `git show 8650016b:<path>`. The change under review is `git diff 46175032 8650016b -- specs/sat/`.
- **Room:** ROOM-DIRTY-AUDIT, read-only. No spec file was changed. This report is the only file written.
- **Reference inputs read:** the College Board *Assessment Framework for the Digital SAT Suite* PDF and the seven official pages listed in `specs/sat/sources.md`, all fetched again on 2026-12-21. The PDF has the same SHA-256 as in round 1 (`e1238b78…9549b`), so it is the same edition: version 4, September 2026. Nothing else was read. I did not read `audit/366-astra` or the other certifier's report. I know ids X1 to X3 only from the orchestrator's summary.
- **Result:** all four changed files CERTIFIED. `README.md` is unchanged and its round-1 certification stands. No blocking finding. Three new non-blocking findings (F12 to F14).

| File | Blob at `46175032` | Blob at `8650016b` | Lines | Result |
|---|---|---|---:|---|
| `specs/sat/README.md` | `ae8e716ad9a2819be3acf1ccc2cd8bf40e31fe82` | `ae8e716ad9a2819be3acf1ccc2cd8bf40e31fe82` (unchanged) | 18 | CERTIFIED in round 1; blob unchanged |
| `specs/sat/blueprint.md` | `82c43957…` | `8bbf0180858a9112ac172eeababe0157325a6b39` | 91 | CERTIFIED (F13 open, non-blocking) |
| `specs/sat/calculator.md` | `4b1466ad…` | `ae48b8033529e726ac40fcf68cf86910a5f50346` | 61 | CERTIFIED |
| `specs/sat/responses-and-scoring.md` | `829cfeb9…` | `f54e18f244f3e90d8e71aab41740cc71630d77db` | 73 | CERTIFIED (F14 open, non-blocking) |
| `specs/sat/sources.md` | `cc4fb3ff…` | `5acca2441925a40d538cf8c548217cf1f7d03ad9` | 46 | CERTIFIED (F12 open, non-blocking) |

A certification holds only for the blob listed. `specs/sat/` holds these five files and nothing else at the reviewed commit.

## 1. Scope and method

Round 2 covers the changed text only. Unchanged text keeps its round-1 result, and nothing is raised on it here.

1. **Ledger.** Each round-1 id was checked against the new text and the references (section 2).
2. **Facts.** Every changed statement of fact, every changed locator and every example row was checked against the page it rests on (section 3). The six example entries were counted with `len()` and the two decimal forms were recomputed.
3. **Longest shared runs.** Same tokens as round 1: lower-case words, punctuation and link targets dropped, a hyphenated term counted as one token. Each new blob was compared with every PDF page, with Appendix D pages 204 and 205, and with the seven web pages. The round-1 blobs give the round-1 token counts under this script (712, 390, 457, 497), so the two rounds are comparable.
4. **Sentence tracking.** Each changed sentence was paired with its closest reference sentence, with number words mapped to digits, hyphens split and the percent sign counted as a token. "In order" is the longest common subsequence.
5. **Assets.** The four files were searched again for image links, HTML, code blocks, product names and trademark symbols.

### Limits

- Web pages were read as served HTML without running scripts.
- Framework pages 204 and 205 are images with no text layer. I read them by eye and typed their text into a scratch file outside the repository to measure it. Page 206 was not typed again, because no changed text concerns the reference sheet.
- I did not run the test suite. Section 7 lists the two checks I ran.

## 2. Ledger of round-1 ids

"BP" is `blueprint.md`, "R&S" is `responses-and-scoring.md`, "CALC" is `calculator.md`, "SRC" is `sources.md`, "FW" is the Framework PDF. Line numbers are those at `8650016b`.

| Id | Round-1 subject | Status | What I found at `8650016b` |
|---|---|---|---|
| F1 (= X1) | R&S: comparison rule contradicted the verified rule and the examples | **RESOLVED** | The four places now agree. Lines 23 to 25: a long decimal is entered cut or rounded, with no item instruction needed. Lines 32 to 34: both forms accepted, the shorter one rejected. Lines 51 to 54: authors store the exact value and any fraction form, and the grader derives the cut and rounded entries. Lines 71 to 73: the grader accepts them whether or not the item asks for rounding. The file now says who produces the forms. See F14 for one loose word. |
| F2 | R&S: lines 10 to 15 stayed close to two source passages | **RESOLVED** | Rephrased, as ruled. The entry-limit rule (line 16) now keeps 5 of 13 tokens in order with the direction on FW p. 205 and shares no run of three; it was 12 of 26 with a run of seven. The format-split sentence (lines 11 to 12) no longer shares "approximately" or "the remainder"; the 11 of 16 tokens still in order are the number, the section name, the two format names and three function words. Lines 13 to 14 are unchanged and measure as in round 1 (5 of 9 and 6 of 17). |
| F3 | R&S: "official visual grid" | **RESOLVED** | Lines 66 to 67 now say "official entry field and its answer preview". FW p. 28 describes exactly that: one field and a preview of the typed entry. |
| F4 | R&S: two example rows did not test their case | **RESOLVED** | Rows 32 to 34 now share one answer, 4.37682. Cut gives `4.376`, rounded gives `4.377`, so the two rows differ. `4.37` is a long decimal entered with fewer digits than fit, and is rejected. |
| F5 | R&S: "spaces" presented as verified | **RESOLVED** | Lines 21 to 22 say the directions are silent on spaces and label the rejection a local assumption. That matches FW p. 205. |
| F6 | BP: two sources differ on Advanced Math skills | **RESOLVED** | Lines 58 to 61 record the difference (four on the page, three in the Framework) and say the page governs. Both counts are right: Content Domains page, and FW Table 16, p. 75. The two smaller points (a spelling in line 47, parentheses in line 52) are unchanged and I do not raise them again. |
| F7 | BP: routing described as wholly unknown | **RESOLVED** | Lines 22 to 24 now give what FW p. 12 states in general terms, and keep the numeric threshold deferred to #371. |
| F8 | BP: the break sentence | **RESOLVED** | Rephrased, as ruled. Line 19 now keeps 4 of 16 tokens in order with the structure-page sentence; the only shared run is the number with its article. |
| F9 (= X2) | CALC: pointer promised an effective date | **RESOLVED** | Lines 5 to 6 now point to the policy source only. This agrees with SRC lines 15 and 28 to 29. |
| F10 | SRC: two "Used for" cells claimed more than the pages hold | **RESOLVED** | Line 13 limits the Math page to its title and one line. Line 14 limits the Student-Produced Responses page to the response format and sends entry rules to FW p. 205. Both match the pages as served. |
| F11 | SRC: four incomplete locators | **RESOLVED** | Tables 8 and 15 now carry their continuation pages (43, 70). The word-count method cites §2.3.10, p. 40 and §3.1.8, p. 45. Calculator options cite §2.2.7.2, p. 23. Page 29 is now in the record. All were checked and are right, except that the page-29 entry carries the wrong section number: see F12. |
| X1 | same as F1 | **RESOLVED** | See F1. |
| X2 | same as F9 | **RESOLVED** | See F9. |
| X3 | four-option format only implied | **RESOLVED** | BP lines 31 to 33 and R&S lines 10 to 11 now state it for both sections. FW Table 7, p. 37; Table 8, p. 43; Table 15, p. 70; p. 204. See F13 for the wording of BP line 31. |

Round-1 editorial notes E1 to E4 concern unchanged text and are not reopened.

## 3. Facts in the changed text

| # | Statement | Our location | Reference pointer | Result |
|---|---|---|---|---|
| 1 | 10-minute break between sections | BP 19 | Structure page, paragraph 2 | PASS |
| 2 | Each module timed separately | BP 19 to 20 | FW §2.3.1, p. 37; p. 204 | PASS |
| 3 | First module mixes difficulty; second is of higher or lower average difficulty by performance | BP 20 to 21 | FW §2.3.1, p. 37; p. 11 | PASS |
| 4 | Break point near the median section scores; about half of test takers on each path | BP 22 to 23 | FW §2.2.3, p. 12 | PASS |
| 5 | No numeric threshold is public; local rule deferred to #371 | BP 23 to 24 | FW p. 12 gives no number; BP 77 | PASS |
| 6 | Reading and Writing questions have four options | BP 31; R&S 10 | FW pp. 37, 43, 50, 204 | PASS |
| 7 | Math: discrete; multiple choice with four options, the rest SPR | BP 31 to 33; R&S 10 to 12 | FW pp. 37, 70 | PASS |
| 8 | About 75% of Math is multiple choice | R&S 11 | FW pp. 37, 70 | PASS |
| 9 | Four Advanced Math skills on the page, three testing points in the Framework | BP 58 to 59 | Content Domains page; FW Table 16, p. 75 | PASS |
| 10 | Limit of five characters, six with a leading minus sign | R&S 16 | FW p. 205; also p. 119 | PASS |
| 11 | Decimal point, minus sign and slash count as characters | R&S 17 | FW p. 205 states the sign. The point follows from the page's five-character entries. No listed reference states the slash outright; it follows from a limit set in characters, from the direction on a fraction that does not fit, and from FW p. 21, which calls the slash a character. | PASS by inference, as for the decimal point in round 1 |
| 12 | Integer, decimal or fraction; no mixed numbers, commas or percent signs | R&S 18 to 19 | FW p. 205 | PASS |
| 13 | A fraction must fit; equivalent values accepted | R&S 20 | FW p. 205 | PASS |
| 14 | Directions say nothing about spaces | R&S 21 to 22 | FW p. 205 | PASS |
| 15 | No item instruction needed for the cut or rounded form | R&S 24 to 25 | FW p. 205; p. 119 | PASS |
| 16 | Official control is one entry field with a preview | R&S 66 to 67 | FW p. 28; p. 21 | PASS |
| 17 | Table 8 on pp. 42 to 43; Table 15 on pp. 69 to 70 | SRC 10 | FW | PASS |
| 18 | §3.4 on p. 49, §4.3 on p. 74, Appendix B on pp. 181 to 194 | SRC 10 | FW (regrouped, values as in round 1) | PASS |
| 19 | §2.2.7.2 on p. 23: calculator options | SRC 10 | FW p. 23 | PASS |
| 20 | §2.2.9 on p. 29: score-report information | SRC 10 | The §2.2.9 heading is on p. 31. Page 29 belongs to §2.2.8.1 and §2.2.8.2. | **FAIL: F12** |
| 21 | §2.3.10 on p. 40, §3.1.8 on p. 45: word-count method | SRC 10 | FW pp. 40, 45 | PASS |
| 22 | Math page holds a title and one overview line | SRC 13 | Math page as served | PASS |
| 23 | Student-Produced Responses page states no limit, notation or rounding rule | SRC 14 | Page as served: one paragraph of four sentences | PASS |
| 24 | Policy source recorded in `sources.md` | CALC 5 to 6 | SRC 15, 28 to 29 | PASS |

### SPR examples, R&S lines 31 to 36

All six entries were counted again.

| Line | Case | Answer | Entry | Stated | Counted | Stated result | Check | Result |
|---:|---|---|---|---:|---:|---|---|---|
| 31 | Fraction | 3/8 | `3/8` | 3 | 3 | accepted | fits; exact | PASS |
| 32 | Truncated decimal | 4.37682 | `4.376` | 5 | 5 | accepted | 4.37682 cut to three places is 4.376 | PASS |
| 33 | Rounded decimal | 4.37682 | `4.377` | 5 | 5 | accepted | 4.37682 rounded to three places is 4.377 | PASS |
| 34 | Too-short decimal | 4.37682 | `4.37` | 4 | 4 | rejected | one more digit fits, so the field is not filled | PASS |
| 35 | Mixed number | 1.5 | `1 1/2` | 5 | 5 | rejected | mixed number; the space counts | PASS |
| 36 | Negative answer | -12.34 | `-12.34` | 6 | 6 | accepted | fits the limit for a leading minus sign | PASS |

None of 4.37682, 4.376, 4.377 or 4.37 occurs in the Framework text, in Appendix D or on any of the seven pages. The source's own examples use other values, and its table has three rows of three columns against our six rows of five.

**Totals:** 24 fact rows, 23 pass and one fails (F12). Six example rows, all pass.

## 4. Wording overlap

### 4.1 Longest shared runs, whole file

| File | Tokens (round 1) | Tokens (round 2) | Runs of 4 or more | Longest | Longest on a changed line |
|---|---:|---:|---:|---:|---|
| `blueprint.md` | 712 | 796 | 29 | 9, the M-PDA-03 label (unchanged) | 5 |
| `calculator.md` | 390 | 387 | 7 | 5, the CAS term (unchanged) | none of 3 or more |
| `responses-and-scoring.md` | 457 | 482 | 6 | 6, the score-sum statement (unchanged) | 3 |
| `sources.md` | 497 | 534 | 8 | 11, title plus edition in the citation (unchanged cells) | 3 outside the citation |

### 4.2 Runs that touch changed lines

Every run of four or more, and every run of three that is not a bare section name.

| File and line | Run (our text) | Tokens | Reference | Class |
|---|---|---:|---|---|
| SRC 10 | Framework title + "Version 4, September 2026" | 11 | FW title page | **Citation.** These two cells are unchanged; only the third cell of the row changed. |
| BP 21 | "higher or lower average difficulty" | 5 | FW §2.3.1, p. 37 | Prose: a technical phrase. Round 1 had a five-token phrase of the same kind in this sentence. |
| BP 31 | "Reading and Writing questions" | 4 | FW, many pages | **Label**: section name plus one noun. See F13. |
| BP 31 | "four-option multiple choice" | 4 with hyphens split | FW Tables 7, 8, 15; pp. 45, 50 | **Label**: the format name used in the tables. See F13. |
| BP 33 | "student-produced response (SPR)" | 3 | FW, many pages | **Label**: format name with its abbreviation |
| BP 23 | "roughly half of" | 3 | FW p. 12 | Prose |
| BP 23 | "of test takers" | 3 | FW, six pages | Prose: ordinary phrase |
| BP 19 | "each module has" | 3 | FW p. 204 | Prose: ordinary phrase |
| BP 20, 21 | "the first module"; "the second module" | 3 each | FW, many pages | Prose: names of the two stages |
| BP 58, 59 | "Advanced Math skills"; "the testing points" | 3 each | FW pp. 141, 116 | Domain name plus noun; a Framework term |
| R&S 11 | "75% of" | 3 with the sign as a token | Student-Produced Responses page | A number |
| R&S 11 | "are multiple choice" | 3 | Structure page | Format name plus verb |

No other run of three or more on a changed line is anything but a section name or three function words.

**Separating labels and citations from prose:** on the changed lines the longest run of prose is five tokens (BP 21). Runs made of official labels reach four tokens. The only longer run is the citation in SRC 10. The author's self-check in SRC lines 39 to 45 is unchanged and still holds for the labels it names.

**No sentence is copied.** No changed sentence equals a reference sentence.

### 4.3 Changed sentences closest to a source sentence

| Our text | Our tokens | In order with the source | Shared runs of 3 or more | Reference | Round-1 value |
|---|---:|---:|---|---|---|
| BP 31: "Reading and Writing questions use four-option multiple choice." | 9 | 8 | two of 4 | FW p. 50, first sentence on the page (§3.4); a near twin at p. 45 | new sentence; see F13 |
| R&S 11 to 12: "About 75% of Math items are multiple choice; the rest use student-produced responses (SPR)." | 16 | 11 | one of 3 | Student-Produced Responses page, sentence 1; FW p. 39 | 11 of 16, two of 3 |
| BP 20 to 21: "The first module includes varied difficulty; its results determine … average difficulty." | 20 | 10 | one of 5, one of 3 | FW §2.3.1, p. 37 | 10 of 23, one of 3 |
| BP 22 to 23: "Public framework information places the route split … to each path." | 22 | 11 against two source sentences taken together; 5 and 6 against each alone | one of 3 | FW p. 12 | new sentence |
| BP 31 to 33: "Math questions are discrete; … (SPR)." | 21 | 10 | one of 4 (the SPR label) | FW p. 39 | new sentence |
| R&S 16: "Limit: five characters, or six when the entry begins with a minus sign." | 13 | 5 | none | FW p. 205, second SPR direction | 12 of 26, one of 7 and one of 4 |
| R&S 16 to 17 taken together | 24 | 5 | none | same | same |
| BP 19 to 20: "The sections are separated by a 10-minute pause, and each module has a separate timer." | 16 | 4 | one of 3 | Structure page, paragraph 2 | 7 of 8, one of 7 |
| R&S 10 to 11: "Reading and Writing items and Math multiple-choice items each have four options." | 13 | 4 | none | FW p. 28 | new sentence |
| R&S 18 to 19: "Use an integer, decimal, or fraction; … are disallowed." | 14 | 1 | none | FW p. 205, sixth SPR direction | not listed |
| R&S 66 to 67 | 24 | 3 | none | FW p. 28 | not listed |

All other changed sentences score lower. The sentences in R&S lines 21 to 25, 51 to 54 and 71 to 73, BP lines 58 to 61, CALC lines 5 to 6 and SRC lines 13 to 14 have no close reference sentence.

Two readings of the table:

- **R&S 11 to 12.** The in-order count did not fall, but what is shared changed. In round 1 the sentence shared the source's opening adverb and its joining clause. Now the eleven tokens are "75", the percent sign, "Math", "multiple choice", "student-produced", "SPR", and "of", "the", "use". That is the fact's own vocabulary. I count F2 as resolved on this sentence.
- **BP 22 to 23.** One of our sentences draws on two source sentences. It keeps their order (location first, share second), which is the order of the facts. It shares one run of three and the terms "median", "section scores" and "test takers". The verbs and the framing are ours. I do not count it as tracking.

### 4.4 Order of the response rules

FW p. 205 gives six SPR directions in this order: several answers, limit, long fraction, long decimal, mixed number, symbols. R&S lines 13 to 25 now give: several answers, limit, what counts, accepted forms with mixed numbers and symbols, fraction fit with equivalents, spaces, long decimal. The first two positions match, as in round 1. The rest are reordered, and three of our seven statements have no direction behind them. The block does not follow the directions sentence by sentence.

### 4.5 Assets, extracted text, prohibited files

- No image link, HTML tag, embedded data, code block or script occurs in any of the four changed files.
- No third-party product name or trademark symbol occurs in them. The changed text in `sources.md` line 10 cites the Framework's calculator section without naming the vendor that section names.
- The tree at `8650016b` holds no PDF or image that belongs to the SAT references.
- No sample question, passage, answer choice, direction or example value from the Framework was added.

## 5. New findings

### F12. Non-blocking. `specs/sat/sources.md` line 10

The row now reads "§2.2.9 (p. 29): score-report information". The section and the page do not go together.

- The §2.2.9 heading is on printed p. 31. That section describes the score report and how students get it.
- Printed p. 29 belongs to §2.2.8.1 (which starts on p. 28) and §2.2.8.2. Its text is the scoring model: scoring depends on more than a count of correct answers.

Round-1 F11 asked for the page behind R&S lines 44 to 45, and named §2.2.8.1, p. 29. The page was added correctly. The section number and the label were not. A reader who goes by page finds the right text. A reader who goes by section number lands on p. 31 and finds nothing about the scoring model. If the entry was instead meant to support the domain-reporting statement in R&S lines 46 to 47, then the page is wrong, and that statement already rests on the Scores page in line 16.

I rate this non-blocking. The statement it supports has no number in it, the edition is right, and the page is right. A fix would read "§2.2.8.1 (pp. 28–29): scores and scoring model". Any change gives `sources.md` a new blob and reopens the gate for that file.

### F13. Non-blocking. `specs/sat/blueprint.md` line 31

"Reading and Writing questions use four-option multiple choice." Eight of the sentence's nine tokens appear in the same order at the start of a sentence on FW p. 50; only the verb differs. The source sentence continues for ten more tokens that ours does not follow.

The eight tokens are two official labels: the section name with the noun "questions", and the format name as it stands in Tables 7 and 8. Neither run is longer than four tokens, which is within what the UI gate accepted and shorter than the run that F8 was listed for. The sentence states one fact and copies no source sentence. R&S line 10 states the same fact with other words ("items", "each have four options"), so a different wording is available.

I rate this non-blocking. It is the closest pair in the changed text, and it is of the same kind as F8, where the ruling was to rephrase. I list it so the judge can apply that ruling or let it stand.

### F14. Non-blocking. `specs/sat/responses-and-scoring.md` lines 71 to 73

Two points on one item.

- **A loose word.** The item says the grader accepts "any fitting truncated or rounded decimal representation". Read alone, "fitting" admits `4.37`: it is a truncation and it fits the field. Line 34 rejects exactly that entry, and lines 23 to 24 say to enter as many digits as fit. The example and the verified rule settle the case, so two implementers who read the whole file will build the same grader. A word such as "field-filling" would remove the doubt.
- **Placement.** The item states a decision, and repeats the assumption in lines 51 to 54, but it stands under "Unresolved implementation questions". Nothing in it is unresolved.

Neither point restores the conflict of F1.

### Editorial observations

These fail no check.

| Id | Location | Observation |
|---|---|---|
| E5 | `blueprint.md` 19 | The break is called a "pause" here and a "break" in `calculator.md` line 51 and `sources.md` line 9. The fact is the same. |
| E6 | `blueprint.md` 32 | "its multiple-choice items" refers back to "Math questions"; the pronoun does not agree. |
| E7 | `blueprint.md` 59 to 60 | "so its IDs match that page" reads as if the page carried ids. Line 40 already says the ids are local. The sense is one local id per skill the page lists. |
| E8 | `sources.md` 14 | The cell says "SPR response format only". The page also gives the format split and the several-answers rule. Both are in the Framework (pp. 37, 70, 205), so no statement is left without a source. |

## 6. Acceptance checks per changed file

| Check | `blueprint.md` | `calculator.md` | `responses-and-scoring.md` | `sources.md` |
|---|---|---|---|---|
| 1. No imported wording, assets, images, extracted text or prohibited files | Pass; F13 for ruling | Pass | Pass | Pass |
| 2. Every numerical rule has a dated edition in the record | Pass | No numerical rules | Pass | Pass |
| 3. Facts separated from assumptions; conflicting editions resolved | Pass | Pass | Pass; F14 placement | Pass |
| 4. No unresolved conflict that would mislead drafting or engineering | Pass | Pass | Pass; F14 wording | Pass; F12 |

## 7. Result

| File | Blob at `8650016b` | Result |
|---|---|---|
| `specs/sat/blueprint.md` | `8bbf0180858a9112ac172eeababe0157325a6b39` | CERTIFIED |
| `specs/sat/calculator.md` | `ae48b8033529e726ac40fcf68cf86910a5f50346` | CERTIFIED |
| `specs/sat/responses-and-scoring.md` | `f54e18f244f3e90d8e71aab41740cc71630d77db` | CERTIFIED |
| `specs/sat/sources.md` | `5acca2441925a40d538cf8c548217cf1f7d03ad9` | CERTIFIED |
| `specs/sat/README.md` | `ae8e716ad9a2819be3acf1ccc2cd8bf40e31fe82` | Unchanged; certified in round 1 |

BLOCKING: none.
RESOLVED: F1 to F11, X1 to X3.
OPEN NOTES: F12, F13, F14, non-blocking; editorial E1 to E8.

A change to any certified file reopens the gate for that file under the protocol.

### Checks run

Both were run on branch `fable-366-r2`, which starts at `origin/audit/366-fable`, with this report as the only change.

| Command | Result |
|---|---|
| `git diff --check` | no output, exit 0 |
| `uv run apcy guard` | "Clean-room guard passed", exit 0 |

The full suite was not run.
