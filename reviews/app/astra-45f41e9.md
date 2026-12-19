# Independent browser review of app fidelity · Astra · [#99](https://github.com/junepark678/ap-cybersecurity-prep/issues/99)

**Hold at the browser stage.** Wide log rows wrap in both engines, contrary to DEC-41. The assertion report also needs three explicit applicability decisions and better links between some IDs and their actual checks. The fixture evidence supports the practice flow, the original separator and neutral browser title. Desktop and release-form acceptance remain open.

Reviewed 2026-12-19 at `45f41e9b1de4423b2bd7ddb111c68dd4eb406223`. Independent ROOM-CLEAN review. I read the issue and used only the clean specifications, decisions, fixture browser evidence and offline operation of that revision. I excluded audits, external references and other reviews. I made no checkout, product or tracker changes. This is one reviewer’s report. No release approval is given.

## Findings for the gate owner

### A1 · Wide logs cannot scroll sideways · blocks browser fidelity

**Rule.** `specs/ui/decisions.md:123` assigns UI-SPLIT-08 and UI-FRQ-17 to DEC-41. Wide blocks scroll inside their own wrappers and row numbers remain pinned. `docs/decisions/ui-unknowns.md:67,130` explicitly chooses horizontal log scrolling to preserve columns and asks for a sideways check.

**Reproduction.** In either HTTP engine at 1280 × 800, device scale 1, choose `fx-full`, enter an alias, Begin, Start, then use the question menu to open Q5. Inspect the second log row. Next, use the review page, acknowledge the early end, Skip Break, then press Home on the divider to set its left share to 30%. Select Source 1 and inspect row 1. Select Source 2 at the same split for a table control. I counted distinct vertical positions of range rectangles over the text and tried setting each candidate container’s `scrollLeft` to its `scrollWidth`.

| Location | Chromium client / scroll width, final x (px) | WebKit client / scroll width, final x (px) | Observed behavior |
|---|---|---|---|
| S3 Q5, row 2, 200 characters | 664 / 664, 0 | 664 / 664, 0 | Three visual lines |
| S8 Source 1, row 1, 66 characters | 300 / 300, 0 | 315 / 315, 0 | Three visual lines |
| S8 Source 2, wide table | 298 / 589, 291 | 313 / 583, 270 | Horizontal motion in both engines |

Both logs compute `white-space: pre-wrap` and `overflow-wrap: anywhere`. No ancestor provided the missing sideways travel. See `blocks--log-200-wrap-column-1280x800.png`, `annotations--log-narrow.png`, `reader--log-wrapped-row-on.png` and Q5 behind `more--exit-dialog.png`. The student loses the alignment of wide records. I saw no lost text. In a separate check a highlight survived Source 1 → Source 2 → All Sources → Source 1. Typing b at the saved caret between a and c in Part B produced abc. The required test of a log annotation after horizontal motion remains impossible here.

**Why green tests miss this.** There are 368 records for DEC-41. `blocks.spec.ts:212,247,361–362` accepts or expressly expects wrapping. `workspace.spec.ts:329–364` sets an offset and checks visible row numbers without requiring positive motion. A stationary gutter on a stationary log passes. The narrow example and the table control isolate this from a general browser scrolling problem.

**Action.** Track this against DEC-41. Restore horizontal scrolling within wide preformatted blocks with fixed, selection-excluded row numbers, or explicitly supersede the ruling before changing the acceptance target. Assert positive travel on a wide fixture log, stable row alignment and gutter position, copy/annotation boundaries and restoration of offsets across tabs and review in both engines. Include wide code in the regression check. The demonstrated failure here is for logs.

### A2 · Coverage records can overstate what the named check proves

| ID | Direct evidence and gap | Independent disposition and action |
|---|---|---|
| UI-FRQ-01 | Both records come from `workspace.spec.ts:625–646`, which guards against answer data leaking during S8. That check would pass with missing editors. | One multi-part question with A–E typed in the app was present. I typed into separate parts and verified that leaving only C blank identified C on S9. See also `workspace.spec.ts:116,408,553` and `sittings.spec.ts:33`. Attach the ID to the actual layout and writing assertions. |
| UI-KEY-21 | The two direct records at `editor.spec.ts:676,703` cover Copy with read-only ownership. | Cut, Copy and Paste worked as specified under DEC-63 in `editor.spec.ts:173,269` and my live editor check below. Record this ID on the three-command test as well. |
| UI-DEV-02 | Both direct records at `break.spec.ts:430–435` cover the practice-off branch. | I operated both practice confirmations with the keyboard. Positive coverage exists under DEC-25 in `break.spec.ts:297` and `workspace.spec.ts:1128`. Carry the deviation ID through those checks. |

These are traceability gaps. I sign the supplementary behavioral checks above as Astra, 2026-12-19. The zero-record cases below also need to be carried into the acceptance record. Neither finding has a tracker disposition established by this review. The gate owner should link a resolution or reasoned deferral for each.

## Evidence and independent operation

Clean authorities were `specs/ui/requirements-shell.yaml`, `requirements-flow.yaml`, `shell-and-section-1.md`, `flow-tools-section-2.md`, `decisions.md`, `specs/exam-format.md` and the UI, practice/results and architecture decisions in `docs/decisions/`, including ADR 0002’s supersession. Test paths below are relative to `app/e2e/` at the reviewed revision. PNG names refer to the supplied `recheck/browser/screenshots/<project>/` tree.

