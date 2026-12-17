"""Parse the log families of the calibration profile and count or group their rows."""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, field
from datetime import datetime, time, timedelta, timezone
from ipaddress import ip_address

# Syslog-style rows carry no year; unless the caller gives one they are placed in this (leap) year
# and compared by month, day and clock time only (a datetime window needs a real year).
DEFAULT_YEAR = 2000
FAMILIES = (
    "arp_log",
    "web_log_compact",
    "web_log_combined",
    "system_log",
    "auth_log",
    "firewall_log",
)
MAX_PORT = 65535
_AUTH_PROCESSES = {"sshd", "sudo", "su", "login", "passwd", "polkitd", "useradd", "gdm-password"}
_MONTHS = {
    name: number
    for number, name in enumerate(
        ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1
    )
}


class LogError(ValueError):
    """A row that does not belong to the requested log family, or a bad query."""


@dataclass(frozen=True)
class LogRow:
    family: str
    number: int | None  # the printed row number (`n`), when the block gave one
    time: datetime  # timezone-aware when the row prints an offset (`+0100`)
    text: str
    fields: dict[str, str] = field(default_factory=dict, compare=False)
    year_assumed: bool = field(default=False, compare=False)  # syslog row, year not given

    @property
    def clock(self) -> time:
        """The wall-clock time as printed (the offset, if any, is kept in `time.tzinfo`)."""
        return self.time.time()


# An optional printed row prefix, `7 - `, may precede the text itself.
_PREFIX = r"(?:(?P<row>\d+) - )?"
_SYSLOG = re.compile(
    _PREFIX + r"(?P<month>[A-Z][a-z]{2})\s+(?P<day>\d{1,2}) (?P<clock>\d{2}:\d{2}:\d{2}) "
    r"(?P<host>\S+) (?P<process>[\w.-]+)(?:\[(?P<pid>\d+)\])?: (?P<message>.+)"
)
_ARP = re.compile(
    _PREFIX + r"(?P<stamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) ARP Reply: "
    r"(?P<ip>(?:\d{1,3}\.){3}\d{1,3}) is-at (?P<mac>(?:[0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2})"
)
_WEB_STAMP = r"\[(?P<stamp>\d{2}/[A-Za-z]{3}/\d{4}:\d{2}:\d{2}:\d{2})(?: (?P<zone>[+-]\d{4}))?\]"
_WEB_COMPACT = re.compile(
    _PREFIX
    + _WEB_STAMP
    + r' "(?P<request>(?P<method>[A-Z]+) (?P<path>\S+) (?P<proto>HTTP/[\d.]+))" '
    r"(?P<status>\d{3}) (?P<bytes>\d+|-)"
)
_WEB_COMBINED = re.compile(
    _PREFIX
    + r"(?P<client>\S+) (?P<identity>\S+) (?P<user>\S+) "
    + _WEB_STAMP
    + r' "(?P<request>[^"]+)" '
    r'(?P<status>\d{3}) (?P<bytes>\d+|-) "(?P<referer>[^"]*)" "(?P<agent>[^"]*)"'
)
# The quoted request of a combined row is `METHOD path HTTP/x` or anything else quoted, such as
# the `-` of a request the server could not read.
_REQUEST = re.compile(r"(?P<method>[A-Z]+) (?P<path>\S+) (?P<proto>HTTP/[\d.]+)")
_FIREWALL = re.compile(
    r"\[UFW (?P<verdict>BLOCK|ALLOW)\] IN=(?P<in>\S*) OUT=(?P<out>\S*) SRC=(?P<src>\S+) "
    r"DST=(?P<dst>\S+) PROTO=(?P<proto>[A-Z][A-Z0-9]*) PORT=(?P<port>\d+)(?: (?P<flag>[A-Z]+))?"
)


def _syslog_time(match: re.Match[str], year: int) -> datetime:
    month = _MONTHS.get(match["month"])
    if month is None:
        raise LogError(f"unknown month {match['month']!r}")
    hour, minute, second = (int(part) for part in match["clock"].split(":"))
    return datetime(year, month, int(match["day"]), hour, minute, second)


