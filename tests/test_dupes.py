"""`apcy dupes`: normalization, similarity, option sets, fingerprints, waivers, leaks, scale."""

from __future__ import annotations

import argparse
import os
import random
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import pytest
import yaml
from apcy import dupes
from apcy.dupes import registry_entries
from apcy.dupes import report as dupes_report
from apcy.dupes.bank import Unit, load_bank
from apcy.dupes.checks import Finding, compare, find_leaks
from apcy.dupes.minhash import LshIndex, MinHasher, jaccard, prefix_pairs, shingles
from apcy.dupes.normalize import normalize, registry_masks
from apcy.dupes.waivers import Waiver, load_waivers
from helpers import FIXTURES

# -- a small pack builder ----------------------------------------------------------------------


def para(text: str) -> list[dict[str, Any]]:
    return [{"type": "paragraph", "text": text}]


def item(
    exam: str,
    number: int,
    stem: str,
    options: list[str],
    *,
    key: str = "A",
    lo: str = "2.1.C",
    fingerprint: tuple[str, str, str, str] | None = None,
    stimulus: Any = None,
    set_id: str | None = None,
    explanation: str = "Placeholder explanation.",
    bank: str | None = None,
) -> dict[str, Any]:
    data: dict[str, Any] = {
        "schema_version": 1,
        "id": f"{exam}-q{number:02d}",
        "exam": exam,
        "number": number,
        "set_id": set_id,
        "lo": lo,
        "stimulus": stimulus,
        "stem": para(stem),
        "options": {letter: para(text) for letter, text in zip("ABCD", options, strict=True)},
        "key": key,
        "explanation": para(explanation),
        "fingerprint": dict(
            zip(
                ("task_shape", "concept", "evidence_kind", "direction"),
                fingerprint
                or (f"shape-{number}", f"concept-{number}", f"kind-{number}", f"d{number}"),
                strict=True,
            )
        ),
    }
    if bank:
        data["bank"] = bank
    return data


def write_pack(root: Path, exam: str, items: list[dict[str, Any]], **extra: Any) -> Path:
    pack = root / exam
    (pack / "items").mkdir(parents=True)
    for data in items:
        (pack / "items" / f"q{data['number']:02d}.yaml").write_text(
            yaml.safe_dump(data, sort_keys=False), encoding="utf-8"
        )
    if "stimuli" in extra:
        (pack / "stimuli").mkdir()
        for record in extra["stimuli"]:
            (pack / "stimuli" / f"{record['id']}.yaml").write_text(
                yaml.safe_dump(record, sort_keys=False), encoding="utf-8"
            )
    if "frq" in extra:
        (pack / "frq.yaml").write_text(yaml.safe_dump(extra["frq"], sort_keys=False), "utf-8")
    return pack


def dupes_main(argv: list[str]) -> int:
    """Run the command in this process, parsed the way `apcy dupes` parses it."""
    parser = argparse.ArgumentParser(prog="apcy dupes")
    dupes.configure(parser)
    return dupes.main(parser.parse_args(argv))


def run_cli(tmp_path: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "apcy.cli",
            "dupes",
            "--out-dir",
            str(tmp_path / "build"),
            "--waivers",
            str(tmp_path / "waivers.yaml"),
            "--registry",
            str(tmp_path / "registry.yaml"),
            *args,
        ],
        capture_output=True,
        text=True,
        check=False,
        env={"PYTHONPATH": "tools", "PATH": ""},
    )


def scan(pack_roots: list[Path], drills: list[Path] | None = None) -> list[Finding]:
    bank = load_bank(pack_roots, drills or [], None, False)
    assert bank.errors == []
    return compare(bank.units)


STEM = (
    "A technician reviews the authentication log from {host} and sees {n} failed logins for "
    "{user} from {ip} before one success at {ts}. Which action should the technician take first?"
)
OPTIONS = [
    "Lock the account and require a password reset",
    "Disable the logging service on the server",
    "Increase the log retention period to {n} days",
    "Move the server to a different subnet",
]


def seeded(exam: str, number: int, **values: str) -> dict[str, Any]:
    options = [text.format(**values) for text in OPTIONS]
    return item(exam, number, STEM.format(**values), options)


FIRST = {
    "host": "web-01",
    "n": "14",
    "user": "alice",
    "ip": "10.1.2.3",
    "ts": "2026-03-04 10:11:12",
}
SECOND = {
    "host": "srv-db07",
    "n": "52",
    "user": "bob",
    "ip": "172.16.9.200",
    "ts": "2026-05-19 22:40:01",
}

# -- normalization -----------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("From 192.168.1.20 and 10.0.0.0/24", "from <ip> and <ip>"),
        ("Contact admin@corp.example.com now", "contact <email> now"),
        ("See https://evil.example.net/a?b=1 today", "see <url> today"),
        ("2026-01-01T00:00:00Z event", "<ts> event"),
        ("at 10:45:03 sharp", "at <ts> sharp"),
        ("Jan 12 09:00:01 sshd", "<ts> sshd"),
        (
            "the digest 9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08",
            "the digest <digest>",
        ),
        ("key 0xDEADBEEF and 3fa91c7e04", "key <hex> and <hex>"),
        ("open 443/tcp and port 22", "open <port>/tcp and port <port>"),
        ("MAC aa:bb:cc:dd:ee:ff", "mac <mac>"),
        ("read /etc/shadow or report.pdf", "read <file> or <file>"),
        ("host db.corp.example.com down", "host <domain> down"),
        ("server web-03 failed", "<host> failed"),
        ("user=alice logged", "user=<user> logged"),
        ("employee Marcus replied", "employee <name> replied"),
        ("Priya's laptop failed", "<name>'s laptop failed"),
        ("TLS 1.3 uses AES", "tls <n> uses aes"),
        ("sha256 and base64 stay", "sha256 and base64 stay"),
        ("logins for alice from <ip>", "logins for <user> from <ip>"),
        ("Will the sam database mark it?", "will the sam database mark it?"),
    ],
)
def test_normalization_masks_volatile_details(text: str, expected: str) -> None:
    assert normalize(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("ssh as user jdoe", "as user <user>"),
        ("account jdoe", "account <user>"),
        ("login jdoe failed", "login <user> failed"),
        ("logged in as jdoe", "as <user>"),
        (
            "Failed password for jsmith from 203.0.113.9 port 22 ssh2",
            "failed password for <user> from <ip> port <port> ssh2",
        ),
        (
            "Failed password for invalid user admin from 198.51.100.4",
            "failed password for invalid user <user> from <ip>",
        ),
        (
            "Accepted publickey for jdoe from 10.1.1.1 port 51123 ssh2",
            "accepted publickey for <user> from <ip> port <port> ssh2",
        ),
        ("copy it to \\\\fs01\\finance now", "copy it to <file> now"),
        ("open \\\\10.0.0.5\\share\\q3.xlsx", "open <file>"),
        ("\\\\fs01\\finance", "<file>"),
        # Ordinary prose after the same labels is left alone.
        ("the user receives a message", "the user receives a message"),
        ("file permissions and the account lockout policy", None),
        ("logged in as the administrator", "logged in as the administrator"),
        ("a host firewall blocks traffic for data from the sensor", None),
    ],
)
def test_usernames_hostnames_and_unc_paths_are_masked_in_prose_and_syslog(
    text: str, expected: str | None
) -> None:
    result = normalize(text)
    if expected is None:
        assert "<user>" not in result and "<host>" not in result
    else:
        assert result == expected


