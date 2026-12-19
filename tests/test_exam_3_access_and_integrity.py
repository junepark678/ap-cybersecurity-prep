"""Replay the two evidence decisions from the printed Exam 3 rows."""

from itertools import product
from pathlib import Path

from apcy.yamlio import load_yaml

ITEMS = Path("exams/exam-3/items")


def test_change_signal_requires_target_baseline_and_mismatch():
    item = load_yaml(ITEMS / "q37.yaml")
    checks = {}
    for row in item["stimulus"]["blocks"][0]["rows"]:
        fields = dict(pair.split("=") for pair in row["text"].split() if "=" in pair)
        checks[fields["check"]] = (
            fields["file"] == "cue.txt",
            fields["against"] == "own-baseline",
            fields["result"] == "different",
        )

    # Each distractor differs from the evidence needed in exactly one respect.
    assert set(checks.values()) == {
        (True, True, True),
        (False, True, True),
        (True, False, True),
        (True, True, False),
    }
    answers = {
        letter: checks[block["text"].split()[-1]] for letter, (block,) in item["options"].items()
    }
    assert [letter for letter, facts in answers.items() if all(facts)] == [item["key"]]


def test_level_change_requires_both_operations_before_and_after():
    item = load_yaml(ITEMS / "q41.yaml")
    transitions = {}
    for name, old, new, read, write in item["stimulus"]["blocks"][0]["rows"]:
        transitions[name] = tuple(int(read) <= int(level) <= int(write) for level in (old, new))

    # Checking either column of the transition in isolation leaves two requests.
    assert set(transitions.values()) == set(product((False, True), repeat=2))
    names = {letter: block["text"] for letter, (block,) in item["options"].items()}
    assert set(names.values()) == set(transitions)
    assert [k for k, name in names.items() if transitions[name] == (False, True)] == [item["key"]]
