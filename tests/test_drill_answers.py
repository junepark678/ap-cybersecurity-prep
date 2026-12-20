"""Reconstruct problems and complete responses from the two student-facing Markdown pages."""

import re
from collections import Counter
from ipaddress import ip_address, ip_network
from random import Random

import pytest
from apcy.drills import GENERATED, KINDS, pages
from apcy.verify.helpers import firewall, logs, permissions
from markdown_it import MarkdownIt

SEEDS = Random(61).sample(range(2**32), 200)
MD = MarkdownIt().enable("table")
CLASSES = ("owner", "group", "other")
ACTIONS = ("read", "write", "execute")


def symbolic(octal):
    return "".join(
        flag if int(digit) & mask else "-"
        for digit in octal
        for flag, mask in zip("rwx", (4, 2, 1))
    )


MODES = [(f"{m:03o}", symbolic(f"{m:03o}")) for m in range(512)]


def edit(before, spec):
    if spec.isdigit():
        assert re.fullmatch(r"[0-7]{3}", spec)
        return spec
    rights = [set(symbolic(digit)) - {"-"} for digit in before]
    for clause in spec.split(","):
        who, op, letters = re.fullmatch(r"([ugoa]+)([+=-])([rwx]+)", clause).groups()
        for index, name in enumerate("ugo"):
            if name in who or who == "a":
                if op == "=":
                    rights[index] = set(letters)
                elif op == "+":
                    rights[index].update(letters)
                else:
                    rights[index].difference_update(letters)
    return "".join(str(sum(4 >> "rwx".index(c) for c in bits)) for bits in rights)


def file_answers(kind, text):
    if kind == "numeric-to-string":
        assert len(set(text)) > 1
        return [letters for octal, letters in MODES if octal == text]
    line, _, task = text.partition("\n")
    listing, links, owner, group, size, month, day, clock, file = line.split()
    assert listing.startswith("-") and links == "1" and int(size) > 0
    modes = [octal for octal, letters in MODES if "-" + letters == listing]
    (before,) = modes
    assert len(set(before)) > 1 and permissions.decode(listing).mode.octal == before
    if kind == "string-to-numeric":
        assert not task
        return modes
    if kind == "chmod":
        verb, spec, target = task.split()
        assert verb == "chmod" and file == target
        after = edit(before, spec)
        assert after != before and after == permissions.chmod(listing, spec).octal
        clauses = spec.split(",")
        if len(clauses) > 1:
            for i in range(len(clauses)):
                assert edit(before, ",".join(clauses[:i] + clauses[i + 1 :])) != after
        changed = [name for name, a, b in zip(CLASSES, before, after) if a != b]
        return [f"-{letters} — {', '.join(changed)}" for octal, letters in MODES if octal == after]
    assert kind == "file-access" and len(set(before)) == 3
    triplets = [listing[i : i + 3] for i in (1, 4, 7)]
    if task.startswith("Which"):
        action = re.fullmatch(r"Which classes can (\w+)\?", task)[1]
        index = ACTIONS.index(action)
        classes = [name for name, bits in zip(CLASSES, triplets) if bits[index] != "-"]
        assert 0 < len(classes) < 3
        return [", ".join(classes)]
    _, caller, _, *memberships = task.split()
    index = 0 if owner == caller else 1 if group in memberships else 2
    actions = [word for word, flag in zip(ACTIONS, triplets[index]) if flag != "-"]
    return [f"{CLASSES[index]} — {', '.join(actions) or 'none'}"]


def contains(source, ip):
    if source == "ALL":
        return True
    if " - " in source:
        low, high = map(ip_address, source.split(" - "))
        return low <= ip <= high
    return ip in ip_network(source)


def network(kind, text):
    body, _, task = text.rpartition("\n\n") if kind == "rule-swap" else (text, "", "")
    packet, _, columns, separator, *lines = body.splitlines()
    way, proto, _, port, _, addr = packet.split()
    rows = [[v.strip() for v in line.strip("|").split("|")] for line in lines]
    rules = firewall.parse_rule_table(columns.strip("|").split("|"), rows)
    assert not firewall.shadowed_rules(rules)
    assert len({tuple(row[2:]) for row in rows}) == len(rows)
    matches = {}
    for number, action, direction, protocol, ports, source in rows:
        if direction not in ("ALL", way) or protocol not in ("ALL", proto):
            continue
        if ports != "ALL":
            ends = list(map(int, ports.split("-")))
            if not ends[0] <= int(port) <= ends[-1]:
                continue
        if contains(source, ip_address(addr)):
            matches[number] = action
    order = [row[0] for row in rows]
    first = next(iter(matches))
    assert first != order[0] and set(matches.values()) == {"Allow", "Deny"}
    if kind == "packet-trace":
        return [f"rule {first} — {matches[first]}"]
    assert len(matches) >= 3
    moving, target = re.fullmatch(r"Move rule (\d+) immediately before rule (\d+)\.", task).groups()
    assert order.index(target) < order.index(moving)
    order.remove(moving)
    order.insert(order.index(target), moving)
    winner = next(number for number in order if number in matches)
    assert winner != first
    return [f"before: rule {first} — {matches[first]} / after: rule {winner} — {matches[winner]}"]


