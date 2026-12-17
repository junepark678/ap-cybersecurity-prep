# Bakeoff verdict: #84 (B2.3) Anchor annotations to text ranges that survive re-render

- **Judge:** independent Opus judge. Clean room: I used only the repository's specs (issue #84, ADR 0001, ADR 0002, `specs/ui/decisions.md` DEC-47 to DEC-53) and general knowledge. I read no reference material, discovery files, audits or other verdicts.
- **Base:** `ceb5aa0`
- **Candidate A:** `bff90cf` (2 commits: `e93a9cd` and `bff90cf`)
- **Candidate B:** `ac054e5` (1 commit)
- **Method:** I extracted each commit with `git archive` into its own clean tree and installed dependencies from the unchanged lockfile. Both candidates add the same dependency, `jsdom ^31.3.0`, and their lockfiles are byte-identical. Each tree ran gen, lint, type-check, Vitest, the dev build and the full Playwright suite in the Playwright container. Chromium was 160.0.8195.19 and WebKit was 27.2, with `@playwright/test` 1.66.0. I then ran one candidate-neutral browser probe spec against both galleries, plus jsdom probes on the painters. I edited no checkout, made no GitHub writes and started no agents.

## Verdict

**B wins: 90 / 100. A scores 85 / 100.**

Both candidates are sound and close. Both meet every acceptance criterion as written, both pass their full suites in Chromium and WebKit, and both paint and restore correctly under re-wrap, navigation, 200% effective zoom and a true 2× device scale. The decisive difference is how each handles a selection made in a real browser. **A anchors nothing when a student triple-clicks a one-paragraph stem, in both engines.** The browser ends that range at offset 0 of the next element, which lies outside the stem's scope, so A's cross-scope rule rejects the whole selection. A drag from the stem down onto the next card's label is rejected the same way. Most stems are a single paragraph, so this is a common gesture. B's documented clipping rule handles all of these cases.

A is stronger on the data model. It records block ids, which the issue's scope asks for. It rejects stale anchors, gives records attempt-wide unique ids, enforces the 400-annotation cap inside the API, and makes annotation opt-in through a storage key separate from the DOM scope id. These are worth porting into B (see the Ports section below).

## Mechanical results

| Check | A (`bff90cf`) | B (`ac054e5`) |
|---|---|---|
| gen / lint / type-check | pass / pass / pass | pass / pass / pass |
| Vitest, whole app (base: 730) | 750 passed, 32 files | 771 passed, 34 files |
| Vitest, annotation-specific | 16 (2 files) | 36 (4 files) |
| Own `annotations.spec.ts`, chromium-http + webkit-http | 6/6 | 6/6 |
| Full Playwright suite, 3 projects | 220 passed, 2 skipped, 0 failed | 220 passed, 2 skipped, 0 failed |
| Judge probes (below), Chromium + WebKit | 10/12 (P1 fails in both engines) | 12/12 |

### Judge probes (same spec run against both galleries)

| Probe | A | B |
|---|---|---|
| P1: triple-click a one-paragraph stem, then annotate | **No anchor** in Chromium and WebKit. The selection ends at `H3/0` of the next card, so A rejects it as cross-scope. | Full paragraph painted in both engines |
| P2: drag from mid-stem past the end of the line, into blank space | Correct (`stem for question 1.`) | Correct |
| P3: drag from the stem down onto the next card's label, which is outside every scope | Rejected, no anchor | Clipped to the stem part |
| P4: true `deviceScaleFactor: 2` at a 640×384 viewport; mouse drag across table cells, then narrow pane, then switch exam away and back | Same 19 characters at offset 72 in every state | Same |
| P5: stale stem selection while a text input holds a selection, plus a contenteditable outside the content | 0 marks | 0 marks |
| P6: outer [10,60), nested [20,30), touching [60,90) on log rows; per-record text; then remove all | Per-record text exact; `outerHTML` after removal identical to the original | Same |
| jsdom J1: anchor or mark past the end of the text | Not painted; endpoint-block check rejects it | **Painted partially** (`beta gamma`) |
| jsdom J2: reversed or fractional offsets passed straight to the painter | Painter splits runs and paints a fractional piece, but `annotationsFor` filters these out first | `drawable()` drops them |

On P3: rejecting and clipping are both allowed by the acceptance criterion, and each candidate documents its rule. I score A down for P1, where the student has selected text within one stem. I do not score A down for P3.

## Rubric (identical for both, 100 points)

