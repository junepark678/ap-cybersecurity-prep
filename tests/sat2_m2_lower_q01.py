"""Independent checks for SAT-2 M2 lower questions 1–5."""

from __future__ import annotations

from fractions import Fraction
from math import isqrt
from pathlib import Path
from typing import Any

import pytest
import sat_form_checks as checks
from apcy import sat_figures

ROOT = Path(__file__).resolve().parents[1]


def figure(item: dict[str, Any]) -> dict[str, Any]:
    base = ROOT / "items/sat/sat-2"
    spec = checks.load_yaml(base / item["figure"]["spec"])
    svg = (base / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], f"{item['id']} SVG disagrees with spec")
    return spec


def q01(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-lower-q01") if item is None else item
    a, b, power, zero = checks.inputs(
        item,
        "a",
        "b",
        "power",
        "zero",
        task="What is the larger solution to the equation",
        bindings=[
            checks.bound(
                "stem",
                r"What is the larger solution to the equation "
                r"\(x^<<power>> - <<a>>x + <<b>> = <<zero>>\)?",
            ),
        ],
    )
    checks.need(power == 2, "this is not a quadratic")
    checks.need(zero == 0, "equation right side changed")
    discriminant = a * a - 4 * b
    checks.need(discriminant >= 0, "quadratic has no real roots")
    # Factor/root-sum check and quadratic formula are independent methods.
    root_sum = a
    roots_by_factor = [x for x in range(-20, 21) if x * x - a * x + b == 0]
    checks.need(len(roots_by_factor) == 2 and sum(roots_by_factor) == root_sum, "factor roots fail")
    checks.need(isqrt(int(discriminant)) ** 2 == discriminant, "discriminant is not a square")
    larger = Fraction(int(a) + isqrt(int(discriminant)), 2)
    checks.need(larger == max(roots_by_factor), "quadratic formula disagrees with factor roots")
    options = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in options.items() if v == larger])
    wrong = {
        "uses-vertex-coordinate": Fraction(a, 2),
        "divides-constant-by-coefficient": b / a,
        "square-root-arithmetic": Fraction(a + 2, 2),
    }
    for d in item["distractors"]:
        checks.need(options[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact", f"larger root {larger}", ["factor and order roots", "quadratic formula"]
    )


def q02(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-lower-q02") if item is None else item
    rate, start = checks.inputs(
        item,
        "rate",
        "start",
        task="At what rate, in liters per minute, is the tank being filled?",
        bindings=[
            checks.bound(
                "stem",
                "The graph shows the amount of water y, in liters, in a tank x minutes after "
                "filling begins. The amount increases along a straight line. At what rate, "
                "in liters per minute, is the tank being filled?",
            ),
            checks.bound("figure", "<<rate>>*x+<<start>>", "curves.line.expr"),
        ],
    )
    spec = figure(item)
    checks.need(rate == Fraction(5, 2) and start == 1, "unexpected graph inputs")
    checks.need(spec["curves"][0]["expr"] == "2.5*x+1", "graph line differs")
    checks.need(spec["points"][1]["label"]["dy"] == 17, "upper point label overlaps graph border")
    checks.need(
        [(p["x"], p["y"]) for p in spec["points"]] == [(0, start), (8, 21)],
        "graph marks differ from explanation points",
    )
    checks.need(spec["window"] == {"x": [0, 10], "y": [0, 22]}, "graph window differs")
    checks.need(spec["grid"] == {"step": 2} and spec["scale"] == 16, "graph grid differs")
    checks.need("label" not in spec["curves"][0], "redundant curve label must be absent")
    opts = checks.numeric_options(item)
    answer = Fraction(20, 8)
    checks.keyed(item, [k for k, v in opts.items() if v == answer])
    checks.need(opts == {
        "A": Fraction(2, 5), "B": Fraction(1), "C": Fraction(5, 2), "D": Fraction(21, 8)
    }, "ordered rates or distractor calculations differ")
    wrong = {
        "reverses-rise-and-run": Fraction(8, 20),
        "uses-start-amount-as-rate": start,
        "omits-start-amount-from-rise": Fraction(21, 8),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact", "water fill rate 2.5 liters per minute", ["rise over run", "linear coefficient"]
    )

def q03(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-lower-q03") if item is None else item
    at_a, at_b = checks.inputs(
        item,
        "at_a",
        "at_b",
        task="What is the measure of exterior angle BCD, in degrees?",
        bindings=[
            checks.bound(
                "stem",
                "In the figure, side AC of triangle ABC is extended through C to D. "
                "The labelled interior angles are <<at_a>>° and <<at_b>>°. "
                "What is the measure of exterior angle BCD, in degrees?",
            ),
            checks.bound("figure", "Triangle ABC with side AC extended to D", "title"),
            checks.bound("figure", "23°", "angles.cab.label"),
            checks.bound("figure", "34°", "angles.abc.label"),
        ],
    )
    spec = figure(item)
    checks.need(
        [p["label"] for p in spec["points"]] == ["A", "C", "D", "B"], "unexpected geometry labels"
    )
    checks.need(len(spec["segments"]) == 4 and len(spec["angles"]) == 2, "diagram geometry differs")
    answer = at_a + at_b
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == answer])
    checks.keyed(item, [k for k, v in opts.items() if v == 180 - (180 - at_a - at_b)])
    wrong = {
        "uses-difference": at_b - at_a,
        "copies-one-remote-angle": at_b,
        "off-by-one-addition": answer - 1,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"exterior angle {answer} degrees",
        ["exterior angle theorem", "linear pair and triangle sum"],
    )


def q04(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-lower-q04") if item is None else item
    day, *xy = checks.inputs(
        item,
        "day",
        "x1", "x2", "x3", "x4", "y1", "y2", "y3", "y4",
        task="What depth does the model predict for day 5?",
        bindings=[
            checks.bound(
                "stem",
                "Fit a least-squares line to the plotted data. What depth does the model "
                "predict for day <<day>>?",
            ),
            checks.bound("figure", "Monitoring well depth", "title"),
            checks.bound("figure", "Day", "x_label"),
            checks.bound("figure", "Depth (m)", "y_label"),
            checks.bound("figure", "<<x1>>, <<x2>>, <<x3>>, <<x4>>", "points.x"),
            checks.bound("figure", "<<y1>>, <<y2>>, <<y3>>, <<y4>>", "points.y"),
        ],
    )
    xs, ys = xy[:4], xy[4:]
    spec = figure(item)
    checks.need(
        [(p["x"], p["y"]) for p in spec["points"]] == list(zip(xs, ys, strict=True)),
        "scatterplot points differ from bound source values",
    )
    n, sx, sy = len(xs), sum(xs), sum(ys)
    sxx = sum(x * x for x in xs)
    sxy = sum(x * y for x, y in zip(xs, ys, strict=True))
    slope = Fraction(n * sxy - sx * sy, n * sxx - sx * sx)
    intercept = Fraction(sy, n) - slope * Fraction(sx, n)
    centered = sum(
        (x - Fraction(sx, n)) * (y - Fraction(sy, n))
        for x, y in zip(xs, ys, strict=True)
    ) / sum((x - Fraction(sx, n)) ** 2 for x in xs)
    prediction = slope * day + intercept
    checks.need(
        slope == Fraction(33, 10) and intercept == Fraction(3, 2)
        and prediction == 18 and slope == centered
        and prediction == Fraction(sy, n) + centered * (day - Fraction(sx, n)),
        "least-squares calculation or independent centered method differs",
    )
    checks.need(
        item["calculator_path"] == [
            {
                "op": "plot",
                "expr": "3.3*x+1.5",
                "reads": (
                    "after entering the four paired observations in the calculator data table "
                    "and selecting a linear fit, graph its fitted line"
                ),
            },
            {
                "op": "evaluate",
                "expr": "3.3*5+1.5",
                "reads": "substitute day 5 into the fitted line to predict 18 meters",
            },
        ],
        "calculator path does not fit and evaluate the model",
    )
    options = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in options.items() if v == prediction])
    wrong = {
        "uses-day-four-input": slope * 4 + intercept,
        "omits-intercept": slope * day,
        "projects-last-rise": ys[-1] + (ys[-1] - ys[-2]),
    }
    for distractor in item["distractors"]:
        checks.need(
            options[distractor["option"]] == wrong[distractor["error"]],
            f"unreproduced {distractor['error']}",
        )
    return checks.record(
        "exact", f"least-squares prediction {prediction} m",
        ["sufficient-statistics regression", "centered covariance and variance"],
    )

