# Static development app

This folder builds a static browser app from the committed fixture packages. Run `pnpm install --frozen-lockfile`, `pnpm gen`, `pnpm build`, then open `dist/index.html` directly in Chromium. Home lists the 8 and 60 question development fixtures; Choose and Setup start a sitting of Section I in the exam frame.

`pnpm build:release` builds the release variant. It fails before writing anything unless every type role resolves to a vendored WOFF2 face whose bytes match `src/assets/fonts/fonts.json` (ADR 0002 section 6). It also leaves out the gallery and the development fixtures. `APCY_BUILD_OUT=<dir>` writes either build somewhere other than `dist/`.

## Tokens, fonts, icons and primitives (#73)

- `src/styles/tokens.ts` lists every colour, type role, size and spacing token, each with the requirement, decision or ruling it comes from. `pnpm gen` writes `src/styles/tokens.css` from it. `src/styles/tokens.test.ts` checks every id against `specs/ui` and every measured value against its tolerance.
- `src/assets/fonts/` holds the vendored faces; see its README. `src/styles/fonts.css` is generated from the manifest. `node scripts/vendor-fonts.mjs --css` rewrites it.
- `src/assets/own/` holds our own SVG icons, each with a one-line function note; see its README. `pnpm gen` checks them and writes `src/assets/generated/icons.ts`, which is not committed.
- `src/components/` holds the shared primitives: pill, text, tool and icon buttons; checkbox; R2 separator; popover; dropdown menu; and modal dialog with scrim and focus trap. The focus ring is in `src/styles/base.css`.
- A development build also writes `dist/gallery.html`. It shows every token, icon and primitive in its default, hover, focus, pressed and disabled states, plus live samples. It uses the same policy as the app and its own text catalogue (`src/text/gallery.ts`), so none of it reaches `app.js`. A release build leaves it out. `e2e/gallery.spec.ts` measures it against the specs and screenshots every section.

## Exam frame (#76)

