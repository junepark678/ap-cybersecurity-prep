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


def normalize_location(text: str) -> str:
    """A location with its whitespace collapsed; the comparison is otherwise exact."""
    return " ".join(text.split())


def applies_to(entry: dict[str, Any], command: str | None) -> bool:
    """An expectation entry applies to every command unless it names `commands`."""
    return command is None or command in entry.get("commands", [command])


def check_expectation(
    case: dict[str, Any], violations: list[Any], command: str | None = None
) -> list[str]:
    """Problems with how the violations meet the case's expectation; empty when it is met.

    Rule and location must both match exactly (locations after whitespace normalisation): every
    expected pair must be reported, and unless the case says `exact: false` nothing else may be.
    A case that runs several commands is checked once per command, with `command` set, and an
    entry with a `commands` list applies only to those commands.
    """
    wanted = {
        (entry["rule"], normalize_location(entry["where"]))
        for entry in case["expect"]
        if applies_to(entry, command)
    }
    got = {(v.rule, normalize_location(v.where)) for v in violations}
    label = f" ({command})" if command else ""
    problems = [
        f"no {rule!r} diagnostic at {where!r}{label}" for rule, where in sorted(wanted - got)
    ]
    if case.get("exact", True):
        problems += [
            f"unexpected {rule!r} diagnostic at {where!r}{label}"
            for rule, where in sorted(got - wanted)
        ]
    return problems


DIAGNOSTIC = re.compile(r"^(?P<where>.*): (?P<rule>[^:]+): measured ")


def parse_diagnostics(text: str) -> list[tuple[str, str]]:
    """The (rule, location) pairs of the `<where>: <rule>: measured ...` lines of command output."""
    pairs = []
    for line in text.splitlines():
        match = DIAGNOSTIC.match(line)
        if match:
            pairs.append((match["rule"], normalize_location(match["where"])))
    return pairs


def check_command_output(
    case: dict[str, Any], stderr: str, command: str | None = None
) -> list[str]:
    """`check_expectation` for the diagnostics a command line printed."""

    class Printed:
        def __init__(self, rule: str, where: str) -> None:
            self.rule, self.where = rule, where

    return check_expectation(case, [Printed(r, w) for r, w in parse_diagnostics(stderr)], command)
