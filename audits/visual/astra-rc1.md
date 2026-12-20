# Screens and assets audit of rc-1 · Astra · #101

Independent post-build comparison in ROOM-DIRTY-AUDIT. The candidate is tag `rc-1`, commit `b06755f29361850a8ab27b9c5cc7943c43bd2cab`, recorded at `64e7c1ab99906dbb6c0046d5991a81e9e1df28b4:release/CANDIDATE.md`. The release has one Linux x86_64 installer. No product changes, reference execution or legal conclusion.

| Check | Before inspection | After inspection |
|---|---|---|
| `git rev-parse 'rc-1^{commit}'` | `b06755f29361850a8ab27b9c5cc7943c43bd2cab` | `b06755f29361850a8ab27b9c5cc7943c43bd2cab` |
| `release.zip` SHA-256 | `f0569ace313b5e506076a1fc798953e723f79ca904cca6b1ed24740fc035adcf` | `f0569ace313b5e506076a1fc798953e723f79ca904cca6b1ed24740fc035adcf` |
| `Practice_Exam-release-x86_64.AppImage` SHA-256 | `8317d72b28071d624b8ff9ac6ff52064fafc00d087bdc92cb2ffa692df6dd74f` | `8317d72b28071d624b8ff9ac6ff52064fafc00d087bdc92cb2ffa692df6dd74f` |

The before and after values are identical. The scratch ZIP and standalone, intake and ZIP-contained AppImages also matched their recorded hashes.

**Outcome.** No blocking expression or owner-mark finding. Two should-review items record the deliberate R11 differences before a sitting. One evidence note covers the limits of the comparators. No in-exam dimension was rated different. The comparison separates command labels, layout and workflow from expressive similarities under the owner's constraint 7. Findings are for the orchestrator to consolidate.

## Evidence and method

- Candidate paths below are relative to rc-1. Artifact paths are relative to `/home/june/.cache/apcy-rc1`. I inspected private scratch copies, expanded the ZIP and extracted SquashFS at offset 944632 without launching an installer. I used retained evidence only. `app-e2e/{chromium-http,webkit-http,chromium-file}/test-results/` contains 555, 555 and 3 PNGs respectively, excluding the duplicate combined run. Capture names below omit the final hash and extension. I used Chromium HTTP for the full path, cross-checked frame and field colours in WebKit HTTP on 12 captures, checked Chromium file boot and compared the release home with `desktop/matrix/fedora45-release/appimage-window.png`.
- The e2e build uses fixtures. I compared components, positions and controls there, then checked actual titles, five exams, directions, illustrations and text against `app/release-dist/`, the intake and the seven release matrix records. Fixture exam times, stems and counts are not release data. No fresh browser or container run.
- References are under `/tmp/claude-1000/-home-june-ap-cy/d4bdb68c-0949-4167-9f7b-754db5d2e322/scratchpad/`. **U** is `discovery-bluebook-ui.md`, **F** is `discovery-bluebook-flow.md`. All image keys below resolve in `bluebook-refs/`. I viewed all 31 supplied PNGs, including 11 third-party comparators. The latter are `clone-ggsno-*.png` from `ggsno/Digital-SAT-simulator-client`, commit `5d8e07c5` as identified by U §0 S12. No clone checkout consulted. No additional reference source or reference image is included here.

| Key | PNG filename or stem family |
|---|---|
| Q, D, M, N | `ap-csp-question-view`, `ap-csp-directions-open`, `ap-csp-more-menu`, `ap-csp-question-navigator` |
| A, R, B, UO | `ap-csp-annotate-panel`, `ap-csp-reference-sheet-panel`, `ap-csp-unscheduled-break-modal`, `ap-csp-unscheduled-break` |
| H, P | `ap-qrg-dashboard`, `ap-test-preview-chooser` |
| G, V, C, L, J, T | `official-ap-proctor-guide-` plus respectively `break-screen`, `check-your-work-move-on-modal`, `congratulations`, `proctor-must-allow-modal`, `submit-answers-home`, `timer-pause-hide` |
| K, W, E, I | `official-quickstart-` plus respectively `choose-practice`, `all-finished`, `mc-question-timer-tools`, `signin` |
| X | `clone-ggsno-` plus the stem cited in the row, including clicked and alternate backgrounds where supplied. Secondary evidence only. |

## Findings

| ID | Severity | Class | Our location | Reference | Measurement | Sanitized disposition |
|---|---|---|---|---|---|---|
| AS-01 | should-review | fidelity | `app/src/screens/home/HomeScreen.tsx:217–278`, `app/src/text/catalogue.ts:199–220` | H, J, I, U §17 | S0 differs in 4 of 6 dimensions. Five direct release choices, zero authentication steps. | Accept the R11 local catalogue and history as the intended replacement for check-in. Preserve the mark-free header. |
| AS-02 | should-review | fidelity | `app/src/screens/setup/SetupScreen.tsx:61–127`, `app/src/text/catalogue.ts:284–306` | P, K, F §2a | S1 differs in 3 of 6 dimensions. Three timing options, a local alias and a practice switch after exam selection. | Confirm the R11 practice setup is intentional. Keep exam selection on S0 and avoid proctor or account dependencies. |
| AS-03 | note | evidence | `app/src/screens/frame/SectionIntro.tsx:16`, `app/src/screens/workspace/Workspace.tsx:140`, `app/src/screens/navigator/ReviewPage.tsx:18`, `app/src/screens/more/MoreTools.tsx:189` | F §§2–3, 7, U §§8, 11, 20 | No directly comparable Cybersecurity capture for S2, S8, S9 or the O2 dialog. 12/12 editor functions correspond in order to F §3. | Keep these arrangements identified as project decisions. Direct visual fidelity on these states remains unverified. |

## Fidelity by screen

The inventory is `specs/ui/flow-tools-section-2.md:74–91`. Paths in this table start at `app/src/screens/`. Sizes are pixels. Pairs give ours first. I compared visible regions, affordances, their operating names, reading or action order, dimensions and flat RGB fills separately. **Match** means the same observed arrangement, applicable control set, operating names or sequence, or corresponding measurements within 2 px or 2 RGB levels per channel. **Close** means the same useful pattern with some differences in copy, state, spacing or scale. **Different** means a materially changed task, arrangement or presentation. Labels rate controls and headings, not prose. **Close** with an asterisk is a limited comparison to the stated proxy, never a direct measurement of an unseen screen. S7 has no screen to rate. Small guide images are compared by proportions, without treating them as 1× CSS pixels.

Primary physical comparison uses `timer-normal` and Q at 1909×951. No resampling. I scanned RGB runs across rows and columns, ignored edge antialiasing and kept title chrome separate. Header rules start at y=84 / 104, question bars at 142 / 162, footer rules at 876 / 876. The 20 px top offset is consistent with native chrome. Our column starts at x=623 vs 617 and the centre footer control at x=878 vs 873. Both right action margins measure 45 px. The gap before the question bar is 56 / 56. Main journey captures are 1366×768 unless noted. CSS dimensions supplement pixel measurements where borders, wrapping or the pointer obscure an edge. Names and exact control order were also checked against the components.

| Screen, capture and source | Reference | Layout | Controls | Labels | Order | Sizes | Colours | Comparison |
|---|---|---|---|---|---|---|---|---|
| S0 Home · `01-home`, `01-home-finished`, release window · `home/HomeScreen.tsx:217` | H, J, I | different | different | different | different | close | close | 960 px usable list at 1366, 70% of width. H spans about two thirds for main content. White cards, #006abd actions. No account banner. AS-01. |
| S1 Setup · `01-setup`, `01-setup-actions` · `setup/SetupScreen.tsx:61` | P, K | close | different | different | different | close | close | Single centered form, 680 px usable width, 420×40 input, 40×22 switch. K has a comparable single form and approximately 44×22 switch. White, blue state and #9095d1 focus. AS-02. |
| S2 Intro · `01-section-i-intro` · `frame/SectionIntro.tsx:16` | D, F §2b, U §3 | close* | close* | close* | close* | close* | close* | Directions before the first question are unconfirmed. Our 664 px reading column, 76×38 Start and #006abd on white use the in-exam controls as proxy. |
| S3 Section I · `timer-normal`, `01-question-1`, `01-split-annotated`, `01-eliminated` · `frame/ExamFrame.tsx:177`, `question/QuestionPane.tsx:40`, `question/QuestionScreen.tsx:51` | Q, E, U §§1–6 | match | match | match | match | close | match | Applicable single-choice controls. 664×30 bar, 26×30 number, 4 choices at 49 high and 64 pitch, 75 footer, all equal. Next 76×38 vs about 74×38. #eee bar, #464646 outlines, #006abd action and #1c1c1c ink agree. Split frame uses a 6 px grip at 50%, indirect evidence only. |
| S4 Review I · `01-review-page`, `05-strict-review-i` · `navigator/ReviewPage.tsx:23` | V, N, U §8 | match | close | close | match | close | close | V is partly obscured. Heading, guidance, card, grid and return path correspond. 60 vs 27 items, 10 columns, 29 px cells vs roughly 28–30 in U. Blue #006abd answer fill, reference fill dimmed. |
| S5 Confirm · `05-early-end-dialog-i`, `05-early-end-dialog-ii` · `frame/EarlyEndDialog.tsx:16` | V, F §2b | close | match | close | match | close | close | Compare the confirmation pattern only. 900/1366 vs 372/582 width, 66% vs 64%. White on #323232 vs #555555. One acknowledgment before the gated action. Different warning glyph and explicit action name. |
| S6 Scheduled break · `01-break`, `02-break-ended` · `frame/BreakScreen.tsx:35` | G, F §2b | match | match | close | match | close | match | 274×143 clock at 1366 vs approximately 128×62 at 477, five guidance items, name retained. #111111 in both. Timed resume action per F. Excludes optional skip. |
| S7 Retired · `specs/ui/flow-tools-section-2.md:81` | F §2b | — | — | — | — | — | — | Zero active screens here. Both `02-section-ii-after-resume` and `01-section-ii-start` go directly to work. |
| S8 Section II · `01-section-ii-start`, `01-part-e`, `01-parts-menu` · `workspace/Workspace.tsx:140`, `app/src/components/EditorToolbar.tsx:9` | F §3, Q frame | close* | match | close* | match | close* | close* | Editor order and functions only for the two matches. 12 tools above a white field, 132 px minimum, #8a8a8a edge. Five parts and source tabs are ours. |
| S9 Review II · `01-section-ii-review`, `05-strict-review-ii` · `navigator/ReviewPage.tsx:18` | V, F §7 | close* | close* | close* | close* | close* | close* | Review pattern reused. Five 29 px letter cells instead of a question grid, one legend state, 664 px card, #006abd on white. |
| S10 Completion · `01-completion` · `completion/Completion.tsx:54` | C, W, F §2b | match | match | close | match | close | close | C is the exam comparator. 44/768 vs 18/320 top strip, 880/1366 vs 300/426 card width. #1b2264 agrees, action #ffd832 vs #fedb00. Three advice groups, local saving, original art. |
| O1 confirmation · `01-unscheduled-break-dialog` · `more/MoreTools.tsx:189` | B | match | match | close | match | match | match | Both 900×251, white over #323232. Two lower actions plus Close and one checkbox. Operating terms agree, title rewritten. Checked vs unchecked states compared by role. |
| O1 break · `01-unscheduled-break` · `more/UnscheduledBreak.tsx:13` | UO | match | match | close | match | match | match | Clock 274×143 in both. Two reminders and one return action. #1c1c1c field, white type, #ffd832 action. Caption identifies the section. |
| O2 Exit · `exit-dialog` at 1920×1080, `04-home-after-exit-I`, `04-resumed-II` · `more/MoreTools.tsx:189` | M, B, F §2 | close* | close* | close* | close* | close* | close* | Menu entry confirmed. Our 900×251 acknowledgment uses B as proxy, #323232 surround. Local return to saved work follows DEC-28/29. |

### Tools and transient views

