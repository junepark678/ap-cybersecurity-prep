# Final acceptance review of the exam app at rc-1 (Fable, #99)

**Verdict: accept.** No finding is open. Every earlier finding is either fixed and re-verified by me at rc-1 or ruled on #99. Nothing blocks.

Reviewed independently on 2026-12-20. I did not read Astra's rc-1 report.

| Field | Value |
|---|---|
| Commit | `b06755f29361850a8ab27b9c5cc7943c43bd2cab` |
| Tag | `rc-1` (annotated tag object `d03e1a26…`, peels to the commit above) |
| Candidate record | `release/CANDIDATE.md` in `64e7c1ab99906dbb6c0046d5991a81e9e1df28b4` (branch `release/rc-1`) |
| Room | ROOM-CLEAN |

## Counts at a glance

| What | Result |
|---|---|
| Requirement IDs defined | 314 |
| Requirement IDs with an assertion in both HTTP engines | 311 |
| Requirement IDs with zero calls, all three ruled on #99 | 3 (UI-DLG-13, UI-MORE-10, UI-FOCUS-02) |
| Decisions recorded | 64 of 64 |
| Rulings recorded (R2, R10, R11, R17) | 4 of 4 |
| Unit tests (`app` run) | 1,561 of 1,561 in 64 files; 15 of 15 Node tests |
| Browser tests (`app-e2e` run) | chromium-http 609 passed, 0 failed, 0 flaky, 5 skipped; webkit-http the same; chromium-file 8 passed |
| Desktop launch matrix | 14 of 14 rows, 318 of 318 checks |
| Desktop smoke | 46 passed, 0 failed, 0 gaps, 0 skipped |
| Log and artifact SHA-256 values recomputed | 10 of 10 match the record |
| My own probes on the rc-1 fixture build | 63 per engine, 126 in all, all pass |
| Repository suites I re-ran on my own rc-1 build | 237 per engine, 474 in all, all pass |
| Five-form release sweep I re-ran at rc-1 | 30 cases, 1,610 of 1,610 rows pass |
| Owner-mark hits | 0 |

## Inputs

**Read.**

- The brief, issue #99 with all five comments (including the rulings of 2026-12-20), and issues #97 and #98 for what the release evidence must show.
- `git show 64e7c1a:release/CANDIDATE.md` and the #69 staging summary.
- `<artifacts>/evidence.json`, every log under `<artifacts>/logs/` named by a run, `<artifacts>/coverage/` (report and shards), `<artifacts>/app-e2e/run/` (`results.json`, `run.json`, `summary.md`, all 1,113 screenshots), `<artifacts>/desktop/matrix/` (14 rows), `<artifacts>/desktop/smoke/`, `<artifacts>/desktop/intake/`, `<artifacts>/app/dist`, `<artifacts>/app/release-dist`, `<artifacts>/release.zip` (member list only) and the release AppImage (unpacked in scratch). I copied what I needed and wrote nothing into `<artifacts>/`.
- `specs/ui/decisions.md`, `specs/ui/flow-tools-section-2.md` and `specs/ui/shell-and-section-1.md` in full.
- `reviews/app/README.md`, `fable-45f41e9.md`, `astra-45f41e9.md` and `browser-66061ed.md`.
- `app/e2e/` support files, the sweep harness (`app/e2e/sweep/`), and the test files tied to earlier findings.
- Source files where a probe result needed explaining: `app/src/shell/keys.ts`, `app/src/shell/sitting-keys.ts`, `app/src/components/Menu.tsx`, `app/src/components/Popover.tsx`, `app/src/screens/more/MoreTools.tsx`, `app/src/screens/frame/ExamFrame.css`, `app/src-tauri/tauri.conf.json`.

**Read in part.**

- `specs/ui/requirements-shell.yaml` and `requirements-flow.yaml`: parsed by script for IDs and bases. I did not read their prose line by line.
- `app/README.md`: the release packaging, sweep, More menu, line reader and browser-test sections.
- `docs/app/`: `native-verification.md` and `reading-aids.md` in the parts that bear on findings. The other five files were not opened.
- `docs/decisions/`: searched, not read.

**Not opened.**

- Astra's rc-1 report (by the brief).
- `reviews/app/annotations/astra-verdict.md` and `opus-verdict.md`. They belong to the older #84 annotation review and carry no gate finding. I opened only the head of `reconciliation.md` to confirm that.
- `audits/`, the course PDF or text from it, scratchpad discovery files, reference screenshots, clones and anything about the real exam app.
- The contents of the PDFs inside `release.zip`. They are outside this app gate.

## Method

1. **Evidence first.** I copied the kept rc-1 evidence into scratch, recomputed every SHA-256, and reconciled the coverage shards against the spec files, `results.json` and the coverage report with my own script.
2. **Same build.** I extracted `rc-1` with `git archive` (without `audits/`), installed with pnpm 12.29.0 from the lockfile and ran `pnpm build` in `node:26.15.0-bookworm-slim` with the network off. My build is byte-identical to `<artifacts>/app/dist`: 56 files, equal SHA-256 lists, `app.js` `ed2f93dc…67b9`.
3. **Own operation.** I ran Playwright 1.66.0 from the lockfile inside `mcr.microsoft.com/playwright:v1.60.0-noble`, network off, one container at a time, against Chromium 160 and WebKit 27.2. My probe specs lived only in the scratch copy. They cover four flow walks, every tool by pointer and by keyboard, and targeted probes for each earlier finding.
4. **Released content.** I ran the repository's own `sweep/sweep.pw.ts` unchanged against the kept rc-1 release build, then an owner-mark scan of all five released forms.
5. **Screenshots.** I viewed contact sheets of 36 flow-state screenshots per engine from the rc-1 run, ran OCR over every unique PNG in the evidence, and viewed the desktop captures.

