"""Read three shared exhibits. Each decision uses just its own stem and the printed data."""

from __future__ import annotations

import re
from dataclasses import dataclass, replace
from datetime import date
from ipaddress import IPv4Address

from apcy.verify.helpers import firewall as fw
from apcy.verify.helpers import permissions
from apcy.verify.items import ParsedItem, Table, block_text
from apcy.verify.registry import hook

_NAME = r"[a-z][a-z0-9-]*"
_FILE = rf"{_NAME}\.[a-z]+"
_ORG = r"[A-Z][a-z]+(?: [A-Z][a-z]+)*"
_POS = r"[1-9][0-9]*"
_NAT = rf"(?:0|{_POS})"
_TIME = r"(?:[01][0-9]|2[0-3]):[0-5][0-9]"
_DAY = r"[A-Z][a-z]{2} [1-9][0-9]?"


def _read(pattern: str, text: str, field: str) -> re.Match[str]:
    match = re.fullmatch(pattern, text)
    if not match:
        raise ValueError(f"unrecognized {field}: {text!r}")
    return match


def _day(text: str) -> None:
    month, day = text.split()
    months = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    date(2000, months.index(month) + 1, int(day))  # Logs have no year. Allow leap day.


def _stem(item: ParsedItem, pattern: str) -> re.Match[str]:
    if len(item.stem) != 1 or item.stem[0]["type"] != "paragraph":
        raise ValueError("expected one stem paragraph")
    return _read(pattern, item.stem_text, "question")


def _options(item: ParsedItem, pattern: str) -> list[re.Match[str]]:
    if len(item.options) != 4 or len({option.text for option in item.options}) != 4:
        raise ValueError("expected four distinct options")
    for option in item.options:
        if len(option.blocks) != 1 or option.blocks[0]["type"] != "paragraph":
            raise ValueError(f"expected one paragraph for option {option.text!r}")
    return [_read(pattern, option.text, "option") for option in item.options]


def _intro(item: ParsedItem, *kinds: str) -> str:
    if tuple(b["type"] for b in item.stimulus) != ("paragraph", *kinds):
        raise ValueError(f"expected an introduction followed by {kinds}")
    return block_text(item.stimulus[0])


@dataclass
class _Switch:
    # Sample number -> (minute, service types, request counts).
    samples: dict[str, tuple[str, list[str], list[int]]]
    joins: dict[str, set[str]]
    isolated: str
    peers: set[str]


