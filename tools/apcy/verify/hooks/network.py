"""Network monitoring recipes driven by the counts and times in the printed logs."""

import re
from collections.abc import Iterator
from datetime import timedelta
from itertools import pairwise

from apcy.verify.helpers import logs
from apcy.verify.items import ParsedItem
from apcy.verify.registry import hook

_ORG = r"(?:[A-Z][A-Za-z-]* )+"
_POS = r"[1-9][0-9]*"
_COUNT = rf"(?:0|{_POS})"
_PRINTED = rf"(?:{_COUNT}|[1-9][0-9]{{0,2}}(?:,[0-9]{{3}})+)"


def _read(pattern: str, text: str, field: str) -> re.Match[str]:
    match = re.fullmatch(pattern, text)
    if not match:
        raise ValueError(f"unrecognized {field}: {text!r}")
    return match


def _question(
    item: ParsedItem, question: str, caption: str
) -> tuple[re.Match[str], list[logs.LogRow]]:
    if len(item.stem) != 1 or item.stem[0]["type"] != "paragraph":
        raise ValueError("print one question paragraph")
    stem = _read(question, item.stem_text, "question")
    if len(item.stimulus) != 1 or item.stimulus[0]["type"] != "log":
        raise ValueError("print a single network log")
    (log,) = item.logs()
    _read(caption, log.caption, "log caption")
    rows = logs.parse_rows(log.rows, family="system_log")
    if len({(row.time.date(), row.fields["host"]) for row in rows}) != 1:
        raise ValueError("use one log host and date")
    if any(a.time > b.time for a, b in pairwise(rows)):
        raise ValueError("log times out of order")
    for n, row in enumerate(rows, 1):
        if (
            row.number != n
            or row.fields["pid"]
            or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.-]*", row.fields["host"])
            or row.text[0].isdigit()
            or not row.text.isprintable()
        ):
            raise ValueError(f"expected numbered system log row {n} without a PID or prefix")
    return stem, rows


def _choices(item: ParsedItem, pattern: str) -> Iterator[re.Match[str]]:
    if len(item.options) != 4:
        raise ValueError("expected four options")
    seen = set()
    for option in item.options:
        if len(option.blocks) != 1 or option.blocks[0]["type"] != "paragraph":
            raise ValueError(f"option {option.label}: expected one paragraph")
        match = _read(pattern, option.text, f"option {option.label}")
        if match.groups() in seen:
            raise ValueError(f"option {option.label}: duplicate claim")
        seen.add(match.groups())
        yield match


def _hourly_labels(item: ParsedItem) -> list[bool]:
    """A model label describes a pattern. Case openings are a separate observation."""
    _, rows = _question(
        item,
        r"The security team cannot read millions of network log entries by hand each hour\. "
        r"The reported labels cover all the entries\. "
        r"How does the AI monitor help the team spot possible attacks in this hour’s traffic\?",
        rf"{_ORG}· AI network monitor and case log for one hour",
    )
    if [r.fields["process"] for r in rows] != ["model", "cases"]:
        raise ValueError("expected a model summary followed by case openings")
    model = _read(
        rf"records=({_POS}) normal=({_POS}) malicious=({_POS})",
        rows[0].fields["message"],
        "model counts",
    )
    records, normal, malicious = map(int, model.groups())
    opened = int(_read(rf"opened=({_POS})", rows[1].fields["message"], "case count")[1])
    if records < 2_000_000 or normal + malicious >= records or opened == malicious:
        raise ValueError("expected millions of records, fewer labels and distinct case counts")

    options = _choices(
        item,
        rf"It classifies (traffic patterns|individual log entries) and flags ({_POS}) "
        r"of them for investigation\.",
    )
    flags = []
    for option in options:
        unit, count = option.groups()
        if int(count) not in {malicious, opened}:
            raise ValueError(f"option cites neither model flags nor openings: {option[0]!r}")
        flags.append(unit == "traffic patterns" and int(count) == malicious)
    return flags


