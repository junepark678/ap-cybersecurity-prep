# SAT-5 Reading and Writing Module 1 timed adjudication

Reviewed offline by OpenAI GPT-6.2 Sol (`gpt-6.2-sol`) on 2026-12-22. Source commit `a58a6a4283ea34a827fdc5bb2c3eb7ad783bf08f`. The signed tables and seals are under `reviews/sat/sat-5/timed/r1/bb437beff0071682847dd99f87c07fc58cb85e3e8116f98ae5925959a60cad3a/`. Both tables contain all 27 rows. I checked the answer-file SHA-256, solver and packet binding against each seal. Astra's q26 is the only keyed disagreement.

| Item | Canonical item SHA-256 | Astra (`gpt-6.3-astra`) | Terra (`gpt-6.1-terra`) | Decision |
| --- | --- | --- | --- | --- |
| q26 | `48e4a5d62e9f01ad5b9cf129978311eb028ba70a177c111d17753fd61fe2c746` | C, 4 s, medium, ambiguity | B, 3 s, medium, no issue | Revise the stem and explanations. B remains the intended key for the revised wording. |
| q13 | `6f0a1f76cfee140f734491ca0663c77b04c4f3e2655bc60960d1f4c1d933fdcd` | A, 16 s, medium, no issue | A, 3 s, medium, no issue | Retain the item and figure. Verify that the full description is available in delivery. |

## q26 — revise the photography goal

Astra's signed dissent reads “B also meets the stated goal by linking closer photography to clearer images for annual comparisons. The prompt does not specify whether the practice must be documented or must address haze.” Astra chose C because repeatedly photographing the same marked buildings is an expressly documented practice and tracking changes to masonry is its stated research value. B links a plausible close-camera technique to how clearer photos help staff track changes, but the notes do not establish that the team moved closer. The broad goal allows both readings. Keep both sealed responses as evidence of ambiguity.

Use the stem “Which choice most effectively uses the notes to explain how a photographer can limit the effect of haze and why clearer photographs help preservation staff?” Keep the notes and choices. Update B's explanation to connect a shorter path through haze with clearer masonry photographs and their use in annual comparisons. Explain that C gives a monitoring practice and its purpose but omits how to limit haze. A describes the distance–haze relationship without specifying an action and its research value. D's claim about revealing every hidden defect exceeds the notes even as a possibility. Bind the wording change to a new item and module hash and get fresh blind evidence for the revised wording.

The 2026-12-22 Sol editorial pass at `bfe186a247768ca82a79dfddd3520d27f6def419` matches this item's hash. It accepted B and treated C as missing the technique. The signed dissent shows that the stem allows the separately documented annual-photography practice, which the earlier screen did not account for.

## q13 — retain the chart and its data equivalent

The spec, rendered SVG and long description agree. Read as participation and electricity-use decline, the district values are Alder 68% and 18%, Juniper 44% and 11%, and Rowan 20% and 4%. The 48- and 14-percentage-point drops are about 71% and 78% of their respective Alder values, so A is unique. The title, axis and legend use consistent units. The native 551 × 444 render has distinct grayscale fills, dark outlines and legible direct value labels. The long legend and unused space make text small in the 350-pixel render, but the labels remained distinguishable in this local inspection.

The short alt identifies the chart, axes and series. The long description supplies all six labeled values without computing either requested decrease. The standalone SVG has a title and no data-bearing description, so an alt-only or standalone delivery leaves a student without the values. The timed packet includes the long description, and the pinned versioned renderer puts it in a keyboard-focusable disclosure. Check the delivered question with the image unavailable and with keyboard and screen-reader navigation. If a delivery surface only exposes short alt, expose the existing six values as a labeled description or accessible table on that surface. Check the figure at final print and narrow-pane sizes, where a more compact legend could help if the labels become hard to read.

The matching Sol editorial pass at `bf424094e941bb7bc30d53648d747c563d5f8140` verified the graph, description, key and distractors. Earlier screens found inconsistent units and labels, including `bcd35a0892d01fe43026fe1010ed182789be2e88` and `72d834df4bb025ab88657708edbe3dd939070561`. Those mismatches are resolved in the pinned figure.

This was a keyed adjudication with **zero new blind solves**. The earlier Sol records are editorial screening. The local raster and source inspection cover the asset and authored text, and actual print, keyboard and screen-reader delivery remain unverified.
