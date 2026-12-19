"""Synthetic evidence for the shared history and rollout recipes."""

from itertools import permutations

import pytest
from apcy.verify import registry, runner
from apcy.verify.items import parse_item

BURST = "logs.guessing-burst"
HISTORY = "policy.password-history"
UNUSUAL = "logs.unusual-sign-in"
ELEVATION = "logs.elevated-session"
ROUTE = "risk.crash-route"
ROLLOUT = "risk.reactivation"

INTRO = (
    "Lake Glass expects sign-ins from 08:00:00 through 16:00:00. Each account used its usual "
    "device and address. The service counts failed password attempts per account in 20-second "
    "intervals and prints the start time. An account normally has at most 4 failures per interval. "
    "Session numbers link successful sign-ins to later actions."
)
EVENTS = """07:00:00 policy: reject 10 most recent passwords including current one
07:00:01 policy: permit older passwords
08:00:00 login: user=jan success session=89
08:10:00 login: user=birch failures=2
08:10:10 login: user=lee success session=61
08:10:20 login: user=jan failures=1
08:10:40 login: user=paz failures=4
08:11:00 login: user=lee failures=13
08:11:20 login: user=lee failures=40
09:00:01 login: user=paz success session=62
09:00:02 access: session=62 administrator request granted
09:00:03 access: session=61 administrator request denied
09:00:04 access: session=61 view schedule, public access
09:00:05 access: session=62 change access policy, administrator required
16:00:00 login: user=birch success session=70
16:00:01 login: user=tam success session=71
16:00:20 login: user=lee failures=5"""

FIXES = (
    "Lake Glass lists installed versions below. In versions before OS 12, a remote request can "
    "crash the network service. In versions before App 9, opening a damaged report can crash "
    "the viewer. Each fix is included in the indicated version and all later versions of that "
    "product."
)
COLUMNS = ["App", "Station", "Network service", "Job", "OS"]
ROWS = [
    ["8", "Desk", "Off", "Read local reports", "10"],
    ["9", "East", "Public", "Read reports", "11"],
    ["9", "West", "Staff only", "Review sample reports", "11"],
    ["8", "Dock", "Public, repeated hostile traffic", "Run the sole tank alarm", "12"],
]
ALARM = (
    "A service crash stops the station. Staff have reported no crashes so far. The tank alarm "
    "monitors circulation without controlling it. If the alarm stops, staff cannot detect a loss "
    "of circulation in time to save the stock. The dock has no backup alarm."
)

# These expectations are independent of the hooks. Each stem uses the same dummy item identity.
CASES = {
    BURST: (
        "Which account shows signs of rapid online password guessing in the intervals starting "
        "at or after 08:10:00 and before 08:11:20?",
        [
            "paz at 08:10:40",
            "jan at 08:10:20",
            "birch at 08:10:00",
            "lee at 08:11:00",
        ],
        "D",
    ),
    HISTORY: (
        "The history setting counts saved hashes of past passwords, excluding the current one. "
        "Which value implements both reuse limits in the policy log?",
        ["7", "8", "9", "10"],
        "C",
    ),
    UNUSUAL: (
        "Which event suggests that someone may have signed in with a stolen password?",
        [
            "The 16:00:01 event for tam",
            "The 16:00:20 event for lee",
            "The 08:00:00 event for jan",
            "The 16:00:00 event for birch",
        ],
        "A",
    ),
    ELEVATION: (
        "Which account trail shows that someone obtained and then used elevated privileges "
        "in the same signed-in session?",
        [
            "lee signed in, gained admin rights and changed the policy.",
            "paz signed in, gained admin rights and viewed the schedule.",
            "lee signed in, gained admin rights and viewed the schedule.",
            "paz signed in, gained admin rights and changed the policy.",
        ],
        "D",
    ),
    ROUTE: (
        "An outsider can reach public services and can get staff at West and East to open a "
        "damaged report. Which route could the outsider use to disrupt work at either station "
        "through a listed flaw?",
        [
            "Have staff open the damaged report at West.",
            "Send a request to the network service at East.",
            "Have staff open the damaged report at East.",
            "Send a request to the network service at West.",
        ],
        "B",
    ),
    ROLLOUT: (
        "Staff will reactivate the network service at Desk tomorrow. Which rollout plan best "
        "protects that station against both listed flaws when service resumes?",
        [
            "Install App 9 and OS 12 before reactivation.",
            "Install OS 11 and App 10 before reactivation.",
            "Install OS 14 before reactivation and App 11 afterward.",
            "Install App 12 before reactivation and OS 13 afterward.",
        ],
        "A",
    ),
}


