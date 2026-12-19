"""Read a dated controller log that ends with a separate test notice."""

import re
from datetime import datetime, timedelta
from itertools import pairwise

from apcy.verify.helpers import logs
from apcy.verify.items import ParsedItem, inline_text
from apcy.verify.registry import hook

_ZONE = r"zone=([a-z-]+) is the ([a-z ]+?)"
_CLOCK = r"((?:[01][0-9]|2[0-3]):[0-5][0-9])"


def _controller(item: ParsedItem) -> tuple[str, dict[str, str], str, list[logs.LogRow]]:
    if [b["type"] for b in item.stimulus] != ["paragraph", "log", "paragraph", "table"]:
        raise ValueError("expected the controller introduction, log and separate review")
    if (
        any(
            len(blocks) != 1 or blocks[0]["type"] != "paragraph"
            for blocks in (item.stem, *(o.blocks for o in item.options))
        )
        or len({o.text for o in item.options}) != 4
    ):
        raise ValueError("expected one question and four distinct answers in single paragraphs")
    (block,) = item.logs()
    caption = re.fullmatch(r"([a-z0-9-]+) controller log, ([0-9]+ [A-Z][a-z]+)", block.caption)
    if not caption or [n for n, _ in block.rows] != list(range(1, len(block.rows) + 1)):
        raise ValueError("check the controller caption and row numbers")
    host, date = caption.groups()
    intro = inline_text(item.stimulus[0]["text"])
    zones = re.findall(rf"{_ZONE}(?=, | and |\.)", intro)
    names = dict(zones)
    if (
        f"wireless controller {host} " not in intro
        or not zones
        or len(names) != len(zones)
        or len(set(names.values())) != len(zones)
    ):
        raise ValueError("expected the named controller and distinct zone identifiers and names")
    rows = logs.parse_rows(block.rows, family="system_log")
    day = datetime.strptime(f"2000 {date}", "%Y %d %B").date()
    if (
        len(rows) < 5
        or any(
            row.time.date() != day or row.fields["host"] != host or row.text[0].isdigit()
            for row in rows
        )
        or any(a.time > b.time for a, b in pairwise(rows))
    ):
        raise ValueError("expected events and a notice from one controller in time order")
    notice = re.fullmatch(
        rf"notice: approved interference test in zone=([a-z-]+) from {_CLOCK} to {_CLOCK}, "
        r"run by [a-z0-9_-]+; a test emitter will flood the zone's wireless frequencies "
        r"with a strong signal",
        rows[-1].fields["message"],
    )
    if (
        not notice
        or notice[1] not in names
        or not rows[-1].time.strftime("%H:%M") < notice[2] < notice[3]
    ):
        raise ValueError("expected a separate, upcoming wireless interference test")
    site = names.pop(notice[1])
    return intro, names, site, rows


@hook("logs.radio-evidence")
def radio_evidence(item: ParsedItem) -> list[bool]:
    question = re.fullmatch(
        rf"An analyst suspects deliberate radio interference\. Which zone shows the "
        rf"characteristic pattern in both the {_CLOCK} and {_CLOCK} reports, and how "
        r"conclusive is the evidence\?",
        item.stem_text,
    )
    if not question or question[1] >= question[2]:
        raise ValueError("expected two distinct summary times in order")
    intro, names, _, rows = _controller(item)
    summary = re.fullmatch(
        r"[A-Za-z ]+'s wireless controller ([a-z0-9-]+) writes a summary for each zone every "
        r"five minutes: how many devices tried to use the zone's access points, how many stayed "
        rf"connected and how many failed\. {_ZONE}, {_ZONE} and {_ZONE}\. "
        r"No scan of the wireless frequencies was run on ([0-9]+ [A-Z][a-z]+)\.",
        intro,
    )
    if not summary or len(names) != 2 or summary[8] != rows[0].time.strftime("%-d %B"):
        raise ValueError("expected three named zones and a dated statement of no frequency scan")
    summaries: dict[str, dict[str, bool]] = {}
    for row in rows[:-1]:
        m = re.fullmatch(
            r"zone=([a-z-]+) devices=([1-9][0-9]*) connected=([0-9]+) failed=([0-9]+)",
            row.fields["message"],
        )
        if not m or m[1] not in names or row.time.second or int(m[2]) != int(m[3]) + int(m[4]):
            raise ValueError(f"row {row.number}: invalid zone, time or device totals")
        summary = summaries.setdefault(row.time.strftime("%H:%M"), {})
        if m[1] in summary:
            raise ValueError(f"row {row.number}: duplicate zone report")
        summary[m[1]] = int(m[3]) == 0
    times = [datetime.strptime(t, "%H:%M") for t in summaries]
    if (
        not set(question.groups()) <= summaries.keys()
        or any(s.keys() != names.keys() for s in summaries.values())
        or any(b - a != timedelta(minutes=5) for a, b in pairwise(times))
    ):
        raise ValueError("expected paired five-minute summaries covering both requested times")
    affected = [z for z in names if all(summaries[t][z] for t in question.groups())]
    if len(affected) != 1:
        raise ValueError("expected one zone with complete loss at both times")
    answers = []
    for option in item.options:
        claim = re.fullmatch(
            r"The ([a-z ]+)\. (The two reports confirm the cause|"
            r"Confirmation requires a frequency scan for noise)\.",
            option.text,
        )
        if not claim or claim[1] not in names.values():
            raise ValueError(f"option {option.label}: expected a surveyed zone and conclusion")
        answers.append(claim[1] == names[affected[0]] and claim[2].startswith("Confirmation"))
    return answers


@hook("logs.radio-test")
def radio_test(item: ParsedItem) -> list[bool]:
    _, _, site, rows = _controller(item)
    question = re.fullmatch(
        r"In the ([a-z ]+), a tablet sends ([a-z ]+) to the wireless access point and receives "
        r"([a-z ]+) from it\. A desktop sends ([a-z ]+) over a separate cable\. Which transfers "
        r"will the test in row ([1-9][0-9]*) interrupt\?",
        item.stem_text,
    )
    if not question or question[1] != site or int(question[5]) != rows[-1].number:
        raise ValueError("expected the test site and notice row, two radio flows and a wired flow")
    wireless = {question[2], question[3]}
    flows = wireless | {question[4]}
    if len(flows) != 3 or any(" and " in flow for flow in flows):
        raise ValueError("expected three distinct transfers")
    answers = []
    for option in item.options:
        claim = re.fullmatch(
            r"([a-z ]+), while ([a-z ]+) get through|([a-z ]+, [a-z ]+) throughout the test",
            option.text.lower(),
        )
        if not claim:
            raise ValueError(f"option {option.label}: expected interrupted and unaffected flows")
        lost = re.split(", | and ", claim[1] or claim[3])
        kept = claim[2].split(" and ") if claim[2] else []
        if len(lost + kept) != 3 or set(lost + kept) != flows:
            raise ValueError(f"option {option.label}: account for each transfer once")
        answers.append(set(lost) == wireless)
    return answers
