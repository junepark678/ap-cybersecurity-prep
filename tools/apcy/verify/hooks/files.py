"""Compare digest prefixes and check file monitoring decisions from printed evidence."""

import re

from apcy.verify.helpers import hashes as hs
from apcy.verify.helpers import logs as lg
from apcy.verify.items import LogBlock, ParsedItem, Table, block_text
from apcy.verify.registry import hook

_FILE = r"[A-Za-z0-9][A-Za-z0-9_-]*(?:\.[A-Za-z0-9][A-Za-z0-9_-]*)+"
_DIGEST_STEM = re.compile(
    r"The table shows the first (?:eight|8) characters of each digest\. "
    r"For each file, the remaining characters match its approved digest\. "
    r"Which file shows evidence of a change since approval\?"
)
_COLUMNS = ("File", "Approved digest start", "Current digest start")
_REVISION_STEM = re.compile(
    r"A release package requires a specific revision of each file\. "
    r"The table shows the first (?:eight|8) characters of each digest\. "
    r"Staff confirmed each apparent match using the full digests\. "
    r"Which current file differs from its required revision\?"
)
_REVISION_COLUMNS = ("File", "Required revision", "Approved R1", "Approved R2", "Current")


def _question(item: ParsedItem, *kinds: str) -> str:
    if tuple(block.get("type") for block in item.stimulus) != kinds:
        expected = " and one ".join(kinds)
        raise ValueError(f"print exactly one {expected} as stimulus" if kinds else "omit exhibits")
    if len(item.stem) != 1 or item.stem[0].get("type") != "paragraph":
        raise ValueError("print the conditions and question in one paragraph")
    if len(item.options) != 4:
        raise ValueError("print four options")
    for option in item.options:
        if len(option.blocks) != 1 or option.blocks[0].get("type") != "paragraph":
            raise ValueError(f"option {option.label}: expected one paragraph")
    return " ".join(item.stem_text.split())


def _compare_files(item: ParsedItem, columns: tuple[str, ...], caption: str) -> list[bool]:
    table = Table.from_block(item.stimulus[0])
    if table.caption != caption:
        raise hs.HashError(f"expected caption {caption!r}")
    if (
        len(table.columns) != len(columns)
        or set(table.columns) != set(columns)
        or len(table.rows) != 4
    ):
        raise hs.HashError(f"print four rows with columns {', '.join(columns)}")
    changed = {}
    for n, row in enumerate(table.rows, 1):
        if len(row) != len(columns):
            raise hs.HashError(f"row {n}: expected {len(columns)} cells")
        digests = dict(zip(table.columns, row, strict=True))
        name = digests.pop("File")
        if not re.fullmatch(_FILE, name) or name in changed:
            raise hs.HashError(f"row {n}: invalid or repeated filename {name!r}")
        if "Required revision" in digests:
            revision = digests.pop("Required revision")
            if revision not in {"R1", "R2"}:
                raise hs.HashError(f"row {n}: specify R1 or R2")
            approved, current = digests[f"Approved {revision}"], digests["Current"]
        else:
            approved, current = digests["Approved digest start"], digests["Current digest start"]
        if not all(re.fullmatch(r"[0-9a-fA-F]{8}", value) for value in digests.values()):
            raise hs.HashError(f"row {n}: print eight hexadecimal characters per digest start")
        changed[name] = not hs.digests_equal(approved, current)

    flags = []
    for option in item.options:
        if option.text not in changed:
            raise hs.HashError(f"option {option.label}: unknown or repeated table filename")
        flags.append(changed.pop(option.text))
    return flags


@hook("hashes.changed-file")
def changed_file(item: ParsedItem) -> list[bool]:
    """Compare each file only with its own approved value, with matching suffixes given."""
    if not _DIGEST_STEM.fullmatch(_question(item, "table")):
        raise hs.HashError("ask about changes given eight digest characters and matching suffixes")
    return _compare_files(item, _COLUMNS, "SHA-256 comparison for a release package")


@hook("hashes.required-revision")
def required_revision(item: ParsedItem) -> list[bool]:
    """Use the revision named for this file, even if another approval matches."""
    if not _REVISION_STEM.fullmatch(_question(item, "table")):
        raise hs.HashError("ask for the required revision with full digest matches confirmed")
    return _compare_files(item, _REVISION_COLUMNS, "Digest prefixes by file revision")