| View and capture | Reference | Layout | Controls | Labels | Order | Sizes | Colours | Measurement |
|---|---|---|---|---|---|---|---|---|
| Directions · `01-directions` | D | match | match | match | match | close | match | 862 px width each, 593 px nominal height vs about 590–593, #b2b2b2 vs #b3b3b3 dim field, yellow Close. |
| Navigator · `01-navigator` | N | match | match | close | match | close | match | 492 px width each, 10 columns, 29 vs about 30 px, 60 vs 17 items increase height. Three legend captions rewritten. |
| More · `01-more-menu` | M | match | match | match | match | close | match | Five rows at about 56 px, 264 vs about 221 px wide, white panel. |
| Annotate · `08-annotate-open-section-i` | A | match | match | close | match | match | match | 300 high, 44 px #201b20 strip on #f5f5f5. 747×138 note box. Selection-first workflow and Save/Cancel. |
| Timer · `timer-hidden`, `timer-warning-message` | Q, T, E, F §5 | match | match | match | match | close | close | 50×20 Hide vs about 50×18. Five-minute red #c0213e, red comparator in E. 320 px maximum notice width is ours. |
| Help, shortcuts, aids · `01-help`, `shortcuts-view`, `assistive-view` | M, U §§11, 15–16 | close* | close* | match | match | close* | close* | Entry labels and order confirmed. 900 px white dialogs, 66 px reading band and 30% black mask are project choices. |
| Time up · `01-time-up-section-i`, `01-time-up-section-ii` | F §5, G, C | close* | match | close* | match | close* | close* | No required action at expiry. Our message uses a 480 px cap over 60% white, then automatic advance. |

**Intended deviations and boundaries.** R17 lets the student skip the scheduled break immediately, or wait for 0:00. R10 allows early section end from review with acknowledgment in practice, including untimed sittings. Strict timed review has no early action. Neither feature is a fidelity gap. S8's source tabs, one editor per part, A–E navigation and S9 review are our decisions under DEC-54–61. The optional S2 and retired S7 are accounted for above. R11 replaces check-in, so AS-01 and AS-02 are differences to acknowledge, with no change proposed. Local completion and recovery replace remote submission (DEC-29/30). The omitted battery, accommodation pause and subject-specific tools in Q, R, T and E are outside the applicable control set (UI-FRAME-07, DEC-15/16). Results, question review and self-scoring are local extensions (`01-results-summary`, `01-question-review-4`, `01-scoring-part-a`) with no supplied equivalent.

## Expression inventory

**Original** denotes a distinguishable project treatment or specific prose with no corresponding expressive match in these materials. **Generic** covers standard symbols, functional labels, conventional language and required attributions. **Too close** would require a shared distinctive drawing, decorative sequence or expressive passage beyond its functional content. Each such row would block. None identified. These classes describe the observed comparison only.

### Artwork and desktop identity

I inspected vector shapes and rendered them with librsvg. Sizes are SVG view boxes. An entry such as 24² means 24×24. Paths in the first column start at `app/src/assets/own/` unless qualified. No reference PNG hash matched any of the 39 source SVGs or the extracted PNGs. For secondary X comparisons, I also rendered each source at 128×128 in its default state, composited on white, thresholded Pillow luminance below 200, cropped to ink, resized to 64×64, then thresholded at 128. IoU is the ratio of intersecting to combined ink pixels. It measures silhouette agreement, including conventional geometry. It cannot establish provenance. The two highest overlaps are ordinary location and time symbols. F §3 supplies editor functions, without a separate editor image in this set.

| Asset and line | Box | Comparator | Class | Observations |
|---|---|---|---|---|
| `accessibility.svg:2` | 24² | M | generic | Human accessibility sign, three elements. |
| `battery.svg:2` | 24² | Q, G | generic | Charge indicator, absent from the captured frame. |
| `bold.svg:2` | 24² | F §3 | generic | Typographic B. |
| `bookmark.svg:2` | 17×21 | Q, E, N, X markReview | generic | Single rounded path, outline/fill state. IoU .443 against unselected X. |
| `break.svg:2` | 24² | M | original | Cup metaphor, distinct silhouette. |
| `check.svg:2` | 24² | B, V | generic | Single tick for the checked state. |
| `chevron-down.svg:2` | 24² | Q, N | generic | Directional angle. |
| `chevron-left.svg:2` | 24² | U §6 | generic | Directional angle, no separate matching art. |
| `chevron-right.svg:2` | 24² | U §6 | generic | Directional angle, no separate matching art. |
| `chevron-up.svg:2` | 24² | D, Q | generic | Reverse state of directional angle. |
| `clock.svg:2` | 24² | F §5, X clock | generic | IoU .753. Common dial, distinct hand angles and controls. |
| `close.svg:2` | 24² | N, A, B | generic | Cross made from two strokes. |
| `copy.svg:2` | 24² | F §3 | generic | Overlapping sheets. |
| `corner-mark.svg:2` | 8² | N, U §7, X review_icon | generic | One corner triangle, independent of the legend artwork. |
| `cut.svg:2` | 24² | F §3 | generic | Scissors. |
| `eliminator.svg:2` | 24² | Q, E, X optionEliminator | original | Crossed choice shape. All X overlaps ≤.450. |
| `exit.svg:2` | 24² | M | generic | Exit arrow, different metaphor from M. |
| `flag.svg:2` | 24² | N, X review_icon | generic | Standard pennant. The rendered legend uses bookmark. |
| `grip.svg:2` | 6×36 | U §5, R | generic | Six elements for a drag handle. |
| `help.svg:2` | 24² | M, C | generic | Question mark in circle. |
| `indent.svg:2` | 24² | F §3 | generic | Paragraph action sign. |
| `italic.svg:2` | 24² | F §3 | generic | Slanted letter. |
| `keyboard.svg:2` | 24² | M | generic | Two-element keyboard pictogram. |
| `location.svg:2` | 24² | N, X current | generic | IoU .767. Standard pin, distinct interior and proportions. |
| `more.svg:2` | 24² | Q, M | generic | Three dots. |
| `paste.svg:2` | 24² | F §3 | generic | Clipboard. |
| `pencil.svg:2` | 24² | Q, A, X annotate | generic | Three-element pencil and stroke. All X overlaps ≤.325. |
| `redo.svg:2` | 24² | F §3 | generic | Forward arrow. |
| `special-characters.svg:2` | 24² | F §3 | generic | Conventional Greek glyph. |
| `strike.svg:2` | 24² | E | generic | Prohibition sign, no embedded choice text. |
| `subscript.svg:2` | 24² | F §3 | generic | Lowered digit. |
| `superscript.svg:2` | 24² | F §3 | generic | Raised digit. |
| `unanswered.svg:2` | 24² | N, X unanswered | generic | Dashed square, IoU .399. |
| `underline.svg:2` | 24² | A, F §3 | generic | Underlined letter. |
| `undo.svg:2` | 24² | F §3 | generic | Reverse arrow. |
| `warning.svg:2` | 24² | V | generic | Triangle and exclamation, distinct outline. |
| `artwork/completion-illustration.svg:3` | 240×200 | C, W | original | 26 primitives. Answer sheet, timer and badge composition has no shared central subject with either image. |
| `artwork/completion-motif.svg:3` | 1920×1080 | C, W | original | 39 primitives. Linked nodes and rings, no corresponding ornament pattern. |
| Desktop app icon `app-icon.svg:1` | 512² | H, I, C | original | Six primitives. Document and tick in a navy tile. Verified 128² PNG and identical installed copy, no owner symbol. |
| Window title `app/src-tauri/tauri.conf.json:15`, `app/src/text/catalogue.ts:4` | 2 words | Q title strip | generic | Practice Exam. Seven of seven release window and document checks agree. |
| macOS menu `app/src-tauri/src/main.rs:13`, `app/src-tauri/Cargo.lock:1846,3000` | 6 top-level menus | A system bar | generic | Static default menu only. See breakdown below. No macOS installer in rc-1. |
| Mark positions `app/src/screens/home/HomeScreen.tsx:217`, `app/src/screens/setup/SetupScreen.tsx:61` | 0 marks | H, P, I, J, L | original | Plain product or exam title. No account graphic, branded welcome or sign-in art. |
| Frame and completion `app/src/screens/frame/ExamFrame.tsx:177`, `app/src/screens/completion/Completion.tsx:54` | 0 marks | Q, G, C | generic | Section, controls and name serve functional roles. No owner graphic or seal. |
| R2 separator `app/src/components/Separator.tsx:11–24`, `app/src/styles/tokens.css:57–65` | 2 px | Q, N | original | Placement and function match at all three boundaries. Colour sequence and dash rhythm are our own. See measurements below. |
| Popup pointer `app/src/components/Popover.css:10` | 10 px token | N, D | generic | Rotated square tied to opener. |
| Answer and status geometry `app/src/screens/question/QuestionPane.css:94`, `app/src/screens/navigator/navigator.css:59` | 4 choices, 29 px cells | Q, E, N | generic | Letter badges, selection outlines, strike and grid state borders. |
| Selection colours `app/src/screens/annotate/AnnotationSheet.css:46`, `app/src/styles/tokens.css:41` | 3 swatches | A | generic | Colour selection, active highlight and underline indicate state. |
| Reading mask `app/src/components/LineReader.css:6` | 66 px | U §16 | generic | Rectangular reading aid, no illustration. |
| Setup states `app/src/screens/setup/Setup.css:37–54` | 20 px, 40×22 | K | generic | Radio dots and switch track. |
| Dividers and tabs `app/src/screens/completion/Completion.css:53`, `app/src/screens/workspace/workspace.css:17–33` | 2 card rules | C, F §3 | generic | Group separators and overflow or active-tab signals. |
| Gallery swatch `app/src/gallery/Gallery.tsx:49` | 40² | none | generic | Development-only colour sample. |

**R2 measurement.** On `timer-normal` and Q, counting flat nonwhite runs of at least 4 px across both rows of each separator gives 100 / 56 dashes on each frame band and 35 / 28 on the question bar. Our five base colours share zero exact RGB values with the four reference bases. Our design uses five unequal dash lengths per period with 20 periods per band and seven per bar. No reference sequence is transcribed.

**Native menu.** Linux has no application menu. For the issue's separate macOS check I read the locked dependencies in `~/.cargo/registry/src/index.crates.io-1949cf8c6b5b557f/`, `tauri-2.13.1/src/app.rs:2541`, `tauri-2.13.1/src/menu/menu.rs:134–230` and `muda-0.22.2/src/items/predefined.rs:424–495`. These are package defaults, without a claim about runtime localization. All are generic operating labels, apart from the product name which identifies the app.

| Native menu | Default actions, with product name when available | Class |
|---|---|---|
| Practice Exam | About Practice Exam, Services, Hide Practice Exam, Hide Others, Quit Practice Exam | generic |
| File | Close Window | generic |
| Edit | Undo, Redo, Cut, Copy, Paste, Select All | generic |
| View | Toggle Full Screen | generic |
| Window | Minimize, Zoom, Close Window | generic |
| Help | No app-supplied items | generic |

### Release figures

These are beyond the UI folder but visible in the release. Each of the 20 rendered diagrams is byte-identical to its project source. No corresponding exam diagram occurs in the supplied app screenshots. Classifications here concern the visual comparison to this set only. Content and question comparisons belong to the separate audits.

| File and line | Box | Reference | Class |
|---|---|---|---|
| `exams/exam-1/figures/q19-zones.svg:1` | 560×246 | Q, R, E · no counterpart | original |
| `exams/exam-1/figures/q23.svg:1` | 560×356 | Q, R, E · no counterpart | original |
| `exams/exam-1/figures/q47-groups.svg:1` | 560×244 | Q, R, E · no counterpart | original |
| `exams/exam-1/figures/q49.svg:1` | 560×288 | Q, R, E · no counterpart | original |
| `exams/exam-2/figures/q15.svg:1` | 566×302 | Q, R, E · no counterpart | original |
| `exams/exam-2/figures/q27-coverage.svg:1` | 580×302 | Q, R, E · no counterpart | original |
| `exams/exam-2/figures/q37.svg:1` | 586×284 | Q, R, E · no counterpart | original |
| `exams/exam-2/figures/q51-vpn-routes.svg:1` | 800×288 | Q, R, E · no counterpart | original |
| `exams/exam-3/figures/q13-celgrove-segments.svg:1` | 680×306 | Q, R, E · no counterpart | original |
| `exams/exam-3/figures/q31-paths.svg:1` | 574×324 | Q, R, E · no counterpart | original |
| `exams/exam-3/figures/q55.svg:1` | 598×280 | Q, R, E · no counterpart | original |
| `exams/exam-3/figures/q58-segments.svg:1` | 720×290 | Q, R, E · no counterpart | original |
| `exams/exam-4/figures/q31.svg:1` | 546×302 | Q, R, E · no counterpart | original |
| `exams/exam-4/figures/q48-field-devices.svg:1` | 600×420 | Q, R, E · no counterpart | original |
| `exams/exam-4/figures/q50.svg:1` | 510×260 | Q, R, E · no counterpart | original |
| `exams/exam-4/figures/q58-gateway.svg:1` | 560×240 | Q, R, E · no counterpart | original |
| `exams/exam-5/figures/q03-subnets.svg:1` | 566×214 | Q, R, E · no counterpart | original |
| `exams/exam-5/figures/q09-layouts.svg:1` | 576×304 | Q, R, E · no counterpart | original |
| `exams/exam-5/figures/q12-routes.svg:1` | 760×302 | Q, R, E · no counterpart | original |
| `exams/exam-5/figures/q16.svg:1` | 600×286 | Q, R, E · no counterpart | original |