def _web_time(match: re.Match[str]) -> datetime:
    """The stamp of a web row, with its `+hhmm` offset kept when the row prints one."""
    day, name, rest = match["stamp"].split("/")
    year, clock = rest.split(":", 1)
    month = _MONTHS.get(name.capitalize())
    if month is None:
        raise LogError(f"unknown month {name!r}")
    hour, minute, second = (int(part) for part in clock.split(":"))
    zone = None
    if match["zone"]:
        sign = -1 if match["zone"][0] == "-" else 1
        hours, minutes = int(match["zone"][1:3]), int(match["zone"][3:])
        if hours > 23 or minutes > 59:
            raise LogError(f"invalid timestamp offset {match['zone']!r}")
        zone = timezone(sign * timedelta(hours=hours, minutes=minutes))
    return datetime(int(year), month, int(day), hour, minute, second, tzinfo=zone)


def normalize_address(value: str, what: str = "address") -> str:
    """The canonical text of an IP address. A malformed address, or one written with leading zeros
    (`203.0.113.032`, which some readers take as octal), is an error rather than a guess."""
    try:
        address = ip_address(value)
    except ValueError:
        raise LogError(f"{what} {value!r} is not an IP address") from None
    if address.version == 6 and address.ipv4_mapped is not None:
        # `::ffff:203.0.113.9` names the same host as `203.0.113.9`; counting them apart (or
        # together) is a guess, so it is a finding.
        raise LogError(f"{what} {value!r} is an IPv4-mapped IPv6 address; write the IPv4 address")
    return str(address)


def parse_row(
    text: str, family: str | None = None, number: int | None = None, year: int | None = None
) -> LogRow:
    """Parse one logical line. With no `family`, it is detected from the line's shape.

    Syslog-shaped lines are `auth_log` when the process is a login-related one (sshd, sudo, su,
    login, passwd, ...) and `system_log` otherwise; pass `family` to override that guess. A
    printed prefix such as `7 - ` is accepted; the block's own row number `number` wins.
    """
    if family is not None and family not in FAMILIES:
        raise LogError(f"unknown log family {family!r}; known: {', '.join(FAMILIES)}")
    line = text.strip()
    syslog_families = ("system_log", "auth_log", "firewall_log")
    named = {
        "arp_log": _ARP,
        "web_log_combined": _WEB_COMBINED,
        "web_log_compact": _WEB_COMPACT,
        "syslog": _SYSLOG,
    }
    if family is None:
        attempts = list(named.items())
    elif family in syslog_families:
        attempts = [("syslog", _SYSLOG)]
    else:
        attempts = [(family, named[family])]
    for name, pattern in attempts:
        match = pattern.fullmatch(line)
        if not match:
            continue
        printed = int(match["row"]) if match.groupdict().get("row") else None
        row_number = number if number is not None else printed
        try:
            return _build_row(name, match, line, row_number, year, family)
        except ValueError as error:  # an impossible date, port or address in an otherwise valid row
            if isinstance(error, LogError):
                raise
            raise LogError(f"{error}: {line!r}") from error
    raise LogError(f"row does not match {family or 'any known log family'}: {line!r}")


