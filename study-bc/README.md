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

## Extend the calculator labs

The Unit 9 garden border in the worksheet and its separate key are a model.
Keep each lab under an existing matching strand heading, so checklist anchors,
strand counts and the existing book inventory stay intact. Connect a hand setup,
a specific offline calculator task and an independent check; give units,
expected interpretation and a common error in the key. Use exact input syntax
and control labels, and state angle mode and graph bounds when relevant. Do not
assume the graph searches polar or parametric paths for intersections: graph an
appropriate Cartesian equation when a root is needed, and justify its meaning.
Numerical outputs and sampled graphs do not replace an analytic argument.

For each new lab, extend the targeted test in
`app/src/calculator/study-bc-labs.test.ts` through the public calculator and
plot exports. Test the exact student rows and the expected graph, point or
number against an independently derived result, including relevant mode and
bounds. For sequence labs verify discrete plotted terms; for derivatives and
integrals use `derivative(expression,at)` and `integral(expression,lower,upper)`
with `x` as the sampled variable. These operations are numerical and may fail
or miss features for other inputs; see [calculator numerics](../docs/app/calculator-numerics.md).
Run the targeted app test, the complete study check and both print proofs above.
