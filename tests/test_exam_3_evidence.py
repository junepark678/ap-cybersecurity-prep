"""Replay the September 16 case from the exhibits, without executing any printed command."""

import re
from collections import Counter, defaultdict
from copy import deepcopy
from dataclasses import replace
from datetime import timedelta
from pathlib import Path

import pytest
import yaml
from apcy.drafted import blocks_text, word_count
from apcy.verify.helpers import firewall, logs, permissions


def read(path):
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def record():
    return read("exams/exam-3/frq.yaml")


def block(record, source, kind):
    exhibit = next(s for s in record["sources"] if s["id"] == source)
    return next(b for b in exhibit["blocks"] if b["type"] == kind)


def test_exam_3_plan_and_reading_load(record):
    sources, parts = record["sources"], record["parts"]
    split = Counter(p["part"] for p in parts)
    for plan in (
        read("blueprints/frq-matrix.yaml")["exams"]["exam-3"],
        read("blueprints/exam-3.yaml")["frq"],
    ):
        assert record["device"] == plan["device"]
        assert [split[p] for p in "ABCDE"] == plan["points_split"] == [2, 2, 3, 3, 4]
        for i, (source, fixed) in enumerate(zip(sources, plan["sources"], strict=True), 1):
            assert source["id"] == fixed.get("id", f"S{i}")
            assert source["kind"] == fixed["kind"]
            if source["kind"] == "table":
                assert block(record, source["id"], "table")["row_numbers"]
        for p, fixed in zip(parts, plan["parts"], strict=True):
            refs = sorted({r["source"] for r in p["evidence_rows"]})
            assert {k: refs if k == "source_refs" else p[k] for k in fixed} == fixed
            assert p["points"] == 1 and [r["points"] for r in p["earn_rules"]] == [1]
            assert p["notes"] and p["model_response"] and p["no_earn_rules"]
            assert all(len(set(p[k])) >= 2 for k in ("earn_examples", "no_earn_examples"))
    counts = [word_count(blocks_text(s["blocks"])) for s in sources]
    prompts = sum(word_count(blocks_text(p["prompt"])) for p in parts)
    total = sum(counts) + prompts
    print(f"Source words {counts} = {sum(counts)}, prompts {prompts}, total {total}.")
    assert 1600 <= total <= 2400


def events(record, source):
    rows = block(record, source, "log")["rows"]
    entries = logs.parse_rows((r["n"], r["text"]) for r in rows)
    for i, event in enumerate(entries, 1):
        assert event.number == i
        assert event.fields["host"] == "cel-forge" and event.time.strftime("%m-%d") == "09-16"
    assert [e.time for e in entries] == sorted(e.time for e in entries)
    return {e.number: e for e in entries}


def extract(pattern, text):
    match = re.search(pattern, text)
    assert match, (pattern, text)
    return match.groups()


def cited(part, source):
    return [r["row"] for r in part["evidence_rows"] if r["source"] == source]


