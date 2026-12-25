"""Topic 5.6: port of the redacted request drill.

The drill draws each record and supplies the key; solvers/topic_5_6.py proves it from the print.
"""

from __future__ import annotations

import re
from random import Random

from apcy.drills.records import EVIDENCE, RECORDS, SIZE_TASK
from apcy.trainer import distract
from apcy.trainer.template import Draft, Template, code, paragraph
from apcy.trainer.templates.cy._drill import drawn, ranked
from apcy.trainer.templates.cy.solvers import topic_5_6 as solvers
from apcy.verify.helpers import indicators, logs

SKILL = "cy-5-6"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

ATTACKS = {
    "SQL injection": "SQL injection shows a quote character together with a database keyword.",
    "cross-site scripting": "Cross-site scripting puts a script tag into the value.",
    "directory traversal": "Directory traversal climbs with .. steps in the path of a GET request.",
    "buffer overflow": "A buffer overflow attempt shows as a request at or above the "
    "oversized cutoff.",
    "no indicator": "One part of this record does point to an attack.",
}
RECORD_NOTE = (
    "The first line shows the method, redacted path, response status and response bytes. The "
    "second shows separate tokens from a text field and the size of the original request."
)


def _shown(label: str) -> str:
    if label == "no indicator":
        return "No sign of these attacks"
    return label if label == "SQL injection" else label.capitalize()


def _record(text: str):
    body, _, task = text.partition("\n\n")
    line, info = body.splitlines()
    return body, line, info, task


def _misdistances(size: int, response: int) -> tuple[list, list]:
    """Wrong distances from the oversized cutoff as (bytes, feedback): misreadings, then slips
    in the subtraction for when those are all on one side."""
    cutoff, normal = indicators.OVERSIZED, indicators.NORMAL_LIMIT
    amount = abs(cutoff - size)
    misread = [
        (abs(cutoff - response), "This uses the response size, not request_bytes."),
        (abs(size - normal), f"{normal:,} is the ordinary limit, not the oversized cutoff."),
        (size, "That is the size of the request itself, not its distance from the cutoff."),
        (cutoff + size, "This adds the two sizes. A distance is their difference."),
    ]
    slips = [
        (amount + slip, f"Check the subtraction of {size:,} and {cutoff:,}.")
        for slip in (-1000, -100, 100, 1000)
        if amount + slip > 0
    ]
    return misread, slips


def _size(rng: Random) -> Draft:
    rank = rng.randint(1, 4)  # of the key's distance among the four offered
    cutoff = indicators.OVERSIZED

    def sizes(text: str) -> tuple[int, int]:
        _, line, info, _ = _record(text)
        return int(info.rsplit("=", 1)[1]), int(line.rsplit(" ", 1)[1])

    def fits(text: str, _) -> bool:
        if not text.endswith(SIZE_TASK):
            return False
        size, response = sizes(text)
        return ranked(rng, rank, abs(cutoff - size), *_misdistances(size, response)) is not None

    # The drill's solver reports the task in its answer, so filter on the text.
    text, solution = drawn(rng, RECORDS["request-class"], fits)
    body = _record(text)[0]
    size, response = sizes(text)
    amount, relation = re.fullmatch(
        r"([\d,]+) bytes — (below|at|above) the cutoff", solution.answer
    ).groups()
    amount = int(amount.replace(",", ""))

    def claim(gap: int, way: str) -> str:
        return f"{gap:,} bytes {way} the cutoff"

    # With the key, two options say above and two below, so neither has a majority.
    same = "below" if relation == "below" else "above"
    other = "above" if same == "below" else "below"
    ways = rng.sample((same, other, other), 3)
    wrong = ranked(rng, rank, amount, *_misdistances(size, response))
    mistakes = [
        (
            claim(gap, way),
            feedback
            if way == same
            else f"{feedback} Check which is larger, the request size or {cutoff:,}.",
        )
        for (gap, feedback), way in zip(wrong, ways)
    ]
    return Draft(
        stem=[
            paragraph(RECORD_NOTE),
            code(body),
            paragraph(
                f"Ordinary requests here stay below {indicators.NORMAL_LIMIT:,} bytes, and a "
                f"request of {cutoff:,} bytes or more is oversized. How far is this request from "
                "the oversized cutoff?"
            ),
        ],
        answer=distract.choices(
            claim(amount, relation),
            mistakes,
            why=f"request_bytes is {size:,}, which is {amount:,} from {cutoff:,}.",
        ),
        explanation=f"request_bytes is {size:,} and the cutoff is {cutoff:,}: "
        f"{claim(amount, relation)}.",
        identity=f"size {size} {response}",
    )


