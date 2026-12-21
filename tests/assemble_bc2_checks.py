"""Assemble BC-2's author-side checks.yaml from the per-item machine records.

Run from the repository root with ``PYTHONPATH=tools:tests python tests/assemble_bc2_checks.py``.
The output is a draft for inspection. Never overwrite a review or a blind return.
A change anywhere in the set invalidates the cross-item screen for the whole set.
"""

from __future__ import annotations

import hashlib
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
# Original question authors. Revisions and checker contributions are tracked separately.
SOL_ITEMS = frozenset(
    {f"bc-2-mcq-a-q{n:02}" for n in (*range(1, 8), *range(26, 30))}
    | {"bc-2-mcq-b-q10", "bc-2-mcq-b-q13"}
)
SCREENS = ("duplicate", "clues", "figure", "scope", "time")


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


def author(item_id: str) -> dict[str, str]:
    return {"model": "gpt-6.2-sol" if item_id in SOL_ITEMS else "gpt-6-luna", "family": "openai"}


def draft_screens(ledger: dict[str, Any], hashes: dict[str, str]) -> dict[str, dict[str, Any]]:
    """Keep manual judgements only for an identical inventory of reviewed drafts."""
    prior = {}
    for row in ledger["rows"]:
        identity = row["item"] + ("/" + row["part"] if "part" in row else "")
        if identity in prior:
            raise ValueError(f"duplicate draft evidence for {identity}")
        if (
            row["solves"]
            or row["adjudication"]
            or any(point["solvers"] for point in row.get("points", []))
        ):
            raise ValueError("cannot rebuild a ledger that already contains solve evidence")
        if row["author"] != author(row["item"]):
            raise ValueError(f"unexpected original author for {identity}")
        prior[identity] = row
    if {key: row["item_hash"] for key, row in prior.items()} != hashes:
        return {}
    return {key: row["screens"] for key, row in prior.items()}


def assemble(records: dict[str, dict[str, Any]]) -> dict[str, Any]:
    old = load_yaml(LEDGER)
    if old.get("form") != FORM or old.get("protocol") not in {"bc-checks/2", "bc-checks/3"}:
        raise ValueError("unexpected BC-2 ledger identity or protocol")
    if not any(event["phase"] == "plan" for event in old["events"]):
        raise ValueError("missing frozen plan events")
    items, problems = bc_items.load_form_items(ROOT / "items/calculus-bc", FORM)
    if problems:
        raise ValueError(f"invalid source files for {FORM} {problems}")
    expected = bc_items.hashes(items, ITEMS)
    digest = hashlib.sha256(yaml.safe_dump(expected).encode()).hexdigest()
    for event in old["events"]:
        if event["phase"] == "plan":
            continue
        if event["phase"] != "draft" or event["source_sha256"] != digest:
            raise ValueError("cannot carry a later or stale review into this draft")
    if set(records) != set(expected):
        missing = sorted(set(expected) - set(records))
        unknown = sorted(set(records) - set(expected))
        raise ValueError(
            f"machine records must cover exactly all drafted IDs/parts; "
            f"missing={missing}, unknown={unknown}"
        )
    if old["findings"] or any(r["state"] not in {"planned", "drafted"} for r in old["inventory"]):
        raise ValueError("cannot rebuild beyond the draft stage")
    if {r["id"] for r in old["inventory"]} != set(items):
        raise ValueError("drafts must fill the entire frozen inventory")
    screens = draft_screens(old, expected)
    inventory = [{**row, "state": "drafted"} for row in old["inventory"]]
    rows = []
    for item_id, item in items.items():
        written = bc_frq.is_frq(item)
        for part in item["parts"] if written else [item]:
            identity = f"{item_id}/{part['part']}" if written else item_id
            row = {
                "item": item_id,
                "response_format": "paper" if written else "choice-4",
                "item_hash": expected[identity],
                "author": author(item_id),
                "solves": [],
                "machine": records[identity],
                "screens": screens.get(
                    identity, {key: {"result": "n/a", "detail": "not run"} for key in SCREENS}
                ),
                "status": "agree",
                "adjudication": None,
            }
            if written:
                row.update(
                    part=part["part"],
                    reference_answer=part["answer"]["text"],
                    points=[
                        {"id": point["id"], "reference": True, "solvers": []}
                        for point in part["rubric"]
                    ],
                )
            else:
                row.update(
                    key=item["key"], key_value=bc_items.plain_option(item["options"][item["key"]])
                )
            rows.append(row)
    return {**old, "protocol": "bc-checks/3", "inventory": inventory, "rows": rows}


def main() -> None:
    print(yaml.safe_dump(assemble(_records()), sort_keys=False, allow_unicode=True), end="")


if __name__ == "__main__":
    main()