def installation(record, policy, parts):
    history = events(record, "S3")
    msg = {i: e.fields["message"] for i, e in history.items()}
    assert "name and build number appear together" in policy[1]
    name, allowed = extract(r"sole entry is (.+), build (\d+)", policy[2])
    assert "leaves the originals intact" in policy[2]
    assert f"Build {allowed} displayed an overlay" in msg[3]
    assert "original drawings unchanged" in msg[6]
    user, tool, actual, parent = extract(
        r"user=(\w+) installed (.+) build (\d+) and started (preview\[\d+\]) for job 28", msg[9]
    )
    assert tool == name and (allowed, actual, user) == ("6", "7", "lroe")
    assert f'user={user} opened package labeled "Studio approved {tool}, build {actual}"' in msg[8]
    assert "Scheduled signature scan of installed files finished" in msg[7]
    assert history[9].time - history[7].time == timedelta(minutes=12, seconds=17)
    assert history[2].time < history[7].time < history[8].time < history[9].time
    assert "Job 28 on hold after local launch failure" in msg[2]
    assert history[10].fields["pid"] == extract(r"\[(\d+)\]", parent)[0]
    assert history[10].fields["process"] == "preview"
    assert f"Build {actual} displayed an overlay" in msg[10]
    owner, thumbs, spool = extract(r"^(\S+) started background tasks (\S+) and (\S+)$", msg[11])
    assert owner == parent == "preview[513]" and parent in blocks_text(parts["Cii"]["prompt"])
    assert (thumbs, spool) == ("thumbs[516]", "spool[518]")
    assert msg[12] == f"{spool} replaced 14 originals with low-resolution copies"
    comparison = blocks_text(parts["Aii"]["prompt"]).casefold()
    assert "build" not in comparison
    assert "original drawings from the change recorded in s3" in comparison
    assert any("public folder" in example for example in parts["Aii"]["no_earn_examples"])
    assert cited(parts["Aii"], "S1") == [2]
    assert {9, 11, 12} <= set(cited(parts["Aii"], "S3"))
    assert "14 originals" in blocks_text(parts["Aii"]["model_response"])
    assert msg[13].startswith(thumbs) and msg[13].endswith("exited")
    assert msg[14] == f"{parent} exited" and msg[17] == f"{spool} exited"
    exit_time = history[14].time
    later = [
        i
        for i, e in history.items()
        if e.time > exit_time and msg[i].startswith((thumbs, spool)) and "drawings" in msg[i]
    ]
    attack = parts["Cii"]
    assert later == [16] and {11, 14, 16} <= set(cited(attack, "S3"))
    assert msg[16] == f"{spool} copied private drawings to a public folder without user consent"
    assert history[16].time - exit_time == timedelta(seconds=22)
    assert all(history[i].time < history[i + 1].time for i in range(9, 17))
    # The task and timestamp locate the event but leave the attack unidentified.
    lookup = f"spool, in the {history[16].time:%H:%M:%S} entry."
    assert lookup in attack["no_earn_examples"] and lookup not in attack["earn_examples"]
    assert "type of attack" in blocks_text(attack["prompt"])
    assert "unauthorized disclosure" in attack["earn_rules"][0]["text"]
    answer = blocks_text(attack["model_response"])
    assert "unauthorized disclosure" in answer
    assert "spool, process 518" in answer and "S3 row 16" in answer


def sign_ins(record, parts):
    auth = events(record, "S4")
    (source,) = extract(r"attempts from ([\d.]+)\.", blocks_text(parts["Bi"]["prompt"]))
    assert source == "10.53.8.42"
    failed = defaultdict(list)
    successes = []
    for n, event in auth.items():
        if event.family == "auth_log":
            action, user, addr = extract(
                r"^(Failed|Accepted) password for (\w+) from ([\d.]+)$", event.fields["message"]
            )
            if action == "Failed":
                failed[addr].append((n, event.time, user))
            else:
                successes.append((n, addr))
    assert [n for n, _ in successes] == [3, 6, 12, 13]
    assert all(addr != source for _, addr in successes)
    audit = auth[14].fields
    assert audit["process"] == "audit"
    assert audit["message"] == (
        f"Independent check confirmed the same commonly used password was tried in every attempt "
        f"from {source}"
    )
    burst = failed[source]
    assert [n for n, _, _ in burst] == [4, 5, 7, 8, 10, 11]
    assert cited(parts["Bi"], "S4") == [n for n, _, _ in burst] + [14]
    assert len({user for _, _, user in burst}) == 6
    assert [(t - burst[0][1]).total_seconds() for _, t, _ in burst] == list(range(0, 11, 2))
    assert burst[-1][1] < auth[14].time
    assert [user for _, _, user in failed["10.53.8.51"]] == ["mnoll", "mnoll"]
    assert [user for _, _, user in failed["10.53.8.53"]] == ["tdel"]
    assert "six different accounts" in blocks_text(parts["Bi"]["model_response"])
    prompt = blocks_text(parts["Bii"]["prompt"])
    assert source in prompt and "10.53.8.51" in prompt and "short time interval" in prompt
    assert cited(parts["Bii"], "S4") == [1, 2, 3] + [n for n, _, _ in burst]

    # Test every address separately. The independent audit never enters the live monitor.
    threshold, window = map(
        int,
        extract(
            r"at least (\d+) distinct usernames fail from that address within (\d+) seconds",
            blocks_text(parts["Bii"]["model_response"]),
        ),
    )

    def alerts(limit, seconds):
        result = {}
        for addr, attempts in failed.items():
            for n, end, _ in attempts:
                users = {u for _, t, u in attempts if 0 <= (end - t).total_seconds() < seconds}
                if len(users) >= limit:
                    result[addr] = n
                    break
        return result

    assert (threshold, window) == (4, 15)
    assert alerts(threshold, window) == {source: 8}
    assert alerts(3, 10) == {source: 7}
    assert alerts(5, 60) == {source: 10}