def _build_row(
    name: str,
    match: re.Match[str],
    line: str,
    row_number: int | None,
    year: int | None,
    family: str | None,
) -> LogRow:
    if name == "arp_log":
        address = normalize_address(match["ip"], "ARP address")
        return LogRow(
            "arp_log",
            row_number,
            datetime.strptime(match["stamp"], "%Y-%m-%d %H:%M:%S"),
            line,
            {"ip": address, "mac": match["mac"].lower(), "source": address},
        )
    if name in ("web_log_combined", "web_log_compact"):
        data = {k: v for k, v in match.groupdict().items() if v is not None and k != "row"}
        if name == "web_log_combined":
            request = _REQUEST.fullmatch(match["request"])
            if request:
                data |= request.groupdict()
            if match["client"] != "-":
                data["client"] = normalize_address(match["client"], "client")
            data["source"] = data["client"]
            data["account"] = match["user"] if match["user"] != "-" else ""
        return LogRow(name, row_number, _web_time(match), line, data)
    # syslog family
    message = match["message"]
    fields = {
        "host": match["host"],
        "process": match["process"],
        "pid": match["pid"] or "",
        "message": message,
    }
    fw = _FIREWALL.match(message)
    if fw:
        kind = "firewall_log"
        if int(fw["port"]) > MAX_PORT:
            raise LogError(f"firewall port {fw['port']} is above {MAX_PORT}")
        fields |= {
            "verdict": fw["verdict"],
            "source": normalize_address(fw["src"], "SRC"),
            "destination": normalize_address(fw["dst"], "DST"),
            "protocol": fw["proto"],
            "port": fw["port"],
            "in": fw["in"],
            "out": fw["out"],
        }
    elif match["process"].lower() in _AUTH_PROCESSES:
        kind = "auth_log"
    else:
        kind = "system_log"
    if family is not None and family != kind:
        # An explicit family only forces the choice between the two prose families.
        if family in ("system_log", "auth_log") and kind in ("system_log", "auth_log"):
            kind = family
        else:
            raise LogError(f"row is shaped like {kind}, not {family}: {line!r}")
    stamp = _syslog_time(match, DEFAULT_YEAR if year is None else year)
    return LogRow(kind, row_number, stamp, line, fields, year_assumed=year is None)


def parse_rows(
    rows: Iterable[str | tuple[int | None, str]],
    family: str | None = None,
    year: int | None = None,
) -> list[LogRow]:
    """Parse many rows: plain strings, or `(n, text)` pairs from a `log` block.

    Syslog-style rows print no year. Give `year` to place them in a real year (needed for a
    datetime window); without it they are compared by month, day and clock time only.
    """
    parsed = []
    for entry in rows:
        number, text = (None, entry) if isinstance(entry, str) else entry
        try:
            parsed.append(parse_row(text, family, number, year))
        except LogError as error:
            where = f"row {number}: " if number is not None else ""
            raise LogError(f"{where}{error}") from error
    return parsed


@dataclass(frozen=True)
class FieldEquals:
    """A field-qualified pattern: the row's parsed field `name` is exactly `value`.

    A bare string pattern is a substring of the whole row, so `404` also matches a row whose byte
    count is 404. `FieldEquals("status", "404")` matches the status field and nothing else.
    `source` and `account` are read the way `source_address` and `account` read them, so they
    cover an `sshd` row (`from 2001:db8::1`, `for root`) as well as a web row.
    """

    name: str
    value: str

    def __call__(self, row: LogRow) -> bool:
        return field_value(row, self.name) == self.value


Pattern = str | re.Pattern[str] | Callable[[LogRow], bool]

# Field names a `name=value` pattern may use (the keys of `LogRow.fields`).
FIELD_NAMES = frozenset(
    {
        "status",
        "bytes",
        "method",
        "path",
        "request",
        "proto",
        "protocol",
        "client",
        "source",
        "destination",
        "account",
        "user",
        "identity",
        "referer",
        "agent",
        "zone",
        "verdict",
        "port",
        "host",
        "process",
        "pid",
        "ip",
        "mac",
        "in",
        "out",
    }
)
_ADDRESS_FIELDS = frozenset({"source", "destination", "client", "ip"})
_QUALIFIED = re.compile(r"([a-z_]+)=(.+)", re.DOTALL)


def parse_pattern(text: str) -> Pattern:
    """`status=404` is field-qualified (exact match of the parsed field); anything else is a
    plain substring of the row. `user=root` reads the combined web log's user column."""
    found = _QUALIFIED.fullmatch(text)
    if found and found[1] in FIELD_NAMES:
        name = "account" if found[1] == "user" else found[1]
        value = found[2]
        if name in _ADDRESS_FIELDS:  # `2001:DB8:0:0::1` and `2001:db8::1` are one address
            value = normalize_address(value, f"{name}= pattern")
        return FieldEquals(name, value)
    return text


