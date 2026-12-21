# SAT-1 pilot review

Accepted for offline qualification on 2026-12-22 at item revision `53e1c6c896b6d1270f69e62dd946a3d0665b4ab2`. The [frozen blueprint](../../../blueprints/sat/sat-1.yaml) has SHA-256 `58ffe21d57fe4b5e9901bef268a361b4c53b9c218d8e5ddafd03273aacead91b`. The revision covers all 147 items, including pretests and both second modules. This is a practice design. It establishes neither an official score nor calibrated human difficulty or pacing.

## Content checks

- [Slot map](slots.md), [item and slot hashes](checks.yaml) and [worked-key checks](drafts.yaml) account for all 147 IDs. The first modules each appear on four paths and each second module on two. Each path has 98 questions, 90 scored, eight unscored and 134 timed minutes.
- GPT-6.2 Sol covered [125 current items](editorial/current-reading-and-math.md). GPT-6 Luna covered [upper Math](editorial/current-upper-math.md). Those indexes join the actual student and keyed observations by item and slot hash. They preserve superseded events and identify shared copy-editing work. The [screening amendment](../../../docs/decisions/0009-sat-screening.md) allows this separate model review. No human screening is claimed.
- The [pair review](../batch/sat1-screen.md) covers 10,731 pairs, including the alternative modules. All 442 detector hits have decisions at their current hashes. Two additional Math concerns are recorded and adjudicated separately.
- Two student-only sessions per module completed 294 primary responses. All current primary responses match their keys. [Two dissent decisions](math-dissent.md) retain the older and supplemental exceptions. The [timing evidence](blind-results.md) names the models, packets, seals, and per-item bands. Comparisons with working and unused raw returns stay private.

## Measured differences

Times are seconds. The longer observation per question feeds the single elapsed field. The column headed Max sum adds those longer observations. Plan sums the original item budgets. The three counts are the observed easy, medium and hard bands. They can differ from the blueprint targets.

| Module | Limit | Astra | Terra | Max sum | Plan | E / M / H | All mean | Scored mean |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| r1 | 1920 | 65 | 73 | 76 | 1700 | 19 / 8 / 0 | 1.296 | 1.320 |
| r2-lower | 1920 | 80 | 77 | 87 | 1595 | 22 / 5 / 0 | 1.185 | 1.200 |
| r2-upper | 1920 | 72 | 73 | 80 | 1815 | 8 / 19 / 0 | 1.704 | 1.720 |
| m1 | 2100 | 73 | 68 | 77 | 1870 | 7 / 14 / 1 | 1.727 | 1.700 |
| m2-lower | 2100 | 67 | 62 | 70 | 1700 | 14 / 8 / 0 | 1.364 | 1.350 |
| m2-upper | 2100 | 70 | 68 | 74 | 2050 | 2 / 17 / 3 | 2.045 | 2.000 |

A direct reading or routine step earns 1, linked steps or meaningful inference 2, and substantial synthesis, modeling or a subtle constraint 3. A third blind rating decided 28 differences by median. Both sections meet lower < first < upper and the 0.50 minimum separation for both populations. Reading and Writing gaps are 14/27 = 0.519 and 13/25 = 0.520. Math gaps are 15/22 = 0.682 and 13/20 = 0.650. No current observation exceeded 150% of the item plan. The short observed times and absence of hard Reading ratings warrant caution. They cannot validate how students experience the time limits.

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

GPT-6 Luna verified all 3,478 tracked paths against the pinned source, checked all 108 [artifact hashes](proof.sha256), and inspected all 42 pages of the four changed PDFs at 75 dpi against round 13. The other PDF hashes did not change. Neither size showed clipping or key leakage on the changed pages. Each size passed 177 render checks. This review did not test physical printers.

- Source plan `0b400200812a5351e8664c364fb90c5eafa9148cdb0c9aed091b2bf67ea7a80c`
- Compiled plan `4f8da792d3e47b7a1bfbf5539ef94b7d99b129f7f825fe493b407538be84fcac`
- Manifest `7129c69e02d27dcc06afa41246ebe56cebce2650095125e2a830755aa7417b4c`
- Inventory `3c0b3913ae3843bb2749d652a828e8f168c78d75efb5bdec28cdea2e81500aa0`

Use the pinned checkout with offline dependencies and the project PDF environment. Point inventory at the evidence from this review, which postdates the content revision. Build into a fresh directory. Compare byte hashes with the same renderer and fonts.

```sh
out=$(mktemp -d)
uv run --offline apcy blueprint sat items plan sat-1 --complete -o "$out/source"
uv run --offline apcy compile-plan "$out/source" -o "$out/package"
uv run --offline apcy blueprint sat conform --package "$out/package"
for size in a4 letter; do
  uv run --offline apcy render "$out/source" -o "$out/pdf-$size" --paper "$size"
  uv run --offline apcy render "$out/source" -o "$out/pdf-$size" --paper "$size" --check
done
inventory="${REVIEW_ROOT:?Set REVIEW_ROOT to the checkout containing this report}/reviews/sat/sat-1/proof.sha256"
(cd "$out" && sha256sum -c "$inventory")
```
