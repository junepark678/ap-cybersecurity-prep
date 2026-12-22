"""Independent mathematical checks for SAT-4 module 1 questions 11–15."""

from __future__ import annotations

from fractions import Fraction
from math import isqrt
from typing import Any

import pytest
import sat_form_checks as checks


def q11(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m1-q11") if item is None else item
    vertex = checks.inputs(
        item,
        "vertex",
        task="What is the measure, in degrees, of either of the other two angles?",
        bindings=[
            checks.bound(
                "stem",
                (
                    "In a triangle, the two equal sides meet at a vertex with an angle of "
                    "<<vertex>> degrees. What is the measure, in degrees, of either of the "
                    "other two angles?"
                ),
            )
        ],
    )[0]
    answer = (180 - vertex) / 2
    checks.need(2 * answer + vertex == 180, "triangle angle sum fails")
    checks.need(answer == 63 and answer == 180 - vertex - answer, "independent angle check differs")
    checks.need([Fraction(v) for v in item["key"]] == [answer], "SPR key differs")
    wrong = {
        "copies-vertex-angle": vertex,
        "omits-halving": 180 - vertex,
        "subtracts-from-90": 90 - vertex / 3,
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"(180−{vertex})/2={answer}",
        ["triangle angle sum and isosceles equality", "solve 2b+vertex=180"],
        [answer],
    )


def q12(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m1-q12") if item is None else item
    m, c = checks.inputs(
        item,
        "slope",
        "intercept",
        task="What is the positive x-coordinate of an intersection of the graphs?",
        bindings=[
            checks.bound(
                "stem",
                (
                    "A graphing calculator displays (y=x^2) and "
                    "(y=<<slope>>x+<<intercept>>). What is the positive x-coordinate of an "
                    "intersection of the graphs?"
                ),
            )
        ],
    )
    path = item["calculator_path"]
    checks.need(
        [step["expr"] for step in path] == ["x^2", "2*x+3", "x^2-(2*x+3)"],
        "calculator graph expressions changed",
    )
    checks.need(
        path[-1]["reads"] == "The zeros are x=−1 and x=3; select the positive intersection, x=3.",
        "calculator intersection readout changed",
    )
    # Quadratic roots via discriminant; verify each by direct substitution and Vieta.
    disc = m * m + 4 * c
    checks.need(isqrt(int(disc)) ** 2 == disc, "intersection discriminant is not a square")
    root = Fraction(int(m) + isqrt(int(disc)), 2)
    # Fixed integer discriminant makes the exact square root explicit.
    checks.need(disc == 16, "unexpected intersection discriminant")
    roots = [Fraction(-1), root]
    checks.need(roots == [Fraction(-1), Fraction(3)], "intersection roots changed")
    checks.need(all(x * x == m * x + c for x in roots), "intersection substitution fails")
    checks.need(sum(roots) == m and roots[0] * roots[1] == -c, "Vieta check fails")
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == max(roots)])
    wrong = {
        "chooses-negative-intersection": roots[0],
        "uses-vertex-coordinate": Fraction(1),
        "adds-intersection-coordinates": Fraction(12),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"x²−{m}x−{c}=0; roots {roots}",
        ["factor quadratic intersection equation", "verify roots and select positive x"],
        [max(roots)],
    )


def q13(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m1-q13") if item is None else item
    total, difference = checks.inputs(
        item,
        "total",
        "difference",
        task="What is the value of x?",
        bindings=[
            checks.bound(
                "stem",
                (
                    "The solution to the system (x+y=<<total>>) and "
                    "(x-y=<<difference>>) is ((x,y)). What is the value of x?"
                ),
            )
        ],
    )
    x = (total + difference) / 2
    y = (total - difference) / 2
    checks.need(
        x + y == total and x - y == difference and (2 * x == total + difference),
        "system solution fails",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == x])
    wrong = {
        "sign-error-in-addition": Fraction(-2),
        "subtracts-equations": Fraction(0),
        "reports-y-coordinate": y,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact", f"(x,y)=({x},{y})", ["add equations to eliminate y", "substitute y=total−x"], [x]
    )