def test_a_syslog_pair_that_differs_in_user_and_address_scores_one(tmp_path: Path) -> None:
    def story(exam: str, number: int, user: str, address: str) -> dict[str, Any]:
        stem = (
            f"Failed password for {user} from {address} port 22 ssh2. The analyst then runs "
            f"ssh as user {user} and opens the account {user} on the file server."
        )
        return item(exam, number, stem, ["Lock it", "Wait it out", "Reboot", "Log it"])

    write_pack(tmp_path, "exam-1", [story("exam-1", 1, "jsmith", "203.0.113.9")])
    write_pack(tmp_path, "exam-2", [story("exam-2", 2, "jdoe", "198.51.100.77")])
    (finding,) = scan([tmp_path / "exam-1", tmp_path / "exam-2"])
    assert finding.score == 1.0


def test_registry_names_are_dropped_case_insensitively() -> None:
    masks = registry_masks([("<name>", "Northwind Traders"), ("<name>", "Alice Chen")])
    # Whole registered names only: "Chen" alone is not a registered name.
    assert normalize("northwind traders hired ALICE CHEN; Chen left", masks) == (
        "<name> hired <name>; chen left"
    )


def _scenarios(path: Path, **lists: list[str]) -> Path:
    """A registry in the shape of schemas/registry.schema.json (from the #9 branch)."""
    empty = dict.fromkeys(
        "organizations sectors settings people usernames hostnames domains address_blocks "
        "file_names".split(),
        [],
    )
    data = {"namespaces": {"exam-1": {**empty, **lists}, "study": empty}}
    path.write_text(yaml.safe_dump(data), encoding="utf-8")
    return path


def test_the_registry_is_harvested_as_typed_placeholders(tmp_path: Path) -> None:
    path = _scenarios(
        tmp_path / "scenarios.yaml",
        organizations=["Summit Network Services"],
        people=["Marisol Vega"],
        usernames=["jdoe"],
        hostnames=["ledger-srv"],
        domains=["harborlight.example"],
        file_names=["payroll-final"],
        sectors=["healthcare"],
    )
    entries, errors = registry_entries(path)
    assert errors == []
    assert set(entries) == {
        ("<name>", "Summit Network Services"),
        ("<name>", "Marisol Vega"),
        ("<user>", "jdoe"),
        ("<host>", "ledger-srv"),
        ("<domain>", "harborlight.example"),
        ("<file>", "payroll-final"),
    }
    masks = registry_masks(entries)
    text = "jdoe copied payroll-final from ledger-srv for Marisol Vega at Summit Network Services."
    assert normalize(text, masks) == "<user> copied <file> from <host> for <name> at <name>."
    assert registry_entries(tmp_path / "absent.yaml") == ([], [])
    bad = tmp_path / "bad.yaml"
    bad.write_text("namespaces:\n  exam-1: {usernames: jdoe}\n", encoding="utf-8")
    assert "usernames" in registry_entries(bad)[1][0]
    bad.write_text("scenarios: []\n", encoding="utf-8")
    assert "namespaces" in registry_entries(bad)[1][0]


def test_a_registered_name_stays_out_of_a_structural_host_name() -> None:
    """`db-07.northwind.example` is one domain, not `<host> . <name> .example`."""
    masks = registry_masks([("<name>", "Northwind"), ("<host>", "db-07")])
    assert normalize("Backups on db-07.northwind.example failed", masks) == (
        "backups on <domain> failed"
    )
    assert normalize("mail northwind@db-07.northwind.example", masks) == "mail <email>"
    assert normalize("see https://northwind.example/db-07", masks) == "see <url>"
    # Standing alone, and before a full stop, the same values are masked.
    assert normalize("Northwind restored db-07.", masks) == "<name> restored <host>."


def test_registered_names_are_masked_whole_never_word_by_word() -> None:
    masks = registry_masks([("<name>", "Summit Network Services")])
    text = "The network services team at Summit Network Services reviewed the network."
    assert normalize(text, masks) == "the network services team at <name> reviewed the network."


def test_the_registry_masks_are_used_by_the_gate(tmp_path: Path) -> None:
    """The command reads `usernames` from the registry, not only people and organizations."""

    def story(exam: str, number: int, user: str, last: str) -> dict[str, Any]:
        stem = (
            f"Analysts confirm that {user} reused a password. {user} then signed in from home, "
            f"and {user} opened the shared drive. Later {user} mailed the quarterly report. "
            f"Finally {user} asked the help desk to unlock the account."
        )
        return item(exam, number, stem, ["Reset it", "Ignore it", "Wait", last])

    write_pack(tmp_path, "exam-1", [story("exam-1", 1, "qzx7", "Archive it")])
    write_pack(tmp_path, "exam-2", [story("exam-2", 2, "mvk3", "Archive them")])
    roots = [str(tmp_path / "exam-1"), str(tmp_path / "exam-2")]
    assert run_cli(tmp_path, *roots).returncode == 0  # the two user names keep them apart
    _scenarios(tmp_path / "registry.yaml", usernames=["qzx7", "mvk3"])
    assert run_cli(tmp_path, *roots).returncode == 1


# -- similarity --------------------------------------------------------------------------------


def test_pair_differing_only_in_addresses_numbers_and_names_fails(tmp_path: Path) -> None:
    write_pack(tmp_path, "exam-1", [seeded("exam-1", 1, **FIRST)])
    write_pack(tmp_path, "exam-2", [seeded("exam-2", 1, **SECOND)])
    (finding,) = scan([tmp_path / "exam-1", tmp_path / "exam-2"])
    assert finding.score == 1.0  # every difference is a masked address, number, name or time
    result = run_cli(tmp_path, str(tmp_path / "exam-1"), str(tmp_path / "exam-2"))
    assert result.returncode == 1
    assert "exam-1-q01 <-> exam-2-q01" in result.stderr
    report = (tmp_path / "build" / "dupes.md").read_text(encoding="utf-8")
    assert "## Failing pairs" in report and "exam-1-q01" in report and "exam-2-q01" in report


def test_registered_names_in_prose_are_masked(tmp_path: Path) -> None:
    def story(exam: str, who: str, tool: str) -> dict[str, Any]:
        stem = (
            f"{who} notices that the mail gateway rejects messages and calls the help desk twice."
        )
        return item(exam, 1, stem, [f"Check {tool} first", "Reboot", "Wait", "Ignore it"])

    write_pack(tmp_path, "exam-1", [story("exam-1", "Marisol Vega", "the spam filter")])
    write_pack(tmp_path, "exam-2", [story("exam-2", "Dev Patel", "the spam filter")])
    roots = [tmp_path / "exam-1", tmp_path / "exam-2"]
    plain = scan(roots)
    masks = registry_masks([("<name>", "Marisol Vega"), ("<name>", "Dev Patel")])
    named = compare(load_bank(roots, [], masks, False).units)
    assert plain[0].score < 1.0 and named[0].score == 1.0


