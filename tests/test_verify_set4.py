"""Exercise each recipe with different names, amounts, conditions and choice orders."""

from itertools import permutations

import pytest
from apcy.verify import registry, runner
from apcy.verify.items import parse_item

EXPOSURE = "logs.notice-exposure"
ORIGIN = "logs.notice-origin"
POWER = "capacity.backup-power"
GUARDS = "policy.guard-coverage"

NOTICE = (
    "Bay Transit accepts plain text notices. Each saved revision has a unique submission "
    "number. Readers and dispatchers can read notices. Only dispatchers can change departures. "
    "A view records a browser displaying a revision, including a preview."
)
EVENTS = (
    "10:11:01 hub-5 save: user=leo submission=12 notice=3 revision=1",
    "10:11:02 hub-5 save: user=ada submission=13 notice=4 revision=1",
    "10:11:04 hub-5 save: user=eli submission=14 notice=3 revision=2",
    "10:11:07 hub-5 save: user=ada submission=15 notice=4 revision=2",
    "10:11:09 hub-5 publish: notice=3 revision=2",
    "10:11:10 hub-5 view: notice=3 revision=2 user=eli reader",
    "10:11:11 hub-5 view: notice=4 revision=2 user=ren dispatcher",
    "10:11:12 hub-5 view: notice=3 revision=2 user=ty dispatcher",
    "10:11:13 hub-5 view: notice=3 revision=1 user=ada reader",
    "10:11:14 hub-5 view: notice=3 revision=2 user=eli reader",
    "10:11:15 hub-5 view: notice=3 revision=2 user=joe reader",
    "10:11:16 hub-5 publish: notice=4 revision=1",
    "10:11:19 hub-5 AI: flag submission=16 unexpected script tags in plain text field",
)
SESSION = "Pine Hill runs telescope sessions from 21:00 to 05:00 at its mountain dome."
REVIEW = (
    ("Visitor lounge heaters", "Draw 3 kW. Comfort only."),
    (
        "Backup power quotes",
        "A UPS powers one device immediately for 20 minutes at up to 0.7 kW for $250. "
        "Dome generator (3 kW) $3,050. Site generator (6.2 kW) $3,700. "
        "Both start in 20 seconds and run for 6 hours. Both serve the computer and motor. "
        "The site model also feeds the heaters. Budget $3,950.",
    ),
    (
        "Dome shutter motor",
        "Draws 2.5 kW. From 20 seconds into an outage the motor needs power to close the "
        "shutter whenever rain or snow threatens the mirror.",
    ),
    (
        "Overnight guards",
        "Two guards cover the shift. The gate is a three-minute walk from the lobby. "
        "Anyone entering the dome through its single gate "
        "must meet a guard there immediately. Inspect the courtyard and fence in person at "
        "times an observer cannot predict.",
    ),
    (
        "Telescope control computer",
        "Draws 0.7 kW. A power gap over 4 seconds costs the night's observations.",
    ),
)
STEMS = {
    EXPOSURE: (
        "Suppose viewing notice 3, revision 2, lets an attacker act "
        "with the viewer's permissions. Which assessment best describes the "
        "potential impact on accounts in this log?"
    ),
    ORIGIN: (
        "A passenger reported an unauthorized notice published at 10:11:09. Which earlier "
        "save identifies the account and submission that supplied its content?"
    ),
    POWER: (
        "Which plan best protects the observations and mirror during a 6-hour outage within "
        "the budget in row 2?"
    ),
    GUARDS: "Which assignment best meets the overnight detection requirements in row 4?",
}


def patrol(post, areas, timing="private schedule randomized"):
    return f"One guard stays {post} while the other patrols the {areas} on a {timing} nightly."


OPTIONS = {
    EXPOSURE: (
        "3 accounts at risk, including 1 with permission to change departures",
        "3 accounts at risk, including 2 with permission to change departures",
        "4 accounts at risk, including 1 with permission to change departures",
        "1 account at risk, including 1 with permission to change departures",
    ),
    ORIGIN: (
        "ada at 10:11:02 with submission 13",
        "eli at 10:11:04 with submission 14",
        "leo at 10:11:01 with submission 12",
        "ada at 10:11:07 with submission 15",
    ),
    POWER: (
        "Dome generator supplying both devices directly",
        "Dome generator with a UPS for the computer",
        "Separate UPS units for the computer and the motor",
        "Site generator with a UPS for the computer",
    ),
    GUARDS: (
        patrol("in the lobby", "fence and courtyard"),
        patrol("at the gate", "courtyard"),
        patrol("at the gate", "fence and courtyard"),
        patrol("at the gate", "fence and courtyard", "private schedule repeated"),
    ),
}
KEYS = {EXPOSURE: "A", ORIGIN: "B", POWER: "D", GUARDS: "C"}


