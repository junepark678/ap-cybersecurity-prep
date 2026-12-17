"""Compute from complete sentences in a figure's accessible description."""

from __future__ import annotations

import re
from fractions import Fraction


def _sentences(alt: str) -> list[str]:
    # The space after a full stop distinguishes a sentence break from a decimal point.
    return " ".join(alt.lower().split()).removesuffix(".").split(". ")


def egress_outages(alt: str) -> dict[str, bool]:
    """Trace single-link outages. An internal firewall cannot enforce the internet policy."""
    starts = {}
    primary = {}
    backup = {}
    for sentence in _sentences(alt):
        start = re.fullmatch(
            r"the ([a-z]+ [a-z]+) reaches ([a-z]) through an internal firewall", sentence
        )
        solid = re.fullmatch(
            r"the solid route from ([a-z]) passes firewall (f[1-9]\d*) to the ([a-z]+) link",
            sentence,
        )
        dashed = re.fullmatch(
            r"the dashed route from ([a-z]) joins the ([a-z]+) route (before|after) (f[1-9]\d*)",
            sentence,
        )
        if start and start[1] not in starts:
            starts[start[1]] = start[2]
        elif solid and solid[1] not in primary:
            primary[solid[1]] = (solid[2], solid[3])
        elif dashed and dashed[1] not in backup:
            backup[dashed[1]] = (dashed[2], dashed[3], dashed[4])
        else:
            raise ValueError(f"unknown or duplicate route description {sentence!r}")

    junctions = set(starts.values())
    filters = {link: firewall for firewall, link in primary.values()}
    if (
        len(starts) != 2
        or len(junctions) != 2
        or junctions != primary.keys()
        or junctions != backup.keys()
        or len(filters) != 2
        or len(set(filters.values())) != 2
    ):
        raise ValueError("expected two junctions, each with a distinct filtered exit and backup")
    choices = {}
    for origin, junction in starts.items():
        _, normal = primary[junction]
        alternate, position, firewall = backup[junction]
        if alternate == normal or filters.get(alternate) != firewall:
            raise ValueError("backup must join the other exit at its own firewall")
        for failed in filters:
            article = "an" if failed[0] in "aeiou" else "a"
            choice = f"{origin} during {article} {failed} outage"
            choices[choice] = failed == normal and position == "after"
    return choices


_VIEW = re.compile(
    r"at the ([a-z]+ (?:wall|beam)), "
    r"(?:(both(?: dots)? are inside)|both(?: dots)? are outside|the (?:left|right) dot is outside)"
    r"(?: the shaded view)?, the mount is (\S+) m high and "
    r"(?:the floor is clear|a (\S+) m platform is beneath it)"
)


def _metres(value: str) -> Fraction:
    if not re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.[0-9]+)?", value) or Fraction(value) <= 0:
        raise ValueError(f"expected a positive height in metres, got {value!r}")
    return Fraction(value)


def camera_placements(alt: str, reach: str) -> dict[str, bool]:
    """Match each mount to both doorway dots and compare exact heights above its surface."""
    limit = _metres(reach)
    intro, *views = _sentences(alt)
    if intro != "four views show two doorway dots each" or len(views) != 4:
        raise ValueError("describe four camera views with two doorway dots each")
    results = {}
    for sentence in views:
        view = _VIEW.fullmatch(sentence)
        if not view:
            raise ValueError(f"expected doorway coverage, mount and surface in {sentence!r}")
        location, both_inside, height, platform = view.groups()
        if location in results:
            raise ValueError(f"duplicate camera location {location!r}")
        clearance = _metres(height) - (_metres(platform) if platform else 0)
        if clearance <= 0:
            raise ValueError(f"the mount at {location!r} must be above its platform")
        results[location] = both_inside is not None and clearance > limit
    return results


_SERVICE_DEVICES = {
    "displaying routes": "route display",
    "showing the time": "clock",
    "sending radio calls": "radio",
    "issuing tickets": "ticket terminal",
    "lighting the office": "lamp",
}
_STRIP = "outlet strip"


def strip_devices(alt: str) -> frozenset[str]:
    """Read a single-source diagram and find the two devices downstream of the strip."""
    panels = set()
    supply = {}
    for sentence in _sentences(alt):
        panel = re.fullmatch(r"the ([a-z]+ panel) feeds (.+)", sentence)
        strip = re.fullmatch(r"the (?:outlet )?strip supplies (?:both )?(.+)", sentence)
        if panel:
            source, loads = panel.groups()
            if source in panels:
                raise ValueError(f"duplicate power panel {source!r}")
            panels.add(source)
        elif strip:
            source, loads = _STRIP, strip[1]
        else:
            raise ValueError(f"expected a panel or outlet strip connection in {sentence!r}")
        targets = loads.split(" and ")
        if len(targets) != 2:
            raise ValueError(f"expected two connections from {source!r}")
        for target in targets:
            if target in ("a shared outlet strip", "the outlet strip") and source != _STRIP:
                device = _STRIP
            elif target.startswith("the ") and target[4:] in _SERVICE_DEVICES.values():
                device = target[4:]
            else:
                raise ValueError(f"unsupported connection from {source!r} to {target!r}")
            if device in supply:
                raise ValueError(f"duplicate power connection to {device!r}")
            supply[device] = source
    if len(panels) != 2 or supply.keys() != {_STRIP, *_SERVICE_DEVICES.values()}:
        raise ValueError("connect two panels, one strip and all five devices exactly once")
    return frozenset(device for device, source in supply.items() if source == _STRIP)


def service_pair(text: str) -> frozenset[str]:
    """Translate both services to device names, in either order."""
    services = text.lower().split(" and ")
    if (
        len(set(services)) != 2
        or len(services) != 2
        or not all(service in _SERVICE_DEVICES for service in services)
    ):
        raise ValueError("expected two distinct dispatch services joined by 'and'")
    return frozenset(_SERVICE_DEVICES[service] for service in services)


# The accessible label can abbreviate the boarding ramp. Both names denote one area.
_AREA_OPTIONS = {
    "ramp": "on the boarding ramp",
    "boarding ramp": "on the boarding ramp",
    "waiting area": "in the waiting area",
    "ticket counter": "at the ticket counter",
    "pier": "at the end of the pier",
}
_DESTINATIONS = {"a live monitor", "a recorder"}
_RETENTION = re.compile(
    r"the recorder keeps video for "
    r"(?:two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|[2-9]|[1-9][0-9]+) days"
)


def live_replay(alt: str) -> dict[str, bool]:
    """Require both feeds from the same area and storage covering all of yesterday."""
    results = {}
    kept = False
    for sentence in _sentences(alt):
        if _RETENTION.fullmatch(sentence):
            if kept:
                raise ValueError("duplicate video retention period")
            kept = True
            continue
        feed = re.fullmatch(r"the (.+) camera feeds (.+)", sentence)
        if not feed or feed[1] not in _AREA_OPTIONS:
            raise ValueError(f"expected a terminal camera feed or retention period in {sentence!r}")
        area = _AREA_OPTIONS[feed[1]]
        if area in results:
            raise ValueError(f"duplicate camera for {area!r}")
        destinations = feed[2].split(" and ")
        feeds = set(destinations)
        if len(feeds) != len(destinations) or not feeds <= _DESTINATIONS:
            raise ValueError(f"expected a live monitor, a recorder or both in {sentence!r}")
        results[area] = feeds == _DESTINATIONS
    if not kept or len(results) != 4:
        raise ValueError("describe four terminal cameras and at least two days of video storage")
    return results
