"""Log recipes. The log is the question's own `log` block(s); the pattern is the stem's one inline
code run; an optional window is written `between HH:MM:SS and HH:MM:SS` in the stem, optionally
followed by a zone (`UTC`, `GMT`, `Z`, `+0900`, `UTC+09:00`).

A stem that states any other time or position constraint (`from 18:47:10 through 18:47:30`,
`after 18:47`, `in the first minute`, `the last row`, `in UTC` away from a window, a date) is a
finding: the hook would otherwise ignore it and count the wrong rows. So is a window that cannot be
applied unambiguously: a log that spans more than one day (years included) or zone, rows that print
a non-UTC offset while the stem names no zone, or a stem zone for rows that print no offset.
Options must be whole non-negative numbers (or, for the top-* recipes, one address or account);
words such as `three` are findings, not silent misses.
"""

from __future__ import annotations

import re
from datetime import date, time, timedelta, timezone, tzinfo

from apcy.verify.helpers import logs as lg
from apcy.verify.items import LogBlock, ParsedItem
from apcy.verify.registry import hook

_CLOCK = r"(\d{2}:\d{2}:\d{2})"
_ZONE = r"((?:UTC|GMT|(?-i:Z))(?:\s?[+-]\d{1,2}(?::?\d{2})?)?|[+-]\d{2}:?\d{2})"
_WINDOW = re.compile(
    rf"\bbetween\s+{_CLOCK}(?:\s+{_ZONE})?\s+and\s+{_CLOCK}(?:\s+{_ZONE})?(?![\w:+-])"
    r"(?:\s*,?\s*(?:both ends included|ends included|inclusively|inclusive))?",
    re.IGNORECASE,
)
_MONTH = r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?"
_FULL_MONTH = (
    r"(?:January|February|April|June|July|August|September|October|November|December|"
    r"(?:in|during|of|since|until|from|on|by|after|before)\s+(?:March|May))"
)
_UNITS = r"(?:milli)?seconds?|secs?|minutes?|mins?|hours?|hrs?|days?|weeks?|months?|years?|decades?"
_OTHER_TIME = re.compile(
    r"\b\d{1,2}:\d{2}\b"  # any clock time left over
    r"|\b\d{4}-\d{2}-\d{2}\b"  # a date
    r"|(?<!\w)[+\-−]\s?\d{1,2}(?::?\d{2})?\b"  # offset outside a parsed window
    r"|\b\d{4}\b"  # bare year in prose (literal search terms are removed first)
    r"|\b\d{1,2}/\d{1,2}(?:/\d{2,4})?\b"  # 2/17
    rf"|\b{_MONTH}\s+\d{{1,2}}\b"  # Feb 17
    rf"|\b{_FULL_MONTH}\b"  # in February
    r"|\b(?:Mon|Tues?|Wednes|Thurs?|Fri|Satur|Sun)day\b"
    r"|\b\d{1,2}\s*[ap]\.?m\b\.?"  # 6 pm
    rf"|\b{_UNITS}\b"  # a duration, with or without a digit: `10 seconds`, `the first minute`
    r"|\b(?:before|after|since|until|till|through|thru|during|within|between|inclusively|"
    r"inclusive|exclusively|exclusive|ends?|first|last|final|initial|opening|closing|earliest|"
    r"latest|earlier|later|next|previous|prior|preceding|beginning|begins?|starts?|starting|"
    r"started|recent|recently|past|ago|midnight|noon|today|yesterday|tomorrow|tonight|morning|"
    r"afternoon|evening|night|overnight|daily|hourly|weekly|monthly|yearly|utc|gmt|zulu|"
    r"timezone|time zone|local time|offset|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth)\b"
    r"|\brows?\s+\d+\b",  # a range of row numbers (`rows 3 to 5`)
    re.IGNORECASE,
)
_QUOTED = re.compile(r"[\"“]([^\"”]+)[\"”]")


def _parts(item: ParsedItem) -> tuple[str, list[str]]:
    """The stem's prose (everything but inline code) and its inline code runs."""
    runs = item.stem_runs()
    return (
        "".join(run.text for run in runs if run.kind != "code"),
        [run.text for run in runs if run.kind == "code"],
    )


def _code_run(item: ParsedItem, *, required: bool) -> str | None:
    codes = _parts(item)[1]
    if len(codes) > 1:
        raise lg.LogError(
            f"the stem has {len(codes)} inline code runs {codes}; give exactly one "
            "(the text or field to count)"
        )
    if required and not codes:
        raise lg.LogError("the text to count must be an inline code run in the stem")
    return codes[0] if codes else None


