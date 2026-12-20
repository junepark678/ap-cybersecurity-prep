# C0.1 code comparison audit of rc-1 (Fable)

Audit for issue #100, room ROOM-DIRTY-AUDIT. Read-only. Auditor: Fable, working independently of the second auditor.

## Result

I found nothing in the app's own code (`app/src`, `app/src-tauri`, `app/index.html`), its style sheets, markup, data shapes or asset files that I could identify as copied from, or derived from, any of the seven reference projects. Two matters are left open for the owner's review, because the comparison cannot settle them: one small helper in the developer scripts matches a reference script closely (F-08), and three sentences of interface text share runs of five to seven words with two references (F-09).

- **Blocking findings: 0.**
- **Should-review findings: 2 open** (F-08 and F-09). A third, F-01, was a coverage gap: four projects named in the discovery notes had no local checkout. It is resolved by the Supplement at the end of this report, which compares those four.
- **Notes: 11** (F-02 to F-07 and F-10 to F-14).

The sections from Header to What I could not do describe the first three projects and stand as first written, apart from the F-01 marks. The Supplement covers SAT-Practice, SetExam, SAT-test-simulator and openboard with the same method, and corrects one earlier statement (the separator paragraph under Style sheets).

| Project | Normalised pass N12: our fingerprints matched (all compared files) | Literal pass X8: our fingerprints matched (all compared files) | Longest literal run shared with any of our files |
|---|---:|---:|---|
| cyanbook | 1.06% | 0.02% | 14 tokens (a module-path idiom) |
| digital-sat-simulator | 1.71% | 0.15% | 15 tokens (a hook prelude; a CSS box-sizing reset) |
| Digital-SAT-simulator-client | 2.61% | 0.12% | 16 tokens (closing table tags) |
| SAT-Practice (Supplement) | 6.67% | 0.54% | 58 tokens (a checksum table loop in a PNG helper, developer scripts only; F-08). In the app's own code: 33 tokens (a guard around the browser's text-selection API) |
| SetExam (Supplement) | 4.14% | 0.33% | 25 tokens (CSS declarations that pin an `::after` bar to an edge) |
| SAT-test-simulator (Supplement) | 4.12% | 0.19% | 16 tokens (a run of state declarations) |
| openboard (Supplement) | 2.73% | 0.19% | 22 tokens (a responsive grid declaration) |

The longest run of identical tokens shared with any reference file is 58 tokens. It is in developer tooling and is the subject of F-08. Within the app's own code the longest is 33 tokens, a standard guard around the browser's text-selection API. No comment line is shared with any project. No file is byte-identical to a reference file.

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

Discovery notes read for the project list: `discovery-bluebook-ui.md` (rows S12 and S13 and section 19) and `discovery-bluebook-flow.md` (section 6), in the same scratch folder. Section 6 names four more projects that had no checkout under `clones/` when this section was written; see F-01. They have since been cloned and are compared in the Supplement.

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

**Separator (ruling R2).** Both SAT clones draw their dividing rules as single-colour CSS dashed borders. Ours is an SVG rule with five colour tokens and its own rhythm (`src/components/Separator.css`, `src/styles/tokens.ts:14-18` and `:84-89`). No clone has a multicolour sequence, so there is none to compare ours with. Comparison with the original belongs to C0.2. (This holds for the first three projects. One of the four further projects does draw a multicolour rule; the Supplement compares ours with it under F-12.)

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
| F-01 | should-review; **resolved by the Supplement** | Coverage gap (not a similarity) | The whole compared scope | Discovery notes, `discovery-bluebook-flow.md` section 6: four projects named there with no checkout under `clones/` | 3 of 7 named projects compared | The discovery notes name seven third-party look-alike projects. Three have local checkouts and are covered here. The other four were read by the discovery agent, one of them in some depth, but no copy was kept, so the app has not been compared with them. Either provide read-only checkouts and re-run this audit on them, or record that the owner accepts the scope of three. The only check I could make was that the four colour values the notes quote from one of them do not occur in the repository. **Resolved:** the orchestrator has since provided read-only checkouts of all four, and the Supplement compares them. All seven named projects are now covered. |
| F-02 | note | Functional labels; common upstream source | `app/src/text/catalogue.ts:81`, `:82`, `:106`, `:107`, `:362`, `:411`, `:412`, `:579`, and single-word labels at `:61`-`:67` and `:73` | Digital-SAT-simulator-client `src/components/Simulator.Footer.Popup.tsx:89`, `Simulator.Review.tsx:6`, `Simulator.Question.Toolbox.tsx:51` and `:63`, `Simulator.Breaktime.tsx:42`, `ReviewTable.tsx:6` and `:139`, `Editor.tsx:405`; digital-sat-simulator `src/components/TestEngine.jsx:765` | 8 labels of two to four words equal a label in a clone; 0 shared word 6-grams of interface text; longest shared phrase 4 words | Several control labels in the app are the same words as control labels in the two SAT look-alikes. All three take them from the real exam software, where they are the names of the controls. These are short labels that operate the program, which constraint 7 treats as method of operation. Our explanatory sentences are our own wording. Nothing to change unless the owner wants different labels. |
| F-03 | note | Common pictograms (assets) | `app/src/assets/own/chevron-down.svg`, `chevron-up.svg`, `close.svg`, `clock.svg`, `location.svg`, `bookmark.svg`, `unanswered.svg`, `pencil.svg` | Digital-SAT-simulator-client `public/image/arrow-down-blue.png`, `arrow-up-blue.png`, `arrowDown.png`, `arrowUp.png`, `exit.png`, `exit-white.png`, `clock.png`, `current.png`, `markReview.png`, `unanswered.png`, `annotate.png` | 0 byte-identical; 5 pairs at figure hash distance 10 or less of 63, all chevrons or a cross; closest detailed pair at distance 14 with overlap 0.73 | Some icons depict the same everyday object as an icon in one clone, and the chevrons and the cross are the same elementary shape. Each of ours is a separate vector drawing with its own geometry. If the owner wants more distance, the two detailed icons that measure closest are the timer icon and the current-question marker; either could be redrawn around a different object for the same function. No reference detail is needed to do that. |
| F-04 | note | Shared third-party typeface | `app/src/assets/fonts/noto-serif/` (16 font files) and `app/src/assets/fonts/fonts.json` | Digital-SAT-simulator-client `public/font/question.ttf` | Same family name; 0 byte-identical files; different format, version and subsetting | The reading typeface is the same open-licensed family that one clone ships for question text. Our files come from a named package release recorded in the font manifest, not from the clone. The discovery notes cite the clone's font file as part of the evidence for which family the original uses. Nothing to change; the owner may want to know the trace exists. |
| F-05 | note | Descriptive identifier overlap | `app/src/screens/navigator/ReviewPage.tsx:18`, `app/src/engine/validation.ts:79`, `app/src/screens/frame/break-model.ts:24`, `app/src/screens/navigator/model.ts:45`, `app/src/screens/annotate/AnnotateTool.tsx:165`, `app/src/components/Popover.tsx:28`, `app/src/text/catalogue.ts:62` and `:82` | Digital-SAT-simulator-client `src/pages/review.tsx:49`, `src/components/Simulator.hooks.ts:71` and `:228`; digital-sat-simulator `src/components/TestEngine.jsx:146` and `:898`, `src/components/HistoryView.jsx:199`; cyanbook `src/components/ui/popover.tsx:42` | 1, 4 and 5 shared declared compound names (1.5%, 2.0% and 1.9% of theirs); Jaccard 0.05% to 0.23%; two unrelated clones share 2 (0.8%) | A handful of two-word names coincide, such as `isAnswered`, `currentIndex`, `remainingSeconds` and `ReviewPage`. Each plainly describes what it holds, and the surrounding code is different in every case. Nothing to change. |
| F-06 | note | Standard licence text (common source) | `app/scripts/desktop-alpine/runtime-notices/mimalloc-LICENSE.txt`, `musl-COPYRIGHT.txt`, `runtime-MIT.txt`; `app/scripts/native-inventory-notices/dlopen2-0.8.2-MIT.txt`, `libappindicator-sys-0.10.0-MIT.txt` | cyanbook `LICENSE` (the permission text) | Before exclusion: 5 file pairs, each sharing 42 or 43 of that file's 48 X8 fingerprints (87.5% to 89.6%) | The standard MIT permission text in one clone's licence file is the same text as the MIT notices we carry for five bundled dependencies. I then excluded third-party licence texts on both sides from the fingerprint totals. Before that exclusion the extended-scope X8 figure for cyanbook was 223 of 103406 of our fingerprints (0.22%) and 46 of 1896 of cyanbook's (2.43%); after it, 11 of 99711 (0.01%) and 3 of 1848 (0.16%). Not app code; nothing to change. |
| F-07 | note | Reference licensing facts | none | Digital-SAT-simulator-client (no licence anywhere); digital-sat-simulator `package.json:15` and `README.md:136-138` (two different licences named, no licence file) | 1 of 3 references has a licence file | Only cyanbook grants a licence in a licence file. One SAT clone grants none, and the other names two different licences in two places. This matters only if a resemblance to either were found, and none was. Recorded so the owner has the fact. |

Counts by class: coverage gap 1; functional labels 1; common pictograms 1; shared third-party typeface 1; descriptive identifier overlap 1; standard licence text 1; reference licensing facts 1.

No finding is blocking, so there is nothing the orchestrator must file before acceptance. F-01 is resolved by the Supplement.

Findings F-08 to F-14 come from the four further projects and are set out in the Supplement (Supplement: findings). Over the whole audit: 0 blocking; 3 should-review, of which F-01 is resolved and F-08 and F-09 need a decision; 11 notes.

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

- **Four projects named in the discovery notes** had no local checkout and were not compared (F-01). I did not fetch them, because the brief names the references. **Resolved by the Supplement:** the orchestrator cloned them and they are compared there.
- **Icon libraries that the clones install as dependencies** are not in the checkouts, since dependencies were never installed there. I therefore cannot say how our icons compare with any published icon set. This audit compares with the clones' own files only.
- **Glyph outlines of the font files** were not compared, for want of a WOFF2 decoder. Family names, formats, sizes and hashes were.
- **The web assets inside the built binary** were not unpacked. The desktop shell embeds them in the executable. The comparison used the sources at the audited commit, and the unpacked AppImage files were hash-checked.
- **Visual comparison of screens** is out of scope here and belongs to C0.2.

## Supplement: four further projects

This section extends the audit to the four projects that F-01 recorded as missing. The orchestrator cloned them, shallow and read-only, beside the first three. I applied the same method and parameters as above and changed nothing in the earlier sections except the summary at the top, the F-01 row and the two places that pointed to the gap.

**Result of the supplement.** I found nothing in the app's own code (`app/src`, `app/src-tauri`, `app/index.html`), its style sheets, markup, data shapes or asset files that I could identify as copied from, or derived from, any of the four projects. Two matters are left open for the owner's review, because the comparison cannot settle them:

- **F-08.** Developer and test scripts outside the app carry small PNG-writing helpers, and one of them matches a helper script in SAT-Practice for up to 58 consecutive tokens. Both sides implement the published file format, but this is the largest literal match in the audit, and the text alone cannot show how it arose.
- **F-09.** Three explanatory sentences in the interface text share runs of five to seven words with sentences in SAT-Practice and SetExam.

No finding is blocking.

### Supplement: checksums before and after

| Item | Before (2026-12-20T07:15:37Z) | After (2026-12-20T07:44:54Z) |
|---|---|---|
| `git rev-parse rc-1^{commit}` | `b06755f29361850a8ab27b9c5cc7943c43bd2cab` | `b06755f29361850a8ab27b9c5cc7943c43bd2cab` |
| SHA-256 of `release.zip` | `f0569ace313b5e506076a1fc798953e723f79ca904cca6b1ed24740fc035adcf` | `f0569ace313b5e506076a1fc798953e723f79ca904cca6b1ed24740fc035adcf` |
| SHA-256 of `Practice_Exam-release-x86_64.AppImage` | `8317d72b28071d624b8ff9ac6ff52064fafc00d087bdc92cb2ffa692df6dd74f` | `8317d72b28071d624b8ff9ac6ff52064fafc00d087bdc92cb2ffa692df6dd74f` |

The values are identical before and after and equal those in the Header. As before, the artifacts were read only through copies in my scratch folder, and the AppImage was unpacked from its offset, never run.

### Supplement: references

All four are shallow Git checkouts under the same `clones/` folder. Each commit equals the one the brief names. Each working tree was clean before and after, with no untracked files.

| Project | Path under `clones/` | Origin | Commit (commit date) | Tracked files | Licence | Resemblance found |
|---|---|---|---|---:|---|---|
| SAT-Practice | `SAT-Practice` | `github.com/Jet55344/SAT-Practice` | `a867ca3908c2f686e9c3a699f73ee0473a871cfe` (2026-11-29) | 50 | No licence file. `package.json` has no licence field and is marked private. `README.md:509` and `:541` call the project a non-commercial classroom tool; that is a description, not a grant. | None in the app's code, names, data shapes or assets. A PNG helper in our developer scripts matches one of its scripts (F-08). One explanatory sentence shares a 7-word run (F-09). 17 functional labels of two words or more coincide (F-10). |
| SetExam | `SetExam` | `github.com/pyraxxz/SetExam` | `8b6d938cd0334924a110d1e1a3cc6758c0d7d4d9` (2026-09-12) | 162 | No licence file, no `package.json`, and no licence statement in `README.md` or `docs/`. | None in code, names, data shapes or assets. Two explanatory sentences share runs of 7 and 5 words (F-09). 21 functional labels of two words or more coincide (F-10). It draws one multicolour dashed rule; ours differs from it (F-12). |
| SAT-test-simulator | `SAT-test-simulator` | `github.com/realDawuyy-o/SAT-test-simulator` | `10eab99040622da66c8f359ef7e48e9a04a55b1e` (2026-04-10) | 419 | No licence file, no licence field in `package.json`, and no top-level README. | None in code, names, data shapes or assets. 10 labels of two words or more coincide, four of them only in script text (F-10). The checkout also holds exam material that is not program code (F-14). |
| openboard | `openboard` | `github.com/SohamXYZDev/openboard` | `891888156367362ef1bd78ea03464253787bf3ac` (2026-11-21) | 12 | MIT. `LICENSE` file is present, `package.json:31` says MIT and `README.md` says MIT. | None in code, names, data shapes or assets. 10 functional labels of two words or more coincide (F-10). One custom-property name coincides (F-11). |

With these, all seven projects named in the discovery notes have been compared. **F-01 is resolved by this supplement.**

### Supplement: method

The tokeniser, the two normalisation modes, the three winnowing passes (N12 with k 12 and w 8; N25 with k 25 and w 16; X8 with k 8 and w 6), the scores, the scopes on our side, the threshold and the verdict definitions are those of the main report. Before starting, I re-ran the scripts on our side and on the first three clones and reproduced the main report's counts exactly: 291 files and 306,413 tokens in the primary scope, 200 and 415,227 in the extended scope, the three clone token totals, the identifier, string, comment-line and colour counts, and the style-sheet totals. The self-comparison test gave 100%.

What I had to add, because the new checkouts contain kinds of file that the first three did not:

- **Lexers.** A Python lexer (SAT-test-simulator has 15 Python files) and a batch-script rule for two Windows scripts. Our side has no Python, so these files can only match ours after normalisation.
- **File types.** Compiled bytecode, video and audio files are treated as binary: hashed, not tokenised. Two backup copies of JSON files and the extension-less question files in the item bank are read as data.
- **SAT-test-simulator, split in two.** Its 302 tokenised files are 80 program files and 222 files of an item bank and saved test records (267,518 tokens). The headline figures use all of them. I also give the two parts separately, because the data would otherwise dilute "their fingerprints matched".
- **Reason codes.** Four codes joined the list (P, V, L, M below), and K now covers configuration and manifest keys in general.
- **Label check.** Two of these projects build their markup inside template strings, so a label of theirs is rarely a whole string literal. Beside the whole-string comparison of the main report I therefore searched each clone's program text for each of our catalogue strings as a contained phrase, and for word runs of five or more shared between a catalogue string and that text.
- **Reference vector images.** Reference SVG files were rasterised with `rsvg-convert` into my scratch folder for the perceptual check. That reads the file as data; nothing in a clone was executed.

No reference code was built, installed or executed, and nothing was fetched. The 89 PDF files in SAT-test-simulator were hashed for the byte-identity check and never opened or extracted.

**Corpus.**

| Corpus | Files tokenised | Tokens |
|---|---:|---:|
| Ours, primary scope (unchanged) | 291 | 306413 |
| Ours, extended scope (unchanged) | 200 | 415227 |
| SAT-Practice | 49 | 64138 |
| SetExam | 160 | 113758 |
| SAT-test-simulator | 302 | 339085 |
| — of which program files | 80 | 71567 |
| — of which question bank and saved records | 222 | 267518 |
| openboard | 10 | 67180 |

Tokenised files by language family:

- SAT-Practice: js 41, data 5, prose 1, markup 1, css 1.
- SetExam: js 76, data 23, markup 23, prose 21, css 17.
- SAT-test-simulator: data 239, js 29, py 15, markup 11, prose 4, script 2, css 2.
- openboard: markup 4, data 2, js 2, prose 1, css 1.

### Supplement: exclusions

Exclusions on our side are unchanged (Exclusions, above).

| Side | Path | Reason |
|---|---|---|
| SAT-Practice | `package-lock.json` (1 file) | lockfile |
| SetExam | none | no lockfile, licence text, generated or vendored file among the tracked files |
| SAT-test-simulator | `__pycache__/build_exe.cpython-311.pyc`, `__pycache__/main.cpython-311.pyc` (2 files) | compiled bytecode (generated) |
| SAT-test-simulator | `package-lock.json` (1 file) | lockfile |
| openboard | `LICENSE` (1 file) | standard licence text (recorded separately) |
| openboard | `package-lock.json` (1 file) | lockfile |

- Binary files are not exclusions in this sense: PDF, video, audio, picture and icon files have no tokens, and every one of them went through the byte-identity check.
- The item bank and saved records of SAT-test-simulator are kept in the comparison and reported separately.
- Our three generated files, checked on their own against each project, share no X8 fingerprint: SAT-Practice: N12 24 of 215, N25 1 of 267, X8 0 of 1341; SetExam: N12 24 of 215, N25 2 of 267, X8 0 of 1341; SAT-test-simulator: N12 18 of 215, N25 0 of 267, X8 0 of 1341; openboard: N12 4 of 215, N25 2 of 267, X8 0 of 1341.
- openboard's `LICENSE` is the standard MIT text. Compared on its own with our twelve excluded third-party notices, it shares 45 or 46 of its 47 X8 fingerprints with each of five MIT notices (F-13). This is the same situation as F-06.

### Supplement: fingerprint results

#### Overall match percentage

| Project | Scope | Pass | Our fingerprints matched | Their fingerprints matched | Our tokens covered | Their tokens covered | Pairs sharing ≥ 1 fingerprint |
|---|---|---|---:|---:|---:|---:|---:|
| SAT-Practice | primary | N12 | 4409 / 49932 = 8.83% | 1613 / 10273 = 15.70% | 35.87% | 45.28% | 3635 |
| SAT-Practice | primary | N25 | 161 / 31845 = 0.51% | 87 / 6434 = 1.35% | 3.78% | 5.86% | 172 |
| SAT-Practice | primary | X8 | 542 / 75637 = 0.72% | 206 / 16470 = 1.25% | 4.03% | 6.79% | 553 |
| SAT-Practice | extended | N12 | 3272 / 65221 = 5.02% | 1284 / 10273 = 12.50% | 22.05% | 35.01% | 3226 |
| SAT-Practice | extended | N25 | 139 / 44211 = 0.31% | 61 / 6434 = 0.95% | 2.04% | 3.65% | 145 |
| SAT-Practice | extended | X8 | 413 / 99711 = 0.41% | 175 / 16470 = 1.06% | 2.19% | 4.57% | 369 |
| SetExam | primary | N12 | 2002 / 49932 = 4.01% | 1973 / 17620 = 11.20% | 23.31% | 48.99% | 3271 |
| SetExam | primary | N25 | 52 / 31845 = 0.16% | 43 / 10553 = 0.41% | 2.06% | 6.24% | 72 |
| SetExam | primary | X8 | 351 / 75637 = 0.46% | 309 / 29354 = 1.05% | 2.24% | 5.69% | 548 |
| SetExam | extended | N12 | 2766 / 65221 = 4.24% | 2449 / 17620 = 13.90% | 20.09% | 46.51% | 4774 |
| SetExam | extended | N25 | 80 / 44211 = 0.18% | 92 / 10553 = 0.87% | 0.98% | 5.82% | 145 |
| SetExam | extended | X8 | 233 / 99711 = 0.23% | 226 / 29354 = 0.77% | 1.42% | 4.51% | 501 |
| SAT-test-simulator | primary | N12 | 2609 / 49932 = 5.23% | 1199 / 11680 = 10.27% | 24.15% | 8.91% | 2470 |
| SAT-test-simulator | primary | N25 | 130 / 31845 = 0.41% | 78 / 7521 = 1.04% | 3.23% | 1.49% | 131 |
| SAT-test-simulator | primary | X8 | 275 / 75637 = 0.36% | 217 / 77329 = 0.28% | 1.61% | 1.51% | 438 |
| SAT-test-simulator | extended | N12 | 2139 / 65221 = 3.28% | 614 / 11680 = 5.26% | 14.80% | 4.80% | 2298 |
| SAT-test-simulator | extended | N25 | 161 / 44211 = 0.36% | 43 / 7521 = 0.57% | 2.21% | 0.80% | 148 |
| SAT-test-simulator | extended | X8 | 65 / 99711 = 0.07% | 29 / 77329 = 0.04% | 0.34% | 0.23% | 71 |
| openboard | primary | N12 | 1588 / 49932 = 3.18% | 778 / 8304 = 9.37% | 16.66% | 47.31% | 468 |
| openboard | primary | N25 | 24 / 31845 = 0.08% | 15 / 6271 = 0.24% | 0.59% | 2.00% | 27 |
| openboard | primary | X8 | 241 / 75637 = 0.32% | 144 / 15851 = 0.91% | 1.77% | 7.29% | 158 |
| openboard | extended | N12 | 1560 / 65221 = 2.39% | 525 / 8304 = 6.32% | 12.60% | 32.12% | 421 |
| openboard | extended | N25 | 40 / 44211 = 0.09% | 19 / 6271 = 0.30% | 0.64% | 5.46% | 34 |
| openboard | extended | X8 | 91 / 99711 = 0.09% | 25 / 15851 = 0.16% | 0.84% | 2.33% | 88 |

SAT-test-simulator by part. "Our" columns are against that part only.

| Part of SAT-test-simulator | Scope | Pass | Our fingerprints matched | Their fingerprints matched | Our tokens covered | Their tokens covered |
|---|---|---|---:|---:|---:|---:|
| program files | primary | N12 | 2609 / 49932 = 5.23% | 1197 / 10233 = 11.70% | 24.15% | 42.04% |
| program files | primary | N25 | 130 / 31845 = 0.41% | 78 / 6584 = 1.18% | 3.23% | 7.04% |
| program files | primary | X8 | 275 / 75637 = 0.36% | 217 / 16713 = 1.30% | 1.61% | 7.16% |
| program files | extended | N12 | 2139 / 65221 = 3.28% | 612 / 10233 = 5.98% | 14.78% | 22.53% |
| program files | extended | N25 | 161 / 44211 = 0.36% | 43 / 6584 = 0.65% | 2.21% | 3.79% |
| program files | extended | X8 | 65 / 99711 = 0.07% | 29 / 16713 = 0.17% | 0.34% | 1.07% |
| question bank and saved records | primary | N12 | 29 / 49932 = 0.06% | 2 / 1447 = 0.14% | 0.27% | 0.05% |
| question bank and saved records | primary | N25 | 0 / 31845 = 0.00% | 0 / 937 = 0.00% | 0.00% | 0.00% |
| question bank and saved records | primary | X8 | 0 / 75637 = 0.00% | 0 / 60616 = 0.00% | 0.00% | 0.00% |
| question bank and saved records | extended | N12 | 48 / 65221 = 0.07% | 2 / 1447 = 0.14% | 0.48% | 0.06% |
| question bank and saved records | extended | N25 | 0 / 44211 = 0.00% | 0 / 937 = 0.00% | 0.00% | 0.00% |
| question bank and saved records | extended | X8 | 0 / 99711 = 0.00% | 0 / 60616 = 0.00% | 0.00% | 0.00% |

How to read the tables:

- **N12 is the sensitive pass**, as before. The new projects are 2 to 47 times the size of the first three, and two of them carry large test suites and style sheets, so more of our normalised shapes find a counterpart somewhere. The verdicts below show what the matches are.
- **X8 is the literal measure.** It is at or below 0.72% of our fingerprints for every project and scope.
- **The item bank matches nothing of ours literally:** 0 of our X8 fingerprints and 0 of its 60,616.
- **Both scopes together**, the figure used in the Result table at the top: SAT-Practice 7,681 of 115,153 under N12 (6.67%) and 955 of 175,348 under X8 (0.54%); SetExam 4,768 (4.14%) and 584 (0.33%); SAT-test-simulator 4,748 (4.12%) and 340 (0.19%); openboard 3,148 (2.73%) and 332 (0.19%).

#### Baseline: the clones against each other

The six pairs among the four new projects, then each new project against each of the first three. SAT-test-simulator enters with its program files only.

| Clone A | Clone B | Pass | A fingerprints matched | B fingerprints matched | A tokens covered | B tokens covered |
|---|---|---|---:|---:|---:|---:|
| SAT-Practice | SetExam | N12 | 7.04% | 7.50% | 27.17% | 32.75% |
| SAT-Practice | SetExam | N25 | 0.44% | 0.42% | 2.63% | 4.40% |
| SAT-Practice | SetExam | X8 | 1.27% | 1.07% | 7.22% | 6.30% |
| SAT-Practice | SAT-test-simulator | N12 | 4.22% | 4.54% | 15.94% | 16.87% |
| SAT-Practice | SAT-test-simulator | N25 | 0.37% | 0.43% | 1.74% | 2.74% |
| SAT-Practice | SAT-test-simulator | X8 | 0.35% | 0.34% | 1.59% | 1.63% |
| SAT-Practice | openboard | N12 | 5.58% | 8.49% | 21.22% | 44.13% |
| SAT-Practice | openboard | N25 | 0.39% | 0.43% | 2.56% | 3.64% |
| SAT-Practice | openboard | X8 | 0.87% | 1.28% | 5.35% | 13.37% |
| SAT-Practice | cyanbook | N12 | 1.14% | 4.10% | 5.21% | 9.78% |
| SAT-Practice | cyanbook | N25 | 0.06% | 0.18% | 0.44% | 1.55% |
| SAT-Practice | cyanbook | X8 | 0.01% | 0.11% | 0.21% | 0.57% |
| SAT-Practice | digital-sat-simulator | N12 | 1.36% | 2.72% | 6.93% | 13.76% |
| SAT-Practice | digital-sat-simulator | N25 | 0.03% | 0.10% | 0.21% | 1.59% |
| SAT-Practice | digital-sat-simulator | X8 | 0.14% | 0.40% | 0.82% | 2.24% |
| SAT-Practice | Digital-SAT-simulator-client | N12 | 2.45% | 6.20% | 9.93% | 48.60% |
| SAT-Practice | Digital-SAT-simulator-client | N25 | 0.19% | 0.81% | 1.00% | 20.08% |
| SAT-Practice | Digital-SAT-simulator-client | X8 | 0.07% | 0.13% | 0.45% | 0.69% |
| SetExam | SAT-test-simulator | N12 | 3.52% | 3.34% | 22.01% | 15.43% |
| SetExam | SAT-test-simulator | N25 | 0.13% | 0.23% | 5.38% | 1.78% |
| SetExam | SAT-test-simulator | X8 | 0.18% | 0.20% | 1.65% | 2.30% |
| SetExam | openboard | N12 | 8.27% | 9.89% | 36.29% | 52.80% |
| SetExam | openboard | N25 | 0.36% | 0.69% | 7.09% | 7.42% |
| SetExam | openboard | X8 | 0.83% | 1.17% | 4.77% | 10.11% |
| SetExam | cyanbook | N12 | 0.48% | 1.46% | 9.10% | 8.02% |
| SetExam | cyanbook | N25 | 0.00% | 0.00% | 0.02% | 0.35% |
| SetExam | cyanbook | X8 | 0.00% | 0.00% | 0.12% | 0.25% |
| SetExam | digital-sat-simulator | N12 | 2.07% | 4.03% | 12.93% | 16.68% |
| SetExam | digital-sat-simulator | N25 | 0.01% | 0.05% | 0.84% | 1.69% |
| SetExam | digital-sat-simulator | X8 | 0.10% | 0.36% | 1.07% | 2.33% |
| SetExam | Digital-SAT-simulator-client | N12 | 1.42% | 3.24% | 9.34% | 44.07% |
| SetExam | Digital-SAT-simulator-client | N25 | 0.07% | 0.05% | 1.36% | 20.81% |
| SetExam | Digital-SAT-simulator-client | X8 | 0.08% | 0.09% | 0.94% | 0.51% |
| SAT-test-simulator | openboard | N12 | 2.54% | 2.82% | 12.05% | 24.27% |
| SAT-test-simulator | openboard | N25 | 0.21% | 0.24% | 1.15% | 1.43% |
| SAT-test-simulator | openboard | X8 | 0.53% | 0.63% | 3.72% | 4.08% |
| SAT-test-simulator | cyanbook | N12 | 1.14% | 4.88% | 7.54% | 12.66% |
| SAT-test-simulator | cyanbook | N25 | 0.00% | 0.00% | 0.23% | 1.55% |
| SAT-test-simulator | cyanbook | X8 | 0.10% | 0.32% | 0.93% | 1.16% |
| SAT-test-simulator | digital-sat-simulator | N12 | 8.21% | 16.94% | 29.80% | 49.18% |
| SAT-test-simulator | digital-sat-simulator | N25 | 0.76% | 2.49% | 4.75% | 13.30% |
| SAT-test-simulator | digital-sat-simulator | X8 | 1.99% | 4.96% | 10.35% | 17.71% |
| SAT-test-simulator | Digital-SAT-simulator-client | N12 | 7.61% | 18.92% | 29.60% | 63.67% |
| SAT-test-simulator | Digital-SAT-simulator-client | N25 | 0.59% | 2.37% | 3.36% | 26.62% |
| SAT-test-simulator | Digital-SAT-simulator-client | X8 | 1.57% | 3.04% | 8.75% | 8.36% |
| openboard | cyanbook | N12 | 0.20% | 1.56% | 6.01% | 8.23% |
| openboard | cyanbook | N25 | 0.00% | 0.00% | 0.00% | 0.00% |
| openboard | cyanbook | X8 | 0.01% | 0.05% | 0.77% | 0.39% |
| openboard | digital-sat-simulator | N12 | 1.76% | 4.09% | 15.74% | 18.37% |
| openboard | digital-sat-simulator | N25 | 0.02% | 0.05% | 0.30% | 0.95% |
| openboard | digital-sat-simulator | X8 | 0.21% | 0.62% | 2.47% | 3.38% |
| openboard | Digital-SAT-simulator-client | N12 | 0.72% | 1.97% | 10.57% | 31.25% |
| openboard | Digital-SAT-simulator-client | N25 | 0.06% | 0.10% | 0.49% | 0.35% |
| openboard | Digital-SAT-simulator-client | X8 | 0.10% | 0.21% | 0.86% | 0.76% |

