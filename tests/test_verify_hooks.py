"""Regression tests for the recipe hooks of `apcy verify`: each reads a printed item built here
from text, so the question's wording is part of the test."""

from __future__ import annotations

import hashlib
from typing import Any

import pytest
from apcy.verify import registry, runner
from apcy.verify.helpers import addresses as addr
from apcy.verify.helpers import firewall as fw
from apcy.verify.helpers import hashes as hs
from apcy.verify.helpers import keys as ky
from apcy.verify.helpers import logs as lg
from apcy.verify.helpers import permissions as perm
from apcy.verify.items import Option, ParsedItem, parse_item

Inline = str | list[Any]


def paragraph(text: Inline) -> dict[str, Any]:
    return {"type": "paragraph", "text": text}


def make(
    stem: Inline,
    options: list[str],
    stimulus: list[dict[str, Any]] | None = None,
) -> ParsedItem:
    """A printed item: one stem paragraph, optional stimulus blocks, four text options."""
    assert len(options) == 4
    return ParsedItem(
        "t-q01",
        1,
        (paragraph(stem),),
        tuple(stimulus or ()),
        tuple(
            Option(label, text, (paragraph(text),))
            for label, text in zip("ABCD", options, strict=True)
        ),
    )


def run(name: str, item: ParsedItem) -> list[bool]:
    return registry.normalize_result(registry.lookup(name)(item))


def code(text: str) -> dict[str, str]:
    return {"code": text}


def log_block(*rows: str) -> dict[str, Any]:
    return {"type": "log", "rows": [{"n": n, "text": text} for n, text in enumerate(rows, 1)]}


# ---------------------------------------------------------------------------
# keys: the purpose comes from the operation asked about (blocker 1) and a symmetric stem
# that also talks about public or private keys is a finding (item 11)
# ---------------------------------------------------------------------------

KEY_OPTIONS = ["Alice's public key", "Bob's private key", "Bob's public key", "Alice's private key"]


def test_decrypting_a_signed_and_encrypted_message_uses_the_receivers_private_key() -> None:
    stem = "Alice signs and encrypts a message to Bob; which key does Bob use to decrypt?"
    assert run("keys.which-key", make(stem, KEY_OPTIONS)) == [False, True, False, False]


def test_encrypting_for_confidentiality_uses_the_receivers_public_key() -> None:
    stem = "Alice signs and encrypts a message to Bob. Which key encrypts it for confidentiality?"
    assert run("keys.which-key", make(stem, KEY_OPTIONS)) == [False, False, True, False]


def test_signing_and_verifying_use_the_senders_pair_even_when_the_message_is_encrypted() -> None:
    both = "Alice signs and encrypts a message to Bob. "
    sign = make(both + "Which key signs it?", KEY_OPTIONS)
    verify = make(both + "Which key does Bob use to verify the signature?", KEY_OPTIONS)
    assert run("keys.which-key", sign) == [False, False, False, True]
    assert run("keys.which-key", verify) == [True, False, False, False]


@pytest.mark.parametrize(
    "stem",
    [
        "Alice signs and encrypts a message to Bob. Which key decrypts the signature?",
        "Alice signs a message to Bob. Which key does Bob use to decrypt it?",
        "Alice signs and encrypts a message to Bob. Which key signs and encrypts it?",
    ],
)
def test_ambiguous_key_questions_are_findings(stem: str) -> None:
    with pytest.raises(ky.KeyFlowError, match="ambiguous"):
        run("keys.which-key", make(stem, KEY_OPTIONS))


@pytest.mark.parametrize(
    "stem",
    [
        "Alice and Bob use a symmetric session key, and Alice sends it to Bob under Bob's "
        "public key. Which key encrypts the session key?",
        "In a hybrid scheme Alice sends a message to Bob with a symmetric key wrapped by an "
        "asymmetric key pair. Which key decrypts the message?",
    ],
)
def test_symmetric_stem_with_public_private_wording_is_a_finding(stem: str) -> None:
    with pytest.raises(ky.KeyFlowError, match="mixes symmetric"):
        run("keys.which-key", make(stem, KEY_OPTIONS))


