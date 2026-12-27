#!/usr/bin/env bash
# Android APK pipeline (#541): builds unsigned arm64 and x86_64 APKs in a pinned
# Debian container under rootless Podman, boots one on an emulator, and signs and
# delivers the release.
# Usage: tools/android.sh image|fetch|build|dev|unit|install|smoke|keygen|sign|publish
#   image    download and verify the pinned tools, build the container
#   fetch    one-time dependency fetch: a full build with network access
#   build    the same build with no network; APKs land in $APCY_ANDROID_CACHE/out
#   dev      for work on an emulator: an x86_64 debug APK, with no network, that
#            builds on what the last `dev` run left and is installed on
#            $ANDROID_SERIAL when that is set
#   unit     the JVM tests of the native screens, on the source copy of `dev`
#   install  sign with a local debug key and install on the emulator $ANDROID_SERIAL
#   smoke    install, start, and check the page, Back and the log
#   keygen   make the release key and put it in the desktop keyring (#544)
#   sign     sign the APKs `build` left with that key
#   publish  install the signed APK by adb, or copy it into a folder
# The last three are app/scripts/android/sign.sh, which says what they take;
# docs/android.md says how they are used.
# `fetch` and `build` start from fresh sources and compile both processor types:
# they are the release build, and show that it can be repeated. `dev` proves
# nothing of that kind. Its APK is debuggable and its webview can be inspected,
# so it goes on no phone. After its first run a change to Kotlin alone compiles
# no Rust.
# The source is exported from the files git tracks, as they are in the checkout.
# The page is built on this machine first, which has uv for the question bank and
# app/node_modules. A release carries the finished programs. `dev` carries the
# fixture bank, or the compiled one that $APCY_TRAINER_BANK names.
# Release signing happens on this side: no key enters the container.
# The release build's version code is the time of the checkout's commit in
# minutes, so that each release is above the last. APCY_VERSION_CODE overrides
# it, for `dev` too, whose APK otherwise has Tauri's own.
# After changing a Gradle dependency, refresh the committed checksums and the
# lists of what ships with these commands, run from the repository root (test
# dependencies are included). The build stops at lists older than the checksums:
#   APCY_GRADLE_FLAGS='--write-verification-metadata sha256' tools/android.sh fetch
#   cp "${APCY_ANDROID_CACHE:-${XDG_CACHE_HOME:-$HOME/.cache}/apcy-android}/src/app/src-tauri/gen/android/gradle/verification-metadata.xml" app/src-tauri/gen/android/gradle/
#   node app/scripts/android/apk-dependencies.mjs
set -euo pipefail

ROOT=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
HERE=$ROOT/app/scripts/android
CACHE=${APCY_ANDROID_CACHE:-${XDG_CACHE_HOME:-$HOME/.cache}/apcy-android}
SDK=${ANDROID_HOME:-$HOME/Android/Sdk}
PACKAGE=dev.apcyprep.practice

mkdir -p "$CACHE"/{downloads,deps,out}
CACHE=$(realpath "$CACHE")
TAG=localhost/apcy-android:$(cat "$HERE"/{Containerfile,downloads.sha256,debs.sha256} | sha256sum | cut -c1-20)

