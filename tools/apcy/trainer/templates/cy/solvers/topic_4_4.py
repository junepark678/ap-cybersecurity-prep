"""Count failures by comparing the printed clock strings, then apply the printed rules.

Imports nothing that made a key: no apcy.drills, no apcy.verify.
"""

from __future__ import annotations

import re
from fractions import Fraction

from apcy.trainer.template import Printed, plain_text

LINE = re.compile(
    r"Jun 14 (\d\d:\d\d:\d\d) \S+ login: (Failed|Accepted) password for (\w+) from ([\d.]+)"
)


def _text(block: dict) -> str:
    return block["text"] if block["type"] == "paragraph" else ""


def _failures(q: Printed) -> dict[str, list[tuple[str, str]]]:
    """Source to (clock, account) for each failure inside the window."""
    (window,) = [
        found
        for block in q.stem
        if (found := re.fullmatch(r"The window runs from (\S+) to (\S+), both.*", _text(block)))
    ]
    start, end = window.groups()
    (record,) = [block for block in q.stem if block["type"] == "log"]
    held: dict[str, list[tuple[str, str]]] = {}
    for row in record["rows"]:
        clock, outcome, account, source = LINE.fullmatch(row["text"]).groups()
        # Two-digit clock fields order the same as text and as times.
        if outcome == "Failed" and start <= clock <= end:
            held.setdefault(source, []).append((clock, account))
    return held


def _busiest(held: dict) -> str:
    ranked = sorted(held, key=lambda source: len(held[source]), reverse=True)
    if len(ranked) > 1 and len(held[ranked[0]]) == len(held[ranked[1]]):
        raise ValueError("two sources are equally busy")
    return ranked[0]


def _seconds(clock: str) -> int:
    hours, minutes, seconds = map(int, clock.split(":"))
    return 3600 * hours + 60 * minutes + seconds


def login(q: Printed):
    held = _failures(q)
    question = q.stem[-1]["text"]
    if found := re.fullmatch(r"How many failed logins from ([\d.]+) fall.*", question):
        return Fraction(len(held[found[1]]))
    source = _busiest(held)
    if question.startswith("Which source"):
        truth = (source, str(len(held[source])))
        return [
            identifier
            for identifier, content in q.options
            if re.fullmatch(r"([\d.]+) with (\d+) failures?", plain_text(content)).groups() == truth
        ]
    (facts,) = [block["items"] for block in q.stem if block["type"] == "list"]
    notes = dict(re.fullmatch(r"Context for ([\d.]+) — (.+)", item).groups() for item in facts)
    burst = held[source]
    spread = _seconds(max(clock for clock, _ in burst)) - _seconds(min(c for c, _ in burst))
    accounts = len({account for _, account in burst})
    note = notes[source]
    if len(burst) < 4 or spread > 30:
        raise ValueError("not a burst")
    table = {
        "Online guessing": accounts == 1 and note == "no further evidence",
        "Password spraying": accounts >= 4 and note == "one common password",
        "Credential stuffing": accounts >= 4
        and note in ("distinct stolen pairs", "distinct factory pairs"),
        "Insufficient evidence": accounts > 1 and note == "no further evidence",
    }
    return [identifier for identifier, content in q.options if table[plain_text(content)]]
