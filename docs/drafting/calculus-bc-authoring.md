# Calculus BC: authoring conventions for form 1 multiple choice

Owned by BCD0.4 (#355). It sets how a Calculus BC multiple-choice question is written down, drawn,
machine-checked, projected and checked for duplicates, so the other forms and the other 34 slots of
`bc-1` can be drafted the same way. The plan itself is frozen in `blueprints/calculus-bc/` and its
rules are in [`calculus-bc-blueprint-rules.md`](calculus-bc-blueprint-rules.md); nothing here edits
either. Each decision below states the choice, the reason and the alternative that was rejected.

Everything is original: the figures are generated from specs written for this project, the
questions are written from the blueprint's slot (representation, family, answer form, check,
fingerprint) and general calculus, and no published question is reproduced, adapted or renumbered.
Python here is development tooling only; nothing in this chapter ships in the app.

## What lives where

| Path | What it is |
|---|---|
| `items/calculus-bc/<form>/<slot id>.yaml` | the source record of one question (schema `bc-item`) |
| `items/calculus-bc/<form>/figures/<slot id>.fig.yaml` | the figure spec (schema `bc-figure`) |
| `items/calculus-bc/<form>/figures/<slot id>.svg` | the figure, generated from the spec, committed |
| `tools/apcy/bc_items.py` | loads, checks, hashes and projects the records; writes the v2 plan source |
| `tools/apcy/bc_figures.py` | the offline figure generator and its machine check |
| `tools/apcy/bc_calc_expr.py` | the ADR 0004 expression checker used by figures and calculator paths |
| `tests/bc_machine_lib.py`, `tests/bc_machine_bc1.py` | the key recomputation (stdlib numerics, per-item checks) |
| `reviews/calculus-bc/<form>/checks.yaml` | the ledger row of each drafted item (author side) |
| `tools/apcy/dupes/normalize.py` | the mathematics normaliser of `apcy dupes` |

Commands (all offline, from the repository root):

```
uv run apcy blueprint bc items check bc-1            # every item rule, plus conform and keys on the projection
uv run apcy blueprint bc items figures bc-1 [--write]  # check (or re-render) every figure
uv run apcy blueprint bc items projection bc-1        # the bc-projection that conform and keys read
uv run apcy blueprint bc items hashes bc-1            # item id -> hash, for `bc ledger --hashes`
uv run apcy blueprint bc items plan bc-1 -o DIR       # the schema-v2 authoring directory of the drafted items
PYTHONPATH=tools:tests uv run python tests/bc_machine_bc1.py   # the machine records
```

## Decision 1: source records

**Choice.** One YAML file per question, `items/calculus-bc/<form>/<slot id>.yaml`, validated by the
closed schema `schemas/bc-item.schema.json`. It holds, in this order:

| Field | Content |
|---|---|
| `slot` | an echo of the slot: number, module, unit, strand, skill group, representation, figure, family, context, calculator (`class`, `ops`, `features`), answer form, check, difficulty, seconds, option order, planned key and fingerprint. Every value is compared with the frozen blueprint, so the record cannot drift from the plan. |
| `stem` | blocks: `paragraph`, `math-inline`, `math-display`, `table`, and one `figure` marker where the figure sits. |
| `figure` | `spec`, `svg`, `alt` (what the figure is, never the answer) and `long_description` (what a solver needs to read it, row by row for a slope field). Only on a slot whose plan has a figure. |
| `options` | `A` to `D`, one string each. A numeric option is a plain string (`"75.723"`, `"-3"`), never wrapped in math, so `natural-numeric` order and the three-decimal grid can be checked. |
| `key` | the letter; must equal the slot's `planned_key`. |
| `solution` | the worked solution, in blocks. |
| `methods` | every in-scope student method, each a `name` and a `summary`. Two are listed wherever the course teaches two. |
| `distractors` | one entry for each wrong option: `option`, `error` (a kebab-case name of the one error) and `note` (how a student makes it). The three error names differ. |
| `calculator_path` | on a calculator-active slot only: the ordered operations a student types, each with its exact ADR 0004 expression strings, `from`, `to`, `interval` and what the step `reads`. Its operations must equal the slot's `ops`. |
| `scenario` | on an `applied` slot only: `setting` and `objects`; no setting or object is used by two questions (rule BC-A18). |

