# 0007: Highlights and notes in a plan sitting

- Status: accepted (2026-12-21), issue #452 (ME0.15, ME0.16)
- Applies to: the annotate tool in a versioned plan sitting, the `annotations` field of a v2 attempt's items, restore
  and import of v2 snapshots, the read-only views of a plan item, and the choice gesture rule of ADR 0005 section 5
- Room: clean. Every word, fixture and figure here is our own; no exam description, reference screenshot or other
  restricted material was read.
- Authors: the orchestrator's ruling on #452, which took Claude Fable 5.2's storage shape and declined GPT-6.3 Astra's
  preserve-and-disable reset; recorded and built by Claude Opus 5.5 as the ui-route owner

## Summary

A plan sitting gets the legacy sitting's annotate tool. A highlight is anchored to an item, one of the item's surfaces
and offsets into that surface's package text. It is kept in the item's existing `annotations` field, written only by
the session's existing `annotate` command, and travels in the existing version 2 snapshot and `apcy-attempt` file. A
payload this build cannot read removes every highlight of the attempt, with a notice, and keeps everything else.
Highlights never change an answer, a strike or a mark.

## 1. Anchors

**Ruling.** An anchor is the item ID, a surface key and `{ startBlock, endBlock, start, end }`.

- **Surface keys.** `stem`, `passage` and `choice:<letter>`. `passage` is accepted only on an item with #373's optional
  `passage` field; whichever of #373 and #452 merges second wires the passage surface. A choice key names one of the
  profile's option letters, and only on a choice item.
- **Scope text.** A surface's text is its package strings joined in document order with no separators: a paragraph's
  text; a table's header cells, then its body cells row by row; a diagram's node labels in authored order. Alt text,
  links and text drawn by CSS are not part of it.
- **Offsets.** `start` and `end` are half-open UTF-16 offsets into that text. A block path is the block's index in the
  surface. A choice's is always `"0"`.
- **Formulas.** ADR 0005 section 5 holds: a formula is atomic but counts its full source length. An endpoint inside a
  formula moves outward to its edge. A selection that ends just before a formula, or starts just after one, does not
  include it. Punctuation after a formula is its own run.
- **Spans.** A span may cross a display formula within one surface. It never crosses two surfaces:
  `captureSelection` clips it to the surface it starts in. A selection of whitespace alone is refused.

**Reason.** The renderer's text model (`app/src/render/versioned-plan.ts`) already reads these strings in this order,
so an anchor indexes the package and not the layout. An item and surface in the key, never in the anchor, means an
address and its anchor cannot disagree.

## 2. Storage and limits

**Ruling.**

- Highlights live in the existing `state.items[<item id>].annotations` as `{ v: 1, scopes: { [surface]: Annotation[] } }`.
  An `Annotation` is `{ anchor, style: { colour: 'yellow' | 'blue' | 'pink', underline }, note, order }`. The anchor
  carries no surface key. `order` is a positive integer, unique across the attempt, and records creation order.
- They are written only through the session's `annotate` command, for the open, writable item of this window's own
  part. The edit replaces only the item's `annotations`.
- The snapshot and the `apcy-attempt` file stay version 2. Export and import are unchanged, and an import still needs
  an attempt ID not in use.
- An attempt holds at most 400 records, and a note at most 250 UTF-16 code units, as in a legacy attempt (DEC-51). At
  capacity a record can still be edited and removed.
- If the attempt's edit budget (`fitsEdit`) refuses an edit, the sheet stays open and says so.

`app/src/engine/plan-annotations.ts` checks a payload against an item's surfaces, and an attempt's payloads together.

## 3. A payload this build cannot read

**Ruling.** At restore and at import, if any item's payload is not valid version 1, or the attempt's payloads break
the limits together, every item's `annotations` is removed and `annotationsReset` is set, as `calculatorReset` is for
calculator settings. The sitting then shows a notice. Answers, marks for review and strikes are kept. The reset is
saved the next time the attempt is opened.

**Reason.** Astra proposed keeping an unreadable payload and disabling Annotate for the attempt. That was declined: a
student could neither see nor change those highlights, and no later build of this app writes another version yet.

## 4. Package changes

**Ruling.** Highlights are bound to the attempt's `plan_hash` and are never re-anchored. As a second guard, an anchor
that does not resolve against the text drawn (an end inside a formula, past the end of the surface, or across a block
the surface no longer has) paints nothing and cannot be reopened.

## 5. Surfaces

**Ruling.**

