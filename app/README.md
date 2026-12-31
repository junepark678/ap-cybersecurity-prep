# Practice Exam app guide

[Download the Linux x86-64 AppImage](https://github.com/junepark678/ap-cybersecurity-prep/releases/tag/v0.1.0-rc.2)
from the public prerelease. It has five forms each for Cybersecurity,
Calculus BC and SAT, in that order.
The Calculus AB profile is used only for development.

On Home, select a program and then **Choose** beside a form. For SAT,
select **Reading, Writing and Math**. Enter a name or alias, select
standard time, time and a half, or untimed, and press **Begin**. Practice mode
starts on and permits an early finish during a timed sitting. Turn it off to
require timed sections to run to expiry. Untimed always allows an early
finish. Read the directions and select **Start** to begin. The clock continues
while the app is closed. Return with **Resume**.

At Results, review multiple-choice answers and self-score written responses
against the supplied criteria. Written responses are not scored automatically.
All scoring and timing are practice aids. They do not provide official scores,
cut scores, or predictions.

Attempts are saved on this device. Use **Export** on Home before moving
devices or changing installations, and keep the JSON file private. Import an
export to restore it with the same form version. Malformed or unsupported
exports cannot be restored. Readable attempts for a changed or unavailable
form can be exported as recovery files, but cannot be resumed unless that
exact version is available. An export is not a general backup of app settings.

The built-in graph is a local aid for practice. Its sampler may not show every
feature at every zoom level, and some expressions are unsupported. Verify
important results independently.

To print, use the [legacy pilot instructions](../#print-the-pilot), the
[Calculus BC study plan](../study-bc/plan.md), or the
[SAT study plan](../study-sat/plan.md). To generate the full A4 and Letter sets, prepare the
[print environment](../docs/pdf.md) and run
`bash tools/print-candidate.sh "$HOME/new-print-proofs"` from the repository root.
Use a fresh directory outside the checkout. Keep the response sheets and
booklets separate from the keys and scoring guides.
For project and third-party notices, see [NOTICE.md](../NOTICE.md) and the
bundled notices under **Help** in the app.

## Legacy app testing and development

The sections below retain the established instructions for the legacy five
form app and its development fixtures. They describe repository checks and
qualification evidence, not user steps for the integrated 15-form release.
The older generated question-count blocks elsewhere in the repository also
describe the legacy material only.

This folder builds a static browser app from the committed fixture packages. Run `pnpm install --frozen-lockfile`, `pnpm gen`, `pnpm build`, then open `dist/index.html` directly in Chromium. Home lists the 8 and 60 question development fixtures; Choose and Setup start a sitting of Section I in the exam frame.

`pnpm build:release` builds the release variant. It fails before writing anything unless every type role resolves to a vendored WOFF2 face whose bytes match `src/assets/fonts/fonts.json` (ADR 0002 section 6). It also leaves out the gallery and the development fixtures. `APCY_BUILD_OUT=<dir>` writes either build somewhere other than `dist/`.

## Trainer bank (#526)

Every build can carry the Trainer's compiled bank in `trainer/` ([ADR 0010](../docs/decisions/0010-trainer.md) section 3.5). Development builds take the committed output of the `fxtrainer` fixture, need no Python, and add `gallery-trainer.html`, the Trainer on its own. `APCY_TRAINER_BANK=<dir>` gives a development build another bank that `apcy trainer compile -o <dir>` wrote; a release ignores it. `node scripts/build.mjs --trainer-only` writes `dist-trainer/`, the Trainer without exam code or data. With `--release` it also needs `APCY_APK_LICENCES`, the file that `scripts/android/apk-licences.mjs` writes; `tools/android.sh` sees to that.

The browser tests compile each [Trainer bank](e2e/support/trainer-bank.ts) once per run. By default the first worker that needs a bank builds it while the others wait. Full CI sets `APCY_E2E_PREPARE_BANKS=1` to compile all three banks in sequence before the workers start. To reuse banks compiled from the same sources, set `APCY_E2E_BANKS=<dir>`. The tests use subdirectories named after the included programs, such as `trainer-bank-cy-bc-sat-rw-sat-math`.

A release holds the questions of the programs in `RELEASE_PROGRAMS` in [trainer-packs.mjs](scripts/trainer-packs.mjs), and no others: at present Cybersecurity (`cy`), Calculus BC (`bc`), Reading and Writing (`sat-rw`) and Math (`sat-math`). The change that lands a program's last content adds its name. The app offers a program only when the build has a question for it. A release, on the web and in the AppImage, runs `apcy trainer compile --program` and `apcy trainer coverage --require-release` for the listed programs, and refuses a bank that lacks the pack, questions or a sheet of one of their skills, holds another program's pack, lists a pack with another hash, holds fixture content or a mock exam id, or is over a limit:

| Size | Limit in bytes | Release of the four programs on 2026-12-26 |
|---|---|---|
| All files | 80,000,000 | 37,921,716 |
| Largest pack | 1,500,000 | 770,835 |
| Index | 1,000,000 | 341,738 |
| Added to the program (each file Brotli-compressed at quality 9) | 8,000,000 | 3,273,883 |

A pack holds one skill; the largest is `cy-5-2`. The limit on all files only stops a runaway: what a learner feels is the size of one pack and of the program.

Load time, measured on 2026-12-26 in Chromium 160 with 4x CPU throttling at a host load average of 16: from asking `loader.pack` to having the question (script load, parse and hash) took a median of 46 ms and at most 50 ms in 9 runs for `cy-5-2`, and a median of 16 to 21 ms for three packs of 269 to 358 KB. While a pack held a whole group (#669), the same questions took 77 ms and 35 to 227 ms. The target is 300 ms. No test times it.

## Release exam packaging (#96)

The orchestrator maintains [released.yaml](../exams/released.yaml). It lists `exam-1` through `exam-5` in Home order. Run `pnpm install --frozen-lockfile` and `pnpm build:release` with the prerequisites below in place, then open `dist/index.html` in Chromium to test the release locally. Home lists **Practice Exam 1** through **Practice Exam 5**.

Install the repository tools with `make setup` at the repository root. The build uses `uv run --locked` and the same entry point as `apcy compile` in a temporary directory. It checks all five current hashes together because the batch decision covers all five. Every exam needs council clearance, and the latest batch rounds must approve that same set of hashes at every stage. If the decisions include page inventories, run `apcy render` for those exams in the [print environment](../docs/pdf.md) first. `node scripts/released.ts --renders` lists them. The app job reproduces them on a clean checkout. A missing or changed inventory blocks packaging.

For BC and SAT, the production build also stages ten versioned plans with `uv run --locked --offline python -m apcy.stage_plans --output NEW_DIRECTORY`. That command verifies compiled assets against reviewed hashes. The Alpine desktop build passes its fresh compilation to a separate container stage.

The five legacy forms come from this list. Each legacy package must have 60 questions and 14 distinct one-point criteria. Its scripts are `exams/<id>.questions.js` and `exams/<id>.answers.js`. Only referenced SVGs are copied. The app loads answers at results, and anyone with the distribution can read them. Changing the embedded exams requires rebuilding the desktop app.

The build reports the byte count and checks for development content, source maps and prohibited Python files. The PR job builds this tree separately from its development artifact. `pnpm exec vitest run scripts/release.test.ts` exercises the compiler and gates in temporary repositories with synthetic records. `node --test scripts/check-release-content.test.mjs` exercises the standalone content check.

## Five-form browser sweep (#98)

Run [App candidate sweep](../.github/workflows/app-sweep.yml) manually or apply `qualify:sweep` to a PR. A new commit on a labelled PR also reruns it. The release owner supplies the current tracker (#1) candidate set in the repository variable `APCY_SWEEP_CANDIDATES`, a JSON object mapping each of `exam-1` through `exam-5` to its distinct 64-character lowercase `exam_hash`. Copy these independently from the tracker. Do not derive them from the build being tested. The workflow has read-only access and never changes candidates, clearance or issues.

Both the variable and the complete release manifest are required. The job reproduces any required PDF inventories, builds with `pnpm build:release`, then independently recompiles through #96 and compares the five hashes, Home catalogue, question and answer scripts and figure bytes. Reproduce it from `app/` with the same environment variable and any required inventories in place.

```sh
pnpm install --frozen-lockfile
pnpm gen
node e2e/sweep/setup.ts
pnpm build:release
export APCY_E2E_OUT="$(mktemp -d)"
pnpm exec playwright test --config playwright.sweep.config.ts --workers=2
node e2e/sweep/report.ts
node e2e/write-coverage.mjs
```

For a **local development rehearsal only**, use `pnpm build` and a fresh output directory. Run the same Playwright command with `APCY_SWEEP_DEVELOPMENT=fx-full` and the two report commands. This repeats one synthetic fixture in five numbered slots, labels the reports as development evidence and is refused in CI. It needs no candidate hashes or edits to the release manifest. The ordinary fixture suite runs the negative controls in `e2e/sweep-harness.spec.ts`.

Both HTTP projects use the existing loopback-only network guard and fresh contexts. Each visits all 60 questions, each individual source tab, and each prompt including subparts at 1920×1080 and 1366×768. The checks compare visible A–D labels, positions and content runs with the package. DEC-32 allows a tall choice stack to scroll, so in that case each choice must come fully into view without overlap. DEC-41 permits horizontal scrolling inside wide tables, logs and code blocks. The checks cover blocks across the pane's entire vertical scroll range. A PNG records the viewport at each stop. Playwright 1.66 briefly injects a stylesheet during WebKit screenshots. The row records at most one matching CSP diagnostic during capture as `screenshotCsp`. Other errors fail the run.

Five additional tests per engine start on Home with Practice mode off. They answer all 60 questions, rotating A–D from A on exam 1, B on exam 2, C on exam 3, D on exam 4 and A on exam 5. Playwright advances the browser clock to each deadline. Exams 1, 3 and 5 skip at 10:00. Exams 2 and 4 wait for 0:00 and press Resume Testing Now. Each sitting types in all five editors, checks the finished record and both timeouts, then opens Results and compares the displayed MCQ total with a direct count against the compiled key.

The `app-sweep-<commit>` artifact contains `sweep/form-1.md` through `sweep/form-5.md` with relative PNG links, `sweep/report.json`, Playwright results, coverage and failure traces. Run both report commands even after a failed browser run. The report fails on missing, duplicate, stale or unexpected rows, missing or wrong-size captures, score or break mismatches and incomplete test runs. Record the commit, candidate hashes, `app`, `app-e2e` and sweep run links, counts and affected screenshot paths on the tracker. Link each failure to an issue before qualification. Route content findings to the authors through the council's changed-item rule and renderer findings to B1.2 (#77). After a fix, rerun the full matrix and link both runs.

**Native smoke remains a separate requirement.** #132 must launch the production AppImage built from the exact commit in `sweep/plan.json` and verify the five listed exams against that catalogue. Attach the local run evidence and the AppImage SHA-256 alongside the browser evidence for #99, following [ADR 0002 §7](../docs/decisions/0002-tauri-desktop-shell.md#7-testing). Playwright WebKit supplies browser evidence only.

## Tokens, fonts, icons and primitives (#73)

- `src/styles/tokens.ts` lists every colour, type role, size and spacing token, each with the requirement, decision or ruling it comes from. `pnpm gen` writes `src/styles/tokens.css` from it. `src/styles/tokens.test.ts` checks every id against `specs/ui` and every measured value against its tolerance.
- `src/assets/fonts/` holds the vendored faces; see its README. `src/styles/fonts.css` is generated from the manifest. `node scripts/vendor-fonts.mjs --css` rewrites it.
- `src/assets/own/` holds our own SVG icons, each with a one-line function note; see its README. `pnpm gen` checks them and writes `src/assets/generated/icons.ts`, which is not committed.
- `src/components/` holds the shared primitives: pill, text, tool and icon buttons; checkbox; R2 separator; popover; dropdown menu; and modal dialog with scrim and focus trap. The focus ring is in `src/styles/base.css`.
- A development build also writes `dist/gallery.html`. It shows every token, icon and primitive in its default, hover, focus, pressed and disabled states, plus live samples. It uses the same policy as the app and its own text catalogue (`src/text/gallery.ts`), so none of it reaches `app.js`. A release build leaves it out. `e2e/gallery.spec.ts` measures it against the specs and screenshots every section.

## Exam frame (#76)

- `src/screens/frame/` draws an 84 px header above the dashed rule (DEC-01, R2), a scrolling content band and a 75 px footer measured from the top of its rule. `frameModel(state, questions)` supplies their state. The shell connects Back, Next, Directions, the navigator, the timer and Annotate. More is reserved for B2.5.
- `src/shell/` holds the engine context and `useEngineState(selector)` (`hooks.ts`), the 250 ms ticker (`ticker.ts`), and the window session (`session.ts`, see #90 below). The frame draws question and review in both sections.
- `e2e/frame.spec.ts` seeds a sitting written by the real engine into storage before load (`e2e/support/sitting.ts`), freezes the page clock and opens it with Resume on Home. It asserts the frame geometry at 1909×951 and 1920×1080 at device scale 1, the layout at every required and layout viewport, the fixed bands over a scrolling 3000 px block, Back and Next through the engine, the Tab order and focus ring, and a 40-character name.

## Home, Setup and Resume (#90)

- The app opens on Home and never reopens an attempt by itself ([decision](../docs/decisions/practice-and-results.md)). Home lists unfinished attempts (latest first, with Resume), one card per exam in catalogue order with its status (not started, in progress, completed), each exam's finished attempts (Results), and saved records that cannot be opened (unreadable, made with a changed exam, or for an exam that is not installed). Every readable attempt can be exported, after a privacy warning, and deleted, after an acknowledgment. A record of a changed or missing exam that can still be read keeps Export as a recovery file with its own exam id, hash and work, and so does an attempt whose record another window removed while this window held a superseded copy of it; an unreadable record offers Delete only, and the delete dialog says when unsaved copies go with it. An attempt file is imported through a file input; a file that would replace a saved attempt asks first. Cards are titled "Practice Exam 1" to "Practice Exam 5" by exam id (`formTitle` in `src/content/exam-catalogue.ts`); other packages keep their own titles.
- Every row repeats the same controls, so each is named by its visible label and then its record: "Resume, Practice Exam 1, Robin, attempt ID …", "Choose Practice Exam 1". The outcome of an action is written into one polite status region that stays mounted, empty or not, so each outcome is announced. Resume and Results open only the attempt id, exam id and exam hash the row showed (`WindowSession.resume(id, expected)`); a record another window finished or replaced meanwhile is refused and left with its owner.
- `src/screens/home/model.ts` builds what Home shows from the storage binding's entries. The time an unfinished row shows comes from restoring its snapshot into a scratch engine at the current clock, so it is the time Resume will give. Home shows no score.
- `src/screens/setup/` asks for a nonblank name (marked required, trimmed, never kept between visits), timing (standard, time and a half, untimed) and practice mode, and turns them into engine options with `practiceOptions`. Each option's hint is its description only, outside its label, so it is read once. The radios and the Practice mode switch are drawn by us: the unchecked ring and the off track are `#464646`, above the 3:1 a control's boundary needs (WebKit's native ring is fainter). Below 1280×768, including when the window is zoomed, it says the exam may not fit. If saving is unavailable, Home and Setup say so and the sitting runs in memory.
- `src/shell/session.ts` owns the window: one engine, its storage binding, the question packages it has loaded, save status, and where focus returns on Home. Results load the exam's answers and release them on leaving.
- `src/shell/root.tsx` chooses the screen by engine phase (`Screens`). Home and Setup are drawn there; every phase of an open attempt is `SittingScreen`'s, which stays mounted across them so the time-up hand-off of #82 can hold the ended frame. Question and review in either section use the frame. The intro and scheduled break have their own screens. Completion uses a plain stand-in (`src/screens/interim/`) with the one control the engine needs, until its own issue replaces it; Results opened from Home is its own screen (#95, below). When a Resume itself crosses into the last five minutes, the session reports it once (`takeRestoreWarning`) and the sitting mounts the timer's live region empty before the notice, so it is announced; a notice already open in the record stays silent. A superseded window shows `src/screens/window/ReadOnlyNotice` over whatever screen is open and moves focus to its Continue here; a successful claim returns focus to the control the student was on, or to the screen's content.
- There is no fullscreen control. ADR 0002 section 13 makes it optional, and Escape leaves fullscreen before a dialog can see it, so a student who presses Escape to close a dialog would also lose fullscreen.
- `e2e/home.spec.ts` drives all of this in both browsers, with screenshots of Home in each status, Setup (also at the 1024×640 CSS viewport a 125% zoom leaves, with Practice mode off, untimed, and with storage unavailable), the storage notice, the read-only notice, the problem records and both dialogs. `timer.spec.ts`, `question.spec.ts`, `split.spec.ts` and `frame.spec.ts` reach their sittings with Resume on Home after each load. The frame has no Exit control yet (More menu, B2.5), so the tests reach Home by reload or with records the real engine wrote.

## Timer (#82)

- `src/screens/frame/Timer.tsx` is the section timer in the header centre, the same component in both sections. `timerModel` (`timer-model.ts`) reads it from the engine's section state alone: the rounded seconds, the hidden flag, the five-minute flag and whether its notice was dismissed. Hide, Show and Close send `setTimerHidden` and `dismissFiveMinuteNotice` to the engine, so hiding never touches the deadline.
- DEC-22 digits; DEC-23 Hide puts our 16 px clock icon, named "Timer hidden", in the digits' place and the pill reads Show. DEC-24: at 5:00 or less the digits are `#c0213e`, the timer is forced visible and Hide is disabled in place. Once per section a nonmodal notice opens 8 px under the header rule, inside an always-present polite live region, so it is announced once and never takes focus. Close or Ctrl+Alt+T (Cmd+Opt+T) dismisses only the notice (UI-TIMER-22); the dismissal is stored by the engine and survives reload.
- The timer shortcut is one of the shell's key actions (`src/shell/sitting-keys.ts`, below); it acts from a typing field, which keeps its focus (DEC-24), and never behind a modal. When the engine ends a section by its clock, the shell holds the ended frame at red 0:00, inert, under a short message for `TIME_UP_MS` (600 ms before the break so Skip Break appears at 10:00, 1.5 s after Section II), announces it, then draws the next phase.
- `e2e/timer.spec.ts` drives Playwright's installed clock: it pauses it, sets exact instants and fires the ticker's own `pageshow` path, so 5:01, 5:00 and 4:59 are read at the exact millisecond. It screenshots the normal, hidden, warning-with-notice, warning-dismissed and time-up states in both sections.

## Content blocks (#77)

- `src/render/` draws every block kind of `schemas/blocks.schema.json` (paragraph, list, code and terminal, log, table, figure, message, excerpt, and inline emphasis and code chips) through one component, `<Blocks blocks scope exam variant>`. Stems, options, stimuli, directions, Section II sources and prompts, explanations and model responses all use it. `pnpm gen` writes the block types and `BLOCK_KINDS` from the schema into `src/content/generated/blocks.ts`. The planner and renderer tables are keyed by those kinds, so a kind added to the schema stops type-checking until it has a renderer. `plan.test.ts` and `Blocks.test.ts` fail on it at run time too.
- Text offsets (`plan.ts`, `dom-contract.ts`): each scope's text is its runs joined in document order, and offsets count its UTF-16 code units. Each run is one element holding one text node, marked `data-apcy-o="<start>"`. Each block carries `data-apcy-block="<path>"` and each scope `data-apcy-scope="<id>"`. Offsets depend only on the content. Row numbers, the colon after a message header name and figure images are drawn by CSS or are not text, so they are never selected, copied or counted (DEC-41). `dom-contract.ts` is the only part of `render/` the annotations module may import. It maps a DOM range to offsets and back.
- Untrusted text: every package string is a child string, so markup stays literal and nothing in it runs. Figures are `<img>` elements on a checked relative URL, `exams/<exam>/figures/<name>.svg` (ADR 0001 section 4). An SVG drawn this way can neither run script nor fetch anything. A path the schemas would refuse gets no image, only its alternative text.
- Prose and inline chips wrap inside the pane. Code, terminal output and logs preserve spacing and line breaks. Like wide tables, they scroll horizontally inside a focusable box. Row numbers stay pinned at the left and are excluded from selections, copies and highlights. Type roles follow UI-TYPE-02 to UI-TYPE-04, DEC-05, DEC-06 and DEC-41. The few sizes the specs leave open are tokens marked `own` in `src/styles/tokens.ts`.
- A development build also writes `dist/gallery-blocks.html`. It loads fx-full and fx-mini through the app's loader and draws every block list in the 664 px column, in a half-width pane or in a 200 px frame. It also offers untrusted text samples, and its selection readout shows what the DOM contract reports for the current selection. `e2e/blocks.spec.ts` uses it in Chromium and WebKit. A release build leaves it out.

## Question view (#78)

- `src/screens/question/` draws the open Section I question in the frame's content band. `QuestionPane` is the question bar (number box, Mark for Review, the Option Eliminator toggle), our dashed bar rule, the stem and the four choices. It draws only its props and fills its container, so the split layout (B1.4) can put it in the right pane. `QuestionScreen` reads `questionModel(state, questions)` from the engine and centres the pane in a column up to 664 px wide with room for Undo on the right (UI-QCOL-01, DEC-32). Each new question opens at the top of the band (DEC-40).
- The choices are one radio group (`Choices`, drawn by the stateless `ChoiceGroup`). There is one Tab stop, on the selected choice or else on A. Arrow keys, Home and End move focus without changing the answer. Space, Enter or a click chooses. Choosing the selected choice clears it (DEC-33). The engine stores each change (`choiceCommand`), and the storage binding saves it, so the answer survives Next, Back and a reload. Selected is a 2 px inside border and a filled badge in `#006abd`, with box, badge and text in the same places. Hover is `#f5f5f5` and pressed is `#eeeeee` (DEC-34).
- For UI-QCOL-03 and UI-QCOL-04, measure the 19 px and 21 px gaps from the first and last line boxes. The line box gives a stable edge across text with different ascenders, descenders and inline code. Visible ink can sit several pixels inside it.
- Mark for Review toggles `setMarked` through the engine. The eliminator toggle and per-choice controls are described under #83 below. A `single` question stacks its inline stimulus above the stem. A `split` question uses the split layout (#79).
- `e2e/question.spec.ts` asserts the measured and decided geometry at 1909×951, the states, the radio semantics, persistence and long content. It takes the state screenshots at the three required viewports.

## Split layout (#79)

- `src/components/SplitPanes.tsx` is the split layout, shared with the Section II screen (B3.4): a left pane, the divider and a right pane filling their container, each pane scrolling on its own (DEC-40, UI-SPLIT-05). The panes share the width beside the 16 px divider, equal halves at first (DEC-38). The divider is a full-height 2 px `#a9a9a9` rule with a centred 6 × 36 px grip in a 16 px hit area with the column-resize cursor. It is a focusable separator reporting 30 to 70 and its value. A drag moves it live within that range and stores it on release; Left and Right move five points, Home and End reach the limits, and Enter or a double-click resets it (DEC-39). `SplitLayout` is the stateless drawing and `split.ts` the arithmetic, both unit-tested without a DOM. Each pane's scroll element is keyed by what it shows (`leftKey`, `rightKey`): while a key stays the same the element and everything in it stay mounted, and a new key opens a new element at the top. An optional `leftHeader` sits fixed above the left scroll region, for the Section II tab strip.
- `QuestionScreen` draws a question whose `layout` is `split` in it: the stimulus column on the left (for a shared stimulus, our set label naming the questions it serves, then its title and blocks) and the question pane of #78 on the right, each column centred in its pane at up to 664 px (DEC-38). The stimulus keeps 32 px gutters and the question reserves space for Undo (#83). The question bar and its rule are only on the right. The stimulus pane is keyed by the stimulus's scope (`stimulus-<set id>` for a set, `q<n>-stimulus` for an inline stimulus), so between the questions of a set it keeps its scroll offset and anything drawn into its text, and leaving the set or reaching another stimulus opens it at the top (DEC-40). The question pane is keyed by the question. The divider position is the engine's `dividerRatio` preference, so it is saved with the sitting, survives a reload and holds for the section; the engine clears it when Section I ends. While a split question is open the frame's content band neither scrolls nor takes a Tab stop (`ExamFrame`'s `panes`); the panes are the scroll regions.
- `e2e/split.spec.ts` asserts the pane proportions, column widths and bar placement (UI-SPLIT-02, UI-SPLIT-03, UI-SPLIT-06, DEC-38) and the divider's size, colours, cursor and separator semantics (UI-SPLIT-04, DEC-39) at 1909×951. It checks independent scrolling and a band and page that never scroll (UI-SPLIT-05, DEC-40), the stimulus kept mounted and scrolled within a set and reset on leaving it (UI-SPLIT-07), dragging, keys and persistence across a reload and the set (DEC-39, DEC-40), and a choice column of at least 420 px at 1280×800 with the divider at rest. At the 70% limit the question column narrows to keep the full DEC-39 range. The fixture stimuli fit their panes, so the scroll checks first make a column taller with bottom padding, as `frame.spec.ts` does. Screenshots of set question 1, set question 2 scrolled and the divider at both limits are taken at the three required viewports.

## Directions (#81)

- `src/screens/frame/DirectionsPanel.tsx` fills the frame's directions slot. The panel is 862 × 593 px, 38 px from the left edge, with its top just under the header rule. It has a pointer to the toggle and dims the content band and footer while the header stays above the dim (UI-DIR-01 to UI-DIR-05). The toggle, Ctrl+Alt+Shift+D (Cmd+Ctrl+Shift+D on macOS), Close, Escape and a scrim press close it. The scrim press is consumed, and focus stays in the header while the panel is open. Closing returns focus to Directions (DEC-21). The Ctrl+comma fallback (DEC-64) is left to B2.6.
- The text comes from the package's `section1.directions` and `section2.directions` and is drawn verbatim by the block renderer. Our own default in the text catalogue (`default*` keys, `defaultDirections`) is used only when a package has none.
- `SectionIntro` is the untimed Section I intro (S2, DEC-20). It shows the title, the full time, the directions in the 664 px column and Start, which sends `beginSection`. The engine keeps the clock frozen until then. Section II has no intro (R17, DEC-26). Skip Break and Resume Testing Now open its working screen directly with `DirectionsLead` above part A. Resume from Home reopens a stored intro or Section II sitting.
- `e2e/directions.spec.ts` asserts the panel geometry, dim, type and Close at 1909×951 by requirement id. It also checks every way to open or close the panel, the header focus hold, the frozen intro clock under a fake page clock, Section II's direct entry and the fit at every required and layout viewport.

## More menu (#86)

- `src/screens/more/` fills the frame's More slot and overlay. `useMoreTools()` returns the button state, the dropdown and the open view; the shell passes them to `ExamFrame` and calls nothing else. The five rows are Help, Shortcuts, Assistive Technology, Unscheduled Break and Exit the Exam (UI-MORE-02, DEC-16). The dropdown's right edge sits 30 px inside the window (UI-MORE-03). Up, Down, Home and End move between rows. Escape, Tab, a press outside or focus landing elsewhere closes it. Help, Shortcuts and Assistive Technology are scrollable views that return focus to More (DEC-17). Help ends with the licence notices of `dist/THIRD-PARTY-LICENSES.txt`, and `more.test.ts` fails if the two lists drift apart. Shortcuts renders from the generated keymap (`keymap.ts` over `src/shell/hooks/keymap.generated.ts`, #87): every row with the chords of the platform in use and its fallback, then the chords a system may keep from every app (ADR 0002 section 5) with the way round each. Its own shortcut closes Help or Shortcuts again (DEC-17). The Line Reader switch sets the same `lineReader` preference as Ctrl+L, and the line reader (#88, below) draws it.
- Unscheduled Break and Exit the Exam open confirmations whose confirm button waits for a fresh tick (DEC-27, DEC-28). In Untimed the wording leaves out lost time. The break view (`UnscheduledBreak`) covers the frame, which stays mounted and inert underneath, so Resume Testing returns to the same question or review page with its scroll and focus on More. A change of screen, such as a deadline passing, closes the menu and every view. The scheduled break and completion are drawn by a focused placeholder until B3.3 and B3.6.
- Exit sends `exitToHome`; the shell closes the sitting and shows the catalogue with a Resume button for it, a stand-in for B3.2's home. Resume reopens the stored record and the engine reconciles the clock first (B3.1: the clock runs while away). A page reload still reopens the latest stored sitting directly, as in #76.
- `e2e/more.spec.ts` drives all of this through real clicks and keys with the page clock fixed and moved by hand. It measures the menu, dialog and break view against specs/ui and saves the screenshots `menu`, `help-view`, `shortcuts-view`, `assistive-view`, `unscheduled-break-dialog`, `unscheduled-break-view`, `unscheduled-break-view-untimed`, `time-up-during-break`, `exit-dialog` and `home-after-exit`.

## Line reader and zoom (#88)

- `src/components/LineReader.tsx` holds the line reader. `useLineReader(paneRef, on)` follows one scrolling reading pane and returns the band's top. `LineReaderMask` draws 30% black over the pane except a clear band 66 px tall (DEC-53). The band starts centred, follows the pointer and moves 22 px per Up or Down while the pane has focus, and the pane scrolls when the band reaches an edge. A pointer move that leaves the pointer where it was, which an engine sends when content scrolls under a resting pointer, is not pointing (`pointed`), so neither the band nor the active pane jumps to a mouse the student has left still. Arrow keys stay with radio groups, tabs, dividers, menus and fields. The mask takes no pointer events. `line-reader.ts` holds the geometry, which is unit-tested.
- The switch is the attempt's `lineReader` preference (`src/shell/reader.ts`). It starts off for each attempt, is kept through navigation and sections, and survives a reload. The single column draws the mask over the frame's content band through `ExamFrame`'s `contentRef` and `contentOverlay`, under the header, footer and panels. A split question's mask is drawn by `SplitPanes` (its `lineReader` property) over the active pane's scroll region alone, never over the divider or a pane's fixed header. The active pane is the one last pointed at or focused, the stimulus pane until then, and it is kept across the set. The gallery's "Line reader" section shows two stand-alone panes.
- `src/shell/keys.ts` is the shell's key dispatcher. It listens on the window in the capture phase, ahead of every other key listener, and matches exact modifiers. It does nothing during IME composition, with AltGraph held, behind an `aria-modal` dialog, or from a typing field, and it supports the DEC-64 fallback, Control + comma then a key. A held prefix or chord acts once. A key it handles (a shortcut, the prefix, the key after the prefix) reaches no other listener, so Escape after the prefix only cancels it. The key after the prefix stays consumed, repeats included, until it is released. Focus moving to another element cancels an armed prefix. It never handles zoom keys, nor the keys the response editor owns.
- The keymap (#87) is generated: `pnpm keymap` (`scripts/keymap.mjs`) reads the shortcut table of `specs/ui/flow-tools-section-2.md` section 8, the clipboard chords of DEC-63, the fallback table of DEC-64 and the chords ADR 0002 section 5 says no app can receive, and writes the committed `src/shell/hooks/keymap.generated.ts`: each action with its owner (shell, editor or host), its Windows-and-Linux and Mac chords by physical key, and its fallback key, plus the rows of More → Shortcuts. `node scripts/keymap.mjs --check` (the first step of `pnpm check`, and `keymap.test.ts`) fails when the specs and the file disagree, and the generator fails on any spec row it cannot place. `src/shell/sitting-keys.ts` binds each shell action to what its control on screen does, available exactly where that control is live (footer actions need an uncovered footer, question tools an uncovered content band, nothing changes a read-only sitting). In a typing field, the timer, region cycling and available navigation commands can run. The annotation sheet disables navigation. AltGraph and dead keys stay with the field. Behind a modal only the dialog's own shortcut runs (F1 closes Shortcuts, the help chord closes Help). F6 and Shift+F6 cycle the frame's `data-region` bands (`src/shell/regions.ts`; the annotation sheet stands in for the footer it covers, and the reference sheet and calculator panels are regions of their own while open). `regionShortcuts` binds the two region actions for every frame: the legacy sitting, the calculator lab and a plan sitting, which binds them and nothing else (#481). The plan sitting installs its dispatcher only while a section runs in the frame (`PlanRegionKeys`), so intros, breaks, the unscheduled break and results take no shortcut or prefix, and a modal dialog keeps F6 from acting. A control that a floating calculator lies over whole (or all but a sliver thinner than its ring) is passed over, and so is a region left with nothing uncovered; below the frame's floor a band the window shows only under the panel is scrolled on to the part the panel leaves. A plan sitting drops the binding once a timed part's clock reaches 0, while a failed save waits for Retry; `e2e/plan-regions.spec.ts` covers the plan sitting's cycle, panels, dialogs, typing fields, other screens and floating calculator in both engines. After Control + comma, a key naming a response-editor function goes to the focused editor as an `apcy-editor-command` event; the editor lab installs the same dispatcher. `e2e/keys.spec.ts` presses every binding on both platform styles, and each fallback, and checks the guards, the regions and the list.
- Zoom is the host's page zoom (DEC-02). [docs/app/reading-aids.md](../docs/app/reading-aids.md) records the Linux WebKitGTK zoom steps and range. `e2e/reader.spec.ts` checks 80%, 125%, 150% and 200% of a 1920×1080 and a 1280×768 window as effective CSS viewports at the matching device scale, in both browsers. Below the 960×540 floor the frame brings a focused control wholly into the window (`ExamFrame`, DEC-10), and the line reader keeps a band moved by the keyboard in it. Keyboard focus brings the whole outward ring into view in every box that scrolls the control (`revealWithRing`), and again when the window shrinks. `e2e/reader-focus.spec.ts` covers the focus and prefix regressions found on #88. `e2e/reader-split.spec.ts` checks the line reader on fx-full's first item set: the active pane, pointer and focus, keys, panels, typing fields, modal dialogs, chords and the same zoom sizes, in both browsers. `e2e/reader-more.spec.ts` turns the switch through More > Assistive Technology, Ctrl+L and the fallback with the real panel, the Exit dialog and the annotation sheet open. It checks that the mask stays under the panel, the dialogs, the timer's notice and the frame's controls, and that it ends at the top of the sheet. It also checks that focus keeps its whole ring in view across panes and as the window shrinks. Every reader spec reopens its seeded sitting from Home, on each load and reload.

Question and answer payloads are emitted as separate classic scripts. Answers are plainly readable in `dist/exams/*.answers.js`; they load on demand for Results and are not secret.

## Question navigator and review page (#80)

- `src/screens/navigator/` draws the question navigator in the frame's popover slot and the Section I review page (S4) in its content band, both from `navigatorModel(state, questions)`. The grid is shared: ten 29 px cells a row, blank cells dashed, answered cells filled, marked cells with our corner triangle and the open question with our marker and an underline (DEC-42, DEC-43, DEC-45). The navigator is a labelled dialog. Its grid is one Tab stop with arrow, Home and End keys. A cell jumps through `goToQuestion`, Go to Review Page through `openReview`, and Close, Escape, the pill or a consumed outside press dismiss it to the pill.
- On the review page the frame draws Next only where the practice options allow an early end (Practice mode, or untimed; DEC-25). It opens the early-end confirmation of #91 and sends no command itself. A strict timed sitting has no review Next.
- `e2e/navigator.spec.ts` seeds scripted sittings (answers, marks, an open question) and asserts the grid, cell states without colour, the popup and card geometry, dismissal, keyboard operation and the review flow against `specs/ui`.

## Section transitions and the break (#91)

- `src/screens/frame/EarlyEndDialog.tsx` is the early-end confirmation (S5; R10, DEC-25, UI-DLG-07, UI-DLG-09, UI-DLG-12, UI-DLG-14). Review Next opens it (the frame model's `review` flag tells it apart from an ordinary Next, which Section II's parts also use). It follows the move-on pattern: our red warning icon, two paragraphs in our own words (the untimed wording leaves out lost time), the acknowledgment, Return to section as a blue link and End Section as a primary pill disabled until the box is ticked. Each opening starts unchecked. Return to section, Close and Escape cancel to the review page and give focus back to Next. End Section sends `endSection` with `confirmed: true`. If the clock ends Section I while the dialog is open, the dialog closes, the time-up hand-off of #82 runs and the break follows.
- `src/screens/frame/BreakScreen.tsx` is the scheduled break (S6; UI-BRK-01 to UI-BRK-09, R17, DEC-26), drawn without the exam frame from `breakModel(state)`. It shows #111111 full bleed, the 274 × 143 px white-outlined box 18% across with our caption over the countdown, and at the right our two-line heading, the resume sentence, a lead-in and five lines of our own guidance. The name sits at the bottom left. Skip Break, a 44 px white-outlined pill, is there from the first instant. At 0:00 the digits hold and the same button becomes Resume Testing Now, a 44 px `#ffd832` pill, so keyboard focus stays on it. Either sends one command (`breakCommand`), which opens Section II at part A with its full time and no screen between (R17 takes precedence over any intro). The engine ignores repeats once Section II has begun, and nothing in the app adds a history entry or leads back to Section I.
- The shell (`root.tsx`) draws the break and the dialog, and `session.ts` also reopens a stored break. On reload the break shows the time left, or 0:00 with Resume Testing Now, and Section II still waits for a press.
- `e2e/break.spec.ts` asserts, at 1920×1080 by requirement id: the time-out to the break with no click, the dialog geometry, scrim, states and every way to cancel or confirm, untimed wording, the strict sitting with no way to end, expiry while the dialog is open, Skip at the first instant, Resume at zero, double and boundary presses, keyboard operation, reload, the one-way rule and the fit at every required and layout viewport. `src/screens/frame/break.test.ts` covers the same rules against the engine, including Skip's and Resume's own handlers pressed together at zero.

## Section II workspace and review (#92)

- The [workspace](../docs/app/workspace.md) places source tabs on the left and parts A to E with their own [response editors](../docs/app/editor.md) on the right. The parts menu, Back, Next and review letters focus the requested editor. The review card shows which responses are still blank.
- The [line reader](../docs/app/reading-aids.md#section-ii) follows the active source or prompt pane. The fixed tabs, editors and their controls stay clear. Annotations belong to the selected source or prompt, including when a source appears in All Sources.
- `e2e/workspace.spec.ts` covers the layout, navigation, editing and persistence. `e2e/reader-workspace.spec.ts` exercises the reader with both panes, notes, keyboard selection, Assistive Technology and zoom.

## Annotation anchors (#84)

The question screen renders the saved marks from `attempt.annotations`. The development block gallery also lets you paint overlapping ranges and remove the first affected highlight. The sheet and its activation controls are the annotate tool (#85, below).

- Pass `annotations={annotationsFor(store, key, editingOrder)}` to `Blocks` for reading content. The optional order selects the temporary editing fill. Omit the prop on directions, explanations and other read-only content. The existing `scope` prop identifies the DOM instance. The opt-in `data-apcy-annotations` key follows the passage across views.
- Use `annotationScope.stem(number)`, `.choice(number, letter)` and `.inlineStimulus(number)` for question content, `.stimulus(ref)` for a shared set, `.source(id)` for either source view and `.prompt(part, sub)` for a prompt.
- Before moving focus, call `captureSelection(document.getSelection())`. It returns `{ element, anchor }` or null. Keep the element only for the current interaction. `selectionAnchor(selection)` returns just the serializable anchor. Its `scope` is the storage key, `startBlock` and `endBlock` identify the first and last included characters' blocks, and `[start, end)` counts UTF-16 units from the start of the scope. `restoreAnchor(element, anchor)` resolves a fresh DOM range or returns null.
- Clip to the opted-in scope containing the start in document order. If that yields no nonblank text, try the scope containing the end. Ignore intermediate scopes. A backward drag uses the same rule. A triple-click ending on the next heading keeps the paragraph, and a drag from stem to choice keeps the stem portion. Reject selections with an endpoint in a control or editor, or while a text field or editor has focus (DEC-47, DEC-53).
- Pass the whole attempt's `annotations` as `store`. Use `firstOverlap(store, target)` on the captured target. When an overlap exists, edit the earliest matching record using `updateAnnotation(store, scope, order, { style, note })`. Either field and each style property can be omitted. Edits preserve both endpoints. Otherwise use `saveAnnotation(store, { ...target, style, note })` to add. Use `removeAnnotation(store, scope, order)` to delete. Dispatch the returned `setAnnotations` command only on Save or Delete (DEC-50 to DEC-52). A null result means no valid change.
- Each payload is `{ v: 1, items }`. New orders are one above the attempt-wide maximum. A note allows 250 UTF-16 units and an attempt allows 400 records across sections. Editing and deletion still work at capacity. Capture, save, restore and painting reject boundaries inside surrogate pairs. A stale block path or offset rejects the entire range.
- Preact splits runs on the fresh render plan. Each flat `mark[data-apcy-mark]` carries every covering order separated by spaces. The earliest record supplies the resting style in an overlap. The editing fill applies to every piece of the active record. Removing a record redraws the remaining coverage.

Run `pnpm exec vitest run src/annotations src/shell/annotations.test.ts` for the DOM, fixture, snapshot and limit tests. After building, `pnpm exec playwright test annotations.spec.ts` exercises both HTTP engines, including reflow and remounts at 200% effective zoom (640×384).

## Option eliminator and Mark for Review (#83)

- The Option Eliminator toggle in the question bar sets the engine's `eliminatorMode` (`setPref`). The mode starts off, stays on across the questions, the review page and a reload, and the engine ends it with Section I (DEC-36). Off is the outlined white 28 × 26 px square, and on is solid `#4356a6` with a white icon (UI-QBAR-06).
- While the mode is on, each choice row shows a control outside the right edge of its box: our strike icon button, or on a struck choice the bold underlined text Undo (UI-ELM-02, UI-ELM-03, UI-CHOICE-09). Each control is one `<button>` that keeps its node when it switches between the two, so focus stays on it. It is its own Tab stop after the choice group, in row order, and Enter or Space acts on it alone (DEC-12). Strikes go to the engine as `setEliminated`, so they are saved per question by the storage binding (UI-QBAR-07, UI-ELM-07).
- A struck choice keeps its box, size and fill. Its border, badge and text turn `#bfbcbc`, and a 1 px near-black line runs across the middle of the row, 6 px past each side of the box. The radio is described as eliminated. Turning the mode off hides the controls and keeps the strikes (DEC-36). The line lets presses through: choosing a struck choice restores and selects it in one command, and striking the selected choice clears the answer (DEC-35, enforced by the engine).
- The four radio rows and their buttons share a CSS grid. The controls follow the radio group in the Tab order even when B, C or D is selected. A centred `.QuestionColumn` keeps at least 64 px on each side for Undo and its focus ring (DEC-32). Toggling the mode or a strike leaves the boxes in place. In a column under 224 px wide the question bar uses smaller gaps and lets Mark for Review wrap.
- Mark for Review (from #78) is an outline bookmark with a regular label when off, and a filled `#ab2335` bookmark with a bold label when on. The navigator and the review grid draw the same mark from the engine (#80, DEC-42, DEC-45). Section II has no marks or strikes (DEC-61).
- `e2e/eliminator.spec.ts` asserts the toggle's size and colours in both states, boxes unchanged by the mode, the greyed colours and the strike line, Undo, persistence across Next, Back and a reload, both DEC-35 interactions, the keyboard stops and ring, and the mark on question 5 in the navigator and the review grid. It exercises the Q10 split at 960×540 and 1280×800 with the divider at 30%, 50% and 70%, including long content. It screenshots each state at the reference viewport and at the three required viewports.

## Annotate tool (#85)

- `useAnnotateTool({ resetKey })` in `src/screens/annotate/` reads and writes `attempt.annotations` through the engine. The shell places the sheet and hint in the frame and provides the draft through `AnnotationViewContext`. Reading views call `useAnnotationView(store)` and pass `view.store` and `view.editing` to `annotationsFor`.
- Select nonblank text in a reading passage and press Annotate to open the sheet with a provisional highlight. If the selection overlaps saved highlights, the sheet opens the earliest affected record. An invalid selection or the 400-record limit triggers a live hint for four seconds or until the next selection (DEC-47, DEC-50, DEC-51).
- Clicking a mark opens the earliest record covering that piece of text. Each record also has its own keyboard stop (`data-apcy-start`), named by order and quotation. Enter and Space open that exact record, even when multiple records start together. Hover and focus leave the sheet closed. The active draft and read-only gallery marks have no edit stops (DEC-50, UI-ANN-16).
- Tab reaches the selected radio or A first, then the four elimination controls when enabled, then each choice highlight in reading order. The highlight buttons sit outside the radio group. Keyboard focus shows each button over its own row. Clicking a mark or dragging across a struck choice preserves the answer and strike (DEC-12, DEC-35, DEC-50).
- The title and button names use the same one-line quotation. The renderer flags structural boundaries with `data-apcy-break`, so headings, cells, log rows and paragraphs get spaces. Inline emphasis and split highlights preserve the original words. The spaces appear only in quotes and leave stored offsets unchanged.
- `AnnotationSheet` is a nonmodal dialog named by its title. It covers the bottom 300 px of the frame, including the footer, without a scrim. The title bar quotes the passage and includes CLOSE. The body holds a three-colour palette, underline toggle, 250-character notes box, Save, Cancel and, for a saved record, Delete. The notes box takes focus on open. Use the arrow keys, Home, End and Escape in the palette (UI-ANN-02 to UI-ANN-26, DEC-48 to DEC-50).
- Only Save commits a draft. Cancel, CLOSE, Escape, Annotate again, another highlight, Directions, a question change and expiry discard unsaved changes (DEC-52, DEC-14). Opening Directions by button or chord moves focus to its text. Opening a sheet closes the navigator and makes the covered footer inert. The five-minute notice works independently.
- The content band and split panes end above the sheet. The tool reveals the whole passage when it fits and the start otherwise. Closing an edit opened from any fragment returns focus to the saved record’s keyboard stop. Below the 960 × 540 floor the whole frame scrolls (ADR 0001 section 13), with the sheet at its bottom.
- `src/screens/annotate/model.test.ts` and `src/shell/annotate.test.ts` cover drafts and engine commands. `e2e/annotate.spec.ts` tests the sheet at 1920×1080 and 200% zoom (640×384), keyboard operation and persistence in both HTTP engines. The Q10 tests exercise the split choices with the eliminator, adjacent marks after Cancel, panel switching and expiry. Screenshots include `split-eliminator-highlight-focus` and `split-eliminator-highlight-edit`.
- The generated keymap includes Annotate and its fallback.

## Results, question review and self-scoring (#95)

- Home's Results button calls `session.openResults` for a finished attempt. It loads and checks the answers, then sends `openResults`. Only Results holds the answers. Return to Home (`exitToHome`) saves the attempt as finished, releases the answers and focuses its Results button. If another window replaced the attempt during loading or exit, focus goes to the Home heading. Retry still checks the original record's identity.
- `model.ts` derives every figure from the engine's `Results`: Section I as C/60 correct, W incorrect selections and B unanswered; units 1–5 and skill categories 1–3 (Analyze Risk, Mitigate Risk, Detect Attacks), each summing to C and 60, with the categories expandable to their skill codes; time used per section from the locked section clocks (the full allowance when time ran out, not measured when untimed); and Section II as D/14 criteria scored, then F/14 points and the composite from `displayComposite` only once all 14 are judged. The summary states that no official score scale exists and gives no 1–5 estimate.
- Question review filters by Result (All, Wrong including blanks, Unanswered, Correct), Marked, Unit and Skill (a category or one code), all combined. The count is the list's length, Back and Next move within the matches, and Clear filters works even when nothing matches. Each question shows its unit, topic, `LO-x.y.Z` id and skill, the answer and key, every option's reason, the explanation and the saved highlights and notes, read-only. A set question shows the shared stimulus beside it.
- The matching question list takes one Tab stop. Use arrows to move between matches, Home or End to reach the first or last match, and Enter or Space to open it. Tab continues to the question controls.
- Go to Section II scoring focuses the scoring tab. Each part keeps the prompt and locked formatted response beside its criteria, guidance, examples, notes, evidence rows and model response. Tab into the work to scroll a long response or inspect the sources and their saved notes. Progress stays visible as you scroll the guidelines. Both Earned and Not earned count as judged. Unscored leaves the decision open. Once every criterion is judged, View Summary returns focus to the Summary tab.
- When saving fails, Export captures the open attempt and its latest judgments as the privacy dialog opens, including edits still waiting to save. That same snapshot supplies the name and the download. A superseded window offers its unsaved copies separately. Continue here uses the checked answers to rebuild Results from the owner's newest decisions during restore. A failed claim keeps Results read-only with a message and the option to retry.
- Print summary includes the expanded skill rows and omits the actions, tabs, notices and other views. The browser tests generate Chromium PDFs of the completed full fixture on Letter and A4 with 0.4-inch margins and check that each fits one page.
- Print Section II for grading, and Print written questions for grading on a plan sitting's results, print one document to score by hand (`GradingCopy.tsx`): a score sheet, then each part or question on its own page with its prompt, the written response, room for comments, every criterion with an Earned and a Not earned box, the notes and the model answer, and the sources last. The boxes are always blank, and the student's highlights and notes are left out. Work done on paper is only named, to be kept with the copy. `grading-print.ts` draws the copy into an element beside the app, unseen on screen, and leaves it there after `window.print()` because WebKitGTK draws the pages later. The next print or leaving the results removes it.
- New shared components: `Segmented` (a radio group drawn as joined segments), `Tabs` with `tabIds`/`tabPanel` (roving tab index, arrows, Home and End) and `Disclosure`.
- `src/screens/results/model.test.ts` and `src/shell/session.test.ts` cover the figures, the decision's check values, filters, notes and the session's held answers. `e2e/results.spec.ts` compares every summary number with the engine's own scoring of a scripted fx-full attempt, checks that the answers file loads only when Results opens, self-scores 9 of 14 to 65.95%, combines filters, checks set stimuli, alignment, read-only review, both prints, failed and unavailable saves, two windows and the way home, in both HTTP engines, with screenshots of each state.

## Browser tests

`pnpm build`, then `pnpm exec playwright test` runs the three projects of ADR 0002 section 7 against `dist/`: `chromium-http` and `webkit-http` run the whole suite over a static server on a free loopback port, and `chromium-file` runs only the eight specs tagged `@file`, from a copy of `dist/` in a directory whose name has a space and a non-ASCII character, with every non-`file:` request aborted and recorded. Install the browsers once with `pnpm exec playwright install chromium webkit` (Playwright 1.66.0).

For a WOFF2 decoder control and the private Gentoo WebKit runner repair, see [the runner diagnosis](../docs/app/webkit-runner.md).

Output (traces, screenshots, the HTML and JSON reports, the requirement-coverage report) goes to `$APCY_E2E_OUT`, by default a fresh directory under the system temp directory; nothing is written into the repository. After a run, `APCY_E2E_OUT=<dir> node e2e/write-coverage.mjs` writes `requirement-coverage.json` and `node e2e/summarize.mjs` writes `summary.md`.

What the suite covers today, and what it does not:

- Checks 3, 4 and 6 choose an exam on Home and observe which questions and answers scripts load. Check 7 drives the loader, engine and [storage adapter](../docs/app/storage.md) through a test-only script, including blocked storage, two windows, reload and a file round-trip. Use `pnpm exec playwright test --trace on` to retain successful traces. The font check loads every vendored face by its relative URL from both `index.html` and `gallery.html`. It checks that each stylesheet source is a relative WOFF2 URL with no `local()`, and that no font request leaves `fonts/`.
- `expectBox`, `expectStyle`, `expectPixel` and `checkRequirement` read the certified specs in `specs/ui`. `APCY_REQUIREMENTS_DIR` names another directory; the self-tests use synthetic fixtures under `e2e/fixtures/`. `expectBox` also takes px-wh records ([width, height]). `expectStyle` and `expectPixel` compare hex-rgb records per channel. `checkRequirement` records a check of a requirement, a decision (`DEC-nn`) or a ruling (`R2`) that has no single value. Each helper fails if the id is not defined. Gallery tests carry their ids as tags. The helpers and report apply numeric or string overrides from `decisions.md` in that directory. Use a fenced YAML list as below. Each id must exist in the requirements and may be overridden once.

~~~yaml requirements
- {decision: DEC-01, id: FIXTURE-BOX, property: width, value: 104, tolerance: 2}
~~~

- Playwright's WebKit is not desktop evidence. The Tauri desktop smoke is B0.7.

Seeded failures: `APCY_E2E_SEED_FAILURE=<project>` makes the named project fail (the workflow offers it as a manual input), and `APCY_E2E_SEED_NINTH=1` registers a ninth, untagged spec that `chromium-file` must not run (checked by `scripts/e2e-projects.test.ts`).

## Desktop builds

Practice Exam ships as a single x86-64 Linux AppImage. On a Linux build host
with rootless Podman, configure the [kept input snapshot](scripts/desktop-alpine/README.md),
then run the release build from `app/`.

```sh
pnpm desktop:build
```

The script writes `Practice_Exam-release-x86_64.AppImage` under
`${APCY_DESKTOP_CACHE:-${XDG_CACHE_HOME:-$HOME/.cache}/apcy-desktop-linux}/out`.
The release profile is `dev.apcyprep.practice`. The web stage uses pinned Node
26.15.0 and pnpm 12.29.0. Alpine 3.25.1 uses its Rust and Cargo 1.100.1 packages.
Prepare the [reviewed render inventories](#release-exam-packaging-96) before
building. The release AppImage lists **Practice Exam 1** through
**Practice Exam 5** in order within each program on Home.

Run the complete candidate gate from the repository root.

```sh
tools/desktop-linux.sh
tools/desktop-linux.sh smoke
tools/desktop-linux.sh test
```

This builds both AppImages, checks the package and locked Rust crate notices
and exercises the [launch matrix](../docs/app/native-verification.md#alpine-appimage)
and 46-check development smoke. The fixture AppImage uses the separate
`dev.apcyprep.practice.dev` profile. The smoke and the normal app use a session
bus for single-instance enforcement.

For unbundled shell work, `pnpm desktop:dev-build` from `app/` still builds a
development executable using the host's Rust and WebKitGTK development tools.
`pnpm desktop:check-locks` checks lockfile drift in that developer path.
`pnpm test:desktop` covers config, release content, no-Python guards,
the [Rust notice gate](scripts/native-inventory.md) and the WebDriver harness.

AppRun paints on the CPU: it disables WebKit compositing and DMA-BUF, and the
AppImage carries no Mesa driver. See the
[native verification record](../docs/app/native-verification.md) for release trials.
