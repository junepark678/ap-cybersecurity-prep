# Offline integrated candidate

The product revision for #410 through #415 is `7ef8eb5399d71746cd1a052c64b32c868e9567c5`. All paths below are relative to this revision or to the external proof root `$OUT`. The verification records and independent audit reports were added afterwards. Generated packages, answer exports, browser artifacts, images, and PDFs stay outside the repository.

## Build and identity

Two clean exports produced identical bytes for all 320 browser assets and the catalogue manifest. The catalogue offers Cybersecurity 1–5, Calculus BC 1–5, and Reading, Writing and Math 1–5, in that order. Each program displays its five forms. There are 20 BC modules and 30 SAT modules. The build excludes the AB compatibility profile and synthetic fixtures. Each versioned module has a separate answer file. Only the SAT first modules carry route keys.

| Input or artifact | SHA-256 |
|---|---|
| BC bank, reconstructed against the batch pin | `c635879ae96bc1dbc720c2bcab428eaba13b20b3327f117497ebb3c5f3fffa03` |
| SAT [batch inventory](../../reviews/sat/batch/manifest.json) | `4cc4e1d956cbf08cdef74f50a08e5ecd958119833e3d552c67deed9f17b26ae0` |
| Both `candidate.json` files | `9daa343cf97851f3c3aa348672b3762a65ef8463cb57a4b670b8664cc3747c7d` |
| Both `stable.sha256` print inventories | `789fd2fc871e11f662037f345dcda5f1661ab42af1571f45dfb15fdaddd9ef7c` |
| Kept desktop input checksum list | `05b078598ff9e56e63954a731e3ac68d45aed50d63b4425683a66593b6d32444` |

The [five compatibility pins](../../tests/fixtures/legacy-package-hashes.json) identify the legacy compilations. Rebuilding the reviewed BC and SAT manifests checks provenance, item and slot hashes, review records and proof inventories before plan staging. The release builder checks the semantic plan hashes, catalogue order and file digests. Negative cases cover missing assets, extra forms, stale review evidence, a retitled plan with a refreshed manifest digest, and partial output on staging failure. See the [notice inventory](integrated-notices.md) for fonts, offline tools and third-party sources.

## Reproduction

