"""Read both Markdown pages back and independently enumerate the legal answers."""

import re
from datetime import time
from random import Random

import pytest
from apcy.drills import GENERATED, KINDS, pages
from apcy.verify.helpers import firewall, keys, logs, permissions
from markdown_it import MarkdownIt

SEEDS = Random(61).sample(range(2**32), 200)
MODES = [(m.octal, m.symbolic()[1:]) for m in map(permissions.Mode, range(0o1000))]


def conversions(kind, text):
    if kind == "numeric-to-string":
        return [letters for octal, letters in MODES if octal == text]
    if kind == "string-to-numeric":
        return [octal for octal, letters in MODES if letters == text]
    before, name, verb, spec, target = text.split()
    assert name == target == "FILE" and verb == "chmod"
    after = permissions.chmod(before, spec)
    assert after != permissions.decode(before).mode
    return ["-" + letters for octal, letters in MODES if octal == after.octal]


def access(text):
    owner, group, caller, *memberships = re.findall(r"\d+", text)
    mode = permissions.decode(text.split()[1])
    assert len({mode.owner, mode.group, mode.others}) == 3
    answers = []
    for name, triplet in (("owner", mode.owner), ("group", mode.group), ("other", mode.others)):
        if caller == owner:
            applicable = name == "owner"
        elif group in memberships:
            applicable = name == "group"
        else:
            applicable = name == "other"
        if applicable:
            actions = [
                word
                for flag, word in zip(triplet.letters, ("read", "write", "execute"))
                if flag != "-"
            ]
            answers.append(f"{name} — {', '.join(actions) or 'none'}")
    return answers


def network(kind, text):
    packet, columns, *rows = text.splitlines()
    packet = firewall.parse_packet(packet, whole=True)
    rules = firewall.parse_rule_table(columns.split(), [row.split() for row in rows])
    hits = [r for r in rules if r.matches(packet)]
    assert {r.action for r in hits} == {"allow", "deny"}
    assert not firewall.shadowed_rules(rules)
    if kind == "packet-trace":
        assert hits[0] != rules[0]
        return [
            f"rule {r.number} — {r.action}"
            for r in hits
            if not any(earlier.number < r.number for earlier in hits)
        ]
    answers = []
    for index, (a, b) in enumerate(zip(rules, rules[1:])):
        order = rules[:index] + [b, a] + rules[index + 2 :]
        if firewall.evaluate(order, packet).action != hits[0].action:
            answers.append(f"rules {a.number} and {b.number}")
    return answers


def login(text):
    header, *lines = text.splitlines()
    _, start, _, end = header.split()
    rows = logs.parse_rows(lines)
    assert all(row.family == "auth_log" and row.fields["host"] == "desk-01" for row in rows)
    failures = [r for r in rows if r.fields["message"].startswith("Failed ")]
    in_scope = [r for r in failures if start <= str(r.clock) <= end]
    assert len(in_scope) < len(failures)
    assert any(start <= str(r.clock) <= end for r in rows if r not in failures)
    sources = dict.fromkeys(logs.source_address(r) for r in in_scope)
    assert len(sources) == 2 and None not in sources
    counts = {
        ip: logs.count_matching(
            failures,
            logs.parse_pattern(f"source={ip}"),
            (time.fromisoformat(start), time.fromisoformat(end)),
        )
        for ip in sources
    }
    assert len(set(counts.values())) == 2
    summary = ", ".join(f"{ip} = {count}" for ip, count in counts.items())
    busiest = max(counts, key=counts.get)
    records = [r.text.split() for r in in_scope if logs.source_address(r) == busiest]
    slots = {r[-4] for r in records}
    marks = {r[-2] for r in records}
    origins = {r[-1] for r in records}
    assert len(slots) >= 4
    answers = []
    if len(marks) == 1 and origins == {"common"}:
        answers.append(f"{summary} — password spraying")
    if len(marks) == len(records) and origins <= {"leaked", "preset"}:
        answers.append(f"{summary} — credential stuffing")
    return answers


