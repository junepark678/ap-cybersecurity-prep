"""Machine checks of the hand-written topic 5.6 questions whose answer follows from the print.

The topic's template is topic_5_6.py; this file's name starts with ``_`` so that the engine does
not read it as another one. Each check reads the printed question and works the answer out from
it: entry numbers in a log, a rule about usual and current counts, digests in a table or a list,
and times from two clocks.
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


CHECKS = {"s13": _s13, "s16": _s16, "s20": _s20, "s21": _s21, "s23": _s23}
