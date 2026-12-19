"""Figure recipes use the caption and accessible description. SVG agreement needs review."""

from __future__ import annotations

import re
from collections.abc import Iterator

from apcy.verify.helpers import figures
from apcy.verify.items import ParsedItem, inline_text
from apcy.verify.registry import hook

_NAME = r"[A-Z][a-zA-Z]*(?: [A-Z][a-zA-Z]*)*"


def _stem(item: ParsedItem) -> str:
    if not item.stem or any(block.get("type") != "paragraph" for block in item.stem):
        raise ValueError("print the complete question in paragraphs")
    return " ".join(item.stem_text.replace("’", "'").split())


def _description(item: ParsedItem, caption: str) -> str:
    if len(item.stimulus) != 1 or item.stimulus[0].get("type") != "figure":
        raise ValueError("print exactly one figure as the stimulus")
    figure = item.stimulus[0]
    if not re.fullmatch(caption, " ".join(inline_text(figure.get("caption")).split())):
        raise ValueError("expected a figure caption matching the question and diagram")
    alt = figure.get("alt")
    if not isinstance(alt, str) or not alt.strip():
        raise ValueError("give the figure a complete alternative description")
    return alt


def _options(item: ParsedItem) -> Iterator[tuple[str, str]]:
    for option in item.options:
        if len(option.blocks) != 1 or option.blocks[0].get("type") != "paragraph":
            raise ValueError(f"option {option.label}: expected one paragraph")
        yield option.label, " ".join(option.text.lower().split()).removesuffix(".")


def _locations(item: ParsedItem, choices: dict[str, bool]) -> list[bool]:
    """Require one option per illustrated location, including the distractors."""
    flags = []
    seen = {}
    for label, text in _options(item):
        if text not in choices:
            raise ValueError(f"option {label}: expected one illustrated location, got {text!r}")
        if text in seen:
            raise ValueError(f"option {label} repeats location {text!r} from option {seen[text]}")
        seen[text] = label
        flags.append(choices[text])
    return flags


@hook("figures.egress-outage")
def egress_outage(item: ParsedItem) -> list[bool]:
    """Locate an unchecked flow and, for work orders, require an effective placement."""
    stem = _stem(item)
    compact_order = (
        "Each junction uses its solid route unless that link fails. It then uses its dashed "
        "route. Which work order identifies traffic bypassing both internet firewalls during "
        "a single link outage and places a new firewall on a solid line to check it?"
    )
    work_order = (
        "Each junction uses its solid route unless that link fails. It then uses its dashed "
        "route. Which work order identifies traffic that bypasses both internet firewalls "
        "during a single link outage and places a new one on a solid line in its path?"
    )
    place_firewall = stem in (work_order, compact_order)
    if not place_firewall and stem != (
        "Each junction uses its solid route unless that internet link fails. It then uses "
        "its dashed route. The internal firewalls check local traffic and do not apply the "
        "internet restrictions. During tests of one outage at a time, which outbound route "
        "should an administrator record as bypassing the internet firewalls?"
    ):
        raise ValueError("ask about internet filtering during one outage at a time")
    alt = _description(item, rf"{_NAME} · outbound routes to two internet links")
    choices = figures.egress_outages(
        alt, place_firewall=place_firewall, compact=stem == compact_order
    )
    return _locations(item, choices)


@hook("figures.motion-change")
def motion_change(item: ParsedItem) -> list[bool]:
    """Check both parts of each assessment against the two fields."""
    if not re.fullmatch(
        rf"At {_NAME}, the guard wants to detect entry through either studio door "
        r"while limiting nuisance alarms\. Each pass through the field triggers an alert\. "
        r"Hall traffic bypasses the doors\. Which assessment best describes the effect of "
        r"moving the detector as shown\?",
        _stem(item),
    ):
        raise ValueError("specify one alert per pass, separate hall traffic and two doors")
    alt = _description(
        item,
        r"[A-Z][a-z]+ studio\. Dots mark doorways\. Shading shows the motion detector[’']s "
        r"field\. Arrows show routine hall traffic\.",
    )
    result = figures.motion_change(alt)
    flags = []
    seen = {}
    for label, text in _options(item):
        try:
            claim = figures.motion_claim(text)
        except ValueError as error:
            raise ValueError(f"option {label}: {error}") from error
        if claim in seen:
            raise ValueError(f"option {label} repeats the assessment from option {seen[claim]}")
        seen[claim] = label
        flags.append(claim == result)
    return flags


def _guard_assignments(item: ParsedItem, alt: str) -> list[bool]:
    posts = figures.vestibule_posts(alt)
    seen = set()
    flags = []
    for label, text in _options(item):
        fixed = re.fullmatch(r"stand guard at the ([a-z]+) window", text)
        plan = fixed or re.fullmatch(r"patrol between the ([a-z]+) and ([a-z]+) windows", text)
        if not plan:
            raise ValueError(f"option {label}: expected a fixed post or a two-window patrol")
        stops = frozenset(f"at the {name} window" for name in plan.groups())
        if len(stops) != len(plan.groups()) or not stops <= posts.keys():
            raise ValueError(f"option {label}: expected distinct windows shown in the figure")
        if stops in seen:
            raise ValueError(f"option {label} repeats a guard assignment")
        seen.add(stops)
        # With no warning and only seconds to act, a visit during a patrol can miss a scan.
        flags.append(fixed is not None and all(posts[stop] for stop in stops))
    return flags


