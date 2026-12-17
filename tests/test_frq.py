from __future__ import annotations

import copy
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
import yaml
from apcy.frq import FRQ_HOOKS, check_file, frq_problems
from apcy.yamlio import load_yaml

FIXTURE = Path("exams/fixtures/fx-full/frq.yaml")
ALL_FIXTURES = sorted(Path("exams/fixtures").glob("*/frq.yaml"))

RULE_COLUMNS = ["rule", "action", "direction", "protocol", "port", "source"]
LISTING = "-rw-r--r-- 1 user group 12 Jan 1 00:00 fixture.conf"


@pytest.fixture
def frq() -> dict[str, Any]:
    record = load_yaml(FIXTURE)
    record["exam"] = "exam-1"
    for row in record["sources"][0]["blocks"][0]["rows"]:
        row["text"] = f"Mar  5 00:0{row['n']}:00 desk systemd[1]: Started task."
    return record


def messages(frq: dict[str, Any], *, path: Path | None = None) -> list[str]:
    problems, _ = frq_problems(frq, path=path)
    return [f"{field}: {message}" for field, message in problems]


def add_rule_table(frq: dict[str, Any], rows: list[list[str]]) -> None:
    frq["sources"].append(
        {
            "id": "S7",
            "title": "Placeholder firewall rules",
            "kind": "table",
            "blocks": [{"type": "table", "columns": RULE_COLUMNS, "rows": rows}],
        }
    )


def add_listing(frq: dict[str, Any], text: str = LISTING) -> None:
    frq["sources"].append(
        {
            "id": "S7",
            "title": "Placeholder permission listing",
            "kind": "mixed",
            "blocks": [{"type": "code", "variant": "terminal", "text": text}],
        }
    )


def verify(frq: dict[str, Any], **fields: Any) -> None:
    frq["parts"][0]["verification"] = {"kind": "computed", "criterion": "a-r1", **fields}


def test_fx_full_frq_passes() -> None:
    assert messages(load_yaml(FIXTURE), path=FIXTURE) == []


def test_check_reports_criterion_counts() -> None:
    errors, script_verified, judgment_only = check_file(FIXTURE)
    assert errors == []
    assert (script_verified, judgment_only) == (0, 14)


@pytest.mark.parametrize("path", ALL_FIXTURES, ids=lambda p: p.parent.name)
def test_every_fixture_frq_passes_check_file(path: Path) -> None:
    assert check_file(path)[0] == []


def test_partial_fixtures_are_exempt_only_at_their_fixture_path(tmp_path: Path) -> None:
    for name in ("fx-mini", "fx-verify"):
        copy_path = tmp_path / "exams" / name / "frq.yaml"
        copy_path.parent.mkdir(parents=True)
        shutil.copy(Path("exams/fixtures") / name / "frq.yaml", copy_path)
        errors = check_file(copy_path)[0]
        assert any("criteria total 4; expected 14" in error for error in errors), name
        assert any("categories 2 or 3" in error for error in errors), name
        assert any("part letters must be exactly A-E" in error for error in errors), name


def test_partial_fixture_still_gets_the_other_checks() -> None:
    mini = copy.deepcopy(load_yaml(Path("exams/fixtures/fx-mini/frq.yaml")))
    mini["parts"][0]["no_earn_rules"].clear()
    mini["parts"][0]["no_earn_examples"].clear()
    assert any(
        "no-earn" in error for error in messages(mini, path=Path("exams/fixtures/fx-mini/frq.yaml"))
    )


def test_seeded_total_of_13_names_parts(frq: dict[str, Any]) -> None:
    frq["parts"][-1]["earn_rules"][-1]["points"] = 0
    assert any(e.startswith("parts: criteria total 13") for e in messages(frq))


def test_earn_rule_worth_two_names_part_and_field(frq: dict[str, Any]) -> None:
    frq["parts"][1]["earn_rules"][0]["points"] = 2
    assert any("parts[1]" in e and "earn_rules[0].points" in e for e in messages(frq))


def test_missing_part_letter_is_reported(frq: dict[str, Any]) -> None:
    frq["parts"] = [part for part in frq["parts"] if part["part"] != "D"]
    assert any("part letters must be exactly A-E" in e for e in messages(frq))


def test_nonexistent_evidence_row_is_reported(frq: dict[str, Any]) -> None:
    frq["parts"][0]["evidence_rows"][0]["row"] = 99
    assert any("parts[0] (A).evidence_rows[0]" in e and "row 99" in e for e in messages(frq))


