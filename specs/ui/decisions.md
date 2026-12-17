# Practice exam UI decisions

Astra proposal for #21, based on the [certification record for #20](../../docs/clean-room/wall-log.md#ui-verification-for-20).
Use the [shell](shell-and-section-1.md#unknowns) and [flow](flow-tools-section-2.md#11-unknowns) specifications with their certified YAML files.
Each row owns the listed requirements, including their open control states.
Repeated entries in the source lists have one owner here. A **deviation** changes a known behaviour or appearance for practice.
Other choices settle gaps for this app and leave the reference behaviour unverified.
[Design notes and checks](../../docs/decisions/ui-unknowns.md) explain the alternatives.

## Frame and controls

All dimensions below are CSS pixels at 100% zoom. The shell reference viewport is 1909 × 951 at scale 1.

| Decision | Requirements | Ruling | Reason |
|---|---|---|---|
| DEC-01 | UI-FRAME-06, UI-FRAME-04, UI-FRAME-05, UI-FRAME-07 | **Deviation.** Omit the system title strip and battery readout, including on the break screen. Use 84 px of header content and a 2 px separator. The content band starts at y = 86 and ends at y = 876, above the 75 px footer. Treat scale 1 as a test assumption. | The host owns device status and window chrome. The 20 px allowance preserves the measured distances inside the header. |
| DEC-02 | UI-HEAD-05, UI-FOOT-07 | **Deviation.** Align the timer, visibility pill, single question column and question pill on the viewport centre line, x = 954.5 at reference width. | The unexplained 6 px capture offset would leave these controls off centre. |
| DEC-03 | UI-SEP-01, UI-SEP-02 | **Fixed R2.** Draw an original 2 px multicolour dashed rule across each container below the header, above the footer and below the question bar. Reserve `separator.colours = TBD (B0.4)` for an ordered list of at least three hues and `separator.rhythm = TBD (B0.4)` for repeating dash and gap lengths in px. | The three boundaries serve navigation. B0.4 supplies original decoration. |
| DEC-04 | UI-TYPE-01 | Use Roboto 400, 500 and 700 for interface text. | These weights distinguish labels, titles and active controls at the specified cap heights. |
| DEC-05 | UI-TYPE-02 | Use Noto Serif 400 and 700 for reading text, including directions, prompts and prose choices. | Matching the reading face across prompt and answer reduces changes in letter shape while scanning. |
| DEC-06 | UI-TYPE-03 | Use Noto Sans Mono for code, commands, binary strings and logs. Keep the grey chip for inline code. | Equal character widths preserve column alignment. |
| DEC-07 | UI-FRAME-09, UI-ZM-02 | Scale the entire interface, including both fixed bands, panels and dialogs. Start at 100%, step by 10 percentage points, clamp at 50% and 200%, and reset to 100%. Pinch changes the same level. | A student enlarging the question also needs legible controls. |
| DEC-08 | UI-ZM-03 | Keep zoom through navigation, review, breaks, section changes and resumption of this attempt. Start a new attempt at 100%. | Reapplying a reading preference would use test time. |
| DEC-09 | UI-UNK-01, UI-UNK-02 | Use “Section I” and “Section II” as the full header titles and “Exit the Exam” as the menu label. Keep the same labels throughout practice. | Stable short labels fit the measured header and menu. |
| DEC-10 | UI-FOCUS-01, UI-FOCUS-04 | On keyboard focus show the 3 px `#9095d1` outline with 3 px corner radius around the focused control or region. Apply it to every focus state below, including focus moved by a keyboard shortcut. Pointer activation alone adds no ring. | Keyboard users can locate focus independently of selection. |
| DEC-11 | UI-FOCUS-05, UI-HEAD-04, UI-QBAR-04, UI-NAV-10, UI-DIR-04 | Hovering an enabled text, outline or icon control gives a `#eeeeee` fill and underlines any label. Pressed fill is `#dddddd`. For solid buttons and status cells retain the base, overlay black at 8% on hover and 16% while pressed, and underline button labels. Apply DEC-10 to Directions, Mark for Review, Go to Review Page and Close. Choice rows use DEC-34. | The feedback preserves the colour of a selected or marked control. |
| DEC-12 | UI-QBAR-06, UI-CHOICE-09, UI-NAV-04 | Give the eliminator toggle, each eliminate or Undo control, and navigator Close their own keyboard stop and DEC-10 ring. Enter or Space operates only the focused control. | Keyboard users can strike a choice without answering it. |
| DEC-13 | UI-FOOT-04, UI-FOOT-06, UI-DLG-10 | Show Back as a matching blue pill 12 px left of Next when a previous destination exists. Omit it on the first item. Allow Next even on a blank answer. Footer and dialog buttons use DEC-10 and DEC-11. Disabled buttons have `#eeeeee` fill, `#666666` text, no hover, focus or activation. | Free navigation allows skipping, while a disabled confirmation cannot commit a change. |
| DEC-14 | UI-HEAD-11 | Open one tool surface at a time. Activating its opener again closes it. Opening another closes the old surface first, applying DEC-52 to unsaved annotation edits. The line reader and timer warning are independent. | Overlapping panels would hide controls and compete for focus. |
| DEC-15 | UI-HEAD-08, UI-HEAD-13, UI-MORE-09, UI-MORE-10, UI-FRQ-18 | Omit Reference and Calculator in both sections, including panels, shortcuts, focus stops and reference movement controls. Keep Annotate and More at their specified right offsets. | The [exam format](../exam-format.md#assumptions) supplies neither tool. |
| DEC-16 | UI-MORE-08 | **Deviation.** Keep Assistive Technology as the third of five More rows. Open a help topic explaining keyboard navigation, zoom and Line Reader and stating that accommodation settings are unavailable. | A useful explanation preserves the menu order without offering unsupported settings. |
| DEC-17 | UI-MORE-11 | Close Help, its topics and Shortcuts with title-row Close or Escape. The list shortcut also toggles Shortcuts. Restore the underlying screen, selection and scroll position. Return focus to More after a menu launch or to the invoking control otherwise. Deadlines stay fixed. | Consulting instructions should preserve the student's place. |

### Measurement overrides

These are application targets at the shell viewport. The first coordinate measures the separator's top edge. The two x coordinates measure centre lines, in the same convention as the respective requirements. The height is 951 − 86 − 75. All other measurements keep their certified scope and tolerances.

~~~yaml requirements
- {decision: DEC-01, id: UI-FRAME-04, property: y, value: 84, tolerance: 2}
- {decision: DEC-01, id: UI-FRAME-05, property: height, value: 790, tolerance: 3}
- {decision: DEC-02, id: UI-HEAD-05, property: x, value: 954.5, tolerance: 2}
- {decision: DEC-02, id: UI-FOOT-07, property: x, value: 954.5, tolerance: 2}
~~~

## Starting, timing and leaving a section

State numbers follow the [flow table](flow-tools-section-2.md#32-our-state-list).

| Decision | Requirements | Ruling | Reason |
|---|---|---|---|
| DEC-18 | UI-FLOW-36, UI-DEV-03 | **Fixed R11 · deviation.** Home (S0) lists the available exams, one Choose button per exam, with unfinished attempts in a separate list. Setup (S1) shows the chosen exam, its two durations and practice status above Begin. Back returns to S0. Omit sign-in, check-in, room codes and start codes. | Independent practice needs an exam choice and a clear start without a proctor. |
| DEC-19 | UI-FLOW-37 | All attempts here use practice mode with the package's standard durations. S1 identifies the mode without a switch. Other practice options and results belong to B3.1. | The single mode makes the early-end rule predictable. |
| DEC-20 | UI-DIR-06, UI-FLOW-30 | Begin opens an untimed full-screen Section I introduction (S2) with our directions and Start Section I. Start opens question 1 (S3) and starts its clock. Put a short original directions lead above part A in S8. Keep Directions available in both sections, including review. Never enter S7. | Students can read instructions before answering while R17 keeps Section II immediately usable. |
| DEC-21 | UI-DIR-07 | Opening Directions focuses the scrolling text. Keep the header operable and block the dimmed content and footer. Close, Directions, its shortcut, Escape or a scrim press dismisses the panel and restores focus to Directions. A different header panel replaces it. The timer toggle leaves it open. | Students can check the clock without losing their place in the directions. |
| DEC-22 | UI-TIMER-02, UI-TIMER-19 | Show total minutes without leading zeroes and two seconds digits. Round positive remaining time up to the next second. Show 80:00, 60:00, 59:59 and 0:00 in that format. Section II starts at 50:00 on current forms. | One format avoids a change in digit meaning at an hour. |
| DEC-23 | UI-HEAD-06, UI-TIMER-08, UI-TIMER-11, UI-TIMER-12, UI-TIMER-13 | Start each section visible. Above 5:00, Hide replaces digits with our timer icon in the same space and changes to Show. Show restores the live digits. Apply DEC-10 to the pill. Neither action changes the deadline. At or below 5:00 apply DEC-24. | A student can remove the distraction without gaining time. |
| DEC-24 | UI-TIMER-07, UI-TIMER-18 | In either section at 5:00 or less, force `#c0213e` digits visible and leave Hide disabled. Once per section show a nonmodal white, 8 px radius notice with a 1 px red border directly under the timer. Say “Five minutes or less remain in this section. Check for unanswered items.” Keep typing focus. Close or the timer shortcut dismisses only the notice. Later toggles do nothing. If the header was absent, show the notice on return while time remains. | Students see the warning without interrupting a response or hiding the remaining time. |
| DEC-25 | UI-REVIEW-06, UI-FLOW-32, UI-FLOW-15, UI-DLG-09, UI-DEV-02 | **Fixed R10 · deviation.** For standard timing without practice, omit review Next. In practice show enabled Next only on S4 and S9 for early end. It opens S5 with a warning that unused time is lost and the section cannot be reopened. Require a fresh unchecked acknowledgment before enabling End Section. Return to section, Close or Escape cancels. Confirm locks answers and enters S6 from S4 or S10 from S9. Expiry supersedes any dialog. | Standard timing requires waiting. The acknowledgment protects a practice student from an irreversible early end. |
| DEC-26 | UI-BRK-05, UI-BRK-07, UI-BRK-08, UI-BRK-09, UI-FLOW-17, UI-FLOW-33, UI-DEV-01 | **Fixed R17 · deviation under constraint 8.** From 10:00 show Skip Break as a yellow `#ffd832` pill with bold dark text beneath the break guidance. At zero hold 0:00 and replace it in place with Resume Testing Now. Either starts S8 and its clock on one activation, without a confirmation or intervening screen. Waiting at zero never starts Section II. | The student may skip the standard mandatory break and still controls the start after a full break. |
| DEC-27 | UI-UBK-11, UI-UBK-08 | Offer Unscheduled Break in S3, S4, S8 and S9 using the same confirmation and full-screen break. Cancel or Resume Testing restores the originating screen, including review, with its part, tab and scroll positions. The section clock continues. Expiry goes directly to S6 or S10. | Preserving the review screen follows #20 E-2 and prevents a disorienting jump. |
| DEC-28 | UI-EXT-02, UI-EXT-05 | Exit the Exam opens a dialog titled “Leave this attempt?” with “You can resume from Home. Your section clock will keep running.” Require “I understand that time will keep counting down.” before enabling Exit the Exam. Cancel, Close and Escape return to the opener. Confirmation keeps the unfinished attempt and returns to S0. | The running clock makes an accidental exit costly. |
| DEC-29 | UI-FLOW-34, UI-EXT-04 | **Deviation.** Give each unfinished attempt a Resume button on S0. At activation check the stored deadline. While live, return to the last question or part with saved work and remaining time. Expired Section I opens S6 with the greater of zero and the time left until 10 minutes after the recorded section end. Expired Section II opens S10. Never restart a clock. | Self-service recovery replaces proctor assistance without granting extra time. |
| DEC-30 | UI-FLOW-35 | **Deviation.** Finalize locally at the end of Section II, online or offline. Open S10 and show “Your answers are saved on this device.” after a successful save. Omit submission, pending-submission screens and later submit controls. | Practice has no submission service. |
| DEC-31 | UI-END-06 | Retain the top strip with Help on the left and Home on the right. Help opens the in-app view. Home and Return to Homepage both save the completed attempt before opening S0. | Both return paths must preserve the same finished work. |

## Section I and review

| Decision | Requirements | Ruling | Reason |
|---|---|---|---|
| DEC-32 | UI-QCOL-06, UI-QCOL-07 | Scroll the bar, separator, stem and choices together. Centre the column at the smaller of 664 px and the available width minus 32 px on each side. Reserve enough additional space for the outer Undo control when shown. Wrap long answers, growing the 49 px row vertically as needed. | The entire answer stays readable without horizontal page scrolling. |
| DEC-33 | UI-CHOICE-08, UI-CHOICE-11 | Present A–D as four single-select choices. Activate a different choice to replace the answer or the selected one to clear it. Apply the same rule by pointer, Enter, Space or choice shortcut. Save the result immediately, including a blank. | The [form design](../exam-format.md#assumptions) uses one key per question and a student can deliberately leave a question unanswered. |
| DEC-34 | UI-CHOICE-01, UI-CHOICE-06, UI-CHOICE-07 | Selected rows have a 2 px inside border and solid badge in `#006abd` with a white letter. Keep the box size and text aligned. Fill the row white at rest, `#f5f5f5` on hover and `#e5e5e5` while pressed. Preserve the badge, border or elimination strike through pointer states. Add the separate DEC-10 ring for keyboard focus. | A thick edge and filled badge keep the answer visible while a student explores other choices. |
| DEC-35 | UI-CHOICE-10, UI-ELM-04, UI-ELM-05 | Activating a struck answer restores and selects it in one action. Striking the selected answer clears it. Eliminating a different choice or using Undo leaves the answer unchanged. Apply the same transitions to shortcuts. | A choice cannot count as both selected and eliminated. |
| DEC-36 | UI-QBAR-07, UI-ELM-06, UI-ELM-07 | Start with elimination mode off. Keep its toggle across Section I questions and review. Switching it off hides the outer controls but keeps strikes. Save strikes immediately by attempt and question through navigation and exit. Restore them on resume. End the mode with Section I. | Repeated use takes one toggle, while each question keeps its own exclusions. |
| DEC-37 | UI-QBAR-10, UI-MRK-05 | Save each mark change immediately by attempt, section and question. Update the menu and review together. Keep marks through navigation and resume. Start the next section unmarked. | Students can trust their review list after leaving a question. |
| DEC-38 | UI-SPLIT-02, UI-SPLIT-03, UI-SPLIT-06 | For shared stimuli, show the stimulus left and the question right in equal halves of the space beside the divider. Centre a column up to 664 px in each. Keep the question bar and its separator entirely on the right. | The bar's mark and eliminator belong to one question in the set. |
| DEC-39 | UI-SPLIT-04 | Use a draggable vertical divider with a 2 px `#a9a9a9` rule, centred 6 × 36 px grip, 16 px hit area and column-resize cursor. Clamp the left pane to 30–70% of usable width. Focused Left and Right arrows move it by 5 percentage points. Home and End go to the limits. | Pointer and keyboard users can give wide evidence more room. |
| DEC-40 | UI-SPLIT-05, UI-SPLIT-07 | Scroll the two panes independently. Within a set retain the stimulus, its scroll offsets and the split when changing questions. Start each new question at the top on the right. A new set opens at the top with an equal split. | The evidence stays in view across related questions. |
| DEC-41 | UI-SPLIT-08, UI-FRQ-17 | In both sections use bordered tables with labelled headers and interface text. Keep logs and code preformatted in the code face. Pin identifiers at the left during horizontal scrolling inside the exhibit. Preserve supplied row numbers or add one-based numbers to tables and logs, restarting per source. | Stable row references let a student cite evidence while reading wide records. |
| DEC-42 | UI-NAV-08, UI-NAV-09, UI-NAV-07 | Keep blank cells white with dashed border and blue number. Fill answered cells solid `#006abd` with a white number and no dashed edge. Draw a marked cell's own 8 × 8 px `#bf2b3f` triangle inside its lower-left corner with a 1 px white keyline. Underline the current number in its text colour and retain the marker above. Add DEC-10 on focus. | Answered, current, marked and focused can all be read on one cell. |
| DEC-43 | UI-NAV-11, UI-NAV-12 | Use ten cells per row in number order without set grouping. Grow the 492 × 296 px two-row popup by 53 px per extra row, to 508 px high for 60. Cap at the available content height and scroll the grid inside. Outside press, Close, Escape or the pill closes it without a jump. A cell closes it and opens its question. | Six rows fit the reference viewport and remain reachable at larger zoom. |
| DEC-44 | UI-REVIEW-02, UI-REVIEW-03 | Centre “Check Your Work” in 28 px regular interface type. Below it centre “Use your remaining time to revisit questions you marked or left blank. Choose a number to return to that question.” Use “parts you left blank” and “a letter to return to that part” on S9. | Two sentences explain what to check and how to get back. |
| DEC-45 | UI-REVIEW-04, UI-REVIEW-05 | On S4 place “Section I Questions” in bold above the full grid in a white card with 8 px corners and soft shadow. At heading right show “No answer” and “Marked” with original symbols. Add “Open now” first in the navigator only. Reuse DEC-42's 29 px cell buttons and states without a current marker on review. Each cell opens its question in S3. | Review and the menu communicate the same answer and mark status. |
| DEC-46 | UI-FOOT-03, UI-REVIEW-07 | On S3 the Question N of M pill uses DEC-10 on focus. Hide the centre pill on both review pages. Back opens question 60 on S4 or part E on S9. Review Next follows DEC-25. | The full review grid already provides every jump destination. |

## Reading and annotation

| Decision | Requirements | Ruling | Reason |
|---|---|---|---|
| DEC-47 | UI-HEAD-12, UI-HEAD-09, UI-ANN-01, UI-SPLIT-09 | Label the button Annotate. Our rule under #20 E-1 keeps its idle near-black appearance but makes it inactive without a nonempty selection in a stimulus, question, source or prompt. The shortcut follows the same prerequisite. A valid selection opens a provisional highlight and sheet on activation. While open the button is grey without an underline. | Requiring a target prevents empty notes and accidental changes to student responses. |
| DEC-48 | UI-ANN-15, UI-ANN-23, UI-ANN-25 | Colour opens four labelled swatches, Yellow `#fae698` (default), Green `#bce8c2`, Blue `#bddfff` and Pink `#f6c7da`. The round control shows the draft colour and takes the DEC-10 ring. The active passage uses `#fbcb38` while editing. Save applies the chosen swatch as its resting fill. | Distinct named colours let students classify evidence and match a saved highlight to its swatch. |
| DEC-49 | UI-ANN-26 | Underline toggles a single 1 px solid dark line below the selected passage, initially off. When on, fill the square button `#006abd`, use a white glyph and expose the pressed state. Off restores the white button and dark glyph. | One reversible style makes the toggle's effect apparent. |
| DEC-50 | UI-ANN-16, UI-ANN-19 | Click, Enter or Space on a saved highlight reopens it for editing. Hover or focus alone leaves it closed. In edit mode only, put the underlined red text button Delete after Save and Cancel. It removes the highlight and its note together and closes the sheet. | Reading across a highlight should never open a sheet or expose a delete action unintentionally. |
| DEC-51 | UI-ANN-20 | Save highlights, styles and notes with the attempt. Scope them to the question and passage. A shared stimulus keeps its annotations across that set. Section II source tabs and All sources show the same annotations. Restore saved entries on return and resume. | The same evidence can appear in more than one view. |
| DEC-52 | UI-ANN-24 | Only Save commits edits. CLOSE, Cancel, Escape and switching tools discard an unsaved new highlight or restore the last saved text and styling. | Dismissing an edit has one predictable result. |
| DEC-53 | UI-FRQ-15, UI-LNR-01, UI-LNR-03, UI-LNR-04 | Enable Annotate and Line Reader on Section II sources and prompts, excluding response boxes. The reader starts off. When on, dim the active reading pane with 40% black except for a clear band one rendered line high. Follow the pointer over text. Up and Down move one line and scroll it into view while the reading pane has focus. Leave editing keys alone. Toggle off to remove the mask. | A student can track dense rows without dimming a response or moving its caret. |

## Section II

This section contains one question with five lettered parts. [The design record](../../docs/decisions/ui-unknowns.md#section-ii-alternatives) compares the proposed layouts.

| Decision | Requirements | Ruling | Reason |
|---|---|---|---|
| DEC-54 | UI-FRQ-12, UI-FRQ-16 | In S8 show the device sources on the left and the common prompt, then parts A–E with their editors, on the right. Start 50/50. Reuse DEC-39's draggable divider, keyboard steps and 30–70% range. Each pane scrolls independently. Keep the ratio and the left pane's position across part changes and review. | A student can check evidence while keeping the answer in view. |
| DEC-55 | UI-FRQ-13 | Keep a tab strip above the left scroll area. Show one named tab per source in exam order, then All sources. Initially select the first source. Click or use Left and Right to select and display a tab. All sources stacks the same labelled sources in order in one scrolling view. Remember each tab's scroll positions independently, preserve DEC-41 row numbers and leave the right pane and response selection unchanged. | Tabs give direct access to a specific exhibit. The combined view also permits cross-checking adjacent sources. |
| DEC-56 | UI-FRQ-14 | Put exactly five empty response boxes on the right. Each lettered prompt is followed immediately by its own editor labelled “Part A response” through “Part E response”, with the specified caption and twelve controls above the box. Students type subpart labels in that box. Add no shared or scratch editor. | Each response is visibly attached to its prompt, so an empty part is easy to identify. |
| DEC-57 | UI-FRQ-10, UI-FRQ-11, UI-FRQ-20 | Use a proportional reading face, preserve whitespace and disable spell-check, autocorrection and automatic substitutions. Omit word and character counts and the code-style toggle. | Commands retain their exact characters and the toolbar keeps its twelve functions. |
| DEC-58 | UI-FRQ-19 | Save each part independently on every content or formatting change, including undo, redo and paste. Finish pending writes on navigation or expiry. Show “Your response saves automatically.” above each toolbar with no extra success indicator. | Students can switch parts immediately after typing. |
| DEC-59 | UI-FRQ-21 | In S8 show the name on the left, “Part A of E” through “Part E of E” in the centre and Back and Next on the right. Focus in an editor makes that part current. Otherwise scrolling to a new prompt makes it current. Back and Next visit adjacent parts and focus the destination editor, with no Back on A. The centre menu jumps to any letter or review. Next on E opens S9. No early-end control appears in S8. | Students can navigate one long question without losing the visible part or accidentally finishing. |
| DEC-60 | UI-FLOW-18, UI-FLOW-31 | Include S9. Entering it leaves the clock running and needs no confirmation. Reuse the review layout with “Section II Parts” and five letter buttons. A part counts as answered when its text contains a non-whitespace character. Each letter returns to its editor. Only review Next opens S5. At zero, S8 and S9 both lead to S10. | An empty response can be spotted before making the irreversible decision to finish. |
| DEC-61 | UI-MRK-04 | Omit marking in Section II, including the shortcut, marker and legend entry. Show only “No answer” on the S9 card. | A single mark for the whole question would give no indication of which part needs work. |

## Keyboard operation

| Decision | Requirements | Ruling | Reason |
|---|---|---|---|
| DEC-62 | UI-KEY-17 | Open the active editor's symbol picker with Ctrl+Shift+Slash on Windows and Chromebook or Cmd+Shift+Slash on Mac. Choosing a glyph inserts it at the saved caret. Escape closes without insertion and returns focus to that editor. | Both platforms use the same character key. |
| DEC-63 | UI-KEY-21 | Use native Cut, Copy and Paste on the focused editor with Ctrl+X, Ctrl+C and Ctrl+V on Windows and Chromebook, or Cmd+X, Cmd+C and Cmd+V on Mac. Leave native text editing in control when a global shortcut conflicts. | Familiar clipboard actions should operate on the selected response text. |
| DEC-64 | UI-KEY-19, UI-KEY-07 | Keep the [platform shortcuts](flow-tools-section-2.md#8-keyboard-shortcuts), including Ctrl+H for Annotate on both platforms. **Deviation for browsers.** Also support the sequences below, and show each beside its primary binding in More → Shortcuts. | The browser or operating system can intercept a primary chord before it reaches the exam. |

### Fallback keys for DEC-64

On either platform press **Control + comma**, release, then press one unmodified key below. Letters are case-insensitive.
The prefix arms one command and preserves focus, the selection and the active editor. Escape cancels.
An unknown or unavailable key cancels without changing an answer. Consume only the prefix and the key while armed.
Use the same availability rules as the controls. Never apply commands behind a modal.
Omit Pause, Reference, Calculator and a fifth choice from both the active bindings and the shortcut list.

| Then press | Action in the same order |
|---|---|
| `B`, `X` | Back, Next |
| `]`, `[` | Focus next region, previous region |
| `G`, `D`, `T` | Question or part menu, Directions, timer or alert dismissal |
| `V`, `H`, `O` | Mark for Review, Annotate, Option Eliminator |
| `1`, `2`, `3`, `4` | Select or clear A, B, C, D |
| `6`, `7`, `8`, `9` | Eliminate or restore A, B, C, D |
| `L`, `=`, `-`, `0` | Line Reader, zoom in, zoom out, reset zoom |
| `/`, `F` | Shortcuts, Help |
| `R`, `I`, `U` | Bold, italic, underline |
| `P`, `S` | Superscript, subscript |
| `Z`, `Y` | Undo, redo |
| `J`, `K` | Symbols, focus toolbar |
| `A`, `C`, `W` | Cut, copy, paste via the corresponding editor controls |
