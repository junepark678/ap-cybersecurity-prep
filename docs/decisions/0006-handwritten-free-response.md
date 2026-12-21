# 0006: Handwritten free response in written parts

- Status: accepted (2026-12-21), issue #360
- Applies to: versioned `paper` items with written parts, the framed plan sitting, its review page and results, and the print response booklet
- Room: clean. Designed from `specs/calculus/bc-draft.md`, ADRs 0001 to 0005, `docs/contracts.md` and the #343 print pipeline in `tools/apcy/pdf/`. No restricted reference material was read.
- Author: Claude Opus 5.5, implementing #360.

## Summary

A free-response question that is answered by hand comes in lettered parts. The screen shows each part's prompt and
says which page of the response booklet it is written on. The student marks each part complete and nothing is typed.
The review page lists the parts. `apcy render` prints a response booklet from the same form, with one blank page for
each part, headed as the screen heads it and carrying the part's calculator rule. Keys and rubrics never appear in the
sitting or in a student document. Digital scratchwork is deferred. Notes stay apart from the scored response.

The Cybersecurity typed-response workflow, the legacy package and its hashes are unchanged. A versioned `paper` item
without parts keeps ADR 0003's completion flag and its ruled space in the question booklet.

## 1. Parts in the plan

**Ruling.** A v2 `paper` item may carry `parts`, a list of 1 to 26 records `{part, stem}`. The letters run `a`, `b`,
`c` and on, in order, so a part's letter is its identity within the item. Only `paper` items may have parts. The
validator reports any other use, or a letter out of sequence, as `item.parts`. A part's `stem` holds v2 blocks under
the same math, table and flow-diagram checks as the item's stem. The manifest's item summary lists the letters
(`"parts": ["a", "b", "c"]`), so the engine can check a response before the question asset loads. The loader requires
the question asset's letters to match the summary. Two `paper` items of one module cannot share a display number,
because the number heads their booklet pages. Such a pair fails as `item.number`. Different modules may repeat a
number, since each module has its own booklet.

**Reason.** The BC blueprint already letters parts `a` to `d` and names points `a1`, `a2` and so on. Results name a
part `<item>/a`. A closed, ordered list keeps the letters stable across the screen, the booklet and the results, and it
leaves items without parts and every legacy hash unchanged.

## 2. Completion per part

**Ruling.** For a `paper` item with parts, the response is the list of letters the student has marked complete. Each
letter appears once, in the item's own order. `[]` means none is marked and `null` means no work has been recorded yet.
Any other shape is refused when it is sent and when a saved or imported attempt is restored. The item counts as
answered in the navigator, the review card and the results only when every part is marked. An item without parts keeps
the boolean flag of ADR 0003 §3. This extends that section and changes no other kind.

**Reason.** Paper work is scored by hand, so the app stores progress only. Storing letters, not text, keeps a saved
attempt free of answers. It also keeps the record small and lets results show each part's state without any key.

## 3. On screen

**Ruling.**

- **Guide.** A paper item with parts opens with a guide. It says to answer by hand in the response booklet, that
  nothing is typed, and the section's calculator rule, stated for every part. The guide shows no calculator line for a
  read-only include.
- **Parts.** Each part is a list item and a region named by its heading, "Part (a)". It shows its stem, then the
  booklet page heading it is written under, "Question 3 (a)", and its own checkbox. A tick and the word "complete"
  show a marked part, so the state never rests on colour. A count closes the list.
- **Review page.** Under the review card, a "Written parts" list names each handwritten question in the review scope.
  Each question name is a link that opens it. Each part shows a tick or an empty mark with "complete" or "not marked".
- **Read-only includes.** These show their marks disabled.
- **No keys.** The sitting loads no answer asset (ADR 0003 §6). The browser tests check that no `answers/` or
  `route-keys/` request is made and that no key or rubric text shows.
