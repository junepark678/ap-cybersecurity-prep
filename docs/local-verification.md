# Local verification for trusted branches

From the repository root, use Python 3.12, Git, make and uv on a trusted machine.
Run only commits you have reviewed and trust, including their build scripts and
dependencies. A branch name alone does not establish trust. Never run untrusted
fork or PR code with this tool. The publisher uses your authenticated GitHub CLI
account with permission to read the repository and write commit statuses.

```sh
# Dry run against HEAD or a specific local revision
SHA=$(git rev-parse HEAD)
python3.12 tools/verify_local.py
python3.12 tools/verify_local.py "$SHA"

# After pushing a trusted branch, verify again and publish successes
python3.12 tools/verify_local.py "$SHA" --publish --branch fix/example
```

The default runs both jobs without calling GitHub. Each starts from a separate
Git archive of the resolved commit, excluding working tree changes. Content runs
`make setup` and `make -k check` with pytest JUnit output. Guard runs
`uv sync --locked` and `uv run apcy guard`. The temporary homes, archives,
environments and JUnit file are removed on exit. Redirect stdout and stderr to
retain the commit, commands, output and exit codes. Tests inherit only PATH
plus a temporary HOME and TMPDIR and the indicated pytest option. This keeps
publisher environment credentials out of the jobs. It is not a sandbox against
code reading files or processes under your account.

Publication requires both jobs to pass. Before each write the tool checks the
named branch on github.com/junepark678/ap-cybersecurity-prep against the full
tested SHA. GitHub's read and write are separate operations. If the branch
moves, a status can only land on the tested commit. A mismatch or API error
stops publication with a nonzero exit. An earlier successful write may remain.
No failure or pending status replaces another source's success.

Under the either-source policy, both `verified-content` and `verified-guard`
are required on the exact commit. Each can come from local verification or the
Core CI observer. Local successes identify their source in the description.
Branch deletion and force-push protections remain unchanged. This tool does
not configure rules or workflows.
