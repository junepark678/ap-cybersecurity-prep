"""Read the topic drills under study/drills as `d` items. Nothing there is written.

Drill `q03` of topic 3.4 is item `cy-3-4-d03`. `option_evidence` becomes each option's feedback.
The drills were reviewed and their computed keys are proved where they live (`apcy verify
study/drills`), so they need no blind solve here. Their `rev` comes from the skill's lock: a drill
edited in study/drills takes the next revision when the skill is locked again.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Any

from apcy import drill_bank
from apcy.yamlio import LoadError

if TYPE_CHECKING:
    from apcy.trainer.load import Item, Report


def convert(drill: dict[str, Any]) -> dict[str, Any]:
    verification = drill.get("verification") or {}
    hook = verification.get("hook") if verification.get("kind") == "computed" else None
    return {
        "id": f"cy-{drill['topic'].replace('.', '-')}-d{drill['number']:02d}",
        "rev": 1,
        "difficulty": drill["difficulty"],
        "est_seconds": drill["est_seconds"],
        "tags": {"lo": [drill["lo"]], "code": drill["skill"]},
        "passage": (drill.get("stimulus") or {}).get("blocks"),
        "stem": drill["stem"],
        "answer": {
            "kind": "choice",
            "order": "fixed" if drill["option_order"] == "fixed" else "shuffle",
            "options": [
                {
                    "id": letter.lower(),
                    "correct": letter == drill["key"],
                    "content": drill["options"][letter],
                    "feedback": drill["option_evidence"][letter],
                }
                for letter in "ABCD"
            ],
        },
        "explanation": drill["explanation"],
        "origin": {"kind": "drill", "from": drill["id"]},
        "check": {"kind": "machine", "hook": hook} if hook else {"kind": "blind"},
    }


def drill_items(root: Path, report: Report) -> dict[str, list[Item]]:
    """Items by skill id."""
    from apcy.trainer.load import Item, item_line, read_yaml

    drills = root / drill_bank.ROOT
    if not drills.is_dir():
        return {}
    errors: list[str] = []
    topics = drill_bank.discover(drills, errors)
    report.problems.extend(errors)
    found: dict[str, list[Item]] = {}
    for files in topics.values():
        for path in files:
            relative = path.relative_to(root).as_posix()
            try:
                drill = read_yaml(path)
                data = convert(drill)
            except (LoadError, KeyError, TypeError, AttributeError) as error:
                report.add(relative, f"cannot import this drill: {error!r}")
                continue
            line = item_line(path.read_text(encoding="utf-8"), drill["id"])
            skill = data["id"].rsplit("-", 1)[0]
            found.setdefault(skill, []).append(Item(data, "drill", relative, line))
    return found


def with_revs(items: list[Item], lock: dict[str, Any] | None) -> list[Item]:
    from apcy.trainer.lock import item_hash

    locked = (lock or {}).get("items", {})
    for item in items:
        row = locked.get(item.id)
        if row:
            item.data["rev"] = row["rev"] + (row["hash"] != item_hash(item.data))
    return items
