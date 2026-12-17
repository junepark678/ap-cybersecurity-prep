"""Harvest scenario artifacts from rendered text, one category at a time.

Categories: `address` (IPv4 and IPv6, including bracketed URL hosts and packet-style `.port`
suffixes), `network` (an address with a prefix length or netmask), `dns` (a dotted DNS name from a
URL authority, an email domain or a bare token), `hostname` (a single-label name), `username`,
`organization` and `file` (a file name). Anything that looks like an address or host but does not
parse is an `invalid` artifact so that it cannot slip through as plain text.

The harvest reads text the way the writer meant it, one construct at a time, and masks what it has
read so that no later pass reads it twice: URLs (authority only, following the WHATWG rule that
userinfo ends at the last `@`), emails, `key=value` pairs, syslog and `Host:` lines, IPv6 and IPv4
literals, then bare dotted names. A bare dotted name is read in its context: a field name, a module
path or a call is code and not a host; a name whose last label cannot be a top-level domain
(`802.1X`, `sha256`) is not a host; a name is a file name only where the text puts a file (a file
verb or a path before it, a file column), or where its extension cannot be a top-level domain.
"""

from __future__ import annotations

import ipaddress
import re
from dataclasses import dataclass, field
from typing import Literal
from urllib.parse import unquote_to_bytes

from apcy.content_text import CODE, HEADER, LOG, scan_text

IPAddress = ipaddress.IPv4Address | ipaddress.IPv6Address
IPNetwork = ipaddress.IPv4Network | ipaddress.IPv6Network
Kind = Literal[
    "address", "network", "dns", "hostname", "username", "organization", "file", "invalid"
]

LABEL = r"[A-Za-z0-9_](?:[A-Za-z0-9_-]*[A-Za-z0-9_])?"
DNS_NAME = re.compile(rf"^{LABEL}(?:\.{LABEL})*$")
TLD = re.compile(r"[a-z]{2,63}|xn--[a-z0-9-]*[a-z0-9]")  # a top-level domain is letters only
URL = re.compile(r"(?<![A-Za-z0-9+.-])[A-Za-z][A-Za-z0-9+.-]*://([^\s/?#\\\"'<>`]*)")
EMAIL = re.compile(
    rf"(?<![\w.%+-])([A-Za-z0-9_][A-Za-z0-9._%+-]*)@(\[[0-9A-Fa-f:.%]+\]|{LABEL}(?:\.{LABEL})*)"
)
ESCAPE = r"%[0-9A-Fa-f]{2}"
# A host name as written: letters, digits, `_`, `.`, `-` and percent escapes (`local.test%2eevil.co`
# is `local.test.evil.co`), starting and ending with a letter, a digit, `_` or an escape.
HOST_NAME = re.compile(
    rf"(?:[A-Za-z0-9_]|{ESCAPE})(?:(?:[A-Za-z0-9_.-]|{ESCAPE})*(?:[A-Za-z0-9_]|{ESCAPE}))?"
)
HOST_JUNK = re.compile(r"[A-Za-z0-9_.%-]*")  # what a URL host with a broken escape runs on to
PORT = re.compile(r":\d*")
# A prefix length or netmask after an IPv4 literal: `192.0.2.0/23`, `192.0.2.0/255.255.254.0`.
NET_SUFFIX = re.compile(r"/(\d{1,3}(?:\.\d{1,3}){0,3})(?![\w-]|\.\w)")
PORT_SUFFIX = re.compile(r":\d{1,5}(?![\w-]|\.\w)")  # `bank.sh:443`
IPV4_TEXT = re.compile(r"(\d{1,3}(?:\.\d{1,3}){3})(?:\.(\d{1,5}))?")
IPV4 = re.compile(
    r"(?<![\w.])(\d{1,3}(?:\.\d{1,3}){3})"
    r"(?:/(\d{1,3}(?:\.\d{1,3}){0,3})|\.(\d{1,5}))?(?![\w]|\.\w)"
)
V6_TOKEN = re.compile(r"(?<![\w:.])[\w:][\w:.%/-]*")
V6_RUN = re.compile(r"[0-9A-Fa-f:.]+(?:%[\w.-]+)?(?:/\d{1,3})?")
V6_LABEL = re.compile(r"[A-Za-z_][\w-]*(?:\.[A-Za-z_][\w-]*)*")
HEX = frozenset("0123456789abcdefABCDEF")
BARE_DOMAIN = re.compile(rf"(?<![\w.%+-])((?:{LABEL}\.)+{LABEL})(?![\w-]|\.\w)")
LOCALHOST = re.compile(r"(?<![\w.@-])localhost(?![\w-]|\.\w)", re.IGNORECASE)

