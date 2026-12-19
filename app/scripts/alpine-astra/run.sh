#!/bin/bash
# Local diagnostic only. Run from this branch with the seeded cache and images.
# No publish step. Commands under /w use disposable copies of the inputs.
set -euo pipefail
[[ $(podman info --format '{{.Host.Security.Rootless}}') == true ]]
root=$(git rev-parse --show-toplevel)
cache=${CACHE:-$HOME/.cache/apcy-132-alpine-astra}
export D=$(mktemp -d "$cache/replay.XXXXXXXX")
echo "$D"
mkdir -p "$D/src" "$D/temp" "$D/cargo"
git -C "$root" archive HEAD -- app schemas exams/released.yaml | tar -x -C "$D/src"
cp -a --reflink=auto "$cache"/{cargo-registry,pnpm,pnpm-store,apks,apks.sha256,doc-apks,docs.sha256,appimagetool,runtime-x86_64} "$D/"
ln -s ../cargo-registry "$D/cargo/registry"
mkdir "$D/cli"
cp "$cache/cli/cli.tgz" "$D/cli/"
cd "$D"
sha256sum -c <<'PINS'
c4f43922e7d9687526a421d11e19b2c631c7d9f76b0c346c5898dcfbeb8d20e5  apks.sha256
432f28c89a9c6897669c2091383fa54f3fab3a97ae9373cdf6d7943d8360ef56  docs.sha256
8bd980f98467ff4f51da9f4a8fa4477313ba894d89759a3ddd4e44a272993b77  cli/cli.tgz
617aa77314d57c8b8e4fae9c3f0b35af7b30d5529cb69e98f64f92510ed98a46  runtime-x86_64
58d3047a420e1dfa365ef0ad495b728b56627803cb6b75ed816b7a4fa9713720  appimagetool/usr/bin/appimagetool
7ae5ae4fc1d7ac854c67b4851d536f0dcf31595ac6f471707ccefe45a2587177  appimagetool/usr/bin/desktop-file-validate
PINS
sha256sum --quiet -c apks.sha256
(cd doc-apks && sha256sum --quiet -c ../docs.sha256)
common=(--rm --network=none --pull=never -v "$D:/w" -w /w/src/app -e CARGO_NET_OFFLINE=true -e APCY_RUST_NOTICES=/w/temp/rust-notices.txt)
podman run "${common[@]}" -v "$D/pnpm:/root/.cache/pnpm" -v "$D/cargo-registry:/opt/cargo/registry" \
  -e pnpm_config_store_dir=/w/pnpm-store -e pnpm_config_offline=true \
  c398da1001862833dd19898908304d4d4e2c85d012a6031d3c03f9b5e55fe083 bash -ec '
  pnpm install --offline --frozen-lockfile
  node scripts/native-inventory-rust-notices.mjs --manifest src-tauri/Cargo.toml --target x86_64-unknown-linux-musl --output "$APCY_RUST_NOTICES"
  pnpm build:release
  node scripts/check-release-content.mjs
  pnpm desktop:prepare'
podman run "${common[@]}" --tmpfs /usr:rw,exec,size=2g -e CARGO_HOME=/w/cargo -e CARGO_BUILD_JOBS=5 \
  846446f1570e732233d3026bfa80b922f2b2dee4a2bc9f0bf57825171ef9bd49 sh -ec '
  ln -sf /w/apks /etc/apk/cache
  apk --no-network --cache-max-age 5000000 add build-base cargo rust webkit2gtk-4.1-dev gtk+3.0-dev librsvg-dev openssl-dev libayatana-appindicator-dev squashfs-tools file nodejs-current font-dejavu curl xdotool libxtst-dev libx11-dev
  apk --no-network info -v | sort > /w/build-versions
  echo "4da60bbfc1c023621836c71fd6ed49bf06a63a4203987b3595f13c043fc5b4cd  /w/build-versions" | sha256sum -c -
  node scripts/native-inventory-rust-notices.mjs --manifest src-tauri/Cargo.toml --target x86_64-alpine-linux-musl --output /w/temp/alpine.txt
  cmp /w/temp/alpine.txt "$APCY_RUST_NOTICES"
  tar -xzf /w/cli/cli.tgz -C /w/cli
  ln -s /w/cli/package/cli.linux-x64-musl.node node_modules/@tauri-apps/cli/cli.linux-x64-musl.node
  node node_modules/@tauri-apps/cli/tauri.js build --no-bundle -- --locked --offline
  sh scripts/alpine-astra/pack.sh
  mkdir /w/extracted
  (cd /w/extracted && /w/Practice.AppImage --appimage-extract >/dev/null)
  node scripts/alpine-astra/scan.mjs'
bash "$D/src/app/scripts/alpine-astra/matrix.sh" ubuntu debian fedora alpine
