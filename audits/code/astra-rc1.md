# C0.1 · Astra's independent code comparison · #100

**rc-1 · b06755f29361850a8ab27b9c5cc7943c43bd2cab** · ROOM-DIRTY-AUDIT · ENV-REVIEW

Across seven projects I found **0 blocking, 1 should-review and 7 notes**. A100-04 flags an identical short path in a downward chevron for owner review. Three other icon pairs passed the perceptual screen with different geometry. No complete asset was byte-identical. I found no concerning code pair or extended shared passage. The owner decides legal significance. These measurements cannot establish provenance.

## Release identity and reference inventory

I read #100 including the ADR 0002 scope change and checked the release record at `64e7c1a:release/CANDIDATE.md`. I ran the tag lookup and SHA-256 checks before inspection and again after it. The two sets are identical and match the record. The files under `/home/june/.cache/apcy-rc1/` were only hashed. This comparison uses the tagged source, with no need to open or unpack either binary. I never built, installed or executed reference code. All analysis scripts and intermediate data stayed in private scratch space outside the repository.

| Check | Before | After |
|---|---|---|
| `rc-1^{commit}` | `b06755f29361850a8ab27b9c5cc7943c43bd2cab` | `b06755f29361850a8ab27b9c5cc7943c43bd2cab` |
| `release.zip` | `f0569ace313b5e506076a1fc798953e723f79ca904cca6b1ed24740fc035adcf` | `f0569ace313b5e506076a1fc798953e723f79ca904cca6b1ed24740fc035adcf` |
| `Practice_Exam-release-x86_64.AppImage` | `8317d72b28071d624b8ff9ac6ff52064fafc00d087bdc92cb2ffa692df6dd74f` | `8317d72b28071d624b8ff9ac6ff52064fafc00d087bdc92cb2ffa692df6dd74f` |

All reference paths resolve under `/tmp/claude-1000/-home-june-ap-cy/d4bdb68c-0949-4167-9f7b-754db5d2e322/scratchpad/`. Discovery pointers were `discovery-bluebook-ui.md:37–41` and `discovery-bluebook-flow.md:110,152`. I used the three checkouts specified for #100, verified HEADs and checked tracked reference bytes against their Git blob IDs.

| ID | Checkout | Commit | Licence evidence |
|---|---|---|---|
| C | `clones/cyanbook/` | `285d22e16fcf808e5c39b0e325ef26c00796a80a` | MIT in `LICENSE` and `package.json:45` |
| D | `clones/digital-sat-simulator/` | `1209b7f751e1086b7883f360616deab68c1e59f2` | No licence file. `package.json:15` declares ISC, while `README.md:136–138` says MIT. Left unresolved. |
| S | `clones/Digital-SAT-simulator-client/` | `5d8e07c5059c4ff8744cbb8a5ae8c78803291bb7` | No licence file or licence declaration in `package.json` or `README.md`. |

## Corpus and method

I compared all tracked source, configuration and markup in `app/src/` and `app/src-tauri/` plus `app/index.html`. The 289 files comprise 137 TS, 59 TSX, 41 CSS, 39 SVG including `app/src/assets/own/app-icon.svg:1`, seven Rust, three JSON including `app/src-tauri/capabilities/main.json:1`, two TOML and one HTML. Tests, development galleries and authored token definitions count. Reference scope includes JS, JSX, TS, TSX, CSS, HTML, JSON, mocks, development configs and D's JSX in `testcode.txt`. Raster and icon binaries enter the asset comparison separately. I read the canonical exam schemas for the data comparison only.

Exclusions applied before scoring

- All trees exclude dependencies, `node_modules/`, build outputs including `target/`, `gen/`, `generated/`, `icons/`, generated bindings, lockfiles including `Cargo.lock`, `package-lock.json` and `yarn.lock`, Git and editor metadata, ignore files, CI workflows, prose documentation and licence texts. Dotfile formatting preferences and `.vscode/` are outside app source.
- Candidate excludes `app/src/shell/hooks/keymap.generated.ts`, `app/src/styles/{tokens,fonts}.css` and the whole `app/src/assets/fonts/` tree. Its README and manifest record OFL-1.1 for Roboto, Roboto Mono, Noto Serif and Noto Sans Math, with an OFL file per family. `generated.test.ts` is an authored test.
- C excludes the four outputs in `public/schemas/` identified by `scripts/createJSONSchemas.ts:12–22` and isolates probable shadcn scaffolding in `src/components/ui/` and `src/lib/utils.ts` based on `components.json`. A separate check of those 12 files yielded one shared exact fingerprint, in list markup, and a maximum normalized Dice of 12.121% for a repeated property list (`app/src/screens/more/licences.ts:9` versus `src/components/ui/button.tsx:28`). The mixed global stylesheet stays in scope. D has no additional excluded generated source. S excludes five `public/font/` faces, `public/mockServiceWorker.js` and `src/vite-env.d.ts`.

### Winnowing

A common lexical scanner drops whitespace and line, block and XML comments, treats quoted and template strings as single tokens, separates ASCII names and numbers, and keeps punctuation, operators and programming keywords. It masks other names, numbers and strings by category, including tag names, CSS words and JSON keys. A second pass preserves spelling, case, quote marks and literal values. This is a lexical screen. Embedded template expressions and language-specific syntax can evade or inflate matches.

Each file uses **10-token grams, window 6**, BLAKE2b with eight output bytes on NUL-joined UTF-8 tokens, selecting the rightmost bytewise minimum per window. One short window is allowed. Scores use distinct selected hashes within each file, with no cross-file grams. Four short candidate files (`app/src-tauri/tauri.dev.conf.json`, `app/src/screens/{interim,window}/index.ts`, `app/src/styles.d.ts`) and D's comment-only `tailwind.config.js` yield no grams. Direct comparison found no identical complete token stream for these files.

Dice percentage is 200 times the intersection size divided by the sum of set sizes. Project sets are unions across files. Coverage is the percentage of our distinct fingerprints present anywhere in the project. The manual review threshold is **at least 15% normalized Dice**, regardless of match count. I also reviewed every top-ten pair, pairs with at least eight shared fingerprints and at least 8% Dice, and the longest contiguous exact runs. Scores rank by unrounded Dice, then descending shared count and ascending paths. Each line is the first start of a shared normalized fingerprint in that file. The two first starts can refer to different grams.

| Project | Files | Shared / reference normalized | Overall Dice | Our coverage | Shared / reference exact | Exact Dice | Pairs ≥15% |
|---|---:|---:|---:|---:|---:|---:|---:|
| C | 15 | 122 / 564 | 0.659% | 0.334% | 2 / 1,173 | 0.005% | 0 |
| D | 17 | 624 / 3,062 | 3.156% | 1.711% | 31 / 5,000 | 0.077% | 2 |
| S | 67 | 686 / 3,161 | 3.461% | 1.881% | 31 / 6,895 | 0.075% | 16 |

Our denominators are 36,476 normalized and 75,905 exact fingerprints. All 18 threshold pairs are below. The last S row is the additional 8% review. Exact counts use independent winnowing. All Tauri files together share **zero exact fingerprints** with any clone. The high Tauri scores come from JSON syntax.

### C · cyanbook

| Rank | Candidate | Reference | Dice | Shared normalized / exact | Manual verdict and reason |
|---:|---|---|---:|---:|---|
| 1 | `app/src/screens/navigator/ReviewPage.tsx:2` | `scripts/createJSONSchemas.ts:3` | 10.345% | 6 / 0 | **generic idiom** — Named imports precede a review screen here and schema export there. |
| 2 | `app/src/components/Segmented.css:5` | `src/app/globals.css:12` | 9.929% | 14 / 0 | **generic idiom** — Joined radio states and focus rules versus global helpers and theme variables. Shared declaration syntax. |
| 3 | `app/src/screens/frame/Timer.css:7` | `src/app/globals.css:11` | 9.886% | 13 / 1 | **generic idiom** — Timer states and warning placement versus a general layout helper. One exact flex declaration sequence. |
| 4 | `app/src/components/Pill.css:5` | `src/app/globals.css:12` | 9.778% | 11 / 0 | **generic idiom** — Button variants and pressed states versus global sizing variables. Shared variable references. |
| 5 | `app/src/content/strict-json.test.ts:1` | `scripts/createJSONSchemas.ts:3` | 9.756% | 4 / 0 | **generic idiom** — Imports precede duplicate-key tests versus schema generation. |
| 6 | `app/src/screens/frame/EarlyEndDialog.tsx:1` | `scripts/createJSONSchemas.ts:1` | 9.756% | 4 / 0 | **generic idiom** — Imports precede a confirmation dialog versus schema generation. |
| 7 | `app/src-tauri/tauri.conf.json:3` | `package.json:2` | 9.524% | 2 / 0 | **generic idiom** — Window configuration and package metadata share object punctuation. |
| 8 | `app/src/components/ResponseEditor.css:2` | `src/app/globals.css:11` | 9.346% | 10 / 1 | **generic idiom** — Editor status and input regions versus a general column helper. One exact flex sequence. |
| 9 | `app/src/components/EditorToolbar.css:5` | `src/app/globals.css:12` | 8.911% | 9 / 0 | **generic idiom** — Scrolling tool row and button states versus global custom properties. |
| 10 | `app/src/shell/annotations.test.ts:2` | `scripts/createJSONSchemas.ts:1` | 8.485% | 7 / 0 | **generic idiom** — Imports precede selection tests versus schema generation. |

### D · digital-sat-simulator

| Rank | Candidate | Reference | Dice | Shared normalized / exact | Manual verdict and reason |
|---:|---|---|---:|---:|---|
| 1 | `app/index.html:1` | `index.html:1` | 31.034% | 9 / 2 | **generic idiom** — Document prologue, metadata and mount element. Local catalogue and scripts differ from module startup. |
| 2 | `app/src-tauri/tauri.conf.json:3` | `package.json:3` | 15.873% | 5 / 0 | **generic idiom** — Repeated JSON entries. Window and build settings serve different purposes from package metadata. |
| 3 | `app/src/assets/own/app-icon.svg:1` | `index.html:4` | 14.545% | 4 / 0 | **independent** — SVG geometry and HTML metadata share quoted attribute syntax. |
| 4 | `app/src/assets/own/artwork/completion-illustration.svg:3` | `index.html:4` | 14.286% | 4 / 0 | **independent** — Illustration elements and head elements share attribute syntax only. |
| 5 | `app/src/assets/own/artwork/completion-motif.svg:3` | `index.html:4` | 10.000% | 3 / 0 | **independent** — Vector elements and head elements share attribute syntax only. |
| 6 | `app/src/styles/base.css:3` | `src/index.css:17` | 9.009% | 5 / 1 | **generic idiom** — Universal box sizing reset. Remaining rules cover controls here and page sizing there. |
| 7 | `app/src/assets/own/more.svg:2` | `index.html:4` | 8.889% | 2 / 0 | **independent** — Vector attributes align with unrelated document attributes. |
| 8 | `app/src/assets/own/grip.svg:2` | `index.html:4` | 8.000% | 2 / 0 | **independent** — Divider artwork and document metadata share tag punctuation. |
| 9 | `app/src/gallery/Gallery.tsx:1` | `testcode.txt:1` | 6.732% | 48 / 7 | **generic idiom** — JSX lists, nested containers, table endings and imports in a control gallery versus an exam app. |
| 10 | `app/index.html:2` | `src/components/CustomTestBuilder.jsx:48` | 5.769% | 6 / 0 | **independent** — Document tags and JSX controls match after erasing names. |

