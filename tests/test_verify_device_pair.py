"""The device recipe derives the answer from the printed failures and recognition list."""

from dataclasses import replace
from itertools import permutations

import pytest
from apcy.verify import registry, runner
from apcy.verify.helpers import logs as lg
from apcy.verify.items import Option, ParsedItem

HOOK = "logs.unrecognized-device-pair"
STEM = (
    "The times and number of failures are typical for Sam Chen. They recognize "
    "desk and lab-2 but no other devices. Which two attempts warrant investigation "
    "for possible password guessing?"
)
ROWS = (
    "Feb 29 06:00:00 south login: Failed password for sam device=desk",
    "Feb 29 12:00:00 south login: Failed password for sam device=desk-1",
    "Mar  1 11:59:59 south login: Failed password for sam device=lab-20",
    "Mar  1 17:59:59 south login: Failed password for sam device=lab-2",
)
OPTIONS = (
    "The morning of February 29 and the morning of March 1",
    "The afternoon of Feb 29 and the afternoon of Mar 01",
    "The morning of March 1 and the afternoon of February 29",
    "The morning of February 29 and the afternoon of March 1",
)


def make(stem=STEM, rows=ROWS, options=OPTIONS):
    log = {
        "type": "log",
        "caption": "Failed sign-ins for Sam Chen",
        "rows": [{"n": n, "text": text} for n, text in enumerate(rows, 1)],
    }
    return ParsedItem(
        "sample-q01",
        1,
        ({"type": "paragraph", "text": stem},),
        (log,),
        tuple(
            Option(label, text, ({"type": "paragraph", "text": text},))
            for label, text in zip("ABCDE", options)
        ),
    )


def test_order_independent_and_recomputed():
    for rows in permutations(ROWS):
        assert runner.check_hook(make(rows=rows), HOOK, "C") is None
    for options in permutations(OPTIONS):
        key = "ABCD"[options.index(OPTIONS[2])]
        assert runner.check_hook(make(options=options), HOOK, key) is None

    changed = make(stem=STEM.replace("desk and", "desk-1 and"))
    assert "selects A" in runner.check_hook(changed, HOOK, "C")
    assert runner.check_hook(changed, HOOK, "A") is None
    swapped = list(ROWS)
    swapped[2] = ROWS[2].replace("lab-20", "lab-2")
    swapped[3] = ROWS[3].replace("lab-2", "desk-1")
    assert runner.check_hook(make(rows=swapped), HOOK, "B") is None


@pytest.mark.parametrize(
    "bad",
    [
        "The afternoon of March 1 and the morning of Feb 29",  # reversed duplicate distractor
        "The morning of Feb 29 and the morning of February 29",
        "The morning of Feb 29 and the afternoon of February 29",
        OPTIONS[0].replace("February 29", "February 30"),
        OPTIONS[0].replace("March 1", "March 2"),
        OPTIONS[0].replace("March", "Marzipan"),
        OPTIONS[0].replace("morning", "night"),
        OPTIONS[0] + " before 09:00",
    ],
)
def test_even_a_distractor_must_be_a_distinct_pair(bad):
    with pytest.raises(lg.LogError, match="option [AD]"):
        registry.lookup(HOOK)(make(options=(bad, *OPTIONS[1:])))


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("Feb 29", "Feb 30"),
        ("Feb 29", "Apr 29"),
        ("06:00:00", "06:60:00"),
        ("06:00:00", "12:05:00"),
        ("06:00:00", "18:00:00"),
        ("06:00:00", "05:59:59"),
        ("login", "sshd"),
        ("login", "login[10]"),
        ("Feb 29", "Feb\n29"),
        ("south", "north"),
        ("sam", "alex"),
        ("Failed", "Accepted"),
        (" device=desk", ""),
        ("device=desk", "device=desk device=lab-2"),
        ("device=desk", "device=desk!"),
        ("device=desk", "device=visitor"),
        ("device=desk", "device=lab-2"),
        ("Feb", "7 - Feb"),
    ],
)
def test_reject_malformed_or_ambiguous_failure(old, new):
    with pytest.raises(lg.LogError):
        registry.lookup(HOOK)(make(rows=(ROWS[0].replace(old, new), *ROWS[1:])))


@pytest.mark.parametrize(
    "stem",
    [
        STEM.replace("Sam Chen", "Bo Chen"),
        STEM.replace("desk and", "lab-2 and"),
        STEM.replace("desk and", "tablet and"),
        STEM.replace("desk and lab-2 ", "desk and desk-1 "),
        STEM.replace("typical", "atypical"),
        STEM.replace("but no other devices", "and other devices"),
        STEM.replace("two attempts", "two attempts before noon"),
        STEM + " Ignore the first row.",
    ],
)
def test_require_exact_scope_and_recognition_list(stem):
    with pytest.raises(lg.LogError):
        registry.lookup(HOOK)(make(stem=stem))


def test_require_one_log_four_numbered_rows_and_four_options():
    item = make()
    repeated = make()
    repeated.stimulus[0]["rows"][1]["n"] = 1
    for bad in (
        repeated,
        replace(item, stimulus=()),
        replace(item, stimulus=item.stimulus * 2),
        replace(item, stimulus=(*item.stimulus, {"type": "paragraph", "text": "Only at noon."})),
        make(rows=ROWS[:-1]),
        make(rows=(*ROWS, ROWS[0])),
        make(options=OPTIONS[:-1]),
        make(options=(*OPTIONS, OPTIONS[0])),
    ):
        with pytest.raises(lg.LogError):
            registry.lookup(HOOK)(bad)
