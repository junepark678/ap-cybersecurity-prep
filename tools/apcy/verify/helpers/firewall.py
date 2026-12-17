"""Ordered firewall rule tables with first-match semantics."""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass

from apcy.verify.helpers.addresses import Address, AddressSpec, parse_address


class FirewallError(ValueError):
    """A rule, a rule table or a packet that cannot be read or evaluated."""


ANY_DIRECTION = "any"
DIRECTIONS = ("inbound", "outbound")
ACTIONS = ("allow", "deny")
PROTOCOLS = ("TCP", "UDP", "ICMP")
WILDCARDS = ("ALL", "ANY", "*")  # every spelling of "all" a rule table may use
MAX_PORT = 65535


def rule_protocol(text: str) -> str:
    """The protocol of a rule: TCP, UDP, ICMP, or ALL (also written ANY or `*`)."""
    word = text.strip().upper()
    if word in WILDCARDS:
        return "ALL"
    if word not in PROTOCOLS:
        raise FirewallError(f"protocol must be TCP, UDP, ICMP or ALL, got {text!r}")
    return word


def packet_protocol(text: str) -> str:
    """The protocol of a packet: one of TCP, UDP or ICMP (a packet is never `ALL`)."""
    word = text.strip().upper()
    if word not in PROTOCOLS:
        raise FirewallError(f"packet protocol must be TCP, UDP or ICMP, got {text!r}")
    return word


@dataclass(frozen=True)
class PortSpec:
    """ALL, one port or an inclusive range."""

    low: int
    high: int
    wildcard: bool = False

    @classmethod
    def parse(cls, text: str) -> PortSpec:
        raw = text.strip()
        if raw.upper() in WILDCARDS:
            return cls(0, MAX_PORT, True)
        match = re.fullmatch(r"(\d+)(?:\s*[-–]\s*(\d+))?", raw)
        if not match:
            raise FirewallError(f"not a port or port range: {text!r}")
        low = int(match[1])
        high = int(match[2]) if match[2] else low
        if low > high or high > MAX_PORT:
            raise FirewallError(f"invalid port range: {text!r}")
        return cls(low, high)

    def contains(self, port: int | None) -> bool:
        """A wildcard matches every packet, even one with no port (ICMP)."""
        if self.wildcard:
            return True
        return port is not None and self.low <= port <= self.high

    def covers(self, other: PortSpec) -> bool:
        if self.wildcard:
            return True
        return not other.wildcard and self.low <= other.low and other.high <= self.high


@dataclass(frozen=True)
class Packet:
    """A packet as the question describes it. `port` is the destination port."""

    direction: str
    protocol: str
    port: int | None
    source: Address
    destination: Address | None = None


def _packet_port(port: int | str | None) -> int | None:
    if port is None:
        return None
    try:
        number = int(port)
    except (TypeError, ValueError):
        raise FirewallError(f"packet port must be a number, got {port!r}") from None
    if not 0 <= number <= MAX_PORT:
        raise FirewallError(f"packet port must be 0-{MAX_PORT}, got {number}")
    return number


def make_packet(
    direction: str,
    protocol: str,
    port: int | str | None,
    source: str,
    destination: str | None = None,
) -> Packet:
    word = direction.strip().lower()
    if word not in DIRECTIONS:
        raise FirewallError(f"direction must be Inbound or Outbound, got {direction!r}")
    number = _packet_port(port)
    return Packet(
        word,
        packet_protocol(protocol),
        number,
        parse_address(source),
        parse_address(destination) if destination else None,
    )


