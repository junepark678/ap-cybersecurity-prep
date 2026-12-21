# SAT practice forms: authoring conventions for Reading and Writing and Math

Owned by SD0.4 and SD0.5 (#368, #369). It sets how a SAT practice question of either section is
written down, drawn, machine-checked, screened and reviewed, so the other 138 questions of `sat-1`
and the four later forms can be drafted the same way. The plans are frozen in `blueprints/sat/` and
their rules are in [`sat-blueprint-rules.md`](sat-blueprint-rules.md); nothing here edits either.
Each decision states the choice, the reason and the alternative that was rejected.

Everything is original. Passages, data sets and questions are written from the blueprint slot
(domain, skill, difficulty, stimulus kind and graphic, subject area or calculator use) and general
knowledge, with invented names and no trademark in any title. No published or practice question,
passage or explanation was opened, searched for or adapted, and none may be. Python here is
development tooling only; nothing in this chapter ships in the app.

The Calculus BC chapter ([`calculus-bc-authoring.md`](calculus-bc-authoring.md)) is the model:
this chapter reuses its machinery (params, bindings, `task`, the option rules, the figure
read-back, the duplicate normaliser, the ledger idea) and generalises a tool only where SAT needs
it. The dependency runs one way: `sat_items` and `sat_figures` import the BC modules, and
`bc_items.param_problems` takes the figure-input map of the SAT data displays from its caller. The
Calculus BC outputs are byte-identical to before; the tests still hold them.

## What lives where

| Path | What it is |
|---|---|
| `items/sat/<form>/<slot id>.yaml` | the source record of one question, either section (schema `sat-item`) |
| `items/sat/<form>/figures/<slot id>.fig.yaml` | the spec of a figure (schema `sat-figure`, or `bc-figure` for a coordinate graph) |
| `items/sat/<form>/figures/<slot id>.svg` | the figure, generated from the spec, committed |
| `tools/apcy/sat_items.py`, `sat_items_cli.py` | load, check, hash, project and compile the records |
| `tools/apcy/sat_figures.py` | the data-display generator (bar, line, scatter), the read-back check, the offline allowlist |
| `tools/apcy/sat_clues.py` | the misleading-clue screens and the key-position rules |
| `tools/apcy/sat_drafts.py` | the author-side ledger: derived screens, solver independence, editorial events |
| `tests/sat_machine_lib.py`, `tests/sat_machine_sat1.py` | exact helpers, the accepted-forms derivation and the per-item key recomputation |
| `reviews/sat/<form>/drafts.yaml` | the author-side ledger rows of the drafted items (schema `sat-review-drafts`) |
| `reviews/sat/<form>/editorial-<batch>.md` | the report of the editorial check of one batch (written by the reviewer) |
| `registry/scenarios.yaml` | the registered settings, objects and people, under the namespace `sat-1` to `sat-5` |

Commands (all offline, from the repository root; `FORM` is `sat-1` to `sat-5`):

```
uv run apcy blueprint sat items check FORM                  # every rule, then `sat conform` on the projection
uv run apcy blueprint sat items figures FORM [--write]      # re-draw and read back every figure
uv run apcy blueprint sat items hashes FORM                 # item hash of each record
uv run apcy blueprint sat items authored FORM               # the `sat-authored` projection `sat conform` reads
uv run apcy blueprint sat items plan FORM -o DIR            # plan source of the drafted modules: does NOT compile alone
uv run apcy blueprint sat items plan FORM -o DIR --complete # the whole form (needs every slot drafted)
uv run apcy blueprint sat items plan FORM -o DIR --complete --scaffold  # partly drafted form, placeholders: compiles
uv run apcy blueprint sat items ledger FORM                 # reviews/sat/FORM/drafts.yaml against the records
uv run apcy compile-plan DIR -o OUT                         # the v2 compiler (a --complete plan only)
PYTHONPATH=tests uv run python tests/sat_machine_sat1.py --ledger --write   # recompute the pilot ledger
```

## Decisions

### 1. Source records: one YAML per slot, one format for both sections

**Choice.** A drafted question is `items/sat/<form>/<slot id>.yaml` (file name equals `id`), schema
`sat-item`. It carries the slot echo (compared with the frozen blueprint), `provenance`, a
`fingerprint`, the `passage` (Reading and Writing), the `stem`, the `figure`, the `options` or, for a
student-produced response, a `key` list of exact values, the `rationale`, the named `distractors`
and a `support` block; a Math record adds `params`, `bindings`, `task`, `skeleton` and the
`calculator_path` as in Calculus BC. The field list is in `docs/contracts.md`.

**Reason.** The blueprint reserves slots, so a slot id is the natural key; a per-slot file diffs and
reviews alone, and the same `sat-item` schema, hash recipe, ledger row and compile path serve all
147 questions of a form. The echo makes a slot change in the blueprint fail the record, not drift.

**Rejected.** Authoring straight in `plan.json` (no provenance, no distractor naming, no figure
spec, a diff that is a whole module); one bank file per form (a merge conflict for every pair of
authors); a Reading and Writing format and a Math format (two hash recipes, two ledgers, and the
shared stem and rationale blocks written twice).

### 2. How a passage, a pair, a note set and a table are written

**Choice.** `passage.kind` repeats the blueprint's stimulus kind. A `text` has `paragraphs`. A
`paired-text` has two `texts` labelled `Text 1` and `Text 2`, each with `paragraphs`. A `notes`
stimulus has a `lead` that ends in a colon and a list of `notes`. A table is `passage.table`
(`columns`, `rows`, and `alt` generated from the cells by `sat_items.table_alt`); a bar or line
graph in a Reading and Writing item is a `figure` that follows the passage. A blank is six
underscores, exactly one in a "completes the text" stem. The length is rule R8 (150 to 900 NFC code
points), counting the paragraphs, the two texts or the lead and notes joined by one space; labels,
the table, the alt text, the stem and the options are outside it.

At compile time a text becomes paragraphs, a pair becomes paragraphs that start with `Text 1` and
`Text 2` (the v2 `passage` convention of #373), and a note set becomes the lead paragraph followed
by one paragraph per note that starts with `• `.

**Reason.** The structure is what the mechanical checks read: both labels present, each text long
enough to carry a position, a notes lead that introduces a list, the quote of the rationale found
verbatim in the passage or the table. A record that keeps the notes as a list lets the compile step
change when a list block exists, with no rewrite.

**Rejected.** Free blocks for every passage (nothing to check: length, labels and quotes would all
be guesses); adding a `list` block to the v2 schema now (a schema, renderer, hash and print change
outside #368, so notes use bullet paragraphs until someone decides it); one text with `Text 1` and
`Text 2` typed inside it (the checker cannot tell a missing label from prose).

### 3. Provenance and names

**Choice.** `provenance` holds the author's model and family, `original: true`, a statement
(40 to 400 characters) of what was composed and what was consulted (nothing), and the registered
`settings`, `objects` and `people` the item uses. They are entries of the form's `sat-N` namespace
of `registry/scenarios.yaml`; each must occur in the item's own text and belongs to one item. `sat-1`
is filled for the pilot and `sat-2` to `sat-4` are empty lists until those forms are drafted.

**Reason.** The same registry that keeps invented names out of the other namespaces now keeps one
invented place or person out of two questions, and `apcy dupes` masks registered names so a swap
of a name alone does not hide a copy.

**Rejected.** Free-text provenance only (no check can fail); registering every name of a passage in
`people` (a passage of 200 words may name a place once; only names a second item could reuse are
registered, the rest are not names that matter to the duplicate screen).

### 4. Compile: records to the v2 plan source

**Choice.** `sat items plan FORM -o DIR` writes `plan.json` and `keys/<module>.json` plus the
figures. Without `--complete` it writes only the modules that hold a drafted item, as plain module
slots: that output is a view of what is drafted and **does not compile on its own**, because the
`sat/1` profile requires a route from `r1` and from `m1`. Only a `--complete` plan compiles, and a
partly drafted form compiles only as `--complete --scaffold`. With `--complete` it writes the whole form: the six modules, the route after `m1` and after
`r1` with the thresholds read from the `sat/1` profile (`route_rules`, 15 and 12), and the ten-minute
skippable break, and it refuses while any slot has no record. Each item gets `domain`, `skill` and
`kind` (`choice` or `numeric`), a `stem`, a `passage` and the keys with their rationale; a pretest
question is presented and not scored, so the package carries no key for it (the record keeps its key
and rationale). The plan title is neutral ("Reading, Writing and Math Practice, form N"): no test
name or trademark reaches a student-visible title, and a test fails if one does. A figure becomes
the v2 figure block of ADR 0008, exactly as `bc items plan` writes it (`src`, `sha256` of the SVG
bytes, `alt` and `long_description`), in place of the record's marker or after the passage; there
is no paragraph fallback, and compile copies the SVG to `figures/` and lists it in the manifest.
The accessible text says what the figure shows and never the answer: rule `item figure`
refuses an alt text or description that contains the keyed expression, or a keyed number the spec
does not display (`sat_figures.visible_numbers`: the title and axis texts, tick labels, the
coordinates of labelled points and values, and the two points a fitted line's description names; never
spec metadata such as `schema_version` or `scale`, nor the slope or intercept of a fitted line, and a
test pins each). An axis step of 0 or less is a spec error and is reported before anything reads it.
`--scaffold` (with `--complete`) fills each undrafted slot with a labelled placeholder so a
partly drafted form can still be compiled as a whole; it is a build check and is never committed
or shipped.

**Reason.** The routes read the profile and not the record, so a threshold exists in one place. The
partial plan is a convenient view of what is drafted but the profile requires a route from `r1` and
from `m1`, so only a whole form compiles; the scaffold proves the real records survive that.

**Rejected.** Writing thresholds into the item records or the blueprint (three places to keep
equal); a partial plan with invented route modules (the compiler would accept a form that no
student could complete); hand-editing `plan.json`.

### 5. Checks: what is machine, what is mechanical, what is editorial

**Choice.**

* *Slot conformance.* Every echo field equals the frozen slot; the id names a slot; the projection
  passes `apcy blueprint sat conform` (`sat items check` runs it, with a notice of how many slots are
  drafted).
* *Math, machine.* Params, bindings, task, notation and option rules are the Calculus BC ones
  (rules `item params`, `item binding`, `item task`, `item minus`, `option relation`). The key is
  recomputed by two methods that share no code, in `tests/sat_machine_sat1.py`, each reading its
  numbers from the record's params; every named distractor is reproduced from the same params. The
  record kinds are `exact` (rational arithmetic), `structural` (a graph read back) and `none`.
* *Student-produced response (spr).* The key is a list of exact values (integer, decimal or
  fraction, magnitude below 100000); an irrational answer is never keyed as a decimal and the item
  is redesigned (#369, PR #451). `sat_machine_lib` enumerates every entry of the grammar (about
  373,000 strings), derives which ones earn the key by two independent methods (cutting the key's
  digits to the five characters that fit, and integer arithmetic at the places each written form
  leaves) and requires them to agree and to equal the TypeScript grader's verdict when node is
  available. Carry cases are in the tests: 9.99996 accepts `10`, `10.00` and `9.999` but not `9.99`;
  4.37682 accepts `4.376` and `4.377` but not `4.37`; 2/3 accepts `.6666`, `.6667`, `0.667` and
  `2/3` but not `.666` and not `0.6667`; 1234.56 accepts `1234` and `1235`. Every named wrong value
  of an spr item is shown not to earn the key.
* *Reading and Writing, mechanical.* The rules `item passage` (kind equals the slot; length band;
  both texts and both labels; a notes lead ending in a colon and at least two notes; exactly one
  blank where the stem needs one; rule `item blank`: no option starts with the word before the
  blank, so the compiled sentence never repeats it; a single-paragraph stem of at most 300
  characters), `item support`
  (every quote occurs verbatim in the passage or the table; a Standard English Conventions item names
  its `convention`; a notes item names at least two distinct notes), `item rationale` (it opens with
  "Choice K" and names all four letters, so the keyed answer's unique support and every wrong
  choice's flaw are written) and `item distractors` (each wrong option names one error slug and a
  note). A Reading and Writing record may not carry params, bindings, a task, a skeleton or a
  calculator path.
* *Editorial.* What a rule cannot read (whether the passage supports exactly one answer, whether a
  wrong option is wrong for the reason its note says, register and difficulty) is the independent
  editorial check of decision 7.

**Reason.** A Math key can be recomputed, so it is; a Reading and Writing key cannot, so what is
mechanical is the shape that makes a mistake visible (the quote, the named flaw). The accepted-forms
derivation is independent because the grader must not be checked against itself.

**Rejected.** One checker for the answer of a Reading and Writing item (a model call is not a gate,
and the solves of #370 are the independent evidence); a `checks.yaml` row at draft time (it needs a
blind-solve reference that does not exist yet, so the file stays empty until #370); enumerating the
truncated and rounded forms in the record (the specification says authors do not).

### 6. Figures

**Choice.** Two generators draw them. A coordinate graph (`stimulus.graphic: coordinate-graph`) is a
`function-graph` spec drawn by `bc_figures` (the BC generator), reached through `sat_figures`, so it
is the same drawing and the same read-back as BC. A data display (`data-display`, or a bar or line
graph in a Reading and Writing item) is a `bar-graph`, `line-graph` or `scatterplot` spec drawn by
`sat_figures`. A geometry figure (`graphic: figure`: polygons, triangles, circles, labelled points)
is a `geometry` spec drawn by `sat_figures` too: named `points` (coordinates are positions, never
read by a student), `segments` with an optional label and `side`, `angles` (a right-angle square, or
an arc with an optional label such as `40°`) and `circles` (a center and a radius, optionally
labelled). It has no axes: the frame is the bounding box of the points and circles, and the drawing
is to scale unless the spec says `to_scale: false`, when the figure prints "Not drawn to scale." A
to-scale spec is refused if a numeric segment, angle or radius label is not the drawn measure, or a
right angle is not perpendicular, so the labels and the coordinates cannot disagree; `check_svg`
then reads the drawing back (vertices, segment ends, circles, arcs and right-angle squares at the
positions the coordinates give). The long description lists the labelled points, the labelled
lengths, angles and radii and the marked right angles by their point names, and nothing else: an
unlabelled length, a coordinate and any value a solver works out stay out of it (the disclosure
rule reads the numbers the figure prints, `visible_numbers`). Its binding inputs are the title and
each label, at lower-case addresses (`segments.ad.label`, `angles.abc.label`, `circles.o.label`).
Every figure is grayscale (ink `#111111`, grid `#d0d0d0`, two grays for fills), carries a title
(a data display also its axis texts), and passes `safety_problems`: a fixed allowlist of
elements and attributes, no script, `href`, `style`, external `url()` or non-gray colour, and a
256 KiB cap of ADR 0008; `safety_problems` also runs `svg_safe.check_svg`, the compile-time check,
so a figure drawn here always compiles. A value a student must read lies on a gridline
(a multiple of the axis step) or is labelled (`value_labels`, `point_labels`); a bar graph's axis
starts at 0. The alt text and the long description are generated from the spec and compared whole.
`check_svg` reads the drawing, not the spec, and recomputes every mark from its pixels.

**Reason.** The BC generator already does the hard part for a function graph, and the SAT data
displays share one frame, so a pie or any new kind would not be worth the code; the allowlist is
checkable and sits inside the ADR 0008 rules.

**Rejected.** A third-party plotting library (online assets, nondeterministic SVG); copying the BC
generator into `sat_figures` (two sets of drift); hand-drawn SVG (nothing to read back); a
screenshot or raster (no alt text, no scaling, offline fails nothing but accessibility does); for
geometry, a free-form SVG fragment or path data in the spec (nothing to read back), tick marks,
shading, three dimensions, arrowheads and curves other than circles (no slot needs them; a later
slot that does extends the kind).

### 7. The ledger and review

**Choice.** `reviews/sat/<form>/drafts.yaml` (schema `sat-review-drafts`) holds one author-side row
for each drafted item: the item hash, the slot hash, the author (model, family and *line*), the
`machine` record, the seven screens (structure, duplicate, clues, figure, accessibility, scope,
time), `solves: []` and `status: drafted`. A refresh (`tests/sat_machine_sat1.py --ledger --write`,
`sat_drafts.refresh_ledger`) recomputes the derived fields and keeps every editorial event, every
finding and the author, solves and status of each item whose hash did not change; an event whose
reviewed hash no longer matches is kept and reported by `check_drafts` (`source_sha256 differs`)
until a reviewer reads the new version. A later valid event, independent of every covered author, that read the current version of every
item the stale event covered supersedes it: the stale event stays in the history and is no longer
reported (a revision request, the revision, then a new review passes). The screens are
recomputed from the records and the file must equal them; the machine record is the row's own claim and `tests/test_sat_machine_sat1.py`
holds it equal to what the checks regenerate. Scope and time are `n/a` with the reason "belongs to
#370". An `editorial` event is the independent check of one batch by a reviewer of another model
line, and independent of **every** author the batch covers (another family wherever any covered
author is of the reviewer's family): its `id`, date, the
author lines and items it covers, the `source_sha256` of the item hashes it read, a verdict
(`pass`, `revise`, `blocked`) and the report path `reviews/sat/<form>/editorial-<batch>.md`; its
findings are rows of `findings`. The sealed blind solves are #370's and are not done here. When #370
runs them it moves a row into `checks.yaml`, which requires the blind-solve reference.

Solver independence follows the ruling on #357: a solver is a model *line*, and every version of
a line counts as one solver. A solver never solves an item its own line wrote or edited. Every item
needs one solve from a family other than the author's; where two solves are required (a hard item),
they come from two different lines, neither the author's, at least one of another family.
`check_drafts` enforces it from the `line` and `family` of each solve and of each editorial
reviewer.

**Reason.** The same two-stage evidence as BC (author side first, solves later) without waiting for
solves to start; recomputed screens cannot be typed to say "clear".

**Rejected.** Extending `checks.yaml` (every covered row needs a blind-solve ref, so the file would
be invalid until #370); reusing the BC ledger schema (calculus fields: `rounded`, `truncated`,
`calc_path`); typing the screens by hand.

### 8. Duplicates and misleading clues

**Choice.** `apcy dupes` now reads SAT records: a record with a `stem` and a `key` list and a `slot`
is a unit (an spr item has no options), the `passage` (paragraphs, texts, lead and notes, a table's
cells and alt) joins the context beside the figure alt text, and the worked answer may be called
`rationale`. The exam, drill and BC behaviour is unchanged (the suites hold it). `sat_clues.py` adds
the screens a duplicate check cannot: option length (the longest within 1.8 times the shortest; the
key not the longest or the shortest by more than 25 per cent); shared wording (the key must not be
the option most like the others by 0.20); a hedged key beside an absolute distractor; one option
that ends differently (not in Standard English Conventions, where the options are fragments); a key
that alone repeats four words of the stem; and an *a* or *an* before the blank that fits only some
options. Key position is checked per module once its choice items are all drafted: a letter is the
key 4 to 10 times in 27 (Reading and Writing) or 2 to 7 times (Math), no run of more than 3 and at
most two runs of 3, and no period of 2 to 4 over 8 or more items. The thresholds are practice
values, loose by design, and the editorial reviewer covers the rest.

**Reason.** Test-wise cues are a defect the solves will not find (a solver who guesses by length
still gets the item right). The key-position rules need whole modules, so they are notices until
a module is complete.

**Rejected.** A new duplicate tool for SAT (the normaliser already masks numbers and names); a tight
threshold (a rule that fires on a third of good options is switched off in a week).

### 9. Coverage of both paths

A form is four paths: `r1` then `r2-lower` or `r2-upper`, and `m1` then `m2-lower` or `m2-upper`.
The blueprint reserves the two second modules of each section as twin slot sequences with their
own difficulty mix (`r2-lower` 14 easy, 10 medium, 3 hard; `r2-upper` 3, 10, 14; the Math twins 10
easy, 9 medium, 3 hard and the reverse). Drafting covers both ends by treating each twin slot as
an item with its own band: a slot is drafted for the difficulty it names, the key-position and clue
screens run per module, and the first module of a section is drafted before the twins because every
path crosses it. `sat items plan --complete` and the existing path rules of `apcy blueprint sat
check` (items presented, scored and minutes of every path) make a path complete only when its
modules are complete, so a lower or an upper path is not complete until all of its modules are
drafted; the editorial check reads one module at a time. The pilot drafts from `r1` and `m1`, which
all four paths share.

**Reason.** A student on the upper path would otherwise meet a module of easy questions nobody
checked, and a lower-path student a module of hard ones.

**Rejected.** Drafting one second module and deriving the other (a difficulty is a property of an
item, not of a module); drafting by skill across modules (the module mix is what a path measures).

## How to draft a question

1. Read the slot in `blueprints/sat/<form>.yaml`: domain, skill, difficulty, format, stimulus kind
   and graphic, subject area or calculator use, seconds. The record echoes it exactly.
2. Write the passage or stem as original prose with invented names. Register a place, a thing or a
   person a second item could reuse in `registry/scenarios.yaml` under the form's `sat-N`.
3. Reading and Writing: write the key's supporting words into `support.quotes`, name each wrong option's
   one flaw in `distractors`, write a rationale that opens "Choice K is correct" and names the other
   three. Math: write `params`, `bindings`, `task` and a digit-free `skeleton`; write the figure spec and run
   `sat items figures FORM --write`; paste the generated alt text and long description.
4. Math: add the item to `tests/sat_machine_sat1.py` with two methods and its distractors, then
   regenerate the ledger (`--ledger --write`). A spr key must be an exact rational; derive every
   accepted form with the helper and see the carry cases hold.
5. Run `sat items check FORM`, `sat items ledger FORM`, `apcy dupes items/sat` and the tests.
6. Hand the batch to a reviewer of another model line for the editorial check; leave the sealed
   solves to #370.

## The pilot

| Item | Key | Stimulus / figure | Check kind | Result |
|---|---|---|---|---|
| `sat-1-r1-q08` | C | paired text: an editor's reason for modernised spelling and a critic's ranking of duties; the key relates the two | mechanical | rules pass; both quotes verbatim; rationale names A to D |
| `sat-1-r1-q12` | A | text and a 4-row table of seed germination days (alt generated) | mechanical | rules pass; quote and cells verbatim; table alt equals generated |
| `sat-1-r1-q16` | B | conventions: a semicolon and a comma around *however* between two sentences, one blank; each distractor has one clear error | mechanical | rules pass; convention named; article screen not applicable |
| `sat-1-r1-q25` | B | five notes on a reading room; key draws on notes 1 and 3 | mechanical | rules pass; two distinct notes in range |
| `sat-1-m1-q02` | B | `function-graph` of a parabola, five marked lattice points | structural | exact fit and evaluation agree; three sign distractors reproduced; SVG read back |
| `sat-1-m1-q06` | 8 | context only (a mosaic panel's area) | exact | scan and quadratic formula (discriminant 529) agree; accepted forms `8`; 15, -15, 113 refused |
| `sat-1-m1-q09` | 312.5 | context only (two percent changes); calculator path `281.25/0.75/1.2` | exact | division and half-dollar grid agree; accepted forms `312.5`; 375, 300, 468.75 refused |
| `sat-1-m1-q14` | A | `bar-graph` of 20 students' books read; mean 2.65, median 2.5 | exact | sorted list and cumulative counts agree; calculator path reads 2.65; SVG read back |
| `sat-1-m1-q16` | C | none (compose two linear functions) | exact | inverse-then-evaluate and `g(u) = 2u + 11` agree; three distractors reproduced |

## Module m1 of sat-1

All 22 slots are drafted. The 17 slots after the pilot (every key is recomputed in
`tests/sat_machine_sat1.py` by two methods that share no code; every named wrong value or option is
reproduced from the same params; each `spr` key is an exact rational and its accepted forms are
derived twice and compared with the grader):

| Item | Key | Stimulus / figure | Check kind | Result |
|---|---|---|---|---|
| `m1-q01` | D | none; `5(x - 2) = 3x + 12` | exact | collect terms and scan agree; 3 distractors reproduced |
| `m1-q03` | C | context; a pump's unit rate and hours to minutes; calculator reads 960 | exact | rate and whole-interval counts agree |
| `m1-q04` | B | `geometry` polygon ABCDEF, four sides labelled; calculator reads 58 | exact | rectangles and the shoelace formula on the drawn corners agree; SVG read back |
| `m1-q05` | 26 | `function-graph` of a line, two marked points; extrapolation to 11 hours | exact | slope from the points and the curve's own expression agree; accepted form `26` |
| `m1-q07` | A | none; a line from slope and a point | exact | intercept and a two-point test agree |
| `m1-q08` | D | none; a line meets a parabola; graph slot | exact | quadratic formula and a scan agree; plotted curves cross at the key |
| `m1-q10` | C | context; two ticket types | exact | elimination and every split tried agree |
| `m1-q11` | D | none; `(2x - 3)(x + 4) - (x^2 - 5)` | exact | coefficients and seven evaluations agree |
| `m1-q12` | 42 | none; an isosceles triangle's angles | exact | angle sum and a scan agree; accepted form `42` |
| `m1-q13` | C | none; two inequalities, four ordered pairs | exact | substitution and the allowed y-interval agree |
| `m1-q15` | B | none; the minimum of a quadratic | exact | vertex formula, completed square and a scan agree |
| `m1-q17` | 9 | none; `sqrt(x - 5) = x - 7`, extraneous root 6; graph slot | exact | squaring and an `x = 5 + k^2` scan agree; the plotted curves meet once |
| `m1-q18` | 5.4 | none; a perpendicular line's x-intercept (pretest) | exact | slope and a parametric line along the normal agree; accepted form `5.4` |
| `m1-q19` | A | `geometry` right triangle with an altitude, `AD` and `DC` labelled | exact | `AB^2 = AD * AC` and a cross product on the drawn points agree; SVG read back |
| `m1-q20` | D | `scatterplot` of eight points; the least squares line (pretest); calculator checks the point of means | exact | `Sxy / Sxx` and Cramer's rule on the normal equations agree |
| `m1-q21` | B | none; `3/(x - 2) - 2/(x + 1)` | exact | numerator coefficients and nine exact evaluations agree |
| `m1-q22` | A | none; constants that make a system dependent | exact | scaling and a vanishing determinant agree |

The module's keys in order of the choice slots are `D B C B A D C D C A B C A D B A` (each letter
four times, no letter twice in a row). Two things changed outside the items: `apcy dupes` no longer
reports two questions only because their numeric options share signs (a set `-<n>, -<n>, <n>, <n>`
is compared as written, like four `<n>`), and the registry `sat-1` namespace gained three settings
and three objects.

## Unsettled

* **Calculator mode (settled).** The blueprint's `switchable` mode is now permitted by the `sat/1`
  profile (`policies.calculator` gained `switchable`), and the plan source writes the blueprint's
  mode unchanged; a complete scaffolded `sat-1` compiles with no override.
* **Figure block (settled).** Figures are v2 figure blocks (ADR 0008) and no longer paragraphs; the
  SVGs `sat_figures` draws pass `svg_safe` at compile time (a test compiles the complete form).
* **Notes as bullets.** There is no list block, so notes compile to `• ` paragraphs (decision 2).
* **Geometry figures (settled).** The `geometry` kind is built (decision 6) in its smallest form;
  `sat-1-m1-q04` and `q19` use it. Four slots of the later modules still need it. A figure that
  needs more (a tangent mark, an equal-length tick, shading) extends the kind with its own test.
* **Mixed namespaces.** `sat-N` uses the BC namespace shape (settings, objects, people).
* **Sealed solves, editorial report, scope and time screens.** Left to #370 and to a reviewer of
  another family; the pilot ledger has `solves: []` and no editorial event.

## Work left for the other 138 questions of `sat-1`

Reading and Writing: 77 questions (62 text, 8 notes, 2 paired, 2 line graphs, 1 bar graph, 2 tables)
across four modules; at the pilot's pace of four questions a batch, with the length and the quote
check taking most of the time, about 20 batches. Math: 61 questions, 14 student-produced (5 of them
with a graph or a data display), 7 that need a calculator path, 6 geometry figures that need the
`geometry` kind first, and a `tests/sat_machine_sat1.py` entry for each; about 15 batches plus one
change to build the geometry generator (a day of work comparable to `sat_figures`). The editorial
check is one reviewer pass per module. (Module `m1` of `sat-1` is now drafted: see the table
below.) Forms 2 to 5 are 4 x 147 further questions drafted the same
way, and each needs its registry namespace filled.
