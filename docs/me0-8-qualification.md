# ME0.8 compatibility qualification

Base revision `eec00abed88eeec0c2087af4be238b1d13c30679`. Tested build revision `5918f66405ab53ef773d3dc42c58d3c473f3389f`. Final smoke and isolation checks use the harness at `603b9f0ddbeb5db9a6bf93191c24c148b8c893e9`.

The browser comparisons used one development build at `/home/june/.cache/apcy-fix-tmp/apcy-qualification-only-1rcQgo/dist`. Its `app.js` SHA-256 is `80ae136526c07f7fbf847ca4f7431a4a38dd35eacf5f5c480f8dca952ef6d269`. Its `file://` copy under the browser output directory was byte-checked by Playwright global setup. The builder uses the same canonical source resolver and compiler as the release build and requires all five hashes before creating the web bundle. The original development fixtures are included for the existing parity assertions. The manifest identifies the build as qualification-only, records every input hash, and is itself rejected by the existing release-content scanner.

Council clearance is a release-only gate. The [release compiler](../tools/apcy/release.py) checks it against the fresh package and review inventory. The release build and the combined desktop web stage both returned exit 1 on exam-1 clearance. The local qualification build does not confer clearance or produce a release artifact.

## Input identities

| Legacy ID | Pinned package SHA-256 |
| --- | --- |
| exam-1 | `7d3b6ad14cf35c499437f7ed257237d6853c5c71550a30a268ee2eddbe16194c` |
| exam-2 | `7a8652e3a47de270aa307ef5c37484657221608a725375422848aed698353732` |
| exam-3 | `2652418e05098a1ae0589e3b49bfdb02387a3fcca9cc84f33f91fa778980acff` |
| exam-4 | `1f57bd8fce6127d9e5de47a42ba27c1c85c1068b5984568c308a523efcbcec80` |
| exam-5 | `e683eb07d2098a3f76c09fdbafbe8b0c5de8297910b533cc6a9efb7754045e0f` |

The legacy browser fixture IDs are `fx-mini` and `fx-full`. The plan IDs are `cyber/1/fx-paper4`, `cyber/1/fx-branch`, `cyber/1/fx-math`, `calculus-bc/may-2027/fx-bc-timed`, `calculus-bc/may-2027/fx-bc-score`, and `sat/1/fx-sat-routing`. The AppImage smoke uses the ordinary development catalogue and exercises `cyber/1/fx-branch`. Print checks use all five canonical form directories and the six plan source directories.

## Results

The evidence paths below are relative to `$TMPDIR/me0-8`. Generated evidence is external to the checkout.

