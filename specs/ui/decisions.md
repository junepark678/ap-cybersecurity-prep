# UI decisions: rulings on the unknowns

- Issue: #21 (A1.9). Candidate answer by Claude Fable 5.2, written independently. The orchestrator reconciles it with the second answer and records the result in `docs/decisions/ui-unknowns.md`.
- Room: clean. Inputs: the four certified files in this folder at `949fc38`, `specs/exam-format.md`, the dispositions for #20 in `docs/clean-room/wall-log.md`, the decision records `docs/decisions/0001` and `0002`, the package schemas under `schemas/`, and general knowledge. No reference material, audit, capture or other proposal was read.
- Scope: every requirement whose basis is `unknown` or `unverified` in `requirements-shell.yaml` and `requirements-flow.yaml`, every state with such a basis, and every id listed in the two Unknowns sections. `docs/decisions/ui-unknowns.md` lists them one by one with the ruling that settles each.

## How to read this file

- A ruling has an id (`DEC-nn`), the requirement ids it resolves, what the app does, one line of reason and a deviation line. Each requirement id is resolved by exactly one ruling.
- A ruling fills a gap. Every `measured` and `documented` fact in the certified specs stands unless the override block at the end names its id.
- Lengths are CSS px at 100% zoom. Colours are hex values. "Ring" means the focus ring of DEC-32.
- Labels of controls given here are the labels to use. Longer text (messages, directions, guidance) is described by purpose and length only; the text catalogue writes it in our own words.
- "Deviation" marks a ruling that departs from a known fact about the reference app. A ruling on something nobody has published is not a deviation.
- Results screens and the set of practice options belong to B3.1 and are not ruled here.

## Fixed inputs

These rulings were made before this issue. They are recorded here and not reopened.

| Input | What it fixes | Where it lives |
|---|---|---|
| R2 | The separator under the header, above the footer and under the question bar is our own multicolour dashed rule, 2 px thick, with our own colour sequence and our own dash rhythm, in the placement and with the function the spec gives. | UI-SEP-01, UI-SEP-02 |
| R10 | In practice mode a section can be ended early, and only through the confirmation dialog (title, own body text saying unused time is forfeited and the section cannot be reopened, acknowledgment checkbox, Return to section, End Section disabled until the box is checked). | UI-FLOW-15, UI-DLG-08, UI-DLG-09, UI-DLG-12, UI-DLG-14, UI-DEV-02 |
| R11 | No check-in, room code or start code. Only our own home and setup screens precede the exam. | UI-FLOW-11, UI-FLOW-12, UI-DEV-03 |
| R17 | The break screen carries a control labelled Skip Break from the first moment of the break. One activation, no confirmation, starts Section II at once: the working view opens and its clock starts, with no screen in between (user constraint 8). | UI-FLOW-16, UI-FLOW-17, UI-BRK-07, UI-BRK-08, UI-DEV-01 |

Separator tokens under R2. B0.4 designs the sequence and the rhythm; this table is completed when it has.

| Token | Value |
|---|---|
| `--sep-thickness` | 2 px (UI-SEP-01) |
| `--sep-colours` | to be set by B0.4: at least three hues of our own, in order |
| `--sep-dash` | to be set by B0.4: dash length in px |
| `--sep-gap` | to be set by B0.4: gap length in px |

## Rulings

### Frame and type

#### DEC-01: Header band height

