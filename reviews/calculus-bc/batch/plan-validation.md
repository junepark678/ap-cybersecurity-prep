# Calculus BC plan validation, revision bc-2027-r1

This is the record behind the `structural` plan event `bc-N-E001` of each `reviews/calculus-bc/bc-N/checks.yaml`. It records validator runs only. It is not an editorial review, and no independent reviewer or solver is named here or in the ledgers.

- Commit validated: `f204d870891a2e3d06602eac6c4b6fb7408edbfc` (branch `bcd0-3b-bc-forms`, on top of `54e568da`, the merge of part A). The working tree was clean when the commands ran.
- Date: 2026-12-21.
- Author of the forms: `claude-sonnet-5-5` (family `claude`). Reviewer of the event: the validator `apcy blueprint bc check` (family `apcy-validator`).

## Commands and results

```
uv run apcy blueprint bc check --root blueprints/calculus-bc   ->  ok (5 form(s)), exit 0
uv run apcy blueprint bc matrix --check                        ->  ok (5 form(s)), exit 0
uv run apcy blueprint bc keys                                  ->  ok (5 form(s) planned), exit 0
```

`bc check` ran every per-form rule, the batch rules (pairwise key distance, practice-split distinctness, fingerprint, concept and archetype diversity, batch strand coverage, mean difficulty, question 2 rotation, tabular forms) and the matrix drift check, with no notice that anything was skipped.

## SHA-256 of the files validated

| File | SHA-256 |
|---|---|
| `bc-1.yaml` | `b8e7aa59bca3d186bd1acf814267debcd6095cb54765f2542dbb7211f3d33d01` |
| `bc-2.yaml` | `6067b0f1e09ca8cedb24c0ecd6c0380943fc70acb9fe082b7e565c35a49eb61d` |
| `bc-3.yaml` | `268ae3ec8f0c94e5308121ecc78b8fc1c9b257a66e928d684d7bca2d5d8ebc52` |
| `bc-4.yaml` | `be4f94e2fde918811039e1f1a33435b5b4a1757e3f4fd72fd1e992f59f4581aa` |
| `bc-5.yaml` | `16815b19b8db29b779ae784f238a3a9574b1710d0b5137d55a7639a4041a548d` |
| `frq-matrix.yaml` | `59249228018708a03df3d347f28edc8356e61e4a6841013c4737860cb16cfaa7` |

These are the `blueprint_sha256` and `source_sha256` values in the ledgers. Later commits that only add this report leave them unchanged.

## What is still missing

Each ledger has no `editorial` plan event, so `uv run apcy blueprint bc ledger reviews/calculus-bc/bc-N/checks.yaml` reports `no editorial plan event` for every form. The event must come from a reviewer of another model family than the author's (`claude`) after reading the form. Its fields are listed in `docs/drafting/calculus-bc-blueprint-rules.md`, section "Freezing the five forms".