| Case | Result and evidence |
| --- | --- |
| Legacy packages and hash reports | **Pass.** All five complete `apcy hash` reports matched the base byte for byte. `hash.log`, `exam-*.hash`, `exam-*.base.hash`. |
| Legacy timing and transitions | **Pass.** The sweep passed 30 cases and reconciled 1,610 evidence rows with zero problems in `sweep-final/sweep/report.json`. The five-form sweep covers both viewports and the standard timer through both sections on each engine. Forms 1, 3 and 5 skip the break. Forms 2 and 4 advance after the break expires. |
| Legacy scoring summaries, 70/30 composite and 14 criteria | **Pass.** The sweep passed 30 cases and reconciled 1,610 evidence rows with zero problems in `sweep-final/sweep/report.json`. Independent expected MCQ counts come from the pinned packages. Expected MCQ counts for forms 1–5 were 18, 18, 16, 14 and 12 out of 60. Each sitting judges 9 of 14 criteria earned, checks the displayed summary against the 70/30 formula, and reopens the saved results. |
| Legacy exports and recovery | **Pass.** The sweep passed 30 cases and reconciled 1,610 evidence rows with zero problems in `sweep-final/sweep/report.json`. The downloaded v1 file's identity, hash and snapshot match the saved sitting. The legacy fixture cases also cover large-file import, restored results and control behavior. |
| Synthetic plans | **Pass.** 183 checks across Chromium HTTP, Chromium file and WebKit HTTP. `browser-confirmed/results.json`. Of these, 165 cases load the installed application script. The other 18 use separately bundled component harnesses that replace `app.js`: the calculator policy cases in `plan-transitions.spec.ts` and read-only includes in `plan-frame.spec.ts`. Those 18 are component evidence. |
| Cross-format isolation | **Pass.** The round trip passed on Chromium HTTP, Chromium file and WebKit HTTP. Question 1 in `exam-1`, `exam-2`, `fx-paper4`, `fx-branch` and the Calculus BC form `fx-bc-timed` starts independently in one browser context. After switching programs, the browser recovers each answer or paper completion and review mark after reload. See the review follow-up below. No answer or route-key script is requested during these sittings. |
| Offline browser file smoke | **Pass.** All eight existing offline checks passed on each browser project (24 total). All six v2 first-prompt cases and the mixed-catalogue isolation case also passed from `file://`. See `offline-subset/results.json` and `browser-confirmed/results.json`. Chromium opens the first prompt of each installed plan from the byte-checked file copy, with no answer or route-key requests. Browser runs use `--network none` and the browser guard reports non-file requests in file mode and requests outside the app origin in HTTP mode. File mode allows any `file:` URL. |
| Offline print smoke | **Pass.** All 11 A4 renders and their `--check` runs passed. The plan PDF suite passed 103 checks. `print-container.log`, `print-proofs.log`. |
| Offline Linux x86-64 development AppImage smoke | **Pass.** Full Fedora host smoke passed 47 checks with zero failures, gaps or skips. The `app.plan-sitting` check opens question 1, selects a choice, verifies the saved v2 record and checks that no key scripts registered. See `native-final.log` and the report under `native-dev/smoke/run.hLmNRU9j/report.json`. AppImage SHA-256 `021e3742aba90a7fa0f40811b7123087b9eed10f1c427575c68a36d4fd02bff0`. |
| Compiler fixture drift | **Pass.** The focused pytest run passed all 95 checks. The drift test invokes `compile-plan` for six source plans and compares the exact relative file set and bytes of all 62 committed generated files. `pytest-qualification.log`. |
| Failed evidence stays failed | **Pass.** A copied manifest with exam-1's pin replaced by 64 zeroes fails the Playwright sweep in global setup with exit 1. `negative.log`, `negative.exit`. The existing network guard also rejected a seeded request during file-mode teardown with exit 1 (`network-negative.log`, `network-negative.exit`). The sweep reporter exited 1 when run over the initial failed sitting cases. `report-red.log`, `report-red.exit`. |
| Council clearance | **Skip for qualification.** Release-only. The clearance failure described above still blocks the release build. |

## Reproduce the checks

The host was Gentoo Linux x86-64 with Node 26.15.0, uv 0.11.29, CPython 3.12.13 and Podman 6.2.0. The browser image was `localhost/apcy-rc1-e2e:1`, ID `cc16c5a2b3175d87a7ee4c6eadd679788028bdafcdc495cc2b9aa9f0f07e2d93`. Chromium was 160.0.8195.19 and WebKit was 27.2. Engine versions are also in the Playwright JSON annotations.

From a checkout with the installed development dependencies:

```bash
export TMPDIR=/home/june/.cache/apcy-fix-tmp
export PATH=/home/june/.local/bin:$PATH
q="$TMPDIR/me0-8"
mkdir -p "$q"

ln -s /home/june/ap_cy/app/node_modules app/node_modules
(
  cd app
  node scripts/gen.mjs
  npx --no-install tsc --noEmit
  npx --no-install eslint src scripts eslint-rules e2e
  APCY_BUILD_OUT="$q/dev-build" node scripts/build.mjs
  npx --no-install vitest run --maxWorkers=6
  node --test desktop-smoke/
)

uv run ruff check .
uv run apcy guard
uv run --offline --with pytest-xdist pytest -q -n 6
uv run pytest -q tests/test_legacy_compatibility.py tests/test_versioned_plans.py
git diff --check
base=eec00abed88eeec0c2087af4be238b1d13c30679
mkdir -p "$q/base"
git archive "$base" | tar -x -C "$q/base"
for exam in exam-{1..5}; do
  uv run apcy hash "exams/$exam" > "$q/$exam.hash"
  uv run apcy hash "$q/base/exams/$exam" > "$q/$exam.base.hash"
  cmp "$q/$exam.hash" "$q/$exam.base.hash" || exit 1
done
```