def login(text):
    header, first, second, *lines = text.splitlines()
    _, start, _, end = header.split()
    notes = dict(line.removeprefix("Context for ").split(" — ") for line in (first, second))
    rows = logs.parse_rows(lines)
    assert all(row.family == "auth_log" and row.fields["host"] == "desk-01" for row in rows)
    assert all(line.startswith(f"{i} - ") for i, line in enumerate(lines, 1))
    records = [line.split()[2:] for line in lines]
    failures = [r for r in records if r[5] == "Failed"]
    selected = [r for r in failures if start <= r[2] <= end]
    assert len(selected) < len(failures)
    assert any(start <= r[2] <= end and r[5] == "Accepted" for r in records)
    assert selected[0][2] == start and selected[-1][2] == end
    counts = Counter(r[-1] for r in selected)
    assert len(counts) == 2 and counts.keys() == notes.keys() and len(set(counts.values())) == 2
    summary = ", ".join(f"{ip} = {count}" for ip, count in counts.items())
    busiest = max(counts, key=counts.get)
    patterns = {}
    for source, context in notes.items():
        burst = [r for r in selected if r[-1] == source]
        assert len(burst) >= 4 and int(burst[-1][2][-2:]) - int(burst[0][2][-2:]) <= 30
        users = {r[8] for r in burst}
        signals = {
            "online guessing": len(users) == 1 and context == "no further evidence",
            "insufficient evidence": len(users) >= 4 and context == "no further evidence",
            "password spraying": len(users) >= 4 and context == "one common password",
            "credential stuffing": len(users) >= 4
            and context in ("distinct stolen pairs", "distinct factory pairs"),
        }
        (patterns[source],) = [name for name, present in signals.items() if present]
    assert len(set(patterns.values())) == 2
    return [f"{summary} — {busiest} — {patterns[busiest]}"]


def request(text):
    line, fields, blank, task = text.splitlines()
    assert not blank
    row = logs.parse_row(line, "web_log_compact")
    path = row.fields["path"]
    assert re.fullmatch(r"/[a-z]+(?:(?:/\.\.)+/\[omitted\])?", path)
    field, values, raw = re.fullmatch(
        r"field=(\w+) value=\[([^\]]+)\] request_bytes=(\d+)", fields
    ).groups()
    tokens = set(values.split(", "))
    size = int(raw)
    assert size < 2000 or size >= 8000
    assert all(re.fullmatch(r"""[a-z]+|['"]|OR|WHERE|IN|FROM|<script>""", t) for t in tokens)
    sql = tokens & {"'", '"'} and tokens & {"OR", "WHERE", "IN", "FROM"}
    script = "<script>" in tokens
    traversal = row.fields["method"] == "GET" and "../" in path
    assert sum(map(bool, (sql, script, traversal, size >= 8000))) <= 1
    if task.startswith("Is the original request"):
        assert task == (
            "Is the original request below, at or above the oversized cutoff? "
            "Give the difference in bytes."
        )
        assert not (sql or script or traversal)
        if size == 8000:
            return ["0 bytes — at the cutoff"]
        relation = "above" if size > 8000 else "below"
        return [f"{abs(8000 - size):,} bytes — {relation} the cutoff"]
    prompt = re.fullmatch(r"Name the field and cite the clue that supports suspected (.+)\.", task)
    answers = {
        "SQL injection": (sql, f"{field} value — quote and database keyword"),
        "cross-site scripting": (script, f"{field} value — script tag"),
        "directory traversal": (traversal, "request path — parent step in a GET request"),
    }
    present, answer = answers[prompt[1]]
    assert present
    return [answer]


