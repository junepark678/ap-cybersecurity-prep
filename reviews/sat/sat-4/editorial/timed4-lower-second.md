# SAT 4 lower modules — second keyed adjudication

Independent editorial judgment from the pinned materials at `e4986fc33f7d8c119b0cfc28acb8cb9b81828710`. Possible prior editorial exposure. This was a keyed review with zero blind-solve credit.

## Record verification

I recomputed SHA-256 over each pinned `answers.yaml` and matched it to both `seal.json` and the comparison’s `sealed_sha256`. I also matched the sealed solver identities and the in-scope answer, reasoning, timing, band, and issue fields to the comparison rows. Both solvers selected the pinned key on all eight reviewed questions.

| Module | Source SHA-256 from comparison | Solver line | Verified answers SHA-256 |
|---|---|---|---|
| r2-lower | `8b766a1f4d7db0b5248c13e835c50ba81c88781bd2d3251d6e01605c4867adac` | gpt-astra | `38e7ac15fb089e829fbf5eca34af3bfe9c547e2220f794b323a023dbee88653f` |
| r2-lower | `8b766a1f4d7db0b5248c13e835c50ba81c88781bd2d3251d6e01605c4867adac` | gpt-terra | `1d798d9a42c1b4537b4f04f710017b2e79f618d74002b024417ecf8b87a63784` |
| m2-lower | `d3869f0e61ad28dcd20352e2015302166f15699b985936b9eb16e45204415904` | gpt-astra | `85edf2db23ab5bbffcbf5b5da3609d2df415cf913c2ddd4df4ff8835d358e8ac` |
| m2-lower | `d3869f0e61ad28dcd20352e2015302166f15699b985936b9eb16e45204415904` | gpt-terra | `278e649304330b18c063d4f33bacc25cf219160c751e1702a61fd7c81390648e` |

The source digests identify the record directories selected by `module.Sm6k/comparison.json` and `module.G8mZ/comparison.json`. The item and slot hashes below identify the versions proposed for supersession, as recorded in those comparisons. The cited issue lines are from the pinned Astra `answers.yaml` in the corresponding directory. Terra recorded no issues on the reviewed items.

## Dispositions

### r2-lower q09 — Revise (B)

B accurately reports the outcomes. It also mirrors both result clauses almost verbatim, and the final sentence already supplies their implication. With distractors that contradict the observations or generalize to crops on every night, phrase matching substantially undercuts the intended medium conclusion task. Revise the options and passage ending so students infer what the two outcomes support about heat gain and heat retention.

- Superseded item hash `6c7e15d0f1d7da3955c4261cbf858158e03de04de7e6136ef1c7bf40eb026453`, slot hash `b69e48192883d31bd76e4e3e81b1a11ddf182942720f75b7ef85e9b83f86b8f9`.
- gpt-astra line 69 (clue) — “Choice B repeats both reported results almost word for word, so the conclusion can be selected by matching phrases.”

### r2-lower q15 — Retain (A)

The singular head noun “lump” requires “is” in this present-tense statement. The first two sentences establish the pottery context and the tested sentence arrives early. The trailing studio details are dispensable, but the local cue remains clear and the modest burden does not warrant superseding this easy item on its own.

- gpt-astra line 111 (other) — “The final sentences about the firing log, spills, and storage add unrelated reading to an agreement question.”

### r2-lower q17 — Revise (A)

The east-to-west inspection establishes multiple possessors, so A is the strongest existing choice. A row can refer indirectly to the plants it contains, but “the rows’ leaves” makes the keyed completion depend on that indirect reading in a task meant to isolate apostrophe placement. Use a natural plural possessor such as the bean plants, keep the cross-row context that establishes plurality, and cut the later garden routines.

- Superseded item hash `d6599187e0663fc3e03d40be53b371ff65d86e2d993ea3c7b739b30d0f8b9b31`, slot hash `6be6e2b0ddaf63409749dd936cac4392b5f5a7644dca0ef8ff7f1f02d03ff090`.
- gpt-astra line 125 (other) — “The rows’ leaves” is awkward because the plants have leaves. The extended account of garden routines distracts from the sentence.

### r2-lower q18 — Revise (C)

The opening establishes the images and C supplies the only agreeing subject and verb. Six of eight sentences follow the tested clause and supply unrelated treatment and recordkeeping details. That proportion adds substantial reading unrelated to the single local choice in a 35-second easy slot. Keep the sentence introducing the photographs and the tested clause.

- Superseded item hash `78b5ad64fcfa6cd35eb97fc2dfe93e8b92882b7ecb30acbc6bd8573026e52605`, slot hash `8cb0f5af49f8d2e227fe4ef7ae06b61eca750f23727df81aeab59e7cce4baa1b`.
- gpt-astra line 132 (other) — “Most of the paragraph follows the tested sentence and has no bearing on the choice of verb.”

### r2-lower q20 — Revise (C)

“Two student researchers” takes “inspect,” which also parallels “compare.” The explicit plural subject and adjacent parallel verb make this another direct agreement check in a medium slot. Q15 and Q18 already test direct agreement, while q16 adds pronoun agreement, q17 adds possessive marking, and q19 adds a mandative construction. The later map commentary increases reading without introducing a grammatical decision. Revise q20 to test a distinct construction appropriate to the slot and use only the context it needs.

- Superseded item hash `ac6e026d6e3bbda9b90614e78c281be7832c727d6259f17d5292c21e854d236a`, slot hash `712ea670fe23a39322704e6dd8393ffb3a3173f0d91a3885084b43227cd44375`.
- gpt-astra line 146 (other) — “This is the third straightforward subject-verb agreement item in questions 15 through 20, all with lengthy passages.”

Context items q16 and q19 were unflagged. Q16 keys B (“it,” the object pronoun for a single reading) and q19 keys B (“submit,” the base form in the recommendation clause). Astra rated q19 medium and Terra easy.

### m2-lower q05 — Revise (C)

The SVG and figure spec plot the curve from −5 to −1 with vertex (−3.5, 10), so the visible curve rises before it falls. The marked point (−2.5, 9) lies on the decreasing side and gives C, but describing the entire displayed curve as “the decreasing branch” misstates the stimulus in a graph-reading task. Change the stem and its parameterized binding to describe a portion of a downward-opening parabola.

- Superseded item hash `a71c599c7ab2106c422e99a164ae170dc02f20bd5d94f7b4695d61438067f8ae`, slot hash `4fcfc85faa91a3d1d197cb264188eefac7b3477c3fc6b19cf2922a384c46048c`.
- gpt-astra line 41 (figure) — “The stem describes the decreasing branch, but the graph also includes the increasing part from x = −5 to −3.5. The marked point is clear.”

Signed by Sol · model `gpt-6.2-sol` · provider OpenAI · line `gpt-sol` · 2026-12-23 (workspace date).
