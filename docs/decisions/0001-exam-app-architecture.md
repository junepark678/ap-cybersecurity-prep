# 0001: Exam-app architecture

Amended by [0002 (Tauri 2 desktop shell)](0002-tauri-desktop-shell.md) and
[R17 in #21](ui-unknowns.md#section-starts) for the transition out of the break. Section 12 is extended by the
[amendment of 2026-12-25](#amendment-2026-12-25-the-trainer-522) for the Trainer.

- Status: accepted (2026-12-17), issue #70
- Applies to: every issue in series B
- Room: clean. Written from the repository at `2cd7a00`, issues #4 and #70 to #97, and general knowledge. No reference material was read.
- Authors: Claude Fable 5.2 and GPT-6.3 Astra answered independently; the orchestrator reconciled them (section 15). Fable's answer is the base because it carries spike evidence.

## Summary

The app is a static site that runs from `file://` with no network. TypeScript is bundled by esbuild into one classic script and one stylesheet. Preact renders the screens. Exam data arrives as script files that register JSON on one global. A sitting is a UI-free engine whose snapshot is kept in `localStorage`. Timers are wall-clock deadlines. A throwaway spike confirmed the approach in Chromium (section 14).

## 1. Language and build

**Ruling.** TypeScript in strict mode, bundled by esbuild called from `app/scripts/build.mjs`: `format: iife`, `target: es2020`, one entry, output `dist/app.js` and `dist/app.css`. `tsc --noEmit` type-checks; esbuild does not. No code splitting and no dynamic `import()`. Vite is present only as Vitest's engine.

**Reason.** Module scripts and dynamic import are blocked from `file://` (spike), and a direct esbuild call cannot emit one by accident.

- The Node project is rooted at `app/`. Package manager: pnpm, pinned in `packageManager`. Node 24 or later; CI pins the major in `app/.node-version` and installs pnpm with its setup action.
- Two build modes. `pnpm build` is the development build: fixtures, the gallery entry, a source map inside `dist/` with sources embedded. `pnpm build:release` is the production build: released exams only, no fixtures, no gallery, no source map.
- Output is deterministic: no content hashes in file names, no timestamps, sorted inputs.
- `index.html` is a static template copied to `dist/`. It contains two classic script tags, `exams/catalog.js` then `app.js`, and one stylesheet link.
- The app exposes one global, `APCY_DATA`, and nothing else. There are no test hooks in the bundle. Playwright controls time through its clock API and seeds state by writing storage records before load.
- TypeScript needs an ambient declaration for `*.css` side-effect imports.
- `index.html` carries a content security policy meta tag: `default-src 'none'; script-src 'self'; style-src 'self'; font-src 'self'; img-src 'self'; connect-src 'none'; base-uri 'none'; form-action 'none'`. In Chromium over `file://` it allows the app and blocks inline script and `eval` (spike). It stays only if the Firefox and WebKit smoke jobs pass with it.

## 2. View layer

**Ruling.** Preact 11, bundled, with hooks and the automatic JSX runtime. No `preact/compat`, no signals, no router, no state library.

**Reason.** A small component model that parallel UI issues share, and JSX is what the text-catalogue lint rule inspects.

- The screen shown is a function of the engine's phase. The app pushes no history entries and reads no URL.
- Screens read state through one hook, `useEngineState(selector)`, and change it only by dispatching commands.
- DOM under a Preact root belongs to Preact. No other module mutates it. Annotation painting is therefore a rendering input (the renderer splits text runs from anchors) or uses the CSS Custom Highlight API; B2.3 chooses between those two.
- The response editor mounts in a host element that Preact renders once and never diffs inside.
- No HTML-string sinks anywhere: no `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `dangerouslySetInnerHTML` or `document.write`. A lint rule enforces this.

## 3. Styling

**Ruling.** Plain CSS with custom properties generated from the design tokens. No utility framework, no CSS-in-JS, no preprocessor, no CSS modules.

**Reason.** Every token must trace to a requirement id, and computed styles must be easy to assert.

- `src/styles/` holds `tokens.css`, `base.css` and `fonts.css`. Component and screen styles sit beside their component and are imported from it; esbuild concatenates them into `app.css`.
- Class names carry the component name as prefix (`Pill`, `Pill--primary`, `Pill__label`).
- Cascade layers in this order: `reset, tokens, base, components, screens`.
- Measured values are in `px`. Inline styles are allowed only for computed geometry, set through Preact's style object.

## 4. Exam data

**Ruling.** Each exam ships as two script files, `exams/<exam-id>.questions.js` and `exams/<exam-id>.answers.js`, plus one `exams/catalog.js`. Each file assigns one entry on `APCY_DATA`. The catalogue is loaded by a static script tag; question and answer files are injected on demand.

**Reason.** `fetch` and XHR of a sibling file fail from `file://` (spike), and on-demand injection makes "answers load only at results" a checkable fact.

File template, exactly:

```js
(function(r){r["exam-1/questions"]=JSON.parse("...");})(self.APCY_DATA=self.APCY_DATA||{});
```

- Keys: `catalog`, `<exam-id>/questions`, `<exam-id>/answers`.
- The JSON travels inside a string literal passed to `JSON.parse`, so a `__proto__` key cannot alter a prototype. The build escapes every non-ASCII character and every `<` as `\uXXXX`, so the files are pure ASCII.
- Each entry is an envelope: `format`, `kind`, `exam_id`, `exam_hash`, `schema_version`, `payload`. The loader checks the envelope before the payload, and checks that an answers file carries the same hash as its questions file. Unknown versions, unexpected ids, mismatched hashes, duplicate or missing registrations and invalid payloads are rejected with readable catalogue messages.
- The catalogue lists, per exam: `id`, `title`, `order`, `hash`, `question_count`, and the two file paths. It contains no keys, scoring rules or explanations.
- The loader injects a script element and resolves on `load` if the key is present. It rejects on `error` (file missing) or when the key is absent (file did not register).
- The exam hash is read from the package. The browser never computes it.
- Shape validation is generated at build time from `schemas/` with Ajv standalone code, and types are generated from the same schemas. Referential checks are hand-written. Both are tested against `schemas/samples/`. The question-only schema rejects answer and review fields anywhere outside the answers object.
- Figures are copied to `dist/exams/<exam-id>/figures/` and shown with `<img>` and the package's alternative text. Figure files must be self-contained SVG.
- The wrapping is done by the app build from the exam-package JSON that `apcy compile` produces.
- Neither snapshots nor exported attempts contain the answer key. References to loaded answer data are dropped when leaving results.

## 5. Persistence

**Ruling.** `localStorage`, behind the adapter interface of B0.5. Keys: `apcy:v1:index` and `apcy:v1:attempt:<attempt-id>`. When storage is unavailable the sitting runs in memory and the home and setup screens say so.

**Reason (amended by [0002 §4](0002-tauri-desktop-shell.md#4-storage)).** The browser spike found synchronous storage available from `file://` in Chromium. Disk commit can follow later. A `pagehide` flush is best effort.

- The capability probe wraps the property access itself. `localStorage` can be `null`, can throw on access, or can throw on write.
- Chromium gives all local files one shared storage area (spike). The app therefore touches only keys with its own prefix, never calls `clear()`, and treats two copies of the app in different folders as one app; the exam-hash check covers a mismatch.
- Budgets are warning thresholds, not limits, in UTF-16 code units as stored: 400,000 per attempt record and 2,500,000 for all app records, about half the measured quota of 5.24 million. Crossing either shows a notice advising export of completed attempts. Never truncate a response or silently delete an attempt to enforce a budget.
- An oversized or failing write never loses an edit: the latest state stays in memory, the save indicator shows `failed`, export remains available, and the write is retried. A formatted-response stress case (20,000 characters alternating marks, the worst case for `ResponseDoc` size) is part of the B0.6 tests.
- Caps that make the record budget hold: 20,000 characters per response part, 400 annotations per attempt, 250 characters per note. A1.9 may set a lower response limit.
- Durable changes are coalesced to at most one ordinary write per 250 ms. Phase changes, exit and visibility loss force a flush. Commit editor input before a response locks or the screen changes. The durability bound includes the web engine's commit delay in addition to the 250 ms window.
- Records carry monotonically increasing revisions and a per-window writer id; a superseded window becomes read-only (B0.6 owns the rule and documents any residual race).
- A failed write leaves earlier records readable (spike), keeps the latest state in memory, retries on the next eligible event, and reports `failed`.
- Attempt ids come from `crypto.getRandomValues`.
- Attempt export uses a Blob and an anchor with `download`; this works from `file://` in Chromium (spike). Moving or copying the distribution may make earlier records unavailable in some browsers; export and import provide portability.
- Not relied upon, though present in Chromium: IndexedDB, Web Locks, BroadcastChannel. The `storage` event crosses local pages (spike) and may be used as a hint; the revision rule of B0.6 is the authority.
- Save indicators and completion messages reflect actual storage status, including memory-only completion.

## 6. Timers

**Ruling.** Each running timer is an absolute deadline in epoch milliseconds, read against an injected clock that defaults to `Date.now()`. Remaining time is recomputed on every tick, on `visibilitychange`, on `pageshow` and after restore.

**Reason.** A deadline survives reload, sleep and timer throttling; a count of ticks survives none of them.

- The shell owns the ticker (about every 250 ms) and calls the engine's `tick` command. The engine has no timers of its own.
- `dispatch` reconciles elapsed time before applying any command: if a deadline has passed, the automatic transition is applied first and a later time-sensitive command (a response edit, selection, navigation or early-end confirmation) is rejected with `timeExpired`. Input that reached the engine before the deadline is kept; the editor flushes pending input on every keystroke batch so nothing typed before expiry is lost.
- Nothing may count ticks. Playwright's `fastForward` fires a repeating timer once for the whole jump (spike).
- `remainingSeconds = ceil(remainingMs / 1000)`, never below zero. Time is up when `remainingMs <= 0`. The five-minute state begins when `remainingSeconds <= 300`; it forces the timer visible and is emitted once per section.
- The engine keeps the largest clock value it has observed, in the snapshot. Effective time is the larger of that and the clock, so a clock moved backwards never adds time.
- Timer modes: `deadline`, `frozen` (a stored remainder, for an exit ruling that freezes) and `untimed`.
- Transitions missed while the page was hidden or closed are applied in order at the next observation, with each deadline anchored as B0.5 specifies. Restore never crosses a transition that requires a student action.
- Only Section I has an intro. Its clock starts with the full configured duration when `beginSection` opens question 1.
- Section I expiry anchors the scheduled break to the Section I deadline. A confirmed early end anchors it to confirmation time. Skip Break is available immediately (constraint 8, R17). At zero, Resume Testing Now replaces it and the screen waits.
- Either action opens the Section II working view at part A and starts its full clock in the same transition. Ignore repeated or competing break commands after the first successful action. [UI-FLOW-17 and UI-BRK-08](../../specs/ui/flow-tools-section-2.md#33-section-clocks) retire the Section II intro.
- Section II cannot return to Section I. An unscheduled break leaves the section clock running. Section II expiry locks responses and finishes the attempt.

## 7. Dependencies

**Ruling.** The lists below are complete. A new runtime dependency needs an amendment to this record. No dependency may be a clone or reimplementation of the reference exam app. Allowed licences for anything shipped: MIT, ISC, BSD-2-Clause, BSD-3-Clause, Apache-2.0, 0BSD; fonts: OFL-1.1 or Apache-2.0.

**Reason.** Redistribution is contemplated, so everything shipped must be permissive and its notice must travel with `dist/`.

Shipped in `dist/app.js`:

| Package | Range | Licence | Use |
|---|---|---|---|
| preact | ^11.3.0 | MIT | view layer |
| prosemirror-model | ^1.25.13 | MIT | response editor |
| prosemirror-state | ^1.4.4 | MIT | response editor |
| prosemirror-view | ^1.44.4 | MIT | response editor |
| prosemirror-transform | ^1.13.0 | MIT | response editor |
| prosemirror-commands | ^1.7.2 | MIT | response editor |
| prosemirror-history | ^1.5.3 | MIT | undo and redo |
| prosemirror-keymap | ^1.2.3 | MIT | editor shortcuts |
| orderedmap | ^2.1.1 | MIT | transitive |
| rope-sequence | ^1.3.4 | MIT | transitive |
| w3c-keyname | ^2.2.8 | MIT | transitive |
| ajv | ^8.20.0 | MIT | runtime helpers used by the generated validator |
| fast-deep-equal | ^3.1.3 | MIT | transitive of the above |

Development only:

| Package | Range | Licence | Use |
|---|---|---|---|
| typescript | ~6.0.3 | Apache-2.0 | type-check |
| esbuild | ~0.28.2 | MIT | bundler |
| vitest | ^5.1.2 | MIT | unit tests |
| jsdom | ^31.3.0 | MIT | DOM environment for unit tests |
| @testing-library/preact | ^3.2.6 | MIT | component tests |
| @playwright/test | ~1.66.0 | Apache-2.0 | browser tests |
| eslint | ^10.17.0 | MIT | lint |
| typescript-eslint | ^8.76.0 | MIT | TypeScript parser and rules |
| prettier | ^3.10.3 | MIT | formatting |
| json-schema-to-typescript | ^16.0.0 | MIT | types from `schemas/` |
| @types/node | ^26.6.12 | MIT | build-script types |

Versions and licences are as the npm registry reported them on 2026-12-17.

- TypeScript is held at 6.0 because typescript-eslint 8.76 accepts only versions below 6.1. Revisit when it accepts 7.
- `eslint-plugin-react` is not used: its peer range stops at ESLint 9. Three local rules under `app/eslint-rules/` replace it: no literal text in component markup, no HTML-string sinks, and import boundaries (built-in `no-restricted-imports`).
- The rich-text library is ProseMirror, restricted to a schema of paragraphs with an indent level, and the marks bold, italic, underline, superscript and subscript. Pasted content is parsed through that schema, which discards everything else. At least twenty undoable edits, keyboard operation and composition input are supported.
- The engine stores responses in our own format, `ResponseDoc` (`{v, paragraphs: [{indent, runs: [{text, marks}]}]}`). Only `src/editor/` knows ProseMirror. The results view renders `ResponseDoc` with Preact.
- A paste toolbar button cannot read the clipboard without a permission prompt. B3.5 handles the refusal honestly.
- The build writes `dist/THIRD-PARTY-LICENSES.txt` from the licence files of everything shipped, and fails if a shipped package's licence is outside the allowed list.

## 8. Fonts

**Ruling.** Font families are those the clean spec names for its type roles, and each must be under OFL-1.1 or Apache-2.0. They are vendored as WOFF2 under `app/src/assets/fonts/<family>/` with the licence file and a note of the release they came from, and copied to `dist/fonts/`. No CDN and no `local()` sources.

**Reason.** The app must look the same on every machine with no network, and the fonts must be redistributable.

- Three roles as tokens: `--font-ui`, `--font-reading`, `--font-code`. Until the spec names families they resolve to system stacks, and nothing is vendored.
- If the spec's source for a role is not open-licensed, that is a gap for A1 to close by naming an open family.
- `font-display: block`. Tests wait for `document.fonts.ready`.
- Faces are referenced by relative URL from `app.css`. If the Firefox or WebKit smoke job shows a face failing to load from `file://`, the faces move into the stylesheet as data URIs (both forms load in Chromium, spike); that change also adds `data:` to `font-src` in the policy tag and is tested under the shipped policy.

## 9. Tests

**Ruling.** Vitest for units; Playwright for browsers. R13 is fixed: Chromium is the required browser in CI; Firefox and WebKit run as non-blocking smoke jobs.

**Reason.** One fast runner for logic, one real-browser runner for layout and offline proof.

- Unit tests sit beside their source as `*.test.ts(x)`. Engine tests run in the `node` environment, which proves the engine touches no DOM. Component, render and annotation tests run in jsdom.
- End-to-end tests live in `app/e2e/` and run against built output both over a local static server and directly from `file://` (path with spaces and non-ASCII characters), with any network request failing the test.
- No screenshot baselines are committed. Conformance is asserted on boxes and computed styles; screenshots are evidence.
- Playwright writes screenshots, traces and reports outside the repository tree (`APCY_E2E_OUT`, default a folder under the system temp directory), because `apcy guard` rejects raster files in the tree.
- Required robustness cases: reload at each durable phase, blocked storage, quota failure, competing windows, backward clock movement, sleep across deadlines, a double Skip and concurrent Skip/Resume, and answer scripts absent throughout the sitting.

## 10. Honesty about answers

**Ruling.** Answer data ships in plain text in `dist/exams/<exam-id>.answers.js`. The app loads it only when results open, and no exam screen reads it. Nothing in the app or its documents claims the answers are hidden from someone who opens the files. `app/README.md` says so in one sentence. No obfuscation or encryption.

**Reason.** A static offline app cannot keep a secret from its own user, and pretending otherwise would be a false claim.

## 11. Engine interface sketch

**Ruling.** The engine is a plain TypeScript store. Commands are plain data passed to one `dispatch`. State is immutable and replaced on change. B0.5 may refine payloads but keeps these names, or amends this section.

**Reason.** Data commands can be logged, replayed and table-tested, and set-style commands are idempotent by construction.

```ts
type SectionId = 'I' | 'II';
type OptionId = 'A' | 'B' | 'C' | 'D';

type Phase =
  | { kind: 'home' }
  | { kind: 'setup'; examId: string }
  | { kind: 'sectionIntro'; section: 'I' }
  | { kind: 'question'; section: SectionId; index: number } // Section II: index is the part
  | { kind: 'review'; section: SectionId }
  | { kind: 'unscheduledBreak'; section: SectionId; returnTo: 'question' | 'review' }
  | { kind: 'break'; ended: boolean }
  | { kind: 'finished' }
  | { kind: 'results' };

type Timer =
  | { mode: 'deadline'; deadline: number }
  | { mode: 'frozen'; remainingMs: number }
  | { mode: 'untimed' };

interface SectionState {
  status: 'notStarted' | 'running' | 'ended';
  index: number;
  timer: Timer;
  remainingSeconds: number | null;
  timerHidden: boolean;
  fiveMinuteReached: boolean;
  fiveMinuteNoticeDismissed: boolean;
  endedBy: null | 'timeUp' | 'student';
}

interface PracticeOptions { // defaults set by B3.1
  timing: 'standard' | 'extended' | 'untimed';
  allowEarlyEnd: boolean;
  breakMinutes: number;
  clockOnExit: 'runs' | 'freezes';
} // untimed sections always permit a confirmed end, whatever allowEarlyEnd says

interface EngineState {
  phase: Phase;
  readOnly: boolean;
  attempt: null | {
    id: string; examId: string; examHash: string;
    studentName: string; options: PracticeOptions;
    sections: Record<SectionId, SectionState>;
    questions: Record<number, { selected: OptionId | null; eliminated: OptionId[]; marked: boolean }>;
    annotations: Record<string, unknown>;   // scope id to payload owned by B2.3
    responses: Record<string, ResponseDoc>; // part id to response
    break: { deadline: number | null; ended: boolean; skipped: boolean };
    prefs: { eliminatorMode: boolean; dividerRatio: number | null; lineReader: boolean };
    results: null | Results;
    lastObservedNow: number;
  };
}

type Command =
  | { type: 'openSetup'; examId: string }
  | { type: 'cancelSetup' }
  | { type: 'startAttempt'; studentName: string; options: PracticeOptions }
  | { type: 'beginSection' }
  | { type: 'goToQuestion'; index: number }
  | { type: 'next' }
  | { type: 'back' }
  | { type: 'openReview' }
  | { type: 'endSection'; confirmed: true }
  | { type: 'selectOption'; question: number; option: OptionId }
  | { type: 'clearOption'; question: number }
  | { type: 'setEliminated'; question: number; option: OptionId; eliminated: boolean }
  | { type: 'setMarked'; question: number; marked: boolean }
  | { type: 'setAnnotations'; scope: string; payload: unknown }
  | { type: 'setResponse'; part: string; doc: ResponseDoc }
  | { type: 'setTimerHidden'; hidden: boolean }
  | { type: 'dismissFiveMinuteNotice' }
  | { type: 'setPref'; key: 'eliminatorMode' | 'dividerRatio' | 'lineReader'; value: boolean | number | null }
  | { type: 'startUnscheduledBreak' }
  | { type: 'endUnscheduledBreak' }
  | { type: 'skipBreak' }
  | { type: 'resumeAfterBreak' }
  | { type: 'exitToHome' }
  | { type: 'openResults'; answers: AnswersData }
  | { type: 'scoreCriterion'; criterion: string; value: 0 | 1 | null }
  | { type: 'tick' }
  | { type: 'setReadOnly'; readOnly: boolean }       // storage adapter: another window took over
  | { type: 'continueHere'; snapshot: Snapshot };     // take over after the adapter reloaded the newest record

type RejectReason =
  | 'wrongPhase' | 'outOfRange' | 'sectionLocked' | 'notAllowedByOptions'
  | 'needsConfirmation' | 'timeExpired' | 'readOnly' | 'invalidPayload';

type Result = { ok: true } | { ok: false; reason: RejectReason };

type EngineEvent =
  | { type: 'changed' }
  | { type: 'phaseChanged'; from: Phase; to: Phase; cause: 'command' | 'timeUp' | 'restore' }
  | { type: 'positionChanged'; section: SectionId; index: number }
  | { type: 'answerChanged'; question: number }
  | { type: 'eliminationChanged'; question: number }
  | { type: 'markChanged'; question: number }
  | { type: 'annotationsChanged'; scope: string }
  | { type: 'responseChanged'; part: string }
  | { type: 'timerChanged'; section: SectionId }
  | { type: 'fiveMinuteReached'; section: SectionId }
  | { type: 'timeUp'; section: SectionId }
  | { type: 'breakEnded' }
  | { type: 'prefChanged'; key: string }
  | { type: 'scoreChanged' }
  | { type: 'commandRejected'; command: Command['type']; reason: RejectReason };

interface Engine {
  getState(): Readonly<EngineState>;
  dispatch(command: Command): Result;
  subscribe(listener: () => void): () => void;
  on<T extends EngineEvent['type']>(type: T, handler: (e: Extract<EngineEvent, { type: T }>) => void): () => void;
  snapshot(): Snapshot;
  restore(snapshot: Snapshot): Result;
}

declare function createEngine(deps: {
  clock: { now(): number };
  newId(): string;
  getQuestions(examId: string): QuestionPackage | undefined;
}): Engine;
```

- Guard refusals return a result and emit `commandRejected`; they do not throw.
- The engine is synchronous. Loading answers is the shell's job; it passes them in `openResults`. Unscored, zero and one are distinct criterion states, and the full-exam composite is withheld until all 14 criteria have decisions.
- Storage statuses (`saved`, `pending`, `failed`, `unavailable`, `superseded`) are the adapter's events, not the engine's. On `superseded` the adapter dispatches `setReadOnly`; the shell's "continue here" action has the adapter reload the newest record and dispatch `continueHere` with it, which restores it and clears read-only. Every other command is rejected with `readOnly` while read-only.

## 12. Directory layout and module boundaries

**Ruling.** The tree below. A module imports only from the directories its line names; lint enforces it.

**Reason.** Parallel issues need to know where their files go and what they may depend on.

```text
app/
├── scripts/          build, code generation and licence-notice scripts (Node)
├── eslint-rules/     the three local lint rules
├── e2e/              Playwright specs and helpers
├── dist/             build output; git-ignored
└── src/
    ├── contracts/    DOM-free shared types: ResponseDoc, Snapshot, Results; imports nothing of ours
    ├── engine/       the sitting model: no DOM, no Preact; imports contracts and content types
    ├── content/      package types, generated validator, script-tag loader; imports contracts
    ├── storage/      storage adapters and attempt files; imports engine types
    ├── render/       content blocks to Preact, text offsets, annotation painting; imports content, text
    ├── annotations/  selection to anchor and back; DOM but no Preact; imports render's DOM contract
    ├── editor/       ProseMirror adapter converting to and from contracts' ResponseDoc; the only importer of ProseMirror
    ├── components/   primitive components; imports text, styles, assets
    ├── screens/      one folder per screen; imports every module above, shell/hooks, text, styles and assets; never another screen
    ├── shell/        app root, phase-to-screen switch, ticker, keyboard dispatcher, hooks; imports every other module except screens' internals and testing/, including text, styles and assets
    ├── text/         the catalogue of every user-visible string, by id
    ├── styles/       tokens, base and font-face style sheets
    ├── assets/own/   icons and illustrations we drew, as SVG
    ├── assets/fonts/ vendored font files with their licences
    └── testing/      fake clock, fake store, snapshot fixtures; imported by tests only
```

- Entry points: `src/main.tsx`, and `src/gallery.tsx` in development builds.
- `app/` also holds `package.json`, the lock file, `tsconfig.json`, `eslint.config.js`, `vitest.config.ts`, `playwright.config.ts`, `index.html` and `gallery.html`.
- `src/content/generated/` is produced by `pnpm gen`, is git-ignored, and is a prerequisite of lint, type-check, test and build.
- The text catalogue is one typed object of id to string with `{name}` placeholders, read through `t(id, values)`.

## 13. Minimum supported viewport

**Ruling.** Supported: 1280×768 CSS pixels and larger. Floor: 960×540. The app never blocks a sitting and never pauses a clock because of window size.

**Reason.** 1280 and 768 are the smallest width and height among the required test viewports, and 960×540 is the reference viewport at 200% zoom, which B2.7 requires to stay usable.

- At 1280×768 and above, spec-conformance assertions apply at the three test viewports.
- Between the floor and 1280×768, the layout is compact: bands stay fixed, content scrolls, no control is clipped or overlapped.
- Below the floor, the app root keeps a minimum size of 960×540, the page scrolls, and a one-line dismissible notice suggests a larger window or less zoom.
- The setup screen shows an advisory when the window is below 1280×768.
- Zoom is tested from 80% to 200% by shrinking the effective CSS viewport (960×540 at 200%), not by device scale factor alone.
- Touch and phone layouts are not supported.

## 14. Spike

A throwaway spike was built outside the repository and is not merged. It was a Preact app with a ProseMirror editor and a build-time-generated validator, bundled by esbuild 0.28.2 as one IIFE script and one stylesheet, with a catalogue and three data files in the section 4 format. It was opened by `playwright-core` 1.66.0 in Chromium 159.0.8154.6 (new headless mode, Linux) from a folder whose path contains a space, an accented letter and Hangul, with the network blocked three ways. The only URLs requested were `file:` URLs.

| Check | Result |
|---|---|
| Lists both fixtures | 8 and 60 questions |
| Module scripts in the page | none |
| Answers file before results | not loaded; loaded on request |
| Missing data file | `error` event, catchable |
| `</script>` and markup-like text in data | shown as text; nothing ran |
| `__proto__` key in data | no prototype change |
| `fetch` and XHR of a sibling JSON file | rejected (origin `null`) |
| `<script type="module">` and dynamic `import()` | blocked |
| Policy meta tag | app runs; inline script and `eval` blocked |
| Fonts by relative URL and by data URI | both load |
| Editor | typing, bold, undo and JSON output work |
| Blob download | file saved with the given name |
| Playwright clock | 80 minutes advanced in 5 ms; a 250 ms interval fired once |
| Bundle | `app.js` 236,413 bytes minified, 75,218 gzipped |

Local storage from `file://` in Chromium: available (`self.origin` is `null`, secure context); shared between local files, including a copy in another folder; durable across reload and restart; quota about 5.24 million UTF-16 code units, with `QuotaExceededError` leaving earlier records readable; `null` (no exception) when disabled by flag, and the app still listed both fixtures.

Not verified: Firefox and WebKit storage scoping, font loading by relative URL, and handling of the policy tag from `file://`. The B0.3 smoke jobs settle these.

## 15. Reconciliation

Both answers independently recommended the same architecture: esbuild IIFE output, bundled Preact, plain CSS on custom properties, separately registered question and answer scripts with answers loaded only at results, versioned `localStorage` with an in-memory fallback, injected wall-clock deadlines with a high-water mark, a bundled ProseMirror editor behind our own response format, Vitest and Playwright under R13, a 1280×768 supported desktop size with no lockout, and no claim that answers are secret. No council was needed.

Differences and how they were resolved:

1. **Versions.** Astra proposed Preact 10 and TypeScript 5.9; Fable proposed Preact 11 and TypeScript 6.0, verified against the registry and the spike. Fable's versions stand.
2. **Fonts.** Astra preferred embedding fonts as data URIs; Fable preferred relative URLs with data URIs as the fallback. Both load in Chromium; relative URLs stand, with the fallback if a smoke job fails.
3. **Viewport floor.** Astra gave no hard floor; Fable added 960×540 to match 200% zoom. Fable's floor stands.
4. **Additions taken from Astra** include exactly-once Skip/Resume (section 6, amended under R17), 250 ms write coalescing, revisions, writer ids and forced flushes (section 5), storage-status-accurate completion messages (section 5), dual serving modes and the robustness case list in tests (section 9), the question-only schema rejecting answer fields (section 4), and distinct unscored/zero/one criterion states (section 11).
5. **Storage budgets.** Astra proposed 512 KiB per attempt and 2 MiB total as warning thresholds; Fable proposed hard caps of 400,000 and 2,500,000 code units. Fable's numbers stand (measured against the 5.24 million quota), but as warning thresholds per Astra, with no lost edits (section 5).
6. **Catalogue delivery.** Astra embedded the catalogue in the app bundle; Fable ships `exams/catalog.js` as a separate static script. Fable's stands: the release build can swap exams without rebuilding the app, and the spike exercised it.
7. **Registration.** Astra used `registerQuestions`/`registerAnswers` functions on a scoped namespace; Fable assigns keyed entries on `APCY_DATA` parsed from a string literal. Fable's stands: the spike showed it immune to `__proto__` keys and markup in data.
8. **Engine vocabulary.** Fable's command and event names stand (section 11). Astra's `setReadOnly` and `continueHere` were added for storage takeover, and Astra's reconcile-before-dispatch rule was added to section 6.
9. **File name.** `docs/decisions/0001-exam-app-architecture.md` replaces the `app-architecture.md` name in #70.

## Amendment 2026-12-25: the Trainer (#522)

The user asked on 2026-12-25 for personalized practice, an Android app and progress synchronized through Syncthing. [0010](0010-trainer.md) holds the decisions. This adds to section 12 and leaves the rest of the tree as it is:

```text
app/src/
├── trainer/          log, learner model and picker: pure, no DOM, no Preact; imports contracts, native/types, types from content/generated and its validators
├── sync/             the sync pass: no Preact; imports trainer, native
├── native/           the bridge to our Rust and Kotlin commands: no Preact; imports nothing of ours; the only importer of @tauri-apps/api/core
├── screens/trainer/  the Trainer's screens; imports trainer, components, render, text, styles and assets, never the exam engine, storage or content
├── shell/trainer-host.tsx   opens the Trainer in the desktop app; imports anything the shell may
├── text/trainer.ts   the Trainer's words
└── main-trainer.tsx  entry point of the build that holds the Trainer alone; imports anything
```

- The exam engine and storage never import the Trainer. Only `shell/` reads finished mock results on its behalf. Lint enforces both.
- Section 7: `@tauri-apps/api` (Apache-2.0 or MIT) joins the shipped packages when the first native command lands (#537), pinned exactly.
- Section 13 keeps its floor for the mock exams. The Trainer has its own layouts for phone and desktop, down to 320 CSS px (0010 section 2.5).
