"""Synthetic controller evidence with unrelated zones, device totals and transfer names."""

from itertools import permutations

import pytest
from apcy.verify import runner
from apcy.verify.items import OPTION_LABELS

EVIDENCE = "logs.radio-evidence"
TEST = "logs.radio-test"


def paragraph(text):
    return {"type": "paragraph", "text": text}


def sample(recipe):
    intro = paragraph(
        "Sample Park's wireless controller north-2 writes a summary for each zone every five "
        "minutes: how many devices tried to use the zone's access points, how many stayed "
        "connected and how many failed. zone=lake is the lake pier, zone=mill is the old mill "
        "and zone=gate is the front gate. No scan of the wireless frequencies was run on 7 July."
    )
    reports = [
        "10:05:00 north-2 wlc[8]: zone=gate devices=91 connected=71 failed=20",
        "10:05:00 north-2 wlc[8]: zone=lake devices=3 connected=0 failed=3",
        "10:10:00 north-2 wlc[8]: zone=lake devices=3 connected=0 failed=3",
        "10:10:00 north-2 wlc[8]: zone=gate devices=91 connected=71 failed=20",
        "10:15:00 north-2 wlc[8]: zone=gate devices=91 connected=0 failed=91",
        "10:15:00 north-2 wlc[8]: zone=lake devices=3 connected=3 failed=0",
        "10:16:12 north-2 wlc[8]: notice: approved interference test in zone=mill from 10:30 "
        "to 10:45, run by staff; a test emitter will flood the zone's wireless frequencies "
        "with a strong signal",
    ]
    log = {
        "type": "log",
        "caption": "north-2 controller log, 7 July",
        "rows": [{"n": n, "text": f"Jul 7 {line}"} for n, line in enumerate(reports, 1)],
    }
    review = {"type": "table", "columns": ["Event"], "rows": [["Independent record"]]}
    if recipe == EVIDENCE:
        stem = (
            "An analyst suspects deliberate radio interference. Which zone shows the "
            "characteristic pattern in both the 10:05 and 10:10 reports, and how conclusive "
            "is the evidence?"
        )
        options = [
            "The lake pier. Confirmation requires a frequency scan for noise.",
            "The front gate. Confirmation requires a frequency scan for noise.",
            "The front gate. The two reports confirm the cause.",
            "The lake pier. The two reports confirm the cause.",
        ]
        key = "A"
    else:
        stem = (
            "In the old mill, a tablet sends tickets to the wireless access point and receives "
            "notices from it. A desktop sends updates over a separate cable. Which transfers "
            "will the test in row 7 interrupt?"
        )
        options = [
            "Updates and tickets, while notices get through",
            "Tickets and notices, while updates get through",
            "Tickets, notices and updates throughout the test",
            "Tickets, while notices and updates get through",
        ]
        key = "B"
    return {
        "id": "sample-radio",
        "number": 7,
        "stimulus": {"ref": "park"},
        "stem": [paragraph(stem)],
        "options": {k: [paragraph(v)] for k, v in zip(OPTION_LABELS, options, strict=True)},
        "key": key,
        "verification": {"kind": "computed", "hook": recipe},
    }, {"park": {"blocks": [intro, log, paragraph("Unrelated events."), review]}}


@pytest.mark.parametrize("recipe", [EVIDENCE, TEST])
def test_every_order_and_stale_letter(recipe):
    record, sources = sample(recipe)
    for order in permutations(OPTION_LABELS):
        options = {k: record["options"][v] for k, v in zip(OPTION_LABELS, order, strict=True)}
        key = OPTION_LABELS[order.index(record["key"])]
        moved = record | {"options": options, "key": key}
        assert runner.check_item(moved, sources) == (runner.VERIFIED, "")
        for wrong in set(OPTION_LABELS) - {key}:
            assert "wrong key letter" in runner.check_item(moved | {"key": wrong}, sources)[1]