def test_a_purely_symmetric_stem_still_selects_the_shared_key() -> None:
    stem = "Alice sends a message to Bob using symmetric encryption. Which key decrypts it?"
    options = ["Bob's private key", "the shared secret key", "Bob's public key", "Alice's key"]
    assert run("keys.which-key", make(stem, options)) == [False, True, False, False]


# ---------------------------------------------------------------------------
# logs
# ---------------------------------------------------------------------------

AUTH = log_block(
    "Feb 17 18:47:00 gallery sshd[1]: Failed password for root from 203.0.113.9 port 1 ssh2",
    "Feb 17 18:47:10 gallery sshd[1]: Failed password for admin from 203.0.113.9 port 2 ssh2",
    "Feb 17 18:47:20 gallery sshd[1]: Failed password for root from 203.0.113.9 port 3 ssh2",
    "Feb 17 18:47:30 gallery sshd[1]: Failed password for root from 203.0.113.9 port 4 ssh2",
    "Feb 17 18:47:31 gallery sshd[1]: Failed password for root from 203.0.113.9 port 5 ssh2",
    "Feb 17 18:47:45 gallery sshd[1]: Failed password for root from 203.0.113.9 port 6 ssh2",
)
COUNTS = ["2", "3", "4", "6"]


def count_stem(window: str) -> list[Any]:
    return ["How many rows contain ", code("Failed password"), window]


def test_a_between_window_counts_inside_the_window() -> None:
    stem = count_stem(" between 18:47:10 and 18:47:30, ends included?")
    assert run("logs.count-matching", make(stem, COUNTS, [AUTH])) == [False, True, False, False]


@pytest.mark.parametrize(
    "window",
    [
        " from 18:47:10 through 18:47:30 inclusive?",
        " after 18:47:10?",
        " before 18:47:30?",
        " in the first 30 seconds?",
        " on 2026-02-17?",
        " between 18:47:10 and 18:47:30 and again between 18:47:40 and 18:47:50?",
    ],
)
def test_a_time_constraint_the_hook_does_not_read_is_a_finding(window: str) -> None:
    with pytest.raises(lg.LogError, match="time constraint|more than one"):
        run("logs.count-matching", make(count_stem(window), COUNTS, [AUTH]))


def test_a_clock_time_inside_the_pattern_is_not_a_time_constraint() -> None:
    stem = ["How many rows contain ", code("18:47:1"), "?"]
    rows = log_block(
        "Feb 17 18:47:10 h sshd[1]: Failed password for root from 1.2.3.4",
        "Feb 17 18:47:11 h sshd[1]: Failed password for root from 1.2.3.4",
        "Feb 17 18:47:20 h sshd[1]: Failed password for root from 1.2.3.4",
    )
    assert run("logs.count-matching", make(stem, ["1", "2", "3", "4"], [rows])) == [
        False,
        True,
        False,
        False,
    ]


def test_a_window_needs_one_day_and_one_zone() -> None:
    rows = log_block(
        "Feb 17 18:47:10 h sshd[1]: Failed password for root from 1.2.3.4",
        "Feb 18 18:47:20 h sshd[1]: Failed password for root from 1.2.3.4",
    )
    stem = count_stem(" between 18:47:00 and 18:47:30?")
    with pytest.raises(lg.LogError, match="more than one day"):
        run("logs.count-matching", make(stem, COUNTS, [rows]))


def test_options_must_be_complete_non_negative_numbers() -> None:
    stem = count_stem(" between 18:47:10 and 18:47:30, ends included?")
    # "-3" is not 3: a negative number is readable but never the count
    options = ["-3", "3", "4", "2"]
    assert run("logs.count-matching", make(stem, options, [AUTH])) == [False, True, False, False]


