#!/bin/sh
# Runs inside the Android build image (#541), started by `tools/android.sh dev`.
# Mounts: /work (kept source copy), /cache (cargo, Gradle, pnpm), /out (APK).
# Unlike build.sh it starts from what the last run left: cargo's target directory
# and Gradle's output stay under /work. One processor type, the debug profile, no
# network. The webview's debugging port is open, in this build only.
set -eu
export CARGO_HOME=/cache/cargo GRADLE_USER_HOME=/cache/gradle XDG_CACHE_HOME=/cache/xdg
export GRADLE_OPTS=-Dorg.gradle.daemon=false pnpm_config_update_notifier=false
export CARGO_NET_OFFLINE=true APCY_GRADLE_FLAGS=--offline
cd /work/app

pnpm install --frozen-lockfile --store-dir /cache/pnpm --offline
# Written only when the artwork changes: a newer icon would rebuild the crate.
[ src-tauri/icons/32x32.png -nt src/assets/own/app-icon.svg ] ||
  pnpm exec tauri icon src/assets/own/app-icon.svg --output src-tauri/icons --png 32
# Tauri's library asks for the local network in debug builds, for a dev server
# that this app has no use for. This build asks for no permission that the release does not ask for.
mkdir -p src-tauri/gen/android/app/src/debug
cat > src-tauri/gen/android/app/src/debug/AndroidManifest.xml <<'XML'
<manifest xmlns:android="http://schemas.android.com/apk/res/android" xmlns:tools="http://schemas.android.com/tools">
    <uses-permission android:name="android.permission.ACCESS_LOCAL_NETWORK" tools:node="remove" />
</manifest>
XML
pnpm exec tauri android build --apk --split-per-abi --target x86_64 --debug \
  --config '{"app":{"windows":[{"label":"main","create":false,"title":"Trainer","devtools":true}]}}' -- --locked
apk=src-tauri/gen/android/app/build/outputs/apk/x86_64/debug/app-x86_64-debug.apk
asked=$("$ANDROID_HOME/build-tools/36.0.0/aapt2" dump permissions "$apk")
# The two of the daily reminder (#711), which check-android-config.mjs names too.
case $(printf '%s\n' "$asked" | grep -vE "name='android\.permission\.(POST_NOTIFICATIONS|RECEIVE_BOOT_COMPLETED)'") in
  *"name='android."*) printf '%s\n' "$asked" "the APK asks for a permission" >&2; exit 1 ;;
esac
cp "$apk" /out/
