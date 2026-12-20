"""Replay Exam 4 from the displayed exhibits. No student command is executed."""

import re
from collections import Counter, defaultdict
from copy import deepcopy
from datetime import datetime
from itertools import product
from pathlib import Path

import pytest
import yaml
from apcy.drafted import blocks_text, inline_text, word_count
from apcy.verify.helpers import permissions


def read(path):
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def exam():
    return read("exams/exam-4/frq.yaml")


def blocks(exam, source, kind):
    exhibit = next(s for s in exam["sources"] if s["id"] == source)
    return [b for b in exhibit["blocks"] if b["type"] == kind]


def part(exam, label):
    return next(p for p in exam["parts"] if p["part"] + p["sub"] == label)


def model(exam, label):
    return blocks_text(part(exam, label)["model_response"])


def cited(exam, label, source):
    return [r["row"] for r in part(exam, label)["evidence_rows"] if r["source"] == source]


def test_exam_4_plan(exam):
    parts = exam["parts"]
    split = Counter(p["part"] for p in parts)
    for plan in (
        read("blueprints/frq-matrix.yaml")["exams"]["exam-4"],
        read("blueprints/exam-4.yaml")["frq"],
    ):
        assert exam["device"] == plan["device"]
        assert [split[k] for k in "ABCDE"] == plan["points_split"] == [3, 4, 2, 2, 3]
        for i, (s, fixed) in enumerate(zip(exam["sources"], plan["sources"], strict=True), 1):
            assert s["kind"] == fixed["kind"] and s["id"] == fixed.get("id", f"S{i}")
        for p, fixed in zip(parts, plan["parts"], strict=True):
            refs = sorted({r["source"] for r in p["evidence_rows"]})
            assert fixed == {k: refs if k == "source_refs" else p[k] for k in fixed}
            assert p["points"] == 1 and [r["points"] for r in p["earn_rules"]] == [1]
            assert p["notes"] and p["model_response"]
            assert min(len(p[k]) for k in ("earn_examples", "no_earn_examples")) >= 2
    sources = [word_count(blocks_text(s["blocks"])) for s in exam["sources"]]
    prompts = sum(word_count(blocks_text(p["prompt"])) for p in parts)
    total = sum(sources) + prompts
    assert 1600 <= total <= 2400
    print(f"3/4/2/2/3. Sources {sources} = {sum(sources)}, prompts {prompts}, total {total}.")


def events(exam, source, date):
    (log,) = blocks(exam, source, "log")
    previous = ""
    for n, row in enumerate(log["rows"], 1):
        month, day, time, host, _, message = row["text"].split(maxsplit=5)
        assert row["n"] == n and (month, day, host) == ("Sep", date, "cairn-kit")
        assert previous <= time
        previous = time
        yield n, time, message


def radio(exam):
    (register,) = blocks(exam, "S2", "table")
    approved = [
        (name, rid) for name, rid, _, status in register["rows"] if status.startswith("Approved")
    ]
    name, mast = approved[0]
    assert name == "Cairnpath-Field" and len({k for k, _ in approved}) == len(approved)
    neighbor = tuple(register["rows"][2][:2])
    scans = defaultdict(dict)
    channels, unknown, visitors = [], {}, []
    for n, time, message in events(exam, "S1", "14"):
        fields = dict(pair.split("=") for pair in message.split())
        ssid, rid = fields["ssid"], fields["radio"]
        if (ssid, rid) == neighbor:
            visitors.append(n)
            continue
        assert ssid == name and rid not in scans[time], "broadcast identity"
        scans[time][rid] = n
        if rid == mast:
            channels.append((n, fields["channel"]))
        else:
            unknown[n] = rid
    assert visitors == [2, 5, 8, 10]
    assert channels == [(1, "1"), (3, "6"), (6, "6"), (9, "6")], "mast channels"
    assert unknown == {4: "02:b3:5e:72:1d:44", 7: "02:b3:5e:72:1d:44"}, "unexpected radio"
    assert list(unknown) == cited(exam, "Ai", "S1")
    assert mast in model(exam, "Ai") and unknown[4] in model(exam, "Ai")
    pairs = {t: list(ids.values()) for t, ids in scans.items() if len(ids) > 1}
    assert pairs == {"13:02:10": [3, 4], "19:02:10": [6, 7]}, "concurrent pairs"
    assert [1, *pairs["13:02:10"], *pairs["19:02:10"]] == cited(exam, "Aii", "S1")
    assert [len(ids) for ids in scans.values()] == [1, 2, 2, 1]  # Endpoint checks miss it.
    print(f"A  {mast} compared with {unknown}. Concurrent pairs {pairs}.")


