"""The machine checks of module m2-upper of sat-1: the student-produced responses, and that every
check fails when an input, a key, a figure, a statement or a calculator readout is changed.

`tests/sat_machine_sat1.py` holds the checks (two methods per item); the ledger agreement and the
shared derivation tests are in `tests/test_sat_machine_sat1.py`."""

from __future__ import annotations

import re
import shutil
from pathlib import Path

import pytest
import sat_machine_lib as lib
import sat_machine_sat1 as machine
from apcy import sat_figures
from apcy.yamlio import load_yaml


@pytest.fixture(scope="module")
def recomputed() -> dict[str, dict]:
    return machine.records()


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


U = machine.U
STRUCTURAL = {U.format(1), U.format(6), U.format(19)}
SPR_M2_UPPER = {
    U.format(4): [".45"],
    U.format(6): ["6"],
    U.format(7): ["2.5"],
    U.format(11): ["7.2"],
    U.format(18): ["2.666", "2.667", "8/3"],
}


def upper_slots() -> list[dict]:
    module = next(m for m in load_yaml(machine.BLUEPRINT)["modules"] if m["id"] == "m2-upper")
    return module["slots"]


def test_m2_upper_has_a_record_a_check_and_a_figure_for_every_slot(
    recomputed: dict[str, dict],
) -> None:
    """The inventory is read from the blueprint, the record files and the figure files, so a missing
    record, a missing check or a missing graphic fails here and not only in `sat items check`."""
    slots = upper_slots()
    assert len(slots) == 22
    on_disk = sorted(p.stem for p in machine.ITEMS.glob("sat-1-m2-upper-q*.yaml"))
    assert on_disk == sorted(s["id"] for s in slots)
    assert sorted(n for n in machine.U_CHECKS) == sorted(s["id"] for s in slots)
    assert set(machine.U_CHECKS) <= set(recomputed)
    figures = machine.ITEMS / "figures"
    for slot in slots:
        record = load_yaml(machine.ITEMS / f"{slot['id']}.yaml")
        graphic = slot["stimulus"]["graphic"]
        spec = figures / f"{slot['id']}.fig.yaml"
        svg = figures / f"{slot['id']}.svg"
        assert (graphic in ("coordinate-graph", "figure")) == spec.is_file() == svg.is_file(), slot
        assert (graphic in ("coordinate-graph", "figure")) == ("figure" in record), slot["id"]
        assert record["slot"]["module"] == "m2-upper"
        assert record["slot"]["format"] == slot["format"]
        assert record["slot"]["difficulty"] == slot["difficulty"]
    assert sum(1 for s in slots if s["stimulus"]["graphic"] == "figure") == 2  # the geometry slots
    assert sorted(n for n in SPR_M2_UPPER) == sorted(s["id"] for s in slots if s["format"] == "spr")


def test_m2_upper_spr_keys_are_exact_and_accepted_forms_are_derived_twice() -> None:
    for name, forms in SPR_M2_UPPER.items():
        key = machine.load(name)["key"]
        assert len(key) == 1
        value = lib.parse(key[0])
        assert value is not None
        assert lib.accepted_spellings(value) == lib.accepted_spellings(value, lib.values_by_places)
        assert {lib.parse(f) for f in lib.forms_of(value)} >= {lib.parse(f) for f in forms}, name
        assert sorted(lib.forms_of(value)) == sorted(forms), name


def test_m2_upper_spr_wrong_values_are_refused_and_equivalent_spellings_accepted() -> None:
    nine_twentieths = lib.parse("9/20")
    cut = lib.values_by_digit_cut(nine_twentieths)
    for spelling in ("9/20", ".45", "0.45", "18/40"):
        assert lib.accepts(spelling, nine_twentieths, cut), spelling
    for spelling in ("27/200", "27/58", "29/100", ".46", ".44"):
        assert not lib.accepts(spelling, nine_twentieths, cut), spelling
    current = lib.parse("52/3")
    cut = lib.values_by_digit_cut(current)
    assert lib.accepts("17.33", current, cut) and not lib.accepts("17.34", current, cut)
    fraction = lib.parse("44/3")
    cut = lib.values_by_digit_cut(fraction)
    assert lib.accepts("44/3", fraction, cut) and lib.accepts("14.67", fraction, cut)
    assert lib.accepts("14.66", fraction, cut) and not lib.accepts("14.6", fraction, cut)
    assert not lib.accepts("14.7", fraction, cut) and not lib.accepts("32/3", fraction, cut)
    eight_thirds = lib.parse("8/3")
    cut = lib.values_by_digit_cut(eight_thirds)
    for spelling in ("8/3", "2.666", "2.667", "16/6"):
        assert lib.accepts(spelling, eight_thirds, cut), spelling
    for spelling in ("2.67", "2.66", "5/2", "-4/3", "16/3", "62/15"):
        assert not lib.accepts(spelling, eight_thirds, cut), spelling