def request(text):
    header, record = text.splitlines()
    size, limit = map(int, re.findall(r"\d+", header))
    row = logs.parse_row(record, "web_log_compact")
    assert row.fields["method"] == "GET"
    path, field = row.fields["path"].split("?")
    assert re.fullmatch(r"/[a-z]+(?:/\[(?:PARENT|TEXT)\])*", path)
    assert re.fullmatch(r"[a-z]+=(?:\[(?:TEXT|SCRIPT-TAG|QUOTE|DB-WORD)\])+", field)
    signals = {
        "SQL injection": "[QUOTE]" in field and "[DB-WORD]" in field,
        "cross-site scripting": "[SCRIPT-TAG]" in field,
        "directory traversal": "[PARENT]" in path,
        "buffer overflow": size > limit,
    }
    return [label for label, present in signals.items() if present]


def exchange(text):
    pairs = []
    for line in text.splitlines():
        sender, arrow, receiver, system = line.split()
        assert sender != receiver and arrow == "->"
        choices = {"shared": keys.KeyRef("shared")}
        for party in (sender, receiver):
            for kind in ("public", "private"):
                choices[f"{party} {kind}"] = keys.KeyRef(kind, party)
        steps = []
        for operation in ("encrypt", "decrypt"):
            if system == "public-key":
                key = keys.asymmetric_key("confidentiality", operation, sender, receiver)
            else:
                assert system == "symmetric"
                key = keys.symmetric_key(operation)
            (label,) = (name for name, candidate in choices.items() if candidate == key)
            steps.append(label)
        pairs.append(" → ".join(steps))
    assert len(set(pairs)) == 2
    return [" / ".join(pairs)]


def keyspace(text):
    a, b = [keys.keyspace(int(length)) for length in re.findall(r"\d+", text)]
    return [
        f"{name}, factor {big // small}"
        for name, big, small in (("A", a, b), ("B", b, a))
        if big > small and big % small == 0
    ]


def candidates(kind, text):
    if kind in ("numeric-to-string", "string-to-numeric", "chmod"):
        return conversions(kind, text)
    if kind in ("packet-trace", "rule-swap"):
        return network(kind, text)
    return {
        "file-access": access,
        "login-window": login,
        "request-class": request,
        "key-exchange": exchange,
        "keyspace": keyspace,
    }[kind](text)


@pytest.mark.parametrize("kind", KINDS)
def test_200_random_seeds_have_unique_printed_answers(kind):
    # 200 seeds × 12 prompts × 10 kinds = 24,000 independently checked responses.
    for seed in SEEDS:
        generated = pages(kind, seed, 12)
        assert generated == pages(kind, seed, 12)
        sheet, key = (data.decode() for data in generated.values())
        prompts = re.findall(r"^\d+\. `([^`]+)`$", sheet, re.M)
        prompts += re.findall(r"^~~~text\n(.*?)\n~~~$", sheet, re.M | re.S)
        answers = re.findall(r"^\d+\. \*\*`([^`]+)`\*\*", key, re.M)
        assert len(set(prompts)) == len(prompts) == len(answers) == 12, (kind, seed)
        for text, answer in zip(prompts, answers, strict=True):
            assert candidates(kind, text) == [answer], (kind, seed, text)


def printed_examples(path):
    for token in MarkdownIt().parse(path.read_text(encoding="utf-8")):
        if token.type == "fence":
            yield token.content.rstrip("\n")
        for child in token.children or []:
            if child.type == "code_inline":
                yield child.content


@pytest.mark.parametrize("kind", KINDS)
def test_committed_answers_in_rendered_markdown(kind):
    prompts = set()
    for sheet in (GENERATED / kind).glob("seed-*-12.md"):
        key = sheet.with_name(f"{sheet.stem}-answers.md")
        pairs = list(zip(printed_examples(sheet), printed_examples(key), strict=True))
        assert len(pairs) == 12
        for text, answer in pairs:
            assert candidates(kind, text) == [answer], (sheet, text)
            prompts.add(text)
    assert len(prompts) == 120
