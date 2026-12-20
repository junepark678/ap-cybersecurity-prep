# C0.1 code comparison audit of rc-1 (Fable)

Audit for issue #100, room ROOM-DIRTY-AUDIT. Read-only. Auditor: Fable, working independently of the second auditor.

## Result

Nothing in the app's code, style sheets, markup, data shapes or asset files was found to be copied from, or derived from, any of the three reference projects.

- **Blocking findings: 0.**
- **Should-review findings: 1** (F-01). It is a coverage gap, not a similarity: four further projects named in the discovery notes have no local checkout and were not compared.
- **Notes: 6** (F-02 to F-07).

| Project | Normalised pass N12: our fingerprints matched (all compared files) | Literal pass X8: our fingerprints matched (all compared files) | Longest literal run shared with any of our files |
|---|---:|---:|---|
| cyanbook | 1.06% | 0.02% | 14 tokens (a module-path idiom) |
| digital-sat-simulator | 1.71% | 0.15% | 15 tokens (a hook prelude; a CSS box-sizing reset) |
| Digital-SAT-simulator-client | 2.61% | 0.12% | 16 tokens (closing table tags) |

The longest run of identical tokens shared with any reference file is 16 tokens, and it is closing HTML table tags. No comment line is shared with any project. No file is byte-identical to a reference file.

Whether any similarity below is lawful is the owner's decision. This report gives facts and classes only.

## Header

| Field | Value |
|---|---|
| Commit audited | `b06755f29361850a8ab27b9c5cc7943c43bd2cab` |
| Tag | `rc-1` |
| Candidate record | `release/CANDIDATE.md` in `64e7c1ab99906dbb6c0046d5991a81e9e1df28b4` (branch `release/rc-1`) |
| Private artifacts | `/home/june/.cache/apcy-rc1` (never written to) |
| Audit branch | `audit/100-fable`, created from `rc-1` |

### Checksums before and after

| Item | Before (2026-12-20T06:44:55Z) | After (2026-12-20T07:03:52Z) |
|---|---|---|
| `git rev-parse rc-1^{commit}` | `b06755f29361850a8ab27b9c5cc7943c43bd2cab` | `b06755f29361850a8ab27b9c5cc7943c43bd2cab` |
| SHA-256 of `release.zip` | `f0569ace313b5e506076a1fc798953e723f79ca904cca6b1ed24740fc035adcf` | `f0569ace313b5e506076a1fc798953e723f79ca904cca6b1ed24740fc035adcf` |
| SHA-256 of `Practice_Exam-release-x86_64.AppImage` | `8317d72b28071d624b8ff9ac6ff52064fafc00d087bdc92cb2ffa692df6dd74f` | `8317d72b28071d624b8ff9ac6ff52064fafc00d087bdc92cb2ffa692df6dd74f` |

The two sets are identical, and they equal the expected values in the brief and in the candidate record. I checked all three a third time at 2026-12-20T07:12:52Z, after writing this report and before committing it, and they were unchanged. The artifacts were inspected only through copies in my scratch folder: a copy of the ZIP was unpacked with `unzip`, and a copy of the AppImage was unpacked with `unsquashfs` at offset 944632. The AppImage was not run.

### References

All three are Git checkouts under `/tmp/claude-1000/-home-june-ap-cy/d4bdb68c-0949-4167-9f7b-754db5d2e322/scratchpad/clones/`. Each working tree was clean, with no untracked files.

| Project | Path under `clones/` | Origin | Commit | Tracked files | Licence | Resemblance found |
|---|---|---|---|---:|---|---|
| cyanbook | `cyanbook` | `github.com/ackledotdev/cyanbook` | `285d22e16fcf808e5c39b0e325ef26c00796a80a` | 40 | MIT. `LICENSE` file is present and `package.json` says MIT. | None in code, names, data shapes or assets. |
| digital-sat-simulator | `digital-sat-simulator` | `github.com/LiorKag/digital-sat-simulator` | `1209b7f751e1086b7883f360616deab68c1e59f2` | 20 | No licence file. `package.json` says ISC and `README.md` says MIT, so the two statements disagree. | None in code, names or data shapes. One multi-word functional label coincides (F-02). |
| Digital-SAT-simulator-client | `Digital-SAT-simulator-client` | `github.com/ggsno/Digital-SAT-simulator-client` | `5d8e07c5059c4ff8744cbb8a5ae8c78803291bb7` | 100 | No licence file, no licence field in `package.json`, and no licence statement in `README.md`. | None in code, names or data shapes. Eight multi-word functional labels coincide (F-02), several icons follow the same pictogram conventions (F-03), and one typeface family is the same (F-04). |

Discovery notes read for the project list: `discovery-bluebook-ui.md` (rows S12 and S13 and section 19) and `discovery-bluebook-flow.md` (section 6), in the same scratch folder. Section 6 names four more projects that have no checkout under `clones/`; see F-01.

### Method and parameters

All scripts were written for this audit and kept in my scratch folder. No reference code was built, installed or executed. Reference files were opened read-only: as text for tokenising, as bytes for hashing, through an image decoder for the picture files, and through a name-table read for the font files. Git was used on the reference checkouts only to read the commit, its date, the origin and the tracked-file list, and to confirm a clean tree. `git status` may have refreshed their index cache; no tracked file changed.

**Tokenising.** One lexer per language family: JavaScript and TypeScript (with JSX), CSS, markup (HTML, SVG, XML), Rust, C, shell and awk, data and config files, and prose.

- Whitespace is dropped. Comments are dropped from the token stream and kept for the comment search.
- Language keywords, punctuation and operators are kept as they are.
- In CSS, property names, value keywords, at-rules and tag names are kept. In markup, tag and attribute names are kept. In data files, keys are kept.
- A template literal is one string token.
- Prose files (Markdown and plain text) are tokenised as lower-case words in both modes.

**Normalisation.** Two modes.

- *Normalised:* every identifier becomes `ID`, every string literal `STR`, every number `NUM` and every regular expression `RE`. CSS class names, id selectors and custom properties become `ID`. A run of markup text becomes one `TEXT` token. This mode finds copies whose names and literals were changed.
- *Exact:* identifiers, literals and numbers are kept verbatim. Only whitespace and comments are removed. This mode finds literal copying.

**Winnowing.** Each k-gram of tokens is hashed, and the minimum hash in each window of w consecutive k-grams is kept (the rightmost on a tie). A file's fingerprint is the set of kept hashes.

| Pass | Mode | k (tokens) | w (k-grams) | Guaranteed detection length (w + k − 1 tokens) |
|---|---|---:|---:|---:|
| N12 (main pass) | normalised | 12 | 8 | 19 |
| N25 | normalised | 25 | 16 | 40 |
| X8 | exact | 8 | 6 | 13 |

**Scores.**

- *Fingerprints matched:* for each of our files, the fingerprints that occur in any file of the project, summed over our files and divided by our total. The reverse direction is given too.
- *Tokens covered:* the share of tokens lying inside any k-gram that also occurs in the other side. This uses every k-gram, not only the winnowed ones.
- *Pair containment:* shared fingerprints divided by the smaller of the two fingerprint sets. Jaccard is given beside it.

Every file was compared with every file, across languages.

**Scope on our side.** The primary scope is `app/src`, `app/src-tauri` and `app/index.html`; the app icon source is `app/src/assets/own/app-icon.svg`, inside it. I also ran an extended scope, the rest of the tracked `app/` tree (build scripts, tests, configuration), because it costs little and widens the evidence. Tokenised files by language family, both scopes together: js 353, markup 44, css 41, data 17, script 15, prose 9, rust 7, c 5.

| Corpus | Files tokenised | Tokens |
|---|---:|---:|
| Ours, primary scope (`app/src`, `app/src-tauri`, `app/index.html`) | 291 | 306413 |
| Ours, extended scope (rest of tracked `app/`) | 200 | 415227 |
| cyanbook | 33 | 7228 |
| digital-sat-simulator | 19 | 18062 |
| Digital-SAT-simulator-client | 71 | 31585 |

### Exclusions

| Side | Path | Reason |
|---|---|---|
| ours | `app/pnpm-lock.yaml`, `app/scripts/desktop-alpine/apk.lock`, `app/src-tauri/Cargo.lock` (3 files) | lockfile |
| ours | `app/scripts/desktop-alpine/runtime-notices/libfuse-COPYRIGHT.txt`, `app/scripts/desktop-alpine/runtime-notices/libfuse-LGPL2.txt`, `app/scripts/desktop-alpine/runtime-notices/mimalloc-LICENSE.txt`, `app/scripts/desktop-alpine/runtime-notices/musl-COPYRIGHT.txt` and 8 more (12 files) | third-party licence texts of bundled dependencies |
| ours | `app/src/assets/fonts/README.md`, `app/src/assets/fonts/fonts.json`, `app/src/assets/fonts/noto-sans-math/OFL.txt`, `app/src/assets/fonts/noto-sans-math/noto-sans-math-latin-400-normal.woff2` and 34 more (38 files) | vendored fonts (licences recorded) |
| ours | `app/src/shell/hooks/keymap.generated.ts` (1 file) | generated |
| ours | `app/src/styles/fonts.css`, `app/src/styles/tokens.css` (2 files) | generated from tokens.ts / fonts.json by pnpm gen |
| cyanbook | `.vscode/tailwind.json` (1 file) | editor custom-data boilerplate |
| cyanbook | `LICENSE` (1 file) | standard licence text (recorded separately) |
| cyanbook | `package-lock.json` (1 file) | lockfile |
| cyanbook | `public/schemas/FRQTestJSONSchema.json`, `public/schemas/MCQTestJSONSchema.json`, `public/schemas/StdFRQTestJSONSchema.json`, `public/schemas/StdMCQTestJSONSchema.json` (4 files) | generated from src/lib/schema by scripts/createJSONSchemas.ts |
| Digital-SAT-simulator-client | `public/font/main-300.ttf`, `public/font/main-400.ttf`, `public/font/main-500.ttf`, `public/font/main-700.ttf` and 1 more (5 files) | vendored fonts |
| Digital-SAT-simulator-client | `public/mockServiceWorker.js` (1 file) | generated by the msw tool |
| Digital-SAT-simulator-client | `yarn.lock` (1 file) | lockfile |

Untracked build and dependency folders (`node_modules`, `app/dist`, `app/src-tauri/target`, `gen` and `icons`, `app/src/content/generated`, `app/src/assets/generated`) are not in the commit and were never read.

Three points about the exclusions:

- The clone's own interface components under `cyanbook/src/components/ui` look like scaffolding from a component generator. I kept them in the comparison, because a match there would still need explaining. None was found.
- Excluded files were not ignored altogether. Every tracked file on both sides, excluded or not, went through the byte-identity check, and the string, colour and comment searches read our three generated files as well.
- I checked the three generated files separately with the fingerprint passes. Against all three projects they share 0 fingerprints under N25 and X8, and at most 7 of 215 under N12.

## Fingerprint results

### Overall match percentage

| Project | Scope | Pass | Our fingerprints matched | Their fingerprints matched | Our tokens covered | Their tokens covered | Pairs sharing ≥ 1 fingerprint |
|---|---|---|---:|---:|---:|---:|---:|
| cyanbook | primary | N12 | 564 / 49932 = 1.13% | 90 / 1024 = 8.79% | 6.46% | 26.49% | 553 |
| cyanbook | primary | N25 | 11 / 31845 = 0.03% | 1 / 560 = 0.18% | 0.25% | 1.94% | 11 |
| cyanbook | primary | X8 | 30 / 75637 = 0.04% | 7 / 1848 = 0.38% | 0.24% | 1.65% | 25 |
| cyanbook | extended | N12 | 658 / 65221 = 1.01% | 71 / 1024 = 6.93% | 4.95% | 16.70% | 557 |
| cyanbook | extended | N25 | 17 / 44211 = 0.04% | 5 / 560 = 0.89% | 0.23% | 2.09% | 16 |
| cyanbook | extended | X8 | 11 / 99711 = 0.01% | 3 / 1848 = 0.16% | 0.09% | 0.79% | 7 |
| digital-sat-simulator | primary | N12 | 994 / 49932 = 1.99% | 298 / 3200 = 9.31% | 12.49% | 43.15% | 519 |
| digital-sat-simulator | primary | N25 | 11 / 31845 = 0.03% | 7 / 1926 = 0.36% | 0.25% | 1.94% | 9 |
| digital-sat-simulator | primary | X8 | 190 / 75637 = 0.25% | 92 / 4715 = 1.95% | 1.18% | 9.24% | 202 |
| digital-sat-simulator | extended | N12 | 974 / 65221 = 1.49% | 186 / 3200 = 5.81% | 7.87% | 24.08% | 550 |
| digital-sat-simulator | extended | N25 | 0 / 44211 = 0.00% | 0 / 1926 = 0.00% | 0.01% | 0.14% | 0 |
| digital-sat-simulator | extended | X8 | 68 / 99711 = 0.07% | 18 / 4715 = 0.38% | 0.57% | 1.77% | 65 |
| Digital-SAT-simulator-client | primary | N12 | 1597 / 49932 = 3.20% | 616 / 3547 = 17.37% | 16.14% | 69.29% | 2730 |
| Digital-SAT-simulator-client | primary | N25 | 56 / 31845 = 0.18% | 22 / 1985 = 1.11% | 2.04% | 24.09% | 81 |
| Digital-SAT-simulator-client | primary | X8 | 177 / 75637 = 0.23% | 100 / 6749 = 1.48% | 1.11% | 5.50% | 288 |
| Digital-SAT-simulator-client | extended | N12 | 1406 / 65221 = 2.16% | 408 / 3547 = 11.50% | 8.32% | 57.82% | 2856 |
| Digital-SAT-simulator-client | extended | N25 | 96 / 44211 = 0.22% | 39 / 1985 = 1.96% | 0.96% | 21.40% | 141 |
| Digital-SAT-simulator-client | extended | X8 | 29 / 99711 = 0.03% | 23 / 6749 = 0.34% | 0.13% | 1.67% | 27 |

