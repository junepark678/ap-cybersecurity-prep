"""Machine checks of the hand-written topic 5.2 questions whose answer follows from the print.

The topic's templates are in topic_5_2.py; this file's name starts with ``_`` so that the engine
does not read it as another one. Each check reads the printed question and works the answer out
from it: a key size against a policy's limits, assessment and fixing dates against a schedule,
and who may both read and write under Bell-LaPadula.
"""

from __future__ import annotations

import datetime
import re

from apcy.trainer.template import plain_text

MONTHS = {m: n for n, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), 1)}


def _block(q, kind: str) -> dict:
    (found,) = [block for block in q.passage if block["type"] == kind]
    return found


def _only(found: list):
    if len(found) != 1:
        raise ValueError(f"{len(found)} answers: {found}")
    return found[0]


def _named(q, name: str) -> str:
    """The option that reads exactly this name."""
    return _only([i for i, c in q.options.items() if plain_text(c) == name])


def _s24(q) -> str:
    """The system whose key is outside the policy's range."""
    low, high = (
        int(size.replace(",", ""))
        for size in re.search(
            r"at ([\d,]+) bits or more and ([\d,]+) bits or fewer", plain_text(q.passage)
        ).groups()
    )
    rows = _block(q, "table")["rows"]
    outside = [
        name for name, key in rows if not low <= int(key.split()[0].replace(",", "")) <= high
    ]
    return _named(q, _only(outside))


def _month(text: str) -> int:
    """A month and year as a count of months."""
    month, year = text.split()
    return int(year) * 12 + MONTHS[month[:3]]


def _s26(q) -> str:
    """The site past its interval, or changed since it was last assessed."""
    text = plain_text(q.passage)
    interval = int(re.search(r"assessed every (\d+) months", text)[1])
    now = _month(re.search(r"It is now (\w+ \d{4})", text)[1])
    overdue = [
        site
        for site, assessed, change in _block(q, "table")["rows"]
        if now - _month(assessed) > interval
        or (change != "none since" and _month(change) > _month(assessed))
    ]
    return _named(q, _only(overdue))


def _day(text: str) -> datetime.date:
    month, day = text.split()
    return datetime.date(2026, MONTHS[month[:3]], int(day))


def _s28(q) -> str:
    """The flaw fixed after the days its rating allows."""
    text = plain_text(q.passage)
    days = {rating: int(n) for rating, n in re.findall(r"(high|moderate|low) (\d+)", text)}
    found = _day(re.search(r"found on (\w+ \d+)", text)[1])
    late = [
        flaw
        for flaw, rating, fixed in _block(q, "table")["rows"]
        if (_day(fixed) - found).days > days[rating]
    ]
    return _named(q, _only(late))


def _s34(q) -> str:
    """The levels that may both read up to and write down to the file."""
    text = plain_text(q.passage)
    top = re.search(r"from the top, are (\w+), (\w+) and (\w+)", text).groups()
    rank = {name: len(top) - i for i, name in enumerate(top)}
    file = rank[re.search(r"file is labeled (\w+)", text)[1]]
    both = {name for name, level in rank.items() if level >= file and level <= file}
    return _only([i for i, c in q.options.items() if set(plain_text(c).split(" and ")) == both])


CHECKS = {"s24": _s24, "s26": _s26, "s28": _s28, "s34": _s34}
