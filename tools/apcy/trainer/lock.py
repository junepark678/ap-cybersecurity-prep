"""`lock.json` pins every id of a skill to the revision and text the learner reads.

`items` maps a drill or hand-written id to `{rev, hash}`; the hash covers the passage, stem, answer
(key and feedback included) and explanation. `templates` maps a template key to `{version, count,
digest}` over all its variants. A change without a higher rev, or an id that goes away without a
row in trainer/withdrawn.yaml, is refused both by the check and by `apcy trainer lock`.
"""

from __future__ import annotations

import hashlib
import json
import re
from typing import Any

from apcy.trainer.load import Bank, Report, Skill

LEARNER_FIELDS = ("passage", "stem", "answer", "explanation")
TEMPLATE_KEY = re.compile(r"-(t\d{1,2})[emh]-\d{3}$")


def digest(value: Any) -> str:
    text = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def item_hash(data: dict[str, Any]) -> str:
    return digest({name: data.get(name) for name in LEARNER_FIELDS})


def current(skill: Skill) -> dict[str, Any]:
    """The lock this skill's content asks for."""
    items = {}
    families: dict[str, list[dict[str, Any]]] = {}
    for item in skill.items:
        if item.origin != "template":
            items[item.id] = {"rev": item.data.get("rev"), "hash": item_hash(item.data)}
        elif match := TEMPLATE_KEY.search(item.id):
            families.setdefault(match[1], []).append(item.data)
    templates = {
        key: {"version": rows[0]["rev"], "count": len(rows), "digest": digest(rows)}
        for key, rows in sorted(families.items())
    }
    return {"schema_version": 1, "skill": skill.id, "items": items, "templates": templates}


def _changes(bank: Bank, skill: Skill, report: Report) -> None:
    """What a new lock may not absorb."""
    locked = skill.lock or {}
    now = current(skill)
    lines = {item.id: item for item in skill.items}
    path = f"{skill.path}/lock.json"
    for item_id, row in locked.get("items", {}).items():
        new = now["items"].get(item_id)
        if new is None:
            if not any(entry["id"] == item_id for entry in bank.withdrawn):
                report.add(path, "removed without a row in trainer/withdrawn.yaml", item_id)
        elif not isinstance(new["rev"], int) or new["rev"] < row["rev"]:
            report.add(path, f"rev is below the locked rev {row['rev']}", item_id)
        elif new["hash"] != row["hash"] and new["rev"] == row["rev"]:
            item = lines[item_id]
            report.add(
                item.path,
                f"the passage, stem, answer or explanation changed; raise rev above {row['rev']}",
                item_id,
                item.line,
            )
    for key, row in locked.get("templates", {}).items():
        new = now["templates"].get(key)
        name = f"{skill.id}-{key}"
        if new is None:
            if not any(entry["id"].startswith(name) for entry in bank.withdrawn):
                report.add(path, "template is locked but no longer produces variants", name)
        elif new["version"] < row["version"] or (new != row and new["version"] == row["version"]):
            report.add(path, f"output changed; raise VERSION above {row['version']}", name)


def check_lock(bank: Bank, skill: Skill, report: Report) -> None:
    before = len(report.problems)
    _changes(bank, skill, report)
    if len(report.problems) > before:
        return
    locked = skill.lock or {"items": {}, "templates": {}}
    now = current(skill)
    stale = [
        key
        for part in ("items", "templates")
        for key in sorted(set(now[part]) | set(locked.get(part, {})))
        if now[part].get(key) != locked.get(part, {}).get(key)
    ]
    if stale:
        names = " ".join(name.removeprefix(f"{skill.id}-") for name in stale)
        report.add(
            f"{skill.path}/lock.json",
            f"{len(stale)} entries are missing or out of date ({names}); "
            f"run `uv run apcy trainer lock {skill.id}`",
        )


def write_lock(bank: Bank, skill: Skill) -> Report:
    """Write lock.json, unless the change since the last lock is one the gate must refuse."""
    report = Report()
    _changes(bank, skill, report)
    path = skill.directory / "lock.json"
    if report.problems or not (skill.items or path.exists()):
        return report
    skill.directory.mkdir(parents=True, exist_ok=True)
    skill.lock = current(skill)
    path.write_text(json.dumps(skill.lock, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return report
