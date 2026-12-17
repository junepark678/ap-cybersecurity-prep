"""Unit tests for the verification helper libraries (addresses, firewall, permissions, hashes,
logs, keys): normal cases plus edge cases for each."""

from __future__ import annotations

import os
import random
import re
import shutil
import subprocess
from datetime import datetime, time, timedelta, timezone
from pathlib import Path

import pytest
from apcy.verify.helpers import addresses as addr
from apcy.verify.helpers import firewall as fw
from apcy.verify.helpers import hashes as hs
from apcy.verify.helpers import keys as ky
from apcy.verify.helpers import logs as lg
from apcy.verify.helpers import permissions as perm

# ---------------------------------------------------------------------------
# addresses
# ---------------------------------------------------------------------------


def test_prefix_membership_normal_and_boundaries() -> None:
    assert addr.in_prefix("198.51.100.77", "198.51.100.0/24")
    assert addr.in_prefix("198.51.100.0", "198.51.100.0/24")  # network address
    assert addr.in_prefix("198.51.100.255", "198.51.100.0/24")  # last address
    assert not addr.in_prefix("198.51.101.0", "198.51.100.0/24")
    assert not addr.in_prefix("198.51.99.255", "198.51.100.0/24")


def test_prefix_edge_lengths_and_host_bits() -> None:
    assert addr.in_prefix("192.0.2.9", "192.0.2.9/32")
    assert not addr.in_prefix("192.0.2.10", "192.0.2.9/32")
    assert addr.in_prefix("8.8.8.8", "0.0.0.0/0")
    assert addr.in_prefix("192.0.2.200", "192.0.2.9/24")  # host bits are tolerated


def test_range_membership_includes_both_ends() -> None:
    assert addr.in_range("203.0.113.16", "203.0.113.16", "203.0.113.31")
    assert addr.in_range("203.0.113.31", "203.0.113.16", "203.0.113.31")
    assert not addr.in_range("203.0.113.32", "203.0.113.16", "203.0.113.31")
    assert not addr.in_range("203.0.113.15", "203.0.113.16", "203.0.113.31")


def test_spec_forms_all_short_range_and_spaces() -> None:
    assert addr.in_spec("10.1.2.3", "ALL") and addr.in_spec("::1", "all")
    short = addr.AddressSpec.parse("198.51.100.0 - 63")
    assert short.contains("198.51.100.63") and not short.contains("198.51.100.64")
    assert addr.AddressSpec.parse("198.51.100.0-198.51.100.63").contains("198.51.100.1")
    assert addr.AddressSpec.parse("198.51.100.0 – 198.51.100.63").contains("198.51.100.1")


def test_ipv6_and_mixed_families() -> None:
    assert addr.in_prefix("2001:db8::1", "2001:db8::/32")
    assert not addr.in_prefix("2001:db9::1", "2001:db8::/32")
    assert not addr.in_prefix("192.0.2.1", "2001:db8::/32")  # families never mix


@pytest.mark.parametrize(
    "bad", ["", "300.1.1.1", "192.0.2.0/33", "192.0.2.9 - 192.0.2.1", "192.0.2.1 - ::1", "a-b-c"]
)
def test_bad_specs_raise(bad: str) -> None:
    with pytest.raises(addr.AddressError):
        addr.AddressSpec.parse(bad)


def test_bad_address_raises() -> None:
    with pytest.raises(addr.AddressError):
        addr.in_prefix("192.0.2.256", "192.0.2.0/24")


def test_covers() -> None:
    wide, narrow = addr.AddressSpec.parse("10.0.0.0/8"), addr.AddressSpec.parse("10.1.0.0/16")
    assert wide.covers(narrow) and not narrow.covers(wide)
    assert addr.AddressSpec.parse("ALL").covers(narrow) and not narrow.covers(
        addr.AddressSpec.parse("ALL")
    )


# ---------------------------------------------------------------------------
# firewall
# ---------------------------------------------------------------------------


def rule(*cells: str) -> fw.Rule:
    return fw.make_rule(*cells)


RULES = [
    rule("1", "Allow", "Inbound", "TCP", "22", "198.51.100.0/24"),
    rule("2", "Deny", "Inbound", "TCP", "ALL", "ALL"),
    rule("3", "Allow", "Inbound", "TCP", "443", "ALL"),
    rule("4", "Allow", "Inbound", "UDP", "1000-1100", "203.0.113.0 - 203.0.113.63"),
]


def verdict(text: str, rules: list[fw.Rule] = RULES, default: str = "deny") -> fw.Verdict:
    return fw.evaluate(rules, fw.parse_packet(text), default)


def test_first_match_wins() -> None:
    result = verdict("Inbound TCP port 22 from 198.51.100.9")
    assert result.allowed and result.rule and result.rule.number == 1 and not result.implicit


def test_shadowed_rule_never_fires() -> None:
    # Rule 3 allows 443 but rule 2 denies all TCP first.
    result = verdict("Inbound TCP port 443 from 192.0.2.1")
    assert not result.allowed and result.rule and result.rule.number == 2
    assert fw.shadowed_rules(RULES) == {3: 2}


def test_implicit_final_deny_and_default_allow() -> None:
    result = verdict("Outbound TCP port 25 from 192.0.2.1")
    assert result.action == "deny" and result.rule is None and result.implicit
    assert verdict("Outbound TCP port 25 from 192.0.2.1", default="allow").allowed


