"""Topic 4.4: port of the login window drill.

The drill draws each log and supplies the key; solvers/topic_4_4.py proves it from the print.
"""

from __future__ import annotations

import re
from datetime import time
from random import Random
from types import SimpleNamespace

from apcy.drills.files import USERS
from apcy.drills.records import RECORDS
from apcy.trainer import distract
from apcy.trainer.template import (
    Draft,
    Numeric,
    Template,
    bullets,
    log,
    paragraph,
    plain_text,
)
from apcy.trainer.templates.cy._drill import drawn, local, ranked
from apcy.trainer.templates.cy.solvers import topic_4_4 as solvers
from apcy.verify.helpers import logs

SKILL = "cy-4-4"
# Unit 4's blocks, host and accounts in registry/scenarios.yaml.
ACCOUNTS = ("abanks", "sbenami", "fmoss", "ohrytsenko", "dpillai", "blohse", "mferrer", "oajayi")
NAMES = {
    "10.42.": "10.64.",
    "172.25.": "172.29.",
    "desk-01": "helpdesk-ws",
    **dict(zip(USERS, ACCOUNTS, strict=True)),
}
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

PATTERNS = ("Online guessing", "Password spraying", "Credential stuffing", "Insufficient evidence")
RULES = (
    "One account and no further evidence: online guessing.",
    "Four or more accounts tried with one common password: password spraying.",
    "Four or more accounts tried with distinct stolen or factory pairs: credential stuffing.",
    "Several accounts and no further evidence: insufficient evidence.",
)
WHY_NOT = {
    "Online guessing": "Online guessing keeps trying passwords for one account.",
    "Password spraying": "Spraying tries one common password on many accounts, and the context "
    "for this source must say so.",
    "Credential stuffing": "Stuffing replays distinct stolen or factory pairs, and the context "
    "for this source must say so.",
    "Insufficient evidence": "The accounts and the context for this source are enough to decide.",
}


def _plural(count: int) -> str:
    return f"{count} failure" if count == 1 else f"{count} failures"


def _tally(text: str, solution) -> SimpleNamespace:
    """The log's failures by source, inside the window and in all of it, and the drill's key."""
    header, first, second, *lines = text.splitlines()
    start, end = map(time.fromisoformat, header.removeprefix("Window ").split(" through "))
    rows = logs.parse_rows(lines, "auth_log")
    failures = logs.select(rows, "Failed password for ")
    counted, busiest, pattern = re.fullmatch(r"(.+) — (\S+) — (.+)", solution.answer).groups()
    counts = {s: int(n) for s, n in (part.split(" = ") for part in counted.split(", "))}
    return SimpleNamespace(
        lines=lines,
        facts=[first, second],
        start=start,
        end=end,
        failures=failures,
        inside=logs.group_by(logs.select(failures, window=(start, end)), "source"),
        whole=logs.group_by(failures, "source"),
        accepted=logs.select(rows, "Accepted", window=(start, end)),
        counts=counts,
        busiest=busiest,
        quiet=next(source for source in counts if source != busiest),
        pattern=pattern,
    )


def _from(rows, source: str) -> int:
    return sum(row.fields["message"].endswith(f"from {source}") for row in rows)


def _miscounts(t: SimpleNamespace) -> list[tuple[int, str]]:
    """Every (count, feedback) that a misreading of the log gives for the busiest source."""
    most, fewer = t.inside[t.busiest], t.inside[t.quiet]
    ends = sum(
        row.fields["message"].endswith(f"from {t.busiest}") and row.clock in (t.start, t.end)
        for row in t.failures
    )
    return [
        (fewer, "That is the count for the other source."),
        (t.whole[t.quiet], "That is the other source's count, with failures outside the window."),
        (t.whole[t.busiest], "This counts a failure outside the window."),
        (most + _from(t.accepted, t.busiest), "An Accepted line is not a failure."),
        (most - ends, "Both ends of the window are included."),
        (most + fewer, "This counts the failures of both sources."),
        (len(t.failures), "This counts every failure in the log, from both sources."),
    ]


