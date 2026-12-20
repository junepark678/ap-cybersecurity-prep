"""Fictional sign-in and request records for defensive log interpretation."""

import re
from datetime import time
from random import Random

from apcy.drills.files import USERS
from apcy.drills.model import Drill, Solution, require, unique
from apcy.verify.helpers import indicators, logs


def login_log(rng: Random) -> str:
    base = f"{rng.randrange(24):02}:{rng.randrange(60):02}"
    start = rng.randrange(3, 32)
    end = start + rng.randrange(16, 25)
    network = rng.choice(("10.42.", "172.25.")) + f"{rng.randrange(1, 255)}."
    sources = [network + str(host) for host in rng.sample(range(1, 255), 2)]
    sizes = rng.sample(range(4, 8), 2)
    contexts = rng.sample(
        [
            indicators.UNKNOWN,
            indicators.UNKNOWN,
            indicators.COMMON,
            indicators.STOLEN,
            indicators.FACTORY,
        ],
        2,
    )
    events = []
    lines = [f"Window {base}:{start:02} through {base}:{end:02}"]
    for source, count, context in zip(sources, sizes, contexts):
        accounts = rng.sample(USERS, count)
        if context == indicators.UNKNOWN and rng.randrange(2):
            accounts = [accounts[0]] * count
        events.extend(("Failed", source, user) for user in accounts)
        lines.append(f"Context for {source} — {context}")
    rng.shuffle(events)
    events.insert(
        rng.randrange(1, len(events)), ("Accepted", rng.choice(sources), rng.choice(USERS))
    )
    seconds = sorted(rng.sample(range(start + 1, end), len(events) - 2))
    events.insert(0, ("Failed", rng.choice(sources), rng.choice(USERS)))
    events.append(("Failed", rng.choice(sources), rng.choice(USERS)))
    timed = zip([start - 1, start, *seconds, end, end + 1], events, strict=True)
    for row, (second, (status, source, user)) in enumerate(timed, 1):
        lines.append(
            f"{row} - Jun 14 {base}:{second:02} desk-01 login: "
            f"{status} password for {user} from {source}"
        )
    return "\n".join(lines)


def count_failures(text: str) -> Solution:
    header, first, second, *lines = text.splitlines()
    match = re.fullmatch(r"Window (\d\d:\d\d:\d\d) through (\d\d:\d\d:\d\d)", header)
    require(match is not None, "invalid window")
    start, end = map(time.fromisoformat, match.groups())
    context = {}
    for note in (first, second):
        fields = re.fullmatch(r"Context for (\S+) — (.+)", note)
        require(fields is not None, "missing independent context")
        context[fields[1]] = fields[2]
    rows = logs.parse_rows(lines, "auth_log")
    require(start < end and len({row.time.date() for row in rows}) == 1, "ambiguous time span")
    failures = logs.select(rows, "Failed password for ")
    selected = logs.select(failures, window=(start, end))
    require(
        len(selected) < len(failures) and logs.count_matching(rows, "Accepted", (start, end)) > 0,
        "window and outcome must both matter",
    )
    counts = logs.group_by(selected, "source")
    require(len(counts) == 2 and sum(counts.values()) == len(selected), "need two sources")
    require(counts.keys() == logs.group_by(rows, "source").keys() == context.keys(), "bad sources")
    peak = unique(logs.top(counts))
    patterns = {}
    for source in counts:
        burst = logs.select(selected, logs.FieldEquals("source", source))
        patterns[source] = unique(indicators.login_patterns(burst, context[source]))
    require(len({label for label, _ in patterns.values()}) == 2, "both patterns are the same")
    pattern, reason = patterns[peak]
    summary = ", ".join(f"{address} = {count}" for address, count in counts.items())
    return Solution(f"{summary} — {peak} — {pattern}", reason)


WORDS = ("poetry", "maps", "comets", "soil", "birds", "baking", "weaving", "tides", "puzzles")
ROUTES = ("shelf", "search", "index", "catalog", "returns")
FIELDS = ("term", "section", "code", "label")
TOKENS = (*WORDS, *indicators.QUOTES, *indicators.KEYWORDS, "<script>")
EVIDENCE = {
    "sql": ("SQL injection", "quote and database keyword"),
    "tag": ("cross-site scripting", "script tag"),
    "parent": ("directory traversal", "parent step in a GET request"),
}
EVIDENCE_TASK = "Name the field and cite the clue that supports suspected {}."
SIZE_TASK = (
    "Is the original request below, at or above the oversized cutoff? "
    "Give the difference in bytes."
)


def request_log(rng: Random) -> str:
    route = "/" + rng.choice(ROUTES)
    method = rng.choice(("GET", "POST"))
    tokens = rng.sample(WORDS, rng.randint(1, 3))
    size = rng.randrange(180, indicators.NORMAL_LIMIT)
    shape = rng.choice(("sql", "tag", "parent", "size", "plain"))
    if shape == "sql":
        tokens.extend((rng.choice(indicators.QUOTES), rng.choice(indicators.KEYWORDS)))
    elif shape == "tag":
        tokens.append("<script>")
    elif shape == "parent":
        method = "GET"
        route += "/.." * rng.randint(1, 3) + "/[omitted]"
    elif shape == "size":
        size = rng.randint(indicators.OVERSIZED, 24000)
    rng.shuffle(tokens)
    stamp = f"{rng.randrange(1, 29):02}/Jun/2026:{rng.randrange(24):02}:{rng.randrange(60):02}:00"
    task = SIZE_TASK
    if shape in EVIDENCE:
        label, _ = EVIDENCE[shape]
        task = EVIDENCE_TASK.format(label)
    return (
        f'[{stamp}] "{method} {route} HTTP/1.1" '
        f"{rng.choice((200, 400))} {rng.randrange(120, 800)}\n"
        f"field={rng.choice(FIELDS)} value=[{', '.join(tokens)}] request_bytes={size}\n\n"
        f"{task}"
    )


