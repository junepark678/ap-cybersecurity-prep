"""Walk the printed rule table row by row for the printed packet.

Imports nothing that made a key: no apcy.drills, no apcy.verify.
"""

from __future__ import annotations

import re

from apcy.trainer.template import Printed, plain_text


def _number(address: str) -> tuple[int, ...]:
    parts = tuple(int(part) for part in address.split("."))
    if len(parts) != 4 or not all(0 <= part <= 255 for part in parts):
        raise ValueError(f"not an address: {address}")
    return parts


def _source_matches(cell: str, source: str) -> bool:
    if cell == "ALL":
        return True
    if cell.endswith("/24"):
        return _number(cell[:-3])[:3] == _number(source)[:3]
    if " - " in cell:
        low, high = cell.split(" - ")
        return _number(low) <= _number(source) <= _number(high)
    return _number(cell) == _number(source)


def _port_matches(cell: str, port: int) -> bool:
    if cell == "ALL":
        return True
    low, _, high = cell.partition("-")
    return int(low) <= port <= int(high or low)


def _read(q: Printed) -> tuple[dict, list[dict]]:
    (rows,) = [block for block in q.stem if block["type"] == "table"]
    rules = [dict(zip(rows["columns"], row)) for row in rows["rows"]]
    (line,) = [
        block["text"]
        for block in q.stem
        if block["type"] == "paragraph" and block["text"].startswith("Packet: ")
    ]
    packet = re.fullmatch(r"Packet: (Inbound|Outbound) (TCP|UDP) port (\d+) from ([\d.]+)", line)
    keys = ("Direction", "Protocol", "Port", "Source")
    return dict(zip(keys, packet.groups())), rules


def _first(rules: list[dict], packet: dict) -> dict:
    for rule in rules:
        if (
            rule["Direction"] in ("ALL", packet["Direction"])
            and rule["Protocol"] in ("ALL", packet["Protocol"])
            and _port_matches(rule["Port"], int(packet["Port"]))
            and _source_matches(rule["Source"], packet["Source"])
        ):
            return rule
    raise ValueError("no rule matches the packet")


def _judged(q: Printed, pattern: str, truth: tuple[str, ...]) -> list[str]:
    """The options whose words say what the walk found."""
    return [
        identifier
        for identifier, content in q.options
        if re.fullmatch(pattern, plain_text(content)).groups() == truth
    ]


def packet_trace(q: Printed) -> list[str]:
    packet, rules = _read(q)
    rule = _first(rules, packet)
    return _judged(q, r"Rule (\d+): (Allow|Deny)", (rule["Rule"], rule["Action"]))


def rule_order(q: Printed) -> list[str]:
    packet, rules = _read(q)
    move = re.match(r"Move rule (\d+) immediately before rule (\d+)\.", q.stem[-1]["text"])
    before = _first(rules, packet)
    order = {rule["Rule"]: rule for rule in rules}
    moving, target = move.groups()
    moved = []
    for label in order:
        if label == target:
            moved.append(order[moving])
        if label != moving:
            moved.append(order[label])
    after = _first(moved, packet)
    return _judged(
        q,
        r"Before: rule (\d+), (Allow|Deny)\. After: rule (\d+), (Allow|Deny)\.",
        (before["Rule"], before["Action"], after["Rule"], after["Action"]),
    )
