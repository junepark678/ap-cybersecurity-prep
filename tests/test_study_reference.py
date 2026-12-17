"""Printed examples in the cryptography, hashing and log-indicator references (#60)."""

from __future__ import annotations

import ipaddress
import re
from pathlib import Path

import pytest
import yaml
from apcy.study import TAG, Fence, parse_guide, run_examples, split_ids
from apcy.verify.helpers import hashes as hs
from apcy.verify.helpers import keys as ky
from apcy.verify.helpers import logs as lg

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "study/reference"
CRYPTO = REFERENCE / "crypto-and-hashing.md"
LOGS = REFERENCE / "log-indicators.md"

# The setup file every runnable block starts from, and the file after its content changes.
TEST_FILE = b"lU9k8uTobp7ugtICFmhImQ==\n"
CHANGED_FILE = b"RAvI0RNWGJpkeoXCkFQIKw==\n"

# Each attack the framework says can be seen in logs, by the EK that says so. Every one needs an
# entry (a heading tagged with the EK) holding at least one log excerpt.
LOG_DETECTABLE = {
    "EK-2.4.C.3": "piggybacking or tailgating (door entry log)",
    "EK-3.5.E.3": "ARP poisoning",
    "EK-3.5.E.7": "network indicators of compromise",
    "EK-4.4.A.4": "host-based indicators",
    "EK-4.4.A.6": "behavior-based indicators",
    "EK-4.4.D.1": "repeated guessing at one account",
    "EK-4.4.D.2": "sign-in with a stolen password",
    "EK-4.4.D.3": "password spraying",
    "EK-4.4.D.4": "credential stuffing",
    "EK-5.6.A.1": "unusual access to stored data",
    "EK-5.6.A.2": "decoy file opened",
    "EK-5.6.A.3": "changed file digest",
    "EK-5.6.E.1": "SQL injection",
    "EK-5.6.E.2": "cross-site scripting",
    "EK-5.6.E.3": "buffer overflow attempt",
    "EK-5.6.E.4": "directory traversal",
}
# Stated as not visible in logs; each needs a tagged heading but no excerpt.
LOG_BLIND = (
    "EK-4.4.D.5",
    "EK-5.6.C.3",
    "EK-3.5.E.1",
    "EK-3.5.E.2",
    "EK-3.5.E.4",
    "EK-3.5.E.5",
    "EK-3.5.E.6",
)


def _sections(path: Path) -> list[tuple[str, str]]:
    """(heading line, body up to the next heading) for every heading outside code fences."""
    sections: list[tuple[str, str]] = []
    heading, body, fenced = "", [], False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith(("```", "~~~")):
            fenced = not fenced
        if not fenced and line.startswith("#"):
            sections.append((heading, "\n".join(body)))
            heading, body = line, []
        else:
            body.append(line)
    sections.append((heading, "\n".join(body)))
    return sections[1:]


def _section(path: Path, title: str) -> str:
    matches = [body for heading, body in _sections(path) if title in heading]
    assert len(matches) == 1, title
    return matches[0]


def _tags(heading: str) -> set[str]:
    return {key for tag in TAG.finditer(heading) for key in split_ids(tag.group(1))}


def _log_fences() -> list[tuple[str, Fence]]:
    fences = []
    for fence in parse_guide(LOGS).fences:
        families = [name[4:] for name in fence.classes if name.startswith("log:")]
        assert len(families) == 1, f"line {fence.line}: every excerpt names one log family"
        fences.append((families[0], fence))
    return fences


def _rows(fence: Fence) -> list[str]:
    return [line for line in fence.content.splitlines() if line.strip()]


def _unit_five_commands() -> list[str]:
    unit = yaml.safe_load((ROOT / "specs/framework/unit-5.yaml").read_text(encoding="utf-8"))
    commands = []
    for topic in unit["topics"]:
        if topic["id"] not in {"5.3", "5.4", "5.6"}:  # permissions commands belong to A6.6
            continue
        for objective in topic["learning_objectives"]:
            for entry in objective["essential_knowledge"]:
                if entry["depth"] == "taught":
                    commands.extend(entry["commands"])
    return commands


# --- cryptography and hashing ----------------------------------------------------------------


def test_reference_examples_run_and_match() -> None:
    assert run_examples(REFERENCE) == []


def test_setup_file_and_printed_digests_agree() -> None:
    assert hs.digest("sha256", TEST_FILE) == (
        "f4ae84cd28dc4cd787d782195f4ce745c24eb333baf4e022315affbace92d867"
    )
    assert hs.digest("sha256", CHANGED_FILE) == (
        "924066d62f3a26724f315b2130b8b1eaace9492e2ee455346a46e290559cb1c6"
    )
    assert TEST_FILE.decode().strip() in CRYPTO.read_text(encoding="utf-8")


