"""Rule-table drills: trace a packet to its deciding rule, and find the swap that flips a verdict.

Verdicts come from `apcy.verify.helpers.firewall` (`parse_rule_table`, `parse_packet`,
`evaluate`): the first matching rule in printed order decides. A drawn packet always matches at
least one rule, so the framework's unstated default action never decides a problem.
"""

from __future__ import annotations

import ipaddress
import itertools
import random
import re
from dataclasses import dataclass

from apcy.drills.core import Degenerate, Problem, arrange, markdown_table, read_table
from apcy.drills.pool import DEFAULT, Pool, host_in, subnet
from apcy.verify.helpers import firewall as fw

COVERAGE = ("LO-3.4.B", "EK-3.4.B.2")
HEADER = ("Rule", "Action", "Direction", "Protocol", "Port", "Source")
PORTS = (22, 25, 53, 80, 123, 143, 443, 993, 3389, 8080)
UDP_PORTS = (53, 123)
INTRO = (
    "Each problem prints a rule table and one packet. Work down the table in printed order: the "
    "first rule whose direction, protocol, port and source all match the packet decides it, and "
    "later rules are never read. `ALL` matches any value, a prefix such as `/24` or a range "
    "`low - high` matches every address inside it, and the port is the destination port."
)


@dataclass(frozen=True)
class PacketSpec:
    direction: str
    protocol: str
    port: int
    source: str

    def text(self) -> str:
        return f"{self.direction} {self.protocol} port {self.port} from {self.source}"

    def helper(self) -> fw.Packet:
        return fw.make_packet(self.direction, self.protocol, self.port, self.source)


@dataclass(frozen=True)
class RuleSpec:
    number: int
    action: str
    direction: str
    protocol: str
    port: str
    source: str

    def row(self) -> list[str]:
        return [
            str(self.number),
            self.action,
            self.direction,
            self.protocol,
            self.port,
            self.source,
        ]

    def helper(self) -> fw.Rule:
        return fw.make_rule(*self.row())


@dataclass(frozen=True)
class TableSpec:
    rules: tuple[RuleSpec, ...]
    packet: PacketSpec

    def helpers(self) -> list[fw.Rule]:
        return [rule.helper() for rule in self.rules]

    def verdict(self) -> fw.Verdict:
        return fw.evaluate(self.helpers(), self.packet.helper())


def draw_packet(rng: random.Random, pool: Pool) -> PacketSpec:
    port = rng.choice(PORTS)
    protocol = "UDP" if port in UDP_PORTS else "TCP"
    if rng.random() < 0.15:
        protocol = "UDP" if protocol == "TCP" else "TCP"
    block = rng.choice(pool.networks())
    source = host_in(rng, subnet(rng, block, 24))
    return PacketSpec(rng.choice(("Inbound", "Inbound", "Outbound")), protocol, port, str(source))


def source_specs(pool: Pool, address: str) -> list[str]:
    """Specifications that contain the address and stay inside its reserved block: ALL, a wide
    prefix, a narrower range around it, and the address itself."""
    host = ipaddress.ip_address(address)
    block = next((b for b in pool.networks() if host in b), None)
    if block is None:
        raise ValueError("packet source outside the pool")
    wide = ipaddress.ip_network(f"{address}/{max(24, block.prefixlen)}", strict=False)
    narrow = ipaddress.ip_network(
        f"{address}/{min(30, max(26, block.prefixlen + 1))}", strict=False
    )
    return ["ALL", str(wide), f"{narrow.network_address} - {narrow.broadcast_address}", str(host)]


def other_source(rng: random.Random, pool: Pool) -> str:
    block = rng.choice(pool.networks())
    shape = rng.random()
    if shape < 0.4:
        return str(subnet(rng, block, 24))
    if shape < 0.75:
        net = subnet(rng, block, 26)
        return f"{net.network_address} - {net.broadcast_address}"
    return str(host_in(rng, subnet(rng, block, 24)))


