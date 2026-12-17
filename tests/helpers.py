"""Shared helpers for contract tests."""

from __future__ import annotations

import shutil
from collections.abc import Callable
from pathlib import Path
from typing import Any

import yaml
from apcy.validate import Report, validate_path
from apcy.yamlio import load_yaml

FIXTURES = Path("exams/fixtures")


def copy_fixture(tmp_path: Path, name: str = "fx-mini") -> Path:
    target = tmp_path / name
    shutil.copytree(FIXTURES / name, target)
    return target


def edit_yaml(path: Path, change: Callable[[dict[str, Any]], None]) -> None:
    data = load_yaml(path)
    change(data)
    path.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True), encoding="utf-8")


def run_validate(path: Path) -> list[str]:
    report = Report()
    validate_path(path, report)
    return report.errors


LO_KEYS = {"long": ("learning_objectives", "essential_knowledge"), "short": ("los", "eks")}


def build_index(root: Path, style: str = "long") -> None:
    """Write a complete fixture framework index that satisfies every constant.

    Both layouts the clean index uses are available: "long" (unit id as text, `learning_objectives`
    and `essential_knowledge`) and "short" (unit id as a number, `los` and `eks`). In both the
    `unit` mapping holds the id and `topics` is at the top level.
    """
    from apcy import framework_constants as K

    los_key, eks_key = LO_KEYS[style]
    los_per_topic = [
        [3, 3, 3, 2, 2],
        [7, 3, 2, 3],
        [3, 2, 2, 4, 5],
        [4, 4, 4, 4],
        [4, 4, 3, 3, 3, 2],
    ]
    root.mkdir(parents=True, exist_ok=True)
    for unit in range(1, K.UNITS + 1):
        lo_total = sum(los_per_topic[unit - 1])
        base, extra = divmod(K.EKS_PER_UNIT[unit - 1], lo_total)
        topics = []
        lo_index = 0
        for topic_number, count in enumerate(los_per_topic[unit - 1], start=1):
            los = []
            for lo_number in range(count):
                lo_id = f"{unit}.{topic_number}.{chr(ord('A') + lo_number)}"
                eks = base + (1 if lo_index < extra else 0)
                lo_index += 1
                los.append(
                    {"id": lo_id, eks_key: [{"id": f"{lo_id}.{k}"} for k in range(1, eks + 1)]}
                )
            topics.append({"id": f"{unit}.{topic_number}", los_key: los})
        data = {
            "schema_version": 1,
            "unit": {"id": unit if style == "short" else str(unit)},
            "topics": topics,
        }
        (root / f"unit-{unit}.yaml").write_text(
            yaml.safe_dump(data, sort_keys=False), encoding="utf-8"
        )
    skills = [{"id": f"{c}.{chr(ord('A') + k)}"} for c in range(1, 5) for k in range(4)]
    (root / "skills.yaml").write_text(yaml.safe_dump({"skills": skills}), encoding="utf-8")