def test_backwards_timestamp_is_reported(frq: dict[str, Any]) -> None:
    frq["sources"][0]["blocks"][0]["rows"][2]["text"] = (
        "Mar  5 00:00:30 desk systemd[1]: Started task."
    )
    assert any("timestamp decreases" in e and "rows[2]" in e for e in messages(frq))


def test_mixed_timestamp_zones_are_reported_not_a_crash() -> None:
    frq = load_yaml(FIXTURE)
    frq["sources"][0]["blocks"][0]["rows"][1]["text"] = (
        "2026-01-01T00:02:00 host-b fixture-daemon[2]: placeholder entry"
    )
    assert any("zone differs" in e and "rows[1]" in e for e in messages(frq, path=FIXTURE))


@pytest.mark.parametrize("suffix", [" port=70000", " dport 70000", " DPT=70000", " port=0"])
def test_invalid_port_is_reported(frq: dict[str, Any], suffix: str) -> None:
    frq["sources"][0]["blocks"][0]["rows"][0]["text"] += suffix
    assert any("is outside 1-65535" in e and "rows[0]" in e for e in messages(frq))


def test_valid_port_and_clock_time_are_not_reported(frq: dict[str, Any]) -> None:
    frq["sources"][0]["blocks"][0]["rows"][0]["text"] += " port=443 at 10:15:03"
    assert messages(frq) == []


@pytest.mark.parametrize("address", ["999.0.0.1", "10.0.0.256", "2001:db8::1::2"])
def test_invalid_address_is_reported(frq: dict[str, Any], address: str) -> None:
    frq["sources"][0]["blocks"][0]["rows"][0]["text"] += f" {address}"
    assert any("invalid address" in e and address in e for e in messages(frq))


def test_valid_ipv6_address_is_accepted(frq: dict[str, Any]) -> None:
    frq["sources"][0]["blocks"][0]["rows"][0]["text"] += " 2001:db8::1"
    assert messages(frq) == []


def test_row_outside_every_log_family_is_reported() -> None:
    frq = load_yaml(FIXTURE)
    frq["sources"][0]["blocks"][0]["rows"][0]["text"] = "2026-01-01T00:01:00Z nothing recognisable"
    assert any("log-family pattern" in e and "rows[0]" in e for e in messages(frq, path=FIXTURE))


# --- certified FRQ logs -----------------------------------------------------------------------


AUTH = "Mar  5 00:01:00 desk sshd[91]: Failed password for clerk from 192.0.2.8 port 443"
SYSTEM = "Mar  5 00:01:00 desk systemd[1]: Started task."
FIREWALL = (
    "Mar  5 00:01:00 desk kernel: [UFW BLOCK] IN=eth0 OUT= "
    "SRC=192.0.2.8 DST=192.0.2.4 PROTO=TCP PORT=443 SYN"
)
COMPACT = '[05/Mar/2026:00:01:00] "GET / HTTP/2" 200 18'
COMBINED = '192.0.2.8 - clerk [05/Mar/2026:00:01:00 +0000] "GET / HTTP/2" 200 18 "-" "-"'


def set_log(frq: dict[str, Any], text: str) -> list[dict[str, Any]]:
    rows = frq["sources"][0]["blocks"][0]["rows"]
    for row in rows:
        row["text"] = text
    return rows


@pytest.mark.parametrize("host", ["192.0.2.8", "[2001:db8::1]"])
def test_ports_attached_to_log_addresses_are_checked(frq: dict[str, Any], host: str) -> None:
    row = frq["sources"][0]["blocks"][0]["rows"][0]
    endpoint = AUTH.split(" from ")[0] + f" from {host}:"
    row["text"] = endpoint + "65535"
    assert messages(frq) == []
    for port in (0, 70000):
        row["text"] = endpoint + str(port)
        assert any(f"port {port} is outside" in e and "rows[0]" in e for e in messages(frq))


@pytest.mark.parametrize("path", ALL_FIXTURES)
def test_iso_logs_are_scoped_to_the_real_fixture_path(path: Path, tmp_path: Path) -> None:
    copied = tmp_path / path
    copied.parent.mkdir(parents=True)
    shutil.copy(path, copied)
    assert any("rows[0].text" in e for e in check_file(copied)[0])
    alias = tmp_path / "frq.yaml"
    alias.symlink_to(path.resolve())
    assert any("rows[0].text" in e for e in check_file(alias)[0])
    assert any("rows[0].text" in e for e in messages(load_yaml(path)))
    wrong_exam = load_yaml(path)
    wrong_exam["exam"] = "exam-1"
    assert any("rows[0].text" in e for e in messages(wrong_exam, path=path))


