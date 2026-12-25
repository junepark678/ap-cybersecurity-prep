"""Topic 3.3: what the rules between network zones let through.

Easy matches a connection to a rule, or asks which zones an infected device can reach. Medium
adds the traps of a segmented network: the rule that runs the other way, and two devices in one
zone, whose traffic no boundary firewall sees. Hard follows rules one after another, as an
intruder would.
solvers/topic_3_3.py works from the printed addresses and rows and judges every option.
"""

from __future__ import annotations

import ipaddress
import re
from random import Random
from typing import NamedTuple

from apcy.trainer import distract
from apcy.trainer.template import (
    Choices,
    Draft,
    Option,
    Reject,
    Template,
    bullets,
    paragraph,
    table,
)
from apcy.trainer.templates.cy.solvers import topic_3_3 as solvers

SKILL = "cy-3-3"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

# Unit 3's organizations and address block in registry/scenarios.yaml.
PLACES = (
    "Ambergill Hospital",
    "Kestrelmoor College",
    "Drumlin Freight",
    "Sablecroft Hotel",
    "Nettleby Arena",
    "Vellacott Winery",
    "Orrery Observatory",
    "Yarrowdale Council Offices",
)
ZONES = ("Staff", "DMZ", "Records", "Cameras", "Labs", "Payments")
PORTS = (22, 80, 443, 445, 1433, 3389, 5432, 9100)
GUEST = "Guest"
FRAME = (
    "Its firewalls permit the new connections listed below, and the replies to them, and deny "
    "other new connections between zones. Devices in one zone reach each other through a switch, "
    "not through a firewall."
)


class Rule(NamedTuple):
    source: str
    target: str
    port: int


class Net(NamedTuple):
    zones: dict[str, int]  # name to third number of its addresses
    rules: list[Rule]  # rule 1 first


def _zones(rng: Random, count: int) -> dict[str, int]:
    names = [GUEST, *rng.sample(ZONES, count - 1)]
    numbers = rng.sample(range(10, 100, 10), count)
    return dict(zip(rng.sample(names, count), sorted(numbers)))


def _address(rng: Random, net: Net, zone: str) -> str:
    return f"10.63.{net.zones[zone]}.{rng.randint(5, 250)}"


def _tables(net: Net) -> list[dict]:
    return [
        table(("Zone", "Addresses"), [(z, f"10.63.{n}.x") for z, n in net.zones.items()]),
        table(
            ("Rule", "From and to", "Port"),
            [
                (str(i), f"{r.source} to {r.target}", str(r.port))
                for i, r in enumerate(net.rules, 1)
            ],
        ),
    ]


def _intro(rng: Random) -> str:
    return f"{rng.choice(PLACES)} splits its network into zones. {FRAME}"


def _rule(number: int, rule: Rule) -> str:
    return f"Rule {number} is {rule.source} to {rule.target}, port {rule.port}."


def _permits(net: Net, flow: tuple[str, str, int]) -> int | None:
    """The number of the rule that lets a flow between two zones through."""
    source, target, port = flow
    for number, rule in enumerate(net.rules, 1):
        if rule == (source, target, port):
            return number
    return None


def _noise(rng: Random, net: Net, count: int, taken: set[tuple[str, str]]) -> list[Rule] | None:
    """More rules, between zones that no rule of ``taken`` joins in that direction."""
    pairs = [(a, b) for a in net.zones for b in net.zones if a != b and (a, b) not in taken]
    if len(pairs) < count:
        return None
    return [Rule(a, b, rng.choice(PORTS)) for a, b in rng.sample(pairs, count)]


# -- one connection: which rule ----------------------------------------------------

RULE_QUESTION = "Which rule permits this connection?"
DENIED = "No rule: it is denied"
INSIDE = "No rule needed: one zone"


def _miss(number: int, rule: Rule, flow: tuple[str, str, int]) -> tuple[str, str | None]:
    """Why a rule does not cover a flow, and the trap that picking it is."""
    source, target, port = flow
    said = _rule(number, rule)
    if (rule.source, rule.target) == (source, target):
        return f"{said} The zones fit, but this connection uses port {port}.", None
    if (rule.source, rule.target) == (target, source):
        return (
            f"{said} It covers connections that start in {target}, and this one starts in "
            f"{source}.",
            "wrong-crossing",
        )
    if rule.port == port:
        return (
            f"{said} The port fits, but this connection goes from {source} to {target}.",
            "wrong-crossing",
        )
    return f"{said} This connection goes from {source} to {target}.", "wrong-crossing"


