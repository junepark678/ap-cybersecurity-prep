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

## Read the evidence

Open the run's **Artifacts** section. The job attempts to upload
`release-evidence-fixture-<sha>-<attempt>` even on failure. Start with
`release-check.log` for the build and check output and step outcomes.
For a print failure, inspect `render-check.log`, the available PDFs, reports
and 150 dpi page images in `proofs/`. For a failure before rendering, see
the failed step's Actions log. The separate `release-fixture-<sha>-<attempt>`
artifact contains only `build/release.zip` and requires a successful check.
Both artifacts have a 14-day retention period.
