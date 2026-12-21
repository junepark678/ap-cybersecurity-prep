# 0005: Offline mathematical notation

- Status: accepted (2026-12-21), issue #342 (ME0.6)
- Applies to: formulas in schema-v2 content (directions, stems, choices, tables, diagram labels, explanations and
  rubric criteria), the v2 renderer, the annotation model over formulas, and the compiler and loader checks
- Room: clean. Every formula, fixture and word here is our own; no exam description, reference screenshot or other
  restricted material was read.
- Author: Claude Opus 5.5, as the ui-route owner of #342

## Summary

Formulas are drawn by the browser engine itself, as **native MathML Core**, laid out in the **Noto Sans Math** face that
ADR 0004 already vendors, with its OpenType MATH table. A small parser of our own reads a closed subset of TeX and
builds the MathML element by element. There is no typesetting library, no new runtime dependency, no new font and no
new notice. The compiler and the app loader reject any notation outside the subset. The app never fetches a font or a
script from the network, and works from `file://` and from the AppImage's WebKitGTK webview.

## 1. Typesetter

**Ruling.** Use the engine's MathML Core layout. `app/src/content/math.ts` parses the subset into a small tree, and
`app/src/render/math.ts` turns that tree into `<math>` elements with Preact's `h`. A token's text is always a child
string, and every attribute value is one of that file's constants. So no content string can become markup, a style or
an event handler. The renderer adds 34,209 bytes of minified JavaScript and 3,470 bytes of CSS. This was measured from
esbuild's metafile over the formula lab's bundle, built with the options `app/scripts/build-app.mjs` gives every
bundle, counting only the bytes of the renderer's own files. Of that JavaScript, the parser (`content/math.ts`) is
12,623 bytes. It is already in `app.js`, because the versioned loader checks formulas. The rest arrives when a screen
draws v2 content. The figures come from this command, run in `app/` after `node scripts/gen.mjs`; it writes nothing,
and prints each output's total and its bytes by file:

```sh
node --input-type=module -e "
import { build } from 'esbuild';
const { metafile } = await build({ entryPoints: ['src/gallery/math-lab.tsx'], bundle: true, format: 'iife',
  target: ['es2020', 'safari16.4', 'chrome111'], minify: true, legalComments: 'none', external: ['fonts/*'],
  outfile: 'math-size/gallery-math.js', write: false, metafile: true });
const files = ['src/content/math.ts', 'src/render/math.ts', 'src/render/VersionedBlocks.tsx',
  'src/render/versioned-plan.ts', 'src/text/math.ts', 'src/render/Math.css'];
for (const [output, { inputs }] of Object.entries(metafile.outputs)) {
  const bytes = Object.fromEntries(files.filter(file => inputs[file]).map(file => [file, inputs[file].bytesInOutput]));
  console.log(output, Object.values(bytes).reduce((sum, n) => sum + n, 0), JSON.stringify(bytes));
}"
```

**Reason.**