## Retained operating vocabulary

These are our catalogue strings, with variables abbreviated. The comparison includes role-equivalent names for icon-only controls and documented shortcuts. The right-hand column applies to every label on its row. Source lines refer to `app/src/text/catalogue.ts` unless qualified.

| Our labels | Lines | Reference | Means of operating the program? |
|---|---|---|---|
| Directions, Hide, Show, Annotate, More | 61–64, 73 | Q, D, A, M, U §15 | Yes. Open a panel or switch timer state. Show is documented indirectly. |
| Question n of N, Back, Next | 65–67 | Q, N, V | Yes. Open navigation or change position. |
| Mark for Review, Option Eliminator, Undo | 81–82, 95 | Q, E, U §15 | Yes. Toggle a flag or mode, restore a choice. The mode name also identifies an icon. |
| A, B, C, D and question numbers | `app/src/screens/question/Choices.tsx:66`, `app/src/screens/navigator/QuestionGrid.tsx:28` | Q, N | Yes when used as selectable choices and destinations. The number displayed in the question bar is informational. |
| Go to Review Page, Close | 106, 8 | N, D | Yes. Navigate to review or dismiss. |
| Help, Shortcuts, Assistive Technology | 479–481 | M | Yes. Open tool views. The same names on headings identify the current view. |
| Unscheduled Break, Exit the Exam | 482–483 | M | Yes. Initiate their respective flows. |
| Take Unscheduled Break, Cancel, Resume Testing | 570, 260, 579 | B, UO | Yes. Confirm, cancel or return. |
| Return to section, Resume Testing Now | 149, 165 | V, G, F §2b | Yes. Cancel early end or proceed after the break. |
| Help, Return to Homepage | 486, 184 | C | Yes. Open help or return. Home is our shorter second return action. |
| Save, Cancel, Close, Delete, Underline | 474, 260, 8, 475, 472 | A, U §9 | Yes. Annotation actions. Delete is documented indirectly. |
| Line Reader | 560 | U §15, F §4 | Yes. Toggle a reading aid. |
| Bold, Italic, Underline, Special characters | 13–16, 33 | F §3 | Yes as toolbar controls. The picker title by itself is informational. |
| Cut, Copy, Paste, Undo, Redo | 17–21 | F §3 | Yes. Edit a response. |
| Superscript, Subscript, Indent, Category | 22–24, 34 | F §3 | Yes. Format text or choose a symbol set. |
| All, Common, Currency, Latin, Mathematical, Text | `app/src/text/symbols.ts:9–11` | F §3 | Yes. Category filters. Individual glyphs insert characters. |
| Section I, Section II, Section I Questions, Check Your Work | 58, 60, 101, 107 | Q, N, V, F §2b | No. Conventional location and review headings. |
| Timer digits, student name and shortcut key names | 37–44, 71, 233 | Q, G, U §15 | No when displayed as information. The key combinations themselves invoke actions. |

Our legend captions, break advice, completion message, Start, Skip Break, End Section, source and part controls and local account-free setup or results labels are separately assessed below. Shared formatting or editor verbs also occur in the platform menu.

## Owner marks and metadata

**Result.** No use of College Board, Bluebook or AP as an owner mark, and no owner logo, identified in the released application, titles, installer metadata or file names. This is a contextual result. Raw substring searches do return incidental matches.

I searched the 547 tracked files under `app/` and their names, both web outputs (71 files under `app/release-dist/`), extracted release and intake names and metadata, and extracted AppImage files. Search was case-insensitive for the two full names, including optional spaces, underscores and hyphens, and for the standalone AP token and registered form. I checked printable binary strings and full-name byte matches, parsed or read the titles, inspected the icon and artwork, and checked all 172 ZIP PDF metadata records with pdfinfo and body text with pdftotext. Binary byte coincidences alone cannot identify a displayed mark.

| Surface | Location and result |
|---|---|
| Source | `app/package.json:2` has the lowercase internal package prefix. `app/src/text/marks.test.ts:7` and `app/e2e/home.spec.ts:25` contain the search pattern itself. No branded display string. Compressed font byte matches are not labels. |
| Web | `app/index.html:7`, `app/release-dist/index.html:7` and `app/dist/index.html:7` use Practice Exam. Three extra development gallery titles are neutral. Six standalone hits in release `app.js` are minified identifiers. In `app/dist/gallery-editor.js` two more are identifiers. No logo asset in the web inventory. |
| Exam packages | 50 hits across five release exam scripts, all device or log identifiers. See `exams/exam-1/items/q04.yaml:19`, `exams/exam-1/stimuli/exam-1-s02.yaml:9`, `exams/exam-2/frq.yaml:25`, `exams/exam-5/items/q42.yaml:23`. Exam titles are Practice Exam 1 through 5. PDF hits include the access-point abbreviation. No owner mark in PDF metadata. |
| Desktop installer | `Practice_Exam-release-x86_64.AppImage`, `app/src-tauri/tauri.conf.json:3–5,15,38–41`, `app/scripts/desktop-alpine/practice-exam.desktop:3–9`. ID `dev.apcyprep.practice`, name Practice Exam, comment Offline practice exams, executable, icon and startup class `practice-exam`. Root and `usr/share/applications/` desktop entries equal the source. No AppStream appdata or metainfo component was packaged. The MIME XML is file-type data. |
| Desktop icon and titles | `.DirIcon` points to `practice-exam.png`. The hicolor 128×128 copy matches. `desktop/matrix/*release*/result.json` and `appimage-page.json` show seven matching titles and five exams in every release catalogue. `fedora45-release/result.json:16–21,72–74` includes both native name properties and the document check. |
| Runtime dependencies | A spaced two-word hit in `usr/lib/libgtk-3.so.0` at byte 1487780 occurs among colour and book emoji keywords. Short tokens also arise in ICU data, machine bytes, permission identifiers and embedded Adwaita image data. No corresponding branding in the app. |
| Logo positions | Compared H, I, J and L against the home/entry screens and app tile, Q and A against window chrome, G and C against breaks and completion. Zero owner badges or wordmarks observed. Standalone or bundled macOS and Windows installers were not part of this release. |

## Text expression table

Each key identifies one complete source string, including multi-sentence strings. Line numbers are from the candidate. I included even short controls, accessibility names, diagnostics and developer examples to avoid a subjective length cutoff. The main catalogue has **588** entries. Development tables add 134 + 34 + 13. The actual release directions add 15 paragraphs, parsed from the five registered data files as JSON without executing scripts.

**Measurements.** The two numeric columns after length are the maximum number of consecutive matching tokens anywhere in one OCR pass on one of 20 non-clone PNGs, then anywhere in either discovery note. Tesseract English with page segmentation 11 and 6, native dimensions. Lowercase ASCII alphanumeric runs, punctuation split, each template slot replaced by one unmatchable token. The notices entry uses the web release notices file. The desktop build can append Rust attributions under `app/scripts/build-app.mjs:109–116`. I separately searched the intake notices for marks. Matches can extend across punctuation. OCR misses small type, and notes include descriptions and inferred behavior. These are screening measurements, not transcripts. The reference column gives the functional counterpart used for visual and contextual review, independent of which file gave a maximum. A dash means no comparable reference feature. H and P are only entry-stage proxies, C and W only completion proxies. No authentication, local import, recovery, grading, validator or developer-gallery counterpart is presumed.

The longest raw OCR run in the main catalogue was four tokens. The note maximum was five, a clock warning at line 565. The development maximum of six at `gallery.ts:130` is a common grammatical construction. The response autosave caption at line 26 has a two-token note overlap. The review guidance at lines 108 and 117 has at most three in the notes. The operating names were checked visually even where OCR missed them. I found no distinctive shared prose passage.

Classification uses context. Short or conventional statements and routine diagnostics are generic. Explanatory writing specific to the sitting, storage model, workflow or implementation is original. The dependency notices at lines 500–520 are external attributions, classified generic relative to the app references without claiming authorship. `app/src/text/symbols.ts:9–112` supplies eight category labels, standardized character names and code points, all generic against F §3. It has no sentence prose.

### `app/src/text/catalogue.ts` · 588 entries

