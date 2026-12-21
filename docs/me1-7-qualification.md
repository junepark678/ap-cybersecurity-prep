# ME1.7 offline calculator qualification

**Overall result: Fail.** Both file browsers pass the pinned corpora and the interaction matrix. The AppImage passes offline smoke. The expanded multiple-root probes produce false graph breaks, and the integrated release-mode bundle exceeds ADR 0004’s budget. [Issue #351](https://github.com/junepark678/ap-cybersecurity-prep/issues/351)

Base and tested app revision `dad55fa513f9e1947e0f70727e0c186cc8a6010e`. The qualification build’s `app.js` SHA-256 is `969086d928791ac372c9fa6e61545f436f001f227f5f809a82f9f1439aa6f540`. Its development-only corpus bundle SHA-256 is `cee814a2da4e4af2dd6be18569378926506afe9ec26fcc25080d334df4c9a490`.

The standalone input is `gallery-calculator.html?policy=graphing`, using lab attempt A. The timed input is `cyber/1/fx-calc` at Standard timing, ten minutes per part. The plan SHA-256 is `a4e2b48295ab0af5cb97b47865c1c6ede9724e65a4cc238ac12c77847cb8e43e` and its manifest SHA-256 is `6359424a84b64d4ecee8d0a07ff1c3338c8bb8c52c82f8fca4ca605810a11`. The compiled fixture matches a fresh compile. The part sequence is `m1` scientific/keep, `m2` switchable/keep, `m3` off/clear, `m4` graphing/keep, and `m5` graphing/clear. The graphing corpus and interaction run switches `m2` to graphing after evaluating a scientific expression in `m1`.

The browser harness opts into the qualification build and a dedicated Playwright configuration. The eight-test `@file` CI project retains its existing cap. Both engines open the byte-checked `file://` copy with a space and a non-ASCII letter in its path. The page's shipped CSP, Playwright's request guard, and Podman's `--network none` apply. The timed plan is installed in the catalogue and reads the compiled fixture from disk. The corpus script calls the production calculator modules in each open page using the pinned dimensions and full-precision results. The interaction cases drive the actual workspace and sitting through their controls.

## Required cases

Evidence paths are relative to `/home/june/.cache/apcy-fix-tmp/me1-7/`.

| Case | Result | Evidence |
| --- | --- | --- |
| Standalone and timed Chromium and WebKit startup from files | **Pass**, two hosts per engine. The timed form opens its first prompt and evaluates `2^10` in scientific mode. | `browser-final/paths/results.json` |
| Independent scalar and calculus corpora in both hosts and engines | **Pass**, 25 scalar and 77 calculus cases per combination, including two documented calculus limitations observed for completion. | `oracle.json`, `scalar` and `calculus` attachments in `browser-final/paths/results.json`, `pytest.log` |
| Independent graph points and relations in both hosts and engines | **Pass**, 69 points views and 16 relations views per combination. Checks include coordinate bounds, point kinds, tangent flags, relation membership at the pinned sample locations, and overlap. | `points` and `relations` attachments in `browser-final/paths/results.json`, `oracle.json`, `pytest.log` |
| Keyboard, zoom, resize and rapid edits | **Pass** in both hosts and engines. Error recovery uses a live expression, Enter commits, graph zoom uses the keyboard, and the embedded panel resizes from its handle. The viewport narrows to 640 CSS pixels and rapid graph replacements settle on the latest input. | `interaction-latency` attachments in `browser-final/paths/results.json` |
| Recovery and timer | **Pass** in both engines. A reload restores the standalone expression. Leaving and resuming the timed attempt preserves its ID, response and expression. The real timer decrements and simulated expiry closes the panel, advances to `m3`, retains the expression through `m4`, and clears it at `m5`. | `transitions` attachments and interaction results in `browser-final/paths/results.json` |
| Offline Linux x86-64 development AppImage | **Pass**, 48 Fedora checks, with zero failures, gaps or skips. `app.calculator-sitting` opens the timed scientific part, uses keyboard input to evaluate `2^10`, and checks its saved expression, attempt and deadline. The full check took 1,280 ms including launch and teardown. The separate native zoom and offline traffic checks also pass. | `native-calculator.log`, `native-dev/smoke/run.a0jZRe4J/report.json` |
| Expanded multiple roots | **Fail**. The fifth-degree polynomial lists no root and a false break at 0.9988 in both browsers. Chromium also reports a false break at 3 for the cubic while listing the correct root. WebKit lists that root without a break. | `browser-final/probes/results.json`, `browser-final/probes.exit` |
| Integrated release-mode JS and CSS budget | **Fail**. Incremental 188,900 B JS plus 17,349 B CSS equals 206,249 B, exceeding 153,600 B by 52,649 B. | `browser-final/budget.json` |
| Failed evidence stays failed | **Pass**. With 18 clean path cases, the deliberate control changes the elementary oracle from 4 to 5. The checker accepts only one failed test reporting the labelled numerical assertion and absolute error of 1. Seeding that assertion in the required path stage makes the runner exit 1 before the control or probes run. | `browser-final/negative/results.json`, `browser-final/negative.exit`, `browser-seeded/paths/results.json`, `browser-seeded.exit` |

## Numerical error and latency

The independent Python oracles use Decimal. The browser compares the nearest binary64 representation of each oracle value with the full-precision result. Relative error is `abs(actual − expected) / abs(expected)` for nonzero expectations. The largest errors were the same in both hosts and engines.

| Corpus | Maximum absolute error | Maximum relative error |
| --- | --- | --- |
| Scalar | `6.928e-14` (`exp-square-derivative`) | `1.274e-14` (same case) |
| Calculus contract | `2.436e288` (`cc25`, value about `1.014e304`) | `4.544e-9` (`cc17`) |
| Graph points | `0.009` (origin of the sine/Taylor intersection in the calculator-sized view, within its reported half-width) | `1.148e-8` (x-coordinate of the Taylor polynomial maximum) |
| Graph relations | `1.344e-8` (x-coordinate of the vertical line/parabola fixture’s parabola minimum) | `4.441e-16` (x-coordinate of the sideways parabolas intersection) |

| File browser and host | Keyboard-to-result | Last edit to graph ready |
| --- | ---: | ---: |
| Chromium standalone | 12.1 ms | 19.6 ms |
| Chromium timed | 6.2 ms | 26.3 ms |
| WebKit standalone | 17 ms | 26 ms |
| WebKit timed | 25 ms | 48 ms |

These are single wall-clock observations from the rapid-edit sequence. They include waiting for the next frame during DOM observation. The largest scheduled plot times across the corpora were 38.3 ms for graph points and 235.4 ms for relations. Including the separate point and overlap jobs, the maxima were 126.9 ms and 408.5 ms respectively. The latter relation was the Chromium timed domain-clipped regions case. The provisional ADR targets apply to key feedback, redraw and cancellation. The native 1,280 ms smoke timing covers the complete scientific workflow.

## Findings and retest ownership

- The false multiple-root breaks are G4 in #351. Rerun the probe stage at the pinned 867×400 and 426×400 viewport grids. The respective roots are x = 1 and x = 3 and both polynomials are continuous. [Issue #351](https://github.com/junepark678/ap-cybersecurity-prep/issues/351)
- The bundle budget remains an open failure. **Needs new issue: Reduce integrated calculator JS and CSS to the ADR 0004 budget.** Rerun `node scripts/calculator-qualification-budget.mjs` from `app/`. The in-memory baseline stubs the calculator UI entry while keeping the same release defines, target and minifier. App-level infrastructure shared by both measurements cancels out.
- Documented numerical limits include the calculus contract’s unresolved narrow bump and weak pole and the scalar rounding limitation behind the cancellation staircase. Implicit plots can miss features smaller than a grid cell or tangencies without a sign change. Chains of comparisons are unsupported, and meetings between two implicit boundaries are marked as unsearched. These are covered by the existing calculator/relations contracts and can be retested with the same corpora and the cases in their documentation. Symbolic algebra, vendor services and official score claims are outside the tool. [Calculator numerics](app/calculator-numerics.md) · [ADR 0004](decisions/0004-offline-calculator.md)
- Additional graph edge cases and generation-specific cancellation tracking remain in the #351 review backlog. The existing counted-clock cancellation check and the rapid-edit interaction both exercise stale-result suppression. [Issue #351](https://github.com/junepark678/ap-cybersecurity-prep/issues/351)
- Exam-1 council clearance still blocks the release build and the same two Vitest checks in `scripts/fonts.test.ts` and `scripts/read-package.test.ts`. Repeat the development and release checks after the release council clears exam-1. [Issue #1](https://github.com/junepark678/ap-cybersecurity-prep/issues/1)

## Reproduce

Host Gentoo Linux x86-64, Node 26.15.0, uv 0.11.29, Python 3.12.13 and Podman 6.2.0. Browser image `localhost/apcy-rc1-e2e:1` has ID `cc16c5a2b3175d87a7ee4c6eadd679788028bdafcdc495cc2b9aa9f0f07e2d93`, Chromium 160.0.8195.19 and WebKit 27.2. It uses `PLAYWRIGHT_BROWSERS_PATH=/ms-playwright`. The host WebKit cache is `/home/june/.cache/apcy-fix-tmp/pw-browsers` for a direct Playwright invocation.

From the checkout with the locked development dependencies installed:

```bash
export TMPDIR=/home/june/.cache/apcy-fix-tmp
export PATH=/home/june/.local/bin:$PATH
q="$TMPDIR/me1-7"
mkdir -p "$q"
(
  cd app
  node scripts/gen.mjs
  npx --no-install tsc --noEmit
  npx --no-install eslint src scripts eslint-rules e2e
  APCY_BUILD_OUT="$q/dev-build" node scripts/build.mjs
  TMPDIR="$q" node scripts/build-qualification.mjs --calculator > "$q/calculator-build-final.log" 2>&1
  npx --no-install vitest run --maxWorkers=6 > "$q/vitest.log" 2>&1
)
uv run --offline ruff check tools tests
uv run --offline apcy guard
uv run --offline pytest -q tests/test_calculator_corpus.py tests/test_calculus_contract_corpus.py \
  tests/test_graph_points_corpus.py tests/test_graph_relations_corpus.py
uv run --offline python tests/calculator_qualification_oracle.py > "$q/oracle.json"
uv run --offline apcy compile-plan exams/fixtures/fx-calc -o "$q/fx-calc-compiled"
diff -qr -x route-keys app/e2e/fixtures/plans/fx-calc "$q/fx-calc-compiled"
test -z "$(find "$q/fx-calc-compiled/route-keys" -type f -print -quit)"

dist=$(sed -n 's/^QUALIFICATION ONLY: //p' "$q/calculator-build-final.log")
# Both current blocking findings make this command exit 1.
node app/scripts/qualify-calculator.mjs "$dist" "$q/retest" "$q/oracle.json"

qual_exit=0
APCY_ME17_SEED=standalone node app/scripts/qualify-calculator.mjs \
  "$dist" "$q/retest-seeded" "$q/oracle.json" || qual_exit=$?
test "$qual_exit" -eq 1 && test "$(cat "$q/retest-seeded/paths.exit")" -eq 1 &&
  test ! -e "$q/retest-seeded/negative.exit" && test ! -e "$q/retest-seeded/probes.exit"

mkdir -p "$q/base"
git archive dad55fa5 exams/exam-{1..5} | tar -x -C "$q/base"
for exam in exam-{1..5}; do
  uv run --offline apcy hash "exams/$exam" > "$q/$exam.hash"
  uv run --offline apcy hash "$q/base/exams/$exam" > "$q/$exam.base.hash"
  cmp "$q/$exam.hash" "$q/$exam.base.hash" || exit 1
done
git diff --check origin/main...HEAD
```

The desktop build follows the Alpine and Fedora procedure in [ME0.8](me0-8-qualification.md#offline-development-appimage). Replace the archived revision there with `dad55fa513f9e1947e0f70727e0c186cc8a6010e` and the evidence root with `$TMPDIR/me1-7`. Use the same kept input manifest SHA-256 `05b078598ff9e56e63954a731e3ac68d45aed50d63b4425683a66593b6d32444`. Build the development web tree for the procedure’s `dist-dev` input as follows, and set `APCY_ME17_NATIVE=1` on its final `tools/desktop-linux.sh smoke` command. The test used Fedora 45 (glibc 2.44) under Xvfb, no Podman networking, and AppImage extraction. The sealed AppImage SHA-256 was `244c2ad23bb1ff9ea0ff840a420cf0de884485b819d768ba5f9d06df20ec22bb`.

```bash
(
  cd app
  APCY_BUILD_OUT="$q/native-web" node --input-type=module -e '
    import { buildApp } from "./scripts/build-app.mjs";
    import { installedExams } from "./scripts/read-package.ts";
    await buildApp({ release: false, loadExams: () => installedExams(false, ".."), extraFixturePlans: ["fx-calc"] });
  '
)
```

### Browser regressions

The calculator, panel, plan transition, graph, points and relations suites passed all 258 cases in Chromium and WebKit over local HTTP with the container network disabled. The mounted dependency path preserves the checkout’s existing symlink.

```bash
deps=$(realpath app/node_modules)
podman run --rm --pull=never --network none -v "$PWD:/src:ro" \
  -v "$deps:$deps:ro" -v "$q:/proof" -w /src/app -e TMPDIR=/proof \
  -e APCY_E2E_DIST="/proof/${dist#"$q/"}" -e APCY_E2E_OUT=/proof/regressions \
  localhost/apcy-rc1-e2e:1 npx --no-install playwright test \
  --project=chromium-http --project=webkit-http --workers=4 \
  calculator.spec.ts calculator-panel.spec.ts plan-transitions.spec.ts graph.spec.ts \
  graph-points.spec.ts graph-relations.spec.ts
```

## Check counts

TypeScript, ESLint, the development build, Ruff, the clean-room guard and the diff check passed. All five exam hash reports matched the base revision byte for byte. The four independent Python suites passed 162 tests. The desktop check harness passed 173 tests. Vitest recorded 3,718 passes, two skips, two todos and the two known council-clearance failures. The browser qualification recorded 18 required file cases passing, two expanded-root probe cases failing, and one expected failure in the negative control. The seeded run recorded 16 passes and two intentional failures, one per file engine.
