# SAT domain guide review

> This record covers #406 at `f9cd6be7`. For the expanded collection, see
> the [mixed practice and lab review](drills/README.md).

The [plan](../../../study-sat/plan.md) links the eight domains, worksheets
and separate keys. Each profile skill has a worked example, an error to
diagnose and a direct link to the corresponding task. The entry checklist
asks the learner to name the task, support an answer, identify a mistake
and retry unaided. The pacing exercises approximate the local module times.
No raw result predicts a scaled score or a routing cutoff.

## Inputs and authors

The [source list](sources.sha256) pins the collection, SAT profile and
local timing and response rules at `8416f4b602f3b1006d11c3beaf30d62a430e5293`.
The comparison bank was the 147 SAT-1 items at that revision. All scenarios,
texts, examples and the diagram were written for this project. Reviews used
the local materials only. These checks assess internal consistency and overlap.
They cannot certify uniqueness against outside publications.

Sol and Terra prototyped the evidence and data guides independently on
`753e279f`. Two readers saw anonymized copies. Each scored both on a
100-point scale. The table divides each score by ten before averaging.

| Prototype | Branch tip | Astra | Luna | Mean |
| --- | --- | ---: | ---: | ---: |
| A, Sol | `bf64f7bf` | 9.525 | 8.100 | 8.8125 |
| B, Terra | `9b7dbe44` | 9.275 | 8.800 | 9.0375 |

B supplied the structure and more opportunities for fresh practice. We
separated the initial diagnostic from the worked keys and retained explicit
error analysis. Luna expanded the lessons across all eight domains and
implemented coverage checks. Astra integrated the changes, repaired the
algebra examples and notation, and revised later examples and cross-links.

## Answer checks and revisions

Sol solved all 30 prompts before reading the keys at `1f7b4caa` and again
at `e898b995`. The [second worksheet pass](sol-worksheet-pass.md) is a
historical record. Both passes agreed with all intended answers. Sol also
checked examples and alternatives against the bank. The reviewer wrote the
other prototype, and the reviewers and authors share a model provider.
These are model checks. They supply no human readability or timing data.

- Early revisions replaced a stated fact with an inference from closing
  time and firing duration, separated the systems problem from the bank,
  corrected distractor explanations and varied practice contexts.
- Sol re-solved M-GT-03, RW-S-01 and M-PDA-02 at `35e4a18b` before opening
  their keys. The remaining 27 prompt and key pairs matched the second
  pass. A later correction to the M-GT-02 explanation states that the
  measures of the angles at different vertices sum to 180°. The RW-I-02
  example distinguishes what the library did from future plans. These
  changes leave the student worksheets and all answers intact.
- **Geometry.** The new ramp uses rise 4 and run 7. It replaces an example
  that disclosed a bank ratio. The current worksheet replaces the earlier
  6–8–10 triangle. Its hypotenuse is 29 because 20² + 21² = 29². At P,
  sine, cosine and tangent are 21/29, 20/29 and 21/20. At Q the legs trade
  roles, giving 20/29, 21/29 and 20/21.
- **Sentence boundaries.** A supplies a comma followed by “but” between
  clauses. B creates a comma splice, C leaves commas around “however”
  between independent clauses, and D puts the comma after “but.”
- **Percent change.** The worksheet answer is 25 from (30 − 24)/24.
  A guide example using 120 and 102 gave away the factor in lower Math
  question 13. The final example loses 18 of 150 visits, or 12%. The
  resulting 132 visits check by subtraction. The separate share example
  rises 12 percentage points, a 60% increase relative to the original 20%.

The text moves from short tasks to a worked method and a concrete error.
Students can use the worksheets alone. The plan and keys tell them when
to check their work. Numeric entry instructions follow the local response
rules. The diagram includes text describing all three dimensions.

## Printed checks

Each size has 25 PDFs and 33 pages. Both runs passed 209 automated checks
each, including metadata, links, fonts, text and layout. The 26 source
hashes in each output match the corresponding Git blobs. Luna inspected the
preceding proof set, found a collision on the prism, then checked the
revised geometry and data pages in both sizes. Those two guides were the
only PDFs that changed per size. The prism labels now clear the edges.
A final wording pass changed just the inference guide and geometry key
per size. All 16 practice PDFs were checked separately for answer sections.
The validator also rejects a worked-answer subheading in a worksheet. The
eight guides link to their own practice sheets. No physical print or
assistive technology trial was performed.

Use the locked repository PDF environment. From the repository root,
verify the [inputs](sources.sha256) and rerun these commands. The [archived inventory](print.sha256) includes TeX logs for the original
run. The logs vary with the font cache. Compare the reproducible PDFs
and JSON reports on a clean rebuild.

```sh
sha256sum -c reviews/sat/study/sources.sha256
uv run --offline apcy study-sat check --complete
uv run --offline pytest tests/test_sat_study.py tests/test_bc_study.py
out=$(mktemp -d)
for paper in a4 letter; do
  uv run --offline apcy study-sat render --paper "$paper" -o "$out/proof-$paper"
  uv run --offline apcy study-sat render --paper "$paper" -o "$out/proof-$paper" --check
done
inventory="$PWD/reviews/sat/study/print.sha256"
(cd "$out" && grep -E '[.](pdf|json)$' "$inventory" | sha256sum -c -)
```
