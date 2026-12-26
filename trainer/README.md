# Writing Trainer content

Read this file and one program guide: [guides/sat-rw.md](guides/sat-rw.md) or [guides/other-programs.md](guides/other-programs.md). To write a question template, read [guides/templates.md](guides/templates.md) too.

Contracts: `docs/decisions/0010-trainer.md`, sections 2.8 and 3.1 to 3.3. Fields: `schemas/trainer-item.schema.json` and `trainer-sheet.schema.json`. Skill ids and titles: `trainer/skills.json`. Worked pilot: `content/sat-rw/sat-rw-c-01/`.

## 1. Files and commands

A batch touches only these, for its own skills:

- `trainer/content/<program>/<skill>/`: `items.yaml`, `sheet.yaml`, `review.yaml`, `lock.json`, `figures/*.svg`
- `tools/apcy/trainer/templates/<program>/<skill_module>.py` and `tests/trainer/<program>/test_<skill_module>.py`
- `trainer/withdrawn.yaml`, only to add a row for a locked item you remove

Everything else is shared. If a tool blocks you, work around it and report it.

Run from the repository root, in order. `<tmp>` is a directory outside the repository, such as `~/.cache/trainer-batch`.

```sh
uv run apcy trainer coverage <skill>                  # what is missing
# write items.yaml and sheet.yaml
uv run apcy trainer check <skill>                     # until only "no blind solve" and lock.json remain
uv run apcy trainer solve-sheet <skill> -o <tmp>/solve.yaml
# blind solver writes <tmp>/answers.yaml (section 7)
uv run apcy trainer record-solve <tmp>/answers.yaml
# rule on disputes, fix, solve the changed items again
uv run apcy trainer lock <skill>                      # last
uv run apcy trainer check <skill> && uv run apcy trainer coverage <skill>
uv run apcy lint safety && uv run apcy lint style && uv run apcy registry check && uv run apcy guard
```

`check` also prints `note: highest against ...`, the closest texts elsewhere in the repository. That is no finding.

Questions for one learner go in a dropped pack, not in this tree: [docs/trainer-packs.md](../docs/trainer-packs.md).

Proving the templates takes minutes and is kept in `build/trainer-cache`. Set `APCY_TEMPLATE_CACHE` to one directory outside the checkouts, such as `~/.cache/apcy-trainer`, and a new checkout proves only what differs.

An id is shipped once it is in `lock.json` on main; changing its passage, stem, answer or explanation then needs a higher `rev`. Before that, edit at `rev` 1 and run `lock` again. Only a change to the question or the key needs a new blind solve, and a set question line reworded as `question-lines.yaml` lists it needs none. A redrawn `cy-` figure needs its new `sha256`, a new solve and, once shipped, a higher `rev`.

## 2. Rules for every item

- Work only from this repository and general knowledge. Do not open `exams/`, `items/`, `reviews/` or `blueprints/*/` slot files. Never open or imitate an exam provider's material.
- Passages, studies, quotations and data are invented. No real organizations, exam providers’ names or their marks.
- Invented studies must not contradict known science, use a real place, or credit a real theory to an invented person. Real science stays true and unattributed.
- Most passages need no named person. Where one does, use a plain name, and search `registry/scenarios.yaml` first: a full name or organization listed for another namespace fails the check.
- No real learner data. Feedback and explanations name no option by letter or position, and a B, C or D standing alone is refused unless the question itself uses that letter. No "all of the above".
- Quote every YAML string that contains a colon followed by a space. Quoting all text is simplest.

One item, complete. Ids are `<skill>-s01`, `-s02`, and so on.

