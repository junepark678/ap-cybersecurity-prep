# 0002: Tauri 2 desktop shell

- Status: accepted (2026-12-17), issue #112. Amended 2026-12-20 in #132, 2026-12-21 for #362 R10, 2026-12-25 in #522 and 2026-12-26 in #679.
- Amends: [0001](0001-exam-app-architecture.md) (every change is listed in section 10)
- Applies to: every issue in series B, and the release issues A7.2 to A7.4
- Room: clean. Written from the repository, issues #112 and #71, the Tauri 2.13.1 configuration schema and the published `tauri`, `tauri-runtime-wry` and `wry` sources, and the Linux spikes in section 11. No reference material was read.
- Authors: two designers answered independently, each with a Linux spike; the orchestrator reconciled them with 16 rulings (section 14). Where the answers agreed the shared position stands.
- Evidence labels: **spike** = observed in a Linux run (section 11); **source** = read in the published crate source or configuration schema at the stated version; **unverified** = general knowledge or reading only, listed in section 12.

## Summary

0001 survives almost intact. The page is still one esbuild IIFE with script-registered data and `localStorage`, and it calls no Tauri API. Section 3 lists the shell's hooks and its one granted permission for page zoom. The same `dist/` still opens from a local static server and, in Chromium, from `file://`, for development and tests only. The x86-64 Linux AppImage is the only desktop release artifact.

Findings that change a rule in 0001:

1. A write made in `pagehide` at window close is not persisted on WebKitGTK, so the durability bound is the 250 ms coalescing window plus the engine's commit delay, never the window alone; a hard kill lost up to 393 ms (spike).
2. Blob-and-anchor export is silently dropped unless the Rust side registers a download hook, and a navigation guard that denies everything also blocks it (spike, source).
3. Tauri answers a request for a missing asset with `index.html`, so a missing data script fires `load`, not `error` (spike, source).
4. The shipped Rust crates and the AppImage carry licences outside 0001 section 7 (spike).
5. WebKitGTK is the only desktop engine. R20 keeps both Chromium and WebKit in the browser checks (section 7).

## 1. Origin and assets

**Ruling.** Keep 0001 sections 1 and 4 exactly for the bundle: one classic IIFE script, one stylesheet, `exams/catalog.js`, on-demand question and answer scripts, all registering on `APCY_DATA`. No ES modules, no `fetch` of exam data. The window loads `WebviewUrl::App("index.html")` from the embedded `frontendDist`. The same `dist/` has three hosts:

| Host | Origin | Role |
|---|---|---|
| Tauri asset protocol, Linux | `tauri://localhost` | the shipped app |
| local static server | `http://127.0.0.1:<port>` | Playwright, both engines |
| `file://` in Chromium | `null` | open-by-double-click for development; the offline e2e subset |

**Reason.** One build output serves every host under the strictest policy, and nothing in the Tauri host needs more.

**Alternatives considered.**

- ES modules with code splitting. They load on the Tauri origin under the 0001 policy (spike), but they break `file://` in Chromium and a 236 kB bundle has nothing to split. Rejected.
- `fetch` of JSON exam data. It needs `connect-src 'self'`, fails from `file://`, and removes the observable fact that the answers script is not loaded before results. Rejected.
- A local HTTP server inside the app. It adds a process, a port and a second origin. Rejected, as are an enabled filesystem asset protocol and a dev server in the shipped app.
- Dropping `file://` entirely. The issue asks to keep it and it costs nothing while the IIFE rule stands. Rejected.

**Rules that follow.**

- No `devUrl`, no `beforeDevCommand`, no `beforeBuildCommand` (section 9). Assets are trusted build outputs; imported attempts are validated JSON and never executable.
- The loader treats "script loaded but key absent" as the authoritative failure. Tauri serves `index.html` for an unknown path (source: `tauri-2.13.1/src/manager/mod.rs:402-440`), so a missing `exams/x.js` fires `load` in the desktop host (spike). A script that fires `error` is also a failure. Both paths are unit-tested.
- Assets are embedded in the binary at compile time. "The release build can swap exams without rebuilding the app" (0001 section 15, item 6) holds only for the browser build. Any exam change requires rebuilding the AppImage.
- The desktop origin is `tauri://localhost`. The smoke verifies `isSecureContext`.
- Embedding changes neither when answer data is consumed nor the honesty rule in 0001 section 10.

## 2. Content security policy

**Ruling.** The policy string is unchanged from 0001:

```text
default-src 'none'; script-src 'self'; style-src 'self'; font-src 'self'; img-src 'self'; connect-src 'none'; base-uri 'none'; form-action 'none'
```

- It is delivered twice: as `app.security.csp` in `tauri.conf.json`, and as the meta tag in `index.html`, placed first after the charset meta so nothing fetchable precedes it. The meta tag stays because the same `dist/` runs in browsers where nothing else sets a policy. It stays unconditionally; the 0001 condition about smoke jobs is retired.
- One source: the build script owns the string, writes the meta tag, and a test asserts that `tauri.conf.json` carries the identical string. The desktop smoke tests the policy as it behaves after Tauri's processing, not only the text.
- No `data:`, `blob:`, `asset:`, `ipc:` or remote source in any directive. The data-URI font fallback of 0001 section 8 is deleted: fonts are WOFF2 files by relative URL on every host. A download URL is not a subresource source; downloads are governed by the hooks in section 3.
- `dangerousDisableAssetCspModification`, `freezePrototype`, `assetProtocol` and `withGlobalTauri` stay at their defaults (off).
- CSSOM style changes for computed geometry stay allowed. Inline `style` attributes written as markup are blocked, as in 0001.
- Tests block unexpected requests as well as asserting that injected script, `eval`, inline style and connections are refused.

**Reason.** Two identical policies intersect, so double delivery can only be as strict as one, and the strictest policy already passes in the real shell.

**Alternatives considered.**

- Meta tag only. Works, but markup can be edited away and the Tauri setting is the documented control. Rejected.
- Tauri policy only, meta tag removed. Leaves the browser build with no policy. Rejected.
- Two different policies. Drift. Rejected.
- Adding `connect-src ipc: http://ipc.localhost` for Tauri's IPC fetch. The page makes no IPC call of its own and Tauri falls back to `postMessage` when the fetch is refused. Rejected (see the zoom cost in section 3).
- `freezePrototype: true`. It changes behaviour only in the desktop host, so browser tests would not cover it. Rejected.

**Evidence.** With both deliveries every violation was reported twice; with the meta tag removed, once, and everything was still blocked (spike). Blocked: `eval`, inline script, inline `style` attribute, a data-URI font, `fetch` and XHR. Allowed: classic scripts, injected data scripts, the stylesheet, the relative-URL WOFF2 face, CSSOM style changes (spike).

## 3. Native surface

**Ruling.** The page calls no Tauri API: no `@tauri-apps/api` dependency, no `__TAURI*` reference in `app/src` (a lint rule), no custom command, no fs, dialog, shell, process, clipboard, global-shortcut or updater plugin. The native side is this list and nothing else:

