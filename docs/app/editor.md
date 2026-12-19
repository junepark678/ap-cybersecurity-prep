# Typed-response editor

[Issue #93](https://github.com/junepark678/ap-cybersecurity-prep/issues/93) (B3.5) · ROOM-CLEAN

Written from `specs/ui` (UI-FRQ-03 to UI-FRQ-11, UI-FRQ-19, UI-KEY-14 to UI-KEY-21), the practice decisions
DEC-56 to DEC-58 and DEC-62 to DEC-64, [ADR 0001](../decisions/0001-exam-app-architecture.md) sections 2, 5, 6, 7 and 12,
and [ADR 0002](../decisions/0002-tauri-desktop-shell.md) sections 3 and 5. No other source was used.

## Pieces

| Module | What it is | Imports |
|---|---|---|
| [`editor/`](../../app/src/editor/index.ts) | The ProseMirror adapter: schema, `ResponseDoc` conversion, paste reduction, the editable box (`createResponseEditor`) and the read-only renderer (`ResponseView`). The only importer of ProseMirror. | contracts |
| [`components/ResponseEditor`](../../app/src/components/ResponseEditor.tsx) | Label, autosave caption, the twelve-function toolbar, the special-character picker and the notices. It drives any box with the `EditorHandle` shape and never imports the editor. | text, assets |
| [`shell/hooks/response-editor`](../../app/src/shell/hooks/response-editor.ts) | The engine binding: `useResponseEditor({engine, part, flush})` returns the `mount` for the component; `createSaveStatusStore()` and `useSaveStatus()` carry `attachStorage`'s status to the caption; `commitResponseInput()` reads unfinished input into the engine. | editor, engine, storage, components |
| [`gallery/editor-lab.tsx`](../../app/src/gallery/editor-lab.tsx) | The development entry `dist/gallery-editor.html`: the real engine, `createLocalStorage` and `attachStorage` in a Section II sitting of a fixture. Built only without `--release`. | all |

A screen (B3.4) composes the three:

```tsx
const mount = useResponseEditor({ engine, part: 'A', flush: storage.flush });
const saveStatus = useSaveStatus(saveStatusStore); // attachStorage(engine, store, saveStatusStore.report)
<ResponseEditor id="part-A" label={t('partResponse', { part: 'A' })} mount={mount} saveStatus={saveStatus} />
```

The results view (B3.7) draws a stored response with `<ResponseView doc={attempt.responses.A} />`.

## Behaviour

- **Content.** Paragraphs with an indent level (0 to 8) holding text with bold, italic, underline, superscript and
  subscript; superscript and subscript exclude each other. The engine receives `ResponseDoc` on every change,
  formatting, undo, redo and paste included (DEC-58). Marks are written in contract order and adjacent runs with
  equal marks are merged.
- **Paste and drop.** Parsed through the schema: everything but text, the five marks and paragraphs is dropped. Inline
  styles that mean a mark (`font-weight` 600 to 900 or bold, `font-style` italic, `text-decoration` underline,
  `vertical-align` super or sub) become the mark; every other style, links, images, lists, tables and headings become
  plain paragraphs. A `<br>` inside a block becomes a paragraph break. Plain text keeps each line as a paragraph,
  blank ones included. Control characters other than tab are removed.
  Paste ignores ProseMirror's structural clipboard metadata. If the HTML yields no usable text, the editor tries
  the plain-text version. With neither format usable, the selection stays intact.
  Pasting into the default empty answer replaces its placeholder paragraph so the first copied indent survives.
  Pasting within text keeps the destination paragraph's indent. Cut and Paste each start a separate undo step.
  Copied HTML uses `white-space: pre-wrap` on the clipboard so WebKitGTK keeps ordinary spaces when the toolbar
  reads it. The editor strips that style on paste.
  The page policy (`style-src 'self'`) leaves `element.style` empty even in ProseMirror's detached parsing document,
  so style attributes are read as text before parsing ([`clipboard.ts`](../../app/src/editor/clipboard.ts)).
- **Limit.** 20,000 characters per part, counting one per paragraph break, as the engine counts (ADR 0001 section 5,
  DEC-56). Input that would pass it is refused whole. The notice stays through key release and repeated refusals
  and clears on the next accepted edit.
- **Indent.** The toolbar indents every paragraph the selection touches by one level. There is no outdent function in
  the spec's twelve, so Backspace at the start of an indented paragraph removes one level. Enter keeps the level.
- **No automatic help.** `spellcheck="false"`, `autocorrect="off"`, `autocapitalize="off"`, `autocomplete="off"`,
  `translate="no"`, and the Grammarly opt-outs; no word or character count; no code-style toggle (DEC-57).
- **Read-only.** The box is editable only while Section II is running in its working view and the window is not
  read-only. At time-up (or when another window takes over) the binding switches it off, the toolbar is disabled
  except Copy, and the caption says the response can no longer be changed. An edit the engine refuses is rolled back
  to the stored response. Tab still reaches the box. Ctrl+A (Cmd+A on macOS) selects only that response for Copy.
- **Saving.** The caption reads "Your response saves automatically." (DEC-58). While `attachStorage` reports `failed`
  it becomes a warning, and it returns once a write succeeds. `unavailable` and `superseded` have their own warnings.
  The binding flushes storage when the box loses focus.
- **Time-up.** `commitResponseInput()` drains pending DOM mutations, including unfinished composition input, even
  before the browser delivers its mutation notifications. The engine checks the clock on each edit. It accepts edits
  before the deadline and rejects edits first observed at or after it. The lab calls it before ticking and before
  storage handles page lifecycle events. In the app (B3.4, [workspace.md](workspace.md)) the shell calls it before
  every tick (`startTicker`'s `beforeTick`), before every command a screen dispatches (`useDispatch`), so before
  every lock or screen change, and on `visibilitychange`, `pagehide`, `pageshow` and `blur`, registered ahead of the
  storage adapter's own handlers.

## Keys

The editor's keymap ([`controller.ts`](../../app/src/editor/controller.ts)) and the component's fallback handler:

| Function | Windows, Linux, ChromeOS | macOS | Requirement |
|---|---|---|---|
| Bold, italic, underline | Ctrl+B, Ctrl+I, Ctrl+U | Cmd+B, Cmd+I, Cmd+U | UI-KEY-14 |
| Superscript, subscript | Ctrl+Shift+Plus, Ctrl+Shift+Minus | Cmd+Shift+Plus, Cmd+Shift+Minus | UI-KEY-15 |
| Undo, redo | Ctrl+Z, Ctrl+Y (also Ctrl+Shift+Z) | Cmd+Z, Cmd+Shift+Z (also Cmd+Y) | UI-KEY-16 |
| Special characters | Ctrl+Shift+Slash | Cmd+Shift+Slash | UI-KEY-17, DEC-62 |
| Focus the toolbar | Alt+F10 | Opt+F10 | UI-KEY-18 |
| Cut, copy, paste | native Ctrl+X, Ctrl+C, Ctrl+V | native Cmd+X, Cmd+C, Cmd+V | UI-KEY-21, DEC-63 |
| Indent | none in the spec table; the toolbar by keyboard | same | UI-FRQ-04 |
| Fallback | Ctrl+comma, then R I U P S Z Y J K A C W | same (Control, not Cmd) | DEC-64 |

The toolbar is one Tab stop. Left, Right, Home and End move along it, and the row scrolls sideways to the focused
function on a narrow pane. Up and Down keep focus on that function and preserve the editor selection. Escape
returns to the box. Tab and Shift+Tab leave the box (DEC-56), so a tab character arrives only by paste or an
input method. The editor handles its Control + comma sequences even when the line reader is on.

The special-character picker opens under its button. Its category dropdown offers All, Common, Currency, Greek,
Latin, Mathematical, Arrows and Text. The grid's arrow keys move by cell and by row, Home and End move along the
row, and Ctrl+Home and Ctrl+End reach the ends. Enter, Space or a click inserts the glyph at the saved caret, closes
the picker and returns focus to the box. Escape or a click elsewhere closes it without inserting. The footer names
the pointed-at or focused glyph and its code point. Keyboard navigation takes precedence until the pointer moves.
The footer announces changes and each button has its code point as its accessible description.
Every glyph is inside the ranges of the vendored reading or
symbol face ([`symbols.test.ts`](../../app/src/text/symbols.test.ts)).

## Clipboard and context menu per webview

The ruling: cut, copy and paste are the webview's own commands from the keyboard and from the native editing menu,
so each runs exactly once through ProseMirror's clipboard handlers, which write and read the reduced content. The
toolbar's Cut and Copy run the same native command (`execCommand`) and fall back to the asynchronous clipboard. The
toolbar's Paste can only use the asynchronous clipboard. A delayed Cut or Paste can change the answer only while
the same editor, document and selection are still editable. A Cut that has already copied its text leaves the
answer intact if the selection changes while permission is pending. Where the webview refuses Paste, nothing is inserted and the
notice under the box names the keyboard chord (DEC-63). The box carries `data-native-context-menu="true"`, and its
`contextmenu` events are not cancelled. The shell's suppression (ADR 0002 section 3, B0.7) exempts it: the sitting
window's `contextmenu` listener ([`root.tsx`](../../app/src/shell/root.tsx)) cancels the menu unless the target is
inside such an element (`allowsNativeContextMenu` in [`focus.ts`](../../app/src/components/focus.ts)), so the
context menu inside the box is the webview's native editing menu and outside the box there is none.

| Engine | Keyboard cut, copy, paste | Toolbar Cut, Copy | Toolbar Paste | Context menu in the box | Evidence |
|---|---|---|---|---|---|
| Chromium 160.0.8195.19 (Playwright 1.66.0, Linux) | work once each, including read-only Copy | work | works with clipboard-read granted | not cancelled by the page | `e2e/editor.spec.ts` |
| WebKit 27.2 (Playwright 1.66.0, Linux) | work once each, including read-only Copy | work | refused, with notice | not cancelled by the page | `e2e/editor.spec.ts` |
| WebKitGTK 2.50.6 (Tauri, Linux X11) | work once each | work once each | works for the editor's own copies, refused with notice for an independent GTK owner | native editing menu | Linux development runs below |
| WebView2 (Tauri, Windows) | pending | pending | pending | pending | Manual WebView2 editor checks required. The smoke harness does not exercise clipboard or context menus. |
| WKWebView (Tauri, macOS) | pending, including Edit menu shortcuts and undo exactly once | pending | pending | pending | B0.8 checklist |

Playwright's WebKit covers browser behaviour only (ADR 0002 section 7).

### Linux development runs

The native checks used synthetic Section II answers in Tauri 2.13.1 on Debian 12 with WebKitGTK 2.50.6,
a private Xvfb display, XTEST input and a separate GTK clipboard owner. The clipboard and shortcut fixes
were exercised in separate development builds based on `42e39f9`.

- **Cut and paste.** After Select All and Cut, Ctrl+V, native Paste, toolbar Paste and Ctrl+comma then W
  each restored `A  B` with both ordinary spaces and indent level 1. One undo removed the paste, a second
  restored the cut text, and two redos followed by refresh and Resume kept the original formatting.
  Both bold paragraphs in a two-paragraph answer kept their indents. Pasting part of a bold line into
  another paragraph kept the destination indent and left the surrounding text plain.
- **External clipboard.** When toolbar Paste could not read the independent owner's content, the selection
  stayed intact. Ctrl+V inserted the rich text once and cleared the notice. Native Paste and Ctrl+V
  retained the five supported marks and stripped links and images. Paste As Plain Text used the unmarked
  plain alternative.
- **Native menu and history.** Cut, Copy, Paste, Delete and Select All acted on the response. Right-click
  opened no menu on source code, the Bold icon, the autosave caption or the response label. On the
  original build, twenty separate edits survived twenty undos and twenty redos in order.
- **Script shortcuts.** Ctrl+Shift+Plus and Ctrl+Shift+Minus applied superscript and subscript without
  changing the viewport, including when held. One undo removed the mark. Ctrl+comma then P or S also
  worked. Ordinary zoom and reset still worked in the box, and Ctrl+Shift+Plus still zoomed with focus
  on the toolbar (see [reading aids](reading-aids.md)).

Refresh and Resume used the same profile. These runs did not cover process restarts, packaged builds,
Wayland, physical keyboards, other layouts, desktop clipboard managers, Windows or macOS.