- I reconciled `run.json`, `results.json`, `requirement-coverage.json` and the four JSONL shards 13, 19, 41325 and 41333. Run `5587d9c1-7d3c-4eff-b6c1-6332670dcf2b` began 2026-12-19 06:15:32 UTC. Chromium 160.0.8195.19 and WebKit 27.2 ran the HTTP suite.
- I rebuilt the fixture distribution from a disposable archive of this commit using the offline frozen dependency cache, generation and build steps. All 56 distribution files matched the supplied fixture build byte for byte. The SHA-256 of `app.js` was `88760214a1aa6f0c638a666fe264db6e792ec0f30c811fbad06c05244a29b959`.
- I used the existing Playwright runner pointed at scratch under the cache, with a read-only mount, Podman networking disabled and at most two workers. Separate scratch test drivers exercised the running build. They did not alter the recorded coverage.

| Supplied project | Passed | Skipped | PNGs | App coverage records |
|---|---:|---:|---:|---:|
| chromium-http | 560 | 5 | 501 | 1,894 |
| webkit-http | 560 | 5 | 501 | 1,894 |
| chromium-file | 8 | 0 | 3 | 0 |
| Total | 1,128 | 10 | 1,005 | 3,788 |

Zero unexpected failures, flakes or retries. The five skips per HTTP engine were four desktop-only checks at `robustness.spec.ts:220` for navigation involving a marked own-origin blob, an unmarked blob, an other-origin blob and an invalid UUID path, plus the disabled deliberate failure at `seeded.spec.ts:7`. No credit for those ten executions.

| Independent run | Work and outcome |
|---|---|
| `5ec5d363-333c-491f-bfb2-4a11e80f52f0` | 363/363 Chromium HTTP checks passed. Replayed sittings, tools-coverage, editor, reader, keys, break, more, timer, workspace, directions, eliminator, annotate, navigator, split, results, flow-coverage and visual-coverage suites. |
| `edcd1722-9594-42cc-94c8-f8b5d0d1c87d` | 10/10 custom checks completed across both HTTP engines. Keyboard tour from Home through Results, More actions, title and marks, separator geometry, panel changes, exit deadlines and five-minute warning in a live editor. |
| `b93dd153-02a9-46e3-a076-f45cbd2c165d` | Six probes across both engines. The log measurement produced A1. Other probes checked the S9 blank-part jump, cancelling end without changing the deadline and source annotation/caret retention. Completion of a measurement does not establish conformance. |
| `ab9367fd-83cd-48c2-ac9e-b23b681f04fe` | 4/4 endpoint and clearing checks passed across both engines using seeded finished attempts. |
| `863949e0-36c9-4ca7-afe5-cd20669d3521` | 4/4 live clipboard, subscript and annotation edit/cancel/delete/save checks passed across both engines. |

I reran the tour with the confirmation action scoped to the active dialog after a broad test locator matched multiple controls. A separate radio-key probe (`7b0677ad-d5fd-4461-b3d0-e2d6ff185ed2`) showed Chromium wrapping Right from the last choice and WebKit stopping at the end. Using Left then Right worked in both. No ruling requires end wrapping. The independent runs above are separate from the supplied counts.

## Coverage, applicability and stale IDs

I parsed the 193 flow and 121 shell entries and the Requirements column of each DEC row. The 120 distinct assigned UI IDs include every unknown and unverified requirement. The measured, documented and decided union is 314. The decided row overlaps the basis rows. Each count is a recorded check call, so repeat visits, parameterization and engine duplication all count. A high count cannot establish the meaning of an assertion.

| Population | IDs with calls / defined | Calls in the two HTTP projects |
|---|---:|---:|
| Measured | 98 / 100 | 1,230 |
| Documented | 116 / 117 | 576 |
| Unknown | 63 / 63 | 404 |
| Unverified | 34 / 34 | 152 |
| Decided UI subset | 119 / 120 | 854 |
| UI union | 311 / 314 (99.04%) | 2,362 |
| DEC-01 through DEC-64 | 64 / 64 | 1,410 |
| R2 and R11 | 2 / 2 | 14 and 2 |

All 311 positively recorded UI IDs occur in **both** HTTP projects. I matched every app record to a passed project and full test path, then compared the raw IDs and counts to the definitions and coverage output. All 3,822 raw rows shared the run ID. I excluded 34 harness self-test rows. Of 3,788 app records, none had a missing passing test, stale run, undefined ID or mismatched UI count. The coverage output’s `assertedIdsNotDefined` was empty. No orphan UI references surfaced in the clean UI and decision text or browser specs. The gap UI-FLOW-22 through UI-FLOW-29 has no definitions. Harness-only placeholder keys such as DEC-90, R90 and FIXTURE keys received no app credit. R10 and R17 each have zero direct calls under their own names and are checked through the UI and DEC paths below. R14 and R20 are external rulings on titles and browser/desktop scope.

Stale saved IDs were also considered. `home.spec.ts:421` denies opening unreadable, changed or unmatched records. `history.spec.ts:86,106,132,191` exercises a reused key before a storage event, replacement while results load, a retained ID with a changed record and a delayed replacement. The passing browser results support rejecting a stale target or avoiding a redirect to the wrong attempt. These tests come from the supplied suite.

### Signed manual checks for IDs with zero calls

**Astra · 2026-12-19 · both HTTP engines · reviewed commit above.** I sign the following checks of applicability and the observable replacement behavior. Keep the raw zeros. The absent reference states and inaccessible dimmed tint have no literal browser measurement here.