def incident(exam):
    prompt = blocks_text(part(exam, "Bi")["prompt"])
    assert "how the candidates were selected" in prompt
    assert "when the candidate digests were computed relative to the guessing session" in prompt
    (findings,) = blocks(exam, "S4", "table")
    dates, text = zip(*findings["rows"], strict=True)
    copy, storage, policy, candidates, run, outcomes, log, changes = text
    assert list(dates) == ["Sep 16"] * 3 + ["Sep 18"] * 4 + ["Sep 19"]
    assert "SHA-256" in storage and "No salt was used" in storage
    assert "Every candidate came from a published word list" in candidates, "candidate source"
    assert "outside Cairnpath Survey" in run and "compared it with the copied digests" in run
    assert "during the run" in run and "no use of a precomputed table" in run, "digest timing"
    backup = re.search(r"Sep (\d+) backup", copy)[1]
    count = re.search(r"all (\d+) local", copy)[1]
    day, start, end = re.search(r"Sep (\d+) from ([\d:]+) to ([\d:]+)", run).groups()
    first, last = re.findall(r"Sep (\d+)", log)
    assert int(backup) < int(first) <= 16 < int(day) <= int(last) == 18, "log coverage"
    assert start < end and "no failed sign-ins and no lockouts" in log
    matches, misses = re.findall(r"[Mm]atches for (\w+), (\w+) (?:and|or) (\w+)", outcomes)
    roster = {r[0] for r in blocks(exam, "S3", "table")[1]["rows"]}
    assert len(roster) == int(count) == len(matches + misses)
    assert set(matches + misses) == roster, "account coverage"
    assert set(matches) == {"sarlen", "kfoss", "camptech"}
    assert "full list" in outcomes and "same three matches and no others" in outcomes
    minimum, threshold = map(int, re.findall(r"\d+", policy))
    low, high = map(int, re.search(r"(\d+) to (\d+) letters", outcomes).groups())
    old, new, lock, proposed, age = map(int, re.findall(r"\d+", changes))
    assert "Hash each password with its own fresh random salt" in changes, "salt use"
    assert old == minimum == 6 and minimum <= low <= high < new == 14, "length control"
    assert (lock, proposed, age) == (threshold, 3, 90) and 0 < proposed < threshold
    print(
        f"B  Sep {day} {start}–{end} inside log. {matches} matched, {misses} unmatched. "
        f"{low}–{high} admitted by {minimum}, excluded by {new}."
    )


