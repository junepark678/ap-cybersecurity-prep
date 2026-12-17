# Static development app

This folder builds a static browser app from the committed fixture packages. Run `pnpm install --frozen-lockfile`, `pnpm gen`, `pnpm build`, then open `dist/index.html` directly in Chromium. The catalogue lists the 8 and 60 question development fixtures. This is a development catalogue and does not yet provide an exam sitting.

Question and answer payloads are emitted as separate classic scripts. Answers are plainly readable in `dist/exams/*.answers.js`; they are loaded only when a future results view requests them and are not secret.

## Session engine

`src/engine/` is the UI-free model of a sitting (phases, clocks, answers, responses, snapshots and scoring), `src/storage/` holds the storage adapters and `src/testing/` the fake clock and snapshot fixtures. [`docs/app/session.md`](../docs/app/session.md) lists every state, command, event and snapshot field. No screen uses the engine yet.

## Browser tests

`pnpm build`, then `pnpm exec playwright test` runs the three projects of ADR 0002 section 7 against `dist/`: `chromium-http` and `webkit-http` run the whole suite over a static server on a free loopback port, and `chromium-file` runs only the eight specs tagged `@file`, from a copy of `dist/` in a directory whose name has a space and a non-ASCII character, with every non-`file:` request aborted and recorded. Install the browsers once with `pnpm exec playwright install chromium webkit` (Playwright 1.66.0).

Output (traces, screenshots, the HTML and JSON reports, the requirement-coverage report) goes to `$APCY_E2E_OUT`, by default a fresh directory under the system temp directory; nothing is written into the repository. After a run, `APCY_E2E_OUT=<dir> node e2e/write-coverage.mjs` writes `requirement-coverage.json` and `node e2e/summarize.mjs` writes `summary.md`.

What the suite covers today, and what it does not:

- The eight file-mode checks run against the real built app, but three exercise only what is built. The app has no exam-selection screen, results view or storage adapter, so questions are loaded by a script tag the test injects (the built payload, not the app's loader), "answers are not loaded before results" asserts that nothing in the current app requests answers, and the storage round-trip tests the browser's `localStorage` rather than the app's own persistence. The font check asserts only that no font is requested, because the development build declares no `@font-face` (vendored faces are decided by #73); it reports as skipped with that reason until a face ships.
- `expectBox` and `expectStyle` read `requirements-*.yaml` with a YAML parser, but no requirements directory is wired in: the UI specs are not certified, and the self-tests use synthetic fixtures under `e2e/fixtures/`. Set `APCY_REQUIREMENTS_DIR` to point the helpers (and the coverage report) at a directory. Until then the coverage report lists zero defined requirements. The helpers and report apply numeric or string overrides from `decisions.md` in that directory. Use a fenced YAML list as below. Each id must exist in the requirements and may be overridden once.

~~~yaml requirements
- {decision: DEC-01, id: FIXTURE-BOX, property: width, value: 104, tolerance: 2}
~~~

- Playwright's WebKit is not desktop evidence. The Tauri desktop smoke is B0.7.

Seeded failures: `APCY_E2E_SEED_FAILURE=<project>` makes the named project fail (the workflow offers it as a manual input), and `APCY_E2E_SEED_NINTH=1` registers a ninth, untagged spec that `chromium-file` must not run (checked by `scripts/e2e-projects.test.ts`).