step_image() {
  local sum url file
  while read -r sum url; do
    file=$CACHE/downloads/${url##*/}
    if [ ! -f "$file" ]; then
      curl -sSfL --retry 3 -o "$file.part" "$url"
      mv "$file.part" "$file"
    fi
    echo "$sum  $file" | sha256sum --strict -c -
  done < "$HERE/downloads.sha256"
  podman image exists "$TAG" || podman build -v "$CACHE/downloads:/dl:ro" -t "$TAG" -f "$HERE/Containerfile" "$HERE"
}

# build_page FOLDER LICENCES [--release]
build_page() {
  (cd "$ROOT/app" && APCY_BUILD_OUT=$1 APCY_APK_LICENCES=$2 node scripts/build.mjs --trainer-only "${@:3}")
}

# write_licences SOURCE OFFLINE(0|1)
# The licences of the crates and libraries, for the page: SOURCE/licences.json.
# The image does it, which has Cargo and the sources that it fetched.
write_licences() {
  local network=()
  [ "$2" = 0 ] || network=(--network=none -e CARGO_NET_OFFLINE=true)
  podman run --rm --pull=never "${network[@]}" -v "$1:/work" -v "$CACHE/deps:/cache" -e CARGO_HOME=/cache/cargo "$TAG" \
    node /work/app/scripts/android/apk-licences.mjs /work/licences.json
}

# run_build OFFLINE(0|1) PODMAN_ARGS...
run_build() {
  local offline=$1
  shift
  exec 9>"$CACHE/.lock"
  flock 9
  rm -rf "$CACHE/src" "$CACHE/out"
  mkdir -p "$CACHE/src" "$CACHE/out"
  git -C "$ROOT" ls-files -z -- app | tar -C "$ROOT" --null -T - -cf - | tar -C "$CACHE/src" -xf -
  local committed
  committed=$(git -C "$ROOT" log -1 --format=%ct)
  export APCY_VERSION_CODE=${APCY_VERSION_CODE:-$((committed / 60))}
  # For `sign`: the commit of these APKs, and whether a tracked file differed
  # from it. The signing file is no part of the build.
  local head changed
  head=$(git -C "$ROOT" rev-parse HEAD)
  changed=$(git -C "$ROOT" status --porcelain -uno -- . ':!app/src-tauri/android-signing.json')
  write_licences "$CACHE/src" "$offline"
  build_page "$CACHE/src/app/dist-trainer" "$CACHE/src/licences.json" --release
  podman run --rm --pull=never "$@" -v "$CACHE/src:/work" -v "$CACHE/deps:/cache" -v "$CACHE/out:/out" \
    -e OFFLINE="$offline" -e APCY_VERSION_CODE -e APCY_GRADLE_FLAGS="${APCY_GRADLE_FLAGS:-}" "$TAG" sh /work/app/scripts/android/build.sh
  echo "$head ${changed:+uncommitted}" > "$CACHE/out/built-from"
}

step_fetch() { run_build 0; }
step_build() { run_build 1 --network=none; }

adb() { "$SDK/platform-tools/adb" "$@"; }

only_an_emulator() {
  : "${ANDROID_SERIAL:?set ANDROID_SERIAL to the emulator, see adb devices}"
  # A debug-signed install on a phone would have to be uninstalled, progress and
  # all, before a release-signed one. Phones get their APK from `publish`.
  [ "$(adb shell getprop ro.kernel.qemu | tr -d '\r')" = 1 ] || { echo "$ANDROID_SERIAL is not an emulator" >&2; return 1; }
}

# sign_and_install UNSIGNED SIGNED
sign_and_install() {
  local key=$CACHE/debug.keystore
  [ -f "$key" ] || keytool -genkeypair -keystore "$key" -storepass android -keypass android -alias androiddebugkey \
    -dname "CN=Android Debug" -keyalg RSA -keysize 2048 -validity 10000
  "$SDK/build-tools/36.0.0/apksigner" sign --ks "$key" --ks-pass pass:android --out "$2" "$1"
  if [ -n "${ANDROID_SERIAL:-}" ]; then
    only_an_emulator
    adb install -r "$2"
  fi
}

# The kept copy of `dev` follows the checkout: what git no longer tracks goes, the
# rest is copied with its times, so that only changed files are compiled again. In
# place: a replaced file would change its folder's time, and cargo watches some.
sync_dev() {
  local dev=$1
  exec 9>"$CACHE/.lock"
  flock 9
  mkdir -p "$dev"/{src,out}
  git -C "$ROOT" ls-files -z -- app | LC_ALL=C sort -z > "$dev/files.new"
  if [ -f "$dev/files" ]; then
    LC_ALL=C comm -z -23 "$dev/files" "$dev/files.new" | (cd "$dev/src" && xargs -0 -r rm -f --)
  fi
  mv "$dev/files.new" "$dev/files"
  tar -C "$ROOT" --null -T "$dev/files" -cf - | tar -C "$dev/src" --overwrite -xf -
}

step_unit() {
  sync_dev "$CACHE/dev"
  podman run --rm --pull=never --network=none -v "$CACHE/dev/src:/work" -v "$CACHE/deps:/cache" "$TAG" sh /work/app/scripts/android/unit.sh
}

step_dev() {
  local dev=$CACHE/dev
  sync_dev "$dev"
  # The page is part of the Rust library: files that did not change keep their times.
  write_licences "$dev/src" 1
  build_page "$dev/page" "$dev/src/licences.json"
  rsync -rc --delete "$dev/page/" "$dev/src/app/dist-trainer/"
  rm -f "$dev/out"/*.apk
  podman run --rm --pull=never --network=none -v "$dev/src:/work" -v "$CACHE/deps:/cache" -v "$dev/out:/out" \
    -e CARGO_BUILD_JOBS="${CARGO_BUILD_JOBS:-6}" -e APCY_VERSION_CODE "$TAG" sh /work/app/scripts/android/dev.sh
  sign_and_install "$dev/out/app-x86_64-debug.apk" "$dev/out/app-x86_64-dev.apk"
}

step_install() {
  only_an_emulator
  local abi arch
  abi=$(adb shell getprop ro.product.cpu.abi | tr -d '\r')
  case $abi in
    x86_64) arch=x86_64 ;;
    arm64-v8a) arch=arm64 ;;
    *) echo "no APK for $abi" >&2; return 1 ;;
  esac
  sign_and_install "$CACHE/out/app-$arch-release-unsigned.apk" "$CACHE/out/app-$arch-debug-signed.apk"
}

# Waits for text on screen that matches PATTERN, the document's text included.
wait_for() {
  local i
  for i in $(seq 30); do
    if adb exec-out uiautomator dump /dev/tty 2>/dev/null | grep -qE "$1"; then return 0; fi
    sleep 1
  done
  echo "did not appear on screen: $1" >&2
  return 1
}

start_app() {
  adb shell am start -W -n "$PACKAGE/.MainActivity"
  # The first run, or the first tab of a learner who has begun.
  wait_for "What are you studying for|text=\"Practice\""
}

step_smoke() {
  step_install
  adb logcat -c
  adb shell am force-stop "$PACKAGE"
  start_app
  adb exec-out screencap -p > "$CACHE/out/smoke.png"
  # Back leaves the app without ending its process; opening it again must work.
  local pid
  pid=$(adb shell pidof "$PACKAGE")
  adb shell input keyevent KEYCODE_BACK
  sleep 2
  start_app
  [ "$(adb shell pidof "$PACKAGE")" = "$pid" ] || { echo "Back ended the app process" >&2; return 1; }
  adb logcat -d > "$CACHE/out/smoke-logcat.txt"
  if grep -E "FATAL EXCEPTION|Fatal signal|ANR in $PACKAGE|RustPanic|panicked at" "$CACHE/out/smoke-logcat.txt"; then
    echo "crash in logcat: $CACHE/out/smoke-logcat.txt" >&2
    return 1
  fi
  adb shell dumpsys webviewupdate | grep -m1 "Current WebView package" || true
  echo "smoke passed: $CACHE/out/smoke.png"
}

case ${1:-} in
  image | fetch | build | dev | unit | install | smoke) "step_$1" ;;
  keygen | sign | publish) exec "$HERE/sign.sh" "$@" ;;
  *) echo "usage: tools/android.sh image|fetch|build|dev|unit|install|smoke|keygen|sign|publish" >&2; exit 2 ;;
esac
