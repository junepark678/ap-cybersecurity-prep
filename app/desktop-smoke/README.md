# Desktop smoke

The smoke drives the real development build of the Tauri shell through
`tauri-driver` and asserts what the shell adds to the page (ADR 0002 section 7):
the origin, the window, the policy as it behaves in the webview, the navigation
guard, the download hook, the Home export/import flow, storage across a
relaunch, single instance and a forced kill. The client is our own W3C WebDriver code over `fetch`
(`webdriver.mjs`) with no npm dependencies. The release AppImage gets its own launch and content check.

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
xvfb-run -a -s '-screen 0 1920x1080x24' dbus-run-session -- \
  node desktop-smoke/smoke.mjs --report smoke-report.json --artifacts-dir smoke-artifacts
node scripts/desktop-ci/check-smoke.mjs smoke-report.json
```

Install `tauri-driver` 2.2.0 on `PATH`. On Debian and Ubuntu the other smoke
dependencies, including the GTK 3, X11 and XTEST development files, are available with

```sh
sudo apt-get install webkit2gtk-driver xvfb xauth dbus-daemon xdotool \
  build-essential pkg-config libgtk-3-dev libx11-dev libxtst-dev
```

Use a private Xvfb display because the smoke moves the pointer and sends real
button and key events. No window manager is needed. The session bus enables the
single-instance guard. Only OS keys and the native title use `xdotool`.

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
| `--fail-on-gap` | | gaps are listed, not failed |
| `--keep-profile` | | the profile folder is removed |
| `--list` | | prints the check ids |

Exit status: 0 no check failed, 1 a check failed or the budget ran out, 2 the
environment cannot run the smoke (nothing was started). The script refuses to
run a build that does not embed `dev.apcyprep.practice.dev`, so a release build
cannot be pointed at real attempts.

Run `tools/desktop-linux.sh smoke` locally to check the full report. The path
in `$APCY_DESKTOP_CACHE/smoke/latest` points to the directory with
`report.json`, the logs and launch screenshot. The default cache is
`${XDG_CACHE_HOME:-$HOME/.cache}/apcy-desktop-linux`. Every check must pass in the same run. A focused
`--only` run can help diagnose a failure but cannot qualify the build.
Run the harness tests from `app/` with `node --test desktop-smoke/*.test.mjs`.

The calculator checks use the current `CalcPanel` / `Wk` workspace: the
scientific expression evaluates and remains in `tools.calculator.expressions`,
the graphing part paints the blue and pink curves and announces their
intersection, and a row's Table action keeps focus inside the calculator. The
Trainer check isolates SAT Math, opens the calculator with `K`, evaluates
`sec(pi/3)`, closes with `K`, then opens a `y=x` row menu, chooses Table and
presses `n` and `b`; the question stays unanswered without a “Not known yet”
verdict or explanation.
These checks still require the real desktop shell for release evidence; the
WebKit development-page run verifies their page selectors and calculator
behavior without exercising Tauri or native input.

## The Trainer's commands

`trainer.mjs` drives the same development AppImage for the native bridge of ADR 0010 section 3.7: the message
fallback under the unchanged policy, the private store, the GTK folder chooser (answered with `xdotool`), the sync
folder, and what a relaunch from a second copy of the AppDir keeps. It then empties the Trainer's files and goes through
the screens as a new learner: dismiss the folder chooser, isolate SAT Math and verify the calculator shortcut and
evaluation without answering the question, answer one question, restart the app, continue the set with that answer
counted, and save the answers to Downloads, where the file must be `trainer-log-<day>.jsonl`. `tools/desktop-linux.sh smoke` runs it after the shell checks, with the same options:

```sh
dbus-run-session -- node desktop-smoke/trainer.mjs --appdir <extracted AppImage> --webkit-driver <wrapper>
```

## What isolation means here

On Linux the app starts with `HOME`, `XDG_DATA_HOME`, `XDG_CONFIG_HOME`,
`XDG_CACHE_HOME` and `XDG_RUNTIME_DIR` pointing into a fresh folder under the
system temporary folder, and a `user-dirs.dirs` that puts Downloads inside it.
The webview data therefore lands in `<profile>/home/.local/share/dev.apcyprep.practice.dev/`.
The run asserts that folder is the one used, that no release-identifier folder
appears, and that no app folder appeared in the real data root. `tauri-driver`
and every process it starts carry a run token in their environment, so teardown
finds and ends anything left, and says so.

## What it asserts

Each line is a check id (`--list`). `pass`, `fail`, `gap` (cannot be asserted in
this build or on this platform, with the reason) and `skip` are the outcomes.

| Group | Checks |
|---|---|
| Identity | document and native window title `Practice Exam`; `self.origin` and URL are `tauri://localhost`; `isSecureContext`; no `__TAURI__` global |
| Window | inner size 1280x768 at pixel ratio 1, light scheme only; a resize to 600x400 is clamped to 960x540 and restores; a screenshot is a rendered page, not a blank view |
| Catalogue | both fixtures listed and rendered with 8 and 60 questions; their question scripts load on demand with those counts and the answers stay unloaded; a missing data script registers no key |
| Policy | `eval`, `new Function`, string timers, inline script, inline handler, inline style attribute and inline style element refused, CSSOM styling allowed; fetch, XHR, WebSocket, external script, stylesheet, image, data image refused; `base-uri`, `form-action`, frames, data and external fonts refused; each refusal reported under its directive; on Linux each is reported twice (policy in config and in the meta tag) |
| Traffic | a loopback sentinel server is never reached; the app tree holds no non-loopback socket; the driver listens on loopback only (Linux, from `/proc`) |
| Fonts | every declared `@font-face` loads by relative URL, none from `data:` or `local()` |
| Keys | F6, Shift+F6, Ctrl+Alt+T, Ctrl+Alt+Shift+D, Ctrl+Alt+1, Ctrl+Shift+1 and Shift+Tab (by `code`) reach the page as trusted events and the webview acts on none; F5, Ctrl+R and Ctrl+Shift+R reload nothing; the same through OS-level events (`xdotool`) |
| Zoom | Ctrl+=, Ctrl+-, Ctrl+0 change and restore the viewport (120% and 80% steps on WebKitGTK). The first Linux zoom reports only `connect-src` for `ipc://localhost/plugin%3Awebview%7Cset_webview_zoom`, once per delivered policy. Further zoom and reset keys must log nothing. |
| Navigation | location set, assigned, replaced; meta refresh; link click by script and by WebDriver; `file:`, `data:`, another path and a query on the app origin; popups and `target=_blank`; none replaces the page, resets its timer or typed state, opens a window or reaches the sentinel |
| Blobs | the four cases (marked own-origin UUID, unmarked, other origin, non-UUID path, with variants and both HTML and JSON content) each opened by link click and by script navigation: none replaces the page, its state or its timer, and no file is saved |
| External drops (Linux) | the sentinel URL and all 12 blob variants reach the page as trusted drops with the exact URL and the default action enabled; the page, typed state, timer, window count, Downloads and sentinel checks hold for each |
| Export | a marked own-origin blob with a hostile `download` name is saved under `practice-attempt-<stamp>.json` with the exact bytes; a second export never overwrites the first; nothing is written outside Downloads; an unmarked, foreign or non-UUID blob saves nothing |
| Import | the exported file is read back through a file input, also with a name holding spaces and non-ASCII characters |
| Home export/import (Linux) | a new sitting survives export, deletion, relaunch and import through Home, including the saved revision, snapshot and work visible on Resume |
| Calculator | `app.calculator-sitting` evaluates and saves `2^10`; `app.calculator-graph` draws both curve colours and announces their intersection in the graphing part; `app.calculator-keys` proves Table keeps focus in the panel |
| Storage | values (including 120 000 characters of non-ASCII text) survive a close and a relaunch; the store is in the `.dev` identifier folder of the profile |
| Instance | a second launch exits 0 at once, the first keeps one window, one main process and its page |
| Kill | SIGTERM of the app, SIGKILL of the app, SIGKILL of the app and its web helpers, each while a record is written every 100 ms: the store opens, no record below the recovered head is missing, at most `--kill-loss-ms` of writes are lost, and a write after recovery reads back |
| Teardown | no app, web helper or driver process outlives the run; the profile folder is gone; nothing new in the real data root |

## Home export and import on Linux

Run `--only app.export-import --fail-on-gap` to exercise this flow alone.
The check uses WebDriver clicks and keystrokes on the app's controls. It reads
the attempt keys in the temporary profile and never seeds or clears them.
If the catalogue probe already loaded the question scripts, the harness
relaunches first so the app can load them itself.

1. Check that Home and the attempt store are empty. Choose `fx-mini`, type
   a synthetic name in Setup, begin, start Section I, select B on question 1
   and mark it for review. Confirm Exit the Exam in More.
2. Match the Home row to the saved attempt, including its ID, student, fixture
   and catalogue hash. Open Export on that row and verify the named confirmation
   appears before any download. Confirm and require exactly one new file with
   the shell's name in the temporary Downloads folder. Parse the file and compare
   the complete `apcy-attempt` envelope, revision and snapshot with the saved work.
3. Acknowledge and confirm Delete for that same sitting. Verify its row and
   record are gone, then relaunch and check again. This discards in-memory state
   and catches a deletion that failed to reach disk.
4. Send the downloaded path to Home's own file input. Require a successful
   saved import, the same row, a new storage record ID and an identical attempt
   ID, revision and snapshot. Resume must show the same name, selection and
   review mark on question 1. The report records the filename, size, synthetic
   attempt ID and revision.

The separate `export.*` and `import.file-input` checks still use a page-built
blob and file input to test the shell independently. The Home check takes
no selector overrides.

## Navigation delivery

The 10 external actions and 48 blob actions each require successful delivery.
Each script must acknowledge the operation without an exception. Each link
must receive exactly one uncancelled click with the intended URL and target.
WebDriver clicks must be trusted and scripted clicks untrusted. A driver error,
missing link or missing click fails the vector even when the page stays intact.
The harness still checks the page, windows, sentinel and Downloads after each attempt.

## External drops on Linux

To check the drop paths and a real download on the same development binary, run

```sh
xvfb-run -a dbus-run-session -- node desktop-smoke/smoke.mjs \
  --only nav.drop,blob.drop,export.download --fail-on-gap --report smoke-report.json
```

WebKit skips URL navigation for drags that start in the page. The harness builds
`drop-source.c` once per run with `cc` and `pkg-config` in the isolated profile.
Each URL gets its own GTK process and source window. XTEST presses the button
inside that window, drags to the centre of the app's WebDriver window rectangle
and releases it. The helper offers the GTK browser link target `_NETSCAPE_URL`.
Offering `text/uri-list` directly gave a hover followed by a leave on the tested
shell, even with the navigation guard disabled.

The probe cancels only `dragover` to let WebKit dispatch `drop`. It requires a
trusted dragover, no page dragstart and exactly one trusted drop. It reads
`text/uri-list` during dispatch, checks the full URL including any fragment, and
checks `defaultPrevented` after dispatch. The report records the delivered URL,
trust, cancellation and timer ticks at and after delivery. A missing compiler
or library, helper error, eight-second drag timeout or missing delivery fails
the Linux check. The helper is test-only and never enters the app or installers.

## Negative tests

`checks.test.mjs` runs every check against a scripted stand-in (`fake-app.mjs`).
The unmodified Linux stand-in must pass without gaps. Each mutation must
fail its corresponding check, and every check must have at least one mutation.
Home mutations include a premature download, a different confirmation target,
an altered envelope or snapshot, a surviving record, an ignored upload and a
Resume screen that disagrees with storage.
Drop controls include a hover without a drop, a wrong URL, an untrusted or
cancelled event, lost typed state and a timer that stops at delivery. The client,
the profile, the `/proc` parsing, the PNG reader and the runner have their own
tests in `webdriver.test.mjs` and `support.test.mjs`. The client tests run against
a fake WebDriver server over real loopback HTTP.

The same properties were also checked against the real shell: copies of `src-tauri`
(kept outside the repository) with one defect each were built and the smoke was run
against each. Every defect was caught:

| Defect in the real shell | Failed checks |
|---|---|
| navigation guard allows everything | `nav.external`, `nav.popup`, `blob.non-uuid`, `nav.drop` (the dropped link replaced the page and reached the sentinel) |
| response-policy layer below the guard removed | `blob.own-marked`, `blob.drop` (both marked HTML and JSON drops replaced the page) |
| download hook removed | `export.download`, `export.no-overwrite` (WebKit then saves under the page's own `download` name) |
| download hook with a fixed name that overwrites | `export.download`, `export.no-overwrite` |
| single-instance plugin removed | `instance.second-launch` (the second process keeps running) |
| new windows allowed | `nav.popup` |
| policy removed from the config and the meta tag | `csp.refusals`, `csp.network`, `csp.document`, `csp.fonts`, `csp.violations`, `traffic.page` |
| title, width, minimum size and zoom keys changed in the config | `identity.title` (native title), `window.size`, `window.minimum`, `zoom.keys`, `zoom.ipc-violation` |
| a build with the release identifier | refused before anything starts (exit 2) |

Four more controls changed only temporary copies of the smoke against the
intact binary. Offering only `text/uri-list` produced zero drops, appending
`wrong` to the URL caused a payload mismatch and cancelling `drop` produced
`defaultPrevented=true`. Stopping the timer in the drop handler left its tick
count unchanged after delivery. Each made `nav.drop` fail even though the page
survived.

Two Home controls used disposable copies of the harness and the unchanged
`1af5cdc` development executable. Omitting the WebDriver upload timed out
waiting for Home's outcome. Selecting a file containing `{}` instead made
Home report an unreadable attempt and left storage empty. Both runs failed
`app.export-import` and passed all three teardown checks.

## Evidence of the Linux run

On 2026-12-19 the combined development executable from `1af5cdc` (SHA-256
`cedb1eca89263cda0cd97208564102aaa65ab3f8e9edffd92e49b54a470ca662`)
passed all 46 checks in 107.5 seconds with no failures, gaps or skips.
`check-smoke.mjs` accepted the full report. The rootless Podman run used
`localhost/apcy-smoke-env:1` with networking disabled, 1 GiB of shared memory,
a disposable archive mounted at `/work` and the Xvfb and D-Bus command above.
It ran Debian 12, WebKitGTK and WebKitWebDriver 2.50.6, tauri-driver 2.2.0,
wry 0.58.2 and Node 26.15.0.

The 29 Home assertions took 4.9 seconds. The app saved
`practice-attempt-20261219-053131.json` (1,685 bytes), then restored revision 3
of attempt `7adb4c2f33e26f40becaefccddd87d88` in a new record. Resume showed
B selected and the review mark set. Teardown removed the profile, found no
remaining processes and recorded no changes to the real profile.

### Earlier shell run

On 2026-12-17 in a Debian 12 container (WebKitGTK 2.50.6, `WebKitWebDriver` 2.50.6,
`tauri-driver` 2.2.0, Tauri 2.13.1 with wry 0.58.2, Rust 1.100.1, Node 26.15.0), under
`xvfb-run -a dbus-run-session --`, against the development binary built from the
static app of #71 and the `src-tauri` of B0.7, 44 checks passed, none failed
and two were gaps in about 102 s. The cached development binary's SHA-256 was
`0f6b822d6e91542ce09826f596f698824aae8eda1768462b9ebb4800ec6421c1`.

## Limitations

- **Resource timing.** WebKit does not report custom-scheme loads in resource
  timing, so the page-level traffic check is weak by itself; the sentinel server and
  the `/proc` socket check carry the evidence.
- **Violations before the first probe.** The violation log starts when the first
  probe of a launch runs, so a violation during page load is not seen.

### Running the Alpine AppImage smoke

From the repository root, configure the [kept desktop inputs](../scripts/desktop-alpine/README.md)
and build both AppImages with `tools/desktop-linux.sh`. Run
`tools/desktop-linux.sh smoke` to exercise the extracted development AppImage
under Xvfb and D-Bus, with its matching WebKitWebDriver and GTK drop source.
The report and logs are in a fresh directory under the build cache's `smoke/`.