```yaml
schema_version: 1
skill: sat-rw-e-02
items:
  - id: sat-rw-e-02-s01
    rev: 1
    difficulty: easy            # easy | medium | hard
    est_seconds: 40             # easy about 40, medium 65, hard 90
    tags: {lo: [], code: null}  # Cybersecurity only: objectives and a skill code
    passage: [{type: paragraph, text: "The ridge trail is the shortest way to the lookout. ______ most hikers take the old logging road, which adds two miles but stays dry in spring."}]
    stem: [{type: paragraph, text: "Which transition best fits the logic of the text?"}]
    answer:
      kind: choice              # four options, one correct
      order: shuffle            # fixed only for ordered numbers
      options:
        - {id: a, correct: true, content: [{type: paragraph, text: "Still,"}], feedback: "Hikers pass over the shortest route, against expectation."}
        - {id: b, correct: false, content: [{type: paragraph, text: "Therefore,"}], feedback: "This makes the trail’s shortness the reason for taking the longer road."}
        - {id: c, correct: false, content: [{type: paragraph, text: "Similarly,"}], feedback: "The two sentences pull apart; they are not alike."}
        - {id: d, correct: false, content: [{type: paragraph, text: "For example,"}], feedback: "The choice is no instance of the trail being short."}
    explanation: [{type: paragraph, text: "A shorter route would normally draw walkers, so going the long way happens in spite of it."}]
    origin: {kind: authored, author: <your model, such as sonnet-5.6>}
    check: {kind: blind}
```

An option may carry `trap: <id>`, an id from the skill's sheet. Blanks are six underscores. Passage and stem may also hold `table` blocks (`columns`, `rows`).

## 3. Difficulty

Difficulty comes from reasoning, density and close options, never obscure words or ugly arithmetic.

- **Easy:** one step; the clue or rule is in plain view.
- **Medium:** two steps, or one step with a tempting wrong turn.
- **Hard:** several linked steps; at least two options survive a first reading.

Before marking an item hard, name the two options that survive and the words that separate them. A rival ruled out in so many words, a rare word or a second sense alone is medium.

## 4. Options and feedback

- Build each wrong option from a different mistake a real reader makes. If you cannot say what leads a reader to an option, replace it.
- Keep options alike in length, grammar and register. A blank must read grammatically with all four.
- Options stay under 110 characters, better under 90 (`e-01`: about 130).
- Reread as a sceptic and argue for each wrong option. If you can, change the text or the option.
- In a sentence with a negation or "can still", test every option for a true sentence.
- A wrong option may not support the claim even weakly. Judge a second answer against the text, not against the key.

Feedback tells the reader who chose that option what led them there and which words rule it out, in one or two sentences. The key gets feedback too. A trap label must match the sheet's description of that trap.

The explanation shows the clue and how it decides the answer, in other words than the key's feedback.

## 5. Focus sheet

`sheet.yaml` is read alone on a phone. It has `schema_version`, `skill`, `rev`, `title`, `minutes`, `key_idea` (at most 120 words), 1 or 2 `worked` examples that are not items (`prompt`, `steps` of `do` and `why`, `answer`), 2 to 4 `traps` (`id`, `wrong`, `right`), and `checks`: 2 or 3 of the skill's hand-written item ids, one of them truly hard. Link each trap (`trap:`) from at least three wrong options you wrote. Worked examples deal with every option and do not repeat the argument of one of the skill's questions. A worked example puts the question in its own paragraph, then each choice in a paragraph of its own numbered `1.` to `4.`, with no quotation marks around a whole choice and a period only after a choice that is a whole sentence. `check` refuses a paragraph there that holds choices run together with ` / `. `see_also` may be `[]`. Copy the pilot's shape.

`more` holds the worked examples a learner opens for more practice, below the quick checks: at least one easy, one medium and two hard, and six on the sheet with those in `worked`. Each has a `level` and the fields of a `worked` example, and keeps to the same rules. The learner tries it before its steps show, so the `prompt` holds all that is needed. `minutes` leaves them out, and adding them needs no higher `rev`. `coverage` counts them.

```yaml
more:
  - level: hard                 # easy | medium | hard
    prompt: [{type: paragraph, text: "..."}]
    steps:
      - {do: [{type: paragraph, text: "..."}], why: "..."}
    answer: [{type: paragraph, text: "..."}]
```