- `src/screens/frame/` is the fixed frame every in-exam screen sits in: an 84 px header above our dashed rule (DEC-01, R2), a content band that alone scrolls, and a 75 px footer from the top of its rule. `frameModel(state, questions)` reads everything it shows from the engine state; `ExamFrame` draws that model and sends Back and Next to the engine as commands. The content band, the directions panel, the navigator popover, the More menu and an overlay layer are slots for B1.3 to B2.5. Directions, Hide, Annotate, More and the question pill take handlers from those issues and are drawn but inert until then. Reference, Calculator and the device readout are left out (DEC-15, DEC-01).
- `src/shell/` holds the engine context and `useEngineState(selector)` (`hooks.ts`), the 250 ms ticker (`ticker.ts`), and the window session (`session.ts`, see #90 below). The frame draws Section I question and review.
- `e2e/frame.spec.ts` seeds a sitting written by the real engine into storage before load (`e2e/support/sitting.ts`), freezes the page clock and opens it with Resume on Home. It asserts the frame geometry at 1909×951 and 1920×1080 at device scale 1, the layout at every required and layout viewport, the fixed bands over a scrolling 3000 px block, Back and Next through the engine, the Tab order and focus ring, and a 40-character name.

## Home, Setup and Resume (#90)

- The app opens on Home and never reopens an attempt by itself ([decision](../docs/decisions/practice-and-results.md)). Home lists unfinished attempts (latest first, with Resume), one card per exam in catalogue order with its status (not started, in progress, completed), each exam's finished attempts (Results), and saved records that cannot be opened (unreadable, made with a changed exam, or for an exam that is not installed), which offer Delete only. Every readable attempt can be exported, after a privacy warning, and deleted, after an acknowledgment. An attempt file is imported through a file input; a file that would replace a saved attempt asks first. Cards are titled "Practice Exam 1" to "Practice Exam 5" by exam id (`formTitle` in `src/content/exam-catalogue.ts`); other packages keep their own titles.
- `src/screens/home/model.ts` builds what Home shows from the storage binding's entries. The time an unfinished row shows comes from restoring its snapshot into a scratch engine at the current clock, so it is the time Resume will give. Home shows no score.
- `src/screens/setup/` asks for a nonblank name (trimmed, never kept between visits), timing (standard, time and a half, untimed) and practice mode, and turns them into engine options with `practiceOptions`. Below 1280×768, including when the window is zoomed, it says the exam may not fit. If saving is unavailable, Home and Setup say so and the sitting runs in memory.
- `src/shell/session.ts` owns the window: one engine, its storage binding, the question packages it has loaded, save status, and where focus returns on Home. Results load the exam's answers and release them on leaving.
- `src/shell/root.tsx` chooses the screen by engine phase (`Screens`). Home and Setup are drawn there; Section I question and review use the frame. Section intro, break, Section II, finished and results use a plain stand-in (`src/screens/interim/`) with the one control the engine needs, until their own issues replace it in that switch. A superseded window shows `src/screens/window/ReadOnlyNotice` over whatever screen is open, with Continue here.
- There is no fullscreen control. ADR 0002 section 13 makes it optional, and Escape leaves fullscreen before a dialog can see it, so a student who presses Escape to close a dialog would also lose fullscreen.
- `e2e/home.spec.ts` drives all of this in both browsers, with screenshots of Home in each status, Setup (also at the 1024×640 CSS viewport a 125% zoom leaves), the storage notice, the read-only notice, the problem records and both dialogs. The frame has no Exit control yet (More menu, B2.5), so the tests reach Home by reload or with records the real engine wrote.

## Content blocks (#77)

- `src/render/` draws every block kind of `schemas/blocks.schema.json` (paragraph, list, code and terminal, log, table, figure, message, excerpt, and inline emphasis and code chips) through one component, `<Blocks blocks scope exam variant>`. Stems, options, stimuli, directions, Section II sources and prompts, explanations and model responses all use it. `pnpm gen` writes the block types and `BLOCK_KINDS` from the schema into `src/content/generated/blocks.ts`. The planner and renderer tables are keyed by those kinds, so a kind added to the schema stops type-checking until it has a renderer. `plan.test.ts` and `Blocks.test.ts` fail on it at run time too.
- Text offsets (`plan.ts`, `dom-contract.ts`): each scope's text is its runs joined in document order, and offsets count its UTF-16 code units. Each run is one element holding one text node, marked `data-apcy-o="<start>"`. Each block carries `data-apcy-block="<path>"` and each scope `data-apcy-scope="<id>"`. Offsets depend only on the content. Row numbers, the colon after a message header name and figure images are drawn by CSS or are not text, so they are never selected, copied or counted (DEC-41). `dom-contract.ts` is the only part of `render/` the annotations module may import. It maps a DOM range to offsets and back.
- Untrusted text: every package string is a child string, so markup stays literal and nothing in it runs. Figures are `<img>` elements on a checked relative URL, `exams/<exam>/figures/<name>.svg` (ADR 0001 section 4). An SVG drawn this way can neither run script nor fetch anything. A path the schemas would refuse gets no image, only its alternative text.
- Wrapping: prose, code and log lines wrap inside the pane, and a log row number stays on its row's first visual line. Only a table wider than its pane scrolls, inside its own focusable box, with row numbers pinned at the left. Type roles follow UI-TYPE-02 to UI-TYPE-04, DEC-05, DEC-06 and DEC-41. The few sizes the specs leave open are tokens marked `own` in `src/styles/tokens.ts`.
- A development build also writes `dist/gallery-blocks.html`. It loads fx-full and fx-mini through the app's loader and draws every block list in the 664 px column, in a half-width pane or in a 200 px frame. It also offers untrusted text samples, and its selection readout shows what the DOM contract reports for the current selection. `e2e/blocks.spec.ts` uses it in Chromium and WebKit. A release build leaves it out.

Question and answer payloads are emitted as separate classic scripts. Answers are plainly readable in `dist/exams/*.answers.js`; they are loaded only when a future results view requests them and are not secret.

## Browser tests

`pnpm build`, then `pnpm exec playwright test` runs the three projects of ADR 0002 section 7 against `dist/`: `chromium-http` and `webkit-http` run the whole suite over a static server on a free loopback port, and `chromium-file` runs only the eight specs tagged `@file`, from a copy of `dist/` in a directory whose name has a space and a non-ASCII character, with every non-`file:` request aborted and recorded. Install the browsers once with `pnpm exec playwright install chromium webkit` (Playwright 1.66.0).

Output (traces, screenshots, the HTML and JSON reports, the requirement-coverage report) goes to `$APCY_E2E_OUT`, by default a fresh directory under the system temp directory; nothing is written into the repository. After a run, `APCY_E2E_OUT=<dir> node e2e/write-coverage.mjs` writes `requirement-coverage.json` and `node e2e/summarize.mjs` writes `summary.md`.

What the suite covers today, and what it does not:

- Checks 3, 4 and 6 choose an exam on Home and observe which questions and answers scripts load. Check 7 drives the loader, engine and [storage adapter](../docs/app/storage.md) through a test-only script, including blocked storage, two windows, reload and a file round-trip. Use `pnpm exec playwright test --trace on` to retain successful traces. The font check loads every vendored face by its relative URL from both `index.html` and `gallery.html`. It checks that each stylesheet source is a relative WOFF2 URL with no `local()`, and that no font request leaves `fonts/`.
- `expectBox`, `expectStyle`, `expectPixel` and `checkRequirement` read the certified specs in `specs/ui`. `APCY_REQUIREMENTS_DIR` names another directory; the self-tests use synthetic fixtures under `e2e/fixtures/`. `expectBox` also takes px-wh records ([width, height]). `expectStyle` and `expectPixel` compare hex-rgb records per channel. `checkRequirement` records a check of a requirement, a decision (`DEC-nn`) or a ruling (`R2`) that has no single value. Each helper fails if the id is not defined. Gallery tests carry their ids as tags. The helpers and report apply numeric or string overrides from `decisions.md` in that directory. Use a fenced YAML list as below. Each id must exist in the requirements and may be overridden once.

~~~yaml requirements
- {decision: DEC-01, id: FIXTURE-BOX, property: width, value: 104, tolerance: 2}
~~~

- Playwright's WebKit is not desktop evidence. The Tauri desktop smoke is B0.7.

Seeded failures: `APCY_E2E_SEED_FAILURE=<project>` makes the named project fail (the workflow offers it as a manual input), and `APCY_E2E_SEED_NINTH=1` registers a ninth, untagged spec that `chromium-file` must not run (checked by `scripts/e2e-projects.test.ts`).
