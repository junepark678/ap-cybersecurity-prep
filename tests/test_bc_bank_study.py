from pathlib import Path

import pytest
from bc_bank_study import study_map


def test_maps_every_strand_to_verified_study_sources_and_frozen_tags():
    root = Path(__file__).resolve().parents[1]
    rows = study_map(root)
    assert len(rows) == 74
    assert [row["strand_id"] for row in rows] == sorted(row["strand_id"] for row in rows)
    assert len({row["strand_id"] for row in rows}) == 74
    assert sum(bool(row["calculator_lab"]) for row in rows) == 10
    assert len({key for row in rows for key in row["exam_items"]}) == 322
    for row in rows:
        assert row["guide"]["path"].startswith("study-bc/guides/")
        assert row["practice"]["path"].startswith("study-bc/practice/")
        assert row["answers"].startswith("study-bc/answers/")
        assert all("/" in item for item in row["exam_items"] if "frq-" in item)


def test_missing_strand_section_fails_closed(tmp_path):
    root = Path(__file__).resolve().parents[1]
    import shutil

    shutil.copytree(root / "study-bc", tmp_path / "study-bc")
    shutil.copytree(root / "blueprints/calculus-bc", tmp_path / "blueprints/calculus-bc")
    guide = tmp_path / "study-bc/guides/unit-1.md"
    original = guide.read_text(encoding="utf-8")
    guide.write_text(original.replace("## Limits of algebraic expressions", "## Missing", 1))
    with pytest.raises(ValueError, match="missing or duplicate guide/practice/answer heading"):
        study_map(tmp_path)