def _reject_other_scope(prose: str, *, window_allowed: bool) -> None:
    # A named port can have four digits, including values that look like years.
    prose = re.sub(r"\bport\s+\d{4}\b", " ", prose, flags=re.IGNORECASE)
    other = _OTHER_TIME.search(prose)
    if other:
        how = (
            "write the window as `between HH:MM:SS and HH:MM:SS` (ends included, then an "
            "optional zone) or drop it"
            if window_allowed
            else "this recipe reads no time window or row position (first, after, ...); drop it"
        )
        raise lg.LogError(
            f"the stem states a time constraint the hook does not read ({other.group(0)!r}); {how}"
        )


def _zone(text: str) -> tzinfo:
    """`UTC`, `GMT`, `Z`, `UTC+9`, `UTC+09:30`, `+0900` or `-07:00` as a fixed offset."""
    if text.upper() in ("UTC", "GMT", "Z"):
        return timezone.utc
    found = re.fullmatch(r"(?:UTC|GMT)?\s?([+-])(\d{1,2})(?::?(\d{2}))?", text, re.IGNORECASE)
    if not found or int(found[2]) > 23 or int(found[3] or 0) > 59:
        raise lg.LogError(f"cannot read the window's time zone {text!r}")
    offset = timedelta(hours=int(found[2]), minutes=int(found[3] or 0))
    return timezone(-offset if found[1] == "-" else offset)


def _clock(text: str, zone: tzinfo | None) -> time:
    try:
        return time.fromisoformat(text).replace(tzinfo=zone)
    except ValueError:
        raise lg.LogError(f"the window time {text!r} is not a time of day") from None


def _window(item: ParsedItem) -> tuple[time, time] | None:
    prose = _parts(item)[0]
    found = list(_WINDOW.finditer(prose))
    if len(found) > 1:
        raise lg.LogError("the stem gives more than one `between HH:MM:SS and HH:MM:SS` window")
    _reject_other_scope(_WINDOW.sub(" ", prose), window_allowed=True)
    if not found:
        return None
    start_text, start_zone, end_text, end_zone = found[0].groups()
    zones = {_zone(zone).utcoffset(None) for zone in (start_zone, end_zone) if zone}
    if len(zones) > 1:
        raise lg.LogError("the window's two ends name different time zones")
    zone = _zone(end_zone or start_zone) if (end_zone or start_zone) else None
    return _clock(start_text, zone), _clock(end_text, zone)


def _rows(item: ParsedItem, window: tuple[time, time] | None) -> list[lg.LogRow]:
    blocks = item.logs()
    if not blocks:
        raise lg.LogError("no log block is printed with the question")
    rows = lg.parse_rows([row for block in blocks for row in block.rows])
    if window is not None:
        _check_window_scope(rows, window[0].tzinfo)
    return rows


def _check_window_scope(rows: list[lg.LogRow], zone: tzinfo | None) -> None:
    """A time-of-day window carries no date, so it is only meaningful when every row falls on one
    day (the year included, when the rows print one) and, unless the stem names a zone, in one
    zone that the window can be read in."""
    if zone is None:
        offsets = {row.time.utcoffset() for row in rows}
        if len(offsets) > 1:
            raise lg.LogError(
                "the log spans more than one day or time zone; a `between HH:MM:SS and "
                "HH:MM:SS` window would be ambiguous"
            )
        if offsets - {None, timedelta(0)}:
            raise lg.LogError(
                f"the rows print the offset {sorted(offsets - {None})[0]} but the window names no "
                "zone; add one after the window (`... and 18:48:00 UTC`, or the row's own offset)"
            )
        local = [row.time for row in rows]
    else:
        unzoned = [row.number for row in rows if row.time.tzinfo is None]
        if unzoned:
            raise lg.LogError(
                "the window names a time zone but the log's rows print no offset"
                + (f" (row {unzoned[0]})" if unzoned[0] is not None else "")
            )
        local = [row.time.astimezone(zone) for row in rows]
    dated = {
        (t.year, t.month, t.day) for t, row in zip(local, rows, strict=True) if not row.year_assumed
    }
    days = {(t.month, t.day) for t in local}
    if len(dated) > 1 or len(days) > 1:
        raise lg.LogError(
            "the log spans more than one day or time zone; a `between HH:MM:SS and "
            "HH:MM:SS` window would be ambiguous"
        )


_COUNT = re.compile(r"[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+")
_NEGATIVE = re.compile(r"[-−–]\s*[0-9]+")