The checkout's locked Python environment did not include xdist, so the parallel run uses the cached package through uv's `--with` option. The run passed 6,185 checks with 49 skips. TypeScript, ESLint, the development web build, Ruff, the clean-room guard, the diff check and all 210 desktop harness unit tests passed. Vitest reported 3,299 passed, two skipped and two TODOs. The two failures were the known exam-1 clearance tests in `scripts/fonts.test.ts` and `scripts/read-package.test.ts`. See `vitest-final.log`.

Both browser runs use the same `dist` path and the sweep also uses its compiled legacy references. Run them from the repository root.

```bash
set -o pipefail
(cd app && node scripts/build-qualification.mjs) | tee "$q/build-final.log"
dist=$(sed -n 's/^QUALIFICATION ONLY: //p' "$q/build-final.log")

browser() {
  local out=$1
  shift
  local relative_dist=${dist#"$TMPDIR"/}
  podman run --rm --network none -v "$PWD:/src:ro" \
    -v /home/june/ap_cy/app/node_modules:/home/june/ap_cy/app/node_modules:ro \
    -v "$TMPDIR:/proof" -w /src/app -e TMPDIR=/proof \
    -e APCY_E2E_DIST="/proof/$relative_dist" \
    -e APCY_SWEEP_QUALIFICATION="/proof/${relative_dist%/dist}/compiled" \
    -e APCY_E2E_SEED_FAILURE -e APCY_E2E_OUT="/proof/me0-8/$out" \
    localhost/apcy-rc1-e2e:1 npx --no-install playwright test "$@"
}
```

```bash
browser browser-confirmed qualification-isolation.spec.ts plan-transitions.spec.ts \
  plan-shell.spec.ts plan-frame.spec.ts plan-pretest-results.spec.ts \
  sat-routing.spec.ts bc-scoring.spec.ts --workers=6
browser offline-subset offline-subset.spec.ts --workers=6
browser sweep-final -c playwright.sweep.config.ts --workers=6
APCY_E2E_OUT="$q/sweep-final" \
  APCY_SWEEP_CANDIDATES="$(cat tests/fixtures/legacy-package-hashes.json)" \
  node app/e2e/sweep/report.ts

# The same report command returned 1 with APCY_E2E_OUT="$q/sweep" for the initial red run.
# Expect both of these commands to fail. Use a disposable copy for the seeded fault.
node app/scripts/check-release-content.mjs "$dist"
good=$dist
dist="$TMPDIR/qualification-negative-mixed/dist"
mkdir -p "${dist%/dist}"
cp -a "$good" "$dist"
jq '.legacy["exam-1"] = ("0" * 64)' "$good/QUALIFICATION-ONLY.json" > "$dist/QUALIFICATION-ONLY.json"
browser negative -c playwright.sweep.config.ts --project=chromium-http \
  --grep 'form 1 timed sitting' --workers=1
test "$?" -eq 1
dist=$good
APCY_E2E_SEED_FAILURE=chromium-file browser network-negative offline-subset.spec.ts \
  --project=chromium-file --grep 'a storage round-trip' --workers=1
test "$?" -eq 1
```

### Offline print

The print container was `localhost/apcy-pdf:latest`, ID `eedff7d4ff3fdb9eea08d5e34d59a93c901f8b19a83e25f64a904711552b53fb`. The host LuaLaTeX could not load Latin Modern, and the print image lacked a cached wheel for the current locked uv environment. The successful render used the image's offline print tools and mounted the already installed Python dependencies from the checkout. The print smoke renders from canonical records, compares each result with the renderer's saved inventory and source inputs, and runs the existing math, layout and negative proof tests.

