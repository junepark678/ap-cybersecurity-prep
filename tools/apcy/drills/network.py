"""First-match traces and independently evaluated swaps of complete printed rows."""

import re
from itertools import combinations
from random import Random

from apcy.drills.model import Drill, Solution, require, unique
from apcy.verify.helpers import firewall as fw

HEADER = "| Rule | Action | Direction | Protocol | Port | Source |"
SEPARATOR = "| --- | --- | --- | --- | --- | --- |"
COVERAGE = ("LO-3.4.B", "EK-3.4.B.2", "LO-4.3.D", "EK-4.3.D.2")


def table(rng: Random, *, swaps: bool) -> str:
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
        3 if swaps else rng.choice((2, 3)),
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
    if swaps:
        pairs = rng.sample(list(combinations(numbers, 2)), 4)
        lines.extend(["", "Try separately — " + ", ".join(f"{a} ↔ {b}" for a, b in pairs)])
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


def swap(text: str) -> Solution:
    body, _, choices = text.partition("\n\nTry separately — ")
    packet, rules = read(body)
    initial = fw.evaluate(rules, packet)
    require(sum(r.matches(packet) for r in rules) >= 3, "need at least three matches")
    positions = {rule.number: i for i, rule in enumerate(rules)}
    require(bool(re.fullmatch(r"\d+ ↔ \d+(, \d+ ↔ \d+){3}", choices)), "expected four swaps")
    pairs = [tuple(map(int, pair.split(" ↔ "))) for pair in choices.split(", ")]
    require(len(set(pairs)) == 4, "duplicate swaps")
    flips = []
    changed_rule = False
    for a, b in pairs:
        require(a < b and a in positions and b in positions, "invalid rule labels")
        i, j = positions[a], positions[b]
        trial = rules.copy()
        trial[i], trial[j] = trial[j], trial[i]
        verdict = fw.evaluate(trial, packet)
        if verdict.action != initial.action:
            flips.append((a, b, verdict))
        elif verdict.rule != initial.rule:
            changed_rule = True
    first, second, final = unique(flips)
    require(changed_rule, "need a distractor that changes only the deciding rule")
    return Solution(
        f"rules {first} and {second} — {final.action.title()}",
        f"Rule {initial.rule.number} ({initial.action.title()}) gives way to "
        f"rule {final.rule.number} ({final.action.title()}).",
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
        lambda rng: table(rng, swaps=False),
        trace,
        COVERAGE,
        table=True,
    ),
    "rule-swap": Drill(
        "When does rule order matter?",
        POLICY + "Which one of the four listed swaps changes the action? Give the two rule "
        "numbers and the new action. Exchange whole rows, keeping their labels. "
        "Start from the original table each time.",
        lambda rng: table(rng, swaps=True),
        swap,
        COVERAGE,
        table=True,
    ),
}
