# Tools

Owned by milestone A0.1 (repository tooling and checks). Python repository tooling lives in the `apcy` package here.

Study guide commands are `apcy study lint`, `apcy study coverage`, and
`apcy study run-examples`. Runnable examples use isolated temporary directories
and one allow-listed command per line. Example output comparison replaces
ISO-style dates, conventional `stat` date stamps, and the current account name
with `<date>` and `<owner>` before comparison. Output mismatches include a
unified diff.
