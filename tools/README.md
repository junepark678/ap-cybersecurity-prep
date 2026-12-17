# Tools

Owned by milestone A0.1 (repository tooling and checks). Python repository tooling lives in the `apcy` package here.

## Bank duplicate gate

`uv run apcy dupes` reads authored YAML records under `exams/` and
`study/drills/`. It excludes `exams/fixtures/` by default because the contract
fixtures deliberately repeat placeholder text. Pass bank directories explicitly
to inspect them. The gate reads exam `items/*.yaml`, shared `stimuli/*.yaml`
and `frq.yaml` records. Drill YAML uses the item contract with `bank: drill`.
Use `--cross-bank` to restrict duplicate checks to drill–exam pairs.

The gate writes `build/dupes.md` and advisory `build/leaks.md`. The duplicate
report uses exact Jaccard scores over normalized word 5-gram sets, with MinHash
and a prefix index for complete threshold recall. Scores of at least 0.5 are
reported. Scores of at least 0.7, equal normalized option sets, and same-LO
fingerprints with at least three equal parts fail. All FRQ parts participate
individually, including their sources and each assessed LO.

Answer leak candidates use whole normalized key text or distinctive six-word
windows from explanations. An explanation window must have at least four
distinct alphabetic words of four or more characters and appear in only one
item's explanation within the exam. Leak comparisons use the visible fields
of other questions and FRQ parts from that exam.

List intentional duplicate pairs under `waivers` in
`registry/dupe-waivers.yaml`. Each entry has a `pair` list holding exactly
two record IDs and a non-blank `reason`. FRQ IDs use the form
`<exam>-frq-<part label>`. The optional scenario name input is
`registry/scenario-names.yaml`, a mapping with a `names` list of names to
strip. This adapter can be pointed at another file with `--scenarios`.

Study guide commands are `apcy study lint`, `apcy study coverage`, and
`apcy study run-examples`. Runnable examples use isolated temporary directories
and one allow-listed command per line. Example output comparison replaces
ISO-style dates, conventional `stat` date stamps, and the current account name
with `<date>` and `<owner>` before comparison. Output mismatches include a
unified diff.

Markdown is parsed with markdown-it-py (CommonMark) once per guide; fences, headings,
links, images, reference definitions and fragment targets all come from that token
stream. Fragment targets use GitHub heading slugs (exact, lowercase). A runnable fence
must be immediately followed, ignoring blank lines, by its `expected-output` fence in the
same container.

Runnable commands follow a closed grammar in `tools/apcy/example_grammar.py`: exact
subcommands and flags per executable (`openssl` only `enc`, `dgst`, `genrsa`, `rsa`,
`pkeyutl` and `rand` forms). Every filename must be a plain relative name inside the
temporary directory (no leading `-`, no absolute path, no `..`, no symlink escape). A
whole block is validated before any command in it runs.

Known limitations (study guides are our own agent-written notes, so these are accepted):

- A link reference definition placed between a paired `runnable` and `expected-output`
  fence is not treated as an intervening block, so the pair is still accepted.
- Marker-shaped content on the last line of an unterminated fence (for example a bare
  closing-fence run) can make the unterminated check misjudge that fence as closed.
