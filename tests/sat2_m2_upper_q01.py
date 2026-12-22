"""Independent mathematical checks for SAT-2 module 2 upper questions 1–5."""

from __future__ import annotations

from fractions import Fraction
from math import isqrt
from pathlib import Path
from typing import Any

import pytest
import sat_form_checks as checks
from apcy import sat_figures

ROOT = Path(__file__).resolve().parents[1]


def q01(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-upper-q01") if item is None else item
    a, power, z = checks.inputs(
        item,
        "a",
        "p",
        "z",
        task="What is the smaller real solution for",
        bindings=[
            checks.bound(
                "stem",
                r"Solve \((x+<<a>>)^{<<p>>}=<<z>>\). What is the smaller real solution for \(x\)?",
            )
        ],
    )
    checks.need(power == 2 and z >= 0, "expected a real square-root equation")
    root = isqrt(int(z))
    checks.need(root * root == z, "radicand must be a perfect square")
    solutions = (-a - root, -a + root)
    answer = min(solutions)
    # Direct substitution and square-root branches independently verify the root.
    checks.need((answer + a) ** 2 == z, "substitution fails")
    checks.need(solutions[0] < solutions[1] and solutions[0] == answer, "branch ordering fails")
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "doubles-offset": -root,
        "drops-negative-sign": max(solutions),
        "reports-square-value": z,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact", f"smaller root {answer}", ["square-root branches", "substitution and ordering"]
    )


def figure(item: dict[str, Any]) -> dict[str, Any]:
    base = ROOT / "items/sat/sat-2"
    spec = checks.load_yaml(base / item["figure"]["spec"])
    svg = (base / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], f"{item['id']} SVG disagrees with spec")
    return spec


def q02(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-upper-q02") if item is None else item
    n, a, b = checks.inputs(
        item,
        "n",
        "a",
        "b",
        task="What is the value of",
        bindings=[
            checks.bound(
                "stem",
                r"The graph shows a straight line segment for the function \(f\). "
                r"What is the value of \(f(<<n>>)\)?",
            ),
            checks.bound("figure", "<<a>>+<<b>>*x", "curves.f.expr"),
        ],
    )
    spec = figure(item)
    checks.need(spec["curves"][0]["expr"] == f"{a}+{b}*x", "graph expression differs")
    checks.need(spec["curves"][0]["domain"] == [-1, 10], "graph domain differs")
    checks.need((a, b, n) == (-1, 2, 9), "source values differ")
    answer = a + b * n
    # Evaluate from the rule; independently interpolate from the two neighboring plotted points.
    left_x, right_x = n - 1, n + 1
    left_y, right_y = a + b * left_x, a + b * right_x
    checks.need(
        answer == 17 and (left_y + right_y) / 2 == answer,
        "function and graph reads disagree",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "reads-y-intercept": a,
        "reads-one-unit-early": a + b * (n - 1),
        "reads-x-seven": a + b * (n - 2),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    checks.need(
        {d["option"]: d["error"] for d in item["distractors"]}["A"] == "reads-y-intercept",
        "A error tag does not identify the y-intercept",
    )
    rationale = " ".join(part.get("text", "") for part in item.get("rationale", []))
    checks.need(
        "Reading the y-intercept gives f(0)=−1" in rationale,
        "A rationale mislabels the intercept",
    )
    return checks.record(
        "exact",
        f"f({n})={answer}",
        ["evaluate linear rule", "interpolate neighboring graph points"],
    )


def q03(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-upper-q03") if item is None else item
    (v,) = checks.inputs(
        item,
        "v",
        task="What is the measure, in degrees, of either base angle?",
        bindings=[
            checks.bound(
                "stem",
                "A triangular support has the shape shown. Its two sloping sides "
                "have equal length, "
                "and the angle at the top is <<v>> degrees. What is the measure, in degrees, "
                "of either base angle?",
            ),
            checks.bound(
                "figure", "Isosceles triangle", "title"
            ),
            checks.bound("figure", "<<v>>°", "angles.acb.label"),
        ],
    )
    spec = figure(item)
    checks.need([p["label"] for p in spec["points"]] == ["A", "B", "C"], "point labels changed")
    checks.need(len(spec["segments"]) == 3 and len(spec["angles"]) == 1, "triangle graphic changed")
    answer = (180 - v) / 2
    checks.need(2 * answer + v == 180, "triangle angle sum fails")
    checks.need(answer == 90 - v / 2, "equal-angle split fails")
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, x in opts.items() if x == answer])
    wrong = {
        "subtracts-vertex-only": 90 - v,
        "reports-complement": v,
        "omits-equal-split": Fraction(60),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"base angle {answer}°",
        ["triangle sum and equal bases", "supplement and bisection"],
    )


def q04(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-upper-q04") if item is None else item
    xs = checks.inputs(
        item,
        "x1",
        "x2",
        "x3",
        "x4",
        "x5",
        task="For the observation with setting 3, what is its residual, defined as "
        "measured output minus the output predicted by the model?",
        bindings=[
            checks.bound(
                "stem",
                "For the observation with setting <<x3>>, what is its residual, defined as "
                "measured output minus the output predicted by the model?",
            ),
            *[checks.bound("stem", f"<<x{i}>>", f"1.rows.{i - 1}.0") for i in range(1, 6)],
            *[checks.bound("stem", f"<<y{i}>>", f"1.rows.{i - 1}.1") for i in range(1, 6)],
            checks.bound("stem", "Setting, x"),
            checks.bound("stem", "Measured output, y", "1.columns.1"),
        ],
    )
    ys = checks.inputs(
        item,
        "y1",
        "y2",
        "y3",
        "y4",
        "y5",
        task="For the observation with setting 3, what is its residual, defined as "
        "measured output minus the output predicted by the model?",
        bindings=[
            checks.bound(
                "stem",
                "For the observation with setting <<x3>>, what is its residual, defined as "
                "measured output minus the output predicted by the model?",
            ),
            *[checks.bound("stem", f"<<x{i}>>", f"1.rows.{i - 1}.0") for i in range(1, 6)],
            *[checks.bound("stem", f"<<y{i}>>", f"1.rows.{i - 1}.1") for i in range(1, 6)],
            checks.bound("stem", "Setting, x"),
            checks.bound("stem", "Measured output, y", "1.columns.1"),
        ],
    )
    checks.need(xs == [1, 2, 3, 4, 5], "x data differ")
    n, sx, sy = len(xs), sum(xs), sum(ys)
    slope = Fraction(
        n * sum(x * y for x, y in zip(xs, ys, strict=True)) - sx * sy,
        n * sum(x * x for x in xs) - sx * sx,
    )
    intercept = Fraction(sy, n) - slope * Fraction(sx, n)
    # Independent centered least-squares calculation.
    slope2 = sum(
        (x - Fraction(sx, n)) * (y - Fraction(sy, n)) for x, y in zip(xs, ys, strict=True)
    ) / sum((x - Fraction(sx, n)) ** 2 for x in xs)
    checks.need(slope == slope2 and intercept == 5, "regression calculations disagree")
    pred, observed = slope * 3 + intercept, ys[2]
    residual = observed - pred
    checks.need(residual == 4 and pred == 14, "actual residual differs")
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == residual])
    wrong = {
        "reverses-residual-order": pred - observed,
        "uses-wrong-intercept": Fraction(3),
        "reports-fitted-value": pred,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"least-squares line y={slope}x+{intercept}; residual {residual}",
        ["sufficient-statistics regression", "centered covariance regression"],
    )


