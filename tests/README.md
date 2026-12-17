# Tests

Owned by milestone A0.1 (repository tooling and checks). Store automated tests for repository tooling here.

`test_content_lint.py` holds the regression tests for `apcy registry check`, `apcy lint safety` and `apcy lint style`. Each test builds a throwaway repository (the real `registry/` config plus `fx-mini`) and runs the command line entry point on seeded content.
