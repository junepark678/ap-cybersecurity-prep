# Writing a question pack

A pack is one JSON file in `packs/` of the sync folder. At its next sync the Trainer adds the
questions to its sets, marked **Extra question**. A skill asks its unseen pack questions of the
level it wants before its built-in ones. The Trainer lists the file under **Settings → Question
packs**. Nothing is installed or updated. A file the app will not take is listed there with the
reason, and everything else goes on as before.

A pack is for one learner. Keep it, and the reports and briefs it came from, out of every git
repository, issue and message.

## The shortest pack

Save this as `tonight.json` and copy it into `packs/` of the sync folder (make the directory if it
is not there). It is complete: one question, nothing left out.

```json
{
  "format": 1,
  "id": "tonight",
  "items": [
    {
      "skill": "cy-1-1",
      "id": "x-tonight-001",
      "rev": 1,
      "difficulty": "medium",
      "est_seconds": 45,
      "tags": {"lo": ["1.1.A"], "code": "1.A"},
      "passage": null,
      "stem": [{"type": "paragraph", "text": "A caller says they are from the help desk and asks for the six digits just sent to your phone. What are they after?"}],
      "answer": {
        "kind": "choice",
        "order": "shuffle",
        "options": [
          {"id": "a", "correct": true, "content": [{"type": "paragraph", "text": "A code that finishes their sign-in"}], "feedback": "Digits that arrive unasked belong to a sign-in that somebody else started."},
          {"id": "b", "correct": false, "content": [{"type": "paragraph", "text": "The number printed on the phone"}], "feedback": "That is not sent to you in a message."},
          {"id": "c", "correct": false, "content": [{"type": "paragraph", "text": "The free space left on the phone"}], "feedback": "Nothing asked for has to do with storage."},
          {"id": "d", "correct": false, "content": [{"type": "paragraph", "text": "The names of your installed apps"}], "feedback": "The caller asked for digits and nothing else."}
        ]
      },
      "explanation": [{"type": "paragraph", "text": "A help desk has no use for a code that was sent to you."}],
      "origin": {"kind": "authored", "author": "me"},
      "check": {"kind": "blind"}
    }
  ],
  "sheets": []
}
```

What must hold:

- **The name.** 1 to 24 small letters and digits, then `.json`. A file with any other name (capitals,
  spaces, hyphens) is not seen at all. `id` is the name without `.json`.
- **Ids.** `x-<id>-001`, `x-<id>-002` and so on, each used once.
- **Plain ASCII.** Write anything else as an escape: `\u2019` for a curly apostrophe.
- **`skill`.** The id of any skill the app lists; they are all in
  [`trainer/skills.json`](../trainer/skills.json). Its prefix decides the rest:

  | prefix | `tags` | blocks in `stem`, `passage`, `explanation`, `content` | formulas |
  |---|---|---|---|
  | `cy-` | a learning objective of the skill in `lo`, such as `1.1.A`; a skill code such as `1.A` in `code` | [`blocks.schema.json`](../schemas/blocks.schema.json): `paragraph`, `list`, `code`, `log`, `table`, `message`, `excerpt` | none: a backslash is a backslash |
  | `bc-`, `sat-` | `{"lo": [], "code": null}` | `paragraph`, `math-inline`, `math-display`, `table`, `diagram` | `\(x^2\)` in text, or a `math-display` block with `tex` |

- **Answers.** `choice` as above (four options `a` to `d`, one of them correct), or a typed answer.
  `numeric`: `{"kind": "numeric", "accept": ["3/2"], "tolerance": null, "entry": "plain", "unit": null,
  "near": []}`. `short`: `{"kind": "short", "accept": ["firewall"], "normalize": "case", "format": "One
  word", "keyboard": "text", "near": []}`.
- **A decimal that does not end**, such as `2/3`: set `"tolerance": "0.001"`. The app then takes three
  places as well as the fraction. With `null` only the fraction is right. `"entry": "sat"` has rules of
  its own for this and always takes `null`.
- **Feedback** never names an option by its letter or place: the order changes.
- `difficulty` is `easy`, `medium` or `hard`; `est_seconds` is 10 to 300. Raise `rev` when you change
  a question that was already there.

The full item format is [`trainer-item.schema.json`](../schemas/trainer-item.schema.json), and
[`trainer/README.md`](../trainer/README.md) says what makes a question good. Never take, reword or
re-number a question of a mock exam, and do not open the exams while writing.

## From a brief to a checked pack

With the repository at hand, `apcy` checks a pack as hard as the built-in bank. Run these from the
repository; `~/packs-work` stands for any directory outside every git checkout, and `~/apcy-sync`
for your sync folder.