| ID | Applicable rule and evidence | Disposition |
|---|---|---|
| UI-DLG-13, documented | The named Next button belongs to the extended-time reference dialog. Under R10, DEC-19, DEC-25 and UI-DLG-14, review Next opens S5. In both sections my keyboard tour found no Next inside S5, an unchecked acknowledgment and a disabled End Section. Space enabled it and confirmation reached S6 or S10. `break.spec.ts:297,415,430`, `flow-coverage.spec.ts:245`, `visual-coverage.spec.ts:419`. | Reference-only control superseded. The practice replacement worked. |
| UI-MORE-10, measured, DEC-15 | Conditional on Reference being enabled. I found neither Reference nor Calculator in either section or review, in the five menu rows or on the keyboard route. `tools-coverage.spec.ts:137` and `visual-coverage.spec.ts:77–108` support UI-HEAD-08, UI-HEAD-13, UI-MORE-09 and UI-FRQ-18. | Omission as decided. Panel geometry, drag, movement controls, shortcut and focus stops are inapplicable. |
| UI-FOCUS-02, measured | DEC-10 and DEC-21 put focus on the Directions text above the scrim. In both engines I saw focus move and content become inert. The dimmed content/footer do not retain an active ring. `visual-coverage.spec.ts:287,305–316` samples the ordinary #9095d1 ring above and dimmed white #b3b3b3 at the old position. See `directions--panel-open-section-I-1909x951.png`. | No reachable underlying focus ring to sample for #6a6fab ±8. Focus transfer worked. Keep the color measurement unverified unless the gate explicitly accepts this applicability ruling. |

The three manual records account for the remaining IDs. The coverage artifact alone falls short of 100%, and A1 remains an observed contradiction even if all three dispositions are accepted.

## Numbered flow and image walk

I inspected the supplied image set on contact sheets and opened the key states and details at larger scale. The names below apply to the matching Chromium and WebKit HTTP directories. The numbered route follows `flow-tools-section-2.md` §3.2, including the retired state and overlays. Timing claims also rely on operation and assertions. A still alone cannot prove a deadline or absence of an intermediate state.

| State | Screenshot evidence | Check and outcome |
|---|---|---|
| S0 · Home | `sittings--01-home.png`, `home--home-in-progress-and-completed.png` | Local catalog and Choose. Resume entries precede available forms. History, Results and import are reachable. |
| S1 · Setup | `sittings--01-setup.png`, `home--setup.png`, `home--setup-untimed.png` | Form and durations, blank name gate, Standard and practice on by default, Back and Begin. Untimed forces practice. No administrative entry. |
| S2 · Section I intro | `sittings--01-section-i-intro.png`, `sittings--06-intro-untimed.png` | One directions screen before Q1. The fixture’s 90 minutes are intact until Start. Untimed lacks the countdown. |
| S3 · Questions | `sittings--01-question-1.png`, `sittings--01-split-annotated.png`, `sittings--01-navigator.png`, `sittings--01-time-up-section-i.png` | Single column and split stimulus, question controls, footer and menu. Back absent on Q1. Navigation and marked/answered states work. Last Next reaches review. Expiry locks I and goes to break. A1 affects wide logs. |
| S4 · Review I | `sittings--01-review-page.png`, `sittings--05-strict-review-i.png` | Full numbered card, blank and marked states, no center pill. Cell jumps and Back to the last question. Practice Next opens S5. Strict waits for expiry. |
| S5 · Confirmation | `sittings--05-early-end-dialog-i.png`, `sittings--05-early-end-dialog-ii.png`, `break--early-end-dialog-checked.png` | From the two reviews only. Fresh checkbox gates End Section. Cancel restores review, confirmation locks the section. No early-end control on S8. |
| S6 · Scheduled break | `sittings--01-break.png`, `sittings--02-break-0-03.png`, `sittings--02-break-ended.png` | 10:00 with Skip Break, then 0:00 held with Resume Testing Now. No More or automatic start. Either action starts the full Section II clock once. |
| S7 · Retired | `sittings--01-break.png` → `sittings--01-section-ii-start.png` and `sittings--02-break-ended.png` → `sittings--02-section-ii-after-resume.png` | No standalone screenshot is applicable. Both observed paths go directly from the activated break control to usable Part A. |
| S8 · Working view II | `sittings--01-section-ii-start.png`, `sittings--01-part-a-bold.png`, `sittings--01-part-e.png`, `sittings--01-parts-menu.png`, `sittings--01-time-up-section-ii.png` | All Sources first, tabs and numbered evidence left, A–E with separate editors right. The fixture starts at 60:00. No mark or early end. Next from E reaches review. Expiry reaches completion. A1 applies here too. |
| S9 · Review II | `sittings--01-section-ii-review.png`, `sittings--05-strict-review-ii.png` | A–E, No answer only, no center pill, Back to E. I left C blank, returned to its editor and cancelled a subsequent end at the unchanged deadline. Strict has no Next. |
| S10 · Completion | `sittings--01-completion.png`, `sittings--01-home-finished.png`, `sittings--07-completion-memory.png` | Local completion and return to Home with Results. The storage failure route warns, allows retry/export and avoids a false save claim. |
| O1 · Unscheduled break | `sittings--01-unscheduled-break-dialog.png`, `sittings--01-unscheduled-break.png` | Confirmation and full-screen break. Running clock, resume to origin. Both reviews and both working views covered. Expiry during O1 advances to S6 or S10. |
| O2 · Exit | `more--exit-dialog.png`, `sittings--04-home-after-exit-I.png`, `sittings--04-resumed-I.png`, `sittings--04-home-after-exit-II.png`, `sittings--04-resumed-II.png` | Acknowledged exit puts Resume on Home. Live resume restores the working location with elapsed time deducted. Review exit and reload have distinct destinations. |
| Results · after S10 | `sittings--01-results-summary.png`, `sittings--01-results-complete.png`, `results--summary-13-of-14.png`, `results--summary-complete.png`, `results--review-marked-wrong.png`, `results--self-scoring-part-B.png` | MCQ and review available first. Locked response, criteria and model material available after completion. Full FRQ and composite withheld until all 14 judgments. |

