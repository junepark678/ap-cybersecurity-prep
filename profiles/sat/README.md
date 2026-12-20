# SAT local practice routing

The `sat/1` profile defines the `min-correct` v1 local practice rule for each section.

| Section | First module | Scorable items | Correct responses required for upper |
| --- | --- | ---: | ---: |
| Reading and Writing | `r1` | 25 | 15 |
| Math | `m1` | 20 | 12 |

Each section uses its own first-module responses. Pretest items are excluded. Blank and unanswered items at submission or timeout count as incorrect. Exactly meeting the threshold selects upper.

For Math student-produced responses, routing v1 compares the trimmed response against listed forms. List each accepted form explicitly, such as `0.5`, `.5`, and `1/2`. #372 replaces this comparison with the shared response grader.
