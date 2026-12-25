"""Trainer schema samples and generated skill catalogue checks."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from apcy.schemas import validator
from apcy.trainer.skills import check

ROOT = Path(__file__).resolve().parents[2]
SAMPLES = ROOT / "schemas/samples/trainer"


@pytest.mark.parametrize("sample", sorted(SAMPLES.glob("*.json")), ids=lambda path: path.name)
def test_python_schema_verdict_matches_sample_name(sample: Path) -> None:
    schema = sample.name.split(".", 1)[0]
    expected_valid = ".valid." in sample.name
    assert (
        validator(schema).is_valid(json.loads(sample.read_text(encoding="utf-8"))) is expected_valid
    )


def test_skill_index_is_current_and_has_approved_program_totals() -> None:
    check()
    skills = json.loads((ROOT / "trainer/skills.json").read_text(encoding="utf-8"))["skills"]
    assert {
        program: sum(row["program"] == program for row in skills)
        for program in ("cy", "bc", "sat-rw", "sat-math")
    } == {"cy": 24, "bc": 74, "sat-rw": 10, "sat-math": 20}
    assert len({row["group"] for row in skills if row["program"] == "cy"}) == 5
    assert len({row["group"] for row in skills if row["program"] == "bc"}) == 10
    assert len({row["group"] for row in skills if row["program"].startswith("sat-")}) == 8


def test_item_ids_cover_contract_examples() -> None:
    shape = json.loads((SAMPLES / "trainer-item.valid.json").read_text(encoding="utf-8"))
    item = shape["items"][0]
    for identifier in (
        "cy-3-4-s01",
        "bc-u3-chain-t1m-017",
        "sat-rw-i-01-s01",
        "sat-m-a-01-d01",
        "x-fx-trainer-001",
    ):
        item["id"] = identifier
        assert validator("trainer-item").is_valid(shape), identifier
    for identifier in (
        "cy-3-4-s1",
        "bc-u3-chain-t1m-17",
        "x-fx-trainer-01",
        "x-fx-trainer-001-extra",
    ):
        item["id"] = identifier
        assert not validator("trainer-item").is_valid(shape), identifier


def test_synthetic_fixture_covers_programs_and_passage_forms() -> None:
    fixture = ROOT / "app/e2e/fixtures/trainer/fx-trainer.json"
    pack = json.loads(fixture.read_text(encoding="utf-8"))
    assert len(pack["items"]) == 60
    assert {sheet["skill"].split("-")[0] for sheet in pack["sheets"]} >= {"cy", "bc", "sat"}
    assert len(pack["sheets"]) >= 12
    index = json.loads((SAMPLES / "trainer-index.valid.json").read_text(encoding="utf-8"))
    assert {entry["program"] for entry in index["packs"]} == {"cy", "bc", "sat-rw", "sat-math"}
    rw = pack["items"][30:45]
    paragraphs = [
        block["text"]
        for item in rw
        for block in (item["passage"] or [])
        if block["type"] == "paragraph"
    ]
    assert sum(len(text.split()) < 50 for text in paragraphs) >= 4
    assert max(map(lambda text: len(text.split()), paragraphs)) >= 140
    assert any(len([b for b in item["passage"] if b["type"] == "paragraph"]) == 2 for item in rw)
    assert any(any(block["type"] == "table" for block in item["passage"]) for item in rw)
    assert any(any(block["type"] == "figure" for block in item["passage"]) for item in rw)
    assert {item["answer"]["kind"] for item in pack["items"]} == {"choice", "numeric", "short"}
    assert any(item["answer"].get("near") for item in pack["items"])