def paragraph(text):
    return {"type": "paragraph", "text": text}


def sample(hook, *, choices=None, stem=None, intro=INTRO, events=EVENTS, fixes=FIXES, rows=ROWS):
    question, options, _ = CASES[hook]
    if hook in {ROUTE, ROLLOUT}:
        table = {
            "type": "table",
            "caption": "Installed software and use",
            "columns": COLUMNS.copy(),
            "rows": [list(row) for row in rows],
        }
        blocks = [paragraph(fixes), table, paragraph(ALARM)]
    else:
        log = [
            {"n": i, "text": f"Jul 03 {line[:8]} lake-1 {line[9:]}"}
            for i, line in enumerate(events.splitlines(), 1)
        ]
        blocks = [paragraph(intro), {"type": "log", "rows": log}]
    record = {
        "id": "synthetic",
        "number": 1,
        "stem": [paragraph(stem or question)],
        "options": {
            label: [paragraph(text)] for label, text in zip("ABCD", choices or options, strict=True)
        },
        "stimulus": {"ref": "shared"},
    }
    return parse_item(record, {"shared": {"blocks": blocks}})


@pytest.mark.parametrize("hook", CASES)
def test_all_permutations_and_stale_keys(hook):
    _, options, key = CASES[hook]
    correct = options["ABCD".index(key)]
    for order in permutations(options):
        item = sample(hook, choices=order)
        assert registry.lookup(hook)(item) == [text == correct for text in order]
        moved = "ABCD"[order.index(correct)]
        assert runner.check_hook(item, hook, moved) is None
        wrong = next(label for label in "ABCD" if label != moved)
        assert "wrong key letter" in runner.check_hook(item, hook, wrong)


BURST_QUESTION = (
    "Consider the intervals starting at or after 08:10:00 and before 08:11:20. "
    "Which entry pairs an unusual failure rate with a threat that could explain it?"
)
FINDINGS = (
    "lee at 08:11:00 — someone using an existing session to gain access",
    "paz at 08:10:40 — someone trying passwords to gain access",
    "lee at 08:11:00 — someone trying passwords to gain access",
    "paz at 08:10:40 — someone using an existing session to gain access",
)


def test_burst_requires_the_interval_and_threat():
    # Lee's larger burst starting at the excluded upper bound is irrelevant.
    for order in permutations(FINDINGS):
        item = sample(BURST, stem=BURST_QUESTION, choices=order)
        assert registry.lookup(BURST)(item) == [text == FINDINGS[2] for text in order]
        assert runner.check_hook(item, BURST, "ABCD"[order.index(FINDINGS[2])]) is None
        stale = "ABCD"[order.index(FINDINGS[0])]
        assert "wrong key letter" in runner.check_hook(item, BURST, stale)

    events = EVENTS.replace("failures=13", "failures=4").replace("paz failures=4", "paz failures=5")
    moved = sample(BURST, stem=BURST_QUESTION, choices=FINDINGS, events=events)
    assert runner.check_hook(moved, BURST, "B") is None
    assert "wrong key letter" in runner.check_hook(moved, BURST, "C")