def q05(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-lower-q05") if item is None else item
    a_linear, a_fixed, b_linear, b_fixed = checks.inputs(
        item,
        "a_linear",
        "a_fixed",
        "b_linear",
        "b_fixed",
        task=(
            "Using a graphing calculator, determine the nonnegative poster count at which "
            "the plans have equal costs."
        ),
        bindings=[
            checks.bound(
                "stem",
                "The costs, in dollars, of two poster plans for n posters are "
                "A(n) = n² + <<a_linear>>n + <<a_fixed>> and "
                "B(n) = <<b_linear>>n + <<b_fixed>>. Using a graphing calculator, "
                "determine the nonnegative poster count at which the plans have equal costs.",
            )
        ],
    )
    checks.need(
        item["slot"]["domain"] == "M-AM"
        and item["slot"]["skill"] == "M-AM-03"
        and item["slot"]["calculator_use"] == "graph",
        "advanced nonlinear system slot changed",
    )
    checks.need(
        (a_linear, a_fixed, b_linear, b_fixed) == (2, 13, 15, 181),
        "unexpected cost-model inputs",
    )
    # Rearranging A(n)=B(n) gives a quadratic whose roots are 21 and -8.
    a_quadratic = 1
    c = a_fixed - b_fixed
    discriminant = (a_linear - b_linear) ** 2 - 4 * a_quadratic * c
    checks.need(discriminant == 841, "equated-model discriminant differs")
    count = Fraction((b_linear - a_linear) + isqrt(int(discriminant)), 2 * a_quadratic)
    checks.need(count == 21, "unexpected nonnegative intersection count")
    checks.need(
        a_quadratic * count**2 + a_linear * count + a_fixed
        == b_linear * count + b_fixed,
        "the two source models do not agree at the answer",
    )
    # Independent graph-based check: evaluate the difference at adjacent integers.
    def difference(n: int) -> int:
        return a_quadratic * n**2 + (a_linear - b_linear) * n + c

    checks.need(
        difference(20) == -28 and difference(21) == 0,
        "graph root is not supported by models",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == count])
    wrong = {
        "adds-linear-coefficients": Fraction(7),
        "reverses-linear-difference": Fraction(8),
        "omits-plan-b-variable-cost": Fraction(12),
    }
    for d in item["distractors"]:
        answer = wrong[d["error"]]
        if d["error"] == "adds-linear-coefficients":
            checks.need(
                answer**2 + (a_linear + b_linear) * answer == b_fixed - a_fixed,
                "A error route differs",
            )
        elif d["error"] == "reverses-linear-difference":
            checks.need(
                answer**2 + (b_linear - a_linear) * answer == b_fixed - a_fixed,
                "B error route differs",
            )
        else:
            checks.need(
                a_quadratic * answer**2 + a_linear * answer == b_fixed - a_fixed,
                "C error route differs",
            )
        checks.need(opts[d["option"]] == answer, f"unreproduced {d['error']}")
    path = item["calculator_path"]
    checks.need(
        path == [
            {
                "op": "plot",
                "expr": "x^2+2*x+13",
                "reads": "the graph of A(n) = n² + 2n + 13",
            },
            {
                "op": "plot",
                "expr": "15*x+181",
                "reads": "the graph of B(n) = 15n + 181",
            },
            {"op": "plot", "expr": "x^2-13*x-168", "reads": "the positive x-intercept is x = 21"},
        ],
        "calculator paths do not plot both source models and their difference",
    )
    return checks.record(
        "exact",
        f"equal costs at {count} posters",
        ["solve the factored quadratic equation", "read the nonnegative graph intersection"],
    )