def status_pattern(code: int | str) -> re.Pattern[str]:
    """A regex anchored on the end of a web row: the request's closing quote, then exactly this
    status code, then the byte count (and, in a combined row, the referer and agent). It cannot
    match `404` anywhere else in the row."""
    text = str(code)
    if not re.fullmatch(r"\d{3}", text):
        raise LogError(f"an HTTP status is three digits, got {code!r}")
    return re.compile(rf'" {text} (?:\d+|-)(?: "[^"]*" "[^"]*")?$')


def matches(row: LogRow, pattern: Pattern) -> bool:
    """A string pattern is a case-sensitive substring of the row; a regex is searched; a callable
    (such as `FieldEquals`) is called with the row."""
    if callable(pattern) and not isinstance(pattern, re.Pattern):
        return bool(pattern(row))
    if isinstance(pattern, re.Pattern):
        return pattern.search(row.text) is not None
    return pattern in row.text


def in_window(row: LogRow, start: time | datetime, end: time | datetime) -> bool:
    """Is the row inside the window, both ends included?

    Times of day compare the row's printed clock time (a `+0100` offset does not shift it) unless
    both ends carry a zone (`time(18, 46, tzinfo=timezone.utc)`), when the row is converted to
    that zone first (a row with no offset is then refused); a window with start after end wraps
    midnight. Datetimes compare the full timestamp (and must not
    be reversed); a row printed with an offset needs offset-aware datetimes, and a syslog row
    needs a year (`parse_rows(..., year=2026)`), or the comparison is refused.
    """
    if isinstance(start, datetime) and isinstance(end, datetime):
        if start > end:
            raise LogError("window ends before it starts")
        if row.year_assumed:
            raise LogError(
                "a datetime window needs rows with a year: syslog rows print none "
                "(parse them with year=...)"
            )
        try:
            return start <= row.time <= end
        except TypeError:
            raise LogError(
                "log times and window must both carry a timezone offset, or both none"
            ) from None
    if isinstance(start, datetime) or isinstance(end, datetime):
        raise LogError("give the window as two times of day or two datetimes, not a mix")
    if start.tzinfo is not None or end.tzinfo is not None:
        if (
            start.utcoffset() is None
            or end.utcoffset() is None
            or (start.utcoffset() != end.utcoffset())
        ):
            raise LogError("both ends of a time-of-day window need the same zone")
        if row.time.tzinfo is None:
            raise LogError("the window names a time zone but the row prints no offset")
        clock = row.time.astimezone(start.tzinfo).time()  # the row's clock in the window's zone
        start, end = start.replace(tzinfo=None), end.replace(tzinfo=None)
    else:
        clock = row.clock
    if start <= end:
        return start <= clock <= end
    return clock >= start or clock <= end


def select(
    rows: Sequence[LogRow],
    pattern: Pattern | None = None,
    window: tuple[time | datetime, time | datetime] | None = None,
) -> list[LogRow]:
    chosen = list(rows)
    if isinstance(pattern, FieldEquals) and not any(
        field_value(row, pattern.name) is not None for row in chosen
    ):
        raise LogError(f"no row carries the field {pattern.name!r}")
    if pattern is not None:
        chosen = [row for row in chosen if matches(row, pattern)]
    if window is not None:
        chosen = [row for row in chosen if in_window(row, *window)]
    return chosen


def count_matching(
    rows: Sequence[LogRow],
    pattern: Pattern | None = None,
    window: tuple[time | datetime, time | datetime] | None = None,
) -> int:
    """Rows matching the pattern and lying inside the time window (either may be left out)."""
    return len(select(rows, pattern, window))


def count_status(
    rows: Sequence[LogRow],
    code: int | str,
    window: tuple[time | datetime, time | datetime] | None = None,
) -> int:
    """Web rows whose status is `code` (not rows that merely contain those digits)."""
    web = [row for row in rows if row.family.startswith("web_log")]
    if len(web) != len(rows):
        raise LogError("count_status needs web log rows only")
    return len(select(web, status_pattern(code), window))


