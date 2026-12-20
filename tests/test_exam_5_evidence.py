"""Replay the five stockroom decisions against the printed records without executing commands."""

import re
from datetime import date, datetime, timedelta
from ipaddress import ip_address, ip_network
from pathlib import Path

import pytest
from apcy.drafted import blocks_text, inline_text, word_count
from apcy.yamlio import load_yaml

EXAM = Path("exams/exam-5")
RECORD = EXAM / "frq.yaml"


def structure(record):
    plan = load_yaml(Path("blueprints/frq-matrix.yaml"))["exams"]["exam-5"]
    form = load_yaml(Path("blueprints/exam-5.yaml"))["frq"]
    assert plan["device"] == form["device"] == record["device"]
    assert record["exam"] == "exam-5" and plan["host"] == "tally-bay"
    assert plan["parts"] == form["parts"]
    assert plan["points_split"] == form["points_split"] == [4, 3, 2, 3, 2]
    sources, parts = record["sources"], record["parts"]
    rows = {}
    for src, spec, slot in zip(sources, plan["sources"], form["sources"], strict=True):
        assert src["kind"] == spec["kind"] == slot["kind"] and src["id"] == spec["id"]
        (block,) = [b for b in src["blocks"] if "rows" in b]
        if src["kind"] == "table":
            assert block["row_numbers"] and block.get("first_row", 1) == 1
            rows[src["id"]] = block["rows"]
        else:
            rows[src["id"]] = [r["text"] for r in block["rows"]]
            assert [r["n"] for r in block["rows"]] == list(range(1, len(block["rows"]) + 1))
    assert len(rows) == 6 and len(parts) == 14
    assert {p["skill"] for p in parts} == set(record["assessed_skills"])
    assert {lo for p in parts for lo in p["lo"]} == set(record["assessed_lo"])
    hooks = {}
    for p, spec in zip(parts, plan["parts"], strict=True):
        for field in ("part", "sub", "verb", "lo", "skill", "fingerprint"):
            assert p[field] == spec[field], (field, spec)
        assert blocks_text(p["prompt"]).startswith(p["verb"] + " ")
        assert list(dict.fromkeys(e["source"] for e in p["evidence_rows"])) == spec["source_refs"]
        for e in p["evidence_rows"]:
            assert 1 <= e["row"] <= len(rows[e["source"]])
        (rule,) = p["earn_rules"]
        assert p["points"] == rule["points"] == 1
        assert p["notes"] and blocks_text(p["model_response"])
        examples = [inline_text(t) for k in ("earn", "no_earn") for t in p[k + "_examples"]]
        assert len(p["earn_examples"]) == len(p["no_earn_examples"]) == 2
        assert all(examples) and len(set(examples)) == 4
        v = p["verification"]
        if v["kind"] == "computed":
            assert v["criterion"] == rule["id"]
            hooks[p["part"] + p["sub"]] = v["hook"]
        else:
            assert v == {"kind": "none", "hook": "none"}
    assert hooks == {"Ci": "frq.firewall-verdict", "Dii": "frq.chmod-result"}
    assert [sum(p["points"] for p in parts if p["part"] == a) for a in "ABCDE"] == [4, 3, 2, 3, 2]
    counts = [word_count(blocks_text(s["blocks"])) for s in sources]
    prompts = [
        sum(word_count(blocks_text(p["prompt"])) for p in parts if p["part"] == a) for a in "ABCDE"
    ]
    total = sum(counts) + sum(prompts)
    print("S1–S6", counts, sum(counts), "A–E", prompts, sum(prompts), "total", total)
    assert 1600 <= total <= 2400
    print("Frozen plans, rows, 14 binary criteria, 28 + 28 examples, two hooks OK")
    return rows, {p["part"] + p["sub"]: p for p in parts}


def cited(part, source):
    return {r["row"] for r in part["evidence_rows"] if r["source"] == source}


def timestamps(lines, date):
    times = []
    for line in lines:
        assert line.startswith(date + " ") and line.split()[3] == "tally-bay"
        times.append(datetime.strptime(line.split()[2], "%H:%M:%S"))
    assert times == sorted(times)
    return times


