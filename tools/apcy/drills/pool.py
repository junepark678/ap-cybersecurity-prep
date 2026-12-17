"""The fictional names and addresses a drill may print.

Every person, account, host, organization and address block here is reserved for the `study`
namespace in `registry/scenarios.yaml` (a test holds the default pool to that). The other words
(groups, file names, card numbers, search words) are not registry categories; they are plain
library vocabulary chosen so that no other namespace owns them. Drills draw only from a pool, so a
different pool (a test passes a larger reserved one) changes every name in the output at once.
"""

from __future__ import annotations

import ipaddress
import random
from dataclasses import dataclass

Network = ipaddress.IPv4Network


@dataclass(frozen=True)
class Pool:
    accounts: tuple[str, ...] = ("mvale",)
    people: tuple[str, ...] = ("Mira Vale",)
    organizations: tuple[str, ...] = ("Pinecross Library",)
    hosts: tuple[str, ...] = ("desk-01",)
    blocks: tuple[str, ...] = ("10.42.0.0/16",)
    groups: tuple[str, ...] = (
        "editors",
        "staff",
        "catalog",
        "circulation",
        "volunteers",
        "archivists",
        "tutors",
        "readers",
    )
    files: tuple[str, ...] = (
        "cuecard",
        "shelfmark",
        "holds.csv",
        "renewals.csv",
        "returns.log",
        "hours.txt",
        "notices.txt",
        "reading-list.txt",
        "overdue-report",
        "label-printer",
        "fines.csv",
        "intake-notes.txt",
    )
    programs: tuple[str, ...] = ("overdue-report", "label-printer", "renew-holds", "count-seats")

    def networks(self) -> list[Network]:
        found = []
        for text in self.blocks:
            network = ipaddress.ip_network(text)
            if not isinstance(network, Network):
                raise ValueError(f"drills use IPv4 blocks only, got {text}")
            found.append(network)
        return found


DEFAULT = Pool()


def first_name(person: str) -> str:
    return person.split()[0]


def short_org(organization: str) -> str:
    """`Pinecross Library` is called `the library` after its first mention."""
    return organization.split()[-1].lower()


def subnet(rng: random.Random, block: Network, prefix: int) -> Network:
    """A random subnet of `block` with the given prefix length (the block itself if larger)."""
    if prefix <= block.prefixlen:
        return block
    count = 2 ** (prefix - block.prefixlen)
    index = rng.randrange(1, count) if count > 2 else rng.randrange(count)
    size = 2 ** (32 - prefix)
    return ipaddress.ip_network(f"{block.network_address + index * size}/{prefix}")


def host_in(rng: random.Random, network: Network) -> ipaddress.IPv4Address:
    """A host address of `network`, never its first or last address."""
    if network.num_addresses <= 2:
        return network.network_address
    return network.network_address + rng.randrange(1, network.num_addresses - 1)
