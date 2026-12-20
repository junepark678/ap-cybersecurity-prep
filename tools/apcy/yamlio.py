"""Strict YAML and JSON loading for canonical records.

Differences from plain ``yaml.safe_load``:

* a repeated mapping key is an error (PyYAML silently keeps the last one);
* only lowercase ``true`` and ``false`` are booleans, so a bare ``no`` or ``on`` stays a string;
* integers are plain decimals and there are no floats, so ``12:30``, ``0777`` and a topic code such
  as ``2.10`` stay exactly as written;
* timestamps are not parsed, they stay strings.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import yaml
from yaml.constructor import ConstructorError

_BOOL = re.compile(r"^(?:true|false)$")
_INT = re.compile(r"^-?(?:0|[1-9][0-9]*)$")
_DROPPED_TAGS = {
    "tag:yaml.org,2002:bool",
    "tag:yaml.org,2002:int",
    "tag:yaml.org,2002:float",
    "tag:yaml.org,2002:timestamp",
}


class LoadError(Exception):
    """A file could not be parsed into data."""

    def __init__(self, path: Path | str, message: str, line: int | None = None) -> None:
        self.path = str(path)
        self.line = line
        self.message = message
        where = f"{self.path}:{line}" if line else self.path
        super().__init__(f"{where}: {message}")


class StrictLoader(yaml.SafeLoader):
    """SafeLoader with duplicate-key detection and conservative scalar typing."""


def _install_resolvers() -> None:
    table: dict[str, list[tuple[str, re.Pattern[str]]]] = {}
    for first, entries in yaml.SafeLoader.yaml_implicit_resolvers.items():
        kept = [(tag, rx) for tag, rx in entries if tag not in _DROPPED_TAGS]
        if kept:
            table[first] = kept
    StrictLoader.yaml_implicit_resolvers = table
    StrictLoader.add_implicit_resolver("tag:yaml.org,2002:bool", _BOOL, list("tf"))
    StrictLoader.add_implicit_resolver("tag:yaml.org,2002:int", _INT, list("-0123456789"))


_install_resolvers()


def _construct_int(loader: StrictLoader, node: yaml.Node) -> int:
    return int(loader.construct_scalar(node))  # type: ignore[arg-type]


def _construct_bool(loader: StrictLoader, node: yaml.Node) -> bool:
    return loader.construct_scalar(node) == "true"  # type: ignore[arg-type]


def _construct_mapping(loader: StrictLoader, node: yaml.MappingNode) -> dict[Any, Any]:
    loader.flatten_mapping(node)
    mapping: dict[Any, Any] = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=True)
        try:
            hash(key)
        except TypeError as error:
            raise ConstructorError(
                "while constructing a mapping",
                node.start_mark,
                "found an unhashable key",
                key_node.start_mark,
            ) from error
        if key in mapping:
            raise ConstructorError(
                "while constructing a mapping",
                node.start_mark,
                f"found a repeated key {key!r}",
                key_node.start_mark,
            )
        mapping[key] = loader.construct_object(value_node, deep=True)
    return mapping


StrictLoader.add_constructor("tag:yaml.org,2002:int", _construct_int)
StrictLoader.add_constructor("tag:yaml.org,2002:bool", _construct_bool)
StrictLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _construct_mapping)


def load_yaml_text(text: str, path: Path | str = "<string>") -> Any:
    try:
        return yaml.load(text, Loader=StrictLoader)  # noqa: S506 - StrictLoader is a SafeLoader
    except yaml.YAMLError as error:
        mark = getattr(error, "problem_mark", None)
        line = mark.line + 1 if mark is not None else None
        problem = getattr(error, "problem", None) or str(error)
        raise LoadError(path, f"YAML error: {problem}", line) from error
    except (ValueError, TypeError, OverflowError, RecursionError) as error:
        # a constructor that rejects its scalar (`!!int abc`) raises a plain Python error
        raise LoadError(path, f"YAML error: cannot construct a value ({error})") from error


def load_yaml(path: Path) -> Any:
    return load_yaml_text(_read(path), path)


def _json_pairs(path: Path | str):
    def hook(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in pairs:
            if key in result:
                raise LoadError(path, f"JSON error: repeated key {key!r}")
            result[key] = value
        return result

    return hook


def _reject_constant(path: Path | str):
    def hook(name: str) -> Any:
        raise LoadError(path, f"JSON error: {name} is not allowed")

    return hook


def load_json_text(text: str, path: Path | str = "<string>") -> Any:
    try:
        return json.loads(
            text, object_pairs_hook=_json_pairs(path), parse_constant=_reject_constant(path)
        )
    except json.JSONDecodeError as error:
        raise LoadError(path, f"JSON error: {error.msg}", error.lineno) from error


def load_json(path: Path) -> Any:
    return load_json_text(_read(path), path)


def load_any(path: Path) -> Any:
    if path.suffix == ".json":
        return load_json(path)
    return load_yaml(path)


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        raise LoadError(path, f"cannot read file: {error}") from error
