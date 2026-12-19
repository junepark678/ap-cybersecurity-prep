#!/bin/sh
# Runs inside the web-stage image (#132). Mounts: /src (source export, rw),
# /pnpm-store, /root/.cache/pnpm, /out.
#   MODE=fetch  networked: fill the pnpm store and pnpm's record that the
#               lockfile passed its registry check (an offline install needs both)
#   MODE=build  offline: both web bundles and the icons, with their hashes
set -eu
: "${MODE:=build}"
node --version; pnpm --version
cd /src/app
if [ "$MODE" = fetch ]; then
  pnpm install --frozen-lockfile --store-dir /pnpm-store
  rm -rf node_modules
  exit 0
fi
pnpm install --offline --frozen-lockfile --store-dir /pnpm-store
pnpm build
node scripts/check-desktop-config.mjs
pnpm exec tauri icon src/assets/own/app-icon.svg --output src-tauri/icons
rm -rf /out/dist-dev /out/dist-release /out/icons
cp -a dist /out/dist-dev
cp -a src-tauri/icons /out/icons
rm -rf dist
pnpm build:release
node scripts/check-release-content.mjs
cp -a dist /out/dist-release
rm -rf dist node_modules src-tauri/icons
( cd /out && find dist-dev dist-release icons -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum ) > /out/SHA256SUMS
echo "web stage: $(wc -l < /out/SHA256SUMS) files hashed"
