# Check a release bundle

Run **Actions → Release → Run workflow** on the commit to check. The
[workflow](../.github/workflows/release.yml) only runs on manual dispatch.
It has read access to repository contents and Actions runs. It uploads
verification artifacts and never publishes a release or changes approvals.

## Fixture rehearsal

Keep **mode** set to `fixture` and leave **desktop_run_id** empty. The job
uses the [pinned print environment](pdf.md) to render and check the seven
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

1. Use a reviewed commit on the repository's default branch. The repository
   variable `APCY_SWEEP_CANDIDATES` must hold the same tracker JSON used by
   the app sweep. It maps exactly `exam-1` through `exam-5` to five distinct
   64-character lowercase hexadecimal hashes. Never derive this input from
   the local build.
2. Find a completed, successful **Desktop** run from a push or manual dispatch
   on that branch at that exact commit. Copy its numeric run ID from
   `/actions/runs/<id>`. Enter it as **desktop_run_id** and select **final**.
   A different commit, fork, pull request, workflow or branch fails the check.
3. The job checks the workflow ID and path, repository IDs, commit and run
   result before downloading. It fetches three artifacts by exact name into
   separate directories under `$DESKTOP` and checks that the same attempt
   is still successful afterward. Missing or expired artifacts stop the job.

| Desktop artifact | Installer formats |
| --- | --- |
| `desktop-<sha>-Linux-x86_64` | deb and AppImage |
| `desktop-<sha>-macOS-universal` | dmg and the verified `Practice Exam.app.zip` |
| `desktop-<sha>-Windows-x86_64` | NSIS |

The desktop directories must include the original checksums, notices, native
inventories, scan reports and launch evidence. Each embedded catalogue must
match the five approved exam hashes. The release check verifies the supplied
files against those reports. Native extraction and installation run in Desktop.

The workflow renders `exam-1` through `exam-5` and the study collection,
then runs both commands with the tracker variable in their environment.

```bash
uv run apcy release build --proofs "$PROOFS" --final --desktop "$DESKTOP"
uv run apcy release check build/release.zip --proofs "$PROOFS" --final
```

The release commands enforce the final content, ledger, notice, installer
and archive checks. A successful Desktop run alone cannot clear those gates.
A failed final check never falls back to fixture mode.

## Read the evidence

Open the run's **Artifacts** section. The job attempts to upload
`release-evidence-<mode>-<sha>-<attempt>` even on failure. Start with
`release-check.log` for the build and check output and step outcomes.
For a print failure, inspect `render-check.log`, the available PDFs, reports
and 150 dpi page images in `proofs/`. For a failure before rendering, see
the failed step's Actions log. The separate `release-<mode>-<sha>-<attempt>`
artifact contains only `build/release.zip` and requires a successful check.
Both artifacts have a 14-day retention period.
