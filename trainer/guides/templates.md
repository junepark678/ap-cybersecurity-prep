# Writing a template

Read [the README](../README.md), [your program guide](other-programs.md), ADR 0010 section 3.4 and the top of `tools/apcy/trainer/template.py`, which holds a complete module. Worked templates: `templates/bc/u3_chain.py` (formulas) and `templates/cy/topic_3_4.py` with `cy/solvers/topic_3_4.py` (tables), both under `tools/apcy/trainer/`.

## Is it natural?

Yes when the answer follows from the printed facts by a procedure, and the draw changes what the student has to work out. No when the point is a judgement, when variants would differ in names, or when a solver could only repeat `draw`. A mixed skill is normal: template the procedure and write by hand what it cannot ask (a table, a graph, a justification, a placement).

The module is `tools/apcy/trainer/templates/<bc|cy|sat_math>/<module>.py`, with `SKILL` and `TEMPLATES`. Nothing registers it. Set `author` to your model.

## `draw`

- Use only `rng`. Draw what matters first (which kind of case, which class of answer), then the numbers, or one answer fills the level.
- Give each level a different demand, not bigger numbers. Chain rule: one layer of a line, one layer of a polynomial, three layers.
- Set `identity` to what is asked, so that changed names do not count as a new question.
- Where the draw holds fewer than 40 different questions, set `count`, a number or one per level. Never pad.
- Raise `Reject` for an ambiguous or trivial draw.
- Scenarios must be true to a professional. Firewall packets use real port and protocol pairs; a file someone runs is a script, not a PDF.

## Distractors

Name each mistake, write its feedback, and compute the option by making that mistake. Then read the four options without the stem, for every family you draw.

- One-slip options all resemble the key, which is then the majority in each feature. Offer the key, slip one, slip two and both: each feature appears twice.
- In mathematics the right answer is often the longest, with the largest number. Add slips that lengthen or enlarge (the product rule on a composition, a factor counted twice), and measure how often "take the longest" wins over your variants. In the chain rule pilot it won on 82% of hard variants before this and 55% after, where chance is 25%.
- A slip that prints as nonsense (`2x/x`) is an option nobody takes. Drop it for that family.
- Two slips can give the same value in another form, or for one unlucky number. The engine fails the variant; it does not redraw. Compare and `Reject` in `draw`.
- A trap id must be on the skill's sheet.

## `solve`

It sees only the print: stem, passage, options, format. It must reach the key another way and must not import what made it. Differentiate numerically when `draw` used rules; walk the printed rows when `draw` used a helper.

Wherever several values or forms could answer, judge every option. Words, formulas and tables: return the list of ids that are right, and the engine demands exactly the key. Do not compute one string and look for it. Numbers may be returned as values. A `solve` that reads words needs a pattern that fails on anything unexpected.

## Printing maths

Build TeX with `mathwrite` (`term`, `power`, `polynomial`), which avoids `1x`, `+ -3` and `x^1`. Join like powers: a student writes `x^5`, not `x^2 x^3`. Put a bracketed factor before a function, `(3 + \sin 2x)^2 \cos 2x`: after one it reads as its argument, and `mathread` refuses it. Use one level of fraction. Cancel what cancels. Check that every option, not only the key, is defined where the solver evaluates it, or that a failure there means "not this one".

## The question line, forms and solves

The last paragraph of the stem is the question. Keep drawn words and names out of it: one blind solve is asked for each level and each different question line (numbers aside). A verb drawn into that line makes three forms of one level. The chain rule template costs 3 solves; a permissions template that draws read, write or execute costs 3 for one level.

Explanations vary with the key too. A sentence that is true of an attack was once printed under "no sign of these attacks". Read one variant of every kind of key.

## Look, then check

```sh
uv run python -c 'from apcy.trainer import template as t
b = t.build("bc-u3-chain", cache=None, processes=1)
print(*b.failures[:10], sep="\n")
for i in b.variants["bc-u3-chain"][:6]:
    print(t.plain_text(i["stem"]), [(o["correct"], t.plain_text(o["content"])) for o in i["answer"].get("options", [])])'
uv run apcy trainer check <skill>
```

Read at least five variants of each level, then all of one level's options down the page.

## Solve, rule, lock

1. `uv run apcy trainer solve-sheet <skill> -o <tmp>/solve.yaml` lists one variant per level and question line, with the hand-written items. A model of another line solves it; `record-solve` takes the answers.
2. Rule on each disagreement as the README says. If the template was wrong, fix it and solve again: a row binds to the printed question and the key.
3. `uv run apcy trainer lock <skill>` comes last. It pins version, count and digest, and `check` then refuses silent changes.

Until the lock is on `main`, keep `version` 1 and lock again after a change. Afterwards any change in output needs a higher `version` and new solves.

## Cost

Measured on the chain rule pilot (sonnet-5.6, shared and busy machine): the template, 120 variants, about 3 minutes from first line to clean build, including three rounds of fixes; about 8k output tokens and 25k read, estimated from file sizes. With 3 hand-written questions, a graph and the sheet: 8 minutes. Ten firewall questions, a sheet and a script tracing their lists: 4 minutes. `check` for one skill: 6 seconds. Blind solving, review and fixes are not in these figures and have cost more than writing.
