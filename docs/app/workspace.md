# Section II workspace and review

[Issue #92](https://github.com/junepark678/ap-cybersecurity-prep/issues/92) (B3.4) · ROOM-CLEAN

Written from `specs/ui` (UI-FRQ-12 to UI-FRQ-21, UI-SPLIT, UI-NAV, UI-REVIEW), the practice decisions DEC-20, DEC-25,
DEC-38 to DEC-41, DEC-44, DEC-46, DEC-51 and DEC-53 to DEC-61, R17, and [ADR 0001](../decisions/0001-exam-app-architecture.md)
sections 2, 5, 6 and 12. Where an issue detail and a ruling differ, the ruling wins. No other source was used.

## Pieces

| Module | What it is |
|---|---|
| [`screens/workspace/model.ts`](../../app/src/screens/workspace/model.ts) | Pure: the package's sources and parts in order with their annotation scopes, the tab list, the engine slice the screen draws (`workspaceState`), the reading rule (`partAtScroll`) and tab keys (`moveTab`). |
| [`screens/workspace/view-state.ts`](../../app/src/screens/workspace/view-state.ts) | `createWorkspaceView()`: the window's selected tab, each tab's left offsets (the pane and each table, log and code block), the right pane's offset and pending focus requests. Not engine state, so it is not saved; it lives for the sitting window and survives the review page. |
| [`screens/workspace/Workspace.tsx`](../../app/src/screens/workspace/Workspace.tsx) | S8: the B1.4 split, the tab strip over the left pane, the sources, and on the right the directions lead and the five parts, each with its prompts and a B3.5 response box. |
| [`screens/navigator`](../../app/src/screens/navigator/model.ts) | The parts menu (S8) and the review page (S9) reuse the Section I grid with letters (`GridCell.letter`), no marks, and the two-entry and one-entry legends. |
| [`screens/frame`](../../app/src/screens/frame/model.ts) | The "Part A of E" pill, Back and Next, and the Section II early-end confirmation. |

The shell ([`root.tsx`](../../app/src/shell/root.tsx)) owns the `WorkspaceView`, passes the directions lead (screens
cannot import each other, ADR 0001 section 12) and turns Back, Next, a menu letter or a review letter into a focus
request for that part.

## Behaviour

- **Layout (DEC-54 to DEC-57).** Sources on the left under a fixed strip of seven tabs, All Sources first; the parts
  on the right after the lead (DEC-20). The divider starts at half (also after Section I moved it), keeps 30% to 70%
  and is the engine's `dividerRatio`. Each column is `min(664px, pane − 64px)`, centred (DEC-38). Each pane scrolls
  alone; the page and the frame never scroll. Row numbers stay inside the pane at every divider position (DEC-41).
- **Tabs (DEC-55).** The strip has one Tab stop. Left, Right, Home and End select tabs. Each view restores its own
  vertical position and the horizontal offset of each wide block, including after review. New views open at the top.
- **Current part (DEC-59).** Focus in a box or its toolbar makes the part current. When the student scrolls the right
  pane (wheel, touch, scroll keys on the pane, its scrollbar), the current part is the last heading at or above the
  pane's top, A by default and E at the end of the range. A jump scrolls the heading to the top (or as near as the
  range allows) and focuses the box; programmatic scrolling never changes the part.
- **Responses (DEC-56 to DEC-58).** Each box is the B3.5 editor bound to its letter; every edit is a `setResponse`.
  Select All, Delete and Undo stay inside one box; Tab leaves it.
- **Answered (DEC-60, DEC-61).** A part is answered when its text has a non-space character (`isAnswered`). The menu
  legend is Current and Unanswered, the review legend Unanswered alone; no marks.
- **Review (S9; DEC-44, DEC-46, DEC-25).** "Section II Parts", the guidance for blank parts, and A to E. A letter or
  Back returns to that part's box with the tab and offsets kept. Next opens the early-end confirmation when the timing
  is untimed or allows an early end; strict timing has no Next. Ending needs the acknowledgment and finishes the exam.

## Input before every change

`commitResponseInput()` runs before every tick, before every command the screens dispatch and on page lifecycle
events, so unfinished input reaches the engine before a lock or a screen change ([editor.md](editor.md)).

## Reading tools

The annotation sheet shows provisional and saved highlights on sources and prompts. Each source has one
scope across its own tab and All Sources. Each prompt has a separate scope for its part and subpart.
Response wrappers carry `data-apcy-no-annotate` so selecting an answer cannot create a highlight.
The [line reader](reading-aids.md#section-ii) follows the active source or prompt pane. The tab strip stays
above the sources. Every response wrapper carries `data-reader-exclude` and stacks above the mask. The
editor keeps its selection and keyboard controls while the reader stays on the last reading region.

## Evidence

Unit: [`model.test.ts`](../../app/src/screens/workspace/model.test.ts),
[`workspace.test.ts`](../../app/src/shell/workspace.test.ts) and the navigator and frame model tests. Browser:
[`workspace.spec.ts`](../../app/e2e/workspace.spec.ts), one assertion per point of the ruling tagged with its decision
id, with screenshots of the first source with part A, All Sources, a long response, the parts menu, the review page,
the early-end dialog and the three required viewports. [Reader tests](../../app/e2e/reader-workspace.spec.ts)
check the visible dimming, response controls, notes, zoom and keyboard operation on the same screen.
