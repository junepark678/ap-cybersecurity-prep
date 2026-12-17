"""Address membership: single addresses, prefixes, ranges and the wildcard ALL."""

from __future__ import annotations

import ipaddress
import re
from dataclasses import dataclass

Address = ipaddress.IPv4Address | ipaddress.IPv6Address

_DASH = re.compile(r"\s*[-–—]\s*")


class AddressError(ValueError):
    """Text that is not an address, prefix or range."""


def parse_address(text: str) -> Address:
    """One IPv4 or IPv6 address. Surrounding whitespace is ignored."""
    try:
        return ipaddress.ip_address(text.strip())
    except ValueError as error:
        raise AddressError(f"not an IP address: {text!r}") from error


@dataclass(frozen=True)
class AddressSpec:
    """A set of addresses that is contiguous: ALL, one address, a prefix or an inclusive range.

    `version` is None only for ALL. A spec of one family never contains an address of the other.
    """

    kind: str  # all | address | prefix | range
    version: int | None
    low: int
    high: int
    text: str

    @classmethod
    def parse(cls, text: str) -> AddressSpec:
        """ALL (any case), `192.0.2.7`, `192.0.2.0/24`, or `192.0.2.0 - 192.0.2.63`.

        A range may be written with a short end (`192.0.2.0 - 63` or `192.0.2.0 - 2.63`): the
        missing leading octets come from the start. Host bits in a prefix are tolerated, so
        `192.0.2.9/24` means 192.0.2.0/24.
        """
        raw = text.strip()
        if not raw:
            raise AddressError("empty address specification")
        if raw.upper() in ("ALL", "ANY", "*"):
            return cls("all", None, 0, 2**128 - 1, "ALL")
        if "/" in raw:
            try:
                network = ipaddress.ip_network(raw, strict=False)
            except ValueError as error:
                raise AddressError(f"not a prefix: {raw!r}") from error
            return cls(
                "prefix",
                network.version,
                int(network.network_address),
                int(network.broadcast_address),
                raw,
            )
        parts = _DASH.split(raw)
        if len(parts) == 1:
            address = parse_address(raw)
            return cls("address", address.version, int(address), int(address), raw)
        if len(parts) != 2:
            raise AddressError(f"not a range: {raw!r}")
        start = parse_address(parts[0])
        end_text = parts[1].strip()
        if start.version == 4 and re.fullmatch(r"\d{1,3}(?:\.\d{1,3}){0,2}", end_text):
            missing = 4 - (end_text.count(".") + 1)
            end_text = ".".join([*str(start).split(".")[:missing], end_text])
        end = parse_address(end_text)
        if end.version != start.version:
            raise AddressError(f"range mixes address families: {raw!r}")
        if int(end) < int(start):
            raise AddressError(f"range ends before it starts: {raw!r}")
        return cls("range", start.version, int(start), int(end), raw)

    def contains(self, address: Address | str) -> bool:
        value = parse_address(address) if isinstance(address, str) else address
        if self.kind == "all":
            return True
        return value.version == self.version and self.low <= int(value) <= self.high

    def covers(self, other: AddressSpec) -> bool:
        """True when every address of `other` is also in this spec."""
        if self.kind == "all":
            return True
        if other.kind == "all" or other.version != self.version:
            return False
        return self.low <= other.low and other.high <= self.high


def in_prefix(address: Address | str, prefix: str) -> bool:
    """Is the address inside the CIDR prefix (network and broadcast addresses included)?"""
    spec = AddressSpec.parse(prefix)
    if spec.kind != "prefix":
        raise AddressError(f"not a prefix: {prefix!r}")
    return spec.contains(address)


def in_range(address: Address | str, low: str, high: str) -> bool:
    """Is the address between `low` and `high`, both ends included?"""
    return AddressSpec.parse(f"{low} - {high}").contains(address)


def in_spec(address: Address | str, spec: str) -> bool:
    """Membership in any specification `AddressSpec.parse` accepts."""
    return AddressSpec.parse(spec).contains(address)
