# Static development app

This folder builds a static browser app from the committed fixture packages. Run `pnpm install --frozen-lockfile`, `pnpm gen`, `pnpm build`, then open `dist/index.html` directly in Chromium. The catalogue lists the 8 and 60 question development fixtures. This is a development catalogue and does not yet provide an exam sitting.

`pnpm build:release` builds the release variant. It fails before writing anything unless every type role resolves to a vendored WOFF2 face whose bytes match `src/assets/fonts/fonts.json` (ADR 0002 section 6). It also leaves out the gallery and the development fixtures. `APCY_BUILD_OUT=<dir>` writes either build somewhere other than `dist/`.

## Tokens, fonts, icons and primitives (#73)

- `src/styles/tokens.ts` lists every colour, type role, size and spacing token, each with the requirement, decision or ruling it comes from. `pnpm gen` writes `src/styles/tokens.css` from it. `src/styles/tokens.test.ts` checks every id against `specs/ui` and every measured value against its tolerance.
- `src/assets/fonts/` holds the vendored faces; see its README. `src/styles/fonts.css` is generated from the manifest. `node scripts/vendor-fonts.mjs --css` rewrites it.
- `src/assets/own/` holds our own SVG icons, each with a one-line function note; see its README. `pnpm gen` checks them and writes `src/assets/generated/icons.ts`, which is not committed.
- `src/components/` holds the shared primitives: pill, text, tool and icon buttons; checkbox; R2 separator; popover; dropdown menu; and modal dialog with scrim and focus trap. The focus ring is in `src/styles/base.css`.
- A development build also writes `dist/gallery.html`. It shows every token, icon and primitive in its default, hover, focus, pressed and disabled states, plus live samples. It uses the same policy as the app and its own text catalogue (`src/text/gallery.ts`), so none of it reaches `app.js`. A release build leaves it out. `e2e/gallery.spec.ts` measures it against the specs and screenshots every section.

## Exam frame (#76)

- `src/screens/frame/` is the fixed frame every in-exam screen sits in: an 84 px header above our dashed rule (DEC-01, R2), a content band that alone scrolls, and a 75 px footer from the top of its rule. `frameModel(state, questions)` reads everything it shows from the engine state; `ExamFrame` draws that model and sends Back and Next to the engine as commands. The content band, the directions panel, the navigator popover, the More menu and an overlay layer are slots for B1.3 to B2.5. Directions, Hide, Annotate, More and the question pill take handlers from those issues and are drawn but inert until then. Reference, Calculator and the device readout are left out (DEC-15, DEC-01).
- `src/shell/` holds the engine context and `useEngineState(selector)` (`hooks.ts`), the 250 ms ticker (`ticker.ts`), and `openSitting` (`session.ts`). On load the shell reopens the stored Section I sitting that observed the clock last, if its exam is in the catalogue, and draws it in the frame; otherwise the catalogue screen stays. This stands in until B3.2 builds home and Resume. No other phase is drawn yet.
- `e2e/frame.spec.ts` seeds a sitting written by the real engine into storage before load (`e2e/support/sitting.ts`) and freezes the page clock. It asserts the frame geometry at 1909×951 and 1920×1080 at device scale 1, the layout at every required and layout viewport, the fixed bands over a scrolling 3000 px block, Back and Next through the engine, the Tab order and focus ring, and a 40-character name.

## More menu (#86)