- **Figures.** Tables and flow diagrams take their `alt` text as their accessible name. Plots and other artwork are
  figure blocks (ADR 0008, #448), which a part's stem may hold.
- **Narrow windows and zoom.** The frame keeps its 960 px minimum (DEC-02) and scrolls inside itself. Every part's mark
  stays reachable and keyboard operable at 320 px and at 200% zoom. Tab reaches the marks in reading order.

**Reason.** The student needs to see which booklet page takes each part, and the review needs to show missed parts
without typing.

## 4. Response booklet

**Ruling.** For each module with an item in parts, `apcy render` writes `responses-<module>.pdf` with the same
LuaLaTeX template as the other plan documents. No second PDF stack is added.

- **Cover.** The cover lists every page in order: its page number, its heading and its calculator rule.
- **Part pages.** One page follows for each part, in question and part order. Each is headed "Question N (x)" with the
  item's ID and the part's calculator rule: the module's mode, as the sitting states it. A blank frame runs to the foot
  of the text block.
- **Page check.** TeX stops with an error if a part's page is not the page the cover lists.
- **Question booklet.** The question booklet prints each part under "Part (x)" and points to the response booklet's
  pages in place of ruled space. The answer sheet names the same pages.
- **No keys.** No prompt, key or rubric text is printed in the response booklet. The render check refuses any question
  booklet, answer sheet or response booklet that prints a key, worked answer or rubric line from the form. The check
  runs twice. Before typesetting, it compares the authored text the document prints. After typesetting, it compares
  the text extracted from the PDF. Both sides drop white space and math delimiters, so a line whose formula was typed
  as math or as plain text still matches. A line with fewer than 16 characters of content is not checked, because a
  short result such as \(\frac{1}{\sqrt{2}}\) recurs in ordinary prompts. Content is counted without white space
  or TeX syntax. Editorial review covers those lines.

Items without parts keep their ruled space, and their forms produce no response booklet.

**Reason.** A booklet with one blank, framed page per part gives each part the same space, with no prompt to work
around. It maps the screen's headings one to one. Printing the calculator rule on every page means a student does not
need the question booklet to know whether a calculator is allowed.

## 5. Digital scratchwork and notes

**Ruling.** Digital scratchwork is deferred. The app gives a handwritten part no on-screen scratch area, because the
work is done on paper. Notes and highlights stay in an item's `annotations` (#452), apart from its `response`.
Marking a part never reads or changes them, and a note never counts as a part's work or as a response. Results and
scoring read only the response and the judgments.

**Reason.** A scratch area would be a second place for work that is scored on paper. A later issue can add one as a
separate record without changing the response contract.

## 6. Not decided here

- A calculator rule per part. The runtime profile sets the calculator per module, so every part of a question has the
  module's rule. A part-level rule would need a plan contract change.
- Returning to an earlier free-response part after it locks. This is an open question in `specs/calculus/bc-draft.md`.
  Earlier parts stay read-only includes as before.

## Consequences

| Ruling | Changes | Tests |
| --- | --- | --- |
| §1 parts | `versioned-plan` and `versioned-manifest` schemas, `tools/apcy/versioned.py`, `app/src/content/versioned.ts` | `tests/test_versioned_plans.py`, shared `validation-cases.json`, `src/content/versioned.test.ts` |
| §2 completion | `engine/plan-session.ts`, `engine/plan-snapshot.ts`, `shell/plan-frame.ts` | `src/engine/plan-session.test.ts`, `src/shell/plan-frame.test.ts` |
| §3 screen | `screens/question/Responses.tsx`, `shell/plan-sitting.tsx`, `screens/results/PlanResults.tsx` | `src/screens/question/QuestionPane.test.ts`, `e2e/frq-paper.spec.ts` (Chromium and WebKit) |
| §4 booklet | `tools/apcy/pdf/plan.py`, `booklet.latex`, `checks.py` | `tests/test_plan_pdf.py` |
