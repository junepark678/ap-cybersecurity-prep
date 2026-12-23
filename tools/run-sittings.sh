#!/usr/bin/env bash
# Run one isolated browser matrix. Use a different output name for each rerun.
set -euo pipefail
base=$(realpath "${1:?usage: run-sittings.sh CANDIDATE sweep|bc-pilot|sat-pilot [RUN_NAME]}")
kind=${2:?missing suite name}
case "$kind" in sweep|bc-pilot|sat-pilot) ;; *) echo 'Unknown suite' >&2; exit 2;; esac
label=${3:-$kind}
[[ $label =~ ^[A-Za-z0-9_-]+$ ]] || { echo 'Invalid run name' >&2; exit 2; }
rev=$(cat "$base/index")
[[ $rev =~ ^[0-9a-f]{40}$ ]]
mkdir "$base/$label"
podman run --rm --network=none --ipc=host --pull=never \
  -v "$base/src:/src:ro" -v "$base/dist:/dist:ro" -v "$base/packages:/packages:ro" \
  -v "$base/candidate.json:/candidate.json:ro" -v "$base/$label:/proof:rw" \
  -e APCY_E2E_DIST=/dist -e APCY_INTEGRATED=1 -e APCY_INTEGRATED_PACKAGES=/packages \
  -e APCY_INTEGRATED_REVISION="$rev" -e APCY_SAT_REVISION="$rev" \
  -e APCY_CANDIDATE_MANIFEST=/candidate.json -e APCY_E2E_OUT=/proof \
  -w /src/app "${APCY_BROWSER_IMAGE:-localhost/apcy-rc1-e2e:1}" \
  node node_modules/@playwright/test/cli.js test --config="playwright.$kind.config.ts" --workers=2 \
  2>&1 | tee "$base/$label/run.log"
