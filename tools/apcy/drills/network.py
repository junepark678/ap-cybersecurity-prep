"""First-match traces and exhaustive adjacent swaps of the printed rule rows."""

from random import Random

from apcy.drills.model import Drill, Solution, require, unique
from apcy.verify.helpers import firewall as fw

HEADER = "Rule  Action  Direction  Protocol  Port        Source"


def table(rng: Random, *, adjacent: bool) -> str:
    direction, reverse = rng.sample(fw.DIRECTIONS, 2)
    proto, alternate = rng.sample(("TCP", "UDP"), 2)
    port, other = rng.sample((22, 53, 80, 123, 443, 993, 8080, 8443), 2)
    prefix = f"10.42.{rng.randrange(1, 255)}."
    src, peer = (prefix + str(n) for n in rng.sample(range(1, 255), 2))
    packet = f"{direction} {proto} port {port} from {src}"
    # Use ranges and wildcards on near misses as well as on matching rules.
    span = f"{port - rng.randrange(1, 6)}-{port + rng.randrange(1, 6)}"
    hits = rng.sample(
        [
            (direction, proto, str(port), src),
            (direction, proto, str(port), "ALL"),
            (direction, proto, span, src),
            (direction, "ALL", str(port), src),
            ("any", proto, str(port), src),
        ],
        2,
    )
    misses = rng.sample(
        [
            (reverse, proto, rng.choice((span, str(port))), rng.choice((src, "ALL"))),
            (rng.choice((direction, "any")), alternate, rng.choice((span, str(port))), src),
            (direction, rng.choice((proto, "ALL")), str(other), rng.choice((src, "ALL"))),
            (direction, rng.choice((proto, "ALL")), rng.choice((span, str(port))), peer),
        ],
        3,
    )
    if adjacent:
        pos = rng.randrange(4)
        rows = misses[:pos] + hits + misses[pos:]
    else:
        rows = hits + misses
        rng.shuffle(rows)
    lines = [packet, HEADER]
    for n, (way, protocol, ports, source) in enumerate(rows, 1):
        action = rng.choice(fw.ACTIONS)
        lines.append(f"{n:<6}{action:<8}{way:<11}{protocol:<10}{ports:<12}{source}")
    return "\n".join(lines)


def read(text: str) -> tuple[fw.Packet, list[fw.Rule]]:
    description, header, *lines = text.splitlines()
    require(header == HEADER, "unexpected rule columns")
    packet = fw.parse_packet(description, whole=True)
    rules = fw.parse_rule_lines("\n".join(lines))
    require([rule.number for rule in rules] == [1, 2, 3, 4, 5], "expected five ordered rows")
    require(not fw.shadowed_rules(rules), "unreachable rule")
    hits = [rule for rule in rules if rule.matches(packet)]
    require(len(hits) == 2 and hits[0].action != hits[1].action, "need two opposing matches")
    return packet, rules


def trace(text: str) -> Solution:
    packet, rules = read(text)
    verdict = fw.evaluate(rules, packet)
    require(verdict.rule.number > 1, "no earlier rule to eliminate")
    later = fw.evaluate(rules[verdict.rule.number :], packet)
    return Solution(
        f"rule {verdict.rule.number} — {verdict.action}",
        f"Rule {later.rule.number} also matches but comes later.",
    )


def swap(text: str) -> Solution:
    packet, rules = read(text)
    initial = fw.evaluate(rules, packet)
    flips = []
    for i in range(len(rules) - 1):
        trial = rules.copy()
        trial[i], trial[i + 1] = trial[i + 1], trial[i]
        if fw.evaluate(trial, packet).action != initial.action:
            flips.append((trial[i + 1], trial[i]))
    first, second = unique(flips)
    return Solution(
        f"rules {first.number} and {second.number}", f"{first.action} → {second.action}"
    )


POLICY = (
    "Read the five rows from top to bottom. The first matching row decides. "
    "A packet with no match is denied. Port means destination port, ranges include "
    "both ends, and ALL or any matches every value in that column. "
)

NETWORK = {
    "packet-trace": Drill(
        "Trace a packet",
        POLICY + "Give the deciding rule number and its action.",
        lambda rng: table(rng, adjacent=False),
        trace,
    ),
    "rule-swap": Drill(
        "When does rule order matter?",
        POLICY + "Which two neighboring rows would change the action if exchanged? "
        "Move the whole rows. Their numbers serve only as labels.",
        lambda rng: table(rng, adjacent=True),
        swap,
    ),
}