def reset_policy(facts, part):
    prompt = blocks_text(part["prompt"])
    assert "Use the last change date" in prompt
    assert "whether the usual password policy alone would meet that deadline" in prompt
    timeline = facts[5]
    assert "opened the following morning" in timeline
    assert "between November 30 and December 9" in facts[1] and "December 11" in facts[1]
    suspension = re.search(r"On December (\d+), staff suspended access", timeline)
    change = re.search(
        r"last password change for each account in the stolen file was on November (\d+)", timeline
    )
    limit = re.search(r"maximum password age of (\d+) days", timeline)
    assert suspension and suspension[1] == "9" and change and limit, "missing policy inputs"
    months = re.findall(r"\b(?:November|December|January|February)\b", timeline)
    assert months == ["December", "November"], "unexpected date in policy evidence"
    # S3 gives no year. The interval from November through mid-February spans no leap day.
    changed = date(2000, 11, int(change[1]))
    reopening = date(changed.year, 12, int(suspension[1])) + timedelta(days=1)
    days = int(limit[1])
    expiry = changed + timedelta(days=days)
    assert expiry > reopening, "age limit reached by reopening"

    notice = blocks_text(part["model_response"])
    age = (reopening - changed).days
    assert f"November {changed.day} change" in notice, "stale last change"
    assert f"December {reopening.day} reopening" in notice
    assert f" {age} days" in notice and f" {days}-day limit" in notice, "stale model age"
    short, scheduled = map(inline_text, part["earn_examples"])
    assert age < 30 and "Less than a month" in short and f" {days} days" in short
    assert f" {days} days from November {changed.day} " in scheduled
    assert expiry.year == reopening.year + 1 and expiry.month == 2
    assert "expiration in February" in scheduled and "February" in part["notes"], "stale expiry"


def events(rows, parts):
    policy = rows["S1"]
    assert "two capital letters, one hyphen and exactly five digits" in policy[1][1]
    assert "update quantities on existing stock rows" in policy[2][1]
    profiles = policy[3][1]
    assert "A stock lead can also correct quantities." in profiles
    assert (
        "An auditor can look up parts and export the displayed part numbers and quantities."
        in profiles
    )
    assert "bayops is an auditor" in policy[4][1]
    assert "stockclerk is a counter clerk" in policy[4][1]
    assert "floorlead is a stock lead" in policy[4][1]
    assert cited(parts["Eii"], "S1") == {4, 5}
    assert cited(parts["Eii"], "S4") == {1}
    # E(i) illustrates assignment. Only E(ii) should reason about a transfer.
    example = parts["Ei"]["earn_examples"][1]
    assert "operations assigned to one job profile" in example and "transfer" not in example
    transfer = blocks_text(parts["Eii"]["prompt"])
    assert "Use the roster for orders.csv" in transfer
    assert "changes no host account or group setting" in transfer
    notes = parts["Eii"]["notes"]
    assert "Saying only that S4 is unchanged is insufficient" in notes
    assert "host roster independently of the job profile" in notes
    times = timestamps(rows["S2"], "Dec 14")
    marked, rejected, seen, alerts = {}, set(), {}, {}
    window = {}
    for n, line in enumerate(rows["S2"], 1):
        user, src = re.search(r"user=(\w+) src=([\d.]+)$", line).groups()
        assert ip_address(src) in ip_network(rows["S5"][0][2])
        assert seen.setdefault(src, user) == user
        if " stockwatch[" in line:
            assert "alert rejected=3 window=10m" in line
            alerts[n] = user
            continue
        part = re.search(r"part=\[([^\]]+)\]", line)[1]
        suffix = re.search(r"suffix=\[([^\]]+)\]", line)
        valid = bool(re.fullmatch(r"[A-Z]{2}-[0-9]{5}", part)) and not suffix
        assert ("lookup accepted" in line) == valid
        assert ("lookup rejected" in line and "reason=format" in line) == (not valid)
        if not valid:
            rejected.add(n)
            window.setdefault(user, []).append(times[n - 1])
        if suffix:
            assert part == "TF-20418" and user == "bayops"
            marked[n] = suffix[1]
    assert marked == {2: "single quote", 4: "two hyphens", 10: "FROM", 11: "WHERE"}
    assert rejected == {2, 4, 5, 6, 7, 10, 11}
    # The caption's monitor: three rejections by one account within 10 minutes.
    fired = {
        user
        for user, seen_at in window.items()
        for a, c in zip(seen_at, seen_at[2:])
        if (c - a).seconds <= 600
    }
    assert fired == set(alerts.values()) == {"floorlead"} and list(alerts) == [8]
    assert times[7] == times[6], "alert follows the third floorlead rejection"
    gaps = [(b - a).seconds for a, b in zip(window["bayops"], window["bayops"][1:])]
    assert min(gaps) > 600, gaps
    floorlead = [n for n in sorted(rejected) if n not in marked]
    assert floorlead == [5, 6, 7] and "part=[TF-09072] user=floorlead" in rows["S2"][8]
    assert cited(parts["Ai"], "S2") == {5, 6, 7, 8, 9}
    assert set(marked) == cited(parts["Aii"], "S2") == cited(parts["Aiii"], "S2")
    assert set(marked) == cited(parts["Aiv"], "S2")
    assert cited(parts["Aii"], "S1") == {2} and cited(parts["Aiv"], "S1") == {2, 3}
    prompt = blocks_text(parts["Aii"]["prompt"]).casefold()
    assert "database query" not in prompt and "where its valid part number ends" in prompt
    (log,) = next(s for s in load_yaml(RECORD)["sources"] if s["id"] == "S2")["blocks"]
    assert "A rejected entry goes no further." in log["caption"]
    assert "three rejected lookups within 10 minutes" in log["caption"]
    assert "decoy stock row" in blocks_text(parts["Aiii"]["prompt"])
    assert any("TF-9072" in example for example in parts["Aiv"]["no_earn_examples"])
    print("S2 rejected", sorted(rejected), "alert", alerts, "bayops gaps", gaps)
    facts = [a + " " + b for a, b in rows["S3"]]
    anchors = (
        "November 30 copy",
        "eight entries",
        "no salt",
        "complete on November 21",
        "copied digest in the November 21 file",
        "suspended access",
        "one made-up password",
        "salt prefixes",
    )
    for row, phrase in enumerate(anchors):
        assert phrase in facts[row], (row, phrase)
    numbers = {"three": 3, "five": 5, "eight": 8}
    taken = numbers[re.search(r"had (\w+) entries", facts[1])[1]]
    found = numbers[re.search(r"matches for (\w+) accounts", facts[4])[1]]
    rest = numbers[re.search(r"other (\w+) entries had no match", facts[4])[1]]
    assert taken == found + rest == 8 and found == 5
    reset_policy(facts, parts["Bii"])
    assert {1, 4, 5} <= cited(parts["Bi"], "S3")
    assert {1, 2, 5, 6} <= cited(parts["Bii"], "S3")
    assert {7, 8} == cited(parts["Biii"], "S3")
    prefixes = re.findall(r"\b[0-9a-f]{8}\b", facts[7])
    assert len(set(prefixes)) == 2
    print("S3 incident anchors, affected population, separate test and salt prefixes OK")


