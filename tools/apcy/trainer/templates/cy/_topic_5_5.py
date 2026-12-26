"""Machine checks of the hand-written topic 5.5 questions whose answer follows from the print.

This file's name starts with ``_`` so that the engine does not read it as a template. Each check
reads the printed question and works the answer out from it: where a path resolves, which entry
breaks a field rule, what one pass of removal leaves behind, and what a cleaning rule saves.
"""

from __future__ import annotations

import posixpath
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


def _s31(q) -> str:
    """The path that passes a text-prefix check while lying outside the folder."""
    text = plain_text(q.passage)
    folder = re.search(r"to the folder (/[\w/]*\w)", text)[1]
    if f"begins with the text {folder}." not in text:
        raise ValueError("unknown check")

    def slips(name: str) -> bool:
        path = posixpath.normpath(posixpath.join(folder, name))
        return path.startswith(folder) and not path.startswith(folder + "/")

    return _only([i for i, name in _options(q).items() if slips(name)])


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
    if "remove spaces, then require three digits, a dash and seven digits" not in text:
        raise ValueError("unknown rule")
    typed = re.search(r"A customer types ([\d -]*\d)\.", text)[1]
    kept = typed.replace(" ", "")
    if not re.fullmatch(r"\d{3}-\d{7}", kept):
        raise ValueError(f"{kept} does not fit the rule")
    return _only([i for i, option in _options(q).items() if option == kept])


CHECKS = {"s31": _s31, "s35": _s35, "s40": _s40, "s43": _s43}