def draw_rule(rng: random.Random, pool: Pool, number: int, packet: PacketSpec) -> RuleSpec:
    """A rule that matches the packet, misses it in exactly one field, or is random."""
    action = rng.choice(("Allow", "Deny"))
    fields = {
        "direction": packet.direction,
        "protocol": rng.choice((packet.protocol, packet.protocol, "ALL")),
        "port": rng.choice((str(packet.port), str(packet.port), "ALL")),
        "source": rng.choice(source_specs(pool, packet.source)),
    }
    shape = rng.random()
    if shape >= 0.45:  # change one field (or, rarely, every field) so the rule misses
        names = list(fields) if shape >= 0.9 else [rng.choice(list(fields))]
        for name in names:
            if name == "direction":
                fields[name] = "Outbound" if packet.direction == "Inbound" else "Inbound"
            elif name == "protocol":
                fields[name] = "UDP" if packet.protocol == "TCP" else "TCP"
            elif name == "port":
                fields[name] = str(rng.choice([p for p in PORTS if p != packet.port]))
            else:
                fields[name] = other_source(rng, pool)
    return RuleSpec(number, action, **fields)


def draw_table(rng: random.Random, pool: Pool, size: int) -> TableSpec:
    packet = draw_packet(rng, pool)
    step = rng.choice((1, 1, 10))
    rules = tuple(draw_rule(rng, pool, step * (i + 1), packet) for i in range(size))
    return TableSpec(rules, packet)


def table_text(spec: TableSpec) -> str:
    return markdown_table(HEADER, [rule.row() for rule in spec.rules])


def read_printed(problem: Problem) -> tuple[list[fw.Rule], fw.Packet]:
    header, rows = read_table(problem.stimulus)
    return fw.parse_rule_table(header, rows), fw.parse_packet(problem.stem)


def basic_checks(spec: TableSpec) -> fw.Verdict:
    if len({rule.action for rule in spec.rules}) == 1:
        raise Degenerate("every rule gives the same verdict")
    verdict = spec.verdict()
    if verdict.implicit:
        raise Degenerate("no rule matches, so the unstated default would decide")
    return verdict


def verdict_text(action: str, number: int) -> str:
    return f"{'Allowed' if action == 'allow' else 'Denied'} by rule {number}"


_VERDICT = re.compile(r"(Allowed|Denied) by rule (\d+)")


class FirewallTrace:
    name = "firewall-trace"
    title = "Trace a packet through a rule table"
    coverage = COVERAGE
    intro = INTRO

    def __init__(self, pool: Pool = DEFAULT) -> None:
        self.pool = pool

    def draw(self, rng: random.Random) -> TableSpec:
        return draw_table(rng, self.pool, rng.choice((4, 5, 5, 6)))

    def check(self, spec: TableSpec) -> None:
        verdict = basic_checks(spec)
        packet = spec.packet.helper()
        rules = spec.helpers()
        first = rules.index(verdict.rule)
        if not any(
            rule.matches(packet) and rule.action != verdict.action for rule in rules[first:]
        ):
            raise Degenerate("no later matching rule disagrees, so rule order does not matter")

    def pose(self, spec: TableSpec, rng: random.Random) -> Problem:
        verdict = spec.verdict()
        packet = spec.packet.helper()
        rules = spec.helpers()
        assert verdict.rule is not None
        matching = [rule for rule in rules if rule.matches(packet)]
        wrong = [
            verdict_text(matching[-1].action, matching[-1].number),  # last match wins
            *(verdict_text(r.action, r.number) for r in matching if r.action != verdict.action),
            verdict_text("deny" if verdict.action == "allow" else "allow", verdict.rule.number),
            *(verdict_text(r.action, r.number) for r in rules if r is not verdict.rule),
        ]
        correct = verdict_text(verdict.action, verdict.rule.number)
        options, key = arrange(rng, correct, wrong, lambda text: text == correct)
        skipped = [str(r.number) for r in rules[: rules.index(verdict.rule)]]
        work = (
            f"Rule {verdict.rule.number} is the first rule that matches"
            + (f" (rules {', '.join(skipped)} do not)" if len(skipped) > 1 else "")
            + (f" (rule {skipped[0]} does not)" if len(skipped) == 1 else "")
            + f", so the packet is {'allowed' if verdict.allowed else 'denied'}"
            + (" before any later matching rule is read." if len(matching) > 1 else ".")
        )
        return Problem(
            self.name,
            f"Which rule decides this packet, and what happens to it? "
            f"Packet: {spec.packet.text()}.",
            table_text(spec),
            options,
            key,
            correct,
            work,
        )

    def judge(self, problem: Problem) -> list[bool]:
        rules, packet = read_printed(problem)
        verdict = fw.evaluate(rules, packet)
        flags = []
        for text in problem.options:
            found = _VERDICT.fullmatch(text)
            if not found:
                raise ValueError(f"not a verdict option: {text!r}")
            action = "allow" if found[1] == "Allowed" else "deny"
            flags.append(
                not verdict.implicit
                and verdict.rule is not None
                and (action, int(found[2])) == (verdict.action, verdict.rule.number)
            )
        return flags


