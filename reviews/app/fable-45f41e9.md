# B4.4 (#99) app fidelity gate: Fable browser-stage review

- **Commit reviewed:** `45f41e9b1de4423b2bd7ddb111c68dd4eb406223` ("Exercise practice tools and Section II decisions in both browser engines (#99)")
- **Date:** 2026-12-19
- **Reviewer:** Fable, independent review sub-agent, clean room
- **Status:** review only. **This is not a release signoff.**

## 1. Result

The gate is **not met** at this commit. Two acceptance criteria cannot be satisfied by anything in the tree, and the browser build departs from one decision.

| # | Finding | Severity | Criterion it blocks |
|---|---|---|---|
| F1 | Hosted CI never ran on this commit: `app` and `app-e2e` both show failure | Gate | "`app` and `app-e2e` green at the accepted commit" |
| F2 | No desktop shell exists at this commit, so none of the ADR 0002 scope can be checked | Gate | `desktop-bundle`, Linux smoke, macOS checklist, native window title |
| F3 | Logs and code wrap; DEC-41 rules horizontal scrolling | Medium | "no open finding" |
| F4 | Coverage is 311 of 314; three ids have neither an assertion nor a signed manual check | Medium | "100% of measured, documented and decided requirements" |
| F5 | The five-minute notice covers controls in both split layouts | Medium-low | "no open finding" |
| F6 | R10 and R17 are never recorded under their own ids; UI-DEV-02 records only its negative case | Low | "each deviation listed with the test that proves it" |
| F7 | The time-up hand-off notice has no requirement or decision | Low | documentation |
| F8 | DEC-33 and DEC-37 say "immediately"; the build saves after a 250 ms window | Low | documentation |
| F9 | Four gaps in the screenshot evidence | Low | evidence |
| F10 | Annotate cannot start from the keyboard alone | Low, decision needed | tool table |

What passed: the build is the reviewed commit, the fixture browser run is clean in both engines, every flow state conforms in both engines, the separator is the decided token set in all three places, no owner mark or entry-step imitation appears anywhere, the document title is `Practice Exam` in every state, and no stale id exists. Details follow.

## 2. Method and clean room

I worked from a `git archive` of `45f41e9` with `audits/` excluded, in scratch under `<scratch>/`. I did not open `audits/`, any reference material, `reviews/app/annotations`, the other `reviews/` folders, any other review or agent report, or any other file in the briefs folder. I made no checkout edits, no GitHub writes, no delegates and no PRs. GitHub was read only for issue #99, the state of issue #133 and the CI runs of this commit.

Sources used:

1. Clean specs: `specs/ui/decisions.md`, `specs/ui/flow-tools-section-2.md`, `specs/ui/shell-and-section-1.md`, `specs/ui/requirements-shell.yaml`, `specs/ui/requirements-flow.yaml`.
2. Decisions: `docs/decisions/ui-unknowns.md`, `docs/decisions/practice-and-results.md`, ADR 0002 sections 5, 7, 12 and 13.
3. The fixture-only browser evidence in `<evidence>/recheck/browser/` (run `5587d9c1-7d3c-4eff-b6c1-6332670dcf2b`, started 2026-12-19T06:15:32Z): 1005 PNGs, `results.json`, `requirement-coverage.json` and the coverage shards.
4. My own offline operation of this build: a Playwright spec I wrote in scratch, run in the offline container (no network, read-only tree, two workers) against Chromium and WebKit.

How far the verification goes, stated plainly:

- **All 314 requirements and 64 decisions** were checked against the coverage data, per id and per engine. I read the three #99 coverage specs in full and sampled check bodies in the others; the checks compare against the YAML records and are not padding.
- **I did not re-derive all 314 measurements myself.** My own run exercises the flow, every tool, the separator, the owner-mark scan and seven probes: 45 tests, all passing in both engines. Section 8 marks which decisions I exercised and which rest on the evidence run alone.
- Two of my 45 tests failed on first run through my own mistakes (a wrong role selector, and reading storage before the 250 ms save window closed). I corrected the probes and re-ran them. Neither was a defect in the app, though the second led to F8.

## 3. Build identity and the evidence run

| Check | Result |
|---|---|
| Evidence worktree HEAD | `45f41e9`, clean |
| My build from the archive vs the evidence `app/dist` | byte-identical, 56 files, sha256 lists equal |
| Fixture only | yes: `fx-mini` (8 questions) and `fx-full` (60 questions, 90 and 60 minutes) |
| Browser run | 1128 expected, 0 unexpected, 0 flaky, 10 skipped |
| Per project | `chromium-http` 560 passed and 5 skipped, `webkit-http` 560 passed and 5 skipped, `chromium-file` 8 passed |
| Engines | Chromium 160.0.8195.19, WebKit 27.2 (Playwright 1.66.0) |
| Screenshots | 1005: 501 per HTTP engine with identical names, 3 from `chromium-file` |
| Unit and static checks (`app.log`) | 64 files, 1540 tests passed; lint, type-check and keymap check passed |
| Release tree (`release.log`) | passed: 41 files, 0 exams, no Python |

