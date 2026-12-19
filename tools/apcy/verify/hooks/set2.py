"""Offline checks for shared sign-in histories and software inventories."""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass
from datetime import time

from apcy.verify.helpers.logs import parse_rows
from apcy.verify.items import ParsedItem, Table, block_text
from apcy.verify.registry import hook

_POSITIVE = r"[1-9][0-9]*"
_NUMBER = rf"(?:0|{_POSITIVE})"
_USER = r"[a-z][a-z0-9]*"
_CLOCK = r"[0-9]{2}:[0-9]{2}:[0-9]{2}"
_ORG = r"[A-Z][A-Za-z]*(?: [A-Z][A-Za-z]*)*"


def _match(pattern: str, text: str, expected: str) -> re.Match[str]:
    match = re.fullmatch(pattern, text)
    if not match:
        raise ValueError(f"expected {expected}, got {text!r}")
    return match


def _stem(item: ParsedItem, pattern: str) -> re.Match[str]:
    if len(item.stem) != 1 or item.stem[0]["type"] != "paragraph":
        raise ValueError("print the question in one paragraph")
    return _match(pattern, item.stem_text, "the complete question for this recipe")


def _choices[T](item: ParsedItem, parse: Callable[[str], T]) -> list[T]:
    choices = []
    for option in item.options:
        if len(option.blocks) != 1 or option.blocks[0]["type"] != "paragraph":
            raise ValueError(f"option {option.label}: expected one paragraph")
        try:
            choice = parse(option.text)
        except ValueError as error:
            raise ValueError(f"option {option.label}: {error}") from error
        if choice in choices:
            raise ValueError(f"option {option.label}: duplicate choice")
        choices.append(choice)
    return choices


def _select[T](choices: list[T], matches: list[T], what: str) -> list[bool]:
    # Check uniqueness in the evidence even if an alternative is missing from the options.
    if len(matches) != 1:
        raise ValueError(f"expected exactly one {what}, found {len(matches)}")
    return [choice == matches[0] for choice in choices]


def _seconds(clock: time) -> int:
    return clock.hour * 3600 + clock.minute * 60 + clock.second


def _clock(text: str) -> int:
    return _seconds(time.fromisoformat(text))


@dataclass(frozen=True)
class _History:
    opening: int
    closing: int
    duration: int
    usual_limit: int
    blocked: int
    failures: dict[tuple[str, int], int]
    sessions: dict[str, tuple[str, int]]
    requests: dict[str, tuple[bool, int]]
    actions: dict[str, tuple[str, int]]
    restricted: dict[str, bool]


_INTRO = (
    rf"{_ORG} expects sign-ins from ({_CLOCK}) through ({_CLOCK})\. "
    r"Each account used its usual device and address\. The service counts failed password "
    rf"attempts per account in ({_POSITIVE})-second intervals and prints the start time\. "
    rf"An account normally has at most ({_NUMBER}) failures per interval\. "
    r"Session numbers link successful sign-ins to later actions\."
)
_REJECT = rf"policy: reject ({_POSITIVE}) most recent passwords including current one"
_FAILURE = rf"login: user=({_USER}) failures=({_POSITIVE})"
_SUCCESS = rf"login: user=({_USER}) success session=({_POSITIVE})"
_REQUEST = rf"access: session=({_POSITIVE}) administrator request (granted|denied)"
_ACTION = (
    rf"access: session=({_POSITIVE}) (change access policy|view schedule), "
    r"(administrator required|public access)"
)


