#!/usr/bin/env bash
# Run one offline integrated sitting against a release AppImage.
set -euo pipefail
smoke=$(cd "$(dirname "$0")" && pwd)
build=$(realpath "${APCY_DESKTOP_CACHE:?Set APCY_DESKTOP_CACHE to the desktop cache}")
inputs=$(realpath "${APCY_DESKTOP_INPUTS:?Set APCY_DESKTOP_INPUTS to the offline inputs}")
plan=$(realpath "${1:?Usage: PROFILE=legacy|bc|sat TIMED=0|1 [ROUTE=...] integrated.sh TEST_PLAN_DIR EVIDENCE_ROOT}")
evidence_root=$(realpath -m "${2:?Usage: PROFILE=legacy|bc|sat TIMED=0|1 [ROUTE=...] integrated.sh TEST_PLAN_DIR EVIDENCE_ROOT}")

case "${PROFILE:-}" in
  legacy) runner=integrated-legacy.mjs; required=(candidate.json exam-1/package.json) ;;
  bc) runner=integrated-bc.mjs; required=(candidate.json) ;;
  sat) runner=sat-pilot.mjs; required=(candidate.json routes.json) ;;
  *) echo 'PROFILE must be legacy, bc, or sat' >&2; exit 2 ;;
esac
case "${TIMED:-}" in
  0|1) ;;
  *) echo 'TIMED must be 0 or 1' >&2; exit 2 ;;
esac
if [[ "$TIMED" == 1 && ( "$PROFILE" == legacy || "$PROFILE" == bc ) ]]; then
  echo "TIMED=1 is unsupported for PROFILE=$PROFILE because that driver finishes early" >&2
  exit 2
fi
ROUTE=${ROUTE:-lower-lower}
if [[ "$PROFILE" == sat ]]; then
  case "$ROUTE" in lower-lower|lower-upper|upper-lower|upper-upper) ;; *) echo 'Invalid SAT ROUTE' >&2; exit 2 ;; esac
fi
for file in "${required[@]}"; do
  if [[ ! -s "$plan/$file" ]]; then echo "Missing test-plan file: $file" >&2; exit 2; fi
done
[[ -d "$build/out/kit" ]] || { echo "Missing release kit: $build/out/kit" >&2; exit 2; }
[[ -x "$inputs/tools/node" ]] || { echo "Missing offline node: $inputs/tools/node" >&2; exit 2; }
appimage="$build/out/Practice_Exam-release-x86_64.AppImage"
[[ -f "$appimage" ]] || { echo "Missing release AppImage: $appimage" >&2; exit 2; }
[[ -x "$appimage" ]] || { echo "Release AppImage is not executable: $appimage" >&2; exit 2; }
build_report="$build/out/work-release/report/appimage-build.json"
build_index="$plan/../index"
candidate_manifest="$plan/candidate.json"
revision_file="$build/src/REVISION"
for file in "$build_report" "$build_index" "$candidate_manifest" "$revision_file" "$build/web/dist-release/app.js"; do
  [[ -s "$file" ]] || { echo "Missing release identity input: $file" >&2; exit 2; }
done
reported_appimage=$(jq -er '.appimage | select(type == "string" and test("^[0-9a-f]{64}$"))' "$build_report") || { echo 'Invalid appimage digest in release build report' >&2; exit 2; }
reported_commit=$(jq -er '.commit | select(type == "string" and test("^[0-9a-f]{40}$"))' "$build_report") || { echo 'Invalid commit in release build report' >&2; exit 2; }
[[ $(jq -er '.clean == true' "$build_report") == true ]] || { echo 'Release build report is not clean' >&2; exit 2; }
index_commit=$(tr -d '\r\n' < "$build_index")
revision=$(tr -d '\r\n' < "$revision_file")
[[ "$index_commit" =~ ^[0-9a-f]{40}$ ]] || { echo 'Test-plan sibling index must contain a 40-hex commit' >&2; exit 2; }
[[ "$revision" =~ ^[0-9a-f]{40}$ ]] || { echo 'Source REVISION must contain a 40-hex commit' >&2; exit 2; }
[[ "$reported_commit" == "$index_commit" && "$reported_commit" == "$revision" ]] || { echo 'Release commit does not match test-plan index and source REVISION' >&2; exit 2; }
expected_appimage=$(sha256sum "$appimage" | cut -d ' ' -f 1)
[[ "$expected_appimage" == "$reported_appimage" ]] || { echo 'Release AppImage SHA-256 does not match build report' >&2; exit 2; }
expected_appjs=$(jq -er '.files["app.js"] | select(type == "string" and test("^[0-9a-f]{64}$"))' "$candidate_manifest") || { echo 'Invalid app.js digest in candidate manifest' >&2; exit 2; }
actual_appjs=$(sha256sum "$build/web/dist-release/app.js" | cut -d ' ' -f 1)
[[ "$actual_appjs" == "$expected_appjs" ]] || { echo 'Release app.js SHA-256 does not match candidate manifest' >&2; exit 2; }
mkdir -p "$evidence_root"
evidence_root=$(realpath "$evidence_root")
run=$(mktemp -d "$evidence_root/native-$PROFILE-$ROUTE-XXXXXXXX")
chmod 700 "$run"
mkdir -m 700 "$run"/{tmp,home}
{
  echo "profile $PROFILE"
  echo "timed $TIMED"
  echo "route $ROUTE"
  echo "appimage $appimage"
  echo "appimage_sha256 $reported_appimage"
  echo "release_commit $reported_commit"
  echo "release_clean true"
  echo "app_js_sha256 $actual_appjs"
} | tee "$run/release-identity.txt"
echo "$run"

