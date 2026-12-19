"""Physical access recipes using printed syslog events and access rules."""

from __future__ import annotations

import re
from collections.abc import Iterator
from datetime import datetime, time, timedelta

from apcy.verify.helpers import logs as lg
from apcy.verify.items import LogBlock, ParsedItem
from apcy.verify.registry import hook

_NAME = r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*"
_ORG = r"[A-Z][A-Za-z0-9-]*(?: [A-Z][A-Za-z0-9-]*)*"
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


def _log(item: ParsedItem) -> LogBlock:
    if len(item.stimulus) != 1 or item.stimulus[0]["type"] != "log":
        raise lg.LogError("print exactly one log block as the stimulus")
    (block,) = item.logs()
    if not block.rows or len({n for n, _ in block.rows}) != len(block.rows):
        raise lg.LogError("print a nonempty log with unique row numbers")
    return block


def _syslog(block: LogBlock, *processes: str) -> list[lg.LogRow]:
    rows = lg.parse_rows(block.rows, family="system_log")
    for row in rows:
        if (
            row.fields["process"] not in processes
            or row.fields["pid"]
            or row.text[0].isdigit()  # a second row number in the syslog text
            or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.-]*", row.fields["host"])
        ):
            expected = "/".join(processes)
            raise lg.LogError(f"row {row.number}: expected 'Mon DD HH:MM:SS host {expected}: ...'")
    return rows


def _rows(item: ParsedItem, process: str) -> list[lg.LogRow]:
    block = _log(item)
    if block.caption and not re.fullmatch(
        r"(?:[A-Z][A-Za-z0-9-]* )*" + re.escape(_CAPTIONS[process]), block.caption
    ):
        raise lg.LogError(f"unsupported {process} log caption, expected {_CAPTIONS[process]!r}")
    return _syslog(block, process)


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
_CAMERA_REPORT = re.compile(
    rf"a guard confirmed that two people entered the ({_NAME}) zone{_LOCATION} "
    r"together no more than ([a-z]+|[1-9][0-9]*) (seconds?) before or after the "
    r"([0-9]{2}:[0-9]{2}:[0-9]{2}) motion alert\. each entrant needs a separate badge "
    r"approval\. people can leave freely\. "
    r"which clip corroborates the report, and what does it show about access\?"
)
_BREACH_REPORT = re.compile(
    rf"during a drill, a guard reported a breach in the ({_NAME}) zone{_LOCATION} "
    r"within ([a-z]+|[1-9][0-9]*) (seconds?) of the ([0-9]{2}:[0-9]{2}:[0-9]{2}) motion "
    r"alert\. each badge approval admits one person\. ([a-z]+|[1-9][0-9]*) (seconds?) "
    r"(before|after) the alert, a fake courier tricked a worker into holding the door\. "
    r"every other extra entrant followed a badge holder in unnoticed\. "
    r"which finding supports the report and identifies the attack\?"
)
_CLOSED_ZONE = re.compile(
    rf"a motion detector in the ({_NAME}) zone{_LOCATION} alerted at "
    r"([0-9]{2}:[0-9]{2}:[0-9]{2})\. the zone is closed to everyone at that hour\. "
    r"staff check the clips within ([a-z]+|[1-9][0-9]*) (seconds?) of the alert\. "
    r"which clip confirms a genuine breach, and what does it show\?"
)
# Only a person's recorded action confirms a breach. Other movement is no breach. Power
# cutting and equipment destruction are described, not named, because the framework gives
# them no attack names.
_CLIP_ATTACKS = {
    "person searches discarded papers": "dumpster diving",
    "person watches a door code being entered": "shoulder surfing",
    # Tampering with breakers cuts power. Smashing equipment destroys it.
    "person switches off panel breakers": "power being cut",
    "person smashes a ticket machine": "equipment being destroyed",
}
_CLIP_EVENT = re.compile(
    rf"({_NAME}), ({_NAME}) zone, (animal crosses|"
    + "|".join(re.escape(action) for action in _CLIP_ATTACKS)
    + ")"
)
_SECONDS = dict(zip("one two three four five six seven eight nine ten".split(), range(1, 11)))


