"""Firewall recipes. Conventions the printed question must follow are in each docstring."""

from __future__ import annotations

import re
from collections.abc import Iterator
from ipaddress import IPv4Address, IPv6Address

from apcy.verify.helpers import firewall as fw
from apcy.verify.helpers.addresses import AddressError
from apcy.verify.items import ParsedItem
from apcy.verify.registry import hook


def rules_of(item: ParsedItem) -> list[fw.Rule]:
    """The rule table printed with the question: the first table whose header reads as rules,
    otherwise the first code block whose every line is a rule line."""
    last_error: Exception | None = None
    for table in item.tables():
        if not fw.is_rule_header(table.columns):
            last_error = fw.FirewallError(
                f"table with columns {list(table.columns)} is not a rule table"
            )
            continue
        # A table that reads as rules but has a bad cell is a defect of the question, not a
        # reason to look for some other table.
        return fw.parse_rule_table(table.columns, table.rows)
    for text in item.code_blocks():
        try:
            return fw.parse_rule_lines(text)
        except fw.FirewallError as error:
            last_error = error
    raise fw.FirewallError(f"no rule table is printed with the question ({last_error})")


def _packet_options(item: ParsedItem, wanted: str) -> list[bool]:
    rules = rules_of(item)
    flags = []
    for option in item.options:
        try:
            packet = fw.parse_packet(option.text, whole=True)
        except (fw.FirewallError, AddressError) as error:
            # An option the hook cannot read could be the answer; it must not pass as False.
            raise fw.FirewallError(
                f"option {option.label} cannot be read as a packet: {error}"
            ) from error
        flags.append(fw.evaluate(rules, packet).action == wanted)
    return flags


_ADDED_DENIAL = " · outbound rules with an added denial"
_AFTER_DENIAL = re.compile(
    r"An administrator inserted rule ([1-9][0-9]*) to block outbound (TCP|UDP) requests "
    r"on port ([1-9][0-9]*) from the cold storage annex\. Source ranges include both "
    r"endpoints\. Which packet can still pass through the firewall\?"
)


def _after_denial(item: ParsedItem, question: re.Match[str] | None) -> list[bool]:
    """Every candidate must meet the new denial and a permit, in either order."""
    if not question or len(item.stem) != 1 or item.stem[0]["type"] != "paragraph":
        raise fw.FirewallError("expected the added rule number and outbound service")
    if len(item.stimulus) != 1 or item.stimulus[0]["type"] != "table":
        raise fw.FirewallError("expected one outbound rule table")
    (table,) = item.tables()
    if (
        not re.fullmatch(r"[A-Z][a-z]+(?: [A-Z][a-z]+)*" + _ADDED_DENIAL, table.caption)
        or table.columns != ("Rule", "Action", "Direction", "Protocol", "Port", "Source")
        or any(len(row) != len(table.columns) for row in table.rows)
    ):
        raise fw.FirewallError("expected a six-column table with an added denial")
    number, protocol, port = question.groups()
    rules = fw.parse_rule_table(table.columns, table.rows)
    for rule in rules:
        if (
            rule.direction != "outbound"
            or rule.protocol != protocol
            or rule.port.low != rule.port.high
            or rule.port.low != int(port)
            or rule.source.kind != "range"
        ):
            raise fw.FirewallError("expected source ranges for the stated outbound service")
    added = next((rule for rule in rules if rule.number == int(number)), None)
    if added is None or added.action != "deny":
        raise fw.FirewallError("the inserted rule must be a printed denial")

    request = re.compile(rf"Outbound {protocol} port {port} from [0-9]+(?:\.[0-9]+){{3}}")
    packets = []
    for option in item.options:
        if (
            len(option.blocks) != 1
            or option.blocks[0]["type"] != "paragraph"
            or not request.fullmatch(option.text)
        ):
            raise fw.FirewallError(f"option {option.label}: expected one outbound request")
        packet = fw.parse_packet(option.text, whole=True)
        if (
            packet in packets
            or not added.matches(packet)
            or not any(rule.action == "allow" and rule.matches(packet) for rule in rules)
        ):
            raise fw.FirewallError(
                f"option {option.label}: expected distinct, overlapping requests"
            )
        packets.append(packet)
    return [fw.evaluate(rules, packet).allowed for packet in packets]


