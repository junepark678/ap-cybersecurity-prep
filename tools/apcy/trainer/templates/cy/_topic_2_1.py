"""Checks for the hand-written cy-2-1 questions whose key follows from what is printed."""

from __future__ import annotations


def _severity(printed):
    """The dollars that are paid only if the harm happens."""
    table = next(block for block in printed.passage if block["type"] == "table")
    return str(sum(int(dollars) for _, dollars, when in table["rows"] if when == "after a theft"))


CHECKS = {"s30": _severity}