@pytest.mark.parametrize("text", ["three", "about 3", "3 rows", "3.5", ""])
def test_an_option_that_is_not_a_number_is_a_finding(text: str) -> None:
    stem = count_stem(" between 18:47:10 and 18:47:30, ends included?")
    with pytest.raises(lg.LogError, match="option B cannot be read as a whole number"):
        run("logs.count-matching", make(stem, ["2", text, "4", "6"], [AUTH]))


WEB = log_block(
    '[17/Feb/2026:18:47:06] "GET /a HTTP/1.1" 404 120',
    '[17/Feb/2026:18:47:07] "GET /b HTTP/1.1" 200 404',
    '[17/Feb/2026:18:47:08] "GET /c HTTP/1.1" 404 -',
    '[17/Feb/2026:18:47:09] "GET /d HTTP/1.1" 500 300',
)


def test_a_bare_pattern_is_a_substring_and_counts_the_byte_count_404_too() -> None:
    bare = make(["How many rows contain ", code("404"), "?"], ["1", "2", "3", "4"], [WEB])
    assert run("logs.count-matching", bare) == [False, False, True, False]  # the trap: 3, not 2


def test_a_field_qualified_pattern_matches_the_field_only() -> None:
    stem = ["How many requests have ", code("status=404"), "?"]
    assert run("logs.count-matching", make(stem, ["1", "2", "3", "4"], [WEB])) == [
        False,
        True,
        False,
        False,
    ]
    by_bytes = ["How many requests have ", code("bytes=404"), "?"]
    assert run("logs.count-matching", make(by_bytes, ["1", "2", "3", "4"], [WEB])) == [
        True,
        False,
        False,
        False,
    ]


def test_a_field_no_row_carries_is_a_finding() -> None:
    stem = ["How many requests have ", code("verdict=BLOCK"), "?"]
    with pytest.raises(lg.LogError, match="no row carries the field"):
        run("logs.count-matching", make(stem, ["1", "2", "3", "4"], [WEB]))


def test_count_status_counts_the_status_only() -> None:
    stem = ["How many responses had status ", code("404"), "?"]
    assert run("logs.count-status", make(stem, ["1", "2", "3", "4"], [WEB])) == [
        False,
        True,
        False,
        False,
    ]


def test_count_status_reads_combined_rows_and_a_window() -> None:
    rows = log_block(
        '1 - 203.0.113.88 - kiosk [17/Feb/2026:18:47:06 +0000] "GET /a HTTP/2" 404 404 "-" "x"',
        '2 - 203.0.113.88 - kiosk [17/Feb/2026:18:47:07 +0000] "-" 404 0 "-" "x"',
        '3 - 203.0.113.88 - kiosk [17/Feb/2026:18:47:09 +0000] "GET /c HTTP/2" 404 5 "-" "404"',
        '4 - 203.0.113.88 - kiosk [17/Feb/2026:18:47:10 +0000] "GET /d HTTP/2" 200 404 "-" "x"',
    )
    stem = ["How many responses had status ", code("404"), " between 18:47:07 and 18:47:10?"]
    assert run("logs.count-status", make(stem, ["1", "2", "3", "4"], [rows])) == [
        False,
        True,
        False,
        False,
    ]


def test_count_status_needs_web_rows() -> None:
    stem = ["How many responses had status ", code("404"), "?"]
    with pytest.raises(lg.LogError):
        run("logs.count-status", make(stem, ["1", "2", "3", "4"], [AUTH]))


def test_top_source_and_account_options_must_be_readable() -> None:
    stem = ["Which address has the most rows containing ", code("Failed password"), "?"]
    good = ["198.51.100.1", "203.0.113.9", "192.0.2.1", "10.0.0.1"]
    assert run("logs.top-source", make(stem, good, [AUTH])) == [False, True, False, False]
    for bad in ("203.0.113.032", "the scanner", "999.1.1.1"):
        with pytest.raises(lg.LogError, match="option C"):
            run("logs.top-source", make(stem, [*good[:2], bad, good[3]], [AUTH]))
    who = ["Which account has the most rows containing ", code("Failed password"), "?"]
    assert run("logs.top-account", make(who, ["admin", "root", "guest", "kiosk"], [AUTH])) == [
        False,
        True,
        False,
        False,
    ]
    with pytest.raises(lg.LogError, match="option B cannot be read as an account"):
        run("logs.top-account", make(who, ["admin", "the root account", "guest", "kiosk"], [AUTH]))