def _switch(item: ParsedItem) -> _Switch:
    intro = _read(
        rf"{_ORG} collected traffic samples while the network was clean\. Each lists the "
        r"service and request count for three consecutive minutes\. During a later restart, "
        r"the switch logged every link change from the first connection onward\. Devices on "
        rf"different LANs cannot reach each other\. The ({_NAME}) normally contacts one printer\. "
        r"No network surveys were authorized\.",
        _intro(item, "log"),
        "switch conditions",
    )
    (log,) = item.logs()
    if log.caption or len(log.rows) < 8:
        raise ValueError("expected samples, link changes and a paired observation")
    records = []
    for index, (number, line) in enumerate(log.rows, 1):
        row = _read(
            rf"({_DAY}) ({_TIME}:[0-5][0-9]) ({_NAME}) (sample|link|AI|switch): (.+)",
            line,
            "switch record",
        )
        if number != index or (records and row[2] <= records[-1][2]):
            raise ValueError("expected consecutive row numbers and increasing times")
        records.append(row)
    _day(records[0][1])
    if len({(row[1], row[3]) for row in records}) != 1:
        raise ValueError("expected a single switch and date")
    if [row[4] for row in records] != (
        ["sample"] * 4 + ["link"] * (len(records) - 6) + ["AI", "switch"]
    ):
        raise ValueError("expected four samples, link changes, AI and switch records in order")

    samples = {}
    for row in records[:4]:
        number, types, counts = _read(
            rf"({_POS}) type=({_NAME}(?:,{_NAME}){{2}}) count=({_POS}(?:,{_POS}){{2}})",
            row[5],
            "three-minute sample",
        ).groups()
        if number in samples:
            raise ValueError("duplicate traffic sample")
        samples[number] = (row[2][:5], types.split(","), list(map(int, counts.split(","))))

    active = {}
    joins: dict[str, set[str]] = {}
    isolated = None
    for row in records[4:-2]:
        name, action, lan = _read(
            rf"({_NAME}) (?:(joins|leaves) LAN ({_POS})|isolated from peers)",
            row[5],
            "link change",
        ).groups()
        if action == "joins":
            if name in active or name == isolated:
                raise ValueError(f"{name} already connected or isolated")
            active[name] = lan
            joins.setdefault(name, set()).add(row[2][:5])
        elif action == "leaves":
            if active.pop(name, None) != lan:
                raise ValueError(f"{name} was not on LAN {lan}")
        else:
            if isolated or name not in active:
                raise ValueError("expected one isolation of a connected device")
            isolated = name
            network = active.pop(name)
            # Record the snapshot now. Later connections cannot retroactively become peers.
            peers = {device for device, segment in active.items() if segment == network}
    if not isolated:
        raise ValueError("missing isolation event")

    event, actor = _read(
        rf"event ({_POS}), ({_NAME}) traffic looks like routine printing",
        records[-2][5],
        "AI observation",
    ).groups()
    observation = _read(
        rf"event ({_POS}), ({_NAME}) contacted {_POS} internal addresses on one port "
        rf"in {_POS} seconds",
        records[-1][5],
        "switch observation",
    )
    if (event, actor) != observation.groups() or actor != intro[1] or actor not in active:
        raise ValueError("expected both observations for the same event and connected device")
    return _Switch(samples, joins, isolated, peers)


@hook("logs.isolation-peer")
def isolation_peer(item: ParsedItem) -> list[bool]:
    target = _stem(
        item,
        rf"An intruder controls the ({_NAME})\. Immediately before isolation, which device "
        r"could the intruder reach directly from the \1 to try to spread the compromise\?",
    )[1]
    switch = _switch(item)
    if switch.isolated != target or len(switch.peers) != 1:
        raise ValueError("expected one reachable peer of the named device before isolation")
    choices = _options(item, rf"The ({_NAME}) that connected at ({_TIME})")
    if len(switch.joins) != 5 or {m[1] for m in choices} != switch.joins.keys() - {target}:
        raise ValueError("expected a choice for each other device")
    for choice in choices:
        if choice[2] not in switch.joins[choice[1]]:
            raise ValueError(f"unrecorded connection in option {choice[0]!r}")
    return [choice[1] in switch.peers for choice in choices]


@hook("logs.baseline-sample")
def baseline_sample(item: ParsedItem) -> list[bool]:
    stem = _stem(
        item,
        r"An analyst concluded that traffic for a single service was steady enough to establish "
        rf"an anomaly detection baseline\. The expected rate was ({_POS}) requests per minute "
        rf"with a tolerance of ({_NAT}) in either direction\. Which sample best supports "
        r"that conclusion over the full three minutes\?",
    )
    rate, tolerance = map(int, stem.groups())
    samples = _switch(item).samples
    choices = _options(item, rf"Sample ({_POS}) from ({_TIME})")
    if {(m[1], m[2]) for m in choices} != {(n, data[0]) for n, data in samples.items()}:
        raise ValueError("expected one option per sample with its recorded time")
    steady = {
        n
        for n, (_, services, counts) in samples.items()
        if len(set(services)) == 1 and all(abs(count - rate) <= tolerance for count in counts)
    }
    if len(steady) != 1:
        raise ValueError("expected one steady sample within tolerance")
    return [choice[1] in steady for choice in choices]


@dataclass
class _Workshop:
    history: dict[str, list[tuple[str, str]]]
    scheduled_file: str
    reports: list[str]
    edit: str
    due: str
    staff_file: str
    mode: permissions.Mode
    owner: str
    group: str
    members: set[str]