| Line | Key | Tokens | OCR | Notes | Comparator | Class |
|---:|---|---:|---:|---:|---|---|
| 4 | `windowTitle` | 2 | 1 | 1 | Q title | generic |
| 5 | `heading` | 3 | 1 | 1 | H | generic |
| 6 | `loading` | 3 | 1 | 1 | H | generic |
| 7 | `loadError` | 7 | 2 | 3 | H | generic |
| 8 | `close` | 1 | 1 | 1 | D, N | generic |
| 11 | `partResponse` | 3 | 1 | 1 | F §3 | generic |
| 12 | `editorToolbar` | 2 | 0 | 0 | F §3 | generic |
| 13 | `toolBold` | 1 | 0 | 1 | F §3 | generic |
| 14 | `toolItalic` | 1 | 0 | 1 | F §3 | generic |
| 15 | `toolUnderline` | 1 | 1 | 1 | F §3 | generic |
| 16 | `toolSymbols` | 2 | 0 | 2 | F §3 | generic |
| 17 | `toolCut` | 1 | 0 | 1 | F §3 | generic |
| 18 | `toolCopy` | 1 | 1 | 1 | F §3 | generic |
| 19 | `toolPaste` | 1 | 0 | 1 | F §3 | generic |
| 20 | `toolUndo` | 1 | 0 | 1 | F §3 | generic |
| 21 | `toolRedo` | 1 | 0 | 1 | F §3 | generic |
| 22 | `toolSuperscript` | 1 | 0 | 1 | F §3 | generic |
| 23 | `toolSubscript` | 1 | 0 | 1 | F §3 | generic |
| 24 | `toolIndent` | 1 | 0 | 1 | F §3 | generic |
| 25 | `toolTip` | 2 | 0 | 0 | F §3 | generic |
| 26 | `saveCaption` | 4 | 1 | 2 | F §3 | generic |
| 27 | `saveFailed` | 18 | 1 | 3 | — | original |
| 28 | `saveUnavailable` | 17 | 2 | 2 | — | original |
| 29 | `saveSuperseded` | 14 | 1 | 2 | — | original |
| 30 | `editorLimit` | 15 | 1 | 2 | — | original |
| 31 | `clipboardBlocked` | 11 | 1 | 1 | — | original |
| 32 | `editorReadOnly` | 10 | 1 | 4 | F §3 | generic |
| 33 | `symbolsTitle` | 2 | 0 | 2 | F §3 | generic |
| 34 | `symbolsCategory` | 1 | 0 | 1 | F §3 | generic |
| 35 | `symbolsGrid` | 2 | 0 | 1 | F §3 | generic |
| 36 | `symbolsHint` | 8 | 1 | 2 | F §3 | generic |
| 37 | `keyCtrl` | 1 | 0 | 1 | U §15 | generic |
| 38 | `keyCmd` | 1 | 0 | 1 | U §15 | generic |
| 39 | `keyShift` | 1 | 0 | 1 | U §15 | generic |
| 40 | `keyAlt` | 1 | 0 | 1 | U §15 | generic |
| 41 | `keyOpt` | 1 | 0 | 1 | U §15 | generic |
| 42 | `keySlash` | 1 | 0 | 1 | U §15 | generic |
| 43 | `keyPlus` | 1 | 0 | 1 | U §15 | generic |
| 44 | `keyMinus` | 1 | 0 | 1 | U §15 | generic |
| 46 | `attemptInvalid` | 9 | 1 | 2 | — | generic |
| 47 | `attemptVersion` | 8 | 2 | 2 | — | generic |
| 48 | `attemptUnknownExam` | 9 | 2 | 2 | — | original |
| 49 | `attemptExamChanged` | 10 | 2 | 3 | — | generic |
| 50 | `attemptRevision` | 12 | 2 | 3 | — | generic |
| 51 | `attemptLocked` | 9 | 1 | 2 | — | original |
| 52 | `attemptConflict` | 13 | 1 | 3 | — | original |
| 53 | `attemptInUse` | 6 | 1 | 2 | — | original |
| 54 | `attemptConfirm` | 7 | 1 | 1 | — | original |
| 55 | `attemptBudget` | 9 | 1 | 1 | — | original |
| 58 | `sectionI` | 2 | 2 | 2 | Q | generic |
| 59 | `smallWindow` | 11 | 1 | 2 | Q | original |
| 60 | `sectionII` | 2 | 1 | 2 | F §2b | generic |
| 61 | `directions` | 1 | 1 | 1 | Q, U §6 | generic |
| 62 | `hideTimer` | 1 | 0 | 1 | Q, U §6 | generic |
| 63 | `annotate` | 1 | 1 | 1 | Q, U §6 | generic |
| 64 | `more` | 1 | 1 | 1 | Q, U §6 | generic |
| 65 | `questionPosition` | 4 | 1 | 1 | Q, U §6 | generic |
| 66 | `back` | 1 | 1 | 1 | Q, U §6 | generic |
| 67 | `next` | 1 | 1 | 1 | Q, U §6 | generic |
| 68 | `examHeader` | 2 | 1 | 2 | Q, U §6 | generic |
| 69 | `examContent` | 2 | 1 | 1 | Q, U §6 | generic |
| 70 | `examFooter` | 2 | 1 | 1 | Q, U §6 | generic |
| 71 | `timeRemaining` | 2 | 2 | 2 | Q, U §6 | generic |
| 73 | `showTimer` | 1 | 0 | 1 | Q, E, F §5 | generic |
| 74 | `timerHidden` | 2 | 0 | 1 | Q, E, F §5 | generic |
| 75 | `fiveMinuteNotice` | 10 | 2 | 3 | Q, E, F §5 | original |
| 76 | `timeUp` | 6 | 1 | 3 | Q, E, F §5 | generic |
| 77 | `screenPending` | 12 | 2 | 2 | — | original |
| 80 | `questionLabel` | 2 | 1 | 1 | Q, E | generic |
| 81 | `markForReview` | 3 | 3 | 3 | Q, E | generic |
| 82 | `optionEliminator` | 2 | 0 | 2 | Q, E | generic |
| 83 | `answerChoices` | 2 | 1 | 2 | Q, E | generic |
| 86 | `resizePanes` | 2 | 0 | 1 | U §5 | generic |
| 87 | `paneShares` | 8 | 0 | 2 | U §5 | generic |
| 88 | `setLabel` | 7 | 1 | 2 | U §5 | generic |
| 89 | `stimulusPane` | 4 | 1 | 2 | U §5 | generic |
| 90 | `questionArea` | 2 | 1 | 2 | U §5 | generic |
| 94 | `eliminateChoice` | 3 | 1 | 1 | E, U §4 | generic |
| 95 | `undo` | 1 | 0 | 1 | E, U §4 | generic |
| 96 | `undoElimination` | 4 | 1 | 1 | E, U §4 | generic |
| 97 | `choiceEliminated` | 1 | 0 | 1 | E, U §4 | generic |
| 101 | `sectionQuestions` | 2 | 1 | 1 | N | generic |
| 102 | `legendLabel` | 5 | 2 | 2 | N | generic |
| 103 | `legendCurrent` | 2 | 1 | 1 | N | generic |
| 104 | `legendUnanswered` | 2 | 1 | 1 | N | generic |
| 105 | `legendMarked` | 1 | 0 | 1 | N | generic |
| 106 | `goToReview` | 4 | 1 | 4 | N | generic |
| 107 | `reviewTitle` | 3 | 1 | 3 | V, U §8 | generic |
| 108 | `reviewGuidance` | 21 | 2 | 3 | V, U §8 | original |
| 109 | `cellQuestion` | 2 | 1 | 1 | N | generic |
| 110 | `cellAnswered` | 1 | 0 | 1 | N | generic |
| 111 | `cellUnanswered` | 2 | 1 | 1 | N | generic |
| 112 | `cellMarked` | 3 | 2 | 3 | N | generic |
| 113 | `cellCurrent` | 2 | 1 | 1 | N | generic |
| 115 | `sectionParts` | 2 | 0 | 1 | F §3, N (proxy) | generic |
| 116 | `partsLegendLabel` | 5 | 2 | 2 | F §3, N (proxy) | generic |
| 117 | `reviewGuidanceParts` | 15 | 2 | 3 | F §3, N (proxy) | original |
| 118 | `cellPart` | 2 | 1 | 1 | F §3, N (proxy) | generic |
| 121 | `partPosition` | 4 | 1 | 1 | F §3, N (proxy) | generic |
| 122 | `allSources` | 2 | 1 | 1 | F §3, N (proxy) | generic |
| 123 | `sourceTabs` | 1 | 0 | 1 | F §3, N (proxy) | generic |
| 124 | `sourceName` | 3 | 0 | 1 | F §3, N (proxy) | generic |
| 125 | `partHeading` | 2 | 1 | 1 | F §3, N (proxy) | generic |
| 126 | `subpartLabel` | 1 | 0 | 0 | F §3, N (proxy) | generic |
| 127 | `partsArea` | 3 | 1 | 2 | F §3, N (proxy) | generic |
| 130 | `directionsPanel` | 2 | 1 | 1 | D, U §3 | generic |
| 131 | `directionsText` | 3 | 1 | 2 | D, U §3 | generic |
| 132 | `introTime` | 5 | 1 | 2 | D, U §3 | generic |
| 133 | `introUntimed` | 5 | 1 | 2 | D, U §3 | generic |
| 134 | `introClockNote` | 10 | 2 | 2 | D, U §3 | original |
| 135 | `introStart` | 1 | 0 | 1 | D, U §3 | generic |
| 136 | `leadHint` | 13 | 2 | 2 | D, U §3 | original |
| 140 | `earlyEndTitle` | 3 | 1 | 1 | V | generic |
| 141 | `earlyEndBodyTimed` | 19 | 2 | 2 | V | original |
| 142 | `earlyEndBodyUntimed` | 10 | 2 | 2 | V | original |
| 143 | `earlyEndLock` | 16 | 2 | 3 | V | original |
| 145 | `earlyEndBodyTimedII` | 19 | 2 | 4 | V | original |
| 146 | `earlyEndBodyUntimedII` | 9 | 2 | 4 | V | original |
| 147 | `earlyEndLockII` | 16 | 2 | 3 | V | original |
| 148 | `earlyEndCheckbox` | 11 | 4 | 4 | V | original |
| 149 | `returnToSection` | 3 | 1 | 3 | V | generic |
| 150 | `endSection` | 2 | 1 | 2 | V | generic |
| 154 | `breakCaption` | 3 | 2 | 2 | G, F §2b | generic |
| 155 | `breakHeadingFirst` | 4 | 2 | 3 | G, F §2b | generic |
| 156 | `breakHeadingSecond` | 4 | 2 | 2 | G, F §2b | generic |
| 157 | `breakResumeNote` | 11 | 2 | 4 | G, F §2b | original |
| 158 | `breakLeadIn` | 6 | 1 | 2 | G, F §2b | generic |
| 159 | `breakTip1` | 12 | 2 | 3 | G, F §2b | original |
| 160 | `breakTip2` | 12 | 2 | 2 | G, F §2b | original |
| 161 | `breakTip3` | 11 | 2 | 3 | G, F §2b | original |
| 162 | `breakTip4` | 12 | 1 | 2 | G, F §2b | original |
| 163 | `breakTip5` | 9 | 1 | 2 | G, F §2b | original |
| 164 | `skipBreak` | 2 | 1 | 1 | G, F §2b | generic |
| 165 | `resumeTestingNow` | 3 | 1 | 3 | G, F §2b | generic |
| 166 | `breakEnded` | 12 | 1 | 4 | G, F §2b | original |
| 169 | `home` | 1 | 0 | 1 | C, W | generic |
| 170 | `completionLinks` | 2 | 0 | 1 | C, W | generic |
| 171 | `completionHeading` | 5 | 1 | 3 | C, W | generic |
| 172 | `completionSaving` | 6 | 1 | 2 | C, W | generic |
| 173 | `completionSaved` | 7 | 2 | 2 | C, W | generic |
| 174 | `completionFailed` | 16 | 2 | 3 | C, W | original |
| 175 | `completionUnavailable` | 14 | 2 | 2 | C, W | original |
| 176 | `completionSuperseded` | 8 | 1 | 1 | C, W | generic |
| 177 | `completionGuidance` | 3 | 2 | 2 | C, W | generic |
| 178 | `guideDeviceTitle` | 4 | 1 | 2 | C, W | generic |
| 179 | `guideDevice` | 11 | 2 | 2 | C, W | original |
| 180 | `guideResultsTitle` | 2 | 1 | 1 | C, W | generic |
| 181 | `guideResults` | 22 | 2 | 2 | C, W | original |
| 182 | `guideAgainTitle` | 2 | 0 | 1 | C, W | generic |
| 183 | `guideAgain` | 17 | 2 | 2 | C, W | original |
| 184 | `returnHome` | 3 | 1 | 3 | C, W | generic |
| 188 | `defaultLeadI` | 21 | 4 | 4 | D, F §5 | original |
| 189 | `defaultAnswerI` | 22 | 4 | 2 | D, F §5 | original |
| 190 | `defaultMoveI` | 18 | 2 | 3 | D, F §5 | original |
| 191 | `defaultMarkI` | 17 | 2 | 4 | D, F §5 | original |
| 192 | `defaultScratch` | 15 | 2 | 2 | D, F §5 | original |
| 193 | `defaultTimer` | 17 | 2 | 4 | D, F §5 | original |
| 194 | `defaultLeadII` | 22 | 2 | 3 | F §3 | original |
| 195 | `defaultAnswerII` | 16 | 1 | 2 | F §3 | original |
| 196 | `defaultMoveII` | 19 | 1 | 2 | F §3 | original |
| 197 | `defaultSourcesII` | 16 | 2 | 4 | F §3 | original |
| 199 | `practiceExamTitle` | 3 | 1 | 1 | H | generic |
| 200 | `homePrivacy` | 18 | 1 | 3 | — | original |
| 201 | `homeStorage` | 21 | 2 | 2 | — | original |
| 202 | `storageUnavailable` | 26 | 2 | 2 | — | original |
| 203 | `homeSaveFailed` | 21 | 2 | 3 | — | original |
| 204 | `homeSaveRetried` | 7 | 1 | 2 | — | original |
| 205 | `homeSaveConflicts` | 17 | 3 | 3 | — | original |
| 206 | `saveRetry` | 3 | 0 | 1 | — | generic |
| 207 | `unfinishedHeading` | 2 | 0 | 0 | H, J | generic |
| 208 | `unfinishedLead` | 18 | 2 | 3 | H, J | original |
| 209 | `examsLead` | 13 | 1 | 1 | H, J | original |
| 210 | `finishedHeading` | 2 | 1 | 1 | H, J | generic |
| 211 | `problemsHeading` | 5 | 1 | 1 | H, J | generic |
| 212 | `problemsLead` | 18 | 1 | 2 | H, J | original |
| 213 | `filesHeading` | 2 | 0 | 1 | H, J | generic |
| 214 | `filesLead` | 19 | 2 | 2 | H, J | original |
| 215 | `importAttempt` | 4 | 1 | 1 | H, J | generic |
| 216 | `choose` | 1 | 1 | 1 | H, J | generic |
| 217 | `resume` | 1 | 0 | 1 | H, J | generic |
| 218 | `results` | 1 | 0 | 0 | H, J | generic |
| 219 | `exportAttempt` | 1 | 0 | 0 | H, J | generic |
| 220 | `deleteAttempt` | 1 | 0 | 1 | H, J | generic |
| 221 | `loadingExam` | 3 | 2 | 2 | H, J | generic |
| 222 | `examQuestions` | 8 | 4 | 4 | H, J | generic |
| 223 | `examNotStarted` | 2 | 1 | 1 | H, J | generic |
| 224 | `examInProgress` | 3 | 1 | 1 | H, J | generic |
| 225 | `examCompleted` | 4 | 1 | 1 | H, J | generic |
| 226 | `attemptIntro` | 4 | 2 | 2 | — | generic |
| 227 | `attemptSection` | 3 | 0 | 1 | — | generic |
| 228 | `attemptSectionUntimed` | 2 | 1 | 1 | — | generic |
| 229 | `attemptBreak` | 3 | 1 | 1 | — | generic |
| 230 | `attemptBreakOver` | 7 | 1 | 2 | — | original |
| 231 | `attemptTimeUp` | 11 | 2 | 4 | — | original |
| 232 | `attemptFinished` | 1 | 1 | 1 | — | generic |
| 233 | `attemptName` | 1 | 0 | 1 | — | generic |
| 234 | `attemptTiming` | 1 | 0 | 1 | — | generic |
| 235 | `attemptLastActive` | 2 | 1 | 1 | — | generic |
| 236 | `attemptIdLabel` | 2 | 1 | 1 | — | generic |
| 237 | `attemptStatusLabel` | 1 | 0 | 1 | — | generic |
| 238 | `attemptClockRunning` | 8 | 2 | 3 | — | original |
| 239 | `attemptMemoryOnly` | 15 | 2 | 2 | — | original |
| 240 | `attemptConflicts` | 23 | 3 | 3 | — | original |
| 241 | `exportCopy` | 6 | 1 | 1 | — | generic |
| 242 | `copyAction` | 4 | 1 | 1 | — | generic |
| 243 | `unsavedCopy` | 6 | 1 | 1 | — | generic |
| 244 | `timingStandard` | 1 | 0 | 1 | K | generic |
| 245 | `timingExtended` | 4 | 1 | 3 | K | generic |
| 246 | `timingUntimed` | 1 | 1 | 1 | K | generic |
| 247 | `recordUnreadable` | 6 | 1 | 1 | — | generic |
| 248 | `recordExamChanged` | 10 | 2 | 2 | — | original |
| 249 | `recordUnknownExam` | 8 | 2 | 2 | — | generic |
| 250 | `recordExamFailed` | 9 | 2 | 3 | — | generic |
| 251 | `recordUnknownForm` | 2 | 1 | 1 | — | generic |
| 252 | `examLoadFailed` | 7 | 1 | 3 | — | generic |
| 253 | `openFailed` | 7 | 1 | 3 | — | generic |
| 254 | `openReadOnly` | 5 | 1 | 1 | — | generic |
| 255 | `openInvalid` | 9 | 1 | 2 | — | generic |
| 256 | `openChanged` | 13 | 1 | 2 | — | original |
| 257 | `openLocked` | 10 | 2 | 2 | — | original |
| 258 | `resultsFailed` | 11 | 1 | 3 | — | original |
| 259 | `retry` | 2 | 0 | 2 | — | generic |
| 260 | `cancel` | 1 | 1 | 1 | — | generic |
| 261 | `exportTitle` | 3 | 1 | 1 | — | generic |
| 262 | `exportPrivacy` | 24 | 2 | 2 | — | original |
| 263 | `exportWhere` | 18 | 1 | 2 | — | original |
| 264 | `deleteTitle` | 3 | 1 | 1 | — | generic |
| 265 | `attemptWhich` | 5 | 1 | 1 | — | generic |
| 266 | `recordWhich` | 4 | 1 | 1 | — | generic |
| 268 | `attemptAction` | 6 | 1 | 1 | — | generic |
| 269 | `recordAction` | 5 | 1 | 1 | — | generic |
| 270 | `examAction` | 2 | 0 | 0 | — | generic |
| 271 | `deleteConflicts` | 22 | 3 | 3 | — | original |
| 272 | `deleteEffect` | 15 | 1 | 2 | — | original |
| 273 | `deleteAcknowledge` | 9 | 3 | 3 | — | original |
| 274 | `deleteConfirm` | 2 | 0 | 1 | — | generic |
| 275 | `deleteFailed` | 14 | 1 | 3 | — | original |
| 276 | `deleted` | 4 | 1 | 1 | — | generic |
| 277 | `importTitle` | 4 | 1 | 1 | — | generic |
| 278 | `importReplace` | 1 | 0 | 0 | — | generic |
| 279 | `importDone` | 5 | 1 | 1 | — | generic |
| 280 | `importDoneMemory` | 15 | 1 | 2 | — | original |
| 281 | `importUnreadableFile` | 7 | 1 | 3 | — | generic |
| 284 | `setupLead` | 13 | 1 | 2 | K, P | original |
| 285 | `setupSummary` | 2 | 1 | 1 | K, P | generic |
| 286 | `setupSectionI` | 7 | 3 | 3 | K, P | generic |
| 287 | `setupBreak` | 7 | 2 | 2 | K, P | original |
| 288 | `setupSectionII` | 6 | 1 | 2 | K, P | generic |
| 289 | `durationMinutes` | 2 | 1 | 1 | K, P | generic |
| 290 | `durationUntimed` | 1 | 1 | 1 | K, P | generic |
| 291 | `setupName` | 3 | 1 | 1 | K, P | generic |
| 292 | `setupRequired` | 1 | 1 | 1 | K, P | generic |
| 293 | `setupNameHint` | 17 | 2 | 2 | K, P | original |
| 294 | `setupTiming` | 1 | 0 | 1 | K, P | generic |
| 295 | `setupStandardHint` | 6 | 1 | 2 | K, P | generic |
| 296 | `setupExtendedHint` | 15 | 1 | 2 | K, P | original |
| 297 | `setupUntimedHint` | 6 | 1 | 1 | K, P | original |
| 298 | `setupPractice` | 2 | 1 | 2 | K, P | generic |
| 299 | `setupPracticeOn` | 12 | 2 | 3 | K, P | original |
| 300 | `setupPracticeOff` | 9 | 1 | 3 | K, P | original |
| 301 | `setupPracticeUntimed` | 11 | 1 | 3 | K, P | original |
| 302 | `setupFixed` | 27 | 2 | 3 | K, P | original |
| 303 | `setupSmallWindow` | 22 | 2 | 2 | K, P | original |
| 304 | `setupEarlierRunning` | 19 | 1 | 2 | K, P | original |
| 305 | `setupBack` | 1 | 1 | 1 | K, P | generic |
| 306 | `setupBegin` | 1 | 0 | 1 | K, P | generic |
| 309 | `interimStart` | 1 | 0 | 1 | U §3 | generic |
| 310 | `interimSkipBreak` | 2 | 1 | 1 | G | generic |
| 311 | `interimResumeTesting` | 3 | 1 | 3 | G | generic |
| 312 | `interimHome` | 3 | 1 | 3 | C | generic |
| 313 | `readOnlyNotice` | 16 | 1 | 2 | — | original |
| 314 | `continueHere` | 2 | 1 | 1 | — | generic |
| 315 | `continueFailed` | 12 | 1 | 2 | — | original |
| 319 | `resultsTitle` | 1 | 0 | 0 | W | generic |
| 320 | `resultsWho` | 2 | 0 | 0 | W | generic |
| 321 | `resultsAttempt` | 3 | 1 | 1 | W | generic |
| 322 | `resultsHome` | 3 | 1 | 3 | W | generic |
| 323 | `resultsPrint` | 2 | 0 | 1 | W | generic |
| 324 | `resultsViews` | 2 | 0 | 0 | W | generic |
| 325 | `resultsTabSummary` | 1 | 0 | 1 | W | generic |
| 326 | `resultsTabReview` | 2 | 1 | 1 | W | generic |
| 327 | `resultsTabScoring` | 3 | 1 | 2 | W | generic |
| 328 | `resultsNoScale` | 9 | 1 | 2 | W | original |
| 329 | `resultsSaved` | 9 | 1 | 2 | — | original |
| 330 | `resultsSaving` | 4 | 1 | 1 | — | generic |
| 331 | `resultsSaveFailed` | 22 | 2 | 3 | — | original |
| 332 | `resultsSaveUnavailable` | 26 | 2 | 2 | — | original |
| 333 | `resultsReadOnly` | 7 | 2 | 2 | — | generic |
| 334 | `resultsLocked` | 19 | 2 | 2 | — | original |
| 336 | `summarySectionI` | 4 | 2 | 4 | — | generic |
| 337 | `summarySectionII` | 4 | 1 | 2 | — | generic |
| 338 | `summaryCorrect` | 3 | 1 | 1 | — | generic |
| 339 | `summaryIncorrect` | 3 | 0 | 0 | — | generic |
| 340 | `summaryIncorrectOne` | 3 | 1 | 1 | — | generic |
| 341 | `summaryBlank` | 2 | 1 | 1 | — | generic |
| 342 | `summaryScored` | 4 | 0 | 0 | — | generic |
| 343 | `summaryFinishScoring` | 26 | 2 | 3 | — | original |
| 344 | `summaryOpenScoring` | 5 | 1 | 2 | — | generic |
| 345 | `summaryPoints` | 3 | 0 | 0 | — | generic |
| 346 | `summaryComposite` | 1 | 0 | 0 | — | generic |
| 347 | `summaryCompositeValue` | 1 | 0 | 0 | — | generic |
| 348 | `summaryFormula` | 14 | 2 | 3 | — | original |
| 349 | `summaryTime` | 2 | 1 | 1 | — | generic |
| 350 | `summarySectionShort` | 2 | 1 | 1 | — | generic |
| 351 | `summaryTimeUsed` | 3 | 1 | 1 | — | generic |
| 352 | `summaryTimeUntimed` | 6 | 1 | 2 | — | original |
| 353 | `summaryEndedEarly` | 2 | 0 | 2 | — | generic |
| 354 | `summaryTimeUp` | 3 | 1 | 1 | — | generic |
| 355 | `summaryByUnit` | 2 | 1 | 1 | — | generic |
| 356 | `summaryBySkill` | 3 | 1 | 1 | — | generic |
| 357 | `summaryColumnUnit` | 1 | 0 | 1 | — | generic |
| 358 | `summaryColumnCategory` | 2 | 0 | 1 | — | generic |
| 359 | `summaryColumnCorrect` | 1 | 1 | 1 | — | generic |
| 360 | `summaryUnit` | 2 | 0 | 1 | — | generic |
| 361 | `summarySkill` | 2 | 0 | 0 | — | generic |
| 362 | `summaryAll` | 2 | 1 | 1 | — | generic |
| 363 | `summaryTally` | 2 | 0 | 0 | — | generic |
| 364 | `summarySkills` | 1 | 0 | 0 | — | generic |
| 365 | `summarySkillsName` | 3 | 1 | 1 | — | generic |
| 366 | `skillCategory1` | 2 | 0 | 1 | — | generic |
| 367 | `skillCategory2` | 2 | 0 | 1 | — | generic |
| 368 | `skillCategory3` | 2 | 0 | 1 | — | generic |
| 369 | `skillCategoryOther` | 3 | 0 | 1 | — | generic |
| 370 | `categoryName` | 2 | 0 | 0 | — | generic |
| 372 | `reviewFilters` | 2 | 1 | 1 | — | generic |
| 373 | `reviewResult` | 1 | 1 | 0 | — | generic |
| 374 | `reviewAll` | 1 | 1 | 1 | — | generic |
| 375 | `reviewWrong` | 1 | 0 | 1 | — | generic |
| 376 | `reviewUnanswered` | 1 | 1 | 1 | — | generic |
| 377 | `reviewCorrect` | 1 | 1 | 1 | — | generic |
| 378 | `reviewMarked` | 4 | 2 | 3 | — | generic |
| 379 | `reviewUnit` | 1 | 0 | 1 | — | generic |
| 380 | `reviewAnyUnit` | 2 | 1 | 1 | — | generic |
| 381 | `reviewSkill` | 1 | 0 | 0 | — | generic |
| 382 | `reviewAnySkill` | 2 | 1 | 1 | — | generic |
| 383 | `reviewSkillCategory` | 3 | 1 | 1 | — | generic |
| 384 | `reviewClear` | 2 | 0 | 1 | — | generic |
| 385 | `reviewCount` | 5 | 1 | 1 | — | generic |
| 386 | `reviewCountOne` | 5 | 2 | 2 | — | generic |
| 387 | `reviewNone` | 5 | 1 | 1 | — | generic |
| 388 | `reviewList` | 2 | 1 | 1 | — | generic |
| 389 | `reviewListKeys` | 16 | 2 | 2 | — | original |
| 390 | `reviewJump` | 3 | 1 | 1 | — | generic |
| 391 | `reviewJumpMarked` | 6 | 2 | 3 | — | generic |
| 392 | `reviewQuestion` | 2 | 1 | 1 | — | generic |
| 393 | `reviewPosition` | 4 | 1 | 1 | — | generic |
| 394 | `reviewBack` | 1 | 1 | 1 | — | generic |
| 395 | `reviewNext` | 1 | 1 | 1 | — | generic |
| 396 | `outcomeCorrect` | 1 | 1 | 1 | — | generic |
| 397 | `outcomeIncorrect` | 1 | 0 | 0 | — | generic |
| 398 | `outcomeBlank` | 1 | 1 | 1 | — | generic |
| 399 | `reviewMarkedFlag` | 3 | 2 | 3 | — | generic |
| 400 | `reviewUnitLabel` | 1 | 0 | 1 | — | generic |
| 401 | `reviewTopicLabel` | 1 | 0 | 0 | — | generic |
| 402 | `reviewLoLabel` | 2 | 0 | 0 | — | generic |
| 403 | `reviewSkillLabel` | 1 | 0 | 0 | — | generic |
| 404 | `reviewLo` | 2 | 0 | 0 | — | generic |
| 405 | `reviewSkillValue` | 2 | 0 | 0 | — | generic |
| 406 | `reviewChecklist` | 14 | 1 | 2 | — | original |
| 407 | `reviewYourAnswer` | 3 | 1 | 1 | — | generic |
| 408 | `reviewNoAnswer` | 2 | 1 | 1 | — | generic |
| 409 | `reviewKey` | 3 | 1 | 1 | — | generic |
| 410 | `reviewOption` | 2 | 0 | 1 | — | generic |
| 411 | `reviewOptionYours` | 2 | 1 | 1 | — | generic |
| 412 | `reviewOptionKey` | 2 | 1 | 1 | — | generic |
| 413 | `reviewOptionStruck` | 4 | 1 | 1 | — | generic |
| 414 | `reviewReason` | 1 | 0 | 0 | — | generic |
| 415 | `reviewExplanation` | 1 | 1 | 0 | — | generic |
| 416 | `reviewNotes` | 4 | 1 | 1 | — | generic |
| 417 | `reviewQuote` | 1 | 0 | 0 | — | generic |
| 418 | `reviewNoNote` | 2 | 1 | 1 | — | generic |
| 419 | `reviewSet` | 5 | 1 | 1 | — | generic |
| 420 | `reviewStimulus` | 4 | 1 | 2 | — | generic |
| 421 | `reviewQuestionLabel` | 5 | 1 | 2 | — | generic |
| 423 | `scoringProgress` | 5 | 0 | 0 | — | generic |
| 424 | `scoringPartList` | 1 | 0 | 1 | — | generic |
| 425 | `scoringPartTab` | 2 | 1 | 1 | — | generic |
| 426 | `scoringPartName` | 7 | 1 | 1 | — | generic |
| 427 | `scoringPartCount` | 3 | 0 | 0 | — | generic |
| 428 | `scoringWork` | 6 | 1 | 1 | — | generic |
| 429 | `scoringPrompt` | 1 | 0 | 1 | — | generic |
| 430 | `scoringResponse` | 2 | 1 | 2 | — | generic |
| 431 | `scoringResponseName` | 5 | 1 | 2 | — | generic |
| 432 | `scoringEmpty` | 7 | 1 | 2 | — | generic |
| 433 | `scoringGuidelines` | 2 | 0 | 1 | — | generic |
| 434 | `scoringSubpartTitle` | 3 | 1 | 1 | — | generic |
| 435 | `scoringPoints` | 3 | 0 | 0 | — | generic |
| 436 | `scoringPointsOne` | 3 | 1 | 1 | — | generic |
| 437 | `scoringCriterion` | 2 | 0 | 0 | — | generic |
| 438 | `scoringDecisionName` | 5 | 1 | 1 | — | generic |
| 439 | `scoringEarned` | 1 | 1 | 0 | — | generic |
| 440 | `scoringNotEarned` | 2 | 1 | 1 | — | generic |
| 441 | `scoringUnscored` | 1 | 0 | 1 | — | generic |
| 442 | `scoringGuidance` | 2 | 0 | 1 | — | generic |
| 443 | `scoringNoEarn` | 5 | 1 | 2 | — | generic |
| 444 | `scoringEarnExamples` | 3 | 1 | 1 | — | generic |
| 445 | `scoringNoEarnExamples` | 5 | 2 | 2 | — | generic |
| 446 | `scoringNotes` | 3 | 1 | 1 | — | generic |
| 447 | `scoringEvidence` | 2 | 0 | 1 | — | generic |
| 448 | `scoringEvidenceRow` | 4 | 0 | 1 | — | generic |
| 449 | `scoringModelShow` | 3 | 0 | 1 | — | generic |
| 450 | `scoringModelHide` | 3 | 0 | 1 | — | generic |
| 451 | `scoringModel` | 2 | 0 | 1 | — | generic |
| 452 | `scoringSourcesShow` | 2 | 0 | 1 | — | generic |
| 453 | `scoringSourcesHide` | 2 | 0 | 1 | — | generic |
| 454 | `scoringSources` | 1 | 0 | 1 | — | generic |
| 455 | `scoringSkill` | 4 | 0 | 0 | — | generic |
| 456 | `scoringDone` | 2 | 0 | 1 | — | generic |
| 457 | `scoringSummary` | 2 | 0 | 1 | — | generic |
| 460 | `annotateNeedsSelection` | 5 | 1 | 1 | A, U §9 | generic |
| 461 | `annotateLimit` | 11 | 1 | 1 | A, U §9 | original |
| 462 | `sheetNew` | 2 | 1 | 1 | A, U §9 | generic |
| 463 | `sheetEdit` | 2 | 1 | 1 | A, U §9 | generic |
| 464 | `sheetQuote` | 1 | 0 | 0 | A, U §9 | generic |
| 465 | `editHighlight` | 4 | 1 | 1 | A, U §9 | generic |
| 466 | `highlightColour` | 2 | 1 | 1 | A, U §9 | generic |
| 467 | `highlightColourIs` | 3 | 1 | 1 | A, U §9 | generic |
| 468 | `highlightColours` | 2 | 1 | 1 | A, U §9 | generic |
| 469 | `colourYellow` | 1 | 0 | 1 | A, U §9 | generic |
| 470 | `colourBlue` | 1 | 0 | 1 | A, U §9 | generic |
| 471 | `colourPink` | 1 | 0 | 1 | A, U §9 | generic |
| 472 | `underline` | 1 | 1 | 1 | A, U §9 | generic |
| 473 | `note` | 1 | 0 | 1 | A, U §9 | generic |
| 474 | `save` | 1 | 0 | 1 | A, U §9 | generic |
| 475 | `deleteHighlight` | 1 | 0 | 1 | A, U §9 | generic |
| 478 | `moreMenu` | 2 | 1 | 1 | M | generic |
| 479 | `moreHelp` | 1 | 1 | 1 | M | generic |
| 480 | `moreShortcuts` | 1 | 1 | 1 | M | generic |
| 481 | `moreAssistive` | 2 | 2 | 2 | M | generic |
| 482 | `moreUnscheduledBreak` | 2 | 2 | 2 | M | generic |
| 483 | `moreExit` | 3 | 3 | 3 | M | generic |
| 486 | `helpTitle` | 1 | 1 | 1 | M | generic |
| 487 | `helpIntro` | 24 | 2 | 2 | U §§4–11 | original |
| 488 | `helpFinished` | 31 | 1 | 3 | U §§4–11 | original |
| 489 | `helpMovingHeading` | 2 | 0 | 1 | U §§4–11 | generic |
| 490 | `helpMovingBody` | 47 | 2 | 3 | U §§4–11 | original |
| 491 | `helpClockHeading` | 2 | 2 | 2 | U §§4–11 | generic |
| 492 | `helpClockBody` | 55 | 2 | 3 | U §§4–11 | original |
| 493 | `helpToolsHeading` | 3 | 1 | 1 | U §§4–11 | generic |
| 494 | `helpToolsBody` | 40 | 3 | 4 | U §§4–11 | original |
| 495 | `helpLeavingHeading` | 3 | 1 | 2 | U §§4–11 | generic |
| 496 | `helpLeavingBody` | 55 | 3 | 3 | U §§4–11 | original |
| 497 | `helpLicencesHeading` | 1 | 0 | 0 | — | generic |
| 498 | `helpLicencesBody` | 19 | 2 | 2 | — | original |
| 499 | `helpNoticesSummary` | 5 | 1 | 2 | — | generic |
| 500 | `helpNoticesText` | 5840 | 4 | 3 | — | generic |
| 501 | `licencePreact` | 3 | 0 | 1 | — | generic |
| 502 | `licenceAjv` | 3 | 0 | 1 | — | generic |
| 503 | `licenceFastDeepEqual` | 5 | 0 | 1 | — | generic |
| 504 | `licenceFastUri` | 6 | 1 | 1 | — | generic |
| 505 | `licenceJsonSchemaTraverse` | 5 | 0 | 2 | — | generic |
| 506 | `licenceRequireFromString` | 5 | 1 | 1 | — | generic |
| 507 | `licenceOrderedmap` | 3 | 0 | 1 | — | generic |
| 508 | `licenceProsemirrorCommands` | 4 | 0 | 1 | — | generic |
| 509 | `licenceProsemirrorHistory` | 4 | 1 | 1 | — | generic |
| 510 | `licenceProsemirrorKeymap` | 4 | 0 | 1 | — | generic |
| 511 | `licenceProsemirrorModel` | 4 | 0 | 1 | — | generic |
| 512 | `licenceProsemirrorState` | 4 | 0 | 1 | — | generic |
| 513 | `licenceProsemirrorTransform` | 4 | 0 | 1 | — | generic |
| 514 | `licenceProsemirrorView` | 4 | 0 | 1 | — | generic |
| 515 | `licenceRopeSequence` | 4 | 0 | 1 | — | generic |
| 516 | `licenceW3cKeyname` | 4 | 0 | 1 | — | generic |
| 517 | `licenceRoboto` | 8 | 1 | 1 | — | generic |
| 518 | `licenceNotoSerif` | 9 | 1 | 2 | — | generic |
| 519 | `licenceRobotoMono` | 9 | 1 | 2 | — | generic |
| 520 | `licenceNotoSansMath` | 10 | 1 | 1 | — | generic |
| 524 | `shortcutsTitle` | 2 | 1 | 2 | U §15, F §3 | generic |
| 525 | `shortcutsTakenHeading` | 5 | 1 | 1 | U §15, F §3 | generic |
| 526 | `shortcutsOr` | 1 | 1 | 1 | U §15, F §3 | generic |
| 527 | `shortcutsTakenIntro` | 20 | 1 | 3 | U §15, F §3 | original |
| 528 | `osTakenLinuxTerminal` | 23 | 1 | 2 | U §15, F §3 | original |
| 529 | `osTakenLinuxClipboard` | 19 | 2 | 3 | U §15, F §3 | original |
| 530 | `osTakenWindowsAltGr` | 31 | 2 | 2 | U §15, F §3 | original |
| 531 | `osTakenMacF6` | 26 | 2 | 2 | U §15, F §3 | original |
| 532 | `shortcutsIntro` | 43 | 2 | 3 | U §15, F §3 | original |
| 533 | `shortcutsAction` | 1 | 0 | 1 | U §15, F §3 | generic |
| 534 | `shortcutsKeys` | 1 | 0 | 1 | U §15, F §3 | generic |
| 535 | `shortcutsFallback` | 3 | 1 | 1 | U §15, F §3 | generic |
| 536 | `shortcutsNoFallback` | 1 | 0 | 1 | U §15, F §3 | generic |
| 537 | `shortcutBackNext` | 4 | 1 | 1 | U §15, F §3 | generic |
| 538 | `shortcutRegions` | 7 | 3 | 3 | U §15, F §3 | generic |
| 539 | `shortcutQuestionMenu` | 6 | 1 | 3 | U §15, F §3 | generic |
| 540 | `shortcutDirections` | 5 | 2 | 2 | U §15, F §3 | generic |
| 541 | `shortcutTimer` | 11 | 1 | 3 | U §15, F §3 | generic |
| 542 | `shortcutMark` | 5 | 2 | 2 | U §15, F §3 | generic |
| 543 | `shortcutAnnotate` | 4 | 1 | 2 | U §15, F §3 | generic |
| 544 | `shortcutEliminator` | 7 | 1 | 2 | U §15, F §3 | generic |
| 545 | `shortcutEliminate` | 10 | 1 | 3 | U §15, F §3 | generic |
| 546 | `shortcutSelect` | 9 | 1 | 3 | U §15, F §3 | generic |
| 547 | `shortcutLineReader` | 7 | 1 | 2 | U §15, F §3 | generic |
| 548 | `shortcutZoom` | 8 | 1 | 4 | U §15, F §3 | generic |
| 549 | `shortcutListHelp` | 6 | 1 | 1 | U §15, F §3 | generic |
| 550 | `shortcutFormat` | 6 | 1 | 2 | U §15, F §3 | generic |
| 551 | `shortcutScript` | 5 | 1 | 2 | U §15, F §3 | generic |
| 552 | `shortcutUndo` | 5 | 1 | 2 | U §15, F §3 | generic |
| 553 | `shortcutSymbols` | 5 | 1 | 2 | U §15, F §3 | generic |
| 554 | `shortcutToolbar` | 7 | 2 | 2 | U §15, F §3 | generic |
| 555 | `shortcutClipboard` | 6 | 1 | 2 | U §15, F §3 | generic |
| 558 | `assistiveTitle` | 2 | 2 | 2 | M, U §16 | generic |
| 559 | `assistiveUnavailable` | 24 | 2 | 3 | M, U §16 | original |
| 560 | `assistiveLineReader` | 2 | 0 | 2 | M, U §16 | generic |
| 561 | `assistiveLineReaderHint` | 16 | 1 | 2 | M, U §16 | original |
| 562 | `assistiveZoom` | 26 | 2 | 2 | M, U §16 | original |
| 565 | `ubkTitle` | 8 | 3 | 5 | B | original |
| 566 | `ubkTitleUntimed` | 4 | 2 | 3 | B | generic |
| 567 | `ubkAcknowledge` | 13 | 3 | 3 | B | original |
| 568 | `ubkAcknowledgeUntimed` | 13 | 1 | 4 | B | original |
| 569 | `ubkDevice` | 12 | 1 | 1 | B | original |
| 570 | `ubkConfirm` | 3 | 2 | 3 | B | generic |
| 571 | `breakRegion` | 2 | 2 | 2 | UO | generic |
| 572 | `ubkCaption` | 4 | 1 | 1 | UO | generic |
| 573 | `breakCaptionUntimed` | 5 | 1 | 2 | UO | generic |
| 574 | `breakUntimed` | 1 | 1 | 1 | UO | generic |
| 575 | `breakHeading` | 6 | 2 | 3 | UO | generic |
| 576 | `breakBulletDevice` | 12 | 2 | 2 | UO | original |
| 577 | `breakBulletTime` | 20 | 3 | 4 | UO | original |
| 578 | `breakBulletUntimed` | 13 | 2 | 2 | UO | original |
| 579 | `breakResume` | 2 | 1 | 2 | UO | generic |
| 582 | `exitTitle` | 3 | 1 | 1 | M, U §11 | generic |
| 583 | `exitResume` | 13 | 1 | 2 | M, U §11 | original |
| 584 | `exitClock` | 19 | 2 | 3 | M, U §11 | original |
| 585 | `exitClockUntimed` | 14 | 2 | 2 | M, U §11 | original |
| 586 | `exitAcknowledge` | 10 | 3 | 3 | M, U §11 | original |
| 587 | `exitAcknowledgeUntimed` | 10 | 4 | 4 | M, U §11 | original |
| 590 | `catalogueInvalid` | 8 | 2 | 2 | — | generic |
| 591 | `catalogueDuplicateId` | 9 | 2 | 2 | — | generic |
| 592 | `catalogueVersion` | 9 | 1 | 2 | — | generic |
| 593 | `cataloguePathsSame` | 11 | 2 | 2 | — | generic |
| 596 | `invalidMetadata` | 2 | 1 | 1 | — | generic |
| 597 | `schemaVersion` | 6 | 0 | 1 | — | generic |
| 598 | `dataScriptFailed` | 9 | 2 | 3 | — | generic |
| 599 | `dataNotRegistered` | 11 | 2 | 2 | — | generic |
| 600 | `dataDuplicate` | 8 | 1 | 1 | — | generic |
| 601 | `dataSuperseded` | 13 | 1 | 1 | — | generic |
| 602 | `envelopeShape` | 9 | 1 | 3 | — | generic |
| 603 | `envelopeFormat` | 9 | 1 | 1 | — | generic |
| 604 | `envelopeKind` | 9 | 1 | 2 | — | generic |
| 605 | `envelopeExam` | 9 | 1 | 1 | — | generic |
| 606 | `envelopeHash` | 8 | 1 | 1 | — | generic |
| 607 | `envelopeDisagrees` | 11 | 1 | 2 | — | generic |
| 608 | `fieldSchemaVersion` | 2 | 0 | 1 | — | generic |
| 609 | `fieldExamId` | 2 | 1 | 1 | — | generic |
| 610 | `fieldExamHash` | 2 | 1 | 1 | — | generic |
| 611 | `answersBeforeQuestions` | 12 | 2 | 2 | — | original |
| 612 | `answersFromOtherBuild` | 15 | 2 | 3 | — | original |
| 613 | `catalogueCount` | 12 | 2 | 2 | — | original |
| 614 | `payloadInvalid` | 8 | 1 | 1 | — | generic |
| 615 | `duplicateKey` | 8 | 1 | 1 | — | generic |
| 616 | `pathRoot` | 2 | 0 | 1 | — | generic |
| 619 | `reasonRequired` | 5 | 1 | 1 | — | generic |
| 620 | `reasonUnexpected` | 7 | 1 | 2 | — | generic |
| 621 | `reasonType` | 6 | 2 | 1 | — | generic |
| 622 | `reasonValue` | 9 | 2 | 2 | — | generic |
| 623 | `reasonFormat` | 8 | 2 | 2 | — | generic |
| 624 | `reasonSize` | 9 | 2 | 2 | — | generic |
| 625 | `reasonUnique` | 5 | 2 | 1 | — | generic |
| 626 | `reasonOther` | 7 | 2 | 2 | — | generic |
| 629 | `rowWidth` | 10 | 1 | 2 | — | generic |
| 630 | `firstRowNeedsNumbers` | 11 | 1 | 2 | — | original |
| 631 | `rowsIncrease` | 7 | 1 | 2 | — | original |
| 632 | `rowRepeat` | 10 | 2 | 2 | — | generic |
| 633 | `questionNumber` | 6 | 1 | 2 | — | generic |
| 634 | `questionId` | 6 | 1 | 2 | — | generic |
| 635 | `stimulusDangling` | 8 | 1 | 3 | — | generic |
| 636 | `stimulusDuplicate` | 9 | 1 | 2 | — | generic |
| 637 | `stimulusUnused` | 9 | 1 | 2 | — | generic |
| 638 | `layoutSplit` | 7 | 1 | 2 | — | generic |
| 639 | `layoutSingle` | 7 | 1 | 2 | — | generic |
| 640 | `layoutEither` | 9 | 1 | 2 | — | generic |
| 641 | `sourceDuplicate` | 9 | 1 | 1 | — | generic |
| 642 | `partDuplicate` | 7 | 1 | 1 | — | generic |
| 643 | `numbersMismatch` | 8 | 2 | 2 | — | generic |
| 644 | `alignTopic` | 8 | 1 | 2 | — | generic |
| 645 | `alignLo` | 10 | 1 | 2 | — | generic |
| 646 | `alignEk` | 10 | 1 | 2 | — | generic |
| 647 | `alignSkill` | 9 | 1 | 2 | — | generic |
| 648 | `scoringParts` | 13 | 1 | 2 | — | original |
| 649 | `pointsTotal` | 12 | 1 | 2 | — | original |
| 650 | `ruleIdsRepeat` | 8 | 1 | 2 | — | generic |
| 651 | `evidenceSource` | 6 | 1 | 2 | — | generic |
| 652 | `evidenceRow` | 9 | 1 | 2 | — | generic |
| 653 | `assessedLo` | 12 | 2 | 2 | — | original |
| 654 | `assessedSkills` | 11 | 2 | 2 | — | original |
| 657 | `blockRowNumber` | 1 | 0 | 1 | U §5 | generic |
| 658 | `blockTable` | 1 | 0 | 1 | U §5 | generic |
| 659 | `blockCode` | 4 | 1 | 1 | U §5 | generic |
| 660 | `blockLog` | 1 | 0 | 1 | U §5 | generic |
| 661 | `blockFigureUnavailable` | 2 | 0 | 1 | U §5 | generic |