@local(NAMES)
def login(rng: Random, level: str) -> Draft:
    # Medium: the rank of the key's count among the four offered, drawn before the log.
    rank = rng.randint(1, 4) if level == "medium" else 0

    def fits(text: str, solution) -> bool:
        if level != "medium":
            return True
        t = _tally(text, solution)
        return ranked(rng, rank, t.inside[t.busiest], _miscounts(t)) is not None

    text, solution = drawn(rng, RECORDS["login-window"], fits)
    t = _tally(text, solution)
    start, end, failures, inside = t.start, t.end, t.failures, t.inside
    counts, busiest, quiet = t.counts, t.busiest, t.quiet
    record = log([line.split(" - ", 1)[1] for line in t.lines])
    window = paragraph(f"The window runs from {start} to {end}, both ends included.")
    facts = bullets(t.facts)

    if level == "easy":
        source = rng.choice(list(counts))
        key = counts[source]
        by_clock = [row for row in failures if row.fields["message"].endswith(f"from {source}")]
        ends = sum(row.clock in (start, end) for row in by_clock)
        mistakes = [
            (str(len(by_clock)), "This also counts failures outside the window."),
            (str(key - ends), "Both ends of the window are included."),
            (str(key + _from(t.accepted, source)), "An Accepted line is not a failure."),
            (str(sum(counts.values())), "This counts both sources. Count only the one named."),
        ]
        return Draft(
            stem=[
                window,
                record,
                paragraph(f"How many failed logins from {source} fall inside the window?"),
            ],
            answer=Numeric(key, distract.near(str(key), mistakes)),
            explanation=(
                f"Count the lines that say Failed, come from {source} and carry a time inside "
                f"the window: {key}."
            ),
        )

    if level == "medium":

        def claim(source: str, count: int) -> str:
            return f"{source} with {_plural(count)}"

        key = claim(busiest, inside[busiest])
        # With the key, two options name each source, so the options do not say which it is.
        named = rng.sample((busiest, quiet, quiet), 3)
        fewer = f"{quiet} has {_plural(inside[quiet])} inside the window, fewer than {busiest}."
        mistakes = [
            (claim(source, count), feedback if source == busiest else fewer)
            for source, (count, feedback) in zip(
                named, ranked(rng, rank, inside[busiest], _miscounts(t))
            )
        ]
        return Draft(
            stem=[
                window,
                record,
                paragraph(
                    "Which source has the most failed logins inside the window, and how many?"
                ),
            ],
            answer=distract.choices(
                key, mistakes, why="Only Failed lines inside the window count, ends included."
            ),
            explanation=(
                f"Inside the window {busiest} has {inside[busiest]} failures and {quiet} has "
                f"{inside[quiet]}."
            ),
        )

    key = t.pattern.capitalize()
    return Draft(
        passage=[paragraph("Use these rules for a short burst of failures:"), bullets(RULES)],
        stem=[
            window,
            facts,
            record,
            paragraph("What do the failures of the busiest source inside the window suggest?"),
        ],
        answer=distract.choices(
            key,
            [(name, WHY_NOT[name]) for name in PATTERNS],
            why="It fits the accounts tried and the context for that source.",
            order="shuffle",
        ),
        explanation=f"The busiest source is {busiest}. {solution.reason}",
    )


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        login,
        solvers.login,
        est_seconds=90,
        lo=("4.4.D",),
        code="3.D",
        drill="login-window",
        author=AUTHOR,
    )
]


# Machine checks of the hand-written questions whose answer follows a printed rule. Each reads the
# printed question and works the rule through by itself.


def _blocks(q, kind: str) -> list[dict]:
    return [block for block in q.passage if block["type"] == kind]


def _option(q, pattern: str) -> str:
    """The one option whose text matches."""
    found = [i for i, content in q.options.items() if re.search(pattern, plain_text(content))]
    if len(found) != 1:
        raise ValueError(f"{len(found)} options match {pattern!r}")
    return found[0]


def _s17(q) -> str:
    """The one computer that does a job asked for, has room and lacks anomaly analysis."""
    wanted = re.search(r"running (\w+) or keeping (\w+ \w+)", plain_text(q.passage)).groups()
    (table,) = _blocks(q, "table")
    (name,) = [
        computer
        for computer, job, now in table["rows"]
        if any(word in job for word in wanted) and now == "signature"
    ]
    return _option(q, rf"(?i)^The {re.escape(name)}$")


def _s25(q) -> int:
    """Whole computers that fit what the servers leave of the budget."""
    text = plain_text(q.passage)
    budget = int(re.search(r"has \$(\d+) a month", text)[1])
    servers = int(re.search(r"its (\d+) servers", text)[1])
    hybrid = int(re.search(r"hybrid detection at \$(\d+)", text)[1])
    each = int(re.search(r"costs \$(\d+) a month for each other", text)[1])
    return (budget - servers * hybrid) // each


