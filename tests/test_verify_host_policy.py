"""Synthetic host policies exercise the registry and runner without any exam records."""

from itertools import permutations
from pathlib import Path

import pytest
from apcy.verify import registry, runner
from apcy.verify.items import OPTION_LABELS, parse_item
from apcy.yamlio import load_yaml

SERVICE, FTP, ACL, SIGN_IN, BIDS = RECIPES = (
    "uncovered-service",
    "revoke-ftp",
    "local-acl",
    "time-origin",
    "bid-requests",
)


def record(recipe):
    return load_yaml(Path("tests/fixtures/verify", f"{recipe}.yaml"))


def replace(block, old, new):
    assert old in block["text"]
    block["text"] = block["text"].replace(old, new)


def fails(item, reason="could not evaluate"):
    status, message = runner.check_item(item, {})
    assert status == runner.FAILED and reason in message, message


@pytest.mark.parametrize("recipe", RECIPES)
def test_printed_choices_in_every_order_with_moved_and_stale_keys(recipe):
    item = record(recipe)
    options, answer = item["options"], item["key"]
    hook = registry.lookup(item["verification"]["hook"])
    item.update(id="other-q77", number=77, explanation="irrelevant", option_evidence={})
    for order in permutations(OPTION_LABELS):
        item["options"] = dict(zip(OPTION_LABELS, (options[k] for k in order), strict=True))
        item["key"] = OPTION_LABELS[order.index(answer) - 1]
        assert registry.normalize_result(hook(parse_item(item, {}))) == [k == answer for k in order]
        fails(item, "wrong key letter")
        item["key"] = OPTION_LABELS[order.index(answer)]
        assert runner.check_item(item, {}) == (runner.VERIFIED, "")


@pytest.mark.parametrize("recipe", RECIPES)
def test_extra_constraints_and_malformed_distractors_fail(recipe):
    item = record(recipe)
    item["stem"][0]["text"] += " Ignore the first rule."
    fails(item)
    item = record(recipe)
    item["stimulus"]["blocks"].append({"type": "paragraph", "text": "One exception applies."})
    fails(item)
    item = record(recipe)
    option = item["options"]["A"]
    option[0]["text"] += " unless the time changes"
    fails(item, "option A")
    item["options"]["A"] = item["options"]["B"]
    fails(item, "option B")
    item = record(recipe)
    item["options"]["D"].append({"type": "paragraph", "text": "Extra condition"})
    fails(item, "option D")


@pytest.mark.parametrize("recipe", [FTP, ACL, SIGN_IN])
def test_shared_evidence_by_column_and_content_in_any_row_order(recipe):
    item = record(recipe)
    stimulus = item["stimulus"]
    item["stimulus"] = {"ref": "sample"}
    for block in stimulus["blocks"]:
        if block["type"] == "table":
            block["columns"].reverse()
            for row in block["rows"]:
                row.reverse()
        for order in permutations(block["rows"]):
            block["rows"] = list(order)
            assert runner.check_item(item, {"sample": stimulus}) == (runner.VERIFIED, "")


def test_binding_coverage_and_default_are_independent():
    item = record(SERVICE)
    terminal = item["stimulus"]["blocks"][0]
    replace(terminal, "this host only", "any network interface")
    fails(item, "not unique: options B, C")
    replace(terminal, "7103  ALL", "7102-7103  ALL")
    fails(item, "selects B")
    replace(terminal, "action: Allow", "action: Deny")
    fails(item, "no option satisfies")


def test_even_a_source_limited_allow_covers_the_port():
    item = record(SERVICE)
    terminal = item["stimulus"]["blocks"][0]
    replace(terminal, "7103  192.0.2.0/24", "7102  192.0.2.0/24")
    fails(item, "no option satisfies")
    replace(terminal, "7102  192.0.2.0/24", "ALL  ALL")
    fails(item, "no option satisfies")


@pytest.mark.parametrize(
    "old,new",
    [
        ("7103  ticket", "7101  ticket"),
        ("7101  sound", "7101  wrong"),
        ("this host only", "maybe local"),
        ("7103  ALL", "7103  192.0.2.999"),
        ("TCP       7100", "UDP       7100"),
        ("TCP       7100", "TCP       65536"),
        ("3     Deny", "2     Deny"),
        ("Direction", "Scope"),
        ("action: Allow", "action: Maybe"),
        ("action: Allow", "action: Allow\nDefault inbound action: Deny"),
    ],
)
def test_terminal_requires_every_listener_and_rule(old, new):
    item = record(SERVICE)
    replace(item["stimulus"]["blocks"][0], old, new)
    fails(item)