def test_explicit_final_deny_is_a_rule_not_implicit() -> None:
    rules = [*RULES, rule("5", "Deny", "ALL", "ALL", "ALL", "ALL")]
    result = verdict("Outbound TCP port 25 from 192.0.2.1", rules)
    assert result.rule and result.rule.number == 5 and not result.implicit


def test_port_range_boundaries() -> None:
    inside = "Inbound UDP port {} from 203.0.113.5"
    assert not verdict(inside.format(999)).allowed
    assert verdict(inside.format(1000)).allowed
    assert verdict(inside.format(1100)).allowed
    assert not verdict(inside.format(1101)).allowed


def test_source_range_boundaries() -> None:
    packet = "Inbound UDP port 1050 from {}"
    assert verdict(packet.format("203.0.113.0")).allowed
    assert verdict(packet.format("203.0.113.63")).allowed
    assert not verdict(packet.format("203.0.113.64")).allowed


def test_direction_protocol_and_wildcards() -> None:
    assert not verdict("Outbound TCP port 22 from 198.51.100.9").allowed
    any_proto = [rule("1", "Allow", "Inbound", "ALL", "ALL", "ALL")]
    assert verdict("Inbound ICMP from 192.0.2.1", any_proto).allowed  # no port at all
    port_rule = [rule("1", "Allow", "Inbound", "ICMP", "80", "ALL")]
    assert not verdict("Inbound ICMP from 192.0.2.1", port_rule).allowed


def test_destination_constraint_needs_a_destination() -> None:
    rules = [rule("1", "Allow", "Inbound", "TCP", "80", "ALL", "192.0.2.80")]
    assert verdict("Inbound TCP port 80 from 1.2.3.4 to 192.0.2.80", rules).allowed
    assert not verdict("Inbound TCP port 80 from 1.2.3.4 to 192.0.2.81", rules).allowed
    with pytest.raises(fw.FirewallError, match="destination"):
        verdict("Inbound TCP port 80 from 1.2.3.4", rules)


def test_shadow_detection_with_ranges() -> None:
    wide = [
        rule("1", "Allow", "Inbound", "TCP", "20-30", "ALL"),
        rule("2", "Deny", "Inbound", "TCP", "22", "10.0.0.0/8"),
        rule("3", "Allow", "Inbound", "TCP", "31", "ALL"),
    ]
    assert fw.shadowed_rules(wide) == {2: 1}
    assert fw.shadowed_rules(list(reversed(wide[:2]))) == {}


def test_parse_rule_table_aliases_and_order_checks() -> None:
    parsed = fw.parse_rule_table(
        ["#", "Action", "Direction", "Protocol", "Port", "Source", "Destination"],
        [["1", "allow", "inbound", "tcp", "22", "ALL", "192.0.2.1"]],
    )
    assert parsed[0].destination.contains("192.0.2.1")
    with pytest.raises(fw.FirewallError, match="lacks column"):
        fw.parse_rule_table(["Rule", "Action"], [["1", "Allow"]])
    columns = ["Rule", "Action", "Direction", "Protocol", "Port", "Source"]
    with pytest.raises(fw.FirewallError, match="strictly increase"):
        fw.parse_rule_table(
            columns,
            [
                ["2", "Allow", "Inbound", "TCP", "1", "ALL"],
                ["1", "Deny", "Inbound", "TCP", "1", "ALL"],
            ],
        )


def test_parse_rule_lines_and_packets() -> None:
    parsed = fw.parse_rule_lines(
        "12 Allow Outbound UDP 123 198.51.100.0 - 198.51.100.63\n13 Deny Inbound TCP ALL ALL"
    )
    assert [r.number for r in parsed] == [12, 13]
    assert parsed[0].source.contains("198.51.100.63")
    packet = fw.parse_packet("An Inbound tcp 22 from 192.0.2.7 to 192.0.2.8.")
    assert packet.port == 22 and str(packet.destination) == "192.0.2.8"
    with pytest.raises(fw.FirewallError):
        fw.parse_packet("a packet from nowhere")
    with pytest.raises(fw.FirewallError):
        fw.parse_rule_lines("not a rule")


# ---------------------------------------------------------------------------
# permissions
# ---------------------------------------------------------------------------


def test_decode_listing_classes() -> None:
    decoded = perm.decode("-rwxr-x---")
    assert decoded.file_type == "-"
    assert (decoded.owner.letters, decoded.group.letters, decoded.others.letters) == (
        "rwx",
        "r-x",
        "---",
    )
    assert decoded.mode.octal == "750"
    assert perm.decode("drwxr-xr-x.").mode.octal == "755"  # trailing marker is ignored
    assert perm.decode("rw-r--r--").file_type is None


def test_decode_special_bits_round_trip() -> None:
    assert perm.decode("-rwsr-xr-x").mode.octal == "4755"
    assert perm.decode("-rwSr--r--").mode.octal == "4644"  # setuid without owner execute
    assert perm.decode("drwxrwxrwt").mode.octal == "1777"
    assert perm.decode("drwxrwxrwT").mode.octal == "1776"
    for text in ("-rwsr-sr-t", "-rwSr-Sr-T", "-rw-r-----"):
        assert perm.decode(text).mode.symbolic(text[0]) == text