def _which_rule(rng: Random, level: str) -> Draft:
    easy = level == "easy"
    # Drawn first: whether a rule, no rule, or no firewall at all is the answer.
    kind = (
        rng.choice(("rule",) * 3 + ("denied",))
        if easy
        else rng.choice(("rule", "rule", "denied", "inside"))
    )
    zones = _zones(rng, 4)
    net = Net(zones, [])
    source = rng.choice(list(zones))
    target = source if kind == "inside" else rng.choice([z for z in zones if z != source])
    port, other = rng.sample(PORTS, 2)
    flow = (source, target, port)
    if kind == "inside":
        away = rng.sample([z for z in zones if z != source], 2)
        planted = [Rule(away[0], source, port), Rule(source, away[1], port)]
    else:
        third = rng.choice([z for z in zones if z not in (source, target)])
        near = [
            Rule(source, target, other),  # right zones, wrong port
            Rule(source, third, port) if easy else Rule(target, source, port),
        ]
        if easy and rng.random() < 0.5:
            near[1] = Rule(third, target, port)
        planted = [Rule(*flow), *near] if kind == "rule" else near
    size = 3 if easy else 4
    taken = {(r.source, r.target) for r in planted} | {(source, target)}
    rest = _noise(rng, net, size - len(planted), taken)
    if rest is None:
        raise Reject("too few zone pairs")
    net.rules.extend(rng.sample(planted + rest, size))
    number = _permits(net, flow)
    if (number is not None) != (kind == "rule"):
        raise Reject("the rules do not give this kind of answer")

    start = _address(rng, net, source)
    end = _address(rng, net, target)
    if start == end:
        raise Reject("one device")
    crossing = f"{start} is in {source} and {end} is in {target}"

    def number_of(rule: Rule) -> int:
        return net.rules.index(rule) + 1

    if easy:
        shown = [number_of(r) for r in net.rules]
        said = [f"Rule {i}" for i in shown] + [DENIED]
    else:
        if kind == "rule":
            shown = sorted([number, number_of(rng.choice(near))])
        else:
            shown = sorted(number_of(r) for r in planted)
        said = [f"Rule {i}" for i in shown] + [DENIED, INSIDE]
    right = {"rule": f"Rule {number}", "denied": DENIED, "inside": INSIDE}[kind]
    if kind == "rule":
        why_right = f"{crossing}, and rule {number} permits that on port {port}."
    elif kind == "denied":
        why_right = (
            f"{crossing}. No rule goes from {source} to {target} on port {port}, so the "
            "firewall denies it."
        )
    else:
        why_right = (
            f"{start} and {end} are both in {source}. Their traffic stays on the switch and "
            "meets no firewall."
        )
    options = []
    for words in said:
        if words == right:
            options.append(Option(words, why_right, True))
        elif words == DENIED:
            why = (
                f"Rule {number} permits it: {crossing}."
                if kind == "rule"
                else f"No firewall sits between two devices in {source}, so nothing denies this."
            )
            options.append(Option(words, why))
        elif words == INSIDE:
            options.append(
                Option(words, f"{crossing}: two zones, so a firewall judges it.", False, None)
            )
        else:
            index = int(words.removeprefix("Rule "))
            rule = net.rules[index - 1]
            if kind == "inside":
                why, trap = (
                    f"{_rule(index, rule)} Both devices are in {source}, so no rule between "
                    "zones applies.",
                    "wrong-crossing",
                )
            else:
                why, trap = _miss(index, rule, flow)
            options.append(Option(words, why, False, trap))
    return Draft(
        stem=[
            paragraph(_intro(rng)),
            *_tables(net),
            paragraph(f"{start} opens a new connection to {end} on TCP port {port}."),
            paragraph(RULE_QUESTION),
        ],
        answer=Choices(tuple(options)),
        explanation=why_right,
        identity=f"rule {level} {net.rules} {flow} {sorted(zones.items())}",
    )


# -- containment: where one infected device can reach --------------------------------

SPREAD = "Malware on {ip} tries to spread to other devices."
REACH_QUESTION = "Into which zones can it open a new connection directly?"


