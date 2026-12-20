# Source re-audit · #100 · rc-2

**Astra · ROOM-DIRTY-AUDIT · independent post-build comparison**

Base `7d99232099c106c4e770f6740fe7d392dbb2a47d` → integration `d598909801a5a26adf756d07d6b09a9ea52c7618`. Audit HEAD before inspection and after comparison, before the report commit, was the integration commit in both checks. Only the three reports are committed.

`S` means `/tmp/claude-1000/-home-june-ap-cy/d4bdb68c-0949-4167-9f7b-754db5d2e322/scratchpad`. Line numbers refer to the integration commit unless marked base. R1–R5 and Constraint 7 apply. I classify similarity and leave legal decisions to the owner.

**0 blocking, 0 should-review, 0 notes.** #325 F-08 and F-09 (including Astra A100-08) resolved. No file pair reached 15% normalized Dice.

## Inputs and method

Reference roots are under `S/clones/`. I read tracked source as text and checked each checkout HEAD. No clone code, build file or package script ran.

| Key | Checkout | Commit | Primary files |
|---|---|---|---:|
| C | `cyanbook/` | `285d22e16fcf808e5c39b0e325ef26c00796a80a` | 15 |
| D | `digital-sat-simulator/` | `1209b7f751e1086b7883f360616deab68c1e59f2` | 17 |
| S | `Digital-SAT-simulator-client/` | `5d8e07c5059c4ff8744cbb8a5ae8c78803291bb7` | 67 |
| P | `SAT-Practice/` | `a867ca3908c2f686e9c3a699f73ee0473a871cfe` | 48 |
| E | `SetExam/` | `8b6d938cd0334924a110d1e1a3cc6758c0d7d4d9` | 117 |
| T | `SAT-test-simulator/` | `10eab99040622da66c8f359ef7e48e9a04a55b1e` | 274 |
| O | `openboard/` | `891888156367362ef1bd78ea03464253787bf3ac` | 8 |

All nine changed app files enter whole-file comparison, including existing code around each change. Reference filters follow `audits/code/astra-rc1.md` including the supplement. Retain source, markup, CSS, configuration, tests, authored scripts and data, including D's JSX text and T's extensionless questions. Omit dependencies, generated outputs, editor and CI metadata, lockfiles, binary assets, prose, backups, vendored workers and environment declarations. Separately screen C's 12 UI scaffolding files and T's 19 saved snapshots. Their respective maxima are 2.174% (9:4 vs `src/components/ui/button.tsx:12`) and 0.494% (8:201 vs `saved_tests/a59kgpx0t4c.json:1499`).

I reimplemented the rc-1 lexical screen from the report. Drop whitespace and line, block and XML comments. Keep keywords, operators and punctuation. Treat quoted and template literals as single tokens. Mask other ASCII identifiers, numbers and strings as ID, NUM and STR. Independently winnow exact tokens with spelling, quotes and case preserved. Hash NUL-joined UTF-8 10-token grams with BLAKE2b (8 bytes), select the rightmost bytewise minimum per window of six, allow one short window and deduplicate within each file. No cross-file grams. Dice percentage is 200 × shared distinct hashes / sum of the two set sizes. Rank by unrounded normalized Dice, then shared count descending and path ascending. Review every pair at ≥15%, plus ≥8% with ≥8 shared, and inspect longest exact runs independently. Whole literals can hide embedded syntax. The rc-1 report does not supply scanner source or exact keyword and operator lists. Reference file counts agree with rc-1. Fingerprint totals vary slightly, so I measured the base PNG comparison again using this same implementation. The normalized / exact project union sizes for this pass are C 561 / 1,173, D 3,096 / 5,002, S 3,073 / 6,892, P 8,729 / 16,271, E 10,692 / 26,962, T 10,566 / 58,156 and O 7,278 / 18,032.

| No. | Candidate | Distinct normalized / exact |
|---:|---|---:|
| 1 | `app/desktop-smoke/fake-app.mjs` | 1358 / 1558 |
| 2 | `app/desktop-smoke/png-writer.d.mts` | 7 / 6 |
| 3 | `app/desktop-smoke/png-writer.mjs` | 59 / 50 |
| 4 | `app/desktop-smoke/support.test.mjs` | 932 / 1253 |
| 5 | `app/e2e/flow-coverage.spec.ts` | 758 / 1410 |
| 6 | `app/scripts/desktop-alpine/matrix/probe.mjs` | 1597 / 1855 |
| 7 | `app/scripts/e2e-harness.test.ts` | 262 / 414 |
| 8 | `app/scripts/sweep.test.ts` | 790 / 928 |
| 9 | `app/src/text/catalogue.ts` | 34 / 701 |

## Highest scoring pair per candidate and project

4,914 primary pairs. Each line is the first selected shared normalized start on that side. Starts can identify different grams. A dash means no normalized hit. The last column counts intersections for the winning pair. Direct token runs below need not contain selected fingerprints.