def test_the_m2_upper_key_sequence_has_balance_and_no_run() -> None:
    keys = [
        load_yaml(machine.ITEMS / f"{s['id']}.yaml")["key"]
        for s in upper_slots()
        if s["format"] == "choice-4"
    ]
    assert len(keys) == 17
    counts = {letter: keys.count(letter) for letter in "ABCD"}
    assert all(2 <= n <= 7 for n in counts.values()), counts
    runs = [keys[i : i + 4] for i in range(len(keys) - 3)]
    assert all(len(set(run)) > 1 for run in runs), "no run of four"


M2_UPPER_PARAMS = [
    (1, "h: 2", "h: 3"),
    (2, "den: 4", "den: 5"),
    (3, "width: 10", "width: 11"),
    (4, "n02: 27", "n02: 28"),
    (5, "b: 30", "b: 31"),
    (6, "rate: 3", "rate: 4"),
    (7, "b: 11", "b: 8"),
    (8, "a_sum: 4", "a_sum: 3"),
    (9, "side_sum: 16", "side_sum: 17"),
    (10, "c: 3", "c: 4"),
    (11, "difference: 2.4", "difference: 2.5"),
    (12, "lo: '24.6'", "lo: '24.8'"),
    (13, "out: 50", "out: 51"),
    (14, "bd: 8", "bd: 9"),
    (15, "add: 4", "add: 5"),
    (16, "c: 5", "c: 6"),
    (17, "r: 5", "r: 6"),
    (18, "root_power: 5", "root_power: 4"),
    (19, "users: 24", "users: 25"),
    (20, "line_c: 26", "line_c: 27"),
    (21, "c: 14", "c: 15"),
    (22, "y2: 2", "y2: 3"),
]


@pytest.mark.parametrize(("number", "old", "new"), M2_UPPER_PARAMS)
def test_a_changed_m2_upper_param_fails_its_check(
    copy_of_items: Path, number: int, old: str, new: str
) -> None:
    name = U.format(number)
    edit(copy_of_items / f"{name}.yaml", old, new)
    with pytest.raises(machine.CheckFailure):
        machine.CHECKS[name]()


@pytest.mark.parametrize("number", range(1, 23))
def test_a_changed_m2_upper_key_fails_its_check(copy_of_items: Path, number: int) -> None:
    name = U.format(number)
    path = copy_of_items / f"{name}.yaml"
    text = path.read_text(encoding="utf-8")
    if re.search(r"^key: [A-D]$", text, re.M):
        letters = "ABCD"
        now = re.search(r"^key: ([A-D])$", text, re.M).group(1)  # type: ignore[union-attr]
        other = letters[(letters.index(now) + 1) % 4]
        text = text.replace(f"\nkey: {now}\n", f"\nkey: {other}\n", 1)
    else:
        text = re.sub(
            r"^key:\n- ('?)([^'\n]+)\1$",
            lambda m: f"key:\n- {m.group(1)}{m.group(2)}1{m.group(1)}",
            text,
            count=1,
            flags=re.M,
        )
    path.write_text(text, encoding="utf-8")
    with pytest.raises(machine.CheckFailure):
        machine.CHECKS[name]()


