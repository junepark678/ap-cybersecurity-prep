# Continuous integration

The `Core CI` workflow runs these jobs:

- `content` installs the locked Python environment, runs `make setup` and `make check`, then uploads the pytest JUnit report and the gate summary as `content-checks-<commit SHA>`, including when a check fails.
- `guard` installs the locked environment and runs `uv run apcy guard` across the checkout.

The required checks are `content` and `guard` (the job names shown in the GitHub Actions checks UI). The workflow runs for pull requests, pushes to `main`, and pushes to `cand/**`. Find candidate runs with `gh run list -R junepark678/ap-cybersecurity-prep --branch cand/0-a` (replace the branch as needed).

Each follow-up CI issue adds its own workflow file; it does not edit `.github/workflows/ci.yml`.

[PDF qualification](pdf.md) runs separately on request with the `qualify:pdf` label or manual dispatch.

The repository is private. As of 2026-12-17 the repository rulesets API (`gh api repos/junepark678/ap-cybersecurity-prep/rulesets`) returns HTTP 200 with an empty list, so rulesets are available on this plan; none is configured yet, and `main` has no classic branch protection. The orchestrator enables a ruleset requiring `content` and `guard` once this workflow lands on `main`. Until then, and as a fallback if protection is ever removed, the orchestrator checks both `content` and `guard` results before every merge.

Pushes to `main` never cancel or queue behind each other (each `main` run gets its own concurrency group via `github.run_id`); other refs cancel superseded runs. The `content` job runs `make -k check`, so a lint failure still lets the tests run and write their JUnit report, and the job keeps its failing status.

## Production drafts

The `content` job runs `uv run apcy draft gate` through `registry/gates.txt`. It checks the existing records under each `exams/exam-N`, including drafts without a manifest. It reports empty directories separately. For a single exam, use the [drafter commands](drafting/drafter-brief.md#check-commands). Complete-exam validation and the `--complete` blueprint and key checks still apply at assembly.

## Dupes gate

The `Dupes gate` workflow (`.github/workflows/dupes.yml`) runs for pull requests, pushes to `main`, and pushes to `cand/**`. Its single `dupes` job installs the locked environment with `uv sync --locked`, runs the 400-item scale test (`uv run pytest tests/test_dupes.py -k synthetic_bank -s --durations=3`, which must finish in under 60 seconds), then runs the gate itself (`uv run apcy dupes`). `make check` also runs the gate, through `registry/gates.txt`.

The job uploads both reports, including when the gate fails, as the artifact `dupes-<commit SHA>`:

- `build/dupes.md`: the failing, waived and reported near-duplicate pairs with their scores and normalized diffs (the first 200 pairs of each section are written out in full; the rest are counted).
- `build/leaks.md`: the leak candidates, for drafters and reviewers. They never fail the gate.

Download them with `gh run download <run id> -R junepark678/ap-cybersecurity-prep -n dupes-<commit SHA>`. Like the `Core CI` jobs, `Dupes gate` is a separate workflow file and does not edit `.github/workflows/ci.yml`; the required checks above stay `content` and `guard`. How the gate compares items, the waiver file and the report layout are described in `docs/dupes.md`.
