# Writing Trainer content

To write a batch of skills, read this file and one program guide: [guides/sat-rw.md](guides/sat-rw.md) or [guides/other-programs.md](guides/other-programs.md).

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

`check` also prints `note: highest against ...`, the closest texts elsewhere in the repository. That is information, not a finding.

An id is shipped once it is in `lock.json` on main; changing its passage, stem, answer or explanation then needs a higher `rev`. Before that, edit at `rev` 1 and run `lock` again. Only a change to the question or the key needs a new blind solve.

## 2. Rules for every item

- Work only from this repository and general knowledge. Do not open `exams/`, `items/`, `reviews/` or `blueprints/*/` slot files. Never open or imitate an exam provider's material.
- Passages, studies, quotations and data are invented. No real organizations, exam providers’ names or their marks.
- Invented studies must not contradict known science, use a real place, or credit a real theory to an invented person. Real science stays true and unattributed.
- Most passages need no named person. Where one does, use a plain name, and search `registry/scenarios.yaml` first: a full name or organization listed for another namespace fails the check.
- No real learner data. Feedback and explanations name no option by letter or position. No "all of the above".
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
    stem: [{type: paragraph, text: "Which choice completes the text with the most logical transition?"}]
    answer:
      kind: choice              # four options, one correct
      order: shuffle            # fixed only for ordered numbers
      options:
        - {id: a, correct: true, content: [{type: paragraph, text: "Still,"}], feedback: "The longer road wins although “shortest” would lead you to expect otherwise."}
        - {id: b, correct: false, content: [{type: paragraph, text: "Therefore,"}], feedback: "This makes the trail’s shortness the reason for taking the longer road."}
        - {id: c, correct: false, content: [{type: paragraph, text: "Similarly,"}], feedback: "This reads the sentences as two alike points, but they pull in opposite directions."}
        - {id: d, correct: false, content: [{type: paragraph, text: "For example,"}], feedback: "This takes the hikers’ choice as an instance of the trail being shortest, which it is not."}
    explanation: [{type: paragraph, text: "A shorter route would normally draw walkers. Most go the long way, so the link must mark something that happens in spite of the first sentence."}]
    origin: {kind: authored, author: <your model, such as sonnet-5.6>}
    check: {kind: blind}
```

An option may carry `trap: <id>`, an id from the skill's sheet. Blanks are six underscores. Passage and stem may also hold `table` blocks (`columns`, `rows`).

## 3. Difficulty

Difficulty comes from reasoning, density and close options, never obscure words or ugly arithmetic.

- **Easy:** one step; the clue or rule is in plain view.
- **Medium:** two steps, or one step with a tempting wrong turn.
- **Hard:** several linked steps; at least two options survive a first reading.

Before marking an item hard, name the two options that survive and the words that separate them. Those words lie outside the blank's sentence, which alone leaves both standing. A rival ruled out in so many words, a rare word or a second sense alone is medium.

## 4. Options and feedback

- Build each wrong option from a different mistake a real reader makes. If you cannot say what leads a reader to an option, replace it.
- Keep options alike in length, grammar and register. A blank must read grammatically with all four.
- Options stay under 110 characters, better under 90.
- Reread as a sceptic and argue for each wrong option. If you can, change the text or the option.
- In a sentence with a negation or "can still", test every option for a true sentence.

Feedback tells the reader who chose that option what led them there and which words rule it out, in one or two sentences. The key gets feedback too. A trap label must match the sheet's description of that trap.

Not "Incorrect. Tentative means hesitant" but "A tentative assumption is held cautiously. The notes do more than make this one uncertain."

The explanation shows the clue and how it decides the answer, in other words than the key's feedback.

## 5. Focus sheet

`sheet.yaml` is read alone on a phone. It has `schema_version`, `skill`, `rev`, `title`, `minutes`, `key_idea` (at most 120 words), 1 or 2 `worked` examples that are not items (`prompt`, `steps` of `do` and `why`, `answer`), 2 to 4 `traps` (`id`, `wrong`, `right`), and `checks`: 2 or 3 of the skill's hand-written item ids, one of them truly hard. Link each trap (`trap:`) from at least three wrong options you wrote. Worked examples deal with every option. `see_also` may be `[]`. Copy the pilot's shape.

## 6. Writing a batch

Write in passes of 10. Before writing a pass, fill a plan for it: subject, register, length, question angle, clue type, and where the blank or the sentence in question sits. The plan stays out of the repository. After the pass, compare the ten for repeated moves.

A batch of fewer than 12 is one pass, planned at once; still mix its levels. In Reading and Writing, `check` limits the longest key from 20 items and requires 15 of each level from 60.

## 7. Blind solve, rulings and review

Every author, solver and ruler name holds exactly one model line: `sonnet`, `opus`, `haiku`, `fable`, `astra`, `sol` or `luna`. The solver's differs from the author's; the ruler's differs from both.

1. Give the solver only the solve file and the brief. It must not see the repository.
2. `record-solve`. A dispute is a wrong answer, a null, any `also`, or a rating two levels away from the author's (easy against hard). The tool flags the first three; compare levels yourself.
3. The ruler adds `ruling: {by: <model>, verdict: keep|fix|drop, why: "..."}` to that row of `review.yaml`.
4. `keep` stands, also when only the level, feedback or explanation needs editing. `fix`: change the question or key and solve again. `drop`: replace it with a new id. A review row is never replaced.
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
`instructions`, with `solver` set to your model name and each item's `hash` copied exactly.
```

**Second brief** (after the answers are in):

```text
Read items.yaml and sheet.yaml at <path>. Argue once for each wrong option, and report any
argument that holds. For every option: is its feedback true to the text, does it name what
leads a reader there, and does it match its trap on the sheet? List fillers no reader would
choose, explanations that do not fit their key, and statements anywhere that contradict known
facts. Name any rule of thumb that picks keys from the options alone (the milder word, the
middle of two opposites) and any two passages with the same argument. Solve the sheet's worked examples and report a second defensible answer. Reply with
item / option / problem / suggested wording. Do not edit files.
```

**Ruling brief:**

```text
A solver disagreed with the author. For each disputed item you get the text, stem, options,
keyed answer, level, feedback and the solver's note. Decide on the text alone; neither side has
priority. keep: the key is clearly best and the other reading needs something the text does
not say; use it too when only the level, feedback or explanation needs work. fix: a careful
student could defend another answer or the wording misleads; say what to change. drop: it
cannot be repaired without becoming a different question. Reply per item: verdict and a
one-sentence why.
```

## 8. Cost of a batch

Measured on the pilot: 60 Words in Context items and one sheet.

| Stage | Model | Time | Output tokens | Found |
|---|---|---|---|---|
| Write and self-review | sonnet-5.6 | 12 min | 97k | |
| Blind solve | luna | about 6 min | not recorded | 1 of 60 disputed |
| Full read by a reviewer | fable | about 15 min | not recorded | 3 contestable items, 7 wrong levels, 18 weak options |
| Fix round, with this guide's rewrite | sonnet-5.6 | about 18 min | about 125k | |
| Second fix round, mostly the hard items | sonnet-5.6 | about 8 min | about 65k | |
| Blind re-solve of 16 changed items | luna | 3 min or less | not recorded | 1 disputed, no second answer |
| Ruling on that dispute | opus-5.6 | not recorded | not recorded | the key stands |

A matching solve does not show a batch is good. For 60 items plan on 15 minutes of writing, 6 of blind solving, 10 for the second brief, 15 of review and a fix round of about 20. The pilot also needed a second, to harden its hard end. Rulings have not been timed.
