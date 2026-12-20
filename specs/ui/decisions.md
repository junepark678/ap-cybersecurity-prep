# Practice exam UI rulings

These are the practice defaults for [#21](https://github.com/junepark678/ap-cybersecurity-prep/issues/21).
Use them with the certified [shell](shell-and-section-1.md) and [flow](flow-tools-section-2.md)
specifications. Each **Requirements** cell assigns its IDs and their open states to one
decision. Other mentions are cross-references. The [decision record](../../docs/decisions/ui-unknowns.md)
compares the proposals, explains the deviations and gives acceptance checks.

Dimensions are CSS pixels at 100% zoom. Use the viewport and tolerance in each
certified record for measurements. A practice default says nothing about an
unverified reference screen. All icons, decoration and explanatory text are our own.

## Fixed inputs

- **R2** fixes the function and position of UI-SEP-01 and UI-SEP-02. Draw an original multicolour dashed rule across the full container width below the header, above the footer and below each question bar. It marks the boundary of each region. The table below records the sequence and rhythm. The five colour tokens are named `--sep-colour-1` through `--sep-colour-5`.
- **R10** requires confirmation for a practice early end (UI-DEV-02, UI-FLOW-15, UI-DLG-09). With both review pages present, only S4 and S9 can open that dialog. See DEC-25.
- **R11** replaces check-in with home and setup (UI-DEV-03). See DEC-18.
- **R17** requires Skip Break under constraint 8 (UI-DEV-01, UI-FLOW-17, UI-BRK-08). Both break controls go directly from S6 to S8. See DEC-26.

| Separator token | Value |
|---|---|
| `--sep-thickness` | `2px` |
| `--sep-colours` | `#0e7c86` `#e2a21b` `#d4523d` `#4a4fb0` `#3e9a4b`, in this order: one dash of each per period (B0.4, our own sequence) |
| `--sep-rhythm` | `28 4 10 4 18 4 6 4 14 4` px (dash, gap, one dash per colour), a 96 px period at the 1920 px reference band. Each rule draws whole periods across its container, 20 for a band and 7 for a question bar, so dashes and gaps scale with the container's width (B0.4) |

## Frame, type and labels

| Decision | Requirements | Ruling | Reason |
|---|---|---|---|
| DEC-01 | UI-FRAME-06 | Use an 84 px page header followed by the 2 px rule. Assume scale 1 for the shell test. Leave the title strip to the host. **Deviation.** Omit the device readout on all screens as permitted by UI-FRAME-07. | The 20 px allowance for host chrome preserves the offsets above the rule without simulating device status. |
| DEC-02 | UI-FRAME-09, UI-ZM-02 | Use whole-window page zoom including bands, overlays and dialogs. Use the host's next higher or lower step and limits, reset to 100% and accept native pinch where available. Support 80–200% per ADR 0001 section 13, including its scrollable 960 × 540 floor. | ADR 0002 uses webview zoom, so applying a second scale would shrink the available space twice. |
| DEC-03 | UI-ZM-03 | Keep the window zoom through navigation, review, overlays, breaks and section changes. Never reset it on a new attempt or write it to the attempt. | Zoom is a reading preference for that window. |
| DEC-04 | UI-TYPE-01 | Set interface labels, titles, controls and names in Roboto 400, 500 and 700. | These weights distinguish labels, titles and active controls at the specified cap heights. |
| DEC-05 | UI-TYPE-02 | Set reading text including directions, prompts and prose answers in Noto Serif 400 and 700, upright and italic. | The same letter shapes carry from a question to its answers. |
| DEC-06 | UI-TYPE-03 | Use Roboto Mono 400 and 700 for code, commands, binary strings and logs. Retain the grey inline chip. | Fixed-width glyphs keep columns aligned and match the interface family. |
| DEC-07 | UI-UNK-01 | Use the full titles “Section I” and “Section II” in the header, including review. | The short titles follow the recorded pattern and fit the left zone. |
| DEC-08 | UI-UNK-02 | Keep the specified operating labels, including “Exit the Exam” as the last More entry. Show practice status on setup only. | Stable labels make the controls easy to find during a sitting. |
| DEC-09 | UI-HEAD-12 | Label the highlighting and notes tool “Annotate” in both sections. | It matches the action and the space measured for its label. |

The 104 px separator coordinate and 770 px content height describe the shell
capture, which includes host chrome. Position header elements relative to the
separator on the page. Centre the timer, Hide, single question column and footer
pill on the common page axis per UI-HEAD-05 and UI-FOOT-07. Preserve the recorded x = 948.5
as a capture coordinate. Test the page alignment relative to its own centre.

## Controls and panels

| Decision | Requirements | Ruling | Reason |
|---|---|---|---|
| DEC-10 | UI-FOCUS-04 | Apply the UI-FOCUS-01 ring (3 px `#9095d1` with rounded corners) to every control and scroll region on keyboard focus, including shortcuts. Show it on any focus in typing fields and the focused Directions text. Pointer presses on buttons alone leave no ring. | Keyboard users can locate focus independently of selection. |
| DEC-11 | UI-FOCUS-05, UI-HEAD-04, UI-QBAR-04, UI-NAV-10, UI-DIR-04 | Use the state table below. Directions and Mark for Review are text controls, Go to Review Page is outlined and Directions Close is yellow. Each takes the DEC-10 ring. | Feedback should preserve the visible difference between a toggle and a primary action. |
| DEC-12 | UI-QBAR-06, UI-CHOICE-09, UI-NAV-04 | Give the eliminator toggle, each eliminate or Undo control and navigator Close separate keyboard stops with the ring. Enter and Space activate only the focused control. | Crossing out an answer must never also select it. |
| DEC-13 | UI-FOOT-04, UI-FOOT-06, UI-DLG-10 | Back matches Next and sits 16 px to its left wherever a previous destination exists. Omit Back on the first item. Render Next enabled even on a blank answer, or omit it per DEC-25. Apply the ring and state table to footer and dialog buttons. A disabled confirmation has no hover, press or activation. | Navigation stays free while irreversible actions require acknowledgment. |
| DEC-14 | UI-HEAD-11 | Open only one of Directions, More, the annotation sheet and the navigator at once. Repeating its opener closes it. Opening another closes the first, applying DEC-52 to drafts. Modals block the underlying controls. The timer alert and line reader are independent. | Competing panels can obscure the active control. |
| DEC-15 | UI-HEAD-08, UI-HEAD-13, UI-MORE-09, UI-MORE-10, UI-FRQ-18 | In both sections omit Reference and Calculator, their panels, movement controls, shortcuts and focus stops. Keep Annotate and More centred 112 and 56 px from the right edge. | The [exam format](../exam-format.md#assumptions) supplies neither tool, so the conditional panel and its states never apply. |
| DEC-16 | UI-MORE-08 | **Deviation.** Keep Assistive Technology third in the five-row More menu. Open an in-app panel with a Line Reader switch, zoom key guidance and a sentence explaining that accommodations are unavailable. Close or Escape returns focus to More. | A useful view aid keeps the menu navigable without offering unsupported accommodations. |
| DEC-17 | UI-MORE-11 | Help and Shortcuts open as scrollable modals. Title-row Close, Escape or the same shortcut closes the view. Restore the screen, scroll and selection, returning focus to More after a menu launch or to the invoker otherwise. Deadlines continue. | Reading instructions should preserve the student's place. |

### Pointer states for DEC-11 and DEC-13

Keep the base text, borders and focus ring during hover and press. Pressed
takes precedence over hover. Disabled pills use `#e6e6e6` with `#767676` text.
Choice boxes use DEC-34.

| Control | Hover | Pressed |
|---|---|---|
| Text action or More row | `#eeeeee` and underline | `#e0e0e0` and underline |
| Plain icon button | `#eeeeee` | `#e0e0e0` |
| Active icon toggle | 8% black over base | 16% black over base |
| Blue pill or answered cell | `#005da6` | `#005190` |
| Yellow pill | `#e0be2c` | `#c2a426` |
| Black pill | `#333333` | `#464646` |
| White outlined pill or empty cell | `#f5f5f5` | `#eeeeee` |
| White outline on dark background | 8% white over base | 16% white over base |

## Starts, deadlines and recovery

State names follow the [certified transitions](flow-tools-section-2.md#32-our-state-list).
A deadline takes precedence over an open dialog or a late action. At expiry, keep
work entered in time, lock the section and enter S6 from Section I or S10 from
Section II. Time spent on the scheduled break never reduces Section II time.

**Timed expiry (UI-FLOW-05, UI-TIMER-20).** At zero, lock input and change
phase immediately, before any further command. When a question or review
frame is on screen, hold that frame inert at 0:00 and announce “Time is up.
{section} has ended.” Use the section title from DEC-07. Show this notice
for **600 ms** after Section I and **1500 ms** after Section II, then show
S6 or S10 automatically. These are practice display timings. The notice
requires no action, grants no extra time and never shifts the break deadline
or delays saving. Skip Break and Resume Testing Now still open S8 directly.

| Decision | Requirements | Ruling | Reason |
|---|---|---|---|
| DEC-18 | UI-FLOW-36 | **R11 deviation.** S0 lists unfinished attempts above available exams. Each exam has a Choose button. It opens S1 with the exam title, durations, Name field, Practice mode switch, Back to S0 and Begin. Enable Begin for a nonblank name. Omit sign-in, room codes, check-in and start codes. | A student can identify the sitting and start it without a proctor. |
| DEC-19 | UI-FLOW-37 | On S1 default Practice mode to on. Turning it off removes early end for a timed sitting. Fix the choice at Begin and show Skip Break in either mode. B3.1 owns other options and results. | A student can practise finishing early under R10 or wait for standard expiry. |
| DEC-20 | UI-DIR-06, UI-FLOW-30 | Begin opens the untimed Section I intro (S2) once, with original directions in a 664 px column, the full time and Start. Start opens question 1 (S3) and starts its clock. In S8 place a brief directions lead above part A. Never enter S7. Keep the Directions panel available on both working and review screens, initially closed. | Students can read the first directions off the clock. R17 makes the second section immediately usable. |
| DEC-21 | UI-DIR-07 | Focus the Directions text on open. Keep the header operable and block the dimmed content and footer. Close, Directions, its shortcut, Escape or a scrim press dismisses the panel and restores focus to Directions. Consume the scrim press. A new panel replaces it. The timer toggle leaves it open. | Students can check the clock without losing their place in the directions. |
| DEC-22 | UI-TIMER-02, UI-TIMER-19 | Round positive time left up to a whole second, floor at zero and show total unpadded minutes and two seconds digits on all countdowns. Use package durations. Current forms start at 80:00 and 50:00. Display 60:00 then 59:59 across the hour. | One format keeps the meaning of the digits stable. |
| DEC-23 | UI-HEAD-06, UI-TIMER-08, UI-TIMER-11, UI-TIMER-12, UI-TIMER-13 | Start each section with the timer visible. Above 5:00, Hide replaces the digits with our 16 px timer icon named “Timer hidden” and changes to Show. Show restores live digits. Keep visibility through navigation and resume within the section. Use the focus ring on the pill. Neither action changes time. At 5:00, apply DEC-24. | A visible placeholder reminds the student that the clock is running. |
| DEC-24 | UI-TIMER-07, UI-TIMER-18 | In either section at 5:00 or less, force visible `#c0213e` digits and disable Hide in place. Once per section announce “Five minutes or less remain. The timer will stay visible.” in a nonmodal white notice centred under the timer, 8 px below the header rule, 320 px maximum width, 1 px red border and 8 px radius. Keep input focus. Close or the timer shortcut dismisses only the notice. Further toggles do nothing. | The warning stays readable without interrupting typing. |
| DEC-25 | UI-REVIEW-06, UI-FLOW-32 | **R10 deviation.** Omit review Next under standard timing without practice. In practice enable it only on S4 and S9 for early end. It opens S5 with the loss of unused time and the prohibition on reopening explained. Start unchecked. Checking the acknowledgment enables End Section. Return to section, Close or Escape cancels. Confirmation locks work and opens S6 from S4 or S10 from S9. | Standard timing requires waiting. A fresh acknowledgment prevents an accidental early finish in practice. |
| DEC-26 | UI-BRK-05, UI-BRK-07, UI-BRK-09, UI-FLOW-33 | **R17 deviation under constraint 8.** At 10:00 show Skip Break below the conduct list as a 44 px pill with a white outline and bold white text. At zero hold 0:00 and replace it in place with Resume Testing Now, a 44 px `#ffd832` pill with bold dark text. Either action immediately opens S8 at part A and starts the full clock exactly once. No confirmation, automatic start or intervening screen. | Students may skip the normally mandatory break and retain control of the start after a full break. |
| DEC-27 | UI-UBK-11 | Offer Unscheduled Break from S3, S4, S8 and S9 using the same confirmation and full-screen break. Cancel or Resume Testing restores the originating screen, including review, part, tab and scroll positions. The section clock runs throughout. Expiry goes directly to S6 or S10. | Returning to the same screen preserves the review task under #20 E-2. |
| DEC-28 | UI-EXT-02, UI-EXT-05 | Exit the Exam opens “Leave this attempt?” Explain how to resume and that the clock keeps running. Require a fresh acknowledgment of the running clock to enable Exit the Exam. Cancel, Close or Escape returns to the opener. Confirmation saves the unfinished attempt and opens S0. | Acknowledging the time cost protects against accidental exit. |
| DEC-29 | UI-FLOW-34 | **Deviation.** Give each unfinished attempt a Resume button on S0. Check the saved deadline first. While live, reopen the last question or part with its work and remaining time. After Section I expiry show S6 with the time left until ten minutes after the stored end, or 0:00 with Resume Testing Now. After Section II expiry open S10. | Self-service recovery replaces proctor assistance without granting extra time. |
| DEC-30 | UI-FLOW-35 | **Deviation.** Finalize locally on S10 whether online or offline. Report a successful local save only after it succeeds. On failure warn that work remains in memory and keep retry and export available. Omit submission, pending-submission screens and later submit controls. | The app has no submission service and must report actual storage status. |
| DEC-31 | UI-END-06 | Keep Help on the left of the completion strip and Home on the right. Help opens the in-app view. Home and Return to Homepage both request a save of the finished attempt before opening S0. Preserve any save warning. | Both ways home should retain the same completed work. |

For DEC-24, a jump from above the threshold to a positive value below it triggers
the same warning. During an unscheduled break leave the large countdown alone.
If the threshold passed while the header was absent, show the warning on return
while time remains. Dismissal survives reload. At zero, expiry wins.

For DEC-25, DEC-27 and DEC-28, focus moves inside the dialog on open and returns
to its opener on cancellation. For DEC-26 and DEC-29, calculate the end of the
scheduled break from Section I's deadline or the instant of early confirmation.
Ignore repeated break commands after the first transition.

## Section I and review

| Decision | Requirements | Ruling | Reason |
|---|---|---|---|
| DEC-32 | UI-QCOL-06, UI-QCOL-07 | Scroll the bar, rule, stem and choices together. Centre the column at the smaller of 664 px and available width minus 32 px each side. Reserve room for the outer Undo control. Let long choices wrap and grow from 49 px. | The entire answer remains readable inside a narrow pane. |
| DEC-33 | UI-CHOICE-08, UI-CHOICE-11 | Show A–D as a single-select group with at most one answer. Activating another choice replaces the answer. Repeating the selected choice clears it. Click, Enter, Space and choice shortcuts agree. Immediately write every change to the attempt and queue it for saving, including a blank (UI-QBAR-08). Ignore fifth-choice keys. | The forms have one key per question and the student can deliberately leave a blank. |
| DEC-34 | UI-CHOICE-01, UI-CHOICE-06, UI-CHOICE-07 | A selected choice has a 2 px inside border and filled badge in `#006abd` with a white letter. Keep dimensions and text positions fixed. Use white at rest, `#f5f5f5` on hover and `#eeeeee` while pressed. Preserve border, badge and any strike. Add the DEC-10 ring around the whole focused box. | A heavier edge and filled badge distinguish selection even during hover. |
| DEC-35 | UI-CHOICE-10, UI-ELM-04, UI-ELM-05 | Selecting a struck choice restores and selects it in one action. Striking the selected answer clears it. Striking any other choice or using Undo leaves the answer unchanged. Permit all four strikes. Shortcuts follow the same transitions. | A choice cannot count as both selected and eliminated. |
| DEC-36 | UI-QBAR-07, UI-ELM-06, UI-ELM-07 | Start elimination mode off. Keep the toggle for Section I across navigation, review and resume. Turning it off hides outer controls and keeps strikes. An eliminate shortcut turns the mode on before acting. Save strikes on change by attempt and question. End the mode with Section I. | The toggle is reusable while each question keeps its own exclusions. |
| DEC-37 | UI-QBAR-10, UI-MRK-05 | Immediately record each mark change in the attempt by section and question and queue it for saving. Update the menu and review regardless of answer status. Retain marks through exit and resume. Never transfer a mark to a new section or attempt. | The review list remains reliable after a student leaves a question. |
| DEC-38 | UI-SPLIT-02, UI-SPLIT-03, UI-SPLIT-06 | For a stimulus, including a shared set, show evidence left and question right in equal halves of the space beside the divider. Centre columns up to 664 px in each. Keep the question bar and its rule entirely on the right. | The bar's controls belong to one question in the set. |
| DEC-39 | UI-SPLIT-04 | Use a full-height 2 px `#a9a9a9` rule, centred 6 × 36 px grip, 16 px hit area and column-resize cursor. Drag live from 30% to 70% left share. Expose the range and current value. Focused Left and Right move five percentage points, Home and End reach the limits, Enter or double-click resets to 50%. | Pointer and keyboard users can make room for wide evidence. |
| DEC-40 | UI-SPLIT-05, UI-SPLIT-07 | Scroll the two panes independently within a fixed band. Retain the split through the section. Keep the stimulus and its offsets between questions of a set. A different stimulus and each new question open at the top. | Students can reuse their chosen width and keep reading the same evidence. |
| DEC-41 | UI-SPLIT-08, UI-FRQ-17 | Use bordered tables with labelled headers and interface text. Keep logs and code preformatted in the code face. Scroll wide blocks horizontally inside their own wrapper. Pin row numbers on the left, always visible. Preserve supplied identifiers or add one-based numbers per table or log. Exclude the gutter from selections, copies and highlights. | Row references stay stable across tabs, pane widths and questions. |
| DEC-42 | UI-NAV-07, UI-NAV-08, UI-NAV-09 | Keep blank 29 × 29 px cells white with dashed border and blue number. Answered cells have a solid `#006abd` fill and border and a white number. Place an original 8 × 8 px `#bf2b3f` triangle with 1 px white outline inside the lower-left corner when marked. Retain the current marker above, underline and separate focus ring. Announce the number and all active states. | Answered, current, marked and focused can coexist on one cell. |
| DEC-43 | UI-NAV-11, UI-NAV-12 | Use ten cells per row in order without set grouping. Add 53 px per extra row to the 492 × 296 px two-row popup, reaching 508 px high for 60. Cap height at the band minus 16 px and scroll only the grid. Outside press, Close, Escape, pill or shortcut dismisses to the pill. Consume the outside press. A cell or review action closes and navigates. | All six rows fit the reference viewport and remain reachable at larger zoom. |
| DEC-44 | UI-REVIEW-02, UI-REVIEW-03 | Centre “Check Your Work” in 28 px regular interface type. Under it centre “Use your remaining time to check the questions you marked or left blank. Choose a number to return to that question.” On S9 use “Check for any parts you left blank. Choose a letter to return to that part.” | Two sentences explain what to check and how to return. |
| DEC-45 | UI-REVIEW-04, UI-REVIEW-05 | On S4 centre a white 664 px card with 8 px corners, 24 px padding and soft shadow. Place “Section I Questions” in bold above the full grid, with “No answer” and “Marked” at right. Add “Open now” first in the navigator only. Reuse DEC-42's 29 px cell buttons and states except current. Each opens its question in S3. | The menu and review communicate the same status. |
| DEC-46 | UI-FOOT-03, UI-REVIEW-07 | The Question N of M pill on S3 takes the focus ring. On both reviews keep the name and Back, omit the centre pill and ignore its shortcut. Back opens the last question from S4 or part E from S9. Review Next follows DEC-25. | The review grid already offers every jump destination. |

### Saving answers and marks

For DEC-33 and DEC-37, update the live state and start saving on each
change, even if the student stays on the question. The [storage adapter](../../docs/app/storage.md)
coalesces ordinary writes over **250 ms** from the first pending change.
Further edits update the pending record without restarting the timer.
Flush immediately on blur, navigation, any phase change (including a
section lock), exit or visibility loss. Keep DEC-58's editor flushes.

Under [ADR 0001 §5](../../docs/decisions/0001-exam-app-architecture.md#5-persistence)
and [ADR 0002 §4](../../docs/decisions/0002-tauri-desktop-shell.md#4-storage),
report a save only once storage accepts the write. Disk durability also
depends on the engine's commit delay. A `pagehide` flush is best effort.
On failure retain work in memory, warn the student and offer retry and export.

## Reading and annotation

| Decision | Requirements | Ruling | Reason |
|---|---|---|---|
| DEC-47 | UI-HEAD-09, UI-ANN-01, UI-SPLIT-09 | Keep Annotate near-black and operable. Require nonblank text within one stem, choice, stimulus, source or prompt. Without it, button or shortcut opens nothing and announces “Select some text to annotate.” for four seconds or until the next selection. With it, open a provisional highlight and sheet. While open show the measured grey button without an underline. | The hint explains the selection prerequisite, a practice choice under #20 E-1. |
| DEC-48 | UI-ANN-15, UI-ANN-23, UI-ANN-25 | Colour opens a palette with Yellow `#fae698` (default), Blue `#c2e2f9` and Pink `#f8c9dc`. Choosing one closes the palette and updates the round swatch. Apply the ring on keyboard focus. Use `#fbcb38` for the passage being edited. On Save apply the chosen resting fill and a 1 px lower edge in its colour darkened by 20%. | Named colours distinguish groups of evidence and the active passage stays easy to find. |
| DEC-49 | UI-ANN-26 | Underline starts off. Toggle on to replace the lower edge with one solid 2 px `#1c1c1c` underline. Show a pressed state, `#006abd` fill and white glyph. Toggle off to restore the thin edge and white button with dark glyph. | One reversible style makes the toggle's effect clear. |
| DEC-50 | UI-ANN-16, UI-ANN-19 | Click, Enter or Space on a saved highlight reopens its sheet for editing. Hover and focus alone leave it closed. An overlapping selection edits the first affected highlight. Only when editing, show a red text button Delete to the right of Save and Cancel. Delete removes the highlight and note together and closes the sheet. | Passing over an annotation should never interrupt reading. |
| DEC-51 | UI-ANN-20 | Keep saved highlights, styles and notes with the attempt, restoring them on navigation and resume. Scope each to its content. Share a stimulus's annotations across its set and a source's across its own tab and All Sources. Limit each note to 250 characters and the attempt to 400 annotations per ADR 0001. | The same passage can appear in several views. |
| DEC-52 | UI-ANN-24 | Only Save commits a draft. CLOSE, Cancel, Escape and switching panels discard a new unsaved highlight or restore the last saved text and styling. | Every dismissal has the same predictable effect. |
| DEC-53 | UI-FRQ-15, UI-LNR-01, UI-LNR-03, UI-LNR-04 | Enable both tools on Section I reading text and Section II sources and prompts. Exclude response fields and controls. Line Reader starts off. Toggle by shortcut or DEC-16. Dim the active reading pane with 30% black except for a clear band 66 px tall. Start centred, follow the pointer and move 22 px per Up or Down while the reading region has focus. | Three lines give context for wrapped text without dimming the student's response. |

**Keyboard scope for DEC-47–52.** A new annotation requires a pointer or
platform text selection. The app supplies no keyboard caret for selecting
reading text. With a valid range, Ctrl+H or the DEC-64 fallback opens the
sheet. Without one, give the DEC-47 hint. Keep the palette, underline,
note, Save, Cancel and Close keyboard-operable. Enter or Space on a saved
highlight reopens it for editing or deletion. Escape discards the draft.
Keyboard coverage is **partial** because the app cannot initiate the range
from keys alone.

For DEC-53, keep the mask transparent to clicks. Scroll to follow the band at
a pane edge. Leave arrow keys to fields, tabs, dividers and other controls that
use them. Retain the switch through navigation and section changes within the
attempt. Draw the mask only in S3 and S8, below panels. Switching off removes it.

## Section II

One device question has five parts under [R3](../exam-format.md#assumptions).
See the [layout alternatives](../../docs/decisions/ui-unknowns.md#section-ii-alternatives).

| Decision | Requirements | Ruling | Reason |
|---|---|---|---|
| DEC-54 | UI-FRQ-12, UI-FRQ-16 | Open S8 with All Sources selected on the left and one tab per source (DEC-55). On the right show the common prompt followed by parts A–E in order, each with its own response box, five in all (DEC-56). Start 50/50 with the draggable 30–70% divider and keyboard controls of DEC-39. Each pane scrolls independently. Retain the split and source position across part changes and review. | Students can check evidence while keeping their response in view. |
| DEC-55 | UI-FRQ-13 | Fix a tab strip above the left scroll area. Select All Sources first, stacking all labelled sources in package order in one scroll view. Follow it with one tab per source, labelled by number and title, showing that source alone. Click or use Left, Right, Home or End to select exactly one tab and keep it in view. Preserve both scroll offsets per view across tab changes and review, the row numbers per DEC-41 and the right pane's position and caret. | The initial list exposes every source and direct tabs avoid repeated searches. |
| DEC-56 | UI-FRQ-14 | Follow each lettered prompt with its own editor, five empty boxes labelled “Part A response” through “Part E response”. Students type subpart labels inside the corresponding box. Give each box a caption, toolbar and 132 px minimum writing height. Grow with the text. Tab moves on. Limit each part to 20,000 characters per ADR 0001 and explain any refused input. | Separate labels connect each answer to its prompt and make gaps easy to find. |
| DEC-57 | UI-FRQ-10, UI-FRQ-11, UI-FRQ-20 | Preserve whitespace in the reading face. Turn off spell-check, autocorrection, automatic capitalization and substitutions. Omit word and character counts and the code-style toggle. Keep the twelve functions in UI-FRQ-05 order above each box. | Commands retain their exact characters and the shared toolbar stays familiar. |
| DEC-58 | UI-FRQ-19 | Update each response on every edit, including formatting, undo, redo and paste. Coalesce ordinary writes over 250 ms per ADR 0001. Flush on blur, navigation, exit, visibility loss and before locking. Above the toolbar, show “We keep your work as you type.” to tell students their edits are kept without any extra action. Replace it with a save warning on failure until a write succeeds. | Switching parts immediately after typing must preserve the last edit. |
| DEC-59 | UI-FRQ-21 | Show the name, a “Part A of E” through “Part E of E” menu and Back and Next. Focus in an editor sets the current part. When reading, use the last part heading at or above the pane's top, defaulting to A. Back and Next focus adjacent editors. Omit Back on A. The menu jumps to any letter or review. Next on E opens S9. No early end in S8. | Students can jump straight to a response while reading all five prompts on one page. |
| DEC-60 | UI-FLOW-18, UI-FLOW-31 | Include S9. Enter it without confirmation and keep the clock running. Use the review card with “Section II Parts” and five letter buttons. Count a part as answered only when its response contains a non-whitespace character. Each letter returns to its editor. Review Next follows DEC-25. At zero S8 and S9 both lead to S10. | Checking which parts are empty should never commit a finish. |
| DEC-61 | UI-MRK-04 | Omit Mark for Review, its shortcut and its marker in Section II. Show “No answer” as the only S9 legend entry. In the parts menu also indicate the current part. | A single question-wide mark cannot identify a particular part to revisit. |

For DEC-56 and DEC-59, keep the toolbar one Tab stop with arrow navigation
between functions. On a narrow pane allow its single row to scroll horizontally
to the focused action. Preserve the active part on a deliberate jump until
another part receives focus or the student scrolls the right pane. In the latter
case use the heading rule, with E current at the end of the scroll range.

## Keyboard operation

| Decision | Requirements | Ruling | Reason |
|---|---|---|---|
| DEC-62 | UI-KEY-17 | Open the active editor's special-character picker with Ctrl+Shift+Slash on Windows, Linux and Chromebook or Cmd+Shift+Slash on Mac. Insert at the saved caret. Escape closes without insertion and returns focus to the editor. | The same character key works with the platform's editing modifier. |
| DEC-63 | UI-KEY-21 | Use native Cut, Copy and Paste with Ctrl+X, Ctrl+C and Ctrl+V, or Cmd+X, Cmd+C and Cmd+V on Mac. Run each once. Keep only supported paragraphs and formatting on paste. If the toolbar cannot read the clipboard, insert nothing and show the keyboard chord. | Students retain familiar editing keys even when clipboard access is restricted. |
| DEC-64 | UI-KEY-19 | **Deviation.** Keep the [platform bindings](flow-tools-section-2.md#8-keyboard-shortcuts) including Ctrl+H for Annotate on both platforms. Linux follows Windows. Show each available action, its primary binding and the fallback below in More → Shortcuts. | Browsers, desktops and keyboard layouts can intercept primary chords before they reach the app. |

### Fallbacks for DEC-64

On either platform press **Control + comma**, release, then press one unmodified
key from the table. Match physical key codes and exact modifiers. The prefix
arms one action and preserves the selection, caret and focus. Escape, focus loss
or a change of screen cancels. Consume an unrecognized second key without
changing an answer. Handle only commands available in the active scope.
Ignore composition and AltGraph. Keep a visible control for each action.

| Second key | Action in the same order |
|---|---|
| `B`, `X` | Back, Next |
| `]`, `[` | Focus next region, previous region |
| `G`, `D`, `T` | Question or part menu, Directions, timer or alert dismissal |
| `V`, `H`, `O` | Mark for Review, Annotate, Option Eliminator |
| `1`, `2`, `3`, `4` | Select or clear A, B, C, D |
| `6`, `7`, `8`, `9` | Eliminate or restore A, B, C, D |
| `L`, `/`, `F` | Line Reader, Shortcuts, Help |
| `R`, `I`, `U` | Bold, italic, underline |
| `P`, `S` | Superscript, subscript |
| `Z`, `Y` | Undo, redo |
| `J`, `K` | Symbols, focus toolbar |
| `A`, `C`, `W` | Cut, copy, paste via editor controls |

Leave zoom with the host (DEC-02). Use Ctrl on Windows, Linux and Chromebook
or Cmd on Mac with Plus, Minus or 0. The alternative for Plus is the same
modifier with Equals. Where a shifted plus or minus also invokes zoom, use the
P or S sequence for editor formatting. Native editing wins in typing fields. Dispatch
editor sequences only to the active editor. Never act behind a modal. Omit
Pause, Calculator, Reference and fifth-choice bindings.

## Values for the test harness

These entries supply missing targets only. Measure the header above its rule and the
divider across its hit area. Test the choice border when selected, the choice
fill on hover and the cell fill when answered. Test the six-row popup at the
shell viewport and the line reader at its clear band. Colours
use the computed RGB strings compared by [expectStyle](../../app/e2e/harness.ts).
See the [reader](../../app/e2e/support/requirements.ts) for the fence format.

~~~yaml requirements
- {decision: DEC-01, id: UI-FRAME-06, property: height, value: 84, tolerance: 2, unit: px}
- {decision: DEC-24, id: UI-TIMER-18, property: max-width, value: 320, tolerance: 0, unit: px}
- {decision: DEC-34, id: UI-CHOICE-06, property: border-top-width, value: 2, tolerance: 0, unit: px}
- {decision: DEC-34, id: UI-CHOICE-07, property: background-color, value: "rgb(245, 245, 245)"}
- {decision: DEC-39, id: UI-SPLIT-04, property: width, value: 16, tolerance: 0, unit: px}
- {decision: DEC-42, id: UI-NAV-08, property: width, value: 8, tolerance: 0, unit: px}
- {decision: DEC-42, id: UI-NAV-09, property: background-color, value: "rgb(0, 106, 189)"}
- {decision: DEC-43, id: UI-NAV-12, property: height, value: 508, tolerance: 2, unit: px}
- {decision: DEC-44, id: UI-REVIEW-02, property: font-size, value: 28, tolerance: 0, unit: px}
- {decision: DEC-53, id: UI-LNR-03, property: height, value: 66, tolerance: 1, unit: px}
~~~
