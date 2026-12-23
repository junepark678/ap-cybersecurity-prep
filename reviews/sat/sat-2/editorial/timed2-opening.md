# SAT-2 timed student-issue adjudication

Opening record for the three filed student issues. Reviewed offline at `681423bbd578689f8231923ca84c0dc33c6df2d2` by GPT-6.2 Sol (`gpt-sol`). GPT-6 Luna (`gpt-luna`) authored all three items. GPT-6.3 Astra (`gpt-astra`) and GPT-6.1 Terra (`gpt-terra`) submitted the sealed student returns.

| Item | Recommendation | Key | Current item digest | Original dissenting lines |
| --- | --- | --- | --- | --- |
| `sat-2-r1-q03` | Revise wording | B | `8ce65cff96702a80571c7009fa1f2cbbcba3527ed20b7249c64a5a7dd612ee79` | `[]` |
| `sat-2-r1-q21` | Revise options and rationale | A intended | `8eafac545550d3e46ba0be88eabf5a1383b9b689f6e121968c924ca6424dc688` | `[]` |
| `sat-2-m1-q01` | Retain | A (3) | `b5a28cca1eff9476c16c3eed8dd1654bf34feecd91c8fb20cd6db9f70ef9ce75` | `[]` |

## sat-2-r1-q03

Astra correctly flags an unresolved reference. The opening introduces “two playback filters” and the next sentence uses “the filter” before either one has been singled out. The pronoun “it” carries that same reference through the lower-band observation. The passage therefore attributes both reductions to one unspecified filter. Identifying the filter is unnecessary to solve the item, but the missing reference interrupts an otherwise straightforward comparison. Identify one filter as the subject of the reported measurements, or introduce a single filter being tested across the two bands.

B is uniquely supported. The reported drops of 18 and 4 units show that the filter weakened hiss in both bands, more in the upper band. Some hiss remained in each. A (“amplified”) reverses the effect, C (“redistributed”) would require evidence of a transfer between bands, and D (“concealed”) misses the measured decrease in playback hiss. The C explanation correctly leaves the final relative levels undetermined because starting levels are absent. The explanations support the existing key. Astra and Terra both chose B, in 5 and 3 measured seconds, and both rated it easy against the local medium target. Those ratings provide context for the wording review. Two model solves cannot establish calibrated difficulty.

## sat-2-r1-q21

A fits the account and correctly joins two independent clauses with a comma and “and.” Its two verbs are in the past tense, and “they” clearly refers to the marginal cues. B puts the participial phrase “preserving the text” after a semicolon. C shifts from “refine” to “preserved” across parallel actions in the same account. The C rationale should identify that internal shift precisely because the surrounding archival description itself uses present tense.

D also joins two complete past-tense clauses correctly, and “them” has a clear antecedent in “the marginal cues.” The passage attributes the marks to the director and says that the dialogue remained intact. That leaves open whether the playwright could also have revised the cues. The current D explanation relies on an unsupported narrative detail to eliminate a grammatically sound option under a conventions stem. A also repeats the passage's point about leaving the dialogue intact, so a student can favor it by matching content. Give D a clear error that tests Form, Structure, and Sense and reduce the keyed option's echo of the preceding sentences. Update the rationales to identify the relevant conventions. Both solvers selected A. Astra rated it medium in 5 measured seconds and flagged both issues. Terra rated it easy in 4 measured seconds.

## sat-2-m1-q01

The figure spec plots `y = 2x + 3` on `0 ≤ x ≤ 4` with unit ticks. The original SVG places the unmarked left endpoint at the lower-left corner of the frame, where the labeled vertical axis at `x = 0` meets the tick at `y = 3`. Its right endpoint is `(4, 11)`. The horizontal axis `y = 0` lies outside the displayed window. The alt text identifies the horizontal interval and the absence of marked points. The long description reports that the line starts at `(0, 3)` and rises to `(4, 11)`.

Astra accurately observed that the text supplies the ordered pairs and can be used without looking at the SVG. A student using that description must still recognize that the y-intercept occurs at `x = 0` and report the second coordinate. The description labels neither point as an intercept, and both of its endpoint heights are available as choices. The SVG likewise makes the point at `x = 0` visually available. Both formats preserve the same easy linear-function inference, and the coordinates provide accessible equivalent data under the blueprint's clue rule.

The unique key is A (3). Choices B (5), C (7), and D (11) are outputs at `x = 1`, `x = 2`, and `x = 4`, respectively. The rationale identifies the y-axis meeting point and confirms the slope from `(0, 3)` and `(1, 5)`, a rise of 2 over a run of 1. These checks agree with the figure, descriptions, options, and recorded structural machine pass. Both lines selected A and rated it easy. Astra took 5 measured seconds and filed the clue. Terra took 3 measured seconds.

## Evidence and disposition

The item and slot digests match the opening draft ledger and the comparison rows. The item digests were recomputed from the original item content, including the original Math SVG and its descriptions. The two supplied comparison files bind to the following sealed modules. Both seals in each comparison match the committed seals, the four answer files match their sealed SHA-256 digests, and the three cited rows match the signed returns.

| Comparison | Module source SHA-256 |
| --- | --- |
| `H3/compare.json` | `3b6d08d3f44477bbae5b6576e18822a8701969037c1a3272cc736c7f02812fe8` |
| `K8/compare.json` | `11da807eb3da21ae6eb860472e6b6e0aa9a8b06dcc76c7eeb7d5941c74361916` |

The sources at the opening commit were the three item YAML records under `items/sat/sat-2/`, the Math figure spec and SVG in its `figures/` directory, and `reviews/sat/sat-2/drafts.yaml` and its sibling `timed/` records. `docs/drafting/sat-blueprint-rules.md` supplies the clue, accessibility, and current-digest rules. `docs/drafting/review-model-lines.md` supplies the adjudication and supersession rules.

The two same-provider solver lines submitted the author key on every row. Their filed concerns are editorial evidence. For each recommended revision, use the opening item digest above as `supersedes_hash` and record `superseded_dissenting_lines` as `[]`. Obtain two eligible fresh blind solves and recheck the revised content at its new digest.
