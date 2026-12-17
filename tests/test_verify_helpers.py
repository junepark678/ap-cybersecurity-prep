from datetime import UTC, datetime
from pathlib import Path

import pytest
from apcy.verify_helpers import (
    Packet,
    Rule,
    address_matches,
    chmod,
    decode_permissions,
    digest_hex,
    digest_length,
    digests_equal,
    encryption_keys,
    firewall_decision,
    keyspace_size,
)
from apcy.verify_logs import count_matching, group_logs, parse_logs
from apcy.yamlio import load_yaml

PACKET = Packet("Inbound", "TCP", 443, "192.0.2.5", "198.51.100.12")
ALLOW = Rule("Allow", "Inbound", "TCP", "440-443", "192.0.2.0/24", "198.51.100.12")
DENY = Rule("Deny", "ALL", "ALL", "ALL")


@pytest.mark.parametrize(
    ("rules", "result"),
    [
        pytest.param([Rule("Allow", "Inbound", "TCP", "443")], "allow", id="single-port"),
        pytest.param([DENY, ALLOW], "deny", id="shadowed"),
        pytest.param([], "deny", id="implicit-deny"),
        pytest.param([ALLOW, DENY], "allow", id="inclusive-range-and-explicit-deny"),
        pytest.param([Rule("Allow", "Outbound", "TCP", "443")], "deny", id="direction"),
        pytest.param([Rule("Allow", "ALL", "UDP", "443")], "deny", id="protocol"),
        pytest.param([Rule("Allow", "ALL", "ALL", "ALL", "192.0.2.6")], "deny", id="source"),
        pytest.param(
            [Rule("Allow", "ALL", "ALL", "ALL", destination="198.51.100.13")],
            "deny",
            id="destination",
        ),
    ],
)
def test_firewall(rules, result):
    assert firewall_decision(PACKET, rules) == result


def test_firewall_rejects_reversed_ports():
    with pytest.raises(ValueError, match="port selector"):
        firewall_decision(PACKET, [Rule("Allow", "ALL", "ALL", "444-440")])


def test_permissions_decode_listing():
    assert decode_permissions("-rwsr-xr-- 1 curator exhibit 72 Feb 17 09:15 map.txt") == {
        "owner": "rws",
        "group": "r-x",
        "others": "r--",
    }


@pytest.mark.parametrize(
    ("old", "change", "expected"),
    [
        ("-rw-r-----", "g+w,o=r", "-rw-rw-r--"),
        ("drwxrwxrwx", "0070", "d---rwx---"),
        ("-rwxrwxrwx", "a-w,ug+x,o=", "-r-xr-x---"),
        ("----------", "a+x,a-x,u+rr,u+w", "-rw-------"),
        ("-rwsr-xr-x", "4750", "-rwsr-x---"),
    ],
)
def test_permissions_changes(old, change, expected):
    assert chmod(old, change) == expected


@pytest.mark.parametrize("change", ["8555", "g+r,,o+w", "u+x,g+s", "+x"])
def test_permissions_rejects_invalid_commands(change):
    with pytest.raises(ValueError, match="chmod clause"):
        chmod("-rw-r--r--", change)


@pytest.mark.parametrize(
    ("algorithm", "bits"), [("MD5", 128), ("SHA-1", 160), ("sha256", 256), ("SHA-512", 512)]
)
def test_hash_lengths(algorithm, bits):
    assert digest_length(algorithm) == bits


