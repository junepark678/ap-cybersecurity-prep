# Calculus BC independent editorial plan review, round 1

- Date: 2026-12-21
- Revision: `bc-2027-r1`
- Protocol: `bc-checks/1`
- Reviewed commit: `1daf55a323c2aadb2d00800b74bd52a2909f5866`
- Comparison base: `5428878fdb7ba37617c123c28ffdd9817d038bda`
- Author: `claude-sonnet-5-5`, family `claude`
- Reviewer: `gpt-6.3-astra`, family `openai`
- Phase: `plan`
- Kind: `editorial`
- Editorial verdict: **pass** for bc-1, bc-2, bc-3, bc-4 and bc-5

## Scope and independence

I reviewed the five blueprint files, the strand index, the profile expectation, the generated free-response matrix, the plan ledgers, the BC rules, the repository's Calculus specifications and the decisions recorded in issue #354.

I used repository material and general mathematical knowledge within the clean-room boundary. I did not consult external exam material, discovery records, reference screenshots or the real exam application.

I independently parsed the YAML records and wrote temporary checks for the allocation, timing, calculator demands, practice distribution, question and point identities, key patterns, cross-form diversity, matrix contents and ledger hashes. Those calculations used the file records directly. I compared their results with the adopted constants and ran the project validator and tests separately.

This review concerns the plans. There are no drafted answers, worked solutions, distractors, figure files or scoring rubrics to solve or certify at this stage.

## Reviewed files

| Form | Blueprint SHA-256 | Verdict |
|---|---|---|
| bc-1 | `b8e7aa59bca3d186bd1acf814267debcd6095cb54765f2542dbb7211f3d33d01` | pass |
| bc-2 | `6067b0f1e09ca8cedb24c0ecd6c0380943fc70acb9fe082b7e565c35a49eb61d` | pass |
| bc-3 | `268ae3ec8f0c94e5308121ecc78b8fc1c9b257a66e928d684d7bca2d5d8ebc52` | pass |
| bc-4 | `be4f94e2fde918811039e1f1a33435b5b4a1757e3f4fd72fd1e992f59f4581aa` | pass |
| bc-5 | `16815b19b8db29b779ae784f238a3a9574b1710d0b5137d55a7639a4041a548d` | pass |

## Section I

All 210 multiple-choice slots have an unambiguous module, ordinal, display number, strand, skill group, representation, calculator class, response format and planned key.

Independent enumeration of the integer counts within the ten BC multiple-choice weight bands gives exactly one vector summing to 42. Every form uses `(3, 3, 3, 3, 5, 7, 3, 3, 5, 7)` in unit order.

The module counts, times, weights and calculator availability agree with the May 2027 format in the repository specifications. The exact allocations, difficulty targets, time reserves, key balance and diversity thresholds are project practice decisions.

| Form | Practices 1/2/3 | Analytic/graphical/tabular/verbal | Active MCQ-B slots | MCQ-A/B seconds |
|---|---|---|---:|---|
| bc-1 | 27/8/7 | 27/7/4/4 | 9 | 3470/2110 |
| bc-2 | 27/7/8 | 26/8/4/4 | 8 | 3375/2110 |
| bc-3 | 25/9/8 | 23/6/6/7 | 10 | 3375/2160 |
| bc-4 | 23/11/8 | 24/8/5/5 | 10 | 3420/2160 |
| bc-5 | 26/8/8 | 23/6/6/7 | 9 | 3370/2160 |

Each practice distribution is distinct and within the specified ranges. Each multiple-choice module includes all four representations. The function families, applied contexts, Part B unit counts, difficulty distributions and individual time budgets satisfy the planning rules. Every module retains at least five percent of its allotted time for review.

All five forms cover parametric, polar and vector-valued work, at least three convergence strands and at least two power-series or Taylor strands in Section I. The combined sections cover the required integration techniques, differential-equation extensions and series error bounds. All 74 strands appear between two and five times in Section I across the batch.

## Section II

I examined all 30 free-response plans, including their 112 parts and 270 rubric-point assignments. Each question has nine points and 810 planned seconds. Each form has exactly three AB-common questions, three BC questions and two applied settings. No AB-common part uses a BC-only strand. Each BC question carries at least five points on BC-only strands.

| Form | Practices 1/2/3/4 | Question 2 | Question 6 emphasis |
|---|---|---|---|
| bc-1 | 22/7/19/6 | Parametric motion | Maclaurin series, convergence and alternating error |
| bc-2 | 22/7/19/6 | Polar area and rates | Tabulated Taylor data and Lagrange error |
| bc-3 | 21/6/20/7 | Vector motion | Differentiated power series and convergence interval |
| bc-4 | 22/6/19/7 | Parametric curve | Taylor derivative pattern and remainder |
| bc-5 | 21/7/20/6 | Polar motion | Series integration, approximation and convergence |

The point allocations and practice quotas agree with the adopted plan for every question. The practice totals remain inside the specified ranges and support a mix of procedural and conceptual work.

The two calculator questions on every form have sufficient active parts and point coverage. Each form supplies definite integration and the required additional operation groups. No Section II Part B plan requires a calculator. No plan declares a dependency on a result from an earlier module.

The operation lists permit implementation with the intended offline, single-variable calculator. In drafting, numerical derivative and root operations must remain separate jobs where both are listed. Polar and parametric work must reduce to ordinary single-variable expressions. Calculator-produced written answers must show the mathematical setup and resulting value.

