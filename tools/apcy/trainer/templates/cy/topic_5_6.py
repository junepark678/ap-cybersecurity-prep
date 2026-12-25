"""Topic 5.6: port of the redacted request drill.

The drill draws each record and supplies the key; solvers/topic_5_6.py proves it from the print.
"""

from __future__ import annotations

import re
from random import Random

from apcy.drills.records import EVIDENCE, RECORDS, SIZE_TASK
from apcy.trainer import distract
from apcy.trainer.template import Draft, Template, code, paragraph
from apcy.trainer.templates.cy._drill import drawn
from apcy.trainer.templates.cy.solvers import topic_5_6 as solvers
from apcy.verify.helpers import indicators, logs

SKILL = "cy-5-6"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

ATTACKS = {
    "SQL injection": "SQL injection puts pieces of a database command into a value, "
    "such as a quote or a keyword.",
    "cross-site scripting": "Cross-site scripting puts a script tag into the value.",
    "directory traversal": "Directory traversal climbs with .. steps in the path of a GET request.",
    "buffer overflow": "A buffer overflow attempt shows as a request at or above the "
    "oversized cutoff.",
    "no indicator": "One part of this record does point to an attack.",
}
# The drill's three clues, in words a student knows.
CLUES = {
    "quote and database keyword": "a quote and a database keyword",
    "script tag": "a script tag",
    "parent step in a GET request": "a step up to the parent folder (..) in a GET request",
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


def _rule_and(ask: str) -> str:
    return (
        f"Ordinary requests here stay below {indicators.NORMAL_LIMIT:,} bytes, and a request of "
        f"{indicators.OVERSIZED:,} bytes or more is oversized. {ask}"
    )


def _sized(rng: Random, oversized: bool) -> tuple[str, str, int, int, str]:
    """A record with no other sign: its two lines, request size, response size and status."""

    def fits(text: str, _) -> bool:
        _, _, info, task = _record(text)
        size = int(info.rsplit("=", 1)[1])
        return task == SIZE_TASK and (size >= indicators.OVERSIZED) == oversized

    text, _ = drawn(rng, RECORDS["request-class"], fits)
    body, line, info, _ = _record(text)
    status, response = line.rsplit(" ", 2)[1:]
    return body, info, int(info.rsplit("=", 1)[1]), int(response), status


def _oversized(rng: Random) -> Draft:
    """Easy: is the request oversized, and which number says so."""
    body, _, size, response, status = _sized(rng, rng.random() < 0.5)

    def claim(verdict: bool, number: str) -> str:
        return f"{'Yes' if verdict else 'No'}: {number}"

    asked = f"request_bytes is {size:,}"
    sent_back = f"the response is {response:,} bytes"
    reported = f"the status is {status}"
    truth = size >= indicators.OVERSIZED
    relation = "at least" if truth else "below"
    mistakes = [
        (claim(not truth, asked), f"{size:,} is {relation} {indicators.OVERSIZED:,}."),
        (claim(truth, sent_back), "The response size is what came back, not what was asked."),
        (claim(not truth, sent_back), "The limit is on the request, not on the response."),
        (claim(truth, reported), "A status code reports the result, not a size."),
        (claim(not truth, reported), "A status code reports the result, not a size."),
    ]
    return Draft(
        stem=[
            paragraph(RECORD_NOTE),
            code(body),
            paragraph(_rule_and("Is this request oversized, and which number settles it?")),
        ],
        answer=distract.choices(
            claim(truth, asked),
            mistakes,
            why=f"{size:,} is {relation} {indicators.OVERSIZED:,}.",
            rng=rng,  # "No" is shorter than "Yes", so a fixed three would give the key away
        ),
        explanation=f"request_bytes is the size of the request: {size:,}, which is {relation} "
        f"{indicators.OVERSIZED:,}.",
        identity=f"oversized {size} {response}",
    )


def _shows(rng: Random) -> Draft:
    """Easy: what in the record shows that the request is oversized."""
    body, info, size, response, status = _sized(rng, True)
    field = re.match(r"field=(\w+)", info)[1]
    words = len(info.split("[")[1].split("]")[0].split(", "))
    return Draft(
        stem=[
            paragraph(RECORD_NOTE),
            code(body),
            paragraph(_rule_and("This request is oversized. What in the record shows that?")),
        ],
        answer=distract.choices(
            f"request_bytes, {size:,}",
            [
                (
                    f"The response size, {response:,}",
                    "That is what came back, not the request.",
                ),
                (f"The status code, {status}", "A status code reports the result, not a size."),
                (
                    f"Request and response together, {size + response:,}",
                    "The limit is on the request alone.",
                ),
                (
                    f"The number of words in the {field} value, {words}",
                    "The limit counts bytes of the whole request, not words in one field.",
                ),
            ],
            why="request_bytes is the size of the request.",
            rng=rng,
        ),
        explanation=f"request_bytes is {size:,}, at least {indicators.OVERSIZED:,}.",
        identity=f"shows {size} {response}",
    )


def _which(rng: Random) -> Draft:
    """Easy: which of two requests breaks the limit."""
    over = rng.choice(((True, False), (False, True), (True, True), (False, False)))
    records = [_sized(rng, big) for big in over]
    names = {
        (True, False): "Request 1 alone",
        (False, True): "Request 2 alone",
        (True, True): "Both requests",
        (False, False): "Neither request",
    }
    sizes = " and ".join(f"{size:,}" for _, _, size, _, _ in records)
    why = f"The request_bytes values are {sizes}; the cutoff is {indicators.OVERSIZED:,}."
    return Draft(
        stem=[
            paragraph(RECORD_NOTE),
            code("\n".join(f"Request {n}\n{row[0]}" for n, row in enumerate(records, 1))),
            paragraph(_rule_and("Which of these requests is oversized?")),
        ],
        answer=distract.choices(
            names[over],
            [(name, why) for shape, name in names.items() if shape != over],
            why=why,
        ),
        explanation=why,
        identity=f"which {sizes}",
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
    size = body.rsplit("=", 1)[1]
    reason = reason.replace(f" {size} bytes", f" {int(size):,} bytes")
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
        explanation=reason
        if label == "no indicator"
        else f"{reason} This suggests an attempt; it does not show that one succeeded.",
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
    location, found = solution.answer.split(" — ")
    clue = CLUES[found]
    elsewhere = "request path" if location != "request path" else f"{field} value"

    def claim(where: str, what: str) -> str:
        return f"The {where}: {what}"

    clues = [CLUES[other] for _, other in EVIDENCE.values() if other != found]
    mistakes = [
        (claim(elsewhere, clue), f"Look again: that clue is in the {location}."),
        (claim(location, clues[0]), f"The record does not have {clues[0]}."),
        (claim(location, clues[1]), f"The record does not have {clues[1]}."),
        (claim(elsewhere, clues[0]), f"The record does not have {clues[0]}."),
        (claim(elsewhere, clues[1]), f"The record does not have {clues[1]}."),
    ]
    return Draft(
        stem=[
            paragraph(RECORD_NOTE),
            code(body),
            paragraph("Which part of this record, and which clue in it, points to an attack?"),
        ],
        answer=distract.choices(
            claim(location, clue), mistakes, why=f"It is there, in the {location}.", rng=rng
        ),
        explanation=f"The {location} holds the clue: {clue}.",
        identity=solution.identity,
    )


def request(rng: Random, level: str) -> Draft:
    if level == "easy":
        return rng.choice((_oversized, _shows, _which))(rng)
    return (_attack if level == "medium" else _evidence)(rng)


TEMPLATES = [
    Template(
        "t1",
        2,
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
