# Local verification for trusted branches

Use Python 3.12, Git, make and uv on a trusted POSIX machine. From the
repository root, run only commits you have reviewed and trust, including
their build scripts and dependencies. A branch name alone does not establish
trust. Never run untrusted fork or PR code with this tool. The publisher uses
your authenticated GitHub CLI account with permission to read the repository
and write commit statuses.

```sh
# Dry run against HEAD or a specific local revision
SHA=$(git rev-parse HEAD)
python3.12 tools/verify_local.py
python3.12 tools/verify_local.py "$SHA"

# After pushing a trusted branch, verify again and publish successes
python3.12 tools/verify_local.py "$SHA" --publish --branch fix/example

# Verify and publish just the missing check
python3.12 tools/verify_local.py "$SHA" --job guard --publish --branch fix/example

# Prove every question template again
python3.12 tools/verify_local.py "$SHA" --cold
```

The default runs both jobs. Use `--job content` or `--job guard` to select one.
Without `--publish` the runner never calls the GitHub API. Content runs
`make setup` and `make -k check` with pytest JUnit output. Guard runs
`uv sync --locked` and `uv run apcy guard`.

`make check` runs the tests in 8 processes. Set `PYTEST_WORKERS` to change the
count, or to `1` for a serial run; the runner passes it on. A worker that is
killed, for instance when memory runs out, fails its test and the job. The
gates in `registry/gates.txt` run side by side. Their output is printed in file
order, every gate runs even after one fails, and a `wait` line there lets the
gates above it finish before a gate that writes what they read.

Each job ends with the seconds its commands and pytest took, and the gates print
their own times.

Two verifications may run at once for one user. A run starts once fewer than
`--slots` others are running (2 by default), counting all of them whatever
number each was started with. Each run has its own trees and temporary files,
and publishes to the commit it tested. The lock files are in
`~/.cache/apcy-verify`.

Each job starts in a fresh directory built directly from the resolved commit's
Git objects. The two jobs of one run share a synced Python environment and uv
cache, and the proved templates described below. Uncommitted changes, replacement objects, archive attributes
(`export-ignore` and `export-subst`) and checkout filters cannot change its
inputs. The runner checks object IDs and types, directory entries, file bytes
and modes before starting the job. Only directories and regular files with Git
mode `100644` or `100755` are supported. Symlinks, submodules, unsafe paths and
any mismatch stop verification before publication.

The temporary homes, source trees, environment and JUnit file are removed on
exit. Redirect stdout and stderr to retain the commit, commands, output and
exit codes. Tests inherit only PATH and, when set, PYTEST_WORKERS, plus a
temporary HOME and TMPDIR, the shared uv paths and the indicated pytest option. This keeps publisher environment credentials out of
the jobs. Code can still read files or processes under your account.

## Proved templates

Proving the question templates is most of the work of a cold check, so the
runner keeps each template's proved items in
`~/.cache/apcy-verify/templates` and hands the place to the jobs as
`APCY_TEMPLATE_CACHE`. A file's name is a digest of everything the proof read
or ran with: the template, the modules of `apcy` it imports, the schemas, the
program's drawings, `uv.lock`, and the interpreter and machine
(`_cache_key` in `tools/apcy/trainer/template.py`). A template that opens any
other file of the repository while it runs fails. A file is written whole and
moved into place, and one that is cut short or is not the result its name asks
for is proved again. Runs that fill the place take turns.

The whole bank is about 30 MB. A change to the engine or to `uv.lock` adds
another set. A run removes what none has read for 14 days, and the oldest
beyond 1 GiB.

`--cold` neither reads nor writes the place; deleting the directory empties it.
`make check`, hosted CI and release builds do not use it unless
`APCY_TEMPLATE_CACHE` is set for them: a fresh tree there starts with no proofs.
A template or module edited while a build runs is proved, but not kept.

Publication requires every selected job to pass. The default publishes both
successes only if both pass. A single-job run writes only that job's status.
Before each write the tool checks the named branch on
github.com/junepark678/ap-cybersecurity-prep against the full tested SHA.
GitHub's read and write are separate operations. If the branch
moves, a status can only land on the tested commit. A mismatch or API error
stops publication with a nonzero exit. An earlier successful write may remain.
No failure or pending status replaces another source's success.

## Who can satisfy the checks

Under the either-source policy, both `verified-content` and `verified-guard`
are required on the exact commit. Each can come from local verification or the
Core CI observer. For example, a local guard success can complement a hosted
content success on the same SHA.

GitHub lets a ruleset require one specific app or accept **any source** for
each check. Pinning GitHub Actions excludes the operator's GitHub CLI account.
Accepting both publishers requires trusting **every account, app and workflow
that can write commit statuses** in this repository. Any of them can supply
either context. The local status description identifies the intended source
but cannot enforce that restriction. Limit status write access accordingly.

Neither publisher verifies human approval. Enforce review separately. This
tool leaves repository rules, branch deletion and force-push protections, and
workflows unchanged.