def _history(text: str) -> dict[str, list[tuple[str, str]]]:
    history: dict[str, list[tuple[str, str]]] = {}
    lines = iter(text.split("\n"))
    time = _read(rf"({_TIME})  trusted copies", next(lines), "trusted heading")[1]
    baseline = True
    measured: set[str] = set()
    for line in lines:
        heading = re.fullmatch(rf"({_TIME})  check", line)
        if heading:
            if not measured or heading[1] <= time:
                raise ValueError("expected nonempty digest groups in increasing time order")
            time = heading[1]
            baseline = False
            measured.clear()
            continue
        name, digest = _read(rf"({_FILE}) - ([0-9a-f]{{64}})", line, "SHA-256 row").groups()
        if name in measured or (not baseline and name not in history):
            raise ValueError(f"duplicate measurement or missing trusted digest for {name}")
        measured.add(name)
        history.setdefault(name, []).append((time, digest))
    if not measured or any(len(values) < 2 for values in history.values()):
        raise ValueError("expected at least one check per trusted file and nonempty final check")
    return history


def _workshop(item: ParsedItem) -> _Workshop:
    _read(
        rf"{_ORG} compares SHA-256 digests with trusted starting values\. Each check produces "
        r"an immediate report\. The terminal also lists a separate review schedule and the Linux "
        r"permissions and complete group roster for a staff file\. All times are on the same day\.",
        _intro(item, "code"),
        "workshop conditions",
    )
    if item.stimulus[1].get("variant") != "terminal":
        raise ValueError("expected terminal output")
    sections = item.code_blocks()[0].split("\n\n")
    if len(sections) != 3:
        raise ValueError("expected digest history, report schedule and file access sections")
    history = _history(sections[0])
    scheduled, times, edit, due = _read(
        rf"({_FILE}) +scheduled digest reports at ({_TIME}(?:, {_TIME})+)\n"
        rf" +confirmed edit ({_TIME}), report due ({_TIME})",
        sections[1],
        "digest report schedule",
    ).groups()
    reports = times.split(", ")
    if reports != sorted(set(reports)) or edit in reports or not reports[0] < edit < reports[-1]:
        raise ValueError("expected ordered reports strictly bracketing the edit")
    if due < edit:
        raise ValueError("report due before edit")

    mode, owner, group, day, staff, roster, accounts = _read(
        rf"(-[rwx-]{{9}}) {_POS} ({_NAME}) ({_NAME}) {_NAT} ({_DAY}) {_TIME} ({_FILE})\n"
        rf"({_NAME}) members: ({_NAME}(?:, {_NAME})*)",
        sections[2],
        "regular file and group roster",
    ).groups()
    _day(day)
    if scheduled == staff or {scheduled, staff} & history.keys():
        raise ValueError("expected separate files for the three sections")
    members = accounts.split(", ")
    if group != roster or len(set(members)) != len(members):
        raise ValueError("expected distinct members of the listed group")
    return _Workshop(
        history,
        scheduled,
        reports,
        edit,
        due,
        staff,
        permissions.decode(mode).mode,
        owner,
        group,
        set(members),
    )


def _first_change(history: dict[str, list[tuple[str, str]]], target: str) -> tuple[str, str, str]:
    """Last match, earliest mismatch and the new digest for one file."""
    readings = history.get(target)
    if not readings:
        raise ValueError(f"no digest history for {target}")
    last, trusted = readings[0]
    for time, digest in readings[1:]:
        if digest != trusted:
            return last, time, digest
        last = time
    raise ValueError(f"no mismatch observed for {target}")


