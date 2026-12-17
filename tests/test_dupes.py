"""`apcy dupes`: normalization, similarity, option sets, fingerprints, waivers, leaks, scale."""

from __future__ import annotations

import random
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import pytest
import yaml
from apcy.dupes import main as dupes_main
from apcy.dupes import registry_names
from apcy.dupes.bank import load_bank
from apcy.dupes.checks import Finding, compare, find_leaks
from apcy.dupes.minhash import LshIndex, MinHasher, jaccard, shingles
from apcy.dupes.normalize import name_pattern, normalize
from apcy.dupes.waivers import load_waivers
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
        ("logins for alice from <ip>", "logins for <name> from <ip>"),
        ("Will the sam database mark it?", "will the sam database mark it?"),
    ],
)
def test_normalization_masks_volatile_details(text: str, expected: str) -> None:
    assert normalize(text) == expected


def test_registry_names_are_dropped_case_insensitively() -> None:
    pattern = name_pattern(["Northwind Traders", "Alice Chen"])
    assert normalize("northwind traders hired ALICE; Chen left", pattern) == (
        "<name> hired <name> ; <name> left"
    )


def test_registry_names_come_from_name_lists(tmp_path: Path) -> None:
    path = tmp_path / "scenarios.yaml"
    path.write_text(
        yaml.safe_dump(
            {
                "scenarios": [
                    {"id": "sc-1", "cast": ["Marisol Vega", "Dev Patel"], "title": "Not a name"},
                    {"id": "sc-2", "organizations": [{"name": "Harborlight Clinic"}]},
                ]
            }
        ),
        encoding="utf-8",
    )
    names, errors = registry_names(path)
    assert errors == []
    assert set(names) == {"Marisol Vega", "Dev Patel", "Harborlight Clinic"}
    assert registry_names(tmp_path / "absent.yaml") == ([], [])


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
    pattern = name_pattern(["Marisol Vega", "Dev Patel"])
    named = compare(load_bank(roots, [], pattern, False).units)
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
    assert {unit.id for unit in parts} >= {"fx-mini-frq-a", "fx-mini-frq-b", "fx-full-frq-b-ii"}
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


# -- repository --------------------------------------------------------------------------------


def test_the_gate_is_registered_and_the_repository_passes() -> None:
    gates = Path("registry/gates.txt").read_text(encoding="utf-8").splitlines()
    assert "uv run apcy dupes" in gates
    assert dupes_main([]) == 0
    assert Path("build/dupes.md").is_file() and Path("build/leaks.md").is_file()


def test_the_shipped_waiver_file_is_valid() -> None:
    waivers, errors = load_waivers(Path("registry/dupe-waivers.yaml"))
    assert errors == [] and waivers == []


def test_dupes_stays_out_of_the_app() -> None:
    sources = "".join(
        path.read_text(encoding="utf-8")
        for path in Path("app").rglob("*")
        if path.is_file() and path.suffix in {".ts", ".tsx", ".js", ".json", ".rs", ".toml"}
    )
    assert not re.search(r"apcy|dupes\.md", sources)