def test_unrelated_fixture_items_score_below_the_report_threshold() -> None:
    bank = load_bank([FIXTURES / "fx-mini"], [], None, False)
    by_id = {unit.id: unit for unit in bank.units}
    pairs = [
        ("fx-mini-q03", "fx-mini-q04"),
        ("fx-mini-q01", "fx-mini-q02"),
        ("fx-mini-q02", "fx-mini-q05"),
    ]
    for first, second in pairs:
        a, b = by_id[first], by_id[second]
        score = jaccard(
            shingles(a.context_words() + a.body_words()),
            shingles(b.context_words() + b.body_words()),
        )
        assert score < 0.5, (first, second, score)
        # Placeholder fixtures share their option wording, so the option check may list the pair,
        # but the similarity it carries stays low.
        listed = [f for f in compare(bank.units) if {f.a.id, f.b.id} == {first, second}]
        assert all(f.score < 0.5 and "similarity" not in f.failing(0.7) for f in listed)


def test_items_of_one_set_are_not_flagged_for_their_shared_stimulus(tmp_path: Path) -> None:
    stimulus = {
        "id": "exam-1-s01",
        "exam": "exam-1",
        "title": "Shared log",
        "kind": "log",
        "blocks": [
            {
                "type": "log",
                "rows": [{"n": i, "text": f"event {i} on the shared system"} for i in range(1, 30)],
            }
        ],
    }
    ref = {"ref": "exam-1-s01"}
    items = [
        item(
            "exam-1",
            1,
            "Which entry shows the first failed login attempt?",
            ["Row one", "Row two", "Row three", "Row four"],
            stimulus=ref,
            set_id="exam-1-s01",
            lo="2.1.A",
        ),
        item(
            "exam-1",
            2,
            "Why would an analyst forward these records to the auditing team?",
            ["For evidence", "For speed", "For cost", "For fun"],
            stimulus=ref,
            set_id="exam-1-s01",
            lo="2.1.B",
        ),
    ]
    write_pack(tmp_path, "exam-1", items, stimuli=[stimulus])
    assert scan([tmp_path / "exam-1"]) == []
    # The same stimulus under two different stems in different exams is reuse: compared in full.
    other = [
        dict(
            items[1],
            id="exam-2-q01",
            exam="exam-2",
            number=1,
            set_id="exam-2-s01",
            stimulus={"ref": "exam-2-s01"},
        )
    ]
    write_pack(tmp_path, "exam-2", other, stimuli=[dict(stimulus, id="exam-2-s01", exam="exam-2")])
    findings = scan([tmp_path / "exam-1", tmp_path / "exam-2"])
    assert any(
        {f.a.id, f.b.id} == {"exam-1-q02", "exam-2-q01"} and f.score >= 0.7 for f in findings
    )


# -- option sets -------------------------------------------------------------------------------


def test_same_options_in_a_different_order_fail_the_option_check(tmp_path: Path) -> None:
    options = ["Phishing", "Smishing", "Vishing", "Pharming"]
    first = item("exam-1", 1, "Which term names a fraudulent text message campaign?", options)
    second = item(
        "exam-1",
        2,
        "A caller pretends to be the bank. What is this attack called?",
        options[::-1],
        key="C",
    )
    write_pack(tmp_path, "exam-1", [first, second])
    (finding,) = scan([tmp_path / "exam-1"])
    assert finding.options_equal and finding.score < 0.7
    assert finding.failing(0.7) == ["options"]
    result = run_cli(tmp_path, str(tmp_path / "exam-1"))
    assert result.returncode == 1 and "same option set" in result.stderr


def test_numeric_options_are_compared_on_their_raw_values(tmp_path: Path) -> None:
    """Masking would turn every port list into four `<n>`; those are told apart by raw value."""
    first = item(
        "exam-1",
        1,
        "Which port does the secure shell service use by default?",
        ["22", "80", "443", "3389"],
    )
    second = item(
        "exam-1",
        2,
        "Which port carries unencrypted mail submission traffic?",
        ["21", "25", "110", "143"],
    )
    third = item(
        "exam-1",
        3,
        "Name the default port for remote desktop sessions on Windows.",
        ["3389", "443", "80", "22"],
    )
    write_pack(tmp_path, "exam-1", [first, second, third])
    pairs = {(f.a.id, f.b.id) for f in scan([tmp_path / "exam-1"]) if f.options_equal}
    assert pairs == {("exam-1-q01", "exam-1-q03")}


def test_a_mixed_option_set_is_flagged_after_readdressing_and_reordering(tmp_path: Path) -> None:
    """Two addresses and two phrases: masking makes the addresses equal, so no raw fallback."""
    first = item(
        "exam-1",
        1,
        "Which rule stops the scan shown in the capture?",
        ["10.0.0.5", "10.0.0.6", "Block the outbound traffic", "Allow all inbound traffic"],
    )
    second = item(
        "exam-1",
        2,
        "Name the change that guests need on the wireless segment.",
        ["Allow all inbound traffic", "192.168.4.1", "Block the outbound traffic", "172.16.2.2"],
        key="B",
    )
    write_pack(tmp_path, "exam-1", [first, second])
    (finding,) = scan([tmp_path / "exam-1"])
    assert finding.options_equal and "options" in finding.failing(0.7)


def test_option_multiplicity_is_kept_when_comparing_option_sets(tmp_path: Path) -> None:
    """Three addresses and a phrase is not the set of one address and three phrases."""
    first = item(
        "exam-1",
        1,
        "Which entry belongs in the allow list for the new vendor?",
        ["10.0.0.5", "10.0.0.6", "10.0.0.7", "Block the outbound traffic"],
    )
    second = item(
        "exam-1",
        2,
        "Name the setting that guests need on the wireless segment.",
        ["10.1.1.1", *["Block the outbound traffic"] * 3],
        key="B",
    )
    write_pack(tmp_path, "exam-1", [first, second])
    assert [f for f in scan([tmp_path / "exam-1"]) if f.options_equal] == []


def test_unrelated_all_numeric_option_sets_are_not_flagged(tmp_path: Path) -> None:
    first = item("exam-1", 1, "Which port is the shell default?", ["22", "80", "443", "3389"])
    second = item("exam-1", 2, "Which port carries mail submission?", ["21", "25", "110", "143"])
    write_pack(tmp_path, "exam-1", [first, second])
    assert [f for f in scan([tmp_path / "exam-1"]) if f.options_equal] == []


# -- fingerprints ------------------------------------------------------------------------------


def test_same_lo_pair_equal_in_three_parts_fails(tmp_path: Path) -> None:
    same = ("compare-two", "concept-x", "log", "forward")
    items = [
        item(
            "exam-1",
            1,
            "Which control limits the impact of one stolen credential?",
            ["Segmentation", "Mirroring", "Caching", "Paging"],
            fingerprint=same,
        ),
        item(
            "exam-1",
            2,
            "What does a hash comparison reveal about a downloaded file?",
            ["Integrity", "Latency", "Origin", "Size"],
            fingerprint=("compare-two", "concept-y", "log", "forward"),
        ),
        item(
            "exam-1",
            3,
            "How does a salt change stored password digests?",
            ["Unique digests", "Shorter digests", "Reversible digests", "Larger keys"],
            fingerprint=("compare-two", "concept-z", "log", "reverse"),
        ),
        item(
            "exam-1",
            4,
            "Which record shows who approved the change request?",
            ["Ticket history", "Cache", "Swap", "Spool"],
            fingerprint=("compare-two", "concept-x", "log", "forward"),
            lo="2.1.D",
        ),
    ]
    write_pack(tmp_path, "exam-1", items)
    findings = {(f.a.id, f.b.id): f for f in scan([tmp_path / "exam-1"])}
    assert set(findings) == {("exam-1-q01", "exam-1-q02")}
    hit = findings[("exam-1-q01", "exam-1-q02")]
    assert hit.fingerprint_equal == ["task_shape", "evidence_kind", "direction"]
    assert hit.failing(0.7) == ["fingerprint"] and hit.fingerprint_lo == "2.1.C"
    # q03 has two equal parts with q01 and q04 shares three parts but sits in another LO.
    assert run_cli(tmp_path, str(tmp_path / "exam-1")).returncode == 1