def launch(record, policy, parts):
    filename, account = extract(r"script \./(\S+) directly as (\w+)", policy[3])
    table = block(record, "S2", "table")["rows"]
    lines = block(record, "S2", "code")["text"].splitlines()
    files = {}
    for row, line in zip(table, lines, strict=True):
        mode, _, owner, group, _, _, _, modified, name = line.split()
        assert row[0] == name and (owner, group) == (account, "riglead")
        files[name] = permissions.decode(mode).mode
        if "Read succeeded" in row[2]:
            assert files[name].owner.read
        if "appended" in row[2]:
            assert files[name].owner.write and modified == "08:15"
    assert [r[0] for r in table if "Direct launch failed" in r[2]] == [filename]
    assert filename == "render.sh" and account == "celops"
    start = files[filename]
    assert start.octal == "640"
    assert not any(c.execute for c in (start.owner, start.group, start.others))
    target = start.bits | 0o100

    def apply(command):
        verb, spec, path = command.split()
        assert verb == "chmod" and path.removeprefix("./") == filename
        return permissions.chmod(start, spec)

    write = parts["Dii"]
    model = blocks_text(write["model_response"])
    result = apply(model)
    assert result.bits == target == 0o740
    assert start.group.letters == result.group.letters == "r--"
    # Misclassifying celops breaks the repair alone. Neither the original lack of
    # execute bits nor the group's read/write comparison depends on that choice.
    mistaken = apply("chmod g+x render.sh")
    assert mistaken.group.execute and not mistaken.owner.execute
    assert (mistaken.group.read, mistaken.group.write) == (True, False)
    assert not apply("chmod 700 render.sh").group.read
    assert result.others == start.others
    assert "r--" in blocks_text(parts["Diii"]["model_response"])
    assert all(apply(example) == result for example in write["earn_examples"])
    assert [apply(ex).octal for ex in write["no_earn_examples"]] == ["750", "700"]
    for code in ("Dii", "Diii"):
        hook = parts[code]["verification"]
        assert hook["hook"] == "frq.chmod-result" and hook["source"] == "S2"
        assert hook["command"] == model and hook["file"] == filename
        assert hook["expect"] == result.octal


def transfers(record, policy, parts):
    (host,) = extract(r"cel-forge \(([\d.]+)\)", block(record, "S1", "paragraph")["text"])

    def service(n):
        dest, proto, port = extract(r"([\d.]+) on (TCP|UDP) port (\d+)", policy[n])
        return firewall.make_packet("outbound", proto, port, host, dest)

    export, status, queue = map(service, (4, 5, 6))
    assert policy[4].startswith("Block all requests from this workstation")
    assert all(policy[i].startswith("Keep") for i in (5, 6))
    assert status == replace(export, protocol="UDP")
    assert queue == replace(export, port=4740)
    assert (export.port, export.protocol) == (4700, "TCP")
    table = block(record, "S5", "table")
    rules = firewall.parse_rule_table(table["columns"], table["rows"])
    assert [r.number for r in rules] == [1, 2, 3, 4]
    packets = {}
    recorded = {}
    for i, event in events(record, "S6").items():
        f = event.fields
        assert bool(f["in"]) != bool(f["out"])
        direction = "inbound" if f["in"] else "outbound"
        assert f["destination" if f["in"] else "source"] == host
        packets[i] = firewall.make_packet(
            direction, f["protocol"], f["port"], f["source"], f["destination"]
        )
        recorded[i] = {"ALLOW": "allow", "BLOCK": "deny"}[f["verdict"]]

    def trace(rows):
        decisions = {}
        for i, packet in packets.items():
            hit = firewall.evaluate(rows, packet)
            assert hit.rule is not None
            decisions[i] = hit.rule.number, hit.action
        return decisions

    current = trace(rules)
    assert [n for n, _ in current.values()] == [1, 4, 2, 3, 2, 1, 2]
    assert {i: v for i, (_, v) in current.items()} == recorded
    # Locate E(i)'s packet from the printed question and S6 alone, before using the hook.
    miss = parts["Ei"]
    request = r"(TCP|UDP) request to ([\d.]+) on port (\d+)"
    target = extract(request, blocks_text(miss["prompt"]))
    matches = [
        i for i, p in packets.items() if (p.protocol, str(p.destination), str(p.port)) == target
    ]
    assert matches == cited(miss, "S6") == [2]
    assert cited(miss, "S5") == [1, 2, 3, 4]
    answer = blocks_text(miss["model_response"])
    assert extract(request, answer) == target and "S6 row 2" in answer
    assert current[2] == (4, "allow") and "rule 4" in answer
    for code, packet, row_ids in (
        ("Ei", export, [2]),
        ("Eiii", status, [3, 5, 7]),
        ("Eiv", queue, [4]),
    ):
        assert [i for i, p in packets.items() if p == packet] == row_ids
        hook = parts[code]["verification"]
        assert hook["hook"] == "frq.firewall-verdict" and hook["source"] == "S5"
        assert firewall.parse_packet(hook["packet"], whole=True) == packet
        assert hook["expect"] == recorded[row_ids[0]] == "allow"
    assert cited(parts["Eii"], "S6") == [2]
    assert cited(parts["Eiv"], "S6") == [4]
    # Holding every other field fixed, direction alone defeats rule 1.
    assert not rules[0].matches(export) and replace(rules[0], direction="outbound").matches(export)
    assert "rule 3" in blocks_text(parts["Eiv"]["model_response"])

    assert "at the top of S5" in blocks_text(parts["Eiii"]["prompt"])
    assert "new first rule blocked only" in blocks_text(parts["Eiv"]["prompt"])
    (protocol,) = extract(r"Use (\w+) alone", blocks_text(parts["Eiii"]["model_response"]))
    deny = firewall.make_rule(
        0,
        "deny",
        export.direction,
        protocol,
        export.port,
        str(export.source),
        str(export.destination),
    )
    narrow = trace([deny, *rules])
    broad = trace([replace(deny, protocol="ALL"), *rules])
    assert narrow == current | {2: (0, "deny")}
    assert broad == narrow | {i: (0, "deny") for i in (3, 5, 7)}