How to read the table:

- **N12 is deliberately sensitive.** After normalisation, an import list, a run of `useState` declarations or an object literal of strings looks the same in any React codebase. Most N12 matches are of that kind, as the verdicts below show.
- **"Their tokens covered" is inflated by size.** Our corpus, both scopes together, is 23 to 100 times larger than a clone, so almost any short normalised shape in a clone occurs somewhere in ours. The 24.09% under N25 for Digital-SAT-simulator-client comes almost entirely from one mock-data file there, `mocks/mockDB/exams.ts` (6,393 of its 10,063 tokens), whose long list of `key: 'string'` entries has the same normalised shape as our text catalogue `src/text/catalogue.ts`. The keys and strings are different.
- **X8 is the literal measure.** It stays at or below 0.25% of our fingerprints for every project and scope.

### Baseline: the clones against each other

The three clones are by different authors. Comparing them with each other shows how much two unrelated projects in the same stack match under these parameters.

| Clone A | Clone B | Pass | A fingerprints matched | B fingerprints matched | A tokens covered | B tokens covered |
|---|---|---|---:|---:|---:|---:|
| cyanbook | digital-sat-simulator | N12 | 1.56% | 0.44% | 9.89% | 7.24% |
| cyanbook | digital-sat-simulator | N25 | 0.00% | 0.00% | 0.00% | 0.00% |
| cyanbook | digital-sat-simulator | X8 | 0.16% | 0.08% | 0.65% | 0.68% |
| cyanbook | Digital-SAT-simulator-client | N12 | 3.71% | 2.88% | 10.46% | 24.60% |
| cyanbook | Digital-SAT-simulator-client | N25 | 0.36% | 0.10% | 1.12% | 0.49% |
| cyanbook | Digital-SAT-simulator-client | X8 | 0.11% | 0.09% | 0.57% | 0.43% |
| digital-sat-simulator | Digital-SAT-simulator-client | N12 | 8.53% | 9.22% | 36.35% | 39.47% |
| digital-sat-simulator | Digital-SAT-simulator-client | N25 | 0.36% | 0.45% | 4.37% | 1.93% |
| digital-sat-simulator | Digital-SAT-simulator-client | X8 | 2.67% | 1.91% | 11.51% | 5.67% |

The two SAT look-alikes match each other at 8.53% and 9.22% of fingerprints under N12 and 2.67% and 1.91% under X8. Our primary scope matches them at 1.99% and 3.20% under N12 and 0.25% and 0.23% under X8. Ours is therefore no closer to either clone than the two clones are to each other.

### Sensitivity check

To confirm that the method would have found a copy, I built two synthetic inputs in memory from three reference files and wrote neither to disk. The first is the reference file with every identifier renamed and every string replaced. The second is our `src/screens/navigator/Navigator.tsx` with the middle third of the reference file spliced into it.

| Reference file used | Renamed copy detected (N12, N25) | Renamed copy under X8 | Spliced third: shared fingerprints N12 / N25 / X8 | Same file pair without the splice: N12 / N25 / X8 |
|---|---|---:|---|---|
| `src/components/Simulator.Navigator.tsx` | 100.0%, 100.0% | 1.4% | 20 / 7 / 18 | 1 / 0 / 0 |
| `src/components/Simulator.hooks.ts` | 100.0%, 100.0% | 1.9% | 84 / 55 / 133 | 6 / 0 / 0 |
| `src/components/Simulator.Question.tsx` | 100.0%, 100.0% | 0.9% | 60 / 24 / 80 | 4 / 0 / 1 |

A renamed copy is found completely by the normalised passes. A spliced third of a file yields 7 to 133 shared fingerprints in each pass, against 0 to 6 for the same pair without the splice. No real pair in this audit shares more than 3 fingerprints under N25 or 13 under X8.

### Top ten file pairs for each project

Two rankings are given for each project, over both scopes together. The first ranks by N12 containment among pairs whose smaller file has at least 8 fingerprints. The second ranks by the number of shared X8 fingerprints. Our paths are relative to `app/`.

#### cyanbook, N12 by containment

| # | Our file | Reference file | Shared fp | Our fp | Ref fp | Containment | Jaccard |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | `e2e/eliminator.spec.ts` | `src/app/fonts.ts` | 4 | 913 | 8 | 50.0% | 0.44% |
| 2 | `eslint-rules/module-boundaries.js` | `src/app/fonts.ts` | 4 | 147 | 8 | 50.0% | 2.65% |
| 3 | `scripts/native-inventory.test.mjs` | `src/app/fonts.ts` | 4 | 1049 | 8 | 50.0% | 0.38% |
| 4 | `e2e/annotate.spec.ts` | `src/app/fonts.ts` | 3 | 1154 | 8 | 37.5% | 0.26% |
| 5 | `e2e/annotations.spec.ts` | `src/app/fonts.ts` | 3 | 774 | 8 | 37.5% | 0.39% |
| 6 | `e2e/break.spec.ts` | `src/app/fonts.ts` | 3 | 984 | 8 | 37.5% | 0.30% |
| 7 | `e2e/completion.spec.ts` | `src/app/fonts.ts` | 3 | 825 | 8 | 37.5% | 0.36% |
| 8 | `e2e/directions.spec.ts` | `src/app/fonts.ts` | 3 | 790 | 8 | 37.5% | 0.38% |
| 9 | `e2e/frame.spec.ts` | `src/app/fonts.ts` | 3 | 1072 | 8 | 37.5% | 0.28% |
| 10 | `e2e/more.spec.ts` | `src/app/fonts.ts` | 3 | 857 | 8 | 37.5% | 0.35% |

#### cyanbook, X8 by shared fingerprints

| # | Our file | Reference file | Shared fp | Our fp | Ref fp | Containment | Jaccard |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | `desktop-smoke/smoke.mjs` | `scripts/createJSONSchemas.ts` | 3 | 444 | 36 | 8.3% | 0.63% |
| 2 | `src/gallery/Gallery.tsx` | `src/components/ui/field.tsx` | 3 | 1424 | 207 | 1.4% | 0.18% |
| 3 | `scripts/check-desktop-config.mjs` | `scripts/createJSONSchemas.ts` | 2 | 716 | 36 | 5.6% | 0.27% |
| 4 | `scripts/native-inventory.mjs` | `scripts/createJSONSchemas.ts` | 2 | 751 | 36 | 5.6% | 0.25% |
| 5 | `src/screens/frame/BreakScreen.tsx` | `src/components/ui/field.tsx` | 2 | 146 | 207 | 1.4% | 0.57% |
| 6 | `src/screens/more/MoreTools.tsx` | `src/components/ui/field.tsx` | 2 | 698 | 207 | 1.0% | 0.22% |
| 7 | `src/screens/results/Scoring.tsx` | `src/components/ui/field.tsx` | 2 | 691 | 207 | 1.0% | 0.22% |
| 8 | `scripts/check-desktop-config.test.mjs` | `scripts/createJSONSchemas.ts` | 1 | 591 | 36 | 2.8% | 0.16% |
| 9 | `scripts/gen.mjs` | `scripts/createJSONSchemas.ts` | 1 | 307 | 36 | 2.8% | 0.29% |
| 10 | `scripts/keymap.mjs` | `scripts/createJSONSchemas.ts` | 1 | 779 | 36 | 2.8% | 0.12% |

#### digital-sat-simulator, N12 by containment

| # | Our file | Reference file | Shared fp | Our fp | Ref fp | Containment | Jaccard |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | `src/screens/results/index.ts` | `src/components/TestEngine.jsx` | 1 | 10 | 1218 | 10.0% | 0.08% |
| 2 | `src/components/Segmented.css` | `src/index.css` | 2 | 113 | 22 | 9.1% | 1.50% |
| 3 | `src/screens/home/Home.css` | `src/index.css` | 2 | 152 | 22 | 9.1% | 1.16% |
| 4 | `desktop-smoke/sentinel.mjs` | `src/components/TestEngine.jsx` | 4 | 48 | 1218 | 8.3% | 0.32% |
| 5 | `src/editor/index.ts` | `src/components/DrillResults.jsx` | 1 | 12 | 161 | 8.3% | 0.58% |
| 6 | `src/editor/index.ts` | `src/components/TestEngine.jsx` | 1 | 12 | 1218 | 8.3% | 0.08% |
| 7 | `vitest.config.ts` | `src/components/HistoryView.jsx` | 1 | 12 | 407 | 8.3% | 0.24% |
| 8 | `e2e/navigator.spec.ts` | `vite.config.js` | 1 | 997 | 13 | 7.7% | 0.10% |
| 9 | `playwright.sweep.config.ts` | `vite.config.js` | 1 | 14 | 13 | 7.7% | 3.85% |
| 10 | `scripts/extract-release-appimage.mjs` | `src/components/CustomTestBuilder.jsx` | 1 | 13 | 154 | 7.7% | 0.60% |

#### digital-sat-simulator, X8 by shared fingerprints

| # | Our file | Reference file | Shared fp | Our fp | Ref fp | Containment | Jaccard |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | `src/gallery/Gallery.tsx` | `src/components/HistoryView.jsx` | 13 | 1424 | 642 | 2.0% | 0.63% |
| 2 | `src/screens/annotate/AnnotationSheet.tsx` | `src/components/TestEngine.jsx` | 8 | 425 | 1926 | 1.9% | 0.34% |
| 3 | `src/gallery/Gallery.tsx` | `src/components/TestEngine.jsx` | 8 | 1424 | 1926 | 0.6% | 0.24% |
| 4 | `src/render/Blocks.tsx` | `src/components/HistoryView.jsx` | 6 | 473 | 642 | 1.3% | 0.54% |
| 5 | `src/shell/root.tsx` | `src/components/TestEngine.jsx` | 6 | 1319 | 1926 | 0.5% | 0.19% |
| 6 | `src/screens/completion/Completion.tsx` | `src/components/TestEngine.jsx` | 5 | 212 | 1926 | 2.4% | 0.23% |
| 7 | `src/screens/results/Scoring.tsx` | `src/components/TestEngine.jsx` | 5 | 691 | 1926 | 0.7% | 0.19% |
| 8 | `src/components/Menu.tsx` | `src/components/TestEngine.jsx` | 4 | 146 | 1926 | 2.7% | 0.19% |
| 9 | `src/screens/completion/Completion.tsx` | `src/components/HistoryView.jsx` | 4 | 212 | 642 | 1.9% | 0.47% |
| 10 | `src/screens/frame/DirectionsPanel.tsx` | `src/components/TestEngine.jsx` | 4 | 258 | 1926 | 1.6% | 0.18% |

#### Digital-SAT-simulator-client, N12 by containment