@pytest.mark.parametrize(
    "changes",
    [
        {"intro": INTRO.replace("at most 4", "at most 13")},
        {"intro": INTRO.replace("at most 4", "at most 3")},
        {"intro": INTRO.replace("20-second", "30-second")},
        {"stem": BURST_QUESTION.replace("before", "through")},
        {"choices": [FINDINGS[0].replace("lee", "jan"), *FINDINGS[1:]]},
        {"choices": [FINDINGS[0].replace("11:00", "11:20"), *FINDINGS[1:]]},
        {"choices": [FINDINGS[0].replace("existing", "new"), *FINDINGS[1:]]},
        {"choices": [FINDINGS[1], *FINDINGS[1:]]},
        {"choices": [FINDINGS[0].replace("lee at 08:11:00", "jan at 08:10:20"), *FINDINGS[1:]]},
    ],
)
def test_burst_finding_rejects_ambiguous_evidence_or_unpaired_threats(changes):
    args = {"stem": BURST_QUESTION, "choices": FINDINGS} | changes
    with pytest.raises(ValueError):
        registry.lookup(BURST)(sample(BURST, **args))


MONITOR_QUESTION = (
    "Which statement explains how a log monitor can identify the account that used newly "
    "granted administrator rights in these records?"
)
METHODS = (
    "Comparing sign-in times shows that the last session opened before the grant performed "
    "the restricted operation.",
    "Checking the first operation logged after a grant reveals a schedule view that needed "
    "those rights.",
    "Counting access entries shows the account that used the grant had more entries than "
    "any other account.",
    "Grouping records by session ties a sign-in to a grant and a policy change that required it.",
)
# Lee opened 62 before Paz opened 61. A denial and a public action intervene between
# the grant and the policy change. Both accounts have two access entries.
INTERLEAVED = EVENTS.replace("lee success session=61", "lee success session=62").replace(
    "paz success session=62", "paz success session=61"
)
LATE_VIEW = INTERLEAVED.replace("view schedule, public", "change access policy, public").replace(
    "change access policy, administrator", "view schedule, administrator"
)


def monitoring_item(events=INTERLEAVED, choices=METHODS, stem=MONITOR_QUESTION):
    return sample(ELEVATION, stem=stem, choices=choices, events=events)


def test_monitoring_explanations_follow_the_printed_order():
    for order in permutations(METHODS):
        item = monitoring_item(choices=order)
        assert registry.lookup(ELEVATION)(item) == [choice == METHODS[3] for choice in order]
        assert runner.check_hook(item, ELEVATION, "ABCD"[order.index(METHODS[3])]) is None
        stale = "ABCD"[order.index(METHODS[1])]
        assert "wrong key letter" in runner.check_hook(item, ELEVATION, stale)


def test_monitoring_explanations_recompute_from_the_access_records():
    # The restricted view came after an intervening public change. Making the
    # grant holder the latest sign-in supports the timing claim instead.
    assert "no option" in runner.check_hook(monitoring_item(LATE_VIEW), ELEVATION, "D")
    latest = LATE_VIEW.replace("lee success session=62", "lee success session=61").replace(
        "paz success session=61", "paz success session=62"
    )
    # Keep the grant and restrictions but put the view first in the operation sequence.
    first = LATE_VIEW.replace(
        "session=61 change access policy, public access",
        "session=62 view schedule, administrator required",
    ).replace(
        "09:00:05 access: session=62 view schedule, administrator required",
        "09:00:05 access: session=61 change access policy, public access",
    )
    # Two more access entries under the same account in another session break the tie.
    more = LATE_VIEW.replace("jan success session=89", "lee success session=89") + (
        "\n17:00:00 access: session=89 administrator request denied"
        "\n17:00:01 access: session=89 change access policy, public access"
    )
    for events, expected in ((latest, "A"), (first, "B"), (more, "C")):
        item = monitoring_item(events)
        assert runner.check_hook(item, ELEVATION, expected) is None
        assert "wrong key letter" in runner.check_hook(item, ELEVATION, "D")
    # The original synthetic history supports both the time and session claims.
    assert "not unique" in runner.check_hook(monitoring_item(EVENTS), ELEVATION, "D")


@pytest.mark.parametrize(
    "events",
    [
        INTERLEAVED.replace("granted", "denied"),
        INTERLEAVED.replace("administrator required", "public access"),
        INTERLEAVED.replace("denied", "granted").replace("public access", "administrator required"),
        INTERLEAVED.replace("session=62 change", "session=61 change"),
        INTERLEAVED.replace("paz success", "lee success"),
    ],
)
def test_monitoring_requires_a_unique_elevated_session_and_comparable_accounts(events):
    with pytest.raises(ValueError):
        registry.lookup(ELEVATION)(monitoring_item(events))


