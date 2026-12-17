"""Inert evidence only. All credentials, account names and submitted data are omitted."""

import re
from datetime import time
from random import Random

from apcy.drills.model import Drill, Solution, require, unique
from apcy.verify.helpers import indicators, logs


def login_log(rng: Random) -> str:
    base = f"{rng.randrange(24):02}:{rng.randrange(60):02}"
    start = rng.randrange(5, 36)
    end = start + rng.randrange(10, 20)
    large, small = rng.randrange(4, 7), rng.randrange(1, 4)
    main, other = rng.sample(range(1, 255), 2)
    network = f"10.42.{rng.randrange(1, 255)}."
    origin = rng.choice(("common", "common", "leaked", "preset"))
    common_mark, *marks = rng.sample(range(10, 100), large + small + 4)
    slots = rng.sample(range(10, 100), len(marks))
    events = [(main, origin)] * large + [(other, "unknown")] * small + [(other, "success")]
    rng.shuffle(events)
    events = [(other, "unknown"), *events, (main, "unknown")]
    seconds = sorted(rng.sample(range(start + 1, end), large + small - 1))
    lines = [f"Window {base}:{start:02} through {base}:{end:02}"]
    for i, (second, (source, label)) in enumerate(
        zip([start - 1, start, *seconds, end, end + 1], events, strict=True)
    ):
        row = f"Jun 14 {base}:{second:02} desk-01 login: "
        if label == "success":
            row += f"Accepted from {network}{source} slot {slots[i]}"
        else:
            mark = common_mark if label == "common" else marks[i]
            row += f"Failed from {network}{source} slot {slots[i]} mark {mark} {label}"
        lines.append(row)
    return "\n".join(lines)


def count_failures(text: str) -> Solution:
    header, *lines = text.splitlines()
    match = re.fullmatch(r"Window (\d\d:\d\d:\d\d) through (\d\d:\d\d:\d\d)", header)
    require(match is not None, "invalid window")
    start, end = map(time.fromisoformat, match.groups())
    rows = logs.parse_rows(lines, "auth_log")
    require(start < end and len({row.time.date() for row in rows}) == 1, "ambiguous time span")
    failures = logs.select(rows, "Failed from ")
    selected = logs.select(failures, window=(start, end))
    require(
        len(selected) < len(failures) and logs.count_matching(rows, "Accepted", (start, end)) > 0,
        "window and outcome must both matter",
    )
    counts = logs.group_by(selected, "source")
    require(len(counts) == 2 and sum(counts.values()) == len(selected), "need two sources")
    require(counts.keys() == logs.group_by(rows, "source").keys(), "source outside window only")
    source = unique(logs.top(counts))
    peak = logs.select(selected, logs.FieldEquals("source", source))
    pattern, reason = unique(indicators.login_patterns(peak))
    summary = ", ".join(f"{address} = {count}" for address, count in counts.items())
    return Solution(f"{summary} — {pattern}", reason)


def request_log(rng: Random) -> str:
    route = rng.choice(("shelf", "search", "index", "catalog", "returns"))
    field = rng.choice(("term", "section", "code", "label"))
    marker = rng.choice(("[QUOTE][DB-WORD]", "[SCRIPT-TAG]", "", ""))
    if marker.startswith("[QUOTE]") and rng.randrange(2):
        marker = "[DB-WORD][QUOTE]"
    limit = rng.choice((256, 512, 1024))
    size = rng.randint(60, limit)
    if not marker:
        if rng.randrange(2):
            route += "/[PARENT]" * rng.randint(1, 3) + "/[TEXT]"
        else:
            size = limit * rng.randrange(4, 17)
    term = rng.choice((f"[TEXT]{marker}", f"{marker}[TEXT]"))
    stamp = f"{rng.randrange(1, 29):02}/Jun/2026:{rng.randrange(24):02}:{rng.randrange(60):02}:00"
    request = f"GET /{route}?{field}={term} HTTP/1.1"
    return (
        f"Request bytes {size}   Expected limit {limit}\n"
        f'[{stamp}] "{request}" 400 {rng.randrange(120, 800)}'
    )


def classify(text: str) -> Solution:
    info, line = text.splitlines()
    sizes = re.fullmatch(r"Request bytes ([1-9]\d*)   Expected limit ([1-9]\d*)", info)
    require(sizes is not None, "missing request lengths")
    size, limit = map(int, sizes.groups())
    row = logs.parse_row(line, "web_log_compact")
    require(
        bool(
            re.fullmatch(
                r"GET /[a-z]+(?:/\[(?:PARENT|TEXT)\])*\?[a-z]+="
                r"(?:\[(?:TEXT|QUOTE|DB-WORD|SCRIPT-TAG)\])+ HTTP/1\.1",
                row.fields["request"],
            )
        ),
        "request must contain only redacted tokens",
    )
    pattern = unique(indicators.request_patterns(row, size, limit))
    evidence = re.findall(r"\[(?!TEXT\])[A-Z-]+\]", row.fields["path"])
    reason = " and ".join(evidence) if evidence else f"{size} bytes > {limit} bytes."
    return Solution(pattern, reason)


RECORDS = {
    "login-window": Drill(
        "Count failures and interpret a burst",
        "Count failed logins for each source inside the window, including both endpoints. "
        "Report sources in order of first counted failure. For the busiest source, choose "
        "password spraying or credential stuffing.\n\n"
        "Slots stand for distinct accounts. Equal marks mean the same submitted password "
        "within this example. A separate review marked common guesses as common, stolen "
        "pairs as leaked and factory pairs as preset. These categories are exclusive. "
        "Unknown means the review had no evidence. No credentials are shown.",
        login_log,
        count_failures,
    ),
    "request-class": Drill(
        "Read a redacted request",
        "Which attempt does each record suggest? Choose SQL injection, cross-site scripting, "
        "directory traversal or buffer overflow. The records show indicators only.\n\n"
        "Only plain text is expected. Brackets in the request replace ordinary text (TEXT), "
        "a quotation mark (QUOTE), a database keyword (DB-WORD), a browser script tag "
        "(SCRIPT-TAG) or a path step up one level (PARENT). Compare the original request "
        "size with the stated byte limit. The final two numbers in the log are response "
        "status and response bytes.",
        request_log,
        classify,
    ),
}
