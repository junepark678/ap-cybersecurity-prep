# Exam shell and Section I (multiple choice): functional UI spec

Clean functional specification of the screen a student sees while answering
multiple-choice questions: the global frame, the header, the timer, the
question column, the answer choices, the split layout for questions that share
a stimulus, the footer, the question navigator, the review page, the
directions panel and keyboard focus. It describes layout, behaviour and
operation in our own words, with measured sizes and colours as facts.

The authoritative, machine-checked values live in `requirements-shell.yaml`
(validated by `requirements-shell.schema.json`). This file explains them in
reading order and carries the Unknowns section. Requirement ids (`UI-<AREA>-nn`)
are used throughout; where this file and the YAML differ, the YAML wins.

Out of scope here: flow screens (sign-in, check-in, start code, breaks, end
screens), the tools' own panels (reference sheet, annotation sheet, more-menu
rows, line reader) and Section II. Those belong to the flow and tools specs.

## How to read the requirements

- **Reference viewport (stated once).** A desktop window of 1909 by 951 px at
  device scale 1. Other captures in the family differ by up to 12 px. The
  capture includes an operating-system title strip along the top whose height
  is not measured. Every `measured` requirement uses this frame (its
  `viewport` field refers to it). Unless a requirement says otherwise, sizes
  and offsets have a tolerance of 2 px and colours 6 per channel.
- **Basis.** `measured`: read from an official capture. `documented`: stated in
  official published material. `unverified`: seen only in third-party work or
  remembered, never used as authority for a value. `unknown`: not found.
- **Capture ids** (CAP-...) and document ids (DOC-...) in the `source` field
  describe the origin generically; the sources table at the top of the YAML
  lists them. No file paths into reference material are recorded.
- **Labels.** Text that a user operates (button and control names) is recorded
  as the label to use. Any longer on-screen text (directions, guidance
  paragraphs, alert messages) is described by purpose and length only and is
  marked "write our own".
- **Artwork.** Icons are described by function only. Our own drawings are
  required. No logos, wordmarks or illustrations of the reference
  may be used.
- **Colours** are single values, each given with the element it applies to.

## 1. Global frame (UI-FRAME)

Three horizontal bands: a header, a content band and a footer (UI-FRAME-01).
The page is plain white, edge to edge (UI-FRAME-02). Header and footer are
fixed; only the content band scrolls (UI-FRAME-05). Overlays differ in what
they leave in view: the navigator popup and the directions panel leave header
and footer visible (the directions dim covers the footer, not the header); the
annotation sheet is full width and covers the footer; the reference panel
covers the right part of the footer. The footer, measured from
the top of its separator, is 75 px tall (UI-FRAME-03). The reference capture
puts the header separator 104 px from its top, but that number includes an
operating-system title strip that a web page does not have (UI-FRAME-04, open
item UI-FRAME-06), so header zones are located relative to the separator.

A small device-status readout (percentage and battery glyph, about 10 px) sits
in the extreme top-right corner; the rebuild may omit it or draw its own
(UI-FRAME-07). Zoom in, out and reset exists from the keyboard
(UI-FRAME-08).

## 2. Typography roles (UI-TYPE)

