# Continuous integration

The `Core CI` workflow runs these jobs:

- `content` installs the locked Python environment, runs `make setup` and `make check`, then uploads the pytest JUnit report and the gate summary as `content-checks-<commit SHA>`, including when a check fails.
- `guard` installs the locked environment and runs `uv run apcy guard` across the checkout.

The required checks are `content` and `guard` (the job names shown in the GitHub Actions checks UI). The workflow runs for pull requests, pushes to `main`, and pushes to `cand/**`. Find candidate runs with `gh run list -R junepark678/ap-cybersecurity-prep --branch cand/0-a` (replace the branch as needed).

Each follow-up CI issue adds its own workflow file; it does not edit `.github/workflows/ci.yml`.

[PDF qualification](pdf.md) runs separately on request with the `qualify:pdf` label or manual dispatch.

The repository is private. As of 2026-12-17 the repository rulesets API (`gh api repos/junepark678/ap-cybersecurity-prep/rulesets`) returns HTTP 200 with an empty list, so rulesets are available on this plan; none is configured yet, and `main` has no classic branch protection. The orchestrator enables a ruleset requiring `content` and `guard` once this workflow lands on `main`. Until then, and as a fallback if protection is ever removed, the orchestrator checks both `content` and `guard` results before every merge.

Pushes to `main` never cancel or queue behind each other (each `main` run gets its own concurrency group via `github.run_id`); other refs cancel superseded runs. The `content` job runs `make -k check`, so a lint failure still lets the tests run and write their JUnit report, and the job keeps its failing status.
