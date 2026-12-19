"""Check publication history, browser exposure, backup power and guard assignments."""

import re
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass, field
from decimal import Decimal

from apcy.verify.helpers import logs
from apcy.verify.items import ParsedItem, Table, block_text
from apcy.verify.registry import hook

_NAME = r"[A-Z][A-Za-z]*(?: [A-Z][A-Za-z]*)*"
_USER = r"[a-z][a-z0-9]*"
_POS = r"[1-9][0-9]*"
_HM = r"(?:[01][0-9]|2[0-3]):[0-5][0-9]"
_CLOCK = rf"{_HM}:[0-5][0-9]"


def _match(pattern: str, text: str, expected: str) -> re.Match[str]:
    match = re.fullmatch(pattern, text)
    if not match:
        raise ValueError(f"expected {expected}, got {text!r}")
    return match


def _question(item: ParsedItem, kind: str, pattern: str) -> re.Match[str]:
    if [b["type"] for b in item.stimulus] != ["paragraph", kind]:
        raise ValueError(f"print an introduction and one {kind}")
    if len(item.stem) != 1 or item.stem[0]["type"] != "paragraph":
        raise ValueError("print one question paragraph")
    return _match(pattern, item.stem_text, "the complete question with its scope")


def _choices[T](item: ParsedItem, read: Callable[[str], T]) -> list[T]:
    if len(item.options) != 4:
        raise ValueError("print four options")
    choices = []
    for option in item.options:
        if len(option.blocks) != 1 or option.blocks[0]["type"] != "paragraph":
            raise ValueError(f"option {option.label}: expected one paragraph")
        try:
            choice = read(option.text)
            if choice in choices:
                raise ValueError("duplicate choice")
        except ValueError as error:
            raise ValueError(f"option {option.label}: {error}") from error
        choices.append(choice)
    return choices


# The publication and the browser display both refer to a particular revision of one notice.
type Revision = tuple[str, str]
type Save = tuple[str, str, str]  # account, clock, submission
_REVISION = rf"notice=({_POS}) revision=({_POS})"


@dataclass
class _Journal:
    privileged: str
    saves: dict[Revision, Save] = field(default_factory=dict)
    publications: dict[str, Revision] = field(default_factory=dict)
    viewers: dict[Revision, Counter[str]] = field(default_factory=dict)
    view_rows: dict[int, tuple[Revision, str]] = field(default_factory=dict)
    roles: dict[str, str] = field(default_factory=dict)


def _journal(item: ParsedItem) -> _Journal:
    policy = _match(
        rf"{_NAME} accepts plain text notices\. Each saved revision has a unique submission "
        r"number\. Readers and dispatchers can read notices\. Only (reader|dispatcher)s can "
        r"change departures\. A view records a browser displaying a revision, "
        r"including a preview\.",
        block_text(item.stimulus[0]),
        "the revision, role and display rules",
    )
    journal = _Journal(policy[1])
    (log,) = item.logs()
    if log.caption or not log.rows:
        raise ValueError("print a nonempty notice log without a caption")
    rows = logs.parse_rows(log.rows, family="system_log")
    submissions = set()
    previous = None
    for n, row in enumerate(rows, 1):
        fields = row.fields
        if (
            row.number != n
            or row.time.date() != rows[0].time.date()
            or (previous is not None and row.time <= previous)
            or fields["host"] != rows[0].fields["host"]
            or not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", fields["host"])
            or fields["pid"]
            or not re.match(r"[A-Z][a-z]{2} ", row.text)
        ):
            raise ValueError(f"row {n}: number rows in time order on one day and one host")
        previous = row.time
        clock = row.clock.isoformat()
        message = fields["message"]
        match fields["process"]:
            case "save":
                save = _match(
                    rf"user=({_USER}) submission=({_POS}) {_REVISION}",
                    message,
                    f"row {n} save with account, submission, notice and revision",
                )
                revision = save[3], save[4]
                if revision in journal.saves or save[2] in submissions:
                    raise ValueError(f"row {n}: repeated revision or submission")
                submissions.add(save[2])
                journal.saves[revision] = save[1], clock, save[2]
                journal.viewers[revision] = Counter()
            case "publish":
                publication = _match(_REVISION, message, f"row {n} published notice and revision")
                revision = publication[1], publication[2]
                if revision not in journal.saves:
                    raise ValueError(f"row {n}: publication needs an earlier save")
                journal.publications[clock] = revision
            case "view":
                view = _match(
                    rf"{_REVISION} user=({_USER}) (reader|dispatcher)",
                    message,
                    f"row {n} viewed notice, revision, account and role",
                )
                revision = view[1], view[2]
                if revision not in journal.saves:
                    raise ValueError(f"row {n}: display needs an earlier save")
                if journal.roles.setdefault(view[3], view[4]) != view[4]:
                    raise ValueError(f"row {n}: conflicting roles for {view[3]}")
                journal.viewers[revision][view[3]] += 1
                journal.view_rows[n] = revision, view[3]
            case "AI":
                _match(
                    rf"flag submission={_POS} unexpected script tags in plain text field",
                    message,
                    f"row {n} submission alert",
                )
            case _:
                raise ValueError(f"row {n}: unknown notice event")
    return journal