def test_revoke_ftp_tracks_the_web_row_and_preserves_every_other_connection():
    item = record(FTP)
    rows = item["stimulus"]["blocks"][0]["rows"]
    rows[0][3] = "192.0.2.21"
    fails(item, "selects A")
    replace(item["options"]["A"][0], "port 2121", "on both ports")
    fails(item, "no option satisfies")
    rows[0][3] = "192.0.2.20"
    assert runner.check_item(item, {}) == (runner.VERIFIED, "")


@pytest.mark.parametrize(
    "field,value",
    [
        (0, "1"),
        (1, "Deny"),
        (2, "192.0.2.18"),
        (3, "192.0.2.020"),
        (3, "192.0.2.20"),
        (4, "Inbound"),
        (5, "8443"),
        (5, "70000"),
        (6, "UDP"),
    ],
)
def test_revoke_ftp_requires_the_printed_allow_list(field, value):
    item = record(FTP)
    item["stimulus"]["blocks"][0]["rows"][1][field] = value
    fails(item)


def test_ambiguous_server_and_unlisted_edits_fail():
    item = record(FTP)
    rows = item["stimulus"]["blocks"][0]["rows"]
    rows.append(["4", "Allow", "192.0.2.19", "192.0.2.21", "Outbound", "8443", "TCP"])
    fails(item)
    rows.pop()
    replace(item["options"]["A"][0], ".21.", ".22.")
    fails(item, "option A")
    item = record(FTP)
    replace(item["options"]["B"][0], "on both ports", "port 80")
    fails(item, "option B")


@pytest.mark.parametrize("recipe", [FTP, ACL])
def test_tables_reject_short_long_and_repeated_columns(recipe):
    for edit in ("short", "long", "duplicate"):
        item = record(recipe)
        table = item["stimulus"]["blocks"][-1]
        row = table["rows"][0]
        if edit == "short":
            row.pop()
        elif edit == "long":
            row.append("exception")
        else:
            table["columns"][0] = table["columns"][1]
        fails(item)


def test_acl_compares_both_clients_after_each_edit():
    item = record(ACL)
    # This prefix includes the restricted client but excludes the retained one.
    replace(item["options"]["A"][0], "ANY", "192.0.2.0/28")
    fails(item, "not unique: options A, B")
    item["options"]["B"][0]["text"][1]["code"] = "Allow 192.0.2.8 192.0.2.60 Inbound 1445 SMB"
    fails(item, "selects A")
    replace(item["options"]["A"][0], "/28", "/27")
    fails(item, "no option satisfies")  # Both clients lose access.


def test_acl_follows_names_and_addresses_and_the_service_in_the_stem():
    item = record(ACL)
    replace(item["options"]["A"][0], "ANY", "192.0.2.19")
    replace(item["stem"][0], "stop press-1", "stop layout")
    fails(item, "selects A")
    hosts = item["stimulus"]["blocks"][0]["rows"]
    hosts[0][1], hosts[2][1] = hosts[2][1], hosts[0][1]
    assert runner.check_item(item, {}) == (runner.VERIFIED, "")
    replace(item["stem"][0], "port 1445", "port 2445")
    fails(item, "no option satisfies")


@pytest.mark.parametrize(
    "table,row,field,value",
    [
        (0, 0, 0, "art"),
        (0, 0, 1, "192.0.2.8"),
        (0, 1, 1, "192.0.2.90"),
        (0, 2, 1, "192.0.3.8"),
        (0, 2, 3, "passes the boundary firewall"),
        (0, 3, 3, "unknown"),
        (1, 0, 2, "192.0.2.7/24"),
        (1, 0, 3, "192.0.2.19"),
        (1, 0, 4, "Outbound"),
        (1, 0, 5, "1445"),  # Contradicts the disjointness premise.
        (1, 1, 5, "1445"),  # Blocks both clients before any edit.
        (1, 1, 6, "TYPO"),
    ],
)
def test_acl_inventory_and_existing_rule_evidence(table, row, field, value):
    item = record(ACL)
    item["stimulus"]["blocks"][table]["rows"][row][field] = value
    fails(item)


@pytest.mark.parametrize(
    "old,new",
    [
        ("art local", "missing local"),
        ("192.0.2.8", "192.0.2.800"),
        ("192.0.2.60", "192.0.2.99"),
        ("Inbound", "Unknown"),
        ("1445", "23"),
        ("SMB", "SMS"),
    ],
)
def test_bad_acl_distractor_is_a_finding(old, new):
    item = record(ACL)
    replace(item["options"]["D"][0], old, new)
    fails(item, "option D")


