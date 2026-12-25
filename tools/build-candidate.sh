#!/usr/bin/env bash
# Prepare an isolated web build and the matching offline test fixtures.
set -euo pipefail
repo=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
base=$(realpath -m "${1:?usage: build-candidate.sh NEW_DIRECTORY PRINT_PROOFS [REVISION]}")
proofs=$(realpath "${2:?missing print proofs directory}")
revision=$(git -C "$repo" rev-parse --verify "${3:-HEAD}^{commit}")
case "$base/" in "$repo/"*) echo "Use a new directory outside the repository" >&2; exit 2;; esac
mkdir "$base"
base=$(realpath "$base")
mkdir "$base/src"
printf '%s\n' "$revision" >"$base/index"
git -C "$repo" archive "$revision" | tar -xf - -C "$base/src"
cd "$base/src"
# Reproduce only the page and key inventories required by the legacy council.
for n in {1..5}; do
  mkdir -p "build/exam-$n/pdf"
  cp "$proofs/exam-$n/pdf-a4/"{pages.json,key.csv} "build/exam-$n/pdf/"
done
uv sync --locked --offline
uv run --locked --offline python -m apcy.stage_plans --output "$base/plans"
mkdir "$base/packages"
uv run --locked --offline python -m apcy.release "$PWD" exam-{1..5} --output "$base/packages"
cd app
# Keep dependencies inside the archive. The bundler records relative module paths.
npm exec --offline --yes --package=pnpm@12.29.0 -- pnpm install --offline --frozen-lockfile
node scripts/gen.mjs
APCY_COMMIT=$(git -C "$repo" log -1 --format='%ct %H' "$revision") APCY_BUILD_OUT="$base/dist" node scripts/build.mjs --release
node scripts/check-no-python.mjs "$base/dist"
node scripts/candidate-manifest.mjs "$base/dist" "$base/plans" >"$base/candidate.tmp"
mv "$base/candidate.tmp" "$base/candidate.json"
mkdir -p "$base/test-plan/exam-1"
cp "$base/candidate.json" "$base/test-plan/"
cp "$base/packages/exam-1/package.json" "$base/test-plan/exam-1/"
node --input-type=module -e "import {pilotRoutes} from './e2e/support/sat-pilot-ledger.ts'; console.log(JSON.stringify(pilotRoutes('sat-1')))" >"$base/test-plan/routes.json"
sha256sum "$base/candidate.json"