def _change_reports(item: ParsedItem) -> list[bool]:
    checked, target, prefix = _stem(
        item,
        rf"A separate check at ({_TIME}) confirmed the trusted digest for ({_FILE})\. "
        r"The only change approved during monitoring was the update shown with a digest "
        r"beginning ([0-9a-f]{8})\. Which report correctly interprets a file[’']s earliest "
        r"mismatch and gives the narrowest interval for the change that caused it\?",
    ).groups()
    history = _workshop(item).history
    if len(history) != 2 or target not in history:
        raise ValueError("the separate check must name one of two monitored files")
    readings = history[target]
    start, trusted = readings[0]
    if not start < checked < readings[-1][0] or any(t == checked for t, _ in readings):
        raise ValueError("expected a separate check between readings for the named file")
    readings.append((checked, trusted))
    readings.sort()

    # The prefix locates a printed file and full digest. A repeat reading of the same
    # version is harmless, but a second matching version makes the approval ambiguous.
    versions = {
        (name, digest)
        for name, rows in history.items()
        for _, digest in rows
        if digest.startswith(prefix)
    }
    changes = {name: _first_change(history, name) for name in history}
    if len(versions) != 1:
        raise ValueError("the approval must identify one file and full digest")
    approved, digest = versions.pop()
    if changes[approved][2] != digest:
        raise ValueError("the approval must identify an observed first mismatch")

    choices = _options(
        item,
        rf"After ({_TIME}) and by ({_TIME}) — "
        rf"(approved update to|possible tampering with) ({_FILE})",
    )
    claims = set()
    flags = []
    for choice in choices:
        last, first, action, name = choice.groups()
        if last >= first or name not in changes or (action, name) in claims:
            raise ValueError(f"invalid or repeated change report {choice[0]!r}")
        claims.add((action, name))
        authorized = action == "approved update to"
        flags.append(changes[name][:2] == (last, first) and authorized == (name == approved))
    return flags


@hook("hashes.change-window")
def change_window(item: ParsedItem) -> list[bool]:
    if item.stem_text.startswith("A separate check"):
        return _change_reports(item)
    target = _stem(
        item,
        r"What is the narrowest interval supported by the digest history for the change that "
        rf"produced the earliest observed mismatch in ({_FILE})\?",
    )[1]
    last, time, _ = _first_change(_workshop(item).history, target)
    choices = _options(item, rf"After ({_TIME}) and by ({_TIME})")
    for choice in choices:
        if choice[1] >= choice[2]:
            raise ValueError(f"empty interval in option {choice[0]!r}")
    return [choice.groups() == (last, time) for choice in choices]


def _minutes(time: str) -> int:
    return int(time[:2]) * 60 + int(time[3:])


@hook("hashes.review-deadline")
def review_deadline(item: ParsedItem) -> list[bool]:
    target = _stem(
        item,
        rf"The edit to ({_FILE}) changes its digest and remains in place\. Which assessment "
        r"best describes the earliest scheduled report that can reveal the edit\?",
    )[1]
    schedule = _workshop(item)
    if target != schedule.scheduled_file:
        raise ValueError(f"no report schedule for {target}")
    report = next(time for time in schedule.reports if time > schedule.edit)
    delay = _minutes(report) - _minutes(schedule.due)
    choices = _options(
        item,
        rf"The ({_TIME}) report is (?:on time|({_POS}) (minutes?) (early|late))\.",
    )
    results = []
    for choice in choices:
        time, amount, unit, direction = choice.groups()
        if amount and (amount == "1") != (unit == "minute"):
            raise ValueError(f"invalid unit in option {choice[0]!r}")
        claimed = int(amount or 0) * (-1 if direction == "early" else 1)
        results.append(time == report and claimed == delay)
    return results


_CLASS = r"(owner|group|others)"


