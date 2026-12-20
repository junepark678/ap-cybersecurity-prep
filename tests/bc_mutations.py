"""Mutants of a Calculus BC item record for the D3 guard (decision log #336, second round).

Every number the student reads in the stem, in the options and in the figure's mathematics is
replaced, one occurrence at a time, by a number that is no param (`777`) and by the value of every
other param, so a changed level, a collision with a number the table already holds, or an extra
term in a formula are all tried. Every pair of params with different values is swapped. Each
mutant must be refused by the validator (`bc_items.param_problems`; options are checked by the
machine check only) and by the machine check of the item.
"""

from __future__ import annotations

import copy
import itertools
from collections.abc import Iterator
from fractions import Fraction
from typing import Any

from apcy import bc_items

Path = tuple[Any, ...]
FRESH = "777"


def _get(data: Any, path: Path) -> Any:
    for part in path:
        data = data[part]
    return data


def _set(data: Any, path: Path, value: str) -> None:
    _get(data, path[:-1])[path[-1]] = value


def stem_paths(item: dict[str, Any]) -> list[Path]:
    paths: list[Path] = []
    for b, block in enumerate(item["stem"]):
        if block["type"] == "paragraph":
            paths.append(("stem", b, "text"))
        elif block["type"] in ("math-inline", "math-display"):
            paths.append(("stem", b, "tex"))
        elif block["type"] == "table":
            paths += [("stem", b, "columns", i) for i in range(len(block["columns"]))]
            for r, row in enumerate(block["rows"]):
                paths += [("stem", b, "rows", r, c) for c in range(len(row))]
    return paths


def option_paths(item: dict[str, Any]) -> list[Path]:
    return [("options", letter) for letter in item["options"]]


def figure_labels(spec: dict[str, Any] | None) -> list[str]:
    return list(bc_items.figure_input_map(spec)) if spec else []


def set_figure_input(spec: dict[str, Any], label: str, text: str) -> None:
    part, *rest = label.split(".")
    if part == "curves":
        curve = next(c for c in spec["curves"] if c["id"] == rest[0])
        curve["expr"] = text
    elif part == "polar" and rest[0] == "theta":
        spec["polar"]["theta"][int(rest[1])] = text
    else:
        spec[part][rest[0]] = text


def candidates(item: dict[str, Any], own: str) -> list[str]:
    """The numbers a token is replaced by: one that is no param, and each param's value."""
    values = {bc_items.number_text(abs(v)) for v in bc_items.param_values(item).values()}
    return [c for c in [FRESH, *sorted(values)] if c != own]


def _replace_tokens(text: str, item: dict[str, Any]) -> Iterator[tuple[str, str]]:
    for match in bc_items.NUMBER_TOKEN.finditer(text):
        for new in candidates(item, match.group(0)):
            yield (
                f"{match.group(0)} -> {new} at {match.start()}",
                (text[: match.start()] + new + text[match.end() :]),
            )


Mutant = tuple[str, dict[str, Any], "dict[str, Any] | None"]


def mutants(
    item: dict[str, Any], spec: dict[str, Any] | None, *, options: bool
) -> Iterator[Mutant]:
    """(label, mutated item, mutated figure spec or None)."""
    for path in stem_paths(item) + (option_paths(item) if options else []):
        for label, text in _replace_tokens(_get(item, path), item):
            changed = copy.deepcopy(item)
            _set(changed, path, text)
            yield f"{'.'.join(map(str, path))}: {label}", changed, spec
    for at, text in (bc_items.figure_input_map(spec) if spec else {}).items():
        for label, new in _replace_tokens(text, item):
            changed_spec = copy.deepcopy(spec)
            set_figure_input(changed_spec, at, new)
            yield f"figure {at}: {label}", item, changed_spec
    names = sorted(item["params"])
    for first, second in itertools.combinations(names, 2):
        a, b = item["params"][first], item["params"][second]
        if Fraction(str(a)) == Fraction(str(b)):
            continue
        swapped = copy.deepcopy(item)
        swapped["params"][first], swapped["params"][second] = b, a
        yield f"swap {first} and {second}", swapped, spec
