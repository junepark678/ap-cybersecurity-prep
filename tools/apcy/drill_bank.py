"""The topic drill source tree. Only this bank has manifest-free question sets."""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path
from typing import Any

from apcy.framework_constants import TOPICS_PER_UNIT

ROOT = Path("study/drills")
SHEETS = ("worksheet.md", "answers.md")
DEMANDS = ("recognition", "application", "reasoning")
DEMAND = re.compile(rf"({'|'.join(DEMANDS)})\b")
ITEM = re.compile(r"q0[1-4]\.yaml")
FIGURE = re.compile(r"[a-z0-9][a-z0-9._-]*\.svg")
Topics = dict[Path, dict[Path, dict[str, Any]]]


def bank_root(path: Path) -> Path | None:
    """Dispatch only paths inside study/drills, never arbitrary folders of items."""
    for parent in (*reversed(path.parents), path):
        if parent.name == "exams":
            return None
        if parent.name == "drills" and parent.parent.name == "study":
            return parent
    return None


def discover(path: Path, errors: list[str]) -> dict[Path, list[Path]]:
    """Return whole topics, including siblings when an item path is requested.

    Inspect every entry at each selected level. A glob for qNN.yaml alone would
    quietly drop misspellings, extra items, orphan sheets and misplaced records.
    """
    root = bank_root(path)
    assert root is not None
    topics: dict[Path, list[Path]] = {}
    if not root.is_dir() or root.is_symlink() or root.parent.is_symlink():
        errors.append(f"{root}: expected a study/drills directory")
        return topics

    def children(directory: Path, *, whole: bool = False) -> list[Path]:
        selected = []
        for entry in sorted(directory.iterdir()):
            if not whole and not (entry.is_relative_to(path) or path.is_relative_to(entry)):
                continue
            if entry.is_symlink():
                errors.append(f"{entry}: symbolic links are not allowed in topic drills")
            elif entry.name != "README.md" or not entry.is_file():
                selected.append(entry)
        return selected

    def read_topic(topic: Path) -> None:
        items = []
        for entry in children(topic, whole=True):
            if entry.name in SHEETS and entry.is_file():
                continue
            if entry.name == "items" and entry.is_dir():
                for item in children(entry, whole=True):
                    if item.is_file() and ITEM.fullmatch(item.name):
                        items.append(item)
                    else:
                        errors.append(f"{item}: expected items/q01.yaml through q04.yaml")
            elif entry.name == "figures" and entry.is_dir():
                for figure in children(entry, whole=True):
                    if not figure.is_file() or not FIGURE.fullmatch(figure.name):
                        errors.append(f"{figure}: expected a local SVG figure")
            else:
                errors.append(f"{entry}: unexpected topic drill path")
        if len(items) not in (3, 4) or [p.stem for p in items] != [
            f"q{i:02d}" for i in range(1, len(items) + 1)
        ]:
            errors.append(f"{topic}: expected 3 or 4 consecutive items starting at q01.yaml")
        topics[topic] = items

    for unit in children(root):
        if unit.name == "generated" and unit.is_dir():
            continue  # The independent apcy drills generate command owns this tree.
        match = re.fullmatch(r"unit-([1-5])", unit.name)
        if not match or not unit.is_dir():
            errors.append(f"{unit}: expected unit-N under study/drills")
            continue
        number = int(match[1])
        allowed = {f"topic-{number}.{i + 1}" for i in range(TOPICS_PER_UNIT[number - 1])}
        entries = children(unit)
        if not entries:
            errors.append(f"{unit}: no topic directories found")
        for topic in entries:
            if topic.name not in allowed or not topic.is_dir():
                errors.append(f"{topic}: expected a framework topic-N.M for {unit.name}")
                continue
            read_topic(topic)
    if path != root and not any(
        path in (topic.parent, topic, topic / "items", *items) for topic, items in topics.items()
    ):
        errors.append(f"{path}: no such drill unit, topic or item")
    return topics


def check_topic(topic: Path, items: dict[Path, dict[str, Any]], errors: list[str]) -> None:
    code = topic.name.removeprefix("topic-")
    exam = "drill-" + code.replace(".", "-")
    levels = set()
    for path, item in items.items():
        expected = {
            "unit": code.split(".")[0],
            "topic": code,
            "bank": "drill",
            "exam": exam,
            "id": f"{exam}-{path.stem}",
            "number": int(path.stem[1:]),
            "set_id": None,
        }
        for name, value in expected.items():
            if item[name] != value:
                errors.append(f"{path}: {name}: expected {value!r}, got {item[name]!r}")
        if "ref" in (item["stimulus"] or {}):
            errors.append(f"{path}: stimulus: only inline blocks or null are allowed")
        demand = DEMAND.match(item.get("review_note", ""))
        if demand:
            levels.add(demand[1])
        else:
            errors.append(f"{path}: review_note: start with one of {', '.join(DEMANDS)}")
    if missing := set(DEMANDS) - levels:
        errors.append(f"{topic}: missing demand: {', '.join(sorted(missing))}")


def check_balance(topics: Topics, errors: list[str]) -> None:
    counts: dict[Path, Counter[str]] = {}
    for topic, items in topics.items():
        counts.setdefault(topic.parent, Counter()).update(item["key"] for item in items.values())
    for unit, keys in counts.items():
        target = keys.total() / 4
        for letter in "ABCD":
            if abs(keys[letter] - target) > 3:
                errors.append(
                    f"{unit}: key {letter} occurs {keys[letter]} times, expected {target:g} ±3"
                )
