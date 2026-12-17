"""Parse the six clean calibration log families as logical rows."""

import re
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime, tzinfo
from ipaddress import ip_address

_CLOCK = r"\d{2}:\d{2}:\d{2}"
_NUMBER = r"(?P<row>[1-9]\d*) - "
_SYS_TIME = rf"(?P<time>[A-Z][a-z]{{2}}\s+\d{{1,2}} {_CLOCK})"
_SYS_PREFIX = _NUMBER + _SYS_TIME + r" (?P<host>\S+) (?P<process>[\w.-]+)"
_WEB_TIME = rf"\d{{2}}/[A-Za-z]{{3}}/\d{{4}}:{_CLOCK}"
_WEB_RESULT = r" (?P<status>\d{3}) (?P<bytes>\d+|-)"
_SYSTEM = _SYS_PREFIX + r"(?:\[(?P<pid>\d+)\])?: (?P<message>.+)"
_PATTERNS = {
    "arp_log": (
        rf"(?P<time>\d{{4}}-\d{{2}}-\d{{2}} {_CLOCK}) ARP Reply: "
        r"(?P<source>(?:\d{1,3}\.){3}\d{1,3}) is-at (?P<mac>(?:[0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2})"
    ),
    "web_log_compact": (
        rf'\[(?P<time>{_WEB_TIME})\] "(?P<request>[A-Z]+ \S+ HTTP/\d(?:\.\d+)?)"' + _WEB_RESULT
    ),
    "web_log_combined": (
        _NUMBER + r"(?P<source>\S+) (?P<identity>\S+) (?P<account>\S+) "
        rf'\[(?P<time>{_WEB_TIME} [+-]\d{{4}})\] "(?P<request>[^"]+)"'
        + _WEB_RESULT
        + r' "(?P<referer>[^"]*)" "(?P<agent>[^"]*)"'
    ),
    "system_log": _SYSTEM,
    "auth_log": _SYSTEM,
    "firewall_log": (
        _SYS_PREFIX + r": \[UFW (?P<verdict>BLOCK|ALLOW)\] IN=(?P<in_interface>\S*)"
        r" OUT=(?P<out_interface>\S*) SRC=(?P<source>\S+) DST=(?P<destination>\S+)"
        r" PROTO=(?P<protocol>[A-Z][A-Z0-9]*) PORT=(?P<port>\d+)(?: (?P<flag>[A-Z]+))?"
    ),
}
_MONTHS = {
    name: i for i, name in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split(), 1)
}


@dataclass(frozen=True)
class LogRow:
    timestamp: datetime
    text: str
    fields: dict[str, str | None]


def _timestamp(family: str, value: str, year: int | None, zone: tzinfo | None) -> datetime:
    if family == "arp_log":
        return datetime.fromisoformat(value).replace(tzinfo=zone)
    if family.startswith("web_log"):
        day, month, tail = value.split("/")
        year_text, clock = tail.split(":", 1)
        month_number = _MONTHS.get(month.lower())
        if month_number is None:
            raise ValueError(f"unknown month {month!r}")
        clock = clock.replace(" ", "")
        stamp = datetime.fromisoformat(f"{year_text}-{month_number:02}-{day}T{clock}")
        return stamp if stamp.tzinfo is not None else stamp.replace(tzinfo=zone)
    if year is None:
        raise ValueError(f"{family} requires a year")
    month, day, clock = value.split()
    month_number = _MONTHS.get(month.lower())
    if month_number is None:
        raise ValueError(f"unknown month {month!r}")
    return datetime.fromisoformat(f"{year:04}-{month_number:02}-{int(day):02}T{clock}").replace(
        tzinfo=zone
    )


def parse_logs(
    family: str, lines: Iterable[str], *, year: int | None = None, zone: tzinfo | None = None
) -> list[LogRow]:
    """Parse logical lines. Supply a year for syslog-style rows and a zone if stated."""
    if family not in _PATTERNS:
        raise ValueError(f"unknown log family {family!r}")
    pattern = re.compile(_PATTERNS[family])
    rows = []
    for number, line in enumerate(lines, 1):
        try:
            match = pattern.fullmatch(line)
            if match is None:
                raise ValueError("does not match row grammar")
            fields = match.groupdict()
            if family in {"auth_log", "system_log"}:
                # Free-form messages expose these fields only when printed as key=value.
                message = match["message"]
                for field, pattern_text in (
                    ("source", r"(?:^|\s)(?:src|source)=(\S+)"),
                    ("account", r"(?:^|\s)(?:user|account)=(\S+)"),
                ):
                    captured = re.search(pattern_text, message)
                    fields[field] = captured[1] if captured else None
            for field in ("source", "destination"):
                if fields.get(field) not in (None, "-"):
                    fields[field] = str(ip_address(fields[field]))
            if family == "firewall_log" and int(match["port"]) > 65535:
                raise ValueError("port out of range")
            rows.append(LogRow(_timestamp(family, match["time"], year, zone), line, fields))
        except ValueError as error:
            raise ValueError(f"{family} line {number}: {error}") from error
    return rows


def count_matching(rows: Iterable[LogRow], pattern: str, start: datetime, end: datetime) -> int:
    """Count lines containing a regex match in the inclusive time window."""
    regex = re.compile(pattern)
    try:
        if start > end:
            raise ValueError("window start is after its end")
        return sum(start <= row.timestamp <= end and bool(regex.search(row.text)) for row in rows)
    except TypeError as error:
        raise ValueError(
            "log times and window must have compatible timezone information"
        ) from error


def group_logs(rows: Iterable[LogRow], by: str) -> dict[str, list[LogRow]]:
    """Group by source or account, skipping rows without the selected field."""
    if by not in {"source", "account"}:
        raise ValueError(f"unsupported log grouping {by!r}")
    groups = defaultdict(list)
    for row in rows:
        value = row.fields.get(by)
        if value not in (None, "-"):
            groups[value].append(row)
    return dict(groups)