def _whole_number(label: str, text: str) -> int | None:
    """A complete non-negative whole number (`3`, `1,204`, `3.`), else None for a negative number
    (readable, but never a count). Anything else cannot be read and is a finding."""
    word = text.strip().removesuffix(".").strip()
    if _COUNT.fullmatch(word):
        return int(word.replace(",", ""))
    if _NEGATIVE.fullmatch(word):
        return None
    raise lg.LogError(f"option {label} cannot be read as a whole number: {text!r}")


def _count_flags(item: ParsedItem, expected: int) -> list[bool]:
    flags = []
    for option in item.options:
        number = _whole_number(option.label, option.text)
        flags.append(number is not None and number == expected)
    return flags


@hook("logs.count-matching")
def count_matching(item: ParsedItem) -> list[bool]:
    """Count the log rows that match the stem's one inline code run, inside the window the stem
    gives (`between 18:47:00 and 18:47:30`, ends included; no window means the whole log). Each
    option holds one whole number; the option satisfied is the count.

    The pattern is a substring of the whole row, so `404` also counts a row whose byte count is
    404. Write `status=404` (or any `field=value` naming a parsed field: `status`, `bytes`,
    `method`, `path`, `client`, `user`, `verdict`, `port`, ...) to match that field exactly, or use
    `logs.count-status`.
    """
    window = _window(item)
    pattern = lg.parse_pattern(_code_run(item, required=True) or "")
    return _count_flags(item, lg.count_matching(_rows(item, window), pattern, window))


@hook("logs.count-status")
def count_status(item: ParsedItem) -> list[bool]:
    """Count the web-log rows (compact or combined) whose HTTP status is the stem's one inline code
    run (three digits, `404`), inside the optional window. The status is anchored to its place
    after the request: a row with `404` as its byte count, path or agent does not count."""
    window = _window(item)
    code = _code_run(item, required=True) or ""
    return _count_flags(item, lg.count_status(_rows(item, window), code, window))


def _top(item: ParsedItem, key: str) -> list[bool]:
    window = _window(item)
    pattern = _code_run(item, required=False)
    rows = lg.select(
        _rows(item, window), lg.parse_pattern(pattern) if pattern is not None else None, window
    )
    leaders = lg.top(lg.group_by(rows, key))
    if len(leaders) != 1:
        raise lg.LogError(f"the most frequent {key} is not unique in the log: {leaders}")
    flags = []
    for option in item.options:
        text = option.text.strip().removesuffix(".")
        if key == "source":
            value = lg.normalize_address(text, f"option {option.label}")
        elif re.fullmatch(r"[A-Za-z_][\w.-]*", text):
            value = text
        else:
            raise lg.LogError(f"option {option.label} cannot be read as an account name: {text!r}")
        flags.append(value == leaders[0])
    return flags


@hook("logs.top-source")
def top_source(item: ParsedItem) -> list[bool]:
    """Among the rows matching the stem's inline code run (all rows when it has none) and the
    window, group by source address. Each option holds exactly one address (a malformed one, or
    one written with leading zeros, is a finding); the option satisfied is the address with the
    most rows. A tie is a defect in the question and is reported."""
    return _top(item, "source")


@hook("logs.top-account")
def top_account(item: ParsedItem) -> list[bool]:
    """As `top-source`, grouping by the account an authentication row names (`for root`,
    `invalid user admin`, `session opened for user x`, ...; see `helpers.logs.account`). Each
    option holds exactly one account name."""
    return _top(item, "account")


@hook("logs.row-containing")
def row_containing(item: ParsedItem) -> list[bool]:
    """The log rows are read as printed (they need not follow a calibration family). The stem
    gives the text as its one inline code run or one double-quoted string; each option is a row
    number (`3` or `Row 3`) as printed in the block. The option satisfied is the row whose text
    contains it. The text is a substring: `event 1` also sits inside `event 10`. The rows are read
    as printed and not parsed, so a time window or position (`between`, `after`, `the first row`)
    in the stem is a finding."""
    prose, codes = _parts(item)
    quoted = _QUOTED.findall(prose)
    # The text to find is the pattern, not a constraint; anything else about time or position
    # (`between ...`, `after ...`, `the first row`) would be ignored here, so it is a finding.
    _reject_other_scope(_QUOTED.sub(" ", prose), window_allowed=False)
    sources = [*codes, *quoted]
    if len(sources) != 1:
        raise lg.LogError(
            f"the stem must give the text to find exactly once (inline code or double quotes), "
            f"found {sources}"
        )
    blocks = item.logs()
    if not blocks:
        raise lg.LogError("no log block is printed with the question")
    numbers = [n for block in blocks for n, _ in block.rows]
    if len(numbers) != len(set(numbers)):
        raise lg.LogError("the printed log rows are not numbered uniquely")
    found = {n for block in blocks for n, text in block.rows if sources[0] in text}
    flags = []
    for option in item.options:
        text = re.sub(r"(?i)^row\s+", "", option.text.strip()).removesuffix(".")
        number = _whole_number(option.label, text)
        flags.append(number is not None and number in found)
    return flags


