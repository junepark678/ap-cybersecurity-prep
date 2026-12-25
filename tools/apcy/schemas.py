"""Load the JSON Schemas under schemas/ and report violations as readable field paths."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT202012

SCHEMA_VERSION = 1
SCHEMA_NAMES = (
    "blueprint",
    "blueprint-vocab",
    "bc-blueprint",
    "bc-checks",
    "bc-figure",
    "bc-frq",
    "bc-item",
    "bc-profile-expectation",
    "bc-projection",
    "bc-strands",
    "sat-authored",
    "sat-figure",
    "sat-item",
    "sat-review-drafts",
    "sat-blueprint",
    "sat-review-blueprint",
    "sat-review-checks",
    "sat-review-screen",
    "blocks",
    "common",
    "item",
    "stimulus",
    "frq",
    "exam-manifest",
    "exam-package",
    "exam-package-questions",
    "registry",
    "trainer-item",
    "trainer-sheet",
    "trainer-skills",
    "trainer-pack",
    "trainer-index",
    "versioned-plan",
    "versioned-profile",
    "versioned-manifest",
    "versioned-questions",
    "versioned-answers",
    "versioned-route-keys",
    "trainer-event",
    "trainer-report",
)


def schema_dir() -> Path:
    """The repository's schemas/ directory (tools/apcy/schemas.py is two levels below it)."""
    return Path(__file__).resolve().parents[2] / "schemas"


@lru_cache(maxsize=1)
def _documents() -> dict[str, dict[str, Any]]:
    directory = schema_dir()
    return {
        name: json.loads((directory / f"{name}.schema.json").read_text(encoding="utf-8"))
        for name in SCHEMA_NAMES
    }


@lru_cache(maxsize=1)
def _registry() -> Registry:
    registry: Registry = Registry()
    for document in _documents().values():
        registry = registry.with_resource(
            document["$id"], Resource.from_contents(document, default_specification=DRAFT202012)
        )
    return registry


@lru_cache(maxsize=None)
def validator(name: str) -> Draft202012Validator:
    return Draft202012Validator(_documents()[name], registry=_registry())


def format_path(parts: Any) -> str:
    """Render a path such as ['parts', 0, 'points'] as parts[0].points."""
    text = ""
    for part in parts:
        if isinstance(part, int):
            text += f"[{part}]"
        else:
            text += f".{part}" if text else str(part)
    return text or "(whole file)"


def _leaf(error: ValidationError) -> ValidationError:
    """Descend into anyOf/oneOf contexts to the most specific error."""
    while error.context:
        error = max(error.context, key=_relevance)
    return error


def _relevance(error: ValidationError) -> tuple[int, int]:
    # Prefer errors found deeper in the document, then ones from shallower schema branches.
    return (len(error.absolute_path), -len(error.schema_path))


def schema_errors(name: str, data: Any) -> list[tuple[str, str]]:
    """Return (field path, message) pairs for every violation of schema `name`."""
    if isinstance(data, dict) and "schema_version" in data:
        version = data["schema_version"]
        if version != SCHEMA_VERSION or isinstance(version, bool):
            return [
                (
                    "schema_version",
                    f"unknown schema_version {version!r} (supported: {SCHEMA_VERSION})",
                )
            ]
    found: list[tuple[str, str]] = []
    for error in validator(name).iter_errors(data):
        leaf = _leaf(error) if error.validator in ("anyOf", "oneOf") else error
        path = list(leaf.absolute_path) or list(error.absolute_path)
        if leaf.validator == "required" and "then" in leaf.schema_path:
            # A conditional requirement (for example runner_up when judgment is true): name the
            # missing field itself rather than the whole record.
            instance = leaf.instance if isinstance(leaf.instance, dict) else {}
            for name in leaf.validator_value:
                if name not in instance:
                    found.append((format_path([*path, name]), f"{name!r} is a required property"))
            continue
        found.append((format_path(path), leaf.message))
    found.sort()
    seen: set[tuple[str, str]] = set()
    unique = []
    for item in found:
        if item not in seen:
            seen.add(item)
            unique.append(item)
    return unique