The Chromium local-file subset adds `offline-subset--boot-1280x800.png`, `offline-subset--boot-1366x768.png` and `offline-subset--boot-1920x1080.png`. Its eight tests cover boot from an unusual path, fixture list, on-demand question data, answer gating, policy refusals, no network attempts, storage and relative fonts. No full file-mode flow is claimed.

## Tool operation

The two columns report browser input paths exercised through Playwright. I replayed the app suites above and added live probes in both engines. My S0 → Results keyboard tour used actual Tab traversal, arrows, Space, Enter, Escape and shortcuts without injecting focus. Some focused component checks set up a selection or focus programmatically. Shortcut labels below use the Linux/Windows mappings. `keys.spec.ts:234–259,323,382,430,470` also tests simulated platform styles and the displayed fallback list. Simulated Mac mappings cannot establish physical delivery on macOS.

| Tool or action | Pointer result | Keyboard result | Evidence |
|---|---|---|---|
| §7.1 Timer | Hide and Show exchanged digits and icon. At 5:00 Hide was disabled and Close dismissed the notice. | Ctrl+Alt+T toggled visibility. I hid at 5:01 while working in B. At 5:00 input focus remained, the first press dismissed the notice and the second left the red timer visible. | `timer.spec.ts`, `flow-coverage.spec.ts:497,526`, deadline probes |
| §7.2 Annotate | Drag in stem or source, click Annotate, choose color, toggle underline, add a note, save, reopen and delete. Highlights survive view changes. Empty selection gives a hint. | Ctrl+H or Ctrl+comma then H opened a prepared selection. Palette arrows, Space underline, Tab and Enter saved. Space/Enter reopened, Escape discarded edits and Delete removed a saved mark. Creating the original noneditable text range entirely from keys was not established. | `annotate.spec.ts:142,303,401,773`, `tools-coverage.spec.ts:23`, live note probe |
| §7.3 Option Eliminator | Toggle, strike and Undo worked separately. Striking the selected choice cleared it. Choosing a struck option restored and selected it. Mode and strikes survived resume within I. | Ctrl+Alt+O toggled. Ctrl+Alt+1–4 struck/restored, enabling mode first. Focused Enter/Space did not select by accident. | `eliminator.spec.ts:99,184,276,306,349`, `tools-coverage.spec.ts:79` |
| §7.4 Mark for Review | Click on and off changed the indicator, menu and review independent of the answer. No mark in II. | Ctrl+Alt+V and the Windows Alt+P binding toggled in I. The command was inactive in II. | `eliminator.spec.ts:550`, `keys.spec.ts:241`, `tools-coverage.spec.ts:183` |
| §7.5 Line Reader | Assistive Technology switch worked. A 66 px clear strip followed the pointer in the 30% black mask and allowed clicks through. | Ctrl+L, the L fallback and Space on the switch worked. Up/Down moved 22 px in the reading pane, scrolling at its edge. Editing and choice arrows retained their own behavior. | `reader.spec.ts:75,131,157,177,199,252`, `tools-coverage.spec.ts:222` |
| §7.6 Zoom | No page button by design. No native pinch or host pointer zoom tested. Simulated scaled layouts and scrolling at the 960 × 540 floor were checked. | Plus/Equals, Minus, zero and keypad variants reached the host unconsumed. Normal and simulated 80%, 125%, 150% and 200% layouts checked. Actual host scale changes, reset, persistence and limits remain unverified. | `reader.spec.ts:308,361,384`, `visual-coverage.spec.ts:51` |
| §7.7 More | Click opened five rows in the decided order. Switching from Directions or a draft closed the old panel. An outside press on an open navigator was consumed. | Tab → Enter, Home, Down and Enter reached each of the five items. Escape restored More after a menu launch. | `more.spec.ts:67,147,182`, `visual-coverage.spec.ts:119`, live tour |
| More · Help | Row opened the scrollable guide and Close restored context. Completion Help also worked. | Ctrl+Alt+H and the menu route opened it. Repeating the chord or Escape closed it. | `more.spec.ts:147,182,587`, `completion.spec.ts:318` |
| More · Shortcuts | Row displayed platform actions and fallbacks. Close preserved the underlying selection. | F1 and the menu route opened it. Keyboard scroll and repeat/Escape dismissal worked. | `keys.spec.ts:94,470`, `more.spec.ts:147` |
| More · Assistive Technology | Third row exposed the reader switch, zoom guidance and accommodation limitation. | Menu arrows and Enter opened the panel. Tab and Space changed the reader. Escape returned focus. | `tools-coverage.spec.ts:222`, live tour |
| §7.8 Unscheduled Break | Acknowledgment gated confirmation. Resume restored the originating view while time continued. | Fourth row, Space, Tab, Enter and Resume Testing returned me to Q2. | `more.spec.ts:274,361,394,408`, `flow-coverage.spec.ts:421,436,465` |
| §7.9 Exit the Exam | Last row showed the running-clock warning. Cancel returned to More. Confirmed exit enabled self-service resume. | Fifth row, Space and Enter reached Home. Tab and Enter resumed Q2. | `more.spec.ts:453,511,541`, `sittings.spec.ts:574`, live tour |
| Directions | Click opened it, Close or scrim closed it, underlying press consumed. Timer remained usable. | Ctrl+Alt+Shift+D focused the text. Escape or repeat dismissed it. F6 and Shift+F6 cycled the available regions. | `directions.spec.ts`, `keys.spec.ts:259,299`, live tour |
| Answer options | Click selected, replaced or cleared one A–D choice. | Enter, Space and Ctrl+Shift+1–4 agreed. DEC-33 and DEC-64 omit fifth-choice actions. | `visual-coverage.spec.ts:219`, `keys.spec.ts:241` |
| Question and part menus, review, Back/Next | Pill, numbered and lettered destinations, review link, Back and Next navigated. The review lacks the pill. | Ctrl+Alt+G, grid navigation, Tab/Enter, Ctrl+Alt+B/X and Escape worked. S9 letter jump returned to the correct editor. | `navigator.spec.ts:361,417,488,551`, `workspace.spec.ts:465,896,1081` |
| Split divider | Live drag clamped at 30–70%. Double click reset to 50%. | Left/Right moved five points. Home/End reached limits. I moved to 55% and reset with Enter. | `split.spec.ts:177,303`, live tour |
| Sources and evidence | Clicking individual tabs and All Sources retained independent views and the right-hand editor. Wide table travel worked. Wide log travel failed A1. | One tab stop, arrows, Home and End selected tabs. No horizontal log travel available. | `workspace.spec.ts:208,250,273,306,329`, live source probes |
| Review confirmation | Return, Close and checking then confirming worked on the practice path. | Escape cancelled, a fresh Space acknowledgment enabled confirmation, Enter locked the section. | `break.spec.ts:297`, `workspace.spec.ts:1128` |
| Skip Break / Resume Testing Now | Clicking either started Part A once, including repeated activation at the boundary. | Tab and Enter started II. The zero state waited for activation. | `break.spec.ts:486,524,538,557,566` |
| Results and self-scoring | Tabs, parts, criterion choices, combined filters and question detail worked. Answers remained read-only. | Tabs and arrows retained focus. I set and cleared judgments by keyboard and reopened Results. | `results.spec.ts:279,316,442,473,530,582,782`, endpoint probes |
| Home, Setup and history | Choose, practice and timing controls, resume, results, export, confirmed deletion and import worked in the browser. | Tab, name entry, timing arrows, activation and focus return worked. Native file picker and download handling by keyboard untested. | `home.spec.ts:122,207,299,463,483`, `robustness.spec.ts:163` |

