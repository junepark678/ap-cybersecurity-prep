"""Topic 3.4: ports of the packet trace and rule order drills.

The drill draws each packet and the firewall helper decides it; solvers/topic_3_4.py proves every
key from the print. A trace table is built around where the key's rule number is to stand among
the four offered: its other rows match the packet or fail it in one column. Rule swaps include
moves that change nothing, which the drill itself leaves out.
"""

from __future__ import annotations

import re
from random import Random

from apcy.drills.model import Reject as DrillReject
from apcy.drills.network import HEADER as DRILL_HEADER
from apcy.drills.network import NETWORK, POLICY, SEPARATOR
from apcy.drills.network import read as drill_read
from apcy.trainer import distract
from apcy.trainer.template import Draft, Reject, Template, paragraph, table
from apcy.trainer.templates.cy._drill import drawn, local
from apcy.trainer.templates.cy.solvers import topic_3_4 as solvers
from apcy.verify.helpers import firewall as fw

SKILL = "cy-3-4"
NAMES = {"10.42.": "10.63."}  # unit 3's block in registry/scenarios.yaml
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line
TOTALS = {"easy": (4,), "medium": (5,), "hard": (7, 8)}  # rows in a trace table
SWAP_ROWS = {"medium": 5, "hard": 6}
PORTS = (22, 53, 80, 123, 443, 993, 8080, 8443)  # the drill's
# A packet asks for a service that uses that protocol on that port; a rule may name any pair.
SERVICES = {("TCP", port) for port in PORTS if port != 123} | {("UDP", p) for p in (53, 123, 443)}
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


def _served(packet: fw.Packet) -> bool:
    return (packet.protocol, packet.port) in SERVICES


def _differences(rule: fw.Rule, packet: fw.Packet) -> list[str]:
    """The columns in which a rule does not match the packet."""
    checks = (
        ("direction", rule.direction in ("any", packet.direction)),
        ("protocol", rule.protocol in ("ALL", packet.protocol)),
        ("port", rule.port.contains(packet.port)),
        ("source", rule.source.contains(packet.source)),
    )
    return [name for name, matches in checks if not matches]


def _plain(columns: list[str]) -> bool:
    """Whether a row's port and source are single values or ALL, with no range."""
    return not any("-" in cell for cell in columns[2:])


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


def _trace_table(rng: Random, total: int, position: int, plain: bool) -> str:
    """A packet and ``total`` rules of which the one in ``position`` decides. Every other row
    matches or fails in exactly one column, and one below it matches with the other action."""
    for _ in range(100):
        text, _solution = drawn(
            rng,
            NETWORK["packet-trace"],
            lambda found, _: _served(fw.parse_packet(found.splitlines()[0], whole=True)),
        )
        description = text.splitlines()[0]
        packet, rules = _read(text)
        hits = [row[2:] for row, rule in zip(_rows(text), rules) if rule.matches(packet)]
        hits = [columns for columns in hits if not plain or _plain(columns)]
        if len(hits) < 2:
            continue  # one to decide and one to come too late
        rng.shuffle(hits)
        later = hits[1 : 1 + rng.randint(1, 2)][: total - position]
        misses: list[list[str]] = []
        while len(misses) + len(later) + 1 < total:
            columns = _near_miss(rng, description)
            if columns not in misses and (not plain or _plain(columns)):
                misses.append(columns)
        rest = later + misses[position - 1 :]
        rng.shuffle(rest)
        rows = [*misses[: position - 1], hits[0], *rest]
        actions = [rng.choice(fw.ACTIONS).title() for _ in rows]
        if later:
            other = "Deny" if actions[position - 1] == "Allow" else "Allow"
            actions[rows.index(later[0])] = other
        step = rng.choice((1, 10))
        lines = [description, "", DRILL_HEADER, SEPARATOR]
        for index, (action, row) in enumerate(zip(actions, rows), 1):
            lines.append(f"| {index * step} | {action} | " + " | ".join(row) + " |")
        built = "\n".join(lines)
        if not fw.shadowed_rules(_read(built)[1]):
            return built
    raise Reject("no table without an unreachable row")