def test_top_account_ignores_words_after_for_that_are_not_accounts() -> None:
    rows = log_block(
        "Feb 17 18:47:00 h sshd[1]: waiting for connection from 203.0.113.9",
        "Feb 17 18:47:01 h sshd[1]: waiting for connection from 203.0.113.9",
        "Feb 17 18:47:02 h sshd[1]: Failed password for root from 203.0.113.9 port 4 ssh2",
        "Feb 17 18:47:03 h sshd[1]: Failed password for invalid user guest from 203.0.113.9 port 5",
        "Feb 17 18:47:04 h sshd[1]: Failed password for root from 203.0.113.9 port 6 ssh2",
    )
    stem = ["Which account appears in the most rows?"]
    options = ["connection", "root", "guest", "waiting"]
    assert run("logs.top-account", make(stem, options, [rows])) == [False, True, False, False]


ROWS = log_block(
    "Feb 17 18:47:00 gallery systemd[1]: Started inventory refresh.",
    "Feb 17 18:47:01 gallery systemd[1]: Started inventory refresh.",
    "Feb 17 18:47:02 gallery sshd[2]: Accepted password for kiosk from 198.51.100.7 port 4",
)


def test_row_containing_names_the_row_that_holds_the_text() -> None:
    stem = ["Which row contains ", code("Accepted password"), "?"]
    assert run("logs.row-containing", make(stem, ["1", "2", "3", "Row 4"], [ROWS])) == [
        False,
        False,
        True,
        False,
    ]
    quoted = 'Which row contains the text "Accepted password"?'
    assert run("logs.row-containing", make(quoted, ["1", "2", "Row 3", "4"], [ROWS])) == [
        False,
        False,
        True,
        False,
    ]


def test_row_containing_options_and_text_must_be_readable() -> None:
    stem = ["Which row contains ", code("Accepted password"), "?"]
    with pytest.raises(lg.LogError, match="option C"):
        run("logs.row-containing", make(stem, ["1", "2", "three", "4"], [ROWS]))
    with pytest.raises(lg.LogError, match="exactly once"):
        run("logs.row-containing", make("Which row contains it?", ["1", "2", "3", "4"], [ROWS]))


# ---------------------------------------------------------------------------
# hashes
# ---------------------------------------------------------------------------


def sha(name: str, text: str) -> str:
    return hashlib.new(name, text.encode()).hexdigest()


def digest_options(name: str, right: str) -> list[str]:
    return [sha(name, "abd"), sha(name, right), sha("sha1", right) * 2, "0" * hs.hex_length(name)]


def test_real_digest_with_the_algorithm_and_the_input_both_in_code() -> None:
    stem = ["What is the ", code("SHA-256"), " digest of ", code("abc"), "?"]
    options = digest_options("sha256", "abc")
    assert run("hashes.real-digest", make(stem, options)) == [False, True, False, False]


def test_real_digest_with_the_algorithm_in_prose_is_unchanged() -> None:
    stem = ["What is the SHA-256 digest of ", code("abc"), "?"]
    options = digest_options("sha256", "abc")
    assert run("hashes.real-digest", make(stem, options)) == [False, True, False, False]


def test_an_algorithm_name_inside_the_input_is_part_of_the_input() -> None:
    stem = ["What is the SHA-256 digest of ", code("md5 sum"), "?"]
    options = digest_options("sha256", "md5 sum")
    assert run("hashes.real-digest", make(stem, options)) == [False, True, False, False]


