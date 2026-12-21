# AP Cybersecurity Prep

Start with the [study plan](study/plan.md). Pick a topic on the
[checklist](study/checklist.md), read its guide, then try the linked worksheet
before opening the answers. The [study index](study/README.md) also lists the
reference sheets, glossary and extra practice sets. Keep the `study/` folder
together to use its Markdown files and diagrams offline.

For calculus, start with the [Calculus BC study plan](study-bc/plan.md).
For SAT practice, use the [SAT study plan](study-sat/plan.md) to choose a
worksheet and review the corresponding skills.

**For a full practice sitting, [print the pilot](#print-the-pilot).**
The print instructions use `exam-1`. Each draft with a print manifest has
build instructions in its own README.
The [app release build](app/README.md#release-exam-packaging-96) includes the
five exams in the [release catalogue](exams/released.yaml). Home lists them
in order as **Practice Exam 1** through **Practice Exam 5**.

## What's here

<!-- readme-counts:start -->

| Material | Count |
| --- | ---: |
| Unit guides | 5 |
| Topic drill items | 85 |
| Drill worksheets (24 topic + 100 generated) | 124 |
| Multiple-choice exam items | 300 |
| Free-response questions (FRQs) | 5 |
| Exam forms with a print manifest | 5 |
| Forms in the release catalogue | 5 |

<!-- readme-counts:end -->

Topic drill items are individual questions on the topic worksheets. Generated
worksheets provide separate practice. Each worksheet has an answer sheet,
which does not count as another worksheet. Exam counts include drafts and
exclude test fixtures and study drills. Exam source files contain answers,
so leave them closed until you finish.

## Print the pilot

Follow the [build instructions](#compile-and-render-the-pilot) to make the
PDFs, or start in the `pdf/` folder if you already have them.

1. Print `section-i.pdf`, `answer-sheet.pdf` and `section-ii.pdf` on A4 paper.
   Set a timer using the [pilot schedule](exams/exam-1/README.md).
2. Mark choices on the answer sheet. Put Section I away and take the break.
   In Section II, write each response on the page marked for that part.
3. Afterwards, mark your choices with `answer-key.pdf` and read
   `explanations.pdf`. Use `scoring-guidelines.pdf` to assess your written work
   and `score-worksheet.pdf` to combine the results.

## Open Practice Exam offline

The Practice Exam desktop app is built on Alpine Linux and ships as a Linux x86-64 AppImage.
Distribution approval is pending. The static web build supports development
and tests. [Desktop build instructions](app/README.md#desktop-builds) ·
[Native verification](docs/app/native-verification.md)

### Open the AppImage

In the AppImage file's properties, allow it to run as a program, then open it.
It includes WebKitGTK. Run it in a desktop session with D-Bus so the shell
can enforce a single instance.

### Linux graphics and DMA-BUF

The AppImage uses CPU painting by default, with WebKit compositing and DMA-BUF
disabled. Set `PRACTICE_EXAM_RENDERER=gl` before launching from a terminal to
try compositing with the bundled Mesa software renderer.

### Start a sitting and keep your work

On Home, select **Choose**, enter a name or alias, select timing and press
**Begin**. Read the directions before selecting **Start**. A running clock
continues while the app is closed. Return through **Resume**. Open **Results**
after finishing to review choices and score your written work.

Attempts stay on this device. They survive an update only if the storage
profile and origin stay the same. Before updating or moving devices, use
**Export** on Home and check that the JSON file was saved. Keep it private.
Use **Import an attempt file** with the same exam version to bring it back.

## Limitations

- **Platform.** The desktop app runs only on Linux x86-64, as an AppImage.
  There is no desktop build for any other system.
- **Limited calibration.** We had a small published sample and no released
  exam forms to draw on. Difficulty and pacing are estimates.
- **Blueprint assumptions (R6).** Unit weights, skill mix, question grouping,
  source types, difficulty, key distribution, reading load, time budgets and
  written point allocations are [project assumptions](docs/drafting/blueprint-rules.md).
- **Scoring.** There are no official cut scores for these papers. Use your
  results to identify topics to revisit.
- **Screen behaviour.** We made [design decisions](docs/decisions/ui-unknowns.md)
  where screen behaviour was undocumented.
- **Break.** Unlike a standard timed sitting, this app lets you select
  **Skip Break** immediately, even with Practice mode off.
- **Early finish.** Practice mode starts on and lets you end a section early
  after confirming on the review screen. Turn it off for timed sections that
  run to expiry. Untimed sittings always allow an early finish.
- **Answer visibility.** The app loads answers at Results, but the answer
  data ships in the static files. Anyone inspecting those files can read it.

## Build from source

Use Bash from the repository root with Git, make, uv and Python 3.12.
Keep temporary files outside the checkout. The repository guard rejects
PDFs even in ignored folders.

### Set up and check the repository

```bash
make setup
make check
```

This runs Ruff, pytest and the [registered checks](registry/gates.txt).
The [inventory script](tools/readme_counts.py) refreshes the table above.
Its `--check` option reports stale counts without rewriting the README.

### Compile and render the pilot

Install the [print tools](docs/pdf.md) first. Each example below prints a
fresh output directory. The compiler writes a package and keys under
`exam-1/`. The renderer reads the exam sources and writes the A4 booklets
under `pdf/`. Each check verifies the files already built.

```bash
out=$(mktemp -d)
echo "$out"
uv run apcy compile exams/exam-1 -o "$out/exam-1"
uv run apcy compile exams/exam-1 -o "$out/exam-1" --check
uv run apcy render exams/exam-1 -o "$out/pdf"
uv run apcy render exams/exam-1 -o "$out/pdf" --check
```

### Rehearse a fixture release

Use the [fixture rehearsal guide](docs/release-check.md#fixture-rehearsal)
to install the tools and render the proofs. Stop after rendering and keep
the same shell with `PROOFS` pointing to the parent of `fx-full/pdf/` and
`study/pdf/`. The rehearsal repeats the synthetic `fx-full` paper in every
exam slot and includes the study PDFs. It omits installers and publishes
nothing.

```bash
out=$(mktemp -d)
echo "$out"
uv run apcy release build --proofs "$PROOFS" --output "$out/release"
uv run apcy release check "$out/release.zip" --proofs "$PROOFS"
```

Keep `release.zip`, its sibling `release/` folder and the original proofs for
repeat checks. The [command tests](tools/verify_readme_commands.py) run
separately from the default suite because they invoke that suite themselves.

## Project and notices

This project is not affiliated with or endorsed by College Board.
See the [clean-room protocol](docs/clean-room/protocol.md) for how we develop
the material and [NOTICE.md](NOTICE.md) for third-party notices.

All rights reserved.
