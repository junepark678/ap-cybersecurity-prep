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
| `string-to-numeric` | Recover three digits from the owner, group and other triplets. | 5.2.D |
| `chmod` | Predict the mode after a numeric or symbolic change. | 5.2.D |
| `file-access` | Use the caller's IDs to choose the applicable class and list all its rights. | 5.2.D |
| `packet-trace` | Identify the first matching rule and its action. | 3.4.B, 4.3.D |
| `rule-swap` | Find the one adjacent exchange that changes the action. | 3.4.B, 4.3.D |
| `login-window` | Count failures for each source and interpret the busiest source's evidence. | 4.2.B, 4.4.D |
| `request-class` | Identify the single indicator in a redacted request and its size record. | 5.6.E |
| `key-exchange` | Name both keys for each of two confidential messages. | 5.3.A, 5.4.A |
| `keyspace` | Compare two lengths for the same hypothetical algorithm and give the exact factor. | 5.4.B |

## How to read the evidence

- Work from the printed fields. File examples describe ordinary binary files.
  UID means user ID and GID means group ID. No commands need to be run.
- In a rule table, order matters. For a swap, compare the final actions.
  A change in the deciding row alone does not count.
- Login windows include both boundaries. The numbered slots and comparison
  marks are local to one problem. Failure counts identify a burst. The separate
  evidence about common guesses, stolen pairs or factory pairs supports the
  classification. The exercise uses several slots for clarity. The framework
  sets no fixed numerical threshold.
- Request markers stand in for removed data. The size recorded before redaction
  can differ from the printed length. Indicators support a suspected attempt
  and do not establish that it succeeded.

## Rebuild and verify

```sh
uv run apcy drills generate --kind packet-trace --seed 715 --count 8 --check
uv run apcy drills generate --all
uv run apcy drills generate --check
```

The first command checks the fresh pair. The second rebuilds the 100 pairs in
`study/drills/generated/`. The collection takes the first ten seeds per kind,
starting at 1, whose twelve prompts are disjoint from earlier sets of that kind.
Seed numbers can skip. For a single large worksheet the generator excludes
duplicates from the previous 100 prompts. Finite topics can recur after that.

The last command compares the complete collection byte for byte and rejects
missing, changed or extra files. Checks leave the destination untouched.
Regeneration leaves unrelated files in place. Review any extras reported by
`--check` after a generator change.

The generator stages both pages for the repository's safety and `study`
ownership checks before writing. The normal gates also scan the committed pages.
Solvers use the verification helpers on the printed data. The log indicators
extend the log parser with predicates for the redacted fields. A draw with no
unique answer, an unchanged mode, a one-sided rule table or insufficient
evidence is discarded.

```sh
uv run pytest -q tests/test_drill_answers.py tests/test_drills.py
```

These tests reproduce 200 random seeds per kind and independently check the
24,000 printed answers. They also inject degenerate draws, exercise rejection
and redraw, and compare the committed pages with fresh output.
