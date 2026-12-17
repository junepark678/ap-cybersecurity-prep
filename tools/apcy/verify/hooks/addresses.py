"""Address-membership recipes."""

from __future__ import annotations

import re

from apcy.verify.helpers import addresses as addr
from apcy.verify.items import ParsedItem
from apcy.verify.registry import hook

_ADDRESS = re.compile(r"(?<![\w.])(?:\d{1,3}\.){3}\d{1,3}(?![\w]|\.\d)")


def _spec(item: ParsedItem) -> addr.AddressSpec:
    runs = item.stem_code_runs()
    if not runs:
        raise addr.AddressError(
            "the prefix or range must be written as an inline code run in the stem"
        )
    return addr.AddressSpec.parse(runs[0])


def _flags(item: ParsedItem, inside: bool) -> list[bool]:
    spec = _spec(item)
    flags = []
    for option in item.options:
        found = _ADDRESS.findall(option.text)
        if len(found) != 1:
            raise addr.AddressError(
                f"option {option.label} must hold exactly one IPv4 address, found "
                f"{len(found)}: {option.text!r}"
            )
        try:
            member = spec.contains(found[0])
        except addr.AddressError as error:  # 203.0.113.032, 999.1.1.1: not an address
            raise addr.AddressError(f"option {option.label}: {error}") from error
        flags.append(member == inside)
    return flags


@hook("addresses.in-network")
def in_network(item: ParsedItem) -> list[bool]:
    """The stem writes one prefix (`198.51.100.0/24`) or range (`198.51.100.0 - 198.51.100.63`)
    as its first inline code run; each option holds exactly one IPv4 address. The option
    satisfied is the address inside it. An option that is not an address (`three`, `999.1.1.1`,
    `203.0.113.032` with a leading zero) is a finding."""
    return _flags(item, True)


@hook("addresses.outside-network")
def outside_network(item: ParsedItem) -> list[bool]:
    """As `in-network`, but the satisfying option is the address outside the prefix or range."""
    return _flags(item, False)