def test_time_and_origin_intersection_includes_both_window_endpoints_as_normal():
    item = record(SIGN_IN)
    rows = item["stimulus"]["blocks"][0]["rows"]
    replace(rows[2], "07:00:00", "08:30:00")
    fails(item, "no option satisfies")
    replace(rows[0], "16:30:00", "16:30:01")
    fails(item, "selects B")
    replace(rows[2], "08:30:00", "08:29:59")
    fails(item, "not unique: options B, C")
    replace(item["stem"][0], "192.0.2.1", "192.0.2.9")
    fails(item, "selects A")


@pytest.mark.parametrize(
    "row,old,new",
    [
        (0, "16:30:00", "07:00:00"),
        (1, "06:40:00", "05:59:59"),
        (1, "06:40:00", "27:00:00"),
        (2, "Mar 03", "Mar 04"),
        (2, "hall-4", "hall-5"),
        (3, "ming", "other"),
        (3, "auth", "audit"),
        (3, "Accepted", "Failed"),
        (3, "192.0.2.2", "192.0.2.1"),
        (3, "192.0.2.2", "192.0.2.02"),
        (3, "192.0.2.2", "192.0.2.2 via proxy"),
    ],
)
def test_sign_in_evidence_must_resolve_unambiguously(row, old, new):
    item = record(SIGN_IN)
    replace(item["stimulus"]["blocks"][0]["rows"][row], old, new)
    fails(item)


def test_log_rejects_repeated_numbers_and_repeated_references_to_the_same_event():
    item = record(SIGN_IN)
    item["stimulus"]["blocks"][0]["rows"][0]["n"] = 2
    fails(item)
    item = record(SIGN_IN)
    replace(item["options"]["A"][0], "192.0.2.1", "192.0.2.9")
    fails(item, "option C")


@pytest.mark.parametrize(
    "recipe,old,new",
    [
        (SERVICE, "no rule", "a rule"),
        (FTP, "is denied", "is allowed"),
        (FTP, "2121", "8443"),
        (ACL, "while art", "while press-1"),
        (ACL, "Cedar", "Pine"),
        (SIGN_IN, "08:30", "16:31"),
        (SIGN_IN, "192.0.2.1", "192.0.2.2"),
        (SIGN_IN, "and an unexpected", "or an unexpected"),
        (BIDS, "lin may", "kim may"),
        (BIDS, "two attempts", "two successful attempts"),
        (BIDS, "how many of those bids", "how many public summaries"),
    ],
)
def test_stem_is_a_required_part_of_the_evidence(recipe, old, new):
    item = record(recipe)
    replace(item["stem"][0], old, new)
    fails(item)


@pytest.mark.parametrize("recipe", [FTP, ACL, SIGN_IN, BIDS])
def test_contradictory_caption_fails(recipe):
    item = record(recipe)
    for block in item["stimulus"]["blocks"]:
        original = block["caption"]
        block["caption"] += " except on Tuesdays"
        fails(item)
        block["caption"] = original


def test_bid_alert_uses_project_approval_then_counts_deliveries():
    item = record(BIDS)
    rows = item["stimulus"]["blocks"][0]["rows"]
    replace(item["stem"][0], "project 31", "project 24")
    fails(item, "selects A")
    replace(item["stem"][0], "project 24", "project 31")
    replace(rows[0], "denied", "sent")
    fails(item, "selects B")
    replace(rows[2], "denied", "sent")
    fails(item, "selects C")
    replace(item["options"]["C"][0], "1 and 3", "2 and 3")
    fails(item, "no option satisfies")


@pytest.mark.parametrize(
    "row,old,new",
    [
        (0, "09:10:03", "09:10:22"),
        (1, "09:10:14", "09:60:14"),
        (3, "Mar 03", "Mar 04"),
        (1, "hall-4", "hall-5"),
        (1, "access:", "login:"),
        (1, "user=lin", "user=kim"),
        (1, "summary", "bid"),  # Three attempts contradict the alert.
        (0, "bid", "summary"),  # One attempt contradicts it too.
        (2, "project=24", "project=19"),  # Ambiguous count of distinct bids.
        (3, "sent", "pending"),
        (3, "sent", "sent except for prices"),
    ],
)
def test_unreadable_or_inconsistent_bid_log(row, old, new):
    item = record(BIDS)
    replace(item["stimulus"]["blocks"][0]["rows"][row], old, new)
    fails(item)


@pytest.mark.parametrize("pair", ["1 and 1", "1 and 5", "3 and 1", "1 or 2"])
def test_bid_references_must_resolve_to_distinct_rows_and_claims(pair):
    item = record(BIDS)
    replace(item["options"]["A"][0], "1 and 4", pair)
    fails(item, "option B" if pair == "3 and 1" else "option A")


def test_duplicate_bid_row_number_fails():
    item = record(BIDS)
    item["stimulus"]["blocks"][0]["rows"][2]["n"] = 2
    fails(item)
