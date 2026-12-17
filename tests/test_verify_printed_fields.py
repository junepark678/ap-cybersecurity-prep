"""Regression tests for review of the key verifier (#6): fields the hooks read from the printed
question must be read exactly, and an ambiguous or unsupported field is a finding, never a pass."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
from apcy.verify import registry, runner
from apcy.verify.helpers import firewall as fw
from apcy.verify.helpers import permissions as perm
from apcy.verify.items import Option, ParsedItem
from helpers import FIXTURES, copy_fixture, edit_yaml


def make(
    stem: str | list[Any],
    options: list[str],
    stimulus: list[dict[str, Any]] | None = None,
) -> ParsedItem:
    assert len(options) == 4
    return ParsedItem(
        "t-q01",
        1,
        ({"type": "paragraph", "text": stem},),
        tuple(stimulus or ()),
        tuple(
            Option(label, text, ({"type": "paragraph", "text": text},))
            for label, text in zip("ABCD", options, strict=True)
        ),
    )


def run(name: str, item: ParsedItem) -> list[bool]:
    return registry.normalize_result(registry.lookup(name)(item))


def code(text: str) -> dict[str, str]:
    return {"code": text}


def listing(text: str) -> dict[str, Any]:
    return {"type": "code", "text": text}


def problems(result: runner.ExamResult) -> list[str]:
    return [*result.errors, *(o.message for o in result.outcomes if o.status == runner.FAILED)]


TABLE = {
    "type": "table",
    "columns": ["Rule", "Action", "Direction", "Protocol", "Port", "Source"],
    "rows": [
        ["1", "Allow", "Inbound", "TCP", "22", "198.51.100.0/24"],
        ["2", "Deny", "Inbound", "TCP", "23", "ALL"],
    ],
}


# ---------------------------------------------------------------------------
# firewall.matching-rule: the option's claim is read, not just its words
# ---------------------------------------------------------------------------


def test_no_rule_implicit_allow_is_not_the_answer_when_the_default_is_deny() -> None:
    stem = "Which rule decides Inbound UDP port 53 from 198.51.100.7?"
    options = ["Rule 1", "Rule 2", "No rule: implicit allow", "No rule: implicit deny"]
    assert run("firewall.matching-rule", make(stem, options, [TABLE])) == [
        False,
        False,
        False,
        True,
    ]


def test_a_key_on_implicit_allow_fails_the_runner() -> None:
    stem = "Which rule decides Inbound UDP port 53 from 198.51.100.7?"
    options = ["Rule 1", "Rule 2", "No rule: implicit allow", "Rule 3"]
    parsed = make(stem, options, [TABLE])
    registry._HOOKS["fx.implicit-allow"] = registry.lookup("firewall.matching-rule")
    try:
        message = runner.check_hook(parsed, "fx.implicit-allow", "C")
    finally:
        del registry._HOOKS["fx.implicit-allow"]
    assert message is not None and "no option satisfies" in message


@pytest.mark.parametrize(
    "bad",
    [
        "None",
        "Rule 1 (Allow)",
        "Rule 1 and Rule 2",
        "No rule matches, so allow",
        "implicit",
        "No rule: implicit deny, then log",
    ],
)
def test_matching_rule_options_with_extra_words_are_findings(bad: str) -> None:
    stem = "Which rule decides Inbound TCP port 22 from 198.51.100.7?"
    ok = ["Rule 1", "Rule 2", "No rule: implicit deny", "Rule 3"]
    with pytest.raises(fw.FirewallError, match="option D cannot be read"):
        run("firewall.matching-rule", make(stem, [*ok[:3], bad], [TABLE]))


@pytest.mark.parametrize(
    "text", ["No rule: implicit deny", "No rule matches: implicit deny", "Implicit deny."]
)
def test_the_readable_implicit_deny_spellings_still_work(text: str) -> None:
    stem = "Which rule decides Inbound UDP port 53 from 198.51.100.7?"
    got = run("firewall.matching-rule", make(stem, ["Rule 1", "Rule 2", "Rule 3", text], [TABLE]))
    assert got == [False, False, False, True]


# ---------------------------------------------------------------------------
# packets: an address or a port with anything appended is not that address
# ---------------------------------------------------------------------------


def test_fx_verify_q01_with_an_x_appended_to_the_keyed_address_fails(tmp_path: Path) -> None:
    root = copy_fixture(tmp_path, "fx-verify")
    assert problems(runner.verify_exam(root)) == []

    def change(data: dict[str, Any]) -> None:
        data["options"]["B"][0]["text"] = "Inbound UDP port 1000 from 203.0.113.63x"

    edit_yaml(root / "items" / "q01.yaml", change)
    found = problems(runner.verify_exam(root))
    assert len(found) == 1 and "fx-verify-q01" in found[0] and "option B" in found[0]


@pytest.mark.parametrize(
    "text",
    [
        "Inbound TCP port 22 from 198.51.100.7x",
        "Inbound TCP port 22x from 198.51.100.7",
        "Inbound TCP port 22 from 198.51.100.7 to 192.0.2.10x",
        "Inbound TCP port 22 from 198.51.100.7 only",
        "Packets: Inbound TCP port 22 from 198.51.100.7",
        "Inbound TCP port 22 from 198.51.100.7 and Inbound TCP port 80 from 198.51.100.8",
    ],
)
def test_a_packet_option_must_be_exactly_a_packet(text: str) -> None:
    options = [text, *["Inbound TCP port 80 from 198.51.100.7"] * 3]
    for name in ("firewall.packet-allowed", "firewall.packet-denied"):
        with pytest.raises(ValueError, match="option A cannot be read as a packet"):
            run(name, make("Which packet is allowed?", options, [TABLE]))


def test_a_packet_option_may_end_with_a_full_stop() -> None:
    options = ["Inbound TCP port 22 from 198.51.100.7."] + [
        "Inbound TCP port 80 from 192.0.2.1."
    ] * 3
    assert run("firewall.packet-allowed", make("Which packet is allowed?", options, [TABLE]))[0]


def test_the_packet_in_a_stem_is_read_exactly_and_must_be_the_only_one() -> None:
    with pytest.raises(ValueError):
        fw.parse_packet("A packet arrives: Inbound TCP port 22 from 198.51.100.7x. Which rule?")
    with pytest.raises(fw.FirewallError, match="more than one packet"):
        fw.parse_packet(
            "Inbound TCP port 22 from 198.51.100.7, then Outbound UDP port 53 from 192.0.2.1"
        )
    packet = fw.parse_packet("Inbound TCP port 22 from 203.0.113.9 to 192.0.2.10. Which rule?")
    assert str(packet.source) == "203.0.113.9" and str(packet.destination) == "192.0.2.10"


# ---------------------------------------------------------------------------
# chmod: the command line, the umask and the starting mode are read exactly
# ---------------------------------------------------------------------------


def chmod_options(*modes: str) -> list[str]:
    return list(modes)


def test_after_a_double_dash_the_next_word_is_the_mode() -> None:
    block = listing("-rw-r--r-- 1 root root 12 Feb 17 18:40 notes.txt")
    stem = ["What is the mode after ", code("chmod -- -w notes.txt"), "?"]
    options = ["-rw-r--r--", "-r--r--r--", "-rw-rw-r--", "----------"]
    assert run("permissions.chmod-result", make(stem, options, [block])) == [
        False,
        True,
        False,
        False,
    ]


def test_a_double_dash_with_flags_before_it() -> None:
    block = listing("-rw-r--r-- 1 root root 12 Feb 17 18:40 notes.txt")
    stem = ["After ", code("chmod -R -- -w notes.txt"), " what is the mode?"]
    options = ["-rw-r--r--", "-r--r--r--", "-rw-rw-r--", "----------"]
    assert run("permissions.chmod-result", make(stem, options, [block]))[1] is True


def test_chmod_with_only_a_double_dash_and_no_mode_is_a_finding() -> None:
    block = listing("-rw-r--r-- 1 root root 12 Feb 17 18:40 notes.txt")
    stem = ["What is the mode after ", code("chmod --"), "?"]
    with pytest.raises(perm.ChmodError, match="no mode"):
        run("permissions.chmod-result", make(stem, ["-rw-r--r--"] * 4, [block]))


@pytest.mark.parametrize(
    "command", ["chmod --reference=other notes.txt", "chmod --no-such-flag g+w notes.txt"]
)
def test_an_unsupported_chmod_option_is_a_finding(command: str) -> None:
    block = listing("-rw-r--r-- 1 root root 12 Feb 17 18:40 notes.txt")
    stem = ["What is the mode after ", code(command), "?"]
    with pytest.raises(perm.ChmodError, match="not supported"):
        run("permissions.chmod-result", make(stem, ["-rw-r--r--"] * 4, [block]))


def test_two_chmod_commands_are_a_finding() -> None:
    block = listing("-rw-r--r-- 1 root root 12 Feb 17 18:40 notes.txt")
    stem = [
        "What is the mode after ",
        code("chmod g+w notes.txt"),
        " and then ",
        code("chmod o-r notes.txt"),
        "?",
    ]
    with pytest.raises(perm.ChmodError, match="2 chmod commands"):
        run("permissions.chmod-result", make(stem, ["-rw-r--r--"] * 4, [block]))


def test_a_printed_umask_000_lets_a_bare_minus_w_clear_every_write_bit() -> None:
    block = listing("-rw-rw-rw- 1 root root 12 Feb 17 18:40 notes.txt")
    stem = [
        "With ",
        code("umask 000"),
        " in effect, what is the mode after ",
        code("chmod -w notes.txt"),
        "?",
    ]
    options = ["-r--rw-rw-", "-r--r--r--", "-rw-r--r--", "----------"]
    assert run("permissions.chmod-result", make(stem, options, [block])) == [
        False,
        True,
        False,
        False,
    ]


@pytest.mark.parametrize("written", ["umask 000", "umask 0000", "umask is 000", "umask: 000"])
def test_umask_spellings(written: str) -> None:
    block = listing("-rw-rw-rw- 1 root root 12 Feb 17 18:40 notes.txt")
    stem = f"The shell has {written}. What is the mode after chmod -w notes.txt?"
    options = ["-r--rw-rw-", "-r--r--r--", "-rw-r--r--", "----------"]
    assert run("permissions.chmod-result", make(stem, options, [block]))[1] is True


def test_a_printed_umask_022_and_the_default_agree() -> None:
    block = listing("-rw-rw-rw- 1 root root 12 Feb 17 18:40 notes.txt")
    options = ["-r--rw-rw-", "-r--r--r--", "-rw-r--r--", "----------"]
    for stem in (
        "With umask 022, what is the mode after chmod -w notes.txt?",
        "What is the mode after chmod -w notes.txt?",
    ):
        assert run("permissions.chmod-result", make(stem, options, [block]))[0] is True


@pytest.mark.parametrize(
    ("stem", "message"),
    [
        ("With umask -S, what is the mode after chmod -w notes.txt?", "no octal value"),
        ("With umask u=rwx,g=rx, what is the mode after chmod -w notes.txt?", "no octal value"),
        ("With umask 099, what is the mode after chmod -w notes.txt?", "no octal value"),
        (
            "With umask 022, then umask 000, what is the mode after chmod -w notes.txt?",
            "2 different umasks",
        ),
    ],
)
def test_an_umask_that_cannot_be_read_exactly_is_a_finding(stem: str, message: str) -> None:
    block = listing("-rw-rw-rw- 1 root root 12 Feb 17 18:40 notes.txt")
    with pytest.raises(perm.ChmodError, match=message):
        run("permissions.chmod-result", make(stem, ["-r--r--r--"] * 4, [block]))


def test_an_inline_code_size_is_never_a_starting_mode() -> None:
    stem = [
        "The file is ",
        code("1024"),
        " bytes long. What is its mode after ",
        code("chmod g+w f"),
        "?",
    ]
    with pytest.raises(perm.ChmodError, match="no starting mode"):
        run("permissions.chmod-result", make(stem, ["rw-rw----"] * 4))


def test_an_inline_code_size_beside_a_real_mode_is_ignored() -> None:
    stem = [
        "The file is ",
        code("1024"),
        " bytes long and has mode ",
        code("640"),
        ". What is its mode after ",
        code("chmod g+w f"),
        "?",
    ]
    options = ["rw-r-----", "rw-rw----", "rw-rw-r--", "rwxrw----"]
    assert run("permissions.chmod-result", make(stem, options)) == [False, True, False, False]
    after = [
        "The file has mode ",
        code("640"),
        " and is ",
        code("1024"),
        " bytes long. After ",
        code("chmod g+w f"),
        "?",
    ]
    assert run("permissions.chmod-result", make(after, options)) == [False, True, False, False]


def test_a_size_that_follows_the_word_mode_is_still_not_a_mode() -> None:
    stem = "The mode 1024 bytes long file is changed by chmod g+w f. What is the mode?"
    with pytest.raises(perm.ChmodError, match="no starting mode"):
        run("permissions.chmod-result", make(stem, ["rw-rw----"] * 4))


def test_a_code_block_octal_must_be_a_line_of_its_own() -> None:
    options = ["rw-r-----", "rw-rw----", "rw-rw-r--", "rwxrw----"]
    stem = ["What is the mode after ", code("chmod g+w f"), "?"]
    assert run("permissions.chmod-result", make(stem, options, [listing("640")]))[1] is True
    with pytest.raises(perm.ChmodError, match="no starting mode"):
        run("permissions.chmod-result", make(stem, options, [listing("size 1024 bytes\nname f")]))


# ---------------------------------------------------------------------------
# the runner: a conceptual item must still resolve its shared stimulus
# ---------------------------------------------------------------------------


def test_removing_the_shared_stimulus_of_fx_mini_fails(tmp_path: Path) -> None:
    root = copy_fixture(tmp_path, "fx-mini")
    assert problems(runner.verify_exam(root)) == []
    (root / "stimuli" / "fx-mini-s01.yaml").unlink()
    found = problems(runner.verify_exam(root))
    assert found, "items q06, q07 and q08 refer to the removed stimulus"
    assert all("missing stimulus 'fx-mini-s01'" in message for message in found)
    assert {message.split(":")[0] for message in found} == {
        "fx-mini-q06",
        "fx-mini-q07",
        "fx-mini-q08",
    }
    result = subprocess.run(
        [sys.executable, "-m", "apcy.cli", "verify", str(root)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 1 and "missing stimulus" in result.stderr


def test_a_conceptual_item_with_an_unresolved_reference_is_failed_not_conceptual() -> None:
    record = {
        "id": "x-q01",
        "number": 1,
        "stem": [{"type": "paragraph", "text": "?"}],
        "stimulus": {"ref": "x-s99"},
        "options": {label: [{"type": "paragraph", "text": "a"}] for label in "ABCD"},
        "key": "A",
        "verification": {"kind": "none", "hook": "none"},
    }
    status, message = runner.check_item(record, {})
    assert status == runner.FAILED and "x-q01" in message and "missing stimulus" in message
    record["stimulus"] = None
    assert runner.check_item(record, {}) == (runner.CONCEPTUAL, "")


def test_the_fixtures_still_verify_after_the_stricter_reading() -> None:
    for name in ("fx-verify", "fx-mini", "fx-full"):
        assert problems(runner.verify_exam(FIXTURES / name)) == []