def test_every_round_trip_restores_its_input() -> None:
    trips = 0
    for block, expected in parse_guide(CRYPTO).pairs:
        commands = block.content.splitlines()
        encrypts = [c for c in commands if re.search(r" -e(ncrypt)? ", c) and "-out test.enc" in c]
        decrypts = [c for c in commands if re.search(r" -d(ecrypt)? ", c)]
        if not encrypts:
            continue
        trips += 1
        assert len(encrypts) == len(decrypts) == 1
        assert "-in test.enc" in decrypts[0] and decrypts[0].endswith("-out text")
        assert commands[-1] == "sha256sum test text"
        original, recovered = expected.content.splitlines()[-2:]
        assert original.split() == [hs.digest("sha256", TEST_FILE), "test"]
        assert recovered.split() == [hs.digest("sha256", TEST_FILE), "text"]
    assert trips == 2  # AES, then RSA


def test_every_taught_command_is_printed_with_each_argument_explained() -> None:
    text = CRYPTO.read_text(encoding="utf-8")
    spans = re.findall(r"`([^`\n]+)`", text)
    printed = set(spans) | {
        line
        for fence in parse_guide(CRYPTO).fences
        if "expected-output" not in fence.classes
        for line in fence.content.splitlines()
    }
    explained = {word for span in spans for word in span.split()}
    commands = _unit_five_commands()
    assert len(commands) == 9
    for command in commands:
        assert command in printed, command
        missing = [word for word in command.split() if word not in explained]
        assert missing == [], f"{command}: {missing}"


def test_hash_on_three_shells_prints_one_digest() -> None:
    section = _section(CRYPTO, "Hash a file on each of three shells")
    digests = re.findall(r"\b([0-9A-Fa-f]{64})\b.*testfile$", section, re.M)
    assert len(digests) == 3  # sha256sum, shasum -a 256, Get-FileHash
    assert all(hs.digests_equal(d, hs.digest("sha256", TEST_FILE)) for d in digests)
    assert any(d.isupper() for d in digests)  # PowerShell prints capitals


def test_keyspace_table() -> None:
    rows = re.findall(r"^\| (\d+) \| (\d+) \| (\d+) \|$", CRYPTO.read_text(encoding="utf-8"), re.M)
    assert len(rows) >= 4
    for bits, space, average in (map(int, row) for row in rows):
        assert space == ky.keyspace(bits)
        assert average == ky.keyspace(bits) // 2


def test_key_direction_table_follows_the_key_rules() -> None:
    section = _section(CRYPTO, "Which key does what")
    rows = re.findall(
        r"^\| Asymmetric, (\w) to (\w)[^|]*\| \w+ \| ([^|]+) \| \w+ \| ([^|]+) \|$", section, re.M
    )
    assert len(rows) == 2
    for sender, receiver, encrypt_key, decrypt_key in rows:
        for operation, cell in (("encrypt", encrypt_key), ("decrypt", decrypt_key)):
            expected = ky.asymmetric_key("confidentiality", operation, sender, receiver)
            assert ky.parse_key_ref(cell.replace("*", "")) == expected
    shared = re.findall(
        r"^\| Symmetric, [^|]+\| \w+ \| ([^|]+) \| \w+ \| ([^|]+) \|$", section, re.M
    )
    assert len(shared) == 2
    assert all(ky.parse_key_ref(cell) == ky.KeyRef("shared") for row in shared for cell in row)


def test_commands_are_labelled_and_carry_no_real_secret() -> None:
    text = CRYPTO.read_text(encoding="utf-8")
    assert "**Exam syntax, not deployment advice.**" in text
    assert text.count("(exam syntax)") >= 2
    lines = [line for fence in parse_guide(CRYPTO).fences for line in fence.content.splitlines()]
    passwords = {m for line in lines for m in re.findall(r"(?:-k |pass:)(\S+)", line)}
    assert passwords == {"password", "practice-only"}
    keys = {m for line in lines for m in re.findall(r"-K (\S+)", line)}
    assert keys == {"000102030405060708090a0b0c0d0e0f"}  # the published demonstration key


def test_matching_digest_section_says_what_it_shows_and_does_not() -> None:
    section = _section(CRYPTO, "What a matching digest shows, and what it does not")
    row = re.search(r"^\| Digests match \| ([^|]+) \| ([^|]+) \|$", section, re.M)
    assert row and "content is the same" in row.group(1)
    assert "read or copied" in row.group(2)


