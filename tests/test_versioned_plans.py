from __future__ import annotations

import copy
import json
from pathlib import Path

from apcy.versioned import compile_plan, validate_plan

ROOT = Path(__file__).resolve().parents[1]


def read(name: str) -> dict:
    return json.loads((ROOT / "exams/fixtures" / name / "plan.json").read_text())


def test_fx_branch_hash_and_compilation_are_pinned(tmp_path: Path) -> None:
    source = ROOT / "exams/fixtures/fx-branch"
    first, second = tmp_path / "first", tmp_path / "second"
    assert (
        compile_plan(source, first)
        == "6c9dfdf5b7b34b1dba0bfbcb62cd7424dbc97bd7e97cc7365ae148fe9b3a3232"
    )
    assert (
        compile_plan(source, second)
        == "6c9dfdf5b7b34b1dba0bfbcb62cd7424dbc97bd7e97cc7365ae148fe9b3a3232"
    )

    def files(path: Path) -> dict[Path, bytes]:
        return {p.relative_to(path): p.read_bytes() for p in path.rglob("*") if p.is_file()}

    assert files(first) == files(second)
    assert json.loads((first / "route-keys/r1.json").read_text()) == {
        "keys": {
            "fx-branch-r1-q01": "A",
            "fx-branch-r1-q02": "B",
            "fx-branch-r1-q03": "B",
        },
        "rule": {"kind": "min-correct", "threshold": 2, "v": 1},
    }
    payload = json.loads((first / "questions/r1.json").read_text())
    assert all("key" not in item and "rationale" not in item for item in payload["items"])


def test_fx_paper4_plan_validates_and_round_trips_block_shapes(tmp_path: Path) -> None:
    source = ROOT / "exams/fixtures/fx-paper4"
    assert validate_plan(read("fx-paper4")) == []
    compile_plan(source, tmp_path / "package")
    assert json.loads((tmp_path / "package/plan.json").read_text())["plan"]["slots"][2] == {
        "type": "break",
        "minutes": 10,
        "skippable": True,
    }
    questions = json.loads((tmp_path / "package/questions/m1.json").read_text())
    assert [block["type"] for block in questions["items"][0]["stem"]] == [
        "paragraph",
        "math-inline",
        "math-display",
        "table",
        "diagram",
    ]
    assert questions["items"][0]["response"] == "paper"
    typed = json.loads((tmp_path / "package/questions/m2.json").read_text())
    assert typed["items"][0]["response"] == "structured"


def test_invalid_plan_has_stable_diagnostic_and_writes_no_output(tmp_path: Path) -> None:
    source = ROOT / "exams/fixtures/fx-branch"
    invalid = tmp_path / "invalid"
    invalid.mkdir()
    plan = read("fx-branch")
    plan["slots"][1]["rule"]["threshold"] = 4
    (invalid / "plan.json").write_text(json.dumps(plan))
    (invalid / "keys").mkdir()
    for path in (source / "keys").glob("*.json"):
        (invalid / "keys" / path.name).write_bytes(path.read_bytes())
    output = tmp_path / "must-not-exist"
    try:
        compile_plan(invalid, output)
    except ValueError as error:
        assert "route.threshold slots[1].rule.threshold" in str(error)
    else:
        raise AssertionError("invalid route threshold compiled")
    assert not output.exists()


def test_plan_rejects_duplicate_items_and_typed_route_sources() -> None:
    plan = read("fx-branch")
    duplicate = copy.deepcopy(plan)
    duplicate["modules"][1]["items"][0]["id"] = duplicate["modules"][0]["items"][0]["id"]
    assert any(
        code == "item.duplicate" and path == "modules.r2-lower.items.fx-branch-r1-q01"
        for code, path, _ in validate_plan(duplicate)
    )
    typed = copy.deepcopy(plan)
    typed["modules"][0]["items"][0]["kind"] = "typed"
    assert any(
        code == "route.source-kind" and path == "modules.r1.items"
        for code, path, _ in validate_plan(typed)
    )


def test_invalid_plan_fixtures_have_a_diagnostic_and_leave_no_package(tmp_path: Path) -> None:
    expected = {
        "invalid-id": ("schema.invalid", "$.form"),
        "duplicate-module": ("module.duplicate", "modules.r1"),
        "duplicate-module-id": ("module.duplicate-id", "modules"),
        "orphan-module": ("module.orphan", "modules.orphan"),
        "unreachable-module": ("route.adjacency", "slots[2].source"),
        "duplicate-item": (
            "item.duplicate",
            "modules.r2-lower.items.fx-branch-r1-q01",
        ),
        "threshold-zero": ("route.threshold", "slots[1].rule.threshold"),
        "threshold-too-high": ("route.threshold", "slots[1].rule.threshold"),
        "route-typed-source": ("route.source-kind", "modules.r1.items"),
        "alternatives-minutes": ("route.alternatives", "slots[1]"),
        "alternatives-count": ("route.alternatives", "slots[1]"),
        "alternatives-tools": ("route.alternatives", "slots[1]"),
        "includes-route-alternative": ("module.includes", "modules.m1.includes"),
        "includes-later-module": ("module.includes", "modules.m1.includes"),
        "includes-unknown-module": ("module.includes", "modules.m1.includes"),
        "unknown-calculator": ("schema.invalid", "$.modules[0].tools.calculator.mode"),
        "schema-version-3": ("schema.invalid", "$.schema_version"),
        "key-in-questions": ("schema.invalid", "$.modules[0].items[0]"),
    }
    for case, (code, path) in expected.items():
        source = ROOT / "tests/fixtures/plans/invalid" / case
        diagnostics = validate_plan(json.loads((source / "plan.json").read_text()))
        assert any(
            actual_code == code and actual_path == path
            for actual_code, actual_path, _ in diagnostics
        ), case
        output = tmp_path / case
        try:
            compile_plan(source, output)
        except ValueError:
            pass
        else:
            raise AssertionError(f"{case} unexpectedly compiled")
        assert not output.exists(), case

    source = ROOT / "tests/fixtures/plans/invalid/answer-mismatch"
    output = tmp_path / "answer-mismatch"
    try:
        compile_plan(source, output)
    except ValueError as error:
        assert "keys.mismatch keys.r1" in str(error)
    else:
        raise AssertionError("answer mismatch unexpectedly compiled")
    assert not output.exists()