def _history(item: ParsedItem) -> _History:
    if [b["type"] for b in item.stimulus] != ["paragraph", "log"]:
        raise ValueError("print normal sign-in conditions followed by one log")
    intro = _match(_INTRO, block_text(item.stimulus[0]), "hours, failure intervals and baseline")
    opening, closing = _clock(intro[1]), _clock(intro[2])
    duration = int(intro[3])
    if opening >= closing or duration >= 86400:
        raise ValueError("expected increasing hours and intervals shorter than a day")
    (log,) = item.logs()
    if log.caption or not log.rows or any(n != i for i, (n, _) in enumerate(log.rows, 1)):
        raise ValueError("print one uncaptioned log numbered consecutively from 1")
    rows = parse_rows(log.rows, family="system_log")
    if len({(row.time.date(), row.fields["host"]) for row in rows}) != 1:
        raise ValueError("print one host and one date throughout the log")
    if any(a.time >= b.time for a, b in zip(rows, rows[1:])):
        raise ValueError("use distinct, increasing event times")

    failures = {}
    sessions = {}
    requests = {}
    actions = {}
    restricted = {}
    blocked = None
    older_allowed = False
    for row in rows:
        if (
            row.fields["pid"]
            or row.text[0].isdigit()
            or not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", row.fields["host"])
        ):
            raise ValueError(f"row {row.number}: expected a single syslog prefix and host")
        event = f"{row.fields['process']}: {row.fields['message']}"
        stamp = _seconds(row.clock)
        if rule := re.fullmatch(_REJECT, event):
            if blocked is not None:
                raise ValueError("duplicate password history limit")
            blocked = int(rule[1])
        elif event == "policy: permit older passwords":
            if older_allowed:
                raise ValueError("duplicate password reuse permission")
            older_allowed = True
        elif failure := re.fullmatch(_FAILURE, event):
            if stamp + duration > 86400 or any(
                user == failure[1] and stamp - start < duration for user, start in failures
            ):
                raise ValueError(f"row {row.number}: overlapping or overnight interval")
            failures[failure[1], stamp] = int(failure[2])
        elif login := re.fullmatch(_SUCCESS, event):
            if login[2] in sessions:
                raise ValueError(f"row {row.number}: reused session number")
            sessions[login[2]] = (login[1], stamp)
        elif request := re.fullmatch(_REQUEST, event):
            session = request[1]
            if session not in sessions or session in requests:
                raise ValueError(f"row {row.number}: unknown session or repeated request")
            requests[session] = (request[2] == "granted", stamp)
        elif action := re.fullmatch(_ACTION, event):
            session, operation, access = action.groups()
            if session not in requests or session in actions:
                raise ValueError(f"row {row.number}: missing request or repeated operation")
            needs_admin = access == "administrator required"
            if restricted.setdefault(operation, needs_admin) != needs_admin:
                raise ValueError(f"row {row.number}: contradictory access requirements")
            if needs_admin and not requests[session][0]:
                raise ValueError(f"row {row.number}: restricted action without a grant")
            actions[session] = (operation, stamp)
        else:
            raise ValueError(f"row {row.number}: unknown policy, sign-in or action {event!r}")
    if blocked is None or blocked < 2 or not older_allowed:
        raise ValueError("require a history including the current password and permit older ones")
    if not failures or not actions or requests.keys() != actions.keys():
        raise ValueError("print failed attempts and a completed operation for each request")
    return _History(
        opening,
        closing,
        duration,
        int(intro[4]),
        blocked,
        failures,
        sessions,
        requests,
        actions,
        restricted,
    )


@hook("logs.guessing-burst")
def guessing_burst(item: ParsedItem) -> list[bool]:
    history = _history(item)
    assess_threat = item.stem_text.startswith("Consider ")
    span = rf"intervals starting at or after ({_CLOCK}) and before ({_CLOCK})"
    if assess_threat:
        question = _stem(
            item,
            rf"Consider the {span}\. Which entry pairs an unusual failure rate "
            r"with a threat that could explain it\?",
        )
    else:
        question = _stem(
            item, rf"Which account shows signs of rapid online password guessing in the {span}\?"
        )
    start, stop = _clock(question[1]), _clock(question[2])
    windows = {
        event: count for event, count in history.failures.items() if start <= event[1] < stop
    }
    if (
        stop - start != len(item.options) * history.duration
        or sorted(t for _, t in windows) != list(range(start, stop, history.duration))
        or len({user for user, _ in windows}) != len(item.options)
    ):
        raise ValueError("expected consecutive full intervals, one per account in the window")

    def interval(text: str) -> tuple[str, int]:
        ref = _match(rf"({_USER}) at ({_CLOCK})", text, "account and start time")
        event = ref[1], _clock(ref[2])
        if event not in windows:
            raise ValueError("unknown failure interval in the requested window")
        return event

    bursts = [event for event, count in windows.items() if count > history.usual_limit]
    if assess_threat:

        def finding(text: str) -> tuple[tuple[str, int], str]:
            claim = _match(
                rf"({_USER} at {_CLOCK}) — someone (trying passwords|using an existing session) "
                r"to gain access",
                text,
                "failure interval and threat",
            )
            return interval(claim[1]), claim[2]

        choices = _choices(item, finding)
        if len({event for event, _ in choices}) != 2:
            raise ValueError("pair each of two intervals with both threats")
        # These are failed password checks at sign-in. Session activity skips that check.
        return _select(choices, [(event, "trying passwords") for event in bursts], "burst")
    return _select(_choices(item, interval), bursts, "burst above the usual limit")