# --- log indicators ---------------------------------------------------------------------------


def test_every_excerpt_parses_with_its_calibration_grammar() -> None:
    formats = yaml.safe_load((ROOT / "specs/calibration.yaml").read_text(encoding="utf-8"))
    formats = formats["formats"]
    used = set()
    for family, fence in _log_fences():
        grammar = re.compile(formats[family]["grammar"])
        rows = _rows(fence)
        assert rows, f"line {fence.line}: empty excerpt"
        for row in rows:
            assert grammar.fullmatch(row), f"line {fence.line}: {family}: {row}"
        if family in lg.FAMILIES:
            parsed = lg.parse_rows(rows, family)
            numbers = [row.number for row in parsed]
            if formats[family]["row_numbering"] == "one-based prefix":
                assert numbers == list(range(1, len(rows) + 1)), f"line {fence.line}"
        else:
            assert len(hs.parse_digest_rows(rows)) == len(rows)
        used.add(family)
    assert used >= {
        "web_log_combined",
        "system_log",
        "auth_log",
        "firewall_log",
        "arp_log",
        "digests",
    }


def test_every_log_detectable_attack_has_an_entry_with_an_excerpt() -> None:
    entries = {}
    for heading, body in _sections(LOGS):
        for key in _tags(heading):
            entries.setdefault(key, []).append(body)
    for key, attack in LOG_DETECTABLE.items():
        assert key in entries, f"{key} ({attack}) has no entry"
        assert any("```text log:" in body for body in entries[key]), f"{key} has no excerpt"
        assert any("**What the log cannot show.**" in body for body in entries[key]), key
        assert any("**Often confused with.**" in body for body in entries[key]), key
    for key in LOG_BLIND:
        assert key in entries, key


def test_annotated_numbers_match_the_excerpts() -> None:
    text = LOGS.read_text(encoding="utf-8")
    filler = re.search(r"title=(A+) HTTP", text)
    assert filler and len(filler.group(1)) == 240 and "240 copies" in text
    assert len("river atlas") == 11 and "11 characters" in text
    sizes = re.findall(r"title=(?:river\+atlas|x'\+OR\+1=1\+--) HTTP/1.1\" 200 (\d+)", text)
    assert round(int(sizes[1]) / int(sizes[0])) == 24 and "about 24 times" in text
    digests = {}
    for family, fence in _log_fences():
        if family == "digests":
            digests.setdefault("rows", []).append(hs.parse_digest_rows(_rows(fence)))
    baseline, current = digests["rows"]
    empty = hs.digest("sha256", b"")
    assert baseline == {"testfile": hs.digest("sha256", TEST_FILE), "empty": empty}
    assert current == {"testfile": hs.digest("sha256", CHANGED_FILE), "empty": baseline["empty"]}


def test_excerpts_use_only_study_scenario_artifacts() -> None:
    registry = yaml.safe_load((ROOT / "registry/scenarios.yaml").read_text(encoding="utf-8"))
    namespaces = registry["namespaces"]
    study = namespaces["study"]
    blocks = [ipaddress.ip_network(block) for block in study["address_blocks"]]
    others = {
        name.lower()
        for space, entries in namespaces.items()
        if space != "study"
        for category in (
            "organizations",
            "people",
            "usernames",
            "hostnames",
            "domains",
            "file_names",
        )
        for name in entries[category]
        if len(name) >= 3
    }
    for family, fence in _log_fences():
        text = fence.content
        for literal in re.findall(r"(?<![\w.])(\d{1,3}(?:\.\d{1,3}){3})(?![\w.])", text):
            assert any(ipaddress.ip_address(literal) in block for block in blocks), literal
        if family in {"system_log", "auth_log", "firewall_log"}:
            for row in lg.parse_rows(_rows(fence), family):
                assert row.fields["host"] in study["hostnames"], row.text
        for name in re.findall(r"(?:user=|password for )([\w.-]+)", text):
            assert name in study["usernames"], name
        words = set(re.findall(r"[\w.-]+", text.lower()))
        assert words.isdisjoint(others), sorted(words & others)
    for fence in parse_guide(CRYPTO).fences:
        words = set(re.findall(r"[\w.-]+", fence.content.lower()))
        assert words.isdisjoint(others), sorted(words & others)


@pytest.mark.parametrize("path", [CRYPTO, LOGS])
def test_reference_headings_are_tagged_with_known_ids(path: Path) -> None:
    from apcy.study import framework_ids, validate_guide

    los, eks = framework_ids(ROOT)
    assert validate_guide(path, los, eks) == []