Unrelated projects in this set match each other at up to 18.92% of fingerprints under N12, 2.49% under N25 and 4.96% under X8. Among the four new projects alone the highest figures are 9.89%, 0.69% and 1.28%. Our primary scope against the new projects is at most 8.83%, 0.51% and 0.72%. Ours is therefore no closer to any of the four than they are to each other. In the other direction, the share of a clone's fingerprints that occur somewhere in ours (up to 15.70% under N12) is higher than between two clones, because our corpus is 6 to 11 times the size of a clone's program files.

#### Top ten file pairs for each project

Rankings as in the main report, over both scopes together. Our paths are relative to `app/`.

#### SAT-Practice, N12 by containment

| # | Our file | Reference file | Shared fp | Our fp | Ref fp | Containment | Jaccard |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | `src/screens/navigator/model.test.ts` | `tests/routing.test.ts` | 9 | 252 | 20 | 45.0% | 3.42% |
| 2 | `src/screens/results/index.ts` | `src/app.ts` | 4 | 10 | 813 | 40.0% | 0.49% |
| 3 | `src/components/reveal.test.ts` | `tests/routing.test.ts` | 7 | 90 | 20 | 35.0% | 6.80% |
| 4 | `src/screens/frame/directions.test.ts` | `tests/routing.test.ts` | 7 | 354 | 20 | 35.0% | 1.91% |
| 5 | `src/screens/question/QuestionPane.test.ts` | `tests/routing.test.ts` | 7 | 631 | 20 | 35.0% | 1.09% |
| 6 | `src/screens/question/model.test.ts` | `tests/routing.test.ts` | 7 | 374 | 20 | 35.0% | 1.81% |
| 7 | `src/screens/workspace/model.test.ts` | `tests/routing.test.ts` | 7 | 217 | 20 | 35.0% | 3.04% |
| 8 | `src/text/marks.test.ts` | `tests/bank.test.ts` | 7 | 21 | 81 | 33.3% | 7.37% |
| 9 | `src/text/marks.test.ts` | `tests/validation.test.ts` | 7 | 21 | 113 | 33.3% | 5.51% |
| 10 | `src/components/SplitPanes.test.ts` | `tests/expr.test.ts` | 14 | 335 | 44 | 31.8% | 3.84% |

#### SAT-Practice, X8 by shared fingerprints

| # | Our file | Reference file | Shared fp | Our fp | Ref fp | Containment | Jaccard |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | `scripts/desktop-alpine/matrix/probe.mjs` | `scripts/make-icons.mjs` | 39 | 1864 | 349 | 11.2% | 1.79% |
| 2 | `scripts/e2e-harness.test.ts` | `scripts/make-icons.mjs` | 17 | 401 | 349 | 4.9% | 2.32% |
| 3 | `src/screens/results/Results.css` | `src/styles.css` | 14 | 988 | 1900 | 1.4% | 0.49% |
| 4 | `desktop-smoke/fake-app.mjs` | `scripts/make-icons.mjs` | 13 | 1596 | 349 | 3.7% | 0.67% |
| 5 | `desktop-smoke/support.test.mjs` | `scripts/make-icons.mjs` | 13 | 1308 | 349 | 3.7% | 0.79% |
| 6 | `src/screens/annotate/AnnotationSheet.css` | `src/styles.css` | 9 | 257 | 1900 | 3.5% | 0.42% |
| 7 | `src/screens/frame/Break.css` | `src/styles.css` | 8 | 135 | 1900 | 5.9% | 0.39% |
| 8 | `scripts/sweep.test.ts` | `scripts/make-icons.mjs` | 8 | 950 | 349 | 2.3% | 0.62% |
| 9 | `src/gallery/gallery.css` | `src/styles.css` | 8 | 523 | 1900 | 1.5% | 0.33% |
| 10 | `src/screens/completion/Completion.css` | `src/styles.css` | 7 | 176 | 1900 | 4.0% | 0.34% |

#### SetExam, N12 by containment

| # | Our file | Reference file | Shared fp | Our fp | Ref fp | Containment | Jaccard |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | `gallery.html` | `index.html` | 4 | 9 | 40 | 44.4% | 8.89% |
| 2 | `e2e/results.spec.ts` | `tests/source-table-a11y-contract.test.js` | 5 | 1464 | 12 | 41.7% | 0.34% |
| 3 | `e2e/gallery.spec.ts` | `tests/results-domain-report-contract.test.js` | 9 | 1010 | 22 | 40.9% | 0.88% |
| 4 | `gallery-blocks.html` | `index.html` | 4 | 10 | 40 | 40.0% | 8.70% |
| 5 | `gallery-editor.html` | `index.html` | 4 | 10 | 40 | 40.0% | 8.70% |
| 6 | `index.html` | `index.html` | 4 | 10 | 40 | 40.0% | 8.70% |
| 7 | `scripts/keymap.mjs` | `data/rw2-easy.js` | 5 | 469 | 13 | 38.5% | 1.05% |
| 8 | `e2e/gallery.spec.ts` | `tests/results-download-contract.test.js` | 6 | 1010 | 17 | 35.3% | 0.59% |
| 9 | `e2e/gallery.spec.ts` | `tests/tools-contract.test.js` | 9 | 1010 | 27 | 33.3% | 0.88% |
| 10 | `e2e/gallery.spec.ts` | `tests/tool-move-contract.test.js` | 7 | 1010 | 21 | 33.3% | 0.68% |

#### SetExam, X8 by shared fingerprints

| # | Our file | Reference file | Shared fp | Our fp | Ref fp | Containment | Jaccard |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | `src/screens/results/Results.css` | `styles.css` | 14 | 988 | 2045 | 1.4% | 0.46% |
| 2 | `src/screens/annotate/AnnotationSheet.css` | `styles.css` | 11 | 257 | 2045 | 4.3% | 0.48% |
| 3 | `src/screens/navigator/navigator.css` | `styles.css` | 9 | 250 | 2045 | 3.6% | 0.39% |
| 4 | `src/gallery/gallery.css` | `styles.css` | 9 | 523 | 2045 | 1.7% | 0.35% |
| 5 | `src/components/SymbolPicker.css` | `styles.css` | 8 | 149 | 2045 | 5.4% | 0.37% |
| 6 | `src/screens/annotate/AnnotationSheet.css` | `bluebook-pixel-fidelity.css` | 8 | 257 | 930 | 3.1% | 0.68% |
| 7 | `src/screens/completion/Completion.css` | `styles.css` | 7 | 176 | 2045 | 4.0% | 0.32% |
| 8 | `src/screens/setup/Setup.css` | `styles.css` | 7 | 249 | 2045 | 2.8% | 0.31% |
| 9 | `src/screens/frame/Timer.css` | `styles.css` | 6 | 120 | 2045 | 5.0% | 0.28% |
| 10 | `desktop-smoke/probes.mjs` | `bluebook-fidelity-enhancement.js` | 6 | 1315 | 398 | 1.5% | 0.35% |

#### SAT-test-simulator, N12 by containment

| # | Our file | Reference file | Shared fp | Our fp | Ref fp | Containment | Jaccard |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | `scripts/keymap.mjs` | `src/constants.ts` | 7 | 469 | 18 | 38.9% | 1.46% |
| 2 | `desktop-smoke/checks.test.mjs` | `src/constants.ts` | 6 | 681 | 18 | 33.3% | 0.87% |
| 3 | `desktop-smoke/fake-app.mjs` | `src/constants.ts` | 6 | 1202 | 18 | 33.3% | 0.49% |
| 4 | `desktop-smoke/support.test.mjs` | `src/constants.ts` | 6 | 900 | 18 | 33.3% | 0.66% |
| 5 | `src/assets/own/artwork/completion-illustration.svg` | `public/themes/tet/settings_icon_tet.svg` | 4 | 45 | 14 | 28.6% | 7.27% |
| 6 | `e2e/keys.spec.ts` | `src/constants.ts` | 5 | 773 | 18 | 27.8% | 0.64% |
| 7 | `e2e/visual-coverage.spec.ts` | `src/constants.ts` | 5 | 825 | 18 | 27.8% | 0.60% |
| 8 | `scripts/native-inventory.test.mjs` | `src/constants.ts` | 5 | 1049 | 18 | 27.8% | 0.47% |
| 9 | `src/screens/home/model.test.ts` | `src/constants.ts` | 5 | 383 | 18 | 27.8% | 1.26% |
| 10 | `src/styles/tokens.ts` | `src/constants.ts` | 5 | 88 | 18 | 27.8% | 4.95% |

#### SAT-test-simulator, X8 by shared fingerprints

| # | Our file | Reference file | Shared fp | Our fp | Ref fp | Containment | Jaccard |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | `src/gallery/Gallery.tsx` | `src/App.tsx` | 13 | 1424 | 4294 | 0.9% | 0.23% |
| 2 | `src/components/ResponseEditor.tsx` | `src/App.tsx` | 9 | 713 | 4294 | 1.3% | 0.18% |
| 3 | `src/gallery/Gallery.tsx` | `src/components/MusicPlayer.tsx` | 9 | 1424 | 824 | 1.1% | 0.40% |
| 4 | `src/screens/results/ResultsScreen.tsx` | `src/App.tsx` | 8 | 369 | 4294 | 2.2% | 0.17% |
| 5 | `src/screens/annotate/AnnotationSheet.tsx` | `src/components/Header.tsx` | 7 | 425 | 282 | 2.5% | 1.00% |
| 6 | `src/screens/results/Review.tsx` | `src/App.tsx` | 7 | 930 | 4294 | 0.8% | 0.13% |
| 7 | `src/gallery/Gallery.tsx` | `src/components/ThemeEditorPage.tsx` | 7 | 1424 | 1111 | 0.6% | 0.28% |
| 8 | `src/screens/completion/Completion.tsx` | `src/App.tsx` | 6 | 212 | 4294 | 2.8% | 0.13% |
| 9 | `src/screens/frame/DirectionsPanel.tsx` | `src/components/DesmosCalculator.tsx` | 6 | 258 | 219 | 2.7% | 1.27% |
| 10 | `src/screens/navigator/Navigator.tsx` | `src/components/Header.tsx` | 6 | 270 | 282 | 2.2% | 1.10% |

#### openboard, N12 by containment

| # | Our file | Reference file | Shared fp | Our fp | Ref fp | Containment | Jaccard |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | `e2e/annotate.spec.ts` | `package.json` | 4 | 1154 | 17 | 23.5% | 0.34% |
| 2 | `e2e/break.spec.ts` | `package.json` | 4 | 984 | 17 | 23.5% | 0.40% |
| 3 | `e2e/directions.spec.ts` | `package.json` | 4 | 790 | 17 | 23.5% | 0.50% |
| 4 | `e2e/eliminator.spec.ts` | `package.json` | 4 | 913 | 17 | 23.5% | 0.43% |
| 5 | `e2e/frame.spec.ts` | `package.json` | 4 | 1072 | 17 | 23.5% | 0.37% |
| 6 | `e2e/more.spec.ts` | `package.json` | 4 | 857 | 17 | 23.5% | 0.46% |
| 7 | `e2e/navigator.spec.ts` | `package.json` | 4 | 997 | 17 | 23.5% | 0.40% |
| 8 | `e2e/question.spec.ts` | `package.json` | 4 | 893 | 17 | 23.5% | 0.44% |
| 9 | `e2e/timer.spec.ts` | `package.json` | 4 | 1070 | 17 | 23.5% | 0.37% |
| 10 | `e2e/workspace.spec.ts` | `package.json` | 4 | 1934 | 17 | 23.5% | 0.21% |

#### openboard, X8 by shared fingerprints

| # | Our file | Reference file | Shared fp | Our fp | Ref fp | Containment | Jaccard |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | `src/screens/results/Results.css` | `public/style.css` | 22 | 988 | 3214 | 2.2% | 0.53% |
| 2 | `src/gallery/gallery.css` | `public/style.css` | 19 | 523 | 3214 | 3.6% | 0.51% |
| 3 | `src/screens/annotate/AnnotationSheet.css` | `public/style.css` | 16 | 257 | 3214 | 6.2% | 0.46% |
| 4 | `src/screens/results/Results.css` | `public/hub.html` | 13 | 988 | 1119 | 1.3% | 0.62% |
| 5 | `src/screens/navigator/navigator.css` | `public/style.css` | 9 | 250 | 3214 | 3.6% | 0.26% |
| 6 | `src/gallery/gallery.css` | `public/hub.html` | 9 | 523 | 1119 | 1.7% | 0.55% |
| 7 | `src/components/SymbolPicker.css` | `public/style.css` | 8 | 149 | 3214 | 5.4% | 0.24% |
| 8 | `src/screens/completion/Completion.css` | `public/style.css` | 8 | 176 | 3214 | 4.5% | 0.24% |
| 9 | `src/screens/results/Results.css` | `public/dmca.html` | 8 | 988 | 659 | 1.2% | 0.49% |
| 10 | `src/screens/results/Results.css` | `public/stats.html` | 7 | 988 | 567 | 1.2% | 0.45% |

Every pair in these eighty rows is above the threshold and has a verdict below. Four of the five highest X8 pairs for SAT-Practice involve one reference file, `scripts/make-icons.mjs`; see F-08. The X8 lists for SetExam and openboard are led by style sheets, and the list for SAT-test-simulator by our developer gallery page against that project's single large component.

### Supplement: pairs above the threshold

**Result.** 850 pairs are above the unchanged threshold: 274 for SAT-Practice, 345 for SetExam, 140 for SAT-test-simulator and 91 for openboard. 482 are generic idiom and 368 are independent. **None carries the reference's own names, strings, comments, logic or layout in the app's code.** Six pairs, all against one SAT-Practice script, are generic idiom by the definition but large enough that I raise them for review as F-08.

The count is five times that of the main report because these projects are larger and have what the first three lacked: sizeable test suites (code V) and hand-written style sheets (code L).

**How each verdict was reached.** For every listed pair I extracted every matched run in the passes that triggered it and in X8: 9,429 runs. Each run was assigned a reason code, and none was left unassigned. With this many runs I did not read each one singly. What I read myself, both sides:

- every distinct identical run of 13 tokens or more (111 of them);
- every distinct identical run of 10 to 12 tokens that a filter did not recognise as a CSS declaration list, closing tags, test scaffolding or a hook prelude (64 of 210);
- every normalised run of 40 tokens or more, grouped by the reference region it hits (37 regions, plus those of F-08);
- every run that my first set of rules left unassigned (125, all short scraps);
- samples of each code.

The remaining short runs were assigned by rule from their token content. A verdict of **independent** means the pair has no run of 8 identical tokens. **Generic idiom** means it has one, and every such run is boilerplate from the code list.

The longest identical runs, by kind:

- **58 tokens:** a checksum table loop inside a PNG writer, extended scope only (F-08). The same pair has runs of 42, 20 and 14 tokens, and three sibling pairs have runs of 41, 32 and 32.
- **33 tokens, the longest in the primary scope:** the usual guard before reading the browser's text selection (no selection, no range, or collapsed, then take the first range). Ours is at `src/gallery/BlockGallery.tsx:37`; a shorter form is at `src/screens/more/MoreTools.tsx:21`. The reference file is SAT-Practice `src/ui/highlight.ts:30`. The functions around the guard differ on the two sides. Code A, a browser API call.
- **25 tokens:** the declarations that pin an empty `::after` bar to the bottom edge of its box. Ours are at `src/screens/workspace/workspace.css:33` and `src/components/ToolButton.css:14`; the reference is one SetExam override sheet. I checked the context: ours is the bar under a selected source tab and the underline of an open tool label, theirs decorates a different element. Code L.
- **22 tokens:** a responsive grid declaration (`repeat(auto-fit, minmax(…))` with one gap), at `src/screens/results/Results.css:53` and in an openboard page. Code L.
- **21 tokens:** a one-line sleep helper around `setTimeout`, in our desktop smoke scripts and a SetExam test page.
- **20 tokens:** a uniqueness assertion in a test, and dispatching an `input` event in a test.

The longest normalised run is 112 tokens. It is an array of string literals with different contents on the two sides (code O).

Codes used: V 2,838, O 1,819, L 1,523, F 1,051, I 855, A 387, J 349, H 256, M 171, T 71, P 59, C 38, E 6, K 6. Codes I, H, J, O, T, E, F, A and C are as defined above. The others:

| Code | What the matched runs are |
|---|---|
| V | Test-runner scaffolding: `expect(…)` chains, `describe` and `it` closures, set-up and tear-down blocks. Same shape; the things asserted differ. |
| L | CSS layout declaration lists beyond resets: flex and grid alignment, gaps, positioning, sizes. |
| M | Markup document heads and SVG element attribute lists (`viewBox`, `fill`, `stroke`). |
| P | A file-format routine for PNG: the signature bytes, the checksum table loop and chunk framing. See F-08. |
| K | Configuration and manifest keys (compiler options, package manifest fields). |

Rows are numbered S1 to S850 to keep them apart from rows 1 to 172. Rows marked F-08: S2, S4, S8, S38, S43, S63.

#### SAT-Practice (274 pairs: 212 generic idiom, 62 independent)

