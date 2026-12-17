"""Tests for deterministic exam assembly."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import pytest
from apcy.assemble import _artifacts
from apcy.assemble import main as compile_main
from apcy.cli import main as cli_main
from apcy.validate import main as validate_main
from apcy.yamlio import load_json, load_yaml
from helpers import FIXTURES, copy_fixture, edit_yaml


def test_fixture_packages_reproduce_canonical_bytes() -> None:
    for exam in ("fx-mini", "fx-full"):
        root = FIXTURES / exam
        assert _artifacts(root)["package.json"] == (root / "package.json").read_bytes()


def test_compilation_outputs_are_byte_deterministic(tmp_path: Path) -> None:
    first = tmp_path / "first"
    second = tmp_path / "second"
    assert compile_main([str(FIXTURES / "fx-mini"), "-o", str(first)]) == 0
    assert compile_main([str(FIXTURES / "fx-mini"), "-o", str(second)]) == 0
    assert {p.relative_to(first): p.read_bytes() for p in first.rglob("*") if p.is_file()} == {
        p.relative_to(second): p.read_bytes() for p in second.rglob("*") if p.is_file()
    }


def test_content_hash_scope_and_dependents(tmp_path: Path) -> None:
    root = copy_fixture(tmp_path, "fx-mini")
    before = json.loads(_artifacts(root)["hashes.json"])
    edit_yaml(root / "items/q01.yaml", lambda item: item["options"]["A"][0].update(text="changed"))
    after_option = json.loads(_artifacts(root)["hashes.json"])
    assert before["items"][0]["hash"] != after_option["items"][0]["hash"]
    assert [row["hash"] for row in before["items"][1:]] == [
        row["hash"] for row in after_option["items"][1:]
    ]
    assert before["exam_hash"] != after_option["exam_hash"]
    edit_yaml(root / "items/q01.yaml", lambda item: item.update(review_note="reviewed"))
    after_note = json.loads(_artifacts(root)["hashes.json"])
    assert after_note == after_option


def test_shared_stimulus_changes_only_its_questions(tmp_path: Path) -> None:
    root = copy_fixture(tmp_path, "fx-mini")
    before = json.loads(_artifacts(root)["hashes.json"])
    edit_yaml(
        root / "stimuli/fx-mini-s01.yaml",
        lambda stimulus: stimulus["blocks"][0]["body"][0]["text"].__setitem__(0, "changed"),
    )
    after = json.loads(_artifacts(root)["hashes.json"])
    changed = [
        row["number"]
        for old, row in zip(before["items"], after["items"])
        if old["hash"] != row["hash"]
    ]
    assert changed == [6, 7, 8]
    assert before["exam_hash"] != after["exam_hash"]


@pytest.mark.parametrize("exam", ["fx-mini", "fx-full"])
def test_csvs_follow_item_records_and_question_package_has_no_answers(exam: str) -> None:
    root = FIXTURES / exam
    artifacts = _artifacts(root)
    keys = list(csv.DictReader(artifacts["key.csv"].decode().splitlines()))
    alignment = list(csv.DictReader(artifacts["alignment.csv"].decode().splitlines()))
    records = sorted(
        (load_yaml(path) for path in (root / "items").glob("*.yaml")),
        key=lambda item: item["number"],
    )
    assert [(row["question"], row["key"]) for row in keys] == [
        (str(item["number"]), item["key"]) for item in records
    ]
    assert [
        (row["question"], row["key"], row["skill"], row["LO"], row["topic"], row["difficulty"])
        for row in alignment
    ] == [
        (
            str(item["number"]),
            item["key"],
            item["skill"],
            item["lo"],
            item["topic"],
            item["difficulty"],
        )
        for item in records
    ]
    package = load_json(root / "package.json")
    hashes = json.loads(artifacts["hashes.json"])
    assert all(row["exam"] == package["exam"] for row in keys)
    assert all(row["exam_hash"] == package["exam_hash"] for row in keys)
    assert package["exam_hash"] == hashes["exam_hash"]
    forbidden = {
        "key",
        "explanation",
        "option_evidence",
        "misconception_tags",
        "skill",
        "lo",
        "difficulty",
        "review_note",
    }

    def walk(value: object) -> None:
        if isinstance(value, dict):
            assert not forbidden.intersection(value)
            for child in value.values():
                walk(child)
        elif isinstance(value, list):
            for child in value:
                walk(child)

    walk({key: value for key, value in package.items() if key != "answers"})


def test_compile_refuses_invalid_records_with_validator_detail(tmp_path: Path) -> None:
    root = copy_fixture(tmp_path, "fx-mini")
    edit_yaml(root / "items/q01.yaml", lambda item: item["options"].pop("D"))
    try:
        _artifacts(root)
    except ValueError as error:
        assert "options" in str(error) or "D" in str(error)
    else:
        raise AssertionError("invalid input compiled")


def test_all_build_artifacts_share_exam_id_and_hash() -> None:
    artifacts = _artifacts(FIXTURES / "fx-mini")
    package = json.loads(artifacts["package.json"])
    hashes = json.loads(artifacts["hashes.json"])
    assert package["exam"] == hashes["exam"]
    assert package["exam_hash"] == hashes["exam_hash"]


def test_check_rejects_missing_or_stale_artifacts(tmp_path: Path) -> None:
    output = tmp_path / "built"
    assert compile_main([str(FIXTURES / "fx-mini"), "-o", str(output)]) == 0
    (output / "key.csv").unlink()
    assert compile_main([str(FIXTURES / "fx-mini"), "-o", str(output), "--check"]) == 1
    assert compile_main([str(FIXTURES / "fx-mini"), "-o", str(output)]) == 0
    (output / "key.csv").write_text("stale\n", encoding="utf-8")
    assert compile_main([str(FIXTURES / "fx-mini"), "-o", str(output), "--check"]) == 1


def test_generated_package_validates_standalone(tmp_path: Path) -> None:
    output = tmp_path / "package"
    assert compile_main([str(FIXTURES / "fx-full"), "-o", str(output)]) == 0
    assert (output / "figures/fx-flow.svg").is_file()
    assert validate_main([str(output / "package.json")]) == 0


@pytest.mark.parametrize("flag_first", [False, True])
def test_cli_compile_check_flag_positions(tmp_path: Path, monkeypatch, flag_first: bool) -> None:
    output = tmp_path / "missing"
    args = ["apcy", "compile"]
    if flag_first:
        args += ["--check", "-o", str(output), str(FIXTURES / "fx-mini")]
    else:
        args += [str(FIXTURES / "fx-mini"), "--check", "-o", str(output)]
    monkeypatch.setattr("sys.argv", args)
    with pytest.raises(SystemExit) as result:
        cli_main()
    assert result.value.code == 1


@pytest.mark.parametrize("exam", ["fx-mini", "fx-full"])
def test_check_rejects_missing_or_stale_figures(tmp_path: Path, exam: str) -> None:
    output = tmp_path / "out"
    assert compile_main([str(FIXTURES / exam), "-o", str(output)]) == 0
    figures = sorted(output.rglob("*.svg"))
    assert figures
    figures[0].write_bytes(figures[0].read_bytes() + b"\n")
    assert compile_main([str(FIXTURES / exam), "-o", str(output), "--check"]) == 1
    figures[0].unlink()
    assert compile_main([str(FIXTURES / exam), "-o", str(output), "--check"]) == 1


@pytest.mark.parametrize("exam", ["fx-mini", "fx-full"])
def test_compile_in_place_succeeds(tmp_path: Path, exam: str) -> None:
    root = copy_fixture(tmp_path, exam)
    assert compile_main([str(root), "-o", str(root)]) == 0
    assert compile_main([str(root), "-o", str(root), "--check"]) == 0