- A stem (its tables and diagram labels included), a passage and each choice can be annotated.
- A prompt included to read in a later part, and a stem drawn in the results, paint their saved highlights to read.
  They have no keyboard stops, a click on a mark opens nothing, and Annotate on an included prompt says it cannot
  change them.
- A handwritten question in written parts (#360, ADR 0006): its stem is the `stem` surface. Each part's stem is drawn
  with that part's completion mark in the response, outside the stem surface, and cannot be annotated; the results show
  it to read with no highlights. There is no surface key for a part. A highlight never changes a part's mark.
- Explanations, rubrics and worked answers cannot be annotated.
- Directions cannot be annotated. Most direction lines are app text, which `plan_hash` does not cover. A mark on an
  item would sit on directions shared by the whole part. A legacy sitting has none, and the frame closes the Directions
  panel when Annotate opens.

## 6. Choices

**Ruling.** Highlighting a choice never changes its answer, strike or mark.

- The gesture tuple of #447 (attempt, item, read-only, answer, struck) is unchanged.
- A click on a saved mark in a choice opens it, and is taken before the radio activates. This holds with text
  selected over the mark: only a press that selected text, by the rule of section 10, ends as a selection. One click
  that does not move, inside a selection it leaves as it was, opens the mark and never chooses
  (`watchSelectingPress` in `app/src/annotations/choice-gesture.ts`). The annotate tool applies this in every sitting.
- A highlight's keyboard stop is drawn after the radio group, so a key on it reopens the highlight and never chooses.
- A test checks that response, strikes and mark are identical before and after a highlight, a note and a removal on a
  choice (`app/src/shell/plan-annotate.test.ts`, `app/e2e/plan-annotate.spec.ts`).

## 7. Saving

**Ruling.** A session edit is asynchronous.

- The draft stays painted and Save shows that it is saving until the session settles the edit.
- A refused edit (the budget, or this window no longer owning the attempt) keeps the sheet open, says so and offers
  Retry.
- A draft is discarded on a takeover, when the prompt changes and when the part's time runs out.
- Export waits for edits still pending, these included.

## 8. The keyboard

**Ruling.** Where the keyboard cannot place a selection, as where the engine has no caret browsing, Annotate with
nothing selected offers each block in view as a whole: a menu under Annotate, one row per block of the stem, passage
and choices that shows any part of itself in the content band and the window. Choosing a row opens the sheet on that
block. Escape closes the menu and returns to Annotate. A saved highlight's stop is in the tab order, and Enter or Space
on it reopens the highlight.

## 9. Where it lives

- This record, with ADR 0005 section 5 and `docs/contracts.md`.
- The validator: `app/src/engine/plan-annotations.ts`. The session's `annotate` command and `inspectPlanSnapshot` use it.
- The adapter: `app/src/annotations/plan.ts`. It keys each surface `P:<item id>:<surface>` for the legacy store
  functions, whose scope check widens only to accept `P:`, and turns a change back into the item's whole payload.
- `useAnnotateTool` takes a `store`, `readOnly` and a `write` that may return a promise. The legacy sitting passes its
  engine's store and dispatch, so its behaviour is unchanged.

## 10. Follow-ups folded in

- **A drag over the range already selected is a selection.** A press and release that ends with text selected that
  reaches into the pressed choice does not choose if the pointer moved, by any distance, or the document's selection
  changed while the press was held, even when the selection ends where it was. A click that does not move still
  chooses. This is pinned in the #447 matrix (`app/src/annotations/choice-gesture.test.ts`) and in ADR 0005 section 5.
  If WebKit's `selectionchange` timing proves unreliable, the pointer movement decides there.
- **The formula lab keeps a worked answer's line breaks.** `.MathLab__explanation .Blocks__paragraph` is
  `white-space: pre-wrap`, as in the results.
- **Dropped.** R36 (a reload race in the development plan lab; a live sitting saves before an edit resolves, and
  `pagehide` flushes). R12, R13 and R15, as contrived (owner guidance, 2026-12-21).

## Consequences

- A plan sitting has no command shortcuts, since those belong to the legacy engine, so Annotate has none there
  either. The control is in the frame's header and in the tab order. The region keys are the one exception: F6 and
  Shift+F6 (and their Control + comma fallbacks) cycle a running plan sitting's regions as they do a legacy one's
  (#481).
- The passage surface is read from the item's `passage` field when the session checks a command, and from the
  manifest's item record at restore and import. #373's manifest summary marks such an item `passage: true` (its blocks
  stay in the question asset), which is all `planSurfaces` reads, so `validSnapshotAnnotations` is unchanged.
- Cancel while a save is pending closes the sheet; the save may still land. No new highlight opens until every
  pending save has settled.