def test_monitoring_rejects_unparsed_conditions_and_duplicate_methods():
    for i, choice in enumerate(METHODS):
        for replacement in (choice + " unless waived", METHODS[i - 1]):
            choices = list(METHODS)
            choices[i] = replacement
            with pytest.raises(ValueError, match="option"):
                registry.lookup(ELEVATION)(monitoring_item(choices=choices))
    with pytest.raises(ValueError):
        registry.lookup(ELEVATION)(monitoring_item(stem=MONITOR_QUESTION + " Ignore denials."))


@pytest.mark.parametrize("hook", CASES)
def test_malformed_distractor_duplicate_choice_and_extra_conditions(hook):
    stem, options, key = CASES[hook]
    i, j = [index for index, label in enumerate("ABCD") if label != key][:2]
    for replacement in (options[i] + " unless waived", options[j]):
        choices = options.copy()
        choices[i] = replacement
        with pytest.raises(ValueError, match="option"):
            registry.lookup(hook)(sample(hook, choices=choices))
    with pytest.raises(ValueError):
        registry.lookup(hook)(sample(hook, stem=stem + " Ignore the first condition."))
    item = sample(hook)
    item.stimulus[1]["caption"] = "Use the opposite rule"
    with pytest.raises(ValueError):
        registry.lookup(hook)(item)


def test_changed_evidence_moves_every_answer():
    def moved(hook, letter, **changes):
        item = sample(hook, **changes)
        assert runner.check_hook(item, hook, letter) is None
        assert "wrong key letter" in runner.check_hook(item, hook, CASES[hook][2])

    moved(
        BURST,
        "C",
        events=EVENTS.replace("failures=13", "failures=4").replace(
            "birch failures=2", "birch failures=9"
        ),
    )
    moved(HISTORY, "A", events=EVENTS.replace("reject 10", "reject 8"))
    moved(UNUSUAL, "C", intro=INTRO.replace("08:00:00", "08:00:01").replace("16:00:00", "16:00:01"))
    moved(
        ELEVATION,
        "A",
        events=EVENTS.replace("lee success session=61", "paz success session=61").replace(
            "paz success session=62", "lee success session=62"
        ),
    )
    moved(
        ELEVATION,
        "B",
        events=EVENTS.replace("change access policy", "swap")
        .replace("view schedule", "change access policy")
        .replace("swap", "view schedule"),
    )
    # A staff-only service on an old OS is not public. A damaged report still reaches its viewer.
    rows = [row.copy() for row in ROWS]
    rows[1][-1] = "12"
    rows[2][0] = "8"
    moved(ROUTE, "A", rows=reversed(rows))
    moved(
        ROUTE,
        "D",
        rows=[
            ROWS[0],
            [*ROWS[1][:2], "Off", *ROWS[1][3:]],
            [*ROWS[2][:2], "Public", *ROWS[2][3:]],
            ROWS[3],
        ],
    )
    moved(ROLLOUT, "B", fixes=FIXES.replace("OS 12", "OS 11").replace("App 9", "App 10"))
    # The version left in place until the late update can itself already contain the fix.
    moved(ROLLOUT, "C", fixes=FIXES.replace("OS 12", "OS 14").replace("App 9", "App 8"))


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("reject 10", "reject 010"),
        ("permit older", "reject older"),
        ("permit older passwords", "reject 9 most recent passwords including current one"),
        ("07:00:01", "27:00:01"),
        ("08:10:20", "08:10:00"),
        ("08:10:20", "08:09:59"),
        ("failures=40", "failures=40 success"),
        ("failures=13", "failures=-3"),
        ("success session=70", "success session=61"),
        ("session=62 admin", "session=99 admin"),
        ("session=62 change", "session=61 change"),
        ("session=62 administrator request granted", "session=62 administrator request denied"),
        ("view schedule, public access", "view schedule, administrator required"),
        ("session=61 administrator request denied", "session=61 view schedule, public access"),
        ("session=62 change access policy, administrator required", "session=62 unknown"),
    ],
)
def test_bad_event_invalidates_shared_log(old, new):
    with pytest.raises(ValueError):
        registry.lookup(ELEVATION)(sample(ELEVATION, events=EVENTS.replace(old, new)))


