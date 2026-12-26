#!/usr/bin/env bash
# Proves that Trainer progress syncs between a phone and a desktop through Syncthing (#540), and runs the release
# acceptance's steps on the same two apps (#559).
# Usage: ANDROID_SERIAL=emulator-5554 tools/trainer-sync-proof.sh BUILDS SYNCTHING_APK [STEP...]
#   BUILDS         a folder with app-x86_64-dev.apk and Practice_Exam-dev-x86_64.AppImage, and, to time the folder
#                  as shipped, one signed trainer-*-x86_64.apk. The steps update and no-network also need
#                  Practice_Exam-release-x86_64.AppImage, and update the previous release in BUILDS/previous:
#                  a signed trainer-*-x86_64.apk, its Practice_Exam-release-x86_64.AppImage and, where its
#                  WebKit is another one, the smoke kit of its build as previous/kit
#   SYNCTHING_APK  Syncthing-Fork 2.2.0.2 for x86_64, from its GitHub release (docs/verification/trainer-sync.md)
#   STEP           offline concurrent kill-apps kill-syncthing reboot folder-deleted reinstall copy clock revoke
#                  conflict saf-time two-weeks update no-network; all of them without one
# APCY_SYNC_WORK is where a run keeps its logs and screenshots. The app and Syncthing-Fork on the emulator are removed.
set -euo pipefail

ROOT=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
APK_SHA=5ee9ade8aff01e666a8629996804c428b647503792e670457929f16a8256fb6c
CACHE=${XDG_CACHE_HOME:-$HOME/.cache}
WORK=${APCY_SYNC_WORK:-$CACHE/apcy-sync-proof}
KIT=${APCY_DESKTOP_CACHE:-$CACHE/apcy-desktop-linux}/out/kit
IMAGE=${APCY_SMOKE_IMAGE:-localhost/apcy-matrix-fedora45:1}
LOCK=${APCY_EMULATOR_LOCK:-$CACHE/apcy-pp/emulator.lock}
ANDROID_HOME=${ANDROID_HOME:-$HOME/Android/Sdk}
export ANDROID_HOME

die() { echo "trainer-sync-proof: $*" >&2; exit 2; }
[ $# -ge 2 ] || die "usage: tools/trainer-sync-proof.sh BUILDS SYNCTHING_APK [STEP...]"
BUILDS=$(realpath "$1")
SYNCTHING_APK=$(realpath "$2")
shift 2
[[ "${ANDROID_SERIAL:-}" =~ ^emulator-[0-9]+$ ]] || die "set ANDROID_SERIAL to an apcy_ emulator"
for tool in node podman syncthing sha256sum flock timeout; do command -v "$tool" >/dev/null || die "$tool is missing"; done
for file in "$BUILDS/app-x86_64-dev.apk" "$BUILDS/Practice_Exam-dev-x86_64.AppImage" "$KIT/webdriver" "$ANDROID_HOME/platform-tools/adb"; do
  [ -e "$file" ] || die "$file is missing"
done
echo "$APK_SHA  $SYNCTHING_APK" | sha256sum -c --quiet - || die "that is not the Syncthing-Fork this was written for"
podman image exists "$IMAGE" || die "no image $IMAGE: build it with tools/desktop-linux.sh"
[ -d "$ROOT/app/node_modules/esbuild" ] || die "run pnpm install --frozen-lockfile in app/"

(cd "$ROOT/app" && [ -f src/content/generated/validators.js ] || node scripts/gen.mjs)

mkdir -p "$WORK" "$(dirname "$LOCK")"
RUN=$(mktemp -d "$(realpath "$WORK")/run.XXXXXXXX")
trap 'rm -rf "$RUN/scratch"' EXIT
mkdir -p "$RUN/scratch/appimage" "$RUN/out"
# The AppImage unpacks itself where it has no network and sees nothing else.
unpack() {
  mkdir -p "$2"
  podman run --rm --pull=never --network=none -v "$1:/in.AppImage:ro" -v "$2:/work" -w /work "$IMAGE" /in.AppImage --appimage-extract >/dev/null
}
unpack "$BUILDS/Practice_Exam-dev-x86_64.AppImage" "$RUN/scratch/appimage"
one_apk() {
  local found=("$1"/trainer-*-x86_64.apk)
  [ -e "${found[0]}" ] || return 0
  [ ${#found[@]} -eq 1 ] || die "more than one release APK in $1"
  echo "${found[0]}"
}
FILES=(app-x86_64-dev.apk Practice_Exam-dev-x86_64.AppImage)
MORE=()
RELEASE=$(one_apk "$BUILDS")
[ -z "$RELEASE" ] || { FILES+=("${RELEASE#"$BUILDS/"}"); MORE+=(--release-apk "$RELEASE"); }
if [ -e "$BUILDS/Practice_Exam-release-x86_64.AppImage" ]; then
  unpack "$BUILDS/Practice_Exam-release-x86_64.AppImage" "$RUN/scratch/release"
  FILES+=(Practice_Exam-release-x86_64.AppImage)
  MORE+=(--release-appdir "$RUN/scratch/release/squashfs-root")
fi
OLD=$BUILDS/previous
if [ -e "$OLD/Practice_Exam-release-x86_64.AppImage" ]; then
  OLD_APK=$(one_apk "$OLD")
  [ -n "$OLD_APK" ] || die "no signed APK in $OLD"
  unpack "$OLD/Practice_Exam-release-x86_64.AppImage" "$RUN/scratch/previous"
  OLD_KIT=$KIT
  [ ! -d "$OLD/kit" ] || OLD_KIT=$OLD/kit
  FILES+=(previous/Practice_Exam-release-x86_64.AppImage "${OLD_APK#"$BUILDS/"}")
  MORE+=(--previous-appdir "$RUN/scratch/previous/squashfs-root" --previous-apk "$OLD_APK" --previous-kit "$OLD_KIT")
fi
( cd "$BUILDS" && sha256sum "${FILES[@]}" ) | tee "$RUN/out/builds.sha256"
echo "logs and screenshots: $RUN/out"

exec 8>"$LOCK"
flock 8
node "$ROOT/app/desktop-smoke/trainer-sync.mjs" --apk "$BUILDS/app-x86_64-dev.apk" --appdir "$RUN/scratch/appimage/squashfs-root" \
  "${MORE[@]}" --kit "$KIT" --image "$IMAGE" --syncthing-apk "$SYNCTHING_APK" --scratch "$RUN/scratch" --out "$RUN/out" "$@" 8>&- &
NODE=$!
# A signal to this script is passed on, and the lock and the scratch directory stay until the run has cleaned up.
trap 'kill -TERM "$NODE" 2>/dev/null || true' HUP INT TERM
while :; do
  STATUS=0
  wait "$NODE" || STATUS=$?
  kill -0 "$NODE" 2>/dev/null || break
done
exit "$STATUS"