@dataclass(frozen=True)
class Rule:
    number: int
    action: str
    direction: str
    protocol: str
    port: PortSpec
    source: AddressSpec
    destination: AddressSpec

    def matches(self, packet: Packet) -> bool:
        if self.direction != ANY_DIRECTION and self.direction != packet.direction:
            return False
        if self.protocol != "ALL" and self.protocol != packet.protocol:
            return False
        if not self.port.contains(packet.port):
            return False
        if not self.source.contains(packet.source):
            return False
        if self.destination.kind != "all":
            if packet.destination is None:
                raise FirewallError(
                    f"rule {self.number} constrains the destination but the packet gives none"
                )
            if not self.destination.contains(packet.destination):
                return False
        return True

    def covers(self, other: Rule) -> bool:
        """Every packet that `other` matches is also matched by this rule."""
        return (
            (self.direction == ANY_DIRECTION or self.direction == other.direction)
            and (self.protocol == "ALL" or self.protocol == other.protocol)
            and self.port.covers(other.port)
            and self.source.covers(other.source)
            and self.destination.covers(other.destination)
        )


def make_rule(
    number: int | str,
    action: str,
    direction: str,
    protocol: str,
    port: str | int,
    source: str,
    destination: str = "ALL",
) -> Rule:
    verb = action.strip().lower()
    if verb not in ACTIONS:
        raise FirewallError(f"action must be Allow or Deny, got {action!r}")
    way = direction.strip().lower()
    if way in ("all", "any", "both", "*"):
        way = ANY_DIRECTION
    if way not in (*DIRECTIONS, ANY_DIRECTION):
        raise FirewallError(f"direction must be Inbound or Outbound, got {direction!r}")
    return Rule(
        int(number),
        verb,
        way,
        rule_protocol(protocol),
        PortSpec.parse(str(port)),
        AddressSpec.parse(source),
        AddressSpec.parse(destination),
    )


@dataclass(frozen=True)
class Verdict:
    action: str
    rule: Rule | None  # None for the implicit final decision
    implicit: bool

    @property
    def allowed(self) -> bool:
        return self.action == "allow"


def evaluate(rules: Sequence[Rule], packet: Packet, default: str = "deny") -> Verdict:
    """First matching rule wins, in the order given. With no match the implicit `default` applies.

    An explicit final rule (for example Deny, ALL, ALL, ALL) is just a rule that matches
    everything; the implicit decision is reported with `implicit=True` and `rule=None`.
    """
    if default not in ACTIONS:
        raise FirewallError(f"default must be allow or deny, got {default!r}")
    for rule in rules:
        if rule.matches(packet):
            return Verdict(rule.action, rule, False)
    return Verdict(default, None, True)


def shadowed_rules(rules: Sequence[Rule]) -> dict[int, int]:
    """Rules that can never fire: rule number -> number of the first earlier rule that covers it."""
    found: dict[int, int] = {}
    for index, rule in enumerate(rules):
        for earlier in rules[:index]:
            if earlier.covers(rule):
                found[rule.number] = earlier.number
                break
    return found


_COLUMN_ALIASES = {
    "rule": "rule",
    "rule #": "rule",
    "rule number": "rule",
    "#": "rule",
    "no": "rule",
    "no.": "rule",
    "action": "action",
    "direction": "direction",
    "protocol": "protocol",
    "port": "port",
    "source": "source",
    "source address": "source",
    "src": "source",
    "destination": "destination",
    "destination address": "destination",
    "dest": "destination",
    "dst": "destination",
}
_REQUIRED = ("rule", "action", "direction", "protocol", "port", "source")


def column_index(columns: Sequence[str]) -> dict[str, int]:
    """Canonical column name -> position, for the columns of a rule table that are recognised."""
    index: dict[str, int] = {}
    for position, name in enumerate(columns):
        canonical = _COLUMN_ALIASES.get(name.strip().lower())
        if canonical and canonical not in index:
            index[canonical] = position
    return index


def is_rule_header(columns: Sequence[str]) -> bool:
    """Does this header read as a rule table (every required column present)?"""
    return all(name in column_index(columns) for name in _REQUIRED)