**Harness deviations, none of them product changes.**

- The Node image has no pnpm, so I copied pnpm 12.29.0 out of the kept desktop web image. Offline install needed a copy of the pnpm metadata cache.
- The 1.60 Playwright image supplied the operating system libraries and Node 24.15. The browsers came from the host cache (chromium-1259, webkit-2405) and the CLI from the lockfile's 1.66.0.
- For the sweep I replaced only the global setup. The repository's setup recompiles the five packages with the Python tooling, which the offline browser image does not have. Mine reads the packages back from the release build's own data scripts after checking their hashes against `CANDIDATE.md`. The test file, plan, row checks and report script are the repository's.

**My own probe mistakes, corrected before any result was used.** Every failure in my first probe runs was a probe error, not an app defect: reading storage inside the 250 ms save window, targeting a choice that had roving `tabindex="-1"`, pressing the Directions chord from inside a response editor, re-seeding a sitting twice in one page, clicking a tab clipped out of the strip at 960×540, expecting controls in view below the documented 960×540 floor, and pressing Escape in the same frame as the click that opened More. The final run of all my fixture probes passed 63 of 63 in each engine.

## 1. Coverage

**Result: 314 of 314 requirement IDs are accounted for.** 311 carry at least one assertion in each HTTP engine, in a test that passed. The other three are ruled on #99 (F4).

| Basis | Defined | Asserted | Calls, both engines | Ruled on #99 |
|---|---:|---:|---:|---|
| documented | 117 | 116 | 584 | UI-DLG-13, not applicable |
| measured | 100 | 98 | 1,252 | UI-MORE-10, not applicable; UI-FOCUS-02, accepted as not measurable as built |
| unknown | 63 | 63 | 420 | none |
| unverified | 34 | 34 | 154 | none |
| **All** | **314** | **311** | **2,410** | **3** |

Of the 120 IDs owned by a decision, 119 are asserted (872 calls). The one without is UI-MORE-10 under DEC-15.

What I checked in the shards:

- 3,940 rows, all from run `bdbe0920-bc1e-4d88-9d93-bab9dfd41ea2`: 3,906 from the app and 34 from the harness self-test.
- Every app row maps to a test that passed in its project.
- No asserted ID is missing from the specs, and no ID is stale.
- Each asserted ID has the same count in Chromium and WebKit.
- Per engine: 1,205 UI calls, 736 decision calls and 12 ruling calls. The coverage report's numbers equal my recount.
- 115 IDs have exactly one call per engine. That is thin but it meets the criterion.

**The three zero IDs, re-checked by me as built (both engines, both sections).**

| ID | Ruling on #99 | What I saw at rc-1 |
|---|---|---|
| UI-DLG-13 | Not applicable | The S5 dialog has Close, Return to section and End Section, and no Next. End Section is `aria-disabled` until the box is ticked, and a forced click on it leaves the dialog open. |
| UI-MORE-10 | Not applicable | No Reference or Calculator control in the header, the More rows, Help or Shortcuts. The header tools are Directions, Hide, Annotate and More. |
| UI-FOCUS-02 | Accepted, not measurable as built | Opening Directions moves focus to the panel text, which shows the 3 px `#9095d1` ring. The content band and footer become `inert` and `aria-hidden`. Pixels where the earlier ring sat read `#b2b2b2` or `#ffffff`: there is no ring under the scrim to sample. |

### Assertion counts by requirement ID

Calls per HTTP engine. Both engines are identical, so the combined count is double.