1. **See what is weak.** The app writes `reports/<device>.json` into the folder: when it starts, when
   you leave it on a phone, and every ten minutes while it is open. After you close the window on a
   computer the report can be up to ten minutes behind. **Write everything I have** on **Sync**
   writes it at once, so press that first if you have just answered. This turns the reports into one
   page: weak skills, missed questions with their traps, goals. It refuses to write inside a git
   checkout.

   ```sh
   mkdir -p ~/packs-work/loops
   uv run apcy trainer brief ~/apcy-sync -o ~/packs-work/brief.md
   ```

2. **Write** `~/packs-work/loops/content/<program>/<skill>/items.yaml`. `<program>` is `cy`, `bc`,
   `sat-rw` or `sat-math`. The name of the pack you will build is in every id:

   ```yaml
   schema_version: 1
   skill: cy-1-1
   items:
   - id: x-loops-001
     rev: 1
     difficulty: medium
     est_seconds: 45
     tags: {lo: [1.1.A], code: 1.A}
     passage: null
     stem:
     - {type: paragraph, text: 'A made-up text message gives you one hour to pay a fee. Which pressure is at work?'}
     answer:
       kind: choice
       order: shuffle
       options:
       - {id: a, correct: true, content: [{type: paragraph, text: 'Urgency, since time is short'}], feedback: 'A short limit leaves no time to check.'}
       - {id: b, correct: false, content: [{type: paragraph, text: 'Trust, since it sounds kind'}], feedback: 'The message warns of a cost and is not warm.'}
       - {id: c, correct: false, content: [{type: paragraph, text: 'Rank, since a boss signed it'}], feedback: 'No person of rank is named.'}
       - {id: d, correct: false, content: [{type: paragraph, text: 'Greed, since a prize waits'}], feedback: 'It asks for money and promises none.'}
     explanation:
     - {type: paragraph, text: 'The limit is there to hurry the reader.'}
     origin: {kind: authored, author: sonnet-5.6}
     check: {kind: blind}
   ```

   **Put most questions at the level the app asks of the skill now**, which the brief gives under
   `asks now`: `easy` below a strength of 0.5, `medium` below 0.75, else `hard`. A question at
   another level may wait a long time to be asked.

   Quote any text that holds a comma, a colon or a bracket. A `trap` on a wrong option must be an id
   on the skill's `trainer/content/<program>/<skill>/sheet.yaml`; the brief names the ones that were
   fallen into.

3. **Have it solved blind.** `author` above names the model that wrote the question; a different one
   answers from a sheet that does not show the key.

   ```sh
   uv run apcy trainer solve-sheet cy-1-1 --source ~/packs-work/loops -o ~/packs-work/sheet.yaml
   # give sheet.yaml to another model, and save its reply as ~/packs-work/answers.yaml
   uv run apcy trainer record-solve --source ~/packs-work/loops ~/packs-work/answers.yaml
   ```

4. **Gate and pack.**

   ```sh
   uv run apcy trainer pack ~/packs-work/loops -o ~/packs-work/loops.json
   ```

   It runs the schema, content, safety and style checks, the blind solves, the balance rules and the
   comparison with the mock exams and the built-in bank. When one fails it names the gate and the
   question, and writes nothing.

5. **Drop it in.**

   ```sh
   mkdir -p ~/apcy-sync/packs
   cp ~/packs-work/loops.json ~/apcy-sync/packs/
   ```

`apcy trainer pack` wants both the writer and the solver to be models. Questions that a person wrote
by hand go into the folder as JSON, like the first example; the app's own checks still apply.

## What the app refuses

A pack is taken whole or not at all.

| Settings says | because |
|---|---|
| larger than 1 MB | split it |
| only 20 packs load at once | the first 20 by name are loaded |
| not plain ASCII | write other characters as `\u` escapes |
| cut short or not valid JSON | the file does not parse, ten minutes after it was last written |
| a name appears twice | one object has the same name in it twice |
| not a question pack of this version | `format` is not 1 |
| calls itself something else | `id` and the file name differ |
| holds more than 500 questions, none, or focus sheets | `sheets` must be `[]` |
| has a figure | packs hold no pictures; a table or a diagram may serve |
| a skill this app does not have | check the id; an app without that program has none of its skills |
| needs an id of the form, or two have one id | `x-<pack>-001` |
| a field is missing, extra or not as expected | see the schema |
| a table row, line numbers or a diagram step | rows as wide as the columns, numbers rising, edges between nodes that exist |
| a formula the app cannot draw | only the [supported TeX](decisions/0005-offline-math-notation.md) |

A file that does not parse is listed under **Still arriving** for the first ten minutes, unless an earlier version of it is loaded.
If your pack does not show up at all, check that it parses (`python3 -m json.tool tonight.json`)
and that its name is one the app reads. It is loaded as soon as it is whole.

## Changing and removing

Copy a new file over the old one. Keep a question's id for the same question and raise its `rev`.
Delete the file to remove its questions. Answers already given stay, and go on counting for their
skills; an old answer to a question that is gone can no longer be opened.
