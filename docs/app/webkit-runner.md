# Diagnosing the private Linux WebKit runner

Playwright WebKit is browser evidence, not evidence for the shipped Tauri
AppImage. This note records a local runner repair for #487; it does not qualify
the AppImage or change the app's fonts. Do not suppress a bundled-font test when
the runner cannot decode WOFF2: an app font or URL can also be defective.

## What was reproduced

On 2026-12-21, at `0ba0468237f47b7a52e4d7f81a2b564849769edc`, Playwright
1.66.0 WebKit 27.2 used the private `webkit-2405` WPE bundle built on Ubuntu
24.04.5, on an x86-64 Gentoo host. Its private library directory already
contained the Ubuntu libraries needed by that runner. The launcher replaced
`LD_LIBRARY_PATH` with the bundle's `lib` and `sys/lib`, where there was no
FreeType, so it loaded the host FreeType. The host library had no dynamic
dependency on Brotli; the Ubuntu FreeType used below has one.

The unchanged tests reproduced all eight reported failures:

| Case | First failing assertion on the baseline runner |
| --- | --- |
| Frame geometry, 1909×951 and 1920×1080 (two tests) | The three Roboto `document.fonts.check` calls did not all return true. |
| Frame, Next on the last question | Position pill width 158.53125 px, outside 154 ± 2 px (`UI-FOOT-03`). |
| Section I and II timers (two tests) | Timer pill width 52.703125 px, outside 50 ± 2 px (`UI-HEAD-06`). |
| Saved mark beside the log gutter | The keyboard scroll did not reach a nonzero, settled offset within the polling timeout. |
| Results formula, 1280 px | The second line's top was 749.34375 px; the assertion required at least 750.34375 px. The 320 px case passed. |
| Workspace row numbers | The Source 1 log at 1920×1080 had horizontal travel 0, but the test required positive travel. |

The targeted baseline run was:

```bash
APCY_E2E_OUT="$PROOF/baseline" PLAYWRIGHT_BROWSERS_PATH="$BASE" \
  npm_config_offline=true npx --offline -y pnpm@12.29.0 exec playwright test \
  e2e/frame.spec.ts e2e/timer.spec.ts e2e/workspace.spec.ts e2e/mark-focus.spec.ts e2e/plan-shell.spec.ts \
  --project=webkit-http --workers=2 \
  --grep 'shell geometry at|flow geometry at|Next on the last question|hidden: the icon|the same timer runs in Section II|row numbers stay visible|Right then Tab clears the log gutter|R14: the worked answer'
```

Here `BASE` is the original browser cache and `PROOF` is an output directory
outside the checkout, as set below. The run had eight failures and one pass.

The app-independent WOFF2 control in
[`webkit-woff2-probe.mjs`](../../app/e2e/support/webkit-woff2-probe.mjs) also
failed on that runner. It constructs a `FontFace` from the bytes of a small,
original synthetic font, without opening the app or making a network request.
With a private copy of the same runner and Ubuntu's Brotli-enabled FreeType,
the control loaded and its synthetic A measured 41.99995 px (42 px expected).
The eight original assertions then passed unchanged, as did the original
offline-subset test that loads all 32 bundled WOFF2 faces and checks
`document.fonts`. The same built app and font bytes were used in both runs.
These observations classify the reproduced failures as artifacts of this
particular runner's font decoding, not a reason to skip any app assertion.
Comparing the original and repaired `webkit-2405` directories showed only the
two added `libfreetype.so.6` files in the private GTK and WPE `sys/lib`
directories.

The control is a 344-byte WOFF2 (SHA-256
`88965b1eab9ee23e742a10b81548999dd067acc387935fe3f9d9a409ad0e62af`).
It was made for this probe with fontTools 4.69.1 and Brotli 1.2.1 from two
glyphs created from scratch: an empty `.notdef` and a triangle for `A`, with
an advance of 700 units at 1000 units per em. Its bytes are embedded in the
probe, not in the app or its offline bundle. The creation source and raw font
from this run are in the evidence directory noted below.

The original host FreeType SHA-256 was
`268ea37dcedb0baa5ad3abcbfb49dcff6d40ccc0b99486d438e1f5b2401695af`;
the Ubuntu `libfreetype.so.6` used for the private copy was
`c14c53c5baff12afafb610c6312fb879e9bb77e80dd42e27504d52d6d8bcd059`.
These hashes identify the observed libraries; they are not version-independent
requirements. Other font failures still require their own investigation.

## Recreate this runner on the same host

The following uses the existing private browser cache and Ubuntu 24.04 library
tree. It does not edit either one. Only the WebKit bundle is copied; the other
browser entries are symlinks to the existing cache. Adjust the two source paths
for a different host, and use a compatible Ubuntu build of FreeType with Brotli
support. The exact `webkit-2405` paths apply to Playwright 1.66.0.

