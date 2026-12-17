"""Check the two quick references against the examples and answers on the page."""

import re
from dataclasses import replace
from pathlib import Path

import pytest
import yaml
from apcy.content_lint import check_registry, safety
from apcy.study import framework_ids, parse_guide, run_examples, validate_guide
from apcy.verify.helpers import firewall, permissions

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "study/reference"
PERMISSIONS = REFERENCE / "permissions.md"
FIREWALL = REFERENCE / "firewall-tables.md"
FILES = (PERMISSIONS, FIREWALL)


@pytest.mark.parametrize("path", FILES, ids=lambda path: path.name)
def test_reference_lint_and_coverage(path: Path) -> None:
    los, eks = framework_ids(ROOT)
    assert validate_guide(path, los, eks) == []
    tags = set(parse_guide(path).tag_ids)
    assert tags and tags <= los | eks


@pytest.mark.parametrize("path", FILES, ids=lambda path: path.name)
def test_whole_file_word_budget(path: Path) -> None:
    assert len(path.read_text(encoding="utf-8").split()) < 1800


@pytest.mark.parametrize("path", FILES, ids=lambda path: path.name)
def test_not_taught_terms_only_in_labelled_list(path: Path) -> None:
    terms = []
    for unit in (ROOT / "specs/framework").glob("unit-*.yaml"):
        terms.extend(yaml.safe_load(unit.read_text(encoding="utf-8")).get("not_taught") or [])
    assert terms
    sections = re.split(r"(?m)(?=^#{1,6} )", path.read_text(encoding="utf-8"))
    excluded = [s for s in sections if s.startswith("## Not required [coverage:")]
    assert len(excluded) == (1 if path == PERMISSIONS else 0)
    prose = " ".join(s for s in sections if s not in excluded).replace("`", "")
    for term in terms:
        pattern = r"\b" + r"[\s-]+".join(map(re.escape, re.split(r"[\s-]+", term))) + r"\b"
        assert not re.search(pattern, prose, re.I), term


def test_reference_registry_and_safety() -> None:
    assert check_registry(ROOT) == 0
    assert safety(ROOT) == 0


def table(section: str) -> tuple[list[str], list[list[str]]]:
    """Read a section's single pipe table, dropping the Markdown separator."""
    header, _, *rows = [
        [cell.strip().strip("`") for cell in line.strip("|").split("|")]
        for line in section.splitlines()
        if line.startswith("|")
    ]
    return header, rows


def test_permission_digits() -> None:
    text = PERMISSIONS.read_text(encoding="utf-8")
    (section,) = (part for part in text.split("\n## ") if "| Digit |" in part)
    header, rows = table(section)
    assert header == ["Digit", "Triplet", "Read (4)", "Write (2)", "Execute (1)"]
    assert [row[0] for row in rows] == list("01234567")
    for digit, letters, read, write, execute in rows:
        triplet = permissions.Mode(int(digit)).others
        assert letters == triplet.letters
        values = [int(read), int(write), int(execute)]
        assert values == [4 * triplet.read, 2 * triplet.write, int(triplet.execute)]
        assert sum(values) == int(digit)
        assert permissions.decode(letters * 3).mode.octal == digit * 3


def test_long_listing_and_diagram() -> None:
    listing, diagram = (f.content for f in parse_guide(PERMISSIONS).fences if f.info == "text")
    mode = listing.split()[0]
    assert "".join(diagram.splitlines()[0].split()) == mode
    assert permissions.decode(mode).mode.octal == "640"


def test_ten_chmod_examples_run_and_match() -> None:
    assert len(parse_guide(PERMISSIONS).pairs) == 10
    assert run_examples(PERMISSIONS) == []


@pytest.mark.parametrize("number", range(1, 11))
def test_chmod_against_helper(number: int) -> None:
    block, expected = parse_guide(PERMISSIONS).pairs[number - 1]
    start, change = [
        line.split()[1] for line in block.content.splitlines() if line.startswith("chmod ")
    ]
    assert re.fullmatch(r"[0-7]{3}", start)
    assert change.isdigit() == (number <= 4)
    before = permissions.parse_mode_text(start)
    after = permissions.chmod(before, change)
    assert before != after
    assert expected.content.splitlines() == [before.symbolic(), after.symbolic(), after.octal]


TRACE = re.compile(
    r"^\*\*(\d+)\. [^\n]+?\*\* · `([^`]+)`\s+"
    r"\*\*Rule (\d+) · (Allow|Deny)\.\*\*\s+(.+?)(?=\n\n|\Z)",
    re.MULTILINE | re.DOTALL,
)


def firewall_examples():
    """Each set of traces uses the rule table in its own section."""
    for section in FIREWALL.read_text(encoding="utf-8").split("\n## "):
        if "| Rule | Action |" in section:
            header, rows = table(section)
            yield firewall.parse_rule_table(header, rows), TRACE.findall(section)


@pytest.mark.parametrize("number", range(1, 7))
def test_packet_trace(number: int) -> None:
    traces = [(rules, *trace) for rules, examples in firewall_examples() for trace in examples]
    assert [item[1] for item in traces] == list("123456")
    rules, _, packet, first, action, explanation = traces[number - 1]
    verdict = firewall.evaluate(rules, firewall.parse_packet(packet, whole=True))
    assert verdict.rule is not None and not verdict.implicit
    assert verdict.rule.number == int(first)
    assert verdict.action == action.lower()

    later = [rule.number for rule in rules if rule.number > verdict.rule.number]
    if later:
        skipped = re.search(r"skip rules? (\d+)(?:–(\d+))?\b", explanation, re.I)
        assert skipped
        assert list(range(int(skipped[1]), int(skipped[2] or skipped[1]) + 1)) == later
    else:
        assert "last rule" in explanation


def test_one_line_rules_preserve_their_conditions() -> None:
    (rules, traces), _ = firewall_examples()
    lines = re.findall(
        r"`(Allow|Deny) (\w+) (\w+) (?:port )?(\w+) from (\S+?);`",
        FIREWALL.read_text(encoding="utf-8"),
    )
    exception, deny = lines
    assert firewall.make_rule(3, *exception) == rules[2]
    inbound_tcp = firewall.make_rule(1, *deny)
    assert inbound_tcp.action == "deny"
    packet = firewall.parse_packet(traces[0][1], whole=True)
    assert inbound_tcp.matches(packet)
    assert not inbound_tcp.matches(replace(packet, protocol="UDP"))
    assert not inbound_tcp.matches(replace(packet, direction="outbound"))


def test_range_endpoint_and_next_address() -> None:
    (rules, traces), _ = firewall_examples()
    endpoint, outside = (firewall.parse_packet(t[1], whole=True) for t in traces[:2])
    assert int(endpoint.source) == rules[0].source.high
    assert replace(endpoint, source=endpoint.source + 1) == outside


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


def test_explicit_inbound_deny_and_implicit_outbound_miss() -> None:
    (rules, traces), _ = firewall_examples()
    inbound = firewall.parse_packet(traces[1][1], whole=True)
    outbound = firewall.parse_packet(traces[3][1], whole=True)
    miss = replace(outbound, source=outbound.source + 1)
    for default in ("deny", "allow"):
        assert firewall.evaluate(rules, inbound, default) == firewall.Verdict(
            "deny", rules[-1], False
        )
        assert firewall.evaluate(rules, miss, default) == firewall.Verdict(default, None, True)