| Item | Mechanism | Why it is needed |
|---|---|---|
| Window | `tauri.conf.json`, built in Rust from that config (`create: false` plus `WebviewWindowBuilder::from_config`) | the window hooks attach during creation |
| Navigation guard | `on_navigation`, rule below | CSP does not govern navigation; a stray link or drop must not replace the exam |
| Download hook | `on_download`, rule below | registers a handler for the marked export |
| WebKitGTK response policy | Refuse blob document responses in the main frame | preserves the exam and lets the download hook handle exports |
| WebKitGTK marking status (#362 R10) | Observe the Results marking status in an isolated WebKit content world and render it in a GTK notification label | Orca 42 spoke the AppImage's marking controls on WebKitGTK 2.54.2. Its automatic saving, decided count and completion text were silent before the hook |
| WebKitGTK print preset (#307) | On `window.print()`, the `print` signal presets GTK's dialog: Print to File, PDF, into a private `.practice-print-<nonce>/` stage in the export Downloads folder. The chooser opens in the stage with `practice-summary-<UTC time>.pdf`, or `practice-grading-<UTC time>.pdf` when the document's title is exactly `practice-grading`, which the page sets while the grading copy prints. The title only chooses between the two names. After the operation's `finished` signal, if the stage holds exactly one regular file, the shell hard-links it to the first free `<its name>[-N]<its extension>` in Downloads, as exports are published, so a name the user typed is kept. The stage records the device and inode of Downloads and of itself: if either has changed, nothing is published or removed. A finished file that cannot be published, or a stage holding anything but one file, is kept where it is, and a modal GTK message names the folder. `failed`, cancel or a printer or file the user chose outside the stage leaves no stage behind. The modal dialog still opens and any listed printer or file can be chosen | GTK otherwise writes `output.pdf` into the process's working directory, and a public preset name would be replaced or written through if it appeared while the dialog was open |
| New windows | `on_new_window` denies; `window.open` returns `null` (spike) | one window only |
| Single instance | `tauri-plugin-single-instance` 2.5.5, Rust only | two processes on one webview data folder do not share a live view of storage (section 4) |
| Page zoom | `zoomHotkeysEnabled: true` plus exactly one permission, `core:webview:allow-set-webview-zoom`, window `main` | UI-FRAME-08 requires keyboard zoom; on WebKitGTK Tauri implements it with an injected script that needs this permission |

**Navigation rule.** `on_navigation` allows only (a) the exact app entry URL, compared as parsed scheme, host, port, path, query and fragment against the URL the window was created with, and (b) `blob:` URLs that parse with an inner origin exactly equal to the app origin, a path that is a generated UUID in the shape `crypto.randomUUID()` produces (canonical lowercase 8-4-4-4-12 hexadecimal), no credentials, and the fragment exactly `#attempt-export`. Everything else is denied: other documents, local files, dropped URLs, and any other blob, including one whose path is not a UUID. The marker routes a download and confers no trust.

**Download rule.** `on_download` accepts only URLs allowed by (b). It saves into the user's Downloads folder under a name the shell builds (a fixed stem, a timestamp, and a counter if the name exists), never overwrites, and never takes a path or name from content. A finished export that cannot be published stays in its private stage, and the print preset's modal GTK message, worded for an export, names that folder. The page claims no completion result: its text says where to look and nothing more. The Linux development smoke covers the file input and verifies export followed by reimport.

**Marking status rule.** The Linux shell installs a WebKit user script in a named isolated world, in the top frame of the exact `tauri://localhost/` entry document. Its handler uses WebKit's reply-capable script-message signal in that same world, separate from the signal Wry uses for Tauri IPC. WebKit supplies the default `undefined` reply. The script follows the mount and removal of `section.PlanResults > p[role="status"][data-figure="saving"]` inside `#app` and observes text and the save-error attribute on that element alone. A failed write puts the existing retry and export guidance in `data-save-error` for the native label. The browser retains its existing alert and Retry action. It hides that paragraph in the desktop webview so GTK owns the visible and accessible status. The browser continues to render the polite DOM live region.

The handler checks the current WebView URI and accepts up to 160 bytes of non-control plain text after a marker for the mounted status. It supplies only the text already rendered by `PlanResults`, whose accepted-save gate controls progress and completion. An empty mounted status clears the label. Leaving Results, a document load or WebKit process termination clears and hides the GTK row. The row is below the webview in the window's GTK box. Each message is a single non-focusable `GtkLabel` with ATK's notification role, carrying the text on the event source. Prior labels return to the ordinary label role before removal. GTK accessibility delivers the event under the user's screen reader settings. The hook has no Tauri command, page-world channel, extra dependency, CSP directive, permission or direct speech call.

**Tests of the rule, required for the Linux AppImage.**

- A marked own-origin `blob:` URL (valid UUID path, `#attempt-export`) opened as a document, by link click, by script navigation and by drop, must not replace the UI: the exam page, its state and its timers stay in place. The same test runs for an unmarked blob, a blob of another origin, and a blob with a non-UUID path.
- A real export still succeeds through the download hook on the same build.
- Exercise the WebKitGTK response policy with the same blob cases. The Linux verification record covers the response, navigation and download layers.
- `app/desktop-smoke/marking-status.test.mjs` exercises the observer's mount, scoped updates, repeated text, clearing, focus and browser behavior. The native R10 trial uses the development AppImage and real marking controls on `fx-bc-score`. Check a saved decision and a save held and released with the attempt store's Web Lock. Check that rapid edits announce the saving state and the settled outcome without announcing intermediate counts, a failed write announces the recovery guidance without claiming completion, leaving Results clears the GTK row, and the marking radio retains focus during settlement. In the isolated Orca session use PCM capture with a speaking focus control, then repeat with Orca speech disabled. The GTK notification role has no polite priority setting. An ordinary save can settle before Orca reads the superseded saving label.

**Settings that need no native code.**

- **Devtools.** Off in release: the `devtools` cargo feature is never enabled and `devtools: false` is set (spike: the release context menu has no Inspect item).
- **Reload.** The snapshot restores ordinary reloads. On Linux, F5, Ctrl+R and Ctrl+Shift+R did nothing in the spike.
- **Context menu.** The default offers Back, Forward, Stop and Reload (spike). The shell suppresses `contextmenu` outside the response editor; B3.5 decides inside it.
- **Fullscreen.** Uses the HTML Fullscreen API if exposed. On WebKitGTK, Escape leaves fullscreen before the page sees it (spike).
- **Capabilities.** `capabilities/` holds exactly one file, `main.json`, naming window `main` and that one permission. A config test asserts the directory listing and the file's content.

**Reason.** Everything listed is Rust-side and exposes no command we wrote. The single permission lets the page change only its own zoom.

**Alternatives considered.**

- Zero permissions, with app-level zoom (CSS `zoom` on the root and our own key handling). One step table everywhere and it works in the browser build, but it puts zoom arithmetic into annotation anchoring, the line reader and every viewport-unit rule, and changes how 0001 section 13 tests zoom. Rejected for now. B2.7 (#88) may choose it; then the permission and `zoomHotkeysEnabled` go away and the capabilities directory is emptied.
- A blanket navigation veto. It blocked Linux export (spike). Rejected.
- A broad `blob:` allowance, or a file or dialog plugin for export. Gives a chosen path and a confirmed result, at the price of two plugins and scoped permissions against one hook that keeps the page code identical in browser and app. Rejected.
- A hand-written lock file instead of the single-instance plugin. No dependency and no D-Bus, but it cannot focus the existing window. Rejected.
- A navigation guard as a plugin, with the window created from config only. Works, but there is no plugin hook for downloads. Rejected.

**Costs to know about.**

- The first zoom keypress per launch logs one `connect-src` violation for `ipc://localhost` before Tauri falls back (spike). The app must not treat it as an error, and tests allow exactly that one.
- Zoom steps differ: 20% steps from 20% to 1000% on WebKitGTK (source: `zoom-hotkey.js`).
- The page cannot learn whether the export finished or its final name.

## 4. Storage

**Ruling.** Stay on `localStorage` with the keys `apcy:v1:*`, behind the B0.5 adapter. No file plugin. 0001 section 5 stands except where this section amends it.

**(a) Stability across updates.** Records live in the webview data folder, keyed by the bundle identifier and the origin. The identifier is `dev.apcyprep.practice`.

| Platform | Location | Basis |
|---|---|---|
| Linux | `~/.local/share/<identifier>/localstorage/tauri_localhost_0.localstorage` | spike |
- AppImage replacements retain storage when they keep the profile and origin. The config test freezes the identifier, absence of profile and data directory overrides, and the Linux scheme. The webview uses persistent storage.
- A Tauri version bump is neither a migration nor proof of compatibility. It must pass the `self.origin` and storage-round-trip assertions of the smoke first.
- Development and smoke builds use the identifier `dev.apcyprep.practice.dev` and never touch real attempts.
- Export and import of attempt files remain the only supported way to move data. Moving to another origin, profile or user, clearing data, or an uninstall that removes the data folder can strand records.
- "Chromium gives all local files one shared storage area" now applies to the `file://` development mode only.

**(b) `localStorage` or a file.** `localStorage`. A file adapter needs IPC, is asynchronous, cannot run in the browser build, and doubles the adapter test matrix. The adapter boundary keeps that door open.

**(c) Crash survival.**

- The durability bound is the adapter's 250 ms coalescing window plus the engine's commit delay, stated that way everywhere and never as 250 ms alone. The largest loss observed was 393 ms, on a kill of the app and both WebKit helpers together (spike, below).
- `pagehide` and `beforeunload` writes at window close were not persisted on WebKitGTK (spike). They are best effort; no rule may depend on them. Ordinary edits still flush at most 250 ms apart while dirty (the coalescing window, which is not by itself a durability bound), and immediately on a phase or section change, on exit and on visibility loss.
- Measured on WebKitGTK with a write every 100 ms (spike): clean close lost 22 ms; SIGKILL of the app lost 2 to 38 ms; SIGTERM lost 31 ms; SIGKILL of the app and both WebKit helpers lost 115 to 393 ms. After ten SIGKILLs and one SIGTERM the store opened every time with earlier records intact. One further forced exit one second after a write recovered that write (spike).
- A crash may skip every lifecycle event. On restart the adapter resumes the newest valid persisted record, restores the clock high-water mark, and reconciles deadlines before input. The adapter writes the attempt record first, in one replacement, and then its derived index; at startup it rebuilds the index from the prefixed keys, keeps corrupt, newer or unmatched attempts with a readable status, and never lets an older revision replace a finished attempt. Forced termination is tested separately from orderly close.
- `saved` means storage accepted a write. The webview commits to disk later. The coalescing window bounds scheduled application work only; nothing promises zero loss, an fsync, or any bound after power failure. Export is the portable backup.
- Timers are unaffected, because they are deadlines.
- Power loss and an in-place AppImage upgrade remain open. A Rust close hook remains an option if a repeatable loss at orderly close warrants it.

**Other rules.**

- One instance only. With a session bus the second launch exited and the first got the callback (spike). Without a bus the plugin is inert and two instances ran; a counter that both should have incremented advanced once (spike, not investigated further). The browser build keeps 0001's read-only takeover rule and B0.6's revision rule is the backstop in both; the README names the limit.
- Quota on WebKitGTK: between 5.2 and 5.3 million UTF-16 code units, then `QuotaExceededError` with earlier records readable (spike). The 0001 budgets stand.

**Reason.** The engine and adapter stay identical in the browser build and the app, writes stay synchronous, the native surface stays empty, and the measured loss on a hard kill is under half a second on the one engine tested.

**Alternatives considered.** The store plugin, or a Rust journal with `fsync`: strongest durability, rejected for the reasons in (b) and revisited only on a demonstrated quota or durability failure. IndexedDB adds asynchronous access with the same engine commit behaviour.

## 5. Keyboard, focus and windowing

**Ruling.**

| Setting | Value |
|---|---|
| Product name and window title | `Practice Exam` (R14). The source is the text catalogue; a test checks parity between the catalogue, `<title>` in `index.html` and `tauri.conf.json`. The dev overlay's product-name suffix is a defined dev-only exception to that parity. No mark that `apcy guard` forbids |
| Default inner size | 1280×768 logical px, centred, `preventOverflow: true` so a smaller work area clamps it |
| Minimum inner size | 960×540 |
| Resizable, maximizable | yes |
| Start fullscreen or maximized | no |
| Theme | `Light`, with `color-scheme: only light` in CSS |
| Menus | no native menu |
| Decorations | the platform's own title bar |

- Linux uses the Ctrl-based shortcuts. The browser keymap retains platform-specific bindings.
- The shell's key handler matches Tab by `code`, because Shift+Tab arrived with `key` `Unidentified` under injected input on WebKitGTK (spike; check on a physical keyboard in B2.6).
- The dispatcher is the one in 0001's shell: capture phase, exact modifiers, physical digit codes where Shift or Option changes the glyph, and no action during IME composition, AltGraph, in editable targets the editor owns, or under a modal scope. It prevents default only for handled actions. #87 generates the keymap and the help list from the clean spec.
- Every shortcut action also has a visible control, because some chords cannot be delivered (below).
- Zoom is the webview's page zoom through `zoomHotkeysEnabled` (section 3). 0001 section 13 keeps its method: zoom tested by shrinking the effective CSS viewport.
- No custom title strip, no forced fullscreen, no native menu on Linux. No system-wide shortcut grab.

**Evidence.**

- Linux (spike): every one of these reached the page as `keydown` and the webview acted on none: F6, Shift+F6, Ctrl+Alt+T/R/V/O/G/X/B, Ctrl+Alt+Shift+D, Ctrl+Alt+1, Ctrl+Shift+1, F1, F3, F5, F7, F10, F11, F12, Ctrl+P/F/G/U/S/O/N/T/W/L/R, Ctrl+Shift+I, Alt+Left/Right, Backspace, Escape. Spike B, with OS-level event injection and no desktop environment present, delivered only a subset: F6, Shift+F6, F5, Ctrl+Alt+T, Ctrl+Alt+Shift+D, Ctrl+Alt+G/V, Ctrl+Shift+1, Ctrl+=, Ctrl+0 and Ctrl+R. With zoom enabled, Ctrl+=, Ctrl+- and Ctrl+0 zoom.
- Inner size was exactly 1280×768 and a resize to 600×400 was clamped to 960×540 (spike).
The browser keymap also uses the Windows and macOS keyboard notes under this heading.

**Not deliverable by any app; B2.6 (#87) lists them in the shortcuts help.**

- Desktop grabs on Linux: Ctrl+Alt+T opens a terminal on GNOME and KDE; KDE's clipboard tool takes Ctrl+Alt+X and Ctrl+Alt+R by default (unverified).
- Windows: Ctrl+Alt equals AltGr on many layouts and may type a character.
- macOS: F6 may need Fn, depending on the keyboard setting.

**Unverified.** The Linux smoke covers delivered keys on its display server. Physical keyboard and desktop grabs remain open.

**Alternatives considered.** Starting maximized or fullscreen and using a custom frame. The shipped window uses native decorations and begins at its default size.

## 6. Rendering fidelity

**Ruling.**

**Fonts.** In a release build every one of the three roles resolves to a vendored WOFF2 face first; the build fails if a role has none. The families are decided by #73 (B0.4) under 0001 section 8. Each vendored face records version, source hash, face, weight and italic coverage, and its real licence. No `local()`, no system face ahead of ours, no data URI. 0001's "system stacks until the spec names families" applies to development builds only. The UI uses no system emoji or symbol font (icons are our SVG). A student's typed text in another script may fall back to system fonts. Tests wait for `document.fonts.ready` and for explicit `document.fonts.load` on representative text, and verify the loaded faces.

**Feature floor.** The browser compatibility target stays Safari 16.4 and Chromium 111. The desktop build uses its bundled WebKitGTK. esbuild's target becomes `['es2020', 'safari16.4', 'chrome111']`, which also lowers CSS nesting.

- Inside the floor: cascade layers, `:has()`, `:focus-visible`, container queries, `dvh`, `color-mix()`, `inert`, `<dialog>`, Grid and Flex with explicit minimums.
- Outside the floor, allowed only behind feature detection with a tested fallback: CSS Custom Highlight API (B2.3's choice, with a text-run fallback), subgrid (Chrome 117, above the Chromium 111 floor; detected with `@supports`), popover, `text-wrap: balance`, `scrollbar-gutter`, anchor positioning, view transitions.
- All of both lists are present in WebKitGTK 2.50.6 (spike A only; spike B did not test the feature lists).

**Both engines in the visual checks.** Playwright's Chromium and WebKit projects both run the conformance suite and both are required (section 7).

**Engine-difference rules for B1 and B4.**

- Conformance asserts fixed-geometry boxes and computed styles within the tolerances the clean specs give, never line-wrap positions. Glyph advances differ between DirectWrite, CoreText and FreeType. Screenshots per engine are evidence, with no pixel-equality gate and no committed baselines.
- Line heights are set in px, as 0001 already requires for measured values. Scrolling children carry `min-height: 0` and `min-width: 0`; the root is sized at 100%; geometry never depends on a transform.
- Form controls, scrollbars, focus rings and selection colours are styled explicitly; none is left to the engine or the GTK theme. Nothing relies on a particular scrollbar width, on font smoothing, or on viewport-height quirks.
- The test jobs record the actual engine version they ran against (WebKitGTK and Playwright's browser engines). A `4.1` API suffix does not state CSS support.

**WebKitGTK quirks.**

| Quirk | Basis | Handling |
|---|---|---|
| Missing asset answers with `index.html` | spike, source | loader rule in section 1 |
| `pagehide` writes at close are lost | spike | section 4 |
| Shift+Tab reports `key` `Unidentified` | spike | match by `code` |
| Default context menu has Back and Reload | spike | suppressed outside the editor |
| Blank or crashing window with some NVIDIA and Wayland stacks, and blank output under virtual displays | unverified | AppRun disables compositing and the DMA-BUF renderer by default. `PRACTICE_EXAM_RENDERER=gl` enables compositing with bundled Mesa software rendering. |
| Timers suspended after about five minutes hidden | Tauri schema text | deadlines already cope |
| Follows the system dark theme | unverified | theme pinned to light |
| Hinting follows fontconfig, so advances vary by machine; non-overlay scrollbars; X11 and Wayland differ | unverified | no wrap assertions; explicit scrollbar styling; one Wayland spot check |
| AppImage freezes its own WebKitGTK at build time | spike | accepted; the app is offline |

**Reason.** The browser checks protect layout and behaviour across both engine families. Bundling one desktop engine fixes the runtime and its rendering dependencies for every supported host.

## 7. Testing

**R20.** Chromium and WebKit Playwright projects are required; Firefox is dropped. R20 replaces R13. R13 held Chromium required and Firefox and WebKit non-blocking; WebKitGTK is the desktop engine and WebKit remains required for browser coverage. Wherever R13 is cited, including the tracker and issues #72 and #97, it is read as superseded.

**Ruling.** Playwright projects against the browser build:

| Project | Host | Status | Scope |
|---|---|---|---|
| `chromium-http` | static server | required | the full suite |
| `chromium-file` | `file://`, path with spaces and non-ASCII characters, network attempts failing | required | the offline subset, enumerated below |
| `webkit-http` | static server | required | the full suite |
| Firefox | | dropped | |

- The full suite means every Playwright spec: conformance, behaviour, robustness and #97's scenarios. `chromium-http` and `webkit-http` each run all of it.
- The `chromium-file` subset is exactly these eight checks, and nothing else runs from `file://`: (1) the app boots from a path containing spaces and non-ASCII characters; (2) the catalogue lists the fixtures; (3) one exam's questions load on demand; (4) answers are not loaded before results; (5) CSP refusals (inline script, `eval`, inline style attribute, `fetch`); (6) no network attempts, any request failing the test; (7) a storage round-trip; (8) fonts load by relative URL.
- Both HTTP projects run the same visual assertions at the three required viewports of #72 and at the layout checks 1280×768 and 960×540, plus #97's scenarios, seeded clock and robustness cases, with traces and screenshots outside the tree (0001 section 9).
- Playwright's WebKit is not a substitute for the real webview. A WebKit pass is never desktop evidence.
- R20 retires 0001 section 14's assignment to B0.3 of Firefox and WebKit `file://` verification (storage scoping, font loading by relative URL, handling of the policy tag). `file://` is a Chromium-only development mode; WebKit is tested over HTTP, and the Linux AppImage is tested by the desktop smoke on the Tauri origin.

Desktop checks run locally against both AppImages on Ubuntu 22.04, Debian 12, Fedora 45 and Alpine 3.25.1, plus an off-screen Fedora 45 KDE Plasma 6 Wayland session. The 46-check Linux development smoke runs the extracted development AppImage through its own AppRun with the matching WebKitWebDriver. The release checks verify the packaged catalogue and rendered page, including the expected empty state until exams are cleared.

- The smoke client is our own small W3C WebDriver script over `fetch` (`app/desktop-smoke/`). It adds no dependency. Its probes run through WebDriver `execute`; no test hook enters the bundle.
- It runs against a build of the development `dist/` (fixtures) with the `.dev` identifier, in an isolated profile, bound to loopback, with a timeout, explicit assertions and teardown. The release AppImage gets its own launch-and-list check. Evidence uses synthetic attempts only.
- It asserts: title, `self.origin`, `isSecureContext`, inner size and minimum, both fixtures listed (8 and 60 questions), `eval` and inline script blocked, no external traffic, loaded fonts, a storage round-trip across a relaunch, delivered keys (F6 and one chord of each family), zoom, an export file in a temporary Downloads folder and its reimport through the file input (the export and reimport check #75 requires),  denied external navigation and popup, a non-download blob unable to replace the UI, a second launch exiting, and the kill test of section 4. OS-level key events, not WebDriver injection, are used for menu and accelerator checks.

**Reason.** Playwright covers layout and behaviour on both engine families. The native smoke exercises the real origin, storage and shell hooks. The host matrix also verifies the bundled loader and a clean launch on each distribution.

**Evidence (spike).** The smoke script ran in 3.05 s: two launches, title, origin, rect 1280×768, typing into a field, a screenshot, and the storage token present after restart.

## 8. Build and CI

**Ruling.**

**Toolchains, exact and pinned** (versions as the registries reported on 2026-12-17):

| Tool | Pin | Where |
|---|---|---|
| Node | 26.15.0 (LTS) | `app/.node-version` |
| pnpm | 12.29.0 | `packageManager` |
| Rust | 1.100.1, with `rustfmt` and `clippy`, minimal profile | `app/src-tauri/rust-toolchain.toml` |
| `tauri` | `=2.13.1` (needs Rust 1.92) | `Cargo.toml` |
| `tauri-build` | `=2.8.1` | `Cargo.toml` |
| `tauri-plugin-single-instance` | `=2.5.5` | `Cargo.toml` |
| `@tauri-apps/cli` | `2.13.1`, exact, dev dependency | `app/package.json` |
| WebKitWebDriver | from the same locked Alpine WebKitGTK APKs | local verification kit |

The checked-in lockfiles govern both stages. Node produces both dist trees and the icons with pnpm offline and frozen. Alpine's own Rust and Cargo must match the toolchain pin. Cargo embeds the checked assets with `--release --locked --offline` and the default `custom-protocol` feature. The product build assembles the AppDir directly and uses the pinned AppImage runtime and Alpine's locked `mksquashfs`.

**Local verification.** `tools/desktop-linux.sh` and `tools/verify_local.py` provide the evidence for #132. The workflow runs independent Node checks and an optional Linux job using the same desktop command. The hosted job can skip Plasma when no DRM render node is present. Local final release intake ties evidence to the exact commit and AppImage. A hosted Actions run is optional.

**Release.** The sole product is an unsigned Linux x86-64 AppImage. Attach it at A7.4 (#69) after the licence and native release gates. The release-content check rejects fixtures, the gallery and source maps. There is no updater.

**Licences (amends 0001 section 7).** The web bundle and font allowlists stand. Rust crates may also be MPL-2.0 (unmodified), Unicode-3.0 or Zlib. Generate the Rust notices from the locked Alpine-target graph. Generate the library inventory from the APK database and require the reviewed SPDX terms and bundled texts. Package-supplied notices and copyright files travel with the standard texts and combined web and Rust notices. See D8 in the amendment.

**No-Python gate (R18).** `app/scripts/check-no-python.mjs` is a Node script, so the checker is itself not Python. It grows in three steps: #71 adds it with the path, shebang and metadata rules over `dist/`; B0.7 expands it to the native binary and every bundle; A7.2 (#67) is the cross-release R18 owner and runs it over the final release archive and the study PDFs. Its full scope is fail-closed and covers the allowlisted `dist/` used for embedding and the exact final artifacts:

1. **Extraction.** Independently inspect the sealed AppImage SquashFS and its launcher in the release verification. Unreadable or missing inputs fail closed.
2. **Paths**, case-insensitively: `*.py`, `*.pyc`, `*.pyo`, `*.pyd`, `*.pyw`, `*.pyz`, `*.whl`, `*.egg`, `__pycache__`, `site-packages`, `dist-packages`, `*.dist-info`, `*.egg-info`, `pyvenv.cfg`, `pyproject.toml`, `uv.lock`, `requirements*.txt`, a base name starting `python`, `pythonw`, `libpython` or `pip`, and `Python.framework`.
3. **Launchers and scripts.** Check the AppImage launcher, executable scripts, shebangs and launcher metadata.
4. **Binary signature and provenance.** Check ELF dependencies, symbols and frozen-runtime markers. Reconcile file hashes and APK owners against the inspected payload.
5. **Dependency metadata.** Scan the resolved inventory and compare it with the shipped closure.
6. **Installed tree.** The extracted contents are compared with a clean installed tree of the same AppImage; any difference must be explained. The shipped filenames and hashes are verified against the scan report before promotion.
7. **PDFs.** Every study PDF's attachments, actions and embedded streams are inspected with a PDF parser, recursing into embedded PDFs, and the release archive around the PDFs is scanned.

- A unit test feeds the script negative fixtures and requires each to fail: a nested `.pyc`, a renamed interpreter, a `libpython` import, a package dependency, an unreadable payload, and a PDF with an embedded PDF attachment that carries one of the above. A dev-only Python validator in the repository and ordinary prose that mentions Python must pass; build and dev tooling may stay Python.
- It scans the shipped closure, not the CI machine.

**Historical evidence, superseded build.** The original spike passed its shell path, shebang, dependency and package metadata checks for the Debian package and AppImage in section 11. That evidence applies to the original artifacts.

## 9. Repository layout

**Ruling.**

```text
app/
├── src-tauri/
│   ├── Cargo.toml, Cargo.lock, rust-toolchain.toml, build.rs
│   ├── tauri.conf.json          frontendDist "../dist"; no devUrl; no before* commands
│   ├── tauri.dev.conf.json      overlay: identifier "dev.apcyprep.practice.dev", product name suffix
│   ├── tauri.android.conf.json  overlay for the Android shell (#541): label and page folder
│   ├── capabilities/main.json   the one permission
│   ├── src/lib.rs               window, two hooks, single instance; Android loads it as a library
│   ├── src/main.rs              calls the library
│   ├── icons/                   generated; git-ignored
│   ├── permissions/             written by build.rs; git-ignored
│   ├── gen/android/             the Android project, committed; its build output is git-ignored
│   ├── gen/schemas/             generated; git-ignored
│   └── target/                  git-ignored
├── desktop-smoke/               WebDriver smoke script and its helper
└── scripts/                     adds check-no-python.mjs, check-desktop-config.mjs
```

- `src-tauri/` sits inside `app/` because the Node project root is `app/` and the CLI looks for it there. No Rust dependency enters the browser build or #71's path.
- `frontendDist` is `../dist`. Explicit package scripts make the order visible instead of `beforeDevCommand` and `beforeBuildCommand`:
  - `pnpm desktop:dev-build` = `pnpm build`, then `tauri build --no-bundle --config src-tauri/tauri.dev.conf.json -- --locked`
  - `pnpm desktop:build` = `tools/desktop-linux.sh release`, with a frozen web stage and a direct offline Cargo build
- `dist/` is cleaned between modes. The release-content check makes it impossible to package a development `dist/`.
- The app icon is our own SVG at `app/src/assets/own/app-icon.svg`. `tauri icon` generates the Linux icons at build time (spike: SVG input accepted). Starter icons, demo commands and starter permissions are never committed.
- `apcy guard` skips `app/src-tauri/target`, `app/src-tauri/gen/schemas`, `app/src-tauri/icons` and the build output under `app/src-tauri/gen/android`, and scans the committed Android files: it walks git-ignored folders, rejects PNG files outside two paths and reads every file under `app/` as text, so `.gitignore` alone does not exempt generated files. The change is a small A0 issue (section 13).
- `CARGO_TARGET_DIR`, Playwright output and screenshots may live outside the repository.
- The Linux title comes from the text catalogue (section 5).
- `check-desktop-config.mjs` is the config-freeze test: identifier, scheme, no `dataDirectory`, no `profileIdentifier`, the CSP string against the meta tag, `capabilities/` holding `main.json` alone, and `withGlobalTauri: false`.

**What changes in B0.2 (#71).** Its scope stays the browser build, with these edits:

- esbuild target as in section 6;
- the policy string single-sourced;
- a lint rule forbidding `@tauri-apps/*` imports and `__TAURI*` references in `app/src`;
- a loader unit test for "loaded but not registered";
- Node and pnpm pins as in section 8, relative asset paths, `.gitignore` entries for the three generated folders;
- the initial `check-no-python.mjs` (path, shebang and metadata rules over `dist/`, with negative fixtures), run by the `app` job; B0.7 expands it to the native bundles and A7.2 (#67) to the final archive and the PDFs;
- a catalogue entry for the native title;
- the acceptance line about `file://` stays, read as the Chromium development mode.

**Reason.** The layout follows Tauri's default so the CLI needs no path arguments, and explicit scripts make it impossible to package the wrong `dist/` by accident.

**Alternatives considered.** A top-level `desktop/` folder (cleaner separation, but the CLI then needs a path on every call and `frontendDist` crosses projects). A Cargo workspace at the repository root (nothing else is Rust). `beforeBuildCommand: pnpm build:release` (hides the order and makes the development-content smoke build awkward). Embedding the whole `app/` folder (risks shipping source, caches or answers outside the agreed files). Committing the generated icon set under `app/src/assets/own/` (passes the guard, but binary copies drift from the SVG).

## 10. Amendments to 0001

| Section | Old rule | New rule |
|---|---|---|
| Summary | The app is a static site that runs from `file://` with no network. | The app is a static site shown in a Tauri 2 window from its own origin, with no network. The same `dist/` opens from a local static server and, in Chromium, from `file://`, for development and tests only. |
| 1, ruling | `target: es2020` | `target: ['es2020', 'safari16.4', 'chrome111']` |
| 1, reason | Module scripts and dynamic import are blocked from `file://`. | Still true for `file://`. They load on the Tauri origin, but the rule stands so one `dist/` serves every host. |
| 1, toolchain bullet | Node 24 or later, CI pins the major; pnpm pinned. | Exact pins: Node 26.15.0, pnpm 12.29.0, Rust 1.100.1, with locked installs (section 8). |
| 1, build modes | `pnpm build` and `pnpm build:release`. | Unchanged, plus `desktop:dev-build` and the Alpine `desktop:build` (both use locked Cargo builds), and a release-content check that refuses fixtures, the gallery and source maps in a packaged `dist/`. |
| 1, policy bullet | The meta tag stays only if the Firefox and WebKit smoke jobs pass with it. | The policy string has one source. It is written to the meta tag and to `app.security.csp`; a test asserts they are identical. It stays unconditionally. |
| 1, globals bullet | One global, no test hooks. | Unchanged, plus: no `@tauri-apps/*` import and no `__TAURI*` reference in `app/src`; lint enforces it. |
| 3 | Plain CSS; measured values in `px`. | Unchanged, plus `color-scheme: only light`, and nesting lowered by the new target. |
| 4, reason | `fetch` and XHR of a sibling file fail from `file://`. | Also: on the Tauri origin they are refused by `connect-src 'none'`. |
| 4, loader bullet | Rejects on `error` (file missing) or when the key is absent. | Unchanged, plus: in the desktop host a missing file fires `load` because Tauri answers with `index.html`; key absence is the authoritative signal and both paths are tested. |
| 5, reason | Durable from `file://` in Chromium; a flush on `pagehide` completes. | Durable on the Tauri origin in the webview data folder. A `pagehide` write at window close is not persisted on WebKitGTK. |
| 5, shared-storage bullet | Chromium gives all local files one shared storage area. | Applies to the `file://` development mode only. In the app, storage belongs to the identifier and origin; a config test freezes the identifier and Linux origin and rules out data directory or profile overrides. |
| 5, flush bullet | Section transitions, exit, `pagehide` and visibility loss force a flush. | Any phase change (section transitions and a response locking included), exit and visibility loss force a flush. `pagehide` is best effort and no rule depends on it. The durability bound is the 250 ms coalescing window plus the engine's commit delay, never the window alone (393 ms was the largest loss measured on WebKitGTK). |
| 5, index and recovery | Keys `apcy:v1:index` and `apcy:v1:attempt:<attempt-id>`; no write order, and no rebuild of the index, is stated. | Write the attempt record first, then the derived index; rebuild the index from prefixed keys at startup; keep corrupt or newer records with a status; never resurrect an older revision over a finished attempt. `saved` promises no disk commit. |
| 5, writer bullet | A superseded window becomes read-only. | Unchanged for the browser build. The desktop app allows one instance and denies new windows. |
| 11, last bullet | On `superseded` the adapter dispatches `setReadOnly`; "continue here" reloads the newest record and dispatches `continueHere`. | Unchanged in the engine and the browser build. On desktop, single instance and one window mean `superseded` is not expected; the read-only takeover stays as the backstop only. |
| 5, export bullet | Blob and anchor with `download`; moving the distribution may make records unavailable. | Same page code. In the app, the navigation guard allows only the entry URL and own-origin `blob:` URLs marked `#attempt-export`, and the download hook saves only those to Downloads under a shell-built name; the page does not learn the result. |
| 5, persistence across installs | Moving or copying the distribution may make earlier records unavailable in some browsers. | Records survive an update or a reinstall only when the profile and origin are retained (same identifier and scheme, data folder kept). An uninstall that removes app data deletes them. Export and import remain the portable path. |
| 7, ruling | Allowed licences: MIT, ISC, BSD-2-Clause, BSD-3-Clause, Apache-2.0, 0BSD. Notice travels with `dist/`. | Same for the web bundle. Rust crates in the shell may also be MPL-2.0 (unmodified), Unicode-3.0 or Zlib. A native inventory fails distribution on any unreviewed licence. The notice file covers them and travels inside every installer. The AppImage may carry unmodified LGPL system libraries with their copyright files. |
| 7, tables | No native dependencies. | Add shipped: `tauri` 2.13.1, `tauri-plugin-single-instance` 2.5.5. Add development: `tauri-build` 2.8.1, `@tauri-apps/cli` 2.13.1, `tauri-driver` 2.2.0. |
| 8, tokens bullet | Until the spec names families the roles resolve to system stacks. | True for development builds. A release build fails unless every role has a vendored WOFF2 face. |
| 8, last bullet | If the Firefox or WebKit smoke job shows a face failing to load from `file://`, the faces move into the stylesheet as data URIs; that change also adds `data:` to `font-src` in the policy tag. | Deleted. Faces load by relative URL on every shipped and tested host. `data:` is never allowed. |
| 9, ruling | R13 is fixed: Chromium is the required browser in CI; Firefox and WebKit run as non-blocking smoke jobs. | R20: Chromium and WebKit required; Firefox dropped. |
| 9, serving bullet | E2e runs over a static server and from `file://`. | Chromium: both. WebKit: static server. Plus the desktop smoke of section 7 against the real build. |
| 9, robustness list | Reload at each durable phase, blocked storage, quota failure, and so on. | Add a forced-termination case, a missing-script-fires-`load` case, and the export and navigation-guard cases. |
| 10 | Answer data ships in `dist/exams/<exam-id>.answers.js`. | Same file, embedded in the app binary. Still no claim of secrecy. |
| 12, text catalogue | The catalogue holds every user-visible string. | Unchanged for the window title, which is read from it. The dev overlay’s product-name suffix is a development-only exception. |
| 12, tree | No `src-tauri/`. | Add `app/src-tauri/` and `app/desktop-smoke/`, and the two scripts, as in section 9. |
| 13 | Below the floor the page scrolls with a notice. | Unchanged. The window cannot go below 960×540, but zoom can: 200% in a 1280×768 window gives a 640×384 viewport. Zoom is the webview's page zoom. |
| 14, spike | Chromium-only spike. | Historical findings unchanged; supplemented by section 11 of this record. |
| 14, not verified | Firefox and WebKit storage scoping, font loading by relative URL and the policy tag from `file://` are left to the B0.3 smoke jobs. | R20 retires that assignment. Firefox is dropped; WebKit runs over HTTP only; `file://` is a Chromium-only development mode, and the Linux AppImage is tested by the desktop smoke. |
| 15, first paragraph | Vitest and Playwright under R13. | Vitest and Playwright under R20, which supersedes R13. |
| 15, item 2 | Relative URLs stand, with the fallback if a smoke job fails. | No fallback; see the row for section 8. |
| 15, item 6 | The release build can swap exams without rebuilding the app. | True for the browser build only. The desktop build embeds assets at compile time. |

## 11. Evidence

**Historical evidence from the original build.** The Alpine amendment supersedes the Debian package format and packaging path. Two Linux spikes ran on 2026-12-17, each with Tauri 2.13.1 and wry 0.58.2. Neither used the host's own libraries.

- **Spike A:** a rootless container (Debian 12, WebKitGTK 2.50.6, Rust 1.100.1, Node 24.24.0, Xvfb with openbox) built a page with the 0001 policy in both the meta tag and `tauri.conf.json`, a classic IIFE script, a catalogue script, an on-demand data script in the 0001 template, one WOFF2 face by relative URL and one by data URI. It added the single-instance plugin and produced both Linux bundles. The first release build took 44 s; the binary is 7.5 MB without the plugin and 9.9 MB with it.
- **Spike B:** Debian WebKitGTK 4.1 version 2.54.3 and Xvfb unpacked in user space with a private mount namespace, an unoptimized dev-profile build with `tauri-build` 2.8.1, `custom-protocol`, embedded HTML, the exact 0001 policy in config, and a fixed data directory reused across launches. An external script reported through the document title.

| Check | Result | Spike |
|---|---|---|
| Window | opens at inner 1280×768; a resize to 600×400 is clamped to 960×540 | A |
| Window size | the window used the requested dimensions | B |
| Origin | `tauri://localhost`, secure context, `__TAURI__` undefined | A |
| Origin | `tauri://localhost/` | B |
| Classic scripts, catalogue, injected data script | all load; a `__proto__` key in data changes no prototype | A |
| Classic scripts, catalogue, dynamic questions script | the catalogue listed 8; the dynamically loaded questions script ran | B |
| Missing data script | fires `load`, key absent (Tauri serves `index.html`) | A |
| Module script and `import()` | both load on the Tauri origin | A |
| `fetch` and XHR of a sibling file | refused by `connect-src` | A |
| `eval`, inline script, inline `style` attribute | blocked; CSSOM style changes apply | A |
| `eval`, dynamic inline script | `eval` threw; the inline script did not run | B |
| Fonts | relative-URL WOFF2 loads; data-URI face blocked by `font-src` | A |
| Policy delivery | both: each violation reported twice; Tauri's alone: once, same blocks | A |
| Policy delivery | config alone, then config plus the meta tag: same stored value and same script, CSS and negative results (no violation counts reported) | B |
| Generated capabilities with no capability file | `{}` | B |
| `localStorage` across restart | counter kept through 18 launches | A |
| `localStorage` across restart | value written in the first launch read in the second | B |
| Storage file | `~/.local/share/<identifier>/localstorage/tauri_localhost_0.localstorage` | A |
| Quota | 5,200,000 code units written, then `QuotaExceededError`; earlier record readable | A |
| Close events | `pagehide`, `beforeunload` and `visibilitychange` writes absent after a clean close | A |
| Loss, clean close | 22 ms | A |
| Loss, SIGKILL of the app | 2, 14, 29, 33, 38 ms | A |
| Loss, SIGTERM | 31 ms | A |
| Loss, SIGKILL of app and both helpers | 115, 354, 386, 388, 393 ms; store intact every time | A |
| Forced exit one second after a write | next process recovered it | B |
| Keys | every key and chord of section 5 reached the page; none acted on by the webview | A |
| Keys | OS-level injection delivered F6, Shift+F6, F5, Ctrl+Alt+T, Ctrl+Alt+Shift+D, Ctrl+Alt+G/V, Ctrl+Shift+1, Ctrl+=, Ctrl+0 and Ctrl+R to a focused window; no desktop environment present; not the full matrix | B |
| Reload keys | F5, Ctrl+R, Ctrl+Shift+R: no reload | A |
| Context menu | Back, Forward, Stop, Reload; no Inspect | A |
| `window.open` | `null` | A |
| External navigation | denied by the guard; page stayed alive | A |
| HTML fullscreen | 1920×1080, Escape restores 1280×768 | A |
| Blob download, no hook | nothing saved | A |
| Blob download, with hook | saved; a second file got ` (1)`; destination fell back to the working folder (no Downloads folder in the container) | A |
| Navigation guard allowing only the entry URL | saw `blob:tauri://localhost/<uuid>` and prevented export | B |
| Guard allowing the `#attempt-export` blob, with a Rust handler | success callback; file bytes exact | B |
| Zoom hotkeys | Ctrl+= gives 1066×640; four more give 640×384; Ctrl+0 restores; Ctrl+- gives 1600×960; one `connect-src` violation for `ipc://localhost`, then the fallback works | A |
| App-level CSS zoom | a root sized 100% at 2× measured 640×384 in a 1280×768 viewport; setting the root to 50% as well would halve layout space twice | B |
| Second instance, with session bus | exits 0; the first receives the callback | A |
| Second instance, no session bus | both run; a counter both should increment advanced once | A |
| WebDriver smoke | passes in 3.05 s, including the restart round-trip | A |
| Bundles | `deb` 3.79 MiB, depends on `libwebkit2gtk-4.1-0, libgtk-3-0`; AppImage 95.05 MiB, 414 files, carries WebKitGTK and GTK | A |
| Python scan | nothing in either bundle; none in `ldd` output | A |
| Crate licences | see section 8 | A |
| Crate licences | `option-ext` (MPL-2.0) and the ICU data crates (Unicode-3.0) in the normal non-proc-macro graph | B |

## 12. Not verified

- Real hardware and GPUs, GNOME, HiDPI, physical keyboard and desktop grabs, input methods, non-English locales and glyph coverage.
- A rebuild after loss of the kept APK cache, a Tauri version transition, an in-place AppImage upgrade with a real attempt, and power loss.
- The cause of the single-instance result without a session bus observed in spike A.
- Mounted FUSE and native Wayland qualification on a supported release host before release.
- Print dialog #307 and intermittent export #308 remain separate investigations. The Linux smoke covers the ordinary file-input and export/import path.

## 13. Follow-up work

**New issues to file.**

1. **B0.7 (#132).** Build and verify the Linux AppImage with the local pipeline, including the desktop smoke, native inventory and no-Python checks.
2. **B0.8 (#133), superseded.** The original Windows and macOS verification assignment retired with those targets. The Linux AppImage release keeps the clean upgrade and launch trials.
3. **A0.x: Teach `apcy guard` to skip `app/src-tauri/{target,gen,icons}`,** with a guard test.

**Rescope.**

- **B0.2 (#71):** the edits listed in section 9.
- **B0.3 (#72):** the three Playwright projects of R20; Firefox removed; WebKit required; the WebKit visual run at the required viewports; CSP and font assertions in both modes; helpers for keyboard and geometry.
- **B0.4 (#73):** decides the three font families and their licences, glyph coverage and the original app icon, with the release rule of section 6. It coordinates with the A1 series (the clean specs' named families and their licences); a role whose source is not open-licensed is an A1 gap to close by naming an open family, as 0001 section 8 says.
- **B0.5 (#74) and B0.6 (#75):** `pagehide` best effort; record-then-index writes and index rebuild; the multi-window rule is browser-only, with single instance on desktop; export depends on the shell's hook and import on a file input; #75's required export and reimport check is in the smoke list of section 7; the kill-test numbers; the Linux development smoke with forced termination.
- **B1.1 (#76):** the frame checks hold on both engines.
- **B2.3 (#84), B2.4 (#85):** annotation anchoring is checked under webview zoom and on WebKit.
- **B2.5 (#86):** show the licence notices; "exit" means back to home, and quitting is the window's close control.
- **B2.6 (#87):** match Tab by `code`; the list of chords the OS takes; fallbacks and visible controls; the Linux build uses the Ctrl-based keymap.
- **B2.7 (#88):** zoom is the webview's page zoom through `zoomHotkeysEnabled`; confirm steps and range in the Linux smoke.
- **B3.2 (#90):** optional fullscreen through the HTML API; the setup advisory still applies when zoomed.
- **B3.5 (#93):** clipboard and context menu in WebKitGTK and the required browser views.
- **B3.6 (#94):** completion and save text claims no export result.
- **B4.1 (#96):** exams are embedded by the Alpine Cargo build; the release-content check; the final manifest.
- **B4.2 (#97), B4.3 (#98), B4.4 (#99):** run on both Playwright engines; production-mode native smoke; the native gate uses the Linux AppImage and its release evidence.
- **A7.2 (#67), A7.3 (#68), A7.4 (#69):** A7.2 is the cross-release R18 owner: the no-Python gate on the final archive and the study PDFs, with the embedded-PDF fixture; the Linux AppImage in the release bundle, with README guidance for launch and the renderer option.
- **C0.1 (#100), C0.2 (#101):** the Rust shell, the app icon, the window title enter the audits.
- **Tracker (#1):** R13 is superseded by R20; the orchestrator updates the tracker's rule list.

## 14. Reconciliation

**Historical reconciliation from 2026-12-17.** Items 1, 3, 6, 8, 10, 11 and 15 are superseded where the Linux-only amendment changes an earlier scope, build, engine or gate. Both original answers agreed on the architecture: keep the IIFE and script-registered data, the `localStorage` adapter, the 0001 policy string delivered in config and meta tag, an empty command surface with a navigation guard and a download hook, a 1280×768 default and 960×540 minimum, no menu on Linux and Windows, bundled fonts, pinned toolchains with locked installs, no updater, unsigned artifacts, `src-tauri/` inside `app/`, a Node-driven smoke over WebDriver on Linux and Windows, and no Python in any artifact. They differed on the points below; the orchestrator ruled as follows.

1. **Windows scheme.** `useHttpsScheme: true`, pinned before the first kept build and never flipped (secure context guaranteed by the scheme).
2. **Zoom.** The webview's zoom with one permission; app-level zoom stays available to B2.7. The single `ipc` violation on first zoom is expected.
3. **macOS menu.** Tauri's default; custom only if B0.8 finds a collision.
4. **Single instance.** The Rust plugin on desktop; the browser build keeps read-only takeover.
5. **Navigation and export.** The stricter guard (entry URL plus marked own-origin blob) and a download hook that takes nothing from content; the page claims no result.
6. **Bundles.** Linux deb and AppImage on ubuntu-22.04; macOS universal dmg, ad-hoc signed; Windows nsis only with `embedBootstrapper`; no updater; artifacts per commit.
7. **Licences.** 0001 section 7 amended for Rust crates and AppImage libraries, with a native inventory.
8. **Testing.** R20 replaces R13; Linux smoke required; `desktop-smoke-windows` non-blocking until ten consecutive green runs on `main`; the macOS launch job must produce window and content evidence, plus a manual gate checklist.
9. **Build orchestration.** Explicit package scripts, no Tauri before-commands; the release-content check.
10. **Pins.** The exact pins of section 8.
11. **Feature floor and fonts.** Safari 16.4, Chromium 111, WebKitGTK 2.40; no release without vendored faces; the data-URI fallback deleted.
12. **No-Python check.** The wider scope, implemented as a Node script.
13. **Identifier and title.** `dev.apcyprep.practice`; "Practice Exam".
14. **Loader.** Key absence is the authoritative failure.
15. **Durability.** `pagehide` best effort; Windows kill test before release; the Rust close hook held in reserve.
16. **Guard.** `apcy guard` skips the generated folders; icons come from our own SVG.


## Amendment 2026-12-20: Linux-only Alpine AppImage

### Product and build

- **D1 — Scope.** Ship one x86-64 Linux AppImage with WebKitGTK. Windows, macOS and distro packages are retired. Keep Chromium and WebKit Playwright checks for the web build.
- **D2 — Build base.** Use Alpine 3.25.1 pinned by OCI digest. Alpine's Rust and Cargo must match `app/src-tauri/rust-toolchain.toml` at 1.100.1. Change both pins together. The Alpine stage uses its packages directly.
- **D3 — Stages.** Pinned Node and pnpm build the offline, frozen web assets and icons. The Alpine stage runs `cargo build --release --locked --offline` with the default `custom-protocol` feature. Fable's direct Cargo route used fewer inputs and demonstrated embedded release content at `tauri://localhost`.
- **D4 — Input storage.** Keep immutable OCI archives, signed APK indexes and packages, the pnpm store and metadata, Cargo registry and pinned tools in controlled storage. Verify the kept manifest before resolution. Use `apk-world.txt` for roots and `apk.lock` for the complete package versions and checksums. Installs run offline through signed indexes and compare the installed database with the lock. `relock` explicitly refreshes the cache and prints a reviewable diff. Astra demonstrated replay of the verified archives.
- **D5 — AppDir.** Assemble the AppDir, seal it with `mksquashfs` and the pinned static type-2 runtime, and start it with static musl AppRun. A small preload redirects WebKit helpers. Package files retain their APK bytes. Require all ELF dependencies to resolve in the AppDir, including a negative control, verify known RUNPATH entries, and check shipped package files against the APK database. The host supplies the kernel, procfs, random device, display and D-Bus sockets, fonts, time-zone data, and the app's data/cache and user-selected files. Libraries, including GL, come from the AppDir.

### Rendering and native verification

- **D6 — Graphics.** CPU painting is the default. AppRun sets `WEBKIT_DISABLE_COMPOSITING_MODE=1` and `WEBKIT_DISABLE_DMABUF_RENDERER=1`. Set `PRACTICE_EXAM_RENDERER=gl` to use the compositor on bundled Mesa llvmpipe. No GPU or hardware rendering is required for an exam. This replaces the original user-controlled DMA-BUF workaround.
- **D7 — Launch gate.** Run `tools/desktop-linux.sh` for development and release content on Ubuntu 22.04, Debian 12, Fedora 45 and Alpine 3.25.1, plus Fedora 45 with off-screen KDE Plasma 6 Wayland. Include the licence and build-time checks and run the 46-check development smoke against the AppImage. Run separate FUSE-mounted and native Wayland trials before release.
- **D9 — Image decoding.** Disable glycin's sandbox because it cannot start from the AppDir. The accepted use is decoding trusted bundled figures and GTK icons.
- **D10 — Printing.** Ship GTK's file backend only. Printing remains open in #307. CUPS waits for a working print path.
- **D13 — Size.** Accept about 148 MiB. Mesa and LLVM account for about 61 MB and removing them would require rebuilding Alpine packages.

### Notices, local gates and integration

- **D8 — Licences.** Generate the Alpine inventory from the APK database and replace the Ubuntu source-package review queue with an SPDX allowlist and one file of reviewed exceptions. Keep the locked Rust crate gate. Bundle standard SPDX texts and package-supplied notices and copyright files. Missing texts and ambiguous expressions block the build. Flite is BSD-4-Clause and the advertising acknowledgement goes in both `NOTICE.md` and the packaged notices. The WebKitGTK build links to it.
- **D11 — Local CI.** Use the desktop script's matrix and two AppImage SHA-256 lines for the PR, and `tools/verify_local.py` for `verified-content` and `verified-guard`. Keep the cheap Node job and one optional hosted Linux job using the same script. The hosted job may skip Plasma when it lacks a DRM render node. Local evidence is sufficient regardless of hosted Actions availability.
- **D12 — Integration.** Keep PR #159 on `integrate/132-desktop` and add the Alpine build above Sol's Linux-only rework at `51323f2`. Remove the Jammy build and its provenance restoration and package-review machinery, then squash-merge.

### Evidence and open trials

Fable's `spike/132-alpine-fable` at `ea29d1a` ran ten successful launches across the four distributions and off-screen Fedora 45 KDE Plasma 6.8.4 Wayland, with fixture and release content, including screenshots and process maps. Astra's `spike/132-alpine-astra` at `b51def4` independently ran the four guests including a Debian Plasma X11 session, and demonstrated replay from checksummed inputs. Their launch records are documented in the [native verification record](../app/native-verification.md). See section 12 for open trials and #308 for the export miss.

## Amendment 2026-12-25: Android and folder sync for the Trainer (#522)

The user asked on 2026-12-25 for "an Android app" and to "make progress able to be synchronized via syncthing". That request is the reason for this amendment. [0010](0010-trainer.md) holds the decisions. The rules below apply as the issues that build them land; until then the shell is unchanged.

- **D1, scope.** Besides the x86-64 Linux AppImage, ship one sideloaded arm64 Android APK that holds the Trainer and no mock content. `targetSdk` is 36 and nothing depends on Google services. The app is left out of cloud backup and device transfer (`allowBackup=false` and data extraction rules). Windows, macOS and distro packages stay retired. The Alpine build, D2 to D13, is unchanged; 0010 section 2.7 covers the Android build.
- **Native surface (section 3).** The page may call the 13 `trainer_*` commands of 0010 section 3.7, from `app/src/native/` only. They reach fixed paths in the app data directory and in the one folder the learner picks with the system's folder chooser. No fs, dialog, shell or other plugin is added, and no `__TAURI*` reference is allowed anywhere. The mock exam code still calls no Tauri API, and every other row of the section 3 table stands.
- **Capabilities.** The commands are declared in `build.rs`, so that Tauri refuses each one without a permission of its own. `capabilities/main.json` stays the only file. It lists exactly the zoom permission and one permission for each command, for window `main`. `check-desktop-config.mjs` freezes that list in the change that adds the commands (#537).
- **Exports (section 3).** A second marker, `#trainer-log-export`, saves the Trainer's log. The navigation rule and the download hook treat it as they treat `#attempt-export`, with one difference: the shell names the file `trainer-log-<local day>[-N].jsonl`.
- **Policy string.** Unchanged. Tauri's first call per launch tries `ipc://localhost`, which `connect-src 'none'` refuses, and then uses `postMessage` (source: `tauri-2.13.1/scripts/ipc-protocol.js`). The logged violation that section 3 accepts for zoom now comes from the first Trainer command, and commands sent together at the start each log one. On Android Tauri uses `postMessage` from the start.
- **Storage (section 4).** Mock attempts stay in `localStorage` under the rules above. The Trainer's log is files under `trainer/` in the app data directory, appended with `fsync` by our own commands, because an answer must survive a kill once the page shows it as saved. Section 4 (b) kept that door open. Neither store reads the other's data.
- **Two instances.** Without a session bus two instances can run (section 4). They share one private log. `append` with an expected size detects the other's write, and the log then reads it before trying again (0010 section 3.6).
- **Still no network.** No account, telemetry, remote scoring or update check. The app writes files into a folder; moving them between devices is another program's work.

## Amendment 2026-12-26: no Mesa driver in the AppImage

- **D6, graphics.** CPU painting is the only mode; `PRACTICE_EXAM_RENDERER` is removed. The web view offers no WebGL. GTK and WebKit still ask GLX and EGL for a display at every start and get none; AppRun keeps `LIBGL_ALWAYS_SOFTWARE=1`, so that Mesa tries no driver for the GPUs of the host.
- **D13, size.** Alpine's `libEGL` and `libGL` link Mesa's driver (`libgallium`), which links LLVM. The build compiles a library with the driver's name and symbols, each returning 0, and ships it instead, so LLVM and SPIRV-Tools are not shipped either. No Alpine package is rebuilt or changed. With the Flite libraries below and blocks of 128 KiB, the AppImage goes from 158 MB to 92 MB.
- **D8, notices.** The same for Flite, the speech synthesis library WebKit links: no Flite code is shipped, so its acknowledgement goes. Calling `speechSynthesis` ends the web process.
- **What would break.** Anything that needs a GL context ends the web process. WebGL is turned off for that reason. The launch matrix passes on X11 and on Plasma Wayland.