def _writing_classes(item: ParsedItem, file: _Workshop) -> list[bool]:
    """Each option names one class (`The owner class alone`) or two (`The owner and group
    classes`); the satisfying option names exactly the classes whose triplet has write."""
    target = _stem(
        item,
        rf"In the listing for ({_FILE}), the first character shows the file type\. Which "
        r"permission classes do the remaining bits authorize to write to the file\?",
    )[1]
    if target != file.staff_file:
        raise ValueError(f"no permission listing for {target}")
    choices = _options(item, rf"The {_CLASS} class alone|The {_CLASS} and {_CLASS} classes")
    order = ("owner", "group", "others")
    claims = []
    for choice in choices:
        named = [name for name in choice.groups() if name]
        if len(set(named)) != len(named) or named != sorted(named, key=order.index):
            raise ValueError(f"repeated or unordered classes in {choice[0]!r}")
        if set(named) in claims:
            raise ValueError(f"repeated class claim {choice[0]!r}")
        claims.append(set(named))
    rights = {"owner": file.mode.owner, "group": file.mode.group, "others": file.mode.others}
    writers = {name for name in order if rights[name].write}
    return [claim == writers for claim in claims]


@hook("permissions.writer-class")
def writer_class(item: ParsedItem) -> list[bool]:
    file = _workshop(item)
    if item.stem_text.startswith("In the listing for"):
        return _writing_classes(item, file)
    pair = item.stem_text.startswith("Both members")
    if pair:
        group, target = _stem(
            item,
            rf"Both members of ({_NAME}) request write access to ({_FILE})\. The owner uses the "
            r"owner permissions even when listed in the group\. Which approval cites the "
            r"permissions that authorize the write\?",
        ).groups()
        if group != file.group or len(file.members) != 2 or file.owner not in file.members:
            raise ValueError("expected the owner and one other member of the file group")
    else:
        target = _stem(
            item,
            rf"Four applicants request write access to ({_FILE})\. Which approval cites the "
            r"permissions that actually authorize the write\?",
        )[1]
    if target != file.staff_file:
        raise ValueError(f"no permission listing for {target}")
    choices = _options(
        item,
        rf"Approve ({_NAME}) under the (?:(owner|group) permissions|permissions for others)\.",
    )
    if pair:
        claims = {(user, role) for user in file.members for role in ("owner", "group")}
        if {m.groups() for m in choices} != claims:
            raise ValueError("expected owner and group claims for both listed applicants")
    elif len({m[1] for m in choices}) != 4:
        raise ValueError("expected four different applicants")
    results = []
    for choice in choices:
        user, claim = choice.groups()
        if user == file.owner:
            actual, rights = "owner", file.mode.owner
        elif user in file.members:
            actual, rights = "group", file.mode.group
        else:
            actual, rights = "others", file.mode.others
        results.append((claim or "others") == actual and rights.write)
    return results


@dataclass
class _Inventory:
    resources: dict[str, tuple[int, int]]
    memory: int
    cpu: int
    services: dict[str, fw.Packet]
    rules: list[fw.Rule]
    station: str
    desk: str | None


def _table(table: Table, title: str, *headers: str) -> None:
    if table.caption != title or table.columns != headers:
        raise ValueError(f"expected {title} with columns {headers}")
    if not table.rows or any(len(row) != len(headers) for row in table.rows):
        raise ValueError(f"missing or incomplete rows in {title}")


def _port(text: str) -> int:
    if not re.fullmatch(_POS, text) or int(text) > fw.MAX_PORT:
        raise ValueError(f"invalid destination port {text!r}")
    return int(text)