@pytest.mark.parametrize(
    "stem",
    [
        ["What is the ", code("SHA-256"), " digest of ", code("abc"), " or ", code("abd"), "?"],
        ["What is the ", code("SHA-256"), " digest?"],
        ["What is the digest of ", code("abc"), "?"],
        ["What is the SHA-256 or MD5 digest of ", code("abc"), "?"],
        ["What is the ", code("SHA-256"), " digest of ", code("MD5"), "?"],
    ],
)
def test_an_ambiguous_real_digest_stem_is_a_finding(stem: list[Any]) -> None:
    with pytest.raises(hs.HashError):
        run("hashes.real-digest", make(stem, digest_options("sha256", "abc")))


# ---------------------------------------------------------------------------
# firewall
# ---------------------------------------------------------------------------


def rules_table(*rows: list[str]) -> dict[str, Any]:
    columns: list[Any] = ["Rule", "Action", "Direction", "Protocol", "Port", "Source"]
    return {"type": "table", "columns": columns, "rows": [list(row) for row in rows]}


PACKETS = [
    "Inbound TCP port 22 from 198.51.100.7",
    "Inbound UDP port 22 from 198.51.100.7",
    "Inbound TCP port 80 from 198.51.100.7",
    "Outbound TCP port 22 from 198.51.100.7",
]


@pytest.mark.parametrize("protocol", ["Any", "ANY", "*", "all"])
def test_any_and_star_mean_all_protocols(protocol: str) -> None:
    table = rules_table(
        ["1", "Deny", "Inbound", protocol, "22", "ALL"],
        ["2", "Allow", "Inbound", "ALL", "ALL", "ALL"],
    )
    stem = "Which packet is blocked?"
    options = [PACKETS[0], PACKETS[1], PACKETS[2], "Inbound ICMP from 198.51.100.7"]
    assert run("firewall.packet-denied", make(stem, options, [table])) == [True, True, False, False]
    lines = fw.parse_rule_lines(f"1 Deny Inbound {protocol} 22 ALL\n2 Allow Inbound TCP ALL ALL")
    packet = fw.parse_packet("Inbound TCP port 22 from 198.51.100.7")
    assert fw.evaluate(lines, packet).action == "deny"


@pytest.mark.parametrize("protocol", ["SCTP", "GRE", "TCP/UDP", "6"])
def test_a_protocol_outside_tcp_udp_icmp_all_is_rejected(protocol: str) -> None:
    with pytest.raises(fw.FirewallError, match="protocol"):
        fw.make_rule(1, "Allow", "Inbound", protocol, 22, "ALL")
    with pytest.raises(fw.FirewallError, match="protocol"):
        fw.make_packet("Inbound", protocol, 22, "198.51.100.7")
    with pytest.raises(fw.FirewallError, match="protocol"):
        fw.parse_rule_lines(f"1 Allow Inbound {protocol} 22 ALL")


def test_an_option_the_hook_cannot_read_is_a_finding() -> None:
    table = rules_table(["1", "Allow", "Inbound", "TCP", "22", "ALL"])
    options = [PACKETS[0], "Let the SSH traffic in", PACKETS[2], PACKETS[1]]
    with pytest.raises(fw.FirewallError, match="option B cannot be read as a packet"):
        run("firewall.packet-allowed", make("Which packet is allowed?", options, [table]))
    gre = [PACKETS[0], "Inbound GRE port 22 from 198.51.100.7", PACKETS[2], PACKETS[1]]
    with pytest.raises(fw.FirewallError, match="option B cannot be read as a packet"):
        run("firewall.packet-allowed", make("Which packet is allowed?", gre, [table]))


def test_matching_rule_options_must_be_readable() -> None:
    table = rules_table(
        ["1", "Deny", "Inbound", "TCP", "23", "ALL"], ["2", "Allow", "Inbound", "TCP", "22", "ALL"]
    )
    stem = "Which rule decides Inbound TCP port 22 from 198.51.100.7?"
    ok = ["Rule 1", "Rule 2", "No rule: implicit deny", "Rule 3"]
    assert run("firewall.matching-rule", make(stem, ok, [table])) == [False, True, False, False]
    for bad in ("Rule three", "three", "the SSH rule"):
        with pytest.raises(fw.FirewallError, match="option D cannot be read"):
            run("firewall.matching-rule", make(stem, [*ok[:3], bad], [table]))