| # | Our file | Reference file | Triggered by | N12 shared (containment) | N25 shared | X8 shared | Longest exact run (tokens) | Longest normalised run (tokens) | Verdict | Reasons |
|---:|---|---|---|---:|---:|---:|---:|---:|---|---|
| S1 | `desktop-smoke/checks.test.mjs` | `src/ui/report.ts` | N12 | 6 (15.0%) | 0 | 0 | 0 | 21 | independent | I O |
| S2 | `desktop-smoke/fake-app.mjs` | `scripts/make-icons.mjs` | N25+X8 | 23 (9.7%) | 4 | 13 | 32 | 45 | generic idiom | P F A (F-08) |
| S3 | `desktop-smoke/fake-app.mjs` | `src/ui/practice.ts` | N25 | 5 (1.2%) | 2 | 0 | 8 | 35 | generic idiom | F O |
| S4 | `desktop-smoke/png.mjs` | `scripts/make-icons.mjs` | X8 | 5 (2.7%) | 0 | 5 | 22 | 0 | generic idiom | F P (F-08) |
| S5 | `desktop-smoke/probes.mjs` | `src/ai.ts` | X8 | 6 (1.3%) | 0 | 4 | 15 | 0 | generic idiom | F A |
| S6 | `desktop-smoke/probes.mjs` | `src/main.ts` | N12+X8 | 4 (22.2%) | 0 | 2 | 8 | 27 | generic idiom | A F |
| S7 | `desktop-smoke/probes.mjs` | `src/ui/dom.ts` | X8 | 6 (3.4%) | 0 | 4 | 13 | 0 | generic idiom | A F |
| S8 | `desktop-smoke/support.test.mjs` | `scripts/make-icons.mjs` | N25+X8 | 24 (10.1%) | 5 | 13 | 32 | 42 | generic idiom | P F A I (F-08) |
| S9 | `desktop-smoke/support.test.mjs` | `src/app.ts` | N25 | 8 (1.0%) | 2 | 0 | 0 | 38 | independent | I |
| S10 | `desktop-smoke/support.test.mjs` | `src/ui/report.ts` | N12 | 6 (15.0%) | 0 | 0 | 0 | 24 | independent | O I |
| S11 | `e2e/annotations.spec.ts` | `src/main.ts` | N12 | 3 (16.7%) | 0 | 0 | 8 | 27 | generic idiom | A F |
| S12 | `e2e/annotations.spec.ts` | `tests/routing.test.ts` | N12 | 4 (20.0%) | 0 | 0 | 8 | 18 | generic idiom | V I F |
| S13 | `e2e/blocks.spec.ts` | `src/logic/validation.ts` | X8 | 7 (2.1%) | 0 | 4 | 10 | 0 | generic idiom | T |
| S14 | `e2e/blocks.spec.ts` | `tests/validation.test.ts` | X8 | 12 (10.6%) | 1 | 4 | 10 | 0 | generic idiom | V F |
| S15 | `e2e/completion.spec.ts` | `src/ui/runner.ts` | N25 | 6 (0.7%) | 2 | 0 | 0 | 30 | independent | I |
| S16 | `e2e/directions.spec.ts` | `src/main.ts` | N12 | 3 (16.7%) | 0 | 1 | 8 | 14 | generic idiom | A F |
| S17 | `e2e/editor.spec.ts` | `src/ui/practice.ts` | N25 | 8 (2.0%) | 2 | 0 | 0 | 34 | independent | O I |
| S18 | `e2e/editor.spec.ts` | `src/ui/settings.ts` | N25 | 8 (2.4%) | 2 | 0 | 0 | 43 | independent | O I |
| S19 | `e2e/editor.spec.ts` | `tests/routing.test.ts` | N12 | 4 (20.0%) | 0 | 0 | 8 | 16 | generic idiom | F V I |
| S20 | `e2e/frame.spec.ts` | `tests/validation.test.ts` | X8 | 6 (5.3%) | 0 | 4 | 11 | 0 | generic idiom | V F |
| S21 | `e2e/home.spec.ts` | `src/app.ts` | N25 | 9 (1.1%) | 2 | 0 | 0 | 40 | independent | I |
| S22 | `e2e/home.spec.ts` | `tests/routing.test.ts` | N12 | 4 (20.0%) | 0 | 0 | 8 | 15 | generic idiom | I V F |
| S23 | `e2e/keys.spec.ts` | `tests/routing.test.ts` | N12 | 3 (15.0%) | 0 | 0 | 8 | 19 | generic idiom | F I V |
| S24 | `e2e/offline-subset.spec.ts` | `src/ui/results.ts` | N25 | 9 (2.4%) | 2 | 0 | 0 | 35 | independent | I |
| S25 | `e2e/picker-placement.spec.ts` | `src/ui/results.ts` | N25 | 6 (2.1%) | 2 | 0 | 0 | 42 | independent | I |
| S26 | `e2e/results.spec.ts` | `tests/routing.test.ts` | N12 | 3 (15.0%) | 0 | 0 | 8 | 16 | generic idiom | V I F |
| S27 | `e2e/robustness.spec.ts` | `src/app.ts` | N25 | 9 (2.2%) | 2 | 0 | 0 | 32 | independent | I |
| S28 | `e2e/robustness.spec.ts` | `src/ui/home.ts` | N25 | 7 (2.5%) | 2 | 0 | 0 | 38 | independent | I |
| S29 | `e2e/sittings.spec.ts` | `tests/routing.test.ts` | N12 | 3 (15.0%) | 0 | 0 | 8 | 15 | generic idiom | V F I |
| S30 | `e2e/support/coverage.ts` | `src/ai.ts` | N12 | 6 (24.0%) | 0 | 0 | 0 | 23 | independent | I T O |
| S31 | `e2e/support/coverage.ts` | `src/ui/results.ts` | N12 | 4 (16.0%) | 0 | 0 | 0 | 21 | independent | I T |
| S32 | `e2e/support/coverage.ts` | `src/ui/runner.ts` | N12 | 4 (16.0%) | 0 | 0 | 0 | 23 | independent | I T F |
| S33 | `e2e/sweep-harness.spec.ts` | `tests/routing.test.ts` | N12 | 3 (15.0%) | 0 | 0 | 0 | 18 | independent | V I |
| S34 | `e2e/workspace.spec.ts` | `tests/routing.test.ts` | N12 | 4 (20.0%) | 0 | 0 | 8 | 16 | generic idiom | F V I |
| S35 | `index.html` | `index.html` | X8 | 0 | 0 | 1 | 10 | 0 | generic idiom | M |
| S36 | `scripts/check-desktop-config.test.mjs` | `src/app.ts` | N25 | 6 (1.9%) | 2 | 0 | 0 | 38 | independent | I |
| S37 | `scripts/check-desktop-locks.mjs` | `src/ui/settings.ts` | N25 | 4 (4.8%) | 2 | 0 | 0 | 25 | independent | I |
| S38 | `scripts/desktop-alpine/matrix/probe.mjs` | `scripts/make-icons.mjs` | N12+N25+X8 | 54 (22.8%) | 17 | 39 | 58 | 75 | generic idiom | F P A I (F-08) |
| S39 | `scripts/desktop-alpine/rust-notices.mjs` | `src/ui/practice.ts` | N12 | 4 (15.4%) | 1 | 0 | 0 | 30 | independent | I |
| S40 | `scripts/desktop-alpine/rust-notices.mjs` | `src/ui/runner.ts` | N12 | 4 (15.4%) | 1 | 0 | 0 | 32 | independent | I |
| S41 | `scripts/desktop-alpine/rust-notices.mjs` | `src/ui/settings.ts` | N12 | 4 (15.4%) | 1 | 0 | 0 | 32 | independent | I |
| S42 | `scripts/desktop-alpine/tests/apk-inventory.test.mjs` | `src/app.ts` | N25 | 4 (7.8%) | 2 | 0 | 0 | 35 | independent | I |
| S43 | `scripts/e2e-harness.test.ts` | `scripts/make-icons.mjs` | N25+X8 | 12 (5.6%) | 2 | 17 | 41 | 42 | generic idiom | P A (F-08) |
| S44 | `scripts/e2e-harness.test.ts` | `src/ui/runner.ts` | N25 | 6 (2.8%) | 2 | 0 | 8 | 30 | generic idiom | I T |
| S45 | `scripts/e2e-harness.test.ts` | `src/ui/settings.ts` | N25 | 8 (3.8%) | 2 | 0 | 0 | 32 | independent | I |
| S46 | `scripts/e2e-harness.test.ts` | `tests/answers.test.ts` | N12+X8 | 8 (17.8%) | 0 | 4 | 13 | 21 | generic idiom | V I F |
| S47 | `scripts/e2e-harness.test.ts` | `tests/expr.test.ts` | N12 | 9 (20.5%) | 0 | 2 | 12 | 21 | generic idiom | V I F |
| S48 | `scripts/e2e-harness.test.ts` | `tests/routing.test.ts` | N12 | 4 (20.0%) | 0 | 1 | 11 | 21 | generic idiom | V I F |
| S49 | `scripts/e2e-harness.test.ts` | `tests/validation.test.ts` | X8 | 12 (10.6%) | 0 | 5 | 13 | 0 | generic idiom | V F I |
| S50 | `scripts/fonts.test.ts` | `src/ui/runner.ts` | N25 | 8 (1.8%) | 2 | 0 | 8 | 32 | generic idiom | I T |
| S51 | `scripts/fonts.test.ts` | `tests/routing.test.ts` | N12 | 4 (20.0%) | 0 | 0 | 11 | 20 | generic idiom | V I F |
| S52 | `scripts/fonts.test.ts` | `tests/validation.test.ts` | X8 | 9 (8.0%) | 0 | 4 | 11 | 0 | generic idiom | V I |
| S53 | `scripts/icons.test.ts` | `tests/expr.test.ts` | N12 | 7 (15.9%) | 0 | 1 | 13 | 20 | generic idiom | V I F |
| S54 | `scripts/icons.test.ts` | `tests/routing.test.ts` | N12 | 5 (25.0%) | 0 | 1 | 13 | 22 | generic idiom | V I F |
| S55 | `scripts/icons.test.ts` | `tests/timer.test.ts` | N12 | 9 (15.0%) | 0 | 1 | 13 | 22 | generic idiom | V I F |
| S56 | `scripts/native-inventory-notices.test.mjs` | `src/app.ts` | N25 | 8 (1.2%) | 2 | 0 | 0 | 32 | independent | I |
| S57 | `scripts/native-inventory.test.mjs` | `src/app.ts` | N25 | 7 (0.9%) | 2 | 0 | 0 | 42 | independent | I |
| S58 | `scripts/native-inventory.test.mjs` | `src/ui/home.ts` | N25 | 5 (1.8%) | 2 | 0 | 0 | 32 | independent | I |
| S59 | `scripts/native-inventory.test.mjs` | `tests/routing.test.ts` | N12 | 3 (15.0%) | 0 | 0 | 0 | 20 | independent | I V |
| S60 | `scripts/parity.test.ts` | `src/app.ts` | N25 | 11 (2.9%) | 2 | 0 | 10 | 37 | generic idiom | I F |
| S61 | `scripts/read-package.ts` | `src/ui/results.ts` | N25 | 6 (4.3%) | 3 | 0 | 0 | 48 | independent | I |
| S62 | `scripts/read-package.ts` | `src/ui/settings.ts` | N25 | 6 (4.3%) | 2 | 0 | 0 | 35 | independent | I |
| S63 | `scripts/sweep.test.ts` | `scripts/make-icons.mjs` | X8 | 5 (2.1%) | 0 | 8 | 16 | 0 | generic idiom | P A (F-08) |
| S64 | `scripts/sweep.test.ts` | `tests/answers.test.ts` | N12+X8 | 10 (22.2%) | 0 | 4 | 13 | 32 | generic idiom | V I F |
| S65 | `scripts/sweep.test.ts` | `tests/routing.test.ts` | N12 | 3 (15.0%) | 0 | 1 | 12 | 17 | generic idiom | V I F P |
| S66 | `scripts/sweep.test.ts` | `tests/validation.test.ts` | X8 | 14 (12.4%) | 0 | 4 | 13 | 0 | generic idiom | V F I |
| S67 | `src/annotations/selection.test.ts` | `src/main.ts` | N12 | 4 (22.2%) | 1 | 1 | 8 | 28 | generic idiom | A F |
| S68 | `src/annotations/selection.test.ts` | `tests/answers.test.ts` | X8 | 6 (13.3%) | 0 | 4 | 12 | 0 | generic idiom | V I |
| S69 | `src/annotations/selection.test.ts` | `tests/routing.test.ts` | N12 | 6 (30.0%) | 0 | 0 | 10 | 20 | generic idiom | V I |
| S70 | `src/annotations/selection.test.ts` | `tests/scoring.test.ts` | X8 | 7 (8.1%) | 0 | 4 | 12 | 0 | generic idiom | V I |
| S71 | `src/components/Checkbox.css` | `src/styles.css` | N12 | 15 (20.5%) | 0 | 1 | 11 | 29 | generic idiom | L |
| S72 | `src/components/Dialog.tsx` | `src/ui/modal.ts` | X8 | 3 (1.7%) | 0 | 6 | 14 | 0 | generic idiom | A F |
| S73 | `src/components/Dialog.tsx` | `src/ui/runner.ts` | X8 | 5 (2.9%) | 0 | 4 | 11 | 0 | generic idiom | A F |
| S74 | `src/components/Disclosure.css` | `src/styles.css` | N12 | 6 (19.4%) | 0 | 1 | 11 | 23 | generic idiom | L |
| S75 | `src/components/IconButton.css` | `src/styles.css` | N12 | 11 (19.3%) | 0 | 1 | 13 | 28 | generic idiom | L |
| S76 | `src/components/ResponseEditor.css` | `src/styles.css` | N12 | 13 (24.1%) | 0 | 1 | 11 | 22 | generic idiom | L |
| S77 | `src/components/ResponseEditor.test.ts` | `tests/routing.test.ts` | N12 | 4 (20.0%) | 0 | 1 | 11 | 20 | generic idiom | V I F |
| S78 | `src/components/ResponseEditor.tsx` | `src/ui/practice.ts` | N25 | 11 (2.7%) | 2 | 0 | 0 | 32 | independent | I O |
| S79 | `src/components/SplitPanes.test.ts` | `tests/answers.test.ts` | N12 | 9 (20.0%) | 0 | 2 | 13 | 24 | generic idiom | V I F |
| S80 | `src/components/SplitPanes.test.ts` | `tests/expr.test.ts` | N12 | 14 (31.8%) | 1 | 1 | 13 | 30 | generic idiom | V I F |
| S81 | `src/components/SplitPanes.test.ts` | `tests/routing.test.ts` | N12 | 6 (30.0%) | 0 | 1 | 13 | 22 | generic idiom | V I F |
| S82 | `src/components/SplitPanes.test.ts` | `tests/timer.test.ts` | N12 | 9 (15.0%) | 0 | 1 | 13 | 20 | generic idiom | V I F |
| S83 | `src/components/SymbolPicker.css` | `src/styles.css` | N12+X8 | 19 (17.9%) | 0 | 6 | 15 | 23 | generic idiom | L |
| S84 | `src/components/line-reader.test.ts` | `tests/routing.test.ts` | N12 | 4 (20.0%) | 0 | 1 | 13 | 21 | generic idiom | V I F |
| S85 | `src/components/line-reader.test.ts` | `tests/validation.test.ts` | X8 | 7 (7.6%) | 0 | 4 | 13 | 0 | generic idiom | V I |
| S86 | `src/components/reveal.test.ts` | `tests/answers.test.ts` | N12 | 7 (15.6%) | 0 | 1 | 13 | 22 | generic idiom | V I F |
| S87 | `src/components/reveal.test.ts` | `tests/expr.test.ts` | N12 | 9 (20.5%) | 1 | 1 | 13 | 29 | generic idiom | V I F |
| S88 | `src/components/reveal.test.ts` | `tests/routing.test.ts` | N12 | 7 (35.0%) | 0 | 1 | 13 | 32 | generic idiom | V I F |
| S89 | `src/content/exam-catalogue.test.ts` | `tests/routing.test.ts` | N12 | 3 (15.0%) | 0 | 1 | 13 | 20 | generic idiom | V I F |
| S90 | `src/content/exam-catalogue.test.ts` | `tests/validation.test.ts` | N25 | 9 (8.0%) | 2 | 1 | 13 | 38 | generic idiom | V I F |
| S91 | `src/content/generated.test.ts` | `src/app.ts` | N25 | 8 (5.5%) | 2 | 0 | 8 | 44 | generic idiom | I F |
| S92 | `src/content/generated.test.ts` | `src/ui/home.ts` | N25 | 6 (4.1%) | 2 | 0 | 0 | 33 | independent | I |
| S93 | `src/content/generated.test.ts` | `src/ui/results.ts` | N25 | 7 (4.8%) | 2 | 0 | 0 | 42 | independent | I |
| S94 | `src/content/generated.test.ts` | `src/ui/settings.ts` | N25 | 7 (4.8%) | 2 | 0 | 8 | 37 | generic idiom | F I |
| S95 | `src/content/generated.test.ts` | `tests/answers.test.ts` | N12 | 7 (15.6%) | 0 | 1 | 13 | 25 | generic idiom | V I F |
| S96 | `src/content/generated.test.ts` | `tests/routing.test.ts` | N12 | 6 (30.0%) | 0 | 1 | 13 | 20 | generic idiom | V I F |
| S97 | `src/content/loader.test.ts` | `tests/routing.test.ts` | N12 | 5 (25.0%) | 0 | 1 | 13 | 18 | generic idiom | V F I |
| S98 | `src/content/loader.test.ts` | `tests/validation.test.ts` | N12 | 18 (15.9%) | 0 | 3 | 13 | 22 | generic idiom | V F I |
| S99 | `src/content/loader.ts` | `src/ai.ts` | N25 | 22 (4.9%) | 3 | 2 | 11 | 36 | generic idiom | F I T O |
| S100 | `src/content/strict-json.test.ts` | `tests/answers.test.ts` | N12+N25 | 10 (25.6%) | 3 | 3 | 13 | 49 | generic idiom | V I F |
| S101 | `src/content/strict-json.test.ts` | `tests/bank.test.ts` | N12+N25 | 11 (28.2%) | 3 | 1 | 13 | 49 | generic idiom | V I F |
| S102 | `src/content/strict-json.test.ts` | `tests/expr.test.ts` | N12 | 8 (20.5%) | 0 | 1 | 13 | 31 | generic idiom | V I F |
| S103 | `src/content/strict-json.test.ts` | `tests/routing.test.ts` | N12 | 5 (25.0%) | 0 | 1 | 13 | 25 | generic idiom | V I F |
| S104 | `src/content/strict-json.test.ts` | `tests/scoring.test.ts` | N12+X8 | 6 (15.4%) | 0 | 4 | 13 | 21 | generic idiom | V I |
| S105 | `src/content/strict-json.test.ts` | `tests/timer.test.ts` | N12 | 8 (20.5%) | 0 | 1 | 13 | 25 | generic idiom | V I F |
| S106 | `src/content/strict-json.test.ts` | `tests/validation.test.ts` | N12 | 7 (17.9%) | 0 | 1 | 13 | 27 | generic idiom | V I F |
| S107 | `src/content/types.ts` | `src/ai.ts` | N25 | 2 (6.7%) | 2 | 0 | 0 | 28 | independent | T |
| S108 | `src/content/types.ts` | `src/context.ts` | N12 | 5 (16.7%) | 0 | 0 | 0 | 16 | independent | I T |
| S109 | `src/content/types.ts` | `src/types.ts` | N12 | 5 (16.7%) | 0 | 0 | 0 | 22 | independent | T |
| S110 | `src/editor/editor.test.ts` | `tests/answers.test.ts` | N12 | 7 (15.6%) | 0 | 3 | 13 | 22 | generic idiom | V I F |
| S111 | `src/editor/editor.test.ts` | `tests/routing.test.ts` | N12 | 5 (25.0%) | 0 | 0 | 8 | 21 | generic idiom | V F I |
| S112 | `src/editor/editor.test.ts` | `tests/timer.test.ts` | N12 | 9 (15.0%) | 0 | 1 | 9 | 21 | generic idiom | V I F |
| S113 | `src/editor/editor.test.ts` | `tests/validation.test.ts` | X8 | 13 (11.5%) | 0 | 6 | 13 | 0 | generic idiom | V F |
| S114 | `src/engine/index.ts` | `src/app.ts` | N25 | 12 (2.7%) | 2 | 0 | 0 | 31 | independent | I |
| S115 | `src/engine/matrix.test.ts` | `src/ui/runner.ts` | N25 | 4 (2.2%) | 2 | 0 | 0 | 33 | independent | I |
| S116 | `src/engine/scoring.test.ts` | `tests/scoring.test.ts` | X8 | 6 (7.0%) | 0 | 4 | 11 | 0 | generic idiom | V I |
| S117 | `src/engine/snapshot.test.ts` | `src/ui/runner.ts` | N25 | 8 (1.6%) | 2 | 0 | 0 | 33 | independent | I |
| S118 | `src/engine/time.test.ts` | `tests/routing.test.ts` | N12 | 3 (15.0%) | 0 | 1 | 13 | 20 | generic idiom | V I F |
| S119 | `src/engine/time.test.ts` | `tests/timer.test.ts` | N12 | 16 (26.7%) | 0 | 3 | 13 | 22 | generic idiom | V I O F |
| S120 | `src/gallery/BlockGallery.tsx` | `src/ui/highlight.ts` | X8 | 10 (2.5%) | 1 | 7 | 33 | 0 | generic idiom | A F T |
| S121 | `src/gallery/block-gallery.css` | `src/styles.css` | X8 | 18 (14.6%) | 0 | 4 | 13 | 0 | generic idiom | L |
| S122 | `src/gallery/editor-lab.css` | `src/styles.css` | N12+N25 | 10 (16.7%) | 3 | 3 | 13 | 34 | generic idiom | L |
| S123 | `src/gallery/editor-lab.tsx` | `src/app.ts` | N25 | 10 (3.5%) | 3 | 0 | 0 | 45 | independent | I |
| S124 | `src/gallery/gallery.css` | `src/styles.css` | N12+X8 | 59 (16.8%) | 1 | 8 | 13 | 30 | generic idiom | L |
| S125 | `src/render/Blocks.test.ts` | `tests/routing.test.ts` | N12 | 6 (30.0%) | 0 | 1 | 13 | 20 | generic idiom | V I F |
| S126 | `src/render/Blocks.test.ts` | `tests/timer.test.ts` | N12 | 9 (15.0%) | 0 | 1 | 13 | 22 | generic idiom | V I F |
| S127 | `src/render/plan.test.ts` | `tests/expr.test.ts` | N12 | 7 (15.9%) | 0 | 1 | 13 | 22 | generic idiom | V I F |
| S128 | `src/render/plan.test.ts` | `tests/routing.test.ts` | N12 | 5 (25.0%) | 0 | 1 | 13 | 21 | generic idiom | V F I |
| S129 | `src/render/plan.ts` | `src/ai.ts` | N25 | 9 (2.8%) | 2 | 0 | 0 | 28 | independent | T |
| S130 | `src/screens/annotate/AnnotateTool.tsx` | `src/ui/modal.ts` | X8 | 5 (2.0%) | 0 | 4 | 12 | 0 | generic idiom | A |
| S131 | `src/screens/annotate/AnnotateTool.tsx` | `src/ui/runner.ts` | X8 | 10 (2.5%) | 0 | 5 | 13 | 0 | generic idiom | A |
| S132 | `src/screens/annotate/AnnotationSheet.css` | `src/styles.css` | N12+X8 | 35 (19.3%) | 1 | 9 | 14 | 28 | generic idiom | L |
| S133 | `src/screens/annotate/model.test.ts` | `tests/routing.test.ts` | N12 | 3 (15.0%) | 0 | 1 | 11 | 17 | generic idiom | V I F |
| S134 | `src/screens/annotate/model.ts` | `src/ai.ts` | N25 | 2 (1.2%) | 2 | 0 | 0 | 28 | independent | T |
| S135 | `src/screens/completion/Completion.css` | `src/styles.css` | N12+X8 | 24 (17.9%) | 0 | 7 | 13 | 22 | generic idiom | L |
| S136 | `src/screens/frame/Break.css` | `src/styles.css` | X8 | 7 (7.5%) | 0 | 8 | 15 | 0 | generic idiom | L |
| S137 | `src/screens/frame/DirectionsPanel.tsx` | `src/ui/modal.ts` | X8 | 2 (1.1%) | 0 | 7 | 14 | 0 | generic idiom | A F |
| S138 | `src/screens/frame/DirectionsPanel.tsx` | `src/ui/runner.ts` | X8 | 9 (5.1%) | 1 | 5 | 11 | 0 | generic idiom | A F |
| S139 | `src/screens/frame/ExamFrame.css` | `src/styles.css` | X8 | 6 (3.2%) | 0 | 4 | 12 | 0 | generic idiom | L |
| S140 | `src/screens/frame/ExamFrame.test.ts` | `tests/answers.test.ts` | N12+X8 | 8 (17.8%) | 0 | 4 | 14 | 22 | generic idiom | V I F |
| S141 | `src/screens/frame/ExamFrame.test.ts` | `tests/routing.test.ts` | N12 | 5 (25.0%) | 0 | 1 | 12 | 23 | generic idiom | V I F |
| S142 | `src/screens/frame/ExamFrame.test.ts` | `tests/timer.test.ts` | N12 | 9 (15.0%) | 0 | 2 | 12 | 23 | generic idiom | V I F |
| S143 | `src/screens/frame/Timer.css` | `src/styles.css` | X8 | 12 (12.9%) | 0 | 4 | 13 | 0 | generic idiom | L |
| S144 | `src/screens/frame/break.test.ts` | `tests/answers.test.ts` | N12+X8 | 7 (15.6%) | 0 | 5 | 12 | 22 | generic idiom | V I F |
| S145 | `src/screens/frame/break.test.ts` | `tests/routing.test.ts` | N12 | 5 (25.0%) | 0 | 1 | 12 | 18 | generic idiom | V I F |
| S146 | `src/screens/frame/break.test.ts` | `tests/scoring.test.ts` | X8 | 6 (7.0%) | 0 | 5 | 13 | 0 | generic idiom | V F I |
| S147 | `src/screens/frame/break.test.ts` | `tests/timer.test.ts` | N12 | 9 (15.0%) | 0 | 3 | 12 | 23 | generic idiom | V I F O |
| S148 | `src/screens/frame/break.test.ts` | `tests/validation.test.ts` | X8 | 8 (7.1%) | 0 | 4 | 12 | 0 | generic idiom | V I F |
| S149 | `src/screens/frame/directions.test.ts` | `tests/answers.test.ts` | N12 | 7 (15.6%) | 0 | 3 | 12 | 18 | generic idiom | V I F |
| S150 | `src/screens/frame/directions.test.ts` | `tests/routing.test.ts` | N12 | 7 (35.0%) | 0 | 1 | 12 | 20 | generic idiom | V I F |
| S151 | `src/screens/frame/directions.test.ts` | `tests/scoring.test.ts` | X8 | 7 (8.1%) | 0 | 4 | 12 | 0 | generic idiom | F V I |
| S152 | `src/screens/frame/directions.test.ts` | `tests/selection.test.ts` | X8 | 13 (11.4%) | 0 | 4 | 20 | 0 | generic idiom | F V I |
| S153 | `src/screens/frame/directions.test.ts` | `tests/timer.test.ts` | N12 | 10 (16.7%) | 0 | 2 | 12 | 19 | generic idiom | V I F |
| S154 | `src/screens/frame/model.test.ts` | `tests/routing.test.ts` | N12+N25 | 6 (30.0%) | 3 | 1 | 13 | 36 | generic idiom | V I F |
| S155 | `src/screens/frame/model.test.ts` | `tests/scoring.test.ts` | X8 | 5 (5.8%) | 0 | 4 | 13 | 0 | generic idiom | V I F |
| S156 | `src/screens/frame/timer-model.test.ts` | `tests/answers.test.ts` | N12+X8 | 8 (17.8%) | 0 | 4 | 12 | 21 | generic idiom | V I F |
| S157 | `src/screens/frame/timer-model.test.ts` | `tests/expr.test.ts` | N12 | 7 (15.9%) | 0 | 1 | 12 | 21 | generic idiom | V I F |
| S158 | `src/screens/frame/timer-model.test.ts` | `tests/routing.test.ts` | N12 | 6 (30.0%) | 0 | 1 | 12 | 21 | generic idiom | V I F |
| S159 | `src/screens/frame/timer-model.test.ts` | `tests/timer.test.ts` | N12 | 13 (21.7%) | 0 | 2 | 12 | 21 | generic idiom | V I O F |
| S160 | `src/screens/frame/timer-model.test.ts` | `tests/validation.test.ts` | X8 | 13 (11.5%) | 0 | 4 | 12 | 0 | generic idiom | V I F |
| S161 | `src/screens/home/model.test.ts` | `src/ui/report.ts` | N12 | 6 (15.0%) | 0 | 0 | 0 | 24 | independent | O I |
| S162 | `src/screens/home/model.test.ts` | `src/ui/results.ts` | N25 | 8 (2.1%) | 3 | 0 | 0 | 35 | independent | I |
| S163 | `src/screens/home/model.test.ts` | `tests/routing.test.ts` | N12 | 4 (20.0%) | 0 | 1 | 12 | 17 | generic idiom | V I F |
| S164 | `src/screens/more/More.css` | `src/styles.css` | X8 | 10 (9.2%) | 0 | 5 | 11 | 0 | generic idiom | L |
| S165 | `src/screens/more/MoreTools.tsx` | `src/ui/highlight.ts` | X8 | 4 (1.0%) | 0 | 4 | 18 | 0 | generic idiom | A F |
| S166 | `src/screens/more/more.test.ts` | `src/app.ts` | N25 | 7 (2.2%) | 2 | 0 | 0 | 48 | independent | I |
| S167 | `src/screens/more/more.test.ts` | `src/ui/home.ts` | N25 | 5 (1.8%) | 2 | 0 | 0 | 33 | independent | I |
| S168 | `src/screens/more/more.test.ts` | `src/ui/results.ts` | N25 | 7 (2.2%) | 2 | 0 | 0 | 42 | independent | I |
| S169 | `src/screens/more/more.test.ts` | `src/ui/settings.ts` | N25 | 7 (2.2%) | 2 | 0 | 0 | 41 | independent | I |
| S170 | `src/screens/more/more.test.ts` | `tests/answers.test.ts` | N12 | 7 (15.6%) | 0 | 2 | 13 | 23 | generic idiom | V I F |
| S171 | `src/screens/more/more.test.ts` | `tests/expr.test.ts` | N12 | 7 (15.9%) | 0 | 1 | 13 | 19 | generic idiom | V I F |
| S172 | `src/screens/more/more.test.ts` | `tests/routing.test.ts` | N12 | 5 (25.0%) | 0 | 1 | 13 | 17 | generic idiom | V I F |
| S173 | `src/screens/navigator/Navigator.tsx` | `src/ui/highlight.ts` | X8 | 3 (1.5%) | 0 | 4 | 12 | 0 | generic idiom | A F |
| S174 | `src/screens/navigator/model.test.ts` | `tests/answers.test.ts` | N12+X8 | 9 (20.0%) | 0 | 6 | 13 | 22 | generic idiom | V I F |
| S175 | `src/screens/navigator/model.test.ts` | `tests/bank.test.ts` | N12 | 13 (16.0%) | 0 | 2 | 13 | 32 | generic idiom | V I O F |
| S176 | `src/screens/navigator/model.test.ts` | `tests/expr.test.ts` | N12 | 11 (25.0%) | 0 | 2 | 13 | 25 | generic idiom | V I F |
| S177 | `src/screens/navigator/model.test.ts` | `tests/routing.test.ts` | N12 | 9 (45.0%) | 0 | 1 | 13 | 27 | generic idiom | V I F |
| S178 | `src/screens/navigator/model.test.ts` | `tests/scoring.test.ts` | X8 | 6 (7.0%) | 0 | 5 | 13 | 0 | generic idiom | V I F |
| S179 | `src/screens/navigator/model.test.ts` | `tests/timer.test.ts` | N12 | 14 (23.3%) | 0 | 1 | 13 | 26 | generic idiom | V I F |
| S180 | `src/screens/navigator/model.test.ts` | `tests/validation.test.ts` | X8 | 10 (8.8%) | 0 | 5 | 13 | 0 | generic idiom | V I F |
| S181 | `src/screens/navigator/navigator.css` | `src/styles.css` | N12+X8 | 30 (16.9%) | 0 | 7 | 15 | 26 | generic idiom | L |
| S182 | `src/screens/question/QuestionPane.css` | `src/styles.css` | X8 | 22 (10.4%) | 1 | 5 | 14 | 0 | generic idiom | L |
| S183 | `src/screens/question/QuestionPane.test.ts` | `tests/answers.test.ts` | N12 | 10 (22.2%) | 0 | 3 | 14 | 21 | generic idiom | V I F |
| S184 | `src/screens/question/QuestionPane.test.ts` | `tests/bank.test.ts` | X8 | 10 (12.3%) | 0 | 4 | 12 | 0 | generic idiom | V O F I |
| S185 | `src/screens/question/QuestionPane.test.ts` | `tests/expr.test.ts` | N12 | 8 (18.2%) | 0 | 1 | 12 | 21 | generic idiom | V I F |
| S186 | `src/screens/question/QuestionPane.test.ts` | `tests/routing.test.ts` | N12 | 7 (35.0%) | 0 | 1 | 12 | 21 | generic idiom | V I F |
| S187 | `src/screens/question/QuestionPane.test.ts` | `tests/selection.test.ts` | N12 | 18 (15.8%) | 0 | 3 | 12 | 25 | generic idiom | V I O F |
| S188 | `src/screens/question/QuestionPane.test.ts` | `tests/timer.test.ts` | N12 | 11 (18.3%) | 0 | 2 | 12 | 21 | generic idiom | V I F |
| S189 | `src/screens/question/QuestionPane.tsx` | `src/ui/results.ts` | N25 | 6 (5.9%) | 2 | 0 | 0 | 40 | independent | I |
| S190 | `src/screens/question/QuestionPane.tsx` | `src/ui/settings.ts` | N25 | 4 (3.9%) | 2 | 0 | 0 | 35 | independent | I |
| S191 | `src/screens/question/model.test.ts` | `tests/answers.test.ts` | N12+X8 | 9 (20.0%) | 0 | 6 | 14 | 22 | generic idiom | V I F |
| S192 | `src/screens/question/model.test.ts` | `tests/bank.test.ts` | N12 | 15 (18.5%) | 0 | 3 | 13 | 23 | generic idiom | V I F O |
| S193 | `src/screens/question/model.test.ts` | `tests/expr.test.ts` | N12 | 12 (27.3%) | 0 | 1 | 13 | 25 | generic idiom | V I F |
| S194 | `src/screens/question/model.test.ts` | `tests/routing.test.ts` | N12 | 7 (35.0%) | 0 | 1 | 13 | 23 | generic idiom | V I F |
| S195 | `src/screens/question/model.test.ts` | `tests/scoring.test.ts` | N12+X8 | 16 (18.6%) | 0 | 5 | 13 | 30 | generic idiom | V I O F |
| S196 | `src/screens/question/model.test.ts` | `tests/selection.test.ts` | X8 | 17 (14.9%) | 0 | 6 | 20 | 0 | generic idiom | V F I |
| S197 | `src/screens/question/model.test.ts` | `tests/timer.test.ts` | N12 | 13 (21.7%) | 0 | 2 | 13 | 25 | generic idiom | V I O F |
| S198 | `src/screens/question/model.test.ts` | `tests/validation.test.ts` | X8 | 12 (10.6%) | 0 | 5 | 14 | 0 | generic idiom | V I |
| S199 | `src/screens/results/Results.css` | `src/styles.css` | N25+X8 | 73 (11.7%) | 4 | 14 | 16 | 38 | generic idiom | L |
| S200 | `src/screens/results/index.ts` | `src/app.ts` | N12 | 4 (40.0%) | 0 | 0 | 0 | 17 | independent | I |
| S201 | `src/screens/results/model.test.ts` | `tests/answers.test.ts` | N12 | 7 (15.6%) | 0 | 3 | 13 | 20 | generic idiom | V I F |
| S202 | `src/screens/results/model.test.ts` | `tests/bank.test.ts` | N12 | 15 (18.5%) | 0 | 1 | 13 | 21 | generic idiom | V I F |
| S203 | `src/screens/results/model.test.ts` | `tests/routing.test.ts` | N12 | 4 (20.0%) | 0 | 1 | 13 | 17 | generic idiom | V I F |
| S204 | `src/screens/results/model.test.ts` | `tests/timer.test.ts` | N12 | 9 (15.0%) | 0 | 2 | 13 | 21 | generic idiom | V O I F |
| S205 | `src/screens/results/model.test.ts` | `tests/validation.test.ts` | X8 | 10 (8.8%) | 0 | 4 | 13 | 0 | generic idiom | V I F |
| S206 | `src/screens/results/model.ts` | `src/context.ts` | N12 | 12 (15.2%) | 0 | 0 | 0 | 22 | independent | T O |
| S207 | `src/screens/setup/model.test.ts` | `tests/answers.test.ts` | N12+X8 | 7 (15.6%) | 0 | 4 | 13 | 23 | generic idiom | V I F |
| S208 | `src/screens/setup/model.test.ts` | `tests/routing.test.ts` | N12 | 4 (20.0%) | 0 | 1 | 13 | 20 | generic idiom | V I F |
| S209 | `src/screens/window/ReadOnlyNotice.css` | `src/styles.css` | N12+X8 | 7 (18.4%) | 0 | 3 | 13 | 17 | generic idiom | L |
| S210 | `src/screens/workspace/Workspace.tsx` | `src/ui/highlight.ts` | X8 | 16 (4.0%) | 0 | 5 | 13 | 0 | generic idiom | A F |
| S211 | `src/screens/workspace/index.ts` | `src/app.ts` | N12 | 3 (30.0%) | 0 | 0 | 0 | 17 | independent | I |
| S212 | `src/screens/workspace/model.test.ts` | `tests/answers.test.ts` | N12 | 7 (15.6%) | 0 | 2 | 12 | 24 | generic idiom | V I F |
| S213 | `src/screens/workspace/model.test.ts` | `tests/bank.test.ts` | N12 | 17 (21.0%) | 0 | 0 | 9 | 27 | generic idiom | V I F O |
| S214 | `src/screens/workspace/model.test.ts` | `tests/expr.test.ts` | N12 | 9 (20.5%) | 0 | 0 | 10 | 27 | generic idiom | V I F |
| S215 | `src/screens/workspace/model.test.ts` | `tests/routing.test.ts` | N12 | 7 (35.0%) | 0 | 0 | 8 | 21 | generic idiom | V I F |
| S216 | `src/screens/workspace/model.test.ts` | `tests/timer.test.ts` | N12 | 10 (16.7%) | 0 | 0 | 8 | 21 | generic idiom | V I F O |
| S217 | `src/shell/annotate.test.ts` | `src/app.ts` | N25 | 9 (2.5%) | 2 | 0 | 0 | 42 | independent | I |
| S218 | `src/shell/annotate.test.ts` | `tests/answers.test.ts` | X8 | 6 (13.3%) | 0 | 4 | 12 | 0 | generic idiom | V F |
| S219 | `src/shell/annotate.test.ts` | `tests/routing.test.ts` | N12 | 5 (25.0%) | 0 | 0 | 8 | 21 | generic idiom | V I F |
| S220 | `src/shell/annotate.test.ts` | `tests/scoring.test.ts` | X8 | 3 (3.5%) | 0 | 4 | 12 | 0 | generic idiom | V F |
| S221 | `src/shell/app.test.ts` | `tests/answers.test.ts` | N12 | 7 (15.6%) | 0 | 3 | 13 | 22 | generic idiom | V I F |
| S222 | `src/shell/app.test.ts` | `tests/expr.test.ts` | N12 | 7 (15.9%) | 0 | 1 | 13 | 21 | generic idiom | V I F |
| S223 | `src/shell/app.test.ts` | `tests/routing.test.ts` | N12 | 3 (15.0%) | 0 | 1 | 13 | 21 | generic idiom | I V F |
| S224 | `src/shell/app.test.ts` | `tests/scoring.test.ts` | X8 | 6 (7.0%) | 0 | 4 | 13 | 0 | generic idiom | I V F |
| S225 | `src/shell/hooks/response-editor.test.ts` | `tests/routing.test.ts` | N12 | 3 (15.0%) | 0 | 0 | 8 | 18 | generic idiom | V I F |
| S226 | `src/shell/keymap.test.ts` | `src/app.ts` | N25 | 13 (2.0%) | 3 | 0 | 0 | 38 | independent | I O |
| S227 | `src/shell/keymap.test.ts` | `src/ui/home.ts` | N25 | 7 (2.5%) | 2 | 0 | 0 | 35 | independent | I |
| S228 | `src/shell/keymap.test.ts` | `tests/answers.test.ts` | N12 | 8 (17.8%) | 0 | 3 | 13 | 22 | generic idiom | V I F |
| S229 | `src/shell/keymap.test.ts` | `tests/expr.test.ts` | N12 | 8 (18.2%) | 0 | 1 | 13 | 22 | generic idiom | V I F |
| S230 | `src/shell/keymap.test.ts` | `tests/routing.test.ts` | N12 | 4 (20.0%) | 0 | 1 | 13 | 21 | generic idiom | V I F |
| S231 | `src/shell/keymap.test.ts` | `tests/validation.test.ts` | X8 | 13 (11.5%) | 1 | 4 | 13 | 0 | generic idiom | V I F |
| S232 | `src/shell/keys.test.ts` | `src/ui/practice.ts` | N25 | 4 (1.0%) | 2 | 0 | 0 | 35 | independent | O |
| S233 | `src/shell/keys.test.ts` | `tests/routing.test.ts` | N12 | 6 (30.0%) | 0 | 1 | 13 | 20 | generic idiom | V I F |
| S234 | `src/shell/keys.test.ts` | `tests/timer.test.ts` | N12 | 10 (16.7%) | 0 | 2 | 13 | 20 | generic idiom | V I F |
| S235 | `src/shell/keys.test.ts` | `tests/validation.test.ts` | X8 | 11 (9.7%) | 1 | 4 | 13 | 0 | generic idiom | V I F |
| S236 | `src/shell/reader.test.ts` | `tests/routing.test.ts` | N12 | 4 (20.0%) | 0 | 1 | 13 | 23 | generic idiom | V I F |
| S237 | `src/shell/reader.test.ts` | `tests/validation.test.ts` | X8 | 4 (3.5%) | 0 | 4 | 13 | 0 | generic idiom | V I F |
| S238 | `src/shell/root.tsx` | `src/app.ts` | N25 | 19 (2.3%) | 5 | 0 | 0 | 38 | independent | I O |
| S239 | `src/shell/session.test.ts` | `tests/answers.test.ts` | X8 | 2 (4.4%) | 0 | 4 | 13 | 0 | generic idiom | F V I |
| S240 | `src/shell/session.test.ts` | `tests/routing.test.ts` | N12 | 3 (15.0%) | 0 | 1 | 13 | 15 | generic idiom | I V F |
| S241 | `src/shell/sitting-keys.test.ts` | `tests/routing.test.ts` | N12 | 3 (15.0%) | 0 | 1 | 13 | 20 | generic idiom | V I F |
| S242 | `src/shell/workspace.test.ts` | `src/ui/results.ts` | N25 | 9 (2.4%) | 2 | 0 | 8 | 35 | generic idiom | O I |
| S243 | `src/shell/workspace.test.ts` | `src/ui/settings.ts` | N25 | 10 (2.9%) | 3 | 0 | 0 | 45 | independent | I |
| S244 | `src/shell/workspace.test.ts` | `tests/answers.test.ts` | N12+X8 | 8 (17.8%) | 0 | 4 | 12 | 22 | generic idiom | V I F |
| S245 | `src/shell/workspace.test.ts` | `tests/routing.test.ts` | N12 | 6 (30.0%) | 0 | 0 | 11 | 19 | generic idiom | V I F |
| S246 | `src/shell/workspace.test.ts` | `tests/scoring.test.ts` | X8 | 8 (9.3%) | 0 | 4 | 13 | 0 | generic idiom | V F I |
| S247 | `src/shell/workspace.test.ts` | `tests/timer.test.ts` | N12 | 9 (15.0%) | 0 | 1 | 12 | 23 | generic idiom | V I F |
| S248 | `src/storage/files.test.ts` | `src/ui/practice.ts` | N25 | 8 (2.0%) | 2 | 0 | 0 | 28 | independent | I O |
| S249 | `src/storage/files.test.ts` | `tests/answers.test.ts` | X8 | 4 (8.9%) | 0 | 4 | 11 | 0 | generic idiom | V F |
| S250 | `src/storage/files.ts` | `src/native.ts` | X8 | 2 (1.4%) | 0 | 4 | 15 | 0 | generic idiom | A |
| S251 | `src/storage/index.test.ts` | `src/ui/practice.ts` | N25 | 8 (2.0%) | 2 | 0 | 0 | 36 | independent | I O |
| S252 | `src/storage/index.test.ts` | `tests/routing.test.ts` | N12 | 4 (20.0%) | 0 | 0 | 0 | 20 | independent | V I |
| S253 | `src/storage/index.test.ts` | `tests/timer.test.ts` | N12 | 9 (15.0%) | 0 | 0 | 0 | 20 | independent | V I |
| S254 | `src/storage/recovery.test.ts` | `tests/answers.test.ts` | X8 | 4 (8.9%) | 0 | 5 | 11 | 0 | generic idiom | V F |
| S255 | `src/storage/recovery.test.ts` | `tests/timer.test.ts` | N12 | 9 (15.0%) | 0 | 2 | 12 | 24 | generic idiom | V I O F |
| S256 | `src/styles/app.css` | `src/styles.css` | X8 | 3 (13.6%) | 0 | 3 | 13 | 0 | generic idiom | L |
| S257 | `src/styles/tokens.test.ts` | `src/ui/practice.ts` | N25 | 7 (2.7%) | 2 | 0 | 0 | 28 | independent | O |
| S258 | `src/styles/tokens.test.ts` | `tests/answers.test.ts` | N12 | 7 (15.6%) | 0 | 1 | 13 | 19 | generic idiom | V I F |
| S259 | `src/styles/tokens.test.ts` | `tests/routing.test.ts` | N12 | 5 (25.0%) | 0 | 1 | 13 | 21 | generic idiom | V I F |
| S260 | `src/text/lint-rule.test.ts` | `tests/answers.test.ts` | N12+N25 | 9 (20.0%) | 2 | 1 | 13 | 36 | generic idiom | V I F |
| S261 | `src/text/lint-rule.test.ts` | `tests/expr.test.ts` | N12+N25 | 10 (22.7%) | 3 | 1 | 13 | 47 | generic idiom | V I F |
| S262 | `src/text/lint-rule.test.ts` | `tests/routing.test.ts` | N12 | 4 (20.0%) | 0 | 1 | 13 | 19 | generic idiom | V I F |
| S263 | `src/text/marks.test.ts` | `tests/answers.test.ts` | N12 | 5 (23.8%) | 0 | 1 | 13 | 20 | generic idiom | V I F |
| S264 | `src/text/marks.test.ts` | `tests/bank.test.ts` | N12 | 7 (33.3%) | 0 | 1 | 13 | 22 | generic idiom | V I F |
| S265 | `src/text/marks.test.ts` | `tests/expr.test.ts` | N12 | 6 (28.6%) | 0 | 1 | 13 | 20 | generic idiom | V I F |
| S266 | `src/text/marks.test.ts` | `tests/routing.test.ts` | N12 | 3 (15.0%) | 0 | 1 | 13 | 20 | generic idiom | V I F |
| S267 | `src/text/marks.test.ts` | `tests/scoring.test.ts` | N12 | 5 (23.8%) | 0 | 1 | 13 | 20 | generic idiom | V I F |
| S268 | `src/text/marks.test.ts` | `tests/selection.test.ts` | N12 | 4 (19.0%) | 0 | 1 | 13 | 17 | generic idiom | V I F |
| S269 | `src/text/marks.test.ts` | `tests/timer.test.ts` | N12 | 5 (23.8%) | 0 | 1 | 13 | 20 | generic idiom | V I F |
| S270 | `src/text/marks.test.ts` | `tests/validation.test.ts` | N12 | 7 (33.3%) | 0 | 1 | 13 | 20 | generic idiom | V I F |
| S271 | `src/text/symbols.test.ts` | `tests/answers.test.ts` | N12 | 8 (17.8%) | 0 | 1 | 13 | 23 | generic idiom | V I F |
| S272 | `src/text/symbols.test.ts` | `tests/expr.test.ts` | N12 | 10 (22.7%) | 0 | 1 | 13 | 20 | generic idiom | V I F |
| S273 | `src/text/symbols.test.ts` | `tests/routing.test.ts` | N12 | 5 (25.0%) | 0 | 1 | 13 | 20 | generic idiom | V I F |
| S274 | `src/text/symbols.test.ts` | `tests/timer.test.ts` | N12 | 9 (15.0%) | 0 | 1 | 13 | 20 | generic idiom | V I F |