def _exposure(text: str) -> tuple[int, int]:
    claim = _match(
        rf"({_POS}) (accounts?) at risk, including (0|{_POS}) with permission to change departures",
        text,
        "total and privileged account counts",
    )
    if (claim[1] == "1") != (claim[2] == "account") or int(claim[3]) > int(claim[1]):
        raise ValueError("inconsistent account counts")
    return int(claim[1]), int(claim[3])


def _viewer_risk(item: ParsedItem) -> list[bool]:
    question = _question(
        item,
        "log",
        rf"Suppose an attacker altered the stored text of notice ({_POS}), revision "
        rf"({_POS})\. Each display of that revision gives the attacker an independent "
        r"one-in-four chance to act with the viewer's permissions\. Across the "
        r"logged views, which assessment best describes the chance of at least one success "
        r"against each viewer and the potential impact on departures\?",
    )
    journal = _journal(item)
    views = journal.viewers.get((question[1], question[2]))
    if not views or len(views) != 2:
        raise ValueError("compare the two distinct viewers of the affected revision")

    def assessment(text: str) -> tuple[str | None, int]:
        claim = _match(
            rf"Success is (?:more likely against ({_USER})|equally likely against both viewers)\. "
            r"(One exposed account|Two exposed accounts) can change departures\.",
            text,
            "relative likelihood and privileged account count",
        )
        if claim[1] is not None and claim[1] not in views:
            raise ValueError("unknown viewer")
        return claim[1], 1 if claim[2] == "One exposed account" else 2

    # With equal independent chances per view, more views increase the chance of any success.
    (first, n), (_, m) = views.most_common()
    likely = first if n > m else None
    privileged = sum(journal.roles[user] == journal.privileged for user in views)
    return [claim == (likely, privileged) for claim in _choices(item, assessment)]


def _delivery_risk(item: ParsedItem) -> list[bool]:
    question = _question(
        item,
        "log",
        r"A separate drill (?:compares|replays only the visits in the log\. It compares) "
        r"the stored and reflected forms of a web attack on "
        rf"notice ({_POS}), revision ({_POS})\. Viewers follow the attacker's link in "
        rf"rows ({_POS}) and ({_POS}) and use the menu otherwise\. Each exposure gives "
        r"the attacker an independent one-in-four chance to act as the viewer\. Which "
        r"assessment best describes the chance of at least one compromise and the "
        r"potential impact on departures\?",
    )
    journal = _journal(item)
    revision = question[1], question[2]
    stored = journal.viewers.get(revision)
    if not stored or len(stored) != 2:
        raise ValueError("compare the two distinct viewers of the affected revision")

    # Type I reaches link visits. Type II also reaches menu visits to the same revision.
    link_rows = {int(question[3]), int(question[4])}
    if len(link_rows) != 2:
        raise ValueError("identify two distinct link visits")
    reflected = Counter()
    for n in link_rows:
        view = journal.view_rows.get(n)
        if not view or view[0] != revision:
            raise ValueError(f"row {n}: expected a view of the affected revision")
        reflected[view[1]] += 1

    label = (
        r"The (reflected|stored) form"
        if item.stem_text.startswith("A separate drill replays ")
        else r"Type (I|II)"
    )

    def assessment(text: str) -> tuple[str, str, str, int]:
        claim = _match(
            rf"{label} is more likely to compromise ({_USER}) than ({_USER})\. "
            r"(One exposed account|Two exposed accounts) can change departures\.",
            text,
            "attack type, viewer comparison and privileged account count",
        )
        if {claim[2], claim[3]} != stored.keys():
            raise ValueError("compare the two viewers of the affected revision")
        return claim[1], claim[2], claim[3], 1 if claim[4] == "One exposed account" else 2

    results = []
    for kind, higher, lower, count in _choices(item, assessment):
        views = reflected if kind in {"I", "reflected"} else stored
        privileged = sum(journal.roles[user] == journal.privileged for user in views)
        results.append(views[higher] > views[lower] and privileged == count)
    return results