| Area | Counts (`nn`=calls) |
|---|---|
| UI-ANN | 01=1 02=2 03=2 04=1 05=2 06=1 07=1 08=3 09=5 10=3 11=3 12=1 13=4 14=2 15=1 16=1 17=3 18=6 19=1 20=3 21=1 22=1 23=3 24=1 25=3 26=1 |
| UI-BRK | 01=8 02=6 03=3 04=3 05=2 06=1 07=3 08=2 09=3 |
| UI-CHOICE | 01=6 02=8 03=8 04=1 05=9 06=4 07=1 08=1 09=12 10=1 11=1 12=2 |
| UI-DEV | 01=1 02=3 03=1 |
| UI-DIR | 01=8 02=6 03=7 04=10 05=16 06=1 07=2 |
| UI-DLG | 01=3 02=5 03=4 04=7 05=9 06=4 07=1 08=4 09=3 10=3 11=3 12=1 **13=0** 14=1 |
| UI-ELM | 01=2 02=1 03=2 04=1 05=2 06=2 07=1 |
| UI-END | 01=3 02=12 03=3 04=4 05=1 06=3 |
| UI-EXT | 01=1 02=1 03=1 04=3 05=1 |
| UI-FLOW | 01=1 02=2 03=1 04=4 05=2 06=1 07=2 08=2 09=2 10=1 11=1 12=1 13=1 14=1 15=1 16=1 17=3 18=4 19=1 20=1 21=2 30=1 31=1 32=2 33=2 34=1 35=1 36=1 37=1 |
| UI-FOCUS | 01=69 **02=0** 03=1 04=1 05=1 |
| UI-FOOT | 01=2 02=15 03=12 04=12 05=6 06=5 07=2 08=2 |
| UI-FRAME | 01=10 02=18 03=2 04=2 05=9 06=2 07=2 08=3 09=8 |
| UI-FRQ | 01=1 02=1 03=4 04=5 05=5 06=4 07=3 08=3 09=1 10=3 11=3 12=1 13=1 14=1 15=4 16=1 17=5 18=2 19=6 20=1 21=1 |
| UI-HEAD | 01=2 02=7 03=4 04=4 05=7 06=19 07=2 08=2 09=3 10=6 11=1 12=2 13=2 |
| UI-KEY | 01=5 02=6 03=3 04=3 05=5 06=2 07=2 08=2 09=8 10=8 11=7 12=1 13=4 14=13 15=8 16=9 17=2 18=2 19=5 20=4 21=2 |
| UI-LNR | 01=6 02=1 03=54 04=8 |
| UI-MORE | 01=1 02=1 03=3 04=17 05=5 06=3 07=3 08=1 09=2 **10=0** 11=1 |
| UI-MRK | 01=1 02=1 03=1 04=1 05=2 |
| UI-NAV | 01=3 02=3 03=2 04=5 05=3 06=1 07=10 08=2 09=3 10=7 11=1 12=1 13=2 |
| UI-QBAR | 01=1 02=1 03=2 04=10 05=4 06=14 07=1 08=2 09=1 10=1 |
| UI-QCOL | 01=13 02=2 03=2 04=1 05=6 06=1 07=1 |
| UI-REVIEW | 01=1 02=2 03=1 04=1 05=2 06=1 07=1 |
| UI-SEP | 01=33 02=7 |
| UI-SPLIT | 01=2 02=1 03=1 04=2 05=1 06=1 07=3 08=30 09=14 |
| UI-TIMER | 01=5 02=1 03=6 04=2 05=3 06=2 07=1 08=1 09=1 10=1 11=2 12=2 13=1 14=1 15=2 16=2 17=1 18=1 19=1 20=3 21=1 22=2 |
| UI-TYPE | 01=2 02=5 03=8 04=4 05=27 06=2 07=4 08=2 09=8 10=2 |
| UI-UBK | 01=1 02=1 03=1 04=2 05=4 06=4 07=1 08=3 09=1 10=1 11=1 12=4 13=1 14=1 |
| UI-UNK | 01=4 02=2 |
| UI-ZM | 01=1 02=8 03=1 |
| DEC | 01=2 02=35 03=1 04=3 05=7 06=9 07=4 08=1 09=2 10=59 11=5 12=15 13=2 14=2 15=2 16=5 17=14 18=2 19=2 20=9 21=4 22=4 23=2 24=18 25=6 26=7 27=3 28=2 29=6 30=10 31=11 32=23 33=3 34=2 35=2 36=4 37=2 38=10 39=15 40=5 41=187 42=3 43=9 44=2 45=3 46=4 47=7 48=5 49=3 50=8 51=13 52=1 53=38 54=7 55=10 56=8 57=6 58=14 59=6 60=5 61=3 62=1 63=8 64=65 |
| Rulings | R2=7 R10=2 R11=1 R17=2 |

## 2. Flow walk

Every state was inspected in both engines. The rc-1 screenshot names are relative to `<artifacts>/app-e2e/<engine>/screenshots/`, and each name exists under both `chromium-http` and `webkit-http`. My own captures are `<scratch>/out10/screenshots/<engine>/zz-fable--<name>.png`.