#### SetExam (345 pairs: 139 generic idiom, 206 independent)

| # | Our file | Reference file | Triggered by | N12 shared (containment) | N25 shared | X8 shared | Longest exact run (tokens) | Longest normalised run (tokens) | Verdict | Reasons |
|---:|---|---|---|---:|---:|---:|---:|---:|---|---|
| S275 | `desktop-smoke/checks.mjs` | `data/rw2-easy.js` | N12 | 3 (23.1%) | 0 | 0 | 0 | 22 | independent | O |
| S276 | `desktop-smoke/checks.mjs` | `tests/exam-finalization-contract.test.js` | N12 | 6 (15.0%) | 0 | 0 | 0 | 26 | independent | A O F E |
| S277 | `desktop-smoke/checks.mjs` | `tests/media-schema-contract.test.js` | N12 | 4 (15.4%) | 0 | 0 | 0 | 17 | independent | A O F E |
| S278 | `desktop-smoke/checks.mjs` | `tests/results-choice-breakdown-contract.test.js` | N12 | 4 (17.4%) | 0 | 0 | 0 | 25 | independent | A O E |
| S279 | `desktop-smoke/checks.mjs` | `tests/results-domain-report-contract.test.js` | N12 | 4 (18.2%) | 0 | 0 | 0 | 28 | independent | A O E |
| S280 | `desktop-smoke/checks.mjs` | `tests/results-download-contract.test.js` | N12 | 3 (17.6%) | 0 | 0 | 0 | 25 | independent | A O E |
| S281 | `desktop-smoke/checks.mjs` | `tests/spr-contract.test.js` | N12 | 7 (20.0%) | 1 | 0 | 0 | 30 | independent | V A E O |
| S282 | `desktop-smoke/checks.test.mjs` | `tests/results-download-contract.test.js` | N12 | 3 (17.6%) | 0 | 0 | 0 | 19 | independent | O A |
| S283 | `desktop-smoke/driver.mjs` | `tests/browser-smoke.html` | X8 | 2 (1.0%) | 0 | 4 | 20 | 0 | generic idiom | A F |
| S284 | `desktop-smoke/fake-app.mjs` | `bluebook-final-calibration.js` | N25 | 2 (2.3%) | 2 | 0 | 0 | 42 | independent | O |
| S285 | `desktop-smoke/fake-app.mjs` | `keyboard.js` | N25 | 4 (1.1%) | 2 | 0 | 0 | 52 | independent | O |
| S286 | `desktop-smoke/probes.mjs` | `bluebook-fidelity-enhancement.js` | N25+X8 | 24 (9.4%) | 2 | 6 | 15 | 32 | generic idiom | A F |
| S287 | `desktop-smoke/probes.mjs` | `bluebook-fidelity-refinements.js` | N25+X8 | 19 (4.8%) | 2 | 4 | 13 | 32 | generic idiom | A F |
| S288 | `desktop-smoke/probes.mjs` | `bluebook-module-transition.js` | N25 | 4 (8.3%) | 2 | 1 | 8 | 34 | generic idiom | A |
| S289 | `desktop-smoke/probes.mjs` | `room-code-enhancement.js` | N12 | 7 (16.7%) | 0 | 0 | 0 | 21 | independent | A O F |
| S290 | `desktop-smoke/probes.mjs` | `tests/browser-smoke.html` | X8 | 8 (4.2%) | 1 | 5 | 21 | 0 | generic idiom | F A |
| S291 | `desktop-smoke/probes.mjs` | `tests/results-report-smoke.html` | X8 | 9 (6.0%) | 0 | 4 | 11 | 0 | generic idiom | F A |
| S292 | `desktop-smoke/probes.mjs` | `tools-move-enhancement.js` | N25 | 14 (9.7%) | 2 | 0 | 10 | 33 | generic idiom | A F |
| S293 | `desktop-smoke/probes.mjs` | `unscheduled-break-enhancement.js` | N12+X8 | 13 (17.3%) | 1 | 4 | 13 | 28 | generic idiom | A F |
| S294 | `desktop-smoke/support.test.mjs` | `bluebook-final-calibration.js` | N25 | 3 (3.5%) | 3 | 1 | 9 | 30 | generic idiom | O A |
| S295 | `desktop-smoke/support.test.mjs` | `data/rw2-easy.js` | N12 | 3 (23.1%) | 0 | 0 | 0 | 19 | independent | O |
| S296 | `desktop-smoke/support.test.mjs` | `keyboard.js` | N25 | 4 (1.1%) | 2 | 0 | 0 | 30 | independent | O |
| S297 | `desktop-smoke/support.test.mjs` | `tests/session-guard.test.js` | X8 | 11 (4.5%) | 0 | 4 | 9 | 0 | generic idiom | V |
| S298 | `desktop-smoke/support.test.mjs` | `tests/spr-contract.test.js` | N12 | 6 (17.1%) | 0 | 2 | 9 | 19 | generic idiom | V A I P O |
| S299 | `desktop-smoke/webdriver.test.mjs` | `tests/results-download-contract.test.js` | N12 | 3 (17.6%) | 0 | 0 | 0 | 17 | independent | O V |
| S300 | `desktop-smoke/webdriver.test.mjs` | `tests/room-code-contract.test.js` | N12 | 4 (15.4%) | 0 | 0 | 0 | 19 | independent | O V |
| S301 | `desktop-smoke/webdriver.test.mjs` | `tests/source-table-a11y-contract.test.js` | N12 | 3 (25.0%) | 0 | 0 | 0 | 19 | independent | O |
| S302 | `desktop-smoke/webdriver.test.mjs` | `tests/spr-contract.test.js` | N12 | 7 (20.0%) | 1 | 0 | 0 | 29 | independent | V I |
| S303 | `e2e/annotate.spec.ts` | `app.js` | N25 | 7 (0.6%) | 2 | 0 | 0 | 40 | independent | O |
| S304 | `e2e/annotate.spec.ts` | `media-enhancement.js` | N25 | 6 (2.0%) | 2 | 0 | 0 | 36 | independent | F O |
| S305 | `e2e/annotate.spec.ts` | `sw.js` | N25 | 5 (6.2%) | 2 | 0 | 0 | 52 | independent | O |
| S306 | `e2e/annotate.spec.ts` | `tests/content-override-contract.test.js` | N25 | 3 (5.3%) | 2 | 0 | 0 | 52 | independent | O |
| S307 | `e2e/annotate.spec.ts` | `tests/static-contract.test.js` | N25 | 3 (5.8%) | 2 | 0 | 0 | 52 | independent | O |
| S308 | `e2e/annotate.spec.ts` | `tools-enhancement.js` | N25 | 7 (2.1%) | 2 | 2 | 14 | 35 | generic idiom | F A O |
| S309 | `e2e/annotations.spec.ts` | `bluebook-fidelity-enhancement.js` | N25 | 6 (2.4%) | 4 | 0 | 8 | 36 | generic idiom | A F |
| S310 | `e2e/annotations.spec.ts` | `bluebook-fidelity-refinements.js` | N25 | 7 (1.8%) | 2 | 1 | 8 | 36 | generic idiom | A F |
| S311 | `e2e/annotations.spec.ts` | `media-enhancement.js` | N25 | 11 (3.7%) | 3 | 0 | 8 | 32 | generic idiom | A O F |
| S312 | `e2e/annotations.spec.ts` | `tools-enhancement.js` | N25 | 11 (3.3%) | 2 | 0 | 0 | 32 | independent | O A F |
| S313 | `e2e/blocks.spec.ts` | `tests/accessibility-contract.test.js` | N12 | 6 (21.4%) | 0 | 0 | 0 | 22 | independent | O F |
| S314 | `e2e/blocks.spec.ts` | `tests/media-schema-contract.test.js` | N12 | 4 (15.4%) | 0 | 0 | 0 | 16 | independent | O F A |
| S315 | `e2e/blocks.spec.ts` | `tests/results-choice-breakdown-contract.test.js` | N12 | 6 (26.1%) | 0 | 0 | 0 | 20 | independent | O F A |
| S316 | `e2e/blocks.spec.ts` | `tests/results-domain-report-contract.test.js` | N12 | 7 (31.8%) | 0 | 0 | 0 | 22 | independent | O F A |
| S317 | `e2e/blocks.spec.ts` | `tests/results-download-contract.test.js` | N12 | 5 (29.4%) | 0 | 0 | 0 | 19 | independent | O F A |
| S318 | `e2e/blocks.spec.ts` | `tests/screen-fidelity-contract.test.js` | N12 | 8 (25.0%) | 0 | 0 | 0 | 19 | independent | O F A |
| S319 | `e2e/blocks.spec.ts` | `tests/tool-move-contract.test.js` | N12 | 5 (23.8%) | 0 | 0 | 0 | 19 | independent | O F A |
| S320 | `e2e/blocks.spec.ts` | `tests/tools-contract.test.js` | N12 | 7 (25.9%) | 0 | 0 | 0 | 22 | independent | O F A |
| S321 | `e2e/blocks.spec.ts` | `tests/unscheduled-break-contract.test.js` | N12 | 4 (19.0%) | 0 | 0 | 0 | 19 | independent | O F A |
| S322 | `e2e/break.spec.ts` | `app.js` | N25 | 5 (0.5%) | 2 | 0 | 0 | 40 | independent | O |
| S323 | `e2e/break.spec.ts` | `sw.js` | N25 | 3 (3.7%) | 2 | 0 | 0 | 42 | independent | O |
| S324 | `e2e/break.spec.ts` | `tests/content-override-contract.test.js` | N25 | 2 (3.5%) | 2 | 0 | 0 | 42 | independent | O |
| S325 | `e2e/break.spec.ts` | `tests/static-contract.test.js` | N25 | 4 (7.7%) | 2 | 0 | 0 | 42 | independent | O |
| S326 | `e2e/directions.spec.ts` | `bluebook-fidelity-refinements.js` | X8 | 5 (1.3%) | 0 | 4 | 12 | 0 | generic idiom | A F |
| S327 | `e2e/editor.spec.ts` | `tests/results-choice-breakdown-contract.test.js` | N12 | 5 (21.7%) | 0 | 0 | 0 | 21 | independent | O F |
| S328 | `e2e/editor.spec.ts` | `tests/results-domain-report-contract.test.js` | N12 | 5 (22.7%) | 0 | 0 | 0 | 24 | independent | O F |
| S329 | `e2e/editor.spec.ts` | `tests/results-download-contract.test.js` | N12 | 3 (17.6%) | 0 | 0 | 0 | 19 | independent | O F |
| S330 | `e2e/editor.spec.ts` | `tests/tools-contract.test.js` | N12 | 5 (18.5%) | 0 | 0 | 0 | 24 | independent | O F |
| S331 | `e2e/eliminator.spec.ts` | `tests/results-domain-report-contract.test.js` | N12 | 4 (18.2%) | 0 | 0 | 0 | 20 | independent | O F |
| S332 | `e2e/frame.spec.ts` | `app.js` | N25 | 8 (0.7%) | 2 | 0 | 8 | 40 | generic idiom | O A |
| S333 | `e2e/frame.spec.ts` | `media-touch-enhancement.js` | X8 | 1 (1.0%) | 0 | 4 | 14 | 0 | generic idiom | F |
| S334 | `e2e/frame.spec.ts` | `modal-enhancement.js` | X8 | 2 (1.9%) | 0 | 4 | 12 | 0 | generic idiom | F A |
| S335 | `e2e/frame.spec.ts` | `sw.js` | N25 | 4 (4.9%) | 2 | 0 | 0 | 82 | independent | O |
| S336 | `e2e/frame.spec.ts` | `tests/content-override-contract.test.js` | N25 | 2 (3.5%) | 2 | 0 | 0 | 82 | independent | O |
| S337 | `e2e/frame.spec.ts` | `tests/static-contract.test.js` | N25 | 3 (5.8%) | 2 | 0 | 0 | 56 | independent | O |
| S338 | `e2e/gallery.spec.ts` | `tests/accessibility-contract.test.js` | N12 | 7 (25.0%) | 1 | 0 | 0 | 29 | independent | O F V |
| S339 | `e2e/gallery.spec.ts` | `tests/calculator-contract.test.js` | N12 | 3 (16.7%) | 0 | 0 | 0 | 16 | independent | F V O |
| S340 | `e2e/gallery.spec.ts` | `tests/ci-contract.test.js` | N12 | 3 (18.8%) | 0 | 0 | 0 | 16 | independent | F V O |
| S341 | `e2e/gallery.spec.ts` | `tests/full-run-contract.test.js` | N12 | 3 (21.4%) | 0 | 0 | 0 | 16 | independent | F V O |
| S342 | `e2e/gallery.spec.ts` | `tests/highlight-notes-parity.test.js` | N12 | 3 (23.1%) | 0 | 0 | 0 | 16 | independent | F V O |
| S343 | `e2e/gallery.spec.ts` | `tests/line-reader-contract.test.js` | N12 | 3 (23.1%) | 0 | 0 | 0 | 16 | independent | F V O |
| S344 | `e2e/gallery.spec.ts` | `tests/media-touch-contract.test.js` | N12 | 3 (23.1%) | 0 | 0 | 0 | 16 | independent | F V O |
| S345 | `e2e/gallery.spec.ts` | `tests/qa-matrix-contract.test.js` | N12 | 3 (23.1%) | 0 | 0 | 0 | 16 | independent | F V O |
| S346 | `e2e/gallery.spec.ts` | `tests/reference-keyboard-contract.test.js` | N12 | 3 (20.0%) | 0 | 0 | 0 | 16 | independent | F V O |
| S347 | `e2e/gallery.spec.ts` | `tests/results-choice-breakdown-contract.test.js` | N12 | 7 (30.4%) | 0 | 0 | 0 | 27 | independent | F O V |
| S348 | `e2e/gallery.spec.ts` | `tests/results-domain-report-contract.test.js` | N12 | 9 (40.9%) | 1 | 0 | 0 | 33 | independent | O F V |
| S349 | `e2e/gallery.spec.ts` | `tests/results-download-contract.test.js` | N12 | 6 (35.3%) | 1 | 0 | 0 | 31 | independent | F O |
| S350 | `e2e/gallery.spec.ts` | `tests/room-code-contract.test.js` | N12 | 5 (19.2%) | 0 | 0 | 0 | 23 | independent | F O V |
| S351 | `e2e/gallery.spec.ts` | `tests/screen-fidelity-contract.test.js` | N12 | 7 (21.9%) | 0 | 0 | 0 | 25 | independent | F O V |
| S352 | `e2e/gallery.spec.ts` | `tests/static-contract.test.js` | N25 | 7 (13.5%) | 2 | 0 | 0 | 31 | independent | O |
| S353 | `e2e/gallery.spec.ts` | `tests/timer-warning-recovery-contract.test.js` | N12 | 3 (23.1%) | 0 | 0 | 0 | 16 | independent | F V O |
| S354 | `e2e/gallery.spec.ts` | `tests/tool-move-contract.test.js` | N12 | 7 (33.3%) | 0 | 0 | 0 | 29 | independent | O F V |
| S355 | `e2e/gallery.spec.ts` | `tests/tools-contract.test.js` | N12 | 9 (33.3%) | 1 | 0 | 0 | 33 | independent | O F V |
| S356 | `e2e/gallery.spec.ts` | `tests/unscheduled-break-contract.test.js` | N12 | 5 (23.8%) | 0 | 0 | 0 | 23 | independent | O F V |
| S357 | `e2e/global-setup.ts` | `tests/source-table-a11y-contract.test.js` | N12 | 3 (25.0%) | 0 | 0 | 0 | 19 | independent | O |
| S358 | `e2e/home.spec.ts` | `tests/calculator-contract.test.js` | N12 | 4 (22.2%) | 0 | 0 | 0 | 18 | independent | F O V |
| S359 | `e2e/home.spec.ts` | `tests/ci-contract.test.js` | N12 | 4 (25.0%) | 0 | 0 | 0 | 18 | independent | F O V |
| S360 | `e2e/home.spec.ts` | `tests/full-run-contract.test.js` | N12 | 4 (28.6%) | 0 | 0 | 0 | 18 | independent | F O V |
| S361 | `e2e/home.spec.ts` | `tests/highlight-notes-parity.test.js` | N12 | 4 (30.8%) | 0 | 0 | 0 | 18 | independent | F O V |
| S362 | `e2e/home.spec.ts` | `tests/line-reader-contract.test.js` | N12 | 4 (30.8%) | 0 | 0 | 0 | 18 | independent | F O V |
| S363 | `e2e/home.spec.ts` | `tests/media-touch-contract.test.js` | N12 | 4 (30.8%) | 0 | 0 | 0 | 18 | independent | F O V |
| S364 | `e2e/home.spec.ts` | `tests/note-and-sanitizer-contract.test.js` | N12 | 4 (19.0%) | 0 | 0 | 0 | 18 | independent | F O V |
| S365 | `e2e/home.spec.ts` | `tests/pages-deploy-contract.test.js` | N12 | 3 (25.0%) | 0 | 0 | 0 | 18 | independent | F V |
| S366 | `e2e/home.spec.ts` | `tests/qa-matrix-contract.test.js` | N12 | 4 (30.8%) | 0 | 0 | 0 | 18 | independent | F O V |
| S367 | `e2e/home.spec.ts` | `tests/reference-keyboard-contract.test.js` | N12 | 4 (26.7%) | 0 | 0 | 0 | 18 | independent | F O V |
| S368 | `e2e/home.spec.ts` | `tests/results-choice-breakdown-contract.test.js` | N12 | 4 (17.4%) | 0 | 0 | 0 | 18 | independent | F V O |
| S369 | `e2e/home.spec.ts` | `tests/results-domain-report-contract.test.js` | N12 | 4 (18.2%) | 0 | 0 | 0 | 18 | independent | F V O |
| S370 | `e2e/home.spec.ts` | `tests/results-download-choice-contract.test.js` | N12 | 3 (25.0%) | 0 | 0 | 0 | 18 | independent | F V |
| S371 | `e2e/home.spec.ts` | `tests/results-download-contract.test.js` | N12 | 3 (17.6%) | 0 | 0 | 0 | 18 | independent | F O V |
| S372 | `e2e/home.spec.ts` | `tests/room-code-contract.test.js` | N12 | 4 (15.4%) | 0 | 0 | 0 | 18 | independent | F V O |
| S373 | `e2e/home.spec.ts` | `tests/screen-fidelity-contract.test.js` | N12 | 5 (15.6%) | 0 | 0 | 0 | 18 | independent | F O V |
| S374 | `e2e/home.spec.ts` | `tests/timer-warning-recovery-contract.test.js` | N12 | 4 (30.8%) | 0 | 0 | 0 | 18 | independent | F O V |
| S375 | `e2e/home.spec.ts` | `tests/tool-move-contract.test.js` | N12 | 4 (19.0%) | 0 | 0 | 0 | 18 | independent | F O V |
| S376 | `e2e/home.spec.ts` | `tests/unscheduled-break-contract.test.js` | N12 | 4 (19.0%) | 0 | 0 | 0 | 18 | independent | F V O |
| S377 | `e2e/keys.spec.ts` | `bluebook-final-calibration.js` | N25 | 3 (3.5%) | 2 | 0 | 0 | 43 | independent | O |
| S378 | `e2e/keys.spec.ts` | `keyboard.js` | N25 | 3 (0.8%) | 2 | 0 | 0 | 42 | independent | O |
| S379 | `e2e/more.spec.ts` | `app.js` | N25 | 8 (0.9%) | 2 | 0 | 8 | 41 | generic idiom | A O |
| S380 | `e2e/more.spec.ts` | `sw.js` | N25 | 3 (3.7%) | 2 | 0 | 0 | 40 | independent | O |
| S381 | `e2e/more.spec.ts` | `tests/content-override-contract.test.js` | N25 | 2 (3.5%) | 2 | 0 | 0 | 40 | independent | O |
| S382 | `e2e/more.spec.ts` | `tests/static-contract.test.js` | N25 | 3 (5.8%) | 2 | 0 | 0 | 40 | independent | O |
| S383 | `e2e/question.spec.ts` | `tests/accessibility-contract.test.js` | N12 | 5 (17.9%) | 0 | 0 | 0 | 31 | independent | O F V |
| S384 | `e2e/question.spec.ts` | `tests/results-choice-breakdown-contract.test.js` | N12 | 5 (21.7%) | 0 | 0 | 0 | 20 | independent | O F V |
| S385 | `e2e/question.spec.ts` | `tests/results-domain-report-contract.test.js` | N12 | 5 (22.7%) | 0 | 0 | 0 | 26 | independent | O F V |
| S386 | `e2e/question.spec.ts` | `tests/results-download-contract.test.js` | N12 | 3 (17.6%) | 0 | 0 | 0 | 19 | independent | O F V |
| S387 | `e2e/reader.spec.ts` | `tests/results-download-contract.test.js` | N12 | 3 (17.6%) | 0 | 0 | 0 | 17 | independent | O |
| S388 | `e2e/results.spec.ts` | `tests/results-domain-report-contract.test.js` | N12 | 4 (18.2%) | 0 | 0 | 0 | 23 | independent | F O |
| S389 | `e2e/results.spec.ts` | `tests/results-download-contract.test.js` | N12 | 4 (23.5%) | 0 | 0 | 0 | 23 | independent | F O |
| S390 | `e2e/results.spec.ts` | `tests/room-code-contract.test.js` | N12 | 6 (23.1%) | 1 | 0 | 0 | 25 | independent | F O |
| S391 | `e2e/results.spec.ts` | `tests/source-table-a11y-contract.test.js` | N12 | 5 (41.7%) | 1 | 0 | 0 | 25 | independent | F O |
| S392 | `e2e/results.spec.ts` | `tests/tool-move-contract.test.js` | N12 | 4 (19.0%) | 0 | 0 | 0 | 23 | independent | F O |
| S393 | `e2e/tools-coverage.spec.ts` | `data/rw2-easy.js` | N12 | 3 (23.1%) | 0 | 0 | 0 | 18 | independent | O |
| S394 | `e2e/tools-coverage.spec.ts` | `tests/results-choice-breakdown-contract.test.js` | N12 | 4 (17.4%) | 0 | 0 | 0 | 20 | independent | O F |
| S395 | `e2e/tools-coverage.spec.ts` | `tests/results-domain-report-contract.test.js` | N12 | 4 (18.2%) | 0 | 0 | 0 | 24 | independent | O F |
| S396 | `e2e/workspace.spec.ts` | `tests/legacy-layer-contract.test.js` | N12 | 3 (20.0%) | 0 | 0 | 0 | 19 | independent | O F V |
| S397 | `e2e/workspace.spec.ts` | `tests/results-choice-breakdown-contract.test.js` | N12 | 4 (17.4%) | 0 | 0 | 0 | 20 | independent | O F V |
| S398 | `e2e/workspace.spec.ts` | `tests/results-domain-report-contract.test.js` | N12 | 5 (22.7%) | 0 | 0 | 0 | 26 | independent | O F V |
| S399 | `e2e/workspace.spec.ts` | `tests/results-download-contract.test.js` | N12 | 3 (17.6%) | 0 | 0 | 0 | 21 | independent | O F V |
| S400 | `e2e/workspace.spec.ts` | `tests/tools-contract.test.js` | N12 | 5 (18.5%) | 0 | 0 | 0 | 26 | independent | O F |
| S401 | `eslint-rules/no-literal-jsx-text.js` | `tests/results-choice-breakdown-contract.test.js` | N12 | 4 (17.4%) | 0 | 0 | 0 | 20 | independent | O |
| S402 | `eslint-rules/no-literal-jsx-text.js` | `tests/results-domain-report-contract.test.js` | N12 | 4 (18.2%) | 0 | 0 | 0 | 26 | independent | O |
| S403 | `eslint.config.js` | `app.js` | N12+N25 | 7 (15.9%) | 2 | 0 | 0 | 40 | independent | O A |
| S404 | `eslint.config.js` | `sw.js` | N25 | 3 (6.8%) | 2 | 0 | 0 | 60 | independent | A O |
| S405 | `eslint.config.js` | `tests/content-override-contract.test.js` | N25 | 2 (4.5%) | 2 | 0 | 0 | 60 | independent | A |
| S406 | `eslint.config.js` | `tests/static-contract.test.js` | N25 | 3 (6.8%) | 2 | 0 | 0 | 56 | independent | A |
| S407 | `gallery-blocks.html` | `index.html` | N12+X8 | 4 (40.0%) | 0 | 3 | 14 | 25 | generic idiom | M |
| S408 | `gallery-blocks.html` | `tests/browser-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S409 | `gallery-blocks.html` | `tests/calculator-resize-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S410 | `gallery-blocks.html` | `tests/full-run-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S411 | `gallery-blocks.html` | `tests/help-shortcut-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S412 | `gallery-blocks.html` | `tests/keyboard-shortcut-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S413 | `gallery-blocks.html` | `tests/line-reader-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S414 | `gallery-blocks.html` | `tests/media-lightbox-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S415 | `gallery-blocks.html` | `tests/media-touch-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S416 | `gallery-blocks.html` | `tests/mobile-layout-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S417 | `gallery-blocks.html` | `tests/reference-sheet-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S418 | `gallery-blocks.html` | `tests/results-choice-breakdown-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S419 | `gallery-blocks.html` | `tests/results-report-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S420 | `gallery-blocks.html` | `tests/results-spr-equivalence-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S421 | `gallery-blocks.html` | `tests/room-code-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S422 | `gallery-blocks.html` | `tests/timer-warning-recovery-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S423 | `gallery-blocks.html` | `tests/tool-move-keyboard-smoke.html` | X8 | 1 (10.0%) | 0 | 1 | 13 | 0 | generic idiom | M |
| S424 | `gallery-blocks.html` | `tests/ui-answer-run-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S425 | `gallery-blocks.html` | `tests/unscheduled-break-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S426 | `gallery-editor.html` | `index.html` | N12+X8 | 4 (40.0%) | 0 | 3 | 14 | 25 | generic idiom | M |
| S427 | `gallery-editor.html` | `tests/browser-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S428 | `gallery-editor.html` | `tests/calculator-resize-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S429 | `gallery-editor.html` | `tests/full-run-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S430 | `gallery-editor.html` | `tests/help-shortcut-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S431 | `gallery-editor.html` | `tests/keyboard-shortcut-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S432 | `gallery-editor.html` | `tests/line-reader-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S433 | `gallery-editor.html` | `tests/media-lightbox-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S434 | `gallery-editor.html` | `tests/media-touch-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S435 | `gallery-editor.html` | `tests/mobile-layout-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S436 | `gallery-editor.html` | `tests/reference-sheet-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S437 | `gallery-editor.html` | `tests/results-choice-breakdown-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S438 | `gallery-editor.html` | `tests/results-report-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S439 | `gallery-editor.html` | `tests/results-spr-equivalence-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S440 | `gallery-editor.html` | `tests/room-code-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S441 | `gallery-editor.html` | `tests/timer-warning-recovery-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S442 | `gallery-editor.html` | `tests/tool-move-keyboard-smoke.html` | X8 | 1 (10.0%) | 0 | 1 | 13 | 0 | generic idiom | M |
| S443 | `gallery-editor.html` | `tests/ui-answer-run-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S444 | `gallery-editor.html` | `tests/unscheduled-break-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S445 | `gallery.html` | `index.html` | N12+X8 | 4 (44.4%) | 0 | 3 | 14 | 25 | generic idiom | M |
| S446 | `gallery.html` | `tests/browser-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S447 | `gallery.html` | `tests/calculator-resize-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S448 | `gallery.html` | `tests/full-run-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S449 | `gallery.html` | `tests/help-shortcut-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S450 | `gallery.html` | `tests/keyboard-shortcut-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S451 | `gallery.html` | `tests/line-reader-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S452 | `gallery.html` | `tests/media-lightbox-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S453 | `gallery.html` | `tests/media-touch-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S454 | `gallery.html` | `tests/mobile-layout-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S455 | `gallery.html` | `tests/reference-sheet-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S456 | `gallery.html` | `tests/results-choice-breakdown-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S457 | `gallery.html` | `tests/results-report-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S458 | `gallery.html` | `tests/results-spr-equivalence-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S459 | `gallery.html` | `tests/room-code-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S460 | `gallery.html` | `tests/timer-warning-recovery-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S461 | `gallery.html` | `tests/tool-move-keyboard-smoke.html` | X8 | 1 (11.1%) | 0 | 1 | 13 | 0 | generic idiom | M |
| S462 | `gallery.html` | `tests/ui-answer-run-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S463 | `gallery.html` | `tests/unscheduled-break-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S464 | `index.html` | `index.html` | N12+X8 | 4 (40.0%) | 0 | 3 | 14 | 25 | generic idiom | M |
| S465 | `index.html` | `tests/browser-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S466 | `index.html` | `tests/calculator-resize-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S467 | `index.html` | `tests/full-run-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S468 | `index.html` | `tests/help-shortcut-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S469 | `index.html` | `tests/keyboard-shortcut-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S470 | `index.html` | `tests/line-reader-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S471 | `index.html` | `tests/media-lightbox-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S472 | `index.html` | `tests/media-touch-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S473 | `index.html` | `tests/mobile-layout-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S474 | `index.html` | `tests/reference-sheet-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S475 | `index.html` | `tests/results-choice-breakdown-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S476 | `index.html` | `tests/results-report-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S477 | `index.html` | `tests/results-spr-equivalence-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S478 | `index.html` | `tests/room-code-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S479 | `index.html` | `tests/timer-warning-recovery-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S480 | `index.html` | `tests/tool-move-keyboard-smoke.html` | X8 | 1 (10.0%) | 0 | 1 | 13 | 0 | generic idiom | M |
| S481 | `index.html` | `tests/ui-answer-run-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S482 | `index.html` | `tests/unscheduled-break-smoke.html` | X8 | 0 | 0 | 1 | 13 | 0 | generic idiom | M |
| S483 | `scripts/check-desktop-config.test.mjs` | `tests/source-table-a11y-contract.test.js` | N12 | 3 (25.0%) | 0 | 0 | 0 | 19 | independent | O |
| S484 | `scripts/check-no-python-native.test.mjs` | `tests/accessibility-contract.test.js` | N25 | 3 (10.7%) | 2 | 0 | 0 | 45 | independent | F |
| S485 | `scripts/check-no-python-native.test.mjs` | `tests/fidelity-refinement-contract.test.js` | N25 | 4 (6.1%) | 3 | 0 | 0 | 45 | independent | O F |
| S486 | `scripts/check-no-python-native.test.mjs` | `tests/results-download-contract.test.js` | N12 | 3 (17.6%) | 0 | 0 | 0 | 24 | independent | F O |
| S487 | `scripts/check-no-python-native.test.mjs` | `tests/static-contract.test.js` | N25 | 4 (7.7%) | 2 | 0 | 0 | 48 | independent | O F |
| S488 | `scripts/check-release-content.test.mjs` | `bluebook-final-calibration.js` | N25 | 2 (2.9%) | 2 | 0 | 0 | 42 | independent | O |
| S489 | `scripts/check-release-content.test.mjs` | `keyboard.js` | N25 | 3 (4.4%) | 3 | 0 | 0 | 55 | independent | O |
| S490 | `scripts/desktop-alpine/licence-policy.json` | `app.js` | N25 | 3 (5.4%) | 2 | 0 | 0 | 40 | independent | O |
| S491 | `scripts/desktop-alpine/licence-policy.json` | `sw.js` | N25 | 3 (5.4%) | 2 | 0 | 0 | 58 | independent | O |
| S492 | `scripts/desktop-alpine/licence-policy.json` | `tests/content-override-contract.test.js` | N25 | 2 (3.6%) | 2 | 0 | 0 | 58 | independent | O |
| S493 | `scripts/desktop-alpine/licence-policy.json` | `tests/static-contract.test.js` | N25 | 3 (5.8%) | 2 | 0 | 0 | 56 | independent | O |
| S494 | `scripts/desktop-alpine/matrix/print-check.test.mjs` | `tests/source-table-a11y-contract.test.js` | N12 | 3 (25.0%) | 0 | 0 | 0 | 19 | independent | O |
| S495 | `scripts/desktop-alpine/matrix/probe.mjs` | `tests/browser-smoke.html` | X8 | 9 (4.7%) | 1 | 4 | 21 | 0 | generic idiom | A F |
| S496 | `scripts/fonts.mjs` | `app.js` | N25 | 5 (1.9%) | 2 | 0 | 0 | 40 | independent | O |
| S497 | `scripts/fonts.mjs` | `sw.js` | N25 | 3 (3.7%) | 3 | 0 | 0 | 112 | independent | O |
| S498 | `scripts/fonts.mjs` | `tests/content-override-contract.test.js` | N25 | 2 (3.5%) | 3 | 0 | 0 | 85 | independent | O |
| S499 | `scripts/fonts.mjs` | `tests/static-contract.test.js` | N25 | 3 (5.8%) | 3 | 0 | 0 | 54 | independent | O |
| S500 | `scripts/fonts.test.ts` | `tests/accessibility-contract.test.js` | N25 | 1 (3.6%) | 2 | 0 | 0 | 36 | independent | V |
| S501 | `scripts/fonts.test.ts` | `tests/fidelity-refinement-contract.test.js` | N25 | 1 (1.5%) | 2 | 0 | 0 | 34 | independent | F |
| S502 | `scripts/fonts.test.ts` | `tests/static-contract.test.js` | N25 | 1 (1.9%) | 2 | 0 | 0 | 34 | independent | F |
| S503 | `scripts/icons.mjs` | `app.js` | N25 | 4 (2.3%) | 2 | 0 | 0 | 40 | independent | O |
| S504 | `scripts/icons.mjs` | `sw.js` | N25 | 4 (4.9%) | 2 | 0 | 0 | 56 | independent | O |
| S505 | `scripts/icons.mjs` | `tests/content-override-contract.test.js` | N25 | 2 (3.5%) | 2 | 0 | 0 | 56 | independent | O |
| S506 | `scripts/icons.mjs` | `tests/results-choice-breakdown-contract.test.js` | N12 | 4 (17.4%) | 0 | 0 | 0 | 20 | independent | O F |
| S507 | `scripts/icons.mjs` | `tests/results-domain-report-contract.test.js` | N12 | 4 (18.2%) | 0 | 0 | 0 | 26 | independent | O F |
| S508 | `scripts/icons.mjs` | `tests/static-contract.test.js` | N25 | 4 (7.7%) | 2 | 0 | 0 | 58 | independent | O |
| S509 | `scripts/keymap.mjs` | `data/rw2-easy.js` | N12 | 5 (38.5%) | 0 | 0 | 0 | 20 | independent | O |
| S510 | `scripts/lint.test.ts` | `bluebook-final-calibration.js` | N25 | 3 (6.0%) | 3 | 0 | 0 | 43 | independent | O I |
| S511 | `scripts/lint.test.ts` | `keyboard.js` | N25 | 2 (4.0%) | 2 | 0 | 0 | 109 | independent | O I |
| S512 | `scripts/native-inventory-policy.mjs` | `tests/results-choice-breakdown-contract.test.js` | N12 | 4 (17.4%) | 0 | 0 | 0 | 20 | independent | O |
| S513 | `scripts/native-inventory-policy.mjs` | `tests/results-domain-report-contract.test.js` | N12 | 4 (18.2%) | 0 | 0 | 0 | 22 | independent | O |
| S514 | `scripts/native-inventory.test.mjs` | `data/rw2-easy.js` | N12 | 3 (23.1%) | 0 | 0 | 0 | 19 | independent | O |
| S515 | `scripts/native-inventory.test.mjs` | `tests/results-domain-report-contract.test.js` | N12 | 4 (18.2%) | 1 | 0 | 0 | 32 | independent | O F |
| S516 | `scripts/native-inventory.test.mjs` | `tests/results-download-contract.test.js` | N12 | 3 (17.6%) | 0 | 0 | 0 | 24 | independent | O F |
| S517 | `scripts/release-no-python.test.mjs` | `tests/exam-finalization-contract.test.js` | N12 | 6 (15.0%) | 0 | 0 | 0 | 18 | independent | J O |
| S518 | `scripts/release-no-python.test.mjs` | `tests/results-domain-report-contract.test.js` | N12 | 4 (18.2%) | 0 | 0 | 0 | 15 | independent | J O |
| S519 | `scripts/release-no-python.test.mjs` | `tests/results-download-contract.test.js` | N12 | 4 (23.5%) | 0 | 0 | 0 | 15 | independent | J O |
| S520 | `scripts/release-no-python.test.mjs` | `tests/source-table-a11y-contract.test.js` | N12 | 3 (25.0%) | 0 | 0 | 0 | 15 | independent | J |
| S521 | `scripts/release-no-python.test.mjs` | `tests/tool-move-contract.test.js` | N12 | 4 (19.0%) | 0 | 0 | 0 | 15 | independent | J O |
| S522 | `scripts/release.test.ts` | `tests/accessibility-contract.test.js` | N12 | 7 (25.0%) | 0 | 0 | 0 | 29 | independent | F O V |
| S523 | `scripts/release.test.ts` | `tests/results-choice-breakdown-contract.test.js` | N12 | 4 (17.4%) | 0 | 0 | 0 | 25 | independent | O F |
| S524 | `scripts/release.test.ts` | `tests/results-domain-report-contract.test.js` | N12 | 5 (22.7%) | 0 | 0 | 0 | 29 | independent | O F |
| S525 | `scripts/release.test.ts` | `tests/results-download-contract.test.js` | N12 | 3 (17.6%) | 0 | 0 | 0 | 25 | independent | O F |
| S526 | `scripts/release.test.ts` | `tests/tools-contract.test.js` | N12 | 5 (18.5%) | 0 | 0 | 0 | 29 | independent | O F |
| S527 | `src/assets/own/artwork/completion-illustration.svg` | `assets/media/rainfall-chart.svg` | N12 | 5 (15.6%) | 0 | 0 | 0 | 28 | independent | M |
| S528 | `src/components/Dialog.css` | `media-enhancement.css` | X8 | 4 (3.9%) | 0 | 4 | 15 | 0 | generic idiom | L |
| S529 | `src/components/Dialog.tsx` | `modal-enhancement.js` | X8 | 2 (1.9%) | 0 | 4 | 14 | 0 | generic idiom | A F |
| S530 | `src/components/Disclosure.css` | `tools-move-enhancement.css` | X8 | 1 (12.5%) | 0 | 1 | 10 | 0 | generic idiom | L |
| S531 | `src/components/LineReader.css` | `styles.css` | X8 | 0 | 0 | 1 | 9 | 0 | generic idiom | L |
| S532 | `src/components/ResponseEditor.css` | `styles.css` | X8 | 5 (9.3%) | 0 | 4 | 13 | 0 | generic idiom | L |
| S533 | `src/components/ResponseEditor.test.ts` | `tests/results-choice-breakdown-contract.test.js` | N12 | 4 (17.4%) | 0 | 0 | 0 | 20 | independent | O |
| S534 | `src/components/ResponseEditor.test.ts` | `tests/results-domain-report-contract.test.js` | N12 | 4 (18.2%) | 0 | 0 | 0 | 24 | independent | O |
| S535 | `src/components/ResponseEditor.tsx` | `bluebook-final-calibration.js` | N25 | 3 (3.5%) | 3 | 0 | 0 | 45 | independent | O |
| S536 | `src/components/ResponseEditor.tsx` | `keyboard.js` | N25 | 4 (1.1%) | 2 | 0 | 8 | 43 | generic idiom | F A O |
| S537 | `src/components/SplitPanes.test.ts` | `tests/source-table-a11y-contract.test.js` | N12 | 3 (25.0%) | 0 | 0 | 0 | 22 | independent | V |
| S538 | `src/components/SymbolPicker.css` | `bluebook-pixel-fidelity.css` | X8 | 1 (0.9%) | 0 | 4 | 11 | 0 | generic idiom | L |
| S539 | `src/components/SymbolPicker.css` | `styles.css` | X8 | 8 (7.5%) | 0 | 8 | 13 | 0 | generic idiom | L |
| S540 | `src/components/ToolButton.css` | `bluebook-pixel-fidelity.css` | X8 | 3 (4.5%) | 0 | 4 | 21 | 0 | generic idiom | L |
| S541 | `src/components/line-reader.test.ts` | `tests/accessibility-contract.test.js` | N12 | 6 (21.4%) | 0 | 0 | 0 | 22 | independent | F O V |
| S542 | `src/components/line-reader.test.ts` | `tests/results-choice-breakdown-contract.test.js` | N12 | 4 (17.4%) | 0 | 0 | 0 | 22 | independent | F O V |
| S543 | `src/components/line-reader.test.ts` | `tests/results-domain-report-contract.test.js` | N12 | 5 (22.7%) | 0 | 0 | 0 | 22 | independent | F O V |
| S544 | `src/components/line-reader.test.ts` | `tests/results-download-contract.test.js` | N12 | 5 (29.4%) | 0 | 0 | 0 | 22 | independent | F O V |
| S545 | `src/components/line-reader.test.ts` | `tests/source-table-a11y-contract.test.js` | N12 | 3 (25.0%) | 0 | 0 | 0 | 20 | independent | F O V |
| S546 | `src/components/line-reader.test.ts` | `tests/static-contract.test.js` | N25 | 6 (11.5%) | 2 | 0 | 0 | 32 | independent | V |
| S547 | `src/components/line-reader.test.ts` | `tests/tool-move-contract.test.js` | N12 | 4 (19.0%) | 0 | 0 | 0 | 23 | independent | O F |
| S548 | `src/components/line-reader.test.ts` | `tests/unscheduled-break-contract.test.js` | N12 | 4 (19.0%) | 0 | 0 | 0 | 22 | independent | F O V |
| S549 | `src/content/loader.test.ts` | `bluebook-final-calibration.js` | N25 | 3 (3.5%) | 2 | 0 | 0 | 45 | independent | O |
| S550 | `src/content/loader.test.ts` | `keyboard.js` | N25 | 2 (0.5%) | 2 | 0 | 0 | 43 | independent | O |
| S551 | `src/editor/editor.test.ts` | `tests/results-download-contract.test.js` | N12 | 3 (17.6%) | 0 | 0 | 0 | 20 | independent | O A |
| S552 | `src/engine/boundaries.test.ts` | `tests/results-choice-breakdown-contract.test.js` | N12 | 4 (17.4%) | 0 | 0 | 0 | 20 | independent | O H |
| S553 | `src/engine/boundaries.test.ts` | `tests/results-domain-report-contract.test.js` | N12 | 4 (18.2%) | 0 | 0 | 0 | 24 | independent | O H |
| S554 | `src/engine/index.ts` | `tests/results-choice-breakdown-contract.test.js` | N12 | 4 (17.4%) | 0 | 0 | 0 | 20 | independent | O |
| S555 | `src/engine/index.ts` | `tests/results-domain-report-contract.test.js` | N12 | 4 (18.2%) | 0 | 0 | 0 | 26 | independent | O |
| S556 | `src/engine/session-doc.test.ts` | `app.js` | N25 | 3 (2.1%) | 2 | 0 | 0 | 40 | independent | O |
| S557 | `src/engine/session-doc.test.ts` | `sw.js` | N25 | 3 (3.7%) | 2 | 0 | 0 | 59 | independent | O |
| S558 | `src/engine/session-doc.test.ts` | `tests/content-override-contract.test.js` | N25 | 3 (5.3%) | 2 | 0 | 0 | 56 | independent | O |
| S559 | `src/engine/session-doc.test.ts` | `tests/static-contract.test.js` | N25 | 3 (5.8%) | 2 | 0 | 0 | 49 | independent | O |
| S560 | `src/gallery/gallery.css` | `bluebook-pixel-fidelity.css` | X8 | 6 (1.7%) | 0 | 4 | 12 | 0 | generic idiom | L |
| S561 | `src/gallery/gallery.css` | `styles.css` | X8 | 13 (3.7%) | 0 | 9 | 13 | 0 | generic idiom | L |
| S562 | `src/main.tsx` | `modal-enhancement.js` | X8 | 2 (10.5%) | 0 | 3 | 17 | 0 | generic idiom | A |
| S563 | `src/no-html-sinks.test.ts` | `tests/results-choice-breakdown-contract.test.js` | N12 | 4 (17.4%) | 0 | 0 | 0 | 20 | independent | O |
| S564 | `src/no-html-sinks.test.ts` | `tests/results-domain-report-contract.test.js` | N12 | 4 (18.2%) | 0 | 0 | 0 | 22 | independent | O |
| S565 | `src/render/plan.test.ts` | `bluebook-final-calibration.js` | N25 | 2 (2.3%) | 2 | 0 | 0 | 42 | independent | O |
| S566 | `src/render/plan.test.ts` | `keyboard.js` | N25 | 3 (1.1%) | 2 | 0 | 0 | 105 | independent | O |
| S567 | `src/screens/annotate/AnnotationSheet.css` | `bluebook-pixel-fidelity.css` | X8 | 3 (1.7%) | 0 | 8 | 15 | 0 | generic idiom | L |
| S568 | `src/screens/annotate/AnnotationSheet.css` | `line-reader-enhancement.css` | X8 | 2 (10.5%) | 0 | 2 | 13 | 0 | generic idiom | L |
| S569 | `src/screens/annotate/AnnotationSheet.css` | `styles.css` | X8 | 18 (9.9%) | 1 | 11 | 15 | 0 | generic idiom | L |
| S570 | `src/screens/completion/Completion.css` | `bluebook-pixel-fidelity.css` | X8 | 2 (1.5%) | 0 | 5 | 13 | 0 | generic idiom | L |
| S571 | `src/screens/completion/Completion.css` | `styles.css` | X8 | 9 (6.7%) | 0 | 7 | 15 | 0 | generic idiom | L |
| S572 | `src/screens/frame/Break.css` | `styles.css` | X8 | 3 (3.2%) | 0 | 4 | 13 | 0 | generic idiom | L |
| S573 | `src/screens/frame/DirectionsPanel.tsx` | `modal-enhancement.js` | X8 | 0 | 0 | 5 | 14 | 0 | generic idiom | A F |
| S574 | `src/screens/frame/ExamFrame.css` | `styles.css` | X8 | 5 (2.7%) | 0 | 5 | 15 | 0 | generic idiom | L |
| S575 | `src/screens/frame/Timer.css` | `bluebook-pixel-fidelity.css` | X8 | 0 | 0 | 4 | 12 | 0 | generic idiom | L |
| S576 | `src/screens/frame/Timer.css` | `styles.css` | X8 | 3 (3.2%) | 0 | 6 | 13 | 0 | generic idiom | L |
| S577 | `src/screens/home/Home.css` | `styles.css` | X8 | 5 (3.3%) | 0 | 4 | 9 | 0 | generic idiom | L |
| S578 | `src/screens/interim/Interim.css` | `bluebook-final-visual-flow.css` | X8 | 0 | 0 | 1 | 9 | 0 | generic idiom | L |
| S579 | `src/screens/interim/Interim.css` | `bluebook-pixel-fidelity.css` | X8 | 0 | 0 | 1 | 9 | 0 | generic idiom | L |
| S580 | `src/screens/interim/Interim.css` | `styles.css` | X8 | 2 (22.2%) | 0 | 2 | 13 | 0 | generic idiom | L |
| S581 | `src/screens/more/MoreTools.tsx` | `keyboard.js` | N25 | 4 (1.1%) | 2 | 1 | 9 | 28 | generic idiom | F A O |
| S582 | `src/screens/navigator/navigator.css` | `bluebook-final-visual-flow.css` | X8 | 1 (0.6%) | 0 | 4 | 12 | 0 | generic idiom | L |
| S583 | `src/screens/navigator/navigator.css` | `bluebook-pixel-fidelity.css` | X8 | 2 (1.1%) | 0 | 5 | 12 | 0 | generic idiom | L |
| S584 | `src/screens/navigator/navigator.css` | `styles.css` | X8 | 13 (7.3%) | 0 | 9 | 17 | 0 | generic idiom | L |
| S585 | `src/screens/question/QuestionPane.css` | `styles.css` | X8 | 8 (3.8%) | 0 | 4 | 13 | 0 | generic idiom | L |
| S586 | `src/screens/question/model.test.ts` | `tests/results-download-contract.test.js` | N12 | 3 (17.6%) | 0 | 0 | 0 | 28 | independent | O V |
| S587 | `src/screens/results/Results.css` | `bluebook-final-visual-flow.css` | X8 | 1 (0.5%) | 0 | 4 | 11 | 0 | generic idiom | L |
| S588 | `src/screens/results/Results.css` | `bluebook-pixel-fidelity.css` | X8 | 5 (0.8%) | 0 | 5 | 12 | 0 | generic idiom | L |
| S589 | `src/screens/results/Results.css` | `styles.css` | X8 | 31 (5.0%) | 0 | 14 | 13 | 0 | generic idiom | L |
| S590 | `src/screens/setup/Setup.css` | `styles.css` | X8 | 11 (6.0%) | 0 | 7 | 13 | 0 | generic idiom | L |
| S591 | `src/screens/window/ReadOnlyNotice.css` | `bluebook-pixel-fidelity.css` | X8 | 2 (5.3%) | 0 | 4 | 9 | 0 | generic idiom | L |
| S592 | `src/screens/window/ReadOnlyNotice.css` | `styles.css` | X8 | 2 (5.3%) | 0 | 3 | 11 | 0 | generic idiom | L |
| S593 | `src/screens/workspace/workspace.css` | `bluebook-pixel-fidelity.css` | X8 | 3 (2.5%) | 0 | 5 | 25 | 0 | generic idiom | L |
| S594 | `src/screens/workspace/workspace.css` | `styles.css` | X8 | 3 (2.5%) | 0 | 5 | 15 | 0 | generic idiom | L |
| S595 | `src/shell/annotate.test.ts` | `code-input-enhancement.js` | X8 | 2 (2.3%) | 0 | 4 | 20 | 0 | generic idiom | F A |
| S596 | `src/shell/annotate.test.ts` | `tests/browser-smoke.html` | X8 | 1 (0.5%) | 0 | 4 | 16 | 0 | generic idiom | A F |
| S597 | `src/shell/keymap.test.ts` | `app.js` | N25 | 5 (0.8%) | 2 | 0 | 0 | 38 | independent | O |
| S598 | `src/shell/keymap.test.ts` | `sw.js` | N25 | 3 (3.7%) | 2 | 0 | 0 | 38 | independent | O |
| S599 | `src/shell/keymap.test.ts` | `tests/content-override-contract.test.js` | N25 | 2 (3.5%) | 2 | 0 | 0 | 38 | independent | O |
| S600 | `src/shell/keymap.test.ts` | `tests/results-choice-breakdown-contract.test.js` | N12 | 4 (17.4%) | 0 | 0 | 0 | 20 | independent | O V |
| S601 | `src/shell/keymap.test.ts` | `tests/results-domain-report-contract.test.js` | N12 | 4 (18.2%) | 0 | 0 | 0 | 26 | independent | O V |
| S602 | `src/shell/keymap.test.ts` | `tests/static-contract.test.js` | N25 | 4 (7.7%) | 2 | 0 | 0 | 38 | independent | O |
| S603 | `src/shell/keys.test.ts` | `bluebook-final-calibration.js` | N25 | 3 (3.5%) | 3 | 0 | 0 | 43 | independent | O |
| S604 | `src/shell/keys.test.ts` | `keyboard.js` | N25 | 3 (0.8%) | 2 | 0 | 0 | 42 | independent | O |
| S605 | `src/shell/keys.ts` | `tests/results-choice-breakdown-contract.test.js` | N12 | 4 (17.4%) | 0 | 0 | 0 | 22 | independent | O |
| S606 | `src/shell/keys.ts` | `tests/results-domain-report-contract.test.js` | N12 | 4 (18.2%) | 0 | 0 | 0 | 20 | independent | O |
| S607 | `src/shell/session.ts` | `keyboard.js` | N25 | 5 (1.4%) | 2 | 0 | 0 | 26 | independent | O |
| S608 | `src/shell/workspace.test.ts` | `tests/browser-smoke.html` | X8 | 4 (2.1%) | 0 | 4 | 11 | 0 | generic idiom | F A |
| S609 | `src/storage/files.test.ts` | `bluebook-final-calibration.js` | N25 | 4 (4.7%) | 3 | 0 | 0 | 42 | independent | O |
| S610 | `src/storage/files.test.ts` | `keyboard.js` | N25 | 5 (1.4%) | 2 | 0 | 0 | 54 | independent | O |
| S611 | `src/styles/tokens.test.ts` | `bluebook-final-calibration.js` | N25 | 3 (3.5%) | 2 | 0 | 0 | 43 | independent | O |
| S612 | `src/styles/tokens.test.ts` | `keyboard.js` | N25 | 3 (1.1%) | 2 | 0 | 0 | 110 | independent | O |
| S613 | `src/styles/tokens.ts` | `data/rw2-easy.js` | N12 | 3 (23.1%) | 0 | 0 | 0 | 23 | independent | O |
| S614 | `src/text/symbols.ts` | `app.js` | N25 | 7 (6.0%) | 3 | 0 | 0 | 40 | independent | O |
| S615 | `src/text/symbols.ts` | `bluebook-final-calibration.js` | N25 | 3 (3.5%) | 3 | 0 | 0 | 42 | independent | O |
| S616 | `src/text/symbols.ts` | `keyboard.js` | N25 | 2 (1.7%) | 2 | 0 | 0 | 109 | independent | O |
| S617 | `src/text/symbols.ts` | `sw.js` | N25 | 3 (3.7%) | 3 | 0 | 0 | 52 | independent | O |
| S618 | `src/text/symbols.ts` | `tests/content-override-contract.test.js` | N25 | 2 (3.5%) | 3 | 0 | 0 | 49 | independent | O |
| S619 | `src/text/symbols.ts` | `tests/static-contract.test.js` | N25 | 3 (5.8%) | 3 | 0 | 0 | 41 | independent | O |

#### SAT-test-simulator (140 pairs: 76 generic idiom, 64 independent)

| # | Our file | Reference file | Triggered by | N12 shared (containment) | N25 shared | X8 shared | Longest exact run (tokens) | Longest normalised run (tokens) | Verdict | Reasons |
|---:|---|---|---|---:|---:|---:|---:|---:|---|---|
| S620 | `desktop-smoke/checks.mjs` | `src/constants.ts` | N12 | 3 (16.7%) | 0 | 0 | 0 | 17 | independent | O |
| S621 | `desktop-smoke/checks.test.mjs` | `src/constants.ts` | N12 | 6 (33.3%) | 0 | 0 | 0 | 21 | independent | O |
| S622 | `desktop-smoke/cli.test.mjs` | `src/App.tsx` | N25 | 7 (5.1%) | 2 | 0 | 0 | 38 | independent | I |
| S623 | `desktop-smoke/driver.mjs` | `src/App.tsx` | N25 | 6 (2.3%) | 2 | 0 | 0 | 33 | independent | I |
| S624 | `desktop-smoke/fake-app.mjs` | `src/constants.ts` | N12 | 6 (33.3%) | 0 | 0 | 0 | 21 | independent | O |
| S625 | `desktop-smoke/harness.mjs` | `src/App.tsx` | N25 | 19 (2.9%) | 3 | 0 | 8 | 33 | generic idiom | I O F |
| S626 | `desktop-smoke/probes.mjs` | `src/App.tsx` | N25 | 12 (1.4%) | 2 | 0 | 8 | 32 | generic idiom | O F A |
| S627 | `desktop-smoke/smoke.mjs` | `src/App.tsx` | N25 | 12 (3.8%) | 3 | 0 | 10 | 31 | generic idiom | I A |
| S628 | `desktop-smoke/smoke.mjs` | `src/components/QuestionSplitLayout.tsx` | N25 | 3 (1.7%) | 2 | 0 | 0 | 34 | independent | I |
| S629 | `desktop-smoke/support.test.mjs` | `src/App.tsx` | N25 | 15 (1.7%) | 5 | 0 | 0 | 42 | independent | I |
| S630 | `desktop-smoke/support.test.mjs` | `src/components/QuestionSplitLayout.tsx` | N25 | 3 (1.7%) | 2 | 0 | 0 | 31 | independent | I |
| S631 | `desktop-smoke/support.test.mjs` | `src/constants.ts` | N12 | 6 (33.3%) | 0 | 0 | 0 | 25 | independent | O |
| S632 | `e2e/blocks.spec.ts` | `src/App.tsx` | N25 | 18 (1.4%) | 3 | 0 | 0 | 39 | independent | I O |
| S633 | `e2e/completion.spec.ts` | `src/App.tsx` | N25 | 15 (1.8%) | 3 | 0 | 0 | 43 | independent | I |
| S634 | `e2e/flow-coverage.spec.ts` | `src/App.tsx` | N25 | 6 (0.8%) | 3 | 0 | 10 | 36 | generic idiom | I O |
| S635 | `e2e/flow-coverage.spec.ts` | `src/components/ThemeEditorPage.tsx` | N25 | 4 (0.8%) | 2 | 0 | 0 | 31 | independent | I |
| S636 | `e2e/frame.spec.ts` | `src/App.tsx` | N25 | 21 (2.0%) | 2 | 0 | 0 | 32 | independent | I |
| S637 | `e2e/history.spec.ts` | `src/components/ThemeEditorPage.tsx` | N25 | 5 (0.9%) | 2 | 0 | 0 | 29 | independent | I |
| S638 | `e2e/keys.spec.ts` | `src/constants.ts` | N12 | 5 (27.8%) | 1 | 0 | 0 | 27 | independent | O |
| S639 | `e2e/reader-more.spec.ts` | `src/App.tsx` | N25 | 20 (2.6%) | 2 | 0 | 0 | 32 | independent | I O |
| S640 | `e2e/robustness.spec.ts` | `src/App.tsx` | N25 | 7 (1.7%) | 3 | 0 | 0 | 36 | independent | I |
| S641 | `e2e/robustness.spec.ts` | `src/components/ThemeEditorPage.tsx` | N25 | 8 (1.9%) | 3 | 0 | 0 | 37 | independent | I |
| S642 | `e2e/sittings.spec.ts` | `src/App.tsx` | N25 | 13 (1.0%) | 3 | 0 | 0 | 36 | independent | I O |
| S643 | `e2e/sittings.spec.ts` | `src/components/ThemeEditorPage.tsx` | N25 | 6 (1.1%) | 2 | 0 | 0 | 31 | independent | I |
| S644 | `e2e/support/coverage.ts` | `src/App.tsx` | N12 | 4 (16.0%) | 0 | 0 | 0 | 19 | independent | I O |
| S645 | `e2e/support/storage.ts` | `src/App.tsx` | N25 | 6 (1.9%) | 2 | 0 | 0 | 36 | independent | I |
| S646 | `e2e/sweep/sweep.pw.ts` | `src/components/ThemeEditorPage.tsx` | N25 | 3 (0.7%) | 2 | 0 | 0 | 31 | independent | I |
| S647 | `e2e/timer.spec.ts` | `src/App.tsx` | N25 | 20 (1.9%) | 4 | 0 | 0 | 48 | independent | I O |
| S648 | `e2e/visual-coverage.spec.ts` | `src/App.tsx` | N25 | 10 (1.2%) | 2 | 1 | 10 | 31 | generic idiom | O A I |
| S649 | `e2e/visual-coverage.spec.ts` | `src/components/ThemeEditorPage.tsx` | N25 | 8 (1.5%) | 3 | 0 | 0 | 43 | independent | O I |
| S650 | `e2e/visual-coverage.spec.ts` | `src/constants.ts` | N12 | 5 (27.8%) | 1 | 0 | 0 | 43 | independent | O |
| S651 | `eslint.config.js` | `src/components/ThemeEditor.tsx` | N25 | 5 (11.4%) | 2 | 0 | 0 | 55 | independent | A O |
| S652 | `eslint.config.js` | `src/constants.ts` | N12 | 3 (16.7%) | 0 | 0 | 0 | 17 | independent | O |
| S653 | `scripts/check-desktop-config.test.mjs` | `src/App.tsx` | N25 | 6 (1.9%) | 3 | 0 | 0 | 38 | independent | I |
| S654 | `scripts/check-desktop-locks.mjs` | `src/App.tsx` | N25 | 7 (8.3%) | 2 | 0 | 0 | 39 | independent | I |
| S655 | `scripts/check-no-python-native.test.mjs` | `src/App.tsx` | N25 | 8 (2.5%) | 2 | 0 | 0 | 29 | independent | I |
| S656 | `scripts/desktop-alpine/matrix/fixture-cards.test.mjs` | `src/constants.ts` | N12 | 3 (16.7%) | 0 | 0 | 0 | 17 | independent | O |
| S657 | `scripts/desktop-alpine/matrix/probe.mjs` | `src/App.tsx` | N25 | 21 (1.5%) | 2 | 0 | 0 | 36 | independent | I |
| S658 | `scripts/desktop-alpine/matrix/probe.mjs` | `src/components/ThemeEditorPage.tsx` | N25 | 7 (1.3%) | 2 | 0 | 0 | 31 | independent | I |
| S659 | `scripts/desktop-ci/release.mjs` | `src/App.tsx` | N25 | 8 (2.6%) | 2 | 0 | 0 | 38 | independent | I |
| S660 | `scripts/desktop-ci/release.test.mjs` | `src/App.tsx` | N25 | 11 (2.5%) | 2 | 0 | 0 | 43 | independent | I |
| S661 | `scripts/keymap.mjs` | `src/constants.ts` | N12 | 7 (38.9%) | 0 | 0 | 0 | 25 | independent | O |
| S662 | `scripts/native-inventory-bundle.mjs` | `src/App.tsx` | N25 | 15 (3.3%) | 2 | 1 | 10 | 43 | generic idiom | I F A |
| S663 | `scripts/native-inventory-rust-notices.mjs` | `src/App.tsx` | N25 | 11 (6.1%) | 2 | 0 | 0 | 30 | independent | I |
| S664 | `scripts/native-inventory.mjs` | `src/App.tsx` | N25 | 14 (2.6%) | 2 | 0 | 9 | 29 | generic idiom | A I |
| S665 | `scripts/native-inventory.test.mjs` | `src/constants.ts` | N12 | 5 (27.8%) | 0 | 0 | 0 | 20 | independent | O |
| S666 | `scripts/parity.test.ts` | `src/App.tsx` | N25 | 14 (3.8%) | 2 | 0 | 0 | 36 | independent | I |
| S667 | `scripts/release.test.ts` | `src/App.tsx` | N25 | 12 (2.0%) | 3 | 0 | 0 | 35 | independent | I |
| S668 | `scripts/shell.test.ts` | `src/App.tsx` | N25 | 5 (5.7%) | 2 | 0 | 0 | 50 | independent | I |
| S669 | `scripts/sweep.test.ts` | `src/App.tsx` | N25 | 13 (2.0%) | 3 | 0 | 0 | 39 | independent | I P |
| S670 | `scripts/vendor-fonts.mjs` | `src/App.tsx` | N25 | 10 (4.8%) | 2 | 2 | 13 | 37 | generic idiom | A I O |
| S671 | `src/assets/own/artwork/completion-illustration.svg` | `public/themes/christmas/settings_icon_christmas.svg` | N12 | 3 (25.0%) | 0 | 0 | 0 | 24 | independent | M |
| S672 | `src/assets/own/artwork/completion-illustration.svg` | `public/themes/tet/settings_icon_tet.svg` | N12 | 4 (28.6%) | 1 | 0 | 0 | 48 | independent | M |
| S673 | `src/assets/own/artwork/completion-illustration.svg` | `public/themes/tet/test_button_backdrop_tet.svg` | N25 | 4 (12.1%) | 2 | 0 | 0 | 48 | independent | M |
| S674 | `src/assets/own/artwork/completion-motif.svg` | `public/themes/tet/settings_icon_tet.svg` | N12 | 3 (21.4%) | 1 | 0 | 0 | 56 | independent | M |
| S675 | `src/assets/own/artwork/completion-motif.svg` | `public/themes/tet/test_button_backdrop_tet.svg` | N12+N25 | 5 (15.2%) | 2 | 0 | 0 | 56 | independent | M |
| S676 | `src/components/LineReader.tsx` | `src/components/MusicPlayer.tsx` | N25 | 14 (4.8%) | 3 | 0 | 8 | 36 | generic idiom | H A |
| S677 | `src/components/ResponseEditor.tsx` | `src/App.tsx` | N25+X8 | 26 (5.3%) | 5 | 9 | 16 | 34 | generic idiom | H O J F I |
| S678 | `src/components/ResponseEditor.tsx` | `src/components/MusicPlayer.tsx` | X8 | 12 (2.4%) | 0 | 5 | 12 | 0 | generic idiom | H F J |
| S679 | `src/components/ResponseEditor.tsx` | `src/components/RichTextEditor.tsx` | X8 | 9 (3.7%) | 0 | 4 | 13 | 0 | generic idiom | H A |
| S680 | `src/components/SplitPanes.tsx` | `src/App.tsx` | X8 | 16 (5.3%) | 1 | 4 | 13 | 0 | generic idiom | J H F |
| S681 | `src/components/SymbolPicker.tsx` | `src/App.tsx` | N25+X8 | 28 (10.3%) | 3 | 5 | 11 | 35 | generic idiom | H J I F A |
| S682 | `src/components/SymbolPicker.tsx` | `src/components/MusicPlayer.tsx` | X8 | 11 (4.0%) | 0 | 5 | 11 | 0 | generic idiom | H J A |
| S683 | `src/components/SymbolPicker.tsx` | `src/components/QuestionSplitLayout.tsx` | N25 | 9 (5.1%) | 2 | 1 | 10 | 41 | generic idiom | H I J |
| S684 | `src/engine/index.ts` | `src/App.tsx` | N25 | 8 (1.8%) | 4 | 0 | 0 | 42 | independent | I |
| S685 | `src/engine/index.ts` | `src/components/QuestionSplitLayout.tsx` | N25 | 2 (1.1%) | 2 | 0 | 0 | 33 | independent | I |
| S686 | `src/gallery/BlockGallery.tsx` | `src/App.tsx` | N25 | 33 (7.7%) | 2 | 3 | 10 | 34 | generic idiom | H J I T A |
| S687 | `src/gallery/BlockGallery.tsx` | `src/components/RichTextEditor.tsx` | X8 | 15 (6.1%) | 0 | 4 | 15 | 0 | generic idiom | A |
| S688 | `src/gallery/BlockGallery.tsx` | `src/components/ThemeEditorPage.tsx` | X8 | 13 (3.1%) | 0 | 4 | 10 | 0 | generic idiom | J |
| S689 | `src/gallery/Gallery.tsx` | `src/App.tsx` | N25+X8 | 44 (7.0%) | 5 | 13 | 14 | 56 | generic idiom | J H I |
| S690 | `src/gallery/Gallery.tsx` | `src/components/EffectPicker.tsx` | X8 | 8 (3.0%) | 0 | 4 | 11 | 0 | generic idiom | J |
| S691 | `src/gallery/Gallery.tsx` | `src/components/Header.tsx` | N25+X8 | 18 (9.0%) | 3 | 6 | 10 | 47 | generic idiom | J H |
| S692 | `src/gallery/Gallery.tsx` | `src/components/MusicPlayer.tsx` | X8 | 16 (2.8%) | 1 | 9 | 12 | 0 | generic idiom | J H |
| S693 | `src/gallery/Gallery.tsx` | `src/components/SaveTestModal.tsx` | X8 | 10 (5.6%) | 0 | 4 | 11 | 0 | generic idiom | J |
| S694 | `src/gallery/Gallery.tsx` | `src/components/ThemeEditor.tsx` | X8 | 17 (5.2%) | 1 | 5 | 13 | 0 | generic idiom | J |
| S695 | `src/gallery/Gallery.tsx` | `src/components/ThemeEditorPage.tsx` | X8 | 26 (4.9%) | 0 | 7 | 12 | 0 | generic idiom | J H |
| S696 | `src/gallery/Gallery.tsx` | `src/components/VocabTooltip.tsx` | X8 | 13 (4.0%) | 1 | 6 | 11 | 0 | generic idiom | J H |
| S697 | `src/gallery/Gallery.tsx` | `src/constants.ts` | N12 | 3 (16.7%) | 0 | 0 | 0 | 15 | independent | O |
| S698 | `src/gallery/block-scopes.ts` | `src/types.ts` | N25 | 2 (3.2%) | 2 | 0 | 0 | 26 | independent | T |
| S699 | `src/gallery/editor-lab.tsx` | `src/App.tsx` | N25 | 21 (7.4%) | 3 | 2 | 12 | 42 | generic idiom | J I H |
| S700 | `src/gallery/editor-lab.tsx` | `src/components/QuestionSplitLayout.tsx` | N25 | 8 (4.5%) | 2 | 1 | 9 | 35 | generic idiom | J I |
| S701 | `src/gallery/editor-lab.tsx` | `src/components/ThemeSettings.tsx` | N25 | 13 (5.9%) | 2 | 0 | 8 | 31 | generic idiom | J I |
| S702 | `src/render/Blocks.tsx` | `src/App.tsx` | X8 | 13 (4.1%) | 0 | 4 | 12 | 0 | generic idiom | J |
| S703 | `src/screens/annotate/AnnotateTool.tsx` | `src/App.tsx` | X8 | 19 (4.8%) | 0 | 5 | 11 | 0 | generic idiom | H A F |
| S704 | `src/screens/annotate/AnnotateTool.tsx` | `src/ThemeContext.tsx` | X8 | 8 (2.6%) | 0 | 5 | 10 | 0 | generic idiom | H F |
| S705 | `src/screens/annotate/AnnotateTool.tsx` | `src/components/MusicPlayer.tsx` | X8 | 23 (5.8%) | 1 | 4 | 12 | 0 | generic idiom | H A F |
| S706 | `src/screens/annotate/AnnotationSheet.tsx` | `src/App.tsx` | X8 | 22 (7.3%) | 0 | 6 | 11 | 0 | generic idiom | J H F |
| S707 | `src/screens/annotate/AnnotationSheet.tsx` | `src/components/DesmosCalculator.tsx` | X8 | 5 (3.0%) | 0 | 4 | 12 | 0 | generic idiom | H J F |
| S708 | `src/screens/annotate/AnnotationSheet.tsx` | `src/components/Header.tsx` | X8 | 10 (5.0%) | 0 | 7 | 11 | 0 | generic idiom | H J A |
| S709 | `src/screens/annotate/AnnotationSheet.tsx` | `src/components/MusicPlayer.tsx` | X8 | 8 (2.7%) | 0 | 6 | 12 | 0 | generic idiom | J H F |
| S710 | `src/screens/completion/Completion.tsx` | `src/App.tsx` | X8 | 14 (9.5%) | 0 | 6 | 13 | 0 | generic idiom | J H |
| S711 | `src/screens/completion/Completion.tsx` | `src/components/SaveTestModal.tsx` | X8 | 4 (2.7%) | 0 | 4 | 12 | 0 | generic idiom | J |
| S712 | `src/screens/frame/DirectionsPanel.tsx` | `src/components/DesmosCalculator.tsx` | X8 | 10 (6.0%) | 0 | 6 | 11 | 0 | generic idiom | H F J A |
| S713 | `src/screens/frame/DirectionsPanel.tsx` | `src/components/Header.tsx` | X8 | 7 (4.0%) | 0 | 5 | 10 | 0 | generic idiom | H J A |
| S714 | `src/screens/frame/DirectionsPanel.tsx` | `src/components/MusicPlayer.tsx` | X8 | 13 (7.4%) | 1 | 5 | 13 | 0 | generic idiom | H F J |
| S715 | `src/screens/frame/DirectionsPanel.tsx` | `src/components/QuestionSplitLayout.tsx` | X8 | 12 (6.8%) | 0 | 4 | 13 | 0 | generic idiom | H J A F |
| S716 | `src/screens/frame/TimeUp.tsx` | `src/App.tsx` | X8 | 1 (2.5%) | 0 | 4 | 12 | 0 | generic idiom | J |
| S717 | `src/screens/frame/TimeUp.tsx` | `src/components/MusicPlayer.tsx` | X8 | 1 (2.5%) | 0 | 3 | 9 | 0 | generic idiom | J |
| S718 | `src/screens/frame/TimeUp.tsx` | `src/components/ThemeEditor.tsx` | X8 | 0 | 0 | 3 | 12 | 0 | generic idiom | J |
| S719 | `src/screens/frame/TimeUp.tsx` | `src/components/ThemeEditorPage.tsx` | X8 | 0 | 0 | 3 | 9 | 0 | generic idiom | J |
| S720 | `src/screens/home/HomeScreen.tsx` | `src/App.tsx` | X8 | 36 (6.4%) | 0 | 6 | 11 | 0 | generic idiom | J H |
| S721 | `src/screens/home/model.test.ts` | `src/components/ThemeSettings.tsx` | N25 | 10 (4.5%) | 4 | 0 | 0 | 44 | independent | O I |
| S722 | `src/screens/home/model.test.ts` | `src/constants.ts` | N12 | 5 (27.8%) | 1 | 0 | 0 | 35 | independent | O |
| S723 | `src/screens/home/model.ts` | `src/customThemeTypes.ts` | N25 | 5 (7.1%) | 3 | 0 | 0 | 48 | independent | T |
| S724 | `src/screens/home/model.ts` | `src/types.ts` | N25 | 6 (9.7%) | 3 | 0 | 0 | 37 | independent | T |
| S725 | `src/screens/more/MoreTools.tsx` | `src/App.tsx` | X8 | 28 (6.1%) | 0 | 5 | 11 | 0 | generic idiom | H F J |
| S726 | `src/screens/more/MoreTools.tsx` | `src/ThemeContext.tsx` | X8 | 10 (3.2%) | 0 | 5 | 14 | 0 | generic idiom | H F |
| S727 | `src/screens/more/MoreTools.tsx` | `src/components/DesmosCalculator.tsx` | X8 | 9 (5.4%) | 0 | 4 | 12 | 0 | generic idiom | H A F |
| S728 | `src/screens/more/MoreTools.tsx` | `src/components/Header.tsx` | X8 | 12 (6.0%) | 0 | 5 | 11 | 0 | generic idiom | H A |
| S729 | `src/screens/more/MoreTools.tsx` | `src/components/MusicPlayer.tsx` | X8 | 20 (4.4%) | 1 | 5 | 12 | 0 | generic idiom | H F |
| S730 | `src/screens/more/MoreTools.tsx` | `src/constants.ts` | N12 | 3 (16.7%) | 0 | 0 | 0 | 19 | independent | O |
| S731 | `src/screens/navigator/Navigator.tsx` | `src/components/Header.tsx` | X8 | 8 (4.0%) | 0 | 6 | 10 | 0 | generic idiom | H J F A |
| S732 | `src/screens/navigator/Navigator.tsx` | `src/components/MusicPlayer.tsx` | X8 | 13 (6.4%) | 0 | 4 | 11 | 0 | generic idiom | J H |
| S733 | `src/screens/navigator/Navigator.tsx` | `src/components/VocabTooltip.tsx` | X8 | 12 (5.9%) | 0 | 4 | 11 | 0 | generic idiom | H A J |
| S734 | `src/screens/navigator/QuestionGrid.tsx` | `src/App.tsx` | N25 | 3 (1.8%) | 2 | 3 | 12 | 29 | generic idiom | J I |
| S735 | `src/screens/results/ResultsScreen.tsx` | `src/App.tsx` | X8 | 17 (7.5%) | 0 | 8 | 14 | 0 | generic idiom | J H |
| S736 | `src/screens/results/ResultsScreen.tsx` | `src/components/MusicPlayer.tsx` | X8 | 7 (3.1%) | 0 | 4 | 10 | 0 | generic idiom | H J |
| S737 | `src/screens/results/ResultsScreen.tsx` | `src/components/ThemeEditor.tsx` | X8 | 7 (3.1%) | 0 | 4 | 11 | 0 | generic idiom | J |
| S738 | `src/screens/results/ResultsScreen.tsx` | `src/components/ThemeEditorPage.tsx` | X8 | 11 (4.9%) | 0 | 4 | 11 | 0 | generic idiom | J H |
| S739 | `src/screens/results/Review.tsx` | `src/App.tsx` | X8 | 35 (5.8%) | 0 | 7 | 13 | 0 | generic idiom | J H |
| S740 | `src/screens/results/Review.tsx` | `src/components/ThemeEditorPage.tsx` | N25 | 24 (4.5%) | 2 | 2 | 10 | 31 | generic idiom | J H I |
| S741 | `src/screens/results/Scoring.tsx` | `src/App.tsx` | N25+X8 | 23 (5.3%) | 2 | 6 | 11 | 40 | generic idiom | J I H |
| S742 | `src/screens/results/Scoring.tsx` | `src/components/ThemeSettings.tsx` | N25 | 14 (6.3%) | 2 | 1 | 8 | 46 | generic idiom | J H I |
| S743 | `src/screens/results/model.test.ts` | `src/constants.ts` | N12 | 3 (16.7%) | 0 | 0 | 0 | 15 | independent | O |
| S744 | `src/screens/setup/Setup.css` | `src/components/shaders.css` | N25 | 5 (2.7%) | 2 | 0 | 8 | 31 | generic idiom | L |
| S745 | `src/screens/setup/SetupScreen.tsx` | `src/App.tsx` | X8 | 19 (7.3%) | 0 | 6 | 10 | 0 | generic idiom | J H A |
| S746 | `src/screens/workspace/Workspace.tsx` | `src/components/IntroVideo.tsx` | N25 | 5 (3.8%) | 2 | 0 | 0 | 32 | independent | A |
| S747 | `src/screens/workspace/Workspace.tsx` | `src/components/MusicPlayer.tsx` | N25 | 11 (2.0%) | 2 | 2 | 10 | 38 | generic idiom | H J A |
| S748 | `src/shell/annotate.test.ts` | `src/App.tsx` | N25 | 9 (2.5%) | 2 | 0 | 0 | 49 | independent | I |
| S749 | `src/shell/keymap.test.ts` | `src/App.tsx` | N25 | 14 (2.1%) | 2 | 0 | 0 | 38 | independent | I O |
| S750 | `src/shell/root.tsx` | `src/App.tsx` | N25+X8 | 36 (4.0%) | 10 | 5 | 14 | 45 | generic idiom | H I O J A |
| S751 | `src/shell/root.tsx` | `src/ThemeContext.tsx` | X8 | 12 (3.9%) | 0 | 5 | 12 | 0 | generic idiom | H F |
| S752 | `src/shell/root.tsx` | `src/components/Header.tsx` | X8 | 17 (8.5%) | 1 | 4 | 11 | 0 | generic idiom | H F A |
| S753 | `src/shell/root.tsx` | `src/components/MusicPlayer.tsx` | X8 | 18 (3.1%) | 0 | 4 | 13 | 0 | generic idiom | H |
| S754 | `src/shell/root.tsx` | `src/components/QuestionSplitLayout.tsx` | N25 | 8 (4.5%) | 2 | 0 | 8 | 42 | generic idiom | I H F |
| S755 | `src/shell/root.tsx` | `src/components/ThemeSettings.tsx` | N25 | 15 (6.8%) | 2 | 3 | 9 | 39 | generic idiom | H I |
| S756 | `src/styles/tokens.ts` | `src/constants.ts` | N12 | 5 (27.8%) | 0 | 0 | 0 | 22 | independent | O |
| S757 | `src/text/catalogue.ts` | `src/main.tsx` | N25 | 2 (8.7%) | 2 | 0 | 0 | 48 | independent | O |
| S758 | `src/text/editor-lab.ts` | `src/main.tsx` | N25 | 2 (66.7%) | 2 | 0 | 0 | 48 | independent | O |
| S759 | `tsconfig.json` | `tsconfig.json` | X8 | 0 | 0 | 2 | 11 | 0 | generic idiom | K |

#### openboard (91 pairs: 55 generic idiom, 36 independent)

| # | Our file | Reference file | Triggered by | N12 shared (containment) | N25 shared | X8 shared | Longest exact run (tokens) | Longest normalised run (tokens) | Verdict | Reasons |
|---:|---|---|---|---:|---:|---:|---:|---:|---|---|
| S760 | `desktop-smoke/probes.mjs` | `public/app.js` | N25 | 49 (5.9%) | 5 | 1 | 8 | 46 | generic idiom | A O F |
| S761 | `desktop-smoke/probes.mjs` | `server.js` | N25 | 13 (1.6%) | 2 | 0 | 0 | 38 | independent | O |
| S762 | `e2e/annotate.spec.ts` | `package.json` | N12 | 4 (23.5%) | 1 | 0 | 0 | 29 | independent | O |
| S763 | `e2e/blocks.spec.ts` | `package.json` | N12 | 3 (17.6%) | 0 | 0 | 0 | 23 | independent | O |
| S764 | `e2e/blocks.spec.ts` | `public/app.js` | N25 | 21 (1.6%) | 2 | 0 | 11 | 30 | generic idiom | A F O |
| S765 | `e2e/blocks.spec.ts` | `server.js` | N25 | 10 (0.9%) | 2 | 0 | 8 | 30 | generic idiom | F O |
| S766 | `e2e/break.spec.ts` | `package.json` | N12 | 4 (23.5%) | 1 | 0 | 0 | 29 | independent | O |
| S767 | `e2e/directions.spec.ts` | `package.json` | N12 | 4 (23.5%) | 0 | 0 | 0 | 27 | independent | O |
| S768 | `e2e/editor.spec.ts` | `package.json` | N12 | 3 (17.6%) | 0 | 0 | 0 | 24 | independent | O |
| S769 | `e2e/eliminator.spec.ts` | `package.json` | N12 | 4 (23.5%) | 0 | 0 | 0 | 21 | independent | O |
| S770 | `e2e/frame.spec.ts` | `package.json` | N12 | 4 (23.5%) | 1 | 0 | 0 | 29 | independent | O |
| S771 | `e2e/frame.spec.ts` | `public/app.js` | X8 | 21 (2.0%) | 1 | 4 | 9 | 0 | generic idiom | F A |
| S772 | `e2e/gallery.spec.ts` | `package.json` | N12 | 3 (17.6%) | 0 | 0 | 0 | 25 | independent | O |
| S773 | `e2e/more.spec.ts` | `package.json` | N12 | 4 (23.5%) | 1 | 0 | 0 | 29 | independent | O |
| S774 | `e2e/navigator.spec.ts` | `package.json` | N12 | 4 (23.5%) | 0 | 0 | 0 | 25 | independent | O |
| S775 | `e2e/question.spec.ts` | `package.json` | N12 | 4 (23.5%) | 0 | 0 | 0 | 29 | independent | O |
| S776 | `e2e/sittings.spec.ts` | `public/app.js` | N25 | 9 (0.7%) | 2 | 2 | 9 | 46 | generic idiom | F V O |
| S777 | `e2e/sittings.spec.ts` | `server.js` | N25 | 6 (0.5%) | 2 | 0 | 8 | 35 | generic idiom | F O |
| S778 | `e2e/timer.spec.ts` | `package.json` | N12 | 4 (23.5%) | 0 | 0 | 0 | 29 | independent | O |
| S779 | `e2e/timer.spec.ts` | `public/app.js` | N25 | 17 (1.6%) | 2 | 2 | 11 | 37 | generic idiom | F A |
| S780 | `e2e/tools-coverage.spec.ts` | `package.json` | N12 | 3 (17.6%) | 0 | 0 | 0 | 24 | independent | O |
| S781 | `e2e/visual-coverage.spec.ts` | `public/app.js` | N25 | 11 (1.3%) | 4 | 1 | 10 | 38 | generic idiom | F V O |
| S782 | `e2e/visual-coverage.spec.ts` | `server.js` | N25 | 10 (1.2%) | 2 | 0 | 9 | 30 | generic idiom | F O |
| S783 | `e2e/workspace.spec.ts` | `package.json` | N12 | 4 (23.5%) | 0 | 0 | 0 | 29 | independent | O |
| S784 | `eslint-rules/module-boundaries.js` | `package.json` | N12 | 4 (23.5%) | 0 | 0 | 0 | 23 | independent | O |
| S785 | `eslint-rules/no-literal-jsx-text.js` | `package.json` | N12 | 3 (17.6%) | 1 | 0 | 0 | 28 | independent | O |
| S786 | `eslint.config.js` | `package.json` | N12 | 3 (17.6%) | 1 | 0 | 0 | 28 | independent | O |
| S787 | `scripts/check-no-python-native.test.mjs` | `server.js` | N25 | 3 (0.9%) | 2 | 0 | 8 | 39 | generic idiom | F |
| S788 | `scripts/desktop-alpine/licence-policy.json` | `package.json` | N12 | 4 (23.5%) | 1 | 0 | 0 | 29 | independent | K |
| S789 | `scripts/desktop-ci/workflow.test.mjs` | `server.js` | N25 | 4 (5.1%) | 2 | 0 | 0 | 40 | independent | F |
| S790 | `scripts/fonts.mjs` | `package.json` | N12 | 3 (17.6%) | 1 | 0 | 0 | 28 | independent | O |
| S791 | `scripts/fonts.test.ts` | `server.js` | N25 | 9 (2.1%) | 2 | 1 | 10 | 34 | generic idiom | F A |
| S792 | `scripts/icons.mjs` | `package.json` | N12 | 3 (17.6%) | 1 | 0 | 0 | 28 | independent | O |
| S793 | `scripts/native-inventory-policy.mjs` | `package.json` | N12 | 3 (17.6%) | 0 | 0 | 0 | 22 | independent | O |
| S794 | `scripts/release.test.ts` | `package.json` | N12 | 3 (17.6%) | 0 | 0 | 0 | 22 | independent | O |
| S795 | `src/components/Checkbox.css` | `public/style.css` | N12 | 14 (19.2%) | 0 | 1 | 11 | 28 | generic idiom | L |
| S796 | `src/components/Disclosure.css` | `public/style.css` | N12 | 5 (16.1%) | 0 | 1 | 13 | 20 | generic idiom | L |
| S797 | `src/components/EditorToolbar.tsx` | `package.json` | N12 | 3 (17.6%) | 0 | 0 | 0 | 24 | independent | O |
| S798 | `src/components/IconButton.css` | `public/style.css` | N12 | 11 (19.3%) | 0 | 3 | 13 | 25 | generic idiom | L |
| S799 | `src/components/Menu.css` | `public/style.css` | X8 | 4 (6.5%) | 0 | 4 | 11 | 0 | generic idiom | L |
| S800 | `src/components/Pill.css` | `public/style.css` | N12 | 12 (17.1%) | 0 | 2 | 13 | 24 | generic idiom | L |
| S801 | `src/components/ResponseEditor.css` | `public/stats.html` | X8 | 7 (13.0%) | 0 | 4 | 13 | 0 | generic idiom | L |
| S802 | `src/components/ResponseEditor.css` | `public/style.css` | N12 | 11 (20.4%) | 0 | 3 | 13 | 22 | generic idiom | L |
| S803 | `src/components/ResponseEditor.test.ts` | `package.json` | N12 | 3 (17.6%) | 0 | 0 | 0 | 24 | independent | O |
| S804 | `src/components/ResponseEditor.tsx` | `public/app.js` | N25 | 17 (3.5%) | 2 | 0 | 8 | 49 | generic idiom | F O |
| S805 | `src/components/ResponseEditor.tsx` | `server.js` | N25 | 3 (0.6%) | 2 | 0 | 0 | 36 | independent | O |
| S806 | `src/components/SplitPanes.css` | `public/style.css` | X8 | 4 (5.3%) | 0 | 5 | 9 | 0 | generic idiom | L |
| S807 | `src/components/SymbolPicker.css` | `public/hub.html` | X8 | 4 (3.8%) | 0 | 5 | 13 | 0 | generic idiom | L |
| S808 | `src/components/SymbolPicker.css` | `public/stats.html` | X8 | 7 (6.6%) | 0 | 5 | 11 | 0 | generic idiom | L |
| S809 | `src/components/SymbolPicker.css` | `public/style.css` | N12+X8 | 23 (21.7%) | 0 | 8 | 15 | 22 | generic idiom | L |
| S810 | `src/editor/schema.ts` | `package.json` | N12 | 3 (17.6%) | 1 | 0 | 0 | 28 | independent | O |
| S811 | `src/engine/boundaries.test.ts` | `package.json` | N12 | 3 (17.6%) | 0 | 0 | 0 | 24 | independent | O |
| S812 | `src/engine/index.ts` | `package.json` | N12 | 3 (17.6%) | 0 | 0 | 0 | 28 | independent | O |
| S813 | `src/engine/session-doc.test.ts` | `package.json` | N12 | 3 (17.6%) | 1 | 0 | 0 | 28 | independent | O |
| S814 | `src/gallery/gallery.css` | `public/dmca.html` | X8 | 17 (4.8%) | 0 | 5 | 15 | 0 | generic idiom | L C |
| S815 | `src/gallery/gallery.css` | `public/hub.html` | X8 | 22 (6.3%) | 0 | 9 | 15 | 0 | generic idiom | L C |
| S816 | `src/gallery/gallery.css` | `public/stats.html` | X8 | 14 (4.0%) | 0 | 6 | 13 | 0 | generic idiom | L C |
| S817 | `src/gallery/gallery.css` | `public/style.css` | X8 | 50 (14.2%) | 1 | 19 | 17 | 0 | generic idiom | L C |
| S818 | `src/no-html-sinks.test.ts` | `package.json` | N12 | 3 (17.6%) | 0 | 0 | 0 | 22 | independent | O |
| S819 | `src/screens/annotate/AnnotationSheet.css` | `public/dmca.html` | X8 | 16 (8.8%) | 0 | 4 | 13 | 0 | generic idiom | L |
| S820 | `src/screens/annotate/AnnotationSheet.css` | `public/hub.html` | X8 | 19 (10.5%) | 0 | 6 | 15 | 0 | generic idiom | L |
| S821 | `src/screens/annotate/AnnotationSheet.css` | `public/stats.html` | X8 | 15 (8.3%) | 0 | 5 | 13 | 0 | generic idiom | L |
| S822 | `src/screens/annotate/AnnotationSheet.css` | `public/style.css` | N12+X8 | 35 (19.3%) | 0 | 16 | 13 | 25 | generic idiom | L |
| S823 | `src/screens/completion/Completion.css` | `public/hub.html` | X8 | 12 (9.0%) | 0 | 4 | 15 | 0 | generic idiom | L |
| S824 | `src/screens/completion/Completion.css` | `public/style.css` | X8 | 14 (10.4%) | 0 | 8 | 13 | 0 | generic idiom | L |
| S825 | `src/screens/frame/Break.css` | `public/style.css` | X8 | 7 (7.5%) | 0 | 4 | 15 | 0 | generic idiom | L |
| S826 | `src/screens/frame/ExamFrame.css` | `public/style.css` | X8 | 8 (4.3%) | 0 | 4 | 13 | 0 | generic idiom | L |
| S827 | `src/screens/frame/Timer.css` | `public/style.css` | X8 | 9 (9.7%) | 0 | 5 | 13 | 0 | generic idiom | L |
| S828 | `src/screens/home/Home.css` | `public/style.css` | X8 | 21 (13.8%) | 0 | 4 | 13 | 0 | generic idiom | L C |
| S829 | `src/screens/interim/Interim.css` | `public/style.css` | X8 | 1 (11.1%) | 0 | 1 | 11 | 0 | generic idiom | L |
| S830 | `src/screens/more/More.css` | `public/style.css` | X8 | 12 (11.0%) | 0 | 4 | 15 | 0 | generic idiom | L |
| S831 | `src/screens/navigator/navigator.css` | `public/dmca.html` | X8 | 12 (6.8%) | 0 | 4 | 13 | 0 | generic idiom | L C |
| S832 | `src/screens/navigator/navigator.css` | `public/hub.html` | X8 | 18 (10.2%) | 0 | 6 | 15 | 0 | generic idiom | L C |
| S833 | `src/screens/navigator/navigator.css` | `public/stats.html` | X8 | 12 (6.8%) | 1 | 5 | 13 | 0 | generic idiom | L C |
| S834 | `src/screens/navigator/navigator.css` | `public/style.css` | N12+X8 | 30 (16.9%) | 1 | 9 | 13 | 28 | generic idiom | L C |
| S835 | `src/screens/question/QuestionPane.css` | `public/style.css` | X8 | 28 (13.3%) | 0 | 5 | 14 | 0 | generic idiom | L |
| S836 | `src/screens/results/Results.css` | `public/dmca.html` | X8 | 27 (7.3%) | 0 | 8 | 15 | 0 | generic idiom | L C |
| S837 | `src/screens/results/Results.css` | `public/hub.html` | X8 | 33 (5.5%) | 0 | 13 | 22 | 0 | generic idiom | L C |
| S838 | `src/screens/results/Results.css` | `public/stats.html` | X8 | 24 (6.8%) | 1 | 7 | 15 | 0 | generic idiom | L C |
| S839 | `src/screens/results/Results.css` | `public/style.css` | X8 | 80 (12.9%) | 1 | 22 | 16 | 0 | generic idiom | L C |
| S840 | `src/screens/setup/Setup.css` | `public/style.css` | X8 | 17 (9.3%) | 0 | 4 | 12 | 0 | generic idiom | L |
| S841 | `src/screens/window/ReadOnlyNotice.css` | `public/hub.html` | X8 | 3 (7.9%) | 0 | 3 | 11 | 0 | generic idiom | L |
| S842 | `src/screens/window/ReadOnlyNotice.css` | `public/stats.html` | X8 | 0 | 0 | 3 | 10 | 0 | generic idiom | L |
| S843 | `src/screens/window/ReadOnlyNotice.css` | `public/style.css` | X8 | 4 (10.5%) | 0 | 5 | 11 | 0 | generic idiom | L |
| S844 | `src/screens/workspace/workspace.css` | `public/style.css` | X8 | 10 (8.4%) | 0 | 4 | 13 | 0 | generic idiom | L C |
| S845 | `src/shell/keymap.test.ts` | `package.json` | N12 | 3 (17.6%) | 1 | 0 | 0 | 28 | independent | O |
| S846 | `src/shell/keys.ts` | `package.json` | N12 | 3 (17.6%) | 0 | 0 | 0 | 20 | independent | O |
| S847 | `src/shell/root.tsx` | `public/app.js` | N25 | 13 (1.4%) | 2 | 0 | 8 | 44 | generic idiom | F O |
| S848 | `src/shell/root.tsx` | `server.js` | N25 | 6 (0.7%) | 2 | 0 | 8 | 36 | generic idiom | O F |
| S849 | `src/shell/sitting-keys.test.ts` | `package.json` | N12 | 3 (17.6%) | 0 | 0 | 0 | 22 | independent | O |
| S850 | `src/text/symbols.ts` | `package.json` | N12 | 3 (17.6%) | 1 | 0 | 0 | 28 | independent | O |

### Supplement: names

Same definitions as in Names, above. Python identifiers are not part of this measure, because we have no Python to compare them with. Identifiers in scripts written inline in HTML pages are not part of it either; those pages went through the fingerprint and string checks.

| Compared sets | Measure | Ours | Theirs | Shared | Share of theirs | Jaccard |
|---|---|---:|---:|---:|---:|---:|
| ours vs SAT-Practice | all identifiers | 6250 | 1161 | 588 | 50.6% | 8.62% |
| ours vs SAT-Practice | all compound | 3867 | 574 | 128 | 22.3% | 2.97% |
| ours vs SAT-Practice | declared | 3703 | 740 | 284 | 38.4% | 6.83% |
| ours vs SAT-Practice | declared compound | 1872 | 373 | 15 | 4.0% | 0.67% |
| ours vs SAT-Practice | members | 2467 | 269 | 139 | 51.7% | 5.35% |
| ours vs SAT-Practice | members compound | 1425 | 76 | 6 | 7.9% | 0.40% |
| ours vs SetExam | all identifiers | 6250 | 1199 | 543 | 45.3% | 7.86% |
| ours vs SetExam | all compound | 3867 | 617 | 125 | 20.3% | 2.87% |
| ours vs SetExam | declared | 3703 | 682 | 256 | 37.5% | 6.20% |
| ours vs SetExam | declared compound | 1872 | 304 | 8 | 2.6% | 0.37% |
| ours vs SetExam | members | 2467 | 235 | 74 | 31.5% | 2.82% |
| ours vs SetExam | members compound | 1425 | 141 | 13 | 9.2% | 0.84% |
| ours vs SAT-test-simulator | all identifiers | 6250 | 1427 | 448 | 31.4% | 6.20% |
| ours vs SAT-test-simulator | all compound | 3867 | 833 | 126 | 15.1% | 2.75% |
| ours vs SAT-test-simulator | declared | 3703 | 641 | 98 | 15.3% | 2.31% |
| ours vs SAT-test-simulator | declared compound | 1872 | 508 | 8 | 1.6% | 0.34% |
| ours vs SAT-test-simulator | members | 2467 | 308 | 84 | 27.3% | 3.12% |
| ours vs SAT-test-simulator | members compound | 1425 | 173 | 9 | 5.2% | 0.57% |
| ours vs openboard | all identifiers | 6250 | 1060 | 308 | 29.1% | 4.40% |
| ours vs openboard | all compound | 3867 | 738 | 70 | 9.5% | 1.54% |
| ours vs openboard | declared | 3703 | 724 | 82 | 11.3% | 1.89% |
| ours vs openboard | declared compound | 1872 | 584 | 1 | 0.2% | 0.04% |
| ours vs openboard | members | 2467 | 128 | 51 | 39.8% | 2.00% |
| ours vs openboard | members compound | 1425 | 57 | 5 | 8.8% | 0.34% |
| baseline: SAT-Practice vs SetExam | all identifiers | 1161 | 1199 | 354 | 29.5% | 17.65% |
| baseline: SAT-Practice vs SetExam | declared compound | 373 | 304 | 5 | 1.6% | 0.74% |
| baseline: SAT-Practice vs SetExam | members compound | 76 | 141 | 2 | 1.4% | 0.93% |
| baseline: SAT-Practice vs SAT-test-simulator | all identifiers | 1161 | 1427 | 281 | 19.7% | 12.18% |
| baseline: SAT-Practice vs SAT-test-simulator | declared compound | 373 | 508 | 2 | 0.4% | 0.23% |
| baseline: SAT-Practice vs SAT-test-simulator | members compound | 76 | 173 | 7 | 4.0% | 2.89% |
| baseline: SAT-Practice vs openboard | all identifiers | 1161 | 1060 | 240 | 22.6% | 12.12% |
| baseline: SAT-Practice vs openboard | declared compound | 373 | 584 | 12 | 2.1% | 1.27% |
| baseline: SAT-Practice vs openboard | members compound | 76 | 57 | 3 | 5.3% | 2.31% |
| baseline: SetExam vs SAT-test-simulator | all identifiers | 1199 | 1427 | 252 | 17.7% | 10.61% |
| baseline: SetExam vs SAT-test-simulator | declared compound | 304 | 508 | 4 | 0.8% | 0.50% |
| baseline: SetExam vs SAT-test-simulator | members compound | 141 | 173 | 0 | 0.0% | 0.00% |
| baseline: SetExam vs openboard | all identifiers | 1199 | 1060 | 242 | 22.8% | 12.00% |
| baseline: SetExam vs openboard | declared compound | 304 | 584 | 6 | 1.0% | 0.68% |
| baseline: SetExam vs openboard | members compound | 141 | 57 | 1 | 1.8% | 0.51% |
| baseline: SAT-test-simulator vs openboard | all identifiers | 1427 | 1060 | 208 | 19.6% | 9.13% |
| baseline: SAT-test-simulator vs openboard | declared compound | 508 | 584 | 6 | 1.0% | 0.55% |
| baseline: SAT-test-simulator vs openboard | members compound | 173 | 57 | 5 | 8.8% | 2.22% |

Shared declared compound names are 0.2% to 4.0% of each project's own, with Jaccard between 0.04% and 0.67%. The four projects share 2 to 12 such names with each other, at a Jaccard of 0.23% to 1.27%. Ours is inside that range.

Every shared compound name that is not a platform or library API name:

| Project | Shared declared compound names | Shared member compound names |
|---|---|---|
| SAT-Practice | `ReviewItem`, `WARNING_SECONDS`, `checkAnswer`, `crc32`, `crcTable`, `formatClock`, `formatDate`, `goTo`, `nameInput`, `onKeyDown`, `onSelection`, `openModal`, `reviewItems`, `rowStart`, `setTab` | `remainingSeconds`, `timerHidden` |
| SetExam | `BREAK_MS`, `byId`, `captionId`, `closeDialog`, `closeMenu`, `detectPlatform`, `isMac`, `remainingMs` | `lineReader`, `remainingMs`, `statusText`, `timerHidden` |
| SAT-test-simulator | `isAnswered`, `isEditable`, `isOpen`, `selectedText`, `setName`, `setNotice`, `setView` | `onSave`, `onSelect`, `questionIds`, `questionNumber`, `timeRemaining` |
| openboard | `isOpen` | `currentIndex`, `questionId`, `startTime`, `timeRemaining`, `timerHidden` |

I looked at the code under the names most specific to an exam app:

- `WARNING_SECONDS` (ours `src/screens/frame/timer-model.ts:4`) and `formatClock` (ours `src/screens/frame/model.ts:66`) exist in SAT-Practice with different code under them; the two clock formatters do not format alike.
- `timerHidden` (ours `src/contracts/session.ts:31`) occurs in three of the four projects, and `timeRemaining` in two, which shows how readily unrelated authors reach these names.
- `crc32` and `crcTable` belong to the helper in F-08.
- `rowStart` on our side is in the question-grid keyboard model (`src/screens/navigator/model.ts:101`), unrelated to the reference's use.

See F-11.

**File names.** Of our 312 distinct file stems, 18 are shared with SAT-Practice, 6 with SetExam, 12 with SAT-test-simulator and 5 with openboard. Apart from tool-mandated names (`index`, `main`, `package`, `tsconfig`, `readme`, `.gitignore`, `requirements`, `build`), they are `app`, `break`, `directions`, `home`, `report`, `results`, `scoring`, `selection`, `storage`, `styles`, `timer`, `types`, `validation`, `keyboard`, `icon` and `question`. Each names the screen or concern the file holds. SetExam's file naming scheme (a fidelity or enhancement suffix on most scripts) does not occur in ours.

**Class names.** No class name is shared with any of the four. Their class counts are 198, 375, 520 and 432; ours is 757, in our own block-and-element scheme.

### Supplement: structure

#### The five most similar pairs

Rows A1 to A5 are the five pairs with the most shared X8 fingerprints in the primary scope across the four projects. All five are style sheets, so their element-sequence column is empty and a declaration column is given instead. Rows B1 to B30 pair our exam-screen files with the reference files that do the same job, as in the main report.

| Id | Our file (lines) | Reference file (lines) | N12 shared (containment) | N25 shared | X8 shared | Longest literal run | Element-sequence similarity (ours, ref, LCS, ratio) | Distinct declarations (ours, ref, shared, Jaccard) | Shared class names | Observation |
|---|---|---|---:|---:|---:|---:|---|---|---:|---|
| A1 | `src/screens/results/Results.css` (246) | openboard `public/style.css` (3887) | 80 (12.9%) | 1 | 22 | 16 | n/a | 257, 636, 77, 0.094 | 0 | Our results sheet against the project's single global sheet. The overlap is flex and grid layout keywords and common spacing and type sizes. |
| A2 | `src/gallery/gallery.css` (112) | openboard `public/style.css` (3887) | 50 (14.2%) | 1 | 19 | 17 | n/a | 174, 636, 51, 0.067 | 0 | Our developer gallery sheet against the same global sheet. The overlap is the same kind of layout declaration. |
| A3 | `src/screens/annotate/AnnotationSheet.css` (105) | openboard `public/style.css` (3887) | 35 (19.3%) | 0 | 16 | 13 | n/a | 96, 636, 34, 0.049 | 0 | Our annotation sheet against the same global sheet. The overlap is the same kind of layout declaration. |
| A4 | `src/screens/results/Results.css` (246) | SAT-Practice `src/styles.css` (2149) | 73 (11.7%) | 4 | 14 | 16 | n/a | 257, 484, 41, 0.059 | 0 | Our results sheet against the project's single sheet. The overlap is layout keywords, a table reset and tabular numerals. |
| A5 | `src/screens/results/Results.css` (246) | SetExam `styles.css` (196) | 31 (5.0%) | 0 | 14 | 13 | n/a | 257, 381, 52, 0.089 | 0 | Our results sheet against the project's base sheet. The overlap is layout keywords and common spacing values. |
| B1 | `src/screens/frame/ExamFrame.tsx` (239) | SAT-Practice `src/ui/runner.ts` (727) | 2 (0.6%) | 0 | 1 | 10 | 32, 88, 15, 0.25 | n/a | 0 | Exam frame. Ours is one component over our own TextButton, Timer, ToolButton, PopoverAnchor, Separator and Pill. The reference builds the whole exam screen in one module by element-builder calls. The common tags are generic containers and spans. |
| B2 | `src/screens/question/Choices.tsx` (153) | SAT-Practice `src/ui/runner.ts` (727) | 4 (1.3%) | 0 | 1 | 8 | 14, 88, 11, 0.22 | n/a | 0 | Answer choices against the same module. Ours has its own choice control with a separate strike control. |
| B3 | `src/screens/frame/BreakScreen.tsx` (60) | SAT-Practice `src/ui/break.ts` (56) | 2 (3.3%) | 0 | 0 | 0 | 18, 10, 6, 0.43 | n/a | 0 | Break screen. Ours is a view model plus a semantic page (main, section, ordered list). The reference is a short builder function. No literal overlap. The common tags are containers, a heading and two paragraphs. |
| B4 | `src/screens/frame/DirectionsPanel.tsx` (103) | SAT-Practice `src/ui/directions.ts` (62) | 0 (0.0%) | 0 | 0 | 0 | 8, 17, 4, 0.32 | n/a | 0 | Directions. Ours renders the exam package's own directions through our block renderer inside a panel. The reference is a fixed list. No shared fingerprint in any pass. |
| B5 | `src/screens/annotate/AnnotateTool.tsx` (223) | SAT-Practice `src/ui/highlight.ts` (277) | 9 (2.3%) | 0 | 1 | 10 | 3, 20, 0, 0.00 | n/a | 0 | Annotation. Ours is a tool hook over our annotation model. The reference builds its own popup. One shared literal fingerprint, a selection-API call. |
| B6 | `src/engine/time.ts` (107) | SAT-Practice `src/logic/timer.ts` (60) | 2 (2.8%) | 0 | 1 | 10 | n/a | n/a | 0 | Clock logic. One shared literal fingerprint of 10 tokens. |
| B7 | `src/screens/frame/timer-model.ts` (50) | SAT-Practice `src/logic/timer.ts` (60) | 3 (7.3%) | 0 | 0 | 0 | n/a | n/a | 0 | Timer display model. No literal overlap. Two names coincide (`WARNING_SECONDS`, `formatClock`); the code under them differs. |
| B8 | `src/components/Dialog.tsx` (97) | SAT-Practice `src/ui/modal.ts` (193) | 3 (1.7%) | 0 | 6 | 14 | 10, 11, 6, 0.57 | n/a | 0 | Dialog. The literal overlap is the usual focus-trap key handler (add and remove a `keydown` listener, wrap focus with Tab and Shift). Ours takes its focusable list from our own helper and draws with our Scrim, Icon and IconButton. The six common tags are generic containers. |
| B9 | `src/screens/results/Review.tsx` (249) | SAT-Practice `src/ui/results.ts` (424) | 4 (1.1%) | 0 | 0 | 0 | 103, 96, 32, 0.32 | n/a | 0 | Results review. No literal overlap. |
| B10 | `src/contracts/session.ts` (92) | SAT-Practice `src/types.ts` (132) | 7 (7.2%) | 0 | 0 | 8 | n/a | n/a | 0 | Session shape against the project's type file. Only the member-list shape (code T) is shared. |
| B11 | `src/storage/index.ts` (235) | SAT-Practice `src/storage.ts` (219) | 0 (0.0%) | 0 | 0 | 0 | n/a | n/a | 0 | Storage. Nothing shared in any pass. |
| B12 | `src/shell/root.tsx` (433) | SetExam `app.js` (120) | 5 (0.6%) | 0 | 0 | 0 | 40, 551, 4, 0.01 | n/a | 0 | App shell. Ours composes typed screen components and reads our engine through hooks. The reference keeps its markup in template strings in one script. No literal overlap. |
| B13 | `src/engine/time.ts` (107) | SetExam `session-guard.js` (273) | 1 (0.5%) | 0 | 0 | 8 | n/a | n/a | 0 | Clock logic against a session-guard script. One 8-token run. |
| B14 | `src/shell/keys.ts` (313) | SetExam `keyboard.js` (200) | 5 (1.4%) | 0 | 1 | 11 | 0, 30, 0, 0.00 | n/a | 0 | Keyboard shortcuts. One shared literal fingerprint of 11 tokens. |
| B15 | `src/screens/frame/BreakScreen.tsx` (60) | SetExam `bluebook-break-fidelity.js` (131) | 0 (0.0%) | 0 | 0 | 0 | 18, 20, 10, 0.53 | n/a | 0 | Break screen. No shared fingerprint in any pass. The common tags are a main region, containers, a section, a heading, a paragraph and an ordered list: a page with a heading and a list of rules, which is what a break screen in this workflow holds. |
| B16 | `src/components/LineReader.tsx` (191) | SetExam `line-reader-enhancement.js` (72) | 4 (4.0%) | 0 | 0 | 0 | 6, 1, 1, 0.29 | n/a | 0 | Line reader. No literal overlap. |
| B17 | `src/screens/more/UnscheduledBreak.tsx` (42) | SetExam `unscheduled-break-enhancement.js` (56) | 0 (0.0%) | 0 | 0 | 0 | 10, 11, 5, 0.48 | n/a | 0 | Unscheduled break. No shared fingerprint in any pass. The common tags are containers and two paragraphs. One sentence in our catalogue shares a 5-word run with this file (F-09). |
| B18 | `src/screens/annotate/AnnotationSheet.tsx` (144) | SetExam `note-enhancement.js` (96) | 1 (0.8%) | 0 | 0 | 12 | 29, 11, 7, 0.35 | n/a | 0 | Note editor. No shared fingerprint under X8; the longest identical run is 12 tokens. |
| B19 | `src/screens/frame/ExamFrame.css` (98) | SetExam `styles.css` (196) | 5 (2.7%) | 0 | 5 | 15 | n/a | 80, 381, 20, 0.045 | 0 | Exam frame sheet against the base sheet. The overlap is flex layout declarations. |
| B20 | `src/screens/frame/ExamFrame.css` (98) | SetExam `bluebook-pixel-fidelity.css` (22) | 0 (0.0%) | 0 | 3 | 12 | n/a | 80, 231, 12, 0.040 | 0 | Exam frame sheet against a small override sheet. The overlap is positioning keywords. |
| B21 | `src/screens/frame/ExamFrame.tsx` (239) | SAT-test-simulator `src/components/Header.tsx` (195) | 3 (1.5%) | 0 | 2 | 13 | 32, 33, 14, 0.43 | n/a | 0 | Exam frame against a header component. The common tags are generic containers and spans. Two shared literal fingerprints. |
| B22 | `src/screens/frame/ExamFrame.tsx` (239) | SAT-test-simulator `src/components/Footer.tsx` (82) | 2 (3.1%) | 0 | 0 | 8 | 32, 8, 4, 0.20 | n/a | 0 | Exam frame against a footer component. |
| B23 | `src/screens/navigator/QuestionGrid.tsx` (84) | SAT-test-simulator `src/components/ReviewGrid.tsx` (121) | 0 (0.0%) | 0 | 1 | 8 | 7, 28, 5, 0.29 | n/a | 0 | Question grid. One shared literal fingerprint. |
| B24 | `src/screens/question/Choices.tsx` (153) | SAT-test-simulator `src/components/AnswerOption.tsx` (86) | 0 (0.0%) | 0 | 0 | 9 | 14, 8, 6, 0.55 | n/a | 0 | Answer choice. The six common tags are generic containers and spans. No shared fingerprint. |
| B25 | `src/screens/question/QuestionScreen.tsx` (85) | SAT-test-simulator `src/components/QuestionSplitLayout.tsx` (163) | 4 (2.4%) | 0 | 1 | 10 | 9, 23, 4, 0.25 | n/a | 0 | Question screen against a split-layout component. |
| B26 | `src/components/ResponseEditor.tsx` (243) | SAT-test-simulator `src/components/RichTextEditor.tsx` (347) | 9 (3.7%) | 0 | 4 | 13 | 16, 13, 4, 0.28 | n/a | 0 | Response editor against a rich-text editor. The literal overlap is selection-API calls and element refs. |
| B27 | `src/shell/root.tsx` (433) | SAT-test-simulator `src/App.tsx` (2795) | 36 (4.0%) | 10 | 5 | 14 | 40, 359, 5, 0.03 | n/a | 0 | App shell against the project's single large component. The overlap is runs of state declarations and effect openings. |
| B28 | `src/shell/root.tsx` (433) | openboard `public/app.js` (4054) | 13 (1.4%) | 2 | 0 | 8 | 40, 111, 3, 0.04 | n/a | 0 | App shell against the project's single large script. No shared literal fingerprint. |
| B29 | `src/screens/frame/ExamFrame.css` (98) | openboard `public/style.css` (3887) | 8 (4.3%) | 0 | 4 | 13 | n/a | 80, 636, 25, 0.036 | 0 | Exam frame sheet against the global sheet. The overlap is flex layout declarations. |
| B30 | `index.html` (16) | openboard `public/index.html` (1301) | 2 (20.0%) | 0 | 0 | 11 | 9, 733, 8, 0.02 | n/a | 0 | Entry page. The overlap is the document head. |

What the rows show:

- **Style sheets (A1 to A5, B19, B20, B29).** Between 12 and 77 distinct declarations are shared in a pair, at a Jaccard of 0.036 to 0.094. They are layout keywords and common spacing values. No selector, class name or custom-property definition is shared in any pair.
- **Decomposition differs in every like-for-like pair.** Ours is small typed components over our own primitives, with logic in separate model files and state read from our engine through hooks. SAT-Practice builds elements by builder calls in a few large modules. SetExam keeps its markup in template strings in one script and layers many small patch scripts over it. SAT-test-simulator has one component of about 2,800 lines styled by utility classes. openboard has one script of about 4,000 lines that finds elements by id.
- **Element sequences.** The ratio is 0.00 to 0.57. The highest values belong to short lists: the dialog (6 common tags), the answer choice (6), the break screen against SetExam (10) and the unscheduled-break dialog (5). I listed the common tags of each. For the dialog and the answer choice they are generic containers and spans only. For the two break screens they are containers plus a heading and paragraphs, and in the SetExam pair also a main region, a section and an ordered list.
- **Literal overlap is nil or trivial.** Sixteen of the thirty share no X8 fingerprint, and the rest share 1 to 6. No class name is shared in any pair.

As in the main report, what the two sides have in common is what the screens do and in which order.

#### Style sheets

Totals on our side are unchanged: 43 sheets, 3,720 declarations (1,293 distinct), 916 distinct selectors, 238 custom properties.

| Project | Sheets | Declarations (distinct) | Distinct declarations also in ours | Shared selectors | Custom properties (shared) | Closest of our sheets (declaration Jaccard) |
|---|---|---:|---|---|---|---|
| SAT-Practice | 1 sheet | 1207 (484) | 92 (19.0% of theirs, 7.1% of ours) | `body`, `button`, `button, input, select, textarea` | 22 (0) | `src/screens/results/Results.css` (0.059) |
| SetExam | 17 sheets | 2504 (1045) | 211 (20.2% of theirs, 16.3% of ours) | `body`, `button` | 85 (0) | `src/screens/results/Results.css` (0.065) |
| SAT-test-simulator | 2 sheets | 281 (175) | 21 (12.0% of theirs, 1.6% of ours) | `body` | 0 (0) | `src/screens/workspace/workspace.css` (0.039) |
| openboard | 1 sheet and 3 pages with inline styles | 2967 (775) | 179 (23.1% of theirs, 13.8% of ours) | `body` | 36 (1: `--radius-pill`) | `src/screens/results/Results.css` (0.090) |

- **Declarations.** The shared ones are layout keywords, resets and common sizes. Two that are more specific than that: the responsive grid declaration named above (`src/screens/results/Results.css:53`, also in an openboard page), and `background: #fafafa`, which on our side occurs only in the developer gallery sheet.
- **Selectors.** Only element selectors are shared (`body`, `button`, and one form-control list).
- **Custom properties.** One name is shared: `--radius-pill`, ours at `src/screens/home/Home.css:30`, openboard's at `public/style.css:2653`. It is the only one of the 143 custom-property names in the four projects that occurs in ours. See F-11.