# -- cross-bank mode ---------------------------------------------------------------------------


def test_drill_items_are_compared_against_exam_items(tmp_path: Path) -> None:
    write_pack(tmp_path, "exam-1", [seeded("exam-1", 1, **FIRST)])
    drills = tmp_path / "drills"
    write_pack(drills, "drill-1", [seeded("drill-1", 1, **SECOND)])
    findings = scan([tmp_path / "exam-1"], [drills])
    assert [sorted((f.a.bank, f.b.bank)) for f in findings] == [["drill", "exam"]]
    result = run_cli(tmp_path, str(tmp_path / "exam-1"), "--drills", str(drills))
    assert result.returncode == 1
    assert run_cli(tmp_path, str(tmp_path / "exam-1")).returncode == 0  # no drills named


def test_item_bank_field_overrides_the_directory(tmp_path: Path) -> None:
    data = seeded("exam-1", 1, **FIRST)
    data["bank"] = "drill"
    write_pack(tmp_path, "exam-1", [data])
    assert load_bank([tmp_path / "exam-1"], [], None, False).units[0].bank == "drill"


# -- FRQ parts ---------------------------------------------------------------------------------


def test_frq_parts_are_compared_across_exams() -> None:
    bank = load_bank([FIXTURES / "fx-mini", FIXTURES / "fx-full"], [], None, False)
    parts = [unit for unit in bank.units if unit.kind == "frq-part"]
    # The ids carry the part label the exam uses (`apcy.validate.part_label`): B.ii, not b-ii.
    assert {unit.id for unit in parts} >= {"fx-mini-frq-A", "fx-mini-frq-B", "fx-full-frq-B.ii"}
    assert not any("frq-b-ii" in unit.id for unit in parts)
    findings = compare(bank.units)
    assert any(f.a.kind == "frq-part" and f.b.kind == "frq-part" for f in findings)


# -- waivers -----------------------------------------------------------------------------------


def _three_way(tmp_path: Path) -> list[Path]:
    third = {
        "host": "dc-09",
        "n": "7",
        "user": "carol",
        "ip": "192.0.2.77",
        "ts": "2026-07-01 01:02:03",
    }
    write_pack(tmp_path, "exam-1", [seeded("exam-1", 1, **FIRST)])
    write_pack(tmp_path, "exam-2", [seeded("exam-2", 1, **SECOND)])
    write_pack(tmp_path, "exam-3", [seeded("exam-3", 1, **third)])
    return [tmp_path / name for name in ("exam-1", "exam-2", "exam-3")]


def test_a_waiver_suppresses_exactly_its_pair(tmp_path: Path) -> None:
    roots = _three_way(tmp_path)
    args = [str(root) for root in roots]
    assert run_cli(tmp_path, *args).stderr.count("FAIL ") == 3
    (tmp_path / "waivers.yaml").write_text(
        yaml.safe_dump(
            {
                "schema_version": 1,
                "waivers": [
                    {"pair": ["exam-2-q01", "exam-1-q01"], "reason": "Same story on purpose."}
                ],
            }
        ),
        encoding="utf-8",
    )
    result = run_cli(tmp_path, *args)
    assert result.returncode == 1
    assert result.stderr.count("FAIL ") == 2
    assert "exam-1-q01 <-> exam-2-q01" not in result.stderr
    report = (tmp_path / "build" / "dupes.md").read_text(encoding="utf-8")
    assert "waived: Same story on purpose." in report
    assert "## Waived pairs\n\n### `exam-1-q01` and `exam-2-q01`" in report


def test_waivers_covering_every_pair_pass(tmp_path: Path) -> None:
    roots = _three_way(tmp_path)
    pairs = [
        ["exam-1-q01", "exam-2-q01"],
        ["exam-1-q01", "exam-3-q01"],
        ["exam-2-q01", "exam-3-q01"],
    ]
    (tmp_path / "waivers.yaml").write_text(
        yaml.safe_dump(
            {"schema_version": 1, "waivers": [{"pair": p, "reason": "ok"} for p in pairs]}
        ),
        encoding="utf-8",
    )
    assert run_cli(tmp_path, *[str(r) for r in roots]).returncode == 0


@pytest.mark.parametrize(
    "entry",
    [
        {"pair": ["a", "b"]},
        {"pair": ["a", "b"], "reason": ""},
        {"pair": ["a", "b"], "reason": "   "},
        {"pair": ["a", "b"], "reason": "\u200b"},
        {"pair": ["a", "b"], "reason": " \u200b\u200d\u2060\ufeff "},
        {"pair": ["a", "b"], "reason": "..."},
        {"pair": ["a", "b"], "reason": 3},
        {"pair": ["a"], "reason": "x"},
        {"pair": ["a", "a"], "reason": "x"},
        {"pair": ["a", "b"], "reason": "x", "extra": 1},
    ],
)
def test_invalid_waivers_are_errors_and_waive_nothing(
    tmp_path: Path, entry: dict[str, Any]
) -> None:
    path = tmp_path / "w.yaml"
    path.write_text(yaml.safe_dump({"schema_version": 1, "waivers": [entry]}), encoding="utf-8")
    waivers, errors = load_waivers(path)
    assert waivers == [] and len(errors) == 1


def test_a_reason_with_a_letter_or_digit_is_accepted(tmp_path: Path) -> None:
    path = tmp_path / "w.yaml"
    entry = {"pair": ["a", "b"], "reason": "\u200bSame story, reviewed in A3.12.\u200b"}
    path.write_text(yaml.safe_dump({"schema_version": 1, "waivers": [entry]}), encoding="utf-8")
    waivers, errors = load_waivers(path)
    assert errors == [] and len(waivers) == 1


def test_a_zero_width_reason_keeps_the_gate_red(tmp_path: Path) -> None:
    roots = _three_way(tmp_path)
    pairs = [
        ["exam-1-q01", "exam-2-q01"],
        ["exam-1-q01", "exam-3-q01"],
        ["exam-2-q01", "exam-3-q01"],
    ]
    (tmp_path / "waivers.yaml").write_text(
        yaml.safe_dump(
            {"schema_version": 1, "waivers": [{"pair": p, "reason": "\u200b"} for p in pairs]}
        ),
        encoding="utf-8",
    )
    result = run_cli(tmp_path, *[str(r) for r in roots])
    assert result.returncode == 1 and result.stderr.count("FAIL ") == 3
    assert "non-empty reason" in result.stderr


def test_an_empty_reason_keeps_the_gate_red(tmp_path: Path) -> None:
    roots = _three_way(tmp_path)
    pairs = [
        ["exam-1-q01", "exam-2-q01"],
        ["exam-1-q01", "exam-3-q01"],
        ["exam-2-q01", "exam-3-q01"],
    ]
    (tmp_path / "waivers.yaml").write_text(
        yaml.safe_dump(
            {"schema_version": 1, "waivers": [{"pair": p, "reason": ""} for p in pairs]}
        ),
        encoding="utf-8",
    )
    result = run_cli(tmp_path, *[str(r) for r in roots])
    assert result.returncode == 1 and "non-empty reason" in result.stderr


