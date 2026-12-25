"""Printed examples in the cryptography, hashing and log-indicator references (#60)."""

from __future__ import annotations

import ipaddress
import re
import shlex
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml
from apcy.content_lint import check_registry, safety
from apcy.example_grammar import validate_argv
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
    "EK-1.2.A.2": "unusual login attempts",
    "EK-2.4.C.3": "piggybacking or tailgating (door entry log)",
    "EK-3.5.E.3": "ARP poisoning",
    "EK-3.5.E.7": "network indicators of compromise",
    "EK-4.4.A.4": "host-based indicators",
    "EK-4.4.A.5": "file-based indicators",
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
# Blind spots and checks that use sensors, traffic or device tables.
OTHER_EVIDENCE = (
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


def _unit_five_commands() -> dict[str, list[str]]:
    unit = yaml.safe_load((ROOT / "specs/framework/unit-5.yaml").read_text(encoding="utf-8"))
    return {
        "EK-" + entry["id"]: entry["commands"]
        for topic in unit["topics"]
        for objective in topic["learning_objectives"]
        for entry in objective["essential_knowledge"]
        if entry["depth"] == "taught" and entry["commands"]
    }


@pytest.mark.parametrize("authority", ["https://test.enc/path", "mvale@test.enc"])
def test_enc_file_extension_does_not_hide_domains(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], authority: str
) -> None:
    shutil.copytree(ROOT / "registry", tmp_path / "registry")
    guide = tmp_path / "study/reference/example.md"
    guide.parent.mkdir(parents=True)
    for gate in (check_registry, safety):
        guide.write_text("`-out test.enc`")
        assert gate(tmp_path) == 0
        guide.write_text(authority)
        assert gate(tmp_path) == 1
        assert "test.enc: domain" in capsys.readouterr().err


def test_reference_examples_run_and_match() -> None:
    assert run_examples(CRYPTO) == []


def test_setup_file_and_printed_digests_agree() -> None:
    assert hs.digest("sha256", TEST_FILE) == (
        "f4ae84cd28dc4cd787d782195f4ce745c24eb333baf4e022315affbace92d867"
    )
    assert hs.digest("sha256", CHANGED_FILE) == (
        "924066d62f3a26724f315b2130b8b1eaace9492e2ee455346a46e290559cb1c6"
    )
    assert TEST_FILE.decode().strip() in CRYPTO.read_text(encoding="utf-8")


@pytest.mark.parametrize(
    "operation, plain, cipher, recovered",
    [
        ("enc", "soundclip", "sealedclip", "checkclip"),
        ("pkeyutl", "pickup", "wrapped", "unwrapped"),
    ],
    ids=["AES", "RSA"],
)
def test_every_round_trip_restores_its_input(
    operation: str, plain: str, cipher: str, recovered: str, tmp_path: Path
) -> None:
    trips = [
        block
        for block, _ in parse_guide(CRYPTO).pairs
        if f"openssl {operation} " in block.content
        and ("-decrypt" if operation == "pkeyutl" else " -d ") in block.content
    ]
    (trip,) = trips
    commands = [shlex.split(line) for line in trip.content.splitlines() if line.strip()]
    for args in commands:
        validate_argv(args, tmp_path)
    for args in commands:
        validate_argv(args, tmp_path)
        subprocess.run(
            args,
            cwd=tmp_path,
            env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"},
            stdin=subprocess.DEVNULL,
            capture_output=True,
            check=True,
            timeout=60,
        )
    assert (tmp_path / plain).read_bytes() == TEST_FILE
    assert (tmp_path / cipher).read_bytes() not in (b"", TEST_FILE)
    assert (tmp_path / recovered).read_bytes() == TEST_FILE


def test_every_taught_command_is_printed_with_each_argument_explained() -> None:
    commands = _unit_five_commands()
    assert sum(map(len, commands.values())) == 17
    for key, forms in commands.items():
        section = _section(CRYPTO, key)
        for command in forms:
            if key.startswith("EK-5.2."):
                assert re.search(rf"^- `{re.escape(command)}` .+", section, re.M), command
            elif key == "EK-5.6.D.2":
                row = next(line for line in section.splitlines() if f"| `{command}` |" in line)
                explanation = row.split("|")[-2]
                assert re.findall(r"`([^`]+)`", explanation) == _arguments(command)
            else:
                # Check the exam block separately from the modified runnable example.
                assert command in section.split("```text\n")[1].split("```")[0].splitlines()
                cells = {
                    row.split("|")[-3].strip("` ")
                    for row in section.splitlines()
                    if row.startswith("|") and row.split("|")[-2].strip()
                }
                for argument in _arguments(command):
                    if argument != "openssl" or key == "EK-5.3.B.4":
                        assert argument in cells, (command, argument)


