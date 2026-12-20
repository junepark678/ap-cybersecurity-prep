# Astra · Independent final app review for [#99](https://github.com/junepark678/ap-cybersecurity-prep/issues/99)

Reviewed 2026-12-20 in ROOM-CLEAN at **rc-1**, commit `b06755f29361850a8ab27b9c5cc7943c43bd2cab`. The tag, checkout, evidence and desktop intake identify the same revision.

## Verdict

**accept** for #99 under the December 20 Linux and local-run rulings. No open finding or blocking deviation remains. All 314 UI IDs have passing assertions or a signed disposition. The three F4 exceptions and the F10 limit on keyboard selection are detailed below.

## Authority and method

I read the gate and all five comments, including the 2026-12-20 rulings, the staging summary, and `release/CANDIDATE.md` from `64e7c1ab99906dbb6c0046d5991a81e9e1df28b4`. I used the flow and shell specifications, both requirement lists and decisions under `specs/ui/`, the relevant session, editor, reading, storage, workspace and native verification notes in `docs/app/`, `app/README.md`, the browser specs and the implementation where necessary. I used `reviews/app/README.md`, `astra-45f41e9.md`, `fable-45f41e9.md`, `browser-66061ed.md` and the annotation verdicts and reconciliation to identify prior findings.

I compared the private evidence manifest, final logs, Playwright JSON, coverage shards, PNGs, fixture and release builds, ZIP member list, AppImage contents, intake, matrix and smoke records. Paths below use `<artifacts>/` for this read-only staging area and `<scratch>/` for my disposable work. Test names are relative to `app/e2e/`. I did not use a second final review, audits, discovery materials, course material, external UI references, clones or the real application. I did not open PDF contents, re-run the content council, read every staging attempt or driver log, or use the HTML reporter as a second test run.

### Independent runs and limitations

I copied the staged distributions to scratch and used the rc-1 tests and generated assets there. Browser runs used rootless Podman with networking disabled, one container at a time, Node 26.15.0 from `node:26.15.0-bookworm-slim` and the 1.66.0 CLI in `mcr.microsoft.com/playwright:v1.60.0-noble`. I disabled video because the older image lacks the CLI's FFmpeg revision. A shared storage lock led me to use an isolated copy of that image's layers for the first sweep attempt. The older WebKit binary rejected `PushAPIEnabled` during page creation. I interrupted that attempt after its 15 Chromium passes and used the CLI-matched browser binaries for the complete sweep. Only the final complete sweep counts below.

