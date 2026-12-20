"""First-match traces before and after moving complete printed rows."""

import re
from random import Random

from apcy.drills.model import Drill, Solution, require
from apcy.verify.helpers import firewall as fw

HEADER = "| Rule | Action | Direction | Protocol | Port | Source |"
SEPARATOR = "| --- | --- | --- | --- | --- | --- |"
COVERAGE = ("LO-3.4.B", "EK-3.4.B.2", "LO-4.3.D", "EK-4.3.D.2")


def table(rng: Random, *, reorder: bool) -> str:
    direction, reverse = (way.title() for way in rng.sample(fw.DIRECTIONS, 2))
    proto, alternate = rng.sample(("TCP", "UDP"), 2)
    port, other = rng.sample((22, 53, 80, 123, 443, 993, 8080, 8443), 2)
    prefix = f"10.42.{rng.randrange(1, 255)}."
    host = rng.randrange(1, 255)
    src = prefix + str(host)
    packet = f"{direction} {proto} port {port} from {src}"
    # Each hit relaxes a different field, so none can make another unreachable.
    start = host // 64 * 64
    block = rng.choice(("ALL", prefix + "0/24", f"{prefix}{start} - {prefix}{start + 63}"))
    span = f"{port - rng.randrange(1, 6)}-{port + rng.randrange(1, 6)}"
    hits = rng.sample(
        [
            (direction, proto, str(port), block),
            (direction, proto, rng.choice((span, "ALL")), src),
            (direction, "ALL", str(port), src),
            ("ALL", proto, str(port), src),
        ],
        3 if reorder else rng.choice((2, 3)),
    )
    # A source can just miss an inclusive range even within the packet's /24.
    outside = (255 - host) // 64 * 64
    peer = rng.choice((prefix + str(255 - host), f"{prefix}{outside} - {prefix}{outside + 63}"))
    misses = rng.sample(
        [
            (reverse, proto, str(port), block),
            (direction, alternate, str(port), block),
            (direction, proto, str(other), src),
            (direction, proto, span, peer),
        ],
        rng.choice((2, 3)),
    )
    rows = hits + misses[1:]
    rng.shuffle(rows)
    rows.insert(rng.randrange(len(rows) + 1), misses[0])
    step = rng.choice((1, 10))
    numbers = list(range(step, step * (len(rows) + 1), step))
    lines = [packet, "", HEADER, SEPARATOR]
    for number, row in zip(numbers, rows):
        action = rng.choice(fw.ACTIONS).title()
        lines.append(f"| {number} | {action} | " + " | ".join(row) + " |")
    if reorder:
        target, moving = sorted(rng.sample(numbers, 2))
        lines.extend(["", f"Move rule {moving} immediately before rule {target}."])
    return "\n".join(lines)


def read(text: str) -> tuple[fw.Packet, list[fw.Rule]]:
    description, _, header, separator, *lines = text.splitlines()
    require(header == HEADER and separator == SEPARATOR, "unexpected rule columns")
    packet = fw.parse_packet(description, whole=True)
    rows = [line.strip("|").split("|") for line in lines]
    rules = fw.parse_rule_table(header.strip("|").split("|"), rows)
    require(not fw.shadowed_rules(rules), "unreachable rule")
    hits = [rule for rule in rules if rule.matches(packet)]
    require(len({rule.action for rule in hits}) == 2, "need opposing matches")
    require(hits[0] != rules[0], "no earlier rule to eliminate")
    return packet, rules


def trace(text: str) -> Solution:
    packet, rules = read(text)
    verdict = fw.evaluate(rules, packet)
    later = [str(r.number) for r in rules if r != verdict.rule and r.matches(packet)]
    return Solution(
        f"rule {verdict.rule.number} — {verdict.action.title()}",
        f"Later matching rules skipped — {', '.join(later)}.",
    )


def reorder(text: str) -> Solution:
    body, _, task = text.rpartition("\n\n")
    move = re.fullmatch(r"Move rule (\d+) immediately before rule (\d+)\.", task)
    require(move is not None, "expected one row move")
    packet, rules = read(body)
    initial = fw.evaluate(rules, packet)
    require(sum(r.matches(packet) for r in rules) >= 3, "need at least three matches")
    positions = {str(rule.number): i for i, rule in enumerate(rules)}
    require(move[1] in positions and move[2] in positions, "invalid rule labels")
    moving, target = positions[move[1]], positions[move[2]]
    require(target < moving, "expected a move toward the top")
    rules.insert(target, rules.pop(moving))
    final = fw.evaluate(rules, packet)
    require(initial.rule != final.rule, "the deciding rule must change")
    effect = (
        "The action stays the same." if final.action == initial.action else "The action changes."
    )
    return Solution(
        f"before: rule {initial.rule.number} — {initial.action.title()} / "
        f"after: rule {final.rule.number} — {final.action.title()}",
        f"Rule {final.rule.number} is now the earliest row that matches. {effect}",
        body,
    )


POLICY = (
    "Read down the table. The first row matching direction, protocol, destination port "
    "and source decides. ALL matches any value in its column. Ranges include both ends. "
    "A /24 matches the first three address components. "
)

NETWORK = {
    "packet-trace": Drill(
        "Trace a packet",
        POLICY + "Give the deciding rule number and its action.",
        lambda rng: table(rng, reorder=False),
        trace,
        COVERAGE,
        table=True,
    ),
    "rule-swap": Drill(
        "When does rule order matter?",
        POLICY + "Give the first matching rule number and its action before and after the "
        "stated move. Move the whole row with its label and keep the other rows in order.",
        lambda rng: table(rng, reorder=True),
        reorder,
        COVERAGE,
        table=True,
    ),
}
