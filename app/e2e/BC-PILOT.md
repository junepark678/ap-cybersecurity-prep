# BC-1 qualification pilot

This opt-in harness builds the current `bc-1` item plan with the real `apcy blueprint bc items plan` and `apcy compile-plan` commands into a fresh directory under `TMPDIR`. `buildApp` installs that compiled plan through the normal plan catalogue builder. `QUALIFICATION-ONLY.json` records the source revision and plan, manifest, and build hashes. No authored or compiled BC material is written into the app tree.

From `app/`, with the repository's offline Python and pnpm caches available:

```sh
export TMPDIR="$HOME/.cache/apcy-bc-pilot/tmp"
export PLAYWRIGHT_BROWSERS_PATH="$HOME/.cache/apcy-487-proof/pw-browsers"
mkdir -p "$TMPDIR" "$HOME/.cache/apcy-bc-pilot/e2e"
npx --offline -y pnpm@12.29.0 gen
UV_BIN="${UV_BIN:-uv}" node scripts/build-qualification.mjs --bc-pilot
```

Use the exact `dist` directory printed by the build:

```sh
export APCY_E2E_DIST="/absolute/path/printed/by/the/build/dist"
export APCY_E2E_OUT="$HOME/.cache/apcy-bc-pilot/e2e"
npx --offline -y pnpm@12.29.0 exec playwright test \
  -c playwright.bc-pilot.config.ts e2e/bc-pilot.pw.ts --workers=2
```

The proof covers all 48 prompts, late answer-script loading, 11/42 keyed responses, 27/54 and 26/54 rubric points, and their 38.1% and 37.2% practice composites after reload. Playwright's simulated clock advances the real BC-1 timers in order (62, 38, 30 and 60 minutes), the 10-minute break, sleep/resume, and return after reload. These are simulated minutes, not elapsed wall-clock sitting time. Chromium and WebKit are run with no skips in the opt-in negative-seed check; that check is expected to fail at the deliberately false `12/42` assertion:

```sh
APCY_BC_NEGATIVE_SEED=1 APCY_E2E_OUT="$HOME/.cache/apcy-bc-pilot/e2e-negative" \
npx --offline -y pnpm@12.29.0 exec playwright test \
  -c playwright.bc-pilot.config.ts e2e/bc-pilot.pw.ts \
  --grep 'opt-in negative seed' --workers=2
```

Keep the build manifest and Playwright JSON reports with qualification logs. This is browser evidence for the installed BC-1 plan; calculator numeric paths, native shell, and screen versus paper checks remain separate.

## Recorded run

The recorded offline build used revision `507ab531104309304a8b1f94d8f8ef784adb3191`. Its BC-1 source plan SHA-256 is `25f0057807e3c0a8851cdc971c6de89347912684817f75d82f5c16aaa038d9d5`; the compiled manifest hash is `b534de3b4174e4b1dbdf7ebb3da634a727f14ffe1d8e24f135fadacd636c092d`. SHA-256 of `QUALIFICATION-ONLY.json` is `a53408d33725bcd7cbde7169c28e1a94a49f4dc06c4ea946d0a728f233b21860`.

Build and run logs are kept outside the checkout at `$HOME/.cache/apcy-bc-pilot/{build.log,e2e.log,negative.log}`. Their SHA-256 values, in that order, are `6cd214a194d3cc04ac1e2a7105e803cf3d19db68b562ff44f0944784a4a9f2d0`, `cf6a2dd29df61a3994f05f568f220cabd12e4b50699ccf0a0834a031dde175b3`, and `c7755960c0bee3f80ba90b134c08bf445e645819270169b3ba9fcf3ecd574d0a`. The positive browser run passed 4 checks and skipped only the opt-in negative seed; the negative run executed in Chromium and WebKit with no skips and failed both at the deliberate keyed tally assertion.
