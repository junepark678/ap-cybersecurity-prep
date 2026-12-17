# Drafting content rules

Every drafter follows these rules for every Section I question, shared stimulus and Section II question. Every council reviewer checks them. Each rule has a number and is stated so that someone can check it against the records and say whether it holds.

The rules apply on top of three other documents. The record contracts are in [`docs/contracts.md`](../contracts.md). The rule values that every blueprint and exam must meet are in [`blueprint-rules.md`](blueprint-rules.md). The rubric that scores the rules is in [`review-brief.md`](review-brief.md). A drafter gets them through the brief in [`drafter-brief.md`](drafter-brief.md).

## How a rule is checked

The **Checked by** column of each rule names one of two things:

- **A gate command.** The gate fails when the rule is broken. Run the command before you hand work in. A rule a gate enforces is still within the review: the reviewer counts a gate failure as a finding under the criterion named next to the gate.
- **A rubric criterion** (`C1` to `C9`, defined in [`review-brief.md`](review-brief.md#the-nine-criteria)). No script can decide the rule. A council reviewer judges it and records any breach as a finding under that criterion.

On main at `9230044`, `make check` already registers `apcy validate` and `apcy compile`. The other gates below are on their issue branches and join `registry/gates.txt` when they merge. **A gate that has not reached main does not relax its rule.** Until it lands, the drafter checks the rule by hand and the reviewer scores it under the named criterion.

| Gate command | What it enforces for these rules | Introduced by |
|---|---|---|
| `uv run apcy validate exams/<exam>` | Record schemas; ids nested correctly (EK in LO, LO in topic); `option_evidence` for A to D; `runner_up` required when `judgment` is true and never the key; `artifacts` matches the blocks; cited FRQ rows exist; package not stale | A0.3 (on main) |
| `uv run apcy verify exams/<exam>` | Each `computed` item's hook selects exactly one printed option, and that option is the key | A0.5 (#6) |
| `uv run apcy blueprint conform exams/<exam>` | The item matches its slot: unit, topic, LO, the EK set, skill, `ai_support`, set, difficulty, option order, derived stimulus type, and key equal to `planned_key`. The time and reading budgets hold | A0.6 (#7) |
| `uv run apcy keys check exams/<exam>` | Keys equal planned keys. `natural-numeric` options strictly ascend and `alpha` options run alphabetically. Run, pattern and set-key rules hold | A0.6 (#7) |
| `uv run apcy dupes` | Near-duplicate text across the bank. Equal option sets. Two units on one LO that share three or more of the four fingerprint fields. Writes leak candidates to `build/leaks.md`, which is a report and never fails | A0.7 (#8) |
| `uv run apcy registry check` | Every name, address, domain, host, user and file in an exam belongs to that exam's namespace in `registry/scenarios.yaml` | A0.8 (#9) |
| `uv run apcy lint safety` | Addresses only in private or documentation ranges. Domains only under reserved names. No real organization from the denylist | A0.8 (#9) |
| `uv run apcy lint style` | No "all of the above" or "none of the above" and no listed absolute word in an option. The key is not the unique longest option in more than 30% of an exam's items. No listed production word in an explanation. No broken characters | A0.8 (#9) |
| `uv run apcy frq check exams/<exam>/frq.yaml` (all exams: `uv run apcy frq gate`) | FRQ verbs and skills; at least two earn and two no-earn rules or examples per part; cited rows exist; a Write part's response holds a command that parses; 14 points over parts A to E; log timestamps, ports and addresses well formed | A0.10 (#10) |

## 1. Novelty

| No. | Rule | Checked by |
|---|---|---|
| 1.1 | No item's fingerprint matches an entry on the calibration profile's avoid list (`avoid.mcq` in `specs/calibration.yaml`). A match means the item tests the same concept with the same task shape and direction on the same kind of evidence, even if the vocabularies spell the fields differently. No FRQ uses the device or the attack pair in `avoid.frq`. | C4 |
| 1.2 | Two questions on the same LO, in the same exam or in different exams, ask the student for a different decision. Changing the numbers, names, addresses, option order or scenario while keeping the decision does not make a new question. | `uv run apcy dupes`; C4 within an exam, batch diversity across exams |
| 1.3 | No two items in the bank have the same four options, after names and addresses are masked. | `uv run apcy dupes` |
| 1.4 | No question's stem, stimulus or options state or point to another question's answer in the same exam, and neither do the FRQ sources and prompts. The drafter reads `build/leaks.md` and fixes or justifies every candidate for their items. | C4 (`build/leaks.md` from `uv run apcy dupes` lists candidates) |
| 1.5 | In an item set, the shared stimulus and each question's options name nothing that a neighbouring question in the set asks the student to find. Each set question can be answered from the stimulus without the answers to the others. | C4 |
| 1.6 | `novelty` is `original` unless the item is a planned variant. A `variant` names in `review_note` the item it varies and the decision that differs. | C4 |

## 2. Alignment

| No. | Rule | Checked by |
|---|---|---|
| 2.1 | The item's `lo` and `ek` equal its slot, and the ids nest correctly. | `uv run apcy blueprint conform exams/<exam>`; `uv run apcy validate exams/<exam>` |
| 2.2 | The tags are true of the item. Reaching the key requires the knowledge in at least one stated EK, and a student who has only that EK and the stem can reach it. An EK that the item merely mentions is not a stated basis. | C2 |
| 2.3 | The thinking the item asks for matches the meaning of its skill letter in `specs/framework/skills.yaml`. For example, a 3.D item has the student read evidence to name an attack, and a 1.D item has the student record a rated likelihood and impact. A different task with the right topic words does not qualify. | C2 |
| 2.4 | The item's `skill` equals its slot, and its category is 1, 2 or 3. | `uv run apcy blueprint conform exams/<exam>` |
| 2.5 | Everything the key depends on is in the framework index (`specs/framework/unit-*.yaml`). Nothing listed under a unit's `not_taught` and nothing in the excluded-depth list of `specs/scope-boundaries.md` is needed to answer. A stimulus may show such a detail only when the item supplies its meaning. | C2 |
| 2.6 | An EK whose `depth` is `named-only` is tested only for recognition or classification, never for mechanism, consequence or procedure. | C2 |
| 2.7 | The item follows the index's `classification` fields and the classification and terminology rules in `specs/scope-boundaries.md`. Where an `open_points` note leaves a term ambiguous, the item avoids depending on the ambiguity. | C2 |
| 2.8 | `ai_support` matches the slot. An `output-review` item shows an AI tool's output, alert or recommendation and has the student judge it. A `prompt-design` item has the student judge a prompt or request to an AI tool. | `uv run apcy blueprint conform exams/<exam>`; C2 for the truth of the tag |
| 2.9 | `difficulty` is honest. An item marked `hard` needs more steps or finer discrimination than one marked `easy` on the same LO. | C2 |

## 3. Answer spotting

| No. | Rule | Checked by |
|---|---|---|
| 3.1 | The four options are parallel: the same grammatical form, the same kind of thing (four attacks, four controls, four commands), and similar length. | `uv run apcy lint style` (key unique longest in more than 30% of an exam's items fails; longest over 1.8 times shortest warns); C3 |
| 3.2 | No option contains "all of the above", "none of the above", or an absolute word from `registry/absolute-words.txt`. No other wording singles out one option as the over-strong or hedged one. | `uv run apcy lint style`; C3 for wording the list does not hold |
| 3.3 | Nothing in the stem's grammar cues the key. Examples are an article that fits only one option ("an"), a singular or plural that agrees with only one option, or a stem word repeated only in the key. | C3 |
| 3.4 | Options are in natural order. Numeric and ordered options ascend from A to D (`natural-numeric`). Short term lists run alphabetically (`alpha`). Other options are in an order that carries no hint (`free`). The item's `option_order` is `fixed` for the first two kinds and `free` for the third. | `uv run apcy keys check exams/<exam>`; `uv run apcy blueprint conform exams/<exam>` |
| 3.5 | The key sits at the slot's `planned_key`. For a naturally ordered slot the drafter reaches that letter by choosing distractor values, never by breaking the order. If no sound distractor values put the key there, the drafter stops and asks for a slot change. | `uv run apcy keys check exams/<exam>`; `uv run apcy blueprint conform exams/<exam>` |
| 3.6 | Each distractor is wrong for a reason the stem or stimulus makes decidable, and is attractive for a reason named in `misconception_tags`. No distractor is right under a reading that the stem leaves open. | C3 (C1 when a distractor is defensible) |
| 3.7 | A stem asking for the best, most likely, first or most effective answer has `judgment: true`. Its `runner_up` names the closest wrong option and says in writing why it loses on this stem's facts. | `uv run apcy validate exams/<exam>` (field present, not the key); C3 (judgment flag and reason sound) |

## 4. Free response

| No. | Rule | Checked by |
|---|---|---|
| 4.1 | Every behaviour an earn rule scores is asked for in that part's printed prompt. A student who answers exactly what the prompt asks can earn every point. | C6 |
| 4.2 | Every row cited in `evidence_rows` exists. | `uv run apcy frq check exams/<exam>/frq.yaml`; `uv run apcy validate exams/<exam>` |
| 4.3 | Every cited row holds the evidence the model response says it holds. No row the student needs is left uncited. | C6 |
| 4.4 | Earn rules are independent: earning one does not require earning another. The exception is a dependency that the part's `notes` state and the prompt makes visible. | C6 |
| 4.5 | Each part has at least two earn rules or earn examples and at least two no-earn rules or no-earn examples. Every earn rule is worth 0 or 1. The FRQ totals 14 over parts A to E. Verbs are Identify, Explain, Describe, Determine or Write, and skills are in categories 2 and 3. | `uv run apcy frq check exams/<exam>/frq.yaml`; `uv run apcy validate exams/<exam>` |
| 4.6 | A Write part's model response holds a command that parses, and the command does what the prompt asks. | `uv run apcy frq check exams/<exam>/frq.yaml` (parses and, for permissions, gives the stated mode); C6 (does what is asked) |
| 4.7 | The model response earns every point under the printed rules. Each no-earn example fails for the reason its rule gives. | C6 |
| 4.8 | The FRQ follows its blueprint plan: device, source kinds and order, parts, split, the source pairing and the Write criterion. | C5 |

## 5. Realism and safety

| No. | Rule | Checked by |
|---|---|---|
| 5.1 | Every log, table, message and command output agrees with itself and with the scenario. Timestamps run forward, an address keeps its role, counts and totals match the rows, and a rule table gives the action the item says it gives. | `uv run apcy verify exams/<exam>` for computed items; `uv run apcy frq check exams/<exam>/frq.yaml` for FRQ logs; C1 |
| 5.2 | A log or listing of a kind the calibration profile describes follows that kind's line grammar in `formats` of `specs/calibration.yaml`: fields, separator and row numbering. | C2 |
| 5.3 | Every organization, setting, person, username, hostname, domain, address block and file name is registered in the exam's namespace of `registry/scenarios.yaml`. No name is shared with another exam or with study material. | `uv run apcy registry check` |
| 5.4 | Addresses are in private or documentation ranges, and domains are under reserved names. No real organization, agency or product from `registry/real-orgs-denylist.txt` appears. | `uv run apcy lint safety` |
| 5.5 | No item or source gives working exploit detail beyond an introductory level. There is no payload that would work against real software, no step-by-step attack procedure, and no instructions for evading a named real defence. A command is shown only where the framework teaches it (the EK's `commands`) or where the student reads it as evidence. | C9 |
| 5.6 | No text quotes or closely paraphrases course-description prose, a published question or any other outside source. Scenarios, wording and figures are our own. | C9 |

## 6. Records

| No. | Rule | Checked by |
|---|---|---|
| 6.1 | `option_evidence` has one line for each of A, B, C and D. Each line names what in the stem or stimulus supports or defeats the option, and is true of the printed text. | `uv run apcy validate exams/<exam>` (all four present); C3 (true and specific) |
| 6.2 | An item whose key can be computed from the printed text (a rule table, a permission change, a digest length, an address range, a count over a log, a key choice in a stated flow) has `verification: {kind: computed, hook: <helper>.<recipe>}`. Its hook passes. Only an item no hook can decide has `kind: none`. | `uv run apcy verify exams/<exam>`; C1 (an item marked `none` that a hook could decide) |
| 6.3 | The explanation is written for the student. It says why the key is right and why each distractor is wrong, in the item's own terms. It contains no production notes: no slot, blueprint, reviewer, council or verification talk, no planning letters and no to-do text. Production notes go in `review_note`. | `uv run apcy lint style` (listed production words); C8 (rendered explanation pages) |
| 6.4 | `fingerprint`, `scenario`, `misconception_tags`, `est_seconds` and `calibration_anchor` are filled honestly. `calibration_anchor` is an identifier or `none`, never quoted text. | `uv run apcy validate exams/<exam>` (form); C4 (fingerprint truth); C5 (time estimates) |
| 6.5 | After any change to a record, `package.json` and `exam_hash` are regenerated, so the package is never stale. | `uv run apcy validate exams/<exam>` |
