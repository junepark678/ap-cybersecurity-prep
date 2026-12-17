"""`apcy framework check`: structural counts and id rules for the clean framework index.

Expected files under specs/framework/ (written by milestone A1):

* ``unit-1.yaml`` .. ``unit-5.yaml``: a mapping with ``id`` (``U1``..``U5``) and ``topics``; each
  topic has ``id`` and ``los``; each LO has ``id`` and ``eks``; each EK has ``id``. The same
  mapping may sit under a top-level ``unit:`` key. Other keys are ignored here.
* ``skills.yaml``: a mapping with ``skills``, a list of mappings with ``id``.

Files that are absent are skipped with a notice, so the check can be registered before A1 lands.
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


def check_framework(root: Path) -> tuple[list[str], list[str]]:
    """Return (errors, notices) for the index under `root`."""
    errors: list[str] = []
    notices: list[str] = []
    patterns = _patterns()
    seen: dict[str, str] = {}

    def claim(identifier: Any, where: str, kind: str) -> bool:
        if not isinstance(identifier, str) or not patterns[kind].fullmatch(identifier):
            errors.append(f"{where}: {kind} id {identifier!r} does not match the {kind} pattern")
            return False
        if identifier in seen:
            errors.append(f"{where}: duplicate id {identifier} (first used in {seen[identifier]})")
            return False
        seen[identifier] = where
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
        unit = _mapping(_mapping(data).get("unit", data))
        label = str(path)
        if unit.get("id") != f"U{number}":
            errors.append(f"{label}: unit id is {unit.get('id')!r}, expected 'U{number}'")
        claim(unit.get("id"), label, "unit")
        counts = {"topics": 0, "los": 0, "eks": 0}
        for topic in _entries(unit.get("topics")):
            counts["topics"] += 1
            topic_id = topic.get("id")
            where = f"{label}: topic {topic_id}"
            claim(topic_id, where, "topic")
            if isinstance(topic_id, str) and not topic_id.startswith(f"{number}."):
                errors.append(f"{where}: topic is not in unit U{number}")
            lo_numbers = []
            for lo in _entries(topic.get("los")):
                counts["los"] += 1
                lo_id = lo.get("id")
                where_lo = f"{label}: lo {lo_id}"
                claim(lo_id, where_lo, "lo")
                if isinstance(lo_id, str) and isinstance(topic_id, str):
                    if not lo_id.startswith(topic_id + "."):
                        errors.append(f"{where_lo}: lo is not under topic {topic_id}")
                    elif lo_id.removeprefix(topic_id + ".").isdigit():
                        lo_numbers.append(int(lo_id.removeprefix(topic_id + ".")))
                ek_numbers = []
                for ek in _entries(lo.get("eks")):
                    counts["eks"] += 1
                    ek_id = ek.get("id")
                    where_ek = f"{label}: ek {ek_id}"
                    claim(ek_id, where_ek, "ek")
                    if isinstance(ek_id, str) and isinstance(lo_id, str):
                        if not ek_id.startswith(lo_id + "."):
                            errors.append(f"{where_ek}: ek is not under lo {lo_id}")
                        elif ek_id.removeprefix(lo_id + ".").isdigit():
                            ek_numbers.append(int(ek_id.removeprefix(lo_id + ".")))
                if ek_numbers != list(range(1, len(ek_numbers) + 1)):
                    errors.append(f"{where_lo}: ek numbering is not gap-free from 1: {ek_numbers}")
            if lo_numbers != list(range(1, len(lo_numbers) + 1)):
                errors.append(f"{where}: lo numbering is not gap-free from 1: {lo_numbers}")
        present[number] = counts
        wanted = {
            "topics": K.TOPICS_PER_UNIT[number - 1],
            "los": K.LOS_PER_UNIT[number - 1],
            "eks": K.EKS_PER_UNIT[number - 1],
        }
        for name, expected in wanted.items():
            if counts[name] != expected:
                errors.append(
                    f"{label}: unit U{number} has {counts[name]} {name}, expected {expected}"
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