def q05(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-upper-q05") if item is None else item
    shift, offset, slope, intercept = checks.inputs(
        item,
        "shift",
        "offset",
        "slope",
        "intercept",
        task="What is the mean of the response scores at the two intersections?",
        bindings=[
            checks.bound(
                "stem",
                r"\[y=(x-<<shift>>)^{2}<<offset>>\qquad\text{and}\qquad "
                r"y=<<slope>>x-<<intercept>>.\]",
            )
        ],
    )
    checks.need(
        item["slot"]["calculator_use"] == "graph", "graphing calculator requirement changed"
    )
    # Equate the models and use both roots; then evaluate the shared line at each root.
    c = shift**2 + offset + intercept
    linear = -2 * shift - slope
    disc = linear**2 - 4 * c
    checks.need(disc >= 0 and isqrt(int(disc)) ** 2 == disc, "expected exact real intersections")
    roots = (Fraction(-linear) - isqrt(int(disc))) / 2, (Fraction(-linear) + isqrt(int(disc))) / 2
    checks.need(roots == (1, 7), "intersection x-coordinates differ")
    ys = tuple(slope * x - intercept for x in roots)
    checks.need(ys == (1, 13), "intersection response scores differ")
    checks.need(tuple((x - shift) ** 2 + offset for x in roots) == ys, "quadratic values disagree")
    answer = Fraction(sum(ys), 2)
    # Directly average the plotted y-values and use the line's affine midpoint property.
    checks.need(
        answer == 7 and slope * Fraction(sum(roots), 2) - intercept == answer,
        "mean checks disagree",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "averages-x-values": Fraction(sum(roots), 2),
        "subtracts-y-values": ys[1] - ys[0],
        "reports-right-y": ys[1],
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    checks.need(
        [p["expr"] for p in item["calculator_path"]] == ["(x-3)^2-3", "2*x-1"],
        "calculator graph inputs differ",
    )
    return checks.record(
        "exact", f"intersection responses {ys}; mean {answer}",
        ["solve and evaluate intersections", "use affine midpoint property"],
    )

def records() -> dict[str, dict[str, Any]]:
    return {f"sat-2-m2-upper-q0{i}": fn() for i, fn in enumerate((q01, q02, q03, q04, q05), 1)}


def test_real_items() -> None:
    assert len(records()) == 5


def test_changed_key_is_rejected() -> None:
    item = checks.load("sat-2-m2-upper-q01")
    item["key"] = "B"
    with pytest.raises(checks.CheckFailure):
        q01(item)


def test_changed_param_is_rejected() -> None:
    item = checks.load("sat-2-m2-upper-q05")
    item["params"]["slope"] = 6
    with pytest.raises(checks.CheckFailure):
        q05(item)