def _inventory(item: ParsedItem) -> _Inventory:
    source, desk, host, memory, cpu = _read(
        rf"{_ORG} is reviewing its equipment\. The packing station at ([0-9.]+) "
        r"(?:and the service desk at (?P<desk>[0-9.]+) use|uses) the services at ([0-9.]+)\. "
        r"(?(desk)|The host firewall applies the first matching rule\. )"
        rf"A proposed local detector needs at least ({_POS}) MB of free memory and at least "
        rf"({_POS})% spare processing capacity\.",
        _intro(item, "table", "table", "table"),
        "equipment requirements",
    ).groups()
    devices, services, rules = item.tables()
    _table(devices, "Equipment", "Device", "Function", "Address", "Free memory", "Spare processing")
    if len(devices.rows) != 4:
        raise ValueError("expected four inventory entries")
    resources = {}
    addresses = set()
    for number, role, address, free, spare in devices.rows:
        _read(_POS, number, "device number")
        _read(r"[A-Z][a-z]+(?: [a-z]+(?:-[a-z]+)*)+", role, "device function")
        IPv4Address(address)
        available = int(_read(rf"({_NAT}) MB", free, "free memory")[1])
        processing = int(_read(rf"({_NAT})%", spare, "spare processing")[1])
        if number in resources or address in addresses or processing > 100:
            raise ValueError("duplicate device, repeated address or invalid capacity")
        resources[number] = available, processing
        addresses.add(address)
    sources = [source, desk] if desk else [source]
    if (
        len(set(sources)) != len(sources)
        or host in sources
        or not {host, *sources} <= addresses
        or int(cpu) > 100
    ):
        raise ValueError("expected distinct inventory endpoints and a valid CPU requirement")

    _table(services, f"Services at {host}", "Service", "Protocol", "Destination port")
    packets = {}
    for name, protocol, port in services.rows:
        _read(r"[A-Z][a-z]+(?: [a-z]+)*", name, "service name")
        _read("TCP|UDP", protocol, "service protocol")
        packet = fw.make_packet("Inbound", protocol, _port(port), source, host)
        if name.lower() in packets or packet in packets.values():
            raise ValueError("duplicate service or protocol/port pair")
        packets[name.lower()] = packet
    if len(packets) < 2:
        raise ValueError("expected competing services")

    _table(
        rules,
        f"Host firewall at {host}",
        "Rule",
        "Action",
        "Source",
        "Destination",
        "Direction",
        "Port",
        "Protocol",
    )
    if len(rules.rows) != len(sources) + 1:
        raise ValueError("expected one allowance per source and one final denial")
    *allows, deny = rules.rows
    for row in rules.rows:
        _read(_POS, row[0], "rule number")
    if {row[1:] for row in allows} != {
        ("Allow", address, host, "Inbound", "ALL", "ALL") for address in sources
    }:
        raise ValueError("expected a broad inbound allow for each source")
    if deny[1:] != ("Deny", "ALL", host, "Inbound", "ALL", "ALL"):
        raise ValueError("expected an explicit final inbound deny")
    return _Inventory(
        resources,
        int(memory),
        int(cpu),
        packets,
        fw.parse_rule_table(rules.columns, rules.rows),
        source,
        desk,
    )


@hook("firewall.restrict-service")
def restrict_service(item: ParsedItem) -> list[bool]:
    number, target = _stem(
        item,
        rf"Which edit to rule ({_POS}) best preserves the packing station’s access to the "
        r"([a-z]+(?: [a-z]+)*) service while blocking its access to the other listed services\?",
    ).groups()
    inventory = _inventory(item)
    allow, deny = inventory.rules
    if int(number) != allow.number or target not in inventory.services:
        raise ValueError("expected the station rule and a listed service")
    choices = _options(
        item,
        rf"(?:Set the port to ({_POS}) and (?:the protocol to (TCP|UDP)|keep the protocol "
        r"setting)|Keep the port setting and set the protocol to (TCP|UDP))\.",
    )
    results = []
    for choice in choices:
        port, protocol, protocol_only = choice.groups()
        edited = replace(
            allow,
            port=fw.PortSpec.parse(str(_port(port))) if port else allow.port,
            protocol=protocol or protocol_only or allow.protocol,
        )
        admitted = {
            name
            for name, packet in inventory.services.items()
            if fw.evaluate([edited, deny], packet).allowed
        }
        results.append(admitted == {target})
    return results


