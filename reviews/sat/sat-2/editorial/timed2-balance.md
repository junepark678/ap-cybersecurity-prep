# SAT-2 timed-return adjudication

Keyed review of five items from commit `2d4e9946dba982b928f4dc0633fb25f564f8168f`. I had earlier screening exposure. This pass contributed zero blind solves and zero new timing observations. The decisions below cover answer validity and figure access for the five named items.

## Evidence verification

The five item YAML files and their figure specs and SVGs match checkout HEAD `f816d7d4e5ec284c4d52c5fa9b6dc30c49390ee6` byte for byte. I recomputed canonical item hashes and all three module source hashes from the pinned content, including the rendered packet files. The drafts ledger carries stale hashes for several slots, including m2-lower q02 (`d77e5db991021829f24485a9d5891e6d17defa177d3e05e9ae0a8dfeacceb6cd`). For the seal check I used item hashes recomputed from source and the pinned author metadata. Each module hash reproduced the full value in both seals. The repository's return validator accepted all six pinned answer tables and verified their question coverage, solver declarations, packet hashes and exact answer-byte digests against the reconstructed seals.

| Module | Sealed source SHA-256 |
| --- | --- |
| r1 | `238bd9674c31fe758bf7ddd14f2cd7f35d80c9edc1de898b6b5dd908af9dd17d` |
| r2-lower | `62a9ba2732dda4b89db7859f86a43f198ebc6d9d223d3caeffdb92e118a132fc` |
| m2-lower | `1f4f9a64466a1cabbc16897da2a30096731ddb7ca43bd64df8d07c89c8e9ccfe` |

The evidence for each row comes from `reviews/sat/sat-2/timed/<module>/<source SHA-256>/{gpt-astra,gpt-terra}/`. Astra is gpt-6.3-astra and Terra is gpt-6.1-terra. Both signed as blind and marked each reviewed item easy. The seconds below are their recorded measured times. I rendered the four pinned SVGs at their native sizes using librsvg and checked their visible marks and labels against the figures' text descriptions. I also rendered the three proposed figure edits in memory.

## Decisions

### r1 q11 — Retain

Canonical item SHA-256 `f4c885eace41aea3415567900794736ca295009cb1c5fe4d2d42eae34abf227b`. SVG SHA-256 `ec0b5ec97fa76f8f128823c237cda3e1baf9bee49f17bb3f688cee99851fcb3e`.

Astra chose C in 16 s and flagged that the recorded time includes setting up an available offline SVG viewer after the first renderer was unavailable. Terra chose C in 3 s and reported no issue. The 16 s is a setup-inclusive observation with an unknown reading and solving component.

The rendered legend distinguishes the two series in grayscale, and all six bar values are readable. Shoreline-following takes 30, 38 and 40 minutes at Cove, Point and Inlet, compared with 42, 55 and 48 for fixed baseline. That uniquely supports C. The largest gap is 17 minutes at Point, and the three gaps are 12, 17 and 8 minutes. The long description gives the same value pairs. Keep the item and figure as published and retain Astra's timing qualification with the observation.

### r2-lower q20 — Revise option C

Canonical item SHA-256 `5a654356948cc3ff7ea7759ba590954a794b82430ac5c4c905700493fa4f22f3`.

Astra chose B in 8 s and flagged that C, “That gap having been addressed,” is a grammatically valid absolute phrase which fits the context less well because it presupposes the gap has already been filled. Terra chose B in 3 s and reported no issue.

B expresses the purpose for consulting the diaries and is the strongest completion in context. C supplies a syntactically complete Standard English construction. The passage leaves an intervening resolution possible, so rejecting C depends on an inference about the historian's chronology that the conventions stem does not settle. Replace C with “Because the gap still unresolved,” and change its rationale and distractor note to “The clause introduced by ‘because’ lacks a finite verb. ‘The gap still unresolved’ would need a verb such as ‘was.’” Use `missing-finite-verb` for C's distractor error. B stays keyed.

### m2-lower q02 — Revise the upper coordinate label

Canonical item SHA-256 `754dd3c22e8221e79e312d4eaa82ab3cb5aeeb92ba2e8cf197ee9aaa593be0c8`. SVG SHA-256 `3273ac51ec950311912afb654c7464547f763843b3a32dff6e528151d7fbd0cc`.

Astra chose C in 15 s and reported the top plot border touching the readable `(8, 21)` label. Terra chose C in 6 s and reported no issue. The native render confirms the contact. The marked points and long description support a rate of (21 − 1)/(8 − 0) = 2.5 liters per minute, so C remains valid.

In the figure spec, set the `(8, 21)` label's `dy` to `17`, keeping `dx: -48`, and regenerate the SVG. The new render places it below-left of its mark, clear of the border and plotted line. The coordinates and long description still give the same data.

### m2-lower q10 — Revise right plot clearance

Canonical item SHA-256 `59df4eef1b079d66881554694d5af1fe9826b49c513be1124c8d122db58cb6c3`. SVG SHA-256 `58fb45027c35770e20ed95ff428d16344677cb04c1562a1d0806279238e45a8b`.

Astra chose C in 6 s and reported the right border running through the interior space in `(15, 0)`. Terra chose C in 3 s and reported no issue. The native render shows the label straddling that border. The labelled roots and long description give 8 and 15. The equation factors as (x − 8)(x − 15), confirming 8 and key C.

Change the figure spec's right x-window limit from `18` to `20` and regenerate the SVG. Keep the plotted domain `[6, 17]` and the label positions relative to their points. The new render puts the entire label inside the plot border. The figure description already identifies the plotted interval and both marks correctly.

### m2-lower q14 — Revise the center-distance label

Canonical item SHA-256 `f1fe87c162e3307aebc4a0ec7054e8823b9d744e79f991f37f78dc5d2217575c`. SVG SHA-256 `0fca90285b747a63edf7f18618e9e0a9f714deaa0f25cb1c9b9822cf2a12b4f6`.

Astra answered 7 in 6 s and reported that the `10` sits above PQ and can be read as that segment's length. Astra also recorded that the stem and description clarify that it measures OQ. Terra answered 7 in 3 s and reported no issue. The rendered `10` is at the midpoint of OQ, which falls to the right of P. Visually it sits over PQ beside a similar bare `3` over OP. The written givens settle the geometry. For externally tangent circles, OQ = OP + PQ, giving 10 − 3 = 7.

Change the OQ segment label to `OQ = 10` and its binding text to `OQ = <<distance>>`. Regenerate the SVG and update the matching long-description sentence to “Segment OQ is labelled OQ = 10.” The rendered change explicitly ties the number to both centers. Keep the response key 7.

The signed returns apply to the hashes above. The proposed changes were assessed as keyed editorial and accessibility remedies.

Signed by Codex (gpt-6.2-sol), keyed review sub-agent, 2026-12-22 KST.