def custody(exam):
    (listing,) = blocks(exam, "S3", "code")
    index, accounts, notice = blocks(exam, "S3", "table")
    files = {}
    for line, row in zip(listing["text"].splitlines(), index["rows"], strict=True):
        mode, _, owner, group, *_, name = line.split()
        assert name == row[0], "listing index"
        files[name] = (permissions.decode(mode), owner, group)
    purpose, custodian, review, shift = (row[1] for row in notice["rows"])
    key = re.search(r"file (\S+) holds the matching private key", purpose)[1]
    decoded, owner, group = files[key]
    assert group in accounts["columns"][2] and "public key" in purpose
    assert f"({owner}) is the sole key custodian" in custodian and key in custodian
    assert "read and write" in custodian and "permitted operations" in review
    assert "Kenji Foss (kfoss)" in shift and "Sol Arlen will continue" in shift, "handover"
    assert owner in model(exam, "Dii") and key in model(exam, "Dii")
    readers = defaultdict(list)
    for user, _, member in accounts["rows"]:
        if user == owner:
            continue
        via = "group" if member == "Yes" else "others"
        if getattr(decoded, via).read:
            readers[via].append(user)
    assert readers == {"group": ["kfoss", "ealto"], "others": ["phan", "lreed", "camptech"]}, (
        "excess readers"
    )
    assert decoded.mode.octal == "644"
    repair = part(exam, "Cii")
    hook = repair["verification"]
    assert hook["hook"] == "frq.chmod-result" and hook["file"] == key
    assert hook["command"] == model(exam, "Cii") and hook["expect"] == "600"

    def succeeds(command):
        words = command.split()
        return (
            len(words) == 3
            and words[0] == "chmod"
            and words[2] == key
            and permissions.chmod(decoded.mode, words[1]).octal == hook["expect"]
        )

    assert succeeds(hook["command"]), "owner-only mode"
    assert all(succeeds(inline_text(e)) for e in repair["earn_examples"]), "chmod examples"
    assert not any(succeeds(inline_text(e)) for e in repair["no_earn_examples"])
    print(f"C–D  {dict(readers)} lose read access. Only {owner} retains rw on {key} (644 → 600).")


def first_match(rules, packet):
    # The exhibit uses only equality and ALL, with one explicit final deny.
    for number, action, src, dst, direction, port, proto in sorted(rules, key=lambda r: int(r[0])):
        assert direction == "Outbound"
        fields = (src, dst, proto, port)
        if all(k in ("ALL", v) for k, v in zip(fields, packet, strict=True)):
            return number, action
    raise AssertionError("missing terminal rule")


def edited(rules, example):
    """Apply one printed E(ii) example to the rule table."""
    trial = [list(r) for r in rules]
    for number in re.findall(r"Remove rule (\d+)", example):
        trial = [r for r in trial if r[0] != number]
    if found := re.search(
        r"Rule (\d+) should read: Allow, ([\d.]+), ([\d.]+), Outbound, (\w+), (\w+)\.", example
    ):
        number, src, dst, port, proto = found.groups()
        trial = [r for r in trial if r[0] != number]
        trial.append([number, "Allow", src, dst, "Outbound", port, proto])
    if found := re.search(
        r"Rewrite rule (\d+) to allow outbound (\w+) on ALL ports from ([\d.]+) to ([\d.]+)\.",
        example,
    ):
        number, proto, src, dst = found.groups()
        trial = [r for r in trial if r[0] != number]
        trial.append([number, "Allow", src, dst, "Outbound", "ALL", proto])
    if found := re.search(
        r"Add rule (\d+) that allows outbound (\w+) (\d+) from ([\d.]+) to ([\d.]+)\.", example
    ):
        number, proto, port, src, dst = found.groups()
        trial.append([number, "Allow", src, dst, "Outbound", port, proto])
    # An altered rule keeps every printed field the example does not change.
    if found := re.search(r"Change the port in rule (\d+) from (\w+) to (\w+)\.", example):
        number, old, new = found.groups()
        edit = next(r for r in trial if r[0] == number)
        assert edit[5] == old, "example parse"
        edit[5] = new
    assert trial != [list(r) for r in rules], "example parse"
    return trial


