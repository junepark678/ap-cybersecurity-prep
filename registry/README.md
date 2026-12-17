# Registry

Store project registries and registered check gates here. `scenarios.yaml` assigns fictional artifacts to namespaces; the minimal schema is documented in `schemas/registry.schema.json`. Every category is a list of literal names or values. Empty categories are valid. `exam-1` through `exam-5`, `study`, and `fixtures` are separate namespaces.

Run `uv run apcy registry check` to check ownership and `uv run apcy lint safety` / `uv run apcy lint style` for the content gates.
