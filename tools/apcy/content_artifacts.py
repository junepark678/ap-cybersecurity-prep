"""Harvest scenario artifacts from rendered text, one category at a time.

Categories: `address` (IPv4 and IPv6, including bracketed URL hosts), `dns` (a dotted DNS name from
a URL authority, an email domain or a bare token), `hostname` (a single-label name), `username`,
`organization` and `file` (a file name). Anything that looks like an address or host but does not
parse is an `invalid` artifact so that it cannot slip through as plain text.
"""

from __future__ import annotations

import ipaddress
import re
from dataclasses import dataclass
from typing import Literal

from apcy.content_text import CODE, LOG, scan_text

IPAddress = ipaddress.IPv4Address | ipaddress.IPv6Address
Kind = Literal["address", "dns", "hostname", "username", "organization", "file", "invalid"]

LABEL = r"[A-Za-z0-9_](?:[A-Za-z0-9_-]*[A-Za-z0-9_])?"
DNS_NAME = re.compile(rf"^{LABEL}(?:\.{LABEL})*$")
URL = re.compile(r"(?<![A-Za-z0-9+.-])[A-Za-z][A-Za-z0-9+.-]*://([^\s/?#\\\"'<>`(),;|{}]*)")
EMAIL = re.compile(
    rf"(?<![\w.%+-])([A-Za-z0-9_][A-Za-z0-9._%+-]*)@(\[[0-9A-Fa-f:.%]+\]|{LABEL}(?:\.{LABEL})*)"
)
IPV4 = re.compile(r"(?<![\w.])(\d{1,3}(?:\.\d{1,3}){3})(?![\w]|\.\w)")
IPV6 = re.compile(
    r"(?<![\w:.])(?=[0-9A-Fa-f:.]*:[0-9A-Fa-f:.]*:)([0-9A-Fa-f:.]+(?:%[0-9A-Za-z._-]+)?)(?![\w:])"
)
BARE_DOMAIN = re.compile(rf"(?<![\w.@%+-])((?:{LABEL}\.)+{LABEL})(?![\w-]|\.\w)")
SYSLOG = re.compile(
    r"^\s*(?:\d{4}-\d\d-\d\d[T ][\d:.]+(?:Z|[+-]\d\d:?\d\d)?|[A-Z][a-z]{2}\s+\d{1,2}\s+[\d:]{8})"
    r"\s+(\S+)\s+[^\s:]+:"
)
HOST_KEY = re.compile(
    r"\b(?:src_host|dst_host|hostname|host|workstation|computer_name)\s*=\s*[\"']?([^\s\"',;]+)",
    re.IGNORECASE,
)
HOST_HEADER = re.compile(r"^\s*host:[ \t]*([^\s:/]+)", re.IGNORECASE | re.MULTILINE)
USER_KEY = re.compile(
    r"\b(?:username|user|login|account)\s*=\s*[\"']?([A-Za-z0-9_][\w.-]*)", re.IGNORECASE
)
USER_AUTH = re.compile(
    r"(?:\b(?:Failed|Accepted)\s+\w+\s+for\s+(?:invalid\s+user\s+)?|\binvalid\s+user\s+"
    r"|\bsession\s+(?:opened|closed)\s+for\s+user\s+)([A-Za-z0-9_][\w.-]*)"
)
ORG_SUFFIX = re.compile(r"\b((?:[A-Z][\w&'-]*\s+){1,3}(?:Inc|Corp|Corporation|LLC|Ltd|GmbH|PLC))\b")


@dataclass(frozen=True)
class Artifact:
    kind: Kind
    key: str  # normalized value: compressed address, lowercase DNS name, casefolded text
    token: str  # the value as written
    address: IPAddress | None = None
    url: bool = False  # the name is the host of a URL


def normalize_dns(name: str) -> str:
    """Lowercase, without trailing dots."""
    return name.strip().rstrip(".").casefold()


def normalize_name(name: str) -> str:
    return " ".join(scan_text(name).casefold().split())


def parse_address(text: str) -> IPAddress | None:
    candidate = text.strip().split("%", 1)[0]
    try:
        return ipaddress.ip_address(candidate)
    except ValueError:
        return None


