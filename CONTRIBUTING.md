# Contributing

This repository uses Python 3.12 managed with uv. Install the locked environment and run the full local checks:

```sh
make setup
make check
git status --porcelain
```

Before pushing, a delegate runs exactly `make setup && make check && git status --porcelain` and confirms the last command prints no output. `make check` runs Ruff, pytest, and each registered gate from `registry/gates.txt` as gates are introduced.

Use focused commits with the relevant issue number in the subject (for example, `Add repository skeleton (#2)`). Push the issue branch to origin. Follow the issue's PR instructions; do not combine unrelated issue scopes.

Delegates stay within their assigned issue, do not create subdelegates unless specifically asked, and report unresolved judgment calls instead of choosing. Use editor tools to write files; do not use shell heredocs or interactive `rm` prompts.