The 10 skips are the same five tests in each HTTP engine: four "blob opened as a document … does not replace the UI" tests, marked `fixme` because they need the Tauri navigation guard, and the opt-in seeded failure.

## 4. Requirement and decision coverage

`requirement-coverage.json`: 314 defined, **311 asserted**, 0 asserted ids undefined, 66 decisions and rulings checked.

| Basis | Asserted | Defined |
|---|---|---|
| measured | 98 | 100 |
| documented | 116 | 117 |
| unknown (decided) | 63 | 63 |
| unverified (decided) | 34 | 34 |

- Every asserted id is asserted in **both** HTTP engines. None is single-engine.
- All 97 unknown and unverified ids are owned by exactly one decision; decisions own 120 ids with no duplicate owner.
- All of DEC-01 to DEC-64 record assertions in both engines (table in section 8).
- The 66 "decisions and rulings" are DEC-01 to DEC-64 plus R2 and R11. R10 and R17 are absent (F6).
- 118 ids carry one or two assertions per engine. That is thin but not a failure.

The three unasserted ids (F4):

| Id | Basis | Why nothing asserts it | Record of the absence |
|---|---|---|---|
| UI-DLG-13 | documented | The reference move-on dialog's Next pill. The app uses End Section (UI-DLG-14) under R10 and DEC-25 | Absence is asserted, but under DEC-25 in `visual-coverage.spec.ts` |
| UI-MORE-10 | measured (47 percent) | The conditional reference panel, omitted by DEC-15 | Absence is covered by DEC-15 checks only |
| UI-FOCUS-02 | measured (`#6a6fab` ± 8) | The dimmed ring seen through the Directions scrim. DEC-21 holds focus above the scrim, so no ring sits under it | None under this id |

No signed manual check for any of the three exists in the tree. The criterion is literal: 100% with an assertion or a signed manual check.

## 5. Flow walk

Every state was inspected in **both** engines. Evidence screenshots are named relative to `recheck/browser/screenshots/<engine>/`; the same file name exists under `chromium-http/` and `webkit-http/`. My own run's screenshots are scratch (`<scratch>/out/screenshots/<engine>/zz-fable--<name>.png`) and are named for traceability only.

