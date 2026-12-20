# Check a release bundle

## Fixture rehearsal

The optional [Release fixture workflow](../.github/workflows/release.yml)
runs on manual dispatch. The rehearsal uses the [pinned print environment](pdf.md) to render and check the seven
A4 PDFs for `fx-full` and all 136 study booklets. Each target gets a fresh
output mount. The resulting directories are `$PROOFS/fx-full/pdf` and
`$PROOFS/study/pdf`. Fixture mode needs no tracker variable or installers.
It repeats the seven fixture PDFs and their exam hash in each of five slots.
The manifest records `final: false` and lists 172 PDFs including the combined
answer key. The ZIP has 173 members including `MANIFEST.json` itself.

To reproduce the rehearsal, start in a clean disposable checkout on Linux
with Docker, uv 0.11.29, Python 3.12, the Node version in `app/.node-version`,
`qpdf` 11 or newer, `poppler-utils` and `prlimit` from `util-linux`. Use Bash
from the repository root.

```bash
set -euo pipefail
export UV_LOCKED=1
uv sync --locked
uv run apcy guard
node --test app/scripts/release-no-python.test.mjs
mkdir -p "$HOME/.cache"
work=$(mktemp -d "$HOME/.cache/apcy-release.XXXXXXXX")
export PROOFS="$work/proofs"
echo "$work"
MODE=fixture bash .github/release-render.sh 2>&1 | tee "$work/render-check.log"
uv run apcy release build --proofs "$PROOFS" 2>&1 | tee "$work/release-check.log"
uv run apcy release check build/release.zip --proofs "$PROOFS" 2>&1 | tee -a "$work/release-check.log"
git status --porcelain
```

Keep `build/release/`, `build/release.zip` and the original proofs together
for repeat checks. The checker compares the archive with the staged files
and reports the counts it verified. With `--proofs`, it also compares the
exam and study PDFs byte for byte with the qualified originals. Both commands
run the Node scanner on the ZIP, including each PDF's actions, decoded streams
and nested attachments. Git status should be empty. The clean-room
guard also inspects ignored files, including generated PDFs. Run it before
building and keep the proof tree outside the checkout. Remove the generated
release directory from the disposable checkout before running the guard again.

## Final mode

Run locally on Linux from a reviewed default-branch commit. Use the same
tracker JSON as the app sweep in `APCY_SWEEP_CANDIDATES`. It maps
`exam-1` through `exam-5` to five distinct lowercase SHA-256 values.
Take the hashes from the tracker.

Follow the [desktop packaging guide](../app/scripts/desktop-ci/README.md)
at that commit. Run the build and matrix, then produce the intake directory
with `tools/desktop-linux.sh evidence "$DESKTOP"`. The command checks the
sealed AppImage against APK ownership, notices, the locked Rust summary,
the native scanner and the Fedora release launch. The release checker requires the
embedded catalogue to match all five approved hashes. Export `PROOFS`
as in the fixture rehearsal and run the final checks:

```bash
MODE=final bash .github/release-render.sh
uv run apcy release build --proofs "$PROOFS" --final --desktop "$DESKTOP"
uv run apcy release check build/release.zip --proofs "$PROOFS" --final
```

The release commands enforce the final content, ledger, notice, installer
and archive checks.
A failed final check never falls back to fixture mode.

## Record a Linux release candidate

At the reviewed commit, keep the final ZIP, its sibling folder, the desktop
intake and the local logs together in a private directory. Use the following
fields in the JSON evidence manifest.

| Field | Value |
| --- | --- |
| `commit` | Full Git SHA tested by the local runs |
| `artifact_dir` | Absolute path to the kept directory |
| `pdf_target` | `"all"` |
| `tools` | Versions keyed by `Python`, `uv`, `Node`, `pnpm`, `Rust` and `Playwright`, plus `TeX image` and `Alpine image` with `sha256:<digest>` values |
| `runs` | Objects keyed by `content`, `guard`, `app`, `app-e2e`, `pdf`, `release`, `desktop-smoke` and `desktop-bundle` |

Each run has a single-line `command`, an `images` object mapping container names
to `sha256:<digest>` values (empty for a host run), a `counts` object mapping
result labels to nonnegative integers, a captured `exit_code` of zero and a
`log` path relative to `artifact_dir`. Include image digests for every
container run, including `pdf`, `release`, `desktop-smoke` and `desktop-bundle`.
A command that names a container tool such as `docker`, `podman`, `buildah` or
`apptainer` anywhere also needs digests, even as an argument or in quotes,
because the check fails closed. Only ASCII letters, digits, `.` and `-` join
a name, so `_docker` and `docker_` still count. Keep such names out of a host
run's command.
The check cannot see a launch inside a script, so those four runs need digests
whatever their command says.
The `pdf` digests must include the `TeX image` value. The content and guard rows
carry the `verified-content` and `verified-guard` context names from local verification.

```bash
uv run apcy release candidate --bundle "$ARTIFACTS/release.zip" \
  --desktop "$ARTIFACTS/desktop" --evidence "$ARTIFACTS/evidence.json"
uv run apcy release candidate --check
uv run apcy release candidate --check --bundle "$ARTIFACTS/release.zip" --appimage "$APPIMAGE"
```

Set `APCY_SWEEP_CANDIDATES` or pass the same tracker JSON with `--candidates`.
The writer checks the exam hashes and latest batch ledger round, inspects both
artifact file lists (using Node and `unsquashfs` for the AppImage), and writes
`release/CANDIDATE.md`. The sibling file list digest is the SHA-256 of the ZIP's
verified `MANIFEST.json`. Check mode uses the ledger at the recorded commit and
allows later changes under `reviews/` and `audits/` and to `release/CANDIDATE.md`,
because review records and the read-only audits of the candidate land after it. Both modes
reject untracked product paths. Repository ignore rules exempt generated
outputs. Every source in the study inventory must be tracked at the candidate
commit, even if an ignore rule covers its path. With `--bundle`, check mode
verifies every ZIP member against the manifest and checks the packaged AppImage,
notices, inventory and verification report against the record. With `--appimage`,
it verifies the standalone file using that same AppImage digest.

## Read the evidence

Open the run's **Artifacts** section. The job attempts to upload
`release-evidence-fixture-<sha>-<attempt>` even on failure. Start with
`release-check.log` for the build and check output and step outcomes.
For a print failure, inspect `render-check.log`, the available PDFs, reports
and 150 dpi page images in `proofs/`. For a failure before rendering, see
the failed step's Actions log. The separate `release-fixture-<sha>-<attempt>`
artifact contains only `build/release.zip` and requires a successful check.
Both artifacts have a 14-day retention period.