def parse_rule_table(columns: Sequence[str], rows: Sequence[Sequence[str]]) -> list[Rule]:
    """Rules from a table with a header row. Column order is free; the names are not.

    Needs rule, action, direction, protocol, port and source columns; destination is optional.
    Rule numbers must strictly increase, so the printed order is unambiguous.
    """
    index = column_index(columns)
    missing = [name for name in _REQUIRED if name not in index]
    if missing:
        raise FirewallError(f"rule table lacks column(s): {', '.join(missing)}")
    rules = []
    for number, row in enumerate(rows, 1):
        if len(row) < len(columns):
            raise FirewallError(
                f"rule table row {number} has {len(row)} cell(s) but the header has {len(columns)}"
            )
        cells = {name: row[position].strip() for name, position in index.items()}
        rules.append(
            make_rule(
                cells["rule"],
                cells["action"],
                cells["direction"],
                cells["protocol"],
                cells["port"],
                cells["source"],
                cells.get("destination", "ALL") or "ALL",
            )
        )
    numbers = [rule.number for rule in rules]
    if numbers != sorted(set(numbers)):
        raise FirewallError(f"rule numbers must strictly increase, got {numbers}")
    return rules


_RULE_LINE = re.compile(
    r"^\s*(\d+)\s+(allow|deny)\s+(inbound|outbound|any|all|both|\*)\s+(\S+)\s+"
    r"(\d+(?:-\d+)?|ALL|ANY|\*)\s+(.+?)\s*$",
    re.IGNORECASE,
)


def parse_rule_lines(text: str) -> list[Rule]:
    """Rules written one per line as `12 Allow Outbound UDP 123 198.51.100.0 - 198.51.100.63`."""
    rules = []
    for line in text.splitlines():
        if not line.strip():
            continue
        match = _RULE_LINE.match(line)
        if not match:
            raise FirewallError(f"not a rule line: {line!r}")
        rules.append(make_rule(*match.groups()))
    numbers = [rule.number for rule in rules]
    if numbers != sorted(set(numbers)):
        raise FirewallError(f"rule numbers must strictly increase, got {numbers}")
    return rules


_PACKET_BODY = (
    r"\b(inbound|outbound)\b\s+([A-Za-z][\w-]*)\s+(?:(?:port\s+)?(\d+)\s+)?from\s+"
    r"(\S+)(?:\s+to\s+(\d\S*|[0-9a-fA-F]*:\S*))?"
)
_PACKET_SEARCH = re.compile(_PACKET_BODY, re.IGNORECASE)
_PACKET_WHOLE = re.compile(rf"\s*{_PACKET_BODY}\.?\s*", re.IGNORECASE)
_TRAILING_PUNCTUATION = ".,;!?)\"'"


def parse_packet(text: str, *, whole: bool = False) -> Packet:
    """A packet written `Inbound TCP port 22 from 198.51.100.7 [to 192.0.2.10]`.

    The port may be left out (ICMP). The words `port` and the destination are optional. An
    address is read exactly: `198.51.100.7x` is an error, never `198.51.100.7`.

    With `whole=True` the text is nothing but the packet (an answer option): a final full stop is
    allowed, any other word or character before or after it is an error. Otherwise the packet is
    found inside prose (a stem), and the text must hold exactly one packet.
    """
    if whole:
        match = _PACKET_WHOLE.fullmatch(text)
        if not match:
            raise FirewallError(f"not a packet description: {text!r}")
    else:
        found = list(_PACKET_SEARCH.finditer(text))
        if not found:
            raise FirewallError(f"not a packet description: {text!r}")
        if len(found) > 1:
            raise FirewallError(f"more than one packet is described in {text!r}; describe one")
        match = found[0]
    direction, protocol, port, source, destination = match.groups()
    return make_packet(
        direction,
        protocol,
        port,
        source.rstrip(_TRAILING_PUNCTUATION),
        destination.rstrip(_TRAILING_PUNCTUATION) if destination else None,
    )