| State | Evidence screenshot | My run | What I confirmed | Result |
|---|---|---|---|---|
| S0 home | `sittings--01-home.png`, `sittings--01-home-finished.png`, `more--home-after-exit.png` | `flow-pointer-S0-home`, `flow-pointer-S0-home-finished` | Own heading and wording, Choose per exam, unfinished attempts above available exams, Results on a finished attempt. No sign-in or code field | Pass |
| S1 setup | `sittings--01-setup.png` | `flow-pointer-S1-setup-blank`, `flow-pointer-S1-setup`, `probe-setup-begin` | Durations, Name field, Practice mode on by default, Begin disabled for blank and whitespace-only names, Back returns to S0 and clears the name | Pass; see F9 |
| S2 Section I intro | `sittings--01-section-i-intro.png` | `flow-pointer-S2-intro` | Untimed: two minutes spent here left the Section I deadline at Start plus 90:00 | Pass |
| S3 question | `sittings--01-question-1.png`, `sittings--01-marked.png`, `sittings--01-eliminated.png`, `sittings--01-annotated-stem.png`, `sittings--01-split-annotated.png`, `sittings--01-navigator.png`, `sittings--01-directions.png`, `sittings--01-more-menu.png` | `flow-pointer-S3-question-1`, `flow-pointer-S3-question-60` | No Back on question 1, Back from question 2, pill jump to 60, Next on 60 opens S4 | Pass |
| S4 Section I review | `sittings--01-review-page.png`, `sittings--05-strict-review-i.png` | `flow-pointer-S4-review`, `flow-keyboard-S4-review`, `strict-S4` | "Check Your Work", full grid, no centre pill, Back to question 60, a cell returns to its question. Strict sitting: no Next | Pass |
| S5 early end, Section I | `sittings--05-early-end-dialog-i.png` | `flow-pointer-S5-early-end-I`, `flow-keyboard-S5-ready` | Opens unchecked, End Section disabled until the box is ticked. Escape, Close and Return to section each cancel and return focus to Next | Pass |
| S5 early end, Section II | `sittings--05-early-end-dialog-ii.png` | `flow-pointer-S5-early-end-II` | Same pattern with Section II wording; confirming opens S10 | Pass |
| S6 scheduled break | `sittings--01-break.png`, `sittings--02-break-ended.png` | `flow-pointer-S6-break`, `flow-keyboard-S6-skip-focused`, `strict-S6-skip`, `strict-S6-resume` | Skip Break outlined at 10:00 in both modes. At zero the clock holds 0:00 and Resume Testing Now replaces Skip Break in place (both 44 px high at x 601.8, y 518). Double activation starts Section II once | Pass |
| S7 | none | none | Retired by DEC-20. Never entered in any walk | Not applicable |
| S8 Section II workspace | `sittings--01-section-ii-start.png`, `sittings--01-parts-menu.png`, `sittings--01-part-e.png` | `flow-pointer-S8-part-A`, `flow-pointer-S8-part-E` | Opens at part A with the full 60:00, All Sources selected, five response boxes, no Back on A, Next on E opens S9 | Pass; see F3 |
| S9 Section II review | `sittings--01-section-ii-review.png`, `sittings--05-strict-review-ii.png` | `flow-pointer-S9-review`, `strict-S9` | "Section II Parts", five letters, "No answer" as the only legend entry. Strict sitting: no Next | Pass |
| S10 completion | `sittings--01-completion.png` | `flow-pointer-S10-completion`, `flow-keyboard-S10-return-focused` | Own artwork, Help left and Home right, Return to Homepage lands on the attempt's Results button | Pass |
| O1 unscheduled break | `sittings--01-unscheduled-break-dialog.png`, `sittings--01-unscheduled-break.png` | `tool-unscheduled-break-pointer`, `tool-unscheduled-break-keyboard` | Acknowledgment required, section clock keeps running (90 s away cost 90 s), Resume Testing restores question 7 and its answer | Pass |
| O2 exit | `more--exit-dialog.png`, `sittings--04-home-after-exit-I.png`, `sittings--04-resumed-I.png` | `tool-exit-dialog-pointer`, `exit-home-resumable`, `resume-4-min-late`, `resume-12-min-late` | Fresh acknowledgment required. Resume four minutes past the Section I deadline shows the break at 6:00; twelve minutes past shows 0:00 with Resume Testing Now | Pass |
| Time up | `sittings--01-time-up-section-i.png`, `sittings--01-time-up-section-ii.png` | `probe-time-up` | Inert notice, then S6 or S10. Input during the hold is not recorded | Pass; see F7 |
| Five-minute notice | `timer--timer-warning-message.png`, `timer--section-ii-timer-warning-message.png` | `probe-notice-split-1366x768`, `probe-notice-split-1280x768`, `probe-notice-split-960x540`, `probe-notice-section-ii` | Red digits, Hide disabled in place, one notice per section, typing focus kept | Pass on DEC-24's letter; see F5 |

The keyboard-only walk (Tab, Enter, Space and chords, no pointer) reached S10 from S0 in both engines. Focus lands on the heading at S4, S6, S9 and S10, on the acknowledgment box at S5, and on the attempt's Results button on return to S0.

The document title is `Practice Exam` at all fifteen recorded points of the pointer walk, in both engines.

## 6. Tools

One row per tool of `flow-tools-section-2.md` section 7, plus the other operable controls. "Mine" means my own run, both engines unless noted.

