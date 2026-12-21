"""The machine checks of module m2-lower of sat-1: the student-produced responses, and that every
check fails when an input, a key, a figure or a calculator readout is changed.

`tests/sat_machine_sat1.py` holds the checks (two methods per item); the ledger agreement and the
shared derivation tests are in `tests/test_sat_machine_sat1.py`."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest
import sat_machine_sat1 as machine
from apcy.yamlio import load_yaml

M2 = sorted(name for name in machine.CHECKS if "-m2-lower-" in name)

SPR_FORMS = {
    "sat-1-m2-lower-q04": [".32"],
    "sat-1-m2-lower-q06": ["15/4"],
    "sat-1-m2-lower-q07": ["3"],
    "sat-1-m2-lower-q11": ["9/4"],
    "sat-1-m2-lower-q18": ["11"],
}


def test_every_slot_of_the_module_has_a_check() -> None:
    blueprint = load_yaml(machine.BLUEPRINT)
    module = next(m for m in blueprint["modules"] if m["id"] == "m2-lower")
    assert M2 == sorted(s["id"] for s in module["slots"]) and len(M2) == 22


def test_the_five_student_produced_responses_list_their_accepted_forms() -> None:
    blueprint = load_yaml(machine.BLUEPRINT)
    module = next(m for m in blueprint["modules"] if m["id"] == "m2-lower")
    asked = sorted(s["id"] for s in module["slots"] if s["format"] == "spr")
    assert asked == sorted(SPR_FORMS)
    found = machine.records()
    for name, forms in SPR_FORMS.items():
        assert found[name]["accepted_forms"] == forms, name
    assert all(found[n]["accepted_forms"] == [] for n in M2 if n not in SPR_FORMS)


def test_the_record_kinds_are_structural_for_the_graph_and_the_study_and_exact_elsewhere() -> None:
    found = machine.records()
    structural = {"sat-1-m2-lower-q01", "sat-1-m2-lower-q19"}
    for name in M2:
        assert found[name]["kind"] == ("structural" if name in structural else "exact"), name
        assert len(set(found[name]["methods"])) == 2, name
        assert all(len(m) <= 60 for m in found[name]["methods"]), name


@pytest.fixture
def copy_of_items(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    target = tmp_path / "sat-1"
    shutil.copytree(machine.ITEMS, target)
    monkeypatch.setattr(machine, "ITEMS", target)
    return target


def edit(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text, old
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


CHANGES = [
    ("q01", "base: 2", "base: 3", "key: D", "key: C"),
    ("q02", "d: 13", "d: 14", "key: C", "key: D"),
    ("q03", "top: 13", "top: 14", "key: C", "key: B"),
    ("q04", "brass: 10", "brass: 11", "- '0.32'", "- '0.34'"),
    ("q05", "target: 10", "target: 11", "key: A", "key: B"),
    ("q06", "rate: 4", "rate: 5", "- '3.75'", "- '4'"),
    ("q07", "slope: 2", "slope: 3", "- '3'", "- '4'"),
    ("q08", "c: 60", "c: 61", "key: B", "key: C"),
    ("q09", "d: 40", "d: 41", "key: C", "key: D"),
    ("q10", "c: 24", "c: 25", "key: D", "key: C"),
    ("q11", "t1: '16.5'", "t1: '17.5'", "- '2.25'", "- '2.5'"),
    ("q12", "margin: 3", "margin: 4", "key: A", "key: B"),
    ("q13", "start: 12000", "start: 12001", "key: D", "key: C"),
    ("q14", "leg: 5", "leg: 6", "key: B", "key: C"),
    ("q15", "c: 18", "c: 19", "key: A", "key: B"),
    ("q16", "c: 12", "c: 13", "key: D", "key: C"),
    ("q17", "j: 6", "j: 5", "key: C", "key: B"),
    ("q18", "c: 31", "c: 32", "- '11'", "- '12'"),
    ("q19", "group: 40", "group: 41", "key: B", "key: C"),
    ("q20", "c: 15", "c: 14", "key: B", "key: C"),
    ("q21", "c2: 12", "c2: 13", "key: A", "key: B"),
    ("q22", "py: 36", "py: 35", "key: B", "key: C"),
]


@pytest.mark.parametrize(
    ("slot", "old", "new"),
    [(q, o, n) for q, o, n, _, _ in CHANGES] + [(q, o, n) for q, _, _, o, n in CHANGES],
)
def test_a_changed_param_or_key_fails_its_check(
    copy_of_items: Path, slot: str, old: str, new: str
) -> None:
    item = f"sat-1-m2-lower-{slot}"
    edit(copy_of_items / f"{item}.yaml", old, new)
    with pytest.raises(machine.CheckFailure):
        machine.CHECKS[item]()


FIGURES = [
    ("q01", "x: 2\n  y: 12", "x: 2\n  y: 13"),
    ("q03", "x: 13\n  y: 9", "x: 14\n  y: 9"),
    ("q03", "label: '13'", "label: '14'"),
    ("q04", "  - 10\n", "  - 11\n"),
    ("q06", "x: 2\n  y: 7", "x: 2\n  y: 8"),
    ("q14", "label: '5'", "label: '6'"),
    ("q14", "x: 12\n  y: 0", "x: 13\n  y: 0"),
]


@pytest.mark.parametrize(("slot", "old", "new"), FIGURES)
def test_a_figure_changed_without_its_params_fails(
    copy_of_items: Path, slot: str, old: str, new: str
) -> None:
    item = f"sat-1-m2-lower-{slot}"
    edit(copy_of_items / "figures" / f"{item}.fig.yaml", old, new)
    with pytest.raises(machine.CheckFailure):
        machine.CHECKS[item]()


READOUTS = [
    ("q03", "reads: '153'", "reads: '154'"),
    ("q12", "reads: '29'", "reads: '30'"),
    ("q12", "reads: '35'", "reads: '36'"),
    ("q07", "-2 and 5", "-2 and 6"),
    ("q07", "its lowest point at x = 0.5", "its lowest point at x = 1.5"),
    (
        "q07",
        "the parabola opens upward, with its lowest point at x = 0.5",
        "the parabola crosses the line at -2 and 5",
    ),
    ("q16", "x = -1.5 and x = 4", "x = -1.5 and x = 5"),
    # right numbers, wrong meaning: a downward parabola with a maximum, y-values for x-values and
    # crossings of the other axis
    (
        "q07",
        "the parabola opens upward, with its lowest point at x = 0.5",
        "the parabola opens downward, with its highest point at x = 0.5",
    ),
    ("q07", "with x-coordinates -2 and 5", "with y-coordinates -2 and 5"),
    ("q16", "crosses the x-axis at", "crosses the y-axis at"),
    ("q16", "crosses the x-axis at x = -1.5 and x = 4", "has its vertex at x = -1.5 and x = 4"),
    # the window has to reach the crossing (5, 16): missing, too low, or only the default top
    ("q07", "with the window extended so y reaches 20, the line", "the line"),
    ("q07", "so y reaches 20", "so y reaches 12"),
    ("q07", "so y reaches 20", "so y reaches 10"),
    ("q07", "so y reaches 20", "so y reaches 15"),
]


@pytest.mark.parametrize(("slot", "old", "new"), READOUTS)
def test_a_wrong_calculator_readout_is_refused(
    copy_of_items: Path, slot: str, old: str, new: str
) -> None:
    item = f"sat-1-m2-lower-{slot}"
    edit(copy_of_items / f"{item}.yaml", old, new)
    with pytest.raises(machine.CheckFailure):
        machine.CHECKS[item]()


def test_a_window_that_reaches_the_crossing_is_still_accepted(copy_of_items: Path) -> None:
    edit(copy_of_items / "sat-1-m2-lower-q07.yaml", "so y reaches 20", "so y reaches 16")
    machine.check_l07()


def test_a_readout_of_the_intersections_before_the_line_is_plotted_is_refused(
    copy_of_items: Path,
) -> None:
    """Swapping the two plot steps puts the intersection readout on the parabola alone."""
    path = copy_of_items / "sat-1-m2-lower-q07.yaml"
    edit(path, "expr: x^2-x-4", "expr: TEMP")
    edit(path, "expr: 2*x+6", "expr: x^2-x-4")
    edit(path, "expr: TEMP", "expr: 2*x+6")
    with pytest.raises(machine.CheckFailure):
        machine.check_l07()


def test_a_task_or_stem_edited_with_its_binding_still_fails_the_check_itself(
    copy_of_items: Path,
) -> None:
    """The stem and the binding agree after the edit, so the validator's own check passes and only
    the check's expected bindings can refuse it."""
    path = copy_of_items / "sat-1-m2-lower-q11.yaml"
    edit(path, "for 4 muffins and 3 scones", "for 4 large muffins and 3 scones")
    edit(path, "<<t1>> dollars for <<m1>> muffins", "<<t1>> dollars for <<m1>> large muffins")
    with pytest.raises(machine.CheckFailure, match="the bindings differ from the ones"):
        machine.check_l11()


