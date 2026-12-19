#!/bin/sh
# Runs inside the web-stage image (#132). Mounts: /src (source export, rw),
# /pnpm-store, /root/.cache/pnpm, /out.
# MODE=ids emits the checked release selection for the host's locked compiler.
set -eu
: "${MODE:=build}"
node --version; pnpm --version
cd /src/app
pnpm install --offline --frozen-lockfile --store-dir /pnpm-store
if [ "$MODE" = ids ]; then
  node scripts/released.ts --ids > /out/released-ids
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
node scripts/desktop-alpine/build-release.mjs
node scripts/check-release-content.mjs
node scripts/check-no-python.mjs
node scripts/desktop-alpine/release-data.mjs /compiled /out/release-data.json
cp -a dist /out/dist-release
rm -rf dist node_modules src-tauri/icons
( cd /out && find dist-dev dist-release icons -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum && sha256sum release-data.json ) > /out/SHA256SUMS
echo "web stage: $(wc -l < /out/SHA256SUMS) files hashed"
