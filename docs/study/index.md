# Maintaining the study index

Run these commands from the repository root after editing a guide, its key terms, a topic drill or a reference sheet.

```sh
uv run apcy study drills
uv run apcy study coverage --require-full
uv run apcy study index
uv run apcy study index --check
```

The index command rewrites changed pages in `study/`. Commit the checklist, glossary, eight-week plan and README together with the source edits. The check command reports stale or missing pages and leaves files untouched. Keep personal progress in a separate copy of the checklist.

Each objective needs a guide section and a worksheet for its topic. Coverage is measured against the five guides alone. The glossary takes definitions from the guides’ key-term lists. When definitions disagree, resolve the wording in the guides, including any separately listed abbreviations, then regenerate. Keep unit-specific examples after the shared definition.

The glossary shows each key-term sentence alone, away from the sentences around it. Write it so it makes sense without them. Name the subject instead of opening with “It”, “Its”, “Such” or “Here it”. Replace “that path” or “these settings” with the thing meant. The glossary tests reject a key-term sentence that opens with a word that depends on the sentence before it.

An abbreviation may stand for more than one term. Spell each meaning out in its own key-term sentence, for example `**Mandatory access control (MAC)**` and `**media access control (MAC) address**`, and do not define the bare abbreviation by itself. The glossary then lists the abbreviation with a link to every meaning, and each meaning names the others. A bare abbreviation defined on its own must still agree with every term that spells it out.

The plan orders units by increasing suggested periods. Weeks 4 through 8 each reserve one timed exam and one unit review. Until an exam is available, use that session to revisit unchecked objectives.

## Exam links

The checklist links to a question only when its exam has a source manifest and the council clears the current build. These links open records containing answers, so students should finish the timed attempt first. Missing builds, stale sources and incomplete approvals leave the exam marked “not yet released.”

Before generating pages for a released exam, compile the current source, restore or regenerate its reviewed presentation evidence, and confirm the approval state with `uv run apcy council status exam-1` (substitute the exam ID). A release check must use the same reviewed artifacts as the generation run. A fresh checkout without those build artifacts cannot establish approval.
