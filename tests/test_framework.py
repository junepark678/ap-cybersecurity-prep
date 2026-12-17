"""Framework index check, strict YAML loading and the shared package samples."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest
import yaml
from apcy import framework_constants as K
from apcy.framework import check_framework
from apcy.framework import main as framework_main
from apcy.validate import Report, validate_samples
from apcy.yamlio import LoadError, load_json_text, load_yaml_text
from helpers import build_index, run_validate

SAMPLES = Path("schemas/samples")


def test_constants_are_the_documented_numbers() -> None:
    assert (K.UNITS, K.TOPICS, K.LOS, K.EKS, K.SKILLS) == (5, 24, 79, 335, 16)
    assert K.LOS_PER_UNIT == (13, 15, 16, 16, 19)
    assert K.EKS_PER_UNIT == (40, 76, 68, 71, 80)


def test_absent_index_passes_with_a_notice(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert framework_main(["check", "--root", str(tmp_path / "missing")]) == 0
    assert "notice" in capsys.readouterr().out


def test_repository_index_state_passes() -> None:
    assert framework_main(["check"]) == 0


def test_fixture_index_passes(tmp_path: Path) -> None:
    build_index(tmp_path)
    assert check_framework(tmp_path) == ([], [])


def _edit(path: Path, change) -> None:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    change(data)
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


def test_seeded_duplicate_id_fails(tmp_path: Path) -> None:
    build_index(tmp_path)
    _edit(
        tmp_path / "unit-2.yaml",
        lambda d: d["unit"]["topics"][0]["los"][0]["eks"][1].update(id="2.1.1.1"),
    )
    errors, _ = check_framework(tmp_path)
    assert any("duplicate id 2.1.1.1" in e for e in errors), errors


def test_seeded_missing_ek_fails(tmp_path: Path) -> None:
    build_index(tmp_path)
    _edit(tmp_path / "unit-3.yaml", lambda d: d["unit"]["topics"][4]["los"][-1]["eks"].pop())
    errors, _ = check_framework(tmp_path)
    assert any("unit U3 has 67 eks, expected 68" in e for e in errors), errors
    assert any("index has 334 eks, expected 335" in e for e in errors), errors


def test_seeded_gap_in_ek_numbers_fails(tmp_path: Path) -> None:
    build_index(tmp_path)
    _edit(tmp_path / "unit-1.yaml", lambda d: d["unit"]["topics"][0]["los"][0]["eks"].pop(0))
    errors, _ = check_framework(tmp_path)
    assert any("gap-free" in e for e in errors), errors


def test_seeded_wrong_per_unit_count_fails(tmp_path: Path) -> None:
    build_index(tmp_path)
    _edit(tmp_path / "unit-4.yaml", lambda d: d["unit"]["topics"][3]["los"].pop())
    errors, _ = check_framework(tmp_path)
    assert any("unit U4 has 15 los, expected 16" in e for e in errors), errors


def test_ek_under_wrong_lo_fails(tmp_path: Path) -> None:
    build_index(tmp_path)
    _edit(
        tmp_path / "unit-5.yaml",
        lambda d: d["unit"]["topics"][0]["los"][0]["eks"][0].update(id="5.2.1.1"),
    )
    errors, _ = check_framework(tmp_path)
    assert any("not under lo 5.1.1" in e for e in errors), errors


def test_wrong_skill_count_fails(tmp_path: Path) -> None:
    build_index(tmp_path)
    _edit(tmp_path / "skills.yaml", lambda d: d["skills"].pop())
    errors, _ = check_framework(tmp_path)
    assert any("15 skills, expected 16" in e for e in errors), errors


def test_partial_index_checks_present_units_only(tmp_path: Path) -> None:
    build_index(tmp_path)
    for number in (4, 5):
        (tmp_path / f"unit-{number}.yaml").unlink()
    errors, notices = check_framework(tmp_path)
    assert errors == []
    assert any("totals not checked" in n for n in notices)


# -- strict loading -----------------------------------------------------------


def test_repeated_keys_are_errors() -> None:
    with pytest.raises(LoadError, match="repeated key 'a'"):
        load_yaml_text("a: 1\nb: 2\na: 3\n", "x.yaml")
    with pytest.raises(LoadError, match="repeated key"):
        load_json_text('{"a": 1, "a": 2}', "x.json")


def test_scalars_are_conservative() -> None:
    data = load_yaml_text(
        "a: no\nb: on\nc: 12:30\nd: 2026-01-01\ne: 0777\nf: true\ng: 3\nh: 1.5\ni: ~\nj: 2.10\n"
    )
    assert data == {
        "a": "no",
        "b": "on",
        "c": "12:30",
        "d": "2026-01-01",
        "e": "0777",
        "f": True,
        "g": 3,
        "h": "1.5",
        "j": "2.10",
        "i": None,
    }


# -- samples ----------------------------------------------------------------------


def test_every_sample_gets_its_expected_verdict() -> None:
    report = Report()
    validate_samples(SAMPLES, report)
    assert report.errors == []
    spec = json.loads((SAMPLES / "verdicts.json").read_text(encoding="utf-8"))
    assert sum(1 for s in spec["samples"] if s["valid"]) >= 2
    assert sum(1 for s in spec["samples"] if not s["valid"]) >= 10
    assert run_validate(SAMPLES) == []


def test_wrong_expected_verdict_is_reported(tmp_path: Path) -> None:
    shutil.copytree(SAMPLES, tmp_path / "samples")
    path = tmp_path / "samples" / "verdicts.json"
    spec = json.loads(path.read_text(encoding="utf-8"))
    spec["samples"][0]["valid"] = False
    spec["samples"][0]["error_field"] = "exam"
    path.write_text(json.dumps(spec), encoding="utf-8")
    assert any("expected invalid" in e for e in run_validate(tmp_path / "samples"))


def test_unlisted_sample_is_reported(tmp_path: Path) -> None:
    shutil.copytree(SAMPLES, tmp_path / "samples")
    (tmp_path / "samples" / "extra.json").write_text("{}", encoding="utf-8")
    assert any(
        "extra.json has no expected verdict" in e for e in run_validate(tmp_path / "samples")
    )


def test_an_invalid_sample_alone_exits_nonzero() -> None:
    assert run_validate(SAMPLES / "invalid" / "missing-option.json")
    assert run_validate(SAMPLES / "valid" / "full.json") == []
    assert run_validate(SAMPLES / "valid" / "questions-only.json") == []