| State | rc-1 screenshot | My capture | What I confirmed | Result |
|---|---|---|---|---|
| S0 home | `sittings--01-home.png`, `sittings--01-home-finished.png` | `flow-pointer-S0-home`, `flow-pointer-S0-home-finished` | Own heading and wording, Choose per exam, attempt import, unfinished attempts above available exams, Results on a finished attempt. No sign-in or code field. | Pass |
| S1 setup | `sittings--01-setup.png`, `sittings--01-setup-actions.png` | `flow-pointer-S1-setup-blank`, `flow-pointer-S1-setup`, `probe-setup-begin` | Durations, name field, Standard / Time and a half / Untimed, Practice mode on by default. Begin stays disabled for a blank or whitespace name. Back returns to S0 and clears the name. | Pass |
| S2 Section I intro | `sittings--01-section-i-intro.png` | `flow-pointer-S2-intro` | Off the clock: two minutes spent here left the deadline at Start plus the full section time. | Pass |
| S3 question | `sittings--01-question-1.png`, `sittings--01-split-annotated.png`, `sittings--01-navigator.png` | `flow-pointer-S3-question-1`, `flow-pointer-S3-question-60` | No Back on question 1, Back from question 2, pill jump to 60, Next on 60 opens S4. | Pass |
| S4 Section I review | `sittings--01-review-page.png`, `sittings--05-strict-review-i.png` | `flow-pointer-S4-review`, `flow-keyboard-S4-review`, `strict-S4` | "Check Your Work", full grid, no centre pill, a cell returns to its question. Strict sitting: no Next. | Pass |
| S5 early end, Section I | `sittings--05-early-end-dialog-i.png` | `flow-pointer-S5-early-end-I`, `flow-keyboard-S5-ready` | Opens unticked with End Section disabled. Escape, Close and Return to section each cancel and return focus to Next. | Pass |
| S5 early end, Section II | `sittings--05-early-end-dialog-ii.png` | `flow-pointer-S5-early-end-II` | Same pattern with Section II wording. Confirming opens S10. | Pass |
| S6 scheduled break | `sittings--01-break.png`, `sittings--02-break-ended.png` | `flow-pointer-S6-break`, `flow-keyboard-S6-skip-focused`, `strict-S6-skip`, `strict-S6-resume` | 10:00 with an outlined Skip Break in both modes. At zero the clock holds 0:00 and a yellow Resume Testing Now replaces Skip Break in place (both 44 px high, same position). | Pass |
| S7 | none | none | Retired. `break--section-ii-after-skip.png` and `sittings--02-section-ii-after-resume.png` show S8 directly with the full clock. Never entered in any walk. | Not applicable |
| S8 Section II workspace | `sittings--01-section-ii-start.png`, `sittings--01-part-e.png`, `sittings--01-parts-menu.png`, `workspace--s8-part-b-picker.png` | `flow-pointer-S8-part-A`, `flow-pointer-S8-part-E` | Opens at part A with the full clock, All Sources selected, five response boxes, no Mark for Review, no Back on A. Next on E opens S9. | Pass |
| S9 Section II review | `sittings--01-section-ii-review.png`, `sittings--05-strict-review-ii.png` | `flow-pointer-S9-review`, `strict-S9` | "Section II Parts", five letters, "No answer" as the only legend entry. Strict sitting: no Next. | Pass |
| S10 completion | `sittings--01-completion.png` | `flow-pointer-S10-completion`, `flow-keyboard-S10-return-focused` | Own artwork, Help at the left and Home at the right. Return to Homepage lands on this attempt's Results button. | Pass |
| O1 unscheduled break | `sittings--01-unscheduled-break-dialog.png`, `sittings--01-unscheduled-break.png` | `tool-unscheduled-break-pointer`, `tool-unscheduled-break-keyboard` | Acknowledgment required, the section clock keeps running, Resume Testing restores the question and its answer. | Pass |
| O2 exit | `more--exit-dialog.png`, `sittings--04-home-after-exit-I.png`, `sittings--04-resumed-I.png` | `tool-exit-dialog-pointer`, `exit-home-resumable`, `resume-4-min-late`, `resume-12-min-late` | Fresh acknowledgment required. Resume four minutes past the Section I deadline shows the break at 6:00. Twelve minutes past shows 0:00 with Resume Testing Now. | Pass |
| Time up | `sittings--01-time-up-section-i.png`, `sittings--01-time-up-section-ii.png` | `probe-time-up` | Inert notice, then S6 or S10. Input during the hold is not recorded. | Pass |
| Five-minute notice | `timer--notice-split-1366x768.png`, `timer--notice-workspace-1366x768.png` | `probe-notice-split-1366x768`, `probe-notice-split-1280x768`, `probe-notice-split-960x540`, `probe-notice-section-ii` | Red digits, Hide disabled in place, one notice per section, typing focus kept, nothing covered. | Pass |
| Results | `sittings--01-results-summary.png` | `<scratch>/out6/screenshots/<engine>/form-N-1366x768-sitting.png` from my sweep | Summary, question review and Section II scoring tabs, with the no-official-scale statement. | Pass |
| Extended sitting | `sittings--09-extended-section-II-start.png`, `sittings--09-extended-results-summary.png` | none | 90:00 at the Section II start. Results show 2:15:00 and 1:30:00 used. | Pass |

Other facts from the walks:

- The keyboard-only walk (Tab, Enter, Space and chords) reached S10 from S0 in both engines. Focus lands on the heading at S4, S6, S9 and S10, on the acknowledgment box at S5, and on the Results button on return to S0.
- The document title is `Practice Exam` at all fifteen recorded points of the pointer walk in both engines.
- Paired screenshots: 555 names per HTTP engine, matching exactly. 526 pairs have identical dimensions, and the rest differ by at most 16 px. No pair differs by a ×2 scale.

## 3. Tools

One row per tool of `flow-tools-section-2.md` section 7, then the other operable controls. I operated each myself in both engines on the rc-1 fixture build at 1366×768 unless a size is given.