TIMESTAMP = re.compile(
    r"^[ \t]*(?:\d{4}-\d\d-\d\d[T ][\d:.,]+(?:Z|[+-]\d\d:?\d\d)?|[A-Z][a-z]{2}[ \t]+\d{1,2}[ \t]+"
    r"[\d:]{8})(?=[ \t])"
)
LEVELS = frozenset(
    "info debug warn warning error err fatal critical crit notice alert emerg trace severe verbose"
    .split()
)  # fmt: skip
HOST_KEY = re.compile(
    r"(?<![\w-])(?:src_host|dst_host|hostname|host|workstation|computer_name)\s*=\s*[\"']?"
    r"([^\s\"'`,;]+)",
    re.IGNORECASE,
)
HOST_HEADER = re.compile(r"^[ \t]*host:[ \t]*(\S+)", re.IGNORECASE | re.MULTILINE)
NAME = r"[A-Za-z0-9_](?:[\w.-]*[A-Za-z0-9_])?"
USER_KEY = re.compile(
    rf"(?<![\w-])(?:username|user_name|user|login|account|usr)\s*=\s*[\"']?({NAME})(?![\w(])",
    re.IGNORECASE,
)
SSH_METHOD = (
    r"(?:password|publickey|keyboard-interactive(?:/pam)?|none|hostbased|gssapi-with-mic"
    r"|gssapi-keyex)"
)
# sshd names the peer by address or dotted host, so "invalid user input from the keyboard" is prose.
FROM_ADDRESS = (
    r"\s+from\s+(?:\d{1,3}(?:\.\d{1,3}){3}\b|\[|[0-9A-Fa-f]*:[0-9A-Fa-f:.]*:|[\w-]+(?:\.[\w-]+)+)"
)
USER_AUTH = (
    re.compile(
        rf"\b(?:Failed|Accepted)\s+{SSH_METHOD}\s+for\s+(?:invalid\s+user\s+)?({NAME})(?={FROM_ADDRESS})"
    ),
    re.compile(
        rf"\b(?:[Ii]nvalid|[Aa]uthenticating)\s+user\s+({NAME})"
        rf"(?={FROM_ADDRESS}|\s+(?:\d{{1,3}}\.){{3}}\d{{1,3}}\b|\s+\[?[\da-fA-F]*:[\da-fA-F:.]*:)"
    ),
    re.compile(
        rf"\bsession\s+(?:opened|closed)\s+for\s+user\s+({NAME})(?=\s*\(uid=|\s+by\s|[ \t]*$)",
        re.MULTILINE,
    ),
)
# The legal form closes the name, so no name word is one (`Harbor Point Inc and Lakeview Inc` is two
# organizations). Capitals are accepted for the forms that are not also a course acronym; `PLC` is a
# programmable logic controller.
ORG_FORM = r"(?:Inc|INC|Corp|CORP|Corporation|CORPORATION|LLC|LLP|Ltd|LTD|GmbH|GMBH|Plc|plc)\b"
ORG_WORD = rf"(?!AND\b|{ORG_FORM})[A-Z][\w&'’-]*"
ORG_JOIN = r"(?:of|and|AND|for|the|&)"
ORG = re.compile(
    rf"(?<![\w&'’-])((?:{ORG_WORD}(?:\s+|\s+{ORG_JOIN}\s+)){{0,7}}{ORG_WORD}),?"
    rf"\s+{ORG_FORM}\.?"
)
ORG_FILLER = frozenset("the a an this that these those our your their its my".split())