def sample(name, *, intro=None, events=EVENTS, rows=REVIEW, stem=None, options=None):
    def paragraph(text):
        return {"type": "paragraph", "text": text}

    if name in (EXPOSURE, ORIGIN):
        exhibit = {
            "type": "log",
            "rows": [{"n": i, "text": "May 31 " + t} for i, t in enumerate(events, 1)],
        }
        context = NOTICE
    else:
        exhibit = {
            "type": "table",
            "caption": "Overnight review",
            "columns": ["Item", "Overnight detail"],
            "row_numbers": True,
            "rows": [list(row) for row in rows],
        }
        context = SESSION
    return parse_item(
        {
            "id": "synthetic",
            "number": 77,
            "stem": [paragraph(stem or STEMS[name])],
            "stimulus": {"ref": "shared"},
            "options": {
                label: [paragraph(text)]
                for label, text in zip("ABCD", options or OPTIONS[name], strict=True)
            },
        },
        {"shared": {"blocks": [paragraph(intro or context), exhibit]}},
    )


@pytest.mark.parametrize("name", KEYS)
@pytest.mark.parametrize("order", list(permutations("ABCD")))
def test_all_option_orders_and_stale_keys(name, order):
    choices = dict(zip("ABCD", OPTIONS[name], strict=True))
    item = sample(name, options=[choices[label] for label in order])
    expected = order.index(KEYS[name])
    assert registry.lookup(name)(item) == [i == expected for i in range(4)]
    assert runner.check_hook(item, name, "ABCD"[expected]) is None
    assert "wrong key letter" in runner.check_hook(item, name, "ABCD"[(expected + 1) % 4])


RISK_STEM = (
    "Suppose an attacker altered the stored text of notice 3, revision 2. Each display "
    "of that revision gives the attacker an independent one-in-four chance to act with the "
    "viewer's permissions. Across the logged views, which assessment best describes the chance "
    "of at least one success against each viewer and the potential impact on departures?"
)
RISK_OPTIONS = (
    "Success is equally likely against both viewers. Two exposed accounts can change departures.",
    "Success is more likely against eli. Two exposed accounts can change departures.",
    "Success is equally likely against both viewers. One exposed account can change departures.",
    "Success is more likely against eli. One exposed account can change departures.",
)
TWO_VIEWERS = tuple(event for event in EVENTS if "user=joe" not in event)


def viewer_risk(events=TWO_VIEWERS, options=RISK_OPTIONS, stem=RISK_STEM):
    return sample(EXPOSURE, events=events, stem=stem, options=options)


def test_risk_permutations_and_stale_keys():
    # The repeated viewer here is a reader, while the one-time viewer is a dispatcher.
    for order in permutations(RISK_OPTIONS):
        item = viewer_risk(options=order)
        assert registry.lookup(EXPOSURE)(item) == [text == RISK_OPTIONS[3] for text in order]
        assert runner.check_hook(item, EXPOSURE, "ABCD"[order.index(RISK_OPTIONS[3])]) is None
        stale = "ABCD"[order.index(RISK_OPTIONS[2])]
        assert "wrong key letter" in runner.check_hook(item, EXPOSURE, stale)


@pytest.mark.parametrize(
    "repeat,promote,key", [(False, False, "C"), (True, True, "B"), (False, True, "A")]
)
def test_repeat_displays_and_viewer_rights_change_risk_independently(repeat, promote, key):
    events = [
        event.replace("eli reader", "eli dispatcher") if promote else event
        for event in TWO_VIEWERS
        if repeat or "10:11:14" not in event
    ]
    item = viewer_risk(events)
    assert runner.check_hook(item, EXPOSURE, key) is None
    assert "wrong key letter" in runner.check_hook(item, EXPOSURE, "D")


def test_viewer_risk_rejects_changed_assumptions_and_unsupported_claims():
    for item in (
        viewer_risk(events=EVENTS),
        viewer_risk(stem=RISK_STEM.replace("independent", "overall")),
        viewer_risk(stem=RISK_STEM.replace("revision 2", "revision 1")),
        viewer_risk(options=[*RISK_OPTIONS[:3], RISK_OPTIONS[3].replace("eli", "ren")]),
        viewer_risk(options=[*RISK_OPTIONS[:3], RISK_OPTIONS[3] + " Per view."]),
        viewer_risk(options=[*RISK_OPTIONS[:3], RISK_OPTIONS[2]]),
    ):
        with pytest.raises(ValueError):
            registry.lookup(EXPOSURE)(item)
    events = [event.replace("ty dispatcher", "ty reader") for event in TWO_VIEWERS]
    assert "no option" in runner.check_hook(viewer_risk(events), EXPOSURE, "D")


