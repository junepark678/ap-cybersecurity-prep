"""Compute policy settings from printed profiles, policy changes and length observations."""

from __future__ import annotations

import re
from collections.abc import Iterator, Sequence
from dataclasses import dataclass

_POSITIVE = r"[1-9][0-9]*"
_WORDS = "one two three four five six seven eight nine ten eleven twelve".split()


def _clean(text: str) -> str:
    return " ".join(text.lower().split())


def _quantity(text: str, unit: str, *, words: bool = False) -> int:
    number, _, noun = text.partition(" ")
    if words and number in _WORDS:
        count = _WORDS.index(number) + 1
    elif re.fullmatch(_POSITIVE, number):
        count = int(number)
    else:
        raise ValueError(f"expected a positive {unit} count, got {text!r}")
    if noun != (unit if count == 1 else unit + "s"):
        raise ValueError(f"expected a {unit} count with matching units, got {text!r}")
    return count


def _rows(
    columns: Sequence[str], rows: Sequence[Sequence[str]], *fields: str
) -> Iterator[tuple[str, ...]]:
    """Read by heading, checking the entire table even when a row does not apply."""
    names = [_clean(column) for column in columns]
    if sorted(names) != sorted(fields):
        raise ValueError(f"expected columns {', '.join(fields)}")
    order = [names.index(field) for field in fields]
    for n, row in enumerate(rows, 1):
        if len(row) != len(fields):
            raise ValueError(f"row {n} must have {len(fields)} cells")
        yield tuple(_clean(row[index]) for index in order)


_ACCOUNT = r"[a-z]+(?:-[a-z]+)*"
_LOCKOUT = re.compile(
    r"(?:a technician is configuring a [a-z]+(?: in the(?: [a-z]+){1,3})?\. its|the) "
    rf"({_ACCOUNT}) accounts require an? ({_POSITIVE})-minute lockout\. "
    r"what value should the technician enter for the account lockout threshold"
    r"(?: in the change record)?\?"
)


def failed_count(text: str) -> int:
    """A threshold is a single positive count of failed sign-ins."""
    if not re.fullmatch(_POSITIVE, text.strip()):
        raise ValueError(f"expected a positive failed sign-in count, got {text!r}")
    return int(text)


def lockout_threshold(stem: str, columns: Sequence[str], rows: Sequence[Sequence[str]]) -> int:
    """Look up a unique profile by both account class and duration in minutes."""
    question = _LOCKOUT.fullmatch(_clean(stem))
    if not question:
        raise ValueError("give one account class and duration and ask for the lockout threshold")
    target = question[1], int(question[2])
    profiles = {}
    for account, duration, failures in _rows(
        columns, rows, "account class", "lockout duration", "failed sign-ins"
    ):
        if not re.fullmatch(_ACCOUNT, account):
            raise ValueError(f"expected one account class, got {account!r}")
        profile = account, _quantity(duration, "minute")
        if profile in profiles:
            raise ValueError(f"duplicate lockout profile for {account}, {duration}")
        profiles[profile] = failed_count(failures)
    if target not in profiles:
        raise ValueError(f"missing lockout profile for {target[0]}, {target[1]} minutes")
    return profiles[target]


@dataclass(frozen=True)
class Configuration:
    minimum: int
    required: frozenset[str]


_SETTINGS = {"minimum length", "required character types", "optional character types"}
_CHANGE = re.compile(
    r"the new policy raises the minimum by (\S+ characters?) and requires at least one "
    r"character from each letter case and at least one (digit|symbol)\. "
    r"(?:staff|[a-z]+s) may still omit (digit|symbol)s\."
)
_CASES = frozenset({"uppercase", "lowercase"})
_TYPES = {
    "both letter cases": _CASES,
    "an uppercase letter": {"uppercase"},
    "a lowercase letter": {"lowercase"},
    "a digit": {"digit"},
    "a symbol": {"symbol"},
}


