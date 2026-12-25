"""Machine checks of the hand-written topic 5.6 questions whose answer follows from the print.

The topic's template is topic_5_6.py; this file's name starts with ``_`` so that the engine does
not read it as another one. Each check reads the printed question and works the answer out from
it: entry numbers and paths in a log, rules about counts and data sets, digests in tables and
listings, times from two clocks and a leave note, the reach and timing of monitoring tools, and a
rule list read from the top.
"""

from __future__ import annotations

import ipaddress
import re
from urllib.parse import unquote

from apcy.trainer.template import plain_text


def _block(q, kind: str) -> dict:
    (found,) = [block for block in q.passage if block["type"] == kind]
    return found


def _only(found: list):
    if len(found) != 1:
        raise ValueError(f"{len(found)} answers: {found}")
    return found[0]


def _option(q, pattern: str) -> str:
    """The one option whose text matches."""
    return _only([i for i, c in q.options.items() if re.search(pattern, plain_text(c))])


def _s13(q) -> int:
    numbers = [row["n"] for row in _block(q, "log")["rows"]]
    return sum(later - earlier - 1 for earlier, later in zip(numbers, numbers[1:]))


def _s16(q) -> str:
    """The first hand-off at which the digest differs from the one before it."""
    rows = _block(q, "table")["rows"]
    digests = [row[1] for row in rows]
    changed = [i for i in range(1, len(digests)) if digests[i] != digests[i - 1]]
    at = _only(changed)
    names = [r"Approval", r"editor", r"web server", r"member"]
    pattern = rf"{names[at - 1]}.*{names[at]}"
    return _option(q, pattern)


def _s20(q) -> str:
    text = plain_text(q.passage)
    times = {"twice": 2, "three times": 3}[re.search(r"more than (twice|three times)", text)[1]]
    rows = _block(q, "table")["rows"]
    name = _only([row[0] for row in rows if int(row[2]) > times * int(row[1])])
    return _option(q, rf"^{name}$")


def _s21(q) -> str:
    """Compare each file's listed and new value as hexadecimal, case aside."""
    lines = _block(q, "code")["text"].splitlines()
    changed = []
    for listed, now in zip(lines[::2], lines[1::2]):
        name = listed.split()[0]
        if listed.split()[-1].lower() != now.split()[-1].lower():
            changed.append(name)
    if len(changed) == 1:
        return _option(q, rf"The {changed[0]} file")
    return _option(q, r"^Both" if changed else r"^Neither")


def _minutes(clock: str) -> int:
    hours, minutes = clock.split(":")
    return 60 * int(hours) + int(minutes)


def _s23(q) -> str:
    """Put the desk PC's times right, then sort the rows."""
    drift, way = re.search(r"runs (\d+) minutes (slow|fast)", plain_text(q.passage)).groups()
    shift = int(drift) if way == "slow" else -int(drift)
    times = []
    for row in _block(q, "log")["rows"]:
        source, clock = row["text"].split()[:2]
        times.append((_minutes(clock) + (shift if source == "desk" else 0), row["n"]))
    order = ", ".join(str(n) for _, n in sorted(times))
    return _option(q, rf"^{order}$")


def _s30(q) -> int:
    """The cheapest set of tools that reports a change within a day and a copy, at once, from
    every place that holds the client file."""
    places = {"server"} | ({"laptop"} if "on a laptop" in plain_text(q.passage) else set())
    tools = []
    for item in _block(q, "list")["items"]:
        price = re.search(r"\$([\d,]+) a year", item)
        cost = int(price[1].replace(",", "")) if price else 0
        watched = {place for place in ("server", "laptop") if place in item}
        tools.append((cost, "changed files each night" in item, "at once" in item, watched))
    totals = []
    for bits in range(1, 2 ** len(tools)):
        chosen = [tool for i, tool in enumerate(tools) if bits >> i & 1]
        copies = set().union(*(watched for _, _, at_once, watched in chosen if at_once))
        if any(changes for _, changes, _, _ in chosen) and places <= copies:
            totals.append(sum(cost for cost, _, _, _ in chosen))
    return min(totals)


