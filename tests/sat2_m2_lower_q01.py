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
                "A tank is being filled at a constant rate. On the graph, x represents time in "
                "minutes and y represents the amount of water in liters. At what rate, in liters "
                "per minute, is the tank being filled?"
            ),
            checks.bound("figure", "<<rate>>*x+<<start>>", "curves.straight-line.expr"),
        ],
    )
    spec = figure(item)
    checks.need(rate == 8 and start == 5, "unexpected graph inputs")
    checks.need(
        spec["curves"][0]["expr"] == f"{rate}*x+{start}", "graph line differs"
    )
    checks.need(
        [(p["x"], p["y"]) for p in spec["points"]] == [(0, start), (6, 53)],
        "graph marks differ from explanation points",
    )
    opts = checks.numeric_options(item)
    answer = rate
    checks.keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "reverses-rise-and-run": Fraction(1, 8),
        "treats-start-as-rate": Fraction(5),
        "divides-rise-by-one-tick": Fraction(16),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    rise, run = Fraction(53 - start), Fraction(6)
    checks.need(
        rise / run == rate and run / rise == wrong["reverses-rise-and-run"],
        "slope arithmetic differs",
    )
    checks.need(rise / 3 == wrong["divides-rise-by-one-tick"], "tick error differs")
    return checks.record(
        "exact", "water fill rate 8 liters per minute", ["rise over run", "line coefficient"]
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
    day, slope_input, intercept_input, *xy = checks.inputs(
        item,
        "week",
        "slope",
        "intercept",
        "x1",
        "x2",
        "x3",
        "x4",
        "y1",
        "y2",
        "y3",
        "y4",
        task="What depth does the model predict for day 5?",
        bindings=[
            checks.bound(
                "stem",
                (
                    "The least-squares line is y = <<slope>>x + <<intercept>>. What depth "
                    "does the model predict for day <<week>>?"
                ),
            ),
            checks.bound("figure", "Reservoir depth by day", "title"),
            checks.bound("figure", "Day", "x_label"),
            checks.bound("figure", "Depth (m)", "y_label"),
            checks.bound("figure", "<<x1>>, <<x2>>, <<x3>>, <<x4>>", "points.x"),
            checks.bound("figure", "<<y1>>, <<y2>>, <<y3>>, <<y4>>", "points.y"),
        ],
    )
    xs, ys = xy[:4], xy[4:]
    checks.need(slope_input == Fraction(14, 5) and intercept_input == 2, "model inputs differ")
    spec = figure(item)
    checks.need(
        [(p["x"], p["y"]) for p in spec["points"]] == list(zip(xs, ys, strict=True)),
        "scatterplot points differ",
    )
    n, sx, sy = len(xs), sum(xs), sum(ys)
    sxx = sum(x * x for x in xs)
    sxy = sum(x * y for x, y in zip(xs, ys, strict=True))
    slope = Fraction(n * sxy - sx * sy, n * sxx - sx * sx)
    intercept = Fraction(sy, n) - slope * Fraction(sx, n)
    pred = slope * day + intercept
    centered = sum(
        (x - Fraction(sx, n)) * (y - Fraction(sy, n)) for x, y in zip(xs, ys, strict=True)
    ) / sum((x - Fraction(sx, n)) ** 2 for x in xs)
    checks.need(
        slope == centered
        and slope == slope_input
        and intercept == intercept_input
        and pred == Fraction(sy, n) + centered * (day - Fraction(sx, n)),
        "regression methods disagree",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == pred])
    wrong = {
        "uses-week-four-input": slope * 4 + intercept,
        "omits-intercept": slope * day,
        "projects-last-rise": ys[-1] + (ys[-1] - ys[-2]),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"least-squares prediction {pred} m",
        ["sufficient-statistics regression", "centered covariance and variance"],
    )


def q05(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-lower-q05") if item is None else item
    fixed_a, linear_a, quadratic_a, fixed_b, linear_b = checks.inputs(
        item,
        "fixed_a",
        "linear_a",
        "quadratic_a",
        "fixed_b",
        "linear_b",
        task="How many posters can be purchased so that the plans cost the same?",
        bindings=[
            checks.bound(
                "stem",
                "Plan A costs <<fixed_a>> dollars plus <<linear_a>> dollars per poster and "
                "a <<quadratic_a>>-dollar charge times the square of the poster count. "
                "Plan B costs <<fixed_b>> dollars plus <<linear_b>> dollars per poster. "
                "How many posters can be purchased so that the plans cost the same?",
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
        quadratic_a == 1 and linear_a == linear_b,
        "expected unit quadratic coefficient and matching linear terms",
    )
    gap = fixed_b - fixed_a
    count = isqrt(int(gap))
    checks.need(count * count == gap, "fixed-cost gap is not a square")
    checks.need(count == 9, "unexpected nonnegative intersection count")
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == count])
    wrong = {
        "underestimates-square-root-as-5": Fraction(5),
        "underestimates-square-root-as-7": Fraction(7),
        "underestimates-square-root-as-8": Fraction(8),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    path = item["calculator_path"]
    checks.need(
        path[0]["op"] == "plot" and path[0]["expr"] == "x^2-81", "cost difference graph differs"
    )
    checks.need(len(path) == 1, "calculator path should contain only the intersection step")
    return checks.record(
        "exact",
        f"equal costs at {count} posters",
        ["cancel the shared linear term", "take the nonnegative square root"],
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
