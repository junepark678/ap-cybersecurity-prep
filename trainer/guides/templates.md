# Writing a template

Read [the README](../README.md), [your program guide](other-programs.md), ADR 0010 section 3.4 and `tools/apcy/trainer/template.py`'s top. Examples under `tools/apcy/trainer/templates/`: `bc/u3_chain.py` (formulas, tables), `cy/topic_3_4.py` with `cy/solvers/topic_3_4.py`. For SAT: `tests/trainer/samples/sat_math/linear_equation.py`.

## Forms first

List the exam's forms of the skill and give each to a template or a hand-written item, at least two in each level. No form has only one status or sign. Look for a rule that answers a whole level without the mathematics.

Template a form when a procedure gets the answer from the printed facts and the draw changes the work. Write judgements by hand, and what a solver could only check by repeating `draw`. Scope comes from the issue, not the specification.

The module is `templates/<bc|cy|sat_math>/<module>.py` (`u3_chain`, `m_a_04`), with `SKILL` and `TEMPLATES`. On `Template`, set `author` to your model, `est_seconds` (one number, or one per level) and, in Cybersecurity, `lo=("3.4.B",)` and `code="2.C"`: without them `check` refuses every variant.

## `draw`

- Use only `rng`. Draw what matters first (kind of case, class of answer), then numbers, or one answer fills a level.
- Each level makes a different demand, relative to the skill: not bigger numbers or a changed constant.
- Levels, and draws within a level, may ask different kinds of question, choice or typed.
- A level costs one blind solve for each **question line**: the stem's last paragraph, or else its last formula. Lines are compared with numbers ignored, but not signs or fractions. So give the question its own paragraph, with no drawn words or names: "How many were sold at $8 each?"
- Set `identity`, what is asked, wherever options are drawn. Where a level holds fewer than 40 different questions, set `count`. Never pad.
- Raise `Reject` for an ambiguous or trivial draw. It redraws everything, so a family picked at random that rejects often nearly vanishes: loop inside the family.
- Scenarios must be true to a professional: real port and protocol pairs; a file someone runs is a script, not a PDF.

## Answers

Choices: `distract.choices(key, mistakes, why=..., rng=rng)`, each mistake `(value, feedback, trap)`. It drops one equal to the key or to another. Without `rng` it takes the first three.

Typed: `Numeric(key, distract.near(key, mistakes), entry="sat")`, or `Short(key, format, near)`.

Make each mistake as a student would. A value taken from the generator's own formula can belong to a route nobody takes, and its feedback is then untrue. Check each feedback against that route.

Leave out slips nobody makes or that print as nonsense (`2x/x`). Decide on a rare one before drawing numbers, or it gets lost. Trap ids come from the skill's sheet.

Two mistakes giving one value in two forms fail the variant without a redraw: compare and `Reject`.

## The key's shape

In each level and the whole template, the longest option, the shortest, the one with the largest number outside exponents and the one most like the others may each be the key at most n/4 + 3·√(3n)/4 times: 18 of 40, 44 of 120.

Given more than three mistakes and `rng`, `choices` picks three to meet this, so each family needs honest mistakes longer and shorter than the key, with and without a larger number. In maths the key tends to be longest: look for slips that add a term or factor. Options that each change one part of the key leave it most like the rest. If no honest pool passes, ask for a typed answer.

Measure each form alone, also for guesses such as "the sum of two others": averages hide them.

## `solve`

It sees only `q.stem`, `q.passage`, `q.options` (pairs of id and blocks) and `q.format_hint`. It imports nothing that made them and takes another route: numerical derivatives where `draw` used rules.

It refuses what it does not understand: an unknown question line, a line that is not linear, a second solution. Where several forms could answer, judge every option and return the ids that are right; the engine demands exactly the key. Numbers may be returned as values. A read formula raises `ReadError` outside its domain: catch it around the evaluation and count that option wrong. `mathread.read_equation` returns two sides; pass each `.exact()` only its own variables.

## Printing maths

Build TeX with `mathwrite` (`term`, `power`, `polynomial`), which avoids `1x`, `+ -3` and `x^1`. Join like powers (`x^5`, not `x^2 x^3`) and bracket no single term. Put a bracketed factor before a function, `(3 + \sin 2x)^2 \cos 2x`: after one it reads as its argument, and `mathread` refuses it. Use one level of fraction.

Explanations show this variant's working, true for every kind of key.

## Hand-written items and sheet

For a computable hand-written answer, set `check: {kind: machine, hook: "sat_math.m_a_04:s05"}` with `CHECKS = {"s05": fn}`. `fn(q)` returns the value or option id (`q.options` is a dict here); it needs no blind solve. Template options and near values count toward a trap's three links. A calculation's worked example shows where each trap bites.

## Look, then check

```sh
uv run python -c 'from apcy.trainer import template as t
b = t.build("bc-u3-chain", cache=None, processes=1)
print(*b.failures[:10], sep="\n")
for level in ("easy", "medium", "hard"):
    for i in [i for i in b.variants["bc-u3-chain"] if i["difficulty"] == level][:5]:
        print(t.plain_text(i["stem"]), [(o["correct"], t.plain_text(o["content"])) for o in i["answer"].get("options", [])])'
uv run apcy trainer check <skill>
```

Then read a level's options.

## Solve, rule, lock

1. `uv run apcy trainer solve-sheet <skill> -o <tmp>/solve.yaml` lists the hand-written items and one variant per level and question line. A model of another line solves it; `record-solve` takes the answers.
2. Rule on disagreements as the README says. A row binds to the printed question and key.
3. `uv run apcy trainer lock <skill>` comes last; `check` then refuses silent changes.

Until the lock is on `main`, keep `version` 1 and relock after changes. Afterwards changed output needs a higher `version` and new solves. If only some forms changed, name in `seed_version` the version whose draws the others keep.

## Cost

A template took 3 minutes and 35k tokens to a clean build, a skill 8 to 14 minutes. Solving and review cost more.