### S · Digital-SAT-simulator-client

| Rank | Candidate | Reference | Dice | Shared normalized / exact | Manual verdict and reason |
|---:|---|---|---:|---:|---|
| 1 | `app/src/text/gallery.ts:5` | `src/pages/Urls.ts:1` | 100.000% | 3 / 0 | **generic idiom** — Repeated string properties. A 545-token gallery catalogue and a 31-token route map each collapse to three fingerprints. |
| 2 | `app/src/text/editor-lab.ts:5` | `src/pages/Urls.ts:1` | 85.714% | 3 / 0 | **generic idiom** — An editor test catalogue and route map have three repeated object patterns in common. |
| 3 | `app/index.html:1` | `index.html:1` | 33.333% | 8 / 2 | **generic idiom** — Document prologue and root element. Different metadata and script loading. |
| 4 | `app/src/text/block-gallery.ts:5` | `src/pages/Urls.ts:1` | 21.429% | 3 / 0 | **generic idiom** — Gallery strings and routing constants use repeated string properties. |
| 5 | `app/src/gallery.tsx:4` | `mocks/index.ts:1` | 20.000% | 2 / 0 | **generic idiom** — Two named imports. Gallery rendering versus mock initialization. |
| 6 | `app/src/text/gallery.ts:5` | `mocks/mockDB/users.ts:2` | 19.048% | 2 / 0 | **independent** — Catalogue entries and mock user fields share key/value syntax. |
| 7 | `app/src-tauri/tauri.conf.json:3` | `package.json:2` | 18.182% | 4 / 0 | **generic idiom** — Window settings and package metadata share JSON scaffolding. |
| 8 | `app/src/gallery.tsx:1` | `.storybook/preview.tsx:2` | 18.182% | 4 / 0 | **generic idiom** — Style and component imports. Preact gallery mount versus Storybook providers. |
| 9 | `app/src/text/editor-lab.ts:5` | `mocks/mockDB/users.ts:2` | 18.182% | 2 / 0 | **independent** — Editor strings and mock user fields share key/value syntax. |
| 10 | `app/src/gallery/blocks.tsx:4` | `mocks/index.ts:1` | 17.391% | 2 / 0 | **generic idiom** — Named imports. Content gallery mount versus mock initialization. |
| 11 | `app/src/text/catalogue.ts:3` | `src/pages/Urls.ts:1` | 17.143% | 3 / 0 | **generic idiom** — Exam UI catalogue and route constants share a repeated object pattern. |
| 12 | `app/src/gallery/blocks.tsx:1` | `.storybook/preview.tsx:2` | 17.021% | 4 / 0 | **generic idiom** — Imports precede a block gallery versus Storybook providers. |
| 13 | `app/src/screens/more/licences.ts:11` | `tailwind.config.js:18` | 16.216% | 3 / 0 | **generic idiom** — Package-to-notice lookup and theme configuration share quoted keys and values. |
| 14 | `app/src/text/gallery.ts:5` | `tailwind.config.js:9` | 16.000% | 2 / 0 | **independent** — Gallery text and theme entries share property syntax. |
| 15 | `app/src/assets/own/more.svg:2` | `src/components/Loading.tsx:13` | 15.385% | 2 / 0 | **independent** — Vector elements and a loading image share quoted attribute syntax. |
| 16 | `app/src/text/editor-lab.ts:5` | `tailwind.config.js:9` | 15.385% | 2 / 0 | **independent** — Editor labels and theme entries share property syntax. |
| 104 | `app/src/components/ExportButton.tsx:1` | `src/pages/home.tsx:1` | 8.531% | 9 / 0 | **generic idiom** — Imports and JSX properties. An export confirmation hook and a role-dependent home page diverge. |

## Structure

The five highest scores across projects are S1, S2, S3, D1 and S4. Three compare text objects with a routing object. None shares an exact fingerprint. The two HTML pairs use a conventional head and mount point. `app/index.html:5–13` links local CSS, then loads catalogue and application scripts. D `index.html:7–15` has a page-level style block and a module entry. S `index.html:6–19` includes site metadata and a module entry. Neither shares the candidate's script sequence. Because those five pairs include no actual component or CSS files, I separately ranked TSX under our `components/` and `screens/` against JSX/TSX under reference `src/components/` or `src/app/`, and CSS against CSS.

### Five highest component pairs

| Candidate | Reference | Dice | Structural comparison |
|---|---|---:|---|
| `app/src/screens/navigator/ReviewPage.tsx:2,18–33` | S `src/components/Simulator.tsx:7–47` | 8.750% | Our focused heading, legend and grid use a derived model and callback. The other component coordinates module-level screens and navigation. Shared imports and props. |
| `app/src/screens/frame/SectionIntro.tsx:2,16–24` | S `src/components/Layout.Header.tsx:1–38` | 7.752% | A directions renderer with a start action versus an account navigation header. Shared imports and nested element attributes. |
| `app/src/screens/results/Summary.tsx:25–47,120` | S `src/components/ReviewTable.Popup.tsx:9–15,107–147` | 7.583% | Grouped score tables with expandable rows versus individual answer review in a popup. Table boundaries and hook syntax recur. |
| `app/src/components/Disclosure.tsx:2,10–15` | S `src/components/Loading.tsx:1–13` | 7.273% | Controlled button with an icon versus a loading indicator driven by shared state. Both hits are imports. |
| `app/src/components/Disclosure.tsx:1–15` | S `src/components/Layout.Header.tsx:1–38` | 7.229% | A reusable toggle versus a route-aware header. All three hits are imports. |

The strongest C component pair (`app/src/components/Popover.tsx:1–14` and `src/app/layout.tsx:5–6,64–83`, 5.594%) only aligns imports before a positioned control and a document wrapper. D's best (`app/src/screens/completion/Completion.tsx:33–76` and `src/components/DrillResults.jsx:4–113`, 5.333%) has generic JSX nesting. Our save/retry view and its performance analysis use different state and child components.

### Five highest stylesheet pairs

All five are against C `src/app/globals.css:11–25,47–88`, a global utility and theme file. C2, C3, C4, C8 and C9 above give exact scores and verdicts. The following checks compare rule grouping and state behavior.

| Candidate | Candidate structure | Shared structure |
|---|---|---|
| `app/src/components/Segmented.css:5–35` | Radio group, checked variants, focus and forced-color rules | Declarations and custom-property references, no matching state sequence |
| `app/src/screens/frame/Timer.css:7–35` | Timer, hidden mode, positioned warning and live region | Flex column and centering, no corresponding warning hierarchy |
| `app/src/components/Pill.css:5–44` | Size variants, then appearance, interaction and disabled rules | Variable-based dimensions, no corresponding variant matrix |
| `app/src/components/ResponseEditor.css:2–21` | Column, save status, editable box and picker | Flex column, no matching status selectors |
| `app/src/components/EditorToolbar.css:5–24` | Scroll row, tool dimensions, active and disabled states | Dimension declarations, no matching control rules |

D's best CSS pair is D6. `app/src/styles/base.css:3–14` layers reset rules and token-based defaults. D `src/index.css:17–37` couples a reset with viewport and calculator styles. S `src/styles/global.css:1–36` primarily defines font faces and body defaults, with zero shared normalized CSS-to-CSS fingerprints. I excluded generated candidate font declarations as specified.

## Names, text and contiguous runs

The scanner collected 4,921 distinct candidate identifier-like tokens outside comments and quoted strings, case-sensitive, excluding its language keywords. These are lexical counts, including markup and CSS names. To reduce generic terms I counted compounds containing a lowercase-to-uppercase boundary or an underscore between letters, then searched those for exam, question, answer, review, eliminat, time (excluding timeout) or second, ignoring case. I inspected the shared compounds for unusual names. File comparisons use case-folded basenames.

| Project | Shared / reference names | Shared compounds | Exam-related compounds | Common source basenames |
|---|---:|---:|---:|---|
| C | 118 / 235 | 5 | 0 | `index.ts` |
| D | 327 / 862 | 50 | 5 | `index.html`, `index.css` |
| S | 284 / 767 | 50 | 8 | `index.html`, `index.ts`, `main.tsx`, `Review.tsx` |

The residual names describe timers, question IDs, answer status, elimination and review. For example, `app/src/engine/commands.ts:49` handles an elimination command while D `src/components/TestEngine.jsx:149,414` uses a state setter. `app/src/text/catalogue.ts:82` names a label while S `src/components/Simulator.Question.Toolbox.tsx:19` manages tool state. Removing index and main leaves one common source basename. `app/src/screens/results/Review.tsx:211` and S `src/pages/review.tsx:49` share eight masked fingerprints and zero exact ones. The former takes review data and filters as inputs, the latter is a page entry. Three asset stems coincide with S after dropping extensions (clock, exit and unanswered). None coincides with C or D.

- I expanded matching contiguous ten-token seeds without winnowing, retaining names and literals. The longest sequences were **13** tokens for C (`app/src/shell/root.tsx:273` versus `src/hooks/useScreenshot.ts:13`, nullable hook initialization), **19** for D (`app/src/styles/base.css:3` versus `src/index.css:17`, box sizing reset), and **16** for S (including `app/src/render/Blocks.tsx:100` versus `src/components/Home.Teacher.StudentTable.tsx:169`, closing table markup). Masked runs reached 47, 50 and 47 tokens respectively, from property lists, repeated boolean hooks and imports or property lists.
- Exact quoted contents of at least 12 characters gave 1, 3 and 0 shared values respectively, all dependency paths, standard metadata or color syntax. No identical comment of at least 14 characters including delimiters. Within comments there were zero common five-word sequences. Within strings there were 0, 1 and 2, limited to viewport syntax and mathematical terminology (`app/src/text/symbols.ts:62` and S `mocks/mockDB/exams.ts:2505`). These word scans lowercase ASCII alphabetic runs of at least two letters.
- A separate eight-word scan across raw files, including JSX and comments, found 0, 8 and 4 distinct shared windows respectively. All matched the two HTML entry points. To catch shorter JSX labels I also checked complete candidate strings of at least three words and 12 normalized characters against raw reference files after lowercasing and replacing nonletters with spaces. The 0, 5 and 8 hits include markup, placeholder names, standard terms and the short wording in A100-02. No extended shared instructions surfaced.

