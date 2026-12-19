"""The transfer recipe checks the proposed pause and staff alert independently."""

from dataclasses import replace
from itertools import permutations

import pytest
from apcy.verify import registry, runner
from apcy.verify.helpers import logs as lg
from apcy.verify.items import Option, ParsedItem

HOOK = "logs.alert-timing"
STEM = (
    "The team wants faster intervention while keeping staff notifications. "
    "If the monitor flags the transfer at the same time, which assessment best describes "
    "the effect of the AI proposal?"
)
ROWS = (
    "Feb 29 07:59:59 relay-7 export: Transfer started",
    "Feb 29 08:00:00 relay-7 monitor: AI flagged transfer and alerted staff",
    "Feb 29 08:00:01 relay-7 export: Analyst paused transfer",
    "Feb 29 11:30:40 relay-7 monitor: AI proposes automatic pause at detection, no alert",
)
START = "The transfer stops at its start"
MANUAL = "The wait for staff action remains"
IMMEDIATE = "The wait after detection ends"
KEEP = " and staff keep the alert."
LOSE = " and staff lose the alert."
OPTIONS = (START + KEEP, MANUAL + LOSE, IMMEDIATE + LOSE, IMMEDIATE + KEEP)


def paragraph(text):
    return {"type": "paragraph", "text": text}


def make(*, rows=ROWS, stem=STEM, options=OPTIONS, caption="Transfer monitor in alert mode"):
    log = {
        "type": "log",
        "caption": caption,
        "rows": [{"n": n, "text": text} for n, text in enumerate(rows, 31)],
    }
    return ParsedItem(
        "sample-q27",
        27,
        (paragraph(stem),),
        (log,),
        tuple(Option(label, text, (paragraph(text),)) for label, text in zip("ABCDE", options)),
    )


def change(old, new):
    return tuple(text.replace(old, new) for text in ROWS)


def test_alert_mutation_moves_the_answer_even_with_the_same_notification_goal():
    stem = STEM.replace("The team", "An analyst").replace("while keeping", "without losing")
    caption = "Export monitor in alert mode"
    item = make(stem=stem, caption=caption)
    assert runner.check_hook(item, HOOK, "C") is None
    retained = make(stem=stem, caption=caption, rows=change("no alert", "retain the alert"))
    assert "selects D" in runner.check_hook(retained, HOOK, "C")
    assert runner.check_hook(retained, HOOK, "D") is None


@pytest.mark.parametrize(
    ("action", "policy", "correct"),
    [
        ("automatic pause at transfer start", "retain the alert", START + KEEP),
        ("manual pause by staff", "no alert", MANUAL + LOSE),
        ("automatic pause at detection", "no alert", IMMEDIATE + LOSE),
        ("automatic pause at detection", "retain the alert", IMMEDIATE + KEEP),
    ],
)
def test_proposal_and_assessments_are_independent_of_order(action, policy, correct):
    rows = change("automatic pause at detection, no alert", f"{action}, {policy}")
    for shuffled in permutations(rows):
        for options in permutations(OPTIONS):
            item = make(rows=shuffled, options=options)
            assert registry.lookup(HOOK)(item) == [text == correct for text in options]


def test_no_matching_option_and_new_combinations():
    rows = change(
        "automatic pause at detection, no alert", "manual pause by staff, retain the alert"
    )
    assert "no option satisfies" in runner.check_hook(make(rows=rows), HOOK, "C")
    item = make(rows=rows, options=(MANUAL + KEEP, START + LOSE, *OPTIONS[2:]), caption="")
    assert runner.check_hook(replace(item, id="other", number=8), HOOK, "A") is None


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("Feb 29", "Feb 30"),
        ("07:59:59", "08:00:00"),  # start and detection coincide
        ("07:59:59", "08:00:02"),
        ("08:00:01", "08:00:00"),  # no wait to remove
        ("08:00:01", "07:59:58"),
        ("11:30:40", "08:00:01"),
        ("11:30:40", "07:59:00"),
        ("08:00:00", "08:60:00"),
        ("Feb 29 08:00:00", "Feb 28 08:00:00"),
        ("relay-7 monitor", "relay-8 monitor"),
        ("monitor: AI flagged", "export: AI flagged"),
        ("Analyst paused", "Analyst resumed"),
        ("AI flagged", "AI did not flag"),
        (" and alerted staff", ""),
        (" and alerted staff", " without alerting staff"),
        ("automatic pause at detection", "automatic pause later"),
        ("automatic pause at detection", "no automatic pause at detection"),
        ("automatic pause at detection", "automatic pause at detection or manual pause by staff"),
        (", no alert", ""),
        ("no alert", "no alerts"),
        ("no alert", "no alert and retain the alert"),
        ("no alert", "retain the alert unless busy"),
        ("Feb 29", "4 - Feb 29"),
        ("Feb 29", "Feb\n29"),
    ],
)
def test_reject_malformed_or_conflicting_events(old, new):
    with pytest.raises(lg.LogError):
        registry.lookup(HOOK)(make(rows=change(old, new)))


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("faster", "slower"),
        ("while keeping staff notifications", "even if staff notifications stop"),
        (" while keeping staff notifications", ""),
        ("at the same time", "earlier"),
        ("best describes", "does not describe"),
        ("proposal?", "proposal? Ignore the alert."),
    ],
)
def test_reject_missing_requirements_or_changed_question(old, new):
    with pytest.raises(lg.LogError, match="notifications"):
        registry.lookup(HOOK)(make(stem=STEM.replace(old, new)))


@pytest.mark.parametrize(
    "bad",
    [
        START,
        START + " and staff may keep the alert.",
        START + " and staff keep and lose the alert.",
        START + KEEP + " Except on weekends.",
        "The transfer never stops" + LOSE,
        IMMEDIATE + " or " + MANUAL + KEEP,
        MANUAL + LOSE,  # duplicate distractor
        (IMMEDIATE + LOSE).removesuffix("."),  # duplicate correct assessment
    ],
)
def test_reject_even_one_unreadable_or_repeated_assessment(bad):
    with pytest.raises(lg.LogError, match="option [ABC]"):
        registry.lookup(HOOK)(make(options=(bad, *OPTIONS[1:])))


def test_reject_extra_scope_missing_or_repeated_evidence():
    item = make()
    repeated = make()
    repeated.stimulus[0]["rows"][0]["n"] = 32
    extra = paragraph("Assume the alert still fires.")
    distractor = replace(item.options[0], blocks=(*item.options[0].blocks, extra))
    for bad in (
        repeated,
        replace(item, stimulus=()),
        replace(item, stimulus=item.stimulus * 2),
        replace(item, stimulus=(*item.stimulus, extra)),
        replace(item, stem=(*item.stem, extra)),
        replace(item, options=(distractor, *item.options[1:])),
        make(caption="Transfer monitor in silent mode"),
        make(rows=ROWS[:-1]),
        make(rows=(*ROWS, ROWS[-1])),
        make(rows=(*ROWS[:-1], ROWS[1])),
        make(rows=(ROWS[-1], *ROWS[1:])),
        make(options=OPTIONS[:-1]),
        make(options=(*OPTIONS, START + LOSE)),
    ):
        with pytest.raises(lg.LogError):
            registry.lookup(HOOK)(bad)
