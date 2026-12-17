"""Regression tests for the context-sensitive artifact parser (#9).

Each case runs the real command line (`apcy registry check` and `apcy lint safety`) against a
throwaway repository, through the harness of test_content_lint.py.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from test_content_lint import ITEM, READER, Repo, code_stem, failing, passing, write_item

LAKEVIEW = {"organizations": ["Lakeview, Inc."]}


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Any) -> Repo:
    return Repo(tmp_path, monkeypatch, capsys)


def both_pass(repo: Repo) -> None:
    passing(repo.safety())
    passing(repo.registry_check())


def both_fail(repo: Repo, *needles: str) -> None:
    failing(repo.safety(), ITEM, *needles)
    failing(repo.registry_check(), ITEM, *needles)


# 1. Percent-encoded URL hosts are decoded before they are read


@pytest.mark.parametrize(
    ("text", "value"),
    [
        ("Open https://local.test%2eoutside.co/ now.", "local.test%2eoutside.co"),
        ("Open https://local.test%2Eoutside.co/ now.", "local.test%2Eoutside.co"),
        ("Open https://local.test%2eoutside.co:8443/ now.", "local.test%2eoutside.co"),
        ("Open https://alice@local.test%2eoutside.co/ now.", "local.test%2eoutside.co"),
        ("Open https://%6f%75%74%73%69%64%65.co/ now.", "%6f%75%74%73%69%64%65.co"),
        ("Open https://local%2etest%2eoutside.co/ now.", "local%2etest%2eoutside.co"),
        ("Open https://inside.test%2f@outside.co/ now.", "outside.co"),
        ("Open https://%zzoutside.co/ now.", "%zzoutside.co"),
        ("host=local.test%zz", "local.test%zz"),
        ("Open https://local.test%zz/ now.", "local.test%zz"),
        ("Open https://local.test%25.outside.co/ now.", "local.test%25.outside.co"),
        ("Open https://local.test%00/ now.", "local.test%00"),
        ("Open https://8%2e8%2e8%2e8/ now.", "8%2e8%2e8%2e8"),
    ],
)
def test_an_encoded_url_host_cannot_hide_behind_a_registered_prefix(
    repo: Repo, text: str, value: str
) -> None:
    write_item(repo, stem=text)
    repo.registry(exam_1=READER)
    failing(repo.safety(), ITEM, value)
    failing(repo.registry_check(), ITEM, value)


@pytest.mark.parametrize(
    "text",
    [
        "Open https://local%2etest/ now.",
        "Open https://local%2Etest:8443/ now.",
        "Open https://%6c%6f%63%61%6c.test/ now.",
        "Open https://local.test/a%2eb now.",
        "Open https://local.test/ and 100% of it.",
        "Open https://192%2e0%2e2%2e5/ now.",
        "Open https://local.test%2e/ now.",
    ],
)
def test_a_registered_host_written_with_escapes_decodes_to_the_registered_name(
    repo: Repo, text: str
) -> None:
    repo.registry(exam_1=READER)
    write_item(repo, stem=text)
    both_pass(repo)


def test_an_encoded_host_in_a_host_value_is_decoded_too(repo: Repo) -> None:
    write_item(repo, stem=code_stem("host=local.test%2eoutside.co"))
    repo.registry(exam_1=READER)
    both_fail(repo, "local.test%2eoutside.co")
    write_item(repo, stem=code_stem("host=local%2etest"))
    both_pass(repo)


# 2. host=<network> is a network, not its first address


@pytest.mark.parametrize(
    "text",
    [
        "host=192.0.2.0/23",
        "hostname=192.0.2.0/22",
        "src_host='192.0.2.0/23'",
        "GET / HTTP/1.1\nHost: 192.0.2.0/23",
        "host=192.0.2.0/255.255.254.0",
        "host=192.0.2.0/0",
    ],
)
def test_a_host_value_with_a_wider_network_than_the_registered_block_fails(
    repo: Repo, text: str
) -> None:
    write_item(repo, stem=code_stem(text))
    repo.registry(exam_1=READER)
    failing(repo.safety(), ITEM, "network is not wholly inside the reserved ranges")
    failing(repo.registry_check(), ITEM, "network is not registered in exam-1")


@pytest.mark.parametrize(
    "text",
    [
        "host=192.0.2.0/24",
        "host=192.0.2.128/25",
        "hostname=192.0.2.0/255.255.255.0",
        "GET / HTTP/1.1\nHost: 192.0.2.64/26",
        "host=192.0.2.5",
        "host=192.0.2.5:8080",
    ],
)
def test_a_host_value_with_a_registered_network_passes(repo: Repo, text: str) -> None:
    write_item(repo, stem=code_stem(text))
    repo.registry(exam_1=READER)
    both_pass(repo)


def test_a_malformed_host_network_is_invalid(repo: Repo) -> None:
    write_item(repo, stem=code_stem("host=192.0.2.0/33"))
    repo.registry(exam_1=READER)
    both_fail(repo, "192.0.2.0/33", "malformed")


def test_the_registered_block_decides_a_host_network(repo: Repo) -> None:
    write_item(repo, stem=code_stem("host=192.0.2.0/23"))
    repo.registry(exam_1={"address_blocks": ["192.0.2.0/24"]})
    failing(repo.registry_check(), "192.0.2.0/23")
    repo.registry(exam_1={"address_blocks": ["192.0.2.0/23"]})
    passing(repo.registry_check())


# 3. A host with a port is a host even where a file verb comes first


@pytest.mark.parametrize(
    "text",
    [
        "Open bank.sh:443 in the browser.",
        "Open bank.sh:443.",
        "Download bank.zip:8080 from the server.",
        "Run ./deploy.sh then open bank.sh:443 in the browser.",
        "See backup.py:5000 for the service.",
    ],
)
def test_a_name_with_a_port_is_a_host_whatever_the_verb(repo: Repo, text: str) -> None:
    write_item(repo, stem=text)
    repo.registry(exam_1=READER)
    failing(repo.safety(), ITEM, "domain is outside reserved domains")
    failing(repo.registry_check(), ITEM, "domain is not registered in exam-1")


def test_a_registered_name_with_a_port_is_checked_as_a_domain(repo: Repo) -> None:
    write_item(repo, stem="Open local.test:443 and inside.test:8080 in the browser.")
    repo.registry(exam_1=READER)
    both_pass(repo)


@pytest.mark.parametrize(
    "text",
    [
        "Open capture.bundle and notes.txt now.",
        "Open notes.txt:12 in the editor.",
        "Open bank.sh in the editor.",
        "Run ./deploy.sh now.",
    ],
)
def test_file_context_without_a_port_still_names_files(repo: Repo, text: str) -> None:
    write_item(repo, stem=text)
    repo.registry(exam_1=READER)
    both_pass(repo)


# 4. A dotted username in an authentication line is a username, not a domain


@pytest.mark.parametrize(
    "text",
    [
        "Failed password for alice.smith from 192.0.2.5",
        "Failed password for invalid user alice.smith from 192.0.2.5 port 22",
        "Accepted publickey for alice.smith from 2001:db8::5 port 22",
        "Invalid user alice.smith from 192.0.2.5 port 22",
        "Connection closed by invalid user alice.smith 2001:db8::5 port 22",
        "Connection closed by invalid user alice.smith 192.0.2.5 port 22",
        "pam_unix(sshd:session): session opened for user alice.smith(uid=1000) by (uid=0)",
        "session opened for user alice.smith by root",
        "Failed password for alice.smith from web01.corp.example.test",
    ],
)
def test_a_registered_dotted_username_passes_both_gates(repo: Repo, text: str) -> None:
    repo.registry(exam_1=READER)
    write_item(repo, stem=code_stem(text))
    both_pass(repo)


@pytest.mark.parametrize(
    ("text", "value"),
    [
        ("Failed password for mallory.jones from 192.0.2.5", "mallory.jones"),
        ("Connection closed by invalid user mallory 2001:db8::5 port 22", "mallory"),
        ("Invalid user mallory.jones from 192.0.2.5 port 22", "mallory.jones"),
        ("session opened for user mallory.jones by root", "mallory.jones"),
    ],
)
def test_an_unregistered_dotted_username_fails_as_a_username_only(
    repo: Repo, text: str, value: str
) -> None:
    repo.registry(exam_1=READER)
    write_item(repo, stem=code_stem(text))
    passing(repo.safety())
    failing(repo.registry_check(), ITEM, value, "username is not registered in exam-1")
    assert "domain" not in repo.registry_check()[2]


def test_the_address_of_an_authentication_line_is_still_checked(repo: Repo) -> None:
    repo.registry(exam_1=READER)
    write_item(repo, stem=code_stem("Failed password for alice.smith from 192.0.3.5"))
    both_fail(repo, "192.0.3.5")


def test_a_username_does_not_hide_a_host_next_to_it(repo: Repo) -> None:
    repo.registry(exam_1=READER)
    write_item(repo, stem=code_stem("Failed password for alice.smith from bank.co"))
    failing(repo.registry_check(), ITEM, "bank.co", "domain is not registered")


# 5. A dotted field label before an address value


@pytest.mark.parametrize(
    "text",
    [
        "src.ip: 192.0.2.7 dst.ip: 2001:db8::5",
        "src.ip:192.0.2.7 dst.ip:2001:db8::5",
        "src.ip:192.0.2.7\ndst.ip:2001:db8::5",
        "The fields src.ip:192.0.2.7 and dst.ip:2001:db8::5 appear.",
        "source.address:192.0.2.7 destination.address:2001:db8::5",
        "ip.src:192.0.2.7 ip.dst:2001:db8::5",
        "client.ip:[2001:db8::5]",
    ],
)
def test_dotted_field_labels_are_not_hosts_and_their_values_are_read(repo: Repo, text: str) -> None:
    repo.registry(exam_1=READER)
    write_item(repo, stem=text)
    both_pass(repo)
    write_item(repo, stem=code_stem(text))
    both_pass(repo)


@pytest.mark.parametrize(
    ("text", "value"),
    [
        ("src.ip:192.0.2.7 dst.ip:2001:db9::5", "2001:db9::5"),
        ("dst.ip:2001:db9::5", "2001:db9::5"),
        ("dst.ip:2001:db9::5.443", "2001:db9::5.443"),
        ("src.ip:8.8.8.8 dst.ip:2001:db8::5", "8.8.8.8"),
        ("src.ip:192.0.2.7 dst.ip:2606:4700::1111", "2606:4700::1111"),
        ("evil.com:2001:db9::5", "2001:db9::5"),
    ],
)
def test_the_value_after_a_dotted_label_is_checked(repo: Repo, text: str, value: str) -> None:
    repo.registry(exam_1=READER)
    write_item(repo, stem=text)
    both_fail(repo, value)


def test_a_dotted_label_that_is_not_a_field_name_is_still_a_host(repo: Repo) -> None:
    repo.registry(exam_1=READER)
    for text in ("evil.com:2001:db8::5", "evil.com:192.0.2.7", "evil.co:443"):
        write_item(repo, stem=text)
        failing(repo.registry_check(), ITEM, "evil.co", "domain is not registered")


def test_an_unregistered_reserved_value_after_a_dotted_label_fails_ownership(repo: Repo) -> None:
    repo.registry(exam_1=READER)
    write_item(repo, stem="src.ip:198.51.100.7 dst.ip:2001:db8::5")
    passing(repo.safety())
    failing(repo.registry_check(), "198.51.100.7")
    assert "src.ip" not in repo.registry_check()[2]


# 6. Organizations are read one at a time, whatever the case


@pytest.mark.parametrize(
    ("text", "value"),
    [
        ("Harbor Point Inc and Lakeview Inc met.", "Harbor Point Inc"),
        ("Lakeview Inc and Harbor Point Inc met.", "Harbor Point Inc"),
        ("Harbor Point Inc, Lakeview Inc met.", "Harbor Point Inc"),
        ("Harbor Point, Inc. and Lakeview, Inc. met.", "Harbor Point, Inc."),
        ("Harbor Point Inc and Lakeview Inc.", "Harbor Point Inc"),
        ("HARBOR POINT, INC. met.", "HARBOR POINT, INC."),
        ("HARBOR POINT INC met.", "HARBOR POINT INC"),
        ("HARBOR POINT, INC. and LAKEVIEW, INC. met.", "HARBOR POINT, INC."),
        ("Harbor Point CORP and Lakeview Inc met.", "Harbor Point CORP"),
        ("Harbor Point LLC and Lakeview Inc met.", "Harbor Point LLC"),
    ],
)
def test_an_unregistered_organization_beside_a_registered_one_fails(
    repo: Repo, text: str, value: str
) -> None:
    repo.registry(exam_1=LAKEVIEW)
    write_item(repo, stem=text)
    failing(repo.registry_check(), ITEM, value, "organization is not registered in exam-1")
    assert "Lakeview" not in repo.registry_check()[2].replace("Lakeview, Inc.", "")


@pytest.mark.parametrize(
    "text",
    [
        "Lakeview Inc met.",
        "Lakeview, Inc. met.",
        "LAKEVIEW, INC. met.",
        "LAKEVIEW INC met.",
        "Lakeview Inc and Lakeview, Inc. and LAKEVIEW INC. met.",
        "Lakeview Inc, Lakeview, Inc., and LAKEVIEW, INC. met.",
        "Ask Lakeview, Inc. about it.",
        "A clerk at LAKEVIEW,  INC. wrote.",
        "The Lakeview, Inc. clerk wrote.",
    ],
)
def test_every_written_form_of_a_registered_organization_passes(repo: Repo, text: str) -> None:
    repo.registry(exam_1=LAKEVIEW)
    write_item(repo, stem=text)
    both_pass(repo)


def test_an_organization_of_another_exam_is_found_in_capitals(repo: Repo) -> None:
    repo.registry(exam_1={"hostnames": ["web01"]}, exam_2={"organizations": ["Lakeview, Inc."]})
    write_item(repo, stem="A clerk at LAKEVIEW, INC. wrote.")
    failing(repo.registry_check(), "LAKEVIEW, INC.", "namespace exam-2")


@pytest.mark.parametrize(
    "text",
    [
        "The INC. and the CORP. columns are listed.",
        "An INC value, a CORP value and a PLC value.",
        "The SCADA PLC controls a pump.",
    ],
)
def test_a_capitalized_legal_form_alone_is_not_an_organization(repo: Repo, text: str) -> None:
    repo.registry(exam_1=LAKEVIEW)
    write_item(repo, stem=text)
    both_pass(repo)


# 7. A Host header of a message block needs registration like a Host header in code


def message(headers: list[tuple[str, str]], body: str = "Body.") -> list[dict[str, Any]]:
    return [
        {
            "type": "message",
            "headers": [{"name": name, "value": value} for name, value in headers],
            "body": [{"type": "paragraph", "text": body}],
        }
    ]


def test_a_message_host_header_must_be_registered_like_code(repo: Repo) -> None:
    for stem in (message([("Host", "router")]), code_stem("Host: router")):
        write_item(repo, stem=stem)
        repo.registry(exam_1={"hostnames": ["web01"]})
        failing(repo.registry_check(), ITEM, "router", "hostname is not registered in exam-1")
        repo.registry(exam_1={"hostnames": ["web01", "router"]})
        passing(repo.registry_check())


@pytest.mark.parametrize(
    ("name", "value", "needle"),
    [
        ("Host", "192.0.3.9", "192.0.3.9"),
        ("host", "[2001:db9::5]:443", "2001:db9::5"),
        ("HOST", "web99.other.example.test:8443", "web99.other.example.test"),
        ("Host", "192.0.2.0/23", "192.0.2.0/23"),
        ("Host", "local.test%2eoutside.co", "local.test%2eoutside.co"),
    ],
)
def test_a_message_host_header_value_is_read_as_a_host(
    repo: Repo, name: str, value: str, needle: str
) -> None:
    repo.registry(exam_1=READER)
    write_item(repo, stem=message([("Subject", "Hello"), (name, value)]))
    failing(repo.registry_check(), ITEM, needle)


def test_a_registered_message_host_header_passes(repo: Repo) -> None:
    repo.registry(exam_1=READER)
    write_item(repo, stem=message([("Host", "router"), ("Host", "web01.corp.example.test:8443")]))
    both_pass(repo)
    write_item(repo, stem=message([("Host", "192.0.2.5"), ("Host", "[2001:db8::5]:443")]))
    both_pass(repo)


def test_a_message_host_header_of_another_exam_fails(repo: Repo) -> None:
    repo.registry(exam_1={"hostnames": ["web01"]}, exam_2={"hostnames": ["router"]})
    write_item(repo, stem=message([("Host", "router")]))
    failing(repo.registry_check(), "router", "belongs to namespace exam-2, not exam-1")


def test_other_message_headers_are_not_host_headers(repo: Repo) -> None:
    repo.registry(exam_1=READER)
    write_item(
        repo,
        stem=message(
            [("Subject", "Host: unknownhost"), ("X-Hostname", "unknownhost"), ("To", "Bob")]
        ),
    )
    passing(repo.registry_check())


def test_prose_that_starts_a_line_with_host_is_not_a_host_header(repo: Repo) -> None:
    repo.registry(exam_1=READER)
    write_item(repo, stem="Host: router\nstays prose here.")
    passing(repo.registry_check())


@pytest.mark.parametrize("prefix", ["Harbor", "Harbor and"])
def test_registered_suffix_does_not_own_a_longer_name(repo: Repo, prefix: str) -> None:
    repo.registry(exam_1=LAKEVIEW)
    write_item(repo, stem=f"{prefix} Lakeview Inc met.")
    failing(repo.registry_check(), "organization is not registered in exam-1")


@pytest.mark.parametrize("mode", ["755", "g-x,o=x"])
def test_chmod_file_operand_is_not_a_domain(repo: Repo, mode: str) -> None:
    repo.registry(exam_1={"file_names": ["run.sh"]})
    write_item(repo, stem=f"chmod {mode} run.sh")
    both_pass(repo)


def test_uppercase_conjunction_separates_companies(repo: Repo) -> None:
    repo.registry(exam_1={"organizations": ["Lakeview Inc", "North Ridge High School Inc"]})
    write_item(repo, stem="LAKEVIEW INC AND NORTH RIDGE HIGH SCHOOL INC")
    both_pass(repo)