## Exam and session data

`app/src/content/types.ts:1–19` separates questions and answers. `schemas/exam-package-questions.schema.json:7–47,66–90` defines two sections, keyed stimuli, block-based stems, four lettered options, sources and scored parts. `schemas/exam-package.schema.json:7–31,44–61,81–92` separates keys, explanations, alignment and scoring. `app/src/contracts/session.ts:10–47,61–86` defines a versioned phase and saved attempt, per-section clocks, per-question selection/elimination/marking, annotations, response documents and break state. These comparisons concern field grouping and persistence. No equivalent full package or snapshot emerged.

| Reference | Question and answer structure | State comparison |
|---|---|---|
| C `src/lib/schema/MCQ.ts:3–41`, `FRQ.ts:4–31`, `src/app/page.tsx:1–7` | Separate test types with string prompts and optional passages. Correctness is attached to choices. | No corresponding persisted exam session located in the checkout. The page is a stub. |
| D `src/components/TestEngine.jsx:139–166,446–455,517–529` | Question objects combine options, correctness, explanation and classification. | A flat progress object records adaptive stages, answers, marks and elapsed times. Ours nests timers by section and also saves typed responses. |
| S `src/service/apis/exam.type.ts:7–45`, `src/components/Simulator.atoms.ts:3–40` | A flat API record carries four nullable choice fields and the key. User results are separate records. | Review indices, elimination lists, timer and position are separate atoms. The candidate serializes one attempt with question records and a phase. |

## Assets

I compared SHA-256 of all 39 candidate SVG files to every reference image file and additionally to decoded embedded images. For perceptual comparison I rasterized static SVG data with librsvg at 128 × 128 and decoded image frames with Pillow. I used 32 × 32 Lanczos samples, an 8 × 8 low-frequency cosine transform, dropped the DC coefficient and compared the remaining 63 coefficients to their median after rounding to five decimals. A hit requires **Hamming distance ≤8 of 63** on either grayscale or a nonopaque alpha mask. Grayscale uses white backing, switching to black for near-white output. All GIF frames and available ICO sizes count. No scripts or external assets were invoked.

| Reference | Image files and additional payloads | SHA-256 hits | Grayscale pairs / nearest | Alpha pairs / nearest | Threshold hits |
|---|---|---:|---|---|---:|
| C | No image assets in scope | 0 | 0 / n.a. | 0 / n.a. | 0 |
| D | `assets/icon.ico`, one size | 0 | 39 / 24 | 39 / 20 | 0 |
| S | 22 under `public/image/` plus 27 PNG and 8 static SVG occurrences in `mocks/mockDB/exams.ts`, 99 frames including animation | 0 | 3,861 / 12 | 2,808 / 10 | 0 |

The closest grayscale match is A100-03. The alpha minimum is a tie between `app/src/assets/own/chevron-left.svg:2` and `chevron-right.svg:2` against S `public/image/arrow-updown.png`. The app icon was included in both comparisons. Perceptual hashes can miss crops, rotations or changes in contrast. Full screen appearance belongs to C0.2.

## Findings for consolidation

| ID | Severity | Class | Our location | Reference location | Measurement | Sanitized description |
|---|---|---|---|---|---|---|
| A100-01 | note | Generic code idiom | `app/src/text/gallery.ts:5–6` | S `src/pages/Urls.ts:1–2` | 100% masked Dice, 3 shared, 0 exact | Repeated string fields collapse to the same small set. The development catalogue and routing object serve different functions. No product change indicated. |
| A100-02 | note | Operating labels and short prose | `app/src/text/catalogue.ts:81,106–107,156` | D `src/components/TestEngine.jsx:765`, `testcode.txt:381`, S `src/components/Simulator.Question.Toolbox.tsx:52`, `Simulator.Footer.Popup.tsx:90`, `Simulator.Review.tsx:6` | Four distinct phrases of 3–4 words, one common to both projects | Review controls, a review heading and a short break prompt coincide. The prompt occurs in a longer reference passage without a matching continuation. No extended prose flagged. |
| A100-03 | note | Icon similarity | `app/src/assets/own/clock.svg:2–5` | S `public/image/clock.png` | Different SHA-256, 12/63 bits on both measures | Same timekeeping subject. Closest grayscale result, outside the screening threshold. No asset change indicated. |

No blocking finding to file. No product edits, legal determination or replacement wording. The only repository change is `audits/code/astra-rc1.md`.

## Supplement: four further projects

**Coverage resolved.** The first pass covered the three supplied checkouts. This supplement covers the other four named in the discovery notes, completing all seven. I verified each HEAD and origin and compared every tracked file with its Git blob ID. Paths below are relative to the same scratchpad as above. I read the reference source as data and never fetched, installed, built or ran reference code.

| ID | Checkout | GitHub owner | Commit | Licence evidence |
|---|---|---|---|---|
| P | `clones/SAT-Practice/` | Jet55344 | `a867ca3908c2f686e9c3a699f73ee0473a871cfe` | No licence file or declaration in `package.json` or `README.md`. |
| E | `clones/SetExam/` | pyraxxz | `8b6d938cd0334924a110d1e1a3cc6758c0d7d4d9` | No licence file or declaration in `README.md`. No package manifest. |
| T | `clones/SAT-test-simulator/` | realDawuyy-o | `10eab99040622da66c8f359ef7e48e9a04a55b1e` | No licence file or declaration in `package.json` or `BUILD_INSTRUCTIONS.md`. |
| O | `clones/openboard/` | SohamXYZDev | `891888156367362ef1bd78ea03464253787bf3ac` | MIT in `LICENSE`, `package.json:31` and `README.md:186–188`. See also the content policy at `README.md:165–176`. |

### Scope and fingerprint totals

I reapplied the original scanner, normalization, independent exact pass, 10-token grams, window of six, tie rules and thresholds. The same 289 candidate files yielded 36,476 normalized and 75,905 exact fingerprints again. I retained the original exclusions and separated binary assets from source.

- P retains tests, JSON banks and the authored icon generator as text. Excluded `README.md` and `package-lock.json`.
- E retains tests, `styles-tokens.css`, data scripts, the manifest and the service worker. Excluded 21 Markdown files, 21 workflows and `.gitignore`. Two raster images enter only the asset check.
- T includes the Python shell and tools, build scripts and spec, theme data, question banks including the extensionless `Past Exams Bank/2025.11  int A/questions`, and `requirements.txt`. Excluded `.gitignore`, three Markdown files, `package-lock.json`, `src/vite-env.d.ts`, two cached bytecode files, four backup files, `icons/Save.png`, 89 PDF documents, five videos and two audio tracks. Seventeen other raster or ICO files enter the image check. I isolated 19 generated snapshots under `saved_tests/`, `ongoing_tests/` and `test_history/`. They share five normalized and zero exact fingerprints in aggregate, with a maximum pair score of 12.903% for JSON syntax. Their embedded images enter the asset check. Of 274 primary files, 128 have fewer than ten tokens. No candidate short stream matches one, masked or exact.
- O retains all four HTML files including inline styles, both scripts, the stylesheet and package manifest. Excluded `.gitignore`, `LICENSE`, `README.md` and `package-lock.json`.

| Project | Files | Shared / reference normalized | Overall Dice | Our coverage | Shared / reference exact | Exact Dice | Pairs ≥15% | Additional ≥8% with ≥8 shared |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| P | 48 | 2,080 / 8,908 | 9.166% | 5.702% | 121 / 16,270 | 0.263% | 20 | 96 |
| E | 117 | 1,856 / 10,624 | 7.881% | 5.088% | 154 / 26,959 | 0.299% | 108 | 216 |
| T | 274 | 1,331 / 10,830 | 5.627% | 3.649% | 47 / 58,154 | 0.070% | 400 | 7 |
| O | 8 | 1,210 / 7,263 | 5.533% | 3.317% | 152 / 18,038 | 0.324% | 2 | 41 |

All **530** new threshold pairs have manual verdicts below. Of these, 453 have an SVG reference. The matrix gives each such pair's score and verdict, including the ones repeated in the top tens. No Tauri file shared an exact fingerprint with these checkouts.

I also reviewed the 360 additional pairs in the last column. P contributes 78 Vitest pairs and 18 CSS pairs. E contributes six test pairs, one HTML smoke harness and 209 CSS pairs. T contributes seven JSX pairs. O contributes 12 stylesheet pairs and 29 against inline styles. I found test framework calls, document boilerplate, component lifecycle and layout declarations. None had a distinctive shared implementation. The exact rankings and contiguous runs below check the effect of masking.

### P · SAT-Practice

