# Procedural practice

[Open the worksheets](../../study/drills/README.md) to practice on paper.
Each worksheet links to its own answer page. The Markdown files work offline.

## Make a fresh set

From the repository root, set up the locked environment once. Then choose a
kind, a nonnegative integer seed and a positive count. The default count is 12.

```sh
make setup
uv run apcy drills generate --kind packet-trace --seed 715 --count 8
```

This writes two Markdown files in `build/drills/packet-trace/`.
Open `seed-715-8.md` first. Use `seed-715-8-answers.md` to check your work.
Change the seed for another set. Choose a different parent directory with
`-o DIRECTORY`. Repeating the same command replaces the same pair.

| Kind | Task | Framework |
| --- | --- | --- |
| `numeric-to-string` | Expand three octal digits into nine permission characters. | 5.2.D |
| `string-to-numeric` | Read a long listing and recover three octal digits. | 5.2.D |
| `chmod` | Predict the new mode and identify every changed class. | 5.2.D |
| `file-access` | Find a caller's rights or list the classes that grant one right. | 5.2.D |
| `packet-trace` | Identify the first matching rule and its action. | 3.4.B, 4.3.D |
| `rule-swap` | Give the first matching rule and action before and after a stated row move. | 3.4.B, 4.3.D |
| `login-window` | Count failures for each source and interpret the busiest source's evidence. | 4.2.B, 4.4.D |
| `request-class` | Cite evidence for a named suspicion or compare original request bytes with the oversized cutoff. | 5.6.E |
| `key-exchange` | Name both keys for each of two confidential messages. | 5.3.A, 5.4.A |
| `keyspace` | Compare sizes, count keys, estimate guesses or add bits for an exact factor. | 5.4.B |

## How to read the evidence

- Work on paper. A regular file's first dash is the file type. A caller who
  owns the file uses the owner triplet even when also in the file's group.
  Some commands combine changes with commas. Apply them left to right.
  The worksheets explain the additional `=` notation for replacing a triplet.
- In a rule table, trace the original order first. Then move the stated row
  with its label, keep the other rows in order and trace again. A new
  deciding row can give the same action.
  The procedural tables extend the calibrated network format in two columns.
  Direction can be ALL (both directions) and the destination port can be
  an inclusive range. These variations give practice matching packet fields
  independently. Exam records still use the certified grammar.
- Login windows include both boundaries. Count failures for **each** source
  before interpreting the busiest one. The exercise supplies context for
  both sources separately from the log. A burst across many accounts cannot
  establish that one password was reused or that the pairs came from a
  breach. Without that information, report insufficient evidence for those
  multi-account cases. The exercise sets its own burst threshold.
- Request values appear as isolated tokens. A parent path stops at
  `[omitted]`. For a named suspicion, identify the field and the clue it
  contains. For a size question, say whether the original request is below,
  at or above the cutoff and give the difference in bytes. The response size
  is a separate field. An indicator supports a suspected attempt. Confirming
  success requires more evidence.
- For keyspace questions, use one hypothetical algorithm throughout.
  Estimate average guesses as half of all possible keys.

## Rebuild and verify

```sh
uv run apcy drills generate --kind packet-trace --seed 715 --count 8 --check
uv run apcy drills generate --all
uv run apcy drills generate --check
```

The first command checks the fresh pair. The second rebuilds the 100 pairs in
`study/drills/generated/`. The collection takes the first ten seeds per kind,
starting at 1, whose twelve problems are disjoint from earlier sets of that kind.
Seed numbers can skip. For example, two listings with the same nine bits
are one conversion even if their sizes differ. A fresh sheet excludes repeats
from the previous 100 problems. Finite topics can recur after that.

The last command compares the complete collection byte for byte and rejects
missing, changed or extra files. Checks leave the destination untouched.
Regeneration leaves unrelated files in place. Review any extras reported by
`--check` after a generator change.

The generator checks for broken text and incomplete redaction, then stages
both pages for the repository's safety and `study` ownership checks before
writing. The same gates scan committed pages. The style gate applies to exam
and topic items. Topic YAML and its own `apcy study drills --check` remain
separate from these generated pages.

Solvers use the verification helpers on the printed data. The log indicators
extend the parser with predicates for the redacted fields and exercise
context. The generator redraws ambiguous or trivial problems, including
unchanged modes, redundant edits, shadowed rules and tied source counts.

```sh
uv run pytest -q tests/test_drill_answers.py tests/test_drills.py tests/test_drill_indicators.py
```

These tests reproduce 200 random seeds per kind and independently check the
24,000 printed answers. They also solve the 1,200 committed problems, inject
degenerate draws, exercise rejection and redraw, and compare the committed
pages with fresh output. `make check` includes the collection check.
