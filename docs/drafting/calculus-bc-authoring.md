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
| `registry/scenarios.yaml` | the registered settings, objects and people of the applied questions, under the namespace `bc-1` to `bc-5` of the form |
| `tools/apcy/dupes/normalize.py` | the mathematics normaliser of `apcy dupes` |

Commands (all offline, from the repository root):

```
uv run apcy blueprint bc items check bc-1            # every item rule, plus conform and keys on the projection
                                                      # (--registry FILE reads another scenario registry)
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
| `options` | `A` to `D`, one string each. A numeric option (an exact number or a three-decimal answer) is written in math, `\(75.723\)` or `\(-3\)`, with one pair of delimiters and nothing else in it; the projection that `bc conform` and `bc keys` read takes the delimiters off (and turns U+2212 into `-`), so `natural-numeric` order and the three-decimal grid are checked on the plain number. |
| `key` | the letter; must equal the slot's `planned_key`. |
| `solution` | the worked solution, in blocks. |
| `methods` | every in-scope student method, each a `name` and a `summary`. Two are listed wherever the course teaches two. |
| `distractors` | one entry for each wrong option: `option`, `error` (a kebab-case name of the one error) and `note` (how a student makes it). The three error names differ. |
| `calculator_path` | on a calculator-active slot only: the ordered operations a student types, each with its exact ADR 0004 expression strings, `from`, `to`, `interval` and what the step `reads`. Its operations must equal the slot's `ops`. |
| `scenario` | on an `applied` slot only: `setting`, `objects` and, if a person is named, `people`; each is registered in `registry/scenarios.yaml` under the namespace of the form (see below) and used by one question only (rule BC-A18). |
| `skeleton` | one sentence naming the structure of the solution with every constant removed (see below). |
| `params` | the numeric inputs of the stem and the figure, by name (see below). |
| `bindings` | where each param is written: templates matched whole in the stem, the figure or the calculator path (see below). |
| `task` | the operation the question asks for: one literal phrase of the stem, found whole (see below). |

A number outside a formula is never written with an ASCII hyphen as its minus: a negative table cell is
`\(-3\)` (or U+2212), and `bc items check` fails `item minus` on a bare `-3` (a hyphen is not a minus
sign and a screen reader says "dash").

Formulas are written as `\( ... \)` (inline) or `\[ ... \]` (display), the notation of ADR 0005
(offline math notation; the checker is `tools/apcy/mathtex.py`, merged with #436). `bc items check` runs
a preflight of the subset BC items use (fractions, roots, sums, integrals, limits, the named
functions, Greek letters, relations, `\left`/`\right`, spacing and primes). `apcy compile-plan` is the
authority.

`bc items check` also enforces: the key equals the planned key; four distinct options; decimal-3
options have three places, differ by at least 0.01 and 0.5% of the key; a statement, expression or
equation key is not the one option that stands out by length; every distractor names one error;
a figure slot has its figure, a slot without one has none, and a figure is never shared between items;
a calculator-active slot has its path, a calculator-free slot has none; and the projection of the
records passes `bc conform` and `bc keys`. It adds four rules from the #355 council:

* **`option relation`.** No option is the sum, difference, half or double of another option or of two
  others, within the precision the options are written to (half a unit of the last written place for a
  half or a double, a whole unit for a sum or a difference; an integer set is compared exactly). Such
  a set lets a solver find the key from the arithmetic of the options alone (the first draft of
  b-q11 had D - A = C and B = C / 2). Replace the option with a named error that is not so related.
* **`item params`**, **`item binding`**, **`item skeleton`** and **`item registry`**: the conventions
  below.

### Solution skeletons

Each item states its `skeleton`: one sentence, with no digit, that names the structure of the solution
and removes every constant ("Apply the Ratio Test to a power series with a general term in a linear
function of x, solve for the open interval, and test each endpoint separately"). `bc items check` fails
`item skeleton` when two items of the batch share one (it reads the other forms' items too, so the
same solution is not drafted twice with new numbers) or when a skeleton contains a digit. It is
candidate A's convention for the cross-item screen of the protocol: a reviewer who reads the
skeletons in a row sees at once which two questions are one question.

### Params: the numbers the machine check reads (decision D3, #336)

`params` is a map from a name (`coefficient`, `zero_a`) to an integer or a decimal string (`"1.5"`;
the repository's YAML reader has no floats). It holds every number that the stem and the figure
write, and the machine check of the item reads its inputs from it, not from a constant of the script.

* **Written form.** A number is written in decimal, without a plus sign or trailing zeros. A negative
  number is matched by its absolute value (`-3`, `\(-3\)` and U+2212 3 all read `3`), so the author
  keeps `-3` or `3` as the param.
* **The validator** (`bc items check`, rule `item params`) takes every number written in the stem
  (paragraphs, math blocks, table cells) and in the figure's expressions (curve, field and polar
  `expr`, the polar interval, the axis of revolution), and requires each to be the absolute value of a
  param; and it requires every param to be written in the stem or the figure. A coefficient changed in
  the stem, in the figure or in the params alone is therefore a violation, before any recomputation.
* **Bindings** (rule `item binding`, second round of #355). A number's *value* is not its *role*:
  `f(x) = 0` changed to `f(x) = 5` leaves every number a param (the table already holds a 5), and
  `y = -2` changed to `y = -2 - 2` leaves every number a param too. So each item carries
  `bindings`, a list of templates in which `<<name>>` stands for a param, each saying where its
  numbers are written:
  * `in: stem`, with a template that starts with `\(` or `\[`: a **complete formula** of the stem
    (`\(y = <<axis_offset>>\)` is not matched by `y = -2 - 2`); with any other template: a phrase
    (`at <<dolly_speed>> feet per second`). An optional `at` names the stem unit (a block index, or a
    table cell `1.rows.0.3`) so the table's cells are bound by position;
  * `in: figure`, with `at` the figure input: the **whole** input must equal the template
    (`curves.upper.expr`, `field.expr`, `polar.expr`, `polar.theta.0`, `axis.y`, `region.from`,
    `region.to`; `figure_input_map` in `bc_items.py` lists them). The bounds of a shaded region are
    figure inputs, so `region.from` is a param (`region_from`) that the machine check integrates from;
  * `in: path`: a whole expression of the calculator path.

  A phrase is found only at its boundaries: it begins at the start of the text, after a space or
  after `(`, and ends at the end of the text or before `.,;:?!)` (before a space too, when the
  template itself ends in one of those). Bind a **whole clause or sentence**, not a fragment, so the
  units, the direction and the roles it names are bound with the number:
  `moving away from the foot of a vertical mast at <<dolly_speed>> feet per second.` is not found
  when the stem says `toward`, `feet per minute` or `feet per second squared`, and
  `Region \(R\) is revolved about the line \(y = <<axis_offset>>\).` is not found when the axis and
  the boundary line exchange their equations.

  The validator then requires that every number of the stem lies inside a matched binding, that
  **every cell of a table is bound whole** (the headers `\(x\)` and `\(f(x)\)` too, with `at`), that
  every figure input **and every label** (`curves.<id>.label`, `polar.label`, `axis.label`) has a
  binding of its own name (a label with a number is built from params, `y = <<line_intercept>> - x`),
  and that every param is used by a binding. A role swap of two params (q18's coefficient 2 and base
  3), a changed level, bound or axis, an exchanged or relocated equation, a changed unit or
  direction, and an extra term in a formula are therefore refused by `bc items check` itself, before
  any recomputation.
* **The task** (`task`, rule `item task`). The operation the question asks for is one literal phrase
  of the stem, a whole clause such as `does \(f\) have a relative maximum?`, found by the same
  boundary rule. Write the stem so that the task is a clause of its own (q10: `Consider the series
  ...  Which of the following statements describes the series?`, with the series in a formula of
  its own). The machine check asserts the same text as a constant, so `maximum` to `minimum`, `dy/dx`
  to `dx/dy`, `converge` to `converge absolutely` and `outer loop` to `inner loop` fail in the
  validator, and fail in the check when the task and the stem change together.
* **Expected bindings.** Each machine check also holds the item's bindings as constants (`inputs()`
  takes `task=` and `bindings=`), and the record must carry exactly that set: an edit of the stem
  and its template together, or an extra binding added to cover a new number (`In <<year>> ...`),
  is a failure of the check and not only of the validator.
* **Incidental numbers.** A year, a question number or any number that is not part of the
  mathematics is a number the checks must read. Leave it out (question numbering stays out of the
  stem: write `On a film set`, not `Question 23. On a film set`), or make it a param with its own
  binding and a check that reads it.
  Each item also states what its question asks for as a param when a number could change the
  answer without being a coefficient: b-q04's `level` is the `0` of `f(x) = 0`, and its sign
  changes are those of `f(x)` minus the level.
* **The machine check** (`tests/bc_machine_bc1.py`) calls the same validator through `inputs()`, and
  computes the answer from the params: the figure's upper and lower curves, its bounds and its axis
  are compared with the setup it integrates, and the calculator-path strings are rebuilt from the
  params. A change of the stem and the params together that moves the answer fails against the
  options.
* **Figure geometry.** The machine check compares each marked point with the mathematics, exactly or
  to 1e-9, with no grid tolerance: q05's marks are the end points and the three zeros of f', every
  one on the graph and filled; b-q09's marks are the start of the region and the ends of both
  curves, on their curves; b-q11's marks are at 0, pi/2, pi and 3 pi/2 on the curve, and its range is
  exactly 0 to 2 pi (both loops traced once, every marked angle inside).
* **The statements of an option** that a check reads are compared whole (q10: the four statements
  are constants, each compared after the whitespace is collapsed; the power, the shift and the sign
  offset are integers and the signs of the terms alternate), so `approach 0.5` for `approach 0`, a
  dropped `absolutely` and a changed sign each fail. Numeric options are plain numbers with one count
  of decimal places.
* **The boundary of the mechanical checks** is in `docs/contracts.md` ("What the checks guard"):
  numbers, the roles of expressions, units, directions, the option text a check reads and one bound
  task phrase are guarded by bindings and machine checks; everything a figure or a table says about
  itself is generated; hand-written prose is guarded by the independent blind solve and the editorial
  check. `tests/bc_hand_mutations.py` holds the hand-made edits (with the gate that must refuse each).
* **Generated accessible texts** (third review of #355). Do not type the `alt` of a figure, its
  `long_description` or the `alt` of a table: `bc items check` prints the text it expects, from the
  spec (`bc_figures.describe_alt`, `describe_long`) or the cells (`bc_items.table_alt`), and requires
  the record to equal it. The texts name the curves, their turning points and meetings with the
  x-axis, the region, the signs of r and the marked points with their coordinates, so a description
  cannot disagree with the drawing. A point label is the point's own coordinates (`(3, 0)`), and a
  figure carries only the inputs of its kind. Change the spec, then paste the expected text.
* **Blind-solve checklist.** In the blind solve, the solver confirms that the clause that introduces
  each bound expression says what the machine check assumes: what a series is a series *of* ("of the
  absolute values of ..."), what is substituted for what, which way a quantity moves. The bindings
  fix the formula and the words around its number; they do not read every other word of the stem.
* **The generic guard** (`tests/bc_mutations.py`, run for every check in `machine.CHECKS`, and for
  every pilot item against the validator in `tests/test_bc_items.py`): each number of the stem, the
  options and the figure's mathematics is replaced, one occurrence at a time, by a number that is no
  param and by the value of every other param, and every pair of params with different values is
  swapped; each token also gains a decimal tail (`0` to `0.5`) and a trailing zero (`1` to `10`), the
  formulas of every pair of stem places are exchanged, and each word of the task is deleted.
  Every mutant must fail; a mutant that passes is a number, a role or a word nobody binds. It runs over
  `machine.CHECKS`, so the next 34 items are covered when their checks are added. Options are
  checked by the machine check only (a prose option such as q10's is compared whole with the
  statement the check holds).
* Not covered: a number that the stem states in words ("twice"), and a number the solution derives.

### Applied settings: the scenario registry (decision D2, #336)

`registry/scenarios.yaml` has the namespaces `bc-1` to `bc-5` beside the exam, study and fixture
ones; each holds `settings`, `objects` and `people` (and no other category). `apcy registry check`
refuses a setting, object or person that two namespaces share, so no form repeats another's, and
`bc items check` requires an item's `scenario` to be registered under its own form. The `scenario`
field of the record is a pointer into the registry, kept for the item-level uniqueness rule. Register
the setting, its objects and any person before the item is written. `bc-1` holds `film set lighting
rig` and its five objects, for q23.

**Reason.** The v2 plan JSON (`schemas/versioned-*.json`) is what the app loads, and it has no place
for methods, distractor errors, figure specs, a calculator path or the slot echo. A source record that
carries all of them can be validated, hashed, projected and compiled into that package by one command,
and the blueprint stays the one source of truth for the plan because the echo is compared, not
trusted.

**Rejected.** (a) Authoring straight in the v2 `plan.json`: it cannot hold the author-side evidence,
and an edit there leaves no record of the error each distractor stands for. (b) One bank file per
form: a 48-question file is one merge conflict and one reviewer, where one file per slot is a
reviewable diff that matches the ledger's per-item rows. (c) Recording applied settings on the item only: the first draft did so while the registry schema
was closed to the BC namespaces; decision D2 of #336 opened it, and the registry is now the one place
where "no setting, object or person is shared between forms" can be checked.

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
* **In the v2 package** (ADR 0008, #448), `bc items plan` writes the figure as a `figure` block naming
  the SVG by its file name and its SHA-256, with the alt text and long description. `apcy compile-plan`
  then checks the file against the closed SVG subset of `tools/apcy/svg_safe.py`, which every generated
  figure meets unchanged; the item hash and the ledger are untouched.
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

Every check first takes its inputs from the record's `params` (Decision 1) and rebuilds the formula of
the stem or the figure from them; it never holds the numbers of the item itself.

* `exact`: exact rational arithmetic (`fractions.Fraction`) against an independent second method
  (a scan of the antiderivative, a numeric derivative, partial sums and the root test).
* `structural`: the drawn slope of every segment against each option's equation, then the up, flat
  or down pattern of the long description against the same equations. For expression and setup
  answers (batch S of #355, `tests/bc_machine_bc1_s.py`) the substitution helper of
  `tests/bc_machine_lib.py` reads each option's own text with `tex_function` (numeric only, no
  symbolic algebra: a TeX subset evaluated at sample points), compares options with
  `same_function`, `same_up_to_constant` and `matching` at deterministic points, and rebuilds
  every distractor from its named error; the second method is an independent route (for example
  the derivative against the integral from zero).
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
check. Each drafted item lowers `48` and raises `42` by one: the warnings read `N of 48 slots have no item`
(the rest multiple-choice and 6 free-response) and `M of 42 keys drafted`, with `M` the items drafted.

**Reason.** The projection reads what the student sees (the option text, the key) from the same file
as everything else, so the conformance check and the question cannot disagree.

**Rejected.** A committed projection file: a second copy of the options that goes stale at the first
edit.

## Decision 5: the duplicate normaliser

**Choice.** `apcy dupes` normalises formulas, only inside `\( ... \)` and `\[ ... \]` (and
`math-inline` and `math-display` blocks, which are emitted in that form). The normaliser is the
tokenizer of candidate A of #355 (`normalize_formula` in `tools/apcy/dupes/normalize.py`): it reads a
formula as a list of tokens, not by rewriting text, and joins them without whitespace.

* every number becomes `<n>`; every single-letter name becomes `<var>`, including a letter that stands
  before a TeX command (`x\ln x` and `t\ln t` agree) or inside `3^n\sqrt{n}` and `\lim_{x\to 0}`;
  the names of the Greek letters are masked the same way;
* a differential, `d` followed by a name (`dx`, `dt`), is one `<d>` token, so `\int x\,dx` and
  `\int t\,dt` agree;
* `\frac{a}{b}`, `\dfrac`, `\tfrac`, an unbraced `\frac12`, `a/b`, `a\div b` and `a÷b` become one
  quotient; parentheses around a single atom are dropped (`(x)/(3)`), parentheses around a longer
  group are kept;
* `\ln`, `ln`, `\log_e` and `log_e` become one `<ln>` token; `\log` stays `log`, a different function;
* `\cdot`, `\times` and `*` become `*`; `\sqrt{a}` keeps the braces of a radicand longer than one
  atom, so its extent is kept;
* a comparison is spaced the same way (`x<y`, `x < y` and `a<b` agree), and `\le`/`\leq` and
  `\ge`/`\geq` are one comparison each; whitespace beside a brace or a script mark is dropped
  before fractions and logs are read (`\frac {x}{3}`, `\frac{x} {3}` and `\log _e x` are the
  unspaced forms); sizing commands, spacing and
  braces are dropped, every other command loses its backslash, and all whitespace is removed
  (`x^{2}`, `x ^ 2` and `x^2` agree).

Two questions that differ only in constants, letters or the way a quotient or a natural log is written
reduce to one string and fail the near-duplicate gate; `\sin x` and `\cos x`, or a quotient and its
reciprocal, stay different. Prose outside a formula, and the Cybersecurity banks, are read exactly as
before. The regression cases of the council (Opus J1, Fable J1, Astra J6) are in
`tests/test_dupes_math.py`.

**The loader.** The Calculus BC records name the form `form` and the worked answer `solution`; the
exam records name them `exam` and `explanation`. `tools/apcy/dupes/bank.py` maps both (Astra J7: it
had read only the exam names, so all eight pilot items were compared with an empty form and an empty
explanation), and adds the figure's `alt` and `long_description` to the stimulus of the comparison and
of the leak search. A test runs the real records through the loader, requires every field to be
filled, and requires a solution copied into another item's stem to be reported as a leak.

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
`time` are `n/a` before the solves) and `solves: []`. A `drafted` row is judged like any other, with one exception, the solve count (decision D1 of
#336, 2026-12-21; the text is in `calculus-bc-blueprint-rules.md`): a `drafted` item may have no solve
yet, and the rule that asks for one solve (two from two other families for a hard or editorial slot)
applies from `checked` on. Every other solve and ledger rule holds for a drafted row: the status and
adjudication agree, a disputed or adjudicated row has its records, the hashes are current. A form is
complete only when no slot is `planned` or `drafted`: `bc ledger FILE --hashes MAP --complete` fails
until every slot is `checked` or `accepted`, and it is the gate a release reads.

**Reason.** The blind solves come after drafting; the author's machine check and screens exist before.
**Rejected.** Leaving the row out until the solves exist: the machine record and the hash would then
have no home and no test.

## Drafting a slot: the steps

1. Read the slot in `blueprints/calculus-bc/<form>.yaml`; do not open any outside source.
2. Write `items/calculus-bc/<form>/<slot id>.yaml` (copy the echo from the slot) with its `skeleton` and
   `params`; for an applied slot register the setting, objects and people in `registry/scenarios.yaml`
   first. For a figure slot, write `figures/<slot id>.fig.yaml`, then `bc items figures <form> --write`.
3. Run `bc items check <form>` until clean.
4. Add the slot's check to `tests/bc_machine_<form>.py` (inputs from `params`; two methods; reproduce
   each distractor).
5. Add the machine record, hash and screens to the ledger row; set the inventory state to `drafted`.
6. Run `bc ledger ... --hashes`, `bc conform`, `bc keys`, `apcy dupes items/calculus-bc`, and the tests.
7. The blind solves and any adjudication then follow the `bc-checks/1` protocol.

## Unsettled

* **Figure blocks (settled by ADR 0008, #448).** `bc items plan` now writes each figure as a schema-v2
  `figure` block in place: the SVG's file name under `figures/`, the record's own digest, and its
  generated alt text and long description. `apcy compile-plan` checks the file and the app and print
  draw it.
* **`--complete` also rejects `planned` slots.** D1 names the drafted row and inventory entry; the
  gate here asks for `checked` or `accepted` on every slot, because a planned slot is not complete
  either. Say so if the gate should be narrower.
* **`params` match numbers by value.** A number repeated in a stem with two meanings (a 2 that is a
  coefficient and a 2 that is an exponent) is covered by one param; the check cannot tell them
  apart, and the machine check reads the formula from the stem to settle it.
* **The notation parser.** `bc items check` keeps its own preflight of the subset BC items use (it
  runs before a plan exists); `apcy compile-plan` on the plan source (`bc items plan`) is the authority
  and runs the real checker `mathtex.py` (#436, merged) over every formula of the stems, options and
  solutions. The pilot compiles.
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
design rather than the tooling. One tooling gap remains: the premature-rounding check is written per item. (The substitution helper for `structural` expression
and setup answers is built: see Decision 3.)