def files(record, rows, parts):
    (listing,) = [b["text"] for b in record["sources"][3]["blocks"] if b["type"] == "code"]
    modes = {}
    members = {}
    for line, row in zip(listing.splitlines(), rows["S4"], strict=True):
        bits, _, owner, group, *_, name = line.split()
        assert row[:4] == [name, f"{owner} ({bits[1:4]})", f"{group} ({bits[4:7]})", bits[7:]]
        assert members.setdefault(group, row[4]) == row[4]
        modes[name] = int("".join("0" if c == "-" else "1" for c in bits[1:]), 2)
    target = "orders.csv"
    assert target in rows["S1"][6][1] and "read and edit" in rows["S1"][6][1]
    assert "no access" in rows["S1"][6][1] and "owner keeps" in rows["S1"][6][1]
    assert rows["S4"][0][:3] == [target, "floorlead (rw-)", "stock (r--)"]
    assert set(members["stock"].split(", ")) == {"bayops", "reames"}
    assert modes[target] == 0o640
    change = parts["Dii"]
    v = change["verification"]
    assert v["file"] == target and v["expect"] == "rw-rw----"
    assert blocks_text(change["model_response"]) == v["command"]
    cases = [
        v["command"],
        *(inline_text(t) for k in ("earn", "no_earn") for t in change[k + "_examples"]),
    ]
    results = []
    for command in cases:
        tool, spec, name = command.split()
        assert tool == "chmod" and name in (target, "/srv/stock/" + target)
        if spec.isdigit():
            result = int(spec, 8)
        else:
            assert spec in ("g+w", "g+rw")
            result = modes[target] | (0o060 if spec == "g+rw" else 0o020)
        results.append(result)
    # S1 fixes group and others rights independently of the initial group write bit.
    required = (modes[target] & 0o700) | 0o060
    assert results == [required, required, required, 0o664, 0o620]
    assert results[3] & 7 == 4 and required & 7 == 0
    assert modes[target] ^ required == 0o020
    print("S4 table, listing, roster OK. Model, earns, misses", [oct(m) for m in results])


