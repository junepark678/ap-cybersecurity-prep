# Line reader and zoom

[Issue #88](https://github.com/junepark678/ap-cybersecurity-prep/issues/88) · ROOM-CLEAN

[Line reader](../../app/src/components/LineReader.tsx) · [geometry](../../app/src/components/line-reader.ts) ·
[switch](../../app/src/shell/reader.ts) · [key dispatcher](../../app/src/shell/keys.ts) ·
[browser tests](../../app/e2e/reader.spec.ts)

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

The page handles no zoom key. The key dispatcher binds nothing on Plus,
Equals, Minus or 0 with any modifier, so these keys always reach the host.
A unit test covers this, and a browser test checks that no zoom key arrives
with its default prevented. Zoom is never written to the attempt, and the
app never resets it (DEC-03). No app code listens for policy violations, so
the one `connect-src` report that Tauri logs for its first zoom key press is
not treated as an error.

### Steps and range per platform

| Host | Steps and range | Status |
|---|---|---|
| Linux shell (WebKitGTK) | 20% steps from 20% to 1000%, from the zoom script's source as ADR 0002 §3 cites it | Not measured here. This base has no desktop shell (B0.7, #132), so B0.7's smoke must measure it |
| macOS shell (WKWebView) | Same source and figures as Linux | Not measured here. The B0.8 (#133) checklist measures it |
| Windows shell (WebView2) | WebView2's own steps | Not measured. B0.8 (#133) measures it and also checks that the keys survive `browserAcceleratorKeys: false` |
| Browser build | The browser's own steps | Not measurable from a page. Playwright cannot press browser zoom |

All the layout work above is measured. The gap is only the per-platform step
tables, which need the shell builds. They are left to the issues named, not
filled from outside sources.

### What is measured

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
The one-line notice suggests a larger window or less zoom, and every control
can be scrolled wholly into view. Nothing is clipped at 640×384. The frame
does not shrink to fit that size, because that would break the floor that
DEC-02 rules.

## Line reader

- **Switch.** The switch is the attempt's `lineReader` preference, which the
  engine already keeps. It starts off for each attempt. It stays on through
  navigation, review and the change of section, and it is saved with the
  attempt, so it survives a reload. Another sitting does not share it.
  Ctrl+L (Cmd+L on Mac) toggles it wherever the header is live (UI-KEY-11).
  So does the DEC-64 fallback, Control + comma, then L. The visible switch is
  the Assistive Technology panel's (DEC-16), which belongs to the More menu
  (B2.5, #86). It calls `toggleLineReader`.
- **Mask.** The mask is drawn only on working screens (S3 now, S8 later).
  It covers the reading pane, 30% black, except a clear band 66 px tall. The
  band starts centred, follows a mouse or pen, and moves 22 px per Up or Down
  while focus is in the pane. At a pane edge the pane scrolls instead. Arrow
  keys stay with radio groups, tabs, dividers, menus, typing fields and
  nested boxes that scroll vertically. The mask takes no pointer events and
  is hidden from assistive technology. It sits under the header, the footer
  and their panels.
- **Keys.** The dispatcher in `shell/keys.ts` listens once in the capture
  phase and matches exact modifiers. It does nothing during IME composition,
  with AltGraph held, or behind an `aria-modal` dialog. By default it also
  does nothing from a typing field. It prevents the default only for keys it
  handles. B2.6 (#87) adds the rest of the shortcut table to the same list.

### Hooks for later layouts

`useLineReader(paneRef, on)` returns the band's top for one scrolling pane.
`LineReaderMask` draws it over a box laid on that pane. In the single
column, the pane is the frame's content band (`ExamFrame`'s `contentRef` and
`contentOverlay`). The split layout (B1.4) and Section II's sources and
prompts give each scrolling pane its own hook. Each passes `on` only for the
active pane, the one last pointed at or focused, so only one mask shows. The
shell then stops drawing the band-level mask. The gallery's "Line reader"
section shows this with two panes, and `e2e/gallery.spec.ts` tests it.
Section II response editors are not reading panes and get no mask
(UI-FRQ-15, DEC-53).
