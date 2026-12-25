"""`lock.json` pins every id of a skill to the revision and text the learner reads.

`items` maps a drill or hand-written id to `{rev, hash}`; the hash covers the passage, stem, answer
(key and feedback included) and explanation. `templates` maps a template key to `{version, count,
digest}` over all its variants.

An id is shipped once it is in the skill's lock.json on the main branch (origin/main, or main
without a remote). A shipped id needs a higher rev for a change, and a row in trainer/withdrawn.yaml
to go away. `apcy trainer lock` applies that rule to shipped ids only, and reads them through git;
where git cannot tell, every locked id counts as shipped. `apcy trainer check` has no git to rely on
(the merge gate runs in an export) and compares the items with the committed lock.json.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path
from typing import Any

from apcy.trainer.load import TEMPLATE_KEY, Bank, Report, Skill

LEARNER_FIELDS = ("passage", "stem", "answer", "explanation")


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


def _git(root: Path, *arguments: str) -> str | None:
    try:
        done = subprocess.run(
            ["git", "-C", str(root), *arguments], capture_output=True, text=True, check=False
        )
    except (OSError, UnicodeDecodeError):
        return None
    return done.stdout if done.returncode == 0 else None


def shipped_lock(root: Path, skill: Skill) -> dict[str, Any] | None:
    """The skill's lock.json on the main branch, empty when it has none there. None when git or
    that branch cannot be read."""
    top = _git(root, "rev-parse", "--show-toplevel")
    remotes = _git(root, "remote")
    if top is None or remotes is None or Path(top.strip()).resolve() != root.resolve():
        return None
    branch = "origin/main" if remotes.strip() else "main"
    path = f"{skill.path}/lock.json"
    if _git(root, "rev-parse", "--verify", "--quiet", f"{branch}^{{commit}}") is None:
        return None
    listed = _git(root, "ls-tree", "--name-only", branch, "--", path)
    if listed is None:
        return None
    if not listed.strip():
        return {}
    try:
        value = json.loads(_git(root, "show", f"{branch}:./{path}") or "")
    except ValueError:
        return None
    return value if isinstance(value, dict) else None


def _changes(
    bank: Bank, skill: Skill, locked: dict[str, Any], report: Report, hint: str = "", behind=""
) -> None:
    """What may not differ from the lock `locked`. `behind` is the other reason something of it can
    be missing."""
    now = current(skill)
    lines = {item.id: item for item in skill.items}
    path = f"{skill.path}/lock.json"
    for item_id, row in locked.get("items", {}).items():
        new = now["items"].get(item_id)
        if new is None:
            if not any(entry["id"] == item_id for entry in bank.withdrawn):
                message = f"removed without a row in trainer/withdrawn.yaml{behind}{hint}"
                report.add(path, message, item_id)
        elif not isinstance(new["rev"], int) or new["rev"] < row["rev"]:
            report.add(path, f"rev is below the locked rev {row['rev']}{hint}", item_id)
        elif new["hash"] != row["hash"] and new["rev"] == row["rev"]:
            item = lines[item_id]
            report.add(
                item.path,
                "the passage, stem, answer or explanation changed; raise rev above "
                f"{row['rev']}{hint}",
                item_id,
                item.line,
            )
    for key, row in locked.get("templates", {}).items():
        if key in skill.broken:
            continue  # its failure is the problem; there is no output to compare
        new = now["templates"].get(key)
        name = f"{skill.id}-{key}"
        if new is None:
            if not any(entry["id"].startswith(name) for entry in bank.withdrawn):
                message = f"template is locked but no longer produces variants{behind}{hint}"
                report.add(path, message, name)
        elif new["version"] < row["version"] or (new != row and new["version"] == row["version"]):
            report.add(path, f"output changed; raise VERSION above {row['version']}{hint}", name)


def check_lock(bank: Bank, skill: Skill, report: Report) -> None:
    before = len(report.problems)
    locked = skill.lock or {"items": {}, "templates": {}}
    hint = f" (if that was never on main, `uv run apcy trainer lock {skill.id}` accepts it)"
    _changes(bank, skill, locked, report, hint)
    if len(report.problems) > before:
        return
    now = current(skill)
    stale = [
        key
        for part in ("items", "templates")
        for key in sorted(set(now[part]) | set(locked.get(part, {})))
        if now[part].get(key) != locked.get(part, {}).get(key)
        and not (part == "templates" and key in skill.broken)
    ]
    if stale:
        names = " ".join(name.removeprefix(f"{skill.id}-") for name in stale)
        report.add(
            f"{skill.path}/lock.json",
            f"{len(stale)} entries are missing or out of date ({names}); "
            f"run `uv run apcy trainer lock {skill.id}`",
        )


def write_lock(bank: Bank, skill: Skill) -> Report:
    """Write lock.json, unless it would change a shipped id in a way the rules refuse."""
    report = Report()
    shipped = shipped_lock(bank.root, skill)
    if shipped is None:
        report.warnings.append(
            "cannot read lock.json on the main branch, so every locked id counts as shipped"
        )
        shipped = skill.lock or {}
    behind = ", or merge main, if it was added there (run `git fetch` first)"
    _changes(bank, skill, shipped, report, behind=behind)
    path = skill.directory / "lock.json"
    if report.problems or not (skill.items or path.exists()):
        return report
    skill.directory.mkdir(parents=True, exist_ok=True)
    skill.lock = current(skill)
    path.write_text(json.dumps(skill.lock, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return report