engine=${PODMAN:-podman}
run_sitting() {
"$engine" run --cidfile "$run/container.id" --rm --pull=never --network none --read-only --userns keep-id --user "$(id -u):$(id -g)" \
  --cap-drop all --security-opt no-new-privileges --pids-limit 512 \
  -v "$run:/evidence:rw" -v "$appimage:/payload:ro" -v "$build/out/kit:/kit:ro" \
  -v "$inputs/tools/node:/node/bin/node:ro" -v "$smoke:/smoke:ro" -v "$plan:/test-plan:ro" \
  -e APCY_SUSPEND="${APCY_SUSPEND:-0}" -e PROFILE="$PROFILE" -e TIMED="$TIMED" -e ROUTE="$ROUTE" -e RUNNER="$runner" -e DISPLAY=:91 -e NO_AT_BRIDGE=1 -e GDK_BACKEND=x11 -e HOME=/evidence/home \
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
    args=()
    if [[ "$PROFILE" == sat ]]; then args+=("$ROUTE"); fi
    echo "Elapsed time covers the dbus session. Peak bytes and CPU use cover the entire offline container, including extraction and Xvfb." > /evidence/resource-scope.txt
    start=${EPOCHREALTIME/./}
    dbus-run-session -- /node/bin/node "/smoke/$RUNNER" /tmp/app/squashfs-root/AppRun "${args[@]}"
    elapsed=$((${EPOCHREALTIME/./} - start))
    read -r peak < /sys/fs/cgroup/memory.peak
    [[ "$peak" =~ ^[1-9][0-9]*$ && "$elapsed" -gt 0 ]]
    {
      echo "elapsed_usec $elapsed"
      echo "memory_peak_bytes $peak"
      cat /sys/fs/cgroup/cpu.stat
    } > /evidence/resource-usage.txt
  ' > "$run/app.log" 2>&1
}

if [[ ${APCY_SUSPEND:-0} == 1 ]]; then
  [[ $PROFILE == sat ]] || { echo 'Suspend probe requires PROFILE=sat' >&2; exit 2; }
  run_sitting &
  job=$!
  for attempt in {1..600}; do
    [[ -f "$run/pause-ready" ]] && break
    kill -0 "$job" 2>/dev/null || break
    sleep .1
  done
  if [[ ! -f "$run/pause-ready" ]]; then
    wait "$job" || true
    echo 'No suspend checkpoint' >&2
    exit 1
  fi
  cid=$(cat "$run/container.id")
  [[ $cid =~ ^[a-f0-9]{64}$ ]]
  trap '"$engine" unpause "$cid" >/dev/null 2>&1 || true' EXIT
  "$engine" pause "$cid" > "$run/paused-id"
  [[ $("$engine" inspect --format '{{.State.Paused}}' "$cid") == true ]]
  sleep 3
  "$engine" unpause "$cid" > "$run/resumed-id"
  trap - EXIT
  touch "$run/resumed"
  wait "$job"
else
  run_sitting
fi
[[ -s "$run/native.json" ]] || { echo "Sitting failed or native.json was not produced; see $run/app.log" >&2; exit 1; }
[[ -s "$run/resource-usage.txt" && -s "$run/resource-scope.txt" ]] || { echo "Resource statistics were not produced; see $run/app.log" >&2; exit 1; }