- **Resolves:** UI-FRAME-06
- **Ruling:** The header band is 84 px tall, from the top of the page to the top edge of the header separator; the 2 px separator follows. The page draws no title strip (the platform's own title bar is outside the page), so the capture's 104 px is not a layout value. Device scale is 1: one spec px is one CSS px at 100% zoom. Positions the spec gives as distances above the separator (UI-HEAD-02 to UI-HEAD-07) apply unchanged. No device-status readout is drawn (UI-FRAME-07 allows leaving it out).
- **Reason:** Header content reaches about 65 px above the separator (title centre line at 56 px), so 84 px holds it with a margin, and 104 px would reserve a strip the page does not have.
- **Deviation:** none.

#### DEC-02: Zoom

- **Resolves:** UI-FRAME-09, UI-ZM-02, UI-ZM-03
- **Ruling:** Zoom is whole-page zoom supplied by the webview: header, content band, footer and every overlay scale together, exactly as if the window had fewer CSS px. The app sets no limit and no step of its own. The supported range is 80% to 200%; inside it every layout rule holds for the effective viewport, and below an effective 960 by 540 the page scrolls with the notice ruled in decision record 0001 section 13. The app neither stores nor resets the zoom level: moving between questions, sections, the break and any overlay leaves it unchanged.
- **Reason:** Decision record 0002 already makes zoom the webview's page zoom, and a level that survived a section change is what a student who needed it would expect.
- **Deviation:** none.

#### DEC-03: Typefaces

- **Resolves:** UI-TYPE-01, UI-TYPE-02, UI-TYPE-03
- **Ruling:** Interface face: Roboto, weights 400, 500 and 700. Reading face: Noto Serif, weights 400 and 700, upright and italic. Code face: Roboto Mono, weights 400 and 700. All are vendored as decision record 0001 section 8 rules; no other family is loaded and no system font is a first choice.
- **Reason:** The spec's first candidates for the two visible roles, and for code the candidate that shares the interface face's design and an allowed licence (DejaVu Sans Mono's licence is not on the allowed list).
- **Deviation:** none.

### Header and labels

#### DEC-04: One panel at a time

- **Resolves:** UI-HEAD-11
- **Ruling:** At most one of these is open: the directions panel, the More menu, the annotation sheet, the question navigator. Opening one closes the one that is open, as if its own close control had been used (for the annotation sheet, as Cancel). The five-minute message is not in this set and stays. While a dialog or one of the modal views of DEC-44 and DEC-45 is open, none of the four can be opened.
- **Reason:** Extends the spec's single-open statement to every panel so two overlays never compete for the same space or for focus.
- **Deviation:** none.

#### DEC-05: Annotate label

- **Resolves:** UI-HEAD-12
- **Ruling:** The header button is labelled Annotate, in both sections.
- **Reason:** It is the label measured on the captured header; the longer label belongs to another exam family.
- **Deviation:** none.

#### DEC-06: No reference sheet and no calculator

- **Resolves:** UI-HEAD-13, UI-HEAD-08, UI-MORE-09, UI-MORE-10, UI-FRQ-18
- **Ruling:** The header's right zone holds Annotate and More only, with their label centres at the measured 112 px and 56 px from the right edge. Nothing is drawn at the Reference position. No calculator control exists. The reference panel of UI-MORE-10 is not built, the Reference shortcut is unbound, and the shortcut list names neither tool. The states of UI-HEAD-08 therefore never occur.
- **Reason:** `specs/exam-format.md` records that the exam specifies neither a calculator nor a reference sheet, so a button would open nothing.
- **Deviation:** from the captured header, which shows a Reference button (UI-HEAD-07, UI-HEAD-08). Whether that button exists on this exam is unknown, and the exam supplies nothing to put behind it.

#### DEC-07: Section titles

- **Resolves:** UI-UNK-01
- **Ruling:** The header title reads `Section I` on the Section I intro, question view and review page, and `Section II` on the Section II working view and review page. No suffix names the question type. The navigator and review-card headings read `Section I Questions` and `Section II Questions`.
- **Reason:** The only captured string is "Section I"; the shortest continuation of the pattern invents nothing.
- **Deviation:** none.

#### DEC-08: Labels follow the live exam

- **Resolves:** UI-UNK-02
- **Ruling:** Every operating label recorded in the specs is used as recorded. The last More row reads `Exit the Exam`. No label carries a word such as practice or preview.
- **Reason:** A student should practise with the labels the specs record for the live exam.
- **Deviation:** none.

### Timer

#### DEC-09: Timer format

- **Resolves:** UI-TIMER-02, UI-TIMER-19
- **Ruling:** Every countdown reads minutes, a colon and two-digit seconds. Minutes are never padded and never roll into hours: `80:00`, `50:00`, `9:32`, `0:07`, `0:00`. The value shown is the remaining time rounded up to a whole second. The break and unscheduled-break countdowns use the same format. Digits are tabular, so the readout does not change width from second to second.
- **Reason:** It continues the captured `m:ss` format across the hour without adding a second format for the first twenty minutes.
- **Deviation:** none.

#### DEC-10: Hidden timer

- **Resolves:** UI-TIMER-08, UI-TIMER-13, UI-TIMER-12, UI-TIMER-11
- **Ruling:** Hiding is cosmetic. It never changes the deadline, the five-minute moment or the time-out. While hidden, a timer icon of our own design, 16 px tall and near-black, sits where the digits were, centred on the timer axis, with the accessible name `Timer hidden`; the pill reads `Show`. The hidden flag is kept per section with the attempt, and each section starts with the timer shown.
- **Reason:** A visible placeholder tells the student the clock still exists and where it will reappear.
- **Deviation:** none.

#### DEC-11: Five-minute state

- **Resolves:** UI-TIMER-07, UI-TIMER-18, UI-HEAD-06
- **Ruling:** In either section, from the moment 300 seconds or fewer remain:
  1. The digits use the measured red `#c0213e` (UI-TIMER-05).
  2. A hidden timer is shown again. The pill stays in place, reads `Hide` and is disabled: white fill, `#a9a9a9` border, `#767676` label, `aria-disabled="true"`. Activating it, or pressing the timer shortcut when no message is open, hides nothing.
  3. A message appears, once per section. It is a non-modal panel directly under the Hide pill, centred on the timer axis, its top edge 8 px below the header separator: white, 1 px `#1c1c1c` border, 8 px radius, soft shadow, at most 320 px wide, interface face at 14 px. It holds one or two short sentences of our own (at most 25 words, saying that five minutes remain and that the timer now stays on screen) and an icon-only close control with the accessible name `Close`. It takes no focus, blocks no input, is announced to assistive technology as an alert, and is drawn above the directions scrim and every panel but below dialogs.
  4. The message closes on its close control or on the timer shortcut (UI-TIMER-22). It does not time out. Once closed, or once the section ends, it does not return in that section.
  5. On the unscheduled-break screen the large countdown keeps its own colour and no message is drawn. If the five-minute moment passes there, the message appears on return.
  A section configured for five minutes or less starts in this state. States of the pill: timer-hidden is DEC-10; after-five-minutes is item 2; keyboard-focus is the ring, and the disabled pill stays focusable so its state can be read.
- **Reason:** It is the documented behaviour (cannot hide, dismissible message, shortcut closes it) in the form that costs the student the least in the last minutes: nothing to click through.
- **Deviation:** none.

### Section I question

#### DEC-12: Scrolling and narrow columns

- **Resolves:** UI-QCOL-06, UI-QCOL-07
- **Ruling:** The question bar scrolls with the question; it is not sticky. In single-column layout the content band is the scroller. The column's width is the smaller of 664 px and the width available to it minus 64 px (32 px padding each side). In single-column layout the app root is never narrower than 960 px, so the column is always 664 px there; the rule shrinks it only inside a split pane. The page never scrolls sideways at or above the 960 by 540 floor.
- **Reason:** A fixed bar would take 30 px from a short content band at 200% zoom, and shrinking keeps every choice readable without sideways scrolling.
- **Deviation:** none.

#### DEC-13: Selected choice

- **Resolves:** UI-CHOICE-06, UI-CHOICE-01
- **Ruling:** A selected choice has a 2 px border in the accent blue `#006abd` in place of the 1 px `#464646` border; the box stays 664 by 49 px and the badge and text do not move. Its badge is filled `#006abd` with a `#006abd` stroke and a white letter. Fill and text colour are unchanged. The four choices are exposed as one radio group, the selected one with `aria-checked="true"`. States of UI-CHOICE-01: selected is this ruling; hover is DEC-14; keyboard-focus is the ring around the whole box.
- **Reason:** Two cues that do not depend on colour alone (a heavier border and a filled badge), in the accent the shell already uses for actions.
- **Deviation:** none.

#### DEC-14: Choice hover and pressed

- **Resolves:** UI-CHOICE-07
- **Ruling:** Under the pointer a choice box is filled `#f5f5f5`; while the pointer button or the Space key is held it is filled `#eeeeee`. Border, badge and text keep the look of their state, selected or not. An eliminated choice shows neither fill. The pointer is a hand over every choice.
- **Reason:** A light fill shows what a click will hit without being mistaken for the selected look.
- **Deviation:** none.

#### DEC-15: Second press clears

- **Resolves:** UI-CHOICE-08
- **Ruling:** Activating the selected choice again, by click, Enter, Space or its select shortcut, clears the answer: no choice is selected and the question counts as unanswered.
- **Reason:** The documented shortcut is "select or deselect" (UI-KEY-10), so the pointer does the same.
- **Deviation:** none.

#### DEC-16: Single-select, four choices

- **Resolves:** UI-CHOICE-11
- **Ruling:** Every Section I question has exactly four choices, A to D, and takes at most one answer. There is no multi-select question and no checkbox look. The shortcuts for a fifth choice do nothing. With focus in the choices, the Up and Down arrows move focus between choices without changing the answer; Space or Enter selects.
- **Reason:** `specs/exam-format.md` gives four options and one key per question.
- **Deviation:** none.

#### DEC-17: Eliminator mode

- **Resolves:** UI-QBAR-07, UI-ELM-06
- **Ruling:** Eliminator mode is one flag for Section I. It starts off, stays as set across questions, the review page, an unscheduled break and an exit and return, and is kept with the attempt. Eliminations are kept per question. With the mode off, eliminated choices keep their grey, struck look and the per-choice controls are hidden. Pressing a per-choice eliminate shortcut while the mode is off first turns the mode on and then acts on that choice. Section II has no toggle and the eliminator shortcuts do nothing there.
- **Reason:** A student who works by elimination should not have to switch the mode on again for each of 60 questions.
- **Deviation:** none.

#### DEC-18: Eliminated choices and the answer

- **Resolves:** UI-CHOICE-10, UI-ELM-04, UI-ELM-05
- **Ruling:**
  1. Eliminating a choice that is not selected leaves the answer unchanged.
  2. Restoring a choice (Undo or the shortcut) never changes the answer.
  3. Eliminating the selected choice eliminates it and clears the answer.
  4. Selecting an eliminated choice, by click on its box, Enter, Space or its select shortcut, restores it and selects it in one step.
  5. All four choices may be eliminated at once; nothing warns or refuses.
- **Reason:** A choice cannot be both the answer and crossed out, and one press should do what the student evidently meant instead of being refused.
- **Deviation:** none.

#### DEC-19: What is remembered, and for how long

- **Resolves:** UI-QBAR-10, UI-MRK-05, UI-ELM-07, UI-ANN-20
- **Ruling:** Marks, eliminations, highlights and notes are recorded at the moment they change, on the same path as answers, and are kept with the attempt for as long as the attempt exists: through navigation, the review page, an unscheduled break and an exit and return. Nothing clears them. Because sections are one-way, nothing from Section I is shown in Section II, and Section II starts unmarked. A highlight belongs to the content it was made on: a question's stem or choices (shown on that question only), a stimulus (shown on every question of its set), a Section II source (shown in its own tab and in the all-sources view) or a part prompt.
- **Reason:** UI-EXT-03 already keeps them with the attempt, and clearing them at the section change would be invisible to the student anyway.
- **Deviation:** none.

### Split layout

#### DEC-20: Stimulus beside the question

- **Resolves:** UI-SPLIT-02, UI-SPLIT-03, UI-SPLIT-05, UI-SPLIT-06
- **Ruling:**
  - Every question with a stimulus, in a set or alone, uses the split layout; every other question is single-column.
  - The stimulus pane is on the left and the question pane on the right at every supported window size. The panes are never stacked.
  - The panes start as equal halves of the content band. The divider is DEC-21.
  - Each pane scrolls vertically on its own. The content band itself does not scroll in this layout.
  - Each pane has 32 px side padding and holds one column, centred in the pane, whose width follows DEC-12. In both panes the first content starts 56 px below the header separator.
  - The question bar, its separator, the stem and the choices are in the question pane only. In a column narrower than 664 px the bar and the choice boxes take the column's width and keep their heights.
  - For a set, the stimulus pane opens with one line of our own naming the first and last question numbers the stimulus serves.
- **Reason:** Equal halves suit both a long exhibit and a long question, and the bar belongs to the one question it numbers, not to an exhibit shared by several.
- **Deviation:** none.

#### DEC-21: Divider

- **Resolves:** UI-SPLIT-04
- **Ruling:** The divider is a 1 px vertical rule in `#a9a9a9`, the full height of the content band, centred in a 12 px wide hit area that carries a grip of our own design (4 by 32 px, `#767676`, 2 px radius, vertically centred; `#1c1c1c` under the pointer). The pointer over the hit area is the column-resize cursor. Dragging resizes both panes live; the left pane's share of the content band stays between 30% and 70%. The divider is a focusable separator that reports its value, minimum and maximum: Left and Right move it 2 points, Home and End go to 30% and 70%, and Enter or a double-click returns it to 50%. One ratio serves every split question of a section; it is kept with the attempt and returns to 50% when a section starts. The same divider serves Section II (DEC-49).
- **Reason:** Exhibits and questions vary in width, so the student sets the split once and keeps it, within limits that never squeeze a pane below a readable column.
- **Deviation:** none.

#### DEC-22: The stimulus across a set

- **Resolves:** UI-SPLIT-07
- **Ruling:** Moving between questions of one set, by any route, keeps the stimulus pane as it is, including its scroll position. Moving to a question with a different stimulus, or with none, discards that position; the next stimulus opens at its top. The question pane always opens at its top.
- **Reason:** The student is partway through reading the same exhibit and should not lose the place.
- **Deviation:** none.

#### DEC-23: Tables, logs and code in exhibits

- **Resolves:** UI-SPLIT-08, UI-FRQ-17
- **Ruling:** In stimuli and in Section II sources alike:
  - A table block is a real table: header row in bold, 1 px `#a9a9a9` cell borders, interface face at 14 px, left-aligned cells whose text wraps. A table wider than its pane scrolls sideways inside its own wrapper; the pane and the page never do.
  - A table that carries row numbers shows them in a first column that stays in place while the table scrolls sideways.
  - Log, code and terminal blocks use the code face at 14 px on a 22 px pitch, on the chip grey `#eeeeee`, with 12 px padding. A log block shows each row's number in a gutter at the left, right-aligned in `#767676`. Long rows wrap inside the block, continuation lines aligned under the row's text, and the number stands at the row's first line. Log blocks never scroll sideways.
  - Row numbers are always visible, cannot be switched off, and are never part of a selection, a highlight or copied text.
  - A block's caption sits above it in the interface face at 14 px.
- **Reason:** Row numbers are how prompts and responses point at evidence, so they must neither scroll out of view nor leak into highlights and pasted text.
- **Deviation:** none.

#### DEC-24: Where annotate and the line reader work

- **Resolves:** UI-SPLIT-09, UI-FRQ-15
- **Ruling:** Annotate works on the stem, the text of the choices and the stimulus in Section I, and on the sources (in either view) and the part prompts in Section II. It does not work on the header, footer, question bar, navigator, review page, directions, tab labels, row numbers, the notes box or the response boxes. The line reader (DEC-43) draws its mask on the Section I question view and the Section II working view and nowhere else; text in response boxes is typed and read under it like anything else in the content band.
- **Reason:** The same tools on every piece of exam text, and on nothing the student writes.
- **Deviation:** none.

### Navigator and review page

#### DEC-25: Navigator cell states

- **Resolves:** UI-NAV-08, UI-NAV-09, UI-NAV-07
- **Ruling:**

  | State | Look |
  |---|---|
  | unanswered | As measured: dashed border, blue number, white fill. |
  | answered | Fill `#006abd`, 1 px solid `#006abd` border, white bold number. |
  | current | As measured: marker above the cell and underlined number (white and underlined when also answered). |
  | marked for review | A marker of our own design, 9 px wide and 11 px tall, `#bf2b3f` with a 1 px white outline, centred on the cell's top-right corner so that half of it lies outside the cell. It combines with every other state. |
  | keyboard-focus | The ring around the cell. |

  A cell's accessible name states its number and every state it has, for example "Question 7, answered, marked for review".
- **Reason:** The answered look reuses the accent as a filled-in cell with no new colour, and the corner is the one place a marker covers neither the number nor the current-question marker.
- **Deviation:** none.

#### DEC-26: Closing the navigator

- **Resolves:** UI-NAV-11
- **Ruling:** The navigator closes on its close control, the question pill, its shortcut, Escape, choosing a cell, Go to Review Page, and a press anywhere outside the popup. The outside press only closes the popup; it is not passed to the control under it. Unless a cell or Go to Review Page moved the view, focus returns to the question pill.
- **Reason:** A stray press should dismiss the popup, never change an answer underneath it.
- **Deviation:** none.

#### DEC-27: Navigator size for 60 questions

- **Resolves:** UI-NAV-12
- **Ruling:** The popup stays 492 px wide and its height is 190 px plus 53 px per row of ten: 296 px for two rows (11 to 20 questions) and 508 px for the six rows of 60 questions. Cells are in plain numerical order; sets are not grouped, bracketed or labelled. If the popup would be taller than the content band minus 16 px, the grid alone scrolls inside it, and the title, legend and Go to Review Page stay in view.
- **Reason:** Sixty cells fit the smallest supported window without scrolling, and grouping would add labels the spec does not have.
- **Deviation:** none.

#### DEC-28: Review page

- **Resolves:** UI-REVIEW-02, UI-REVIEW-03, UI-REVIEW-04, UI-REVIEW-05
- **Ruling:** The title `Check Your Work` is centred, in the interface face at 28 px, regular weight. Under it is one centred paragraph of our own: two sentences, at most 30 words, inviting a last check and pointing at unanswered and marked questions. The card is 664 px wide, centred, white, with an 8 px radius, the navigator's shadow and 24 px padding. It holds the heading of DEC-07 in bold at 18 px on the left, the two-entry legend on the right, and the grid. The grid reuses the navigator's cells at the same size and pitch, with every state of DEC-25 except current. Each cell is a button that opens its question in the question view.
- **Reason:** One cell component with one set of states, so the review page and the navigator can never disagree.
- **Deviation:** none.

#### DEC-29: Footer of the review page, and leaving a section

- **Resolves:** UI-REVIEW-06, UI-REVIEW-07, UI-FLOW-32, UI-FOOT-03
- **Ruling:** On both review pages the footer shows the student's name and Back; the question pill is not rendered and its shortcut does nothing (the on-review-page state of UI-FOOT-03). Back returns to the last question of Section I, or to the Section II working view. In practice mode (DEC-35) Next is rendered and enabled, and it opens the early-end dialog; confirming there ends the section. Outside practice mode Next is not rendered. Next never has a disabled state on this page. States of UI-FOOT-03: keyboard-focus is the ring.
- **Reason:** A Next that can never be pressed is a dead control, and the page already is the full grid the pill would open.
- **Deviation:** the enabled Next is the early end of R10 (UI-DEV-02); the reference offers none at standard timing.

### Directions and focus

#### DEC-30: Section intro and directions at section start

- **Resolves:** UI-DIR-06, UI-FLOW-30
- **Ruling:** Section I has an intro screen (state S2), shown once per attempt, before question 1. It uses the exam frame: the header shows `Section I` and the timer reads the full section time without counting; the Directions toggle, the Hide pill and the tool buttons are not rendered. The content band shows the Section I directions (the same text as the directions panel) in a 664 px column. The footer shows the student's name and one blue pill labelled `Start` where Next sits. `Start` opens question 1 and starts the Section I clock. Section II has no intro: Skip Break and Resume Testing Now open the working view directly (R17). The directions panel never opens by itself in either section. It stays available from the Directions toggle throughout both sections, with each section's own text.
- **Reason:** The student reads the rules once off the clock, and R17 forbids any screen between the break and Section II.
- **Deviation:** none; no start screen is documented for the reference either way. This replaces the proposed default of an intro before each section, which R17 rules out for Section II.

#### DEC-31: Closing the directions panel

- **Resolves:** UI-DIR-07
- **Ruling:** The panel closes on Close, the Directions toggle, its shortcut, Escape and a press on the scrim. The scrim press only closes the panel. Header controls stay operable while it is open, and activating one that opens a panel closes it (DEC-04). On closing, focus returns to the Directions toggle.
- **Reason:** The header is not dimmed, so it should work, and every usual way of dismissing an overlay should succeed.
- **Deviation:** none.

#### DEC-32: Focus ring

- **Resolves:** UI-FOCUS-04
- **Ruling:** The ring is 3 px of `#9095d1`, 2 px outside the control, following its corners. It shows when focus arrives from the keyboard and not when a button is pressed with the pointer. Fields that take typing (notes box, response boxes, name field) show it on any focus. Every operable control and every scrollable region can show it, and none suppresses it.
- **Reason:** Keyboard users always see where they are, and pointer users do not get rings left behind on buttons they clicked.
- **Deviation:** none.

#### DEC-33: Hover, pressed and disabled looks

- **Resolves:** UI-FOCUS-05, UI-DLG-10, UI-HEAD-04, UI-QBAR-04, UI-QBAR-06, UI-CHOICE-09, UI-FOOT-04, UI-FOOT-06, UI-NAV-04, UI-NAV-10, UI-DIR-04
- **Ruling:** Every operable control shows the hand pointer. By kind of control:

  | Kind | Controls | Hover | Pressed |
  |---|---|---|---|
  | Text control | Directions toggle, tool buttons, Mark for Review, Undo, Cancel and Delete in the sheet, CLOSE, text links | Label underlined | Label underlined |
  | Menu row | More menu rows | As measured: `#eeeeee` fill, label underlined | Same |
  | Icon button | Eliminator toggle when off, per-choice eliminate button, icon-only close controls, editor toolbar buttons | `#eeeeee` fill | `#e0e0e0` fill |
  | Blue pill | Next, Back, Start, Save, primary dialog pills | `#005da6` fill | `#005190` fill |
  | Yellow pill | Close in the directions panel, Resume Testing, Resume Testing Now, Return to Homepage | `#e0be2c` fill | `#c2a426` fill |
  | Black pill | Question pill | `#333333` fill | `#464646` fill |
  | Outlined pill | Hide and Show, Go to Review Page, secondary dialog pills | `#f5f5f5` fill | `#eeeeee` fill |
  | Grid cell | Navigator and review cells | `#f5f5f5` fill; `#005da6` when answered | `#eeeeee`; `#005190` when answered |

  A disabled pill is filled `#e6e6e6` with a `#767676` label and no hover or pressed change. Dialog buttons use the rows above. Keyboard focus on every control named in the resolved ids is the ring. Back, when present, is the same blue pill as Next, 16 px to its left. Next has no disabled state anywhere: it is either rendered and enabled or not rendered.
- **Reason:** One small table of states, derived from colours the spec already measures, covers every control.
- **Deviation:** none.

### Flow

#### DEC-34: Home and setup screens

- **Resolves:** UI-FLOW-36, UI-FLOW-34
- **Ruling:** Home (S0) and setup (S1) are separate screens of our own design. S0 lists the installed exams, each with a control labelled `Open` that leads to S1 for that exam. Above them S0 lists every unfinished attempt, each with the exam's name, the time it was last active and a control labelled `Resume`; Resume applies the rule of UI-EXT-04 and opens the state it yields. S1 shows the chosen exam, a text field labelled `Name` (at most 60 characters, filled with the last name used), the practice options, `Back` (to S0) and `Begin`. Begin is disabled while the name is blank; it creates the attempt and opens the Section I intro. Which practice options exist, and everything about finished attempts and results, belongs to B3.1.
- **Reason:** An exit that keeps the attempt (DEC-38) needs a visible way back in, and the footer's name needs a place to be typed.
- **Deviation:** UI-DEV-03 (R11): the reference has check-in steps instead.

#### DEC-35: Practice mode

- **Resolves:** UI-FLOW-37
- **Ruling:** Practice mode means the attempt allows an early section end. It is one option on S1 and is on by default; it is fixed when the attempt begins. With it off, no control ends a section early and a section ends only at 0:00. Skip Break is offered in both cases (R17). Any further practice option belongs to B3.1.
- **Reason:** The default serves a student who finishes early, and the off position gives a sitting with reference timing rules.
- **Deviation:** UI-DEV-02 (R10) while the option is on.

#### DEC-36: Break screen controls and the Section II clock

- **Resolves:** UI-BRK-09, UI-BRK-05, UI-BRK-07, UI-FLOW-33
- **Ruling:** The break countdown box stays on screen after the break ends and reads `0:00` until the student resumes. `Skip Break` is an outlined pill, 44 px tall, with a 1 px white border, no fill and a bold white label, directly below the conduct list. At 0:00 it is replaced, in the same position, by `Resume Testing Now`: a pill 44 px tall, filled `#ffd832`, with a bold near-black label. Both open the Section II working view and start its clock at that instant. The app's own list on this screen includes one item saying that the Section II clock starts as soon as either control is used. For the reference we take the first reading of UI-FLOW-33 (its clock starts when the resume control is activated) as the working assumption, so the timing of our resume control is not recorded as a deviation.
- **Reason:** The yellow primary look is kept for the documented control, the skip control takes the slot the resume control will fill so the eye never has to search, and a countdown that vanished would look like a fault.
- **Deviation:** Skip Break is UI-DEV-01 (R17, user constraint 8): the reference has no such control at standard timing.

#### DEC-37: Completion screen

- **Resolves:** UI-END-06, UI-FLOW-35
- **Ruling:** The top strip keeps both links: `Help` at the left opens the help view of DEC-45, and `Homepage` at the right does exactly what the Return to Homepage pill does (save the finished attempt, then open S0). No offline-submission screen and no submit control is built; the completion screen always follows the end of Section II. Its status line states the real storage result in our own words: that the attempt is saved on this device, or, when storage is unavailable, that it could not be saved.
- **Reason:** The strip keeps the screen's recorded structure at no cost, and a line about submission would be false in an app with no server.
- **Deviation:** the reference submits answers over the network and has offline-submission screens (UI-FLOW-08); ours saves locally and says so.

#### DEC-38: Exit the Exam

- **Resolves:** UI-EXT-02, UI-EXT-05
- **Ruling:** Exit the Exam opens a confirmation dialog in the pattern of UI-DLG-08: a title, one or two body lines of our own saying that the attempt is kept and that the section clock keeps running while the student is away, an acknowledgment checkbox with one sentence of our own, and a button row with a secondary pill `Cancel` on the left and a primary pill `Exit the Exam` on the right, disabled until the box is checked. Cancel, the close control and Escape return to the screen beneath. Confirming saves the attempt and opens S0, where the attempt is listed as unfinished (DEC-34). The clock keeps running, and resuming follows UI-EXT-04.
- **Reason:** The running clock is the one consequence the student must knowingly accept, and that is what the checkbox is for.
- **Deviation:** none; what follows the entry in the reference is not documented.

#### DEC-39: Unscheduled break in Section II

- **Resolves:** UI-UBK-11
- **Ruling:** The More menu has the same rows in both sections. Unscheduled Break is available from the Section II working view and review page with the same dialog and the same screen as in Section I. Resume Testing returns to the screen the break was opened from, a review page included, with panes, tabs and scroll positions as they were. If the Section II clock reaches zero on the break screen, the completion screen follows (UI-FLOW-21).
- **Reason:** One menu that behaves the same everywhere is what a student will expect.
- **Deviation:** none.

### Tools

#### DEC-40: Annotate without and with a selection

- **Resolves:** UI-HEAD-09, UI-ANN-01
- **Ruling:** The Annotate button always has its idle, near-black look and is always operable; it has no disabled look. A valid selection is a run of text containing at least one non-space character that lies wholly inside one annotatable piece of content (DEC-24): one stem, one choice, one stimulus, one source or one part prompt.
  - Activated with a valid selection, it draws the highlight in its editing colour and opens the sheet for a new highlight. The highlight is stored only by Save.
  - Activated with a selection that touches a saved highlight, it opens that highlight's sheet for editing and creates nothing. Highlights never overlap.
  - Activated with no selection or an invalid one, it opens nothing and shows one sentence of our own near the button asking the student to select text first. The sentence is announced to assistive technology and goes away after 4 seconds or at the next selection.
  This inactive behaviour is our own decision, as disposition E-1 for #20 requires. States: no-selection and needs-selection are the third case; selection is the first; keyboard-focus is the ring.
- **Reason:** The captures show the button near-black with nothing selected, and a control that explains itself is kinder than one that silently does nothing.
- **Deviation:** none.

#### DEC-41: Annotation sheet: closing, reopening, deleting

- **Resolves:** UI-ANN-16, UI-ANN-19, UI-ANN-24
- **Ruling:** CLOSE and Escape behave as Cancel. For a new highlight they remove it and store nothing; for a saved highlight they discard unsaved changes to its note, colour and underline. A saved highlight is a focusable control in reading order: a click, Enter or Space on it opens its sheet for editing, and hovering does nothing beyond showing the hand pointer. The sheet for a saved highlight carries a text control labelled `Delete`, in the style of Cancel, in the Save and Cancel row with its right edge on the notes box's right edge. It is not shown for a new highlight. Delete removes the highlight and its note at once, without confirmation, and closes the sheet. A note holds at most 250 characters and the notes box accepts no more.
- **Reason:** Only Save saves, which is easy to predict, and a sheet that opened on hover would spring up under a pointer that was only passing.
- **Deviation:** none.

#### DEC-42: Highlight colours and underline

- **Resolves:** UI-ANN-15, UI-ANN-23, UI-ANN-25, UI-ANN-26
- **Ruling:** There are three highlight colours and one underline style.

  | Colour | Resting fill | Fill while its sheet is open |
  |---|---|---|
  | Yellow (default) | `#fae698` (UI-ANN-12) | `#fbcb38` (UI-ANN-13) |
  | Blue (ours) | `#c2e2f9` | `#7fc4f2` |
  | Pink (ours) | `#f8c9dc` | `#f291b8` |

  A resting highlight is filled with its resting colour and has a 1 px line along its lower edge in the colour of its open state. Activating the Colour swatch opens a small popover with the three colours as a radio group; choosing one sets the colour and closes the popover. The Underline button is a toggle that reports whether it is pressed: off is the measured look; on is a `#1c1c1c` fill with a white glyph. An underlined highlight carries a 2 px solid `#1c1c1c` underline instead of the 1 px line. Keyboard focus on both controls is the ring.
- **Reason:** Changing colour is a documented function, so there must be more than one, and three light fills keep text readable and stay distinct from the marked-question red.
- **Deviation:** none.

#### DEC-43: Line reader

- **Resolves:** UI-LNR-03, UI-LNR-04, UI-LNR-01
- **Ruling:** While on, a mask of black at 30% opacity covers the content band except for a clear horizontal slot 66 px tall (three lines of the reading pitch) across the band's full width. The slot's centre follows the pointer's vertical position within the band; before the pointer has moved it is centred in the band. With focus outside any field that takes typing and outside any control that itself uses the arrow keys, Up and Down move the slot by 22 px; at the band's edge the key is left alone and scrolls as usual. The mask never catches the pointer: everything under it stays operable, and panels and dialogs are drawn above it. It is drawn only where DEC-24 says. The setting starts off, stays as set across questions and both sections, and is kept with the attempt. Besides the shortcut it has a visible switch (DEC-44).
- **Reason:** Three lines keep a wrapped sentence together where a one-line slot would cut it, and a mask that passes clicks through never gets in the way of answering.
- **Deviation:** none.

#### DEC-44: Assistive Technology row

- **Resolves:** UI-MORE-08
- **Ruling:** The More menu keeps all five rows in the recorded order. Assistive Technology opens a modal panel of our own with that title, in the look of the confirmation dialog without a checkbox. It holds a switch labelled `Line Reader` that turns the line reader on and off, one line of our own giving the zoom keys, one sentence of our own saying that no other accommodation tools are part of this practice app, and a pill labelled `Close`. Escape also closes it, and focus returns to the More button.
- **Reason:** The menu keeps its recorded shape, the row is neither dead nor misleading, and the line reader gains the visible control that decision record 0002 requires of every shortcut action.
- **Deviation:** the reference row opens accommodation tools; ours opens the two view aids we build and says nothing else is built.

#### DEC-45: Help and shortcut-list views

- **Resolves:** UI-MORE-11
- **Ruling:** Help and Shortcuts each open a modal panel over the dialog scrim: 900 px wide, at most 80% of the viewport height, with a title row (`Help`, `Shortcuts`), an icon-only close control with the accessible name `Close`, and a body that scrolls. Each closes on its close control, on Escape and on its own shortcut, which toggles it. Closing returns to the screen beneath with every state and both clocks unchanged, and returns focus to where it was. The shortcut list shows the column for the operating system in use, each action with its primary chord and its fallback chord (DEC-46), and omits the actions that are not built.
- **Reason:** These are reference material to glance at and leave, so every usual way out works and nothing underneath changes.
- **Deviation:** none.

### Keyboard

#### DEC-46: Fallback bindings

- **Resolves:** UI-KEY-19
- **Ruling:** Every chord in the spec's table stays bound. In addition, each action whose chord a desktop, a keyboard layout or a browser may take before the page sees it has one fallback chord, and the app answers to both. The fallback family is Alt+Shift plus a key on Windows and Linux, and Ctrl+Shift plus the same key on Mac. Fallbacks are matched by physical key, with exactly those modifiers, under the same conditions as the primary chord.

  | Action | Id | Fallback key |
  |---|---|---|
  | Previous question | UI-KEY-01 | B |
  | Next question | UI-KEY-01 | X |
  | Next region / previous region | UI-KEY-02 | Period / Comma |
  | Question menu | UI-KEY-03 | G |
  | Directions | UI-KEY-04 | D |
  | Timer: hide, show, close the message | UI-KEY-05 | T |
  | Mark for review | UI-KEY-06 | V |
  | Annotate | UI-KEY-07 | A |
  | Eliminator mode | UI-KEY-08 | O |
  | Eliminate or restore choice A to D | UI-KEY-09 | 1 to 4 |
  | Line reader | UI-KEY-11 | L |
  | Shortcut list | UI-KEY-13 | K |
  | Help | UI-KEY-13 | H |
  | Editor: superscript / subscript | UI-KEY-15 | U / S |
  | Editor: focus the toolbar | UI-KEY-18 | F |

  Selecting a choice (UI-KEY-10) and the other editor chords have no fallback: nothing is known to take them. Zoom keys belong to the webview (DEC-02) and the app binds none. Every action in the table also has a visible control.
- **Reason:** Decision record 0002 section 5 lists chords no app can count on (desktop grabs of Ctrl+Alt chords, AltGr layouts, F6 behind Fn), and F1, F6, Ctrl+L, Ctrl+H and the zoom keys are a browser's own; one uniform family is easier to learn than a different rescue for each.
- **Deviation:** the fallback chords are additions; the reference is a native shell and documents only the primary chords.

#### DEC-47: Insert-symbols chord

- **Resolves:** UI-KEY-17
- **Ruling:** The special-character picker opens on Ctrl+Shift+Slash on Windows and Linux and on Cmd+Shift+Slash on Mac, as listed. On Mac it also opens on Ctrl+Shift+Slash.
- **Reason:** The Command form is the natural equivalent, but macOS can claim that chord for a Help menu, so the listed Windows form is accepted there as well.
- **Deviation:** none.

#### DEC-48: Cut, copy and paste

- **Resolves:** UI-KEY-21
- **Ruling:** The platform's own clipboard keys work in the response boxes through the text control's native editing: Ctrl+X, Ctrl+C and Ctrl+V on Windows and Linux, Cmd+X, Cmd+C and Cmd+V on Mac. The app adds no binding of its own for them. The three toolbar buttons perform the same operations on the current selection. Where the webview does not let a page read the clipboard, the Paste button inserts nothing and shows one sentence of our own asking the student to use the keyboard chord. Pasted content keeps only what the editor supports: paragraphs and the five text styles. Copying from sources and prompts into a response is allowed.
- **Reason:** Native clipboard keys are what every student already knows, and reimplementing them could only make them worse.
- **Deviation:** none.

### Section II

#### DEC-49: Section II working view

- **Resolves:** UI-FRQ-12, UI-FRQ-13, UI-FRQ-14, UI-FRQ-16
- **Ruling:** The working view uses the exam frame (header, content band, footer) with a split content band.
  - **Left pane: sources.** A tab strip, 40 px tall, is fixed at the top of the pane. Its first tab is `All Sources`; then comes one tab per source in package order, labelled with the source's number and title (for example "1 Firewall rules"), cut with an ellipsis after 24 characters. Below the strip the selected view scrolls. A source's own tab shows that source alone; `All Sources` shows every source in order, each under a heading "Source N: title" and separated by 32 px and a hairline rule. Blocks render as DEC-23 rules, so row numbers are always visible. Source content uses the pane's full width less 32 px padding each side; paragraphs of prose are held to 664 px.
  - **Tab behaviour.** Exactly one tab is selected, and `All Sources` is selected when the view first opens. A click selects a tab. With focus in the strip, Left and Right move to the neighbouring tab and select it, and Home and End go to the first and last. A strip too narrow for its tabs scrolls sideways and keeps the selected tab in view. Each view keeps its own scroll position while the working view is open, including across the review page and an unscheduled break. After an exit and return the view opens on `All Sources` at the top.
  - **Right pane: prompt and responses.** A column whose width follows DEC-12, centred in the pane. Top to bottom: the question bar of DEC-51 with its separator; any lead-in the question has; then the lettered parts in order. Each part has a bold heading `Part A` (with its own letter); its prompt, with any sub-parts labelled as the package labels them; a caption row with `Part A response` in bold at the left and the autosave caption at the right; the row of twelve formatting controls; and one response box.
  - **Response boxes.** One per lettered part, five on every exam (A to E, `specs/exam-format.md`), and no other: sub-parts share their letter's box, and the student labels them inside it. A box is at least 132 px tall (six lines), grows with its text and never scrolls inside itself. Its text is the reading face at 16 px on a 22 px pitch. Its accessible name is its caption label. The toolbar is one stop in the Tab order, with the arrow keys moving inside it; Tab from a box moves on and does not indent. A box accepts at most 20,000 characters; at the limit further typing is refused and one line of our own under the box says the limit is reached.
  - **Scrolling.** The two panes scroll independently; the content band and the page do not scroll.
  - **Divider.** The divider of DEC-21: it starts at 50%, can be dragged so the left pane takes between 30% and 70% of the content band, and its ratio is kept for the section.
- **Alternatives considered:**
  - *One shared response box for the whole question.* It lost because the student would have to type the part letters and could bury or forget a part; one labelled box per part shows at a glance which parts are still empty and ties each response to its prompt. A box per sub-part lost the other way: it multiplies boxes and toolbars and fixes a structure that varies from exam to exam.
  - *One scrolling list of sources with no tabs.* It lost because moving between a firewall table and a log far below it means scrolling past everything between, on every look. Tabs alone lost too: a student who never notices the strip would see one source and miss the rest. Tabs plus an all-sources view, opened first, gives both.
  - *A single scrolling column, or top-level tabs for sources and responses.* Both lost because the student could not see the evidence while writing about it.
  - *An accordion with one source open.* It lost because comparing two sources means opening and closing them in turn.
  - *A fixed divider.* It lost because a nine-column table and a long response want different splits at different moments.
- **Reason:** The evidence stays in view while the student writes, every part has an obvious place for its response, and each source is one click away.
- **Deviation:** none; the reference's Section II arrangement is not documented.

#### DEC-50: Section II footer, navigator and review page

- **Resolves:** UI-FRQ-21, UI-FLOW-18, UI-FLOW-31
- **Ruling:** Section II is one question in the same shell as Section I, and the shell's rules apply to it unchanged.
  - **Footer of the working view.** The student's name; the question pill reading `Question 1 of 1`; Next. There is no Back, because this is the section's first question.
  - **Navigator.** The pill opens the navigator with the heading `Section II Questions`, the legend, one cell numbered 1 and Go to Review Page.
  - **Moving between parts.** All parts are on the one page, reached by scrolling the right pane or by the Tab key from box to box. There is no parts menu and no per-part paging.
  - **Review page (S9).** It exists. Next, or Go to Review Page, opens it; this is an ordinary move that does not end the section. It is the review page of DEC-28 with one cell. The cell counts as answered when every lettered part has a response containing at least one non-space character. Under the grid one line of our own names the parts whose response is empty (for example the letters B and D), or says that every part has a response. The cell and Back return to the working view as it was left.
  - **Ending early.** In practice mode, Next on the review page opens the early-end dialog, and confirming opens the completion screen (DEC-29). The working view itself has no early-end control. At 0:00 the section ends from either screen.
- **Alternatives considered:** A parts menu in the footer lost because, with every part on one scrolling page, it needs an invented notion of the current part and new labels. No review page, with an end control in the working view's footer, lost because an end control would sit one stray click from the response boxes and each section would end in a different way.
- **Reason:** The student operates both sections the same way, and no control is invented where a certified shell rule already gives an answer.
- **Deviation:** the early end from the review page is UI-DEV-02 (R10).

#### DEC-51: Mark for review in Section II

- **Resolves:** UI-MRK-04
- **Ruling:** The right pane's question bar is the Section I bar without the eliminator toggle: the number box reading 1 and Mark for Review. The mark applies to the whole question, works as in Section I (control, shortcut, look) and shows on the navigator cell and the review-page cell. Parts cannot be marked one by one.
- **Reason:** It is the same bar the student has used for sixty questions, and the mark costs nothing to keep.
- **Deviation:** none.

#### DEC-52: Response editor: count, spell-check, code style

- **Resolves:** UI-FRQ-10, UI-FRQ-11, UI-FRQ-20
- **Ruling:** No word or character count is shown. Spell-check, autocorrect and automatic capitalisation are switched off in every response box. The toolbar has exactly the twelve documented functions in the documented order, with no code-style or monospace toggle; commands are typed in the response's one face.
- **Reason:** The documented editor has twelve functions and applies no automatic correction, and practising with help the exam does not give would mislead.
- **Deviation:** none.

#### DEC-53: Autosave

- **Resolves:** UI-FRQ-19
- **Ruling:** Every change in a response box reaches the attempt's state at once. It is written to storage within the coalescing window of decision record 0001 section 5, and immediately when the box loses focus, the screen changes or the section ends. The caption above the toolbar is the only save indicator in normal operation: one short sentence of our own that does not change while saving works. When storage reports a failed or unavailable write, the caption is replaced by one sentence of our own, in `#c0213e`, saying the response is not being saved; the usual caption returns when a write succeeds. No save control exists.
- **Reason:** The student should never have to think about saving unless it is failing, and then must be told.
- **Deviation:** none.

## Measurement overrides

Values the rulings above supply to the requirement records, in the form `app/README.md` describes. Colours follow the records' own convention: a hex string with a per-channel tolerance. UI-FRAME-04 is superseded for assertions against the page only: its 104 px is a fact about the capture and stays in the record.

~~~yaml requirements
- {decision: DEC-01, id: UI-FRAME-06, property: height, value: 84, tolerance: 2}
- {decision: DEC-01, id: UI-FRAME-04, property: y, value: 84, tolerance: 2}
- {decision: DEC-11, id: UI-TIMER-18, property: max-width, value: 320, tolerance: 0}
- {decision: DEC-13, id: UI-CHOICE-06, property: border-top-width, value: 2, tolerance: 0}
- {decision: DEC-14, id: UI-CHOICE-07, property: background-color, value: "#f5f5f5", unit: hex-rgb, tolerance: 3}
- {decision: DEC-21, id: UI-SPLIT-04, property: width, value: 12, tolerance: 0}
- {decision: DEC-25, id: UI-NAV-08, property: width, value: 9, tolerance: 1}
- {decision: DEC-25, id: UI-NAV-09, property: background-color, value: "#006abd", unit: hex-rgb, tolerance: 4}
- {decision: DEC-27, id: UI-NAV-12, property: height, value: 508, tolerance: 6}
- {decision: DEC-28, id: UI-REVIEW-02, property: font-size, value: 28, tolerance: 1}
- {decision: DEC-36, id: UI-BRK-05, property: height, value: 44, tolerance: 3}
- {decision: DEC-36, id: UI-BRK-07, property: height, value: 44, tolerance: 3}
- {decision: DEC-43, id: UI-LNR-03, property: height, value: 66, tolerance: 1}
~~~

## Deviations

Every place where the app departs from a known fact about the reference app.

| Deviation | Ruling | Behind it |
|---|---|---|
| The break screen offers Skip Break, which starts Section II at once. | R17, DEC-36 | User constraint 8; UI-DEV-01 |
| In practice mode a section can be ended early through the confirmation dialog, from either review page. | R10, DEC-29, DEC-35, DEC-50 | UI-DEV-02 |
| No check-in, room code or start code; our own home and setup screens. | R11, DEC-34 | UI-DEV-03 |
| No Reference button, no calculator. | DEC-06 | The exam specifies neither |
| The completion screen reports a local save; nothing is submitted and no offline-submission screen exists. | DEC-37 | The app has no server |
| Assistive Technology opens our own panel with the line reader switch and the zoom keys. | DEC-44 | No accommodation features are built |
| A fallback chord exists beside each primary chord that a desktop, layout or browser may take. | DEC-46 | The app runs in a webview and a browser, not a native shell |
