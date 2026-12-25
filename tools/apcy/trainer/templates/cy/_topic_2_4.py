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


def _no_read(printed):
    """The one opening with no badge read on a door that needs one."""
    (number,) = [
        n
        for n, row in _rows(printed, r"(no badge read|badge \d+), door")
        if row.group(1) == "no badge read"
    ]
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


def _long_for_its_door(printed):
    """The one opening over the stated multiple of that door's usual time."""
    rule = printed.passage[0]["text"]
    factor = {"twice": 2, "three times": 3}[
        re.search(r"more than (twice|three times) the door’s usual time", rule).group(1)
    ]
    first, seconds, second, other = re.search(
        r"The (\w+) door usually takes (\d+) seconds and the (\w+) door (\d+)", rule
    ).groups()
    usual = {first: int(seconds), second: int(other)}
    rows = _rows(printed, r"(\w+) door open (\d+)s")
    (number,) = [n for n, row in rows if int(row.group(2)) > factor * usual[row.group(1)]]
    return _option(printed, f"Row {number}")


CHECKS = {"s33": _no_read, "s34": _true_order, "s39": _unaccounted, "s44": _long_for_its_door}