# File context. A word before a dotted name that says "this is a file", the words that may sit
# between it and the name, and the nouns that follow a file name.
FILE_CUES = frozenset(
    """
    open opens opened opening read reads reading download downloads downloaded downloading upload
    uploads uploaded attach attached attaches attaching save saves saved export exports exported
    copy copies copied edit edits edited run runs ran running execute executes executed extract
    extracts extracted unzip unpack decompress compress decrypt decrypts decrypted encrypt encrypted
    load loads loaded parse parsed source sourced append appended delete deleted remove removed
    rename renamed move moved
    file files filename filenames attachment attachments script scripts document documents archive
    archives folder directory path
    cat less more head tail nano vi vim emacs rm cp mv ls touch chmod chown tar zip gzip gunzip
    bzip2 xz bash sh zsh python python3 perl ruby node php type del ren notepad strings stat wc
    md5sum sha1sum sha256sum shasum diff hexdump xxd tee
    > >> < -f -o --file --output --input --config
    """.split()
)
FILE_GLUE = frozenset(
    "the a an this that these those your our their its my and or nor not both either named "
    "called".split()
)
FILE_NOUNS_AFTER = re.compile(
    r"\s+(?:file|script|archive|attachment|document|binary|bundle|package)\b", re.IGNORECASE
)
LS_LINE = re.compile(r"[ \t]*[-dlcbps][-rwxsStT]{9}[ \t.+@]")
WORD_PUNCT = ",;:()[]{}\"'`"
# A dotted field name ends in a word that is no top-level domain (`src.ip`, `source.address`), and
# its value is an address right after the colon. `bank.sh:443` and `evil.com:192.0.2.7` are hosts.
FIELD_TAILS = frozenset(
    "ip ipv4 ipv6 addr address src dst source destination client server peer remote gateway "
    "subnet cidr mask nexthop resolver".split()
)  # fmt: skip
FIELD_VALUE = re.compile(r":[ \t]*(?:\d{1,3}(?:\.\d{1,3}){3}(?![\w-])|\[|[0-9A-Fa-f]{0,4}:)")
FIELD_OPERATOR = re.compile(r"\s*(?:==?|!=|<=|>=|:=|=~|~=)")
CODE_OPERATOR = re.compile(r"\s+(?:contains|matches|eq|ne|in)\b")


@dataclass(frozen=True)
class Artifact:
    kind: Kind
    key: str  # normalized value: compressed address, lowercase DNS name, casefolded text
    token: str  # the value as written
    address: IPAddress | None = None
    url: bool = False  # the name is the host of a URL
    network: IPNetwork | None = None


@dataclass(frozen=True)
class Lexicon:
    """The word lists the harvest needs."""

    extensions: frozenset[str] = field(default_factory=frozenset)  # file extensions
    domain_extensions: frozenset[str] = field(default_factory=frozenset)  # also real TLDs
    files: frozenset[str] = field(default_factory=frozenset)  # registered file names


def normalize_dns(name: str) -> str:
    """Lowercase, without trailing dots."""
    return name.strip().rstrip(".").casefold()


def normalize_name(name: str) -> str:
    return " ".join(scan_text(name).casefold().split())


def normalize_org(name: str) -> str:
    """An organization name without the punctuation of its legal form: `Lakeview, Inc.` is
    `lakeview inc`."""
    text = scan_text(name).casefold().replace(",", " ").replace(".", "")
    return " ".join(text.split())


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


def _network(text: str, token: str) -> Artifact:
    try:
        network = ipaddress.ip_network(text.split("%", 1)[0], strict=False)
    except ValueError:
        return Artifact("invalid", token, token)
    return Artifact("network", str(network), token, network=network)


def _quad(address: str, port: str | None, token: str) -> Artifact:
    """A dotted quad with the packet-style `.port` some tools append (`8.8.8.8.53`)."""
    if port is not None and int(port) > 65535:
        return Artifact("invalid", token, token)
    return _address(address, token)


# -- IPv6 ------------------------------------------------------------------------------------


def _v6_address(text: str) -> ipaddress.IPv6Address | None:
    address = parse_address(text)
    if isinstance(address, ipaddress.IPv6Address) and ":" in text:
        return address
    return None


def _v6_reading(text: str) -> tuple[Artifact, int] | None:
    """The longest IPv6 address, network or address with `.port` that text starts with."""
    run = V6_RUN.match(text)
    if run is None:
        return None
    found = run.group(0)
    body, slash, length = found.partition("/")
    if slash:
        host = body.split("%", 1)[0]
        if _v6_address(host) is None:
            return None
        try:
            network = ipaddress.ip_network(f"{host}/{length}", strict=False)
        except ValueError:
            return Artifact("invalid", found, found), len(found)
        return Artifact("network", str(network), found, network=network), len(found)
    while body:
        address = _v6_address(body)
        if address is not None:
            return Artifact("address", str(address), body, address), len(body)
        port = re.fullmatch(r"(.+)\.(\d{1,5})", body)
        if port is not None:
            address = _v6_address(port.group(1))
            if address is not None:
                return _quad_v6(address, port.group(2), body), len(body)
        if body[-1] not in ".:":
            return None
        body = body[:-1]
    return None


