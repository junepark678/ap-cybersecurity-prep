# SAT Form 1 offline pilot

On 22 December 2026 (KST), all four adaptive routes passed in Chromium over
loopback and local files, WebKit over loopback and the Linux x86-64 development
AppImage. Each run presented and reviewed the same 98 distinct IDs in order.
The eight answered pretest questions received no credit. Each module included
wrong and omitted answers. The runners checked each outcome and the section and
domain counts against the [independent ledger](../app/e2e/support/sat-pilot-ledger.ts).
The ledger reads the frozen slots and authored keys directly. It uses neither
the application grader nor the compiled plan to calculate expected results.

| Response set | Reading 1 | Reading 2 | Math 1 | Math 2 | Correct | Browser | Linux |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| lower-lower | 14 | 6 | 11 | 5 | 36/90 | 3 pass | pass |
| lower-upper | 14 | 6 | 12 | 8 | 40/90 | 3 pass | pass |
| upper-lower | 15 | 9 | 11 | 5 | 40/90 | 3 pass | pass |
| upper-upper | 15 | 9 | 12 | 8 | 44/90 | 3 pass | pass |

Each response set starts in `r1`, follows the indicated `r2-lower` or
`r2-upper` branch, skips the break, then takes `m1` and the indicated
`m2-lower` or `m2-upper` branch. These are practice diagnostics.

## Cases and results

- **Browser timing and recovery passed.** Standard timing, reload after the
  second response, advance the browser clock 75 seconds while away, then
  verify the saved response, attempt ID and unchanged deadline on resume.
  All twelve exports match the pinned plan. The review stays open just
  before the original first deadline and times out just after it. The
  remaining modules run to timeout under the Playwright clock.
  The export records 32, 32, 35 and 35 minutes with each ending by timeout.
  The review includes every item, and the requested question files match
  the chosen modules. Only the visited branches contribute to the totals.
- **Linux timing and recovery passed.** Each route ran in a fresh profile.
  After the same interruption, the actual first timer ran to expiration,
  recording `used=1920000` milliseconds and `endedBy=timeUp` on all four
  routes. The remaining modules used the normal early finish controls.
  These four runs used the route driver before the additional tools checks.
  A second set exercised the tools on every route
  and ended all sections manually. The wrapper rerun also passed all four.
  The current timed driver additionally holds the interruption for three
  seconds, checks the original deadline on resume, checks that the first
  module is still live shortly before that deadline and requires observed
  expiry within two seconds of it.
- **Math tools passed.** The three browser configurations kept Math tools
  out of Reading and Writing. They checked the triangle reference, an entry
  of 42 at `sat-1-m1-q12`, both calculator modes, graph rendering and the
  eight greenhouse points from `sat-1-m1-q20`. The fitted slope was 3,
  the intercept 12 and the prediction at 4.5 was 25.5. Linux also verified
  the reference and fitted graph, coefficients and prediction. Upper Math
  response sets include an exact fractional entry.
- **Failure detection passed.** The positive suite passed all 15 cases
  without skips or retries. The separate lower-lower control expected
  35/90 and saw 36/90. The gate requires this precise assertion failure.
  Seeding the positive run instead caused all three lower-lower cases to
  fail and the command to exit 1 before the control. A browser crash or
  missing results file cannot count as the expected failure. Supplying a
  stale revision stopped the gate before the browser started. The gate
  checks both the package on disk and the opened attempt against the
  accepted plan. Each route attachment records its build, plan and clock
  observations.
- **Findings and retests.** The first desktop driver moved past the
  interrupted question and later failed to scroll a choice into view.
  Both driver fixes passed the route reruns. The numeric-entry announcement
  test now records repeated mutations instead of silently suppressing them.
  Its live-region test passed on the regular development fixtures in Chromium
  and WebKit. No item, engine or calculator defect remains from this run.
  It did not test physical assistive devices, other desktop platforms or
  release distribution.

## Inputs

