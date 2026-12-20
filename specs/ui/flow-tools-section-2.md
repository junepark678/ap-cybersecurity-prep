# Exam flow, tools and Section II: functional spec

Status: draft for the wall gate (A1.8). Written by a dirty-room sanitizer (issue A1.6).
Companion data: `requirements-flow.yaml`, validated by `requirements-shell.schema.json`, the schema it shares with the A1.5 shell and Section I files. Those files are not repeated here.

The reference app is the exam software that this practice app imitates in method of operation. Everything below is a fact, a measurement, the label of a control the student operates, or a description in our own words. Nothing is copied. Where the reference shows a longer message (directions, rule lists, guidance lines, dialog bodies, captions) this spec gives its purpose and length and says "write our own". Icons, illustrations and decoration are described only by function, size, placement, colour and state; we draw our own and never copy what the reference draws.

## 1. How to read this file

Every requirement has an id of the form `UI-<AREA>-nn`, a `kind`, a `basis` and, except for unknowns, a `source`.

| Basis | Meaning |
|---|---|
| measured | Read off an official capture by pixel measurement. Carries a value, unit, tolerance and a capture. |
| documented | Stated in an official publication, or fixed by a project ruling in this repository (its source is then the ruling). |
| unverified | Seen only in third-party work, remembered, inferred, or seen in a capture that does not settle it. Carries candidate options. |
| unknown | Nobody has published it. Candidate options are listed for the decision issue A1.9 (#21). |

Own requirements (our app, not the reference) cite a ruling as their source and carry a note starting "Own requirement". Open choices carry a note "Decision in A1.9".

Areas: FLOW flow, TIMER timer, BRK scheduled break, END completion, DLG confirmation dialog, ANN annotate, ELM option eliminator, MRK mark for review, LNR line reader, ZM zoom, MORE More menu, UBK unscheduled break, EXT exit, KEY shortcuts, FRQ Section II, DEV deviations, UNK other unknowns. The shell spec owns `UI-TIMER-01` to `UI-TIMER-09`; this file's timer ids continue from `UI-TIMER-10`.

## 2. Reference captures and viewport

The reference viewport is stated once: 1920 by 1080 CSS px at device scale 1. The official captures are between 1902 and 1920 px wide and are read at one CSS px per capture px. The real capture scale is not documented, so every measured length carries a tolerance of at least 2 px. Small reproductions (the break screen, move-on dialog, timer crop, completion screen, practice-guide capture) are used only for colours, proportions and structure, never for pixel lengths.

| Id | What it shows | Size |
|---|---|---|
| CAP-ANN | Annotation sheet open under a single-column question | 1920 x 1080 |
| CAP-NAVIGATOR | Question navigator open; a resting highlight in the text | 1913 x 951 |
| CAP-MORE | More menu open, one row hovered | 1902 x 945 |
| CAP-REFERENCE | Reference panel open beside a single-column question | 1908 x 953 |
| CAP-UBM | Unscheduled-break confirmation over a dimmed question | 1903 x 948 |
| CAP-UBS | Unscheduled-break screen | 1904 x 947 |
| CAP-BRK | Scheduled break screen (small) | 477 x 358 |
| CAP-MOV | Move-on confirmation over the review page (small) | 582 x 436 |
| CAP-TMR | Timer with pause and hide pills (small crop) | 376 x 159 |
| CAP-RED | Practice-guide capture: red timer, marked question, eliminator mode | 691 x 268 |
| CAP-END | Completion screen (small) | 426 x 320 |
| CAP-EDITOR | Typed-response editor, as shown in another subject's published response guide | structure only |

Published documents are cited as DOC-TIMING, DOC-PROCTOR, DOC-TOOLS, DOC-SHORTCUTS, DOC-EXAM and DOC-EDITOR; their descriptions are in the `sources` map of the data file.

## 3. Flow

### 3.1 What the reference does at standard timing

These are stated as fact so that our deviations in section 10 are explicit.

1. The exam is fully digital. Section I is 80 minutes, Section II is 50 minutes, one 10-minute scheduled break lies between them (UI-FLOW-01, UI-FLOW-02, UI-FLOW-06).
2. Movement inside a section is free until its clock ends. Movement between sections is one way (UI-FLOW-03).
3. A standard-timing student cannot end a section early; the clock must reach zero. Students approved for extended time get a forward control on the review page once standard time has run out, and it opens a confirmation dialog whose confirm button stays disabled until an acknowledgment box is checked (UI-FLOW-04, UI-DLG-07).
4. When Section I time runs out the app ends the section immediately and shows the break screen, from any screen (UI-FLOW-05).
5. The student can neither start nor end the break early. When the countdown reaches zero a resume control appears; Section II does not begin on its own (UI-FLOW-06, UI-FLOW-07, UI-BRK-05).
6. There is no pause for standard timing; a pause pill exists only for approved accommodations (UI-FLOW-09, UI-TIMER-14).
7. When Section II time runs out the exam ends, answers are submitted if the device is online, and the completion screen appears. Offline, answers stay on the device and the home screen later offers a submit control (UI-FLOW-08).
8. Check-in, one paragraph of facts only (UI-FLOW-10): the student signs in, opens the exam's card, enters a five-letter room code, confirms any accommodations, types a pledge, follows desk-clearing steps, passes a device-lock notice, and finally enters a six-digit start code that begins the individual clock. Our app builds none of it (UI-DEV-03).

### 3.1a What the reference is not confirmed to do (unverified)

These are separate from the facts above. Each has candidate options in the data file.

- A directions or start screen before the first question of a section (UI-FLOW-30).
- A Section II review page like Section I's (UI-FLOW-31).
- What a standard-timing student sees in place of the forward control on the review page, absent or disabled (UI-FLOW-32).
- That the Section II clock starts when the resume control is activated (UI-FLOW-33).

### 3.2 Our state list

States are numbered; each row gives the event that causes each transition. "Practice only" rows are our additions under ruling R10.

| State | Screen | Entered by | Transitions (event → next state) |
|---|---|---|---|
| S0 | Our home screen (UI-FLOW-11, UI-FLOW-36) | App start; return from S10; Exit confirmed | Choose a practice exam → S1; re-entering an unfinished attempt is open (UI-FLOW-34) |
| S1 | Our setup screen (UI-FLOW-12) | From S0 | Begin → S2 if a Section I intro is used, else S3 |
| S2 | Section I intro, optional and unverified (UI-FLOW-30) | From S1 | Start control → S3 |
| S3 | Section I question view (UI-FLOW-13) | From S1, S2, S4 | Next or Back or question-menu jump → S3 (another question); Next on last question → S4; Section I clock 0:00 → S6 |
| S4 | Section I review page (UI-FLOW-14) | Next on last question; "Go to Review Page" in the question menu | Back → S3 (last question); numbered cell → S3 at that question; Next (practice only) → S5; clock 0:00 → S6 |
| S5 | Early-end confirmation, over S4, S9 or S8 (UI-FLOW-15, UI-DLG-09) | Practice only. Next on S4; the early-end control on S9 when a Section II review page exists; the early-end control on S8 when it does not | Return control, close, Escape → back to the screen beneath; Confirm (after box checked) → S6 from S4, S10 from S8 or S9 |
| S6 | Scheduled break (UI-FLOW-16, UI-BRK-01 to UI-BRK-09) | Section I ended by clock or by S5 | Skip control → S8 at once; resume control after 0:00 → S8 at once |
| S7 | Retired. Once an optional Section II intro; no longer used (UI-FLOW-17) | Never | None; nothing lies between S6 and S8 |
| S8 | Section II working view (UI-FLOW-17, section 9) | From S6 | Forward from the last part → S9 if it exists, an ordinary move that does not end the section (UI-FLOW-18); Section II clock 0:00 → S10; practice-only early end, a separate action → S5 only when there is no S9 (early-end control: UI-FRQ-21) |
| S9 | Section II review page, only if it exists (UI-FLOW-18, UI-FLOW-31) | From S8 | Back → S8; Next (practice only) → S5; clock 0:00 → S10 |
| S10 | Completion screen (UI-FLOW-19, UI-END-01 to UI-END-05) | Section II ended by clock or by S5 | Return control → S0 |

The places where early end is allowed are the same in S5, S8, S9, UI-FLOW-15 and UI-DEV-02: S4; S9 when it exists; S8 when S9 does not exist. No other screen offers it.

Overlays, never available from S6 (the break screen has no More menu). O1 is documented for the Section I states S3 and S4; whether it is also offered from S8 and S9 is open (UI-UBK-11). O2 is available from S3, S4, S8 and S9:

- O1 Unscheduled break (UI-FLOW-20, UI-UBK-01 to UI-UBK-14): More menu entry → confirmation dialog → full-screen break → Resume Testing → the same screen and position. The clock never stops. If the clock hits zero during O1 the student goes on to S6 (after Section I) or S10 (after Section II) (UI-FLOW-21).
- O2 Exit (UI-EXT-01 to UI-EXT-04): More menu entry → confirmation (our design) → S0 with the attempt resumable; the section clock is absolute and keeps running (UI-TIMER-21).

### 3.3 Section clocks

Each section has its own deadline. The Section I clock starts when S3 first opens, so time spent on an optional intro screen is not counted. The Section II clock starts when S8 opens, and S8 opens the moment Skip Break or the resume control is activated: no screen that needs activation lies between the break and the Section II questions (UI-FLOW-17, UI-BRK-08). The break clock is separate and fixed at 10:00 (UI-FLOW-06). Section durations are values in the exam package, not constants (UI-FLOW-02). What the reference does for the Section II clock start is unverified (UI-FLOW-33).

### 3.4 Resuming after an exit

The clock is absolute (UI-TIMER-21), so on resuming an attempt the app works from stored times (UI-EXT-04):

1. Compare the stored deadline of the section that was running with the current time. If it has passed, apply the time-out at once: Section I goes to the break stage, Section II goes to the completion screen. Otherwise resume the question view with the time left.
2. Compute the break from the stored Section I end time (its deadline, or the moment the early-end dialog was confirmed) plus 10 minutes. If the break is still running, S6 shows the time left. If the break has already passed, S6 shows 0:00 with the resume control; Section II still starts only when the student activates a control.

## 4. Timer behaviour

Display. Header centre, one countdown in minutes and seconds with no leading zero on the minutes (UI-TIMER-10). A small pill beneath toggles the digits: its label is Hide while they show and Show while hidden (UI-TIMER-11). While hidden, a small timer icon of our own design takes the digits' place; this comes from third-party work only (UI-TIMER-12). Hiding is understood never to change the clock; this is unverified, from third-party work, as in the shell spec (UI-TIMER-13). Pill geometry is in the shell spec.

Five-minute state. At 5:00 remaining the digits turn red (UI-TIMER-15; UI-TIMER-16 gives an approximate sampled value, about #c0213e, re-sampled from the darkest pixel of anti-aliased digits), the timer can no longer be hidden, and an alert appears; the timer shortcut closes the alert (UI-TIMER-17, UI-KEY-05). When the alert is open, one press of the shortcut closes the alert and nothing else; the show-or-hide toggle is reached only when no alert is open (UI-TIMER-22, our rule). The alert's wording, position, shape and whether the hide pill is removed or merely disabled are unknown (UI-TIMER-18). The red state is documented for the end of Section I; it is assumed to apply to Section II as well.

Time-out. At zero the section ends with no student action; responses so far are kept (UI-TIMER-20). After Section I this leads to S6; after Section II to S10.

Format. Captured values are all under 36 minutes and use `m:ss` (UI-TIMER-10). The format at 60 minutes and above is unknown (UI-TIMER-19).

Pause pill. Only for approved accommodations in the reference; our app builds none (UI-TIMER-14, UI-KEY-20).

## 5. Scheduled break and completion screens

### 5.1 Scheduled break (S6)

Layout of the reference screen (UI-BRK-01 to UI-BRK-04):

- Full-bleed dark background with no header or footer band; background about #111111 (UI-BRK-02, measured on a small capture). The student's name sits at the bottom left.
- Left-centre: a thin white-outlined box. A short caption, in our own words, names the remaining break time and sits above a very large countdown starting at 10:00 (UI-BRK-03).
- Right: a two-line heading; one sentence saying a resume control will appear; a lead-in line; a numbered list of five conduct rules. Write our own heading, sentence and rules, or omit the list. Never reproduce the reference rules (UI-BRK-04).
- After 0:00 a control labelled Resume Testing Now appears, and activating it starts Section II (UI-BRK-05). The break capture shows only the running countdown, so the control's place and look are not observed; our design is a yellow pill below the conduct list. No proctor action is needed (UI-BRK-06).

Our additions (UI-BRK-07, UI-BRK-08): a skip control, labelled Skip Break (our label), visible from the first moment of the break and activated with a single click and no confirmation. It starts Section II at once: S8 opens and the Section II clock starts with it, with no screen in between. The skip control is replaced by the resume control when the countdown reaches zero, and the resume control behaves the same way. Whether the digits stay at 0:00 or vanish after 0:00 is undecided (UI-BRK-09).

### 5.2 Completion screen (S10)

A thin white strip along the top carries a help link at the left and a return-home link at the right; whether we keep them is open (UI-END-01, UI-END-06). Below it the background is full-bleed navy, about #1b2264 (UI-END-02, measured on a small capture), with decoration of our own choosing. A heading announcing completion and one line saying the answers were submitted sit centred above a white card (UI-END-03). The card holds an illustration at the left and three short guidance groups at the right. One yellow pill labelled Return to Homepage sits below the card, outside it (UI-END-04). Write our own heading, lines and illustration, and draw any rule inside the card ourselves; our three groups concern saving and results, not proctors. The pill saves the attempt and opens S0. Whether the reference's offline submission screens have an equivalent here is open (UI-FLOW-35).

The review page's introductory paragraph and the navigator legend captions are static explanatory text, described by purpose only and never recorded: one short paragraph inviting a last pass over skipped and marked questions; write our own (UI-END-05).

## 6. Confirmation dialog pattern

One pattern serves the unscheduled break, the early section end and exit (UI-DLG-01, UI-DLG-08).

- A white panel centred horizontally and vertically over the page. Measured on the unscheduled-break dialog: 900 x 251 px (UI-DLG-02, UI-DLG-03), left and right margins differing by at most 10 px (UI-DLG-11), top edge at about 38 percent of the viewport height (UI-DLG-04).
- The page behind is dimmed by a flat scrim: a white area reads about #323232 under it, which is white at roughly 80 percent black (UI-DLG-05).
- Content top to bottom: title row with a close control at the right; body lines; an optional acknowledgment checkbox with one sentence of label; a right-aligned button row (UI-DLG-01). The order of checkbox and body depends on the variant: the unscheduled-break dialog puts the checkbox before its single body line; the move-on dialog puts its two body paragraphs before the checkbox. Our own dialogs follow the move-on order (UI-DLG-08).
- Buttons: a secondary pill (white, thin dark outline) on the left, primary pill on the right. With an acknowledgment checkbox present the primary pill is disabled (light grey fill, grey text) until the box is checked (UI-DLG-06).
- The move-on variant puts a status icon of our own design, in red, beside the title and uses a blue text link, labelled Return to section, in place of the secondary pill; its primary pill is labelled Next (UI-DLG-07, UI-DLG-12, UI-DLG-13).
- Our focus rules (our design): focus moves into the dialog on open, Escape and the close control act as the return control, focus goes back to the opener on close (UI-DLG-08). Hover and pressed styles are undecided (UI-DLG-10).
- Early-end dialog (S5): states that unused time is forfeited and the section cannot be reopened; our own text, with the controls Return to section and End Section (UI-DLG-09, UI-DLG-14).

## 7. Tools

Each tool lists how it is opened, its controls, its states, what persists, and its shortcut. Shortcuts for all tools are collected in section 8. Header geometry and the question-bar controls belong to the A1.5 spec.

### 7.1 Timer visibility (see section 4)

Opened by the Hide or Show pill (UI-TIMER-11). States: digits shown, digits hidden, five-minute (cannot hide). Persists: not recorded. Shortcut: UI-KEY-05.

### 7.2 Annotate (UI-ANN-01 to UI-ANN-26)

| Item | Detail |
|---|---|
| Opened by | Select text in a question or stimulus; the header button labelled Annotate becomes active; activating it highlights the selection and opens the bottom sheet (UI-ANN-01). That the button is inactive without a selection is unverified. In the captured sheet-open frame the button's icon and label read mid-grey and no underline bar sits under it; the bar belongs to the open reference panel and the open More menu (UI-ANN-18). The button's icon is our own design and stands for highlighting and note-taking. |
| Controls | A highlight-colour swatch (UI-ANN-25); an underline button (UI-ANN-26); a multiline notes box; Save; Cancel; CLOSE in the title bar (UI-ANN-06, UI-ANN-07, UI-ANN-09, UI-ANN-21, UI-ANN-22). Whether CLOSE keeps unsaved text is unverified (UI-ANN-24). |
| Functions on a saved highlight | Change its colour, add or remove an underline, write or edit a note, delete it (UI-ANN-14). A control for deleting is needed; its label and placement are our own choice, made in A1.9 (UI-ANN-19). |
| States | No selection (button inactive); selection made; sheet open (new); highlight saved; sheet open (editing a saved one). |
| Persists | A highlight and its note belong to the question where they were made and stay when the student leaves and returns within the section; notes do not show on other questions. This is unverified, from third-party reporting and our expectation (UI-ANN-20). Whether hovering or focusing a saved highlight reopens it is also unverified (UI-ANN-16). |
| Shortcut | Ctrl+H (UI-KEY-07). |

Measurements (all CAP-ANN): sheet height 300 px (UI-ANN-02), title bar 44 px (UI-ANN-03) in #201b20 (UI-ANN-04), body #f5f5f5 (UI-ANN-05), notes box 747 x 138 px (UI-ANN-08), Save pill 80 x 40 px (UI-ANN-09) in #006abd with a white bold label (UI-ANN-10), shared left inset of 168 px (UI-ANN-11). The sheet is full width and anchored to the bottom, so it covers the footer; the page behind is not dimmed (UI-ANN-17). The title bar shows at the left a bold lead-in naming the action followed by the selected text in quotes, and at the right the CLOSE control; write our own lead-in wording (UI-ANN-06). The colour swatch is filled #fae698, measured (UI-ANN-12); the highlight being edited is #fbcb38, measured (UI-ANN-13). The resting highlight in the text is inferred to use the swatch colour and is unverified (UI-ANN-23); a thin line runs under a highlight, and we draw our own line style. Colour palette and underline choices are unknown (UI-ANN-15).

### 7.3 Option eliminator (UI-ELM-01 to UI-ELM-07)

| Item | Detail |
|---|---|
| Opened by | The toggle at the right end of the question bar, or the mode shortcut (UI-ELM-01). The toggle's icon is our own design. |
| Controls | The mode toggle; a per-choice control outside the right edge of each choice box, of our own design; a text button Undo on an eliminated choice (UI-ELM-02, UI-ELM-03). |
| States | Mode off; mode on with each choice showing its control; eliminated (box border, badge and text in light grey, a thin dark line across the row, the control becomes the text button Undo). |
| Persists | Whether eliminator mode itself survives moving to another question is unknown (UI-ELM-06). Eliminations are probably kept per question and survive navigation within the section; this is unverified (UI-ELM-07). |
| Shortcut | Mode: Ctrl+Alt+O. Per choice: Ctrl+Alt+1 to 5 (UI-KEY-08, UI-KEY-09). |

That eliminating or restoring never selects or clears an answer by itself is unverified: the capture shows the eliminated appearance, not the transition (UI-ELM-04). What happens when an eliminated choice is chosen, or the selected choice is eliminated, is unknown (UI-ELM-05).

### 7.4 Mark for review (UI-MRK-01 to UI-MRK-05)

| Item | Detail |
|---|---|
| Opened by | The control with the label Mark for Review at the left of the question bar, or the shortcut (UI-MRK-01). Its icon is our own design and stands for marking a question to come back to. |
| Controls | One toggle; no confirmation (UI-MRK-03). |
| States | Unmarked: icon in neutral dark ink, regular label. Marked: icon in red, bold label. The marked red is #ab2335 with a tolerance of 16, sampled on CAP-RED (UI-MRK-02). |
| Persists | The mark is shown in the question menu and on the review page. That it lasts for the rest of the section and does not carry into the next one is unverified, third-party reporting (UI-MRK-05). |
| Shortcut | Ctrl+Alt+V, plus Alt+P on Windows (UI-KEY-06). |

A mark is independent of whether the question has an answer. Marking in Section II is unknown (UI-MRK-04).

### 7.5 Line reader (UI-LNR-01 to UI-LNR-04)

| Item | Detail |
|---|---|
| Opened by | The shortcut; the captured header has no button for it, and its menu placement is not captured. |
| Controls | An on/off toggle (UI-LNR-01). |
| States | Off; on. |
| Persists | No stored data; it is a view aid. |
| Shortcut | Ctrl+L (Cmd+L on Mac), UI-KEY-11. |

The tool's documented purpose is to help the student keep focus while reading (UI-LNR-02). That it emphasises the line near the pointer, and that arrow keys move it, is unverified (UI-LNR-04). Appearance, mask height and whether it reaches Section II sources are unknown (UI-LNR-03).

### 7.6 Zoom (UI-ZM-01 to UI-ZM-03)

| Item | Detail |
|---|---|
| Opened by | Keyboard shortcuts on laptops; pinch on tablets. |
| Controls | Zoom in, zoom out, reset to 100 percent. |
| States | 100 percent; zoomed in; zoomed out. |
| Persists | A practice decision, not a reference fact: whether the level lasts across questions and sections is for A1.9 to settle (UI-ZM-03). |
| Shortcut | Ctrl or Cmd with Plus, Minus, 0 (UI-KEY-12). |

Limits, step and whether header and footer scale with content are unknown (UI-ZM-02).

### 7.7 More menu (UI-MORE-01 to UI-MORE-11)

| Item | Detail |
|---|---|
| Opened by | The control labelled More, at the right end of the header, with an icon of our own design above its label (UI-MORE-01). It gains an active underline bar while open (UI-MORE-03). |
| Controls | Five reference rows in order: Help, Shortcuts, Assistive Technology, Unscheduled Break, Exit the Exam. Each has an icon of our own design at left, standing for its function, and a label (UI-MORE-02). |
| States | Closed; open; row hovered (fill about #eeeeee, label underlined; UI-MORE-05); row focused. |
| Persists | Nothing. |
| Shortcut | F1 opens the shortcut list; Ctrl+Alt+H opens help (UI-KEY-13). |

The panel opens directly under the control, with a soft shadow and no visible border. Its right edge is 30 px inside the window's right edge, level with the right end of the More control's underline bar (UI-MORE-03). Rows are 56 px tall (UI-MORE-04, CAP-MORE). Entries: Help opens a help view of our own inside the app, in our own words (UI-MORE-06); Shortcuts opens the table in section 8 (UI-MORE-07); how the help view and the list are closed, and the return to the screen beneath, are open (UI-MORE-11); the Unscheduled Break row and the Exit the Exam row are described below. Whether our app keeps the Assistive Technology row, drops it or shows it as a stub is not decided: it is an unknown with options for A1.9, and the row may be reinstated (UI-MORE-08). Reference and Calculator controls are not shown (UI-MORE-09). If a reference panel is enabled (UI-HEAD-13), its conditional controls and placement are in UI-MORE-10.

### 7.8 Unscheduled break (UI-UBK-01 to UI-UBK-14)

| Item | Detail |
|---|---|
| Opened by | More menu, Unscheduled Break entry (UI-UBK-01). |
| Controls | Dialog: acknowledgment checkbox, Cancel, Take Unscheduled Break (disabled until checked), close control (UI-UBK-13, UI-UBK-14). Break screen: Resume Testing (UI-UBK-08). |
| States | Dialog open, box unchecked; dialog open, box checked; break screen; resumed. |
| Persists | Only the section clock, which keeps running throughout; the student returns to the same question (UI-UBK-09). |
| Shortcut | None documented. |

Step 1 is the confirmation pattern of section 6: a title warning that testing time will be lost, one checkbox sentence for the acknowledgment, then one short line asking laptop users not to close the device; in this variant the checkbox comes before the body line (UI-UBK-02). Write our own text. Cancel, and Resume Testing on the break screen, return to the screen the break was opened from, a question or the review page.

Step 2 is a full-screen dark screen, #1c1c1c (UI-UBK-03). The left box is outlined thinly in white, 274 x 143 px with its left edge at about 18 percent of the width (UI-UBK-05, UI-UBK-06); inside it a short caption in our own words, naming the time left in the section, sits above a very large live countdown of the section clock (UI-UBK-04). The right group has a heading, two bullet points, and a yellow Resume Testing pill, 146 x 44 px (UI-UBK-07, UI-UBK-08) with fill #ffd832 (UI-UBK-12). The two bullets carry the laptop warning and the rule that the next stage follows if time runs out; write our own. If the clock reaches zero here, see UI-FLOW-21 and UI-UBK-10. Whether Section II has the same tool is unknown (UI-UBK-11).

### 7.9 Exit (UI-EXT-01 to UI-EXT-04)

| Item | Detail |
|---|---|
| Opened by | More menu, Exit the Exam entry, whose icon is our own design standing for leaving. |
| Controls | The single entry; a confirmation follows in our design. |
| States | Available at all times in S3, S4, S8, S9. |
| Persists | Answers are saved as the student works (documented); our app also keeps marks, eliminations and annotations with the attempt (UI-EXT-03). The section clock keeps running. |
| Shortcut | None documented. |

What follows the entry in the reference is not documented (UI-EXT-02). If a confirmation follows, it uses the dialog pattern of section 6 with controls and labels of our own (UI-EXT-05). Our candidates are listed in the Unknowns. If the attempt stays resumable, the resume rule of section 3.4 applies (UI-EXT-04).

## 8. Keyboard shortcuts

Windows and Chromebook share a column; Mac is separate. Digits 1 to 5 map to choices A to E. The reference app is native; a browser-hosted app also needs fallback bindings for combinations the browser or the OS reserves (UI-KEY-19).

| Action | Windows / Chromebook | Mac | Id |
|---|---|---|---|
| Previous / next question | Ctrl+Alt+B / Ctrl+Alt+X | Cmd+Ctrl+B / Cmd+Ctrl+X | UI-KEY-01 |
| Move focus between regions, forward / back | F6 / Shift+F6 | F6 / Shift+F6 | UI-KEY-02 |
| Open or close question menu | Ctrl+Alt+G | Cmd+Ctrl+G | UI-KEY-03 |
| Open or close directions | Ctrl+Alt+Shift+D | Cmd+Ctrl+Shift+D | UI-KEY-04 |
| Hide or show timer; close five-minute alert (alert first) | Ctrl+Alt+T | Cmd+Opt+T | UI-KEY-05 |
| Mark for review | Ctrl+Alt+V (also Alt+P) | Cmd+Shift+V | UI-KEY-06 |
| Annotate | Ctrl+H | Ctrl+H | UI-KEY-07 |
| Eliminator mode | Ctrl+Alt+O | Cmd+Ctrl+O | UI-KEY-08 |
| Eliminate or restore choice A to E | Ctrl+Alt+1 to 5 | Cmd+Opt+1 to 5 | UI-KEY-09 |
| Select or deselect choice A to E | Ctrl+Shift+1 to 5 | Cmd+Ctrl+1 to 5 | UI-KEY-10 |
| Line reader | Ctrl+L | Cmd+L | UI-KEY-11 |
| Zoom in / out / reset | Ctrl+Plus / Ctrl+Minus / Ctrl+0 | Cmd+Plus / Cmd+Minus / Cmd+0 | UI-KEY-12 |
| Shortcut list / help | F1 / Ctrl+Alt+H | F1 / Cmd+Ctrl+H | UI-KEY-13 |
| Response editor: bold, italic, underline | Ctrl+B / Ctrl+I / Ctrl+U | Cmd+B / Cmd+I / Cmd+U | UI-KEY-14 |
| Response editor: superscript / subscript | Ctrl+Shift+Plus / Ctrl+Shift+Minus | Cmd+Shift+Plus / Cmd+Shift+Minus | UI-KEY-15 |
| Response editor: undo / redo | Ctrl+Z / Ctrl+Y | Cmd+Z / Cmd+Shift+Z | UI-KEY-16 |
| Response editor: insert symbols (unverified) | Ctrl+Shift+Slash | Cmd+Shift+Slash | UI-KEY-17 |
| Response editor: focus the toolbar | Alt+F10 | Opt+F10 | UI-KEY-18 |
| Pause timer (accommodation only; not built) | Ctrl+Alt+P | Cmd+Opt+P | UI-KEY-20 |

Notes. The Annotate row is listed inconsistently in the published sources; confirm it in a live capture (UI-KEY-07). The insert-symbols row is unverified: the published list gives the Windows form and the Mac form is assumed to be the Command equivalent (UI-KEY-17). The other Mac editor keys are Command equivalents (UI-KEY-14). Cut, copy and paste are listed as editor commands without a published chord; their keyboard path is open (UI-KEY-21). Calculator and reference-sheet shortcuts are omitted because those tools are not shown (UI-MORE-09, UI-FRQ-18). For multi-select items the reference uses the space bar to choose; Section I specifics belong to the A1.5 spec.

## 9. Section II (typed response)

### 9.1 Known

The editor facts in this subsection (UI-FRQ-03 to UI-FRQ-09) come from another subject's published guide for the typed-response editor that this subject shares. No capture of this subject's own Section II screen exists. Toolbar functions, order, caption and popover are therefore documented for the shared editor, not observed here.

- One multi-part question, typed in the app; no booklet (UI-FRQ-01). Its sources concern one device: firewall rules, logs, a file list with permissions, and a device policy (UI-FRQ-02).
- A response box that starts empty, keeps what the student types without a save action, and applies no automatic correction (UI-FRQ-03). The plain white box with a thin border sits below the row of controls (UI-FRQ-07).
- One row of formatting controls immediately above the box, with twelve functions: bold, italic, underline, special characters, cut, copy, paste, undo, redo, superscript, subscript, indent (UI-FRQ-04). The left-to-right order is the order of that list and is documented from the editor capture (UI-FRQ-05). Icons are our own design and stand for the function only.
- A small grey caption right-aligned above the row of controls reads “We keep your work as you type.” It reassures students that their work is kept without any extra action (UI-FRQ-06).
- The special-characters function opens a popover with a category dropdown (all, common, currency, Greek, Latin, mathematical, text, possibly more), a grid of glyphs, and a footer naming the pointed-at glyph with its code point; choosing a glyph inserts it at the caret. Its control is highlighted while the popover is open (UI-FRQ-08, UI-FRQ-09).
- No word count is documented (UI-FRQ-10); our app shows none. Spell-check is undocumented; ours is off (UI-FRQ-11). Both are unverified.
- Editor shortcuts: UI-KEY-14 to UI-KEY-18; the insert-symbols Mac form is unverified.

### 9.2 Unknown: arrangement (candidates for A1.9)

The layout of Section II is not publicly documented. Nothing in this subsection is a fact about the reference.

| Question | Candidate options | Id |
|---|---|---|
| Screen arrangement | (a) split view, sources left, prompt and responses right; (b) single scrolling column; (c) top-level tabs | UI-FRQ-12 |
| Source navigation | (a) one tab per source plus an all-sources view; (b) one scrolling list; (c) accordion | UI-FRQ-13 |
| Response boxes | (a) one per lettered part, labelled; (b) one for the whole question; (c) one per part plus scratch | UI-FRQ-14 |
| Annotate and line reader | (a) both on sources and prompt; (b) annotate only; (c) neither | UI-FRQ-15 |
| Divider | (a) draggable, equal start, 30 to 70 percent, panes scroll independently; (b) fixed | UI-FRQ-16 |
| Tables and logs | (a) real tables, monospace logs with row numbers always visible; (b) preformatted text | UI-FRQ-17 |
| Reference sheet, calculator | show neither | UI-FRQ-18 |
| Autosave timing | (a) after a short pause and on blur; (b) every change | UI-FRQ-19 |
| Code-style toggle | (a) none; (b) one extra toolbar function | UI-FRQ-20 |
| Review page | (a) a page listing parts; (b) none (unverified inference) | UI-FLOW-31, UI-FLOW-18 |
| Mark for review | (a) none; (b) one mark for the question | UI-MRK-04 |
| Part-to-part movement, footer contents, early-end control label and place on S8 | (a) move through the response boxes, footer with name and early-end control; (b) parts menu in the footer with the early-end control beside it | UI-FRQ-21 |

## 10. Deviations

| Id | Deviation | Behind it |
|---|---|---|
| UI-DEV-01 | The break screen offers a skip control that starts Section II at once, with no screen in between. The reference has no such control for standard timing. Behaviour: UI-BRK-07, UI-BRK-08, UI-FLOW-17. | User constraint 8; ruling R17 |
| UI-DEV-02 | In practice mode a section can be ended early, only through the confirmation dialog UI-DLG-09, and only from S4, from S9 when a Section II review page exists, or from S8 when it does not (the same places as S5 and UI-FLOW-15). The reference allows no early end for standard timing. | Ruling R10 |
| UI-DEV-03 | No check-in, room-code or start-code steps. Only our own home (S0) and setup (S1) screens exist. | Ruling R11 |

Related, not deviations: no pause (UI-FLOW-09), no accommodation features (the Assistive Technology row is undecided, UI-MORE-08), no reference sheet or calculator (UI-MORE-09).

## 11. Unknowns

All entries need a ruling from A1.9. Options are the simplest candidates and are not rulings.

Required by the issue:

- Section II arrangement of sources and response boxes: UI-FRQ-12, UI-FRQ-13, UI-FRQ-16, UI-FRQ-17.
- One response box or one per part: UI-FRQ-14.
- Whether annotate and the line reader work in Section II: UI-FRQ-15, UI-LNR-03.
- The five-minute alert's form: UI-TIMER-18.
- Timer format above 60 minutes: UI-TIMER-19.
- Exact section title strings: UI-UNK-01. The captures show only "Section I".

Other unknowns and unverified items:

- Section II review page: UI-FLOW-18 (state), UI-FLOW-31 (unverified). Directions or start screens: UI-FLOW-30. Standard-timing forward control: UI-FLOW-32. Reference Section II clock start: UI-FLOW-33.
- Re-entering an unfinished attempt from S0: UI-FLOW-34. Offline submission screens: UI-FLOW-35. Controls of S0 and S1: UI-FLOW-36. How practice mode is set: UI-FLOW-37.
- Completion screen header links: UI-END-06.
- Section II working view: part-to-part movement, footer contents and the early-end control: UI-FRQ-21.
- Break after 0:00: UI-BRK-09.
- Dialog hover and pressed states: UI-DLG-10.
- Annotate palette and underline choices: UI-ANN-15; reopening saved highlights: UI-ANN-16; Delete control: UI-ANN-19; persistence of highlights: UI-ANN-20; resting highlight fill: UI-ANN-23; unsaved text on CLOSE: UI-ANN-24; colour and underline controls: UI-ANN-25, UI-ANN-26.
- Eliminated-choice interactions: UI-ELM-04, UI-ELM-05; mode survival: UI-ELM-06; elimination persistence: UI-ELM-07.
- Mark in Section II: UI-MRK-04; mark persistence: UI-MRK-05.
- Line reader appearance: UI-LNR-03; pointer tracking: UI-LNR-04.
- Zoom limits: UI-ZM-02; zoom persistence as a practice decision: UI-ZM-03.
- Assistive Technology row: UI-MORE-08. Reference or calculator tools: UI-MORE-09, UI-FRQ-18; conditional reference panel controls: UI-MORE-10. Help and shortcut-list dismissal: UI-MORE-11.
- Unscheduled break in Section II: UI-UBK-11. Exit follow-up: UI-EXT-02; exit confirmation controls: UI-EXT-05.
- Hidden-timer appearance: UI-TIMER-12.
- Word count and spell-check: UI-FRQ-10, UI-FRQ-11. Autosave timing: UI-FRQ-19. Code toggle: UI-FRQ-20.
- Insert-symbols Mac shortcut: UI-KEY-17. Cut, copy and paste chords: UI-KEY-21. Browser-safe fallbacks for reserved shortcuts: UI-KEY-19.
- Practice-build label differences: UI-UNK-02.
- One capture of the real Section II, if one can ever be taken, would settle most of section 9.2.

The full candidate lists live in `requirements-flow.yaml` under each id's `options`.

## 12. Requirement index

Every requirement id in `requirements-flow.yaml`, by area.

- FLOW: UI-FLOW-01 to UI-FLOW-21, UI-FLOW-30 to UI-FLOW-37.
- TIMER: UI-TIMER-10 to UI-TIMER-22.
- BRK: UI-BRK-01 to UI-BRK-09.
- END: UI-END-01 to UI-END-06.
- DLG: UI-DLG-01 to UI-DLG-14.
- ANN: UI-ANN-01 to UI-ANN-26.
- ELM: UI-ELM-01 to UI-ELM-07.
- MRK: UI-MRK-01 to UI-MRK-05.
- LNR: UI-LNR-01 to UI-LNR-04.
- ZM: UI-ZM-01 to UI-ZM-03.
- MORE: UI-MORE-01 to UI-MORE-11.
- UBK: UI-UBK-01 to UI-UBK-14.
- EXT: UI-EXT-01 to UI-EXT-05.
- KEY: UI-KEY-01 to UI-KEY-21.
- FRQ: UI-FRQ-01 to UI-FRQ-21.
- DEV: UI-DEV-01 to UI-DEV-03.
- UNK: UI-UNK-01, UI-UNK-02.
