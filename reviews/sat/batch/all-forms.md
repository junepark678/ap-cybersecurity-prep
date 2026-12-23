# Five-form SAT content and proof review

The [manifest](manifest.json) fixes the candidate for #384, #390, #396, #402 and #408. Its SHA-256 is `f9fc4c3e31850b3bd5a00bc0a4f817bcce7894659deb2ff0dfd8280e23e8824b`. It indexes the original item sources, provenance, slots, blueprint hashes, review evidence and compiled plans. The [study map](study-map.md) connects each route to the study materials without exposing answers. The [pilot record](../sat-1/pilot.md) retains SAT-1's original review protocol.

## Decisions on this version

[Astra](decision-astra.md) approved the four form rounds and the bank. [Sol](decision-sol.md) accepted all four forms, checked the 47 current Opus decisions and conditioned bank acceptance on the reciprocal screen review and the full test result. The reviewed index is the tree of commit `3ccf15b5`. The only later changes in this submission are the decision reports and this summary. The detector and round 34 both count 735 × 734 / 2 = 269,745 pairs. This corrects the transcribed total that both reviewers flagged.

[Claude Opus 5.6](screen-review.md) independently accepted the Sol decisions at the screen digest below. Its review relies on the [earlier bank review](current-screen-opus.md), [round 32 review](final8-screen-opus.md) and [round 33 findings](screen33-opus.md) for unchanged records. Reviewers verified the coverage of all matches and sampled some earlier explanations. They did not reread every earlier reason. One wording correction applies to sat-d-28958. In SAT-3 upper Math Q02, 6 occurs only in the substitution step. In SAT-5 lower Math Q16, 6 is the sum of the magnitudes. The outcome stands. The signed ledger remains at the reviewed digest.

The repository gates and Ruff passed. All 222 Python test files were exercised in groups across the implementation and assembly runs, with 9,291 passes and 54 skips. The skips require generated PDF proofs, a desktop cache or an applicable asset type. The final Math checker passed all 18 cases after the delivery and absolute value edits. The integrated app and distribution decisions are outside this bank review.

## What a student sees

Each form has three Reading and Writing modules of 27 questions and three Math modules of 22. Counting each module once gives 405 Reading and Writing questions and 330 Math questions in 30 modules. Students take the two opening modules and one alternative in each section. The four paths per form give 20 sittings of 98 questions each, with 54 Reading and Writing and 44 Math. Each module has two unscored pretests. The eight pretests per sitting leave 90 scored questions. Each path budgets two 32-minute and two 35-minute modules, or 134 minutes before breaks.

The first route letter selects lower or upper Reading and Writing, and the second selects lower or upper Math. All paths present 15 craft and structure, 11 expression of ideas, 14 information and ideas and 14 conventions questions. The Math counts are 15 algebra, 15 advanced math, 7 geometry and trigonometry and 7 problem-solving and data analysis. The slot tables identify every pretest and show the routes that include each question. The frozen blueprint determines the domain and response format. Review bands are observations and do not change those slots.

| Form | Slots and routes | Timed returns | Demand | Editorial events | Findings fixed | Timed revisions |
|---|---|---|---|---:|---:|---:|
| [2](../sat-2/drafts.yaml) | [Slots](../sat-2/slots.md) | [Results](../sat-2/blind-results.md) | [Panel](../sat-2/pilot.md) | 689 | 431 | 15 |
| [3](../sat-3/drafts.yaml) | [Slots](../sat-3/slots.md) | [Results](../sat-3/blind-results.md) | [Panel](../sat-3/pilot.md) | 623 | 375 | 8 |
| [4](../sat-4/drafts.yaml) | [Slots](../sat-4/slots.md) | [Results](../sat-4/blind-results.md) | [Panel](../sat-4/pilot.md) | 551 | 337 | 18 |
| [5](../sat-5/drafts.yaml) | [Slots](../sat-5/slots.md) | [Results](../sat-5/blind-results.md) | [Panel](../sat-5/pilot.md) | 611 | 377 | 13 |

## How the keys and explanations were checked

GPT-6 Luna drafted the new items. The coordinating agent also edited wording, choices, calculations and metadata during revision. The latest item-level editorial reviews are from GPT-6.2 Sol (560) and earlier Claude Sonnet 5.6 sessions (28). The editorial folders retain student-first answers, decisions after seeing the key, peer comparisons and revision histories. An editorial first pass contributes zero timed solves. The checkers in `tests/sat_form_checks.py` and the form-specific Math files derive answers from the inputs, check distractor arithmetic and record methods. Of the 264 new Math questions, 64 accept student-produced responses. Numeric credit lists apply only to these. Equivalent numeric input is tested separately from the list of forms stored in the ledger.

