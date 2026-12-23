"""Reusable author-side checks and ledger assembly for SAT forms 2–5."""

from __future__ import annotations

import importlib.util
import re
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import sat_machine_lib as lib
import yaml
from apcy import bc_items, sat_drafts, sat_figures, sat_items
from apcy.yamlio import load_yaml

ROOT = Path(__file__).resolve().parents[1]
ITEMS_ROOT = ROOT / "items/sat"
FORM_IDS = {f"sat-{n}" for n in range(2, 6)}


class CheckFailure(AssertionError):
    """A form check disagrees with an item or checker coverage."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise CheckFailure(message)


def load(item_id: str) -> dict[str, Any]:
    return load_yaml(ITEMS_ROOT / item_id.split("-m", 1)[0] / f"{item_id}.yaml")


Binding = tuple[str, str, str]


def bound(kind: str, text: str, at: str = "") -> Binding:
    return kind, at, text


def inputs(item: dict[str, Any], *names: str, task: str, bindings: list[Binding]) -> list[Fraction]:
    base = ITEMS_ROOT / item["id"].split("-m", 1)[0]
    problems = bc_items.param_problems(item, base, sat_figures.figure_input_map)
    need(not problems, "; ".join(f"{p.where}: {p.measured}" for p in problems))
    need(item["task"] == task, f"the task is {item['task']!r}, not {task!r}")
    have = sorted((b["in"], b.get("at", ""), b["text"]) for b in item["bindings"])
    need(have == sorted(bindings), f"bindings differ: {have}")
    values = bc_items.param_values(item)
    missing = [name for name in names if name not in values]
    need(not missing, f"{item['id']} has no param {', '.join(missing)}")
    return [values[name] for name in names]


def record(
    kind: str, reference: str, methods: list[str], key: list[Fraction] | None = None
) -> dict[str, Any]:
    forms = [] if key is None else sorted({f for value in key for f in lib.forms_of(value)})
    return {
        "kind": kind,
        "methods": methods,
        "reference": reference,
        "accepted_forms": forms,
        "distractors": "reproduced",
        "result": "pass",
    }


def numeric_options(item: dict[str, Any]) -> dict[str, Fraction]:
    texts = {k: bc_items.plain_option(v) for k, v in item["options"].items()}
    need(
        all(re.fullmatch(r"-?\d+(\.\d+)?", t) for t in texts.values()),
        f"options are not plain numbers: {texts}",
    )
    need(len({len(t.partition(".")[2]) for t in texts.values()}) == 1, f"decimals differ: {texts}")
    return {k: Fraction(t) for k, t in texts.items()}


def keyed(item: dict[str, Any], matching: list[str]) -> None:
    need(matching == [item["key"]], f"the keyed option is {matching}, record says {item['key']}")


def entry_checks(item: dict[str, Any], values: list[Fraction]) -> list[Fraction]:
    key = [lib.parse(text) for text in item["key"]]
    need(all(v is not None for v in key), f"a key is not an exact entry: {item['key']}")
    need(key == values, f"keys {key} do not match computed values {values}")
    for value, spelling in zip(key, item["key"], strict=True):
        need(
            lib.accepted_spellings(value) == lib.accepted_spellings(value, lib.values_by_places),
            f"accepted-form derivations disagree for {value}",
        )
        need(
            lib.accepts(spelling, value, lib.values_by_digit_cut(value)),
            f"key spellings {item['key']} are not accepted",
        )
    for distractor in item["distractors"]:
        text = distractor.get("value")
        if text is not None:
            wrong = lib.parse(text)
            refused = wrong is not None and all(
                not lib.accepts(text, value, lib.values_by_digit_cut(value)) for value in key
            )
            need(refused, f"distractor {distractor['error']} would be accepted")
    return key


def _add_check(
    found: dict[str, dict[str, Any]], item_id: str, machine_record: dict[str, Any]
) -> None:
    need(item_id not in found, f"duplicate checker for {item_id}")
    found[item_id] = machine_record


def _chunks(form: str) -> dict[str, dict[str, Any]]:
    found: dict[str, dict[str, Any]] = {}
    for path in sorted((ROOT / "tests").glob(f"sat{form[-1]}_m*_q*.py")):
        spec = importlib.util.spec_from_file_location(f"_sat_chunk_{path.stem}", path)
        need(spec is not None and spec.loader is not None, f"cannot load {path}")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for item_id, machine_record in module.records().items():
            _add_check(found, item_id, machine_record)
    return found


def check_machine_evidence(item: dict[str, Any], machine: dict[str, Any]) -> None:
    """Enforce the ledger contract independently of the per-question checker's output."""
    name = item["id"]
    methods = {method.strip() for method in machine["methods"] if method.strip()}
    need(len(methods) >= 2, f"{name}: two distinct solution methods required")
    expected = set()
    if item["slot"]["format"] == "spr":
        for entry in item["key"]:
            value = lib.parse(entry)
            need(value is not None, f"{name}: invalid numeric key {entry!r}")
            expected.update(lib.forms_of(value))
        need(bool(expected), f"{name}: no accepted numeric entries")
    actual = machine["accepted_forms"]
    need(
        len(actual) == len(expected) and set(actual) == expected,
        f"{name}: expected accepted_forms {sorted(expected)}, found {actual}",
    )


def records(form: str) -> dict[str, dict[str, Any]]:
    need(form in FORM_IDS, f"unknown form {form!r}")
    checked = _chunks(form)
    items, problems = sat_items.load_form_items(ITEMS_ROOT, form)
    need(not problems, f"items do not load: {problems}")
    expected = {name for name, item in items.items() if item["slot"]["module"].startswith("m")}
    unknown = set(checked) - expected
    missing = expected - set(checked)
    need(not unknown, f"unknown checker IDs: {sorted(unknown)}")
    need(not missing, f"missing Math checker coverage: {sorted(missing)}")
    for name in sorted(expected):
        check_machine_evidence(items[name], checked[name])
    return {name: checked[name] for name in sorted(expected)}


def refresh_ledger(form: str) -> dict[str, Any]:
    need(form in FORM_IDS, f"unknown form {form!r}")
    blueprint_path = ROOT / "blueprints/sat" / f"{form}.yaml"
    record_data = load_yaml(blueprint_path)
    items, problems = sat_items.load_form_items(ITEMS_ROOT, form)
    need(not problems, f"items do not load: {problems}")
    checked = records(form)
    duplicates = sat_drafts.duplicate_pairs(ITEMS_ROOT, sat_items.REGISTRY_PATH)
    base = ITEMS_ROOT / form
    rows = sat_drafts.ledger_rows(record_data, items, base, checked, None, duplicates)
    path = ROOT / "reviews/sat" / form / "drafts.yaml"
    old = load_yaml(path) if path.is_file() else None
    return sat_drafts.refresh_ledger(record_data, rows, old)


def ledger(form: str) -> dict[str, Any]:
    """Compatibility alias for assembling the current author ledger."""
    return refresh_ledger(form)


def main(argv: list[str]) -> int:
    if len(argv) != 1 or argv[0] not in FORM_IDS:
        print("usage: sat_form_checks.py sat-2|sat-3|sat-4|sat-5", file=sys.stderr)
        return 2
    try:
        print(yaml.safe_dump(ledger(argv[0]), sort_keys=False, width=100), end="")
    except CheckFailure as error:
        print(f"SAT form check failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