def classify(text: str) -> Solution:
    body, _, task = text.partition("\n\n")
    line, info = body.splitlines()
    row = logs.parse_row(line, "web_log_compact")
    path = row.fields["path"]
    method = row.fields["method"]
    route = re.fullmatch(r"/([a-z]+)(?:(?:/\.\.){1,3}/\[omitted\])?", path)
    require(route is not None and route[1] in ROUTES, "unrecognized or unredacted route")
    require(method == "GET" or (method == "POST" and ".." not in path), "invalid method")
    fields = re.fullmatch(r"field=(\w+) value=\[([^\]]+)\] request_bytes=([1-9]\d*)", info)
    require(fields is not None and fields[1] in FIELDS, "invalid review fields")
    tokens = fields[2].split(", ")
    require(all(token in TOKENS for token in tokens), "only isolated review tokens allowed")
    size = int(fields[3])
    label, reason = unique(indicators.request_patterns(row, tokens, size))
    # Omit the time, response and precise byte count within each size class.
    identity = f"{method} {path} {sorted(tokens)} {size >= indicators.OVERSIZED}"
    if task == SIZE_TASK:
        require(
            label in ("no indicator", "buffer overflow"), "size task needs a size or plain case"
        )
        delta = size - indicators.OVERSIZED
        relation = "at"
        if delta < 0:
            relation = "below"
        elif delta > 0:
            relation = "above"
        if label == "buffer overflow":
            reason = "Check whether the program writes past a buffer when handling that input."
        return Solution(
            f"{abs(delta):,} bytes — {relation} the cutoff",
            f"Compare request_bytes ({size:,}) with {indicators.OVERSIZED:,}. "
            f"The first line gives response bytes. {reason}",
            identity,
        )
    require(task == EVIDENCE_TASK.format(label), "task does not match the evidence")
    clue = unique(clue for suspicion, clue in EVIDENCE.values() if suspicion == label)
    field = "request path" if label == "directory traversal" else f"{fields[1]} value"
    return Solution(f"{field} — {clue}", reason, identity)


# The review format permits a lone tag, separated tokens and truncated paths only.
NOT_INERT = re.compile(
    r"</script|<script(?!>)|<script>(?!, |\])|javascript:|\bon(?:error|load|click)\s*="
    r"|(?-i:\b(?:UNION|SELECT|DROP|INSERT|DELETE|EXEC)\b)|;\s*--"
    r"|\.\./(?!\.\./|\[omitted\])",
    re.IGNORECASE,
)


def inert_errors(text: str) -> list[str]:
    return [f"unexpected input fragment {match[0]!r}" for match in NOT_INERT.finditer(text)]


RECORDS = {
    "login-window": Drill(
        "Count failures and interpret a burst",
        "Count failed logins per source inside the window, including both endpoints. "
        "List sources in order of first counted failure. Name the busiest source and "
        "the pattern its failures suggest.\n\n"
        "Each context note supplies separate facts about that source’s in-window failures. "
        "The log alone cannot reveal the passwords or their origin. For this exercise a "
        "burst means at least four failures within 30 seconds.\n\n"
        "- One account with no further evidence suggests online guessing.\n"
        "- Four or more accounts with one common password suggest password spraying.\n"
        "- Four or more accounts with distinct stolen or factory pairs suggest credential "
        "stuffing, even when the attempts are close together.\n"
        "- For multiple accounts with no further evidence, report insufficient evidence.",
        login_log,
        count_failures,
        (
            "LO-4.2.B",
            "EK-4.2.B.4",
            "EK-4.2.B.5",
            "LO-4.4.D",
            "EK-4.4.D.1",
            "EK-4.4.D.3",
            "EK-4.4.D.4",
        ),
    ),
    "request-class": Drill(
        "Read a redacted request",
        "Answer the question below each record. For a suspected attempt, cite the field "
        "and the clue. For a size check, compare the original request with the oversized "
        "cutoff. The evidence can suggest an attempt. "
        "Confirming success requires more evidence.\n\n"
        "The first line shows method, redacted path, protocol, response status and response "
        "bytes. The review below it lists separate tokens from a plain-text field and the "
        "original request size. Parent steps end at [omitted]. Ordinary requests here stay "
        f"below {indicators.NORMAL_LIMIT:,} bytes. A request of {indicators.OVERSIZED:,} "
        "bytes or more is oversized.",
        request_log,
        classify,
        ("LO-5.6.E", "EK-5.6.E.1", "EK-5.6.E.2", "EK-5.6.E.3", "EK-5.6.E.4"),
    ),
}
