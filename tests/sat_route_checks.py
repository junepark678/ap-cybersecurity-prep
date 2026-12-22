"""Offline SAT route/panel verification. See check_routes() result schema below."""

from __future__ import annotations

import json
from collections import Counter
from fractions import Fraction
from pathlib import Path
from statistics import mean
from typing import Any

import yaml
from apcy.sat_items import item_hash
from apcy.yamlio import load_yaml

ROOT = Path(__file__).resolve().parents[1]
REVIEWERS = ("Astra", "Terra", "Sol")


def check_routes(form: str, *, reviews: Path) -> dict[str, Any]:
    """Validate blueprint paths and reviews/<form>/panel.json.

    Returns ``{form, paths, modules}``; each path has presented/scored counts and
    ``bands`` keyed by item id with three votes and lower/opening/upper bounds.
    Module entries contain presented/scored counts and mean opening rating.
    Raises ValueError on any stale, incomplete, malformed, or invalid evidence.
    """
    blueprint = yaml.safe_load((ROOT / "blueprints/sat" / f"{form}.yaml").read_text())
    panel_path = reviews / "panel.json"
    panel = json.loads(panel_path.read_text())
    modules = {m["id"]: m for m in blueprint["modules"]}
    slots = {slot["id"]: slot for module in modules.values() for slot in module["slots"]}
    if set(panel) != set(slots):
        missing = sorted(set(slots) - set(panel))
        extra = sorted(set(panel) - set(slots))
        raise ValueError(f"panel coverage mismatch: missing={missing}, extra={extra}")

    bands: dict[str, dict[str, Any]] = {}
    for item_id, record in panel.items():
        item = load_yaml(ROOT / "items/sat" / form / f"{item_id}.yaml")
        current_hash = item_hash(item, ROOT / "items/sat" / form)
        if record.get("hash") != current_hash:
            raise ValueError(f"stale hash for {item_id}")
        votes = record.get("votes")
        if not isinstance(votes, list) or len(votes) != 3:
            raise ValueError(f"{item_id}: expected three ordered votes")
        vals = []
        for vote in votes:
            if not isinstance(vote, list) or len(vote) != 2:
                raise ValueError(f"{item_id}: malformed vote")
            value, reason = vote
            if type(value) is not int or value not in (1, 2, 3):
                raise ValueError(f"{item_id}: vote must be integer 1, 2, or 3")
            if not isinstance(reason, str) or not reason.strip():
                raise ValueError(f"{item_id}: reason must be nonblank")
            vals.append(value)
        bands[item_id] = {"reviewers": list(REVIEWERS), "votes": vals}

    path_results = {}
    module_acc: dict[str, list[int]] = {m: [] for m in modules}
    module_presented = Counter()
    for path in blueprint["paths"]:
        rows = [slot for module_id in path["modules"] for slot in modules[module_id]["slots"]]
        scored = [s for s in rows if not s["pretest"]]
        if (len(rows), len(scored), sum(modules[m]["minutes"] for m in path["modules"])) != (
            98,
            90,
            134,
        ):
            raise ValueError(f"{path['id']}: route totals are not 98/90/134")
        if sum(bool(s["pretest"]) for s in rows) != 8:
            raise ValueError(f"{path['id']}: expected eight pretests")
        for module_id in path["modules"]:
            selected = modules[module_id]["slots"]
            module_presented[module_id] += len(selected)
            module_acc[module_id].extend(sorted(bands[s["id"]]["votes"])[1] for s in selected)
        sections = {}
        for label, section_rows in (("presented", rows), ("scored", scored)):
            reviewer_means = [
                Fraction(
                    sum(panel[s["id"]]["votes"][i][0] for s in section_rows), len(section_rows)
                )
                for i in range(3)
            ]
            lower, opening, upper = sorted(reviewer_means)
            if upper - lower < Fraction(1, 2) or not lower < opening < upper:
                raise ValueError(
                    f"{path['id']} {label}: invalid reviewer mean band {reviewer_means}"
                )
            sections[label] = {
                "reviewer_means": dict(zip(REVIEWERS, reviewer_means)),
                "lower": lower,
                "opening": opening,
                "upper": upper,
            }
        path_results[path["id"]] = {
            "presented": len(rows),
            "scored": len(scored),
            "rating_bands": sections,
            "pretest": len(rows) - len(scored),
            "minutes": sum(modules[m]["minutes"] for m in path["modules"]),
            "domains": dict(Counter(s["domain"] for s in scored)),
            "bands": {s["id"]: bands[s["id"]] for s in rows},
        }
    return {
        "form": form,
        "paths": path_results,
        "modules": {
            m: {"presented": module_presented[m], "mean_rating": mean(v)}
            for m, v in module_acc.items()
        },
        "bands": bands,
    }