| # | Our file | Reference file | Shared fp | Our fp | Ref fp | Containment | Jaccard |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | `e2e/visual-coverage.spec.ts` | `.storybook/main.ts` | 2 | 825 | 8 | 25.0% | 0.24% |
| 2 | `scripts/native-inventory-notices.test.mjs` | `src/stories/Simulator.stories.tsx` | 6 | 640 | 25 | 24.0% | 0.91% |
| 3 | `e2e/support/requirements.ts` | `src/service/apis/user.type.ts` | 4 | 237 | 17 | 23.5% | 1.60% |
| 4 | `e2e/sweep/plan.ts` | `src/service/apis/user.type.ts` | 4 | 300 | 17 | 23.5% | 1.28% |
| 5 | `e2e/reader-workspace.spec.ts` | `src/utils/storage.tsx` | 2 | 645 | 9 | 22.2% | 0.31% |
| 6 | `e2e/support/flow.ts` | `src/utils/storage.tsx` | 2 | 646 | 9 | 22.2% | 0.31% |
| 7 | `scripts/desktop-alpine/matrix/probe.mjs` | `src/stories/Simulator.stories.tsx` | 5 | 1406 | 25 | 20.0% | 0.35% |
| 8 | `scripts/e2e-harness.test.ts` | `src/stories/Simulator.stories.tsx` | 5 | 213 | 25 | 20.0% | 2.15% |
| 9 | `scripts/gen.mjs` | `src/stories/Simulator.stories.tsx` | 5 | 220 | 25 | 20.0% | 2.08% |
| 10 | `scripts/native-inventory-bundle.mjs` | `src/stories/Simulator.stories.tsx` | 5 | 455 | 25 | 20.0% | 1.05% |

#### Digital-SAT-simulator-client, X8 by shared fingerprints

| # | Our file | Reference file | Shared fp | Our fp | Ref fp | Containment | Jaccard |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | `src/gallery/Gallery.tsx` | `src/components/ReviewTable.Popup.tsx` | 7 | 1424 | 183 | 3.8% | 0.44% |
| 2 | `src/screens/more/MoreTools.tsx` | `src/components/Editor.tsx` | 7 | 698 | 588 | 1.2% | 0.55% |
| 3 | `src/gallery/Gallery.tsx` | `src/components/Editor.tsx` | 6 | 1424 | 588 | 1.0% | 0.30% |
| 4 | `src/screens/annotate/AnnotationSheet.tsx` | `src/components/Simulator.Header.Toolbox.tsx` | 5 | 425 | 72 | 6.9% | 1.02% |
| 5 | `src/screens/more/MoreTools.tsx` | `src/components/ReviewTable.tsx` | 5 | 698 | 309 | 1.6% | 0.50% |
| 6 | `src/screens/results/Summary.tsx` | `src/components/Editor.tsx` | 5 | 463 | 588 | 1.1% | 0.48% |
| 7 | `src/gallery/Gallery.tsx` | `src/components/Home.Teacher.StudentTable.tsx` | 4 | 1424 | 248 | 1.6% | 0.24% |
| 8 | `src/render/Blocks.tsx` | `src/components/Home.Teacher.StudentTable.tsx` | 4 | 473 | 248 | 1.6% | 0.56% |
| 9 | `src/screens/more/MoreTools.tsx` | `src/components/Home.Teacher.StudentTable.tsx` | 4 | 698 | 248 | 1.6% | 0.42% |
| 10 | `src/gallery/Gallery.tsx` | `src/components/ReviewTable.tsx` | 4 | 1424 | 309 | 1.3% | 0.23% |

The N12 lists are led by pairs in which one file is very small (8 to 25 fingerprints), so that one to six shared fingerprints already give a high containment. Eighteen of these top-ten pairs fall below the threshold of the next section. I read their matched runs as well; all are the idioms listed there.

## Pairs above the threshold

**Threshold.** A pair is listed when any of these holds:

- X8: at least 4 shared fingerprints, or containment of at least 5% where the smaller file has at least 8 fingerprints;
- N25: at least 2 shared fingerprints;
- N12: containment of at least 15% with at least 3 shared fingerprints, where the smaller file has at least 8 fingerprints.

The threshold is set well below the level the sensitivity check produced, so that it over-selects.

**Result.** 172 pairs are above the threshold: 43 for cyanbook, 25 for digital-sat-simulator and 104 for Digital-SAT-simulator-client. **None is concerning.** 51 are generic idiom and 121 are independent.

**How each verdict was reached.** For every listed pair I extracted every matched run in the passes that triggered it and in X8, and read both sides. The runs were then grouped by the reference region they hit, since one small region is often matched by many of our files. Each run was assigned a reason code; none was left unassigned.

- **independent:** the pair has no run of 8 identical tokens. The match exists only after normalisation, and the names, module paths, keys and strings on the two sides are different.
- **generic idiom:** the pair shares at least one run of 8 identical tokens, and every such run is language or framework boilerplate from the list below.
- **concerning:** a shared run that carries the reference's own names, strings, comments, logic or layout. No pair has one.

The longest identical run in any listed pair is 16 tokens. The longest normalised run is 48 tokens, and it is a list of boolean state declarations with different names.