**Separator (ruling R2).** The main report said that no clone has a multicolour rule. One of the four does. SetExam draws its dividing rule as a single-colour dashed gradient in three sheets and, in a fourth, as a repeating multicolour sequence. Compared with ours (`src/styles/tokens.ts:18-24`):

| Property | Ours | SetExam's multicolour rule |
|---|---|---|
| Colours in one period | 5 | 3, then a white gap |
| Colour values shared | none | none |
| Period at the reference width | 96 px | shorter, about two thirds of ours |
| Dashes in one period | 5, of five different lengths, with equal gaps between them | 3 contiguous, then one gap |
| Technique | an SVG rule drawn from tokens | a CSS gradient |

Two of our five hues are in the same broad families as two of theirs, a yellow-orange and a blue-violet. The values differ, ours has three further hues, and the order differs. I report this as a fact for the owner under F-12. Comparison with the original belongs to C0.2.

### Supplement: data schemas

Our side is unchanged: 164 distinct key names from the eight schema files and the session shape. On their side I took the keys from each project's type, state and data-handling files, and for SAT-test-simulator also from the records of its item bank.

| Project | Their shape, in outline | Their keys | Keys also in ours | Jaccard | Shared keys |
|---|---|---:|---:|---:|---|
| SAT-Practice | A typed question record with flat strings (passage, prompt, a list of option strings, one answer letter inside the question), per-module snapshots, attempts with scaled scores, app settings, and one app-state object with a screen union. | 96 | 22 | 9.2% | `answers`, `bank`, `correct`, `difficulty`, `explanation`, `id`, `index`, `key`, `minutes`, `mode`, `options`, `prompt`, `questions`, `scoring`, `section`, `skill`, `source`, `status`, `title`, `total`, `value`, `version` |
| SetExam | One global object of module-keyed lists of flat question records with the answer letter inside, an optional media object, and one flat state object of indices and per-question maps. | 199 | 26 | 7.7% | `alt`, `answers`, `bank`, `caption`, `difficulty`, `eliminated`, `explanation`, `id`, `lineReader`, `marked`, `minutes`, `name`, `notes`, `options`, `paragraphs`, `prompt`, `section`, `skill`, `source`, `src`, `timerHidden`, `title`, `type`, `v`, `value`, `version` |
| SAT-test-simulator | Bank records with one top-level field per choice letter and the answer inside; app types with option objects; records for saved, ongoing and completed tests. | 65 | 16 | 7.5% | `A`, `B`, `C`, `D`, `answers`, `explanation`, `id`, `index`, `mode`, `name`, `notes`, `options`, `prompt`, `questions`, `text`, `type` |
| openboard | One session object of index-keyed maps and a seconds counter; question objects that come from a server proxy. | 144 | 23 | 8.1% | `answers`, `body`, `code`, `correct`, `difficulty`, `eliminated`, `headers`, `id`, `index`, `mcq`, `name`, `options`, `questions`, `results`, `section`, `skipped`, `source`, `stem`, `stimulus`, `timerHidden`, `title`, `total`, `version` |

