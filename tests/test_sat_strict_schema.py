"""Regression checks for strict SAT JSON schemas and identifiers."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from apcy.schemas import validator
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def test_sat_figure_schema_is_strict_json_and_preserves_geometry_constraints() -> None:
    schema_text = (ROOT / "schemas/sat-figure.schema.json").read_text(encoding="utf-8")
    schema = json.loads(schema_text, object_pairs_hook=_reject_duplicate_keys)
    assert schema["allOf"][0]["then"]["properties"]["scale"]["minimum"] == 16
    geometry = {
        "schema_version": 1,
        "id": "triangle",
        "kind": "geometry",
        "title": "Triangle",
        "scale": 3,
        "points": [{"id": "A", "x": 0, "y": 0}, {"id": "B", "x": 2, "y": 0}],
    }

    errors = list(validator("sat-figure").iter_errors(geometry))
    assert any(error.path[-1] == "scale" for error in errors)

    geometry["scale"] = 16
    assert not list(validator("sat-figure").iter_errors(geometry))


@pytest.mark.parametrize(
    ("path", "valid"),
    [
        ("round.properties.items.items.properties.id", "sat-1-m1-q01"),
        ("round.properties.items.items.properties.hash", "a" * 64),
        ("round.properties.inventory_hash", "a" * 64),
        ("adjudication.properties.items.items", "sat-1-m1-q01"),
        ("adjudication.properties.hashes.items", "b" * 64),
        ("adjudication.properties.id", "sat-d-0001"),
        ("adjudication.properties.supersedes", "sat-d-20481"),
        ("adjudication.properties.date", "2026-12-24"),
        ("adjudication.properties.reviewer_model", "reviewer"),
        ("adjudication.properties.evidence", "example"),
        ("adjudication.properties.reason", "example"),
    ],
)
def test_sat_review_fields_reject_trailing_newlines(path: str, valid: str) -> None:
    schema: Any = validator("sat-review-screen").schema["$defs"]
    for key in path.split("."):
        schema = schema[key]
    check = Draft202012Validator(schema)
    assert check.is_valid(valid)
    assert not check.is_valid(valid + "\n")
