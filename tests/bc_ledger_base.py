"""A valid Calculus BC checks ledger built from a blueprint, for the ledger fixtures.

The ledger is synthetic: it holds hashes and structure, never
an answer, a solution or a rubric. It is built at test time because its hashes follow the blueprint.
"""

from __future__ import annotations

import hashlib
from typing import Any

from apcy import bc_blueprint_constants as K
from apcy.bc_blueprint import Form, Strands, item_records, slot_sha256

AUTHOR = {"model": "claude-sonnet-5-5", "family": "claude"}
SOLVER_B = {"model": "gpt-6-2-astra", "family": "openai"}
SOLVER_C = {"model": "claude-fable-5-2", "family": "claude"}
EASY_MCQ = "bc-1-mcq-a-q01"
HARD_MCQ = "bc-1-mcq-b-q07"
FRQ_ITEM = "bc-1-frq-a-q01"


def sha(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def screens() -> dict[str, Any]:
    return {
        name: {"result": "clear", "detail": "fixture"}
        for name in ("duplicate", "clues", "figure", "scope", "time")
    }


def solve(
    solver: dict[str, str],
    answer: str,
    item_hash: str,
    agrees: bool = True,
    seconds: int = 100,
) -> dict[str, Any]:
    return {
        "solver": dict(solver),
        "blind": True,
        "item_hash": item_hash,
        "sealed_sha256": sha(f"sealed-{solver['family']}-{answer}"),
        "answer": answer,
        "value": None,
        "method": "fixture method",
        "seconds": seconds,
        "agrees": agrees,
    }


def machine(kind: str, active: bool = False) -> dict[str, Any]:
    numeric = kind == "numeric"
    return {
        "kind": kind,
        "reference": "2.61843917125" if numeric else None,
        "methods": ["gauss-kronrod", "simpson-richardson"] if numeric else [],
        "agreement": "3e-12" if numeric else None,
        "rounded": "2.618" if numeric else None,
        "truncated": "2.618" if numeric else None,
        "margin_ok": True if numeric else None,
        "calc_path": "pending" if active else "n/a",
        "result": "pass" if kind != "none" else "n/a",
    }


def build_base_ledger(form: Form, strands: Strands, blueprint_sha256: str) -> dict[str, Any]:
    records = item_records(form, strands)
    states = {item: "planned" for item in records}
    states[EASY_MCQ] = "checked"
    states[HARD_MCQ] = "checked"
    states[FRQ_ITEM] = "drafted"
    slots = {s["id"]: s for s in form["slots"]}
    question = next(q for q in form["frq"] if q["id"] == FRQ_ITEM)
    part = question["parts"][0]
    easy_hash = sha(f"item-{EASY_MCQ}")
    hard_hash = sha(f"item-{HARD_MCQ}")
    frq_hash = sha(f"item-{FRQ_ITEM}-{part['part']}")
    rows = [
        {
            "item": EASY_MCQ,
            "response_format": "choice-4",
            "item_hash": easy_hash,
            "author": dict(AUTHOR),
            "key": slots[EASY_MCQ]["planned_key"],
            "key_value": "fixture option",
            "solves": [solve(SOLVER_B, slots[EASY_MCQ]["planned_key"], easy_hash)],
            "machine": machine("structural"),
            "screens": screens(),
            "status": "agree",
            "adjudication": None,
        },
        {
            "item": HARD_MCQ,
            "response_format": "choice-4",
            "item_hash": hard_hash,
            "author": dict(AUTHOR),
            "key": slots[HARD_MCQ]["planned_key"],
            "key_value": "2.618",
            "solves": [
                solve(SOLVER_B, slots[HARD_MCQ]["planned_key"], hard_hash, seconds=200),
                solve(SOLVER_C, slots[HARD_MCQ]["planned_key"], hard_hash, seconds=210),
            ],
            "machine": machine("numeric", active=True),
            "screens": screens(),
            "status": "agree",
            "adjudication": None,
        },
        {
            "item": FRQ_ITEM,
            "part": part["part"],
            "response_format": "paper",
            "item_hash": frq_hash,
            "author": dict(AUTHOR),
            "reference_answer": "fixture reference",
            "points": [
                {"id": p["id"], "reference": True, "solvers": [True, True]} for p in part["points"]
            ],
            "solves": [
                {
                    **solve(SOLVER_B, "reference", frq_hash),
                    "scorer": {"model": "claude-opus-5-5", "family": "claude"},
                },
                {
                    **solve(SOLVER_C, "reference", frq_hash),
                    "scorer": {"model": "claude-opus-5-5", "family": "claude"},
                },
            ],
            "machine": machine("numeric", active=True),
            "screens": screens(),
            "status": "agree",
            "adjudication": None,
        },
    ]
    return {
        "schema_version": 1,
        "protocol": K.PROTOCOL,
        "revision": K.REVISION,
        "form": form["form"],
        "blueprint_sha256": blueprint_sha256,
        "inventory": [
            {"id": item, "slot_sha256": slot_sha256(record), "state": states[item]}
            for item, record in records.items()
        ],
        "events": [
            {
                "id": "bc-1-E001",
                "phase": "plan",
                "kind": "editorial",
                "date": "2026-12-21",
                "author": dict(AUTHOR),
                "reviewer": dict(SOLVER_B),
                "source_sha256": blueprint_sha256,
                "verdict": "pass",
                "report": None,
                "findings": [],
            }
        ],
        "rows": rows,
        "findings": [],
    }


def current_hashes(ledger: dict[str, Any]) -> dict[str, str]:
    """The hashes the ledger's rows were written against (the 'current content' of the fixture)."""
    return {
        (f"{row['item']}/{row['part']}" if "part" in row else row["item"]): row["item_hash"]
        for row in ledger["rows"]
    }
