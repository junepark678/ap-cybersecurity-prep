"""Topic 3.4: ports of the packet trace and rule order drills.

The drill draws each rule table and supplies the key; solvers/topic_3_4.py proves it from the print.
"""

from __future__ import annotations

import re
from random import Random

from apcy.drills.model import Drill, Solution
from apcy.drills.network import NETWORK, POLICY
from apcy.trainer import distract
from apcy.trainer.template import Draft, Template, paragraph, table
from apcy.trainer.templates.cy._drill import drawn
from apcy.trainer.templates.cy.solvers import topic_3_4 as solvers
from apcy.verify.helpers import firewall as fw

SKILL = "cy-3-4"
ROWS = {"easy": 4, "medium": 5, "hard": 6}
HEADER = ("Rule", "Action", "Direction", "Protocol", "Port", "Source")
_ANSWER = re.compile(r"rule (\d+) — (Allow|Deny)")


def _verdict(number: int | str, action: str) -> str:
    return f"Rule {number}: {action.title()}"


def _rows(text: str) -> list[list[str]]:
    return [
        [cell.strip() for cell in line.strip("|").split("|")]
        for line in text.splitlines()
        if line.startswith("|") and line[2].isdigit()
    ]


def _blocks(text: str) -> list:
    """The drill's packet and rule table as blocks."""
    return [paragraph(f"Packet: {text.splitlines()[0]}"), table(HEADER, _rows(text))]


def _read(text: str) -> tuple[fw.Packet, list[fw.Rule]]:
    packet = fw.parse_packet(text.splitlines()[0], whole=True)
    return packet, fw.parse_rule_table(list(HEADER), _rows(text))


def _differences(rule: fw.Rule, packet: fw.Packet) -> list[str]:
    """The columns in which a rule does not match the packet."""
    checks = (
        ("direction", rule.direction in ("any", packet.direction)),
        ("protocol", rule.protocol in ("ALL", packet.protocol)),
        ("port", rule.port.contains(packet.port)),
        ("source", rule.source.contains(packet.source)),
    )
    return [name for name, matches in checks if not matches]


def _plain_table(rows: list[list[str]]) -> bool:
    return not any("-" in row[4] or "-" in row[5] for row in rows)


def _suits(level: str):
    def keep(text: str, _: Solution) -> bool:
        rows = _rows(text)
        return len(rows) == ROWS[level] and (level != "easy" or _plain_table(rows))

    return keep


def packet_trace(rng: Random, level: str) -> Draft:
    drill: Drill = NETWORK["packet-trace"]
    text, solution = drawn(rng, drill, _suits(level))
    packet, rules = _read(text)
    number, action = _ANSWER.fullmatch(solution.answer).groups()
    key = _verdict(number, action)
    matching = [rule for rule in rules if rule.matches(packet)]
    mistakes = [
        (
            _verdict(matching[-1].number, matching[-1].action),
            "A later rule also matches, but the firewall stops at the first match.",
        )
    ]
    for rule in rules:
        wrong = _differences(rule, packet)
        if len(wrong) == 1:
            mistakes.append(
                (
                    _verdict(rule.number, rule.action),
                    f"Rule {rule.number} fails on its {wrong[0]}. Every column must match.",
                )
            )
    mistakes.append(
        (
            _verdict(number, "deny" if action == "Allow" else "allow"),
            f"Rule {number} is the right row. Read its Action column again.",
        )
    )
    mistakes += [
        (_verdict(r.number, r.action), f"Rule {number} matches first, so this is not reached.")
        for r in matching[1:]
    ]
    later = [str(rule.number) for rule in matching[1:]]
    also = (
        f"Rule {later[0]} also matches but is never reached."
        if len(later) == 1
        else f"Rules {', '.join(later[:-1])} and {later[-1]} also match but are never reached."
    )
    return Draft(
        stem=[
            paragraph(POLICY.strip()),
            *_blocks(text),
            paragraph("Which rule decides what happens to this packet, and what is its action?"),
        ],
        answer=distract.choices(
            key, mistakes, why="It is the first row whose four columns all match."
        ),
        explanation=(
            f"Reading from the top, rule {number} is the first row that matches direction, "
            f"protocol, port and source. {also}"
        ),
    )


def rule_order(rng: Random, level: str) -> Draft:
    text, solution = drawn(rng, NETWORK["rule-swap"], _suits(level))
    body, _, task = text.rpartition("\n\n")
    moving, target = re.findall(r"\d+", task)
    packet, rules = _read(body)
    found = re.fullmatch(r"before: (.+) / after: (.+)", solution.answer)
    (first, action), (last, final) = (_ANSWER.fullmatch(part).groups() for part in found.groups())

    def both(before: tuple, after: tuple) -> str:
        return f"Before: rule {before[0]}, {before[1].title()}. After: rule {after[0]}, " + (
            f"{after[1].title()}."
        )

    before, after = (first, action), (last, final)
    matching = [rule for rule in rules if rule.matches(packet)]
    flip = {"allow": "deny", "deny": "allow"}
    moved = next(rule for rule in rules if str(rule.number) == moving)
    mistakes = [
        (both(before, before), "Moving the row changes which matching rule is read first."),
        (both(after, before), "This gives the two results the wrong way round."),
        (
            both(before, (moving, moved.action)),
            f"Rule {moving} moved, but a matching rule still stands above it, or it does not "
            "match. Read the new order from the top.",
        ),
        (
            both((matching[-1].number, matching[-1].action), after),
            "Before the move, an earlier rule already matches. The first match decides.",
        ),
        (
            both(before, (last, flip[final.lower()])),
            f"Rule {last} is the right row after the move. Read its Action column.",
        ),
        (
            both((first, flip[action.lower()]), after),
            f"Rule {first} is the right row before the move. Read its Action column.",
        ),
    ]
    return Draft(
        stem=[
            paragraph(POLICY.strip()),
            *_blocks(body),
            paragraph(
                f"{task} The row keeps its number. Which rule decides before the move, and which "
                "after it?"
            ),
        ],
        answer=distract.choices(
            both(before, after),
            mistakes,
            why="Each is the first matching row in that order of the table.",
        ),
        explanation=(
            f"Before the move rule {first} is the first row that matches. Once rule {moving} "
            f"stands before rule {target}, rule {last} is the first matching row."
        ),
        identity=body,
    )


def _template(key: str, levels: tuple[str, ...], draw, solve, seconds: int, drill: str):
    return Template(
        key,
        1,
        levels,
        draw,
        solve,
        est_seconds=seconds,
        lo=("3.4.B",),
        code="2.C",
        drill=drill,
    )


TEMPLATES = [
    _template(
        "t1", ("easy", "medium", "hard"), packet_trace, solvers.packet_trace, 60, "packet-trace"
    ),
    _template("t2", ("medium", "hard"), rule_order, solvers.rule_order, 100, "rule-swap"),
]