| Tool | By pointer | By keyboard | What I did and saw |
|---|---|---|---|
| 7.1 Timer visibility | Pass | Pass | Hide and Show by the pill, the chord, the fallback (Control+comma then T), Space and Enter. The deadline never moves. |
| 7.2 Annotate | Pass | **Partial, per F10** | Pointer: select, open the sheet, colour, underline, note, Save, edit, Delete. Keyboard: opens the sheet for an existing selection, reopens a saved highlight with Enter or Space, and operates the whole sheet. Starting a new selection needs a pointer, because there is no reading caret. With no selection the hint "Select some text to annotate." appears. |
| 7.3 Option eliminator | Pass | Pass | Mode toggle, strike and Undo per choice, by button and by chords. |
| 7.4 Mark for review | Pass | Pass | Control, chord, Alt+P, fallback, Space and Enter. The mark shows in the navigator and is stored about 250 ms later. |
| 7.5 Line reader | Pass | Pass | Pointer through More → Assistive Technology. Keyboard by Ctrl+L. Band 66 px, 22 px per Up or Down. |
| 7.6 Zoom | Not applicable | Pass within browser limits | There is no in-app control: zoom is the host's. Ctrl+=, Ctrl+−, Ctrl+0 and the numpad keys reach the page unprevented from a choice, the page body and a source tab. At effective sizes for 125% of 1366×768 and 200% of 1920×1080 every control stays in view with no sideways page scroll. At 200% of 1366×768 (683×384, below the floor) the frame keeps 960×540, shows its one-line notice, and keyboard focus brings Next wholly into view. Real host zoom rests on the rc-1 smoke check `zoom.keys`. |
| 7.7 More menu, Help, Shortcuts, Assistive Technology | Pass | Pass | Five rows with Exit the Exam last. Arrow keys, Home, End, Escape. F1 and the Help chord toggle their views and return focus to More. |
| 7.8 Unscheduled break | Pass | Pass | See O1. Focus returns to More after Resume Testing in both engines. |
| 7.9 Exit | Pass | Pass | See O2. |
| Answer choices | Pass | Pass | Single select, a repeat press clears, chords agree with clicks. |
| Directions | Pass | Pass | Focus goes to the text on open, the content behind is inert, and every dismissal returns focus to Directions. |
| Question menu | Pass | Pass | Ten cells per row: Right moves 1 to 2, Down moves 2 to 12. A cell closes the menu and navigates. |
| Region focus (F6, Shift+F6) | Not applicable | Pass | Header, content, footer in order and back. |
| Split divider | Pass | Pass | Drag is live and clamps at 30 and 70, with a 16 px hit area and `col-resize` cursor. Arrows step five points, Home and End reach the limits, Enter resets. |
| Section II source tabs | Pass | Pass | All Sources plus one tab per source. Left, Right, Home and End. |
| Section II parts menu | Pass | Pass | A jump sets the pill and focuses that part's editor. |
| Response editor | Pass | Pass | Bold, italic, underline, superscript, subscript, special characters, undo, redo, indent. Alt+F10 reaches the toolbar and Escape returns to the text. Cut, Copy and Paste rest on the rc-1 run's `editor.spec.ts`. |

## 4. Deviations

Each proving test passed in both HTTP engines in the rc-1 `app-e2e` run. I also re-ran `break`, `workspace`, `home` and `sittings` on my own rc-1 build, and they passed.

| Deviation | Proving tests at rc-1 | rc-1 result | My own check |
|---|---|---|---|
| **Break skip** (UI-DEV-01, R17, DEC-26) | `break.spec.ts` › "Section I ends › by default review Next opens the early-end dialog; End Section stays disabled until the box is ticked" records UI-DEV-01 and R17. `break.spec.ts` › "the break › at 0:00 Resume Testing Now replaces Skip Break, and Section II waits until it is pressed" records R17. DEC-26 is recorded by seven tests. `sittings.spec.ts` scenarios 1 and 2 run both routes end to end. | Pass, both engines | My pointer and strict walks: Skip Break at 10:00 in both modes, Section II opens at part A with the full clock, once. |
| **Early section end** (UI-DEV-02, R10, DEC-25) | The same `break.spec.ts` test records UI-DEV-02 and R10 for Section I. `workspace.spec.ts` › "the Section II review page (#92, S9) › S9 Next opens the early-end confirmation; End Section after the acknowledgment ends the exam" records both for Section II. `break.spec.ts` › "with Practice mode off the review page offers no way to end the section" records the negative case. `sittings.spec.ts` scenario 5 covers allowed and disallowed. | Pass, both engines | Allowed in my pointer walk with every cancel path. Refused in my strict walk on S4 and S9. |
| **Results screen** (own addition: local completion, results, self-scoring and review) | `results.spec.ts`, 23 tests per engine, including "every number equals the engine's scoring of the scripted fx-full attempt", "a fully judged attempt shows F/14 and the composite with its formula", "the no-official-scale statement is on the summary and in print, which shows the summary alone" and "the answers file is never requested during a sitting and is requested when Results opens". `completion.spec.ts`, 21 tests per engine. `sittings.spec.ts` scenarios 1 and 9. | Pass, both engines | In my sweep, all ten sittings on the released forms reached Results, and each displayed score equals a direct count against the key. |
| No entry steps (UI-DEV-03, R11, DEC-18) | `home.spec.ts` › "cards are named by form, titles are drawn as text and no screen carries a mark" | Pass, both engines | See section 5. |

## 5. Rulings R2 and R11

**R2, separator.** The computed tokens equal `specs/ui/decisions.md` in both engines:

| Token | decisions.md | Computed at rc-1 |
|---|---|---|
| Thickness | 2 px | `2px` |
| Colour sequence | `#0e7c86 #e2a21b #d4523d #4a4fb0 #3e9a4b` | the same five, in that order |
| Dash rhythm | 28 4 10 4 18 4 6 4 14 4 px (96 px period) | `28px 4px 10px 4px 18px 4px 6px 4px 14px 4px` |

