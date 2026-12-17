# Content and exam-package contracts

Owned by milestone A0.3. This file says what every field of the canonical records and of the exam package means, which fields feed the content hash, and which rules `apcy validate` enforces beyond the JSON Schemas in `schemas/`.

All wording in the fixtures is invented placeholder text. No field requires text copied from any reference; `calibration_anchor` holds an identifier or `none`, never quoted text.

## Layout of one exam

```
exams/<exam>/
  manifest.yaml        exam-manifest   timings, directions, question count
  items/qNN.yaml       item            one Section I question per file (NN = number, two digits at least)
  stimuli/<set_id>.yaml stimulus       one shared stimulus per item set
  frq.yaml             frq             the Section II question, sources and scoring guideline
  figures/*.svg        (our own SVGs)  files that `figure` blocks point at
  package.json         exam-package    generated (A0.4); fixtures commit a hand-checked copy
```

`<exam>` is a kebab-case id such as `exam-1` or `fx-mini`; it equals the directory name and the `exam` field of every record. `apcy validate <path>` accepts an exam directory, a directory holding exam directories (for example `exams/fixtures`), a samples directory, or one record file.

## Conventions

- Every record carries `schema_version: 1`. Any other value is rejected with the message `unknown schema_version`.
- YAML is read by a strict loader: a repeated mapping key is an error, only lowercase `true` and `false` are booleans, integers are plain decimals, and there are no floats, so a topic code such as `2.10`, a date or a time stays the string it was written as. JSON files are read with the same repeated-key rule.
- Every object in every schema is closed: an unknown field is an error.
- Errors print as `<file>: <field path>: <message>` (a YAML or JSON syntax error prints `<file>:<line>: (file): <message>`).
- `package.json` is serialized with sorted keys, two-space indent, UTF-8 without escapes and one final newline (`apcy.package.dumps_package`).

### Id patterns

Patterns only; the index content belongs to the framework specs (A1). They live in `schemas/common.schema.json`.

| Id | Pattern | Example | Containment rule |
|---|---|---|---|
| exam | kebab-case, at most 40 characters | `fx-mini` | equals the directory name |
| item id | `<exam>-qNN` | `fx-mini-q03` | `NN` is the zero-padded `number` |
| set id (stimulus id) | `<exam>-sNN` | `fx-mini-s01` | |
| unit | `U1` to `U5` | `U2` | |
| topic | `<unit digit>.<n>` | `2.1` | begins with its unit's digit and a dot |
| LO | `<topic>.<n>` | `2.1.3` | begins with its topic and a dot |
| EK | `<LO>.<n>` | `2.1.3.2` | begins with its LO and a dot |
| skill category | `SC1` to `SC9` | `SC2` | |
| skill | `<category>.<n>` | `SC2.1` | begins with its category and a dot |
| FRQ source | `S1`, `S2`, ... | `S3` | unique within the FRQ |

## Blocks

One vocabulary for stems, stimuli, FRQ sources and prompts, options, explanations and directions (`schemas/blocks.schema.json`). A `blocks` value is a non-empty list of blocks. Each block has a `type`:

| `type` | Fields | Meaning |
|---|---|---|
| `paragraph` | `text` | A paragraph of inline text. |
| `list` | `style` (`ordered` or `unordered`), `items` | A list; each entry is inline text. |
| `code` | `text`, optional `variant` (`code` or `terminal`, default `code`), optional `lang` | A preformatted block. The text is shown literally, even when it looks like markup. `terminal` marks a command-line session. |
| `log` | `rows` (each `n`, `text`), optional `caption` | A log with stable row numbers. `n` increases within the block and is unique across the stimulus or source that holds it. |
| `table` | `columns` (header row), `rows`, optional `caption`, optional `row_numbers`, optional `first_row` | A table with a header row. Every row has as many cells as `columns`. With `row_numbers: true` the rows are numbered `first_row`, `first_row + 1`, ... (default start 1), and those numbers are citable. `first_row` needs `row_numbers`. |
| `figure` | `src`, `alt`, optional `caption` | A reference to an SVG we draw, `figures/<name>.svg`, relative to the exam directory. `alt` is the non-empty alternative text. The file must exist. |
| `message` | `headers` (each `name`, `value`), `body` | A message with header fields and a body of `paragraph`, `list` or `code` blocks. |
| `excerpt` | `title`, `body` | A titled document excerpt with a body of `paragraph`, `list` or `code` blocks. |

