"""Identify scan methods by scan speed, then time the requested alert from scan start."""

import re
from collections.abc import Sequence
from typing import NamedTuple

_COLUMNS = ("Trial", "Processor load", "Scan time", "Delivery time")
_LOADS = ("Light", "Heavy")
_DURATION = r"(?P<seconds>[1-9][0-9]*) (?P<unit>seconds?)"
_STEM = re.compile(
    r"A terminal with limited processing power uses signature matching and anomaly analysis\. "
    r"The trials follow their usual speed ranking\. Under (?P<load>light|heavy) load, "
    rf"(?P<method>a signature|an anomaly) alert is due within {_DURATION} of scan start\. "
    r"Delivery begins when scanning ends\. Which result should the operator record\?"
)
_CLAIM = re.compile(
    rf"Trial (?P<trial>[A-Z]) would be (?:{_DURATION} (?P<direction>early|late)|exactly on time)\."
)


class Timing(NamedTuple):
    scan: int
    delivery: int


type Trials = dict[str, dict[str, Timing]]


def _time(cell: str, column: str) -> int:
    match = re.fullmatch(r"(0|[1-9][0-9]*) s", cell)
    if not match:
        raise ValueError(f"expected whole seconds like '4 s' for {column}, got {cell!r}")
    return int(match[1])


def read_trials(columns: Sequence[str], rows: Sequence[Sequence[str]]) -> Trials:
    """Index the two complete pairs of measurements by trial and processor load."""
    if sorted(columns) != sorted(_COLUMNS):
        raise ValueError(f"expected the four scan table columns {', '.join(_COLUMNS)}")
    trials: Trials = {}
    for row in rows:
        if len(row) != len(columns):
            raise ValueError("expected four cells in each scan trial row")
        fields = dict(zip(columns, row, strict=True))
        trial, load = fields["Trial"], fields["Processor load"]
        if not re.fullmatch("[A-Z]", trial) or load not in _LOADS:
            raise ValueError("expected one uppercase trial letter and Light or Heavy load")
        times = trials.setdefault(trial, {})
        if load in times:
            raise ValueError(f"duplicate trial {trial} under {load} load")
        times[load] = Timing(
            _time(fields["Scan time"], "Scan time"),
            _time(fields["Delivery time"], "Delivery time"),
        )
    if len(trials) != 2 or any(len(times) != len(_LOADS) for times in trials.values()):
        raise ValueError("expected two trials, each measured once at Light and Heavy load")
    return trials


def _seconds(match: re.Match[str]) -> int:
    seconds = int(match["seconds"])
    if match["unit"] != ("second" if seconds == 1 else "seconds"):
        raise ValueError("use '1 second' or a plural duration like '2 seconds'")
    return seconds


def alert_result(stem: str, trials: Trials) -> tuple[str, int]:
    """Return the requested trial and signed seconds after its deadline (negative if early)."""
    match = _STEM.fullmatch(" ".join(stem.split()))
    if not match:
        raise ValueError(
            "expected the usual scan speed ranking, load, alert method, deadline from scan "
            "start and delivery immediately after scanning"
        )
    deadline = _seconds(match)
    left, right = trials
    rankings = []
    for load in _LOADS:
        a, b = trials[left][load].scan, trials[right][load].scan
        if a == b:
            raise ValueError(f"scan times tie under {load} load")
        rankings.append((left, right) if a < b else (right, left))
    if rankings[0] != rankings[1]:
        raise ValueError("scan speed ranking changes between Light and Heavy load")
    signature, anomaly = rankings[0]
    trial = signature if match["method"] == "a signature" else anomaly
    timing = trials[trial][match["load"].capitalize()]
    return trial, timing.scan + timing.delivery - deadline


def claim(text: str, trials: Trials) -> tuple[str, int]:
    """Parse the entire claim, including the trial even when the margin is correct."""
    match = _CLAIM.fullmatch(" ".join(text.split()))
    if not match:
        raise ValueError(
            "expected 'Trial R would be' followed by a margin like '2 seconds early.', "
            "'1 second late.' or 'exactly on time.'"
        )
    trial = match["trial"]
    if trial not in trials:
        raise ValueError(f"trial {trial} is absent from the scan table")
    if match["direction"] is None:
        return trial, 0
    seconds = _seconds(match)
    return trial, seconds if match["direction"] == "late" else -seconds