def swapped(rules: list[fw.Rule], first: int, second: int) -> list[fw.Rule]:
    order = list(rules)
    order[first], order[second] = order[second], order[first]
    return order


def swap_text(spec: TableSpec, pair: tuple[int, int]) -> str:
    return f"Swap rules {spec.rules[pair[0]].number} and {spec.rules[pair[1]].number}"


_SWAP = re.compile(r"Swap rules (\d+) and (\d+)")


class RuleSwap:
    name = "rule-swap"
    title = "Which rule swap changes the verdict"
    coverage = COVERAGE
    intro = (
        INTRO + " A swap exchanges the places of two rules and leaves every other rule where it "
        "is. Choose the one swap that changes whether the packet is allowed or denied."
    )

    def __init__(self, pool: Pool = DEFAULT) -> None:
        self.pool = pool

    def draw(self, rng: random.Random) -> TableSpec:
        return draw_table(rng, self.pool, 5)

    def flips(self, spec: TableSpec) -> dict[tuple[int, int], bool]:
        rules = spec.helpers()
        packet = spec.packet.helper()
        action = fw.evaluate(rules, packet).action
        return {
            pair: fw.evaluate(swapped(rules, *pair), packet).action != action
            for pair in itertools.combinations(range(len(rules)), 2)
        }

    def check(self, spec: TableSpec) -> None:
        basic_checks(spec)
        flips = self.flips(spec)
        if not any(flips.values()):
            raise Degenerate("no swap changes the verdict")
        if sum(not flag for flag in flips.values()) < 3:
            raise Degenerate("too few swaps leave the verdict alone")

    def pose(self, spec: TableSpec, rng: random.Random) -> Problem:
        flips = self.flips(spec)
        rules = spec.helpers()
        packet = spec.packet.helper()
        verdict = fw.evaluate(rules, packet)
        assert verdict.rule is not None
        decider = rules.index(verdict.rule)
        matching = {i for i, rule in enumerate(rules) if rule.matches(packet)}
        correct_pair = rng.choice([pair for pair, flag in flips.items() if flag])
        others = [pair for pair, flag in flips.items() if not flag]
        rng.shuffle(others)
        # The tempting wrong swaps move the deciding rule or another matching rule.
        others.sort(key=lambda pair: -(decider in pair) - len(matching & set(pair)))
        correct = swap_text(spec, correct_pair)
        options, key = arrange(
            rng, correct, [swap_text(spec, pair) for pair in others], lambda t: t == correct
        )
        after = fw.evaluate(swapped(rules, *correct_pair), packet)
        assert after.rule is not None
        return Problem(
            self.name,
            "Which one of these swaps changes whether this packet is allowed or denied? "
            f"Packet: {spec.packet.text()}.",
            table_text(spec),
            options,
            key,
            correct,
            f"Now rule {verdict.rule.number} decides and the packet is "
            f"{'allowed' if verdict.allowed else 'denied'}. After the swap rule "
            f"{after.rule.number} is the first match and the packet is "
            f"{'allowed' if after.allowed else 'denied'}; each other swap leaves the first "
            "matching rule's action unchanged.",
        )

    def judge(self, problem: Problem) -> list[bool]:
        rules, packet = read_printed(problem)
        before = fw.evaluate(rules, packet)
        position = {rule.number: index for index, rule in enumerate(rules)}
        flags = []
        for text in problem.options:
            found = _SWAP.fullmatch(text)
            if not found:
                raise ValueError(f"not a swap option: {text!r}")
            order = swapped(rules, position[int(found[1])], position[int(found[2])])
            after = fw.evaluate(order, packet)
            flags.append(
                not before.implicit and not after.implicit and after.action != before.action
            )
        return flags
