# BC-2 calculator path check

This opt-in Playwright check reads the active `calculator_path` steps from the
BC-2 MCQ and FRQ item YAML files and enters their authored expressions through
the standalone graphing calculator's public controls. It checks scalar readouts,
root and intersection coordinates, and that plotted paths render. The suite is
offline and does not change the app or the Playwright configuration.

From `app/`, run the focused Chromium file project with:

```sh
APCY_BC_PATHS=1 pnpm exec playwright test --config playwright.config.ts e2e/bc-paths.pw.ts --project chromium-file
```

The file project uses the existing local build and blocks external requests.
Each source step is annotated in the Playwright report by item and step id.