- `src/screens/more/` fills the frame's More slot and overlay. `useMoreTools()` returns the button state, the dropdown and the open view; the shell passes them to `ExamFrame` and calls nothing else. The five rows are Help, Shortcuts, Assistive Technology, Unscheduled Break and Exit the Exam (UI-MORE-02, DEC-16). The dropdown's right edge sits 30 px inside the window (UI-MORE-03). Up, Down, Home and End move between rows. Escape, Tab, a press outside or focus landing elsewhere closes it. Help, Shortcuts and Assistive Technology are scrollable views that return focus to More (DEC-17). Help ends with the licence notices of `dist/THIRD-PARTY-LICENSES.txt`, and `more.test.ts` fails if the two lists drift apart. Shortcuts is a static copy of the keymap (`keymap.ts`) until B2.6 supplies it. The Line Reader switch only sets the preference; the line reader's own issue draws it.
- Unscheduled Break and Exit the Exam open confirmations whose confirm button waits for a fresh tick (DEC-27, DEC-28). In Untimed the wording leaves out lost time. The break view (`UnscheduledBreak`) covers the frame, which stays mounted and inert underneath, so Resume Testing returns to the same question or review page with its scroll and focus on More. A change of screen, such as a deadline passing, closes the menu and every view. The scheduled break and completion are drawn by a focused placeholder until B3.3 and B3.6.
- Exit sends `exitToHome`; the shell closes the sitting and shows the catalogue with a Resume button for it, a stand-in for B3.2's home. Resume reopens the stored record and the engine reconciles the clock first (B3.1: the clock runs while away). A page reload still reopens the latest stored sitting directly, as in #76.
- `e2e/more.spec.ts` drives all of this through real clicks and keys with the page clock fixed and moved by hand. It measures the menu, dialog and break view against specs/ui and saves the screenshots `menu`, `help-view`, `shortcuts-view`, `assistive-view`, `unscheduled-break-dialog`, `unscheduled-break-view`, `unscheduled-break-view-untimed`, `time-up-during-break`, `exit-dialog` and `home-after-exit`.

Question and answer payloads are emitted as separate classic scripts. Answers are plainly readable in `dist/exams/*.answers.js`; they are loaded only when a future results view requests them and are not secret.

## Browser tests

`pnpm build`, then `pnpm exec playwright test` runs the three projects of ADR 0002 section 7 against `dist/`: `chromium-http` and `webkit-http` run the whole suite over a static server on a free loopback port, and `chromium-file` runs only the eight specs tagged `@file`, from a copy of `dist/` in a directory whose name has a space and a non-ASCII character, with every non-`file:` request aborted and recorded. Install the browsers once with `pnpm exec playwright install chromium webkit` (Playwright 1.66.0).

Output (traces, screenshots, the HTML and JSON reports, the requirement-coverage report) goes to `$APCY_E2E_OUT`, by default a fresh directory under the system temp directory; nothing is written into the repository. After a run, `APCY_E2E_OUT=<dir> node e2e/write-coverage.mjs` writes `requirement-coverage.json` and `node e2e/summarize.mjs` writes `summary.md`.

What the suite covers today, and what it does not:

- The eight file-mode checks run against the real built app, but three exercise only what is built. The app has no exam-selection screen, results view or storage adapter, so questions are loaded by a script tag the test injects (the built payload, not the app's loader), "answers are not loaded before results" asserts that nothing in the current app requests answers, and the storage round-trip tests the browser's `localStorage` rather than the app's own persistence. The font check loads every vendored face by its relative URL from both `index.html` and `gallery.html`. It checks that each stylesheet source is a relative WOFF2 URL with no `local()`, and that no font request leaves `fonts/`.
- `expectBox`, `expectStyle`, `expectPixel` and `checkRequirement` read the certified specs in `specs/ui`. `APCY_REQUIREMENTS_DIR` names another directory; the self-tests use synthetic fixtures under `e2e/fixtures/`. `expectBox` also takes px-wh records ([width, height]). `expectStyle` and `expectPixel` compare hex-rgb records per channel. `checkRequirement` records a check of a requirement, a decision (`DEC-nn`) or a ruling (`R2`) that has no single value. Each helper fails if the id is not defined. Gallery tests carry their ids as tags. The helpers and report apply numeric or string overrides from `decisions.md` in that directory. Use a fenced YAML list as below. Each id must exist in the requirements and may be overridden once.

~~~yaml requirements
- {decision: DEC-01, id: FIXTURE-BOX, property: width, value: 104, tolerance: 2}
~~~

- Playwright's WebKit is not desktop evidence. The Tauri desktop smoke is B0.7.

Seeded failures: `APCY_E2E_SEED_FAILURE=<project>` makes the named project fail (the workflow offers it as a manual input), and `APCY_E2E_SEED_NINTH=1` registers a ninth, untagged spec that `chromium-file` must not run (checked by `scripts/e2e-projects.test.ts`).