def _quad_v6(address: ipaddress.IPv6Address, port: str, token: str) -> Artifact:
    if int(port) > 65535:
        return Artifact("invalid", token, token)
    return Artifact("address", str(address), token, address)


def _v6_in_token(token: str) -> tuple[int, Artifact, int] | None:
    """An IPv6 literal inside one token, possibly after field labels (`src:2001:db8::5`).

    The whole token is tried first. A leading `label:` is skipped only when the label cannot itself
    be an IPv6 group (it has a letter beyond a-f), so `fe80::1` and `dead:beef::1` stay whole.
    """
    offsets = [0]
    position = 0
    while True:
        label, colon, _ = token[position:].partition(":")
        if not colon or not V6_LABEL.fullmatch(label) or set(label) <= HEX:
            break
        position += len(label) + 1
        offsets.append(position)
    for offset in offsets:
        reading = _v6_reading(token[offset:])
        if reading is not None:
            return offset, reading[0], reading[1]
    return None


# -- hosts -----------------------------------------------------------------------------------


def parse_host(text: str, url: bool = False) -> tuple[Artifact | None, int]:
    """The host at the start of text, with its optional port, and how many characters it covers.

    A host is a bracketed address, an IPv6 or IPv4 literal (an IPv4 literal may carry a packet-style
    `.port`), a dotted DNS name or a single-label hostname. Whatever follows (sentence punctuation,
    a `;`, the rest of a URL) is not part of the host.
    """
    if text.startswith("["):
        end = text.find("]")
        if end == -1:
            return Artifact("invalid", text, text), len(text)
        used = end + 1
        port = PORT.match(text, used)
        return _address(text[1:end], text[:used]), port.end() if port else used
    if text.count(":") >= 2:
        reading = _v6_reading(text)
        if reading is not None:
            return reading
    name = HOST_NAME.match(text)
    if name is None:
        if text.startswith("%"):
            value = HOST_JUNK.match(text).group(0)
            return Artifact("invalid", value, value), len(value)
        return None, 0
    value = name.group(0)
    used = name.end()
    if text.startswith("%", used):  # an escape that is not one: the host cannot be read
        junk = HOST_JUNK.match(text, used)
        end = junk.end() if junk else used
        return Artifact("invalid", text[:end], text[:end]), end
    port = PORT.match(text, used)
    decoded = _decode_host(value)
    if decoded is None:
        return Artifact("invalid", value, value), port.end() if port else used
    if port:
        used = port.end()
    quad = IPV4_TEXT.fullmatch(decoded)
    if quad is not None:
        if quad.group(2) is None and port is None:
            prefix = NET_SUFFIX.match(text, used)
            if prefix is not None:  # `host=192.0.2.0/23` names the network, not its first address
                return _network(f"{decoded}/{prefix.group(1)}", text[: prefix.end()]), prefix.end()
        return _quad(quad.group(1), quad.group(2), value), used
    if re.fullmatch(r"\d+(?:\.\d+){3}", decoded):
        return _address(decoded, value), used
    dns = normalize_dns(decoded)
    kind: Kind = "dns" if "." in dns else "hostname"
    return Artifact(kind, dns, value, url=url), used


def _decode_host(value: str) -> str | None:
    """The host with its percent escapes decoded, or None when the result is not a plain DNS name
    or address (`%2e` is a dot, `%2f` and `%00` are not part of any host)."""
    if "%" not in value:
        return value
    try:
        decoded = unquote_to_bytes(value).decode("ascii")
    except UnicodeDecodeError:
        return None
    if DNS_NAME.fullmatch(decoded.rstrip(".")) is None:
        return None
    return decoded


def _mask(text: str, start: int, end: int) -> str:
    return text[:start] + " " * (end - start) + text[end:]


# -- dotted names ----------------------------------------------------------------------------


