"""Compute licence costs, detector headroom, console budgets and preventable disclosures."""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass
from itertools import combinations

_AMOUNT = r"\$(?:0|[1-9][0-9]*|[1-9][0-9]{0,2}(?:,[0-9]{3})+)"
_NAME = r"[A-Z][A-Za-z]*(?: [A-Z][A-Za-z]*)*"
_POSITIVE = r"[1-9][0-9]*"
_COUNT = rf"(?:0|{_POSITIVE})"
_PERCENT = r"(?:100|[1-9]?[0-9])"


def _dollars(text: str) -> int:
    if not re.fullmatch(_AMOUNT, text):
        raise ValueError(f"expected whole dollars, got {text!r}")
    return int(text[1:].replace(",", ""))


@dataclass(frozen=True)
class LicenceQuote:
    guides: int
    tablets: int
    computers: int
    per_device: int
    pack_cost: int
    pack_size: int

    def cheapest(self, text: str) -> bool:
        """Price a complete purchase against both quoted ways to cover the fleet."""
        devices = self.tablets + self.computers
        pack_covers = self.pack_size >= devices
        lowest_cost = devices * self.per_device
        if pack_covers:
            lowest_cost = min(lowest_cost, self.pack_cost)
        pack = re.fullmatch(rf"Buy a single pack for up to ({_POSITIVE}) devices", text)
        if pack:
            return int(pack[1]) == self.pack_size and pack_covers and self.pack_cost == lowest_cost

        each = re.fullmatch(rf"Buy licences for each of the ({_POSITIVE}) (guides|tablets)", text)
        fleet = re.fullmatch(rf"Buy licences for the ({_POSITIVE}) devices", text)
        if each:
            count = int(each[1])
            if count != (self.guides if each[2] == "guides" else self.tablets):
                return False
        elif fleet:
            count = int(fleet[1])
        else:
            raise ValueError("expected a single pack or a licence count for guides or devices")
        return count >= devices and count * self.per_device == lowest_cost


def licence_quote(stem: str) -> LicenceQuote:
    match = re.fullmatch(
        rf"{_NAME} has ({_POSITIVE}) guides, ({_POSITIVE}) shared tablets and "
        rf"({_POSITIVE}) desk computers\. The same detector costs (\S+) per device annually "
        rf"or (\S+) for a ({_POSITIVE})-device pack\. Which purchase best covers the tablets "
        r"and computers for a year at the lowest cost\?",
        stem,
    )
    if not match:
        raise ValueError("give fleet counts and annual device and pack prices for lowest cost")
    return LicenceQuote(
        int(match[1]),
        int(match[2]),
        int(match[3]),
        _dollars(match[4]),
        _dollars(match[5]),
        int(match[6]),
    )


COMPACT_COSTS = re.compile(rf"\(({_AMOUNT}), ({_AMOUNT})\)")
PAIRED_COST_QUESTION = (
    "Which monthly totals (without the plan, then with it) best justify that choice for "
    "monitoring all files critical to production?"
)


def integrity_cost(stem: str) -> tuple[int, int]:
    """Price the critical files locally and with a plan covering the oven settings."""
    counts = {"two": 2, "three": 3, "four": 4, "five": 5}
    match = re.fullmatch(
        rf"{_NAME} uses ({'|'.join(counts)}) recipe files and one oven settings file\. "
        r"An error in any of them can spoil a batch\. Menu files affect just the display\. "
        r"A (\S+) monthly plan checks only the oven settings and menus for changes\. "
        r"Local digest checks cost (\S+) per file monthly, with or without the plan\. "
        r"With a (\S+) monthly budget, the bakery chose local checks alone\. "
        rf"(?:{re.escape(PAIRED_COST_QUESTION)}|"
        r"Which cost comparison best justifies that choice for monitoring files "
        r"critical to production\?)",
        stem,
    )
    if not match:
        raise ValueError("give the recipe count, plan coverage, local rate and monthly budget")
    recipes = counts[match[1]]
    plan, rate, budget = map(_dollars, match.groups()[1:])
    local = (recipes + 1) * rate
    supplemented = plan + recipes * rate
    if local > budget or local >= supplemented:
        raise ValueError("local checks alone must be affordable and cheaper for full coverage")
    return local, supplemented


def integrity_claim(text: str, *, paired: bool = False) -> tuple[int, int]:
    match = (
        COMPACT_COSTS.fullmatch(text)
        if paired
        else re.fullmatch(
            r"Coverage costs (\S+) with local checks alone and (\S+) with the plan", text
        )
    )
    if not match:
        raise ValueError("give both monthly coverage costs")
    return _dollars(match[1]), _dollars(match[2])


def _reserve_claims(text: str) -> dict[str, tuple[bool, bool]]:
    """Read one (processor, memory) assessment for each detector."""
    claims = {}
    for clause in text.split(". "):
        match = re.fullmatch(
            r"(Signature matching|Anomaly analysis) meets "
            r"(?:both reserves|one reserve \((processor|memory)\))",
            clause,
        )
        if not match or match[1].lower() in claims:
            raise ValueError("name each detector once and state which reserves it meets")
        claims[match[1].lower()] = {
            None: (True, True),
            "processor": (True, False),
            "memory": (False, True),
        }[match[2]]
    if len(claims) != 2:
        raise ValueError("assess both detectors")
    return claims