def _interval(amount: str, unit: str) -> timedelta:
    seconds = int(amount) if amount.isdigit() else _SECONDS.get(amount)
    if not seconds or seconds >= 86400 or (seconds == 1) != (unit == "second"):
        raise lg.LogError(f"unsupported alert window {amount} {unit}")
    return timedelta(seconds=seconds)


def _alert_window(
    rows: list[lg.LogRow], clock: str, amount: str, unit: str
) -> tuple[datetime, timedelta]:
    window = _interval(amount, unit)
    days = {row.time.date() for row in rows}
    if len(days) != 1:
        raise lg.LogError("the alert needs camera rows from one day")
    try:
        alert = datetime.combine(days.pop(), time.fromisoformat(clock))
    except ValueError:
        raise lg.LogError(f"invalid motion alert time {clock!r}") from None
    if (alert - window).date() != (alert + window).date():
        raise lg.LogError("the alert window crosses midnight without a printed date")
    return alert, window


def _entry_findings(item: ParsedItem, report: re.Match[str]) -> list[bool]:
    """Match the reported opening and, given an account of assistance, classify the breach."""
    zone, amount, unit, clock, *assistance = report.groups()
    block = _log(item)
    if not re.fullmatch(
        rf"{_ORG} camera counts and badge approvals per door opening\. "
        r"All clocks are synchronized with the motion detector\.",
        block.caption,
    ):
        raise lg.LogError("expected synchronized badge and camera counts per opening")
    rows = _syslog(block, "camera")
    alert, window = _alert_window(rows, clock, amount, unit)
    assisted_at = None
    if assistance:
        offset, scale, direction = assistance
        delta = _interval(offset, scale)
        assisted_at = alert - delta if direction == "before" else alert + delta
        if sum(row.time == assisted_at for row in rows) != 1:
            raise lg.LogError("the worker's account must identify exactly one opening")
        pattern = rf"the ({_NAME}) clip supports the report and indicates (tailgating|piggybacking)"
    else:
        pattern = (
            rf"the ({_NAME}) clip shows (an unauthorized entry|enough approvals for both entrants)"
        )

    cameras = set()
    findings = set()
    for row in rows:
        clip = re.fullmatch(
            rf"({_NAME}), ({_NAME}), in=({_NUMBER}) out={_NUMBER} approvals=({_NUMBER})",
            row.fields["message"].lower(),
        )
        if not clip or clip[1] in cameras:
            raise lg.LogError(f"row {row.number}: expected a distinct camera and three counts")
        camera, location, entries, approvals = clip.groups()
        cameras.add(camera)
        if row.time == assisted_at and int(entries) <= int(approvals):
            raise lg.LogError("the assisted opening must have an extra entrant")
        if location != zone or abs(row.time - alert) > window or int(entries) != 2:
            continue
        # An exit changes occupancy but cannot authorize someone else's entry.
        if assisted_at is None:
            description = (
                "an unauthorized entry"
                if int(approvals) < int(entries)
                else "enough approvals for both entrants"
            )
            findings.add((camera, description))
        elif int(approvals) == 1:
            # The counts establish a breach. Awareness comes from the worker's account.
            findings.add((camera, "piggybacking" if row.time == assisted_at else "tailgating"))

    flags = []
    seen = set()
    for label, text in _claims(item):
        claim = re.fullmatch(pattern, text)
        if not claim or claim[1] not in cameras:
            raise lg.LogError(f"option {label}: expected an access finding for a printed clip")
        finding = claim.groups()
        if finding in seen:
            raise lg.LogError(f"option {label} repeats a camera finding")
        seen.add(finding)
        flags.append(finding in findings)
    if cameras != {camera for camera, _ in seen}:
        raise lg.LogError("missing options for camera clips")
    return flags