```bash
mkdir -p "$q/print-container" "$q/print-proofs/fx-math"
podman run --rm --network none -v "$PWD:/src:ro" -v "$q/print-container:/out" \
  -e PYTHONPATH=/src/tools:/src/.venv/lib/python3.12/site-packages \
  -e PYTHONDONTWRITEBYTECODE=1 localhost/apcy-pdf:latest bash -ec '
  for exam in exams/exam-{1..5} exams/fixtures/fx-{paper4,branch,math,bc-timed,bc-score,sat-routing}; do
    python -m apcy.cli render "$exam" -o "/out/${exam##*/}"
    python -m apcy.cli render "$exam" -o "/out/${exam##*/}" --check
  done
'
cp -a "$q/print-container/fx-math" "$q/print-proofs/fx-math/pdf"
podman run --rm --network none -v "$PWD:/src:ro" -v "$q/print-proofs:/out" \
  -e PYTHONPATH=/src/tools:/src/.venv/lib/python3.12/site-packages \
  -e PYTHONDONTWRITEBYTECODE=1 -e APCY_PDF_PROOFS=/out localhost/apcy-pdf:latest \
  python -m pytest -p no:cacheprovider -q tests/test_plan_pdf.py
```

### Offline development AppImage

The release gate checks used `(cd app && APCY_BUILD_OUT="$q/release" node scripts/build.mjs --release)` and `CONTENTS=dev tools/desktop-linux.sh web` with the snapshot variables below and `APCY_DESKTOP_CACHE="$q/desktop"`. The desktop failure is recorded in `desktop.log`.

The combined desktop web command requires the release clearance even when `CONTENTS=dev`. It was run with the kept snapshot and failed at the release gate. For the separate development smoke, the existing Alpine build, licence, seal and Fedora host smoke steps were used with the ordinary development web output (`$q/dev-build`). The qualification-only web bundle was used exclusively for browser comparisons. The kept input manifest SHA-256 was `05b078598ff9e56e63954a731e3ac68d45aed50d63b4425683a66593b6d32444`. The AppImage is extracted by the existing Fedora smoke runner under Xvfb with Podman networking disabled.

The commands use the existing kept input and build caches. The prior build cache supplies an offline Cargo cache, incrementals and icons, whose source SVG is checked before reuse. Cargo recomputes the notices from the current lock and rebuilds the application.