| Rank | Candidate | Reference | Dice | Shared normalized / exact | Manual verdict and reason |
|---:|---|---|---:|---:|---|
| 1 | `app/src-tauri/tauri.conf.json:19` | `tsconfig.json:3` | 38.462% | 10 / 0 | **generic idiom** — Window options and compiler flags use repeated string and boolean fields in nested objects. |
| 2 | `app/src-tauri/tauri.conf.json:3` | `package.json:2` | 28.000% | 7 / 0 | **generic idiom** — Product and build settings versus package metadata. Quoted keys, strings and nested objects. |
| 3 | `app/src/content/strict-json.test.ts:1` | `tests/answers.test.ts:1` | 27.586% | 16 / 2 | **generic idiom** — Duplicate-key cases versus numeric answers. Vitest import and null matcher. |
| 4 | `app/src/content/strict-json.test.ts:1` | `tests/expr.test.ts:1` | 26.263% | 13 / 0 | **generic idiom** — Invalid JSON cases versus expression evaluation. Imports and nested assertions. |
| 5 | `app/src/screens/results/Results.css:5` | `src/styles.css:23` | 24.502% | 160 / 30 | **generic idiom** — Summary tables and filters versus site-wide controls and review styles. Flex, grid and table declarations. |
| 6 | `app/src/text/lint-rule.test.ts:1` | `tests/expr.test.ts:1` | 24.074% | 13 / 0 | **generic idiom** — Visible-text lint fixtures versus calculator operations. Nested test and assertion calls. |
| 7 | `app/src/gallery/gallery.css:3` | `src/styles.css:23` | 22.822% | 131 / 14 | **generic idiom** — Component gallery versus app-wide layout. Shared spacing and alignment patterns. |
| 8 | `app/src/text/lint-rule.test.ts:1` | `tests/answers.test.ts:1` | 20.800% | 13 / 1 | **generic idiom** — Lint diagnostics versus answer parsing. Test imports and assertion scaffolding. |
| 9 | `app/src/components/reveal.test.ts:1` | `tests/timer.test.ts:1` | 20.541% | 19 / 1 | **generic idiom** — Scroll bounds versus clock formatting and expiry. Numeric fixtures in Vitest. |
| 10 | `app/src/assets/own/app-icon.svg:2` | `index.html:1` | 20.513% | 4 / 0 | **independent** — Source icon and HTML head share attribute syntax. |
| 11 | `app/src/content/strict-json.test.ts:1` | `tests/bank.test.ts:1` | 20.270% | 15 / 0 | **generic idiom** — Duplicate keys versus bank integrity. Repeated imports and test callbacks. |
| 12 | `app/src/components/reveal.test.ts:1` | `tests/scoring.test.ts:1` | 19.811% | 21 / 1 | **generic idiom** — Scroll offsets versus scaled scores. Fixture objects and Vitest calls. |
| 13 | `app/index.html:2` | `index.html:8` | 19.048% | 4 / 3 | **generic idiom** — Generic app mount and script tags. The reference uses a module entry. |
| 14 | `app/src/content/strict-json.test.ts:1` | `tests/timer.test.ts:1` | 17.886% | 11 / 1 | **generic idiom** — Parser edge cases versus countdown behavior. Common test harness. |
| 15 | `app/src/components/line-reader.test.ts:1` | `tests/answers.test.ts:1` | 16.575% | 15 / 1 | **generic idiom** — Reader geometry versus numeric answer equivalence. Imports and test setup. |
| 16 | `app/src/content/strict-json.test.ts:1` | `tests/routing.test.ts:1` | 16.216% | 6 / 1 | **generic idiom** — Key detection versus adaptive routing. Shared harness and call syntax. |
| 17 | `app/src/components/reveal.test.ts:1` | `tests/expr.test.ts:1` | 16.149% | 13 / 0 | **generic idiom** — Viewport calculations versus arithmetic expressions. Numeric arguments and assertions. |
| 18 | `app/src/screens/annotate/AnnotationSheet.css:8` | `src/styles.css:23` | 15.721% | 79 / 11 | **generic idiom** — Bottom annotation panel versus global controls. Positioned boxes and flex columns. |
| 19 | `app/src/screens/setup/model.test.ts:1` | `tests/timer.test.ts:1` | 15.000% | 18 / 1 | **generic idiom** — Timing preferences versus clock functions. Vitest setup and boolean assertions. |
| 20 | `app/src/assets/own/artwork/completion-illustration.svg:4` | `index.html:4` | 15.000% | 3 / 0 | **independent** — Completion artwork and head metadata share quoted attributes. |

### E · SetExam

| Rank | Candidate | Reference | Dice | Shared normalized / exact | Manual verdict and reason |
|---:|---|---|---:|---:|---|
| 1 | `app/src/assets/own/more.svg:2` | `favicon.svg:1` | 58.824% | 5 / 0 | **independent** — Menu dots versus a site icon. Repeated attributes with no shared path. |
| 2 | `app/src/assets/own/app-icon.svg:1` | `favicon.svg:1` | 51.852% | 7 / 0 | **independent** — Different icon geometry despite common root and shape attributes. |
| 3 | `app/src/assets/own/artwork/completion-illustration.svg:3` | `favicon.svg:1` | 50.000% | 7 / 0 | **independent** — Multi-element illustration versus site icon. Shape attributes collapse after masking. |
| 4 | `app/src/assets/own/grip.svg:2` | `favicon.svg:1` | 45.455% | 5 / 0 | **independent** — Divider grip versus site icon. Element and attribute names disappear. |
| 5 | `app/src/assets/own/artwork/completion-illustration.svg:3` | `assets/media/rainfall-chart.svg:1` | 44.737% | 17 / 0 | **independent** — Completion artwork versus a data chart. Group and shape attributes recur. |
| 6 | `app/src/assets/own/artwork/completion-motif.svg:3` | `assets/media/rainfall-chart.svg:1` | 40.000% | 16 / 0 | **independent** — Decorative motif versus a chart. Grouped elements and attribute syntax. |
| 7 | `app/src/assets/own/help.svg:2` | `assets/media/rainfall-chart.svg:1` | 39.437% | 14 / 0 | **independent** — Help icon versus chart labels and bars. Repeated SVG attributes. |
| 8 | `app/src/assets/own/battery.svg:2` | `assets/media/rainfall-chart.svg:1` | 38.889% | 14 / 0 | **independent** — Battery outline versus chart elements. Quoted dimensions and positions. |
| 9 | `app/src/assets/own/accessibility.svg:2` | `assets/media/rainfall-chart.svg:1` | 37.143% | 13 / 0 | **independent** — Accessibility symbol versus a chart. Shape attributes only. |
| 10 | `app/src/assets/own/cut.svg:2` | `assets/media/rainfall-chart.svg:1` | 37.143% | 13 / 0 | **independent** — Editing icon versus a chart. Element syntax only. |
| 23 | `app/index.html:1` | `index.html:1` | 33.333% | 13 / 3 | **generic idiom** — Standard document prologue and metadata. Multiple reference stylesheet links and scripts diverge from the candidate entry. |
| 58 | `app/src/text/gallery.ts:5` | `data/rw2-easy.js:2` | 23.529% | 2 / 0 | **generic idiom** — Gallery labels versus question records. Two repeated property patterns. |
| 59 | `app/src/text/editor-lab.ts:5` | `data/rw2-easy.js:2` | 22.222% | 2 / 0 | **generic idiom** — Editor test strings versus bank records. Two repeated property patterns. |
| 60 | `app/src/screens/home/Home.css:3` | `reference-pan.css:1` | 20.747% | 25 / 0 | **generic idiom** — Landing page versus pan and zoom toolbar. Shared declarations, distinct selectors. |
| 61 | `app/src/screens/home/Home.css:3` | `results-question-review.css:1` | 20.576% | 25 / 0 | **generic idiom** — Landing page versus answer review. Shared declarations, distinct selectors. |
| 62 | `app/src/components/Segmented.css:5` | `media-enhancement.css:1` | 20.270% | 30 / 1 | **generic idiom** — Radio group versus media trigger and overlay. Shared declarations, distinct selectors. |
| 63 | `app/src/components/Tabs.css:4` | `reference-pan.css:1` | 20.118% | 17 / 0 | **generic idiom** — Tab strip versus pan and zoom toolbar. Shared declarations, distinct selectors. |
| 64 | `app/src/screens/completion/Completion.css:10` | `reference-pan.css:1` | 19.355% | 24 / 0 | **generic idiom** — Completion screen versus pan and zoom toolbar. Shared declarations, distinct selectors. |
| 65 | `app/src/screens/results/Results.css:5` | `styles.css:1` | 19.270% | 132 / 29 | **generic idiom** — Score tables versus global exam layout. Shared declarations, distinct selectors. |
| 66 | `app/src/components/TextButton.css:5` | `reference-pan.css:1` | 19.048% | 16 / 0 | **generic idiom** — Text action versus pan and zoom toolbar. Shared declarations, distinct selectors. |
| 68 | `app/src/components/Segmented.css:5` | `reference-pan.css:1` | 18.723% | 22 / 0 | **generic idiom** — Radio group versus pan and zoom toolbar. Shared declarations, distinct selectors. |
| 69 | `app/src/screens/home/Home.css:3` | `media-enhancement.css:1` | 18.543% | 28 / 0 | **generic idiom** — Landing page versus media trigger and overlay. Shared declarations, distinct selectors. |
| 70 | `app/src/components/SymbolPicker.css:11` | `reference-pan.css:1` | 18.502% | 21 / 1 | **generic idiom** — Symbol grid versus pan and zoom toolbar. Shared declarations, distinct selectors. |
| 71 | `app/src/screens/home/Home.css:3` | `line-reader-enhancement.css:3` | 18.478% | 17 / 0 | **generic idiom** — Landing page versus reader overlay. Shared declarations, distinct selectors. |
| 72 | `app/src/screens/annotate/AnnotationSheet.css:8` | `media-enhancement.css:1` | 18.462% | 30 / 1 | **generic idiom** — Note sheet versus media trigger and overlay. Shared declarations, distinct selectors. |
| 73 | `app/src/screens/completion/Completion.css:11` | `results-question-review.css:1` | 18.400% | 23 / 0 | **generic idiom** — Completion screen versus answer review. Shared declarations, distinct selectors. |
| 74 | `app/src/screens/window/ReadOnlyNotice.css:3` | `line-reader-enhancement.css:3` | 18.182% | 8 / 0 | **generic idiom** — Read-only notice versus reader overlay. Shared declarations, distinct selectors. |
| 76 | `app/src/screens/frame/Timer.css:7` | `reference-pan.css:1` | 17.593% | 19 / 0 | **generic idiom** — Timer states versus pan and zoom toolbar. Shared declarations, distinct selectors. |
| 77 | `app/src/gallery/block-gallery.css:6` | `bluebook-exam-finalization.css:1` | 17.391% | 28 / 3 | **generic idiom** — Block specimens versus recovery and completion states. Shared declarations, distinct selectors. |
| 78 | `app/src/gallery/block-gallery.css:7` | `reference-pan.css:1` | 17.316% | 20 / 0 | **generic idiom** — Block specimens versus pan and zoom toolbar. Shared declarations, distinct selectors. |
| 79 | `app/src/gallery/gallery.css:3` | `bluebook-fidelity-overrides.css:21` | 17.229% | 74 / 1 | **generic idiom** — Control specimens versus global overrides. Shared declarations, distinct selectors. |
| 80 | `app/src/screens/completion/Completion.css:10` | `bluebook-exam-finalization.css:1` | 17.109% | 29 / 3 | **generic idiom** — Completion screen versus recovery and completion states. Shared declarations, distinct selectors. |
| 81 | `app/src/components/Segmented.css:5` | `results-question-review.css:1` | 16.878% | 20 / 0 | **generic idiom** — Radio group versus answer review. Shared declarations, distinct selectors. |
| 82 | `app/src/screens/completion/Completion.css:10` | `media-enhancement.css:1` | 16.828% | 26 / 2 | **generic idiom** — Completion screen versus media trigger and overlay. Shared declarations, distinct selectors. |
| 83 | `app/src/gallery/gallery.css:3` | `bluebook-fidelity-refinements.css:19` | 16.741% | 56 / 3 | **generic idiom** — Control specimens versus screen refinements. Shared declarations, distinct selectors. |
| 84 | `app/src/screens/setup/Setup.css:3` | `results-question-review.css:1` | 16.727% | 23 / 1 | **generic idiom** — Setup fields versus answer review. Shared declarations, distinct selectors. |
| 85 | `app/src/components/SymbolPicker.css:10` | `media-enhancement.css:1` | 16.667% | 24 / 0 | **generic idiom** — Symbol grid versus media trigger and overlay. Shared declarations, distinct selectors. |
| 86 | `app/src/screens/annotate/AnnotationSheet.css:9` | `reference-pan.css:1` | 16.667% | 22 / 2 | **generic idiom** — Note sheet versus pan and zoom toolbar. Shared declarations, distinct selectors. |
| 87 | `app/src/screens/frame/Timer.css:7` | `media-enhancement.css:1` | 16.606% | 23 / 3 | **generic idiom** — Timer states versus media trigger and overlay. Shared declarations, distinct selectors. |
| 88 | `app/src/components/SymbolPicker.css:11` | `results-question-review.css:1` | 16.594% | 19 / 2 | **generic idiom** — Symbol grid versus answer review. Shared declarations, distinct selectors. |
| 89 | `app/src/components/ResponseEditor.css:2` | `results-question-review.css:1` | 16.568% | 14 / 0 | **generic idiom** — Editable response versus answer review. Shared declarations, distinct selectors. |
| 90 | `app/src/screens/annotate/AnnotationSheet.css:9` | `results-question-review.css:1` | 16.541% | 22 / 1 | **generic idiom** — Note sheet versus answer review. Shared declarations, distinct selectors. |
| 91 | `app/src/gallery/gallery.css:3` | `bluebook-exam-finalization.css:1` | 16.466% | 41 / 4 | **generic idiom** — Control specimens versus recovery and completion states. Shared declarations, distinct selectors. |
| 92 | `app/src/components/Disclosure.css:3` | `reference-pan.css:1` | 16.438% | 12 / 0 | **generic idiom** — Toggle versus pan and zoom toolbar. Shared declarations, distinct selectors. |
| 93 | `app/src/screens/home/Home.css:3` | `bluebook-exam-finalization.css:1` | 16.265% | 27 / 1 | **generic idiom** — Landing page versus recovery and completion states. Shared declarations, distinct selectors. |
| 94 | `app/src/screens/navigator/navigator.css:13` | `media-enhancement.css:1` | 16.168% | 27 / 2 | **generic idiom** — Navigation grid versus media trigger and overlay. Shared declarations, distinct selectors. |
| 95 | `app/src/screens/setup/Setup.css:3` | `media-enhancement.css:1` | 16.168% | 27 / 0 | **generic idiom** — Setup fields versus media trigger and overlay. Shared declarations, distinct selectors. |
| 96 | `app/src/screens/completion/Completion.css:11` | `results-domain-report.css:1` | 15.966% | 19 / 0 | **generic idiom** — Completion screen versus domain breakdown. Shared declarations, distinct selectors. |
| 97 | `app/src/gallery/editor-lab.css:5` | `reference-pan.css:1` | 15.819% | 14 / 0 | **generic idiom** — Editor specimens versus pan and zoom toolbar. Shared declarations, distinct selectors. |
| 98 | `app/src/components/Segmented.css:5` | `line-reader-enhancement.css:4` | 15.730% | 14 / 0 | **generic idiom** — Radio group versus reader overlay. Shared declarations, distinct selectors. |
| 99 | `app/src/screens/completion/Completion.css:10` | `line-reader-enhancement.css:4` | 15.707% | 15 / 0 | **generic idiom** — Completion screen versus reader overlay. Shared declarations, distinct selectors. |
| 100 | `app/src/gallery/gallery.css:3` | `bluebook-final-visual-flow.css:2` | 15.701% | 42 / 3 | **generic idiom** — Control specimens versus pretest flow. Shared declarations, distinct selectors. |
| 101 | `app/src/gallery/editor-lab.css:3` | `bluebook-exam-finalization.css:1` | 15.672% | 21 / 2 | **generic idiom** — Editor specimens versus recovery and completion states. Shared declarations, distinct selectors. |
| 102 | `app/src/screens/home/Home.css:3` | `results-domain-report.css:1` | 15.584% | 18 / 0 | **generic idiom** — Landing page versus domain breakdown. Shared declarations, distinct selectors. |
| 103 | `app/src/gallery/editor-lab.css:3` | `results-domain-report.css:1` | 15.569% | 13 / 1 | **generic idiom** — Editor specimens versus domain breakdown. Shared declarations, distinct selectors. |
| 104 | `app/src/screens/navigator/navigator.css:13` | `reference-pan.css:1` | 15.385% | 21 / 1 | **generic idiom** — Navigation grid versus pan and zoom toolbar. Shared declarations, distinct selectors. |
| 105 | `app/src/screens/setup/Setup.css:3` | `reference-pan.css:1` | 15.385% | 21 / 0 | **generic idiom** — Setup fields versus pan and zoom toolbar. Shared declarations, distinct selectors. |
| 106 | `app/src/screens/annotate/AnnotationSheet.css:8` | `bluebook-exam-finalization.css:1` | 15.211% | 27 / 1 | **generic idiom** — Note sheet versus recovery and completion states. Shared declarations, distinct selectors. |
| 107 | `app/src/gallery/gallery.css:3` | `styles.css:1` | 15.182% | 92 / 15 | **generic idiom** — Control specimens versus global exam layout. Shared declarations, distinct selectors. |
| 108 | `app/src/gallery/block-gallery.css:6` | `bluebook-fidelity-refinements.css:19` | 15.010% | 37 / 0 | **generic idiom** — Block specimens versus screen refinements. Shared declarations, distinct selectors. |

