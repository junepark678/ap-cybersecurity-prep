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

## Content blocks (#77)

- `src/render/` draws every block kind of `schemas/blocks.schema.json` (paragraph, list, code and terminal, log, table, figure, message, excerpt, and inline emphasis and code chips) through one component, `<Blocks blocks scope exam variant>`. Stems, options, stimuli, directions, Section II sources and prompts, explanations and model responses all use it. `pnpm gen` writes the block types and `BLOCK_KINDS` from the schema into `src/content/generated/blocks.ts`. The planner and renderer tables are keyed by those kinds, so a kind added to the schema stops type-checking until it has a renderer. `plan.test.ts` and `Blocks.test.ts` fail on it at run time too.
- Text offsets (`plan.ts`, `dom-contract.ts`): each scope's text is its runs joined in document order, and offsets count its UTF-16 code units. Each run is one element holding one text node, marked `data-apcy-o="<start>"`. Each block carries `data-apcy-block="<path>"` and each scope `data-apcy-scope="<id>"`. Offsets depend only on the content. Row numbers, the colon after a message header name and figure images are drawn by CSS or are not text, so they are never selected, copied or counted (DEC-41). `dom-contract.ts` is the only part of `render/` the annotations module may import. It maps a DOM range to offsets and back.
- Untrusted text: every package string is a child string, so markup stays literal and nothing in it runs. Figures are `<img>` elements on a checked relative URL, `exams/<exam>/figures/<name>.svg` (ADR 0001 section 4). An SVG drawn this way can neither run script nor fetch anything. A path the schemas would refuse gets no image, only its alternative text.
- Wrapping: prose, code and log lines wrap inside the pane, and a log row number stays on its row's first visual line. Only a table wider than its pane scrolls, inside its own focusable box, with row numbers pinned at the left. Type roles follow UI-TYPE-02 to UI-TYPE-04, DEC-05, DEC-06 and DEC-41. The few sizes the specs leave open are tokens marked `own` in `src/styles/tokens.ts`.
- A development build also writes `dist/gallery-blocks.html`. It loads fx-full and fx-mini through the app's loader and draws every block list in the 664 px column, in a half-width pane or in a 200 px frame. It also offers untrusted text samples, and its selection readout shows what the DOM contract reports for the current selection. `e2e/blocks.spec.ts` uses it in Chromium and WebKit. A release build leaves it out.

## Question view (#78)

- `src/screens/question/` draws the open Section I question in the frame's content band. `QuestionPane` is the question bar (number box, Mark for Review, the Option Eliminator toggle), our dashed bar rule, the stem and the four choices. It draws only its props and fills its container, so the split layout (B1.4) can put it in the right pane. `QuestionScreen` reads `questionModel(state, questions)` from the engine and centres the pane in a 664 px column, or the band less 32 px each side (UI-QCOL-01, DEC-32). Each new question opens at the top of the band (DEC-40).
- The choices are one radio group (`Choices`, drawn by the stateless `ChoiceGroup`). There is one Tab stop, on the selected choice or else on A. Arrow keys, Home and End move focus without changing the answer. Space, Enter or a click chooses. Choosing the selected choice clears it (DEC-33). The engine stores each change (`choiceCommand`), and the storage binding saves it, so the answer survives Next, Back and a reload. Selected is a 2 px inside border and a filled badge in `#006abd`, with box, badge and text in the same places. Hover is `#f5f5f5` and pressed is `#eeeeee` (DEC-34).
- For UI-QCOL-03 and UI-QCOL-04, measure the 19 px and 21 px gaps from the first and last line boxes. The line box gives a stable edge across text with different ascenders, descenders and inline code. Visible ink can sit several pixels inside it.
- Mark for Review toggles `setMarked` through the engine. Its navigator and review states belong to B2.2 and B1.5. The eliminator toggle shows the engine's mode but has no handler until B2.2. A question's inline stimulus, and for now a set's shared stimulus, is stacked above the stem until B1.4 draws the split layout.
- `e2e/question.spec.ts` asserts the measured and decided geometry at 1909×951, the states, the radio semantics, persistence and long content. It takes the state screenshots at the three required viewports.

Question and answer payloads are emitted as separate classic scripts. Answers are plainly readable in `dist/exams/*.answers.js`; they are loaded only when a future results view requests them and are not secret.

## Question navigator and review page (#80)

- `src/screens/navigator/` draws the question navigator in the frame's popover slot and the Section I review page (S4) in its content band, both from `navigatorModel(state, questions)`. The grid is shared: ten 29 px cells a row, blank cells dashed, answered cells filled, marked cells with our corner triangle and the open question with our marker and an underline (DEC-42, DEC-43, DEC-45). The navigator is a labelled dialog. Its grid is one Tab stop with arrow, Home and End keys. A cell jumps through `goToQuestion`, Go to Review Page through `openReview`, and Close, Escape, the pill or a consumed outside press dismiss it to the pill.
- On the review page the frame draws Next only where the practice options allow an early end (Practice mode, or untimed; DEC-25). It sends an unconfirmed `endSection`, which the engine refuses until the confirmation dialog of B3.3 supplies the acknowledgment. A strict timed sitting has no review Next.
- `e2e/navigator.spec.ts` seeds scripted sittings (answers, marks, an open question) and asserts the grid, cell states without colour, the popup and card geometry, dismissal, keyboard operation and the review flow against `specs/ui`.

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
