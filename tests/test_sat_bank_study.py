from __future__ import annotations

import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).with_name("sat_bank_study.py")
SPEC = importlib.util.spec_from_file_location("sat_bank_study", SCRIPT)
assert SPEC and SPEC.loader
study = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(study)


def test_crosswalk_is_deterministic_and_covers_all_paths() -> None:
    rendered = study.build_map()
    assert rendered == study.build_map()
    assert rendered.count("### Path ") == 20
    assert rendered.count(" slots, ") == 80
    assert rendered.count(" pretest.") == 80
    assert "30 blueprint skills" in rendered
    assert "No editorial approval is inferred." in rendered


def test_crosswalk_links_every_skill_without_answer_links() -> None:
    rendered = study.build_map()
    assert rendered.count("- RW-") + rendered.count("- M-") > 0
    assert "study-sat/answers/" not in rendered
    assert "/answers/" not in rendered
    for name in study.DRILLS:
        assert f"study-sat/sets/{name}.md" in rendered


def test_drill_inventory_is_all_existing_student_drills() -> None:
    assert set(study.DRILLS) == {
        path.stem for path in study.DRILL_DIR.glob("*.md") if path.name != "README.md"
    }