| Tool | By pointer | By keyboard | Notes |
|---|---|---|---|
| 7.1 Timer visibility | Pass | Pass | Chord, fallback (Control+comma then T), and Space or Enter on the pill. The deadline never moves |
| 7.2 Annotate | Pass | **Partial** | Pointer: select, open sheet, colour, underline, note, Save, edit, Delete. Keyboard: opens the sheet for an existing selection, reopens a saved highlight with Enter or Space, operates the whole sheet. A new selection needs a pointer (F10). With no selection the hint "Select some text to annotate." appears |
| 7.3 Option eliminator | Pass | Pass | Separate stops per DEC-12. Transitions match DEC-35 and DEC-36 |
| 7.4 Mark for review | Pass | Pass | Control, chord, Alt+P, fallback, Space and Enter. Mark appears in the navigator. Stored within the save window (F8) |
| 7.5 Line reader | Pass | Pass | Pointer through the Assistive Technology switch; keyboard by chord. Band 66 px, 22 px per Up or Down |
| 7.6 Zoom | Not applicable | **Not testable** | No in-app control by design (DEC-02 uses the host's zoom). The browser evidence shrinks the effective viewport and proves the keys pass through unprevented. Real zoom is a native blocker (section 11) |
| 7.7 More menu, Help, Shortcuts, Assistive Technology | Pass | Pass | Five rows, Exit the Exam last. Arrow keys, End, Escape. F1 and the Help chord toggle their views and return focus to the invoker; a navigation chord pressed behind the modal did nothing |
| 7.8 Unscheduled break | Pass | Pass | See O1 |
| 7.9 Exit | Pass | Pass | See O2 |
| Answer choices | Pass | Pass | Single select, repeat clears, chords agree |
| Directions | Pass | Pass | Focus on the text at open, content behind is blocked, every dismissal returns focus to Directions |
| Question menu | Pass | Pass | Ten cells per row: Right moves 1 to 2, Down moves 2 to 12. A cell closes and navigates |
| Region focus (F6, Shift+F6) | Not applicable | Pass | Header, content, footer in order and back; fallback reaches the same regions |
| Split divider | Pass | Pass | Drag is live (40 read mid-drag) and clamps at 30 and 70; double-click resets to 50; `col-resize` cursor, 16 px hit area. Arrows step five points, Home and End reach the limits, Enter resets |
| Section II source tabs | Pass | Pass | All Sources plus six source tabs; Left, Right, Home and End |
| Section II parts menu | Pass | Pass | Jump to part C sets the pill and focuses its editor |
| Response editor | Pass | Pass | Bold, italic, underline, superscript, subscript, special characters, undo, redo, indent. Tab reaches the toolbar, Escape returns to the text. Cut, Copy and Paste rest on the evidence run only |

Two engine differences seen in my run, neither a defect:

- After a **pointer** Resume Testing, focus is on More in Chromium and on the body in WebKit. WebKit does not focus a button on click, so there was no opener to return to. The keyboard path returns focus to More in both.
- In Chromium the More menu's first item takes focus a moment after the menu appears. Settled focus is identical in both engines.

## 7. Deviations and the tests that prove them

Test names are from the evidence run; each passed in both HTTP engines.

| Deviation | Proving tests | Comment |
|---|---|---|
| UI-DEV-01, break skip (R17, DEC-26) | `break.spec.ts` "Section I ends > by default review Next opens the early-end dialog; End Section stays disabled until the box is ticked" records UI-DEV-01. DEC-26 is recorded by seven tests in `break.spec.ts` and `directions.spec.ts`. `sittings.spec.ts` scenario 1 (skipped break) and scenario 2 (break waited out) | The UI-DEV-01 check body is only "the title is Section II"; the surrounding test and the DEC-26 tests carry the proof. Confirmed by my F1 and F3 walks |
| UI-DEV-02, early end (R10, DEC-25) | `break.spec.ts` "with Practice mode off the review page offers no way to end the section" is the only test recording UI-DEV-02. The positive path is recorded under DEC-25 by six tests and by `sittings.spec.ts` scenario 5 | See F6. Confirmed by my F1 (allowed) and F3 (disallowed) walks |
| UI-DEV-03, entry (R11, DEC-18) | `home.spec.ts` "cards are named by form, titles are drawn as text and no screen carries a mark"; `flow-coverage.spec.ts` "a name and practice options suffice…" for UI-FLOW-10 | The home test reads Home, Setup, the intro and question 1. My P5 probe extends the scan to S4, S6, S8, S9, S10 and Results |
| Timing choice (B3.1 deviation 3) | `home.spec.ts` setup table including "time and a half, practice off"; `flow-coverage.spec.ts` checks the 1.5× Section I clock; `sittings.spec.ts` scenario 6 (untimed); `break.spec.ts` "untimed sittings confirm too, with no warning about lost time" | No evidence test and no walk of mine runs a 1.5× sitting past Section I (section 10) |
| Exit and self-service resume (B3.1 deviation 5, DEC-28, DEC-29) | `more.spec.ts` "the exit dialog needs a fresh acknowledgment; Exit returns home and Resume restores position, ans…"; `sittings.spec.ts` scenario 4; `break.spec.ts` "reload keeps the break…" | Confirmed by my F4 |
| Local completion, no submission (B3.1 deviation 6, DEC-30, DEC-31) | `completion.spec.ts` and `results.spec.ts` (eight tests record DEC-30, eleven record DEC-31), `sittings.spec.ts` scenario 7 (storage blocked) | Failure paths rest on the evidence run only |
| Results, self-scoring and review (B3.1 deviation 7) | `results.spec.ts`: "every number equals the engine's scoring of the scripted fx-full attempt", "a fully judged attempt shows F/14 and the composite with its formula", "the no-official-scale statement is on the summary and in print…", "a criterion not yet judged shows as unscored, and clearing one withholds points and the composite", "the answers file is never requested during a sitting and is requested when Results opens", "filters combine and the count shown matches the list", "each reviewed question shows its unit, topic and LO id, and its answers cannot be changed" | Screenshots `results--summary.png`, `results--review-wrong-question.png`, `results--self-scoring-part-A.png` inspected |
| Assistive Technology panel (DEC-16), shortcuts (DEC-64) | `more.spec.ts` "Help, Shortcuts and Assistive Technology open scrollable views that return focus to More"; DEC-64 is recorded by 65 tests | Confirmed by my tool runs |

## 8. Decisions

"Tests" is the number of distinct evidence tests recording the id, identical in both HTTP engines. "Mine" names my own check where I exercised the decision; "evidence only" means I relied on the evidence run.

| Decision | Tests | Mine | Result |
|---|---|---|---|
| DEC-01 header and rule | 2 | P3: rule at y 84 to 86 | Pass |
| DEC-02 zoom range | 26 | evidence only; native blocker | Pass in browser, untested natively |
| DEC-03 zoom persistence | 1 | evidence only; native blocker | Pass in browser, untested natively |
| DEC-04, 05, 06 type faces | 3, 7, 5 | evidence only | Pass |
| DEC-07 section titles | 4 | F1 screenshots | Pass |
| DEC-08 operating labels | 1 | More tool | Pass |
| DEC-09 Annotate label | 2 | screenshots | Pass |
| DEC-10, 11 focus ring and states | 32, 5 | evidence only | Pass |
| DEC-12 separate keyboard stops | 6 | eliminator by keyboard | Pass |
| DEC-13 Back and Next | 2 | F1 | Pass |
| DEC-14 one panel at a time | 2 | evidence only | Pass |
| DEC-15 no Reference or Calculator | 2 | screenshots | Pass |
| DEC-16 Assistive Technology | 5 | line reader by pointer | Pass |
| DEC-17 Help and Shortcuts | 10 | More tool | Pass |
| DEC-18, 19, 20 home, setup, intro | 2, 2, 9 | F1, F3 | Pass |
| DEC-21 Directions panel | 4 | Directions tool | Pass |
| DEC-22 clock format | 4 | F1, F4 (partial) | Pass |
| DEC-23 timer visibility | 2 | timer tool | Pass |
| DEC-24 five-minute notice | 7 | P1, P2 | Pass on its letter; **F5** |
| DEC-25 early end | 6 | F1, F3 | Pass |
| DEC-26 break | 7 | F1, F3 | Pass |
| DEC-27 unscheduled break | 3 | tool, both modes | Pass |
| DEC-28 exit | 2 | tool, both modes | Pass |
| DEC-29 resume | 6 | F4 | Pass |
| DEC-30, 31 completion | 8, 11 | F1 reaches S10 and home; failure paths evidence only | Pass |
| DEC-32 question column | 15 | evidence only | Pass |
| DEC-33 answers | 3 | answer choices tool | Pass; **F8** |
| DEC-34 choice states | 2 | evidence only | Pass |
| DEC-35, 36 eliminator | 2, 2 | eliminator tool | Pass |
| DEC-37 marks | 2 | mark tool | Pass; **F8** |
| DEC-38 split halves | 10 | P1: bar wholly right of the divider | Pass |
| DEC-39 divider | 7 | divider tool | Pass |
| DEC-40 pane scrolling | 3 | evidence only | Pass |
| **DEC-41 tables, logs, code** | 20 | P7 | **Fail: F3** |
| DEC-42, 43 navigator | 3, 7 | question menu tool (partial) | Pass |
| DEC-44, 45, 46 review page | 2, 3, 4 | F1, F2 | Pass |
| DEC-47 to DEC-52 annotation | 5, 4, 2, 7, 10, 1 | annotate tool (partial) | Pass; **F10** |
| DEC-53 line reader | 37 | line reader tool | Pass |
| DEC-54, 55 workspace and tabs | 3, 8 | source tabs tool | Pass |
| DEC-56, 57, 58 editor | 7, 5, 12 | editor tool (partial) | Pass |
| DEC-59, 60, 61 parts and S9 | 3, 4, 3 | F1, F2, parts menu tool | Pass |
| DEC-62 special characters | 1 | pointer in S8; chord evidence only | Pass; see F9 |
| DEC-63 clipboard | 5 | evidence only | Pass in browser, untested natively |
| DEC-64 shortcuts and fallback | 65 | fallback used in five tool runs | Pass |
| R2 separator | 7 | P3 | Pass |
| R11 entry | 1 | P5 | Pass |
| R10 early end | **0** | F1, F3 | Behaviour passes; **F6** |
| R17 skip break | **0** | F1, F3 | Behaviour passes; **F6** |

## 9. Separator, owner marks, title and stale ids

**Separator (R2, UI-SEP-01, UI-SEP-02): pass.** My P3 probe read the computed tokens and the pixel runs of each rule at 1920 × 1080, in both engines:

- Tokens: `--sep-thickness: 2px`; colours 1 to 5 `#0e7c86`, `#e2a21b`, `#d4523d`, `#4a4fb0`, `#3e9a4b`; rhythm `28px 4px 10px 4px 18px 4px 6px 4px 14px 4px`. These are the values in `specs/ui/decisions.md`.
- Header rule (y 84) and footer rule (y 1005): 1920 px wide, 2 px high, flat, exactly 200 runs. That is 20 whole periods, with dash lengths 28, 10, 18, 6, 14 and 4 px gaps, colours in token order.
- Question-bar rule: 664 px wide, 2 px high, seven periods scaled to the bar (94.86 px each), as the token note says. Scaling leaves one blended pixel at each dash edge, for example 27 solid plus 1 blended for the first dash.
- All three rules are `aria-hidden`.
- Evidence tests: `frame.spec.ts` flow geometry at 1920 × 1080 and shell geometry at 1909 × 951, `gallery.spec.ts` separator rhythm at four viewports, `question.spec.ts` geometry. Seven tests per engine.

**Owner marks: pass.**

- OCR of all 1005 evidence screenshots: no "College Board", "Bluebook", "Advanced Placement", AP, SAT, PSAT, ETS or Pearson.
- `dist/app.js`, `app.css`, `index.html` and `exams/*.js`: none of those marks.
- My P5 probe read visible text, `aria-label`, `title` and `alt` on S0, S1, S2, S3, S4, S6, S8, S9, S10 and Results in both engines: no mark and no check-in, room-code or start-code wording. The only image is the fixture's own figure `exams/fx-full/figures/fx-flow.svg` in S8.
- No screen imitates check-in, room-code or start-code steps. S1 has no password or code field.

**Title: pass in the browser.** `dist/index.html` has `<title>Practice Exam</title>`; the catalogue's `windowTitle` is `Practice Exam`; the document title held that value at every state. The native window title cannot be checked (F2).

**Stale ids: pass.**

- Every `UI-*` and `DEC-*` id cited anywhere in the archive is defined. The only exceptions are DEC-90 and DEC-91, which are synthetic fixtures of the harness self-test.
- The index in `flow-tools-section-2.md` section 12 equals the flow YAML's ids. `shell-and-section-1.md` cites only defined ids.
- No test tag cites an undefined id. The coverage report shows 0 asserted ids not defined.

## 10. Findings

### F1. Hosted CI never ran on the reviewed commit (gate)

All four workflow runs on `45f41e9` (pull request, branch `integrate/99-protected`) concluded `failure` within 5 to 17 seconds, with no step executed:

| Workflow | Job | Run |
|---|---|---|
| App CI | `app` | https://github.com/junepark678/ap-cybersecurity-prep/actions/runs/50454787366 |
| App browser tests | `app-e2e` | https://github.com/junepark678/ap-cybersecurity-prep/actions/runs/50454787436 |
| Core CI | `guard`, `content` | https://github.com/junepark678/ap-cybersecurity-prep/actions/runs/50454787266 |
| Dupes gate | `dupes` | https://github.com/junepark678/ap-cybersecurity-prep/actions/runs/50454787337 |

The annotation on the `app-e2e` job reads: "The job was not started because recent account payments have failed or your spending limit needs to be increased." This is an account problem, not a test failure. The local offline runs passed (section 3), but the criterion asks for `app` and `app-e2e` green at the accepted commit.

**Action:** restore Actions, re-run on the commit to be accepted, and link the green runs in the gate record.

### F2. No desktop shell exists at this commit (gate)

The archive has no `src-tauri/`, no `tauri.conf.json`, no `app/desktop-smoke/` and no desktop workflow. The workflows present are `app-e2e.yml`, `app-sweep.yml`, `app.yml`, `ci.yml`, `dupes.yml` and `pdf.yml`. Issue #133 (B0.8) is open.

So none of the ADR 0002 scope in #99 can be shown here: `desktop-bundle` on three systems, the Linux smoke, the macOS manual checklist, the native window title, and the catalogue-to-`tauri.conf.json` title parity test that ADR 0002 section 5 requires.

A local branch named `integrate/132-desktop` contains this commit. I did not inspect it; it is outside the commit under review.

**Action:** the gate must be re-run at a commit that contains the shell, with the native items in section 11 checked there.

### F3. Logs and code wrap; DEC-41 rules horizontal scrolling (medium)

The ruling: DEC-41 says "Keep logs and code preformatted in the code face. Scroll wide blocks horizontally inside their own wrapper. Pin row numbers on the left, always visible." `docs/decisions/ui-unknowns.md` records the choice between "horizontal logs" and "wrap logs" and resolves it: "Horizontal scrolling with pinned numbers preserves log columns."

The build does the opposite for logs and code:

- `app/src/render/Blocks.css` sets `white-space: pre-wrap` on `.Log__text` and on code blocks. Only `.Table__scroll` has `overflow-x: auto`.
- `app/README.md` states it: "prose, code and log lines wrap inside the pane… Only a table wider than its pane scrolls."
- My P7 probe, per block:

| Viewport | Engine | Log box | Overflow | Rows wrapped | Table |
|---|---|---|---|---|---|
| 1366 × 768 | Chromium | 596 px, scroll width 596 | visible | 0 of 6 | fits |
| 1366 × 768 | WebKit | 611 px, scroll width 611 | visible | **6 of 6** | fits |
| 960 × 540 | Chromium | 393 px, scroll width 393 | visible | **6 of 6** | scrolls (589 in 391), focusable |
| 960 × 540 | WebKit | 408 px, scroll width 408 | visible | **6 of 6** | scrolls (583 in 406), focusable |

- At the default 1366 × 768 window, WebKit wraps every row of a 67-character fixture log, so columns no longer line up. WebKit is the engine family of two of the three shipped hosts. At 960 × 540 Chromium breaks rows inside a token ("fixture-" / "daemon[1]").
- Visible in the evidence: `webkit-http/sittings--01-section-ii-start.png` (every Source 1 row wraps), `chromium-http/sittings--01-eliminated.png` (row 2 over three lines), `reader--log-wrapped-row-on.png`.
- The coverage report counts DEC-41 as asserted, but the test that records it asserts wrapping: `blocks.spec.ts` "a 200-character log line wraps with its row number on the first line" contains `expect(long.lines, 'the 200-character row wraps').toBeGreaterThanOrEqual(2)` inside `checkRequirement('DEC-41', …)`.

Tables conform: bordered, scroll in their own focusable box, row numbers pinned.

**Action:** either make logs and code scroll horizontally in their own wrapper with the gutter pinned, or amend DEC-41 and `ui-unknowns.md` to rule wrapping. The DEC-41 tests must change either way. A local branch named `fix/225-wide-logs` exists; I did not open it or any issue behind it, so I cannot say whether it covers this.

### F4. Three requirements have neither an assertion nor a signed manual check (medium)

UI-DLG-13, UI-MORE-10 and UI-FOCUS-02 (table in section 4). Each describes a reference element the app omits by decision, so the right record is an asserted absence or a signed "not applicable" under the requirement's own id. Today the coverage report has no way to mark an id as superseded, and no manual-check record exists.

**Action:** for each id, either record an absence assertion under that id, or add a signed manual check or waiver that names the superseding decision (DEC-25, DEC-15, DEC-21), and have the report count it.

### F5. The five-minute notice covers controls in both split layouts (medium-low)

DEC-24 places the notice "centred under the timer, 8 px below the header rule, 320 px maximum width". The build does exactly that: 320 × 64 px at y 94, in both engines. DEC-38 puts the question bar entirely in the right pane. Together they collide.

Section I, split question (question 10), measured at 1366 × 768, 1280 × 768 and 960 × 540, identical in both engines:

- Notice box y 94 to 158. Question bar y 142 to 172. Mark for Review control y 144.5 to 169.5.
- The notice overlaps Mark for Review by **52 × 13.5 px** and hides most of the question-number badge.
- The element at the top-left of Mark for Review is the notice (`DIV.Timer__notice`); the element at its centre is still its label, so a centred click works. A click on its upper-left corner hits the notice.
- Screenshots (mine): `probe-notice-split-1366x768`, `probe-notice-split-960x540`.

Section II at 1366 × 768: the notice covers the third source tab ("Source 3: Placeholder message") and the "Part B" heading. Screenshot (mine): `probe-notice-section-ii`. The evidence run shows the same layout in `timer--section-ii-timer-warning-message.png`.

The notice stays until Close or the timer shortcut, and it appears at the start of the last five minutes. Everything remains reachable by keyboard, and one click dismisses it. In the single-column question layout it covers only empty bar.

**Action:** a ruling. Options: accept as is; time out the notice; or keep it inside the header band in split layouts.

### F6. R10 and R17 are never recorded; UI-DEV-02 records only the negative case (low)

- No coverage entry carries `R10` or `R17`. The report's "66 decisions and rulings" are DEC-01 to DEC-64, R2 and R11.
- UI-DEV-02 is recorded once, in the strict-mode test that shows early end is absent. The test that shows early end working is tagged `@UI-DEV-02` but never records it; tags are filters and do not count.
- The UI-DEV-01 check body asserts only that the title is "Section II".

The behaviour is proven under DEC-25 and DEC-26 and by my own walks, so this is a traceability gap.

**Action:** add `checkRequirement('R10' …)`, `('R17' …)` and a positive `('UI-DEV-02' …)` to the existing early-end and skip-break tests, and make the UI-DEV-01 check assert the skip itself.

### F7. The time-up hand-off notice has no requirement or decision (low)

At zero the build shows an inert notice ("Time is up. Section I has ended.") before S6 or S10. The hold is 600 ms in Section I and 1500 ms in Section II (`TIME_UP_MS` in `app/src/screens/frame/timer-model.ts`). UI-FLOW-05 says the section ends "at once". No row in `specs/ui/decisions.md` covers the notice, its wording or its duration.

It needs no activation, so R17 and DEC-26's "no intervening screen" are not broken by a control. Input during the hold is discarded (my P4 probe: the answer stayed "A" and the phase moved to the break).

**Action:** add a decision row for the notice and its two durations, or reference where it was ruled.

### F8. "Immediately" in DEC-33 and DEC-37 against the 250 ms save window (low)

DEC-33 says "Save even a blank immediately"; DEC-37 says "Record each mark change immediately". The build coalesces ordinary writes over 250 ms (`storage/persistence.ts`, `docs/app/storage.md`, DEC-58), flushing on blur, navigation, exit and visibility loss. Measured in both engines: a mark set by keyboard was not in storage at the instant the control showed pressed, and was there 1.5 s later. The evidence tests poll for up to 2 s.

This matches ADR 0001 section 5 and DEC-58, so the behaviour is as designed. Only the wording of the two decisions disagrees.

**Action:** reword DEC-33 and DEC-37 to cite the save window, or state that "immediately" means "without waiting for navigation".

### F9. Gaps in the screenshot evidence (low)

1. `sittings--01-setup.png` at 1366 × 768 does not show Back or Begin. Begin sits at y 846 on a 948 px page, below a 768 px fold. The page scrolls and both controls work (my `probe-setup-begin`), but no evidence screenshot shows S1's actions at that size.
2. The special-character picker is evidenced only in the development "Response editor lab" (`editor--special-characters-popover.png`), not in S8. My run operated it in S8 in both engines.
3. 46 of the 501 WebKit screenshots are at device scale 2 where the Chromium twin is at scale 1 (for example `visual--home-*`, `offline-subset--boot-*`, `annotations--*`), and some full-page shots differ by 1 to 2 px in height. Side-by-side comparison of those pairs needs rescaling.
4. R14's "Practice Exam N" form titles cannot be seen in a fixture build; the cards read "Fixture exam, mini" and "Fixture exam, full". The release tree holds 0 exams.

**Action:** add an S1 shot that includes Begin and an S8 shot of the picker; fix the device scale in the affected tests; cover R14's numbered titles when a release catalogue exists.

### F10. Annotate cannot start from the keyboard alone (low, decision needed)

Reading text takes no caret, so a keyboard user cannot make the selection DEC-47 requires. The chord and the button then only announce "Select some text to annotate." Everything after a selection is keyboard-operable, as is editing a saved highlight. The clean specs set no keyboard-selection requirement, so this is not a fidelity failure, but the gate's tool table asks for a keyboard result and the honest result is "partial".

**Action:** rule whether keyboard-only annotation is in scope; if so, file a follow-up.

## 11. Untested states and native blockers

Not tested by the evidence run or by me:

- **Anything native.** No shell exists at this commit (F2). Untested: the three `desktop-bundle` builds, the Linux smoke, the Windows smoke, the macOS launch job and manual checklist (#133, open), the native window title, the minimum window size, single instance, the navigation guard and the download hook.
- **Real zoom.** The browser tests shrink the effective viewport and show the zoom keys are not prevented. Whether the host steps, limits, resets and pinches as DEC-02 says, and keeps zoom as DEC-03 says, is unverified.
- **Key delivery on real desktops.** Chords taken by a desktop environment, AltGr on Windows, F6 with Fn on macOS, Tab order on macOS, and Cut, Copy and Paste running exactly once in the editor.
- **The real webviews.** Playwright's WebKit is not WKWebView or WebKitGTK; ADR 0002 section 7 says a WebKit pass is never desktop evidence. WebView2 is untested.
- **Four robustness tests** are skipped in both engines pending the Tauri navigation guard ("a blob opened as a document … does not replace the UI").
- **`file://`** is covered only by the eight `chromium-file` checks, by design.
- **A time-and-a-half sitting beyond Section I.** Setup and the 1.5× Section I clock are asserted; the break and Section II under 1.5× were not operated.
- **Real exam content and R14 titles.** Fixture content only.
- **Storage failure, superseded-window and import paths** rest on the evidence run alone; I did not re-operate them.
- **Clipboard** rests on the evidence run alone.
- **Power loss and kill durability**, physical keyboards, Wayland and installer upgrades are outside any browser run.
- **Hosted CI** (F1).
- **S7** is retired and correctly never entered.

## 12. Statement

This report records an independent review of the browser build at `45f41e9`. It finds the browser behaviour conforming except for F3, with F5 open for a ruling, and it finds the gate's CI and desktop criteria unmet. It is **not** a release signoff and does not accept the gate.
