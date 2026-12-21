"""Common author-side machine-check helpers for Calculus BC forms 1–5."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path
from typing import Any

import yaml
from apcy import bc_items


class CheckFailure(AssertionError):
    """A recomputation disagrees with the item."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise CheckFailure(message)


def _form_items(item_id: str) -> Path:
    """Resolve an item by its full id without changing global paths or import state."""
    parts = item_id.split("-")
    if len(parts) < 3 or parts[0] != "bc" or parts[1] not in {str(n) for n in range(1, 6)}:
        raise ValueError(f"not a full Calculus BC item id: {item_id!r}")
    return Path("items/calculus-bc") / f"bc-{parts[1]}"


def load(item_id: str) -> dict[str, Any]:
    """Load a full item id from its form directory."""
    return yaml.safe_load((_form_items(item_id) / f"{item_id}.yaml").read_text(encoding="utf-8"))


def spec_of(item: dict[str, Any]) -> dict[str, Any]:
    """Load the figure spec referenced by an item."""
    path = _form_items(item["id"]) / item["figure"]["spec"]
    return yaml.safe_load(path.read_text(encoding="utf-8"))


Binding = tuple[str, str, str]


def bound(kind: str, text: str, at: str = "") -> Binding:
    return (kind, at, text)


def inputs(
    item: dict[str, Any],
    *names: str,
    task: str,
    bindings: list[Binding],
    items_root: Path | None = None,
) -> list[Fraction]:
    """Validate input roles and return selected params as exact fractions."""
    form_items = items_root or _form_items(item["id"])
    problems = bc_items.param_problems(item, form_items)
    need(not problems, "; ".join(f"{p.where}: {p.measured}" for p in problems))
    need(item["task"] == task, f"the task is {item['task']!r}, not {task!r}")
    have = sorted((b["in"], b.get("at", ""), b["text"]) for b in item["bindings"])
    need(have == sorted(bindings), f"the bindings differ from the ones this check reads: {have}")
    values = bc_items.param_values(item)
    missing = [name for name in names if name not in values]
    need(not missing, f"{item['id']} has no param {', '.join(missing)}")
    return [values[name] for name in names]
