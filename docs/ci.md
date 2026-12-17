# Continuous integration

The `Core CI` workflow runs these jobs:

- `content` installs the locked Python environment, runs `make setup` and `make check`, then uploads the pytest JUnit report and the gate summary as `content-checks-<commit SHA>`, including when a check fails.
- `guard` installs the locked environment and runs `uv run apcy guard` across the checkout.

The required checks are `content` and `guard` (the job names shown in the GitHub Actions checks UI). The workflow runs for pull requests, pushes to `main`, and pushes to `cand/**`. Find candidate runs with `gh run list -R junepark678/ap-cybersecurity-prep --branch cand/0-a` (replace the branch as needed).

Each follow-up CI issue adds its own workflow file; it does not edit `.github/workflows/ci.yml`.

The repository is private and currently has no branch protection on `main`. The owner plan is not exposed by the repository or account APIs available to this workflow, so plan-level availability of branch protection and rulesets could not be confirmed here. Until the owner enables a ruleset or branch protection, the orchestrator checks both `content` and `guard` results before every merge.
