# Issue #84 · Independent Astra verdict

**Choose A (`bff90cf`), 95/100. B (`ac054e5`) scores 83/100.** Both restore ordinary selections correctly in Chromium and WebKit. A carries the requested block identities, requires explicit permission to annotate each rendered passage, and checks both endpoints before painting. Its attempt-wide save operation also prevents a caller from accidentally exceeding the record limit. Adopt B’s range-preserving edit operation and its browser tests for text fields.

I reviewed only the three Git archives, issue #84 and the clean repository specifications, including DEC-41, DEC-47 through DEC-53 and ADRs 0001 and 0002. The common base is `ceb5aa0`. The sheet, its activation controls and a complete exam screen belong to later work. I awarded no points for extra controls or visual similarity.

## Common rubric

Both candidates passed the nine explicit acceptance checks in the independent reproduction. The score difference comes from the wider issue scope, the documented safeguards each API needs and the coverage shipped with each candidate.

The first eight rows assess the issue’s functional scope and acceptance criteria. The last two assess verification and architecture. Scores allow partial credit for working behavior that needs extra caller safeguards.

| Criterion | Max | A | B | Evidence and deductions |
|---|---:|---:|---:|---|
| Serializable range, block identity and offsets | 14 | 14 | 11 | Both store half-open UTF-16 offsets. A adds both block paths. B identifies only the whole block list. A scope can contain many blocks. |
| DOM round-trip and painting | 12 | 12 | 12 | Both passed single-block, inline code, emphasis, cross-block, table, log, nested message and excerpt tests. Leaf offsets stayed contiguous and gutters stayed unmarked. |
| Allowed content, blanks and cross-scope rule | 10 | 10 | 6 | A rejects cross-scope selections. B clips to one scope. Both rules are documented and valid. B’s default and gallery also accept directions and answer explanations. |
| Response editor and note exclusions | 7 | 7 | 7 | Both rejected textarea selections, a stale document selection under field focus, and selections inside a contenteditable response. |
| Duplicate occurrence, navigation, reflow and 200% zoom | 12 | 12 | 12 | Both restored the chosen occurrence and exact characters across remounts and line wrapping in both engines. |
| Overlap, editing, removal, note and style | 14 | 12 | 14 | Both find the earliest overlap and restore either survivor. A lets an edit replace the saved range with the triggering selection. B restricts edits to note and style. |
| Engine snapshot, question and stimulus ownership, source sharing and caps | 12 | 12 | 9 | Both restored engine records, isolated question content and shared stimuli and sources. B requires the caller to supply the attempt count and keep owner-local identities separate. |
| Robustness under stale offsets, split Unicode and dense overlap | 9 | 7 | 3 | A rejects stale endpoints and uses one mark per covered piece. B can paint an unresolvable range and creates many nested marks. Both need a consistent rule for half a surrogate pair. |
| Shipped unit and browser evidence | 7 | 6 | 6 | Both include jsdom and real mouse tests. A lacks a shipped browser field test. B tests remount before zoom and reflow after zoom, leaving remount at 200% to the independent check. |
| Module boundaries and browser compatibility | 3 | 3 | 3 | Both read the renderer’s DOM contract without Preact in the selection module and render text runs through Preact. Neither needs the CSS Custom Highlight API. |
| **Total** | **100** | **95** | **83** | **A leads by 12 points.** |

## Reproduction and findings

I bundled the archived renderer, public annotation functions and real engine into the same temporary harness for both candidates. I used the appropriate signatures for each, supplied B’s scope filter and whole-attempt count for normal usage, and separately exercised defaults and each unmodified gallery. I checked the actual DOM text, mark coverage by identity, leaf offsets and reconstructed Range after JSON serialization and fresh engine restore.

- **Mouse and reflow.** Dragging through inline code and emphasis selected `twin sudo echo al` at offsets [6, 23) in both engines. The painted text matched exactly. A marked paragraph grew from 66 to 220 CSS pixels when the pane narrowed from 664 to 200 pixels. I unmounted the view, reduced the viewport from 1280 × 768 to 640 × 384, restored an engine snapshot and mounted it again. The marks and restored ranges still matched. This is ADR 0002’s effective 200% viewport test. It does not exercise a native desktop shell.
- **Coverage at 200%.** With the Custom Highlight API unavailable, each candidate painted, remounted, restored and removed a range on all 320 reading lists comprising 327 top-level blocks from the full fixture in each engine. The sweep reused one test scope for each isolated list. Separate ownership checks saved question 10’s stem and shared stimulus, navigated to question 11 and restored the shared record only. A Section II source also restored across the tab and combined view.
- **Overlap and edit stability.** Three overlapping records survived re-selection, style and note edits, reload, and removal of each record in turn. Each engine also passed 90 deterministic operations per candidate on already painted content, with 48 additions, 12 edits, 30 deletions and 10 engine restores. The final 18 records matched. Both painted a 2 px dark inset underline after a style edit.
- **Field boundaries.** For a stem-to-editor selection, Chromium retained the endpoint inside the editor and both rejected it. WebKit moved the endpoint to the document body before the editor. A rejected the resulting cross-scope selection and B kept only the stem. An initial probe assumed both engines preserved the editor endpoint. Inspecting the live range explained the difference. No editor or note text was anchored.
- **Read-only content.** In the supplied gallery, select the first five characters of Section I directions and then of the first answer explanation. Invoke the gallery’s highlight action each time. Both browsers painted `Place` in both forbidden scopes in B. A painted neither. Both painted the same text in the stem. B’s explicit `isAnnotatableScope` filter works on its documented exam scope names. The gallery omits it and uses a different naming scheme.

