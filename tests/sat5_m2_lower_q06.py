"""Independent exact checks for SAT-5 module 2 lower questions 6–10."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
import sat_form_checks as checks
from apcy import sat_figures

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "items/sat/sat-5"


def q06(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m2-lower-q06") if item is None else item
    perrow, extra, total = checks.inputs(
        item,
        "perrow",
        "extra",
        "total",
        task="how many rows are there?",
        bindings=[
            checks.bound(
                "stem",
                "A community garden has <<total>> beds in all. <<extra>> beds are set aside for "
                "seedlings. If the remaining beds are arranged in rows of <<perrow>> beds each, "
                "how many rows are there?",
            )
        ],
    )
    checks.need(item["slot"]["calculator_use"] == "none", "calculator policy changed")
    rows = (total - extra) / perrow
    checks.need(rows == 36 and perrow * rows + extra == total, "row equation differs")
    checks.need(total - extra == 108 and 108 / perrow == rows, "inverse-operation check differs")
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == rows])
    wrong = {
        "reports-reserved-beds": Fraction(extra),
        "divides-by-row-size-twice": Fraction(total - extra, perrow * perrow),
        "ignores-seedling-reserve": Fraction(total // perrow),
    }
    checks.need(
        (total - extra) // perrow == rows and total // perrow == 37,
        "complete-row count differs",
    )
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        "(113−5)/3=36; ignoring the reserve gives 37 complete rows",
        ["isolate rows", "check full-bed count"],
    )


def q07(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m2-lower-q07") if item is None else item
    power, slope, intercept = checks.inputs(
        item,
        "quad_power",
        "line_slope",
        "line_intercept",
        task="What is the x-coordinate of the intersection in the first quadrant?",
        bindings=[
            checks.bound(
                "stem",
                "The graphs of \\(y=x^<<quad_power>>\\) and "
                "\\(y=<<line_slope>>x+<<line_intercept>>\\) intersect at two points. "
                "What is the x-coordinate of the intersection in the first quadrant?",
            )
        ],
    )
    checks.need(item["slot"]["calculator_use"] == "graph", "calculator policy changed")
    checks.need(
        item["calculator_path"]
        == [
            {
                "op": "plot",
                "expr": "x^2",
                "reads": "the parabola passes through (−2, 4) and (4, 16)",
            },
            {
                "op": "plot",
                "expr": "2*x+8",
                "reads": "the line and parabola intersect at the observed coordinates "
                "(−2, 4) and (4, 16)",
            },
        ],
        "graph path differs",
    )
    checks.need(power == 2, "quadratic power changed")
    roots = [Fraction(-2), Fraction(4)]
    checks.need(
        (roots[0] ** 2, slope * roots[0] + intercept) == (4, 4)
        and (roots[1] ** 2, slope * roots[1] + intercept) == (16, 16),
        "intersection substitutions differ",
    )
    checks.need((roots[1] + 2) * (roots[1] - 4) == 0, "factored equation differs")
    checks.entry_checks(item, [roots[1]])
    wrong = {
        "selects-negative-intersection": roots[0],
        "reports-positive-point-y": Fraction(16),
        "reports-line-slope": slope,
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        "x²=2x+8 gives x=−2 or 4",
        ["factor the intersection equation", "substitute both points"],
        [roots[1]],
    )


def q08(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m2-lower-q08") if item is None else item
    slope, intercept, target = checks.inputs(
        item,
        "slope",
        "intercept",
        "target_x",
        task="What is the value of f(2)?",
        bindings=[
            checks.bound(
                "stem", "The graph shows a linear function f. What is the value of f(<<target_x>>)?"
            ),
            checks.bound("figure", "<<slope>>*x+<<intercept>>", "curves.f.expr"),
        ],
    )
    spec = checks.load_yaml(BASE / item["figure"]["spec"])
    svg = (BASE / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "SVG disagrees with figure spec")
    checks.need(spec["curves"][0]["expr"] == f"{slope}*x+{intercept}", "graph equation differs")
    checks.need(spec["window"]["x"] == [0, 8], "x-axis leaves room for point label")
    label = next(p["label"] for p in spec["points"] if p["x"] == 2)
    right = 46 + (spec["window"]["x"][1] - spec["window"]["x"][0]) * spec["scale"]
    checks.need(46 + 2 * spec["scale"] + label["dx"] + 42 < right, "(2, 13) label fits in frame")
    points = [(Fraction(p["x"]), Fraction(p["y"])) for p in spec["points"]]
    checks.need(
        points == [(0, 17), (2, 13), (4, 9)] and all(y == slope * x + intercept for x, y in points),
        "source points differ",
    )
    value = slope * target + intercept
    checks.need(
        value == 13 and Fraction(17) + (Fraction(9 - 17, 4)) * target == value,
        "function evaluations differ",
    )
    checks.entry_checks(item, [value])
    wrong = {
        "reads-neighboring-point": Fraction(9),
        "uses-unit-slope": Fraction(15),
        "reports-intercept": Fraction(17),
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    checks.need(
        item["figure"]["long_description"] == sat_figures.describe_long(spec),
        "graph description differs",
    )
    return checks.record(
        "exact",
        "f(x)=−2x+17 gives f(2)=13",
        ["evaluate slope-intercept rule", "read the marked point"],
        [value],
    )


def q09(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m2-lower-q09") if item is None else item
    a, b = checks.inputs(
        item,
        "angle_a",
        "angle_b",
        task="What is x?",
        bindings=[
            checks.bound(
                "stem",
                "A triangle has angle measures <<angle_a>>°, <<angle_b>>°, and x°. What is x?",
            )
        ],
    )
    x = 180 - a - b
    checks.need(x == 57 and a + b + x == 180, "triangle angle sum differs")
    checks.need(
        (180 - (a + b)) == x and (180 - (180 - x)) == x, "supplementary-angle check differs"
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == x])
    wrong = {
        "rounds-both-angles-to-60": Fraction(60),
        "omits-angle-a": Fraction(118),
        "reports-exterior-angle": a + b,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact", "180−61−62=57°", ["triangle angle sum", "supplementary exterior angle"]
    )


def q10(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m2-lower-q10") if item is None else item
    a, b, c, d = checks.inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        task="Which expression is equivalent to",
        bindings=[
            checks.bound(
                "stem", "Which expression is equivalent to \\(<<a>>(<<b>>x+<<c>>)-<<d>>x\\)?"
            )
        ],
    )
    expanded = a * b - d
    constant = a * c
    checks.need((expanded, constant) == (5, 15), "distributed coefficients differ")
    checks.need((a * b - d) * 7 + constant == a * (b * 7 + c) - d * 7, "equivalent forms differ")
    options = item["options"]
    checks.keyed(
        item, [k for k, v in options.items() if v.replace(" ", "") == f"{expanded}x+{constant}"]
    )
    wrong = {
        "treats-variable-term-as-constant": "12x+8",
        "drops-subtracted-variable-term": "12x+15",
        "adds-x-coefficients": "19x+15",
    }
    for dstr in item["distractors"]:
        checks.need(
            options[dstr["option"]].replace(" ", "") == wrong[dstr["error"]],
            f"unreproduced {dstr['error']}",
        )
    return checks.record(
        "exact", "3(4x+5)−7x=5x+15", ["distribute then combine", "collect x-coefficients"]
    )


def records() -> dict[str, dict[str, Any]]:
    return {
        f"sat-5-m2-lower-q{i:02d}": fn()
        for i, fn in zip(range(6, 11), (q06, q07, q08, q09, q10), strict=True)
    }


def test_real_items() -> None:
    assert len(records()) == 5


@pytest.mark.parametrize(
    "fn,item_id",
    [
        (fn, f"sat-5-m2-lower-q{i:02d}")
        for i, fn in zip(range(6, 11), (q06, q07, q08, q09, q10), strict=True)
    ],
)
def test_changed_key_is_rejected(fn: Any, item_id: str) -> None:
    item = checks.load(item_id)
    item["key"] = (
        "A"
        if isinstance(item["key"], str) and item["key"] != "A"
        else "B"
        if isinstance(item["key"], str)
        else ["0"]
    )
    with pytest.raises(checks.CheckFailure):
        fn(item)


@pytest.mark.parametrize(
    "fn,item_id,param",
    [
        (q06, "sat-5-m2-lower-q06", "total"),
        (q07, "sat-5-m2-lower-q07", "line_slope"),
        (q08, "sat-5-m2-lower-q08", "target_x"),
        (q09, "sat-5-m2-lower-q09", "angle_a"),
        (q10, "sat-5-m2-lower-q10", "a"),
    ],
)
def test_changed_param_is_rejected(fn: Any, item_id: str, param: str) -> None:
    item = checks.load(item_id)
    item["params"][param] = str(Fraction(str(item["params"][param])) + 1)
    with pytest.raises(checks.CheckFailure):
        fn(item)
