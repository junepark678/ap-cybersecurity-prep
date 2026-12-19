"""Check printed host policy exercises using only their tables, transcript or logs."""

import re
from collections.abc import Callable
from datetime import time
from ipaddress import IPv4Address, IPv4Network

from apcy.verify.helpers import firewall as fw
from apcy.verify.helpers import logs as lg
from apcy.verify.items import LogBlock, ParsedItem, Table
from apcy.verify.registry import hook

_HOST = r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*"
_ORG = r"[A-Z][A-Za-z0-9-]*(?: [A-Z][A-Za-z0-9-]*)*"
_PORT = r"[1-9][0-9]{0,4}"
_RULE_COLUMNS = ("Rule", "Action", "Source", "Destination", "Direction", "Port", "Protocol")


def _stem(item: ParsedItem, *kinds: str) -> str:
    if len(item.stem) != 1 or item.stem[0]["type"] != "paragraph":
        raise ValueError("print the policy and question in one paragraph")
    if tuple(block["type"] for block in item.stimulus) != kinds:
        raise ValueError(f"expected just these stimulus blocks: {', '.join(kinds)}")
    return " ".join(item.stem_text.split()).replace("’", "'")


def _choices[T](item: ParsedItem, read: Callable[[str], T]) -> list[T]:
    """An unreadable choice is a defect even when another choice meets the policy."""
    choices = []
    for option in item.options:
        try:
            if len(option.blocks) != 1 or option.blocks[0]["type"] != "paragraph":
                raise ValueError("expected one paragraph")
            choice = read(" ".join(option.text.split()))
            if choice in choices:
                raise ValueError("repeats a previous choice")
            choices.append(choice)
        except ValueError as error:
            raise ValueError(f"option {option.label}: {error}") from error
    return choices


def _port(text: str) -> int:
    if not re.fullmatch(_PORT, text) or int(text) > fw.MAX_PORT:
        raise ValueError(f"expected one port from 1 to {fw.MAX_PORT}, got {text!r}")
    return int(text)


def _rows(table: Table, columns: tuple[str, ...]) -> list[tuple[str, ...]]:
    """Read by heading, rejecting extra, missing or repeated fields."""
    if sorted(table.columns) != sorted(columns) or not table.rows:
        raise ValueError(f"expected a nonempty table with columns {columns}")
    indices = [table.columns.index(name) for name in columns]
    rows = []
    for row in table.rows:
        if len(row) != len(columns) or any(not cell.strip() for cell in row):
            raise ValueError(f"expected one value per column in row {row}")
        rows.append(tuple(row[i].strip() for i in indices))
    if columns == _RULE_COLUMNS:
        numbers = {row[0] for row in rows if re.fullmatch(r"[1-9][0-9]*", row[0])}
        if len(numbers) != len(rows):
            raise ValueError("give each rule a distinct positive number")
    return rows


_SERVICE_QUESTION = re.compile(
    rf"{_ORG}'s (?:[a-z]+ ){{0,3}}server {_HOST} produced the output shown\. "
    r"Which service can devices elsewhere on the network reach even though no rule "
    r"in the table covers its port\?"
)