### `app/src/text/gallery.ts` · 134 entries

| Line | Key | Tokens | OCR | Notes | Comparator | Class |
|---:|---|---:|---:|---:|---|---|
| 6 | `windowTitle` | 2 | 0 | 0 | — | generic |
| 7 | `title` | 2 | 0 | 0 | — | generic |
| 8 | `intro` | 42 | 2 | 3 | — | original |
| 9 | `devNote` | 3 | 1 | 1 | — | generic |
| 12 | `stateDefault` | 1 | 0 | 1 | — | generic |
| 13 | `stateHover` | 1 | 0 | 1 | — | generic |
| 14 | `stateFocus` | 1 | 0 | 1 | — | generic |
| 15 | `statePressed` | 1 | 0 | 1 | — | generic |
| 16 | `stateDisabled` | 1 | 0 | 1 | — | generic |
| 17 | `stateOpen` | 1 | 0 | 1 | — | generic |
| 18 | `stateMuted` | 2 | 1 | 1 | — | generic |
| 19 | `stateOff` | 1 | 0 | 1 | — | generic |
| 20 | `stateOn` | 1 | 1 | 1 | — | generic |
| 21 | `stateUnchecked` | 1 | 0 | 1 | — | generic |
| 22 | `stateChecked` | 1 | 0 | 1 | — | generic |
| 23 | `variant` | 1 | 0 | 1 | — | generic |
| 26 | `tokensTitle` | 2 | 0 | 1 | — | generic |
| 27 | `tokensNote` | 18 | 1 | 2 | — | original |
| 28 | `typeTitle` | 2 | 1 | 1 | — | generic |
| 29 | `typeNote` | 52 | 2 | 3 | — | original |
| 30 | `typeUi` | 1 | 0 | 1 | — | generic |
| 31 | `typeReading` | 1 | 0 | 1 | — | generic |
| 32 | `typeCode` | 1 | 0 | 1 | — | generic |
| 33 | `typeSampleUi` | 8 | 2 | 3 | — | generic |
| 34 | `typeSampleReading` | 18 | 1 | 2 | — | original |
| 35 | `typeSampleCode` | 11 | 1 | 1 | — | generic |
| 36 | `typeSampleGreek` | 1 | 0 | 0 | — | generic |
| 37 | `typeSampleMath` | 1 | 0 | 1 | — | generic |
| 38 | `weightRegular` | 2 | 0 | 1 | — | generic |
| 39 | `weightMedium` | 2 | 0 | 1 | — | generic |
| 40 | `weightBold` | 2 | 0 | 1 | — | generic |
| 41 | `styleItalic` | 1 | 0 | 1 | — | generic |
| 42 | `sizesTitle` | 4 | 1 | 1 | — | generic |
| 43 | `sizesNote` | 13 | 1 | 3 | — | original |
| 44 | `tokenName` | 1 | 0 | 0 | — | generic |
| 45 | `tokenValue` | 1 | 1 | 1 | — | generic |
| 46 | `tokenSource` | 1 | 0 | 1 | — | generic |
| 47 | `tokenUse` | 1 | 1 | 1 | — | generic |
| 49 | `iconsTitle` | 1 | 0 | 1 | — | generic |
| 50 | `iconsNote` | 27 | 2 | 2 | — | original |
| 52 | `pillsTitle` | 2 | 0 | 1 | — | generic |
| 53 | `pillsNote` | 22 | 2 | 2 | — | original |
| 54 | `pillPrimary` | 1 | 0 | 1 | — | generic |
| 55 | `pillSecondary` | 1 | 0 | 0 | — | generic |
| 56 | `pillOutlined` | 1 | 0 | 1 | — | generic |
| 57 | `pillDark` | 1 | 0 | 1 | — | generic |
| 58 | `pillAttention` | 1 | 0 | 0 | — | generic |
| 59 | `pillOnDark` | 2 | 1 | 2 | — | generic |
| 60 | `pillSizesTitle` | 3 | 0 | 1 | — | generic |
| 62 | `textButtonsTitle` | 2 | 1 | 1 | — | generic |
| 63 | `textButtonsNote` | 25 | 3 | 3 | — | original |
| 64 | `textPlain` | 1 | 0 | 1 | — | generic |
| 65 | `textToggle` | 2 | 0 | 1 | — | generic |
| 66 | `textUnderlined` | 1 | 0 | 1 | — | generic |
| 67 | `textLink` | 1 | 0 | 1 | — | generic |
| 68 | `textDanger` | 1 | 0 | 0 | — | generic |
| 70 | `toolTitle` | 2 | 0 | 2 | — | generic |
| 71 | `toolNote` | 33 | 1 | 4 | — | original |
| 73 | `iconButtonsTitle` | 2 | 0 | 1 | — | generic |
| 74 | `iconButtonsNote` | 18 | 1 | 3 | — | original |
| 75 | `iconPlain` | 2 | 1 | 1 | — | generic |
| 76 | `iconToggleOff` | 2 | 0 | 1 | — | generic |
| 77 | `iconToggleOn` | 2 | 1 | 1 | — | generic |
| 78 | `iconChoice` | 3 | 1 | 2 | — | generic |
| 80 | `checkboxTitle` | 1 | 0 | 1 | — | generic |
| 81 | `checkboxNote` | 7 | 1 | 2 | — | original |
| 82 | `checkboxLabel` | 2 | 2 | 2 | — | generic |
| 84 | `separatorTitle` | 3 | 0 | 0 | — | generic |
| 85 | `separatorNote` | 42 | 2 | 4 | Q | original |
| 86 | `separatorBand` | 4 | 0 | 1 | Q | generic |
| 87 | `separatorBar` | 7 | 1 | 3 | Q | generic |
| 88 | `separatorRhythm` | 10 | 1 | 2 | Q | generic |
| 89 | `separatorFrame` | 1 | 0 | 0 | Q | generic |
| 90 | `frameHeader` | 2 | 0 | 2 | Q | generic |
| 91 | `frameQuestionBar` | 2 | 1 | 2 | Q | generic |
| 92 | `frameContent` | 2 | 1 | 1 | Q | generic |
| 93 | `frameFooter` | 2 | 0 | 2 | Q | generic |
| 95 | `focusTitle` | 2 | 0 | 2 | — | generic |
| 96 | `focusNote` | 27 | 1 | 2 | — | original |
| 97 | `focusRegion` | 10 | 1 | 2 | — | generic |
| 99 | `popoverTitle` | 3 | 1 | 2 | — | generic |
| 100 | `popoverNote` | 18 | 2 | 2 | — | original |
| 101 | `popoverAbove` | 3 | 0 | 1 | — | generic |
| 102 | `popoverBelow` | 3 | 1 | 1 | — | generic |
| 103 | `popoverBody` | 12 | 1 | 2 | — | generic |
| 104 | `popoverTitleSample` | 3 | 2 | 3 | — | generic |
| 106 | `menuTitle` | 2 | 0 | 1 | — | generic |
| 107 | `menuNote` | 34 | 2 | 4 | — | original |
| 108 | `menuLabel` | 2 | 1 | 1 | — | generic |
| 110 | `dialogTitle` | 2 | 0 | 1 | — | generic |
| 111 | `dialogNote` | 25 | 2 | 3 | — | original |
| 112 | `dialogUnchecked` | 2 | 1 | 1 | — | generic |
| 113 | `dialogChecked` | 2 | 1 | 1 | — | generic |
| 114 | `scrimTitle` | 1 | 0 | 0 | — | generic |
| 115 | `scrimPanel` | 3 | 0 | 1 | — | generic |
| 116 | `scrimDialog` | 2 | 0 | 1 | — | generic |
| 118 | `readerTitle` | 2 | 0 | 2 | U §16 | generic |
| 119 | `readerNote` | 59 | 1 | 3 | U §16 | original |
| 120 | `readerLeft` | 3 | 0 | 1 | U §16 | generic |
| 121 | `readerRight` | 3 | 0 | 1 | U §16 | generic |
| 122 | `readerSample` | 62 | 2 | 4 | U §16 | original |
| 124 | `liveTitle` | 2 | 0 | 1 | — | generic |
| 125 | `liveNote` | 15 | 1 | 2 | — | original |
| 126 | `liveDialogButton` | 2 | 0 | 1 | — | generic |
| 127 | `liveTypingField` | 2 | 0 | 0 | — | generic |
| 129 | `sampleDialogTitle` | 4 | 1 | 1 | V | generic |
| 130 | `sampleDialogBody` | 21 | 3 | 6 | V | original |
| 131 | `sampleDialogCheckbox` | 12 | 3 | 3 | V | original |
| 134 | `next` | 1 | 1 | 1 | Q, M, N, A, B, G, V | generic |
| 135 | `back` | 1 | 1 | 1 | Q, M, N, A, B, G, V | generic |
| 136 | `hide` | 1 | 0 | 1 | Q, M, N, A, B, G, V | generic |
| 137 | `show` | 1 | 0 | 1 | Q, M, N, A, B, G, V | generic |
| 138 | `questionPill` | 4 | 2 | 2 | Q, M, N, A, B, G, V | generic |
| 139 | `review` | 4 | 1 | 4 | Q, M, N, A, B, G, V | generic |
| 140 | `close` | 1 | 1 | 1 | Q, M, N, A, B, G, V | generic |
| 141 | `save` | 1 | 0 | 1 | Q, M, N, A, B, G, V | generic |
| 142 | `resume` | 3 | 1 | 3 | Q, M, N, A, B, G, V | generic |
| 143 | `resumeTesting` | 2 | 1 | 2 | Q, M, N, A, B, G, V | generic |
| 144 | `skipBreak` | 2 | 1 | 1 | Q, M, N, A, B, G, V | generic |
| 145 | `directions` | 1 | 1 | 1 | Q, M, N, A, B, G, V | generic |
| 146 | `markForReview` | 3 | 3 | 3 | Q, M, N, A, B, G, V | generic |
| 147 | `undo` | 1 | 0 | 1 | Q, M, N, A, B, G, V | generic |
| 148 | `returnToSection` | 3 | 1 | 3 | Q, M, N, A, B, G, V | generic |
| 149 | `deleteHighlight` | 1 | 0 | 1 | Q, M, N, A, B, G, V | generic |
| 150 | `annotate` | 1 | 1 | 1 | Q, M, N, A, B, G, V | generic |
| 151 | `more` | 1 | 1 | 1 | Q, M, N, A, B, G, V | generic |
| 152 | `help` | 1 | 1 | 1 | Q, M, N, A, B, G, V | generic |
| 153 | `shortcuts` | 1 | 1 | 1 | Q, M, N, A, B, G, V | generic |
| 154 | `assistive` | 2 | 2 | 2 | Q, M, N, A, B, G, V | generic |
| 155 | `unscheduledBreak` | 2 | 2 | 2 | Q, M, N, A, B, G, V | generic |
| 156 | `exitExam` | 3 | 3 | 3 | Q, M, N, A, B, G, V | generic |
| 157 | `endSection` | 2 | 1 | 2 | Q, M, N, A, B, G, V | generic |
| 158 | `eliminator` | 2 | 0 | 2 | Q, M, N, A, B, G, V | generic |
| 159 | `eliminate` | 3 | 1 | 1 | Q, M, N, A, B, G, V | generic |

