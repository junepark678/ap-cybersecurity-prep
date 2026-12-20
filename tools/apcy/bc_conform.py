"""Conformance and key checks of synthetic Calculus BC projections.

A projection is a small YAML file in the shape described in
docs/drafting/calculus-bc-blueprint-rules.md (section "Projections"): the planning fields of the
questions that exist so far, plus the options and the key of a multiple-choice question. There are
no drafted Calculus BC items yet and the compiled package format (#338) has not landed, so
`apcy blueprint bc conform` and `apcy blueprint bc keys` run on synthetic projections only. When
#355 to #357 integrate, an adapter builds the same projection from the compiled package and nothing
here changes.
"""

from __future__ import annotations

import re
from collections import Counter
from fractions import Fraction
from pathlib import Path
from typing import Any

from apcy import bc_blueprint_constants as K
from apcy.bc_blueprint import Form
from apcy.keyrules import grid_distance, grid_violations
from apcy.rulelib import Violation, check_range
from apcy.yamlio import LoadError, load_yaml

TOP_FIELDS = {"schema_version", "revision", "program", "edition", "form", "items"}
MCQ_FIELDS = {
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
    "calculator",
    "answer_form",
    "check",
    "difficulty",
    "option_order",
    "key",
    "options",
}
FRQ_FIELDS = {"id", "number", "module", "scope", "theme", "setting", "parts"}
PART_FIELDS = {"part", "strand", "calculator", "answer_form", "check", "points"}
NUMBER = re.compile(r"^[+-]?(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)(?:/[0-9]+)?$")
MCQ_COMPARED = (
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


def load_projection(path: Path) -> tuple[dict[str, Any] | None, list[Violation]]:
    """Read a projection and check its shape. Content is judged only by `conform` and `keys`."""
    try:
        data = load_yaml(path)
    except LoadError as error:
        return None, [Violation("projection", str(path), "unreadable", str(error))]
    found = projection_shape(str(path), data)
    return (None if found else data), found


def projection_shape(where: str, data: Any) -> list[Violation]:
    """Closed-field shape of a projection already in memory."""
    if not isinstance(data, dict):
        return [Violation("projection", where, "not a mapping", "a mapping")]
    found = _fields(where, data, TOP_FIELDS, TOP_FIELDS)
    if found:
        return found
    if data["schema_version"] != 1:
        return [
            Violation("projection", f"{where} schema_version", repr(data["schema_version"]), "1")
        ]
    for name, value in (
        ("revision", K.REVISION),
        ("program", K.PROGRAM),
        ("edition", K.EDITION),
    ):
        if data[name] != value:
            found.append(Violation("projection", f"{where} {name}", repr(data[name]), repr(value)))
    if not isinstance(data["items"], list):
        return [*found, Violation("projection", f"{where} items", "not a list", "a list")]
    seen: set[str] = set()
    for index, item in enumerate(data["items"]):
        at = f"{where} items[{index}]"
        if not isinstance(item, dict) or not isinstance(item.get("id"), str):
            found.append(Violation("projection", at, "no id", "a mapping with an id"))
            continue
        if item["id"] in seen:
            found.append(Violation("projection", f"{at} {item['id']}", "repeated id", "unique ids"))
        seen.add(item["id"])
        found += _item_shape(f"{at} {item['id']}", item)
    return found


def _fields(
    where: str, data: dict[str, Any], allowed: set[str], required: set[str]
) -> list[Violation]:
    found = [
        Violation("projection", f"{where} {name}", "absent", "a required field")
        for name in sorted(required - set(data))
    ]
    found += [
        Violation("projection", f"{where} {name}", "unknown field", "documented fields only")
        for name in sorted(set(data) - allowed)
    ]
    return found


def _item_shape(where: str, item: dict[str, Any]) -> list[Violation]:
    if "parts" in item:
        found = _fields(where, item, FRQ_FIELDS, FRQ_FIELDS)
        for part in item["parts"] if isinstance(item["parts"], list) else []:
            if isinstance(part, dict):
                found += _fields(f"{where} part", part, PART_FIELDS, PART_FIELDS)
        return found
    return _fields(where, item, MCQ_FIELDS, MCQ_FIELDS)


def _slot_index(form: Form) -> dict[str, dict[str, Any]]:
    return {slot["id"]: slot for slot in form["slots"]} | {q["id"]: q for q in form["frq"]}


def conform(
    projection: dict[str, Any], form: Form, complete: bool
) -> tuple[list[Violation], list[str]]:
    """Compare each projected question with its slot. Returns (violations, warnings)."""
    found: list[Violation] = []
    warnings: list[str] = []
    index = _slot_index(form)
    if projection["form"] != form["form"]:
        found.append(
            Violation(
                "conform form", projection["form"], projection["form"], f"form {form['form']}"
            )
        )
    present = set()
    for item in projection["items"]:
        plan = index.get(item["id"])
        if plan is None:
            found.append(Violation("conform id", item["id"], "no slot", "a slot id of the form"))
            continue
        present.add(item["id"])
        found += _match_frq(item, plan) if "parts" in item else _match_mcq(item, plan)
    missing = [i for i in index if i not in present]
    if complete:
        found += [
            Violation("conform complete", i, "no item", "an item for every slot") for i in missing
        ]
    elif missing:
        warnings.append(f"{form['form']}: {len(missing)} of {len(index)} slots have no item")
    return found, warnings


def _differs(item_id: str, field: str, have: Any, want: Any, note: str) -> Violation:
    return Violation(f"slot match ({field})", item_id, str(have), str(want), note)


def _match_mcq(item: dict[str, Any], slot: dict[str, Any]) -> list[Violation]:
    found: list[Violation] = []
    item_id = item["id"]
    note = f"slot {slot['number']}"
    if item["number"] != slot["number"]:
        found.append(_differs(item_id, "number", item["number"], slot["number"], note))
    if item["module"] != slot["module"]:
        found.append(_differs(item_id, "module", item["module"], slot["module"], note))
    for name in MCQ_COMPARED:
        if item[name] != slot[name]:
            found.append(_differs(item_id, name, item[name], slot[name], f"{note} {name}"))
    for name in ("class", "ops"):
        if item["calculator"].get(name) != slot["calculator"][name]:
            found.append(
                _differs(
                    item_id,
                    f"calculator {name}",
                    item["calculator"].get(name),
                    slot["calculator"][name],
                    note,
                )
            )
    if item["key"] != slot["planned_key"]:
        found.append(
            _differs(item_id, "key", item["key"], slot["planned_key"], f"{note} planned_key")
        )
    return found


def _match_frq(item: dict[str, Any], question: dict[str, Any]) -> list[Violation]:
    found: list[Violation] = []
    item_id = item["id"]
    note = f"frq {question['number']}"
    for name in ("number", "module", "scope", "theme", "setting"):
        if item[name] != question[name]:
            found.append(_differs(item_id, name, item[name], question[name], note))
    have = [p["part"] for p in item["parts"]]
    want = [p["part"] for p in question["parts"]]
    if have != want:
        return [*found, _differs(item_id, "parts", have, want, note)]
    for projected, part in zip(item["parts"], question["parts"], strict=True):
        at = f"part {part['part']}"
        for name in ("strand", "answer_form", "check"):
            if projected[name] != part[name]:
                found.append(_differs(item_id, f"{at} {name}", projected[name], part[name], note))
        for name in ("class", "ops"):
            if projected["calculator"].get(name) != part["calculator"][name]:
                found.append(
                    _differs(
                        item_id,
                        f"{at} calculator {name}",
                        projected["calculator"].get(name),
                        part["calculator"][name],
                        note,
                    )
                )
        have_points = [(p["id"], p["skill_group"]) for p in projected["points"]]
        want_points = [(p["id"], p["skill_group"]) for p in part["points"]]
        if have_points != want_points:
            found.append(_differs(item_id, f"{at} points", have_points, want_points, note))
    return found


def option_value(text: str) -> Fraction | None:
    """The number an option states, or None when it is not a plain number."""
    stripped = text.strip()
    if not NUMBER.match(stripped):
        return None
    try:
        return Fraction(stripped)
    except (ValueError, ZeroDivisionError):
        return None


def keys_check(
    projection: dict[str, Any], form: Form, complete: bool
) -> tuple[list[Violation], list[str]]:
    """The key rules of a projection: options, the key, the planned key, the order and the grid."""
    found: list[Violation] = []
    warnings: list[str] = []
    slots = {slot["id"]: slot for slot in form["slots"]}
    keys: dict[int, str] = {}
    for item in projection["items"]:
        if "parts" in item:
            continue
        slot = slots.get(item["id"])
        if slot is None:
            found.append(Violation("conform id", item["id"], "no slot", "a slot id of the form"))
            continue
        found += _item_keys(item, slot)
        if item["key"] in K.OPTION_LETTERS:
            keys[slot["number"]] = item["key"]
    grids: dict[str, list[str | None]] = {
        module: [
            keys.get(K.MODULE_FIRST_NUMBER[module] + i) for i in range(K.MODULES[module]["count"])
        ]
        for module in K.MCQ_MODULES
    }
    for module, grid in grids.items():
        found += grid_violations(f"{projection['form']} {module}", grid, {}, complete=False)
        if complete:
            counts = Counter(grid)
            low, high = K.KEY_MODULE_RANGE[module]
            for letter in K.OPTION_LETTERS:
                found += check_range(
                    "key count",
                    f"{projection['form']} {module} key {letter}",
                    counts[letter],
                    low,
                    high,
                )
    drafted = sum(1 for slot in form["slots"] if slot["number"] in keys)
    if complete and drafted < K.MCQ_COUNT:
        found.append(
            Violation(
                "conform complete", projection["form"], f"{drafted} keys", f"{K.MCQ_COUNT} keys"
            )
        )
    elif drafted < K.MCQ_COUNT:
        warnings.append(f"{projection['form']}: {drafted} of {K.MCQ_COUNT} keys drafted")
    return found, warnings


def _item_keys(item: dict[str, Any], slot: dict[str, Any]) -> list[Violation]:
    found: list[Violation] = []
    where = item["id"]
    options = item["options"]
    if not isinstance(options, list) or [o.get("id") for o in options] != list(K.OPTION_LETTERS):
        return [
            Violation("options", where, "options not A to D in order", "four options A, B, C, D")
        ]
    texts = [str(o.get("text", "")).strip() for o in options]
    if any(not text for text in texts) or len(set(texts)) != len(texts):
        found.append(
            Violation("options", where, "blank or repeated option text", "four distinct options")
        )
    if item["key"] not in K.OPTION_LETTERS:
        found.append(Violation("options", where, f"key {item['key']}", "one of A, B, C, D"))
    elif item["key"] != slot["planned_key"]:
        found.append(
            _differs(
                where, "key", item["key"], slot["planned_key"], f"slot {slot['number']} planned_key"
            )
        )
    if slot["option_order"] == "natural-numeric":
        values = [option_value(text) for text in texts]
        if any(v is None for v in values):
            found.append(
                Violation(
                    "option order",
                    where,
                    "an option is not a plain number",
                    "numbers, ascending A to D",
                )
            )
        elif any(a >= b for a, b in zip(values, values[1:], strict=False)):  # type: ignore[operator]
            found.append(
                Violation(
                    "option order",
                    where,
                    "options " + ", ".join(texts),
                    "strictly ascending from A to D",
                    "choose the distractor values, never reorder the options",
                )
            )
    return found


def keys_distance(projections: list[dict[str, Any]], forms: dict[str, Form]) -> list[Violation]:
    """Drafted key grids of two forms differ in enough positions (judged on complete grids)."""
    grids = {}
    for projection in projections:
        form = forms.get(projection["form"])
        if form is None:
            continue
        slots = {slot["id"]: slot["number"] for slot in form["slots"]}
        keys = {
            slots[item["id"]]: item["key"]
            for item in projection["items"]
            if "parts" not in item and item["id"] in slots
        }
        grids[projection["form"]] = [keys.get(n) for n in range(1, K.MCQ_COUNT + 1)]
    found: list[Violation] = []
    names = sorted(grids)
    for i, first in enumerate(names):
        for second in names[i + 1 :]:
            distance = grid_distance(grids[first], grids[second])
            if distance < K.KEY_GRID_MIN_DISTANCE:
                found.append(
                    Violation(
                        "cross-form key distance",
                        f"{first} and {second}",
                        f"{distance} of {K.MCQ_COUNT} positions differ",
                        f"at least {K.KEY_GRID_MIN_DISTANCE}",
                    )
                )
    return found