@pytest.mark.parametrize("bad", ["rwxrwxrwz", "rwtr-xr-x", "rwxr-x--", "hello", "rwxrwxrwx12"])
def test_decode_rejects_malformed(bad: str) -> None:
    with pytest.raises(perm.ChmodError):
        perm.decode(bad)


def test_numeric_chmod() -> None:
    assert perm.chmod(0o640, "755").octal == "755"
    assert perm.chmod(0o640, "0600").octal == "600"
    assert perm.chmod(0o640, "7").octal == "007"
    assert perm.chmod(0o755, "4755").octal == "4755"
    assert perm.chmod(0o4755, "755").octal == "755"  # three digits clear the special bits


def test_symbolic_chmod_basic_operators() -> None:
    start = perm.parse_mode_text("rw-r-----")
    assert perm.chmod(start, "u+x").octal == "740"
    assert perm.chmod(start, "g-r").octal == "600"
    assert perm.chmod(start, "a=r").octal == "444"
    assert perm.chmod(start, "u=rwx,g=rx,o=").octal == "750"
    assert perm.chmod(start, "u+x,g+w,o=r").symbolic() == "-rwxrw-r--"
    assert perm.chmod(start, "go-rwx").octal == "600"
    assert perm.chmod(start, "ugo+r-w").octal == "444"  # chained operators, left to right


def test_symbolic_chmod_who_omitted_respects_umask() -> None:
    read_only = perm.Mode(0o444)
    assert perm.chmod(read_only, "+w").octal == "644"  # default umask 022 keeps g and o read-only
    assert perm.chmod(read_only, "+w", umask=0).octal == "666"
    assert perm.chmod(read_only, "a+w").octal == "666"  # explicit a ignores the umask
    assert perm.chmod(perm.Mode(0o644), "+x").octal == "755"
    assert perm.chmod(perm.Mode(0o777), "-w").octal == "577"  # only the owner's w is removable
    assert perm.chmod(perm.Mode(0o777), "-w", umask=0).octal == "555"
    assert perm.chmod(perm.Mode(0o644), "u+").octal == "644"  # an empty permission list is a no-op


def test_symbolic_chmod_copy_and_capital_x_and_special() -> None:
    assert perm.chmod(perm.Mode(0o750), "o=u").octal == "757"
    assert perm.chmod(perm.Mode(0o750), "g=o").octal == "700"
    assert perm.chmod(perm.Mode(0o640), "a+X").octal == "640"  # plain file, no execute anywhere
    assert perm.chmod(perm.Mode(0o640), "a+X", is_dir=True).octal == "751"
    assert perm.chmod(perm.Mode(0o700), "a+X").octal == "711"  # some execute bit already set
    assert perm.chmod(perm.Mode(0o755), "u+s").octal == "4755"
    assert perm.chmod(perm.Mode(0o755), "g+s").octal == "2755"
    assert perm.chmod(perm.Mode(0o777), "+t").octal == "1777"
    assert perm.chmod(perm.Mode(0o4755), "u=rwx").octal == "755"  # = clears setuid for u


@pytest.mark.parametrize("bad", ["", "u+q", "u", "999", "x+u", "u+r,"])
def test_chmod_rejects_malformed(bad: str) -> None:
    with pytest.raises(perm.ChmodError):
        perm.chmod(0o644, bad)


def test_mode_text_parsing_and_search() -> None:
    assert perm.parse_mode_text("0755").octal == "755"
    assert perm.parse_mode_text("-rw-r--r--").octal == "644"
    found = perm.find_mode("Now it reads -rwxr-x--- 1 owner staff 120 notes.txt")
    assert found and found.octal == "750"
    assert perm.find_mode("mode is 754.") == perm.Mode(0o754)
    assert perm.find_mode("no mode here") is None


# ---------------------------------------------------------------------------
# hashes
# ---------------------------------------------------------------------------


def test_digest_length_facts() -> None:
    assert [hs.hex_length(a) for a in ("MD5", "SHA-1", "SHA-256", "SHA-512")] == [32, 40, 64, 128]
    assert hs.digest_bits("sha-224") == 224 and hs.digest_bits("SHA2-384") == 384
    assert hs.algorithms_for_hex_length(64) == ["sha256"]
    assert hs.algorithms_for_hex_length(63) == []


def test_algorithm_names() -> None:
    assert hs.normalize_algorithm("Sha_256") == "sha256"
    assert hs.normalize_algorithm("SHA2-256") == "sha256"
    with pytest.raises(hs.HashError):
        hs.normalize_algorithm("CRC32")
    assert hs.find_algorithms("MD5 or sha-1, never SHA-256x, but SHA2-512") == [
        "md5",
        "sha1",
        "sha512",
    ]


