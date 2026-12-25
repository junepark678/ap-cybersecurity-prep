# Registry

Store project registries and registered check gates here.

- `scenarios.yaml` assigns fictional artifacts to namespaces (`exam-1` to `exam-5`, `study`, `fixtures`). Every namespace lists all nine categories; a category may be empty. The schema is `schemas/registry.schema.json`.
- `trainer` (Calculus BC and SAT Trainer text) lists settings, objects and people, and `trainer-u1` to `trainer-u5` (one for each Cybersecurity unit) list all nine. In `trainer`, another namespace's one-word personal name and the ordinary words on the real-organization list pass. Every `trainer-uN` may use common accounts such as `root` and log names such as `access.log` without listing them. Both word sets are in `tools/apcy/content_lint.py`.
- `real-orgs-denylist.txt`, `absolute-words.txt`, `production-words.txt`, `file-extensions.txt`, `tld-extensions.txt` and `course-phrases.txt` are the word lists the content gates read. One entry per line, `#` for comments.
- `gates.txt` lists the commands `make check` runs, one per line.

Run `uv run apcy registry check` for the schema and ownership checks and `uv run apcy lint safety` / `uv run apcy lint style` for the content gates. What each gate checks is described in `docs/contracts.md`, section Scenario registry and content lint.

Also here: `dupe-waivers.yaml`, the reviewed exceptions for the near-duplicate gate (A0.7, see `docs/dupes.md`).
