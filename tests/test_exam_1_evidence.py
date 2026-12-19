"""Replay the printed Exam 1 evidence and verify the scoring assumptions offline.

The production FRQ hooks cover the mode and firewall verdicts. These tests also check
attribution, chronology, rule changes and monitoring costs without running any commands
from the exam record.
"""

import re
from collections import Counter
from copy import deepcopy
from datetime import datetime, timedelta
from itertools import pairwise, product
from pathlib import Path

import yaml
from apcy.drafted import blocks_text, inline_text, word_count


def check(ok, what):
    if not ok:
        raise ValueError(what)


def read(path):
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))


def groups(pattern, text):
    match = re.search(pattern, text)
    check(match, f"Expected {pattern!r} in {text!r}")
    return match.groups()


def block(record, source, kind):
    return next(
        b for s in record["sources"] if s["id"] == source for b in s["blocks"] if b["type"] == kind
    )


def events(record, source):
    result = {}
    for row in block(record, source, "log")["rows"]:
        day, number, at, host, process, msg = row["text"].split(maxsplit=5)
        check((day, number, host) == ("May", "14", "press-elm"), f"{source} host/date")
        check(row["n"] == len(result) + 1, f"{source} numbering")
        result[row["n"]] = datetime.strptime(at, "%H:%M:%S"), process[:-1], msg
    return result


def plan_check(record):
    plans = [
        read("blueprints/frq-matrix.yaml")["exams"]["exam-1"],
        read("blueprints/exam-1.yaml")["frq"],
    ]
    parts = record["parts"]
    split = Counter(p["part"] for p in parts)
    for plan in plans:
        check(record["device"] == plan["device"], "device")
        check([split[k] for k in "ABCDE"] == plan["points_split"] == [2, 2, 3, 3, 4], "split")
        for i, (s, fixed) in enumerate(zip(record["sources"], plan["sources"], strict=True), 1):
            check(s["kind"] == fixed["kind"] and s["id"] == fixed.get("id", f"S{i}"), "source")
        for p, fixed in zip(parts, plan["parts"], strict=True):
            refs = sorted({row["source"] for row in p["evidence_rows"]})
            projected = {k: refs if k == "source_refs" else p[k] for k in fixed}
            check(fixed == projected, f"plan differs for {p['part']}({p['sub']})")
            check(p["points"] == 1 and [r["points"] for r in p["earn_rules"]] == [1], "points")
            check(p["notes"] and p["verification"] and p["model_response"], "missing guidance")
            check(min(len(p[k]) for k in ("earn_examples", "no_earn_examples")) >= 2, "examples")
    sc = [word_count(blocks_text(s["blocks"])) for s in record["sources"]]
    pc = [word_count(blocks_text(p["prompt"])) for p in parts]
    count = sum(sc) + sum(pc)
    check(1600 <= count <= 2400, "reading target")
    print(
        f"Both plans match. 14 one-point rows, 2/2/3/3/4. "
        f"Words {sc} = {sum(sc)} + {sum(pc)} = {count}"
    )


