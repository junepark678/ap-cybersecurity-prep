"""Replay the printed orchard evidence, including decisions outside the two FRQ hooks.

Only parse the supplied text. No file command or sign-in from the question is executed.
"""

import re
from collections import Counter
from copy import deepcopy
from datetime import datetime, timedelta
from ipaddress import IPv4Address, IPv4Network, summarize_address_range
from itertools import combinations, pairwise
from pathlib import Path

import pytest
import yaml
from apcy.drafted import blocks_text, inline_text, word_count
from apcy.verify.helpers import firewall, permissions


def read(path):
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def record():
    return read("exams/exam-2/frq.yaml")


def test_exam_2_plan_and_reading_load(record):
    parts = record["parts"]
    split = Counter(p["part"] for p in parts)
    for plan in (
        read("blueprints/frq-matrix.yaml")["exams"]["exam-2"],
        read("blueprints/exam-2.yaml")["frq"],
    ):
        assert record["device"] == plan["device"]
        assert [split[k] for k in "ABCDE"] == plan["points_split"] == [2, 2, 3, 3, 4]
        for i, (s, fixed) in enumerate(zip(record["sources"], plan["sources"], strict=True), 1):
            assert (s["id"], s["kind"]) == (fixed.get("id", f"S{i}"), fixed["kind"])
        for part, fixed in zip(parts, plan["parts"], strict=True):
            refs = sorted({r["source"] for r in part["evidence_rows"]})
            assert {k: refs if k == "source_refs" else part[k] for k in fixed} == fixed
            assert part["points"] == 1 and [r["points"] for r in part["earn_rules"]] == [1]
            assert part["notes"] and part["model_response"] and part["verification"]
            assert min(len(part[k]) for k in ("earn_examples", "no_earn_examples")) >= 2
    sources = [word_count(blocks_text(s["blocks"])) for s in record["sources"]]
    prompts = sum(word_count(blocks_text(p["prompt"])) for p in parts)
    total = sum(sources) + prompts
    print(f"Sources {sources} = {sum(sources)}, prompts {prompts}, total {total}")
    assert 1600 <= total <= 2400


def block(record, source, kind):
    return next(
        b for s in record["sources"] if s["id"] == source for b in s["blocks"] if b["type"] == kind
    )


def rows(record, source):
    return {
        i: row
        for s in record["sources"]
        if s["id"] == source
        for b in s["blocks"]
        if b["type"] == "table" and b["row_numbers"]
        for i, row in enumerate(b["rows"], b.get("first_row", 1))
    }


def events(record, source):
    result = {}
    for row in block(record, source, "log")["rows"]:
        month, day, at, host, service, message = row["text"].split(maxsplit=5)
        assert (month, day, host) == ("Sep", "9", "dew-hub")
        assert service == {"S2": "sensorlink[412]:", "S4": "console-auth[733]:"}[source]
        assert row["n"] == len(result) + 1
        result[row["n"]] = datetime.strptime(at, "%H:%M:%S"), message
    assert all(a[0] <= b[0] for a, b in pairwise(result.values()))
    return result


def fields(pattern, text):
    match = re.search(pattern, text)
    assert match, (pattern, text)
    return match.groups()


