"""Physical access recipes. Each option must identify one distinct printed syslog event."""

from __future__ import annotations

import re
from datetime import datetime, time, timedelta

from apcy.verify.helpers import logs as lg
from apcy.verify.items import ParsedItem
from apcy.verify.registry import hook

_NAME = r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*"
_NUMBER = r"(?:0|[1-9][0-9]*)"
# A location is descriptive. Do not absorb another rule, qualification or event into it.
_LOCATION = (
    r"(?: of the(?: (?!(?:and|or|not|never|only|except|before|after|within|during|"
    r"door|zone|entry|exit|alert|seconds?|minutes?)\b)[a-z]+){1,3})?"
)
_CAPTIONS = {
    "door": (
        "records one opening per badge scan. Times in seconds show how long the door stayed open."
    ),
    "camera": "camera log. Times are synchronized with the motion detectors.",
}


def _stem(item: ParsedItem) -> str:
    if len(item.stem) != 1 or item.stem[0]["type"] != "paragraph":
        raise lg.LogError("print the complete rule and question in one paragraph")
    return " ".join(item.stem_text.lower().split())


def _rows(item: ParsedItem, process: str) -> list[lg.LogRow]:
    if len(item.stimulus) != 1 or item.stimulus[0]["type"] != "log":
        raise lg.LogError("print exactly one log block as the stimulus")
    (block,) = item.logs()
    if block.caption and not re.fullmatch(
        r"(?:[A-Z][A-Za-z0-9-]* )*" + re.escape(_CAPTIONS[process]), block.caption
    ):
        raise lg.LogError(f"unsupported {process} log caption, expected {_CAPTIONS[process]!r}")
    if not block.rows or len({n for n, _ in block.rows}) != len(block.rows):
        raise lg.LogError("print a nonempty log with unique row numbers")
    rows = lg.parse_rows(block.rows, family="system_log")
    for row in rows:
        if (
            row.fields["process"] != process
            or row.fields["pid"]
            or row.text[0].isdigit()  # a second row number in the syslog text
            or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.-]*", row.fields["host"])
        ):
            raise lg.LogError(f"row {row.number}: expected 'Mon DD HH:MM:SS host {process}: ...'")
    return rows


def _flags(
    item: ParsedItem, events: dict[tuple[str, ...], bool], pattern: str, example: str
) -> list[bool]:
    """Require a bijection, including for distractors and events that fail the predicate."""
    seen = set()
    flags = []
    for option in item.options:
        match = re.fullmatch(pattern, option.text.strip().lower())
        if not match or len(option.blocks) != 1 or option.blocks[0]["type"] != "paragraph":
            raise lg.LogError(f"option {option.label}: expected {example!r}")
        ref = match.groups()
        if ref in seen:
            raise lg.LogError(f"option {option.label} repeats event {ref}")
        if ref not in events:
            raise lg.LogError(f"option {option.label} refers to unknown event {ref}")
        seen.add(ref)
        flags.append(events[ref])
    if events.keys() != seen:
        raise lg.LogError(f"missing options for events {sorted(events.keys() - seen)}")
    return flags


_RANGE = re.compile(
    rf"the ({_NAME}) door{_LOCATION} normally stays open for ({_NUMBER}) to ({_NUMBER}) seconds"
)
_DOOR_QUESTION = (
    "which finding warrants investigation for a possible second person entering on one scan?"
)


def _upper_bounds(stem: str) -> dict[str, int]:
    *ranges, question = stem.split(". ")
    if not ranges or question != _DOOR_QUESTION:
        raise lg.LogError("give each door's normal range and ask about a second person on one scan")
    bounds = {}
    for sentence in ranges:
        match = _RANGE.fullmatch(sentence)
        if not match:
            raise lg.LogError(f"expected a door's normal range in seconds, got {sentence!r}")
        door, low, high = match.groups()
        if door in bounds or int(low) > int(high):
            raise lg.LogError(f"duplicate or reversed range for door {door!r}")
        bounds[door] = int(high)
    return bounds


@hook("logs.door-duration")
def door_duration(item: ParsedItem) -> list[bool]:
    """Find openings strictly longer than the normal range for their door."""
    bounds = _upper_bounds(_stem(item))
    events = {}
    for row in _rows(item, "door"):
        match = re.fullmatch(
            rf"({_NAME}) badge=({_NUMBER}) open=({_NUMBER})s", row.fields["message"].lower()
        )
        if not match:
            raise lg.LogError(f"row {row.number}: expected a door name, badge=N and open=Ns")
        door, badge, seconds = match.groups()
        if door not in bounds:
            raise lg.LogError(f"row {row.number}: no normal range for door {door!r}")
        if (door, badge) in events:
            raise lg.LogError(f"row {row.number}: duplicate event for door {door!r}, badge {badge}")
        events[door, badge] = int(seconds) > bounds[door]
    unused = bounds.keys() - {door for door, _ in events}
    if unused:
        raise lg.LogError(f"no events for doors {sorted(unused)}")
    return _flags(
        item,
        events,
        rf"the ({_NAME}) door event for badge ({_NUMBER})",
        "The rear door event for badge 9",
    )


_CAMERA_RULE = re.compile(
    rf"security confirmed an unauthorized (entry into|exit from) the ({_NAME}) zone{_LOCATION}\. "
    r"to document the motion alert at ([0-9]{2}:[0-9]{2}:[0-9]{2}), staff need footage of "
    r"that (entry|exit) within ([a-z]+|[1-9][0-9]*) (seconds?) before or after the alert\. "
    r"which camera clip meets the rule\?"
)
_SECONDS = dict(zip("one two three four five six seven eight nine ten".split(), range(1, 11)))


@hook("logs.camera-clip")
def camera_clip(item: ParsedItem) -> list[bool]:
    """Match the direction and zone within the stated distance from the alert, ends included."""
    rule = _CAMERA_RULE.fullmatch(_stem(item))
    if not rule:
        raise lg.LogError("expected one direction, zone, motion alert and before-or-after window")
    movement, zone, clock, footage, amount, unit = rule.groups()
    if movement.split()[0] != footage:
        raise lg.LogError("the confirmed direction and requested footage disagree")
    direction = {"entry": "enters", "exit": "leaves"}[footage]
    seconds = int(amount) if amount.isdigit() else _SECONDS.get(amount)
    if not seconds or seconds >= 86400 or (seconds == 1) != (unit == "second"):
        raise lg.LogError(f"unsupported alert window {amount} {unit}")
    rows = _rows(item, "camera")
    days = {row.time.date() for row in rows}
    if len(days) != 1:
        raise lg.LogError("the alert needs camera rows from one day")
    try:
        alert = datetime.combine(days.pop(), time.fromisoformat(clock))
    except ValueError:
        raise lg.LogError(f"invalid motion alert time {clock!r}") from None
    window = timedelta(seconds=seconds)
    if (alert - window).date() != (alert + window).date():
        raise lg.LogError("the alert window crosses midnight without a printed date")

    events = {}
    for row in rows:
        match = re.fullmatch(
            rf"({_NAME}), ({_NAME}) zone, person (enters|leaves)", row.fields["message"].lower()
        )
        if not match:
            raise lg.LogError(
                f"row {row.number}: expected camera name, zone and person enters/leaves"
            )
        camera, location, action = match.groups()
        if (camera,) in events:
            raise lg.LogError(f"row {row.number}: duplicate clip for camera {camera!r}")
        events[(camera,)] = (
            location == zone and action == direction and abs(row.time - alert) <= window
        )
    return _flags(
        item, events, rf"the clip from the ({_NAME}) camera", "The clip from the ramp camera"
    )