### T · SAT-test-simulator

| Rank | Candidate | Reference | Dice | Shared normalized / exact | Manual verdict and reason |
|---:|---|---|---:|---:|---|
| 1 | `app/src/assets/own/help.svg:2` | `public/themes/tet/settings_icon_tet.svg:1` | 77.778% | 14 / 1 | **generic idiom** — One exact circle-center prefix. Different paths and grouping for help and settings. |
| 2 | `app/src/assets/own/more.svg:2` | `public/themes/default/sprite_question_running.svg:1` | 76.190% | 8 / 0 | **independent** — Repeated dot attributes versus a sprite with animation markup. |
| 3 | `app/src/assets/own/more.svg:2` | `themes/default/sprite_question_running.svg:1` | 76.190% | 8 / 0 | **independent** — Same sprite in the second theme tree. No shared exact gram. |
| 4 | `app/src/assets/own/battery.svg:2` | `public/themes/tet/settings_icon_tet.svg:1` | 75.676% | 14 / 0 | **independent** — Battery outline versus settings artwork. Attribute syntax only. |
| 5 | `app/src/assets/own/accessibility.svg:2` | `public/themes/tet/settings_icon_tet.svg:1` | 74.286% | 13 / 1 | **generic idiom** — One exact circle-center prefix. Remaining geometry differs. |
| 6 | `app/src/assets/own/cut.svg:2` | `public/themes/tet/settings_icon_tet.svg:1` | 74.286% | 13 / 0 | **independent** — Editing symbol versus settings artwork. Quoted shape attributes only. |
| 7 | `app/src/assets/own/bold.svg:2` | `public/themes/default/settings_icon.svg:1` | 74.074% | 10 / 0 | **independent** — Text formatting path versus a settings icon. Repeated root attributes. |
| 8 | `app/src/assets/own/bold.svg:2` | `themes/default/settings_icon.svg:1` | 74.074% | 10 / 0 | **independent** — Duplicate settings asset. No common path with the formatting glyph. |
| 9 | `app/src/assets/own/check.svg:2` | `public/themes/default/settings_icon.svg:1` | 74.074% | 10 / 0 | **independent** — Tick path versus settings artwork. Tag syntax only. |
| 10 | `app/src/assets/own/check.svg:2` | `themes/default/settings_icon.svg:1` | 74.074% | 10 / 0 | **independent** — Duplicate settings asset. No common tick geometry. |
| 170 | `app/index.html:1` | `index.html:1` | 46.809% | 11 / 4 | **generic idiom** — HTML prologue and mount syntax. The reference adds an external calculator and a module entry. |
| 296 | `app/src/text/editor-lab.ts:5` | `src/constants.ts:4` | 31.579% | 3 / 0 | **generic idiom** — Editor strings versus sample questions. Repeated string fields. |
| 353 | `app/src/text/gallery.ts:5` | `src/constants.ts:4` | 22.222% | 2 / 0 | **generic idiom** — Gallery strings versus question objects. Property punctuation only. |
| 381 | `app/src-tauri/tauri.conf.json:3` | `package.json:2` | 17.778% | 4 / 0 | **generic idiom** — Window settings versus package metadata. JSON object punctuation. |
| 382 | `app/src/text/catalogue.ts:3` | `src/constants.ts:4` | 17.021% | 4 / 0 | **generic idiom** — UI catalogue versus sample questions. Repeated literal fields. |

### O · openboard

| Rank | Candidate | Reference | Dice | Shared normalized / exact | Manual verdict and reason |
|---:|---|---|---:|---:|---|
| 1 | `app/src/screens/results/Results.css:5` | `public/style.css:52` | 17.166% | 146 / 38 | **generic idiom** — Results tables and filters versus a global quiz stylesheet. Flex, grid and spacing declarations. |
| 2 | `app/src/gallery/gallery.css:3` | `public/style.css:52` | 15.295% | 118 / 29 | **generic idiom** — Component specimens versus an app-wide responsive layout. Repeated alignment and typography. |
| 3 | `app/src/gallery/gallery.css:3` | `public/stats.html:38` | 13.924% | 55 / 9 | **generic idiom** — Gallery controls versus inline statistics panels. Container and heading styles. |
| 4 | `app/src/screens/results/Results.css:5` | `public/hub.html:150` | 13.451% | 84 / 20 | **generic idiom** — Score tables versus hub cards. A responsive grid idiom, detailed below. |
| 5 | `app/src/gallery/gallery.css:3` | `public/hub.html:150` | 12.832% | 70 / 13 | **generic idiom** — Gallery sections versus hub cards. Flex and grid containers with different descendants. |
| 6 | `app/src-tauri/tauri.conf.json:3` | `package.json:3` | 12.766% | 3 / 0 | **generic idiom** — Window and package settings share JSON punctuation. |
| 7 | `app/src/screens/annotate/AnnotationSheet.css:8` | `public/style.css:47` | 12.571% | 88 / 19 | **generic idiom** — Anchored annotation sheet versus app-wide panels. Positioning and flex declarations. |
| 8 | `app/src/screens/completion/Completion.css:10` | `public/stats.html:40` | 12.044% | 38 / 5 | **generic idiom** — Completion screen versus statistics panels. Spacing and text declarations. |
| 9 | `app/src/screens/results/Results.css:5` | `public/stats.html:40` | 11.814% | 56 / 16 | **generic idiom** — Score tables versus dashboard styles. Grid, heading and spacing syntax. |
| 10 | `app/src/screens/results/Results.css:5` | `public/dmca.html:49` | 11.797% | 64 / 14 | **generic idiom** — Score review versus a policy page. Shared typography and layout declarations. |

