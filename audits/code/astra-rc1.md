# C0.1 · Astra's independent code comparison · #100

**rc-1 · b06755f29361850a8ab27b9c5cc7943c43bd2cab** · ROOM-DIRTY-AUDIT · ENV-REVIEW

I found common programming idioms, short operating labels and related icon subjects. I found no concerning code pair, distinctive shared passage or asset match within the thresholds below. **0 blocking, 0 should-review, 3 notes.** The owner decides legal significance. These measurements cannot establish provenance.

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
