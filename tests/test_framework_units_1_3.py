import json
from pathlib import Path

import pytest
from apcy import framework_counts as fc

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = json.loads((ROOT / "schemas/framework.schema.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("unit_id", sorted(fc.EXPECTED))
def test_unit_file_valid_and_counts(unit_id: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(ROOT)
    errors, actual = fc.check_unit(Path(f"specs/framework/unit-{unit_id}.yaml"), SCHEMA)
    assert errors == []
    assert actual is not None


@pytest.mark.parametrize("unit_id", sorted(fc.EXPECTED))
def test_every_entry_has_content(unit_id: str) -> None:
    data = fc.load(ROOT / f"specs/framework/unit-{unit_id}.yaml")
    for topic in data["topics"]:
        for lo in topic["learning_objectives"]:
            assert lo["paraphrase"].strip() and lo["source_page"] > 0
            for ek in lo["essential_knowledge"]:
                assert ek["paraphrase"].strip()
                assert ek["depth"] in {"taught", "named-only"}
                assert ek["source_page"] > 0


def test_schema_rejects_missing_depth() -> None:
    data = fc.load(ROOT / "specs/framework/unit-1.yaml")
    del data["topics"][0]["learning_objectives"][0]["essential_knowledge"][0]["depth"]
    assert fc.schema_errors(data, SCHEMA)


def test_schema_rejects_gap_in_ids() -> None:
    data = fc.load(ROOT / "specs/framework/unit-1.yaml")
    data["topics"][0]["learning_objectives"][0]["essential_knowledge"][1]["id"] = "1.1.A.3"
    assert fc.structure_errors(data)