| Code | What the matched runs are |
|---|---|
| I | Lists of import statements. Same statement shape; the modules and bindings differ. |
| H | Hook preludes: state, ref and effect declarations, effect dependency arrays and clean-up returns. |
| J | JSX or HTML tag sequences: runs of closing tags, table scaffolding, a button's attribute list, a list of props passed to a child. |
| O | Object or array literals: `key: value` lists and arrays of strings. Same shape; keys and values differ. |
| T | TypeScript member lists in a type (`name: type;` repeated). |
| E | Module-path idiom (the standard way to get a script's own folder in an ES module) and pretty-printed JSON writes. |
| F | Control-flow skeletons: a destructuring `for … of` loop header, an arrow-function opening or closing. |
| A | A call into a browser or built-in API: prevent default, remove a listener, clear an interval, read the selection, sort with a comparator. |
| C | CSS reset declarations: universal `box-sizing`, zero margin and padding, full width and height. |
| K | Compiler option keys in `tsconfig.json`. |

Our paths are relative to `app/`. "Triggered by" names the passes whose threshold the pair met.

| # | Project | Our file | Reference file | Triggered by | N12 shared (containment) | N25 shared | X8 shared | Longest exact run (tokens) | Longest normalised run (tokens) | Verdict | Reasons |
|---:|---|---|---|---|---:|---:|---:|---:|---:|---|---|
| 1 | cyanbook | `desktop-smoke/checks.test.mjs` | `scripts/createJSONSchemas.ts` | N12 | 4 (16.0%) | 0 | 0 | 8 | 31 | generic idiom | I F |
| 2 | cyanbook | `desktop-smoke/harness.mjs` | `scripts/createJSONSchemas.ts` | N12 | 5 (20.0%) | 0 | 0 | 9 | 24 | generic idiom | I E |
| 3 | cyanbook | `desktop-smoke/smoke.mjs` | `scripts/createJSONSchemas.ts` | N12+X8 | 8 (32.0%) | 1 | 3 | 14 | 34 | generic idiom | I E |
| 4 | cyanbook | `e2e/annotate.spec.ts` | `src/app/fonts.ts` | N12 | 3 (37.5%) | 0 | 0 | 0 | 20 | independent | O |
| 5 | cyanbook | `e2e/annotations.spec.ts` | `src/app/fonts.ts` | N12 | 3 (37.5%) | 0 | 0 | 0 | 14 | independent | O |
| 6 | cyanbook | `e2e/break.spec.ts` | `src/app/fonts.ts` | N12 | 3 (37.5%) | 0 | 0 | 0 | 20 | independent | O |
| 7 | cyanbook | `e2e/completion.spec.ts` | `scripts/createJSONSchemas.ts` | N12 | 7 (28.0%) | 1 | 0 | 0 | 34 | independent | I O |
| 8 | cyanbook | `e2e/completion.spec.ts` | `src/app/fonts.ts` | N12 | 3 (37.5%) | 0 | 0 | 0 | 14 | independent | O |
| 9 | cyanbook | `e2e/directions.spec.ts` | `src/app/fonts.ts` | N12 | 3 (37.5%) | 0 | 0 | 0 | 20 | independent | O |
| 10 | cyanbook | `e2e/eliminator.spec.ts` | `src/app/fonts.ts` | N12 | 4 (50.0%) | 0 | 0 | 0 | 20 | independent | O |
| 11 | cyanbook | `e2e/fixtures.ts` | `scripts/createJSONSchemas.ts` | N12 | 4 (16.0%) | 0 | 0 | 0 | 21 | independent | I O |
| 12 | cyanbook | `e2e/frame.spec.ts` | `scripts/createJSONSchemas.ts` | N12+N25 | 6 (24.0%) | 2 | 0 | 0 | 34 | independent | I O |
| 13 | cyanbook | `e2e/frame.spec.ts` | `src/app/fonts.ts` | N12 | 3 (37.5%) | 0 | 0 | 0 | 20 | independent | O |
| 14 | cyanbook | `e2e/gallery.spec.ts` | `scripts/createJSONSchemas.ts` | N12 | 7 (28.0%) | 0 | 0 | 0 | 25 | independent | O I F |
| 15 | cyanbook | `e2e/more.spec.ts` | `src/app/fonts.ts` | N12 | 3 (37.5%) | 0 | 0 | 0 | 20 | independent | O |
| 16 | cyanbook | `e2e/navigator.spec.ts` | `src/app/fonts.ts` | N12 | 3 (37.5%) | 0 | 0 | 0 | 20 | independent | O |
| 17 | cyanbook | `e2e/offline-subset.spec.ts` | `scripts/createJSONSchemas.ts` | N12 | 4 (16.0%) | 0 | 0 | 0 | 24 | independent | I |
| 18 | cyanbook | `e2e/question.spec.ts` | `src/app/fonts.ts` | N12 | 3 (37.5%) | 0 | 0 | 0 | 22 | independent | O |
| 19 | cyanbook | `e2e/reader-split.spec.ts` | `scripts/createJSONSchemas.ts` | N12 | 5 (20.0%) | 1 | 0 | 0 | 33 | independent | I O F A |
| 20 | cyanbook | `e2e/reader-workspace.spec.ts` | `src/app/fonts.ts` | N12 | 3 (37.5%) | 0 | 0 | 0 | 16 | independent | O |
| 21 | cyanbook | `e2e/summarize.mjs` | `scripts/createJSONSchemas.ts` | N12 | 4 (16.0%) | 0 | 0 | 0 | 27 | independent | I |
| 22 | cyanbook | `e2e/timer.spec.ts` | `scripts/createJSONSchemas.ts` | N12 | 5 (20.0%) | 0 | 0 | 0 | 27 | independent | I O |
| 23 | cyanbook | `e2e/timer.spec.ts` | `src/app/fonts.ts` | N12 | 3 (37.5%) | 0 | 0 | 0 | 22 | independent | O |
| 24 | cyanbook | `e2e/workspace.spec.ts` | `src/app/fonts.ts` | N12 | 3 (37.5%) | 0 | 0 | 0 | 20 | independent | O |
| 25 | cyanbook | `eslint-rules/module-boundaries.js` | `src/app/fonts.ts` | N12 | 4 (50.0%) | 0 | 0 | 0 | 21 | independent | O |
| 26 | cyanbook | `scripts/check-desktop-config.mjs` | `scripts/createJSONSchemas.ts` | X8 | 1 (4.0%) | 0 | 2 | 11 | 0 | generic idiom | E |
| 27 | cyanbook | `scripts/check-desktop-config.test.mjs` | `scripts/createJSONSchemas.ts` | N12 | 4 (16.0%) | 1 | 1 | 11 | 34 | generic idiom | I O E |
| 28 | cyanbook | `scripts/desktop-alpine/licence-policy.json` | `src/app/fonts.ts` | N12 | 3 (37.5%) | 0 | 0 | 0 | 19 | independent | O |
| 29 | cyanbook | `scripts/desktop-alpine/release-evidence.mjs` | `scripts/createJSONSchemas.ts` | N12 | 5 (20.0%) | 0 | 0 | 9 | 24 | generic idiom | I E |
| 30 | cyanbook | `scripts/e2e-harness.test.ts` | `scripts/createJSONSchemas.ts` | N12 | 4 (16.0%) | 1 | 0 | 8 | 28 | generic idiom | I O F |
| 31 | cyanbook | `scripts/fonts.test.ts` | `scripts/createJSONSchemas.ts` | N12 | 4 (16.0%) | 1 | 0 | 0 | 30 | independent | I O E |
| 32 | cyanbook | `scripts/native-archive.mjs` | `scripts/createJSONSchemas.ts` | N12 | 4 (16.0%) | 0 | 0 | 0 | 26 | independent | I |
| 33 | cyanbook | `scripts/native-inventory.mjs` | `scripts/createJSONSchemas.ts` | X8 | 2 (8.0%) | 0 | 2 | 12 | 0 | generic idiom | E |
| 34 | cyanbook | `scripts/native-inventory.test.mjs` | `src/app/fonts.ts` | N12 | 4 (50.0%) | 0 | 0 | 0 | 18 | independent | O |
| 35 | cyanbook | `scripts/read-package.ts` | `scripts/createJSONSchemas.ts` | N12 | 4 (16.0%) | 1 | 0 | 0 | 32 | independent | I |
| 36 | cyanbook | `scripts/release.test.ts` | `scripts/createJSONSchemas.ts` | N12 | 6 (24.0%) | 1 | 0 | 0 | 36 | independent | I O |
| 37 | cyanbook | `scripts/released.ts` | `scripts/createJSONSchemas.ts` | N12 | 5 (20.0%) | 0 | 0 | 0 | 23 | independent | I |
| 38 | cyanbook | `scripts/shell.test.ts` | `scripts/createJSONSchemas.ts` | N12 | 4 (16.0%) | 0 | 0 | 0 | 28 | independent | I O |
| 39 | cyanbook | `scripts/sweep.test.ts` | `scripts/createJSONSchemas.ts` | N12 | 5 (20.0%) | 0 | 0 | 0 | 22 | independent | I O |
| 40 | cyanbook | `src/screens/frame/timer-model.test.ts` | `scripts/createJSONSchemas.ts` | N12 | 4 (16.0%) | 0 | 0 | 0 | 21 | independent | I O |
| 41 | cyanbook | `src/screens/results/Scoring.tsx` | `scripts/createJSONSchemas.ts` | N12 | 5 (20.0%) | 0 | 0 | 0 | 28 | independent | I |
| 42 | cyanbook | `src/shell/keymap.test.ts` | `scripts/createJSONSchemas.ts` | N12 | 6 (24.0%) | 1 | 0 | 9 | 36 | generic idiom | I E O |
| 43 | cyanbook | `src/shell/root.tsx` | `scripts/createJSONSchemas.ts` | N12 | 4 (16.0%) | 0 | 0 | 0 | 28 | independent | I |
| 44 | digital-sat-simulator | `src/components/Menu.tsx` | `src/components/TestEngine.jsx` | X8 | 4 (3.4%) | 0 | 4 | 10 | 0 | generic idiom | H F J |
| 45 | digital-sat-simulator | `src/components/ResponseEditor.tsx` | `src/App.jsx` | N25 | 4 (2.6%) | 2 | 1 | 9 | 31 | generic idiom | H J |
| 46 | digital-sat-simulator | `src/components/Segmented.css` | `src/index.css` | X8 | 2 (9.1%) | 0 | 2 | 11 | 0 | generic idiom | C |
| 47 | digital-sat-simulator | `src/components/SymbolPicker.tsx` | `src/components/TestEngine.jsx` | X8 | 12 (4.4%) | 1 | 4 | 11 | 0 | generic idiom | H J A F |
| 48 | digital-sat-simulator | `src/gallery/BlockGallery.tsx` | `src/components/TestEngine.jsx` | X8 | 15 (3.5%) | 0 | 4 | 11 | 0 | generic idiom | H J |
| 49 | digital-sat-simulator | `src/gallery/Gallery.tsx` | `src/components/HistoryView.jsx` | X8 | 12 (2.9%) | 0 | 13 | 14 | 0 | generic idiom | J |
| 50 | digital-sat-simulator | `src/gallery/Gallery.tsx` | `src/components/TestEngine.jsx` | N25+X8 | 19 (3.0%) | 2 | 8 | 13 | 48 | generic idiom | J H |
| 51 | digital-sat-simulator | `src/render/Blocks.tsx` | `src/components/HistoryView.jsx` | X8 | 5 (1.6%) | 0 | 6 | 14 | 0 | generic idiom | J |
| 52 | digital-sat-simulator | `src/screens/annotate/AnnotationSheet.tsx` | `src/components/TestEngine.jsx` | X8 | 9 (3.0%) | 0 | 8 | 11 | 0 | generic idiom | J H F |
| 53 | digital-sat-simulator | `src/screens/completion/Completion.css` | `src/index.css` | X8 | 0 | 0 | 2 | 11 | 0 | generic idiom | C |
| 54 | digital-sat-simulator | `src/screens/completion/Completion.tsx` | `src/components/HistoryView.jsx` | X8 | 8 (5.4%) | 0 | 4 | 11 | 0 | generic idiom | J |
| 55 | digital-sat-simulator | `src/screens/completion/Completion.tsx` | `src/components/TestEngine.jsx` | X8 | 11 (7.5%) | 0 | 5 | 12 | 0 | generic idiom | J H |
| 56 | digital-sat-simulator | `src/screens/frame/DirectionsPanel.tsx` | `src/components/TestEngine.jsx` | X8 | 9 (5.1%) | 0 | 4 | 13 | 0 | generic idiom | F J H A |
| 57 | digital-sat-simulator | `src/screens/frame/TimeUp.tsx` | `src/components/DrillResults.jsx` | X8 | 0 | 0 | 3 | 12 | 0 | generic idiom | J |
| 58 | digital-sat-simulator | `src/screens/frame/TimeUp.tsx` | `src/components/HistoryView.jsx` | X8 | 0 | 0 | 3 | 13 | 0 | generic idiom | J |
| 59 | digital-sat-simulator | `src/screens/frame/TimeUp.tsx` | `src/components/MainMenu.jsx` | X8 | 0 | 0 | 3 | 11 | 0 | generic idiom | J |
| 60 | digital-sat-simulator | `src/screens/navigator/Navigator.tsx` | `src/components/MainMenu.jsx` | X8 | 6 (3.3%) | 0 | 4 | 15 | 0 | generic idiom | J H |
| 61 | digital-sat-simulator | `src/screens/results/ResultsScreen.tsx` | `src/components/HistoryView.jsx` | X8 | 4 (1.8%) | 0 | 4 | 11 | 0 | generic idiom | J |
| 62 | digital-sat-simulator | `src/screens/results/ResultsScreen.tsx` | `src/components/TestEngine.jsx` | X8 | 6 (2.7%) | 0 | 4 | 10 | 0 | generic idiom | J |
| 63 | digital-sat-simulator | `src/screens/results/Scoring.tsx` | `src/components/TestEngine.jsx` | X8 | 9 (2.1%) | 0 | 5 | 11 | 0 | generic idiom | J H |
| 64 | digital-sat-simulator | `src/screens/results/Summary.tsx` | `src/components/HistoryView.jsx` | X8 | 4 (1.6%) | 0 | 4 | 14 | 0 | generic idiom | J |
| 65 | digital-sat-simulator | `src/screens/setup/SetupScreen.tsx` | `src/components/TestEngine.jsx` | X8 | 12 (4.6%) | 0 | 4 | 12 | 0 | generic idiom | J H A |
| 66 | digital-sat-simulator | `src/shell/root.tsx` | `src/App.jsx` | X8 | 7 (4.6%) | 1 | 4 | 9 | 0 | generic idiom | H |
| 67 | digital-sat-simulator | `src/shell/root.tsx` | `src/components/TestEngine.jsx` | X8 | 17 (1.9%) | 1 | 6 | 13 | 0 | generic idiom | H A F |
| 68 | digital-sat-simulator | `src/styles/base.css` | `src/index.css` | X8 | 0 | 0 | 2 | 15 | 0 | generic idiom | C |
| 69 | Digital-SAT-simulator-client | `desktop-smoke/checks.test.mjs` | `mocks/mockDB/exams.ts` | N12 | 4 (15.4%) | 0 | 0 | 0 | 20 | independent | O |
| 70 | Digital-SAT-simulator-client | `desktop-smoke/checks.test.mjs` | `src/stories/Simulator.stories.tsx` | N12 | 4 (16.0%) | 0 | 0 | 0 | 22 | independent | I |
| 71 | Digital-SAT-simulator-client | `desktop-smoke/cli.test.mjs` | `src/stories/Simulator.stories.tsx` | N12 | 4 (16.0%) | 0 | 0 | 0 | 26 | independent | I F |
| 72 | Digital-SAT-simulator-client | `desktop-smoke/driver.mjs` | `src/main.tsx` | N25 | 2 (9.5%) | 2 | 0 | 0 | 37 | independent | I |
| 73 | Digital-SAT-simulator-client | `desktop-smoke/fake-app.mjs` | `mocks/mockDB/exams.ts` | N12 | 5 (19.2%) | 0 | 0 | 0 | 31 | independent | O |
| 74 | Digital-SAT-simulator-client | `desktop-smoke/harness.mjs` | `src/main.tsx` | N25 | 2 (9.5%) | 2 | 0 | 0 | 29 | independent | I |
| 75 | Digital-SAT-simulator-client | `desktop-smoke/probes.mjs` | `src/pages/review.tsx` | N25 | 2 (2.4%) | 3 | 0 | 0 | 45 | independent | O |
| 76 | Digital-SAT-simulator-client | `desktop-smoke/smoke.mjs` | `src/main.tsx` | N25 | 2 (9.5%) | 3 | 0 | 0 | 36 | independent | I |
| 77 | Digital-SAT-simulator-client | `desktop-smoke/smoke.mjs` | `src/stories/Simulator.stories.tsx` | N12 | 4 (16.0%) | 0 | 0 | 0 | 26 | independent | I O |
| 78 | Digital-SAT-simulator-client | `desktop-smoke/support.test.mjs` | `mocks/mockDB/users.ts` | N12 | 3 (16.7%) | 0 | 0 | 0 | 20 | independent | O |
| 79 | Digital-SAT-simulator-client | `e2e/blocks.spec.ts` | `src/main.tsx` | N25 | 2 (9.5%) | 2 | 0 | 0 | 29 | independent | I |
| 80 | Digital-SAT-simulator-client | `e2e/blocks.spec.ts` | `src/pages/review.tsx` | N25 | 4 (4.8%) | 2 | 0 | 0 | 30 | independent | O |
| 81 | Digital-SAT-simulator-client | `e2e/directions.spec.ts` | `src/stories/Simulator.stories.tsx` | N12 | 4 (16.0%) | 0 | 0 | 0 | 23 | independent | I O |
| 82 | Digital-SAT-simulator-client | `e2e/flow-coverage.spec.ts` | `src/main.tsx` | N25 | 2 (9.5%) | 3 | 0 | 0 | 35 | independent | I |
| 83 | Digital-SAT-simulator-client | `e2e/frame.spec.ts` | `src/stories/Simulator.stories.tsx` | N12 | 4 (16.0%) | 0 | 0 | 0 | 22 | independent | O I |
| 84 | Digital-SAT-simulator-client | `e2e/harness-selftest.spec.ts` | `src/stories/Simulator.stories.tsx` | N12 | 4 (16.0%) | 0 | 0 | 0 | 22 | independent | I O |
| 85 | Digital-SAT-simulator-client | `e2e/harness.ts` | `src/service/apis/user.type.ts` | N12 | 3 (17.6%) | 0 | 0 | 0 | 20 | independent | T |
| 86 | Digital-SAT-simulator-client | `e2e/history.spec.ts` | `.storybook/preview.tsx` | N12 | 4 (17.4%) | 0 | 0 | 0 | 25 | independent | I |
| 87 | Digital-SAT-simulator-client | `e2e/history.spec.ts` | `src/stories/Simulator.stories.tsx` | N12 | 4 (16.0%) | 0 | 0 | 0 | 23 | independent | I O |
| 88 | Digital-SAT-simulator-client | `e2e/results.spec.ts` | `mocks/mockDB/exams.ts` | N12 | 4 (15.4%) | 0 | 0 | 0 | 19 | independent | O |
| 89 | Digital-SAT-simulator-client | `e2e/robustness.spec.ts` | `src/components/Simulator.hooks.ts` | N25 | 7 (2.8%) | 3 | 0 | 0 | 34 | independent | I |
| 90 | Digital-SAT-simulator-client | `e2e/sittings.spec.ts` | `src/pages/review.tsx` | N25 | 2 (2.4%) | 2 | 0 | 0 | 42 | independent | O |
| 91 | Digital-SAT-simulator-client | `e2e/support/coverage.ts` | `src/pages/review.tsx` | N12 | 4 (16.0%) | 0 | 0 | 0 | 21 | independent | I T |
| 92 | Digital-SAT-simulator-client | `e2e/support/coverage.ts` | `src/service/apis/user.type.ts` | N12 | 3 (17.6%) | 0 | 0 | 0 | 25 | independent | T |
| 93 | Digital-SAT-simulator-client | `e2e/support/dist.ts` | `src/service/apis/user.type.ts` | N12 | 3 (17.6%) | 0 | 0 | 0 | 30 | independent | T |
| 94 | Digital-SAT-simulator-client | `e2e/support/requirements.ts` | `src/service/apis/user.type.ts` | N12 | 4 (23.5%) | 0 | 0 | 0 | 23 | independent | T |
| 95 | Digital-SAT-simulator-client | `e2e/support/storage.ts` | `src/main.tsx` | N25 | 2 (9.5%) | 2 | 0 | 0 | 30 | independent | I |
| 96 | Digital-SAT-simulator-client | `e2e/sweep/plan.ts` | `src/service/apis/user.type.ts` | N12 | 4 (23.5%) | 0 | 0 | 0 | 24 | independent | T |
| 97 | Digital-SAT-simulator-client | `e2e/sweep/report.ts` | `.storybook/preview.tsx` | N12 | 4 (17.4%) | 0 | 0 | 0 | 29 | independent | I |
| 98 | Digital-SAT-simulator-client | `e2e/tools-coverage.spec.ts` | `mocks/mockDB/users.ts` | N12 | 3 (16.7%) | 0 | 0 | 0 | 19 | independent | O |
| 99 | Digital-SAT-simulator-client | `e2e/visual-coverage.spec.ts` | `src/pages/review.tsx` | N25 | 2 (2.4%) | 3 | 0 | 0 | 33 | independent | O |
| 100 | Digital-SAT-simulator-client | `scripts/check-no-python-native.test.mjs` | `src/pages/home.tsx` | N25 | 6 (9.5%) | 2 | 0 | 0 | 37 | independent | I |
| 101 | Digital-SAT-simulator-client | `scripts/check-no-python-native.test.mjs` | `src/stories/Simulator.stories.tsx` | N12 | 4 (16.0%) | 1 | 0 | 0 | 25 | independent | I |
| 102 | Digital-SAT-simulator-client | `scripts/check-release-content.test.mjs` | `src/stories/Simulator.stories.tsx` | N12 | 4 (16.0%) | 0 | 0 | 0 | 15 | independent | I |
| 103 | Digital-SAT-simulator-client | `scripts/desktop-alpine/matrix/print-check.test.mjs` | `src/stories/Simulator.stories.tsx` | N12 | 4 (16.0%) | 0 | 0 | 0 | 15 | independent | I F |
| 104 | Digital-SAT-simulator-client | `scripts/desktop-alpine/matrix/probe.mjs` | `src/stories/Simulator.stories.tsx` | N12 | 5 (20.0%) | 1 | 0 | 0 | 36 | independent | I |
| 105 | Digital-SAT-simulator-client | `scripts/desktop-alpine/release-evidence.mjs` | `src/main.tsx` | N25 | 2 (9.5%) | 2 | 0 | 0 | 29 | independent | I |
| 106 | Digital-SAT-simulator-client | `scripts/desktop-alpine/tests/release-launch.test.mjs` | `src/stories/Simulator.stories.tsx` | N12 | 4 (16.0%) | 0 | 0 | 0 | 19 | independent | I F |
| 107 | Digital-SAT-simulator-client | `scripts/desktop-ci/release.test.mjs` | `src/pages/exam.tsx` | N12 | 8 (16.3%) | 1 | 0 | 0 | 32 | independent | I |
| 108 | Digital-SAT-simulator-client | `scripts/desktop-ci/release.test.mjs` | `src/pages/home.tsx` | N25 | 8 (12.7%) | 2 | 0 | 0 | 39 | independent | I |
| 109 | Digital-SAT-simulator-client | `scripts/e2e-harness.test.ts` | `src/stories/Simulator.stories.tsx` | N12 | 5 (20.0%) | 0 | 0 | 0 | 22 | independent | I O F |
| 110 | Digital-SAT-simulator-client | `scripts/fonts.d.mts` | `src/service/apis/user.type.ts` | N12 | 3 (17.6%) | 0 | 0 | 0 | 29 | independent | T |
| 111 | Digital-SAT-simulator-client | `scripts/gen.mjs` | `src/stories/Simulator.stories.tsx` | N12 | 5 (20.0%) | 1 | 0 | 0 | 25 | independent | O I |
| 112 | Digital-SAT-simulator-client | `scripts/icons.d.mts` | `src/service/apis/user.type.ts` | N12 | 3 (17.6%) | 0 | 0 | 0 | 25 | independent | T |
| 113 | Digital-SAT-simulator-client | `scripts/keymap.mjs` | `mocks/mockDB/users.ts` | N12 | 3 (16.7%) | 0 | 0 | 0 | 19 | independent | O |
| 114 | Digital-SAT-simulator-client | `scripts/native-archive.mjs` | `src/pages/exam.tsx` | N12 | 8 (16.3%) | 0 | 0 | 0 | 25 | independent | I |
| 115 | Digital-SAT-simulator-client | `scripts/native-inventory-bundle.mjs` | `src/pages/home.tsx` | N25 | 5 (7.9%) | 3 | 0 | 0 | 43 | independent | I |
| 116 | Digital-SAT-simulator-client | `scripts/native-inventory-bundle.mjs` | `src/stories/Simulator.stories.tsx` | N12+N25 | 5 (20.0%) | 2 | 0 | 0 | 40 | independent | I |
| 117 | Digital-SAT-simulator-client | `scripts/native-inventory-cargo.test.mjs` | `src/pages/home.tsx` | N25 | 5 (7.9%) | 2 | 0 | 0 | 48 | independent | I |
| 118 | Digital-SAT-simulator-client | `scripts/native-inventory-cargo.test.mjs` | `src/stories/Simulator.stories.tsx` | N12 | 5 (20.0%) | 1 | 0 | 0 | 39 | independent | I |
| 119 | Digital-SAT-simulator-client | `scripts/native-inventory-crates.mjs` | `src/stories/Simulator.stories.tsx` | N12 | 4 (16.0%) | 0 | 0 | 0 | 27 | independent | I |
| 120 | Digital-SAT-simulator-client | `scripts/native-inventory-notices.test.mjs` | `src/stories/Simulator.stories.tsx` | N12 | 6 (24.0%) | 0 | 0 | 0 | 22 | independent | I O |
| 121 | Digital-SAT-simulator-client | `scripts/native-inventory-rust-notices.mjs` | `src/main.tsx` | N12 | 4 (19.0%) | 1 | 0 | 0 | 27 | independent | I |
| 122 | Digital-SAT-simulator-client | `scripts/native-inventory-rust-notices.mjs` | `src/stories/Simulator.stories.tsx` | N12+N25 | 4 (16.0%) | 2 | 0 | 0 | 30 | independent | I |
| 123 | Digital-SAT-simulator-client | `scripts/native-inventory.mjs` | `src/stories/Simulator.stories.tsx` | N12+N25 | 4 (16.0%) | 2 | 0 | 0 | 29 | independent | I |
| 124 | Digital-SAT-simulator-client | `scripts/native-inventory.test.mjs` | `mocks/mockDB/users.ts` | N12 | 3 (16.7%) | 0 | 0 | 0 | 19 | independent | O |
| 125 | Digital-SAT-simulator-client | `scripts/native-inventory.test.mjs` | `src/pages/home.tsx` | N25 | 6 (9.5%) | 2 | 0 | 0 | 37 | independent | I |
| 126 | Digital-SAT-simulator-client | `scripts/native-inventory.test.mjs` | `src/stories/Simulator.stories.tsx` | N12 | 4 (16.0%) | 1 | 0 | 0 | 25 | independent | I O |
| 127 | Digital-SAT-simulator-client | `scripts/read-package.ts` | `.storybook/preview.tsx` | N12 | 4 (17.4%) | 0 | 0 | 0 | 22 | independent | I |
| 128 | Digital-SAT-simulator-client | `scripts/sweep.test.ts` | `.storybook/preview.tsx` | N12 | 4 (17.4%) | 0 | 0 | 0 | 29 | independent | I |
| 129 | Digital-SAT-simulator-client | `src/components/ResponseEditor.tsx` | `src/pages/review.tsx` | N25 | 3 (3.6%) | 2 | 0 | 0 | 42 | independent | O |
| 130 | Digital-SAT-simulator-client | `src/components/reveal.ts` | `src/service/apis/user.type.ts` | N12 | 3 (17.6%) | 0 | 0 | 0 | 19 | independent | T |
| 131 | Digital-SAT-simulator-client | `src/content/loader.ts` | `src/service/apis/user.type.ts` | N12 | 3 (17.6%) | 0 | 0 | 0 | 24 | independent | T |
| 132 | Digital-SAT-simulator-client | `src/contracts/session.ts` | `src/service/apis/user.type.ts` | N12 | 3 (17.6%) | 0 | 0 | 0 | 25 | independent | T |
| 133 | Digital-SAT-simulator-client | `src/editor/controller.ts` | `tailwind.config.js` | N12 | 3 (17.6%) | 0 | 0 | 0 | 16 | independent | O |
| 134 | Digital-SAT-simulator-client | `src/editor/editor.test.ts` | `.storybook/preview.tsx` | N12 | 4 (17.4%) | 0 | 0 | 0 | 22 | independent | I |
| 135 | Digital-SAT-simulator-client | `src/gallery/BlockGallery.tsx` | `src/service/apis/user.type.ts` | N12 | 3 (17.6%) | 0 | 0 | 0 | 19 | independent | T |
| 136 | Digital-SAT-simulator-client | `src/gallery/Gallery.tsx` | `.storybook/preview.tsx` | N12 | 4 (17.4%) | 0 | 0 | 0 | 17 | independent | J I |
| 137 | Digital-SAT-simulator-client | `src/gallery/Gallery.tsx` | `src/components/Editor.tsx` | X8 | 16 (4.3%) | 0 | 6 | 15 | 0 | generic idiom | J H |
| 138 | Digital-SAT-simulator-client | `src/gallery/Gallery.tsx` | `src/components/Home.Teacher.StudentTable.tsx` | X8 | 10 (5.9%) | 0 | 4 | 16 | 0 | generic idiom | J |
| 139 | Digital-SAT-simulator-client | `src/gallery/Gallery.tsx` | `src/components/Layout.Header.tsx` | N12 | 5 (15.2%) | 0 | 1 | 11 | 19 | generic idiom | J I |
| 140 | Digital-SAT-simulator-client | `src/gallery/Gallery.tsx` | `src/components/ReviewTable.Popup.tsx` | X8 | 9 (6.9%) | 0 | 7 | 11 | 0 | generic idiom | J H |
| 141 | Digital-SAT-simulator-client | `src/gallery/Gallery.tsx` | `src/components/ReviewTable.tsx` | X8 | 8 (4.0%) | 0 | 4 | 14 | 0 | generic idiom | J H |
| 142 | Digital-SAT-simulator-client | `src/gallery/Gallery.tsx` | `src/components/Simulator.Review.tsx` | N12 | 7 (17.9%) | 0 | 2 | 10 | 21 | generic idiom | J |
| 143 | Digital-SAT-simulator-client | `src/gallery/editor-lab.tsx` | `mocks/api/user.ts` | N25 | 4 (5.4%) | 2 | 0 | 0 | 42 | independent | I |
| 144 | Digital-SAT-simulator-client | `src/gallery/editor-lab.tsx` | `src/components/Simulator.tsx` | N25 | 4 (7.4%) | 2 | 0 | 0 | 40 | independent | I |
| 145 | Digital-SAT-simulator-client | `src/gallery/editor-lab.tsx` | `src/pages/exam.tsx` | N25 | 4 (8.2%) | 2 | 0 | 0 | 42 | independent | I |
| 146 | Digital-SAT-simulator-client | `src/render/Blocks.tsx` | `src/components/Home.Teacher.StudentTable.tsx` | X8 | 3 (1.8%) | 0 | 4 | 16 | 0 | generic idiom | J |
| 147 | Digital-SAT-simulator-client | `src/screens/annotate/AnnotationSheet.tsx` | `src/components/ReviewTable.tsx` | X8 | 3 (1.5%) | 0 | 4 | 11 | 0 | generic idiom | H J F |
| 148 | Digital-SAT-simulator-client | `src/screens/annotate/AnnotationSheet.tsx` | `src/components/Simulator.Header.Toolbox.tsx` | X8 | 0 | 0 | 5 | 10 | 0 | generic idiom | A J H |
| 149 | Digital-SAT-simulator-client | `src/screens/frame/TimeUp.tsx` | `src/components/ReviewTable.Popup.tsx` | X8 | 0 | 0 | 3 | 10 | 0 | generic idiom | J |
| 150 | Digital-SAT-simulator-client | `src/screens/frame/TimeUp.tsx` | `src/components/Simulator.Footer.Popup.tsx` | X8 | 0 | 0 | 3 | 9 | 0 | generic idiom | J |
| 151 | Digital-SAT-simulator-client | `src/screens/frame/break.test.ts` | `.storybook/preview.tsx` | N12 | 4 (17.4%) | 0 | 0 | 0 | 21 | independent | I |
| 152 | Digital-SAT-simulator-client | `src/screens/frame/break.test.ts` | `src/stories/Simulator.stories.tsx` | N12 | 4 (16.0%) | 0 | 0 | 0 | 19 | independent | I F O |
| 153 | Digital-SAT-simulator-client | `src/screens/more/MoreTools.tsx` | `src/components/Editor.tsx` | X8 | 15 (4.0%) | 0 | 7 | 15 | 0 | generic idiom | H J F |
| 154 | Digital-SAT-simulator-client | `src/screens/more/MoreTools.tsx` | `src/components/Home.Teacher.StudentTable.tsx` | X8 | 11 (6.5%) | 0 | 4 | 16 | 0 | generic idiom | J H |
| 155 | Digital-SAT-simulator-client | `src/screens/more/MoreTools.tsx` | `src/components/ReviewTable.tsx` | X8 | 7 (3.5%) | 0 | 5 | 14 | 0 | generic idiom | H J |
| 156 | Digital-SAT-simulator-client | `src/screens/question/QuestionPane.test.ts` | `.storybook/preview.tsx` | N12 | 4 (17.4%) | 0 | 0 | 0 | 21 | independent | I |
| 157 | Digital-SAT-simulator-client | `src/screens/results/Review.tsx` | `.storybook/preview.tsx` | N12 | 4 (17.4%) | 0 | 0 | 0 | 21 | independent | I J |
| 158 | Digital-SAT-simulator-client | `src/screens/results/Review.tsx` | `src/main.tsx` | N12 | 4 (19.0%) | 0 | 0 | 0 | 23 | independent | J I |
| 159 | Digital-SAT-simulator-client | `src/screens/results/Summary.tsx` | `src/components/Editor.tsx` | X8 | 4 (1.6%) | 0 | 5 | 15 | 0 | generic idiom | J H |
| 160 | Digital-SAT-simulator-client | `src/screens/results/model.test.ts` | `mocks/mockDB/exams.ts` | N12 | 5 (19.2%) | 1 | 0 | 0 | 34 | independent | O |
| 161 | Digital-SAT-simulator-client | `src/screens/results/model.test.ts` | `src/stories/Simulator.stories.tsx` | N12 | 4 (16.0%) | 0 | 0 | 0 | 15 | independent | O I F |
| 162 | Digital-SAT-simulator-client | `src/shell/annotate.test.ts` | `mocks/api/user.ts` | N25 | 4 (5.4%) | 2 | 0 | 0 | 44 | independent | I |
| 163 | Digital-SAT-simulator-client | `src/shell/annotate.test.ts` | `src/components/Simulator.tsx` | N25 | 4 (7.4%) | 2 | 0 | 0 | 40 | independent | I |
| 164 | Digital-SAT-simulator-client | `src/shell/annotate.test.ts` | `src/pages/exam.tsx` | N25 | 4 (8.2%) | 2 | 0 | 0 | 47 | independent | I |
| 165 | Digital-SAT-simulator-client | `src/shell/app.test.ts` | `src/main.tsx` | N25 | 2 (9.5%) | 2 | 0 | 0 | 29 | independent | I |
| 166 | Digital-SAT-simulator-client | `src/shell/root.tsx` | `.storybook/preview.tsx` | N12 | 4 (17.4%) | 0 | 0 | 0 | 29 | independent | I |
| 167 | Digital-SAT-simulator-client | `src/shell/root.tsx` | `mocks/api/user.ts` | N25 | 4 (5.4%) | 2 | 0 | 0 | 40 | independent | I |
| 168 | Digital-SAT-simulator-client | `src/shell/root.tsx` | `src/components/Simulator.tsx` | N25 | 5 (9.3%) | 2 | 0 | 0 | 36 | independent | I |
| 169 | Digital-SAT-simulator-client | `src/shell/root.tsx` | `src/main.tsx` | N25 | 3 (14.3%) | 2 | 0 | 0 | 38 | independent | I |
| 170 | Digital-SAT-simulator-client | `src/shell/root.tsx` | `src/pages/exam.tsx` | N25 | 4 (8.2%) | 2 | 0 | 8 | 43 | generic idiom | I H |
| 171 | Digital-SAT-simulator-client | `src/shell/root.tsx` | `src/pages/review.tsx` | N25 | 6 (7.1%) | 2 | 0 | 0 | 43 | independent | O |
| 172 | Digital-SAT-simulator-client | `tsconfig.json` | `tsconfig.json` | X8 | 0 | 0 | 1 | 11 | 0 | generic idiom | K |

## Names

Identifiers were taken from the JavaScript and TypeScript files of both sides. *Declared* means a name that follows `const`, `let`, `var`, `function`, `class`, `type`, `interface` or `enum`, including destructured names. *Members* are object keys and type member names. *Compound* means a name of two or more words (camel case or snake case); single words such as `index`, `question` or `timer` are treated as generic terms.

| Compared sets | Measure | Ours | Theirs | Shared | Share of theirs | Jaccard |
|---|---|---:|---:|---:|---:|---:|
| ours vs cyanbook | all identifiers | 6250 | 290 | 124 | 42.8% | 1.93% |
| ours vs cyanbook | all compound | 3867 | 119 | 13 | 10.9% | 0.33% |
| ours vs cyanbook | declared | 3703 | 98 | 14 | 14.3% | 0.37% |
| ours vs cyanbook | declared compound | 1872 | 65 | 1 | 1.5% | 0.05% |
| ours vs cyanbook | members | 2467 | 67 | 30 | 44.8% | 1.20% |
| ours vs cyanbook | members compound | 1425 | 13 | 0 | 0.0% | 0.00% |
| ours vs digital-sat-simulator | all identifiers | 6250 | 718 | 287 | 40.0% | 4.30% |
| ours vs digital-sat-simulator | all compound | 3867 | 323 | 60 | 18.6% | 1.45% |
| ours vs digital-sat-simulator | declared | 3703 | 250 | 38 | 15.2% | 0.97% |
| ours vs digital-sat-simulator | declared compound | 1872 | 198 | 4 | 2.0% | 0.19% |
| ours vs digital-sat-simulator | members | 2467 | 86 | 24 | 27.9% | 0.95% |
| ours vs digital-sat-simulator | members compound | 1425 | 47 | 2 | 4.3% | 0.14% |
| ours vs Digital-SAT-simulator-client | all identifiers | 6250 | 751 | 289 | 38.5% | 4.31% |
| ours vs Digital-SAT-simulator-client | all compound | 3867 | 379 | 55 | 14.5% | 1.31% |
| ours vs Digital-SAT-simulator-client | declared | 3703 | 325 | 41 | 12.6% | 1.03% |
| ours vs Digital-SAT-simulator-client | declared compound | 1872 | 262 | 5 | 1.9% | 0.23% |
| ours vs Digital-SAT-simulator-client | members | 2467 | 132 | 49 | 37.1% | 1.92% |
| ours vs Digital-SAT-simulator-client | members compound | 1425 | 59 | 5 | 8.5% | 0.34% |
| baseline: cyanbook vs digital-sat-simulator | all identifiers | 290 | 718 | 58 | 8.1% | 6.11% |
| baseline: cyanbook vs digital-sat-simulator | declared compound | 65 | 198 | 0 | 0.0% | 0.00% |
| baseline: cyanbook vs digital-sat-simulator | members compound | 13 | 47 | 1 | 2.1% | 1.69% |
| baseline: cyanbook vs Digital-SAT-simulator-client | all identifiers | 290 | 751 | 61 | 8.1% | 6.22% |
| baseline: cyanbook vs Digital-SAT-simulator-client | declared compound | 65 | 262 | 0 | 0.0% | 0.00% |
| baseline: cyanbook vs Digital-SAT-simulator-client | members compound | 13 | 59 | 0 | 0.0% | 0.00% |
| baseline: digital-sat-simulator vs Digital-SAT-simulator-client | all identifiers | 718 | 751 | 176 | 23.4% | 13.61% |
| baseline: digital-sat-simulator vs Digital-SAT-simulator-client | declared compound | 198 | 262 | 2 | 0.8% | 0.44% |
| baseline: digital-sat-simulator vs Digital-SAT-simulator-client | members compound | 47 | 59 | 0 | 0.0% | 0.00% |

The measure that looks past generic terms is the compound one. Shared declared compound names are 1.5% to 2.0% of each project's own, with Jaccard between 0.05% and 0.23%. The two SAT clones share 0.8% with each other, at a Jaccard of 0.44%.

Every shared compound name that is not a platform or library API name:

| Project | Shared declared compound names | Shared member compound names |
|---|---|---|
| cyanbook | `PopoverAnchor` | none |
| digital-sat-simulator | `appView`, `currentIndex`, `isAnswered`, `isOpen` | `hideTimer`, `questionCount` |
| Digital-SAT-simulator-client | `ReviewPage`, `examId`, `isAnswered`, `newId`, `remainingSeconds` | `examId`, `exam_id`, `optionEliminator`, `questionNumber`, `startTime` |

Each is a plain description of what it holds, and two unrelated clones also share `isAnswered`. See F-05.

**File names.** We have 312 distinct file stems. Shared stems: 9 with cyanbook, 7 with digital-sat-simulator and 15 with Digital-SAT-simulator-client. Apart from tool-mandated names (`index`, `main`, `package`, `tsconfig`, `readme`, `.gitignore`), they are `fonts`, `layout`, `popover`, `separator`, `app`, `icon`, `annotate`, `clock`, `editor`, `exit`, `home`, `review`, `storage` and `unanswered`. The clone's dotted component naming scheme does not occur in ours. The four stems that name picture files on their side (`clock`, `exit`, `unanswered`, `annotate`) are covered by the perceptual check under Assets.

**Class names.** We have 757 class names, all in our own block-and-element scheme, for example `Navigator__title`. The clones use a utility-class framework. No class name is shared with any project.

## Structure

### The five most similar pairs

"Most similar" is taken as the most shared X8 fingerprints within the primary scope, across all projects. The element-sequence column compares the order of element and component tags in the two files by longest common subsequence; the ratio is twice the common length over the sum of the two lengths.

| Id | Our file (lines) | Reference file (lines) | N12 shared (containment) | N25 shared | X8 shared | Longest literal run | Element-sequence similarity (ours, ref, LCS, ratio) | Shared class names | Observation |
|---|---|---|---:|---:|---:|---:|---|---:|---|
| A1 | `src/gallery/Gallery.tsx` (390) | digital-sat-simulator `src/components/HistoryView.jsx` (317) | 12 (2.9%) | 0 | 13 | 14 | 225, 112, 61, 0.36 | 0 | Ours is a developer gallery page built from a dozen small components with our own class names; the reference is one results-history view. The overlap is table and nesting scaffolding. |
| A2 | `src/gallery/Gallery.tsx` (390) | digital-sat-simulator `src/components/TestEngine.jsx` (956) | 19 (3.0%) | 2 | 8 | 13 | 225, 116, 46, 0.27 | 0 | Same gallery page against a single large exam component. The overlap is runs of boolean state declarations and closing tags. |
| A3 | `src/screens/annotate/AnnotationSheet.tsx` (144) | digital-sat-simulator `src/components/TestEngine.jsx` (956) | 9 (3.0%) | 0 | 8 | 11 | 29, 116, 20, 0.28 | 0 | Our annotation sheet against the same large component. The overlap is effect boilerplate and closing tags. |
| A4 | `src/gallery/Gallery.tsx` (390) | Digital-SAT-simulator-client `src/components/ReviewTable.Popup.tsx` (162) | 9 (6.9%) | 0 | 7 | 11 | 225, 30, 24, 0.19 | 0 | Same gallery page against a review popup. The overlap is closing tags. |
| A5 | `src/screens/more/MoreTools.tsx` (276) | Digital-SAT-simulator-client `src/components/Editor.tsx` (425) | 15 (4.0%) | 0 | 7 | 15 | 61, 61, 14, 0.23 | 0 | Our tools menu and dialogs against an authoring form. The overlap is table tags and hook preludes; the two do different jobs. |
| B1 | `src/screens/navigator/Navigator.tsx` (129) | Digital-SAT-simulator-client `src/components/Simulator.Footer.Popup.tsx` (99) | 1 (1.1%) | 0 | 2 | 9 | 11, 18, 4, 0.28 | 0 | Question-menu popup. Ours composes our own Popover, Legend, QuestionGrid and Pill components and reads state from our engine hooks. The reference inlines its legend with raster images and a state-atom library. |
| B2 | `src/screens/navigator/QuestionGrid.tsx` (84) | Digital-SAT-simulator-client `src/components/Simulator.Navigator.tsx` (68) | 1 (2.0%) | 0 | 0 | 0 | 7, 4, 2, 0.36 | 0 | Grid of question cells. Ours measures rows and draws our own vector marks; the reference maps buttons with raster images. No literal overlap. |
| B3 | `src/screens/frame/BreakScreen.tsx` (60) | Digital-SAT-simulator-client `src/components/Simulator.Breaktime.tsx` (60) | 2 (2.5%) | 0 | 1 | 9 | 18, 12, 4, 0.27 | 0 | Break screen. Ours is a view model plus a semantic page (main, section, ordered list); the reference is nested layout containers with its own countdown state. |
| B4 | `src/screens/question/Choices.tsx` (153) | Digital-SAT-simulator-client `src/components/Simulator.Question.tsx` (203) | 0 (0.0%) | 0 | 0 | 8 | 14, 18, 6, 0.38 | 0 | Answer choices. Ours uses custom radio-style buttons with a separate strike control; the reference uses native form inputs in a fieldset. No shared fingerprints. |
| B5 | `src/screens/navigator/ReviewPage.tsx` (36) | Digital-SAT-simulator-client `src/components/Simulator.Review.tsx` (38) | 0 (0.0%) | 0 | 0 | 0 | 8, 15, 5, 0.43 | 0 | Review page. Both show a title, guidance and the question grid, which the workflow requires; ours reuses Legend and QuestionGrid in a card. No shared fingerprints or class names. |
| B6 | `src/screens/frame/ExamFrame.tsx` (239) | Digital-SAT-simulator-client `src/components/Simulator.Footer.tsx` (66) | 1 (1.6%) | 0 | 1 | 9 | 32, 9, 4, 0.20 | 0 | Exam frame footer. Ours is one frame component holding header, body and footer with our Separator; the reference has a separate fixed footer. |
| B7 | `src/screens/frame/ExamFrame.tsx` (239) | Digital-SAT-simulator-client `src/components/Simulator.Header.Toolbox.tsx` (73) | 0 (0.0%) | 0 | 1 | 9 | 32, 7, 1, 0.05 | 0 | Exam frame header tools. Different decomposition and tool set. |
| B8 | `src/screens/frame/Timer.tsx` (63) | Digital-SAT-simulator-client `src/components/Simulator.Header.Timer.tsx` (28) | 0 (0.0%) | 0 | 0 | 0 | 10, 4, 2, 0.29 | 0 | Timer. Ours is a stateless view over a timer model; the reference owns its timer hook. No shared fingerprints. |
| B9 | `src/screens/question/QuestionScreen.tsx` (85) | digital-sat-simulator `src/components/TestEngine.jsx` (956) | 5 (3.0%) | 0 | 0 | 8 | 9, 116, 5, 0.08 | 0 | Question screen against the monolithic exam component. Ours is a thin composition of panes. |
| B10 | `src/screens/question/QuestionPane.tsx` (60) | Digital-SAT-simulator-client `src/components/Simulator.Question.Toolbox.tsx` (70) | 0 (0.0%) | 0 | 0 | 0 | 11, 5, 1, 0.12 | 0 | Question bar. Ours composes TextButton, IconButton and Separator; the reference is two plain buttons with background images. |
| B11 | `src/screens/annotate/AnnotateTool.tsx` (223) | Digital-SAT-simulator-client `src/components/Simulator.Annotate.hooks.ts` (198) | 5 (2.5%) | 0 | 1 | 11 | 3, 1, 0, 0.00 | 0 | Annotation logic. Ours is a tool hook over our annotation model; the reference manipulates the document range directly. One shared literal fingerprint (a selection-API call). |
| B12 | `src/screens/frame/timer-model.ts` (50) | Digital-SAT-simulator-client `src/components/Simulator.hooks.ts` (278) | 0 (0.0%) | 0 | 0 | 0 | 0, 0, 0, 0.00 | 0 | Timer and section-flow model. No shared fingerprints in any pass. |

Rows A1 to A5 are the five measured pairs. Three involve our developer gallery page, which is a long list of sample markup, so I added rows B1 to B12: each pairs one of our exam-screen files with the reference file that does the same job. Those are the pairs where structural copying would show if it existed.

What the B rows show:

- **Decomposition differs.** Ours is split into small typed components over shared primitives of our own (Popover, Pill, IconButton, Separator, Legend, QuestionGrid), with screen logic in separate model files. The reference keeps markup and logic together in each file, and one clone puts the whole exam in a single component.
- **State handling differs.** Ours reads from our own engine through `useEngineState` and `useDispatch`. The references use a state-atom library or local state.
- **Element sequences differ.** The ratio is between 0.00 and 0.43. The highest, 0.43 for the review page, is 5 common tags out of 8 on our side and 15 on theirs.
- **Literal overlap is nil or trivial.** Seven of the twelve share no X8 fingerprint; the rest share 1 or 2. No class name is shared in any pair.

The similarity that remains is in what the screens do and in which order, which the two sides both take from the real exam software.

### Style sheets

We have 43 style sheets in the primary scope, 41 hand-written and 2 generated from our token and font manifests: 3,720 declarations (1,293 distinct), 916 distinct selectors and 238 custom properties. Each clone has one small global sheet and puts the rest of its styling in utility classes inside markup, so there is no sheet-to-sheet counterpart for our component sheets.

| Reference sheet | Its declarations (distinct) | Distinct declarations also in ours | Shared selectors | Shared custom-property names | Closest of our sheets (declaration Jaccard) |
|---|---:|---|---|---:|---|
| digital-sat-simulator `src/index.css` | 14 (14) | 6: `box-sizing: border-box`, `height: 100%`, `margin: 0`, `overflow: hidden`, `padding: 0`, `width: 100%` | none | 0 | `src/styles/base.css` (0.100) |
| Digital-SAT-simulator-client `src/styles/global.css` | 16 (12) | 4: `font-size: 16px` and three `font-weight` values | `body` | 0 | `src/styles/fonts.css` (0.054) |
| cyanbook `src/app/globals.css` | 179 (153) | 6: flex and grid centring declarations | `body` | 0 | `src/components/SymbolPicker.css` (0.025) |

The shared declarations are resets and centring. No custom-property name is shared, and our token names (`--sep-colour-1`, `--font-ui`) follow our own scheme.

**Separator (ruling R2).** Both SAT clones draw their dividing rules as single-colour CSS dashed borders. Ours is an SVG rule with five colour tokens and its own rhythm (`src/components/Separator.css`, `src/styles/tokens.ts:14-18` and `:84-89`). No clone has a multicolour sequence, so there is none to compare ours with. Comparison with the original belongs to C0.2.

## Data schemas

Ours: the eight schema files under `schemas/` (exam package, question-only package, blocks, item, free response, stimulus, common and manifest) and the session shape (`app/src/contracts/session.ts`). Together these have 164 distinct key names: 106 in the schemas and 63 in the session file, with 5 in both. On their side I took the keys from each project's schema, type, state and data-handling files.

| Project | Their shape, in outline | Their keys | Keys also in ours | Jaccard | Shared keys |
|---|---|---:|---:|---:|---|
| cyanbook | Two schema modules, one per test type: a test holds a list of questions, and a question holds text fields and a list of options. | 13 | 7 | 4.1% | `correct`, `options`, `prompt`, `questions`, `text`, `title`, `type` |
| Digital-SAT-simulator-client | A flat server record per question with one column per choice, regrouped on the client into sections and modules; client state in separate atoms. | 60 | 11 | 5.2% | `answers`, `body`, `examId`, `id`, `key`, `name`, `number`, `questions`, `section`, `sections`, `title` |
| digital-sat-simulator | Question objects fetched from a remote service, plus history records in local storage. | 86 | 10 | 4.2% | `answers`, `correct`, `difficulty`, `eliminated`, `explanation`, `id`, `notes`, `options`, `text`, `total` |

The shared keys are everyday words for an exam. The shapes differ in every structural choice:

- **Sections.** Ours has two fixed members, `section1` and `section2`, with `break_minutes` between them. No clone has this.
- **Options.** Ours is an object keyed `A` to `D` whose values are block lists. One clone uses a list of option objects; another uses separate columns.
- **Answers.** Ours keeps keys, explanations, curriculum alignment and scoring rules in a separate `answers` member, which the question-only package omits. The clones keep the correct answer inside each question.
- **Content.** Ours is typed blocks (`schemas/blocks.schema.json`). The clones hold strings: plain text in one, HTML in another.
- **Free response.** Ours models parts with a verb, a prompt, points and earning rules, plus sources. One clone has a separate, much simpler free-response test type; the other two have none.
- **Session.** Ours is a tagged `phase` union with a timer that is a deadline, a frozen remainder or untimed, and per-question `selected`, `eliminated` and `marked`. The clones keep position indices, per-question flags and a seconds counter in component or atom state.

Under N12 the type-definition files show only the generic member-list shape (code T above), for example `src/contracts/session.ts` against a user-type file at 3 shared fingerprints.

## Strings and comments

Our side: every tracked text file under `app/`, including the three generated files, and excluding lockfiles, font files and third-party licence texts. Their side: every tracked text file except lockfiles, one generated worker script and the licence text. String literals, JSX text, markup text, data keys and comments were extracted and compared after lower-casing and collapsing whitespace.

| Measure | cyanbook | digital-sat-simulator | Digital-SAT-simulator-client |
|---|---:|---:|---:|
| Their distinct strings | 392 | 679 | 1,141 |
| Also among our 14,459 distinct strings | 96 | 113 | 126 |
| Their distinct comment lines | 34 | 31 | 7 |
| Also among our 4,404 distinct comment lines | 0 | 0 | 0 |
| Their distinct colour values | 15 | 15 | 16 |
| Also among our 73 colour values | 1 (`#ffffff`) | 0 | 1 (`#f6f6f6`) |
| Shared word 4-grams over all strings, comments and prose | 0 | 13 | 24 |
| Shared word 6-grams | 0 | 1 | 2 |
| Shared word 8-grams | 0 | 0 | 0 |

What the shared items are:

- **Strings.** Almost all are tool and platform vocabulary: configuration keys (`compilerOptions`, `devDependencies`), DOM event and key names, MIME types, schema keywords and single common words. I read all of them.
- **Word 6-grams.** The two are the standard viewport meta value and the SVG namespace URL.
- **Word 4-grams.** The rest are arithmetic and colour notation and ordinary English fragments from the reference's sample questions, such as "at the end of".
- **Colours.** The one colour shared with Digital-SAT-simulator-client is a light grey that we use only in the developer gallery sheet (`src/gallery/gallery.css:64`).

**Clone-specific values.** The discovery notes quote the SAT client's palette and several of its layout literals. I searched the repository at `rc-1` for ten literals specific to that clone (seven colour values, two pixel dimensions and its shadow strings). None occurs. The proposed token prefix in the dirty notes (`--bb-`) does not occur either. Four colour values that the notes quote from a project without a local checkout (F-01) do not occur.

**Project and author names.** No occurrence of any reference project's name, owner or distinctive dependency in the repository.

**Marks.** No occurrence of the exam vendor's name, its app's name or `SAT` as a word in `app/src`, `app/src-tauri` or `app/index.html`.

**Interface labels.** Our interface text is the 553 strings of `src/text/catalogue.ts`. Those that equal a string in a clone's `src` folder, two words or longer:

| Project | Our label (`src/text/catalogue.ts` line) | Words | Reference location |
|---|---|---:|---|
| digital-sat-simulator | 'Mark for Review' (:81) | 3 | `src/components/TestEngine.jsx:765` |
| Digital-SAT-simulator-client | 'Go to Review Page' (:106) | 4 | `src/components/Simulator.Footer.Popup.tsx:89` |
| Digital-SAT-simulator-client | 'Check Your Work' (:107) | 3 | `src/components/Simulator.Review.tsx:6` |
| Digital-SAT-simulator-client | 'Mark for Review' (:81) | 3 | `src/components/Simulator.Question.Toolbox.tsx:51` |
| Digital-SAT-simulator-client | 'All questions' (:362) | 2 | `src/components/ReviewTable.tsx:139` |
| Digital-SAT-simulator-client | 'Correct answer' (:412) | 2 | `src/components/Editor.tsx:405` |
| Digital-SAT-simulator-client | 'Option Eliminator' (:82) | 2 | `src/components/Simulator.Question.Toolbox.tsx:63` |
| Digital-SAT-simulator-client | 'Resume Testing' (:579) | 2 | `src/components/Simulator.Breaktime.tsx:42` |
| Digital-SAT-simulator-client | 'Your answer' (:411) | 2 | `src/components/ReviewTable.tsx:6` |

A further 28 single-word matches exist, such as 'Next', 'Back', 'Hide', 'More' and 'Directions'; some of these match a module name or attribute value on their side and not a label. No sentence of ours matches a sentence of theirs. The guidance on our review page and our break screens is worded differently from the corresponding text in both SAT clones, and the longest phrase shared between any of our strings and any of their interface text is four words. See F-02.

## Assets

### Byte identity

SHA-256 was taken of every tracked file at `rc-1` (2,069 files, the whole repository and not only `app/`), every file in the unpacked copy of the release ZIP (191) and every file in the unpacked copy of the AppImage (1,308). These were compared with every tracked file of the three projects (40, 20 and 100) and with the 11 copies of clone icons kept beside the discovery notes (`bluebook-refs/clone-*.png`).

**Identical non-empty files: 0.**

### Perceptual similarity

Our images: the 39 SVG files under `app/src/assets/own` (36 interface icons, the app icon source and two artwork drawings), rasterised at 128 px with `rsvg-convert`, plus the built app icon inside the AppImage. Their images: 22 picture files in Digital-SAT-simulator-client `public/image` and the icon file of digital-sat-simulator. cyanbook ships no image. That makes 920 pairs.

Method: each image is reduced to its figure. The figure is the non-transparent area, or the area that differs from the corner colour when the image is opaque. For an icon drawn on a filled tile, it is the part that differs from the tile's main colour. The figure is cropped to its bounding box, padded to a square and scaled to 32 × 32. On that I computed a 63-bit DCT perceptual hash, a 64-bit difference hash and the overlap of the two binarised figures (intersection over union). The reference image is also tried mirrored. A second perceptual hash on the whole greyscale image, without cropping, is given for information. I treated a pair as a candidate at a figure hash distance of 10 or less, or an overlap of 0.6 or more, and then looked at every candidate.

| Measure | Value |
|---|---|
| Figure hash distance over 920 pairs | minimum 2, median 30, maximum 42 |
| Pairs at distance 10 or less | 5 |
| Overlap over 920 pairs | maximum 0.87, median 0.18 |
| Candidate pairs | 17 |
| Whole-image hash at distance 10 or less | 0 (minimum 12) |

Candidates and same-subject pairs, with what I saw:

| Our file | Reference file | Figure hash distance | Overlap | Whole-image hash distance | Seen |
|---|---|---:|---:|---:|---|
| `chevron-down.svg`, `chevron-up.svg` | `arrow-down-blue.png`, `arrow-up-blue.png` | 2 | 0.87 | 32, 30 | A plain chevron on both sides. Two straight strokes. |
| `chevron-down.svg`, `chevron-up.svg` | `arrowDown.png`, `arrowUp.png` | 10, 12 | 0.76 | 38, 36 | The same. |
| `close.svg` | `exit.png`, `exit-white.png` | 4 | 0.73 | 28, 38 | A plain diagonal cross on both sides. |
| `clock.svg` | `clock.png` | 14 | 0.73 | 12 | Both are a stopwatch outline. Separate drawings: stroke weight, colour, and the crown and hand details differ. |
| `location.svg` | `current.png` | 20 | 0.74 | 22 | Both are a map-pin outline. The centre mark and stroke weight differ. |
| `bookmark.svg` | `markReview.png` | 18 | 0.16 | 26 | Both are a bookmark ribbon. Corner shape, stroke weight and fill differ. |
| `unanswered.svg` | `unanswered.png` | 24 | 0.42 | 36 | Both are a dashed square. Corner shape and dash rhythm differ. |
| `pencil.svg` | `annotate.png` | 34 | 0.21 | 28 | Both are a pencil with a line. Angle, stroke weight and line placement differ. |
| `eliminator.svg` | `optionEliminator.png` | 28 | 0.16 | 18 | Different subjects. |
| `exit.svg` | `exit.png` | 20 | 0.19 | 34 | Different subjects. |
| `app-icon.svg` and the built app icon | digital-sat-simulator `assets/icon.ico` | 30 | 0.68 | 30 | Different subjects. The overlap comes from two filled shapes of similar size. |
| `app-icon.svg` and the built app icon | `loading.gif`, `home.png` | 24, 26 | 0.67, 0.55 | 38, 24 | Different subjects. |
| `artwork/completion-illustration.svg` | `loading.gif`, `icon.ico`, `home.png`, `review_icon.png`, `review_icon_bgwhite.png` | 18 to 26 | 0.65 to 0.87 | 20 to 30 | Different subjects. Ours is a large, dense drawing, so its figure overlaps any filled shape. |

All reference files in the table are in Digital-SAT-simulator-client `public/image` unless another project is named.

**Statement.** No asset file is byte-identical to a reference asset. Five pairs fall within the perceptual threshold, and all five are a bare chevron or a bare cross. No drawing of ours that has any detail is within the threshold of a reference image. Several of our icons depict the same object as a reference image (stopwatch, map pin, bookmark, dashed square, pencil); in each case the two are separate drawings. See F-03.

Our icons are vector sources with their own coordinates, and each interface icon opens with a comment naming its function. We have 60 distinct path data strings; none occurs in any reference file. The references contain three inline path strings, all in one clone's sample-question data.

**Fonts.** The font files are excluded from code matching and were compared as assets. Digital-SAT-simulator-client ships five TrueType files: four weights of a sans-serif family that we do not use, and one regular face of Noto Serif. We ship 32 WOFF2 subset files of Roboto, Noto Serif, Roboto Mono and Noto Sans Math, copied from a named npm package release with a recorded integrity value (`app/src/assets/fonts/fonts.json`). None of ours is byte-identical to any of theirs. I could not compare glyph outlines, because no WOFF2 decoder was available. See F-04.

## Findings

| Id | Severity | Class | Our location | Reference location | Measurement | Description |
|---|---|---|---|---|---|---|
| F-01 | should-review | Coverage gap (not a similarity) | The whole compared scope | Discovery notes, `discovery-bluebook-flow.md` section 6: four projects named there with no checkout under `clones/` | 3 of 7 named projects compared | The discovery notes name seven third-party look-alike projects. Three have local checkouts and are covered here. The other four were read by the discovery agent, one of them in some depth, but no copy was kept, so the app has not been compared with them. Either provide read-only checkouts and re-run this audit on them, or record that the owner accepts the scope of three. The only check I could make was that the four colour values the notes quote from one of them do not occur in the repository. |
| F-02 | note | Functional labels; common upstream source | `app/src/text/catalogue.ts:81`, `:82`, `:106`, `:107`, `:362`, `:411`, `:412`, `:579`, and single-word labels at `:61`-`:67` and `:73` | Digital-SAT-simulator-client `src/components/Simulator.Footer.Popup.tsx:89`, `Simulator.Review.tsx:6`, `Simulator.Question.Toolbox.tsx:51` and `:63`, `Simulator.Breaktime.tsx:42`, `ReviewTable.tsx:6` and `:139`, `Editor.tsx:405`; digital-sat-simulator `src/components/TestEngine.jsx:765` | 8 labels of two to four words equal a label in a clone; 0 shared word 6-grams of interface text; longest shared phrase 4 words | Several control labels in the app are the same words as control labels in the two SAT look-alikes. All three take them from the real exam software, where they are the names of the controls. These are short labels that operate the program, which constraint 7 treats as method of operation. Our explanatory sentences are our own wording. Nothing to change unless the owner wants different labels. |
| F-03 | note | Common pictograms (assets) | `app/src/assets/own/chevron-down.svg`, `chevron-up.svg`, `close.svg`, `clock.svg`, `location.svg`, `bookmark.svg`, `unanswered.svg`, `pencil.svg` | Digital-SAT-simulator-client `public/image/arrow-down-blue.png`, `arrow-up-blue.png`, `arrowDown.png`, `arrowUp.png`, `exit.png`, `exit-white.png`, `clock.png`, `current.png`, `markReview.png`, `unanswered.png`, `annotate.png` | 0 byte-identical; 5 pairs at figure hash distance 10 or less of 63, all chevrons or a cross; closest detailed pair at distance 14 with overlap 0.73 | Some icons depict the same everyday object as an icon in one clone, and the chevrons and the cross are the same elementary shape. Each of ours is a separate vector drawing with its own geometry. If the owner wants more distance, the two detailed icons that measure closest are the timer icon and the current-question marker; either could be redrawn around a different object for the same function. No reference detail is needed to do that. |
| F-04 | note | Shared third-party typeface | `app/src/assets/fonts/noto-serif/` (16 font files) and `app/src/assets/fonts/fonts.json` | Digital-SAT-simulator-client `public/font/question.ttf` | Same family name; 0 byte-identical files; different format, version and subsetting | The reading typeface is the same open-licensed family that one clone ships for question text. Our files come from a named package release recorded in the font manifest, not from the clone. The discovery notes cite the clone's font file as part of the evidence for which family the original uses. Nothing to change; the owner may want to know the trace exists. |
| F-05 | note | Descriptive identifier overlap | `app/src/screens/navigator/ReviewPage.tsx:18`, `app/src/engine/validation.ts:79`, `app/src/screens/frame/break-model.ts:24`, `app/src/screens/navigator/model.ts:45`, `app/src/screens/annotate/AnnotateTool.tsx:165`, `app/src/components/Popover.tsx:28`, `app/src/text/catalogue.ts:62` and `:82` | Digital-SAT-simulator-client `src/pages/review.tsx:49`, `src/components/Simulator.hooks.ts:71` and `:228`; digital-sat-simulator `src/components/TestEngine.jsx:146` and `:898`, `src/components/HistoryView.jsx:199`; cyanbook `src/components/ui/popover.tsx:42` | 1, 4 and 5 shared declared compound names (1.5%, 2.0% and 1.9% of theirs); Jaccard 0.05% to 0.23%; two unrelated clones share 2 (0.8%) | A handful of two-word names coincide, such as `isAnswered`, `currentIndex`, `remainingSeconds` and `ReviewPage`. Each plainly describes what it holds, and the surrounding code is different in every case. Nothing to change. |
| F-06 | note | Standard licence text (common source) | `app/scripts/desktop-alpine/runtime-notices/mimalloc-LICENSE.txt`, `musl-COPYRIGHT.txt`, `runtime-MIT.txt`; `app/scripts/native-inventory-notices/dlopen2-0.8.2-MIT.txt`, `libappindicator-sys-0.10.0-MIT.txt` | cyanbook `LICENSE` (the permission text) | Before exclusion: 5 file pairs, each sharing 42 or 43 of that file's 48 X8 fingerprints (87.5% to 89.6%) | The standard MIT permission text in one clone's licence file is the same text as the MIT notices we carry for five bundled dependencies. I then excluded third-party licence texts on both sides from the fingerprint totals. Before that exclusion the extended-scope X8 figure for cyanbook was 223 of 103406 of our fingerprints (0.22%) and 46 of 1896 of cyanbook's (2.43%); after it, 11 of 99711 (0.01%) and 3 of 1848 (0.16%). Not app code; nothing to change. |
| F-07 | note | Reference licensing facts | none | Digital-SAT-simulator-client (no licence anywhere); digital-sat-simulator `package.json:15` and `README.md:136-138` (two different licences named, no licence file) | 1 of 3 references has a licence file | Only cyanbook grants a licence in a licence file. One SAT clone grants none, and the other names two different licences in two places. This matters only if a resemblance to either were found, and none was. Recorded so the owner has the fact. |

Counts by class: coverage gap 1; functional labels 1; common pictograms 1; shared third-party typeface 1; descriptive identifier overlap 1; standard licence text 1; reference licensing facts 1.

No finding is blocking, so there is nothing the orchestrator must file before acceptance. F-01 needs a decision.

## Acceptance criteria

- [x] Every compared project is listed with its commit and licence (References).
- [x] The fingerprint parameters are stated, and each project has its overall percentage and top ten pairs (Method and parameters; Fingerprint results).
- [x] Every pair above the threshold has a manual verdict with reasons (172 pairs; Pairs above the threshold).
- [x] Byte-identical and perceptual asset results are stated (Assets).
- [x] Findings are classified. There is no blocking finding to file.
- [x] The branch diff is confined to `audits/`: this file only.
- [x] Exclusions are listed (Exclusions).
- [x] The checksums before and after are identical, and no reference code was executed (Header).

## What I could not do

- **Four projects named in the discovery notes** have no local checkout and were not compared (F-01). I did not fetch them, because the brief names the references.
- **Icon libraries that the clones install as dependencies** are not in the checkouts, since dependencies were never installed there. I therefore cannot say how our icons compare with any published icon set. This audit compares with the clones' own files only.
- **Glyph outlines of the font files** were not compared, for want of a WOFF2 decoder. Family names, formats, sizes and hashes were.
- **The web assets inside the built binary** were not unpacked. The desktop shell embeds them in the executable. The comparison used the sources at the audited commit, and the unpacked AppImage files were hash-checked.
- **Visual comparison of screens** is out of scope here and belongs to C0.2.