def replay(record, say=print):
    parts = {p["part"] + p["sub"]: p for p in record["parts"]}
    policy = {n: r[1] for n, r in enumerate(block(record, "S2", "table")["rows"], 1)}
    auth, traffic, spool = (events(record, s) for s in ("S1", "S4", "S6"))
    printer, desk, service = groups(
        r"printer \(([\d.]+)\) and the dispatch desk \(([\d.]+)\).*TCP port (\d+)", policy[6]
    )
    (host,) = groups(r"press-elm \(([\d.]+)\)", blocks_text(record["sources"][0]["blocks"]))
    check(
        (host, printer, desk, service) == ("10.51.6.10", "10.51.6.17", "10.51.6.52", "631"),
        "S1/S2 roles",
    )
    # Bind the investigation to an actual run, excluding an isolated failure by a different user.
    list_id, account = groups(
        r"program submitted entries from the (\w+) list to the service for (\w+),",
        policy[2],
    )
    check((list_id, account) == ("second", "ipike"), "S2 attribution")
    (pid,) = groups(r"release\[(\d+)\]", blocks_text(parts["Aii"]["model_response"]))
    check(pid == "864", "A(ii) process in the scoring examples")
    check(
        not re.search(rf"\b{pid}\b", blocks_text(record["sources"][1]["blocks"])),
        "S2 supplies the process number requested from S1",
    )
    check(
        "family names and anniversaries specific to Inez Pike" in policy[1]
        and "held by Inez Pike" in policy[2],
        "S2 provenance",
    )
    failures, starts, accepted = [], {}, []
    for row, (when, process, message) in auth.items():
        if " password for " not in message:
            continue
        action, user, source = groups(
            r"^(Failed|Accepted) password for (\w+) from ([\d.]+)$", message
        )
        starts.setdefault(process, (when, source))
        check(source == desk, f"S1.{row} wrong source")
        if action == "Accepted":
            accepted.append(user)
        if user == account:
            check(process == f"release[{pid}]" and action == "Failed", f"S1.{row} run")
            failures.append((row, when))
        else:
            check(process != f"release[{pid}]", "account mismatch")
    check(accepted == ["printlead", "famari", "hdaro"], "other sessions")
    check([r for r, _ in failures] == [6, 7, 8, 9, 10], "S1 citations")
    times = [t for _, t in failures]
    gaps = [int((y - x).total_seconds()) for x, y in pairwise(times)]
    check(gaps == [2] * 4 and str(times[0].time()) == "06:40:01", "S1 timing")
    say(
        f"A  {account} / release[{pid}] / {desk} / {list_id} list. "
        f"{len(times)} failures, gaps {gaps} s."
    )
    minutes, ordinal, seconds = groups(
        r"for (\d+) minutes immediately after its (\w+) failed password check within (\d+) seconds",
        policy[4],
    )
    check(ordinal == "fourth" and int(seconds) == 60, "S2 lock trigger")

    def lock(threshold):
        at = next(
            t
            for t in times
            if sum(0 <= (t - u).total_seconds() < int(seconds) for u in times) >= threshold
        )
        until = at + timedelta(minutes=int(minutes))
        return at, until, [i for i, t in enumerate(times, 1) if at < t < until]

    start, end, blocked = lock(4)
    check((str(start.time()), str(end.time()), blocked) == ("06:40:07", "06:45:07", [5]), "lock")
    check(lock(3)[2] == [4, 5] and times[1] < times[0] + timedelta(seconds=10), "B alternatives")
    say(
        f"B  Proposed lock {start.time()} to {end.time()}, blocks #5. "
        "Three misses block #4. A ten-second wait delays #2."
    )

    # Modes appear once, in the terminal block. Enforce the table-to-line mapping.
    lines = block(record, "S5", "code")["text"].splitlines()
    files = {}
    for i, (row, line) in enumerate(
        zip(block(record, "S5", "table")["rows"], lines, strict=True), 1
    ):
        mode, _, owner, group, _, _, _, modified, filename = line.split()
        check(row[0] == filename and (owner, group) == ("spoolsrv", "elmops"), f"S5.{i} mapping")
        check(re.fullmatch(r"-(?:[r-][w-][x-]){3}", mode), "file mode")
        files[filename] = int("".join("0" if c == "-" else "1" for c in mode[1:]), 2)
        if "Order in which" in row[1]:
            check(
                spool[1][0].strftime("%H:%M") == modified and filename in spool[1][2], "order save"
            )
            check(i == 2 and filename == "release.csv", "queue location")
    check(files == {"fares.txt": 0o664, "release.csv": 0o666, "shifts.log": 0o640}, "S5 modes")
    exposed = [name for name, mode in files.items() if mode & 0o002]
    check(exposed == ["release.csv"], "unique public write")
    cmd, spec, name = blocks_text(parts["Ciii"]["model_response"]).split()
    check((cmd, spec, name) == ("chmod", "o-w", exposed[0]), "command target")
    result = files[name] & ~0o002
    check(result == 0o664 and result == int(parts["Ciii"]["verification"]["expect"], 8), "mode")
    say(
        f"C  Only {name} has others-write. {files[name]:o} -> {result:o} "
        "preserves owner/group and public read."
    )

    table = block(record, "S3", "table")
    rules = [dict(zip(table["columns"], r, strict=True)) for r in table["rows"]]
    check([r["Rule"] for r in rules] == ["10", "20", "30", "40"], "S3 order")
    check(all(r["Destination"] == host and r["Direction"] == "Inbound" for r in rules), "S3 scope")

    def matches(rows, src, proto, port):
        query = {"Source": src, "Protocol": proto, "Port": port}
        return [
            (r["Rule"], r["Action"])
            for r in rows
            if all(r[k] in ("ALL", v) for k, v in query.items())
        ]

    packets, original, connections = {}, {}, []
    for row, (when, _, msg) in traffic.items():
        verdict, src, dst, proto, port = groups(
            r"\[UFW (ALLOW|BLOCK)\].* SRC=([\d.]+) DST=([\d.]+) PROTO=(\w+) PORT=(\d+)$", msg
        )
        check(dst == host, "S4 destination")
        packets[row] = src, proto, port
        hits = matches(rules, *packets[row])
        check(
            hits and hits[0][1] == {"ALLOW": "Allow", "BLOCK": "Deny"}[verdict], f"S4.{row} verdict"
        )
        original[row] = hits[0]
        if (src, proto, port, verdict) == (desk, "TCP", service, "ALLOW"):
            connections.append((when, src))
    for (when, source), (first, addr) in zip(connections, starts.values(), strict=True):
        check(source == addr and 0 < (first - when).total_seconds() <= 4, "S4 desk session timing")
    (query_time,) = groups(r"(\d\d:\d\d:\d\d)", blocks_text(parts["Di"]["prompt"]))
    targets = [n for n, (t, _, _) in traffic.items() if str(t.time()) == query_time]
    check(targets == [4] and packets[4][0] == "10.51.6.49", "D(i) request")
    check(
        matches(rules, *packets[4]) == [("20", "Allow"), ("30", "Deny"), ("40", "Deny")],
        "D(i) shadow",
    )
    say(
        "D(i)  S4 first matches "
        + ", ".join(f"{r} {v}" for r, v in original.values())
        + ". Row 4 matches 20/30/40 in order."
    )

    # Replay the author's repair. Exact equality and ALL are the only predicates.
    # Each named value and one catch-all represent every possible input for each field.
    (refused,) = groups(r"Refuse ([\d.]+) on that service", policy[6])
    check("open to every source" in policy[6], "S2 open service")
    moved, above = groups(
        r"Move Rule (\d+) above Rule (\d+) and keep the other rules in their order\.",
        blocks_text(parts["Dii"]["model_response"]),
    )
    fixed = deepcopy(rules)
    rule = next(r for r in fixed if r["Rule"] == moved)
    check(
        (rule["Action"], rule["Source"], rule["Port"]) == ("Deny", refused, service), "D(ii) rule"
    )
    fixed.remove(rule)
    fixed.insert(next(i for i, r in enumerate(fixed) if r["Rule"] == above), rule)
    axes = []
    for col, known in [
        ("Source", {printer, desk, refused}),
        ("Protocol", {"TCP", "UDP"}),
        ("Port", {service}),
    ]:
        axes.append(known | {r[col] for r in fixed if r[col] != "ALL"} | {"other"})
    allowed, sources = set(), axes[0]
    for packet in product(*axes):
        hits = matches(fixed, *packet)
        check(hits, "no terminal rule")
        if hits[0][1] == "Allow":
            allowed.add(packet)
    check(allowed == {(s, "TCP", service) for s in sources - {refused}}, "D(ii) coverage")
    changed = [i for i, pkt in packets.items() if matches(fixed, *pkt)[0][1] != original[i][1]]
    check(changed == [4] and matches(fixed, *packets[4])[0] == (moved, "Deny"), "D(ii) replay")
    say(f"D(ii)  All but {refused} pass on TCP {service}. Changed verdicts in S4 {changed}.")
    # Start afresh from S3. The existing D(iii) hook covers only the original TCP decision.
    after, port = groups(
        r"immediately after Rule (\d+) denying inbound traffic to port (\d+) "
        r"from every source on every protocol",
        blocks_text(parts["Diii"]["prompt"]),
    )
    trial = deepcopy(rules)
    index = next(i for i, r in enumerate(trial) if r["Rule"] == after)
    trial.insert(
        index + 1,
        dict(
            Rule="new",
            Action="Deny",
            Direction="Inbound",
            Source="ALL",
            Destination=host,
            Protocol="ALL",
            Port=port,
        ),
    )
    observed = {
        i: (original[i], matches(trial, *pkt)[0]) for i, pkt in packets.items() if pkt[0] == printer
    }
    check(
        observed == {7: (("40", "Deny"), ("new", "Deny")), 8: (("10", "Allow"), ("10", "Allow"))},
        "D(iii) test result",
    )
    check(
        packets[7][1:] == ("UDP", service) and packets[8][1:] == ("TCP", service), "printer packets"
    )
    say(f"D(iii)  Printer before/after {observed}.")

    (waiting,) = groups(r"All (\d+) approved ticket jobs readable", spool[3][2])
    changes = [
        (i, t, int(groups(r"(\d+) (?:waiting )?ticket files", msg)[0]))
        for i, (t, proc, msg) in spool.items()
        if "encrypt" in msg.lower()
    ]
    notices = [(i, t) for i, (t, _, msg) in spool.items() if "payment for the key" in msg]
    check(
        [(i, str(t.time()), n) for i, t, n in changes]
        == [(5, "06:43:10", 24), (7, "06:43:18", 36)],
        "S6 losses",
    )
    check(sum(n for _, _, n in changes) == int(waiting) == 60, "S6 total")
    (_, t1, _), (_, t2, _) = changes
    check(
        notices == [(8, t2 + timedelta(seconds=3))] and t2 - t1 == timedelta(seconds=8),
        "notice time",
    )
    check(
        "Approved revision to fares.txt" in spool[4][2] and "on hold" in spool[10][2], "S6 context"
    )
    check("seal.bin" in spool[9][2] and "Quarantine pending" in spool[9][2], "scanner")
    say(f"E(i–ii,iv)  24 + 36 = {waiting}, reports 8 s apart, notice +3 s. S6.9 seal.bin pending.")
    limit, local, managed = map(int, re.findall(r"(\d+) hours", policy[9]))
    check(
        (limit, local, managed) == (3, 2, 6) and local <= limit < min(local * 2, managed),
        "weekly costs",
    )
    check(
        policy[7].startswith("Restricted.")
        and policy[8].startswith("Public.")
        and "protected copy saved at approval" in policy[10],
        "monitoring inputs",
    )
    say(
        f"E(iii)  Local {local} <= {limit} hours. "
        f"Two checks {2 * local} and managed {managed} exceed capacity."
    )


