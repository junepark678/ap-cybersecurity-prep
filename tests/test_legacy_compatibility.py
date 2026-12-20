"""Pin the five released exam packages before the catalogue expands."""

from __future__ import annotations

import json
from pathlib import Path

from apcy.assemble import main as compile_exam
from apcy.yamlio import load_yaml

ROOT = Path(__file__).resolve().parents[1]
LEGACY_BASELINE = (
    ("exam-1", "7d3b6ad14cf35c499437f7ed257237d6853c5c71550a30a268ee2eddbe16194c"),
    ("exam-2", "7a8652e3a47de270aa307ef5c37484657221608a725375422848aed698353732"),
    ("exam-3", "2652418e05098a1ae0589e3b49bfdb02387a3fcca9cc84f33f91fa778980acff"),
    ("exam-4", "1f57bd8fce6127d9e5de47a42ba27c1c85c1068b5984568c308a523efcbcec80"),
    ("exam-5", "e683eb07d2098a3f76c09fdbafbe8b0c5de8297910b533cc6a9efb7754045e0f"),
)


def test_legacy_exam_packages_remain_compatible(tmp_path: Path) -> None:
    released = load_yaml(ROOT / "exams/released.yaml")["exams"]
    positions = []
    for exam, _ in LEGACY_BASELINE:
        matches = [index for index, entry in enumerate(released) if entry == exam]
        assert len(matches) == 1, f"{exam}: expected exactly one entry in exams/released.yaml"
        positions.append(matches[0])
    assert positions == sorted(positions), "legacy exam IDs changed their released order"

    for exam, expected_hash in LEGACY_BASELINE:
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