def replay(record):
    parts = {p["part"] + p["sub"]: p for p in record["parts"]}
    policy = {n: r[1] for n, r in enumerate(block(record, "S1", "table")["rows"], 1)}
    installation(record, policy, parts)
    sign_ins(record, parts)
    launch(record, policy, parts)
    transfers(record, policy, parts)


def test_exam_3_evidence(record):
    replay(record)


@pytest.mark.parametrize(
    "source, row, old, new",
    [
        ("S1", 2, "build 6", "build 7"),
        ("S1", 3, "celops", "lroe"),
        ("S1", 4, "Block all", "Allow all"),
        ("S1", 5, "UDP", "TCP"),
        ("S2", 1, "-rw-r-----", "-rw-r-x---"),
        ("S2", 1, "celops", "tdel"),
        ("S3", 7, "09:00:00", "09:12:18"),
        ("S3", 9, "preview[513]", "preview[512]"),
        ("S3", 11, "spool[518]", "spool[519]"),
        ("S3", 12, "14 originals", "15 originals"),
        ("S3", 16, "spool[518]", "thumbs[516]"),
        ("S3", 16, "09:13:03", "09:13:04"),
        ("S4", 7, "asorrel", "lroe"),
        ("S4", 8, "09:24:17", "09:24:16"),
        ("S4", 10, "10.53.8.42", "10.53.8.51"),
        ("S4", 14, "same", "different"),
        ("S5", 1, "Inbound", "Outbound"),
        ("S5", 4, "Allow", "Deny"),
        ("S6", 2, "ALLOW", "BLOCK"),
        ("S6", 4, "4740", "4700"),
        ("S6", 5, "UDP", "TCP"),
        ("Cii", 0, "process 518", "process 516"),
        ("Cii", 0, "unauthorized disclosure", "file modification"),
        ("Bii", 0, "4 distinct", "7 distinct"),
        ("Dii", 0, "u+x", "a+x"),
        ("Ei", 0, "port 4700", "port 4740"),
        ("Eiii", 0, "TCP alone", "ALL alone"),
    ],
)
def test_exam_3_rejects_inconsistent_evidence(record, source, row, old, new):
    altered = deepcopy(record)
    if source == "S2":
        listing = block(altered, source, "code")
        listing["text"] = listing["text"].replace(old, new, 1)
    elif source in ("S1", "S5"):
        cells = block(altered, source, "table")["rows"][row - 1]
        cells[:] = [s.replace(old, new) for s in cells]
    else:
        if row:
            target = block(altered, source, "log")["rows"][row - 1]
        else:
            part = next(p for p in altered["parts"] if p["part"] + p["sub"] == source)
            target = part["model_response"][0]
        target["text"] = target["text"].replace(old, new)
    assert altered != record
    with pytest.raises(AssertionError):
        replay(altered)