I also read the pixels. At 1920×1080 the header rule and the footer rule are each 1920×2 px and flat, with 200 runs: 20 periods of dashes 28, 10, 18, 6 and 14 px with 4 px gaps, in token colour order. The question-bar rule is 664×2 px with 7 scaled periods. All three are `aria-hidden`. R2 is recorded seven times per engine in the rc-1 run.

**R11, no imitation of entry steps.** No screen shows a check-in, room-code or start-code step.

- My scan read the visible text, accessible names, titles and image sources of S0, S1, S2, S3 (with Directions, Help, Shortcuts and Assistive Technology), S4, S5, S6, S8, S9, S10 and Results on the fixture build: 0 hits in both engines. There is no password field anywhere.
- The same scan on all five released forms, 83 screens each in both engines, with the entry-step pattern applied to the screens that carry no exam content: 0 hits.
- OCR of every unique screenshot in the evidence found no such wording.
- S0 and S1 are the app's own home and setup screens, as DEC-18 rules.

## 6. Owner marks

**None found** (College Board, AP as a mark, Bluebook) in any screenshot, built file name, window title or desktop metadata.

| Where | How I checked | Result |
|---|---|---|
| rc-1 browser screenshots | OCR of all 1,046 unique PNGs behind the 1,159 files in the e2e, matrix and smoke evidence, plus a visual pass over 36 flow states per engine | 0 hits. One "Sat" was OCR noise from a narrow column, checked by eye. |
| Released content in the browser | DOM scan of 83 screens per form, five forms, both engines; OCR of the 405 released-content screenshots at 1366×768 from my sweep; visual pass over ten of them | 0 hits |
| Desktop screenshots | Viewed the Plasma release capture (title bar in view) and the smoke launch capture (page only) | Window title "Practice Exam", cards "Practice Exam 1" to "Practice Exam 3" in view, own icon, own home page |
| Window title | Matrix check "window: title is Practice Exam" in 14 of 14 rows; "page: document title is Practice Exam" in the 10 rows that run it; smoke `identity.title` | Pass |
| Desktop metadata | Unpacked the release AppImage: `practice-exam.desktop` has `Name=Practice Exam`, `Comment=Offline practice exams`, `Exec=practice-exam`, `Icon=practice-exam`, `StartupWMClass=practice-exam`. `tauri.conf.json` has product name and window title "Practice Exam". | No mark |
| Built file names | 1,308 files in the AppImage, 191 members of `release.zip`, 56 files of the fixture build and the release build | No mark in any name |
| Built text | Case-insensitive search of the release build, the fixture build, the AppImage binary strings and `usr/share` for the owner names, plus a standalone `AP` token search | 0 hits |
| Catalogue titles | Release catalogue and the matrix's page record | "Practice Exam 1" to "Practice Exam 5" (R14), with hashes equal to `CANDIDATE.md` |

One thing to know, not a mark: the bundle identifier `dev.apcyprep.practice` and the library `libapcy-relocate.so` contain the project's own abbreviation. Neither appears in a window title, a desktop entry name or any screen.

## 7. Green runs

All from `<artifacts>/evidence.json` (SHA-256 `0dc7f7df…439b`) and the logs. I recomputed every SHA-256 below and each equals the value in `evidence.json` and `CANDIDATE.md`.

| Item | Result at rc-1 | SHA-256, recomputed | Match |
|---|---|---|---|
| `release.zip` | 163,953,179 bytes | `f0569ace313b5e506076a1fc798953e723f79ca904cca6b1ed24740fc035adcf` | Yes |
| Release AppImage | 155,798,008 bytes | `8317d72b28071d624b8ff9ac6ff52064fafc00d087bdc92cb2ffa692df6dd74f` | Yes |
| `app` log | exit 0 | `8d954e69e8f9696947008891a0584c7b9844fe078c482b18ef69a98b3ce8e3b0` | Yes |
| `app-e2e` log | exit 0 | `be405326b95078e08aba9542a4bdb8d70eba45333d08ec9d4070688d159975d4` | Yes |
| `desktop-smoke` log | exit 0 | `37772361f1b1d55f6b7453bbacf058b4592a89691f76e25144350e540f065382` | Yes |
| `desktop-bundle-and-evidence` log | exit 0 | `fb26d644ecde103b5dffc89dfade42a1185912c564a0494180c5b1f68b168f90` | Yes |
| `content`, `guard`, `pdf`, `release` logs | exit 0 each | `fadf13d7…25d7`, `6c04caa2…7ad3`, `13ff48ae…d9a3`, `fa057eb2…3760` | Yes |

**`app`.** The log reads "Test Files 64 passed (64)" and "Tests 1561 passed (1561)". The Node tests are 14 plus 1, all passing. Six parallel checks passed and five release exams were rendered. It passed on its third attempt. The two earlier attempts failed for harness reasons recorded in the staging summary: the first container had no `uv`, and in the second six parity tests hit the 5 s timeout while the host load was above 120.

**`app-e2e`.** One invocation, retries 0, Playwright 1.66.0, Chromium 160.0.8195.19 and WebKit 27.2.

| Project | Passed | Failed | Flaky | Skipped |
|---|---:|---:|---:|---:|
| chromium-http | 609 | 0 | 0 | 5 |
| webkit-http | 609 | 0 | 0 | 5 |
| chromium-file | 8 | 0 | 0 | 0 |

