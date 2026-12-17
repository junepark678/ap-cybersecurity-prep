# 0002: Tauri 2 desktop shell

- Status: accepted (2026-12-17), issue #112
- Amends: [0001](0001-exam-app-architecture.md) (every change is listed in section 10)
- Applies to: every issue in series B, and the release issues A7.2 to A7.4
- Room: clean. Written from the repository, issues #112 and #71, the Tauri 2.13.1 configuration schema and the published `tauri`, `tauri-runtime-wry` and `wry` sources, and the Linux spikes in section 11. No reference material was read.
- Authors: two designers answered independently, each with a Linux spike; the orchestrator reconciled them with 16 rulings (section 14). Where the answers agreed the shared position stands.
- Evidence labels: **spike** = observed in a Linux run (section 11); **source** = read in the published crate source or configuration schema at the stated version; **unverified** = general knowledge or reading only, listed in section 12.

## Summary

0001 survives almost intact. The page is still one esbuild IIFE with script-registered data and `localStorage`, and it calls no Tauri API. The shell is a Rust window of about fifty lines around it: a navigation guard, a download hook for attempt export, a single-instance guard, and one granted permission (page zoom). The same `dist/` still opens from a local static server and, in Chromium, from `file://`, for development and tests only. Installers are the only release artifacts.

Findings that change a rule in 0001:

1. A write made in `pagehide` at window close is not persisted on WebKitGTK, so the durability bound is the 250 ms coalescing window plus the engine's commit delay, never the window alone; a hard kill lost up to 393 ms (spike).
2. Blob-and-anchor export is silently dropped unless the Rust side registers a download hook, and a navigation guard that denies everything also blocks it (spike, source).
3. Tauri answers a request for a missing asset with `index.html`, so a missing data script fires `load`, not `error` (spike, source).
4. The shipped Rust crates and the AppImage carry licences outside 0001 section 7 (spike).
5. Two of the three shipped engines are WebKit, so R13 no longer fits. R20 replaces it (section 7).

## 1. Origin and assets

**Ruling.** Keep 0001 sections 1 and 4 exactly for the bundle: one classic IIFE script, one stylesheet, `exams/catalog.js`, on-demand question and answer scripts, all registering on `APCY_DATA`. No ES modules, no `fetch` of exam data. The window loads `WebviewUrl::App("index.html")` from the embedded `frontendDist`. The same `dist/` has four hosts:

| Host | Origin | Role |
|---|---|---|
| Tauri asset protocol, Linux and macOS | `tauri://localhost` | the shipped app |
| Tauri asset protocol, Windows | `https://tauri.localhost` (`useHttpsScheme: true`) | the shipped app |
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
- Assets are embedded in the binary at compile time. "The release build can swap exams without rebuilding the app" (0001 section 15, item 6) holds only for the browser build. A desktop release needs `tauri build` after any exam change.
- `useHttpsScheme` is `true`, set before the first build anyone keeps data in, and never changed afterwards (section 4). On Windows the secure-context property is then guaranteed by the scheme; the smoke still asserts `isSecureContext` (unverified on Windows).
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
| Window | `tauri.conf.json`, built in Rust from that config (`create: false` plus `WebviewWindowBuilder::from_config`) | the two hooks below attach only at build time |
| Navigation guard | `on_navigation`, rule below | CSP does not govern navigation; a stray link or drop must not replace the exam |
| Download hook | `on_download`, rule below | without it, attempt export does nothing (spike; `wry-0.58.2/src/webkitgtk/web_context.rs:318-360`, and wry cancels download actions without a handler on macOS) |
| New windows | `on_new_window` denies; `window.open` returns `null` (spike) | one window only |
| Single instance | `tauri-plugin-single-instance` 2.5.5, Rust only | two processes on one webview data folder do not share a live view of storage (section 4) |
| Page zoom | `zoomHotkeysEnabled: true` plus exactly one permission, `core:webview:allow-set-webview-zoom`, window `main` | UI-FRAME-08 requires keyboard zoom; on Linux and macOS Tauri implements it with an injected script that needs this permission |
| macOS menu | Tauri's default menu, left on | supplies the Edit roles; its accelerators (Cmd+Q, H, W, M, Z, Shift+Z, X, C, V, A, Ctrl+Cmd+F) collide with no required chord |

**Navigation rule.** `on_navigation` allows only (a) the exact app entry URL, compared as parsed scheme, host, port, path, query and fragment against the URL the window was created with, and (b) `blob:` URLs that parse with an inner origin exactly equal to the app origin, a path that is a generated UUID in the shape `crypto.randomUUID()` produces (canonical lowercase 8-4-4-4-12 hexadecimal), no credentials, and the fragment exactly `#attempt-export`. Everything else is denied: other documents, local files, dropped URLs, and any other blob, including one whose path is not a UUID. The marker routes a download and confers no trust.

**Download rule.** `on_download` accepts only URLs allowed by (b). It saves into the user's Downloads folder under a name the shell builds (a fixed stem, a timestamp, and a counter if the name exists), never overwrites, and never takes a path or name from content. The page claims no completion result: its text says where to look and nothing more. Import is a user file input (unverified on WebKit; B0.8).

**Tests of the rule, required before the shell ships on any platform.**

