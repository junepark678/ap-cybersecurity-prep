"""The one BC-1 series replacement authorized by #336 for #516.

All pins below refer to 81f5369f (the last /2 ledger) and c38b75bf (new source).
Validation also runs in source archives, without a Git history.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any

from apcy.review_policy import actor_line
from apcy.rulelib import Violation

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
HISTORY = "3347b0142e7992e7ee6a2d7d9a3acbaf629877656d9c2f46ab119b0ddefc817b"
OLD_SEALS = {
    "6f0df95d6d2f35f5411a5baa63bce46f4a19238bf31a8828c73df2512ee7779a",
    "147287e134c8e80b36b79d884576d9b3a57ee9c1c70db216db7cd67f9883a256",
}
# The two replacement tables were committed before scoring in 0e6081bb.
SOLVER_SEALS = {
    "gpt-astra": "c9dc6e94119748b6aa7cf6bd1a1aef30adff623bc68403b73267ebbc33e8967a",
    "gpt-terra": "8050e52ceb3ed5753cd884e6338ca4ecf79f5d2769dbf1f9d8a61e9af75f5cd8",
}


def history_digest(ledger: dict[str, Any]) -> str:
    """Pin the other 62 responses, their original decisions, and the form history."""
    preserved = [
        [
            row["item"],
            row.get("part"),
            row["item_hash"],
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
    require(history_digest(ledger) == HISTORY, "bc-1", "the 62 retained rows and their history")
    for row in ledger["rows"]:
        if "prior_adjudication" in row:
            require(
                row["item"] != SERIES
                and (row["adjudication"] or {}).get("outcome") == "solver-error",
                row["item"],
                "a preserved decision only on an unchanged response with new dissent",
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
            decision.get("outcome") == "item-revised"
            and decision.get("supersedes_hash") == ORIGINAL[part]
            and decision.get("superseded_dissenting_lines") == [],
            location,
            "a revision of the original part with no prior dissent",
        )
    return problems


def check_returns(ledger: dict[str, Any]) -> list[Violation]:
    """A form-wide seal identifies one whole student table, including the new parts."""
    seals = SOLVER_SEALS.copy()
    problems = []
    for row in ledger["rows"]:
        solves = row["solves"]
        lines = {actor_line(solve["solver"]) for solve in solves}
        if not SOLVER_SEALS.keys() <= lines:
            problems.append(
                Violation(
                    "ledger replacement",
                    row["item"],
                    "incomplete pair",
                    "fresh Astra and Terra returns",
                )
            )
        for solve in solves:
            line = actor_line(solve["solver"])
            if line is not None:
                digest = solve["sealed_sha256"]
                if digest in OLD_SEALS or seals.setdefault(line, digest) != digest:
                    problems.append(
                        Violation(
                            "ledger replacement",
                            row["item"],
                            line,
                            "one new whole-form seal per line",
                        )
                    )
            # The original pair was scored by Luna before the additional sitting.
            expected = "gpt-astra" if line == "gpt-luna" else "gpt-luna"
            if "part" in row and (
                not solve.get("scorer") or actor_line(solve["scorer"]) != expected
            ):
                problems.append(
                    Violation(
                        "ledger replacement",
                        row["item"],
                        "invalid scorer",
                        f"independent scoring by {expected}",
                    )
                )
    return problems
