# SAT-1 pilot review

The [frozen blueprint](../../../blueprints/sat/sat-1.yaml) and [slot map](slots.md) remain unchanged. See the [bank review](../batch/all-forms.md) for the screening decisions at the revised hashes. The preceding pilot at `537e86a3` preserves the original direction wording and evidence.

## Content checks

- [Checks](checks.yaml) and the [draft ledger](drafts.yaml) account for all 147 IDs. Each practice path includes 90 scored and eight unscored questions.
- Sol independently read all 81 Reading and Writing questions in two stages. Each event links to its packet's cross-form comparison. Sol also rechecked all 66 unchanged Math items. The [earlier review](editorial/current-reading-and-math.md) remains available.
- The [results](blind-results.md) combine new student-only sittings for all three Reading and Writing modules and previously verified Math returns. Earlier attempts and [Math dissent](math-dissent.md) remain in the record. Model timing includes tool latency and cannot establish student pacing.

## Measured differences

Times are seconds. The longer observation per question feeds the single elapsed field. The column headed Max sum adds those longer observations. Plan sums the original item budgets. The three counts are the observed easy, medium and hard bands. They can differ from the blueprint targets.

| Module | Limit | Astra | Terra | Max sum | Plan | E / M / H | All mean | Scored mean |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| r1 | 1920 | 92 | 66 | 92 | 1700 | 16 / 11 / 0 | 1.407 | 1.400 |
| r2-lower | 1920 | 84 | 69 | 87 | 1595 | 19 / 8 / 0 | 1.296 | 1.320 |
| r2-upper | 1920 | 343 | 269 | 435 | 1815 | 3 / 19 / 5 | 2.074 | 2.080 |
| m1 | 2100 | 73 | 68 | 77 | 1870 | 7 / 14 / 1 | 1.727 | 1.700 |
| m2-lower | 2100 | 67 | 62 | 70 | 1700 | 14 / 8 / 0 | 1.364 | 1.350 |
| m2-upper | 2100 | 82 | 80 | 89 | 2050 | 2 / 16 / 4 | 2.091 | 2.050 |

The lower Reading and Writing branch contains 10,404 stimulus code points and the upper contains 11,373. The difference of 969 is 9.3% of the shorter branch.

The scale uses 1 for a direct or routine decision, 2 for linked steps or a meaningful inference and 3 for substantial synthesis or subtle constraints. The median is an editorial estimate. The opening module falls between the two second modules for all items and for scored items alone.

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

The [proof inventory](proof.sha256) pins both page sizes and the compiled package. It excludes transient build logs. The commands below verify those files. Physical printer behavior remains untested.

- Source plan `d4a0c13f28e8aaea19cb0d281fb1bfeddf6cf5575ef072c28e622b0246821480`
- Compiled plan `e3ed54ae95ad5cacefc72eafb55ae8d096fbef3fb3ef1403411ae3c5f696956f`
- Inventory `7acb16d5feb31d8e0c6f5e0b4a2933f7c2fe1c13b5277e063fe3332ca4a10b16`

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
