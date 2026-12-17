# Desktop smoke

The smoke drives the real development build of the Tauri shell through
`tauri-driver` and asserts what the shell adds to the page (ADR 0002 section 7):
the origin, the window, the policy as it behaves in the webview, the navigation
guard, the download hook, storage across a relaunch, single instance and a
forced kill. It has no dependency: the client is our own W3C WebDriver code over
`fetch` (`webdriver.mjs`). The release bundles get a launch-and-list check only,
elsewhere.

It runs against a build of the development `dist/` (the fixtures) with the
`.dev` identifier, in a profile created for the run, bound to loopback, with a
timeout and teardown. It uses synthetic attempts only. No test hook enters the
bundle: every probe is a function sent through WebDriver `execute`.

## Running it (Linux)

Build the development binary, then run the script under a virtual display and a
session bus:

```sh
cd app
pnpm desktop:dev-build          # pnpm build, then tauri build --no-bundle with the dev overlay
xvfb-run -a dbus-run-session -- \
  node desktop-smoke/smoke.mjs --report smoke-report.json --artifacts-dir smoke-artifacts
```

Needs on `PATH`: `tauri-driver` 2.2.0, `WebKitWebDriver` (Debian and Ubuntu:
`webkit2gtk-driver`), `xvfb-run` with `xauth`. Optional: `xdotool` (OS-level
key events and the native window title; without it those two checks say so).
No window manager is needed. The session bus is required: without one the
single-instance guard is inert, so the script refuses to start.

| Option | Env | Default |
|---|---|---|
| `--app <path>` | `APCY_SMOKE_APP` | `src-tauri/target/release/practice-exam` |
| `--tauri-driver <path>` | `APCY_SMOKE_TAURI_DRIVER` | `tauri-driver` on `PATH` |
| `--native-driver <path>` | `APCY_SMOKE_NATIVE_DRIVER` | `WebKitWebDriver` on `PATH` |
| `--timeout-ms <n>` | `APCY_SMOKE_TIMEOUT_MS` | 420000; teardown and exit 1 at that budget plus 60 s |
| `--report <file>` | `APCY_SMOKE_REPORT` | none; JSON with every result, the engine string, the app's SHA-256 |
| `--artifacts-dir <dir>` | `APCY_SMOKE_ARTIFACTS` | none; driver logs and a launch screenshot go here |
| `--only <ids>` | | all; ids or id prefixes, `csp,blob.own-marked` |
| `--kill-loss-ms <n>` | | 1500 |
| `--app-export-selector <css>`, `--app-import-selector <css>` | `APCY_SMOKE_APP_EXPORT_SELECTOR`, `APCY_SMOKE_APP_IMPORT_SELECTOR` | none (see gaps) |
| `--fail-on-gap` | | gaps are listed, not failed |
| `--keep-profile` | | the profile folder is removed |
| `--list` | | prints the check ids |

Exit status: 0 no check failed, 1 a check failed or the budget ran out, 2 the
environment cannot run the smoke (nothing was started). The script refuses to
run a build that does not embed `dev.apcyprep.practice.dev`, so a release build
cannot be pointed at real attempts.

For the job in `desktop.yml`: run the command above after `pnpm desktop:dev-build`
(`package.json` can carry it as `"desktop:smoke": "node desktop-smoke/smoke.mjs"`), and
upload `smoke-report.json` and `smoke-artifacts/`. The unit tests run with
`node --test desktop-smoke/` from `app/` (the vitest config only picks up `*.test.ts`).

## What isolation means here

On Linux the app starts with `HOME`, `XDG_DATA_HOME`, `XDG_CONFIG_HOME`,
`XDG_CACHE_HOME` and `XDG_RUNTIME_DIR` pointing into a fresh folder under the
system temporary folder, and a `user-dirs.dirs` that puts Downloads inside it.
The webview data therefore lands in `<profile>/home/.local/share/dev.apcyprep.practice.dev/`.
The run asserts that folder is the one used, that no release-identifier folder
appears, and that no app folder appeared in the real data root. `tauri-driver`
and every process it starts carry a run token in their environment, so teardown
finds and ends anything left, and says so.

