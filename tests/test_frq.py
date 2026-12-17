from __future__ import annotations

import copy
from pathlib import Path

import pytest
from apcy.frq import check_file, frq_problems, helper_availability
from apcy.yamlio import load_yaml

FIXTURE = Path("exams/fixtures/fx-full/frq.yaml")


@pytest.fixture
def frq() -> dict:
    return copy.deepcopy(load_yaml(FIXTURE))


def messages(frq: dict) -> list[str]:
    return [f"{field}: {message}" for field, message in frq_problems(frq)]


def test_fx_full_frq_passes() -> None:
    assert messages(load_yaml(FIXTURE)) == []


def test_check_reports_criterion_counts() -> None:
    errors, script_verified, judgment_only = check_file(FIXTURE)
    assert errors == []
    assert (script_verified, judgment_only) == (0, 14)


def test_criteria_total_13_fails_with_total_field(frq: dict) -> None:
    frq["parts"][-1]["earn_rules"][-1]["points"] = 0
    errors = messages(frq)
    assert any("criteria total 13" in error and "parts" in error for error in errors)


def test_nonexistent_evidence_row_is_reported(frq: dict) -> None:
    frq["parts"][0]["evidence_rows"][0]["row"] = 99
    assert any("evidence_rows" in error and "row 99" in error for error in messages(frq))


def test_backwards_timestamp_is_reported(frq: dict) -> None:
    frq["sources"][0]["blocks"][0]["rows"][2]["text"] = (
        "2026-01-01T00:00:30Z host-b fixture-daemon[2]: placeholder entry"
    )
    assert any("timestamp decreases" in error and "rows[2]" in error for error in messages(frq))


def test_invalid_port_is_reported(frq: dict) -> None:
    frq["sources"][0]["blocks"][0]["rows"][0]["text"] += " port=70000"
    assert any("port 70000" in error and "rows[0]" in error for error in messages(frq))


def test_invalid_address_is_reported(frq: dict) -> None:
    frq["sources"][0]["blocks"][0]["rows"][0]["text"] += " 999.0.0.1"
    assert any("invalid address" in error and "999.0.0.1" in error for error in messages(frq))


def test_category_one_skill_is_reported(frq: dict) -> None:
    frq["parts"][0]["skill"] = "1.A"
    assert any("parts[0]" in error and ".skill:" in error for error in messages(frq))


def test_verb_outside_allowed_set_is_reported(frq: dict) -> None:
    frq["parts"][0]["verb"] = "Propose"
    assert any("parts[0]" in error and ".verb:" in error for error in messages(frq))


def test_missing_no_earn_rule_and_example_is_reported(frq: dict) -> None:
    frq["parts"][0]["no_earn_rules"].clear()
    frq["parts"][0]["no_earn_examples"].clear()
    assert any("no-earn" in error and "at least two" in error for error in messages(frq))


def test_response_row_citation_is_checked_against_named_source(frq: dict) -> None:
    frq["parts"][0]["model_response"][0]["text"] = "The event is in row 12 of S1."
    assert any("model_response" in error and "row 12" in error for error in messages(frq))


def test_example_row_citation_is_checked(frq: dict) -> None:
    frq["parts"][0]["earn_examples"] = ["The event appears in row 12 of S1.", "Another example."]
    assert any("model_response" in error and "row 12" in error for error in messages(frq))


@pytest.mark.skipif(not helper_availability(), reason="A0.5 helper overlay is not installed")
def test_firewall_verdict_must_match_helper_result(frq: dict) -> None:
    frq["sources"][1]["blocks"][0].update(
        columns=["rule", "action", "direction", "protocol", "port", "source"],
        rows=[["1", "Allow", "Inbound", "TCP", "443", "10.0.0.1"]],
    )
    frq["parts"][0]["verification"]["hook"] = "packet: Inbound TCP port 443 from 10.0.0.1 => deny"
    assert any("table gives allow" in error for error in messages(frq))


@pytest.mark.skipif(not helper_availability(), reason="A0.5 helper overlay is not installed")
def test_chmod_result_must_match_helper_result(frq: dict) -> None:
    frq["sources"].append(
        {
            "id": "S7",
            "title": "Placeholder permission listing",
            "kind": "excerpt",
            "blocks": [{"type": "code", "variant": "plain", "text": "-rw-r--r-- fixture.conf"}],
        }
    )
    frq["parts"][0]["verification"]["hook"] = "file=fixture.conf chmod 600 => rw-r--r--"
    assert any("chmod gives" in error for error in messages(frq))


@pytest.mark.skipif(not helper_availability(), reason="A0.5 helper overlay is not installed")
def test_firewall_rule_table_is_parsed_by_helper(frq: dict) -> None:
    frq["sources"][1]["blocks"][0].update(
        columns=["rule", "action", "direction", "protocol", "port", "source"],
        rows=[["1", "Permit", "Inbound", "TCP", "443", "10.0.0.1"]],
    )
    assert any("firewall table" in error for error in messages(frq))


@pytest.mark.skipif(not helper_availability(), reason="A0.5 helper overlay is not installed")
def test_write_command_mode_is_parsed_by_helper(frq: dict) -> None:
    frq["parts"][-1]["model_response"][0]["text"] = "Run `chmod invalid fixture.conf`."
    assert any("chmod command does not parse" in error for error in messages(frq))


@pytest.mark.skipif(not helper_availability(), reason="A0.5 helper overlay is not installed")
def test_permission_source_lines_are_parsed_by_helper(frq: dict) -> None:
    frq["sources"].append(
        {
            "id": "S7",
            "title": "Placeholder permission listing",
            "kind": "excerpt",
            "blocks": [{"type": "code", "variant": "plain", "text": "not-a-mode fixture.conf"}],
        }
    )
    assert any("permission listing" in error for error in messages(frq))
