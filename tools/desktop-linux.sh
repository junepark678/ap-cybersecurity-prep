#!/usr/bin/env bash
# Local desktop pipeline (#132): builds the Linux AppImage on Alpine and
# launches it on clean distributions, everything under rootless Podman.
# Needs only podman and git on this machine.
#
#   tools/desktop-linux.sh            fetch (if needed), web, image, build, licences, matrix
#   tools/desktop-linux.sh fetch      the only networked step: images, pnpm store, crates, apk cache
#   tools/desktop-linux.sh web        dist/ (dev and release) and icons, offline
#   tools/desktop-linux.sh image      the Alpine build image from apk.lock, offline
#   tools/desktop-linux.sh build      both AppImages, offline
#   tools/desktop-linux.sh licences   the licence gate over both inventories
#   tools/desktop-linux.sh matrix     launch checks: four clean hosts and a KDE Plasma session
#   tools/desktop-linux.sh repro      build the dev AppImage twice and compare the bytes
#   tools/desktop-linux.sh relock     networked: resolve apk-world.txt again and rewrite apk.lock
#
#   APCY_DESKTOP_CACHE  work folder (default ~/.cache/apcy-desktop-linux)
#   JOBS                cargo jobs (default: half the processors)
#   HOSTS, CONTENTS     narrow the matrix, e.g. HOSTS=debian12 CONTENTS=release
set -euo pipefail

ROOT=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
HERE=$ROOT/app/scripts/desktop-alpine
CACHE=${APCY_DESKTOP_CACHE:-${XDG_CACHE_HOME:-$HOME/.cache}/apcy-desktop-linux}
JOBS=${JOBS:-$(( ($(nproc) + 1) / 2 ))}
HOSTS=${HOSTS:-ubuntu2204 debian12 fedora45 alpine325 fedora45-plasma}
CONTENTS=${CONTENTS:-dev release}
ALPINE=$(sed -n 's/^ARG ALPINE=//p' "$HERE/Containerfile")
RUNTIME_SHA256=617aa77314d57c8b8e4fae9c3f0b35af7b30d5529cb69e98f64f92510ed98a46
RUNTIME_URL=https://github.com/AppImage/type2-runtime/releases/download/continuous/runtime-x86_64

mkdir -p "$CACHE"/{logs,apk-cache,cargo-home,target,pnpm-store,pnpm-cache,web,out,matrix,node/bin}
tag() { sha256sum "$@" | sha256sum | cut -c1-12; }
WEB_IMAGE=localhost/apcy-desktop-web:$(tag "$HERE/Containerfile.web")
BUILD_IMAGE=localhost/apcy-desktop-build:$(tag "$HERE/Containerfile" "$HERE/apk.lock")
host_image() { echo "localhost/apcy-desktop-host-$1:$(tag "$HERE/matrix/Containerfile.$1")"; }
have() { podman image exists "$1"; }
say() { printf '\n== %s\n' "$*"; }
run() { podman run --rm --pull=never "$@"; }

export_source() {
  rm -rf "$CACHE/src"; mkdir -p "$CACHE/src"
  git -C "$ROOT" ls-files -z -- app schemas exams/released.yaml exams/fixtures \
    | tar -C "$ROOT" --null -T - -cf - | tar -C "$CACHE/src" -xf -
  git -C "$ROOT" describe --always --dirty > "$CACHE/src/REVISION"
}

step_fetch() {
  say "fetch: images"
  have "$WEB_IMAGE" || podman build -q -t "$WEB_IMAGE" -f "$HERE/Containerfile.web" "$HERE"
  for host in $HOSTS; do
    have "$(host_image "$host")" || podman build -q -t "$(host_image "$host")" -f "$HERE/matrix/Containerfile.$host" "$HERE/matrix"
  done
  # Node for the hosts that have none: the binary from the pinned web image.
  [ -x "$CACHE/node/bin/node" ] || { run "$WEB_IMAGE" cat /usr/local/bin/node > "$CACHE/node/bin/node"; chmod 755 "$CACHE/node/bin/node"; }

  say "fetch: AppImage runtime"
  if ! echo "$RUNTIME_SHA256  $CACHE/web/runtime-x86_64" | sha256sum -c --status 2>/dev/null; then
    curl -fsSL -o "$CACHE/web/runtime-x86_64" "$RUNTIME_URL"
    echo "$RUNTIME_SHA256  $CACHE/web/runtime-x86_64" | sha256sum -c -
  fi

  say "fetch: pnpm store"
  export_source
  run -e MODE=fetch -v "$CACHE/src:/src" -v "$CACHE/pnpm-store:/pnpm-store" -v "$CACHE/pnpm-cache:/root/.cache/pnpm" -v "$HERE:/spike:ro" "$WEB_IMAGE" sh /spike/web.sh

  say "fetch: Alpine packages named by apk.lock"
  podman pull -q "$ALPINE" > /dev/null
  run -v "$CACHE/apk-cache:/var/cache/apk" -v "$HERE/apk.lock:/apk.lock:ro" "$ALPINE" sh -euc '
    ln -s /var/cache/apk /etc/apk/cache
    apk add --no-network --no-progress --simulate $(cut -d" " -f1 /apk.lock) > /dev/null 2>&1 && { echo "apk cache is complete"; exit 0; }
    apk update
    apk add --no-progress $(cut -d" " -f1 /apk.lock) > /dev/null || {
      echo "the mirrors no longer carry every version in apk.lock: restore the apk cache or run relock" >&2; exit 1; }'
  step_image

  say "fetch: crates"
  run -v "$CACHE/src:/src" -v "$CACHE/cargo-home:/cargo" -e CARGO_HOME=/cargo -w /src/app/src-tauri "$BUILD_IMAGE" cargo fetch --locked
  date -u +%FT%TZ > "$CACHE/fetched"
}

