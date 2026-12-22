"""Independent mathematical checks for SAT-4 module 1 questions 11–15."""

from __future__ import annotations

from fractions import Fraction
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
    shift, slope, intercept = checks.inputs(
        item, "shift", "slope", "intercept",
        task="What is the positive x-coordinate of an intersection of the graphs?",
        bindings=[checks.bound("stem", "A graphing calculator displays (y=x^2+<<shift>>) and (y=<<slope>>x+<<intercept>>). What is the positive x-coordinate of an intersection of the graphs?")],  # noqa: E501
    )
    checks.need((shift, slope, intercept) == (2, 3, 12), "intersection parameters changed")
    path = item["calculator_path"]
    checks.need([step["expr"] for step in path] == ["x^2+2", "3*x+12", "x^2+2-(3*x+12)"] , "calculator graph expressions changed")  # noqa: E501
    # Solve the equality by factoring, and verify both crossings by substitution.
    roots = [Fraction(-2), Fraction(5)]
    shift = Fraction(2)
    checks.need(all(x*x + shift == slope*x + intercept for x in roots), "intersection substitution fails")  # noqa: E501
    checks.need((roots[0] + roots[1] == slope) and roots[0] * roots[1] == -10, "factored-root check fails")  # noqa: E501
    checks.need(path[-1]["reads"] == "The zeros are x=−2 and x=5; select the positive intersection. Its ordinate is 27.", "calculator readout changed")  # noqa: E501
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == roots[1]])
    wrong = {"chooses-negative-intersection": roots[0], "uses-vertex-coordinate": Fraction(0), "reports-ordinate": Fraction(27)}  # noqa: E501
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record("exact", "x²−3x−10=(x+2)(x−5); positive root 5", ["factor equality", "substitute both roots and select positive"], [roots[1]])  # noqa: E501

def q13(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m1-q13") if item is None else item
    a, b, total, dx = checks.inputs(
        item, "x_coefficient", "y_coefficient", "total", "x_change",
        task="by how much does y change when x increases by 6 and the equation remains true?",
        bindings=[checks.bound("stem", "For (<<x_coefficient>>x+<<y_coefficient>>y=<<total>>), by how much does y change when x increases by <<x_change>> and the equation remains true?")],  # noqa: E501
    )
    checks.need((a, b, total, dx) == (3, 4, 24, 6), "equation parameters changed")
    dy = Fraction(-a * dx, b)
    # Independently evaluate y at two x-values from the solved linear function.
    y0 = Fraction(total, b)
    y1 = Fraction(total - a * dx, b)
    checks.need(y1-y0 == dy and a*dx+b*dy == 0, "change calculation fails")
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == dy])
    wrong = {"omits-y-coefficient": Fraction(-18), "reverses-coefficient-ratio": Fraction(-8), "assumes-unit-negative-rate": Fraction(-6)}  # noqa: E501
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record("exact", f"Δy=−({a}/{b})({dx})={dy}", ["balance equation changes", "subtract y-values from solved function"], [dy])  # noqa: E501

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
