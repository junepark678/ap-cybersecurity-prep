# Writing Trainer content

For a model writing one batch of skills. Contracts: `docs/decisions/0010-trainer.md`, sections 2.8 and 3.1 to 3.3. Fields: `schemas/trainer-item.schema.json` and `trainer-sheet.schema.json`. Skill ids and titles: `trainer/skills.json`. Worked pilot: `content/sat-rw/sat-rw-c-01/`.

## 1. Files and commands

A batch touches only these, for its own skills:

- `trainer/content/<program>/<skill>/`: `items.yaml`, `sheet.yaml`, `review.yaml`, `lock.json`, `figures/*.svg`
- `tools/apcy/trainer/templates/<program>/<skill_module>.py` and `tests/trainer/<program>/test_<skill_module>.py`
- `trainer/withdrawn.yaml`, only to add a row for a locked item you remove

Everything else (tools, schemas, `skills.json`, `registry/`) is shared. If a tool blocks or confuses you, work around it and report it.

Run from the repository root, in order. `<tmp>` is outside the repository.

```sh
uv run apcy trainer coverage <skill>                  # what is missing
# write items.yaml and sheet.yaml
uv run apcy trainer check <skill>                     # until only "no blind solve" and lock.json remain
uv run apcy trainer solve-sheet <skill> -o <tmp>/solve.yaml
# blind solver writes <tmp>/answers.yaml (section 8)
uv run apcy trainer record-solve <tmp>/answers.yaml
# rule on disputes, fix, solve the changed items again
uv run apcy trainer lock <skill>                      # last
uv run apcy trainer check <skill> && uv run apcy trainer coverage <skill>
uv run apcy lint safety && uv run apcy lint style && uv run apcy registry check && uv run apcy guard
```

Once an item is locked, any change to its passage, stem, answer or explanation needs a higher `rev`.

## 2. Rules for every item

- Work only from this repository and general knowledge. Do not open `exams/`, `items/`, `reviews/` or `blueprints/*/` slot files. Never open or imitate an exam provider's material.
- Passages, studies, quotations and data are invented. No real organizations, exam providers’ names or their marks.
- Invent names and do not reuse them. Search `registry/scenarios.yaml` first: a person or organization listed for another namespace fails the check.
- No real learner data. No option letters in feedback, no "all of the above".

One item, complete. Ids are `<skill>-s01`, `-s02`, and so on.

```yaml
schema_version: 1
skill: sat-rw-e-02
items:
  - id: sat-rw-e-02-s01
    rev: 1
    difficulty: easy            # easy | medium | hard
    est_seconds: 40             # easy about 40, medium 60, hard 90
    tags: {lo: [], code: null}  # Cybersecurity only: objectives and a skill code
    passage: [{type: paragraph, text: "The ridge trail was closed all spring while crews cleared fallen pines. ______ hikers bound for the lookout took the old logging road, which adds two miles to the walk."}]
    stem: [{type: paragraph, text: "Which choice best completes the text?"}]
    answer:
      kind: choice              # four options, one correct
      order: shuffle            # fixed only for ordered numbers
      options:
        - {id: a, correct: true, content: [{type: paragraph, text: "Instead,"}], feedback: "The road replaced the closed trail."}
        - {id: b, correct: false, content: [{type: paragraph, text: "Similarly,"}], feedback: "Nothing alike is being added."}
        - {id: c, correct: false, content: [{type: paragraph, text: "Nevertheless,"}], feedback: "Taking another route despite a closure is no surprise.", trap: reversed}
        - {id: d, correct: false, content: [{type: paragraph, text: "For example,"}], feedback: "Taking the road is not an example of a closure."}
    explanation: [{type: paragraph, text: "The road replaced the closed trail."}]
    origin: {kind: authored, author: <your model, such as sonnet-5.6>}
    check: {kind: blind}
```

`trap` is optional and must be a trap id on the skill's sheet. Blanks are six underscores. Passage and stem may also hold `table` blocks (`columns`, `rows`). BC and SAT strings write inline formulas as `\( ... \)` in single-quoted YAML, using the repository's limited TeX (`check` names what is outside it).

Typed answers replace `options` with `accept` and `near: [{value, feedback}]`. `kind: numeric` adds `tolerance: null`, `entry: plain` or `sat`, and `unit: null`; `kind: short` adds `normalize: exact|case|space`, `format` and `keyboard: text|decimal`. Answers involving π, e or a root are choices. Every question must be workable without a calculator app. Where a hand-written numeric answer can be computed another way, set `check: {kind: machine, hook: "<program>.<module>:s01"}`, a `CHECKS` function in the skill's template module.

## 3. Targets