def _address(text: str, token: str) -> Artifact:
    address = parse_address(text)
    if address is None:
        return Artifact("invalid", text, token)
    return Artifact("address", str(address), token, address)


def _host(name: str, token: str, url: bool = False) -> Artifact | None:
    """A host written as a name: address, dotted DNS name or single-label hostname."""
    name = name.strip().rstrip(".,;:)")
    if not name:
        return None
    if name.startswith("[") and name.endswith("]"):
        return _address(name[1:-1], token)
    if re.fullmatch(r"\d+(?:\.\d+){3}", name):
        return _address(name, token)
    dns = normalize_dns(name)
    if not dns:
        return None
    if "." in dns:
        return Artifact("dns", dns, token, url=url)
    return Artifact("hostname", dns, token, url=url)


def _authority(authority: str) -> list[Artifact]:
    found: list[Artifact] = []
    userinfo, _, host = authority.rpartition("@")
    if userinfo:
        user = userinfo.split(":", 1)[0]
        if user:
            found.append(Artifact("username", normalize_name(user), user))
    if host.startswith("["):
        end = host.find("]")
        host = host[: end + 1] if end != -1 else host
    elif host.count(":") == 1:
        name, _, port = host.partition(":")
        host = name if port.isdigit() or not port else host
    elif host.count(":") > 1:
        host = f"[{host}]"  # an unbracketed IPv6 literal in a URL host
    artifact = _host(host, host, True)
    if artifact is not None:
        found.append(artifact)
    return found


def _mask(text: str, start: int, end: int) -> str:
    return text[:start] + " " * (end - start) + text[end:]


def _ipv6_candidate(text: str) -> tuple[IPAddress | None, str]:
    candidate = text
    while candidate:
        address = parse_address(candidate)
        if address is not None and address.version == 6:
            return address, candidate
        if candidate[-1] not in ".:":
            break
        candidate = candidate[:-1]
    return None, text


def harvest(
    raw: str, ctx: str, extensions: frozenset[str], files: frozenset[str]
) -> list[Artifact]:
    """Every artifact one piece of rendered text mentions, by category."""
    text = scan_text(raw)
    found: list[Artifact] = []
    work = text

    for match in list(URL.finditer(work)):
        found.extend(_authority(match.group(1)))
        work = _mask(work, match.start(), match.end())

    for match in list(EMAIL.finditer(work)):
        found.append(Artifact("username", normalize_name(match.group(1)), match.group(1)))
        host = _host(match.group(2), match.group(2))
        if host is not None:
            found.append(host)
        work = _mask(work, match.start(), match.end())

    for match in list(IPV6.finditer(work)):
        address, candidate = _ipv6_candidate(match.group(1))
        if address is None:
            continue
        found.append(Artifact("address", str(address), candidate, address))
        work = _mask(work, match.start(), match.start() + len(candidate))

    for match in list(IPV4.finditer(work)):
        found.append(_address(match.group(1), match.group(1)))
        work = _mask(work, match.start(), match.end())

    for match in BARE_DOMAIN.finditer(work):
        token = match.group(1)
        name = normalize_dns(token)
        last = name.rsplit(".", 1)[1]
        if len(last) < 2 or not any(char.isalpha() for char in last):
            continue
        if last in extensions or name in files:
            found.append(Artifact("file", name, token))
        else:
            found.append(Artifact("dns", name, token))

    contexts = []
    if ctx == LOG:
        contexts.append(SYSLOG)
    if ctx in (LOG, CODE):
        contexts.append(HOST_HEADER)
    contexts.append(HOST_KEY)
    for pattern in contexts:
        for match in pattern.finditer(text):
            artifact = _host(match.group(1), match.group(1))
            if artifact is not None and artifact.kind in ("hostname", "dns"):
                found.append(artifact)
    for pattern in (USER_KEY, USER_AUTH):
        for match in pattern.finditer(text):
            found.append(Artifact("username", normalize_name(match.group(1)), match.group(1)))
    for match in ORG_SUFFIX.finditer(text):
        found.append(Artifact("organization", normalize_name(match.group(1)), match.group(1)))

    unique: dict[tuple[str, str, bool], Artifact] = {}
    for artifact in found:
        unique.setdefault((artifact.kind, artifact.key, artifact.url), artifact)
    return list(unique.values())
