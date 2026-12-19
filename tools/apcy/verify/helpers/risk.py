"""Derive missing risk ratings and evaluate the cost and effects of upload controls."""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass

_LEVEL = r"low|moderate|high"
_FREQUENCY = r"rare|uncommon|occasional|common|frequent"
_RATINGS = {"likelihood", "severity", "overall risk"}
_CONTEXT = {"asset", "threat", "weakness", "findings"}
_SEVERITY_RULE = re.compile(rf"interruptions longer than (.+) as ({_LEVEL}) severity")
_LIKELIHOOD_RULE = re.compile(rf"({_FREQUENCY}) events as ({_LEVEL}) likelihood")
_FINDINGS = re.compile(
    rf"(?P<event>[a-z]+)s are (?P<frequency>{_FREQUENCY})\. "
    r"a single (?P=event) could halt [a-z]+ for (?P<duration>.+)\."
)
_COUNTS = "one two three four five six seven eight nine ten eleven twelve".split()
_HOURS = {"hour": (1, 1), "day": (24, 24), "week": (168, 168), "month": (28 * 24, 31 * 24)}


def _clean(text: str) -> str:
    return " ".join(text.lower().split())


def _duration(text: str) -> tuple[int, int]:
    """Bounds in hours. A calendar month has no single length in days."""
    match = re.fullmatch(r"([a-z]+|[1-9][0-9]*) (hour|day|week|month)(s?)", text)
    if not match:
        raise ValueError(f"expected a duration such as 'a week' or '10 days', got {text!r}")
    count, unit, plural = match.groups()
    if count == ("an" if unit == "hour" else "a"):
        n = 1
    elif count in _COUNTS:
        n = _COUNTS.index(count) + 1
    elif count.isdigit():
        n = int(count)
    else:
        raise ValueError(f"invalid duration count in {text!r}")
    if bool(plural) != (n != 1):
        raise ValueError(f"duration count and unit disagree in {text!r}")
    minimum, maximum = _HOURS[unit]
    return n * minimum, n * maximum


def _register(columns: Sequence[str], rows: Sequence[Sequence[str]]) -> dict[str, str]:
    names = [_clean(c) for c in columns]
    if sorted(names) != ["entry", "field"]:
        raise ValueError("the risk register needs columns Field and Entry")
    field_column, entry_column = names.index("field"), names.index("entry")
    entries = {}
    for row in rows:
        if len(row) != 2:
            raise ValueError("each risk register row needs a field and an entry")
        field, entry = _clean(row[field_column]), _clean(row[entry_column])
        if field not in _CONTEXT | _RATINGS or not entry:
            raise ValueError(f"unknown field or empty entry in risk register row {row!r}")
        if field in entries:
            raise ValueError(f"duplicate risk register field {field!r}")
        if field in _RATINGS and not re.fullmatch(_LEVEL, entry):
            raise ValueError(f"expected a low, moderate or high rating for {field}")
        entries[field] = entry
    if missing := (_CONTEXT | {"overall risk"}) - entries.keys():
        raise ValueError(f"missing risk register fields: {', '.join(sorted(missing))}")
    return entries