### Section II editor

All twelve functions were exercised in `editor.spec.ts:173–304` using the editor lab. The picker is also tested around lines 499–560. `workspace.spec.ts:408,553,587,653,785,920,954` and `sittings.spec.ts:33` exercise live part isolation, key ownership, persistence, focus and late input. I additionally operated bold, indent, subscript and the clipboard in live Part A. The lab provides the individual command checks for the remaining functions.

| Function | Pointer result | Keyboard result |
|---|---|---|
| Bold | Toggle applied only to the intended run. | Ctrl+B toggled and persisted. |
| Italic | Toggle applied to the intended run. | Ctrl+I toggled and persisted. |
| Underline | Toggle applied to the intended run. | Ctrl+U toggled and persisted. |
| Superscript | Raised the marked run. | Ctrl+Shift+Equal toggled the mark. |
| Subscript | Lowered the marked run. | Ctrl+Shift+Minus and the S fallback toggled it. |
| Undo | Button reversed the edit. | Ctrl+Z reversed it. |
| Redo | Button restored the edit. | Ctrl+Y and Ctrl+Shift+Z restored it. |
| Symbols | Button opened the picker and selection inserted at the caret. | Ctrl+Shift+Slash, arrows and Enter inserted. Escape cancelled and refocused the box. |
| Indent | Button stored one indent. | Alt+F10, End, Enter stored one indent. |
| Cut | Button cut the selection once. | Ctrl+X once. The A fallback removed the live selection. |
| Copy | Button copied once. | Ctrl+C once. The C fallback copied the live selection. |
| Paste | Chromium with permission inserted once. WebKit refused the asynchronous read, kept the text intact and showed Ctrl+V guidance. | Ctrl+V inserted once. The W fallback used the same button policy. In WebKit I followed the prompt and got exactly one insertion. |

The toolbar took one Tab stop. Alt+F10, arrows, Home/End and Escape moved within or returned from it. Fallback letters follow Control+comma and release. In the live clipboard probe the value progressed from `alpha` to `alphaalpha`, then empty after Cut, then `alphaalpha` again. I did not operate the native macOS Edit menu.

## Deviations and decisions

This table covers the §10 deviations, the explicit deviations in `specs/ui/decisions.md` and the seven items in `docs/decisions/practice-and-results.md`. The named tests identify the behavior checked at this commit.