_GUIDES = (
    r"At [A-Z][A-Za-z0-9-]*(?: [A-Z][A-Za-z0-9-]*)*, the project and sample folders each contain "
)
_DECOY_STEM = re.compile(
    rf"{_GUIDES}"
    rf"a color chart named ({_FILE}) and a guide named ({_FILE})\. "
    r"Security staff replaced the (project|sample) (guide|color chart) with a decoy\. "
    r"The other three files are genuine\. The design app opens a file to edit or preview it "
    r"but lists its name without opening it\. "
    r"Which action triggers an alert for opening the decoy\?"
)
_DESIGN_ACTION = re.compile(
    rf"A designer (edits|previews|lists the name of) ({_FILE}) in the (project|sample) folder\."
)
_TRAINING_STEM = re.compile(
    rf"{_GUIDES}a guide named {_FILE}\. Both guides contain invented client records\. "
    r"Designers use the (project|sample) guide in a training exercise\. One guide is a honeypot\. "
    r"The app lists names without opening files\. A preview opens a file without changing it\. "
    r"Which action would trigger a typical honeypot alert, and why\?"
)
_GUIDE_ACTION = re.compile(
    r"(Previewing|Listing) the (project|sample) guide, because it "
    r"(opens|shows the name of) a file (with invented records|outside the exercise)\."
)


def _training_alerts(item: ParsedItem, training: str) -> list[bool]:
    """An open outside routine use signals a decoy access. Both guides have invented data."""
    seen = set()
    flags = []
    for option in item.options:
        choice = _GUIDE_ACTION.fullmatch(option.text)
        if not choice:
            raise lg.LogError(f"option {option.label}: expected a guide action and reason")
        action, folder, effect, reason = choice.groups()
        opens = action == "Previewing"
        if (action, folder) in seen or opens != (effect == "opens"):
            raise lg.LogError(f"option {option.label}: repeated action or inconsistent file access")
        seen.add((action, folder))
        flags.append(opens and folder != training and reason == "outside the exercise")
    return flags


@hook("logs.decoy-open")
def decoy_open(item: ParsedItem) -> list[bool]:
    """An open must refer to the planted file in its own folder."""
    stem = _question(item)
    training = _TRAINING_STEM.fullmatch(stem)
    if training:
        return _training_alerts(item, training[1])
    rule = _DECOY_STEM.fullmatch(stem)
    if not rule or rule[1] == rule[2]:
        raise lg.LogError("name two distinct files, the planted copy and the app's open behavior")
    chart, guide, folder, role = rule.groups()
    target = guide if role == "guide" else chart
    seen = set()
    flags = []
    for option in item.options:
        action = _DESIGN_ACTION.fullmatch(option.text)
        if not action or action[2] not in {chart, guide} or action.groups() in seen:
            raise lg.LogError(f"option {option.label}: expected a distinct action on a listed file")
        seen.add(action.groups())
        verb, name, location = action.groups()
        flags.append(verb != "lists the name of" and name == target and location == folder)
    return flags


_COPY_STEM = re.compile(
    r"In an isolated replay of the ([A-Z][a-z]+ [1-9][0-9]?) log, "
    r"the original image (already fails|passes) a digest check just before the unauthorized copy\. "
    r"The copy leaves the original unchanged\. The digest monitor reports each mismatch, "
    r"including repeats\. A transfer monitor flags only copies to the ([a-z]+)\. "
    r"Which prediction best describes the alerts when both monitors run "
    r"just after the (\d\d:\d\d) event\?"
)
_PREDICTION = re.compile(
    r"The digest (warning repeats|monitor stays silent) and the transfer monitor "
    r"(flags|misses) the copy\."
)


@hook("logs.copy-warnings")
def copy_warnings(item: ParsedItem) -> list[bool]:
    """Separate persistent digest status from an alert for the actual copy destination."""
    rule = _COPY_STEM.fullmatch(_question(item, "paragraph", "log"))
    if not rule or not block_text(item.stimulus[0]).endswith(
        "A separate monitor alerts when the digest of an original file "
        "differs from its approved value."
    ):
        raise lg.LogError("state the original digest rule, initial check and copy alert rule")
    date, status, watched, minute = rule.groups()
    rows = lg.parse_rows(item.logs()[0].rows, family="system_log")
    events = [
        row
        for row in rows
        if f"{row.time:%B} {row.time.day}" == date and row.time.strftime("%H:%M") == minute
    ]
    if len(events) != 1 or events[0].fields["process"] != "sshd":
        raise lg.LogError("expected one file audit event at the stated date and time")
    copy = re.fullmatch(
        r"file audit user=[\w.-]+ copy [\w.-]+\.(?:png|jpg|jpeg|gif) to ([a-z]+)",
        events[0].fields["message"],
    )
    if not copy:
        raise lg.LogError("expected an image copy with a destination")
    outcome = (status == "already fails", copy[1] == watched)
    claims = []
    for option in item.options:
        match = _PREDICTION.fullmatch(option.text)
        if not match:
            raise lg.LogError(f"option {option.label}: predict both monitors' responses")
        claims.append((match[1] == "warning repeats", match[2] == "flags"))
    if len(set(claims)) != 4:
        raise lg.LogError("give one option for each pair of monitor outcomes")
    return [claim == outcome for claim in claims]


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