def records() -> dict[str, dict[str, Any]]:
    return {f"sat-2-m2-lower-q0{i}": fn() for i, fn in enumerate((q01, q02, q03, q04, q05), 1)}


def test_real_items() -> None:
    assert len(records()) == 5


def test_changed_key_is_rejected() -> None:
    item = checks.load("sat-2-m2-lower-q01")
    item["key"] = "A"
    with pytest.raises(checks.CheckFailure):
        q01(item)


def test_changed_param_is_rejected() -> None:
    item = checks.load("sat-2-m2-lower-q05")
    item["params"]["fixed_b"] = 90
    with pytest.raises(checks.CheckFailure):
        q05(item)


def test_q04_changed_key_is_rejected() -> None:
    item = checks.load("sat-2-m2-lower-q04")
    item["key"] = "B"
    with pytest.raises(checks.CheckFailure):
        q04(item)


def test_q04_changed_point_is_rejected() -> None:
    item = checks.load("sat-2-m2-lower-q04")
    item["params"]["y3"] = 12
    with pytest.raises(checks.CheckFailure):
        q04(item)


def test_q02_changed_key_is_rejected() -> None:
    item = checks.load("sat-2-m2-lower-q02")
    item["key"] = "B"
    with pytest.raises(checks.CheckFailure):
        q02(item)


def test_q02_changed_param_is_rejected() -> None:
    item = checks.load("sat-2-m2-lower-q02")
    item["params"]["start"] = 2
    with pytest.raises(checks.CheckFailure):
        q02(item)