def test_a_final_question_edited_with_its_task_still_fails_the_check_itself(
    copy_of_items: Path,
) -> None:
    path = copy_of_items / "sat-1-m2-lower-q11.yaml"
    edit(path, "the price, in dollars, of one muffin?", "the price, in dollars, of one big muffin?")
    edit(
        path,
        "task: What is the price, in dollars, of one muffin?",
        "task: What is the price, in dollars, of one big muffin?",
    )
    with pytest.raises(machine.CheckFailure, match="the task is"):
        machine.check_l11()


def test_q01_names_the_line_and_the_quadratic_by_their_own_values(copy_of_items: Path) -> None:
    """The two options are swapped, or the square becomes a cube, with their notes unchanged."""
    path = copy_of_items / "sat-1-m2-lower-q01.yaml"
    text = path.read_text(encoding="utf-8")
    line, square = r"\(f(x) = 3x + 3\)", r"\(f(x) = 3x^2 + 3\)"
    assert line in text and square in text
    swapped = text.replace(line, "TEMP").replace(square, line).replace("TEMP", square)
    path.write_text(swapped, encoding="utf-8")
    with pytest.raises(machine.CheckFailure, match="linear-through-first-two-points"):
        machine.check_l01()
    path.write_text(text.replace(square, r"\(f(x) = 3x^3 + 3\)"), encoding="utf-8")
    with pytest.raises(machine.CheckFailure, match="power-function-for-exponential"):
        machine.check_l01()