@hook("firewall.uncovered-service")
def uncovered_service(item: ParsedItem) -> list[bool]:
    """Compute coverage independently of the action or source of a covering rule."""
    if not _SERVICE_QUESTION.fullmatch(_stem(item, "code")):
        raise ValueError("ask which service is reachable elsewhere with no rule covering its port")
    if item.stimulus[0].get("variant") != "terminal":
        raise ValueError("print the service and firewall listings in one terminal block")
    lines = [" ".join(line.split()) for line in item.code_blocks()[0].splitlines()]
    if (
        lines[:2] != ["$ svclist --listening", "PORT SERVICE ACCEPTS CONNECTIONS FROM"]
        or lines[6:8] != ["$ fwstatus", "Rule Action Direction Protocol Port Source"]
        or len(lines) < 10
    ):
        raise ValueError("expected four listeners, a firewall rule table and the inbound default")
    default = re.fullmatch(r"Default inbound action: (Allow|Deny)", lines[-1])
    if not default:
        raise ValueError("print one default inbound action, Allow or Deny")
    rules = fw.parse_rule_lines("\n".join(lines[8:-1]))
    if any(
        r.direction != "inbound" or r.protocol not in {"TCP", "ALL"} or r.source.version == 6
        for r in rules
    ):
        raise ValueError("use inbound TCP rules with IPv4 sources or ALL")
    services = {}
    reachable = {}
    for line in lines[2:6]:
        listener = re.fullmatch(
            rf"({_PORT}) ([a-z][a-z0-9 -]*) (any network interface|this host only)", line
        )
        if not listener:
            raise ValueError(f"expected a port, service and listening scope, got {line!r}")
        port = _port(listener[1])
        if port in services:
            raise ValueError(f"repeated listener on port {port}")
        services[port] = listener[2]
        reachable[port] = (
            listener[3] == "any network interface"
            and default[1] == "Allow"
            and not any(rule.port.contains(port) for rule in rules)
        )

    def service(text: str) -> int:
        match = re.fullmatch(rf"The (.+) on port ({_PORT})", text)
        if not match:
            raise ValueError("expected 'The NAME on port N'")
        port = _port(match[2])
        if port not in services or match[1] not in {services[port], services[port] + " service"}:
            raise ValueError(f"service and port do not match a listener: {text!r}")
        return port

    return [reachable[port] for port in _choices(item, service)]


_REVOKE = re.compile(
    r"The [a-z]+ revokes FTP access to the server that also provides web access\. "
    rf"FTP requires TCP port ({_PORT}) and the web service uses TCP port ({_PORT})\. "
    r"Keep the other connections working\. Unlisted traffic is denied\. "
    r"Which change to the host firewall's Allow actions best implements this policy\?"
)
_EDIT = re.compile(
    rf"Deny outbound TCP (?:port ({_PORT})|on both ports) to (both destinations|[0-9.]+)\."
)


@hook("firewall.revoke-ftp")
def revoke_ftp(item: ParsedItem) -> list[bool]:
    """Compare each post-edit set of allowed (destination, port) pairs with the required set."""
    policy = _REVOKE.fullmatch(_stem(item, "table"))
    if not policy:
        raise ValueError(
            "state both TCP ports, revoke FTP on the web server and deny unlisted traffic"
        )
    ftp, web = map(_port, policy.groups())
    (table,) = item.tables()
    if not re.fullmatch(rf"Allowed traffic from {_HOST}", table.caption):
        raise ValueError("caption the table 'Allowed traffic from HOST'")
    sources, allowed = set(), set()
    rows = _rows(table, _RULE_COLUMNS)
    for _, action, src, dest, direction, port, protocol in rows:
        if (action, direction, protocol) != ("Allow", "Outbound", "TCP"):
            raise ValueError("print only outbound TCP Allow actions")
        sources.add(IPv4Address(src))
        allowed.add((IPv4Address(dest), _port(port)))
    destinations = {dest for dest, _ in allowed}
    servers = {dest for dest, port in allowed if port == web}
    if (
        ftp == web
        or len(sources) != 1
        or sources & destinations
        or len(destinations) != 2
        or len(servers) != 1
        or len(rows) != 3
        or {p for _, p in allowed} != {ftp, web}
        or {dest for dest, port in allowed if port == ftp} != destinations
    ):
        raise ValueError("show one source with FTP to two servers and web to just one")
    required = allowed - {(servers.pop(), ftp)}

    def edit(text: str) -> tuple[set[IPv4Address], set[int]]:
        match = _EDIT.fullmatch(text)
        if not match:
            raise ValueError("expected a complete outbound TCP denial by port and destination")
        ports = {_port(match[1])} if match[1] else {ftp, web}
        hosts = destinations if match[2] == "both destinations" else {IPv4Address(match[2])}
        if not hosts <= destinations or not ports <= {ftp, web}:
            raise ValueError("name a printed destination and service port")
        return hosts, ports

    return [
        {(d, p) for d, p in allowed if d not in hosts or p not in ports} == required
        for hosts, ports in _choices(item, edit)
    ]