The shared keys are again everyday words for an exam. Two shared keys are compound: `timerHidden` (SetExam and openboard) and `lineReader` (SetExam). The structural choices listed under Data schemas hold against all four:

- none has two fixed section members with a break length between them;
- none keys its options `A` to `D` with block lists as values (SAT-test-simulator has one top-level text field per letter, which is a different arrangement);
- the three whose question records are in the checkout keep the correct answer inside the question, where ours keeps a separate `answers` member (openboard's questions come from a server and are not in the checkout);
- none has typed content blocks, free-response parts with points and earning rules, or a tagged phase union with a deadline timer.

Against the item bank of SAT-test-simulator, the data files of ours share nothing literally (X8: 0), and at most 48 of our 65,221 extended-scope fingerprints under N12, which is the generic shape of a JSON record.

### Supplement: strings and comments

Their side: every tracked text file except the exclusions above. Extraction and normalisation as in the main report.

| Measure | SAT-Practice | SetExam | SAT-test-simulator | openboard |
|---|---:|---:|---:|---:|
| Their distinct strings | 2,062 | 3,668 | 23,291 | 1,880 |
| Also among our 14,459 distinct strings | 323 | 322 | 368 | 164 |
| Their distinct comment lines | 54 | 90 | 687 | 385 |
| Also among our 4,404 distinct comment lines | 0 | 0 | 0 | 0 |
| Their distinct colour values | 42 | 169 | 106 | 38 |
| Also among our 73 colour values | 1 (`#ffffff`) | 7 (`#111111`, `#333333`, `#464646`, `#4a4a4a`, `#555555`, `#fafafa`, `#ffffff`) | 3 (`#000000`, `#ff0000`, `#ffffff`) | 1 (`#ffffff`) |
| Shared word 4-grams over all strings, comments and prose | 77 | 87 | 125 | 20 |
| Shared word 6-grams | 5 | 11 | 8 | 2 |
| Shared word 8-grams | 0 | 4 | 4 | 0 |

What the shared items are:

- **Strings.** Tool and platform vocabulary, as before, plus the functional labels listed below. SAT-test-simulator's count of distinct strings is high because its item bank is included.
- **Comment lines.** None is shared with any of the four.
- **Word 8-grams and 6-grams.** All the shared 8-grams and most of the 6-grams are the standard HTML document prelude, which a test of ours holds as a string (`scripts/check-desktop-config.test.mjs:17`) and which the clones hold in generated pages; the rest are the viewport meta value, the SVG namespace and a common random-id expression.
- **Word 4-grams.** Those against SAT-test-simulator's item bank are ordinary English fragments. The rest are the items above and fragments of the labels below.
- **Colours.** With SetExam we share white and six neutral greys. I checked each in context. `#464646` is our idle answer-choice border and our pressed dark pill (`src/styles/tokens.ts:44` and `:52`); theirs is an active tab. `#333333` is our dark pill on hover (`:51`); theirs includes one dash of the rule discussed above. `#111111` is our break-screen background (`:62`); theirs is button borders and text. `#4a4a4a`, `#555555` and `#fafafa` occur on our side only in the developer gallery sheets. With SAT-test-simulator we share black, white and pure red; with the other two, white only.

**Clone-specific values.** I searched the repository at `rc-1`, outside `audits/`, for values particular to these four:

- seven palette values of SetExam, including the four that the discovery notes quote and that the main report already searched for: none occurs in `app/`;
- every colour value in SetExam's token files: only white is also ours;
- nine literals and prefixes specific to the four (class-name and file-name prefixes, class names and token names): none occurs in `app/`. The custom-property prefix that SetExam uses is the one the main report already searched for (`--bb-`), and it does not occur.

**Project and author names.** No occurrence of any of the four project names, their owners, or their distinctive dependencies in the repository outside `audits/`.

**Interface labels.** Our 553 catalogue strings against each clone's program text (everything except documentation, tests and question data).

| Project | Program files read | Catalogue strings equal to a whole string of theirs | of which two words or longer | of which single words | Further catalogue strings of two words or longer found inside a longer string |
|---|---:|---:|---:|---:|---:|
| SAT-Practice | 36 | 39 | 11 | 28 | 6 |
| SetExam | 74 | 31 | 10 | 21 | 11 |
| SAT-test-simulator | 76 | 33 | 3 | 30 | 7 |
| openboard | 9 | 25 | 4 | 21 | 6 |

The labels of two words or more:

| Project | Our label (`src/text/catalogue.ts` line) | Words | How it matches | Reference location |
|---|---|---:|---|---|
| SAT-Practice | 'Mark for Review' (:81) | 3 | whole string | `src/ui/runner.ts:371` |
| SAT-Practice | 'marked for review' (:112) | 3 | whole string | `src/ui/runner.ts:232` |
| SAT-Practice | 'All skills' (:382) | 2 | whole string | `src/ui/practice.ts:94` |
| SAT-Practice | 'Answer choices' (:83) | 2 | whole string | `src/ui/runner.ts:574` |
| SAT-Practice | 'Filter questions' (:372) | 2 | whole string | `src/ui/results.ts:225` |
| SAT-Practice | 'No answer' (:104) | 2 | whole string | `src/ui/results.ts:59` |
| SAT-Practice | 'Practice mode' (:298) | 2 | whole string | `src/ui/practice.ts:365` |
| SAT-Practice | 'Question review' (:326) | 2 | whole string | `src/ui/results.ts:362` |
| SAT-Practice | 'Timer hidden' (:74) | 2 | whole string | `src/ui/runner.ts:205` |
| SAT-Practice | 'Try again' (:259) | 2 | whole string | `src/ui/generation.ts:84` |
| SAT-Practice | 'Your answer' (:411) | 2 | whole string | `src/ui/runner.ts:615` |
| SAT-Practice | 'Attempt ID' (:236) | 2 | inside a longer string | `src/ui/exports.ts:18` |
| SAT-Practice | 'Correct answer' (:412) | 2 | inside a longer string | `src/ai.ts:77` |
| SAT-Practice | 'Matching questions' (:388) | 2 | inside a longer string | `src/ui/practice.ts:85` |
| SAT-Practice | 'Option {letter}' (:410) | 2 | inside a longer string, with a placeholder where ours has one | `src/ui/runner.ts:588` |
| SAT-Practice | 'Question {number}' (:80) | 2 | inside a longer string, with a placeholder where ours has one | `src/ui/exports.ts:57` |
| SAT-Practice | 'Skip Break' (:164) | 2 | inside a longer string | `src/ui/break.ts:28` |
| SetExam | 'Mark for Review' (:81) | 3 | whole string | `keyboard.js:20` |
| SetExam | 'marked for review' (:112) | 3 | whole string | `ui-accessibility-enhancement.js:28` |
| SetExam | 'Assistive Technology' (:481) | 2 | whole string | `bluebook-final-calibration.js:21` |
| SetExam | 'Correct answer' (:412) | 2 | whole string | `results-choice-breakdown-enhancement.js:52` |
| SetExam | 'Keyboard shortcuts' (:524) | 2 | whole string | `keyboard.js:9` |
| SetExam | 'Line Reader' (:560) | 2 | whole string | `keyboard.js:18` |
| SetExam | 'No answer' (:104) | 2 | whole string | `results-enhancement.js:104` |
| SetExam | 'Option Eliminator' (:82) | 2 | whole string | `keyboard.js:24` |
| SetExam | 'Unscheduled Break' (:482) | 2 | whole string | `unscheduled-break-enhancement.js:36` |
| SetExam | 'Your answer' (:411) | 2 | whole string | `results-choice-breakdown-enhancement.js:52` |
| SetExam | 'Check Your Work' (:107) | 3 | inside a longer string | `app.js:52` |
| SetExam | 'Exit the Exam' (:483) | 3 | inside a longer string | `app.js:41` |
| SetExam | 'Resume Testing Now' (:165) | 3 | inside a longer string | `bluebook-break-fidelity.js:24` |
| SetExam | 'Return to Home' (:312) | 3 | inside a longer string | `app.js:81` |
| SetExam | 'Return to Homepage' (:184) | 3 | inside a longer string | `app.js:106` |
| SetExam | 'All questions' (:362) | 2 | inside a longer string | `results-enhancement.js:99` |
| SetExam | 'Question review' (:326) | 2 | inside a longer string | `.github/workflows/results-report-smoke.yml:12` |
| SetExam | 'Resume Testing' (:579) | 2 | inside a longer string | `bluebook-break-fidelity.js:24` |
| SetExam | 'Time remaining' (:71) | 2 | inside a longer string | `ui-accessibility-enhancement.js:130` |
| SetExam | 'Your response' (:430) | 2 | inside a longer string | `keyboard.js:107` |
| SetExam | 'Your results' (:180) | 2 | inside a longer string | `results-download-enhancement.js:79` |
| SAT-test-simulator | 'Mark for Review' (:81) | 3 | whole string | `src/components/QuestionSplitLayout.tsx:128` |
| SAT-test-simulator | 'marked for review' (:112) | 3 | whole string | `src/components/QuestionSplitLayout.tsx:128` |
| SAT-test-simulator | 'Return to Home' (:312) | 3 | whole string | `src/App.tsx:1011` |
| SAT-test-simulator | 'All questions' (:362) | 2 | inside a longer string | `scripts/parse_math_pdf.py:167` |
| SAT-test-simulator | 'Correct answer' (:412) | 2 | inside a longer string | `scripts/parse_math_pdf.py:167` |
| SAT-test-simulator | 'No answer' (:104) | 2 | inside a longer string | `scripts/apply_answers.py:2` |
| SAT-test-simulator | 'Option {letter}' (:410) | 2 | inside a longer string, with a placeholder where ours has one | `installer.py:340` |
| SAT-test-simulator | 'Question {number}' (:80) | 2 | inside a longer string, with a placeholder where ours has one | `scripts/parse_math_pdf.py:167` |
| SAT-test-simulator | 'Your answer' (:411) | 2 | inside a longer string | `src/App.tsx:973` |
| SAT-test-simulator | 'Your results' (:180) | 2 | inside a longer string | `src/App.tsx:2185` |
| openboard | 'Mark for Review' (:81) | 3 | whole string | `public/app.js:2808` |
| openboard | 'Correct answer' (:412) | 2 | whole string | `public/index.html:1197` |
| openboard | 'Option Eliminator' (:82) | 2 | whole string | `public/index.html:294` |
| openboard | 'Your answer' (:411) | 2 | whole string | `public/index.html:1196` |
| openboard | 'marked for review' (:112) | 3 | inside a longer string | `public/index.html:1092` |
| openboard | 'All questions' (:362) | 2 | inside a longer string | `public/app.js:303` |
| openboard | 'By unit' (:355) | 2 | inside a longer string | `public/hub.html:884` |
| openboard | 'Question review' (:326) | 2 | inside a longer string | `public/index.html:1187` |
| openboard | 'Scoring guidelines' (:433) | 2 | inside a longer string | `public/hub.html:892` |
| openboard | 'Try again' (:259) | 2 | inside a longer string | `public/app.js:2636` |

Line numbers on their side give the start of the string that holds the label. For SAT-test-simulator, the locations in `installer.py` are copies of its own source files held as strings, and the four in `scripts/` are inside instruction and documentation text of data-preparation scripts, not interface labels. One SetExam location is a step name in a workflow file.

These are names of controls and states. Many are the names the real exam software gives its own controls, which is why 'Mark for Review' is in all four and in two of the first three. See F-10.

**Sentences.** The main report found no shared sentence and no shared phrase longer than four words. Against these four there are three:

| Our string (`src/text/catalogue.ts`) | Our text | Shared run | Reference location | What the reference text is |
|---|---|---|---|---|
| `helpToolsBody` (:494), second sentence | 'The option eliminator lets you cross out choices you have ruled out.' | 7 words, from 'cross' to the end; 'eliminator' also occurs before the run on both sides | SAT-Practice `src/ui/directions.ts:16` | A directions bullet about the same tool. Nine of our twelve words occur there in the same order. |
| `completionSaved` (:173) | 'Your answers are saved on this device.' | the whole sentence, 7 words | SetExam `bluebook-exam-finalization.js:56` | One sentence of a notice shown when testing is interrupted. |
| `attemptClockRunning` (:238) and `exitClock` (:584) | 'Its clock keeps running while you are away.'; 'The section clock keeps running while you are away, …' | 5 words, 'running while you are away', after the same verb in another form | SetExam `unscheduled-break-enhancement.js:15` | A sentence in its unscheduled-break dialog. |

Two further strings end in the same five words as the second row ('… are saved on this device', `homeSaveRetried` :204 and `resultsSaved` :329), and two shortcut descriptions share a list of the four choice letters with a SAT-Practice string, which is trivial. None of the three phrases occurs in the discovery notes. The phrases entered our catalogue in commits `54707385` and `78709723` (both 2026-12-17), with one further use in `177593e7` (2026-12-19). Each sentence is short and says a plain fact about the program, and each could have been written independently; equally, I cannot show that it was. See F-09.

### Supplement: assets

#### Byte identity

SHA-256 of every tracked file in the repository (2,069 at `rc-1`, plus this report), the 191 files of the unpacked ZIP and the 1,308 of the unpacked AppImage, compared with every tracked file of the four projects (50, 162, 419 and 12, including all PDF, video, audio and picture files) and again with the 11 kept clone icons.

**Identical non-empty files: 0.**

#### Perceptual similarity

Our images are the same 40 as before. Their images: 4 in SetExam (a logo, a sign-in picture, a chart and a favicon) and 26 in SAT-test-simulator (an app icon in two formats, a save icon, theme graphics, and 11 figures belonging to exam items in the bank). SAT-Practice and openboard ship no image file. That makes 1,200 pairs. Method and candidate rule as in the main report.

| Measure | Value |
|---|---|
| Figure hash distance over 1,200 pairs | minimum 16, median 28, maximum 40 |
| Pairs at distance 10 or less | 0 |
| Overlap over 1,200 pairs | maximum 0.84, median 0.07 |
| Candidate pairs | 15, all by overlap of 0.6 or more |
| Whole-image hash at distance 10 or less | 0 (minimum 16) |

| Our file | Reference files (all SAT-test-simulator) | Figure hash distance | Overlap | Seen |
|---|---|---:|---:|---|
| `artwork/completion-illustration.svg` | the app icon in both formats, one theme sprite (two copies), the save icon | 22 to 26 | 0.78 to 0.84 | Different subjects. Ours is a large, dense drawing, so its figure overlaps any filled shape, as it did in the main report. |
| `app-icon.svg` and the built app icon | the same files | 24 to 32 | 0.60 to 0.70 | Different subjects. Two filled shapes of similar size. |

I looked at all fifteen on a private contact sheet. None shows the same subject as ours.

**Statement.** No asset file is byte-identical to a reference asset, no pair is within the perceptual hash threshold, and no image of ours shows the same subject as an image in any of the four projects.

- **Path data.** None of our SVG path strings occurs in any file of the four. SetExam holds 34 path strings and SAT-test-simulator 11; the other two hold none.
- **Not an image.** Two SAT-test-simulator files named `backdrop.png` (in `themes/default` and `public/themes/default`, identical to each other) hold 462 characters of base64 text. Decoded in memory, the 345 bytes begin with a PNG signature but could not be decoded as a picture. They were hash-checked, as stored and as decoded; neither hash is among ours.
- **Fonts.** None of the four ships a font file. Three load typefaces from a web font service; none of those families is ours. SAT-test-simulator names Roboto Mono as a fallback family in a style sheet; we ship Roboto Mono from a recorded package. There is no file to compare.

### Supplement: findings

New findings are numbered after F-07. The Findings table above keeps F-01 to F-07 and points here.

| Id | Severity | Class | Our location | Reference location | Measurement | Description |
|---|---|---|---|---|---|---|
| F-08 | should-review | File-format routine in developer tooling (longest literal match) | `app/scripts/desktop-alpine/matrix/probe.mjs:50-80`; `app/desktop-smoke/fake-app.mjs:15-44`; `app/desktop-smoke/support.test.mjs:153-195`; `app/scripts/e2e-harness.test.ts:93-102`; `app/scripts/sweep.test.ts:68-84`; `app/desktop-smoke/png.mjs:6` (the signature constant of a reader) | SAT-Practice `scripts/make-icons.mjs:79-114` | Rows S2, S4, S8, S38, S43, S63. First pair: 54 N12 fingerprints (22.8% containment), 17 under N25, 39 under X8 (11.2%); identical runs of 58, 42, 20 and 14 tokens. Sibling pairs: 17, 13 and 13 X8 fingerprints; runs of 41, 32 and 32 tokens. Previous maximum in the audit: 3 under N25, 13 under X8, a 16-token run. | Our developer and test scripts contain five separately written helpers that write a PNG file. The one in the Alpine probe script follows the same steps as a helper in a SAT-Practice build script, with the same local names and loop style, for 58 consecutive tokens at its longest. What is shared is the fixed content of the file format (the signature bytes, the header layout, the chunk order and names) and the standard checksum table loop, which has one usual form; I recall the format specification's own sample code using these loop variable names, but could not check that, since nothing may be fetched. Our five helpers also differ from each other and from the reference: only one builds a checksum table, two compute the checksum bit by bit, one calls the runtime's built-in checksum, one writes none, and the chunk framing is laid out differently in each. Four of the five nonetheless end in the same final expression as each other, which suggests that the form is conventional. These files are tooling in the extended scope: nothing of the routine is in `app/src`, and the checksum constant does not occur in the unpacked release bundle. The size of the match is nonetheless at the level my sensitivity check gave for a spliced passage, and the reference file (2026-11-29) is older than ours (2026-12-17 to 2026-12-20). The text cannot show whether ours was written independently. If the owner wants the question closed, a clean-room agent can replace the five helpers with one written from the format specification alone; no reference detail is needed for that. |
| F-09 | should-review | Explanatory sentence overlap | `app/src/text/catalogue.ts:494` (second sentence), `:173`, `:238`, `:584`; the same closing words at `:204` and `:329` | SAT-Practice `src/ui/directions.ts:16`; SetExam `bluebook-exam-finalization.js:56` and `unscheduled-break-enhancement.js:15` | Shared word runs of 7, 7 and 5 words. Previous maximum in the audit: 4 words. 0 shared comment lines. | Three sentences of interface text overlap with sentences in two projects: the help sentence about the option eliminator, the completion message that answers are saved, and the sentence that the clock keeps running during an unscheduled break. Each is a short, plain statement of fact and may well be independent, and none of the phrases is in the discovery notes. They are sentences, not control labels, so constraint 7 does not obviously cover them. A clean-room agent can settle it by rewording the clause in each named string in the catalogue's own voice, without sight of any reference. I supply no wording. |
| F-10 | note | Functional labels; common upstream source | `app/src/text/catalogue.ts`, the lines in the label table of this supplement | The locations in that table | 17, 21, 10 and 10 labels of two words or more coincide with SAT-Practice, SetExam, SAT-test-simulator and openboard, as whole strings or inside longer ones; the longest is 3 words | Extends F-02 to the four projects. The coinciding strings are names of controls and states, most of them the names the real exam software uses, and 'Mark for Review' is in six of the seven projects. Constraint 7 treats labels that operate the program as method of operation. Nothing to change unless the owner wants different labels. |
| F-11 | note | Descriptive identifier, key and token-name overlap | `app/src/contracts/session.ts:31`; `app/src/screens/frame/timer-model.ts:4`; `app/src/screens/frame/model.ts:66`; `app/src/engine/validation.ts:79`; `app/src/screens/home/Home.css:30` | SAT-Practice `src/types.ts:120` and `src/logic/timer.ts:10`; openboard `public/style.css:2653`; the other names as listed under names | 15, 8, 8 and 1 shared declared compound names (4.0%, 2.6%, 1.6% and 0.2% of theirs); Jaccard 0.04% to 0.67%; the four share 2 to 12 with each other. 1 shared custom-property name of their 143. 2 shared compound data keys. | Extends F-05. Two-word names such as `timerHidden`, `remainingSeconds`, `formatClock`, `WARNING_SECONDS`, `isAnswered` and `lineReader`, and the token name `--radius-pill`, coincide. Each plainly describes what it holds, several recur across unrelated projects, and the code under the ones I opened is different. Nothing to change. |
| F-12 | note | Ornament and colour (ruling R2) | `app/src/styles/tokens.ts:18-24`, `:44`, `:51`, `:52`, `:62` | SetExam: one multicolour rule in one of its override sheets; neutral greys across its sheets | 0 of 5 separator colours shared; 5 colours against 3; different period and dash lengths. 6 neutral greys and white shared of our 73 colour values. | One reference does have a multicolour dashed rule, which corrects the statement in the main report. Ours differs from it in the number of colours, every value, the order, the period and the dash lengths. Two of our hues fall in the same broad families as two of theirs. The shared greys style different things on the two sides. Nothing to change on this evidence; how ours compares with the original is for C0.2. |
| F-13 | note | Standard licence text (common source) | The five MIT notices named in F-06 | openboard `LICENSE` | 45 or 46 of that file's 47 X8 fingerprints with each of the five | Extends F-06. The standard MIT permission text again. Licence texts are excluded on both sides. Not app code; nothing to change. |
| F-14 | note | Reference licensing and content facts | none | SAT-Practice, SetExam and SAT-test-simulator (no licence anywhere); openboard `LICENSE`; SAT-test-simulator's folder of 89 PDF files and its item bank | 1 of 4 references has a licence file; 2 of 7 over the whole audit | Extends F-07. Only openboard grants a licence. The other three grant none, so any resemblance to them could not rest on a licence; none was found in the app's code. SAT-test-simulator also carries a folder of PDF files labelled as real exams (about 1.8 GB) and an item bank of 6.3 MB. I hashed the PDFs and did not open them, and I tokenised the bank only to compare it: nothing of ours matches it literally. Recorded so the owner knows what the checkout contains. |

Counts by class for the supplement: file-format routine in developer tooling 1; explanatory sentence overlap 1; functional labels 1; descriptive identifier overlap 1; ornament and colour 1; standard licence text 1; reference licensing and content facts 1.

No new finding is blocking. F-08 and F-09 need a decision from the owner.

### Supplement: acceptance criteria

- [x] Each of the four projects is listed with its commit and its licence file or the absence of one (Supplement: references).
- [x] The same parameters were used, and each project has its overall percentage and top ten pairs (Supplement: fingerprint results).
- [x] Every pair above the threshold has a verdict with reasons (850 pairs; Supplement: pairs above the threshold). How far each verdict rests on reading and how far on rule is stated there.
- [x] Identifier and file-name overlap, structure for the five most similar pairs, data schemas, and strings and comments are given for each project.
- [x] Byte-identical and perceptual asset results are stated (Supplement: assets).
- [x] New findings are classified and numbered after F-07. There is no blocking finding to file.
- [x] The branch diff is confined to `audits/`: this file only.
- [x] Exclusions are listed (Supplement: exclusions).
- [x] The checksums before and after are identical, and no reference code was executed and nothing was fetched.

### Supplement: what I could not do

- **Tell how the PNG helper match arose** (F-08). The comparison shows what is shared, not who wrote what from where. I also could not confirm my recollection of the format specification's sample code, because nothing may be fetched.
- **Read every matched run singly.** There are 9,429 of them. What I read and what was assigned by rule is stated above.
- **Open the PDF files** in SAT-test-simulator. They were hashed only. If any of our content resembled their text, this audit would not see it; the content audit is a separate task.
- **Compare two files named as pictures** that hold text and do not decode as images. They were hash-checked.
- **Compare fonts or glyphs.** None of the four ships a font file.
- **Compare images for SAT-Practice and openboard.** They ship none.
- **Compare Python identifiers**, and identifiers in scripts written inline in HTML pages, in the names measure. The fingerprint and string checks did cover those files.
- **See the projects' history.** The checkouts are shallow, so each project's earlier commits were not available and were not fetched.
- **Check out the branch by name.** The local branch `audit/100-fable` is held by another worktree on this machine, so I worked on a detached checkout of `origin/audit/100-fable` and pushed the commit to the branch from there. The other worktree's local branch is one commit behind the remote.
- I did not read the other auditor's report.