def _s31(q) -> str:
    """The first rule that fits the request's hour, size, contents and address."""
    rules = _block(q, "list")["items"]
    request = plain_text(q.passage).rsplit("\n", 1)[1]
    clock = _minutes(re.search(r"At (\d\d:\d\d)", request)[1])
    size = int(re.search(r"([\d,]+)-byte", request)[1].replace(",", ""))
    address = ipaddress.ip_address(re.search(r"address ([\d.]+\d)", request)[1])

    def fits(rule: str) -> bool:
        if "test bench" in rule:
            network = ipaddress.ip_network(re.search(r"[\d.]+/\d+", rule)[0])
            start, end = (_minutes(t) for t in re.findall(r"\d\d:\d\d", rule))
            return address in network and start <= clock < end
        if found := re.match(r"([\d,]+) bytes or more", rule):
            return size >= int(found[1].replace(",", ""))
        if "script tag" in rule:
            return "script tag" in request
        return True

    number = next(n for n, rule in enumerate(rules, 1) if fits(rule))
    return _option(q, rf"^Rule {number}\b")


def _s36(q) -> str:
    """The one path that, decoded, has a part that is ``..`` alone."""
    rows = _block(q, "log")["rows"]
    found = [r["n"] for r in rows if ".." in unquote(r["text"].split()[1]).split("/")]
    return _option(q, rf"^Entry {_only(found)}$")


def _s37(q) -> str:
    """The opening made by an account whose owner was on leave at that time."""
    text = plain_text(q.passage)
    away = [
        (user, day[:3], 0) for user, day in re.findall(r"(\w+) was on leave all of (\w+)", text)
    ]
    off = re.findall(r"(\w+) was off on (\w+) until noon", text)
    away += [(user, day[:3], 12 * 60) for user, day in off]
    found = []
    for opened, account in _block(q, "table")["rows"]:
        day, clock = opened.split()
        for user, gone, until in away:
            if (account, day) == (user, gone) and (not until or _minutes(clock) < until):
                found.append((day, clock))
    day, clock = _only(found)
    return _option(q, rf"^{day}\w* at {clock}$")


def _s38(q) -> str:
    """The newest backup whose digest is the one recorded for the edit in force that day."""
    records = [
        (int(day), digest)
        for day, digest in re.findall(r"June (\d+), giving (\w+)", plain_text(q.passage))
    ]
    good = []
    for taken, digest in _block(q, "table")["rows"]:
        day = int(taken.split()[1])
        if digest == max(record for record in records if record[0] <= day)[1]:
            good.append(day)
    return _option(q, rf"^June {max(good)}$")


def _s39(q) -> str:
    """Law-covered sets first, then the one that stops work soonest."""
    hours = {"hour": 1, "hours": 1, "weeks": 24 * 7, "month": 24 * 30}
    ranked = []
    for name, law, stops in _block(q, "table")["rows"]:
        count, unit = stops.split()
        wait = (1 if count == "a" else int(count)) * hours[unit]
        ranked.append((law != "yes", wait, name))
    return _option(q, rf"^{min(ranked)[2]}$")


def _s41(q) -> str:
    """The answered request that holds injection text and returns far more than a search."""
    top = re.search(r"to ([\d,]+) bytes", plain_text(q.passage))[1]
    most = int(top.replace(",", ""))
    found = []
    for row in _block(q, "log")["rows"]:
        *_, status, size = row["text"].split()
        injected = "OR 1=1" in row["text"]
        if injected and status == "200" and int(size.replace(",", "")) > most:
            found.append(row["n"])
    return _option(q, rf"^Row {_only(found)}$")


def _s43(q) -> str:
    """The written file that the script's list does not name."""
    text = plain_text(q.passage)
    listed = re.findall(r"\w+\.\w{3}", re.search(r"The list names (.+?)\.(?:\n|$)", text)[1])
    written = re.findall(r"\w+\.\w{3}", text.split("writes to")[1])
    return _option(q, rf"^{_only([name for name in written if name not in listed])}$")


CHECKS = {
    "s13": _s13,
    "s16": _s16,
    "s20": _s20,
    "s21": _s21,
    "s23": _s23,
    "s30": _s30,
    "s31": _s31,
    "s36": _s36,
    "s37": _s37,
    "s38": _s38,
    "s39": _s39,
    "s41": _s41,
    "s43": _s43,
}
