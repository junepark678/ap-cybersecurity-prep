"""Question templates, one module each under `<program>/`, and what the other Trainer tools take.

`variants(skill)` returns every variant of every template of one skill, in id order, each a mapping
in the item shape of `schemas/trainer-item.schema.json` (without the top-level `skill`): `id` is
`<skill>-t<k><e|m|h>-<001..040>` and `rev` is the template's `VERSION`. The same template version
gives the same mappings on every run. A skill without templates gives an empty list.

Hand-written items name their machine checks in the `CHECKS` of a template module, or, for a skill
without templates, of a module whose name starts with `_`: such a module is not read as a template.

`only` names the skills a command was asked for: the templates of no other skill are then built.

A template with a variant that fails gives no variants at all; `failures()` names each fault, and
`authors(skill)` says who wrote each template. The whole set is generated and proved once per
process (`apcy.trainer.template` also keeps each proved template on disk).
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

from apcy.trainer import template as engine

ROOT = engine.TEMPLATE_ROOT


@lru_cache(maxsize=4)
def _build(root: Path, _sources: tuple, only: frozenset[str] | None) -> engine.Build:
    cache = engine.CACHE_DIR if root == engine.TEMPLATE_ROOT else None
    return engine.build(only, root=root, cache=cache)


def _built(only: frozenset[str] | None = None) -> engine.Build:
    stamps = ((path, path.stat()) for path in sorted(ROOT.rglob("*.py")))
    sources = tuple((path, stat.st_mtime_ns, stat.st_size) for path, stat in stamps)
    return _build(ROOT, sources, only)


def failures(only: frozenset[str] | None = None) -> list[engine.Failure]:
    return _built(only).failures


def variants(skill: str, only: frozenset[str] | None = None) -> list[dict[str, Any]]:
    built = _built(only)
    broken = {failure.template for failure in built.failures if failure.skill == skill}
    rows = [
        {name: value for name, value in item.items() if name != "skill"}
        for item in built.variants.get(skill, [])
        if item["id"].removeprefix(f"{skill}-").split("-")[0][:-1] not in broken
    ]
    return sorted(rows, key=lambda item: item["id"])


def authors(skill: str, only: frozenset[str] | None = None) -> dict[str, str]:
    """Template key -> the author named by the template."""
    return _built(only).authors.get(skill, {})