### Manual verdicts for all SVG reference pairs at threshold

I compared the element types, path data, exact grams and rendered hashes. Each numbered cell gives normalized Dice (%) and has verdict **independent** unless marked †, which means **generic idiom**. A dash means below 15%. Each candidate SVG path is relative to `app/src/assets/own/`. Line numbers cover the root and first shapes. The HTML row compares head attributes with graphic elements.

- E1 is `assets/media/rainfall-chart.svg:1` and E2 is `favicon.svg:1–5`. The former uses chart labels and bars, the latter a site mark. No shared exact gram in either column. The 58 pairs align repeated tag and attribute syntax.
- T1–T3 refer to `settings_icon.svg`, `sprite_question_running.svg` and `test_button_backdrop.svg` in **both** `public/themes/default/` and `themes/default/`. I checked each copy independently. The corresponding files are byte-identical to one another. Each displayed score counts twice in those three columns.
- T4 and T5 are `public/themes/christmas/settings_icon_christmas.svg` and `public/themes/christmas/test_button_backdrop_christmas.svg`. T6 and T7 are `public/themes/tet/settings_icon_tet.svg` and `public/themes/tet/test_button_backdrop_tet.svg`. All start at line 1. The settings assets use paths and circles, the sprite has animation markup, and the backdrops have text. All 395 T pairs share masked attribute patterns. Only the 12 marked pairs retain an exact gram, the same centered-circle prefix ending before the radius. No common path data or perceptual hit with these files. Inline imagery is assessed separately below.

| Candidate | E1 | E2 | T1 ×2 | T2 ×2 | T3 ×2 | T4 | T5 | T6 | T7 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `app/index.html:1–4` | 17.949 | — | 30.769 | — | — | 24.390 | 17.778 | 23.256 | 15.094 |
| `accessibility.svg:2–5` | 37.143 | 36.364 | 64.516† | 38.462 | 50.000 | 66.667† | 43.243 | 74.286† | 40.000 |
| `app-icon.svg:1–4` | 32.000 | 51.852 | 22.222 | 45.161 | 59.459 | 26.316 | 52.381 | 35.000 | 48.000 |
| `artwork/completion-illustration.svg:3–6` | 44.737 | 50.000 | 43.243 | 43.750 | 47.368 | 61.538 | 55.814 | 68.293 | 62.745 |
| `artwork/completion-motif.svg:3–6` | 40.000 | 31.250 | 24.390 | 38.889 | 38.095 | 37.209 | 42.553 | 44.444 | 50.909 |
| `battery.svg:2–5` | 38.889 | 33.333 | 60.606 | 42.857 | 47.059 | 68.571 | 46.154 | 75.676 | 42.553 |
| `bold.svg:2–4` | 30.303 | — | 74.074 | 18.182 | 35.714 | 68.966 | 30.303 | 64.516 | 29.268 |
| `bookmark.svg:2–4` | 29.851 | — | 64.286 | 26.087 | 34.483 | 66.667 | 35.294 | 62.500 | 33.333 |
| `break.svg:2–5` | 29.412 | — | 68.966 | 16.667 | 33.333 | 64.516 | 28.571 | 60.606 | 27.907 |
| `check.svg:2–4` | 30.303 | — | 74.074 | 18.182 | 35.714 | 68.966 | 30.303 | 64.516 | 29.268 |
| `chevron-down.svg:2–4` | 30.303 | — | 74.074 | 18.182 | 35.714 | 68.966 | 30.303 | 64.516 | 29.268 |
| `chevron-left.svg:2–4` | 30.303 | — | 74.074 | 18.182 | 35.714 | 68.966 | 30.303 | 64.516 | 29.268 |
| `chevron-right.svg:2–4` | 30.303 | — | 74.074 | 18.182 | 35.714 | 68.966 | 30.303 | 64.516 | 29.268 |
| `chevron-up.svg:2–4` | 30.303 | — | 74.074 | 18.182 | 35.714 | 68.966 | 30.303 | 64.516 | 29.268 |
| `clock.svg:2–5` | 34.783 | 28.571 | 66.667 | 32.000 | 45.161 | 68.750 | 38.889 | 70.588 | 36.364 |
| `close.svg:2–4` | 30.303 | — | 74.074 | 18.182 | 35.714 | 68.966 | 30.303 | 64.516 | 29.268 |
| `copy.svg:2–5` | 34.783 | 28.571 | 66.667 | 32.000 | 45.161 | 68.750 | 38.889 | 70.588 | 36.364 |
| `corner-mark.svg:2–4` | 30.303 | — | 74.074 | 18.182 | 35.714 | 68.966 | 30.303 | 64.516 | 29.268 |
| `cut.svg:2–5` | 37.143 | 36.364 | 64.516 | 38.462 | 50.000 | 66.667 | 43.243 | 74.286 | 40.000 |
| `eliminator.svg:2–5` | 35.616 | 32.000 | 58.824 | 34.483 | 45.714 | 61.111 | 40.000 | 68.421 | 37.500 |
| `exit.svg:2–5` | 29.412 | — | 68.966 | 16.667 | 33.333 | 64.516 | 28.571 | 60.606 | 27.907 |
| `flag.svg:2–5` | 31.884 | — | 66.667 | 24.000 | 32.258 | 68.750 | 33.333 | 64.706 | 31.818 |
| `grip.svg:2–5` | 28.571 | 45.455 | 19.355 | 53.846 | 62.500 | 24.242 | 54.054 | 34.286 | 44.444 |
| `help.svg:2–5` | 39.437 | 34.783 | 62.500† | 44.444 | 48.485 | 70.588† | 47.368 | 77.778† | 43.478 |
| `indent.svg:2–5` | 29.412 | — | 68.966 | 16.667 | 33.333 | 64.516 | 28.571 | 60.606 | 27.907 |
| `italic.svg:2–4` | 30.303 | — | 74.074 | 18.182 | 35.714 | 68.966 | 30.303 | 64.516 | 29.268 |
| `keyboard.svg:2–5` | 34.286 | 27.273 | 64.516 | 30.769 | 43.750 | 66.667 | 37.838 | 68.571 | 35.556 |
| `location.svg:2–5` | 34.783 | 28.571 | 60.000 | 40.000 | 45.161 | 62.500 | 44.444 | 70.588 | 40.909 |
| `more.svg:2–5` | 24.615 | 58.824 | 23.077† | 76.190 | 51.852 | 35.714† | 50.000 | 46.667† | 50.000 |
| `paste.svg:2–5` | 36.620 | 34.783 | 62.500 | 37.037 | 48.485 | 64.706 | 42.105 | 72.222 | 39.130 |
| `pencil.svg:2–5` | 28.986 | 19.048 | 60.000 | 24.000 | 38.710 | 56.250 | 33.333 | 58.824 | 31.818 |
| `redo.svg:2–5` | 29.412 | — | 68.966 | 16.667 | 33.333 | 64.516 | 28.571 | 60.606 | 27.907 |
| `special-characters.svg:2–4` | 30.303 | — | 74.074 | 18.182 | 35.714 | 68.966 | 30.303 | 64.516 | 29.268 |
| `strike.svg:2–5` | 34.783 | 28.571 | 66.667 | 32.000 | 45.161 | 68.750 | 38.889 | 70.588 | 36.364 |
| `subscript.svg:2–5` | 28.986 | — | 66.667 | 16.000 | 32.258 | 62.500 | 27.778 | 58.824 | 27.273 |
| `superscript.svg:2–5` | 28.986 | — | 66.667 | 16.000 | 32.258 | 62.500 | 27.778 | 58.824 | 27.273 |
| `unanswered.svg:2–4` | 25.000 | — | 56.000 | 20.000 | 15.385 | 51.852 | — | 48.276 | 15.385 |
| `underline.svg:2–4` | 30.303 | — | 74.074 | 18.182 | 35.714 | 68.966 | 30.303 | 64.516 | 29.268 |
| `undo.svg:2–5` | 29.412 | — | 68.966 | 16.667 | 33.333 | 64.516 | 28.571 | 60.606 | 27.907 |
| `warning.svg:2–5` | 36.620 | 26.087 | 62.500 | 37.037 | 42.424 | 70.588 | 42.105 | 72.222 | 39.130 |

### Ten highest pairs per project with spelling retained

This separate ranking uses the first shared **exact** gram starts. P's test hits are Vitest imports and matchers. Its file export uses standard download link and URL cleanup calls. E's HTML harnesses share the document prologue. T shares the prologue and circle syntax identified above. O shares ordinary layout declarations in stylesheets and inline style blocks. No pair reached 15% exact Dice.

