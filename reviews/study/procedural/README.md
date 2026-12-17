# Issue #61 reconciliation

Both reports are preserved verbatim. Their temporary links refer to the
reviewers' original workspaces. The [first verdict](verdict.md) favors A
(`df11436`) for answer verification and procedural depth. The
[second verdict](issue-61-bakeoff-verdict.md) favors B (`e13f858`) for
notation and variety. They evaluated an earlier integration target. This
integration starts from `c027bc3` and keeps its topic bank and gates.

## Decisions

Keep A's free responses, short worked answers, separate Markdown files and
solvers that receive the entire printed problem. Students give every count
or key in a sequence. Use B's choices only where specifying the alternatives
is part of the task, namely which exchange changes a firewall decision.
Retain the ten [documented kind names](../../../docs/study/drills.md) and
one command, `apcy drills generate`, with `--all` and `--check`.

Each row below covers 120 committed problems.

| Skill | Resolution and observed coverage |
| --- | --- |
| Octal to letters | Nine permission characters, 120 distinct modes, 12 with a leading zero. |
| Letters to octal | Long listings, 120 distinct bit patterns, 15 leading-zero results. The type dash is excluded. |
| Apply chmod | 49 single and 45 multi-clause symbolic commands, 26 numeric. Answering which classes changed requires the initial listing. Removing any clause must change the result. The sheet explains assignment and order. Empty assignments are excluded. |
| File access | 75 caller questions, including eight owners in the file group, and 45 inverse questions. Classes have distinct rights. A queried right must distinguish classes. |
| Packet trace | 64 Allow and 56 Deny. Tables include prefixes, ranges and wildcards. The first row must miss. Opposing matches are required and covered rows are rejected. |
| Rule swap | Three matching rows. Exactly one of four listed exchanges changes the action. A different exchange changes only the deciding rule. 103 correct swaps span nonadjacent positions and 69 move a nonmatching row. |
| Login window | Two competing sources and an inclusive count for each. The busiest source suggests online guessing in 30 cases, spraying in 31 and stuffing in 40. In 19 the distinction cannot be made. |
| Request class | 21 SQL, 25 script, 26 traversal, 22 size and 26 neutral cases. The review shows isolated tokens and truncated paths. It rejects multiple signals and sizes in the gap. |
| Key exchange | 83 mixed and 37 entirely public-key exchanges. Students name all four keys. Two shared-only legs are excluded. |
| Keyspace | 40 ratios, 27 counts, 23 half-space estimates and 30 length increases. Check the complete expression, including the final length for increases. |

The index gives qualitative login indicators. The time and count cutoffs
belong to this exercise. Ordinary logs reveal accounts, times and outcomes.
They cannot establish password equality or origin. Both sources have separate
context notes and different interpretations, so the count matters. A common
password across accounts supports spraying. Distinct stolen or factory pairs
support stuffing. With no extra facts, one repeated account suggests online
guessing and multiple accounts leave the pattern unresolved. No password
values or comparison identifiers appear. The two evidence helpers live with
the [log verifier](../../../tools/apcy/verify/helpers/indicators.py).

## Checks and limits

- The [printed-answer test](../../../tests/test_drill_answers.py) parses
  Markdown tables, code blocks and inline responses. It checks complete
  answers against independently derived candidates and the helper-backed
  solution. Its 200 random seeds per kind exercise 24,000 responses, plus
  the 1,200 in the committed collection.
- The [generator tests](../../../tests/test_drills.py) force a bad draw
  and a repeat into every kind, vary process hash seeds with the local tools
  on the import path and check framework membership. Invalid counts and
  seeds produce CLI errors. Seed 13 with 1,500 keyspace problems exercises
  the large-count case. A single run excludes the last 100 tasks so finite
  domains remain usable. The committed sets are disjoint within each kind.
- Publication checks text and redaction, then stages both pages through
  registry and safety before writing. The namespace control removes a
  current study reservation in a temporary copy. Topic Markdown stays
  outside that scan and the existing YAML discovery errors still propagate.
  Style checks remain on source items. The new registered check compares
  all 200 generated files without modifying them or deleting extras.
- Core CI runs on pull requests and on pushes to `main` or `cand/**`.
  An integration-branch push alone does not create a Core CI run.