_LOCAL = re.compile(
    rf"({_ORG}) must stop ({_HOST}) from reaching ({_HOST})'s file-sharing service "
    rf"\(inbound TCP port ({_PORT})\) while ({_HOST}) keeps using it\. "
    r"The change record must name the device whose rules change and the rule added\. "
    r"Each proposed rule matches traffic that no existing rule matches\. "
    r"Which entry should the change record contain\?"
)
_SEGMENT = re.compile(
    rf"Segment ([0-9.]+/[0-9]+) at ({_ORG}) \(one switch; the boundary firewall sits "
    r"between this switch and other segments\)"
)
_PROPOSAL = re.compile(
    rf"(?:Boundary firewall|({_HOST}) local ACL): "
    rf"(Allow|Deny) (\S+) (\S+) Inbound ({_PORT}) (?:SMB|TCP)"
)


def _hosts(table: Table, org: str, server: str) -> dict[str, str]:
    segment = _SEGMENT.fullmatch(table.caption)
    if not segment or not (segment[2] == org or segment[2].startswith(org + " ")):
        raise ValueError("name the organization's single-switch segment and its boundary")
    network = IPv4Network(segment[1])
    hosts = {}
    for name, address, role, path in _rows(table, ("Host", "Address", "Role", f"Path to {server}")):
        if not re.fullmatch(_HOST, name) or name in hosts or address in hosts.values():
            raise ValueError("print distinct host names and addresses")
        ip = IPv4Address(address)
        if ip not in network or ip in {network.network_address, network.broadcast_address}:
            raise ValueError(f"{address} is not a host on {network}")
        if name == server:
            if role != "file server" or path != "-":
                raise ValueError(f"identify {server} as the file server with path '-'")
        elif path != "same switch; does not pass the boundary firewall":
            raise ValueError(f"give an explicit same-switch path bypassing the boundary for {name}")
        elif not re.fullmatch(r"(?:[a-z]+(?:'s)? )*[a-z]+(?: \(believed compromised\))?", role):
            raise ValueError(f"expected a descriptive host role for {name}")
        hosts[name] = address
    return hosts


def _inbound(
    number: int, action: str, src: str, dest: str, port: str, hosts: dict[str, str]
) -> fw.Rule:
    if dest not in hosts.values():
        raise ValueError("use a listed host address as the destination")
    if src not in {"ANY", "ALL"}:
        if "/" in src:
            IPv4Network(src)
        elif src not in hosts.values():
            raise ValueError("use a listed source address, IPv4 prefix or ANY")
    return fw.make_rule(number, action, "Inbound", "TCP", _port(port), src, dest)


