#!/usr/bin/env bash
# Local desktop pipeline (#132): builds the Linux AppImage on Alpine and
# launches it on clean distributions, everything under rootless Podman.
# Usage: tools/desktop-linux.sh [all|release|web|image|build|licences|matrix|smoke|test|repro|relock|evidence]
# APCY_DESKTOP_INPUTS and APCY_DESKTOP_INPUTS_SHA256 select the kept snapshot.
# APCY_DESKTOP_CACHE selects the writable build directory.
set -euo pipefail

ROOT=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
HERE=$ROOT/app/scripts/desktop-alpine
CACHE=${APCY_DESKTOP_CACHE:-${XDG_CACHE_HOME:-$HOME/.cache}/apcy-desktop-linux}
INPUTS=${APCY_DESKTOP_INPUTS:?set APCY_DESKTOP_INPUTS to the kept desktop input snapshot}
INPUTS_SHA=${APCY_DESKTOP_INPUTS_SHA256:?set APCY_DESKTOP_INPUTS_SHA256 to the recorded SHA256SUMS digest}
JOBS=${JOBS:-$(( ($(nproc) + 1) / 2 ))}
HOSTS=${HOSTS:-ubuntu2204 debian12 fedora45 alpine325 fedora45-plasma fedora45:space fedora45:tab}
CONTENTS=${CONTENTS:-dev release}
ALPINE=$(sed -n 's/^ARG ALPINE=//p' "$HERE/Containerfile")

mkdir -p "$CACHE"/{logs,target,web,out,matrix}
CACHE=$(realpath "$CACHE")
INPUTS=$(realpath "$INPUTS")
case "$CACHE/" in "$INPUTS/"*) echo "the build directory must be outside the kept inputs" >&2; exit 1;; esac
case "$INPUTS/" in "$CACHE/"*) echo "the kept inputs must be outside the build directory" >&2; exit 1;; esac
[[ "$INPUTS_SHA" =~ ^[0-9a-f]{64}$ ]] || { echo "invalid SHA256SUMS digest" >&2; exit 1; }
exec 9>"$CACHE/.lock"
flock 9

# The compiled release tree is scratch data: keep it outside the source and
# remove it even when either locked compiler or the offline web build fails.
COMPILED_RELEASE=
cleanup_compiled_release() {
  if [ -n "$COMPILED_RELEASE" ]; then rm -rf "$COMPILED_RELEASE"; fi
}
trap cleanup_compiled_release EXIT

say() { printf '\n== %s\n' "$*"; }
run() { podman run --rm --pull=never "$@"; }