@hook("policy.password-history")
def password_history(item: ParsedItem) -> list[bool]:
    _stem(
        item,
        r"The history setting counts saved hashes of past passwords, excluding the current one\. "
        r"Which value implements both reuse limits in the policy log\?",
    )
    history = _history(item)
    counts = _choices(item, lambda text: int(_match(_NUMBER, text, "a whole count")[0]))
    return [count + 1 == history.blocked for count in counts]


@hook("logs.unusual-sign-in")
def unusual_sign_in(item: ParsedItem) -> list[bool]:
    _stem(item, r"Which event suggests that someone may have signed in with a stolen password\?")
    history = _history(item)

    def event(text: str) -> tuple[str, int]:
        ref = _match(rf"The ({_CLOCK}) event for ({_USER})", text, "a sign-in time and account")
        login = ref[2], _clock(ref[1])
        if login not in history.sessions.values() and login not in history.failures:
            raise ValueError("unknown sign-in event")
        return login

    unusual = [
        login
        for login in history.sessions.values()
        if not history.opening <= login[1] <= history.closing
    ]
    return _select(_choices(item, event), unusual, "unusual successful sign-in")


def _monitoring_methods(item: ParsedItem, history: _History, elevated: list[str]) -> list[bool]:
    _stem(
        item,
        r"Which statement explains how a log monitor can identify the account that used newly "
        r"granted administrator rights in these records\?",
    )
    if len(elevated) != 1:
        raise ValueError("expected exactly one grant followed by privileged use")
    if set(history.restricted) != {"change access policy", "view schedule"}:
        raise ValueError("print both the policy change and the schedule view")
    (session,) = elevated
    owner, _ = history.sessions[session]
    _, grant = history.requests[session]
    operation, used = history.actions[session]

    # Count both kinds of access record, including denials and public operations.
    counts = Counter(
        history.sessions[s][0] for records in (history.requests, history.actions) for s in records
    )
    if len(counts) < 2:
        raise ValueError("compare access totals for at least two accounts")
    next_action = min(t for _, t in history.actions.values() if t > grant)
    _, latest = max((t, s) for s, (_, t) in history.sessions.items() if t < grant)
    methods = {
        "Counting access entries shows the account that used the grant had more entries than "
        "any other account.": counts[owner] > max(n for user, n in counts.items() if user != owner),
        "Grouping records by session ties a sign-in to a grant and a policy change that "
        "required it.": operation == "change access policy",
        "Checking the first operation logged after a grant reveals a schedule view that needed "
        "those rights.": operation == "view schedule" and next_action == used,
        "Comparing sign-in times shows that the last session opened before the grant performed "
        "the restricted operation.": latest == session,
    }

    def method(text: str) -> str:
        if text not in methods:
            raise ValueError("expected a monitoring method and its explanation")
        return text

    return [methods[choice] for choice in _choices(item, method)]


@hook("logs.elevated-session")
def elevated_session(item: ParsedItem) -> list[bool]:
    history = _history(item)
    # Each restricted action requires an earlier grant in that session and a unique sign-in.
    elevated = [session for session, (op, _) in history.actions.items() if history.restricted[op]]
    if item.stem_text.startswith("Which statement"):
        return _monitoring_methods(item, history, elevated)
    _stem(
        item,
        r"Which account trail shows that someone obtained and then used elevated privileges "
        r"in the same signed-in session\?",
    )
    users = {history.sessions[session][0] for session in history.actions}
    operations = {
        "changed the policy": "change access policy",
        "viewed the schedule": "view schedule",
    }

    def trail(text: str) -> tuple[str, str]:
        ref = _match(
            rf"({_USER}) signed in, gained admin rights and "
            r"(changed the policy|viewed the schedule)\.",
            text,
            "account, administrator grant and operation",
        )
        operation = operations[ref[2]]
        if ref[1] not in users or operation not in history.restricted:
            raise ValueError("unknown account or operation in the access records")
        return ref[1], operation

    trails = [(history.sessions[s][0], history.actions[s][0]) for s in elevated]
    return _select(_choices(item, trail), trails, "grant followed by privileged use")


@dataclass(frozen=True)
class _Station:
    os: int
    app: int
    service: str


_STATION = r"[A-Z][a-z]+"
_FIXES = (
    rf"{_ORG} lists installed versions below\. In versions before OS ({_POSITIVE}), "
    r"a remote request can crash the network service\. In versions before App "
    rf"({_POSITIVE}), opening a damaged report can crash the viewer\. "
    r"Each fix is included in the indicated version and all later versions of that product\."
)
_ALARM = (
    r"A service crash stops the station\. Staff have reported no crashes so far\. The tank alarm "
    r"monitors circulation without controlling it\. If the alarm stops, staff cannot detect a loss "
    r"of circulation in time to save the stock\. The ([a-z]+) has no backup alarm\."
)
_SERVICES = {"Off", "Staff only", "Public", "Public, repeated hostile traffic"}
_JOBS = {
    "Record deliveries",
    "Run the sole tank alarm",
    "Read reports",
    "Review sample reports",
    "Read local reports",
}


