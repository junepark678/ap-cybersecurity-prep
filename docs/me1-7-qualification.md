# ME1.7 offline calculator qualification

**Overall result: Pass.** Both file browsers pass the pinned corpora, the crossing probes and the interaction matrix. The calculator is within the amended ADR 0004 budget. The offline development AppImage passes Fedora smoke. [Issue #351](https://github.com/junepark678/ap-cybersecurity-prep/issues/351)

## PR #479 ordinary-function retest

The cancellation check preserves the previous path for roots with a reliable local signal. It rechecks candidates only when propagated error exceeds one rounding unit at half the viewport's y span and neither nearby sample gives a reliable sign. Local zero stretches also need reliable opposite signs outside the stretch before they are marked unresolved. Domain endpoints use the same one-sided settling check as before.

The frozen fixture from `123290d4` compares full root records and all notes, including zero-stretch endpoints and printed intervals, for 30 functions at 10 widths from 160 to 1,300. The set includes all 16 named review cases and 14 other ordinary functions. All 300 views matched exactly. The previous head differed in 72 of those views. An additional comparison at every integer width found zero mismatches in 34,230 views (`differential-all.json`). Separately, the expanded cubic and quintic passed the unique-root property at all 1,141 widths each. Of 2,282 views, 2,001 report one interval containing x = 1 and 281 report an unresolved root. None reports a zero stretch.

The offline qualification passed all 20 Chromium and WebKit cases. Both deliberate browser mutations and the over-budget build failed as expected. The bundle used 213,313 B of the 262,144 B cap. The Python corpora passed 162 tests. Plot Vitest recorded 543 passes and one todo. Full Vitest recorded 3,771 passes, two skips, one todo and the two known exam-1 clearance failures. TypeScript, ESLint, the development build, Ruff, the clean-room guard and the diff check passed. The committed qualification build was byte-identical to the tested build apart from its revision manifest.

Repeat with `npx --no-install vitest run src/calculator/plot/{ordinary-points,regression}.test.ts` in `app`. The current browser and check evidence is under `/home/june/.cache/apcy-fix-tmp/me1-7/round5/`.

## PR #479 final review retest

The calculator revision `538f9c0284a59c0c18e4328c9230cf016de29f38` passes the offline browser qualification. Fresh evidence is under `/home/june/.cache/apcy-fix-tmp/me1-7/round4/`.

| Finding | Disposition and retest |
| --- | --- |
| Solitary roots and zero stretches under cancellation | Fixed for the reported cases. A point's error interval must cover a rounding-safe crossing, or its zero must be certified. A local stretch of ambiguous zero samples is marked unresolved. The expanded cubic at 261 columns and the quintic at 505 columns contain x = 1 in their reported intervals. The quintic at 537 columns reports an unresolved location. Repeat the browser qualification and the width sweep in `app/src/calculator/plot/regression.test.ts`. |
| Scaled seventh-root connectivity | Fixed at 175 and 399 columns. The off-centre audit retains continuity when the samples agree with the previously verified monotone change within the pixel allowance. The regression checks connectivity, roots and breaks at both widths and retains the controls for poles and steps. |
| Remaining width-specific cancellation and odd-root cases | Accepted documented limitation. A cancellation band can widen a root interval or make the root unresolved. Some view grids can still leave a gap around a steep odd-root tangent when verification runs out of resolution. Repeat the browser probes and the odd-root and cancellation sweeps in `app/src/calculator/plot/regression.test.ts` with the relevant view. |

The ordinary-function sweep checked 11 functions at every width from 160 through 1,300, for 12,551 views. It found no missing or spurious roots and no spurious unresolved notes (`ordinary-final.json`). The browser run passed 18 required file cases and two probe suites across Chromium and WebKit. Both deliberate browser mutations failed at their intended assertions. The bundle measured 195,965 B JS and 17,349 B CSS, or 213,314 B of the 262,144 B cap. The over-budget control failed as intended. The four independent Python corpora passed 162 tests. Full Vitest recorded 3,741 passes, two skips, one todo and the two known exam-1 clearance failures. TypeScript, ESLint, the development build, Ruff, the clean-room guard and the diff check passed.

Of the 85 views used for the previous step-count comparison, 62 point searches gained between 1 and 818 steps. The plot and overlap counts were unchanged in all 85 views (`steps.diff`).

To repeat, use the commands in Reproduce with `q="$TMPDIR/me1-7/round4"`. Run `npx --no-install vitest run src/calculator/plot` from `app` for the plot-specific checks.

## PR #479 review retest

The review retest uses calculator revision `13b5d12f1583a9868a7e7cf780f57d75824da8bb` and evidence under `/home/june/.cache/apcy-fix-tmp/me1-7/round3/`. The later merge from main at `840ce0901035ee38d7d944684484761bbcc15629` changed Calculus BC authoring and validation. The rebuilt browser tree is byte-identical except for its revision manifest (`post-merge-assets.log`).

| Finding | Result and evidence |
| --- | --- |
| Odd-root breaks under vertical scale and translation | The finest-leaf test checks how the visible change is distributed among three subintervals using fractions of the endpoint difference. Cube, fifth and seventh roots are continuous at 175, 321, 601 and 800 columns in the translated, scaled and narrow-y views. With a translation of one, the odd root is at x = 1 and the vertical tangent is at x = 2. `visible-sweep.log` |
| Expanded-power duplicate roots | Point discovery checks that a sign between nearby candidates survives the rounding bound. Indistinguishable candidates are withheld and marked unresolved. The file probes check uniqueness and the reported coordinate interval across both engines. `browser-final/probes/results.json` |
| Missing graph notes | The browser compares note kinds and row IDs, printed and numeric interval and gap coordinates, and malformed or unsupported row diagnostics. A disposable result with the `floor(x)` zero stretch deleted fails the same corpus assertion. `browser-final/paths/results.json`, `browser-final/negative-notes/results.json` |
| Release budget | The shared release web builder runs the budget checker before staging release output. The delta is 194,059 B JS plus 17,349 B CSS, or 211,408 B of the 262,144 B cap. A disposable release build seeded to 473,557 B exits 1 at the budget prerequisite. `release-negative.log`, `browser-final/budget.json`, `browser-final/budget-negative.exit` |
| Default-view steep corners | The touch search considers a steep local minimum when the two neighbouring slopes can reach the axis. At 321 and 800 columns, `1000*abs(x^2-2)` lists the roots at ±√2. `visible-sweep.log` |
| `cos(1/x)` aliasing | Accepted documented limitation at 471 and 473 columns. The function oscillates indefinitely in the unobserved part of the grid. |

Repeat the commands in Reproduce with `q="$TMPDIR/me1-7/round3"`. The qualification runner now includes a separate negative stage for the missing note. The regular release build runs the same budget checker before it reaches exam-1 council clearance.

Compared with PR head `06e3fe3d`, nine of the 69 point views changed generator step counts. The zero-stretch plot gained 6 steps, the tilted-step plots gained 528 steps at each size, and the two `floor(max(1,x))` plots gained 96 steps each. The close-root point jobs gained 8 steps in one view and 11 in three views. The 16 relation views and all overlap counts were unchanged. See `steps-before.jsonl`, `steps-after.jsonl` and `steps.diff`.

The fresh AppImage SHA-256 is `8442bf451a1fedf53c97d6f53324fd01badad615f6eea059bd249007a4a73d79`. Fedora smoke passed 48 checks, including a 1,419 ms scientific workflow (`native-final/native-dev/smoke/run.Cte7bFUq/report.json`). The browser run passed 20 positive file cases and 204 HTTP cases. Both deliberate negative controls failed at their intended assertion. The review run passed 162 independent Python tests. Vitest finished with 3,735 passes, two skips, one todo, and the two known exam-1 clearance failures (`vitest-confirmed.log`, `--maxWorkers=6 --testTimeout=15000 --hookTimeout=60000`). TypeScript, ESLint, the development build, Ruff, the guard, and diff checks passed. The five exam hashes still match the pinned base.

The negative note mutation also failed with `APCY_ME17_SEED=notes` in the required stage, which stopped the runner before its control stages (`seed-notes.log`).

## Original qualification measurements

Base `dad55fa513f9e1947e0f70727e0c186cc8a6010e`. Tested app revision `9c120179eac8cb32fb1e32eab72285cccc4b0c5d`. The qualification build’s `app.js` SHA-256 is `71b7dea2871cbcb1102b4b846a283f29fd724cd9d4cf8856660a4e993041613b`. Its development-only corpus bundle SHA-256 is `8fc2b6755c5ad95e6c74b04dc3c8d55a27755abe8c1671d92feaa8b935f04e17`.

The standalone input is `gallery-calculator.html?policy=graphing`, using lab attempt A. The timed input is `cyber/1/fx-calc` at Standard timing, ten minutes per part. The plan SHA-256 is `a4e2b48295ab0af5cb97b47865c1c6ede9724e65a4cc238ac12c77847cb8e43e` and its manifest SHA-256 is `6359424a84b64d4ecee8d0a07ff1c3338c8bb8c52c82f8fca4ca605810a11`. The compiled fixture matches a fresh compile. The part sequence is `m1` scientific/keep, `m2` switchable/keep, `m3` off/clear, `m4` graphing/keep, and `m5` graphing/clear. The graphing corpus and interaction run switches `m2` to graphing after evaluating a scientific expression in `m1`.

The later merge of main at `5b44d532d15ef78946d8104dd00d4aaafbdcd2c6` changed SAT draft content and its tooling. The rebuilt browser tree matched the tested copy byte for byte with only the revision manifest excluded (`post-merge-assets.log`).

The browser harness opts into the qualification build and a dedicated Playwright configuration. The eight-test `@file` CI project retains its existing cap. Both engines open the byte-checked `file://` copy with a space and a non-ASCII letter in its path. The page's shipped CSP, Playwright's request guard, and Podman's `--network none` apply. The timed plan is installed in the catalogue and reads the compiled fixture from disk. The corpus script calls the production calculator modules in each open page using the pinned dimensions and full-precision results. The interaction cases drive the actual workspace and sitting through their controls.

## Required cases

Evidence paths are relative to `/home/june/.cache/apcy-fix-tmp/me1-7/round2/`.

| Case | Result | Evidence |
| --- | --- | --- |
| Standalone and timed Chromium and WebKit startup from files | **Pass**, two hosts per engine. The timed form opens its first prompt and evaluates `2^10` in scientific mode. | `browser-complete/paths/results.json` |
| Independent scalar and calculus corpora in both hosts and engines | **Pass**, 25 scalar and 77 calculus cases per combination, including two documented calculus limitations observed for completion. | `oracle.json`, `scalar` and `calculus` attachments in `browser-complete/paths/results.json`, `pytest.log` |
| Independent graph points and relations in both hosts and engines | **Pass**, 69 points views and 16 relations views per combination. Checks include coordinate bounds, point kinds, tangent flags, relation membership at the pinned sample locations, and overlap. | `points` and `relations` attachments in `browser-complete/paths/results.json`, `oracle.json`, `pytest.log` |
| Keyboard, zoom, resize and rapid edits | **Pass** in both hosts and engines. Error recovery uses a live expression, Enter commits, graph zoom uses the keyboard, and the embedded panel resizes from its handle. The viewport narrows to 640 CSS pixels and rapid graph replacements settle on the latest input. | `interaction-latency` attachments in `browser-complete/paths/results.json` |
| Recovery and timer | **Pass** in both engines. A reload restores the standalone expression. Leaving and resuming the timed attempt preserves its ID, response and expression. The real timer decrements and simulated expiry closes the panel, advances to `m3`, retains the expression through `m4`, and clears it at `m5`. | `transitions` attachments and interaction results in `browser-complete/paths/results.json` |
| Offline Linux x86-64 development AppImage | **Pass**, 48 Fedora checks, with zero failures, gaps or skips. `app.calculator-sitting` opens the timed scientific part, uses keyboard input to evaluate `2^10`, and checks its saved expression, attempt and deadline. The full check took 1,413 ms including launch and teardown. The separate native zoom and offline traffic checks also pass. | `native-complete/native.log`, `native-complete/native-dev/smoke/run.hP9I6nXD/report.json` |
| Expanded multiple roots | **Pass**. Chromium lists the roots at 1 and 3. WebKit marks the quintic crossing unresolved at 1 after the points job reaches its allowance, and lists the cubic root at 3. Neither engine reports a break. | `browser-complete/probes/results.json`, `browser-complete/probes.exit` |
| Integrated release-mode JS and CSS budget | **Pass**. Incremental 193,504 B JS plus 17,349 B CSS equals 210,853 B, 51,291 B below the amended 262,144 B cap. The seeded bundle measures 473,002 B and exits 1. | `browser-complete/budget.json`, `browser-complete/budget-negative.json`, `browser-complete/budget-negative.exit` |
| Failed evidence stays failed | **Pass**. With 18 clean path cases, the deliberate control changes the elementary oracle from 4 to 5. The checker accepts only one failed test reporting the labelled numerical assertion and absolute error of 1. Seeding that assertion in the required path stage makes the runner exit 1 before the control or probes run. | `browser-complete/negative/results.json`, `browser-complete/negative.exit`, `browser-complete-seeded/paths/results.json`, `seeded-complete.exit` |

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
| Chromium standalone | 12.1–13.8 ms | 21.6–45.2 ms |
| Chromium timed | 10.5–12.5 ms | 14–24.2 ms |
| WebKit standalone | 16 ms | 19–23 ms |
| WebKit timed | 17–26 ms | 29–41 ms |

The table reports three serial repetitions from `latency-serial/results.json`. Each measures wall-clock time to observe the result or completed redraw in the page. The full qualification overlapped 12 HTTP browser workers with native build and Vitest jobs. It observed keyboard-to-result up to 134 ms and interactive redraw up to 174.5 ms in that run. The standalone Chromium relation job for the domain-clipped regions corpus took 1,472.7 ms for the scheduled plot, or 2,171.1 ms including the separate points and overlap jobs, during that contention. The 50 ms key feedback and 250 ms redraw targets are provisional. The serial interaction run stayed within both. In the separate serial corpus replay, maximum plot time was 96.6 ms for graph points and 330.6 ms for graph relations. Including points and overlap, the maxima were 228.3 ms and 501 ms. Domain-clipped relations retain the same step counts, and the provisional latency observation belongs with relation performance. Retest `playwright test -c playwright.calculator-qualification.config.ts --grep 'relations corpus' --workers=1` with the qualification assets and oracle. [Issue #376](https://github.com/junepark678/ap-cybersecurity-prep/issues/376)

## Findings and retest ownership

The commands below use `app/` as their working directory for Vitest and Playwright. `v` means `npx --no-install vitest run` and `pw` means `npx --no-install playwright test`. The qualification command in Reproduce exercises the file-browser probes.

| Carried-in item | Disposition and reason | Retest |
| --- | --- | --- |
| G4 expanded multiple roots | **Fixed here.** Isolated zeros in a rounding band use a verified nearby decimal candidate or leave the crossing unresolved. Continuous expanded polynomials no longer get a false break in the pinned cases. | Qualification `probes`; `v src/calculator/plot/regression.test.ts -t 'continuous roots'` |
| G3 jump on a slope | **Fixed here.** Extrapolate from each side of the bracket to remove smooth drift before judging whether a tiny jump remains. For `t=x−0.3`, `t+j*floor(t)+j/2` is negative for t<0 and positive for t≥0. | `v src/calculator/plot/regression.test.ts -t 'does not report a root'` |
| Vertical-tangent roots and fifth/seventh roots | **Fixed here.** Retry a failed off-centre check on the two halves of a sign-changing leaf, within its remaining allowance. At the depth limit, samples distinguish the steep continuous change from a single step. An exact zero at one end of an adjacent floating-point bracket can establish the crossing. The odd roots are continuous and vanish at the radicand’s zero. | `v src/calculator/plot/regression.test.ts -t 'ME1.7 crossing probes'` |
| Cube root at x = 1 ± 8e-10, y ± 1e-3 | **Accepted documented limitation.** At this extreme zoom, a continuous cube-root step can still appear as a break at the limit of abscissa resolution. Ordinary-width vertical-tangent probes pass. | Plot `nthroot(x-1,3)` at 800×400 with the stated bounds. Evidence `deep-zoom.jsonl` |
| Starved sign-change chord | **Already covered.** Sampler commit `c8cac9b7` already adds the root after successful second-pass bisection. A new 3,055-step probe checks that the surviving chord and Points both include the unique root of `(x−5/4)^3`. It also passes on the original branch head. | `v src/calculator/plot/regression.test.ts -t 'chord kept'` |
| Plot module boundary | **Fixed here.** Production Preact access is scoped to the plot panel and legend formatter. The panel’s component tests retain test-only imports. | `npx --no-install eslint src` |
| Ill-conditioned run’s position and legend | **Fixed here.** Locate the run boundary next to the nearest trustworthy samples, then refine it. The negative tangent range reports the vicinity of −1.65e6 as ill-conditioned. | `v src/calculator/plot/facts.test.ts -t 'trustworthy boundary'` |
| G6 bundle budget and ADR wording | **Fixed here.** Minified JS and CSS are measured together. The release-mode entry has no corpus JSON, tests or gallery code. The new 256 KiB cap and its rationale are in ADR 0004 C4. | `node scripts/calculator-qualification-budget.mjs`; `--seed-over-cap` must exit 1 |
| Derivative cancellation staircase at 1e12 | **Accepted documented limitation.** Scalar rounding can hide a small coefficient change (K4). | `v src/calculator/calculus-guards.test.ts`; evaluate `derivative((1e12+1.001*x)-1e12,1)` |
| Floor jump next to a singular endpoint and finite outer probe distance | **Accepted documented limitation.** Extrapolation can fail at a singular endpoint and misses jumps closer to the endpoint than approximately 2.54e-14 of the interval. | `v src/calculator/calculus-guards.test.ts`; evaluate `integral(floor(x+0.000005)+sqrt(1-x),0,1)` and `integral(floor(x+2.53e-14),0,1)` |
| `sin(1/x)` at 943 and 1,885 columns, `cos(1/x)` at selected widths, `x*sin(1/x)` at 171 columns, and aliased chords near zero | **Accepted documented limitation.** Finite sampling can alias or miss an unsampled undefined point. A coarse-grid chord can still deviate appreciably next to a correctly flagged interval. | `v src/calculator/plot/{sweep,regression}.test.ts`; compare the 377×400 and 943×400 sine views and the named cosine widths in the sweep |
| Extreme trigonometric views at ±1e8, ±5e8 and ±1e9 | **Accepted documented limitation.** A whole column can miss the trustworthy domain or show a chord that aliases. The tracked widths 341, 646, 682, 727 and 787 are examples. | `v src/calculator/plot/{sweep,regression}.test.ts -t 'tan\(x\)|C7'` |
| G1 scaled 2e-15 step and G2 positive corner offset 1e-14 | **Accepted documented limitation.** Near machine rounding, step and touch decisions can lose information. Existing negative controls remain in the regression sweep. | `v src/calculator/plot/regression.test.ts -t 'C12|negative control'` |
| Million-scale absolute-value roots | **Already covered** after fitting the view by #456. The low-priority default-view cases are an **accepted documented limitation** because the candidate gate uses the visible scale. | `v src/calculator/plot/metamorphic.test.ts`; repeat with the default and fitted y ranges |
| Roots past 32 and point-only unresolved records | **Accepted documented limitation.** The bounded list can omit jumps below the residual threshold past the cap. An unresolved marker locates a region without measuring its endpoints. | `v src/calculator/plot/{sampler,sweep}.test.ts` |
| Plotted calculus rows | **Fixed here** for confidently wrong breaks from numerical failure in `derivative(sin(x),x)` and `integral(2,1,x)`. **Accepted documented limitation** for unresolved numerical samples and the existing budget diagnostic on `derivative(x^3-3*x,x)` at 800 columns. | `v src/calculator/plot/regression.test.ts -t 'numerical uncertainty'` |
| Generation-specific cancellation evidence | **Accepted documented limitation** of the browser probe. The counted-clock Playwright check observes stale result suppression, and the scheduler unit tests identify cancelled jobs. Per-generation browser slice attribution remains a test gap. | `pw graph.spec.ts -g 'drops the search'`; `v src/calculator/plot/jobs.test.ts -t 'old bounds'` |
| File-based plan transitions from #433 | **Fixed here** in the first qualification round. Both file engines run the installed timed fixture through expiry and all five policies. | Qualification `paths`, test `installed timed plan transitions` |

The adversarial campaign covers jumps (G3 and C5), corners (C2, C3 and C11), oscillation (C7, the graph sweep, and the rapid-edit `sin(5000*x)` sequence), extreme scaling (C12 and the million-scale metamorphic suite), and nested calls (frozen calculus contract structural and nesting cases). The documented cases above retain their accepted scope. [Calculator numerics](app/calculator-numerics.md)

The release council still owns exam-1 clearance and the two corresponding Vitest failures. Retest the release build after clearance. [Issue #1](https://github.com/junepark678/ap-cybersecurity-prep/issues/1)

## Reproduce

Host Gentoo Linux x86-64, Node 26.15.0, uv 0.11.29, Python 3.12.13 and Podman 6.2.0. Browser image `localhost/apcy-rc1-e2e:1` has ID `cc16c5a2b3175d87a7ee4c6eadd679788028bdafcdc495cc2b9aa9f0f07e2d93`, Chromium 160.0.8195.19 and WebKit 27.2. It uses `PLAYWRIGHT_BROWSERS_PATH=/ms-playwright`. The host WebKit cache is `/home/june/.cache/apcy-fix-tmp/pw-browsers` for a direct Playwright invocation.

From the checkout with the locked development dependencies installed:

```bash
export TMPDIR=/home/june/.cache/apcy-fix-tmp
export PATH=/home/june/.local/bin:$PATH
q="$TMPDIR/me1-7/round2"
mkdir -p "$q"
(
  cd app
  node scripts/gen.mjs
  npx --no-install tsc --noEmit
  npx --no-install eslint src scripts eslint-rules e2e
  APCY_BUILD_OUT="$q/dev-build" node scripts/build.mjs
  TMPDIR="$q" node scripts/build-qualification.mjs --calculator > "$q/calculator-build-final.log" 2>&1
  npx --no-install vitest run --maxWorkers=6 --testTimeout=15000 > "$q/vitest.log" 2>&1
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
# The required file cases, crossing probes and size gate must pass.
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

The desktop build follows the Alpine and Fedora procedure in [ME0.8](me0-8-qualification.md#offline-development-appimage). Replace the archived revision there with `9c120179eac8cb32fb1e32eab72285cccc4b0c5d` and the evidence root with `$TMPDIR/me1-7/round2/native-complete`. Use the same kept input manifest SHA-256 `05b078598ff9e56e63954a731e3ac68d45aed50d63b4425683a66593b6d32444`. Build the development web tree for the procedure’s `dist-dev` input as follows, and set `APCY_ME17_NATIVE=1` on its final `tools/desktop-linux.sh smoke` command. The test used Fedora 45 (glibc 2.44) under Xvfb, no Podman networking, and AppImage extraction. The sealed AppImage SHA-256 was `eda06327caa9d504f1fcb9e56b22fac1a5b99e279af1ced9d7980b4dc27c929f`.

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

### Bundle composition and step counts

The original integrated delta was 206,249 B. Inspection of the production input graph found no corpus, testing or gallery modules to remove. In the final measurement, esbuild attributes 105,241 B to the plot modules, 51,209 B to the workspace and panel, 35,304 B to the calculator core, and 3,395 B to fitting. The incremental delta includes 15,704 B beyond those direct calculator input contributions, including calculator text, other reachable modules and bundle overhead. The cap applies to the measured delta rather than to the sum of metafile contributions.

The 16 relations views retained their plot, points and overlap step counts. Seven of the 69 graph-point views gained plot steps: tangent poles +12, the step-function zero stretch +24, cancelling poles +40, the two tilted-step sizes +72 each, and the two `floor(max(1,x))` sizes +12 each. These are additional checks at ambiguous poles or jumps. Their points and overlap counts were unchanged. The derivative-of-sine probe retained its plot count and spent 588 fewer point steps after replacing false breaks with unresolved intervals. The constant-integral probe gained 628 plot steps for numerical failure and boundary checks and used 80 fewer points steps. The exhausted polynomial derivative took the same number of steps. Evidence `steps-before.jsonl`, `steps-after.jsonl`, and `steps.diff` count generator steps at identical pinned geometry.

### Browser regressions

The calculator, panel, plan transition, graph, points and relations suites passed all 258 cases in Chromium and WebKit over local HTTP with the container network disabled. The split runs are in `http-chromium-graph`, `http-chromium-tools`, `http-webkit-graph` and `http-webkit-tools`. The mounted dependency path preserves the checkout’s existing symlink.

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

TypeScript, ESLint, the development build, Ruff, the clean-room guard and the diff check passed. All five exam hash reports matched the base revision byte for byte. The four independent Python suites passed 162 tests. The desktop check harness passed 173 tests. Vitest recorded 3,730 passes, two skips, one todo and the two known council-clearance failures (`vitest-complete.log`). The browser qualification recorded 18 required file cases and two expanded-root probe cases passing, plus one expected failure in the numerical negative control. The serial runs passed 12 interaction and eight corpus cases. The seeded run recorded 16 passes and two intentional failures, one per file engine.
