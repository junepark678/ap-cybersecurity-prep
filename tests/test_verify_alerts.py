"""Synthetic replays for the printed alert cutoff recipe."""

from dataclasses import replace
from itertools import permutations

import pytest
from apcy.verify import registry, runner
from apcy.verify.helpers import logs as lg
from apcy.verify.items import parse_item

HOOK = "logs.alert-cutoff"
CAPTION = "Clay Works · AI replay of 30 attacks and routine traffic, one score per event"
STEM = (
    "The current cutoff is 72%. The team needs alerts for at least 22 attacks and can "
    "investigate at most seven false alarms. Which recommendation best meets both limits "
    "on the replay?"
)
ROWS = (
    "Apr 09 08:01:00 clay-1 model: cutoff 72% true alerts 12 false alerts 0",
    "Apr 09 08:02:00 clay-1 model: cutoff 58% true alerts 17 false alerts 2",
    "Apr 09 08:03:00 clay-1 model: cutoff 42% true alerts 22 false alerts 7",
    "Apr 09 08:04:00 clay-1 model: cutoff 21% true alerts 26 false alerts 13",
)
OPTIONS = (
    "Move to 58% to keep five investigations in reserve.",
    "Move to 42% to use the full false alarm allowance.",
    "Retain 72% to minimize unnecessary investigations.",
    "Move to 21% to catch the largest number of attacks.",
)


def make(stem=STEM, rows=ROWS, options=OPTIONS, caption=CAPTION):
    log = {
        "type": "log",
        "caption": caption,
        "rows": [{"n": n, "text": text} for n, text in enumerate(rows, 1)],
    }
    item = {
        "id": "sample-q01",
        "number": 1,
        "stimulus": {"blocks": [log]},
        "stem": [{"type": "paragraph", "text": stem}],
        "options": {
            label: [{"type": "paragraph", "text": text}]
            for label, text in zip("ABCD", options, strict=True)
        },
    }
    return parse_item(item, {})


def test_both_limits_inclusive_in_any_order():
    for rows in permutations(ROWS):
        assert runner.check_hook(make(rows=rows), HOOK, "B") is None
    for options in permutations(OPTIONS):
        item = make(options=options)
        index = options.index(OPTIONS[1])
        assert runner.check_hook(item, HOOK, "ABCD"[index]) is None
        assert "wrong key letter" in runner.check_hook(item, HOOK, "ABCD"[index - 1])


def test_limits_are_recomputed_and_reasons_cannot_break_a_tie():
    assert "no option satisfies" in runner.check_hook(make(STEM.replace("22", "23")), HOOK, "B")
    tied = make(STEM.replace("22", "17"))
    assert "not unique: options A, B" in runner.check_hook(tied, HOOK, "B")
    # A second qualifying option with a stale reserve claim must still fail verification.
    stale = make(STEM.replace("22", "17"), options=(OPTIONS[0].replace("five", "4"), *OPTIONS[1:]))
    assert "option A" in runner.check_hook(stale, HOOK, "B")

    stem = STEM.replace("22", "23").replace("seven", "14")
    options = (
        OPTIONS[0].replace("five", "twelve"),
        "Move to 42% to keep 7 investigations in reserve.",
        *OPTIONS[2:],
    )
    changed = make(stem, options=options)
    assert "selects D" in runner.check_hook(changed, HOOK, "B")
    assert runner.check_hook(changed, HOOK, "D") is None


def test_row_counts_alone_can_remove_add_or_change_the_answer():
    lower = ROWS[2].replace("22", "21")
    fewer = ROWS[3].replace("13", "7")
    none = make(rows=(*ROWS[:2], lower, ROWS[3]))
    assert "no option satisfies" in runner.check_hook(none, HOOK, "B")
    tied = make(rows=(*ROWS[:3], fewer))
    assert "not unique: options B, D" in runner.check_hook(tied, HOOK, "B")
    changed = make(rows=(*ROWS[:2], lower, fewer))
    assert runner.check_hook(changed, HOOK, "D") is None


