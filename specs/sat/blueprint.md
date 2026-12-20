# Digital SAT blueprint

## Verified facts

Status checked 2026-12-21. Source editions and locations are listed in
[sources.md](sources.md).

| Section | Modules | Questions | Time | Average time per question |
|---|---:|---:|---:|---:|
| Reading and Writing | 2 × 27 | 54 | 2 × 32 min = 64 min | about 71 sec |
| Math | 2 × 22 | 44 | 2 × 35 min = 70 min | about 95 sec |
| Total | 4 | 98 | 134 min | — |

There is a 10-minute break between the two sections. Both modules of a section
are separately timed. The first module samples a range of difficulty; the
route to the second module depends on first-module performance. On the
operational assessment, the second module is assembled as a harder or easier
route. The public specifications do not disclose the routing threshold, item
parameters, or exact live item pool.

Reading and Writing uses separate short texts or text-plus-graphic contexts;
the format does not require a long passage followed by a block of questions.
Math consists of discrete questions, including four-choice multiple choice
and student-produced response items. Original practice material may use
tables, charts, equations, and short prose stimuli where relevant.

## Verified content domains

College Board describes approximate domain shares, not guaranteed counts for
each form. Use these percentages for blueprinting, not as an exact form
contract.

| Section | Domain | Approximate share |
|---|---|---:|
| Reading and Writing | Information and Ideas | 26% |
| Reading and Writing | Craft and Structure | 28% |
| Reading and Writing | Expression of Ideas | 20% |
| Reading and Writing | Standard English Conventions | 26% |
| Math | Algebra | 35% |
| Math | Advanced Math | 35% |
| Math | Problem-Solving and Data Analysis | 15% |
| Math | Geometry and Trigonometry | 15% |

The assessment framework organizes Reading and Writing skills around
information and ideas, craft and structure, expression of ideas, and standard
English conventions. Math includes algebraic reasoning, nonlinear and
equivalent-expression reasoning, quantitative/data reasoning, and geometry or
trigonometry. Consult the linked framework in the source record for the full
skill and knowledge descriptions; this spec intentionally does not reproduce
its item examples or instructional prose.

## Practice assumptions

- A full-length local practice form has 98 scored practice items arranged in
  four fixed modules using the official counts and time limits above.
- Practice is linear unless a later implementation issue defines and validates
  an adaptive routing model. Label a fixed form as nonadaptive practice; do
  not imply that its score predicts official SAT performance with official
  precision.
- For a linear form, use an explicitly stated local difficulty mix in each
  section and do not use performance in module one to alter module two.
- Keep each item self-contained or attach only an original, concise stimulus.
  Do not reuse College Board text, figures, questions, or answer choices.
- Module review is a local practice feature. Leaving an earlier module after
  its timer expires is not permitted in the local timed simulation.

## Unknowns

Public sources do not provide a complete current operational blueprint of
item-level skill quotas, exact difficulty proportions, route cut points,
adaptive pool selection, or the equating model. These remain unknown and must
not be invented as official facts.