@pytest.mark.parametrize(
    ("slot", "old", "new"),
    [
        ("q15", r"A: \(x < -1\)", r"A: \(k < -1\)"),
        ("q21", r"A: \(k > 3\)", r"A: \(x > 3\)"),
    ],
)
def test_an_inequality_in_the_other_variable_is_refused(
    copy_of_items: Path, slot: str, old: str, new: str
) -> None:
    item = f"sat-1-m2-lower-{slot}"
    edit(copy_of_items / f"{item}.yaml", old, new)
    with pytest.raises(machine.CheckFailure, match="is not an inequality in"):
        machine.CHECKS[item]()


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("By random assignment, ", "By personal preference, "),
        ("reported lower fatigue", "reported higher fatigue"),
        (
            "lowered reported fatigue, on average, compared",
            "raised reported fatigue, on average, compared",
        ),
        ("compared with usual insoles", "compared with the same insoles"),
    ],
)
def test_a_reversed_design_result_or_conclusion_in_q19_fails(
    copy_of_items: Path, old: str, new: str
) -> None:
    edit(copy_of_items / "sat-1-m2-lower-q19.yaml", old, new)
    with pytest.raises(machine.CheckFailure):
        machine.check_l19()


# Each edit is made to the stem or to one option. Both routes must refuse it, each for its own
# reason: the derivation cannot read or match the claim, the elimination finds no single option
# left without a flaw.
Q19_MUTATIONS = {
    # the group that reported the difference is reversed
    "the winning group is reversed": (
        "the volunteers who wore the new design reported lower fatigue",
        "the volunteers who wore their usual insoles reported lower fatigue",
        "result is not|not about the volunteers who wore the new design",
    ),
    # the reported outcome is reversed
    "the reported outcome is reversed": (
        "reported lower fatigue",
        "reported higher fatigue",
        "the keyed option is",
    ),
    # the evidence against chance is negated
    "the chance comparison is negated": (
        "the difference was greater than would be expected by chance alone",
        "the difference was no greater than would be expected by chance alone",
        "result is not|does not say that the difference is beyond chance",
    ),
    # a distractor is replaced by a statement the evidence supports
    "a distractor is supported by the evidence": (
        "Membership in the running club, not the insole design, lowered the volunteers' reported "
        "fatigue.",
        "Membership in the running club was shared by both groups, so it cannot explain the "
        "difference in reported fatigue.",
        "cannot read the claim|the keyed option is",
    ),
    # the overgeneralization is negated
    "the overgeneralization is negated": (
        "The new insole design lowers reported fatigue, on average, for all runners everywhere.",
        "The new insole design does not necessarily lower reported fatigue for all runners "
        "everywhere.",
        "cannot read the claim|the keyed option is",
    ),
    # the claim of no effect is negated
    "the claim of no effect is negated": (
        "The new insole design has no effect on reported fatigue, because",
        "The new insole design has an effect on reported fatigue, even though",
        "cannot read the claim|the keyed option is",
    ),
    # the supported conclusion itself is reversed
    "the keyed conclusion is reversed": (
        "the new insole design lowered reported fatigue",
        "the new insole design raised reported fatigue",
        "the keyed option is",
    ),
}


