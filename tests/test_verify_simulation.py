"""Check a fictional lookup table without performing any digest operations."""

from itertools import permutations

import pytest
from apcy.verify import registry, runner
from apcy.verify.helpers.hashes import HashError
from apcy.verify.items import Option, ParsedItem

HOOK = "hashes.simulation-table"
INTRO = (
    "Lake Press tests four sign-ins for one account in a simulation. "
    "Each run uses the same submitted password for that sign-in with a different salt. "
    "The simulation uses two-digit digests, so different inputs can produce the same result."
)
STEM = "Which sign-in passes the account’s password check?"
HEADER = """Account test
Saved salt 08 verifier 01
Sign-in Digest by salt
13 08 29"""
ROWS = ("Red 01 03 04", "Blue 04 02 01", "Green 05 01 02", "Amber 02 08 04")
NAMES = ("Red", "Blue", "Green", "Amber")


def make(table=HEADER + "\n" + "\n".join(ROWS), names=NAMES, stem=STEM):
    def para(text):
        return {"type": "paragraph", "text": text}

    texts = [f"The {name} sign-in" for name in names]
    return ParsedItem(
        "example",
        1,
        (para(stem),),
        (para(INTRO), {"type": "code", "text": table}),
        tuple(Option(label, text, (para(text),)) for label, text in zip("ABCD", texts)),
    )


@pytest.mark.parametrize("rows", list(permutations(ROWS)))
def test_simulation_follows_printed_names(rows):
    for names in permutations(NAMES):
        item = make(HEADER + "\n" + "\n".join(rows), names)
        assert registry.lookup(HOOK)(item) == [name == "Green" for name in names]


def test_saved_column_and_value_control_the_key():
    table = HEADER + "\n" + "\n".join(ROWS)
    assert runner.check_hook(make(), HOOK, "C") is None
    changed = make(table.replace("salt 08", "salt 13"))
    assert "selects A" in runner.check_hook(changed, HOOK, "C")
    assert runner.check_hook(make(table.replace("verifier 01", "verifier 08")), HOOK, "D") is None
    assert runner.check_hook(make(table.replace("verifier 01", "verifier 99")), HOOK, "C")
    assert runner.check_hook(make(table.replace("03", "01")), HOOK, "C")


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("13 08 29", "08 08 29"),
        ("salt 08", "salt 99"),
        ("verifier 01", "verifier 1"),
        ("Green", "Blue"),
        ("Amber", "Yellow"),
        ("Red 01", "Red"),
        ("Blue 04", "Blue 04 05"),
        ("08 04", "08 xx"),
        ("Account test", "Account test\nAccount other"),
    ],
)
def test_incomplete_or_invalid_simulation(old, new):
    table = HEADER + "\n" + "\n".join(ROWS)
    with pytest.raises(HashError):
        registry.lookup(HOOK)(make(table.replace(old, new)))


def test_rejects_reversed_question_and_repeated_options():
    for item in (make(stem=STEM.replace("passes", "fails")), make(names=("Red",) * 4)):
        with pytest.raises(HashError):
            registry.lookup(HOOK)(item)