### `app/src/text/editor-lab.ts` · 13 entries

| Line | Key | Tokens | OCR | Notes | Comparator | Class |
|---:|---|---:|---:|---:|---|---|
| 6 | `windowTitle` | 3 | 0 | 2 | — | generic |
| 7 | `title` | 3 | 0 | 2 | — | generic |
| 8 | `devNote` | 3 | 1 | 1 | — | generic |
| 9 | `intro` | 43 | 1 | 2 | — | original |
| 10 | `loading` | 4 | 1 | 1 | — | generic |
| 11 | `failed` | 6 | 1 | 2 | — | generic |
| 12 | `phase` | 1 | 0 | 0 | — | generic |
| 13 | `timeLeft` | 4 | 1 | 2 | — | generic |
| 14 | `saveStatus` | 1 | 0 | 0 | — | generic |
| 15 | `lastShortcut` | 3 | 1 | 1 | — | generic |
| 16 | `none` | 2 | 0 | 1 | — | generic |
| 17 | `untimed` | 1 | 1 | 1 | — | generic |
| 18 | `storedTitle` | 4 | 1 | 2 | — | generic |

### `app/src/text/block-gallery.ts` · 34 entries

| Line | Key | Tokens | OCR | Notes | Comparator | Class |
|---:|---|---:|---:|---:|---|---|
| 6 | `windowTitle` | 3 | 1 | 1 | — | generic |
| 7 | `title` | 3 | 1 | 1 | — | generic |
| 8 | `devNote` | 3 | 1 | 1 | — | generic |
| 9 | `intro` | 48 | 1 | 4 | — | original |
| 10 | `loading` | 4 | 1 | 1 | — | generic |
| 11 | `failed` | 8 | 1 | 3 | — | generic |
| 13 | `sourceLabel` | 1 | 1 | 1 | — | generic |
| 14 | `widthLabel` | 1 | 0 | 1 | — | generic |
| 15 | `widthColumn` | 2 | 1 | 2 | — | generic |
| 16 | `widthHalf` | 3 | 0 | 1 | — | generic |
| 17 | `widthNarrow` | 2 | 0 | 1 | — | generic |
| 18 | `hostile` | 3 | 1 | 1 | — | generic |
| 20 | `selectionTitle` | 2 | 0 | 1 | — | generic |
| 21 | `selectionNote` | 15 | 1 | 3 | — | original |
| 22 | `selectionNone` | 7 | 2 | 2 | — | generic |
| 23 | `selectionShown` | 4 | 1 | 1 | — | generic |
| 24 | `scopeField` | 1 | 0 | 0 | — | generic |
| 25 | `startField` | 1 | 0 | 1 | — | generic |
| 26 | `endField` | 1 | 0 | 1 | — | generic |
| 27 | `selectOffsets` | 2 | 1 | 1 | — | generic |
| 28 | `paintSelection` | 2 | 0 | 1 | — | generic |
| 29 | `removeHighlight` | 3 | 1 | 1 | — | generic |
| 31 | `scopeDirections1` | 3 | 2 | 2 | — | generic |
| 32 | `scopeDirections2` | 3 | 1 | 2 | — | generic |
| 33 | `scopeStimulus` | 3 | 0 | 1 | — | generic |
| 34 | `scopeStem` | 3 | 1 | 1 | — | generic |
| 35 | `scopeInlineStimulus` | 3 | 1 | 1 | — | generic |
| 36 | `scopeOption` | 4 | 1 | 1 | — | generic |
| 37 | `scopeSource` | 3 | 0 | 1 | — | generic |
| 38 | `scopePrompt` | 3 | 1 | 1 | — | generic |
| 39 | `scopeExplanation` | 3 | 1 | 1 | — | generic |
| 40 | `scopeModel` | 4 | 1 | 1 | — | generic |
| 41 | `scopeSample` | 3 | 0 | 1 | — | generic |
| 42 | `blockCount` | 5 | 1 | 2 | — | generic |

