# Line reader and zoom

[Issue #88](https://github.com/junepark678/ap-cybersecurity-prep/issues/88) · ROOM-CLEAN

[Line reader](../../app/src/components/LineReader.tsx) · [geometry](../../app/src/components/line-reader.ts) ·
[switch](../../app/src/shell/reader.ts) · [key dispatcher](../../app/src/shell/keys.ts) ·
[split panes](../../app/src/components/SplitPanes.tsx) ·
[browser tests](../../app/e2e/reader.spec.ts) · [split browser tests](../../app/e2e/reader-split.spec.ts) ·
[focus and prefix regressions](../../app/e2e/reader-focus.spec.ts) ·
[Section II browser tests](../../app/e2e/reader-workspace.spec.ts)

This follows [DEC-02, DEC-03, DEC-53 and DEC-64](../../specs/ui/decisions.md),
[ADR 0001 §§12–13](../decisions/0001-exam-app-architecture.md) and
[ADR 0002 §§3, 5 and 13](../decisions/0002-tauri-desktop-shell.md).

## Zoom method

The app uses the host's page zoom, so the whole window scales. It does not
use app-level zoom. DEC-02 rules this: header, footer, overlays and dialogs
scale together, and the host's own steps, limits, reset and pinch apply. In
the desktop shell that is the webview's zoom through `zoomHotkeysEnabled`
and its one permission (ADR 0002 §3). In a browser it is the browser's zoom.
App-level zoom would shrink the space a second time inside a zoomed webview
(DEC-02's reason). It would also put zoom arithmetic into the line reader and
annotation anchoring (ADR 0002 §3, alternatives).

The shell leaves zoom to the host (UI-KEY-12). In a response box, Ctrl
(Cmd on Mac) with Equals, Minus or 0 still zooms or resets. When the editor
handles Ctrl+Shift+Plus or Ctrl+Shift+Minus (Cmd on Mac) for superscript or
subscript (UI-KEY-15), it stops that keydown from bubbling to Tauri's window
listener, which ignores `defaultPrevented`. If a host intercepts the chord
first, use Ctrl+comma then P or S (DEC-64).

Zoom is never written to the attempt, and the app never resets it (DEC-03).
No app code listens for policy violations.
On Linux the first zoom key produced two `connect-src` reports for Tauri's
`set_webview_zoom` IPC URL, one per policy. Zoom took effect, and the
remaining steps and resets produced no further reports in that run.

### Steps and range per platform

| Host | Steps and range | Status |
|---|---|---|
| Linux shell (WebKitGTK) | 20 percentage point steps from 20% to 1000% | Measured all 50 levels and Ctrl+0 from both limits in a Linux development build |
| macOS shell (WKWebView) | 20 percentage point steps from 20% to 1000% per the source cited in ADR 0002 §3 | Not measured here. The B0.8 (#133) checklist measures it |
| Windows shell (WebView2) | WebView2's own steps | Not measured. B0.8 (#133) measures it and also checks that the keys survive `browserAcceleratorKeys: false` |
| Browser build | The browser's own steps | Not measurable from a page. Playwright cannot press browser zoom |

### Linux native focus check

The Linux check combined the desktop shell from `42e39f9` with this app in a
temporary development build. It ran on Debian 12 x86_64 with WebKitGTK
2.50.6 under Xvfb. In a 1280×768 window, five OS-level Ctrl+= presses
reached 200%. The viewport measured 640×384 CSS px. Scrollbars left
628×372 for the 960×540 frame and its 32 px notice.

In Section I of `fx-full`, clicking Next left the button focused without
`:focus-visible`. Before the fix, the frame received every resize but
skipped that button. Its top left stayed at (841, 516) even two seconds
after zoom. Tab focus already kept Next visible at 200%.

With the fix, the same button kept focus through each step from 100% to
200%. At 200% the clicked button occupied (552, 334) to (628, 372). After
Tab focus the entire 3 px ring fit inside the scrollbars. The centre of
the button passed a hit test in both cases, and Enter advanced from
question 6 to 7. Other controls still require scrolling below the floor.
This check covers the Linux development window only.

### Browser layout checks

As ADR 0001 §13 requires, zoom is tested by shrinking the effective CSS
viewport. A window at zoom *z* shows `round(W / z) × round(H / z)` CSS px at
device scale *z*. `app/e2e/reader.spec.ts` checks two windows, the flow
reference 1920×1080 and the default window 1280×768, at 80%, 125%, 150% and
200%, in Chromium and WebKit:

| Zoom | 1920×1080 window | 1280×768 window |
|---|---|---|
| 80% | 2400×1350 | 1600×960 |
| 125% | 1536×864 | 1024×614 |
| 150% | 1280×720 | 853×512, below the floor |
| 200% | 960×540 | 640×384, below the floor |

At every size, each header and footer control (title, Directions, timer,
Hide, Annotate, More, name, question pill, Back, Next) lies inside its band
and inside the frame. None is clipped (its scroll size fits its client box)
and none overlaps another. Where the viewport is at least 960×540, each
control is also inside the window. The bands stay fixed while the content
band scrolls. The line reader band stays 66 CSS px tall and covers exactly
the content band.

Below the 960×540 floor (1280×768 at 150% and 200%), the frame keeps
960×540 and the window scrolls to it. This follows DEC-02 and ADR 0001 §13.
The one-line notice suggests a larger window or less zoom, and each header
and footer control can be scrolled wholly into view at 640×384. The frame
does not shrink to fit that size, because that would break the floor that
DEC-02 rules.

Below the floor, focus brings a control wholly into the window if it fits.
The engines stop scrolling once any part of a focused element shows, which left
Annotate half outside an 853 px window, and a pane outside a 640 px window
once the frame had scrolled sideways. The frame therefore scrolls itself
on `focusin`, only as far as needed (DEC-10). For keyboard focus
(`:focus-visible`) it also scrolls every box around the control, pane and
content band included, far enough to show the whole outward 3 px ring, not
just the control's border box. A pointer focus moves only the frame, so a
pane never shifts under a click. Scroll shifts are rounded to whole pixels,
because WebKit drops the fraction and would leave part of a 2.67 px ring at
150% outside. When the window shrinks or zooms, a `ResizeObserver` on the
frame applies the same rules to the active control without changing focus.
If the frame scrolls, it checks the bounds once more because WebKitGTK
can move a fraction of a CSS pixel less than requested at intermediate
zoom levels. The line reader also keeps a band moved by Up or Down in
the window. `app/e2e/reader-focus.spec.ts` checks both kinds of focus on
Next during resize, walks every Tab and arrow stop at 640×384 and checks
each ring against every box that clips it.
`app/e2e/reader-split.spec.ts` repeats the zoom sizes on a real item set:
the mask covers the stimulus pane exactly and stays off the header, footer
and divider. At every size, each Tab stop is in the window, and every stop
outside a reading pane is clear of the mask.

## Line reader

- **Switch.** The switch is the attempt's `lineReader` preference, which the
  engine already keeps. It starts off for each attempt. It stays on through
  navigation, review and the change of section, and it is saved with the
  attempt, so it survives a reload. Another sitting does not share it.
  Ctrl+L (Cmd+L on Mac) toggles it wherever the header is live (UI-KEY-11).
  So does the DEC-64 fallback, Control + comma, then L. The visible switch is
  the Assistive Technology panel's (DEC-16), which belongs to the More menu
  (B2.5, #86). It calls `toggleLineReader`.
- **Mask.** The mask is drawn only on working screens (S3 and S8).
  It covers the reading pane, 30% black, except a clear band 66 px tall. The
  band starts centred, follows a mouse or pen, and moves 22 px per Up or Down
  while focus is in the pane. At a pane edge the pane scrolls instead. Arrow
  keys stay with radio groups, tabs, dividers, menus, typing fields, dialogs
  and nested boxes that scroll vertically. Nothing moves the band while a
  modal dialog is open. Page Up, Page Down and Space keep scrolling the pane
  natively, and the band keeps its place in it. The mask takes no pointer
  events and is hidden from assistive technology. It sits under the header,
  the footer, the split divider, the directions panel and its dim, the
  navigator and the timer notice.
- **Keys.** The dispatcher in `shell/keys.ts` listens once, on the window in
  the capture phase, before any other key listener. It matches exact
  modifiers. It does nothing during IME composition, with AltGraph held, or
  behind an `aria-modal` dialog, and by default it does nothing from a
  typing field. Inside a response or its toolbar the editor handles its
  own Control + comma sequences. The shell prevents the default and stops only keys it
  handles: a shortcut it runs, the prefix, and the key after the prefix. So
  Escape after the prefix cancels the prefix without also closing Directions
  or the navigator. The directions and timer chords pressed after the prefix
  are consumed. Holding the prefix or a chord acts once. The key after the
  prefix is consumed as a physical key, by `code`, from its press through
  every repeat to its release. A held Escape, Enter, Space or Down therefore
  never closes a panel, presses a button or moves the band. Focus moving to
  another element (`focusin` or `focusout` anywhere in the document)
  cancels an armed prefix, as leaving the window does. For example, a click
  on Directions after the prefix cancels it. Leaving the window also forgets
  a held second key, since its release may never arrive. B2.6 (#87) adds the
  rest of the shortcut table, the directions and timer fallbacks among them,
  to the same list.

### Panes

`useLineReader(paneRef, on, { identity, start })` returns the band's top
for one scrolling pane. `LineReaderMask` draws it over a box laid on that
pane. In the single column, the pane is the frame's content band
(`ExamFrame`'s `contentRef` and `contentOverlay`).

In a split question (#79), `SplitPanes` takes the switch as `lineReader`
and gives each scroll region its own hook. Each region sits in a stage of
its own size, and the mask is drawn in that stage. So the mask never
covers the left pane's fixed header (the Section II tab strip), the
divider, the header or the footer. Only the active pane is on, so only one
mask shows. The active pane is the one a mouse or pen last moved over, or
that focus last entered. Until then it is the stimulus pane. The shell
stops drawing the band-level mask while a split question is open.

- A pane made active by the pointer starts its band on the pointer.
- A pane made active by focus, or switched on by the shortcut, starts its
  band centred.
- Up or Down pressed with focus in a pane that the pointer has left takes
  the band back to that pane. The band starts centred there and the same
  key moves it one 22 px step at once, so the pane never scrolls natively.
  The pane's stage handles the key as it bubbles, after every listener
  inside the pane, and `readerDirection` applies the same field, control
  and dialog rules as the active pane.
- Each Section I scroll region has `isolation: isolate`. Anything it pins with a
  z-index, such as a table's sticky row numbers (DEC-41), therefore stays
  under the mask and is dimmed outside the band like its row.
- A scroll region is keyed by what it shows. `identity` moves the reader to
  the new element and keeps the band's place.
- The split stays mounted across a set, so the band stays in the pane, and
  at the place, the student left it. A single question hands the band back
  to the content band.

The gallery's "Line reader" section shows two stand-alone panes, and
`e2e/gallery.spec.ts` tests it. `app/e2e/reader-split.spec.ts` tests the
real split on fx-full's first item set in both engines.

### Section II

The [workspace](workspace.md) uses the same switch and `SplitPanes` mask
(UI-FRQ-15, DEC-53). Each source tab supplies its own scroll element
labelled by the selected tab. The fixed tabs sit above the mask. The
entire source pane stacks below its mask, including sticky row numbers.

The right pane scrolls prompts and all five responses together. Each
prompt and the directions lead form their own stacking contexts below
the mask. Each response has an opaque page background and stacks above
the mask, keeping the caption, toolbar, picker and writing area clear as
the answer grows. A response marked `data-reader-exclude` leaves the
active reading pane and the band position alone on pointer moves, focus
and keystrokes. Jumping to a part therefore preserves the reader while
placing the caret in the requested editor.

The Section II browser tests exercise the switch in Assistive Technology,
source tabs, pinned cells, growing responses, part jumps and review,
selection and notes on both sides, and keyboard focus at 80%, 125%, 150%
and 200% of the default window.