@pytest.mark.parametrize("name", sorted(Q19_MUTATIONS))
@pytest.mark.parametrize("route", ["derived", "eliminated"])
def test_each_route_of_q19_refuses_each_mutation_for_its_own_reason(
    copy_of_items: Path, name: str, route: str
) -> None:
    old, new, reasons = Q19_MUTATIONS[name]
    edit(copy_of_items / "sat-1-m2-lower-q19.yaml", old, new)
    item = machine.load("sat-1-m2-lower-q19")
    check = machine.l19_derived if route == "derived" else machine.l19_eliminated
    try:
        found = check(item)
    except machine.CheckFailure as error:
        assert any(r in str(error) for r in reasons.split("|")), str(error)
        return
    # a route that finds no fault must at least leave the key in doubt
    letters = found if route == "derived" else found[0]
    assert letters != [item["key"]], f"{route} accepted {name!r}"
    with pytest.raises(machine.CheckFailure, match=reasons):
        machine.keyed(item, letters)


def test_the_unmutated_q19_passes_both_routes() -> None:
    item = machine.load("sat-1-m2-lower-q19")
    assert machine.l19_derived(item) == ["B"]
    assert machine.l19_eliminated(item)[0] == ["B"]


def test_the_scale_of_q22_is_found_twice_and_the_two_must_agree(
    copy_of_items: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A check that took its scale from one solved value for both routes would still pass when
    that value is wrong; here the first route is forced to a = 4 while the point gives a = 3."""
    machine.check_l22()
    monkeypatch.setattr(machine, "scale_from_point", lambda *args: machine.Fraction(4))
    with pytest.raises(machine.CheckFailure, match="by search but"):
        machine.check_l22()