@hook("firewall.restrict-sources")
def restrict_sources(item: ParsedItem) -> list[bool]:
    """Test both edited allowances against every service from each source."""
    station, first, second = _stem(
        item,
        r"This host denies inbound traffic unless an Allow rule matches\. "
        r"The packing station needs ([a-z ]+)\. The service desk needs ([a-z ]+) and ([a-z ]+)\. "
        r"Which port and protocol settings for the two Allow rules best limit each source "
        r"to its required services among those listed\?",
    ).groups()
    inventory = _inventory(item)
    requested = {station, first, second}
    if not inventory.desk or len(requested) != 3 or not requested <= inventory.services.keys():
        raise ValueError("expected listed services for the station and the service desk")
    required = {inventory.station: {station}, inventory.desk: {first, second}}
    *allows, deny = inventory.rules
    setting = rf"(TCP|UDP|both protocols) on (?:port ({_POS})|any port) for rule ({_POS})"
    choices = _options(item, rf"Use {setting} and {setting}\.")
    results = []
    seen = set()
    for choice in choices:
        edits = {}
        for protocol, port, number in (choice.groups()[:3], choice.groups()[3:]):
            edits[int(number)] = (
                "ALL" if protocol == "both protocols" else protocol,
                fw.PortSpec.parse(str(_port(port)) if port else "ALL"),
            )
        if edits.keys() != {rule.number for rule in allows}:
            raise ValueError("each option must edit both Allow rules")
        signature = tuple(edits[rule.number] for rule in allows)
        if signature in seen:
            raise ValueError("duplicate pair of edits")
        seen.add(signature)
        rules = [
            replace(rule, protocol=protocol, port=port)
            for rule, (protocol, port) in zip(allows, signature, strict=True)
        ]
        rules.append(deny)
        admitted = {
            address: {
                name
                for name, packet in inventory.services.items()
                if fw.evaluate(rules, replace(packet, source=IPv4Address(address))).allowed
            }
            for address in required
        }
        results.append(admitted == required)
    return results


@hook("capacity.installation-shortfall")
def installation_shortfall(item: ParsedItem) -> list[bool]:
    question = _stem(
        item,
        r"A technician ruled out one installation of the local detector for lack of resources\. "
        r"Which finding best explains that decision\?|"
        r"(?P<trial>The bakery wants to try a less demanding local detector on the one device "
        r"that falls short of the proposed detector’s requirements\. Given typical resource use, "
        r"which recommendation is best supported\?)|"
        r"(?P<reason>A technician ruled out the proposed detector on one device and recommended "
        r"testing signature matching instead of anomaly analysis there\. "
        r"Which finding best explains both decisions\?)",
    )
    inventory = _inventory(item)
    failures = {
        device: (memory < inventory.memory, cpu < inventory.cpu)
        for device, (memory, cpu) in inventory.resources.items()
        if memory < inventory.memory or cpu < inventory.cpu
    }
    if len(failures) != 1:
        raise ValueError("expected exactly one device with insufficient resources")
    if question["trial"] or question["reason"]:
        comparison = (
            r"\. (Signature matching|Anomaly analysis) typically needs fewer resources\."
            if question["reason"]
            else r", so try (signature matching|anomaly analysis)\."
        )
        choices = _options(
            item,
            rf"Device ({_POS}) falls short on (memory|processing capacity) alone" + comparison,
        )
        devices = {m[1] for m in choices}
        if (
            len(devices) != 2
            or not devices <= inventory.resources.keys()
            or len({(m[1], m[2]) for m in choices}) != 2
        ):
            raise ValueError("compare both methods for one shortfall on each of two devices")
        # Typical resource demand ranks trials. It cannot guarantee a particular product fits.
        return [
            method.lower() == "signature matching"
            and failures.get(device) == (resource == "memory", resource == "processing capacity")
            for device, resource, method in (choice.groups() for choice in choices)
        ]
    choices = _options(
        item,
        rf"Device ({_POS}) lacks (?:both memory and processing capacity|"
        r"(memory|processing capacity) but has enough (memory|processing capacity))\.",
    )
    results = []
    for choice in choices:
        device, lacking, enough = choice.groups()
        if device not in inventory.resources or (lacking and lacking == enough):
            raise ValueError(f"unknown device or inconsistent resources in option {choice[0]!r}")
        # A missing single-resource capture means the option claims both shortfalls.
        claim = (lacking in (None, "memory"), lacking in (None, "processing capacity"))
        results.append(failures.get(device) == claim)
    return results
