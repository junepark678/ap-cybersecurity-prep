#!/bin/sh
# Runs inside the Android build image (#541), started by tools/android.sh.
# Mounts: /work (source export), /cache (cargo, Gradle, pnpm), /out (APKs).
set -eu
export CARGO_HOME=/cache/cargo GRADLE_USER_HOME=/cache/gradle XDG_CACHE_HOME=/cache/xdg
export GRADLE_OPTS=-Dorg.gradle.daemon=false pnpm_config_update_notifier=false
pnpm_offline=
if [ "$OFFLINE" = 1 ]; then
  export CARGO_NET_OFFLINE=true APCY_GRADLE_FLAGS="--offline ${APCY_GRADLE_FLAGS:-}"
  pnpm_offline=--offline
fi
cd /work/app
pin=$(sed -n 's/^channel *= *"\(.*\)"/\1/p' src-tauri/rust-toolchain.toml)
[ "$(rustc --version | cut -d' ' -f2)" = "$pin" ] || { echo "the image's rustc is not $pin" >&2; exit 1; }
# Gradle builds Tauri's Android library inside its crate, so start from fresh sources.
rm -rf "$CARGO_HOME/registry/src"

pnpm install --frozen-lockfile --store-dir /cache/pnpm $pnpm_offline
node scripts/check-android-config.mjs
# The crate embeds a window icon at compile time, on Android too.
pnpm exec tauri icon src/assets/own/app-icon.svg --output src-tauri/icons --png 32
pnpm exec tauri android build --apk --split-per-abi --target aarch64 x86_64 -- --locked

for arch in arm64 x86_64; do
  cp "src-tauri/gen/android/app/build/outputs/apk/$arch/release/app-$arch-release-unsigned.apk" /out/
done
node scripts/check-android-config.mjs --apk /out/app-arm64-release-unsigned.apk /out/app-x86_64-release-unsigned.apk
node scripts/android/scan-apk.mjs /out/app-arm64-release-unsigned.apk /out/app-x86_64-release-unsigned.apk
( cd /out && sha256sum app-*.apk )