def test_a_rule_table_with_a_bad_cell_names_the_cell_instead_of_hiding_it() -> None:
    table = rules_table(["1", "Allow", "Inbound", "SCTP", "22", "ALL"])
    with pytest.raises(fw.FirewallError, match="protocol must be"):
        run("firewall.packet-allowed", make("Which packet is allowed?", PACKETS, [table]))


def test_packet_ports_outside_0_65535_are_rejected() -> None:
    for port in (65536, 70000, -1):
        with pytest.raises(fw.FirewallError, match="port"):
            fw.make_packet("Inbound", "TCP", port, "198.51.100.7")
    with pytest.raises(fw.FirewallError, match="port"):
        fw.parse_packet("Inbound TCP port 70000 from 198.51.100.7")
    assert fw.make_packet("Inbound", "TCP", 65535, "198.51.100.7").port == 65535


def test_a_short_table_row_is_a_firewall_error() -> None:
    columns = ["Rule", "Action", "Direction", "Protocol", "Port", "Source"]
    with pytest.raises(fw.FirewallError, match="row 2 has 3 cell"):
        fw.parse_rule_table(
            columns,
            [["1", "Allow", "Inbound", "TCP", "22", "ALL"], ["2", "Deny", "Inbound"]],
        )


def test_an_emphasised_rule_header_still_reads_as_a_rule_table() -> None:
    table = rules_table(["1", "Allow", "Inbound", "TCP", "22", "ALL"])
    table["columns"][0] = [{"em": "Rule"}]
    item = make("Which packet is allowed?", PACKETS, [table])
    assert item.tables()[0].columns[0] == "Rule"
    assert "Rule | Action" in item.stimulus_text
    assert run("firewall.packet-allowed", item) == [True, False, False, False]


# ---------------------------------------------------------------------------
# permissions
# ---------------------------------------------------------------------------


def chmod_item(stem: Inline, options: list[str], *blocks: dict[str, Any]) -> ParsedItem:
    return make(stem, options, list(blocks))


def listing(text: str) -> dict[str, Any]:
    return {"type": "code", "text": text}


def test_a_date_or_a_size_is_not_the_starting_mode() -> None:
    stem = [
        "The file notes.txt (1024 bytes, saved in 2026) has mode ",
        code("640"),
        ". What is its mode after ",
        code("chmod g+w notes.txt"),
        "?",
    ]
    options = ["rw-r-----", "rw-rw----", "rw-rw-r--", "rwxrw----"]
    assert run("permissions.chmod-result", make(stem, options)) == [False, True, False, False]


def test_a_bare_octal_in_prose_is_not_a_mode() -> None:
    stem = ["notes.txt is 640 bytes. What is its mode after ", code("chmod g+w notes.txt"), "?"]
    with pytest.raises(perm.ChmodError, match="no starting mode"):
        run("permissions.chmod-result", make(stem, ["rw-r-----"] * 4))


def test_after_the_word_mode_a_bare_octal_is_accepted() -> None:
    stem = "A file with mode 640 is changed by chmod g+w notes.txt. What is the new mode?"
    options = ["rw-r-----", "rw-rw----", "rw-rw-r--", "rwxrw----"]
    assert run("permissions.chmod-result", make(stem, options)) == [False, True, False, False]


def test_two_candidate_modes_is_a_finding() -> None:
    stem = [
        "A file has mode ",
        code("640"),
        " and its backup has mode ",
        code("755"),
        ". What is the mode after ",
        code("chmod g+w notes.txt"),
        "?",
    ]
    with pytest.raises(perm.ChmodError, match="2 possible starting modes"):
        run("permissions.chmod-result", make(stem, ["rw-r-----"] * 4))
    two_listings = listing("-rw-r----- 1 u g 1024 Dec 12 2026 a\n-rwxr-xr-x 1 u g 9 Dec 12 2026 b")
    with pytest.raises(perm.ChmodError, match="2 different starting listings"):
        run(
            "permissions.chmod-result",
            chmod_item(
                ["After ", code("chmod g+w a"), " what is a's mode?"], ["rw-"] * 4, two_listings
            ),
        )