| Deviation | Browser outcome | Test evidence |
|---|---|---|
| R17, UI-DEV-01, DEC-26 · break skip | Skip available during the ten-minute countdown including strict mode. Both Skip and zero-time Resume lead directly to S8. Repeated input starts it once. | `break.spec.ts:264,486,524,538,557,566`, `sittings.spec.ts:33,383,679` |
| R10, UI-DEV-02, DEC-19/25 · early end | Practice defaults on. S4 and S9 require explicit confirmation. Fresh checkbox after cancellation. Strict omits Next and suppresses the shortcut. S8 only goes to review. | `break.spec.ts:297,415,430,461`, `workspace.spec.ts:1128,1164`, `sittings.spec.ts:638,679` |
| Timing choices | Standard, time and a half and untimed visible at setup. Extended eligibility in I still follows the switch after the ordinary deadline. Untimed omits automatic section expiry and retains confirmed ends and the scheduled break. | `home.spec.ts:207`, `flow-coverage.spec.ts:72,215,245`, `sittings.spec.ts:712` |
| R11, UI-DEV-03, R14, DEC-18 · solo entry, alias and titles | Home → short Setup → intro → Q1. Blank name cannot start. Local name and neutral numbered forms. No sign-in, check-in, room/start codes, identity checks, pledge, proctor or device lock. | `home.spec.ts:80,122,526`, `flow-coverage.spec.ts:34`, independent keyboard tour |
| DEC-28/29 · exit and recovery | Fresh acknowledgment. Deadline continues while closed. I resumed at +4 and +12 minutes past the I deadline and observed 6:00 and 0:00 respectively on S6. Both actions then gave 60:00 on S8. Expired II reconciles to completion. | `more.spec.ts:453,541`, `home.spec.ts:256,279`, `completion.spec.ts:451`, `sittings.spec.ts:574`, live deadline probes |
| DEC-30/31 · local finalization and history | No upload or pending submission. Storage failure keeps work, retry and export available. Finished and unfinished history, a separate new attempt, transfer by file, confirmed deletion, and recovery of Results. | `flow-coverage.spec.ts:351`, `completion.spec.ts:177,202,302,337,400`, `home.spec.ts:80,299`, `history.spec.ts`, `robustness.spec.ts:163`, `sittings.spec.ts:757` |
| Local results, rubric and review | Immediate MCQ breakdown, explanations and combined filters. Fourteen explicit decisions gate FRQ total and weighted percentage. Clearing any one hides both. Read-only exam content and no official scale. | `results.spec.ts:117,167,179,213,279,316,390,473,530,582`, `sittings.spec.ts:33`, independent endpoint checks |
| DEC-01 · omit device status | 84 px page header, host title strip outside page, no simulated device percentage. | `frame.spec.ts:127–148,269` |
| DEC-16 · assistive panel | Third row is a local reader switch and zoom guide with accommodations unavailable. No timer pause. | `more.spec.ts:182`, `tools-coverage.spec.ts:222`, `flow-coverage.spec.ts:497,526` |
| DEC-64 · fallback keys | Physical-code prefix sequences for supported commands, with modal and typing exclusions. Fallback content and primary bindings are shown. OS interception is outside browser scope. | `keys.spec.ts:68,241,323,382,430,470`, `editor.spec.ts:304`, `workspace.spec.ts:746,772,839`, live fallback checks |

**Timing and score controls.** The normal full fixture is 90/60 minutes. `flow-coverage.spec.ts:72` substitutes 80/50 in the question response to check package-derived deadlines down to the last millisecond. The fixed-clock tests also cover expiry on review, in overlays and without an extra confirmation (`sittings.spec.ts:442,813`). These inputs do not establish the actual five form durations. I checked the scoring arithmetic independently. Weighting MCQ at 70% and FRQ at 30% gives 73.93% for 45/60 and 10/14. With 40/60 the change from 9/14 to 10/14 moves 65.95% to 68.10%. Starting with 13 judgments in each of two seeded endpoint attempts, I used the keyboard to obtain 0.00% and 100.00%, then restored Unscored and verified suppression after reopening in both engines.

**Remaining decision checks.** Read the counts below with the specific exceptions above. The following groups locate the supporting tests for the rest of the decisions.

| Decisions | Observed scope and evidence |
|---|---|
| DEC-02–09 | Zoom and its browser limits above. Roboto interface, Noto Serif reading and Roboto Mono code roles, Section I/II titles, Annotate and practice labels checked in `frame.spec.ts:160–167,269`, `blocks.spec.ts:340–371`, `visual-coverage.spec.ts:253`, `tools-coverage.spec.ts:137,169`. |
| DEC-10–15, 17 | Focus, hover, press, disabled states, separate stops, exclusivity and dismissal. I observed Directions ↔ More replacement, draft dismissal and return to More or review Next after cancellation. `visual-coverage.spec.ts:77,119,287,382,422`, `eliminator.spec.ts:349`, `more.spec.ts:147,182`. Two applicability limits above. |
| DEC-20–24, 27 | Intro and Directions, timer rounding and warning, running-clock unscheduled breaks. `directions.spec.ts`, `timer.spec.ts`, `flow-coverage.spec.ts:72,421,436,465`, live tour and deadline probes. |
| DEC-32–40 | One-column and split questions, independent scroll, fixed answer geometry, strike/selection conflict, marks and persistence. `question.spec.ts`, `split.spec.ts:125,177,213,250,303`, `visual-coverage.spec.ts:173,219`, `eliminator.spec.ts:276,306,511,550`. |
| DEC-41 | **Failed for wide logs**, A1. Table behavior was independently demonstrated. |
| DEC-42–46 | Six rows of ten cells, combined answer/current/marked states, bounded grid, legend, jumps and review footer. `navigator.spec.ts:81,116,185,217,349,361,417,488,551`, `flow-coverage.spec.ts:277`. |
| DEC-47–53 | Selection guard, palette, underline, overlap, persistence, discarding drafts and reader behavior. `annotate.spec.ts:142,303,401,453,598,773,852`, `tools-coverage.spec.ts:23`, `reader.spec.ts:75–252` and live probes. |
| DEC-54–61 | Source selection and offsets, part editors and labels, formatting, persistence before lock, footer, review and omitted II mark. `workspace.spec.ts:116,208,250,273,408,465,553,653,1081`, `editor.spec.ts`, `tools-coverage.spec.ts:183,269,326,355`. Source log travel remains subject to A1. |
| DEC-62/63 | Picker, caret, clipboard once and refusal path. `editor.spec.ts:173–304,499–560`, `workspace.spec.ts:954` and live editor checks. |

