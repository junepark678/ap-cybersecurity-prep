"""Machine checks for the written questions of cy-4-3.

Each check works out the answer again from what the question prints: its tables, its rule lists and
the policy or standard that it states. The firewall checks run the printed rules.
"""

from __future__ import annotations

import re
from ipaddress import ip_address, ip_network

from apcy.trainer.template import plain_text

_TIMES = {"hourly": 1 / 24, "daily": 1, "weekly": 7, "monthly": 30}


def _blocks(q, kind: str) -> list[dict]:
    return [block for block in q.passage if block["type"] == kind]


def _one(found: list, what: str):
    if len(found) != 1:
        raise ValueError(f"{len(found)} {what} fit")
    return found[0]


def _rows(q) -> list[list[str]]:
    return _one(_blocks(q, "table"), "tables")["rows"]


def _lines(q) -> list[str]:
    return _one(_blocks(q, "code"), "code blocks")["text"].splitlines()


def _option(q, text: str) -> str:
    """The one option that reads ``text``."""
    found = [i for i, content in q.options.items() if plain_text(content) == text]
    return _one(found, f"options reading {text!r}")


def _which(q, fits) -> str:
    """The one option whose text passes ``fits``."""
    found = [i for i, content in q.options.items() if fits(plain_text(content))]
    return _one(found, "options")


def _inside(address: str, source: str) -> bool:
    return source == "any" or ip_address(address) in ip_network(source)


def _s15(q) -> str:
    """The user who installed later than the policy's number of days after the notice."""
    story = plain_text(q.passage)
    days = int(re.search(r"within (\d+) days of its notice", story)[1])
    notice = int(re.search(r"notice came on March (\d+)", story)[1])
    late = [user for user, _, done in _rows(q) if int(done.split()[1]) > notice + days]
    return _option(q, _one(late, "users"))


def _s23(q) -> str:
    """The computer that updates or scans less often than it is allowed to, if there is one."""
    story = plain_text(q.passage)
    updates, scan = re.search(
        r"updates at least (\w+) and a full scan at least (\w+)", story
    ).groups()
    unit = re.search(r"no network link may take updates by drive each (\w+)", story)[1]
    by_drive = _TIMES[f"{unit}ly"]
    short = []
    for name, often, link in _rows(q):
        takes, scans = often.split(", ")
        rarely_scanned = _TIMES[scans] > _TIMES[scan]
        stale = _TIMES[takes] > (_TIMES[updates] if link == "yes" else by_drive)
        if rarely_scanned or stale:
            short.append(f"{name}, on its {'scan' if rarely_scanned else 'updates'}")
    if not short:
        return _option(q, "No computer falls short")
    return _option(q, _one(short, "computers"))


def _s24(q) -> str:
    """The file whose bytes hold the signature's run."""
    run = _one(_lines(q), "lines").split(": ")[1].replace(" ", "")
    hit = [name for name, held in _rows(q) if run in held.replace(" ", "").replace(".", "")]
    return _option(q, _one(hit, "files"))


def _s32(q) -> str:
    """The computer in the affected range that lacks the named hotfix."""
    story = plain_text(q.passage)
    low, high, hotfix = re.search(
        r"versions ([\d.]+) to ([\d.]+) have the flaw unless hotfix (\w+)", story
    ).groups()

    def number(version: str) -> tuple[int, ...]:
        return tuple(int(part) for part in version.split("."))

    hit = [
        name
        for name, version, fixes in _rows(q)
        if number(low) <= number(version) <= number(high) and hotfix not in fixes.split(", ")
    ]
    return _option(q, _one(hit, "computers"))


def _s35(q) -> str:
    """Run each option's connection down the printed program rules."""
    rules = [re.match(r"\d (\w+) +out (\S+) +to (\S+)", line).groups() for line in _lines(q)]

    def allowed(connection: str) -> bool:
        program, destination = connection.split(" to ")
        for action, named, target in rules:
            if named in ("any", program) and target in ("any", destination):
                return action == "allow"
        return False

    return _which(q, allowed)


