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

- `src/screens/frame/` is the fixed frame every in-exam screen sits in: an 84 px header above our dashed rule (DEC-01, R2), a content band that alone scrolls, and a 75 px footer from the top of its rule. `frameModel(state, questions)` reads everything it shows from the engine state; `ExamFrame` draws that model and sends Back and Next to the engine as commands. The content band, the directions panel, the navigator popover, the More menu and an overlay layer are slots for B1.3 to B2.5. Directions, Annotate, More and the question pill take handlers from those issues and are drawn but inert until then; the timer and Hide are live (#82). Reference, Calculator and the device readout are left out (DEC-15, DEC-01).
- `src/shell/` holds the engine context and `useEngineState(selector)` (`hooks.ts`), the 250 ms ticker (`ticker.ts`), and `openSitting` (`session.ts`). On load the shell reopens the stored sitting, in either section, that observed the clock last, if its exam is in the catalogue, and draws it in the frame; otherwise the catalogue screen stays. This stands in until B3.2 builds home and Resume. No other phase is drawn yet.
- `e2e/frame.spec.ts` seeds a sitting written by the real engine into storage before load (`e2e/support/sitting.ts`) and freezes the page clock. It asserts the frame geometry at 1909×951 and 1920×1080 at device scale 1, the layout at every required and layout viewport, the fixed bands over a scrolling 3000 px block, Back and Next through the engine, the Tab order and focus ring, and a 40-character name.

## Timer (#82)

- `src/screens/frame/Timer.tsx` is the section timer in the header centre, the same component in both sections. `timerModel` (`timer-model.ts`) reads it from the engine's section state alone: the rounded seconds, the hidden flag, the five-minute flag and whether its notice was dismissed. Hide, Show and Close send `setTimerHidden` and `dismissFiveMinuteNotice` to the engine, so hiding never touches the deadline.
- DEC-22 digits; DEC-23 Hide puts our 16 px clock icon, named "Timer hidden", in the digits' place and the pill reads Show. DEC-24: at 5:00 or less the digits are `#c0213e`, the timer is forced visible and Hide is disabled in place. Once per section a nonmodal notice opens 8 px under the header rule, inside an always-present polite live region, so it is announced once and never takes focus. Close or Ctrl+Alt+T (Cmd+Opt+T) dismisses only the notice (UI-TIMER-22); the dismissal is stored by the engine and survives reload.
- The shell (`src/shell/root.tsx`) listens for the timer shortcut, never behind a modal. When the engine ends a section by its clock, the shell holds the ended frame at red 0:00, inert, under a short message for `TIME_UP_MS` (1.5 s), announces it, then draws the next phase. The Control+comma fallback of DEC-64 is left to B2.6.
- `e2e/timer.spec.ts` drives Playwright's installed clock: it pauses it, sets exact instants and fires the ticker's own `pageshow` path, so 5:01, 5:00 and 4:59 are read at the exact millisecond. It screenshots the normal, hidden, warning-with-notice, warning-dismissed and time-up states in both sections.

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
- Mark for Review toggles `setMarked` through the engine. Its navigator and review states belong to B2.2 and B1.5. The eliminator toggle shows the engine's mode but has no handler until B2.2. A `single` question's inline stimulus is stacked above the stem; a `split` question is drawn by the split layout (#79).
- `e2e/question.spec.ts` asserts the measured and decided geometry at 1909×951, the states, the radio semantics, persistence and long content. It takes the state screenshots at the three required viewports.

## Split layout (#79)

- `src/components/SplitPanes.tsx` is the split layout, shared with the Section II screen (B3.4): a left pane, the divider and a right pane filling their container, each pane scrolling on its own (DEC-40, UI-SPLIT-05). The panes share the width beside the 16 px divider, equal halves at first (DEC-38). The divider is a full-height 2 px `#a9a9a9` rule with a centred 6 × 36 px grip in a 16 px hit area with the column-resize cursor. It is a focusable separator reporting 30 to 70 and its value. A drag moves it live within that range and stores it on release; Left and Right move five points, Home and End reach the limits, and Enter or a double-click resets it (DEC-39). `SplitLayout` is the stateless drawing and `split.ts` the arithmetic, both unit-tested without a DOM. Each pane's scroll element is keyed by what it shows (`leftKey`, `rightKey`): while a key stays the same the element and everything in it stay mounted, and a new key opens a new element at the top. An optional `leftHeader` sits fixed above the left scroll region, for the Section II tab strip.
- `QuestionScreen` draws a question whose `layout` is `split` in it: the stimulus column on the left (for a shared stimulus, our set label naming the questions it serves, then its title and blocks) and the question pane of #78 on the right, each column centred in its pane at the smaller of 664 px and the pane less 32 px each side (DEC-38). The question bar and its rule are only on the right. The stimulus pane is keyed by the stimulus's scope (`stimulus-<set id>` for a set, `q<n>-stimulus` for an inline stimulus), so between the questions of a set it keeps its scroll offset and anything drawn into its text, and leaving the set or reaching another stimulus opens it at the top (DEC-40). The question pane is keyed by the question. The divider position is the engine's `dividerRatio` preference, so it is saved with the sitting, survives a reload and holds for the section; the engine clears it when Section I ends. While a split question is open the frame's content band neither scrolls nor takes a Tab stop (`ExamFrame`'s `panes`); the panes are the scroll regions.
- `e2e/split.spec.ts` asserts the pane proportions, column widths and bar placement (UI-SPLIT-02, UI-SPLIT-03, UI-SPLIT-06, DEC-38) and the divider's size, colours, cursor and separator semantics (UI-SPLIT-04, DEC-39) at 1909×951. It checks independent scrolling and a band and page that never scroll (UI-SPLIT-05, DEC-40), the stimulus kept mounted and scrolled within a set and reset on leaving it (UI-SPLIT-07), dragging, keys and persistence across a reload and the set (DEC-39, DEC-40), and a choice column of at least 420 px at 1280×800 with the divider at rest. At the 70% limit the 1280 px window leaves the question column about 300 px wide; the decided range is kept as DEC-39 sets it. The fixture stimuli fit their panes, so the scroll checks first make a column taller with bottom padding, as `frame.spec.ts` does. Screenshots of set question 1, set question 2 scrolled and the divider at both limits are taken at the three required viewports.

## Directions (#81)

- `src/screens/frame/DirectionsPanel.tsx` fills the frame's directions slot. The panel is 862 × 593 px, 38 px from the left edge, with its top just under the header rule. It has a pointer to the toggle and dims the content band and footer while the header stays above the dim (UI-DIR-01 to UI-DIR-05). The toggle, Ctrl+Alt+Shift+D (Cmd+Ctrl+Shift+D on macOS), Close, Escape and a scrim press close it. The scrim press is consumed, and focus stays in the header while the panel is open. Closing returns focus to Directions (DEC-21). The Ctrl+comma fallback (DEC-64) is left to B2.6.
- The text comes from the package's `section1.directions` and `section2.directions` and is drawn verbatim by the block renderer. Our own default in the text catalogue (`default*` keys, `defaultDirections`) is used only when a package has none.
- `SectionIntro` is the untimed Section I intro (S2, DEC-20). It shows the title, the full time, the directions in the 664 px column and Start, which sends `beginSection`. The engine keeps the clock frozen until then. Section II has no intro (R17, DEC-26). Skip Break and Resume Testing Now open its working screen directly. The frame there shows Section II's title, clock and name, and `DirectionsLead` above where part A will go. B3.4 owns its footer and parts. On load the shell also reopens a stored intro or Section II sitting.
- `e2e/directions.spec.ts` asserts the panel geometry, dim, type and Close at 1909×951 by requirement id. It also checks every way to open or close the panel, the header focus hold, the frozen intro clock under a fake page clock, Section II's direct entry and the fit at every required and layout viewport.

Question and answer payloads are emitted as separate classic scripts. Answers are plainly readable in `dist/exams/*.answers.js`; they are loaded only when a future results view requests them and are not secret.

## Annotation anchors (#84)

The question screen renders the saved marks from `attempt.annotations`. The development block gallery also lets you paint overlapping ranges and remove the first affected highlight. The sheet and its activation controls belong to #85.

- Pass `annotations={annotationsFor(store, key, editingOrder)}` to `Blocks` for reading content. The optional order selects the temporary editing fill. Omit the prop on directions, explanations and other read-only content. The existing `scope` prop identifies the DOM instance. The opt-in `data-apcy-annotations` key follows the passage across views.
- Use `annotationScope.stem(number)`, `.choice(number, letter)` and `.inlineStimulus(number)` for question content, `.stimulus(ref)` for a shared set, `.source(id)` for either source view and `.prompt(part, sub)` for a prompt.
- Before moving focus, call `captureSelection(document.getSelection())`. It returns `{ element, anchor }` or null. Keep the element only for the current interaction. `selectionAnchor(selection)` returns just the serializable anchor. Its `scope` is the storage key, `startBlock` and `endBlock` identify the first and last included characters' blocks, and `[start, end)` counts UTF-16 units from the start of the scope. `restoreAnchor(element, anchor)` resolves a fresh DOM range or returns null.
- Clip to the opted-in scope containing the start in document order. If that yields no nonblank text, try the scope containing the end. Ignore intermediate scopes. A backward drag uses the same rule. A triple-click ending on the next heading keeps the paragraph, and a drag from stem to choice keeps the stem portion. Reject selections with an endpoint in a control or editor, or while a text field or editor has focus (DEC-47, DEC-53).
- Pass the whole attempt's `annotations` as `store`. Use `firstOverlap(store, target)` on the captured target. When an overlap exists, edit the earliest matching record using `updateAnnotation(store, scope, order, { style, note })`. Either field and each style property can be omitted. Edits preserve both endpoints. Otherwise use `saveAnnotation(store, { ...target, style, note })` to add. Use `removeAnnotation(store, scope, order)` to delete. Dispatch the returned `setAnnotations` command only on Save or Delete (DEC-50 to DEC-52). A null result means no valid change.
- Each payload is `{ v: 1, items }`. New orders are one above the attempt-wide maximum. A note allows 250 UTF-16 units and an attempt allows 400 records across sections. Editing and deletion still work at capacity. Capture, save, restore and painting reject boundaries inside surrogate pairs. A stale block path or offset rejects the entire range.
- Preact splits runs on the fresh render plan. Each flat `mark[data-apcy-mark]` carries every covering order separated by spaces. The earliest record supplies the resting style in an overlap. The editing fill applies to every piece of the active record. Removing a record redraws the remaining coverage.

Run `pnpm exec vitest run src/annotations src/shell/annotations.test.ts` for the DOM, fixture, snapshot and limit tests. After building, `pnpm exec playwright test annotations.spec.ts` exercises both HTTP engines, including reflow and remounts at 200% effective zoom (640×384).

## Browser tests

`pnpm build`, then `pnpm exec playwright test` runs the three projects of ADR 0002 section 7 against `dist/`: `chromium-http` and `webkit-http` run the whole suite over a static server on a free loopback port, and `chromium-file` runs only the eight specs tagged `@file`, from a copy of `dist/` in a directory whose name has a space and a non-ASCII character, with every non-`file:` request aborted and recorded. Install the browsers once with `pnpm exec playwright install chromium webkit` (Playwright 1.66.0).

Output (traces, screenshots, the HTML and JSON reports, the requirement-coverage report) goes to `$APCY_E2E_OUT`, by default a fresh directory under the system temp directory; nothing is written into the repository. After a run, `APCY_E2E_OUT=<dir> node e2e/write-coverage.mjs` writes `requirement-coverage.json` and `node e2e/summarize.mjs` writes `summary.md`.

What the suite covers today, and what it does not:

- The app has no exam-selection or results screen. Checks 3 and 4 inject a questions script and observe answer requests. Check 7 drives the loader, engine and [storage adapter](../docs/app/storage.md) through a test-only script, including blocked storage, two windows, reload and a file round-trip. Use `pnpm exec playwright test --trace on` to retain successful traces. The font check loads every vendored face by its relative URL from both `index.html` and `gallery.html`. It checks that each stylesheet source is a relative WOFF2 URL with no `local()`, and that no font request leaves `fonts/`.
- `expectBox`, `expectStyle`, `expectPixel` and `checkRequirement` read the certified specs in `specs/ui`. `APCY_REQUIREMENTS_DIR` names another directory; the self-tests use synthetic fixtures under `e2e/fixtures/`. `expectBox` also takes px-wh records ([width, height]). `expectStyle` and `expectPixel` compare hex-rgb records per channel. `checkRequirement` records a check of a requirement, a decision (`DEC-nn`) or a ruling (`R2`) that has no single value. Each helper fails if the id is not defined. Gallery tests carry their ids as tags. The helpers and report apply numeric or string overrides from `decisions.md` in that directory. Use a fenced YAML list as below. Each id must exist in the requirements and may be overridden once.

~~~yaml requirements
- {decision: DEC-01, id: FIXTURE-BOX, property: width, value: 104, tolerance: 2}
~~~

- Playwright's WebKit is not desktop evidence. The Tauri desktop smoke is B0.7.

Seeded failures: `APCY_E2E_SEED_FAILURE=<project>` makes the named project fail (the workflow offers it as a manual input), and `APCY_E2E_SEED_NINTH=1` registers a ninth, untagged spec that `chromium-file` must not run (checked by `scripts/e2e-projects.test.ts`).

## Desktop builds

Run these commands from `app/` with Node 26.15.0, pnpm 12.29.0 and rustup. Install the native build prerequisites for the platform. Linux needs a C/C++ toolchain, pkg-config, WebKitGTK 4.1 and GTK 3 development files, librsvg, Ayatana AppIndicator and patchelf. Windows needs MSVC and WebView2. macOS needs Xcode command-line tools and both Rust targets for the universal build.

```sh
pnpm install --frozen-lockfile
pnpm check
pnpm desktop:dev-build
pnpm desktop:check-locks
```

The development build embeds both fixtures in `src-tauri/target/release/practice-exam` (`.exe` on Windows). Its profile is `dev.apcyprep.practice.dev`. Run Linux tests inside a D-Bus session so the single-instance guard works. The build reads Rust 1.100.1 from `src-tauri/rust-toolchain.toml` and generates the platform icons from `src/assets/own/app-icon.svg`. Keep the generated icons, schemas and Cargo output out of git.

`pnpm test:desktop` runs the config, release-content, no-Python, [native inventory](scripts/native-inventory.md) and [WebDriver harness](desktop-smoke/README.md) tests. Run `xvfb-run -a dbus-run-session -- pnpm desktop:smoke` on Linux after the development build to exercise the actual application. Some tests require platform tools and report a skip when absent. `pnpm desktop:check-locks` seeds both lockfiles in a temporary copy. It runs both frozen installs and checks for Cargo's specific rejection of drift through both Tauri invocations. Run `cargo test --locked --release` from `src-tauri/` after building the assets and icons to test the navigation and export rules.

### Packaging and verification

`pnpm build:release` cleans `dist/` and writes an empty catalogue until #96 supplies real exams. The current UI reports that the empty catalogue is invalid. Run `pnpm build` to restore the development catalogue.

`pnpm desktop:build` rebuilds release content, rejects fixtures, gallery files and source maps, checks the desktop config and web assets, then invokes the pinned Tauri CLI. It produces Linux deb and AppImage bundles, an ad-hoc signed universal macOS DMG, or a per-user Windows NSIS installer under the release target's `bundle/` folder. The release profile is `dev.apcyprep.practice`.

For distribution, set `APCY_RUST_NOTICES` to the independent inventory's Rust notices file outside `dist/` before running `pnpm desktop:build`. The build appends it to the web notices in `THIRD-PARTY-LICENSES.txt` and includes that file as an installer resource. Without this input the build is for local packaging tests only. Compare the embedded notices with the approved final inventory before publishing.

Scan the standalone executable and each final artifact in an isolated job. Use the **packaged executable** for each bundle scan. Linuxdeploy can change the AppImage executable's library search path, and signing can change the macOS executable. The clean installed tree must come from the same installer. Supply the generated NSIS script with `--nsis` on Windows. Use a separate report path for each artifact.

```sh
node scripts/check-no-python.mjs --native "$BUILD_BINARY"
node scripts/check-no-python.mjs --native "$PACKAGED_BINARY" --bundle "$BUNDLE" \
  --installed "$INSTALLED" --inventory "$INVENTORY" --report "$REPORT"
node scripts/check-no-python.mjs --verify "$REPORT" --native "$PACKAGED_BINARY" --bundle "$BUNDLE"
```

The scanner needs readelf, dpkg-deb, unsquashfs and bsdtar on Linux, otool, plutil, hdiutil and ditto on macOS, and 7z and llvm-readobj on Windows. The inventory must provide runtime names, binary SHA-256 hashes mapped to components, and reasons and exact hashes for any installation differences. An installer build alone does not establish licence approval or verify the installed tree.

Before shipping, run the [ADR 0002](../docs/decisions/0002-tauri-desktop-shell.md) smoke and blob navigation cases on each platform. The extra response policy that blocks blob documents currently covers WebKitGTK. WebView2 and WKWebView still require platform verification.