```bash
PROOF="$HOME/.cache/apcy-webkit-487"
BASE="$HOME/.cache/apcy-fix-tmp/pw-browsers"
UBUNTU_LIB="$HOME/.cache/codex-ubuntu-noble-e2e/rootfs/usr/lib/x86_64-linux-gnu"
mkdir -p "$PROOF/tmp"
export TMPDIR="$PROOF/tmp"
BROWSERS="$(mktemp -d "$PROOF/pw-browsers.XXXXXX")"
for entry in "$BASE"/*; do
  [ -e "$entry" ] || continue
  if [ "$(basename "$entry")" = webkit-2405 ]; then
    cp -a --reflink=auto "$entry/" "$BROWSERS/webkit-2405"
  else
    ln -s "$entry" "$BROWSERS/$(basename "$entry")"
  fi
done
for backend in minibrowser-wpe minibrowser-gtk; do
  BACKEND="$BROWSERS/webkit-2405/$backend"
  SYS="$BACKEND/sys"
  [ ! -L "$BACKEND" ] && [ -d "$SYS/lib" ] && [ ! -L "$SYS" ] && [ ! -L "$SYS/lib" ] || {
    echo "Refusing to write through a symlinked or missing sys/lib" >&2
    exit 1
  }
  rm -f "$SYS/lib/libfreetype.so.6"
  cp -L "$UBUNTU_LIB/libfreetype.so.6" \
    "$SYS/lib/libfreetype.so.6"
done
export PLAYWRIGHT_BROWSERS_PATH="$BROWSERS"
```

Check `readelf -d "$UBUNTU_LIB/libfreetype.so.6"` for `libbrotlidec.so.1`,
and verify the copied runner resolves that FreeType and has no missing
dependencies. The headless Playwright run uses WPE:

```bash
LD_LIBRARY_PATH="$BROWSERS/webkit-2405/minibrowser-wpe/lib:$BROWSERS/webkit-2405/minibrowser-wpe/sys/lib" \
  ldd "$BROWSERS/webkit-2405/minibrowser-wpe/bin/MiniBrowser"
```

From `app/`, install the locked dependencies and build, then run the independent
control and the app's font test. The offline commands below use an already warm
package cache, as in this investigation. A missing package must be installed
before running offline.

```bash
npm_config_offline=true npx --offline -y pnpm@12.29.0 install --offline --frozen-lockfile
npm_config_offline=true npx --offline -y pnpm@12.29.0 build
node e2e/support/webkit-woff2-probe.mjs
APCY_E2E_OUT="$PROOF/fonts" npm_config_offline=true npx --offline -y pnpm@12.29.0 exec playwright test \
  e2e/offline-subset.spec.ts --project=webkit-http --grep '8 fonts load by relative URL'
```

The control must report `status: "loaded"`, `check: true`, and a width near
42; the app's font test must also pass. A control failure is a runner diagnostic,
not a skip or proof that a particular app font is good. Conversely, a passing
control does not excuse a failing app font test. Run the full suite afterwards;
the hybrid runner is only a local browser check and is not a substitute for
native AppImage verification.

```bash
APCY_E2E_OUT="$PROOF/full" npm_config_offline=true npx --offline -y pnpm@12.29.0 exec playwright test --workers=4
APCY_E2E_OUT="$PROOF/repeat" npm_config_offline=true npx --offline -y pnpm@12.29.0 exec playwright test \
  'e2e/(frame|timer|workspace|mark-focus|plan-shell|offline-subset)\.spec\.ts$' \
  --workers=4 --repeat-each=2
```

## Recorded local checks

At the base named above, with Node 26.15.0 and the private repair:

- The nine targeted baseline cases produced eight failures and one pass; the
  repaired run of those nine plus the bundled-font test produced 10 passes.
- The complete Playwright run produced 1,990 passes and 24 pre-existing skips:
  Chromium HTTP 991 passes and 12 skips, Chromium file 8 passes, and WebKit
  HTTP 991 passes and 12 skips. The skips are 14 qualification-only cases,
  eight browser cases requiring the native navigation guard, and two deliberately
  seeded-failure cases. No #487 skip was added.
- Repeating `frame`, `timer`, `workspace`, `mark-focus`, `plan-shell`, and
  `offline-subset` twice produced 512 passes: 248 Chromium HTTP, 16 Chromium
  file, and 248 WebKit HTTP.
- Full Vitest produced 3,874 passes, two failures, two expected failures, two
  skips and one todo. Both failures were release checks
  (`scripts/fonts.test.ts` and `scripts/read-package.test.ts`): the release
  tool refused exam 1 because council clearance was required. The latter also
  failed when rerun alone with `UV_OFFLINE=1`. This runner repair does not alter
  that release gate.

The local evidence directory is `/home/june/.cache/apcy-487-proof/`: it holds
`baseline.log`, `repaired-target.log`, `full.log`, `repeat.log`, the corresponding
Playwright `results.json` files, `control-checked-in.log`, `runner-diff.log`, `vitest.log`,
`vitest-read-package-offline.log`, `make-control.py`, and `independent.woff2`.
These are local artifacts, not checked-in files or native AppImage evidence.

## Reproducing the release tests on a fresh checkout

If Vitest reports that exam 1 needs council clearance, check the print
inputs before investigating browser fonts. From the repository root, run
`node app/scripts/released.ts --renders`. For each listed exam the release
check needs `build/<exam>/pdf/pages.json` and `build/<exam>/pdf/key.csv`.
Run [the release render script](../../.github/render-release.sh) in the
[print environment](../pdf.md) to reproduce those inputs. A mismatch with
the reviewed inventory still blocks the release.

At `282046a0`, fresh inventories and keys for all five legacy exams matched
the reviewed files byte for byte. With those inputs the two files above
passed all 17 tests. The full Vitest run passed 3,890 tests, with two
expected failures, two skips and one todo. No clearance record changed.
