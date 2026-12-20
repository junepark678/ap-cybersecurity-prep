"""``apcy blueprint sat conform``: hold authored SAT items to the reservations of a blueprint.

An authored record (schema ``sat-authored``) is the planning view of a drafted form: each item's
reservation id and the annotations it claims. The join checks identity, annotations, kind, scoring,
timing and tool policy against the slot of the same id. Binding compiled v2 packages, the ``sat/1``
profile and the routing thresholds of #371 to the blueprint belongs to #370 (assembly), and this
module needs none of them.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from apcy.blueprint import schema_violations
from apcy.rulelib import Violation
from apcy.sat_blueprint import sort_violations
from apcy.sat_evidence import KIND_OF_FORMAT
from apcy.yamlio import LoadError, load_yaml

SUBJECTS = ("rw", "math")


def load_authored(path: Path) -> tuple[Any, list[Violation]]:
    try:
        return load_yaml(path), []
    except LoadError as error:
        return None, [Violation("load", path.stem, "unreadable", "strict YAML", str(error))]


def conform(
    record: dict[str, Any],
    authored: Any,
    *,
    complete: bool = False,
    subject: str | None = None,
    label: str = "authored",
    claimed: dict[str, str] | None = None,
) -> tuple[list[Violation], list[str]]:
    """Violations and notices of an authored record against a checked blueprint record.

    `claimed` maps an item id to the label of the record that first authored it. The command line
    passes one mapping for a whole invocation, so an id authored again in a later file (the same
    complete record given twice, or two files that overlap) is rejected, not just a repeat inside
    one file.
    """
    problems = schema_violations(Path(label), "sat-authored", authored)
    if problems:
        return sort_violations(problems), []
    found: list[Violation] = []
    notices: list[str] = []
    if authored["form"] != record["form"]:
        found.append(Violation("conform id", label, authored["form"], f"form {record['form']}"))
    reserved = {
        slot["id"]: (module, slot) for module in record["modules"] for slot in module["slots"]
    }
    seen: set[str] = set()
    elsewhere = claimed if claimed is not None else {}
    for item in authored["items"]:
        name = item["id"]
        if name in seen or name in elsewhere:
            where = "" if name in seen else f"first in {elsewhere[name]}"
            found.append(
                Violation("conform id", name, "authored twice", "one item per reservation", where)
            )
            continue
        seen.add(name)
        if name not in reserved:
            found.append(Violation("conform id", name, "no such reservation", "a reserved item id"))
            continue
        module, slot = reserved[name]
        found += _join(item, module, slot)
    wanted = [
        name
        for name, (module, _slot) in reserved.items()
        if subject is None or module["section"] == subject
    ]
    if claimed is not None:
        claimed.update({name: label for name in seen})
    missing = [name for name in wanted if name not in seen]
    if complete:
        if missing:
            found.append(
                Violation(
                    "conform count",
                    label,
                    f"{len(wanted) - len(missing)} of {len(wanted)} items",
                    f"all {len(wanted)}" + (f" {subject} items" if subject else " items"),
                    f"missing {', '.join(missing[:3])}{' ...' if len(missing) > 3 else ''}",
                )
            )
    elif missing:
        notices.append(f"{label}: {len(wanted) - len(missing)} of {len(wanted)} items drafted")
    return sort_violations(found), notices


def _join(item: dict[str, Any], module: dict[str, Any], slot: dict[str, Any]) -> list[Violation]:
    name = item["id"]
    found: list[Violation] = []

    def differ(rule: str, field: str, claimed: Any, planned: Any) -> None:
        if claimed != planned:
            found.append(Violation(rule, name, f"{field} {claimed}", f"{field} {planned}"))

    differ("conform id", "module", item["module"], module["id"])
    differ("conform id", "number", item["number"], slot["number"])
    for field in ("domain", "skill", "difficulty"):
        differ("conform annotation", field, item[field], slot[field])
    for part in ("kind", "graphic"):
        differ(
            "conform annotation", f"stimulus {part}", item["stimulus"][part], slot["stimulus"][part]
        )
    planned_extra = "subject_area" if module["section"] == "rw" else "calculator_use"
    other_extra = "calculator_use" if module["section"] == "rw" else "subject_area"
    differ("conform annotation", planned_extra, item.get(planned_extra), slot[planned_extra])
    if other_extra in item:
        found.append(
            Violation(
                "conform annotation",
                name,
                f"{other_extra} on a {module['section']} item",
                f"{planned_extra} only",
            )
        )
    differ("conform kind", "kind", item["kind"], KIND_OF_FORMAT[slot["format"]])
    differ("conform scoring", "pretest", item["pretest"], slot["pretest"])
    if "scored" in item and item["scored"] == slot["pretest"]:
        found.append(
            Violation(
                "conform scoring",
                name,
                f"scored {item['scored']} on a {'pretest' if slot['pretest'] else 'scored'} slot",
                f"scored {not slot['pretest']}",
                "a pretest never enters a tally or a router",
            )
        )
    differ("conform timing", "est_seconds", item["est_seconds"], slot["seconds"])
    if "tools" in item and item["tools"] != module["tools"]:
        found.append(
            Violation(
                "conform policy",
                name,
                "item tools differ from its module",
                f"tools of {module['id']} (no item overrides)",
            )
        )
    return found
