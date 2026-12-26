"""Topic 3.4: ports of the packet trace and rule order drills.

The drill draws each packet and the firewall helper decides it; solvers/topic_3_4.py proves every
key from the print. A trace table is built around where the key's rule number is to stand among
the four offered: its other rows match the packet or fail it in one column. Rule swaps include
moves that change nothing, which the drill itself leaves out.
"""

from __future__ import annotations

import ipaddress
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


# -- checks for the hand-written questions ----------------------------------------
# Each reads the rules and the facts asked about from the page and returns the answer: an option's
# id, or the value of a number question.

_RULE = re.compile(
    r"(Allow|Deny) (inbound|outbound) (TCP|UDP|ALL) (?:port )?(\d+|ALL) from (.+?);?"
)


def _page(printed, place="passage"):
    return " ".join(b["text"] for b in getattr(printed, place) if b["type"] == "paragraph")


def _lists(printed):
    return [[_RULE.fullmatch(item) for item in b["items"]] for b in _blocks_of(printed, "list")]


def _blocks_of(printed, kind):
    return [b for b in printed.passage if b["type"] == kind]


def _code(printed):
    (block,) = _blocks_of(printed, "code")
    return _RULE.fullmatch(block["text"].replace("\n", " "))


def _list(printed):
    (rules,) = _lists(printed)
    return [rule.groups() for rule in rules]


def _within(address: str, source: str) -> bool:
    if source == "ALL":
        return True
    host = ipaddress.ip_address(address)
    if " - " in source:
        first, last = (ipaddress.ip_address(end) for end in source.split(" - "))
        return first <= host <= last
    return host in ipaddress.ip_network(source)


def _first(rules, direction, protocol, port, source):
    """The number and action of the first rule that fits, or None."""
    for number, (action, way, carried, at, held) in enumerate(rules, 1):
        if way == direction and carried in (protocol, "ALL") and at in (str(port), "ALL"):
            if _within(source, held):
                return number, action
    return None


def _option(printed, words):
    (found,) = [key for key, content in printed.options.items() if content[0]["text"] == words]
    return found


def _swapped(printed):
    """The one offered attempt that the list treats differently once two rules change places."""
    (listing,) = [block for block in printed.stem if block["type"] == "list"]
    rules = [_RULE.fullmatch(item).groups() for item in listing["items"]]
    swap = re.search(r"swaps rules (\d) and (\d)", _page(printed, "stem"))
    first, second = (int(number) - 1 for number in swap.groups())
    swapped = list(rules)
    swapped[first], swapped[second] = rules[second], rules[first]

    def differs(content) -> bool:
        protocol, port, source = re.fullmatch(
            r"(TCP|UDP) port (\d+) from ([\d.]+)", content[0]["text"]
        ).groups()
        before, after = (
            _first(listed, "inbound", protocol, port, source)[1] for listed in (rules, swapped)
        )
        return before != after

    (found,) = [key for key, content in printed.options.items() if differs(content)]
    return found


def _rule_option(printed):
    """The offered rule that says what the requirement asks."""
    block, port = re.search(
        r"on ([\d./]+) are not to use SSH, TCP port (\d+)", _page(printed)
    ).groups()
    return _option(printed, f"Deny inbound TCP port {port} from {block};")


def _packet(text):
    way, protocol, port, source = re.search(
        r"(inbound|outbound) (TCP|UDP) port (\d+) from ([\d.]+\d)", text
    ).groups()
    return way, protocol, port, source


def _default(printed):
    """The first rule that fits, or else the default the page states."""
    hit = _first(_list(printed), *_packet(_page(printed)))
    if hit is None:
        default = re.search(r"fits no rule is (allowed|denied)", _page(printed)).group(1)
        verb = {"allowed": "Allows", "denied": "Denies"}[default]
        return _option(printed, f"{verb} it by the default")
    return _option(printed, f"{'Allows' if hit[1] == 'Allow' else 'Denies'} it under rule {hit[0]}")


def _outward(printed):
    """A request leaves only if an outbound rule lets its port out."""
    port = re.search(r"page on TCP port (\d+)", _page(printed)).group(1)
    (block,) = _blocks_of(printed, "list")
    allowed = [
        found.group(1)
        for item in block["items"]
        if (found := re.fullmatch(r"Outbound: Allow TCP port (\d+) from the office", item))
    ]
    if port in allowed:
        raise ValueError("the request is let out")
    return _option(printed, f"The request is dropped, as no rule lets port {port} out")