def _closed_zone_findings(item: ParsedItem, report: re.Match[str]) -> list[bool]:
    """Confirm the alert with a person's action in the closed zone and state what it shows."""
    zone, clock, amount, unit = report.groups()
    rows = _rows(item, "camera")
    alert, window = _alert_window(rows, clock, amount, unit)
    cameras = set()
    findings = set()
    for row in rows:
        clip = _CLIP_EVENT.fullmatch(row.fields["message"].lower())
        if not clip or clip[1] in cameras:
            raise lg.LogError(f"row {row.number}: expected a distinct camera, zone and action")
        camera, location, action = clip.groups()
        cameras.add(camera)
        if location == zone and abs(row.time - alert) <= window and action in _CLIP_ATTACKS:
            findings.add((camera, _CLIP_ATTACKS[action]))

    pattern = (
        rf"the ({_NAME}) clip confirms a breach and shows "
        rf"({'|'.join(sorted(set(_CLIP_ATTACKS.values())))})"
    )
    flags = []
    seen = set()
    for label, text in _claims(item):
        claim = re.fullmatch(pattern, text)
        if not claim or claim[1] not in cameras:
            raise lg.LogError(f"option {label}: expected an attack finding for a printed clip")
        finding = claim.groups()
        if finding in seen:
            raise lg.LogError(f"option {label} repeats a camera finding")
        seen.add(finding)
        flags.append(finding in findings)
    if cameras != {camera for camera, _ in seen}:
        raise lg.LogError("missing options for camera clips")
    return flags


@hook("logs.camera-clip")
def camera_clip(item: ParsedItem) -> list[bool]:
    """Match a confirmed movement and, when counts are printed, assess authorization. In a
    zone closed at the alert time, confirm a breach from a person's action and state what it
    shows."""
    stem = _stem(item)
    if report := _CLOSED_ZONE.fullmatch(stem):
        return _closed_zone_findings(item, report)
    if report := _CAMERA_REPORT.fullmatch(stem) or _BREACH_REPORT.fullmatch(stem):
        return _entry_findings(item, report)
    rule = _CAMERA_RULE.fullmatch(stem)
    if not rule:
        raise lg.LogError("expected one direction, zone, motion alert and before-or-after window")
    movement, zone, clock, footage, amount, unit = rule.groups()
    if movement.split()[0] != footage:
        raise lg.LogError("the confirmed direction and requested footage disagree")
    direction = {"entry": "enters", "exit": "leaves"}[footage]
    rows = _rows(item, "camera")
    alert, window = _alert_window(rows, clock, amount, unit)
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


def _claims(item: ParsedItem) -> Iterator[tuple[str, str]]:
    """Read each complete claim, keeping the label only for diagnostics."""
    for option in item.options:
        if len(option.blocks) != 1 or option.blocks[0]["type"] != "paragraph":
            raise lg.LogError(f"option {option.label}: expected one claim in one paragraph")
        yield option.label, " ".join(option.text.lower().split()).removesuffix(".")


_BADGE_CAPTION = re.compile(
    rf"({_ORG}) badge log\. The readers share a clock and require a physical card\."
)
_TRAVEL = re.compile(
    r"travel between the sites takes ([1-9][0-9]*) (seconds?|minutes?|hours?)\. "
    r"(.+) issued one card with this number\. which attack would explain both successful scans\?"
)
_SCAN = re.compile(rf"site=({_NAME}) badge=({_NUMBER}) granted")
_DUPLICATE = re.compile(rf"someone used a duplicate card at the ({_NAME}) site")
_FOLLOW = re.compile(rf"a stranger followed a worker through the ({_NAME}) door")
_HOLD = re.compile(rf"a visitor persuaded a worker to hold the ({_NAME}) door open")


def _travel_time(stem: str, caption: str) -> timedelta:
    readers = _BADGE_CAPTION.fullmatch(caption)
    if not readers:
        raise lg.LogError("the badge log caption must state a shared clock and physical card use")
    rule = _TRAVEL.fullmatch(stem)
    if not rule or rule[3] != readers[1].lower():
        raise lg.LogError("give travel time, one card from the issuer and ask about both scans")
    amount, unit = int(rule[1]), rule[2]
    if (amount == 1) == unit.endswith("s"):
        raise lg.LogError("travel time and unit disagree")
    return timedelta(seconds=amount * {"second": 1, "minute": 60, "hour": 3600}[unit.rstrip("s")])