def test_real_digests_of_stated_inputs() -> None:
    assert hs.digest("md5", "abc") == "900150983cd24fb0d6963f7d28e17f72"
    assert hs.digest("SHA-1", "abc") == "a9993e364706816aba3e25717850c26c9cd0d89d"
    assert hs.digest("sha256", "abc") == (
        "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    )
    assert hs.digest("sha256", "") == (
        "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    )  # empty input
    assert hs.digest("sha256", "abc") != hs.digest("sha256", "abc\n")  # a newline is input
    assert hs.digest("md5", "é") == hs.digest("md5", "é".encode())


def test_nthash_follows_the_index_and_md4_is_correct() -> None:
    assert hs.digest("NTHash", "password") == "8846f7eaee8fb117ad06bdd830b7586c"
    assert hs.digest("nthash", "") == "31d6cfe0d16ae931b73c59d7e0c089c0"
    assert hs._md4(b"abc").hex() == "a448017aaf21d8525fc10ae87aa6729d"  # RFC 1320 vectors
    long = b"1234567890" * 8  # two blocks
    assert hs._md4(long).hex() == "e33b4ddc9c38f2199c3e7b164fcc0536"
    assert hs.hex_length("NTHash") == 32
    assert hs.algorithms_for_hex_length(32) == ["md5", "nthash"]
    assert hs.find_algorithms("MD5, NT hash and NTHash") == ["md5", "nthash", "nthash"]


def test_fits_algorithm() -> None:
    assert hs.fits_algorithm(hs.digest("sha256", "x"), "SHA-256")
    assert not hs.fits_algorithm(hs.digest("sha1", "x"), "SHA-256")
    assert not hs.fits_algorithm("g" * 64, "SHA-256")  # right length, not hex


def test_displayed_digest_equality() -> None:
    digest = hs.digest("md5", "one")
    assert hs.digests_equal(digest, digest.upper())  # case does not matter
    assert hs.digests_equal(f"  {digest}\n", digest)
    assert not hs.digests_equal(digest, digest[:-1] + ("0" if digest[-1] != "0" else "1"))
    assert not hs.digests_equal(digest, hs.digest("sha1", "one"))  # different lengths
    assert not hs.digests_equal("not hex", "not hex")


def test_parse_digest_rows() -> None:
    d = hs.digest("md5", "a")
    rows = hs.parse_digest_rows([f"a.csv - {d}", "a header line", f"b.csv - {d.upper()}"])
    assert rows == {"a.csv": d, "b.csv": d.upper()}
    with pytest.raises(hs.HashError, match="twice"):
        hs.parse_digest_rows([f"a.csv - {d}", f"a.csv - {d}"])


# ---------------------------------------------------------------------------
# logs
# ---------------------------------------------------------------------------

AUTH_LINES = [
    "Feb 17 18:47:00 gallery sshd[1]: Failed password for root from 203.0.113.9 port 1 ssh2",
    "Feb 17 18:47:10 gallery sshd[1]: Failed password for admin from 203.0.113.9 port 2 ssh2",
    "Feb 17 18:47:20 gallery sshd[1]: Failed password for invalid user guest from 192.0.2.5 port 3",
    "Feb 17 18:47:30 gallery sshd[1]: Accepted password for kiosk from 198.51.100.7 port 4 ssh2",
    "Feb 17 18:47:31 gallery sshd[1]: Failed password for root from 203.0.113.9 port 5 ssh2",
]


def test_parse_each_family() -> None:
    arp = lg.parse_row("2026-02-16 18:47:06 ARP Reply: 192.0.2.55 is-at 02:B1:52:0A:13:49")
    assert arp.family == "arp_log" and arp.fields["mac"] == "02:b1:52:0a:13:49"
    compact = lg.parse_row('[17/Feb/2026:18:47:06] "GET /museum/map.svg HTTP/2" 304 0')
    assert compact.family == "web_log_compact" and compact.fields["status"] == "304"
    combined = lg.parse_row(
        '7 - 203.0.113.88 - kiosk [17/Feb/2026:18:47:06 +0000] "GET /tours HTTP/2" 200 514 "-" '
        '"C/2"'
    )
    assert combined.family == "web_log_combined" and combined.number == 7
    assert combined.fields["source"] == "203.0.113.88" and combined.fields["account"] == "kiosk"
    system = lg.parse_row("8 - Feb 17 18:47:06 gallery systemd[1]: Started inventory refresh.")
    assert system.family == "system_log" and system.number == 8
    auth = lg.parse_row(AUTH_LINES[0])
    assert auth.family == "auth_log" and auth.time == datetime(2000, 2, 17, 18, 47, 0)
    fire = lg.parse_row(
        "10 - Feb 17 18:47:06 gallery kernel: [UFW BLOCK] IN=eth2 OUT= SRC=198.51.100.44 "
        "DST=192.0.2.90 PROTO=UDP PORT=5353"
    )
    assert fire.family == "firewall_log" and fire.fields["source"] == "198.51.100.44"
    assert fire.fields["port"] == "5353" and fire.fields["verdict"] == "BLOCK"


def test_block_row_number_wins_and_explicit_family() -> None:
    row = lg.parse_row("7 - " + AUTH_LINES[0], number=3)
    assert row.number == 3
    assert lg.parse_row(AUTH_LINES[0], family="system_log").family == "system_log"
    with pytest.raises(lg.LogError, match="not firewall_log"):
        lg.parse_row(AUTH_LINES[0], family="firewall_log")
    with pytest.raises(lg.LogError, match="unknown log family"):
        lg.parse_row(AUTH_LINES[0], family="nope")


def test_malformed_row_names_the_row() -> None:
    with pytest.raises(lg.LogError, match="row 4"):
        lg.parse_rows([(3, AUTH_LINES[0]), (4, "garbage line")])


def test_count_with_pattern_and_inclusive_window() -> None:
    rows = lg.parse_rows(AUTH_LINES)
    assert lg.count_matching(rows, "Failed password") == 4
    assert lg.count_matching(rows, "Failed password", (time(18, 47, 10), time(18, 47, 30))) == 2
    # both window ends are included
    assert lg.count_matching(rows, None, (time(18, 47, 30), time(18, 47, 31))) == 2
    assert lg.count_matching(rows, "Failed password", (time(18, 48, 0), time(18, 49, 0))) == 0


def test_window_wraps_midnight_and_datetime_windows() -> None:
    late = lg.parse_row("Feb 17 23:59:50 h sshd[1]: Failed password for root from 1.2.3.4")
    early = lg.parse_row("Feb 18 00:00:05 h sshd[1]: Failed password for root from 1.2.3.4")
    assert lg.in_window(late, time(23, 59, 0), time(0, 1, 0))
    assert lg.in_window(early, time(23, 59, 0), time(0, 1, 0))
    assert not lg.in_window(early, time(0, 1, 0), time(23, 59, 0))
    dated = lg.parse_row(
        "Feb 17 23:59:50 h sshd[1]: Failed password for root from 1.2.3.4", year=2000
    )
    assert lg.in_window(dated, datetime(2000, 2, 17, 23, 59, 50), datetime(2000, 2, 18, 0, 0, 5))
    with pytest.raises(lg.LogError):
        lg.in_window(late, time(1, 0, 0), datetime(2000, 2, 18))
    with pytest.raises(lg.LogError):
        lg.in_window(dated, datetime(2000, 2, 18), datetime(2000, 2, 17))


def test_pattern_kinds() -> None:
    import re

    rows = lg.parse_rows(AUTH_LINES)
    assert lg.count_matching(rows, re.compile(r"for (root|admin) from")) == 3
    assert lg.count_matching(rows, lambda row: row.fields["pid"] == "1") == 5
    assert lg.count_matching(rows, "failed password") == 0  # substring match is case-sensitive


def test_group_by_source_and_account() -> None:
    rows = lg.select(lg.parse_rows(AUTH_LINES), "Failed password")
    assert lg.group_by(rows, "source") == {"203.0.113.9": 3, "192.0.2.5": 1}
    assert lg.top(lg.group_by(rows, "source")) == ["203.0.113.9"]
    accounts = lg.group_by(rows, "account")
    assert accounts == {"root": 2, "admin": 1, "guest": 1}  # "invalid user guest" -> guest
    assert lg.top(
        lg.group_by(lg.select(rows, window=(time(18, 47, 0), time(18, 47, 20))), "account")
    ) == [
        "admin",
        "guest",
        "root",
    ]  # a tie lists every leader
    assert lg.top(lg.group_by([], "source")) == []


def test_group_by_other_families_and_errors() -> None:
    fire = lg.parse_rows(
        [
            "Feb 17 18:47:06 g kernel: [UFW BLOCK] IN= OUT= SRC=198.51.100.44 DST=1.1.1.1 "
            "PROTO=UDP PORT=1",
            "Feb 17 18:47:07 g kernel: [UFW BLOCK] IN= OUT= SRC=198.51.100.44 DST=1.1.1.1 "
            "PROTO=UDP PORT=2",
        ]
    )
    assert lg.group_by(fire, "source") == {"198.51.100.44": 2}
    web = lg.parse_rows(
        ['203.0.113.8 - alice [17/Feb/2026:18:47:06 +0000] "GET / HTTP/1.1" 200 5 "-" "x"']
    )
    assert lg.group_by(web, "account") == {"alice": 1}
    with pytest.raises(lg.LogError):
        lg.group_by(web, "colour")


# ---------------------------------------------------------------------------
# keys
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(("bits", "size"), [(0, 1), (1, 2), (8, 256), (10, 1024), (128, 2**128)])
def test_keyspace(bits: int, size: int) -> None:
    assert ky.keyspace(bits) == size


@pytest.mark.parametrize("bad", [-1, 2.5, "8", True])
def test_keyspace_rejects(bad: object) -> None:
    with pytest.raises(ky.KeyFlowError):
        ky.keyspace(bad)  # type: ignore[arg-type]


def test_asymmetric_confidential_flow() -> None:
    assert ky.asymmetric_key("confidentiality", "encrypt", "Alice", "Bob") == ky.KeyRef(
        "public", "Bob"
    )
    assert ky.asymmetric_key("confidentiality", "decrypt", "Alice", "Bob") == ky.KeyRef(
        "private", "Bob"
    )


def test_asymmetric_signature_flow_and_aliases() -> None:
    assert ky.asymmetric_key("signature", "sign", "Alice", "Bob") == ky.KeyRef("private", "Alice")
    assert ky.asymmetric_key("signature", "verify", "Alice", "Bob") == ky.KeyRef("public", "Alice")
    # `encrypt` and `decrypt` are the older names for signing and verifying
    assert ky.asymmetric_key("signature", "encrypt", "Alice", "Bob").kind == "private"
    assert ky.asymmetric_key("signature", "decrypt", "Alice", "Bob").kind == "public"


def test_symmetric_flow_and_invalid_flows() -> None:
    assert ky.symmetric_key("encrypt") == ky.symmetric_key("decrypt") == ky.KeyRef("shared")
    with pytest.raises(ky.KeyFlowError):
        ky.symmetric_key("sign")
    with pytest.raises(ky.KeyFlowError):
        ky.asymmetric_key("confidentiality", "sign", "Alice", "Bob")
    with pytest.raises(ky.KeyFlowError):
        ky.asymmetric_key("lunch", "encrypt", "Alice", "Bob")
    with pytest.raises(ky.KeyFlowError):
        ky.KeyRef("shared", "Alice")


def test_parse_key_ref() -> None:
    assert ky.parse_key_ref("Bob's private key") == ky.KeyRef("private", "Bob")
    assert ky.parse_key_ref("Alice’s public key.") == ky.KeyRef("public", "Alice")
    assert ky.parse_key_ref("The same shared secret key") == ky.KeyRef("shared")
    assert ky.parse_key_ref("a lock") is None


# ---------------------------------------------------------------------------
# review fixes: logs
# ---------------------------------------------------------------------------

COMBINED = (
    '203.0.113.88 - kiosk [17/Feb/2026:18:47:06 {zone}] "GET /tours HTTP/2" 200 514 "-" "G/2"'
)


def test_web_timestamps_keep_their_timezone_offset() -> None:
    plus = lg.parse_row(COMBINED.format(zone="+0530"))
    minus = lg.parse_row(COMBINED.format(zone="-0700"))
    assert plus.time.utcoffset() == timedelta(hours=5, minutes=30)
    assert minus.time.utcoffset() == timedelta(hours=-7)
    assert plus.time == datetime(2026, 2, 17, 18, 47, 6, tzinfo=timezone(timedelta(hours=5.5)))
    assert plus.clock == time(18, 47, 6)  # a time-of-day window compares the printed clock
    compact = lg.parse_row('[17/Feb/2026:18:47:06] "GET /map.svg HTTP/2" 304 0')
    assert compact.time.tzinfo is None


def test_datetime_windows_need_matching_offset_awareness() -> None:
    row = lg.parse_row(COMBINED.format(zone="+0100"))
    utc = timezone.utc
    assert lg.in_window(
        row,
        datetime(2026, 2, 17, 17, 47, 6, tzinfo=utc),
        datetime(2026, 2, 17, 17, 47, 6, tzinfo=utc),
    )  # 18:47:06 +0100 is 17:47:06 UTC
    with pytest.raises(lg.LogError, match="timezone"):
        lg.in_window(row, datetime(2026, 2, 17, 18, 0, 0), datetime(2026, 2, 17, 19, 0, 0))


@pytest.mark.parametrize("request_text", ["-", "GET /a HTTP/1.1", "BREW /pot HTCPCP/1.0", "x y"])
def test_a_combined_row_accepts_any_quoted_request_including_a_hyphen(request_text: str) -> None:
    text = f'7 - 203.0.113.88 - kiosk [17/Feb/2026:18:47:06 +0000] "{request_text}" 400 0 "-" "-"'
    row = lg.parse_row(text)
    assert row.family == "web_log_combined" and row.number == 7
    assert row.fields["request"] == request_text and row.fields["status"] == "400"
    assert ("method" in row.fields) == request_text.startswith("GET")


def test_a_bare_pattern_counts_the_byte_count_but_a_field_pattern_does_not() -> None:
    rows = lg.parse_rows(
        [
            '[17/Feb/2026:18:47:06] "GET /a HTTP/1.1" 404 120',
            '[17/Feb/2026:18:47:07] "GET /b HTTP/1.1" 200 404',
            '[17/Feb/2026:18:47:08] "GET /c HTTP/1.1" 404 -',
        ]
    )
    assert lg.count_matching(rows, "404") == 3
    assert lg.count_matching(rows, lg.FieldEquals("status", "404")) == 2
    assert lg.count_matching(rows, lg.parse_pattern("status=404")) == 2
    assert lg.count_matching(rows, lg.parse_pattern("bytes=404")) == 1
    assert lg.count_matching(rows, lg.status_pattern(404)) == 2
    assert lg.count_status(rows, "404") == 2
    assert lg.parse_pattern("status") == "status" and lg.parse_pattern("a=b") == "a=b"
    with pytest.raises(lg.LogError):
        lg.status_pattern("4040")


def test_status_pattern_is_anchored_in_combined_rows_too() -> None:
    rows = lg.parse_rows(
        [
            '1 - 192.0.2.1 - - [17/Feb/2026:18:47:06 +0000] "GET /x HTTP/2" 404 404 "-" "404"',
            '2 - 192.0.2.1 - - [17/Feb/2026:18:47:07 +0000] "GET /404 HTTP/2" 200 404 "-" "a 404"',
        ]
    )
    assert lg.count_matching(rows, "404") == 2
    assert lg.count_status(rows, 404) == 1


def test_syslog_rows_without_a_year_refuse_a_datetime_window() -> None:
    line = "Feb 17 18:47:00 h sshd[1]: Failed password for root from 203.0.113.9 port 1 ssh2"
    window = (datetime(2026, 2, 17, 18, 0), datetime(2026, 2, 17, 19, 0))
    assumed = lg.parse_row(line)
    assert assumed.year_assumed
    with pytest.raises(lg.LogError, match="year"):
        lg.in_window(assumed, *window)
    with pytest.raises(lg.LogError, match="year"):
        lg.count_matching([assumed], "Failed", window)
    dated = lg.parse_row(line, year=2026)
    assert not dated.year_assumed and lg.in_window(dated, *window)
    other = (datetime(2025, 2, 17, 18, 0), datetime(2025, 2, 17, 19, 0))
    assert not lg.in_window(dated, *other)  # a real year that differs is simply outside
    assert lg.parse_rows([line], year=2026)[0].time.year == 2026


def test_an_account_needs_an_auth_row_and_a_known_message_shape() -> None:
    def who(line: str) -> str | None:
        return lg.account(lg.parse_row(line))

    assert who("Feb 17 18:47:00 h sshd[1]: waiting for connection from 203.0.113.9") is None
    assert who("Feb 17 18:47:00 h cron[1]: Started job for backup") is None  # system_log
    assert who("Feb 17 18:47:00 h sshd[1]: Failed password for root from 1.2.3.4 port 1") == "root"
    assert (
        who("Feb 17 18:47:00 h sshd[1]: Failed password for invalid user guest from 1.2.3.4")
        == "guest"
    )
    assert (
        who("Feb 17 18:47:00 h sshd[1]: Accepted publickey for kiosk from 1.2.3.4 port 1")
        == "kiosk"
    )
    assert who("Feb 17 18:47:00 h sshd[1]: Invalid user oracle from 1.2.3.4 port 1") == "oracle"
    assert who("Feb 17 18:47:00 h sshd[1]: Session ended for exhibit.") == "exhibit"
    assert who("Feb 17 18:47:00 h sshd[1]: session opened for user svc by (uid=0)") == "svc"
    assert (
        who("Feb 17 18:47:00 h sshd[1]: pam_unix(sshd:auth): authentication failure; user=eve")
        == "eve"
    )
    assert (
        who("Feb 17 18:47:00 h sudo[1]: alice : TTY=pts/0 ; USER=root ; COMMAND=/bin/ls") == "alice"
    )
    combined = lg.parse_row(COMBINED.format(zone="+0000"))
    assert lg.account(combined) == "kiosk"


def test_log_addresses_are_normalised_and_bad_ones_rejected() -> None:
    firewall = (
        "Feb 17 18:47:06 gallery kernel: [UFW BLOCK] IN=eth2 OUT= SRC={src} DST=192.0.2.90 "
        "PROTO=UDP PORT={port}"
    )
    row = lg.parse_row(firewall.format(src="2001:DB8:0:0::1", port=5353))
    assert row.fields["source"] == "2001:db8::1"
    for src in ("203.0.113.032", "999.1.1.1", "not-an-address"):
        with pytest.raises(lg.LogError, match="SRC"):
            lg.parse_row(firewall.format(src=src, port=5353))
    assert lg.parse_row(firewall.format(src="192.0.2.1", port=65535)).fields["port"] == "65535"
    with pytest.raises(lg.LogError, match="65535"):
        lg.parse_row(firewall.format(src="192.0.2.1", port=65536))
    with pytest.raises(lg.LogError, match="ARP"):
        lg.parse_row("2026-02-16 18:47:06 ARP Reply: 192.0.2.055 is-at 02:b1:52:0a:13:49")
    with pytest.raises(lg.LogError, match="client"):
        lg.parse_row(COMBINED.replace("203.0.113.88", "203.0.113.088").format(zone="+0000"))
    with pytest.raises(lg.LogError, match="source address"):
        lg.source_address(
            lg.parse_row(
                "Feb 17 18:47:00 h sshd[1]: Failed password for root from 203.0.113.032 port 1"
            )
        )
    with pytest.raises(lg.LogError):
        lg.parse_row("Feb 30 18:47:00 h sshd[1]: Failed password for root from 1.2.3.4 port 1")


# ---------------------------------------------------------------------------
# review fixes: chmod follows the system chmod
# ---------------------------------------------------------------------------


def test_no_who_equals_is_limited_by_the_umask() -> None:
    assert perm.chmod(perm.Mode(0o666), "=rw").octal == "644"
    assert perm.chmod(perm.Mode(0o777), "=rw").octal == "644"  # everything is cleared first
    assert perm.chmod(perm.Mode(0o666), "=rw", umask=0).octal == "666"
    assert perm.chmod(perm.Mode(0o600), "=rwx").octal == "755"
    assert perm.chmod(perm.Mode(0o7777), "=").bits == 0


def test_equals_on_other_or_all_clears_the_sticky_bit() -> None:
    assert perm.chmod(perm.Mode(0o1777), "o=r").bits == 0o774
    assert perm.chmod(perm.Mode(0o1777), "o=rx").bits == 0o775
    assert perm.chmod(perm.Mode(0o7777), "a=r").bits == 0o444
    assert perm.chmod(perm.Mode(0o7777), "u=r").bits == 0o3477  # setuid goes, setgid stays
    assert perm.chmod(perm.Mode(0o7777), "g=r").bits == 0o5747  # setgid goes
    assert (
        perm.chmod(perm.Mode(0o1777), "o+r").bits == 0o1777
        and perm.chmod(perm.Mode(0o1777), "o-x").bits == 0o1776
    )  # + and - leave the sticky bit alone


def test_numeric_modes_on_a_directory_keep_setuid_and_setgid_unless_named() -> None:
    assert perm.chmod(perm.Mode(0o2755), "755", is_dir=True).bits == 0o2755
    assert perm.chmod(perm.Mode(0o2755), "755").bits == 0o755  # a file loses them
    assert perm.chmod(perm.Mode(0o2755), "00755", is_dir=True).bits == 0o755
    assert perm.chmod(perm.Mode(0o755), "2750", is_dir=True).bits == 0o2750
    assert perm.chmod(perm.Mode(0o4755), "g+w", is_dir=True).bits == 0o4775


@pytest.mark.parametrize("bad", ["", "u+ur", "u+r,", ",u+r", "u", "a+rwq", "8", "17777", "u+r u"])
def test_chmod_rejects_what_gnu_chmod_rejects(bad: str) -> None:
    with pytest.raises(perm.ChmodError):
        perm.chmod(perm.Mode(0o644), bad)


def _gnu_chmod() -> str | None:
    path = shutil.which("chmod")
    if path is None:
        return None
    version = subprocess.run([path, "--version"], capture_output=True, text=True, check=False)
    return path if "GNU coreutils" in version.stdout else None


def _a_chmod(start: int, change: str) -> int:
    """The explicit-who `chmod` of the other candidate, as a second oracle: octal modes and
    comma-separated `[ugoa]+[-+=][rwx]*` clauses on a regular file."""
    who_shift = {"u": 6, "g": 3, "o": 0}
    bits = {"r": 4, "w": 2, "x": 1}
    mode = start
    if re.fullmatch(r"[0-7]{3,4}", change):
        return int(change, 8)
    for clause in change.split(","):
        who, operator, permissions = re.fullmatch(r"([ugoa]+)([+=-])([rwx]*)", clause).groups()  # type: ignore[union-attr]
        for target in who_shift if "a" in who else dict.fromkeys(who):
            shift = who_shift[target]
            mask = sum(bits[char] for char in set(permissions)) << shift
            if operator == "=":
                mode &= ~((7 << shift) | (1 << (9 + shift // 3)))
            if operator == "-":
                mode &= ~mask
            else:
                mode |= mask
    return mode


def _random_spec(rng: random.Random) -> str:
    if rng.random() < 0.15:
        return "".join(rng.choice("01234567") for _ in range(rng.choice([1, 2, 3, 3, 4, 4, 5])))
    clauses = []
    for _ in range(rng.randint(1, 3)):
        who = "".join(rng.choice("ugoa") for _ in range(rng.choice([0, 0, 1, 1, 2, 3])))
        steps = ""
        for _ in range(rng.randint(1, 3)):
            if rng.random() < 0.2:
                permissions = rng.choice("ugo")
            else:
                permissions = "".join(
                    rng.choice("rwxXst") for _ in range(rng.choice([0, 1, 1, 2, 3]))
                )
            steps += rng.choice("+-=") + permissions
        clauses.append(who + steps)
    spec = ",".join(clauses)
    return spec if not spec.startswith("-") else "a" + spec  # `-w` alone would be an option


@pytest.mark.skipif(_gnu_chmod() is None, reason="needs GNU coreutils chmod")
def test_chmod_matches_the_system_chmod_on_random_modes(tmp_path: Path) -> None:
    """3500 random start modes and mode arguments (numeric and symbolic, s and t included, files
    and directories, umask 022), run through the system `chmod` on a real file or directory."""
    chmod_path = _gnu_chmod()
    assert chmod_path is not None
    target_file, target_dir = tmp_path / "file", tmp_path / "dir"
    target_file.write_text("x")
    target_dir.mkdir()
    rng = random.Random(20260217)
    starts = [0o0, 0o777, 0o666, 0o644, 0o1777, 0o7777, 0o2755, 0o4755]
    cases = oracle_cases = special = 0
    old = os.umask(0o022)
    try:
        while cases < 3500:
            spec = _random_spec(rng)
            is_dir = rng.random() < 0.4
            target = target_dir if is_dir else target_file
            os.chmod(target, rng.choice(starts + [rng.randrange(0o10000)]))
            start = os.stat(target).st_mode & 0o7777  # what the kernel kept (it may drop setgid)
            outcome = subprocess.run([chmod_path, spec, str(target)], capture_output=True)
            expected = os.stat(target).st_mode & 0o7777
            try:
                got: int | None = perm.chmod(perm.Mode(start), spec, is_dir=is_dir).bits
            except perm.ChmodError:
                got = None
            assert (outcome.returncode == 0) == (got is not None), (spec, oct(start), is_dir)
            if got is not None:
                assert got == expected, (spec, oct(start), is_dir, oct(got), oct(expected))
                special += bool(expected & 0o7000 or start & 0o7000)
                explicit = re.fullmatch(
                    r"(?:[ugoa]+[-+=][rwx]*)(?:,[ugoa]+[-+=][rwx]*)*|[0-7]{3,4}", spec
                )
                if explicit and not is_dir:
                    assert _a_chmod(start, spec) == expected, (spec, oct(start))
                    oracle_cases += 1
            cases += 1
    finally:
        os.umask(old)
    assert special > 300 and oracle_cases > 200  # the special bits and the second oracle were hit
