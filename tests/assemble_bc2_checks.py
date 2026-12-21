"""Assemble BC-2's author-side checks.yaml from the per-item machine records.

Run from the repository root with ``PYTHONPATH=tools:tests python tests/assemble_bc2_checks.py``.
Use ``--write`` to replace the ledger after coverage and provenance checks pass.
"""

from __future__ import annotations

import argparse
import importlib.util
from pathlib import Path
from typing import Any

import yaml
from apcy import bc_frq, bc_items
from apcy.yamlio import load_yaml

ROOT = Path(__file__).resolve().parents[1]
FORM = "bc-2"
ITEMS = ROOT / "items/calculus-bc" / FORM
LEDGER = ROOT / "reviews/calculus-bc" / FORM / "checks.yaml"
AUTHOR = {"model": "gpt-6-luna", "family": "openai"}


def _records() -> dict[str, dict[str, Any]]:
    gathered: dict[str, dict[str, Any]] = {}
    for pattern in ("bc2_mcq_*.py", "bc2_frq_*.py"):
        for path in sorted((ROOT / "tests").glob(pattern)):
            spec = importlib.util.spec_from_file_location(f"_bc2_{path.stem}", path)
            if spec is None or spec.loader is None:
                raise ValueError(f"cannot load {path}")
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            fn = getattr(module, "records", None)
            if not callable(fn):
                raise ValueError(f"{path}: expected records()")
            for item_id, machine in fn().items():
                if item_id in gathered:
                    raise ValueError(f"duplicate machine record: {item_id}")
                if not isinstance(machine, dict) or machine.get("result") not in {"pass", "n/a"}:
                    raise ValueError(f"{item_id}: machine record is not a passing record")
                gathered[item_id] = machine
    return gathered


def assemble(records: dict[str, dict[str, Any]]) -> dict[str, Any]:
    old = load_yaml(LEDGER)
    if old.get("form") != FORM or old.get("protocol") not in {"bc-checks/2", "bc-checks/3"}:
        raise ValueError("unexpected BC-2 ledger identity or protocol")
    if not old.get("events") or any(event.get("phase") != "plan" for event in old["events"]):
        raise ValueError("refusing to replace non-plan events without their actual evidence")
    items, _ = bc_items.load_form_items(ROOT / "items/calculus-bc", FORM)
    expected = bc_items.hashes(items, ITEMS)
    if set(records) != set(expected):
        raise ValueError(
            "machine records must cover exactly all drafted IDs/parts; "
            f"missing={sorted(expected.keys() - records.keys())}, "
            f"unknown={sorted(records.keys() - expected.keys())}"
        )
    inventory = []
    for row in old["inventory"]:
        inventory.append({**row, "state": "drafted" if row["id"] in items else "planned"})
    rows = []
    previous_rows = {
        f"{row['item']}/{row['part']}" if "part" in row else row["item"]: row
        for row in old.get("rows", [])
    }
    for item_id, item in items.items():
        if bc_frq.is_frq(item):
            for part in item["parts"]:
                identity = f"{item_id}/{part['part']}"
                row = {
                    "item": item_id,
                    "part": part["part"],
                    "response_format": "paper",
                    "item_hash": expected[identity],
                    "author": dict(AUTHOR),
                    "reference_answer": part["answer"].get(
                        "reference", part["answer"].get("value", "")
                    ),
                    "points": [
                        {"id": point["id"], "reference": True, "solvers": []}
                        for point in part["rubric"]
                    ],
                    "solves": [],
                    "machine": records[identity],
                    "screens": {
                        key: {"result": "n/a", "detail": "not run"}
                        for key in ("duplicate", "clues", "figure", "scope", "time")
                    },
                    "status": "agree",
                    "adjudication": None,
                }
                rows.append(_carry_matching_evidence(row, previous_rows.get(identity)))
        else:
            identity = item_id
            key = item["key"]
            row = {
                "item": item_id,
                "response_format": "choice-4",
                "item_hash": expected[identity],
                "author": dict(AUTHOR),
                "key": key,
                "key_value": bc_items.plain_option(item["options"][key]),
                "solves": [],
                "machine": records[identity],
                "screens": {
                    name: {"result": "n/a", "detail": "not run"}
                    for name in ("duplicate", "clues", "figure", "scope", "time")
                },
                "status": "agree",
                "adjudication": None,
            }
            rows.append(_carry_matching_evidence(row, previous_rows.get(identity)))
    return {**old, "protocol": "bc-checks/3", "inventory": inventory, "rows": rows}


def _carry_matching_evidence(
    row: dict[str, Any], previous: dict[str, Any] | None
) -> dict[str, Any]:
    """Retain historical evidence only when it belongs to this exact content hash."""
    if previous is None or previous.get("item_hash") != row["item_hash"]:
        return row
    for field in ("solves", "screens", "status", "adjudication"):
        if field in previous:
            row[field] = previous[field]
    return row


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = assemble(_records())
    output = yaml.safe_dump(data, sort_keys=False, allow_unicode=True)
    if args.write:
        LEDGER.write_text(output, encoding="utf-8")
    else:
        print(output, end="")


if __name__ == "__main__":
    main()
