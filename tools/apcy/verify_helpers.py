"""Pure computations for printed question stimuli."""

import hashlib
import re
import stat
from collections.abc import Iterable
from dataclasses import dataclass
from ipaddress import ip_address, ip_network


def address_matches(address: str, selector: str) -> bool:
    """Match a literal, CIDR prefix, inclusive range, or ALL."""
    candidate = ip_address(address)
    selector = selector.strip()
    if selector.upper() == "ALL":
        return True
    if "/" in selector:
        return candidate in ip_network(selector, strict=False)
    if "-" in selector:
        start, end = (ip_address(part.strip()) for part in selector.split("-", 1))
        if start.version != end.version or start > end:
            raise ValueError(f"invalid address range {selector!r}")
        return candidate.version == start.version and start <= candidate <= end
    return candidate == ip_address(selector)


@dataclass(frozen=True)
class Packet:
    direction: str
    protocol: str
    port: int | None
    source: str
    destination: str


@dataclass(frozen=True)
class Rule:
    action: str
    direction: str
    protocol: str
    port: str
    source: str = "ALL"
    destination: str = "ALL"


def port_matches(port: int | None, selector: str) -> bool:
    if selector.upper() == "ALL":
        return True
    match = re.fullmatch(r"(\d+)(?:\s*-\s*(\d+))?", selector)
    if match is None:
        raise ValueError(f"invalid port selector {selector!r}")
    first = int(match[1])
    last = int(match[2] or match[1])
    if not 0 <= first <= last <= 65535:
        raise ValueError(f"invalid port selector {selector!r}")
    return port is not None and first <= port <= last


def firewall_decision(packet: Packet, rules: Iterable[Rule]) -> str:
    def matches(value: str, selector: str) -> bool:
        return selector.upper() in ("ALL", value.upper())

    if packet.port is not None and not 0 <= packet.port <= 65535:
        raise ValueError(f"invalid packet port {packet.port}")
    # Validate the packet even when the table is empty.
    ip_address(packet.source)
    ip_address(packet.destination)
    for rule in rules:
        action = rule.action.lower()
        if action not in {"allow", "deny"}:
            raise ValueError(f"invalid firewall action {rule.action!r}")
        criteria = (
            matches(packet.direction, rule.direction),
            matches(packet.protocol, rule.protocol),
            port_matches(packet.port, rule.port),
            address_matches(packet.source, rule.source),
            address_matches(packet.destination, rule.destination),
        )
        if all(criteria):
            return action
    return "deny"


_MODE = re.compile(r"[bcdlps-]([r-][w-][xsS-])([r-][w-][xsS-])([r-][w-][xtT-])")
_WHO = {"u": 6, "g": 3, "o": 0}
_BITS = {"r": 4, "w": 2, "x": 1}


def decode_permissions(listing: str) -> dict[str, str]:
    """Return the three displayed triplets from a mode token or a long listing."""
    match = _MODE.fullmatch(listing.partition(" ")[0].split("\t")[0])
    if match is None:
        raise ValueError(f"invalid long-listing mode: {listing!r}")
    return dict(zip(("owner", "group", "others"), match.groups(), strict=True))


def chmod(listing: str, change: str) -> str:
    """Apply explicit-who chmod clauses or a three/four-digit octal mode."""
    triplets = decode_permissions(listing)
    mode = 0
    for index, triplet in enumerate(triplets.values()):
        bits = sum(_BITS.get(char, 0) for char in triplet)
        if triplet[-1] in "st":
            bits |= 1
        if triplet[-1] in "sStT":
            mode |= 1 << (11 - index)
        mode |= bits << (6 - 3 * index)
    if re.fullmatch(r"[0-7]{3,4}", change):
        mode = int(change, 8)
    else:
        for clause in change.split(","):
            match = re.fullmatch(r"([ugoa]+)([+=-])([rwx]*)", clause)
            if match is None:
                raise ValueError(f"invalid chmod clause {clause!r}")
            who, operator, permissions = match.groups()
            targets = _WHO if "a" in who else dict.fromkeys(who)
            for target in targets:
                shift = _WHO[target]
                mask = sum(_BITS[char] for char in set(permissions)) << shift
                if operator == "=":
                    mode &= ~((7 << shift) | (1 << (9 + shift // 3)))
                if operator == "-":
                    mode &= ~mask
                else:
                    mode |= mask
    return listing[0] + stat.filemode(mode)[1:]


_HASHES = frozenset({"md5", "sha1", "sha224", "sha256", "sha384", "sha512"})


def _hash_name(algorithm: str) -> str:
    name = algorithm.lower().replace("-", "")
    if name not in _HASHES:
        raise ValueError(f"unsupported digest algorithm {algorithm!r}")
    return name


def digest_length(algorithm: str) -> int:
    """Return output length in bits."""
    return hashlib.new(_hash_name(algorithm), usedforsecurity=False).digest_size * 8


def digest_hex(algorithm: str, data: bytes) -> str:
    return hashlib.new(_hash_name(algorithm), data, usedforsecurity=False).hexdigest()


def digests_equal(left: str, right: str) -> bool:
    """Compare complete hexadecimal byte strings, preserving leading zeroes."""
    for value in (left, right):
        if len(value) % 2 or not re.fullmatch(r"[0-9a-fA-F]+", value):
            raise ValueError(f"invalid hexadecimal digest {value!r}")
    return bytes.fromhex(left) == bytes.fromhex(right)


def encryption_keys(scheme: str, recipient: str) -> tuple[str, str]:
    """Return encrypt/decrypt key labels for a confidential message."""
    if scheme == "symmetric":
        return "shared key", "shared key"
    if scheme == "asymmetric":
        return f"{recipient}'s public key", f"{recipient}'s private key"
    raise ValueError(f"unknown encryption scheme {scheme!r}")


def keyspace_size(bits: int) -> int:
    if type(bits) is not int or bits < 0:
        raise ValueError("key length must be a nonnegative integer")
    return 1 << bits