GPT-6.3 Astra and GPT-6.1 Terra each answered the 24 new modules independently in student-only sessions. These are two distinct non-author OpenAI model lines. The 1,176 current responses agree with the keys. The pilot has 294 responses under its original protocol. The assembler verifies the source, packet and answer digests of both current returns before using them. Each form's `checks.yaml` records the slower observation per question and links to the detailed table. Historical returns never substitute for a changed module.

Sol adjudicated the timed findings. The revision links preserve superseded item hashes and original dissent. Terra disagreed on the [balcony](../sat-2/editorial/timed2-balcony.md) and Astra on the earlier SAT-5 photography question. Both were revised and retested. On SAT-5 upper Math Q15, [the proposed alternative](../sat-5/editorial/timed5-product-dissent.md) failed both equations. The key stayed 7, the second solution became a separate substitution proof and the checker now derives the coordinate difference. Both new returns agreed.

The blind results record five content flags and one timing note. Sol retained [SAT-3 opening Reading Q05 and lower Reading Q11](../sat-3/editorial/timed3-opening-units.md), [SAT-3 upper Reading Q15](../sat-3/editorial/timed3-comma.md) and [SAT-3 opening Math Q08](../sat-3/editorial/timed3-open-again.md). Both solvers chose the introductory comma. The reviewer considered the suggested omission and kept the clearer boundary. Sol also retained [SAT-5 lower Math Q01](../sat-5/editorial/timed5-minimum.md). The description conveys the labelled point, leaving the reader to identify its output coordinate. The SAT-5 upper Reading Q12 time includes chart setup. The curve label drew a legibility comment. Both marked points remained clear. The opening Reading examples in SAT-3 were later [narrowed to their role in the claim](../sat-3/editorial/timed3-examples-film.md).

The initial aggregate check declined approval of the earlier candidate. It identified missing independent methods, an entry key check, inconsistent credit lists and a frame across a digit in SAT-4. The updated checkers verify both solution paths where required, accept only the appropriate response forms and exercise changed keys. The corrected graph and the other moved labels were rendered and checked again. Changed student pages received new reviews, panel votes and full module sittings.

The next aggregate review found mismatches between the tested skill and the assigned slot. Revisions separate punctuation boundaries from usage, distinguish transitions from evidence completions, and ask for main ideas where assigned. The scenario registry now covers names in the new forms. The conflicting roles for Mara Venn and the repeated canal name were removed. The SAT-5 upper geometry question now asks for a missing triangle base in place of the repeated rectangle area task.

A later review found two name collisions with the earlier program. Ivara and Nerin replace those names. SAT-3 upper Reading Q10 and SAT-4 lower Reading Q10 now ask for evidence that tests a prediction. SAT-5 lower Math Q11 now requires reasoning about both variables in a delivery order. The [review of Q11 and Q16](../sat-5/editorial/timed5-courier.md) also found a repeated root search. Q16 now requires both branches of an absolute value equation. The revised modules were solved again in full.

## Demand and measurement limits

For forms 2–5, Astra, Terra and Sol rated shuffled student pages independently. Each entry of `panel.json` gives votes in that order, with reasons. The median vote is 1, 2 or 3 for easy, medium or hard. The table gives the difference between the upper and lower means, first for all presented questions and then for scored questions. In each case the opening mean lies strictly between them. The minimum required separation is 0.5. These are ordinal estimates. The pilot's [observations](../sat-1/pilot.md) use its own rating process.

| Form | Reading and Writing gap | Math gap | Lower / upper Reading stimulus characters |
|---|---:|---:|---:|
| 1 | See pilot | See pilot | 10,426 / 11,344 |
| 2 | 0.519 / 0.520 | 0.636 / 0.750 | 10,594 / 11,235 |
| 3 | 0.556 / 0.560 | 0.545 / 0.550 | 10,176 / 10,995 |
| 4 | 0.519 / 0.600 | 0.591 / 0.650 | 10,846 / 11,782 |
| 5 | 0.630 / 0.640 | 0.545 / 0.550 | 11,919 / 12,501 |

Normalized stimulus lengths use `sat_items.passage_length`. Each pair is within 10% of the shorter total. SAT-4 initially exceeded that limit, then a shorter version fell below the rating gap. The final attribution and soil-trial questions require weighing separate pieces of evidence. The slot tables also provide word counts, using their own stated counting rule. On SAT-5, the first revised reading pair fell short of the 0.50 minimum. Changes to the lower boundary and market items and the upper map, press and occupation items restored separation. A second Sol panel was requested when the original files were saved outside the expected subfolder. Only the first set was used.