### `exams/exam-1/manifest.yaml` · 3 entries

| Line | Key | Tokens | OCR | Notes | Comparator | Class |
|---:|---|---:|---:|---:|---|---|
| 10 | `section1 ¶1` | 28 | 2 | 2 | D | original |
| 15 | `section1 ¶2` | 23 | 2 | 3 | D | original |
| 23 | `section2 ¶1` | 55 | 2 | 2 | F §3 | original |

### `exams/exam-2/manifest.yaml` · 3 entries

| Line | Key | Tokens | OCR | Notes | Comparator | Class |
|---:|---|---:|---:|---:|---|---|
| 10 | `section1 ¶1` | 28 | 2 | 2 | D | original |
| 15 | `section1 ¶2` | 23 | 2 | 3 | D | original |
| 23 | `section2 ¶1` | 57 | 2 | 2 | F §3 | original |

### `exams/exam-3/manifest.yaml` · 3 entries

| Line | Key | Tokens | OCR | Notes | Comparator | Class |
|---:|---|---:|---:|---:|---|---|
| 10 | `section1 ¶1` | 28 | 2 | 2 | D | original |
| 15 | `section1 ¶2` | 23 | 2 | 3 | D | original |
| 23 | `section2 ¶1` | 59 | 2 | 2 | F §3 | original |

### `exams/exam-4/manifest.yaml` · 3 entries

| Line | Key | Tokens | OCR | Notes | Comparator | Class |
|---:|---|---:|---:|---:|---|---|
| 10 | `section1 ¶1` | 28 | 2 | 2 | D | original |
| 15 | `section1 ¶2` | 23 | 2 | 3 | D | original |
| 23 | `section2 ¶1` | 57 | 2 | 2 | F §3 | original |

### `exams/exam-5/manifest.yaml` · 3 entries

| Line | Key | Tokens | OCR | Notes | Comparator | Class |
|---:|---|---:|---:|---:|---|---|
| 10 | `section1 ¶1` | 28 | 2 | 2 | D | original |
| 15 | `section1 ¶2` | 23 | 2 | 3 | D | original |
| 23 | `section2 ¶1` | 57 | 2 | 2 | F §3 | original |
