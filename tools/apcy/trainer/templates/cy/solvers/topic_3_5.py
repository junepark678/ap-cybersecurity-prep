"""A window opened at each log line and read forward, and every option judged on its own.

The rule sentence gives the threshold, what is counted and the window. Each source's lines are
then taken window by window: a window starts at one of its own lines and holds what follows
within 59 or 60 seconds, and both readings must agree.

Imports nothing that made a key: no apcy.drills, no apcy.verify.
"""

from __future__ import annotations

import re
from fractions import Fraction

from apcy.trainer.template import Printed, plain_text

CLOCK = r"(\d\d:\d\d:\d\d)"
RULE = re.compile(
    r".+ alerts as soon as one source has tried (\d+) or more different (hosts|ports on one host) "
    rf"(?:within any 60 seconds|from {CLOCK} through {CLOCK})\."
)
LINE = re.compile(rf"{CLOCK} (\d+\.\d+\.\d+\.\d+) > ([a-z0-9-]+):(\d+)")
KEY_LINE = "Each line is one connection try: time, source > host:port."


def _match(pattern: re.Pattern | str, text: str) -> re.Match:
    found = re.fullmatch(pattern, text)
    if not found:
        raise ValueError(f"cannot read: {text!r}")
    return found


def _seconds(clock: str) -> int:
    hours, minutes, seconds = map(int, clock.split(":"))
    if hours > 23 or minutes > 59 or seconds > 59:
        raise ValueError(f"not a time: {clock}")
    return 3600 * hours + 60 * minutes + seconds


def _read(q: Printed):
    rule, key_line, *tail = [block["text"] for block in q.stem if block["type"] == "paragraph"]
    if key_line != KEY_LINE:
        raise ValueError("unknown log format")
    need, things, start, end = _match(RULE, rule).groups()
    (record,) = [block for block in q.stem if block["type"] == "log"]
    lines = []
    for row in record["rows"]:
        clock, source, host, port = _match(LINE, row["text"]).groups()
        lines.append((_seconds(clock), source, host, int(port)))
    times = [line[0] for line in lines]
    if times != sorted(set(times)):
        raise ValueError("the log is not in time order")
    fixed = None if start is None else (_seconds(start), _seconds(end))
    if fixed and fixed[0] >= fixed[1]:
        raise ValueError("the window ends before it starts")
    return int(need), "hosts" if things == "hosts" else "ports", fixed, lines, tail


def _reaches(window: list, need: int, things: str) -> int | None:
    """When the lines of one window, read in order, first show ``need`` different targets."""
    seen: dict = {}
    for at, _, host, port in window:
        if things == "hosts":
            bucket, item = "", host
        else:
            bucket, item = host, port
        seen.setdefault(bucket, set()).add(item)
        if len(seen[bucket]) >= need:
            return at
    return None


def _alerts(need: int, things: str, fixed, lines: list, span: int) -> dict[str, int]:
    """Each source the rule alerts on, with the time of its first alert."""
    found = {}
    for source in sorted({line[1] for line in lines}):
        mine = [line for line in lines if line[1] == source]
        if fixed:
            windows = [[line for line in mine if fixed[0] <= line[0] <= fixed[1]]]
        else:
            windows = [
                [o for o in mine[i:] if o[0] - first[0] <= span] for i, first in enumerate(mine)
            ]
        times = [t for window in windows if (t := _reaches(window, need, things)) is not None]
        if times:
            found[source] = min(times)
    return found


def alert(q: Printed):
    need, things, fixed, lines, tail = _read(q)
    found = _alerts(need, things, fixed, lines, 59)
    if found != _alerts(need, things, fixed, lines, 60):
        raise ValueError("the answer turns on whether 60 seconds apart is inside")
    sources = sorted({line[1] for line in lines})
    question = tail[-1]
    if question == "How many different hosts does the rule count for it?":
        (intro,) = tail[:-1]
        source = _match(r"Check the source (\S+) against this rule\.", intro)[1]
        if not fixed or things != "hosts" or source not in sources:
            raise ValueError("a count needs one window and a source in the log")
        hosts = {h for t, s, h, _ in lines if s == source and fixed[0] <= t <= fixed[1]}
        return Fraction(len(hosts))
    if len(tail) != 1:
        raise ValueError("unexpected text before the question")
    right = []
    if question == "Which sources does the rule alert on?":
        if len(sources) != 2:
            raise ValueError("expected two sources")
        for identifier, content in q.options:
            words = plain_text(content)
            if words == "Both sources":
                claim = set(sources)
            elif words == "Neither source":
                claim = set()
            else:
                one, other = _match(r"([\d.]+), not ([\d.]+)", words).groups()
                if {one, other} != set(sources):
                    raise ValueError("an option names a source that is not in the log")
                claim = {one}
            if claim == set(found):
                right.append(identifier)
        return right
    if question == "At what time does the rule raise its first alert?":
        earliest = min(found.values(), default=None)
        for identifier, content in q.options:
            words = plain_text(content)
            if words == "It raises no alert":
                claim = None
            else:
                claim = _seconds(_match(rf"At {CLOCK}", words)[1])
            if claim == earliest:
                right.append(identifier)
        return right
    raise ValueError(f"unknown question: {question}")