_DEVICE = r"[a-z0-9]+(?:[._-][a-z0-9]+)*"
_DEVICE_STEM = re.compile(
    r"The times and number of failures are typical for ([A-Z][a-z]+(?:[-' ][A-Z][a-z]+)*)\. "
    rf"(?:She recognizes|He recognizes|They recognize) ({_DEVICE}) and ({_DEVICE}) "
    r"but no other devices\. Which two attempts warrant investigation for possible "
    r"password guessing\?"
)
_FAILURE = re.compile(
    rf"Failed password for ([a-z_][a-z0-9_]*(?:[.-][a-z0-9_]+)*) device=({_DEVICE})"
)
_ATTEMPT = r"(morning|afternoon) of ([A-Z][a-z]+) ([0-9]{1,2})"
_PAIR = re.compile(rf"The {_ATTEMPT} and the {_ATTEMPT}\.?")


def _device_attempts(log: LogBlock) -> dict[tuple[date, str], str]:
    """Index each failure by its printed day and period, independent of row order."""
    numbers = {n for n, _ in log.rows if type(n) is int and n > 0}
    if len(log.rows) != 4 or len(numbers) != 4:
        raise lg.LogError("print four uniquely numbered failed sign-ins")
    attempts = {}
    accounts = set()
    for row in lg.parse_rows(log.rows):
        if row.family != "auth_log" or row.fields["process"] != "login" or row.fields["pid"]:
            raise lg.LogError(f"row {row.number} must be a login authentication record")
        # The helper also accepts inline row numbers. Here the block already numbers each row.
        if row.text[0].isdigit() or not row.text.isprintable():
            raise lg.LogError(f"row {row.number} must be one line starting with the month")
        match = _FAILURE.fullmatch(row.fields["message"])
        if not match or not re.fullmatch(_DEVICE, row.fields["host"]):
            raise lg.LogError(
                f"row {row.number} must show a host and Failed password for USER device=ID"
            )
        accounts.add((row.fields["host"], match[1]))
        if not 6 <= row.time.hour < 18:
            raise lg.LogError(f"row {row.number} is outside morning and afternoon hours")
        slot = row.time.date(), "morning" if row.time.hour < 12 else "afternoon"
        if slot in attempts:
            raise lg.LogError(f"row {row.number} repeats a date and period")
        attempts[slot] = match[2]
    if len(accounts) != 1 or len({day for day, _ in attempts}) != 2:
        raise lg.LogError("print failures for one host and account on exactly two dates")
    return attempts


@hook("logs.unrecognized-device-pair")
def unrecognized_device_pair(item: ParsedItem) -> list[bool]:
    """Find the two failures on devices outside the person's printed list."""
    if len(item.stimulus) != 1 or item.stimulus[0]["type"] != "log" or len(item.stem) != 1:
        raise lg.LogError("print one log and one paragraph describing the known devices")
    stem = _DEVICE_STEM.fullmatch(item.stem_text)
    if item.stem[0]["type"] != "paragraph" or not stem:
        raise lg.LogError("state typical failures, two recognized devices and no other conditions")
    log = item.logs()[0]
    if log.caption != f"Failed sign-ins for {stem[1]}":
        raise lg.LogError("the failed sign-ins caption must name the person in the stem")
    attempts = _device_attempts(log)
    known = {stem[2], stem[3]}
    unknown = {slot for slot, device in attempts.items() if device not in known}
    if len(known) != 2 or not known.issubset(attempts.values()) or len(unknown) != 2:
        raise lg.LogError("show both distinct recognized devices and two unrecognized attempts")
    if len({day for day, _ in unknown}) != 2:
        raise lg.LogError("show one unrecognized attempt on each date")

    # Only dates validated by the syslog parser can identify a printed attempt.
    dates = {(day.strftime(fmt), day.day): day for day, _ in attempts for fmt in ("%B", "%b")}
    if len(item.options) != 4:
        raise lg.LogError("print exactly four options")
    pairs = []
    for option in item.options:
        match = _PAIR.fullmatch(option.text)
        if not match or len(option.blocks) != 1 or option.blocks[0]["type"] != "paragraph":
            raise lg.LogError(f"option {option.label} must name two dated mornings or afternoons")
        first = dates.get((match[2], int(match[3])))
        second = dates.get((match[5], int(match[6])))
        if first is None or second is None or first == second:
            raise lg.LogError(f"option {option.label} must name each printed date once")
        pair = {(first, match[1]), (second, match[4])}
        if pair in pairs:
            raise lg.LogError(f"option {option.label} duplicates another pair of attempts")
        pairs.append(pair)
    return [pair == unknown for pair in pairs]