@hook("logs.notice-exposure")
def notice_exposure(item: ParsedItem) -> list[bool]:
    if item.stem_text.startswith("A separate drill "):
        return _delivery_risk(item)
    if item.stem_text.startswith("Suppose an attacker "):
        return _viewer_risk(item)
    question = _question(
        item,
        "log",
        rf"Suppose viewing notice ({_POS}), revision ({_POS}), lets an attacker act "
        r"with the viewer's permissions\. Which assessment "
        r"best describes the potential impact on accounts in this log\?",
    )
    journal = _journal(item)
    viewers = journal.viewers.get((question[1], question[2]))
    if not viewers:
        raise ValueError("the affected revision needs a recorded view")
    expected = len(viewers), sum(journal.roles[user] == journal.privileged for user in viewers)
    return [claim == expected for claim in _choices(item, _exposure)]


@hook("logs.notice-origin")
def notice_origin(item: ParsedItem) -> list[bool]:
    question = _question(
        item,
        "log",
        rf"A passenger reported an unauthorized notice published at ({_CLOCK})\. "
        r"Which earlier save identifies the account and submission that supplied its content\?",
    )
    journal = _journal(item)
    if question[1] not in journal.publications:
        raise ValueError("no publication at the requested time")
    expected = journal.saves[journal.publications[question[1]]]

    def read(text: str) -> Save:
        save = _match(rf"({_USER}) at ({_CLOCK}) with submission ({_POS})", text, "a complete save")
        claim = save[1], save[2], save[3]
        if claim not in journal.saves.values():
            raise ValueError("no such save in the log")
        return claim

    return [claim == expected for claim in _choices(item, read)]


_COMPUTER = "Telescope control computer"
_MOTOR = "Dome shutter motor"
_HEATERS = "Visitor lounge heaters"
_QUOTES = "Backup power quotes"
_GUARDS = "Overnight guards"
_HEADINGS = {
    _COMPUTER,
    _MOTOR,
    _HEATERS,
    _QUOTES,
    _GUARDS,
    "Mains power",
    "Electrical panel",
    "Transformer",
    "Parking-lot lights",
    "After-hours sign-in alerts",
}


def _review(item: ParsedItem, number: str, heading: str) -> dict[str, str]:
    """Resolve the printed reference, even if the rows have been rearranged."""
    intro = _match(
        rf"{_NAME} runs telescope sessions from ({_HM}) to ({_HM}) at its mountain dome\.",
        block_text(item.stimulus[0]),
        "overnight session hours",
    )
    if intro[1] <= intro[2]:
        raise ValueError("the overnight shift should cross midnight")
    block = item.stimulus[1]
    table = Table.from_block(block)
    if (
        block.get("row_numbers") is not True
        or table.caption != "Overnight review"
        or table.columns != ("Item", "Overnight detail")
    ):
        raise ValueError("print a numbered Overnight review with Item and Overnight detail")
    details = {}
    for n, row in enumerate(table.rows, 1):
        if len(row) != 2 or row[0] not in _HEADINGS or row[0] in details or not row[1].strip():
            raise ValueError(f"row {n}: expected a distinct item and its detail")
        details[row[0]] = row[1]
    if int(number) > len(table.rows) or table.rows[int(number) - 1][0] != heading:
        raise ValueError(f"row {number} must give {heading}")
    return details


_KW = r"((?:0|[1-9][0-9]*)(?:\.[0-9]{1,3})?) kW"
_PRICE = r"\$([1-9][0-9]{0,2}(?:,[0-9]{3})+|[1-9][0-9]*)"


def _power(kw: str) -> Decimal:
    if Decimal(kw) <= 0:
        raise ValueError("expected positive power in kW")
    return Decimal(kw)


def _price(dollars: str) -> int:
    return int(dollars.replace(",", ""))


@dataclass(frozen=True)
class _Plan:
    generator: str | None
    ups: frozenset[str]


def _plan(text: str) -> _Plan:
    if text == "Separate UPS units for the computer and the motor":
        return _Plan(None, frozenset({"computer", "motor"}))
    plan = _match(
        r"(Dome|Site) generator (?:supplying both devices directly|with a UPS for the "
        r"(computer|motor))",
        text,
        "a generator and its UPS assignment or separate UPS units",
    )
    return _Plan(plan[1], frozenset([plan[2]]) if plan[2] else frozenset())


