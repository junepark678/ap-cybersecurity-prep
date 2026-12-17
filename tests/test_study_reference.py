"""Check the tables and packet descriptions students actually see."""

import re
from dataclasses import replace
from pathlib import Path

import pytest
from apcy.verify.helpers import firewall, permissions

REFERENCE = Path(__file__).resolve().parents[1] / "study" / "reference"


def table(section: str) -> tuple[list[str], list[list[str]]]:
    """Read a section's single pipe table, dropping the Markdown separator."""
    header, _, *rows = [
        [cell.strip().strip("`") for cell in line.strip("|").split("|")]
        for line in section.splitlines()
        if line.startswith("|")
    ]
    return header, rows


def test_permission_digits() -> None:
    text = (REFERENCE / "permissions.md").read_text(encoding="utf-8")
    (section,) = (part for part in text.split("\n## ") if "| Digit |" in part)
    header, rows = table(section)
    assert header == ["Digit", "Triplet", "Read (4)", "Write (2)", "Execute (1)"]
    assert [row[0] for row in rows] == list("01234567")
    for digit, letters, read, write, execute in rows:
        triplet = permissions.Mode(int(digit)).others
        assert letters == triplet.letters
        assert [int(read), int(write), int(execute)] == [
            4 * triplet.read,
            2 * triplet.write,
            int(triplet.execute),
        ]


TRACE = re.compile(
    r"^\*\*(\d+)\. [^\n]+?\*\* · `([^`]+)`\s+"
    r"\*\*Rule (\d+) · (Allow|Deny)\.\*\*",
    re.MULTILINE,
)


def firewall_examples():
    text = (REFERENCE / "firewall-tables.md").read_text(encoding="utf-8")
    for section in text.split("\n## "):
        if "| Rule | Action |" in section:
            header, rows = table(section)
            yield firewall.parse_rule_table(header, rows), TRACE.findall(section)


@pytest.mark.parametrize("number", range(1, 7))
def test_packet_trace(number: int) -> None:
    traces = [(rules, *trace) for rules, examples in firewall_examples() for trace in examples]
    assert [item[1] for item in traces] == list("123456")
    rules, _, packet, first, action = traces[number - 1]
    verdict = firewall.evaluate(rules, firewall.parse_packet(packet, whole=True))
    assert verdict.rule is not None
    assert verdict.rule.number == int(first)
    assert verdict.action == action.lower()


def test_shadow_and_swap() -> None:
    (before, original), (after, revised) = firewall_examples()
    assert firewall.shadowed_rules(before) == {3: 2}
    assert firewall.shadowed_rules(after) == {}
    swapped = before.copy()
    swapped[1] = replace(before[2], number=2)
    swapped[2] = replace(before[1], number=3)
    assert after == swapped
    # Re-test the blocked packet after the swap, then vary only the source.
    assert original[2][1] == revised[0][1]
    packet, neighbor = (firewall.parse_packet(trace[1], whole=True) for trace in revised)
    assert packet.source != neighbor.source
    assert replace(packet, source=neighbor.source) == neighbor
    assert not firewall.evaluate(before, packet).allowed
    assert firewall.evaluate(after, packet).allowed
    assert not firewall.evaluate(before, neighbor).allowed
    assert not firewall.evaluate(after, neighbor).allowed
