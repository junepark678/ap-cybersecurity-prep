"""Mutation records for the Calculus BC fixtures.

A fixture is a YAML file `{base, edits: [{op, path, value}], expect: [{rule, where}]}`. `base` names
the record the edits start from, the edits change a deep copy of it, and `expect` lists the
diagnostics the changed record must produce (and, unless `exact: false`, no others).

A path is dotted keys; a list element is chosen by index `slots[3]` or by a field `slots[number=3]`.
`set` replaces (or adds) the value at the path; `delete` removes it.
"""

from __future__ import annotations

import copy
import re
from pathlib import Path
from typing import Any

from apcy.yamlio import load_yaml

SEGMENT = re.compile(r"^([A-Za-z_][A-Za-z0-9_-]*)(?:\[([^\]]+)\])?$")


def _select(items: list[Any], selector: str) -> int:
    if selector.isdigit():
        return int(selector)
    field, _, value = selector.partition("=")
    wanted: Any = int(value) if value.isdigit() else value
    for index, item in enumerate(items):
        if isinstance(item, dict) and item.get(field) == wanted:
            return index
    raise KeyError(f"no element with {selector}")


def _walk(root: Any, path: str) -> tuple[Any, Any]:
    """The container and the key (or list index) a path ends at."""
    segments = path.split(".")
    node = root
    for position, segment in enumerate(segments):
        match = SEGMENT.match(segment)
        if match is None:
            raise ValueError(f"bad path segment {segment!r} in {path!r}")
        key, selector = match.groups()
        last = position == len(segments) - 1
        if selector is None:
            if last:
                return node, key
            node = node[key]
            continue
        items = node[key]
        index = _select(items, selector)
        if last:
            return items, index
        node = items[index]
    raise ValueError(f"empty path {path!r}")


def _substitute(value: Any, context: dict[str, str]) -> Any:
    """Replace every string equal to a `$name` token of the context (deeply)."""
    if isinstance(value, str):
        return context.get(value, value)
    if isinstance(value, list):
        return [_substitute(item, context) for item in value]
    if isinstance(value, dict):
        return {key: _substitute(item, context) for key, item in value.items()}
    return value


def apply_edits(
    base: Any, edits: list[dict[str, Any]], context: dict[str, str] | None = None
) -> Any:
    """The base with the edits applied. A value equal to a key of `context` (for example
    `$blueprint_sha256`) is replaced by the context's value, for facts the fixture cannot hold."""
    data = copy.deepcopy(base)
    for edit in edits:
        container, key = _walk(data, edit["path"])
        if edit["op"] == "set":
            value = _substitute(copy.deepcopy(edit["value"]), context or {})
            if isinstance(container, list) and key == len(container):
                container.append(value)  # `set` at one past the end appends
            else:
                container[key] = value
        elif edit["op"] == "delete":
            del container[key]
        else:
            raise ValueError(f"unknown op {edit['op']!r}")
    return data


def load_cases(directory: Path) -> list[tuple[str, dict[str, Any]]]:
    return [(path.stem, load_yaml(path)) for path in sorted(directory.glob("*.yaml"))]


def check_expectation(case: dict[str, Any], violations: list[Any]) -> list[str]:
    """Problems with how the violations meet the case's expectation; empty when it is met."""
    problems: list[str] = []
    expected = case["expect"]
    got_rules = {v.rule for v in violations}
    want_rules = {e["rule"] for e in expected}
    if case.get("exact", True) and got_rules != want_rules:
        problems.append(f"rules {sorted(got_rules)} != expected {sorted(want_rules)}")
    for entry in expected:
        hits = [v for v in violations if v.rule == entry["rule"] and entry["where"] in v.where]
        if not hits:
            problems.append(f"no {entry['rule']!r} diagnostic at {entry['where']!r}")
    return problems