@hook("logs.case-queue")
def case_queue(item: ParsedItem) -> list[bool]:
    """Distinguish model flags from case openings in one hour or across two batches."""
    if item.stem_text.startswith("The security team"):
        return _hourly_labels(item)
    _, rows = _question(
        item,
        r"The AI labels each pattern once\. Each suspected threat generates one alert\. "
        r"An alert either opens a case or updates an existing case\. How did the AI "
        r"results affect the number of new cases in the second batch compared with the first\?",
        rf"{_ORG}· AI network monitor, one row per batch",
    )
    if len(rows) != 2 or rows[0].time == rows[1].time:
        raise ValueError("print two successive batches")
    batches = []
    for row in rows:
        match = _read(
            rf"records=({_POS}) normal=({_COUNT}) malicious=({_COUNT}) updates=({_COUNT})",
            row.fields["message"],
            f"model counts in row {row.number}",
        )
        records, normal, threats, updates = map(int, match.groups())
        if row.fields["process"] != "model" or normal + threats > records or updates > threats:
            raise ValueError(f"inconsistent model batch in row {row.number}")
        batches.append((threats, threats - updates))
    (before, opened_before), (after, opened_after) = batches
    change = (after - before, opened_after - opened_before)
    options = _choices(
        item,
        rf"The AI flagged ({_POS}) (more|fewer) patterns, and the team received "
        rf"({_POS}) (more|fewer) new cases\.",
    )
    flags = []
    for count, direction, cases, trend in (m.groups() for m in options):
        alerts = int(count) if direction == "more" else -int(count)
        opened = int(cases) if trend == "more" else -int(cases)
        flags.append((alerts, opened) == change)
    return flags


def _diagnoses(item: ParsedItem, gains: dict[int, int], suspect: int) -> list[bool]:
    """Both ports' gains are real. Only the unexplained surge suggests flooding."""
    if len(set(gains.values())) != 2:
        raise ValueError("expected distinct source gains for the two ports")
    options = _choices(
        item,
        r"(Media access control \(MAC\) flooding|Address resolution protocol \(ARP\) poisoning) "
        rf"with a gain of ({_PRINTED}) sources",
    )
    claims = [(m[1], int(m[2].replace(",", ""))) for m in options]
    if len(set(claims)) != 4 or {gain for _, gain in claims} != set(gains.values()):
        raise ValueError("expected both diagnoses for each observed source gain")
    return [claim == ("Media access control (MAC) flooding", gains[suspect]) for claim in claims]


@hook("logs.switch-surge")
def switch_surge(item: ParsedItem) -> list[bool]:
    """Join consecutive source counts and new address approvals on each port."""
    diagnose = item.stem_text.startswith("The switch counts")
    question = (
        r"The switch counts distinct source addresses on Ethernet frames each minute\. "
        r"In the second minute some devices stopped sending and a test introduced "
        r"approved addresses on both ports\. The table rows show how many new addresses "
        r"the switch learned and how many came from the test\. "
        r"Which attack does the unexplained activity suggest, and what was the net gain "
        r"in active sources on that port\?"
        if diagnose
        else r"Sources are distinct media access control \(MAC\) addresses on Ethernet frames\. "
        r"In the second minute some devices stopped sending and a test introduced "
        r"approved addresses on both ports\. "
        r"The table rows show new addresses learned that minute and how many matched "
        r"the approved list\. Which observation supports a suspected MAC flood beyond the test\?"
    )
    _, rows = _question(
        item,
        question,
        r"[A-Z][a-z]+(?: [a-z]+)* switch · one-minute counts by port",
    )
    if len(rows) != 6 or [r.fields["process"] for r in rows] != ["frames"] * 4 + ["table"] * 2:
        raise ValueError("expected two minutes of frame counts followed by two table summaries")
    start = rows[0].time
    end = start + timedelta(minutes=1)
    counts = {}
    for row in rows[:4]:
        match = _read(
            rf"port=({_POS}) total=({_POS}) sources=({_POS})",
            row.fields["message"],
            f"frame counts in row {row.number}",
        )
        port, frames, sources = map(int, match.groups())
        if row.time not in (start, end) or (port, row.time) in counts or sources > frames:
            raise ValueError(f"invalid frame sample in row {row.number}")
        counts[port, row.time] = sources

    unexplained = {}
    gains = {}
    for row in rows[4:]:
        match = _read(
            rf"port=({_POS}) new=({_POS}) approved=({_POS})",
            row.fields["message"],
            f"table counts in row {row.number}",
        )
        port, new, approved = map(int, match.groups())
        if port in gains or (port, start) not in counts or (port, end) not in counts:
            raise ValueError(f"expected two samples and one table summary for port {port}")
        growth = counts[port, end] - counts[port, start]
        # Old sources can go quiet. Gross additions can exceed the net gain.
        if not end <= row.time < end + timedelta(minutes=1) or not (
            approved <= new <= counts[port, end] and 0 < growth <= new
        ):
            raise ValueError(f"inconsistent second-minute table on port {port}")
        gains[port] = growth
        if new > approved:
            if diagnose and approved >= growth:
                raise ValueError("the test alone could account for the net gain")
            unexplained[port] = (growth, new - approved)
    if len(unexplained) != 1:
        raise ValueError("expected one port with growth beyond the approved test")

    if diagnose:
        (suspect,) = unexplained
        return _diagnoses(item, gains, suspect)

    options = _choices(
        item,
        rf"Port ({_POS}) had a net gain of ({_PRINTED}) sources and ({_PRINTED}) "
        r"unapproved new entries\.",
    )
    flags = []
    for option in options:
        port, growth, outside = (int(s.replace(",", "")) for s in option.groups())
        if port not in gains:
            raise ValueError(f"unknown port in option {option[0]!r}")
        flags.append(unexplained.get(port) == (growth, outside))
    return flags


