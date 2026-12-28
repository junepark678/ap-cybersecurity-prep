# Our own artwork

Every drawing in this folder is original to this project (#73, B0.4) and drawn from its function alone. Nothing here
is traced or copied. There are no raster images, no embedded images and no marks, and no text outside the reference
sheet's figure labels. `scripts/icons.mjs`
checks every UI icon on each `pnpm gen`. Each one must start with a `<!-- Function: ... -->` line and carry a
`viewBox`. It may use only plain vector elements, painted with `currentColor`, `none` or white. The checked icons
become `src/assets/generated/icons.ts`, which `components/Icon` draws as inline SVG.

`app-icon.svg` is the desktop application icon. It is an answer bubble, pencilled in, on a rounded square. It is not part of
the UI set: it keeps its own colours, and `tauri icon` renders the platform icon files from it (ADR 0002 section 9).

| File | Function |
|---|---|
| `app-icon.svg` | Application icon: identifies the practice app on the desktop, in the taskbar and in installers. |
| `accessibility.svg` | Assistive Technology: opens the view aids, such as the line reader. |
| `backspace.svg` | Delete back: removes the character before the caret, or the selected characters. |
| `band-building.svg` | Building: a block filled halfway up, for a skill that is getting better. |
| `band-new.svg` | New: a small ring, unlike the blocks of the other three, for a skill with too few answers to judge. |
| `band-shaky.svg` | Shaky: a block tipping over, for a skill that is often wrong. |
| `band-solid.svg` | Solid: a full block, for a skill that is usually right. |
| `battery.svg` | Battery: shows device charge in a status readout. |
| `bold.svg` | Bold: makes the selected response text bold. |
| `bookmark.svg` | Mark for Review: toggles the review mark on a question; outline when unmarked, filled when marked. |
| `break.svg` | Unscheduled Break: starts a break while the section clock keeps running. |
| `calculator.svg` | Calculator: opens the calculator a section's tool policy allows. |
| `check.svg` | Check: the tick inside a checked checkbox. |
| `chevron-down.svg` | Chevron down: shows that a menu or panel opens downward or can be closed. |
| `chevron-left.svg` | Chevron left: points to the previous item. |
| `chevron-right.svg` | Chevron right: points to the next item. |
| `chevron-up.svg` | Chevron up: shows that a menu or panel opens upward or can be closed. |
| `clock.svg` | Timer: stands in for the hidden countdown digits; the clock keeps running. |
| `close.svg` | Close: dismisses a panel, popup, menu or dialog. |
| `copy.svg` | Copy: copies the selected response text to the clipboard. |
| `corner-mark.svg` | Marked cell: the triangle in the lower-left corner of a question-menu cell whose question is marked. |
| `cut.svg` | Cut: moves the selected response text to the clipboard. |
| `dock.svg` | Dock: puts a floating panel back in its place at the right of the screen. |
| `eliminator.svg` | Option Eliminator: switches answer-elimination mode on and off for the question. |
| `exit.svg` | Exit the Exam: leaves the attempt so that it can be resumed later. |
| `eye-off.svg` | Hidden: the entry's result is hidden; pressing shows it again. |
| `eye.svg` | Shown: the entry's result is shown; pressing hides it. |
| `flag.svg` | Flag: marks an item that needs the student's attention in a list or summary. |
| `grip.svg` | Grip: the handle of a draggable divider between two panes. |
| `help.svg` | Help: opens the help view. |
| `indent.svg` | Indent: moves the current response paragraph one level in. |
| `italic.svg` | Italic: makes the selected response text italic. |
| `keyboard.svg` | Shortcuts: opens the list of keyboard shortcuts. |
| `keypad.svg` | Keypad: shows or hides the calculator's own keys. |
| `location.svg` | Current question: marks the question that is open, in the question menu and its legend. |
| `more.svg` | More: opens the menu of further tools and options. |
| `move.svg` | Move panel: drags a floating panel by its title bar, or moves it with the arrow keys. |
| `paste.svg` | Paste: inserts the clipboard text at the caret. |
| `pause.svg` | Pause: stops the clock of a focus session and covers the page until the learner goes on. |
| `pencil.svg` | Annotate: highlights the selected text and opens a note for it. |
| `plus.svg` | Add: adds a new empty entry, such as a calculator expression. |
| `progress.svg` | Progress: opens the learner's numbers. |
| `redo.svg` | Redo: reapplies the change that was undone. |
| `reference.svg` | Reference: opens the reference sheet a section's tool policy allows. |
| `resize.svg` | Resize panel: changes a panel's size by dragging its corner, or with the arrow keys. |
| `return.svg` | Next entry: finishes the current entry and moves to the next one, adding it if needed. |
| `settings.svg` | Settings: opens the choices for the Trainer. |
| `sheets.svg` | Sheets: opens the list of focus sheets. |
| `skills.svg` | Skills: opens the list of skills, weakest first. |
| `special-characters.svg` | Special characters: opens the picker of symbols to insert at the caret. |
| `star.svg` | Star: keeps a skill among the starred ones; outline when not starred, filled when starred. |
| `start.svg` | Start: opens the Trainer page that begins a set. |
| `strike.svg` | Eliminate choice: crosses out one answer choice while elimination mode is on. |
| `subscript.svg` | Subscript: lowers the selected response text. |
| `superscript.svg` | Superscript: raises the selected response text. |
| `trash.svg` | Delete: removes the entry; undo brings it back. |
| `unanswered.svg` | No answer: stands for a question or part that has no answer yet. |
| `underline.svg` | Underline: underlines the selected response text or a saved highlight. |
| `undo.svg` | Undo: reverses the last change to the response. |
| `warning.svg` | Warning: marks a message about an action that cannot be undone. |

GPT-6 Luna drew the faceted aperture and solid pupil in `eye.svg` for #518 on
2026-12-24. The drawing is original and based on the control’s function alone.

## Screen artwork

`artwork/` holds the larger drawings of whole screens (#94). They are original to this project and drawn from each
screen's function alone; nothing is traced, copied or adapted from another drawing. They pass the same element and
attribute checks as the icons, but keep their own colours (six-digit hex values only, most of them the separator and
screen tokens). Each file starts with its `<!-- Function: ... -->` line, then a `<!-- Drawn by: ... -->` line naming
who drew it. `scripts/icons.mjs` checks both lines and the drawing on each `pnpm gen` and writes
`src/assets/generated/artwork.ts`, which `components/Artwork` draws as inline SVG.

| File | Function | Drawn by |
|---|---|---|
| `artwork/completion-illustration.svg` | Completion card illustration: a finished answer sheet, an emptied timer and a tick badge, for the end-of-exam card. | Claude (Opus 5.5), the implementation agent for issue #94, on 2026-12-17, from the screen's function alone. |
| `artwork/completion-motif.svg` | Completion background motif: faint linked nodes and rings in two corners of the dark end-of-exam screen. | Claude (Opus 5.5), the implementation agent for issue #94, on 2026-12-17, from the screen's function alone. |

## Reference sheet figures

`reference/` holds the figures of the Math reference sheet (#377). They were drawn for this project by Claude (Opus
5.5), the implementation agent for issue #377, on 2026-12-21, from general geometry alone; nothing is traced, copied or
adapted from another sheet or drawing. Each figure is in the closed figure subset of ADR 0008, which
`tests/test_reference_figures.py` runs over them, so it carries no comment. Its first element is a `<title>` that says
what it shows, repeated below. They use gray paint only and label their parts with italic letters in a generic serif
face. `scripts/icons.mjs` reads them on each `pnpm gen` and writes `src/assets/generated/reference-figures.ts`, which
the sheet (`screens/frame/ReferencePanel`) draws as inline SVG beside its own description of each figure. Under forced
colours the sheet redraws them in the system's colours, keyed on the grays they use.

| File | What it shows |
|---|---|
| `reference/circle.svg` | Circle with centre marked and radius r |
| `reference/cone.svg` | Cone with base radius r and height h from the apex to the centre of the base |
| `reference/cylinder.svg` | Cylinder with radius r and height h |
| `reference/full-turn.svg` | A ray from a point turning once all the way around it: one full turn |
| `reference/pyramid.svg` | Pyramid with a rectangular base of length l and width w, and height h from the apex to the base |
| `reference/rectangle.svg` | Rectangle with length l and width w |
| `reference/rectangular-prism.svg` | Rectangular box with length l, width w and height h |
| `reference/right-triangle.svg` | Right triangle with legs a and b and hypotenuse c |
| `reference/sphere.svg` | Sphere with centre marked and radius r |
| `reference/triangle-30-60-90.svg` | Right triangle with angles of 30, 60 and 90 degrees: the side opposite 30 degrees is x, the side opposite 60 degrees is x times the square root of 3, and the hypotenuse is 2x |
| `reference/triangle-45-45-90.svg` | Right triangle with angles of 45, 45 and 90 degrees: both legs are s and the hypotenuse is s times the square root of 2 |
| `reference/triangle-angles.svg` | Triangle with interior angles a, b and c degrees |
| `reference/triangle.svg` | Triangle with base b and height h drawn at a right angle to the base |
