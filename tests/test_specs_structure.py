"""Structural checks for the merged clean specifications."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
import yaml
from apcy.framework import check_framework
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


def _yaml(path: Path) -> Any:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _positive_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


@pytest.mark.parametrize("filename", ["requirements-shell.yaml", "requirements-flow.yaml"])
def test_ui_requirements_schema_and_sources(filename: str) -> None:
    path = ROOT / "specs/ui" / filename
    if not path.exists():
        pytest.skip(f"{path.relative_to(ROOT)} has not landed")
    schema_path = ROOT / "specs/ui/requirements-shell.schema.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    data = _yaml(path)
    errors = list(Draft202012Validator(schema).iter_errors(data))
    assert not errors, [error.message for error in errors]
    sources = data["sources"]
    for record in data["requirements"]:
        if "source" in record:
            assert record["source"] in sources, f"{path.name}: {record['id']} has unknown source"


def test_ui_requirement_ids_are_unique_across_specs() -> None:
    names = ("requirements-shell.yaml", "requirements-flow.yaml")
    paths = [ROOT / "specs/ui" / name for name in names]
    existing = [path for path in paths if path.exists()]
    if not existing:
        pytest.skip("UI requirement specs have not landed")
    ids: set[str] = set()
    for path in existing:
        for record in _yaml(path)["requirements"]:
            identifier = record["id"]
            assert identifier not in ids, f"duplicate requirement id {identifier}"
            ids.add(identifier)


def test_own_design_requirements_have_icon_or_asset_kind() -> None:
    names = ("requirements-shell.yaml", "requirements-flow.yaml")
    paths = [ROOT / "specs/ui" / name for name in names]
    existing = [path for path in paths if path.exists()]
    if not existing:
        pytest.skip("UI requirement specs have not landed")
    records = [r for path in existing for r in _yaml(path)["requirements"]]
    # Some spec revisions have no icon/asset kind at all; then this rule is inapplicable.
    if not any(record["kind"] in {"icon", "asset"} for record in records):
        pytest.skip("UI specs have no icon or asset kind")
    for record in records:
        if record.get("own_design") is True:
            assert record["kind"] in {"icon", "asset"}, f"{record['id']} has kind {record['kind']}"


def test_framework_ids_are_gap_free_and_source_pages_present() -> None:
    directory = ROOT / "specs/framework"
    paths = sorted(directory.glob("unit-*.yaml"))
    if not paths:
        pytest.skip("framework unit specs have not landed")
    errors, _ = check_framework(directory)
    assert not errors, errors
    for path in paths:
        data = _yaml(path)
        for topic in data.get("topics", []):
            for lo in topic.get("learning_objectives", topic.get("los", [])):
                page = lo.get("source_page")
                assert _positive_int(page), f"{path.name}: LO {lo.get('id')} source_page {page!r}"
                for ek in lo.get("essential_knowledge", lo.get("eks", [])):
                    page = ek.get("source_page")
                    assert _positive_int(page), (
                        f"{path.name}: EK {ek.get('id')} source_page {page!r}"
                    )


def test_calibration_schema_count_and_short_fields() -> None:
    path = ROOT / "specs/calibration.yaml"
    if not path.exists():
        pytest.skip("calibration spec has not landed")
    data = _yaml(path)
    schema = yaml.safe_load((ROOT / "specs/calibration.schema.yaml").read_text(encoding="utf-8"))
    errors = list(Draft202012Validator(schema).iter_errors(data))
    assert not errors, [error.message for error in errors]
    assert len(data["sample_mcq"]) == 22

    def resolve(node: Any) -> Any:
        seen: set[str] = set()
        while isinstance(node, dict) and isinstance(node.get("$ref"), str):
            ref = node["$ref"]
            if ref == "#/$defs/short" or not ref.startswith("#/") or ref in seen:
                return node
            seen.add(ref)
            target: Any = schema
            for part in ref[2:].split("/"):
                target = target[part]
            node = target
        return node

    def check_short(value: Any, schema_node: Any, where: str = "") -> None:
        schema_node = resolve(schema_node)
        if isinstance(schema_node, dict):
            if schema_node.get("$ref") == "#/$defs/short":
                if isinstance(value, str):
                    assert len(value.split()) <= 20, f"{where} exceeds 20 words"
                return
            if isinstance(value, dict):
                for key, child in value.items():
                    child_schema = schema_node.get("properties", {}).get(key)
                    if child_schema is not None:
                        check_short(child, child_schema, f"{where}.{key}".strip("."))
            elif isinstance(value, list) and "items" in schema_node:
                for index, child in enumerate(value):
                    check_short(child, schema_node["items"], f"{where}[{index}]")

    check_short(data, schema)
