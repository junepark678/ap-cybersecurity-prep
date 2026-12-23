# Five-form SAT content and proof review

The [manifest](manifest.json) for #517 has SHA-256 `4cc4e1d956cbf08cdef74f50a08e5ecd958119833e3d552c67deed9f17b26ae0`. It records the five sets of sources, review files, package identities and routes. The [study map](study-map.md) connects each route to the study materials without exposing answers.

## Scope of the revision

The [initial comparison](../../../audits/acceptance/initial-me2/me2-414-opus.md) found substantial shared wording in short functional directions. The comparison covered all 405 Reading and Writing stems and the notes introductions. A match alone cannot establish whether a writer saw a reference. We treated the directions as part of the original writing requirement. GPT-6 Luna and the coordinating GPT-6 editor revised directions, repaired competing interpretations, changed tasks that repeated a peer’s solution and corrected explanations. Provenance in each revised source distinguishes the edits from the original authorship. Relative to `537e86a3`, 288 Reading and Writing files changed. The [revision history](edits-517.md) records each editor and the affected fields. The only Math change replaced the values and worked steps in SAT-3 lower Q06 to avoid sharing an intermediate calculation with SAT-5. All keys and slot assignments are unchanged.

The earlier form approvals and full test results are preserved with the [original bank record](https://github.com/junepark678/ap-cybersecurity-prep/blob/537e86a3f0a34cf63b7951b6316930980da56437/reviews/sat/batch/all-forms.md). The integrated release and the decision on any later distribution are separate from this bank review.

## What a student sees

Each form has three Reading and Writing modules of 27 questions and three Math modules of 22. Counting each module once gives 405 Reading and Writing questions and 330 Math questions in 30 modules. Students take the two opening modules and one alternative in each section. The four paths per form give 20 sittings of 98 questions each, with 54 Reading and Writing and 44 Math. Each module has two unscored pretests. The eight pretests per sitting leave 90 scored questions. Each path budgets two 32-minute and two 35-minute modules, or 134 minutes before breaks.

The first route letter selects lower or upper Reading and Writing, and the second selects lower or upper Math. All paths present 15 craft and structure, 11 expression of ideas, 14 information and ideas and 14 conventions questions. The Math counts are 15 algebra, 15 advanced math, 7 geometry and trigonometry and 7 problem-solving and data analysis. The slot tables identify every pretest and show the routes that include each question. The frozen blueprint determines the domain and response format. Review bands are observations and do not change those slots.

| Form | Slots and routes | Timed returns | Demand | Editorial events | Findings fixed | Timed revisions |
|---|---|---|---|---:|---:|---:|
| [1](../sat-1/drafts.yaml) | [Slots](../sat-1/slots.md) | [Results](../sat-1/blind-results.md) | [Demand](../sat-1/pilot.md) | 189 | 129 | 10 |
| [2](../sat-2/drafts.yaml) | [Slots](../sat-2/slots.md) | [Results](../sat-2/blind-results.md) | [Demand](../sat-2/pilot.md) | 763 | 445 | 45 |
| [3](../sat-3/drafts.yaml) | [Slots](../sat-3/slots.md) | [Results](../sat-3/blind-results.md) | [Demand](../sat-3/pilot.md) | 687 | 383 | 34 |
| [4](../sat-4/drafts.yaml) | [Slots](../sat-4/slots.md) | [Results](../sat-4/blind-results.md) | [Demand](../sat-4/pilot.md) | 634 | 351 | 39 |
| [5](../sat-5/drafts.yaml) | [Slots](../sat-5/slots.md) | [Results](../sat-5/blind-results.md) | [Demand](../sat-5/pilot.md) | 697 | 394 | 45 |

## How the keys and explanations were checked

Astra and Terra independently took all 15 Reading and Writing modules again using separate student-only packets. Each changed module was repeated at its revised source hash. The table counts retained two-solver module versions, including superseded versions. The individual files preserve actual responses, timings, flags and seals. Both solvers also repeated SAT-3 lower Math. The other Math modules use earlier returns at unchanged hashes. The [revision decisions](adjudications-517.md) preserve dissent against earlier items and identify the signed reviews.

Sol reviewed the new wording and the affected options, support, rationales, skill assignments and same-skill peers. The pilot’s earlier editorial event covered the entire form, so the new pilot checks also cover the unchanged questions. Reviewers sealed their first answers before receiving keyed material. Editorial decisions and later adjudications carry no timed solve credit. The earlier reviews remain in each ledger. The per-form Math checkers still derive answers and distractor values from independent calculations.

See the signed reviews of [the first two revisions](timed-directions-1-2.md), [the third](timed-directions-3.md), [the fourth](timed-directions-4.md), [the sixth](timed-directions-6.md) and [the ninth and tenth](timed-directions-9-10.md). For example, two solvers selected the same competing interpretation of the baker’s hands in an earlier version. The question now contrasts the two actions the passage describes. Another review found that a proposed index might not fit. The stimulus now confirms that the index fits. The mural question now separates design attribution from identifying the painter and dating the execution. The map labels in a transition question did not establish a formal change in classification. A trial replacement compared museum counts, but the task resembled an earlier question. The final item asks how an action serves a curator’s goal. We also removed the repeated safety detail in a mural question. A [further review](timed-directions-11.md) upheld its punctuation key. The reports explain why several timing notes and earlier concerns required no content change.

## Demand and measurement limits

Panel files give votes and reasons from Astra, Terra and Sol in that order. For SAT-1, the [new panel](../sat-1/direction-panel.json) supplements the pilot ratings for the unchanged questions. Voters saw shuffled student pages without a key or assigned band. A reviewer could recognize a question from an earlier sitting. A rating is an estimate of effort, independent of other raters, with no additional solve credit. The median is 1 for easy, 2 for medium and 3 for hard. The differences below compare upper and lower means for all presented items and then for scored items only. Each opening module falls strictly between those means. Individual ratings can differ from the frozen design targets.

| Form | Reading and Writing gap | Math gap | Lower / upper Reading stimulus characters |
|---|---:|---:|---:|
| 1 | 0.778 / 0.760 | 0.727 / 0.700 | 10,404 / 11,373 |
| 2 | 0.519 / 0.520 | 0.636 / 0.750 | 10,610 / 11,600 |
| 3 | 0.556 / 0.560 | 0.545 / 0.550 | 10,158 / 10,991 |
| 4 | 0.593 / 0.600 | 0.591 / 0.650 | 10,846 / 11,677 |
| 5 | 0.630 / 0.680 | 0.545 / 0.550 | 11,812 / 12,247 |

Reading lengths use `sat_items.passage_length` in normalized code points. The difference never exceeds 10% of the shorter module. Slot table word counts use a separate measure. Timers include rendering, inference and tool delays. They measure model sessions and cannot establish human pacing or calibrated score estimates. Current items exceeding 150% of planned time include none.

## Similarity and clues

The [screen](screen.yaml) at SHA-256 `6635e572fe018fce926d3ec68dd66228284f8f9dc74454695f795114953b83e1` compares all 269,745 unordered pairs. Each of the 10,322 current detector matches has exactly one closed record at the live hashes. Counts by reviewer are 10,289 by gpt-6.2-sol, 27 by claude-opus-5-6, 6 by gpt-6.1-terra. Repeated wording in the bank’s own shared directions accounts for most matches. The reviewers distinguished common rules and format from a specific answer, inference or distractor elimination that another item could supply. Repeated closing text combines reviewer-verified solution notes with a shared explanation of the trigger. The 34 earlier rounds remain in the ledger. The [additional comparisons](screen-clarifications.md) clarify older wording. After the first bank review we replaced the duplicated past-perfect cue in the orchard item and changed the weighted total in the package problem. Both pairs have explicit rechecks. Subsequent rounds preserve the disputed questions at their original hashes and the rechecks after revision.

## Proofs and reproduction

The five proof inventories pin 528 stable files. See the [initial page inspection](paper-directions.md) and the [laboratory and mural inspection](paper-final.md), the [festival and orchard inspection](paper-recheck.md), the [mural inspection](paper-last.md) and the [final catalogue inspection](paper-catalog.md) for their visual sampling limits. Each includes the student and review PDFs for A4 and Letter and the files that bind them to the source and compiled package. The offline renderer image is `eedff7d4ff3fdb9eea08d5e34d59a93c901f8b19a83e25f64a904711552b53fb`. Generated PDFs and changing build logs remain outside the repository.

Run these checks at the repository root. The manifest command rebuilds plans and packages in temporary directories. Pass `--artifacts` with a directory containing `sat-1` through `sat-5` to check the corresponding proof files on disk.

```sh
uv run --offline python -m apcy.gates
uv run --offline pytest -q tests/sat[2-5]_*.py tests/test_sat*.py
uv run --offline python tests/sat_bank_manifest.py
uv run --offline apcy study-sat check --complete
sha256sum -c reviews/sat/study/drills/sources.sha256
```

To regenerate a form, set `form` to its ID and `out` to a fresh directory. Repeat for all five forms in the same PDF environment.

```sh
uv run --offline apcy blueprint sat items plan "$form" --complete -o "$out/source"
uv run --offline apcy compile-plan "$out/source" -o "$out/package"
uv run --offline apcy blueprint sat conform --package "$out/package"
for size in a4 letter
do
  uv run --offline apcy render "$out/source" -o "$out/pdf-$size" --paper "$size"
  uv run --offline apcy render "$out/source" -o "$out/pdf-$size" --paper "$size" --check
done
```

The study crosswalk covers 30 skills across eight guide and worksheet pairs and five drills. The later [drill inventory](../study/drills/README.md) includes the updated study sources. Both paper sizes were rendered and checked, covering 35 study PDFs per size and 76 stable print entries. The earlier study inventory remains historical. Application qualification, reference comparison and distribution decisions have separate gates.

## Independent review of the revised bank

The [first form review](directions-hold-astra.md), [screen review](directions-hold-screen-astra.md) and [second bank review](directions-hold-sol.md) withheld acceptance. The follow-up preserved seven earlier Reading decisions, linked 16 new revision decisions to their superseded hashes, and corrected provenance, subject assignments and the two identified transfers. The 65 new timed module versions include 130 signed returns. Earlier versions and their disagreements remain available.

The manifest and screen digests above identify the reviewed evidence. [Astra reviewed the forms](accepted-517-astra.md). [Sol reviewed all five forms](accepted-517-sol.md) and the 27 current Opus and six Terra detector decisions. [Astra reviewed Sol’s screen decisions](accepted-517-screen-astra.md), including 10,289 current detector matches, nine manual closures and nine fixes whose pairs no longer triggered. These keyed reviews add no independent solves. See each report for its sampling limits.

The offline bank check verified 735 items, 30 modules and 20 routes against the rendered proofs. The focused runs passed 1,957 tests in total across the SAT test files and the four screen loader regressions. The repository gates, Ruff and the clean-room guard passed. The integrated comparisons and technical decision follow separately under #413–415.
