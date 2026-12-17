"""Tests for deterministic exam assembly."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from apcy.assemble import _artifacts
from apcy.assemble import main as compile_main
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
    assert {p.name: p.read_bytes() for p in first.iterdir()} == {
        p.name: p.read_bytes() for p in second.iterdir()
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


def test_csvs_follow_item_records_and_question_package_has_no_answers(tmp_path: Path) -> None:
    artifacts = _artifacts(FIXTURES / "fx-full")
    keys = list(csv.DictReader(artifacts["key.csv"].decode().splitlines()))
    alignment = list(csv.DictReader(artifacts["alignment.csv"].decode().splitlines()))
    records = [load_yaml(path) for path in sorted((FIXTURES / "fx-full/items").glob("*.yaml"))]
    assert [row["key"] for row in keys] == [item["key"] for item in records]
    assert [row["LO"] for row in alignment] == [item["lo"] for item in records]
    assert [row["skill"] for row in alignment] == [item["skill"] for item in records]
    package = load_json(FIXTURES / "fx-full/package.json")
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
