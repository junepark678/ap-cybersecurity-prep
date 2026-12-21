"""Framework index check, strict YAML loading and the shared package samples."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml
from apcy import framework_constants as K
from apcy.framework import check_framework
from apcy.framework import main as framework_main
from apcy.validate import Report, validate_samples
from apcy.yamlio import LoadError, load_json_text, load_yaml, load_yaml_text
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


@pytest.mark.parametrize("style", ["long", "short"])
def test_fixture_index_passes(tmp_path: Path, style: str) -> None:
    build_index(tmp_path, style)
    assert check_framework(tmp_path) == ([], [])


def _edit(path: Path, change) -> None:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    change(data)
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


def _first_lo(data: dict, topic: int = 0, lo: int = 0) -> dict:
    return data["topics"][topic]["learning_objectives"][lo]


def test_seeded_duplicate_id_fails(tmp_path: Path) -> None:
    build_index(tmp_path)
    _edit(
        tmp_path / "unit-2.yaml",
        lambda d: _first_lo(d)["essential_knowledge"][1].update(id="2.1.A.1"),
    )
    errors, _ = check_framework(tmp_path)
    assert any("duplicate id 2.1.A.1" in e for e in errors), errors


def test_seeded_missing_ek_fails(tmp_path: Path) -> None:
    build_index(tmp_path)
    _edit(tmp_path / "unit-3.yaml", lambda d: _first_lo(d, 4, -1)["essential_knowledge"].pop())
    errors, _ = check_framework(tmp_path)
    assert any("unit 3 has 67 eks, expected 68" in e for e in errors), errors
    assert any("index has 334 eks, expected 335" in e for e in errors), errors


def test_seeded_gap_in_ek_numbers_fails(tmp_path: Path) -> None:
    build_index(tmp_path)
    _edit(tmp_path / "unit-1.yaml", lambda d: _first_lo(d)["essential_knowledge"].pop(0))
    errors, _ = check_framework(tmp_path)
    assert any("ek numbering is not gap-free" in e for e in errors), errors


def test_seeded_gap_in_lo_letters_fails(tmp_path: Path) -> None:
    build_index(tmp_path)

    def skip_b(data: dict) -> None:
        _first_lo(data, 0, 1)["id"] = "1.1.C"
        for ek in _first_lo(data, 0, 1)["essential_knowledge"]:
            ek["id"] = ek["id"].replace("1.1.B", "1.1.C")
        _first_lo(data, 0, 2)["id"] = "1.1.D"
        for ek in _first_lo(data, 0, 2)["essential_knowledge"]:
            ek["id"] = ek["id"].replace("1.1.C", "1.1.D")

    _edit(tmp_path / "unit-1.yaml", skip_b)
    errors, _ = check_framework(tmp_path)
    assert any("lo letter numbering is not gap-free" in e for e in errors), errors


def test_seeded_gap_in_topic_numbers_fails(tmp_path: Path) -> None:
    build_index(tmp_path)
    _edit(tmp_path / "unit-2.yaml", lambda d: d["topics"][1].update(id="2.3"))
    errors, _ = check_framework(tmp_path)
    assert any("topic numbering is not gap-free" in e for e in errors), errors


def test_seeded_wrong_per_unit_count_fails(tmp_path: Path) -> None:
    build_index(tmp_path)
    _edit(tmp_path / "unit-4.yaml", lambda d: d["topics"][3]["learning_objectives"].pop())
    errors, _ = check_framework(tmp_path)
    assert any("unit 4 has 15 los, expected 16" in e for e in errors), errors


def test_ek_under_wrong_lo_fails(tmp_path: Path) -> None:
    build_index(tmp_path)
    _edit(
        tmp_path / "unit-5.yaml",
        lambda d: _first_lo(d)["essential_knowledge"][0].update(id="5.2.A.1"),
    )
    errors, _ = check_framework(tmp_path)
    assert any("not under lo 5.1.A" in e for e in errors), errors


def test_old_style_ids_are_rejected(tmp_path: Path) -> None:
    build_index(tmp_path)
    _edit(tmp_path / "unit-1.yaml", lambda d: d["unit"].update(id="U1"))
    errors, _ = check_framework(tmp_path)
    assert any("unit id is 'U1', expected '1'" in e for e in errors), errors
    assert any("does not match the unit pattern" in e for e in errors), errors
    _edit(tmp_path / "unit-1.yaml", lambda d: _first_lo(d).update(id="1.1.1"))
    errors, _ = check_framework(tmp_path)
    assert any("lo id '1.1.1' does not match the lo pattern" in e for e in errors), errors


def test_wrong_unit_number_fails(tmp_path: Path) -> None:
    build_index(tmp_path)
    _edit(tmp_path / "unit-3.yaml", lambda d: d["unit"].update(id="4"))
    errors, _ = check_framework(tmp_path)
    assert any("unit id is '4', expected '3'" in e for e in errors), errors


def test_unit_id_at_top_level_is_read(tmp_path: Path) -> None:
    build_index(tmp_path)

    def flatten(data: dict) -> None:
        data["id"] = data.pop("unit")["id"]

    for number in range(1, 6):
        _edit(tmp_path / f"unit-{number}.yaml", flatten)
    assert check_framework(tmp_path) == ([], [])


def test_topics_under_unit_are_read(tmp_path: Path) -> None:
    build_index(tmp_path)

    def nest(data: dict) -> None:
        data["unit"]["topics"] = data.pop("topics")

    for number in range(1, 6):
        _edit(tmp_path / f"unit-{number}.yaml", nest)
    assert check_framework(tmp_path) == ([], [])


def test_wrong_skill_count_fails(tmp_path: Path) -> None:
    build_index(tmp_path)
    _edit(tmp_path / "skills.yaml", lambda d: d["skills"].pop())
    errors, _ = check_framework(tmp_path)
    assert any("15 skills, expected 16" in e for e in errors), errors


def test_old_style_skill_ids_are_rejected(tmp_path: Path) -> None:
    build_index(tmp_path)
    _edit(tmp_path / "skills.yaml", lambda d: d["skills"][0].update(id="SC1.1"))
    errors, _ = check_framework(tmp_path)
    assert any("does not match the skill pattern" in e for e in errors), errors


@pytest.mark.parametrize("style", ["long", "short"])
def test_partial_index_checks_present_units_only(tmp_path: Path, style: str) -> None:
    build_index(tmp_path, style)
    for number in (4, 5):
        (tmp_path / f"unit-{number}.yaml").unlink()
    errors, notices = check_framework(tmp_path)
    assert errors == []
    assert any("totals not checked" in n for n in notices)
    assert any("unit 4 not checked" in n for n in notices)


def test_partial_index_still_checks_the_units_it_has(tmp_path: Path) -> None:
    build_index(tmp_path)
    for number in (3, 4, 5):
        (tmp_path / f"unit-{number}.yaml").unlink()
    _edit(tmp_path / "unit-2.yaml", lambda d: d["topics"].pop())
    errors, _ = check_framework(tmp_path)
    assert any("unit 2 has 3 topics, expected 4" in e for e in errors), errors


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


@pytest.mark.parametrize(
    "source",
    [
        'x: !!float ""',
        "x: !!timestamp abc",
        "x: !!timestamp bad",
        "x: !!int abc",
        "x: !!binary !!!",
        "x: !unknown value",
    ],
)
def test_yaml_constructor_failures_are_located_load_errors(source: str) -> None:
    multiline = f"first: okay\nsecond: okay\n{source}"
    with pytest.raises(LoadError, match=r"<string>:3: YAML error:"):
        load_yaml_text(multiline)


@pytest.mark.parametrize(
    "payload, line",
    [(b"first: ok\nsecond: \xff", 2), (b"first: ok\nsecond: \x00", 2)],
)
def test_yaml_file_encoding_and_nul_errors_are_located(
    tmp_path: Path, payload: bytes, line: int
) -> None:
    path = tmp_path / "bad.yaml"
    path.write_bytes(payload)
    with pytest.raises(LoadError, match=rf"{path}:{line}:"):
        load_yaml(path)


def test_merge_constructor_error_keeps_precise_line_through_text_and_file_loaders(
    tmp_path: Path,
) -> None:
    path = tmp_path / "merge.yaml"
    source = "first: 1\nsecond: 2\n<<: 123\n"
    path.write_text(source, encoding="utf-8")
    with pytest.raises(LoadError, match=r"<string>:3:"):
        load_yaml_text(source)
    with pytest.raises(LoadError, match=rf"{path}:3:"):
        load_yaml(path)


def test_deep_yaml_recursion_is_a_located_load_error() -> None:
    source = "first: 1\nx: " + "[" * 246 + "1" + "]" * 246 + "\n"
    with pytest.raises(LoadError, match=r"<string>:2: YAML error:"):
        load_yaml_text(source)


def test_deep_yaml_recursion_cli_exit_codes_and_no_traceback(tmp_path: Path) -> None:
    deep = "[" * 246 + "1" + "]" * 246
    hashes = tmp_path / "hashes.yaml"
    hashes.write_text(f"first: 1\nx: {deep}\n", encoding="utf-8")
    hash_result = subprocess.run(
        [
            sys.executable,
            "-m",
            "apcy.cli",
            "blueprint",
            "bc",
            "ledger",
            "reviews/calculus-bc/bc-1/checks.yaml",
            "--hashes",
            str(hashes),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert hash_result.returncode == 2
    assert f"{hashes}:2:" in hash_result.stderr
    assert "Traceback" not in hash_result.stderr

    exam = tmp_path / "exam"
    shutil.copytree("exams/fixtures/fx-mini", exam)
    (exam / "frq.yaml").write_text(f"first: 1\nx: {deep}\n", encoding="utf-8")
    content_result = subprocess.run(
        [sys.executable, "-m", "apcy.cli", "validate", str(exam / "frq.yaml")],
        capture_output=True,
        text=True,
        check=False,
    )
    assert content_result.returncode == 1
    assert "frq.yaml:2:" in content_result.stderr
    assert "Traceback" not in content_result.stderr


def test_yaml_alias_expansion_is_bounded() -> None:
    laughs = "a: &a [lol]\n" + "".join(
        f"l{i}: &l{i} [" + ("*a" if i == 0 else f"*l{i - 1}, *l{i - 1}") + "]\n"
        for i in range(32)
    )
    with pytest.raises(LoadError, match=r"<string>:\d+: YAML error: expanded node count exceeds"):
        load_yaml_text(laughs)

    nested = "a0: &a0 [value]\n"
    for i in range(1, 102):
        nested += f"a{i}: &a{i} [*a{i - 1}]\n"
    nested += "expanded: *a101\n"
    with pytest.raises(LoadError, match=r"<string>:\d+: YAML error: alias depth exceeds"):
        load_yaml_text(nested)


def test_one_alias_does_not_count_nested_literal_collections_as_alias_depth() -> None:
    nested = "leaf"
    expected: object = "leaf"
    for _ in range(110):
        nested = f"[{nested}]"
        expected = [expected]
    assert load_yaml_text(f"anchor: &anchor {nested}\ncopy: *anchor\n") == {
        "anchor": expected,
        "copy": expected,
    }


def test_yaml_cli_errors_keep_content_and_hash_exit_codes(tmp_path: Path) -> None:
    bad_content = tmp_path / "exam" / "frq.yaml"
    bad_content.parent.mkdir()
    bad_content.write_text("first: 1\nsecond: 2\n<<: 123\n", encoding="utf-8")
    content = subprocess.run(
        [sys.executable, "-m", "apcy.cli", "validate", str(bad_content)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert content.returncode == 1
    assert "frq.yaml:3:" in content.stderr and "Traceback" not in content.stderr

    bad_hashes = tmp_path / "hashes.yaml"
    bad_hashes.write_text("first: 1\nsecond: 2\n<<: 123\n", encoding="utf-8")
    hashes = subprocess.run(
        [
            sys.executable,
            "-m",
            "apcy.cli",
            "blueprint",
            "bc",
            "ledger",
            "reviews/calculus-bc/bc-1/checks.yaml",
            "--hashes",
            str(bad_hashes),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert hashes.returncode == 2
    assert "hashes.yaml:3:" in hashes.stderr and "Traceback" not in hashes.stderr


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
