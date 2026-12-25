#!/bin/sh
# Runs inside the web-stage image (#132). Mounts: /src (source export, rw),
# /pnpm-store, /root/.cache/pnpm, /out.
# MODE=ids emits the checked release selection for the host's locked compiler.
set -eu
: "${MODE:=build}"
# Each output file is written to a fresh name and then renamed into place, so
# whatever was left at the old name, even a FIFO, is never opened.
tmp=
trap 'rm -f "$tmp"' EXIT
fresh() { tmp=$(mktemp "/out/.$1.XXXXXXXX") && chmod 644 "$tmp"; }
place() { mv -fT "$tmp" "/out/$1"; tmp=; }
node --version; pnpm --version
cd /src/app
pnpm install --offline --frozen-lockfile --store-dir /pnpm-store
if [ "$MODE" = ids ]; then
  fresh released-ids
  node scripts/released.ts --ids > "$tmp"
  place released-ids
  fresh trainer-programs
  node scripts/trainer-packs.mjs --release-programs > "$tmp"
  place trainer-programs
  exit 0
fi
pnpm build
node scripts/check-no-python.mjs
node scripts/check-desktop-config.mjs
pnpm exec tauri icon src/assets/own/app-icon.svg --output src-tauri/icons --png 32,128,256
mv src-tauri/icons/256x256.png src-tauri/icons/128x128@2x.png
rm -rf /out/dist-dev /out/dist-release /out/icons
cp -a dist /out/dist-dev
cp -a src-tauri/icons /out/icons
rm -rf dist
pnpm gen
# On a line of its own, so that a missing file stops the script.
APCY_COMMIT=$(cat /src/COMMIT)
export APCY_COMMIT
node scripts/desktop-alpine/build-release.mjs
node scripts/check-release-content.mjs
node scripts/check-no-python.mjs
fresh release-data.json
node scripts/desktop-alpine/release-data.mjs /compiled "$tmp"
place release-data.json
cp -a dist /out/dist-release
rm -rf dist node_modules src-tauri/icons
fresh SHA256SUMS
( cd /out && find dist-dev dist-release icons -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum && sha256sum release-data.json ) > "$tmp"
place SHA256SUMS
echo "web stage: $(wc -l < /out/SHA256SUMS) files hashed"