def missing_ratings(
    stem: str, columns: Sequence[str], rows: Sequence[Sequence[str]]
) -> dict[str, str]:
    """Apply both printed rules to one finding and return only unrecorded ratings."""
    entries = _register(columns, rows)
    prompt = re.fullmatch(
        r"the [a-z]+ rates? (.+)\. which addition completes the risk register\?", _clean(stem)
    )
    if not prompt:
        raise ValueError("print rating rules and ask which addition completes the risk register")
    rules = prompt[1].split(" and ")
    severity = [m for rule in rules if (m := _SEVERITY_RULE.fullmatch(rule))]
    likelihood = [m for rule in rules if (m := _LIKELIHOOD_RULE.fullmatch(rule))]
    if len(rules) != 2 or len(severity) != 1 or len(likelihood) != 1:
        raise ValueError("print one interruption duration rule and one event likelihood rule")
    threshold, severity_level = severity[0].groups()
    frequency, likelihood_level = likelihood[0].groups()
    finding = _FINDINGS.fullmatch(entries["findings"])
    if not finding:
        raise ValueError("Findings must give the frequency and halt duration for the same event")
    if frequency != finding["frequency"]:
        raise ValueError("the likelihood rule does not cover the frequency in Findings")
    shortest_halt, _ = _duration(finding["duration"])
    _, longest_threshold = _duration(threshold)
    if shortest_halt <= longest_threshold:
        raise ValueError("Findings do not establish an interruption longer than the threshold")

    expected = {"severity": severity_level, "likelihood": likelihood_level}
    for field, level in expected.items():
        if field in entries and entries[field] != level:
            raise ValueError(f"recorded {field} contradicts the rules and Findings")
    missing = {field: level for field, level in expected.items() if field not in entries}
    if not missing:
        raise ValueError("the register already contains both ratings")
    return missing


def addition(text: str) -> dict[str, str]:
    """Parse one or two distinct field ratings, including already recorded fields."""
    claims = _clean(text).removesuffix(".").split(" and ")
    ratings = {}
    for claim in claims:
        match = re.fullmatch(rf"({_LEVEL}) (likelihood|severity|overall risk)", claim)
        if not match or len(claims) > 2:
            raise ValueError("expected one or two field ratings such as 'moderate likelihood'")
        level, field = match.groups()
        if field in ratings:
            raise ValueError(f"repeated rating for {field}")
        ratings[field] = level
    return ratings


_DOLLARS = r"\$(?:0|[1-9][0-9]*|[1-9][0-9]{0,2}(?:,[0-9]{3})+)"
_AVOIDANCE = re.compile(
    r"(?:[A-Z][a-zA-Z]* )+must keep online reservations\. "
    rf"It expects to lose ({_DOLLARS}) next year from attacks through its site['’]s "
    r"optional (?:guest )?photo uploads\. The quoted costs cover next year\. "
    r"Which plan best meets the requirement and provides cost-effective risk avoidance\?"
)
_PLAN = re.compile(rf"(.+) for ({_DOLLARS}) plus ({_DOLLARS}) in upkeep\.?")


def _dollars(text: str) -> int:
    return int(text[1:].replace(",", ""))


def expected_loss(stem: str) -> int:
    """Read one loss only when the threat, constraint, objective and cost period agree."""
    match = _AVOIDANCE.fullmatch(" ".join(stem.split()))
    if not match:
        raise ValueError(
            "ask for cost-effective avoidance of photo uploads while keeping online reservations "
            "and state a whole-dollar loss and costs for next year"
        )
    return _dollars(match[1])


@dataclass(frozen=True)
class Plan:
    online_reservations: bool
    uploads: bool
    implementation: int
    upkeep: int

    def qualifies(self, loss: int) -> bool:
        return (
            self.online_reservations
            and not self.uploads
            and self.implementation + self.upkeep < loss
        )


def plan(text: str) -> Plan:
    """Interpret the changed features independently of the two quoted costs."""
    match = _PLAN.fullmatch(_clean(text))
    if not match:
        raise ValueError("expected a plan followed by 'for $amount plus $amount in upkeep'")
    action, implementation, upkeep = match.groups()
    online = True
    if feature := re.fullmatch(r"(remove|disable|keep) the upload feature", action):
        uploads = feature[1] == "keep"
    elif action == "screen incoming photos":
        uploads = True
    elif site := re.fullmatch(r"replace the site with one (lacking|without|with) uploads", action):
        uploads = site[1] == "with"
    elif action == "replace the site with phone reservations":
        online = uploads = False
    else:
        raise ValueError(f"unsupported upload or reservation change {action!r}")
    return Plan(online, uploads, _dollars(implementation), _dollars(upkeep))
