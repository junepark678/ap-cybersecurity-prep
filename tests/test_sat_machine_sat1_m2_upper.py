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
    U.format(6): ["13.5"],
    U.format(7): ["14.66", "14.67", "44/3"],
    U.format(11): ["7.2"],
    U.format(18): [".1666", ".1667", "0.166", "0.167", "1/6"],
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
    fraction = lib.parse("44/3")
    cut = lib.values_by_digit_cut(fraction)
    assert lib.accepts("44/3", fraction, cut) and lib.accepts("14.67", fraction, cut)
    assert lib.accepts("14.66", fraction, cut) and not lib.accepts("14.6", fraction, cut)
    assert not lib.accepts("14.7", fraction, cut) and not lib.accepts("32/3", fraction, cut)
    sixth = lib.parse("1/6")
    cut = lib.values_by_digit_cut(sixth)
    assert lib.accepts(".1666", sixth, cut) and lib.accepts(".1667", sixth, cut)
    assert lib.accepts("0.167", sixth, cut) and not lib.accepts(".167", sixth, cut)
    assert not lib.accepts("-1/6", sixth, cut) and not lib.accepts("13/6", sixth, cut)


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
    (3, "bottom: 20", "bottom: 21"),
    (4, "n02: 27", "n02: 28"),
    (5, "b: 30", "b: 31"),
    (6, "rate: 2", "rate: 3"),
    (7, "b: 7", "b: 8"),
    (8, "xi: 8", "xi: 9"),
    (9, "de: 10", "de: 11"),
    (10, "c: 3", "c: 4"),
    (11, "total: 12", "total: 13"),
    (12, "margin: '1.6'", "margin: '1.7'"),
    (13, "out: 50", "out: 51"),
    (14, "bd: 8", "bd: 9"),
    (15, "add: 4", "add: 5"),
    (16, "c: 5", "c: 6"),
    (17, "r: 5", "r: 6"),
    (18, "power: 5", "power: 4"),
    (19, "half: 20", "half: 21"),
    (20, "line: 3", "line: 4"),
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
        (3, "reads: '186'", "reads: '185'"),
        (3, "expr: (20+11)/2*12", "expr: (20+11)/2*13"),
        (3, "op: evaluate", "op: plot"),
        (7, "lowest point at (3.5, 0)", "lowest point at (3.4, 0)"),
        (7, "two points, (1.667, 3.667)", "two points, (1.667, 3.766)"),
        (7, "two points, (1.667, 3.667) and (9, 11)", "two points, (3.667, 1.667) and (11, 9)"),
        (7, "y from -2 to 14", "y from -2 to 10"),
        (7, "and (9, 11)", "and (9, 12)"),
        (7, "expr: x+2", "expr: x+3"),
        (7, "a V-shaped curve with", "a V-shaped curve that the line meets at two points, with"),
        (12, "reads: '40.2'", "reads: '40.3'"),
        (12, "reads: '43.4'", "reads: '43.5'"),
        (12, "expr: 41.8-1.6", "expr: 41.8-1.7"),
        (16, "x about -0.742", "x about -0.724"),
        (16, "and 6.742;", "and 6.724;"),
        (16, "y from -2 to 12", "y from -2 to 8"),
        (16, "their product is -25", "their sum is -25"),
        (16, "product is -25", "product is 25"),
        (16, "peak at (3, 9)", "peak at (3, 8)"),
        (16, "x = 0 and x = 6", "x = 0 and x = 5"),
        (16, "crosses the curve at four points", "crosses the curve at three points"),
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
    [(7, "abs(2*x-7)", "x+2"), (16, "abs(x^2-6*x)", "'5'")],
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
        (3, 'label: "15"', 'label: "16"'),
        (3, "x: 11, y: 12", "x: 12, y: 12"),
        (6, "y: 26, mark", "y: 27, mark"),
        (6, "30-2*x", "30-3*x"),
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


def test_a_drawn_m2_upper_curve_is_read_from_its_pixels(copy_of_items: Path) -> None:
    """The graph-reading checks take a second reading from the drawn polyline, so a drawing whose
    curve moved fails even when the spec, the params and the key all agree."""
    path = copy_of_items / "figures" / "sat-1-m2-upper-q01.svg"
    svg = path.read_text(encoding="utf-8")
    assert machine.read_at(machine.drawn_curve(svg, "g"), 4.0) == pytest.approx(-5.0, abs=0.05)
    path.write_text(svg.replace('data-ymax="8"', 'data-ymax="9"', 1), encoding="utf-8")
    with pytest.raises(machine.CheckFailure):
        machine.check_u01()


def test_an_m2_upper_geometry_check_reads_the_drawn_coordinates(copy_of_items: Path) -> None:
    spec_path = copy_of_items / "figures" / "sat-1-m2-upper-q03.fig.yaml"
    edit(spec_path, "x: 20, y: 0, label: B", "x: 22, y: 0, label: B")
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
    for number, forbidden in ((1, ("-5",)), (3, ("186",)), (6, ("13.5", "27/2")), (14, ("36/85",))):
        record = machine.load(U.format(number))
        text = record["figure"]["alt"] + " " + record["figure"]["long_description"]
        for value in forbidden:
            assert value not in text.replace("−", "-"), (number, value)


def test_the_m2_upper_study_item_is_read_by_the_design_it_describes(copy_of_items: Path) -> None:
    """A design with a random sample would license another conclusion, so the check refuses it."""
    path = copy_of_items / "sat-1-m2-upper-q19.yaml"
    edit(path, "asked 40 teachers to volunteer", "randomly selected 40 teachers")
    with pytest.raises(machine.CheckFailure):
        machine.check_u19()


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
        (7, r"sum of the \(y\)-coordinates", r"sum of the \(x\)-coordinates"),
        (8, r"\(x = 8\)", r"\(x = -8\)"),
        (5, "reach the water", "reach its greatest height"),
        (16, r"\lvert x^2 - 6x \rvert = 5", r"x^2 - 6x = 5"),
        (19, "randomly assigned 20 of the volunteers", "randomly selected 20 of the volunteers"),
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