def self_test(record):
    def corrupted(source, kind, i, before, after):
        changed = deepcopy(record)
        target = block(changed, source, kind)
        if kind == "table":
            row = target["rows"][i - 1]
            row[:] = [field.replace(before, after) for field in row]
        elif kind == "log":
            row = target["rows"][i - 1]
            row["text"] = row["text"].replace(before, after)
        else:
            target["text"] = target["text"].replace(before, after)
        check(changed != record, "mutation missed")
        return changed

    cases = [
        ("S1", "log", 7, "06:40:03", "06:40:04"),
        ("S1", "log", 7, "release[864]", "release[839]"),
        ("S2", "table", 2, "sign-in log", "sign-in log for process 864"),
        ("S2", "table", 1, "Inez Pike", "Finn Amari"),
        ("S2", "table", 2, "submitted", "never submitted"),
        ("S2", "table", 2, "second", "first"),
        ("S2", "table", 4, "5 minutes", "2 minutes"),
        ("S3", "table", 2, "Allow", "Deny"),
        ("S4", "log", 5, "BLOCK", "ALLOW"),
        ("S5", "code", 2, "-rw-rw-rw-", "-rw-rw-r--"),
        ("S6", "log", 7, "36", "35"),
        ("S6", "log", 8, "06:43:21", "06:43:22"),
        ("S2", "table", 9, "3 hours", "7 hours"),
        ("S2", "table", 6, "Refuse 10.51.6.49", "Refuse 10.51.6.48"),
    ]
    bad = [corrupted(*args) for args in cases]
    for part, key, before, after in (
        ("ii", "model_response", "Move Rule 30 above Rule 20", "Move Rule 40 above Rule 20"),
        ("iii", "prompt", "after Rule 10", "after Rule 40"),
    ):
        changed = deepcopy(record)
        p = next(p for p in changed["parts"] if p["part"] == "D" and p["sub"] == part)
        p[key][0]["text"] = p[key][0]["text"].replace(before, after)
        check(changed != record, "mutation missed")
        bad.append(changed)
    for i, example in enumerate(bad):
        try:
            replay(example, lambda _: None)
        except ValueError:
            continue
        raise AssertionError(f"Undetected change {i + 1}")
    print(f"Rejected {len(bad)}/{len(bad)} in-memory changes.")


