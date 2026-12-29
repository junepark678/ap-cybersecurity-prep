# Continuous integration

The `Core CI` workflow runs these jobs:

- `content` installs the locked Python environment, runs `make setup` and `make check`, then uploads the pytest JUnit report and the gate summary as `content-checks-<commit SHA>`, including when a check fails.
- `guard` installs the locked environment and runs `uv run apcy guard` across the checkout.

The workflow runs for pull requests, pushes to `main`, and pushes to `cand/**`. Find candidate runs with `gh run list -R junepark678/ap-cybersecurity-prep --branch cand/0-a` (replace the branch as needed).

Each follow-up CI issue adds its own workflow file; it does not edit `.github/workflows/ci.yml`.

[PDF qualification](pdf.md) runs separately on request with the `qualify:pdf` label or manual dispatch.

Pushes to `main` never cancel or queue behind each other (each `main` run gets its own concurrency group via `github.run_id`); other refs cancel superseded runs. The `content` job runs `make -k check`, so a lint failure still lets the tests run and write their JUnit report, and the job keeps its failing status.

## App releases and browser checks

[Verify public app releases](../.github/workflows/app-release.yml) downloads and
checks the published assets for changed release records on pull requests and
on `main`. For an older release, dispatch it with the tag. It has read-only
access. [Signing and publication](app-releases.md) run on the maintainer’s machine.

The browser job runs all three Playwright projects on both pull requests and
`main`, with a 90-minute limit. No project or test group is dropped on pull
requests. Core CI installs the Latin Modern math font and its lookup tools.
The desktop tests install qpdf for the release archive checks.

## Accepting local or hosted verification

Both `verified-content` and `verified-guard` must succeed on the same PR head commit.
Each can come from either the trusted local runner or GitHub Actions. A failed or
skipped job leaves the corresponding status untouched, so an earlier success on
that commit still counts. Check the original run for failures and logs.

Once on the default branch, `.github/workflows/verify-core.yml` observes completed
Core CI pull request runs without checking out code or loading artifacts. It
checks the workflow ID and path and compares the workflow file at the PR head
and base with the trusted default branch version. Changes to Core CI itself
therefore need local verification. The observer requires one associated open
same-repository PR with the same head and base branch. It links each success to
the exact run attempt and ignores superseded attempts and ambiguous job names.

Both Core CI jobs check out the PR head explicitly. Push runs use the pushed
commit. The content artifact name includes the tested SHA. A successful head
check leaves integration with later base changes untested.

The ruleset requires both shared status names and accepts any source so that
the Actions token and the local operator can both publish. This trusts every
account or app with commit status write access. Restrict that access and
review the publisher and evidence before merging. Commit statuses apply to
the SHA across PRs. Review approvals remain separate.

## Production drafts

The `content` job runs `uv run apcy draft gate` through `registry/gates.txt`. It checks the existing records under each `exams/exam-N`, including drafts without a manifest. It reports empty directories separately. For a single exam, use the [drafter commands](drafting/drafter-brief.md#check-commands). Complete-exam validation and the `--complete` blueprint and key checks still apply at assembly.

## Dupes gate

The `Dupes gate` workflow (`.github/workflows/dupes.yml`) runs for pull requests, pushes to `main`, and pushes to `cand/**`. Its single `dupes` job installs the locked environment with `uv sync --locked`, runs the 400-item scale test (`uv run pytest tests/test_dupes.py -k synthetic_bank -s --durations=3`, which must finish in under 60 seconds), then runs the gate itself (`uv run apcy dupes`). `make check` also runs the gate, through `registry/gates.txt`.

The job uploads both reports, including when the gate fails, as the artifact `dupes-<commit SHA>`:

- `build/dupes.md`: the failing, waived and reported near-duplicate pairs with their scores and normalized diffs (the first 200 pairs of each section are written out in full; the rest are counted).
- `build/leaks.md`: the leak candidates, for drafters and reviewers. They never fail the gate.

Download them with `gh run download <run id> -R junepark678/ap-cybersecurity-prep -n dupes-<commit SHA>`. `Dupes gate` runs separately from Core CI. How the gate compares items, the waiver file and the report layout are described in `docs/dupes.md`.