_FROM = re.compile(r"\bfrom (?P<token>\S+)")
_SRC_FIELD = re.compile(r"\bSRC=(?P<token>\S+)")
_IPV4_TOKEN = re.compile(r"(?P<address>(?:\d{1,3}\.){3}\d{1,3})(?::\d+)?")
_IPV6_BRACKET = re.compile(r"\[(?P<address>[^\]]+)\](?::\d+)?")
_NAME = r"(?P<name>[A-Za-z_][\w.-]*)"
# The message shapes in which an auth-family row names the account it concerns. Nothing else
# counts: `waiting for connection` names no account.
_ACCOUNT_SHAPES = tuple(
    re.compile(shape)
    for shape in (
        rf"{_NAME} : .*\bCOMMAND=",  # sudo's own log line: the account is the one that ran it
        rf"(?:Failed|Accepted) \S+ for (?:invalid user )?{_NAME} from ",
        rf"(?:Invalid|Illegal) user {_NAME}(?: from |\b)",
        rf"(?:Connection (?:closed|reset) by|Disconnected from) (?:invalid |authenticating )?user "
        rf"{_NAME}\b",
        rf"[Ss]ession (?:opened|closed|started|ended) for (?:user )?{_NAME}\b",
        rf"(?:^|[\s;(])(?:user|USER|account)={_NAME}",
    )
)


def _address_in(token: str, what: str) -> str | None:
    """The normalised address a token names. None for a plain word (`from the console`); a token
    that has the look of an address or host name (a `.` or `:` in it) but is not a valid IPv4 or
    IPv6 address is an error, so the row cannot silently drop out of a count."""
    token = token.rstrip(".,;)")
    bracket = _IPV6_BRACKET.fullmatch(token)
    if bracket:
        return normalize_address(bracket["address"], what)
    ipv4 = _IPV4_TOKEN.fullmatch(token)
    if ipv4:
        return normalize_address(ipv4["address"], what)
    if ":" in token or "." in token:
        return normalize_address(token, what)
    return None


def source_address(row: LogRow) -> str | None:
    """The address the event came from: SRC, the client, the ARP reply's IP, or `from <addr>`
    (IPv4 or IPv6). Addresses are normalised, so `2001:DB8:0:0::1` and `2001:db8::1` are one
    source; a malformed one (`203.0.113.032`, `999.1.1.1`, `2001:db8:::1`) or a host name is an
    error rather than a row that silently disappears."""
    if "source" in row.fields:
        return None if row.fields["source"] == "-" else row.fields["source"]  # `-`: no client
    for pattern in (_FROM, _SRC_FIELD):
        for found in pattern.finditer(row.text):
            address = _address_in(found["token"], "source address")
            if address is not None:
                return address
    return None


def account(row: LogRow) -> str | None:
    """The account an authentication row names, in one of the known message shapes
    (`Failed password for [invalid user] root from ...`, `Invalid user x from ...`,
    `session opened for user x`, `user=x`, sudo's `x : ... COMMAND=...`), or the user field of a
    combined web log. Other rows name no account."""
    if row.fields.get("account"):
        return row.fields["account"]
    if row.family != "auth_log":
        return None
    message = row.fields.get("message", row.text)
    for shape in _ACCOUNT_SHAPES:
        found = shape.search(message)
        if found:
            return found["name"].rstrip(".,;:")
    return None


def field_value(row: LogRow, name: str) -> str | None:
    """The row's value for a field name: `source` and `account` are derived (an `sshd` row has no
    parsed `source` or `account` field of its own), every other name is a parsed field."""
    if name == "source":
        return source_address(row)
    if name == "account":
        return account(row)
    return row.fields.get(name)


def group_by(rows: Sequence[LogRow], key: str | Callable[[LogRow], str | None]) -> Counter[str]:
    """Count rows per `key`: `source`, `account` or a function. Rows with no key are skipped."""
    function = (
        {"source": source_address, "account": account}.get(key) if isinstance(key, str) else key
    )
    if function is None:
        raise LogError(f"unknown grouping {key!r}; use 'source', 'account' or a function")
    counts: Counter[str] = Counter()
    for row in rows:
        value = function(row)
        if value is not None:
            counts[value] += 1
    return counts


def top(counts: Counter[str]) -> list[str]:
    """The key or keys with the highest count (several on a tie, none for no rows)."""
    if not counts:
        return []
    best = max(counts.values())
    return sorted(key for key, value in counts.items() if value == best)