step_web() {
  say "web: dist/ and icons (offline)"
  export_source
  run --network=none -v "$CACHE/src:/src" -v "$CACHE/pnpm-store:/pnpm-store" -v "$CACHE/pnpm-cache:/root/.cache/pnpm" -v "$CACHE/web:/out" -v "$HERE:/spike:ro" "$WEB_IMAGE" sh /spike/web.sh
}

step_image() {
  have "$BUILD_IMAGE" && return 0
  say "image: Alpine build image from apk.lock (offline)"
  podman build -q --network=none --build-arg LOCKED=1 -v "$CACHE/apk-cache:/var/cache/apk:rw" -t "$BUILD_IMAGE" -f "$HERE/Containerfile" "$HERE"
}

build_one() {   # CONTENT
  run --network=none -v "$CACHE/src:/src" -v "$CACHE/web:/in:ro" -v "$CACHE/cargo-home:/cargo" -v "$CACHE/target:/target" \
    -v "$CACHE/out:/out" -v "$HERE:/spike:ro" -e CARGO_HOME=/cargo -e CARGO_BUILD_JOBS="$JOBS" -e CONTENT="$1" "$BUILD_IMAGE" sh /spike/build.sh
}
step_build() {
  step_image
  [ -d "$CACHE/src/app" ] || export_source
  for content in $CONTENTS; do say "build: $content AppImage (offline)"; build_one "$content"; done
}

step_licences() {
  for content in $CONTENTS; do
    say "licences: $content"
    run --network=none -v "$ROOT/app/scripts:/scripts:ro" -v "$CACHE/out/work-$content/report:/report:ro" "$WEB_IMAGE" \
      node /scripts/desktop-alpine/licence-policy.mjs /report/alpine-packages.tsv /scripts/desktop-alpine/licence-policy.json /report/cargo-metadata.json
  done
}

step_repro() {
  step_image
  [ -d "$CACHE/src/app" ] || export_source
  say "repro: dev AppImage, twice"
  build_one dev > /dev/null; first=$(sha256sum < "$CACHE/out/Practice_Exam-dev-x86_64.AppImage")
  build_one dev > /dev/null; second=$(sha256sum < "$CACHE/out/Practice_Exam-dev-x86_64.AppImage")
  echo "$first"; echo "$second"; [ "$first" = "$second" ]
}

step_matrix() {
  local runs=() failed=0
  for host in $HOSTS; do
    for content in $CONTENTS; do
      local name=$host-$content out=$CACHE/matrix/$host-$content image script=host.sh extra=()
      image=$(host_image "$host")
      rm -rf "$out"; mkdir -p "$out"
      podman image inspect --format '{{.Id}}' "$image" > "$out/image.txt"
      if [ "$host" = fedora45-plasma ]; then
        # KWin wants its scheduling capability and a DRM render node even when it draws with llvmpipe.
        local node; node=$(ls /dev/dri/renderD* 2>/dev/null | head -1 || true)
        [ -n "$node" ] || { echo "$name: no /dev/dri/renderD* on this machine, the Plasma session cannot start" >&2; failed=1; runs+=("$name"); continue; }
        script=host-plasma.sh; extra=(--cap-add=SYS_NICE --device "$node")
      fi
      say "matrix: $name"
      run --network=none "${extra[@]}" -v "$CACHE/out:/in:ro" -v "$CACHE/out/kit:/kit:ro" -v "$ROOT/app/desktop-smoke:/smoke:ro" \
        -v "$HERE/matrix:/matrix:ro" -v "$CACHE/node:/node:ro" -v "$out:/out" -e DISTRO="$host" -e CONTENT="$content" \
        -e PRACTICE_EXAM_RENDERER="${RENDERER:-}" -e APPIMAGE_FILE="/in/Practice_Exam-$content-x86_64.AppImage" \
        "$image" bash "/matrix/$script" > "$out/log.txt" 2>&1 || { failed=1; tail -5 "$out/log.txt"; }
      runs+=("$name")
    done
  done
  say "matrix: summary"
  run --network=none -v "$CACHE/matrix:/m:ro" -v "$HERE/matrix:/matrix:ro" "$WEB_IMAGE" node /matrix/summary.mjs /m "${runs[@]}" | tee "$CACHE/matrix/summary.txt"
  [ "$failed" = 0 ]
}

step_relock() {
  say "relock: resolving apk-world.txt against the mirrors"
  podman build --build-arg LOCKED=0 -v "$CACHE/apk-cache:/var/cache/apk:rw" -t localhost/apcy-desktop-build:relock -f "$HERE/Containerfile" "$HERE"
  run localhost/apcy-desktop-build:relock cat /etc/apcy/apk.lock > "$HERE/apk.lock.new"
  mv "$HERE/apk.lock.new" "$HERE/apk.lock"
  git -C "$ROOT" diff --stat -- "$HERE/apk.lock"
}

step_all() {
  [ -f "$CACHE/fetched" ] && have "$WEB_IMAGE" && have "$BUILD_IMAGE" || step_fetch
  step_web; step_build; step_licences; step_matrix
  say "done"; ( cd "$CACHE/out" && sha256sum Practice_Exam-*-x86_64.AppImage && ls -l Practice_Exam-*-x86_64.AppImage )
}

step=${1:-all}
case $step in
  all|fetch|web|image|build|licences|repro|matrix|relock) "step_$step" 2>&1 | tee "$CACHE/logs/$step.log" ;;
  *) sed -n '2,18p' "$0"; exit 2 ;;
esac
