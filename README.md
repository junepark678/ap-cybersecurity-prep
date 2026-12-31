# AP Cybersecurity Prep

**[Download Practice Exam and Trainer v0.1.0-rc.2](https://github.com/junepark678/ap-cybersecurity-prep/releases/tag/v0.1.0-rc.2)** · Public prerelease

| Device | Download | What's included |
| --- | --- | --- |
| Android 8+ phone | [Trainer for ARM64](https://github.com/junepark678/ap-cybersecurity-prep/releases/download/v0.1.0-rc.2/trainer-0.1.0-29974741-arm64.apk) | Daily practice and focus sheets |
| Linux x86-64 | [Practice Exam AppImage](https://github.com/junepark678/ap-cybersecurity-prep/releases/download/v0.1.0-rc.2/Practice_Exam-release-x86_64.AppImage) | All 15 mock exams and the Trainer |

For Android x86-64, checksums and known limits, see the [release notes](https://github.com/junepark678/ap-cybersecurity-prep/releases/tag/v0.1.0-rc.2).
Both apps work offline. Follow the [installation and sync guide](docs/trainer.md)
to share progress. On Android, install updates over your existing app.

Start with the [study plan](study/plan.md). Pick a topic on the
[checklist](study/checklist.md), read its guide, then try the linked worksheet
before opening the answers. The [study index](study/README.md) also lists the
reference sheets, glossary and extra practice sets. Keep the `study/` folder
together to use its Markdown files and diagrams offline.

For calculus, start with the [Calculus BC study plan](study-bc/plan.md).
For SAT practice, use the [SAT study plan](study-sat/plan.md) to choose a
worksheet and review the corresponding skills.

**For a full practice sitting, [open the desktop app](#open-practice-exam).**
The app offers 15 selectable forms in three groups. The five legacy
cybersecurity forms appear first, followed by five Calculus BC forms and five
SAT forms. There are no Calculus AB forms in this release. For printable
practice, use the [legacy pilot instructions](#print-the-pilot), the
[Calculus BC study plan](study-bc/plan.md), or the
[SAT study plan](study-sat/plan.md).

## What's here

The table counts Cybersecurity materials. The two additional programs
cover 240 Calculus BC questions and 735 SAT questions across all branches.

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

## Open Practice Exam

The Linux x86-64 AppImage includes all 15 forms. See the [desktop build instructions](app/README.md#desktop-builds)
and [native verification](docs/app/native-verification.md). The app is for practice and self-review.
Its scores and timing are not official exam results or predictions. See the
[app guide](app/README.md) for setup, saved work, printing, and limits.

### Open the AppImage

In the AppImage file's properties, allow it to run as a program, then open it.
It includes WebKitGTK. Run it in a desktop session with D-Bus so the shell
can enforce a single instance.

### Linux graphics and DMA-BUF

The AppImage uses CPU painting by default, with WebKit compositing and DMA-BUF
disabled. It carries no graphics driver and needs none.

### Start a sitting and keep your work

On Home, select **Cybersecurity**, **Calculus BC**, or **Reading, Writing and Math**.
Select **Choose** next to the desired form. Enter a
name or alias, choose standard time, time and a half, or untimed, then press
**Begin**. Practice mode is on by default and permits an early finish. Turn it
off for timed sections that should run to the deadline. Untimed always permits
an early finish. Read the directions before selecting **Start**. A running
clock continues while the app is closed. Return through **Resume**.

Results show keyed responses. Use the criteria to score the written work
on Cybersecurity and Calculus BC forms. SAT practice gives raw counts
for the path taken and excludes unscored questions.
There are no official cut scores, and written scoring is not automatic.

Attempts stay in this app's storage on this device. Before updating or moving
devices, use **Export** on Home and check that the JSON file was saved. Keep it
private. Use **Import an attempt file** to restore an export made for the same
form version. Malformed or unsupported files cannot be restored. If a saved attempt belongs to a changed or unavailable form, export it
for recovery. Resuming requires the original form version.

## The Trainer

The Trainer is short daily practice: questions on the skills that need work, one
after another or in short sets, and a focus sheet for each skill. You can also
choose the skills on a grid. Every answer is explained, and **Progress** shows
whether you get better, what is still weak and which mistakes come back.

The Trainer opens from **Open the Trainer** in the desktop app, and it is also a
separate Android app. Each works on its own. To share progress between the two,
Syncthing, a separate program, copies a folder between your computer and your
phone.

[The Trainer guide](docs/trainer.md) covers installing both, sharing progress,
updating, adding your own questions and removing everything.

A release holds these questions:

<!-- trainer-counts:start -->

| Program | Questions written one by one | Questions made from templates | Focus sheets |
| --- | ---: | ---: | ---: |
| Cybersecurity | 1152 | 1466 | 24 |
| Calculus BC | 1275 | 14017 | 74 |
| SAT Reading and Writing | 1230 | 0 | 10 |
| SAT Math | 684 | 4303 | 20 |

<!-- trainer-counts:end -->

A question made from a template comes in many versions with different values,
and each version counts here.

## Limitations

- **Platform.** The desktop app, which holds the mock exams and the Trainer,
  runs only on Linux x86-64 as an AppImage. The repository also has a static
  development build, but it is not the production app.
- **Android.** The Android app holds the Trainer only. It is for practice:
  mock exams stay on the desktop.
- **Sharing progress.** The apps open no network connection. Syncthing is a
  separate program that you install and set up yourself. Without it, each
  device keeps its own progress.
- **No predicted score.** The Trainer shows which skills need work. It does
  not say what you would get in an exam.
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
- **Graphing.** The built-in graph is a local practice aid. Sampling can miss
  features at some viewing scales, and some expressions cannot be graphed.
  Check results independently when precision matters.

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

### Release the apps

Follow the [app release guide](docs/app-releases.md) to prepare, verify and publish
the Linux and Android downloads. The print rehearsal below uses test content.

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
the material, [NOTICE.md](NOTICE.md) for project and third-party notices,
including what the Android app ships, and the desktop app's **Help** screen for
its bundled library notices.

All rights reserved.
