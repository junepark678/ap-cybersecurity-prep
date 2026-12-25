"""Machine checks of the hand-written topic 5.5 questions whose answer follows from the print.

This file's name starts with ``_`` so that the engine does not read it as a template. Each check
reads the printed question and works the answer out from it: which entry fits a printed field
rule, what one pass of removal leaves behind, and what a cleaning rule saves.
"""

from __future__ import annotations

import re

from apcy.trainer.template import plain_text


def _block(q, kind: str) -> dict:
    (found,) = [block for block in q.passage if block["type"] == kind]
    return found


def _only(found: list):
    if len(found) != 1:
        raise ValueError(f"{len(found)} answers: {found}")
    return found[0]


def _options(q) -> dict[str, str]:
    return {i: plain_text(c) for i, c in q.options.items()}


def _s17(q) -> str:
    size = int(re.search(r"a code of (\d+) digits", plain_text(q.passage))[1])
    return _only([i for i, text in _options(q).items() if re.fullmatch(rf"\d{{{size}}}", text)])


def _s31(q) -> int:
    """Entries that are the required digits once outer spaces are trimmed."""
    if "exactly six digits" not in plain_text(q.passage):
        raise ValueError("unknown rule")
    entries = [row["text"].strip('"') for row in _block(q, "log")["rows"]]
    return sum(bool(re.fullmatch(r"\d{6}", entry.strip(" "))) for entry in entries)


def _s35(q) -> str:
    """The request that still holds ../ after one left-to-right removal."""
    if "removes each ../ from a file name once" not in plain_text(q.passage):
        raise ValueError("unknown filter")
    return _only([i for i, text in _options(q).items() if "../" in text.replace("../", "")])


def _s40(q) -> str:
    """The table row that breaks the rule for its field."""
    text = plain_text(q.passage)
    low, high = re.search(r"quantity is a whole number (\d) to (\d)", text).groups()
    size = int(re.search(r"note is up to (\d+) letters and spaces", text)[1])
    if "code is two capitals and two digits" not in text:
        raise ValueError("unknown code rule")
    rules = {
        "quantity": rf"[{low}-{high}]",
        "code": r"[A-Z]{2}\d{2}",
        "note": rf"[A-Za-z ]{{1,{size}}}",
    }
    rows = _block(q, "table")["rows"]
    bad = _only([n for n, field, value in rows if not re.fullmatch(rules[field], value)])
    return _only([i for i, option in _options(q).items() if option == f"Entry {bad}"])


def _s43(q) -> str:
    text = plain_text(q.passage)
    if "remove spaces and dashes, then require ten digits" not in text:
        raise ValueError("unknown rule")
    typed = re.search(r"A customer types ([\d -]*\d)\.", text)[1]
    kept = typed.replace(" ", "").replace("-", "")
    if len(kept) != 10:
        raise ValueError(f"{kept} is not ten digits")
    return _only([i for i, option in _options(q).items() if option == kept])


CHECKS = {"s17": _s17, "s31": _s31, "s35": _s35, "s40": _s40, "s43": _s43}