@pytest.mark.parametrize(
    ("number", "old", "new"),
    [
        (3, "reads: '140'", "reads: '141'"),
        (3, "expr: 10*8+10*12/2", "expr: 10*8+10*13/2"),
        (3, "op: evaluate", "op: plot"),
        (7, "lowest point at (5.5, 0)", "lowest point at (3.4, 0)"),
        (7, "lowest point at (5.5, 0)", "highest point at (5.5, 0)"),
        (7, "What is the horizontal distance between", "What is the vertical distance between"),
        (7, "two points, (3, 5)", "two points, (3, 6)"),
        (7, "two points, (3, 5) and (13, 15)", "two points, (5, 3) and (15, 13)"),
        (7, "the line crosses the V", "the line is tangent to the V"),
        (7, "y from -2 to 18", "y from -2 to 10"),
        (7, "and (13, 15)", "and (13, 14)"),
        (7, "expr: x+2", "expr: x+3"),
        (7, "a V-shaped curve with", "a V-shaped curve that the line meets at two points, with"),
        (12, "reads: '1.4'", "reads: '1.5'"),
        (12, "expr: (27.4-24.6)/2", "expr: (27.4-24.4)/2"),
        (16, "x about -0.742", "x about -0.724"),
        (16, "and 6.742;", "and 6.724;"),
        (16, "y from -2 to 12", "y from -2 to 8"),
        (16, "their product is about -25", "their sum is about -25"),
        (16, "their product is about -25", "their product is exactly -25"),
        (16, "their product is about -25", "their product is about 25"),
        (16, "a peak at (3, 9)", "a minimum at (3, 9)"),
        (16, "has a peak at (3, 9)", "has a peak at (3, 8)"),
        (16, "touches y = 0 at x = 0", "touches y = 5 at x = 0"),
        (16, "x = 0 and x = 6", "x = 0 and x = 5"),
        (16, "the line y = 5 crosses", "the line x = 5 crosses"),
        (16, "the line y = 5 crosses", "the line y = 6 crosses"),
        (16, "crosses the curve at four points", "crosses the curve at three points"),
        (16, "in the same window", "in a smaller window"),
    ],
)
def test_the_m2_upper_calculator_paths_are_checked_for_what_they_read(
    copy_of_items: Path, number: int, old: str, new: str
) -> None:
    name = U.format(number)
    edit(copy_of_items / f"{name}.yaml", old, new)
    with pytest.raises(machine.CheckFailure):
        machine.CHECKS[name]()


@pytest.mark.parametrize(
    ("number", "first", "second"),
    [(7, "abs(2*x-11)", "x+2"), (16, "abs(x^2-6*x)", "'5'")],
)
def test_two_m2_upper_plots_swapped_fail(
    copy_of_items: Path, number: int, first: str, second: str
) -> None:
    name = U.format(number)
    path = copy_of_items / f"{name}.yaml"
    text = path.read_text(encoding="utf-8")
    assert f"expr: {first}\n" in text and f"expr: {second}\n" in text
    swapped = text.replace(f"expr: {first}\n", "expr: @@\n").replace(
        f"expr: {second}\n", f"expr: {first}\n"
    )
    path.write_text(swapped.replace("expr: @@\n", f"expr: {second}\n"), encoding="utf-8")
    with pytest.raises(machine.CheckFailure):
        machine.CHECKS[name]()


@pytest.mark.parametrize(
    ("number", "old", "new"),
    [
        (1, "(x-2)^2-9", "(x-2)^2-8"),
        (3, 'label: "13"', 'label: "14"'),
        (3, "x: 5, y: 20", "x: 5, y: 21"),
        (3, "x: 10, y: 8", "x: 10, y: 9"),
        (3, 'label: "12"', 'label: "11"'),
        (6, "y: 15, mark", "y: 16, mark"),
        (6, "6+3*x", "6+4*x"),
        (6, "x: 5, y: 21", "x: 6, y: 21"),
        (14, 'label: "8"', 'label: "9"'),
        (14, "x: 8, y: 0", "x: 9, y: 0"),
        (14, "x: 0, y: 15", "x: 0, y: 16"),
    ],
)
def test_an_m2_upper_figure_changed_without_its_params_or_its_drawing_fails(
    copy_of_items: Path, number: int, old: str, new: str
) -> None:
    name = U.format(number)
    path = copy_of_items / "figures" / f"{name}.fig.yaml"
    text = path.read_text(encoding="utf-8")
    assert old in text, (name, old)
    path.write_text(text.replace(old, new, 1), encoding="utf-8")
    with pytest.raises((machine.CheckFailure, sat_figures.FigureError)):
        machine.CHECKS[name]()


