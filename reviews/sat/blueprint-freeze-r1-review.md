# SAT blueprint freeze — independent review of revision 1

Review date: 2026-12-21

- Repository: junepark678/ap-cybersecurity-prep
- Pull request: #441, part B of #367
- Reviewed head: 36f77c1daea6c27edd7a422f6b276bc2fdd099ba
- Reviewer: gpt-6.3-astra, OpenAI family
- Role: independent code and regression reviewer
- Author: Claude Sonnet 5.5, Anthropic family
- Verdict: APPROVED

The reviewer and author belong to different model families.

I approve the five revision-1 SAT blueprint manifests, their computed
freeze evidence and the freeze writer at the reviewed head. R15 is
resolved. No blocking findings remain within the agreed review scope.

## Scope

This review covers the five SAT manifests, their machine-recomputable
freeze evidence, the freeze writer, its validation and rollback behavior,
the registered gate and associated regression tests.

The plan contains 147 reserved slots per form, comprising 81 Reading and
Writing slots and 66 Math slots. Each of the four paths presents 98 items
including its designated unscored slots.

No authored passages, questions, choices or keys were reviewed.
The evidence records zero authored content, zero independent solves and
the screening status `no-content`. This review grants no authored-content
clearance.

## Review history

### Round 1 — 27d103d4 — CHANGES

Independent recomputation agreed with all five generator outputs and
Appendix B digests, all 735 slot hashes, all 20 path inventories and all
five blueprint hashes. The twin comparison matched 245 positions, with
175 strictly harder positions. Three deliberate gate tamperings were
rejected. All five legacy exam hashes were unchanged.

| ID | Finding | Disposition |
|---|---|---|
| R1 | A bad final destination could leave a partially frozen batch. | Preflight, staging and rollback added. Ordinary failure cases pass. Related publication findings were tracked separately. |
| R2 | Impossible calendar dates were accepted. | Resolved through strict calendar validation. |
| R3 | Serialized YAML could differ from the validated record. | Resolved through whole-string validation and serialization round-trip comparison. |
| R4 | Malformed, empty or null existing evidence could escape validation or be overwritten. | Existing evidence validation added. The separate timestamp-loader case is R11. |
| R5 | Unresolved findings prevented a later revision from freezing. | Resolved by carrying open and disputed findings forward. |
| R6 | Tests required placeholder reviewer metadata and empty findings. | Resolved by separating computed evidence from review metadata and findings. |

### Round 2 — a5e83469 — CHANGES

Independent recomputation again matched all 735 slot hashes, 20 path
inventories and five blueprint hashes. R2, R5 and R6 were confirmed
resolved. The remaining publication problems led to a restructuring of
locking, staging and restoration.

| ID | Finding | Disposition |
|---|---|---|
| R7 | A stale staging symlink could redirect a write. | Resolved through exclusive, owned staging. |
| R8 | Concurrent freezes could interleave replacements and leave four files after a reported success. | Resolved through an exclusive nonblocking lock spanning planning, publication and cleanup. |
| R9 | Failed staging could leave partial files or raise during cleanup. | Resolved through ownership tracking and individual cleanup diagnostics. The separate missing-directory regression was resolved in R15. |
| R10 | U+2028 and U+2029 passed one-line metadata validation. | Resolved on the freeze and evidence-checking paths. |
| R11 | A malformed explicit YAML timestamp escaped the loader. | Transferred to the shared loader work in #439 and PR #444. No independent closure claimed here. |

### Round 3 — 49ceec32 — CHANGES

R7–R10 passed reinspection. Separate processes respected the lock and
process termination released it. The review exercised 112 individual
failure injections and 17 secondary rollback and cleanup failures.
The frozen trees were unchanged.

| ID | Finding | Disposition |
|---|---|---|
| R12 | A symlinked form directory could cause two reported publications to share a destination. | Resolved through directory handles, no-follow opens, identity checks and directory-relative publication. |

### Round 4 — 572061b9 — CHANGES

The original R12 reproduction and variants involving missing symlink
targets, linked roots, non-directory components, hard-linked destinations,
simulated directory identity collisions and directory swaps passed.
A fresh freeze produced five distinct files matching the committed
evidence byte for byte.