def firewall(exam):
    table, services = blocks(exam, "S6", "table")
    rules = table["rows"]
    assert table["columns"] == [
        "Rule",
        "Action",
        "Source",
        "Destination",
        "Direction",
        "Port",
        "Protocol",
    ]
    assert [r[0] for r in rules] == ["110", "120", "130", "190"]
    assert "ascending rule number" in table["caption"]
    assert rules[-1][1:] == ["Deny", "ALL", "ALL", "Outbound", "ALL", "ALL"]
    profile = blocks_text(blocks(exam, "S1", "paragraph"))
    host = re.search(r"cairn-kit \(([\d.]+)\)", profile)[1]
    assert host in blocks_text(blocks(exam, "S6", "paragraph"))
    required = [(host, dst, proto, port) for _, dst, proto, port in services["rows"]]
    dns, clock, upload = required
    assert upload == (host, "203.0.113.146", "TCP", "443"), "upload service"
    assert clock == (host, "10.54.0.1", "UDP", "123"), "time service"
    # E(i) names the rule written for the upload and the one field that departs from it.
    misses = {
        r[0]: [
            name
            for name, want, have in zip(
                ("source", "destination", "protocol", "port"),
                upload,
                (r[2], r[3], r[6], r[5]),
                strict=True,
            )
            if have not in ("ALL", want)
        ]
        for r in rules
        if r[1] == "Allow"
    }
    near = [number for number, fields in misses.items() if len(fields) == 1]
    assert near == ["130"] and misses["130"] == ["port"], "intended rule"
    row_of = {r[0]: n for n, r in enumerate(rules, 1)}
    named = dict(enumerate(services["rows"], services["first_row"]))
    intent = [n for n, row in named.items() if row[0].startswith("Survey upload")]
    assert intent == [7] and tuple(named[7][1:]) == upload[1:], "upload evidence"
    assert cited(exam, "Ei", "S6") == [row_of["130"], *intent], "upload evidence"
    assert "Rule 130 let it through" in model(exam, "Ei") and "port field" in model(exam, "Ei")
    packets, times, verdicts = {}, {}, {}
    for n, time, message in events(exam, "S5", "15"):
        verdict, src, dst, proto, port = re.fullmatch(
            r"\[UFW (ALLOW|BLOCK)\] IN= OUT=wlan0 SRC=(\S+) DST=(\S+) PROTO=(\w+) PORT=(\d+)",
            message,
        ).groups()
        assert src == host
        packets[n] = src, dst, proto, port
        times[n] = datetime.strptime(time, "%H:%M:%S")
        verdicts[n] = {"ALLOW": "Allow", "BLOCK": "Deny"}[verdict]
        assert first_match(rules, packets[n])[1] == verdicts[n], "logged verdict"
    attempts = [n for n, pkt in packets.items() if pkt == upload]
    assert attempts == [2, 4, 5], "upload rows"
    assert [(times[n] - times[2]).total_seconds() for n in attempts] == [0, 60, 180]
    # Exactly one permitted connection falls outside the three authorized services.
    unlisted = [n for n, pkt in packets.items() if verdicts[n] == "Allow" and pkt not in required]
    assert unlisted == cited(exam, "Ei", "S5") == [6], "unlisted allow"
    fallback = packets[6]
    assert fallback[:3] == upload[:3] and fallback[3] != upload[3], "unlisted allow"
    assert (times[6] - times[5]).total_seconds() == 1 and first_match(rules, fallback)[0] == "130"
    # E(iii) asks about the blocked request to the second time server.
    prompt = blocks_text(part(exam, "Eiii")["prompt"])
    query = int(re.search(r"S5 row (\d+)", prompt)[1])
    settings = blocks_text(blocks(exam, "S5", "paragraph"))
    assert "list two time servers, 10.54.0.1 and 10.54.0.2" in settings, "clock settings"
    assert query == 9 and packets[query] == (host, "10.54.0.2", "UDP", "123"), (
        "unlisted time request"
    )
    answered = [n for n, pkt in packets.items() if pkt == clock and verdicts[n] == "Allow"]
    assert answered == [3, 10] and cited(exam, "Eiii", "S5") == [3, query, 10], "time evidence"
    assert cited(exam, "Eiii", "S6") == [row_of["120"], row_of["190"], 6], "time evidence"
    assert first_match(rules, packets[query]) == ("190", "Deny")
    for label, packet, expect in (("Ei", fallback, "allow"), ("Eiii", packets[query], "deny")):
        src, dst, proto, port = packet
        hook = part(exam, label)["verification"]
        assert hook["hook"] == "frq.firewall-verdict" and hook["expect"] == expect
        assert hook["packet"] == f"Outbound {proto} port {port} from {src} to {dst}", "hook packet"

    number, new, old = re.search(
        r"Rule (\d+) keeps .*? Its port becomes (\d+) in place of (\d+)\.", model(exam, "Eii")
    ).groups()
    fixed = deepcopy(rules)
    edit = next(r for r in fixed if r[0] == number)
    assert number == "130" and edit[5] == old == fallback[3] and new == upload[-1], "repair"
    edit[5] = new
    assert first_match(fixed, fallback) == ("190", "Deny")
    # Try every distinct value and a representative outside each field's set.
    axes = [set(values) | {"other"} for values in zip(*required, *packets.values())]
    for axis, column in zip(axes, (2, 3, 6, 5), strict=True):
        axis.update(r[column] for r in rules if r[column] != "ALL")

    def permitted(rows):
        return {p for p in product(*axes) if first_match(rows, p)[1] == "Allow"}

    assert permitted(rules) == {dns, clock, fallback}, "authorized services"
    assert permitted(fixed) == set(required), "authorized services"
    repair = part(exam, "Eii")
    for example in repair["earn_examples"]:
        assert permitted(edited(rules, inline_text(example))) == set(required), "stale permission"
    for example in repair["no_earn_examples"]:
        assert permitted(edited(rules, inline_text(example))) != set(required), "failed repair"
    # Credit follows the permitted set, so an equivalent renumbering of rule 110 or 120 earns.
    kept = [{r[0] for r in edited(rules, inline_text(e))} for e in repair["earn_examples"]]
    assert any(not {"110", "120"} <= numbers for numbers in kept), "equivalent renumbering"
    assert "renumbering" in repair["earn_rules"][0]["text"], "equivalent renumbering"
    before = [first_match(rules, pkt)[0] for pkt in packets.values()]
    after = [first_match(fixed, pkt)[0] for pkt in packets.values()]
    assert before == "110 190 120 190 190 130 190 110 190 120".split()
    assert after == "110 130 120 130 130 190 190 110 190 120".split()
    assert first_match(fixed, packets[query]) == ("190", "Deny")
    print(f"E  First matches {before} → {after}. Only {required} pass. {old} closed.")