| Program | Skills | Hand-written | Templates | Sheet |
|---|---:|---|---|---|
| Cybersecurity | 24 | 14 (the 3 or 4 topic drills count) | only where procedural | 1 |
| Calculus BC | 74 | 3, concept or graph | 1 with 2+ levels, else 11 hand-written in all | 1 |
| SAT Math | 20 | 5 | 2, else 15 hand-written in all | 1 |
| SAT Reading and Writing | 10 | 60 (Words in Context 90) | none | 1 |

For Reading and Writing, `check` also requires each difficulty to be at least 25% and the key to be the single longest option in at most 35% of items. So the last 30 Words in Context items, planned as hard, must include at least 5 easy and 1 medium: the pilot has 18, 22 and 20.

## 4. Difficulty

Difficulty comes from reasoning, density and close options, never obscure words or ugly arithmetic.

- **Easy:** one step; the clue or rule is in plain view.
- **Medium:** two steps, or one step with a tempting wrong turn.
- **Hard:** several linked steps; at least two options survive a first reading.

| Program | Easy | Medium | Hard |
|---|---|---|---|
| Cybersecurity | Name the control that makes a stolen password insufficient. | Choose the control that fixes the one weakness in a short office scenario. | Given a rule list and a log, find which rule let the traffic in. |
| Calculus BC | Differentiate \(\sin 3x\). | Find a composite's derivative from a table of values. | From a graph of \(f'\), say where \(f(x^2)\) decreases. |
| SAT Math | Solve \(3x+5=20\). | Build and solve two equations from a ticket sale. | Find the constant that leaves a system with no solution. |
| Reading and Writing | A moss "takes up water but, unlike a sponge, ___ it for weeks." | A scientist accepts a figure but "tempers" excitement; say what the word does. | Annals are silent on a feud that court records show; a later detail about the writer explains why. |

## 5. Reading and Writing

The learner's first priority. Passages run 25 to 150 words and give a careful reader everything needed. Each wrong option fails for a reason you can point to.

| Skill | What the item asks | Typical wrong options |
|---|---|---|
| `i-01` Central ideas and details | the main point, or what the text says about a detail | a true detail offered as the point; too broad; reversed |
| `i-02` Inferences | what logically completes an argument | goes past the evidence; repeats a premise; reversed |
| `i-03` Command of evidence | which finding, quotation or table entry would support or weaken a claim | on topic but irrelevant; true of the table, not the claim; cuts the other way |
| `c-01` Words in context | the word that completes the text, or a word's meaning here | everyday meaning; right topic, wrong logic; wrong strength or tone; fits one sentence only |
| `c-02` Text structure and purpose | the order of moves, or what a sentence does | one move wrong; describes content, not function |
| `c-03` Cross-text connections | how the author of Text 2 would answer Text 1 | wrong attitude; a view neither holds |
| `e-01` Rhetorical synthesis | from bulleted notes, the sentence that meets a stated goal | accurate but misses the goal |
| `e-02` Transitions | the connecting word or phrase | wrong relation: contrast, cause, example, sequence |
| `s-01` Boundaries | punctuation that joins or separates clauses | run-on, comma splice, fragment, split subject and verb |
| `s-02` Form, structure and sense | agreement, tense, pronoun, modifier, possessive | agrees with the nearer noun; wrong tense or form |

In `e-02` and `s` skills the wrong options are wrong by rule, not taste. Cross-text items label two `passage` paragraphs "Text 1:" and "Text 2:". There are no list blocks: give each synthesis note its own paragraph.

### Writing one

1. Decide the clue first, then the passage, then the key.
2. Build each distractor from a different mistake a real reader makes.
3. Keep options alike in length, grammar and register. The blank must read grammatically with all four.
4. Reread as a sceptic: argue for each wrong option. If you can, change the passage or the option.

Bad: "The painter was very ______." *bold / tired / famous*. Nothing decides it.

Good: "Critics expected the painter's late work to grow cautious. Instead she took new risks, and the results were ______." *daring / timid / popular*. "Instead she took new risks" decides it.

Watch negations: after "do not ______ one another", a word meaning *conflict with* also gives a true sentence, so it cannot be a distractor. In meaning items, no wrong meaning may give an equally sensible sentence.

### Feedback

Tell the reader who chose that option what led them there and which words rule it out, in one or two sentences. The key gets feedback too.

- Bad: "Incorrect. Tentative means hesitant."
- Good: "A tentative assumption is held cautiously. Gardeners have held this one for a long time, and the notes do more than make it uncertain."

The explanation shows the clue and how it decides the answer.

### Vary passages

Change subject, register, length, narrator and question angle. Write in passes of 10 to 12, then list each item's subject and clue type to catch repeats. The usual ones: "critics praise X, but", "researcher agrees, but", and confounded-study arguments.

What the 60 pilot questions used (do not reuse these topics):