| ID | Finding | Disposition |
|---|---|---|
| R13 | Failure to open a newly created directory left it behind during rollback. | The original permission and I/O failures were resolved at e16f10f8. The missing-directory variant was resolved in R15. |
| R14 | The drafting rules and docstrings incorrectly specified five distinct identities. | Resolved. The wording now requires distinct identities without fixing their count. |

### Round 5 — e16f10f8 — CHANGES

The convergence review covered R13, R14 and regressions in the affected
publication behavior.

The reviewer reproduced the original `umask 0777` failure as an
unprivileged user. The round-5 head removed every created directory.
The parent implementation at 62190509 also removed them, while 572061b9
left `sat-1` behind.

Independent fault injection covered each of the five form positions.

- A directory open returning an I/O error after creation.
- A partial staging write followed by an I/O error.
- Failure at each replacement during a first freeze.
- Failure while closing a created directory during rollback.
- Failure of an individual directory removal during rollback.
- Open failures with a mixture of existing and newly created directories.
- Replacement failure during a later revision with existing evidence.

Ordinary failures removed all newly created directories and staging
files. A failing directory removal was reported individually and did
not prevent removal of the other directories. Existing directories and
their contents were retained. A later-revision rollback restored the
original bytes and file modes at every replacement position.

Retries after these injected failures produced five distinct evidence
files matching the committed bytes. The restrictive-umask case required
restoration of the lock's permissions before retry.

A separate CLI process respected the exclusive lock. Both the freeze
and check commands rejected U+2028 and U+2029 in reviewer metadata.

#### R15 — Blocker, resolved in round 6 — Missing directory after creation bypassed rollback

At e16f10f8, publication ignored the return value of `open_form` in
`tools/apcy/sat_freeze.py` at line 362. That function returns `None`
when the directory is absent. Staging then accessed the missing
descriptor at line 277, raising an uncaught `KeyError`.

Removing `sat-2` immediately after its successful creation and before
its directory open left four newly created directories and an owned
staging file in `sat-1`. The subsequent retry succeeded but left that
abandoned staging file behind.

All five form positions reproduced the exception. The implementation at
62190509 returned a diagnostic and left only the persistent lock. Both
572061b9 and e16f10f8 exhibited the regression.

Round 5 requested a non-null result from `open_form` immediately after
directory creation, a `FreezeError` if the directory disappeared and
treatment of an already absent directory as cleaned during rollback.
An in-memory trial passed all five positions, including clean retries
and byte equality checks.

#### R16 — Follow-up for #370 — Restrictive lock permissions

A first freeze under `umask 0777` creates `.freeze.lock` with mode
`000`. Restoring the original umask alone does not allow a retry.
The existing regression test repairs the permissions before retrying.

This behavior also occurs at 62190509 and 572061b9. It is a pre-existing
lock-permission issue. Document recovery or ensure a newly created
persistent lock remains writable by its owner while preserving the
identity of existing locks.

### Round 6 — 36f77c1d — APPROVED

The final convergence review covered R15 and regressions caused by its
correction. R16 was rechecked as an existing follow-up for #370.

The correction in f2aaf60c checks the result of `open_form` immediately
after directory creation in `publish`. A missing directory raises
`FreezeError` before staging begins. Rollback accepts `FileNotFoundError`
from directory removal as an already completed cleanup. Other directory
removal errors still receive individual diagnostics, and cleanup of the
remaining directories continues.

The planning path retains its original treatment of an absent directory.
The writer changes since round 5 are confined to these publication and
rollback checks.

#### Independent R15 reproduction

The reviewer intercepted the directory open in a separate Python process
and removed the newly created directory immediately before the real
`os.open` call. This exercised the actual missing-directory result from
the filesystem independently of the committed test's `mkdir` hook.

Each of `sat-1` through `sat-5` was tested separately.

| Removed directory | Exit | Cleanup | Retry |
|---|---|---|---|
| sat-1 | 1 | Lock only | Passed |
| sat-2 | 1 | Lock only | Passed |
| sat-3 | 1 | Lock only | Passed |
| sat-4 | 1 | Lock only | Passed |
| sat-5 | 1 | Lock only | Passed |

All five failures identified the affected form with the diagnostic
`disappeared after creation`, reported `every file restored` and
produced no traceback. Only `.freeze.lock` remained in each review root.

