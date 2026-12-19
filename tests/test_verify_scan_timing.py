"""Printed scan rankings and alert margins must both survive a change in the item."""

from itertools import permutations
from pathlib import Path

import pytest
from apcy.verify import registry, runner
from apcy.verify.helpers import scans
from apcy.verify.items import OPTION_LABELS, parse_item
from apcy.yamlio import load_yaml


@pytest.fixture
def record():
    return load_yaml(Path("tests/fixtures/verify/scan-timing.yaml"))


@pytest.fixture
def table(record):
    return record["stimulus"]["blocks"][0]


def flags(record):
    hook = registry.lookup("scans.alert-deadline")
    return registry.normalize_result(hook(parse_item(record, {})))


def test_speed_excludes_delivery_but_deadline_includes_it(record, table):
    trials = scans.read_trials(table["columns"], table["rows"])
    stem = record["stem"][0]["text"]
    # R scans faster at both loads even though M completes delivery first at both.
    assert scans.alert_result(stem, trials) == ("R", 1)
    assert scans.alert_result(stem.replace("a signature", "an anomaly"), trials) == ("M", -1)
    assert scans.claim(record["options"]["A"][0]["text"], trials) == ("M", -1)
    assert flags(record) == [False, False, True, False]
    # Give both methods the same arrival time and print the right margin for both.
    table["rows"][3][3] = "4 s"
    record["options"]["A"][0]["text"] = "Trial M would be 1 second late."
    assert flags(record) == [False, False, True, False]


def test_row_column_and_option_permutations(record, table):
    rows = table["rows"]
    columns = table["columns"]
    options = record["options"]
    for order in permutations(range(4)):
        table["rows"] = [rows[i] for i in order]
        assert flags(record) == [False, False, True, False]
    for order in permutations(range(4)):
        table["columns"] = [columns[i] for i in order]
        table["rows"] = [[row[i] for i in order] for row in rows]
        assert flags(record) == [False, False, True, False]
    for order in permutations(OPTION_LABELS):
        record["options"] = dict(zip(OPTION_LABELS, (options[k] for k in order), strict=True))
        record["key"] = OPTION_LABELS[order.index("C")]
        assert runner.check_item(record, {}) == (runner.VERIFIED, "")


def test_reverse_both_rankings_and_use_the_new_faster_trials_own_times(record, table):
    table["rows"][1][2] = "7 s"
    table["rows"][2][2] = "13 s"
    assert flags(record) == [True, False, False, False]
    status, message = runner.check_item(record, {})
    assert status == runner.FAILED and "selects A" in message


@pytest.mark.parametrize(
    "old, new, selected",
    [
        ("a signature", "an anomaly", "A"),
        ("heavy load", "light load", "D"),
        ("15 seconds", "22 seconds", "B"),
    ],
)
def test_printed_method_load_and_deadline_change_the_answer(record, old, new, selected):
    stem = record["stem"][0]
    stem["text"] = stem["text"].replace(old, new)
    assert flags(record) == [label == selected for label in OPTION_LABELS]


def test_exact_deadline_and_nonunique_answers(record):
    stem = record["stem"][0]
    stem["text"] = stem["text"].replace("15 seconds", "16 seconds")
    assert "no option satisfies" in runner.check_item(record, {})[1]
    record["options"]["C"][0]["text"] = "Trial R would be exactly on time."
    assert runner.check_item(record, {}) == (runner.VERIFIED, "")
    record["options"]["D"] = record["options"]["C"]
    assert "not unique" in runner.check_item(record, {})[1]


def test_delivery_change_reverses_direction_at_the_same_margin(record, table):
    record["options"]["D"][0]["text"] = "Trial R would be 1 second early."
    assert flags(record) == [False, False, True, False]
    table["rows"][2][3] = "5 s"
    assert flags(record) == [False, False, False, True]


@pytest.mark.parametrize(
    "row, time, error",
    [(0, "4 s", "tie under Light"), (3, "9 s", "tie under Heavy"), (0, "3 s", "ranking changes")],
)
def test_both_loads_must_agree(record, table, row, time, error):
    table["rows"][row][2] = time
    with pytest.raises(ValueError, match=error):
        flags(record)


@pytest.mark.parametrize(
    "bad_row, error",
    [
        (["M", "Heavy", "6 s", "1 s"], "duplicate"),
        (["X", "Light", "6 s", "1 s"], "two trials"),
        (["MM", "Light", "6 s", "1 s"], "trial letter"),
        (["M", "Medium", "6 s", "1 s"], "Light or Heavy"),
        (["M", "Light", "6 s"], "four cells"),
        (["M", "Light", "6 ms", "1 s"], "Scan time"),
        (["M", "Light", "6 s", "-1 s"], "Delivery time"),
        (["M", "Light", "6 s", "01 s"], "Delivery time"),
    ],
)
def test_bad_rows_even_outside_requested_load(record, table, bad_row, error):
    table["rows"][0] = bad_row
    with pytest.raises(ValueError, match=error):
        flags(record)


def test_missing_row(record, table):
    table["rows"].pop()
    with pytest.raises(ValueError, match="two trials"):
        flags(record)


def test_duplicate_header(record, table):
    table["columns"][3] = "Scan time"
    with pytest.raises(ValueError, match="columns"):
        flags(record)


def test_conflicting_caption(record, table):
    table["caption"] += " Ignore delivery."
    with pytest.raises(ValueError, match="caption"):
        flags(record)


@pytest.mark.parametrize("location", ["stimulus", "stem", "option"])
def test_extra_context(record, location):
    blocks = {
        "stimulus": record["stimulus"]["blocks"],
        "stem": record["stem"],
        "option": record["options"]["A"],
    }
    blocks[location].append({"type": "paragraph", "text": "Ignore delivery."})
    with pytest.raises(ValueError, match="one scan table|one paragraph"):
        flags(record)


@pytest.mark.parametrize(
    "old, new",
    [
        ("usual speed ranking", "reverse speed ranking"),
        ("heavy", "medium"),
        ("15 seconds", "15 minutes"),
        ("15 seconds", "1 seconds"),
        ("scan start", "scan end"),
        ("when scanning ends", "when scanning starts"),
        ("record?", "record? Use a deadline of 12 seconds instead."),
    ],
)
def test_unsupported_stem(record, old, new):
    stem = record["stem"][0]
    stem["text"] = stem["text"].replace(old, new)
    assert "could not evaluate" in runner.check_item(record, {})[1]


@pytest.mark.parametrize(
    "claim",
    [
        "Trial S would be 1 second early.",
        "Trial M would be 0 seconds early.",
        "Trial M would be 1 seconds early.",
        "Trial M would be 2 minutes late.",
        "Trial M would be 1 second early. Or late.",
        "1 second late.",
    ],
)
def test_unreadable_distractor_identified(record, claim):
    record["options"]["A"][0]["text"] = claim
    status, message = runner.check_item(record, {})
    assert status == runner.FAILED and "option A" in message
