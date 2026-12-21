# BC-2 calculator path check

This opt-in Playwright check reads active `calculator_path` steps from the BC-2
MCQ and FRQ item YAML files and enters their authored expressions through the
standalone graphing calculator's public controls. It pins visible scalar values
and point coordinates by item step. Root and intersection steps also constrain
the reported point to the authored interval and use calculator readouts at both
ends to confirm a sign change (or endpoint zero). Plot steps check the zero's
position and the expression's opposite signs on either side. Any authored plot
window is applied in the calculator and checked in its visible bounds summary.
UI readouts are compared at the precision they display; numerical ADR tolerance
coverage belongs to the separate Vitest suite. The suite is offline and does
not change the app or the Playwright configuration.

From `app/`, run the focused Chromium file project with:

```sh
APCY_BC_PATHS=1 node_modules/.bin/playwright test e2e/bc-paths.spec.ts --project chromium-file
```

Each source step is annotated in the Playwright report by item and step id.
