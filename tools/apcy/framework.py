"""`apcy framework check`: structural counts and id rules for the clean framework index.

Files under specs/framework/ (written by milestone A1), one per unit and one for skills:

* ``unit-1.yaml`` .. ``unit-5.yaml``: ``unit`` is a mapping whose ``id`` is the unit number
  (``1``..``5``; a bare number is accepted too), and ``topics`` sits at the top level of the file.
  ``id`` and ``topics`` together at the top level, or both under ``unit:``, are read as well.
  Each topic has ``id`` and ``learning_objectives``; each learning objective has ``id`` and
  ``essential_knowledge``; each essential-knowledge entry has ``id``. ``los`` and ``eks`` are read
  as aliases of ``learning_objectives`` and ``essential_knowledge``. Other keys are ignored here.
* ``skills.yaml``: a mapping with ``skills``, a list of mappings with ``id`` (``1.A`` ...).

Ids are CED-style: topic ``1.1``, learning objective ``1.1.A``, essential knowledge ``1.1.A.1``.
Topic numbers run 1.. in a unit, learning-objective letters run A.. in a topic and essential-
knowledge numbers run 1.. in a learning objective, with no gaps.

Units may be staged: files that are absent are skipped with a notice, and the totals are only
asserted once all five units are present.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

from apcy import framework_constants as K
from apcy.schemas import schema_dir
from apcy.yamlio import LoadError, load_yaml


def _patterns() -> dict[str, re.Pattern[str]]:
    common = json.loads((schema_dir() / "common.schema.json").read_text(encoding="utf-8"))
    defs = common["$defs"]
    return {
        name: re.compile(defs[name]["pattern"]) for name in ("unit", "topic", "lo", "ek", "skill")
    }


def _mapping(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _entries(value: Any) -> list[dict[str, Any]]:
    return [entry for entry in value if isinstance(entry, dict)] if isinstance(value, list) else []


def _children(parent: dict[str, Any], *names: str) -> list[dict[str, Any]]:
    """The entries under the first of `names` that the parent has."""
    for name in names:
        if name in parent:
            return _entries(parent[name])
    return []


def _text(identifier: Any) -> str | None:
    """An id as text; a bare unit number such as 4 counts as '4'."""
    if isinstance(identifier, bool):
        return None
    if isinstance(identifier, int):
        return str(identifier)
    return identifier if isinstance(identifier, str) else None


def _last(identifier: str) -> str:
    return identifier.rsplit(".", 1)[-1]


def _parent(identifier: str) -> str:
    return identifier.rsplit(".", 1)[0]


def _sequence_errors(where: str, noun: str, got: list[str], wanted: list[str]) -> list[str]:
    if got == wanted:
        return []
    return [f"{where}: {noun} numbering is not gap-free from the start: {got}, expected {wanted}"]


def check_framework(root: Path) -> tuple[list[str], list[str]]:
    """Return (errors, notices) for the index under `root`."""
    errors: list[str] = []
    notices: list[str] = []
    patterns = _patterns()
    seen: dict[str, str] = {}

    def claim(identifier: Any, where: str, kind: str) -> bool:
        text = _text(identifier)
        if text is None or not patterns[kind].fullmatch(text):
            errors.append(f"{where}: {kind} id {identifier!r} does not match the {kind} pattern")
            return False
        key = f"{kind}:{text}"
        if key in seen:
            errors.append(f"{where}: duplicate id {text} (first used in {seen[key]})")
            return False
        seen[key] = where
        return True

    present: dict[int, dict[str, int]] = {}
    for number in range(1, K.UNITS + 1):
        path = root / f"unit-{number}.yaml"
        if not path.exists():
            notices.append(f"{path}: not present, unit {number} not checked")
            continue
        try:
            data = load_yaml(path)
        except LoadError as error:
            errors.append(str(error))
            continue
        top = _mapping(data)
        unit = _mapping(top.get("unit")) if isinstance(top.get("unit"), dict) else top
        unit_id = _text(unit.get("id"))
        label = str(path)
        if unit_id != str(number):
            errors.append(f"{label}: unit id is {unit.get('id')!r}, expected '{number}'")
        claim(unit.get("id"), label, "unit")
        topics = _children(top, "topics") or _children(unit, "topics")
        counts = {"topics": 0, "los": 0, "eks": 0}
        topic_ids: list[str] = []
        for topic in topics:
            counts["topics"] += 1
            topic_id = _text(topic.get("id"))
            where = f"{label}: topic {topic_id}"
            claim(topic.get("id"), where, "topic")
            if topic_id is not None:
                topic_ids.append(_last(topic_id))
                if _parent(topic_id) != str(number):
                    errors.append(f"{where}: topic is not in unit {number}")
            lo_ids: list[str] = []
            for lo in _children(topic, "learning_objectives", "los"):
                counts["los"] += 1
                lo_id = _text(lo.get("id"))
                where_lo = f"{label}: lo {lo_id}"
                claim(lo.get("id"), where_lo, "lo")
                if lo_id is not None:
                    lo_ids.append(_last(lo_id))
                    if topic_id is not None and _parent(lo_id) != topic_id:
                        errors.append(f"{where_lo}: lo is not under topic {topic_id}")
                ek_ids: list[str] = []
                for ek in _children(lo, "essential_knowledge", "eks"):
                    counts["eks"] += 1
                    ek_id = _text(ek.get("id"))
                    where_ek = f"{label}: ek {ek_id}"
                    claim(ek.get("id"), where_ek, "ek")
                    if ek_id is not None:
                        ek_ids.append(_last(ek_id))
                        if lo_id is not None and _parent(ek_id) != lo_id:
                            errors.append(f"{where_ek}: ek is not under lo {lo_id}")
                errors += _sequence_errors(
                    where_lo, "ek", ek_ids, [str(n) for n in range(1, len(ek_ids) + 1)]
                )
            errors += _sequence_errors(
                where, "lo letter", lo_ids, [chr(ord("A") + n) for n in range(len(lo_ids))]
            )
        errors += _sequence_errors(
            label, "topic", topic_ids, [str(n) for n in range(1, len(topic_ids) + 1)]
        )
        present[number] = counts
        wanted = {
            "topics": K.TOPICS_PER_UNIT[number - 1],
            "los": K.LOS_PER_UNIT[number - 1],
            "eks": K.EKS_PER_UNIT[number - 1],
        }
        for name, expected in wanted.items():
            if counts[name] != expected:
                errors.append(
                    f"{label}: unit {number} has {counts[name]} {name}, expected {expected}"
                )

    if len(present) == K.UNITS:
        for name, expected in (("topics", K.TOPICS), ("los", K.LOS), ("eks", K.EKS)):
            total = sum(counts[name] for counts in present.values())
            if total != expected:
                errors.append(f"{root}: index has {total} {name}, expected {expected}")
    elif present:
        notices.append(f"{root}: only units {sorted(present)} present, totals not checked")

    skills_path = root / "skills.yaml"
    if skills_path.exists():
        try:
            data = load_yaml(skills_path)
        except LoadError as error:
            errors.append(str(error))
        else:
            skills = _entries(_mapping(data).get("skills"))
            for skill in skills:
                claim(skill.get("id"), f"{skills_path}: skill {skill.get('id')}", "skill")
            if len(skills) != K.SKILLS:
                errors.append(f"{skills_path}: {len(skills)} skills, expected {K.SKILLS}")
    else:
        notices.append(f"{skills_path}: not present, skills not checked")
    return errors, notices


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="apcy framework")
    sub = parser.add_subparsers(dest="action", required=True)
    check = sub.add_parser("check", help="check the framework index counts and ids")
    check.add_argument("--root", default="specs/framework", help="directory of index files")
    arguments = parser.parse_args(argv)
    root = Path(arguments.root)
    errors, notices = check_framework(root)
    for notice in notices:
        print(f"notice: {notice}")
    for error in errors:
        print(error, file=sys.stderr)
    if errors:
        print(f"apcy framework check: {len(errors)} problem(s)", file=sys.stderr)
        return 1
    print("apcy framework check: ok")
    return 0
