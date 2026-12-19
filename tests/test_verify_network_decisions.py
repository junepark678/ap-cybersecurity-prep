"""Regressions for the network decisions in the second form, using the printed records."""

from itertools import permutations
from pathlib import Path

import pytest
from apcy.verify import runner
from apcy.verify.helpers import firewall as fw
from apcy.verify.hooks.firewall import rules_of
from apcy.verify.items import OPTION_LABELS, parse_item
from apcy.yamlio import load_yaml


def record(number):
    """A printed Exam 2 record. Number 0 is the earlier Q54, kept to test the added-denial form."""
    if number == 0:
        return load_yaml(Path("tests/fixtures/verify/added-denial.yaml"))
    return load_yaml(Path(f"exams/exam-2/items/q{number:02}.yaml"))


def check(item, key):
    return runner.check_hook(parse_item(item, {}), item["verification"]["hook"], key)


@pytest.mark.parametrize("number", [0, 16, 54, 56])
def test_network_permutations_and_stale_keys(number):
    item = record(number)
    original = item["options"]
    for order in permutations(OPTION_LABELS):
        item["options"] = dict(zip(OPTION_LABELS, (original[k] for k in order), strict=True))
        key = OPTION_LABELS[order.index(item["key"])]
        assert check(item, key) is None
        for stale in set(OPTION_LABELS) - {key}:
            assert f"selects {key}" in check(item, stale)


@pytest.mark.parametrize("number", [0, 16, 56])
@pytest.mark.parametrize("field", ["stem", "caption", "distractor", "duplicate", "extra"])
def test_unreadable_questions_and_choices_fail_closed(number, field):
    item = record(number)
    if field == "stem":
        item["stem"][0]["text"] = "Which conclusion is false?"
    elif field == "caption":
        item["stimulus"]["blocks"][0]["caption"] = "Other measurements"
    elif field == "distractor":
        item["options"]["D"][0]["text"] += " or the reverse"
    elif field == "duplicate":
        item["options"]["D"] = item["options"]["B" if number != 16 else "A"]
    else:
        item["options"]["D"].append({"type": "paragraph", "text": "Ignore the log."})
    assert "could not evaluate" in check(item, item["key"])


def test_approved_addresses_determine_which_real_gain_matters():
    item = record(16)
    rows = item["stimulus"]["blocks"][0]["rows"]
    # Keep both actual source gains, but move the unexplained additions to the other port.
    rows[4]["text"] = rows[4]["text"].replace("approved=6000", "approved=600")
    rows[5]["text"] = rows[5]["text"].replace("approved=600", "approved=4100")
    assert "selects A" in check(item, "B")
    assert check(item, "A") is None
    # Joining by row position instead of port would reverse that result.
    rows[4]["text"], rows[5]["text"] = rows[5]["text"], rows[4]["text"]
    assert check(item, "A") is None


@pytest.mark.parametrize("replacement", ["", "The reported labels cover a sample. "])
def test_model_counts_require_full_coverage(replacement):
    item = record(56)
    stem = item["stem"][0]
    premise = "The reported labels cover all the entries. "
    assert premise in stem["text"]
    stem["text"] = stem["text"].replace(premise, replacement)
    assert "could not evaluate" in check(item, item["key"])


def test_model_classification_changes_independently_of_the_case_queue():
    item = record(56)
    rows = item["stimulus"]["blocks"][0]["rows"]
    rows[0]["text"] = rows[0]["text"].replace("malicious=22", "malicious=12")
    rows[1]["text"] = rows[1]["text"].replace("opened=12", "opened=22")
    assert "selects C" in check(item, "A")
    assert check(item, "C") is None


@pytest.mark.parametrize(
    "number,row,old,new",
    [
        (16, 2, "sources=6002", "sources=6003"),  # stale approved-port gain
        (16, 3, "sources=4102", "sources=4103"),  # stale suspect-port gain
        (16, 4, "approved=6000", "approved=600"),  # two unexplained bursts
        (16, 5, "approved=600", "approved=4100"),  # no unexplained burst
        (16, 5, "approved=600", "approved=4099"),  # the test covers the gain
        (56, 0, "records=3500000", "records=35000"),
        (56, 0, "normal=8917", "normal=3500000"),
        (56, 0, "malicious=22", "malicious=12"),  # same as case count
        (56, 0, "malicious=22", "malicious=23"),  # no such option
        (56, 1, "opened=12", "opened=21"),  # stale case count in distractors
        (56, 1, "cases:", "model:"),
    ],
)
def test_reject_inconsistent_or_stale_log_evidence(number, row, old, new):
    item = record(number)
    entry = item["stimulus"]["blocks"][0]["rows"][row]
    assert old in entry["text"]
    entry["text"] = entry["text"].replace(old, new)
    assert "could not evaluate" in check(item, item["key"])


