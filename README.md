# AP Cybersecurity Prep

Start with the [study plan](study/plan.md). Pick a topic on the
[checklist](study/checklist.md), read its guide, then try the linked worksheet
before opening the answers. The [study index](study/README.md) also lists the
reference sheets, glossary and extra practice sets. Keep the `study/` folder
together to use its Markdown files and diagrams offline.

**For a full practice sitting, [print the pilot](#print-the-pilot).**
The print instructions use `exam-1`. Each draft with a print manifest has
build instructions in its own README.
The [release catalogue](exams/released.yaml) is empty, so there is no released
exam to start in the app. The [development app](app/README.md) uses test
fixtures to exercise timing, review, written responses and local saves.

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
| Forms in the release catalogue | 0 |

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

This checkout includes the [desktop shell source](app/src-tauri/) and
[native verification record](docs/app/native-verification.md). No installer
is cleared for distribution. The static `dist/` folder is for development
and tests only. The following instructions apply
when you have a [desktop build](docs/decisions/0002-tauri-desktop-shell.md)
with exams included. Install from a trusted source before going offline.

### macOS Gatekeeper

Open the disk image, drag **Practice Exam** to Applications and open it there.
The planned build is ad-hoc signed and not notarized. Gatekeeper may block
first launch. If you trust the file and your device policy allows it, look
for **Open Anyway** in System Settings → Privacy & Security. Intel Macs remain
untested.

### Windows SmartScreen

Open the `.exe` installer. SmartScreen may warn about an unknown publisher
because the installer is unsigned. Check the file's origin before continuing.
If you trust it and your device permits it, select **More info** and then
**Run anyway**. Open **Practice Exam** from Start after installation.

### Windows WebView2

Windows 11 includes the WebView2 runtime. The installer's bootstrapper
downloads and installs WebView2 only if it is missing. Only that step needs
a network connection. The app uses the exam files on your device.

### Linux AppImage and Debian package

In the AppImage file's properties, allow it to run as a program, then open
it. It includes WebKitGTK, so it runs on hosts without WebKitGTK installed.
Alternatively, open the `.deb` in your package manager and install
`libwebkit2gtk-4.1-0` and `libgtk-3-0` with it. Open **Practice Exam** from
the applications menu. Use a single window, especially on systems without
a D-Bus session bus, where another instance can start.

### Linux DMA-BUF workaround

If the window is blank or crashes on an NVIDIA or Wayland setup, try opening
the app from a terminal. Put `WEBKIT_DISABLE_DMABUF_RENDERER=1` followed by
a space before the path to the executable. This applies to that launch only.
The app never sets it.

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