The browser revision was `b356c8bc3b319c900dc0f830dbc7549c67362417` on
base `e7f7813f66c63dec3b9bce5fb97b90b5b133fbe5`. The Linux build used
`b5de95b239690ff8739aa3d04317ee4aaf942c67`. A recursive comparison of
the two web directories found identical files apart from the revision
record in `QUALIFICATION-ONLY.json`. The route JSON also matched byte for byte.
Only `sat/1/sat-1` was present in the plan catalogue. The builder retains
the existing legacy packages and marks the output as qualification only.

| Input | SHA-256 |
| --- | --- |
| SAT-1 plan | `7c67d7d0d17bb3b2d99a1c4f9c2ca78c50e065c84133cac32be1fff35b9900e6` |
| Plan manifest | `7373943bfb471669c4003cce083fefd72a1f862b80063ce559f0f5463649855a` |
| routes.json | `df07f049b1e142853ea925a8a708b2cd292893e821e85c38b2a7c5926d3f9b42` |
| Desktop inputs | `05b078598ff9e56e63954a731e3ac68d45aed50d63b4425683a66593b6d32444` |
| Development AppImage | `f46bb4ee5cf40022653a2f636e7b0a8ce3b3f69ef72364001a6e9938665e25ff` |

## Replay from the repository root

Use the cached locked dependencies on Linux x86-64 with Node 26.15.0,
uv 0.11.29, Python 3.12, Playwright 1.66.0 and Podman 6.2.0. The browser
runner uses the local image `localhost/apcy-rc1-e2e:1` with networking
disabled. Keep generated files outside the checkout.

```bash
set -euo pipefail
q=$(mktemp -d)
(
  cd app
  pnpm install --offline --frozen-lockfile
  node scripts/gen.mjs
  revision=$(git rev-parse HEAD)
  TMPDIR="$q" node scripts/build-qualification.mjs --sat-pilot | tee "$q/build.log"
  dist=$(sed -n 's/^QUALIFICATION ONLY: //p' "$q/build.log")
  node scripts/qualify-sat-pilot.mjs "$dist" "$q/final" "$revision"
  if APCY_SAT_NEGATIVE_SEED=lower-lower node scripts/qualify-sat-pilot.mjs "$dist" "$q/seeded" "$revision"
  then
    exit 1
  fi
  grep '3 failed' "$q/seeded/routes.log"
)
```

Review `final/build.json`, `final/routes.json`, `final/{routes,negative}.log`, the two exit
files and the two stage directories with `results.json`, response evidence
and failure traces. Repeat in a new directory after any change.

For the Linux run, follow the [development AppImage procedure](me0-8-qualification.md#offline-development-appimage)
with the chosen revision, the above `dist` as `$native/web/dist-dev`,
and the recorded input manifest. Use an unmodified source archive, omit
the local changes marker and refresh the web file inventory. This run used
the reviewed Alpine 3.25.1 root filesystem with Rust 1.100.1, two build jobs,
and the host triple returned by `rustc -vV` for both Cargo metadata and the
notices command. Compare the installed APK inventory against the tracked
lock before running the build, licence checks and seal. Retain the WebKit
driver kit in `$native/out/kit`. Use the Ubuntu 22.04 host image from the
input snapshot. The [desktop wrapper](../app/desktop-smoke/sat-pilot.sh)
runs the extracted AppImage under Xvfb and WebKitWebDriver with no network.

```bash
export APCY_DESKTOP_CACHE="$native" APCY_DESKTOP_INPUTS="$inputs"
for route in lower-lower lower-upper upper-lower upper-upper
do
  ROUTE="$route" TIMED=1 app/desktop-smoke/sat-pilot.sh "$q/final"
done
```

The wrapper prints each fresh evidence directory. Check its `app.log`
and `native.json` for the checkpoint, attempt, presented and reviewed IDs,
and visible totals. Set `TIMED=0` for a short diagnostic without timer
coverage. An isolated Podman store can be selected with `PODMAN` set to
the path of its wrapper.
