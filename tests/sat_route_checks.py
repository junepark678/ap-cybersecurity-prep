"""Offline SAT route/panel verification. See check_routes() result schema below."""

from __future__ import annotations

import json
from collections import Counter
from fractions import Fraction
from pathlib import Path
from typing import Any

from apcy.sat_items import hashes, load_form_items
from apcy.yamlio import load_yaml

ROOT = Path(__file__).resolve().parents[1]
REVIEWERS = ("Astra", "Terra", "Sol")


def check_routes(form: str, *, reviews: Path) -> dict[str, Any]:
    """Return per-item votes and medians, module means and the four path totals."""
    blueprint = load_yaml(ROOT / "blueprints/sat" / f"{form}.yaml")
    items, problems = load_form_items(ROOT / "items/sat", form)
    if problems:
        raise ValueError(f"{form} has invalid items: {problems}")
    current = hashes(items, ROOT / "items/sat" / form)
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
        if record.get("hash") != current[item_id]:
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
        bands[item_id] = {"reviewers": list(REVIEWERS), "votes": vals, "median": sorted(vals)[1]}

    summaries = {}
    for name, module in modules.items():
        summary = {}
        for label in ("presented", "scored"):
            values = [
                bands[slot["id"]]["median"]
                for slot in module["slots"]
                if label == "presented" or not slot["pretest"]
            ]
            count = (27 if name.startswith("r") else 22) - (2 if label == "scored" else 0)
            if len(values) != count:
                raise ValueError(f"{name}: expected {count} {label} items")
            summary[label] = {"count": count, "mean": Fraction(sum(values), count)}
        summaries[name] = summary
    for section in ("r", "m"):
        for label in ("presented", "scored"):
            lower, opening, upper = (
                summaries[section + suffix][label]["mean"] for suffix in ("2-lower", "1", "2-upper")
            )
            if not lower < opening < upper or upper - lower < Fraction(1, 2):
                raise ValueError(
                    f"{section} {label} separation failed: {lower}, {opening}, {upper}"
                )

    path_results = {}
    choices = {"l": "lower", "u": "upper"}
    expected = {
        r + m: ["r1", "r2-" + rw, "m1", "m2-" + math]
        for r, rw in choices.items()
        for m, math in choices.items()
    }
    if (
        len(blueprint["paths"]) != 4
        or {p["id"]: p["modules"] for p in blueprint["paths"]} != expected
    ):
        raise ValueError("expected four routes through both sections")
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
        path_results[path["id"]] = {
            "presented": len(rows),
            "scored": len(scored),
            "pretest": len(rows) - len(scored),
            "minutes": sum(modules[m]["minutes"] for m in path["modules"]),
            "domains": dict(Counter(s["domain"] for s in rows)),
            "scored_domains": dict(Counter(s["domain"] for s in scored)),
        }
    for field in ("domains", "scored_domains"):
        if any(path[field] != path_results["ll"][field] for path in path_results.values()):
            raise ValueError(f"routes differ in {field}")
    return {"form": form, "paths": path_results, "modules": summaries, "bands": bands}