@hook("logs.alert-response")
def alert_response(item: ParsedItem) -> list[bool]:
    """Match time and source, requiring a NIPS alert when the blocker acted on its own."""
    own_alert = "its own alert" in item.stem_text
    prompt = (
        r"One system acted on its own alert about source (?P<source>[A-Z]) by blocking "
        rf"that source exactly (?P<delay>{_POS}) seconds later\. Which alert prompted the block\?"
        if own_alert
        else rf"One of these systems blocked a source exactly (?P<delay>{_POS}) seconds "
        r"after the alert that triggered the block\. Which alert and response "
        r"explain why packets from source (?P<source>[A-Z]) stopped arriving\?"
    )
    question, rows = _question(
        item,
        r"A network intrusion detection system \(NIDS\) and a network intrusion prevention "
        r"system \(NIPS\) both alert staff\. " + prompt,
        rf"{_ORG}· combined alert and response log",
    )
    source = question["source"]
    alerts = {}
    blocks = []
    for row in rows:
        process = row.fields["process"]
        message = row.fields["message"]
        if process == "response":
            target = _read(r"blocked source=([A-Z])", message, "block")[1]
            if target == source:
                blocks.append(row.time)
        elif process in {"NIDS", "NIPS"}:
            target = _read(r"alert source=([A-Z])", message, "alert")[1]
            alerts[str(row.number)] = (process, target, row.time)
        else:
            raise ValueError(f"unknown event in row {row.number}")
    if len(blocks) != 1 or {sensor for sensor, _, _ in alerts.values()} != {"NIDS", "NIPS"}:
        raise ValueError("expected one block of the named source and alerts from both sensors")
    trigger = blocks[0] - timedelta(seconds=int(question["delay"]))
    # In the older paired claims the alert and the block can come from different systems.
    matches = [
        n
        for n, (sensor, src, time) in alerts.items()
        if src == source and time == trigger and (not own_alert or sensor == "NIPS")
    ]
    if len(matches) != 1:
        raise ValueError("expected one eligible alert with matching time and source")
    claim = rf"The (NIDS|NIPS) alert in row ({_POS})"
    if not own_alert:
        claim += r" led to a block by the (?P<blocker>NIDS|NIPS)\."
    flags = []
    for option in _choices(item, claim):
        sensor, number = option[1], option[2]
        if number not in alerts or alerts[number][0] != sensor:
            raise ValueError(f"option cites the wrong alert or sensor in {option[0]!r}")
        flags.append(number == matches[0] and (own_alert or option["blocker"] == "NIPS"))
    return flags