@hook("firewall.local-acl")
def local_acl(item: ParsedItem) -> list[bool]:
    """Apply each inbound change only at a device that receives the two specified flows."""
    policy = _LOCAL.fullmatch(_stem(item, "table", "table"))
    if not policy:
        raise ValueError("name both clients, the file server and port, and require disjoint rules")
    org, blocked, server, port, kept = policy.groups()
    inventory, acl = item.tables()
    hosts = _hosts(inventory, org, server)
    participants = {blocked, server, kept}
    if len(participants) != 3 or not participants <= hosts.keys():
        raise ValueError("identify two distinct clients and their server in the inventory")
    caption = re.fullmatch(
        rf"Local ACL on {re.escape(server)} \(traffic that matches no rule is (allowed|denied)\)",
        acl.caption,
    )
    if not caption:
        raise ValueError("identify the server's local ACL and its default action")
    default = "allow" if caption[1] == "allowed" else "deny"
    rules = []
    for n, action, src, dest, direction, p, protocol in _rows(acl, _RULE_COLUMNS):
        if (
            dest != hosts[server]
            or direction != "Inbound"
            or protocol not in {"TCP", "HTTPS", "TELNET", "SMB"}
        ):
            raise ValueError("expected inbound TCP service rules addressed to the file server")
        rules.append(_inbound(int(n), action, src, dest, p, hosts))

    def proposal(text: str) -> tuple[str | None, fw.Rule]:
        match = _PROPOSAL.fullmatch(text)
        if not match:
            raise ValueError("expected a device and an inbound SMB or TCP rule")
        device, action, src, dest, port = match.groups()
        if device is not None and device not in hosts:
            raise ValueError(f"unknown ACL device {device!r}")
        change = _inbound(0, action, src, dest, port, hosts)
        # With single destinations and ports, two IPv4 prefixes intersect iff one covers
        # the other. An overlap would contradict the printed premise about rule order.
        if any(old.covers(change) or change.covers(old) for old in rules):
            raise ValueError("proposed rule overlaps the existing ACL")
        return device, change

    packets = {
        name: fw.make_packet("Inbound", "TCP", _port(port), hosts[name], hosts[server])
        for name in (blocked, kept)
    }
    if not all(fw.evaluate(rules, packet, default).allowed for packet in packets.values()):
        raise ValueError("the existing ACL must allow both clients to use the service")
    flags = []
    for device, change in _choices(item, proposal):
        # The validated paths bypass the boundary. Only the server sees these as inbound.
        after = [*rules, change] if device == server else rules
        allowed = {
            name for name, pkt in packets.items() if fw.evaluate(after, pkt, default).allowed
        }
        flags.append(allowed == {kept})
    return flags


_BASELINE = re.compile(
    rf"{_ORG} \(([a-z][a-z0-9_-]*)\) normally signs in between ([0-9]{{2}}:[0-9]{{2}}) "
    r"and ([0-9]{2}:[0-9]{2}) from ([0-9.]+) or ([0-9.]+)\. "
    r"A monitor flagged a sign-in for both an unusual time and an unexpected origin\. "
    r"Which event accounts for the warning\?"
)


def _sign_ins(log: LogBlock, account: str) -> dict[IPv4Address, list[time]]:
    if log.caption != f"Access history for {account} on a weekday":
        raise ValueError("caption the access history with the account and weekday scope")
    numbers = {n for n, _ in log.rows if type(n) is int and n > 0}
    if len(log.rows) != 4 or len(numbers) != 4:
        raise ValueError("print four uniquely numbered sign-ins")
    rows = lg.parse_rows(log.rows, family="auth_log")
    if len({(row.time.date(), row.fields["host"]) for row in rows}) != 1:
        raise ValueError("print sign-ins on one host on one day")
    events = {}
    for row in rows:
        accepted = re.fullmatch(
            rf"Accepted password for {re.escape(account)} from ([0-9.]+)", row.fields["message"]
        )
        if (
            not accepted
            or row.fields["process"] != "auth"
            or row.fields["pid"]
            or not re.fullmatch(_HOST, row.fields["host"])
            or row.text[0].isdigit()
        ):
            raise ValueError(f"row {row.number}: expected one accepted password for {account}")
        source = IPv4Address(accepted[1])
        times = events.setdefault(source, [])
        if row.clock in times:
            raise ValueError(f"tied sign-ins for {source} at {row.clock}")
        times.append(row.clock)
    return events


