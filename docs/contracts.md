# Content and exam-package contracts

Owned by milestone A0.3. This file says what every field of the canonical records and of the exam package means, which fields feed the content hash, and which rules `apcy validate` enforces beyond the JSON Schemas in `schemas/`.

Scope: A0.3 defines the contracts and checks them. It does not assemble packages. `tools/apcy/package.py` holds the hash recipe and `build_package`, which `apcy validate` uses only as a consistency checker (does the committed `package.json` still equal what the records produce?). Assembly itself (selecting and ordering questions, writing `package.json`, regenerating `exam_hash`) belongs to A0.4, which reuses the recipe. The fixtures' `package.json` files are produced with the same functions.

All wording in the fixtures is invented placeholder text. No field requires text copied from any reference; `calibration_anchor` holds an identifier or `none`, never quoted text.

## Layout of one exam

```
exams/<exam>/
  manifest.yaml        exam-manifest   timings, directions, question count
  items/qNN.yaml       item            one Section I question per file (NN = number, two digits at least)
  stimuli/<set_id>.yaml stimulus       one shared stimulus per item set
  frq.yaml             frq             the Section II question, sources and scoring guideline
  figures/*.svg        (our own SVGs)  files that `figure` blocks point at
  package.json         exam-package    assembled by A0.4; fixtures commit a copy that `apcy validate` keeps in step with the records
```

`<exam>` is a kebab-case id such as `exam-1` or `fx-mini`; it equals the directory name and the `exam` field of every record. `apcy validate <path>` accepts an exam directory, a directory holding exam directories (for example `exams/fixtures`), a samples directory, or one record file.

With a manifest present, a record file given on its own (`manifest.yaml`, `frq.yaml`, an item, a stimulus or `package.json`) is judged inside its exam. Only errors that belong to the named file are printed. Without a manifest, an individual item or stimulus gets a schema check only. A package outside an exam directory (a sample) gets its figure files checked only when its verdict entry says `check_files` (see Samples).

During drafting, pass one or more exam directories to `apcy validate --partial`. This checks schemas, ids against the directory name, alignment, figures, set references and the other record rules below. The manifest and FRQ are optional until a package is present. If supplied, both are checked. Questions may be missing anywhere, including within a set, but a drafted question cannot interrupt another set or exceed the manifest's `question_count`. A committed package still requires a complete set of records for comparison. Run `apcy verify --partial` on directories with items to recompute the printed answers.

## Conventions

- Every record carries `schema_version: 1`. Any other value is rejected with the message `unknown schema_version`.
- YAML is read by a strict loader: a repeated mapping key is an error, only lowercase `true` and `false` are booleans, integers are plain decimals, and there are no floats, so a topic code such as `2.10`, a date or a time stays the string it was written as. JSON files are read with the same repeated-key rule.
- YAML alias expansion is checked before construction. The fully expanded node walk is limited to 1,000,000 nodes and alias nesting is limited to 100 levels; exceeding either limit is a located file diagnostic.
- Every object in every schema is closed: an unknown field is an error.
- Errors print as `<file>: <field path>: <message>` (a YAML or JSON syntax error prints `<file>:<line>: (file): <message>`).
- `package.json` is serialized with sorted keys, two-space indent, UTF-8 without escapes and one final newline (`apcy.package.dumps_package`).

### Id patterns

Ids follow the course framework's own numbering, so the same string names the same thing in the framework index, the records and the package. Patterns only; the index content belongs to the framework specs (A1). They live in `schemas/common.schema.json`.

| Id | Pattern | Example | Containment rule |
|---|---|---|---|
| exam | kebab-case, at most 40 characters | `fx-mini` | equals the directory name |
| item id | `<exam>-qNN` | `fx-mini-q03` | `NN` is the zero-padded `number` |
| set id (stimulus id) | `<exam>-sNN` | `fx-mini-s01` | |
| unit | `^[1-5]$` (a string) | `2` | |
| topic | `^[1-5]\.[1-9][0-9]*$` | `2.1`, `2.10` | its parent (the id without its last dot-separated part) is the unit |
| LO | `<topic>.<A-Z>` | `2.1.C` | its parent is the topic |
| EK | `<LO>.<n>`, `n` from 1 | `2.1.C.2` | its parent is the LO |
| skill category | integer 1 to 4 | `2` | |
| skill | `^[1-4]\.[A-Z]$` | `2.A` | its parent (the part before the dot) is the skill category |
| FRQ source | `S1`, `S2`, ... | `S3` | unique within the FRQ |

## Blocks

One vocabulary for stems, stimuli, FRQ sources and prompts, options, explanations and directions (`schemas/blocks.schema.json`). A `blocks` value is a non-empty list of blocks. Each block has a `type`:

| `type` | Fields | Meaning |
|---|---|---|
| `paragraph` | `text` | A paragraph of inline text. |
| `list` | `style` (`ordered` or `unordered`), `items` | A list; each entry is inline text. |
| `code` | `text`, optional `variant` (`code`, `terminal` or `map`, default `code`), optional `lang` | A preformatted block. The text is shown literally, even when it looks like markup. `terminal` marks a command-line session. `map` labels a text map whose spacing carries meaning. |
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
| `unit` | yes | Unit id, `"1"` to `"5"` (a string). |
| `topic` | yes | Topic id inside `unit`. |
| `lo` | yes | Learning-objective id inside `topic`. |
| `ek` | yes | List of essential-knowledge ids, each inside `lo`. |
| `skill_category` | yes | Skill category, an integer 1 to 4. |
| `skill` | yes | Skill id inside `skill_category`. |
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
| `verification` | no | `{kind, hook}`. `kind` is `none` (a conceptual question; then `hook` is `none`) or `computed` (then `hook` names a registered verification hook, `<helper>.<recipe>`; `apcy verify` runs it, see `docs/drafting/verify-hooks.md`). |
| `bank` | no | `exam` for exam records, `drill` for [topic worksheets](../study/drills/README.md). |
| `review_note` | no | Private reviewer note. Optional on exams. Topic drills require a demand label at the start. |

Topic drills reuse the item schema under `study/drills/unit-N/topic-N.M/items/qNN.yaml`.
The topic ID determines the `exam` field (`drill-N-M`). These items have local numbering,
no shared stimulus references and no exam manifest. Exam compilation rejects drill records.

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
| `title` | Exam title shown on the home screen. Feeds the exam hash. |
| `section1` | `minutes` (time limit), `question_count` (number of items; must equal the item files) and `directions` (blocks). `minutes` and `directions` feed the exam hash; `question_count` does not (the items already say it). |
| `break_minutes` | Break length between the sections. Feeds the exam hash. |
| `section2` | `minutes` (time limit) and `directions` (blocks). Both feed the exam hash. |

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
| `verification` | no | `kind` and `hook` as for items, with the FRQ hooks and arguments below. |

**FRQ logs.** Store each log line in a `log` block. Use `n` for the row number and `text` for the entry. For example, `{n: 4, text: 'Mar  5 09:10:00 desk systemd[1]: Started task.'}` supplies the complete numbered row. For a format with a one-based prefix, the checker supplies `4 - ` when matching the grammar. An explicit prefix must agree with `n`. Compact web entries have no prefix.

`apcy frq check` matches the whole line against `formats` in [the calibration profile](../specs/calibration.yaml). It accepts `auth_log`, `system_log`, `firewall_log`, `web_log_compact` and `web_log_combined`. Keep timestamps in nondecreasing order across the log blocks of each source. Use one time convention per source. Yearless syslog dates compare by month, day and time, compact web entries include the year, and combined web entries compare by instant using their UTC offsets. The three original fixtures retain ISO timestamps only at their matching repository paths under `exams/fixtures/`.

**FRQ verification.** `kind: none` (hook `none`, no other field) marks a part for judgment only. `kind: computed` names one criterion of the part that `apcy frq check` recomputes from a source; `criterion` (an earn rule id of the part), `source` and `expect` are required, and the hook must be one of:

| Hook | Other fields | Recomputes |
|---|---|---|
| `frq.firewall-verdict` | `packet` (`Inbound TCP port 443 from 10.0.0.1`) | The verdict of the source's firewall rule table for the packet (`expect`: `allow` or `deny`). |
| `frq.chmod-result` | `file`, `command` (`chmod 600 fixture.conf`) | The mode after the command on the source's listing line for `file` (`expect`: nine letters or octal). |

For a computed Write part, use `frq.chmod-result` and put one `chmod` command in the model response. Its flags, mode and target file must match `verification.command`. A mismatch leaves the criterion unverified.

Any other hook name, including an item hook such as `permissions.chmod-result`, fails the check and is not counted as script-verified. `apcy frq check` prints how many criteria were script-verified (a passing hook per criterion) and how many are judgment-only.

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

A `questions` entry has `number`, `id`, `layout`, `stimulus` (as in the item record), `stem` and `options`. `layout` is a rendering hint: `split` puts the stimulus beside the question, `single` stacks them. A question with a `ref` stimulus (a set) is `split`; a question with no stimulus is `single`; a question with an inline stimulus (a log or a table, say) may be either. The assembler (A0.4) chooses; the validator only rejects the combinations that make no sense. A `parts` entry has `part`, `sub`, `verb`, `prompt` and `points`.

`answers` holds the material that must not reach a question screen. Its fields:

| Field | Meaning |
|---|---|
| `keys` | One entry per question: `number` and `key`. |
| `explanations` | One entry per question: `number`, `explanation` and `option_evidence`. |
| `alignment` | One entry per question: `number`, `unit`, `topic`, `lo`, `ek`, `skill_category`, `skill` and `difficulty`; the same containment rules as items. |
| `scoring` | `parts` (each with `part`, `sub`, `points`, `skill`, `lo`, `evidence_rows`, `model_response`, `earn_rules`, `no_earn_rules`, `earn_examples`, `no_earn_examples`, `notes`), `assessed_lo` and `assessed_skills`. |

Package rules checked by `apcy validate` (and to be repeated by the app loader, B0.2): question numbers run 1..N in order; ids are `<exam>-qNN`; every stimulus `ref` resolves and every stimulus is used; `layout` is allowed for the stimulus kind; `answers.keys`, `answers.explanations` and `answers.alignment` list exactly the question numbers; the scoring parts match `section2.parts` in order and points; points equal criterion totals; every `evidence_rows` entry exists; table widths, log row order and figure files are sound.

Removing `answers` leaves a package that validates against `exam-package-questions`. That schema is closed everywhere, so a key, explanation, option evidence, skill or LO tag, difficulty or review note in any question, stimulus, source or part is rejected. A committed `package.json` next to its records must also equal a fresh assembly of them; if an item, stimulus, the FRQ or the manifest changed without regenerating `package.json` and `exam_hash`, `apcy validate` reports the package as stale.

## Hashes

Canonical JSON means sorted keys, UTF-8 without escapes, NFC-normalized strings and no insignificant whitespace. The reference implementation is `tools/apcy/package.py`.

- **Item hash**: SHA-256 of the canonical JSON of an object holding the fields marked yes in the item table, with `stimulus` replaced by its resolved form: `null`, `{blocks}` for inline content, or `{title, kind, blocks}` taken from the referenced stimulus record. Renaming a set id or reordering numbers does not change an item hash; changing the shared stimulus changes the hash of every item that uses it.
- **FRQ hash**: SHA-256 of the canonical JSON of the FRQ record without `schema_version` and `exam`, and without each part's `notes` and `verification`.
- **Manifest hash**: SHA-256 of the canonical JSON of `{title, section1: {minutes, directions}, break_minutes, section2: {minutes, directions}}` taken from the manifest. `exam` and `question_count` are left out.
- **Exam hash**: SHA-256 of the canonical JSON of `{"items": [item hashes in question order], "frq": FRQ hash, "manifest": manifest hash}`. It is stored in `package.json` as `exam_hash`. Changing a time limit, the break, the title or any directions text changes it.

Fields not marked as hash-relevant (`id`, `exam`, `number`, `set_id`, `est_seconds`, `calibration_anchor`, `novelty`, `verification`, `bank`, `review_note`) can change without invalidating a council approval.

## Fixtures

`exams/fixtures/fx-mini` and `exams/fixtures/fx-full` carry canonical YAML plus a hand-checked `package.json`. Wording is invented placeholder text.

- `fx-mini`: 8 questions (two stem-only, one with a log, one with a table, one with a figure, a three-question set), an FRQ with sources `S1`-`S3` and parts A-B (4 points).
- `fx-verify`: 18 questions with invented placeholder wording but real, computable content (rule tables, listings, digests, logs, keys): 16 carry a verification hook (one or more per helper) and 2 are conceptual. A set of 2 (q02-03) shares a rule table. `apcy verify exams/fixtures` runs the hooks; the FRQ is a copy of `fx-mini`'s.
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

`schemas/samples/` holds exam-package samples shared by `apcy validate` and the app loader (B0.2). `verdicts.json` lists every sample with its `schema` (`exam-package`, `exam-package-questions` or `exam`), `valid`, and, for an invalid sample, `error_field`: the field path at which the loader must report a problem (a prefix of the path). Seeded cases include a missing option, a key outside A-D, a dangling stimulus reference, an unknown block type, a criterion worth 2 points, an unknown `schema_version`, an LO outside its topic, a missing FRQ row, a repeated JSON key (at the top level and nested), and each kind of answer material placed in a question. `apcy validate schemas/samples` gives every sample its expected verdict.

Two kinds of sample need files beside them, so a loader without file access may skip them:

- `check_files: true` on a package sample makes figure `src` paths resolve against the sample's own directory. `valid/with-figure.json` finds `valid/figures/sample-network.svg`; `invalid/missing-figure.json` points at a file that does not exist and is rejected at the figure's `src`. Files under a `figures/` directory need no verdict of their own.
- `schema: exam` names a directory holding a whole exam (records plus `package.json`). `invalid/smp-stale` has an item edited after its `package.json` was written, so it is rejected as stale; an invalid exam sample also names `error_file`, the file that carries the error.

## Blueprints

Owned by milestone A0.6. A blueprint is the plan for one exam, fixed before any question is drafted: `blueprints/exam-N.yaml` (schema `blueprint`), with the allowed values of its controlled fields in `blueprints/vocab.yaml` (schema `blueprint-vocab`). The rule values live in `tools/apcy/blueprint_constants.py`, written out in `docs/drafting/blueprint-rules.md`; every constant there is marked as stated by the course description, an assumption under ruling R6, a Section II ruling under R3, or derived. `apcy blueprint check` enforces them, `apcy blueprint conform` and `apcy keys check` hold drafted exams to them (below). The blueprints for the real batch are written by A2.2; `blueprints/fixtures/` holds a two-exam miniature batch (`fx-exam-1`, `fx-exam-4`) and a fixture index of 40 LOs, regenerated by `tests/blueprint_fixture_gen.py`.

### Blueprint record

| Field | Meaning |
|---|---|
| `schema_version`, `exam` | As above. `exam` is `exam-1` to `exam-5` (the fixture namespace is `fx-exam-1` to `fx-exam-5`) and equals the file name (`exam-1.yaml`). The FRQ split rules apply by exam number. |
| `skill_split` | Questions in skill categories 1, 2 and 3, in that order: the form-specific split this exam uses. Must equal what the slots add up to. |
| `slots` | One entry per Section I question, numbered 1 to 60. |
| `frq` | The Section II plan. |

Per slot:

