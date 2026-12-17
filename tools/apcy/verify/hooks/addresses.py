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
        found = _ADDRESS.search(option.text)
        try:
            member = found is not None and spec.contains(found.group(0))
        except addr.AddressError:  # an option that is not a real address is never the answer
            flags.append(False)
            continue
        flags.append(found is not None and member == inside)
    return flags


@hook("addresses.in-network")
def in_network(item: ParsedItem) -> list[bool]:
    """The stem writes one prefix (`198.51.100.0/24`) or range (`198.51.100.0 - 198.51.100.63`)
    as its first inline code run; each option holds one IPv4 address. The option satisfied is the
    address inside it."""
    return _flags(item, True)


@hook("addresses.outside-network")
def outside_network(item: ParsedItem) -> list[bool]:
    """As `in-network`, but the satisfying option is the address outside the prefix or range."""
    return _flags(item, False)
