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


CHECKS = {"s17": _s17}
