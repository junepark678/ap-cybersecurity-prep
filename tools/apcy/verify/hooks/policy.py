"""Check proposed settings against the printed policy evidence."""

from __future__ import annotations

import re
from collections.abc import Callable

from apcy.verify.helpers import policy
from apcy.verify.items import ParsedItem, Table, block_text
from apcy.verify.registry import hook


def _stem(item: ParsedItem) -> str:
    if len(item.stem) != 1 or item.stem[0].get("type") != "paragraph":
        raise ValueError("print the complete policy question in one paragraph")
    return " ".join(item.stem_text.split())


def _table(item: ParsedItem, caption: str, *, change: bool = False) -> Table:
    expected = ["table", "paragraph"] if change else ["table"]
    if [block.get("type") for block in item.stimulus] != expected:
        raise ValueError(f"expected one {' followed by one '.join(expected)} as the stimulus")
    table = Table.from_block(item.stimulus[0])
    if table.caption and not re.fullmatch(
        rf"(?:[A-Z][a-zA-Z]* )*{caption}", " ".join(table.caption.split())
    ):
        raise ValueError(f"expected a table caption ending in {caption!r}")
    return table


def _matches[T](item: ParsedItem, parse: Callable[[str], T], expected: T) -> list[bool]:
    flags = []
    for option in item.options:
        if len(option.blocks) != 1 or option.blocks[0].get("type") != "paragraph":
            raise ValueError(f"option {option.label} must be one paragraph")
        try:
            flags.append(parse(option.text) == expected)
        except ValueError as error:
            raise ValueError(f"option {option.label}: {error}") from error
    return flags


@hook("policy.lockout-threshold")
def lockout_threshold(item: ParsedItem) -> list[bool]:
    """Select the failed sign-in count at the requested class and duration."""
    table = _table(item, "lockout profiles")
    threshold = policy.lockout_threshold(_stem(item), table.columns, table.rows)
    return _matches(item, policy.failed_count, threshold)


@hook("policy.password-configuration")
def password_configuration(item: ParsedItem) -> list[bool]:
    """Match the new minimum and the exact set of required character types."""
    table = _table(item, "local password settings", change=True)
    if _stem(item) != (
        "Which configuration best implements the new policy without rejecting passwords it permits?"
    ):
        raise ValueError("ask for the new policy without rejecting passwords it permits")
    expected = policy.new_configuration(block_text(item.stimulus[1]), table.columns, table.rows)
    return _matches(item, policy.configuration, expected)


@hook("policy.minimum-length")
def minimum_length(item: ParsedItem) -> list[bool]:
    """A rejection as too short and the next length passing establish only a minimum."""
    if item.stimulus:
        raise ValueError("print the length observations in the stem alone")
    return _matches(item, policy.length_record, ("minimum", policy.minimum_length(_stem(item))))


@hook("policy.length-compliance")
def length_compliance(item: ParsedItem) -> list[bool]:
    """Compare each acceptance with the policy, keeping untested boundaries open."""
    if item.stimulus:
        raise ValueError("print the policy and both test results in the stem alone")
    return _matches(item, policy.compliance_entry, policy.length_compliance(_stem(item)))
