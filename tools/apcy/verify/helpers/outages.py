"""Read outage estimates and compare annual operating losses in whole dollars."""

from __future__ import annotations

import re
from collections.abc import Sequence

_FREQUENCY = "expected outages per year"
_WAGES = "extra wages per outage"
_REFUNDS = "late delivery refunds per outage"
_REPLACEMENT = "sorter replacement value"
_MEASURES = {_FREQUENCY, _WAGES, _REFUNDS, _REPLACEMENT}

_COUNTS = "one two three four five six seven eight nine ten eleven twelve".split()
_DOLLARS = r"\$(?:0|[1-9][0-9]*|[1-9][0-9]{0,2}(?:,[0-9]{3})+)"
_ENTRY = re.compile(
    rf"([a-z]+|[1-9][0-9]*) (outages?) a year with ({_DOLLARS}) in "
    r"(combined annual losses|equipment replacement costs)\.?"
)


def _dollars(value: str) -> int:
    return int(value.removeprefix("$").replace(",", ""))


def annual_loss(columns: Sequence[str], rows: Sequence[Sequence[str]]) -> tuple[int, int]:
    """Return annual outage count and total loss. Validate the asset value but exclude it."""
    if [c.strip().lower() for c in columns] != ["measure", "estimate"]:
        raise ValueError("the outage table needs columns Measure and Estimate")
    estimates = {}
    for index, row in enumerate(rows, 1):
        if len(row) != 2:
            raise ValueError(f"outage row {index} must have two cells")
        measure, value = row[0].strip().lower(), row[1].strip()
        if measure not in _MEASURES:
            raise ValueError(f"unsupported outage measure {measure!r}")
        if measure in estimates:
            raise ValueError(f"duplicate outage measure {measure!r}")
        if measure == _FREQUENCY:
            if not re.fullmatch(r"[1-9][0-9]*", value):
                raise ValueError(f"{measure} must be a positive integer, got {value!r}")
            estimates[measure] = int(value)
        else:
            if not re.fullmatch(_DOLLARS, value):
                raise ValueError(f"{measure} must be a whole dollar amount, got {value!r}")
            estimates[measure] = _dollars(value)
    if missing := _MEASURES - estimates.keys():
        raise ValueError(f"missing outage measures: {', '.join(sorted(missing))}")
    frequency = estimates[_FREQUENCY]
    return frequency, frequency * (estimates[_WAGES] + estimates[_REFUNDS])


def annual_entry(text: str) -> tuple[int, int] | None:
    """Read a complete entry. An equipment replacement claim reports no operating loss."""
    match = _ENTRY.fullmatch(" ".join(text.lower().split()))
    if not match:
        raise ValueError("expected a yearly outage count and annual losses or replacement costs")
    count, noun, amount, kind = match.groups()
    if count.isdigit():
        frequency = int(count)
    elif count in _COUNTS:
        frequency = _COUNTS.index(count) + 1
    else:
        raise ValueError(f"unsupported outage count {count!r}")
    if noun != ("outage" if frequency == 1 else "outages"):
        raise ValueError(f"outage count and noun disagree in {text!r}")
    if kind == "equipment replacement costs":
        return None
    return frequency, _dollars(amount)