Times measure model responses including tool setup, rendering and inference. They cannot establish human completion times or score calibration. No current observation crossed the 150% item review threshold. Timers slowed during a temporary storage shortage on SAT-4 lower Math. The actual totals of 300 and 272 seconds are retained. One SAT-2 opening Math solver inspected the first SVG as source, and an upper Reading solver briefly opened an unrelated temporary image after a failed conversion before viewing the right graph. Neither saw a key through these events. Separate visual checks cover the figures. A prior reviewer set read-only permissions on 266 other first-pass files without changing contents. An interrupted session with unusable output and a separate unsealed first pass during the storage failure received no credit. Fresh sessions supplied the required records. The final SAT-4 opening Reading timers include a reported command delay between Q16 and Q17. The elapsed measurements stand.

## Similarity and clues

The [screen](screen.yaml) covers all 269,745 unordered pairs, including alternatives that cannot occur together. Its SHA-256 is `412da83e49089d0e61c9a4a754631635f29cb77c3751aaa15e96d9ac066ec2f3`. Each current detector match has one terminal decision for the rule, IDs and item hashes. Multiple rules can flag the same pair. There are 6,938 identical stems, 2,161 answer phrases, 741 possible key leaks, 283 option multisets, 46 stimulus similarities, six Math templates, five fingerprint matches and two prompt similarities. Of the 10,182 dispositions, Sol recorded 10,135 and Opus 5.6 recorded 47. Manual concerns are additional. This is exhaustive machine coverage with human-readable reasons for the hits. It cannot rule out every semantic parallel.

Reviewers checked whether one question, answer or explanation provides a solution or rules out a specific alternative in another. Shared directions, general rules and common skills alone do not establish transfer. Early adjudication retained 50 of 61 contested matches and required changes for 11. The renewed review removed a remaining transition clue, then replaced a repeated punctuation pattern with an interrupted quotation. The other quotation tests direct address. Experimental-design comparisons share the random-assignment principle but require different evidence.

The first independent Opus screen review at digest `40d73fdd…` withheld acceptance. Four reasons cited a retired margin. Sol supplied specific replacements for sat-d-7218, 7220, 7226 and 7228. A missing delimiter also hid a near-identical expansion. The detector now recognizes that expression with or without delimiters. The old pair then scored 1,000,000 parts per million. SAT-4 lower Math Q01 now tests factoring and the prompt score fell to 105,263. Q13 now asks for a quotient and remainder. Manual review also identified a bean trial that modeled a paired punctuation choice. SAT-3 upper Reading Q01 now describes a coating trial, which required a new check of 47 vocabulary matches. Rounds 26 and 27 record the seven manual comparisons and the additional detector findings and resolutions.

Rounds 28–32 reopen the two affected manual comparisons, document subsequent challenges and reconcile the current records. Opus adjudicated 18 challenges across the new screenings. Ten required revisions. Sol checked those ten again at their new hashes. Both the name and the rectangle comparison have a separate resolution at the updated hashes. The three flags on the same neighboring colon questions represent both clue directions and the shared directions for the task.

Round 33 records new comparisons for the two renamed items. The independent review identified three reasons describing the wrong peer. The corrected reasons for sat-d-28716, sat-d-28722 and sat-d-28726 refer to the ice film, stage pieces and station clock respectively. Two earlier directional reasons for sat-d-23040 and sat-d-23042 were transposed back to match their sources. Round 34 checks the evidence and equation changes. The historical finding behind sat-d-3483 retains its original evidence wording. The live trigger includes the phrase “right angle” in a solution and a figure description.

## Proofs and reproduction

The five proof inventories contain 528 stable files. Each form includes source and package data plus 22 PDFs per paper size, covering both paths through each section and their answer materials. The [forms 2 and 3 inspection](paper-2-3.md) and [forms 4 and 5 inspection](paper-4-5.md) record the earlier samples. The [name changes](paper-names.md) and [final evidence and algebra edits](paper-evidence.md) were inspected again on newly rendered pages. The most recent report for each form gives its current full artifact manifest hash, which includes build logs. The plan and print checks use both A4 and Letter. Offline PDF image `eedff7d4ff3fdb9eea08d5e34d59a93c901f8b19a83e25f64a904711552b53fb` supplies the pinned toolchain. Build logs vary and are omitted from stable proof hashes. Generated PDFs remain outside the repository.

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
