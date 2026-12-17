# Tools

Owned by milestone A0.1 (repository tooling and checks). Python repository tooling lives in the `apcy` package here.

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

Blueprint commands (A0.6): `apcy blueprint check` enforces the rules of `docs/drafting/blueprint-rules.md` on
`blueprints/exam-N.yaml` and across the batch, `apcy blueprint conform <exam-dir>` holds drafted items to their
slots, and `apcy keys check <exam-dir>` enforces the answer-key rules. The rule values are in
`tools/apcy/blueprint_constants.py` (one file, each value marked as stated, an R6 assumption, a ruling or derived);
the rules are in `blueprint.py` and `keyrules.py`, the drafted-exam checks in `drafted.py`. All three are build-time
tooling and never reach the exam app. Details are in `docs/contracts.md` (Blueprints).

Known limitations (study guides are our own agent-written notes, so these are accepted):

- A link reference definition placed between a paired `runnable` and `expected-output`
  fence is not treated as an intervening block, so the pair is still accepted.
- Marker-shaped content on the last line of an unterminated fence (for example a bare
  closing-fence run) can make the unterminated check misjudge that fence as closed.

Answer-key verification is `apcy verify <exam-dir>` (code in `tools/apcy/verify/`, guide in
`docs/drafting/verify-hooks.md`). An item with `verification.kind: computed` names a hook that
receives the printed item (stem, stimulus blocks, options in printed order, never the key) and
says which options satisfy the question's predicate; exactly one must, and it must be the key.
Helper libraries (`firewall`, `permissions`, `hashes`, `addresses`, `logs`, `keys`) live in
`tools/apcy/verify/helpers/` with unit tests. It is build-time tooling: nothing in it is imported
by or bundled into the app.

Drill commands (A6.8) are `apcy drills kinds`, `apcy drills generate --kind <k> --seed <n>
--count <m>` and `apcy drills build [--check]` (code in `tools/apcy/drills/`, guide in
`docs/study/drills.md`). Each kind's judge reads only the printed problem and asks the
`verify/helpers` libraries which option is correct; the generator keeps a problem only when
exactly one is, and redraws degenerate draws. Output passes the `study` namespace, safety and
inertness checks in memory before it is written.