## Corrections and ports

### A · recommended base

1. **Preserve the original anchor when editing.** Save [0, 6) and [4, 9) over `abcdefghij`, then select [5, 7). Both choose order 1. Using that triggering range and existing order with A’s `saveAnnotation` changes `abcdef` to `fg`. Passing the matched record’s original anchor works. Port B’s `updateAnnotation` signature so the caller supplies only identity, note and style. Test that changing note or underline never changes either endpoint.
2. **Reject or normalize invalid UTF-16 boundaries before saving and painting.** A programmatic [1, 2) in `a🔑b` splits the key across two text nodes. B protects the pair but paints `🔑b` while its restored range still contains only the high surrogate. Both correctly handle a normally selected whole emoji. Apply one rule to capture, payload validation against content, restoration and cuts. Do not copy B’s cut adjustment alone.
3. **Port B’s strongest coverage.** Add the actual textarea and contenteditable browser probes, character-position mouse helper, double-click duplicate check and whole-fixture round-trip tests. B’s versioned payload reader and distinct editing fill would also help future sheet integration. Keep A’s flat marks, endpoint checks, explicit scope opt-in and attempt-wide commands.

### B · fixes before choosing this design

1. **Restrict eligibility by default.** In `anchor.ts`, `accepted` accepts every scope unless given a filter. In `BlockGallery.tsx`, the annotation action calls it without one. Port A’s explicit reading-scope metadata or map the gallery’s IDs to eligible content. Simply adding the exam regex to the gallery would also reject its valid stems.
2. **Validate the entire range once.** Save [2, 10) in `alpha beta` then render `alpha` under the same key. Both range resolvers return null. A paints nothing, while B’s `piecesOf` paints `pha`. Moving the endpoint into a different block without changing concatenated text also goes undetected by B. Port A’s endpoint paths and bounds check before splitting. This is a stale-data test, separate from ordinary reflow. The engine already checks the exam hash.
3. **Make limits and identity safe across owners.** With 400 records split across two owners, B’s default `addAnnotation` for a third owner succeeds. Passing `countAnnotations` correctly rejects it. Both accept notes of 250 UTF-16 units and reject 251. B’s first question and set records both have order 1. Applying `removeAnnotation` to their combined `annotationsOf` result deletes both. Single-owner operations work as documented. Require the whole store for writes and use an owner-qualified identity or attempt-wide order.
4. **Bound DOM growth.** For 80 nested intervals [i, 165 − i) on a 165-character run, A used 159 mark elements and B used 6,400. For 400 coincident intervals the counts were 1 and 400. Both retained coverage. Port A’s one element per piece with all covering identities and document which style wins. B currently shows the last style and edits the first affected record.
5. **Remount at the reduced viewport in the shipped browser suite.** Reuse A’s navigation sequence after changing the viewport. Also assert that directions and explanations cannot be painted and that an invalid endpoint leaves no partial mark.

## Verification record

All three archives passed generation, lint, type checking, unit tests and development build with the frozen dependencies installed offline. Browser runs used Playwright 1.66.0, Chromium 160.0.8195.19 and WebKit 27.2. These are local reproductions. Hosted app and app-e2e runs were outside this archive-only review.

| Run | Base | A | B |
|---|---:|---:|---:|
| Unit tests passed | 730 | 750 | 771 |
| Renderer browser tests passed | 58 | 58 | 58 |
| Annotation browser tests passed | Absent | 6 | 6 |
| Full Playwright suite | Renderer subset only | 220 passed, 2 skipped | 220 passed, 2 skipped |
| Independent browser cases completed | — | 18 | 18 |

Each candidate passed 106 cases in chromium-http, 106 in webkit-http and eight in chromium-file. The annotation tests comprise three cases in each HTTP project. The renderer and annotation counts are included in each full suite. The two skips are intentional failure-injection tests. Independent cases include diagnostic measurements, so their completion does not imply that every measured behavior is correct.

**Recorded annotation assertion counts** combine both HTTP projects and count requirement-helper invocations. They exclude unrelated tests and independent probes.

| Requirement ID | A | B |
|---|---:|---:|
| DEC-02 | 4 | 0 |
| DEC-41 | 2 | 2 |
| DEC-47 | 2 | 2 |
| DEC-48 | 2 | 0 |
| DEC-49 | 2 | 0 |
| DEC-50 | 2 | 2 |
| DEC-51 | 4 | 4 |
| DEC-53 | 2 | 0 |
| UI-ANN-14 | 2 | 0 |
| UI-ANN-20 | 2 | 2 |
| UI-ANN-23 | 2 | 0 |
| UI-FRQ-15 | 2 | 0 |
| UI-SPLIT-09 | 2 | 2 |
| **Total** | **30** | **14** |

**Generated screenshot names** are recorded for traceability. Each name has the prefix `annotations--` and suffix `.png` in each HTTP project. No reference images were used.

- **A** produced `log-mouse`, `log-narrow`, `log-restored-200`, `overlap-restored-200`, `overlap-removed-200` and `table-restored-200`.
- **B** produced `painted-log-column`, `painted-log-narrow`, `painted-log-zoom-200`, `overlap-three` and `overlap-after-removal`.
