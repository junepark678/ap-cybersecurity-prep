"""Shared assembly logic for the BC-2 and BC-3 draft check ledgers."""

from __future__ import annotations

import hashlib
import importlib.util
from copy import deepcopy
from pathlib import Path
from typing import Any

import yaml
from apcy import bc_frq, bc_items
from apcy.yamlio import load_yaml

ROOT = Path(__file__).resolve().parents[1]
SCREENS = ("duplicate", "clues", "figure", "scope", "time")


def records(form: str) -> dict[str, dict[str, Any]]:
    gathered: dict[str, dict[str, Any]] = {}
    short = f"bc{form[-1]}"
    for pattern in (f"{short}_mcq_*.py", f"{short}_frq_*.py"):
        for path in sorted((ROOT / "tests").glob(pattern)):
            spec = importlib.util.spec_from_file_location(f"_{short}_{path.stem}", path)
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


def author(item_id: str, sol_items: frozenset[str]) -> dict[str, str]:
    return {"model": "gpt-6.2-sol" if item_id in sol_items else "gpt-6-luna", "family": "openai"}


def draft_snapshot(ledger):
    """Reconstruct the pre-solve state in memory without touching the sealed evidence."""
    draft = deepcopy(ledger)
    draft["findings"] = []
    draft["events"] = [event for event in draft["events"] if event["phase"] in {"plan", "draft"}]
    for slot in draft["inventory"]:
        slot["state"] = "drafted"
    for row in draft["rows"]:
        row.update(solves=[], status="agree", adjudication=None)
        if row["machine"]["calc_path"] == "verified":
            row["machine"]["calc_path"] = "pending"
        for point in row.get("points", []):
            point["solvers"] = []
    return draft


def draft_screens(
    ledger: dict[str, Any], hashes: dict[str, str], sol_items: frozenset[str]
) -> dict[str, dict[str, Any]]:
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
        if row["author"] != author(row["item"], sol_items):
            raise ValueError(f"unexpected original author for {identity}")
        prior[identity] = row
    if {key: row["item_hash"] for key, row in prior.items()} != hashes:
        return {}
    return {key: row["screens"] for key, row in prior.items()}


def assemble(
    form: str,
    records: dict[str, dict[str, Any]],
    ledger_path: Path,
    sol_items: frozenset[str],
) -> dict[str, Any]:
    old = load_yaml(ledger_path)
    if old.get("form") != form or old.get("protocol") not in {"bc-checks/2", "bc-checks/3"}:
        raise ValueError(f"unexpected {form.upper()} ledger identity or protocol")
    if not any(event["phase"] == "plan" for event in old["events"]):
        raise ValueError("missing frozen plan events")
    items, problems = bc_items.load_form_items(ROOT / "items/calculus-bc", form)
    if problems:
        raise ValueError(f"invalid source files for {form} {problems}")
    item_root = ROOT / "items/calculus-bc" / form
    expected = bc_items.hashes(items, item_root)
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
            "machine records must cover exactly all drafted IDs/parts; "
            f"missing={missing}, unknown={unknown}"
        )
    if old["findings"] or any(r["state"] not in {"planned", "drafted"} for r in old["inventory"]):
        raise ValueError("cannot rebuild beyond the draft stage")
    if {r["id"] for r in old["inventory"]} != set(items):
        raise ValueError("drafts must fill the entire frozen inventory")
    screens = draft_screens(old, expected, sol_items)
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
                "author": author(item_id, sol_items),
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