@pytest.mark.parametrize(
    "old, new",
    [
        ("72%", "73%"),
        ("72%", "58%"),
        ("72%", "101%"),
        ("at least", "more than"),
        ("at most", "fewer than"),
        ("and can", "or can"),
        ("22", "-1"),
        ("seven", "7.5"),
        ("seven", "seven or eight"),
        ("best meets", "does not meet"),
        ("replay?", "replay? Ignore the last row."),
    ],
)
def test_requires_one_current_cutoff_and_two_inclusive_limits(old, new):
    with pytest.raises(lg.LogError):
        registry.lookup(HOOK)(make(STEM.replace(old, new)))


@pytest.mark.parametrize(
    "index, old, new",
    [
        (0, "five", "four"),
        (0, "five", "5 or 6"),
        (0, "58%", "59%"),
        (0, "58%", "58% or 42%"),
        (0, "Move to", "Retain"),
        (1, "use the full", "exceed the"),
        (1, "42%", "21%"),
        (2, "Retain", "Move to"),
        (2, "minimize unnecessary investigations", "catch the largest number of attacks"),
        (3, "catch the largest number of attacks", "minimize unnecessary investigations"),
    ],
)
def test_every_recommendation_must_match_its_row(index, old, new):
    options = list(OPTIONS)
    options[index] = options[index].replace(old, new)
    with pytest.raises(lg.LogError, match=f"option {'ABCD'[index]}"):
        registry.lookup(HOOK)(make(options=options))


def test_stale_cap_or_row_facts_fail_even_if_the_numeric_winner_is_unchanged():
    hook = registry.lookup(HOOK)
    with pytest.raises(lg.LogError, match="option A"):
        hook(make(rows=(ROWS[0], ROWS[1].replace("alerts 2", "alerts 3"), *ROWS[2:])))
    updated_reserve = OPTIONS[0].replace("five", "6")
    with pytest.raises(lg.LogError, match="option B"):
        hook(make(STEM.replace("seven", "8"), options=(updated_reserve, *OPTIONS[1:])))
    with pytest.raises(lg.LogError, match="exactly once"):
        hook(make(options=(*OPTIONS[:3], OPTIONS[0])))


@pytest.mark.parametrize(
    "old, new",
    [
        ("Apr 09", "Apr 31"),
        ("Apr 09", "Apr 10"),
        ("Apr 09", "8 - Apr 09"),
        ("08:02", "08:60"),
        ("clay-1", "clay-2"),
        ("model:", "other:"),
        ("58%", "72%"),
        ("58%", "158%"),
        ("58%", "058%"),
        ("17", "11"),  # fewer attacks than at the higher cutoff
        ("17", "-1"),
        ("17", "17.5"),
        ("true alerts 17 ", ""),
        ("false alerts 2", "false alerts 8"),
        ("false alerts 2", "false alerts 2 false alerts 4"),
        ("false alerts 2", "false alerts 2 at cutoff 42%"),
    ],
)
def test_reject_invalid_replay_evidence_even_on_a_distractor(old, new):
    rows = (ROWS[0], ROWS[1].replace(old, new), *ROWS[2:])
    with pytest.raises(lg.LogError):
        registry.lookup(HOOK)(make(rows=rows))


def test_reject_ambiguous_or_incomplete_evidence():
    item = make()
    repeated = make()
    repeated.stimulus[0]["rows"][2]["n"] = 2
    for bad in (
        repeated,
        make(rows=ROWS[:-1]),
        make(rows=(*ROWS, ROWS[0])),
        make(caption=""),
        make(caption=CAPTION.replace("30", "25")),
        make(caption=CAPTION + " Ignore the last row."),
        replace(item, stimulus=()),
        replace(item, stimulus=item.stimulus * 2),
        replace(item, stem=item.stem * 2),
        replace(item, options=item.options[:-1]),
    ):
        with pytest.raises(lg.LogError):
            registry.lookup(HOOK)(bad)
