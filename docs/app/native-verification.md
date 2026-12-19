# Native desktop verification record · #133

**Open as of 2026-12-19.** The Linux development runs below cover export,
import, restart and saved highlights. Windows and macOS verification and
the first [clean upgrade trial](clean-upgrade.md) remain outstanding.
The macOS checklist also belongs at the #99 gate.

This record covers B0.8 in [ADR 0002 §§3–5, 7 and 12–13](../decisions/0002-tauri-desktop-shell.md).
It changes no shipping decision, including the
[Windows component block](../../app/scripts/desktop-ci/windows-inventory.md)
and [Linux packaging reviews](../../app/scripts/desktop-ci/README.md#verification-status).
Browser runs, unit tests and source inspection cannot qualify a native backend.

| Evidence available in the repository | What it establishes |
|---|---|
| [Linux export and restart at `4ad89f4`](#linux-development-evidence-for-133) | All 46 stock checks passed. A separate logging build recorded the download callbacks. |
| [Linux saved highlights with `92d2779`](#linux-saved-highlight-focus-for-99) | Focus and click checks in the development webview at 100% and 200% zoom. |
| [Linux development smoke at `1af5cdc`](../../app/desktop-smoke/README.md#evidence-of-the-linux-run) | WebKitGTK 2.50.6, 46 passes including trusted drops, blob navigation, shell downloads, file input and Home export/delete/relaunch/import/Resume. Historical evidence for that binary. No per-callback URL trace or candidate run here. |
| [Windows installed launch at `fdb4270`](../../app/scripts/desktop-ci/windows-inventory.md#decisions-and-remaining-evidence) | WebView2 158.0.4370.61, expected HTTPS origin, title and empty-catalogue error. This was a fresh NSIS install. The record supplies no upgrade, development smoke or streak result. |

## Recording a run

Use **missing** for absent evidence, including harness gaps and skipped or
undelivered checks. Use **pass** only for an observed expected result and
**fail** for a contrary observation. Record a scoped follow-up issue for
each failure. A **deferral** names the reason and the event that reopens
the check. Neither missing nor deferred counts as success.

Append the following for each run and update the relevant rows below.
Commit the completed checklist with the results. Attach redacted logs and
captures to the run or review and link them before CI artifacts expire.

| UTC date, operator, OS/build, CPU, webview version, keyboard layout, display scale | Commit, build type, binary SHA-256, identifier and clean profile | Check, input and observed output | Verdict, job/report/capture link, follow-up or reason |
|---|---|---|---|
| — | — | No candidate evidence entered | Missing |

Use only synthetic attempts, names, clipboard content and files. Use a new
disposable account or VM with empty Downloads and no existing app folders
for each independent test. Keep the same account and profile across a
restart or upgrade. Keep evidence outside the checkout. Never upload
profiles or personal paths. Preserve evidence before disposing of the VM.

For fixture checks follow the [build prerequisites](../../app/README.md#desktop-builds)
and run `pnpm install --frozen-lockfile` and `pnpm desktop:dev-build` from
`app/`. The binary is `src-tauri/target/release/practice-exam` (`.exe` on
Windows), identifier `dev.apcyprep.practice.dev`. Use `fx-mini` for a short
sitting and `fx-full` for split panes. Use the actual installed release
(`dev.apcyprep.practice`) for the launch and upgrade trials. Distinguish
observations made with a debugger or separate test harness. Do not add
hooks to shipped assets. If a probe cannot be delivered or observed, leave
that result missing.

## Windows · WebView2

### Smoke and the main-branch count

Use [desktop-smoke-windows](../../.github/workflows/desktop.yml) on a push
to `main` or `cand/**`. The fresh runner uses `tauri-driver` 2.2.0 and
[edge-driver.ps1](../../app/scripts/desktop-ci/edge-driver.ps1) in pwsh.
Record the installed Evergreen WebView2 and signed msedgedriver versions
from the log. Their first three components must match. The following is
the smoke invocation from `app/` in runner Bash after driver setup.

```sh
mkdir -p "$RUNNER_TEMP/smoke"
node desktop-smoke/smoke.mjs --shared-profile --app src-tauri/target/release/practice-exam.exe \
  --report "$RUNNER_TEMP/smoke/report.json" --artifacts-dir "$RUNNER_TEMP/smoke" \
  2>&1 | tee "$RUNNER_TEMP/smoke/smoke.log"
```

Use Bash with `pipefail` as in CI. Windows shares known folders. Do not
pass `--reset-dev-profile`. The harness removes its development data on
teardown and leaves shared downloads. Capture the actual WebView2 data
path during a separate manual launch if necessary.

| Check | Required observation | Result |
|---|---|---|
| Full smoke | Inspect `desktop-smoke-<sha>-Windows-<arch>`, including `report.json`, screenshot and logs. Match binary, engine and drivers. Compare against `node desktop-smoke/smoke.mjs --list` plus teardown. Include window sizing, both fixtures (8 and 60 questions), CSP, fonts, traffic, instance and storage. Record all failures, skips, notes and gaps. | Missing |
| Origin and secure context | `identity.origin` reports a match for `self.origin` = `https://tauri.localhost` and URL ending in `/`. `identity.secure-context` requires `isSecureContext === true`. Verify `storage.roundtrip` after relaunch. | Missing |
| Data path | Record the observed user-data folder and active profile under the expected `%LOCALAPPDATA%\dev.apcyprep.practice.dev\EBWebView\` and show reuse after restart. Check the release path separately in the upgrade trial. | Missing |
| Native gaps | Verify the native title, one remaining app process/window after a second launch, no external app connections and loopback-only driver listeners using OS window, process and socket evidence. | Missing |
| Input, zoom, kills, downloads and NSIS | Complete the tests below and the [in-place trial](clean-upgrade.md). | Missing |

Inspect the individual job and report. The job is advisory and the
[client](../../app/desktop-smoke/smoke.mjs) can exit zero with gaps.
In particular the [harness](../../app/desktop-smoke/harness.mjs) has no
Windows OS key sender, socket inspection, storage location check or kill
test. The [checks](../../app/desktop-smoke/checks.mjs) leave native drops
and the Home round trip to manual Windows verification.

Log consecutive `main` pushes in order, one entry per push. Require a
successful Windows smoke job with a matching complete report and no failed
checks. Keep listed platform gaps visible. A failed job breaks the streak.
A missing report or skipped job cannot establish continuity. Exclude PRs,
candidate pushes and manual runs. Never count a rerun twice. At ten
consecutive greens request a reviewed change to remove `continue-on-error`.

| main push SHA and UTC | Job link and attempt | Report, failures and gaps | Consecutive greens |
|---|---|---|---|
| No history entered | Missing | Missing | Unknown / 10 |

### Native keys and zoom on Windows and macOS

Use a physical keyboard in the focused app. OS-level injection can test
accelerators and menus, but record physical delivery separately if using
it. WebDriver injection alone cannot establish delivery. Record layout,
Fn mode, AltGr, keyboard navigation settings, grabs and focus.
For each chord record screen, key/code and modifiers where observable,
delivery, app action count, native side effect and fallback result.
[The page probes](../../app/desktop-smoke/probes.mjs) include
`installKeyRecorder` and `takeKeys` for an attached test session.

1. On Windows confirm [`browserAcceleratorKeys: false`](../../app/src-tauri/tauri.conf.json).
   Recheck `keys.delivered` with OS input. Try F6, Shift+F6, Ctrl+Alt+T,
   Ctrl+Alt+Shift+D, Ctrl+Alt+1, Ctrl+Shift+1 and Shift+Tab. Require trusted
   delivery with the correct modifiers. F5, Ctrl+R and Ctrl+Shift+R must
   leave the page, state and timer intact.
2. On **each** OS exercise every binding in the appropriate
   [KEY_ACTIONS column](../../app/src/shell/hooks/keymap.generated.ts)
   (`standard` or `mac`), including alternatives, all digits 1–4 and the
   editor. Use a timed Section I with the relevant controls enabled, then
   a writable Section II response. Compare with More → Shortcuts and the
   visible controls. Require one intended action per press and no menu
   collision. Try Control+comma, release, then each assigned fallback.
   Record a swallowed primary separately even if the fallback succeeds.
3. At fixed window size and display scale, reset with Ctrl+0 or Cmd+0.
   Outside the editor step in with Equals/Plus and out with Minus using
   that modifier, through both limits, then reset. Check both directions,
   the full frame, dialogs, focus and return to the initial viewport.
   Record every settled step using the [zoom method](reading-aids.md#zoom-method).
   Estimate percent as 100 × reset inner width / current inner width and
   cross-check height, allowing pixel rounding. On Windows record whether
   disabling accelerators also disables zoom. If it does, record the
   observed failure and a reasoned #88 decision on app-level zoom or
   revisiting the setting. No fallback decision has been made here.

| OS | Physical keyboard and OS event logs | Zoom key, step, inner width × height, scale, percent, limits and reset | Decision and evidence |
|---|---|---|---|
| Windows | Missing | Missing | Pending observation |
| macOS | Missing | Missing | Pending observation |

### Windows forced termination

The smoke's `kill.*` cases are Linux-only. Plan a separate, supervised
Windows development run with an external recorder. Windows process cleanup
in the harness does not measure loss. Keep one previously saved synthetic attempt
as a control. Record wall-clock milliseconds on one clock, process tree,
sampling interval and the lag between last sample and termination.

1. First measure normal close and restart, then a forced exit one second
   after a known write. Separately repeat app-only and app-plus-WebView2
   tree termination during writes. Identify exactly the owned development
   process by full path and ancestry as in [driver.mjs](../../app/desktop-smoke/driver.mjs).
   Recheck live ownership before terminating. Abort on ambiguity. Never
   terminate helpers by image name. Record which helpers actually exited.
2. For the engine measurement, run `startKillWriter(100)` from the probes
   through a test session, wait for at least 20 successful writes, sample
   `readKillWriter()` immediately before termination, then relaunch with
   the same profile before teardown. Require zero writer errors and a
   readable `apcy:smoke:kill-head`. Record the last seen and recovered
   sequence numbers and timestamps. Report sampled loss as
   `max(0, seen − recovered) × 100 ms`. Check for holes in the numbered
   keys through the recovered head. Check that a new write reads back. Start
   each repetition without stale probe keys. This writer bypasses coalescing.
3. Measure application loss separately following the
   [storage experiment](storage.md#linux-kill-measurements-2026-12-17).
   In a test-only session exercise the actual storage adapter on a new
   `fx-mini` Section II response. Replace A with an edit timestamp every
   25 ms. Log each input and successful attempt-key `setItem` return
   outside the process. Vary kill delays (1.20, 1.45, 1.60, 1.89 and
   2.17 seconds per target). Relaunch, inspect the saved response before
   Resume, then check earlier work, deadline reconciliation and a new
   save across another restart.
4. Report all trials and the largest observed loss for each target. For
   missing edits give kill time minus oldest missing input time and the
   age of the first missing accepted write at kill, zero if none. Compare
   with **250 ms coalescing plus webview commit delay**, including measured
   scheduling lag. Preserve sampling uncertainty. Neither the Linux
   `--kill-loss-ms` default of 1500 nor the ADR spike is a Windows bound.
   Fail on corruption, lost earlier records, failed recovery or unexplained
   loss. Multi-second losses trigger review of a file-backed adapter before
   release. Process termination gives no power-loss guarantee.

| Target | Times, seen → recovered, gaps and maximum loss (ms) | Accepted but lost (ms), restart and follow-up |
|---|---|---|
| Clean close and delayed forced exit | Missing | Missing |
| App only | Missing | Missing |
| App and owned helpers | Missing | Missing |

## macOS · WKWebView

### Installed launch and blank control

Use the `desktop-bundle` macOS universal job. From `app/` the job type-checks
with `xcrun swiftc -typecheck scripts/desktop-ci/mac-launch.swift`. After
the release build, [bundles.mjs](../../app/scripts/desktop-ci/bundles.mjs)
invokes the compiled [launch probe](../../app/scripts/desktop-ci/mac-launch.swift)
during `node scripts/desktop-ci/bundles.mjs verify`. This needs the prepared
runner, release inputs and notices. Type-checking alone exercises no window.

Attach the job link and original images. Inspect `evidence/` in
`desktop-<sha>-macOS-universal` for both `dmg` and `zip` prefixes. A failed
job's `desktop-diagnostics-<sha>-macOS-universal` only supplies diagnostics.

| Check for each prefix | Pass evidence | DMG | ZIP |
|---|---|---|---|
| Launch, quit and relaunch | No existing release profile before DMG. Installed app stays up 10 s on each launch, creates/reuses WebsiteData, has title `Practice Exam` and quits cleanly. Save `<prefix>-{launch,relaunch}-window.txt` with PID, size, route and path. | Missing | Missing |
| Capture dimensions | Record window dimensions (at least 960×540), actual PNG dimensions and scale (1× or 2×, height error under 2 px) for launch, blank and relaunch. | Missing | Missing |
| Webview content | Preserve `<prefix>-{launch,relaunch}.png`, OCR `.txt`, `-ax.txt` and any `-zoom-*` captures. Body crop excludes 12 points each side, 56 top and 12 bottom. Require nonempty body OCR and expected lines from `expected-page.json` through Accessibility or System Events title plus OCR. Verify the empty-list error or all ordered cards as applicable. | Missing | Missing |
| Negative control | Same title, size and decorations around a real blank WKWebView. Require `<prefix>-blank.png`, empty normalized body text in `<prefix>-blank.txt`, failed content match and log `Blank WKWebView rejected`. Missing capture or permission error fails the probe. | Missing | Missing |

### Real Mac checklist for #133 and #99

Run on real hardware. Use the fixture binary for work that requires a
playable form and record the installed universal build separately. Attach
the [key and zoom tables](#native-keys-and-zoom-on-windows-and-macos)
and the following completed rows with hardware and OS versions.

| Check | Exercise and acceptance | Result and evidence |
|---|---|---|
| Chords and Tab order | Record every Mac binding and fallback. Try F6 with and without Fn. Tab and Shift+Tab from Home through Setup, the frame, split panes, More, a modal, editor and footer. Log the actual sequence in both directions. Buttons must be reachable, focus visible, modal contained and focus restored. F6/Shift+F6 cycle [available regions](../../app/src/shell/regions.ts) and skip inert controls. | Missing |
| Edit exactly once | In a writable response type `alpha`, Cmd+A then Cmd+C. Verify selection stays in this box and clipboard matches. Cmd+X removes it once. Cmd+V twice with a pause between edits must yield two copies. Step back and forward through distinct history entries with Cmd+Z and Cmd+Shift+Z. Check Cmd+Y too. Repeat via Edit menu items and log event counts and intermediate text to catch duplicate actions. | Missing |
| Editor controls | Check [formatting, picker, toolbar and native context menu](editor.md#keys). Try Cut, Copy and Paste from toolbar and menu, record permission and refusal notice, verify read-only Copy and no read-only edit. Confirm Shift+Plus/Minus with Cmd formats the selection without zooming. | Missing |
| Default menu | Try Cmd+H/M/W/Q, Edit accelerators and Control+Cmd+F in context. Record hide, minimize, close, quit and fullscreen results and any swallowed app chord. Restore or relaunch between cases. Consider a custom menu only for a demonstrated collision. | Missing |
| Zoom and fullscreen | Fill the step table. Test native fullscreen and return. Separately exercise HTML `requestFullscreen()` from a user gesture in a test session, observe `document.fullscreenElement`, dimensions and Escape restoring the window without triggering a page action. No app fullscreen control is assumed. | Missing |
| Data and resume after quit | Observe `tauri://localhost` and `~/Library/WebKit/<identifier>/WebsiteData/` for the actual build. In a timed sitting save B and a review mark, note the deadline, quit with Cmd+Q, verify process exit, wait a measured interval, reopen and Resume. Require the same sitting and work, elapsed time charged and deadlines reconciled before input. | Missing |
| Export and file input | Complete the same-build regression below, including actual Home controls and persistence after import. | Missing |
| System floor | On macOS **13.0** record the actual WKWebView/WebKit build. Compare with [ADR §6](../decisions/0002-tauri-desktop-shell.md#6-rendering-fidelity)'s Safari 16.4 target. Check computed layout and interaction at 1280×768 and 960×540, including layers, `:has()`, `:focus-visible`, container queries, `dvh`, `color-mix()`, Grid/Flex, inert and dialogs. Exercise feature fallbacks, including annotations. Record unsupported features and broken layout or focus. A newer OS cannot establish this floor. | Missing |
| Universal build | Record native Apple silicon behavior. Repeat installed launch, input, export and quit/resume on physical Intel with the same universal artifact. Slice inspection or translation alone cannot qualify Intel. | Apple silicon missing. Intel deferred until Intel hardware is available. No Intel claim. |

## Navigation, download and import on all three platforms

Run the following on **one unchanged development binary per backend**.
On Linux follow the [full smoke recipe](../../app/desktop-smoke/README.md#running-it-linux)
and require `node scripts/desktop-ci/check-smoke.mjs smoke-report.json`
to accept that single report. On Windows use the full smoke above plus
the missing native cases. On Mac there is no `tauri-driver` route. Use a
native test session capable of observing the real webview. No automated
Mac regression or Windows external drop source is provided at this revision.

1. Follow `blobCases` in [checks.mjs](../../app/desktop-smoke/checks.mjs).
   Use `makeBlobUrl` in the live page for HTML and JSON and keep the URLs
   alive. For each variant try a link **without** `download` by trusted
   click and scripted click, `location.href`, `location.assign` and a
   native drop from a separate process. Record each vector independently.
   Also exercise `nav.external`, `nav.popup` and `nav.drop` with the
   loopback sentinel.
2. Require actual delivery. Record the exact URL, one uncancelled click
   with the intended trust, or successful script dispatch. For drops
   require a trusted dragover, no in-page dragstart and one trusted,
   uncancelled drop with the exact `text/uri-list` including fragment.
   A hover, script exception or cancelled event cannot show protection.
   Check the same page token, typed state, advancing timer, one window,
   unchanged Downloads and no sentinel hit after every action.
3. Trace the URL at creation, navigation (if called), download request and
   completion in the native backend. Record exact fragment, absent callback
   or inability to observe each separately. Compare [the guard](../../app/src-tauri/src/guard.rs)
   and [download handler](../../app/src-tauri/src/export.rs). A saved file
   alone does not show the full callback sequence. Only Linux implements
   [extra response interception](../../app/src-tauri/src/platform.rs).
   On Mac record whether the existing download hook with the ordinary
   guard, without extra interception, permits export while blocking all
   document loads. This remains unanswered.
4. Test a marked own-origin download with a hostile suggested filename,
   verify exact bytes and a fresh shell name in Downloads, then repeat
   and verify no overwrite. Unmarked, foreign and malformed downloads
   must save nothing. Separately test a file input with spaces and
   non-ASCII characters in the filename.
5. Follow the [Home round trip](../../app/desktop-smoke/README.md#home-export-and-import-on-linux)
   on each backend. Start `fx-mini`, select B on question 1, mark, exit,
   confirm Export and check exactly one new shell-named file against
   the complete saved envelope. Keep a backup. Delete **only that test
   row**, quit and relaunch to confirm absence. Select the file in Home's
   own file input. Require a saved import, new storage record ID, same
   attempt ID, revision and snapshot, then Resume with the name, B and
   review mark intact. Check persistence on another restart. A memory-only
   import fails. This destructive test is separate from upgrade retention.

| Candidate result and evidence | WebKitGTK | WebView2 | WKWebView |
|---|---|---|---|
| External navigation, popup and drop | Missing | Missing | Missing |
| Own UUID + `#attempt-export`, HTML and JSON | Missing | Missing | Missing |
| Own UUID unmarked or `#export`, HTML and JSON | Missing | Missing | Missing |
| Marked other origin (loopback, foreign HTTPS, alternate scheme) | Missing | Missing | Missing |
| Marked non-UUID (word, uppercase, suffix) | Missing | Missing | Missing |
| Fragment at each callback and effective policy | Missing | Missing | Missing, including hook sufficiency |
| Download bytes, no overwrite and refusals | Missing | Missing | Missing |
| File input and actual Home export/import/Resume | Missing | Missing | Missing |
| [Clean upgrade](clean-upgrade.md), including NSIS on Windows | Not run | Not run | Not run |

**Block shipment on the affected platform for any failed navigation,
download or import regression.** Record the exact failing URL and vector,
engine, build hash, before/after state, traces and a new follow-up issue.
If a non-download document replaces the UI, require platform policy-layer
interception below `on_navigation` or an amended export decision and a
passing rerun before shipment. Preserve the real export requirement.

### Linux development evidence for #133

On 2026-12-19, the [Linux smoke procedure](../../app/desktop-smoke/README.md#running-it-linux)
passed 46 of 46 checks on `4ad89f458964b2921f289b1e547e47b4ddb69687`.
The run used a fresh profile, synthetic fixtures, WebKitGTK 2.50.6,
Tauri 2.13.1 and Xvfb on Debian 12.15 in an offline container. The
report validator accepted the single unfiltered run. The installed
candidate and upgrade rows above still need separate runs.

| Development evidence | Observation |
|---|---|
| Navigation | All 48 blob actions and 12 additional trusted blob drops preserved the page and timer. External navigation, popup and drop checks passed. |
| Download | The shell chose a fresh name on both saves, preserved both payloads and refused the unmarked, foreign and malformed cases. |
| File input | The original file and a copy named `attempt ü 1.json` yielded the same content. |
| Home | One 1,685-byte export matched the saved envelope. After deleting the original and relaunching, import restored the snapshot under a new record ID. Resume showed B and the review mark on question 1. |

A supplemental run with the same executable checked a second restart.
The imported revision was 4. Resume saved revision 5, and the complete
stored record at revision 5 matched after restart. A second Resume
restored the same answer and mark.

A separate logging build traced one ordinary Home export. The page
appended `#attempt-export` to the object URL. Navigation, the download
request and successful completion each received the same marked URL
once. No blob URI was observed at the WebKitGTK response-policy hook
during that download. The stock run did not log callback URLs.

| Record | SHA-256 |
|---|---|
| Stock executable before and after the run | `feb360e7ad7445dbe174c927d5360253f800cfaa06548b895f8ac3e7f17ac9ef` |
| Stock smoke report | `760a2589176b8e155fbf879c3b30a3d3b9c676f938d97bff25ac034c77ca4b73` |
| Logging build | `9c25dd767371f8dade75507179aea42d35a9ef09c0fb779b73a836b3d7b420fe` |

### Linux saved highlight focus for #99

On 2026-12-19 the offline development build used desktop `dc217f8` with
`app/src` and `app/e2e` from `92d2779`. Its executable SHA-256 was
`0781f8a66469e7fcaf5695e6db373c1c2464366573d3fc914cce3b6d88923740`.

At 960×540 and 1280×768, scroll the Source 1 log to the right edge and
press Tab to return to the saved “026-0” highlight. The WebKitGTK
captures showed all 390 expected focus pixels at 100% zoom and all
1,608 in each of four captures at 200%. Across the log and table
probes, all 39 clicks opened the intended highlight and focused Notes.

For highlights wider than the visible area, the check covered the leading
edge. At 200% the outer frame can scroll the row number out of view.
The oversized table probe constrained the table width for diagnosis.
One startup timed out and succeeded on an unchanged retry.

## Remaining ADR §12 boundaries

- **Deferred until the next Tauri version pair exists.** Record the version
  transition in the upgrade trial. The ordinary installer upgrade is still
  missing. Use an actual app-created synthetic sitting throughout.
- **Outside #133.** Power loss is outside the process-kill experiment.
  Linux physical keyboard and desktop grabs, session-bus diagnosis,
  NVIDIA/Wayland, older AppImage hosts, Playwright WebKit, `tauri dev`,
  font coverage, signing, optimization and the pre-content catalogue build
  are separate from this verification. The build/configuration and Linux
  smoke remain with #132 and the final cross-release scan with #67.