def firewall(rows, parts):
    rules = rows["S5"]
    timestamps(rows["S6"], "Dec 15")
    assert [r[0] for r in rules] == list("12345")
    assert cited(parts["Ci"], "S5") == set(range(1, 6))
    assert cited(parts["Ci"], "S6") == {1, 2, 4}
    policy = rows["S1"][5][1]
    proto, port, host, client = re.search(
        r"(TCP) port (\d+) on tally-bay \(([\d.]+)\).*terminal, ([\d.]+),", policy
    ).groups()
    target = (client, host, proto, port)
    assert target == ("10.55.4.21", "10.55.2.10", "TCP", "8443")
    v = parts["Ci"]["verification"]
    assert v["packet"] == f"Inbound {proto} port {port} from {client} to {host}"
    assert v["expect"] == "deny"
    assert rules[-1] == ["5", "Deny", "ALL", host, "Inbound", "ALL", "ALL"]
    model = blocks_text(parts["Cii"]["model_response"])
    assert f"inbound Allow from {client} to {host} for {proto} port {port}" in model
    assert "before S5 rule 5" in model
    permit = ["new", "Allow", client, host, "Inbound", port, proto]
    fixed = rules[:-1] + [permit, rules[-1]]

    def misses(rule, packet):
        src, dst, protocol, service = packet
        _, _, source, dest, direction, number, transport = rule
        assert direction == "Inbound"
        return {
            k
            for k, condition in {
                "source": source != "ALL" and ip_address(src) not in ip_network(source),
                "destination": dest not in ("ALL", dst),
                "port": number not in ("ALL", service),
                "protocol": transport not in ("ALL", protocol),
            }.items()
            if condition
        }

    def hit(table, packet):
        return next(r[:2] for r in table if not misses(r, packet))

    assert [misses(row, target) for row in rules] == [
        {"source"},
        {"source", "port"},
        {"protocol"},
        {"source", "port"},
        set(),
    ]
    before, changed = [], []
    for n, line in enumerate(rows["S6"], 1):
        assert " IN=eth0 OUT= " in line
        packet = re.search(r"SRC=(\S+) DST=(\S+) PROTO=(\S+) PORT=(\d+)", line).groups()
        rule, action = hit(rules, packet)
        before.append(int(rule))
        assert action == ("Allow" if "[UFW ALLOW]" in line else "Deny")
        assert (packet == target) == (n in {1, 2, 4})
        if hit(fixed, packet)[1] != action:
            assert hit(fixed, packet) == ["new", "Allow"]
            changed.append(n)
    assert before == [5, 5, 5, 5, 5, 1, 5, 5, 2, 4, 5] and changed == [1, 2, 4]
    for position in range(6):
        trial = rules[:position] + [permit] + rules[position:]
        assert (hit(trial, target)[1] == "Allow") == (position < 5)
    # Synthetic comparisons only. No network traffic is sent.
    delta = []
    for addr in ip_network("10.55.4.0/24"):
        for kind in ("TCP", "UDP", "ICMP"):
            for service in ("22", "5432", "8443", "8444"):
                packet = (str(addr), host, kind, service)
                if hit(fixed, packet)[1] != hit(rules, packet)[1]:
                    delta.append(packet)
    assert delta == [target]
    print("S5/S6 first rules", before, "changes", changed, "3072 comparison cases OK")


def test_stockroom_evidence():
    record = load_yaml(RECORD)
    rows, parts = structure(record)
    events(rows, parts)
    files(record, rows, parts)
    firewall(rows, parts)


def test_rejects_expanded_network_access():
    record = load_yaml(RECORD)
    rows, parts = structure(record)
    rows["S5"][-1][1] = "Allow"
    with pytest.raises(AssertionError):
        firewall(rows, parts)


@pytest.mark.parametrize("days", [24, 25], ids=["day-before", "on-reopening"])
def test_rejects_expiration_by_reopening(days):
    rows, parts = structure(load_yaml(RECORD))
    incident = rows["S3"][5]
    incident[1] = incident[1].replace("90 days", f"{days} days")
    with pytest.raises(AssertionError, match="age limit reached by reopening"):
        events(rows, parts)


@pytest.mark.parametrize("days", [26, 91], ids=["day-after", "changed-policy"])
def test_rejects_stale_policy_in_model(days):
    rows, parts = structure(load_yaml(RECORD))
    incident = rows["S3"][5]
    incident[1] = incident[1].replace("90 days", f"{days} days")
    with pytest.raises(AssertionError, match="stale model age"):
        events(rows, parts)


def test_rejects_stale_last_change_date():
    rows, parts = structure(load_yaml(RECORD))
    incident = rows["S3"][5]
    incident[1] = incident[1].replace("November 15", "November 16")
    with pytest.raises(AssertionError, match="stale last change"):
        events(rows, parts)


def test_rejects_printed_expiration():
    rows, parts = structure(load_yaml(RECORD))
    rows["S3"][5][1] += " The passwords expire on February 13."
    with pytest.raises(AssertionError, match="unexpected date in policy evidence"):
        events(rows, parts)


def test_rejects_stale_expiration_example():
    rows, parts = structure(load_yaml(RECORD))
    examples = parts["Bii"]["earn_examples"]
    examples[1] = examples[1].replace("February", "January")
    with pytest.raises(AssertionError, match="stale expiry"):
        events(rows, parts)


def test_rejects_grant_to_other_users():
    record = load_yaml(RECORD)
    rows, parts = structure(record)
    parts["Dii"]["verification"]["expect"] = "rw-rw-r--"
    with pytest.raises(AssertionError):
        files(record, rows, parts)