def new_configuration(
    change: str, columns: Sequence[str], rows: Sequence[Sequence[str]]
) -> Configuration:
    """Apply a length increase and promote one optional type to required."""
    settings = {}
    for name, value in _rows(columns, rows, "setting", "current value"):
        if name not in _SETTINGS or name in settings:
            raise ValueError(f"unknown or duplicate password setting {name!r}")
        settings[name] = value
    if missing := _SETTINGS - settings.keys():
        raise ValueError(f"missing password settings: {', '.join(sorted(missing))}")
    current = _quantity(settings["minimum length"], "character")
    if settings["required character types"] not in (
        "uppercase and lowercase letters",
        "lowercase and uppercase letters",
    ):
        raise ValueError("both letter cases must currently be required")
    if settings["optional character types"] not in ("digits and symbols", "symbols and digits"):
        raise ValueError("digits and symbols must currently be optional")

    rule = _CHANGE.fullmatch(_clean(change))
    if not rule:
        raise ValueError("give the minimum increase, required letter cases and type left optional")
    increase, required, optional = rule.groups()
    if required == optional:
        raise ValueError(f"a {required} cannot be both required and optional")
    return Configuration(
        current + _quantity(increase, "character", words=True), _CASES | {required}
    )


def configuration(text: str) -> Configuration:
    """Read a complete minimum and an unordered list of distinct required types."""
    match = re.fullmatch(
        rf"set a minimum of ({_POSITIVE}) with (.+)", _clean(text).removesuffix(".")
    )
    if not match:
        raise ValueError("expected 'Set a minimum of ... with ...' and required character types")
    leading, _, last = match[2].rpartition(" and ")
    types = leading.removesuffix(",").split(", ") if leading else []
    required = set()
    for name in [*types, last]:
        if name not in _TYPES or required & _TYPES[name]:
            raise ValueError(f"unknown or repeated character type {name!r}")
        required.update(_TYPES[name])
    return Configuration(int(match[1]), frozenset(required))


_BOUNDARY = re.compile(
    r"(?:(?:[A-Z][a-zA-Z]* )+tests a new local password policy\. )?"
    rf"The length check rejects ({_POSITIVE} characters?) as too short "
    rf"and accepts ({_POSITIVE}) and ({_POSITIVE})\. Which change record describes the setting\?"
)


def minimum_length(stem: str) -> int:
    """Only adjacent rejection and acceptance establish the exact minimum."""
    match = _BOUNDARY.fullmatch(" ".join(stem.split()))
    if not match:
        raise ValueError("give one length rejected as too short and two accepted lengths")
    rejected = _quantity(match[1], "character")
    low, high = sorted((int(match[2]), int(match[3])))
    if low == high or low <= rejected:
        raise ValueError("give two distinct accepted lengths above the rejected length")
    if low != rejected + 1:
        raise ValueError("a gap between rejection and acceptance leaves the minimum uncertain")
    return low


def length_record(text: str) -> tuple[str, int]:
    """Read the kind of bound as well as its value, including maximum distractors."""
    match = re.fullmatch(
        rf"the (minimum|maximum) password length is ({_POSITIVE} characters?)\.?", _clean(text)
    )
    if not match:
        raise ValueError("expected a minimum or maximum password length in characters")
    return match[1], _quantity(match[2], "character")


_COMPLIANCE = re.compile(
    r"(?:[A-Z][a-zA-Z]* )+requires each classroom computer to reject new passwords shorter "
    rf"than ({_POSITIVE}) characters\. The front computer accepts a ({_POSITIVE})-character "
    rf"password\. The rear computer accepts a ({_POSITIVE})-character password\. "
    r"Which entry should the technician record for minimum length compliance\?"
)
_STATUS = r"(compliant|noncompliant|undetermined)"


def length_compliance(stem: str) -> tuple[str, str]:
    """A single acceptance can disprove enforcement, but cannot establish it."""
    match = _COMPLIANCE.fullmatch(" ".join(stem.split()))
    if not match or int(match[1]) < 2:
        raise ValueError("give a minimum of two or more characters and one pass per computer")
    minimum, front, rear = map(int, match.groups())

    def status(accepted: int) -> str:
        return "noncompliant" if accepted < minimum else "undetermined"

    return status(front), status(rear)


def compliance_entry(text: str) -> tuple[str, str]:
    """Read both computers' statuses in the technician's entry."""
    match = re.fullmatch(rf"{_STATUS} at the front, {_STATUS} at the rear", _clean(text))
    if not match:
        raise ValueError("give one compliance status each for the front and rear computers")
    return match[1], match[2]
