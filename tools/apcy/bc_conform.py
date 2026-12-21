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
from apcy.blueprint import schema_violations
from apcy.keyrules import grid_distance, grid_violations
from apcy.rulelib import Violation, check_range
from apcy.yamlio import LoadError, load_yaml

NUMBER = re.compile(r"^[+-]?(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)(?:/[0-9]+)?$")
FRQ_OPTIONAL_COMPARED = ("archetype", "representations", "figure", "practice_points")
FRQ_PART_OPTIONAL_COMPARED = ("method_named", "seconds")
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


ITEM_AT = re.compile(r"items\[(\d+)\]")


def _name_items(where: str, data: Any) -> str:
    """`items[2].strand` read as `items[2](bc-1-mcq-a-q22).strand` when the item has an id."""
    items = data.get("items") if isinstance(data, dict) else None

    def name(match: re.Match[str]) -> str:
        index = int(match.group(1))
        item = items[index] if isinstance(items, list) and index < len(items) else None
        ident = item.get("id") if isinstance(item, dict) else None
        return f"{match.group(0)}({ident})" if isinstance(ident, str) else match.group(0)

    return ITEM_AT.sub(name, where)


def projection_shape(where: str, data: Any) -> list[Violation]:
    """Shape of a projection already in memory: the closed schema `bc-projection`, then the
    identity constants and unique ids. Never raises; every defect is a diagnostic."""
    problems = schema_violations(Path(where), "bc-projection", data)
    if problems:
        return [
            Violation("projection", _name_items(v.where, data), v.measured, v.limit, v.note)
            for v in problems
        ]
    found: list[Violation] = []
    for name, value in (
        ("revision", K.REVISION),
        ("program", K.PROGRAM),
        ("edition", K.EDITION),
    ):
        if data[name] != value:
            found.append(Violation("projection", f"{where} {name}", repr(data[name]), repr(value)))
    seen: set[str] = set()
    for index, item in enumerate(data["items"]):
        if item["id"] in seen:
            found.append(
                Violation(
                    "projection",
                    f"{where} items[{index}]({item['id']})",
                    "repeated id",
                    "unique ids",
                )
            )
        seen.add(item["id"])
    return found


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


def _calculator_value(calculator: dict[str, Any], name: str) -> Any:
    return calculator.get(name, [] if name in ("ops", "features") else None)


def _differs(item_id: str, field: str, have: Any, want: Any, note: str) -> Violation:
    return Violation(f"slot match ({field})", item_id, str(have), str(want), note)


def option_ids_violation(item: dict[str, Any]) -> Violation | None:
    """The option ids of a choice item are exactly A, B, C, D, each once and in that order. One
    check for `conform` and `keys`, so a repeated or foreign id is rejected the same way in both."""
    options = item["options"]
    if isinstance(options, list) and [o.get("id") for o in options] == list(K.OPTION_LETTERS):
        return None
    return Violation(
        "options",
        item["id"],
        "option ids " + ", ".join(str(o.get("id")) for o in options if isinstance(o, dict)),
        "four options A, B, C, D, each once, in order",
    )


def _options_shape(item: dict[str, Any]) -> list[Violation]:
    """A projected choice item has exactly four substantive (non-blank) options, with ids A to D."""
    options = item["options"]
    blank = sum(1 for option in options if not str(option.get("text", "")).strip())
    if len(options) == len(K.OPTION_LETTERS) and not blank:
        wrong_ids = option_ids_violation(item)
        return [wrong_ids] if wrong_ids else []
    return [
        Violation(
            "options",
            item["id"],
            f"{len(options)} option(s), {blank} blank",
            f"{len(K.OPTION_LETTERS)} options, none blank",
        )
    ]