DELIVERY_STEM = (
    "A separate drill compares the stored and reflected forms of a web attack on "
    "notice 3, revision 2. Viewers follow the attacker's link in rows 6 and 8 and use "
    "the menu otherwise. Each exposure gives the attacker an independent one-in-four "
    "chance to act as the viewer. Which assessment best describes the chance of at "
    "least one compromise and the potential impact on departures?"
)
DELIVERY_OPTIONS = (
    "Type I is more likely to compromise eli than ty. Two exposed accounts can change departures.",
    "Type II is more likely to compromise eli than ty. Two exposed accounts can change departures.",
    "Type I is more likely to compromise eli than ty. One exposed account can change departures.",
    "Type II is more likely to compromise eli than ty. One exposed account can change departures.",
)


def delivery(events=TWO_VIEWERS, stem=DELIVERY_STEM, options=DELIVERY_OPTIONS):
    return sample(EXPOSURE, events=events, stem=stem, options=options)


@pytest.mark.parametrize("named", [False, True])
def test_delivery_permutations_and_stale_keys(named):
    # Both followed the link once. The second visit by the reader came through the menu.
    stem, options = DELIVERY_STEM, DELIVERY_OPTIONS
    if named:
        stem = stem.replace("compares", "replays only the visits in the log. It compares")
        options = tuple(
            text.replace("Type II", "The stored form").replace("Type I", "The reflected form")
            for text in options
        )
        with pytest.raises(ValueError, match="option A"):
            registry.lookup(EXPOSURE)(delivery(stem=stem, options=DELIVERY_OPTIONS))
    for order in permutations(options):
        item = delivery(stem=stem, options=order)
        flags = [text == options[3] for text in order]
        assert registry.lookup(EXPOSURE)(item) == flags
        for letter, correct in zip("ABCD", flags, strict=True):
            error = runner.check_hook(item, EXPOSURE, letter)
            if correct:
                assert error is None
            else:
                assert "wrong key letter" in error


def test_delivery_depends_on_route_repeat_views_and_privileges():
    promoted = [event.replace("eli reader", "eli dispatcher") for event in TWO_VIEWERS]
    assert runner.check_hook(delivery(promoted), EXPOSURE, "B") is None
    assert "wrong key letter" in runner.check_hook(delivery(promoted), EXPOSURE, "D")
    # Both link visits now belong to eli. Both types expose eli more, with different impacts.
    stem = DELIVERY_STEM.replace("6 and 8", "6 and 10")
    assert "not unique" in runner.check_hook(delivery(promoted, stem), EXPOSURE, "B")
    # Two menu visits by ty tie the stored counts. Only the reflected claim survives.
    tied = [*promoted, "10:11:20 hub-5 view: notice=3 revision=2 user=ty dispatcher"]
    assert runner.check_hook(delivery(tied, stem), EXPOSURE, "C") is None
    assert "wrong key letter" in runner.check_hook(delivery(tied, stem), EXPOSURE, "B")
    assert "no option" in runner.check_hook(delivery(tied), EXPOSURE, "B")
    # Moving the repeat to another revision also removes the original difference.
    changed = [
        event.replace("revision=2", "revision=1") if "10:11:14" in event else event
        for event in TWO_VIEWERS
    ]
    assert "no option" in runner.check_hook(delivery(changed), EXPOSURE, "D")


def test_delivery_follows_the_viewers_in_the_comparison_and_the_printed_role_rule():
    events = [
        event.replace("eli reader", "ty dispatcher") if "10:11:14" in event else event
        for event in TWO_VIEWERS
    ]
    assert "no option" in runner.check_hook(delivery(events), EXPOSURE, "D")
    swapped = [text.replace("eli than ty", "ty than eli") for text in DELIVERY_OPTIONS]
    assert runner.check_hook(delivery(events, options=swapped), EXPOSURE, "D") is None
    readers = [event.replace("ty dispatcher", "ty reader") for event in events]
    assert "no option" in runner.check_hook(delivery(readers, options=swapped), EXPOSURE, "D")
    item = sample(
        EXPOSURE,
        intro=NOTICE.replace("Only dispatchers", "Only readers"),
        events=readers,
        stem=DELIVERY_STEM,
        options=swapped,
    )
    assert runner.check_hook(item, EXPOSURE, "B") is None


