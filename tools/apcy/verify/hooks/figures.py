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
    """Distinguish a backup that bypasses an internet firewall from one that still crosses it."""
    if _stem(item) != (
        "Each junction uses its solid route unless that internet link fails. It then uses "
        "its dashed route. The internal firewalls check local traffic and do not apply the "
        "internet restrictions. During tests of one outage at a time, which outbound route "
        "should an administrator record as bypassing the internet firewalls?"
    ):
        raise ValueError("ask about internet filtering during one outage at a time")
    alt = _description(item, rf"{_NAME} · outbound routes to two internet links")
    return _locations(item, figures.egress_outages(alt))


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