def _zone_words(zones: dict[str, int], held: frozenset[str]) -> str:
    """A set of zones, named in the order the zone table lists them."""
    names = [zone for zone in zones if zone in held]
    if len(names) == 1:
        return f"{names[0]} alone"
    return f"{', '.join(names[:-1])} and {names[-1]}"


def _reach_zones(rng: Random) -> Draft:
    # Drawn first, for each of two zones: whether the device can reach it. The four options are the
    # four ways of answering that, so no option stands out among them.
    truth = (rng.random() < 0.5, rng.random() < 0.5)
    zones = _zones(rng, 4)
    own = rng.choice(list(zones))
    first, second, third = rng.sample([z for z in zones if z != own], 3)
    asked = (first, second)
    # The zone that every option answers the same way about: reached in one case in three.
    reached = [z for z, true in zip(asked, truth) if true]
    if rng.random() < 0.35:
        reached.append(third)
    planted = [Rule(own, z, rng.choice(PORTS)) for z in reached]
    # What makes a zone that is out of reach look within it.
    via: dict[str, str | None] = {}
    for zone, true in zip(asked, truth):
        if true:
            continue
        via[zone] = rng.choice(reached) if reached and rng.random() < 0.25 else None
        planted.append(Rule(via[zone] or zone, via[zone] and zone or own, rng.choice(PORTS)))
    taken = {(r.source, r.target) for r in planted} | {(own, z) for z in zones}
    rest = _noise(rng, Net(zones, []), 4 - len(planted), taken)
    if rest is None:
        raise Reject("too few zone pairs")
    net = Net(zones, rng.sample(planted + rest, 4))

    def rule_from(source: str, target: str) -> int:
        return next(
            i for i, r in enumerate(net.rules, 1) if (r.source, r.target) == (source, target)
        )

    def told(zone: str) -> str:
        """Why the device can or cannot reach a zone."""
        if zone in reached:
            return f"Rule {rule_from(own, zone)} permits {own} to {zone}."
        between = via[zone]
        if between:
            return (
                f"Rule {rule_from(between, zone)} goes from {between} to {zone}, so the malware "
                f"would have to take over a device in {between} first. That is not direct."
            )
        return f"Rule {rule_from(zone, own)} lets {zone} connect to {own}, not {own} to {zone}."

    beside = f"Devices in {own} reach each other through the switch."
    said = " ".join(told(z) for z in zones if z in reached or z in asked)
    options = []
    for claim in ((False, False), (True, False), (False, True), (True, True)):
        held = {own, *(z for z, yes in zip(asked, claim) if yes), *(set(reached) - set(asked))}
        words = _zone_words(zones, frozenset(held))
        if claim == truth:
            options.append(Option(words, f"{beside} {said}", True))
            continue
        missed = [i for i in (0, 1) if claim[i] != truth[i]]
        slipped = any(claim[i] for i in missed)
        options.append(
            Option(
                words,
                " ".join(told(asked[i]) for i in missed),
                False,
                "wrong-crossing" if slipped else None,
            )
        )
    start = _address(rng, net, own)
    return Draft(
        stem=[
            paragraph(_intro(rng)),
            *_tables(net),
            paragraph(SPREAD.format(ip=start)),
            paragraph(REACH_QUESTION),
        ],
        answer=Choices(tuple(options)),
        explanation=f"{start} is in {own}. {beside} {said}",
        identity=f"reach {net.rules} {own} {asked} {sorted(zones.items())}",
    )


# -- two connections: which get through --------------------------------------------

TWO_QUESTION = "Which of the two connections can be made?"
BOTH = ("The first, not the second", "The second, not the first", "Both of them", "Neither one")


def _connection(rng: Random, allowed: bool, net: Net) -> tuple:
    """(source, target, port, rules it needs, how it was made)."""
    a, b, c = rng.sample(list(net.zones), 3)
    port, other = rng.sample(PORTS, 2)
    if allowed:
        if rng.random() < 0.4:
            return (a, a, port, [Rule(b, a, other), Rule(a, c, port)], "inside")
        return (a, b, port, [Rule(a, b, port)], "rule")
    how = rng.choice(("reverse", "chain", "port"))
    needs = {
        "port": [Rule(a, b, other)],
        "reverse": [Rule(b, a, port)],
        "chain": [Rule(a, c, port), Rule(c, b, port)],
    }[how]
    return (a, b, port, needs, how)