@pytest.mark.parametrize(
    "old,new",
    [
        ("6 and 8", "6 and 6"),  # repeat reference
        ("6 and 8", "6 and 5"),  # publication
        ("6 and 8", "6 and 7"),  # other notice
        ("6 and 8", "6 and 9"),  # other revision
        ("6 and 8", "6 and 18"),  # no such row
        ("revision 2", "revision 1"),
        ("independent", "overall"),
        ("menu otherwise", "menu twice"),
        ("stored and reflected", "stored"),
    ],
)
def test_delivery_requires_matching_evidence_and_complete_assumptions(old, new):
    with pytest.raises(ValueError):
        registry.lookup(EXPOSURE)(delivery(stem=DELIVERY_STEM.replace(old, new)))


def test_delivery_rejects_unsupported_claims_and_extra_viewers():
    for old, new in (
        ("Type I", "Type III"),
        ("than ty", "than eli"),
        ("than ty", "than ren"),  # different notice
        ("departures.", "departures after publication."),
    ):
        options = [DELIVERY_OPTIONS[0].replace(old, new), *DELIVERY_OPTIONS[1:]]
        with pytest.raises(ValueError, match="option A"):
            registry.lookup(EXPOSURE)(delivery(options=options))
    with pytest.raises(ValueError, match="duplicate choice"):
        registry.lookup(EXPOSURE)(delivery(options=[DELIVERY_OPTIONS[1], *DELIVERY_OPTIONS[1:]]))
    with pytest.raises(ValueError, match="two distinct viewers"):
        registry.lookup(EXPOSURE)(delivery(EVENTS))


@pytest.mark.parametrize("name", KEYS)
def test_extra_conditions_duplicates_and_bad_distractors(name):
    read = registry.lookup(name)
    choices = list(OPTIONS[name])
    wrong = int(KEYS[name] == "A")
    choices[wrong] += " unless otherwise instructed"
    with pytest.raises(ValueError, match=f"option {'ABCD'[wrong]}"):
        read(sample(name, options=choices))
    choices[wrong] = OPTIONS[name][2]
    with pytest.raises(ValueError, match="duplicate"):
        read(sample(name, options=choices))
    with pytest.raises(ValueError):
        read(sample(name, stem=STEMS[name] + " Consider the first three rows."))
    with pytest.raises(ValueError):
        read(sample(name, intro=(NOTICE if name in (EXPOSURE, ORIGIN) else SESSION) + " Extra."))


def test_revision_role_and_publication_are_selected_from_print():
    # The author is a viewer too. Repeated views count once, previews count, saves do not.
    item = sample(EXPOSURE, intro=NOTICE.replace("Only dispatchers", "Only readers"))
    assert runner.check_hook(item, EXPOSURE, "B") is None
    events = [event.replace("user=joe reader", "user=joe dispatcher") for event in EVENTS]
    assert runner.check_hook(sample(EXPOSURE, events=events), EXPOSURE, "B") is None
    stem = STEMS[EXPOSURE].replace("notice 3", "notice 4")
    assert runner.check_hook(sample(EXPOSURE, stem=stem), EXPOSURE, "D") is None
    stem = STEMS[ORIGIN].replace("10:11:09", "10:11:16")
    assert runner.check_hook(sample(ORIGIN, stem=stem), ORIGIN, "A") is None
    events = [event.replace("publish: notice=3", "publish: notice=4") for event in EVENTS]
    assert runner.check_hook(sample(ORIGIN, events=events), ORIGIN, "D") is None


@pytest.mark.parametrize(
    "old,new",
    [
        ("10:11:16", "10:11:09"),
        ("10:11:16", "10:11:60"),
        ("10:11:19 hub-5", "10:11:19 hub-6"),
        ("submission=15", "submission=12"),
        ("submission=15 notice=4", "submission=15 notice=3"),
        ("publish: notice=3", "publish: notice=7"),
        ("user=ty dispatcher", "user=eli dispatcher"),
        ("user=ty dispatcher", "user=ty owner"),
        ("user=ty dispatcher", "user=ty dispatcher disabled"),
        ("revision=1 user=ada", "revision=8 user=ada"),
        ("script tags", "unparsed"),
        ("save:", "delete:"),
    ],
)
def test_malformed_or_ambiguous_journal(old, new):
    events = [event.replace(old, new) for event in EVENTS]
    for name in (EXPOSURE, ORIGIN):
        with pytest.raises(ValueError):
            registry.lookup(name)(sample(name, events=events))