@hook("figures.vestibule-post")
def vestibule_post(item: ParsedItem) -> list[bool]:
    """Require a view between closed doors and continuous coverage for unannounced entries."""
    stem = _stem(item)
    timed = re.fullmatch(
        rf"At {_NAME}, each badge scan admits one person\. When the outer door shuts, "
        r"a guard has ([1-9][0-9]*) seconds to spot extra entrants and keep the inner door "
        r"locked\. Walking between windows takes at least ([1-9][0-9]*) seconds\. People arrive "
        r"without warning\. Which assignment lets one guard check each opening in time\?",
        stem,
    )
    if timed and int(timed[2]) <= int(timed[1]):
        raise ValueError("the minimum walk must exceed the time available to intervene")
    if timed or re.fullmatch(
        rf"At {_NAME}, each badge scan opens the outer door for one person\. "
        r"When it shuts, a guard has seconds to spot any extra entrants and stop the inner "
        r"door from unlocking\. People arrive from either approach without warning\. Which "
        r"assignment lets one guard check each opening in time\?",
        stem,
    ):
        alt = _description(
            item,
            r"Courier sorting hub\. Arrows show the way in\. Both doors are opaque\. "
            r"Each window shows only the section beside it\.",
        )
        return _guard_assignments(item, alt)
    if not re.fullmatch(
        rf"{_NAME} needs a stationary guard to spot anyone who followed an employee into "
        r"the access control vestibule\. Both doors are opaque\. From which post can the "
        r"guard see inside the vestibule while both doors are closed\?",
        stem,
    ):
        raise ValueError("ask about a stationary guard's view while both opaque doors are shut")
    alt = _description(
        item,
        r"Courier sorting hub\. Arrows show the way in\. The vestibule lies between the "
        r"locked doors\. Each window looks into the section beside it\.",
    )
    return _locations(item, figures.vestibule_posts(alt))


@hook("figures.camera-placement")
def camera_placement(item: ParsedItem) -> list[bool]:
    """Find fixed cameras that see both doors and remain out of reach."""
    question = re.fullmatch(
        rf"{_NAME} needs one camera to capture faces at both (?:[a-z]+ )?lab doors\. "
        r"Each shaded area shows what a fixed camera can see\. A person can reach (\S+) m "
        r"above the surface directly beneath the camera\. Which location best meets the "
        r"coverage requirement while keeping the camera out of reach\?",
        _stem(item),
    )
    if not question:
        raise ValueError("ask for both doors and give the reach above the surface in metres")
    alt = _description(
        item,
        r"Views at face height\. Dots mark doorways\. Each panel gives the mounting height "
        r"above the floor and the surface below the camera\.",
    )
    views = figures.camera_placements(alt, question[1])
    return _locations(item, {f"on the {location}": fits for location, fits in views.items()})


@hook("figures.strip-outage")
def strip_outage(item: ParsedItem) -> list[bool]:
    """Disconnect only the outlet strip and compare complete pairs of services."""
    if not re.fullmatch(
        rf"Someone deliberately disconnects the outlet strip from its panel at {_NAME}\. "
        r"The diagram shows each device's sole power source\. "
        r"Which pair of services becomes unavailable as a result\?",
        _stem(item),
    ):
        raise ValueError("disconnect the outlet strip and ask about loss of sole power sources")
    alt = _description(item, r"Power connections in the (?:[a-z]+ )?dispatch office")
    lost = figures.strip_devices(alt)
    flags = []
    seen = {}
    for label, text in _options(item):
        try:
            devices = figures.service_pair(text)
        except ValueError as error:
            raise ValueError(f"option {label}: {error}") from error
        if devices in seen:
            raise ValueError(f"option {label} repeats the service pair from option {seen[devices]}")
        seen[devices] = label
        flags.append(devices == lost)
    return flags


@hook("figures.live-replay")
def live_replay(item: ParsedItem) -> list[bool]:
    """Identify incidents available yesterday on the live monitor and today for replay."""
    if not re.fullmatch(
        rf"A {_NAME} supervisor watched the live monitor throughout yesterday's shift\. "
        r"Security needs to replay an incident that the supervisor could also have seen live\. "
        r"Where could that incident have taken place\?",
        _stem(item),
    ):
        raise ValueError("ask about both live viewing yesterday and replay of the same incident")
    alt = _description(
        item,
        rf"{_NAME} terminal video feeds yesterday\. Each camera covers one area\. "
        r"Lines show where it sends video\.",
    )
    return _locations(item, figures.live_replay(alt))


@hook("figures.screened-paths")
def screened_paths(item: ParsedItem) -> list[bool]:
    """Public and staff access must coexist without new connections back to staff."""
    question = re.fullmatch(
        rf"({_NAME}) uses a screened subnet for its public site\. Staff can start connections "
        r"to that subnet from the private network\. Hosts on the subnet cannot start connections "
        r"into the private network\. Which segment is the screened subnet\?",
        _stem(item),
    )
    if not question:
        raise ValueError("specify the public site and both directions of private access")
    alt = _description(item, rf"{question[1]} firewall zones\. Host roles are hidden\.")
    intro = (
        "One firewall connects the internet, the private network and four segments. "
        "In left-to-right order, each segment lists whether connections can start from the "
        "internet to the segment, from the private network to the segment and from the segment "
        "to the private network. "
    )
    if not alt.startswith(intro):
        raise ValueError("give the three connection directions in diagram order")
    choices = {}
    for entry in alt.removeprefix(intro).split(". "):
        row = re.fullmatch(r"([A-Z]) lists (Yes|No), (Yes|No), (Yes|No)\.?", entry)
        if not row:
            raise ValueError(f"expected a segment and three Yes/No values, got {entry!r}")
        segment, public, staff, inward = row.groups()
        name = f"segment {segment.lower()}"
        if name in choices:
            raise ValueError(f"duplicate {name} in diagram")
        choices[name] = public == staff == "Yes" and inward == "No"
    if len(choices) != 4 or len(item.options) != 4:
        raise ValueError("give four segments and one option per segment")
    return _locations(item, choices)