def test_exam_1_evidence():
    record = read("exams/exam-1/frq.yaml")
    plan_check(record)
    replay(record)


def test_exam_1_a_separates_online_testing_from_list_contents():
    testing, tailoring = read("exams/exam-1/frq.yaml")["parts"][:2]
    assert testing["lo"] == ["4.4.D"]
    assert tailoring["lo"] == ["1.2.B", "4.4.D"]
    for part, findings in ((testing, [2]), (tailoring, [1, 2])):
        rows = part["evidence_rows"]
        assert [r["row"] for r in rows if r["source"] == "S1"] == [6, 7, 8, 9, 10]
        assert [r["row"] for r in rows if r["source"] == "S2"] == findings
        examples = [inline_text(e) for k in ("earn_examples", "no_earn_examples") for e in part[k]]
        assert len(examples) == len(set(examples)) == 4

    # Notes may mention the other point's error when explaining independent credit.
    def requirements(part):
        return " ".join(
            [
                blocks_text(part["prompt"]),
                blocks_text(part["model_response"]),
                *(r["text"] for k in ("earn_rules", "no_earn_rules") for r in part[k]),
                *(inline_text(e) for e in part["earn_examples"]),
            ]
        ).lower()

    method = testing["earn_rules"][0]["text"].lower()
    assert "online" in method and "list entries" in method
    assert not re.search(
        r"tailor|personal|second list|family names|anniversar|account holder", requirements(testing)
    )
    link = tailoring["earn_rules"][0]["text"].lower()
    assert "second list" in link and "personal information" in link
    assert not re.search(r"\b(online|offline)\b", requirements(tailoring))
    assert any("offline" in inline_text(e) for e in testing["no_earn_examples"])
    assert any("first list" in inline_text(e) for e in tailoring["no_earn_examples"])


def test_exam_1_rejects_inconsistent_evidence():
    self_test(read("exams/exam-1/frq.yaml"))