| Field | Meaning |
|---|---|
| `number` | Question number, 1 to 60, each once. |
| `unit`, `topic`, `lo` | The slot's place in the framework index; the topic is in the unit and the LO in the topic. |
| `ek` | Planned essential-knowledge ids, each inside `lo`, at least one. They are the EK ids the slot is the stated basis for; the batch must plan at least 60% of the index's EK ids, and a drafted item's `ek` set must equal them. |
| `skill` | Skill id. Categories 1 to 3 only; category 4 is not assessed. |
| `ai_support` | `none`, `output-review` or `prompt-design`, as in the item record. |
| `stimulus_type` | One of `stimulus_type` in the vocabulary: `log`, `config-table`, `message-document`, `command-output`, `figure` or `stem-only`. The drafted item's own type is derived from its stimulus blocks (below). |
| `set_id` | `null`, or the id of the item set the slot belongs to (`<exam>-sNN`). All slots of a set share one `stimulus_type` other than `stem-only`. |
| `difficulty` | `easy`, `medium` or `hard`. |
| `option_order` | `free` (positions may be re-balanced), `natural-numeric` (numbers ascending from A to D) or `alpha` (terms in alphabetical order). A drafted item with a `natural-numeric` or `alpha` slot says `fixed` in its own `option_order`, and one with a `free` slot says `free`. Options that are clearly all numbers on a `free` slot are flagged. |
| `planned_key` | The letter the key must have; required for every slot. For `natural-numeric` and `alpha` slots it is the position the key lands on once the options are in natural order, which the drafter reaches by choosing the distractor values, never by reordering. |
| `fingerprint` | `task_shape`, `concept`, `evidence_kind`, `direction`, as for items. `task_shape`, `evidence_kind` and `direction` come from the vocabulary; `concept` is free kebab-case. |
| `calibration_anchor` | An identifier or `none`, as for items. |
| `cluster` | The drafting issue that owns the slot: `A3.1` to `A3.9` for standalone questions, `A3.10` or `A3.11` for set questions. |

The FRQ plan:

| Field | Meaning |
|---|---|
| `device` | Kebab-case device name; no two exams share one. |
| `sources` | The sources in order (the first is `S1`), each with a `kind` as in the FRQ record's sources. 5 or 6 of them. |
| `parts` | The parts in order, each with `part`, `sub`, `verb`, `skill`, `lo`, `source_refs` and `fingerprint`: the same fields as the FRQ record's parts, plus `source_refs`, the sources the part reads (a part that reads two together makes the "two sources" rule true). `verb` is one of Identify, Explain, Describe, Determine, Write; `skill` is in category 2 or 3. |
| `points_split` | Points for parts A to E in order, each 2 to 4, 14 in all. Exams 1 to 3 use 2/2/3/3/4; exams 4 and 5 use two other splits, differing from each other, and a different mapping of source kinds to parts (ruling R3). |

### Vocabulary record

`blueprints/vocab.yaml` has `schema_version` and four lists of kebab-case values: `stimulus_type` (must be the same set as the stimulus mix in the constants), `task_shape`, `evidence_kind` and `direction` (forward, inverse, consequence, remedy). A slot or FRQ part that uses another value fails `apcy blueprint check` under the rule `vocabulary`.

### `apcy blueprint check [paths] [--index PATH] [--vocab FILE] [--exams N]`

`paths` are blueprint files or directories of `exam-*.yaml` (default `blueprints`). LO and EK ids are read from the framework index (`specs/framework/`) when all five unit files exist, otherwise from the fixture index; `--index` names a unit directory or a file with a `units` list. Exam ids must be valid (`exam-1` to `exam-5`, or the `fx-` namespace), unique, in one namespace and no more than `--exams` (five by default); with five the numbers must be 1 to 5. The rules that need the whole batch (batch LO coverage, EK coverage, slot totals of 300, 220 and 80) run when `--exams` blueprints are present, so a batch with fewer is checked on the per-exam and pairwise rules and a notice says what was skipped, while one with more fails. A file that breaks the schema fails with the rule `schema`: `<file> <field path>: schema: measured <value>, limit <limit>`. Skill ids (slots and FRQ parts) are checked against `skills.yaml` of the index. The fixture batch is `apcy blueprint check blueprints/fixtures --index blueprints/fixtures/index.yaml --exams 2`.

Every failure prints `<where>: <rule>: measured <value>, limit <limit>`, with a note when there is a remedy. The rule names are: slot numbers, index, unit range, topic coverage, LO cap, skill-category band, skill category 4, skill split record, skill-letter floor, AI-support count, set count, set size, set consecutive, set position, questions in sets, set stimulus, set id, stimulus mix, key count, run length, run count, periodic pattern, set uniform key, difficulty split, early difficulty, difficulty quarters, cluster, vocabulary, FRQ sources, FRQ parts, FRQ verb, FRQ skill, FRQ source refs, FRQ write, FRQ source pairing, FRQ points, FRQ split; across the batch exam ids, skill split distinct, set layout, cross-exam key distance, mean difficulty, same-LO fingerprint distance, cluster cap, batch slot totals, batch LO coverage, EK coverage, FRQ device, FRQ concept, FRQ source mapping.

Interpretations the written rules leave open:

- A repeating pattern of period p needs a window holding two full periods as well as 8 questions, so period 5 counts from 10 questions and period 6 from 12.
- "Set positions differ between exams" means no two exams share the same layout of set spans.
- "Whose stimulus is an AI tool's output" counts the slots whose `ai_support` is not `none` and whose stimulus is not stem-only; a stem-only `prompt-design` slot does not count.
- "About 15/30/15" for difficulty means each count within 2 of its target.
- "Password-attack variant, second attack, firewall failure mode, permission task" are the parts' `fingerprint.concept` values: no two FRQs in the batch share a concept, and A2.2 names them accordingly.
- LO coverage counts Section I slots only.

### `apcy blueprint conform <exam-dir>... [--blueprints DIR | --blueprint FILE] [--complete]`

Reads `items/q*.yaml` and `stimuli/*.yaml` of each exam directory and the blueprint `blueprints/<directory name>.yaml`. Each item is compared with the slot of its number on `unit`, `topic`, `lo`, `skill`, `ai_support`, `set_id`, `difficulty`, `option_order` (mapped as above), the stimulus type derived from its stimulus, and `key` against `planned_key`. A difference prints `<item id>: slot match (<field>): measured <item value>, limit <slot value> (slot N <slot field>)`. For a `natural-numeric` or `alpha` slot, a key that is not at `planned_key` also says to change the distractor values or request a slot change and not to reorder the options. The item's `ek` set must equal the slot's. An item without a slot fails; a slot without an item is a warning, and an error with `--complete`. The estimated seconds must add up to at most 4,400, and the reading load (words in stems, options and stimuli, a shared stimulus once) to at most 7,000, and with `--complete` to at least 5,500. With `--complete` and as many exam directories as `--exams` (five by default) the reading load of each must also lie within 8% of their mean; with fewer the mean is not judged. Records are not validated against the item schema here; `apcy validate` does that.

The derived stimulus type of an item comes from the blocks of its resolved stimulus: a `figure` block gives `figure`; else a `log` block gives `log`; else a `table` gives `config-table`; else a `code` block with `variant: terminal` gives `command-output`; else any other `code` block gives `config-table`; else a `message` or `excerpt` block gives `message-document`. A stimulus of prose only is `message-document` when it is a shared set stimulus and `stem-only` when inline; no stimulus is `stem-only`.

### `apcy keys check <exam-dir>... [--blueprints DIR | --blueprint FILE] [--complete]`

The checker reports a question with no slot and skips its key. Every key must be A to D and equal its slot's `planned_key`. An `alpha` slot requires strictly ascending options ignoring case.

A `natural-numeric` slot requires strictly ascending values from A to D. Each option can contain one unambiguous number, with the same unit across all four options. Accepted forms include plain numbers, leading decimals such as `.9`, thousands groups of three and dotted addresses or versions compared part by part. Signs and stray commas fail.

Multiple numbers are allowed only when all four options match the same complete packet or pair format.

For packets such as `Inbound TCP port 443 from 10.53.6.40 to 10.53.7.5`, keep the direction (`Inbound` or `Outbound`), protocol (`TCP` or `UDP`), port and destination identical. Use a decimal port from 0 through 65535 without leading zeros and two dotted-decimal IPv4 addresses. Compare only the sources, numerically from the first octet through the fourth. Repeated sources, missing fields and extra text fail.

For the pairs below, compare the first field numerically, then the second when the first fields tie. Equal pairs fail even if the wording differs.

| Option format | First field | Second field |
| --- | --- | --- |
| `Sample N from HH:MM` | Sample number | Sample time |
| `After HH:MM and by HH:MM — interpretation` | Interval start | Interval end |
| `The HH:MM report is N minutes early.` or the corresponding late report | Report time | Printed minute count, regardless of direction |
| `Coverage costs $L with local checks alone and $P with the plan.` | Local cost | Plan cost |
| `($L, $P)` with the cost order stated in the stem | Local cost | Plan cost |

Times use the 24-hour clock from `00:00` through `23:59`. An interval must end after it starts on the same day. Its interpretation must be `approved update to` or `possible tampering with` followed by a filename matching `[a-z][a-z0-9-]*\.[a-z]+`. Sample numbers and minute counts are positive integers without leading zeros. Use `1 minute` and the plural for larger counts. Costs are nonnegative whole dollars without leading zeros, optionally grouped by thousands.

Drafted keys obey the run length, run count, periodic pattern and set uniform key rules. Sets include every planned slot so that an undrafted member leaves a gap. With `--complete` every question must be drafted, each letter must be the key exactly 15 times, and with several exam directories any two key grids must differ in at least 40 positions.

## Calculus BC blueprints

