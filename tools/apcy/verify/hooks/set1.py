"""Cross-check reviewed events and network boundaries in shared exhibits."""

import re
from ipaddress import IPv4Address

from apcy.verify.items import ParsedItem
from apcy.verify.registry import hook


def _rows(item: ParsedItem, columns: str) -> tuple[tuple[str, ...], ...]:
    headers = tuple(columns.split("|"))
    matches = [t for t in item.tables() if t.columns == headers]
    if len(matches) != 1 or not matches[0].rows:
        raise ValueError(f"expected one nonempty {headers[0]} table")
    rows = matches[0].rows
    if any(len(row) != len(headers) or not all(row) for row in rows):
        raise ValueError("incomplete evidence row")
    if len({row[0] for row in rows}) != len(rows):
        raise ValueError("duplicate row identifier")
    return rows


def _percent(value: str) -> int:
    if not re.fullmatch(r"(?:100|[1-9]?[0-9])%", value):
        raise ValueError("expected a percentage from 0% to 100%")
    return int(value[:-1])


@hook("logs.reviewed-misses")
def reviewed_misses(item: ParsedItem) -> list[bool]:
    """Compare the entire set of missed attacks with each assessment."""
    cutoffs = re.findall(r"raises an alert when a score is (\d+%) or higher", item.stimulus_text)
    if len(cutoffs) != 1 or f"the {cutoffs[0]} alert cutoff" not in item.stem_text:
        raise ValueError("expected one consistent inclusive cutoff")
    cutoff = _percent(cutoffs[0])
    missed, alerts, benign = set(), [], set()
    for event, _, score, raised, review in _rows(
        item, "Event|Controller observation|Model score|Alert raised|Staff review result"
    ):
        if not re.fullmatch(r"ev-\d+", event) or review not in {"Benign", "Malicious"}:
            raise ValueError("invalid event or review")
        if raised != ("Yes" if _percent(score) >= cutoff else "No"):
            raise ValueError("alert contradicts cutoff")
        if raised == "Yes":
            alerts.append(review)
        elif review == "Malicious":
            missed.add(event)
        if review == "Benign":
            benign.add(score)

    answers = []
    for option in item.options:
        text = option.text
        if (
            text == "No. Both alerts the model raised were confirmed as malicious, "
            "so nothing was missed."
        ):
            answers.append(not missed and alerts == ["Malicious"] * 2)
        elif match := re.fullmatch(
            r"No\. The cutoff is too low, because a benign event "
            r"scored (\d+%); raising it would help\.",
            text,
        ):
            score = match[1]
            answers.append(not missed and score in benign and cutoff <= _percent(score) < 100)
        elif match := re.fullmatch(
            r"Yes\. Exactly one confirmed attack, (ev-\d+), scored "
            r"below the cutoff and raised no alert\.",
            text,
        ):
            answers.append(missed == {match[1]})
        elif match := re.fullmatch(
            r"Yes\. Two confirmed attacks, (ev-\d+) and (ev-\d+), scored "
            r"below (\d+%) and raised no alert\.",
            text,
        ):
            answers.append(
                len(missed) == 2 and missed == {match[1], match[2]} and match[3] == cutoffs[0]
            )
        else:
            raise ValueError("unsupported assessment")
    return answers


@hook("firewall.unfiltered-route")
def unfiltered_route(item: ParsedItem) -> list[bool]:
    if "A firewall at either end of a route limits incoming floods." not in item.stimulus_text:
        raise ValueError("missing flood policy")
    routes = {}
    for name, entrance, link in _rows(item, "Route|Firewall at entrance|Firewall at catalog link"):
        if {entrance, link} - {"Yes", "No"} or name.lower() in routes:
            raise ValueError("invalid checkpoint or repeated route")
        routes[name.lower()] = entrance == link == "No"
    choices = []
    for option in item.options:
        match = re.fullmatch(
            r"The (?:link through the |connection through |)(\w+)(?: network connection)?",
            option.text,
        )
        if not match:
            raise ValueError("unrecognized path")
        choices.append(match[1].lower())
    if set(choices) != routes.keys() or len(choices) != len(routes):
        raise ValueError("paths must cover each route once")
    return [routes[name] for name in choices]


def _endpoint(protocol: str, port: str) -> tuple[str, int]:
    if (
        protocol not in {"TCP", "UDP"}
        or not re.fullmatch(r"[1-9]\d{0,4}", port)
        or int(port) > 65535
    ):
        raise ValueError("invalid service endpoint")
    return protocol, int(port)


@hook("firewall.service-addition")
def service_addition(item: ParsedItem) -> list[bool]:
    source = re.search(r"accept new image deliveries from ([0-9.]+)\. ", item.stem_text)
    if (
        not source
        or "Ports are destination ports. Unmatched traffic is denied." not in item.stimulus_text
    ):
        raise ValueError("expected incoming deliveries and default deny")
    address = IPv4Address(source[1])
    services = {}
    for name, protocol, server, client in _rows(item, "Service|Protocol|Server port|Client port"):
        services[name] = _endpoint(protocol, server)
        _endpoint(protocol, client)
    target = services.get("New image delivery")
    if not target or list(services.values()).count(target) != 1:
        raise ValueError("delivery must have a unique endpoint")
    for number, action, direction, protocol, port, origin in _rows(
        item, "Rule|Action|Direction|Protocol|Port|Source"
    ):
        if (
            not number.isdecimal()
            or action not in {"Allow", "Deny"}
            or direction not in {"Inbound", "Outbound"}
        ):
            raise ValueError("invalid rule")
        endpoint, host = _endpoint(protocol, port), IPv4Address(origin)
        if direction == "Inbound" and host == address and endpoint == target:
            raise ValueError("an existing rule already covers the requested traffic")
    answers = []
    for option in item.options:
        match = re.fullmatch(
            r"Allow (Inbound|Outbound) (\w+) port (\d+) from ([0-9.]+)", option.text
        )
        if not match:
            raise ValueError("expected a single proposed allow rule")
        endpoint, host = _endpoint(match[2], match[3]), IPv4Address(match[4])
        answers.append(match[1] == "Inbound" and host == address and endpoint == target)
    return answers
