"""Addresses put into their zones by prefix, flows looked up in the rows, and reach worked out by
passing over the rules until nothing new is found. Every option is judged on its own.

Imports nothing that made a key: no apcy.drills, no apcy.verify.
"""

from __future__ import annotations

import re

from apcy.trainer.template import Printed, plain_text

FRAME = (
    r".+ splits its network into zones\. Its firewalls permit the new connections listed below, "
    r"and the replies to them, and deny other new connections between zones\. Devices in one zone "
    r"reach each other through a switch, not through a firewall\."
)
ADDRESS = r"(\d+\.\d+\.\d+)\.(\d+)"
SUPPOSE = (
    r"An intruder controls (\S+)\. Suppose they can take over each device that they can open a "
    r"connection to, and go on from there to reach (\S+?)\."
)


def _match(pattern: str, text: str) -> re.Match:
    found = re.fullmatch(pattern, text)
    if not found:
        raise ValueError(f"cannot read: {text!r}")
    return found


def _read(q: Printed):
    texts = [block["text"] for block in q.stem if block["type"] == "paragraph"]
    intro, *tail = texts
    _match(FRAME, intro)
    zone_table, rule_table = [block for block in q.stem if block["type"] == "table"]
    if zone_table["columns"] != ["Zone", "Addresses"]:
        raise ValueError("unknown zone table")
    if rule_table["columns"] != ["Rule", "From and to", "Port"]:
        raise ValueError("unknown rule table")
    prefixes = {}
    for zone, block in zone_table["rows"]:
        prefixes[_match(r"(\d+\.\d+\.\d+)\.x", block)[1]] = zone
    if len(prefixes) != len(zone_table["rows"]) or len(set(prefixes.values())) != len(prefixes):
        raise ValueError("a zone or a block is listed twice")
    rules = {}
    for number, crossing, port in rule_table["rows"]:
        source, target = _match(r"(\w+) to (\w+)", crossing).groups()
        if not {source, target} <= set(prefixes.values()) or source == target:
            raise ValueError(f"not two zones: {crossing}")
        rules[int(number)] = (source, target, int(port))
    if list(rules) != list(range(1, len(rule_table["rows"]) + 1)):
        raise ValueError("rules are not numbered from 1")
    return prefixes, rules, tail


def _zone(prefixes: dict, address: str) -> str:
    block, host = _match(ADDRESS, address).groups()
    if not 0 < int(host) < 255 or block not in prefixes:
        raise ValueError(f"no zone for {address}")
    return prefixes[block]


def _through(rules: dict, source: str, target: str, port: int) -> list[int]:
    return [number for number, rule in rules.items() if rule == (source, target, port)]


def _reachable(crossings: list[tuple[str, str]], start: str) -> set[str]:
    held = {start}
    while True:
        more = {target for source, target in crossings if source in held} - held
        if not more:
            return held
        held |= more


def _one(q: Printed, prefixes: dict, rules: dict, stated: str) -> list[str]:
    start, end, port = _match(
        r"(\S+) opens a new connection to (\S+) on TCP port (\d+)\.", stated
    ).groups()
    source, target = _zone(prefixes, start), _zone(prefixes, end)
    numbers = _through(rules, source, target, int(port))
    right = []
    for identifier, content in q.options:
        words = plain_text(content)
        if words == "No rule needed: one zone":
            true = source == target
        elif words == "No rule: it is denied":
            true = source != target and not numbers
        else:
            true = source != target and int(_match(r"Rule (\d+)", words)[1]) in numbers
        if true:
            right.append(identifier)
    return right


def _both(q: Printed, prefixes: dict, rules: dict) -> list[str]:
    (lines,) = [block["items"] for block in q.stem if block["type"] == "list"]
    found = []
    for label, line in zip(("First", "Second"), lines, strict=True):
        start, end, port = _match(rf"{label}: (\S+) to (\S+), TCP (\d+)", line).groups()
        source, target = _zone(prefixes, start), _zone(prefixes, end)
        found.append(source == target or bool(_through(rules, source, target, int(port))))
    claims = {
        "The first, not the second": [True, False],
        "The second, not the first": [False, True],
        "Both of them": [True, True],
        "Neither one": [False, False],
    }
    return [i for i, content in q.options if claims[plain_text(content)] == found]


def _spread(q: Printed, prefixes: dict, rules: dict, stated: str) -> list[str]:
    """The device's own zone and every zone that a rule starting there leads to."""
    ip = _match(r"Malware on (\S+) tries to spread to other devices\.", stated)[1]
    own = _zone(prefixes, ip)
    held = {own} | {target for source, target, _ in rules.values() if source == own}
    right = []
    for identifier, content in q.options:
        words = plain_text(content)
        if words.endswith(" alone"):
            named = [words.removesuffix(" alone")]
        else:
            named = re.split(r", | and ", words)
        if set(named) - set(prefixes.values()) or len(set(named)) != len(named):
            raise ValueError(f"not a list of zones: {words}")
        if set(named) == held:
            right.append(identifier)
    return right


def zones(q: Printed) -> list[str]:
    prefixes, rules, tail = _read(q)
    question = tail[-1]
    if question == "Which rule permits this connection?":
        (stated,) = tail[:-1]
        return _one(q, prefixes, rules, stated)
    if question == "Which of the two connections can be made?":
        if tail[:-1] != ["Two devices each try to open a new connection."]:
            raise ValueError("unexpected text before the question")
        return _both(q, prefixes, rules)
    if question == "Into which zones can it open a new connection directly?":
        (stated,) = tail[:-1]
        return _spread(q, prefixes, rules, stated)
    (stated,) = tail[:-1]
    first, goal = _match(SUPPOSE, stated).groups()
    start, end = _zone(prefixes, first), _zone(prefixes, goal)
    crossings = [(source, target) for source, target, _ in rules.values()]
    if question == "Which chain of rules would take them there?":
        right = []
        for identifier, content in q.options:
            words = plain_text(content)
            if words == "No chain of rules leads there":
                true = end not in _reachable(crossings, start)
            else:
                pair = _match(r"Rule (\d+), then rule (\d+)", words).groups()
                (a, b, _), (c, d, _) = (rules[int(n)] for n in pair)
                true = a == start and b == c and d == end
            if true:
                right.append(identifier)
        return right
    if question == "Which added rule would give them a chain of rules there?":
        if end in _reachable(crossings, start):
            raise ValueError("a chain is there already")
        claims = {}
        for identifier, content in q.options:
            words = plain_text(content)
            if words == "No rule listed here would":
                claims[identifier] = None
                continue
            source, target, _ = _match(r"(\w+) to (\w+), port (\d+)", words).groups()
            if not {source, target} <= set(prefixes.values()):
                raise ValueError(f"not two zones: {words}")
            claims[identifier] = end in _reachable([*crossings, (source, target)], start)
        works = [identifier for identifier, opens in claims.items() if opens]
        if works:
            return works
        return [identifier for identifier, opens in claims.items() if opens is None]
    raise ValueError(f"unknown question: {question}")