def _verdict(net: Net, flow: tuple, how: str) -> str:
    source, target, port = flow
    if source == target:
        return f"can be made: both devices are in {source}, so no firewall is in the way."
    number = _permits(net, flow)
    if number:
        return f"can be made: rule {number} permits it."
    crossing = f"is denied: no rule goes from {source} to {target} on port {port}."
    if how == "reverse":
        return f"{crossing} The rule for those zones starts in {target}."
    if how == "chain":
        return f"{crossing} Rules through a third zone do not add up to one."
    return crossing


def _two(rng: Random) -> Draft:
    # Drawn first: which of the two get through.
    verdict = (rng.random() < 0.5, rng.random() < 0.5)
    for _ in range(400):
        net = Net(_zones(rng, 4), [])
        made = [_connection(rng, allowed, net) for allowed in verdict]
        if not {how for *_, how in made} & {"inside", "reverse", "chain"}:
            continue
        planted = list(dict.fromkeys(rule for flow in made for rule in flow[3]))
        if len(planted) > 4 or len({(r.source, r.target) for r in planted}) != len(planted):
            continue
        taken = {(r.source, r.target) for r in planted} | {(f[0], f[1]) for f in made}
        rest = _noise(rng, net, 4 - len(planted), taken)
        if rest is None:
            continue
        net.rules.extend(rng.sample(planted + rest, 4))
        flows = [flow[:3] for flow in made]
        if flows[0] == flows[1]:
            continue
        found = tuple(f[0] == f[1] or _permits(net, f) is not None for f in flows)
        if found == verdict:
            break
    else:
        raise Reject("no rules give this answer")

    ends = []
    for source, target, _ in flows:
        start, end = _address(rng, net, source), _address(rng, net, target)
        if start == end:
            raise Reject("one device")
        ends.append((start, end))
    printed = [
        f"{label}: {start} to {end}, TCP {flow[2]}"
        for label, (start, end), flow in zip(("First", "Second"), ends, flows)
    ]
    told = [
        f"The {label} {_verdict(net, flow, m[4])}"
        for label, flow, m in zip(("first", "second"), flows, made)
    ]
    says = dict(zip(BOTH, ((True, False), (False, True), (True, True), (False, False))))

    def option(words: str, claim: tuple[bool, bool]) -> Option:
        if claim == verdict:
            return Option(words, " ".join(told), True)
        missed = [i for i in (0, 1) if claim[i] != verdict[i]]
        slipped = any(claim[i] and not verdict[i] for i in missed)
        return Option(
            words,
            " ".join(told[i] for i in missed),
            False,
            "wrong-crossing" if slipped else None,
        )

    return Draft(
        stem=[
            paragraph(_intro(rng)),
            *_tables(net),
            paragraph("Two devices each try to open a new connection."),
            bullets(printed),
            paragraph(TWO_QUESTION),
        ],
        answer=Choices(tuple(option(words, claim) for words, claim in says.items())),
        explanation="Find each address's zone, then look for a rule in that direction. "
        + " ".join(told),
        identity=f"two {net.rules} {flows} {sorted(net.zones.items())}",
    )


# -- rules one after another -------------------------------------------------------

SUPPOSE = (
    "An intruder controls {start}. Suppose they can take over each device that they can open a "
    "connection to, and go on from there to reach {end}."
)
CHAIN_QUESTION = "Which chain of rules would take them there?"
NO_CHAIN = "No chain of rules leads there"
ADD_QUESTION = "Which added rule would give them a chain of rules there?"
NO_ADD = "No rule listed here would"


def _reach(rules: list[Rule], start: str) -> set[str]:
    found, waiting = {start}, [start]
    while waiting:
        zone = waiting.pop()
        for rule in rules:
            if rule.source == zone and rule.target not in found:
                found.add(rule.target)
                waiting.append(rule.target)
    return found


def _paths(rules: list[Rule], start: str, end: str, seen=()) -> list[list[int]]:
    """Every chain of rule numbers from start to end that visits no zone twice."""
    found = []
    for number, rule in enumerate(rules, 1):
        if rule.source != start or rule.target in (*seen, start):
            continue
        if rule.target == end:
            found.append([number])
        else:
            found += [[number, *rest] for rest in _paths(rules, rule.target, end, (*seen, start))]
    return found


def _chain_words(pair: tuple[int, int]) -> str:
    return f"Rule {pair[0]}, then rule {pair[1]}"


