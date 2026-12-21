# ST0.4 synthetic SAT qualification

Issue [#374](https://github.com/junepark678/ap-cybersecurity-prep/issues/374). The development bundle was built at base revision `5cc5698844e2a78a6683a11fa0966bb03122802e`. Its `app.js` SHA-256 is `129d7f9fd505e5af45cec1e3b126d802780fff30da41b3610462021ed932a6dd`. The review rerun rebuilt the bundle from `211feed40aaa98ab7e8bcae1d1fce588866cd592` with the grid item attributes from this review and produced SHA-256 `46cd9298871249befa3acd47cd3cce7a2cd25a3c2ae4e5e258c14110a3e59120`. Both hashes are specific to the checkout layout. The bundle includes a relative dependency-path segment, so changing the checkout depth relative to the linked `node_modules` can change the hash.

The input is `sat/1/fx-sat-routing` from `exams/fixtures/fx-sat-routing/`. Its plan hash is `f33b772846a22179b07165fd6a7d65c28417f03f352f24f438f99f67ea736665` and manifest hash is `38596feb97f44511ed9ec11f88b05af9cac30070df9bd670d8651f0a49349aff`. (These are the hashes at the revision of that run. The `sat/1` profile then gained the `switchable` calculator policy, which changed the compiled fixture to plan hash `59edf01c4b930db9ab180fee7c01e9c9cff0a50f382b6da932158f4214798c8e`; #377 then gave its Math modules the blueprint's tool rule (`switchable`, `onEnter: clear`), and its plan hash is now `45cf8553436f9823debc93584cf4f863b21f71462ee1c63e6794f72bf6bda35c`.) The mixed bundle uses the five legacy pins in `tests/fixtures/legacy-package-hashes.json`. Isolation also exercises `exam-1`, `exam-2`, and installed plans `fx-paper4`, `fx-branch`, `fx-math`, `fx-bc-timed`, `fx-bc-score` and `fx-sat-routing`.

Host checks ran on Gentoo Linux x86-64 with Node 26.15.0, uv 0.11.29 and Python 3.12.13. Both browsers ran in Podman 6.2.0 with networking disabled in the Linux amd64 image `localhost/apcy-rc1-e2e:1` (ID `cc16c5a2b3175d87a7ee4c6eadd679788028bdafcdc495cc2b9aa9f0f07e2d93`). Playwright reports Chromium 160.0.8195.19 and WebKit 27.2.

## Transition matrix

Evidence paths are relative to `/home/june/.cache/apcy-fix-tmp/st0-4/`. In `review-pass/paths/results.json`, each case carries a `transition-matrix` attachment with the prompt IDs, route decisions, timings, checkpoints and requested assets, and a `finished-export` attachment with the downloaded attempt. The HTML report in `review-pass/paths/report/` displays both.

| Case | Reading and Writing start → branch | Math start → branch | Timing and finish | Precommit reload | Math Q1 | Total | Chromium / WebKit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| lower-lower | 14/25 → lower | 11/20 → lower | Standard, four expiries at 32/32/35/35 min | r1 | ` 1/2 ` rejected | 27/90 | Pass / Pass |
| lower-upper | 14/25 → lower | 12/20 → upper | Time and a half, four expiries at 48/48/53/53 min | m1 | `2/4` accepted | 28/90 | Pass / Pass |
| upper-lower | 15/25 → upper | 11/20 → lower | Untimed, four explicit finishes | — | `0.5` accepted | 28/90 | Pass / Pass |
| upper-upper | 16/25 → upper | 13/20 → upper | Untimed, four explicit finishes | — | `.5` accepted | 31/90 | Pass / Pass |

Each sitting skips the break, plays the prompts in the selected modules, and leaves the unselected modules unopened. The cuts are 15 and 12. Both routed second modules contribute one scored correct response, with Math Q1 entered as `1/2`.

| Required case | Result and evidence |
| --- | --- |
| 98 prompts and correct totals | **Pass.** Each run checks all prompt IDs, section counts of 27/27/22/22, scored denominators of 25/25/20/20 and two pretest items per module. The saved responses, per-module unanswered counts and displayed section and domain totals match the scripts. `review-pass/paths/results.json`. |
| Inaccessible and unseen items excluded | **Pass.** The navigator and in-module review contain exactly the active module's ordered item IDs. Opening question 2 from each grid lands on that module's question 2. Prompt identity and question asset requests follow the selected path exclusively. Finished review lists the exact presented IDs in order, and the export contains the expected snapshot without either unselected module. `review-pass/paths/results.json`. |
| Extended and untimed settings | **Pass.** Extended clocks open at the rounded allowances in the matrix. Untimed review survives a simulated hour in every module, with no active timer or recorded module time. `review-pass/paths/results.json`. |
| Timeouts and break skipping | **Pass.** All four timed modules expire and record their full allowance with `timeUp`. Each sitting advances through Skip Break. `review-pass/paths/results.json`. |
| Interrupted route commit | **Pass.** A one-shot abort of the relevant route-key request leaves the source locked and the decision absent. Reload and Resume preserve the saved responses and commit the expected branch. The checkpoints cover both stage-1 modules. `review-pass/paths/results.json`. |
| Numeric-entry equivalence | **Pass.** Both listed decimal forms and the unlisted fraction `2/4` earn credit. The padded fraction is rejected. The scripts verify the resulting route count and the individual result. `review-pass/paths/results.json`. |
| Failed evidence stays failed | **Pass.** The negative control demands 99 distinct prompts and receives 98. The gate accepts that assertion failure only after both positive stages pass. Seeding the same failure in the lower-lower positive case makes the gate exit 1 before regressions or the negative control. `review-pass/negative/results.json`, `review-pass.log`, `review-seeded.log`, `review-seeded.exit`. |

## Reproduce

Run from a checkout with the development dependencies installed. Use a fresh evidence directory if retaining a prior run.

```bash
export TMPDIR=/home/june/.cache/apcy-fix-tmp
export PATH=/home/june/.local/bin:$PATH
q="$TMPDIR/st0-4"
mkdir -p "$q"
ln -s /home/june/ap_cy/app/node_modules app/node_modules
(
  cd app
  node scripts/gen.mjs
  npx --no-install tsc --noEmit > "$q/tsc.log" 2>&1
  npx --no-install eslint src scripts eslint-rules e2e > "$q/eslint.log" 2>&1
  APCY_BUILD_OUT="$q/dev-build" node scripts/build.mjs > "$q/build.log" 2>&1
  npx --no-install vitest run --maxWorkers=6 > "$q/vitest.log" 2>&1
  TMPDIR="$q" node scripts/build-qualification.mjs > "$q/qualification-build.log" 2>&1
)
uv run apcy guard > "$q/guard.log" 2>&1
uv run pytest -q tests/test_versioned_plans.py tests/test_sat_*.py > "$q/pytest.log" 2>&1
mkdir -p "$q/base"
git archive 5cc56988 exams/exam-{1..5} | tar -x -C "$q/base"
(
  set -e
  for exam in exam-{1..5}; do
    uv run apcy hash "exams/$exam" > "$q/$exam.hash"
    uv run apcy hash "$q/base/exams/$exam" > "$q/$exam.base.hash"
    cmp "$q/$exam.hash" "$q/$exam.base.hash"
    echo "$exam matches 5cc56988"
  done
) > "$q/hash.log"

dist=$(sed -n 's/^QUALIFICATION ONLY: //p' "$q/qualification-build.log")
# This command exits 0 only when the positive and regression suites pass
# and the negative control fails on the seeded count assertion.
node app/scripts/qualify-sat-paths.ts "$dist" "$q/review-pass" || exit 1

# Verify that a failed positive stage ends the qualification.
status=0
APCY_ST04_SEED_FAILURE=lower-lower node app/scripts/qualify-sat-paths.ts \
  "$dist" "$q/review-seeded" || status=$?
test "$status" -eq 1 && test "$(cat "$q/review-seeded/paths.exit")" -eq 1 \
  && test ! -e "$q/review-seeded/regressions.exit" && test ! -e "$q/review-seeded/negative.exit"
```

## Check results and retest ownership

TypeScript and application ESLint passed on the review revision. The ESLint configuration targets `src/`. Explicitly checking the Playwright spec, its helper, and the two qualification script files reported four warnings for unmatched configuration and zero errors. The development build and clean-room guard also passed on the review revision. All five `apcy hash` reports match the pinned base byte for byte. The versioned-plan and SAT pytest suites passed 531 tests. The three browser regression specs passed 98 cases across the two engines. The new spec passed 24 sittings across three repetitions per engine. Each route produced six identical matrices after excluding the engine version and request log (`review-matrix-repeat.log`). The gate unit test passed all seven cases (`review-gate-unit.log`).

No app bugs were found in the matrix. Vitest recorded 3,462 passes, two existing skips and two todos. The two known Vitest failures in `scripts/fonts.test.ts` and `scripts/read-package.test.ts` require exam-1 council clearance. The release council owns clearance through [the release guardrails](https://github.com/junepark678/ap-cybersecurity-prep/issues/1). After clearance, rerun `npx --no-install vitest run --maxWorkers=6` from `app/` and compare against `review-vitest.log`.