@pytest.mark.parametrize(
    "name,old,new",
    [
        (EXPOSURE, "revision 2", "revision 5"),
        (ORIGIN, "10:11:09", "10:11:10"),
        (POWER, "row 2", "row 4"),
        (GUARDS, "row 4", "row 40"),
    ],
)
def test_missing_or_misdirected_reference(name, old, new):
    with pytest.raises(ValueError):
        registry.lookup(name)(sample(name, stem=STEMS[name].replace(old, new)))


def revised(*edits):
    rows = REVIEW
    for old, new in edits:
        assert any(old in detail for _, detail in rows)
        rows = [(name, detail.replace(old, new)) for name, detail in rows]
    return rows


@pytest.mark.parametrize(
    "old,new",
    [
        ("$3,950", "$3,949"),  # site plus UPS now over budget
        ("6.2 kW", "6.199 kW"),  # heater demand counts for the site model
        ("Draws 0.7", "Draws 0.701"),  # UPS too small
        ("up to 0.7", "up to 0.699"),
        ("start in 20", "start in 21"),  # motor deadline
        ("run for 6", "run for 5"),
    ],
)
def test_one_failed_constraint_leaves_no_power_plan(old, new):
    item = sample(POWER, rows=revised((old, new)))
    assert "no option" in runner.check_hook(item, POWER, KEYS[POWER])


def test_cost_load_start_and_duration_boundaries_change_the_choice():
    rows = revised(("3 kW)", "3.2 kW)"))
    assert "not unique" in runner.check_hook(sample(POWER, rows=rows), POWER, "D")
    rows = revised(("3 kW)", "3.2 kW)"), ("$3,950", "$3,300"))
    assert runner.check_hook(sample(POWER, rows=rows), POWER, "B") is None
    rows = revised(("3 kW)", "3.2 kW)"), ("$3,950", "$3,050"), ("start in 20", "start in 4"))
    assert runner.check_hook(sample(POWER, rows=rows), POWER, "A") is None
    rows = revised(("20 minutes", "360 minutes"), ("up to 0.7", "up to 2.5"), ("$3,950", "$500"))
    assert runner.check_hook(sample(POWER, rows=rows), POWER, "C") is None
    rows = revised(("start in 20", "start in 1204"), ("From 20", "From 1300"))
    assert runner.check_hook(sample(POWER, rows=rows), POWER, "D") is None
    rows = revised(("start in 20", "start in 1205"), ("From 20", "From 1300"))
    assert "no option" in runner.check_hook(sample(POWER, rows=rows), POWER, "D")


def test_post_and_in_person_inspection_of_each_area_at_unpredictable_times():
    rows = revised(("single gate", "single lobby"))
    assert runner.check_hook(sample(GUARDS, rows=rows), GUARDS, "A") is None
    rows = revised(("courtyard and fence", "courtyard"))
    assert "not unique" in runner.check_hook(sample(GUARDS, rows=rows), GUARDS, "C")
    for change in (
        ("stays at the gate", "walks between the lobby and gate"),
        ("patrols the fence and courtyard", "checks the fence and courtyard by camera"),
        ("fence and courtyard", "fence"),
        ("private", "publicly posted"),
    ):
        choices = list(OPTIONS[GUARDS])
        choices[2] = choices[2].replace(*change)
        assert "no option" in runner.check_hook(sample(GUARDS, options=choices), GUARDS, "C")


@pytest.mark.parametrize(
    "name,old,new",
    [
        (POWER, "3,950", "3,95"),
        (POWER, "3,950", "3,950. A discount applies"),
        (POWER, "20 minutes", "20 hours"),
        (POWER, "0.7 kW", "0 kW"),
        (POWER, "0.7 kW", "0.7 kWh"),
        (GUARDS, "Two guards", "Three guards"),
        (GUARDS, "in person", "by camera"),
        (GUARDS, "courtyard and fence", "courtyard and courtyard"),
        (GUARDS, "cannot predict", "can predict"),
    ],
)
def test_reject_bad_or_unreadable_requirements(name, old, new):
    with pytest.raises(ValueError):
        registry.lookup(name)(sample(name, rows=revised((old, new))))


@pytest.mark.parametrize("name", [GUARDS, POWER])
def test_no_silent_table_or_reference_changes(name):
    for row in (REVIEW[1], REVIEW[3], ("Extra rule", "Choose the cheapest"), ("Blank",)):
        with pytest.raises(ValueError):
            registry.lookup(name)(sample(name, rows=(*REVIEW, row)))
    item = sample(name)
    item.stimulus[1]["row_numbers"] = False
    with pytest.raises(ValueError):
        registry.lookup(name)(item)