def _broken(rules: list[Rule], pair: tuple[int, int], start: str, end: str) -> str | None:
    """What is wrong with two rules taken as a chain, or None when they are one."""
    first, second = rules[pair[0] - 1], rules[pair[1] - 1]
    if first.source != start:
        return f"Rule {pair[0]} starts in {first.source}, and the intruder begins in {start}."
    if second.source != first.target:
        return (
            f"Rule {pair[0]} ends in {first.target}, but rule {pair[1]} starts in "
            f"{second.source}, so the two do not join."
        )
    if second.target != end:
        return f"Rule {pair[1]} ends in {second.target}, not in {end}."
    return None


def _chain(rng: Random) -> Draft:
    # Drawn first: a chain of two rules leads there, or none does.
    leads = rng.random() < 0.75
    for _ in range(600):
        zones = _zones(rng, 5)
        start = GUEST
        end, a, b, c = rng.sample([z for z in zones if z != start], 4)
        # A rule into the goal from a zone out of reach gives the wrong chains a true ending.
        pairs = [(start, a), (a, end) if leads else (end, a), (start, b), (c, end)]
        spare = [
            (x, y)
            for x in zones
            for y in zones
            if x != y and (x, y) not in pairs and y not in (start, c) and (x, y) != (start, end)
        ]
        pairs.append(rng.choice(spare))
        ports = [rng.choice(PORTS) for _ in pairs]
        rules = [Rule(x, y, port) for (x, y), port in zip(pairs, ports)]
        rng.shuffle(rules)
        paths = _paths(rules, start, end)
        if leads and (len(paths) != 1 or len(paths[0]) != 2):
            continue
        if not leads and paths:
            continue
        # Wrong chains by whether they begin with the intruder and whether they end at the goal.
        looks: dict[tuple[bool, bool], list[tuple[int, int]]] = {}
        for i in range(1, 6):
            for j in range(1, 6):
                if i == j or not _broken(rules, (i, j), start, end):
                    continue
                ends = (rules[i - 1].source == start, rules[j - 1].target == end)
                if any(ends):
                    looks.setdefault(ends, []).append((i, j))
        both = looks.get((True, True), [])
        half = looks.get((True, False), []) + looks.get((False, True), [])
        # One wrong chain is right at both ends and breaks in the middle.
        if not both:
            continue
        wrong = [rng.choice(both)]
        more = [p for p in (both if rng.random() < 0.5 else half) if p not in wrong]
        rest = [p for p in [*both, *half] if p not in wrong]
        if not more or len(rest) < 2:
            continue
        wrong.append(rng.choice(more))
        if not leads:
            wrong.append(rng.choice([p for p in rest if p not in wrong]))
        break
    else:
        raise Reject("no rules give this answer")
    net = Net(zones, rules)
    if leads:
        right = (_chain_words(tuple(paths[0])), _rules_join(rules, tuple(paths[0])))
    else:
        right = (
            NO_CHAIN,
            f"Following rules out of {start} reaches "
            f"{' and '.join(sorted(_reach(rules, start) - {start}))}, but never {end}.",
        )
    options = [Option(right[0], right[1], True)]
    options += [
        Option(_chain_words(pair), _broken(rules, pair, start, end), False, "wrong-crossing")
        for pair in wrong
    ]
    if leads:
        options.append(Option(NO_CHAIN, f"One does. {right[1]}"))
    first = _address(rng, net, start)
    goal = _address(rng, net, end)
    return Draft(
        stem=[
            paragraph(_intro(rng)),
            *_tables(net),
            paragraph(SUPPOSE.format(start=first, end=goal)),
            paragraph(CHAIN_QUESTION),
        ],
        answer=Choices(tuple(options)),
        explanation=(
            f"{first} is in {start} and {goal} is in {end}. Follow rules from the zone "
            f"they start in. {right[1]}"
        ),
        identity=f"chain {rules} {end} {sorted(zones.items())}",
    )


def _rules_join(rules: list[Rule], pair: tuple[int, int]) -> str:
    first, second = rules[pair[0] - 1], rules[pair[1] - 1]
    return (
        f"Rule {pair[0]} goes from {first.source} to {first.target}, and rule {pair[1]} goes "
        f"on from there to {second.target}."
    )


def _added_words(pair: tuple[str, str], port: int) -> str:
    return f"{pair[0]} to {pair[1]}, port {port}"