The following drafting considerations preserve the intended distinctions.

- On bc-2, MCQ 41 and FRQ 2(a) both involve area between polar curves. Give them different mathematical decisions, such as an intersection-bounded region in one and a region requiring a change of radial boundary in the other. Merely changing constants would repeat the solution.
- On bc-3, FRQ 1(d) names the motion-by-integration strand while its calculator operation is a derivative. The drafted part should make the accumulated-motion connection explicit and keep the numerical differentiation independent of a calculator integral. The vector integral in FRQ 2(b) should also ask a different decision from MCQ 34.
- On bc-4, distinguish FRQ 2(b) from MCQ 32 through the geometric question or the choice of integration interval. Preserve the distinction between geometric curve analysis and the applied motion emphasis of bc-1.
- On bc-5, distinguish the series approximation in MCQ 30 from the derivation and error justification in FRQ 6. The latter should require reasoning that a numerical comparison alone cannot supply.

These are drafting directions for the later cross-item screen. The current plans allow those distinctions without changing their allocations.

## Diversity and clue screening

I recomputed all ten pairwise distances from the slot keys.

| Pair | Different positions out of 42 |
|---|---:|
| bc-1 / bc-2 | 35 |
| bc-1 / bc-3 | 31 |
| bc-1 / bc-4 | 33 |
| bc-1 / bc-5 | 29 |
| bc-2 / bc-3 | 30 |
| bc-2 / bc-4 | 29 |
| bc-2 / bc-5 | 30 |
| bc-3 / bc-4 | 35 |
| bc-3 / bc-5 | 33 |
| bc-4 / bc-5 | 36 |

Every pair exceeds the minimum of 28. The per-form and per-module letter counts, run limits and periodic-pattern checks pass.

All 210 concept labels and all 30 free-response archetype labels are unique. I compared all 216 pairs of multiple-choice slots sharing a strand. Every pair differs in at least two fingerprint fields. The minimum distance is two. The five question-2 plans carry their rotation through the actual strands.

I also reviewed overlapping strands across sections and related free-response themes across forms. The plans provide distinct ways to assess the shared topics. The drafting directions above identify the closest overlaps. I found no unavoidable duplicated archetype or misleading clue in the available planning records.

The later drafting reviews must still compare actual prompts, solution templates, answer options, figures and neighbouring items. The plan labels alone cannot establish that those materials are clear.

## Freeze and verification

I recomputed the five raw-file SHA-256 values and all 240 inventory hashes. For a slot hash I assembled the module record from the profile, the raw slot or question plan, and the named strand records, then serialized sorted, compact, NFC-normalized UTF-8 JSON. Every value agreed with its ledger.

I independently reconstructed the matrix question and part fields, including their point totals, skills, timing, calculator operations, scope and strand units. All records matched. Regeneration in a temporary copy reproduced the committed matrix byte for byte.

The following checks passed on the reviewed commit.

- `uv run apcy blueprint bc check --root blueprints/calculus-bc`
- `uv run apcy blueprint bc matrix --check`
- `uv run apcy blueprint bc keys`
- `uv run pytest -q tests/test_bc_forms.py tests/test_bc_blueprint.py tests/test_bc_fixtures.py tests/test_contracts.py tests/test_bc_ledger.py` — 511 passed
- `uv run ruff check tools tests`
- `git diff --check origin/main...origin/bcd0-3b-bc-forms`

The outputs of `uv run apcy hash exams/exam-N` for N from 1 through 5 were byte-identical to the comparison base.

Independent mutations confirmed the following behavior.

- The default batch check rejected four-form, single-form and empty batches. An explicitly requested subset remains a labelled partial check.
- Swapping the planned keys at positions 1 and 23 of bc-5 while updating its header reduced its distance from bc-1 to 27. Both `check` and `keys` rejected it on the distance rule.
- A repeated concept, a repeated free-response archetype and a same-strand fingerprint differing in only one field were rejected.
- Matrix drift was detected by both the matrix command and the full batch check.
- A one-second slot edit made each corresponding ledger stale. The file hash, slot hash and reviewed-event hash checks detected the change.
- All five `ledger-init` skeletons failed the independent-event requirement.
- The original ledgers each reported the expected missing independent editorial event. Temporary copies supplied with independent synthetic editorial events passed the ledger check.

All 48 schema patterns use strict end anchors. Duplicate, foreign and reordered option IDs fail consistently in `conform` and `keys`. A trailing-newline form ID produces a schema diagnostic. A distance immediately below the rounding threshold displays as `0.049999999999`.

## Disposition

The five blueprint plans at the hashes above pass independent editorial review. There are no outstanding editorial findings against the plans.

The accompanying code review identifies two test changes needed for the completed freeze. The synthetic event test collides with the reserved E002 IDs, and the committed-ledger tests should require the actual structural and editorial evidence once recorded. These test changes do not alter the reviewed blueprint content.

This report supports the independent plan events `bc-1-E002` through `bc-5-E002` for the exact hashes listed above. It does not certify any future answer or rubric. Blind solving, numerical evidence, equivalent methods, duplicate and misleading-clue screening, original-figure checks and adjudication remain required when items are drafted. The machine-checkable relationship between numeric evidence and keyed statements remains assigned to #357.