@hook("firewall.packet-allowed")
def packet_allowed(item: ParsedItem) -> list[bool]:
    """Each option describes a packet (`Inbound TCP port 22 from 198.51.100.7`); the rule table is
    printed with the question; the option satisfied is the packet the table lets through. An
    option that does not read as a packet (or names a protocol other than TCP, UDP or ICMP, or a
    port outside 0-65535) is a finding."""
    # Either marker binds the specific question even if the other has been damaged.
    question = _AFTER_DENIAL.fullmatch(item.stem_text)
    if question or any(table.caption.endswith(_ADDED_DENIAL) for table in item.tables()):
        return _after_denial(item, question)
    return _packet_options(item, "allow")


@hook("firewall.packet-denied")
def packet_denied(item: ParsedItem) -> list[bool]:
    """As `packet-allowed`, but the satisfying option is the packet that is blocked, including
    by the implicit final deny."""
    return _packet_options(item, "deny")


_RULE_OPTION = re.compile(r"(?:rule\s+)?(\d+)\.?", re.IGNORECASE)
_NO_RULE_OPTION = re.compile(
    r"(?:no\s+rules?(?:\s+match(?:es)?)?\s*[:;,\u2013\u2014-]?\s*)?implicit(?:ly)?\s+(allow|deny)\.?",
    re.IGNORECASE,
)


def _inclusive_acl(item: ParsedItem) -> list[fw.Rule]:
    (table,) = item.tables()
    if (
        not re.fullmatch(
            r"[A-Z][a-z]+(?: [A-Z][a-z]+)* · network access control list "
            r"\(ranges include both endpoints\)",
            table.caption,
        )
        or table.columns != ("Rule", "Action", "Direction", "Protocol", "Port", "Source")
        or any(len(row) != len(table.columns) for row in table.rows)
    ):
        raise fw.FirewallError("expected an inclusive network ACL with six columns")
    return fw.parse_rule_table(table.columns, table.rows)


def _cuts(low: int, high: int, bounds: list[tuple[int, int]]) -> list[int]:
    """One value from each stretch of [low, high] on which every bound is all in or all out."""
    points = {low}
    for start, end in bounds:
        points.update(x for x in (start, end + 1) if low < x <= high)
    return sorted(points)


def _packet_partitions(rule: fw.Rule, earlier: list[fw.Rule]) -> Iterator[fw.Packet]:
    """One packet from each part of the rule's traffic with identical earlier matches."""
    directions = fw.DIRECTIONS if rule.direction == fw.ANY_DIRECTION else (rule.direction,)
    protocols = fw.PROTOCOLS if rule.protocol == "ALL" else (rule.protocol,)
    sources = _cuts(
        rule.source.low if rule.source.kind != "all" else 0,
        rule.source.high if rule.source.kind != "all" else 2**32 - 1,
        [(other.source.low, other.source.high) for other in earlier if other.source.kind != "all"],
    )
    addresses = [IPv4Address(value) for value in sources]
    if rule.source.kind == "all":
        addresses.append(IPv6Address(0))  # Only an ALL source matches it; IPv6 specs are refused.
    for protocol in protocols:
        ports = (
            [None]
            if protocol == "ICMP"
            else _cuts(
                rule.port.low,
                rule.port.high,
                [(other.port.low, other.port.high) for other in earlier if not other.port.wildcard],
            )
        )
        for direction in directions:
            for port in ports:
                for address in addresses:
                    packet = fw.Packet(direction, protocol, port, address)
                    if rule.matches(packet):
                        yield packet


def _decides_some(rules: list[fw.Rule], index: int) -> bool:
    rule, earlier = rules[index], rules[:index]
    packets = _packet_partitions(rule, earlier)
    return any(fw.evaluate(earlier, packet).implicit for packet in packets)