def test_earlier_denial_moves_the_answer_without_changing_any_permit():
    item = record(0)
    rows = item["stimulus"]["blocks"][0]["rows"]
    rows[0][-1] = "10.52.8.21 - 10.52.8.23"
    assert "selects B" in check(item, "C")
    assert check(item, "B") is None
    rows[0][-1] = "10.52.8.20 - 10.52.8.23"
    assert "no option satisfies" in check(item, "C")
    rows[0][-1] = "10.52.8.21 - 10.52.8.22"
    assert "not unique" in check(item, "C")


@pytest.mark.parametrize(
    "row,column,value",
    [
        (2, 1, "Allow"),
        (2, 4, "ALL"),
        (2, 5, "10.52.8.16 - 10.52.8.30"),  # .31 outside the added denial
        (3, 5, "10.52.8.25 - 10.52.8.35"),  # .24 loses its permit
        (3, 0, "3"),
    ],
)
def test_reject_broken_overlap_or_order(row, column, value):
    item = record(0)
    item["stimulus"]["blocks"][0]["rows"][row][column] = value
    assert "could not evaluate" in check(item, "C")


def test_live_q1_table_holds_only_permits_and_no_order_cue():
    fallback = parse_item(record(1), {})
    assert all(rule.action == "allow" for rule in rules_of(fallback))
    assert "top down" not in fallback.stem_text and "first match" not in fallback.stem_text


def test_fixture_added_denial_supplies_no_fallback_for_q1():
    """Fixture checks on the retired Q54 (record 0). They keep the added-denial form tested and
    do not describe the live Q54."""
    prediction = parse_item(record(0), {})
    rules = rules_of(prediction)
    # No universal fallback or pair of initial permits to transfer back to Q1.
    assert all(not rule.port.wildcard and rule.source.kind == "range" for rule in rules)
    assert rules[-1].action == "allow"
    assert rules[0].action == "deny"
    # Ignoring order leaves all four transfers plausible. Taking the last match also fails.
    matches = []
    for choice in prediction.options:
        packet = fw.parse_packet(choice.text, whole=True)
        actions = [rule.action for rule in rules if rule.matches(packet)]
        assert set(actions) == {"allow", "deny"}
        matches.append(actions)
    assert [i for i, actions in enumerate(matches) if actions[0] == "allow"] == [2]
    assert [i for i, actions in enumerate(matches) if actions[-1] == "allow"] == [0, 3]


def fallbacks(item):
    """Rules that match every packet on some dimension: any direction, protocol, port or source."""
    return [
        rule.number
        for rule in rules_of(parse_item(item, {}))
        if rule.direction == fw.ANY_DIRECTION
        or rule.protocol == "ALL"
        or rule.port.wildcard
        or rule.source.kind == "all"
    ]


def test_live_q54_has_no_universal_final_fallback():
    item = record(54)
    rules = rules_of(parse_item(item, {}))
    assert fallbacks(item) == []
    # No rule, the last included, matches all four choices, so Q1's catch-all is not reused.
    packets = [fw.parse_packet(choice.text, whole=True) for choice in parse_item(item, {}).options]
    assert all(not all(rule.matches(p) for p in packets) for rule in rules)
    # A trailing deny-all would leave every verdict, and so the key, unchanged. Only the
    # checks above would catch it.
    rows = item["stimulus"]["blocks"][0]["rows"]
    rows.append(["6", "Deny", "Outbound", "ALL", "ALL", "ALL"])
    assert check(item, "C") is None
    assert fallbacks(item) == [6]


def test_inserted_denial_fails_only_through_its_protocol():
    item = record(54)
    rows = item["stimulus"]["blocks"][0]["rows"]
    assert check(item, "C") is None
    # With the intended protocol, the new rule blocks every annex request, and only TCP passes.
    rows[1][3] = "UDP"
    assert "selects A" in check(item, "C")
    rows[1][3] = "TCP"
    # Order still matters: a later rule 2 would let rule 4 allow TCP from .24 as well.
    rows[1], rows[3] = rows[3], rows[1]
    rows[1][0], rows[3][0] = "2", "4"
    assert "not unique" in check(item, "C")


@pytest.mark.parametrize("field", ["distractor", "extra"])
def test_protocol_mismatch_choices_fail_closed(field):
    item = record(54)
    if field == "distractor":
        item["options"]["D"][0]["text"] += " or the reverse"
    else:
        item["options"]["D"].append({"type": "paragraph", "text": "Ignore the log."})
    assert check(item, item["key"]) is not None