def _code_name(text: str, start: int, end: int, ctx: str) -> bool:
    """A dotted name that is code, not a host: a field, a module path, a call."""
    after = text[end : end + 40]
    before = text[max(0, start - 40) : start]
    if FIELD_OPERATOR.match(after):
        return True
    if text[start:end].rsplit(".", 1)[-1].casefold() in FIELD_TAILS and FIELD_VALUE.match(after):
        return True  # `src.ip:192.0.2.7`: a field label; its address is read on its own
    if re.search(r"\bimport\s+$", before):
        return True
    if re.search(r"\bfrom\s+$", before) and re.match(r"\s+import\b", after):
        return True
    if ctx in (CODE, LOG) and (after.startswith("(") or CODE_OPERATOR.match(after)):
        return True
    return False


def _file_cue(text: str, start: int, end: int, lexicon: Lexicon) -> bool:
    """The text puts a file here: a path before the name, a file verb, noun or command just before
    it (list glue and flags may sit between), or a file noun just after it."""
    if start and text[start - 1] in "/\\":
        return True
    line_start = text.rfind("\n", 0, start) + 1
    if re.search(
        r"\bchmod\s+(?:[0-7]{3,4}|[ugoa]*[+=-][rwxXstugo]*(?:,[ugoa]*[+=-][rwxXstugo]*)*)\s+$",
        text[line_start:start],
    ):
        return True
    if LS_LINE.match(text, line_start):
        return True
    if FILE_NOUNS_AFTER.match(text, end):
        return True
    for word in reversed(text[line_start:start].split()[-16:]):
        stripped = word.strip(WORD_PUNCT).casefold()
        if not stripped or stripped in FILE_GLUE:
            continue
        if stripped in FILE_CUES:
            return True
        if stripped.startswith("-"):
            continue  # a flag; only the cue flags above decide
        if "." in stripped and stripped.rsplit(".", 1)[1].rstrip(".") in lexicon.extensions:
            continue  # an earlier file in the same list
        return False
    return False


def _dotted(
    match: re.Match[str], text: str, ctx: str, lexicon: Lexicon, file_field: bool
) -> Artifact | None:
    token = match.group(1)
    start, end = match.span(1)
    name = normalize_dns(token)
    labels = name.split(".")
    last = labels[-1]
    known = last in lexicon.extensions
    registered = name in lexicon.files
    if _code_name(text, start, end, ctx):
        return None
    if TLD.fullmatch(last) is None:
        # Cannot be a domain (802.1X, sha256, v2.0.1): a file name only if it is a known one.
        return Artifact("file", name, token) if known or registered else None
    if known and last not in lexicon.domain_extensions:
        return Artifact("file", name, token)
    if known or registered:
        host_shaped = (labels[0] == "www" and len(labels) >= 3) or PORT_SUFFIX.match(text, end)
        # a port after the name makes it a host (`Open bank.sh:443`): files have no ports
        if not host_shaped and (file_field or _file_cue(text, start, end, lexicon)):
            return Artifact("file", name, token)
    return Artifact("dns", name, token)


# -- the harvest -----------------------------------------------------------------------------


def _syslog_hosts(work: str) -> list[tuple[int, str]]:
    """Hosts of `timestamp [level] host program[pid]: message` lines, with their offsets."""
    found: list[tuple[int, str]] = []
    for line in re.finditer(r"^.*$", work, re.MULTILINE):
        stamp = TIMESTAMP.match(line.group(0))
        if stamp is None:
            continue
        tokens = [
            (match.group(0), line.start() + stamp.end() + match.start())
            for match in re.finditer(r"\S+", line.group(0)[stamp.end() :])
        ]
        skip = 0
        while skip < len(tokens) and tokens[skip][0].strip("[]:").casefold() in LEVELS:
            skip += 1
        if skip + 1 >= len(tokens):
            continue
        host, offset = tokens[skip]
        program = tokens[skip + 1][0]
        # A calibrated ARP record has no syslog host before its event label.
        if (
            host == "ARP"
            and program == "Reply:"
            and re.fullmatch(
                r"ARP Reply: (?:[0-9]{1,3}\.){3}[0-9]{1,3} is-at "
                r"(?:[0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2}",
                work[offset : line.end()].strip(),
            )
        ):
            continue
        if not host.endswith(":") and re.fullmatch(r"[^\s:]+:", program):
            found.append((offset, host))
    return found