@pytest.mark.parametrize(
    ("hook", "changes"),
    [
        (BURST, {"events": EVENTS.replace("08:10:40", "08:10:41")}),
        (BURST, {"intro": INTRO.replace("20-second", "30-second")}),
        (BURST, {"events": EVENTS.replace("failures=13", "failures=4")}),
        (BURST, {"events": EVENTS.replace("birch failures=2", "birch failures=13")}),
        (BURST, {"intro": INTRO.replace("at most 4", "at most 3")}),
        (HISTORY, {"choices": ["07", "8", "9", "10"]}),
        (UNUSUAL, {"intro": INTRO.replace("08:00:00", "18:00:00")}),
        (UNUSUAL, {"intro": INTRO.replace("08:00:00", "08:00:01")}),
        (UNUSUAL, {"intro": INTRO.replace("16:00:00", "16:00:01")}),
        (UNUSUAL, {"events": EVENTS + "\n17:23:00 login: user=kim success session=87"}),
        (ELEVATION, {"events": EVENTS.replace("administrator required", "public access")}),
        (
            ELEVATION,
            {
                "events": EVENTS.replace("denied", "granted").replace(
                    "public access", "administrator required"
                )
            },
        ),
        (ROUTE, {"rows": ROWS + [ROWS[1]]}),
        (ROUTE, {"rows": [*ROWS[1:], ROWS[0][:-1]]}),
        (ROUTE, {"fixes": FIXES.replace("OS 12", "OS 011")}),
        (ROUTE, {"fixes": FIXES.replace("App 9", "App 10")}),
        (ROUTE, {"fixes": FIXES.replace("OS 12", "OS 11")}),
        (ROLLOUT, {"stem": CASES[ROLLOUT][0].replace("Desk", "West")}),
        (ROLLOUT, {"stem": CASES[ROLLOUT][0].replace("Desk", "Missing")}),
    ],
)
def test_malformed_or_ambiguous_evidence(hook, changes):
    with pytest.raises(ValueError):
        registry.lookup(hook)(sample(hook, **changes))


@pytest.mark.parametrize(
    ("hook", "wrong"),
    [
        (BURST, "jan at 08:10:40"),
        (UNUSUAL, "The 16:00:20 event for tam"),
        (ELEVATION, "jan signed in, gained admin rights and viewed the schedule."),
        (ROUTE, "Have staff open the damaged report at Dock."),
        (ROLLOUT, "Install OS 15 and OS 13 before reactivation."),
        (ROLLOUT, "Install OS 15 and App 13 afterward."),
        (ROLLOUT, "Install App 8 and OS 13 before reactivation."),
    ],
)
def test_unknown_references_and_bad_plans(hook, wrong):
    with pytest.raises(ValueError, match="option"):
        registry.lookup(hook)(sample(hook, choices=[*CASES[hook][1][:3], wrong]))


def test_missing_or_multiple_results_and_invalid_rows():
    missing = sample(HISTORY, events=EVENTS.replace("reject 10", "reject 12"))
    assert "no option" in runner.check_hook(missing, HISTORY, "C")
    tied = sample(ROLLOUT, fixes=FIXES.replace("OS 12", "OS 11"))
    assert "not unique" in runner.check_hook(tied, ROLLOUT, "A")
    too_late = sample(ROLLOUT, fixes=FIXES.replace("OS 12", "OS 14"))
    assert "no option" in runner.check_hook(too_late, ROLLOUT, "A")
    item = sample(HISTORY)
    item.stimulus[1]["rows"][3]["n"] = 1
    with pytest.raises(ValueError, match="numbered"):
        registry.lookup(HISTORY)(item)
    item = sample(ROUTE)
    item.stimulus[1]["columns"][0] = "OS"
    with pytest.raises(ValueError, match="columns"):
        registry.lookup(ROUTE)(item)