def _inventory(item: ParsedItem) -> tuple[int, int, dict[str, _Station]]:
    if [b["type"] for b in item.stimulus] != ["paragraph", "table", "paragraph"]:
        raise ValueError("print the fixes, inventory and alarm consequences in that order")
    fixes = _match(_FIXES, block_text(item.stimulus[0]), "both first fixed versions")
    alarm = _match(_ALARM, block_text(item.stimulus[2]), "the sole alarm and outage impact")
    table = Table.from_block(item.stimulus[1])
    columns = {"Station", "OS", "App", "Network service", "Job"}
    if (
        table.caption != "Installed software and use"
        or len(table.columns) != len(columns)
        or set(table.columns) != columns
    ):
        raise ValueError("expected the installed software inventory with five distinct columns")
    stations = {}
    alarms = []
    for cells in table.rows:
        row = dict(zip(table.columns, cells, strict=True))
        name = _match(_STATION, row["Station"], "one station name")[0]
        if name in stations or row["Network service"] not in _SERVICES or row["Job"] not in _JOBS:
            raise ValueError(f"{name}: duplicate station or unknown service scope or job")
        if row["Job"] == "Run the sole tank alarm":
            alarms.append(name.lower())
        stations[name] = _Station(
            int(_match(_POSITIVE, row["OS"], "a positive OS version")[0]),
            int(_match(_POSITIVE, row["App"], "a positive App version")[0]),
            row["Network service"],
        )
    if alarms != [alarm[1]]:
        raise ValueError("the alarm description must match the sole tank alarm station")
    return int(fixes[1]), int(fixes[2]), stations


@hook("risk.crash-route")
def crash_route(item: ParsedItem) -> list[bool]:
    os_fix, app_fix, stations = _inventory(item)
    targets = _stem(
        item,
        r"An outsider can reach public services and can get staff at "
        rf"({_STATION}) and ({_STATION}) to open a damaged report\. Which route could the "
        r"outsider use to disrupt work at either station through a listed flaw\?",
    ).groups()
    if len(set(targets)) != 2 or not set(targets) <= stations.keys():
        raise ValueError("name two different stations from the inventory")

    def route(text: str) -> tuple[str, bool]:
        ref = _match(
            r"(Send a request to the network service|Have staff open the damaged report) "
            rf"at ({_STATION})\.",
            text,
            "a network request or a damaged report at a station",
        )
        if ref[2] not in targets:
            raise ValueError("route outside the named stations")
        return ref[2], ref[1].startswith("Send")

    paths = []
    for target in targets:
        station = stations[target]
        if station.service.startswith("Public") and station.os < os_fix:
            paths.append((target, True))
        if station.app < app_fix:
            paths.append((target, False))
    return _select(_choices(item, route), paths, "reachable crash route")


@hook("risk.reactivation")
def reactivation(item: ParsedItem) -> list[bool]:
    os_fix, app_fix, stations = _inventory(item)
    target = _stem(
        item,
        rf"Staff will reactivate the network service at ({_STATION}) tomorrow\. "
        r"Which rollout plan best protects that station against both listed flaws "
        r"when service resumes\?",
    )[1]
    if target not in stations or stations[target].service != "Off":
        raise ValueError("name a station with its network service off")
    station = stations[target]

    def rollout(text: str) -> tuple[int, int]:
        plan = _match(
            rf"Install (OS|App) ({_POSITIVE})( before reactivation)? and "
            rf"(OS|App) ({_POSITIVE}) (before reactivation|afterward)\.",
            text,
            "one update per component, both before reactivation or the second afterward",
        )
        first, version, early, second, other, timing = plan.groups()
        if first == second or bool(early) != (timing == "afterward"):
            raise ValueError("ambiguous schedule or repeated component")
        installed = {"OS": station.os, "App": station.app}
        if int(version) <= installed[first] or int(other) <= installed[second]:
            raise ValueError("both updates must advance the installed version")
        installed[first] = int(version)
        if timing == "before reactivation":
            installed[second] = int(other)
        return installed["OS"], installed["App"]

    versions = _choices(item, rollout)
    return [os >= os_fix and app >= app_fix for os, app in versions]