def test_a_drawn_m2_upper_curve_is_read_from_its_pixels(
    copy_of_items: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The graph-reading checks take a second reading from the drawn polyline. A curve drawn one
    unit too high, which the generic figure validator is made to accept here so that the test
    reaches the item's own readback, fails at the gap the drawing shows between its crossings."""
    path = copy_of_items / "figures" / "sat-1-m2-upper-q01.svg"
    svg = path.read_text(encoding="utf-8")
    points = machine.drawn_curve(svg, "g")
    crossings = machine.crossings_of(points)
    assert crossings[1] - crossings[0] == pytest.approx(6.0, abs=0.05)

    def raised(match: re.Match[str]) -> str:
        pairs = [pair.split(",") for pair in match.group(1).split()]
        return 'points="' + " ".join(f"{x},{float(y) - 26:.2f}" for x, y in pairs) + '"'

    drawn = re.search(r'<polyline[^>]*data-curve="g"[^>]*>', svg)
    assert drawn is not None
    moved = re.sub(r'points="([^"]*)"', raised, drawn.group(0))
    path.write_text(svg.replace(drawn.group(0), moved, 1), encoding="utf-8")
    monkeypatch.setattr(sat_figures, "check_svg", lambda spec, svg: [])
    with pytest.raises(machine.CheckFailure, match="the drawing reads"):
        machine.check_u01()


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("from above to below at x = −1", "from above to below at x = −2"),
        ("from below to above at x = 5", "from below to above at x = 6"),
        ("crosses the x-axis from below to above at x = 5.", "crosses the y-axis at y = 5."),
    ],
)
def test_the_q01_text_alternative_alone_is_enough_to_answer(
    copy_of_items: Path, old: str, new: str
) -> None:
    """A student who cannot see the graph answers from the long description, which names both
    crossings; a description that names other crossings, or one, fails the check."""
    edit(copy_of_items / "sat-1-m2-upper-q01.yaml", old, new)
    with pytest.raises(machine.CheckFailure, match="long description"):
        machine.check_u01()


def test_an_m2_upper_geometry_check_reads_the_drawn_coordinates(copy_of_items: Path) -> None:
    spec_path = copy_of_items / "figures" / "sat-1-m2-upper-q03.fig.yaml"
    edit(spec_path, "x: 10, y: 0, label: B", "x: 12, y: 0, label: B")
    with pytest.raises(sat_figures.FigureError):
        sat_figures.render(sat_figures.load_spec(spec_path))
    with pytest.raises(machine.CheckFailure):
        machine.check_u03()


def test_the_m2_upper_geometry_figures_label_every_arm_and_keep_their_labels_apart() -> None:
    for number in (3, 14):
        name = U.format(number)
        spec = sat_figures.load_spec(machine.ITEMS / "figures" / f"{name}.fig.yaml")
        assert spec["kind"] == "geometry" and spec.get("to_scale", True)
        corners = machine.corners_of(spec)
        arms = [(corners[s["from"]], corners[s["to"]]) for s in spec["segments"]] + [
            (corners[s["to"]], corners[s["from"]]) for s in spec["segments"]
        ]

        def drawn_along(vertex: str, end: str) -> bool:
            """A drawn segment leaves `vertex` in the direction of `end` (a collinear point may
            stand for the arm, as D does for the arm BC of the angle at B)."""
            (vx, vy), (ex, ey) = corners[vertex], corners[end]
            return any(
                (sx, sy) == (vx, vy)
                and (tx - vx) * (ey - vy) == (ty - vy) * (ex - vx)
                and (tx - vx) * (ex - vx) + (ty - vy) * (ey - vy) > 0
                for (sx, sy), (tx, ty) in arms
            )

        for angle in spec.get("angles", []):  # every angle arm is drawn
            assert drawn_along(angle["at"], angle["from"]) and drawn_along(angle["at"], angle["to"])
        svg = (machine.ITEMS / "figures" / f"{name}.svg").read_text(encoding="utf-8")
        assert sat_figures.check_svg(spec, svg) == []
        assert sat_figures.safety_problems(svg) == []


def test_the_m2_upper_figure_text_never_gives_the_key() -> None:
    """The alt text and the long description say what the figure shows, never the answer."""
    for number, forbidden in (
        (1, ("distance",)),
        (3, ("140",)),
        (6, ("(0, 6)", "intercept", "fee")),
        (14, ("36/85",)),
    ):
        record = machine.load(U.format(number))
        text = record["figure"]["alt"] + " " + record["figure"]["long_description"]
        for value in forbidden:
            assert value not in text.replace("−", "-"), (number, value)


def test_the_m2_upper_survey_item_is_read_by_the_design_it_describes(copy_of_items: Path) -> None:
    """A design that also assigned the teachers at random would license a claim about cause, and a
    result that was not beyond chance would license no claim; the check refuses each, with every
    binding still satisfied."""
    assigned = copy_of_items / "sat-1-m2-upper-q19.yaml"
    edit(
        assigned,
        "The teachers who used the app had a lower",
        "The district also randomly assigned the teachers to use the app or not. The teachers "
        "who used the app had a lower",
    )
    with pytest.raises(machine.CheckFailure, match="random selection only"):
        machine.check_u19()


