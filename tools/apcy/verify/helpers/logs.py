"""Parse the log families of the calibration profile and count or group their rows."""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, field
from datetime import datetime, time

# Syslog-style rows carry no year; compare them inside this (leap) year.
DEFAULT_YEAR = 2000
FAMILIES = (
    "arp_log",
    "web_log_compact",
    "web_log_combined",
    "system_log",
    "auth_log",
    "firewall_log",
)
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
    time: datetime
    text: str
    fields: dict[str, str] = field(default_factory=dict, compare=False)

    @property
    def clock(self) -> time:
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
    _PREFIX + _WEB_STAMP + r' "(?P<method>[A-Z]+) (?P<path>\S+) (?P<proto>HTTP/[\d.]+)" '
    r"(?P<status>\d{3}) (?P<bytes>\d+|-)"
)
_WEB_COMBINED = re.compile(
    _PREFIX
    + r"(?P<client>\S+) (?P<identity>\S+) (?P<user>\S+) "
    + _WEB_STAMP
    + r' "(?P<method>[A-Z]+) (?P<path>\S+) (?P<proto>HTTP/[\d.]+)" '
    r'(?P<status>\d{3}) (?P<bytes>\d+|-) "(?P<referer>[^"]*)" "(?P<agent>[^"]*)"'
)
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
    return datetime.strptime(match["stamp"], "%d/%b/%Y:%H:%M:%S")


def parse_row(
    text: str, family: str | None = None, number: int | None = None, year: int = DEFAULT_YEAR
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
        if name == "arp_log":
            return LogRow(
                "arp_log",
                row_number,
                datetime.strptime(match["stamp"], "%Y-%m-%d %H:%M:%S"),
                line,
                {"ip": match["ip"], "mac": match["mac"].lower(), "source": match["ip"]},
            )
        if name in ("web_log_combined", "web_log_compact"):
            data = {k: v for k, v in match.groupdict().items() if v is not None and k != "row"}
            if name == "web_log_combined":
                data["source"] = match["client"]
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
            fields |= {
                "verdict": fw["verdict"],
                "source": fw["src"],
                "destination": fw["dst"],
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
        return LogRow(kind, row_number, _syslog_time(match, year), line, fields)
    raise LogError(f"row does not match {family or 'any known log family'}: {line!r}")


def parse_rows(
    rows: Iterable[str | tuple[int | None, str]],
    family: str | None = None,
    year: int = DEFAULT_YEAR,
) -> list[LogRow]:
    """Parse many rows: plain strings, or `(n, text)` pairs from a `log` block."""
    parsed = []
    for entry in rows:
        number, text = (None, entry) if isinstance(entry, str) else entry
        try:
            parsed.append(parse_row(text, family, number, year))
        except LogError as error:
            where = f"row {number}: " if number is not None else ""
            raise LogError(f"{where}{error}") from error
    return parsed


Pattern = str | re.Pattern[str] | Callable[[LogRow], bool]


def matches(row: LogRow, pattern: Pattern) -> bool:
    """A string pattern is a case-sensitive substring of the row; a regex is searched."""
    if callable(pattern) and not isinstance(pattern, re.Pattern):
        return bool(pattern(row))
    if isinstance(pattern, re.Pattern):
        return pattern.search(row.text) is not None
    return pattern in row.text


def in_window(row: LogRow, start: time | datetime, end: time | datetime) -> bool:
    """Is the row inside the window, both ends included?

    Times of day compare the row's clock time; a window with start after end wraps midnight.
    Datetimes compare the full timestamp (and must not be reversed).
    """
    if isinstance(start, datetime) and isinstance(end, datetime):
        if start > end:
            raise LogError("window ends before it starts")
        return start <= row.time <= end
    if isinstance(start, datetime) or isinstance(end, datetime):
        raise LogError("give the window as two times of day or two datetimes, not a mix")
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


_IPV4 = r"(?:\d{1,3}\.){3}\d{1,3}"
_FROM = re.compile(rf"\bfrom ({_IPV4})\b")
_SRC_FIELD = re.compile(rf"\bSRC=({_IPV4})\b")
_USER = re.compile(r"\b(?:for\s+)?(?:invalid\s+)?user\s+([A-Za-z_][\w.-]*)", re.IGNORECASE)
_FOR = re.compile(r"\bfor\s+(?:invalid\s+user\s+)?([A-Za-z_][\w.-]*)")


def source_address(row: LogRow) -> str | None:
    """The address the event came from: SRC, the client, the ARP reply's IP, or `from <addr>`."""
    if "source" in row.fields:
        return row.fields["source"]
    found = _FROM.search(row.text) or _SRC_FIELD.search(row.text)
    return found.group(1) if found else None


def account(row: LogRow) -> str | None:
    """The account an authentication event names: `for <user>`, `for invalid user <user>`,
    `user <user>`, or the user field of a combined web log."""
    if row.fields.get("account"):
        return row.fields["account"]
    message = row.fields.get("message", row.text)
    found = _USER.search(message) or _FOR.search(message)
    return found.group(1).rstrip(".,;:") if found else None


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