I confirmed this from `results.json`: 1,236 test entries, each with one result at retry 0; 1,226 expected, 10 skipped, 0 unexpected, 0 flaky. The ten skips are four native-only download-guard cases and one opt-in seeded failure per HTTP engine. The four native cases are covered by the smoke (`blob.own-marked`, `blob.unmarked`, `blob.other-origin`, `blob.non-uuid`, all passing).

**Desktop matrix.** 14 of 14 rows passed, 318 of 318 checks: Ubuntu 22.04, Debian 12, Fedora 45 and Alpine 3.25 with 32 checks on the development build and 24 on the release build each; Fedora 45 Plasma on Wayland with 21 each; and Fedora 45 space and tab path rows with 13 each. The release rows include "page: the packaged release catalogue and rendered content match". The run also records 41 Rust tests, 9 relocation checks and 2 AppImages built.

**Desktop smoke.** 46 passed, 0 failed, 0 gaps, 0 skipped. It ran on the development AppImage with the synthetic fixtures (identifier `dev.apcyprep.practice.dev`). The release AppImage is covered by the seven release rows of the matrix.

**My own re-runs on my byte-identical rc-1 build.** The thirteen repository suites tied to earlier findings (`mark-focus`, `picker-placement`, `reader-focus`, `reader-split`, `timer`, `blocks`, `sittings`, `break`, `workspace`, `home`, `flow-coverage`, `tools-coverage`, `visual-coverage`) passed 237 of 237 in each HTTP engine.

### Released forms at rc-1