def test_duplicate_waiver_pairs_and_stale_waivers(tmp_path: Path) -> None:
    path = tmp_path / "w.yaml"
    path.write_text(
        yaml.safe_dump(
            {
                "schema_version": 1,
                "waivers": [
                    {"pair": ["a", "b"], "reason": "first"},
                    {"pair": ["b", "a"], "reason": "second"},
                ],
            }
        ),
        encoding="utf-8",
    )
    waivers, errors = load_waivers(path)
    assert len(waivers) == 1 and "already waived" in errors[0]
    assert load_waivers(tmp_path / "missing.yaml") == ([], [])
    write_pack(tmp_path, "exam-1", [seeded("exam-1", 1, **FIRST)])
    result = run_cli(tmp_path, str(tmp_path / "exam-1"), "--waivers", str(path))
    assert "matches no failing pair" in result.stdout


# -- leaks -------------------------------------------------------------------------------------


def _leak_pack(tmp_path: Path, stimulus_text: str) -> Path:
    key = "Rotate the exposed signing certificate"
    stimulus = {
        "id": "exam-1-s01",
        "exam": "exam-1",
        "title": "Ticket notes",
        "kind": "scenario",
        "blocks": para(stimulus_text),
    }
    items = [
        item(
            "exam-1",
            1,
            "What remediation closes the exposure described in the incident review?",
            [key, "Mute the alert channel", "Archive the old tickets", "Resize the storage volume"],
            explanation="Replacing the credential invalidates anything an intruder copied earlier.",
        ),
        item(
            "exam-1",
            2,
            "Which team receives the quarterly dashboards?",
            ["Finance partners", "Facilities staff", "Legal counsel", "Procurement leads"],
            stimulus={"ref": "exam-1-s01"},
            set_id="exam-1-s01",
            lo="3.1.A",
        ),
        item(
            "exam-1",
            3,
            "Which backup tier is copied offsite every night?",
            ["Cold archive", "Warm cache", "Hot standby", "Local spool"],
            lo="4.2.B",
        ),
    ]
    return write_pack(tmp_path, "exam-1", items, stimuli=[stimulus])


def test_a_stimulus_that_states_another_items_key_is_listed(tmp_path: Path) -> None:
    pack = _leak_pack(
        tmp_path,
        "The engineer wrote that the team should rotate the exposed signing certificate today.",
    )
    assert run_cli(tmp_path, str(pack)).returncode == 0  # report only
    leaks = (tmp_path / "build" / "leaks.md").read_text(encoding="utf-8")
    assert "| `exam-1-q01` | key | `exam-1-q02` stimulus |" in leaks
    assert "q03" not in leaks  # the unrelated item is not listed


def test_an_unrelated_stimulus_leaks_nothing(tmp_path: Path) -> None:
    pack = _leak_pack(
        tmp_path, "The quarterly review lists staffing numbers for the regional offices."
    )
    assert run_cli(tmp_path, str(pack)).returncode == 0
    leaks = (tmp_path / "build" / "leaks.md").read_text(encoding="utf-8")
    assert "Candidates: 0" in leaks


def test_explanation_phrases_and_frq_text_are_searched(tmp_path: Path) -> None:
    phrase = "replacing the credential invalidates anything an intruder copied earlier"
    pack = _leak_pack(tmp_path, "Quiet quarter.")
    frq = {
        "schema_version": 1,
        "exam": "exam-1",
        "title": "FRQ",
        "device": "review",
        "sources": [
            {
                "id": "S1",
                "title": "Notes",
                "kind": "scenario",
                "blocks": para(f"Remember: {phrase}."),
            }
        ],
        "parts": [
            {
                "part": "A",
                "sub": None,
                "verb": "Describe",
                "prompt": para("Describe one risk."),
                "lo": ["1.1.A"],
                "evidence_rows": [],
            }
        ],
    }
    (pack / "frq.yaml").write_text(yaml.safe_dump(frq, sort_keys=False), encoding="utf-8")
    bank = load_bank([pack], [], None, False)
    leaks = find_leaks(bank)
    hit = [leak for leak in leaks if leak.what == "explanation"]
    assert [(x.source, x.target, x.where) for x in hit] == [("exam-1-q01", "FRQ", "FRQ source S1")]
    assert hit[0].phrase == phrase


def test_a_shared_stimulus_is_not_a_leak(tmp_path: Path) -> None:
    stimulus = {
        "id": "exam-1-s01",
        "exam": "exam-1",
        "title": "Notes",
        "kind": "scenario",
        "blocks": para("The team should rotate the exposed signing certificate today."),
    }
    ref = {"ref": "exam-1-s01"}
    items = [
        item(
            "exam-1",
            1,
            "What remediation applies?",
            [
                "Rotate the exposed signing certificate",
                "Mute alerts",
                "Archive tickets",
                "Resize disks",
            ],
            stimulus=ref,
            set_id="exam-1-s01",
        ),
        item(
            "exam-1",
            2,
            "Who approves the change?",
            ["Change board", "Facilities", "Finance", "Legal"],
            stimulus=ref,
            set_id="exam-1-s01",
            lo="3.1.A",
        ),
    ]
    pack = write_pack(tmp_path, "exam-1", items, stimuli=[stimulus])
    assert find_leaks(load_bank([pack], [], None, False)) == []


def _frq_record(prompt_b_ii: str) -> dict[str, Any]:
    def part(label: str, sub: str | None, prompt: str) -> dict[str, Any]:
        return {
            "part": label,
            "sub": sub,
            "verb": "Describe",
            "prompt": para(prompt),
            "lo": ["1.1.A"],
            "evidence_rows": [],
        }

    return {
        "schema_version": 1,
        "exam": "exam-1",
        "title": "FRQ",
        "device": "review",
        "sources": [],
        "parts": [
            part("A", None, "Describe one risk of the described design."),
            part("B", "i", "Explain one control that lowers the first risk."),
            part("B", "ii", prompt_b_ii),
        ],
    }


def test_frq_unit_ids_use_the_part_label(tmp_path: Path) -> None:
    pack = _leak_pack(tmp_path, "Quiet quarter.")
    frq = _frq_record("Justify the control by naming a trade-off it introduces.")
    (pack / "frq.yaml").write_text(yaml.safe_dump(frq, sort_keys=False), encoding="utf-8")
    bank = load_bank([pack], [], None, False)
    parts = sorted(unit.id for unit in bank.units if unit.kind == "frq-part")
    assert parts == ["exam-1-frq-A", "exam-1-frq-B.i", "exam-1-frq-B.ii"]


def test_a_waiver_names_an_frq_part_by_its_label(tmp_path: Path) -> None:
    twin = _frq_record("Justify the control by naming a trade-off it introduces.")
    write_pack(tmp_path, "exam-1", [], frq=twin)
    write_pack(tmp_path, "exam-2", [], frq={**twin, "exam": "exam-2"})
    roots = [str(tmp_path / "exam-1"), str(tmp_path / "exam-2")]
    assert run_cli(tmp_path, *roots).returncode == 1
    pairs = [[f"exam-1-frq-{label}", f"exam-2-frq-{label}"] for label in ("A", "B.i", "B.ii")]
    (tmp_path / "waivers.yaml").write_text(
        yaml.safe_dump(
            {
                "schema_version": 1,
                "waivers": [{"pair": p, "reason": "Shared template."} for p in pairs],
            }
        ),
        encoding="utf-8",
    )
    assert run_cli(tmp_path, *roots).returncode == 0


