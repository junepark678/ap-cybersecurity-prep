#!/usr/bin/env bash
# Run a single SAT-1 development sitting using the locked offline Linux kit.
set -euo pipefail
smoke=$(cd "$(dirname "$0")" && pwd)
build=$(realpath "${APCY_DESKTOP_CACHE:?Path to the development build}")
inputs=$(realpath "${APCY_DESKTOP_INPUTS:?Path to the recorded desktop inputs}")
ledger=$(realpath "${1:?External browser evidence directory}")
test -f "$ledger/routes.json"
case "${TIMED:?Set TIMED to 1 for qualification or 0 for a quick diagnostic}" in
  0|1) ;;
  *) exit 2 ;;
esac
case "${ROUTE:?Select a route}" in
  lower-lower|lower-upper|upper-lower|upper-upper) ;;
  *) exit 2 ;;
esac
run=$(mktemp -d "$ledger/native-$ROUTE-XXXXXXXX")
mkdir -m 700 "$run"/{tmp,home}
echo "$run"
"${PODMAN:-podman}" run --rm --pull=never --network none --read-only --userns keep-id --user "$(id -u):$(id -g)" \
  --cap-drop all --security-opt no-new-privileges --pids-limit 512 \
  -v "$run:/evidence:rw" -v "$build/out/Practice_Exam-dev-x86_64.AppImage:/payload:ro" \
  -v "$build/out/kit:/kit:ro" -v "$inputs/tools/node:/node/bin/node:ro" \
  -v "$smoke:/smoke:ro" -v "$ledger/routes.json:/test-plan/routes.json:ro" \
  -e TIMED="$TIMED" -e ROUTE="$ROUTE" -e DISPLAY=:91 -e NO_AT_BRIDGE=1 -e GDK_BACKEND=x11 -e HOME=/evidence/home \
  -e XDG_CONFIG_HOME=/evidence/home/config -e XDG_CACHE_HOME=/evidence/home/cache \
  -e XDG_DATA_HOME=/evidence/home/data -e XDG_RUNTIME_DIR=/tmp/app-runtime -e TMPDIR=/evidence/tmp \
  localhost/apcy-desktop-host-ubuntu2204:eebc3fbaa83b bash -ec '
    mkdir -p -m 700 "$XDG_RUNTIME_DIR"
    Xvfb :91 -screen 0 1440x960x24 -nolisten tcp > /evidence/xvfb.log 2>&1 &
    xvfb=$!
    trap "kill $xvfb 2>/dev/null || :" EXIT
    for attempt in {1..100}; do [[ -S /tmp/.X11-unix/X91 ]] && break; sleep .1; done
    mkdir /tmp/app
    (cd /tmp/app; /payload --appimage-extract >/dev/null)
    dbus-run-session -- /node/bin/node /smoke/sat-pilot.mjs /tmp/app/squashfs-root/AppRun
  ' > "$run/app.log" 2>&1
test -s "$run/native.json"