The rc-1 evidence does not hold a five-form browser sweep. The last recorded one (#98) ran at `b74b95d`. Its `app/src`, `app/e2e`, `exams` and `specs/ui` trees are identical to rc-1 (I compared the tree hashes), and the only later changes under `app/` are two packaging scripts. I still re-ran it rather than inherit it.

| Form | Hash | Rows passed, both engines | Break route | Results score |
|---|---|---:|---|---|
| exam-1 | `7d3b6ad1…` | 322 of 322 | skip | 18/60 in both engines |
| exam-2 | `14efd829…` | 322 of 322 | wait and resume | 18/60 |
| exam-3 | `2652418e…` | 322 of 322 | skip | 16/60 |
| exam-4 | `544ffa83…` | 322 of 322 | wait and resume | 14/60 |
| exam-5 | `381479eb…` | 322 of 322 | skip | 12/60 |

- 30 Playwright cases passed, and the repository's `report.ts` reconciled 1,610 of 1,610 rows with 0 problems.
- Each engine has 405 rows at 1366×768 and 400 at 1920×1080: 300 questions, 30 sources and 70 prompts per size, plus five timed sittings.
- UI-CHOICE-01 was asserted 600 times per engine, DEC-55 60 times and DEC-56 140 times.
- The only console output was Playwright's own WebKit screenshot diagnostic, 805 times, which the harness records separately.
- The released forms run 80:00 and 50:00, as DEC-22 states.

Limit of this re-run: the reference packages came from the kept release build, not from a fresh compilation. The comparison of build against compilation at rc-1 is the `app` run's release-content check, and the five hashes equal `CANDIDATE.md`.

## 8. Finding ledger

| Finding | From | Status at rc-1 | Basis |
|---|---|---|---|
| F1 hosted `app` and `app-e2e` never ran | Fable | **Ruled on #99**: local runs replace hosted runs | Both local runs are green at rc-1 with recorded commands, image digests, counts and matching log hashes (section 7). |
| F2 no desktop shell at the reviewed commit | Fable | **Ruled on #99**: Linux only | The Linux AppImage exists at rc-1. Matrix 14 of 14, smoke 46 of 46, title and owner-mark checks verified (sections 6 and 7). |
| F3 and A1 wide logs wrap (DEC-41) | Fable, Astra | **Fixed, verified by me** | Logs compute `white-space: pre` and scroll inside their block. Q5 at 1280×800: client 662, scroll 1,656 (Chromium) and 1,737 (WebKit), travel to the end, every row on one line. S8 at a 30% split: Source 1 travels 286 and 298 px, the table 291 and 270 px. Row numbers stay pinned and out of the selection, and the offset survives a tab change. Wrapped rows: 0 of 6 at 1366×768 and 960×540. |
| F4 three IDs with no assertion or manual check | Fable | **Ruled on #99** | UI-DLG-13 and UI-MORE-10 not applicable, UI-FOCUS-02 accepted as not measurable as built. I re-checked the as-built conditions (section 1). |
| F5 five-minute notice covers controls | Fable | **Fixed, verified by me** | At 1366×768, 1280×768 and 960×540 the notice sits at y 94 to 158 and the content moves below it: zero overlap, and Mark for Review takes a click. In Section II the tabs move from y 86 to y 166 while it shows and return on dismissal. |
| F6 and A2 traceability of R10, R17, UI-DEV-01, UI-DEV-02, UI-FRQ-01, UI-KEY-21 | Fable, Astra | **Fixed, verified by me** | In the rc-1 shards R10 has 2 calls per engine, R17 2, UI-DEV-01 1, UI-DEV-02 3 (both positive paths and the negative one), UI-FRQ-01 1 and UI-KEY-21 2, each in a passing test that exercises the behaviour named (section 4). |
| F7 time-up notice had no decision | Fable | **Fixed, verified by me** | `decisions.md` now has the timed-expiry paragraph (600 ms and 1,500 ms inert holds). In my probe, input during the hold was not recorded and the phase had already changed. |
| F8 "immediately" against the 250 ms save window | Fable | **Fixed, verified by me** | `decisions.md` now states the 250 ms window. Measured: storage empty at once, the answer stored after about 252 and 257 ms, the mark after about 249 and 244 ms. |
| F9 four gaps in the screenshot evidence, and release coverage | Fable | **Fixed, verified by me**; release coverage ruled to come from rc-1 evidence | Setup actions, the S8 picker and equal-scale pairs are all present. R14 titles verified in the release catalogue, the matrix page record and the Plasma capture. Packaging is in the `app` and desktop runs. Released sittings and the five-form sweep I re-ran myself (section 7). |
| F10 Annotate cannot start from the keyboard alone | Fable | **Ruled on #99**: accepted as specified | `decisions.md` marks keyboard coverage as partial. The behaviour at rc-1 is as ruled (section 3). |
| M1 to M4 saved-mark focus beside pinned numbers | Fable, browser recheck | **Fixed, verified by me** | A log mark hidden 4 px (Chromium) and 2.8 px (WebKit) behind the gutter comes to a 3 and 3.2 px gap on Tab, with its start hit-testable and a 3 px `#9095d1` outline, repeatably. A table mark hidden 20 px comes to a 10 and 3 px gap. A click on the mark start opens the sheet. `mark-focus.spec.ts` passes in both engines. |
| Picker item E: name and code hidden at 960×540 and on Part E | Fable, browser recheck | **Fixed, verified by me** | At 960×540 on parts A to E, by pointer and by keyboard, the character name and code are inside the viewport and hit-testable on opening every time. `picker-placement.spec.ts` passes. |
| O1 and O2 test objections (reader measurements) | Fable, browser recheck | **Fixed, verified by me** | The changed `reader-focus.spec.ts` and `reader-split.spec.ts` pass in both engines on my build, as in the rc-1 run. |
| Signed manual checks for the three zero IDs | Astra | **Ruled on #99** | Same as F4. |
| WebKitGTK notes from the earlier #99 comments: a 29 px overlap, a row number scrolled offscreen at 200% on an oversized mark, one startup timeout | Earlier #99 comments | **Closed by later evidence; the residual is native-only and not re-run by me** | The overlap was the saved-mark focus defect, fixed with M1 to M4. The other two were seen on a development overlay before rc-1 and were never raised as findings. The rc-1 matrix launched 14 of 14 rows with no startup failure. |

No other finding appears in the earlier reports, and I raise no new one.

## Observations, none blocking

1. **Sweep evidence is not kept with the candidate.** The staging summary lists eight runs, and the five-form sweep is not one of them. My re-run closes the gap for this review. Keeping the sweep output beside the other rc-1 artifacts would let a later reader check it without re-running.
2. **The Directions chord does nothing from inside a response editor.** This is by design: `decisions.md` says native editing wins in typing fields, `app/README.md` documents it, and `keys.spec.ts` asserts it under DEC-64. The Directions control and F6 still reach the panel.
3. **Zoom in from a response editor is Ctrl+= without Shift.** Ctrl+Shift+= there is the editor's superscript (UI-KEY-15). The spec holds both rows, and the smoke's zoom check uses Ctrl+=.
4. **An Escape sent in the same frame as the click that opens More is not seen by the menu.** The first row takes focus just after the menu appears. At 0 ms the first Escape missed in 7 of 18 scripted runs and a second closed it. At 50 ms and longer it closed in 72 of 72. A person cannot press that fast, so I do not count it as a defect.
5. **The `app` parity tests sit near the 5 s limit on a loaded host.** This is a timing risk for future local runs, not an assertion failure.
6. **115 requirement IDs rest on a single call per engine.** The criterion is met. A regression in one of those tests would remove the only assertion for its ID.

## What I could not check

- **Real host zoom and native WebKitGTK behaviour.** I did not launch the AppImage myself. Those rest on the kept rc-1 matrix and smoke, whose reports and hashes I verified.
- **The smoke on the release binary.** The 46 checks ran on the development AppImage. The release AppImage has the matrix's launch, title, catalogue, storage, export and dialog checks only.
- **A fresh compilation of the five packages** as the sweep's reference, for the reason given in section 7.
- **The focused ring colour under the Directions scrim** (UI-FOCUS-02). It does not exist as built.
- **Screen readers and other assistive technology.** I checked roles, names, focus and `inert` state, not spoken output.
- **macOS and Windows.** Out of scope by the #99 ruling.
- **PDF contents in `release.zip`, anything under `audits/`, and any comparison with the real exam app.** Out of this gate or out of my room.

## Verdict

**Accept.** At rc-1 the app does what the clean specs and the decisions say, screen by screen:

- Coverage is 314 of 314 with the three #99 rulings applied.
- Every flow state conforms in both engines.
- Every tool operates by pointer and by keyboard, with Annotate's keyboard coverage partial as ruled.
- The three deviations are implemented as ruled and proven by passing tests.
- The separator uses the recorded tokens, and no screen imitates an entry step.
- No owner mark appears anywhere I could look.
- The `app` and `app-e2e` runs are green, with every recorded hash reproduced.
- No finding is open.