Three roles: an interface face (header, bar, buttons, navigator, names), a
reading face (stems, answer text, directions) and a code face (inline code
chips, code answers). Open-licensed matches: Roboto for the interface face and
Noto Serif for the reading face (UI-TYPE-01, UI-TYPE-02); both are visual
identifications, not measured. The code face is not identifiable
(UI-TYPE-03); a light grey chip (#eeeeee) sits behind code runs (UI-TYPE-04).
Primary text is near-black, #1c1c1c (UI-TYPE-05).

Measured glyph scale: section title cap height 13 px (about 18 px type,
UI-TYPE-06); timer digits 16 px tall (about 22 px, UI-TYPE-07); the directions
toggle 10 px capital height (UI-TYPE-08); stem line pitch 22 px at about 16 px
type (UI-TYPE-09); footer name capital height 14 px (UI-TYPE-10).

## 3. Header (UI-HEAD)

Three zones across the full width (UI-HEAD-01).

- **Left.** The section title (the label pattern is "Section I",
  UI-HEAD-03) starts 32 px from the left edge; the Directions control sits
  below it (UI-HEAD-04). Title and timer digits share a centre line 56 px above
  the separator; the Directions and Hide controls share one 22 to 24 px above
  it (UI-HEAD-02).
- **Centre.** The timer digits with the Hide pill beneath
  (UI-HEAD-05, UI-HEAD-06). The centre axis is that of the question column.
- **Right.** Tool buttons, each an icon over a label, left to right
  Reference, Annotate, More (UI-HEAD-07 to UI-HEAD-10). The open Reference
  tool and the open More menu show a 2 px dark underline beneath the label; in
  the captured frame with the annotation sheet open, Annotate reads mid-grey
  and has no underline (UI-HEAD-09). Whether the Reference button belongs to
  this exam at all is unknown (UI-HEAD-13).

Controls and what they do:

| Control | Label | Activation |
|---|---|---|
| Directions toggle | Directions (chevron down, up when open) | Opens or closes the directions panel (UI-HEAD-04) |
| Hide pill | Hide (reads Show while hidden, unverified) | Hides or shows the timer digits; never affects the clock (UI-HEAD-06) |
| Reference | Reference | Opens or closes the reference panel (UI-HEAD-08) |
| Annotate | Annotate | Highlights the selection and opens the annotation sheet (UI-HEAD-09) |
| More | More | Opens a dropdown under the button; its rows are specified in A1.6 (UI-HEAD-10) |

Shortcuts for these controls are recorded in the YAML.

## 4. Timer (UI-TIMER)

One clock per section, counting down from the start of the section, per
student (UI-TIMER-01). The digits are minutes and seconds; how a value over an
hour is written is open (UI-TIMER-02). Digits are near-black (UI-TIMER-03) and
turn red when five minutes remain (UI-TIMER-04; the red is about #c0213e,
UI-TIMER-05). From five minutes on the clock cannot be hidden and a
dismissible message appears (UI-TIMER-06); its text and placement are open
(UI-TIMER-07, write our own). Hiding does not pause (UI-TIMER-08). A pause
control exists only for accommodations and is omitted (UI-TIMER-09).

## 5. Single-column question (UI-QCOL, UI-QBAR, UI-CHOICE)

A fixed 664 px column centred on the page axis (UI-QCOL-01), 56 px below the
header separator (UI-QCOL-02). Order: question bar, bar separator, stem,
choices (UI-QCOL-03), with 19 px under the bar separator to the first stem
line and 21 px from the last stem line to the first choice (UI-QCOL-03,
UI-QCOL-04). The stem sits at the line pitch and size above (UI-QCOL-05).

**Question bar** (UI-QBAR-01): 664 by 30 px, light grey (#eeeeee,
UI-QBAR-02).

- Number box: 26 by 30 px, near-black, bold white numeral (UI-QBAR-03).
- Mark for Review: own-design icon plus label. Marked shows the icon filled
  red (about #ab2335) and a bold label; the question then appears marked
  in the navigator and on the review page (UI-QBAR-04, UI-QBAR-05).
- Option Eliminator toggle: a 28 by 26 px square icon button at the right end,
  9 px inset, own-design icon (function: eliminate choices). Off: thin dark-grey
  border and white interior. On: solid blue-violet (about #4356a6) with a white icon
  (UI-QBAR-06). Elimination is remembered per question (UI-QBAR-07).
- Answers are saved on the device as they change (UI-QBAR-08). When marks are
  written and how long they last are unverified (UI-QBAR-10).

**Answer choices** (UI-CHOICE-01): full-width boxes, 664 by 49 px, 1 px border
(#464646), white fill, 8 px radius (UI-CHOICE-02, UI-CHOICE-03), 15 px apart
(UI-CHOICE-04). Each has a 24 px circular letter badge 13 px from the left edge
and the answer text 58 px from the left edge (UI-CHOICE-05). Choice text uses
the reading face, or the code face on a chip for code (UI-CHOICE-12).
Activating a choice selects it and clears the previous one. The selected
appearance, hover, clear-by-second-click, multi-select and interaction with
eliminated choices are unknown (UI-CHOICE-06 to UI-CHOICE-08,
UI-CHOICE-10, UI-CHOICE-11). Any selected, hover or pressed look is our own
design, with no value taken from a capture.

**Elimination mode** (UI-CHOICE-09): while on, each row has a control outside
the box on the right. Not eliminated: an own-design eliminate icon button.
Eliminated: border, badge and text turn light grey (about #bfbcbc), a thin
near-black line crosses the row and the right control becomes the underlined
text Undo, which restores the choice. The effect of eliminating or restoring on
the selected answer is unverified (UI-ELM-04).

## 6. Split layout with a stimulus (UI-SPLIT)

Question sets of 2, 3 or 4 share one stimulus (UI-SPLIT-01), so a layout with
a stimulus pane beside the question pane is required for them. Nothing about
it is measured. The remembered arrangement is stimulus left, question right
(UI-SPLIT-02), with independent scrolling (UI-SPLIT-05) and the stimulus held
steady across the set (UI-SPLIT-07). Proportions, divider look and
draggability are open (UI-SPLIT-03, UI-SPLIT-04, UI-SPLIT-06,
UI-SPLIT-08, UI-SPLIT-09). In the question pane everything is as in section 5.

## 7. Footer (UI-FOOT)

Three zones whose centre line is 38 px below the footer separator (UI-FOOT-01).

| Zone | Control | Label | Activation |
|---|---|---|---|
| Left | Student name field | none; the student's name, supplied at run time | none; identifies the student on every screen (UI-FOOT-02) |
| Centre | Question pill | Question N of M with a chevron | Opens or closes the navigator (UI-FOOT-03) |
| Right | Next | Next | Next question; from the last question goes to the review page (UI-FOOT-04, UI-FOOT-05) |
| Right, left of Next | Back | Back | Previous question; absent on question 1 (UI-FOOT-06) |

The question pill is black, 154 by 37 px, and centred on the page axis
(UI-FOOT-03, UI-FOOT-07); its chevron points up when the navigator is closed
and down when open. Next is a solid blue (#006abd) 76 by 38 px pill with its
right edge 43 px from the window edge. Movement between questions inside the
section is free until the clock ends (UI-FOOT-08).

## 8. Question navigator (UI-NAV)

Opens above the question pill, centred, a few pixels (4 px) above the footer
separator, with a caret toward the pill (UI-NAV-01). White, about 492 by 296 px for 17 questions,
radius about 8 px, soft shadow (UI-NAV-02). Rows from top to bottom:

1. Title "Section I Questions" and an icon-only Close at the right (UI-NAV-03,
   UI-NAV-04).
2. A legend row of three entries, each an own-design icon with a short caption
   of our own, standing for the open question, a question with no answer and a
   marked question (UI-NAV-06). The captions are static explanatory text, not
   operating labels, and are not recorded. Hairline dividers frame the row
   (UI-NAV-05).
3. A grid of numbered cells, ten per row (UI-NAV-07): 29 by 29 px, dashed 1 px
   border, bold blue number. The open question is marked by an own-design marker above the
   cell and an underlined number. A marked cell shows a red in-cell
   indicator: the red is measured on the legend icon (13 by 15 px, about
   #bf2b3f, UI-NAV-13), while the indicator's own size and placement are our
   design, chosen in A1.9 (UI-NAV-08). The answered look is unknown (UI-NAV-09).
4. A pill labelled Go to Review Page (UI-NAV-10).

Choosing a cell jumps to that question and closes the popup; the close
control and outside presses close it (UI-NAV-11). Behaviour with 60
questions and set grouping is open (UI-NAV-12).

## 9. Review page (UI-REVIEW)

Reached by Next on the last question or by Go to Review Page; header and
footer stay (UI-REVIEW-01). A centred title "Check Your Work" (UI-REVIEW-02),
a short guidance paragraph (purpose and length only; write our own,
UI-REVIEW-03), then a white rounded card holding a heading, a legend of two
entries (captions of our own, as in UI-NAV-06) and the full question grid
(UI-REVIEW-04). Each cell
opens its question (UI-REVIEW-05). What the Next control does for a
standard-time student, and the footer pill's presence, are open
(UI-REVIEW-06, UI-REVIEW-07). The rules for leaving a timed section belong to
the flow spec.

## 10. Directions panel (UI-DIR)

A white panel 862 by 593 px drops from the Directions control, its left edge 38
px from the window edge, with an upward caret (UI-DIR-01). While it is open
the content band and footer are dimmed to about #b3b3b3 (UI-DIR-02); the header
is not dimmed. The body is a bold two-line lead paragraph plus five body
blocks (one, one, one, three and three lines) set in the reading face at about
16 px on a 24 px line pitch (UI-DIR-03, write our own). The scrolling text
area carries the focus ring (UI-DIR-05). A yellow pill labelled Close (about #ffd832, 84 by 39 px) at the bottom right closes the
panel (UI-DIR-04). Whether a directions screen precedes the first question, and
how the panel can be dismissed, are unknown (UI-DIR-06, UI-DIR-07).

## 11. Focus indication (UI-FOCUS)

A 3 px purple-blue outline with a small radius around the focused control or
region. Over the undimmed page it reads about #9095d1, which is the ring colour
(UI-FOCUS-01); seen through the directions scrim it reads about #6a6fab, its
dimmed appearance and not a second tint (UI-FOCUS-02). F6 and Shift+F6 cycle between header, content and footer
(UI-FOCUS-03). Whether the ring shows for pointer presses (UI-FOCUS-04) and
hover appearances (UI-FOCUS-05) are unknown.

## 12. Decorative separator (UI-SEP)

A decorative multicolour dashed separator, 2 px thick, spans the full width of
its container in three places: directly under the header, directly above the
footer and along the bottom of the question bar. Its function is to mark the
edge between those regions (UI-SEP-01). Under project ruling R2 the app draws
its own multicolour dashed separator, with its own colour sequence and its
own dash rhythm, in the same places and with the same function; the reference's
colours and rhythm are intentionally not recorded here (UI-SEP-02).

## Unknowns

Every requirement whose basis is `unknown` or `unverified`, with the options
known. The first table is requirement-level; the second lists individual states
inside otherwise measured controls.

| Id | Basis | Item | Options |
|---|---|---|---|
| UI-FRAME-06 | unknown | OS title-strip height and device scale of the captures | Header 84 px + separator, or 104 px + separator |
| UI-FRAME-09 | unknown | Zoom limits; whether header and footer scale | All scale 50 to 300 percent; or content band only |
| UI-TYPE-01 | unverified | Interface face identification | Roboto; Inter |
| UI-TYPE-02 | unverified | Reading face identification | Noto Serif; Source Serif 4 |
| UI-TYPE-03 | unknown | Code face | Roboto Mono; Noto Sans Mono; DejaVu Sans Mono |
| UI-HEAD-11 | unverified | Only one tool open at a time | Single-open; or reference and annotate together |
| UI-HEAD-12 | unknown | Annotate button label on this exam | Annotate; Highlights and Notes |
| UI-HEAD-13 | unknown | Whether Reference (and a calculator) exist for this exam | Omit both; or show Reference with own content |
| UI-TIMER-02 | unknown | Digit format over 60 minutes | 80:00; or 1:20:00 |
| UI-TIMER-07 | unknown | Five-minute message text, position, styling | Toast under the timer; or modal banner |
| UI-TIMER-08 | unverified | Hide does not pause | Cosmetic only |
| UI-QCOL-06 | unverified | Whether the question bar scrolls away | Scrolls with content; or sticky |
| UI-QCOL-07 | unknown | Column behaviour under 664 px plus margins | Shrink with 32 px padding; or horizontal scroll |
| UI-QBAR-07 | unverified | Whether eliminator mode is global or per question | Global mode, per-question marks; or per question |
| UI-QBAR-10 | unverified | When marks are written; whether they carry into the next section | Written at once and cleared at the next section; or kept for the attempt |
| UI-CHOICE-06 | unknown | Selected-choice appearance (own design, no captured value) | Heavier accent-blue border and filled badge; tinted box; dark badge |
| UI-CHOICE-07 | unknown | Choice hover and pressed (own design) | None; very light grey fill; darker border |
| UI-CHOICE-08 | unknown | Second press on the selected choice | Clears; or nothing |
| UI-CHOICE-10 | unknown | Selecting an eliminated choice or eliminating the selected one | Restore and clear; or refuse |
| UI-CHOICE-11 | unknown | Two-answer questions and their look | Single-select only; or same boxes with a count prompt |
| UI-SPLIT-02 | unverified | Stimulus left, question right | As stated; or stacked on narrow windows |
| UI-SPLIT-03 | unknown | Pane proportions (own design) | Equal halves; or a wider stimulus pane |
| UI-SPLIT-04 | unknown | Split-pane divider look and draggability | Fixed thin neutral rule; or draggable with grip (unverified, third-party) |
| UI-SPLIT-05 | unverified | Independent pane scrolling | Independent; or whole band |
| UI-SPLIT-06 | unknown | Whether the question bar spans both panes | Question pane only; or both |
| UI-SPLIT-07 | unverified | Stimulus stays across a set | Same, scroll kept; or reset |
| UI-SPLIT-08 | unknown | Rendering of tables and logs in the stimulus | Bordered tables; logs in code face with line numbers |
| UI-SPLIT-09 | unverified | Annotation works on the stimulus | Both panes; or question only |
| UI-NAV-08 | unknown | In-cell marker size and placement (own design) | Lower-left corner; centred on the lower edge; or in the current-question marker position above the cell |
| UI-NAV-09 | unknown | Navigator answered-cell colour (own design) | Solid #006abd; or an own dark indigo |
| UI-NAV-11 | unverified | Outside press closes the popup | Both; or close control and pill only |
| UI-NAV-12 | unknown | Popup growth for 60 questions; set grouping | Grow per row; or scroll; or label sets |
| UI-REVIEW-02 | unverified | Title size and weight | 28 px regular; or 24 px medium |
| UI-REVIEW-03 | unknown | Review-page guidance text | Own one or two sentences |
| UI-REVIEW-04 | unverified | Card layout details | Reuse navigator cells; or larger cells |
| UI-REVIEW-05 | unverified | Cell behaviour on the review page | Buttons that open the question |
| UI-REVIEW-06 | unknown | Next on the review page for standard time | Hidden; disabled; or enabled with confirmation in practice mode |
| UI-REVIEW-07 | unverified | Footer pill on the review page | Hidden; or shown |
| UI-DIR-06 | unknown | Whether a directions screen precedes question 1 | Full screen with a primary button; panel opens itself; nothing opens |
| UI-DIR-07 | unknown | How the panel is dismissed; whether header stays operable | Close and toggle only; or scrim and Escape too |
| UI-FOCUS-04 | unknown | Ring on pointer press | Focus-visible only; or any focus |
| UI-FOCUS-05 | unknown | Hover appearance across controls | #eeeeee fill and underline; or no change |

State-level unknowns inside measured controls (appearance or behaviour of that
state is not captured, options as in the matching requirement above where one
exists, otherwise use the ring of UI-FOCUS-01 and no hover change):

| Requirement | States |
|---|---|
| UI-HEAD-04 | hover, keyboard-focus (unverified) |
| UI-HEAD-06 | timer-hidden (unverified), after-five-minutes, keyboard-focus (unverified) |
| UI-HEAD-08 | keyboard-focus (unverified) |
| UI-HEAD-09 | needs-selection |
| UI-QBAR-04 | hover, keyboard-focus (unverified) |
| UI-QBAR-06 | keyboard-focus |
| UI-CHOICE-01 | selected, hover, keyboard-focus |
| UI-CHOICE-09 | keyboard-focus |
| UI-FOOT-03 | keyboard-focus, on-review-page |
| UI-FOOT-04 | disabled, keyboard-focus |
| UI-FOOT-06 | present (unverified) |
| UI-NAV-04 | keyboard-focus |
| UI-NAV-07 | answered, marked-for-review (unverified), keyboard-focus |
| UI-NAV-10 | keyboard-focus, hover |
| UI-REVIEW-05 | unanswered (unverified), answered, marked-for-review (unverified) |
| UI-REVIEW-06 | standard-time, practice-mode |
| UI-DIR-04 | keyboard-focus, hover |
