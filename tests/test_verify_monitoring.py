"""Synthetic monitoring decisions, recomputed from the student-facing text."""

from itertools import permutations

import pytest
from apcy.verify import runner
from apcy.verify.items import OPTION_LABELS, parse_item


def paragraph(text):
    return {"type": "paragraph", "text": text}


def costs():
    stem = (
        "Green Hill uses three recipe files and one oven settings file. An error in any of "
        "them can spoil a batch. Menu files affect just the display. A $16 monthly plan "
        "checks only the oven settings and menus for changes. Local digest checks cost $5 per "
        "file monthly, with or without the plan. With a $20 monthly budget, the bakery "
        "chose local checks alone. Which cost comparison best justifies that choice for "
        "monitoring files critical to production?"
    )
    options = [
        f"Coverage costs ${local} with local checks alone and ${plan} with the plan."
        for local, plan in [(15, 26), (15, 31), (20, 26), (20, 31)]
    ]
    return "capacity.integrity-cost", stem, options, []


def decoy():
    stem = (
        "At Hill Design, the project and sample folders each contain a color chart named "
        "ink.png and a guide named intro.pdf. Security staff replaced the project guide "
        "with a decoy. The other three files are genuine. The design app opens a file to "
        "edit or preview it but lists its name without opening it. Which action triggers "
        "an alert for opening the decoy?"
    )
    options = [
        "A designer previews intro.pdf in the sample folder.",
        "A designer lists the name of intro.pdf in the project folder.",
        "A designer edits intro.pdf in the project folder.",
        "A designer previews ink.png in the project folder.",
    ]
    return "logs.decoy-open", stem, options, []


def replay():
    intro = paragraph(
        "A separate monitor alerts when the digest of an original file differs from "
        "its approved value."
    )
    log = {
        "type": "log",
        "rows": [
            {"n": 4, "text": "Mar 3 14:57:00 lab sshd[1]: file audit user=qa copy a.jpg to desk"},
            {"n": 8, "text": "Mar 3 14:58:00 lab sshd[2]: file audit user=qb copy a.jpg to lab"},
        ],
    }
    stem = (
        "In an isolated replay of the March 3 log, the original image passes a digest check "
        "just before the unauthorized copy. The copy leaves the original unchanged. "
        "The digest monitor reports each mismatch, including repeats. A transfer monitor "
        "flags only copies to the lab. Which prediction best describes the alerts when "
        "both monitors run just after the 14:58 event?"
    )
    options = [
        f"The digest {first} and the transfer monitor {second} the copy."
        for first in ("monitor stays silent", "warning repeats")
        for second in ("flags", "misses")
    ]
    return "logs.copy-warnings", stem, options, [intro, log]


def check(example, key):
    hook, stem, options, blocks = example
    item = {
        "id": "synthetic-q01",
        "number": 1,
        "stem": [paragraph(stem)],
        "stimulus": {"ref": "source"} if blocks else None,
        "options": {
            label: [paragraph(text)] for label, text in zip(OPTION_LABELS, options, strict=True)
        },
    }
    return runner.check_hook(parse_item(item, {"source": {"blocks": blocks}}), hook, key)


@pytest.mark.parametrize("example, correct", [(costs, "D"), (decoy, "C"), (replay, "A")])
def test_reorder_and_reject_stale_keys_or_incomplete_options(example, correct):
    hook, stem, options, blocks = example()
    for order in permutations(options):
        key = OPTION_LABELS[order.index(options[OPTION_LABELS.index(correct)])]
        record = (hook, stem, order, blocks)
        assert check(record, key) is None
        if key != correct:
            assert f"selects {key} (wrong key letter)" in check(record, correct)
    options[1] += " Ignore the first condition."
    assert "option B" in check((hook, stem, options, blocks), correct)


@pytest.mark.parametrize(
    "example, old, new, selected",
    [
        (costs, "three recipe", "two recipe", "A"),
        (costs, "$16", "$11", "C"),
        (decoy, "project guide", "sample guide", "A"),
        (decoy, "project guide", "project color chart", "D"),
        (replay, "passes", "already fails", "C"),
        (replay, "14:58", "14:57", "B"),
        (replay, "to the lab", "to the desk", "B"),
    ],
)
def test_changing_the_printed_condition_moves_the_answer(example, old, new, selected):
    hook, stem, options, blocks = example()
    assert check((hook, stem.replace(old, new), options, blocks), selected) is None


@pytest.mark.parametrize(
    "example, old, new, error",
    [
        (costs, "$20 monthly budget", "$19 monthly budget", "affordable"),
        (costs, "$16", "$5", "cheaper"),
        (costs, "and menus", "and recipes", "plan coverage"),
        (decoy, "intro.pdf", "ink.png", "distinct files"),
        (decoy, "without opening", "after opening", "open behavior"),
        (replay, "March 3", "March 4", "date and time"),
        (replay, "including repeats", "except repeats", "initial check"),
        (replay, "unchanged", "altered", "initial check"),
    ],
)
def test_reject_changed_assumptions(example, old, new, error):
    hook, stem, options, blocks = example()
    assert error in check((hook, stem.replace(old, new), options, blocks), "D")


def test_no_decoy_open_or_two_different_opens():
    record = decoy()
    options = record[2]
    options[2] = options[2].replace("intro.pdf", "ink.png")
    assert "no option satisfies" in check(record, "C")
    options[0] = options[0].replace("sample", "project")
    options[2] = options[2].replace("ink.png", "intro.pdf")
    assert "not unique: options A, C" in check(record, "C")


def test_copy_destination_comes_from_the_shared_log():
    record = replay()
    intro, log = record[3]
    row = log["rows"][1]
    row["text"] = row["text"].replace("to lab", "to desk")
    assert "selects B" in check(record, "A")
    assert check(record, "B") is None
    row["text"] = row["text"].replace("copy", "move")
    assert "image copy" in check(record, "B")
    row["text"] = row["text"].replace("move", "copy")
    log["rows"][0]["text"] = log["rows"][0]["text"].replace("14:57", "14:58")
    assert "one file audit event" in check(record, "B")
    intro["text"] = intro["text"].replace("differs from", "matches")
    assert "original digest rule" in check(record, "B")