_ALERT_STEM = re.compile(
    r"(?:An analyst|The team) wants faster intervention "
    r"(?:without losing|while keeping) staff notifications\. "
    r"If the monitor flags the transfer at the same time, "
    r"which assessment best describes the effect of the AI proposal\?"
)
_TRANSFER_EVENTS = {
    ("export", "Transfer started"): "start",
    ("monitor", "AI flagged transfer and alerted staff"): "detection",
    ("export", "Analyst paused transfer"): "pause",
}
_PROPOSAL_PREFIX = "AI proposes "


def _transfer_effect(log: LogBlock) -> tuple[dict[str, bool], bool]:
    """Evaluate the timing claims and staff notification independently."""
    numbers = {n for n, _ in log.rows if type(n) is int and n > 0}
    if len(log.rows) != 4 or len(numbers) != 4:
        raise lg.LogError("print four uniquely numbered transfer events")
    rows = lg.parse_rows(log.rows)
    times = {}
    proposal = ""
    for row in rows:
        if row.family != "system_log" or row.text[0].isdigit() or not row.text.isprintable():
            raise lg.LogError(f"row {row.number} must be one system log line starting with a month")
        process, message = row.fields["process"], row.fields["message"]
        event = _TRANSFER_EVENTS.get((process, message))
        if process == "monitor" and message.startswith(_PROPOSAL_PREFIX):
            event = "proposal"
            proposal = message.removeprefix(_PROPOSAL_PREFIX)
        if event is None:
            raise lg.LogError(
                f"row {row.number} must show the start, flag and alert, analyst pause or proposal"
            )
        if event in times:
            raise lg.LogError(f"row {row.number} repeats the {event} event")
        times[event] = row.time

    if len({(row.fields["host"], row.time.date()) for row in rows}) != 1:
        raise lg.LogError("print one transfer on one host and date")
    start, detection, pause = times["start"], times["detection"], times["pause"]
    if not start < detection < pause < times["proposal"]:
        raise lg.LogError("show distinct times in order: start, detection, analyst pause, proposal")

    # The proposal's own timestamp is when it was recorded, not when it would intervene.
    trigger, _, alert = proposal.partition(", ")
    stop = {
        "automatic pause at transfer start": start,
        "automatic pause at detection": detection,
        "manual pause by staff": pause,
    }.get(trigger)
    if stop is None or alert not in ("no alert", "retain the alert"):
        raise lg.LogError(
            "specify one pause action followed by ', no alert' or ', retain the alert'"
        )
    return {
        "The transfer stops at its start": stop == start,
        "The wait after detection ends": stop == detection,
        "The wait for staff action remains": stop == pause,
    }, alert == "retain the alert"


@hook("logs.alert-timing")
def alert_timing(item: ParsedItem) -> list[bool]:
    """Which assessment describes both the proposed intervention and the fate of the alert?"""
    if len(item.stimulus) != 1 or item.stimulus[0]["type"] != "log" or len(item.stem) != 1:
        raise lg.LogError("print one transfer log and one paragraph asking about the proposal")
    if item.stem[0]["type"] != "paragraph" or not _ALERT_STEM.fullmatch(item.stem_text):
        raise lg.LogError(
            "ask about the proposal with faster intervention, required staff notifications "
            "and unchanged detection time"
        )
    log = item.logs()[0]
    if log.caption not in ("", "Export monitor in alert mode", "Transfer monitor in alert mode"):
        raise lg.LogError("use an alert-mode transfer log caption or omit it")
    timing, retains_alert = _transfer_effect(log)
    if len(item.options) != 4:
        raise lg.LogError("print exactly four assessments")
    seen = set()
    flags = []
    for option in item.options:
        claim, _, alert = option.text.removesuffix(".").partition(" and staff ")
        if (
            len(option.blocks) != 1
            or option.blocks[0]["type"] != "paragraph"
            or claim not in timing
            or alert not in ("keep the alert", "lose the alert")
        ):
            raise lg.LogError(
                f"option {option.label} must state one pause timing and whether staff "
                "keep or lose the alert"
            )
        if (claim, alert) in seen:
            raise lg.LogError(f"option {option.label} duplicates another assessment")
        seen.add((claim, alert))
        flags.append(timing[claim] and (alert == "keep the alert") == retains_alert)
    return flags