def test_exam_4_evidence(exam):
    radio(exam)
    incident(exam)
    custody(exam)
    firewall(exam)


@pytest.mark.parametrize(
    "replay, source, kind, index, before, after, reason",
    [
        (radio, "S1", "log", 6, "19:02:10", "19:02:09", "concurrent pairs"),
        (radio, "S1", "log", 3, "channel=6", "channel=1", "mast channels"),
        (radio, "S2", "table", 1, "0a:01", "1d:44", "mast channels"),
        (incident, "S4", "table", 4, "published", "private", "candidate source"),
        (incident, "S4", "table", 5, "no use", "use", "digest timing"),
        (incident, "S4", "table", 6, "phan", "sarlen", "account coverage"),
        (incident, "S4", "table", 7, "through Sep 18", "through Sep 16", "log coverage"),
        (incident, "S4", "table", 8, "Hash each", "Store each", "salt use"),
        (incident, "S4", "table", 8, "14 characters", "8 characters", "length control"),
        (custody, "S3", "code", 1, "-rw-r--r--", "-rw-r-----", "excess readers"),
        (custody, "S3", "table", 1, "survey.key", "camps.csv", "listing index"),
        (custody, "S3", "table", 6, "Yes", "No", "excess readers"),
        (custody, "S3", "table", 13, "Sol Arlen", "Kenji Foss", "handover"),
        (custody, "Cii", "earn_examples", 1, "go-r", "o-r", "chmod examples"),
        (firewall, "S5", "log", 4, "BLOCK", "ALLOW", "logged verdict"),
        (firewall, "S5", "log", 6, "PORT=4443", "PORT=443", "logged verdict"),
        (firewall, "S5", "log", 10, "ALLOW", "BLOCK", "logged verdict"),
        (firewall, "S5", "paragraph", 1, "10.54.0.1 and 10.54.0.2", "10.54.0.1", "clock settings"),
        (firewall, "S6", "table", 3, "10.54.20.15", "ALL", "authorized services"),
        (firewall, "S6", "table", 3, "203.0.113.146", "203.0.113.147", "intended rule"),
        (firewall, "S6", "table", 7, "443", "4443", "upload service"),
        (firewall, "S6", "table", 7, "Survey upload", "Report upload", "upload evidence"),
        (firewall, "Ei", "verification", 0, "4443", "443", "hook packet"),
        (firewall, "Eii", "model_response", 1, "becomes 443", "becomes 4443", "repair"),
        (
            firewall,
            "Eii",
            "earn_examples",
            2,
            "Remove rule 130",
            "Keep rule 130",
            "stale permission",
        ),
        (firewall, "Eii", "earn_examples", 3, "rule 105", "rule 195", "stale permission"),
        (firewall, "Eii", "earn_examples", 4, "to 443", "to ALL", "stale permission"),
        (firewall, "Eii", "earn_examples", 4, "from 4443", "from 443", "example parse"),
        (firewall, "Eiii", "prompt", 1, "row 9", "row 7", "unlisted time request"),
    ],
)
def test_exam_4_rejects_mutations(exam, replay, source, kind, index, before, after, reason):
    changed = deepcopy(exam)
    if kind == "table":
        table = next(
            b
            for b in blocks(changed, source, kind)
            if 0 <= index - b.get("first_row", 1) < len(b["rows"])
        )
        row = table["rows"][index - table.get("first_row", 1)]
        row[:] = [field.replace(before, after) for field in row]
    elif kind == "earn_examples":
        examples = part(changed, source)[kind]
        examples[index - 1] = inline_text(examples[index - 1]).replace(before, after)
    else:
        if kind == "log":
            target = blocks(changed, source, kind)[0]["rows"][index - 1]
        elif kind == "verification":
            hook = part(changed, source)[kind]
            hook["packet"] = hook["packet"].replace(before, after)
            target = {"text": ""}
        elif kind in ("code", "paragraph"):
            target = blocks(changed, source, kind)[0]
        else:
            target = part(changed, source)[kind][index - 1]
        target["text"] = target["text"].replace(before, after)
    assert changed != exam
    with pytest.raises(AssertionError, match=reason):
        replay(changed)


