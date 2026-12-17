# Schemas

Owned by milestone A0.3 (content and exam-package contracts). Store data schemas here.

| File | Describes |
|---|---|
| `blocks.schema.json` | the shared block vocabulary and inline text |
| `common.schema.json` | id patterns and small shared records |
| `item.schema.json` | a multiple-choice item record |
| `stimulus.schema.json` | a shared stimulus for an item set |
| `frq.schema.json` | the free-response record |
| `exam-manifest.schema.json` | timings, directions and counts of one exam |
| `exam-package.schema.json` | the package the app loads, with its `answers` object |
| `exam-package-questions.schema.json` | the same package without `answers`; what question screens may read |
| `layout.schema.json` | optional print page-break hints, `exams/<exam>/layout.yaml` (read by `apcy render`, `docs/pdf.md`) |
| `samples/` | valid and invalid package samples with their expected verdicts (`verdicts.json`) |

Field meanings and the rules `apcy validate` adds are in `docs/contracts.md`. Run `uv run apcy validate exams/fixtures schemas/samples` to check the fixtures and samples.