- **Policy.** ADR 0002's policy sets `style-src 'self'`, which blocks inline `style` attributes and `<style>` elements.
  Libraries that typeset into HTML spans size their boxes with exactly those (KaTeX writes `style="height:…"` on its
  spans; MathJax's HTML output injects style sheets). That is from general knowledge; neither library was spiked.
  Using one would mean weakening the policy, or rewriting its output. MathML needs neither: the engine sizes
  fractions, radicals, scripts and stretchy fences from the font's MATH table.
- **Engines.** The build already targets `chrome111` and `safari16.4`. Chromium has shipped MathML Core since
  version 109, and WebKit has drawn MathML for much longer.
- **Size.** Libraries in that family bring their own font sets and tens to hundreds of kilobytes of code. That is
  also general knowledge, not measured here.
- **Scope.** A renderer of our own draws only what the subset allows. It needs no `eval`, worker or network access.

**Candidates not chosen.**

- KaTeX: inline styles, its own fonts, and a dependency and notice to carry.
- MathJax: the same, and much larger.
- MathLive: an input field rather than a renderer, and ADR 0004 had already set it aside.
- Our own SVG or HTML box layout: it would reimplement what MathML Core does, and it has no accessibility tree.

## 2. Font

**Ruling.** Formulas use `font-family: var(--font-symbols), "Noto Sans Math", "Noto Serif", serif`. The face is
`app/src/assets/fonts/noto-sans-math/noto-sans-math-latin-400-normal.woff2`:

- 270,516 bytes, with 3,033 glyphs;
- an OpenType MATH table of 14,600 bytes, checked by reading the WOFF2 table directory and decompressing the table;
- its OFL notice already in `THIRD-PARTY-LICENSES.txt`.

Two characters the builder uses are not in its character map:

- U+2061 FUNCTION APPLICATION is default-ignorable and is never drawn.
- U+00AF MACRON, the mark of `\bar`, is drawn from the vendored Noto Serif next in the stack.

Prose inside `\text{…}` keeps the reading face.

**Reason.** ADR 0004 vendored this face for the calculator, and ADR 0002 forbids system and remote fonts. A math face
without a MATH table would leave the engine to guess radical and fence sizes. This one has the table.

## 3. Notation and where it may appear

**Ruling.** Content strings may hold inline formulas `\(…\)` and display formulas `\[…\]`. This applies to
directions, paragraphs, choices, table headers and cells, diagram labels, explanations and rubric criteria. The
`math-inline` and `math-display` blocks hold a bare `tex` and an optional `alt`.

Outside a formula, only those four delimiters are reserved, and any other backslash is literal. Inside a formula, a
backslash always starts a command.

The subset is closed:

- **Letters and digits.** Latin letters, digits and decimals, the Greek letters, `\mathrm`, and `\mathbb` of one
  capital letter.
- **Operators and relations.** The binary operators, relations, arrows, logic and set symbols, the dots, and primes.
- **Fences.** Fences with `\left…\right`.
- **Structures.** `\frac`, `\dfrac`, `\tfrac`, `\binom`, `\sqrt[n]`, and subscripts and superscripts.
- **Large operators.** `\sum`, `\prod`, `\int`, `\iint`, `\iiint` and `\oint`.
- **Functions.** The named functions. `\lim`, `\max`, `\min`, `\sup` and `\inf` take limits under them.
- **Spacing.** `\,`, `\:`, `\;`, `\ `, `\quad` and `\qquad`.
- **Text and accents.** `\text`, and the accents `\bar`, `\hat` and `\vec`.
- **Environments.** `matrix`, `pmatrix`, `bmatrix`, `Bmatrix`, `vmatrix` and `cases`. `cases` allows at most two
  columns.

The full list and its error cases are in `app/src/content/math-corpus.json`, which both implementations test
against.

Limits on a formula:

- 4,000 UTF-16 units;
- nesting depth 32;
- 20 rows and 20 columns.

Failures carry these codes:

- `math.syntax`
- `math.unsupported`
- `math.delimiter`
- `math.limit`

Each failure gives a UTF-16 offset, for a lone formula as for a content string. The compiler counts code points while
it parses and converts the whole offset to UTF-16 units once. It is reported at the field's path. The compiler
writes that path as a JSON pointer, for example `$/modules/0/items/7/stem/1/rows/0/1` or
`keys.m2/<id>/scoring/criteria/0/text`. The app loader names fields by ID, for example
`modules.m1.items.<id>.stem[1].rows[0][1]` or `keys.m2.<id>.criteria.<criterion>`.

Two rules keep the parsers in step where the input is odd:

- **Groups keep their kind.** Braces around one item leave that item as it is, and empty braces are an empty row,
  however deep the nesting. So `{\,}^2` is a script on a space and `\begin{matrix}{}\end{matrix}` is an empty
  matrix: both parsers refuse both.
- **Malformed text.** A formula holding an unpaired surrogate (for example an escaped `\ud800`) is not text. Both
  parsers refuse it with `math.syntax` at the surrogate's offset, never passing it on or leaving it to fail an
  encoder. The plan compiler reports any string holding one as `unicode.invalid` (#438), formula or not, and drops
  that string's `math.syntax`.

**Build-time rejection.**

- `apcy compile-plan` checks every field above through `tools/apcy/mathtex.py`, the Python mirror of the TypeScript
  parser. It writes no package when a check fails.
- The app loader checks the same fields again with `app/src/content/math.ts`, before it verifies asset hashes. A
  hand-edited or stale asset is therefore refused rather than shown to a student as source.
- Negative fixtures: `tests/fixtures/plans/invalid/math-explanation` and `math-rubric`, plus eleven fx-math cases in
  `tests/fixtures/plans/validation-cases.json`.

**Reason.** One closed list, enforced in two places, keeps a formula from reaching a student as raw source. It also
lets the speech and fallback text cover every construct. Symbolic algebra is out of scope: nothing evaluates a formula.

## 4. Reading order and fallback text

**Ruling.**

- **Spoken text.** Each `<math>` carries an `aria-label`. That is the block's authored `alt` when there is one;
  otherwise the renderer builds English speech from the tree, in reading order, from the templates in
  `app/src/text/math.ts`. For example: "the fraction a plus b, over 2, end fraction", "the limit as x approaches 0
  of", "the 2 by 2 matrix: row 1: …; end matrix", "piecewise: …; end piecewise".
  - A compound subscript ends with "end sub", as a compound power ends with "end power": `a_{n+1}` is "a sub n plus
    1, end sub", apart from `a_n+1`.
  - A limit function with both scripts reads both: "the limit as x approaches 0, with plus above, of". One with only a
    script above reads it as a limit above, as it is drawn, never as a power: `\max^{n}` is "the maximum, with n
    above, of".
  - A case whose condition opens with its own word, authored as text (`\text{if } x < 0`, `\text{otherwise}`,
    `\mathrm{when}`), gets no added "if". Nor does one whose text opens with punctuation (`\text{, otherwise}`),
    which follows its value directly: "1, otherwise" and `1, otherwise`. A mark with a digit straight after it in the
    condition's linear text opens a number or a ratio, not a clause (`\text{.5}`, `\text{,5}`, `\text{:5}`,
    `\text{.}5`), so it gets an "if" like any other condition: "1, if .5 is less than x" and `1 if .5 < x`, never
    `1.5 < x`. A character that draws nothing (a default-ignorable code point such as U+200B, U+2060, U+00AD or
    U+200E) between the mark and the digit does not part them. The speech and the linear text decide this alike,
    from the tree and the condition's linear text.
  - Authored text is one word only when it is letters and digits, or a decimal number: `T_{\text{max}}` is "capital T
    sub max", but `v_{\text{m/s}}` ends with "end sub".
  - Each script is spoken once, so speech takes time in proportion to the formula's size at any nesting depth.
  - Dictionary lookups use only a dictionary's own entries, so `\mathrm{constructor}` reads as its letters.
- **Tables.** Tables keep `<th scope="col">` headers.
- **Diagrams.** A flow diagram is a labelled group holding an ordered list of steps. A step that leads anywhere other
  than straight to the next one says where it leads.
- **Fallback.** Where the engine does not lay MathML out, the formula is drawn as its linear text instead, with the
  same spoken text, for example `x = (-b +- sqrt(b^2 - 4ac))/(2a)`. Parentheses follow the tree, not the look of
  the text: `\frac{1}{xy}` is `1/(xy)` and `\frac{1}{x}y` is `(1/x)y`. Authored text is one unit by the same rule
  as a spoken word: `\frac{3}{\text{kg}}` is `3/kg`, but `\frac{1}{\text{m/s}}` is `1/(m/s)` and
  `\frac{\text{a/b}}{\text{c/d}}` is `(a/b)/(c/d)`. The test is a probe `<mspace>` of fixed size,
  measured once per page. The linear text uses printable ASCII where possible. Relations without an ASCII
  equivalent keep their mathematical glyph, as do authored `\text` and rare blackboard letters.

## 5. Selection, highlights and the text model

**Ruling.**

- **Offsets.** A formula is one atomic run, whose model text is its source with its delimiters. Offsets therefore
  still index the package string, and do not depend on the engine or on layout.
- **Selection.** A selection that starts or ends inside a formula moves outward to the formula's edge. The DOM has no
  point inside a formula.
- **Highlights.** A highlight paints the whole formula as one mark. A quotation reads the formula's spoken text.
  The legacy sitting highlights through these rules. A versioned plan sitting does too, with the anchor, storage
  format and surfaces of ADR 0006 (#452).
- **Stale anchors.** A stored anchor whose end falls inside a formula is stale and paints nothing.
- **Choices.** Highlighting never selects a choice, and answers load only with the results. No pointer gesture that
  selects text inside a choice changes the answer or the choice's strike. A plain click and the keyboard still choose
  at once, with no wait for a second click. #447 settled the rule below.
  - **The whole gesture decides.** `choiceGestures` in `app/src/annotations/choice-gesture.ts` listens on the document,
    in the capture phase, for `pointerdown`, `pointermove`, `pointerup` and `click`, and for `selectionchange`. It sees
    every press, release and click before any choice does, wherever the release lands.
    - A press on a choice records the choice, its question's state read from the store, and the document selection.
      A press anywhere else ends any gesture and keeps nothing.
    - **A gesture is bound to (attempt, item, ownership, answer, struck).** The state a choice reports is all five: the
      attempt (an id, or the formula lab's attempt number), the item the choice answers, whether the window may change
      it (`readOnly`, as in a superseded window), the answer, and the struck choices. Any change to any of them between
      a press and a later click of the gesture supersedes the gesture, as below. This holds whatever the components do
      with their elements: a choice drawn again for another attempt or item reports the new one, and a window that
      loses or regains the attempt reports that (R33, R34, R35).
    - The press has selected text if the selection holds text that reaches into the press's choice, and either differs
      from the selection at the press, or the pointer moved, or the document's selection changed, while the press was
      held. This is judged at the release and again at the click that follows it. Pixel distance plays no part, so a
      1 px drag across a character boundary and a Shift-click that extends a selection both count. A drag that selects
      exactly the range already selected is a selection too, since the pointer moved (#452, ADR 0006 section 10). A
      click that does not move, and leaves a selection as it was, still chooses. Movement or a selection change after
      the release is not the press's. If WebKit's `selectionchange` timing proves unreliable, the movement decides.
    - The clicks of a double or triple click are one gesture while they stay on one choice. The click's `detail`
      counts them. The rule is the same when the click lands on the choice and when it lands on a common ancestor
      because the release was elsewhere.
    - **Compare and swap.** A gesture keeps two states of its question: `before`, from its first press, and `expect`,
      what its own clicks left. `expect` starts as `before`, and `choose` reads it from the store the moment a click
      of the gesture has applied its change. Each later click first reads the state through the choice's latest
      binding. If it no longer equals `expect`, the context changed or something else changed the answer or a strike:
      a key, a shell shortcut, assistive technology, a script, a strike or Undo control. The gesture is superseded. It
      puts nothing back, and none of its clicks choose from then on. That includes a press held while the change was
      made. Otherwise a press that selected text closes the gesture, puts the store back to `before` if it differs,
      and chooses nothing. No source of change is enumerated: anything that changes the store is seen, and anything
      that changes nothing, such as a toggle or Mark for Review, is not.
    - A click with `detail` 0 (assistive technology, a script, a key on a native control) always chooses. The one
      such click that is the gesture's own is the click a real `<label>` hands its native radio after the label's
      click goes through. WebKit sends it with `detail` 0, Chromium with the click's own count. It is expected once,
      only on that radio, and only until the task ends. A custom radio has no such click.
    - `pointercancel`, the window's `blur` and `visibilitychange` forget an unfinished press and gesture. So do the
      choices going away or showing another question, and then the click that ends the forgotten press chooses
      nothing, even when it lands on a choice now drawn for another question. A later press, or a click with `detail`
      0, is not affected.
    - The keyboard itself never selects text, so it never meets the selection rule. Arrow keys on a choice only move
      focus. A double click that selects nothing is two clicks as before, unless something else changed the answer
      between them. Read-only choices choose nothing and put nothing back.
  - **Contract for a choice component.** On every render, bind the choice's element with
    `choiceGestures.bind(element, { question, state, restore })`. `question` is a key for the question the choice
    answers. `state` reads the question's attempt, item, ownership, answer and strikes at the moment of the call, never
    from the last render, as plain data that compares equal when nothing changed. Its type requires the context
    (`ChoiceContext`: `attempt`, `item`, `readOnly`). `restore(before, now)` takes the answer and strikes from `now`
    back to `before` with the screen's own commands, and is only called in the same context. Every handler that
    activates a choice applies its change through `choiceGestures.choose(event, apply)`, which runs `apply` unless the
    gesture refuses the click. Call `choiceGestures.forget(question)` from the component that owns the choice
    elements, when they go or show another question. A layout effect keyed on the question does this. For a native
    label or radio inside the choice, the rule also cancels a refused click, so the control does not activate.
    - `ChoiceGroup` binds and chooses through the rule, so every screen that draws it gets the rule: the question
      screen, the plan lab, and #435's framed sitting. The screen passes `read`. `ChoiceGroup` has no hooks, so
      whatever draws it calls `useChoiceGestureCleanup(exam, number)`, as `Choices` and the plan lab do.
    - The question screen reads the engine, which applies each command at once: the attempt's id, the engine's
      `readOnly` and the answer and strikes. The item is the question drawn. The plan lab and the formula lab keep
      their work in component state, so they update a synchronous copy with every change and read that. The plan
      lab's attempt is the form, and its ownership the prompt's own `readOnly`. The formula lab's attempt is the
      attempt number, and it is never read-only.
    - #435's framed sitting reads its plan session. The attempt is the session's id and the item is the prompt drawn.
      Ownership is whether the session takes an edit to that item from this window now: the window owns the attempt,
      the attempt is not left or in error, and the item is the open prompt of its own part. The session applies an
      edit only after the edits queued before it, so the sitting keeps a synchronous copy of the answer and strikes
      until every edit has settled, and reads that.
    - The formula lab's labels bind the same way. Each radio answers through `choose` from its click, the click its
      label hands on included. `ChoiceOptions` owns the labels and forgets when they go, as on a change of layout.
    - Component keys are a second line of defence, used where they do not conflict with #342's box-reuse test
      (section 6). The question screen keys its column or right pane by question and its sitting screen by attempt.
      The plan lab and the framed sitting key each prompt's response by item. The formula lab keys `Question` by attempt, and its split
      layout keys the answer pane by item. The formula lab's column layout reuses the choice labels from one item to
      the next on purpose, so a formula's box outlives what it holds. There the tuple guards the gesture: the item in
      its state, and the click of a press that `forget` dropped when the item changed (R34).
  - **Transient state.** A plain click must choose at once, so the first click of a double or triple click chooses.
    The choice's `aria-checked` and selected style flip for the length of the gesture, and flip back when a later press
    selects text. No live region on these screens announces an answer, so nothing speaks the intermediate one. A
    screen reader could still voice the radio's checked state if the choice had focus. No screen reader was available
    to check speech.
  - **Limits.**
    - A press whose release is never followed by a click is judged but not acted on. Chromium and WebKit always send
      that click, to the common ancestor when needed, so this does not arise in the engines we test.
    - Chromium itself skips a label's activation when the click ends a text selection inside the label. WebKit does
      not. The rule gives both engines the same result.
    - Playwright's WebKit on Linux does not extend a selection from the stem into a choice by Shift-click. It
      collapses the selection, so that Shift-click is a plain click and chooses. Inside one choice it does extend,
      and the rule applies.
    - The comparison is of values, not of writes. If another writer leaves exactly the state the gesture's own clicks
      left (A to B, then something else to A and back to B), the gesture cannot tell and may put back its `before`.
      We accept this: the state it overwrites is the one the gesture made. Ownership is the same. A window that loses
      the attempt and takes it back within one press, with the answer as it was, lets the press choose. It began and
      ends as the owner.
    - Touch and pen presses go through the same listeners but are untested. The app targets desktop pointers.

These rules live in `app/src/render/dom-contract.ts` (`data-apcy-atom`, `data-apcy-say`) and
`app/src/render/highlights.tsx`.

## 6. Layout

**Ruling.**

- **Inline formulas.** An inline formula is a `<math>` box inside an inline run, and it does not wrap. A tall one
  makes its line taller. A highlight paints the `<math>` box rather than the run, so it fills all of a fraction or a
  matrix. The run is not an inline block: an inline block takes the engine's preferred width, and WebKit overestimates
  that after a root or a stretched fence, which left a gap of about 6 px per root before the next word. An inline
  `\frac` is text style, as in TeX; an author who wants a full-size fraction writes `\dfrac`, which fx-math does in
  its choices.
- **Inline formulas wider than a line.** An inline formula wider than a whole line of the box it sits in (a paragraph,
  a choice or a diagram label) becomes a box of the line's width that scrolls the formula sideways. Like a display
  formula's box, it then takes focus, is announced as a region and shades its hidden edge. One that fits stays an
  inline run. A formula in a table cell never scrolls on its own: the cell grows and the table's region scrolls. A
  diagram label whose content still overflows scrolls and takes focus the same way.
- **Display formulas.** A display formula is centred in a box of its own. When it is wider than its pane, the box
  scrolls sideways, starting at the formula's first character. In that case the box also takes focus and is announced
  as a region. Its hidden edge is shaded, because scroll bars are often hidden until used.
- **Measured before paint.** Every box that can scroll is measured in a layout effect, before it is first painted, and
  again when it or its line resizes. So a box that overflows is focusable as soon as it can be seen.
- **Measured again when its content changes.** A box outlives what it holds: a highlight redraws the run inside it as
  a mark, and the next question can put another formula in the same box. Any change inside the box moves its resize
  observer to the elements now there and measures again, before the change is painted. The browser tests highlight a
  short formula in a choice, take the highlight away, and move to a question whose formula in that choice's box is
  wider than the line.
- **Spacing.** The builder sets spacing where an engine's operator dictionary differs from TeX:
  - a thin space after a function name before a bare argument;
  - unary signs set close to what they sign;
  - a thin space after a comma, and none around a full stop;
  - a thin space after a large operator with limits;
  - primes drawn unraised after their base, because the face's ′ is already raised.

**Known engine differences.**

- Chromium draws about 5 px of space inside a square root, after its radicand; WebKit does not.
- Fine spacing, and the shapes of stretchy glyphs, differ between engines.
- Layout is the engine's, so pixel parity between Chromium and WebKit is not a goal. Structure is: the browser tests
  check stacking, radicals, limits, rows and fence stretch geometrically in both.

## 7. Offline operation, file URLs and the AppImage

**Ruling.**

- Formulas need nothing at run time beyond the page's own script and style sheet and the vendored face. That face is
  loaded by a relative URL with no `local()`, as ADR 0002 section 6 requires.
- Offline check 8 (`app/e2e/offline-subset.spec.ts`, the `chromium-file` project) also opens the development formula
  lab under `file://`, from a path with a space and a non-ASCII character. It checks:
  - the math face loaded from beside the page;
  - a fraction is stacked, so MathML is laid out;
  - no policy violation.
- Desmos is not embedded, and no online asset is used.

**Verification.**

- **Run for this decision.**
  - `app/e2e/math.spec.ts` on `chromium-http` and `webkit-http`.
  - The checks above on `chromium-file`.
  - The fixture renders in Playwright's Chromium and WebKit. WebKit ran in the cached Playwright 1.66 Ubuntu image
    with networking disabled, because the Gentoo host's WebKit lacks `libicudata.so.74`.
- **Not run here.**
  - Formulas inside a real AppImage. WebKitGTK builds MathML by default, but that is unverified in our AppImage.
  - ADR 0002 counts Playwright's WebKit as no desktop evidence, so the desktop smoke (`app/desktop-smoke/`, on the Tauri
    origin) should open a v2 screen that draws formulas once one exists.

## 8. Consequences

- `VersionedBlocks` (`app/src/render/VersionedBlocks.tsx`) is the one renderer for v2 content. The plan sitting screen
  from #339 still prints `paragraph` text and `math-*` `alt`/`tex` as plain text. Drawing those through
  `VersionedBlocks`, with `paragraphs()` for choices, is the follow-up that brings formulas to students.
- Adding notation means changing both parsers, the corpus, the speech and linear forms, and this ADR.
- The development formula lab (`dist/gallery-math.html`, not in release builds) reads the fx-math package compiled
  into `app/e2e/fixtures/plans/fx-math`. A unit test fails when that copy is stale. Its split divider keeps the
  position it is moved to, so the browser tests resize the panes to both limits (DEC-39) and check the formulas there.
