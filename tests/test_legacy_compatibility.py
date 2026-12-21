"""Pin the five released exam packages before the catalogue expands."""

from __future__ import annotations

import json
from pathlib import Path

from apcy.assemble import main as compile_exam
from apcy.yamlio import load_yaml

ROOT = Path(__file__).resolve().parents[1]
LEGACY_BASELINE = json.loads((ROOT / "tests/fixtures/legacy-package-hashes.json").read_text())


def test_legacy_exam_packages_remain_compatible(tmp_path: Path) -> None:
    released = load_yaml(ROOT / "exams/released.yaml")["exams"]
    positions = []
    for exam in LEGACY_BASELINE:
        matches = [index for index, entry in enumerate(released) if entry == exam]
        assert len(matches) == 1, f"{exam}: expected exactly one entry in exams/released.yaml"
        positions.append(matches[0])
    assert positions == sorted(positions), "legacy exam IDs changed their released order"

    for exam, expected_hash in LEGACY_BASELINE.items():
        output = tmp_path / exam
        assert compile_exam([str(ROOT / "exams" / exam), "-o", str(output)]) == 0
        package = json.loads((output / "package.json").read_text(encoding="utf-8"))
        assert package["exam"] == exam, f"{exam}: compiled package ID changed"
        assert package["exam_hash"] == expected_hash, f"{exam}: compiled exam hash changed"
        assert len(package["section1"]["questions"]) == 60, f"{exam}: question count changed"
        assert len(package["answers"]["keys"]) == 60, f"{exam}: answer-key count changed"
        assert [row["number"] for row in package["answers"]["keys"]] == [
            row["number"] for row in package["section1"]["questions"]
        ], f"{exam}: answer keys no longer correspond to questions"
        criteria = [
            rule
            for part in package["answers"]["scoring"]["parts"]
            for rule in part["earn_rules"]
            if rule["points"] == 1
        ]
        assert len(criteria) == 14, f"{exam}: one-point scored criterion count changed"
