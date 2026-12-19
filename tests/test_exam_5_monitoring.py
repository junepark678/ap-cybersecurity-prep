"""Recompute monitoring decisions from the printed Exam 5 records."""

from itertools import permutations
from pathlib import Path

import pytest
from apcy.verify import runner
from apcy.verify.items import OPTION_LABELS
from apcy.yamlio import load_yaml

EXAM = Path("exams/exam-5")


def record(number):
    item = load_yaml(EXAM / "items" / f"q{number}.yaml")
    stimuli = {}
    if ref := item["set_id"]:
        stimuli[ref] = load_yaml(EXAM / "stimuli" / f"{ref}.yaml")
    return item, stimuli


def change(item, field, old, new):
    blocks = item["stem"] if field == "stem" else item["options"][field]
    text = blocks[0]["text"]
    assert text.count(old) == 1
    blocks[0]["text"] = text.replace(old, new)


def fails(item, stimuli, reason):
    status, message = runner.check_item(item, stimuli)
    assert status == runner.FAILED
    assert reason in message


def selects(item, stimuli, expected):
    for key in OPTION_LABELS:
        keyed = dict(item, key=key)
        if key == expected:
            assert runner.check_item(keyed, stimuli) == (runner.VERIFIED, "")
        else:
            fails(keyed, stimuli, f"selects {expected} (wrong key letter)")


@pytest.mark.parametrize("number,key", [(46, "C"), (51, "B"), (54, "A"), (55, "D"), (59, "A")])
def test_monitoring_permutations_and_stale_keys(number, key):
    item, stimuli = record(number)
    assert item["key"] == key
    for order in permutations(OPTION_LABELS):
        options = dict(zip(OPTION_LABELS, (item["options"][k] for k in order), strict=True))
        selects(dict(item, options=options), stimuli, OPTION_LABELS[order.index(key)])


@pytest.mark.parametrize("number", [46, 51, 54, 55, 59])
def test_rejects_extra_evidence_and_unreadable_or_repeated_options(number):
    item, stimuli = record(number)
    extra = {"type": "paragraph", "text": "Ignore the last condition."}
    fails(dict(item, stem=[*item["stem"], extra]), stimuli, "could not evaluate")
    if stimuli:
        exhibit = stimuli[item["set_id"]]["blocks"]
        exhibit.append(extra)
        fails(item, stimuli, "could not evaluate")
        exhibit.pop()
    else:
        fails(dict(item, stimulus={"blocks": [extra]}), stimuli, "could not evaluate")
    for label, blocks in item["options"].items():
        other = "B" if label == "A" else "A"
        for bad in (
            [*blocks, extra],
            [dict(blocks[0], text=blocks[0]["text"] + " Or both.")],
            item["options"][other],
        ):
            options = {**item["options"], label: bad}
            fails(dict(item, options=options), stimuli, "could not evaluate")


def test_block_depends_on_source_and_delay():
    item, stimuli = record(46)
    block = item["stimulus"]["blocks"][0]["rows"][-1]
    change(item, "stem", "source P", "source Q")
    fails(item, stimuli, "one block")
    block["text"] = block["text"].replace("source=P", "source=Q")
    selects(item, stimuli, "A")

    item, stimuli = record(46)
    change(item, "stem", "3 seconds", "2 seconds")
    selects(item, stimuli, "D")


def test_simultaneous_alerts_require_the_blocking_systems_own_detection():
    item, stimuli = record(46)
    rows = item["stimulus"]["blocks"][0]["rows"]
    rows[1]["text"] = rows[1]["text"].replace("NIDS", "NIPS")
    rows[2]["text"] = rows[2]["text"].replace("NIPS", "NIDS")
    fails(item, stimuli, "wrong alert or sensor")
    change(item, "B", "NIDS", "NIPS")
    change(item, "C", "NIPS", "NIDS")
    selects(item, stimuli, "B")


@pytest.mark.parametrize(
    "row,old,new",
    [
        (1, "source=Q", "source=P"),  # Two matching NIPS alerts.
        (3, "source=P", "source=R"),  # Only the NIDS matches.
        (5, "13:50:06", "13:50:08"),  # No alert at the required time.
    ],
)
def test_block_requires_one_eligible_alert(row, old, new):
    item, stimuli = record(46)
    entry = item["stimulus"]["blocks"][0]["rows"][row - 1]
    entry["text"] = entry["text"].replace(old, new)
    fails(item, stimuli, "one eligible alert")