@hook("logs.time-origin")
def time_origin(item: ParsedItem) -> list[bool]:
    """Resolve each event by origin and chronology, then intersect the two anomalies."""
    baseline = _BASELINE.fullmatch(_stem(item, "log"))
    if not baseline:
        raise ValueError("state the account, normal hours, two origins and the joint warning")
    account, start, end, a, b = baseline.groups()
    low, high = time.fromisoformat(start), time.fromisoformat(end)
    expected = {IPv4Address(a), IPv4Address(b)}
    if low >= high or len(expected) != 2:
        raise ValueError("give increasing same-day hours and two distinct origins")
    events = _sign_ins(item.logs()[0], account)

    def event(text: str) -> tuple[IPv4Address, time]:
        match = re.fullmatch(r"The (first|last|morning|afternoon) sign-in from ([0-9.]+)", text)
        if not match:
            raise ValueError("name the first, last, morning or afternoon sign-in from one address")
        source = IPv4Address(match[2])
        times = events.get(source)
        if not times:
            raise ValueError(f"no sign-ins from {source}")
        if match[1] in {"first", "last"}:
            return source, min(times) if match[1] == "first" else max(times)
        hour = 6 if match[1] == "morning" else 12
        matches = [t for t in times if hour <= t.hour < hour + 6]
        if len(matches) != 1:
            raise ValueError(f"expected exactly one {match[1]} sign-in from {source}")
        return source, matches[0]

    return [
        source not in expected and not low <= clock <= high
        for source, clock in _choices(item, event)
    ]


_BID_ALERT = re.compile(
    rf"The account ({_HOST}) may read any public summary but has approval to read confidential "
    r"bids for project ([1-9][0-9]*) alone\. A monitor flagged two attempts to obtain bids "
    r"without approval\. Which rows support the alert, and how many of those bids did the "
    r"system send\?"
)
_BID_OUTCOMES = {"no bids": 0, "one bid": 1, "two bids": 2}


@hook("logs.bid-requests")
def bid_requests(item: ParsedItem) -> list[bool]:
    """Find unapproved bid requests before counting the bids actually sent."""
    policy = _BID_ALERT.fullmatch(_stem(item, "log"))
    if not policy:
        raise ValueError("state the account, approved project and two-attempt bid alert")
    account, approved = policy.groups()
    (log,) = item.logs()
    if log.caption != f"Project requests from {account}":
        raise ValueError("caption the project requests with the account from the question")
    numbers = [n for n, _ in log.rows]
    if numbers != [1, 2, 3, 4]:
        raise ValueError("print four project requests numbered 1 through 4")
    rows = lg.parse_rows(log.rows, family="system_log")
    if len({(r.time.date(), r.fields["host"]) for r in rows}) != 1 or not re.fullmatch(
        _HOST, rows[0].fields["host"]
    ):
        raise ValueError("print requests from one host on one day")
    if any(a.time > b.time for a, b in zip(rows, rows[1:])):
        raise ValueError("print requests in chronological order")

    attempts = {}
    for row in rows:
        request = re.fullmatch(
            rf"user={re.escape(account)} project=([1-9][0-9]*) read=(bid|summary) "
            r"result=(sent|denied)",
            row.fields["message"],
        )
        if (
            not request
            or row.fields["process"] != "access"
            or row.fields["pid"]
            or row.text[0].isdigit()
        ):
            raise ValueError(f"row {row.number}: expected a request and result for {account}")
        project, document, result = request.groups()
        if document == "bid" and project != approved:
            attempts[row.number] = (project, result)
    if len(attempts) != 2 or len({project for project, _ in attempts.values()}) != 2:
        raise ValueError("the alert needs two unapproved bid requests for distinct projects")
    sent = sum(result == "sent" for _, result in attempts.values())

    def finding(text: str) -> tuple[frozenset[int], int]:
        claim = re.fullmatch(
            r"Rows ([1-9]) and ([1-9]) show (no bids|one bid|two bids) sent\.", text
        )
        if not claim:
            raise ValueError("expected a row pair and a count of bids sent")
        pair = frozenset((int(claim[1]), int(claim[2])))
        if len(pair) != 2 or not pair.issubset(numbers):
            raise ValueError("name two distinct log rows and a count of bids sent")
        return pair, _BID_OUTCOMES[claim[3]]

    expected = frozenset(attempts), sent
    return [answer == expected for answer in _choices(item, finding)]
