# Offline regression commands

Run from the repository root on the clean tested revision. Set `OUT` to a new absolute directory outside the checkout for each run. The commands assume Bash, `uv sync --locked --offline` has completed, `app/node_modules` is populated, reviewed A4 page references are already in `build`, and the offline images `localhost/apcy-pdf` and `localhost/apcy-rc1-e2e:1` are prepared. They do not cover the primary Linux, print, or release browser suites.

```bash
set -euo pipefail
test "$(git rev-parse HEAD)" = 7ef8eb5399d71746cd1a052c64b32c868e9567c5
test -z "$(git status --porcelain)"
test -n "${OUT:-}"
[[ "$OUT" = /* && ! -e "$OUT" ]]
mkdir -p "$OUT"
```

### App and desktop checks

```bash
cd app
offline_pnpm() { npm exec --offline --yes --package=pnpm@12.29.0 -- pnpm "$@"; }
node scripts/keymap.mjs --check
offline_pnpm gen
offline_pnpm lint
offline_pnpm type-check
node --test scripts/check-release-content.test.mjs scripts/candidate-manifest.test.mjs scripts/integrated-results.test.mjs
node scripts/build.mjs
node scripts/check-no-python.mjs
offline_pnpm exec vitest run --maxWorkers=2 --testTimeout=30000
offline_pnpm test:desktop
node --test scripts/desktop-ci/*.test.mjs scripts/release-no-python.test.mjs
node scripts/check-desktop-config.mjs
node scripts/check-no-python.mjs
cd ..
```

### Development Playwright suite

```bash
mkdir "$OUT/dev"
podman run --network=none --rm --ipc=host --pull=never \
  -v "$PWD:/src:ro" -v "$OUT/dev:/proof:rw" \
  -e APCY_E2E_OUT=/proof -e CI=1 -w /src/app \
  localhost/apcy-rc1-e2e:1 node node_modules/@playwright/test/cli.js test --workers=4 \
  > "$OUT/dev.log" 2>&1
tail -4 "$OUT/dev.log"
```

### PDF render checks and separate host release archive test

The container run renders all fixture and plan PDFs, checks their existing builds, writes 150 dpi study images, and runs the PDF tests other than the host environment test.

```bash
mkdir "$OUT/pdf"
podman run --rm --pull=never --network=none \
  -v "$PWD:/src:ro" -v "$OUT/pdf:/out:rw" \
  -e PYTHONPATH=/src/tools:/src/.venv/lib/python3.12/site-packages \
  -e APCY_PDF_PROOFS=/out localhost/apcy-pdf bash -eu -c '
    sed "1c #!/usr/bin/env python" /src/.venv/bin/apcy >/tmp/apcy
    chmod 755 /tmp/apcy
    export PATH=/tmp:$PATH
    for record in exams/fixtures/*/manifest.yaml exams/fixtures/*/plan.json study/manifest.yaml; do
      exam=${record%/*}
      test -f "$record" || continue
      apcy render "$exam" -o "/out/${exam##*/}/pdf"
      apcy render "$exam" -o "/out/${exam##*/}/pdf" --check
    done
    if [[ ! -d /out/study/pdf ]]; then
      apcy render study -o /out/study/pdf
      apcy render study -o /out/study/pdf --check
    fi
    apcy render exams/fixtures/fx-mini --paper letter -o /out/fx-mini/letter
    apcy render exams/fixtures/fx-mini --paper letter -o /out/fx-mini/letter --check
    mkdir -p /out/study/pdf/images
    for pdf in /out/study/pdf/*.pdf; do
      name=${pdf##*/}
      pdftoppm -png -r 150 "$pdf" "/out/study/pdf/images/${name%.pdf}"
    done
    find /out/study/pdf/images -name "*.png" | wc -l
    python -m pytest -p no:cacheprovider -q -rs --tb=short \
      tests/test_pdf.py tests/test_plan_pdf.py tests/test_study_pdf.py tests/test_release_archive.py \
      --deselect=tests/test_release_archive.py::test_pdf_environment
  ' > "$OUT/pdf.log" 2>&1
tail -4 "$OUT/pdf.log"
```

Run the host APCY PDF proofs test separately with the same proof output mounted at the host path. It requires the `fx-full` and `study` proofs produced above.

```bash
APCY_PDF_PROOFS="$OUT/pdf" uv run --locked --offline pytest -q tests/test_release_archive.py::test_pdf_environment
```

### Qualification isolation and BC paths