- A marked own-origin `blob:` URL (valid UUID path, `#attempt-export`) opened as a document, by link click, by script navigation and by drop, must not replace the UI: the exam page, its state and its timers stay in place. The same test runs for an unmarked blob, a blob of another origin, and a blob with a non-UUID path.
- A real export still succeeds through the download hook on the same build.
- If a platform lets such a document replace the UI, the shell does not ship on that platform until the document load is intercepted at the platform policy layer (the webview's own navigation or response policy, below `on_navigation`) or this record is amended with a revised export decision.
- How each backend preserves the fragment is unverified and checked on every platform (section 12). If a target cannot support this constrained flow, settle a scoped export change before shipping it; export is not silently dropped from #75.

**Settings that need no native code.**

- **Devtools.** Off in release: the `devtools` cargo feature is never enabled and `devtools: false` is set (spike: the release context menu has no Inspect item).
- **Reload.** Harmless by design, since 0001 restores from the snapshot, so it is a fidelity matter. Linux: F5, Ctrl+R and Ctrl+Shift+R do nothing (spike). Windows: `browserAcceleratorKeys: false`. macOS: no menu item offers it. The page does not consume reload keys. The Windows setting may also affect zoom keys (section 12).
- **Context menu.** The default offers Back, Forward, Stop and Reload (spike). The shell suppresses `contextmenu` outside the response editor; B3.5 decides inside it.
- **Fullscreen.** No native API. The HTML Fullscreen API works with no permission on WebKitGTK (spike: 1920×1080, Escape restores); wry enables it on macOS (source: `wry-0.58.2/src/wkwebview/mod.rs:451-458`) and Tauri handles it on Windows (source: `tauri-runtime-wry-2.14.0/src/lib.rs:5059`). Whether to offer a control is B3.2's. Escape leaves fullscreen before the page sees it.
- **Capabilities.** `capabilities/` holds exactly one file, `main.json`, naming window `main` and that one permission. A config test asserts the directory listing and the file's content.

**Reason.** Everything listed is Rust-side and exposes no command we wrote. The single permission lets the page change only its own zoom.

**Alternatives considered.**

- Zero permissions, with app-level zoom (CSS `zoom` on the root and our own key handling). One step table everywhere and it works in the browser build, but it puts zoom arithmetic into annotation anchoring, the line reader and every viewport-unit rule, and changes how 0001 section 13 tests zoom. Rejected for now. B2.7 (#88) may choose it; then the permission and `zoomHotkeysEnabled` go away and the capabilities directory is emptied.
- A blanket navigation veto. It blocked Linux export (spike). Rejected.
- A broad `blob:` allowance, or a file or dialog plugin for export. Gives a chosen path and a confirmed result, at the price of two plugins and scoped permissions against one hook that keeps the page code identical in browser and app. Rejected.
- A hand-written lock file instead of the single-instance plugin. No dependency and no D-Bus, but it cannot focus the existing window. Rejected.
- A navigation guard as a plugin, with the window created from config only. Works, but there is no plugin hook for downloads. Rejected.
- A custom macOS menu. More Rust for no gain over the default; reconsidered only if B0.8 finds a collision.

**Costs to know about.**

- The first zoom keypress per launch logs one `connect-src` violation for `ipc://localhost` before Tauri falls back (spike). The app must not treat it as an error, and tests allow exactly that one.
- Zoom steps differ: 20% steps from 20% to 1000% on Linux and macOS (source: `zoom-hotkey.js`), WebView2's own steps on Windows.
- The page cannot learn whether the export finished or its final name.

## 4. Storage

**Ruling.** Stay on `localStorage` with the keys `apcy:v1:*`, behind the B0.5 adapter. No file plugin. 0001 section 5 stands except where this section amends it.

**(a) Stability across updates.** Records live in the webview data folder, keyed by the bundle identifier and the origin. The identifier is `dev.apcyprep.practice`.

| Platform | Location | Basis |
|---|---|---|
| Linux | `~/.local/share/<identifier>/localstorage/tauri_localhost_0.localstorage` | spike |
| Windows | `%LOCALAPPDATA%\<identifier>\EBWebView\` | unverified |
| macOS | `~/Library/WebKit/<identifier>/WebsiteData/` | unverified |

- Installers and updates that keep the data folder retain them; an uninstall that removes app data deletes them. They are stable while four things never change, so a config test freezes them: `identifier`, `useHttpsScheme: true`, no `dataDirectory`, no `profileIdentifier`. The webview is never private.
- On Windows the HTTP and HTTPS schemes are distinct storage namespaces even with one WebView2 data directory (source: the Tauri configuration reference). The scheme is therefore pinned before the first kept build and never flipped. If it ever must change, the change needs a build of the old origin that can export, a validated import in the new origin, and written rollback steps; there is no automatic access across origins.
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
- Not measured: power loss, and any Windows or macOS engine. Chromium batches local-storage commits and its window may be seconds (unverified). A kill test on Windows is a release prerequisite; a multi-second result there is the trigger to revisit a file-backed adapter. A Rust close hook that evaluates a flush event in the page before closing (no IPC, about ten lines) is held in reserve for B0.6 if its tests show a real loss at close.

**Other rules.**

- One instance only. With a session bus the second launch exited and the first got the callback (spike). Without a bus the plugin is inert and two instances ran; a counter that both should have incremented advanced once (spike, not investigated further). The browser build keeps 0001's read-only takeover rule and B0.6's revision rule is the backstop in both; the README names the limit.
- Quota on WebKitGTK: between 5.2 and 5.3 million UTF-16 code units, then `QuotaExceededError` with earlier records readable (spike). The 0001 budgets stand.

**Reason.** The engine and adapter stay identical in the browser build and the app, writes stay synchronous, the native surface stays empty, and the measured loss on a hard kill is under half a second on the one engine tested.

**Alternatives considered.** The store plugin, or a Rust journal with `fsync`: strongest durability, rejected for the reasons in (b) and revisited only on a demonstrated quota or durability failure. IndexedDB: asynchronous with the same engine commit behaviour and no gain. Pinning `useHttpsScheme: false` (HTTP origin) was the alternative reading; rejected so that the secure context is guaranteed by the scheme and not by a smoke test.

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
| Menus | none on Linux and Windows; Tauri's default on macOS |
| Decorations | the platform's own title bar |

- Linux uses the Windows column of the spec's shortcut table.
- The shell's key handler matches Tab by `code`, because Shift+Tab arrived with `key` `Unidentified` under injected input on WebKitGTK (spike; check on a physical keyboard in B2.6).
- The dispatcher is the one in 0001's shell: capture phase, exact modifiers, physical digit codes where Shift or Option changes the glyph, and no action during IME composition, AltGraph, in editable targets the editor owns, or under a modal scope. It prevents default only for handled actions. #87 generates the keymap and the help list from the clean spec.
- Every shortcut action also has a visible control, because some chords cannot be delivered (below).
- Zoom is the webview's page zoom through `zoomHotkeysEnabled` (section 3). 0001 section 13 keeps its method: zoom tested by shrinking the effective CSS viewport.
- No custom title strip, no forced fullscreen, no menu on Linux and Windows. No system-wide shortcut grab.

**Evidence.**

- Linux (spike): every one of these reached the page as `keydown` and the webview acted on none: F6, Shift+F6, Ctrl+Alt+T/R/V/O/G/X/B, Ctrl+Alt+Shift+D, Ctrl+Alt+1, Ctrl+Shift+1, F1, F3, F5, F7, F10, F11, F12, Ctrl+P/F/G/U/S/O/N/T/W/L/R, Ctrl+Shift+I, Alt+Left/Right, Backspace, Escape. Spike B, with OS-level event injection and no desktop environment present, delivered only a subset: F6, Shift+F6, F5, Ctrl+Alt+T, Ctrl+Alt+Shift+D, Ctrl+Alt+G/V, Ctrl+Shift+1, Ctrl+=, Ctrl+0 and Ctrl+R. With zoom enabled, Ctrl+=, Ctrl+- and Ctrl+0 zoom.
- Inner size was exactly 1280×768 and a resize to 600×400 was clamped to 960×540 (spike).
- macOS (source): wry sets `tabFocusesLinks`, so Tab reaches buttons (`wry-0.58.2/src/wkwebview/mod.rs:586-588`).

**Not deliverable by any app; B2.6 (#87) lists them in the shortcuts help.**

- Desktop grabs on Linux: Ctrl+Alt+T opens a terminal on GNOME and KDE; KDE's clipboard tool takes Ctrl+Alt+X and Ctrl+Alt+R by default (unverified).
- Windows: Ctrl+Alt equals AltGr on many layouts and may type a character.
- macOS: F6 may need Fn, depending on the keyboard setting.

**Unverified, for the Windows smoke and the macOS checklist:** F6 and the chords in WebView2 with accelerator keys off; every chord and the Tab order on macOS; zoom on both; the Edit shortcuts exactly once in the response editor, including undo history, on macOS.

**Reason.** The defaults already deliver every required key on the platform tested, so the shell adds nothing that could take one away. The window sizes are the two numbers 0001 section 13 already rules.

**Alternatives considered.** A custom minimal macOS menu (more Rust for no gain over the default). No menu on macOS (breaks the clipboard keys; unverified, well known). Starting maximized or fullscreen (closer to the reference but hides the size the specs are measured at; left to B3.2 as an option through the HTML API). A frameless window with our own title bar (needs window permissions and drag regions). Native menus on Linux or Windows (a menu can consume chords before the page sees them).

## 6. Rendering fidelity

**Ruling.**

**Fonts.** In a release build every one of the three roles resolves to a vendored WOFF2 face first; the build fails if a role has none. The families are decided by #73 (B0.4) under 0001 section 8. Each vendored face records version, source hash, face, weight and italic coverage, and its real licence. No `local()`, no system face ahead of ours, no data URI. 0001's "system stacks until the spec names families" applies to development builds only. The UI uses no system emoji or symbol font (icons are our SVG). A student's typed text in another script may fall back to system fonts. Tests wait for `document.fonts.ready` and for explicit `document.fonts.load` on representative text, and verify the loaded faces.

**Feature floor.** CSS and JS must work in Safari 16.4, Chromium 111 and WebKitGTK 2.40. esbuild's target becomes `['es2020', 'safari16.4', 'chrome111']`, which also lowers CSS nesting. `bundle.macOS.minimumSystemVersion` is `13.0`.

- Inside the floor: cascade layers, `:has()`, `:focus-visible`, container queries, `dvh`, `color-mix()`, `inert`, `<dialog>`, Grid and Flex with explicit minimums.
- Outside the floor, allowed only behind feature detection with a tested fallback: CSS Custom Highlight API (B2.3's choice, with a text-run fallback), subgrid (Chrome 117, above the Chromium 111 floor; detected with `@supports`), popover, `text-wrap: balance`, `scrollbar-gutter`, anchor positioning, view transitions.
- All of both lists are present in WebKitGTK 2.50.6 (spike A only; spike B did not test the feature lists). The macOS floor is from memory and unverified; WKWebView's engine version follows the macOS version.

**Both engines in the visual checks.** Playwright's Chromium and WebKit projects both run the conformance suite and both are required (section 7).

**Engine-difference rules for B1 and B4.**

- Conformance asserts fixed-geometry boxes and computed styles within the tolerances the clean specs give, never line-wrap positions. Glyph advances differ between DirectWrite, CoreText and FreeType. Screenshots per engine are evidence, with no pixel-equality gate and no committed baselines.
- Line heights are set in px, as 0001 already requires for measured values. Scrolling children carry `min-height: 0` and `min-width: 0`; the root is sized at 100%; geometry never depends on a transform.
- Form controls, scrollbars, focus rings and selection colours are styled explicitly; none is left to the engine or the GTK theme. Nothing relies on a particular scrollbar width, on font smoothing, or on viewport-height quirks.
- The test jobs record the actual engine version they ran against (WebKitGTK, Playwright's WebKit, WebView2 where available). A `4.1` API suffix does not state CSS support.

**WebKitGTK quirks.**

| Quirk | Basis | Handling |
|---|---|---|
| Missing asset answers with `index.html` (all platforms) | spike, source | loader rule in section 1 |
| `pagehide` writes at close are lost | spike | section 4 |
| Shift+Tab reports `key` `Unidentified` | spike | match by `code` |
| Default context menu has Back and Reload | spike | suppressed outside the editor |
| Blank or crashing window with some NVIDIA and Wayland stacks, and blank output under virtual displays | unverified | README may name `WEBKIT_DISABLE_DMABUF_RENDERER=1` as a user workaround; the app never sets it; for tests, gather renderer logs and compare with software rendering before applying any test-only setting |
| Timers suspended after about five minutes hidden | Tauri schema text | deadlines already cope |
| Follows the system dark theme | unverified | theme pinned to light |
| Hinting follows fontconfig, so advances vary by machine; non-overlay scrollbars; X11 and Wayland differ | unverified | no wrap assertions; explicit scrollbar styling; one Wayland spot check |
| AppImage freezes its own WebKitGTK at build time | spike | accepted; the app is offline |

**Reason.** The app must look the same on three engines we do not ship, so it may rely only on what the oldest of them has, and on nothing the host machine supplies.

**Alternatives considered.** A floor of the latest engines only (simpler CSS, but shuts out Macs two releases back). Shipping a fixed WebView2 runtime for identical Windows rendering (a bundled Chromium, which constraint 9 rules out). Committed screenshot baselines per engine (0001 already rejects them). System font stacks (they change wrapping and metrics). Chromium alone (it misses WebKit text metrics, focus, range rects, IME and compositor differences).

## 7. Testing

**R20.** Chromium and WebKit Playwright projects are required; Firefox is dropped. R20 replaces R13. R13 held Chromium required and Firefox and WebKit non-blocking; no shipped engine is Gecko and two of the three are WebKit, so Firefox adds no evidence and WebKit must block. Wherever R13 is cited, including the tracker and issues #72 and #97, it is read as superseded.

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
- R20 retires 0001 section 14's assignment to B0.3 of Firefox and WebKit `file://` verification (storage scoping, font loading by relative URL, handling of the policy tag). `file://` is a Chromium-only development mode; WebKit is tested over HTTP, and the shipped WebKit hosts are tested by the desktop smoke on the Tauri origin.

Desktop smoke against the real Tauri build:

| Platform | Method | Status |
|---|---|---|
| Linux | `tauri-driver` 2.2.0 with WebKitWebDriver, under `xvfb-run` and `dbus-run-session` | required |
| Windows | job `desktop-smoke-windows` on windows-latest, on `main` and `cand/**`: `tauri-driver` with a version-matched msedgedriver | non-blocking until ten consecutive green runs on `main`, then required |
| macOS | scripted launch of the `.app` in the `desktop-bundle` macOS job: it stays up ten seconds, its data folder appears, then window and content evidence (below), then quit and relaunch | required |
| macOS | manual checklist on a real Mac at the B4.4 (#99) gate: keys, Tab order, persistence, export, zoom, fullscreen, resume after quit | required at the gate |

- **macOS window and content evidence.** The launch job uses UI automation to verify the window title and rendered app content when the runner allows it. Otherwise it checks the title (`Practice Exam`) through `osascript` and System Events and takes a `screencapture` of the app window. It checks the capture dimensions and tests for visible content inside the webview, excluding the title bar, borders and shadows. A negative control with a blank webview and the same native decorations must fail the content test. The job uploads the capture and fails if neither route can verify both title and content.
- The smoke client is our own small W3C WebDriver script over `fetch` (`app/desktop-smoke/`). It adds no dependency. Its probes run through WebDriver `execute`; no test hook enters the bundle.
- It runs against a build of the development `dist/` (fixtures) with the `.dev` identifier, in an isolated profile, bound to loopback, with a timeout, explicit assertions and teardown. The release bundles get a launch-and-list check only. Evidence uses synthetic attempts only.
- It asserts: title, `self.origin`, `isSecureContext`, inner size and minimum, both fixtures listed (8 and 60 questions), `eval` and inline script blocked, no external traffic, loaded fonts, a storage round-trip across a relaunch, delivered keys (F6 and one chord of each family), zoom, an export file in a temporary Downloads folder and its reimport through the file input (the export and reimport check #75 requires),  denied external navigation and popup, a non-download blob unable to replace the UI, a second launch exiting, and the kill test of section 4. OS-level key events, not WebDriver injection, are used for menu and accelerator checks.

**Alternatives considered.** WebdriverIO or Selenium as the client (large dependency trees for a dozen calls). Pointing Playwright at the Tauri window (it cannot attach to WebKitGTK or WKWebView). A self-test mode inside the app for macOS (a test hook, which 0001 forbids). Skipping the real-build smoke (nothing would test the origin, the hooks or the storage location, which are exactly what this decision adds). Keeping WebKit non-blocking with native qualification as the blocker (a failing WebKit layout would merge and be found late). A paid device farm.

**Reason.** Playwright covers layout and behaviour on both engine families quickly. The smoke covers only what the shell adds. macOS is the least-verified platform and the record says so.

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
| `tauri-driver` | 2.2.0, installed in test jobs only | CI |

Spike builds resolved `wry` 0.58.2 and `tao` 0.38.0. Tauri 3 exists only as an alpha (3.0.0-alpha.7), so the project stays on 2. `pnpm-lock.yaml` and `Cargo.lock` are committed; installs are frozen, every cargo call uses `--locked`, and drift fails the job. The Tauri build recipes forward it to Cargo: `tauri build -- --locked` (the CLI passes arguments after `--` to cargo; unverified here, so B0.7 confirms it with a drifted-lockfile test that must fail the build, and uses the CLI's equivalent if it differs). CI selects the pinned toolchain either by running the Tauri CLI from `app/src-tauri/`, where rustup reads `rust-toolchain.toml`, or by setting `RUSTUP_TOOLCHAIN` from that file's `channel`; it never relies on an unpinned `stable`. Versions move together in reviewed changes with upgrade evidence.

**Workflow `.github/workflows/desktop.yml`,** plain CLI calls, actions pinned by commit like `ci.yml`.

| Job | Runner | Triggers | Does |
|---|---|---|---|
| `desktop-smoke` | ubuntu-24.04 | pull requests touching `app/**`, `main`, `cand/**` | build the development `dist/`, `tauri build --no-bundle` with the dev overlay, run the smoke |
| `desktop-smoke-windows` | windows-latest | `main`, `cand/**` | build the development `dist/`, `tauri build --no-bundle` with the dev overlay, run the `tauri-driver` smoke with a version-matched msedgedriver. Non-blocking until ten consecutive green runs on `main`, then required |
| `desktop-bundle` | ubuntu-22.04, macos-latest, windows-latest | `main`, `cand/**`, manual, and pull requests touching `app/src-tauri/**` or the workflow | `pnpm build:release`, release-content check, `tauri build`, no-Python check, launch check, upload. On macOS the launch check produces the window and content evidence of section 7 |

**Bundle formats.**

| Platform | Formats | Notes |
|---|---|---|
| Linux | `deb` and `appimage`, built on ubuntu-22.04 for an older glibc | `deb` depends on `libwebkit2gtk-4.1-0, libgtk-3-0` (spike). The AppImage is kept because it runs on hosts without WebKitGTK |
| macOS | `dmg` holding the `.app`, target `universal-apple-darwin`, `minimumSystemVersion` 13.0 | ad-hoc signed (`signingIdentity: "-"`), not notarized. The `.app` is archived with `ditto` to keep modes and symlinks. Intel is not claimed until tested |
| Windows | `nsis` only, `installMode: currentUser`, `webviewInstallMode: embedBootstrapper` | no admin rights; the bootstrapper installs the OS Evergreen WebView2 only if it is missing; nothing is bundled and the app itself makes no network request. No `msi` |

- **Artifacts.** Uploaded per run, named by commit, platform and architecture, with checksums, the licence notices, the dependency inventory and the verification report. Release attachment happens only at A7.4 (#69).
- **Signing.** None on Linux and Windows. macOS is ad-hoc signed and not notarized. No signing secrets exist, and none reach a pull request. A7.3 (#68) explains the Gatekeeper and SmartScreen prompts. Revisit before any public redistribution.
- **Updater.** None: no updater plugin, no updater artifacts, no telemetry. A new installer over the old one keeps attempts while the profile and origin are retained.
- **Caching.** pnpm store keyed on the lock file and the Node and pnpm versions; cargo registry and `target/` keyed on OS, architecture, `Cargo.lock` and the toolchain; the `tauri-driver` binary keyed on its version; Playwright by version; the bundler's downloaded tools. Final packages, profiles and generated exam data are never cached.
- **Unpinned bundler tool.** `tauri build` fetches the AppImage tooling at bundle time, one piece from a release tagged `continuous` (spike). The job caches it and logs its SHA-256.
- **Release content.** Before bundling, a release-content check fails if `dist/` holds fixtures, the gallery or a source map.
- **Windows runtime.** The bootstrapper needs a network only if the machine lacks WebView2, which Windows 11 includes. `offlineInstaller` (about 127 MB larger) is the alternative if that matters.

**Licences (amends 0001 section 7).** The web bundle and font allowlists are unchanged. Rust crates in the shell may additionally be MPL-2.0 (unmodified), Unicode-3.0 or Zlib. The AppImage may carry unmodified LGPL system libraries with their copyright files. A native inventory covers the locked runtime crates and each bundle's actual redistributable libraries and installer components, records the approval, notice and source provision per component, keeps build-only packages and OS-provided components separate, and fails distribution on any unreviewed licence. `THIRD-PARTY-LICENSES.txt` gains the Rust notices and travels in every installer. The spike found MPL-2.0 (`cssparser`, `cssparser-macros`, `selectors`, `dtoa-short`, `option-ext`), Unicode-3.0 (18 ICU4X crates) and Zlib (`foldhash`); everything else has an MIT, Apache-2.0 or BSD-3-Clause option. The crate counts were 271 for Linux, 210 for Windows and 208 for macOS. The AppImage also redistributes WebKitGTK and GTK, with 107 Debian copyright files beside them.

**No-Python gate (R18).** `app/scripts/check-no-python.mjs` is a Node script, so the checker is itself not Python. It grows in three steps: #71 adds it with the path, shebang and metadata rules over `dist/`; B0.7 expands it to the native binary and every bundle; A7.2 (#67) is the cross-release R18 owner and runs it over the final release archive and the study PDFs. Its full scope is fail-closed and covers the allowlisted `dist/` used for embedding and the exact final artifacts:

1. **Extraction.** Recursive, in an isolated job: the AppImage SquashFS and launcher, `deb` control and data (`dpkg-deb -x` and `-e`), the archived `.app` and the DMG mounted read-only (`hdiutil attach`), and the NSIS installer with its extracted files (`7z x`). Content that cannot be unpacked or read, or expected content that is missing, fails the check.
2. **Paths**, case-insensitively: `*.py`, `*.pyc`, `*.pyo`, `*.pyd`, `*.pyw`, `*.pyz`, `*.whl`, `*.egg`, `__pycache__`, `site-packages`, `dist-packages`, `*.dist-info`, `*.egg-info`, `pyvenv.cfg`, `pyproject.toml`, `uv.lock`, `requirements*.txt`, a base name starting `python`, `pythonw`, `libpython` or `pip`, and `Python.framework`.
3. **Launchers, scripts and control files.** A text file whose first line is a shebang naming python; the AppImage launcher; `deb` `control`, `preinst`, `postinst`, `prerm` and `postrm`; the NSIS script and its actions; and, should an `msi` ever be added, its tables, custom actions and CABs.
4. **Binary signature and provenance**, by file signature and not by name, so a renamed interpreter is caught: ELF `NEEDED` entries and symbols, Mach-O load commands, slices and linked frameworks, PE imports including delayed loads, and known frozen-runtime markers. Unknown opaque sidecars are rejected.
5. **Dependency metadata.** `Depends`, `Pre-Depends`, `Recommends` and `Suggests` in a `deb`, installer commands, and the resolved runtime dependency inventory. The static inputs are reconciled with that inventory, because filename and string checks alone cannot rule out a stripped embedded interpreter.
6. **Installed tree.** The extracted contents are compared with a clean installed tree of the same installer; any difference must be explained. The shipped filenames and hashes are verified against the scan report before promotion.
7. **PDFs.** Every study PDF's attachments, actions and embedded streams are inspected with a PDF parser, recursing into embedded PDFs, and the release archive around the PDFs is scanned.

- A unit test feeds the script negative fixtures and requires each to fail: a nested `.pyc`, a renamed interpreter, a `libpython` import, a package dependency, an unreadable payload, and a PDF with an embedded PDF attachment that carries one of the above. A dev-only Python validator in the repository and ordinary prose that mentions Python must pass; build and dev tooling may stay Python.
- It scans the shipped closure, not the CI machine.

**Evidence (spike).** A shell version of the path, shebang, `ldd` and `deb` `Depends` checks ran on the two Linux bundles and found nothing in the `deb` (6 files, 3.79 MiB) or the AppImage (414 files, 95.05 MiB); `ldd` on the binary lists no Python. The binary-signature, runtime-inventory, installed-tree, launcher-script and PDF checks were not run.

**Reason.** Pinned toolchains and lock files make the build repeatable; the cheap Linux job guards every app change while the slow three-platform job runs where packaging can actually break; and the Python rule is checked on the artifacts themselves, not on intent.

**Alternatives considered.** `tauri-apps/tauri-action` (convenient, but another third-party action for three CLI calls). `msi` (needs WiX and an admin install). `deb` only (a host without WebKitGTK cannot run it, so the AppImage is the artifact that runs there without building WebKit). Separate Intel and Apple-silicon images (two downloads to explain). `rpm` (add when someone needs it). A single cross-compiled runner (it cannot validate native installers or webviews). `webviewInstallMode: skip` or `offlineInstaller` or a fixed runtime (a prerequisite to document, a 127 MB cost, and a bundled browser respectively). Source grep or a bare extension check (it misses bundled and linked runtimes). Scanning the whole CI machine (it would reject permitted authoring tools).

## 9. Repository layout

**Ruling.**

```text
app/
├── src-tauri/
│   ├── Cargo.toml, Cargo.lock, rust-toolchain.toml, build.rs
│   ├── tauri.conf.json          frontendDist "../dist"; no devUrl; no before* commands
│   ├── tauri.dev.conf.json      overlay: identifier "dev.apcyprep.practice.dev", product name suffix
│   ├── capabilities/main.json   the one permission
│   ├── src/main.rs              window, two hooks, single instance
│   ├── icons/                   generated; git-ignored
│   ├── gen/                     generated; git-ignored
│   └── target/                  git-ignored
├── desktop-smoke/               WebDriver smoke script and its helper
└── scripts/                     adds check-no-python.mjs, check-desktop-config.mjs
```

- `src-tauri/` sits inside `app/` because the Node project root is `app/` and the CLI looks for it there. No Rust dependency enters the browser build or #71's path.
- `frontendDist` is `../dist`. Explicit package scripts make the order visible instead of `beforeDevCommand` and `beforeBuildCommand`:
  - `pnpm desktop:dev-build` = `pnpm build`, then `tauri build --no-bundle --config src-tauri/tauri.dev.conf.json -- --locked`
  - `pnpm desktop:build` = `pnpm build:release`, the release-content check, then `tauri build -- --locked`
- `dist/` is cleaned between modes. The release-content check makes it impossible to package a development `dist/`.
- The app icon is our own SVG at `app/src/assets/own/app-icon.svg`. `tauri icon` turns it into the platform set at build time (spike: SVG input accepted). Starter icons, demo commands and starter permissions are never committed.
- `apcy guard` skips `app/src-tauri/target`, `app/src-tauri/gen` and `app/src-tauri/icons`: it walks git-ignored folders, rejects PNG files outside two paths and reads every file under `app/` as text, so `.gitignore` alone does not exempt generated files. The change is a small A0 issue (section 13).
- `CARGO_TARGET_DIR`, Playwright output and screenshots may live outside the repository.
- The window title comes from the text catalogue (section 5). The native macOS menu (Tauri's default) is the one exception to 0001 section 12's catalogue of every user-visible string; its strings belong to the platform, and C0.2's audit (#101) lists them.
- `check-desktop-config.mjs` is the config-freeze test: identifier, `useHttpsScheme`, no `dataDirectory`, no `profileIdentifier`, the CSP string against the meta tag, `capabilities/` holding exactly one file with one permission, and `withGlobalTauri: false`.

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
| 1, build modes | `pnpm build` and `pnpm build:release`. | Unchanged, plus `desktop:dev-build` and `desktop:build` (both forwarding `--locked` to Cargo), and a release-content check that refuses fixtures, the gallery and source maps in a packaged `dist/`. |
| 1, policy bullet | The meta tag stays only if the Firefox and WebKit smoke jobs pass with it. | The policy string has one source. It is written to the meta tag and to `app.security.csp`; a test asserts they are identical. It stays unconditionally. |
| 1, globals bullet | One global, no test hooks. | Unchanged, plus: no `@tauri-apps/*` import and no `__TAURI*` reference in `app/src`; lint enforces it. |
| 3 | Plain CSS; measured values in `px`. | Unchanged, plus `color-scheme: only light`, and nesting lowered by the new target. |
| 4, reason | `fetch` and XHR of a sibling file fail from `file://`. | Also: on the Tauri origin they are refused by `connect-src 'none'`. |
| 4, loader bullet | Rejects on `error` (file missing) or when the key is absent. | Unchanged, plus: in the desktop host a missing file fires `load` because Tauri answers with `index.html`; key absence is the authoritative signal and both paths are tested. |
| 5, reason | Durable from `file://` in Chromium; a flush on `pagehide` completes. | Durable on the Tauri origin in the webview data folder. A `pagehide` write at window close is not persisted on WebKitGTK. |
| 5, shared-storage bullet | Chromium gives all local files one shared storage area. | Applies to the `file://` development mode only. In the app, storage belongs to the identifier and origin; `identifier`, `useHttpsScheme: true`, no `dataDirectory` and no `profileIdentifier` are frozen by a test and never changed after release. |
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
| 12, text catalogue | The catalogue holds every user-visible string. | Unchanged for the window title, which is read from it. The native macOS menu (Tauri's default) is an exception: its strings are the platform's and sit outside the catalogue. The dev overlay's product-name suffix is a dev-only exception. |
| 12, tree | No `src-tauri/`. | Add `app/src-tauri/` and `app/desktop-smoke/`, and the two scripts, as in section 9. |
| 13 | Below the floor the page scrolls with a notice. | Unchanged. The window cannot go below 960×540, but zoom can: 200% in a 1280×768 window gives a 640×384 viewport. Zoom is the webview's page zoom. |
| 14, spike | Chromium-only spike. | Historical findings unchanged; supplemented by section 11 of this record. |
| 14, not verified | Firefox and WebKit storage scoping, font loading by relative URL and the policy tag from `file://` are left to the B0.3 smoke jobs. | R20 retires that assignment. Firefox is dropped; WebKit runs over HTTP only; `file://` is a Chromium-only development mode, and the shipped WebKit hosts are tested by the desktop smoke. |
| 15, first paragraph | Vitest and Playwright under R13. | Vitest and Playwright under R20, which supersedes R13. |
| 15, item 2 | Relative URLs stand, with the fallback if a smoke job fails. | No fallback; see the row for section 8. |
| 15, item 6 | The release build can swap exams without rebuilding the app. | True for the browser build only. The desktop build embeds assets at compile time. |

## 11. Evidence

Two Linux spikes ran on 2026-12-17, each with Tauri 2.13.1 and wry 0.58.2. Neither used the host's own libraries.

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

- Anything on Windows or macOS. Every platform claim marked source or unverified comes from reading Tauri and wry, not from running them.
- WebView2: `isSecureContext` on `https://tauri.localhost`; the origin and data path; F6 and every chord with `browserAcceleratorKeys: false`; whether zoom keys survive that setting (if not, take B2.7's app-level zoom or revisit the setting); the zoom step table.
- macOS: every chord and the Tab order; Edit shortcuts exactly once in the editor; zoom; the default menu's accelerators in practice; fullscreen; the data path; minimum system version 13.0 against WKWebView's real CSS support; Intel behaviour of the universal build.
- How each backend preserves the `#attempt-export` fragment; whether a download hook alone is enough on macOS; a file-input import on WebKit.
- Power loss, and local-storage commit latency on WebView2 (the Windows kill test).
- A physical keyboard on any platform; desktop-environment grabs on Linux.
- Playwright's WebKit against the real pages.
- The `tauri dev` path, which this design does not use.
- The cause of the single-instance result without a session bus: spike A observed both instances running and a shared counter advancing once; the cause was not investigated.
- The NVIDIA and Wayland blank-window report.
- A Tauri version transition (any bump) and an installer upgrade with a real attempt.
- Real fonts and glyph coverage; signed or optimized installers; the AppImage on older distributions.
- What the empty release catalogue looks like in a bundle built before B4.1 (#96).

## 13. Follow-up work

**New issues to file.**

1. **B0.7: Package the app as a Tauri 2 desktop shell.** `src-tauri/`, the two configs, `main.rs` (window, navigation guard, download hook, single instance), the capability file, the icon source, `desktop.yml` with its three jobs (`desktop-smoke`, `desktop-smoke-windows`, `desktop-bundle`), the package scripts and release-content check, the expansion of `check-no-python.mjs` (from #71) to the native binary and every bundle, with negative fixtures, `check-desktop-config.mjs`, the native licence inventory, the Linux smoke, and the checksums and artifact naming. Depends on B0.2 (#71) and B0.3 (#72). Settles with #96 what a bundle built before real exams exist contains.
2. **B0.8: Verify the desktop shell on Windows and macOS.** The Windows smoke with `isSecureContext`, key delivery with accelerator keys off, zoom, the kill test and an installer upgrade; the macOS launch job's window and content evidence and the manual checklist (chords, Tab order, export, zoom, fullscreen, resume after quit); the download and navigation regression on every platform; a clean upgrade trial before each release.
3. **A0.x: Teach `apcy guard` to skip `app/src-tauri/{target,gen,icons}`,** with a guard test.

**Rescope.**

- **B0.2 (#71):** the edits listed in section 9.
- **B0.3 (#72):** the three Playwright projects of R20; Firefox removed; WebKit required; the WebKit visual run at the required viewports; CSP and font assertions in both modes; helpers for keyboard and geometry.
- **B0.4 (#73):** decides the three font families and their licences, glyph coverage and the original app icon, with the release rule of section 6. It coordinates with the A1 series (the clean specs' named families and their licences); a role whose source is not open-licensed is an A1 gap to close by naming an open family, as 0001 section 8 says.
- **B0.5 (#74) and B0.6 (#75):** `pagehide` best effort; record-then-index writes and index rebuild; the multi-window rule is browser-only, with single instance on desktop; export depends on the shell's hook and import on a file input; #75's required export and reimport check is in the smoke list of section 7; the kill-test numbers; a Windows kill test before release.
- **B1.1 (#76):** the frame checks hold on both engines.
- **B2.3 (#84), B2.4 (#85):** annotation anchoring is checked under webview zoom and on WebKit.
- **B2.5 (#86):** show the licence notices; "exit" means back to home, and quitting is the window's close control.
- **B2.6 (#87):** match Tab by `code`; the list of chords the OS takes; fallbacks and visible controls; shortcuts in the Linux build follow the Windows column.
- **B2.7 (#88):** zoom is the webview's page zoom through `zoomHotkeysEnabled`; confirm steps and range per platform, or choose app-level zoom and give the permission back.
- **B3.2 (#90):** optional fullscreen through the HTML API; the setup advisory still applies when zoomed.
- **B3.5 (#93):** clipboard and context menu inside the editor on three webviews.
- **B3.6 (#94):** completion and save text claims no export result.
- **B4.1 (#96):** exams are embedded by `tauri build`; the release-content check; the final manifest.
- **B4.2 (#97), B4.3 (#98), B4.4 (#99):** run on both Playwright engines; production-mode native smoke; the gate includes the desktop build on each OS and the macOS manual checklist.
- **A7.2 (#67), A7.3 (#68), A7.4 (#69):** A7.2 is the cross-release R18 owner: the no-Python gate on the final archive and the study PDFs, with the embedded-PDF fixture; installers in the release bundle; and README text for Gatekeeper, SmartScreen, WebView2, the AppImage and the DMA-BUF workaround.
- **C0.1 (#100), C0.2 (#101):** the Rust shell, the app icon, the window title and the macOS menu strings enter the audits.
- **Tracker (#1):** R13 is superseded by R20; the orchestrator updates the tracker's rule list.

## 14. Reconciliation

Both answers agreed on the architecture: keep the IIFE and script-registered data, the `localStorage` adapter, the 0001 policy string delivered in config and meta tag, an empty command surface with a navigation guard and a download hook, a 1280×768 default and 960×540 minimum, no menu on Linux and Windows, bundled fonts, pinned toolchains with locked installs, no updater, unsigned artifacts, `src-tauri/` inside `app/`, a Node-driven smoke over WebDriver on Linux and Windows, and no Python in any artifact. They differed on the points below; the orchestrator ruled as follows.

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