def test_change_the_affected_zone_and_require_both_requested_times():
    record, sources = sample(EVIDENCE)
    rows = sources["park"]["blocks"][1]["rows"]
    for i in (0, 3):
        rows[i]["text"] = rows[i]["text"].replace("connected=71 failed=20", "connected=0 failed=91")
    assert "expected one zone" in runner.check_item(record, sources)[1]
    rows[2]["text"] = rows[2]["text"].replace("connected=0 failed=3", "connected=1 failed=2")
    assert "selects B" in runner.check_item(record, sources)[1]
    assert runner.check_item(record | {"key": "B"}, sources) == (runner.VERIFIED, "")
    record, sources = sample(EVIDENCE)
    stem = record["stem"][0]
    stem["text"] = stem["text"].replace("10:05 and 10:10", "10:10 and 10:15")
    assert "expected one zone" in runner.check_item(record, sources)[1]


def test_swap_the_wired_and_received_messages():
    record, sources = sample(TEST)
    stem = record["stem"][0]
    stem["text"] = stem["text"].replace("receives notices", "receives updates")
    stem["text"] = stem["text"].replace("sends updates", "sends notices")
    assert "selects A" in runner.check_item(record, sources)[1]
    assert runner.check_item(record | {"key": "A"}, sources) == (runner.VERIFIED, "")


@pytest.mark.parametrize(
    "recipe,source,old,new",
    [
        (EVIDENCE, "stem", "10:05", "10:00"),
        (EVIDENCE, "stem", "10:10", "10:05"),
        (EVIDENCE, "intro", "No scan", "A scan"),
        (EVIDENCE, "intro", "zone=gate", "zone=lake"),
        (EVIDENCE, 1, "devices=3", "devices=0"),
        (EVIDENCE, 2, "failed=3", "failed=2"),
        (EVIDENCE, 3, "zone=gate", "zone=lake"),
        (EVIDENCE, 3, "zone=gate", "zone=bog"),
        (EVIDENCE, 2, "10:10", "10:09"),
        (EVIDENCE, 1, "Jul 7", "Jul 8"),
        (EVIDENCE, 1, "north-2", "south-4"),
        (EVIDENCE, "D", "lake pier", "old mill"),
        (EVIDENCE, "C", "confirm", "rule out"),
        (TEST, "stem", "row 7", "row 5"),
        (TEST, "stem", "old mill", "lake pier"),
        (TEST, "stem", "sends updates", "sends tickets"),
        (TEST, 6, "10:30", "10:15"),
        (TEST, 6, "strong signal", "weak signal"),
        (TEST, 6, "zone=mill", "zone=gate"),
        (TEST, "C", "updates", "notices"),
        (TEST, "D", "notices", "invoices"),
    ],
)
def test_wrong_or_missing_evidence_fails_even_for_a_distractor(recipe, source, old, new):
    record, sources = sample(recipe)
    blocks = sources["park"]["blocks"]
    if isinstance(source, int):
        target = blocks[1]["rows"][source]
    elif source == "intro":
        target = blocks[0]
    elif source == "stem":
        target = record["stem"][0]
    else:
        target = record["options"][source][0]
    assert old in target["text"]
    target["text"] = target["text"].replace(old, new)
    status, message = runner.check_item(record, sources)
    assert status == runner.FAILED and "ValueError" in message, message


def test_notice_after_other_controller_events_names_its_zone_in_the_introduction():
    record, sources = sample(TEST)
    blocks = sources["park"]["blocks"]
    blocks[0] = paragraph(
        "Sample Park's wireless controller north-2 logs networks its access points hear. "
        "In the log, zone=mill is the old mill."
    )
    for row in blocks[1]["rows"][:-1]:
        row["text"] = "Jul 7 10:05:00 north-2 wlc[8]: unmanaged network heard: ssid=Park-Staf"
    assert runner.check_item(record, sources) == (runner.VERIFIED, "")
    blocks[0]["text"] = blocks[0]["text"].replace("zone=mill is the old mill", "zone=mill")
    assert "zone identifiers" in runner.check_item(record, sources)[1]
    evidence, evidence_sources = sample(EVIDENCE)
    evidence_sources["park"]["blocks"][0] = blocks[0] | {
        "text": "Sample Park's wireless controller north-2 logs networks. "
        "zone=lake is the lake pier, zone=mill is the old mill and zone=gate is the front gate."
    }
    assert "no frequency scan" in runner.check_item(evidence, evidence_sources)[1]
