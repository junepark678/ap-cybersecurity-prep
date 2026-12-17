"""The A6.6 quick references: printed tables, traces and examples checked against the helpers."""

from __future__ import annotations

import re
import shlex
import shutil
from dataclasses import dataclass
from pathlib import Path

import pytest
import yaml
from apcy.content_lint import check_registry, safety
from apcy.study import framework_ids, parse_guide, run_examples, validate_guide
from apcy.verify.helpers.firewall import (
    evaluate,
    parse_packet,
    parse_rule_table,
    shadowed_rules,
)
from apcy.verify.helpers.permissions import Mode, chmod, decode

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "study/reference"
PERMISSIONS = REFERENCE / "permissions.md"
FIREWALL = REFERENCE / "firewall-tables.md"
FILES = (PERMISSIONS, FIREWALL)
NOT_REQUIRED = "Not required for this course"
MAX_WORDS = 1800


@dataclass
class Table:
    line: int
    header: list[str]
    rows: list[list[str]]


def _cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def tables(text: str) -> list[Table]:
    """Pipe tables in printed order, with the line each one starts on."""
    found: list[Table] = []
    lines = text.splitlines()
    index = 0
    while index < len(lines):
        if not lines[index].startswith("|"):
            index += 1
            continue
        start = index
        block = []
        while index < len(lines) and lines[index].startswith("|"):
            block.append(lines[index])
            index += 1
        assert re.fullmatch(r"\|(?:\s*:?-+:?\s*\|)+", block[1]), f"table at line {start + 1}"
        found.append(Table(start, _cells(block[0]), [_cells(row) for row in block[2:]]))
    return found


def sections(text: str) -> list[tuple[int, int, str, str]]:
    """(heading line, heading level, heading text, body up to the next heading)."""
    lines = text.splitlines()
    marks = [
        (number, len(match[1]), match[2])
        for number, line in enumerate(lines)
        if (match := re.match(r"(#{1,6}) (.*)", line))
    ]
    result = []
    for position, (number, level, heading) in enumerate(marks):
        end = marks[position + 1][0] if position + 1 < len(marks) else len(lines)
        result.append((number, level, heading, "\n".join(lines[number + 1 : end])))
    return result