def exchange(text):
    pairs = []
    previous = None
    for line in text.splitlines():
        sender, arrow, receiver, system = line.split()
        assert sender != receiver and arrow == "->" and (previous is None or previous == sender)
        previous = receiver
        if system == "public-key":
            pairs.append(f"{receiver} public → {receiver} private")
        else:
            assert system == "symmetric"
            pairs.append("shared → shared")
    assert len(set(pairs)) == len(pairs) == 2
    return [" / ".join(pairs)]


def keyspace(text):
    numbers = list(map(int, re.findall(r"\d+", text)))
    if text.startswith("Compare "):
        a, b = (1 << length for length in numbers)
        return [
            f"{name}, factor {big // small}"
            for name, big, small in (("A", a, b), ("B", b, a))
            if big > small and big % small == 0
        ]
    if text.startswith("Extend "):
        start, factor = numbers
        return [f"+{d} → {start + d} bits" for d in range(1, 17) if 2**d == factor]
    (bits,) = numbers
    assert text in (f"Count keys for {bits} bits", f"Average guesses for {bits} bits")
    exponent = bits - 1 if text.startswith("Average") else bits
    return [f"2^{exponent}"]


def candidates(kind, text):
    if kind in ("numeric-to-string", "string-to-numeric", "chmod", "file-access"):
        return file_answers(kind, text)
    if kind in ("packet-trace", "rule-swap"):
        return network(kind, text)
    return {
        "login-window": login,
        "request-class": request,
        "key-exchange": exchange,
        "keyspace": keyspace,
    }[kind](text)


def rendered(markdown):
    """Read only material a student sees, including cells parsed as a Markdown table."""
    parts = []
    table = None
    cells = None
    for token in MD.parse(markdown):
        if token.type == "heading_open" and token.tag == "h2":
            if table:
                parts.append("\n".join(table))
            table = []
        if token.type == "tr_open":
            cells = []
        if token.type == "tr_close":
            assert len(cells) == 6
            table.append("| " + " | ".join(cells) + " |")
            cells = None
            if len(table) == 3:
                table.append("| --- | --- | --- | --- | --- | --- |")
        if token.type == "fence":
            parts.append(token.content.rstrip("\n"))
        if token.type == "inline" and table is not None:
            if token.content.startswith(("Inbound ", "Outbound ")):
                table.extend([token.content, ""])
            elif token.content.startswith("Move rule "):
                table.extend(["", token.content])
            elif cells is not None:
                cells.append(token.content)
        for child in token.children or []:
            if child.type == "code_inline":
                parts.append(child.content)
    if table:
        parts.append("\n".join(table))
    return parts


def check_pair(kind, sheet, key):
    prompts = rendered(sheet)
    answers = rendered(key)
    assert len(prompts) == len(answers) == 12
    assert re.findall(r"^(?:## Problem |(?=\d+\. ))(\d+)", sheet, re.M) == [
        str(n) for n in range(1, 13)
    ]
    entries = re.findall(r"^\d+\. .+$", key, re.M)
    assert len(entries) == len(answers)
    identities = set()
    for i, (text, answer) in enumerate(zip(prompts, answers, strict=True), 1):
        assert candidates(kind, text) == [answer], (kind, text, answer)
        solution = KINDS[kind].solve(text)
        assert solution.answer == answer
        assert entries[i - 1] == f"{i}. **`{answer}`** · {solution.reason}"
        identities.add(solution.identity or text)
    assert len(identities) == 12
    return identities


@pytest.mark.parametrize("suffix", [" (513)", ".09091"])
def test_matching_numeric_prefix_cannot_validate_a_printed_answer(suffix):
    sheet, key = (page.decode() for page in pages("keyspace", 1, 12).values())
    original = rendered(key)[0]
    altered = key.replace(f"`{original}`", f"`{original}{suffix}`", 1)
    with pytest.raises(AssertionError):
        check_pair("keyspace", sheet, altered)


@pytest.mark.parametrize("kind", KINDS)
def test_200_random_seeds_have_unique_printed_answers(kind):
    # 200 seeds × 12 prompts × 10 kinds = 24,000 independently checked responses.
    for seed in SEEDS:
        generated = pages(kind, seed, 12)
        assert generated == pages(kind, seed, 12)
        check_pair(kind, *(data.decode() for data in generated.values()))


@pytest.mark.parametrize("kind", KINDS)
def test_committed_answers_in_rendered_markdown(kind):
    prompts = set()
    for sheet in (GENERATED / kind).glob("seed-*-12.md"):
        key = sheet.with_name(f"{sheet.stem}-answers.md")
        prompts.update(check_pair(kind, sheet.read_text(), key.read_text()))
    assert len(prompts) == 120
