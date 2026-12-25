"""Checks for the hand-written cy-2-4 questions whose key follows from what is printed."""

from __future__ import annotations

import re


def _block(printed, kind):
    return next(block for block in printed.passage if block["type"] == kind)


def _option(printed, text):
    """The id of the option that reads `text`."""
    return next(key for key, content in printed.options.items() if content[0]["text"] == text)


def _rows(printed, pattern):
    """Each log row's number and what `pattern` reads from it."""
    return [(row["n"], re.search(pattern, row["text"])) for row in _block(printed, "log")["rows"]]


def _longer_than(printed):
    """The one opening that lasts longer than the printed limit."""
    limit = int(re.search(r"longer than (\d+) seconds", printed.passage[0]["text"]).group(1))
    (number,) = [n for n, row in _rows(printed, r"open (\d+)s") if int(row.group(1)) > limit]
    return _option(printed, f"Row {number}")


def _true_order(printed):
    """The places in the order of their clocks once the fast one is set back."""
    note = printed.passage[0]["text"]
    fast, minutes = re.search(r"The (\w+) camera’s clock runs (\d+) minutes fast", note).groups()
    seen = []
    for place, clock in _block(printed, "table")["rows"]:
        hours, past = map(int, clock.split(":"))
        ahead = int(minutes) if place.lower() == fast else 0
        seen.append((60 * hours + past - ahead, place.lower()))
    assert len({when for when, _ in seen}) == len(seen), "two places at one time"
    return _option(printed, ", ".join(place for _, place in sorted(seen)).capitalize())


def _unaccounted(printed):
    """The row with more people than badges that the escorted visitor does not explain."""
    note = printed.passage[0]["text"]
    since, escort = re.search(
        r"signed in at (\d+:\d+) is being escorted by badge (\d+)", note
    ).groups()
    found = []
    for number, row in _rows(printed, r"(\d+:\d+) badge (\d+) \w+, camera (\d+)"):
        clock, badge, people = row.groups()
        explained = badge == escort and clock >= since and int(people) == 2
        if int(people) > 1 and not explained:
            found.append(number)
    (number,) = found
    return _option(printed, f"Row {number}")


def _long_single(printed):
    """The opening over the limit with a single badge read."""
    limit = int(re.search(r"longer than (\d+) seconds", printed.passage[0]["text"]).group(1))
    rows = _rows(printed, r"open (\d+)s, (\d+) read")
    (number,) = [n for n, row in rows if int(row.group(1)) > limit and row.group(2) == "1"]
    return _option(printed, f"Row {number}")


CHECKS = {"s33": _longer_than, "s34": _true_order, "s39": _unaccounted, "s44": _long_single}
