"""Synthetic Calculus BC projections built from a blueprint, for the projection tests.

A projection holds the planning fields of drafted questions and, for multiple choice, four
placeholder options and the key. Nothing here is a question; it is the plan read back as a
projection, so conformance holds by construction until a test changes something.
"""

from __future__ import annotations

from typing import Any

from apcy import bc_blueprint_constants as K


def projected_mcq(slot: dict[str, Any], key: str | None = None) -> dict[str, Any]:
    numeric = slot["option_order"] == "natural-numeric"
    texts = ["1", "2", "3", "4"] if numeric else [f"Synthetic option {c}" for c in "ABCD"]
    item = {
        name: slot[name]
        for name in (
            "id",
            "number",
            "module",
            "unit",
            "strand",
            "skill_group",
            "representation",
            "figure",
            "family",
            "context",
            "answer_form",
            "check",
            "difficulty",
            "option_order",
        )
    }
    item["calculator"] = {
        "class": slot["calculator"]["class"],
        "ops": list(slot["calculator"]["ops"]),
    }
    item["key"] = key or slot["planned_key"]
    item["options"] = [{"id": c, "text": t} for c, t in zip("ABCD", texts, strict=True)]
    return item


def projected_frq(question: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": question["id"],
        "number": question["number"],
        "module": question["module"],
        "scope": question["scope"],
        "theme": question["theme"],
        "setting": question["setting"],
        "parts": [
            {
                "part": part["part"],
                "strand": part["strand"],
                "calculator": {
                    "class": part["calculator"]["class"],
                    "ops": list(part["calculator"]["ops"]),
                },
                "answer_form": part["answer_form"],
                "check": part["check"],
                "points": [
                    {"id": p["id"], "skill_group": p["skill_group"]} for p in part["points"]
                ],
            }
            for part in question["parts"]
        ],
    }


def build_projection(form: dict[str, Any], *, frq: bool = True) -> dict[str, Any]:
    """Every slot of the form (and, unless `frq` is false, every question) as a projection."""
    items = [projected_mcq(slot) for slot in form["slots"]]
    if frq:
        items += [projected_frq(question) for question in form["frq"]]
    return {
        "schema_version": 1,
        "revision": K.REVISION,
        "program": K.PROGRAM,
        "edition": K.EDITION,
        "form": form["form"],
        "items": items,
    }