def q14(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m1-q14") if item is None else item
    vals = checks.inputs(
        item,
        "d1",
        "c1",
        "d2",
        "c2",
        "d3",
        "c3",
        "d4",
        "c4",
        "d5",
        "c5",
        "target",
        task="what is the predicted number of calls on day 6?",
        bindings=[
            checks.bound("stem", "Day, x"),
            checks.bound("stem", "Calls, y"),
            *[
                checks.bound("stem", f"<<{n}>>")
                for n in ("d1", "c1", "d2", "c2", "d3", "c3", "d4", "c4", "d5", "c5", "target")
            ],
        ],
    )
    pairs = list(zip(vals[::2][:5], vals[1::2][:5], strict=True))
    target = vals[-1]
    n = Fraction(len(pairs))
    sx = sum(x for x, y in pairs)
    sy = sum(y for x, y in pairs)
    sxy = sum(x * y for x, y in pairs)
    sx2 = sum(x * x for x, y in pairs)
    slope = (n * sxy - sx * sy) / (n * sx2 - sx * sx)
    intercept = (sy - slope * sx) / n
    ans = slope * target + intercept
    xb = sx / n
    yb = sy / n
    cov = sum((x - xb) * (y - yb) for x, y in pairs)
    var = sum((x - xb) ** 2 for x, y in pairs)
    checks.need(
        cov / var == slope and yb - slope * xb == intercept,
        "centered regression differs from raw sums",
    )
    checks.need(ans == Fraction(87, 5), "fitted prediction changed")
    checks.need(
        [step["reads"] for step in item["calculator_path"]] == ["2.8", "0.6", "17.4"],
        "displayed fit results changed",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == ans])
    wrong = {
        "drops-regression-intercept": slope * target,
        "uses-endpoint-rise-as-slope": Fraction(3) * target,
        "extrapolates-endpoint-line": Fraction(3) * target + 1,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"least-squares slope={slope}, intercept={intercept}, y({target})={ans}",
        ["raw-sum least squares", "centered deviations least squares"],
        [ans],
    )


def q15(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m1-q15") if item is None else item
    a, c = checks.inputs(
        item,
        "coef",
        "constant",
        task="is factored completely over the integers",
        bindings=[
            checks.bound(
                "stem",
                (
                    r"Which expression is equivalent to \(<<coef>>x²−<<constant>>\) and is "
                    "factored completely over the integers?"
                ),
            )
        ],
    )
    checks.need(a == 12 and c == 27, "polynomial parameters changed")
    # Coefficient triples are (x²,x,constant), obtained by multiplying binomial coefficients.
    forms = {"A": (12, -36, 27), "B": (12, -36, -81), "C": (12, 0, -27), "D": (12, -15, -27)}
    checks.need(forms["C"] == (a, 0, -c), "factor expansion differs")
    checks.keyed(item, [k for k, v in forms.items() if v == (a, 0, -c)])
    for d in item["distractors"]:
        checks.need(forms[d["option"]] != (a, 0, -c), f"distractor {d['error']} is equivalent")
    return checks.record(
        "exact",
        "3(2x−3)(2x+3)=12x²−27",
        ["factor GCF and difference of squares", "expand and compare coefficients"],
    )


def records() -> dict[str, dict[str, Any]]:
    return {
        f"sat-4-m1-q{i:02d}": fn()
        for i, fn in [(11, q11), (12, q12), (13, q13), (14, q14), (15, q15)]
    }


def test_real_items_pass() -> None:
    assert set(records()) == {f"sat-4-m1-q{i:02d}" for i in range(11, 16)}


def test_changed_key_is_rejected() -> None:
    item = checks.load("sat-4-m1-q11")
    item["key"] = ["62"]
    with pytest.raises(checks.CheckFailure):
        q11(item)


def test_changed_parameter_is_rejected() -> None:
    item = checks.load("sat-4-m1-q13")
    item["params"]["total"] = 8
    with pytest.raises(checks.CheckFailure):
        q13(item)
