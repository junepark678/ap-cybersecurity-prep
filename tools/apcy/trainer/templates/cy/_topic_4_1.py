"""Machine checks for the written questions of cy-4-1.

Each check works out the answer again from what the question prints: its tables, its script and the
words that set the rule.
"""

from __future__ import annotations

import re

from apcy.trainer.template import plain_text


def _table(q) -> list[list[str]]:
    (rows,) = [block["rows"] for block in q.passage if block["type"] == "table"]
    return rows


def _option(q, text: str) -> str:
    """The one option that reads ``text``, or starts with it where it ends in a comma."""
    found = [
        ident
        for ident, content in q.options.items()
        if plain_text(content) == text
        or (text.endswith(",") and plain_text(content).startswith(text))
    ]
    if len(found) != 1:
        raise ValueError(f"{len(found)} options read {text!r}")
    return found[0]


def _one(found: list, what: str):
    if len(found) != 1:
        raise ValueError(f"{len(found)} {what} fit")
    return found[0]


def _s15(q) -> str:
    """The unit that is a chip in a piece of equipment and is on a network."""
    fits = [u for u, what, net in _table(q) if what.startswith("chip") and net != "none"]
    unit = _one(fits, "units")
    return _option(q, f"Unit {unit}")


def _s22(q) -> str:
    """The computers whose system matches and that ran the script on or after the date."""
    (script,) = [block["text"] for block in q.passage if block["type"] == "code"]
    system, month, day = re.search(r'os == "([^"]+)" and today >= "(\w+) (\d+)"', script).groups()
    months = ["April", "May", "June"]
    since = (months.index(month), int(day))
    hit = []
    for name, runs, seen in _table(q):
        name_of_month, number = seen.split()
        if runs == system and (months.index(name_of_month), int(number)) >= since:
            hit.append(name)
    if len(hit) == len(_table(q)):
        return _option(q, "The three computers, each of them")
    return _option(q, f"{hit[0]} and no other computer" if len(hit) == 1 else " and ".join(hit))


def _s31(q) -> str:
    """The allow rule that lets more than the office reach an office service."""
    office = re.search(r"the office, (\d+\.\d+\.\d+)\.0/24", plain_text(q.passage))[1]
    broad = [
        rule
        for rule, source, port in _table(q)
        if "blocked" not in port
        and "ticket page" not in port
        and not source.startswith(f"{office}.")
    ]
    return _option(q, f"Rule {_one(broad, 'rules')}")


def _s32(q) -> str:
    """The computer with no scanner running on which the file was opened."""
    fits = [n for n, scanner, did in _table(q) if scanner == "off" and did == "opened"]
    name = _one(fits, "computers")
    return _option(q, name)


def _s37(q) -> str:
    """Look the screen up in the printed rating table."""
    story = plain_text(q.passage)
    columns = {"Likely": 1, "Unlikely": 2}
    likely = "Likely" if "trigger often" in story else "Unlikely"
    harm = "Little" if "holds no data" in story else "Serious"
    rating = _one([row[columns[likely]] for row in _table(q) if row[0] == harm], "rows")
    return _option(q, f"{rating},")


def _s43(q) -> str:
    """Highest rating first, then the finding that more people can reach."""
    ranked = []
    for finding, reach, facts in _table(q):
        attack, harm = facts.split(", ")
        score = (harm == "serious") * (1 + (attack == "likely"))
        people = 10**9 if "public" in reach else int(reach.split()[0])
        ranked.append(((score, people), finding))
    best = max(rank for rank, _ in ranked)
    return _option(q, f"Finding {_one([f for rank, f in ranked if rank == best], 'findings')}")


def _s24(q) -> str:
    """The absence that the script's condition on days catches."""
    (script,) = [block["text"] for block in q.passage if block["type"] == "code"]
    limit = int(re.search(r"idle > (\d+)", script)[1])
    days = {"two": 14, "six": 42}
    fires = []
    for ident, content in q.options.items():
        leave = re.search(r"takes (\w+) weeks of leave", plain_text(content))
        if (days[leave[1]] if leave else 7) > limit:
            fires.append(ident)
    return _one(fires, "events")


CHECKS = {
    "s15": _s15,
    "s22": _s22,
    "s24": _s24,
    "s31": _s31,
    "s32": _s32,
    "s37": _s37,
    "s43": _s43,
}