def test_method_and_comparison_location_are_scored_separately(exam):
    method, location = part(exam, "Bi"), part(exam, "Bii")
    rule = method["earn_rules"][0]["text"]
    assert "word list" in rule and "computed during the run" in rule
    assert not re.search(r"copied|stolen|offline|away from|outside|sign-in", rule, re.I)
    assert "copied digests alone does not establish when" in method["notes"]
    assert "even if the response calls the guessing online" in method["notes"]
    assert "away from cairn-kit" in location["earn_rules"][0]["text"]
    assert "alone scores where the guesses were compared" in location["notes"]


def test_unlisted_allow_diagnosis_does_not_require_port_values(exam):
    diagnosis = part(exam, "Ei")
    rule = diagnosis["earn_rules"][0]["text"]
    assert "rule 130" in rule and "port" in rule and not re.search(r"\b4?443\b", rule)
    assert "The two port numbers are not required" in diagnosis["notes"]
    assert "E(ii) alone scores the corrected value" in diagnosis["notes"]


def test_altered_rule_keeps_its_unstated_fields(exam):
    repair = part(exam, "Eii")
    bare = "Change the port in rule 130 from 4443 to 443."
    assert bare in [inline_text(e) for e in repair["earn_examples"]], "bare port edit"
    order = next(r for r in repair["no_earn_rules"] if r["id"] == "e-ii-order")["text"]
    assert "fields of an added or altered rule" not in order
    assert "omits a field of an added rule" in order
    assert "An altered rule keeps every printed field" in repair["notes"]
    assert "An added rule must give every field" in repair["notes"]
