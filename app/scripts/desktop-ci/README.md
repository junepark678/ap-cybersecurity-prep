# Desktop CI evidence

[ADR 0002](../../../docs/decisions/0002-tauri-desktop-shell.md) defines the desktop checks for #132.
[The workflow](../../../.github/workflows/desktop.yml) runs on the following events.

| Event | Linux smoke | Windows smoke | All three bundle builds |
| --- | --- | --- | --- |
| Push to `main` or `cand/**` | Required | Advisory | Required |
| PR changing `app/**` | Required | — | Only for `app/src-tauri/**` or a workflow change |
| PR changing the desktop workflow or shared release render script alone | — | — | Required |
| Manual run | — | — | Required |

After ten consecutive successful Windows smoke jobs on `main`, remove the job's
`continue-on-error` in a reviewed change. Count the smoke job and its report,
since the overall workflow can pass when that job fails.

## What the artifacts prove

The smoke jobs record the executable hash, results, gaps, screenshot and logs.
Linux requires a single full report with every check passing exactly once.
This includes the independent shell download and file input probes and the
[Home export and import flow](../../desktop-smoke/README.md#home-export-and-import-on-linux).
Windows uses a fresh hosted runner and the development identifier's own data
folder. Its Home roundtrip remains manual because Downloads is shared.

Bundle jobs derive Rust notices before the release build and check the installed
licence file against the combined web and Rust notices. The inventory must derive
the same Rust notices after installation. It uses both targets for a universal Mac.
The no-Python scanner reopens each package and checks the installed tree against
the independent inventory. A final check binds the native and package filenames
and hashes to the reports. Only a successful job uploads installers, notices,
per-package inventories and reports, launch evidence and `SHA256SUMS`. On failure
the evidence folder can include an inspection after a failed inventory.
Windows can also upload `$RUNNER_TEMP/nsis-components-unverified.json` as
`desktop-nsis-diagnostics-<sha>-<arch>`. This earlier component record comes
from the silent install, before notice checks and launch. Neither diagnostic
can qualify a package.

The Ubuntu preparation job and App CI share [the render step](../../../.github/render-release.sh).
When the release decisions require page evidence, the desktop job passes only
`pages.json` and `key.csv` for those forms to the three runners. Each runner
installs the locked compiler. Verification recompiles the release, checks every
catalogue entry in [manifest order](../../../exams/released.yaml) and compares
both scripts and the referenced figures with the compiled packages. It matches
the verified file hashes to the Brotli streams embedded by the pinned Tauri
build in each installed executable, including both slices on macOS.

The empty release must register zero entries and display the heading, load error
and specific empty-list detail. A populated release must show the numbered forms
in order with their question counts, Choose actions and initial statuses. Package
titles can differ from those numbered labels. Linux and Windows also check the
registered catalogue, title, origin and a painted frame. The development smoke
separately requires both fixtures.

- Linux installs the deb with a private dpkg database. For the AppImage the runtime
  extracts its own tree and WebDriver starts its `AppRun`. The scanner uses
  `unsquashfs` independently. The job logs hashes of the actual bundler tools.
- Windows installs NSIS silently into a new directory, launches the installed
  executable, checks its WebView2 window and scans the generated NSIS script.
- macOS copies the app from the read-only DMG, checks both signed slices, archives
  the installed app with `ditto` and verifies the archive as well. Each launch must
  stay up ten seconds, create or reuse the app's WebKit data folder and present the
  expected title and content. The probe uses Accessibility or System Events with
  text recognition inside the captured window. The capture fallback zooms out
  if the full list does not fit. It quits, rejects a real blank
  WKWebView with the same decorations and relaunches. A failed capture is a failure
  of the test, including for the negative control.

## Windows session diagnostics

The [Windows job at 271df69](https://github.com/junepark678/ap-cybersecurity-prep/actions/runs/49980346930/job/154059872173)
reported WebView2 and EdgeDriver 158.0.4370.61. The client stopped waiting for
`POST /session` after 60 seconds. That request combined launch and attachment,
so the log could not establish whether the installed app had opened.

The NSIS probe uses Microsoft's [WebView2 attach procedure](https://learn.microsoft.com/en-us/microsoft-edge/webview2/how-to/webdriver#step-4b-attaching-microsoft-edge-webdriver-to-a-running-webview2-app).
It refuses an existing release profile and starts the installed executable once.
Only that child receives the temporary loopback debugging flags. The release
URL must appear within 60 seconds. Before and after attachment the same
WebView2 child must own the listener. The session goes through `tauri-driver`
to the signed, version-matched EdgeDriver and has a separate 90-second timeout.
The normal window assertions and screenshot still run through WebDriver.

On failure, check `evidence/nsis-session.json` for the last phase, elapsed
times, process IDs, versions and errors. The job also prints the report on
failure. Session or cleanup errors fail verification. The separate
[component review](windows-inventory.md) still blocks distribution.

## Verification status

From `app/`, run `pnpm install --frozen-lockfile` and
`node --test scripts/desktop-ci/*.test.mjs`. Use actionlint 1.7.12 or another
version with YAML anchor support. Run the smoke client unit tests before installing
WebKitWebDriver because the CLI's missing-driver test searches the system path.

Local integration on Debian 12 with WebKitGTK 2.50.6, Node 26.15.0, pnpm 12.29.0,
Rust 1.100.1 and tauri-driver 2.2.0 used the shell at `31c3e21`, smoke at `f9cee60`
and inventory at `feaeccb`. Both lockfile mutations failed as expected. The Linux
smoke recorded 42 passes and four gaps covering external navigation and blob drops,
vendored fonts and the app's own export/import controls. Both release packages
launched, showed the expected empty-catalogue state and carried matching notices.
The extracted and installed trees matched for the deb and AppImage. The inventory
blocked promotion on unreviewed components including the GStreamer plugin,
deb dependencies and AppImage libraries. No approved installer resulted.

The integrated Linux run at smoke revision `23b1fad` passed 44 checks, including
external GTK drops for the sentinel and all twelve blob variants. CI requires
both drop checks, all declared font faces and the app's own `app.export-import`
check. The Linux report has no gap exceptions.

The [Ubuntu 22.04 Linux inventory review](../native-inventory-linux/README.md)
records the deb plugin, packaged notices and OS dependencies. The local deb
passed inventory and independent scanning. The AppImage remains blocked on
its runtime, GTK hook and Ubuntu package reviews. Its packaged source index
records the observed files and source descriptors for review.

The [Windows inventory](windows-inventory.md) records a fresh NSIS install
and launch at `fdb4270`. The current candidate still needs a fresh install,
an upgrade trial and development smoke.

Pending evidence includes the hosted Ubuntu PR and main runs, inventory approvals
for the actual shipped components and macOS crate notices,
macOS compilation, signed slices, window captures and
the blank control, and verified artifact listings with checksums on all three
platforms. The manual platform checks remain with B0.8 and the release gate.
