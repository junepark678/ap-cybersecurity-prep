# BC-1 qualification pilot

This opt-in harness builds the current `bc-1` item plan with the real `apcy blueprint bc items plan` and `apcy compile-plan` commands into a fresh directory under `TMPDIR`. `buildApp` installs that compiled plan through the normal plan catalogue builder. `QUALIFICATION-ONLY.json` records the source revision, compiled plan hash and manifest hash. No authored or compiled BC material is written into the app tree.

Use the offline Python and pnpm caches from `app/`. For WebKit setup see the [runner notes](../../docs/app/webkit-runner.md).

```sh
export TMPDIR="$HOME/.cache/apcy-bc-pilot/tmp"
mkdir -p "$TMPDIR" "$HOME/.cache/apcy-bc-pilot/e2e"
npx --offline -y pnpm@12.29.0 gen
UV_BIN="${UV_BIN:-uv}" node scripts/build-qualification.mjs --bc-pilot
```

Copy the exact output path into `APCY_E2E_DIST` before running the browser tests.

```sh
export APCY_E2E_DIST="/absolute/path/printed/by/the/build/dist"
export APCY_E2E_OUT="$HOME/.cache/apcy-bc-pilot/e2e"
npx --offline -y pnpm@12.29.0 exec playwright test \
  -c playwright.bc-pilot.config.ts e2e/bc-pilot.pw.ts --workers=2
```

The proof covers all 48 prompts, late answer-script loading, 11/42 keyed responses, 27/54 and 26/54 rubric points, and their 38.1% and 37.2% practice composites after reload. Playwright's simulated clock advances the real BC-1 timers in order (62, 38, 30 and 60 minutes), the 10-minute break, sleep/resume, and return after reload. The elapsed minutes come from the simulated clock. The following command changes just the expected keyed tally in the full sitting. Both engines must fail on the false `12/42` expectation.

```sh
APCY_BC_NEGATIVE_SEED=1 APCY_E2E_OUT="$HOME/.cache/apcy-bc-pilot/e2e-negative" \
npx --offline -y pnpm@12.29.0 exec playwright test \
  -c playwright.bc-pilot.config.ts e2e/bc-pilot.pw.ts \
  --grep 'full sitting' --workers=2
```

Keep the build manifest and Playwright JSON reports with qualification logs. Record calculator readouts, screen-to-paper comparisons and native shell evidence separately.