| Subject | n | Topics |
|---|---:|---|
| History | 15 | dock-fee, almanacs, petitions, letters, membership, canal, mail, night-market, chart, war-diary, annals, bathhouse, oven-rule, chronicles, maps |
| Science | 13 | beetle, reef, tremors, drug-trial, moss, telescopes, swallow, pears, songbird, astronomer, seeds, radio-kit, theory-testing |
| Literature | 13 | aunt's-praise, letter, forgiveness, inn, fellowship, school-stage, lighthouse, ceremony, house-poem, objection, memoir, bakers, translation |
| Social science | 11 | benches, forecasts, carpools, word-lists, cycling, eye-strain, apples, place-names, inspections, committee, boat-names |
| Arts | 8 | quartet, framing, glass, chairs, library, restoration, puppets, carpet |

| Dimension | Used |
|---|---|
| Form | 37 completions, 23 "most nearly means" |
| Narrator | 45 third person, 13 first, 1 quoted speech, 1 second |
| Words | 25-49: 17; 50-69: 33; 70-99: 6; 100-150: 4 |
| Register | academic 13, report 11, personal 9, review 6, textbook or popular 6, story 5, other 10 |
| Angle | restatement, example, turn, result, ruled-out extreme, irony, chronology, second sense |

## 6. Focus sheet

`sheet.yaml` is read alone on a phone. It has `schema_version`, `skill`, `rev`, `title`, `minutes`, `key_idea` (at most 120 words), 1 or 2 `worked` examples that are not items (`prompt`, `steps` of `do` and `why`, `answer`), 2 to 4 `traps` (`id`, `wrong`, `right`), and `checks`: 2 or 3 of the skill's hand-written item ids. Make each trap match distractors you actually wrote and link it (`trap:`) from at least three. `see_also` may be `[]`. Copy the pilot's shape.

## 7. Other programs

**Cybersecurity.** `tags` need at least one objective from `specs/framework/unit-N.yaml` and an assessed code from `skills.yaml`. Scenarios use the names, hosts and reserved addresses already listed under `trainer-uN` in the registry. Blocks may be paragraph, list, code, log, table or figure. Keep *always, never, must, only, all, none, every, impossible* out of options, and *verify, reviewer, council, blueprint, slot* out of explanations. The key may be the longest option in at most 30% of a unit's items.

**Calculus BC.** Hand-write what a template cannot test: reading a graph, justifying, a theorem's conditions.

**SAT Math.** Use `entry: sat` for typed answers. Distractors come from real slips: sign, order of operations, answering for the wrong variable.

**A template is unnatural** when the point is a judgement, there are fewer than 64 honestly different versions, variants would differ only in names, or the checker could only repeat the generator's method. Then write by hand to the larger total. Templates: ADR section 3.4; TE0.8 extends this guide.

## 8. Blind solve and rulings

The solver's model line (`sonnet`, `opus`, `luna`, ...) differs from the author's; the ruler's differs from both.

1. Give the solver only the sheet and the brief. It must not see the repository.
2. `record-solve`. A wrong answer, a null or any `also` is a dispute.
3. The ruler adds `ruling: {by: <model>, verdict: keep|fix|drop, why: "..."}` to that row of `review.yaml`.
4. `keep` stands. `fix`: edit the item and solve it again. `drop`: replace it with a new id.
5. Then ask the solver to check the feedback.

**Blind solver brief** (attach the sheet):

```text
You are testing practice questions. Use only the attached file. Do not open the repository or
search. For each item, choose the best answer from what is shown. Then try hard to defend each
of the other three from the passage or sentence itself; if a careful, well-prepared student
could defend one, list its letter under `also` and say how in `note`. Also note unclear
wording, factual problems, or an answer you can reach without reading the passage. Reply with
only the YAML described in the file's `instructions`, with `solver` set to your model name and
each item's `hash` copied exactly.
```

**Feedback check brief** (after the answers are in):

```text
Read <path>/items.yaml. For every option check its feedback: is it true to the passage, does it
name the mistake that leads to that option (not merely call it wrong), and does it match its
trap on sheet.yaml? Check each explanation against its key. List only problems, as
item / option / problem / suggested wording. Do not edit files. Also solve the sheet's worked
examples yourself and report any second defensible answer.
```

**Ruling brief:**

```text
A solver disagreed with the author. For each disputed item you get the passage, stem, options,
keyed answer, feedback and the solver's note. Decide on the text alone; neither side has
priority. keep: the key is clearly best and the other reading needs something the text does
not say. fix: a careful student could defend another answer, or the wording misleads; say what
to change. drop: it cannot be repaired without becoming a different question. Reply per item:
verdict and a one-sentence why.
```

## 9. Cost per skill

Measured on the pilot (60 items, one sheet).

| Stage | Model | Time | Tokens | Items disputed |
|---|---|---|---|---|
| Write and self-review, 60 items and sheet | sonnet-5.6 | 12 min | 97k output | |
| Blind solve and distractor defence | | | | |
| Feedback check | | | | |
| Rulings | | | | |
| Fixes and re-solve | | | | |

Plan targets after the pilot: *pending the blind solve.*