@pytest.mark.parametrize("line", [AUTH, SYSTEM, FIREWALL, COMPACT, COMBINED])
def test_each_production_format_checks_calendar_and_order(
    frq: dict[str, Any], line: str, tmp_path: Path
) -> None:
    rows = set_log(frq, line)
    path = tmp_path / "frq.yaml"
    path.write_text(yaml.safe_dump(frq), encoding="utf-8")
    assert check_file(path) == ([], 0, 14)  # equal timestamps are allowed
    rows[1]["text"] = line.replace("00:01:00", "00:00:59")
    rows[2]["text"] = line.replace("Mar  5", "Feb 30").replace("05/Mar", "30/Feb")
    rows[3]["text"] = line.replace("00:01:00", "24:00:00")
    rows[4]["text"] = line.replace("Mar", "Foo")
    found = messages(frq)
    assert any("rows[1].text" in e and "timestamp decreases" in e for e in found)
    for index in (2, 3, 4):
        assert any(f"rows[{index}].text" in e and "timestamp" in e for e in found)


@pytest.mark.parametrize("line", [AUTH, SYSTEM, FIREWALL, COMBINED])
def test_numbered_records_accept_a_matching_prefix_only(frq: dict[str, Any], line: str) -> None:
    rows = set_log(frq, line)
    rows[-1].update(n=19, text=f"19 - {line}")
    frq["parts"][-1]["evidence_rows"][0]["row"] = 19
    assert messages(frq) == []
    rows[-1]["text"] = f"6 - {line}"
    assert any("rows[5].text" in e and "n=19" in e for e in messages(frq))


def test_production_row_numbers_increase_and_are_unique(frq: dict[str, Any]) -> None:
    rows = set_log(frq, AUTH)
    rows[2]["n"] = 1
    found = messages(frq)
    assert any("rows[2].n" in e for e in found)
    assert any("row number 1 appears more than once" in e for e in found)


def test_chronology_carries_across_blocks_in_a_mixed_source(frq: dict[str, Any]) -> None:
    source = frq["sources"][0]
    source["kind"] = "mixed"
    source["blocks"].append({"type": "log", "rows": [{"n": 7, "text": AUTH}]})
    assert any("blocks[1].rows[0]" in e and "timestamp decreases" in e for e in messages(frq))


def test_web_timestamps_compare_instants_and_reject_incomparable_rows(frq: dict[str, Any]) -> None:
    rows = set_log(frq, COMBINED)
    rows[1]["text"] = COMBINED.replace("00:01:00 +0000", "01:01:00 +0100")
    assert messages(frq) == []
    rows[1]["text"] = COMBINED.replace("+0000", "+0100")
    rows[2]["text"] = COMPACT
    rows[3]["text"] = AUTH
    found = messages(frq)
    assert any("rows[1]" in e and "timestamp decreases" in e for e in found)
    assert any("rows[2]" in e and "zone differs" in e for e in found)
    assert any("rows[3]" in e and "without years" in e for e in found)


@pytest.mark.parametrize(
    "line",
    [
        COMBINED.replace("+0000", "+0060"),
        COMBINED.replace("+0000", "-2400"),
        COMBINED.replace(" +0000", ""),
        COMBINED.replace("192.0.2.8", "invalid"),
        COMPACT.replace("HTTP/2", "HTTP/2.10"),
        COMPACT.replace("00:01:00", "00:01:00 +0100"),
        "1 - " + COMPACT,
        FIREWALL.replace("BLOCK", "DENY"),
        FIREWALL.replace("PORT=", "DPT="),
        FIREWALL.replace("[UFW BLOCK] ", ""),
        FIREWALL + " extra",
        FIREWALL.replace("192.0.2.4", "no-address"),
        FIREWALL.replace("443", "0"),
        FIREWALL.replace("443", "70000"),
        AUTH.replace("192.0.2.8", "192.0.2.0999"),
        AUTH.replace("443", "-1"),
        "2026-03-05 00:01:00 ARP Reply: 192.0.2.8 is-at 02:00:00:00:00:08",
        "2026-03-05T00:01:00Z desk sshd[1]: Session ended.",
    ],
)
def test_malformed_or_out_of_scope_production_row_fails(frq: dict[str, Any], line: str) -> None:
    frq["sources"][0]["blocks"][0]["rows"][0]["text"] = line
    assert any("sources[0].blocks[0].rows[0].text" in e for e in messages(frq))


