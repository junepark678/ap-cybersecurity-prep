# Linux desktop packaging and verification

The Linux desktop app ships as an x86-64 AppImage. The current build uses
Ubuntu 22.04, WebKitGTK 4.1 and pinned Node, pnpm and Rust toolchains.
The [Desktop workflow](../../../.github/workflows/desktop.yml) contains the
build dependencies and exact Jammy package pins. Run the commands locally
on an equivalent environment to verify the AppImage independently of
hosted Actions. Local content and guard statuses are published separately
by the repository's [local verification tool](../../../tools/verify_local.py).

## Verify a local AppImage

From the repository root, set up the locked compiler and render the
inventories for any release-listed forms. The render script skips rendering
when the list is empty.

```sh
uv sync --locked
pnpm --dir app install --frozen-lockfile
bash .github/render-release.sh
cd app
export GITHUB_SHA="$(git rev-parse HEAD)"
export RUNNER_TEMP="$(mktemp -d)"
export APCY_RUST_NOTICES="$RUNNER_TEMP/rust-notices.txt"
export APPIMAGE_EXTRACT_AND_RUN=1
node scripts/desktop-ci/bundles.mjs notices
pnpm desktop:build
node scripts/desktop-ci/bundles.mjs tools
xvfb-run -a -s '-screen 0 1920x1080x24' dbus-run-session -- \
  node scripts/desktop-ci/bundles.mjs verify
```

On a disposable Jammy builder, follow the workflow's packaging step if the
GDK loader directory contains the static `io-wmf.a` archive. The step
keeps the runtime loader and temporarily moves the archive out of the
bundler's input. [Reproducing the Jammy AppImage](linux-packaging.md)

Verification checks the compiled catalogue, separate runtime extraction
and scanned payload, packaged notices, and embedded assets. WebDriver
confirms the release window paints and shows the expected catalogue.
The [Linux development smoke](../../desktop-smoke/README.md) separately
exercises the shell's guards, export, import, persistence and windowing.

## Evidence and release intake

A verified `$RUNNER_TEMP/desktop/` directory includes the AppImage,
notice text, inventory, scanner report, launch evidence, provenance and
`SHA256SUMS`. For local final release intake, copy that directory as
`$DESKTOP/desktop-$GITHUB_SHA-Linux-x86_64/`. The hosted job uses the same
name for its optional upload. [Final release checks](../../../docs/release-check.md#final-mode)

The AppImage's [system components and launcher](../native-inventory-linux/README.md)
still need distribution approval. If verification fails, inspect
`$RUNNER_TEMP/desktop/evidence/` for provenance differences, capture files
and the independent scan diagnostic. Only a successful inventory and
verification produce the complete reports and checksums.