def _added(rng: Random) -> Draft:
    # Drawn first: one of the three added rules opens a chain, or none does. Then what the
    # wrong rules look like, so that neither end of a rule tells the answer.
    opens = rng.random() < 0.75
    # Never both: a rule from Guest straight to the goal would answer itself.
    onto_goal, from_guest = rng.choice(((True, False), (False, True), (False, False)))
    place = rng.randrange(3)  # how many rules share more with the other options than the key
    for attempt in range(1200):
        if attempt % 100 == 0:  # some mixes of wrong rules cannot be had: draw another
            goal_count, guest_count = rng.choice((1, 2)), rng.choice((0, 1, 1, 2))
        zones = _zones(rng, 5)
        start = GUEST
        end, a, b, c = rng.sample([z for z in zones if z != start], 4)
        pairs = [(start, a), (end, a), (b, end)]
        spare = [
            (x, y)
            for x in zones
            for y in zones
            if x != y and y not in (start, end, b) and x != start and (x, y) not in pairs
        ]
        pairs += rng.sample(spare, rng.randint(0, 1))
        rules = [Rule(x, y, rng.choice(PORTS)) for x, y in pairs]
        rng.shuffle(rules)
        reached = _reach(rules, start)
        if end in reached or b in reached:
            continue
        have = {(r.source, r.target) for r in rules}
        every = [
            (x, y) for x in zones for y in zones if x != y and y != start and (x, y) not in have
        ]
        works = [p for p in every if end in _reach([*rules, Rule(*p, 0)], start)]
        # Each idle rule looks useful: it ends at the goal, leaves it, or leaves a zone reached.
        tempting = [p for p in every if p not in works and (end in p or p[0] in reached)]
        good = (start if from_guest else a, end if onto_goal else b)
        if good not in works or len(tempting) < 3:
            continue
        wrong = rng.sample(tempting, 3)
        shown = wrong[:2] if opens else wrong
        if sum(p[1] == end for p in shown) != min(goal_count, len(shown)):
            continue
        if sum(p[0] == start for p in shown) != min(guest_count, len(shown)):
            continue
        offered = [good, *shown] if opens else shown
        texts = [_added_words(pair, rng.choice(PORTS)) for pair in offered]
        if not opens:
            break
        scores = distract.sharing([[paragraph(text)] for text in [*texts, NO_ADD]])
        above = sum(score > scores[0] for score in scores[1:])
        above += sum(score == scores[0] for score in scores[1:]) / 2
        if abs(above - place) <= 0.5:
            break
    else:
        raise Reject("no rules give this answer")
    net = Net(zones, rules)

    def idle_why(pair) -> str:
        source, target = pair
        if source == end:
            return f"It opens connections from {end} outward, not into it."
        if source not in reached:
            return (
                f"It would start in {source}, and no chain of rules takes the intruder into "
                f"{source}."
            )
        return f"It reaches {target}, and no rule there leads on to {end}."

    def good_why() -> str:
        source, target = good
        onward = "" if target == end else f" A rule already leads on from {target} to {end}."
        held = (
            f"The intruder starts in {source}"
            if source == start
            else f"The intruder can already take over devices in {source}"
        )
        return f"{held}, so this lets them reach {target}.{onward}"

    if opens:
        options = [Option(texts[0], good_why(), True)]
        options += [
            Option(text, idle_why(p), False, "wrong-crossing") for text, p in zip(texts[1:], shown)
        ]
        options.append(Option(NO_ADD, f"One of them would. {good_why()}"))
        explanation = good_why()
    else:
        none = (
            f"The rules take the intruder as far as {' and '.join(sorted(reached - {start}))}, "
            f"and no listed rule leads from there to {end}."
        )
        options = [Option(NO_ADD, none, True)]
        options += [
            Option(text, idle_why(p), False, "wrong-crossing") for text, p in zip(texts, shown)
        ]
        explanation = none
    first = _address(rng, net, start)
    goal = _address(rng, net, end)
    return Draft(
        stem=[
            paragraph(_intro(rng)),
            *_tables(net),
            paragraph(SUPPOSE.format(start=first, end=goal)),
            paragraph(ADD_QUESTION),
        ],
        answer=Choices(tuple(options)),
        explanation=f"{first} is in {start} and {goal} is in {end}. {explanation}",
        identity=f"add {rules} {end} {sorted(zones.items())} {[o.content for o in options]}",
    )