def _dead_rule(printed):
    """The rule whose every packet an earlier rule already fits."""
    rules = _list(printed)

    def covers(early, late):
        _, way, carried, at, held = early
        _, way2, carried2, at2, held2 = late
        wide = ipaddress.ip_network(held)
        return (
            way == way2
            and carried in (carried2, "ALL")
            and at in (at2, "ALL")
            and ipaddress.ip_network(held2).subnet_of(wide)
        )

    (found,) = [
        number
        for number, rule in enumerate(rules, 1)
        if any(covers(early, rule) for early in rules[: number - 1])
    ]
    return _option(printed, f"Rule {found}")


def _crossed(printed):
    """The firewalls of the segment left and the segment entered."""
    (block,) = _blocks_of(printed, "list")
    wall = {}
    for item in block["items"]:
        name, where = item.split(": ", 1)
        wall[where.removesuffix(" segment")] = name
    start, end = re.search(
        r"request from a (\w+) phone to the (\w+) server", _page(printed, "stem")
    ).groups()
    return _option(printed, f"{wall[start]} and {wall[end]}")


def _carries(printed):
    """A rule read back in plain words."""
    action, way, _, port, _ = _code(printed).groups()
    service = {"22": "SSH", "23": "Telnet"}[port]
    who, turn = ("outside", "inward") if way == "inbound" else ("inside", "outward")
    if action != "Deny":
        raise ValueError("the rule does not deny")
    return _option(printed, f"No {who} computer may open {service} {turn}")


def _new_first(printed):
    """The one offered claim that holds once the deny stands at the top."""
    added = _RULE.fullmatch(_page(printed).split("“")[1].split("”")[0]).groups()
    old = _list(printed)
    rules = [added, *old]
    admin = re.fullmatch(r"[\d.]+", old[0][4]).group()
    inside = str(ipaddress.ip_network(added[4])[200])
    outside = "192.0.2.1"

    def hit(port, source):
        number, action = _first(rules, "inbound", "TCP", port, source)
        return action == "Allow", number

    claims = {
        f"It takes SSH away from {admin}": not hit(22, admin)[0],
        "It takes the web page from those outside the block": not hit(443, outside)[0],
        f"It leaves {admin} its SSH through rule 1": hit(22, admin) == (True, 2),
        "It leaves the block its web page through rule 2": hit(443, inside) == (True, 3),
    }
    (found,) = [words for words, holds in claims.items() if holds]
    return _option(printed, found)


def _lookups(printed):
    """Which field of rule 1 the lookups miss."""
    rules = _list(printed)
    block = re.search(r"computers on ([\d./]+) send", _page(printed)).group(1)
    protocol, port = re.search(r"by (\w+) to port (\d+)", _page(printed)).groups()
    host = str(ipaddress.ip_network(block)[9])
    if _first(rules, "inbound", protocol, port, host)[1] != "Deny":
        raise ValueError("the lookups are not refused")
    _, _, carried, at, held = rules[0]
    if carried not in (protocol, "ALL"):
        words = f"Rule 1 names {carried}, so {protocol} lookups fall to rule {len(rules)}"
        return _option(printed, words)
    if at in (port, "ALL") and not _within(host, held):
        return _option(printed, "Rule 1’s block leaves out the office computers")
    raise ValueError("rule 1 fails on a field no option names")


def _wrong_field(printed):
    action, way, _, port, source = _code(printed).groups()
    wanted_source, wanted_port = re.search(
        r"station, ([\d.]+\d), is to open .+? on TCP port (\d+)", _page(printed)
    ).groups()
    fields = {
        "The action": action != "Allow",
        "The direction": way != "inbound",
        "The port": port != wanted_port,
        "The source": source != wanted_source,
    }
    (found,) = [words for words, wrong in fields.items() if wrong]
    return _option(printed, found)


def _reply(printed):
    """The packet that is the recorded connection turned round."""
    (record,) = _blocks_of(printed, "log")
    inside, out, host, port = re.fullmatch(
        r"open: (\.\d+) port (\d+) > (\.\d+) port (\d+)", record["rows"][0]["text"]
    ).groups()
    wanted = f"from {host} port {port} to {inside} port {out}"
    (block,) = _blocks_of(printed, "list")
    return _option(printed, f"Packet {block['items'].index(wanted) + 1}")


def _denied(printed):
    rules = _list(printed)
    (packets,) = _blocks_of(printed, "table")
    count = 0
    for _, carried, source in packets["rows"]:
        protocol, port = carried.split()
        hit = _first(rules, "inbound", protocol, port, source)
        count += hit is None or hit[1] == "Deny"
    return str(count)