Every clean retry succeeded without staging leftovers. Direct comparison
of the resulting files against the committed evidence confirmed byte
equality for each form. Each retry produced five distinct device/inode
identities and five distinct file contents.

As a negative control, the reviewer loaded the round-4 writer from
572061b9 in memory and ran the five new committed regression cases.
All five failed with the corresponding `KeyError` at line 277.
The same five cases passed with the reviewed writer.

R15 is resolved.

#### Regression checks

Independent fault injection also exercised the following cases.

- Opening `sat-2` or `sat-5` failed with an I/O error after creation.
- A staging write in `sat-3` wrote 17 bytes and then failed.
- The first or last replacement failed during an initial freeze.
- `sat-5` disappeared after creation and removal of `sat-3` failed
  independently during rollback.
- `sat-2`, `sat-4` or `sat-5` disappeared with existing `sat-1` and
  `sat-3` directories containing marker files.

Ordinary failures removed every created directory and staging file.
The combined rollback failure reported the unsuccessful removal of
`sat-3` and removed the other created directories. It did not claim
that every file had been restored. The mixed-directory cases preserved
the existing directories, marker contents and filesystem identities.

Retries after clearing the injected conditions produced five distinct
files matching the committed evidence byte for byte.

The unprivileged `umask 0777` case again left a mode-`000` lock. A retry
with the ordinary umask failed to open that lock. Restoring owner access
to the same lock allowed a successful retry. R16 is unchanged and
remains assigned to #370.

No new findings arose within the round-6 convergence scope.

## Verification at the reviewed head

| Check | Result |
|---|---|
| Freeze, manifests, SAT CLI, blueprint, fixture and contract tests | 514 passed |
| Freeze tests included in the targeted suite | 69 passed |
| Independent R15 reproduction | All five positions passed, including clean retries and byte comparisons |
| R15 negative control with the round-4 writer | All five reproduced the expected `KeyError` |
| Selected publication and rollback fault injections | Passed |
| Mixed existing and newly created directory cases | Three passed |
| Restrictive-umask reproduction | R16 confirmed unchanged, follow-up #370 |
| `uv run ruff check .` | Passed |
| `uv run apcy guard` | Passed |
| `uv run apcy blueprint sat check --root blueprints/sat --reviews reviews/sat` | Passed for five forms |
| `uv run python tests/sat_fixture_gen.py --check` | Passed |
| `git diff --check origin/main...HEAD` | Passed |
| `git diff --exit-code a5e83469 HEAD -- blueprints/sat reviews/sat` | No differences |
| `git merge-tree --write-tree origin/main HEAD` | Clean against e46a741b |

The remote main branch and local `origin/main` both resolved to
e46a741b34ed54b67ec90c772046cdaacf055b45 during verification.

GitHub reported that the app, app-e2e, content, dupes and guard jobs
could not start because of account billing or spending limits. These
jobs supplied no executed verification results. The sweep and pdf jobs
were skipped.

## Limitations and remaining work

The review used an isolated detached worktree on Linux x86-64.
Directory identity collisions in the earlier review were simulated.
No actual bind mounts were created. The review did not establish crash
durability under power loss or exercise the complete release verification
workflow. `tools/verify_local.py` was not run.

Round 6 reran the targeted suites and focused fault injections. The
earlier full pytest result excluding `tests/test_verify_local.py`
belongs to round 5 and is not claimed for the reviewed head.

The changed files introduce no application runtime dependency, online
asset requirement, Desmos integration, symbolic algebra or official
score claim. Existing offline operation, Linux AppImage support,
skippable practice breaks and study and release guardrails remain
outside the changed implementation. Application packaging and runtime
behavior were not independently exercised in this review.

The blueprint gate checks the available planning evidence. Authored
item provenance, independent solves, cross-form screening and assembled
form evidence remain the responsibility of the drafting and assembly
work in #368–#370.

R15 is closed. R16 remains a nonblocking follow-up for #370. R11 remains
assigned to the shared YAML loader work.

The revision-1 blueprint freeze and its writer are approved at
36f77c1daea6c27edd7a422f6b276bc2fdd099ba.

This review grants no authored-content clearance.
