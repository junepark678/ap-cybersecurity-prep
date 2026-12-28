# Calculus BC bank review and internal manifest

Issue #405 covers the five forms of `bc-2027-r1` and the study pack.
The comparison starts at `740f86ab`. The original accepted item and study sources
are present at `b7d7064b`. The last #405 score import is in `3dc88d68`.
Use this inventory for a bank build. The individual assembly reports and
their inventories describe the earlier builds on their recorded revisions.

## BC-1 series replacement under #516

The current bank uses Sol's question at `50fbcf299` with the rubric
at `c38b75bf0`. Retain the frozen `maclaurin-ratio-alt-error` slot,
all three strands and all nine point IDs. The task decisions now differ
from those of the rejected pattern. Students filter coefficients by
reflection, test simultaneous convergence for two inputs, and enclose a
value tightly enough to establish a particular integer. A direct
intersection argument suffices in (b). A signed remainder or an absolute
bound works in (c). See [Astra's initial review](comparison/series-astra.md)
and the [final rubric decision](../bc-1/rubric-516.md). The
[comparison supplement](../../../audits/acceptance/recheck-me2/me2-516-terra.md)
cleared the new task structure before the rubric refinement.

The #336 decision authorizes [a single replacement ledger](../../../docs/drafting/review-model-lines.md#bc-1-series-replacement).
The frozen predecessor is `81f5369f`. In the first recheck, the 62 other response hashes and the
historical plan, finding and adjudication records remain unchanged. The
three new revision decisions name their predecessors. The former solves
and scores stay in Git with the original pilot policy.

In the rejected sitting Astra and Terra took 377 and 348 measured seconds in separate student-only
sessions. The tables and seals were committed at `0e6081bb` before scoring. Both matched 42/42 keys.
Terra used descriptions in the timed run. A [separate visual check](../bc-1/figures-516.md)
covered all eight figures. The two model lines share a provider and may
make correlated errors. Their times do not estimate human pacing.

### Euler retest and retained dissent

[Luna's score report](../bc-1/scoring-luna.md) awarded Astra 54/54 and
Terra 52/54. The latter missed the second Euler update and reversed
the comparison. [Sol confirmed the calculations](../bc-1/euler-sol.md).
The comparison is an editorial slot. Its dissent requires revision.
The additional isolated Luna sitting at `ba70a077` took 390 seconds.
Astra independently awarded [47/54](../bc-1/scoring-astra.md).
[Sol](../bc-1/reasons-sol.md) and [Terra](../bc-1/reasons-terra.md) checked
the seven missing points. The final answers agreed but the written
work lacked required reasoning or contained calculation errors.
[The Taylor question](../bc-1/taylor-astra.md) also retains Luna's A
against the two B responses and the numeric check. The rejected ledger
at `1ea6203149b5f83fedd677509727ea4f4c8fbf94` has SHA-256
`80f73888706d9f363f3d4b7fad8d6b3b4723e4023f13454d38b205d301df3a4c`.
No result from that sitting counts for the new form.

Under the follow-up decision on #336, Sol edited just the two linked
prompts at `4d76c2e4` and `2697261e`. Part (a) asks for both updates
and an exact value. Part (b) accepts a direct proof or a justification
that accounts for both steps. The key, rubric, authorship and slot did
not change. [Astra's review](../bc-1/euler-initial.md) led to a
[clarification and approval](../bc-1/euler-accepted.md). Both revised
rows retain the prior hash and Terra dissent. Part (b) also retains
A008. Sixty other response hashes remain identical to the original pilot.

The fresh [Astra and Terra tables](../bc-1/solves) and [seals](../bc-1/seals.yaml)
were committed at `1d9813938d094fe45ca7c0f667de27030d5f8c6e` before
independent scoring. Each solver completed 65 responses in a separate
student-only session and inspected all eight figures. Astra recorded
378 seconds and Terra 389 seconds. Both matched all 42 multiple-choice
keys. These measurements describe model sessions only.

[Luna independently scored](../bc-1/scoring-final.md) 46 written responses.
Both solvers earned 54/54. Each solution met the requirements for the
two revised Euler parts and the three replacement series parts. The
complete ledger passed all 65 current response checks. The identifiers
in the scoring template use the canonical per-part input defined by
[`part_hash`](../../../tools/apcy/bc_frq.py). A whole YAML document
contains multiple parts and additional metadata, which explains the
different raw file hashes noted by the scorer.

The five-form duplicate scan reported zero pairs, failures or waivers.
The 45 phrase candidates exclude this question. The five numeric screens
contain 36,463 directed hits. Astra examined the 1,111 involving this
question. The study screen covered 1,433 passages with 278 candidate
pairs and none involving the replacement. The eight screen outputs were
byte-identical across both the rubric and Euler changes. Retain the partial
study exposure for other questions documented below. The BC-1 plan hash
is `078a9bc049ba012a0e778510e228de3d51104052206d92b3b2ec7eeed5aea073`.
The [series proof](../bc-1/print-516.md) and [final print review](../bc-1/euler-print.md)
supplement the automated checks in A4 and Letter.

## Earlier attempt at #516 (historical)

The first attempt at `97d8b8022` reached `81f5369f` but retained a
[task-pattern hold](../../../audits/acceptance/recheck-me2/me2-414-terra-supplement.md). Earlier
comparisons, proof inventories and the original pilot results are preserved
in Git at `537e86a3`. The historical counts below describe #405.

Retain the frozen `maclaurin-ratio-alt-error` slot and all nine point IDs.
The three skills still fit. Sol rewrote the investigation after Luna's
draft. Part (a) asks students to repair a proposed term by integrating a
geometric expansion. Part (b) requires separate absolute and conditional
classifications after substitution, including both endpoints. Part (c)
asks for the *minimum* number of terms certified by the alternating
bound. Two terms give a bound of 1/480 and three give 1/2688, so the
strict tolerance of 1/1000 first follows with three. These decisions
replace the previous sequence of tasks. The executable checks cover
the new derivations, rubric and incorrect variants.

The form seal covers all 65 responses. Fresh independent Astra and
Opus 5.6 attempts (`9aadc94e1`) took 354 and 215 seconds respectively.
Each matched all 42 keys. [Terra scored](../bc-1/scoring-516.md) the
written returns independently (`ed6205618`) and awarded 54/54 to each.
Opus computed some later numerical parts alongside earlier ones and
submitted six responses from figure descriptions while viewing the
renders. The figures agreed. Per-part timing therefore has limited
precision. These are model timings and give no human pacing estimate.
The fresh ledger, package and both paper formats supersede the pilot
evidence. Page totals and render check counts stayed unchanged.

The new duplicate scan has zero reported pairs, failures or waivers.
The [overlap recheck](comparison/series-terra.md) assesses the 46
phrase candidates, 36,567 numeric hits and unchanged study comparisons.
The BC question and study sources at the observed checkout matched
`97d8b8022`. The remaining A24 cue supplies part of the integration
pattern. The factorial coefficient cannot answer the geometric problem.
Keep the partial BC-5 and Unit 10 exposure recorded below when interpreting
practice results. The other four forms retain their original solve records.

For the five additional comparison findings in #414, retain the questions.
BC-1 FRQ B01 uses its own piecewise graph and four-part reasoning.
BC-1 MCQ B05 tests planar distance through a separate choice problem.
BC-1 FRQ B02(b) uses standard tangent-line terminology and BC-1 MCQ A06
introduces tabular values in ordinary mathematical language. In each case
the particular data and required reasoning distinguish the exercise.
BC-5 FRQ B04 uses a second integration, with new powers and denominators,
and a separate justification. Related series skills alone do not supply
its solution. Independent comparison of the rebuilt candidate remains
a distinct acceptance step.

## What the inventory covers

Each row below links to the per-answer ledger. Each form has 42 multiple-choice
questions, six written questions and 54 individually scored criteria.
Calculator columns count answer records, including individual written parts.

| Form | Written parts | Ledger rows | Off | Neutral | Active | A4 pages | Letter pages |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [BC-1](../bc-1/checks.yaml) | 23 | 65 | 44 | 4 | 17 | 73 | 76 |
| [BC-2](../bc-2/checks.yaml) | 22 | 64 | 43 | 8 | 13 | 72 | 72 |
| [BC-3](../bc-3/checks.yaml) | 22 | 64 | 43 | 5 | 16 | 68 | 70 |
| [BC-4](../bc-4/checks.yaml) | 22 | 64 | 44 | 4 | 16 | 68 | 73 |
| [BC-5](../bc-5/checks.yaml) | 23 | 65 | 44 | 6 | 15 | 69 | 70 |
| [Study](../../../study-bc/README.md) | | | | | | 76 | 79 |
| Total | 112 | 322 | 218 | 27 | 77 | 426 | 440 |

[The manifest generator](../../../tests/bc_bank_manifest.py) validates the
frozen blueprints, item contracts and complete ledgers against current content.
It creates a deterministic JSON index outside the checkout. Look up each of
the 240 IDs under `forms[].items`. Follow the module, number and response format
to the frozen slot, and use the part suffix for written skills, calculator
requirements, strands, response types and point IDs. Each of the 322 canonical
digests joins to a ledger row with machine checks, screening, solver results
and any adjudication. Raw file digests cover the entire question, including
shared material. The blueprint and ledger digests and compiled plan hash
identify the corresponding versions. The 270 rubric points remain attached
to the written questions and their worked keys.

The [strand map](../../../tests/bc_bank_study.py) uses direct frozen tags.
All 74 strands have tagged exam work, a guide section, practice and a separate
answer path. It also links the unit references and the ten calculator labs.
The proofs include the study plan and checklist. The internal manifest includes
answer locations and belongs outside student packages.

## Exam comparisons

The [first screen](comparison/sol-collisions.md) and
[second opinion](comparison/terra-collisions.md) record the disagreements,
prior involvement and examples that prompted changes. Those comparisons used
keys. They do not contribute independent student attempts. The five-form
rerun at `b7d7064b` found zero pairs at or above the 0.50 reporting floor,
zero failures and zero waivers. Both screens returned 51 same-form phrase candidates.
Two left the set (BC-5 A26 to A09 and B07) and two entered it (BC-3
FRQ B04(c) to A26 and BC-5 A10 to B07). The additions match summation
notation and the numbers 1 and 2 respectively. The short numeric
fragments, indices and common explanatory phrases
do not identify a correct choice in context. The continuity cue below required
a separate reading of the math.

The number screen returned 36,481 directed hits in 103,362 possible ordered
pairs, down from 36,673. Adding the forms in order gives 1,891, 4,539, 7,287,
9,457 and 13,307 hits. A shared decimal, small integer or unit alone carries
little information. The decisions below distinguish a supplied result from a
standard procedure a student has to apply to fresh inputs. This was a targeted
mathematical review, with automated enumeration of the pairs.

- **BC-5 continuity and limits.** A09 now uses value 7 at −3, leaving B01(a)
  to determine its join from the branches. A05 keeps the logarithmic family
  and changes the argument to a quadratic. A03 can still be rescaled to give
  the auxiliary limit. That value cannot decide the condition on the derivative
  of the denominator in a punctured neighborhood. All four choices already
  identify the form. Keep the revised pair.
- **Series and endpoints.** BC-3 B04 now uses coefficients with factor
  `2n+1`. Both endpoints fail the term test. Part (c) uses an interior
  point and requires an exact sum of 2, resolving the repeated endpoint
  argument in the previous parts (b) and (c). The rubric accepts any valid
  convergence proof, including a direct ratio test. BC-1 A18 and BC-4 B04
  still share the harmonic and alternating harmonic tests after normalization.
  Keep them. One asks students to select a transformed interval, the other
  requires deriving the logarithm series and justifying the interval.
  BC-2 A22 asks for the radius alone.
- **Related expansions.** A previous solution of BC-1 B04(a) can supply
  the arctangent expansion for BC-5 B04(a) after scaling. We retain this
  partial overlap. Students still have to integrate the series again, change
  both powers and denominators and justify the result. BC-5 MCQ B01 now uses
  the composed exponential. Its quadratic integrates to 1.431884 on
  [0, 0.82], giving 1.432. Each distractor is recomputed independently.
- **Bounds and improper integrals.** BC-5 A23 now specifies the bound
  `M = 1` at distance 3/4. The prescribed estimate is 27/2048, also
  recorded exactly as 0.01318359375. A supplied bound need not be attained.
  BC-2 B04(b) and BC-4 B04(c) retain the common factor 1/384. Students
  must use different derivative bounds, deriving one of them. BC-3 B03(c)
  now requires a comparison or substitution for a finite endpoint. Its
  integral is twice the natural logarithm of 2. This removes the direct
  specialization of the power integral on BC-4. The existing c2 comparison
  rule also covers a justified continuity argument after substitution.
  With the one-sided setup for c1, substituting `u = √x` gives `2/(2+u)`,
  continuous through zero and bounded above by 1 on [0, 2]. This proves
  finiteness for c2 without numerical evaluation. Explicitly concluding
  convergence from that argument earns c3.
- **Tables and rates.** All three tables have unequal interval widths.
  BC-1 B02 uses widths 4, 2, 3 and contributions 62, 24, 25.5 L. The
  111.5 L result differs from the equal-width distractor of 108 L.
  BC-3 B01(c) uses widths 3, 4, 3 and contributions 24, 34, 27 L.
  Average widths happen to reproduce 85 L, so the required contributions
  and units matter. BC-5 B07 uses widths 1, 2, 3 with signed net rates.
  Contributions of 1, 1, 6 L add to an initial 20 L for a final 28 L.
  Three equal widths give the checked 27 L alternative. Retain all three
  for internal practice. The averaging method transfers, but each table
  requires its own calculations and only BC-5 requires combining signed
  flows with an initial amount. BC-5 B11 and A01(a) share a number as
  an output and a time input. Their accumulation
  tasks differ. The shared 9–12–15 geometry in BC-1 A23 and BC-3 B02(a)
  also supplies no unknown rate. The ladder result −1.5 is a given cable
  rate on a different triangle. The two-constraint calculation remains.
- **Signs and motion.** Retain BC-1 A05 and B01(b), which have opposite
  sign changes on different graphs, and BC-3 A01 and B08, which start with
  velocity and position respectively. For BC-3 question 35, Astra again
  suggested specifying local extrema in D. The sign changes justify both
  local claims directly. On the displayed interval the plotted integrand
  is `x² − 1`. Its accumulation has values −2/3, 2/3, −2/3, 2/3 at
  −2, −1, 1, 2 respectively, so the same extrema are also absolute, tied
  with the endpoints. No claim beyond the displayed interval is needed.
  F001 stays withdrawn.

## Study comparisons

[Terra's first audit](comparison/terra-study.md) and Sol's successive
[example](comparison/sol-study-final.md), [bank](comparison/sol-study-recheck.md)
and [worksheet](comparison/sol-study-resolution.md) checks cover the
replacements and contrary findings. The [screen](../../../tests/bc_bank_screen.py)
compared 322 answers against 1,433 passages in 43 study files. The final
278 candidates comprise 266 numerical, eight prose and four expression
matches. Repeated basic values, standard terminology and general formulas
remain. Reading the actual solution paths exposed transfers the text screen
missed, particularly under changes of scale or coordinates.

Revisions addressed the Unit 3 coefficient check, Unit 6 integrals,
Unit 8 arc length, Unit 9 parametric and polar tasks and selected Unit 10
series. The new Unit 10 guide develops coefficients
from a rational function and tests a factorial series away from and at
its center. Unit 9 practice now uses an astroid and changes the polar ratio.
The [spiral review](comparison/sol-study-spiral.md) identified a replacement
that still supplied both derivatives for BC-4 B10. The [final recheck](comparison/sol-study-cycloid.md)
confirms that the cycloid instead has speed twice the sine of the half-angle
and length 4 on the stated interval. The last five screen differences were
line references.

Some Unit 10 examples still supply creditable intermediate work. The
[arctangent series](../../../study-bc/guides/unit-10.md#L171) gives BC-5
FRQ B04(a)'s a1 criterion directly. Students must still integrate it and
justify the new series. Recognizing the scaling to `arctan(3x)/3` lets
a student recover the corrected term for BC-1 B04(a). The student
must still explain the integration and use the initial condition. The cosine example gives
the quadratic used in BC-4 B11, leaving the graph selection. Reflecting
the logarithmic series and changing its sign gives the BC-4 B04
coefficients. The worked key uses repeated differentiation. Students
must justify the coefficients, give a valid radius argument and identify
the endpoints before applying the guide's harmonic tests. The convergence proof for
`n/3^n` supplies one component of BC-3 B04(c), leaving the exact sum.
We accept these canonical examples for internal study and practice.
Scores after study can reflect exposure to those particular results.

## Review and retest history

The original [BC-3](../bc-3/revision.md) and [BC-5](../bc-5/revision.md)
reports apply at the baseline. Relative links in those reports resolve to
the latest files on the current branch. Use `git show 740f86ab:<path>` to
read a pre-comparison ledger or return. During that comparison, no item changed on
BC-1, BC-2 or BC-4. The later BC-1 changes are recorded above. BC-3 E003–E004 and BC-5 E003–E006 retain their original event
records and inventory digests at `740f86ab`. Their approvals carry over
only for unchanged answers. The [replacement map](replacements.yaml)
lists each new event's scope and the affected baseline hashes. Substitute
these into the current inventory to reproduce the original inventory.
The event digest uses SHA-256 of the sorted YAML mapping of IDs to hashes,
for the whole baseline on earlier events and only the approved current
IDs on each new event. The manifest verifies the original event lists,
each replacement digest and the single current PASS section for each
covered ID. It also pins the complete text of each cited draft report.
The earlier hash in a row's adjudication can refer to a later intermediate
version. Earlier versions and intermediate digests remain in Git.

- BC-3 has five changed part hashes. E005, E006 and E007 link Terra's
  [series](../bc-3/editorial/terra-bank3-credit.md),
  [endpoint integral](../bc-3/editorial/terra-bank3-root.md) and
  [derivative example](../bc-3/editorial/terra-bank3-derivative.md) reviews.
  E005 covers B04(c), E006 covers B03(c) and B04(b), and E007 covers
  B04(a). Together these cover A001 through A004. E008 links
  [Astra's A005 review](../bc-3/editorial/astra-bank3-displacement.md).
  At `6ff2bb28` Terra's A01(b) result of 1.832 m earned b1 alone.
  The displayed products actually give 64/3 − 19.4992 = 3439/1875,
  or 1.834 m. The revised solution shows this arithmetic and the rule for
  partial credit. Luna and Sol had authored material on the part. Terra's
  dissent is recorded on the prior digest. A fresh Astra session reviewed
  the replacement without reassessing its own previous scoring.
- BC-5 has five changed MCQs. E007 and E008 link Sol's
  [five-item review](../bc-5/editorial/sol-bank5-final.md) and the
  [final prescribed-bound check](../bc-5/editorial/sol-bank5-bound.md).
  E007 covers A05, A09, B01 and B07. E008 covers A23. The prior A05 ruling remains visible
  at the baseline. For unchanged written work the coauthorship exclusions
  and E005/E006 rulings still apply. The Terra omission of the right-hand
  limit in B01(a) at `702ec21d` cost a2 even with a correct final answer.
  This remains recorded in F018 alongside the earlier F008 observation.

Separate student sessions used the student projections only. After both
returns were sealed, separate scorers cross-marked the other line's written
responses. Each pair below lists Astra first and Terra second. All 42 MCQs
agreed in every return. A dash marks a superseded version with no point
scoring before the next revision. No scores are carried to a replacement.

| Form | Seal commit | Seconds | Score commit | Written points out of 54 | Imported ledger |
| --- | --- | ---: | --- | ---: | --- |
| BC-3 | `880573f3` | 660 / 284 | `9ca4aa6b` | 54 / 54 | `50e91a33` |
| BC-3 | `6c1e7055` | 315 / 299 | — | — | — |
| BC-3 | `bdea9875` | 307 / 302 | — | — | — |
| BC-3 | `88bbc980` | 292 / 309 | — | — | — |
| BC-3 | `08a3d0a0` | 331 / 285 | `6f7860d8` | 54 / 53 | `6ff2bb28` |
| **BC-3** | [`9287c9b1`](../bc-3/seals.yaml) | 335 / 320 | `513bddd0` | 54 / 54 | `3dc88d68` |
| BC-5 | `aa1ba57a` | 344 / 334 | — | — | — |
| BC-5 | `daa14f4f` | 345 / 382 | `885065df` | 54 / 53 | `702ec21d` |
| **BC-5** | [`1a6980cc`](../bc-5/seals.yaml) | 330 / 304 | `cc4db0c4` | 54 / 54 | `61a57653` |

Both final returns agree on every answer on each form. Reimport reproduced
each complete ledger byte for byte. Earlier deductions stand. In the first
BC-3 bank sitting Astra spent 355 seconds on A02(b), above its 270-second
plan and below 1.5 times that plan. The BC-5 ledger retains the older
320- and 335-second outliers. Model times cannot establish human pacing.
The model lines share a provider. Earlier keyed work by other sessions of
the same lines limits independence. Session separation and student-only
access are procedural attestations.

## Calculator and page proof

The offline calculator inventory and precision suite passed 82 tests.
Four Chromium file runs replayed 78 operations for BC-2 through BC-5.
The changed active calculation is BC-5 B01. Its two evaluations agree
at the specified precision. The arithmetic clarification on BC-3 A01(b)
keeps the same input and readout. BC-1 was retested in full for #516.
The bank contains 77 active answers, which can each require several
operations. No external calculator service was used.

[The proof inventory](bank.sha256) covers 70 generated source files,
90 compiled files and 270 print files, including 234 PDFs. The 12
render reports record 1,995 successful checks across 866 pages.
A4 and Letter checks include student and review separation, font and
layout checks, page records and study links.

The original BC-1 content inventory and BC-2 through BC-5 per-form
proofs were checked against their archived builds. Rebuilding the baseline
with the current compiler brings the earlier forms to the same feedback
format. BC-1 gains the written examples in the key. The longer decimal
prefix in the calculator-section feedback on BC-1 through BC-3 follows
`d132afbe`. This changes the key, compiled wrappers, review pages and
related plan and page metadata. It does not change those student questions.
The current bank also includes the deliberate BC-3 and BC-5 revisions above.

The [forms 1–3](comparison/luna-bank123-print.md),
[form 5](comparison/luna-bank5-print.md), [study](comparison/luna-study-print.md)
and [last six pages](comparison/luna-print-delta.md) reports record the
visual samples. They cover 74 distinct page positions, including the
66 pages whose text changed from the baseline rebuild and eight earlier
feedback pages. The final six included four rechecks after edits.
The reported missing choice labels on BC-5 Letter MCQ A booklet page 8
are withdrawn. Inspection of the rendered page and the PDF's extracted
layout shows A 1/6144, B 27/10240, C 9/2048 and D 27/2048 for question
23. No physical printer was tested.

## Reproduce from the repository root

Use the repository's offline Python and PDF environments. Keep the output
outside the checkout. The first command also rebuilds and verifies the
source and compiled files in temporary storage. The last command verifies
the actual print files as well. The inventory is identified by
[the JSON digest](manifest.sha256) and [the screen digests](comparison/screen.sha256).

```bash
set -euo pipefail
repo=$PWD
proof=$repo/reviews/calculus-bc/batch
out=$(mktemp -d)
export PYTHONPATH=tools:tests
uv run --offline python tests/bc_bank_manifest.py > "$out/bank.json"
(cd "$out" && sha256sum -c "$proof/manifest.sha256")
mkdir "$out/screen"
uv run --offline apcy dupes items/calculus-bc --out-dir "$out/screen"
uv run --offline python tests/bc_bank_screen.py > "$out/screen/cross.tsv"
for n in {1..5}; do
  form=bc-$n
  uv run --offline python tests/bc_number_screen.py "$form" > "$out/screen/$n.tsv"
  uv run --offline apcy blueprint bc items plan "$form" -o "$out/$form/src"
  uv run --offline apcy compile-plan "$out/$form/src" -o "$out/$form/compiled"
done
(cd "$out/screen" && sha256sum -c "$proof/comparison/screen.sha256")
for size in a4 letter; do
  for form in bc-{1..5}; do
    args=("$out/$form/src" -o "$out/$form/pdf-$size" --paper "$size")
    uv run --offline apcy render "${args[@]}"
    uv run --offline apcy render "${args[@]}" --check
  done
  args=(-o "$out/bc-study/pdf-$size" --paper "$size")
  uv run --offline apcy study-bc render "${args[@]}"
  uv run --offline apcy study-bc render "${args[@]}" --check
done
(cd "$out" && sha256sum --quiet -c "$proof/bank.sha256")
uv run --offline python tests/bc_bank_manifest.py --artifacts "$out" --check "$out/bank.json"
```

## Calculator worksheet print proof renewed (2026-12-28)

Commit `ee94c7dab` changed how the calculator is used in the BC study worksheets. The A4 and Letter proofs and source digests were renewed only for the changed sheets; no question or key changed. The refreshed render checks pass with zero failures.
