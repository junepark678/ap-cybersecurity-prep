"""Firewall recipes. Conventions the printed question must follow are in each docstring."""

from __future__ import annotations

import re

from apcy.verify.helpers import firewall as fw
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
            packet = fw.parse_packet(option.text)
        except fw.FirewallError as error:
            # An option the hook cannot read could be the answer; it must not pass as False.
            raise fw.FirewallError(
                f"option {option.label} cannot be read as a packet: {error}"
            ) from error
        flags.append(fw.evaluate(rules, packet).action == wanted)
    return flags


@hook("firewall.packet-allowed")
def packet_allowed(item: ParsedItem) -> list[bool]:
    """Each option describes a packet (`Inbound TCP port 22 from 198.51.100.7`); the rule table is
    printed with the question; the option satisfied is the packet the table lets through. An
    option that does not read as a packet (or names a protocol other than TCP, UDP or ICMP, or a
    port outside 0-65535) is a finding."""
    return _packet_options(item, "allow")


@hook("firewall.packet-denied")
def packet_denied(item: ParsedItem) -> list[bool]:
    """As `packet-allowed`, but the satisfying option is the packet that is blocked, including
    by the implicit final deny."""
    return _packet_options(item, "deny")


@hook("firewall.matching-rule")
def matching_rule(item: ParsedItem) -> list[bool]:
    """The stem describes one packet; each option names a rule (`Rule 4` or just `4`) or says
    that no rule matches (`No rule: implicit deny`). The satisfying option names the first
    matching rule."""
    packet = fw.parse_packet(item.stem_text)
    verdict = fw.evaluate(rules_of(item), packet)
    expected = verdict.rule.number if verdict.rule else None
    flags = []
    for option in item.options:
        text = option.text.strip()
        named = re.fullmatch(r"(?i)(?:rule\s+)?(\d+)\b.*", text)
        if named:
            flags.append(expected is not None and int(named[1]) == expected)
        elif re.search(r"(?i)\bimplicit\b|\bno rule\b|\bnone\b", text):
            flags.append(expected is None)
        else:
            raise fw.FirewallError(
                f"option {option.label} cannot be read as a rule number or `No rule: implicit "
                f"deny`: {text!r}"
            )
    return flags
