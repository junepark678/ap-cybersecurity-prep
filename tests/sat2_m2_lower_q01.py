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
    slope, intercept = checks.inputs(
        item,
        "slope",
        "intercept",
        task="What is the y-coordinate of the point where the line crosses the y-axis?",
        bindings=[
            checks.bound(
                "stem",
                r"The graph shows the line \(y=<<slope>>x+<<intercept>>\). "
                "What is the y-coordinate of the point where the line crosses the y-axis?",
            ),
            checks.bound("figure", "4*x+11", "curves.line.expr"),
            checks.bound("figure", "y = 4x + 11", "curves.line.label"),
        ],
    )
    spec = figure(item)
    checks.need(spec["curves"][0]["expr"] == f"{slope}*x+{intercept}", "graph equation differs")
    opts = checks.numeric_options(item)
    answer = intercept
    checks.keyed(item, [k for k, v in opts.items() if v == answer])
    checks.keyed(item, [k for k, v in opts.items() if v == slope * 0 + intercept])
    wrong = {
        "reports-slope": slope,
        "reads-nearby-point": slope * Fraction(-1, 2) + intercept,
        "reads-point-at-x-two": slope * 2 + intercept,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact", f"y-intercept {answer}", ["evaluate at x=0", "read line equation constant"]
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
    week, *xy = checks.inputs(
        item,
        "week",
        "x1",
        "x2",
        "x3",
        "x4",
        "y1",
        "y2",
        "y3",
        "y4",
        task="what height does the model predict for week 5?",
        bindings=[
            checks.bound(
                "stem",
                "Using a linear model fitted to the data, "
                "what height does the model predict for week <<week>>?",
            ),
            checks.bound("figure", "Seedling height by week", "title"),
            checks.bound("figure", "Week", "x_label"),
            checks.bound("figure", "Height (cm)", "y_label"),
            checks.bound("figure", "<<x1>>, <<x2>>, <<x3>>, <<x4>>", "points.x"),
            checks.bound("figure", "<<y1>>, <<y2>>, <<y3>>, <<y4>>", "points.y"),
        ],
    )
    xs, ys = xy[:4], xy[4:]
    spec = figure(item)
    checks.need(
        [(p["x"], p["y"]) for p in spec["points"]] == list(zip(xs, ys, strict=True)),
        "scatterplot points differ",
    )
    n = len(xs)
    sx = sum(xs)
    sy = sum(ys)
    sxx = sum(x * x for x in xs)
    sxy = sum(x * y for x, y in zip(xs, ys, strict=True))
    slope = Fraction(n * sxy - sx * sy, n * sxx - sx * sx)
    intercept = Fraction(sy, n) - slope * Fraction(sx, n)
    pred = slope * week + intercept
    # Centered covariance/variance independently derives the least-squares slope.
    slope2 = sum(
        (x - Fraction(sx, n)) * (y - Fraction(sy, n)) for x, y in zip(xs, ys, strict=True)
    ) / sum((x - Fraction(sx, n)) ** 2 for x in xs)
    pred2 = Fraction(sy, n) + slope2 * (week - Fraction(sx, n))
    checks.need(slope == slope2 and pred == pred2, "regression methods disagree")
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == pred])
    wrong = {
        "uses-wrong-input-in-evaluation": Fraction(12),
        "omits-intercept": slope * week,
        "overstates-slope": Fraction(18),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"least-squares prediction {pred} cm",
        ["sufficient-statistics regression", "centered covariance and variance"],
    )


def q05(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-lower-q05") if item is None else item
    fee_a, rate_a, fee_b, rate_b = checks.inputs(
        item,
        "fee_a",
        "rate_a",
        "fee_b",
        "rate_b",
        task="At how many posters do the plans cost the same?",
        bindings=[
            checks.bound(
                "stem",
                "A print shop offers two plans for making posters. "
                "Plan A costs <<fee_a>> dollars plus <<rate_a>> dollars per poster. "
                "Plan B costs <<fee_b>> dollars plus <<rate_b>> dollars per poster. "
                "At how many posters do the plans cost the same?",
            )
        ],
    )
    checks.need(
        item["slot"]["domain"] == "M-AM"
        and item["slot"]["skill"] == "M-AM-03"
        and item["slot"]["calculator_use"] == "graph",
        "item does not exercise advanced systems/graphing",
    )
    delta_rate, delta_fee = rate_a - rate_b, fee_b - fee_a
    answer = delta_fee / delta_rate
    # Solve by equal total costs and by the zero of their difference.
    checks.need(
        fee_a + rate_a * answer == fee_b + rate_b * answer, "cost equations do not intersect there"
    )
    checks.need(delta_rate * answer - delta_fee == 0, "difference graph does not cross zero there")
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "divides-fee-gap-by-rate-a": Fraction(round(delta_fee / rate_a)),
        "divides-fee-gap-by-rate-sum": Fraction(34, 10),
        "reads-neighboring-input": answer - 1,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    checks.need(
        item["calculator_path"][0]["expr"] == f"{delta_rate}*x-{delta_fee}",
        "calculator graph path differs",
    )
    return checks.record(
        "exact",
        f"equal costs at {answer} posters",
        ["equate plan costs", "zero of difference function"],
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
    item["params"]["rate_a"] = 6
    with pytest.raises(checks.CheckFailure):
        q05(item)