def zones(rng: Random, level: str) -> Draft:
    # The form is drawn first, so that each takes about half of its level.
    second = rng.random() < 0.5
    if level == "hard":
        return (_added if second else _chain)(rng)
    if not second:
        return _which_rule(rng, level)
    return _reach_zones(rng) if level == "easy" else _two(rng)


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        zones,
        solvers.zones,
        est_seconds={"easy": 45, "medium": 70, "hard": 100},
        lo=("3.3.A", "3.3.B"),
        code="2.C",
        author=AUTHOR,
    )
]


# -- checks for the hand-written questions ----------------------------------------
# Each reads the rule and the facts asked about from the page and returns the answer: an option's
# id, or the value of a number question.


def _words(printed, place="passage"):
    return " ".join(b["text"] for b in getattr(printed, place) if b["type"] == "paragraph")


def _cells(printed):
    (block,) = [b for b in printed.passage if b["type"] == "table"]
    return block["rows"]


def _option(printed, words):
    (found,) = [key for key, content in printed.options.items() if content[0]["text"] == words]
    return found


def _quarter(printed):
    block, parts = re.search(r"splits ([\d./]+) into (\w+) equal", _words(printed)).groups()
    return str(
        ipaddress.ip_network(block).num_addresses // {"two": 2, "four": 4, "eight": 8}[parts]
    )


def _over_limit(printed):
    (found,) = [port for port, limit, seen in _cells(printed) if int(seen) > int(limit)]
    return _option(printed, f"Port {found}")


def _lower_range(printed):
    first, last = re.search(r"lab A gets \.(\d+) to \.(\d+)", _words(printed)).groups()
    (found,) = [
        key
        for key, content in printed.options.items()
        if int(first) <= int(content[0]["text"].rsplit(".", 1)[1]) <= int(last)
    ]
    return found


def _neighbors(printed):
    """The other devices in the segment of the one the worm takes over."""
    taken = re.search(r"takes over the (.+?)\.", _words(printed)).group(1)
    segment = dict(_cells(printed))
    return str(sum(held == segment[taken] for held in segment.values()) - 1)


def _overlap(printed):
    spans = [(name, int(a[1:]), int(b[1:])) for name, a, b in _cells(printed)]
    ((one, other),) = [
        (a[0], b[0]) for i, a in enumerate(spans) for b in spans[i + 1 :] if a[2] >= b[1]
    ]
    return _option(printed, f"{one.capitalize()} and {other}")


def _exposure(printed):
    """Zones from the widest set of people who may connect to the narrowest."""

    def size(who):
        if who == "anyone on the internet":
            return float("inf")
        return sum(int(n) for n in re.findall(r"\d+", who))

    order = sorted(_cells(printed), key=lambda row: -size(row[1]))
    sizes = [size(who) for _, who in order]
    if len(set(sizes)) != len(sizes):
        raise ValueError("two zones are as exposed as each other")
    return _option(printed, ", ".join(zone for zone, _ in order).capitalize())


def _shared_range(printed):
    """Listed devices in the range of 64 that holds the intruder's."""
    text = _words(printed)
    size = int(re.search(r"into ranges of (\d+)", text).group(1))
    held = int(re.search(r"holds the device at \.(\d+)", text).group(1))
    return str(sum(int(last[1:]) // size == held // size for _, last in _cells(printed)))


def _unlisted(printed):
    """The log entry that no rule allows."""
    text = _words(printed)
    rules = re.findall(r"(any host|dmz-web|staff) to (dmz-web|the database) on (\d+)", text)
    (record,) = [b for b in printed.passage if b["type"] == "log"]
    fits = []
    for number, row in enumerate(record["rows"], 1):
        source, target, port = re.fullmatch(r"(.+?) > (\S+) (\d+)", row["text"]).groups()
        source = "staff" if source == "staff PC" else source
        target = "the database" if target == "database" else target
        if not any(
            rule in (source, "any host") and to == target and at == port for rule, to, at in rules
        ):
            fits.append(number)
    (found,) = fits
    return _option(printed, f"Entry {found}")


CHECKS = {
    "s14": _quarter,
    "s17": _over_limit,
    "s19": _lower_range,
    "s21": _neighbors,
    "s23": _overlap,
    "s26": _exposure,
    "s40": _shared_range,
    "s42": _unlisted,
}
