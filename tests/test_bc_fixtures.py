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
from bc_fixture_tools import apply_edits, check_command_output, check_expectation, load_cases

BC = Path("blueprints/calculus-bc")
FIXTURES = BC / "fixtures"
RULES_DOC = Path("docs/drafting/calculus-bc-blueprint-rules.md")

BLUEPRINT_CASES = load_cases(FIXTURES)
PROJECTION_CASES = load_cases(FIXTURES / "projection")
LEDGER_CASES = load_cases(FIXTURES / "ledger")
STRAND_CASES = load_cases(FIXTURES / "strands")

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
    assert len(STRAND_CASES) >= 6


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
    # a schema diagnostic names the file by its path; the in-memory run names it `bc-1.yaml`
    assert check_command_output(case, err.replace(str(root / "bc-1.yaml"), "bc-1.yaml")) == []


def test_fixtures_do_not_mutate_the_shared_plan(bc1: dict[str, Any]) -> None:
    for _, case in BLUEPRINT_CASES:
        apply_edits(bc1, case["edits"])
    assert bp.check_form_data(bc1, bp.load_strands(BC / "strands.yaml")[0] or {}) == []


def test_every_fixture_rule_is_in_the_rules_document() -> None:
    text = RULES_DOC.read_text(encoding="utf-8")
    rules = set()
    for _, case in [*BLUEPRINT_CASES, *PROJECTION_CASES, *LEDGER_CASES, *STRAND_CASES]:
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


def run_projection_command(command: str, projection: Any, bc1: dict[str, Any]) -> list[Any]:
    """What one command reports for a projection in memory: the shape first, then the command."""
    shape = conform.projection_shape("projection", projection)
    if shape:
        return shape
    run = conform.conform if command == "conform" else conform.keys_check
    return run(projection, bc1, False)[0]


@pytest.mark.parametrize(("name", "case"), PROJECTION_CASES, ids=[n for n, _ in PROJECTION_CASES])
def test_projection_fixture_fails_on_its_named_rule_in_each_command(
    name: str, case: dict[str, Any], base_projection: dict[str, Any], bc1: dict[str, Any]
) -> None:
    assert case["base"] == "projection"
    assert case["commands"] and set(case["commands"]) <= {"conform", "keys"}
    changed = apply_edits(base_projection, case["edits"])
    for command in case["commands"]:
        violations = run_projection_command(command, changed, bc1)
        assert check_expectation(case, violations, command) == [], command


@pytest.mark.parametrize(("name", "case"), PROJECTION_CASES, ids=[n for n, _ in PROJECTION_CASES])
def test_projection_fixture_through_each_command_line(
    name: str,
    case: dict[str, Any],
    base_projection: dict[str, Any],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    path = tmp_path / "projection.yaml"
    path.write_text(
        yaml.safe_dump(apply_edits(base_projection, case["edits"]), sort_keys=False),
        encoding="utf-8",
    )
    for command in case["commands"]:
        capsys.readouterr()
        code = blueprint_main(["bc", command, str(path)])
        err = capsys.readouterr().err
        assert code == 1, command
        assert "Traceback" not in err
        # the command prints the file's path where the in-memory run printed `projection`
        text = err.replace(str(path), "projection")
        assert check_command_output(case, text, command) == [], command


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


# -- the strand index ------------------------------------------------------------------------------


@pytest.mark.parametrize(("name", "case"), STRAND_CASES, ids=[n for n, _ in STRAND_CASES])
def test_strand_fixture_fails_on_its_named_rule(
    name: str,
    case: dict[str, Any],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    assert case["base"] == "strands"
    changed = apply_edits(load_yaml(BC / "strands.yaml"), case["edits"])
    assert changed != load_yaml(BC / "strands.yaml")
    monkeypatch.chdir(tmp_path)
    Path("strands.yaml").write_text(yaml.safe_dump(changed, sort_keys=False), encoding="utf-8")
    _, violations = bp.load_strands(Path("strands.yaml"))
    assert check_expectation(case, violations) == []


def test_relabelled_bc_only_strand_in_an_ab_common_question_fails_check(
    bc1: dict[str, Any], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Improper integrals relabelled `ab` and used in an AB-common question used to pass."""
    root = tmp_path / "bc"
    shutil.copytree(BC, root, ignore=shutil.ignore_patterns("fixtures"))
    strands = load_yaml(root / "strands.yaml")
    apply_to = apply_edits(
        strands, [{"op": "set", "path": "strands[id=u6-improper].scope", "value": "ab"}]
    )
    (root / "strands.yaml").write_text(yaml.safe_dump(apply_to, sort_keys=False), encoding="utf-8")
    form = apply_edits(
        bc1,
        [{"op": "set", "path": "frq[number=3].parts[part=d].strand", "value": "u6-improper"}],
    )
    (root / "bc-1.yaml").write_text(yaml.safe_dump(form, sort_keys=False), encoding="utf-8")
    capsys.readouterr()
    code = blueprint_main(["bc", "check", "--root", str(root), "--forms", "bc-1"])
    err = capsys.readouterr().err
    assert code == 1
    assert "strand index" in err and "u6-improper" in err