The supplied fixture run has negative controls for the sweep harness. I found no completed release sweep in the staged runs. To verify [#96](https://github.com/junepark678/ap-cybersecurity-prep/issues/96), [#97](https://github.com/junepark678/ap-cybersecurity-prep/issues/97) and [#98](https://github.com/junepark678/ap-cybersecurity-prep/issues/98) for F9, I compiled the five canonical rc-1 forms independently with `apcy.assemble`. In the scratch setup I loaded those packages with `desktopExams`, supplied the checked-out SHA explicitly and took the expected hashes from the candidate record. I kept the catalogue, full script and SVG comparisons, both HTTP projects, network guard, sweep tests and report checks. The staged release build supplies the council clearance check. This independent browser check uses its exact `app/release-dist`.

## 1. Coverage

**314/314 UI requirements accounted for (100%)** after the three F4 checks. Automation alone reached 311/314 (99.04%). I matched the 20 shards from `<artifacts>/coverage/shards/` to run `bdbe0920-bc1e-4d88-9d93-bab9dfd41ea2` in `app-e2e/run/`. All 3,906 app calls matched a passing project and full test path. I excluded 34 harness self-tests. There were no stale runs, unknown app IDs or discrepancies with `coverage/requirement-coverage.json`. Counts include repeat calls and both HTTP engines. Each had exactly half of each positive count. The file subset contributed none.

| Basis or set | Automated IDs | Calls | With signed checks |
|---|---:|---:|---:|
| Measured | 98/100 | 1,252 | 100/100 |
| Documented | 116/117 | 584 | 117/117 |
| Unknown, now decided | 63/63 | 420 | 63/63 |
| Unverified, now decided | 34/34 | 154 | 34/34 |
| All UI IDs | 311/314 | 2,410 | 314/314 |
| UI IDs assigned in DEC rows, overlapping the above | 119/120 | 872 | 120/120 |
| DEC-01 through DEC-64 | 64/64 | 1,472 | 64/64 |
| R2, R10, R11, R17 | 4/4 | 24 | 4/4 |

The appendix gives every count. I parsed the Requirements column of all 64 decisions and confirmed it includes every unknown and unverified entry. The union with measured and documented IDs is 314.

**Signed manual checks · Astra · rc-1 · 2026-12-20.** These are the only zeros. I retain their literal counts and apply the [F4 dispositions on #99](https://github.com/junepark678/ap-cybersecurity-prep/issues/99) to the gate.

| ID | Calls | Check and disposition |
|---|---:|---|
| UI-DLG-13 | 0 | In both reviews, Next opened S5. Inside S5 there was no Next. End Section stayed disabled until acknowledgment. R10, DEC-25 and UI-DLG-14 govern the replacement. The original control is inapplicable. |
| UI-MORE-10 | 0 | The five More rows and both headers omit Reference and Calculator through review, as DEC-15 requires. There is no panel to measure or move. Inapplicable. |
| UI-FOCUS-02 | 0 | Opening Directions focused its text above the scrim. The content and footer became inert under DEC-21. The ordinary focus ring and dimmed white are visible separately. A focused ring underneath is unreachable. Accepted as unmeasurable, with no claim for its nominal tint. |

## 2. Numbered flow walk

I inspected the images and linked transitions to the tests and live operation. Names in this table are relative to `<artifacts>/app-e2e/run/screenshots/chromium-http/`. Every name also has a WebKit HTTP counterpart. The full fixture runs for 90 and 60 minutes. Release forms specify 80 and 50.

| State | Screenshot used | Result |
|---|---|---|
| S0 Home | `sittings--01-home.png`, `sittings--04-home-after-exit-I.png` | Local choices and import. An unfinished attempt appears before the available forms with Resume. |
| S1 Setup | `sittings--01-setup.png`, `sittings--01-setup-actions.png` | Durations, name or alias, three timing choices and Practice on by default. Scrolling exposes Back and Begin. Blank names cannot start. |
| S2 Section I intro | `sittings--01-section-i-intro.png` | Directions and full allowance before Start. The clock starts with Q1. |
| S3 Questions | `sittings--01-question-1.png`, `sittings--01-split-annotated.png`, `sittings--01-navigator.png`, `sittings--01-time-up-section-i.png` | Single and split layouts, choices, tools and navigation. No Back on Q1. Last Next leads to review. Expiry locks I. |
| S4 Review I | `sittings--01-review-page.png`, `sittings--05-strict-review-i.png` | Number grid, status legend, jumps and Back. Next on practice only. |
| S5 Early end | `sittings--05-early-end-dialog-i.png`, `sittings--05-early-end-dialog-ii.png`, `break--early-end-dialog-checked.png` | From S4 and S9. Cancel keeps work live. Each confirmation needs a fresh check and locks the section. |
| S6 Scheduled break | `sittings--01-break.png`, `sittings--02-break-0-03.png`, `sittings--02-break-ended.png` | Skip at 10:00. At 0:00 the yellow Resume Testing Now waits for activation. No More. |
| S7 Retired | `sittings--01-break.png` → `sittings--01-section-ii-start.png`, `sittings--02-break-ended.png` → `sittings--02-section-ii-after-resume.png` | No standalone capture applies. Both controls open editable Part A directly with the full allowance. |
| S8 Workspace | `sittings--01-section-ii-start.png`, `sittings--01-parts-menu.png`, `sittings--01-part-e.png`, `sittings--01-time-up-section-ii.png` | All Sources first, independent panes, A–E editors and letter jumps. No mark or early end. E advances to S9. Expiry locks II. |
| S9 Review II | `sittings--01-section-ii-review.png`, `sittings--05-strict-review-ii.png` | Letters and No answer legend, return to an editor, Back to E. Practice Next opens S5. |
| S10 Completion | `sittings--01-completion.png`, `sittings--01-home-finished.png`, `sittings--07-completion-memory.png` | Local completion, Home and Results. Memory-only mode offers retry and export without claiming persistence. |
| O1 Unscheduled break | `sittings--01-unscheduled-break-dialog.png`, `sittings--01-unscheduled-break.png` | Confirmation, running clock, Resume Testing to the previous position. Expiry still advances. |
| O2 Exit | `more--exit-dialog.png`, `sittings--04-home-after-exit-II.png`, `sittings--04-resumed-I.png`, `sittings--04-resumed-II.png` | Acknowledged exit returns Home. Resume restores the work and deducts elapsed time. |
| Results after Home | `sittings--01-results-summary.png`, `sittings--01-question-review-4.png`, `sittings--01-scoring-part-a.png`, `sittings--01-results-complete.png` | Immediate MCQ score, locked review, rubric judgments and then composite. |

## 3. Tool operation

I drove the fixture distribution with Playwright in Chromium HTTP. All 56 files match the retained file-mode copy byte for byte. I ran selected rc-1 interaction specs and wrote a separate keyboard probe in scratch. The probe resumed Q2, opened Directions, operated all five More rows, resumed after both interruptions, confirmed each end through review, skipped the break and opened Results. It checked the disabled action and inert bands directly. I used focused controls, including locator key presses, seeded records, synthetic clocks and prepared ranges where required. This is browser input coverage. The Linux smoke separately checks OS key delivery and host zoom.

| Tool | Pointer result | Keyboard result | Evidence |
|---|---|---|---|
| §7.1 Timer | Hide and Show exchanged clock and icon. At five minutes the notice left controls clear. | Ctrl+Alt+T toggled, dismissed the warning first and could no longer hide the red clock. | `timer.spec.ts:155,337,389`, `keys.spec.ts:241` |
| §7.2 Annotate | Drag, open, recolour, underline, add note, save, edit and delete worked. | partial, per F10 | `annotate.spec.ts:142,303`, `tools-coverage.spec.ts:23` |
| §7.3 Option Eliminator | Mode, strike and Undo worked. Strikes survived navigation. | Ctrl+Alt+O and Ctrl+Alt+1–4 toggled mode and strikes. Enter and Space activated individual controls. | `eliminator.spec.ts:184,349`, `keys.spec.ts:241` |
| §7.4 Mark for Review | Setting and clearing changed the indicator. Saved marks survived reload. | Ctrl+Alt+V and Alt+P worked only in I. | `question.spec.ts:391`, `tools-coverage.spec.ts:183` |
| §7.5 Line Reader | The switch and pointer moved a clear 66 px strip. Clicks reached answers underneath. | Space on the switch and Ctrl+L toggled it. Arrows moved 22 px in the reading pane. | `reader.spec.ts:131,157,177`, `reader-workspace.spec.ts:125` |
| §7.6 Zoom | No in-page zoom button. Native pinch unavailable to this probe. | Equals, Minus, 0 and keypad variants passed to the host. Linux `zoom.keys` separately confirmed actual zoom and reset. | `reader.spec.ts:342,395`, `desktop/smoke/report.json` |
| §7.7 More | Click opened the five items in order. Outside press dismissed. | Enter, Home, arrows and Enter reached the rows. Escape returned focus. | `more.spec.ts:67`, scratch probe |
| Help | Opened the local guide and closed it. | Ctrl+Alt+H and menu activation worked. | `more.spec.ts:147`, `keys.spec.ts:241` |
| Shortcuts | Displayed bindings and fallbacks. | F1 and menu activation opened it. Escape closed it. | `more.spec.ts`, scratch probe |
| Assistive Technology | Opened the panel and toggled Line Reader. No pause or accommodation setting. | Third row, Enter and Space changed the switch. | `tools-coverage.spec.ts:222`, scratch probe |
| §7.8 Unscheduled Break | Check, confirm and resume restored the prior screen with the clock running. | Fourth row, Space and Enter reached the break and returned to Q2. | `more.spec.ts:274,361`, scratch probe |
| §7.9 Exit the Exam | Acknowledgment enabled Exit. Resume recovered the work. | Last row, Space and Enter returned Home. Keyboard Resume restored Q2. | `more.spec.ts:453`, scratch probe |
| Directions | Click, Close and scrim dismissal worked. | Ctrl+Alt+Shift+D focused text. Escape returned to the opener. | `directions.spec.ts:202`, scratch probe |
| Region navigation | Click moved focus directly. | F6 and Shift+F6 cycled the available bands. | `keys.spec.ts:259` |
| Choices | Selected and changed one answer. | Arrows, Space and Ctrl+Shift+1–4 worked. | `question.spec.ts:312`, `sittings.spec.ts:34` |
| Question and part menus, review, Back and Next | Pill, grid cells, review links and navigation worked. | Ctrl+Alt+G opened the menu. Arrow navigation, Enter and Ctrl+Alt+B/X worked. | `navigator.spec.ts:361,551`, `workspace.spec.ts`, `keys.spec.ts:241` |
| Divider | Drag clamped at 30–70%. Double-click reset the split. | Left/Right changed five points, Home/End went to the limits and Enter reset. | `split.spec.ts:303` |
| Source tabs and wide evidence | Tab clicks switched sources and preserved log offsets and highlights through review. | Left, Right, Home and End changed tabs. Horizontal travel and Tab exposed saved marks. | `workspace.spec.ts:273,398`, `mark-focus.spec.ts` |
| Review confirmation | Cancel, checkbox and confirmation worked. | Escape cancelled. Space enabled the action and Enter finished each section. | `break.spec.ts:309`, `workspace.spec.ts:1346` |
| Skip Break and Resume Testing Now | Each led to Part A. | Tab and activation worked on either break control. | `break.spec.ts:511,589`, scratch probe |
| Results and self-scoring | Tabs, question details and rubric choices worked. Clearing a decision hid the composite. | Tabs and arrow keys retained keyboard focus through filters and views. | `results.spec.ts:316,442,782`, `sittings.spec.ts:34` |

With a selected passage, Ctrl+H opened the annotation sheet. The palette, underline, note, Save, Escape and reopening by Enter or Space worked. The app supplies no reading caret for starting the range entirely by keyboard. DEC-47–52 and F10 explicitly accept this restriction.

### Response editor

I used `editor.spec.ts:173,554` for both input paths and `workspace.spec.ts:728,814` for five separate responses and insertion in S8. Toolbar order follows UI-FRQ-05. Each formatting test isolated the middle character and checked its stored marks.

| Function | Pointer result | Keyboard result |
|---|---|---|
| Bold | Toggled bold | Ctrl+B passed |
| Italic | Toggled italic | Ctrl+I passed |
| Underline | Toggled underline | Ctrl+U passed |
| Special characters | Picker opened and inserted at the caret | Ctrl+Shift+Slash opened it. Escape restored the editor. |
| Cut | Removed just the selected text | Ctrl+X once |
| Copy | Copied selected text | Ctrl+C once |
| Paste | Inserted once with Chromium permission | Ctrl+V once |
| Undo | Reversed the edit | Ctrl+Z passed |
| Redo | Restored the edit | Ctrl+Y and Ctrl+Shift+Z passed |
| Superscript | Toggled superscript | Ctrl+Shift+Equal passed |
| Subscript | Toggled subscript | Ctrl+Shift+Minus passed |
| Indent | Added one level | Alt+F10, End and Enter passed |

The staged WebKit check also exercises the denied toolbar Paste path. It leaves text intact and names the keyboard alternative under DEC-63.

## 4. Deviations

Each cited test passed in both staged HTTP projects, with no retries.

| Deviation | Proof at rc-1 | Outcome |
|---|---|---|
| Break skip · UI-DEV-01, R17, DEC-26 | `break.spec.ts:309,511,547,561,589`, `sittings.spec.ts:34,384` | Skip starts II immediately. Waiting holds at zero for Resume. No S7, loss of time or duplicate start. |
| Early end · UI-DEV-02, R10, DEC-25 | `break.spec.ts:309,455`, `workspace.spec.ts:1346,1393`, `sittings.spec.ts:639,680` | Only S4 and S9 offer the practice dialog. Each acknowledgment starts unchecked. Strict timing removes both the action and shortcut. |
| Results and self-scoring | `results.spec.ts:117,167,179,213,279,316,530`, `sittings.spec.ts:34` | Answers load for Results. MCQ breakdown and read-only review appear first. Fourteen decisions unlock the written total and weighted composite. Clearing one hides both. The example 45/60 and 10/14 gives 73.93% at 70/30. No official scale. |
| Local entry and timing · UI-DEV-03 | `home.spec.ts:526`, `sittings.spec.ts:713,879` | Own setup, untimed practice and a full extended sitting through Results. Extended fixture clocks were 135 and 90 minutes with the same ten-minute break. |
| Self-service recovery and local completion | `more.spec.ts:453`, `sittings.spec.ts:443,575,758`, `completion.spec.ts` | Exit preserves the deadline, reload reconciles progress and local save failure exposes retry and export. No online submission. |

## 5. R2 and R11

**R2 passed.** I compared the decision tokens, `app/src/styles/tokens.css`, the SVG loop in `Separator.tsx` and the PNG pixels. Each period uses `#0e7c86 #e2a21b #d4523d #4a4fb0 #3e9a4b`, in order, at alternating dash and gap lengths `28 4 10 4 18 4 6 4 14 4` px. In both engines every pixel across rows 84–85 and 1005–1006 of `frame--flow-geometry-question-2-1920x1080.png` matched 20 complete 96 px periods. The 2 px rule scales across each container, including seven periods under the question bar. `gallery.spec.ts:132`, `frame.spec.ts` and `question.spec.ts:84` supply 14 R2 calls.

**R11 passed.** The state list, captures, live paths, `home.spec.ts:526` and `src/text/marks.test.ts` agree. Choose goes to a local alias and timing form, then Begin, directions and Start. Resume returns to the saved attempt. No screen imitates sign-in, check-in, room-code, start-code, pledge or proctor approval.

## 6. Owner marks, titles and packaging

**Pass.** I saw no owner branding in the supplied app screenshots, built filenames, window titles or desktop metadata. I checked for College Board, Bluebook and AP used as a mark.

- I screened all 1,113 staged browser PNGs on contact sheets and enlarged the flow examples. I also screened the 45 matrix PNGs and the smoke launch. The browser attachments, split project copies and HTML report images match the screenshot hashes. The intake image duplicates the release window. I paired this visual inspection with checks of the catalogue, built scripts, text and filenames because thumbnails alone cannot exclude small text.
- The ZIP has 191 members. I scanned its names, the sibling tree, both web builds, intake paths and the AppImage listing. The two extracted `practice-exam.desktop` entries agree on `Name=Practice Exam`, `Comment=Offline practice exams`, executable, icon and startup class `practice-exam`. Tauri uses product and window title `Practice Exam` and release identifier `dev.apcyprep.practice`. Short case-insensitive matches inside scripts were minifier identifiers and network access-point labels such as `ap-south`, `grove-ap` and `bench-ap`.
- Both web titles read `Practice Exam`. All 14 launch rows passed the window title check. Ten rows have the dedicated document-title assertion. All seven release `appimage-page.json` files also show that title and the same five-form catalogue as intake. The matrix checks the packaged window against `EXPECTED_RELEASE` in `app/scripts/desktop-alpine/matrix/probe.mjs`. I matched all five numbered names and hashes to the candidate. Each release row identifies the same AppImage digest.
- I recomputed `release.zip` as `f0569ace313b5e506076a1fc798953e723f79ca904cca6b1ed24740fc035adcf` and `Practice_Exam-release-x86_64.AppImage` as `8317d72b28071d624b8ff9ac6ff52064fafc00d087bdc92cb2ffa692df6dd74f`. Both match the candidate record. The intake AppImage matches too.

## 7. Green runs

**Local app and app-e2e passed.** The December 20 scope ruling accepts these runs in place of hosted jobs. `<artifacts>/evidence.json` identifies each command, image IDs, counts, exit and log path. It does **not** contain separate log digests. I hashed each referenced log and checked it against the corresponding SHA-256 in the candidate record. All eight matched and all eight recorded exit 0. The manifest itself hashes to `0dc7f7df8df6e6f8c329ab04ae9b7ed0580da2f123edab788cf613ac8e99439b`, matching the staging summary.

| Log under `<artifacts>/logs/` | Recomputed SHA-256 |
|---|---|
| `app.log` | `8d954e69e8f9696947008891a0584c7b9844fe078c482b18ef69a98b3ce8e3b0` |
| `app-e2e.log` | `be405326b95078e08aba9542a4bdb8d70eba45333d08ec9d4070688d159975d4` |
| `desktop-bundle-and-evidence.log` | `fb26d644ecde103b5dffc89dfade42a1185912c564a0494180c5b1f68b168f90` |
| `desktop-smoke.log` | `37772361f1b1d55f6b7453bbacf058b4592a89691f76e25144350e540f065382` |
| `content.log` | `fadf13d7adc2af53ff0b73b359c6fee4e2f41f9ea1d0c7799dc55aeb804c25d7` |
| `guard.log` | `6c04caa228fff50f5f7063618d74c0bf38d5fc4780be4c85bcca76490e5c7ad3` |
| `pdf.log` | `13ff48ae8dc4b75381772f7ca848a3c9a3bdf0dca6ad1e37b3b94df1e556d9a3` |
| `release.log` | `fa057eb27007ab1707b62e60fb3871572f0d2322f5ecc41c3de72a9342e43760` |

**App.** `bash $ARTIFACTS/scripts/app.sh` passed 1,561/1,561 Vitest tests in 64/64 files, 15/15 Node tests (14 + 1), six parallel checks, five release renders and the 71-file release content check. The staging summary distinguishes two earlier attempts affected by missing uv and parity-test timeouts under load. These counts are for the final logged build only.

**Browser.** `bash $ARTIFACTS/scripts/e2e.sh` ran Playwright 1.66.0 once with all three projects. I counted individual results and cross-checked the log and summary.

| Project | Passed | Failed | Skipped | Flaky | PNGs |
|---|---:|---:|---:|---:|---:|
| chromium-http | 609 | 0 | 5 | 0 | 555 |
| webkit-http | 609 | 0 | 5 | 0 | 555 |
| chromium-file | 8 | 0 | 0 | 0 | 3 |
| Total | 1,226 | 0 | 10 | 0 | 1,113 |

No retry or runner error. Each HTTP engine skipped four native navigation cases and one disabled failure injection. The file subset covers boot and offline checks. Neither the file subset nor the browser WebKit project establishes native behavior.

**Linux.** I counted every `desktop/matrix/*/result.json` check. Ubuntu 22.04, Debian 12, Fedora 45 and Alpine 3.25 contributed four pairs of 32 development and 24 release checks. Plasma added two rows of 21, and space and tab paths four rows of 13. All 14 rows passed, **318/318 checks**. The bundle log also records 41 Rust tests and nine relocation checks. The separate Fedora development smoke in `desktop/smoke/report.json` has **46 passed, 0 failed, 0 skipped, 0 gaps**, including title, minimum size, OS keys, zoom, the four blob cases, export/import, single instance and restart checks. Production launch evidence comes from the seven release rows.

### Independent five-form release sweep

Run `97266bea-9fe4-488d-b95e-3b9c65f9f2af` passed **30/30 tests** with 15 each in Chromium 160.0.8195.19 and WebKit 27.2 over HTTP, zero failures, skips or flakes. The report has **1,610/1,610 rows** and no problems. Each engine recorded 600 question visits, 60 source visits, 140 part visits and five strict timed offline sittings. The sweep covered 1920×1080 and 1366×768. These results are separate from the staged counts above.

Both engines retained 60 answers and responses A–E in each sitting. Both section deadlines advanced the session. Forms 1, 3 and 5 skipped the break. Forms 2 and 4 waited for zero and resumed. The scripted answer rotation scored 18, 18, 16, 14 and 12 out of 60 in form order in both engines, matching expectations.

I verified every capture hash and sampled Q1, Q60, Source 1 and Results for every form in both engines. WebKit recorded 805 screenshot-only CSP diagnostics for the Playwright stylesheet. The sweep's `plan.ts` distinguishes this diagnostic from application errors. No other errors appeared. SHA-256 of `<scratch>/sweep-final/sweep/report.json` is `f292e8a19c658b20d6ecb9d351db4d0e7fa3d272c7bc09530a241739f6b2b477`.

### Supplemental tool run

My Chromium 148 run `aa162590-896c-4845-8527-21f4a2805a83` passed 148 of 149 cases, including the scratch keyboard probe and the full standard sitting. In `results.spec.ts:316` the five-second wait for the Results heading expired before the scoring actions. The trace showed successful question and answer loads, then the Results heading and expected 65.95% summary by the final snapshot about seven seconds after activation. I could not establish the cause of the delay. The same case passed in both staged projects.

Five isolated repeats passed unchanged on the same Chromium binary. A separate run with the CLI-matched browsers passed 12/12 cases, covering this Results test and the five saved-mark focus tests in each engine. I retain the initial timeout as a timing observation. No scoring or focus defect reproduced.

## 8. Finding ledger

These dispositions apply to the reviewed tag. Links point to the gate rulings and the tracked work identified in the earlier reports. I made no tracker changes.

| Finding | Status at rc-1 | Basis for my disposition |
|---|---|---|
| F1 hosted jobs | Ruled on [#99][gate] | Local evidence replaces hosted checks. Both selected runs passed at the tagged commit with matching logs. |
| F2 native evidence | Ruled on [#99][gate] | Linux only. See the title and owner checks, seven production launches, seven development launches and separate 46-check smoke above. No Windows or macOS claim. |
| F3 / A1 wrapping logs and code | Fixed and verified · [#225][logs] | `blocks.spec.ts` requires actual positive horizontal motion with preformatted rows. `workspace.spec.ts:273` and `annotations.spec.ts:80` cover gutter exclusion, selection, highlights and restoration. See `blocks--log-200-scrolled-column-1280x800.png` and `workspace--s8-log-highlight-scrolled.png`. |
| F4 three missing calls | Ruled on [#99][gate] | Two inapplicable controls and one unreachable tint. My signed checks are in §1. |
| F5 warning obscured split controls | Fixed and verified · [#226][warning] | `timer.spec.ts:155` put the entire content band below the notice. Formerly obscured Mark and Source 3 edge clicks worked, then dismissal restored geometry and preserved deadlines. Nine combinations per engine included 960×540. |
| F6 / A2 traceability | Fixed and verified · [#227][ids] | UI-FRQ-01 now records typing and saving A–E (2 calls), UI-KEY-21 records clipboard operations and read-only Copy (4), UI-DEV-01 records Skip (2) and UI-DEV-02 both confirmations and strict mode (6). R10 and R17 have four calls each. |
| F7 time-up notice | Fixed and verified · [#228][record] | The timed-expiry paragraph in `decisions.md` now specifies immediate lock and inert display holds. `timer-model.ts` sets 600 ms and 1,500 ms. `timer.spec.ts:587,664` and the sitting tests cover automatic progress without extra work time. |
| F8 save wording | Fixed and verified · [#228][record] | DEC-33/37 now distinguish the immediate live change from coalesced writes. `storage/persistence.ts` schedules one 250 ms flush from the first pending edit and flushes on transitions and blur. Storage tests and selection/mark reload checks passed. Storage acceptance does not guarantee immediate physical disk commit. |
| F9 setup, picker, scaling, release | Fixed and verified under [#99][gate] | The setup actions and S8 picker have captures. All 555 HTTP names pair at the same scale. 526 pairs match dimensions exactly, 24 differ by 1–2 px and five by 16 px in height. No factor-of-two mismatch remains. R14 is backed by actual numbered release cards, packaging, offline sittings and the independent sweep. |
| F10 annotation range | Ruled on [#99][gate] | Partial keyboard operation is accepted as specified. Adding a reading caret is deferred as new product work. |
| M1 partially obscured log mark | Fixed and verified · [#243][marks] | Right then Tab revealed the saved log mark, including its outline and clickable start. |
| M2 oversized Q5 and Q10 marks | Fixed and verified · [#243][marks] | Forward and reverse Tab put the visible start 3–4 CSS px past the gutter. Deliberate scrolling retained focus. |
| M3 first table column | Fixed and verified · [#243][marks] | The first-column mark cleared the pinned number and the last column retained its right ring. |
| M4 outline only | Fixed and verified · [#243][marks] | Starting with just 1 px left clearance, refocus restored the 3 px outline. Fully visible marks kept their offset. |
| E picker footer | Fixed and verified · [#243][marks] | `picker-placement.spec.ts:40,98` covers opening A–E by both paths, 30/50/70% splits at 960×540, name and code hit checks, resize and return to selection. See `picker-placement--960x540-split70-E-keyboard.png`. |
| O1 WebKit Q5 tolerance objection | Fixed and verified · [#243][marks] | All five `mark-focus.spec.ts` cases passed per staged engine, including the unchanged upper bound of 4 px. I did not import the earlier point measurements as rc-1 values. |
| O2 transient mask, reader movement and response brightness | Fixed and verified · [#235][reader], [#243][marks] | `reader-split.spec.ts:439,464` samples masks and focus in one layout. The 150% case passed. `reader.spec.ts:216`, `reader-focus.spec.ts` and `reader-workspace.spec.ts:125` cover settled travel, 22 px movement, pinned numbers and undimmed responses. |
| Earlier annotation design findings | Fixed and verified · [reconciliation](annotations/reconciliation.md) | Checked the current selection and model tests plus the seven `annotations.spec.ts` cases. Triple-click and out-of-scope drags clip to eligible text. Fields and read-only content reject capture. Updates preserve original anchors. Invalid block endpoints, partial ranges and split surrogate pairs are rejected. Attempt-wide order and limits, flat overlaps, shared source identity, active paint and reflow/remount at 200% have regression coverage. |

The earlier Linux development probe also noted an outer-window scroll at 200%, a width-constrained stress case and a startup timeout. I treat those as limits of that probe. DEC-02 permits scrolling the outer frame below the 960×540 floor. The inner gutter and focused-mark checks address a separate requirement. The rc-1 matrix had no failed launches. I make no claim for physical pinch gestures, an exact native rerun of that stress setup, general accessibility certification or a different operating system.

[gate]: https://github.com/junepark678/ap-cybersecurity-prep/issues/99
[logs]: https://github.com/junepark678/ap-cybersecurity-prep/issues/225
[warning]: https://github.com/junepark678/ap-cybersecurity-prep/issues/226
[ids]: https://github.com/junepark678/ap-cybersecurity-prep/issues/227
[record]: https://github.com/junepark678/ap-cybersecurity-prep/issues/228
[reader]: https://github.com/junepark678/ap-cybersecurity-prep/pull/235
[marks]: https://github.com/junepark678/ap-cybersecurity-prep/pull/243

## Appendix · Staged assertion calls by ID

| ID | Calls | ID | Calls | ID | Calls | ID | Calls |
|---|---:|---|---:|---|---:|---|---:|
| UI-ANN-01 | 2 | UI-ANN-02 | 4 | UI-ANN-03 | 4 | UI-ANN-04 | 2 |
| UI-ANN-05 | 4 | UI-ANN-06 | 2 | UI-ANN-07 | 2 | UI-ANN-08 | 6 |
| UI-ANN-09 | 10 | UI-ANN-10 | 6 | UI-ANN-11 | 6 | UI-ANN-12 | 2 |
| UI-ANN-13 | 8 | UI-ANN-14 | 4 | UI-ANN-15 | 2 | UI-ANN-16 | 2 |
| UI-ANN-17 | 6 | UI-ANN-18 | 12 | UI-ANN-19 | 2 | UI-ANN-20 | 6 |
| UI-ANN-21 | 2 | UI-ANN-22 | 2 | UI-ANN-23 | 6 | UI-ANN-24 | 2 |
| UI-ANN-25 | 6 | UI-ANN-26 | 2 | UI-BRK-01 | 16 | UI-BRK-02 | 12 |
| UI-BRK-03 | 6 | UI-BRK-04 | 6 | UI-BRK-05 | 4 | UI-BRK-06 | 2 |
| UI-BRK-07 | 6 | UI-BRK-08 | 4 | UI-BRK-09 | 6 | UI-CHOICE-01 | 12 |
| UI-CHOICE-02 | 16 | UI-CHOICE-03 | 16 | UI-CHOICE-04 | 2 | UI-CHOICE-05 | 18 |
| UI-CHOICE-06 | 8 | UI-CHOICE-07 | 2 | UI-CHOICE-08 | 2 | UI-CHOICE-09 | 24 |
| UI-CHOICE-10 | 2 | UI-CHOICE-11 | 2 | UI-CHOICE-12 | 4 | UI-DEV-01 | 2 |
| UI-DEV-02 | 6 | UI-DEV-03 | 2 | UI-DIR-01 | 16 | UI-DIR-02 | 12 |
| UI-DIR-03 | 14 | UI-DIR-04 | 20 | UI-DIR-05 | 32 | UI-DIR-06 | 2 |
| UI-DIR-07 | 4 | UI-DLG-01 | 6 | UI-DLG-02 | 10 | UI-DLG-03 | 8 |
| UI-DLG-04 | 14 | UI-DLG-05 | 18 | UI-DLG-06 | 8 | UI-DLG-07 | 2 |
| UI-DLG-08 | 8 | UI-DLG-09 | 6 | UI-DLG-10 | 6 | UI-DLG-11 | 6 |
| UI-DLG-12 | 2 | UI-DLG-13 | 0 | UI-DLG-14 | 2 | UI-ELM-01 | 4 |
| UI-ELM-02 | 2 | UI-ELM-03 | 4 | UI-ELM-04 | 2 | UI-ELM-05 | 4 |
| UI-ELM-06 | 4 | UI-ELM-07 | 2 | UI-END-01 | 6 | UI-END-02 | 24 |
| UI-END-03 | 6 | UI-END-04 | 8 | UI-END-05 | 2 | UI-END-06 | 6 |
| UI-EXT-01 | 2 | UI-EXT-02 | 2 | UI-EXT-03 | 2 | UI-EXT-04 | 6 |
| UI-EXT-05 | 2 | UI-FLOW-01 | 2 | UI-FLOW-02 | 4 | UI-FLOW-03 | 2 |
| UI-FLOW-04 | 8 | UI-FLOW-05 | 4 | UI-FLOW-06 | 2 | UI-FLOW-07 | 4 |
| UI-FLOW-08 | 4 | UI-FLOW-09 | 4 | UI-FLOW-10 | 2 | UI-FLOW-11 | 2 |
| UI-FLOW-12 | 2 | UI-FLOW-13 | 2 | UI-FLOW-14 | 2 | UI-FLOW-15 | 2 |
| UI-FLOW-16 | 2 | UI-FLOW-17 | 6 | UI-FLOW-18 | 8 | UI-FLOW-19 | 2 |
| UI-FLOW-20 | 2 | UI-FLOW-21 | 4 | UI-FLOW-30 | 2 | UI-FLOW-31 | 2 |
| UI-FLOW-32 | 4 | UI-FLOW-33 | 4 | UI-FLOW-34 | 2 | UI-FLOW-35 | 2 |
| UI-FLOW-36 | 2 | UI-FLOW-37 | 2 | UI-FOCUS-01 | 138 | UI-FOCUS-02 | 0 |
| UI-FOCUS-03 | 2 | UI-FOCUS-04 | 2 | UI-FOCUS-05 | 2 | UI-FOOT-01 | 4 |
| UI-FOOT-02 | 30 | UI-FOOT-03 | 24 | UI-FOOT-04 | 24 | UI-FOOT-05 | 12 |
| UI-FOOT-06 | 10 | UI-FOOT-07 | 4 | UI-FOOT-08 | 4 | UI-FRAME-01 | 20 |
| UI-FRAME-02 | 36 | UI-FRAME-03 | 4 | UI-FRAME-04 | 4 | UI-FRAME-05 | 18 |
| UI-FRAME-06 | 4 | UI-FRAME-07 | 4 | UI-FRAME-08 | 6 | UI-FRAME-09 | 16 |
| UI-FRQ-01 | 2 | UI-FRQ-02 | 2 | UI-FRQ-03 | 8 | UI-FRQ-04 | 10 |
| UI-FRQ-05 | 10 | UI-FRQ-06 | 8 | UI-FRQ-07 | 6 | UI-FRQ-08 | 6 |
| UI-FRQ-09 | 2 | UI-FRQ-10 | 6 | UI-FRQ-11 | 6 | UI-FRQ-12 | 2 |
| UI-FRQ-13 | 2 | UI-FRQ-14 | 2 | UI-FRQ-15 | 8 | UI-FRQ-16 | 2 |
| UI-FRQ-17 | 10 | UI-FRQ-18 | 4 | UI-FRQ-19 | 12 | UI-FRQ-20 | 2 |
| UI-FRQ-21 | 2 | UI-HEAD-01 | 4 | UI-HEAD-02 | 14 | UI-HEAD-03 | 8 |
| UI-HEAD-04 | 8 | UI-HEAD-05 | 14 | UI-HEAD-06 | 38 | UI-HEAD-07 | 4 |
| UI-HEAD-08 | 4 | UI-HEAD-09 | 6 | UI-HEAD-10 | 12 | UI-HEAD-11 | 2 |
| UI-HEAD-12 | 4 | UI-HEAD-13 | 4 | UI-KEY-01 | 10 | UI-KEY-02 | 12 |
| UI-KEY-03 | 6 | UI-KEY-04 | 6 | UI-KEY-05 | 10 | UI-KEY-06 | 4 |
| UI-KEY-07 | 4 | UI-KEY-08 | 4 | UI-KEY-09 | 16 | UI-KEY-10 | 16 |
| UI-KEY-11 | 14 | UI-KEY-12 | 2 | UI-KEY-13 | 8 | UI-KEY-14 | 26 |
| UI-KEY-15 | 16 | UI-KEY-16 | 18 | UI-KEY-17 | 4 | UI-KEY-18 | 4 |
| UI-KEY-19 | 10 | UI-KEY-20 | 8 | UI-KEY-21 | 4 | UI-LNR-01 | 12 |
| UI-LNR-02 | 2 | UI-LNR-03 | 108 | UI-LNR-04 | 16 | UI-MORE-01 | 2 |
| UI-MORE-02 | 2 | UI-MORE-03 | 6 | UI-MORE-04 | 34 | UI-MORE-05 | 10 |
| UI-MORE-06 | 6 | UI-MORE-07 | 6 | UI-MORE-08 | 2 | UI-MORE-09 | 4 |
| UI-MORE-10 | 0 | UI-MORE-11 | 2 | UI-MRK-01 | 2 | UI-MRK-02 | 2 |
| UI-MRK-03 | 2 | UI-MRK-04 | 2 | UI-MRK-05 | 4 | UI-NAV-01 | 6 |
| UI-NAV-02 | 6 | UI-NAV-03 | 4 | UI-NAV-04 | 10 | UI-NAV-05 | 6 |
| UI-NAV-06 | 2 | UI-NAV-07 | 20 | UI-NAV-08 | 4 | UI-NAV-09 | 6 |
| UI-NAV-10 | 14 | UI-NAV-11 | 2 | UI-NAV-12 | 2 | UI-NAV-13 | 4 |
| UI-QBAR-01 | 2 | UI-QBAR-02 | 2 | UI-QBAR-03 | 4 | UI-QBAR-04 | 20 |
| UI-QBAR-05 | 8 | UI-QBAR-06 | 28 | UI-QBAR-07 | 2 | UI-QBAR-08 | 4 |
| UI-QBAR-09 | 2 | UI-QBAR-10 | 2 | UI-QCOL-01 | 26 | UI-QCOL-02 | 4 |
| UI-QCOL-03 | 4 | UI-QCOL-04 | 2 | UI-QCOL-05 | 12 | UI-QCOL-06 | 2 |
| UI-QCOL-07 | 2 | UI-REVIEW-01 | 2 | UI-REVIEW-02 | 4 | UI-REVIEW-03 | 2 |
| UI-REVIEW-04 | 2 | UI-REVIEW-05 | 4 | UI-REVIEW-06 | 2 | UI-REVIEW-07 | 2 |
| UI-SEP-01 | 66 | UI-SEP-02 | 14 | UI-SPLIT-01 | 4 | UI-SPLIT-02 | 2 |
| UI-SPLIT-03 | 2 | UI-SPLIT-04 | 4 | UI-SPLIT-05 | 2 | UI-SPLIT-06 | 2 |
| UI-SPLIT-07 | 6 | UI-SPLIT-08 | 60 | UI-SPLIT-09 | 28 | UI-TIMER-01 | 10 |
| UI-TIMER-02 | 2 | UI-TIMER-03 | 12 | UI-TIMER-04 | 4 | UI-TIMER-05 | 6 |
| UI-TIMER-06 | 4 | UI-TIMER-07 | 2 | UI-TIMER-08 | 2 | UI-TIMER-09 | 2 |
| UI-TIMER-10 | 2 | UI-TIMER-11 | 4 | UI-TIMER-12 | 4 | UI-TIMER-13 | 2 |
| UI-TIMER-14 | 2 | UI-TIMER-15 | 4 | UI-TIMER-16 | 4 | UI-TIMER-17 | 2 |
| UI-TIMER-18 | 2 | UI-TIMER-19 | 2 | UI-TIMER-20 | 6 | UI-TIMER-21 | 2 |
| UI-TIMER-22 | 4 | UI-TYPE-01 | 4 | UI-TYPE-02 | 10 | UI-TYPE-03 | 16 |
| UI-TYPE-04 | 8 | UI-TYPE-05 | 54 | UI-TYPE-06 | 4 | UI-TYPE-07 | 8 |
| UI-TYPE-08 | 4 | UI-TYPE-09 | 16 | UI-TYPE-10 | 4 | UI-UBK-01 | 2 |
| UI-UBK-02 | 2 | UI-UBK-03 | 2 | UI-UBK-04 | 4 | UI-UBK-05 | 8 |
| UI-UBK-06 | 8 | UI-UBK-07 | 2 | UI-UBK-08 | 6 | UI-UBK-09 | 2 |
| UI-UBK-10 | 2 | UI-UBK-11 | 2 | UI-UBK-12 | 8 | UI-UBK-13 | 2 |
| UI-UBK-14 | 2 | UI-UNK-01 | 8 | UI-UNK-02 | 4 | UI-ZM-01 | 2 |
| UI-ZM-02 | 16 | UI-ZM-03 | 2 |  |  |  |  |
| DEC-01 | 4 | DEC-02 | 70 | DEC-03 | 2 | DEC-04 | 6 |
| DEC-05 | 14 | DEC-06 | 18 | DEC-07 | 8 | DEC-08 | 2 |
| DEC-09 | 4 | DEC-10 | 118 | DEC-11 | 10 | DEC-12 | 30 |
| DEC-13 | 4 | DEC-14 | 4 | DEC-15 | 4 | DEC-16 | 10 |
| DEC-17 | 28 | DEC-18 | 4 | DEC-19 | 4 | DEC-20 | 18 |
| DEC-21 | 8 | DEC-22 | 8 | DEC-23 | 4 | DEC-24 | 36 |
| DEC-25 | 12 | DEC-26 | 14 | DEC-27 | 6 | DEC-28 | 4 |
| DEC-29 | 12 | DEC-30 | 20 | DEC-31 | 22 | DEC-32 | 46 |
| DEC-33 | 6 | DEC-34 | 4 | DEC-35 | 4 | DEC-36 | 8 |
| DEC-37 | 4 | DEC-38 | 20 | DEC-39 | 30 | DEC-40 | 10 |
| DEC-41 | 374 | DEC-42 | 6 | DEC-43 | 18 | DEC-44 | 4 |
| DEC-45 | 6 | DEC-46 | 8 | DEC-47 | 14 | DEC-48 | 10 |
| DEC-49 | 6 | DEC-50 | 16 | DEC-51 | 26 | DEC-52 | 2 |
| DEC-53 | 76 | DEC-54 | 14 | DEC-55 | 20 | DEC-56 | 16 |
| DEC-57 | 12 | DEC-58 | 28 | DEC-59 | 12 | DEC-60 | 10 |
| DEC-61 | 6 | DEC-62 | 2 | DEC-63 | 16 | DEC-64 | 130 |
| R2 | 14 | R10 | 4 | R11 | 2 | R17 | 4 |