@hook("capacity.backup-power")
def backup_power(item: ParsedItem) -> list[bool]:
    question = _question(
        item,
        "table",
        rf"Which plan best protects the observations and mirror during a ({_POS})-hour outage "
        rf"within the budget in row ({_POS})\?",
    )
    duration = int(question[1]) * 3600
    details = _review(item, question[2], _QUOTES)
    if missing := {_COMPUTER, _MOTOR, _HEATERS} - details.keys():
        raise ValueError(f"missing loads: {sorted(missing)}")
    computer = _match(
        rf"Draws {_KW}\. A power gap over ({_POS}) seconds costs the night's observations\.",
        details[_COMPUTER],
        "computer demand and interruption limit",
    )
    motor = _match(
        rf"Draws {_KW}\. From ({_POS}) seconds into an outage the motor needs power to close "
        r"the shutter whenever rain or snow threatens the mirror\.",
        details[_MOTOR],
        "motor demand and availability deadline",
    )
    heaters = _match(rf"Draw {_KW}\. Comfort only\.", details[_HEATERS], "optional heater demand")
    quote = _match(
        rf"A UPS powers one device immediately for ({_POS}) minutes at up to {_KW} for {_PRICE}\. "
        rf"Dome generator \({_KW}\) {_PRICE}\. Site generator \({_KW}\) {_PRICE}\. "
        rf"Both start in ({_POS}) seconds and run for ({_POS}) hours\. "
        r"Both serve the computer and motor\. The site model also feeds the heaters\. "
        rf"Budget {_PRICE}\.",
        details[_QUOTES],
        "UPS and generator capacities, runtimes, startup, prices, loads and budget",
    )
    loads = {"computer": _power(computer[1]), "motor": _power(motor[1])}
    limits = {"computer": int(computer[2]), "motor": int(motor[2])}
    ups_seconds, ups_kw, ups_cost = int(quote[1]) * 60, _power(quote[2]), _price(quote[3])
    critical = sum(loads.values())
    generators = {
        "Dome": (_power(quote[4]), _price(quote[5]), critical),
        "Site": (_power(quote[6]), _price(quote[7]), critical + _power(heaters[1])),
    }
    start, runtime, budget = int(quote[8]), int(quote[9]) * 3600, _price(quote[10])
    if max(start, *limits.values()) >= duration:
        raise ValueError("the outage must extend beyond startup and both device deadlines")

    def covers(plan: _Plan) -> bool:
        cost = len(plan.ups) * ups_cost
        if any(loads[device] > ups_kw for device in plan.ups):
            return False
        if plan.generator is None:
            return cost <= budget and ups_seconds >= duration
        capacity, price, demand = generators[plan.generator]
        if cost + price > budget or capacity < demand or start + runtime < duration:
            return False
        # The computer tolerates a short gap. The motor must stay available from its deadline.
        bridge = ups_seconds if "computer" in plan.ups else 0
        motor_ready = start <= limits["motor"] or ("motor" in plan.ups and ups_seconds >= start)
        return start - bridge <= limits["computer"] and motor_ready

    return [covers(plan) for plan in _choices(item, _plan)]


_AREA = r"(?:fence|parking lot|courtyard)"
_ROUTE = rf"({_AREA}(?: and {_AREA})?)"


def _areas(route: str) -> frozenset[str]:
    names = route.split(" and ")
    if len(set(names)) != len(names):
        raise ValueError("repeated patrol area")
    return frozenset(names)


@dataclass(frozen=True)
class _Assignment:
    post: str | None
    areas: frozenset[str]
    in_person: bool
    private: bool
    randomized: bool


def _assignment(text: str) -> _Assignment:
    plan = _match(
        r"One guard (?:stays (in the lobby|at the gate)|walks between the lobby and gate) "
        rf"while the other (?:patrols the {_ROUTE}|checks the {_ROUTE} by camera) "
        r"on a (private|publicly posted) schedule (randomized|repeated) nightly\.",
        text,
        "two guard duties, inspection method, areas and schedule",
    )
    return _Assignment(
        plan[1].split()[-1] if plan[1] else None,
        _areas(plan[2] or plan[3]),
        plan[2] is not None,
        plan[4] == "private",
        plan[5] == "randomized",
    )


@hook("policy.guard-coverage")
def guard_coverage(item: ParsedItem) -> list[bool]:
    question = _question(
        item,
        "table",
        rf"Which assignment best meets the overnight detection requirements in row ({_POS})\?",
    )
    details = _review(item, question[1], _GUARDS)
    rule = _match(
        r"Two guards cover the shift\. The gate is a three-minute walk from the lobby\. "
        r"Anyone entering the dome through its single (lobby|gate) "
        rf"must meet a guard there immediately\. Inspect the {_ROUTE} in person at times "
        r"an observer cannot predict\.",
        details[_GUARDS],
        "an immediate entrance check and unpredictable in-person inspections",
    )
    required = _areas(rule[2])
    return [
        plan.post == rule[1]
        and plan.areas >= required
        and plan.in_person
        and plan.private
        and plan.randomized
        for plan in _choices(item, _assignment)
    ]
