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


def _unexplained(printed):
    """The one motion line while, by the reads, nobody is inside."""
    inside, empty = set(), []
    for row in _block(printed, "log")["rows"]:
        read = re.search(r" (in|out) +badge (\d+)", row["text"])
        if read:
            move = inside.add if read.group(1) == "in" else inside.remove
            move(read.group(2))
        elif row["text"].endswith("motion") and not inside:
            empty.append(row["n"])
    (number,) = empty
    return _option(printed, f"Row {number}")


CHECKS = {"s33": _no_read, "s34": _true_order, "s39": _unaccounted, "s44": _unexplained}