| Project | Rank | Candidate | Reference | Exact Dice | Shared exact |
|---|---:|---|---|---:|---:|
| P | 1 | `app/index.html:9` | `index.html:8` | 11.538% | 3 |
| P | 2 | `app/src/content/strict-json.test.ts:2` | `tests/scoring.test.ts:1` | 2.586% | 3 |
| P | 3 | `app/src/text/lint-rule.test.ts:1` | `tests/timer.test.ts:1` | 2.235% | 2 |
| P | 4 | `app/src/content/strict-json.test.ts:2` | `tests/answers.test.ts:1` | 2.186% | 2 |
| P | 5 | `app/src/shell/reader.test.ts:1` | `tests/answers.test.ts:1` | 2.007% | 3 |
| P | 6 | `app/src/screens/setup/model.test.ts:1` | `tests/answers.test.ts:1` | 1.993% | 3 |
| P | 7 | `app/src/text/marks.test.ts:1` | `tests/routing.test.ts:1` | 1.562% | 1 |
| P | 8 | `app/src/screens/results/Results.css:26` | `src/styles.css:104` | 1.521% | 30 |
| P | 9 | `app/src/shell/app.test.ts:2` | `tests/scoring.test.ts:1` | 1.463% | 3 |
| P | 10 | `app/src/storage/files.ts:19` | `src/native.ts:115` | 1.463% | 3 |
| E | 1 | `app/index.html:1` | `tests/results-choice-breakdown-smoke.html:1` | 10.256% | 4 |
| E | 2 | `app/index.html:1` | `tests/line-reader-smoke.html:1` | 5.161% | 4 |
| E | 3 | `app/index.html:1` | `tests/unscheduled-break-smoke.html:1` | 4.167% | 4 |
| E | 4 | `app/index.html:1` | `tests/help-shortcut-smoke.html:1` | 4.082% | 4 |
| E | 5 | `app/index.html:1` | `tests/mobile-layout-smoke.html:1` | 4.061% | 4 |
| E | 6 | `app/index.html:1` | `tests/calculator-resize-smoke.html:1` | 3.980% | 4 |
| E | 7 | `app/index.html:1` | `tests/room-code-smoke.html:1` | 3.980% | 4 |
| E | 8 | `app/index.html:1` | `tests/tool-move-keyboard-smoke.html:1` | 3.745% | 5 |
| E | 9 | `app/index.html:1` | `tests/media-touch-smoke.html:1` | 3.478% | 4 |
| E | 10 | `app/index.html:1` | `tests/results-spr-equivalence-smoke.html:1` | 3.478% | 4 |
| T | 1 | `app/index.html:1` | `index.html:1` | 14.545% | 4 |
| T | 2 | `app/src/assets/own/more.svg:4` | `public/themes/default/settings_icon.svg:2` | 6.452% | 1 |
| T | 3 | `app/src/assets/own/more.svg:4` | `themes/default/settings_icon.svg:2` | 6.452% | 1 |
| T | 4 | `app/src/assets/own/help.svg:3` | `public/themes/default/settings_icon.svg:2` | 5.405% | 1 |
| T | 5 | `app/src/assets/own/help.svg:3` | `themes/default/settings_icon.svg:2` | 5.405% | 1 |
| T | 6 | `app/src/assets/own/more.svg:4` | `public/themes/christmas/settings_icon_christmas.svg:2` | 5.405% | 1 |
| T | 7 | `app/src/assets/own/accessibility.svg:3` | `public/themes/default/settings_icon.svg:2` | 5.128% | 1 |
| T | 8 | `app/src/assets/own/accessibility.svg:3` | `themes/default/settings_icon.svg:2` | 5.128% | 1 |
| T | 9 | `app/src/assets/own/help.svg:3` | `public/themes/christmas/settings_icon_christmas.svg:2` | 4.651% | 1 |
| T | 10 | `app/src/assets/own/accessibility.svg:3` | `public/themes/christmas/settings_icon_christmas.svg:2` | 4.444% | 1 |
| O | 1 | `app/src/screens/results/Results.css:35` | `public/stats.html:46` | 1.571% | 16 |
| O | 2 | `app/src/screens/results/Results.css:35` | `public/hub.html:167` | 1.390% | 20 |
| O | 3 | `app/src/screens/results/Results.css:35` | `public/style.css:98` | 1.319% | 38 |
| O | 4 | `app/src/screens/results/Results.css:36` | `public/dmca.html:51` | 1.253% | 14 |
| O | 5 | `app/src/gallery/gallery.css:21` | `public/stats.html:46` | 1.224% | 9 |
| O | 6 | `app/src/gallery/gallery.css:21` | `public/hub.html:152` | 1.126% | 13 |
| O | 7 | `app/src/gallery/gallery.css:8` | `public/style.css:98` | 1.116% | 29 |
| O | 8 | `app/src/components/SymbolPicker.css:16` | `public/stats.html:54` | 1.062% | 5 |
| O | 9 | `app/src/screens/completion/Completion.css:10` | `public/dmca.html:51` | 1.008% | 6 |
| O | 10 | `app/src/screens/completion/Completion.css:10` | `public/stats.html:46` | 1.007% | 5 |

### Component and stylesheet structure

The first five normalized rows for each project describe the highest overall pairs. In P, two configurations and two test suites outrank the results stylesheet. E and T rank SVG files highest. O ranks styles, including embedded styles. I separately checked the top five TSX pairs against T's JSX components. P, E and O have no JSX component tree, so I also compared our components and screens to their UI modules (`src/ui/`, `app.js` and `public/app.js` respectively). Each table gives first shared normalized starts.

| Project | Candidate | Reference | Dice | Structural comparison |
|---|---|---|---:|---|
| P | `app/src/screens/more/UnscheduledBreak.tsx:1` | `src/ui/report.ts:1` | 9.091% | Break clock versus a report form built with DOM helpers. Import lists. |
| P | `app/src/screens/navigator/ReviewPage.tsx:2` | `src/ui/report.ts:1` | 8.451% | Review grid and jump callback versus a form modal. Named imports. |
| P | `app/src/components/Popover.tsx:1` | `src/ui/report.ts:1` | 7.463% | Positioned control versus a reporting modal. Shared imports. |
| P | `app/src/components/Disclosure.tsx:1` | `src/ui/directions.ts:1` | 7.273% | Controlled disclosure versus assembled section guidance. Import syntax. |
| P | `app/src/screens/frame/BreakScreen.tsx:1` | `src/ui/report.ts:1` | 7.101% | Scheduled break model versus a question-reporting form. Imports precede unrelated controls. |
| E | `app/src/components/ResponseEditor.tsx:55` | `app.js:2` | 1.608% | Editor callbacks versus a single script holding exam state and handlers. Common object syntax. |
| E | `app/src/components/SymbolPicker.tsx:19` | `app.js:16` | 1.097% | Picker positioning versus state and navigation logic. Property access and calls. |
| E | `app/src/screens/more/MoreTools.tsx:117` | `app.js:3` | 0.891% | Help and exit views versus imperative overlays. Local hook state differs from global handlers. |
| E | `app/src/screens/workspace/Workspace.tsx:18` | `app.js:20` | 0.749% | Split workspace versus a global screen renderer. Imports and prop shapes do not recur as a tree. |
| E | `app/src/screens/annotate/AnnotateTool.tsx:53` | `app.js:8` | 0.711% | Selection tool versus imperative highlighting. Conditional checks and calls only. |
| T | `app/src/screens/navigator/Navigator.tsx:2` | `src/components/DesmosCalculator.tsx:1` | 9.346% | Navigation grid with dismissal handling versus a mounted calculator with effects. One hook prefix. |
| T | `app/src/screens/more/MoreTools.tsx:1` | `src/components/ThemeSettings.tsx:3` | 8.955% | Help and exit dialogs versus theme editing state. Hook calls and JSX wrappers. |
| T | `app/src/screens/navigator/Navigator.tsx:2` | `src/components/QuestionSplitLayout.tsx:1` | 8.929% | Question jumps versus a draggable question layout. Shared imports and effect patterns. |
| T | `app/src/components/SymbolPicker.tsx:1` | `src/components/ThemeSettings.tsx:1` | 8.581% | Anchored symbol grid versus theme management. Conditional JSX and callbacks. |
| T | `app/src/screens/frame/DirectionsPanel.tsx:3` | `src/components/DesmosCalculator.tsx:1` | 8.551% | Section guidance versus a calculator panel. One event cleanup sequence. |
| O | `app/src/screens/workspace/Workspace.tsx:11` | `public/app.js:42` | 2.716% | Split source and response panes versus imperative question rendering. Repeated property access. |
| O | `app/src/screens/annotate/AnnotateTool.tsx:8` | `public/app.js:38` | 2.075% | Selection and note actions versus global quiz handlers. Object and callback syntax. |
| O | `app/src/components/ResponseEditor.tsx:47` | `public/app.js:19` | 1.943% | Response editing versus a session snapshot. Repeated field projections. |
| O | `app/src/components/SymbolPicker.tsx:13` | `public/app.js:381` | 1.422% | Picker placement versus DOM utilities. Coordinates and property access. |
| O | `app/src/screens/home/HomeScreen.tsx:2` | `public/app.js:381` | 1.098% | Home screen props versus global element references and handlers. No shared view tree. |

P `src/ui/report.ts:6–20` uses a DOM helper and a modal. E `app.js:25–45` mutates module-level state and creates overlays. T `src/components/DesmosCalculator.tsx:17–89`, `QuestionSplitLayout.tsx:22–69` and `ThemeSettings.tsx:27–50` manage distinct effects, drag handling and theme state. O `public/app.js:1140,2816,2897,2956` renders quiz and review views from one script. These groupings differ from the candidate's hooks and prop-driven components.

I also checked the five highest CSS pairs per project. Shared exact grams cover common declarations. I found no matching case-sensitive class selector sequence. The comparison includes state rules and grouping, with embedded styles already represented in O's overall ranking.

| Project | Candidate | Reference | Dice | Structural comparison |
|---|---|---|---:|---|
| P | `app/src/screens/results/Results.css:5` | `src/styles.css:23` | 24.502% | Summary tables, expandable rows and filters versus global layout and review controls. |
| P | `app/src/gallery/gallery.css:3` | `src/styles.css:23` | 22.822% | Development specimens versus global app styles. Alignment and spacing only. |
| P | `app/src/screens/annotate/AnnotationSheet.css:8` | `src/styles.css:23` | 15.721% | Bottom sheet, note list and actions versus site-wide panels. Positioned flex boxes. |
| P | `app/src/screens/home/Home.css:3` | `src/styles.css:23` | 14.868% | Home header, notices and attempts versus a site-wide hero and attempt rows. Different grouping. |
| P | `app/src/screens/completion/Completion.css:10` | `src/styles.css:23` | 14.762% | Completion artwork and actions versus global page and control rules. |
| E | `app/src/screens/home/Home.css:3` | `reference-pan.css:1` | 20.747% | Landing header and notices versus zoom controls. Shared box and spacing syntax. |
| E | `app/src/screens/home/Home.css:3` | `results-question-review.css:1` | 20.576% | Landing page versus answer review sections. Borders and variable references. |
| E | `app/src/components/Segmented.css:5` | `media-enhancement.css:1` | 20.270% | Joined radio states versus media triggers and overlay. Inline flex positioning. |
| E | `app/src/components/Tabs.css:4` | `reference-pan.css:1` | 20.118% | Tabbed choices versus a pan toolbar. No shared selected-state sequence. |
| E | `app/src/screens/completion/Completion.css:10` | `reference-pan.css:1` | 19.355% | Completion layout versus zoom controls. Dimension and spacing syntax. |
| T | `app/src/components/Segmented.css:6` | `src/components/shaders.css:10` | 5.117% | Radio variants and focus rules versus visual effects. Custom property syntax. |
| T | `app/src/screens/navigator/navigator.css:23` | `src/index.css:9` | 5.069% | Navigation grid versus document defaults. Sizing declarations. |
| T | `app/src/components/SymbolPicker.css:6` | `src/components/shaders.css:57` | 4.338% | Picker placement and cells versus effects. Variable references. |
| T | `app/src/screens/workspace/workspace.css:6` | `src/components/shaders.css:5` | 3.846% | Workspace panes versus effects. Positioning and overflow. |
| T | `app/src/components/Segmented.css:9` | `src/index.css:8` | 3.535% | Radio group defaults versus root sizing and resets. |
| O | `app/src/screens/results/Results.css:5` | `public/style.css:52` | 17.166% | Tally and review rows versus a global quiz layout and mobile overrides. |
| O | `app/src/gallery/gallery.css:3` | `public/style.css:52` | 15.295% | Component examples versus desktop and mobile controls. Flex and grid syntax. |
| O | `app/src/screens/annotate/AnnotationSheet.css:8` | `public/style.css:47` | 12.571% | Bottom note sheet versus global side panels. Shared positioning. |
| O | `app/src/screens/completion/Completion.css:10` | `public/style.css:52` | 11.127% | Completion screen versus responsive quiz sections. Alignment declarations. |
| O | `app/src/screens/navigator/navigator.css:12` | `public/style.css:47` | 10.078% | Jump grid and legend versus global question and review styles. Generic grid and state rules. |