def _match_mcq(item: dict[str, Any], slot: dict[str, Any]) -> list[Violation]:
    found: list[Violation] = _options_shape(item)
    item_id = item["id"]
    note = f"slot {slot['number']}"
    if item["number"] != slot["number"]:
        found.append(_differs(item_id, "number", item["number"], slot["number"], note))
    if item["module"] != slot["module"]:
        found.append(_differs(item_id, "module", item["module"], slot["module"], note))
    for name in MCQ_COMPARED:
        if item[name] != slot[name]:
            found.append(_differs(item_id, name, item[name], slot[name], f"{note} {name}"))
    for name in ("class", "ops", "features"):
        have = _calculator_value(item["calculator"], name)
        want = _calculator_value(slot["calculator"], name)
        if have != want:
            found.append(_differs(item_id, f"calculator {name}", have, want, note))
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
    # The fields a drafted question echoes beyond the minimum are compared when they are present.
    for name in FRQ_OPTIONAL_COMPARED:
        if name in item and item[name] != question[name]:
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
        for name in FRQ_PART_OPTIONAL_COMPARED:
            if name in projected and projected[name] != part[name]:
                found.append(_differs(item_id, f"{at} {name}", projected[name], part[name], note))
        for name in ("class", "ops", "features"):
            have_value = _calculator_value(projected["calculator"], name)
            want_value = _calculator_value(part["calculator"], name)
            if have_value != want_value:
                found.append(
                    _differs(item_id, f"{at} calculator {name}", have_value, want_value, note)
                )
        have_points = [(p["id"], p["skill_group"]) for p in projected["points"]]
        want_points = [(p["id"], p["skill_group"]) for p in part["points"]]
        if have_points != want_points:
            found.append(_differs(item_id, f"{at} points", have_points, want_points, note))
        elif all("kind" in p for p in projected["points"]):
            have_kinds = [(p["id"], p["kind"]) for p in projected["points"]]
            want_kinds = [(p["id"], p["kind"]) for p in part["points"]]
            if have_kinds != want_kinds:
                found.append(_differs(item_id, f"{at} point kinds", have_kinds, want_kinds, note))
    return found


def option_value(text: str) -> Fraction | None:
    """The number an option states, or None when it is not a plain number."""
    stripped = text.strip()
    if not NUMBER.fullmatch(stripped):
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
    index = _slot_index(form)
    keys: dict[int, str] = {}
    for item in projection["items"]:
        plan = index.get(item["id"])
        if plan is None:
            found.append(Violation("conform id", item["id"], "no slot", "a slot id of the form"))
            continue
        if "parts" in item:
            found += _frq_keys(item)
            continue
        slot = slots[item["id"]]
        found += _item_keys(item, slot)
        if item["key"] in tuple(K.OPTION_LETTERS):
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
    if complete:
        whole = Counter(letter for grid in grids.values() for letter in grid if letter)
        low, high = K.KEY_TOTAL_RANGE
        for letter in K.OPTION_LETTERS:
            found += check_range(
                "key count", f"{projection['form']} key {letter}", whole[letter], low, high
            )
    frq_drafted = sum(1 for item in projection["items"] if "parts" in item)
    drafted = sum(1 for slot in form["slots"] if slot["number"] in keys)
    if complete and drafted < K.MCQ_COUNT:
        found.append(
            Violation(
                "conform complete", projection["form"], f"{drafted} keys", f"{K.MCQ_COUNT} keys"
            )
        )
    elif drafted < K.MCQ_COUNT:
        warnings.append(f"{projection['form']}: {drafted} of {K.MCQ_COUNT} keys drafted")
    if frq_drafted and frq_drafted < K.FRQ_COUNT:
        warnings.append(
            f"{projection['form']}: {frq_drafted} of {K.FRQ_COUNT} free-response questions drafted"
        )
    return found, warnings


def _frq_keys(item: dict[str, Any]) -> list[Violation]:
    """A free-response question that echoes its plan (it has `practice_points`) is a drafted
    one: every part carries a reference answer, and every point says its kind."""
    if "practice_points" not in item:
        return []
    found: list[Violation] = []
    for part in item["parts"]:
        at = f"{item['id']}/{part['part']}"
        if not str(part.get("reference", "")).strip():
            found.append(
                Violation("frq reference", at, "no reference answer", "a reference answer per part")
            )
        if any("kind" not in point for point in part["points"]):
            found.append(
                Violation("frq reference", at, "a point without a kind", "a kind per point")
            )
    return found


def _item_keys(item: dict[str, Any], slot: dict[str, Any]) -> list[Violation]:
    found: list[Violation] = []
    where = item["id"]
    options = item["options"]
    wrong_ids = option_ids_violation(item)
    if wrong_ids:
        return [wrong_ids]
    texts = [str(o.get("text", "")).strip() for o in options]
    if any(not text for text in texts) or len(set(texts)) != len(texts):
        found.append(
            Violation("options", where, "blank or repeated option text", "four distinct options")
        )
    if item["key"] not in tuple(K.OPTION_LETTERS):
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
    grids: dict[str, list[str | None]] = {}
    found: list[Violation] = []
    for projection in projections:
        form = forms.get(projection["form"])
        if form is None:
            continue
        if projection["form"] in grids:
            found.append(
                Violation(
                    "projection",
                    projection["form"],
                    "the form is projected twice",
                    "one projection per form",
                    "a second grid would replace the first",
                )
            )
            continue
        slots = {slot["id"]: slot["number"] for slot in form["slots"]}
        keys = {
            slots[item["id"]]: item["key"]
            for item in projection["items"]
            if "parts" not in item and item["id"] in slots
        }
        grids[projection["form"]] = [keys.get(n) for n in range(1, K.MCQ_COUNT + 1)]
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