The host ran Gentoo Linux x86-64, Python 3.12, uv 0.11.29, Node 26.15.0, pnpm 12.29.0 and Podman 6.2.0. Use the locked dependencies with populated local caches, TeX and browser images, Poppler, MuPDF, and the [kept desktop inputs](../../app/README.md#desktop-builds). The local PDF image `localhost/apcy-pdf` was `eedff7d4ff3fdb9eea08d5e34d59a93c901f8b19a83e25f64a904711552b53fb`. The Playwright image `localhost/apcy-rc1-e2e:1` was `cc16c5a2b3175d87a7ee4c6eadd679788028bdafcdc495cc2b9aa9f0f07e2d93`. These identifiers select locally retained images. The runners disable container networking.

Use Bash in a clean checkout of the product revision. Set `OUT` to a new absolute directory outside the checkout. Run from the repository root unless the command changes directories.

```bash
set -euo pipefail
rev=7ef8eb5399d71746cd1a052c64b32c868e9567c5
test "$(git rev-parse HEAD)" = "$rev"
test -z "$(git status --porcelain=v1 --untracked-files=all)"
mkdir -p "$OUT"
for copy in M N; do
  source_dir="$OUT/paper-$copy-src"
  mkdir "$source_dir"
  git archive "$rev" | tar xf - -C "$source_dir"
  (cd "$source_dir" && uv sync --locked --offline &&
    bash tools/print-candidate.sh "$OUT/paper-$copy")
  bash tools/build-candidate.sh "$OUT/final-$copy" "$OUT/paper-$copy" "$rev"
done
cmp "$OUT"/paper-{M,N}/stable.sha256
cmp "$OUT"/final-{M,N}/candidate.json
diff -qr "$OUT"/final-{M,N}/dist
python3 tools/verify_papers.py "$OUT/paper-M"
for suite in sweep bc-pilot sat-pilot; do
  bash tools/run-sittings.sh "$OUT/final-M" "$suite"
done
(cd "$OUT/final-M/src/app" &&
  node scripts/integrated-results.mjs "$OUT/final-M") > "$OUT/aggregate-M.json"
```

The aggregator checks the raw Playwright JSON against each suite's `run.json`, the revision and the actual inventory digest. It requires a single passing attempt in every case. It regenerates the legacy plan and tally, reconciles screenshots and break paths, reads all BC score, recovery and timing attachments, and compares the SAT snapshots to the YAML-based route ledger. Use a new output root for a rerun. Run `node --test scripts/integrated-results.test.mjs` from the prepared app directory for deliberately broken cases, including a rehearsal, an empty question list, a 999-point legacy tally, an incorrect SAT snapshot identity, and missing timed locks.

For Linux, provision the cache and inputs using the desktop guide. The original checkout needs the same reviewed A4 page inventories that the clean web builds used.

```bash
uv sync --offline --locked
for n in {1..5}; do
  mkdir -p "build/exam-$n/pdf"
  cp "$OUT/paper-M/exam-$n/pdf-a4/"{pages.json,key.csv} "build/exam-$n/pdf/"
done
tools/desktop-linux.sh release
HOSTS='ubuntu2204 fedora45' CONTENTS=release tools/desktop-linux.sh matrix
tools/desktop-linux.sh evidence "$OUT/live-desktop-R7"
APCY_DESKTOP_TEST_CACHE="$APCY_DESKTOP_CACHE" uv run --locked --offline pytest -q tests/test_release_desktop.py
diff -qr "$APCY_DESKTOP_CACHE/web/dist-release" "$OUT/final-M/dist"
for program in legacy bc sat; do
  suspend=0
  if [[ $program == sat ]]; then suspend=1; fi
  PROFILE="$program" TIMED=0 APCY_SUSPEND="$suspend" bash app/desktop-smoke/integrated.sh \
    "$OUT/final-M/test-plan" "$OUT/final-M/native"
done
```

## Paper evidence

Each complete print run covers the 15 exams and three study sets. The stable inventory includes 1,462 files, of which 866 are PDFs. The 36 paper and study render reports cover 3,827 pages and 8,089 checks. TeX logs include environment and timing information. The runner lists these separately and compares the remaining proof hashes. For SAT study, the combined guide and drill inventory in `reviews/sat/study/drills/print.sha256` covers the current output. The earlier guide-only inventory describes an earlier build.

- The print checker reconciles 110 sheet groups across A4 and Letter. It checks the sequence of booklet items and answer rows, including the three columns on each legacy answer sheet. Tests reject a missing sheet, a title without questions, swapped rows, one stacked column and extra answer cells.
- For each SAT form and size, compare the review and routing headings from `pdftotext -layout` with the ordered blueprint slots and the scored keys in `source/keys`. All 675 scored keys and 60 unscored practice labels matched in both sizes. All 20 printed routing guides used the expected upper threshold of 15 in reading and writing or 12 in math and the correct alternative branch. All 1,154 SAT form page entries mapped to the expected document and page.
- Both sizes reproduced the 210 BC multiple-choice keys and 300 legacy keys. The BC written question labels, legacy references, sheet rows and 709 page-map entries were checked for document presence and page range. Rubric scoring and editorial correctness rely on the prior bank reviews. PDF extraction alone cannot assess legibility.
- The layout checks ran against both final paper sizes. Across 130 answer sheets and written response booklets, all 474 pages were rasterized with `pdftoppm -r 300 -gray`. Treating values through 245 as ink, the smallest ink-to-edge distance was 12.02 mm. No page crossed the 1 mm warning boundary. This is a digital margin measurement. Individual printers have their own margins.

The visual check used 300 dpi renders. To identify the widest placements, inspect the question page resources and streams with `mutool show` and multiply each vector Form XObject's bounding-box width by its placement scale. Each paper size had 20 legacy, 45 BC and 84 SAT placements. Text density used the non-whitespace character count per page from `pdftotext -layout`.

| Program | Widest figure location, A4 and Letter | Densest text location, A4 and Letter |
|---|---|---|
| Cybersecurity | Exam 5 Section I, pp. 1 and 2 | Log indicators, p. 3 in both |
| Calculus BC | BC-1 FRQ-B booklet, p. 2 in both | BC-1 FRQ-B review, pp. 5 and 3 |
| Reading, Writing and Math | SAT-3 lower second math booklet, p. 2 in both | SAT-2 upper second reading review, pp. 6 and 7 |

### Visual review and repeatability

We compared every file in this print inventory with the one at
`81f5369f`. Only 19 files changed, all under BC-1. The only changed
PDFs were the FRQ-B booklet and review in both sizes. All 66 BC-1 files
matched the separate build used for the [Euler and series page review](../../reviews/calculus-bc/bc-1/euler-print.md).
The longest text and widest figure checks used the locations above.
The Log indicators table continues normally onto page 4.

The 110 unchanged answer sheets covered 230 pages including continuations.
Reviewers inspected the page boundaries at 300 dpi across the five sets.
A first Form 3 pass counted files only. The second covered all 46 pages.
We repeated the Form 4 check on all 46 pages after the first report
counted 44. A Form 2 report flagged missing answer areas on the last
three reading questions in both sizes. Fresh raster checks showed all
four circles at each of those 18 positions. The full check counted
6,920 choice circles and 160 numeric-entry rules, checked 60 written
response references and included all ten Cybersecurity sheets.
Use `pdftotext -bbox` to locate each item and
`pdftoppm -r 300 -gray -singlefile -f PAGE -l PAGE` for the corresponding
page. Check the answer marks on the item line and the first and last
entries on each page against the module order.

Additional samples covered SAT routing, the revised question pages and
their solutions. No unresolved clipping or collisions were found in the
sample. Other pages received automated checks. No physical print run
was performed.

A [fresh inspection](../../audits/acceptance/me2-412-bc.md) covered all
22 pages of the four changed BC PDFs at 300 dpi. All 66 stable BC-1
files matched the accepted inventory. The [notice review](../../audits/acceptance/me2-412-notices.md)
checked both asset trees, the 281 embedded hashes and all 44 relative
README links.

## Browser evidence

The three complete Playwright reports were accepted by the aggregate verifier. Each has zero skips, retries, unexpected outcomes and flaky results. Times are wall seconds per suite with two workers. Digests cover the original reports, which include timing and attempt data that change across runs.

| Report under `final-M/` | Cases passed | Wall seconds | SHA-256 of `results.json` |
|---|---:|---:|---|
| `sweep/` | 30 | 247.35 | `05633bedafe0efb5f65c891e45bc629c4bd8532a7e7bb6d4f3734faf1837311d` |
| `bc-pilot/` | 22 | 154.88 | `8c167f329e88af0f0869a9ee0d82fa4b87af1d975f85514b4ea5c3ddf52dbe19` |
| `sat-pilot/` | 63 | 253.36 | `9bd9af5fd1c1061fec7258cc05c026ced254cb8dfa158828075d66b480b307a4` |

- Chromium and WebKit ran Cybersecurity 1–5 at 1920×1080 and 1366×768 and a timed sitting of each. Forms 1, 3 and 5 skipped the break, and 2 and 4 resumed from it. The independent raw counts were 18, 18, 16, 14 and 12 out of 60. The verifier reconciled 1,610 screenshots with the expected prompts and scoring screens.
- Both engines ran all five BC forms through 42 keyed questions and six written responses, including partial credit and recalculation. The suite checked for premature answer loads up to the final confirmation in every section. Simulated clocks covered the 62, 38, 30 and 60 minute sections, the 10 minute break, reload and expiry with the calculator open. Each engine also checked BC-1 backup recovery.
- Chromium over local HTTP and file URLs and WebKit over local HTTP covered all four combinations of lower and upper second modules on each SAT form. All 60 sittings presented and reviewed 98 items apiece. The union covered all 735 IDs. For each `*-pilot-evidence` attachment, the last `questions/` request preceded the first `answers/` request. The unique module filenames in each set matched and only the two first-module route keys loaded. This request-order observation complements the snapshot checks. Three additional SAT-1 runs exercised math reference, regression, calculator modes and numeric entry.
- The first form of each program included malformed import rejection with saved state preserved and valid export recovery into a fresh browser context. The integrated checks used accessible names, keyboard interaction, focus, timer and result text, and a 640×384 CSS viewport for the 200% layout check. Zoom was sampled on question screens. Live assistive technology and arbitrary operating-system magnification were outside this automated run.

The separate BC-1 qualification fixture passed its four full-sitting and clock cases. Repeating the full sittings with `APCY_BC_NEGATIVE_SEED=1` made both browsers fail on the deliberate 12/42 expectation against 11/42. Use [the pilot procedure](../../app/e2e/BC-PILOT.md) without `APCY_INTEGRATED` for this control. The production sweep uses the accepted forms and its own frozen answers.

### Failure checks

On a disposable copy of the candidate and results we changed, one at
a time, the first SAT result status to `failed`, the first BC retry
counter to 1, the first SAT attachment array to `[]`, and the bundle
by appending a newline to `dist/app.js`. The verifier exited 1 and
printed no summary for each change. It reported a failed attempt, a
retry, missing evidence or a different bundle, respectively. After
each trial we restored the original bytes. The unmodified copy passed
again with the same 30, 22 and 63 case counts.

## Linux evidence

The release AppImage SHA-256 was `e43fc81f0c24bc00eeef07431a48493f5a5c316c36915bc2c970834d56c49010`. The desktop asset tree matched all 320 browser assets. The evidence step completed for a clean checkout and the intake suite passed 90 tests with the real cache. The saved package is under `live-desktop-R7/desktop-$rev-Linux-x86_64/`. Check its `SHA256SUMS` and inspect the build, inventory, embedded assets, page and matrix records under `evidence/`.

| Launch environment | Checks passed | Window ms | Painted ms | RSS MiB |
|---|---:|---:|---:|---:|
| Ubuntu 22.04 | 24/24 | 1,225 | 1,565 | 467 |
| Fedora 45 | 24/24 | 1,076 | 1,473 | 466 |

The evidence package retains the final Fedora matrix record.
The two measurements above use the per-distribution JSON files under
the directory in `$APCY_DESKTOP_CACHE/matrix/latest`. Each had 24
successful checks and the same AppImage digest as the evidence
package. The embedded check covers 281 asset hashes. Separately, a
recursive comparison covered the entire 320-file release web tree.

Each driver wrote `native.json`, `release-identity.txt`, `resource-scope.txt` and `resource-usage.txt` under `final-M/native/native-<profile>-*`. Elapsed seconds cover the D-Bus session. The cgroup peak includes extraction and Xvfb in the offline container. These measurements describe this host and workload.

| Sitting | Result | Elapsed seconds | Peak bytes |
|---|---|---:|---:|
| `legacy`, exam-1 | Passed, 18/60 before and after restore | 8.204 | 1,118,687,232 |
| `bc`, bc-1 | Passed, 11/42 keyed and 27/54 rubric, 38.1% | 10.788 | 924,061,696 |
| `sat`, sat-1 lower-lower | Passed, 36/90 scored, 98 prompts and reviews | 21.684 | 879,308,800 |

The native legacy driver checked the actual download, rejected a malformed import and restored the export through the Home file input using a DOM file. The OS file chooser was skipped. BC verified calculator availability by section and persistence before and after marking. SAT paused and resumed the container for three seconds, verified the same deadline and recovered the saved attempt. Full-machine sleep was outside this test. The native runs used early endings or untimed practice. Browser clocks exercised expiry. Written responses and rubric judgments are deterministic test inputs. These scores make no prediction about student performance.


The first desktop invocation stopped on a local Podman database lock
before packaging. We restarted after the lock cleared. No evidence
from the failed invocation counted. The SHA-256 of the successful
desktop `SHA256SUMS` is `64523eb86fc73125f37f81aa25c5c343f496a83ddf6b8645fc6c2fb7a81ff9f3`.

## Regression results

The [replay commands](integrated-regressions.md) use the product revision
and a fresh output root. Results in this section are separate from the
115 production cases. Some tests run in more than one suite.

| Suite | Outcome | Coverage and exclusions |
|---|---|---|
| App | Passed | Keymap, generation, lint, type check, development build, desktop configuration and runtime inventory |
| Node | 20 + 346 + 24 passed | Release content, candidate and results, desktop unit tests and CI checks |
| Vitest | 4,076 passed in 155 files | Two optional baseline writers skipped. One open plot test for `cos(1/x)` at particular widths |
| Development Playwright | 2,050 passed, 36 skipped | See the separate runs below |
| Pilot | 4 passed, 2 expected failures | The extra runs tested the intentionally wrong score in both browsers |
| Print fixtures and study | 234 passed in the pinned image | Includes the study proof checks. The host archive environment test ran separately and passed |
| BC and related validators | 1,371 passed | Includes the ledger, model lines, math comparisons and staging |

The development suite skips 14 isolation cases and 12 BC path cases that
need their own configuration. All 21 isolation cases and all 12 BC paths
passed in those configurations. Two opt-in checks failed as intended with
the seeded error in each HTTP project. Eight browser placeholders require
the Tauri navigation guard. They remain skipped in Playwright.

A separate [development shell run](integrated-regressions.md#tauri-development-smoke)
passed all 47 checks on Fedora 45 in 122.394 seconds with zero skips,
failures or gaps. It covered all four blob cases by link, script and drop.
The development image SHA-256 was
`129dd06a6a190c168dc93d2ee003cc051d8162e4f042fcf27874cc1f03f90fcb`.
The release image has its own checks above.

The [first ledger review](../../audits/acceptance/recheck-me2/ledger-sol.md)
identified an elapsed-time mismatch and a fixture that failed too early.
The [second review](../../audits/acceptance/recheck-me2/ledger-recheck-sol.md)
confirmed both fixes and found one incomplete test setup. The product
revision adds the sibling evidence to that fixture. The test now reaches
the drafted-slot rejection. Reproduce the BC run from a synced checkout.

```bash
.venv/bin/pytest -q tests/test_bc*.py tests/test_review_model_lines.py \
  tests/test_dupes_math.py tests/test_stage_plans.py
```

The first repository check at the product revision found two missing
ledger field descriptions in [the contracts](../contracts.md).
The documentation correction passed all 103 contract tests. Separate
runs of `uv run --locked --offline python -m apcy.gates` and
`uv run --locked --offline apcy guard` also passed. The required
[repository verification](../local-verification.md) runs again on the
commit containing these records. Require successful `verified-content`
and `verified-guard` statuses on the pull request before merging.

## What changed after comparison

The [initial reports](../../audits/acceptance/initial-me2/) describe the
holds at `537e86a3`. The [second review](../../audits/acceptance/recheck-me2/)
covers `81f5369f` and the separate series revision. Reviewers examined
frozen builds. Separate clean sessions implemented the corrections.

- [#516](https://github.com/junepark678/ap-cybersecurity-prep/issues/516)
  changed the BC series investigation and retained the nine point IDs.
  The new decisions require coefficient filtering, simultaneous
  convergence and a strict interval bound. The first retest exposed
  disagreement on an Euler question. The [BC report](../../reviews/calculus-bc/batch/bank.md)
  records the rejected sitting, including the supplemental return,
  the two revised prompts and the preserved prior decision. At
  `1d981393`, both fresh independent returns were sealed before separate
  scoring. Each earned 42/42 and 54/54. A new ledger check compares all
  130 imported responses and their times with the sealed files and all
  108 point judgments with the scorer's record. The two solver lines
  share a provider under the [limited retest policy](../drafting/review-model-lines.md#bc-1-series-replacement).
  Their errors may be correlated.
- [#517](https://github.com/junepark678/ap-cybersecurity-prep/issues/517)
  covered all 405 reading and writing directions and the notes openings.
  The [SAT review](../../reviews/sat/batch/all-forms.md) records the
  renewed student-only sittings, revised comparisons and prior dissent.
  The reassessment also changed one math calculation after the reviewers
  found a shared intermediate result. The current screen resolves
  10,322 matches across 269,745 pairs. The six earlier SAT-1 Math
  returns were unavailable as separate files. The reviewers checked
  their retained bindings and preserved evidence. The review times
  describe model runs and do not establish human pacing.
- [#518](https://github.com/junepark678/ap-cybersecurity-prep/issues/518)
  replaced the calculator visibility icon. The [asset notes](../../app/src/assets/own/README.md)
  record its origin. The first BC timed capture also showed blank
  expressions. The font-ready check reproduced the four choices and
  formula in Chromium and WebKit. A capture during loading is possible.
  The cause of the original frame remains uncertain.