def check_sensors(record, inventory, prompts, models):
    # S2 uses zone numbers. Only S1 places those zones in physical blocks.
    zones = {}
    assert block(record, "S1", "code")["variant"] == "map"
    site_map = block(record, "S1", "code")["text"]
    for zone, prefix, end, area in re.findall(
        r"Zone (\d+) covers (\w+)-01 to \2-(\d+) in the (\w+) block", inventory[1][2]
    ):
        assert f"{area.upper()} BLOCK" in site_map and f"{prefix}-01 to {prefix}-{end}" in site_map
        zones[zone] = area, {f"{prefix}-{i:02}" for i in range(1, int(end) + 1)}
    assert set(zones) == {"41", "42"}
    radio = events(record, "S2")
    cycles = {zone: [] for zone in zones}
    losses, stations = [], set()
    for n, (at, message) in radio.items():
        if "linked=" in message:
            zone, linked, total = fields(r"zone=(\d+) linked=(\d+) of (\d+)", message)
            assert int(total) == len(zones[zone][1]), "installed sensors"
            cycles[zone].append((at, int(linked)))
        if "lost at" in message:
            zone, count, station = fields(
                r"zone=(\d+) links? lost at (?:(\d+) more stations|station (\d+))", message
            )
            if station:
                assert station not in stations and f"NB-{station}" in zones[zone][1], "station"
                stations.add(station)
            losses.append((n, zone, at, int(count or 1)))
    assert [n for n, *_ in losses] == [3, 4, 5]
    assert {z for _, z, _, _ in losses} == {"41"}
    assert losses[-1][2] - losses[0][2] == timedelta(seconds=3), "loss interval"
    assert sum(loss[3] for loss in losses) == len(zones["41"][1]) == 14, "lost links"
    assert "self-test passed" in radio[8][1]
    assert fields(r"zone=(\d+) recovery report, (\d+) stations rejoined", radio[12][1]) == (
        "41",
        "14",
    )
    assert fields(r"attempts=(\d+) succeeded=(\d+)", radio[9][1]) == ("56", "0"), "rejoins"
    times = [at for at, _ in cycles["41"]]
    assert times == [at for at, _ in cycles["42"]]
    assert all(b - a == timedelta(minutes=10) for a, b in pairwise(times))
    assert times[0] < losses[0][2] < losses[-1][2] < times[1] < times[2] < radio[12][0] < times[3]
    assert [k for _, k in cycles["41"]] == [14, 0, 0, 14], "outage"
    assert [k for _, k in cycles["42"]] == [12] * 4, "unaffected zone"
    assert zones["41"][0] == "north" and "north block" in models["Aii"], "scan site"

    # A flood can reach other sensors, excluding the sender itself.
    (sender,) = fields(r"sensor (\w+-\d+)", prompts["Dii"])
    assert "every other sensor" in inventory[1][3]
    assert "forward no traffic between blocks" in inventory[11][1], "isolation"
    before = set.union(*(devices for _, devices in zones.values())) - {sender}
    (after,) = [devices - {sender} for _, devices in zones.values() if sender in devices]
    counts = len(before), len(after), len(before - after)
    assert counts == (25, 11, 14) and after == zones["42"][1] - {sender}, "sensor peers"
    reported = fields(
        r"(\d+) other sensors.*?only the (\d+) other south.*?the (\d+) north", models["Dii"]
    )
    assert tuple(map(int, reported)) == counts, "model peer counts"


def pump_network(record):
    site_map = block(record, "S1", "code")["text"]
    (prefix,) = fields(r"RIDGE PUMP HOUSE  ([\d.]+/\d+)", site_map)
    return IPv4Network(prefix)


