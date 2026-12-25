"""Generate and check the stable Trainer skill catalogue from repository taxonomies."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[3]
OUTPUT = ROOT / "trainer" / "skills.json"


def build_skills() -> dict[str, Any]:
    skills: list[dict[str, Any]] = []
    order = 0
    for unit_path in sorted((ROOT / "specs/framework").glob("unit-*.yaml")):
        unit = yaml.safe_load(unit_path.read_text(encoding="utf-8"))
        title = unit["unit"]["title"]
        unit_id = str(unit["unit"]["id"])
        for topic in unit["topics"]:
            order += 1
            topic_id = topic["id"]
            skills.append(
                {
                    "id": f"cy-{topic_id.replace('.', '-')}",
                    "program": "cy",
                    "group": f"cy-u{unit_id}",
                    "group_title": title,
                    "title": topic["title"],
                    "order": order,
                    "source": topic_id,
                }
            )

    strands = yaml.safe_load(
        (ROOT / "blueprints/calculus-bc/strands.yaml").read_text(encoding="utf-8")
    )["strands"]
    unit_titles = {i: f"Unit {i}" for i in range(1, 11)}
    for order, strand in enumerate(strands, 1):
        skills.append(
            {
                "id": f"bc-{strand['id']}",
                "program": "bc",
                "group": f"bc-u{strand['unit']}",
                "group_title": unit_titles[strand["unit"]],
                "title": strand["label"],
                "order": order,
                "source": strand["id"],
            }
        )

    profile = json.loads((ROOT / "profiles/sat/1.json").read_text(encoding="utf-8"))
    sat_order = {"sat-rw": 0, "sat-math": 0}
    for domain in profile["domains"]:
        program = "sat-rw" if domain["id"].startswith("RW-") else "sat-math"
        for item in domain["skills"]:
            sat_order[program] += 1
            skills.append(
                {
                    "id": f"sat-{item['id'].lower()}",
                    "program": program,
                    "group": f"sat-{domain['id'].lower()}",
                    "group_title": domain["label"],
                    "title": item["label"],
                    "order": sat_order[program],
                    "source": item["id"],
                }
            )

    result = {"schema_version": 1, "skills": skills}
    counts = {
        program: sum(row["program"] == program for row in skills)
        for program in ("cy", "bc", "sat-rw", "sat-math")
    }
    groups = {
        program: len({row["group"] for row in skills if row["program"] == program})
        for program in counts
    }
    if counts != {"cy": 24, "bc": 74, "sat-rw": 10, "sat-math": 20}:
        raise ValueError(f"Trainer taxonomy counts changed: {counts}")
    if groups != {"cy": 5, "bc": 10, "sat-rw": 4, "sat-math": 4}:
        raise ValueError(f"Trainer taxonomy groups changed: {groups}")
    return result


def generate() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(
        json.dumps(build_skills(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def check() -> None:
    expected = json.dumps(build_skills(), ensure_ascii=False, indent=2) + "\n"
    if not OUTPUT.exists() or OUTPUT.read_text(encoding="utf-8") != expected:
        raise ValueError("trainer/skills.json is stale; run `uv run apcy trainer skills generate`")