@dataclass(frozen=True)
class Broadcast:
    cpu_reserve: int
    memory_reserve: int
    free_memory: int
    remaining: dict[str, tuple[int, int]]
    paired: bool = False

    def assessment(self, text: str) -> bool:
        """Check each reserve independently, including any implied shortfall."""
        met = {
            method: (cpu >= self.cpu_reserve, mb >= self.memory_reserve)
            for method, (cpu, mb) in self.remaining.items()
        }
        if self.paired:
            return _reserve_claims(text) == met

        fits = {method: all(reserves) for method, reserves in met.items()}
        if text == "Use either method because each fits in the free capacity":
            return all(fits.values())
        neither = re.fullmatch(
            rf"Use neither method because each consumes more than ({_COUNT}) MB", text
        )
        if neither:
            # A consumption threshold rules both out only if it reaches the usable memory.
            threshold = int(neither[1])
            return threshold >= self.free_memory - self.memory_reserve and all(
                self.free_memory - mb > threshold for _, mb in self.remaining.values()
            )
        single = re.fullmatch(
            rf"Use (signature matching|anomaly analysis) because it leaves "
            rf"(?:({_PERCENT})% and )?({_COUNT}) MB(?: for audio)?",
            text,
        )
        if not single:
            raise ValueError("expected a detector and its remaining resources, either or neither")
        method, cpu, mb = single.groups()
        left_cpu, left_mb = self.remaining[method]
        return fits[method] and (cpu is None or int(cpu) == left_cpu) and int(mb) == left_mb


def broadcast(stem: str) -> Broadcast:
    match = re.fullmatch(
        rf"During broadcasts, a computer has ({_PERCENT})% of its processor capacity and "
        rf"({_COUNT}) MB of memory free\. Audio needs ({_PERCENT})% of total processor "
        rf"capacity and ({_COUNT}) MB kept in reserve\. A signature detector uses "
        rf"({_PERCENT})% and ({_COUNT}) MB at peak\. An anomaly detector uses "
        rf"({_PERCENT})% and ({_COUNT}) MB(?:"
        r"\. Which assessment best preserves both reserves while monitoring locally\?"
        r"|(?P<paired> at peak\. Which assessment best identifies the detectors suitable "
        r"for local monitoring if run one at a time\?))",
        stem,
    )
    if not match:
        raise ValueError("give free capacity, audio reserves and both detectors' CPU and MB use")
    cpu, mb, audio_cpu, audio_mb, sig_cpu, sig_mb, anomaly_cpu, anomaly_mb = map(
        int, match.groups()[:-1]
    )
    if audio_cpu > cpu or audio_mb > mb:
        raise ValueError("the audio reserves exceed the free capacity before monitoring")
    remaining = {
        "signature matching": (cpu - sig_cpu, mb - sig_mb),
        "anomaly analysis": (cpu - anomaly_cpu, mb - anomaly_mb),
    }
    return Broadcast(audio_cpu, audio_mb, mb, remaining, paired=match["paired"] is not None)


def console_budget(
    stem: str, columns: Sequence[str], rows: Sequence[Sequence[str]]
) -> tuple[set[str], tuple[str, int] | None]:
    """Find the best affordable central quote independently of claimed savings."""
    match = re.fullmatch(
        rf"{_NAME} needs alerts from ({_POSITIVE}) computers in one console\. "
        r"The annual limit is (\S+)\. Each fixed fee applies once\. Which offer best meets "
        r"the requirement while leaving the most money for other expenses\?",
        stem,
    )
    if not match:
        raise ValueError("ask for one console, an annual limit and a single fixed fee per offer")
    devices, limit = int(match[1]), _dollars(match[2])
    fields = ("Offer", "Per device", "Fixed fee", "Alert location")
    if sorted(columns) != sorted(fields) or len(rows) != 4:
        raise ValueError(f"print four quotes with columns {', '.join(fields)}")
    indices = [columns.index(field) for field in fields]
    offers = set()
    savings = {}
    for row in rows:
        if len(row) != len(fields):
            raise ValueError("each quote must have four cells")
        name, rate, fee, location = (row[i].strip() for i in indices)
        if not re.fullmatch(r"[A-Z]", name) or name in offers:
            raise ValueError(f"expected a distinct offer letter, got {name!r}")
        offers.add(name)
        left = limit - devices * _dollars(rate) - _dollars(fee)
        if location not in {"Central console", "Individual devices"}:
            raise ValueError(f"unknown alert location for offer {name}")
        if location == "Central console" and left >= 0:
            savings[name] = left
    if not savings:
        return offers, None
    best = max(savings.values())
    winners = [name for name, left in savings.items() if left == best]
    if len(winners) > 1:
        raise ValueError(f"best central offer is not unique: {', '.join(winners)}")
    return offers, (winners[0], best)


