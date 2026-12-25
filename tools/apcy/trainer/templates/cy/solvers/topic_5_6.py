"""Check the printed record against each indicator in turn.

Imports nothing that made a key: no apcy.drills, no apcy.verify.
"""

from __future__ import annotations

import re

from apcy.trainer.template import Printed, plain_text

REQUEST = re.compile(r'\[[^\]]+\] "(GET|POST) (\S+) HTTP/1\.1" \d{3} \d+')
REVIEW = re.compile(r"field=(\w+) value=\[([^\]]+)\] request_bytes=(\d+)")


def _records(q: Printed) -> list[tuple[str, str, str, list[str], int]]:
    """Method, path, field, tokens and request size of each printed record."""
    (listing,) = [block["text"] for block in q.stem if block["type"] == "code"]
    lines = [line for line in listing.splitlines() if not re.fullmatch(r"Request \d", line)]
    found = []
    for first, second in zip(lines[::2], lines[1::2], strict=True):
        method, path = REQUEST.fullmatch(first).groups()
        field, tokens, size = REVIEW.fullmatch(second).groups()
        found.append((method, path, field, tokens.split(", "), int(size)))
    return found


def _cutoff(q: Printed) -> int:
    found = re.search(r"request of ([\d,]+) bytes or more is oversized", q.stem[-1]["text"])
    return int(found[1].replace(",", ""))


def _signs(method: str, path: str, field: str, tokens: list[str]) -> set[tuple[str, str]]:
    """The attacks whose sign is in the record, each with the words for where and what."""
    quoted = any(token in ("'", '"') for token in tokens)
    keyword = any(
        token.upper() in ("OR", "WHERE", "FROM", "IN") and token.isupper() for token in tokens
    )
    parent = "a step up to the parent folder (..) in a GET request"
    table = (
        (quoted and keyword, "SQL injection", f"{field} value: a quote and a database keyword"),
        ("<script>" in tokens, "Cross-site scripting", f"{field} value: a script tag"),
        (
            method == "GET" and ".." in path.split("/"),
            "Directory traversal",
            f"request path: {parent}",
        ),
    )
    return {(name, f"The {where}") for present, name, where in table if present}


def _sized(q: Printed, words: str) -> bool:
    """Whether an option about the size of requests is right."""
    records, cutoff = _records(q), _cutoff(q)
    big = {number for number, record in enumerate(records, 1) if record[4] >= cutoff}
    named = {
        "Request 1 alone": {1},
        "Request 2 alone": {2},
        "Both requests": {1, 2},
        "Neither request": set(),
    }
    if len(records) == 2:
        return named[words] == big
    size = f"{records[0][4]:,}"
    if found := re.fullmatch(r"(Yes|No): request_bytes is ([\d,]+)", words):
        return found[2] == size and (found[1] == "Yes") == bool(big)
    if found := re.fullmatch(r"request_bytes, ([\d,]+)", words):
        return found[1] == size and bool(big)
    # The other numbers of a record say nothing about the size of the request.
    other = (
        r"(Yes|No): (the response is [\d,]+ bytes|the status is \d+)"
        r"|The response size, [\d,]+|The status code, \d+|Request and response together, [\d,]+"
        r"|The number of words in the \w+ value, \d+"
    )
    if not re.fullmatch(other, words):
        raise ValueError(f"not an option about a size: {words}")
    return False


def request(q: Printed) -> list[str]:
    question = q.stem[-1]["text"]
    options = [(identifier, plain_text(content)) for identifier, content in q.options]
    if not question.endswith(("point to?", "points to an attack?")):
        return [identifier for identifier, words in options if _sized(q, words)]
    ((method, path, field, tokens, size),) = _records(q)
    signs = _signs(method, path, field, tokens)
    if question.startswith("Which part"):
        return [identifier for identifier, words in options if words in {w for _, w in signs}]
    present = {name for name, _ in signs}
    if size >= _cutoff(q):
        present.add("Buffer overflow")
    if not present:
        if not all(token.isalpha() and token.islower() for token in tokens) or ".." in path:
            raise ValueError("something unexplained is in the record")
        present.add("No sign of these attacks")
    return [identifier for identifier, words in options if words in present]