## 6. Writing a batch

Write in passes of 10. Before writing a pass, fill a plan for it: subject, register, length, question angle, clue type, and where the blank or the sentence in question sits. The plan stays out of the repository. After the pass, compare the ten for repeated moves.

A batch under 12 is one pass; still mix its levels. In Reading and Writing, `check` limits the longest key from 20 items, and from 120 items (150 in Words in Context) requires a quarter of that number at each level.

**Before handing in a skill, cover the questions and read only the options.** If you can pick the key in most, a student learns to guess. Patterns found so far: a wording that is always or never the key ("while ...", naming Text 1, "most people say that ..."); absolute options that are never right; wrong options made by changing one part of the key, so the key has most in common with the rest; three options opening with one word and the key with another; only the key being a clean comparison, or naming both halves. Give that shape to some wrong options too, or to some keys.

**Templates:** where several values or forms can answer, the template's solver tests every option, and the reviewer checks that it does.

## 7. Blind solve, rulings and review

Every author, solver and ruler name holds exactly one model line: `sonnet`, `opus`, `haiku`, `fable`, `astra`, `sol` or `luna`. The solver's differs from the author's; the ruler's differs from both.

1. Give the solver only the solve file and the brief. It must not see the repository. Have it copy the hashes with a script: every solver so far miscopied one.
2. `record-solve`. A dispute is a wrong answer, a null, any `also`, or a rating two levels away (easy against hard). The tool flags the first three; compare levels yourself, then relabel or have a third model rule.
3. The ruler adds `ruling: {by: <model>, verdict: keep|fix|drop, why: "..."}` to that row of `review.yaml`.
4. `fix`: change the question or key and solve again. `drop`: replace it with a new id. A review row is never replaced.
5. With the keys now visible, give the solver the second brief.
6. A reviewer reads every hard item in full and a third of the rest.

**Blind solver brief** (attach the solve file):

```text
You are testing practice questions. Use only the attached file. Do not open the repository or
search. For each item choose the best answer from what is shown. Then try hard to defend each
of the other three from the text itself; if a careful, well-prepared student could defend one,
list its letter under `also`. Rate the item easy, medium or hard for a strong student of 17.
In `note`, for every item, write "level: ...", then any unclear wording, factual problem, or
answer reachable without the passage. Reply with only the YAML described in the file's
`instructions`, with `solver` set to your model name and each item's `hash` copied by script.
```

**Second brief** (after the answers are in):

```text
Read items.yaml and sheet.yaml at <path>. Argue once for each wrong option. Check that each
feedback is true, names what leads a reader there and matches its trap. List fillers,
explanations that do not fit, false facts, any rule that picks keys from the options alone
(the milder word, the middle of two opposites) and passages sharing an argument. Solve the
worked examples. Reply: item / option / problem / wording. Do not edit files.
```

**Ruling brief:**

```text
A solver disagreed with the author. Judge each item on its text, options, key, level, feedback
and the solver's note alone. keep: the key is clearly best, also when only the level, feedback
or explanation needs work. fix: another answer is defensible or the wording misleads; say what
to change. drop: beyond repair. Reply per item: verdict and one sentence why.
```

## 8. Cost of a batch

Measured on the pilot: 60 Words in Context items and one sheet.

| Stage | Model | Time | Found |
|---|---|---|---|
| Write (97k output tokens) | sonnet-5.6 | 12 min | |
| Blind solve | luna | 6 min | 1 of 60 disputed |
| Full read | fable | 15 min | 3 contestable items, 7 wrong levels, 18 weak options |
| Two fix rounds (190k) | sonnet-5.6 | 26 min | |
| Re-solve of 16 items | luna | 3 min | 1 disputed, key kept |

A matching solve does not show a batch is good. For 60 items plan 15 minutes of writing, 6 of solving, 10 for the second brief, 15 of review and 20 to 30 of fixes.
