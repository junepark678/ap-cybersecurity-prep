"""Check the classroom convention against toy counts."""

from itertools import permutations

import pytest
from apcy.verify import registry, runner
from apcy.verify.helpers.keys import KeyFlowError
from apcy.verify.items import Option, ParsedItem

HOOK = "keys.midpoint-length"
OPTIONS = ("9 bits", "10 bits", "11 bits", "12 bits")


def question(count, choices=OPTIONS):
    stem = (
        "A classroom model estimates that finding a uniformly chosen binary key takes "
        f"about {count} distinct guesses on average. Using the usual midpoint estimate for "
        "the number of guesses, what key length fits this result?"
    )
    return ParsedItem(
        "toy",
        1,
        ({"type": "paragraph", "text": stem},),
        (),
        tuple(Option(label, text, ()) for label, text in zip("ABCD", choices)),
    )


@pytest.mark.parametrize("choices", list(permutations(OPTIONS)))
def test_midpoint_is_half_the_keyspace(choices):
    for count, expected in zip(("256", "512", "1,024", "2048"), OPTIONS):
        item = question(count, choices)
        assert registry.lookup(HOOK)(item) == [text == expected for text in choices]


@pytest.mark.parametrize("count", ["0", "257", "-128", "12,8", "3.5", "1024 or 2048"])
def test_reject_invalid_midpoints(count):
    with pytest.raises(KeyFlowError):
        registry.lookup(HOOK)(question(count))


def test_missing_duplicate_and_stale_choices():
    assert runner.check_hook(question("256"), HOOK, "A") is None
    assert runner.check_hook(question("512"), HOOK, "A")
    assert runner.check_hook(question("128"), HOOK, "A")
    for bad in ("10 bits", "9 bytes"):
        with pytest.raises(KeyFlowError):
            registry.lookup(HOOK)(question("256", (bad, *OPTIONS[1:])))
