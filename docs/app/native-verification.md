# Linux desktop verification record

The Practice Exam desktop app is Linux-only and ships as an AppImage.
The WebKitGTK development runs below cover export, import, restart and saved
highlights. Candidate verification includes the installed release launch
and a [clean upgrade trial](clean-upgrade.md). AppImage distribution requires the [Alpine package and Rust licence gates](../../app/scripts/desktop-alpine/README.md).

| Evidence available in the repository | What it establishes |
|---|---|
| [Linux export and restart at `4ad89f4`](#linux-development-evidence-for-133) | All 46 stock checks passed. A logging build recorded the download callbacks. |
| [Linux saved highlights with `92d2779`](#linux-saved-highlight-focus-for-99) | Focus and click checks in the development webview at 100% and 200% zoom. |
| [Linux development smoke at `1af5cdc`](../../app/desktop-smoke/README.md#evidence-of-the-linux-run) | WebKitGTK 2.50.6 passed 46 checks, including trusted drops, blob navigation and the Home export/import round trip. |

## Alpine AppImage

Run `tools/desktop-linux.sh` from the root using the kept desktop inputs. The
matrix runs development and release AppImages on clean Ubuntu 22.04, Debian 12,
Fedora 45 and Alpine 3.25.1, with an additional Fedora 45 KDE Plasma 6 off-screen
Wayland session. Include the matrix table and both SHA-256 values with the
change. A separate `tools/desktop-linux.sh smoke` runs the 46 development
checks against the extracted AppImage using the matched WebKitWebDriver.
`tools/verify_local.py` supplies `verified-content` and `verified-guard`.
Hosted workflow results are optional.

The original Alpine launch evidence is on
[`spike/132-alpine-fable` at `ea29d1a`](https://github.com/junepark678/ap-cybersecurity-prep/tree/ea29d1a49f6891e91b7c2509e96ab34c0bf8d3f7)
and
[`spike/132-alpine-astra` at `b51def4`](https://github.com/junepark678/ap-cybersecurity-prep/tree/b51def42b752797134674d0b5917945ff05b1a8a).
They record the four clean hosts and the additional Plasma sessions. Fable
used Plasma Wayland on Fedora and Astra used Plasma X11 in the Debian trial.
Run a FUSE-mounted launch and a native Wayland trial before final release.
Print dialog #307 is open. Keep the probe's saved bytes on any export mismatch
for #308.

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
`app/`. The binary is `src-tauri/target/release/practice-exam` and its identifier
is `dev.apcyprep.practice.dev`. Use `fx-mini` for a short sitting and `fx-full` for split panes. Use the actual installed release
(`dev.apcyprep.practice`) for the launch and upgrade trials. Distinguish
observations made with a debugger or separate test harness. Do not add
hooks to shipped assets. If a probe cannot be delivered or observed, leave
that result missing.

## Navigation, download and import

Use the [full Linux smoke](../../app/desktop-smoke/README.md#running-it-linux)
against one unchanged development binary, then require
`node scripts/desktop-ci/check-smoke.mjs smoke-report.json` to accept its report.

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
   alone does not show the full callback sequence. Include the effect of the
   [WebKitGTK response policy](../../app/src-tauri/src/platform.rs).
4. Test a marked own-origin download with a hostile suggested filename,
   verify exact bytes and a fresh shell name in Downloads, then repeat
   and verify no overwrite. Unmarked, foreign and malformed downloads
   must save nothing. Separately test a file input with spaces and
   non-ASCII characters in the filename.
5. Follow the [Home round trip](../../app/desktop-smoke/README.md#home-export-and-import-on-linux)
   in the Linux shell. Start `fx-mini`, select B on question 1, mark, exit,
   confirm Export and check exactly one new shell-named file against
   the complete saved envelope. Keep a backup. Delete **only that test
   row**, quit and relaunch to confirm absence. Select the file in Home's
   own file input. Require a saved import, new storage record ID, same
   attempt ID, revision and snapshot, then Resume with the name, B and
   review mark intact. Check persistence on another restart. A memory-only
   import fails. This destructive test is separate from upgrade retention.

| Candidate check | WebKitGTK |
|---|---|
| External navigation, popup and drop | Missing |
| Own UUID + `#attempt-export`, HTML and JSON | Missing |
| Own UUID unmarked or `#export`, HTML and JSON | Missing |
| Marked other origin (loopback, foreign HTTPS, alternate scheme) | Missing |
| Marked non-UUID (word, uppercase, suffix) | Missing |
| Fragment at each callback and effective policy | Missing |
| Download bytes, no overwrite and refusals | Missing |
| File input and actual Home export/import/Resume | Missing |
| [Clean upgrade](clean-upgrade.md) | Not run |

**Block shipment for any failed navigation,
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
  transition in the upgrade trial. The in-place AppImage upgrade is still
  missing. Use an actual app-created synthetic sitting throughout.
- **Outside #133.** Power loss is outside the process-kill experiment.
  Linux physical keyboard and desktop grabs, session-bus diagnosis,
  NVIDIA/Wayland, older AppImage hosts, Playwright WebKit, `tauri dev`,
  font coverage, signing, optimization and the pre-content catalogue build
  are separate from this verification. The build/configuration and Linux
  smoke remain with #132 and the final cross-release scan with #67.
