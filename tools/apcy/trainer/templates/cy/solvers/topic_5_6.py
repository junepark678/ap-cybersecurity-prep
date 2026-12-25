"""Check the printed record against each indicator in turn.

Imports nothing that made a key: no apcy.drills, no apcy.verify.
"""

from __future__ import annotations

import re

from apcy.trainer.template import Printed

REQUEST = re.compile(r'\[[^\]]+\] "(GET|POST) (\S+) HTTP/1\.1" \d{3} \d+')
REVIEW = re.compile(r"field=(\w+) value=\[([^\]]+)\] request_bytes=(\d+)")


def _record(q: Printed) -> tuple[str, str, str, list[str], int]:
    (listing,) = [block["text"] for block in q.stem if block["type"] == "code"]
    first, second = listing.splitlines()
    method, path = REQUEST.fullmatch(first).groups()
    field, tokens, size = REVIEW.fullmatch(second).groups()
    return method, path, field, tokens.split(", "), int(size)


def _cutoff(q: Printed) -> int:
    found = re.search(r"request of ([\d,]+) bytes or more is oversized", q.stem[-1]["text"])
    return int(found[1].replace(",", ""))


def _signs(method: str, path: str, tokens: list[str]) -> dict[str, tuple[bool, str, str]]:
    """Each attack: whether its sign is present, where, and what it is."""
    quoted = any(token in ("'", '"') for token in tokens)
    keyword = any(
        token.upper() in ("OR", "WHERE", "FROM", "IN") and token.isupper() for token in tokens
    )
    return {
        "SQL injection": (quoted and keyword, "value", "quote and database keyword"),
        "Cross-site scripting": ("<script>" in tokens, "value", "script tag"),
        "Directory traversal": (
            method == "GET" and ".." in path.split("/"),
            "path",
            "parent step in a GET request",
        ),
    }


def request(q: Printed) -> str:
    method, path, field, tokens, size = _record(q)
    question = q.stem[-1]["text"]
    if question.endswith("oversized cutoff?"):
        gap = _cutoff(q) - size
        way = "below" if gap > 0 else "above" if gap < 0 else "at"
        return f"{abs(gap):,} bytes {way} the cutoff"
    signs = _signs(method, path, tokens)
    present = [name for name, (found, _, _) in signs.items() if found]
    if question.startswith("Which part"):
        (name,) = present
        _, where, clue = signs[name]
        location = "request path" if where == "path" else f"{field} value"
        return f"The {location}: {clue}"
    if size >= _cutoff(q):
        present.append("Buffer overflow")
    if not present:
        if not all(token.isalpha() and token.islower() for token in tokens) or ".." in path:
            raise ValueError("something unexplained is in the record")
        return "No sign of these attacks"
    (name,) = present
    return name