def test_hash_computes_exact_bytes():
    assert digest_hex("sha-256", b"abc") == (
        "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    )
    assert digest_hex("sha-256", b"abc\n") != digest_hex("sha-256", b"abc")


@pytest.mark.parametrize(
    ("left", "right", "equal"), [("00AB", "00ab", True), ("00ab", "ab", False)]
)
def test_hash_comparison(left, right, equal):
    assert digests_equal(left, right) is equal


@pytest.mark.parametrize("bad", ["ABC", "zz", "ab  "])
def test_hash_rejects_invalid_display(bad):
    with pytest.raises(ValueError, match="invalid hexadecimal"):
        digests_equal(bad, "ab")


@pytest.mark.parametrize(
    ("address", "selector", "match"),
    [
        ("192.0.2.25", "192.0.2.0/24", True),
        ("192.0.2.10", "192.0.2.10 - 192.0.2.11", True),
        ("192.0.2.11", "192.0.2.10 - 192.0.2.11", True),
        ("192.0.2.12", "192.0.2.10 - 192.0.2.11", False),
        ("192.0.2.12", "2001:db8::/32", False),
        ("2001:db8::1", "2001:0db8::1", True),
        ("2001:db8::1", "ALL", True),
    ],
)
def test_addresses(address, selector, match):
    assert address_matches(address, selector) is match


@pytest.mark.parametrize("selector", ["192.0.2.2-192.0.2.1", "192.0.2.1-::1", "192.0.2.1/33"])
def test_addresses_reject_invalid_selectors(selector):
    with pytest.raises(ValueError):
        address_matches("192.0.2.1", selector)


@pytest.mark.parametrize(
    ("family", "day", "aware"),
    [
        ("arp_log", 16, False),
        ("web_log_compact", 17, False),
        ("web_log_combined", 17, True),
        ("system_log", 17, False),
        ("auth_log", 17, False),
        ("firewall_log", 17, False),
    ],
)
def test_logs_parse_profile_examples(family, day, aware):
    profile = load_yaml(Path(__file__).resolve().parents[1] / "specs/calibration.yaml")
    example = profile["formats"][family]["example"]
    (row,) = parse_logs(family, [example], year=2026)
    assert row.timestamp == datetime(2026, 2, day, 18, 47, 6, tzinfo=UTC if aware else None)
    assert row.text == example


def test_logs_counts_boundaries_with_offset_and_groups():
    template = (
        '7 - 203.0.113.88 - kiosk [17/Feb/2026:{} +0900] "GET /tours HTTP/2" {} 514 "-" "Client"'
    )
    lines = [
        template.format(clock, status)
        for clock, status in [
            ("18:47:05", 404),
            ("18:47:06", 404),
            ("18:47:07", 200),
            ("18:47:08", 404),
            ("18:47:09", 404),
        ]
    ]
    rows = parse_logs("web_log_combined", lines)
    start = datetime(2026, 2, 17, 9, 47, 6, tzinfo=UTC)
    end = datetime(2026, 2, 17, 9, 47, 8, tzinfo=UTC)
    assert count_matching(rows, r'" 404 ', start, end) == 2
    assert count_matching([], r'" 404 ', start, end) == 0
    assert group_logs(rows, "source") == {"203.0.113.88": rows}
    assert group_logs(rows, "account") == {"kiosk": rows}
    with pytest.raises(ValueError, match="after its end"):
        count_matching(rows, "404", end, start)
    with pytest.raises(ValueError, match="timezone"):
        count_matching(rows, "404", start.replace(tzinfo=None), end)


def test_logs_auth_metadata_and_missing_group():
    rows = parse_logs(
        "auth_log",
        [
            "1 - Feb  7 18:47:06 gallery sshd: event user=river src=192.0.2.3",
            "2 - Feb  7 18:47:07 gallery sshd: event without fields",
        ],
        year=2026,
    )
    assert group_logs(rows, "account") == {"river": rows[:1]}
    assert group_logs(rows, "source") == {"192.0.2.3": rows[:1]}


@pytest.mark.parametrize(
    ("family", "line", "message"),
    [
        ("web_log_compact", "bad line", "does not match"),
        (
            "arp_log",
            "2026-02-16 18:47:06 ARP Reply: 999.0.2.1 is-at 02:b1:52:0a:13:49",
            "does not appear",
        ),
        ("system_log", "8 - Feb 17 18:47:06 host service: Started.", "requires a year"),
    ],
)
def test_logs_report_bad_line(family, line, message):
    with pytest.raises(ValueError, match=rf"{family} line 1: .*{message}"):
        parse_logs(family, [line])


@pytest.mark.parametrize(
    ("scheme", "recipient", "keys"),
    [
        ("symmetric", "River", ("shared key", "shared key")),
        ("asymmetric", "River", ("River's public key", "River's private key")),
        ("asymmetric", "Casey", ("Casey's public key", "Casey's private key")),
    ],
)
def test_keys_flow(scheme, recipient, keys):
    assert encryption_keys(scheme, recipient) == keys


@pytest.mark.parametrize(("bits", "size"), [(8, 256), (0, 1), (256, 2**256)])
def test_keys_keyspace(bits, size):
    assert keyspace_size(bits) == size


@pytest.mark.parametrize("bits", [-1, True, 2.5])
def test_keys_reject_bad_bit_count(bits):
    with pytest.raises(ValueError, match="nonnegative integer"):
        keyspace_size(bits)


def test_keys_reject_unknown_scheme():
    with pytest.raises(ValueError, match="unknown encryption scheme"):
        encryption_keys("unknown", "River")