def offer_claim(text: str) -> tuple[str, int]:
    match = re.fullmatch(r"Offer ([A-Z]), leaving (\S+) unspent", text)
    if not match:
        raise ValueError("expected an offer letter and the amount left unspent")
    return match[1], _dollars(match[2])


def console_coverage(
    stem: str, columns: Sequence[str], rows: Sequence[Sequence[str]]
) -> tuple[set[str], frozenset[str] | None]:
    """Price every assignment, including local monitoring outside the console."""
    question = re.fullmatch(
        rf"{_NAME} has (\S+) to monitor every computer for a year\. Choose one plan per "
        r"group\. The ([a-z ]+) need console alerts\. Groups left off the console use local "
        r"alerts\. Which choice best meets these requirements while sending alerts from the "
        r"most computers to one console\?",
        stem,
    )
    if not question:
        raise ValueError("give a yearly budget, required console group and local fallback")
    budget, required = _dollars(question[1]), question[2]
    fields = ("Group", "Computers", "Local alerts", "Console alerts")
    if sorted(columns) != sorted(fields) or len(rows) != 3:
        raise ValueError(f"print three groups with columns {', '.join(fields)}")
    indices = [columns.index(field) for field in fields]
    counts = {}
    upgrade = {}
    base = 0
    for row in rows:
        if len(row) != len(fields):
            raise ValueError("each group needs a count and both prices")
        name, count, local, central = (row[i].strip() for i in indices)
        name = name.lower()
        if not re.fullmatch(r"[a-z]+(?: [a-z]+)?", name) or name in counts:
            raise ValueError(f"expected a distinct group name, got {name!r}")
        if not re.fullmatch(_POSITIVE, count):
            raise ValueError(f"expected a positive computer count for {name}")
        counts[name] = int(count)
        local_rate = _dollars(local)
        base += counts[name] * local_rate
        upgrade[name] = counts[name] * (_dollars(central) - local_rate)
    if required not in counts:
        raise ValueError(f"missing required group {required!r}")
    coverage = {}
    for size in range(1, len(counts) + 1):
        for groups in combinations(counts, size):
            if required in groups and base + sum(upgrade[g] for g in groups) <= budget:
                coverage[frozenset(groups)] = sum(counts[g] for g in groups)
    if not coverage:
        return set(counts), None
    most = max(coverage.values())
    winners = [groups for groups, total in coverage.items() if total == most]
    if len(winners) != 1:
        raise ValueError("maximum console coverage is not unique")
    return set(counts), winners[0]


def console_groups(text: str) -> frozenset[str]:
    match = re.fullmatch(r"Use console alerts for the (.+?)( alone| and .+)", text)
    if not match:
        raise ValueError("name a single console group alone or two joined by 'and'")
    first, rest = match.groups()
    if rest == " alone":
        return frozenset({first})
    second = rest.removeprefix(" and ")
    if first == second:
        raise ValueError("expected distinct console groups")
    return frozenset({first, second})


_COMPUTER = r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*"


def local_copies(stem: str) -> bool:
    match = re.fullmatch(
        rf"An intruder bypassed network controls at {_NAME}\. Endpoint alerts show the intruder’s "
        r"four programs copying private orders from local disks to directly attached drives "
        r"without further input\. The batches do not overlap\. Staff can take one action before "
        r"the next order is copied\. Which response would prevent the most orders from reaching "
        r"the drives\?",
        stem,
    )
    return match is not None


def copy_response(text: str) -> tuple[str, int]:
    """A network disconnection leaves an autonomous local copy running."""
    match = re.fullmatch(
        rf"(?:Stop the copy program on ({_COMPUTER})|Disconnect ({_COMPUTER}) from the network) "
        rf"\(({_COUNT}) of ({_POSITIVE}) orders copied\)",
        text,
    )
    if not match:
        raise ValueError("expected an endpoint response and local copy counts")
    stop, disconnect, copied, total = match.groups()
    remaining = int(total) - int(copied)
    if remaining <= 0:
        raise ValueError("expected an unfinished copy")
    return (stop, remaining) if stop else (disconnect, 0)


def check_disclosure(stem: str) -> None:
    if not re.fullmatch(
        rf"At {_NAME}, (?:four|4) computers are leaking private orders after an intruder "
        r"bypassed network controls\. Staff can stop (?:one|1) transfer through an endpoint "
        r"alert before the others finish\. Orders have equal value and do not overlap\. "
        r"Which response best limits further disclosure\?",
        stem,
    ):
        raise ValueError("specify one stop among four transfers of equal, disjoint orders")


def unsent_orders(text: str) -> tuple[str, int]:
    match = re.fullmatch(
        rf"Stop ({_COMPUTER}) with ({_COUNT}) of ({_POSITIVE}) orders sent",
        text,
    )
    if not match:
        raise ValueError("expected a computer and the sent and total order counts")
    sent, total = int(match[2]), int(match[3])
    if sent > total:
        raise ValueError("orders sent cannot exceed the total")
    return match[1], total - sent