| Project | No. | Our line | Reference path and line | Dice % | Normalized / exact |
|---|---:|---:|---|---:|---:|
| C | 1 | 311 | `src/lib/schema/MCQ.ts:3` | 0.281 | 2 / 0 |
| C | 2 | 1 | `src/lib/transforms/obfuscation.ts:14` | 2.703 | 1 / 0 |
| C | 3 | — | — | 0.000 | 0 / 0 |
| C | 4 | 5 | `scripts/createJSONSchemas.ts:3` | 1.449 | 7 / 0 |
| C | 5 | 1 | `scripts/createJSONSchemas.ts:5` | 1.515 | 6 / 0 |
| C | 6 | 19 | `scripts/createJSONSchemas.ts:3` | 1.104 | 9 / 0 |
| C | 7 | 1 | `scripts/createJSONSchemas.ts:3` | 5.405 | 8 / 0 |
| C | 8 | 1 | `scripts/createJSONSchemas.ts:3` | 2.184 | 9 / 0 |
| C | 9 | — | — | 0.000 | 0 / 0 |
| D | 1 | 26 | `src/components/TestEngine.jsx:17` | 1.393 | 20 / 0 |
| D | 2 | — | — | 0.000 | 0 / 0 |
| D | 3 | 1 | `src/components/CustomTestBuilder.jsx:2` | 0.847 | 1 / 0 |
| D | 4 | 5 | `testcode.txt:1` | 1.918 | 16 / 0 |
| D | 5 | 1 | `testcode.txt:1` | 1.071 | 8 / 0 |
| D | 6 | 19 | `testcode.txt:1` | 2.400 | 28 / 0 |
| D | 7 | 1 | `src/components/MainMenu.jsx:1` | 2.004 | 5 / 0 |
| D | 8 | 1 | `src/components/DrillResults.jsx:1` | 1.618 | 8 / 0 |
| D | 9 | 3 | `src/components/HistoryView.jsx:205` | 0.842 | 2 / 0 |
| S | 1 | 49 | `mocks/api/exam-results.ts:14` | 1.248 | 9 / 0 |
| S | 2 | — | — | 0.000 | 0 / 0 |
| S | 3 | 6 | `mocks/api/user.ts:18` | 3.846 | 3 / 0 |
| S | 4 | 5 | `src/components/Simulator.Annotate.hooks.ts:1` | 1.693 | 10 / 0 |
| S | 5 | 1 | `mocks/api/user.ts:1` | 2.105 | 9 / 0 |
| S | 6 | 19 | `mocks/api/exam-results.ts:1` | 1.666 | 14 / 0 |
| S | 7 | 1 | `src/stories/Simulator.stories.tsx:2` | 4.110 | 6 / 0 |
| S | 8 | 1 | `src/components/Simulator.hooks.ts:1` | 2.920 | 16 / 0 |
| S | 9 | 3 | `src/pages/Urls.ts:1` | 11.111 | 2 / 0 |
| P | 1 | 49 | `src/app.ts:58` | 2.667 | 31 / 0 |
| P | 2 | 1 | `src/logic/routing.ts:8` | 4.000 | 1 / 0 |
| P | 3 | 1 | `scripts/make-icons.mjs:4` | 8.929 | 15 / 1 |
| P | 4 | 5 | `tests/selection.test.ts:1` | 3.774 | 20 / 0 |
| P | 5 | 1 | `tests/validation.test.ts:1` | 3.413 | 15 / 0 |
| P | 6 | 19 | `src/app.ts:1` | 2.730 | 35 / 0 |
| P | 7 | 1 | `tests/validation.test.ts:1` | 11.488 | 22 / 2 |
| P | 8 | 1 | `tests/validation.test.ts:1` | 5.928 | 27 / 1 |
| P | 9 | 3 | `src/ui/report.ts:8` | 4.651 | 2 / 0 |
| E | 1 | 17 | `tests/full-run-smoke.html:9` | 3.796 | 32 / 0 |
| E | 2 | — | — | 0.000 | 0 / 0 |
| E | 3 | 6 | `tests/styles-token-contract.test.js:6` | 2.899 | 2 / 0 |
| E | 4 | 5 | `tests/session-guard.test.js:11` | 3.148 | 19 / 0 |
| E | 5 | 206 | `bluebook-fidelity-refinements.js:19` | 1.129 | 7 / 0 |
| E | 6 | 31 | `calculator-enhancement.js:5` | 2.869 | 31 / 0 |
| E | 7 | 14 | `tests/answer-distribution-audit.test.js:6` | 1.775 | 3 / 0 |
| E | 8 | 23 | `results-download-enhancement.js:41` | 1.908 | 11 / 0 |
| E | 9 | 3 | `data/rw2-easy.js:2` | 8.000 | 2 / 0 |
| T | 1 | 30 | `src/App.tsx:219` | 2.068 | 43 / 0 |
| T | 2 | — | — | 0.000 | 0 / 0 |
| T | 3 | 6 | `installer.py:801` | 0.424 | 3 / 0 |
| T | 4 | 5 | `src/components/ThemeEditorPage.tsx:1` | 2.545 | 19 / 0 |
| T | 5 | 1 | `src/components/Footer.tsx:1` | 1.439 | 6 / 0 |
| T | 6 | 19 | `src/App.tsx:1` | 2.092 | 46 / 0 |
| T | 7 | 1 | `src/components/Header.tsx:1` | 2.800 | 7 / 0 |
| T | 8 | 1 | `src/components/Header.tsx:1` | 2.140 | 11 / 0 |
| T | 9 | 3 | `src/constants.ts:5` | 8.511 | 2 / 0 |
| O | 1 | 36 | `public/app.js:10` | 3.938 | 90 / 0 |
| O | 2 | 2 | `public/app.js:3209` | 0.062 | 1 / 0 |
| O | 3 | 6 | `server.js:451` | 0.583 | 4 / 0 |
| O | 4 | 5 | `public/app.js:11` | 1.110 | 23 / 0 |
| O | 5 | 16 | `server.js:7` | 1.738 | 18 / 0 |
| O | 6 | 41 | `server.js:1` | 3.368 | 49 / 0 |
| O | 7 | 14 | `server.js:146` | 0.762 | 6 / 0 |
| O | 8 | 23 | `server.js:11` | 3.899 | 41 / 0 |
| O | 9 | 3 | `public/app.js:19` | 0.123 | 2 / 0 |