def test_the_listing_wins_over_dates_and_sizes() -> None:
    stem = ["What is the mode after ", code("chmod g+w notes.txt"), "?"]
    block = listing("-rw-r----- 1 root root 1024 Dec 12 2026 notes.txt")
    options = ["-rw-r-----", "-rw-rw----", "-rw-rw-r--", "-rwxrw----"]
    assert run("permissions.chmod-result", chmod_item(stem, options, block)) == [
        False,
        True,
        False,
        False,
    ]


def test_the_chmod_argument_is_not_a_starting_mode() -> None:
    stem = ["A file has mode ", code("640"), ". What is the mode after ", code("chmod 755 f"), "?"]
    options = ["rw-r-----", "rwxr-xr-x", "rw-rw-r--", "rwxrw----"]
    assert run("permissions.chmod-result", make(stem, options)) == [False, True, False, False]


def test_a_minus_w_argument_is_a_mode_not_a_flag() -> None:
    block = listing("-rw-rw-rw- 1 root root 12 Feb 17 18:40 notes.txt")
    stem = ["What is the mode after ", code("chmod -w notes.txt"), "?"]
    # umask 022 protects group and other write, so only the owner loses it
    options = ["-r--r--r--", "-r--rw-rw-", "-rw-r--r--", "----------"]
    assert run("permissions.chmod-result", chmod_item(stem, options, block)) == [
        False,
        True,
        False,
        False,
    ]


@pytest.mark.parametrize("flags", ["-R ", "-v ", "-c ", "-f ", "-Rv ", "-R -v ", "--recursive "])
def test_known_chmod_flags_are_skipped(flags: str) -> None:
    block = listing("-rw-r----- 1 root root 12 Feb 17 18:40 notes.txt")
    stem = ["What is the mode after ", code(f"chmod {flags}g+w notes.txt"), "?"]
    options = ["-rw-r-----", "-rw-rw----", "-rw-rw-r--", "-rwxrw----"]
    assert run("permissions.chmod-result", chmod_item(stem, options, block))[1] is True


# ---------------------------------------------------------------------------
# addresses
# ---------------------------------------------------------------------------


def test_address_options_must_be_readable_addresses() -> None:
    stem = ["Which address is inside ", code("198.51.100.64/26"), "?"]
    good = ["198.51.100.63", "198.51.100.128", "198.51.100.170", "198.51.100.127"]
    assert run("addresses.in-network", make(stem, good)) == [False, False, False, True]
    for bad in ("three", "203.0.113.032", "999.1.1.1", "198.51.100.1 and 198.51.100.2"):
        with pytest.raises(addr.AddressError, match="option C"):
            run("addresses.in-network", make(stem, [*good[:2], bad, good[3]]))
        with pytest.raises(addr.AddressError, match="option C"):
            run("addresses.outside-network", make(stem, [*good[:2], bad, good[3]]))


# ---------------------------------------------------------------------------
# items: unresolved stimulus references and inline table headers
# ---------------------------------------------------------------------------


def test_an_unresolved_stimulus_reference_is_rejected() -> None:
    record = {
        "id": "x-q01",
        "number": 1,
        "stem": [paragraph("?")],
        "stimulus": {"ref": "x-s99"},
        "options": {label: [paragraph("a")] for label in "ABCD"},
        "key": "A",
        "verification": {"kind": "computed", "hook": "addresses.in-network"},
    }
    with pytest.raises(ValueError, match="missing stimulus 'x-s99'"):
        parse_item(record, {})
    status, message = runner.check_item(record, {"x-s01": {"blocks": []}})
    assert status == runner.FAILED and "x-q01" in message and "missing stimulus" in message
