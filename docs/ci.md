# Continuous integration

The `Core CI` workflow runs these jobs:

- `content` installs the locked Python environment, runs `make setup` and `make check`, then uploads the pytest JUnit report and the gate summary as `content-checks-<commit SHA>`, including when a check fails.
- `guard` installs the locked environment and runs `uv run apcy guard` across the checkout.

The required checks are `content` and `guard` (the job names shown in the GitHub Actions checks UI). The workflow runs for pull requests, pushes to `main`, and pushes to `cand/**`. Find candidate runs with `gh run list -R junepark678/ap-cybersecurity-prep --branch cand/0-a` (replace the branch as needed).

Each follow-up CI issue adds its own workflow file; it does not edit `.github/workflows/ci.yml`.

The repository is private. As of 2026-12-17 the repository rulesets API (`gh api repos/junepark678/ap-cybersecurity-prep/rulesets`) returns HTTP 200 with an empty list, so rulesets are available on this plan; none is configured yet, and `main` has no classic branch protection. The orchestrator enables a ruleset requiring `content` and `guard` once this workflow lands on `main`. Until then, and as a fallback if protection is ever removed, the orchestrator checks both `content` and `guard` results before every merge.

Pushes to `main` never cancel or queue behind each other (each `main` run gets its own concurrency group via `github.run_id`); other refs cancel superseded runs. The `content` job runs `make -k check`, so a lint failure still lets the tests run and write their JUnit report, and the job keeps its failing status.

## PDF render workflow

`.github/workflows/pdf.yml` (A0.11) builds the print booklets. Its `render` job runs when the `qualify:pdf` label is added to a pull request, again on every new commit while the label is present, and on `workflow_dispatch` with a `target` input (`fixtures`, `exam`, `study`, `all`). Without the label the job is skipped. It runs in a digest-pinned `pandoc/latex` container and uploads the PDFs, page images, checksums and the render-check log as `pdf-<head SHA>`, also when a check fails. It is not a required check. See `docs/pdf.md`.