## Manual decisions

No primary or separately screened pair required a ≥15% verdict. All three pairs meeting the additional ≥8% and ≥8 shared screen follow. A small catalogue denominator also raises S and T percentages for object-literal punctuation. Each such pair has only two masked hits and zero exact.

| Candidate | Reference | Dice % | Shared normalized / exact | Verdict and evidence |
|---|---|---:|---:|---|
| 7:1–4,41 | P `tests/validation.test.ts:1,114` | 11.488 | 22 / 2 | generic idiom · Vitest import and boolean assertions. Our test concerns requirement IDs. The PNG change starts elsewhere. |
| 3:1,18–28 | P `scripts/make-icons.mjs:4,99–114` | 8.929 | 15 / 1 | generic idiom · Fixed header fields and an empty terminal chunk. Different checksum and record assembly. |
| 7:1–4,41 | P `tests/answers.test.ts:1,37` | 8.100 | 13 / 2 | generic idiom · The same test-library import and assertion shape in a different suite. |

The longest exact run in any primary pair is 21 tokens at 6:38 and E `tests/browser-smoke.html:20`, an unchanged promise delay helper. The 16 at 1:205 and S `mocks/api/exam.ts:46` are an unchanged array mapping and shallow copy. Both are generic idioms. Neither involves the changed writer.

## Filed findings

**F-08 resolved.** P `scripts/make-icons.mjs:79–115` is the relevant reference. #325 cites up to 58 tokens with the filing auditor's scanner. My same-scanner base check found 60 consecutive exact tokens at base 6:51 and P:79, and 32 shared exact fingerprints across those files. The new writer at 3:1–30 delegates the checksum to the platform and uses one allocated record with offsets. No local checksum-table loop remains. Its longest exact run against P is **14** at 3:28 and P:114, including the empty final chunk and closing punctuation. Its longest masked run is 40 at 3:18 and P:99, fixed-size header writes. The new probe shares one exact fingerprint and peaks at 15 exact tokens at 6:68 and P:35 in the existing pixel loops. The revised probe encoder alone (6:50–57) peaks at 11.

| Consumer call | Whole-file Dice % vs P icon script | Shared normalized / exact | Disposition |
|---|---:|---:|---|
| 1:23 | 1.101 | 9 / 0 | shared writer |
| 4:174,210 | 2.481 | 15 / 0 | shared writer and pixel round-trip assertion |
| 6:56 | 2.028 | 19 / 1 | row preparation only |
| 7:95 | 1.855 | 5 / 0 | fixture checksum clearing after writing |
| 8:70 | 1.500 | 8 / 0 | caller supplies compressed fixture |

**F-09 / A100-08 resolved.** Three kinds of wording occupied four sites. For each changed sentence I lowercased and split on non-ASCII-alphanumeric separators, comparing contiguous words to the identified lines and then every primary file as raw text. At 494 I isolated sentence two. No changed sentence reaches five words anywhere. The catalogue labels are unchanged. File 5:374 now uses the catalogue key.

| File 9 line | Reference | Base → current against cited location | Current maximum across all projects |
|---|---|---:|---:|
| 173 | E `bluebook-exam-finalization.js:56,149–151` | 7 → 2 | 2 |
| 238 | E `unscheduled-break-enhancement.js:15` | 5 → 0 | 2 |
| 494 | P `src/ui/directions.ts:16` | 7 → 1 | 2 |
| 584 | E `unscheduled-break-enhancement.js:15` | 5 → 1 | 2 |
| 26 (additional #316 change) | all seven projects | separate caption assessment in #101 | 2 |

This is a static comparison. I did not test runtime behavior or verify byte identity of produced images.

## Findings

| ID | Severity | Class | Our location | Reference location | Measurement | Sanitized description |
|---|---|---|---|---|---|---|

No open findings. Resolved items are recorded above.
