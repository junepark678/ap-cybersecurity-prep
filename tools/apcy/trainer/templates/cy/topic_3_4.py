"""Topic 3.4: ports of the packet trace and rule order drills.

The drill draws each rule table and the firewall helper decides the packet; solvers/topic_3_4.py
proves every key from the print. Hard traces add near-miss rows to a drill table. Rule swaps
include moves that change nothing, which the drill itself leaves out.
"""

from __future__ import annotations

import re
from random import Random

from apcy.drills.model import Reject as DrillReject
from apcy.drills.model import Solution
from apcy.drills.network import HEADER as DRILL_HEADER
from apcy.drills.network import NETWORK, POLICY, SEPARATOR
from apcy.drills.network import read as drill_read
from apcy.trainer import distract
from apcy.trainer.template import Draft, Reject, Template, paragraph, table
from apcy.trainer.templates.cy._drill import drawn
from apcy.trainer.templates.cy.solvers import topic_3_4 as solvers
from apcy.verify.helpers import firewall as fw

SKILL = "cy-3-4"
ROWS = {"easy": 4, "medium": 5, "hard": 6}
PORTS = (22, 53, 80, 123, 443, 993, 8080, 8443)  # the drill's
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


def _near_miss(rng: Random, description: str) -> list[str]:
    """The match columns of a row that fails the packet in exactly one of them."""
    way, protocol, _, port, _, source = description.split()
    prefix, host = source.rsplit(".", 1)
    prefix, host = prefix + ".", int(host)
    low = host // 64 * 64
    ports = ("ALL", port, f"{int(port) - rng.randrange(1, 6)}-{int(port) + rng.randrange(1, 6)}")
    row = [
        rng.choice((way, "ALL")),
        rng.choice((protocol, "ALL")),
        rng.choice(ports),
        rng.choice(("ALL", f"{prefix}0/24", f"{prefix}{low} - {prefix}{low + 63}", source)),
    ]
    column = rng.randrange(4)
    other = (low + 64 * rng.randrange(1, 4)) % 256
    row[column] = (
        "Outbound" if way == "Inbound" else "Inbound",
        "UDP" if protocol == "TCP" else "TCP",
        str(rng.choice([number for number in PORTS if number != int(port)])),
        rng.choice((f"{prefix}{255 - host}", f"{prefix}{other} - {prefix}{other + 63}")),
    )[column]
    return row


def _longer(rng: Random) -> str:
    """A drill table with near-miss rows added: seven or eight rows, the deciding one anywhere
    from the second to the seventh."""
    above = rng.randint(1, 6)  # drawn first, so that each depth is as likely as the next
    for _ in range(100):
        text, _solution = drawn(rng, NETWORK["packet-trace"], lambda *_: True)
        description = text.splitlines()[0]
        packet, rules = _read(text)
        rows = [row[1:] for row in _rows(text)]
        hits = [row for row, rule in zip(rows, rules) if rule.matches(packet)]
        misses = [row for row, rule in zip(rows, rules) if not rule.matches(packet)]
        totals = [total for total in (7, 8) if total - len(hits) >= above]
        if not totals:
            continue
        total = rng.choice(totals)
        while len(hits) + len(misses) < total:
            columns = _near_miss(rng, description)
            if all(row[1:] != columns for row in rows + misses):
                misses.append([rng.choice(fw.ACTIONS).title(), *columns])
        rng.shuffle(hits)
        rng.shuffle(misses)
        rest = hits[1:] + misses[above:]
        rng.shuffle(rest)
        step = rng.choice((1, 10))
        lines = [description, "", DRILL_HEADER, SEPARATOR]
        for index, row in enumerate([*misses[:above], hits[0], *rest], 1):
            lines.append(f"| {index * step} | " + " | ".join(row) + " |")
        longer = "\n".join(lines)
        try:
            drill_read(longer)  # the drill's own rules: opposing matches, no unreachable row
        except DrillReject:
            continue
        return longer
    raise Reject("no longer table without an unreachable row")


def packet_trace(rng: Random, level: str) -> Draft:
    if level == "hard":
        text = _longer(rng)
    else:
        text, _solution = drawn(rng, NETWORK["packet-trace"], _suits(level))
    packet, rules = _read(text)
    verdict = fw.evaluate(rules, packet)
    number, action = verdict.rule.number, verdict.action.title()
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


def _move(rng: Random, level: str, decides: bool):
    """A drill table and move where the moved row matches the packet, and either ends above every
    other match (so that it decides) or still below one."""
    for _ in range(600):
        text = NETWORK["rule-swap"].draw(rng)
        body, _, task = text.rpartition("\n\n")
        if len(_rows(body)) != ROWS[level]:
            continue
        try:
            packet, rules = drill_read(body)
        except DrillReject:
            continue
        labels = [str(rule.number) for rule in rules]
        moving, target = (labels.index(label) for label in re.findall(r"\d+", task))
        first = rules.index(fw.evaluate(rules, packet).rule)
        if moving == first or not rules[moving].matches(packet):
            continue
        if (target <= first) == decides:
            return body, task, packet, rules, moving, target
    raise Reject("no drill draw gives this kind of move")


def rule_order(rng: Random, level: str) -> Draft:
    decides = rng.random() < 0.5
    body, task, packet, rules, moving, target = _move(rng, level, decides)
    reordered = list(rules)
    reordered.insert(target, reordered.pop(moving))
    first = fw.evaluate(rules, packet).rule
    last = fw.evaluate(reordered, packet).rule
    moved = rules[moving]

    def said(rule: fw.Rule) -> str:
        return f"rule {rule.number}, {rule.action.title()}"

    def both(before: fw.Rule, after: fw.Rule) -> str:
        return f"Before: {said(before)}. After: {said(after)}."

    # A rule a hasty reader might name instead of the first match.
    decoy = rng.choice(
        [
            rule
            for rule in rules
            if rule not in (first, moved)
            and (rule.matches(packet) or len(_differences(rule, packet)) == 1)
        ]
    )
    misread = (
        f"Rule {decoy.number} also matches, but rule {first.number} stands above it before the "
        "move."
        if decoy.matches(packet)
        else f"Rule {decoy.number} fails on its {_differences(decoy, packet)[0]}, so it never "
        "decides."
    )
    # The same four shapes whether or not the move matters, so only the table tells them apart.
    mistakes = [
        (
            both(first, first),
            f"Rule {moved.number} lands above rule {first.number}, so after the move it is read "
            "first and decides.",
        )
        if decides
        else (
            both(first, moved),
            f"Rule {moved.number} moves up but stays below rule {first.number}, which still "
            "matches first.",
        ),
        (both(decoy, decoy), misread),
        (both(decoy, moved), misread),
    ]
    number = rules[target].number
    after = (
        f"Once rule {moved.number} stands before rule {number}, rule {last.number} is the first "
        "matching row."
        if decides
        else f"Rule {moved.number} moves to just before rule {number}, which is still below rule "
        f"{first.number}, so rule {first.number} still decides."
    )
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
            both(first, last),
            mistakes,
            why="Each is the first matching row in that order of the table.",
        ),
        explanation=f"Before the move rule {first.number} is the first row that matches. {after}",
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