@local(NAMES)
def packet_trace(rng: Random, level: str) -> Draft:
    rank = rng.randint(1, 4)  # of the key's rule number among the four offered
    total = rng.choice(TOTALS[level])
    # rank - 1 offered rows stand above the key and 4 - rank below it. Only an easy trace may
    # be decided by the first row.
    position = rng.randint(rank if level == "easy" else max(rank, 2), total - 4 + rank)
    text = _trace_table(rng, total, position, plain=level == "easy")
    packet, rules = _read(text)
    verdict = fw.evaluate(rules, packet)
    number, action = verdict.rule.number, verdict.action.title()
    below = rules[position:]
    matching = [rule for rule in below if rule.matches(packet)]
    offered = rng.sample(rules[: position - 1], rank - 1)
    if rank < 4:
        trap = rng.choice(matching)
        others = [rule for rule in below if rule != trap]
        offered += [trap, *rng.sample(others, 3 - rank)]
    rng.shuffle(offered)
    mistakes = []
    for rule in offered:
        wrong = _differences(rule, packet)
        said = (
            f"Rule {rule.number} fails on its {wrong[0]}. Every column must match."
            if wrong
            else f"Rule {rule.number} also matches, but the firewall stops at rule {number}, "
            "which matches first."
        )
        mistakes.append((_verdict(rule.number, rule.action), said))
    later = [str(rule.number) for rule in matching]
    also = ""
    if len(later) == 1:
        also = f" Rule {later[0]} also matches but is never reached."
    elif later:
        also = f" Rules {', '.join(later[:-1])} and {later[-1]} also match but are never reached."
    return Draft(
        stem=[
            paragraph(POLICY.strip()),
            *_blocks(text),
            paragraph("Which rule decides what happens to this packet, and what is its action?"),
        ],
        answer=distract.choices(
            _verdict(number, action),
            mistakes,
            why="It is the first row whose four columns all match.",
        ),
        explanation=(
            f"Reading from the top, rule {number} is the first row that matches direction, "
            f"protocol, port and source.{also}"
        ),
    )


def _move(rng: Random, level: str, decides: bool):
    """A drill table and move where the moved row matches the packet, and either ends above every
    other match (so that it decides) or still below one."""
    for _ in range(600):
        text = NETWORK["rule-swap"].draw(rng)
        body, _, task = text.rpartition("\n\n")
        if len(_rows(body)) != SWAP_ROWS[level]:
            continue
        try:
            packet, rules = drill_read(body)
        except DrillReject:
            continue
        if not _served(packet):
            continue
        labels = [str(rule.number) for rule in rules]
        moving, target = (labels.index(label) for label in re.findall(r"\d+", task))
        first = rules.index(fw.evaluate(rules, packet).rule)
        if moving == first or moving == len(rules) - 1 or not rules[moving].matches(packet):
            continue  # a row under the moved one can be offered, so its number is not the top one
        if (target <= first) == decides:
            return body, task, packet, rules, moving, target
    raise Reject("no drill draw gives this kind of move")


@local(NAMES)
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

    # A rule a hasty reader might name instead of the first match, as often above it as below,
    # so that the lower of the two rule numbers is no better a guess. Below it, as often past
    # the moved row as not, so that the moved row's number is not usually the highest offered.
    above = rng.random() < 0.5
    at = rules.index(first)
    nearby = [
        rule
        for rule in (rules[:at] if above else rules[at + 1 :])
        if rule != moved and (rule.matches(packet) or len(_differences(rule, packet)) == 1)
    ]
    if not above:
        past = rng.random() < 0.5
        nearby = [rule for rule in nearby if (rules.index(rule) > moving) == past] or nearby
    decoy = rng.choice(nearby)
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
        author=AUTHOR,
    )


TEMPLATES = [
    _template(
        "t1", ("easy", "medium", "hard"), packet_trace, solvers.packet_trace, 60, "packet-trace"
    ),
    _template("t2", ("medium", "hard"), rule_order, solvers.rule_order, 100, "rule-swap"),
]
