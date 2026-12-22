"""Exact and structural checks for SAT-3 m2-lower q11–q16."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
from apcy import sat_figures
from apcy.yamlio import load_yaml
from sat_form_checks import (
    CheckFailure,
    bound,
    inputs,
    keyed,
    load,
    need,
    numeric_options,
    record,
)

ITEMS = Path("items/sat/sat-3")

Q11_TASK = "What was its weekly water use before the irrigation change, in liters?"
Q11_BINDINGS = [
    bound(
        "stem",
        "A greenhouse's weekly water use increased by <<increase>>% after an irrigation change, then decreased by <<decrease>>% after a repair. After these changes, it used <<final>> liters per week. What was its weekly water use before the irrigation change, in liters?",  # noqa: E501
    ),
    bound("path", "<<final>>/(1-<<decrease>>/100)/(1+<<increase>>/100)"),
]
Q12_TASK = "What was its elevation, in meters, before it began rising?"
Q12_BINDINGS = [
    bound(
        "stem",
        "A weather sensor is at an elevation of <<final>> meters after rising at a constant rate of <<rate>> meters per hour for <<hours>> hours. What was its elevation, in meters, before it began rising?",  # noqa: E501
    )
]
Q13_TASK = "what is the coefficient of"
Q13_BINDINGS = [
    bound(
        "stem",
        r"In the expression \((x+<<a>>)^{<<p>>}+(<<b>>x-<<c>>)^{<<p>>}\), what is the coefficient of \(x\) after the expression is expanded and like terms are combined?",  # noqa: E501
    )
]
Q14_TASK = "What is the area of the triangle?"
Q14_BINDINGS = [
    bound(
        "stem",
        "The figure shows a right triangle with a leg of <<leg>> units and a hypotenuse of "
        "<<hypotenuse>> units. What is the area of the triangle?",
    ),
    bound("path", "<<leg>>*sqrt(<<hypotenuse>>^2-<<leg>>^2)/2"),
    bound("figure", "Right triangle", "title"),
    bound("figure", "<<leg>>", "segments.ab.label"),
    bound("figure", "<<hypotenuse>>", "segments.bc.label"),
]
Q15_TASK = "What is g(5), an output beyond the displayed x-values?"
Q15_BINDINGS = [
    bound(
        "stem",
        "The graph shows a linear function g with marked points "
        "(<<x1>>, <<y1>>) and (<<x2>>, <<y2>>). What is g(<<x>>), "
        "an output beyond the displayed x-values?",
    ),
    bound("figure", "<<slope>>*x+<<intercept>>", "curves.g.expr"),
]

Q16_TASK = r"What is the value of \(f(−4)\)?"
Q16_BINDINGS = [
    bound(
        "stem",
        r"A function is defined by \(f(x)=x^<<power>>+<<linear>>x+<<constant>>\). What is the value of \(f(−<<input>>)\)?",  # noqa: E501
    )
]


def check_q11(item: dict[str, Any]) -> dict[str, Any]:
    final, decrease, increase = inputs(
        item, "final", "decrease", "increase", task=Q11_TASK, bindings=Q11_BINDINGS
    )
    before_decrease = final / (1 - decrease / 100)
    answer = before_decrease / (1 + increase / 100)
    need(
        answer * (1 + increase / 100) * (1 - decrease / 100) == final,
        "recovered water use fails the forward check",
    )
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == answer])
    mistakes = {
        "reverses-only-increase": final / (1 + increase / 100),
        "reverses-only-decrease": final / (1 - decrease / 100),
        "reports-final-use": final,
    }
    for d in item["distractors"]:
        need(opts[d["option"]] == mistakes[d["error"]], f"{d['error']} does not reproduce")
    return record(
        "exact",
        "reverse the final decrease, then the earlier increase; verify forward",
        ["undo-decrease-then-increase", "divide-by-combined-factor"],
    )


def check_q12(item: dict[str, Any]) -> dict[str, Any]:
    final, rate, hours = inputs(
        item, "final", "rate", "hours", task=Q12_TASK, bindings=Q12_BINDINGS
    )
    initial = final - rate * hours
    need(initial + rate * hours == final, "initial elevation fails forward check")
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == initial])
    mistakes = {
        "uses-five-hours": final - rate * 5,
        "uses-four-meter-rate": final - 4 * hours,
        "reports-final-value": final,
    }
    for d in item["distractors"]:
        need(opts[d["option"]] == mistakes[d["error"]], f"{d['error']} does not reproduce")
    return record(
        "exact",
        "reverse the rate change and check forward",
        ["initial-value-equation", "subtract-total-change"],
    )


def check_q13(item: dict[str, Any]) -> dict[str, Any]:
    a, p, b, c = inputs(item, "a", "p", "b", "c", task=Q13_TASK, bindings=Q13_BINDINGS)
    need(p == 2, "cross-term rule here requires squared binomials")
    first, second = 2 * a, -2 * b * c
    answer = first + second
    # Expand each square independently to verify the linear coefficient.
    full = (1, first, a * a)
    other = (b * b, second, c * c)
    need(full[1] + other[1] == answer and answer == -10, "expanded coefficient disagrees")
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == answer])
    mistakes = {
        "doubles-cross-term-twice": first - 2 * (2 * b * c),
        "adds-contributions": 2 * a + 2 * b * c,
        "reports-constant-term": a * a + c * c,
    }
    for d in item["distractors"]:
        need(opts[d["option"]] == mistakes[d["error"]], f"{d['error']} does not reproduce")
    return record(
        "exact",
        "binomial cross terms and full expansion",
        ["cross-term-sum", "expand-then-collect"],
    )


def check_q14(item: dict[str, Any]) -> dict[str, Any]:
    leg, hypotenuse = inputs(
        item, "leg", "hypotenuse", task=Q14_TASK, bindings=Q14_BINDINGS
    )
    spec = load_yaml(ITEMS / item["figure"]["spec"])
    svg = (ITEMS / item["figure"]["svg"]).read_text(encoding="utf-8")
    need(sat_figures.check_svg(spec, svg) == [], "triangle SVG disagrees with spec")
    need(
        spec["segments"][0]["label"] == str(leg)
        and spec["segments"][2]["label"] == str(hypotenuse)
        and spec["angles"][0]["right"],
        "figure does not show the stated leg, hypotenuse, and right angle",
    )
    need(
        spec["segments"][0]["from"] == "A" and spec["segments"][0]["to"] == "B",
        "leg placement differs",
    )
    missing_leg = (hypotenuse**2 - leg**2) ** Fraction(1, 2)
    need(missing_leg**2 + leg**2 == hypotenuse**2, "Pythagorean recovery fails")
    answer = leg * missing_leg / 2
    need(answer == missing_leg * (leg / 2), "two area arrangements disagree")
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == answer])
    mistakes = {
        "uses-hypotenuse-as-height": leg * hypotenuse / 2,
        "rounds-sqrt-of-sum-of-squares": (
            leg * round((hypotenuse**2 + leg**2) ** Fraction(1, 2)) / 2
        ),
        "adds-leg-and-hypotenuse-for-missing-leg": leg * (leg + hypotenuse) / 2,
    }
    for d in item["distractors"]:
        need(opts[d["option"]] == mistakes[d["error"]], f"{d['error']} does not reproduce")
    return record(
        "structural",
        "figure labels, right angle, missing leg by Pythagorean theorem, and triangle area",
        ["pythagorean-subtraction-then-area", "leg-pair-check-and-half-product"],
    )


def check_q15(item: dict[str, Any]) -> dict[str, Any]:
    x, slope, intercept, x1, y1, x2, y2 = inputs(
        item,
        "x",
        "slope",
        "intercept",
        "x1",
        "y1",
        "x2",
        "y2",
        task=Q15_TASK,
        bindings=Q15_BINDINGS,
    )
    spec = load_yaml(ITEMS / item["figure"]["spec"])
    svg = (ITEMS / item["figure"]["svg"]).read_text(encoding="utf-8")
    need(sat_figures.check_svg(spec, svg) == [], "graph SVG disagrees with spec")
    points = spec["points"]
    need(len(points) == 2, "graph must show the two source points")
    actual = [(p["x"], p["y"]) for p in points]
    need(actual == [(x1, y1), (x2, y2)], "marked points differ from bound data")
    need(spec["curves"][0]["expr"] == f"{slope}*x+{intercept}", "graph rule differs")
    need(x > spec["window"]["x"][1], "requested input must be outside displayed range")
    dx, dy = x2 - x1, y2 - y1
    need(dx != 0 and Fraction(dy, dx) == slope, "marked points do not establish the rate")
    need(y1 - slope * x1 == intercept, "marked points do not establish the intercept")
    answer = slope * x + intercept
    need(answer == y2 + slope * (x - x2), "rule and extrapolated change disagree")
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == answer])
    mistakes = {
        "uses-x-two": slope * 2 + intercept,
        "stops-at-displayed-endpoint": slope * spec["window"]["x"][1] + intercept,
        "omits-y-intercept": slope * x,
    }
    for d in item["distractors"]:
        need(opts[d["option"]] == mistakes[d["error"]], f"{d['error']} does not reproduce")
    return record(
        "structural",
        "marked points determine rate and intercept, then extrapolate beyond the window",
        ["slope-intercept-from-points", "extend-rate-from-second-point"],
    )


def check_q16(item: dict[str, Any]) -> dict[str, Any]:
    power, linear, constant, input_value = inputs(
        item, "power", "linear", "constant", "input", task=Q16_TASK, bindings=Q16_BINDINGS
    )
    need(power == 2, "quadratic evaluation requires the stated power 2")
    x = -input_value
    answer = x**power + linear * x + constant
    need(x * (x + linear) + constant == answer, "factored and direct substitutions disagree")
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == answer])
    mistakes = {
        "omits-square-and-linear": constant,
        "omits-negative-term": x**power + constant,
        "uses-positive-input": input_value**power + linear * input_value + constant,
    }
    for d in item["distractors"]:
        need(opts[d["option"]] == mistakes[d["error"]], f"{d['error']} does not reproduce")
    return record(
        "exact", "direct substitution and factoring", ["evaluate-terms", "factor-quadratic-pair"]
    )


CHECKS = {
    f"sat-3-m2-lower-q{n:02d}": check
    for n, check in [
        (11, check_q11),
        (12, check_q12),
        (13, check_q13),
        (14, check_q14),
        (15, check_q15),
        (16, check_q16),
    ]
}


def records() -> dict[str, dict[str, Any]]:
    return {item_id: check(load(item_id)) for item_id, check in CHECKS.items()}


def test_real_items_pass() -> None:
    assert set(records()) == set(CHECKS)


def test_changed_key_fails() -> None:
    item = load("sat-3-m2-lower-q11")
    item["key"] = "A"
    with pytest.raises(CheckFailure):
        check_q11(item)


def test_changed_param_fails() -> None:
    item = load("sat-3-m2-lower-q11")
    item["params"]["price"] = 200
    with pytest.raises(CheckFailure):
        check_q11(item)


def test_q14_changed_key_fails() -> None:
    item = load("sat-3-m2-lower-q14")
    item["key"] = "B"
    with pytest.raises(CheckFailure):
        check_q14(item)


def test_q14_changed_param_fails() -> None:
    item = load("sat-3-m2-lower-q14")
    item["params"]["leg"] = 12
    with pytest.raises(CheckFailure):
        check_q14(item)


def test_q15_changed_key_fails() -> None:
    item = load("sat-3-m2-lower-q15")
    item["key"] = "A"
    with pytest.raises(CheckFailure):
        check_q15(item)


def test_q15_changed_param_fails() -> None:
    item = load("sat-3-m2-lower-q15")
    item["params"]["x"] = 4
    with pytest.raises(CheckFailure):
        check_q15(item)
