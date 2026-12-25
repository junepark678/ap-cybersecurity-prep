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
| `bc-blueprint.schema.json`, `bc-strands.schema.json`, `bc-profile-expectation.schema.json`, `bc-checks.schema.json`, `bc-projection.schema.json` | the Calculus BC form plan, strand index, profile expectation, check ledger and synthetic item projection (`blueprints/calculus-bc/`, `reviews/calculus-bc/`) |
| `bc-item.schema.json`, `bc-figure.schema.json` | a drafted Calculus BC question and its figure spec (`items/calculus-bc/`), read by `apcy blueprint bc items` |
| `bc-frq.schema.json` | a drafted Calculus BC free-response question in lettered parts, with one rubric criterion for each blueprint point (`items/calculus-bc/`), read by `apcy blueprint bc items` |
| `samples/` | valid and invalid package samples with their expected verdicts (`verdicts.json`) |
| `trainer-{skills,item,sheet,pack,index}.schema.json` | the Trainer's content ([contracts](../docs/contracts.md#trainer-content)), with its samples in `trainer-samples/` |
| `sat-blueprint.schema.json` | one SAT practice-form blueprint (`blueprints/sat/sat-N.yaml`), closed at every depth |
| `sat-review-blueprint.schema.json`, `sat-review-checks.schema.json`, `sat-review-screen.schema.json` | SAT freeze evidence, draft checks and the cross-form screening ledger under `reviews/sat/` |
| `sat-item.schema.json`, `sat-figure.schema.json` | a drafted SAT question of either section and the spec of its data display (`items/sat/`), read by `apcy blueprint sat items` |
| `sat-review-drafts.schema.json` | the author-side ledger of a SAT form (`reviews/sat/<form>/drafts.yaml`) |
| `sat-authored.schema.json` | the authored item annotations read by `apcy blueprint sat conform` |
| `registry.schema.json` | the scenario registry `registry/scenarios.yaml`: fictional artifacts per namespace |
| `trainer-event.schema.json` | one line of the Trainer's event log ([ADR 0010](../docs/decisions/0010-trainer.md) section 3.6) |
| `trainer-report.schema.json` | a device's `reports/<device>.json` in the sync folder ([ADR 0010](../docs/decisions/0010-trainer.md) section 2.9, [writing a pack](../docs/trainer-packs.md)) |
| `trainer-samples/` | valid and invalid Trainer records with their expected verdicts, one file per schema |

Field meanings and the rules `apcy validate` adds are in `docs/contracts.md`. Run `uv run apcy validate exams/fixtures schemas/samples` to check the fixtures and samples.
