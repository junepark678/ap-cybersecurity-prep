# BC-2 calculator path check

This opt-in Playwright check reads the active `calculator_path` steps from the
BC-2 MCQ and FRQ item YAML files and enters their authored expressions through
the standalone graphing calculator's public controls. It pins expected visible
scalar values and point coordinates by item step, including the q10 plot's zero
crossing. The suite is offline and does not change the app or the Playwright
configuration.

From `app/`, run the focused Chromium file project with:

```sh
APCY_BC_PATHS=1 node_modules/.bin/playwright test --config playwright.config.ts e2e/bc-paths.spec.ts --project chromium-file
```

Each source step is annotated in the Playwright report by item and step id.