| # | Criterion | Max | A | B | Notes |
|---|---|---:|---:|---:|---|
| 1 | Anchor model: plain data, fit to the issue's "block id plus start and end text offsets", cross-block, engine-snapshot round trip | 15 | 14 | 12 | A: `{scope, startBlock, endBlock, start, end}`, round-tripped through a fresh engine restore. B: `{scope, start, end}`, also round-tripped, but it has no block id, which departs from the issue's scope text and loses stale detection. |
| 2 | Selection capture in real browsers: mouse drag, triple-click, drag past the line end, cross-block, table cells, log rows | 15 | 9 | 15 | A fails P1 in both engines. Paragraph-level selection of a single-paragraph scope is a primary gesture. B passes every probe. |
| 3 | Stem-to-option and outside-content rule: documented and tested in both directions | 8 | 7 | 8 | A rejects in both directions (README, unit and e2e). B clips to the start scope, then the end scope; the rule is written out in `anchor.ts` and the README and tested for both cases. |
| 4 | No anchor from a response editor or note field, including a stale document selection while the field has focus | 7 | 6 | 7 | Both are correct in my browser probe. A's own tests cover this in jsdom only; B's also cover it in Chromium and WebKit with a note textarea and an editor stand-in. |
| 5 | DOM painting: a render input (ADR 0001 §2), #77's run contract kept, gutters and colons never marked, exact restore after removal | 12 | 11 | 11 | Both split runs in the render plan, keep one text node per offset element and restore `outerHTML` exactly (P6). A uses one flat `<mark>` per piece listing every covering order; B nests one `<mark>` per record. |
| 6 | Overlaps and removal: both restore, removing one leaves the other | 8 | 7 | 7 | Both are correct (unit, e2e, P6). In A the earliest record's style hides the later one inside the overlap. In B the later fill shows and each record keeps its own element, which suits DEC-50 click targets. The spec settles neither choice. |
| 7 | Re-render robustness: pane resize and re-wrap, navigation remount, 200% zoom, WebKit | 10 | 10 | 10 | Both are verified in their own specs and in P4 at a true 2× device scale. |
| 8 | Storage model (DEC-51): per question; per set stimulus shared across the set; source shared across tab and All Sources; 250-character and 400-record caps; created order | 10 | 9 | 7 | A: section-qualified keys, attempt-wide unique `order`, the 400 cap enforced inside `saveAnnotation`, and source sharing through a storage key independent of the DOM id. B: per-owner `{v:1, items}` and correct set sharing, but `addAnnotation` defaults `attemptCount` to the list length (its own gallery never passes it), `order` is unique only within an owner (a question's #1 and its set's #1 can collide when shown together), and source owners are left to later screens with the same DOM scope id for both views. |
| 9 | Robustness to stale or malformed data | 5 | 4 | 3 | A validates on read and refuses anchors whose endpoint blocks do not match. B validates on read but paints an out-of-range mark partially (J1). |
| 10 | Test evidence: each acceptance criterion covered, requirement-id assertions, named screenshots | 6 | 5 | 6 | Both cover every criterion with `checkRequirement` and `shot`. B adds a sweep of every fixture scope (more than 60 scopes in fx-full), mouse-made overlaps, and editor and note exclusion in both browsers. A adds computed-style assertions for DEC-48 and DEC-49. |
| 11 | Architecture and conventions: module boundaries (ADR 0001 §12), tokens traced to ids (§3), docs | 4 | 3 | 4 | Both keep `annotations/` free of Preact and painting in `render/`. A's lower edge is a raw `rgb(0 0 0 / 20%)`, which does produce a 20% darkening but is not a token. B adds three edge tokens with DEC-48 ids (I checked the values: each is its fill × 0.8), plus `--highlight-edge`, `--highlight-underline` and an editing-fill modifier ready for B2.4. |
| | **Total** | **100** | **85** | **90** | |

## Acceptance criteria checklist

| Acceptance criterion | A | B |
|---|---|---|
| Select, serialize, re-render and restore give the same text: single-block, cross-block, in-table, in-log | ✓ (7 cases, including message, excerpt and a surrogate pair) | ✓ (8 cases plus the fixture-wide sweep) |
| Two overlaps both restore; removing one leaves the other | ✓ | ✓ |
| After a pane resize that re-wraps lines, the same characters are covered | ✓ | ✓ (asserts that the line count grows) |
| Stem-to-option selection rejected or clipped by a documented rule | ✓ rejected | ✓ clipped |
| Anchors are plain data and round-trip the engine snapshot | ✓ | ✓ |
| e2e mouse selection in Chromium confirms the painted text | ✓ (also WebKit) | ✓ (also WebKit) |
| One of two identical strings anchors only that occurrence | ✓ | ✓ (mouse double-click in e2e) |
| No anchor from a response editor or note field | ✓ (jsdom) | ✓ (jsdom and both browsers) |
| ADR 0002: tests pass at 200% zoom and in `webkit-http` | ✓ | ✓ |

## Required corrections

**B (the winner), before merge or as an immediate follow-up:**

1. Enforce the 400-record cap inside the API. Make `addAnnotation` require `attemptCount`, or take the whole `annotations` map and call `countAnnotations` itself, instead of defaulting to `list.length`.
2. Make record identity unique per attempt. Either take `order` from the attempt-wide maximum, or qualify mark ids by owner. Otherwise a question's records and its set's records can share an id when B2.4 lists them together.
3. Do not paint a mark whose `end` exceeds the scope's text length. Skip it, as A does, rather than painting a partial range.
4. Default `accept` to "annotatable only" (`isAnnotatableScope`), or require it. With the current default, directions and explanations accept anchors whenever a caller forgets the filter.

**A (if chosen instead):** clip rather than reject when the part of the range outside the scope contains no text of another accepted scope. Triple-click and drag-past-the-card must anchor the in-scope text.

## Ports

**From A into B:**

- Endpoint block paths in the anchor (`startBlock` and `endBlock`, as the issue's scope asks), checked before painting so a stale anchor cannot colour different text.
- The opt-in annotation attribute (`data-apcy-annotations`), which separates the storage key from the DOM scope id. Two views of one source can then be mounted at once with distinct DOM ids and shared records.
- `saveAnnotation`'s attempt-wide `order` and its built-in 400 cap. Editing remains allowed when the attempt is at capacity.
- A's e2e computed-style checks for DEC-48 (background colour) and DEC-49 (2 px ink inset underline).

**From B into A (only if A is chosen):** the clipping rule, the DEC-48 edge tokens and the editing-fill modifier, the fixture-wide sweep test, the in-browser editor and note exclusion test, and the guard that keeps a surrogate pair together at a cut.

## Notes

- Both candidates add `jsdom` as a dev dependency only, which ADR 0001 §9 requires for annotation tests. The lockfile changes are identical.
- B also changes two test helpers to stop using `new URL(…, import.meta.url)` under jsdom. This change is harmless, and the whole suite stays green.
- Neither candidate uses the CSS Custom Highlight API, so the ADR 0002 feature-detection fallback requirement does not apply.
