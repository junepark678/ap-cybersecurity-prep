# BC-1 qualification pilot

This opt-in harness builds the current `bc-1` item plan with the real `apcy blueprint bc items plan` and `apcy compile-plan` commands into a fresh directory under the system temporary directory. `buildApp` installs that single compiled plan through `readCompiledPlan` and the normal plan catalogue builder. The resulting `QUALIFICATION-ONLY.json` records the source revision and plan, manifest, and build hashes. No authored or compiled BC material is written into the app tree.

From `app/`, with the repository's offline Python and pnpm caches available:

```sh
npx --offline -y pnpm@12.29.0 gen
UV_BIN=/home/june/.local/bin/uv node scripts/build-qualification.mjs --bc-pilot
```

The build prints its external `dist` path. Run the isolated Chromium and WebKit proof against that exact directory:

```sh
APCY_E2E_DIST=/tmp/apcy-qualification-only-XXXXXX/dist \
APCY_E2E_OUT=/home/june/.cache/apcy-bc-pilot/e2e \
PLAYWRIGHT_BROWSERS_PATH=/home/june/.cache/apcy-487-proof/pw-browsers \
npx --offline -y pnpm@12.29.0 exec playwright test -c playwright.bc-pilot.config.ts e2e/bc-pilot.pw.ts --workers=2
```

The tests use the real built catalogue and assets over the existing offline static server. The separate clock case advances Playwright's simulated clock through the first section's 62-minute elapsed transition into Section 2; it is explicitly not a wall-clock sitting. This harness is developer evidence for the browser flow; final acceptance, calculator keystrokes, desktop and speech, and screen versus paper checks remain separate.