Formulas are written as `\( ... \)` (inline) or `\[ ... \]` (display), the notation of ADR 0005
(offline math notation, on branch `origin/me0-6-offline-math` until #436 lands). `bc items check` runs
a preflight of the subset BC items use (fractions, roots, sums, integrals, limits, the named
functions, Greek letters, relations, `\left`/`\right`, spacing and primes). `apcy compile-plan` is the
authority once the parser is merged.

`bc items check` also enforces: the key equals the planned key; four distinct options; decimal-3
options have three places, differ by at least 0.01 and 0.5% of the key; a statement, expression or
equation key is not the one option that stands out by length; every distractor names one error;
a figure slot has its figure, a slot without one has none, and a figure is never shared between items;
a calculator-active slot has its path, a calculator-free slot has none; and the projection of the
records passes `bc conform` and `bc keys`.

**Reason.** The v2 plan JSON (`schemas/versioned-*.json`) is what the app loads, and it has no place
for methods, distractor errors, figure specs, a calculator path or the slot echo. A source record that
carries all of them can be validated, hashed, projected and compiled into that package by one command,
and the blueprint stays the one source of truth for the plan because the echo is compared, not
trusted.

**Rejected.** (a) Authoring straight in the v2 `plan.json`: it cannot hold the author-side evidence,
and an edit there leaves no record of the error each distractor stands for. (b) One bank file per
form: a 48-question file is one merge conflict and one reviewer, where one file per slot is a
reviewable diff that matches the ledger's per-item rows. (c) Registering applied settings in
`registry/scenarios.yaml`: its schema is closed to the exam-1..5, study and fixture namespaces, so the
settings are recorded on the item and checked for uniqueness there (an open point, below).

## Decision 2: figures

**Choice.** A figure is a spec plus a generated SVG, both committed.

* The spec (`schemas/bc-figure.schema.json`) names the `kind` (`function-graph`, `derivative-graph`,
  `slope-field`, `region` or `polar-curve`), the function (an ADR 0004 `expr`, or `data` points), the
  `domain`, the `window`, the `grid.step`, the `scale` and the marked `points`. A decimal is a quoted
  string because the repository's YAML reader has no floats. A curve must stay inside the window.
* `bc_figures.render(spec)` writes the SVG with the standard library only, byte-for-byte
  deterministically, with the window, scale and step in a `<g id="frame">` so the drawing can be read
  back.
* `bc_figures.check_svg` reads the SVG, not the spec: every polyline vertex lies on the function,
  every marked point lies within half a minor grid unit (`grid.step / 2`) of the function value and is
  drawn where it says, slope-field segments are of equal length, centred on integer lattice points and
  have the field's slope, and a polar curve and its marks agree. `bc items figures` also requires the
  committed SVG to equal a fresh render, so a hand edit fails.
* The long description of a slope field is generated from its spec
  (`bc_figures.describe_slope_field`) and the item must carry exactly that text.
* **Hash.** The item hash (Decision 6) covers the SVG's own SHA-256, the alt text and the long
  description, so a changed pixel, a changed caption or an edited description is a new item version and
  repeats every check. The spec is not hashed: it is the means, the SVG is what a student sees.
* The fifth kind, `function-graph`, is exercised by a fixture
  (`tests/fixtures/bc_figures/function-graph.fig.yaml`) that the generator test renders and checks; no
  pilot item carries it.

**Reason.** A generated figure cannot disagree with its function, and the read-back check makes the
protocol's half-grid-unit rule a test rather than a promise. Hashing the bytes means a figure change
invalidates solves.

**Rejected.** (a) Hand-drawn SVG: nothing ties it to the function. (b) Raster images: `apcy guard`
forbids them and they do not scale on the booklet page. (c) Hashing the spec instead of the SVG: a
renderer change would alter what students see with no new hash. (d) Checking the spec only: that
verifies the input, not the drawing.

## Decision 3: machine checks

**Choice.** `tests/bc_machine_bc1.py` recomputes the key of each pilot item, and
`tests/test_bc_machine_bc1.py` runs it and requires the result to equal the committed ledger row. The
script does not read the planned key as an input to the answer: it computes the answer from the
mathematics, then compares it with the option the item keys. Per slot `check`:

* `exact`: exact rational arithmetic (`fractions.Fraction`) against an independent second method
  (a scan of the antiderivative, a numeric derivative, partial sums and the root test).
* `structural`: the drawn slope of every segment against each option's equation, then the up, flat
  or down pattern of the long description against the same equations.
* `numeric`: two integrals and two root finders that share no code (`tests/bc_machine_lib.py`: adaptive
  Gauss-Kronrod 7-15 with bisection; Romberg with Newton), the reference to 13 significant digits,
  `agreement` as the larger relative gap, `rounded` (half away from zero) and `truncated` at 0.001,
  `margin_ok` (1000 times the value at least 0.05 from a multiple of 0.5), and the premature-rounding
  check: with the intermediates rounded to three places, the result must stay nearer the key than
  half the gap to any distractor.
* `editorial`: no machine key. A supporting sanity check runs; the ledger record is `kind: none`,
  `result: n/a`.

Every check also reproduces each distractor from its named error (for example 75.723 is the integral of
the squared difference of the radii) so a distractor that is not the error it claims fails. For a
calculator-active item the script types the item's exact `calculator_path` strings through the
ADR 0004 parser and gets the keyed value. `calc_path` stays `pending` for these items: only the
calculator itself can verify the keystrokes.

A method used to check a key need not be an in-scope student method: b-q09 is verified with shells as
well as washers, but its `methods` list holds only washers, the method the course expects.

**Reason.** Two methods that share no code cannot share a bug, and the ledger's `agreement`,
`rounded`, `truncated` and `margin_ok` fields are then facts, not entries. Keeping the numerics in
`tests/` leaves the app with no Python, and the standard library is enough.

**Rejected.** (a) A symbolic-algebra package: a new dependency, and the tracker excludes symbolic
algebra from the product. (b) One method with a tolerance: it cannot tell a wrong model from a
rounding error. (c) Writing the ledger record by hand: it would drift from the check; the test
compares them.

## Decision 4: the projection

**Choice.** The `bc-projection` that `bc conform` and `bc keys` read is derived from the item records
by `bc items projection FORM` (and `bc_items.projection`); it is never committed or hand-written.
`bc items check` runs `conform` and `keys` on it, so an item that fails to meet its slot fails the
check. The pilot reports only the expected warnings: `40 of 48 slots have no item` (34 multiple-choice,
6 free-response) and `8 of 42 keys drafted`.

**Reason.** The projection reads what the student sees (the option text, the key) from the same file
as everything else, so the conformance check and the question cannot disagree.

**Rejected.** A committed projection file: a second copy of the options that goes stale at the first
edit.

## Decision 5: the duplicate normaliser

**Choice.** `apcy dupes` normalises formulas, only inside `\( ... \)` and `\[ ... \]` (and
`math-inline` and `math-display` blocks, which are emitted in that form), by these rules:

* every number becomes `<n>`; every single-letter name becomes `<v>` (a two-letter name such as `dx`
  is a word and is kept);
* `\frac{a}{b}`, `\dfrac`, `\tfrac`, `a/b`, `a\div b` and `a÷b` become the same `(a)<div>(b)`;
* `\ln`, `ln`, `\log_e` and `log_e` become one `ln` token; `\log` stays `log`, a different function;
* `\cdot`, `\times` and `*` become `*`; `\sqrt{a}` becomes `sqrt(a)` so the radicand keeps its extent;
* sizing commands, spacing and braces are dropped, every other command loses its backslash, and all
  whitespace is removed (`x^{2}`, `x ^ 2` and `x^2` agree).

Two questions that differ only in constants, letters or the way a quotient or a natural log is written
reduce to one string and fail the near-duplicate gate; `\sin x` and `\cos x`, or a quotient and its
reciprocal, stay different. Prose outside a formula, and the Cybersecurity banks, are read exactly as
before. Tests: `tests/test_dupes_math.py`.

**Reason.** The Cybersecurity normaliser masks addresses, hosts and names; it knew nothing of a formula,
so `3x+2` over `x-1` and `7t+9` over `t-4` were different questions.

**Rejected.** Normalising all text with the math rules: it would mask letters and numbers in prose that
the existing banks rely on staying distinct.

## Decision 6: the item hash and the ledger

**Choice.** The item hash is the SHA-256 of the canonical JSON of the stem, the figure (SVG digest, alt,
long description), the options, the key and the solution (blocks, methods, calculator path). The slot
echo, the distractor notes and the scenario are annotations and do not move it. `bc items hashes`
prints the map `bc ledger --hashes` compares with the ledger rows.

A pilot slot is `drafted` in the inventory and has an author-side row: the `machine` record, the five
screens (`duplicate`, `clues`, `figure` where the plan has a figure, otherwise `n/a`; `scope` and
`time` are `n/a` before the solves) and `solves: []`. `bc ledger` was extended so that a `drafted`
item may have no solve yet; from `checked` on the solve-count rules (one solve, two from two other
families for a hard or editorial slot) apply, and a drafted row that has a solve is judged like any
other.

**Reason.** The blind solves come after drafting; the author's machine check and screens exist before.
**Rejected.** Leaving the row out until the solves exist: the machine record and the hash would then
have no home and no test.

## Drafting a slot: the steps

1. Read the slot in `blueprints/calculus-bc/<form>.yaml`; do not open any outside source.
2. Write `items/calculus-bc/<form>/<slot id>.yaml` (copy the echo from the slot). For a figure slot, write
   `figures/<slot id>.fig.yaml`, then `bc items figures <form> --write`.
3. Run `bc items check <form>` until clean.
4. Add the slot's check to `tests/bc_machine_<form>.py` (two methods; reproduce each distractor).
5. Add the machine record, hash and screens to the ledger row; set the inventory state to `drafted`.
6. Run `bc ledger ... --hashes`, `bc conform`, `bc keys`, `apcy dupes items/calculus-bc`, and the tests.
7. The blind solves and any adjudication then follow the `bc-checks/1` protocol.

## Unsettled

* **No figure block in schema v2.** `apcy compile-plan` accepts paragraphs, math, tables and flow
  diagrams only. `bc items plan` carries a figure as a paragraph holding its alt text and copies the SVG
  to `figures/` beside `plan.json`. A figure block is a schema and runtime decision (v2 and the exam
  app) that this issue does not make.
* **Applied settings are not in the scenario registry.** `registry/scenarios.yaml` is closed to the
  exam-1..5, study and fixture namespaces, so BC settings and objects are recorded on the item and
  checked for uniqueness by `bc items check`. Opening the registry to `bc-N` namespaces is a registry
  decision.
* **The notation parser.** `mathtex.py` (#436) is not on `main`; the preflight here is a subset check
  and `compile-plan` is the authority once it merges.
* **`calc_path`.** Stays `pending` for the two pilot items with a calculator path (b-q09, b-q11) until
  the practice calculator can run the keystrokes. The script checks the strings through the ADR 0004
  parser and an integrator, which proves the expressions and not the keystrokes.
* **Shells.** The shell method is used as a check on b-q09 though it is outside the course's required
  methods; the item does not teach it.

## Work left under these conventions

The other 34 multiple-choice slots of `bc-1` (the six free-response questions are outside this
convention set). By the plan: 15 `exact` (one scripted exact check plus a second numeric method each),
8 `structural` (equation, expression and setup forms: a symbolic comparison by substitution at many
points), 7 `numeric` (6 decimal-3 and 1 exact-number: reuse `bc_machine_lib`, about an hour each with
the options and the premature-rounding check), 4 `editorial` (statements: an item and a sanity check
only), 4 `applied` (each needs a new setting and objects), 3 with figures (2 `function-graph`, 1
`region`; the generator is ready, a spec and its render take minutes), 7 calculator-active (each needs
its `calculator_path`). A rough estimate, from drafting the pilot: 3 to 4 hours for a hard or numeric slot, under 2 hours for
the rest, so about 70 to 90 hours for the 34, most of it in the two-method checks and the distractor
design rather than the tooling. Two further tooling gaps will show up there: `structural` checks for
expression and setup answers need a substitution helper (none is built), and the premature-rounding
check is written per item.