Inline text (`text`, list `items`, table cells, captions, FRQ rule text) is either a plain string or a list of runs. A run is a plain string, an `em` run (`{em: "..."}`) for emphasis, or a `code` run (`{code: "..."}`) for inline code.

An unknown `type` is rejected with `'<type>' is not one of [...]` at the block's `type` field.

## Item record

`exams/<exam>/items/qNN.yaml`; schema `item`. The hash column marks fields that feed the item content hash (see Hashes).

| Field | Hash | Meaning |
|---|---|---|
| `schema_version` | no | Always `1`. |
| `id` | no | `<exam>-qNN`; must equal the exam id plus the zero-padded `number`. |
| `exam` | no | Exam id; equals the manifest's `exam`. |
| `number` | no | Position in Section I, starting at 1 with no gaps; equals the file name's `NN`. Order enters the exam hash. |
| `set_id` | no | `null` for a stand-alone question; otherwise the id of the shared stimulus. A set requires `stimulus: {ref: <set_id>}`. Questions of a set are consecutive. |
| `unit` | yes | Unit code. |
| `topic` | yes | Topic code inside `unit`. |
| `lo` | yes | Learning-objective code inside `topic`. |
| `ek` | yes | List of essential-knowledge codes, each inside `lo`. |
| `skill_category` | yes | Skill category code. |
| `skill` | yes | Skill code inside `skill_category`. |
| `ai_support` | yes | Whether the question asks the student to work with AI-assistant material: `none`, `output-review` or `prompt-design`. |
| `stimulus` | yes | `null`, `{ref: <set id>}` (a shared stimulus; `set_id` must agree) or `{blocks: [...]}` (inline). Hashed in resolved form. |
| `stem` | yes | Blocks. |
| `options` | yes | Exactly `A`, `B`, `C`, `D`, each a blocks value. |
| `key` | yes | One of `A`-`D`. |
| `option_order` | yes | `free` (positions may be re-balanced) or `fixed` (the order carries meaning and must stay). |
| `judgment` | yes | `true` when the stem asks for the best or most likely answer. |
| `runner_up` | yes | An object with `option` and `why`: the closest wrong option and why it loses. Required (and an object) when `judgment` is true; `null` or absent otherwise. `option` is never the key. |
| `option_evidence` | yes | For each of `A`-`D`, one line saying what in the stem or stimulus supports or defeats the option. |
| `misconception_tags` | yes | Kebab-case tags for the errors the distractors invite. |
| `explanation` | yes | Blocks shown in answer review. |
| `difficulty` | yes | `easy`, `medium` or `hard`. |
| `est_seconds` | no | Estimated time to answer, 10 to 600. |
| `calibration_anchor` | no | An identifier (letters, digits, `.`, `_`, `-`; no spaces) or `none`. Never quoted text. |
| `novelty` | no | `original`, `variant` or `reused`: whether the question's pattern is new to the bank. |
| `fingerprint` | yes | `task_shape`, `concept`, `evidence_kind`, `direction`, each kebab-case. Vocabularies belong to the blueprint (A0.6). |
| `scenario` | yes | Kebab-case scenario id (registry: A0.8). |
| `artifacts` | yes | The artifact kinds the question shows, a subset of `code`, `terminal`, `log`, `table`, `figure`, `message`, `excerpt`. Must equal what the stem, options and resolved stimulus actually contain. |
| `verification` | no | `{kind, hook}`. `kind` is `none` (then `hook` is `none`) or `computed` (then `hook` names the checker, A0.5). |
| `bank` | no | `exam` or `drill`. |
| `review_note` | no | Optional free note for reviewers. Never shipped. |

## Stimulus record

`exams/<exam>/stimuli/<set_id>.yaml`; schema `stimulus`. All fields feed the hash of every item that references it, through the item's resolved `stimulus`.

| Field | Meaning |
|---|---|
| `schema_version` | Always `1`. |
| `id` | The set id; equals the file name. |
| `exam` | Exam id. |
| `title` | Short title shown above the stimulus. |
| `kind` | `scenario`, `log`, `table`, `figure`, `message`, `excerpt` or `mixed`. |
| `blocks` | The stimulus content. |

A stimulus must be used by at least one question. An item's inline `stimulus: {blocks}` and a referenced stimulus follow the same block rules.