def test_production_uses_the_profile_and_fails_closed(
    frq: dict[str, Any], monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    profile = load_yaml(Path("specs/calibration.yaml"))
    profile["formats"]["system_log"]["grammar"] = "cannot match a system row"
    path = tmp_path / "calibration.yaml"
    path.write_text(yaml.safe_dump(profile), encoding="utf-8")
    monkeypatch.setattr("apcy.frq.CALIBRATION", path)
    assert any("system_log log-family pattern" in e for e in messages(frq))
    path.unlink()
    assert any("cannot load log patterns" in e for e in messages(frq))


def test_category_one_skill_is_reported(frq: dict[str, Any]) -> None:
    frq["parts"][0]["skill"] = "1.A"
    assert any("parts[0] (A).skill" in e for e in messages(frq))


def test_category_one_in_assessed_skills_is_reported(frq: dict[str, Any]) -> None:
    frq["assessed_skills"].append("1.A")
    assert any(e.startswith("assessed_skills[") and "1.A" in e for e in messages(frq))


def test_verb_outside_allowed_set_is_reported(frq: dict[str, Any]) -> None:
    frq["parts"][0]["verb"] = "Propose"
    assert any("parts[0] (A).verb" in e for e in messages(frq))


def test_missing_no_earn_rule_and_example_is_reported(frq: dict[str, Any]) -> None:
    frq["parts"][0]["no_earn_rules"].clear()
    frq["parts"][0]["no_earn_examples"].clear()
    assert any("parts[0] (A).no_earn_rules" in e and "at least two" in e for e in messages(frq))


def test_missing_model_response_is_reported(frq: dict[str, Any]) -> None:
    frq["parts"][0]["model_response"] = []
    assert any("parts[0] (A).model_response" in e for e in messages(frq))


def test_response_citing_row_12_of_a_six_row_source_fails(frq: dict[str, Any]) -> None:
    frq["parts"][0]["model_response"][0]["text"] = "The event is in row 12 of S1."
    assert any("model_response" in e and "row 12" in e and "S1" in e for e in messages(frq))


def test_response_citing_an_existing_row_passes(frq: dict[str, Any]) -> None:
    frq["parts"][0]["model_response"][0]["text"] = "The event is in row 6 of S1."
    assert messages(frq) == []


def test_every_row_of_a_list_is_checked(frq: dict[str, Any]) -> None:
    frq["parts"][0]["model_response"][0]["text"] = "See rows 2, 3 and 11 of S1."
    found = messages(frq)
    assert any("row 11" in e for e in found)
    assert not any("row 2 " in e or "row 3 " in e for e in found)


@pytest.mark.parametrize(
    "text", ["S2 row 6 and S1 row 1", "row 6 of S2 and row 1 of S1", "S1 row 1 and S2 row 6"]
)
def test_citations_are_bound_to_their_own_source(frq: dict[str, Any], text: str) -> None:
    response = frq["parts"][0]["model_response"][0]
    response["text"] = text
    assert messages(frq) == ["parts[0] (A).model_response: cited row 6 does not exist in S2"]
    response["text"] = text.replace("6", "4")
    assert messages(frq) == []


def test_serial_comma_keeps_the_final_row_in_the_citation(frq: dict[str, Any]) -> None:
    rows = set_log(frq, SYSTEM)
    rows.extend({"n": n, "text": SYSTEM} for n in range(7, 11))
    frq["parts"][0]["model_response"][0]["text"] = "See rows 1, 2, and 12 of S1."
    assert messages(frq) == ["parts[0] (A).model_response: cited row 12 does not exist in S1"]


def test_example_and_note_citations_are_checked(frq: dict[str, Any]) -> None:
    frq["parts"][0]["earn_examples"] = ["The event appears in row 12 of S1.", "Another example."]
    frq["parts"][0]["notes"] = "Scorers may accept row 13 of S1."
    found = messages(frq)
    assert any("earn_examples" in e and "row 12" in e for e in found)
    assert any(".notes" in e and "row 13" in e for e in found)


# --- firewall verification -------------------------------------------------------------------


def test_inline_table_headers_and_cells_are_read_as_printed(
    frq: dict[str, Any], tmp_path: Path
) -> None:
    frq["sources"][1]["blocks"][0]["columns"][0] = [{"em": "ts"}]
    add_rule_table(frq, [["1", "Allow", "Inbound", "TCP", "443", "10.0.0.1"]])
    table = frq["sources"][-1]["blocks"][0]
    table["columns"] = [["ru", {"code": "le"}], *RULE_COLUMNS[1:]]
    table["rows"][0][1] = [{"em": "Allow"}]
    verify(
        frq,
        hook="frq.firewall-verdict",
        source="S7",
        packet="Inbound TCP port 443 from 10.0.0.1",
        expect="allow",
    )
    path = tmp_path / "frq.yaml"
    path.write_text(yaml.safe_dump(frq), encoding="utf-8")
    assert check_file(path) == ([], 1, 13)


def test_firewall_verdict_that_matches_the_table_is_script_verified(frq: dict[str, Any]) -> None:
    add_rule_table(frq, [["1", "Allow", "Inbound", "TCP", "443", "10.0.0.1"]])
    verify(
        frq,
        hook="frq.firewall-verdict",
        source="S7",
        packet="Inbound TCP port 443 from 10.0.0.1",
        expect="allow",
    )
    problems, verified = frq_problems(frq)
    assert problems == []
    assert verified == 1


def test_firewall_verdict_that_contradicts_the_table_fails(frq: dict[str, Any]) -> None:
    add_rule_table(frq, [["1", "Allow", "Inbound", "TCP", "443", "10.0.0.1"]])
    verify(
        frq,
        hook="frq.firewall-verdict",
        source="S7",
        packet="Inbound TCP port 443 from 10.0.0.1",
        expect="deny",
    )
    problems, verified = frq_problems(frq)
    assert verified == 0
    assert any(
        field == "parts[0] (A).verification" and "table gives allow (rule 1)" in message
        for field, message in problems
    )


def test_firewall_implicit_deny_is_the_verdict_for_an_unmatched_packet(frq: dict[str, Any]) -> None:
    add_rule_table(frq, [["1", "Allow", "Inbound", "TCP", "443", "10.0.0.1"]])
    verify(
        frq,
        hook="frq.firewall-verdict",
        source="S7",
        packet="Inbound TCP port 22 from 10.0.0.1",
        expect="allow",
    )
    assert any("implicit final decision" in e for e in messages(frq))


def test_unreadable_firewall_rule_table_is_reported(frq: dict[str, Any]) -> None:
    add_rule_table(frq, [["1", "Permit", "Inbound", "TCP", "443", "10.0.0.1"]])
    assert any("sources[6]" in e and "firewall rule table" in e for e in messages(frq))


def test_mixed_source_firewall_rules_are_checked_at_their_block(frq: dict[str, Any]) -> None:
    add_rule_table(frq, [["1", "Permit", "Inbound", "TCP", "443", "10.0.0.1"]])
    source = frq["sources"][-1]
    source.update(kind="mixed", title="Network settings")
    source["blocks"].insert(0, {"type": "paragraph", "text": "Inbound rules follow."})
    assert any("sources[6].blocks[1]" in e and "Permit" in e for e in messages(frq))


def test_firewall_verification_needs_a_rule_table_and_a_readable_packet(
    frq: dict[str, Any],
) -> None:
    verify(frq, hook="frq.firewall-verdict", source="S2", packet="x", expect="allow")
    assert any("no firewall rule table" in e for e in messages(frq))
    add_rule_table(frq, [["1", "Allow", "Inbound", "TCP", "443", "10.0.0.1"]])
    verify(frq, hook="frq.firewall-verdict", source="S7", packet="some packet", expect="allow")
    assert any("cannot recompute the firewall verdict" in e for e in messages(frq))
    verify(
        frq,
        hook="frq.firewall-verdict",
        source="S7",
        packet="Inbound TCP port 443 from 10.0.0.1",
        expect="maybe",
    )
    assert any("expect must be" in e for e in messages(frq))


# --- permission verification and Write commands ------------------------------------------------


def test_chmod_result_that_matches_the_listing_is_script_verified(frq: dict[str, Any]) -> None:
    add_listing(frq)
    verify(
        frq,
        hook="frq.chmod-result",
        source="S7",
        file="fixture.conf",
        command="chmod 600 fixture.conf",
        expect="rw-------",
    )
    problems, verified = frq_problems(frq)
    assert (problems, verified) == ([], 1)


def test_chmod_that_does_not_give_the_stated_result_fails(frq: dict[str, Any]) -> None:
    add_listing(frq)
    verify(
        frq,
        hook="frq.chmod-result",
        source="S7",
        file="fixture.conf",
        command="chmod 600 fixture.conf",
        expect="rw-r--r--",
    )
    problems, verified = frq_problems(frq)
    assert verified == 0
    assert any(
        field == "parts[0] (A).verification" and "gives rw-------" in message
        for field, message in problems
    )


def test_symbolic_chmod_is_computed_by_the_helper(frq: dict[str, Any]) -> None:
    add_listing(frq)
    verify(
        frq,
        hook="frq.chmod-result",
        source="S7",
        file="fixture.conf",
        command="chmod -R g+w,o-r fixture.conf",
        expect="rw-rw----",
    )
    assert messages(frq) == []


def test_chmod_verification_must_name_a_listed_file_and_command(frq: dict[str, Any]) -> None:
    add_listing(frq)
    verify(
        frq,
        hook="frq.chmod-result",
        source="S7",
        file="other.conf",
        command="chmod 600 other.conf",
        expect="rw-------",
    )
    assert any("exactly once" in e for e in messages(frq))
    verify(
        frq,
        hook="frq.chmod-result",
        source="S7",
        file="fixture.conf",
        command="chmod 600 other.conf",
        expect="rw-------",
    )
    assert any("does not name file" in e for e in messages(frq))
    verify(
        frq,
        hook="frq.chmod-result",
        source="S7",
        file="fixture.conf",
        command="chmod fixture.conf",
        expect="rw-------",
    )
    assert any("cannot recompute the chmod result" in e for e in messages(frq))


def test_permission_source_line_that_does_not_parse_is_reported(frq: dict[str, Any]) -> None:
    add_listing(frq, "not-a-mode fixture.conf")
    assert any("permission listing does not parse" in e for e in messages(frq))


@pytest.mark.parametrize("title", ["Permission listing", "Server settings"])
def test_permission_mode_alone_is_an_incomplete_listing(frq: dict[str, Any], title: str) -> None:
    add_listing(frq, f"{LISTING}\n-rw-r--r--")
    frq["sources"][-1]["title"] = title
    assert any("lines[1]" in e and "permission listing" in e for e in messages(frq))


def test_blank_lines_in_a_permission_source_are_ignored(frq: dict[str, Any]) -> None:
    add_listing(frq, f"\n{LISTING}\n\n")
    assert messages(frq) == []


def test_write_part_without_a_chmod_command_is_reported(frq: dict[str, Any]) -> None:
    frq["parts"][-1]["model_response"][0]["text"] = "Make the file private."
    assert any("parts[5] (E).model_response" in e and "chmod command" in e for e in messages(frq))


@pytest.mark.parametrize("mode", ["invalid", "999", "u+q"])
def test_write_command_mode_is_parsed_by_helper(frq: dict[str, Any], mode: str) -> None:
    frq["parts"][-1]["model_response"][0]["text"] = f"Run `chmod {mode} fixture.conf`."
    assert any("chmod command does not parse" in e for e in messages(frq))


@pytest.mark.parametrize(
    "command",
    ["chmod -R 755 fixture.dir", "chmod -- -w fixture.conf", "chmod u=rw,g=r,o= fixture.conf"],
)
def test_write_command_with_flags_or_symbolic_mode_is_accepted(
    frq: dict[str, Any], command: str
) -> None:
    frq["parts"][-1]["model_response"][0]["text"] = f"Run `{command}`."
    assert messages(frq) == []


def test_every_chmod_command_in_a_write_response_is_parsed(frq: dict[str, Any]) -> None:
    frq["parts"][-1]["model_response"][0]["text"] = "Run `chmod 640 a.conf`, then `chmod zz b`."
    assert any("chmod command does not parse" in e for e in messages(frq))


def computed_write(frq: dict[str, Any]) -> dict[str, Any]:
    add_listing(frq)
    part = frq["parts"][-1]
    part["verification"] = {
        "kind": "computed",
        "criterion": "e-r1",
        "hook": "frq.chmod-result",
        "source": "S7",
        "file": "fixture.conf",
        "command": "chmod 640 fixture.conf",
        "expect": "640",
    }
    return part


def test_computed_write_matches_inline_command_and_filename(frq: dict[str, Any]) -> None:
    part = computed_write(frq)
    assert frq_problems(frq) == ([], 1)
    part["model_response"][0]["text"] = ["Run ", {"code": "chmod  -R g+w,o-r fixture.conf"}, "."]
    part["verification"].update(command="chmod -R g+w,o-r fixture.conf", expect="660")
    assert frq_problems(frq) == ([], 1)


@pytest.mark.parametrize("location", ["prompt", "source", "model_response"])
def test_computed_write_uses_the_printed_umask(frq: dict[str, Any], location: str) -> None:
    part = computed_write(frq)
    command = "chmod +w fixture.conf"
    part["verification"].update(command=command, expect="666")
    part["model_response"] = [{"type": "code", "text": command}]
    if location == "source":
        frq["sources"][-1]["blocks"][0]["text"] += "\numask 000"
    elif location == "prompt":
        part["prompt"][0]["text"] = ["With ", {"code": "umask 000"}, ", set the mode."]
    else:
        part["model_response"][0]["text"] = f"umask 000\n{command}"
    assert frq_problems(frq) == ([], 1)
    part["verification"]["expect"] = "644"
    problems, verified = frq_problems(frq)
    assert verified == 0
    assert any("gives rw-rw-rw-" in message for _, message in problems)


def test_only_setup_before_chmod_affects_the_result(frq: dict[str, Any]) -> None:
    part = computed_write(frq)
    command = "chmod +w fixture.conf"
    part["verification"].update(command=command, expect="644")
    part["model_response"] = [{"type": "code", "text": f"{command}\numask 000\n"}]
    assert frq_problems(frq) == ([], 1)


def test_incomplete_listing_cannot_verify_chmod(frq: dict[str, Any]) -> None:
    computed_write(frq)
    frq["sources"][-1]["blocks"][0]["text"] = "-rw-r--r-- fixture.conf"
    problems, verified = frq_problems(frq)
    assert verified == 0
    assert any("permission listing" in message for _, message in problems)


@pytest.mark.parametrize(
    "block",
    [
        {"type": "code", "text": "chmod 640 fixture.conf."},
        {"type": "paragraph", "text": ["Run ", {"code": "chmod 640 fixture.conf."}]},
    ],
)
def test_computed_write_keeps_literal_filename_punctuation(
    frq: dict[str, Any], block: dict[str, Any]
) -> None:
    part = computed_write(frq)
    part["model_response"] = [block]
    problems, verified = frq_problems(frq)
    assert verified == 0
    assert any("model_response" in message for _, message in problems)
    part["model_response"] = [{"type": "paragraph", "text": "Run chmod 640 fixture.conf."}]
    assert frq_problems(frq) == ([], 1)


@pytest.mark.parametrize(
    "response",
    [
        "chmod 600 fixture.conf",
        "chmod -R 640 fixture.conf",
        "chmod 640 fixture.conf.bak",
        "chmod 640 other.conf instead of fixture.conf",
        "chmod 640",
        "chmod 640 fixture.conf; chmod 777 fixture.conf",
        "Make it private.",
    ],
)
def test_computed_write_must_agree_with_printed_command(frq: dict[str, Any], response: str) -> None:
    part = computed_write(frq)
    part["model_response"][0]["text"] = response
    problems, verified = frq_problems(frq)
    assert verified == 0
    assert any("parts[5] (E).verification" in field for field, _ in problems)


# --- invented verification hooks ---------------------------------------------------------------


@pytest.mark.parametrize(
    "hook",
    [
        "firewall.packet-allowed",  # an item hook: the item runner never reads FRQ parts
        "permissions.chmod-result",
        "frq.invented-hook",
        "totally-made-up",
    ],
)
def test_computed_part_with_an_unsupported_hook_fails_and_is_not_counted(
    frq: dict[str, Any], hook: str
) -> None:
    verify(frq, hook=hook, source="S1", expect="allow")
    problems, verified = frq_problems(frq)
    assert verified == 0
    assert any(
        field == "parts[0] (A).verification.hook" and "not an FRQ verification hook" in message
        for field, message in problems
    )


def test_unsupported_hook_is_rejected_by_check_file_and_not_reported_as_passing(
    tmp_path: Path,
) -> None:
    record = copy.deepcopy(load_yaml(FIXTURE))
    verify(record, hook="made.up-hook", source="S1", expect="x")
    path = tmp_path / "exams" / "exam-1" / "frq.yaml"
    path.parent.mkdir(parents=True)
    path.write_text(yaml.safe_dump(record, sort_keys=False), encoding="utf-8")
    errors, verified, _ = check_file(path)
    assert verified == 0
    assert any("parts[0] (A).verification.hook" in error for error in errors)


def test_computed_part_must_name_a_criterion_and_source_of_the_record(frq: dict[str, Any]) -> None:
    add_listing(frq)
    verify(frq, hook="frq.chmod-result", source="S7", file="fixture.conf", expect="rw-------")
    frq["parts"][0]["verification"]["criterion"] = "no-such-rule"
    frq["parts"][0]["verification"]["command"] = "chmod 600 fixture.conf"
    assert any("verification.criterion" in e and "no-such-rule" in e for e in messages(frq))
    frq["parts"][0]["verification"]["criterion"] = "a-r1"
    frq["parts"][0]["verification"]["source"] = "S9"
    assert any("verification.source" in e and "S9" in e for e in messages(frq))


def test_same_criterion_verified_twice_counts_once(frq: dict[str, Any]) -> None:
    add_listing(frq)
    verify(
        frq,
        hook="frq.chmod-result",
        source="S7",
        file="fixture.conf",
        command="chmod 600 fixture.conf",
        expect="rw-------",
    )
    assert frq_problems(frq)[1] == 1


@pytest.mark.parametrize(
    "extra",
    [{"criterion": "a-r1"}, {"packet": "x"}, {"source": "S1"}],
)
def test_schema_rejects_arguments_on_a_judgment_only_part(
    tmp_path: Path, extra: dict[str, str]
) -> None:
    record = copy.deepcopy(load_yaml(FIXTURE))
    record["parts"][0]["verification"].update(extra)
    path = tmp_path / "frq.yaml"
    path.write_text(yaml.safe_dump(record, sort_keys=False), encoding="utf-8")
    assert any("parts[0].verification" in error for error in check_file(path)[0])


def test_schema_requires_arguments_on_a_computed_part(tmp_path: Path) -> None:
    record = copy.deepcopy(load_yaml(FIXTURE))
    record["parts"][0]["verification"] = {"kind": "computed", "hook": "frq.chmod-result"}
    path = tmp_path / "frq.yaml"
    path.write_text(yaml.safe_dump(record, sort_keys=False), encoding="utf-8")
    errors, _, _ = check_file(path)
    for field in ("criterion", "source", "expect"):
        assert any(f"parts[0].verification.{field}" in error for error in errors)


def test_file_counts_only_matching_computed_write(frq: dict[str, Any], tmp_path: Path) -> None:
    part = computed_write(frq)
    path = tmp_path / "frq.yaml"
    path.write_text(yaml.safe_dump(frq), encoding="utf-8")
    assert check_file(path) == ([], 1, 13)
    part["model_response"][0]["text"] = "chmod 600 fixture.conf"
    path.write_text(yaml.safe_dump(frq), encoding="utf-8")
    errors, verified, judgment = check_file(path)
    assert (verified, judgment) == (0, 14)
    assert any("parts[5] (E).verification" in e and "model_response" in e for e in errors)


def test_supported_hooks_are_the_documented_pair() -> None:
    assert FRQ_HOOKS == ("frq.firewall-verdict", "frq.chmod-result")


# --- the commands ------------------------------------------------------------------------------


def run_apcy(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "apcy.cli", *args], capture_output=True, text=True, check=False
    )


def test_frq_check_command_reports_counts_and_exit_status() -> None:
    result = run_apcy("frq", "check", str(FIXTURE))
    assert result.returncode == 0, result.stderr
    assert "0 script-verified, 14 judgment-only" in result.stdout


def test_frq_gate_covers_every_fixture_frq_and_fails_on_a_seeded_defect(tmp_path: Path) -> None:
    result = run_apcy("frq", "gate")
    assert result.returncode == 0, result.stderr
    for path in ALL_FIXTURES:
        assert f"{path}: FRQ passes" in result.stdout
    seeded = copy.deepcopy(load_yaml(FIXTURE))
    seeded["parts"][0]["verb"] = "Propose"
    path = tmp_path / "frq.yaml"
    path.write_text(yaml.safe_dump(seeded, sort_keys=False), encoding="utf-8")
    failed = run_apcy("frq", "check", str(path))
    assert failed.returncode == 1
    assert "parts[0] (A).verb" in failed.stderr


def test_gate_is_registered_in_make_check() -> None:
    lines = Path("registry/gates.txt").read_text(encoding="utf-8").splitlines()
    assert lines.count("uv run apcy frq gate") == 1
