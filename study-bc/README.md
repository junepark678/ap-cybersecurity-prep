# Calculus BC study collection

Open the [study plan](plan.md) to begin. Keep this directory together for offline
reading. The printable PDFs use the same source, and the reference and answer
key are separate files.

## Add a unit

Use the [strand index](../blueprints/calculus-bc/strands.yaml) for labels and scope.
Create four Markdown files named `unit-N.md` under `guides`, `practice`, `answers`
and `reference`. Start each file with one title.

- Start the guide with a link to the reference and a **Prerequisites** section.
  Add a second-level heading for each strand using its exact index label. Put
  the lessons in prerequisite order. Under each strand, introduce the concept
  and include **Worked example**, **Why it works** and **Error check** as
  third-level headings. Link to that strand's practice heading.
- Use the same strand headings in the same order on the worksheet and the key.
  Give each strand one original prompt and a worked solution in the key.
  Link the key from the worksheet introduction.
- Use relative links and the repository's `\(...\)` and `\[...\]` math delimiters.
  For a diagram, put an SVG in `assets/`, give it alternative text and describe
  the information students need in the surrounding prose.

From the repository root, run the commands below. The first writes the checklist
from the strand inventory and the complete units on disk. The second validates
the collection and prints its current coverage. Use the third to require every
strand once all units are ready.

```sh
uv run apcy study-bc write-checklist
uv run apcy study-bc check
uv run apcy study-bc check --complete
```

## Add a calculator lab

Use the Unit 9 [worksheet lab](practice/unit-9.md#area-between-polar-curves) and
its worked key as a template. Add a bold lab title within the worksheet's relevant
strand, and put the derivation, numerical checks and common mistakes under the
same strand in the separate key. The level-two headings continue to match the
strand inventory. Start from a hand prediction or setup, give exact app inputs,
and ask students to interpret each output with units. Give a paper route using
the same model for students without a calculator build.

Put the static expression rows in fenced `text` blocks in the order students
enter them. The browser tests read the inputs directly from all ten worksheets
and use the public Calculator controls. In Unit 9 the displayed roots become
the integration bounds. For each new lab, use the same controls in
[study-bc-calculator.spec.ts](../app/e2e/study-bc-calculator.spec.ts) and compare
the points or row result with values derived independently of the app.
Allow for the displayed precision: a point shows five digits. For a sequence,
the test shows how to type `seq(1-1/2^n,n,1,5)` as a whole row and read the
point at `n=3` to see `0.875`. For a
numerical derivative, it checks the scalar row `derivative(x^2+1,2)` against
`4`. Integration uses `integral(expression,lower,upper)`. Write the
expression in `x` even when the worksheet uses another variable.

From `app/`, build once and run the focused test. Use the existing locked
dependencies and an installed Playwright Chromium.

```sh
pnpm install --frozen-lockfile
pnpm build
pnpm exec playwright install chromium
pnpm exec playwright test study-bc-calculator.spec.ts --project chromium-file
```

The checked entry is the development calculator gallery, which runs from local
files after the build. The file project guards against non-file requests.
In a sitting a section without graphing has no graph. The graph marks the
points of the row being written: a sequence's terms, and a Cartesian row's
roots, turns and crossings. A polar path has none, so use a value row for a
radius and a Cartesian row for point search, as the Unit 9 lab does with the
radial difference. Point search samples the current view. Derivatives and integrals give numerical estimates, so check
the domain and use a hand result or an independent bound when designing a task.
Keep the whole-number range of `seq` within 500 terms.

## Print and verify

Use the [repository PDF toolchain](../docs/pdf.md). Put the proof outside the
checkout and keep the PDFs together so the links resolve locally. Open `plan.pdf`
first, or open a unit's reference PDF by itself. Each unit's worksheet and answer
key can be printed independently; the key stays separate so students can attempt
the practice before checking their work.

```sh
proof_dir=$(mktemp -d "$HOME/.cache/calculus-bc-proof.XXXXXX")
mkdir "$proof_dir/tmp"
export TMPDIR="$proof_dir/tmp"
uv run apcy study-bc render -o "$proof_dir/pdf"
uv run apcy study-bc render -o "$proof_dir/pdf" --check
```

Add `--paper letter` to both commands for Letter and use a separate output
directory for that size. The checker inspects the generated files for valid
destinations, text bounds, font embedding and source and page hashes.