def harvest(
    raw: str,
    ctx: str,
    lexicon: Lexicon | None = None,
    file_field: bool = False,
    inline_code: tuple[tuple[int, int], ...] = (),
) -> list[Artifact]:
    """Every artifact one piece of rendered text mentions, by category."""
    lexicon = lexicon or Lexicon()
    text = scan_text(raw)
    found: list[Artifact] = []
    work = text

    def take(host: Artifact | None, start: int, used: int) -> None:
        nonlocal work
        if host is not None:
            found.append(host)
            work = _mask(work, start, start + used)

    for match in list(URL.finditer(work)):
        run = match.group(1)
        at = run.rfind("@")  # userinfo ends at the last @, whatever it contains
        base = match.start(1) + at + 1
        if at != -1:
            user = run[:at].split(":", 1)[0]
            if user:
                found.append(Artifact("username", normalize_name(user), user))
        host, used = parse_host(run[at + 1 :], True)
        if host is not None:
            found.append(host)
        work = _mask(work, match.start(), base + used)

    for match in list(EMAIL.finditer(work)):
        found.append(Artifact("username", normalize_name(match.group(1)), match.group(1)))
        host, _ = parse_host(match.group(2))
        if host is not None:
            found.append(host)
        work = _mask(work, match.start(), match.end())

    for match in list(HOST_KEY.finditer(text)):
        start = match.start(1)
        if work[start] != " ":  # not already read as part of a URL or an email
            host, used = parse_host(match.group(1))
            take(host, start, used)
    for match in list(USER_KEY.finditer(text)):
        start = match.start(1)
        if work[start] != " ":
            found.append(Artifact("username", normalize_name(match.group(1)), match.group(1)))
            work = _mask(work, start, match.end(1))

    # A code span can hold a complete log line inside a sentence. Respect its
    # anchors without losing the surrounding file cues for the dotted-name pass.
    for left, right in ((0, len(text)), *inline_code):
        for pattern in USER_AUTH:
            for match in pattern.finditer(text[left:right]):
                start = left + match.start(1)
                if work[start] != " ":
                    found.append(
                        Artifact("username", normalize_name(match.group(1)), match.group(1))
                    )
                    work = _mask(work, start, left + match.end(1))

        for offset, token in _syslog_hosts(work[left:right]):
            host, used = parse_host(token)
            if used == len(token):
                take(host, left + offset, used)
    for start, end in inline_code:
        header = HOST_HEADER.match(work[start:end])
        if header:
            host, used = parse_host(header.group(1))
            take(host, start + header.start(1), used)
    if ctx in (LOG, CODE, HEADER):
        for match in list(HOST_HEADER.finditer(work)):
            host, used = parse_host(match.group(1))
            take(host, match.start(1), used)

    for match in list(V6_TOKEN.finditer(work)):
        token = match.group(0)
        located = _v6_in_token(token) if token.count(":") >= 2 else None
        if located is not None:
            offset, artifact, used = located
            take(artifact, match.start() + offset, used)

    for match in list(IPV4.finditer(work)):
        quad, cidr, port = match.groups()
        if cidr is not None:
            artifact = _network(f"{quad}/{cidr}", match.group(0))
        else:
            artifact = _quad(quad, port, match.group(0))
        take(artifact, match.start(), match.end() - match.start())

    for match in BARE_DOMAIN.finditer(work):
        # A code operator must be inside the same span as the dotted name.
        if any(
            start <= match.start(1)
            and match.end(1) < end
            and _code_name(text[:end], match.start(1), match.end(1), CODE)
            for start, end in inline_code
        ):
            continue
        artifact = _dotted(match, text, ctx, lexicon, file_field)
        if artifact is not None:
            found.append(artifact)
    for match in LOCALHOST.finditer(work):
        found.append(Artifact("hostname", "localhost", match.group(0)))

    for match in ORG.finditer(text):
        words = match.group(1).split()
        while words and words[0].casefold() in ORG_FILLER:
            words.pop(0)
        if words:
            token = match.group(0)
            found.append(Artifact("organization", normalize_org(token), token))

    unique: dict[tuple[str, str, bool], Artifact] = {}
    for artifact in found:
        unique.setdefault((artifact.kind, artifact.key, artifact.url), artifact)
    return list(unique.values())