Windows cannot redirect its known folders. `--shared-profile` acknowledges that the
run uses the development identifier's own folder under `%LOCALAPPDATA%` and the
user's Downloads (only `practice-attempt-*` files made by the run are removed);
an existing development folder stops the run unless `--reset-dev-profile` is given.
Use it on a throwaway runner.

## What it asserts

Each line is a check id (`--list`). `pass`, `fail`, `gap` (cannot be asserted in
this build or on this platform, with the reason) and `skip` are the outcomes.

| Group | Checks |
|---|---|
| Identity | document and native window title `Practice Exam`; `self.origin` and URL are `tauri://localhost` (`https://tauri.localhost` on Windows); `isSecureContext`; no `__TAURI__` global |
| Window | inner size 1280x768 at pixel ratio 1, light scheme only; a resize to 600x400 is clamped to 960x540 and restores; a screenshot is a rendered page, not a blank view |
| Catalogue | both fixtures listed and rendered with 8 and 60 questions; their question scripts load on demand with those counts and the answers stay unloaded; a missing data script registers no key |
| Policy | `eval`, `new Function`, string timers, inline script, inline handler, inline style attribute and inline style element refused, CSSOM styling allowed; fetch, XHR, WebSocket, external script, stylesheet, image, data image refused; `base-uri`, `form-action`, frames, data and external fonts refused; each refusal reported under its directive; on Linux each is reported twice (policy in config and in the meta tag) |
| Traffic | a loopback sentinel server is never reached; the app tree holds no non-loopback socket; the driver listens on loopback only (Linux, from `/proc`) |
| Fonts | every declared `@font-face` loads by relative URL, none from `data:` or `local()` |
| Keys | F6, Shift+F6, Ctrl+Alt+T, Ctrl+Alt+Shift+D, Ctrl+Alt+1, Ctrl+Shift+1 and Shift+Tab (by `code`) reach the page as trusted events and the webview acts on none; F5, Ctrl+R and Ctrl+Shift+R reload nothing; the same through OS-level events (`xdotool`) |
| Zoom | Ctrl+=, Ctrl+-, Ctrl+0 change and restore the viewport (120% and 80% steps on WebKitGTK); the first zoom logs exactly one `connect-src` violation for `ipc://localhost` and no other, the second none; no other violation anywhere outside the deliberate policy checks |
| Navigation | location set, assigned, replaced; meta refresh; link click by script and by WebDriver; `file:`, `data:`, another path and a query on the app origin; popups and `target=_blank`; none replaces the page, resets its timer or typed state, opens a window or reaches the sentinel |
| Blobs | the four cases (marked own-origin UUID, unmarked, other origin, non-UUID path, with variants and both HTML and JSON content) each opened by link click and by script navigation: none replaces the page, its state or its timer, and no file is saved |
| Export | a marked own-origin blob with a hostile `download` name is saved under `practice-attempt-<stamp>.json` with the exact bytes; a second export never overwrites the first; nothing is written outside Downloads; an unmarked, foreign or non-UUID blob saves nothing |
| Import | the exported file is read back through a file input, also with a name holding spaces and non-ASCII characters |
| Storage | values (including 120 000 characters of non-ASCII text) survive a close and a relaunch; the store is in the `.dev` identifier folder of the profile |
| Instance | a second launch exits 0 at once, the first keeps one window, one main process and its page |
| Kill | SIGTERM of the app, SIGKILL of the app, SIGKILL of the app and its web helpers, each while a record is written every 100 ms: the store opens, no record below the recovered head is missing, at most `--kill-loss-ms` of writes are lost, and a write after recovery reads back |
| Teardown | no app, web helper or driver process outlives the run; the profile folder is gone; nothing new in the real data root |