def _arguments(command: str) -> list[str]:
    """Keep a value with its option, so a different operand cannot satisfy the check."""
    options = {"-in", "-out", "-k", "-inkey", "-outform", "-a", "-Algorithm"}
    tokens = iter(command.split())
    return [f"{word} {next(tokens)}" if word in options else word for word in tokens]


def test_hash_on_three_shells_prints_one_digest() -> None:
    section = _section(CRYPTO, "Hash a file on each of three shells")
    digests = re.findall(r"\b([0-9A-Fa-f]{64})\b.*soundclip$", section, re.M)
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
    assert passwords == {"PracticeOnly5"}
    keys = {m for line in lines for m in re.findall(r"-K (\S+)", line)}
    assert keys == {"000102030405060708090a0b0c0d0e0f"}  # the published demonstration key


def test_matching_digest_section_says_what_it_shows_and_does_not() -> None:
    section = _section(CRYPTO, "What a matching digest shows, and what it does not")
    row = re.search(r"^\| Digests match \| ([^|]+) \| ([^|]+) \|$", section, re.M)
    assert row and "strong evidence" in row.group(1) and "baseline" in row.group(1)
    assert "read or copied" in row.group(2) and "collision" in row.group(2)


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
        required = (
            "```text log:",
            "**Evidence pattern.**",
            "**Often confused with.**",
            "**What the log cannot show.**",
        )
        assert any(all(part in body for part in required) for body in entries[key]), key
    for key in OTHER_EVIDENCE:
        assert key in entries, key
    host = _section(LOGS, "EK-4.4.A.5")
    assert "known malware" in host.split("```text log:system_log")[1].split("```")[0]


def _events(key: str, family: str) -> list[lg.LogRow]:
    section = _section(LOGS, key)
    (block,) = [
        fence for name, fence in _log_fences() if name == family and fence.content in section
    ]
    return lg.parse_rows(_rows(block), family)


@pytest.mark.parametrize(
    "key,family,first,last,seconds",
    [
        ("EK-5.6.E.1", "web_log_combined", 3, 6, 39),
        ("EK-4.4.D.1", "auth_log", 1, 5, 5),
        ("EK-4.4.D.3", "auth_log", 1, 6, 2),
        ("EK-4.4.D.4", "auth_log", 1, 4, 1),
        ("EK-3.5.E.7", "firewall_log", 1, 6, 1),
    ],
)
def test_elapsed_times(key: str, family: str, first: int, last: int, seconds: int) -> None:
    rows = _events(key, family)[first - 1 : last]
    assert (rows[-1].time - rows[0].time).total_seconds() == seconds
    assert len({lg.source_address(row) for row in rows}) == 1
    assert lg.source_address(rows[0]) is not None
    unit = "second" if seconds == 1 else "seconds"
    assert f"**{seconds} {unit}**" in _section(LOGS, key)


def test_sign_in_and_network_patterns() -> None:
    guesses = _events("EK-4.4.D.1", "auth_log")
    assert {lg.account(row) for row in guesses} == {"mvale"}
    assert sum("Failed password" in row.text for row in guesses) == 5
    assert "Accepted password" in guesses[-1].text
    spray = _events("EK-4.4.D.3", "auth_log")
    assert len(set(re.findall(r"for card (\d+)", "\n".join(r.text for r in spray)))) == 6
    firewall = _events("EK-3.5.E.7", "firewall_log")
    assert len({r.fields["port"] for r in firewall if r.fields["verdict"] == "BLOCK"}) == 6
    sensor = _events("EK-3.5.E.7", "system_log")
    counts = re.search(r"requests=(\d+) baseline=(\d+)", sensor[1].text)
    assert counts and int(counts[1]) == 40 * int(counts[2])
    assert "40 times" in _section(LOGS, "EK-3.5.E.7")


def test_annotated_numbers_match_the_excerpts() -> None:
    text = LOGS.read_text(encoding="utf-8")
    filler = re.search(r"title=(A+) HTTP", text)
    assert filler and len(filler.group(1)) == 240 and "240 copies" in text
    assert len("river atlas") == 11 and "11 characters" in text
    sql = _events("EK-5.6.E.1", "web_log_combined")
    ratio = int(sql[2].fields["bytes"]) / int(sql[0].fields["bytes"])
    assert round(ratio) == 24 and "about 24 times" in text
    baseline, current = [
        hs.parse_digest_rows(_rows(fence)) for family, fence in _log_fences() if family == "digests"
    ]
    empty = hs.digest("sha256", b"")
    assert baseline == {"soundclip": hs.digest("sha256", TEST_FILE), "empty": empty}
    assert current == {"soundclip": hs.digest("sha256", CHANGED_FILE), "empty": baseline["empty"]}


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
        for name in entries.get(category, [])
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
