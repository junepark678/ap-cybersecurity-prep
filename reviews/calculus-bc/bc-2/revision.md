# Calculus BC Form 2 review and assembly

> This is the pre-comparison record available at `740f86ab`. See the
> [bank review](../batch/bank.md) for current hashes, decisions and print proofs.

All 48 [frozen slots](../../../blueprints/calculus-bc/bc-2.yaml) are checked under
`bc-checks/3`. The [ledger](checks.yaml) binds each slot, answer and response
format. The blueprint carries its strand and skill groups. This review covers
the offline practice form. Catalogue release is a separate decision.

## Independent sittings and retest

Astra and Terra each received a student-only packet in separate sessions.
They committed 64 responses each before the scores were applied. Two new
sessions repeated the whole form after a change to A19. All four sessions
used models from OpenAI. The identities in the [sealed tables](seals.yaml)
differ from the original authors, Luna and Sol. Each scorer graded the other
line's written work in a separate session. Common training and previous
keyed work by the same model lines limit the independence these sessions
can establish. Sol supplied an additional technical opinion on both disputed
records. Its edits to the drafts rule it out as an independent adjudicator.

| Evidence | First sitting | Replacement |
|---|---|---|
| Signed returns before scoring | `94c64af7` | `345115d5` |
| Imported answers and scores | `108f2783` | `e50cc75f` |
| Astra | 42/42 and 54/54 | [42/42](solves/gpt-astra.yaml) and [54/54](scores/gpt-terra.yaml) |
| Terra | 41/42 and 53/54 | [42/42](solves/gpt-terra.yaml) and [53/54](scores/gpt-astra.yaml) |

**A19, F001 and A001.** The original Terra response selected A while
its derivation concluded B. Only one line selected B, so there was no
basis for a solver-error exception. The original table and the key for
`4fa6cf8ac8d9eda87fa76958b3231798f8652241ba1f66603e9b449e76393fa7`
remain in Git. Luna changed the cubic coefficient to four, separating the
two wrong derivative operations. For positive t, differentiating
`(5t³ + 12t)/2` with respect to t and dividing by `2t` gives
`(15t² + 12)/(4t)`. Eliminating the parameter gives the same result.
Both replacement sessions selected B at
`0310b666f874d3ec5037278c24a32b8462de7a8f53a7188ba49eae0dabd0015e`.
The [editorial recheck](editorial/terra-revised.md) is a keyed assessment.
The revision decision belongs to Astra in the integration session, a
different line from the author and original dissenter. The agreeing
student response from another Astra session supplies no third vote.

**Written B04(d), F002.** Both answers give the interval of all real
numbers and correctly explain why there are no finite endpoints. Both earn
d2. The absolute term ratio is `|x|/(n+1)` for nonzero x. At zero the series
is a constant followed by zeros, so the successive quotient is undefined.
Astra addressed that case. Terra used the quotient for every input in both
sittings. Correct interval agreement and a missing justification point
can coexist. The existing d1 criterion accepts any argument covering zero,
so the recorded one-point deduction stands in each sitting.

## Coverage and timing

The [draft review](drafts.md) covers the other 63 unchanged hashes.
The two draft events bind the updated hash map
`bb520b158ae38ea4cc60c6272847f5d32a66dcd3008e3d78e6e8abf72f800a96`.
Complete conformance and key checks passed. The multiple-choice distribution
is 12 easy, 21 medium and 9 hard, with counts 3, 3, 3, 3, 5, 7, 3, 3, 5 and 7
in Units 1 through 10. Each of the six handwritten questions has nine points.
The 54 criteria and their 108 examples are in the source questions.

| Module | Questions | Planned seconds | Window | Astra seconds | Terra seconds |
|---|---:|---:|---:|---:|---:|
| MCQ A | 29 | 3375 | 3720 | 99 | 96 |
| MCQ B | 13 | 2110 | 2280 | 53 | 69 |
| Written A | 2 | 1620 | 1800 | 44 | 47 |
| Written B | 4 | 3240 | 3600 | 74 | 59 |

Each recorded response fit its slot budget. These are model observations.
They cannot establish how long students will spend writing by hand.

The two-form duplicate scan returned no failing pairs or new leak candidates.
The [number screen](../../../tests/bc_number_screen.py) produced 4,539 rows
with digest `5c2b6d29b00597d33920335e80d660b91463396911b8fe4b1167cfaf2a5d5207`.
All 86 removed and 103 added records involve A19. Small exponents and
coefficients recur, but no match supplies the derivative or the required
second division. The [calculator test](../../../app/e2e/BC-PATHS.md)
passed all 17 steps across 13 active paths through Chromium file controls.
The [precision suite](../../../app/src/testing/bc2-precision.test.ts) checked
the unrounded values against the calculator tolerances and passed all 17
steps plus the inventory check. Both suites rejected a B03 interval ending at
0.5 and a reversed B10 crossing in separate scratch copies. These controls
address the earlier test's reliance on the default viewport and zero alone.

## Paper and package comparison

All 3,494 tracked paths at `345115d593dbe9d90cf5489d8244bbc7c12f6e8e`
matched the archived source. The compiled plan digest is
`22a91ddf6e8d650ac95214bf484699c76eb5f6fc4a7f450f3838ff31d3792403`.
Both print plans matched the package manifest, including question and answer
assets, 11 figures, plan and profile. The compiled question and answer IDs
matched all 48 ledger slots. Every answer had an explanation, all 42 keys
matched and all 54 criterion IDs matched in order.

Each paper size produced 15 PDFs and 72 pages. All 121 checks per size
passed, including references, response pages, answer separation and the
42/54 tally. Luna compared the page digests to the first proof and visually
checked both changed pages in each size, covering the A19 prompt and key.
The [72-file inventory](proof.sha256) has SHA-256
`8341a2c44b9ded43ba2fc1520346f32f968b2c34a5e014215a1ff05df962f867`.
Checks cover generated files. Physical printing and a screen-reader trial
remain outside this review.

## Reproduction

Run from the checked checkout with the offline PDF environment described
in the [draft review](drafts.md). The item and renderer inputs match the
pinned proof. The completed ledger retains the post-scoring decisions.

```sh
set -eu
out=$(mktemp -d)
export PYTHONPATH=tools:tests
uv run --offline apcy blueprint bc items check bc-2
uv run --offline apcy blueprint bc items figures bc-2
uv run --offline apcy blueprint bc items hashes bc-2 > "$out/hashes.yaml"
uv run --offline apcy blueprint bc import-solves bc-2
uv run --offline apcy blueprint bc ledger reviews/calculus-bc/bc-2/checks.yaml --hashes "$out/hashes.yaml" --complete
uv run --offline apcy blueprint bc items projection bc-2 > "$out/projection.yaml"
uv run --offline apcy blueprint bc conform "$out/projection.yaml" --complete
uv run --offline apcy blueprint bc keys "$out/projection.yaml" --complete
uv run --offline apcy dupes items/calculus-bc --out-dir "$out/dupes"
uv run --offline python tests/bc_number_screen.py bc-2 > "$out/matches.tsv"
uv run --offline apcy blueprint bc items plan bc-2 -o "$out/src"
uv run --offline apcy compile-plan "$out/src" -o "$out/compiled"
for size in a4 letter; do
    uv run --offline apcy render "$out/src" -o "$out/pdf-$size" --paper "$size"
    uv run --offline apcy render "$out/src" -o "$out/pdf-$size" --paper "$size" --check
done
inventory="$PWD/reviews/calculus-bc/bc-2/proof.sha256"
(cd "$out" && sha256sum -c "$inventory")
```