## Negative tests

`checks.test.mjs` runs every check against a scripted stand-in (`fake-app.mjs`)
and requires that the unmodified stand-in passes, and that each of 90
mutations (a wrong origin, `eval` allowed, an inline style applied, a form
submitted, a navigation reaching the sentinel, a marked blob replacing the page,
a missing download hook, an overwritten export, a lost store, a hole after a kill,
a second launch that does not exit, ...) fails the check that guards it. A final
test requires that every check is failed by at least one mutation. The client,
the profile, the `/proc` parsing, the PNG reader and the runner have their own
tests (`webdriver.test.mjs`, `support.test.mjs`); the client's tests run against a
fake WebDriver server over real loopback HTTP.

The same properties were also checked against the real shell: copies of `src-tauri`
(kept outside the repository) with one defect each were built and the smoke was run
against each. Every defect was caught:

| Defect in the real shell | Failed checks |
|---|---|
| navigation guard allows everything | `nav.external`, `nav.popup`, `blob.non-uuid` (the response-policy layer still stops the blob documents that exist, so the other blob cases hold) |
| response-policy layer below the guard removed | `blob.own-marked` (the page is replaced by the blob document) |
| download hook removed | `export.download`, `export.no-overwrite` (WebKit then saves under the page's own `download` name) |
| download hook with a fixed name that overwrites | `export.download`, `export.no-overwrite` |
| single-instance plugin removed | `instance.second-launch` (the second process keeps running) |
| new windows allowed | `nav.popup` |
| policy removed from the config and the meta tag | `csp.refusals`, `csp.network`, `csp.document`, `csp.fonts`, `csp.violations`, `traffic.page` |
| title, width, minimum size and zoom keys changed in the config | `identity.title` (native title), `window.size`, `window.minimum`, `zoom.keys`, `zoom.ipc-violation` |
| a build with the release identifier | refused before anything starts (exit 2) |

## Evidence of the Linux run

On 2026-12-17 in a Debian 12 container (WebKitGTK 2.50.6, `WebKitWebDriver` 2.50.6,
`tauri-driver` 2.2.0, Tauri 2.13.1 with wry 0.58.2, Rust 1.100.1, Node 26.15.0), under
`xvfb-run -a dbus-run-session --`, against the development binary built from the
static app of #71 and the `src-tauri` of B0.7: 42 checks passed, none failed, 4 were gaps
(listed below), in about 95 s.

## Gaps (what this build cannot yet show)

- **Drop.** `nav.drop` and `blob.drop` drive a real in-page drag with pointer
  actions and check the page survives it, but they end as gaps: WebKit never
  loads a URL for a drag the page began, so only a drag from another program can
  exercise navigation by drop. That is a manual step (B0.8) until a drop source is
  added to the harness.
- **Fonts.** The development build declares no `@font-face`, so `fonts.loaded` is a
  gap until vendored faces land (B0.4, #73); the check is written and tested.
- **The app's own export and import.** The app has no export or import control yet
  (B0.6, #75). The shell path is covered with a page-built blob and a file input.
  Pass `--app-export-selector` and `--app-import-selector` to click the app's controls
  and import the file the export produced; `app.export-import` is a gap without them.
- **Resource timing.** WebKit does not report custom-scheme loads in resource
  timing, so the page-level traffic check is weak by itself; the sentinel server and
  the `/proc` socket check carry the evidence.
- **Violations before the first probe.** The violation log starts when the first
  probe of a launch runs, so a violation during page load is not seen.
- **Windows** is written and unit-tested for its logic but has not been run: process
  inspection, the kill test, native title, OS-level keys, socket checks and
  `storage.location` end as gaps there. B0.8 verifies it.
- **macOS** has no `tauri-driver`; its launch check is in the bundle job.