def check_firewall(record, inventory, prompts, models, hook):
    # Check every printed inclusive range, including the /16 in the address register.
    assert inventory[5][1] == "See the site map", "duplicate pump range"
    networks = {5: pump_network(record)}
    assert str(networks[5]) == "10.52.30.0/24", "map range"
    for i in (1, 3, 4, 6, 16):
        prefix, lo, hi = fields(
            r"([\d.]+/\d+)(?: \(| covers )([\d.]+) (?:to|through) ([\d.]+)", inventory[i][1]
        )
        net = networks[i] = IPv4Network(prefix)
        assert (str(net.network_address), str(net.broadcast_address)) == (lo, hi), "endpoints"
    assert not any(networks[a].overlaps(networks[b]) for a, b in combinations((1, 3, 4, 5, 6), 2))
    assert "pump controller" in inventory[5][2], "pump"
    assert str(networks[5]) in models["Diii"], "pump"
    # D(iii) reads the controller's network from the map. Each labelled area must
    # carry the range of the one inventory network that serves it.
    site_map = block(record, "S1", "code")["text"]
    labels = re.findall(r"\| ([A-Z][A-Z ]*?)  ([\d.]+/\d+) ", site_map)
    assert labels == [
        ("NORTH BLOCK", str(networks[1])),
        ("BARREL STORE", str(networks[4])),
        ("SOUTH BLOCK", str(networks[1])),
        ("RIDGE PUMP HOUSE", str(networks[5])),
    ], "map range"
    (pump_area,) = [line for line in site_map.splitlines() if "RIDGE PUMP HOUSE" in line]
    assert "pump controller" in pump_area and "ridge pump house" in inventory[5][3], "pump"
    assert "grove-ap" in inventory[4][2] and "grove-ap" in site_map, "map range"
    assert "S1 map" in prompts["Diii"] and "area that holds the pump controller" in prompts["Diii"]
    host = inventory[2][1]
    maintenance, site = networks[3], networks[16]
    assert "All addresses in the maintenance range" in inventory[8][1]
    assert "All other sources must be denied" in inventory[8][1]
    tablet, dest, proto, port = fields(
        r"tablet at ([\d.]+) .*console at ([\d.]+) on (\w+) port (\d+)", prompts["Bi"]
    )
    assert dest == host and (proto, port) == fields(r"(\w+) port (\d+)", inventory[8][1])
    assert IPv4Address(tablet) in networks[4] and networks[4].subnet_of(site)
    packet = firewall.make_packet("Inbound", proto, port, tablet, dest)
    assert packet == firewall.parse_packet(hook["packet"]), "tablet packet"

    table = block(record, "S3", "table")
    rules = firewall.parse_rule_table(table["columns"], table["rows"])
    assert [r.number for r in rules] == [1, 2, 3, 4]
    assert rules[-1] == firewall.make_rule(4, "deny", "inbound", "ALL", "ALL", "ALL"), "fallback"
    assert [r.number for r in rules if r.matches(packet)] == [3, 4], "original matches"
    verdict = firewall.evaluate(rules, packet)
    assert verdict.action == hook["expect"] == "allow" and verdict.rule is not None
    assert models["Bi"].startswith(f"Rule {verdict.rule.number} allows the request."), (
        "model deciding rule"
    )
    number, old, new = fields(
        r"In rule (\d+), replace the source ([\d./]+) with ([\d.]+/\d+)", models["Bii"]
    )
    edited = deepcopy(table["rows"])
    column = table["columns"].index("Source")
    assert number == "3" and edited[int(number) - 1][column] == old == str(site)
    edited[int(number) - 1][column] = new
    fixed = firewall.parse_rule_table(table["columns"], edited)
    assert IPv4Network(new) == maintenance, "repair range"

    # The failure is the range, not one source: a denial for the tablet's segment
    # alone, placed before rule 3, still admits the other internal segments.
    narrow = deepcopy(table["rows"])
    narrow.insert(2, ["3", "Deny", str(networks[4]), host, "Inbound", port, proto])
    narrow = firewall.parse_rule_table(
        table["columns"], [[str(i), *row[1:]] for i, row in enumerate(narrow, 1)]
    )
    assert not firewall.evaluate(narrow, packet).allowed
    for i in (1, 5):
        third = str(networks[i].network_address + 7)
        request = firewall.make_packet("Inbound", proto, port, third, dest)
        assert networks[i].subnet_of(site) and not networks[i].overlaps(maintenance)
        assert firewall.evaluate(narrow, request).allowed, "third source"

    # Each contiguous source predicate changes only at a boundary. Exercise both
    # sides, all maintenance addresses (including spares), and every actual client.
    clients = {
        IPv4Address(fields(r"src=([\d.]+)", msg)[0]) for _, msg in events(record, "S4").values()
    }
    probes = clients | {IPv4Address(tablet), *maintenance}
    for net in networks.values():
        probes.update(
            (
                net.network_address - 1,
                net.network_address,
                net.broadcast_address,
                net.broadcast_address + 1,
            )
        )
    for address in probes:
        for policy, scope in ((rules, site), (fixed, maintenance)):
            request = firewall.make_packet("Inbound", proto, port, str(address), dest)
            verdict = firewall.evaluate(policy, request)
            assert verdict.rule and verdict.rule.number == (3 if address in scope else 4), "rule"
            assert verdict.allowed == (address in scope), "console access"
            if address in clients and policy is rules:
                assert verdict.allowed, "recorded connection"
            for i, service, allowed in ((1, 7, networks[1]), (2, 9, maintenance)):
                protocol, service_port = fields(r"(\w+) port (\d+)", inventory[service][1])
                other = firewall.make_packet("Inbound", protocol, service_port, str(address), dest)
                result = firewall.evaluate(policy, other)
                assert result.rule and result.rule.number == (i if address in allowed else 4)
                assert result.allowed == (address in allowed), "other service"