def test_the_m2_upper_survey_item_refuses_a_result_that_is_not_beyond_chance(
    copy_of_items: Path,
) -> None:
    edit(
        copy_of_items / "sat-1-m2-upper-q19.yaml",
        "sampling variability in the difference would typically explain",
        "sampling variability in the difference would not typically explain",
    )
    with pytest.raises(machine.CheckFailure, match="has no sentence"):
        machine.check_u19()


def test_the_pattern_of_the_options_must_not_name_the_key_at_q10() -> None:
    """Each wrong option of the old set differed from the key in one feature, so the key alone
    agreed most with the others; the new set is built so that it does not."""
    old = {"A": (27, 5, 1), "B": (3, 5, 1), "C": (3, 7, 1), "D": (3, 5, 5)}
    assert machine.key_alone_agrees_most(old, "B")
    current = {
        letter: machine.monomial(text)
        for letter, text in machine.load(U.format(10))["options"].items()
    }
    assert not machine.key_alone_agrees_most(current, "B")


@pytest.mark.parametrize(
    ("number", "old", "new"),
    [
        (
            15,
            r"If \(x = 5\) is a solution to the inequality and \(x = 3\) is not a solution",
            r"If \(x = 3\) is a solution to the inequality and \(x = 5\) is not a solution",
        ),
        (15, r"\(3x - k > 2(x + 4)\)", r"\(3x - k < 2(x + 4)\)"),
        (15, r"the value of \(k\)?", r"the value of \(x\)?"),
        (17, "If the equation has infinitely many solutions", "If the equation has no solution"),
        (17, r"(b + 23)x + b", r"(b + 22)x + b"),
        (21, r"x + 2y \le 14", r"x + 2y \ge 14"),
        (21, "greatest possible value", "least possible value"),
        (13, r"\(g(f(a)) = 50\)", r"\(f(g(a)) = 50\)"),
        (20, "intersects the circle at two points", "touches the circle at one point"),
        (22, "are positive constants", "are constants"),
        (
            9,
            r"correspond to \(D\), \(E\) and \(F\)",
            r"correspond to \(E\), \(D\) and \(F\)",
        ),
        (
            7,
            r"horizontal distance between \(M\) and \(V\)",
            r"vertical distance between \(M\) and \(V\)",
        ),
        (8, r"a+b=4", r"a+b=3"),
        (5, "reach the water", "reach its greatest height"),
        (16, r"\lvert x^2 - 6x \rvert = 5", r"x^2 - 6x = 5"),
        (18, r"\sqrt[4]{x^k}", r"\sqrt[4]{x^{-k}}"),
        (18, r"\sqrt[3]{x^{3k-6}}", r"\sqrt[3]{x^{3k-5}}"),
        (18, "is equivalent to", "is greater than"),
        (8, r"a-b=14", r"a-b=15"),
        (8, r"crosses the \(x\)-axis", r"crosses the \(y\)-axis"),
        (9, "4 units longer", "4 units shorter"),
        (10, "(x^3/y)", "(x^2/y)"),
        (3, r"Quadrilateral \(ABCE\) is a rectangle", r"Quadrilateral \(ABCD\) is a rectangle"),
        (3, r"midpoint of \(EC\)", r"midpoint of \(DC\)"),
        (6, "a fixed amount for each hour", "a fixed amount for each day"),
        (6, "a one-time fee plus", "a one-time discount plus"),
        (
            6,
            r"of renting a kayak for \(x\) hours",
            r"of renting a kayak for \(y\) hours",
        ),
        (6, "What is the one-time fee, in dollars?", "What is the cost of one hour, in dollars?"),
        (3, "The lengths are given in inches.", "The lengths are given in feet."),
        (3, r"pentagon \(ABCDE\)", r"pentagon \(ABCED\)"),
        (14, r"right angle at \(B\)", r"right angle at \(D\)"),
        (22, r"a \cdot b^x", "a + b^x"),
        (12, "all taken from one field", "not all taken from one field"),
        (12, "wing length of each moth in a random", "wing length of each male moth in a random"),
        (12, "of the first sample mean", "of the population mean"),
        (
            12,
            "all moths in the field is plausibly within 2.8",
            "all moths in the field is plausibly within 1.4",
        ),
        (
            12,
            "all moths in the field is plausibly within 1.4",
            "all moths in the barn is plausibly within 1.4",
        ),
        (
            12,
            "is plausibly within 1.4 millimeters of the sample",
            "is unlikely to be within 1.4 millimeters of the sample",
        ),
        (
            12,
            "each moth in the field is plausibly within 2.8",
            "each moth in the field is plausibly within 1.4",
        ),
        (
            12,
            "mean wing length of all moths in the field was",
            "mean wing length of all moths in the barn was",
        ),
        (12, "The 95% confidence interval", "A 95% confidence interval"),
        (19, "A school district randomly selected", "A school randomly selected"),
        (
            19,
            "The teachers who used the app had a lower mean weekly planning time than the teachers "
            "who did not",
            "The teachers who did not use the app had a lower mean weekly planning time than the "
            "teachers who did,",
        ),
        (
            19,
            "The teachers who used the app had a lower mean weekly planning time",
            "The teachers who did not use the app had a lower mean weekly planning time",
        ),
        (
            19,
            "sampling variability in the difference would typically explain",
            "sampling variability in the difference would not typically explain",
        ),
        (
            19,
            "sampling variability in the difference would typically explain",
            "sampling variability in the difference would easily explain",
        ),
        (
            19,
            "the survey says nothing about the other teachers in the district",
            "the survey suggests the same pattern for other teachers in the district",
        ),
        (
            19,
            "had a lower mean weekly planning time than the teachers who did not",
            "had a higher mean weekly planning time than the teachers who did not",
        ),
        (
            19,
            "Teachers in the district who use the app probably have a lower",
            "Teachers in the district who use the app probably have a higher",
        ),
        (
            19,
            "but the survey does not show that the app is the reason",
            "but the survey shows that the app is the reason",
        ),
    ],
)
def test_a_changed_m2_upper_statement_fails_its_check(
    copy_of_items: Path, number: int, old: str, new: str
) -> None:
    """The item itself changes (a reversed claim, a reversed inequality, the wrong variable or
    function, a dropped condition), not only a binding, and the check refuses it."""
    name = U.format(number)
    edit(copy_of_items / f"{name}.yaml", old, new)
    with pytest.raises(machine.CheckFailure):
        machine.CHECKS[name]()