verify_inputs() {
  say "verify kept inputs"
  (
    cd "$INPUTS"
    printf '%s  SHA256SUMS\n' "$INPUTS_SHA" | sha256sum --strict -c -
    test "$(cat images/alpine.ref)" = "$ALPINE"
    test "$(cat images/web.recipe)" = "$(sha256sum < "$HERE/Containerfile.web" | cut -d' ' -f1)"
    shopt -s failglob
    # All consumed inputs must be covered, including offline metadata and indexes.
    files=(images/* apk-cache/* tools/* pnpm-store pnpm-cache cargo-registry)
    [ -z "$(find "${files[@]}" ! -type d ! -type f -print -quit)" ]
    find "${files[@]}" -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum | cmp - SHA256SUMS
  )
}

image_id() {
  local role=$1 id
  [ -s "$INPUTS/images/$role.oci" ] || return 1
  id=$(cat "$INPUTS/images/$role.id") || return 1
  [[ "$id" =~ ^[0-9a-f]{64}$ ]] || return 1
  if ! podman image exists "$id"; then
    podman load -i "$INPUTS/images/$role.oci" >&2 || return 1
    podman image exists "$id" || return 1
  fi
  printf '%s\n' "$id"
}

prepare_store() {
  local from=$1 to=$2
  rm -rf "$to"
  mkdir -p "$to"
  cp -a --reflink=auto "$from/." "$to/"
  chmod -R u+rwX "$to"
}

prepare_cargo() {
  mkdir -p "$CACHE/cargo-home"
  prepare_store "$INPUTS/cargo-registry" "$CACHE/cargo-home/registry"
}

export_source() {
  rm -rf "$CACHE/src"; mkdir -p "$CACHE/src"
  git -C "$ROOT" ls-files -z -- app schemas profiles blueprints/calculus-bc/strands.yaml trainer/skills.json NOTICE.md exams/released.yaml exams/fixtures \
    | tar -C "$ROOT" --null -T - -cf - | tar -C "$CACHE/src" -xf -
  git -C "$ROOT" rev-parse HEAD > "$CACHE/src/REVISION"
  # For the version the app shows (app/scripts/app-version.mjs).
  git -C "$ROOT" log -1 --format='%ct %H' > "$CACHE/src/COMMIT"
  git -C "$ROOT" status --porcelain=v1 --untracked-files=all > "$CACHE/src/CHANGED"
}

step_web() {
  say "web: dist and icons (offline)"
  rm -f "$CACHE/web/success"
  export_source
  prepare_store "$INPUTS/pnpm-store" "$CACHE/pnpm-store"
  prepare_store "$INPUTS/pnpm-cache" "$CACHE/pnpm-cache"
  local web_image
  web_image=$(image_id web)
  local mounts=(-v "$CACHE/src:/src" -v "$CACHE/pnpm-store:/pnpm-store"
    -v "$CACHE/pnpm-cache:/root/.cache/pnpm" -v "$CACHE/web:/out")
  run --network=none "${mounts[@]}" -e MODE=ids "$web_image" sh /src/app/scripts/desktop-alpine/web.sh

  # Real exam releases still go through the locked compiler and council
  # checks, using reviewed render inventories from this checkout.
  local ids=()
  read -r -a ids < "$CACHE/web/released-ids"
  COMPILED_RELEASE=$(mktemp -d "$CACHE/compiled-release.XXXXXXXX")
  if [ "${#ids[@]}" -gt 0 ]; then
    (cd "$ROOT" && "${UV_BIN:-uv}" run --locked --offline python -m apcy.release "$ROOT" "${ids[@]}" --output "$COMPILED_RELEASE")
  fi
  (cd "$ROOT" && "${UV_BIN:-uv}" run --locked --offline python -m apcy.stage_plans --output "$COMPILED_RELEASE/plans")
  # The Trainer's bank for the finished programs, if any (app/scripts/trainer-packs.mjs).
  local programs=()
  read -r -a programs < "$CACHE/web/trainer-programs"
  if [ "${#programs[@]}" -gt 0 ]; then
    local program only=() content=()
    for program in "${programs[@]}"; do
      only+=(--program "$program")
      content+=("trainer/content/$program")
    done
    (cd "$ROOT" && "${UV_BIN:-uv}" run --locked --offline apcy trainer compile "${only[@]}" -o "$COMPILED_RELEASE/trainer" &&
      "${UV_BIN:-uv}" run --locked --offline apcy trainer coverage --require-release "${content[@]}") ||
      { echo "the desktop release carries the Trainer and needs a complete question bank" >&2; exit 1; }
  fi
  run --network=none "${mounts[@]}" -v "$COMPILED_RELEASE:/compiled:ro" "$web_image" sh /src/app/scripts/desktop-alpine/web.sh
  cleanup_compiled_release
  COMPILED_RELEASE=
  local marker
  marker=$(mktemp "$CACHE/web/.success.XXXXXXXX")
  web_stamp "$(cat "$CACHE/src/REVISION")" > "$marker"
  mv -fT "$marker" "$CACHE/web/success"
}

web_stamp() {
  local sums
  sums=$(sha256sum < "$CACHE/web/SHA256SUMS") || return 1
  printf '%s\n' "$1" "$INPUTS_SHA" "${sums%% *}"
}

verify_web() {
  local revision stamp
  revision=$(git -C "$ROOT" rev-parse HEAD)
  # Know each file's type before reading it: a FIFO or a device would block the read.
  local file
  for file in "$CACHE/web/success" "$CACHE/web/SHA256SUMS" "$CACHE/src/REVISION"; do
    if [ -e "$file" ] && ! [ -f "$file" ]; then
      echo "web stage output contains a link or special file" >&2
      return 1
    fi
  done
  if ! [ -f "$CACHE/web/success" ] ||
    ! [ "$(cat "$CACHE/src/REVISION")" = "$revision" ] ||
    ! stamp=$(web_stamp "$revision") ||
    ! printf '%s\n' "$stamp" | cmp -s - "$CACHE/web/success"; then
    echo "web stage has no successful build for this source revision and input snapshot; run web first" >&2
    return 1
  fi
  # The build copies whole folders, so every file in them must be listed: regenerate the
  # manifest exactly as web.sh writes it and refuse links, special files and unlisted files.
  (
    cd "$CACHE/web"
    # A scan that could not read every directory may have missed a special file.
    if ! special=$(find dist-dev dist-release icons release-data.json ! -type d ! -type f -print -quit) ||
      [ -n "$special" ]; then
      echo "web stage output contains a link or special file, or could not be scanned" >&2
      exit 1
    fi
    sha256sum --strict -c SHA256SUMS >/dev/null
    { find dist-dev dist-release icons -type f -print0 | LC_ALL=C sort -z | xargs -0r sha256sum && sha256sum release-data.json; } \
      | cmp -s - SHA256SUMS || { echo "web stage output has files its manifest does not list" >&2; exit 1; }
  )
}

step_image() {
  local base image_key tag
  base=$(image_id alpine)
  APK_LOCK_SHA=$(sha256sum < "$HERE/apk.lock" | cut -d' ' -f1)
  image_key=$(printf '%s\n' "$INPUTS_SHA" "$APK_LOCK_SHA" "$(sha256sum "$HERE/Containerfile" "$HERE/apk-lock.awk" | cut -d' ' -f1)" | sha256sum | cut -c1-20)
  tag=localhost/apcy-desktop-build:$image_key
  if ! podman image exists "$tag"; then
    say "image: Alpine build image from apk.lock (offline)"
    # A local alias lets Podman use the verified OCI archive without a registry lookup.
    local alias=localhost/apcy-desktop-base:$base
    podman tag "$base" "$alias"
    prepare_store "$INPUTS/apk-cache" "$CACHE/apk-cache"
    podman build -q --pull=never --network=none --build-arg ALPINE="$alias" --build-arg LOCKED=1 \
      -v "$CACHE/apk-cache:/var/cache/apk:rw" -t "$tag" -f "$HERE/Containerfile" "$HERE"
  fi
  BUILD_IMAGE=$(podman image inspect --format '{{.Id}}' "$tag")
  run --network=none -v "$HERE/apk.lock:/reviewed.lock:ro" -v "$HERE/apk-lock.awk:/apk-lock.awk:ro" "$BUILD_IMAGE" sh -ec '
    awk -f /apk-lock.awk /lib/apk/db/installed > /tmp/apk-installed
    LC_ALL=C sort /tmp/apk-installed > /tmp/apk-lock
    cmp /tmp/apk-lock /reviewed.lock
    cmp /etc/apcy/apk.lock /reviewed.lock
    echo "$1  /reviewed.lock" | sha256sum -c -
  ' sh "$APK_LOCK_SHA" || { echo "builder image $BUILD_IMAGE does not match the checkout APK lock" >&2; return 1; }

}

alpine() {
  run --network=none -v "$CACHE/src:/src" -v "$CACHE/web:/in:ro" -v "$CACHE/cargo-home:/cargo" \
    -v "$CACHE/target:/target" -v "$CACHE/src/app/scripts/desktop-alpine:/spike:ro" -v "$CACHE/out:/out" -v "$INPUTS/tools:/tools:ro" \
    -e CARGO_HOME=/cargo -e CARGO_BUILD_JOBS="$JOBS" "$@"
}

rust_notices() {
  local shell=/src/app/src-tauri
  local target
  target=$(alpine "$BUILD_IMAGE" sh -ec 'rustc -vV | sed -n "s/^host: //p"')
  alpine -w "$shell" "$BUILD_IMAGE" sh -ec \
    'cargo metadata --locked --offline --format-version 1 --filter-platform "$1" > /out/cargo-metadata.json' sh "$target"
  run --network=none -v "$CACHE/src:/src:ro" -v "$CACHE/cargo-home:/cargo:ro" -v "$CACHE/out:/out" "$(image_id web)" \
    node /src/app/scripts/desktop-alpine/rust-notices.mjs "$target"
}

check_licences() {
  local content=$1
  run --network=none -v "$ROOT/app/scripts:/scripts:ro" -v "$CACHE/out/work-$content:/work:ro" \
    -v "$CACHE/web/dist-$content/THIRD-PARTY-LICENSES.txt:/web-notices:ro" -v "$CACHE/out/rust-notices.txt:/rust-notices:ro" \
    -v "$CACHE/src/NOTICE.md:/project-notice:ro" "$(image_id web)" \
    node /scripts/desktop-alpine/licence-policy.mjs /work/report /work/AppDir/usr/share/doc/practice-exam \
      /web-notices /rust-notices /project-notice /scripts/desktop-alpine/apk.lock
}

build_one() {
  local content=$1
  say "build: $content AppImage (offline)"
  rm -f "$CACHE/out/Practice_Exam-$content-x86_64.AppImage"
  alpine -e CONTENT="$content" "$BUILD_IMAGE" sh /src/app/scripts/desktop-alpine/build.sh
  check_licences "$content"
  if [ "$content" = release ]; then
    run --network=none -v "$CACHE/src:/src:ro" -v "$CACHE/target/release/release/build:/build:ro" \
      -v "$CACHE/out/work-release/AppDir/usr/bin/practice-exam:/native:ro" -v "$CACHE/web:/web:ro" \
      -v "$CACHE/out/work-release/report:/report" \
      "$(image_id web)" node /src/app/scripts/desktop-alpine/release-data.mjs --embedded /web/release-data.json /report/embedded-check.json
  fi
  alpine -e CONTENT="$content" -e APCY_DESKTOP_INPUTS_SHA256="$INPUTS_SHA" -e APK_LOCK_SHA="$APK_LOCK_SHA" "$BUILD_IMAGE" sh /src/app/scripts/desktop-alpine/seal.sh
}

step_build() {
  verify_web
  step_image
  prepare_cargo
  rust_notices
  for content in $CONTENTS; do build_one "$content"; done
}

step_licences() {
  for content in $CONTENTS; do check_licences "$content"; done
}

step_test() {
  step_image
  prepare_cargo
  alpine "$BUILD_IMAGE" sh -ec '
    gcc -std=c11 -Wall -Wextra -Werror -o /tmp/test-relocate /spike/tests/relocate.c
    /tmp/test-relocate
  '
  # The Trainer's store tests want a full disk (a tmpfs of a few pages), a read-only mount, and a tmpfs to
  # kill a writer on.
  local ro=$CACHE/read-only
  mkdir -p "$ro/v1/a1a1a1a1a1a1a1a1"
  printf 'one\n' > "$ro/v1/a1a1a1a1a1a1a1a1/2026-12.jsonl"
  alpine -w /src/app/src-tauri -e CARGO_TARGET_DIR=/target/release --tmpfs /apcy-tiny:size=64k,mode=1777 \
    -v "$ro:/apcy-ro:ro" -e APCY_TINY_DIR=/apcy-tiny -e APCY_RO_DIR=/apcy-ro \
    --tmpfs /apcy-tmpfs:size=128m,mode=1777 -e APCY_TMPFS_DIR=/apcy-tmpfs "$BUILD_IMAGE" sh -ec '
    cargo test --release --locked --offline
    # Root writes into a read-only directory anyway, so the publish-failure tests
    # run once more as nobody, where they must not skip.
    bin=$(cargo test --release --locked --offline --lib --no-run 2>&1 | sed -n "s/^ *Executable .*(\(.*\))\$/\1/p")
    su -s /bin/sh nobody -c "APCY_UNPRIVILEGED=1 exec \"\$0\" --exact \
      print::tests::a_failed_publish_keeps_the_staged_pdf \
      export::tests::a_finished_export_that_cannot_be_published_is_kept \
      trainer::store::tests::withdrawn_permission_is_reported \
      trainer::folder::tests::status_tells_read_only_from_no_permission" "$bin"
  '
}

step_repro() {
  local first second
  step_web
  verify_web
  step_image
  prepare_cargo
  rust_notices
  say "repro: dev AppImage, twice"
  build_one dev
  first=$(sha256sum < "$CACHE/out/Practice_Exam-dev-x86_64.AppImage")
  build_one dev
  second=$(sha256sum < "$CACHE/out/Practice_Exam-dev-x86_64.AppImage")
  printf '%s\n' "$first" "$second"
  [ "$first" = "$second" ]
}

step_matrix() {
  local runs=() failed=0 matrix
  matrix=$(mktemp -d "$CACHE/matrix/run.XXXXXXXX")
  printf '%s\n' "$matrix" > "$CACHE/matrix/latest"
  say "matrix: probe unit tests"
  run --network=none -v "$HERE/matrix:/matrix:ro" "$(image_id web)" node --test /matrix/ || return 1
  local variant host
  for row in $HOSTS; do
    host=${row%%:*}
    variant=
    if [ "$host" != "$row" ]; then variant=${row#*:}; fi
    for content in $CONTENTS; do
      local name=$host-$content${variant:+-$variant} image script=host.sh extra=()
      local out=$matrix/$name
      image=$(image_id "$host") || return 1
      mkdir -p "$out"
      podman image inspect --format '{{.Id}}' "$image" > "$out/image.txt"
      if [ "$host" = fedora45-plasma ]; then
        # KWin wants its scheduling capability and a DRM render node even when it draws with llvmpipe.
        local node=
        for candidate in /dev/dri/renderD*; do
          if [ -c "$candidate" ]; then node=$candidate; break; fi
        done
        if [ -z "$node" ] && [ "${APCY_SKIP_PLASMA_WITHOUT_DRM:-0}" = 1 ]; then
          echo "$name: skipped (no DRM render node)" | tee "$out/skipped.txt"
          runs+=("$name"); continue
        fi
        [ -n "$node" ] || { echo "$name: no /dev/dri/renderD* on this machine, the Plasma session cannot start" >&2; failed=1; runs+=("$name"); continue; }
        script=host-plasma.sh; extra=(--cap-add=SYS_NICE --device "$node")
      fi
      say "matrix: $name"
      run --network=none "${extra[@]}" -v "$CACHE/out:/in:ro" -v "$CACHE/out/kit:/kit:ro" -v "$ROOT/app/desktop-smoke:/smoke:ro" \
        -v "$HERE/matrix:/matrix:ro" -v "$INPUTS/tools/node:/node/bin/node:ro" -v "$out:/out" \
        -v "$CACHE/web:/web:ro" -v "$CACHE/src/app:/source/app:ro" -v "$CACHE/src/exams:/source/exams:ro" -e EXPECTED_RELEASE=/web/release-data.json -e DISTRO="$host" -e CONTENT="$content" -e APPDIR_VARIANT="$variant" \
        -e PRACTICE_EXAM_RENDERER="${RENDERER:-}" -e APPIMAGE_FILE="/in/Practice_Exam-$content-x86_64.AppImage" \
        "$image" bash "/matrix/$script" > "$out/log.txt" 2>&1 || { failed=1; tail -5 "$out/log.txt"; }
      runs+=("$name")
    done
  done
  say "matrix: summary"
  run --network=none -v "$matrix:/m:ro" -v "$HERE/matrix:/matrix:ro" "$(image_id web)" node /matrix/summary.mjs /m "${runs[@]}" | tee "$matrix/summary.txt" || failed=1
  [ "$failed" = 0 ]
}

step_smoke() {
  local out
  mkdir -p "$CACHE/smoke"
  out=$(mktemp -d "$CACHE/smoke/run.XXXXXXXX")
  printf '%s\n' "$out" > "$CACHE/smoke/latest"
  run --network=none -v "$CACHE/out:/in:ro" -v "$CACHE/out/kit:/kit:ro" -v "$ROOT/app/desktop-smoke:/smoke:ro" \
    -v "$HERE/matrix:/matrix:ro" -v "$ROOT/app/desktop-smoke:/desktop-smoke:ro" \
    -v "$ROOT/app/scripts/desktop-ci/check-smoke.mjs:/scripts/desktop-ci/check-smoke.mjs:ro" \
    -v "$INPUTS/tools/node:/node/bin/node:ro" -v "$out:/out" -e SMOKE=1 -e APCY_ME17_NATIVE="${APCY_ME17_NATIVE:-0}" \
    -e APPIMAGE_FILE=/in/Practice_Exam-dev-x86_64.AppImage "$(image_id fedora45)" bash /matrix/host.sh | tee "$out/smoke.log"
}

step_evidence() {
  local destination=${1:?supply an empty destination path} matrix commit lock changed
  matrix=${APCY_DESKTOP_MATRIX:-$(cat "$CACHE/matrix/latest")}
  commit=$(git -C "$ROOT" rev-parse HEAD)
  lock=$(git -C "$ROOT" show "$commit:app/scripts/desktop-alpine/apk.lock" | sha256sum | cut -d' ' -f1)
  changed=$(git -C "$ROOT" status --porcelain=v1 --untracked-files=all)
  [ -z "$changed" ] || {
    echo "release evidence requires the clean reviewed checkout" >&2; return 1;
  }
  "${NODE_BIN:-node}" "$HERE/release-evidence.mjs" "$CACHE" "$matrix/fedora45-release" "$destination" "$commit" "$lock" "$INPUTS_SHA"
}

step_relock() {
  say "relock: resolving apk-world.txt against the mirrors"
  local base alias cache image=localhost/apcy-desktop-build:relock
  base=$(image_id alpine)
  alias=localhost/apcy-desktop-base:$base
  cache=$(mktemp -d "$CACHE/relock.XXXXXXXX")
  cp -a --reflink=auto "$INPUTS/apk-cache/." "$cache/"
  chmod -R u+rwX "$cache"
  podman tag "$base" "$alias"
  podman build --pull=never --no-cache --build-arg ALPINE="$alias" --build-arg LOCKED=0 \
    -v "$cache:/var/cache/apk:rw" -t "$image" -f "$HERE/Containerfile" "$HERE"
  run "$image" cat /etc/apcy/apk.lock > "$HERE/apk.lock.new"
  mv "$HERE/apk.lock.new" "$HERE/apk.lock"
  printf 'Refreshed package inputs in %s\n' "$cache"
  git -C "$ROOT" diff -- "$HERE/apk.lock"
}

step_release() {
  CONTENTS=release
  step_web
  step_build
  print_hashes
}

print_hashes() {
  (cd "$CACHE/out" && for content in $CONTENTS; do sha256sum "Practice_Exam-$content-x86_64.AppImage"; done)
}

step_all() {
  step_web
  step_build
  local status=0
  step_matrix || status=$?
  print_hashes
  return "$status"
}

step=${1:-all}
if [ "$#" -gt 0 ]; then shift; fi
case $step in
  all|release|web|image|build|licences|matrix|smoke|test|repro|relock|evidence)
    log=$(mktemp "$CACHE/logs/$step.XXXXXXXX.log")
    ln -sfn "${log##*/}" "$CACHE/logs/$step.log"
    { verify_inputs; "step_$step" "$@"; } 2>&1 | tee "$log" ;;
  *) sed -n '2,8p' "$0"; exit 2 ;;
esac
