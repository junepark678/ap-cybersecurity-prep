"""The one BC-1 series replacement authorized by #336 for #516.

All pins below refer to 81f5369f (the last /2 ledger) with c38b75bf and 2697261e.
Validation also runs in source archives, without a Git history.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from apcy.review_policy import actor_line
from apcy.rulelib import Violation
from apcy.yamlio import load_yaml_text

PROTOCOL = "bc-checks/4"
SERIES = "bc-1-frq-b-q04"
PREDECESSOR = "857a596c175bb526a9502d5d1ba75ffc6d26cecc3253b0819d6426c619acecf2"
SLOT = "30d8d09342b61fd74fbcebc1f6a5b6ccc6bab4419deb3664f9f78ff0d417b559"
ORIGINAL = {
    "a": "6e7a4655439dd028608902a010aa70f1ec3f24c6a72f74030cae452766ea465a",
    "b": "de6043376ea8211a367bbf6523decb438a4ad57d635bd67bf1338b7b854ff64d",
    "c": "e8dd987ea63df0a58414c9bc9840713b33d1f7bbf143fdf920e203f9eaa861ac",
}
REPLACEMENT = {
    "a": "607e22e34cee84163777f1cbb2dfa59e7bc84094e0d837c467c3f5147c745e17",
    "b": "ba64fc1ca168db0f68358a02c1db6a4a5e15abed0c24bead1c02cfd9f0188d71",
    "c": "5dd63458a36765b8c69c4fd6bd0c28dc1efa973b7055c6009ddc707d53f37040",
}
EULER = "bc-1-frq-b-q03"
EULER_EDITS = {
    "a": (
        "7d6d7e03d1322130f56593431a5e485b0bf39b0aa694bc0994041e674e32074f",
        "a13a77ef7378f518f068aab2235dc40c4bbb67ad9f6f3ac875f54104e5690568",
        ["gpt-terra"],
    ),
    "b": (
        "c61af4d011e1e06423d3633bbb2a37f97c6832ba51e8b098302705a5d4171d70",
        "8ae847aa64f4f595fb1c2f74c1242efcd476d1ac51cecee8ae0b543290ec30b8",
        ["gpt-terra"],
    ),
}
HISTORY = "3347b0142e7992e7ee6a2d7d9a3acbaf629877656d9c2f46ab119b0ddefc817b"
# The two replacement tables were committed before scoring in 1d981393.
SOLVER_SEALS = {
    "gpt-astra": "804f19546e2b5b515bfffdd947c28b9f2c6401e6d3397cbc8e269bee66602274",
    "gpt-terra": "9597e35b5fb049f8fbcfd0255a5599e09b0c3f455f28fc8d0ba0d771fb27efe9",
}


def history_digest(ledger: dict[str, Any]) -> str:
    """Pin the other 62 responses, their original decisions, and the form history."""
    preserved = [
        [
            row["item"],
            row.get("part"),
            row["adjudication"]["supersedes_hash"]
            if "prior_adjudication" in row and row["adjudication"]
            else row["item_hash"],
            row["author"],
            row.get("prior_adjudication", row["adjudication"]),
        ]
        for row in ledger["rows"]
        if row["item"] != SERIES
    ]
    data = [ledger["blueprint_sha256"], ledger["events"], ledger["findings"], preserved]
    return hashlib.sha256(
        json.dumps(data, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def check_replacement(ledger: dict[str, Any]) -> list[Violation]:
    problems = []

    def require(ok: bool, where: str, expected: str) -> None:
        if not ok:
            problems.append(Violation("ledger replacement", where, "missing or changed", expected))

    require(
        ledger["form"] == "bc-1" and ledger.get("predecessor_sha256") == PREDECESSOR,
        "bc-1",
        "the approved BC-1 predecessor ledger",
    )
    require(
        history_digest(ledger) == HISTORY,
        "bc-1",
        "the 62 original non-series identities and their history",
    )
    euler_slots = [entry["slot_sha256"] for entry in ledger["inventory"] if entry["id"] == EULER]
    require(
        euler_slots == ["e06352ec146b10c47d0c75230226759c0595c1dc709036c0f909e5e0902d6e2d"],
        EULER,
        "the frozen Euler slot",
    )
    for row in ledger["rows"]:
        edit = EULER_EDITS.get(row.get("part")) if row["item"] == EULER else None
        if edit is None:
            require(
                "prior_adjudication" not in row,
                row["item"],
                "only the two Euler rows have earlier decisions",
            )
            continue
        old, new, dissent = edit
        decision = row["adjudication"] or {}
        require(
            "prior_adjudication" in row
            and row["item_hash"] == new
            and decision.get("by") == ["gpt-6.3-astra"]
            and decision.get("outcome") == "item-revised"
            and decision.get("supersedes_hash") == old
            and decision.get("superseded_dissenting_lines") == dissent,
            EULER,
            "the approved Euler revision with the full original dissent",
        )
    slots = [entry["slot_sha256"] for entry in ledger["inventory"] if entry["id"] == SERIES]
    require(slots == [SLOT], SERIES, "the frozen series slot")
    rows = [row for row in ledger["rows"] if row["item"] == SERIES]
    require([r.get("part") for r in rows] == list(REPLACEMENT), SERIES, "three replacement parts")
    for row in rows:
        part = row.get("part")
        if part not in ORIGINAL:
            continue
        location = f"{SERIES}/{part}"
        decision = row["adjudication"] or {}
        require(
            row["item_hash"] == REPLACEMENT[part] and actor_line(row["author"]) == "gpt-sol",
            location,
            "the accepted replacement content and author",
        )
        require(
            decision.get("by") == ["gpt-6.3-astra"]
            and decision.get("outcome") == "item-revised"
            and decision.get("supersedes_hash") == ORIGINAL[part]
            and decision.get("superseded_dissenting_lines") == [],
            location,
            "a revision of the original part with no prior dissent",
        )
    return problems


# The rejected and accepted sittings share 63 response hashes. Check the
# actual returned values and scores, even when their seal labels are intact.
EVIDENCE = Path("reviews/calculus-bc/bc-1")
SEALS_SHA256 = "6dbbab01030c520ce75a6bc6ad7191452080a89d1712616543398c4656e38ee6"
SCORES_SHA256 = "b75959483f3f05af0529005bb945736cc8dc0dd59acd532ba4731ef297e6aad7"


def _pinned(path: Path, expected: str) -> Any:
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError(f"changed evidence: {path}")
    return load_yaml_text(raw.decode("utf-8"), path)


def check_returns(ledger: dict[str, Any], directory: Path = EVIDENCE) -> list[Violation]:
    """Reconcile each imported field with the sealed answers and independent scoring."""
    try:
        seals = _pinned(directory / "seals.yaml", SEALS_SHA256)
        scores = _pinned(directory / "scores/gpt-luna.yaml", SCORES_SHA256)
        tables = {
            line: _pinned(directory / "solves" / f"{line}.yaml", digest)
            for line, digest in SOLVER_SEALS.items()
        }
    except (OSError, ValueError) as error:
        return [Violation("ledger replacement", "bc-1", str(error), "original sealed evidence")]

    def key(row: dict[str, Any]) -> tuple[str, str | None]:
        return row["item"], row.get("part")

    answers = {(line, key(row)): row for line, table in tables.items() for row in table["answers"]}
    grades = {(r["solver"], key(r)): r for r in scores["scores"]}
    models = {s["line"]: s["model"] for s in seals}
    problems = []
    for row in ledger["rows"]:
        where = "/".join(filter(None, key(row)))
        for index, solve in enumerate(row["solves"]):
            line = actor_line(solve["solver"])
            signed = answers.pop((line, key(row)), None)
            if signed is None:
                problems.append(
                    Violation(
                        "ledger replacement",
                        where,
                        "unknown or duplicate solve",
                        "one return per line",
                    )
                )
                continue
            expected = {
                "solver": {"model": models[line], "family": "openai"},
                "blind": True,
                "sealed_sha256": SOLVER_SEALS[line],
                "item_hash": signed["item_hash"],
                "answer": signed["answer"],
                "value": signed.get("value"),
                "method": signed.get("method", "Written solution in sealed answer table"),
                "seconds": signed["seconds"],
                "agrees": signed["answer"] == row.get("key"),
            }
            if "part" in row:
                grade = grades.pop((line, key(row)))
                expected["scorer"] = {"model": scores["model"], "family": "openai"}
                expected["agrees"] = grade["agrees"]
                points = {
                    p["id"]: p["solvers"][index]
                    for p in row.get("points", [])
                    if index < len(p["solvers"])
                }
                if points != grade["points"]:
                    problems.append(
                        Violation("ledger replacement", where, line, "signed point judgments")
                    )
            if signed["item_hash"] != row["item_hash"] or solve != expected:
                problems.append(
                    Violation("ledger replacement", where, line, "exact sealed response and score")
                )
    if answers or grades:
        problems.append(
            Violation(
                "ledger replacement", "bc-1", "incomplete pair", "fresh Astra and Terra returns"
            )
        )
    return problems