def _keyed_pack(tmp_path: Path, key: str, other_stem: str) -> Path:
    first = item(
        "exam-1",
        1,
        "Which answer completes the statement that the reviewer asked about?",
        [key, "Isolate the affected host", "Replace the network cable", "Close the open ticket"],
    )
    second = item(
        "exam-1",
        2,
        other_stem,
        ["Rebuild the image", "Notify the owner", "Update the diagram", "Review the runbook"],
        lo="3.1.A",
    )
    return write_pack(tmp_path, "exam-1", [first, second])


def _leaks_of(pack: Path) -> list[tuple[str, str, str, str]]:
    leaks = find_leaks(load_bank([pack], [], None, False))
    return [(x.source, x.what, x.target, x.where) for x in leaks]


def test_a_single_word_key_is_searched(tmp_path: Path) -> None:
    pack = _keyed_pack(
        tmp_path, "Phishing", "A staff member reports a phishing campaign. What happens next?"
    )
    assert _leaks_of(pack) == [("exam-1-q01", "key", "exam-1-q02", "stem")]


@pytest.mark.parametrize(
    ("key", "stem"),
    [
        ("Spam", "A staff member reports spam. What happens next?"),  # under five letters
        ("Other", "A staff member reports another matter and other mail. What now?"),  # stop word
        ("443", "The scanner finds 443 open on the gateway. What happens next?"),  # numeric
        ("Phishing", "A staff member reports a campaign. What happens next?"),  # no mention
    ],
)
def test_single_word_keys_that_are_short_numeric_or_stop_words_are_not_searched(
    tmp_path: Path, key: str, stem: str
) -> None:
    assert _leaks_of(_keyed_pack(tmp_path, key, stem)) == []


def test_numeric_keys_are_searched_as_written_not_as_placeholders(tmp_path: Path) -> None:
    other_port = _keyed_pack(
        tmp_path / "a", "TCP port 443", "The scanner found tcp port 80 open. What happens next?"
    )
    assert _leaks_of(other_port) == []
    same_port = _keyed_pack(
        tmp_path / "b", "TCP port 443", "The scanner found tcp port 443 open. What happens next?"
    )
    assert _leaks_of(same_port) == [("exam-1-q01", "key", "exam-1-q02", "stem")]
    address = _keyed_pack(
        tmp_path / "c", "198.51.100.7", "Logs name the sender 198.51.100.7 twice. What now?"
    )
    assert _leaks_of(address) == [("exam-1-q01", "key", "exam-1-q02", "stem")]
    other_address = _keyed_pack(
        tmp_path / "d", "198.51.100.7", "Logs name the sender 203.0.113.50 twice. What now?"
    )
    assert _leaks_of(other_address) == []


def test_leaks_in_an_frq_part_name_the_part_label(tmp_path: Path) -> None:
    phrase = "replacing the credential invalidates anything an intruder copied earlier"
    pack = _leak_pack(tmp_path, "Quiet quarter.")
    frq = _frq_record(f"Remember that {phrase}.")
    (pack / "frq.yaml").write_text(yaml.safe_dump(frq, sort_keys=False), encoding="utf-8")
    hit = [x for x in find_leaks(load_bank([pack], [], None, False)) if x.what == "explanation"]
    assert [(x.target, x.where) for x in hit] == [("FRQ", "FRQ prompt B.ii")]


# -- MinHash index -----------------------------------------------------------------------------


def test_lsh_proposes_every_pair_at_the_fail_threshold() -> None:
    rng = random.Random(7)
    hasher = MinHasher()
    index = LshIndex()
    universe = [f"w{i}" for i in range(4000)]
    pairs = []
    for n in range(300):
        base = rng.sample(universe, 120)
        # 120 shared of 120 + 36 new = Jaccard 0.77 (kept 90 + 30 new on each side = 0.5 floor)
        other = base[:100] + rng.sample(universe, 20)
        left, right = frozenset(base), frozenset(other)
        assert jaccard(left, right) >= 0.7
        index.add(2 * n, hasher.signature(left))
        index.add(2 * n + 1, hasher.signature(right))
        pairs.append((2 * n, 2 * n + 1))
    proposed = index.candidate_pairs()
    assert all(pair in proposed for pair in pairs)


def test_signatures_are_deterministic() -> None:
    items = shingles("a b c d e f g h".split())
    assert MinHasher().signature(items) == MinHasher().signature(items)
    assert MinHasher().signature([]) == ()


def _unit(name: str, words: list[str], bank: str = "exam") -> Unit:
    return Unit(
        id=name,
        kind="item",
        exam=name,
        bank=bank,
        path=name,
        lo=(),
        fingerprint=None,
        group=None,
        context=[],
        body=[" ".join(words)],
        options=[],
        options_light=[],
    )


def test_a_pair_at_jaccard_one_half_that_minhash_misses_is_still_found() -> None:
    # Seed 515 gives two texts at exactly 0.5 (20 of 40 shingles shared) that the 42 bands of
    # three rows never put in one bucket: MinHash alone proposes one pair in 270 too few.
    long_text = [f"w515x{i}" for i in range(44)]
    short_text = long_text[:24]
    a, b = shingles(long_text), shingles(short_text)
    assert jaccard(a, b) == 0.5
    hasher, index = MinHasher(), LshIndex()
    index.add(0, hasher.signature(a))
    index.add(1, hasher.signature(b))
    assert (0, 1) not in index.candidate_pairs()  # the premise: MinHash alone misses it
    (finding,) = compare([_unit("first", long_text), _unit("second", short_text)])
    assert finding.score == 0.5 and finding.failing(0.7) == []


@pytest.mark.parametrize("cross_bank", [False, True])
def test_drill_exam_threshold_cannot_be_raised_or_waived(cross_bank: bool) -> None:
    words = [f"w515x{i}" for i in range(44)]
    pair = [_unit("exam", words), _unit("drill", words[:24], "drill")]
    (finding,) = compare(pair, report_at=0.9, fail_at=1, cross_bank=cross_bank)
    assert finding.score == 0.5
    waiver = Waiver(frozenset(("exam", "drill")), "Cannot waive cross-bank reuse")
    assert dupes_report.classify([finding], [waiver], 1).failing == [(finding, ["similarity"])]
    pair[0].bank = "drill"
    assert compare(pair)[0].failing(0.7) == []


