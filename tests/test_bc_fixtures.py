"""Every Calculus BC fixture fails on its named rule and location; projection fixtures too."""

from __future__ import annotations

import re
import shutil
from pathlib import Path
from typing import Any

import pytest
import yaml
from apcy import bc_blueprint as bp
from apcy import bc_conform as conform
from apcy.blueprint_cli import blueprint_main
from apcy.yamlio import load_yaml
from bc_fixture_tools import apply_edits, check_expectation, load_cases

BC = Path("blueprints/calculus-bc")
FIXTURES = BC / "fixtures"
RULES_DOC = Path("docs/drafting/calculus-bc-blueprint-rules.md")

BLUEPRINT_CASES = load_cases(FIXTURES)
PROJECTION_CASES = load_cases(FIXTURES / "projection")
LEDGER_CASES = load_cases(FIXTURES / "ledger")

REQUIRED_CLASSES = {
    "wrong part": "wrong-part",
    "missing topic": "missing-topic",
    "inconsistent key": "inconsistent-key",
    "unsupported calculator": "unsupported-calculator",
}


@pytest.fixture(scope="module")
def strands() -> bp.Strands:
    loaded, errors = bp.load_strands(BC / "strands.yaml")
    assert errors == [] and loaded is not None
    return loaded


@pytest.fixture(scope="module")
def bc1() -> dict[str, Any]:
    data = load_yaml(BC / "bc-1.yaml")
    assert isinstance(data, dict)
    return data


def test_fixture_sets_are_not_empty() -> None:
    assert len(BLUEPRINT_CASES) >= 30
    assert len(PROJECTION_CASES) >= 10
    assert len(LEDGER_CASES) >= 15


def test_every_required_failure_class_has_fixtures() -> None:
    names = [name for name, _ in BLUEPRINT_CASES]
    for label, prefix in REQUIRED_CLASSES.items():
        assert any(name.startswith(prefix) for name in names), label


@pytest.mark.parametrize(("name", "case"), BLUEPRINT_CASES, ids=[n for n, _ in BLUEPRINT_CASES])
def test_blueprint_fixture_fails_on_its_named_rule(
    name: str, case: dict[str, Any], bc1: dict[str, Any], strands: bp.Strands
) -> None:
    assert case["base"] == "bc-1"
    assert case["expect"], "a fixture names at least one expected diagnostic"
    changed = apply_edits(bc1, case["edits"])
    assert changed != bc1
    violations = bp.check_form_data(changed, strands)
    assert check_expectation(case, violations) == []


@pytest.mark.parametrize(("name", "case"), BLUEPRINT_CASES, ids=[n for n, _ in BLUEPRINT_CASES])
def test_blueprint_fixture_through_the_command_line(
    name: str,
    case: dict[str, Any],
    bc1: dict[str, Any],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    root = tmp_path / "bc"
    shutil.copytree(BC, root, ignore=shutil.ignore_patterns("fixtures"))
    changed = apply_edits(bc1, case["edits"])
    (root / "bc-1.yaml").write_text(yaml.safe_dump(changed, sort_keys=False), encoding="utf-8")
    code = blueprint_main(["bc", "check", "--root", str(root), "--forms", "bc-1"])
    err = capsys.readouterr().err
    assert code == 1
    for entry in case["expect"]:
        assert any(entry["rule"] in line and entry["where"] in line for line in err.splitlines()), (
            entry
        )


def test_fixtures_do_not_mutate_the_shared_plan(bc1: dict[str, Any]) -> None:
    for _, case in BLUEPRINT_CASES:
        apply_edits(bc1, case["edits"])
    assert bp.check_form_data(bc1, bp.load_strands(BC / "strands.yaml")[0] or {}) == []


def test_every_fixture_rule_is_in_the_rules_document() -> None:
    text = RULES_DOC.read_text(encoding="utf-8")
    rules = set()
    for _, case in [*BLUEPRINT_CASES, *PROJECTION_CASES, *LEDGER_CASES]:
        for entry in case["expect"]:
            rules.add(re.sub(r" \(.*\)$", "", entry["rule"]))
    missing = sorted(rule for rule in rules if rule not in text)
    assert missing == []


# -- projections ---------------------------------------------------------------------------------


@pytest.fixture(scope="module")
def base_projection() -> dict[str, Any]:
    data = load_yaml(FIXTURES / "base" / "projection.yaml")
    assert isinstance(data, dict)
    return data


def test_base_projection_conforms_and_keys_are_consistent(
    base_projection: dict[str, Any], bc1: dict[str, Any]
) -> None:
    assert conform.projection_shape("projection", base_projection) == []
    found, warnings = conform.conform(base_projection, bc1, complete=False)
    assert found == [] and warnings
    found, warnings = conform.keys_check(base_projection, bc1, complete=False)
    assert found == [] and warnings


@pytest.mark.parametrize(("name", "case"), PROJECTION_CASES, ids=[n for n, _ in PROJECTION_CASES])
def test_projection_fixture_fails_on_its_named_rule(
    name: str, case: dict[str, Any], base_projection: dict[str, Any], bc1: dict[str, Any]
) -> None:
    assert case["base"] == "projection"
    changed = apply_edits(base_projection, case["edits"])
    violations = list(conform.projection_shape("projection", changed))
    if not violations:
        for command in case["commands"]:
            run = conform.conform if command == "conform" else conform.keys_check
            found, _ = run(changed, bc1, False)
            violations += found
    assert check_expectation(case, violations) == []


def test_complete_conformance_demands_an_item_for_every_slot(
    base_projection: dict[str, Any], bc1: dict[str, Any]
) -> None:
    found, _ = conform.conform(base_projection, bc1, complete=True)
    assert {v.rule for v in found} == {"conform complete"}
    assert len(found) == 48 - len(base_projection["items"])


def test_projection_command_line(
    base_projection: dict[str, Any],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    good = FIXTURES / "base" / "projection.yaml"
    assert blueprint_main(["bc", "conform", str(good)]) == 0
    assert blueprint_main(["bc", "keys", str(good)]) == 0
    assert blueprint_main(["bc", "conform", str(good), "--complete"]) == 1
    capsys.readouterr()
    case = dict(PROJECTION_CASES)["wrong-part"]
    bad = tmp_path / "projection.yaml"
    bad.write_text(
        yaml.safe_dump(apply_edits(base_projection, case["edits"]), sort_keys=False),
        encoding="utf-8",
    )
    assert blueprint_main(["bc", "conform", str(bad)]) == 1
    err = capsys.readouterr().err
    for entry in case["expect"]:
        assert entry["rule"] in err and entry["where"] in err
    assert blueprint_main(["bc", "conform", str(tmp_path / "missing.yaml")]) == 1