def _indicated(body: str) -> tuple[str, str]:
    """The drill's reading of a record: the attack it points to, and why."""
    line, info = body.splitlines()
    row = logs.parse_row(line, "web_log_compact")
    fields = re.fullmatch(r"field=(\w+) value=\[([^\]]+)\] request_bytes=(\d+)", info)
    found = indicators.request_patterns(row, fields[2].split(", "), int(fields[3]))
    if len(found) != 1:
        raise ValueError(f"the record does not point to one thing: {found}")
    return found[0]


def _attack(rng: Random) -> Draft:
    # Draw the kind first, so that ordinary records do not swamp the attacks.
    wanted = rng.choice(list(ATTACKS))

    def keep(text: str, _) -> bool:
        return _indicated(_record(text)[0])[0] == wanted

    text, solution = drawn(rng, RECORDS["request-class"], keep)
    body = _record(text)[0]
    label, reason = _indicated(body)
    others = [name for name in ATTACKS if name != label and name != "no indicator"]
    rng.shuffle(others)
    if label != "no indicator" and len(others) == 3:
        others = [*others[:2], "no indicator"]
    mistakes = [(_shown(name), ATTACKS[name]) for name in others]
    return Draft(
        stem=[
            paragraph(RECORD_NOTE),
            code(body),
            paragraph(
                f"Ordinary requests here stay below {indicators.NORMAL_LIMIT:,} bytes, and a "
                f"request of {indicators.OVERSIZED:,} bytes or more is oversized. What does this "
                "record point to?"
            ),
        ],
        answer=distract.choices(_shown(label), mistakes, why=reason),
        explanation=f"{reason} This suggests an attempt; it does not show that one succeeded.",
        identity=solution.identity,
    )


def _evidence(rng: Random) -> Draft:
    wanted = rng.choice([label for label, _ in EVIDENCE.values()])

    def keep(text: str, _) -> bool:
        task = _record(text)[3]
        return task != SIZE_TASK and wanted in task

    text, solution = drawn(rng, RECORDS["request-class"], keep)
    body, _, info, _ = _record(text)
    field = re.match(r"field=(\w+)", info)[1]
    location, clue = solution.answer.split(" — ")
    elsewhere = "request path" if location != "request path" else f"{field} value"

    def claim(where: str, what: str) -> str:
        return f"The {where}: {what}"

    clues = [other for _, other in EVIDENCE.values() if other != clue]
    mistakes = [
        (claim(elsewhere, clue), f"Look again: that clue is in the {location}."),
        (claim(location, clues[0]), f"The record has no {clues[0]}."),
        (claim(location, clues[1]), f"The record has no {clues[1]}."),
        (claim(elsewhere, clues[0]), f"The record has no {clues[0]}."),
    ]
    return Draft(
        stem=[
            paragraph(RECORD_NOTE),
            code(body),
            paragraph("Which part of this record, and which clue in it, points to an attack?"),
        ],
        answer=distract.choices(
            claim(location, clue), mistakes, why=f"It is there, in the {location}."
        ),
        explanation=f"The {location} holds the clue: {clue}.",
        identity=solution.identity,
    )


def request(rng: Random, level: str) -> Draft:
    return {"easy": _size, "medium": _attack, "hard": _evidence}[level](rng)


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        request,
        solvers.request,
        est_seconds=60,
        lo=("5.6.E",),
        code="3.D",
        drill="request-class",
        author=AUTHOR,
    )
]