## R2, R11, titles and owner marks

**R2 passed in the browser.** I sampled `frame--flow-geometry-question-2-1920x1080.png` in both HTTP engines and independently measured every rectangle and computed fill of the three S3 separators at 1920 × 1080, device scale 1. Header rule at y=84–85 and footer rule at y=1005–1006 each span 1,920 px with 100 dashes, 20 whole periods. The 664 px question rule begins at x=628, y=173, with 35 dashes, seven scaled periods and the same 2 px thickness. At the reference band the colors in order are `#0e7c86`, `#e2a21b`, `#d4523d`, `#4a4fb0`, `#3e9a4b`. The dash/gap rhythm is `28 4 10 4 18 4 6 4 14 4` px, 96 px per period. Fractional edges on the scaled bar were checked by geometry (within 0.02 px). This agrees with `frame.spec.ts:98,152,269` and the responsive separator tests in `gallery.spec.ts`.

**R11 and browser title passed for the evidence inspected.** I matched project-specific SHA-256 multisets of the 1,005 screenshot files against the image attachments in the results. There were 917 distinct byte digests. I reviewed the image sheets, used sparse-text OCR on all unique images and checked ambiguous reads and small detail crops visually. I found no College Board, Bluebook or AP owner mark in the supplied screenshots and no administrative code or check-in flow. OCR alone cannot exclude stylized graphics.

The entry document and live student-facing `document.title` read **Practice Exam**. In both engines I checked the rendered text and title, alt and accessible-label attributes on the reachable numbered states, both confirmations, both navigators, Directions, the More dialogs, O1, O2 and Results. `home.spec.ts:526` uses a synthetic catalog to test neutral numbered titles and literal title handling. Development-only component pages use the unbranded titles Primitive gallery, Content block gallery and Response editor lab. Those are outside the student entry route. Neither an HTML title nor a content screenshot establishes the native window title. Native macOS menu strings are outside the text catalog per ADR 0002.

## Outstanding acceptance evidence