def test_the_prefix_filter_proposes_every_pair_at_jaccard_one_half() -> None:
    rng = random.Random(3)
    universe = [f"g{i}" for i in range(150)]  # small, so many shingles are shared and ranked
    sets: list[frozenset[str]] = []
    wanted: set[tuple[int, int]] = set()
    for n in range(300):
        size = rng.randrange(2, 40)
        base = rng.sample(universe, size)
        if n % 2:  # the tightest case: a subset of half the size, Jaccard exactly 0.5
            other = base[: size // 2 or 1]
        else:  # two thirds shared and one third fresh, on both sides of 0.5
            keep = base[: min(size, -(-2 * size // 3) + rng.randrange(-1, 3))]
            fresh = [gram for gram in rng.sample(universe, size + 3) if gram not in base]
            other = [*keep, *fresh[: size - len(keep)]]
        left, right = frozenset(base), frozenset(other)
        sets += [left, right]
        if jaccard(left, right) >= 0.5:
            wanted.add((2 * n, 2 * n + 1))
    assert len(wanted) > 150
    proposed = set(prefix_pairs(sets))
    assert wanted <= proposed


def test_candidates_include_the_prefix_filter_for_pairs_in_one_group() -> None:
    long_text = [f"w515x{i}" for i in range(44)]
    short_text = long_text[:24]
    first, second = _unit("first", long_text), _unit("second", short_text)
    first.group = second.group = "exam:set"
    (finding,) = compare([first, second])
    assert finding.score == 0.5 and finding.similar_by == "body"


# -- scale -------------------------------------------------------------------------------------


def synthetic_bank(root: Path, count: int = 400) -> int:
    rng = random.Random(11)
    vocabulary = [
        f"{rng.choice('bcdfglmnprstvz')}{rng.choice('aeiou')}{rng.choice('bcdgklmnprst')}{i}x"
        for i in range(3000)
    ]
    words = lambda n: " ".join(rng.choices(vocabulary, k=n))  # noqa: E731
    exams = 8
    seeds = 0
    for exam_number in range(exams):
        exam = f"synth-{exam_number + 1}"
        items = []
        stimuli = []
        for number in range(1, count // exams + 1):
            n = exam_number * 1000 + number
            stimulus = None
            set_id = None
            if number % 4 == 0:
                set_id = f"{exam}-s{number:02d}"
                stimuli.append(
                    {
                        "id": set_id,
                        "exam": exam,
                        "title": words(3),
                        "kind": "scenario",
                        "blocks": para(words(70)),
                    }
                )
                stimulus = {"ref": set_id}
            items.append(
                item(
                    exam,
                    number,
                    words(32),
                    [words(8) for _ in range(4)],
                    lo=f"{1 + n % 5}.{1 + n % 4}.{'ABCDE'[n % 5]}",
                    fingerprint=(f"shape-{n}", f"concept-{n}", f"kind-{n % 3}", f"d{n % 2}"),
                    stimulus=stimulus,
                    set_id=set_id,
                    explanation=words(30),
                )
            )
        if exam_number == 0:
            twin = dict(items[0])
            twin["stem"] = items[1]["stem"]
            twin["options"] = items[1]["options"]
            items[0] = twin
            seeds += 1
        write_pack(root, exam, items, stimuli=stimuli)
    return seeds


def test_a_synthetic_bank_of_400_items_completes_in_under_60_seconds(tmp_path: Path) -> None:
    synthetic_bank(tmp_path / "bank")
    started = time.monotonic()
    code = dupes_main(
        [
            str(tmp_path / "bank"),
            "--out-dir",
            str(tmp_path / "build"),
            "--waivers",
            str(tmp_path / "none.yaml"),
            "--registry",
            str(tmp_path / "none.yaml"),
        ]
    )
    elapsed = time.monotonic() - started
    print(f"synthetic bank of 400 items: {elapsed:.1f}s")
    assert elapsed < 60
    assert code == 1  # the planted twin (q01 and q02 of synth-1) is found, nothing else is
    report = (tmp_path / "build" / "dupes.md").read_text(encoding="utf-8")
    assert "| items | 400 |" in report
    assert "| failing pairs | 1 |" in report and "`synth-1-q01` and `synth-1-q02`" in report


# -- command line -----------------------------------------------------------------------------


def _apcy(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "apcy.cli", *args],
        capture_output=True,
        text=True,
        check=False,
        cwd=cwd,
        env={"PYTHONPATH": str(Path("tools").resolve()), "PATH": ""},
    )


def test_the_cli_wires_dupes_through_configure_not_argv_sniffing() -> None:
    source = Path("tools/apcy/cli.py").read_text(encoding="utf-8")
    assert "sys.argv" not in source and "import sys" not in source
    assert "dupes.configure(" in source and "dupes.main(arguments)" in source
    result = _apcy("dupes", "--help")
    assert result.returncode == 0
    for flag in ("--drills", "--cross-bank", "--waivers", "--registry", "--out-dir", "--fail-at"):
        assert flag in result.stdout


def test_options_may_come_before_or_after_the_paths(tmp_path: Path) -> None:
    write_pack(tmp_path, "exam-1", [seeded("exam-1", 1, **FIRST)])
    write_pack(tmp_path, "exam-2", [seeded("exam-2", 1, **SECOND)])
    roots = [str(tmp_path / "exam-1"), str(tmp_path / "exam-2")]
    common = ["--waivers", str(tmp_path / "w.yaml"), "--registry", str(tmp_path / "r.yaml")]
    after = _apcy("dupes", *roots, "--out-dir", str(tmp_path / "after"), *common)
    before = _apcy("dupes", "--out-dir", str(tmp_path / "before"), *common, *roots)
    assert after.returncode == before.returncode == 1
    assert (tmp_path / "after" / "dupes.md").is_file()
    assert (tmp_path / "before" / "leaks.md").is_file()


def test_the_other_commands_are_not_affected_by_dupes_wiring() -> None:
    assert _apcy("--version").stdout.startswith("apcy ")
    assert _apcy("validate", "exams/fixtures", "schemas/samples").returncode == 0


def test_cross_bank_compares_drill_units_against_exam_units_only(tmp_path: Path) -> None:
    write_pack(tmp_path, "exam-1", [seeded("exam-1", 1, **FIRST), seeded("exam-1", 2, **SECOND)])
    drills = tmp_path / "drills"
    write_pack(drills, "drill-1", [seeded("drill-1", 3, **SECOND)])
    exam = str(tmp_path / "exam-1")
    everything = run_cli(tmp_path, exam, "--drills", str(drills))
    assert everything.stderr.count("FAIL ") == 3
    crossing = run_cli(tmp_path, exam, "--drills", str(drills), "--cross-bank")
    assert crossing.returncode == 1 and crossing.stderr.count("FAIL ") == 2
    assert "exam-1-q01 <-> exam-1-q02" not in crossing.stderr
    assert "drill-1-q03" in crossing.stderr
    # No drills, nothing to cross: the duplicate inside the exam bank is out of scope.
    assert run_cli(tmp_path, exam, "--cross-bank").returncode == 0


# -- reports and docs --------------------------------------------------------------------------


def test_the_detailed_pair_sections_are_capped(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert dupes_report.DETAIL_LIMIT == 200
    monkeypatch.setattr(dupes_report, "DETAIL_LIMIT", 3)
    items = [seeded("exam-1", number, **FIRST) for number in range(1, 6)]  # ten failing pairs
    write_pack(tmp_path, "exam-1", items)
    code = dupes_main(
        [
            str(tmp_path / "exam-1"),
            "--out-dir",
            str(tmp_path / "build"),
            "--waivers",
            str(tmp_path / "none.yaml"),
            "--registry",
            str(tmp_path / "none.yaml"),
        ]
    )
    assert code == 1
    report = (tmp_path / "build" / "dupes.md").read_text(encoding="utf-8")
    assert "| failing pairs | 10 |" in report
    assert report.count("### `") == 3
    assert "... and 7 more failing pairs" in report
    assert "Their scores run from 1.000 to 1.000." in report


def test_no_type_ignore_comments_remain_in_the_dupes_tool() -> None:
    sources = [*Path("tools/apcy/dupes").glob("*.py"), Path("tools/apcy/cli.py")]
    assert sources and not [p for p in sources if "type: ignore" in p.read_text(encoding="utf-8")]


def test_the_dupes_gate_and_its_artifact_are_documented_in_ci_docs() -> None:
    docs = Path("docs/ci.md").read_text(encoding="utf-8")
    workflow = Path(".github/workflows/dupes.yml").read_text(encoding="utf-8")
    assert "name: Dupes gate" in workflow and "name: dupes-${{ github.sha }}" in workflow
    assert "`Dupes gate`" in docs and ".github/workflows/dupes.yml" in docs
    assert "dupes-<commit SHA>" in docs and "build/dupes.md" in docs and "build/leaks.md" in docs


# -- repository --------------------------------------------------------------------------------


def test_the_gate_is_registered_and_the_repository_passes(tmp_path: Path) -> None:
    gates = Path("registry/gates.txt").read_text(encoding="utf-8").splitlines()
    assert "uv run apcy dupes" in gates
    # Reports go outside the checkout, which other tests read while this one runs.
    assert dupes_main(["--out-dir", str(tmp_path)]) == 0
    assert (tmp_path / "dupes.md").is_file() and (tmp_path / "leaks.md").is_file()


def test_the_shipped_waiver_file_is_valid() -> None:
    path = Path("registry/dupe-waivers.yaml")
    assert path.is_file()
    _, errors = load_waivers(path)
    assert errors == []


def _dupes_references(app: Path) -> list[Path]:
    # Build-time schema parity tests legitimately invoke apcy validate.
    reference = re.compile(r"""\bapcy[\s./\\'",]+dupes\b|\b(?:dupes|leaks)\.md\b""")
    matches = []
    for root, dirs, files in os.walk(app):
        dirs[:] = [d for d in dirs if d not in {"node_modules", "dist", "target", "gen"}]
        for name in files:
            path = Path(root) / name
            if path.suffix in {".ts", ".tsx", ".js", ".mjs", ".json", ".rs", ".toml"}:
                if reference.search(path.read_text(encoding="utf-8")):
                    matches.append(path)
    return matches


def test_dupes_stays_out_of_the_app() -> None:
    assert _dupes_references(Path("app")) == []


def test_app_scan_distinguishes_authoring_tools_from_parity_checks(tmp_path: Path) -> None:
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules/vendor.js").write_text("apcy dupes")
    source = tmp_path / "loader.ts"
    source.write_text("spawn('uv', ['run', 'apcy', 'validate'])")
    assert _dupes_references(tmp_path) == []
    for reference in ("apcy dupes", "'apcy', 'dupes'", "apcy.dupes", "dupes.md", "leaks.md"):
        source.write_text(reference)
        assert _dupes_references(tmp_path) == [source]


@pytest.mark.parametrize(
    "flags",
    [
        ["--report-at", "0.8"],
        ["--report-at", "nan"],
        ["--fail-at", "inf"],
        ["--report-at", "-0.1"],
        ["--fail-at", "1.1"],
    ],
)
def test_invalid_thresholds_fail_before_comparison(tmp_path: Path, flags: list[str]) -> None:
    result = run_cli(tmp_path, *flags)
    assert result.returncode == 2 and "--report-at <= --fail-at" in result.stderr


def test_missing_explicit_drills_fail_even_with_default_exam_roots(tmp_path: Path) -> None:
    result = run_cli(tmp_path, "--cross-bank", "--drills", str(tmp_path / "misspelling"))
    assert result.returncode == 1 and "misspelling: no such file" in result.stderr


def test_different_types_of_placeholders_preserve_option_collisions(tmp_path: Path) -> None:
    first = item(
        "exam-1", 1, "Which resource should be moved?", ["one.test", "a.txt", "web-03", "192.0.2.1"]
    )
    second = item(
        "exam-1", 2, "Identify the logged asset.", ["198.51.100.1", "web-04", "b.txt", "two.test"]
    )
    write_pack(tmp_path, "exam-1", [first, second])
    (finding,) = scan([tmp_path / "exam-1"])
    assert finding.options_equal and "options" in finding.failing(0.7)


def _options_equal(tmp_path: Path, name: str, one: list[str], two: list[str]) -> bool:
    folder = tmp_path / name
    folder.mkdir()
    write_pack(
        folder,
        "exam-1",
        [item("exam-1", 1, "Which value is correct?", one), item("exam-1", 2, "Name it.", two)],
    )
    return any(f.options_equal for f in scan([folder / "exam-1"]))


@pytest.mark.parametrize(
    ("one", "two"),
    [
        (["-25", "-11", "3", "7"], ["-42", "-18", "18", "42"]),  # other magnitudes
        (["-25", "-11", "3", "7"], ["25", "11", "3", "7"]),  # no negative value
        (["-25", "-11", "3", "7"], ["-3", "25", "11", "7"]),  # one negative value
        (["-25", "-11", "3", "7"], ["-7", "-3", "11", "25"]),  # the negatives are others
        (["-25", "-11", "3", "7"], ["-25", "11", "-3", "7"]),  # two negatives, swapped signs
        (
            ["\\(-25\\)", "\\(-11\\)", "\\(3\\)", "\\(7\\)"],
            ["\\(25\\)", "\\(11\\)", "\\(3\\)", "\\(7\\)"],
        ),
        (  # a space after a unary minus in math does not detach the sign
            ["\\(- 25\\)", "\\(31\\)", "\\(43\\)", "\\(71\\)"],
            ["\\(25\\)", "\\(31\\)", "\\(43\\)", "\\(71\\)"],
        ),
        (  # a decimal with no leading zero keeps its sign
            ["-.5", "1.7", "3.1", "4.3"],
            [".5", "1.7", "3.1", "4.3"],
        ),
    ],
)
def test_numeric_options_with_other_signs_are_not_the_same_set(
    tmp_path: Path, one: list[str], two: list[str]
) -> None:
    """`-<n>, -<n>, <n>, <n>` is a set masking has emptied of what tells options apart, like four
    `<n>`: the raw comparison keeps each sign, so the same magnitudes with other signs differ."""
    assert not _options_equal(tmp_path, "pair", one, two)


@pytest.mark.parametrize(
    "copy",
    [
        ["7", "3", "-11", "-25"],  # reordered
        ["\u221225", "\u221211", "3", "7"],  # the minus glyph
        ["-25", "-11", "3", "7"],  # as written
        ["\\(-25\\)", "\\(- 11\\)", "\\(3\\)", "\\(7\\)"],  # spaced unary minus
    ],
)
def test_a_true_copy_of_a_signed_option_set_is_still_found(tmp_path: Path, copy: list[str]) -> None:
    assert _options_equal(tmp_path, "copy", ["-25", "-11", "3", "7"], copy)


@pytest.mark.parametrize(
    ("one", "two"),
    [
        (
            ["\\(- 25\\)", "\\(31\\)", "\\(43\\)", "\\(71\\)"],
            ["\\(-25\\)", "\\(31\\)", "\\(43\\)", "\\(71\\)"],
        ),
        (["- 25", "31", "43", "71"], ["\u221225", "31", "43", "71"]),
    ],
)
def test_the_same_signed_numbers_written_differently_are_one_set(
    tmp_path: Path, one: list[str], two: list[str]
) -> None:
    assert _options_equal(tmp_path, "same", one, two)