def check_signins(record, inventory, accounts, prompts, models):
    caption = block(record, "S4", "log")["caption"]
    start, end = fields(r"hours are (\d+:\d+) to (\d+:\d+)", caption)
    usual = set(re.findall(r"\d+\.\d+\.\d+\.\d+", caption))
    assert usual == set(re.findall(r"\d+\.\d+\.\d+\.\d+", inventory[3][2])), "usual origins"
    log = events(record, "S4")
    attempts, accepted, methods = {}, [], {}
    for n, (at, msg) in log.items():
        assert start <= at.strftime("%H:%M") <= end, "normal hours"
        outcome, user, src, method, reason = fields(
            r"^sign-in (\w+) user=(\w+) src=([\d.]+)(?: method=(\S+))?(?: reason=(.+))?$", msg
        )
        if outcome == "accepted":
            assert reason is None and method
            accepted.append(n)
        else:
            assert outcome == "failed" and reason
        if method:
            assert user in accounts
            assert methods.setdefault(user, method) == method, "method"
        attempts[n] = (user, src, reason)

    unusual = [n for n in accepted if attempts[n][1] not in usual]
    assert unusual == [9], "unusual success"
    user, origin, _ = attempts[unusual[0]]
    assert (user, origin) == ("koren", "10.52.60.37")
    assert models["Cii"].startswith(f"S4 row {unusual[0]} accepts {user} from {origin}."), (
        "model success row"
    )
    assert attempts[2][0] == user and attempts[2][1] in usual
    assert attempts[11][:2] == attempts[12][:2] and attempts[11][2] == "wrong password"
    assert accepted == [1, 2, 3, 4, 9, 10, 12, 13]
    burst = [n for n, (_, src, _) in attempts.items() if src == origin]
    assert burst == [5, 6, 7, 8, 9]
    assert log[burst[-1]][0] - log[burst[0]][0] == timedelta(seconds=28), "burst duration"

    exposure = {}
    for i, (email, data, login, reuse) in rows(record, "S5").items():
        name, domain = email.split("@")
        assert domain == "dewbasket.test" and data == "sign-in name and password", "exposed data"
        assert login == (name if name in accounts else "none"), "account mapping"
        exposure[name] = (i, reuse)
    assert "passwords were all different" in block(record, "S5", "paragraph")["text"]
    assert Counter(attempts[i][0] for i in burst) == Counter(exposure.keys()), "burst names"
    assert [exposure[attempts[i][0]][0] for i in burst] == [1, 4, 5, 3, 2], "exposure rows"
    # A passed password check need not open a session. A nonexistent account
    # supplies no password evidence. A mismatch is consistent with a change,
    # but it cannot identify the submitted value.
    passed = set()
    for n in burst:
        login, _, reason = attempts[n]
        _, reuse = exposure[login]
        if reason == "no such account":
            assert login not in accounts and reuse == "not applicable"
        elif reason == "wrong password":
            assert reuse.startswith("no,"), "changed password"
        else:
            assert reuse == "yes", "password match"
            passed.add(login)
    assert passed == {"icorso", "koren"}
    (token_user,) = fields(r"listed for (\w+) in S5", prompts["Ciii"])
    assert token_user == attempts[8][0] == attempts[3][0] == attempts[13][0] == "icorso"
    assert methods[token_user] == "password+token" and methods["koren"] == "password"
    assert (
        "physical device" in caption and attempts[8][2] == "password correct, token not presented"
    ), "possession"


