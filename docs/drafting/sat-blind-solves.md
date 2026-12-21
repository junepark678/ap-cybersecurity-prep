# SAT blind solves for one module

Run the commands from the repository root with the module's complete source records and current
`drafts.yaml` rows. The packet follows the blueprint order and includes every reserved question.
Use the same workflow for each completed module. The packet command refuses an incomplete module;
at the tooling base, `r1`, `r2-lower`, `r2-upper` and `m1` are complete, while the two `m2` modules
are still in progress.

## Give each solver a separate packet

Set `SAT_SOLVER_A` and `SAT_SOLVER_B` to the actual versioned model IDs from the shared model
registry. Use two different lines from GPT Luna, Terra, Sol or Astra. Terra is available after the
shared registry registers it. A solver's line must be different from every original and draft
author line in that module.

```sh
export TMPDIR="$(mktemp -d "/home/$(id -un)/sat-solves.XXXXXX")"
uv run apcy blueprint sat packet sat-1 m1 --model "$SAT_SOLVER_A" -o "$TMPDIR/packet-a"
uv run apcy blueprint sat packet sat-1 m1 --model "$SAT_SOLVER_B" -o "$TMPDIR/packet-b"
```

Give each solver only its own packet, from a neutrally named folder outside the checkout.
`questions.md` contains the student prompts, options, stimuli and tool policy. Any figures are
linked as SVGs with accessible descriptions. Math packets also include a reference sheet.
`solver-instructions.md` states the neutral YAML return format and limits, allowed fields and issue
kinds, timing labels, signature and material boundary. The packet hash binds these instructions,
and the manifest hashes every file it ships. Keep the blank table intact and have the solver fill
a copy. Assign the solves independently, with the same permitted offline tools and original
repository material. Use an offline scientific or graphing calculator without CAS or direct Desmos.

Each solver fills every numbered row using the answer format in the packet. Quote the YAML
`answer` value, including integers and decimals. Put the letter A through D for a choice or
the actual entry for a numeric response. Give concise `reasoning`, integer `elapsed_seconds`
from 1 to 7200, a `time_kind` of `measured` or `estimated`, and a `blind_band` of `easy`,
`medium` or `hard`. Use `issues: []` when there are no issues. Otherwise each issue has a
`kind` and short `detail`. The permitted kinds are `ambiguity`, `accessibility`, `clue`,
`duplicate`, `figure`, `scope`, `time` and `other`. The solver signs by putting its actual
model ID in `signature.model` and attests to solving independently from the packet with
`signature.blind: true`. Keep the original packet SHA-256 on the returned table.

## Seal the returns, then compare

Save each returned table outside the checkout, for example as `return-a.yaml` and
`return-b.yaml` under the working directory above. Run `seal` separately for each return.

```sh
seal_a=$(uv run apcy blueprint sat seal sat-1 m1 --model "$SAT_SOLVER_A" \
  --answers "$TMPDIR/return-a.yaml" --store "$TMPDIR/sealed")
seal_b=$(uv run apcy blueprint sat seal sat-1 m1 --model "$SAT_SOLVER_B" \
  --answers "$TMPDIR/return-b.yaml" --store "$TMPDIR/sealed")

uv run apcy blueprint sat compare sat-1 m1 --seals "$seal_a" "$seal_b" \
  -o "$TMPDIR/comparison.json"
uv run apcy blueprint sat import-solves sat-1 m1 --seals "$seal_a" "$seal_b" \
  -o "$TMPDIR/draft-solves.json"
```

Each seal publishes the verbatim signed YAML and its metadata together under the external store.
The command refuses to overwrite an existing seal for the same source and solver line. Keep both
files together. Comparison revalidates both complete tables against the current packet, item and
slot hashes and registered identities before grading either table. It rejects complete normalized
duplicates of answer records across the two returns regardless of row order or signature metadata;
identical choices can still be independent when their reasoning or other answer records differ. If
the question source or slot
policy changes, obtain new solves of the current packet. Numeric comparison uses the app's
TypeScript grader and requires the Node version declared in `app/package.json`.

Keep the comparison private. It gives each solver's answer, reasoning, elapsed time and its kind,
blind band, issue flags and agreement with the author key, alongside the planned band and target
time. `has_other_family` reports whether either solver's provider family differs from the draft
author's. A later reviewer applies the draft ledger's family and adjudication rules. The
`import-solves` output carries per-item solve arrays in the draft schema's shape, with item and
slot hashes, comparison hash and time labels for the handoff. It retains disagreements and leaves
ledger status and approval decisions to adjudication.

The signature is a solver attestation. File hashes verify the captured bytes and their source
binding. The procedure depends on the operator keeping author material and the other return
private until both seals are saved. The tools leave collection, final `checks.yaml`, printing
and form assembly to the subsequent review work.
