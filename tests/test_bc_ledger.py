"""The Calculus BC check ledger: a valid base, every ledger fixture, and the command."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml
from apcy import bc_blueprint as bp
from apcy import bc_ledger as led
from apcy.blueprint import schema_violations
from apcy.blueprint_cli import blueprint_main
from apcy.yamlio import load_yaml
from bc_fixture_tools import apply_edits, check_expectation, load_cases
from bc_ledger_base import build_base_ledger, current_hashes

BC = Path("blueprints/calculus-bc")
LEDGER_CASES = load_cases(BC / "fixtures" / "ledger")


@pytest.fixture(scope="module")
def strands() -> bp.Strands:
    loaded, errors = bp.load_strands(BC / "strands.yaml")
    assert errors == [] and loaded is not None
    return loaded


@pytest.fixture(scope="module")
def form() -> bp.Form:
    data, errors = bp.load_form(BC / "bc-1.yaml")
    assert errors == [] and data is not None
    return data


@pytest.fixture(scope="module")
def blueprint_sha() -> str:
    return bp.file_sha256(BC / "bc-1.yaml")


@pytest.fixture(scope="module")
def base(form: bp.Form, strands: bp.Strands, blueprint_sha: str) -> dict[str, Any]:
    return build_base_ledger(form, strands, blueprint_sha)


def judge(
    data: dict[str, Any], form: bp.Form, strands: bp.Strands, sha: str, hashes: dict[str, str]
) -> list[Any]:
    problems = schema_violations(Path("checks.yaml"), "bc-checks", data)
    return problems or led.check_ledger(data, form, strands, sha, hashes)


def test_base_ledger_is_schema_valid_and_clean(
    base: dict[str, Any], form: bp.Form, strands: bp.Strands, blueprint_sha: str
) -> None:
    assert schema_violations(Path("checks.yaml"), "bc-checks", base) == []
    assert led.check_ledger(base, form, strands, blueprint_sha, current_hashes(base)) == []
    assert len(base["inventory"]) == 48


def test_base_ledger_holds_no_answer_content(base: dict[str, Any]) -> None:
    text = yaml.safe_dump(base)
    for word in ("solution", "rubric", "worked"):
        assert word not in text.lower()


@pytest.mark.parametrize(("name", "case"), LEDGER_CASES, ids=[n for n, _ in LEDGER_CASES])
def test_ledger_fixture_fails_on_its_named_rule(
    name: str,
    case: dict[str, Any],
    base: dict[str, Any],
    form: bp.Form,
    strands: bp.Strands,
    blueprint_sha: str,
) -> None:
    assert case["base"] == "ledger"
    changed = apply_edits(base, case["edits"])
    violations = judge(changed, form, strands, blueprint_sha, current_hashes(base))
    assert check_expectation(case, violations) == []


def test_item_hashes_are_compared_only_when_supplied(
    base: dict[str, Any], form: bp.Form, strands: bp.Strands, blueprint_sha: str
) -> None:
    stale = dict(current_hashes(base))
    stale["bc-1-mcq-a-q01"] = "0" * 64
    found = led.check_ledger(base, form, strands, blueprint_sha, stale)
    assert {v.rule for v in found} == {"ledger item hash"}
    assert led.check_ledger(base, form, strands, blueprint_sha, None) == []


def test_ledger_with_an_unknown_field_fails_the_schema(
    base: dict[str, Any],
) -> None:
    changed = apply_edits(base, [{"op": "set", "path": "extra", "value": 1}])
    assert schema_violations(Path("checks.yaml"), "bc-checks", changed)


def test_ledger_command(
    base: dict[str, Any],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    blueprint_sha: str,
) -> None:
    root = tmp_path / "bc"
    root.mkdir()
    for name in ("strands.yaml", "profile.yaml", "bc-1.yaml"):
        (root / name).write_bytes((BC / name).read_bytes())
    path = tmp_path / "checks.yaml"
    path.write_text(yaml.safe_dump(base, sort_keys=False), encoding="utf-8")
    assert blueprint_main(["bc", "ledger", str(path), "--root", str(root)]) == 0
    out = capsys.readouterr().out
    assert "ok" in out and "not compared" in out

    hashes = tmp_path / "hashes.yaml"
    good = current_hashes(base)
    hashes.write_text(yaml.safe_dump(good), encoding="utf-8")
    assert (
        blueprint_main(["bc", "ledger", str(path), "--root", str(root), "--hashes", str(hashes)])
        == 0
    )
    capsys.readouterr()
    good["bc-1-mcq-a-q01"] = "f" * 64
    hashes.write_text(yaml.safe_dump(good), encoding="utf-8")
    code = blueprint_main(["bc", "ledger", str(path), "--root", str(root), "--hashes", str(hashes)])
    assert code == 1
    assert "ledger item hash" in capsys.readouterr().err

    (root / "bc-1.yaml").write_text(
        (root / "bc-1.yaml").read_text(encoding="utf-8") + "# edited\n", encoding="utf-8"
    )
    assert blueprint_main(["bc", "ledger", str(path), "--root", str(root)]) == 1
    assert "ledger blueprint hash" in capsys.readouterr().err

    assert blueprint_main(["bc", "ledger", str(tmp_path / "none.yaml"), "--root", str(root)]) == 1
    assert (
        blueprint_main(["bc", "ledger", str(path), "--root", str(root), "--hashes", "no-such-file"])
        == 2
    )


def test_ledger_loads_a_plain_yaml_file(base: dict[str, Any], tmp_path: Path) -> None:
    path = tmp_path / "checks.yaml"
    path.write_text(yaml.safe_dump(base, sort_keys=False), encoding="utf-8")
    loaded, errors = led.load_ledger(path)
    assert errors == [] and loaded == load_yaml(path)
