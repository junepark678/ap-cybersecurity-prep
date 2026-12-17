"""Registered question predicates. Each hook sees only student-facing blocks."""

import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from apcy.verify_helpers import (
    Packet,
    Rule,
    address_matches,
    chmod,
    digest_hex,
    digests_equal,
    encryption_keys,
    firewall_decision,
)
from apcy.verify_logs import count_matching, parse_logs

Blocks = Sequence[dict[str, Any]]


@dataclass(frozen=True)
class PrintedItem:
    stem: Blocks
    stimulus: Blocks
    options: tuple[Blocks, ...]


Hook = Callable[[PrintedItem], Sequence[bool]]


def _block(blocks: Blocks, kind: str) -> dict[str, Any]:
    matches = [block for block in blocks if block["type"] == kind]
    if len(matches) != 1:
        raise ValueError(f"expected exactly one {kind} block")
    return matches[0]


def _text(blocks: Blocks) -> str:
    text = _block(blocks, "paragraph")["text"]
    if not isinstance(text, str):
        raise ValueError("expected a plain-text paragraph")
    return text


def _stem(item: PrintedItem, pattern: str) -> tuple[str, ...]:
    match = re.fullmatch(pattern, _text(item.stem))
    if match is None:
        raise ValueError("stem does not match the hook's question format")
    return match.groups()


def firewall_packet(item: PrintedItem) -> list[bool]:
    direction, protocol, port, source, destination = _stem(
        item, r"What happens to an (\w+) (\w+) packet on port (\d+) from (\S+) to (\S+)\?"
    )
    table = _block(item.stimulus, "table")
    if table["columns"] != ["Action", "Direction", "Protocol", "Port", "Source", "Destination"]:
        raise ValueError("unexpected firewall table columns")
    result = firewall_decision(
        Packet(direction, protocol, int(port), source, destination),
        (Rule(*row) for row in table["rows"]),
    )
    return [_text(option).lower() == result for option in item.options]


def permission_change(item: PrintedItem) -> list[bool]:
    (change,) = _stem(item, r"What is the mode after chmod (\S+)\?")
    listing = _block(item.stimulus, "code")["text"]
    result = chmod(listing, change)
    return [_text(option) == result for option in item.options]


def hash_input(item: PrintedItem) -> list[bool]:
    (algorithm,) = _stem(item, r"What is the (\S+) digest of the exact UTF-8 text shown\?")
    data = _block(item.stimulus, "code")["text"].encode("utf-8")
    result = digest_hex(algorithm, data)
    return [digests_equal(result, _text(option)) for option in item.options]


def address_member(item: PrintedItem) -> list[bool]:
    (selector,) = _stem(item, r"Which address belongs to (.+)\?")
    return [address_matches(_text(option), selector) for option in item.options]


def web_count(item: PrintedItem) -> list[bool]:
    status, start, end = _stem(
        item, r"How many HTTP (\d{3}) responses occurred from (\S+) through (\S+) inclusive\?"
    )
    log = _block(item.stimulus, "log")
    rows = parse_logs("web_log_compact", (row["text"] for row in log["rows"]))
    # Quoted request ends immediately before the status in this log grammar.
    result = count_matching(
        rows, rf'" {status} (?:\d+|-)$', datetime.fromisoformat(start), datetime.fromisoformat(end)
    )
    return [int(_text(option)) == result for option in item.options]


def message_keys(item: PrintedItem) -> list[bool]:
    scheme, recipient = _stem(
        item,
        r"For a confidential (symmetric|asymmetric) message to (\w+), which keys are "
        r"used in encrypt, decrypt order\?",
    )
    encrypt, decrypt = encryption_keys(scheme, recipient)
    return [_text(option) == f"{encrypt}; {decrypt}" for option in item.options]


def fixture_log_line(item: PrintedItem) -> list[bool]:
    (search,) = _stem(item, r'Which log row contains the text "([^"]+)"\?')
    log = _block(item.stimulus, "log")
    matches = {row["n"] for row in log["rows"] if search in row["text"]}
    return [int(_text(option)) in matches for option in item.options]


HOOKS: dict[str, Hook] = {
    "firewall.packet": firewall_packet,
    "permissions.chmod": permission_change,
    "hashes.digest": hash_input,
    "addresses.member": address_member,
    "logs.web-count": web_count,
    "keys.message": message_keys,
    "fixture.log-line": fixture_log_line,
}