@hook("logs.badge-travel")
def badge_travel(item: ParsedItem) -> list[bool]:
    """Which attacks can account for two physical scans of the same badge number?"""
    block = _log(item)
    travel = _travel_time(_stem(item), block.caption)
    rows = _syslog(block, "reader")
    if len(rows) != 2 or len({row.time.date() for row in rows}) != 1:
        raise lg.LogError("print two scans on one day")
    sites, badges = set(), set()
    for row in rows:
        scan = _SCAN.fullmatch(row.fields["message"].lower())
        if not scan:
            raise lg.LogError(f"row {row.number}: expected 'site=NAME badge=N granted'")
        sites.add(scan[1])
        badges.add(scan[2])
    if len(sites) != 2 or len(badges) != 1:
        raise lg.LogError("both grants must use one badge number at two different sites")

    first, last = sorted(row.time for row in rows)
    flags = []
    for label, claim in _claims(item):
        if claim == "someone stole the card and carried it between sites":
            flags.append(last - first >= travel)
            continue
        duplicate = _DUPLICATE.fullmatch(claim)
        attack = duplicate or _FOLLOW.fullmatch(claim) or _HOLD.fullmatch(claim)
        if not attack:
            raise lg.LogError(f"option {label}: expected card theft, duplication or a door bypass")
        if attack[1] not in sites:
            raise lg.LogError(f"option {label}: unknown site {attack[1]!r}")
        # Either site could have the copy. Following or holding a door adds no card scan.
        flags.append(duplicate is not None)
    return flags


_ESCORT = re.compile(
    rf"a visitor may enter the ({_NAME}(?: {_NAME}){{0,2}}) only with a staff escort\. "
    r"the camera covers the entire room and its one doorway\. "
    r"what does the footage establish about the activity around the alert\?"
)
_UNAUTHORIZED = re.compile(
    r"the visitor entered without permission (after|before) the staff member left"
)


def _visit(block: LogBlock, room: str) -> tuple[str, bool]:
    """Return the visitor's observed action and whether staff had already left."""
    if not re.fullmatch(rf"{_ORG} security log with camera observations", block.caption):
        raise lg.LogError("expected a security log caption with camera observations")
    rows = _syslog(block, "entry", "sensor", "camera")
    if len({(row.fields["host"], row.time.date()) for row in rows}) != 1:
        raise lg.LogError("print one security log from one host on one day")
    events = {
        ("entry", f"{room} staff badge accepted"): "badge",
        ("sensor", f"{room} motion alert"): "alert",
    }
    for name in {room, room.split()[-1]}:
        events.update(
            {
                ("camera", f"staff member leaves {name}"): "departure",
                ("camera", f"visitor enters empty {name} alone"): "alone",
                ("camera", f"visitor remains outside the {name}"): "outside",
                ("camera", f"visitor enters {name} with the staff member as escort"): "escorted",
            }
        )
    times = {}
    for row in rows:
        event = events.get((row.fields["process"], row.fields["message"].lower()))
        if not event or event in times:
            raise lg.LogError(f"row {row.number}: unknown or repeated event for {room!r}")
        times[event] = row.time
    required = {"badge", "alert", "departure"}
    if len(times) != 4 or not required <= times.keys():
        raise lg.LogError("print one badge acceptance, alert, departure and visitor observation")
    (action,) = times.keys() - required
    if times["departure"] == times[action]:
        raise lg.LogError("the camera times do not establish which event came first")
    return action, times["departure"] < times[action]


@hook("logs.visitor-escort")
def visitor_escort(item: ParsedItem) -> list[bool]:
    """Apply an escort requirement to what the camera shows at the covered doorway."""
    rule = _ESCORT.fullmatch(_stem(item))
    if not rule:
        raise lg.LogError("state the staff escort rule, full camera coverage and footage question")
    room = rule[1]
    action, left_first = _visit(_log(item), room)
    flags = []
    for label, claim in _claims(item):
        if claim == "the visitor had permission because a staff badge was accepted":
            # The rule requires an escort. Badge acceptance alone never establishes permission.
            flags.append(False)
        elif match := _UNAUTHORIZED.fullmatch(claim):
            flags.append(action == "alone" and left_first == (match[1] == "after"))
        elif claim == "the visitor came in with an escort who then left the room":
            flags.append(action == "escorted" and not left_first)
        elif claim in {
            f"the staff member left and the visitor remained outside the {name}"
            for name in (room, room.split()[-1])
        }:
            flags.append(action == "outside" and left_first)
        else:
            raise lg.LogError(
                f"option {label}: expected a badge, unescorted entry, escort or outside claim"
            )
    return flags
