# SAT local practice routing

The `sat/1` profile defines the `min-correct` v1 local practice rule for each section.

| Section | First module | Scorable items | Correct responses required for upper |
| --- | --- | ---: | ---: |
| Reading and Writing | `r1` | 25 | 15 |
| Math | `m1` | 20 | 12 |

Each section uses its own first-module responses. Pretest items are excluded. Blank and unanswered items at submission or timeout count as incorrect. Exactly meeting the threshold selects upper.

For Math student-produced responses, routing uses the shared response grader (#372) that results also use. Store each accepted value once, exactly, such as `1/2` or `2/3`; the grader accepts equivalent forms such as `.5` and `2/4`. When the exact decimal does not fit the field, it also accepts the value cut off or rounded at the most places that fit in each written form: `.6666` and `.6667` for `2/3`, or `0.666` and `0.667` with the zero before the point. A response is graded as typed, so one with spaces is not correct. Any equal value earns credit, so a prompt cannot ask for one representation. An attempt saved before #372 keeps routing v1's comparison in its route and its results. See `docs/contracts.md` and `specs/sat/responses-and-scoring.md`.

The profile's `domains` (#373) list the eight domains of `specs/sat/blueprint.md`, four per section, each with its skills (thirty in all), under their descriptive names. An item's optional `domain` and `skill` must be IDs from this list. Results count keyed questions by domain and skill as raw counts only; an item without them is counted as unclassified. No scaled or estimated score is worked out from any count.