def test_the_m2_upper_record_kinds_are_structural_for_two_graphs_and_the_study(
    recomputed: dict[str, dict],
) -> None:
    for name in machine.U_CHECKS:
        found = recomputed[name]
        assert found["kind"] == ("structural" if name in STRUCTURAL else "exact"), name
        assert len(set(found["methods"])) == 2, name
        assert all(len(m) <= 60 for m in found["methods"]), name
        assert found["distractors"] == "reproduced" and found["result"] == "pass", name
        forms = SPR_M2_UPPER.get(name, [])
        assert found["accepted_forms"] == forms, name


def test_every_m2_upper_check_fails_when_a_key_alone_is_wrong_in_every_position(
    copy_of_items: Path,
) -> None:
    """Every letter that is not the key fails the check of a choice item."""
    for slot in upper_slots():
        if slot["format"] != "choice-4":
            continue
        path = copy_of_items / f"{slot['id']}.yaml"
        original = path.read_text(encoding="utf-8")
        key = re.search(r"^key: ([A-D])$", original, re.M).group(1)  # type: ignore[union-attr]
        for letter in "ABCD":
            if letter == key:
                continue
            path.write_text(original.replace(f"\nkey: {key}\n", f"\nkey: {letter}\n", 1), "utf-8")
            with pytest.raises(machine.CheckFailure):
                machine.CHECKS[slot["id"]]()
        path.write_text(original, encoding="utf-8")


UPPER_FIGURES = [
    machine.ITEMS / "figures" / f"{machine.U.format(n)}.fig.yaml" for n in (1, 3, 6, 14)
]


@pytest.mark.parametrize("path", UPPER_FIGURES, ids=lambda p: p.name)
def test_the_committed_m2_upper_figures_are_fresh_and_read_back(path: Path) -> None:
    svg = path.with_name(path.name.replace(".fig.yaml", ".svg"))
    assert sat_figures.check_files(path, svg) == []
    assert sorted(p.name for p in path.parent.glob("sat-1-m2-upper-*.fig.yaml")) == sorted(
        p.name for p in UPPER_FIGURES
    )  # no figure without a slot, no slot's figure missing