## Manifest

`exams/<exam>/manifest.yaml`; schema `exam-manifest`.

| Field | Meaning |
|---|---|
| `schema_version`, `exam` | As above. |
| `title` | Exam title shown on the home screen. |
| `section1` | `minutes` (time limit), `question_count` (number of items; must equal the item files) and `directions` (blocks). |
| `break_minutes` | Break length between the sections. |
| `section2` | `minutes` (time limit) and `directions` (blocks). |

## FRQ record

`exams/<exam>/frq.yaml`; schema `frq`. The FRQ hash covers everything except the fields marked no.

| Field | Hash | Meaning |
|---|---|---|
| `schema_version`, `exam` | no | As above. |
| `title` | yes | Title of the Section II question. |
| `device` | yes | Kebab-case name of the framing device the question uses. |
| `sources` | yes | List; each has `id` (`S1`...), `title`, `kind`, `blocks`. Row numbers are unique inside one source. |
| `parts` | yes | The parts, in order (below). |
| `assessed_lo` | yes | The union of the parts' `lo`. |
| `assessed_skills` | yes | The set of the parts' `skill`. |

Per part:

| Field | Hash | Meaning |
|---|---|---|
| `part` | yes | Letter `A`-`Z`. |
| `sub` | yes | `null` or `i`...`vi`. `(part, sub)` is unique. |
| `verb` | yes | The command verb (`Identify`, `Describe`, ...). |
| `prompt` | yes | Blocks. |
| `points` | yes | 1 to 6; equals the sum of the `earn_rules` points. |
| `skill` | yes | Skill code. |
| `lo` | yes | LO codes the part assesses. |
| `evidence_rows` | yes | Citations, each with a `source` id and a `row` number; the row must exist in that source (a `log` row `n`, or a numbered table row). |
| `model_response` | yes | Blocks: a response that earns every point. |
| `earn_rules` | yes | Criteria: `id`, `text`, `points` (0 or 1 only). Ids are unique inside the part. |
| `no_earn_rules` | yes | `id`, `text`: responses that do not earn a point. |
| `earn_examples` | yes | Inline texts that earn. |
| `no_earn_examples` | yes | Inline texts that do not. |
| `notes` | no | Scorer note or `null`. |
| `fingerprint` | yes | As for items. |
| `verification` | no | As for items. |

## Exam package

`package.json`; schema `exam-package` (the question part alone is `exam-package-questions`). Top-level fields:

| Field | Meaning |
|---|---|
| `schema_version`, `exam`, `title` | As above. |
| `exam_hash` | 64 hex characters: the exam hash. |
| `section1` | `minutes`, `directions`, `stimuli` (each with `id`, `title`, `kind`, `blocks`) and `questions`. |
| `break_minutes` | From the manifest. |
| `section2` | `minutes`, `directions`, `sources` and `parts`. |
| `answers` | Absent from the question-only schema, required by the full schema. Question screens never read it. |

A `questions` entry has `number`, `id`, `layout`, `stimulus` (as in the item record), `stem` and `options`. `layout` is `split` when the question's stimulus is a `ref` (a set) and `single` otherwise. A `parts` entry has `part`, `sub`, `verb`, `prompt` and `points`.

`answers` holds the material that must not reach a question screen. Its fields:

| Field | Meaning |
|---|---|
| `keys` | One entry per question: `number` and `key`. |
| `explanations` | One entry per question: `number`, `explanation` and `option_evidence`. |
| `alignment` | One entry per question: `number`, `unit`, `topic`, `lo`, `ek`, `skill_category`, `skill` and `difficulty`; the same containment rules as items. |
| `scoring` | `parts` (each with `part`, `sub`, `points`, `skill`, `lo`, `evidence_rows`, `model_response`, `earn_rules`, `no_earn_rules`, `earn_examples`, `no_earn_examples`, `notes`), `assessed_lo` and `assessed_skills`. |

Package rules checked by `apcy validate` (and to be repeated by the app loader, B0.2): question numbers run 1..N in order; ids are `<exam>-qNN`; every stimulus `ref` resolves and every stimulus is used; `layout` agrees with the stimulus; `answers.keys`, `answers.explanations` and `answers.alignment` list exactly the question numbers; the scoring parts match `section2.parts` in order and points; points equal criterion totals; every `evidence_rows` entry exists; table widths, log row order and figure files are sound.