### Names, strings and comments

The same case-sensitive name filter and case-folded basename comparison produced these results. The compounds include browser API names. No on-disk image stem matches a candidate image stem. P's icon keys are inside a source file, covered below.

| Project | Shared / reference names | Shared compounds | Exam-related compounds | Common source basenames |
|---|---:|---:|---:|---|
| P | 664 / 1,412 | 111 | 9 | `directions.ts`, `index.html`, `scoring.ts`, `scoring.test.ts`, `selection.ts`, `selection.test.ts`, `types.ts`, `validation.ts` |
| E | 748 / 1,830 | 116 | 1 | `index.html` |
| T | 725 / 2,731 | 115 | 4 | `app.tsx`, `index.css`, `index.html`, `main.tsx`, `types.ts` |
| O | 630 / 2,152 | 64 | 4 | `index.html` |

P's selection files concern text ranges here and question sampling there. `app/src/annotations/selection.ts:1` and P `src/logic/selection.ts:1` share zero fingerprints in either pass. Of the eight P same-name pairs outside index and main, only the scoring tests share an exact gram, a Vitest import. T's three corresponding pairs have zero exact hits. The compound matches describe timing, identifiers, marking and review. For example, `app/src/text/catalogue.ts:421` supplies a review label while O `public/app.js:239,3016` updates a DOM element. `app/src/contracts/session.ts:31` and E `app.js:5` both track timer visibility. No unusual sequence of names emerged.

| Project | Exact strings ≥12 chars | Exact comments ≥14 chars | Five-word windows in strings / comments | Raw eight-word windows | Candidate strings found in normalized raw files |
|---|---:|---:|---:|---:|---:|
| P | 15 | 0 | 6 / 0 | 34 | 12 |
| E | 24 | 0 | 5 / 0 | 108 | 20 |
| T | 10 | 0 | 4 / 1 | 7 | 11 |
| O | 5 | 0 | 2 / 0 | 90 | 6 |

The last column uses the original minimum of three words and 12 normalized characters. The raw eight-word hits concern styles, markup, DOM calls, guards and test assertions. The only shared five-word comment window is a commonplace positional phrase in `app/src/screens/results/Results.css:169` and T `src/components/RichTextEditor.tsx:76`. Shorter hits include review, break and home controls, formatting shortcuts, accessibility attributes, mathematical terms, a warning test and the overlaps in A100-04 and A100-08. No extended shared instructions surfaced.

| Project | Longest exact token run | Longest normalized token run |
|---|---|---|
| P | 33, `app/src/gallery/BlockGallery.tsx:37` and `src/ui/highlight.ts:30`, DOM selection guard | 49, `app/src/content/strict-json.test.ts:1` and `tests/bank.test.ts:1`, imports and test opening |
| E | 25, `app/src/screens/workspace/workspace.css:33` and `bluebook-pixel-fidelity.css:17`, absolute positioning for a tab indicator versus page decoration | 307, `app/src/text/catalogue.ts:3` and `data/rw-source-overrides.js:4`, repeated string properties |
| T | 18, `app/index.html:1` and `index.html:1`, HTML prologue, also `installer.py:100` | 99, `app/src/text/block-gallery.ts:5` and `src/customThemeTypes.ts:99`, string property lists |
| O | 31, `app/src/screens/results/Results.css:53` and `public/hub.html:385`, responsive grid for tables versus cards, diverging at the second gap dimension | 55, `app/src/components/ResponseEditor.tsx:47` and `public/app.js:3216`, repeated property projections |

### Exam and session data

I compared the same candidate package schemas and `app/src/contracts/session.ts:10–86` described above. Shared concepts include flags, eliminations and remaining time. None combines the candidate's separate question and scoring packages, two section clocks, typed response documents and phase model.

| Reference | Question and answer structure | State comparison |
|---|---|---|
| P `src/types.ts:6–24,42–81`, `src/storage.ts:80–105` | A question combines a prompt, optional passage and options, accepted answers, explanation and origin. | Completed attempts contain adaptive modules with question lists, keyed answers and scaled scores. Different grouping and timing from our saved attempt. |
| E `data/questions.js:1`, `app.js:5–13,25–32` | Banks split by module and difficulty carry options, answers and classification together. | Versioned local record combines check-in, deadlines, progress and separate maps for answers, flags and notes. Ours groups selection, elimination and marking per question. |
| T `src/types.ts:1–20,36–77` | Option objects have IDs and letters. Questions contain the key, explanation and optional image. | Saved, ongoing and completed tests have different shapes. A paused test carries questions, position, answer and strike maps, flags and time remaining. |
| O `server.js:421–441`, `public/app.js:2302–2324` | Server maps stimulus, stem, options and correct answers into one result. | A local resume snapshot carries the question list, preset, index, answer maps and elapsed and remaining time, with a separate history. |

### Image checks

I used the original SHA-256 and 63-bit perceptual checks on all 39 candidate SVGs. Both distance columns report pair count and minimum. The last column counts distinct pairs at distance ≤8 on either measure. The app icon had no hit. No complete asset was byte-identical.

| Project | Image inputs | SHA-256 hits | Grayscale pairs / nearest | Alpha pairs / nearest | Threshold hits |
|---|---|---:|---|---|---:|
| P | No image files. 29 static path lists from `src/ui/dom.ts:49–99` | 0 | 1,131 / 2 | 1,131 / 0 | 1 |
| E | Four files including the JPG, plus 21 inline SVG instances or variants | 0 | 975 / 6 | 897 / 6 | 2 |
| T | 27 files, nine inline SVGs and 30 embedded PNG occurrences, 64 decodable frames | 0 | 2,496 / 6 | 819 / 4 | 1 |
| O | Three encoded SVG favicons at `public/hub.html:105`, `public/index.html:98` and `public/stats.html:8` | 0 | 117 / 17 | 117 / 14 | 0 |

I read P's path literals into a static SVG wrapper using the declared presentation attributes. Only the geometry and rendering comparisons are meaningful for these synthesized inputs. I did not run `scripts/make-icons.mjs` or generate its output. E includes both literal fill choices at `app.js:64`. I omitted the runtime-generated pattern at `app.js:57`. T's JSX attributes were mapped to SVG for rendering. The two sprite copies were sampled statically. O's data URLs were percent-decoded. I used no network resources or reference runtime.

T's `public/themes/default/backdrop.png` and `themes/default/backdrop.png` contain malformed base64-encoded image data. The decoded PNG header checksum fails. Both files were byte-checked but excluded from perceptual counts. The screen comparison and non-image media remain outside this test.

### Additional findings for consolidation

| ID | Severity | Class | Our location | Reference location | Measurement | Sanitized description |
|---|---|---|---|---|---|---|
| A100-04 | should-review | Icon similarity | `app/src/assets/own/chevron-down.svg:2–3` | P `src/ui/dom.ts:63,81–99` | Same complete 12-character path, grayscale 2/63, alpha 0/63 | The downward disclosure glyph uses the same simple path. Stroke widths differ. Check the independent design record and decide whether to retain or independently redraw this glyph. The hash alone cannot establish origin. |
| A100-05 | note | Icon similarity | `app/src/assets/own/help.svg:2–5`, `app/src/assets/own/chevron-left.svg:2–3` | E `app.js:69,60` respectively | 6/63 and 7/63 respectively on both measures | Same conventional help and previous-item symbols. Different curves, stroke widths or endpoints. No shared path literal. |
| A100-06 | note | Icon similarity | `app/src/assets/own/check.svg:2–3` | T `src/App.tsx:2003–2005` | Grayscale 6/63, alpha 4/63 | Standard check mark. Different path data and coordinate systems. Ours uses a stroke and the other uses a filled outline. |
| A100-07 | note | Generic code idiom | `app/src/gallery/BlockGallery.tsx:37–43` | P `src/ui/highlight.ts:30–44` | 33 contiguous exact tokens | A selection guard and first-range lookup coincide. The gallery then resolves a scope and offsets while the other routine checks containment and measures a rectangle. No common offset implementation in this run. |
| A100-08 | note | Operating labels and short prose | `app/src/text/catalogue.ts:173,238,494,584` | P `src/ui/directions.ts:16`, E `bluebook-exam-finalization.js:56,149–151`, `unscheduled-break-enhancement.js:15` | Seven words on eliminating choices, seven on local save status, five on the running timer | Short functional descriptions overlap, including a complete save-status sentence. The surrounding guidance differs. No extended shared passage. |

**Supplement total** · 0 blocking, 1 should-review, 4 notes. Three icon findings, one generic code idiom and one operating-label and short-prose finding. No blocking issue to file.

### Supplement release identity

I checked the same tag and artifacts before and after this supplement. All three values are identical and match the candidate record. I only hashed the two private files. The report is the sole repository change.

| Check | Before | After |
|---|---|---|
| `rc-1^{commit}` | `b06755f29361850a8ab27b9c5cc7943c43bd2cab` | `b06755f29361850a8ab27b9c5cc7943c43bd2cab` |
| `release.zip` | `f0569ace313b5e506076a1fc798953e723f79ca904cca6b1ed24740fc035adcf` | `f0569ace313b5e506076a1fc798953e723f79ca904cca6b1ed24740fc035adcf` |
| `Practice_Exam-release-x86_64.AppImage` | `8317d72b28071d624b8ff9ac6ff52064fafc00d087bdc92cb2ffa692df6dd74f` | `8317d72b28071d624b8ff9ac6ff52064fafc00d087bdc92cb2ffa692df6dd74f` |