def _s26(q) -> str:
    """The action of the first rule that fits the sign-in; the rules are read from the top."""
    (rules,) = [block["items"] for block in _blocks(q, "list")]
    story = plain_text(q.passage).rsplit("\n", 1)[1]
    words = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5}
    failures = words[re.search(r"(\w+) times and then gets in", story)[1]]
    outside = "at home" in story
    for rule in rules:
        condition, _, action = rule.partition(": ")
        if found := re.search(r"after (\d+) or more failures", condition):
            fits = failures >= int(found[1])
        elif "outside the office" in condition:
            fits = outside
        else:
            fits = True
        if fits:
            wanted = {"page": "paged", "email": "emailed", "write": "written to the log"}
            return _option(q, wanted[action.split()[0]])
    raise ValueError("no rule fits")


def _s29(q) -> int:
    """Count the bursts that start before the time asked about, at the spacing the log shows."""
    (record,) = _blocks(q, "log")
    starts = []
    for row in record["rows"]:
        hour, minute, tries = re.match(r"(\d\d):(\d\d) (\d+) failures", row["text"]).groups()
        starts.append((60 * int(hour) + int(minute), int(tries)))
    (gap,) = {b[0] - a[0] for a, b in zip(starts, starts[1:])}
    hour, minute = map(int, re.search(r"by (\d\d):(\d\d)", plain_text(q.stem)).groups())
    first, tries = starts[0]
    return tries * len(range(first, 60 * hour + minute, gap))


def _s34(q) -> str:
    """The number of the one line in which a factory password was accepted."""
    (record,) = _blocks(q, "log")
    (number,) = [
        row["n"] for row in record["rows"] if re.search(r"accepted \(factory\)", row["text"])
    ]
    return _option(q, rf"^Line {number}$")


def _minutes(text: str) -> float:
    """``5 s``, ``4 min`` and ``never`` in minutes."""
    if text == "never":
        return float("inf")
    amount, unit = text.split()
    return int(amount) / 60 if unit == "s" else int(amount)


def _s35(q) -> str:
    """Which of signature, anomaly, both or neither flags every strain before its files are gone."""
    (table,) = _blocks(q, "table")
    flags = [
        (_minutes(gone), *map(_minutes, flagged.split(" / "))) for _, gone, flagged in table["rows"]
    ]
    setups = {
        "Signature matching on its own": lambda sig, anom: sig,
        "Anomaly analysis on its own": lambda sig, anom: anom,
        "The two run together": min,
    }
    good = [
        name
        for name, first in setups.items()
        if all(first(sig, anom) < gone for gone, sig, anom in flags)
    ]
    return _option(q, f"^{good[0] if good else 'Not one of these three'}$")


def _s38(q) -> str:
    """The one computer with a no in both of the rule's columns."""
    (table,) = _blocks(q, "table")
    (name,) = [computer for computer, holds, needs in table["rows"] if holds == needs == "no"]
    return _option(q, rf"(?i)^The {re.escape(name)}$")


def _s43(q) -> str:
    """The first rule that fits tries of one per account, all failed, from a new address."""
    (rules,) = [block["items"] for block in _blocks(q, "list")]
    story = plain_text(q.passage)
    each = 1 if "once each" in story else None
    failed = "Every try fails" in story
    leaver = "leavers" in story.split("\n")[0]
    for number, rule in enumerate(rules, 1):
        if "leavers list" in rule:
            fits = leaver
        elif found := re.match(r"(\d+) failures on one account", rule):
            fits = each >= int(found[1])
        elif rule.startswith("Success"):
            fits = not failed
        else:
            fits = True
        if fits:
            return _option(q, rf"^Rule {number}$")
    raise ValueError("no rule fits")


def _s44(q) -> str:
    """The device whose page is reachable from anywhere and keeps its factory password."""
    (devices,) = [block["items"] for block in _blocks(q, "list")]
    (name,) = [
        item.split(":")[0]
        for item in devices
        if "factory password" in item and "from anywhere" in item
    ]
    return _option(q, rf"(?i)^The {name.split()[-1]}’s admin page$")


CHECKS = {
    "s17": _s17,
    "s25": _s25,
    "s26": _s26,
    "s29": _s29,
    "s34": _s34,
    "s35": _s35,
    "s38": _s38,
    "s43": _s43,
    "s44": _s44,
}