Removing `answers` leaves a package that validates against `exam-package-questions`. That schema is closed everywhere, so a key, explanation, option evidence, skill or LO tag, difficulty or review note in any question, stimulus, source or part is rejected. A committed `package.json` next to its records must also equal a fresh assembly of them.

## Hashes

Canonical JSON means sorted keys, UTF-8 without escapes, NFC-normalized strings and no insignificant whitespace. The reference implementation is `tools/apcy/package.py`.

- **Item hash**: SHA-256 of the canonical JSON of an object holding the fields marked yes in the item table, with `stimulus` replaced by its resolved form: `null`, `{blocks}` for inline content, or `{title, kind, blocks}` taken from the referenced stimulus record. Renaming a set id or reordering numbers does not change an item hash; changing the shared stimulus changes the hash of every item that uses it.
- **FRQ hash**: SHA-256 of the canonical JSON of the FRQ record without `schema_version` and `exam`, and without each part's `notes` and `verification`.
- **Exam hash**: SHA-256 of the canonical JSON of `{"items": [item hashes in question order], "frq": FRQ hash}`. It is stored in `package.json` as `exam_hash`.

Fields not marked as hash-relevant (`id`, `exam`, `number`, `set_id`, `est_seconds`, `calibration_anchor`, `novelty`, `verification`, `bank`, `review_note`) can change without invalidating a council approval.

## Fixtures

`exams/fixtures/fx-mini` and `exams/fixtures/fx-full` carry canonical YAML plus a hand-checked `package.json`. Wording is invented placeholder text.

- `fx-mini`: 8 questions (two stem-only, one with a log, one with a table, one with a figure, a three-question set), an FRQ with sources `S1`-`S3` and parts A-B (4 points).
- `fx-full`: 60 questions with sets of 2 (q10-11), 3 (q20-22) and 4 (q30-33); an FRQ with sources `S1`-`S6` and parts A, B(i), B(ii), C, D, E worth 14 points.

Every block kind appears in the fixtures: `fx-mini` question 6-8's shared stimulus holds an excerpt, a message and a terminal block; its other questions hold paragraphs, lists, inline emphasis and code, a code block, a log, a table and a figure.

### Stress cases

| Fixture | Question | Stress case |
|---|---|---|
| fx-mini | 1 | Stem and options long enough to wrap over several lines. |
| fx-mini | 2 | Code block whose text looks like markup and HTML. |
| fx-mini | 3 | Log with one line of exactly 200 characters (row 2). |
| fx-mini | 4 | Table with 9 columns. |
| fx-full | 5 | Log with one line of exactly 200 characters (row 2). |
| fx-full | 15 | Table with 9 columns. |
| fx-full | 35 | Stem and options long enough to wrap over several lines. |
| fx-full | 45 | Code block whose text looks like markup and HTML. |

(`fx-full` also holds a terminal block in question 40, a message in question 50 and an excerpt in question 55.)

## Samples

`schemas/samples/` holds exam-package samples shared by `apcy validate` and the app loader (B0.2). `verdicts.json` lists every file with its `schema` (`exam-package` or `exam-package-questions`), `valid`, and, for an invalid sample, `error_field`: the field path at which the loader must report a problem (a prefix of the path). Seeded cases include a missing option, a key outside A-D, a dangling stimulus reference, an unknown block type, a criterion worth 2 points, an unknown `schema_version`, an LO outside its topic, a missing FRQ row, a repeated JSON key, and each kind of answer material placed in a question. `apcy validate schemas/samples` gives every file its expected verdict.

## Framework check

`apcy framework check [--root specs/framework]` reads `unit-1.yaml` to `unit-5.yaml` (a `unit` mapping with `id`, `topics[]`, each topic with `id` and `los[]`, each LO with `id` and `eks[]`, each EK with `id`) and `skills.yaml` (`skills[]` with `id`). It asserts 5 units, 24 topics, 79 LOs, 335 EKs and 16 skills; per-unit topic counts 5/4/5/4/6, LO counts 13/15/16/16/19 and EK counts 40/76/68/71/80; no duplicate id; every ID matches its pattern and sits under its parent; EK and LO numbering is gap-free. Files that are not there yet are skipped with a notice, so it passes while `specs/framework/` is empty. The constants live in `tools/apcy/framework_constants.py`.