```bash
set -euo pipefail
export TMPDIR=/home/june/.cache/apcy-fix-tmp
q="$TMPDIR/me0-8"
inputs="$HOME/.cache/apcy-132-alpine-impl-inputs"
prior="$HOME/.cache/apcy-132-alpine-impl-build"
native="$q/native-dev"
mkdir -p "$native"/{src,web,out,target,cargo-home}
git archive 5918f66405ab53ef773d3dc42c58d3c473f3389f app schemas NOTICE.md exams/released.yaml exams/fixtures | tar -x -C "$native/src"
git rev-parse 5918f66405ab53ef773d3dc42c58d3c473f3389f > "$native/src/REVISION"
touch "$native/src/CHANGED"
cmp "$native/src/app/src/assets/own/app-icon.svg" "$prior/src/app/src/assets/own/app-icon.svg"
cp -a --reflink=auto "$prior/target/dev" "$native/target/"
cp -a --reflink=auto "$prior/cargo-home/." "$native/cargo-home/"
cp -a "$prior/web/icons" "$native/web/"
cp -a "$q/dev-build" "$native/web/dist-dev"
(cd "$native/web" && find dist-dev icons -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > SHA256SUMS)
build_image=localhost/apcy-desktop-build:c0e2cc22f1a08e874e41
web_image=$(cat "$inputs/images/web.id")
apk_lock=$(sha256sum app/scripts/desktop-alpine/apk.lock | cut -d ' ' -f1)
input_hash=$(sha256sum "$inputs/SHA256SUMS" | cut -d ' ' -f1)
native_run() {
  podman run --rm --pull=never --network none -v "$native/src:/src" -v "$native/web:/in:ro" \
    -v "$native/cargo-home:/cargo" -v "$native/target:/target" -v "$native/out:/out" \
    -v "$native/src/app/scripts/desktop-alpine:/spike:ro" -v "$inputs/tools:/tools:ro" \
    -e CARGO_HOME=/cargo -e CARGO_BUILD_JOBS=8 -e CONTENT=dev \
    -e APK_LOCK_SHA="$apk_lock" -e APCY_DESKTOP_INPUTS_SHA256="$input_hash" "$build_image" "$@"
}
native_run sh -ec 'cd /src/app/src-tauri; cargo metadata --locked --offline --format-version 1 --filter-platform "$(rustc -vV | sed -n "s/^host: //p")" > /out/cargo-metadata.json'
podman run --rm --pull=never --network none -v "$native/src:/src:ro" -v "$native/cargo-home:/cargo:ro" \
  -v "$native/out:/out" "$web_image" node /src/app/scripts/desktop-alpine/rust-notices.mjs x86_64-unknown-linux-musl
native_run sh /spike/build.sh
podman run --rm --pull=never --network none -v "$PWD/app/scripts:/scripts:ro" \
  -v "$native/out/work-dev:/work:ro" -v "$native/web/dist-dev/THIRD-PARTY-LICENSES.txt:/web-notices:ro" \
  -v "$native/out/rust-notices.txt:/rust-notices:ro" -v "$native/src/NOTICE.md:/project-notice:ro" \
  "$web_image" node /scripts/desktop-alpine/licence-policy.mjs /work/report /work/AppDir/usr/share/doc/practice-exam /web-notices /rust-notices /project-notice /scripts/desktop-alpine/apk.lock
native_run sh /spike/seal.sh
APCY_DESKTOP_INPUTS="$inputs" APCY_DESKTOP_INPUTS_SHA256="$input_hash" APCY_DESKTOP_CACHE="$native" tools/desktop-linux.sh smoke
```


## Review follow-up

The fixes were retested after merging main at `6a62ceba8c340faac2b329193cf5bcb0e1e26d76`. The development bundle rebuilt at `f037bcfca61ebc0a2245a1aed58016859ebd14b5` matched the original qualification bundle byte for byte apart from its revision manifest (`diff -qr -x QUALIFICATION-ONLY.json`). The original sweep, print and native records above retain their original tested revisions.

The commands below use the same network-disabled browser invocation documented above, with `q="$TMPDIR/me0-8-review"` and `APCY_E2E_OUT` under that directory. The clean qualification and offline-subset specs passed 45 cases across Chromium HTTP, Chromium file and WebKit HTTP. See `merged-clean-run/results.json`. TypeScript, ESLint including e2e, Ruff, the clean-room guard and the diff check passed. Focused pytest passed 98 checks (`pytest-merged.log`).

Each negative run used its own disposable copy of the rebuilt bundle. Only the copy's `app.js` was modified. Each run exited 1 with one expected failure per project.

| Mutation | Test selection | Failure |
| --- | --- | --- |
| On Choose for `fx-bc-timed`, append a same-app script requesting `exams/exam-1.answers.js`. | `qualification-isolation.spec.ts --grep 'first prompt offline: fx-bc-timed'` | The first-prompt request list contains the legacy answers script, which returned 200 in all three traces. `merged-key.log`, `merged-key.exit`. |
| On Choose for `fx-bc-timed`, delete all `apcy:v1:attempt:` and `apcy:v2:attempt:` local-storage records before the form handler runs. | `qualification-isolation.spec.ts --grep 'same-numbered'` | On returning from Calculus BC, the saved Paper Four attempt is missing from its card. `merged-delete.log`, `merged-delete.exit`. |
| When both fixture cards first render, move `fx-full` before `fx-mini` in the DOM. | `offline-subset.spec.ts --grep '2 the catalogue'` | The rendered ID sequence differs from the expected order, while the catalogue file is unchanged. `merged-reorder.log`, `merged-reorder.exit`. |
