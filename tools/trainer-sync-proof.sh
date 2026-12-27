#!/usr/bin/env bash
# Proves that Trainer progress is the same on a phone and a desktop that share a folder (#540, #713), and runs the
# steps of the release acceptance that need both (#559).
# Usage: ANDROID_SERIAL=emulator-5554 tools/trainer-sync-proof.sh [OPTION...] APK APPIMAGE BANK [STEP...]
#   APK, APPIMAGE  the two builds, for x86_64
#   BANK           the folder of the compiled question bank that both hold (index.js and packs/)
#   STEP           offline concurrent kill-apps folder-deleted reinstall clock revoke two-days two-weeks, and with --syncthing
#                  kill-syncthing reboot copy conflict saf-time, and with a release AppImage no-network and update; all
#                  that the options allow without one
#   --release               both are the signed release builds, not development ones
#   --kit DIR               the smoke kit of the AppImage's build (the desktop cache's out/kit without it)
#   --syncthing APK         a real Syncthing on both sides: Syncthing-Fork 2.2.0.2 for x86_64, from its GitHub release
#                           (docs/verification/trainer-sync.md). Without it this run copies what changed between two
#                           plain folders itself.
#   --previous APPIMAGE DIR the release before, for the step update, and its smoke kit
# APCY_SYNC_WORK is where a run keeps its logs and screenshots. The app on the emulator is removed.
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
RELEASE='' SYNCTHING_APK='' OLD='' OLD_KIT=''
while [[ "${1:-}" == --* ]]; do
  case $1 in
    --release) RELEASE=1; shift ;;
    --kit) KIT=$2; shift 2 ;;
    --syncthing) SYNCTHING_APK=$(realpath "$2"); shift 2 ;;
    --previous) OLD=$(realpath "$2"); OLD_KIT=$(realpath "$3"); shift 3 ;;
    *) die "no option $1" ;;
  esac
done
[ $# -ge 3 ] || die "usage: tools/trainer-sync-proof.sh [OPTION...] APK APPIMAGE BANK [STEP...]"
APK=$(realpath "$1") APPIMAGE=$(realpath "$2") BANK=$(realpath "$3")
shift 3
[[ "${ANDROID_SERIAL:-}" =~ ^emulator-[0-9]+$ ]] || die "set ANDROID_SERIAL to an apcy_ emulator"
for tool in node podman sha256sum flock timeout; do command -v "$tool" >/dev/null || die "$tool is missing"; done
for file in "$APK" "$APPIMAGE" "$BANK/index.js" "$KIT/webdriver" "$ANDROID_HOME/platform-tools/adb" ${OLD:+"$OLD" "$OLD_KIT/webdriver"}; do
  [ -e "$file" ] || die "$file is missing"
done
if [ -n "$SYNCTHING_APK" ]; then
  command -v syncthing >/dev/null || die "syncthing is missing"
  echo "$APK_SHA  $SYNCTHING_APK" | sha256sum -c --quiet - || die "that is not the Syncthing-Fork this was written for"
fi
podman image exists "$IMAGE" || die "no image $IMAGE: build it with tools/desktop-linux.sh"
[ -d "$ROOT/app/node_modules/esbuild" ] || die "run pnpm install --frozen-lockfile in app/"

(cd "$ROOT/app" && [ -f src/content/generated/validators.js ] || node scripts/gen.mjs)

mkdir -p "$WORK" "$(dirname "$LOCK")"
RUN=$(mktemp -d "$(realpath "$WORK")/run.XXXXXXXX")
trap 'rm -rf "$RUN/scratch"' EXIT
mkdir -p "$RUN/scratch" "$RUN/out"
# The AppImage unpacks itself where it has no network and sees nothing else.
unpack() {
  mkdir -p "$2"
  podman run --rm --pull=never --network=none -v "$1:/in.AppImage:ro" -v "$2:/work" -w /work "$IMAGE" /in.AppImage --appimage-extract >/dev/null
}
unpack "$APPIMAGE" "$RUN/scratch/appimage"
APPDIR=$RUN/scratch/appimage/squashfs-root
FILES=("$APK" "$APPIMAGE")
MORE=()
[ -z "$RELEASE" ] || MORE+=(--release --release-apk "$APK" --release-appdir "$APPDIR")
[ -z "$SYNCTHING_APK" ] || MORE+=(--syncthing-apk "$SYNCTHING_APK")
if [ -n "$OLD" ]; then
  unpack "$OLD" "$RUN/scratch/previous"
  FILES+=("$OLD")
  MORE+=(--previous-appdir "$RUN/scratch/previous/squashfs-root" --previous-kit "$OLD_KIT")
fi
sha256sum "${FILES[@]}" | sed 's| .*/|  |' | tee "$RUN/out/builds.sha256"
echo "logs and screenshots: $RUN/out"

exec 8>"$LOCK"
flock 8
node "$ROOT/app/desktop-smoke/trainer-sync.mjs" --apk "$APK" --appdir "$APPDIR" --bank "$BANK" \
  "${MORE[@]}" --kit "$KIT" --image "$IMAGE" --scratch "$RUN/scratch" --out "$RUN/out" "$@" 8>&- &
NODE=$!
# A signal to this script is passed on, and the lock and the scratch directory stay until the run has cleaned up.
trap 'kill -TERM "$NODE" 2>/dev/null || true' HUP INT TERM
while :; do
  STATUS=0
  wait "$NODE" || STATUS=$?
  kill -0 "$NODE" 2>/dev/null || break
done
exit "$STATUS"