def check_files(record, inventory, register, accounts, parts):
    command, *lines = block(record, "S6", "code")["text"].splitlines()
    directory = command.split()[-1]
    files = {}
    for i, line in enumerate(lines, 7):
        mode, _, owner, group, _, _, _, _, name = line.split()
        assert register[i][:4] == [name, owner, group, mode], "file register"
        files[name] = permissions.decode(mode).mode
    assert {n: m.octal for n, m in files.items()} == {
        "calibration.csv": "664",
        "moisture.log": "640",
        "rotation.txt": "600",
    }
    name, owner, group, *_ = register[7]
    assert all(inventory[i][0] == name for i in (12, 13, 14))
    assert "must read and edit" in inventory[12][1] and "no execute" in inventory[12][1]
    assert (
        f"All other members of {group}" in inventory[13][1] and "never change" in inventory[13][1]
    )
    assert "no access" in inventory[14][1]
    assert owner == "otern" and "calibration lead" in accounts[owner][0]
    assert {u for u, (_, groups) in accounts.items() if group in groups} == {
        owner,
        "dewops",
        "nleto",
        "rweiss",
    }, "membership"

    def access(mode):
        result = {}
        for login, (_, groups) in accounts.items():
            category = "owner" if login == owner else "group" if group in groups else "others"
            result[login] = (category, getattr(mode, category).letters)
        return result

    current = files[name]
    assert access(current) == {
        "otern": ("owner", "rw-"),
        "nleto": ("group", "rw-"),
        "rweiss": ("group", "rw-"),
        "dewops": ("group", "rw-"),
        "icorso": ("others", "r--"),
        "koren": ("others", "r--"),
    }
    category, rights = access(current)["nleto"]
    claim = f"The {category} bits {rights} allow reading and writing."
    assert claim in blocks_text(parts["Ei"]["model_response"]), "model access"
    part = parts["Eiii"]
    hook = part["verification"]
    command = part["model_response"][0]["text"]
    assert command == hook["command"] and hook["file"] == name, "model command"
    cmd, spec, target = command.split()
    assert (cmd, target) == ("chmod", name) and spec.isdigit()
    final = permissions.chmod(current, spec)
    assert final == permissions.parse_mode_text(hook["expect"]) and final.bits == 0o640
    assert access(final) == {
        "otern": ("owner", "rw-"),
        "nleto": ("group", "r--"),
        "rweiss": ("group", "r--"),
        "dewops": ("group", "r--"),
        "icorso": ("others", "---"),
        "koren": ("others", "---"),
    }
    # The symbolic near miss works, but fails the explicitly numeric format.
    for label in ("earn_examples", "no_earn_examples"):
        for example in part[label]:
            cmd, spec, target = inline_text(example).split()
            assert cmd == "chmod" and target in (name, f"{directory}/{name}")
            equivalent = permissions.chmod(current, spec) == final
            assert (equivalent and spec.isdigit()) == (label == "earn_examples"), "example"
    symbolic = inline_text(part["no_earn_examples"][1])
    assert symbolic == f"chmod g-w,o-r {name}", "symbolic example"
    assert permissions.chmod(current, symbolic.split()[1]) == final


def replay(record):
    parts = {p["part"] + p["sub"]: p for p in record["parts"]}
    prompts = {key: blocks_text(p["prompt"]) for key, p in parts.items()}
    models = {key: blocks_text(p["model_response"]) for key, p in parts.items()}
    inventory, register = rows(record, "S1"), rows(record, "S6")
    accounts = {
        u: (duty, groups.split(", ")) for u, duty, groups in block(record, "S6", "table")["rows"]
    }
    check_sensors(record, inventory, prompts, models)
    check_firewall(record, inventory, prompts, models, parts["Bi"]["verification"])
    check_signins(record, inventory, accounts, prompts, models)
    check_files(record, inventory, register, accounts, parts)


def test_exam_2_evidence(record):
    replay(record)


