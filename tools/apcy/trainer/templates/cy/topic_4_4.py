"""Topic 4.4: port of the login window drill.

The drill draws each log and supplies the key; solvers/topic_4_4.py proves it from the print.
"""

from __future__ import annotations

import re
from datetime import time
from random import Random

from apcy.drills.records import RECORDS
from apcy.trainer import distract
from apcy.trainer.template import Draft, Numeric, Template, bullets, log, paragraph
from apcy.trainer.templates.cy._drill import drawn
from apcy.trainer.templates.cy.solvers import topic_4_4 as solvers
from apcy.verify.helpers import logs

SKILL = "cy-4-4"

PATTERNS = ("Online guessing", "Password spraying", "Credential stuffing", "Insufficient evidence")
RULES = (
    "One account and no further evidence: online guessing.",
    "Four or more accounts tried with one common password: password spraying.",
    "Four or more accounts tried with distinct stolen or factory pairs: credential stuffing.",
    "Several accounts and no further evidence: insufficient evidence.",
)
WHY_NOT = {
    "Online guessing": "Online guessing keeps trying passwords for one account.",
    "Password spraying": "Spraying tries one common password on many accounts, and the note "
    "for this source must say so.",
    "Credential stuffing": "Stuffing replays distinct stolen or factory pairs, and the note "
    "for this source must say so.",
    "Insufficient evidence": "The accounts and the note for this source are enough to decide.",
}


def _plural(count: int) -> str:
    return f"{count} failure" if count == 1 else f"{count} failures"


def login(rng: Random, level: str) -> Draft:
    text, solution = drawn(rng, RECORDS["login-window"], lambda *_: True)
    header, first, second, *lines = text.splitlines()
    start, end = map(time.fromisoformat, header.removeprefix("Window ").split(" through "))
    rows = logs.parse_rows(lines, "auth_log")
    failures = logs.select(rows, "Failed password for ")
    inside = logs.group_by(logs.select(failures, window=(start, end)), "source")
    whole = logs.group_by(failures, "source")
    accepted = logs.select(rows, "Accepted", window=(start, end))
    counted, busiest, pattern = re.fullmatch(r"(.+) — (\S+) — (.+)", solution.answer).groups()
    counts = {s: int(n) for s, n in (part.split(" = ") for part in counted.split(", "))}
    quiet = next(source for source in counts if source != busiest)
    record = log([line.split(" - ", 1)[1] for line in lines])
    window = paragraph(f"The window runs from {start} to {end}, both ends included.")
    facts = bullets([first, second])

    if level == "easy":
        source = rng.choice(list(counts))
        key = counts[source]
        by_clock = [row for row in failures if row.fields["message"].endswith(f"from {source}")]
        ends = sum(row.clock in (start, end) for row in by_clock)
        mistakes = [
            (str(len(by_clock)), "This also counts failures outside the window."),
            (str(key - ends), "Both ends of the window are included."),
            (
                str(key + sum(r.fields["message"].endswith(f"from {source}") for r in accepted)),
                "An Accepted line is not a failure.",
            ),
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
        ends = sum(
            row.fields["message"].endswith(f"from {busiest}") and row.clock in (start, end)
            for row in failures
        )
        with_accepted = inside[busiest] + sum(
            row.fields["message"].endswith(f"from {busiest}") for row in accepted
        )
        mistakes = [
            (claim(quiet, inside[quiet]), "The other source has more failures in the window."),
            (claim(busiest, whole[busiest]), "This counts a failure outside the window."),
            (claim(busiest, with_accepted), "An Accepted line is not a failure."),
            (claim(busiest, inside[busiest] - ends), "Both ends of the window are included."),
            (claim(quiet, whole[quiet]), "This source is not the busiest inside the window."),
            (claim(busiest, sum(inside.values())), "This counts the failures of both sources."),
            (claim(quiet, inside[busiest]), "That count belongs to the other source."),
            (claim(busiest, inside[quiet]), "That count belongs to the other source."),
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

    key = pattern.capitalize()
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
            why="It fits the accounts tried and the note for that source.",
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
        lo=("4.4.D", "4.2.B"),
        code="3.D",
        drill="login-window",
    )
]