def _s36(q) -> str:
    """The change that keeps the office's mail coming in, shuts others out and keeps sending."""
    office = ip_network(re.search(r"office PCs, ([\d./]+),", plain_text(q.passage))[1])
    printed = []
    for line in _lines(q):
        action, way, scope = re.match(
            r"\d (\w+) (in|out) +tcp 25 (?:from|to) +(\S+)", line
        ).groups()
        printed.append((action, way, scope))

    def passes(rules, way: str, address: str) -> bool:
        for action, direction, scope in rules:
            if direction == way and _inside(address, scope):
                return action == "allow"
        return False  # unmatched connections are denied

    def works(text: str) -> bool:
        rules = list(printed)
        if found := re.match(r"Change rule 1 to take mail from (\S+) alone", text):
            rules[0] = ("allow", "in", found[1])
        elif found := re.match(r"Change rule 2 to send mail to (\S+) alone", text):
            rules[1] = ("allow", "out", found[1])
        elif text.startswith("Delete rule 1"):
            del rules[0]
        elif text.startswith("Add below rule 2 a deny in"):
            rules.append(("deny", "in", "any"))
        else:
            raise ValueError(f"an unknown change: {text!r}")
        inside = str(office[10])
        outside = ("10.64.7.7", "203.0.113.72")
        return (
            passes(rules, "in", inside)
            and not any(passes(rules, "in", address) for address in outside)
            and passes(rules, "out", "203.0.113.73")
        )

    return _which(q, works)


def _s38(q) -> str:
    """The order under which the three kinds of source get what the passage asks."""
    story = plain_text(q.passage)
    desk = re.search(r"help desk PC, ([\d.]+), may use remote sign-in", story)[1]
    office = re.search(r"rest of its office, ([\d./]+), may not", story)[1]
    staff = re.search(r"Other staff in ([\d./]+) may", story)[1]
    (items,) = [block["items"] for block in _blocks(q, "list")]
    rules = [re.match(r"(Allow|Deny) SSH from ([\d./]+)", item).groups() for item in items]
    other_office = str(next(a for a in ip_network(office).hosts() if str(a) != desk))
    other_staff = str(next(a for a in ip_network(staff).hosts() if a not in ip_network(office)))
    wanted = {desk: True, other_office: False, other_staff: True}

    def passes(order: list[int], address: str) -> bool:
        for number in order:
            action, source = rules[number - 1]
            if _inside(address, source):
                return action == "Allow"
        return False

    def works(text: str) -> bool:
        order = [int(n) for n in text.split(", ")]
        return all(passes(order, address) is want for address, want in wanted.items())

    return _which(q, works)


def _s39(q) -> str:
    """Run the printed rules on wanted and unwanted connections."""
    story = plain_text(q.passage)
    staff = re.search(r"let staff, ([\d./]+), open", story)[1]
    reports = re.search(r"send reports to ([\d.]+) on TCP", story)[1]
    rules = [
        re.match(r"\d (\w+) +(in|out) +tcp (\d+) (?:from|to) +([\d./]+)", line).groups()
        for line in _lines(q)
    ]

    def passes(way: str, port: str, address: str) -> bool:
        for action, direction, number, other in rules:
            if direction == way and number == port and _inside(address, other):
                return action == "allow"
        return False

    inside = str(next(ip_network(staff).hosts()))
    meets = (
        passes("in", "443", inside)
        and passes("out", "443", reports)
        and not passes("in", "443", "203.0.113.72")
        and not passes("in", "22", inside)
        and not passes("out", "443", "203.0.113.72")
        and not passes("out", "21", reports)
    )
    if not meets:
        raise ValueError("the printed rules do not meet the requirement")
    return _which(q, lambda text: text.startswith("No change"))


def _s44(q) -> int:
    """Count the connections that the first matching rule allows."""
    rules = [re.match(r"\d (\w+) +tcp (\d+) +from (\S+)", line).groups() for line in _lines(q)]
    (items,) = [block["items"] for block in _blocks(q, "list")]
    total = 0
    for item in items:
        address, port = item.split(" to TCP ")
        for action, number, source in rules:
            if number == port and _inside(address, source):
                total += action == "allow"
                break
    return total


def _s30(q) -> int:
    """The days from the fix's release to its install."""
    story = plain_text(q.passage)
    released = int(re.search(r"released the fix on March (\d+)", story)[1])
    installed = int(re.search(r"installed it on March (\d+)", story)[1])
    return installed - released


def _s34(q) -> int:
    """The sign-ins with no password before the update."""
    used = 0
    for row in _one(_blocks(q, "log"), "logs")["rows"]:
        if " update " in row["text"]:
            return used
        used += row["text"].endswith("no password")
    raise ValueError("the log records no update")


CHECKS = {
    "s15": _s15,
    "s23": _s23,
    "s24": _s24,
    "s30": _s30,
    "s32": _s32,
    "s34": _s34,
    "s35": _s35,
    "s36": _s36,
    "s38": _s38,
    "s39": _s39,
    "s44": _s44,
}