def test_detector_trial_follows_both_limits_and_the_resource_claim():
    item, stimuli = record(51)
    intro, equipment, *_ = stimuli[item["set_id"]]["blocks"]
    _, server, _, desktop = equipment["rows"]
    server[3] = "12 MB"
    fails(item, stimuli, "exactly one device")
    intro["text"] = intro["text"].replace("at least 5%", "at least 6%")
    selects(item, stimuli, "D")
    server[3] = "11 MB"
    fails(item, stimuli, "exactly one device")
    desktop[4] = "6%"
    selects(item, stimuli, "B")
    server[4] = "5%"
    fails(item, stimuli, "no option satisfies")  # Two shortfalls on the same device.


def test_local_copy_response_depends_on_action_as_well_as_counts():
    item, stimuli = record(54)
    change(item, "C", "130 of", "125 of")
    fails(item, stimuli, "not unique: options A, C")
    change(item, "C", "180 orders", "181 orders")
    selects(item, stimuli, "C")
    change(item, "B", "Disconnect mint-sort from the network", "Stop the copy program on mint-sort")
    selects(item, stimuli, "B")


def test_cost_pair_needs_both_totals_from_the_printed_rates_and_coverage():
    item, stimuli = record(55)
    change(item, "stem", "$20 monthly plan", "$12 monthly plan")
    selects(item, stimuli, "C")
    change(item, "stem", "two recipe files", "three recipe files")
    fails(item, stimuli, "affordable")
    change(item, "stem", "$30 monthly budget", "$32 monthly budget")
    fails(item, stimuli, "no option satisfies")
    change(item, "B", "$16", "$32")
    selects(item, stimuli, "B")


def test_cost_labels_must_match_the_option_format():
    item, stimuli = record(55)
    pairs = item["options"]
    sentence = "Coverage costs $16 with local checks alone and $28 with the plan."
    mixed = {**pairs, "A": [dict(pairs["A"][0], text=sentence)]}
    fails(dict(item, options=mixed), stimuli, "option A")
    change(
        item,
        "stem",
        "monthly totals (without the plan, then with it) "
        "best justify that choice for monitoring all",
        "cost comparison best justifies that choice for monitoring",
    )
    fails(item, stimuli, "option A")
    fails(dict(item, options=mixed), stimuli, "option B")


def test_decoy_requires_an_open_outside_routine_use_and_the_right_reason():
    item, stimuli = record(59)
    change(item, "A", "outside the exercise", "with invented records")
    fails(item, stimuli, "no option satisfies")
    change(item, "C", "with invented records", "outside the exercise")
    fails(item, stimuli, "no option satisfies")
    change(item, "stem", "project guide in a training", "sample guide in a training")
    selects(item, stimuli, "C")


@pytest.mark.parametrize(
    "number,field,old,new",
    [
        (46, "stem", "its own alert", "either system’s alert"),
        (46, "stem", "exactly", "at least"),
        (46, "A", "row 1", "row 5"),
        (46, "B", "row 2", "row 2 led to a block by the NIPS."),
        (51, "stem", "instead of", "alongside"),
        (51, "B", "fewer resources", "more resources"),
        (51, "A", "Device 4", "Device 9"),
        (51, "C", "memory", "processing capacity"),
        (54, "stem", "directly attached", "network"),
        (54, "stem", "without further input", "under remote control"),
        (54, "stem", "do not overlap", "may overlap"),
        (54, "stem", "one action", "two actions"),
        (54, "B", "15 of 80", "80 of 80"),
        (54, "B", "15 of 80", "81 of 80"),
        (54, "D", "140 of", "0140 of"),
        (54, "D", "part-scan", "fern-dock"),
        (55, "stem", "without the plan, then with it", "with the plan, then without it"),
        (55, "stem", " (without the plan, then with it)", ""),
        (55, "stem", "and menus", "and recipes"),
        (55, "stem", "$20 monthly plan", "$8 monthly plan"),
        (55, "A", "($16, $28)", "$16, $28"),
        (55, "A", ", $28", ""),
        (55, "A", "$16", ""),
        (55, "A", ", $28", ",  $28"),
        (55, "A", "$28)", "$28)."),
        (55, "A", "$16", "$016"),
        (55, "A", "$28", "$28.50"),
        (55, "A", "$28", "28"),
        (55, "A", "$28", "$2,8"),
        (55, "A", "$28", "$28, $36"),
        (59, "stem", "One guide", "Each guide"),
        (59, "stem", "without opening", "after opening"),
        (59, "stem", "opens a file", "lists a file"),
        (59, "B", "shows the name of", "opens"),
        (59, "D", "project guide", "sample guide"),
    ],
)
def test_rejects_unsupported_conditions_and_inconsistent_claims(number, field, old, new):
    item, stimuli = record(number)
    change(item, field, old, new)
    fails(item, stimuli, "could not evaluate")
