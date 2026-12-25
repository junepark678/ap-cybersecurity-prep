# Cybersecurity, Calculus BC and SAT Math

Read [the README](../README.md) first.

## Targets

| Program | Skills | Hand-written | Templates | Sheet |
|---|---:|---|---|---|
| Cybersecurity | 24 | 48 (the 3 or 4 topic drills count) | only where procedural | 1 |
| Calculus BC | 74 | 15, concept or graph | 1 with 2+ levels, else 40 hand-written in all | 1 |
| SAT Math | 20 | 30 | 2, else 60 hand-written in all | 1 |

## Difficulty

| Program | Easy | Medium | Hard |
|---|---|---|---|
| Cybersecurity | Name the control that makes a stolen password insufficient. | Choose the control that fixes the one weakness in a short office scenario. | Given a rule list and a log, find which rule let the traffic in. |
| Calculus BC | Differentiate \(\sin 3x\). | Find a composite's derivative from a table of values. | From a graph of \(f'\), say where \(f(x^2)\) decreases. |
| SAT Math | Solve \(3x+5=20\). | Build and solve two equations from a ticket sale. | Find the constant that leaves a system with no solution when its terms must first be collected. |

## Formulas and typed answers

BC and SAT strings write inline formulas as `\( ... \)` in single-quoted YAML, using the repository's limited TeX (`check` names what is outside it).

Typed answers replace `options` with `accept` and `near: [{value, feedback}]`. `kind: numeric` adds `tolerance: null`, `entry: plain` or `sat`, and `unit: null`; `kind: short` adds `normalize: exact|case|space`, `format` and `keyboard: text|decimal`. A `plain` key with no exact decimal form needs a tolerance; `sat` takes none. Answers involving π, e or a root are choices. Every question must be workable without a calculator app. Where a hand-written numeric answer can be computed another way, set `check: {kind: machine, hook: "<program>.<module>:s01"}`, a `CHECKS` function in the skill's template module. A skill without templates keeps it in `tools/apcy/trainer/templates/<program>/_<module>.py` (hook `bc._u1_ivt:s03`); a name starting with `_` is not read as a template.

## Figures

Write `figures/<name>.yaml` (`schemas/sat-figure.schema.json`) and draw it with `apcy.sat_figures.render_file(spec, svg)`. A bar graph, line graph or scatterplot is 32 pixels per y unit unless `scale` says otherwise, and at most 4096 pixels high: a long y range needs a smaller `scale`, and the error names one. In geometry, `describe_long` names lines and angles by their points' labels and refuses an unlabelled point: label it, or write `long_description` yourself. A function graph calls an unlabelled curve by its id in the spec, and `check` refuses that for an id longer than one letter: label the curve, or write `alt` and `long_description` yourself.

## By program

**Cybersecurity.** `tags` need at least one objective from `specs/framework/unit-N.yaml` and an assessed code from `skills.yaml`. Scenarios use the names, hosts and reserved addresses already listed under `trainer-uN` in the registry. Blocks may be paragraph, list, code, log, table or figure. Keep *always, never, must, only, all, none, every, impossible* out of options, and *verify, reviewer, council, blueprint, slot* out of explanations. The key may be the longest option in at most 30% of a unit's items.

**Calculus BC.** Hand-write what a template cannot test: reading a graph, justifying, a theorem's conditions. A template's options may mix numbers with `\infty` and `-\infty`; two forms of one infinity count as the same option. Its `solve` returns the right ids, or an infinite value as `mpmath.inf` or `-mpmath.inf`.

**SAT Math.** Use `entry: sat` for typed answers. Distractors come from real slips: sign, order of operations, answering for the wrong variable.

**A template is unnatural** when the point is a judgement, variants would differ only in names, or the checker could only repeat the generator's method. Then write by hand to the larger total. A draw with fewer than 40 honestly different versions can still be a template, which declares the smaller number in `Template.count`. How to write one: [templates.md](templates.md).