```bash
mkdir -p "$OUT/mixed"
(
  cd app
  node scripts/build-qualification.mjs >"$OUT/mixed/build.log" 2>&1
  dist=$(sed -n 's/^QUALIFICATION ONLY: //p' "$OUT/mixed/build.log" | tail -1)
  test -d "$dist"
  podman run --network=none --rm --ipc=host --pull=never \
    -v "$PWD:/src/app:ro" -v "$dist:/dist:ro" -v "$OUT/mixed:/proof:rw" \
    -e APCY_SWEEP_QUALIFICATION=1 -e APCY_E2E_DIST=/dist \
    -e APCY_E2E_OUT=/proof -e CI=1 -w /src/app localhost/apcy-rc1-e2e:1 \
    node node_modules/@playwright/test/cli.js test e2e/qualification-isolation.spec.ts --workers=2 \
    > "$OUT/mixed/run.log" 2>&1
  tail -3 "$OUT/mixed/run.log"
)

mkdir "$OUT/bc-paths"
podman run --rm --network=none --ipc=host --pull=never \
  -v "$PWD:/src:ro" -v "$OUT/bc-paths:/proof:rw" \
  -e APCY_BC_PATHS=1 -e APCY_E2E_OUT=/proof -w /src/app \
  localhost/apcy-rc1-e2e:1 node node_modules/@playwright/test/cli.js test \
  e2e/bc-paths.spec.ts --workers=2 > "$OUT/bc-paths.log" 2>&1
tail -4 "$OUT/bc-paths.log"
```

### BC pilot negative seed

Build the qualification pilot, then run seed `0` and seed `1`. Seed `0` must exit successfully. Seed `1` is the intentional negative case and must exit with status `1`. Its log must contain `12/42`.

```bash
(cd app && node scripts/build-qualification.mjs --bc-pilot) > "$OUT/bc-qual.log" 2>&1
pilot_dist=$(sed -n 's/^QUALIFICATION ONLY: //p' "$OUT/bc-qual.log" | tail -1)
test -d "$pilot_dist"
mkdir -p "$OUT/bc-pilot/0" "$OUT/bc-pilot/1"
for seed in 0 1; do
  options=()
  if [[ "$seed" == 1 ]]; then options=(--grep 'full sitting'); fi
  rc=0
  podman run --rm --network=none --ipc=host --pull=never \
    -v "$PWD/app:/src/app:ro" -v "$pilot_dist:/dist:ro" -v "$OUT/bc-pilot/$seed:/proof:rw" \
    -e APCY_E2E_DIST=/dist -e APCY_BC_NEGATIVE_SEED="$seed" \
    -e APCY_E2E_OUT=/proof -w /src/app localhost/apcy-rc1-e2e:1 \
    node node_modules/@playwright/test/cli.js test -c playwright.bc-pilot.config.ts \
    e2e/bc-pilot.pw.ts --workers=2 "${options[@]}" \
    > "$OUT/bc-pilot/$seed.log" 2>&1 || rc=$?
  test "$rc" -eq "$seed"
  tail -4 "$OUT/bc-pilot/$seed.log"
done
grep -q '12/42' "$OUT/bc-pilot/1.log"
```

### Workflow failure controls

Each selected project must fail the deliberate test with the expected diagnostic.

```bash
for project in chromium-http webkit-http; do
  mkdir "$OUT/$project"
  rc=0
  podman run --network=none --rm --ipc=host --pull=never \
    -v "$PWD:/src:ro" -v "$OUT/$project:/proof:rw" \
    -e APCY_E2E_OUT=/proof -e APCY_E2E_SEED_FAILURE="$project" \
    -w /src/app localhost/apcy-rc1-e2e:1 node node_modules/@playwright/test/cli.js test \
    e2e/seeded.spec.ts --project "$project" > "$OUT/$project.log" 2>&1 || rc=$?
  test "$rc" -eq 1
  grep -F "Error: Seeded failure in $project" "$OUT/$project.log"
done
```

### Tauri development smoke

Use the prepared desktop inputs, tools and environment from the
[Linux build](integrated-candidate.md#reproduction). Set a separate
cache path and copy the verified web stage before building the development
image. The target directory is only a compilation cache. The browser
placeholders for the navigation guard correspond to the four blob cases
in the native smoke report.

```bash
seed=$APCY_DESKTOP_CACHE
export APCY_DESKTOP_CACHE="$OUT/tauri-dev-r7"
mkdir "$APCY_DESKTOP_CACHE"
cp -a --reflink=auto "$seed"/{web,src,target} "$APCY_DESKTOP_CACHE/"
test ! -s "$APCY_DESKTOP_CACHE/src/CHANGED"
CONTENTS=dev tools/desktop-linux.sh build
tools/desktop-linux.sh smoke
cat "$(cat "$APCY_DESKTOP_CACHE/smoke/latest")/smoke.log"
```
