"""Check both decisions in each revised pair against the printed Exam 3 evidence."""

from itertools import permutations
from pathlib import Path

import pytest
from apcy.verify import runner
from apcy.verify.items import OPTION_LABELS
from apcy.yamlio import load_yaml

ROOT = Path("exams/exam-3")


def question(number):
    item = load_yaml(ROOT / "items" / f"q{number}.yaml")
    stimulus = load_yaml(ROOT / "stimuli" / f"{item['set_id']}.yaml")
    return item, stimulus["blocks"]


def check(item, blocks):
    return runner.check_item(item, {item["set_id"]: {"blocks": blocks}})


def swap(text, first, second):
    assert "@" not in text
    return text.replace(first, "@").replace(second, first).replace("@", second)


def assert_selects(item, blocks, answer):
    assert check(item | {"key": answer}, blocks) == (runner.VERIFIED, "")
    for stale in set(OPTION_LABELS) - {answer}:
        status, reason = check(item | {"key": stale}, blocks)
        assert status == runner.FAILED and f"selects {answer} (wrong key letter)" in reason


@pytest.mark.parametrize("number", [27, 34])
def test_both_facts_required_in_every_option_order(number):
    item, blocks = question(number)
    assert item["key"] == "C"
    for order in permutations(OPTION_LABELS):
        options = {k: item["options"][v] for k, v in zip(OPTION_LABELS, order, strict=True)}
        assert_selects(item | {"options": options}, blocks, OPTION_LABELS[order.index("C")])
    item["options"]["A"] = item["options"]["D"]
    assert "duplicate choice" in check(item, blocks)[1]


@pytest.mark.parametrize(
    "shared,private,answer",
    [
        ("library", "library", "A"),
        ("library", "calendar", "B"),
        ("calendar", "library", "C"),
        ("calendar", "calendar", "D"),
    ],
)
def test_disclosure_and_privacy_loss_vary_independently(shared, private, answer):
    item, blocks = question(27)
    account = blocks[0]["body"][0]
    account["text"] = account["text"].replace("current calendar", f"current {shared}")
    stem = item["stem"][0]
    if private == "calendar":
        stem["text"] = swap(stem["text"], "calendar", "library")
    assert_selects(item, blocks, answer)


@pytest.mark.parametrize(
    "switch_coats,switch_times,answer",
    [(True, False, "A"), (False, True, "B"), (False, False, "C"), (True, True, "D")],
)
def test_camera_identity_and_timed_actions_vary_independently(switch_coats, switch_times, answer):
    item, blocks = question(34)
    if switch_coats:
        for row in blocks[1]["rows"]:
            row["text"] = swap(row["text"], "striped coat", "plain coat")
    if switch_times:
        stem = item["stem"][0]
        stem["text"] = swap(stem["text"], "15:11:14", "15:11:43")
    assert_selects(item, blocks, answer)


@pytest.mark.parametrize(
    "number,source,old,new",
    [
        (27, "account", "current calendar", "expired calendar"),
        (27, "account", "current calendar", "current directory"),
        (27, "stem", "its own code", "either code"),
        (27, "stem", "library lists", "calendar lists"),
        (27, "stem", "private phone", "public phone"),
        (27, "A", "Library", "Directory"),
        (27, "D", "impact", "cost"),
        (34, "stem", "15:11:14", "15:11:43"),
        (34, "stem", "15:11:14", "15:11:07"),  # right time for a different room
        (34, "stem", "wardrobe", "fitting room"),
        (34, "stem", "watching", "helping"),
        (34, 8, "15:11:43", "15:11:44"),
        (34, 9, "side exit", "front exit"),
        (34, "A", "side door", "front door"),
        (34, "B", "fitting room, wardrobe", "wardrobe, fitting room"),
        (34, "D", "Shoulder surfing", "Tailgating"),
    ],
)
def test_missing_or_inconsistent_evidence_fails_even_on_distractors(number, source, old, new):
    item, blocks = question(number)
    if source == "stem":
        target = item["stem"][0]
    elif source == "account":
        target = blocks[0]["body"][0]
    elif isinstance(source, int):
        target = blocks[1]["rows"][source - 1]
    else:
        target = item["options"][source][0]
    assert old in target["text"]
    target["text"] = target["text"].replace(old, new)
    status, message = check(item, blocks)
    assert status == runner.FAILED and "ValueError:" in message


def interview_answer(rows, options):
    methods = {
        "believed a false delivery claim and held door for visitor": "piggybacking",
        "was unaware of second entrant": "tailgating",
    }
    entries = {}
    for row in rows:
        if "interview:" in row["text"]:
            door, account = row["text"].split("interview: ")[1].split(" badge holder ")
            entries[door] = methods[account]
    pairs = {}
    for letter, (block,) in options.items():
        front, side = block["text"].lower().split(" at the front and ")
        pairs[letter] = {"front": front, "side": side.removesuffix("at the side").strip() or front}
    return [letter for letter, claim in pairs.items() if claim == entries]


def test_entry_labels_follow_badge_holder_awareness_in_the_interviews():
    item, blocks = question(35)
    stem = item["stem"][0]["text"].lower()
    assert "knowingly helped" in stem and "was unaware" in stem
    assert "piggybacking" not in stem and "tailgating" not in stem
    assert item["verification"] == {"kind": "none", "hook": "none"}
    rows = blocks[1]["rows"]
    assert item["key"] == "B"
    for order in permutations(OPTION_LABELS):
        options = {k: item["options"][v] for k, v in zip(OPTION_LABELS, order, strict=True)}
        assert interview_answer(rows, options) == [OPTION_LABELS[order.index("B")]]

    # Reverse only the interviews. Neither the camera footage nor the counts change.
    for row in rows:
        if "interview:" in row["text"]:
            row["text"] = swap(row["text"], "front", "side")
    assert interview_answer(rows, item["options"]) == ["C"]