def _unexplained(printed):
    rules = _list(printed)
    (record,) = _blocks_of(printed, "log")
    odd = []
    for number, row in enumerate(record["rows"], 1):
        protocol, port, source, did = re.fullmatch(
            r"(\w+) (\d+) from ([\d.]+) +(\w+)", row["text"]
        ).groups()
        action = _first(rules, "inbound", protocol, port, source)[1]
        if (action == "Allow") != (did == "allowed"):
            odd.append(number)
    (found,) = odd
    return _option(printed, f"Entry {found}")


def _stops_at(printed):
    text = _page(printed)
    source = re.search(r"office PC, ([\d.]+\d),", text).group(1)
    port = re.search(r"on TCP port (\d+)", text).group(1)
    outward, inward = [[r.groups() for r in rules] for rules in _lists(printed)]
    for name, rules, way in (("Office", outward, "outbound"), ("Server", inward, "inbound")):
        number, action = _first(rules, way, "TCP", port, source)
        if action == "Deny":
            return _option(printed, f"{name} firewall, rule {number}")
    raise ValueError("nothing stops the request")


def _ordering(printed):
    """The offered order under which each kind of sender gets what the requirement says."""
    text = _page(printed)
    low, high = re.search(r"admins on ([\d.]+\d) - ([\d.]+\d)", text).groups()
    lost = re.search(r"lost laptop, ([\d.]+\d)\.", text).group(1)
    block = re.search(r"Others on ([\d./]+) may not", text).group(1)
    stem = low.rsplit(".", 1)[0]
    sources = {".0 - .63": f"{low} - {high}", ".9": lost, "the /24": block}
    lines = {}
    (listed,) = _blocks_of(printed, "list")
    for item in listed["items"]:
        name, action, port, source = re.fullmatch(
            r"(\w): (Allow|Deny) TCP (\d+|ALL) from (.+)", item
        ).groups()
        source = sources.get(source, source.replace(".0 - .", f"{stem}.0 - {stem}."))
        lines[name] = (action, "inbound", "TCP", port, source)
    admins = range(int(low.rsplit(".", 1)[1]), int(high.rsplit(".", 1)[1]) + 1)

    def meets(order):
        rules = [lines[name] for name in order.split(", ")]
        for last in range(256):
            host = f"{stem}.{last}"
            for port in (22, 80):
                hit = _first(rules, "inbound", "TCP", port, host)
                allowed = hit is not None and hit[1] == "Allow"
                wanted = port != 22 or (last in admins and host != lost)
                if allowed != wanted:
                    return False
        return True

    (found,) = [k for k, c in printed.options.items() if meets(c[0]["text"])]
    return found


def _extra(printed):
    low, high, block = re.search(
        r"admit ([\d.]+\d) - ([\d.]+\d)\. .+ as ([\d./]+\d)\.", _page(printed)
    ).groups()
    intended = int(ipaddress.ip_address(high)) - int(ipaddress.ip_address(low)) + 1
    return str(ipaddress.ip_network(block).num_addresses - intended)


def _asked(words: str):
    """A test or an attempt, as the port and the source."""
    kind, source = re.fullmatch(r"(?:A |An )?(.+?) from ([\d.]+)", words).groups()
    port = {"web request": 443, "SSH request": 22}.get(kind) or int(kind.split()[-1])
    return port, source


def _shows_fault(printed):
    rules = _list(printed)
    kept = re.search(r"keep ([\d.]+\d) off the web page", _page(printed)).group(1)
    block = ipaddress.ip_network(rules[0][4])
    found = []
    for key, content in printed.options.items():
        port, source = _asked(content[0]["text"])
        wanted = port == 443 and source != kept and ipaddress.ip_address(source) in block
        if (_first(rules, "inbound", "TCP", port, source)[1] == "Allow") != wanted:
            found.append(key)
    (only,) = found
    return only


def _still_in(printed):
    rules = _list(printed)
    blocked = re.search(r"attacker at ([\d.]+\d)\.", _page(printed)).group(1)
    other = re.search(r"also use ([\d.]+\d)\.", _page(printed)).group(1)
    found = []
    for key, content in printed.options.items():
        port, source = _asked(content[0]["text"])
        assert source in (blocked, other)
        if _first(rules, "inbound", "TCP", port, source)[1] == "Allow":
            found.append(key)
    (only,) = found
    return only


CHECKS = {
    "s09": _swapped,
    "s19": _rule_option,
    "s23": _default,
    "s24": _outward,
    "s25": _dead_rule,
    "s27": _crossed,
    "s29": _carries,
    "s30": _new_first,
    "s31": _lookups,
    "s32": _wrong_field,
    "s34": _reply,
    "s36": _denied,
    "s37": _unexplained,
    "s39": _stops_at,
    "s41": _ordering,
    "s42": _extra,
    "s43": _shows_fault,
    "s44": _still_in,
}
