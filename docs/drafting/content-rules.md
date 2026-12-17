# Drafting content rules

Every drafter follows these rules for every Section I question, shared stimulus and Section II question. Every council reviewer checks them. Each rule is one numbered statement that can be checked against the records and answered yes or no.

Read with these documents:

- [`blueprint-rules.md`](blueprint-rules.md): the rule values every blueprint and exam must meet.
- [`verify-hooks.md`](verify-hooks.md): how a computable key is proved by `apcy verify`.
- [`../contracts.md`](../contracts.md): the record fields and what `apcy validate` enforces.
- [`drafter-brief.md`](drafter-brief.md): the brief a drafter receives, and the commands to run.
- [`review-brief.md`](review-brief.md): the rubric that scores these rules.

## How a rule is checked

Each rule row ends with two columns.

- **Gate** names the command whose failure shows the rule is broken, or `-` when no command decides it. Run it before you hand work in. Commands are written without the `uv run` prefix; the table below gives each one in full.
- **Criterion** names the council criterion (`C1` to `C9`, defined in [`review-brief.md`](review-brief.md#the-nine-criteria); `Batch` is the cross-exam diversity score) that covers the rule. A reviewer records a breach as a finding under that criterion. A rule with a gate still has a criterion: a gate failure is a finding, and a gate pass is not a score.

[`registry/gates.txt`](../../registry/gates.txt) lists what `make check` runs at your base revision. Its `uv run apcy draft gate` checks each `exams/exam-N` with records. It runs partial validation, verifies the items present, and runs `blueprint conform` and `keys check` without `--complete`. Check the output for your exam and the items you wrote. A directory with no records is reported separately. Run the [complete exam and batch checks](drafter-brief.md#check-commands) once every slot is filled.

If a required gate is unavailable at your base revision, check the rule by hand and report the missing command. Reviewers still score the rule under its named criterion.

## Gates

| Command | What it enforces for these rules | What it does not do | Source |
|---|---|---|---|
| `uv run apcy validate [--partial] exams/<exam>` | Record schemas. Id patterns and nesting (EK in LO, LO in topic, topic in unit, skill in category). Four `option_evidence` lines. `runner_up` present when `judgment` is true, and never the key. `artifacts` equals the blocks shown. Set references resolve. Figure files exist. Cited FRQ rows exist. Part points equal criterion totals. `assessed_lo` and `assessed_skills` equal the parts' union. `package.json` not stale. Use `--partial` on the directory to allow open slots and a missing manifest or FRQ before assembly. | Read the framework index (ids are checked by pattern only), the blueprint, or whether any text is true. | A0.3 (#4), A2.3 (#24) |
| `uv run apcy verify [--partial] exams/<exam>` | Each item declared `computed` has a hook that selects exactly one printed option, and it is the key. Conceptual items are listed apart. With `--partial`, hooks run on the items present, including shared stimuli, even before the manifest exists. | Run a hook for an item declared `kind: none`. Run FRQ parts. Show the helper itself is right. | A0.5 (#6), A2.3 (#24) |
| `uv run apcy compile exams/<exam> -o build/<exam>` | Assembles the package, `key.csv`, `alignment.csv` and `hashes.json`. Refuses a question package that carries a key, explanation or tag. `--check` compares the generated files already beside the records. | Judge content. | A0.4, on main |
| `uv run apcy guard` | Forbidden folders, committed PDFs and raster images, extracted reference text files, and College Board, Bluebook or AP marks in `app/`. | Read what a session opened. | A0.1, on main |
| `uv run apcy framework check` | The framework index files only: counts, ids, nesting, the skills file. | Read any item, blueprint or exam. It says nothing about alignment of a record. | on main |
| `uv run apcy blueprint check` | The plan: the values in [`blueprint-rules.md`](blueprint-rules.md), the controlled vocabulary, and the plan's ids against the index. | Read a drafted item. | A0.6 (#7) |
| `uv run apcy blueprint conform exams/<exam> [--complete]` | Each item against the slot of its number: `unit`, `topic`, `lo`, `skill`, `ai_support`, `set_id`, `difficulty`, `option_order`, derived stimulus type, key equals `planned_key`, `ek` set equal. Estimated seconds total at most 4,400. Reading load at most 7,000 words. With `--complete`: every slot drafted, load at least 5,500 and, over five exam directories, within 8% of their mean. A slot with no item is a warning without `--complete`. | Compare `fingerprint`, `scenario` or `calibration_anchor`, or validate the item schema. | A0.6 (#7) |
| `uv run apcy keys check exams/<exam> [--complete]` | Every key is A to D and equals `planned_key`. `natural-numeric` options ascend strictly; `alpha` options ascend ignoring case. Run length, run count, periodic pattern and set-key rules. With `--complete`: 15 keys per letter, and any two key grids differ in at least 40 places. | Choose which slot carries which letter. | A0.6 (#7) |
| `uv run apcy dupes` | Across the bank: near-duplicate text (pairs scoring 0.5 or more are reported, 0.7 or more fail), equal option sets, and two units on one LO that match in three or more of the four fingerprint fields. Writes `build/dupes.md` and `build/leaks.md`. | Fail on a leak candidate, or catch every paraphrase (a missed match scores low, never fails). A waiver in `registry/dupe-waivers.yaml` is a reviewed exception; drafters do not edit it. | A0.7 (#8), on main; see [`../dupes.md`](../dupes.md) |
| `uv run apcy registry check` | The registry schema, and that every name, address, domain, host, user, organization and file in an exam belongs to that exam's namespace in `registry/scenarios.yaml`. | Add names. | A0.8 (#9), on main |
| `uv run apcy lint safety` | Addresses only in private or documentation ranges. Domains only under reserved names. No organization from `registry/real-orgs-denylist.txt`. | Judge exploit detail. | A0.8 (#9), on main |
| `uv run apcy lint style` | No "all of the above" or "none of the above". No word from `registry/absolute-words.txt` in an option. Fails when the key is the unique longest option in more than 30% of an exam's items. Warns when the longest option is over 1.8 times the shortest. No word from `registry/production-words.txt` in an explanation. No broken characters. | Judge grammar cues or plausibility. | A0.8 (#9), on main |
| `uv run apcy frq check exams/<exam>/frq.yaml` and `uv run apcy frq gate` (every `frq.yaml` under `exams/`) | Verbs and skill categories (parts and `assessed_skills`). At least two earn and two no-earn rules or examples per part, and a model response. Each earn rule worth exactly 1 point. 14 points over parts A to E. Every `evidence_rows` entry exists, and every row number written in a model response, example or note exists in the source it names. A Write part's model response holds `chmod` commands that the permission helper parses. Authentication, web access, firewall and system logs match the grammars in `specs/calibration.yaml`. Timestamps are valid and never decrease within a source. Ports are 1–65535 and addresses parse. A firewall rule table and every permission-listing line parse with the A0.5 helpers. A part with `verification.kind: computed` is recomputed by `frq.firewall-verdict` (a packet's verdict against a rule table) or `frq.chmod-result` (a `chmod` command applied to a listed file); the command reports how many criteria were script-verified and how many are judgment-only. | Run any hook other than the two above: a `computed` part naming any other hook, including an item hook, fails and is not counted as script-verified. Judge whether a verified claim is the one the prompt asks. `fx-mini` and `fx-verify` are exempt from the A to E, 14-point and skill-category rules only at `exams/fixtures/<name>/frq.yaml`. | A0.10 (#10), on main |

## 1. Novelty and leakage

| No. | Rule | Gate | Criterion |
|---|---|---|---|
| 1.1 | No item's `fingerprint` matches an `avoid.mcq` entry in `specs/calibration.yaml` (`task_shape` to `shape`, `concept`, `evidence_kind` to `evidence`, `direction`). A synonym still matches. | - | C4 |
| 1.2 | No FRQ uses the device and attack combination of the `avoid.frq` entry. | - | C4, C6 |
| 1.3 | Two questions on one LO, in one exam or two, ask for different decisions. The decision still differs after names, numbers, addresses and option order are removed. | `apcy dupes` | C4; C7 within an exam; Batch across exams |
| 1.4 | Two MCQs on one LO differ in at least two of `task_shape`, `evidence_kind` and `direction`. | `apcy blueprint check` for the plan | C4, Batch |
| 1.5 | No two items in the bank have the same four options once names and addresses are masked. | `apcy dupes` | C4 |
| 1.6 | No two units score 0.7 or more on `apcy dupes`. The drafter reads each pair scoring 0.5 to 0.7 and keeps the decisions different. | `apcy dupes` | C4 |
| 1.7 | No stem, option, stimulus, caption, alternative text or FRQ prompt states or points to the answer of another question in the exam. | - (`build/leaks.md` lists candidates) | C4 |
| 1.8 | The drafter reads every `build/leaks.md` candidate that involves their items and either fixes it or justifies it in the hand-in. | - | C4 |
| 1.9 | In a set, neither the shared stimulus nor any option names what a neighbouring question asks the student to find. | - | C4 |
| 1.10 | Each set question is answerable from the shared stimulus with its neighbours covered. | - | C4 |
| 1.11 | `novelty` is `original`. A `variant` names in `review_note` the item it varies and the decision that differs. | - | C4 |

## 2. Alignment and calibration

| No. | Rule | Gate | Criterion |
|---|---|---|---|
| 2.1 | The item equals its slot in `unit`, `topic`, `lo`, `skill`, `ai_support`, `set_id`, `difficulty` and stimulus type. Its `ek` set equals the slot's. | `apcy blueprint conform` | C2, C5 |
| 2.2 | Ids nest correctly: the topic is in the unit, the LO in the topic, the EK in the LO, the skill in its category. | `apcy validate` | C2 |
| 2.3 | The skill category is 1, 2 or 3 in Section I, and 2 or 3 in Section II. | `apcy blueprint conform`; `apcy frq check` for Section II | C2 |
| 2.4 | The key depends on the fact in at least one tagged EK. A student holding that EK and the stem can reach it, and removing the fact leaves the key out of reach. | - | C2 |
| 2.5 | The student's reasoning is the action in the skill letter's `paraphrase` in `specs/framework/skills.yaml`. The right topic words with another task do not qualify. | - | C2 |
| 2.6 | `ai_support` is true of the item. `output-review` shows an AI tool's output, alert or recommendation for the student to judge. `prompt-design` has the student judge a prompt or request to an AI tool. | `apcy blueprint conform` (tag equals slot) | C2 |
| 2.7 | Nothing the key depends on lies outside `specs/framework/unit-*.yaml`, not even to rule out a distractor. | - | C2 |
| 2.8 | No `not_taught` term and no item under "Absent depth" in `specs/scope-boundaries.md` is needed to answer. A stimulus may show one only when the item supplies what it means. | - | C2 |
| 2.9 | An EK with `depth: named-only` is tested for recognition or classification only, never for mechanism, consequence or procedure. | - | C2 |
| 2.10 | The item follows the EK's `classification`, `commands` and `hands_on` fields and the "Classification and terminology rules" in `specs/scope-boundaries.md`. It does not rest on an `open_points` ambiguity. | - | C2 |
| 2.11 | `difficulty` is honest: a `hard` item needs more steps or finer discrimination than an `easy` item on the same LO. | `apcy blueprint conform` (equals slot) | C2 |
| 2.12 | The reading load, exhibit mix and demand fit the calibration profile and [`blueprint-rules.md`](blueprint-rules.md). Values the course description does not publish (rulings R3 and R6) are design assumptions and are written as such. | `apcy blueprint conform` | C2, C5 |

## 3. Answer spotting

| No. | Rule | Gate | Criterion |
|---|---|---|---|
| 3.1 | Exactly one of A to D is defensible from the printed facts and the indexed knowledge. | `apcy verify` for computed keys | C1 |
| 3.2 | Each distractor fails for a reason the stem or stimulus makes decidable. No distractor is right under a reading the stem leaves open. | - | C3; C1 if a distractor is defensible |
| 3.3 | The four options are parallel in grammar and in kind (four attacks, four controls, four commands), and similar in length and detail. | `apcy lint style` (thresholds in the gate table) | C3 |
| 3.4 | No option says "all of the above" or "none of the above", or holds a word from `registry/absolute-words.txt`. No other wording marks one option as over-strong or hedged. | `apcy lint style` | C3 |
| 3.5 | Nothing in the stem's grammar cues one option: an article, an agreement, a word or unit repeated only in the key. | - | C3 |
| 3.6 | Options are in natural order: ascending for numbers (`natural-numeric`), alphabetical for short term lists (`alpha`), otherwise an order that hints at nothing (`free`). The item's `option_order` is `fixed` for the first two and `free` for the third. | `apcy keys check`; `apcy blueprint conform` | C3 |
| 3.7 | The key sits at the slot's `planned_key`. For naturally ordered options the drafter picks distractor values that put it there and never reorders. | `apcy keys check`; `apcy blueprint conform` | C3, C5 |
| 3.8 | A stem asking for the best, most likely, first or most effective answer sets `judgment: true` and prints the constraint that decides. Any other item sets `judgment: false`. | `apcy validate` (field form) | C3 |
| 3.9 | When `judgment` is true, `runner_up.option` is the closest wrong letter and `runner_up.why` shows where it loses under the printed constraint. No judgment item is a tie. | `apcy validate` (present, not the key) | C3 |
| 3.10 | `misconception_tags` name the errors the distractors invite. | - | C3 |

## 4. Free response

| No. | Rule | Gate | Criterion |
|---|---|---|---|
| 4.1 | The FRQ follows its blueprint plan: device, source kinds and order, parts and subparts, verbs, skills and point split. | `apcy blueprint check` for the plan | C5, C6 |
| 4.2 | Section II has one device, sources `S1` onward with unique row numbers, and parts A to E. Verbs are Identify, Explain, Describe, Determine or Write. Skills are in categories 2 and 3. | `apcy frq check`; `apcy validate` | C6 |
| 4.3 | The FRQ holds 14 criteria. Each earn rule is worth exactly 1 point, so a zero-point earn rule does not exist: a note that earns nothing goes in `notes`. Each part's `points` equals its earn rules' sum. | `apcy frq check`; `apcy validate` | C6 |
| 4.4 | The split across parts A to E follows ruling R3: 2/2/3/3/4 on exams 1 to 3, and on exams 4 and 5 two other splits with a different mapping of source kinds to parts. | `apcy blueprint check` for the plan | C5, C6 |
| 4.5 | At least one Write criterion requires a command. Its model response holds that command, and the command does what the prompt asks. For a computed Write part, give one `chmod` command with the same flags, mode and file as `verification.command`. Report a plan that asks for an unsupported command. | `apcy frq check` (parsing and agreement with the computed command) | C6 |
| 4.6 | At least one criterion needs two sources read together. | - | C5, C6 |
| 4.7 | Every behaviour an earn rule scores is asked for in that part's printed prompt. A student who answers exactly what the prompt asks can earn every point. | - | C6 |
| 4.8 | Every `evidence_rows` entry names an existing source and row. | `apcy frq check`; `apcy validate` | C6 |
| 4.9 | Every row cited anywhere (model response, examples, notes) holds the evidence the claim needs. No row the student needs is left uncited. | `apcy frq check` (cited rows exist) | C1, C6 |
| 4.10 | Earn rules are independent. The one exception is a dependency that the part's `notes` state and the prompt makes visible. A response missing an earlier point can still earn a later one, and no error is charged twice. | - | C6 |
| 4.11 | Each part has at least two earn rules or examples and two no-earn rules or examples. They separate borderline responses and allow equivalent correct answers. | `apcy frq check` (counts) | C6 |
| 4.12 | The model response earns every point under the printed rules. Each no-earn example fails for the reason its rule gives. | - | C6 |
| 4.13 | `assessed_lo` equals the union of the parts' `lo`, `assessed_skills` equals the set of their `skill`, and each listed LO holds an assessed action in the part. | `apcy validate` (unions) | C2, C6 |

## 5. Realism and safety

| No. | Rule | Gate | Criterion |
|---|---|---|---|
| 5.1 | Every log, table, message and command output agrees with itself and its scenario: timestamps run forward, an address keeps its role, counts and totals match the rows, a rule table gives the action the item says. | `apcy verify` for computed items; `apcy frq check` for FRQ logs | C1 |
| 5.2 | Across the sources of one scenario, clocks, addresses, users, ports, process ids, rule order, outcomes and permissions agree, and any intended anomaly has a coherent cause. | `apcy frq check` (supported checks only) | C1, C6 |
| 5.3 | A log or listing of a kind in `formats` of `specs/calibration.yaml` follows that kind's fields, separator, row numbering and line grammar. Store the FRQ log row number in `n` and the entry in `text`. | `apcy frq check` for FRQ logs | C2 |
| 5.4 | Every organization, sector, setting, person, account, host, domain, address block and file name comes from the exam's own namespace in `registry/scenarios.yaml`, inside logs and explanations too. None is shared with another exam or with study material. | `apcy registry check` | C9, Batch |
| 5.5 | Addresses are in private or documentation ranges, and domains are under reserved names. No real organization, agency or product from the denylist appears. | `apcy lint safety` | C9 |
| 5.6 | Tasks stay introductory and defensive: inert evidence, interpretation, safeguards. There is no working exploit detail, payload, step-by-step attack, evasion of a named real defence, real target or live credential. A command appears only where an EK's `commands` teach it or the student reads it as evidence. | - | C2, C9 |
| 5.7 | Wording, scenarios and figures are our own. Nothing quotes or closely paraphrases course-description prose, a published question or any outside source. | - | C9 |

## 6. Records

| No. | Rule | Gate | Criterion |
|---|---|---|---|
| 6.1 | `option_evidence` has one line for each of A, B, C and D. Each says what in the stem or stimulus supports or defeats that option, and is true of the printed text. | `apcy validate` (all four present) | C3 |
| 6.2 | An item whose key a recipe in [`verify-hooks.md`](verify-hooks.md) can compute has `verification: {kind: computed, hook: <helper>.<recipe>}`. `kind: none` is for an item no hook can decide. | `apcy verify` (runs declared hooks only) | C1 |
| 6.3 | The drafter recomputes each computed key from the printed text before naming the hook. A passing hook shows the key matches the helper's reading, not that the item is right. | `apcy verify` | C1 |
| 6.4 | A computed FRQ result (a firewall verdict, a permission mode) is recomputed by hand from the printed sources. `apcy verify` does not run FRQ parts. | `apcy frq check` (supported checks only) | C1, C6 |
| 6.5 | The explanation speaks to the student: why the key is right and why each distractor is wrong, in the item's own terms. It holds no production note and no word from `registry/production-words.txt` (read the list; it includes everyday words). Production notes go in `review_note`. | `apcy lint style` | C8; C1 for the facts in it |
| 6.6 | `artifacts` lists exactly the kinds the stem, options and resolved stimulus show. Every set reference resolves. Every figure is our own SVG with true alternative text. | `apcy validate` | C8 |
| 6.7 | `fingerprint` and `scenario` describe the item as drafted. `est_seconds` is an honest estimate from solving. `calibration_anchor` is an identifier or `none`, never quoted text. | `apcy validate` (form) | C4 for the fingerprint; C5 for time; C9 for the anchor |
| 6.8 | No student-facing text holds an answer, a key, a hook name, a production note or a broken character. | `apcy lint style`; `apcy compile` | C8, C9 |
| 6.9 | When a `package.json` is committed beside the records, it equals a fresh assembly after every change to a record. | `apcy validate` (stale package); `apcy compile --check` | C5, C9 |
