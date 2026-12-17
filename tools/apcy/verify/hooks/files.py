"""Compare printed digest prefixes and time printed decoy alerts by filename."""

import re

from apcy.verify.helpers import hashes as hs
from apcy.verify.helpers import logs as lg
from apcy.verify.items import LogBlock, ParsedItem, Table
from apcy.verify.registry import hook

_FILE = r"[A-Za-z0-9][A-Za-z0-9_-]*(?:\.[A-Za-z0-9][A-Za-z0-9_-]*)+"
_DIGEST_STEM = re.compile(
    r"The table shows the first (?:eight|8) characters of each digest\. "
    r"For each file, the remaining characters match its approved digest\. "
    r"Which file shows evidence of a change since approval\?"
)
_COLUMNS = ("File", "Approved digest start", "Current digest start")


def _question(item: ParsedItem, kind: str) -> str:
    if len(item.stimulus) != 1 or item.stimulus[0].get("type") != kind:
        raise ValueError(f"print exactly one {kind} as the stimulus")
    if len(item.stem) != 1 or item.stem[0].get("type") != "paragraph":
        raise ValueError("print the conditions and question in one paragraph")
    if len(item.options) != 4:
        raise ValueError("print four options")
    for option in item.options:
        if len(option.blocks) != 1 or option.blocks[0].get("type") != "paragraph":
            raise ValueError(f"option {option.label}: expected one paragraph")
    return " ".join(item.stem_text.split())


@hook("hashes.changed-file")
def changed_file(item: ParsedItem) -> list[bool]:
    """Compare each file only with its own approved value, with matching suffixes given."""
    if not _DIGEST_STEM.fullmatch(_question(item, "table")):
        raise hs.HashError("ask about changes given eight digest characters and matching suffixes")
    table = Table.from_block(item.stimulus[0])
    if table.caption != "SHA-256 comparison for a release package":
        raise hs.HashError("expected a SHA-256 release package comparison")
    if len(table.columns) != 3 or set(table.columns) != set(_COLUMNS) or len(table.rows) != 4:
        raise hs.HashError(f"print four rows with columns {', '.join(_COLUMNS)}")
    indices = [table.columns.index(column) for column in _COLUMNS]
    changed = {}
    for n, row in enumerate(table.rows, 1):
        if len(row) != 3:
            raise hs.HashError(f"row {n}: expected a file and two digest starts")
        name, approved, current = (row[i] for i in indices)
        if not re.fullmatch(_FILE, name) or name in changed:
            raise hs.HashError(f"row {n}: invalid or repeated filename {name!r}")
        if not all(re.fullmatch(r"[0-9a-fA-F]{8}", value) for value in (approved, current)):
            raise hs.HashError(f"row {n}: print eight hexadecimal characters per digest start")
        changed[name] = not hs.digests_equal(approved, current)

    flags = []
    for option in item.options:
        if option.text not in changed:
            raise hs.HashError(f"option {option.label}: unknown or repeated table filename")
        flags.append(changed.pop(option.text))
    return flags


_SECONDS = "one two three four five six seven eight nine ten eleven twelve".split()
_ALERT_STEM = re.compile(
    r"(?:[A-Z][A-Za-z0-9-]* )+counts a notification as nearly immediate if staff receive "
    rf"the alert within ([1-9][0-9]*|{'|'.join(_SECONDS)}) (seconds?) of opening the same decoy\. "
    r"A technician reports that one opening met that standard\. Which rows support the report\?"
)
_EVENT = re.compile(rf"(open|alert) file=({_FILE})")
_PAIR = re.compile(rf"Rows ([1-9][0-9]*) and ([1-9][0-9]*) for ({_FILE})")


def _decoy_events(log: LogBlock) -> tuple[dict[str, lg.LogRow], dict[str, lg.LogRow]]:
    if log.caption != "Decoy events and alert receipts on the same clock":
        raise lg.LogError("caption the decoy events and alert receipts as sharing a clock")
    numbers = {n for n, _ in log.rows if type(n) is int and n > 0}
    if len(log.rows) != 6 or len(numbers) != 6:
        raise lg.LogError("print six uniquely numbered decoy events")
    rows = lg.parse_rows(log.rows, family="system_log")
    if len({(row.fields["host"], row.time.date()) for row in rows}) != 1:
        raise lg.LogError("print the decoy events on one host and date")
    opens, alerts = {}, {}
    for row in rows:
        event = _EVENT.fullmatch(row.fields["message"])
        if (
            not event
            or row.fields["process"] != ("watch" if event[1] == "open" else "inbox")
            or row.fields["pid"]
            or row.text[0].isdigit()
            or not row.text.isprintable()
            or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.-]*", row.fields["host"])
        ):
            raise lg.LogError(f"row {row.number}: expected watch: open or inbox: alert with a file")
        action, name = event.groups()
        events = opens if action == "open" else alerts
        if name in events:
            raise lg.LogError(f"row {row.number}: repeated {action} for {name}")
        events[name] = row
    if opens.keys() != alerts.keys():
        raise lg.LogError("print one open and one alert for each decoy file")
    return opens, alerts


@hook("logs.decoy-alert")
def decoy_alert(item: ParsedItem) -> list[bool]:
    """Check the report against all files before comparing the cited rows and filename."""
    rule = _ALERT_STEM.fullmatch(_question(item, "log"))
    if not rule:
        raise lg.LogError("state one alert deadline in seconds for opening the same decoy")
    amount, unit = rule.groups()
    limit = int(amount) if amount.isdigit() else _SECONDS.index(amount) + 1
    if (limit == 1) != (unit == "second"):
        raise lg.LogError(f"invalid alert deadline {amount} {unit}")
    log = item.logs()[0]
    opens, alerts = _decoy_events(log)
    timely = {}
    for name, opened in opens.items():
        alert = alerts[name]
        elapsed = (alert.time - opened.time).total_seconds()
        if elapsed < 0:
            raise lg.LogError(f"alert for {name} precedes its opening")
        if elapsed <= limit:
            timely[name] = {opened.number, alert.number}
    if len(timely) > 1:
        raise lg.LogError("the opening meeting the deadline is not unique")

    numbers = {n for n, _ in log.rows}
    seen = set()
    flags = []
    for option in item.options:
        match = _PAIR.fullmatch(option.text)
        if not match:
            raise lg.LogError(f"option {option.label}: expected Rows N and M for FILENAME")
        pair = frozenset((int(match[1]), int(match[2])))
        name = match[3]
        if len(pair) != 2 or not pair <= numbers or name not in opens:
            raise lg.LogError(f"option {option.label}: cite two distinct rows and a printed file")
        if (name, pair) in seen:
            raise lg.LogError(f"option {option.label}: repeated row pair and file")
        seen.add((name, pair))
        flags.append(timely.get(name) == pair)
    return flags