def _dead_rule(item: ParsedItem, rules: list[fw.Rule]) -> list[bool]:
    """Name the one rule that decides no packet and the rule that wins on all its traffic.
    Each option reads `Rule 6, because rule 4 matches its traffic first.`"""
    if any(rule.source.kind != "all" and rule.source.version != 4 for rule in rules):
        raise fw.FirewallError("expected IPv4 sources")
    if any(rule.protocol == "ICMP" and not rule.port.wildcard for rule in rules):
        raise fw.FirewallError("ICMP-only rules require a wildcard port")
    dead = [rule for index, rule in enumerate(rules) if not _decides_some(rules, index)]
    if len(dead) != 1:
        raise fw.FirewallError("expected exactly one rule that decides no packet")
    (target,) = dead
    position = {rule.number: index for index, rule in enumerate(rules)}
    earlier = rules[: position[target.number]]
    covering = {rule.number for rule in earlier}
    winners = set()
    for packet in _packet_partitions(target, earlier):
        matches = [rule.number for rule in earlier if rule.matches(packet)]
        covering.intersection_update(matches)
        winners.add(matches[0])  # The target is unreachable, so an earlier rule must match.
    if len(covering) != 1:
        raise fw.FirewallError("expected exactly one earlier rule that covers the unused rule")
    if winners != covering:
        raise fw.FirewallError("the covering rule must match every packet first")
    (covering_number,) = covering
    choices = []
    for option in item.options:
        pair = re.fullmatch(
            r"Rule ([1-9][0-9]*), because rule ([1-9][0-9]*) matches its traffic first\.",
            option.text,
        )
        if len(option.blocks) != 1 or option.blocks[0]["type"] != "paragraph" or not pair:
            raise fw.FirewallError(f"option {option.label}: expected an unused and a covering rule")
        claimed, cover = map(int, pair.groups())
        if (
            claimed == cover
            or not {claimed, cover} <= position.keys()
            or (claimed, cover) in choices
        ):
            raise fw.FirewallError(f"option {option.label}: unknown or repeated rule pair")
        choices.append((claimed, cover))
    return [pair == (target.number, covering_number) for pair in choices]


_DEAD_RULE = (
    "Under first-match order, which rule cannot decide the outcome for any packet, "
    "and which earlier rule causes this?"
)


@hook("firewall.overlapping-rules")
def overlapping_rules(item: ParsedItem) -> list[bool]:
    """Report both matching rule numbers in decision order, independent of address specificity.
    With the `_DEAD_RULE` stem, instead name the one rule that no packet reaches and the earlier
    rule that matches all of its traffic first."""
    if len(item.stimulus) != 1 or item.stimulus[0]["type"] != "table":
        raise fw.FirewallError("expected one network ACL")
    if len(item.stem) != 1 or item.stem[0]["type"] != "paragraph":
        raise fw.FirewallError("expected one packet question")
    if item.stem_text == _DEAD_RULE:
        return _dead_rule(item, _inclusive_acl(item))
    question = re.fullmatch(
        r"A firewall receives an (inbound|outbound) (TCP|UDP) packet from ([0-9.]+) "
        r"on destination port ([1-9][0-9]*)\. Which entry identifies the rule that decides "
        r"the outcome and the other rule whose traffic criteria also match this packet\?",
        item.stem_text,
    )
    if not question:
        raise fw.FirewallError("expected one packet and a request for both matching rules")
    direction, protocol, source, port = question.groups()
    packet = fw.make_packet(direction, protocol, port, source)
    rules = _inclusive_acl(item)
    matches = [rule.number for rule in rules if rule.matches(packet)]
    if len(matches) != 2:
        raise fw.FirewallError("expected exactly two matching rules")
    numbers = {rule.number for rule in rules}
    choices = []
    for option in item.options:
        pair = re.fullmatch(
            r"Rule ([1-9][0-9]*) decides\. Rule ([1-9][0-9]*) also matches\.", option.text
        )
        if len(option.blocks) != 1 or option.blocks[0]["type"] != "paragraph" or not pair:
            raise fw.FirewallError(f"option {option.label}: expected two rule claims")
        first, other = map(int, pair.groups())
        if first == other or not {first, other} <= numbers or (first, other) in choices:
            raise fw.FirewallError(f"option {option.label}: unknown or repeated rule pair")
        choices.append((first, other))
    return [pair == tuple(matches) for pair in choices]


@hook("firewall.matching-rule")
def matching_rule(item: ParsedItem) -> list[bool]:
    """The stem describes one packet; each option is exactly `Rule 4` (or just `4`) or `No rule:
    implicit deny` (or `implicit allow`). Anything else, such as trailing words, `None` or a rule
    number with a comment, is a finding. The satisfying option names the first matching rule, or
    says `implicit deny` when no rule matches. The table's implicit decision is deny, so an option
    that says `implicit allow` is a readable wrong answer."""
    packet = fw.parse_packet(item.stem_text)
    verdict = fw.evaluate(rules_of(item), packet)
    expected = verdict.rule.number if verdict.rule else None
    flags = []
    for option in item.options:
        text = option.text.strip()
        named = _RULE_OPTION.fullmatch(text)
        implicit = _NO_RULE_OPTION.fullmatch(text)
        if named:
            flags.append(expected is not None and int(named[1]) == expected)
        elif implicit:
            flags.append(
                expected is None and verdict.implicit and implicit[1].lower() == verdict.action
            )
        else:
            raise fw.FirewallError(
                f"option {option.label} cannot be read as a rule number or `No rule: implicit "
                f"deny`: {text!r}"
            )
    return flags
