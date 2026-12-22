# SAT-2 timed follow-up adjudication

Reviewed offline on 2026-12-22 by GPT-6.2 Sol (`gpt-6.2-sol`, line `gpt-sol`). GPT-6 Luna (`gpt-6-luna`, line `gpt-luna`) authored both items. GPT-6.3 Astra (`gpt-6.3-astra`, line `gpt-astra`) and GPT-6.1 Terra (`gpt-6.1-terra`, line `gpt-terra`) submitted the independent timed returns.

| Item and version | Disposition | Key | Verified item SHA-256 | Dissenting lines |
| --- | --- | --- | --- | --- |
| `sat-2-r2-lower-q23`, timed orchestra version | Revise. The museum version implements the remedy. | B | `eb61c0174e1ec91716a179e4047b8bf45aaf6fbda6a7cf8514a7c4b77f07214a` | `[]` |
| `sat-2-r2-lower-q23`, museum version at `ea0fab0e` | Retain the revision on editorial grounds. Obtain fresh blind solves. | B | `cc341785484724f6cc7adbdf048a95945c0e921f623abe5c5087c4d2e19d8395` | No timed solves for this digest |
| `sat-2-m2-upper-q05` | Retain. The graph annotation and Terra's solve qualify. | B (7) | `01ce276cea4cc3f1c681c71ffaadb560b8a7c117e245d9a9f56880955182e5f9` | `[]` |

## sat-2-r2-lower-q23

Astra's clue finding applies to the timed orchestra version. The sentence immediately before the blank announces that the director plans to use the shorter rehearsals. B repeats that decision and adds “Given these results.” The earlier improvement supports B, but a reader can identify B as the sole choice that restates the decision, bypassing the intended evidence-to-recommendation judgment. This is material even at the easy target. Astra and Terra chose B in 4 and 3 measured seconds, respectively, both rating it easy. Astra filed the clue and Terra filed no issue.

The museum revision gives the visitor observations and holds the layout and volunteer schedule constant. It leaves the decision open. B draws a suitably tentative inference about the recording and proposes continuing it. A overstates the visitors' difficulty and proposes changing a layout held constant during the comparison. C extrapolates to all volunteers throughout the museum. D introduces visitor attraction, an outcome the observations did not address. The new B is unique, and its rationale keeps the observational evidence and recommendation in proportion. Retain the revision. The `ea0fab0e` draft row has zero solves for the museum digest. Use the timed orchestra digest above as `supersedes_hash`, with `superseded_dissenting_lines: []`, and collect two eligible, independent blind solves of the revised content.

The signed SAT-2 returns were committed at `97837d21009ecd4ed8380e4c0662d5a6bbf2e59e`, which already contains the museum YAML. The earlier orchestra YAML at `588d0a6dae3c45416aee1c100931f5425bcb05c4` reproduces the timed digest. The museum YAML is byte-identical at `97837d21` and `ea0fab0e`. Both versions use slot SHA-256 `268f6f4836c3a1cf6372b5ce1ecfc316cc8b594b7939d84cacfae03b837dc23f`.

## sat-2-m2-upper-q05

In “Allocation rules,” `docs/drafting/sat-blueprint-rules.md` defines `calculator_use` as an annotation of how the calculator helps, with `graph` assigned to M-AM-03. The stem's graphing instruction identifies that supported method. The choice response grades the mean, and the calculator policy leaves use optional. Terra's exact algebra is valid qualifying evidence. Astra reported the two intersections and their mean in 8 measured seconds, rating the item medium. Terra showed the equation and the mean in 4 measured seconds, rating it easy. Both selected B and filed no issue. The algebraic shortcut and differing editorial bands give no basis here for a slot or qualification change.

Plot `y = (x − 3)² − 3` and `y = 2x − 1` on one grid. A window with `0 ≤ x ≤ 8` and `−5 ≤ y ≤ 16` shows both crossings. The parabola is above the line at `x = 0.5`, below it at `1.5` and `6.5`, and above it again at `7.5`. Read the crossings at `(1, 1)` and `(7, 13)` from the grid. Both expressions evaluate to 1 at `x = 1` and 13 at `x = 7`. The difference of the two outputs factors as `(x − 1)(x − 7)`, which verifies that these are the only crossings. Their response scores average to `(1 + 13) / 2 = 7`, choice B. The graph route uses ordinary plotting, zoom and coordinate reading, all within `specs/sat/calculator.md`. A is the mean of the settings, C is the difference of the scores, and D is the right-hand score. The result agrees with the pinned draft's passing exact machine check. Slot SHA-256 is `cdd41c4d60b3c13d054b06812a0eec4972994e15c6c9691fee8608322d3ddd53`.

## Evidence

Recomputed the canonical item and blueprint slot digests from the Git sources and checked them against the relevant draft ledger rows and `timed2-flagged.json`. Both signed returns in each module match their committed seal's answer SHA-256 and packet binding. The cited issue flags, answers, bands and timings match the signed rows. Both solvers match the author key on both timed rows. Astra's filed clue is editorial evidence and leaves the dissent list empty under `docs/drafting/review-model-lines.md`.

| Timed module | Module source SHA-256 |
| --- | --- |
| `sat-2/r2-lower` | `d3862931805a54fe3fae81e58dfb87e75f6c3c080bd97a0677adcb4c7941a573` |
| `sat-2/m2-upper` | `7193b27d49cd6e05dc705145ac9bd507454080db4e3ae14a43a34812844c2d70` |
