# Fable's confirmation of `audits/SUMMARY.md` for rc-2 (#104)

**Verdict: CONFIRM WITH CORRECTIONS.**

Room: ROOM-DIRTY-AUDIT, read-only. Auditor: Fable, the author of the eight `fable-*` reports under `audits/` and of the #331 re-check section. I did not read the other auditor's confirmation. No reference material was reopened; every check below uses the repository, the reports, and the GitHub issues and comments.

## What was checked

| Item | Value |
|---|---|
| Summary checked | `audits/SUMMARY.md` at `be62f0d5c201bc2c09d623bbf9f3db913bb2f20e` (`origin/audit/summary`), 510 lines |
| My reports | `audits/code/fable-rc1.md`, `audits/code/fable-rc2.md`, `audits/visual/fable-rc1.md`, `audits/visual/fable-rc2.md`, `audits/text/fable-rc1.md`, `audits/text/fable-rc2.md` (with its #331 re-check section), `audits/questions/fable-rc1.md`, `audits/questions/fable-rc2.md` |
| Link targets | The reports at `a065e9ed1fee240c9d49707c9c7f79b724c4c985`, and `audits/text/fable-rc2.md` at `33fc1567bcdfc870977058d11162267d3eee3ba9` |
| Rulings read | Every issue comment the summary links (19), and the body of #317 |
| Date | 2026-12-20 |

Seven of my eight reports are byte-identical at `a065e9ed` and at the summary's commit. `audits/text/fable-rc2.md` differs only by the 196 lines of the #331 re-check appended after line 417, and equals its copy at `33fc1567`. Line numbers before 418 are therefore the same at every commit the summary links.

## Result

- **Counts.** Every count the summary gives for my reports is correct: all four audits at `rc-1` and at `rc-2`, the #331 re-check, the class counts, the checklist row counts and the changed-row counts.
- **Finding rows.** Every finding id, severity and class the summary gives for my reports is correct. Three location or description cells need a correction (rows 5, 6 and 15 below).
- **Links.** The summary has 135 links into my reports and my batch review. All 135 land on the line they claim.
- **Outcomes.** Every "Changed", "Resolved", "Partly resolved", "Follow-up" and "Accepted as is" the summary gives for a finding of mine matches my `rc-2` report or the linked ruling, except a detail in one outcome cell (row 7), the outcome for one note (row 8) and the wording of one reason (row 9).
- **Quotations.** The one direct quotation from my reports (summary line 334) is exact.
- **Corrections.** I found 19 inaccuracies. None changes a count, a severity, a blocking status or the outcome of a blocking or should-review finding. Five matter more than the others because they widen or narrow what my reports say: rows 3, 8, 13, 15 and 18.

## Inaccuracies

"Summary line" is the line of `audits/SUMMARY.md` at `be62f0d5`. Report lines are as linked by the summary.

| # | Summary line | What the summary says | What my report says | Correction |
|--:|---|---|---|---|
| 1 | 30 (§1.1, #100 method) | "Every pair above the threshold read and given a verdict." | `code/fable-rc1.md` L298: for the first three projects I read both sides of every matched run in all 172 pairs. L1085–1093 and L2345: for the four supplement projects all 850 pairs have a verdict, but the 9,429 runs were not each read singly, and the short runs were classed by rule from their token content. | "Every pair above the threshold given a verdict. In the supplement the short runs were classed by rule, not each read." |
| 2 | 37 (§1.2) | "The `rc-2` reports record the audited `HEAD` before and after and found it unchanged." | True of my code, visual and text reports. `questions/fable-rc2.md` L19 records `HEAD` before the audit and states that the only change to the branch is the report commit. It gives no separate "after" value. | Say that the questions report records `HEAD` before the audit and that only the report commit was added. |
| 3 | 90 (§2.1, accepted, C01) | The two remaining pairs are "the format's fixed signature and end chunk and a rows-and-columns loop". | `code/fable-rc2.md` L274–283 and L204: the signature is spelled differently on the two sides and is not shared. What is still shared is the header chunk's fixed 13-byte layout and the closing empty chunk, plus a rows-and-columns loop. | Replace "fixed signature" with "fixed header-chunk layout". The linked #325 comment has the same slip. |
| 4 | 126 (§2.2, "Also in the delta") | "Four sentences reworded under #325 were checked here too. Fable classes four as original and one (`completionSaved`) generic." | `visual/fable-rc2.md` L20–21 and section 2: five strings changed, the caption and the four #325 sentences. Four of the five are original and one is generic. Of the four #325 sentences, three are original and one is generic. | "Of the five changed strings, Fable classes four as original and one (`completionSaved`) generic." |
| 5 | 171 (§2.3, S-04 row) | Location: "`unit-3.md:87` (scanner); `unit-3.yaml:103`". | `text/fable-rc1.md` L1458: S-04 names the guide sentence only. The index line was added by #317 and is re-checked at `text/fable-rc2.md` L150. | Mark `unit-3.yaml:103` as added by #317. |
| 6 | 177 (§2.3, S-09 row) | Location: "43 index `paraphrase:` lines". | `text/fable-rc1.md` L1001–1059: S-09 is the 53 lines of section 3.2. 43 is the number of index lines #317 filed, from both audits, and is what `text/fable-rc2.md` L391 re-checks. | "53 index `paraphrase:` lines in the report; 43 lines filed in #317." |
| 7 | 185 (§2.3, S-14 row) | "one more place is in #331". | `text/fable-rc2.md` L365 (`fable-rc2-A05`): two places, a runnable block in the crypto sheet and an exhibit in the log sheet. The summary's own A05 row (line 203) lists both. | "two more places are in #331". |
| 8 | 191 and 262 (§2.3, notes) | "Fable's notes (N-01 to N-12) are accepted as is". | `text/fable-rc2.md` L159 and L399–400: one of the four phrases in N-04, the two-category phrase at `unit-5.yaml:543` and `unit-5.md:762`, was filed in #317 (as Astra W11), changed, and is resolved. My status table reads "N-01 to N-12 other than N-04". | "N-01 to N-12 are accepted as is, except the two-category phrase of N-04, which was changed in #317 and is resolved." |
| 9 | 202 (§2.3, A04 row) | "the wording and selection are now ours". | The linked ruling says "The wording and the table's selection are now ours." `text/fable-rc2.md` L364: the finding is about selection, not wording. The last table row keeps one of the statement's provisions, and a new paragraph at `unit-3.md:145` names three more. | Quote the ruling as written ("the table's selection"), as line 264 does. See also the rulings section below. |
| 10 | 219 and 357 (§2.3, §3.1) | "the eight paths that #331 changed". | `text/fable-rc2.md` L602: the same commit also changed `tests/test_reference_crypto_logs.py`. `git diff --name-only f107890f 8de68421` lists nine paths. | "the eight paths under `study/` and `specs/` that #331 changed". |
| 11 | 237 (§2.3, "Where the two disagree") | "Fable rates seven resolved and two as notes." | `text/fable-rc2.md` L474–495: of the nine lines, seven are "resolved", one is "partly resolved" (`unit-5.yaml:640`) and one is "new: note" (`unit-1.yaml:103`); both of the last two are in note A12. Two of the seven resolved lines (`unit-2.yaml:546`, `unit-1.yaml:285`) also carry residue recorded in note A13. | "Fable rates seven resolved (two of them with residue in note A13), one partly resolved and one as a new note (both in A12)." |
| 12 | 243 (§2.3) | "Fable's A12 gives the measurements for that choice" (on the nine lines). | A12 (L582) measures five lines. Only two of them are among the nine. The per-line table in R.3 (L472–495) gives the measurements for all nine. | Point to the R.3 table, L472. |
| 13 | 253 (§2.3, "What `rc-2` did to shipped text") | "In the shipped study text, Fable counts one run of six or more words outside terms and commands". The index sentence is worded the same way. | `text/fable-rc2.md` L25–31: both counts are for the changed lines only. The re-audit did not re-measure unchanged text (L404–406). Runs that `rc-1` accepted on unchanged lines are not in these counts. | Add "on the changed lines" to both sentences. |
| 14 | 263 (§2.3, accepted) | Fable's #331 notes A12 to A14 are accepted for the "Reasons above". | The reasons are given for the nine lines in Astra's findings. Three A12 lines (`unit-2.yaml:250`, `unit-3.yaml:286`, `unit-3.yaml:40`) and one A13 line (`unit-4.yaml:213`) are not among the nine. | Say that these four lines are accepted without a reason specific to them. See also the rulings section. |
| 15 | 302 and 340 (§2.4, F-03) | "Exam 1 FRQ Parts C to E (step order)". | `questions/fable-rc1.md` L312: F-03 is a part-by-part correspondence. Parts C, D and E sit at the sample's letters, with its topics, its point counts and its order of steps (10 of 14 points), and the listing is the fifth source as in the sample. | "Exam 1 FRQ Parts C to E (same letters, topics, point counts and step order as the sample)". |
| 16 | 331 (§2.4, Exam 5 Part A) | "two steps of the old chain are held in one point". | `questions/fable-rc2.md` L92: "two sample steps are held in one point". | Use "two of the sample's steps". |
| 17 | 471 (§4.3, #101 Fable `rc-1`) | "two reference captures are small and from the reference's other exam family"; "one clone's source was not read". | `visual/fable-rc1.md` L794: three captures, covering S4 and S5, S6 and S10, are small, and two of those are from the other exam family. L800: only that clone's 11 icon files were available, and its commit was not checked against a clone. | "three reference captures are small, two of them from the reference's other exam family"; "only one clone's 11 icon files were available". |
| 18 | 498 (§6 item 1) | "No finding or acceptance changes, because no resemblance to any project was found." | `code/fable-rc1.md` L7 and L752: I found nothing in the app's own code that I could identify as copied or derived, and I left two matters open, F-08 and F-09. Both concern SAT-Practice or SetExam, which F-14 (L2324) records as having no licence. F-07 and F-14 limit their "none was found" to the first two clones and to "the app's code". | "…because Fable identified nothing in the app's own code as copied or derived from any project. Its two open matters, F-08 and F-09, involved two projects with no licence, and both were changed in #325." The linked #100 correction comment has the same sentence. |
| 19 | 503 (§6 item 6) | "Both reports say so themselves" (that the two auditors' row counts differ). | `text/fable-rc2.md` L34 states my own count of 72. I did not read the other report, so mine cannot say that the counts differ. | "Each report states its own count." |

### Not inaccurate, but not stated

These are gaps, not errors. I do not count them as corrections.

- **`fable-rc2-C03`** (code, note) is listed at summary line 78 with no outcome. No linked ruling names it.
- **`fable-rc2-B01` and `fable-rc2-B02`** (screens, notes) appear only as class counts at line 101.
- **`fable-rc2-A06`** (text, note). #331 changed four of its nine lines. The other five (`unit-1.yaml:168`; `unit-3.yaml:19`, `:167`, `:247`; `unit-5.yaml:501`) have no stated outcome.
- **`fable-rc2-A09`** (text, note) asks a coverage and accuracy question for the clean-room reviewer. The summary gives no outcome for it.
- **"Could not do" lists** (lines 466 to 483) are abridged. What they keep is accurate, apart from row 17. Items left out:
  - code `rc-1`: two picture-named files that do not decode, images for two projects that ship none, and Python and inline-script identifiers in the names measure;
  - code `rc-2`: the new writer's output was not compared with the old helpers' and its test was not run;
  - screens `rc-1`: page text inside the desktop binary is compressed, and the Unicode glyph names were classed as a group;
  - screens `rc-2`: the `rc-1` reference corpus could not be reused;
  - #331 re-check: it has its own limits section (R.8, L599), which the summary does not cite.
- **Line 3** says "Fable and Astra, the two auditors, confirmed it against their own reports." For my part that is true only with the corrections in this file.

## Rulings on my findings marked "accepted as is"

I checked each reason the summary gives against the linked ruling. I do not judge the rulings themselves.

| Finding | Summary line | Does the summary state the ruling's reason as the ruling gives it? |
|---|---|---|
| #100 `rc-1` notes F-02 to F-07, F-10 to F-14 | 89 | Yes. |
| #100 `fable-rc2-C01` | 90 | Yes, including the ruling's slip (row 3). |
| #100 `fable-rc2-C02` | 76, 91 | Yes. The summary also records at line 501 that my severity stands. |
| #101 F-02 | 111, 131 | Yes. |
| #101 F-03 | 112, 130 | Yes. |
| #101 F-04 to F-07 | 113–116, 132–135 | Yes. |
| #102 S-16, S-17 | 187–188, 259 | Yes. |
| #102 N-01 to N-12 | 191, 262 | Yes, but see row 8. |
| #102 `fable-rc2-A04` | 202, 264 | Line 264 yes. Line 202 drops "the table's" (row 9). |
| #102 `fable-rc2-A08`, `A10`, `A11` | 265–267 | Yes. |
| #102 `fable-rc2-A12` to `A14` | 263 | Yes, but see row 14. |
| #103 F-02 | 301, 342 | Yes. |
| #103 F-03 | 302, 340 | Yes. |
| #103 F-09 | 304, 341 | Yes. |
| #103 notes F-11 to F-16 | 343 | Yes. F-14 is classed "none (identifiers)", not theme only. |
| #103 `fable-rc2-Q01` | 311, 345 | Yes. |
| #103 `fable-rc2-Q02` | 312, 344 | Yes. |
| #103 `fable-rc2-Q03` to `Q05` | 346 | Yes. |

### Rulings that misstate a finding of mine

1. **`fable-rc2-C01` ([#325 comment](https://github.com/junepark678/ap-cybersecurity-prep/issues/325#issuecomment-7884554552)).** The ruling says I read the remaining matches as "the PNG format's fixed signature and end chunk". My report says the signature is not shared. What remains is the header chunk's fixed layout and the closing empty chunk.
2. **`fable-rc2-C02` (the same comment).** The ruling calls the two strings "short instructions" and the run "below the 6-word threshold".
   - The strings at `catalogue.ts:204` and `:329` are status sentences that say where work is saved. They instruct nothing.
   - My code audit set no 6-word threshold for interface sentences. F-09 at `rc-1` reported runs of 7, 7 and 5 words, and #325 changed the 5-word ones along with the others.
3. **#101 F-02 ([first #101 ruling](https://github.com/junepark678/ap-cybersecurity-prep/issues/101#issuecomment-7882563938)).** The ruling lists "layout gaps rated different" among items "recorded as intended". My report (L746) found no such record for F-02: the clean spec gives no position for the right-hand group and no name at the bottom left. If the ruling itself is the record of intent, the summary should say so.
4. **`fable-rc2-A04` ([#102 `rc-2` comment](https://github.com/junepark678/ap-cybersecurity-prep/issues/102#issuecomment-7884552153)).** The ruling says "the wording and the table's selection are now ours". My finding is about selection. Three table rows now hold only our examples. The fourth keeps one of the statement's provisions, and the paragraph after the table names three more that were taken out of other rows.
5. **`fable-rc2-A12` ([#331 ruling](https://github.com/junepark678/ap-cybersecurity-prep/issues/102#issuecomment-7884894657)).** The ruling says the residue "is under Fable's thresholds". My re-check rates four lines "partly resolved", and one of them is over a numeric threshold: `unit-2.yaml:250` has LCS 0.54 against my 0.45 line, one hundredth under "not resolved" (L480, L582). That line is not among the nine the ruling names.
6. **#103 F-03 ([#103 ruling](https://github.com/junepark678/ap-cybersecurity-prep/issues/103#issuecomment-7882564400)).** The ruling treats F-03 as "step order". The finding also covers the part letters, the topics, the point counts and the position of the listing source (row 15).

One further wording point, at summary line 241. The ruling says I note that the latest rewrite replaces or drops some of the statement's own list items, which is right (L607–611). The conclusion that further reordering "would trade accuracy for distance" is the ruling's. My report leaves that question to the clean-room reviewer.

## Check 3: #104 acceptance criteria I can judge from the audits

| Criterion | Answer | Basis |
|---|---|---|
| Every blocking finding has a closed fix issue and a re-audit line naming the commit re-checked | **Met** | See the table below. |
| No blocking finding is open | **Met** | My four `rc-2` reports and my #331 re-check each count 0 blocking. The other auditor's four `rc-2` reports and #331 re-check each state 0 blocking on the lines the summary cites. |
| One section per audit, with a table of findings by severity and links | **Met** | Sections 2.1 to 2.4. Each has a counts table by severity and a findings table with a link per row. |
| The summary lists which audits, council gates and sweeps were re-run for `rc-2` | **Met** | Section 3.1 (delta re-audits and the #331 re-check), 3.2 (council rounds on Exams 2, 4 and 5), 3.3 (batch gate and blind re-solves) and 3.4 (sweeps). The Fable council and batch rounds it lists match `reviews/exam-N/ledger.yaml` and `reviews/batch/fable-r2.md`. |
| No claim of legal clearance, non-infringement, fair use or a right to redistribute, and no legal advice | **Met** | Line 5 disclaims all four. Line 7 says "accepted as is" and "cleared" are not legal terms. I searched the summary for such claims and found none. Reasons such as "method of operation (Constraint 7)" appear only as the orchestrator's stated reasons for project rulings. Row 18 is a factual overstatement next to the licence facts and should be corrected for that reason. |

Blocking findings, as the summary lists them:

| Blocking finding | Fix issue | State | PR, merge commit | Re-audit line in the summary | Commit named |
|---|---|---|---|---|---|
| #100 | none | – | – | – | – |
| #101 Fable F-01 | #316 | closed | #323, `cadeab5d` | Line 125; mine at `visual/fable-rc2.md` L22, L167 | `d598909` |
| #102 Fable B-01 | #317 | closed | #326, `f6011447` | Lines 247–248; mine at `text/fable-rc2.md` L138, L382 | `d598909` |
| #102 Astra E3 | #317 | closed | #326 | Lines 247, 249 | `d598909` |
| #102 Astra T1 | #317 | closed | #326 | Lines 247, 250 | `d598909` |
| #103 Fable F-01, Astra B6 | #321 | closed | #324, `7676a24a` | Lines 318, 327; mine at `questions/fable-rc2.md` L81 | `dc11b1d7` |
| #103 Astra B7 | #321 | closed | #324 | Lines 318, 328 | `dc11b1d7` |
| #103 Astra B3 | #321 | closed | #324 | Lines 318, 329 | `dc11b1d7` |
| #103 Astra B1, B2 | #318 | closed | #329, `50e4e136` | Lines 318, 322–323 | `dc11b1d7` |
| #103 Astra B4 | #319 | closed | #328, `8a43303f` | Lines 318, 325 | `dc11b1d7` |
| #103 Astra B5 | #320 | closed | #330, `d5989098` | Lines 318, 326 | `dc11b1d7` |

- #325, the fix issue for the #100 should-review findings, is also closed (PR #327, `61a2bda7`).
- Issue states were read with `gh issue view` on 2026-12-20. #100 to #103 are closed and #104 is open.
- Summary line 508 still says #101, #102 and #103 "close once `rc-2` is staged". They have closed since.

## Check 4: unchanged since my audits

The `rc-2` candidate is `ffd41855178f283d0d18d54303385d3edbce241e`. The annotated tag `rc-2` resolves to that commit, and `origin/main` is at it.

| Command | Output |
|---|---|
| `git diff --stat d598909801a5a26adf756d07d6b09a9ea52c7618 ffd41855178f283d0d18d54303385d3edbce241e -- app/` | **empty** |
| `git diff --stat 8de6842180f1c2b44d8ac81a1e2027fd522d8ada ffd41855178f283d0d18d54303385d3edbce241e -- study/ specs/` | **empty** |
| `git diff --stat dc11b1d7f864992517eec2e13e2a1ed9ee76d5c7 ffd41855178f283d0d18d54303385d3edbce241e -- exams/ study/drills/ tools/apcy/drills/` | **empty** |

`git diff --name-only d598909801a5a26adf756d07d6b09a9ea52c7618 8de6842180f1c2b44d8ac81a1e2027fd522d8ada -- study/ specs/` lists exactly eight paths:

- `specs/framework/unit-1.yaml`
- `specs/framework/unit-2.yaml`
- `specs/framework/unit-3.yaml`
- `specs/framework/unit-4.yaml`
- `specs/framework/unit-5.yaml`
- `study/checklist.md`
- `study/reference/crypto-and-hashing.md`
- `study/reference/log-indicators.md`

**They are the eight paths my #331 re-check covered.** Its scope line (`text/fable-rc2.md` L452) is `git diff f107890f 8de68421 -- specs/framework study/reference study/checklist.md`, which lists the same eight.

So the files I audited are the files in the candidate:

- `app/` is as audited at `d598909` for #100 and #101;
- `study/` and `specs/` are as audited at `d598909`, plus the eight paths re-checked at `8de68421`, for #102;
- `exams/`, `study/drills/` and `tools/apcy/drills/` are as audited at `dc11b1d7` for #103.

One extra check beyond the brief: `git diff --stat d598909 ffd41855 -- specs/ui docs/app docs/study` is also empty. Those hold the caption documents my screens re-audit read and the drill documentation in my questions scope.

## What I could not do

- I did not reopen any reference material. No figure in the summary needed it: every number I checked is stated in my reports.
- I checked the other auditor's results only on the lines the summary cites for blocking findings, for check 3. I did not check the rest of the summary's statements about the other auditor's reports.
- I did not re-run any sweep, council command or release check. Sections 3.2 to 3.5 and 4 of the summary are confirmed here only where they quote Fable's council and batch rounds.
- I did not read the other auditor's confirmation.

## Re-check of the applied corrections (77b353f8)

**Final verdict: CONFIRM.**

All 19 corrections are applied and the new text matches my reports. One wording slip remains in text that was added with correction 5. It changes no count, severity, outcome or link target; the replacement text is given below.

### What was checked

| Item | Value |
|---|---|
| Diff read | `git diff be62f0d5c201bc2c09d623bbf9f3db913bb2f20e 77b353f8 -- audits/SUMMARY.md` |
| Summary checked | `audits/SUMMARY.md` at `6e40b41cc32bbb3e76e94b9ed60772dc696c9bb7`, 515 lines. It is identical to the file at `77b353f8` (`git diff 77b353f8 6e40b41c -- audits/SUMMARY.md` is empty). |
| This file above this section | Identical to `fad697a6` (`git diff fad697a6 6e40b41c -- audits/acceptance/fable-rc2.md` is empty) |
| Date | 2026-12-20 |

"Now at" is the line of `audits/SUMMARY.md` at `6e40b41c`. Every new sentence about my reports was checked against the report line it cites.

### My 19 corrections

| # | Now at | Status | New text against my report |
|--:|---|---|---|
| 1 | 30 | Applied | Accurate (`code/fable-rc1.md` L298, L1085–1093). |
| 2 | 37 | Applied | Accurate (`questions/fable-rc2.md` L19). |
| 3 | 90 | Applied | Accurate. The line now also sets the ruling's wording beside my report's (`code/fable-rc2.md` L274–284). |
| 4 | 127 | Applied | Accurate (`visual/fable-rc2.md` L20–21). |
| 5 | 173 | Applied | The mark "added by #317" is accurate. The added words "of the #331 section" are not: see "Remaining inaccuracy". |
| 6 | 179 | Applied | Accurate. |
| 7 | 187 | Applied | Accurate (`text/fable-rc2.md` L365). |
| 8 | 193, 264 | Applied | Accurate at both places (`text/fable-rc2.md` L159, L399–400). |
| 9 | 204 | Applied | Accurate. The cell quotes the ruling as written and then states my finding (`text/fable-rc2.md` L364). |
| 10 | 221, 361 | Applied | Accurate at both places (`text/fable-rc2.md` L601–602). |
| 11 | 239 | Applied | Accurate. I checked the nine lines again in the R.3 table: seven resolved, `unit-5.yaml:640` partly resolved, `unit-1.yaml:103` a new note. |
| 12 | 245 | Applied | Accurate. |
| 13 | 255 | Applied | Accurate in both sentences (`text/fable-rc2.md` L25–31, L404–406). |
| 14 | 265 | Applied | Accurate. The four lines and the 0.54, 0.45 and 0.55 figures match L480 and L582. |
| 15 | 306, 344 | Applied | Accurate at both places (`questions/fable-rc1.md` L312). |
| 16 | 335 | Applied | Accurate (`questions/fable-rc2.md` L92). |
| 17 | 475 | Applied | Accurate (`visual/fable-rc1.md` L794–801). |
| 18 | 503 | Applied | Accurate. The line also says that the #100 correction comment is worded more broadly than either report. |
| 19 | 508 | Applied | Accurate. |

### Items from my "not stated" list

These were gaps, not corrections. All are now stated.

| Item | Now at | Status | New text against my report |
|---|---|---|---|
| `fable-rc2-C03` outcome | 78, 92 | Stated | Accurate: a note, accepted as is, with no ruling specific to it. |
| `fable-rc2-B01`, `B02` | 139 | Stated | Accurate (`visual/fable-rc2.md` L160–161). |
| `fable-rc2-A06`, five unchanged lines | 267 | Stated | Accurate. The five lines are the right ones, and #331 changed the other four. |
| `fable-rc2-A09` | 268 | Stated | Accurate (`text/fable-rc2.md` L374). |
| "Could not do", code `rc-1` | 470 | Stated | Accurate (`code/fable-rc1.md` L2347–2350). |
| "Could not do", code `rc-2` | 472 | Stated | Accurate (`code/fable-rc2.md` L354–355). |
| "Could not do", screens `rc-1` | 475 | Stated | Accurate (`visual/fable-rc1.md` L799, L802). |
| "Could not do", screens `rc-2` | 477 | Stated | Accurate (`visual/fable-rc2.md` L180). |
| #331 re-check limits (R.8) | 483 | Stated | Accurate (`text/fable-rc2.md` L599–611). |
| Line 3, "confirmed it" | 3 | Reworded | Accurate for my part: I confirmed with corrections, against `be62f0d5`, and this revision applies all 19. |

### Rulings that I said misstated a finding of mine

The summary now records each difference beside the ruling's reason. It does not change the rulings, and I did not ask it to.

| # | Finding | Now at | Status |
|--:|---|---|---|
| 1 | `fable-rc2-C01`, "fixed signature" | 90 | Recorded, accurately. |
| 2 | `fable-rc2-C02`, "short instructions" and the 6-word threshold | 91 | Recorded, accurately. "The 5-word one" is one sentence that stands in two strings (`:238` and `:584`), which fits F-09's count of three sentences. |
| 3 | #101 F-02, "recorded as intended" | 132, 504 | Recorded, accurately (`visual/fable-rc1.md` L746). |
| 4 | `fable-rc2-A04`, wording and selection | 204, 266 | Recorded, accurately. |
| 5 | `fable-rc2-A12`, "under Fable's thresholds" | 265 | Recorded, accurately. |
| 6 | #103 F-03, "step order" | 344 | Recorded, accurately. |
| – | Line 241, whose conclusion it is | 243 | Recorded, accurately: the conclusion is the ruling's, and my report leaves the question to the clean-room reviewer (L607–611). |
| – | Line 508, issue states | 513 | Updated: #101, #102 and #103 are now given as closed. |

### Other edits in the diff

I read every other changed line for statements about my reports. None misstates one.

- **Line 348** (Exam 4 E(ii), an edit for the other auditor's correction). It describes my Q02 as a 5-word run shared by the earn example at `:926`, a clause of the notes at `:932` and the sample's model response. That matches `questions/fable-rc2.md` L249.
- **Line 347.** "Fable's F-14 is classed none (identifiers), not theme only" matches my report.
- **Line 358.** The 37 file pairs are now attributed to me by name (`code/fable-rc2.md` L21). Accurate.
- **Line 488.** "Fable read 42 of the 240 regenerated problems in full" matches `questions/fable-rc2.md` L273.
- The remaining edits concern the other auditor's reports, the sweep and the candidate record. I did not check those against their sources.

### Remaining inaccuracy

One, at line 173 (S-04 row, location cell).

- **What it says:** `unit-3.yaml:103` was "re-checked at L150 of the #331 section".
- **What my report says:** L150 is in section 2 of the `rc-2` delta re-audit, the #317 checklist. The #331 section starts at L419, and #331 did not change `unit-3.yaml:103`. The link itself lands on the right line.
- **Replace** ``of the #331 section)`` **with** ``in the #317 checklist of the `rc-2` delta re-audit)``.

The cell then reads: "`unit-3.md:87` (scanner); `unit-3.yaml:103` (added by #317; re-checked at [L150](https://github.com/junepark678/ap-cybersecurity-prep/blob/33fc1567bcdfc870977058d11162267d3eee3ba9/audits/text/fable-rc2.md#L150) in the #317 checklist of the `rc-2` delta re-audit)".

### Limits of this re-check

- I did not reopen any reference material.
- I did not read the other auditor's confirmation. I saw the other auditor's corrections only as they appear in the diff of the summary.
- I checked the new text against my own reports only. I did not re-check counts, links or outcomes that the diff left unchanged; those stand as confirmed above.