@pytest.mark.parametrize(
    "source, row, column, original, replacement, failure",
    [
        ("S1", 3, 1, "10.52.8.15", "10.52.8.16", "endpoints"),
        ("S1", 5, 2, "pump controller", "sensor", "pump"),
        ("S1", 5, 1, "See the site map", "10.52.30.0/24", "duplicate pump range"),
        ("S1", 11, 1, "forward no", "forward all", "isolation"),
        ("S1", 0, "text", "10.52.30.0/24", "10.52.31.0/24", "map range"),
        ("S1", 0, "text", "SOUTH BLOCK  10.52.40.0/24", "SOUTH BLOCK  10.52.30.0/24", "map range"),
        ("S1", 0, "text", "controller, tank", "relay, tank", "pump"),
        ("S2", 4, "text", "station 09", "station 03", "station"),
        ("S2", 5, "text", "12 more", "11 more", "lost links"),
        ("S2", 5, "text", "09:02:14", "09:02:15", "loss interval"),
        ("S2", 7, "text", "linked=12", "linked=11", "unaffected zone"),
        ("S2", 9, "text", "succeeded=0", "succeeded=1", "rejoins"),
        ("S3", 3, 2, "10.52.0.0/16", "10.52.8.0/28", "original matches"),
        ("S3", 4, 1, "Deny", "Allow", "fallback"),
        ("S4", 5, "text", "09:11:02", "09:11:03", "burst duration"),
        ("S4", 9, "text", "10.52.60.37", "10.52.8.5", "unusual success"),
        ("S4", 8, "text", "token not presented", "bad token", "possession"),
        ("S4", 13, "text", "09:46:51", "18:46:51", "normal hours"),
        ("S5", 2, 3, "yes", "no, changed", "password match"),
        ("S5", 3, 1, "password", "password and token", "exposed data"),
        ("S5", 4, 3, "no, changed in July", "yes", "changed password"),
        ("S6", 3, 2, "fieldcal", "pumpcrew", "membership"),
        ("S6", 7, 1, "otern", "nleto", "file register"),
        ("S6", 0, "text", "-rw-rw-r--", "-rw-r-----", "file register"),
        ("Bi", 0, "prompt", "10.52.60.25", "10.52.60.26", "tablet packet"),
        ("Bi", 0, "model_response", "Rule 3", "Rule 2", "model deciding rule"),
        ("Cii", 0, "model_response", "row 9", "row 10", "model success row"),
        ("Ei", 0, "model_response", "reading and writing", "reading only", "model access"),
        ("Bii", 0, "model_response", "10.52.8.0/28", "10.52.8.0/29", "repair range"),
        ("Dii", 0, "model_response", "25 other", "26 other", "model peer counts"),
        ("Eiii", 0, "model_response", "640", "644", "model command"),
    ],
)
def test_exam_2_rejects_inconsistent_evidence(
    record, source, row, column, original, replacement, failure
):
    changed = deepcopy(record)
    if not source.startswith("S"):
        part = next(p for p in changed["parts"] if p["part"] + p["sub"] == source)
        target = part[column][0]
        column = "text"
    elif row == 0:
        target = block(changed, source, "code")
    elif column == "text":
        target = block(changed, source, "log")["rows"][row - 1]
    else:
        target = rows(changed, source)[row]
    assert original in target[column]
    target[column] = target[column].replace(original, replacement)
    with pytest.raises(AssertionError, match=failure):
        replay(changed)


def test_pump_range_is_the_controller_network_not_the_allocation(record):
    part = next(p for p in record["parts"] if p["part"] + p["sub"] == "Diii")
    inventory = rows(record, "S1")
    pump = pump_network(record)
    site = IPv4Network(fields(r"allocation ([\d.]+/\d+) covers", inventory[16][1])[0])
    assert pump.subnet_of(site) and pump != site

    def ranges(text):
        found = {IPv4Network(n) for n in re.findall(r"\d+\.\d+\.\d+\.\d+/\d+", text)}
        for lo, hi in re.findall(r"(\d+\.\d+\.\d+\.\d+) through (\d+\.\d+\.\d+\.\d+)", text):
            (net,) = summarize_address_range(IPv4Address(lo), IPv4Address(hi))
            found.add(net)
        return found

    # Every credited response gives the controller's own network, with or without
    # the containing allocation. The allocation alone does not earn.
    assert all(pump in ranges(inline_text(e)) for e in part["earn_examples"])
    assert any(site in ranges(inline_text(e)) for e in part["earn_examples"])
    parent = [e for e in part["no_earn_examples"] if ranges(inline_text(e)) == {site}]
    assert len(parent) == 1 and "subnetting" in parent[0].lower()
    (rule,) = [r["text"] for r in part["no_earn_rules"] if r["id"] == "diii-range"]
    assert str(site) in rule and str(pump) in rule and "S1 row 16" in rule
    assert "not a larger range that also contains it" in part["notes"]
    # The prompt must not hand over a creditable method term.
    assert not re.search(r"segment|subnet", blocks_text(part["prompt"]), re.I)


def test_extent_credit_survives_a_wrong_location(record):
    extent = next(p for p in record["parts"] if p["part"] + p["sub"] == "Ai")
    notes = extent["notes"]
    assert "location only in A(ii)" in notes
    assert "even if the response names the wrong zone or block" in notes
