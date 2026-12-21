# SAT-1 pilot review

Accepted for offline qualification on 2026-12-22 at item revision `06f5e10ca2aa30a4eb4572a56359e20d51c65bd6`. The [frozen blueprint](../../../blueprints/sat/sat-1.yaml) has SHA-256 `58ffe21d57fe4b5e9901bef268a361b4c53b9c218d8e5ddafd03273aacead91b`. The revision covers all 147 items, including pretests and both second modules. This is a practice design. It establishes neither an official score nor calibrated human difficulty or pacing.

## Content checks

- [Slot map](slots.md), [item and slot hashes](checks.yaml) and [worked-key checks](drafts.yaml) account for all 147 IDs. The first modules each appear on four paths and each second module on two. Each path has 98 questions, 90 scored, eight unscored and 134 timed minutes.
- GPT-6.2 Sol completed the [two-pass review of all 147 current items](editorial/current-reading-and-math.md). Luna's earlier screen is historical because its line also edited questions. The independent [Math comparisons](editorial/math-round-fifteen-cross.md) replace the integrator's earlier judgments on the uncertainty and identity pairs. This follows [the screening decision](../../../docs/decisions/0009-sat-screening.md).
- The [pair review](../batch/sat1-screen.md) covers 10,731 pairs, including the alternative modules. All 444 detector hits have decisions at their current hashes. Two additional Math concerns are recorded and adjudicated separately.
- Two student-only sessions per module completed 294 responses. All agree with the current keys. [The disagreement history](math-dissent.md) preserves the retired versions. The extra Sol session had prior keyed exposure and is excluded in full. No answer, time, rating or dissent ruling from that packet contributes to qualification. The [timing record](blind-results.md) gives the model IDs, seals and per-item observations. The editor and both eligible solvers share one provider.

## Measured differences

Times are seconds. The longer observation per question feeds the single elapsed field. The column headed Max sum adds those longer observations. Plan sums the original item budgets. The three counts are the observed easy, medium and hard bands. They can differ from the blueprint targets.

| Module | Limit | Astra | Terra | Max sum | Plan | E / M / H | All mean | Scored mean |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| r1 | 1920 | 65 | 73 | 76 | 1700 | 19 / 8 / 0 | 1.296 | 1.320 |
| r2-lower | 1920 | 82 | 85 | 91 | 1595 | 22 / 5 / 0 | 1.185 | 1.200 |
| r2-upper | 1920 | 72 | 73 | 80 | 1815 | 8 / 19 / 0 | 1.704 | 1.720 |
| m1 | 2100 | 73 | 68 | 77 | 1870 | 7 / 14 / 1 | 1.727 | 1.700 |
| m2-lower | 2100 | 67 | 62 | 70 | 1700 | 14 / 8 / 0 | 1.364 | 1.350 |
| m2-upper | 2100 | 82 | 80 | 89 | 2050 | 2 / 16 / 4 | 2.091 | 2.050 |

The lower Reading and Writing branch contains 10,426 stimulus code points and the upper branch contains 11,344. The difference of 918 is 8.8% of the shorter branch, within the 10% limit in R8.

The median uses 1 for a direct reading or routine step, 2 for linked steps or meaningful inference and 3 for substantial synthesis, modeling or a subtle constraint. A third student-only rating resolved 33 differences. On presented and scored items, the first module lies strictly between the lower and upper branches. Reading and Writing gaps are 14/27 = 0.519 and 13/25 = 0.520. Math gaps are 16/22 = 0.727 and 14/20 = 0.700. All exceed 0.50. No observation exceeded 150% of its item plan. The short times and the absence of hard Reading medians limit generalization to students.

## Coverage and routing

All four practice routes have the same domain totals. The [slot map](slots.md) records the skills and response format even for the unscored slots.

| Domain | Presented | Scored |
|---|---:|---:|
| M-A | 15 | 14 |
| M-AM | 15 | 14 |
| M-GT | 7 | 6 |
| M-PDA | 7 | 6 |
| RW-C | 15 | 14 |
| RW-E | 11 | 10 |
| RW-I | 14 | 13 |
| RW-S | 14 | 13 |

| Route | Included after r1 and m1 respectively | Excluded |
|---|---|---|
| ll | r2-lower, m2-lower | r2-upper, m2-upper |
| lu | r2-lower, m2-upper | r2-upper, m2-lower |
| ul | r2-upper, m2-lower | r2-lower, m2-upper |
| uu | r2-upper, m2-upper | r2-lower, m2-lower |

Complete package conformance passed. Each scored answer file contains the 25 or 20 scored IDs from its module. Route materials exclude both unused modules. Booklets and answer reviews are separate. The routing rules and pretest treatment are practice assumptions.

## Paper proofs

GPT-6 Luna verified all 3,603 tracked paths at the pinned source and all 108 [artifact hashes](proof.sha256). Visual comparison covered the changed lower Reading and upper Math booklet and review pages in both sizes. The Letter upper Math booklet grew from nine to ten pages. No clipping or answer leakage was observed. Each size passed 177 render checks. Physical printing remains untested.

- Source plan `2eccf18f6e8f9c883aacbc2766e2b2c46fb9e080f921c3de24336f0bf7dc962a`
- Compiled plan `7c67d7d0d17bb3b2d99a1c4f9c2ca78c50e065c84133cac32be1fff35b9900e6`
- Manifest `7373943bfb471669c4003cce083fefd72a1f862b80063ce559f0f5463649855a`
- Inventory `88a3269b6e62593ef6098299fa800f294c467c3d7e7524fbfde52190b7ac82f8`

Use the pinned checkout, offline dependencies and the project PDF environment. Build into a fresh directory. Compare byte hashes with the same renderer and fonts.

```sh
out=$(mktemp -d)
uv run --offline apcy blueprint sat items plan sat-1 --complete -o "$out/source"
uv run --offline apcy compile-plan "$out/source" -o "$out/package"
uv run --offline apcy blueprint sat conform --package "$out/package"
for size in a4 letter; do
  uv run --offline apcy render "$out/source" -o "$out/pdf-$size" --paper "$size"
  uv run --offline apcy render "$out/source" -o "$out/pdf-$size" --paper "$size" --check
done
inventory="$PWD/reviews/sat/sat-1/proof.sha256"
(cd "$out" && sha256sum -c "$inventory")
```
