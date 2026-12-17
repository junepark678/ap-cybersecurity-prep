# Study drills

## Topic worksheets

Put three or four original multiple-choice questions in each topic. Use the
[item schema](../../schemas/item.schema.json) and the
[block vocabulary](../../docs/contracts.md#blocks). A topic needs no manifest.
For example, the first item for topic 2.3 lives at
`study/drills/unit-2/topic-2.3/items/q01.yaml`.

| Field | Rule for this example |
|---|---|
| `bank`, `exam`, `id` | `drill`, `drill-2-3`, `drill-2-3-q01` |
| `unit`, `topic`, `number` | `"2"`, `"2.3"`, `1`. Restart at 1 in every topic with no gaps. |
| `set_id`, `stimulus` | Set `set_id` to `null`. Use `null` or inline `blocks` for the stimulus. Keep original SVGs in the topic's `figures/` directory. |
| `review_note` | Start with `recognition`, `application` or `reasoning`. Include all three in each topic. Only reviewers see this note. |
| `verification` | Use a [registered hook](../../docs/drafting/verify-hooks.md) for every computable question. Use `{kind: none, hook: none}` for conceptual questions. |
| `scenario` | Give the drill scenario a distinct kebab-case ID. Use only the `study` pool in [the registry](../../registry/scenarios.yaml) for names and artifacts. |

Use framework IDs and cover each objective that lends itself to a question.
Balance A through D within each unit. Each key count must be within three of
the unit's item count divided by four. Include all topics when submitting a
unit. The repository test checks every unit present, so units can land separately.

Run these commands from the repository root.

```sh
uv run apcy validate study/drills
uv run apcy verify study/drills
uv run apcy study drills
uv run apcy study drills --check
make check
```

Validation and verification also accept a unit, topic, `items/` directory or
single item path. An item selects its whole topic. Run on the unit or bank to
check the full key distribution. An empty bank is allowed before content lands.

Commit both generated files beside each topic's `items/` directory.
`worksheet.md` contains the stimulus, stem and options in A–D order.
`answers.md` gives the key, student explanation and evidence for each option.
The Markdown uses HTML blocks to preserve table cells and inline formatting.
`--check` compares bytes without writing. Edit only the YAML and regenerate.

Exam records and packages are checked for drill identifiers even when inline
formatting splits them across runs. Exam SVGs are compared by filename and
SHA-256 digest so a renamed copy still fails.

Generation also checks framework membership, exam isolation and the five
blueprints, including free-response parts. On a shared LO, matching any three
fingerprint fields fails. Follow the [plan exclusions](../../blueprints/README.md)
for `avoid.mcq` in the [calibration spec](../../specs/calibration.yaml).
A repeated task shape with the same LO or normalized concept fails even if the
exhibit or direction changes. Review synonyms and solve every question before
opening the answers.

`make check` runs these checks plus the registry, safety, style and
[duplicate gates](../../docs/dupes.md). A drill–exam similarity of **0.50 or
higher** fails. Check the comparison counts in `build/dupes.md`. Until exam
sources land, only the blueprints can establish separation from planned items.

The separate `apcy drills generate` command owns `study/drills/generated/`.
Topic tooling leaves those procedural worksheets untouched.