Owned by BCD0.3 (#354). Calculus BC forms are planned in `blueprints/calculus-bc/` under rules written in `docs/drafting/calculus-bc-blueprint-rules.md`, with the values in `tools/apcy/bc_blueprint_constants.py` (each marked as a spec fact, a practice assumption or derived). This is separate from the Cybersecurity blueprints above, whose schemas, files and defaults are unchanged. Five closed schemas describe the records (the fifth, `bc-projection`, is below); the files are read by `apcy blueprint bc ...` only.

### Form blueprint (`schemas/bc-blueprint.schema.json`)

`blueprints/calculus-bc/bc-N.yaml` for N from 1 to 5.

| Field | Meaning |
|---|---|
| `schema_version`, `revision` | `revision` is the allocation revision, `bc-2027-r1`; a change to an allocation rule bumps it. |
| `program`, `edition`, `form` | `calculus-bc`, `may-2027` and the form id, which equals the file stem. |
| `practice_split` | Section I slots in Practices 1, 2 and 3, in that order; must equal what the slots add up to. |
| `key_grid` | The planned keys of each module as strings, `mcq-a` (29 letters) and `mcq-b` (13 letters); must equal the slots' `planned_key`. |
| `slots` | The 42 Section I plans. |
| `frq` | The six free-response plans. |

Per slot: `number` (1 to 42), `id` (`<form>-<module>-qNN`, numbered within the module), `module` (`mcq-a` or `mcq-b`), `unit`, `strand` (an id in `strands.yaml`, in that unit), `skill_group`, `representation`, `figure`, `family`, `context` (`none` or `applied`), `calculator`, `response_format` (`choice-4`), `answer_form`, `check`, `difficulty`, `seconds`, `option_order` (`free` or `natural-numeric`), `planned_key` and `fingerprint`. The `fingerprint` has `task_shape`, `given` and `concept`. The `calculator` has `class` (`none`, `neutral` or `active`), `ops` (operations of ADR 0004) and optional `features`. Controlled values are checked by the validator against `bc_blueprint_constants.py`, not by the schema.

Per free-response plan: `number` (1 to 6), `id`, `module` (`frq-a` or `frq-b`), `scope` (`ab-common` or `bc`), `theme`, `archetype`, `setting` (`none` or `applied`), `representations`, `figure`, `response_format` (`paper`), `practice_points` (points in Practices 1 to 4) and `parts`. Per part: `part` (`a` to `d`), `strand`, `calculator`, `answer_form`, `check`, `method_named`, `seconds` and `points`. Per point: `id` (`a1`, `a2`, …), `skill_group` and `kind`. Times are whole seconds because the YAML loader has no decimals.

### Strand index (`schemas/bc-strands.schema.json`)

`strands.yaml` has `schema_version`, `revision` and `strands`. A strand has `id`, `unit`, `scope` (`ab` or `bc-only`), `label`, `topic_ids` (only topic numbers the spec states) and `basis` (the spec line that places it, `unit-label` or `general-knowledge`). It is a planning index, not a course framework index.

### Profile expectation (`schemas/bc-profile-expectation.schema.json`)

`profile.yaml` has `schema_version`, `revision`, `package_version` (2), `program`, `edition`, `scoring`, `options`, `modules` and `break_after`. A module has `id`, `kind` (`choice` or `paper`), `count`, `minutes`, `weight_tenths` and `calculator` (`off` or `graphing`). It records what the blueprint expects of the runtime profile; no code reads it at run time.

### Check ledger (`schemas/bc-checks.schema.json`)

Each form from `bc-1` through `bc-5` has a ledger at
`reviews/calculus-bc/<form>/checks.yaml`. Its common top-level fields are
`schema_version`, `protocol`, `revision`, `form`, `blueprint_sha256`,
`inventory`, `events`, `rows` and `findings`.

The ledger starts with 48 inventory entries and no response rows. The
`structural` plan event `bc-N-E001` records a validator run. The independent
`editorial` event `bc-N-E002` records the plan review by `gpt-6.3-astra`
(family `openai`, report `reviews/calculus-bc/batch/plan-review-r1.md`).
Editing the blueprint makes the recorded hash stale. The current hash
requires an editorial plan event from another model family. See the
[freeze procedure](drafting/calculus-bc-blueprint-rules.md).

Under #336 decision D1, a drafted slot may have a row with `solves: []`
and the author's `machine` record and screens. Only the solve count is
exempt at that stage. Status, adjudication, hash and individual solve
checks still apply. The `bc ledger --complete` command rejects any
`planned` or `drafted` entry.

The original pilot uses `bc-checks/2`. Forms 2–5 use `bc-checks/3`.
The [BC-1 replacement](drafting/review-model-lines.md#bc-1-series-replacement)
uses `bc-checks/4` under #516. Only that protocol carries the following
history fields.

- The top-level `predecessor_sha256` pins the approved original pilot
  ledger at `81f5369f`. It is distinct from the blueprint digest.
- The two revised Euler rows carry `prior_adjudication`. Part (a) has
  `null` because it had no earlier ruling. Part (b) preserves A008.
  Each current adjudication binds the previous part hash and records
  the earlier dissent. The three new series decisions also identify
  the superseded parts.

Keep `seals.yaml`, both signed tables under `solves/` and the independent
score table under `scores/` beside the replacement ledger. The checker
verifies their digests and matches the imported results and individual
point awards against those files.

A free-response solve records its independent `scorer` as a model and family. A numeric check for a statement records `claim` in the machine record. Its `kind` selects `sign` (the `sign` field), `order` or `interval` (the `lower` and `upper` decimal strings), or `threshold` (the `direction` and decimal `value`). The blueprint rules define how the reference and agreement limit satisfy each kind. A revising adjudication records the original dissenters as `superseded_dissenting_lines` so it can validate adjudicator independence after the row receives fresh solves.

| List | Fields |
|---|---|
| `inventory` | `id`, `slot_sha256` and `state` (`planned`, `drafted`, `checked`, `accepted`). |
| `events` | `id`, `phase`, `kind`, `date`, `author`, `reviewer` (each a `model` and a `family`), `source_sha256`, `verdict`, `report` and `findings`. |
| `rows` | `item`, `part`, `response_format`, `item_hash`, `author`, `key`, `key_value`, `reference_answer`, `points`, `solves`, `machine`, `screens`, `status` and `adjudication`. |
| `findings` | `id`, `item`, `kind`, `status` and `summary`. |

A solve has `solver`, `blind`, `sealed_sha256`, `item_hash` (the hash of the item version it solved), `answer`, `value`, `method`, `seconds` and `agrees`. A point of a free-response row has `id`, `reference` and `solvers`. The `machine` record has `kind`, `reference`, `methods`, `agreement`, `rounded`, `truncated`, `margin_ok`, `calc_path` and `result`. The `screens` are `duplicate`, `clues`, `figure`, `scope` and `time`, each with `result` and `detail`. An `adjudication` has `id`, `outcome`, `by`, `date`, `rationale` and `supersedes_hash`. A ledger holds no key text beyond the letter, no solution and no rubric.

### Synthetic projection (`schemas/bc-projection.schema.json`)

The input of `bc conform` and `bc keys`: `schema_version`, `revision`, `program`, `edition`, `form` and `items`. A multiple-choice item has `id`, `number`, `module`, `unit`, `strand`, `skill_group`, `representation`, `figure`, `family`, `context`, `calculator` (`class`, `ops`, `features`), `answer_form`, `check`, `difficulty`, `option_order`, `key` and four `options` (`id`, `text`); a free-response item has `id`, `number`, `module`, `scope`, `theme`, `setting` and `parts` (`part`, `strand`, `calculator`, `answer_form`, `check`, `points` of `id` and `skill_group`), and optionally the fields a drafted question echoes: `archetype`, `representations`, `figure` and `practice_points` on the question, `method_named`, `seconds` and `reference` (the reference answer) on a part, and `kind` on a point. `bc conform` compares each optional field that is present with the plan, and `bc keys` requires `reference` and `kind` on a question that gives `practice_points`. The schema is closed, so an unknown field, a boolean `schema_version`, a null option text or an id of the other response kind is a `projection` violation and not a crash. Every `pattern` of the five `bc-*` schemas ends with `(?![\s\S])`, because `jsonschema` matches with `re.search` and a plain `$` accepts a trailing newline; a form, id, date, path or hash followed by a newline is a schema error.

### Item source records (`schemas/bc-item.schema.json`, `schemas/bc-figure.schema.json`)

Owned by BCD0.4 (#355). A drafted Calculus BC question is a YAML record `items/calculus-bc/<form>/<slot id>.yaml` (file name equals `id`); a figure has a spec `figures/<slot id>.fig.yaml` and a generated `figures/<slot id>.svg` beside it. Both schemas are closed. The authoring conventions, with the reasons, are in `docs/drafting/calculus-bc-authoring.md`; `apcy blueprint bc items check|projection|hashes|plan|figures FORM` reads them.

An item has `schema_version`, `revision`, `form`, `id`, `slot`, `stem`, `figure`, `options`, `key`, `solution`, `methods`, `distractors`, `calculator_path`, `scenario`, `skeleton`, `params`, `bindings` and `task`. `slot` echoes the blueprint slot (`number`, `module`, `unit`, `strand`, `skill_group`, `representation`, `figure`, `family`, `context`, `calculator` with `class`, `ops` and `features`, `answer_form`, `check`, `difficulty`, `seconds`, `option_order`, `planned_key` and `fingerprint` with `task_shape`, `given` and `concept`); every value is compared with the frozen blueprint, which stays the source of truth. `stem` and `solution` are lists of blocks (`type` is `paragraph` with `text`, `math-inline` or `math-display` with `tex`, `table` with `columns`, `rows` and `alt`, or, in a stem, `figure`). `figure` has `spec`, `svg`, `alt` and `long_description`. `options` has the four letters `A` to `D`. Each of `methods` has `name` and `summary`. Each of `distractors` has `option`, `error` (a kebab-case name of the one error) and `note`. `calculator_path` is the ordered list of steps a student types; a step has `op`, then `expr` or `exprs`, `interval`, `from`, `to` and `at` as its operation needs, and `reads`. `scenario` has `setting`, `objects` and, optionally, `people`, and is required on an `applied` slot only; each entry is registered under the form's `bc-N` namespace of `registry/scenarios.yaml`. `skeleton` is one sentence of 20 to 300 characters that names the structure of the solution with no digit in it; no two items share one. `params` is a map of 1 to 24 entries from a lowercase name (`^[a-z][a-z0-9_]{0,23}`) to an integer or a decimal string: every number written in the stem and in the figure's expressions is the absolute value of one, and every param is written in one of them (rule `item params`), and the machine check reads its inputs from it. `bindings` is a list of 1 to 60 entries, each with `in` (`stem`, `figure` or `path`), `at` (the figure input, such as `curves.upper.expr`, `field.expr`, `polar.theta.1`, `axis.y` or `region.from`, required with `figure`; with `stem`, optionally the stem unit, a block index or a table cell such as `1.rows.0.2`) and `text`, a template in which `<<name>>` stands for a param. In the stem a template that starts with a math delimiter must equal a whole formula, any other is a phrase; in the figure it must equal the whole input; in the calculator path it must equal a whole expression. A phrase begins at the start of its text, after a space or after `(`, and ends at the end of its text or before `.,;:?!)` (before a space too when the template itself ends in one of those), so `7 feet per second.` is not found in `7 feet per second squared.`. Every number of the stem must lie inside a matched binding, every cell of a table must be bound whole (headers included), every figure input and every label a student reads (`curves.<id>.label`, `polar.label`, `axis.label`) must have a binding of its own name, and every param must be used by one (rule `item binding`). `task` is the operation the question asks for, one literal phrase of the stem found whole by the same boundary rule (rule `item task`); the machine check of the item holds the same text, and the templates of its bindings, as constants, so a task word, an equation role, a unit or a direction cannot change by editing the stem and its template together. A numeric option is written with one pair of math delimiters (`\(-3\)`); a number outside a formula is never written with an ASCII hyphen as its minus (rule `item minus`); and no option is the sum, difference, half or double of another option or of two others, within the precision written (rule `option relation`).

A figure spec has `schema_version`, `id`, `kind` (`function-graph`, `derivative-graph`, `slope-field`, `region`, `polar-curve`, `option-graphs`, `diagram` or `parametric-path`), `title`, `window` (`x` and `y`, each a pair), `grid` with `step`, `scale`, `describe` (`vertices`: the long description of a graph whose curves are all `data` lists the points and the shape of each segment and says nothing about the x-axis, a sign or an extreme; used by free-response figures whose parts ask the student to read the graph, absent for every multiple-choice figure), `label_every` (how often the axes are numbered), `x_title` (the letter under the horizontal axis, for example `t`; `x` if absent), `points` and, by kind, `curves`, `field`, `region` or `polar`. A curve has `id`, `expr` or `data`, `domain`, `style` (`solid` or `dashed`) and a `label`; a label has `text`, `x`, `y` and `anchor`. A slope field has `field` with `expr`, `lattice` (`x`, `y`) and `segment`. A region has `region` with `upper`, `lower`, `from` and `to` (a number or `intersection`), and `axis` draws a dashed line of revolution (`x` or `y`, and its `label`). A polar curve has `polar` with `expr`, `theta` and `label`. `points` marks the key points: `curve`, `x`, `y` (or `theta` and `r`), `mark` (`filled` or `hollow`) and an optional `label` with `text`, `dx` and `dy`. A number is an integer or a decimal written as a quoted string, because the repository's YAML reader has no floats.

An `option-graphs` spec supplies `graphs` with exactly four expressions (`A` through `D`) on the same horizontal window.
A `diagram` names its `vertices` by capital letter and supplies the coordinates of each. Optional `label_side`
places a vertex label `above` or `below` its point. The figure generator and the source checker use the same spec
for both the diagram and the student text description.

A `parametric-path` spec supplies `parametric` with the two ADR 0004 coordinate expressions
(`x`, `y`, both in the variable `t`) and a finite, increasing `domain` of two numbers.
Bind these inputs as `parametric.x`, `parametric.y`, `parametric.domain.0` and
`parametric.domain.1`. The renderer samples the continuous path at 401 evenly spaced parameter
values. The samples must be real, finite and inside the window, and the midpoint must give a
visible arrow direction. The SVG shows an arrow along increasing parameter values and labels both
endpoint parameters. Its generated description gives the endpoint labels and coordinates, points
along the drawn curve in traversal order, and the meaning of the arrow.

### Free-response source records (`schemas/bc-frq.schema.json`)

Owned by #356 (BCD0.5). A drafted free-response question is a YAML record `items/calculus-bc/<form>/<id>.yaml` with an id of the form `bc-N-frq-a-qNN` or `bc-N-frq-b-qNN`; `apcy blueprint bc items check|projection|hashes|plan|figures FORM` reads it with the multiple-choice records. The schema is closed and borrows the stem, figure, solution, calculator step, param and binding definitions of `bc-item.schema.json`; the conventions, with the reasons, are in the "Free response" section of `docs/drafting/calculus-bc-authoring.md`. Nothing here changes a versioned schema; the package fields for the tags, the examples and the response space belong to #362.

A question has `schema_version`, `revision`, `form`, `id`, `slot`, `stem` (the shared stem, with one `figure` marker when the plan has a figure), `figure`, `scenario` (`setting`, `objects` and `people`), `params`, `bindings` and `parts`. `slot` echoes the question's plan (`number`, `module`, `scope`, `theme`, `archetype`, `setting`, `representations`, `figure` and `practice_points`). `params` and `bindings` are those of the shared stem and the figure; a part may add its own, and a param name is used once in the whole question.

A part has `part`, `slot`, `tags`, `stem`, `task`, `skeleton`, `params`, `bindings`, `calculator_path`, `answer`, `solution`, `methods`, `space` and `rubric`. Its `slot` echoes the part's plan (`strand`, `calculator` with `class`, `ops` and `features`, `answer_form`, `check`, `method_named` and `seconds`). `tags` holds the `unit` of the strand and the `skill_groups` of the points; both are derived and compared. `task` is one literal phrase of the part's stem and `skeleton` one sentence with no digit; a skeleton is unique among the multiple-choice items and the parts of the batch. `answer` has `text` (the reference answer as the worked solution states it), and `value` (a number), `values` (a number for each answer point, by point id) or `interval` (two end points), as the plan's check and answer form need. `methods` lists each in-scope method as a `name` and a `summary`. `space` has `pages` (always 1, ADR 0006) and `fits`, the reason the worked solution fits one page; a worked solution longer than about 12 blocks or 1500 characters is a warning of `bc items check`, never a failure.

`rubric` has one criterion for each point of the part, with the point's `id`, `skill_group` and `kind` (compared with the plan) and `earns`, `not_earned`, `methods` (the names of the part's methods the point credits), and, where they apply, `setup` (what a setup point requires), `units`, `rounding` (`accepted`, the three-decimal values a scorer accepts, and `premature`, the value a solver who rounds an intermediate value gets, or null) and `depends` (`rule`, either `requires` or `follows`, and `point`, an earlier point of the same part). `rounding` is carried by the point that holds the decimal value of a `decimal-3` part (any kind), and `accepted` lists the rounded value and, when it differs, the truncated value. `examples` has an `earning` and a `not_earning` example, each a `response` with a one-line `verdict` that begins "Earned:" or "Not earned:". Every string of a criterion that holds mathematics writes it in ADR 0005 notation between `\(` and `\)`, because the criteria are drawn through the #342 renderer.

#### What the checks guard (second and third reviews of #355)

The mechanical checks cover a boundary and the independent solves cover the rest; neither is asked to do the other's work.

* **Guarded by the bindings and the machine checks.** Every number of the stem; the role of every numeric expression or equation (where it stands and what it does: the axis of revolution, the boundary line, the target equation); the units and the direction of every quantity (the whole phrase that gives them is a binding); the one bound `task` phrase of each item; and the text of an option that a machine check reads, compared whole.
* **Guarded by generation from the checked inputs.** Everything a figure or a table says about itself is generated from the spec or the cells and compared whole by `bc items check`: the alt text and the long description of every figure (`bc_figures.describe_alt` and `describe_long`: the curves, the turning points, the meetings with the x-axis, the region, the signs of r, the marked points), the alt text of every table (`bc_items.table_alt`), and the label of a marked point (its own coordinates). A figure input of another kind (a `field` on a graph, a `polar` on a region) is refused. The geometry that decides the answer is checked by the machine check of the item: each marked point is on its curve exactly (or to 1e-9) and drawn filled, the shaded region and the axis come from params, and the range of a polar curve is the one the item needs.
* **Guarded by the independent blind solve and the editorial check** that #355 already requires of every item: hand-written prose, including prose that changes the role of an expression a binding already holds, such as "the series of absolute values of ...", "substituting −x for x" or "moving toward instead of moving away". The solver confirms that the clause that introduces each bound expression says what the machine check assumes. A formula appended to a stem that no binding or check reads, and a numeral in running prose that is not part of the mathematics, are in this class until the follow-up that binds every TeX span of a stem lands.
* **An incidental number is never written in a stem.** A year, a question number, a page or an instruction number is a number the checks must read: either make it a param with its own binding (and a check that reads it) or leave it out. Question numbering stays out of the stem; the form already numbers the questions.

### Commands

`uv run apcy blueprint bc check [--root DIR] [--forms bc-1,...]` checks forms; without `--forms` all five forms are required (they are committed: `blueprints/calculus-bc/bc-1.yaml` to `bc-5.yaml` and the generated `frq-matrix.yaml`), and the batch rules and the matrix drift check run as part of that command. `bc conform PROJECTION... [--complete]` and `bc keys [PROJECTION...] [--complete]` hold a synthetic projection of drafted items to the plan. `bc matrix [--write | --check]` generates or verifies `frq-matrix.yaml`. `bc ledger LEDGER... [--hashes FILE] [--complete]` checks ledgers (with `--complete` it also fails while an inventory entry is `planned` or `drafted` or a row belongs to a drafted item), and `bc ledger-init FORM` prints the skeleton of a form's ledger. `bc items check|projection|hashes|plan|figures FORM [--items DIR]` (`check` also takes `--registry FILE`, default `registry/scenarios.yaml`) reads the item source records (`items/calculus-bc/`): `check` applies every item rule and runs `conform` and `keys` on the derived projection, `projection` and `hashes` print them, `plan -o DIR` writes the schema-v2 authoring directory of the drafted items (with the ten-minute skippable practice break after `mcq-b` once that module is in the plan, #336), and `figures [--write]` checks or re-renders every figure. Exit status 0 means every rule holds, 1 means violations and 2 means bad usage. Violations print as `<where>: <rule>: measured <value>, limit <limit>`, sorted, so a rerun is identical. `apcy blueprint check`, `apcy blueprint conform` and `apcy keys check` are unchanged.

Fixtures in `blueprints/calculus-bc/fixtures/` are mutation records (a `base`, a list of `edits` and the `expect`ed rule and location pairs) applied to the real `bc-1.yaml` by the tests.

## SAT blueprints

Owned by issue #367 (SD0.3). The SAT practice forms are planned apart from the Cybersecurity
blueprints: `blueprints/sat/sat-N.yaml` (`N` is 1 to 5) with schema `sat-blueprint`, the rule values
in `tools/apcy/sat_blueprint_constants.py` and written in
[`docs/drafting/sat-blueprint-rules.md`](drafting/sat-blueprint-rules.md). Nothing in the legacy
blueprint schema, validator, constants or hashes is shared or changed. The manifests are generated by
`apcy blueprint sat generate` and are exactly its output. The five manifests are committed and frozen at
`blueprint_version` 1 (a test compares them byte for byte with the generator), with their freeze
evidence in `reviews/sat/<form>/blueprint.yaml`. A change to a slot is a new revision recorded as a
new freeze round; earlier rounds stay as history, each the complete ordered reservation of its time.

### SAT blueprint record

| Field | Meaning |
|---|---|
| `schema_version`, `blueprint_version` | The record version (1) and a counter bumped by every approved slot change. |
| `program`, `edition`, `form` | `sat`, `"1"`, and `sat-1` to `sat-5` (equal to the file name). Together they identify the catalogue tuple `(sat, "1", form)`. |
| `spec` | The three certified spec files the plan relies on, each as `file` and `blob` (the git object id), checked against the working tree. |
| `plan` | Five entries in ADR 0003 vocabulary: `module r1`, `route`, `break`, `module m1`, `route`. A route has `source`, `lower`, `upper`, `rule: {kind: min-correct, v: 1}` and `scorable`. A `threshold` is a schema error; #371 supplies it when the package is compiled. The break is 10 minutes and `skippable: true`. |
| `modules` | The six modules in order `r1`, `r2-lower`, `r2-upper`, `m1`, `m2-lower`, `m2-upper`, each with `section` (`rw` or `math`), `stage`, `branch`, `minutes`, `review: module`, `includes: []`, `tools` as in a v2 plan module, the recorded easy/medium/hard `mix`, and `slots`. |
| `paths` | The four paths, `ll`, `lu`, `ul`, `uu`, each the modules a student visits. The check recomputes them from the plan. |
| `totals` | Recorded `authored`, `rw`, `math`, `pretest`, `path_presented`, `path_scored` and `path_minutes`; each must equal the recount. |

Per slot: `id` (`<form>-<module>-qNN`, the future item id), `number` (restarts in each module),
`domain`, `skill`, `difficulty` (`easy`, `medium`, `hard`), `pretest`, `format` (`choice-4` maps to
item kind `choice`, `spr` to `numeric`), `stimulus` (its `kind` and its `graphic`) and `seconds`. A Reading and
Writing slot has `subject_area` and a Math slot has `calculator_use`; the schema allows neither on
the other section. The schema is closed at every depth.

### `apcy blueprint sat check [--root DIR] [--reviews DIR [--require-freeze]] [--no-spec-pin]`

Checks `sat-1.yaml` to `sat-5.yaml` in `DIR` (default `blueprints/sat`). There is no partial
success: a missing, extra or unreadable form is a violation. `check` never writes. With `--reviews`
it also checks the evidence files it finds under that directory (below); an empty directory passes
unless `--require-freeze` is given, which needs `--reviews` and requires `blueprint.yaml` and
`checks.yaml` for each of `sat-1` to `sat-5` and the batch `screen.yaml` (rule `evidence files`).
An empty or `null` file is a schema violation, never a pass. Exit 0 when clean, 1 on
violations and 2 on bad usage. Every failure prints `<where>: <rule>: measured <value>, limit <limit>`,
grouped by rule in a fixed order and then by location. The rule names are listed in the rules
document.

### `apcy blueprint sat generate DIR`

Writes the five manifests into `DIR`, creating it if needed. The output is deterministic and
round-trips through `yamlio.load_yaml`.

### `apcy blueprint sat freeze --reviews DIR --date YYYY-MM-DD --reviewer-model TEXT --report PATH [--root DIR]`

Writes `DIR/sat-N/blueprint.yaml` for all five forms from the manifests in `--root` (default
`blueprints/sat`): a new record with one round, or one more round on an existing one. Every slot hash,
path inventory and blueprint hash is computed, none typed; the date is an argument. It refuses
manifests that fail `check`, refuses a revision whose round already exists (exit 1) and writes nothing
unless all five records pass the evidence check. The output is deterministic. An existing
`blueprint.yaml` is validated against its schema (and its form) before any field is read; an empty,
null, malformed or foreign file is reported and left untouched, never replaced. Findings that are
`open` or `disputed` in the newest round are carried unchanged into the new round. The date must be a
real calendar day written `YYYY-MM-DD`, and the reviewer and report are held to the whole string
(one line, no control character, no outer space; a `.md` path), a rule `check` applies to every
round of the three evidence files; a line or paragraph separator (U+2028, U+2029) is not allowed in
a one-line field. A batch is all five or none, and `tools/apcy/sat_freeze.py` is built for that:
`DIR` itself must not be a symbolic link (it is refused, not resolved) and is opened once as a
directory handle; every later step is relative to that handle, so nothing can redirect a path
component. An exclusive, non-blocking `flock` on `DIR/.freeze.lock` (opened `O_NOFOLLOW`, never
deleted, and ignored by git) is held from the first read to the last cleanup, and a second freeze
**fails at once** with a diagnostic and writes nothing, rather than waiting. Each form directory is
opened by handle without following a link (a symbolic link, a non-directory or an unreadable
directory is refused), and the review directory, the five form directories and the existing
destination files must have distinct `(st_dev, st_ino)` identities, which also catches hard-linked
and bind-mounted aliases. Each destination is read once under the lock, and those bytes are both
the basis of the plan and the rollback copy; each text is reloaded and compared with the validated
record. The files are staged in their own directory with exclusive creation and a random name (so a
stale file or link of any name is never followed), recorded as owned before they are written;
immediately before the first replacement each directory is looked up again and must still be the
handle held, and each destination must still hold its snapshot; then they are moved into place. A failure restores the earlier files from the
snapshots and removes only what this run created, and every filesystem error, a failed cleanup
included, is a diagnostic with a non-zero exit, never a traceback.

### `apcy blueprint sat conform ITEMS... [--root DIR] [--complete [--subject rw|math]]`

Reads authored item records (schema `sat-authored`: `schema_version`, `form`, and `items`, each with
`id`, `module`, `number`, `domain`, `skill`, `difficulty`, `kind` of `choice` or `numeric`, `pretest`,
an optional `scored`, `stimulus`, `est_seconds`, and `subject_area` or `calculator_use`, and
optionally the module's `tools`) and joins each to the slot with its id. A difference prints
`<item id>: <rule>: measured <claimed>, limit <planned>`, with the rules `conform id`, `conform
annotation`, `conform kind`, `conform scoring`, `conform timing` and `conform policy`. Missing items
are a notice; with `--complete` they are an error (`conform count`), and `--subject` limits the
requirement to 81 Reading and Writing or 66 Math items. An id is authored once per invocation (the
same record given twice is a `conform id` violation), and an empty or `null` file is a schema
violation. This mode reads planning annotations and can be run throughout drafting.

### `apcy blueprint sat conform --package DIR [--root DIR] [--reviews DIR] [--items-root DIR]`

Reads the output directory of `apcy compile-plan` for one complete SAT form. The form id comes
from `plan.js`. The command checks the envelope, inventory and hashes of the manifest, question,
answer and route-key assets, and any figures. It checks the blueprint under `--root` (default
`blueprints/sat`), the latest freeze under `--reviews` (default `reviews/sat`) and all authored
`sat-item` YAML records under `--items-root/<form>` (default `items/sat/<form>`). It compares the
package to the complete v2 projection of those records and the repository's `sat/1` profile,
including the break, module policy and minutes, ordered slots, question format, keys, rationales,
both route thresholds and the exclusion of pretest keys. It refuses placeholders.

Success prints the four frozen paths with their own module order, time, visible item count and
scored count, followed by the unused modules for each path. This mode requires no authored
projection arguments and already requires the entire form. Exit codes are 0 for conformance, 1
for a violation and 2 for bad usage. The command leaves the package, sources and review evidence
on disk as it found them.

### SAT review evidence

| File | Schema | Content |
|---|---|---|
| `reviews/sat/<form>/blueprint.yaml` | `sat-review-blueprint` | Freeze rounds. Committed for all five forms at revision 1; round 1 names its independent reviewer, date and report (`reviews/sat/blueprint-freeze-r1-review.md`), and has no findings. It attests the plan only. |
| `reviews/sat/<form>/checks.yaml` | `sat-review-checks` | Draft-stage rows for authored items. |
| `reviews/sat/batch/screen.yaml` | `sat-review-screen` | The cross-form screening inventory and adjudications. Committed with `rounds: []` until items are drafted. |

Hashes are `package.sha256_hex` of parsed records, and every date is `YYYY-MM-DD` and never
decreases from one round to the next. These paths are separate from the legacy
`reviews/<exam>/ledger.yaml` that `apcy council` reads, and review evidence stays out of package
hashes.

A freeze round has `revision` (the `blueprint_version` frozen), `blueprint_hash`, `date`,
`reviewer_model`, `report` (a repository-relative Markdown path), `slots`, `paths`, `findings`,
`content_count`, `solve_count` and `screen_status` (`no-content`, `clear` or `open`). A slot row
has `id`, `module`, `number`, `skill`, `kind` (`choice` or `numeric`), `pretest` and `slot_hash`,
which covers the slot and its module's policy but not its siblings. A path row has `id`,
`item_ids` in order, `presented`, `scored`, `pretests` (the ids of the pretest slots, in order) and
`minutes`. With no authored item, `content_count` and `solve_count` are 0 and `screen_status` is
`no-content`: the round attests the plan and awards no content clearance. A finding has `id`,
`item`, `criterion` (`1` to `9`, or `plan`), `summary` and `status` (`open`, `disputed`, `fixed` or
`withdrawn`).

A draft-stage round in `checks.yaml` has `revision`, `blueprint_hash`, `date`, `reviewer_model`,
`report`, `covered_items` and `findings`. Each covered item has `id`, `hash`, `full_solve`,
`slot_hash`, `author`, `provenance` (always `original`), `fingerprint` (`task_shape`, `concept`,
`evidence_kind`, `direction`), `blind_result_ref`, `elapsed_seconds`, `review_band` and the five
booleans `answer_ok`, `rationale_ok`, `independence_ok`, `accessibility_ok` and `clue_ok`.

A screening round in `screen.yaml` has `revision`, `date`, `reviewer_model`, `inventory_hash` (the
hash of the sorted `items`, each an `id` and `hash`), `pair_count`, `detector_version`, `report` and
`adjudications`. An adjudication has `id` (`sat-d-NNNN`, never reused, ascending), `rule`, `items`,
`hashes` (aligned with `items`), `evidence`, `score_ppm` (`floor(1,000,000 x score)`, or null),
`status`, `decision`, `reason`, `reviewer_model`, `date` and `supersedes`. A status of `open` or
`disputed` goes with the decision `pending` or `rewrite`, `fixed` with `rechecked` and `withdrawn`
with `false-positive`; a closing row names the row it supersedes, which is about the same rule and
items and is open or disputed. Each rule fixes how many distinct ids a row names (two for the
similarity, option, template, fingerprint and stem rules, in sorted order; two with the source
first for `key-leak` and `answer-phrase`; one for `internal-clue`; one or two for `manual`, two in
sorted order). There is no blanket waiving and nothing is mirrored into
`registry/dupe-waivers.yaml`.

The newest round of `blueprint.yaml` and of `checks.yaml` is bound to the manifest's current
`blueprint_version` and `blueprint_hash` (and, in `checks.yaml`, to the current `slot_hash` of each
covered row); earlier rounds are history and are not recomputed against a later revision. A finding
names a reserved item id, a path id or the form id, and one that is `open` or `disputed` stays in
every later round, about the same item and criterion, until a round lists it as `fixed` or
`withdrawn` (rules `finding carry` and `finding reference`). An earlier round cannot name the
digest of the current manifest, and an earlier freeze round keeps a complete inventory of the form's
reserved ids and the four paths.

### SAT item source records (`schemas/sat-item.schema.json`, `schemas/sat-figure.schema.json`, `schemas/sat-review-drafts.schema.json`)

Owned by SD0.4 and SD0.5 (#368, #369). A drafted SAT question is a YAML record `items/sat/<form>/<slot id>.yaml` (file name equals `id`) for both sections; a data display has a spec `figures/<slot id>.fig.yaml` and a generated `figures/<slot id>.svg` beside it. The schemas are closed. The authoring conventions, with the reasons and the rejected alternatives, are in `docs/drafting/sat-authoring.md`; `apcy blueprint sat items check|figures|hashes|authored|plan|ledger FORM` reads them.

An item has `schema_version`, `revision`, `form`, `id`, `slot`, `provenance`, `fingerprint`, `passage`, `stem`, `figure`, `options`, `key`, `rationale`, `distractors`, `support`, `calculator_path`, `skeleton`, `params`, `task` and `bindings`. `slot` echoes the frozen blueprint slot (`number`, `module`, `domain`, `skill`, `difficulty`, `pretest`, `format`, `stimulus` with `kind` and `graphic`, `seconds`, and `subject_area` in Reading and Writing or `calculator_use` in Math); the blueprint stays the source of truth. `provenance` has `author` (`model`, `family`), `original` (always true), `statement` (40 to 400 characters, what the author composed and what it consulted) and `registered`, the `settings`, `objects` and `people` the item uses from its form's `sat-N` namespace of `registry/scenarios.yaml` (`sat-1` to `sat-5`, with `sat-2`, `sat-3` and `sat-4` empty until those forms are drafted); each registered name must occur in the item's own text and belongs to one item. `fingerprint` has `task_shape`, `concept`, `evidence_kind` and `direction`.

`passage` is the stimulus of a Reading and Writing item and has `kind` (`text`, `paired-text` or `notes`, the blueprint's stimulus kind), then `paragraphs` for a text, `texts` (two entries, `label` `Text 1` and `Text 2`, each with `paragraphs`) for a pair, or `lead` (ending in a colon) and `notes` for a bulleted note set, and optionally a `table` with `columns`, `rows` and `alt` (the alt text generated from the cells by `sat_items.table_alt`, compared whole). Its length, the paragraphs, texts or lead and notes joined by one space, is held to the 150 to 900 code points of rule R8. A Math item has no passage. `stem` and `rationale` are lists of blocks (`paragraph`, `math-inline`, `math-display`, and in a stem `table` or a `figure` marker that stands for the item's `figure`). `figure` has `spec`, `svg`, `alt` and `long_description`; the alt text and the long description are generated from the spec and compared whole. `options` has the letters `A` to `D` for `choice-4`; a student-produced response has none. `key` is a letter, or for a student-produced response a list of 1 to 4 exact values (an integer, a decimal or a fraction a student can type, magnitude below 100000); the author states the exact value and the grader derives the truncated and rounded forms. Each of `distractors` has `option` (a letter) or `value` (a wrong response), `error` (a kebab-case name of the one error) and `note`. `support` has `quotes` (words of the passage that make the key the only supported one, each found verbatim), `notes` (the numbers of the notes a notes item draws on) and `convention` (a slug, required on a Standard English Conventions item). `calculator_path`, `skeleton`, `params`, `bindings` and `task` are the Calculus BC fields of the same name, required on a Math item and refused on a Reading and Writing item. The rules `item slot`, `item passage`, `item support`, `item key`, `item distractors`, `item rationale`, `item figure`, `item clue`, `item registry`, `item skeleton` and `option relation` name what `sat items check` applies.

A data display spec (`bar-graph`, `line-graph` or `scatterplot`) has `schema_version`, `id`, `kind` (a coordinate graph of a function is a `function-graph` spec of `schemas/bc-figure.schema.json`), `title`, `x_label`, `y_label`, `y` and `x` (each an axis with `min`, `max` and `step`), `scale`, `x_scale`, `label_every`, `x_label_every`, `value_labels`, `point_labels`, `categories`, `series` (each with `id`, `label` and `values`) for bars and lines, and `points` (each `x` and `y`) with an optional `line` (`slope`, `intercept`) for a scatterplot. A value a student must read lies on a gridline or is labelled (`value_labels`, `point_labels`). The drawn SVG is read back and every mark is compared with its value.

A `geometry` spec (`schemas/sat-figure.schema.json`) has no axes, categories or series: `schema_version`, `id`, `kind`, `title`, `scale` (pixels per unit, at least 16), `to_scale` (false prints "Not drawn to scale." and lets a label differ from the drawing), `points` (`id`, `x`, `y` and an optional `label`; the coordinates are positions, never read by a student), `segments` (`from`, `to`, optional `label`, `side` and `style`), `angles` (`at`, `from`, `to`, optional `label`, and `right`) and `circles` (`center`, `radius`, an optional `label` and `radius_angle`). Rules the spec check applies (a violation fails `sat items figures` and the render): an angle's two arms are drawn along segments; a right angle is perpendicular and carries no label; in a to-scale figure a numeric label (an angle's with or without the degree sign) equals the drawn length, angle or radius; two labels never share one binding address; and no two labels overprint. A point name stands away from the figure's centre when that place is clear of every drawn line and vertex dot, else in the nearest of sixteen directions that is; a point or radius label with no clear place is refused. A labelled circle draws one radius, at `radius_angle` (whole degrees, counterclockwise from the positive x direction, default 0), and the label stands beside that radius. The binding inputs are the title and each label, at lower-case addresses (`segments.ad.label`, `angles.abc.label` with the vertex in the middle, `circles.o.label`). The long description names the labelled points, the labelled and unlabelled segments, the marked angles, the radius that is labelled and, when the segments form one closed polygon through every point, that outline and the points where it turns inward; it never gives a value worked out from the figure. The drawn SVG is read back: each mark, arm, arc radius and sweep, label (text, names and position), radius and the scale note is compared with the spec, and the frame states the spec's map to six places.

`reviews/sat/<form>/drafts.yaml` (`sat-review-drafts`) is the author-side ledger of a form: `form`, `revision`, `blueprint_hash`, `rows`, `editorial` and `findings`. A row has `item`, `response_format`, `item_hash`, `slot_hash`, `author` (`model`, `family`, `line`), `machine` (`kind` `exact`, `structural` or `none`, `methods`, `reference`, `accepted_forms` for a student-produced response, `distractors` and `result`), `screens` (`structure`, `duplicate`, `clues`, `figure`, `accessibility`, `scope` and `time`, each a `result` and a `detail`), `solves` (empty until the sealed blind solves of #370) and `status` (`drafted` or `checked`). An `editorial` event has `id` (`sat-N-EXXX`), `date`, `author_lines`, `reviewer` (`model`, `family`, `line`), `items`, `source_sha256`, `verdict`, `report` (a Markdown path) and `findings`. A reviewer is never of an author's line, and for a form of one family never of that family (#357). The derived fields of a row are recomputed from the records by `apcy blueprint sat items ledger`.

## Framework check

`apcy framework check [--root specs/framework]` reads `unit-1.yaml` to `unit-5.yaml` and `skills.yaml`.

A unit file has a `unit` mapping with `id` (the unit number, `"1"` to `"5"`; a bare number is accepted) and, at the top level of the file, `topics[]`. Each topic has `id` and `learning_objectives[]`, each learning objective has `id` and `essential_knowledge[]`, and each essential-knowledge entry has `id`. `los` and `eks` are read as aliases for `learning_objectives` and `essential_knowledge`; an `id` and `topics` together at the top level, or both under `unit`, are read as well. Other keys are ignored. `skills.yaml` has `skills[]`, each with an `id` such as `1.A`.

It asserts 5 units, 24 topics, 79 LOs, 335 EKs and 16 skills; per-unit topic counts 5/4/5/4/6, LO counts 13/15/16/16/19 and EK counts 40/76/68/71/80; no duplicate id; every id matches its pattern and its parent is the id above it (a topic in its unit, an LO in its topic, an EK in its LO); topic numbers run 1.., LO letters run A.. and EK numbers run 1.. with no gaps. Units may arrive one batch at a time: a file that is not there yet is skipped with a notice, the units that are present are checked fully, and the totals are asserted only once all five exist. The check passes while `specs/framework/` is empty. The constants live in `tools/apcy/framework_constants.py`.

### Framework index fields (`schemas/framework.schema.json`)

The unit files under `specs/framework/` are written in the dirty room and validated against `schemas/framework.schema.json`. Beyond the ids and nesting above, these fields carry the content that clean-room writers use, except `source_page`, which is reserved for the wall gate and the audits.

| Field | Where | Meaning |
|---|---|---|
| `description` | unit | One-line description of the unit, in our own words. |
| `suggested_periods` | unit | Suggested class periods for the unit, as published. |
| `suggested_skills` | topic | Skill category numbers the topic suggests (1 Analyze Risk, 2 Mitigate Risk, 3 Detect Attacks, 4 Collaborate). |
| `summary` | topic | A summary of the topic, in our own words. |
| `source_page` | LO, EK, skill | Reserved for the wall gate and audits; clean-room writers do not use it. The page where the id appears, counted from the start of the course-description PDF (the printed folio plus 7). |
| `paraphrase` | LO, EK, skill | What the student must be able to do or know, in our own words. |
| `terms` | EK | Technical terms a question may use. |
| `commands` | EK | Exact command or rule syntax where the framework teaches one; empty when none. |
| `depth` | EK | `taught` when a question may test meaning or consequence; `named-only` when it may test only recognition or classification. |
| `classification` | EK | A category the framework files the item under, which a question must respect. |
| `hands_on` | EK | What a student reads or writes in relation to the item. |
| `skills` | skills file | The 16 skills in `specs/framework/skills.yaml`, validated against `schemas/framework-skills.schema.json`. |
| `category` | skill | The skill category number, 1 to 4; equal to the number before the dot in the skill `id`. |
| `category_title` | skill | The category's title as the course writes it: Analyze Risk, Mitigate Risk, Detect Attacks or Collaborate. An identifier, like unit and topic titles. |
| `assessed` | skill | `true` when the exam assesses the skill's category (categories 1 to 3), `false` otherwise (category 4). |
| `not_taught` | file | Related terms outside the framework's coverage for the unit; a question must not test them. |
| `open_points` | file | Ambiguities or terminology conflicts in the source, each with `ids` (the ids concerned) and a `note` in our own words. |

## Scenario registry and content lint

Three gates read the exam content under `exams/`: `apcy registry check`, `apcy lint safety` and `apcy lint style`. All three are listed in `registry/gates.txt`, so `make check` runs them.

### What they read

Items, stimuli, FRQs and manifests, every fixture exam included. Only the text a reader sees is read, following the block contract above: a paragraph is one text with its inline runs concatenated (`["None of the ", {"em": "above"}]` reads `None of the above`), a list entry is one text, a `code` block is literal text, a `log` shows its rows but not their numbers, a `table` shows its cells, a `figure` shows its caption (its alt text is read aloud, so it is scanned but not counted as visible), and a `message` or `excerpt` shows its headers or title and then its body. Block types, field names, ids and tags are metadata and are never scanned. Text is compared after Unicode compatibility normalization (full-width letters fold to ASCII) with invisible format characters removed.

For study material, `apcy registry check` and `apcy lint safety` also read Markdown files in `study/guides/` and `study/reference/` except README files. The default study lint and example runner check both directories. `make check` runs `apcy study coverage --require-full` and fails if any framework LO or EK is uncovered. Default coverage counts only the unit guides so that a reference sheet cannot fill a gap in a lesson. Use `apcy study coverage study/reference` for the reference sheets alone. Register example artifacts under `study` in `registry/scenarios.yaml`. The gates check the title, rendered text including image descriptions, external destinations, inline code, code blocks and expected output. A diagnostic identifies the guide and the start of the affected block. Relative links to local assets are allowed. The registry and safety gates also read topic drill YAML under the `study` namespace. Topic drill items share the exam option and explanation style rules.

Registry and safety also scan the generated worksheets and answer pages under
`study/drills/generated/` as Markdown in the `study` namespace. The
[procedural generator](study/drills.md) checks the collection byte for byte
with `apcy drills generate --check`. These pages do not contribute to guide
coverage. Topic worksheets keep their separate `apcy study drills --check`
gate and only their YAML sources enter the content checks.

### Registry

`schemas/registry.schema.json` defines `namespaces`: one entry for each of `exam-1`, `exam-2`, `exam-3`, `exam-4`, `exam-5`, `study`, `fixtures`, the Calculus BC namespaces `bc-1`, `bc-2`, `bc-3`, `bc-4` and `bc-5` and the SAT namespaces `sat-1` to `sat-5`, and the Trainer namespaces `trainer` and `trainer-u1`, `trainer-u2`, `trainer-u3`, `trainer-u4` and `trainer-u5`, and no others. A `bc-N` or `sat-N` namespace lists `settings`, `objects` and `people` only (decision log #336, 2026-12-21, D2: the applied settings of a Calculus BC form, the things in them and any named person; `bc items check` requires the `scenario` of a drafted item to be registered under its own form), `trainer` (Calculus BC and SAT Trainer content) lists the same three, `trainer-uN` (Cybersecurity Trainer content of unit N) lists every category, and the rule that a name belongs to one namespace holds across all twenty-three. Every other namespace lists all of `organizations`, `sectors`, `settings`, `people`, `usernames`, `hostnames`, `domains`, `address_blocks` and `file_names`; a list may be empty, a namespace may not be missing a category or have a misspelled one. Entries are non-empty strings without leading or trailing space, unique within a list. `apcy registry check` validates the file against the schema first and stops there if it fails. Then:

- `address_blocks` are networks (`192.0.2.0/24`, `2001:db8:1::/48`) with no host bits set; `hostnames` and `domains` are DNS names, compared in lowercase without a trailing dot; every other entry is compared ignoring case and repeated spaces. Duplicates after that normalization fail, also inside one namespace.
- An entry may belong to one namespace only. Address blocks of different namespaces may not overlap, and a dotted DNS name may not equal, or lie under, a name registered in another namespace (`corp.example.test` in one namespace excludes `mail.corp.example.test` in another).
- Registered names may not be on the real-organization denylist.

Each artifact in a content file is harvested by category and must belong to that file's namespace (`exams/exam-N` is `exam-N`, everything under `exams/fixtures` is `fixtures`; fixtures get no exemption):

| Category | Harvested from | Owned when |
|---|---|---|
| address | IPv4 and IPv6 literals, including bracketed URL hosts, `Host:` values, `host=` values, labelled fields (`src:2001:db8::5`) and packet-style port suffixes (`8.8.8.8.53`, `2001:db8::5.443`) | a registered block of the namespace contains it |
| network | an address with a prefix length or netmask (`192.0.2.0/24`, `2001:db8:1::/48`, `192.0.2.0/255.255.255.0`) | the whole network lies inside one registered block of the namespace |
| domain | URL authorities, the domain of an email address, bare dotted names (`unreserved.co`) | it equals or lies under a registered `domains` entry, or equals a registered `hostnames` entry |
| hostname | a single-label URL host, the host of `user@host`, the host of a syslog-style log row, `host=`, `hostname=` and `Host:` values, and the bare word `localhost` | it is a registered `hostnames` entry (a registered domain, username or person of the same spelling does not count) |
| username | the part before `@`, URL userinfo, `user=`, `login=`, `account=`, and the sshd shapes `Failed\|Accepted <method> for NAME from <peer>`, `invalid user NAME from <peer>` and `session opened for user NAME (uid=…)` | it is a registered `usernames` entry |
| organization | a run of capitalized words (with `of`, `and`, `for`, `the`, `&` between them) followed by `Inc`, `Corp`, `Corporation`, `LLC`, `LLP`, `Ltd`, `GmbH` or `Plc`, read whole and without its legal-form punctuation (`Lakeview, Inc.` is `lakeview inc`) | it is a registered `organizations` entry |
| file name | bare dotted names in file context | it is not registered in another namespace |

The harvest reads each piece of text in context and masks what it has read, so nothing is read twice:

- **URLs.** The authority runs to the next `/`, `?`, `#`, backslash, quote or space. Userinfo ends at the last `@` whatever it contains (`https://inside.test;@outside.co/` has the host `outside.co`); the host is the longest host (name, IPv4, bracketed or bare IPv6) with an optional port, so sentence punctuation after it (`https://local.test:8443.`) is not part of it, and any text after the host is read on its own.
- **Addresses.** An IPv4 literal may carry a packet-style `.port` suffix; an IPv6 literal may carry one too, and may follow a field label that cannot itself be an IPv6 group (`src:`, `dst:`). A label made only of hex digits (`cafe:`) is read as part of the address. A prefix length or netmask makes the literal a network.
- **Host fields.** Decode percent escapes in URL hosts and host fields before lookup. Check the full network when a host field contains a prefix. A message header named `Host` follows the same rules as a host in a log. An explicit port identifies a host even after a file verb.
- **Values.** `host=`, `hostname=`, `Host:` and syslog hosts are parsed as hosts, so an address there is an address and not a hostname. A log level (`INFO`, `[WARN]`) between the timestamp and the program is not a host. `user=` takes its value whole (`user=alice.smith` is a username, not a domain).
- **Dotted names.** A name whose last label cannot be a top-level domain (`802.1X`, `802.11ax`, `sha256`) is not a host. A dotted name that is code is not a host: a field name before `=` or a comparison (`src.ip=…`, `ip.addr == …`), a module path after `import` or between `from` and `import`, and, in code blocks and logs, a call (`os.path.join(…)`).
- **File context.** A bare dotted name is a file name when its last label is listed in `registry/file-extensions.txt` and not in `registry/tld-extensions.txt` (`report.csv`, `Node.js`), or when its extension is a top-level domain too (`backup.sh`, `news.zip`) or unknown but registered in `file_names` (`capture.bundle`) and the text puts a file there: a path before it (`/etc/app.key`, `./run.sh`), a file verb, file noun or file command just before it (`open`, `run`, `download`, `file`, `cat`, `bash`, `>`, with list words, flags and earlier files in between), a file noun after it, a permission listing, or a table column named file, path, attachment, document or script. A name whose first label is `www` and which has two more labels (`www.bank.sh`) is always a host. A registered file name does not make a bare domain a file: `outside.co` registered in `file_names` is still a domain in `Visit outside.co`.
- **Names in a URL authority or an email address** are always domains, so `https://badsite.txt/` is a domain and `report.csv` in a path is a file name.
- **Usernames and organizations need their own syntax.** `invalid user input` is prose; `invalid user NAME from 192.0.2.5` is a login. `The PLC controls a pump` names no company: `PLC` in capitals is an acronym, and only `Plc` and `plc` are a legal form.

Because a name a writer never typed as an identifier cannot be harvested, every registered organization, person, hostname and username is also searched for inside the text of every other namespace. Organizations and people are matched anywhere; a hostname or username made only of letters (`backup`) is also an everyday word, so it is matched in code blocks and logs only, while one with a digit, hyphen, dot or underscore is matched anywhere. Names shorter than three characters are not searched.

`registry/scenarios.yaml` reserves separate pools for the five exams and for `study`, including Pinecross Library in the study pool. The `fixtures` namespace lists what the fixture exams use (`host-a`, `host-b`, `example.invalid`, the fixture usernames, `10.0.0.0/24` and `10.0.1.0/24`).

### Safety

`apcy lint safety` accepts addresses only in `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24`, `127.0.0.0/8` and the IPv6 documentation prefix `2001:db8::/32`. A dotted-quad that does not parse (`999.1.1.1`, `010.0.0.1`) fails, with or without a port suffix. A network (`192.0.2.0/23`, `0.0.0.0/0`, `192.0.2.0/255.255.254.0`) must lie wholly inside one of those ranges, not merely start inside one. Domains and URL hosts (including a single-label host such as `https://unregistered/`) must equal or lie under `example`, `test`, `invalid`, `localhost`, `example.com`, `example.net` or `example.org`; case and a trailing dot do not matter. Organization names on `registry/real-orgs-denylist.txt` fail wherever they appear in the text, case-insensitively and on word boundaries (a space in a name also matches a hyphen or a line break). The denylist holds at least 200 well-known company, agency and product names; names that are also ordinary course vocabulary (the CIA triad, slack space, threat intel, a target shell) are listed in a longer form or left out. Add names freely. A name that is a common word in course vocabulary (`meta`, `oracle`) stays on the list; the phrases in `registry/course-phrases.txt` (`HTML meta tag`, `padding oracle`) are blanked out of the text before the list is applied, so those phrases pass while `Oracle` on its own, or next to a padding oracle, still fails.

### Style

`apcy lint style` fails on:

- `all of the above` or `none of the above` in an option, however the runs are split;
- a word from `registry/absolute-words.txt` in an option's rendered text (whole words, hyphens separate words; fixtures are included);
- a key that is the unique longest option in more than 30% of one exam's items or one topic drill unit's items (counted separately per exam or drill unit),
- a production word from `registry/production-words.txt` in an explanation's rendered text;
- in any string of an item, stimulus, FRQ or manifest: U+FFFD, private-use characters (including planes 15 and 16), C0 and C1 control characters other than newline, carriage return and tab, noncharacters, and mojibake (UTF-8 text decoded as Windows-1252 or Latin-1, such as `Ã©` or `â€™`). Mojibake is also read on the rendered text, so a sequence split across inline runs (`["Ã", {"em": "©"}]`) fails.

It warns, without failing, when an item's longest option has more than 1.8 times the visible characters of its shortest. Visible length is the rendered text with whitespace collapsed and nothing inserted between inline runs or blocks.

### Config files

| File | Holds |
|---|---|
| `registry/real-orgs-denylist.txt` | real organization, agency and product names for the safety gate |
| `registry/absolute-words.txt` | absolute words for the style gate |
| `registry/production-words.txt` | production words for the style gate |
| `registry/file-extensions.txt` | extensions that make a bare dotted word a file name |
| `registry/tld-extensions.txt` | the extensions above that are also real top-level domains; such a word is a file name only in file context |
| `registry/course-phrases.txt` | course vocabulary containing a denylisted word, blanked out before the denylist is applied |

One entry per line; blank lines and `#` comments are ignored; a missing file fails the gate.

## Versioned exam plans

The `versioned-plan.schema.json` contract uses `schema_version: 2` and identifies content by
`program`, `edition`, and `form`. The `profile` field selects a versioned policy record with
a `subjects` taxonomy for each item's `subject`, choice `option_count`,
`max_form_items`, permitted `policies`, and one scoring mode from `cyber-70-30`, `raw-tallies`, and `weighted-rubric`.
A profile may also list `domains` (#373), each with an `id`, a descriptive `label` and its `skills`, each skill with an
`id` and a `label`. Domain IDs are unique, and so are skill IDs across all domains; the compiler reports a repeat as
`profile.invalid` and the app's profile generator refuses it. `sat/1` lists the eight domains and thirty skills of
`specs/sat/blueprint.md` under their descriptive names.

A plan's slots are `module`, `break`, or `route` records. Breaks set `skippable` to true. A route
immediately follows its source and names its `lower` and `upper` modules. Its versioned
`min-correct` `rule` specifies a positive `threshold` bounded by the source's scored items.
Items marked `pretest` are excluded. The alternatives must match in item count, time, and
`tools`. Each entry in `modules` specifies minutes, directions, `review` scope, earlier fixed
modules in `includes`, and tools. The `calculator` `mode` is `off`, `scientific`, `graphing`,
or `switchable`. Its `onEnter` policy is `keep` or `clear`. The `reference` policy is a boolean.

Item kinds are `choice`, `numeric`, `typed`, and `paper`. The optional `response` field
describes text, structured, or paper input. Stems may contain paragraph text, inline or display
`tex`, tables, and flow diagrams with alternative text. Diagram `data` has `nodes` with an ID
and a `label`, and `edges` with `from` and `to` node IDs. A stem, a passage or a written part's stem may also hold a
figure (ADR 0008, #448), described below. Authoring files under `keys/` map
item IDs to answer records. These records can carry a key, a `rationale`, and scoring points
and `criteria`. Scored choice and numeric items require keys.
Typed and paper rubrics may carry scoring criteria and rationales.

Calculus BC answer records can carry `feedback` inside `scoring`, with `version` set to 1 and `parts` in prompt
order. Each part holds its `part` letter, `unit` (1–10), `skill_groups` and `criteria`. Each feedback
criterion names the scoring criterion by `id` in rubric order, gives its `skill_group`, and carries
`examples` with one `earning` and one `not_earning` record. Both hold a `response` and a `verdict`
with the reason for the judgment. The part's skill groups are its criteria's distinct groups in
first-occurrence order. `apcy validate` accepts the plan source directory or its `plan.json` and runs
the compiler checks, including alignment with the written parts, criterion coverage and points, and
the notation in example responses and verdicts. The loader checks the feedback when it loads answers.
Scoring records without feedback still load. The rationale supplies the worked answer. Student
question assets and print documents omit the feedback. The results count each tagged criterion once
in its unit table and once in its skill group table.

An item may carry a `passage` (#373): a non-empty list of blocks in the stem's grammar, shown beside the question
rather than above it. The compiler and loader check its formulas, diagrams and figures as they check the stem's, with paths under
`passage`. A paired text is one passage whose paragraphs are labelled `Text 1` and `Text 2`. An item may also carry a
`domain` and a `skill`, IDs from its profile's `domains`. An unknown domain is `profile.domain`; a skill without the
item's domain, or one its domain does not list, is `profile.skill`. Both are optional: an item without them is
unclassified, not invalid. The manifest's item summaries carry `domain` and `skill` beside `id`, `kind`, `pretest` and
`subject`, and `passage: true` on an item with a passage (its blocks stay in the question asset), so restore and import
can check a passage highlight (ADR 0007) before any question loads. The loader refuses a question file whose items
disagree with them.

A `paper` item may be written in parts (ADR 0006, #360). Its `parts` list holds 1 to 26 records with a `part` letter
and a `stem` of blocks. The letters run `a`, `b`, `c` and on, in order. Only `paper` items have parts. Any other use,
or a letter out of sequence, fails as `item.parts`. A part's stem is checked like the item's stem. The manifest's
item summary lists the letters as `parts`, and the loader requires the question asset's parts to match. Two `paper`
items of one module cannot share a display number, which heads their booklet pages. Such a pair fails as
`item.number`. Different modules may repeat a number. The response of
an item in parts is the list of letters marked complete, once each and in the item's order. It counts as answered when
every part is marked. An item without parts keeps its completion flag. Notes stay in an item's `annotations`, apart
from its response. Digital scratchwork is deferred.

A figure block is `{type: "figure", src, sha256, alt, long_description, caption?}` and nothing else, in the plan
source and the compiled questions asset alike (ADR 0008). `src` is `figures/<name>.svg` with a lower-case name of
letters, digits, `.`, `_` and `-`, relative to the plan directory; `sha256` is the digest of the file's raw bytes.
`alt` (1 to 300 characters), `long_description` (1 to 4000, paragraphs split at line breaks) and the optional
`caption` (1 to 200) are plain text: a math delimiter, a blank paragraph, a control character or a line break in `alt`
or `caption` fails as `figure.text`. Figures may stand in item stems, passages and written-part stems, never in options,
directions, rationales or worked answers. `apcy compile-plan` reads each file once through `tools/apcy/svg_safe.py`:
a regular file reached by no symbolic link, strict UTF-8, at most 256 KiB, whose digest matches (checked before the
content is judged), holding one SVG of a closed subset. Its root has unitless `width` and `height` of at most 4096
and `viewBox` `0 0 width height`; only the listed shape, text, group, `clipPath` and `pattern` elements and
attributes occur; paint is `none`, a grey hex colour or `url(#id)` naming a local `pattern`, and `clip-path` names a
local `clipPath`; `font-family` is a generic family. Geometry is well formed: path data in SVG 1.1's grammar, each
transform function with its own count of arguments, no negative `width`, `height`, `r`, `rx` or `ry`, `points` in
pairs and every number finite. A DTD, entity, processing instruction, comment, style, script, link, image or any
other URL is refused.
Failures are `figure.missing`, `figure.digest`, `figure.unsafe`, `figure.size` and `figure.text`, each naming the
item, the block and the reason. The checked bytes are copied to `figures/` in the output, and the manifest's
optional `figures` map lists them, sorted, as `{src: sha256}` under `manifest_hash`. A plan without figures has
neither the map nor the directory, so its package is unchanged. The app draws a figure as an image of
`<catalogue directory>/<src>` only when the inventory lists it by the block's digest, at its own width capped at the
column and never shrunk below 15rem (a smaller drawing keeps its own size), with its long description in a
disclosure, and refuses a question asset that names a figure the inventory does not hold (`figure.inventory`).
The build's plan catalogue checks every figure file against the inventory, and `apcy render` prints the same bytes.

Every string in a versioned package, including plan text, metadata, and answer records, must be
well-formed Unicode and encode as UTF-8. Unpaired UTF-16 surrogates are invalid whether they
arrive as JSON escapes or in an in-memory record; validation reports their field location.

`apcy compile-plan SOURCE -o OUTPUT` validates the complete package before it stages output.
It emits `plan.js`, `questions/<module>.js`, `answers/<module>.js`, and
`route-keys/<source>.js` as classic scripts registered under `APCY_DATA`. The manifest's `plan` carries
module and item metadata. Questions carry the full prompts, answers carry the answer records,
and `route-keys` carry the source's scored keys and rule. The SAT profile's `route_rules`
maps each first-module ID to its local practice rule. Its `route_scorable` pins 25 scored
Reading and Writing items and 20 scored Math items in their respective first modules.
The compiler and loader check both the rules and the scorable counts. A numeric `key` is an exact
value, or a list of the values a question accepts: a plain integer, decimal or fraction such as `12`,
`.5`, `-12.34` or `2/3`, no spaces or signs other than a leading minus, a nonzero denominator and a
magnitude below 100000, so that the value can be typed in the field. Any other key fails as
`keys.mismatch`. The author stores the exact value, never its rounded forms.

Routing and results share one response grader (#372, `app/src/contracts/numeric-entry.ts`), which
follows `specs/sat/responses-and-scoring.md`. The response is kept exactly as typed and graded
without trimming. An entry may have up to 5 characters, or 6 when it starts with a minus sign, and
the decimal point, slash and minus count. Whole numbers, decimals and fractions are accepted.
Spaces of any kind, mixed numbers, commas, percent signs, other symbols, a misplaced minus, a lone
minus, an unfinished entry such as `3/` or `5.`, a zero denominator and an overlong entry are
invalid; an invalid entry is not correct. A whitespace-only response is blank. The grader uses exact
integer arithmetic; there is no floating-point tolerance and no expression evaluation. The route
rule stays `min-correct` v1.

A numeric item accepts any value equal to one of its keys, in any form that fits. `2/4`, `0.50`
and `.5` all match `1/2`, since leading and trailing zeros never change an exact value. A prompt
cannot ask for one representation, such as a decimal rather than a fraction; such prompts are not
supported, because the grader accepts every equal form.

A key may also accept approximations. The precision comes from the exact key, never from the entry:

- If the key's exact decimal fits in 5 characters in any written form, only exact values are
  accepted. Its shortest form leaves out trailing zeros and the single zero before the point of a
  value below one, so `.4375` fits and `0.437` is not accepted for it. A sign does not count,
  since a negative entry has 6 characters.
- Otherwise each written form the key's whole part (cut off toward zero) allows has its own count
  of places p, the places that fit after the whole part and the point. A value below one has two
  forms, because the zero before the point is one of the digits that fit: without the zero, p is 4
  (`.6666`, `.6667` for `2/3`), and with it, p is 3 (`0.666`, `0.667`). With one whole digit p is 3,
  and it falls to 0 once a point and a digit no longer fit, so `1234` and `1235` are accepted for
  `1234.56`. For each form, the key's value cut off toward zero and its value rounded half away
  from zero at that form's p are accepted. For a negative key, cutting off is toward zero: `-.7142`,
  `-.7143`, `-0.714` for `-5/7`.
- An approximation is accepted as a value, but only in its own form. A decimal below one written
  without its zero must equal the approximation of that form, and one written with a zero (or
  padding zeros) must equal the approximation of that form. Every other entry is checked against
  every form: a whole number, a fraction, or a decimal with a nonzero whole part. Trailing zeros
  may be dropped. `.666` is not accepted for `2/3`: it is written without the zero, and that form
  allows 4 places.
- When rounding carries into the whole part, the rounded value keeps its value. `9.99996` rounded at
  3 places is `10.000`, entered as `10.00`. `10` is accepted for `9.99996` because it equals
  round(v, 3) = `10.000` with its trailing zeros dropped, and so are `10.0` and `20/2`. No value cut
  off or rounded at fewer places than its form allows is accepted. So `1000` is not accepted for
  `999.51` (p is 1, which gives `999.5`), and `10.00` is not accepted for `9.996`, whose exact
  decimal fits.
- Zero has no sign: `-0` and `0` are equal. For key `0.0001` the exact decimal `.0001` fits, so
  only it is accepted, and `0.000` and `-0.000` are not. A key such as `-0.00004` fits in neither
  form and cuts off and rounds to zero in both, so any form of zero is accepted, with or without a
  minus sign.

Each v2 attempt records the numeric grader it was created under as `state.numericGrader`, which
never changes. A new attempt has `2`, the shared grader. ADR 0003 makes a route decision durable,
and an attempt saved before #372 may hold one counted by routing v1. So an attempt without
`numericGrader` keeps v1's comparison for life: the response trimmed with ECMAScript `trim()`
and compared as text with the listed key forms (`app/src/engine/legacy-numeric.ts`). It uses that
comparison in any route it still has to commit and in its results, which therefore count what its
route counted. Snapshots accept `numericGrader` as absent, `1` or `2`, and a save that would change
it is refused. Neither the package hash nor the route rule version changes.

The semantic `plan_hash` is SHA-256 over the existing canonical JSON representation of the plan
metadata, resolved profile, and all asset payloads. The manifest carries per-asset digests in `asset_hashes` and a
separate `manifest_hash` over its body. The app loader takes both digests from its catalogue entry
and validates metadata at open and each requested asset as it loads. Opening a package requests
only `plan.js`. Engine callers select which module to open and when to request route keys and
answers. The v1 compiler and legacy hash recipe remain unchanged.

A catalogue row may also carry `program`, `program_title`, `edition`, `edition_title` and `number`
(#341). A row without them reads as program `cyber`, edition `1`, and an `exam-N` id keeps N as its
number, so the five legacy forms keep their order and names. Two rows may share a number only in
different programs or editions; the app refuses the catalogue otherwise. Home chooses program, then
edition, then form, and names a form with its program wherever the catalogue holds more than one.
The app reads every form through a subject view (`app/src/content/subject.ts`): the legacy lens for
v1 packages, the plan and resolved profile for v2. Its parts, tools, review grid, directions and score
breakdown come from that view, never from fixed Cybersecurity counts. A v2 item's display number comes from
its loaded question asset, as authored; items are told apart by their semantic ids. A score provider refuses
a result map that lacks an item on the path, and a profile scoring with no plan provider yet (`cyber-70-30`)
is reported as unsupported rather than drawn as another method's counts. A plan sitting (#339) is sat through these
components (#435): the frame, the navigator and review card, the tool panel and the response components, with review,
movement by item id and read-only access from #339's `modulePolicy`. "Question N of M" counts the section's own items;
a read-only included prompt is named by its own section ("Earlier prompt 1 from Section 3"). Its intro, break,
unscheduled break, routing and loading, load error with Retry, leave and resume, and finished pages are drawn from the
subject view, and its stems, choices and directions through the #342 renderer. The session keeps the timer's Hide state
and the five-minute notice for the open section in memory only. Each prompt and the review page open at the top of the
content band; a redraw of the same one, such as a timer tick, keeps the scroll. While a section runs in the frame, F6 and Shift+F6 (or
Control + comma, then `]` or `[`) move focus through its regions as in a legacy sitting (#481): the header, the
content band, the reference sheet and then the calculator where open, and the footer, or the annotation sheet that
covers it, wrapping at either end. They act from a typing field without typing or taking any other key, do nothing
behind a modal dialog, and are not bound on an intro, a break, the unscheduled break, the results, or once a timed
section's clock reaches 0 while a failed save waits for Retry. A control that a floating calculator lies over whole,
or all but a sliver thinner than its ring, is passed over. Below the 960 × 540 floor, where the frame scrolls, a band
whose part in the window lies all under the panel is scrolled on to the nearest part the panel leaves, from the band's
own edge, so its ring shows, on arrival and again whenever the window changes size. The calculator and the reference sheet end, as the content band does, at the top of an
open annotation sheet. A floating calculator keeps the size the student chose, and one moved from the dock the dock's
height, the band's whole height: a band shortened for a while (the annotation sheet, the five-minute notice) or a
smaller window only draws it smaller, and only a resize along that axis changes it. A panel too short for its bar, its
workspace and its grip scrolls, so each stays in reach by wheel or touch as well as by keyboard: scrolling past either
end of the workspace goes on in the panel, and stops there, never moving the page behind it. A section's intro, the scheduled break
and the unscheduled break offer Export and Leave Attempt after their own Start, Skip Break or Resume Testing, which
stay first; a section still loading or being routed offers Export only. Leave Attempt from the frame or the
unscheduled break asks first, worded by the attempt's own clock policy as saved with it: a timed clock that keeps
running, one that stops until Resume (`clockOnExit: 'freezes'`, as an imported attempt may carry), or an untimed
section. While a save is failing, every way out (Leave Attempt, and Back to Home from the results) waits for Retry,
and Export stays offered, so no accepted edit or judgment is closed unsaved. The sitting's warnings stack in one
column, each in full view with its action. Where the plan store keeps attempts in this window only, the left page and
Home's card say so and point to Export, never to this device. Home opens one form at a time: while a legacy form's
questions load, no other launch is offered, and a plan launch supersedes a load still outstanding. A plan's request
to focus its Choose or Resume on return Home is used once. A plan sitting highlights and notes through the
legacy annotate tool, as ADR 0007 (#452) records. Annotate is in the frame's header, as in a legacy sitting; the
More menu has no annotate row, and a plan sitting has no command shortcuts. A stem (its tables and diagram labels
included), a passage and each choice can be annotated; directions, explanations, rubrics and worked answers cannot.
With nothing selected, Annotate offers each block in view as a whole, so the keyboard alone can highlight. A
highlight never changes an answer, a strike or a mark. A prompt included to read, and a stem in the results, paint
their saved highlights with no stops and open none. Save waits for the session to accept the edit; a refused edit
keeps the sheet open with Retry, and Export waits for edits still pending. The
development build's plan lab (`dist/gallery-plan.html`, never in a release) still draws the v2 fixtures through the
same components.

A finished plan sitting shows its results through the same summary and score provider (#361). Its rubric criteria
and worked answers are drawn through the #342 renderer, so their formulas read as MathML (ADR 0005). A worked answer
keeps its authored line breaks and indentation. The student's own response stays plain text. For
`weighted-rubric`, a written question's rubric is the `scoring.criteria` of its answers record: its points must add up to
`scoring.points`, or the question reads as having no rubric and is left out of every total, never counted as zero. Each
criterion is judged Earned (all of its points), Not earned or, until judged, Unjudged, and an unjudged criterion is not
zero. The `judge` command saves a judgment as `state.decisions[<item id>][<criterion id>]` (1 or 0) in the attempt's
snapshot, so it travels with restore, export and import and belongs to that attempt alone. A snapshot validates
decisions only for a finished sitting, only on written non-pretest items and only as 0 or 1; the criterion ids are
checked against the answers when results open, and results that contradict their answers are refused rather than read
around. A snapshot saved before judgments existed has no `decisions` and reads as nothing judged.

The `calculus-ab/1` profile requires `calculus_strand_scope` set to `ab`. Each item must name a `strand` with
that scope in the [shared strand index](../blueprints/calculus-bc/strands.yaml). Written feedback may refer
to several units, all in AB scope. The compiler and the app reject out-of-scope feedback. The AB and BC
program identifiers must match their respective profiles and remain distinct when importing saved work.
The [AB profile guide](drafting/calculus-ab-profile.md) covers the synthetic fixture and its release boundary.

The `calculus-bc/1` and `calculus-ab/1` profiles use the same practice composite of `50 × keyed correct / keyed total + 50 × rubric points earned / rubric points
possible`, as a percentage. Print tallies show the pooled keyed and rubric totals separately, with each denominator
derived from the included scored items; they do not combine unlike raw counts into one total. It is worked out from exact
integer counts, rounded only for display to the nearest tenth (ties up), withheld until every criterion of every written
question is judged, labelled a local practice estimate and never converted to a 1–5 score. A question's own points show
as soon as its criteria are all judged. Feedback by subject uses each item's `subject`, because a v2 item carries no
unit; a `raw-tallies` breakdown adds its `domain` and `skill`, below.

A timed SAT sitting (#373) runs each module on its own clock: 32 minutes for each Reading and Writing module and 35 for
each Math module under standard timing, as the plan sets them, and an ended or expired module locks. Moving, review
and Mark for Review stay inside the open module. The ten-minute break between the sections can be skipped. Math's
calculator and reference sheet are offered only where the module's `tools` allow them, so a Reading and Writing
module has neither. A prompt with a `passage` is drawn as two panes: the passage on the left, the question on the
right, each scrolling on its own, with the DEC-39 divider: Left and Right move it five points between 30% and 70%,
Home and End reach those limits and Enter restores equal halves. Its position is kept in memory for the open section only and is never saved. A choice prompt's bar has the
Option Eliminator: the mode is kept for the sitting window only, while the eliminated options are saved with the
item's response as before. Annotate stays deferred to #452.

A plan sitting mounts the shipped calculator (#350, ADR 0004 section 5) wherever the open part's `tools.calculator`
mode is not `off`. A part that is `off`, and every legacy sitting, draws no Calculator. The calculator's state is the
attempt's `tools.calculator`: each change is a `calculator` edit, and it is saved, exported, imported and resumed with
the responses and never shared between attempts. Entering a part that offers a calculator applies its `onEnter` rule
first: a `clear` part starts empty, and a `keep` part continues from the one before. A part that is `off` leaves the
saved state untouched whatever its `onEnter` says, so the next part that offers a calculator keeps or clears it by its
own rule. The panel stays open from prompt to prompt and closes with its part. Expiry, a confirmed finish, a pause or
leaving closes it at once and stops its work, so later keys reach nothing. It opens docked at the right of the content
band, which narrows by its width. Dragging it, or the arrow keys on its Move and Resize handles (Shift for larger
steps), make it float over the band, always wholly inside it, even as the window or the five-minute notice changes the
band's size. Dock returns it to the right. Escape and Close return focus to the Calculator button. Where the panel
sits and whether it is open belong to the window, never to the attempt. The panel has no modes (#719): under
`scientific` it has no graph, and under `graphing` and `switchable` it is the same calculator, which draws a row in x.
`mode` stays in the saved state and is carried as it was.

A plan sitting offers the reference sheet (#377, ADR 0003 section 5) wherever the open part's `tools.reference` is
true, and nowhere else: a Reading and Writing module, a break and every legacy sitting draw no Reference control. The
sheet opens as a non-modal panel docked at the left of the content band, with focus on the sheet, which scrolls; the
band narrows by its width. Below 1280 px (the 960 px floor plus the sheet) an open sheet floats a docked calculator at
the band's right, without Dock, and a floating calculator is kept beside the sheet, never over it. Expiry and a
confirmed finish withdraw the sheet with the calculator. After expiry it stays withdrawn while a failed save waits for
Retry; a confirmed finish whose save fails does not take effect, and the part's Reference and Calculator buttons come
back with Retry in view. The sheet stays open from prompt to prompt and closes when its part ends, at a break, a pause
or leaving; whether it is open belongs to the window, never to the attempt. Escape and Close return focus to the
Reference button. The sheet's content and figures are the app's own and contain no exam brand; its figures pass the
ADR 0008 figure subset.

Each new v2 attempt records `state.times` (#373): for each timed module it locks, `{ used, endedBy }`. `used` is the
time the module took in whole milliseconds: its allowed time under the attempt's timing less what was left on its clock
when the student ended it (`endedBy: 'student'`), or all of it when its time ran out (`endedBy: 'timeUp'`). A clock
that stopped while the student was away is not counted. An untimed module records nothing. A snapshot accepts
`times` as absent, or as a record whose keys are locked timed modules, each with exactly those two members, `used`
a whole number from 0 to the module's allowed time and equal to it for `timeUp`. A save that would change a recorded
time, or add or remove `times`, is refused. An attempt saved before #373 has no `times`, records none for life and
shows its times as not recorded. Neither the package hash nor the plan changes.

A finished `raw-tallies` sitting shows raw diagnostics only. Its summary counts the modules the student sat, on the
path its routes chose; the alternative a route did not choose is not part of any count. Each module's card gives
correct, incorrect and omitted counts of its keyed questions and the number of unscored pretest questions. A routed
module's card names the branch and the source module, and a source module's card gives its route's count against the
local threshold. The time each module used, and whether its time ran out, comes from `state.times`. A table by domain
and skill, in the profile's order and under its descriptive names, counts the keyed questions sat; an item with no
domain goes to "Unclassified: no domain given" and one with a domain but no skill to that domain's "Unclassified: no
skill given" row, never to a failure. The table by subject follows. A Question review tab lists each question of the
modules sat, by module, with its outcome, category, the student's answer and the key, and opens its passage, stem,
options and worked explanation, the passage and stem painting the student's saved highlights to read (ADR 0007); a
pretest question is marked unscored and shows no key. A numeric question is worded by
the attempt's own grader, so the review never disagrees with its outcome: under the shared grader the key names each
distinct accepted value once, in a spelling the field accepts (the first listed form that fits, else the value's
shortest exact decimal or its fraction in lowest terms, so a key listed as 0.4375 is named .4375), and, for a value
whose decimal does not fit, the cut-off and rounded forms the grader also accepts (any that no entry can hold is left
out); under routing v1 it names the listed forms only and says that spaces around the answer are ignored. The answer
shows what the grader read, each white-space character drawn as a mark and read as "space": as typed under the shared
grader, and trimmed under routing v1, which ignored the spaces around it. An entry the shared grader refuses says why in
the response field's own words. The results never show a
scaled, estimated or official score. They say why: a scaled score depends on how each question performed across many
test takers and on how the modules were assembled, and a count of correct answers carries neither, so no score can be
inferred from the counts. The local routing threshold is a practice rule, not an official cut. The counts of
`exams/fixtures/fx-sat-routing` for every routing path are worked by hand in
`app/e2e/fixtures/sat-routing-results.json`, and the unit and browser tests compare the results with that file.

`app/scripts/gen.mjs` generates one named constant per profile, the full development profile map, and
`profiles.development.json`, the ids outside the explicit release allowlist (`cyber/1` and `calculus-bc/1`).
The release build defines `__APCY_RELEASE__` while bundling and retains only the allowlisted map. The checker
loads the generated development-only id list and matches literal `id:"…"` definitions as esbuild emits them.
Profile ids supplied by variables are not detected, and an unrelated object literal with a matching `id` is a
known false positive; plain comparisons against an id remain valid. The check applies regardless of profile name.
Vitest leaves the flag undefined and development builds define it as false, retaining the full map for fixture plans
and labs.

The build generates `exams/catalog.js` (`app/scripts/plan-catalogue.mjs`). Beside the legacy catalogue it registers
`APCY_DATA.planCatalogue`, a list of entries with `id`, `title`, `directory`, `hash`,
and `manifestHash`, and optionally `profile`, `sections`, `program_title`, `edition_title` and `number`. Use the tuple
identity for `id`, an app-relative directory under `exams/`, `plan_hash` for `hash`, and `manifest_hash` for
`manifestHash`. The display names come from the build's display input for its plans, which `planDisplay` checks: each
program's `title` and its editions' titles by edition id, and a form's `number`; a blank title, a number that is not a
whole number from 1, or two listed forms of one program and edition with the same number fail the build. Home names
what the input leaves out by its fallback: the program or edition id, and the form's own plan title where it has no
number. The development fixtures' input (`app/e2e/fixtures/plans/catalogue.json`) titles every program and edition and
numbers no fixture, so each fixture is listed by its plan title. A development build installs and lists the
compiled fixture plans; a release lists only plans whose profile is release-allowlisted, reports each one it leaves
out, and with no plan to list writes the legacy file byte for byte, with no `planCatalogue`. The app also drops an entry
whose profile the build does not carry. Home lists each plan as a card after the legacy forms of its program and edition
(a new program or edition goes last). Choose opens the plan's setup (timing, and whether a section may end early), and
each saved attempt has its own Resume control on the card. Each sitting has a v2 snapshot
under `apcy:v2:attempt:<id>` with its exact tuple identity and plan hash. A pending route's
lock and responses are saved in that snapshot before the route keys load. The decision is
saved there before opening branch questions. A pending route can finish from its immutable
source responses after reload. A saved decision is reused without evaluation. The SAT decision
contains only the branch, versioned rule, and correct and scorable counts. Restore and
import check that the correct count cannot exceed the number of answered scorable source
items, without loading the keys. Claims and saves share a cross-window lock,
using IndexedDB transactions on browsers without Web Locks. The saved record carries
its creation order for Resume numbering. During unload, the current owner can also
save its clock high-water mark under `apcy:v2:clock:<id>:<owner>` so the next claim can
reconcile it even if the page closes before the full snapshot write completes.
Version 2 `apcy-attempt` JSON files contain
the snapshot and the same identity and hash. Import requires an unused attempt ID and
the exact installed form. Home checks a chosen file's size before reading it: a file over the 2 MiB limit is refused
unread, except that its first 64 bytes are read to tell a legacy (version 1) file, which has no limit and is imported
as before, from any other. A file within the limit is read once and imported by the store its version names.
V2 snapshots allow at most 24 levels below the root and 60,000 JSON values, including
array entries and object member values. Strings and object keys are capped at 64,000
UTF-16 code units each. Numeric responses use the same limit and typed responses
allow 20,000 UTF-16 code units. The limits include opaque calculator data and
annotations. Imports and edits reserve room within the value and 2 MiB portable file
budgets for the remaining plan's item records, locks, route decisions, recorded times (#373), and phase
and clock metadata.
An item's `annotations` holds its highlights and notes (ADR 0007): `{ v: 1, scopes: { [surface]: Annotation[] } }`,
with surfaces `stem`, `passage` (only on an item with a passage) and `choice:<letter>` (only on a choice item, for the
profile's letters). An `Annotation` is `{ anchor: { startBlock, endBlock, start, end }, style: { colour, underline },
note, order }`, with half-open UTF-16 offsets into the surface's package text, a choice's blocks always `"0"`, colour
`yellow`, `blue` or `pink`, and `order` a positive integer unique across the attempt. An attempt holds at most 400
records and a note at most 250 UTF-16 code units. Only the session's `annotate` command writes them, for the open,
writable item. At restore and import, if any item's payload is not valid version 1 or the payloads together break
these limits, every item's `annotations` is removed and the sitting shows a notice (`annotationsReset`); answers,
marks and strikes are kept. Highlights are bound to `plan_hash` and never re-anchored, and an anchor that does not
resolve paints nothing.
The legacy snapshots, storage keys and exports stay at v1.

### Calculator paired data

With graphing enabled, `tools.calculator.tables` can include a tagged
`{kind: "paired-data", rows: [[x, y], …], model, prediction}` entry after its
first slot, which holds the function-value table or null. Each `x`, `y` and
`prediction` is raw text. The model is `linear`, `quadratic` or `exponential`.
Persist source data and recompute the scatterplot, fit and prediction when
restoring. Fitting never changes answer data.

Linear and quadratic coefficients minimise squared residuals in `y`. Linear
reports Pearson `r` and `r²`, and quadratic reports original-scale `R²`.
Exponential minimises squared residuals in `ln(y)` by a log-linear fit, requires
positive y, and reports that fit's `r²`. Predictions evaluate the model at the
entered x. An empty pair is ignored. Partial or malformed rows produce diagnostics
with row and column, and nonpositive exponential responses identify their rows.
Repeated x values count as observations. Too few distinct x values or a singular
fit produce a diagnostic and no fit result. Display and numerical conventions
are specified in [ADR 0004](decisions/0004-offline-calculator.md#8-paired-data-fitting-375).


## Trainer content

The Trainer's content has its own schemas, apart from exam records. `schemas/trainer-samples/` holds one file of valid and invalid samples per schema, and `tests/trainer/test_schemas.py` and `app/src/content/trainer-contracts.test.ts` hold Python and the app to the same verdicts.

| Schema | Describes |
|---|---|
| `trainer-skills.schema.json` | `trainer/skills.json`, generated by `apcy trainer skills generate` |
| `trainer-item.schema.json` | a skill's hand-written `items.yaml` |
| `trainer-sheet.schema.json` | a skill's focus sheet, `sheet.yaml` |
| `trainer-pack.schema.json` | a compiled pack, which holds one skill's items and sheet, or a dropped one |
| `trainer-index.schema.json` | the compiled index the app loads at start |
| `trainer-report.schema.json` | a device's `reports/<device>.json` in the sync folder |

[Writing a question pack](trainer-packs.md) covers a dropped pack, which the app checks by itself, and `apcy trainer brief` and `pack`.

A report has `format` (1), `content_version` and three parts, and no field for typed text:

| Part | Fields |
|---|---|
| `goals` | `programs` (each with `on` and `exam`, a date or null), `minutes`, `stars` |
| `skills` | each answered skill: `skill`, `n` (answers), `strength` (0 to 1), `band`, `misses`, `last` (epoch milliseconds) |
| `missed` | at most 50, newest first: `item`, `rev`, `skill`, `t`, `trap` (the trap id of the wrong answer given, or null) |

A skill has `id`, `program`, `group`, `group_title`, `title`, `order` (across its program) and `source` (its id in the framework, strand list or profile).

A file of items has `schema_version`, `skill` and `items`. A compiled item carries `skill` itself. Each item has:

| Field | Meaning |
|---|---|
| `id`, `rev` | permanent id, and a number that rises when what the learner reads or the key changes |
| `difficulty`, `est_seconds`, `tags` | level, expected time, and `lo` and `code` (both required for Cybersecurity) |
| `passage`, `stem`, `explanation` | blocks. A `cy-` skill uses `blocks.schema.json`, a `bc-` or `sat-` skill the blocks of `versioned-plan.schema.json` |
| `answer` | `kind` `choice`, `numeric` or `short`, described below |
| `origin` | `authored` with its `author`, or `drill` with the drill id in `from` |
| `check` | `blind`, or `machine` with its `hook` |

| `answer.kind` | Fields |
|---|---|
| `choice` | `order` (`shuffle` or `fixed`) and four `options`, each with `id`, `correct`, `content`, `feedback` and an optional `trap` |
| `numeric` | `accept`, `tolerance`, `entry` (`plain`, at most 16 characters, or `sat`), `unit` and `near` |
| `short` | `accept`, `normalize` (`exact`, `case` or `space`), `format`, `keyboard` and `near` |

`near` lists wrong values that get their own `feedback`. A `trap` names a trap on the skill's sheet. Feedback never names an option by letter, and option content never says all or none of the above. A letter that the passage, the stem or an option uses as a name is free; a lone B, C or D is otherwise refused.

A sheet has `skill`, `rev`, `title`, `minutes`, `key_idea`, `worked` (each with `prompt`, `steps` of `do` and `why`, and `answer`), `traps` (`id`, `wrong`, `right`), `checks` (hand-written items of the skill) and `see_also` (skills). It may also have `more`, a list of further worked examples with the same three fields and a `level` each: `easy`, `medium` or `hard`.

A figure's `src` is `figures/<name>.svg` in authored files and `figures/<skill>/<name>.svg` in a compiled pack. Every figure carries the drawing's `sha256`.

A pack has `format`, `id`, `items` and `sheets`. The index has:

| Field | Meaning |
|---|---|
| `format`, `content_version` | 1, and a prefix of the hash of all pack hashes |
| `skills` | every skill |
| `packs` | `id`, `program`, `file`, `hash` and `skills` of each pack |
| `pools` | by skill, entries with `id`, `rev`, `d` and `s` (seconds). With `n`, the `id` is a template prefix for the variants `-001` to `n` |
| `sheets` | `skill`, `rev`, `title` and `minutes` |
| `voids` | `id` and `revs` of withdrawn items whose earlier answers stop counting |

`trainer/withdrawn.yaml` lists withdrawn items under `withdrawn`, each with `id`, `revs`, `reason` and `void`.

Each skill directory also holds two records with two different hashes:

| File | Its `hash` covers | It changes when |
|---|---|---|
| `lock.json`, written by `apcy trainer lock` | everything the learner reads: passage, stem, answer with its feedback, explanation | any of those is edited; a shipped id then needs a higher `rev` |
| `review.yaml`, written by `apcy trainer record-solve` | what a solver is asked and the key: passage, stem, the options with which is correct, or the accepted answers with tolerance, entry rule, unit, normalization and format | the question or the key is edited; a new blind solve is then needed |

An id is shipped once it is in `lock.json` on the main branch. The solve sheet prints 12 digits of a third hash, of the question without its key, so that it cannot be used to test a guess. A review row is never replaced, and every solver, author and ruler name holds exactly one of the model lines `sonnet`, `opus`, `haiku`, `fable`, `astra`, `sol` and `luna`.

### Template variants

The variants of the templates in `tools/apcy/trainer/templates/` join their skill as items `<skill>-t<k><e|m|h>-<001..040>`, with `rev` the template's `VERSION`. A level has 40 variants, or as many as the template declares, never more. `check` reads the safety, registry, broken-text, answer, option-letter and style rules over every variant, and compares every variant with the mocks but with no other Trainer item. A template with a failing variant gives none: `check` names the fault, and `lock` refuses the skill.

A template's solver returns the value of the answer or, for choices, a list of option ids. Options in words, which are those that are not a number, a formula, an equation or plain arithmetic, are each judged by the solver, which returns the ids it finds right; the engine refuses the variant unless exactly one comes back and it is the key. No two options may come to the same value once simple arithmetic is worked out (`2^10`, `2 × 2^9`, `1,024`).

`lock.json` holds `version`, `count` and `digest` of each template under `templates`. Output that changes needs a higher `VERSION`.

`solve-sheet` asks one variant for each level of each template and each question the level asks, told apart by the last paragraph of the stem (or, without one, its last formula) with the numbers blanked. Of those that ask it, the one whose `[id, rev]` has the smallest SHA-256 is taken. Its `review.yaml` row has the shape above, with the variant in `item` and the version in `rev`. A row counts only for that version, so raising `VERSION` asks for new solves. The template names its author in `Template.author`, and the solver must be of another model line.

## Review ledger

`reviews/<exam>/ledger.yaml` records the council's review rounds. `reviews/batch/ledger.yaml` records batch diversity rounds. Both use strict YAML with unique keys. The schemas are `review-ledger.schema.json` and `review-batch-ledger.schema.json`. The [review brief](drafting/review-brief.md) gives the rubric, report format and example entries. Only the exam records feed content hashes. Editing reviews leaves all hashes unchanged.

### Exam ledger

The top-level fields are `exam` (the directory name) and `rounds` in chronological order. Each round records the following fields.

| Field | Meaning |
| --- | --- |
| `stage` | `astra`, `opus` or `fable`, in that order. |
| `reviewer_model`, `date` | Reviewer model id and a `YYYY-MM-DD` date. Dates never decrease down the file. |
| `exam_hash` | The hash of the build reviewed. |
| `scores` | Integers 0 to 100 for quoted keys `"1"` through `"9"` and `overall`. Absent and `null` scores are unset. Zero is a recorded failing score. Overall stays unset while any criterion is unset and otherwise takes the lowest score. |
| `covered_items` | Rows with `id`, `hash` and `full_solve`. The free-response section has id `frq` and uses `frq_hash`. |
| `findings` | Each has an `id` and a `status` of `open`, `fixed`, `disputed` or `withdrawn`. Optional fields are `item`, `criterion` (a quoted digit 1 to 9) and `summary`. |
| `report` | Repository-relative path to an existing report inside the repository. |
| `pages` | Optional copy of the reviewed build's page rows, each with `document`, 1-based `page` and `sha256`. |

Each stage needs approval of the same exam hash and page inventory from the preceding stages before its round. Page rows match by document, page number and digest, in any order. An omitted inventory matches only another omitted inventory. If only the pages change, review presentation again in order from Astra through Opus to Fable. Only the latest round of each stage counts. Approval needs every score at 100, no open or disputed finding and full coverage. Every unresolved finding must reappear with its new status in the next round of its stage. Finding ids stay with their original stage.

A score of 100 for any of criteria 1, 2, 3, 4 or 6 requires a nonempty list of fully solved rows. An incomplete round may record findings and other scores. Coverage accumulates separately for each stage. The latest row for each item counts only if `full_solve` is true and its hash matches the current item. Hashes are exactly 64 lowercase hexadecimal characters. A round naming the current exam hash must match the current item hashes and cannot claim 100 on an item criterion while any question or the FRQ lacks a full solve. When a re-review needs no new solves, include the carried rows at their unchanged hashes.

### Batch ledger

The top-level field is `rounds`. Each round has `stage`, `reviewer_model`, `date`, `exams`, `scores`, `findings` and `report`. List `exam-1` through `exam-5` once each with distinct `exam_hash` values. Each exam needs approval by the same stage at the listed hash by the batch date. The ledger records days, so the gate accepts an approval on that date or one still in effect at the start of that day. Batch stages follow the same order over the same five pairs. Chronology and carried findings follow the exam rules. Batch findings have no criterion. The two scores `diversity` and `overall` are equal or both unset.

### Commands

All commands accept `--root <repository>` (default `.`).

- `apcy council check` runs in `make check`. It validates every ledger, including the batch prerequisites. It checks current coverage from canonical records, falling back to compiled hashes when only a build exists. Historical hashes without their records receive structural and cross-round checks. With no ledgers the gate passes.
- `apcy council status <exam>` prints the current hash, `cleared` and each stage's missing items, whole-exam criteria due, unresolved findings, unset scores and scores below 100. All three stages must approve the current exam to clear it. With no ledger every item is missing.
- `apcy council next <exam>` gives the first unsatisfied stage. Its first round covers the whole exam. Later rounds cover changed or unsolved items, unresolved findings and every criterion below 100 or unset. A changed exam hash also reopens criteria 5, 7 and 9 for the whole exam and criterion 8 for changed pages. A page change alone reopens criterion 8. New or changed text hashes are listed by document and page, with removed pages listed separately. Missing either inventory or lacking an earlier 100 on presentation calls for all pages when criterion 8 is due. Reviewers must also check layout changes that leave text hashes unchanged.
- `apcy council bundle <exam> --stage <stage> [--output <dir>]` writes the booklets, a `sealed/` folder, `bundle.json` and a blank `solve-table.yaml` with one row per current question and the FRQ (`id`, `hash`, `answer`, `full_solve`). Use `next` to identify the rows to solve. Only `section-i.pdf`, `section-ii.pdf` and an available `answer-sheet.pdf` go outside `sealed/`. The sealed files are `answer-key.pdf`, `explanations.pdf`, `scoring-guidelines.pdf` and an available `score-worksheet.pdf`. The default destination is `build/review-bundle/<exam>/<stage>/`. Output must stay under `build/` or outside the repository. The command refuses any nonempty destination, including a previous bundle. For a new round, choose a fresh directory with `--output` to preserve earlier solves and notes. Bundling requires no ledger.

Status, next and bundle read `build/<exam>/hashes.json` from `apcy compile`. They verify the combined hash against its parts and compare the hashes with fresh ones when records exist in `exams/<exam>` or `exams/fixtures/<exam>`.

The renderer writes an independent copy of the compiler's `key.csv` under `build/<exam>/pdf/`. Each row identifies the exam, exam hash and question number. If PDFs or a page inventory exist, the two copies must agree and identify the current build. On a mismatch or missing key, `status` reports `render_error` alongside current item coverage and withholds clearance. Both `next` and `bundle` refuse the obsolete render. Run `apcy render` again after recompiling changed content.

The renderer writes `pdf/pages.json` with a `pages` list after checking the PDFs. Without that inventory, `next` scopes all pages when presentation is due and `bundle` refuses to publish. Bundling checks PDF headers and separates files by name. Reviewers still need to verify the rendered contents.

Study render output directories are renderer-owned, and cleanup may remove hand-placed files.

## Versioned print materials

`apcy render PLAN_DIR -o OUTPUT` uses the validated output of the same compiler
as `apcy compile-plan`. Use a fresh, external proof directory per form and paper
size. `print-plan.json` records the compiler manifest and asset hashes, its `figures` inventory included.
`apcy render PLAN_DIR -o OUTPUT --check` checks existing proofs against the
current canonical inputs.

For all five `sat/1` forms, the renderer includes `math-reference.pdf` when
at least one Math module permits the reference sheet. It is a standalone
one-page student document included in `print-plan.json` inventory and checked
with the other student documents. Distribute it with the Math materials only.
Reading and Writing has no reference sheet. Its fourteen facts are also listed
in `app/src/text/reference.ts` and in `tools/apcy/sat_reference.py` for the
separate solve packet.

Per decision log #336, each module has a student question booklet, an answer
sheet, and a separate worked key and scoring guide. Each of these identifies the
form, module and items by their source IDs. Included earlier prompts are marked
read-only. Paper and typed prompts have ruled response space in the booklet.
For non-adaptive forms each module represents its section or part.

A module with a paper item in written parts also has a response booklet,
`responses-<module>` (ADR 0006). Its cover lists each page's number, heading and
calculator rule. One blank, framed page follows for each part, headed
“Question N (x)” with the item ID and the part's calculator rule, which is the module's mode.
The question booklet prints each part under “Part (x)” and points to those pages
in place of ruled space. The answer sheet names the same pages. The render check refuses
a question booklet, answer sheet or response booklet that prints a key, worked
answer or rubric line of the form. The check compares the authored text before
typesetting, then the text extracted from the PDF. Both sides drop white space and math delimiters.
A line with fewer than 16 characters of content, counted without TeX syntax, is not checked and is left to editorial review.

A figure (ADR 0008) prints in the question booklet only, from the bytes the compile
checked, converted by `rsvg-convert`: 0.75 pt per SVG user unit, at most 0.94 of the
line width and 135 mm high, its aspect kept, centred, with its caption in the same
box. Its alt text and long description are not printed.

In an adaptive form, each routing module and each second-stage module has its own
booklet. After a routing module is completed, use its separate routing page to
check its answers and follow the package's rule for opening the next booklet.
The local practice tally records the branch taken in each section and counts
only the modules on that path. Available points exclude pretest items. Report
the earned and available points without conversion to a scaled score.

The print renderer uses ADR 0005's math subset, the existing LuaLaTeX pipeline
and TeX Live's Latin Modern Math. It handles text, math, tables and flow diagrams
from v2. An item's `passage` (#373) prints above its stem, under a PASSAGE caption. Plots and multi-panel artwork use the existing local SVG rendering for
legacy exam and study records. Versioned figure blocks come with #448.

Versioned `print-plan.json` also records the renderer inputs and expected proof
inventory. `--check` verifies both. The qualification image's `images/`
directory is reserved for raster inspection and is exempt from the inventory.

Without MathML layout, the visible linear fallback retains `∈` and inserts a
space after commas, following ADR 0005.

## Trainer event log

`schemas/trainer-event.schema.json` describes one line of the Trainer's progress log. [ADR 0010](decisions/0010-trainer.md) section 3.6 holds the rules for stamping, merging and damaged lines. The shared samples are in `schemas/trainer-samples/trainer-event.json`. `tests/test_trainer_event_schema.py` and `app/src/trainer/fixtures.test.ts` hold Python and the app to the same verdicts.

Every record has `v` (1), `id`, `dev` (device id), `seq` (count on that device), `t` (epoch milliseconds) and `type`.

| `type` | Fields |
|---|---|
| `device` | `name`, `platform`, `app` (version), `tz` |
| `prefs` | What changed of the goals, at least one of `programs` (of `cy`, `bc`, `sat-rw` and `sat-math` those that changed, each with `on`, `exam`, a date or null, or both), `minutes`, `stars` (skill id to true or false) |
| `set_start` | `set`, `mode`, `minutes`, `program`, `skills` |
| `answer` | `set`, `n`, `item`, `rev`, `skill`, `d` (difficulty), `kind`, `given`, `ok`, `ms`, `why` |
| `set_end` | `set`, `reason`, `ms` |
| `sheet` | `skill`, `rev`, `ms` |
| `flag` | `item`, `rev`, `reason`, `on` |
| `evidence` | `attempt`, `form` and `question` (ids only), `skill`, `d` or null, `ok`, `taken` (when the mock was finished) or null |
| `reset` | `scope`, `upto` (device id to the last `seq` it covers) |
