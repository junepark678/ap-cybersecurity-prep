"""Cross-check reviewed events and network boundaries in shared exhibits."""

import re
from ipaddress import IPv4Address

from apcy.verify.helpers import firewall as fw
from apcy.verify.items import LogBlock, ParsedItem, block_text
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
    if len(cutoffs) != 1 or item.stem_text != (
        f"A manager asks whether the {cutoffs[0]} alert cutoff is letting attacks go unnoticed. "
        "Taking the staff review results as correct, which assessment does the table best support?"
    ):
        raise ValueError("expected one consistent inclusive cutoff")
    cutoff = _percent(cutoffs[0])
    missed, alerts, benign = {}, [], set()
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
            missed[event] = _percent(score)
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
            value = _percent(score)
            answers.append(not missed and score in benign and cutoff <= value < 100)
        elif match := re.fullmatch(
            r"Yes\. Exactly one confirmed attack, (ev-\d+), scored "
            r"below the cutoff and raised no alert\.",
            text,
        ):
            answers.append(missed.keys() == {match[1]})
        elif match := re.fullmatch(
            r"Yes\. Two confirmed attacks, (ev-\d+) and (ev-\d+), scored "
            r"below (\d+%) and raised no alert\.",
            text,
        ):
            value = _percent(match[3])
            answers.append(
                len(missed) == 2
                and missed.keys() == {match[1], match[2]}
                and max(missed.values()) < value
            )
        else:
            raise ValueError("unsupported assessment")
    return answers


@hook("firewall.unfiltered-route")
def unfiltered_route(item: ParsedItem) -> list[bool]:
    if item.stem_text != (
        "An incoming flood interrupts catalog access without encountering a traffic limit. "
        "Which path to the catalog explains the disruption?"
    ):
        raise ValueError("expected an unfiltered path question")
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
    source = re.fullmatch(
        r"The archive will accept new image deliveries from ([0-9.]+)\. Which addition to the "
        r"main firewall best meets that requirement while preserving the restrictions on other "
        r"services\?",
        item.stem_text,
    )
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


@hook("firewall.outbound-request")
def outbound_request(item: ParsedItem) -> list[bool]:
    source = re.fullmatch(
        r"Which packet does the main firewall allow for an outbound service request "
        r"from ([0-9.]+)\?",
        item.stem_text,
    )
    if (
        not source
        or "Ports are destination ports. Unmatched traffic is denied." not in item.stimulus_text
    ):
        raise ValueError("expected an outbound request and default deny")
    address = IPv4Address(source[1])
    columns = "Rule|Action|Direction|Protocol|Port|Source"
    rules = fw.parse_rule_table(tuple(columns.split("|")), _rows(item, columns))
    packets = [fw.parse_packet(option.text, whole=True) for option in item.options]
    if any(p.protocol not in {"TCP", "UDP"} or p.port is None for p in packets):
        raise ValueError("expected a TCP or UDP destination port on every packet")
    return [
        packet.direction == "outbound"
        and packet.source == address
        and fw.evaluate(rules, packet).action == "allow"
        for packet in packets
    ]


def _image_accounts(log: LogBlock) -> tuple[str, set[str]]:
    """Return the sole mover and the accounts with recorded activity on the image."""
    images = set()
    accounts = set()
    movers = set()
    for _, line in log.rows:
        if re.fullmatch(r"\w{3} +\d+ \d\d:\d\d:\d\d [\w.-]+ batch: .+", line):
            continue
        audit = re.fullmatch(
            r"\w{3} +\d+ \d\d:\d\d:\d\d [\w.-]+ sshd\[\d+\]: file audit "
            r"user=([\w.-]+) (open|edit|restore|move|copy) ([\w.-]+)(.*)",
            line,
        )
        if not audit:
            raise ValueError("invalid file audit entry")
        user, operation, filename, detail = audit.groups()
        if operation in {"move", "copy"}:
            valid = re.fullmatch(r" to [\w.-]+", detail)
        elif operation in {"edit", "restore"}:
            valid = re.fullmatch(r" revision=\d+ role=[\w-]+", detail)
        else:
            valid = detail == ""
        if not valid:
            raise ValueError("invalid audit operation details")
        if filename.lower().endswith(".csv"):
            continue
        if not filename.lower().endswith((".png", ".jpg", ".jpeg", ".gif")):
            raise ValueError("unsupported audit file type")
        images.add(filename)
        accounts.add(user)
        if operation == "move":
            movers.add(user)
    if len(images) != 1 or len(movers) != 1:
        raise ValueError("expected one image and one account moving it")
    return movers.pop(), accounts


@hook("logs.image-move")
def image_move(item: ParsedItem) -> list[bool]:
    logs = item.logs()
    if len(logs) != 1:
        raise ValueError("expected one image move audit log")
    mover, accounts = _image_accounts(logs[0])
    if item.stem_text == (
        "Which account does the audit log associate with the move operation on the image?"
    ):
        if any(not re.fullmatch(r"[\w.-]+", option.text) for option in item.options):
            raise ValueError("expected account names")
        return [option.text == mover for option in item.options]

    if item.stem_text != (
        "The original image must stay in its folder. "
        "Which account broke this rule, and how can staff tell?"
    ):
        raise ValueError("expected a rule against relocating the original image")
    if tuple(b["type"] for b in item.stimulus) != ("paragraph", "log"):
        raise ValueError("expected the monitoring description followed by the file log")
    if not block_text(item.stimulus[0]).endswith(
        "The remote file service logs staff actions. A separate monitor alerts when the "
        "digest of an original file differs from its approved value."
    ):
        raise ValueError("expected file activity logging and a separate digest check")

    claims = []
    for option in item.options:
        claim = re.fullmatch(
            r"The file (activity log|digest check) identifies ([\w.-]+)\.", option.text
        )
        if not claim or claim[2] not in accounts:
            raise ValueError("expected a monitoring method and an account from the image records")
        claims.append(claim.groups())
    if len(set(claims)) != 4 or len({account for _, account in claims}) != 2:
        raise ValueError("pair each of two accounts with both monitoring methods")
    return [claim == ("activity log", mover) for claim in claims]