def _body(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    return re.sub(r"\A---\n.*?\n---\n", "", text, count=1, flags=re.S)


@pytest.mark.parametrize("path", FILES, ids=lambda path: path.name)
def test_reference_passes_study_lint(path):
    los, eks = framework_ids(ROOT)
    assert validate_guide(path, los, eks) == []
    tags = set(parse_guide(path).tag_ids)
    assert tags and tags <= los | eks


@pytest.mark.parametrize("path", FILES, ids=lambda path: path.name)
def test_reference_fits_four_pages_by_word_count(path):
    words = [token for token in _body(path).split() if re.search(r"[A-Za-z0-9]", token)]
    assert len(words) < MAX_WORDS


def _not_taught_terms() -> list[str]:
    terms: list[str] = []
    for unit in sorted((ROOT / "specs/framework").glob("unit-*.yaml")):
        terms.extend(yaml.safe_load(unit.read_text(encoding="utf-8")).get("not_taught") or [])
    assert terms
    return terms


@pytest.mark.parametrize("path", FILES, ids=lambda path: path.name)
def test_not_taught_terms_only_in_labelled_list(path):
    text = path.read_text(encoding="utf-8")
    outside = []
    for _, _, heading, body in sections(text):
        if not heading.startswith(f"{NOT_REQUIRED} "):
            outside.append(heading)
            outside.append(body)
    front = re.match(r"\A---\n(.*?)\n---\n", text, re.S)
    outside.append(front.group(1) if front else "")
    prose = "\n".join(outside)
    for term in _not_taught_terms():
        pattern = r"(?<![\w-])" + r"[\s-]+".join(map(re.escape, term.split())) + r"(?![\w-])"
        assert not re.search(pattern, prose, re.I), f"{path.name}: {term!r} outside {NOT_REQUIRED}"
    assert any(heading.startswith(NOT_REQUIRED) for _, _, heading, _ in sections(text))


def test_reference_passes_registry_and_safety_gates(tmp_path):
    shutil.copytree(ROOT / "registry", tmp_path / "registry")
    shutil.copytree(ROOT / "schemas", tmp_path / "schemas")
    guides = tmp_path / "study/guides/reference"
    guides.mkdir(parents=True)
    for path in FILES:
        shutil.copy(path, guides / path.name)
    assert check_registry(tmp_path) == 0
    assert safety(tmp_path) == 0


# Permissions


def test_conversion_table_matches_permissions_helper():
    table = next(
        t for t in tables(PERMISSIONS.read_text()) if t.header[:3] == ["Digit", "Letters", "Sum"]
    )
    assert [int(row[0]) for row in table.rows] == list(range(8))
    for digit_text, letters, total, _grants in table.rows:
        digit = int(digit_text)
        letters = letters.strip("`")
        triplet = Mode(digit).others
        assert triplet.letters == letters
        assert triplet.digit == digit
        assert sum(int(part) for part in total.split("+")) == digit
        assert decode(letters * 3).mode.octal == digit_text * 3
        expected = [value for value, letter in zip((4, 2, 1), "rwx") if letter in letters]
        assert sorted(int(part) for part in total.split("+")) == sorted(expected or [0])


def test_letters_to_digits_table_matches_permissions_helper():
    table = next(
        t
        for t in tables(PERMISSIONS.read_text())
        if t.header == ["Group", "Letters", "Sum", "Digit"]
    )
    letters = "".join(row[1].strip("`") for row in table.rows)
    digits = "".join(row[3] for row in table.rows)
    assert decode(letters).mode.octal == digits
    for row in table.rows:
        assert sum(int(part) for part in row[2].split("+")) == int(row[3])


def test_ten_chmod_examples_run_and_match():
    pairs = parse_guide(PERMISSIONS).pairs
    assert len(pairs) == 10
    assert all("chmod" in block.content for block, _ in pairs)
    assert run_examples(PERMISSIONS) == []


def test_chmod_examples_agree_with_permissions_helper():
    numeric = symbolic = 0
    for block, expected in parse_guide(PERMISSIONS).pairs:
        modes: dict[str, Mode] = {}
        printed: list[str] = []
        changes = []
        for line in block.content.splitlines():
            argv = shlex.split(line)
            if argv[0] == "touch":
                modes[argv[1]] = Mode(0o644)
            elif argv[0] == "chmod":
                modes[argv[2]] = chmod(modes[argv[2]], argv[1])
                changes.append(argv[1])
            elif argv[0] == "stat":
                mode = modes[argv[3]]
                printed.append(mode.symbolic() if argv[2] == "%A" else mode.octal)
        assert printed == expected.content.splitlines()
        assert printed[0] != printed[1], "each example shows a before and an after"
        if changes[-1].isdigit():
            numeric += 1
        else:
            symbolic += 1
    assert numeric >= 3 and symbolic >= 3


# Firewall


@dataclass
class Trace:
    heading: str
    table: Table
    packet: str
    action: str
    rule: int
    body: str


def _traces() -> list[Trace]:
    text = FIREWALL.read_text()
    printed = [t for t in tables(text) if t.header[0] == "Rule"]
    found = []
    for line, _, heading, body in sections(text):
        if not heading.startswith("Trace "):
            continue
        packet = re.search(r"^Packet: `([^`]+)`$", body, re.M)
        result = re.search(r"\*\*Result: (Allow|Deny), first match rule (\d+)\.\*\*", body)
        assert packet and result, heading
        # A trace reads the last rule table printed before its packet.
        packet_line = line + 1 + body[: packet.start()].count("\n")
        table = [t for t in printed if t.line < packet_line][-1]
        found.append(Trace(heading, table, packet[1], result[1], int(result[2]), body))
    return found


def test_six_traces():
    traces = _traces()
    assert [trace.heading.split(":")[0] for trace in traces] == [f"Trace {n}" for n in range(1, 7)]


@pytest.mark.parametrize("number", range(1, 7))
def test_trace_matches_firewall_helper(number):
    trace = _traces()[number - 1]
    rules = parse_rule_table(trace.table.header, trace.table.rows)
    verdict = evaluate(rules, parse_packet(trace.packet, whole=True))
    assert not verdict.implicit
    assert verdict.action == trace.action.lower()
    assert verdict.rule.number == trace.rule
    later = [rule.number for rule in rules if rule.number > trace.rule]
    if later:
        stated = re.search(r"Rules (\d+) to (\d+) are never reached", trace.body)
        assert stated, trace.heading
        assert (int(stated[1]), int(stated[2])) == (later[0], later[-1])
    else:
        assert "is the last rule" in trace.body


def test_trace_4_falls_to_implicit_deny_without_the_final_rule():
    trace = _traces()[3]
    rules = parse_rule_table(trace.table.header, trace.table.rows)
    verdict = evaluate(rules[:-1], parse_packet(trace.packet, whole=True))
    assert verdict.implicit and verdict.action == "deny"


def test_trace_5_shows_shadowing_and_trace_6_the_swap():
    shadow, swap = _traces()[4:6]
    before = parse_rule_table(shadow.table.header, shadow.table.rows)
    after = parse_rule_table(swap.table.header, swap.table.rows)
    assert shadowed_rules(before) == {20: 10}
    assert 20 not in shadowed_rules(after)
    assert [row[1:] for row in swap.table.rows] == [
        shadow.table.rows[1][1:],
        shadow.table.rows[0][1:],
        *[row[1:] for row in shadow.table.rows[2:]],
    ]
    assert "shadowed" in shadow.body
    packet = parse_packet(swap.packet, whole=True)
    assert evaluate(before, packet).action != evaluate(after, packet).action


def test_swap_claims_about_other_wifi_traffic_hold():
    swap = _traces()[5]
    rules = parse_rule_table(swap.table.header, swap.table.rows)
    ssh = evaluate(rules, parse_packet("Inbound TCP port 22 from 10.42.50.61 to 10.42.1.20"))
    dns = evaluate(rules, parse_packet("Inbound UDP port 53 from 10.42.50.61 to 10.42.1.20"))
    assert (ssh.action, ssh.rule.number) == ("deny", 20)
    assert (dns.action, dns.rule.number) == ("deny", 40)