- This is a fixture-only browser review. `tools-coverage--synthetic-device-sources.png` uses synthetic evidence supplied by the test. I did not verify a real common prompt from a release form, a real 120/75-minute extended form, all five exams, a wall-clock full sitting or the completion of [#97](https://github.com/junepark678/ap-cybersecurity-prep/issues/97) and [#98](https://github.com/junepark678/ap-cybersecurity-prep/issues/98). Clock controls, seeded records and synthetic variations are identified above. I did not independently exhaust the 400-annotation budget, every boundary of every editor or every combined overlay state.
- ADR 0002 §§5, 7 and 13 require native evidence. No Tauri run, physical key delivery, real screen reader, pinch, fullscreen, native file transfer, native title/owner-mark inspection or quit/relaunch was available here. Obtain green `desktop-bundle` on Linux, macOS and Windows at the accepted commit, Linux smoke, the required production-mode smoke and macOS launch/relaunch with title and visible-content verification. Include desktop navigation-guard coverage for the skipped cases. Windows smoke becomes required after ten consecutive green runs on main. This review did not establish that history.
- [#132](https://github.com/junepark678/ap-cybersecurity-prep/issues/132) and [#133](https://github.com/junepark678/ap-cybersecurity-prep/issues/133) own the desktop evidence. Link the completed real-Mac checklist at the accepted commit covering keys, Tab order, persistence, export, zoom, fullscreen and resume after quit. Simulated mappings and Playwright WebKit cannot close those items.
- The supplied evidence contains browser counts, with no accepted-commit CI links or unit count verified here. Before a gate decision, attach `app` and `app-e2e` run links, unit and end-to-end counts, both independent reports and linked closed or explicitly deferred findings with reasons. I did not consult any second report, create issues or decide tracker status.

## Appendix · recorded checks by ID

Use the prefix, a hyphen and the two-digit suffix. For example, `UI-ANN` with `01=2` means two recorded app checks for UI-ANN-01 across both HTTP projects. These are the raw totals before manual evidence. The four fixed inputs separately have R2=14, R10=0, R11=2 and R17=0.

| Prefix | Suffix = calls |
|---|---|
| UI-ANN | 01=2 · 02=4 · 03=4 · 04=2 · 05=4 · 06=2 · 07=2 · 08=6 · 09=10 · 10=6 · 11=6 · 12=2 · 13=8 · 14=4 · 15=2 · 16=2 · 17=6 · 18=12 · 19=2 · 20=6 · 21=2 · 22=2 · 23=6 · 24=2 · 25=6 · 26=2 |
| UI-BRK | 01=16 · 02=12 · 03=6 · 04=6 · 05=4 · 06=2 · 07=6 · 08=4 · 09=6 |
| UI-CHOICE | 01=12 · 02=16 · 03=16 · 04=2 · 05=18 · 06=8 · 07=2 · 08=2 · 09=24 · 10=2 · 11=2 · 12=4 |
| UI-DEV | 01=2 · 02=2 · 03=2 |
| UI-DIR | 01=16 · 02=12 · 03=14 · 04=20 · 05=32 · 06=2 · 07=4 |
| UI-DLG | 01=6 · 02=10 · 03=8 · 04=14 · 05=18 · 06=8 · 07=2 · 08=8 · 09=6 · 10=6 · 11=6 · 12=2 · 13=0 · 14=2 |
| UI-ELM | 01=4 · 02=2 · 03=4 · 04=2 · 05=4 · 06=4 · 07=2 |
| UI-END | 01=6 · 02=24 · 03=6 · 04=8 · 05=2 · 06=6 |
| UI-EXT | 01=2 · 02=2 · 03=2 · 04=6 · 05=2 |
| UI-FLOW | 01=2 · 02=4 · 03=2 · 04=8 · 05=4 · 06=2 · 07=4 · 08=4 · 09=4 · 10=2 · 11=2 · 12=2 · 13=2 · 14=2 · 15=2 · 16=2 · 17=6 · 18=8 · 19=2 · 20=2 · 21=4 · 30=2 · 31=2 · 32=4 · 33=4 · 34=2 · 35=2 · 36=2 · 37=2 |
| UI-FOCUS | 01=116 · 02=0 · 03=2 · 04=2 · 05=2 |
| UI-FOOT | 01=4 · 02=30 · 03=24 · 04=24 · 05=12 · 06=10 · 07=4 · 08=4 |
| UI-FRAME | 01=20 · 02=36 · 03=4 · 04=4 · 05=18 · 06=4 · 07=4 · 08=6 · 09=16 |
| UI-FRQ | 01=2 · 02=2 · 03=8 · 04=10 · 05=10 · 06=8 · 07=6 · 08=2 · 09=2 · 10=6 · 11=6 · 12=2 · 13=2 · 14=2 · 15=8 · 16=2 · 17=8 · 18=4 · 19=12 · 20=2 · 21=2 |
| UI-HEAD | 01=4 · 02=14 · 03=8 · 04=8 · 05=14 · 06=38 · 07=4 · 08=4 · 09=6 · 10=12 · 11=2 · 12=4 · 13=4 |
| UI-KEY | 01=10 · 02=12 · 03=6 · 04=6 · 05=10 · 06=4 · 07=4 · 08=4 · 09=16 · 10=16 · 11=14 · 12=2 · 13=8 · 14=26 · 15=16 · 16=18 · 17=4 · 18=4 · 19=10 · 20=8 · 21=2 |
| UI-LNR | 01=12 · 02=2 · 03=108 · 04=16 |
| UI-MORE | 01=2 · 02=2 · 03=6 · 04=34 · 05=10 · 06=6 · 07=6 · 08=2 · 09=4 · 10=0 · 11=2 |
| UI-MRK | 01=2 · 02=2 · 03=2 · 04=2 · 05=4 |
| UI-NAV | 01=6 · 02=6 · 03=4 · 04=10 · 05=6 · 06=2 · 07=20 · 08=4 · 09=6 · 10=14 · 11=2 · 12=2 · 13=4 |
| UI-QBAR | 01=2 · 02=2 · 03=4 · 04=20 · 05=8 · 06=28 · 07=2 · 08=4 · 09=2 · 10=2 |
| UI-QCOL | 01=26 · 02=4 · 03=4 · 04=2 · 05=12 · 06=2 · 07=2 |
| UI-REVIEW | 01=2 · 02=4 · 03=2 · 04=2 · 05=4 · 06=2 · 07=2 |
| UI-SEP | 01=66 · 02=14 |
| UI-SPLIT | 01=4 · 02=2 · 03=2 · 04=4 · 05=2 · 06=2 · 07=6 · 08=46 · 09=28 |
| UI-TIMER | 01=10 · 02=2 · 03=12 · 04=4 · 05=6 · 06=4 · 07=2 · 08=2 · 09=2 · 10=2 · 11=4 · 12=4 · 13=2 · 14=2 · 15=4 · 16=4 · 17=2 · 18=2 · 19=2 · 20=6 · 21=2 · 22=4 |
| UI-TYPE | 01=4 · 02=10 · 03=16 · 04=8 · 05=54 · 06=4 · 07=8 · 08=4 · 09=16 · 10=4 |
| UI-UBK | 01=2 · 02=2 · 03=2 · 04=4 · 05=8 · 06=8 · 07=2 · 08=6 · 09=2 · 10=2 · 11=2 · 12=8 · 13=2 · 14=2 |
| UI-UNK | 01=8 · 02=4 |
| UI-ZM | 01=2 · 02=16 · 03=2 |
| DEC | 01=4 · 02=68 · 03=2 · 04=6 · 05=14 · 06=18 · 07=8 · 08=2 |
| DEC | 09=4 · 10=98 · 11=10 · 12=30 · 13=4 · 14=4 · 15=4 · 16=10 |
| DEC | 17=28 · 18=4 · 19=4 · 20=18 · 21=8 · 22=8 · 23=4 · 24=18 |
| DEC | 25=12 · 26=14 · 27=6 · 28=4 · 29=12 · 30=20 · 31=22 · 32=46 |
| DEC | 33=6 · 34=4 · 35=4 · 36=8 · 37=4 · 38=20 · 39=30 · 40=8 |
| DEC | 41=368 · 42=6 · 43=18 · 44=4 · 45=6 · 46=8 · 47=14 · 48=10 |
| DEC | 49=6 · 50=16 · 51=24 · 52=2 · 53=74 · 54=14 · 55=18 · 56=16 |
| DEC | 57=10 · 58=26 · 59=12 · 60=10 · 61=6 · 62=2 · 63=12 · 64=130 |
